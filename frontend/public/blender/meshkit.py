"""Mesh construction kit for the AGRI-GRID Blender build.

WHY BMESH AND NOT bpy.ops.mesh.primitive_*
    The `primitive_*` operators build a unit-size mesh and carry the real size on
    `obj.scale`. A Bevel then runs in LOCAL space and is scaled non-uniformly by
    matrix_world, so a 2 mm bevel on a 160 x 110 x 75 box comes out 2 mm on one
    axis and 0.3 mm on another -- and a bevel that is supposed to read as a
    moulded radius instead reads as a sharp edge on two faces and a chamfer on
    the third. Every mesh here is built at REAL SIZE with an identity scale, so a
    bevel width means the same thing on every face.

    bmesh.ops.bevel is also a DATA operation: no operator context, no selection
    state, and none of the "silently did nothing" failure mode that
    bpy.ops.object.modifier_apply has.

WHY THE BOOLEANS STILL USE OPERATORS
    bmesh has no boolean in Blender 4.2. The modifier path is used, but wrapped
    so the two traps are impossible:
      1. modifier_apply no-ops unless the object is BOTH selected AND active.
      2. A DIFFERENCE that removed nothing looks exactly like success.
    `boolean()` checks the operator return AND verifies by enclosed volume.

COORDINATE FRAME
    Everything is millimetres in the JS Y-up frame, matching hardware.js:
    local x = width, local y = up, local z = depth. `place()` maps into Blender's
    Z-up world through the caller's parent rigid matrix.
"""

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
from math import radians

# --------------------------------------------------------------------------
# materials
# --------------------------------------------------------------------------


def hex_rgba(h, alpha=1.0):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)) + (alpha,)


