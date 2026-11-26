"""Export the PRINTABLE subset of the AGRI-GRID node as per-part STLs.

WHY THIS EXISTS
---------------
`agri-grid-node.stl` is a whole-assembly dump: 5000 x 5000 x 880 mm because the
5 m paddy floor and water sheet are baked into it, plus the PCB, the SX1262 can,
two 18650 cells and 36 header pins, none of which are printed. Nothing in that
file is sliceable.

This exports only the parts that are DESIGNED TO BE PRINTED, one STL each,
dropped to the origin with the base at Z=0 and Z up, so each file lands in a
slicer already sitting on the bed with no manual transform.

HONEST LIMITATION
-----------------
These are still BLOCKOUT primitives -- boxes and cylinders, 6-34 triangles each.
They are correct in SIZE and POSITION and are usable for fit checks, mockups and
a printer-bed trial, but they carry no wall thickness, no gasket groove, no screw
bosses and no fillets, so they are NOT production enclosure geometry. The folder
is named BLOCKOUT for that reason. Modelling real printable geometry needs the
printer's bed size and the material, which are still unanswered.
"""

import sys
import os
import struct

import bpy
from mathutils import Vector

# Parts the design intends to be printed. Everything else in the model is either
# a bought component, a purchased pole/tube, the ground/water context, or the
# dimension annotation layer.
#
# NAMES ARE THE BUILD'S OBJECT NAMES. The rebuild renamed every part and this
# list was left on the old lowercase ones, so the script exported nothing and
# still exited 0 -- see the check in main(), which now aborts instead.
#
# Composite parts are several objects and therefore several files: the enclosure
# body's bosses, ribs, rails and internal plate are `ENC_boss_*`, `ENC_rib_*` ...
# and are NOT in this list, because each file has to be one printable solid. For
# a print trial of the body, export `ENC_body` and add the bosses by hand.
PRINTABLE = [
    'ENC_body',                    # enclosure shell (ABS)
    'LID_shell',                   # lid shell (ABS)
    'ENC_vent',                    # vent boss (PA66)
    'LID_label',                   # nameplate
    'MAST_foot',                   # pole ground sleeve (printed ABS)
    'TUB_shoulder',                # JSN head adaptor (ABS)
    'TUB_spider_0', 'TUB_spider_1', 'TUB_spider_2',   # tube head spacers
]

# What a printable part is made of, so a bought part drifting into the list is
# caught rather than exported into a slicer. These are the material names in
# meshkit's table, as `_finish` writes them.
PRINT_MATERIALS = {'AGRI_absGrey', 'AGRI_absGreyDeep', 'AGRI_absBlack',
                   'AGRI_nylonPa66', 'AGRI_pvcWhite'}

BED_MM = 200.0  # conservative envelope; real printer still unknown


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else 'out/print-parts'
    os.makedirs(out_dir, exist_ok=True)

    report = []
    # A rename in the build must not be able to turn this script into a silent
    # no-op. It did exactly that for the whole rebuild: every name below was
    # stale, so the loop `continue`d through all 18, printed MISSING_FROM_MODEL
    # and exited 0 -- which reads like success from a CI log.
    missing = [n for n in PRINTABLE
               if bpy.data.objects.get(n) is None
               or bpy.data.objects[n].type != 'MESH']
    if missing:
        raise SystemExit('ABORT: %d printable part(s) are not in the scene:\n'
                         '  %s\n'
                         'The build has renamed them. Update PRINTABLE from the '
                         'names in export-manifest.json.' % (len(missing), missing))
    for name in PRINTABLE:
        ob = bpy.data.objects[name]

        # and a bought part drifting into the list is caught here rather than in
        # a slicer: this list is meant to be the printed subset only
        mats = {m.name for m in ob.data.materials if m}
        if mats and not (mats & PRINT_MATERIALS):
            raise SystemExit('ABORT: %s is %s, which is not a printable plastic -- '
                             'remove it from PRINTABLE or add the material.'
                             % (name, ', '.join(sorted(mats))))

        # Use real mesh vertices, NOT ob.bound_box. For a rotated object the eight
        # bound_box corners are not the mesh's true extreme points, so the
        # computed lo.z was wrong and antenna_base exported floating 0.7 mm
        # above the bed -- in a slicer that is a part that prints in mid-air.
        mw = ob.matrix_world
        verts = [mw @ v.co for v in ob.data.vertices]
        lo = Vector((min(v.x for v in verts), min(v.y for v in verts),
                     min(v.z for v in verts)))
        hi = Vector((max(v.x for v in verts), max(v.y for v in verts),
                     max(v.z for v in verts)))
        size = hi - lo
        centre = (lo + hi) / 2.0

        # Centre on X/Y and put the lowest point on Z=0.
        delta = Vector((-centre.x, -centre.y, -lo.z))
        ob.location = ob.location + delta
        bpy.context.view_layer.update()

        # MANDATORY: stl_export with export_selected_objects=True writes ONLY what
        # is selected. Without an explicit select, it emits a valid but EMPTY file
        # (84-byte header, triangle count 0) while still printing "EXPORTED" --
        # 18 empty files and a "PARTS_EXPORTED 18" success line. Select first.
        prev = [o.name for o in bpy.context.selected_objects]
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob

        path = os.path.join(out_dir, name + '.stl')
        bpy.ops.wm.stl_export(filepath=path, export_selected_objects=True,
                               apply_modifiers=True)

        # Do not trust the operator. Verify the file on disk actually has triangles,
        # otherwise this script reports success on empty geometry again.
        fsize = os.path.getsize(path)
        with open(path, 'rb') as fh:
            fh.seek(80)
            ntri = struct.unpack('<I', fh.read(4))[0]
        if ntri == 0:
            raise SystemExit('ABORT: %s exported with 0 triangles (%d bytes)'
                             % (path, fsize))

        for o in bpy.context.selected_objects:
            o.select_set(False)
        for n in prev:
            o = bpy.data.objects.get(n)
            if o is not None:
                o.select_set(True)

        fits = 'yes' if max(size) <= BED_MM else 'NO'
        report.append((name, size, fits, ob.data.polygons))
        print('EXPORTED %-18s %6.1f x %6.1f x %6.1f mm  bed200=%s tris=%d'
              % (name, size.x, size.y, size.z, fits, ntri))

        ob.location = ob.location - delta  # restore, so nothing downstream shifts

    print('---')
    print('PARTS_EXPORTED %d' % len(report))
    too_big = [r[0] for r in report if r[2] == 'NO']
    if too_big:
        print('EXCEEDS_200MM_BED %s' % too_big)
    print('NOTE geometry is blockout primitives (no walls/gasket/bosses/fillets)')
    print('PRINT-EXPORT COMPLETE ->', out_dir)


main()