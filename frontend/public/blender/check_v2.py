import bpy, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_v2_enclosure as V
V.main(['blender', '--', '/tmp/v2'])          # build only, no render
for name in ('v2Floor', 'v2Battery', 'v2Plate', 'v2DevKit', 'v2Gland0', 'v2Ant'):
    o = bpy.data.objects.get(name)
    if not o:
        print('MISSING', name); continue
    w = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print('BBOX %-11s x %7.1f..%7.1f  y %7.1f..%7.1f  z %7.1f..%7.1f'
          % (name, min(p.x for p in w), max(p.x for p in w),
             min(p.y for p in w), max(p.y for p in w),
             min(p.z for p in w), max(p.z for p in w)))
