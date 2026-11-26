#!/usr/bin/env python3
"""AGRI-GRID field node -- bake the procedural surfaces into the GLB.

WHY THIS EXISTS
    The node's materials are procedural: two stochastic bump stages and a
    roughness wander, all authored as node graphs on world/object millimetres.
    Cycles renders them correctly, but a glTF file can only carry base colour,
    metallic and roughness FACTORS plus textures -- so the shipped .glb was
    flat and the viewer showed coloured plastic instead of surfaces.

HOW THIS SOLVES IT, AND WHY THIS WAY
    1. TILED MATERIAL CARDS, one texture set per material, not per-object
       atlases. The detail is procedural, not UV-dependent, so a 256 mm card
       with the material on it is enough. Detail that is NOT tileable is
       deliberately absent from the cards and lives in vertex colours (5).
    2. TILEABILITY BY A 4D TORUS. Blender's noise is not periodic, and a card
       baked with it tiles with a visible seam. Each noise/Voronoi node in the
       bake copy of a material is therefore fed a 4D coordinate whose 3D part
       walks a circle as u sweeps and whose W walks a second circle as v
       sweeps -- a 2-torus. Any function of that coordinate is periodic in
       both u and v, so the baked square wraps EXACTLY (the report measures
       the seam gradient against the interior gradient to prove it).
       The radii come from each node's own Scale and the card size, so the
       contract's millimetre frequencies are preserved verbatim.
    3. UVs BY WORLD-SCALE CUBE PROJECTION (per-face dominant world axis,
       handedness fixed so u x v = the outward face normal). Texel density is
       1 mm/texel for every textured material: UV = world_mm / tile_mm and
       tile_mm = resolution x TEXEL_MM. Large surfaces get larger tiles
       (hero set), never a different texel size.
    4. BAKES ARE CYCLES BAKES of the REAL chain: NORMAL (tangent space, the
       bump chain as it renders) and ROUGHNESS (the same noise average and
       map-range the shader renders through). The two are packed into
       normal.png and orm.png (R = AO = 1, G = roughness, B = metallic).
       Albedo is NOT baked: no base colour in this build varies across a
       surface (see 5), so the glTF baseColorFactor is exact by itself.
       The bake runs at --bake-ss times the shipped resolution and is box
       filtered down, because the contract's fine stage (0.3-0.8 mm) is at or
       below one texel at 1 mm/texel: the camera's antialiasing integrates it
       into a sheen, and a one-sample-per-texel bake would instead turn it
       into black-and-white dither (BAKE_SS).
    5. WORLD-SPACE GRIME AND PER-OBJECT VARIATION GO TO VERTEX COLOURS
       (COLOR_0). Both are functions of world position / object identity, so
       no tile can carry them. The mask math is mirrored from the build
       (surface_grime / surface_variation) per vertex:
         grime = cover * sqrt(max(nz,0)) * heightRamp(z) * patchNoise(p)
         vcol  = lerp(base, dust, grime) / factor
       glTF multiplies COLOR_0 into the base colour, so where a mix would
       BRIGHTEN a surface (dust over black plastic), the exported
       baseColorFactor is raised to the component-wise max(base, dust) and
       the vertex colour multiplies DOWN from it. The result of
       factor * COLOR_0 reproduces the render's lerp exactly.
       NOTE: surface_grime's own bump (its 1.2 mm powder) is not tileable
       either; it is not carried into the GLB. Everything else is.

RUN
    blender -b --factory-startup --python bake_for_glb.py -- \
        [--build-dir DIR] [--out DIR] [--rev2] [--explode]
        [--texel-mm 1.0] [--tile-mm 256] [--tile-mm-hero 512]
        [--hero-mats a,b,c] [--bake-samples 16] [--bake-ss 2]
        [--textures-dir DIR] [--budget-mb 15]

    --build-dir      directory holding build_agri_grid_node.py, meshkit.py,
                     farm_world.py and mechanical-contract.json (default: the
                     directory this script sits in). The build is imported
                     from there; this script never edits it.
    --explode        build + export the exploded variant
                     (agri-grid-node-exploded.glb). The exploded node needs a
                     separate process for the same reason the build's own
                     --explode does: build() creates the objects.
    --textures-dir   skip baking and reuse PNGs from this directory (the
                     second, exploded run reuses the first run's textures so
                     the two GLBs cannot disagree).
    --budget-mb      warn if the GLB lands above this.

    Writes <out>/agri-grid-node[-exploded].glb, <out>/textures/*.png and
    <out>/bake-report[-exploded].json (the variant keeps its own report: the
    --textures-dir run has no seam numbers to record and must not overwrite the
    run that measured them). Re-runnable: every output is overwritten.
"""

import hashlib
import json
import os
import sys
import time
from math import pi

import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils import noise as mnoise  # noqa: E402

TWO_PI = 2.0 * pi

