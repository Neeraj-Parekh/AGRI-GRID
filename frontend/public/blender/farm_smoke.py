import bpy, sys, os, importlib.util, math
from mathutils import Vector
D = os.path.expanduser('~/agri-grid-3d'); sys.path.insert(0, D)
spec = importlib.util.spec_from_file_location('nb', os.path.join(D, 'build_agri_grid_node.py'))
nb = importlib.util.module_from_spec(spec); spec.loader.exec_module(nb)
import meshkit as mk, farm_world
M = nb.build_materials() if hasattr(nb, 'build_materials') else {}
C = getattr(nb, 'CONTRACT', {})
sc = bpy.context.scene
root = bpy.data.objects.new('FARM_ROOT', None); sc.collection.objects.link(root)
st = farm_world.build_environment(root, mk, M, C)
print('FARM-STATS', st if not isinstance(st, dict) else {k: st[k] for k in list(st)[:8]})
bb = st.get('bbox') if isinstance(st, dict) else None
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 900, 620
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.45, 0.6, 0.85, 1); bg.inputs[1].default_value = 1.1
sun = bpy.data.lights.new('SUN', 'SUN'); sun.energy = 4.0; sun.angle = math.radians(2.0)
so = bpy.data.objects.new('SUN', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(52), 0, math.radians(-40))
cam = bpy.data.cameras.new('C'); cam.lens = 32.0; cam.clip_start = 10; cam.clip_end = 200000
co = bpy.data.objects.new('CAM', cam); sc.collection.objects.link(co); sc.camera = co
tgt = Vector(bb[0][:]) if bb else Vector((0, 0, 0))
co.location = tgt + Vector((14, 20, 9)); 
d = tgt - co.location; co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
sc.render.filepath = '/tmp/farmtest/smoke.png'; os.makedirs('/tmp/farmtest', exist_ok=True)
bpy.ops.render.render(write_still=True); print('SMOKE-DONE')
