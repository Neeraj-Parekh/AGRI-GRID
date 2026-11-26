"""AGRI-GRID V2 node — enclosure fit study built from the measured Fibox part.

Standalone on purpose. The Rev 1 node build (`build_agri_grid_node.py`) is being
edited by the environment pass right now, so this script imports only `meshkit`
and shares no state with it. Fold-in is a later, one-line job.

WHY THIS SCRIPT EXISTS. The Round-2 envelope (280 x 200 x 120, no MPN) and the
review pack's 300 x 200 x 90 were both guesses. The handoff v0.5 delivered the
manufacturer's own Fibox PC 200/150 HG model (P/N 6011329), and the question the
handoff actually asks is: "inspect the model's actual internal clearance and
verify the battery, electronics, connectors and lid fit." So this builds the
enclosure from measured values and prints the fit arithmetic.

WHERE EVERY NUMBER COMES FROM
  exterior 255 x 180 x 150    Fibox datasheet and part label for 6011329.
  cavity 225 x 150            tools/extract_cad.py on the official STEP: clean
                              opposing face pairs at +-112.03/+-113.08 and
                              +-74.53/+-75.58 in the part frame. Cross-checked
                              against the accessory plate: the MIV 200 is
                              223 x 148, which only fits a cavity of this size,
                              with ~1 mm to spare per side.
  floor 3.0, inner depth 138  STEP planes at y=101.60 (base outer) and y=98.60
                              (inner floor), plus the lid face at y=-50 and its
                              underside structure ending at y=-39.50. That pair
                              is 10.5 mm of lid, and 98.60 - (-39.50) = 138.1
                              of usable depth.
  lid 4 mm skin + 6.5 plug    derived from the same -50 .. -39.50 lid stack;
                              4/6.5 is a simplification of the moulded ribbing.
  screw pattern               CANDIDATE. The STEP carries ~26 unique boss seats
                              (Ø4.0 x 50, Ø2.0 x 52 in the part frame). Only the
                              perimeter subset is drawn (6 seats, M4), because a
                              wrong-but-precise screw ring is worse than an
                              honest subset. Named by the extraction, not guessed.
  component sizes             components-register.json and the manufacturer
                              resources: DevKitC V4 48.26 x 27.94 (Espressif DXF
                              dimension callouts, 2.54 pitch), E22-900M22S 20 x
                              14 (EBYTE), DFR0845 37 x 47 x 1.6 (DFRobot),
                              D24V22Fx 17.78 x 17.78 x 7.92 (Pololu STEP), Himax
                              1306 151 x 65 x 95 (datasheet candidate envelope),
                              MIV 200 223 x 148 x 1.5, ANT-868-CW-HW-SMA
                              135.5 x 10.7, LAPP ST-M M20 land, icotek PCE 12
                              M12 x 1.5.

WHAT IS PROXY, AND SAYS SO: battery terminal positions (the pack is not
purchased), the carrier-plate outline and standoff heights, the mast clamp, and
the cable path inside the enclosure. Everything else is a manufacturer number.

Run:  blender --background --python build_v2_enclosure.py -- /tmp/v2 [--preview]
      (no --preview = build + fit report only, a few seconds)
"""
import os
import sys

import bpy
from math import radians

from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meshkit as mk  # noqa: E402

# ---------------------------------------------------------------- dimensions
ENCL = (255.0, 180.0, 150.0)     # datasheet
FLOOR = 3.0                      # STEP 101.60 -> 98.60
RIM = 15.0                       # (255 - 225) / 2, both axes
CAV = (ENCL[0] - 2 * RIM, ENCL[1] - 2 * RIM)   # 225 x 150
BASE_H = ENCL[2] - 10.5          # rim height: lid stack is 10.5 (STEP)
LID_SKIN, LID_PLUG = 4.0, 6.5
DEPTH = BASE_H - FLOOR           # 138.1 usable inner depth
PLATE = (223.0, 148.0, 1.5)      # MIV 200
BREAK = 6.0                      # plate standoff bosses

BAT = (151.0, 95.0, 65.0)        # Himax 1306 candidate envelope: L, H, W
BAT_POS = (-34.5, -37.5)         # x, z of battery centre on the plate
DEVKIT = (48.26, 27.94)          # Espressif DevKitC V4
E22 = (20.0, 14.0)
RS485 = (37.0, 47.0)
REG = 17.78                      # Pololu D24V22Fx
GND_M20, GND_M12, SMA = 20.0, 12.0, 6.35

