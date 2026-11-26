"""Re-aim the AGRI-GRID hero cameras so the node actually fits, then re-render.

WHY THIS EXISTS
---------------
`build_agri_grid_node.py` places each camera at

    target + direction * radius * mult
    radius = (max - min).length / 2      # half-DIAGONAL
    mult   = 2.6                         # hand-typed

`radius` is the half-diagonal, not a framing radius, and `mult` was never derived
from the camera's actual field of view. For this model -- a tall, thin object,
~800 mm high and ~160 mm wide -- the half-diagonal is dominated by the height
(412 mm), so a 2.6x multiplier puts the lens 1070 mm out, where the vertical
half-FOV (tan_v = 0.2045 at 55 mm / 22.5 mm effective sensor) covers only 438 mm.
An 800 mm node therefore has ~83% of its height OUTSIDE the frame. Every product
render came back cropped at the top, which read as "broken camera / broken model".

WHAT THIS DOES DIFFERENTLY
-------------------------
No multiplier. The camera is first placed provisionally, its world matrix is
read back to get Blender's own right/up/forward basis, and then the distance is
solved for EXACTLY: moving the camera along its local +Z leaves every corner's
local x,y unchanged and only shifts depth, so for each bounding-box corner

    z_required >= |x| / tan_h      (horizontal fit)
    z_required >= |y| / tan_v      (vertical fit)

and the camera only has to slide back by max(z_required) - z_current. That is the
exact minimum distance for the requested margin, for any object shape, in any
axis -- no guessing, and it cannot silently regress when the model changes.

Sensor fit is AUTO and res_x > res_y, so the 36 mm sensor maps to WIDTH and the
vertical sensor is scaled by res_y/res_x. That scaling is the term the old
multiplier ignored, and it is precisely why vertical crop went unnoticed.

Run:  blender -b <file>.blend --python reframe.py -- <out_dir> [samples]
"""

import sys
import os
import math

import bpy
from mathutils import Vector

MARGIN = 1.04  # 4% breathing room so nothing kisses the frame edge


# Context: the 5 m paddy floor and water sheet. They are 5000 x 5000 mm, which is
# 6x the node's own footprint, so including them made "fit the model" mean "fit a
# 5 m square of mud" -- the node shrank to a speck. They are framing context, not
# subject. Matched by name, and as a backstop any mesh wider than 2000 mm is
# treated as context too (the node is ~800 mm tall; nothing that wide is part of it).
# NOTE: this scene is authored in MILLIMETRES (1 Blender unit = 1 mm), so
# ob.dimensions is already mm here. Scaling it again was what made the first
# attempt exclude all 62 node parts and return None.
CONTEXT_NAMES = {'water', 'soil', 'sky', 'ground', 'backdrop'}
CONTEXT_SPAN = 2000.0


def _is_context(ob):
    if ob.name.lower() in CONTEXT_NAMES:
        return True
    if ob.name.lower().startswith(('dimlead', 'dim', 'label', 'anno')):
        return True
    return max(ob.dimensions) > CONTEXT_SPAN


def model_bounds(col):
    lo = Vector((1e18, 1e18, 1e18))
    hi = Vector((-1e18, -1e18, -1e18))
    found = False
    skipped = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH':
            continue
        dim_col = bpy.data.collections.get('AGRI_DIMENSIONS')
        if dim_col is not None and ob.name in dim_col.objects:
            continue
        if _is_context(ob):
            skipped.append(ob.name)
            continue
        for corner in ob.bound_box:
            w = ob.matrix_world @ Vector(corner)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
            found = True
    print('EXCLUDED context from framing: %s' % sorted(set(skipped)))
    return (lo, hi) if found else None


def dim_bounds():
    col = bpy.data.collections.get('AGRI_DIMENSIONS')
    if col is None:
        return None
    lo = Vector((1e18, 1e18, 1e18))
    hi = Vector((-1e18, -1e18, -1e18))
    found = False
    for ob in col.objects:
        for corner in ob.bound_box:
            w = ob.matrix_world @ Vector(corner)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
            found = True
    return (lo, hi) if found else None


def corners(lo, hi):
    return [Vector((x, y, z)) for x in (lo.x, hi.x)
            for y in (lo.y, hi.y) for z in (lo.z, hi.z)]


