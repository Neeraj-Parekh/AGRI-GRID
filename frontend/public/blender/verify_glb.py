import bpy, os, sys
from mathutils import Vector
argv = sys.argv[sys.argv.index('--') + 1:]
glb, out = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
tris = 0
for o in meshes:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
cols = sum(1 for o in meshes if o.data.color_attributes)
tex = sum(1 for m in bpy.data.materials
          if m and m.use_nodes and any(n.type == 'TEX_IMAGE' and n.image
                                       for n in m.node_tree.nodes))
print('GLB %s: meshes %d tris %d | materials %d (%d textured) | COLOR layers on %d meshes | images %d'
      % (os.path.basename(glb), len(meshes), tris, len(bpy.data.materials), tex, cols,
         len(bpy.data.images)))
lo = [1e18] * 3; hi = [-1e18] * 3
for o in meshes:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        for i in range(3):
            lo[i] = min(lo[i], w[i]); hi[i] = max(hi[i], w[i])
ctr = Vector([(lo[i] + hi[i]) / 2 for i in range(3)])
rad = max(hi[i] - lo[i] for i in range(3))
print('bbox %.1f x %.1f x %.1f' % tuple(hi[i] - lo[i] for i in range(3)))
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'
sc.render.resolution_x, sc.render.resolution_y = 900, 620
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bgn = w.node_tree.nodes.get('Background')
if bgn:
    bgn.inputs[0].default_value = (0.5, 0.56, 0.64, 1); bgn.inputs[1].default_value = 1.1
sun = bpy.data.lights.new('S', 'SUN'); sun.energy = 4.0; sun.angle = 0.05
so = bpy.data.objects.new('S', sun); sc.collection.objects.link(so)
so.rotation_euler = (0.95, 0.0, -0.7)
cam = bpy.data.cameras.new('C'); cam.lens = 50; cam.clip_start = 1; cam.clip_end = rad * 20
co = bpy.data.objects.new('C', cam); sc.collection.objects.link(co); sc.camera = co
co.location = ctr + Vector((rad * 0.85, -rad * 1.15, rad * 0.65))
co.rotation_euler = (ctr - Vector(co.location)).to_track_quat('-Z', 'Y').to_euler()
os.makedirs(os.path.dirname(out), exist_ok=True)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDER', out)