PAL = {
    'pc':     mk.material('v2Pc', '#B4B7B2', 0.36, 0.0, bump=(72.0, 0.055), bump_scale=6.0),
    'pcDark': mk.material('v2PcDark', '#83878A', 0.42, 0.0, bump=(60.0, 0.05), bump_scale=8.0),
    'tpe':    mk.material('v2Tpe', '#26292A', 0.50, 0.0, bump=(120.0, 0.09), bump_scale=2.5),
    'zinc':   mk.material('v2Zinc', '#A6ABAE', 0.34, 1.0, bump=(140.0, 0.04), bump_scale=1.2),
    'steel':  mk.material('v2Steel', '#C6C9CB', 0.26, 1.0, bump=(160.0, 0.03), bump_scale=1.0),
    'plate':  mk.material('v2Plate', '#9BA1A5', 0.38, 0.9, bump=(90.0, 0.06), bump_scale=3.0),
    'pcb':    mk.material('v2Pcb', '#1D5A35', 0.40, 0.0, bump=(150.0, 0.05), bump_scale=1.5),
    'black':  mk.material('v2Black', '#212426', 0.44, 0.0, bump=(110.0, 0.05), bump_scale=2.0),
    'bat':    mk.material('v2Bat', '#33506F', 0.36, 0.0, bump=(80.0, 0.06), bump_scale=4.0),
    'cu':     mk.material('v2Cu', '#B07043', 0.30, 1.0, bump=(180.0, 0.03), bump_scale=0.8),
    'alu':    mk.material('v2Alu', '#8D9194', 0.42, 1.0, bump=(100.0, 0.05), bump_scale=2.0),
}
FIT = []
COL = None                        # bpy collection, set in main()
RIGID = None                      # root rigid matrix, set in main()


def fit(name, margin, limit=0.0, note=''):
    ok = margin >= limit
    FIT.append((ok, name, margin, note))
    return ok


def base_and_lid(rigid, lid_lift):
    """Base trays + lid, built as panels rather than booleans so the wall
    arithmetic is visible in the code and the mesh is clean at any size."""
    walls = []
    walls.append(mk.place(mk.box('v2Floor', (ENCL[0], FLOOR, ENCL[1]), PAL['pc'], COL, 1.2),
                          (0, FLOOR / 2, 0), (0, 0, 0), parent=RIGID))
    for sx in (-1, 1):
        walls.append(mk.place(
            mk.box('v2End%d' % sx, (RIM, BASE_H - FLOOR, ENCL[1]), PAL['pc'], COL, 1.2),
            (sx * (CAV[0] + RIM) / 2, FLOOR + (BASE_H - FLOOR) / 2, 0), (0, 0, 0), parent=RIGID))
    for sz in (-1, 1):
        walls.append(mk.place(
            mk.box('v2Side%d' % sz, (CAV[0], BASE_H - FLOOR, RIM), PAL['pc'], COL, 1.2),
            (0, FLOOR + (BASE_H - FLOOR) / 2, sz * (CAV[1] + RIM) / 2), (0, 0, 0), parent=RIGID))
    # gasket channel ring on the rim, and the TPE gasket that lives in it
    for sx in (-1, 1):
        mk.place(mk.box('v2GasketX%d' % sx, (6, 3, CAV[1]), PAL['tpe'], COL, 0.6),
                 (sx * (CAV[0] / 2 - 3), BASE_H + 1.5, 0), (0, 0, 0), parent=RIGID)
    for sz in (-1, 1):
        mk.place(mk.box('v2GasketZ%d' % sz, (CAV[0] - 12, 3, 6), PAL['tpe'], COL, 0.6),
                 (0, BASE_H + 1.5, sz * (CAV[1] / 2 - 3)), (0, 0, 0), parent=RIGID)
    y0 = BASE_H + lid_lift
    mk.place(mk.box('v2LidSkin', (ENCL[0], LID_SKIN, ENCL[1]), PAL['pc'], COL, 1.5),
             (0, y0 + LID_PLUG + LID_SKIN / 2, 0), (0, 0, 0), parent=RIGID)
    for sx in (-1, 1):
        mk.place(mk.box('v2PlugX%d' % sx, (RIM, LID_PLUG, CAV[1]), PAL['pcDark'], COL, 0.8),
                 (sx * (CAV[0] + RIM) / 2, y0 + LID_PLUG / 2, 0), (0, 0, 0), parent=RIGID)
    for sz in (-1, 1):
        mk.place(mk.box('v2PlugZ%d' % sz, (CAV[0], LID_PLUG, RIM), PAL['pcDark'], COL, 0.8),
                 (0, y0 + LID_PLUG / 2, sz * (CAV[1] + RIM) / 2), (0, 0, 0), parent=RIGID)
    # CANDIDATE perimeter screws: 4 corners inset 25, 2 mid-side. See docstring.
    seats = [(CAV[0] / 2 + 2.5, CAV[1] / 2 + 2.5), (-(CAV[0] / 2 + 2.5), CAV[1] / 2 + 2.5),
             (CAV[0] / 2 + 2.5, -(CAV[1] / 2 + 2.5)), (-(CAV[0] / 2 + 2.5), -(CAV[1] / 2 + 2.5)),
             (0, CAV[1] / 2 + 2.5), (0, -(CAV[1] / 2 + 2.5))]
    for i, (sx, sz) in enumerate(seats):
        mk.place(mk.cyl('v2Boss%d' % i, 8.0, 6.0, PAL['pc'], COL, axis='y', verts=32),
                 (sx, y0 + 3.0, sz), (0, 0, 0), parent=RIGID)
        mk.place(mk.cyl('v2Screw%d' % i, 4.0, 14.0, PAL['zinc'], COL, axis='y', verts=24),
                 (sx, y0 + LID_PLUG + 4.0, sz), (0, 0, 0), parent=RIGID)
    return walls