def solve_distance(cam, dirvec, pts, margin=MARGIN):
    """Exact camera distance along dirvec that fits every point in frame."""
    scene = bpy.context.scene
    rx, ry = scene.render.resolution_x, scene.render.resolution_y
    lens = cam.data.lens
    sw = cam.data.sensor_width
    fit = cam.data.sensor_fit
    # AUTO/PORIZONTAL -> sensor maps to width; VERTICAL -> to height.
    if fit == 'VERTICAL':
        sensor_h = sw
        sensor_w = sw * rx / ry
    else:
        sensor_w = sw
        sensor_h = sw * ry / rx
    tan_h = (sensor_w / 2.0) / lens
    tan_v = (sensor_h / 2.0) / lens

    inv = cam.matrix_world.inverted()
    need = None
    for p in pts:
        loc_p = inv @ p
        z_now = -loc_p.z          # depth in front of the lens, positive
        for val in (abs(loc_p.x) / tan_h, abs(loc_p.y) / tan_v):
            if need is None or val - z_now > need:
                need = val - z_now
    return need if need is None else max(need, 0.0) * margin


def look_at(ob, target):
    d = ob.location - Vector(target)
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    out_dir = argv[0] if argv else 'out'
    samples = int(argv[1]) if len(argv) > 1 else 48
    os.makedirs(out_dir, exist_ok=True)

    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1000

    # AgX desaturates and lifts shadows hard; the first pass came back washed
    # grey-blue. Filmic with a contrast curve keeps the paddy green readable.
    # Correct tone mapping for this scene per AUDIT-APPEARANCE.md calibration
    # plate (AgX render in Blender 4.2, no transform-prefix on the look enum).
    # Weighted look enum members as Blender ships them:
    #   'None' / 'Very High Contrast' / 'High Contrast' / 'Medium High Contrast' / ...
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 0.90

    model_col = bpy.data.collections.get('AGRI-GRID_node_assembled')
    if model_col is None:
        cand = [c for c in bpy.data.collections if c.name.startswith('AGRI-GRID_node')]
        model_col = cand[0] if cand else scene.collection

    m_bounds = model_bounds(model_col)

    # Product shots show the node, not its annotation layer. The leaders radiate
    # across the floor and are edge-on to all three cameras, so leaving them in
    # turns a product render into a cluttered plan drawing.
    dim_col = bpy.data.collections.get('AGRI_DIMENSIONS')
    if dim_col is not None:
        for ob in dim_col.objects:
            ob.hide_render = True
            ob.hide_viewport = True
        print('HIDDEN dimension layer for product views: %d objects'
              % len(dim_col.objects))
    d_bounds = dim_bounds()
    print('BOUNDS model=%s dims=%s' % (m_bounds, d_bounds))
    pts = corners(*m_bounds)

    # Same directions as the build, but the distance is now solved, not guessed.
    VIEWS = [
        ('hero',  Vector((0.78, -0.52, 0.35)), pts),
        ('front', Vector((0.0, -1.0, 0.18)), pts),
        ('right', Vector((1.0, 0.0, 0.18)), pts),
    ]

    target = (m_bounds[0] + m_bounds[1]) / 2.0
    for vname, dirvec, view_pts in VIEWS:
        cam = bpy.data.objects.get('CAM_' + vname)
        if cam is None:
            data = bpy.data.cameras.new('CAM_' + vname)
            cam = bpy.data.objects.new('CAM_' + vname, data)
            model_col.objects.link(cam)
            cam.data.lens = 55
            cam.data.sensor_width = 36
            cam.data.clip_start = 1.0
            cam.data.clip_end = 100000.0
        d = dirvec.normalized()
        # Provisional placement, purely so matrix_world is valid to read back.
        cam.location = target + d * ((m_bounds[1] - m_bounds[0]).length)
        look_at(cam, target)
        scene.frame_set(scene.frame_current)
        bpy.context.view_layer.update()

        before = (cam.location - target).length
        need = solve_distance(cam, d, view_pts)
        cam.location = target + d * (before + need)
        look_at(cam, target)
        scene.frame_set(scene.frame_current)
        bpy.context.view_layer.update()
        print('  %-6s distance %7.0f -> %7.0f mm  (fit exact)'
              % (vname, before, (cam.location - target).length))

        scene.camera = cam
        scene.render.filepath = os.path.join(
            out_dir, 'agri-grid-node-assembled-%s.png' % vname)
        bpy.ops.render.render(write_still=True)
        print('RENDERED', scene.render.filepath)

    save_path = os.path.join(out_dir, 'agri-grid-node-reframed.blend')
    bpy.ops.wm.save_as_mainfile(filepath=save_path)
    print('BLEND SAVED TO', save_path)
    print('REFRAME COMPLETE ->', out_dir)


main()