def srgb_to_linear(c):
    """Blender's Principled Base Color is LINEAR; a hex swatch is sRGB.

    Assigning a hex value straight through makes every midtone read roughly one
    stop too bright, which is why the earlier renders had washed-out grey plastic
    that looked like untextured clay.
    """
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name, hexcol, rough, metal, bump=None, bump_scale=1.0,
             ior=1.45, coat=0.0):
    """A Principled material.

    `bump` is an optional (noise_detail, noise_strength) pair that adds a
    procedural surface irregularity. Real moulded ABS, galvanised steel and PVC
    all have a micro-texture; without it every surface reads as a perfect
    mathematical solid, which is the single biggest reason a CAD render looks
    like a toy.
    """
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'):
            nt.nodes.remove(n)

    bsdf = nt.nodes.get('Principled BSDF')
    rgb = hex_rgba(hexcol)
    bsdf.inputs['Base Color'].default_value = (
        srgb_to_linear(rgb[0]), srgb_to_linear(rgb[1]), srgb_to_linear(rgb[2]), 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if 'IOR' in bsdf.inputs:
        bsdf.inputs['IOR'].default_value = ior
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat
    if 'Coat Roughness' in bsdf.inputs:
        bsdf.inputs['Coat Roughness'].default_value = 0.25

    if bump:
        detail, strength = bump
        tex = nt.nodes.new('ShaderNodeTexNoise')
        tex.inputs['Scale'].default_value = bump_scale
        tex.inputs['Detail'].default_value = detail
        tex.location = (-620, -220)
        bmp = nt.nodes.new('ShaderNodeBump')
        bmp.inputs['Strength'].default_value = strength
        bmp.inputs['Distance'].default_value = 0.6
        bmp.location = (-320, -220)
        coord = nt.nodes.new('ShaderNodeTexCoord')
        coord.location = (-880, -220)
        nt.links.new(coord.outputs['Object'], tex.inputs['Vector'])
        nt.links.new(tex.outputs['Fac'], bmp.inputs['Height'])
        nt.links.new(bmp.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def text(name, body, size, mat, col, relief=0.0, tracking=1.0, align='CENTER'):
    """A legend as a MESH, from Blender's built-in font.

    A text object in Blender is a curve, and a curve is not a mesh: it cannot
    take a per-object material reliably through the exporters, its `extrude` is
    a bevel along the normal rather than a solid, and the manifest cannot
    measure it. So the curve is evaluated, converted, and deleted -- what lands
    in the scene is the legend's mesh with its material on it and nothing else.

    `relief` is the total thickness of the ink (or of the cut), split evenly
    either side of the text's own plane, so the caller decides how far the
    plane sits into or out of the surface it is drawn on. Coordinates are in
    the same JS frame as every other primitive: the text's own plane is the
    parent frame's xy plane, its normal is the parent's +z, and its up is the
    parent's +y.
    """
    cu = bpy.data.curves.new(name + '_cc', type='FONT')
    cu.body = body
    cu.size = size
    cu.align_x = align
    cu.align_y = 'CENTER'
    cu.extrude = relief / 2.0
    cu.space_character = tracking
    # The font's curve resolution. Blender's default of 12 turns a 1.3 mm
    # silkscreen legend into 6000 triangles; at 6 the glyph is indistinguishable
    # at any framing this model gets and the legend costs a quarter of that.
    cu.resolution_u = 6
    tmp = bpy.data.objects.new(name + '_cc', cu)
    col.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    me.name = name
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    bpy.data.objects.remove(tmp, do_unlink=True)
    bpy.data.curves.remove(cu)
    return ob


# --------------------------------------------------------------------------
# bmesh primitives -- all built at real size, identity object scale
# --------------------------------------------------------------------------


def _finish(bm, name, col, mat, bevel=0.0, segments=2, edges=None):
    if bevel > 0.0:
        geom = edges if edges else list(bm.edges)
        bmesh.ops.bevel(bm, geom=geom, offset=bevel, offset_type='OFFSET',
                        segments=segments, profile=0.5, affect='EDGES',
                        clamp_overlap=True)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    col.objects.link(obj)
    if mat is not None:
        me.materials.append(mat)
    return obj


def box(name, dims, mat, col, bevel=0.0, segments=2, corner_axis=None):
    """A rectangular solid, centred on its own origin.

    `corner_axis` bevels ONLY the four edges parallel to that axis, which is what
    a moulded junction box actually has: generous radius on the four corner
    uprights, a much tighter one on the rim.
    """
    dx, dy, dz = dims
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(dx, dy, dz), verts=bm.verts)
    edges = None
    if bevel > 0.0 and corner_axis:
        edges = [e for e in bm.edges
                 if abs((e.verts[0].co - e.verts[1].co).normalized().dot(
                     Vector({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[corner_axis]))) > 0.99]
    return _finish(bm, name, col, mat, bevel, segments, edges)


def cyl(name, dia, height, mat, col, axis='y', verts=48, bevel=0.0,
        segments=2, dia2=None, cap=True):
    """A cylinder (or a frustum when `dia2` is given), centred on its origin,
    with its axis on the named local axis."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=verts,
                          radius1=dia / 2.0,
                          radius2=(dia2 if dia2 is not None else dia) / 2.0,
                          depth=height)
    if axis == 'y':
        bmesh.ops.rotate(bm, verts=bm.verts,
                         matrix=Matrix.Rotation(radians(-90), 3, 'X'))
    elif axis == 'x':
        bmesh.ops.rotate(bm, verts=bm.verts,
                         matrix=Matrix.Rotation(radians(90), 3, 'Y'))
    elif axis != 'z':
        raise ValueError('axis must be x, y or z, got %r' % axis)
    return _finish(bm, name, col, mat, bevel, segments)


def tube(name, od, wall, height, mat, col, axis='y', verts=48, rim_bevel=0.0):
    """A hollow tube as a single watertight solid of revolution.

    Built by welding a rectangular cross-section around the axis rather than by
    subtracting one cylinder from another: a boolean leaves the two rims as
    coincident-ish faces that read as a hairline seam under a specular highlight,
    which is exactly where a viewer looks on a PVC pipe.
    """
    bm = bmesh.new()
    ro, ri = od / 2.0, od / 2.0 - wall
    half = height / 2.0
    # the cross-section walked around the axis: outer-bottom, outer-top,
    # inner-top, inner-bottom. One closed loop, so the rims come out as real
    # welded faces rather than two coincident cylinders.
    prof = [(ro, -half), (ro, half), (ri, half), (ri, -half)]
    ring = []
    for i in range(verts):
        a = 2.0 * 3.141592653589793 * i / verts
        ca, sa = __import__('math').cos(a), __import__('math').sin(a)
        vs = [bm.verts.new((r * ca, r * sa, zz)) for (r, zz) in prof]
        ring.append(vs)
    bm.verts.ensure_lookup_table()
    for i in range(verts):
        a = ring[i]
        b = ring[(i + 1) % verts]
        for k in range(4):
            k2 = (k + 1) % 4
            bm.faces.new((a[k], b[k], b[k2], a[k2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Rim edges only: those whose BOTH ends sit on a cap plane. Bevelling the
    # whole tube would round the bore as well, which no pipe has.
    rims = None
    if rim_bevel > 0.0:
        rims = [e for e in bm.edges
                if all(abs(abs(v.co.z) - half) < 1e-5 for v in e.verts)]
    if axis == 'y':
        bmesh.ops.rotate(bm, verts=bm.verts,
                         matrix=Matrix.Rotation(radians(-90), 3, 'X'))
    elif axis == 'x':
        bmesh.ops.rotate(bm, verts=bm.verts,
                         matrix=Matrix.Rotation(radians(90), 3, 'Y'))
    return _finish(bm, name, col, mat, rim_bevel, 2, rims)


def wedge(name, dims, mat, col, cut=None, bevel=0.0, segments=2):
    """A box with material removed by a plane, for gussets and taper noses.

    `cut` is (normal, offset) in the box's local frame: every vertex with
    dot(normal, v) > offset is clamped onto the plane. Cheaper and far more
    predictable than a boolean for a single slanted face.
    """
    dx, dy, dz = dims
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(dx, dy, dz), verts=bm.verts)
    if cut is not None:
        n, off = Vector(cut[0]).normalized(), cut[1]
        for v in bm.verts:
            d = n.dot(v.co) - off
            if d > 0:
                v.co -= n * d
    return _finish(bm, name, col, mat, bevel, segments)


def poly_prism(name, points, height, mat, col, axis='z', bevel=0.0, segments=2):
    """An extruded polygon, for the hex nut on a cable gland and the 8-sided
    pressure plates on a pole clamp."""
    bm = bmesh.new()
    h = height / 2.0
    bottom = [bm.verts.new((px, py, -h)) for (px, py) in points]
    top = [bm.verts.new((px, py, h)) for (px, py) in points]
    bm.faces.new(bottom[::-1])
    bm.faces.new(top)
    n = len(points)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bottom[i], bottom[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if axis == 'y':
        bmesh.ops.rotate(bm, verts=bm.verts,
                         matrix=Matrix.Rotation(radians(-90), 3, 'X'))
    elif axis == 'x':
        bmesh.ops.rotate(bm, verts=bm.verts,
                         matrix=Matrix.Rotation(radians(90), 3, 'Y'))
    return _finish(bm, name, col, mat, bevel, segments)


def hexagon(dia):
    import math
    return [(dia / 2.0 * math.cos(radians(60 * i)),
             dia / 2.0 * math.sin(radians(60 * i))) for i in range(6)]


# --------------------------------------------------------------------------
# booleans
# --------------------------------------------------------------------------


def volume(obj):
    """Enclosed volume in mm3, scale folded in so it reads in real millimetres."""
    me = obj.data
    v = 0.0
    for poly in me.polygons:
        vs = poly.vertices
        if len(vs) < 3:
            continue
        a = me.vertices[vs[0]].co
        b = me.vertices[vs[1]].co
        c = me.vertices[vs[2]].co
        v += a.dot(b.cross(c)) / 6.0
    return abs(v) * abs(obj.matrix_world.determinant())


def boolean(target, cutters, op='DIFFERENCE', expect_removal=True):
    """Subtract (or union) and BAKE, verifying that something actually happened.

    The two silent failure modes this closes:
      * bpy.ops.object.modifier_apply does nothing at all unless the object is
        BOTH selected AND active. Setting only view_layer.objects.active makes it
        look like it ran -- no exception, exit 0 -- while the mesh is untouched.
      * A DIFFERENCE whose cutter misses the target is indistinguishable from
        success by any means except measuring.
    """
    cutters = [c for c in cutters if c is not None]
    if not cutters:
        return target
    for cut in cutters:
        mod = target.modifiers.new('AGRI_bool', 'BOOLEAN')
        mod.operation = op
        mod.solver = 'EXACT'
        mod.object = cut
    before = volume(target)

    bpy.ops.object.select_all(action='DESELECT')
    target.select_set(True)
    bpy.context.view_layer.objects.active = target
    for mod in list(target.modifiers):
        if mod.type != 'BOOLEAN':
            continue
        res = bpy.ops.object.modifier_apply(modifier=mod.name)
        if 'FINISHED' not in res:
            raise RuntimeError('%s: boolean not applied (%r). The object must be '
                               'selected AND active.' % (target.name, res))
    after = volume(target)
    for cut in cutters:
        bpy.data.objects.remove(cut, do_unlink=True)

    if expect_removal and op == 'DIFFERENCE' and after >= before - 1.0:
        raise RuntimeError(
            '%s: boolean removed no material (%.1f -> %.1f mm3). The cutter does '
            'not overlap the target, or the operator no-opped.'
            % (target.name, before, after))
    if op == 'UNION' and after <= before + 1.0:
        raise RuntimeError(
            '%s: union added no material (%.1f -> %.1f mm3).' % (target.name, before, after))
    return target


def cutter(name, dims, col, parent_rigid, local_offset, bevel=0.0):
    """A throwaway solid used only as a boolean operand, in the parent's frame."""
    obj = box(name, dims, None, col, bevel=bevel, segments=2)
    obj.matrix_world = parent_rigid @ Matrix.Translation(local_offset)
    return obj


def cutter_cyl(name, dia, height, col, parent_rigid, local_offset, axis='z',
               verts=48):
    obj = cyl(name, dia, height, None, col, axis=axis, verts=verts)
    obj.matrix_world = parent_rigid @ Matrix.Translation(local_offset)
    return obj


# --------------------------------------------------------------------------
# transforms
# --------------------------------------------------------------------------

ROOT_M = Matrix.Rotation(radians(90), 4, 'X')
"""JS frame is Y-up, Blender is Z-up. +90 about X maps JS +Y onto Blender +Z.

The -90 used in an earlier build maps JS +Y onto Blender -Z, which silently
buried the whole node: the water plane ended up above the geometry and every
camera framed empty ground.
"""


def rigid_of(matrix):
    """The rotation+translation part of a matrix, scale stripped.

    Children must inherit a RIGID parent, not a scaled one. Stashing
    obj.matrix_world as the parent bakes the parent's size in and every child
    inherits it, so scales compound -- the lid came out exactly 160x too large,
    its parent's width.
    """
    loc, rot, _scale = matrix.decompose()
    m = rot.to_matrix().to_4x4()
    m.translation = loc
    return m


def place(obj, pos, rot=(0, 0, 0), parent=None, extra=None):
    """Place using millimetre coordinates in the JS Y-up frame.

    Returns the object's rigid world matrix, which callers must use as the
    parent for children.
    """
    base = ROOT_M if parent is None else parent
    m = base @ Matrix.Translation(Vector(pos)) @ Euler(
        [radians(a) for a in rot]).to_matrix().to_4x4()
    if extra is not None:
        m = m @ extra
    obj.matrix_world = m
    return rigid_of(m)


def local_rigid(obj):
    return rigid_of(obj.matrix_world)


def mirror_x(obj, parent_rigid):
    """Mirror about the parent frame's YZ plane.

    new_world = parent @ Mirror @ parent^-1 @ old_world, which is the same as
    parent @ Mirror @ local -- i.e. reflect the part inside its own frame and
    leave the parent where it is. Used for the left/right pairs of hinges,
    latches and clamp ears that a real box has.

    A negative-determinant matrix flips the face winding, so the normals are
    recalculated; otherwise the mirrored half renders inside-out and reads as a
    black hole in the surface.
    """
    p = parent_rigid
    m = p @ Matrix.Diagonal((-1.0, 1.0, 1.0, 1.0)) @ p.inverted() @ obj.matrix_world
    obj.matrix_world = m
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return obj