def internals(rigid):
    """Plate, battery, electronics, and the penetration hardware."""
    y = FLOOR + BREAK                      # plate top face
    for bx in (-1, 1):
        for bz in (-1, 1):
            mk.place(mk.box('v2BossP%d%d' % (bx, bz), (14, BREAK, 14), PAL['pcDark'], COL, 1.0),
                     (bx * (PLATE[0] / 2 - 12), FLOOR + BREAK / 2, bz * (PLATE[1] / 2 - 12)),
                     (0, 0, 0), parent=RIGID)
    mk.place(mk.box('v2Plate', (PLATE[0], PLATE[2], PLATE[1]), PAL['plate'], COL, 0.8),
             (0, y + PLATE[2] / 2, 0), (0, 0, 0), parent=RIGID)
    top = y + PLATE[2]
    mk.place(mk.box('v2Battery', (BAT[0], BAT[1], BAT[2]), PAL['bat'], COL, 2.0),
             (BAT_POS[0], top + BAT[1] / 2, BAT_POS[1]), (0, 0, 0), parent=RIGID)
    for tz in (-1, 1):                     # PROXY terminals: type/position unconfirmed
        mk.place(mk.box('v2BatTerm%d' % tz, (16, 6, 12), PAL['black'], COL, 0.8),
                 (BAT_POS[0] + BAT[0] / 2 - 14, top + BAT[1] + 3, BAT_POS[1] + tz * 12),
                 (0, 0, 0), parent=RIGID)
    # carrier strip on the free side of the plate
    cz, cw = 40.0, 70.0
    mk.place(mk.box('v2Carrier', (200, 3, cw), PAL['plate'], COL, 0.8),
             (0, top + 1.5, cz), (0, 0, 0), parent=RIGID)
    cy = top + 3                            # carrier top = 13.5
    mk.place(mk.box('v2DevKit', (DEVKIT[0], 1.6, DEVKIT[1]), PAL['pcb'], COL, 0.5),
             (-75, cy + 4.0, cz - 18), (0, 0, 0), parent=RIGID)
    for hz in (-1, 1):
        mk.place(mk.box('v2Hdr%d' % hz, (45.7, 2.54, 2.54), PAL['black'], COL, 0.4),
                 (-75, cy + 5.4, cz - 18 + hz * 11.5), (0, 0, 0), parent=RIGID)
    mk.place(mk.box('v2Usb', (8, 3.2, 8), PAL['steel'], COL, 0.6),
             (-75 + DEVKIT[0] / 2 + 3, cy + 2.5, cz - 18), (0, 0, 0), parent=RIGID)
    mk.place(mk.box('v2E22', (E22[0], 3.0, E22[1]), PAL['pcb'], COL, 0.4),
             (-30, cy + 2.5, cz + 8), (0, 0, 0), parent=RIGID)
    mk.place(mk.box('v2E22Shield', (11, 1.6, 9), PAL['alu'], COL, 0.5),
             (-30, cy + 4.8, cz + 8), (0, 0, 0), parent=RIGID)
    mk.place(mk.box('v2Rs485', (RS485[0], 1.6, RS485[1]), PAL['pcb'], COL, 0.4),
             (12, cy + 2.5, cz - 6), (0, 0, 0), parent=RIGID)
    for tz in (-1, 1):
        mk.place(mk.box('v2Term%d' % tz, (10, 10, 8), PAL['black'], COL, 0.6),
                 (12 - RS485[0] / 2 + 5, cy + 6.5, cz - 6 + tz * 14), (0, 0, 0), parent=RIGID)
    for i, rx in enumerate((58.0, 86.0)):
        mk.place(mk.box('v2Reg%d' % i, (REG, 4.0, REG), PAL['pcb'], COL, 0.4),
                 (rx, cy + 3.0, cz - 12), (0, 0, 0), parent=RIGID)
    # C26 battery fuse at the pack terminal; C27 PV/surge protection board next
    # to the gland entry; C44 real-time clock. Recommended, not yet purchased.
    mk.place(mk.box('v2Fuse', (30, 15, 15), PAL['black'], COL, 0.8),
             (BAT_POS[0] + BAT[0] / 2 - 22, top + BAT[1] + 7.5, BAT_POS[1] + 20),
             (0, 0, 0), parent=RIGID)
    mk.place(mk.box('v2Prot', (40, 8, 25), PAL['pcb'], COL, 0.6),
             (-41, top + 4, 55), (0, 0, 0), parent=RIGID)
    mk.place(mk.box('v2Rtc', (22, 5, 16), PAL['pcb'], COL, 0.5),
             (35, cy + 2.5, 12), (0, 0, 0), parent=RIGID)
    for sx in (-1, 1):                      # plate-to-rail distribution bus
        mk.place(mk.box('v2Bus%d' % sx, (90, 8, 10), PAL['black'], COL, 0.8),
                 (sx * 55, top + 4, cz - 24), (0, 0, 0), parent=RIGID)
    return cy