# The bake target's margin and the wrap extension that replaces it. A tileable
# bake wants a WRAPPED margin (the continuation of the opposite edge), not an
# extended one; the bake writes an extended margin and these many pixels of it
# are overwritten with the wrapped rows/columns afterwards.
BAKE_MARGIN_PX = 8
WRAP_PX = 8

# Supersampling factor: bake at res*BAKE_SS and box-filter down. The contract's
# fine stage runs 0.3-0.8 mm, which is AT or BELOW one texel at the 1 mm/texel
# density, and Cycles evaluates the shader once per bake texel, so a 1x bake
# turns the fine stage into per-texel black-and-white dither (0.25 mm of bump
# depth on 0.6 mm features is a steep slope) that reads as sand on the finished
# part. The render never shows that dither because the camera's own antialiasing
# integrates the fine stage into a sheen; the bake has to integrate it the same
# way. 2x2 is the cheap half of that (the coarse stage, 2-30 mm, is resolved
# either way); raise it if a future texel density resolves the fine stage.
BAKE_SS = 2

# Binomial passes over the NORMAL map after the box-down (see smooth_normal).
# 2 = sigma of one texel. The roughness map is deliberately NOT smoothed: its
# wander is the point of the contract's roughRange, and it has no direction to
# get wrong.
NORMAL_SMOOTH = 2

# Family names whose stochastic structure is deliberately not carried into a
# texture: inked legends (structure is below the stroke width of the text) and
# glass/polymer optics (roughRange 0.03, depth 0.02 mm). Their factors carry
# them, which is what the render shows at any scale they are read at.
SKIP_FAMILIES = ('legendInk', 'glassPolymer')

# The four materials that fill the most frame area in the release views (the
# enclosure, the mast, the stilling tube, the darker enclosure parts). They get
# --tile-mm-hero (a larger tile, same 1 mm/texel) so the coarse noise does not
# visibly repeat across a 2 m pole.
DEFAULT_HERO_MATS = ('absGrey', 'absGreyDeep', 'galvSteel', 'pvcPipe')


# ---------------------------------------------------------------------------
# plumbing
# ---------------------------------------------------------------------------


def parse_args(argv):
    import argparse
    p = argparse.ArgumentParser(prog='bake_for_glb.py')
    here = os.path.dirname(os.path.abspath(__file__))
    p.add_argument('--build-dir', default=here)
    p.add_argument('--out', default=None)
    p.add_argument('--rev2', action='store_true')
    p.add_argument('--explode', action='store_true')
    p.add_argument('--texel-mm', type=float, default=1.0)
    p.add_argument('--tile-mm', type=float, default=256.0)
    p.add_argument('--tile-mm-hero', type=float, default=512.0)
    p.add_argument('--hero-mats', default=','.join(DEFAULT_HERO_MATS))
    p.add_argument('--bake-samples', type=int, default=16)
    p.add_argument('--bake-ss', type=int, default=BAKE_SS)
    p.add_argument('--normal-smooth', type=int, default=NORMAL_SMOOTH)
    p.add_argument('--textures-dir', default=None)
    p.add_argument('--budget-mb', type=float, default=15.0)
    a = p.parse_args(argv)
    a.build_dir = os.path.abspath(a.build_dir)
    a.out = os.path.abspath(a.out or os.path.join(a.build_dir, 'out'))
    a.hero_mats = tuple(s for s in a.hero_mats.split(',') if s)
    return a


def md5_file(path):
    with open(path, 'rb') as fh:
        return hashlib.md5(fh.read()).hexdigest()


def import_build(build_dir):
    """Import the build module from `build_dir` and report its provenance."""
    if build_dir not in sys.path:
        sys.path.insert(0, build_dir)
    import build_agri_grid_node as B
    files = ('build_agri_grid_node.py', 'meshkit.py', 'farm_world.py',
             'mechanical-contract.json', 'farm-world.json')
    md5s = {f: md5_file(os.path.join(build_dir, f)) for f in files
            if os.path.exists(os.path.join(build_dir, f))}
    return B, md5s


# ---------------------------------------------------------------------------
# bake cards and material bake copies
# ---------------------------------------------------------------------------


def make_card(col):
    """A 2 x 2 unit plane, UV 0..1, the bake target for every material.

    Built with bmesh, not primitive_plane_add: no operator context, and the
    UVs are written from the vertex coordinates so the card and the UV
    convention cannot drift apart.
    """
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1.0)
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for l in f.loops:
            l[uvl].uv = (l.vert.co.x * 0.5 + 0.5, l.vert.co.y * 0.5 + 0.5)
    me = bpy.data.meshes.new('AGRI_bake_card')
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new('AGRI_bake_card', me)
    col.objects.link(obj)
    return obj


