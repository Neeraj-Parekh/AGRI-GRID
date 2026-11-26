"""AGRI-GRID V2 farm preview renderer (standalone Blender script).

Deploy + render (run from the folder holding farm_world.py):

  ~/blender/blender-4.2.9-linux-x64/blender --background --python preview_farm.py -- /tmp/farmprev

Builds the FARM ONLY (farm_world.build_environment) with the node build's
reused greens (paddy / paddyLeaf / riceGrain from build_agri_grid_node), a
Nishita sky + sun rig taken from the node's own field calibration, and renders
the five cameras in farm-world.json views.list:

  farm-hero.png  farm-wide.png  farm-closeup-paddy.png
  farm-awd-patch.png  farm-bund-grass.png

Defensive rules, learned the hard way:
  - datablocks are never looked up by name (nodes.get() / inputs.get() only;
    everything we create, we hold a reference to),
  - the per-view light rig is destroyed after every render, so view n+1
    cannot inherit view n's key direction,
  - scene.frame_set() runs before every render: setting obj.location does not
    refresh matrix_world in background mode and Cycles renders from
    matrix_world (without it every frame is the bare sky).
"""
import importlib.util
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

# ---------------------------------------------------------------- node build
_spec = importlib.util.spec_from_file_location("nb", os.path.join(HERE, "build_agri_grid_node.py"))
nb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(nb)

import meshkit as mk          # noqa: E402
import farm_world             # noqa: E402


def _out_dir(argv):
    argv = argv[argv.index("--") + 1:] if "--" in argv else []
    return argv[0] if argv else "out-farm"


def build_farm(scene):
    """Root + materials + the whole farm. Returns (root, stats)."""
    root = bpy.data.objects.new("FARM_ROOT", None)
    scene.collection.objects.link(root)
    mats = nb.build_materials() if hasattr(nb, "build_materials") else {}
    contract = getattr(nb, "CONTRACT", {})
    stats = farm_world.build_environment(root, mk, mats, contract)
    return root, stats


def _rig_lights(scene, tag, tgt, views_globals):
    """The node build's field rig, placed on this view's target.

    Key/rim/fill/bounce are SUN lamps (irradiance, no 1/d^2 falloff, which is
    the only sane thing in a millimetre scene); the area light is the broad
    sheen; the field sun is the lamp the Nishita sky is already drawn around.
    The energy scale for the area lamp is the farm-world.json rule:
    SOFT_AREA_ENERGY is calibrated at views.softAreaRefMm, so it is multiplied
    by (r / softAreaRefMm)^2 for equal irradiance at the farm's rig radius.
    """
    r = float(views_globals["sunLampRadiusMm"])
    ref = float(views_globals["softAreaRefMm"])
    made = []
    for nm, en, ldir, ang, cc in nb.LIGHT_RIG["field"]:
        o = nb.add_light(scene.collection, "FARM_%s_%s" % (tag, nm), "SUN", en,
                         tgt + Vector(ldir).normalized() * r * 4.0, tgt, color=cc)
        o.data.angle = math.radians(ang)
        made.append(o)
    soft_e = nb.SOFT_AREA_ENERGY["field"] * (r / ref) ** 2
    o = nb.add_light(scene.collection, "FARM_%s_soft" % tag, "AREA", soft_e,
                     tgt + Vector((-0.5, -0.6, 0.9)).normalized() * r * 2.6, tgt,
                     size=r * 1.3, color=(1.0, 0.98, 0.94))
    made.append(o)
    o = nb.add_light(scene.collection, "FARM_%s_sun" % tag, "SUN", nb.FIELD_SUN_ENERGY,
                     tgt + Vector(nb.FIELD_SUN_DIR).normalized() * r * 6.0, tgt,
                     color=(1.0, 0.95, 0.84))
    o.data.angle = math.radians(2.5)
    made.append(o)
    return made


def _kill(objs):
    for o in objs:
        data = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if data is not None and data.users == 0:
            if isinstance(data, bpy.types.Light):
                bpy.data.lights.remove(data)
            elif isinstance(data, bpy.types.Camera):
                bpy.data.cameras.remove(data)


def render_views(scene, out_dir, views_globals):
    """One render per view in views.list; farm JSON supplies pos/target/lens."""
    plan = farm_world.preview_plan(farm_world._params())
    cam = None
    for v in plan:
        # JSON is the JS frame (x, y=up, z); the farm module's ROOT_M is the
        # one canonical bridge into Blender's frame.
        loc = mk.ROOT_M @ Vector(v["posMm"])
        tgt = mk.ROOT_M @ Vector(v["targetMm"])
        if cam is None:
            cam = nb.add_camera(scene.collection, "CAM_FARM", loc, tgt, float(v["lensMm"]))
            scene.camera = cam
        else:
            cam.location = loc
            cam.data.lens = float(v["lensMm"])
            nb.look_at(cam, tgt)
        lights = _rig_lights(scene, v["name"], tgt, views_globals)
        scene.render.filepath = os.path.join(out_dir, "farm-%s.png" % v["name"])
        # MANDATORY in background mode (see module docstring).
        scene.frame_set(scene.frame_current)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", scene.render.filepath)
        _kill(lights)
    if cam is not None:
        _kill([cam])


def main():
    out_dir = _out_dir(list(sys.argv))
    os.makedirs(out_dir, exist_ok=True)
    scene = bpy.context.scene
    root, stats = build_farm(scene)
    print("FARM-STATS objects=%s tris=%s views=%s" % (
        stats.get("objects"), stats.get("tris"), ",".join(stats.get("views", []))))
    # Same field calibration the node's own field shots use: Nishita sky whose
    # sun is the shared FIELD_SUN_* pair, 900x620 Cycles preview, AgX.
    nb.setup_world("#A8C4DC", float(os.environ.get("AGRI_SKY", "0.26")), mode="field")
    nb.setup_render(True)
    views_globals = farm_world._params().get("views")
    render_views(scene, out_dir, views_globals)
    print("PREVIEW-DONE", out_dir)


if __name__ == "__main__":
    main()