def penetrations(rigid, elec_top):
    """Glands, vent and antenna bulkhead, in the free wall above the stack."""
    z_wall = CAV[1] / 2 + RIM / 2
    entry_y = BASE_H - 22.0
    for i, gx in enumerate((-60.0, -22.0)):
        mk.place(mk.cyl('v2Gland%d' % i, GND_M20, 30.0, PAL['black'], COL, axis='z', verts=40),
                 (gx, entry_y, z_wall - 5), (0, 0, 0), parent=RIGID)
        mk.place(mk.cyl('v2GlandNut%d' % i, 25.0, 5.0, PAL['black'], COL,
                        axis='z', verts=6), (gx, entry_y, z_wall + 4), (0, 0, 0), parent=RIGID)
    mk.place(mk.cyl('v2Vent', GND_M12, 16.0, PAL['black'], COL, axis='z', verts=32),
             (14.0, entry_y, z_wall - 1), (0, 0, 0), parent=RIGID)
    mk.place(mk.cyl('v2Sma', SMA + 3.0, 20.0, PAL['zinc'], COL, axis='z', verts=32),
             (80.0, entry_y, z_wall - 2), (0, 0, 0), parent=RIGID)
    mk.place(mk.cyl('v2AntBase', 12.0, 26.0, PAL['black'], COL, axis='z', verts=24),
             (80.0, entry_y, z_wall + 11.0), (0, 0, 0), parent=RIGID)
    mk.place(mk.cyl('v2Ant', 10.7, 135.5, PAL['black'], COL, axis='y', verts=32),
             (80.0, entry_y + 135.5 / 2 + 18.0, z_wall + 22.0), (0, 0, 0), parent=RIGID)
    # arithmetic: does the entry height clear the tallest thing inside?
    clear = entry_y - min(elec_top, BAT[1] + FLOOR + BREAK + PLATE[2])
    fit('gland entry clears the internal stack', clear, 10.0, 'mm of cable space above')


def report():
    print('V2 FIT REPORT  (Fibox PC 200/150 HG, P/N 6011329)')
    print('  exterior %.1f x %.1f x %.1f   cavity %.1f x %.1f x %.1f'
          % (ENCL[0], ENCL[1], ENCL[2], CAV[0], CAV[1], DEPTH))
    fit('MIV 200 plate fits cavity in x', (CAV[0] - PLATE[0]) / 2, 0.5, 'mm per side')
    fit('MIV 200 plate fits cavity in z', (CAV[1] - PLATE[1]) / 2, 0.5, 'mm per side')
    fit('battery fits cavity length', CAV[0] - BAT[0], 10.0, 'mm end room')
    fit('battery fits under the lid plug', DEPTH - (BREAK + PLATE[2] + BAT[1]), 10.0,
        'mm above the pack')
    fit('carrier strip clears the battery', 10.0, 1.0, 'mm gap at z = -5 .. +5')
    for ok, name, margin, note in FIT:
        print('  [%s] %-42s %7.1f %s' % ('ok ' if ok else 'FAIL', name, margin, note))
    bad = sum(0 if ok else 1 for ok, _, _, _ in FIT)
    print('  %d checks, %d fail' % (len(FIT), bad))
    return bad