def torus_feed(nt, sep, node, scale, tile_mm, stretch_z):
    """Feed a Noise/Voronoi node a 4D torus coordinate periodic over the card.

    q(u,v) = (Rx cos 2pi u, Rx sin 2pi u, Rz cos 2pi v), W = Rz sin 2pi v
    with Rx = scale * tile_mm / 2pi and Rz = Rx * stretch_z. A sweep of u or v
    is then a closed walk in the noise's input space of exactly `tile_mm`
    millimetres of world at the contract's own frequency `scale`, so the baked
    square wraps on both axes for ANY fractal built on this coordinate.
    """
    def math(op, a, b=None):
        n = nt.nodes.new('ShaderNodeMath')
        n.operation = op
        for sock, val in ((n.inputs[0], a), (n.inputs[1], b)):
            if val is None:
                continue
            if isinstance(val, (int, float)):
                sock.default_value = val
            else:
                nt.links.new(val, sock)
        return n

    au = math('MULTIPLY', sep.outputs['X'], TWO_PI)
    av = math('MULTIPLY', sep.outputs['Y'], TWO_PI)
    cu = math('COSINE', au.outputs['Value'])
    su = math('SINE', au.outputs['Value'])
    cv = math('COSINE', av.outputs['Value'])
    sv = math('SINE', av.outputs['Value'])
    rx = scale * tile_mm / TWO_PI
    rz = rx * stretch_z
    comb = nt.nodes.new('ShaderNodeCombineXYZ')
    for sock, src, radius in (('X', cu, rx), ('Y', su, rx), ('Z', cv, rz)):
        nt.links.new(math('MULTIPLY', src.outputs['Value'],
                          radius).outputs['Value'], comb.inputs[sock])
    w = math('MULTIPLY', sv.outputs['Value'], rz)
    if node.type == 'TEX_VORONOI':
        node.voronoi_dimensions = '4D'
    else:
        node.noise_dimensions = '4D'
    nt.links.new(comb.outputs['Vector'], node.inputs['Vector'])
    nt.links.new(w.outputs['Value'], node.inputs['W'])


def author_bake_material(B, key, family_spec, tile_mm, name):
    """The material as the RENDER has it, minus grime/variation, plus torus.

    Built by replaying the build's own calls (meshkit material with the
    PALETTE's bump pair, then surface_stochastic with the contract's family
    spec) rather than by copying the finished material: the finished one has
    grime and variation blended into its base colour and a world-space bump on
    top of its normal chain, and unpicking that by hand is how a bake copy
    silently stops matching the render.
    """
    hexcol, rough, metal, bump, scale = B.PALETTE[key]
    mat = B.mk.material(name, hexcol, rough, metal, bump=bump, bump_scale=scale)
    B.surface_stochastic(mat, family_spec)

    nt = mat.node_tree
    # surface_stochastic maps Object coordinates through one Mapping node; its
    # Z scale is the contract's stretchZ (draw lines along the object's axis).
    stretch_z = 1.0
    for n in nt.nodes:
        if n.type == 'MAPPING':
            stretch_z = n.inputs['Scale'].default_value[2]
    # Drop the build's Object-coordinate chains BEFORE adding a UV source: every
    # Noise/Voronoi below is re-fed from the UV torus, and a Mapping or TexCoord
    # left alive can only be reached by a node the feed loop missed. Doing the
    # removal first is not a style choice -- bpy node wrappers do not survive
    # node creation, so an `n is not tex` test written to protect this file's
    # own TexCoord deletes it instead, leaving the SeparXYZ unlinked and every
    # bake constant at UV (0,0). That is what a flat first bake looked like.
    for n in [n for n in nt.nodes if n.type in ('TEX_COORD', 'MAPPING')]:
        nt.nodes.remove(n)
    # One UV source for every fed node.
    tex = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tex.outputs['UV'], sep.inputs['Vector'])
    fed = 0
    for n in list(nt.nodes):
        if n.type not in ('TEX_NOISE', 'TEX_VORONOI'):
            continue
        s = n.inputs['Scale'].default_value
        # The base bump (meshkit's own noise) is anchored to Object space and
        # its scale is the PALETTE's gloss number: mm-scale features far below
        # the texel, kept so the chain is the chain.
        torus_feed(nt, sep, n, s, tile_mm, stretch_z)
        fed += 1
    if fed == 0:
        raise RuntimeError('bake: %s has no noise node to feed' % key)
    return mat


# ---------------------------------------------------------------------------
# baking
# ---------------------------------------------------------------------------


def image_pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def set_pixels(img, arr):
    img.pixels.foreach_set(arr.reshape(-1).astype(np.float32))
    img.update()


def wrap_extend(arr, m):
    """Replace the outer m-pixel margin with the wrapped opposite interior.

    A tileable texture wants its margin to be the CONTINUATION of the tile,
    which for a periodic square means the opposite edge's interior (corners
    take the diagonal-opposite interior). `core` stops the first copy from
    being read back by the second.
    """
    core = arr.copy()
    arr[:m, :] = core[-m:, :]
    arr[-m:, :] = core[:m, :]
    arr[:, :m] = core[:, -m:]
    arr[:, -m:] = core[:, :m]
    return arr


def seam_ratio(arr, chan):
    """Edge-adjacency vs interior-adjacency for one channel. ~1 means the
    texture is as continuous across the tile boundary as inside it."""
    edge = np.abs(arr[:, 0, chan] - arr[:, -1, chan]).mean()
    inner = np.abs(arr[:, 1, chan] - arr[:, 2, chan]).mean()
    return float(edge / max(inner, 1e-9)), float(edge), float(inner)


def box_down(arr, ss):
    """Box-filter an (h, w, c) array by an integer factor."""
    h, w = arr.shape[0] // ss, arr.shape[1] // ss
    return arr[:h * ss, :w * ss].reshape(h, ss, w, ss, arr.shape[2]).mean((1, 3))


def box_down_normal(arr, ss):
    """Box-filter a tangent-space normal map: average the VECTORS, then put the
    result back on the unit sphere. Averaging the encoded [0,1] components and
    leaving them there would scale the mean normal inward (z short of 1, so the
    surface reads flatter than the heights it came from)."""
    a = box_down(arr, ss)
    v = a[..., :3] * 2.0 - 1.0
    v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)
    a[..., :3] = v * 0.5 + 0.5
    return a


def smooth_normal(arr, passes):
    """Periodic (1,2,1)-per-axis binomial blur of a tangent normal map.

    Applied after box_down_normal, because supersampling alone still leaves the
    fine stage's residue at about twice the grain the release render's own
    antialiasing leaves: the render averages the sub-texel stage over a pixel,
    the bake averages it over a texel, and a texel here is twice a pixel of the
    release framing. Two passes (sigma = 1 texel = 1 mm) take the grain to that
    level and are two orders of magnitude below the coarse stage (2-30 mm) this
    map exists to carry. The blur is np.roll-based, i.e. it WRAPS, so it cannot
    punch a seam into a texture whose tileability the torus just guaranteed.
    """
    v = arr[..., :3] * 2.0 - 1.0
    for _ in range(passes):
        acc = np.zeros_like(v)
        for ax in (0, 1):
            for shift, wgt in ((-1, 0.25), (0, 0.5), (1, 0.25)):
                acc += wgt * np.roll(v, shift, axis=ax)
        v = acc * 0.5
    v /= np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)
    arr[..., :3] = v * 0.5 + 0.5
    return arr


def bake_material(card, mat, res, out_dir, samples, report, ss=BAKE_SS,
                  smooth=NORMAL_SMOOTH):
    """Bake NORMAL and ROUGHNESS from `mat` on `card`; write the two PNGs.

    The bake runs at res*ss and is box-filtered down to res (see BAKE_SS): one
    sample per shipped texel is not enough for a fine stage that lives below the
    texel, and the filter is over the TILE, so the wrap the torus guarantees
    survives it.
    """
    card.data.materials.clear()
    card.data.materials.append(mat)
    nt = mat.node_tree
    bsdf = nt.nodes.get('Principled BSDF')

    res_hi = res * ss
    bpy.context.scene.cycles.samples = samples
    bpy.ops.object.select_all(action='DESELECT')
    card.select_set(True)
    bpy.context.view_layer.objects.active = card

    tags = {}
    for kind, name in (('NORMAL', 'normal'), ('ROUGHNESS', 'rough')):
        img = bpy.data.images.new('bake_%s_%s' % (mat.name, name),
                                  res_hi, res_hi, alpha=False,
                                  float_buffer=False, is_data=True)
        node = nt.nodes.new('ShaderNodeTexImage')
        node.image = img
        for n in nt.nodes:
            # == compares the node's data pointer; `is` does not survive node
            # creation, which would leave every node deselected here.
            n.select = (n == node)
        nt.nodes.active = node
        kw = dict(type=kind, margin=max(BAKE_MARGIN_PX, WRAP_PX * ss),
                  use_clear=True)
        if kind == 'NORMAL':
            kw['normal_space'] = 'TANGENT'
        bpy.ops.object.bake(**kw)
        arr = image_pixels(img)
        nt.nodes.remove(node)
        tags[name] = (img, arr)
        bpy.data.images.remove(img)

    # ---- normal: filtered, wrapped and saved ------------------------------
    _, n_arr = tags['normal']
    if ss > 1:
        n_arr = box_down_normal(n_arr, ss)
    if smooth:
        n_arr = smooth_normal(n_arr, smooth)
    # Seam metric BEFORE the wrap, on the raw bake: the wrap replaces the outer
    # WRAP_PX columns with values 2*WRAP_PX-1 pixels away, so measuring the
    # wrapped array would compare a 15 px step against a 1 px one and report a
    # three-fold "seam" that is pure autocorrelation. Adjacent-across-the-wrap
    # vs adjacent-inside is the like-for-like test.
    report['normal_seam_ratio'] = seam_ratio(n_arr, 0)
    n_arr = wrap_extend(n_arr, WRAP_PX)
    n_out = bpy.data.images.new('AGRI_%s_normal' % mat.name, res, res,
                                alpha=False, float_buffer=False, is_data=True)
    set_pixels(n_out, n_arr)
    n_path = os.path.join(out_dir, '%s_normal.png' % mat.name)
    n_out.filepath_raw = n_path
    n_out.file_format = 'PNG'
    n_out.save()
    bpy.data.images.remove(n_out)

    # ---- orm: R=1 (AO unused, no camera bake), G=roughness, B=metallic ---
    _, r_arr = tags['rough']
    if ss > 1:
        r_arr = box_down(r_arr, ss)
    metal = float(bsdf.inputs['Metallic'].default_value)
    o_arr = np.ones_like(r_arr)
    o_arr[..., 1] = r_arr[..., 0]
    o_arr[..., 2] = metal
    report['rough_seam_ratio'] = seam_ratio(o_arr, 1)  # raw, before the wrap
    o_arr = wrap_extend(o_arr, WRAP_PX)
    o_out = bpy.data.images.new('AGRI_%s_orm' % mat.name, res, res,
                                alpha=False, float_buffer=False, is_data=True)
    set_pixels(o_out, o_arr)
    o_path = os.path.join(out_dir, '%s_orm.png' % mat.name)
    o_out.filepath_raw = o_path
    o_out.file_format = 'PNG'
    o_out.save()
    bpy.data.images.remove(o_out)
    report['rough_range'] = [float(o_arr[WRAP_PX:-WRAP_PX, :, 1].min()),
                             float(o_arr[WRAP_PX:-WRAP_PX, :, 1].max())]
    return n_path, o_path