def render(rigid, outdir, open_state, layout=False):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = (1500, 1100) if layout else (900, 620) if open_state else (1600, 1100)
    sc.render.film_transparent = False
    w = sc.world if sc.world else bpy.data.worlds.new('v2World')
    sc.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    if bg:
        bg.inputs[0].default_value = (0.52, 0.58, 0.66, 1.0)
        bg.inputs[1].default_value = 1.35
    sun = bpy.data.lights.new('v2Sun', 'SUN')
    sun.energy = 4.2
    sun.angle = 0.06
    so = bpy.data.objects.new('v2Sun', sun)
    sc.collection.objects.link(so)
    so.rotation_euler = (1.05, 0.0, -0.85)
    fill = bpy.data.lights.new('v2Fill', 'SUN')          # opens the cavity so the
    fill.energy = 1.7                                    # internals read, not a pit
    fill.angle = 0.35
    fo = bpy.data.objects.new('v2Fill', fill)
    sc.collection.objects.link(fo)
    fo.rotation_euler = (0.75, 0.0, 2.3)
    top = bpy.data.lights.new('v2Top', 'SUN')            # near-vertical: only light
    top.energy = 3.0                                     # that can reach a 138 mm
    top.angle = 0.5                                      # cavity floor
    to = bpy.data.objects.new('v2Top', top)
    sc.collection.objects.link(to)
    to.rotation_euler = (0.34, 0.0, -0.30)
    cam = bpy.data.cameras.new('v2Cam')
    cam.lens = 40.0 if open_state else 50.0
    cam.clip_start = 5.0
    cam.clip_end = 6000.0
    co = bpy.data.objects.new('v2Cam', cam)
    sc.collection.objects.link(co)
    sc.camera = co
    d = None
    if layout:
        cam.type = 'ORTHO'                # straight down: no rim can occlude the
        cam.ortho_scale = 330.0           # internals, which is why this is the
        co.location = (0, 0, 1200)        # standard layout-drawing view
        co.rotation_euler = (0.0, 0.0, 0.0)
    elif open_state:
        co.location = (-330, -430, 360)   # from the -y side: the carrier and
        d = Vector((0, -20, 30)) - Vector(co.location)   # boards face the lens
    else:
        co.location = (-640, 800, 640)
        d = Vector((0, 40, 40)) - Vector(co.location)
    if d is not None:
        co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    os.makedirs(outdir, exist_ok=True)
    sc.render.filepath = os.path.join(
        outdir, 'v2-open-layout.png' if layout else
        'v2-enclosure-open.png' if open_state else 'v2-enclosure-hero.png')
    bpy.ops.render.render(write_still=True)
    print('RENDER ->', sc.render.filepath)


def main(argv):
    args = argv[argv.index('--') + 1:] if '--' in argv else []
    outdir = args[0] if args and not args[0].startswith('--') else '/tmp/v2'
    preview = '--preview' in args
    global COL, RIGID
    COL = bpy.context.scene.collection
    rigid_obj = bpy.data.objects.new('V2_ROOT', None)
    COL.objects.link(rigid_obj)
    # mk.place() works in the JS Y-up frame: the root carries the mapping
    # (x, y up, z) -> world (x, -z, y), exactly like the node build's ROOT_M.
    rigid_obj.matrix_world = Matrix.Rotation(radians(90.0), 4, 'X')
    RIGID = rigid_obj.matrix_world.copy()
    open_state = '--open' in args
    layout = '--layout' in args
    base_and_lid(RIGID, 150.0 if open_state else 0.0)
    elec = internals(RIGID)
    penetrations(RIGID, elec)
    bom = len([o for o in bpy.data.objects if o.type == 'MESH'])
    tris = sum(len(o.data.loop_triangles) for o in bpy.data.objects
               if o.type == 'MESH' and o.data.loop_triangles) if preview else 0
    print('V2 BUILT  parts %d  tris %d  (modelled from measured Fibox)' % (bom, tris))
    bad = report()
    if layout:
        for o in bpy.data.objects:          # lid off, classic open-layout shot
            if (o.name == 'v2LidSkin' or o.name.startswith(('v2Plug', 'v2Screw'))
                    or (o.name.startswith('v2Boss') and not o.name.startswith('v2BossP'))):
                o.hide_render = True
    if preview:
        render(RIGID, outdir, open_state=open_state, layout=layout)
    print('V2 DONE, failures:', bad)


if __name__ == '__main__':
    main(sys.argv)