# ---------------------------------------------------------------------------
# UVs: world-scale cube projection
# ---------------------------------------------------------------------------

# Dominant axis -> (u axis, v axis) with u x v = the outward normal, v picked
# vertical (world Z) on every wall so the baked stretchZ draw lines run the
# way rain does. Top and bottom faces use world XY.
CUBE_AXES = {
    (1, 0, 0): ((0, 1, 0), (0, 0, 1)),
    (-1, 0, 0): ((0, 0, 1), (0, 1, 0)),
    (0, 1, 0): ((-1, 0, 0), (0, 0, 1)),
    (0, -1, 0): ((1, 0, 0), (0, 0, 1)),
    (0, 0, 1): ((1, 0, 0), (0, 1, 0)),
    (0, 0, -1): ((0, 1, 0), (1, 0, 0)),
}


def dominant_axis(n):
    ax, ay, az = (abs(n[0]), abs(n[1]), abs(n[2]))
    if az >= ax and az >= ay:
        return (0, 0, 1 if n[2] >= 0 else -1)
    if ax >= ay:
        return (1 if n[0] >= 0 else -1, 0, 0)
    return (0, 1 if n[1] >= 0 else -1, 0)


def assign_uvs(obj, tile_of_mat, default_tile):
    """Per-face dominant-axis projection at world millimetres / tile_mm."""
    me = obj.data
    mw = obj.matrix_world
    uvl = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    uvl.active = True
    uvl.active_render = True
    tiles = [tile_of_mat.get(slot.material.name, default_tile)
             for slot in obj.material_slots] or [default_tile]
    for poly in me.polygons:
        n = (mw.to_3x3() @ poly.normal)
        u_ax, v_ax = CUBE_AXES[dominant_axis(n)]
        tile = tiles[min(poly.material_index, len(tiles) - 1)]
        for li in poly.loop_indices:
            w = mw @ me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (
                sum(a * b for a, b in zip(u_ax, w)) / tile,
                sum(a * b for a, b in zip(v_ax, w)) / tile)


# ---------------------------------------------------------------------------
# vertex colours: the grime + variation maths, mirrored
# ---------------------------------------------------------------------------


def shader_noise_fac(p, detail, roughness):
    """The ShaderNodeTexNoise Fac, as a Python fractal.

    Mirrors the node's own parameters (Detail, Roughness = octave count and
    amplitude decay); the basis is mathutils' Perlin rather than the SVM's, so
    adjacent samples agree statistically, not bit for bit -- which is the only
    thing a per-vertex sampling of a sub-millimetre field can agree on.
    """
    amp, freq, total, norm = 1.0, 1.0, 0.0, 0.0
    for _ in range(max(1, int(round(detail)))):
        total += amp * mnoise.noise(p * freq)
        norm += amp
        amp *= roughness
        freq *= 2.0
    return 0.5 + 0.5 * (total / norm)


def clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def object_random(name):
    """Object Info's Random, as a stable function of the object's name."""
    return int.from_bytes(hashlib.md5(name.encode()).digest()[:4], 'big') / 2.0 ** 32


def lerp3(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def paint_object(obj, base, dust, factor, grime, use_grime, spread, var):
    """Write COLOR_0: lerp to dust where grime lands, tone per object."""
    me = obj.data
    mw = obj.matrix_world
    m3 = mw.to_3x3()
    attr = me.color_attributes.get('Color')
    if attr is None:
        attr = me.color_attributes.new(name='Color', type='FLOAT_COLOR',
                                       domain='CORNER')
    rand = object_random(obj.name)
    vcols = []
    low, high = grime['lowMm'], grime['highMm']
    cover, grain = grime['cover'], grime['grainMm']
    for v in me.vertices:
        col = [1.0, 1.0, 1.0]
        if use_grime:
            nz = (m3 @ v.normal).z
            w = mw @ v.co
            h = 0.35 + 0.65 * clamp01((w.z - low) / (high - low))
            patch = clamp01((shader_noise_fac(w / grain, 5.0, 0.6) - 0.3) / 0.4)
            amount = cover * (max(nz, 0.0) ** 0.5) * h * patch
            mixed = lerp3(base, dust, amount)
            col = [clamp01(mixed[i] / factor[i]) for i in range(3)]
        if var and base is not None:
            # vcol = (down + rand*(up-down)) / (1+spread), because the exported
            # baseColorFactor for a variation material is base*(1+spread).
            tone = ((1.0 - spread) + rand * (2.0 * spread)) / (1.0 + spread)
            col = [col[i] * tone for i in range(3)]
        vcols.append(col)
    for poly in me.polygons:
        for li in poly.loop_indices:
            c = vcols[me.loops[li].vertex_index]
            attr.data[li].color = (c[0], c[1], c[2], 1.0)
    idx = me.color_attributes.find('Color')
    if idx >= 0:
        me.color_attributes.active_color_index = idx
        me.color_attributes.render_color_index = idx


# ---------------------------------------------------------------------------
# export materials
# ---------------------------------------------------------------------------


def rebuild_export_material(B, mat, key, textured, normal_img, orm_img,
                            base, factor):
    """Replace a built material's graph with the glTF-shaped one, in place.

    In place so object names, slot order and material names survive: the GLB
    keeps the same material names it shipped with. The graph is the canonical
    one the exporter understands: constant Base Color, an image through a
    Normal Map node, and one image through Separate Color with G -> Roughness
    and B -> Metallic (its R -> the glTF Material Output group's Occlusion, so
    the ORM trio is declared, with AO written as 1 where no bake produced it).
    """
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    out.location = (300, 0)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (0, 0)
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    hexcol, rough, metal, _, _ = B.PALETTE[key]
    bsdf.inputs['Base Color'].default_value = (*base, 1.0)
    bsdf.inputs['Roughness'].default_value = 1.0 if textured else rough
    bsdf.inputs['Metallic'].default_value = 1.0 if textured else metal
    if 'IOR' in bsdf.inputs:
        bsdf.inputs['IOR'].default_value = 1.45
    fin = B.CONTRACT['finishes']
    if key in fin:
        B.apply_finish(mat, fin[key], key)
    if key == 'oledLit':
        bsdf.inputs['Emission Color'].default_value = (0.14, 0.32, 1.0, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 1.6

    if textured:
        tex_n = nt.nodes.new('ShaderNodeTexImage')
        tex_n.image = normal_img
        tex_n.location = (-600, 300)
        nmap = nt.nodes.new('ShaderNodeNormalMap')
        nmap.location = (-300, 300)
        nmap.inputs['Strength'].default_value = 1.0
        nt.links.new(tex_n.outputs['Color'], nmap.inputs['Color'])
        nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])

        tex_o = nt.nodes.new('ShaderNodeTexImage')
        tex_o.image = orm_img
        tex_o.location = (-600, 0)
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        sep.location = (-300, 0)
        nt.links.new(tex_o.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
        nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
        grp = nt.nodes.get('glTF Material Output')
        if grp is None:
            g = bpy.data.node_groups.get('glTF Material Output')
            if g is None:
                g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
                g.interface.new_socket('Occlusion', in_out='INPUT')
            grp = nt.nodes.new('ShaderNodeGroup')
            grp.node_tree = g
            grp.name = 'glTF Material Output'
        nt.links.new(sep.outputs['Red'], grp.inputs['Occlusion'])
    return mat


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------


def curve_products_to_mesh(col):
    """Evaluate the product CURVE objects (the two wire looms) to meshes.

    The exporter would evaluate them anyway; doing it one step earlier is what
    lets the pipeline give them UVs -- a curve has no mesh to carry a UV layer,
    and a textured material on a UV-less mesh exports a texture the viewer
    cannot map. Geometry is the SAME evaluated mesh the exporter would write,
    under the same object name.
    """
    converted = []
    for o in list(col.objects):
        if o.type != 'CURVE' or o.name.startswith(('ctx_', 'CAM_', 'LIGHT')):
            continue
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        name, mw = o.name, o.matrix_world.copy()
        colls = list(o.users_collection)
        bpy.data.objects.remove(o, do_unlink=True)
        me.name = name
        new = bpy.data.objects.new(name, me)
        for c in colls:
            c.objects.link(new)
        new.matrix_world = mw
        converted.append(name)
    return converted


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    args = parse_args(argv)
    t0 = time.time()
    report = {'args': vars(args), 'blender': bpy.app.version_string,
              'textures': {}, 'warnings': []}

    B, md5s = import_build(args.build_dir)
    report['build_files_md5'] = md5s

    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.context.scene.collection
    rev = 'v2' if args.rev2 else 'rev1'
    explode = float(B.CONTRACT['render']['explodeStepMm']) if args.explode else 0.0
    col, g = B.build_grouped(rev, explode)
    report['layout'] = {k: round(v, 2) for k, v in g.items()}
    report['curves_to_mesh'] = curve_products_to_mesh(col)

    product = B.product_objects(col)
    meshes = [o for o in product if o.type == 'MESH']
    curves = [o for o in product if o.type != 'MESH']
    if curves:
        report['warnings'].append(
            'product set holds %d non-mesh objects: %s'
            % (len(curves), ', '.join(sorted(o.name for o in curves)[:8])))
    report['product_meshes'] = len(meshes)
    print('PRODUCT meshes=%d curves=%d' % (len(meshes), len(curves)))

    # ---- what gets a texture ---------------------------------------------
    used = {}
    for o in meshes:
        for slot in o.material_slots:
            if slot.material is not None:
                used.setdefault(slot.material.name, slot.material)
    fam_of = {}
    for fam, spec in B.CONTRACT['surfaces'].items():
        if fam.startswith('$'):
            continue
        for k in spec['mats']:
            fam_of[k] = (fam, spec)
    textured = {}
    for name in sorted(used):
        key = name.replace('AGRI_', '', 1)
        if key not in fam_of:
            continue
        fam, spec = fam_of[key]
        if fam in SKIP_FAMILIES:
            continue
        tile = args.tile_mm_hero if key in args.hero_mats else args.tile_mm
        res = int(round(tile / args.texel_mm))
        textured[key] = {'material': name, 'family': fam, 'tile_mm': tile,
                         'res': res}
    print('TEXTURED %d materials: %s'
          % (len(textured), ', '.join(sorted(textured))))

    tex_dir = os.path.join(args.out, 'textures')
    os.makedirs(tex_dir, exist_ok=True)
    bpy.context.scene.render.engine = 'CYCLES'
    bpy.context.scene.cycles.device = 'CPU'
    bpy.context.scene.cycles.use_denoising = False
    card = None if args.textures_dir else make_card(bpy.context.scene.collection)

    # ---- bake (or reuse) --------------------------------------------------
    for key, t in sorted(textured.items()):
        # One stem for both paths: the files a bake run writes and the files a
        # --textures-dir run reads have to be the same names, which is exactly
        # what a second, hand-written pattern in the reuse branch gets wrong.
        stem = 'AGRI_bake_%s' % key
        t['normal_png'] = os.path.join(tex_dir, '%s_normal.png' % stem)
        t['orm_png'] = os.path.join(tex_dir, '%s_orm.png' % stem)
        if args.textures_dir:
            src = args.textures_dir
            t['normal_png'] = os.path.join(src, '%s_normal.png' % stem)
            t['orm_png'] = os.path.join(src, '%s_orm.png' % stem)
            missing = [p for p in (t['normal_png'], t['orm_png'])
                       if not os.path.exists(p)]
            if missing:
                raise RuntimeError('--textures-dir has no %s'
                                   % ', '.join(os.path.basename(m)
                                               for m in missing))
            t['reused'] = True
        else:
            fam_spec = fam_of[key][1]
            bmat = author_bake_material(B, key, fam_spec, t['tile_mm'], stem)
            sub = {}
            n_path, o_path = bake_material(card, bmat, t['res'], tex_dir,
                                           args.bake_samples, sub,
                                           args.bake_ss, args.normal_smooth)
            t.update(sub)
            t['normal_png'], t['orm_png'] = n_path, o_path
            card.data.materials.clear()
            bpy.data.materials.remove(bmat)
        for p in ('normal_png', 'orm_png'):
            t[p + '_bytes'] = os.path.getsize(t[p])
        t['normal_md5'] = md5_file(t['normal_png'])
        print('BAKED %-12s %dpx %5d B normal %5d B orm%s'
              % (key, t['res'], t['normal_png_bytes'], t['orm_png_bytes'],
                 ' (reused)' if t.get('reused') else ''))
    report['textures'] = textured
    if card is not None:
        bpy.data.objects.remove(card, do_unlink=True)

    # ---- UVs --------------------------------------------------------------
    tile_of_mat = {t['material']: t['tile_mm'] for t in textured.values()}
    uv_objs = 0
    for o in meshes:
        if any(s.material is not None and s.material.name in tile_of_mat
               for s in o.material_slots):
            assign_uvs(o, tile_of_mat, args.tile_mm)
            uv_objs += 1
    report['uv_objects'] = uv_objs
    print('UVS %d objects (world cube projection, %.2f mm/texel)'
          % (uv_objs, args.texel_mm))

    # ---- vertex colours ---------------------------------------------------
    grime = B.CONTRACT['surfaceGrime']
    var = B.CONTRACT['objectVariation']
    dust = B.mk.hex_rgba(grime['colourHex'])[:3]  # exactly what the ramp uses
    grime_keys = set(grime['mats'])
    var_keys = set(var['mats'])
    vcol_objs = 0
    for o in meshes:
        keys = [s.material.name.replace('AGRI_', '', 1)
                for s in o.material_slots if s.material is not None]
        use_grime = any(k in grime_keys for k in keys)
        use_var = any(k in var_keys for k in keys)
        if not (use_grime or use_var):
            continue
        key = next(k for k in keys if k in grime_keys or k in var_keys)
        hexcol = B.PALETTE[key][0]
        base = tuple(B.mk.srgb_to_linear(B.mk.hex_rgba(hexcol)[i]) for i in range(3))
        if use_grime:
            factor = tuple(max(base[i], dust[i]) for i in range(3))
        else:
            factor = tuple(base[i] * (1.0 + var['spread']) for i in range(3))
        paint_object(o, base, dust, factor, grime, use_grime,
                     var['spread'], use_var)
        vcol_objs += 1
    report['vcol_objects'] = vcol_objs
    print('VCOL %d objects (grime mats %d, variation mats %d)'
          % (vcol_objs, len(grime_keys), len(var_keys)))

    # ---- export materials -------------------------------------------------
    export_imgs = {}
    for key, t in sorted(textured.items()):
        for kind, path in (('normal', t['normal_png']), ('orm', t['orm_png'])):
            img = bpy.data.images.load(path, check_existing=False)
            img.name = 'AGRI_%s_%s' % (key, kind)
            img.colorspace_settings.name = 'Non-Color'
            img.pack()
            export_imgs[(key, kind)] = img
    for name, mat in sorted(used.items()):
        key = name.replace('AGRI_', '', 1)
        hexcol = B.PALETTE[key][0]
        base = tuple(B.mk.srgb_to_linear(B.mk.hex_rgba(hexcol)[i]) for i in range(3))
        if key in grime_keys:
            base = tuple(max(base[i], dust[i]) for i in range(3))
        t = textured.get(key)
        rebuild_export_material(
            B, mat, key, t is not None,
            export_imgs.get((key, 'normal')), export_imgs.get((key, 'orm')),
            base, base)
    report['materials_rebuilt'] = len(used)

    # ---- export -----------------------------------------------------------
    tag = '-exploded' if args.explode else ''
    glb = os.path.join(args.out, 'agri-grid-node%s.glb' % tag)
    bpy.ops.object.select_all(action='DESELECT')
    for o in product:
        o.select_set(True)
    bpy.context.view_layer.objects.active = product[0] if product else None
    bpy.ops.export_scene.gltf(
        filepath=glb, export_format='GLB', use_selection=True,
        export_apply=True, export_yup=True,
        export_vertex_color='ACTIVE', export_all_vertex_colors=True,
        export_image_format='AUTO', export_materials='EXPORT',
        export_animations=False)

    size = os.path.getsize(glb)
    report['glb'] = {'path': glb, 'bytes': size,
                     'sha256': hashlib.sha256(open(glb, 'rb').read()).hexdigest()}
    report['seconds'] = round(time.time() - t0, 1)
    budget = args.budget_mb * 1024 * 1024
    if size > budget:
        report['warnings'].append('GLB is %.1f MB, over the %.0f MB budget'
                                  % (size / 1048576.0, args.budget_mb))
    with open(os.path.join(args.out, 'bake-report%s.json' % tag), 'w') as fh:
        json.dump(report, fh, indent=1)
    print('REPORT %s' % os.path.join(args.out, 'bake-report%s.json' % tag))
    print('EXPORTED %s (%.1f MB, %.0f s)'
          % (glb, size / 1048576.0, report['seconds']))
    for w in report['warnings']:
        print('WARNING', w)
    print('BAKE COMPLETE')


if __name__ == '__main__':
    main()
