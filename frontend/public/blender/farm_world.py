"""AGRI-GRID V2 farm environment module.

Chunk 1: terrain, plot beds, bunds, channel, path, water.
Chunk 2: crop (transplant grid, folded flat blades, panicles, instanced clumps).
Chunk 3: weeds, AWD tube, far bank, haze, materials, build_environment().

Every number lives in farm-world.json next to this file (see
FARM-WORLD-NOTES.md). Import-safe outside Blender: bpy / meshkit are used
only when present, and without them the builders still read every parameter
and accumulate stats -- which is exactly what --selftest checks.
"""
import json
import math
import os

try:  # Blender
    import bpy
    from mathutils import Vector, Matrix, Euler
    import meshkit as mk
    HAVE_BPY = True
except ImportError:  # plain CPython (selftest / CI)
    HAVE_BPY = False
    mk = None

_JSON_NAME = "farm-world.json"
_BED_FNS = {}   # plot id -> bed height fn (mm, JS frame), filled by build_plots()
_BUND_FNS = []  # bund crown fn(t) -> (x, y, z), filled by build_bunds()


def _params_path():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), _JSON_NAME)


def load_params(path=None):
    """Parse farm-world.json; raises before any build work if invalid."""
    with open(path or _params_path(), "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError(_JSON_NAME + ": top level must be an object")
    return data


class Params:
    """Dotted-path JSON reader that records every leaf it hands out (audit)."""

    def __init__(self, data):
        self.data = data
        self.seen = set()

    def get(self, path, default=...):
        node = self.data
        for part in path.split("."):
            if isinstance(node, dict) and part in node:
                node = node[part]
            elif isinstance(node, list) and part.lstrip("-").isdigit():
                node = node[int(part)]
            elif default is not ...:
                return default
            else:
                raise KeyError(_JSON_NAME + ": missing " + path)
        self.seen.add(path)
        return node

    def num(self, path):
        return float(self.get(path))

    def flag(self, path):
        return bool(self.get(path))


def _params():
    """Fresh Params instance over farm-world.json."""
    return Params(load_params())


def _touch(P, prefix, node):
    """Record every leaf under node (skips $ comments and nulls)."""
    if isinstance(node, dict):
        for k, v in node.items():
            if not k.startswith("$"):
                _touch(P, prefix + "." + k, v)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            _touch(P, "%s.%d" % (prefix, i), v)
    elif node is not None:
        P.get(prefix)


# ------------------------------------------------------------------- random

def _rng(seed):
    """Deterministic xorshift32; returns uniform(lo, hi)."""
    state = [int(seed) & 0xFFFFFFFF or 0x9E3779B9]

    def uni(lo=0.0, hi=1.0):
        s = state[0]
        s ^= (s << 13) & 0xFFFFFFFF
        s ^= s >> 17
        s ^= (s << 5) & 0xFFFFFFFF
        state[0] = s
        return lo + (hi - lo) * (s / 4294967296.0)

    return uni


def _hash01(ix, iz, seed):
    h = (ix * 374761393 + iz * 668265263 + int(seed) * 69069) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def _vnoise(x, z, seed=0):
    """Smooth 2D value noise in [0, 1]."""
    ix, iz = math.floor(x), math.floor(z)
    fx, fz = x - ix, z - iz
    ux = fx * fx * (3.0 - 2.0 * fx)
    uz = fz * fz * (3.0 - 2.0 * fz)
    a = _hash01(ix, iz, seed)
    b = _hash01(ix + 1, iz, seed)
    c = _hash01(ix, iz + 1, seed)
    d = _hash01(ix + 1, iz + 1, seed)
    return (a + (b - a) * ux) * (1.0 - uz) + (c + (d - c) * ux) * uz


def _fbm(x, z, res, amp, oct_scale, oct_amp, seed):
    """Two-octave value noise, amplitude-scaled, ~[-amp, +amp]."""
    a = _vnoise(x / res, z / res, seed) - 0.5
    b = _vnoise(x / res * oct_scale, z / res * oct_scale, seed + 1) - 0.5
    return (a + b * oct_amp) * amp


# ---------------------------------------------------------------- geometry

def _rigid_mx(rigid):
    """Farm frame in MATRIX form (JS-origin rigid, mk.ROOT_M included).

    Accepts the harness root object or a matrix. An OBJECT root means "the
    farm's JS origin rides this object's world transform": the JS -> Blender
    rotation must be composed in, or a plain identity empty would silently
    leave the whole farm Y-up on its side. Scale is stripped (mk.rigid_of)
    so a scaled root cannot compound into children.
    """
    if rigid is None:
        return None
    if hasattr(rigid, "matrix_world"):
        return mk.rigid_of(rigid.matrix_world @ mk.ROOT_M)
    return rigid


def _parent_to(ob, rigid):
    """Parent to the harness root object, preserving the world transform.

    The harness hands build_environment an EMPTY to parent the whole farm to;
    matrix_world alone would leave every part behind when that root moves.
    """
    if ob is None or rigid is None or not hasattr(rigid, "matrix_world"):
        return ob
    w = ob.matrix_world.copy()
    ob.parent = rigid
    ob.matrix_world = w
    return ob


def _emit(name, verts, faces, mat, rigid, stats=None, smooth=False):
    """Mesh object from plain vert/face lists (JS frame, mm); no-op w/o bpy.

    `smooth` shades interpolated (mud surfaces read soft and continuous);
    the default stays faceted, which is what the flat glyphs (blades, strips)
    want.
    """
    if stats is not None:
        stats["objects"] += 1
        stats["tris"] += sum(len(f) - 2 for f in faces)
        lo = stats.get("bboxMin")
        if lo is None:
            lo = stats["bboxMin"] = [float("inf")] * 3
            stats["bboxMax"] = [float("-inf")] * 3
        hi = stats["bboxMax"]
        for v in verts:
            for k in range(3):
                if v[k] < lo[k]:
                    lo[k] = v[k]
                if v[k] > hi[k]:
                    hi[k] = v[k]
    if not HAVE_BPY:
        return None
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if mat is not None:
        me.materials.append(mat)
    if rigid is not None:
        ob.matrix_world = _rigid_mx(rigid)
        _parent_to(ob, rigid)
    return ob


def _heightmap(x0, z0, nx, nz, px, pz, fn):
    """Grid verts/faces; y = fn(x, z); pitches px / pz exactly span the extents."""
    verts, faces = [], []
    for iz in range(nz):
        z = z0 + iz * pz
        for ix in range(nx):
            x = x0 + ix * px
            verts.append((x, fn(x, z), z))
    for iz in range(nz - 1):
        for ix in range(nx - 1):
            a = iz * nx + ix
            faces.append((a, a + 1, a + nx + 1, a + nx))
    return verts, faces


def _stitch(rings):
    """Quads between consecutive closed rings (equal length) + end caps."""
    n = len(rings[0])
    verts, faces = [], []
    for ring in rings:
        verts.extend(ring)
    for s in range(len(rings) - 1):
        b0, b1 = s * n, (s + 1) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((b0 + i, b0 + j, b1 + j, b1 + i))
    faces.append(tuple(range(n)))
    faces.append(tuple(range(len(verts) - 1, len(verts) - 1 - n, -1)))
    return verts, faces


def _xform(verts, cx, cy, cz, rot_y=0.0):
    """Rotate about vertical (y) then translate."""
    c, s = math.cos(rot_y), math.sin(rot_y)
    return [(cx + x * c + z * s, cy + y, cz - x * s + z * c) for (x, y, z) in verts]


def _carve(y, x, z, rect, target, blend):
    """Lower y toward target inside rect, blending out over blend mm."""
    dx = max(rect[0] - x, x - rect[1], 0.0)
    dz = max(rect[2] - z, z - rect[3], 0.0)
    if dx >= blend or dz >= blend:
        return y
    w = max(0.0, 1.0 - math.hypot(dx, dz) / blend)
    v = y + (target - y) * w
    return v if v < y else y


def _seg_dist2(x, z, x0, z0, x1, z1):
    """Squared 2D distance from (x, z) to segment (x0, z0)-(x1, z1)."""
    dx, dz = x1 - x0, z1 - z0
    l2 = dx * dx + dz * dz
    if l2 <= 0.0:
        return (x - x0) ** 2 + (z - z0) ** 2
    t = ((x - x0) * dx + (z - z0) * dz) / l2
    t = max(0.0, min(1.0, t))
    ex, ez = x0 + t * dx, z0 + t * dz
    return (x - ex) ** 2 + (z - ez) ** 2


# ------------------------------------------------------------- chunk 1 builders

def _plot_iter(P):
    for i, p in enumerate(P.get("plots.list")):
        _touch(P, "plots.list.%d" % i, p)
        yield i, p


def build_plots(P, rigid, mats, mkmod=None):
    """Terrain sheet with the plot / channel / path cuts, then per-plot beds."""
    stats = {"objects": 0, "tris": 0}
    world = P.get("world")
    _touch(P, "world", world)
    chan = P.get("channel")
    _touch(P, "channel", chan)
    path = P.get("path")
    _touch(P, "path", path)
    awd = P.get("awd")
    _touch(P, "awd", awd)
    datum = world["datumMm"]
    tn = world["terrainNoise"]
    exs, ezs = world["terrainExtentXMm"], world["terrainExtentZMm"]
    tres = world["terrainResMm"]
    pl_rects = [p["bundRectMm"] for _, p in _plot_iter(P)]
    chan_rect = [chan["startXMm"], chan["endXMm"],
                 chan["centreZMm"] - chan["bermHalfMm"], chan["centreZMm"] + chan["bermHalfMm"]]
    path_rect = [path["startXMm"], path["endXMm"],
                 path["centreZMm"] - path["widthMm"] / 2.0, path["centreZMm"] + path["widthMm"] / 2.0]

    def ground(x, z):
        y = datum + world["vergeHeightMm"] + _fbm(x, z, tn["resMm"], tn["ampMm"],
                                                  tn["octaveScale"], tn["octaveAmp"], tn["seed"])
        y = _carve(y, x, z, path_rect, path["surfaceYMm"] - path["terraceDropMm"], world["pathBlendMm"])
        y = _carve(y, x, z, chan_rect, datum - world["channelTerrainDropMm"], world["channelBlendMm"])
        for r in pl_rects:
            y = _carve(y, x, z, r, datum - world["underPlotDropMm"], world["plotTerrainMarginMm"])
        return y

    nx = max(2, int(round((exs[1] - exs[0]) / tres)) + 1)
    nz = max(2, int(round((ezs[1] - ezs[0]) / tres)) + 1)
    verts, faces = _heightmap(exs[0], ezs[0], nx, nz,
                              (exs[1] - exs[0]) / (nx - 1.0), (ezs[1] - ezs[0]) / (nz - 1.0), ground)
    # Terrain is mudWet, NOT bundSoil: the bundled crack map on 1.5 m of flat
    # verge renders as wallpaper graph paper. Cracks belong on bunds and the
    # drawn-down AWD bed, where the reference shows them.
    _emit("Farm_Terrain", verts, faces, (mats or {}).get("mudWet"), rigid, stats)

    puddles = awd["puddles"]
    for j, pu in enumerate(puddles):
        _touch(P, "awd.puddles.%d" % j, pu)
    fp = awd["footprints"]
    nfp = max(1, int(fp["countMm"]))
    fpts = []
    for k in range(nfp):
        t = k / float(nfp - 1) if nfp > 1 else 0.0
        fpts.append((fp["startXZMm"][0] + (fp["endXZMm"][0] - fp["startXZMm"][0]) * t,
                     fp["startXZMm"][1] + (fp["endXZMm"][1] - fp["startXZMm"][1]) * t))
    for i, p in _plot_iter(P):
        x0, x1, z0, z1 = p["bundRectMm"]
        bed = p["bed"]
        lift, run = p["edgeLiftMm"], p["edgeLiftRunMm"]
        is_awd = p["state"] == "awd"
        extra = awd["bedExtra"] if is_awd else None
        _pud = puddles if is_awd else []
        _fps = fpts if is_awd else []

        def bed_fn(x, z, _b=bed, _l=lift, _r=run, _e=extra, _p=_pud, _f=_fps, _x0=x0, _x1=x1, _z0=z0, _z1=z1):
            y = datum + _fbm(x, z, _b["resMm"], _b["ampMm"], _b["octaveScale"], _b["octaveAmp"], _b["seed"])
            y += _fbm(x, z, _b["resFineMm"], _b["ampFineMm"], _b["octaveScale"], _b["octaveAmp"], _b["seed"] + 1)
            if _e is not None:
                y += _fbm(x, z, _e["resMm"], _e["ampMm"], _e["octaveScale"], _e["octaveAmp"], _e["seed"])
            d = min(x - _x0, _x1 - x, z - _z0, _z1 - z)
            if _l > 0.0 and d < _r:
                w = 1.0 - d / _r
                y += _l * w * w
            for pu in _p:
                ex, ez = (x - pu["xMm"]) / pu["rxMm"], (z - pu["zMm"]) / pu["rzMm"]
                e = ex * ex + ez * ez
                if e < 1.0:
                    t = pu["levelMm"] - awd["puddleCarveMm"]
                    if y > t:
                        y = t + (y - t) * e
            for (fx, fz) in _f:
                ex, ez = (x - fx) / fp["rxMm"], (z - fz) / fp["rzMm"]
                e = ex * ex + ez * ez
                if e < 1.0:
                    y -= fp["depthMm"] * (1.0 - e)
            return y

        pres = bed["resFineMm"]
        nx = max(2, int(round((x1 - x0) / pres)) + 1)
        nz = max(2, int(round((z1 - z0) / pres)) + 1)
        verts, faces = _heightmap(x0, z0, nx, nz, (x1 - x0) / (nx - 1.0), (z1 - z0) / (nz - 1.0), bed_fn)
        # The AWD plot's exposed bed is the CRACKED material (mudDamp), not the
        # smooth moister mudWet: the reference's safe-AWD dry-down reads as wet
        # cracking mud, and the first field pass had it as a featureless grey.
        _emit("Farm_Bed_%s" % p["id"], verts, faces,
              (mats or {}).get("mudDamp" if is_awd else "mudBed"), rigid, stats)
        _BED_FNS[p["id"]] = bed_fn
    return stats


_BUND_SURF = []  # surface fn(frac, t) -> (x, y, z) per bund, filled by build_bunds


def _prof_y(u, cw, h, sink):
    """Trapezoid bund cross-section with a domed crest; u = frac of half-base."""
    af = abs(u)
    if af <= cw:
        return h * (1.0 - 0.05 * (af / max(cw, 0.05)) ** 2)
    t = (af - cw) / max(1.0 - cw, 0.05)
    return h * 0.95 - (h * 0.95 + sink) * (t ** 1.35)


def build_bunds(P, rigid, mats, mkmod=None):
    """Cloddy bund lofts along every bunds.list segment.

    The cross-section is an 11-point profile (crest + shoulders + slopes) whose
    stations carry three noise scales (worn crown wander, clod relief, fine
    grain) and lateral wander, plus a soft eroded step at the plot waterline
    on the flooded plot's bunds and a worn dip where the node bund is crossed.
    Bunds near the origin -- the ones the field camera resolves as packed mud
    rather than a distant ridge -- get a 17-point profile, a dense station
    pitch and a third 90 mm clod-lump octave instead, so the near surface reads
    as packed clods under the camera while the far lofts stay cheap. The
    reference bund close-up is cracked cloddy mud, not a ruled prism.
    """
    stats = {"objects": 0, "tris": 0}
    bunds = P.get("bunds")
    _touch(P, "bunds", bunds)
    datum = P.get("world.datumMm")
    seed = int(P.get("world.terrainNoise.seed")) + 1
    base, top = bunds["baseMm"], bunds["topMm"]
    height, hj, tj = bunds["heightMm"], bunds["heightJitterMm"], bunds["topJitterMm"]
    sink, seg = bunds["baseSinkMm"], bunds["detailSegMm"]
    jres = bunds["segmentMm"] * 4.0
    rhy, camp, famp, latw = (bunds["clodRhythmMm"], bunds["clodAmpMm"],
                             bunds["fineAmpMm"], bunds["latWanderMm"])
    near_seg, near_r = bunds["nearSegMm"], bunds["nearMm"]
    nclod, ncamp, nacr = (bunds["nearClodMm"], bunds["nearClodAmpMm"],
                          bunds["nearAcrossFreq"])
    wstep, wlip = bunds["waterStepMm"], bunds["waterLipMm"]
    dipd, dipr = bunds["wornDipMm"], bunds["wornDipRadiusMm"]
    wl = P.get("water.levelMm")
    ponds = [p["bundRectMm"] for p in P.get("plots.list") if p.get("water")]

    def flooded(x, z):
        m = 900.0
        return any(r[0] - m <= x <= r[1] + m and r[2] - m <= z <= r[3] + m for r in ponds)

    for i, b in enumerate(bunds["list"]):
        _touch(P, "bunds.list.%d" % i, b)
        ax, az, bx, bz = b["x0Mm"], b["z0Mm"], b["x1Mm"], b["z1Mm"]
        length = math.hypot(bx - ax, bz - az)
        yaw = math.atan2(bx - ax, bz - az)
        cy_, sy_ = math.cos(yaw), math.sin(yaw)
        step_on = flooded((ax + bx) * 0.5, (az + bz) * 0.5)
        dip = dipd if b.get("wornDip") else 0.0
        # Near bunds -- the ones the field camera resolves as mud rather than
        # as a ridge -- get the dense pitch and the 17-point profile; every
        # other loft keeps the coarse section.
        near_b = _seg_dist2(0.0, 0.0, ax, az, bx, bz) < near_r * near_r
        n = max(2, int(round(length / (near_seg if near_b else seg))) + 1)
        grid = []
        for k in range(n):
            t = k / float(n - 1)
            wx, wz = ax + (bx - ax) * t, az + (bz - az) * t
            h = height + (_vnoise(wx / jres, wz / jres, seed) - 0.5) * hj
            if dip > 0.0:
                d = math.hypot(wx, wz)
                if d < dipr:
                    h -= dip * (1.0 - (d / dipr) ** 2) ** 1.5
            tw = top + (_vnoise(wx / jres, wz / jres, seed + 1) - 0.5) * tj
            cw = (tw * 0.5) / (base * 0.5)
            us_far = [-1.0, -0.85, -0.68, -(cw + 0.03), -cw * 0.5, 0.0, cw * 0.5,
                      cw + 0.03, 0.68, 0.85, 1.0]
            us_near = [-1.0, -0.9, -0.78, -0.66, -0.52, -0.38, -(cw + 0.03),
                       -cw * 0.5, 0.0, cw * 0.5, cw + 0.03, 0.38, 0.52, 0.66,
                       0.78, 0.9, 1.0]
            us = us_near if near_b else us_far
            arm = t * length
            ring = []
            for u in us:
                y = _prof_y(u, cw, h, sink)
                # clod relief (60-140 mm rhythm) + fine grain (a few mm); the
                # across-ring noise frequency stays LOW (u*1.1) or adjacent
                # profile points decorrelate and the band creases into facets.
                y += ((_vnoise(arm / rhy, u * 1.1, seed + 3) - 0.5) * camp
                      + (_vnoise(arm / 26.0, u * 2.4, seed + 4) - 0.5) * famp)
                if near_b:
                    # third octave: 90 mm clod lumps that vary ACROSS the face
                    # as well (the 17-point section resolves them); this is the
                    # "packed mud" read the field camera needs.
                    y += (_vnoise(arm / nclod, u * nacr, seed + 8) - 0.5) * ncamp
                uu = u + (_vnoise(arm / (rhy * 0.6), u * 1.4, seed + 5) - 0.5) * (latw / (base * 0.5))
                # soft eroded step: the surface is cut back at the plot waterline
                if step_on and abs(u) > cw and abs(y - wl) < wlip:
                    w = 1.0 - abs(y - wl) / wlip
                    sres = 46.0 if near_b else 90.0
                    uu -= math.copysign(wstep * w * (0.6 + 0.8 * _vnoise(arm / sres, u * 5.0, seed + 6)),
                                        u) / (base * 0.5)
                ring.append((uu * base * 0.5, y, arm))
            grid.append(ring)
        verts, faces = [], []
        for ring in grid:
            verts.extend(ring)
        m_ = len(grid[0])
        for k in range(len(grid) - 1):
            a, b2 = k * m_, (k + 1) * m_
            for j in range(m_ - 1):
                faces.append((a + j, a + j + 1, b2 + j + 1, b2 + j))
        verts = _xform(verts, ax, datum, az, yaw)
        _emit("Farm_Bund_%02d" % i, verts, faces, (mats or {}).get("bundSoil"), rigid,
              stats, smooth=True)

        def crown(t, _ax=ax, _az=az, _bx=bx, _bz=bz, _dip=dip, _dipr=dipr,
                  _jres=jres, _seed=seed, _hj=hj, _h=height, _datum=datum):
            wx, wz = _ax + (_bx - _ax) * t, _az + (_bz - _az) * t
            h = _h + (_vnoise(wx / _jres, wz / _jres, _seed) - 0.5) * _hj
            if _dip > 0.0:
                d = math.hypot(wx, wz)
                if d < _dipr:
                    h -= _dip * (1.0 - (d / _dipr) ** 2) ** 1.5
            return wx, _datum + h, wz

        _BUND_FNS.append(crown)

        def surf(u, t, _g=grid, _ax=ax, _az=az, _c=cy_, _s=sy_, _n=n, _m=m_):
            """World point at lateral frac u in [-1,1] and along-fraction t."""
            g = t * (_n - 1)
            k0 = min(_n - 2, max(0, int(g)))
            gk = g - k0
            us = [p[0] / (base * 0.5) for p in _g[k0]]
            j0 = 0
            for j in range(_m - 2):
                if us[j] <= u <= us[j + 1]:
                    j0 = j
                    break
            else:
                j0 = _m - 2 if u > us[-1] else 0
            du = (us[j0 + 1] - us[j0]) or 1.0
            gu = min(1.0, max(0.0, (u - us[j0]) / du))
            out = []
            for jj, gg in ((j0, 1.0 - gu), (j0 + 1, gu)):
                pa, pb = _g[k0][jj], _g[k0 + 1][jj]
                lx = (pa[0] * (1.0 - gk) + pb[0] * gk)
                ly = (pa[1] * (1.0 - gk) + pb[1] * gk)
                lz = (pa[2] * (1.0 - gk) + pb[2] * gk)
                out.append((lx * gg, ly * gg, lz * gg))
            lx = out[0][0] + out[1][0]
            ly = out[0][1] + out[1][1]
            lz = out[0][2] + out[1][2]
            return (_ax + lx * _c + lz * _s, datum + ly, _az - lx * _s + lz * _c)

        _BUND_SURF.append(surf)
    return stats


_ROOT_BW = {"base": 0.75, "peak": 1.0, "peakAt": 0.3, "tip": 0.5, "taperPow": 0.9}


def build_bund_detail(P, rigid, mats, mkmod=None):
    """Clod scatter + exposed-root dressing on the bund surfaces (M07 close-up).

    build_bunds carries the clod RELIEF in the profile; this pass lays the
    individual 10-40 mm clods on top of it in two tones (damp bundSoil and the
    lighter clodDry, both irregular squashed blobs) and drapes root strips
    down the shoulders toward the waterline. Clods spawn fused clusters -- a
    seed clod plus up to two satellites at a fraction of its size, offset in
    the bund's own surface frame and re-projected onto the slope -- and sit
    deep enough in the mud (embedFrac) to read as lumps IN the surface rather
    than beads resting on it. Both scatters are denser within `nearMm` of the
    origin, where the production camera stands; without this the profile alone
    reads too smooth to be cracked cloddy mud.
    """
    stats = {"objects": 0, "tris": 0, "instances": 0}
    bd = P.get("bunds.detail")
    _touch(P, "bunds.detail", bd)
    wl = P.get("water.levelMm")
    prng = _rng(int(bd["seed"]))
    # Clod prototypes: one mesh per (squash variant, tone); size, yaw and
    # placement ride the instances, so thousands of clods cost a few meshes.
    protos = []
    for squash in bd["squashMm"]:
        for mat in ((mats or {}).get("bundSoil"), (mats or {}).get("clodDry")):
            pv, pf = [], []
            _blob(pv, pf, 0.0, 0.0, 0.0, 1.0, squash, 3, 6, prng, bd["dispFrac"])
            protos.append((pv, pf, mat))
    u0, u1 = bd["uRangeMm"]
    s0, s1 = bd["sizeMm"][0] * 0.5, bd["sizeMm"][1] * 0.5
    near, skipr = bd["nearMm"], bd["skipOriginMm"]
    sub = wl - bd["submergeMm"]
    ns, fs = int(bd["perStation"]), int(bd["perStationFar"])
    bbase = P.get("bunds.baseMm")
    sat, satoff, sats = bd["satShare"], bd["satOffsetFrac"], bd["satScaleFrac"]
    by_proto = [[] for _ in protos]
    root_v, root_f = [], []
    for i, bund in enumerate(P.get("bunds.list")):
        surf = _BUND_SURF[i]
        L = math.hypot(bund["x1Mm"] - bund["x0Mm"], bund["z1Mm"] - bund["z0Mm"])
        yaw = math.atan2(bund["x1Mm"] - bund["x0Mm"], bund["z1Mm"] - bund["z0Mm"])
        cy_, sy_ = math.cos(yaw), math.sin(yaw)
        arm = prng(0.0, bd["spacingNearMm"])
        while arm < L:
            t = arm / L
            cwx, _cwy, cwz = surf(0.0, t)
            dist = math.hypot(cwx, cwz)
            nearby = dist < near
            for _q in range(ns if nearby else fs):
                u = prng(u0, u1)
                px, py, pz = surf(u, t)
                if py < sub or math.hypot(px, pz) < skipr:
                    continue
                r = prng(s0, s1)
                pi = (0 if prng() >= bd["dryShare"] else 1) + (2 if prng() < 0.5 else 0)
                by_proto[pi].append((px, py - r * bd["embedFrac"], pz,
                                     2.0 * math.pi * prng(), r))
                if prng() < sat:
                    # Fused cluster: the seed clod plus one or two satellites
                    # at a fraction of its size, offset in the bund's own
                    # surface frame and re-projected through surf() so the
                    # satellite sits ON the slope exactly like the seed does.
                    # Single round beads read as pebbles; overlapping lumps
                    # read as packed mud.
                    for _s2 in range(1 + (1 if prng() < 0.4 else 0)):
                        a2 = 2.0 * math.pi * prng()
                        off = r * prng(satoff[0], satoff[1])
                        dx, dz = math.cos(a2) * off, math.sin(a2) * off
                        u2 = min(0.92, max(-0.92,
                                           u + (dx * cy_ - dz * sy_) / (bbase * 0.5)))
                        t2 = min(1.0, max(0.0, t + (dx * sy_ + dz * cy_) / max(L, 1.0)))
                        qx, qy, qz = surf(u2, t2)
                        if qy < sub or math.hypot(qx, qz) < skipr:
                            continue
                        r2 = r * prng(sats[0], sats[1])
                        pi2 = (0 if prng() >= bd["dryShare"] else 1) + (2 if prng() < 0.5 else 0)
                        by_proto[pi2].append((qx, qy - r2 * bd["embedFrac"], qz,
                                              2.0 * math.pi * prng(), r2))
            arm += bd["spacingNearMm"] if nearby else bd["spacingFarMm"]
        # Root strips: coarser walk, shoulders only, near bunds only.
        rarm = prng(0.0, bd["rootSpacingMm"])
        while rarm < L:
            t = rarm / L
            cwx, _cwy, cwz = surf(0.0, t)
            if math.hypot(cwx, cwz) < near and prng() < bd["rootFrac"]:
                side = 1.0 if prng() < bd["rootSideBias"] else -1.0
                ru0 = prng(bd["rootUuMm"][0], bd["rootUuMm"][1]) * side
                ru1 = min(0.999, abs(ru0) + bd["rootDropU"]) * side
                ax0, ay0, az0 = surf(ru0, t)
                ax1, ay1, az1 = surf(ru1, t)
                span = math.hypot(ax1 - ax0, az1 - az0)
                if span > 40.0 and ay0 - ay1 > 8.0:
                    bx_, _by, bz_ = surf(0.999 * side, t)
                    reach = math.hypot(bx_ - ax0, bz_ - az0) or span
                    beta = math.atan2(ay0 - ay1, span)
                    Lr = min(prng(bd["rootLenMm"][0], bd["rootLenMm"][1]), reach)
                    tv, tf = [], []
                    _blade_strip(tv, tf, math.atan2(ax1 - ax0, az1 - az0),
                                 math.pi * 0.5 + beta
                                 - math.radians(bd["rootHugDeg"]),
                                 math.radians(bd["rootDroopDeg"]), Lr,
                                 prng(bd["rootWidthMm"][0], bd["rootWidthMm"][1]),
                                 3, _ROOT_BW, 0.0, 1.0)
                    b0 = len(root_v)
                    root_v.extend((vx + ax0, vy + ay0 + 5.0, vz + az0)
                                  for (vx, vy, vz) in tv)
                    root_f.extend(tuple(b0 + j for j in f) for f in tf)
            rarm += bd["rootSpacingMm"]
    for pi, spots in enumerate(by_proto):
        if spots:
            _instances("Farm_Clod%d" % pi, [protos[pi]], rigid, spots, stats,
                       smooth=True)
    if root_v:
        _emit("Farm_BundRoots", root_v, root_f, (mats or {}).get("root"), rigid,
              stats, smooth=True)
    return stats


def build_channel(P, rigid, mats, mkmod=None):
    """Jittered channel loft: moist banks (mudWet), submerged bed (mudBed), an
    irregular water edge and a damp band hugging the waterline.

    The first pass lofted a ruled 7-pt prism in one dark material and it read
    as an asphalt slab with a straight edge. The reference channel is soft
    mud: every edge wanders, the water is slightly transparent with the bed
    showing through, and the mud just above the waterline is darker and wetter
    (the wetBand strip) than the bank above it.
    """
    stats = {"objects": 0, "tris": 0}
    ch = P.get("channel")
    _touch(P, "channel", ch)
    datum = P.get("world.datumMm")
    xs, xe, cz = ch["startXMm"], ch["endXMm"], ch["centreZMm"]
    bh, ht, hb = ch["bermHalfMm"], ch["halfTopMm"], ch["halfBedMm"]
    ylp, ybd, lvl = ch["bermYMm"], ch["bedLevelMm"], ch["waterLevelMm"]
    es, ef = ch["edgeJitterMm"], ch["edgeFeatureMm"]
    jy, sd = ch["profileYJitterMm"], int(ch["jitterSeed"])
    we, wf = ch["waterEdgeMm"], ch["waterEdgeFeatureMm"]
    bu, bl, bo = ch["wetBandUpMm"], ch["wetBandLowMm"], ch["wetBandOffsetMm"]
    n = max(2, int(round(abs(xe - xs) / ch["segmentMm"])) + 1)

    def jit(x, k, amp):
        return (_vnoise(x / ef, k * 1.7, sd) - 0.5) * 2.0 * amp

    bank_v, bank_f, bed_v, bed_f, band_v, band_f = [], [], [], [], [], []
    wv, wf2 = [], []
    for k in range(n):
        x = xs + (xe - xs) * (k / float(n - 1))
        # edge z's, lip/bed y's: every edge wanders; left/right phases differ
        z_el = bh + jit(x, 0.0, es)
        z_ll = ht + jit(x, 1.3, es * 0.7)
        z_bl = hb + jit(x, 2.6, es * 0.9)
        z_er = bh + jit(x, 0.9, es)
        z_lr = ht + jit(x, 2.1, es * 0.7)
        z_br = hb + jit(x, 3.4, es * 0.9)
        z_c = jit(x, 4.0, es * 0.5)
        y_ll = ylp + jit(x, 5.1, jy)
        y_lr = ylp + jit(x, 6.2, jy)
        y_bl = ybd + jit(x, 7.3, jy * 0.8)
        y_br = ybd + jit(x, 8.4, jy * 0.8)
        y_c = ybd + jit(x, 9.5, jy * 0.8)
        # split points where the slope crosses the waterline (shared seam)
        fl = (y_ll - lvl) / (y_ll - y_bl)
        fr = (y_lr - lvl) / (y_lr - y_br)
        zs_l = (cz - z_ll) + ((cz - z_bl) - (cz - z_ll)) * fl
        zs_r = (cz + z_lr) + ((cz + z_br) - (cz + z_lr)) * fr
        b0 = len(bank_v)
        bank_v.extend([(x, datum, cz - z_el), (x, y_ll, cz - z_ll),
                       (x, lvl, zs_l), (x, lvl, zs_r),
                       (x, y_lr, cz + z_lr), (x, datum, cz + z_er)])
        if k:
            p = b0 - 6
            bank_f.append((p, p + 1, b0 + 1, b0))
            bank_f.append((p + 1, p + 2, b0 + 2, b0 + 1))
            bank_f.append((p + 3, p + 4, b0 + 4, b0 + 3))
            bank_f.append((p + 4, p + 5, b0 + 5, b0 + 4))
        d0 = len(bed_v)
        bed_v.extend([(x, lvl, zs_l), (x, y_bl, cz - z_bl), (x, y_c, cz + z_c),
                      (x, y_br, cz + z_br), (x, lvl, zs_r)])
        if k:
            p = d0 - 5
            for j2 in range(4):
                bed_f.append((p + j2, p + j2 + 1, d0 + j2 + 1, d0 + j2))
        # wetBand: a thin strip straddling the waterline on both slopes,
        # offset along the local slope normal so it reads as damp mud,
        # not a decal z-fighting the bank.
        (sul, sll) = (bu / (y_ll - lvl), bl / (lvl - y_bl))
        (sur, slr) = (bu / (y_lr - lvl), bl / (lvl - y_br))
        tzl, tyl = (cz - z_ll) - zs_l, y_ll - lvl
        ll_ = math.hypot(tzl, tyl) or 1.0
        nzl, nyl = tyl / ll_ * bo, -tzl / ll_ * bo
        tzr, tyr = (cz + z_lr) - zs_r, y_lr - lvl
        lr = math.hypot(tzr, tyr) or 1.0
        nzr, nyr = -tyr / lr * bo, tzr / lr * bo
        q0 = len(band_v)
        band_v.extend([
            (x, lvl + bu + nyl, zs_l + ((cz - z_ll) - zs_l) * sul + nzl),
            (x, lvl - bl - nyl, zs_l + ((cz - z_bl) - zs_l) * sll + nzl),
            (x, lvl - bl - nyr, zs_r + ((cz + z_br) - zs_r) * slr + nzr),
            (x, lvl + bu + nyr, zs_r + ((cz + z_lr) - zs_r) * sur + nzr)])
        if k:
            p = q0 - 4
            band_f.append((p, p + 1, q0 + 1, q0))
            band_f.append((p + 2, p + 3, q0 + 3, q0 + 2))
        hwl = abs(zs_l - cz) - we * _vnoise(x / wf, 7.7, sd + 3)
        hwr = abs(zs_r - cz) - we * _vnoise(x / wf, 9.1, sd + 5)
        wv.append((x, lvl, cz - hwl))
        wv.append((x, lvl, cz + hwr))
    wf2 = [(a, a + 1, a + 3, a + 2) for a in range(0, len(wv) - 3, 2)]
    _emit("Farm_ChannelBanks", bank_v, bank_f, (mats or {}).get("mudWet"),
          rigid, stats, smooth=True)
    _emit("Farm_ChannelBed", bed_v, bed_f, (mats or {}).get("mudBed"),
          rigid, stats, smooth=True)
    _emit("Farm_ChannelWetBand", band_v, band_f, (mats or {}).get("wetBand"),
          rigid, stats, smooth=True)
    _emit("Farm_ChannelWater", wv, wf2, (mats or {}).get("waterChannel"),
          rigid, stats)
    return stats


def build_path(P, rigid, mats, mkmod=None):
    """Compacted earth path sheet with twin ruts (runs along X)."""
    stats = {"objects": 0, "tris": 0}
    pth = P.get("path")
    _touch(P, "path", pth)
    x0, x1 = pth["startXMm"], pth["endXMm"]
    cz, hw = pth["centreZMm"], pth["widthMm"] / 2.0
    res, y0 = pth["resMm"], pth["surfaceYMm"]
    rd, rf, rs = pth["rutDepthMm"], pth["rutFeatureMm"], int(pth["rutSeed"])

    def fn(x, z):
        y = y0
        for s in (-1.0, 1.0):
            w = (_vnoise(x / (rf * 4.0), 0.0, rs + (1 if s > 0 else 0)) - 0.5) * rf * 0.3
            d = (z - (cz + s * rf / 2.0 + w)) / (rf / 6.0)
            y -= rd * math.exp(-d * d)
        return y

    nx = max(2, int(round((x1 - x0) / res)) + 1)
    nz = max(2, int(round(2.0 * hw / res)) + 1)
    verts, faces = _heightmap(x0, cz - hw, nx, nz, (x1 - x0) / (nx - 1.0), 2.0 * hw / (nz - 1.0), fn)
    _emit("Farm_Path", verts, faces, (mats or {}).get("pathSoil"), rigid, stats)
    return stats


def build_water(P, rigid, mats, mkmod=None, level_mm=None):
    """Water at the contract level (fallback water.levelMm): plot sheets + puddles."""
    stats = {"objects": 0, "tris": 0}
    wat = P.get("water")
    _touch(P, "water", wat)
    inset = P.get("bunds.baseMm") / 2.0
    level = float(level_mm) if (wat["levelFromContract"] and level_mm is not None) else wat["levelMm"]
    pond = (mats or {}).get("waterPond")
    for i, p in enumerate(P.get("plots.list")):
        if not p.get("water"):
            continue
        x0, x1 = p["bundRectMm"][0] + inset, p["bundRectMm"][1] - inset
        z0, z1 = p["bundRectMm"][2] + inset, p["bundRectMm"][3] - inset
        res = p["bed"]["resMm"]
        nx = max(2, int(round((x1 - x0) / res)) + 1)
        nz = max(2, int(round((z1 - z0) / res)) + 1)
        verts, faces = _heightmap(x0, z0, nx, nz, (x1 - x0) / (nx - 1.0), (z1 - z0) / (nz - 1.0),
                                  lambda x, z: level)
        _emit("Farm_Water_%s" % p["id"], verts, faces, pond, rigid, stats)
    awd = P.get("awd")
    seg = max(3, int(P.get("algae.segmentsMm")))
    for j, pu in enumerate(awd["puddles"]):
        _touch(P, "awd.puddles.%d" % j, pu)
        verts = [(pu["xMm"], pu["levelMm"], pu["zMm"])]
        for k in range(seg):
            a = 2.0 * math.pi * k / seg
            verts.append((pu["xMm"] + math.cos(a) * pu["rxMm"], pu["levelMm"],
                          pu["zMm"] + math.sin(a) * pu["rzMm"]))
        faces = [(0, k + 1, (k % seg) + 2) for k in range(seg)]
        _emit("Farm_Puddle_%02d" % j, verts, faces, pond, rigid, stats)
    return stats

# ------------------------------------------------------------ chunk 2: crop

def _tris(faces):
    return sum(len(f) - 2 for f in faces)


def _mesh_data(name, verts, faces, mat, smooth=False):
    """A mesh datablock only (shared by instanced duplicates); None w/o bpy."""
    if not HAVE_BPY:
        return None
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.validate()
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    if mat is not None:
        me.materials.append(mat)
    return me


def _stage_mat(mats, stage):
    """Blade material per growth stage (reuses the node build's greens)."""
    m = mats or {}
    if stage == "early":
        return m.get("paddyLeaf")
    if stage == "stressed":
        return m.get("paddyStressed")
    if stage in ("heading", "ripe"):
        return m.get("paddyRipe")
    return m.get("paddy")


def _blade_strip(verts, faces, az, lean, droop, length, width, nseg, bw, fold, scale):
    """A rice leaf strip: integrated curve, tapered width, optional V-fold.

    Flat strips only (fold 0 = merged LOD glyph): the earlier rods read as
    needles. Returns the tip height so panicles can start above the canopy.
    """
    hx, hz = math.sin(az), math.cos(az)
    perpx, perpz = math.cos(az), -math.sin(az)
    px, py, pz = 0.0, 0.0, 0.0
    ring0 = len(verts)
    seg = length / nseg
    for k in range(nseg + 1):
        t = k / float(nseg)
        if k > 0:
            ang = lean + droop * (t ** 1.6)
            px += hx * seg * math.sin(ang)
            py += seg * math.cos(ang)
            pz += hz * seg * math.sin(ang)
        if t <= bw["peakAt"]:
            wf = bw["base"] + (bw["peak"] - bw["base"]) * (t / bw["peakAt"])
        else:
            u = (t - bw["peakAt"]) / (1.0 - bw["peakAt"])
            wf = bw["peak"] - (bw["peak"] - bw["tip"]) * (u ** bw["taperPow"])
        w = width * wf * scale
        if fold > 0.0:
            verts.append((px - perpx * w * 0.5, py, pz - perpz * w * 0.5))
            verts.append((px, py + fold * w * 0.5, pz))
            verts.append((px + perpx * w * 0.5, py, pz + perpz * w * 0.5))
        else:
            verts.append((px - perpx * w * 0.5, py, pz - perpz * w * 0.5))
            verts.append((px + perpx * w * 0.5, py, pz + perpz * w * 0.5))
    nv = 3 if fold > 0.0 else 2
    for k in range(nseg):
        a = ring0 + k * nv
        b = a + nv
        for c in range(nv - 1):
            faces.append((a + c, b + c, b + c + 1, a + c + 1))
    return py


def _frame(ax, ay, az):
    """Right-handed orthonormal pair {s1, s2} perpendicular to unit axis a."""
    ux, uy, uz = (1.0, 0.0, 0.0) if abs(ay) < 0.99 else (0.0, 0.0, 1.0)
    s1x, s1y, s1z = ay * uz - az * uy, az * ux - ax * uz, ax * uy - ay * ux
    l = math.sqrt(s1x * s1x + s1y * s1y + s1z * s1z)
    s1 = (s1x / l, s1y / l, s1z / l)
    s2 = (ay * s1[2] - az * s1[1], az * s1[0] - ax * s1[2], ax * s1[1] - ay * s1[0])
    return s1, s2


def _grain(verts, faces, cx, cy, cz, ax, ay, az, dim):
    """Rice grain bipyramid: dim = [width, length, thickness] along axis a."""
    s1, s2 = _frame(ax, ay, az)
    hw, hl, ht = dim[0] * 0.5, dim[1] * 0.5, dim[2] * 0.5
    base = len(verts)
    verts.append((cx + ax * hl, cy + ay * hl, cz + az * hl))
    for (dx, dy, dz) in ((s1[0] * hw, s1[1] * hw, s1[2] * hw), (s2[0] * ht, s2[1] * ht, s2[2] * ht),
                         (-s1[0] * hw, -s1[1] * hw, -s1[2] * hw), (-s2[0] * ht, -s2[1] * ht, -s2[2] * ht)):
        verts.append((cx + dx, cy + dy, cz + dz))
    verts.append((cx - ax * hl, cy - ay * hl, cz - az * hl))
    for i in range(4):
        j = (i + 1) % 4
        faces.append((base, base + 1 + i, base + 1 + j))
        faces.append((base + 5, base + 1 + j, base + 1 + i))


def _panicle_geom(verts, faces, crop, prng, clump_h):
    """Bent stalk strip + loose grain cluster (IRRI panicle read, not wheat)."""
    pa = crop["panicle"]
    az = 2.0 * math.pi * prng()
    droop = math.radians(prng(pa["droopDeg"][0], pa["droopDeg"][1]))
    stalk_h = clump_h * pa["stalkFrac"]
    head_len = clump_h * (1.0 - pa["stalkFrac"])
    hx, hz = math.sin(az), math.cos(az)
    sx, sz = hx * stalk_h * math.sin(droop) * 0.35, hz * stalk_h * math.sin(droop) * 0.35
    perpx, perpz = math.cos(az), -math.sin(az)
    sd = pa["stalkDiaMm"] * 0.5
    base = len(verts)
    verts.extend([(-perpx * sd, 0.0, -perpz * sd), (perpx * sd, 0.0, perpz * sd),
                  (sx - perpx * sd, stalk_h, sz - perpz * sd), (sx + perpx * sd, stalk_h, sz + perpz * sd)])
    faces.extend([(base, base + 1, base + 3, base + 2)])
    hdx, hdy, hdz = math.sin(az) * math.sin(droop), math.cos(droop), math.cos(az) * math.sin(droop)
    s1, _ = _frame(hdx, hdy, hdz)
    n = max(1, int(round(prng(pa["grainsMm"][0], pa["grainsMm"][1]))))
    spread = pa["spreadFrac"] * head_len * 0.5
    for k in range(n):
        t = (k + 0.5) / n
        off = ((k % 3) - 1.0) * spread * 0.5 + prng(-0.25, 0.25) * spread
        gx = sx + hdx * head_len * t + s1[0] * off
        gy = stalk_h + hdy * head_len * t + s1[1] * off
        gz = sz + hdz * head_len * t + s1[2] * off
        _grain(verts, faces, gx, gy, gz, hdx, hdy, hdz, pa["grainTriMm"])


def _clump_proto(P, crop, stage, variant, seed):
    """verts/faces of a full-detail clump prototype (folded blades + panicles)."""
    prot = crop["prototypes"][stage]
    prng = _rng(seed)
    nblades = max(1, int(round(prng(prot["bladesMm"][0], prot["bladesMm"][1]))))
    verts, faces = [], []
    tipy = 1.0
    for b in range(nblades):
        az = 2.0 * math.pi * b / nblades + prng(-0.5, 0.5)
        tipy = max(tipy, _blade_strip(
            verts, faces, az,
            math.radians(prng(crop["leanDeg"][0], crop["leanDeg"][1])),
            math.radians(prng(prot["droopDeg"][0], prot["droopDeg"][1])),
            prng(prot["lengthMm"][0], prot["lengthMm"][1]),
            prng(prot["widthMm"][0], prot["widthMm"][1]),
            int(crop["bladeSegments"]), crop["bladeWidthProfile"], crop["foldFrac"], 1.0))
    maxp = int(prot["panicles"])
    if maxp > 0:
        count = min(maxp, max(1, int(round(prng(crop["panicleCountMm"][0], crop["panicleCountMm"][1])))))
        for _q in range(count):
            _panicle_geom(verts, faces, crop, prng, tipy)
    return verts, faces


def _merged_proto(P, crop, stage, seed):
    """Merged-LOD clump glyph: a few flat (unfolded) blade strips, no panicles.

    This LOD covers everything beyond `tier1RadiusMm` (the bulk of the crop's
    triangles), so it stays deliberately cheap: flat ribbons, 2 length
    segments. The FOLD and the 4-segment arch are reserved for the full
    clumps, which are what the node cameras can actually resolve; folding the
    merged glyphs doubled their faces and burst the triangle budget.
    """
    prot = crop["prototypes"][stage]
    prng = _rng(seed)
    verts, faces = [], []
    n = max(1, int(crop["mergedBladesMm"]))
    nseg = max(1, int(crop["bladeSegments"]) - 2)
    for b in range(n):
        az = 2.0 * math.pi * b / n + prng(-0.4, 0.4)
        _blade_strip(verts, faces, az,
                     math.radians(prng(crop["leanDeg"][0], crop["leanDeg"][1])),
                     math.radians(prng(crop["mergedDroopDeg"][0], crop["mergedDroopDeg"][1])),
                     prng(prot["lengthMm"][0], prot["lengthMm"][1]),
                     prng(prot["widthMm"][0], prot["widthMm"][1]),
                     nseg, crop["bladeWidthProfile"], 0.0, 1.0)
    return verts, faces


def _ridge_plot(P, crop, p, rigid, mats, stats):
    """Plot D far-LOD crop: one tent ridge strip per row line."""
    xa, xb = p["ridgeXMm"]
    step = p["ridgeStepMm"]
    inset = P.get("plots.cropInsetMm")
    zen = p["bed"]["seed"]
    rg = crop["ridge"]
    cz0, cz1 = p["bundRectMm"][2] + inset, p["bundRectMm"][3] - inset
    n = max(1, int((cz1 - cz0) / step))
    nseg = max(2, int(round((xb - xa) / rg["segMm"])) + 1)
    bedf = _BED_FNS.get(p["id"])
    datum = P.get("world.datumMm")
    verts, faces = [], []
    for r in range(n):
        zc = cz0 + (r + 0.5) * step
        base = len(verts)
        for k in range(nseg):
            x = xa + (xb - xa) * k / float(nseg - 1)
            n1 = _vnoise(x / rg["segMm"], zc / rg["segMm"], zen + 2 * r)
            n2 = _vnoise(x / rg["segMm"] + 11.0, zc / rg["segMm"], zen + 2 * r + 1)
            h = rg["heightMm"] * (1.0 + (n1 - 0.5) * 2.0 * rg["heightJitterFrac"])
            w = rg["widthMm"] * (1.0 + (n2 - 0.5) * 2.0 * rg["widthJitterFrac"])
            y = bedf(x, zc) if bedf else datum
            verts.append((x, y, zc - w / 2.0))
            verts.append((x, y + h, zc))
            verts.append((x, y, zc + w / 2.0))
        for k in range(nseg - 1):
            a = base + k * 3
            b = a + 3
            faces.append((a, b, b + 1, a + 1))
            faces.append((a + 1, b + 1, b + 2, a + 2))
    _emit("Farm_Ridge_%s" % p["id"], verts, faces, (mats or {}).get("paddyRipe"), rigid, stats)


def build_crop(P, rigid, mats, mkmod=None, tube_spot=None):
    """Transplant-grid crop: instanced full clumps near the node + merged rows.

    `tube_spot` is the stilling-tube axis (x, z) on its boom; crop keeps
    crop.tubeClearMm away from it so the ultrasonic cone has clear air.
    """
    stats = {"objects": 0, "tris": 0, "instances": 0}
    crop = P.get("crop")
    _touch(P, "crop", crop)
    inset = P.get("plots.cropInsetMm")
    sr, sh = crop["spacingRowMm"], crop["spacingHillMm"]
    keep_r, near_r, t1r = crop["keepOutMm"], crop["nearBandMm"], crop["tier1RadiusMm"]
    tclear = crop["tubeClearMm"]
    jit, off_frac = crop["rowJitterRatio"], crop["rowOffStageFrac"]
    hfac = crop["rowHeightFactorMm"]
    datum = P.get("world.datumMm")
    # No hills under a bund: the node bund crosses plot A through the origin,
    # and edge bunds are only kept clear by cropInsetMm. Every hill is tested
    # against every bund segment (2D distance, base half-width + mud gap).
    bsegs = P.get("bunds.list")
    bclear = P.get("bunds.baseMm") / 2.0 + 60.0
    nvar = max(1, int(crop["variantsPerStage"]))
    stages = [k for k in crop["prototypes"] if not k.startswith("$")]
    base_seed = int(P.get("world.terrainNoise.seed"))
    full, merged = {}, {}
    for si, stage in enumerate(stages):
        for v in range(nvar):
            full[(stage, v)] = _clump_proto(P, crop, stage, v, base_seed + si * nvar + v)
        merged[stage] = _merged_proto(P, crop, stage, base_seed + si)
    proto_me = {}
    proto_tris = {}
    for key, (pv, pf) in full.items():
        proto_me[key] = _mesh_data("Farm_Clump_%s_%d" % key, pv, pf, _stage_mat(mats, key[0]))
        proto_tris[key] = _tris(pf)
    inst = {}
    for i, p in _plot_iter(P):
        if p["cropKind"] == "ridge":
            _ridge_plot(P, crop, p, rigid, mats, stats)
            continue
        kind = p["cropKind"]
        default = p["stageDefault"]
        lx0, lx1 = p["bundRectMm"][0] + inset, p["bundRectMm"][1] - inset
        lz0, lz1 = p["bundRectMm"][2] + inset, p["bundRectMm"][3] - inset
        nrows = max(1, int((lz1 - lz0) / sr))
        nhills = max(1, int((lx1 - lx0) / sh))
        prng = _rng(int(p["bed"]["seed"]))
        bedf = _BED_FNS.get(p["id"])
        gaps = set()
        for _q in range(int(crop["gapRuns"])):
            gr = int(prng(0, nrows - 0.999))
            gh = int(prng(0, nhills - 0.999))
            gl = max(1, int(round(prng(crop["gapRunHillsMm"][0], crop["gapRunHillsMm"][1]))))
            for k in range(gl):
                gaps.add((gr, gh + k))
        is_awd = p["state"] == "awd"
        for r in range(nrows):
            rowf = hfac[0] + (hfac[1] - hfac[0]) * prng()
            stage = default
            if prng() < off_frac:
                stage = stages[(stages.index(default) + 1) % len(stages)]
            row_v, row_f = [], []
            for h in range(nhills):
                if (r, h) in gaps:
                    continue
                px = lx0 + (h + 0.5) * sh + (prng() - 0.5) * 2.0 * jit * sh
                pz = lz0 + (r + 0.5) * sr + (prng() - 0.5) * 2.0 * jit * sr
                d2 = px * px + pz * pz
                if d2 < keep_r * keep_r or prng() < p["skipFrac"]:
                    continue
                if (tube_spot is not None
                        and (px - tube_spot[0]) ** 2 + (pz - tube_spot[1]) ** 2
                        < tclear * tclear):
                    continue
                if any(_seg_dist2(px, pz, b["x0Mm"], b["z0Mm"], b["x1Mm"], b["z1Mm"])
                       < bclear * bclear for b in bsegs):
                    continue
                y = bedf(px, pz) if bedf else datum
                if is_awd and y < datum - P.get("awd.puddleCarveMm"):
                    continue
                st = stage
                for zn in p["stageZonesMm"]:
                    if zn["x0Mm"] <= px <= zn["x1Mm"] and zn["z0Mm"] <= pz <= zn["z1Mm"]:
                        st = zn["stage"]
                if d2 < near_r * near_r:
                    u = prng()
                    acc = 0.0
                    st = default
                    for mix in crop["nearStageMix"]:
                        acc += mix["frac"]
                        if u <= acc:
                            st = mix["stage"]
                            break
                lo, hi = crop["prototypes"][st]["lengthMm"]
                s = prng(lo, hi) / (0.5 * (lo + hi))
                yaw = 2.0 * math.pi * prng()
                if kind == "clumpsNear" and d2 < t1r * t1r:
                    key = (st, min(nvar - 1, int(prng(0, nvar))))
                    inst.setdefault(key, []).append((px, y, pz, yaw, s, rowf))
                    stats["instances"] += 1
                    stats["objects"] += 1
                    stats["tris"] += proto_tris[key]
                else:
                    gv, gf = merged[st]
                    cy, sy = math.cos(yaw), math.sin(yaw)
                    base = len(row_v)
                    for (vx, vy, vz) in gv:
                        sx, syz = vx * s, vz * s
                        row_v.append((px + sx * cy + syz * sy, y + vy * s * rowf, pz - sx * sy + syz * cy))
                    row_f.extend(tuple(base + i2 for i2 in f) for f in gf)
            if row_v:
                _emit("Farm_Row_%s_%02d" % (p["id"], r), row_v, row_f, _stage_mat(mats, stage), rigid, stats)
    if HAVE_BPY:
        for key, lst in inst.items():
            me = proto_me[key]
            if me is None:
                continue
            for (px, py, pz, yaw, s, rowf) in lst:
                ob = bpy.data.objects.new("Farm_Hill_%s_%d" % key, me)
                bpy.context.collection.objects.link(ob)
                mk.place(ob, (px, py, pz), (0.0, math.degrees(yaw), 0.0), parent=_rigid_mx(rigid),
                         extra=Matrix.Diagonal((s, s * rowf, s, 1.0)))
                _parent_to(ob, rigid)
    return stats

# --------------------------------- chunk 3a: weeds / AWD tube / far bank

def _tuft_proto(wd, bw, seed):
    """Weed tuft (M12): a few short flat strips, smaller than the rice."""
    prng = _rng(seed)
    verts, faces = [], []
    n = max(1, int(round(prng(wd["bladesMm"][0], wd["bladesMm"][1]))))
    for b in range(n):
        az = 2.0 * math.pi * b / n + prng(-0.5, 0.5)
        droop = math.radians(prng(wd["droopDeg"][0], wd["droopDeg"][1]))
        _blade_strip(verts, faces, az, droop * 0.25, droop,
                     prng(wd["lengthMm"][0], wd["lengthMm"][1]),
                     prng(wd["widthMm"][0], wd["widthMm"][1]),
                     1, bw, 0.0, 1.0)
    return verts, faces


def build_weeds(P, rigid, mats, mkmod=None):
    """Instanced tufts along bund crowns, path edges and channel berms."""
    stats = {"objects": 0, "tris": 0, "instances": 0}
    wd = P.get("weeds")
    _touch(P, "weeds", wd)
    bw = P.get("crop.bladeWidthProfile")
    bunds = P.get("bunds")
    pth = P.get("path")
    ch = P.get("channel")
    seed = int(wd["seed"])
    nvar = max(1, int(wd["tuftVariants"]))
    protos = [_tuft_proto(wd, bw, seed + v) for v in range(nvar)]
    meshes = [_mesh_data("Farm_Weed_%d" % v, pv, pf, (mats or {}).get("weed"))
              for v, (pv, pf) in enumerate(protos)]
    tris = [_tris(protos[v][1]) for v in range(nvar)]
    prng = _rng(seed)
    skip = wd["skipFrac"]
    spots = []
    sp0, sp1 = wd["bundSpacingMm"]
    for i, b in enumerate(bunds["list"]):
        ax, az, bx, bz = b["x0Mm"], b["z0Mm"], b["x1Mm"], b["z1Mm"]
        L = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / L, (bz - az) / L
        t = prng(sp0, sp1) * 0.5
        while t < L:
            if prng() >= skip:
                off = prng(-wd["bundOffsetMm"], wd["bundOffsetMm"])
                wx, wy, wz = _BUND_FNS[i](t / L)
                spots.append((wx + uz * off, wy, wz - ux * off))
            t += prng(sp0, sp1)
    sp = wd["pathEdgeSpacingMm"]
    x = pth["startXMm"] + sp * 0.5
    while x < pth["endXMm"]:
        for s in (-1.0, 1.0):
            if prng() >= skip:
                spots.append((x, pth["surfaceYMm"],
                              pth["centreZMm"] + s * (pth["widthMm"] / 2.0 + wd["pathEdgeOffsetMm"])))
        x += sp
    sc = wd["channelEdgeSpacingMm"]
    oc = wd["channelEdgeOffsetMm"]
    x = ch["startXMm"] + sc * 0.5
    while x < ch["endXMm"]:
        for s in (-1.0, 1.0):
            if prng() >= skip:
                spots.append((x, ch["bermYMm"], ch["centreZMm"] + s * oc + prng(-0.1 * oc, 0.1 * oc)))
        x += sc
    for (wx, wy, wz) in spots:
        v = min(nvar - 1, int(prng(0, nvar)))
        yaw = 2.0 * math.pi * prng()
        stats["instances"] += 1
        stats["objects"] += 1
        stats["tris"] += tris[v]
        if HAVE_BPY:
            ob = bpy.data.objects.new("Farm_Weed_%d" % v, meshes[v])
            bpy.context.collection.objects.link(ob)
            mk.place(ob, (wx, wy, wz), (0.0, math.degrees(yaw), 0.0), parent=_rigid_mx(rigid))
            _parent_to(ob, rigid)
    return stats


def _closed_volume(ob):
    """True enclosed volume in mm3 (bmesh, full triangulation).

    meshkit.volume() sums only the FIRST triangle of each polygon: fine on the
    simple primitives it meters, but on a post-boolean mesh of n-gons 13.5 m
    from the origin the error terms stop cancelling and it reported the
    perforated tube as 64x bigger than before. This meter is triangulation-
    correct, which is what "did the holes remove material" needs.
    """
    if ob is None or not HAVE_BPY:
        return 0.0
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    v = abs(bm.calc_volume(signed=True)) if len(bm.faces) else 0.0
    bm.free()
    return v


def _recalc_normals(ob):
    """Outward normals for a CLOSED hand-rolled mesh.

    The AWD tube and its hole cutters are built here vertex by vertex, unlike
    meshkit primitives which come out of bmesh already wound. The EXACT
    boolean solver reads winding to decide inside/outside, and meshkit's
    before/after volume probe is only translation-invariant on a consistently
    wound shell -- with mixed winding the DIFFERENCE looked like it had no-op'd
    (the tube "grew" to 64x its volume) and the build aborted.
    """
    if ob is None or not HAVE_BPY:
        return ob
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


def _cut_cyl(name, cx, cy, cz, axis, dia, length, rigid):
    """Throwaway radial cutter cylinder in the JS frame (axis 'x' or 'z')."""
    r = dia / 2.0
    n = 10
    verts, faces = [], []
    for k in range(n):
        a = 2.0 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        if axis == "x":
            verts.append((cx - length / 2.0, cy + r * c, cz + r * s))
            verts.append((cx + length / 2.0, cy + r * c, cz + r * s))
        else:
            verts.append((cx + r * c, cy + r * s, cz - length / 2.0))
            verts.append((cx + r * c, cy + r * s, cz + length / 2.0))
    for k in range(n):
        a, b = 2 * k, 2 * ((k + 1) % n)
        faces.append((a, b, b + 1, a + 1))
    faces.append(tuple(range(0, 2 * n, 2)))
    faces.append(tuple(range(1, 2 * n, 2)))
    return _recalc_normals(_emit(name, verts, faces, None, rigid, None))


def build_awd(P, rigid, mats, mkmod=None):
    """AWD field-water tube: revolved wall, perforated band, water-table disc."""
    stats = {"objects": 0, "tris": 0}
    awd = P.get("awd")
    _touch(P, "awd", awd)
    tube = awd["tube"]
    datum = P.get("world.datumMm")
    bedf = _BED_FNS.get("B")
    x, zz = tube["xMm"], tube["zMm"]
    y0 = bedf(x, zz) if bedf else datum
    ro = tube["odMm"] / 2.0
    ri = ro - tube["wallMm"]
    top = y0 + tube["topAboveSoilMm"]
    bot = top - tube["lengthMm"]
    seg = 24
    verts, faces = [], []
    for k in range(seg):
        a = 2.0 * math.pi * k / seg
        c, s = math.cos(a), math.sin(a)
        verts.append((x + ro * c, bot, zz + ro * s))
        verts.append((x + ro * c, top, zz + ro * s))
        verts.append((x + ri * c, top, zz + ri * s))
        verts.append((x + ri * c, bot, zz + ri * s))
    for k in range(seg):
        a, b = 4 * k, 4 * ((k + 1) % seg)
        faces.append((a, b, b + 1, a + 1))
        faces.append((a + 1, b + 1, b + 2, a + 2))
        faces.append((a + 2, b + 2, b + 3, a + 3))
        faces.append((a + 3, b + 3, b, a))
    ob = _emit("Farm_AwdTube", verts, faces, (mats or {}).get("pipe"), rigid, stats)
    _recalc_normals(ob)
    wt = y0 + awd["tableLevelMm"]
    wv = [(x, wt, zz)]
    for k in range(16):
        a = 2.0 * math.pi * k / 16
        wv.append((x + ri * math.cos(a), wt, zz + ri * math.sin(a)))
    wf = [(0, k + 1, (k % 16) + 2) for k in range(16)]
    _emit("Farm_AwdWater", wv, wf, (mats or {}).get("waterPond"), rigid, stats)
    rows = max(1, int(tube["holeRows"]))
    cols = max(1, int(tube["holeVisibleCount"]) // rows)
    cutters = []
    if HAVE_BPY and ob is not None:
        for r in range(rows):
            hy = top - tube["holePitchMm"] * (r + 0.5)
            for c in range(cols):
                a = 2.0 * math.pi * c / cols
                dx, dz = math.cos(a), math.sin(a)
                axis = "x" if abs(dx) >= abs(dz) else "z"
                cutters.append(_cut_cyl("Farm_Hole_c%d_r%d" % (c, r), x + dx * ro, hy, zz + dz * ro,
                                        axis, tube["holeDiaMm"], tube["wallMm"] * 4.0, rigid))
        if cutters:
            before = _closed_volume(ob)
            mk.boolean(ob, cutters, expect_removal=False)
            after = _closed_volume(ob)
            if after >= before - 1.0:
                raise RuntimeError("Farm_AwdTube: holes removed nothing (%.1f -> %.1f mm3)"
                                   % (before, after))
    return stats


def _blob(verts, faces, cx, cy, cz, r, squash, rings, segs, prng, disp=0.12):
    """Squashed merged lat/long blob (foliage mass, never a cone).

    `disp` is the PER-VERTEX radial displacement fraction: a canopy clump is an
    IRREGULAR squashed sphere, not a ringed shell (uniform rings read as a
    faceted dome - the first pass's failure).
    """
    base = len(verts)
    verts.append((cx, cy + r * squash, cz))
    for iy in range(1, rings):
        v = math.pi * iy / rings
        for ix in range(segs):
            u = 2.0 * math.pi * ix / segs
            rr = r * (1.0 + (prng() - 0.5) * 2.0 * disp)
            verts.append((cx + math.sin(v) * math.cos(u) * rr, cy + math.cos(v) * rr * squash,
                          cz + math.sin(v) * math.sin(u) * rr))
    verts.append((cx, cy - r * squash, cz))
    bot = len(verts) - 1

    def row(iy):
        return base + 1 + (iy - 1) * segs

    for iy in range(1, rings):
        a = row(iy)
        for ix in range(segs):
            j = (ix + 1) % segs
            if iy == 1:
                faces.append((base, a + ix, a + j))
            if iy < rings - 1:
                b = row(iy + 1)
                faces.append((a + ix, b + ix, b + j, a + j))
            else:
                faces.append((bot, a + j, a + ix))


def _limb(verts, faces, x0, y0, z0, dx, dy, dz, r0, r1, sides, segs):
    """Tapered prism (trunk segment or branch) along (dx,dy,dz), appended.

    Returns the far end point so a caller can chain another segment or hang a
    canopy clump off it. Rings are stitched closed, so the part is watertight.
    """
    L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1.0
    ax, ay, az = dx / L, dy / L, dz / L
    s1, s2 = _frame(ax, ay, az)
    rings = []
    for k in range(segs + 1):
        t = k / float(segs)
        rr = r0 + (r1 - r0) * (t ** 0.85)
        ring = []
        for q in range(sides):
            a = 2.0 * math.pi * q / sides
            ca, sa = math.cos(a), math.sin(a)
            ring.append((x0 + ax * L * t + (s1[0] * ca + s2[0] * sa) * rr,
                         y0 + ay * L * t + (s1[1] * ca + s2[1] * sa) * rr,
                         z0 + az * L * t + (s1[2] * ca + s2[2] * sa) * rr))
        rings.append(ring)
    b0 = len(verts)
    vv, ff = _stitch(rings)
    verts.extend(vv)
    faces.extend(tuple(b0 + i for i in f) for f in ff)
    return (x0 + ax * L, y0 + ay * L, z0 + az * L)


def _tree_proto(tr, seed):
    """Broadleaf prototype at the origin: tapering trunk, visible limbs, and a
    canopy of overlapping irregular clumps in three tonal bands.

    A crown is 3-6 m across on an 8-15 m tree (reference treeline), NOT a
    plate-canopy on a stick and NOT a 3 m bush (the earlier pass). The trunk
    carries 3-5 visible branch cylinders into the canopy; each clump is an
    irregular vertex-displaced squashed sphere, three tone groups by height so
    the crown reads lit on top and shaded below.

    Returns (trunk module, [tone modules]) where a module is (verts, faces).
    """
    prng = _rng(seed)
    H = prng(tr["heightMm"][0], tr["heightMm"][1])
    clear = H * prng(tr["clearFrac"][0], tr["clearFrac"][1])
    dia = prng(tr["trunkDiaMm"][0], tr["trunkDiaMm"][1])
    sides = max(4, int(tr["trunkSidesMm"]))
    r0 = dia * 0.5
    rtop = r0 * tr["topDiaFrac"]
    rmid = (r0 + rtop) * 0.5
    crown_r = prng(tr["crownRMm"][0], tr["crownRMm"][1])
    lean = math.radians(prng(tr["leanDeg"][0], tr["leanDeg"][1]))
    laz = 2.0 * math.pi * prng()
    lx, lz = math.sin(laz) * math.sin(lean), math.cos(laz) * math.sin(lean)
    cx, cz = lx * H * 0.16, lz * H * 0.16
    cy = clear + crown_r * tr["crownHeightFrac"]
    midx, midy, midz = cx * 0.4, clear * 0.85, cz * 0.4

    tv, tf = [], []
    _limb(tv, tf, 0.0, 0.0, 0.0, midx, midy, midz, r0, rmid, sides, 2)
    _limb(tv, tf, midx, midy, midz, cx - midx, cy - midy, cz - midz, rmid, rtop, sides, 2)
    nl = max(2, int(round(prng(tr["limbCountMm"][0], tr["limbCountMm"][1]))))
    for li in range(nl):
        la = 2.0 * math.pi * li / nl + prng(-0.4, 0.4)
        f = prng(0.5, 0.88)
        if f <= 0.5:
            px, py, pz = midx * (f / 0.5), midy * (f / 0.5), midz * (f / 0.5)
        else:
            g = (f - 0.5) / 0.5
            px, py, pz = (midx + (cx - midx) * g, midy + (cy - midy) * g, midz + (cz - midz) * g)
        r_at = r0 + (rtop - r0) * f
        el = math.radians(prng(tr["limbElevDeg"][0], tr["limbElevDeg"][1]))
        L = crown_r * prng(tr["limbSpreadMm"][0], tr["limbSpreadMm"][1])
        _limb(tv, tf, px, py, pz,
              math.sin(la) * math.cos(el) * L, math.sin(el) * L, math.cos(la) * math.cos(el) * L,
              r_at * 0.52, r_at * 0.14, max(4, sides - 3), 2)

    tones = [([], []), ([], []), ([], [])]
    nc = max(4, int(round(prng(tr["canopyClumpsMm"][0], tr["canopyClumpsMm"][1]))))
    rb, sb = int(tr["blobRingsMm"]), int(tr["blobSegsMm"])
    for ci in range(nc):
        u = (ci + 0.5) / nc
        ca = 2.0 * math.pi * ((ci * 0.6180339887) % 1.0) + prng(-0.35, 0.35)
        ringr = (crown_r * (0.22 + 0.78 * math.sin(math.pi * (0.16 + 0.72 * u)))
                 * prng(0.55, 1.0))
        yr = cy + (u - 0.45) * H * tr["crownHeightFrac"] + prng(-0.045, 0.045) * H
        rr = prng(tr["clumpRMm"][0], tr["clumpRMm"][1]) * (0.8 + 0.45 * math.sin(math.pi * u))
        tone = 0 if u >= 0.62 else (1 if u >= 0.32 else 2)
        cv, cf = tones[tone]
        _blob(cv, cf, cx + math.cos(ca) * ringr, yr, cz + math.sin(ca) * ringr, rr,
              tr["canopySquash"], rb, sb, prng, tr["clumpDispFrac"])
    return [(tv, tf)] + [tuple(t) for t in tones]


def _leaflet_frond(verts, faces, x, y, z, az, elev_deg, droop_deg, length, spine_w, pairs, leaf_len, leaf_w):
    """Coconut frond: bent tapering spine + paired flat leaflets off it.

    A bare drooping strip is a wire; a palm reads from its frond SILHOUETTE
    against the sky, so each spine carries `pairs` single-quad leaflets that
    grow longer and hang lower toward the tip. Everything here is a flat
    strip or quad, never a rod.

    The spine's tangent starts `elev_deg` above horizontal (radiating outward)
    and sweeps to `droop_deg` from vertical at the tip (>90 = tips hang below
    horizontal, the coconut read). Returns the tip point.
    """
    hx, hz = math.sin(az), math.cos(az)
    perpx, perpz = math.cos(az), -math.sin(az)
    nseg = 6
    seg = length / nseg
    px, py, pz = x, y, z
    t0 = math.radians(90.0 - elev_deg)
    t1 = math.radians(droop_deg)
    ring0 = len(verts)
    st = []
    for k in range(nseg + 1):
        t = k / float(nseg)
        if k > 0:
            ang = t0 + (t1 - t0) * (t ** 1.25)
            px += hx * seg * math.sin(ang)
            py += seg * math.cos(ang)
            pz += hz * seg * math.sin(ang)
        w = spine_w * (1.0 - 0.55 * t)
        verts.append((px - perpx * w * 0.5, py, pz - perpz * w * 0.5))
        verts.append((px + perpx * w * 0.5, py, pz + perpz * w * 0.5))
        st.append((px, py, pz, w))
    for k in range(nseg):
        a = ring0 + k * 2
        faces.append((a, a + 2, a + 3, a + 1))
    for j in range(pairs):
        u = (j + 0.5) / pairs
        fu = 0.12 + 0.82 * u
        si = min(nseg - 1, int(fu * nseg))
        f = fu * nseg - si
        bx = st[si][0] + (st[si + 1][0] - st[si][0]) * f
        by = st[si][1] + (st[si + 1][1] - st[si][1]) * f
        bz = st[si][2] + (st[si + 1][2] - st[si][2]) * f
        sw = st[si][3] * 0.5
        ln = leaf_len * (0.5 + 0.75 * math.sin(math.pi * (0.18 + 0.82 * u)))
        elev = math.radians(16.0 + 46.0 * u)
        hw = leaf_w * 0.5 * (0.7 + 0.55 * u)
        for s in (-1.0, 1.0):
            ax = bx + perpx * s * sw
            aze = bz + perpz * s * sw
            tx = ax + perpx * s * math.cos(elev) * ln
            ty = by - math.sin(elev) * ln
            tz = aze + perpz * s * math.cos(elev) * ln
            b0 = len(verts)
            verts.append((ax - hx * sw * 0.6, by, aze - hz * sw * 0.6))
            verts.append((ax + hx * sw * 0.6, by, aze + hz * sw * 0.6))
            verts.append((tx + hx * hw, ty, tz + hz * hw))
            verts.append((tx - hx * hw, ty, tz - hz * hw))
            faces.append((b0, b0 + 1, b0 + 2, b0 + 3))


def _palm_proto(pm, seed):
    """Coconut palm prototype at the origin: curved ringed trunk + frond crown.

    The trunk is a smooth tapering loft with 10 sides and fine stations, its
    radius modulated per station so the growth-ring texture is in the GEOMETRY
    (a crown shaft cone sits under the fronds). The crown is 15-20 fronds in two
    tonal groups plus hanging dead fronds.

    Returns (trunk module, [frond tone modules]) where a module is (verts, faces).
    """
    prng = _rng(seed)
    th = prng(pm["trunkHMm"][0], pm["trunkHMm"][1])
    dia = prng(pm["trunkDiaMm"][0], pm["trunkDiaMm"][1])
    lean = math.radians(prng(pm["leanDeg"][0], pm["leanDeg"][1]))
    curve = prng(pm["trunkCurveMm"][0], pm["trunkCurveMm"][1])
    sides = max(6, int(pm["sidesMm"]))
    st_n = max(4, int(pm["stationsMm"]))
    laz = 2.0 * math.pi * prng()
    caz = laz + 1.15
    axis = []
    rseed = seed * 7 + 3
    for k in range(st_n):
        t = k / float(st_n - 1)
        bow = curve * math.sin(math.pi * t)
        bx = math.sin(laz) * math.sin(lean) * th * t + math.cos(caz) * bow
        by = math.cos(lean) * th * t
        bz = math.cos(laz) * math.sin(lean) * th * t + math.sin(caz) * bow
        rr = dia * 0.5 * (1.0 - (1.0 - pm["topDiaFrac"]) * (t ** 0.92))
        # ring texture: a fine per-station radius modulation (frond scars)
        rr *= 1.0 + pm["ringBulgeFrac"] * (2.0 * _hash01(k, 1, rseed) - 1.0)
        axis.append((bx, by, bz, rr))
    rings = [[(bx + math.cos(2.0 * math.pi * q / sides) * rr, by,
               bz + math.sin(2.0 * math.pi * q / sides) * rr) for q in range(sides)]
             for (bx, by, bz, rr) in axis]
    tv, tf = _stitch(rings)
    tx, ty, tz = axis[-1][0], axis[-1][1], axis[-1][2]
    top_r = axis[-1][3]
    # crown shaft: the swelled base the fronds grow out of
    _limb(tv, tf, tx, ty, tz, 0.0, pm["crownShaftMm"], 0.0,
          top_r * pm["crownShaftBulgeFrac"], top_r * 0.42, sides, 2)
    ty += pm["crownShaftMm"] * 0.62
    groups = [([], []), ([], [])]
    nf = max(1, int(round(prng(pm["frondsMm"][0], pm["frondsMm"][1]))))
    for b in range(nf):
        az = 2.0 * math.pi * b / nf + prng(-0.4, 0.4)
        elev = math.radians(prng(pm["frondElevDeg"][0], pm["frondElevDeg"][1]))
        fv, ff = groups[b % 2]
        _leaflet_frond(fv, ff, tx, ty, tz, az, elev,
                       prng(pm["frondDroopDeg"][0], pm["frondDroopDeg"][1]),
                       prng(pm["frondLenMm"][0], pm["frondLenMm"][1]),
                       prng(pm["spineWidthMm"][0], pm["spineWidthMm"][1]),
                       max(2, int(round(prng(pm["leafletPairsMm"][0], pm["leafletPairsMm"][1])))),
                       prng(pm["leafletLenMm"][0], pm["leafletLenMm"][1]),
                       prng(pm["leafletWidthMm"][0], pm["leafletWidthMm"][1]))
    nd = max(0, int(round(prng(pm["deadFrondsMm"][0], pm["deadFrondsMm"][1]))))
    dv, df = [], []
    for b in range(nd):
        az = 2.0 * math.pi * b / max(1, nd) + prng(-0.6, 0.6)
        _leaflet_frond(dv, df, tx, ty, tz, az, 0.0,
                       prng(pm["deadDroopDeg"][0], pm["deadDroopDeg"][1]),
                       prng(pm["frondLenMm"][0], pm["frondLenMm"][1]) * 0.8,
                       prng(pm["spineWidthMm"][0], pm["spineWidthMm"][1]) * 0.6,
                       3, prng(pm["leafletLenMm"][0], pm["leafletLenMm"][1]) * 0.5,
                       prng(pm["leafletWidthMm"][0], pm["leafletWidthMm"][1]) * 0.6)
    return [(tv, tf)] + [group for group in groups] + [(dv, df)]


def _bush_proto(sc, seed, rings, segs, bw):
    """Scrub bush prototype at the origin: leaf-strip fan on a dense core.

    Reference scrub is dense leafy bushes about a metre tall, not blobs: the
    squashed core keeps the mass opaque from low angles and the flat leaf
    strips (same blade language as the rice) give it a broken leafy edge.
    """
    prng = _rng(seed)
    r = prng(sc["rMm"][0], sc["rMm"][1])
    lv, lf = [], []
    # Mound-dominant: the core IS the bush, the leaves are its fringe. A small
    # core with long leaves radiating from one point read as a flat sea-star.
    _blob(lv, lf, 0.0, r * 0.55, 0.0, r * 0.85, sc["coreSquash"],
          rings, segs, prng)
    nl = int(round(prng(sc["leafCountMm"][0], sc["leafCountMm"][1])))
    for li in range(nl):
        a = 2.0 * math.pi * ((li * 0.6180339887) % 1.0) + prng(-0.15, 0.15)
        lean = math.radians(prng(sc["leafLeanDeg"][0], sc["leafLeanDeg"][1]))
        droop = math.radians(prng(sc["leafDroopDeg"][0], sc["leafDroopDeg"][1]))
        tv, tf = [], []
        _blade_strip(tv, tf, a, lean, droop,
                     prng(sc["leafLenMm"][0], sc["leafLenMm"][1]),
                     prng(sc["leafWidthMm"][0], sc["leafWidthMm"][1]),
                     2, bw, 0.0, 1.0)
        dx = math.sin(a) * r * prng(0.25, 0.6)
        dz = math.cos(a) * r * prng(0.25, 0.6)
        # Leaves grow out of the UPPER core (ringed around it), not from the
        # ground below it: the first pass started them at the base, which read
        # as a flat spiky star lying on the mud.
        dy = r * sc["squash"] * prng(0.35, 0.8)
        b0 = len(lv)
        lv.extend((vx + dx, vy + dy, vz + dz) for (vx, vy, vz) in tv)
        lf.extend(tuple(b0 + i for i in f) for f in tf)
    return lv, lf


def _instances(name, mods, rigid, spots, stats, smooth=False):
    """Instance one prototype (list of (verts, faces, mat) modules) at spots.

    `spots` = (x, y, z, yaw_rad, scale). The prototype datablocks are built
    once and every placement is a linked object: a grove is three palms
    rotated and scaled, not thirty palms' worth of mesh -- which is also what
    keeps the whole farm inside its triangle budget.
    """
    for mi, (verts, faces, mat) in enumerate(mods):
        stats["objects"] += len(spots)
        stats["instances"] = stats.get("instances", 0) + len(spots)
        stats["tris"] += _tris(faces) * len(spots)
        if not HAVE_BPY:
            continue
        me = _mesh_data("%s_%d" % (name, mi), verts, faces, mat, smooth)
        if me is None:
            continue
        for (x, y, z, yaw, s) in spots:
            ob = bpy.data.objects.new("%s_%d" % (name, mi), me)
            bpy.context.collection.objects.link(ob)
            mk.place(ob, (x, y, z), (0.0, math.degrees(yaw), 0.0),
                     parent=_rigid_mx(rigid), extra=Matrix.Diagonal((s, s, s, 1.0)))
            _parent_to(ob, rigid)


def build_horizon(P, rigid, mats, mkmod=None):
    """Instanced vegetation (palm line, tree/palm belts, scrub) + far ridges.

    One prototype per variant and linked instances per placement: the whole
    horizon is a handful of palm and tree prototypes rotated and scaled, which
    is what keeps a grove affordable inside the triangle budget.
    """
    stats = {"objects": 0, "tris": 0}
    hz = P.get("horizon")
    _touch(P, "horizon", hz)
    datum = P.get("world.datumMm")
    ground = datum - hz["sinkMm"]
    bw = P.get("crop.bladeWidthProfile")
    tr, pm, sc = hz["tree"], hz["palm"], hz["scrub"]
    bark = (mats or {}).get("bark")
    fcan = (mats or {}).get("farCanopy")
    fcanhi = (mats or {}).get("canopyHi")
    fcanlo = (mats or {}).get("canopyLo")
    deadf = (mats or {}).get("deadFrond")
    ptrunk = (mats or {}).get("palmTrunk")
    fscrub = (mats or {}).get("farScrub")
    # Tone pairing: tree modules are (trunk, [clump tones hi/mid/lo]); palm
    # modules are (trunk, [frond tones, dead fronds]); each tone group is its
    # own mesh so one prototype tree carries 3 canopy tones at no per-instance
    # cost beyond three linked objects. Palm fronds get their own two-sided
    # materials (mid-green top / dark underside + a translucent lobe) instead
    # of the shared canopy tones, which turned the crown into a black mass
    # against the sky.
    frond = (mats or {}).get("frond")
    if frond is None:
        frond = fcanhi
    frondlo = (mats or {}).get("frondLo")
    if frondlo is None:
        frondlo = fcanlo
    tree_mats = (bark, fcanhi, fcan, fcanlo)
    palm_mats = (ptrunk, frond, frondlo, deadf)
    palm_protos = [_palm_proto(pm, 500 + 11 * v)
                   for v in range(max(1, int(pm["variantsMm"])))]
    tree_protos = [_tree_proto(tr, 600 + 17 * v)
                   for v in range(max(1, int(tr["variantsMm"])))]
    bush_protos = [_bush_proto(sc, 700 + 19 * v, int(tr["blobRingsMm"]),
                               int(tr["blobSegsMm"]), bw)
                   for v in range(max(1, int(sc["variantsMm"])))]
    for bi, band in enumerate(hz["bands"]):
        _touch(P, "horizon.bands.%d" % bi, band)
        prng = _rng(int(band["seed"]))
        placed = []
        for kind, count, spacing, scale_rng, protos, mod_mats in (
                ("Palm", int(band["palmsMm"]), pm["minSpacingMm"], pm["scaleMm"],
                 palm_protos, palm_mats),
                ("Tree", int(band["treesMm"]), tr["minSpacingMm"], tr["scaleMm"],
                 tree_protos, tree_mats)):
            for _q in range(count):
                for _t in range(8):
                    x = prng(band["xMm"][0], band["xMm"][1])
                    z = prng(band["zMm"][0], band["zMm"][1])
                    if all((x - qx) ** 2 + (z - qz) ** 2 > spacing * spacing
                           for qx, qz in placed):
                        placed.append((x, z))
                        v = min(len(protos) - 1, int(prng(0, len(protos))))
                        spots = [(x, ground, z, 2.0 * math.pi * prng(),
                                  prng(scale_rng[0], scale_rng[1]))]
                        mods = [(mv, mf, mat) for (mv, mf), mat
                                in zip(protos[v], mod_mats)]
                        _instances("Farm_Band%d_%s%d" % (bi, kind, v), mods,
                                   rigid, spots, stats)
                        break
    prng = _rng(int(sc["seed"]))
    placed = []
    want = int(sc["countMm"])
    guard = 0
    # Scrub is bund/far-bank vegetation: a blob scattered by these x/z bounds
    # alone landed as a 2.8 m faceted dome in the middle of the crop and the
    # channel water (the first real render's worst artefact). Keep it off the
    # plots, the channel and the path; what falls elsewhere stays.
    plots = P.get("plots.list")
    ch = P.get("channel")
    pth = P.get("path")

    def _blocked(x, z):
        m = sc["minSpacingMm"]
        for p in plots:
            r = p["bundRectMm"]
            if r[0] - m <= x <= r[1] + m and r[2] - m <= z <= r[3] + m:
                return True
        if ch["startXMm"] <= x <= ch["endXMm"] and abs(z - ch["centreZMm"]) <= ch["bermHalfMm"]:
            return True
        return bool(pth["startXMm"] <= x <= pth["endXMm"]
                    and abs(z - pth["centreZMm"]) <= pth["widthMm"] / 2.0 + m)

    while len(placed) < want and guard < want * 8:
        guard += 1
        x = prng(sc["xMm"][0], sc["xMm"][1])
        z = prng(sc["zMm"][0], sc["zMm"][1])
        if not all((x - qx) ** 2 + (z - qz) ** 2 > sc["minSpacingMm"] ** 2 for qx, qz in placed):
            continue
        if _blocked(x, z):
            continue
        placed.append((x, z))
        v = min(len(bush_protos) - 1, int(prng(0, len(bush_protos))))
        spots = [(x, ground, z, 2.0 * math.pi * prng(),
                  prng(sc["scaleMm"][0], sc["scaleMm"][1]))]
        _instances("Farm_Scrub%d" % v,
                   [(bush_protos[v][0], bush_protos[v][1], fscrub)],
                   rigid, spots, stats)
    _far_fields(P, mats, rigid, stats)
    return stats


def _far_fields(P, mats, rigid, stats):
    """Crop ridgelines beyond plot D (same tent language as plot D, far LOD)."""
    ff = P.get("horizon.farFields")
    _touch(P, "horizon.farFields", ff)
    rg = P.get("crop.ridge")
    datum = P.get("world.datumMm")
    for j, area in enumerate(ff):
        _touch(P, "horizon.farFields.%d" % j, area)
        x0, x1 = area["xMm"]
        z0, z1 = area["zMm"]
        step = area["stepMm"]
        sd = int(area["seed"])
        nseg = max(2, int(round((x1 - x0) / rg["segMm"])) + 1)
        n = max(1, int((z1 - z0) / step))
        verts, faces = [], []
        for r in range(n):
            zc = z0 + (r + 0.5) * step
            base = len(verts)
            for k in range(nseg):
                x = x0 + (x1 - x0) * k / float(nseg - 1)
                h = rg["heightMm"] * (1.0 + (_vnoise(x / rg["segMm"], zc / rg["segMm"], sd + 2 * r) - 0.5)
                                      * 2.0 * rg["heightJitterFrac"])
                w = rg["widthMm"] * (1.0 + (_vnoise(x / rg["segMm"] + 5.0, zc / rg["segMm"], sd + 2 * r + 1) - 0.5)
                                     * 2.0 * rg["widthJitterFrac"])
                verts.append((x, datum, zc - w / 2.0))
                verts.append((x, datum + h, zc))
                verts.append((x, datum, zc + w / 2.0))
            for k in range(nseg - 1):
                a = base + k * 3
                b = a + 3
                faces.append((a, b, b + 1, a + 1))
                faces.append((a + 1, b + 1, b + 2, a + 2))
        _emit("Farm_FarField_%d" % j, verts, faces, (mats or {}).get("farRipe"), rigid, stats)

# --------------- chunk 3b: materials / build_environment / preview / selftest

def _lin(h):
    """sRGB hex -> linear RGBA for node sockets (Blender colour is linear)."""
    c = mk.hex_rgba(h)
    return (mk.srgb_to_linear(c[0]), mk.srgb_to_linear(c[1]), mk.srgb_to_linear(c[2]), 1.0)


def _ring_centers(P, contract):
    """Ripple ring centres: the mast axis plus both revisions' tube positions."""
    ripple = P.get("water.ripple")
    _touch(P, "water.ripple", ripple)
    centers = [(ripple["mastXZMm"][0], ripple["mastXZMm"][1])]
    for rev in (contract.get("revisions") or {}).values():
        if isinstance(rev, dict) and "mast" in rev and "stillingTube" in rev:
            centers.append((rev["mast"]["od"] / 2.0 + ripple["tubeXOffsetMm"]
                            + rev["stillingTube"]["od"] / 2.0, ripple["tubeZMm"]))
    return centers


def _mat_bumps(nt, bsdf, spec, coord):
    """Noise -> chained Bump nodes; the first noise also spreads the roughness."""
    tex1 = None
    prev = None
    for i, b in enumerate(spec.get("bumps", spec.get("chop", []))):
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = 1.0 / b["featureMm"]
        tex.inputs["Detail"].default_value = 4.0
        tex.location = (-1100, -160.0 * i)
        nt.links.new(coord.outputs["Object"], tex.inputs["Vector"])
        bmp = nt.nodes.new("ShaderNodeBump")
        bmp.inputs["Strength"].default_value = b["strength"]
        bmp.inputs["Distance"].default_value = b["depthMm"]
        bmp.location = (-820, -160.0 * i)
        nt.links.new(tex.outputs["Fac"], bmp.inputs["Height"])
        if prev is not None:
            nt.links.new(prev, bmp.inputs["Normal"])
        prev = bmp.outputs["Normal"]
        if tex1 is None:
            tex1 = tex
    rr = spec["roughRange"]
    if rr > 0.0 and tex1 is not None:
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["To Min"].default_value = max(0.0, spec["rough"] - rr / 2.0)
        mr.inputs["To Max"].default_value = min(1.0, spec["rough"] + rr / 2.0)
        mr.location = (-820, -430)
        nt.links.new(tex1.outputs["Fac"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    return prev


def _mat_ring(nt, prev_normal, spec, coord, centers):
    """Decaying radial ripples at the tube spots (never a wave texture)."""
    ring = spec["ring"]
    total = None
    for i, (cx, cz) in enumerate(centers):
        dist = nt.nodes.new("ShaderNodeVectorMath")
        dist.operation = "DISTANCE"
        dist.location = (-1520, 140.0 * i)
        nt.links.new(coord.outputs["Object"], dist.inputs[0])
        dist.inputs[1].default_value = (cx, 0.0, cz)
        ph = nt.nodes.new("ShaderNodeMath")
        ph.operation = "MULTIPLY"
        ph.inputs[1].default_value = 2.0 * math.pi / ring["featureMm"]
        nt.links.new(dist.outputs["Value"], ph.inputs[0])
        sw = nt.nodes.new("ShaderNodeMath")
        sw.operation = "SINE"
        nt.links.new(ph.outputs[0], sw.inputs[0])
        dk = nt.nodes.new("ShaderNodeMath")
        dk.operation = "MULTIPLY"
        dk.inputs[1].default_value = -1.0 / ring["decayMm"]
        nt.links.new(dist.outputs["Value"], dk.inputs[0])
        ex = nt.nodes.new("ShaderNodeMath")
        ex.operation = "EXPONENT"
        nt.links.new(dk.outputs[0], ex.inputs[0])
        am = nt.nodes.new("ShaderNodeMath")
        am.operation = "MULTIPLY"
        am.inputs[1].default_value = ring["amp"] * ring["strength"]
        nt.links.new(sw.outputs[0], am.inputs[0])
        tr = nt.nodes.new("ShaderNodeMath")
        tr.operation = "MULTIPLY"
        nt.links.new(am.outputs[0], tr.inputs[0])
        nt.links.new(ex.outputs[0], tr.inputs[1])
        if total is None:
            total = tr.outputs[0]
        else:
            ad = nt.nodes.new("ShaderNodeMath")
            ad.operation = "ADD"
            nt.links.new(total, ad.inputs[0])
            nt.links.new(tr.outputs[0], ad.inputs[1])
            total = ad.outputs[0]
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 1.0
    bmp.inputs["Distance"].default_value = ring["depthMm"]
    nt.links.new(total, bmp.inputs["Height"])
    if prev_normal is not None:
        nt.links.new(prev_normal, bmp.inputs["Normal"])
    return bmp.outputs["Normal"]


def _mat_cracks(nt, prev_normal, spec, coord):
    """Voronoi distance-to-edge crevices: a recessed bump + the darken mask.

    Distance-to-edge IS a crack network: cells are the mud polygons and the
    cell edge is the crevice line (the drawn-down AWD patch and the bund crown
    both read as CUT mud in the reference, and no amount of noise bump draws a
    line). Returns (normal socket, mask socket); the mask is 1 on the crack
    line and the caller multiplies it by spec["cracks"]["darken"] into the
    base colour. The seed offsets the Voronoi lattice so two cracked
    materials never share one crack map. Voronoi distance is in CELL units
    (the scale divides by featureMm), so the width is converted to match.
    """
    cr = spec["cracks"]
    off = nt.nodes.new("ShaderNodeVectorMath")
    off.operation = "ADD"
    off.inputs[1].default_value = (cr["seed"] * 0.137, 0.0, cr["seed"] * 0.271)
    off.location = (-1520, -620)
    nt.links.new(coord.outputs["Object"], off.inputs[0])
    tex = nt.nodes.new("ShaderNodeTexVoronoi")
    tex.feature = "DISTANCE_TO_EDGE"
    tex.inputs["Scale"].default_value = 1.0 / cr["featureMm"]
    tex.inputs["Randomness"].default_value = 1.0
    tex.location = (-1320, -620)
    nt.links.new(off.outputs["Vector"], tex.inputs["Vector"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = cr["widthMm"] / cr["featureMm"]
    mr.inputs["To Min"].default_value = 1.0
    mr.inputs["To Max"].default_value = 0.0
    mr.location = (-1120, -620)
    nt.links.new(tex.outputs["Distance"], mr.inputs["Value"])
    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = cr["strength"]
    bmp.invert = True
    bmp.inputs["Distance"].default_value = cr["depthMm"]
    bmp.location = (-820, -620)
    nt.links.new(mr.outputs["Result"], bmp.inputs["Height"])
    if prev_normal is not None:
        nt.links.new(prev_normal, bmp.inputs["Normal"])
    return bmp.outputs["Normal"], mr.outputs["Result"]


def _make_materials(P, contract):
    """Build every materials.* / waterMaterials.* entry; short-name -> material."""
    specs = P.get("materials")
    _touch(P, "materials", specs)
    wspecs = P.get("waterMaterials")
    _touch(P, "waterMaterials", wspecs)
    haze = P.get("haze")
    _touch(P, "haze", haze)
    centers = _ring_centers(P, contract)
    out = {}
    if not HAVE_BPY:
        return out
    for name, spec in list(specs.items()) + list(wspecs.items()):
        if name.startswith("$"):
            continue
        m = mk.material(name, spec["hex"], spec["rough"], spec["metal"], ior=spec["ior"])
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        coord = nt.nodes.new("ShaderNodeTexCoord")
        coord.location = (-1700, -160)
        normal = _mat_bumps(nt, bsdf, spec, coord)
        crack_mask = None
        if spec.get("cracks"):
            normal, crack_mask = _mat_cracks(nt, normal, spec, coord)
        if spec.get("ring"):
            normal = _mat_ring(nt, normal, spec, coord, centers)
        if normal is not None:
            nt.links.new(normal, bsdf.inputs["Normal"])
        color_socket = None
        if spec.get("backHex") is not None:
            # Two-sided leaf tone: fronds are single-quad leaflets, so their
            # backface IS the underside -- the reference wants a mid-green top
            # with dark undersides, which a Backfacing mix gives for free and
            # no normal trick achieves on a flat open strip.
            bgeo = nt.nodes.new("ShaderNodeNewGeometry")
            bmix = nt.nodes.new("ShaderNodeMixRGB")
            bmix.blend_type = "MIX"
            bmix.inputs["Color1"].default_value = _lin(spec["hex"])
            bmix.inputs["Color2"].default_value = _lin(spec["backHex"])
            nt.links.new(bgeo.outputs["Backfacing"], bmix.inputs["Fac"])
            color_socket = bmix.outputs["Color"]
        wet = spec.get("wet") or spec.get("turbidity")
        if wet:
            tex = nt.nodes.new("ShaderNodeTexNoise")
            tex.inputs["Scale"].default_value = 1.0 / wet["featureMm"]
            # "W" only exists in 4D mode (Blender 4.x conditional sockets);
            # guarded so a UI change can never break the build.
            try:
                tex.noise_dimensions = "4D"
            except TypeError:
                pass
            wslot = tex.inputs.get("W")
            if wslot is not None:
                wslot.default_value = wet["seed"] * 0.137
            nt.links.new(coord.outputs["Object"], tex.inputs["Vector"])
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = wet["from"][0]
            ramp.color_ramp.elements[0].color = _lin(spec["hex"])
            ramp.color_ramp.elements[1].position = wet["from"][1]
            ramp.color_ramp.elements[1].color = _lin(wet["hex2"])
            nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
            color_socket = ramp.outputs["Color"]
        if crack_mask is not None:
            cfm = nt.nodes.new("ShaderNodeMath")
            cfm.operation = "MULTIPLY"
            cfm.inputs[1].default_value = spec["cracks"]["darken"]
            nt.links.new(crack_mask, cfm.inputs[0])
            cmix = nt.nodes.new("ShaderNodeMixRGB")
            cmix.blend_type = "MIX"
            nt.links.new(cfm.outputs[0], cmix.inputs["Fac"])
            if color_socket is not None:
                nt.links.new(color_socket, cmix.inputs["Color1"])
            else:
                cmix.inputs["Color1"].default_value = _lin(spec["hex"])
            cmix.inputs["Color2"].default_value = _lin(spec["cracks"]["hexDark"])
            color_socket = cmix.outputs["Color"]
        if spec.get("variation", 0.0) > 0.0:
            hs = nt.nodes.new("ShaderNodeHueSaturation")
            oi = nt.nodes.new("ShaderNodeObjectInfo")
            sub = nt.nodes.new("ShaderNodeMath")
            sub.operation = "SUBTRACT"
            sub.inputs[1].default_value = 0.5
            nt.links.new(oi.outputs["Random"], sub.inputs[0])
            mul = nt.nodes.new("ShaderNodeMath")
            mul.operation = "MULTIPLY"
            mul.inputs[1].default_value = spec["variation"]
            nt.links.new(sub.outputs[0], mul.inputs[0])
            ad = nt.nodes.new("ShaderNodeMath")
            ad.operation = "ADD"
            ad.inputs[1].default_value = 1.0
            nt.links.new(mul.outputs[0], ad.inputs[0])
            nt.links.new(ad.outputs[0], hs.inputs["Value"])
            if color_socket is not None:
                nt.links.new(color_socket, hs.inputs["Color"])
            else:
                hs.inputs["Color"].default_value = _lin(spec["hex"])
            color_socket = hs.outputs["Color"]
        if spec.get("haze") is True:
            geo = nt.nodes.new("ShaderNodeNewGeometry")
            vlen = nt.nodes.new("ShaderNodeVectorMath")
            vlen.operation = "LENGTH"
            nt.links.new(geo.outputs["Position"], vlen.inputs[0])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.clamp = True
            mr.inputs["From Min"].default_value = haze["startMm"]
            mr.inputs["From Max"].default_value = haze["fullMm"]
            nt.links.new(vlen.outputs["Value"], mr.inputs["Value"])
            fm = nt.nodes.new("ShaderNodeMath")
            fm.operation = "MULTIPLY"
            fm.inputs[1].default_value = haze["strength"]
            nt.links.new(mr.outputs["Result"], fm.inputs[0])
            mix = nt.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "MIX"
            nt.links.new(fm.outputs[0], mix.inputs["Fac"])
            if color_socket is not None:
                nt.links.new(color_socket, mix.inputs["Color1"])
            else:
                mix.inputs["Color1"].default_value = _lin(spec["hex"])
            mix.inputs["Color2"].default_value = _lin(haze["hex"])
            color_socket = mix.outputs["Color"]
        if color_socket is not None:
            nt.links.new(color_socket, bsdf.inputs["Base Color"])
        if spec.get("transmission", 0.0) > 0.0:
            # Semi-transparent water (reference): the mud below shows through
            # as brown-green rather than the water being a mirror. Guarded so
            # a socket rename can never break the build.
            tw = bsdf.inputs.get("Transmission Weight")
            if tw is not None:
                tw.default_value = spec["transmission"]
        if spec.get("specTint") is not None:
            # Tannin-warm dielectric reflection: at the shallow grazing angles
            # of the field camera the water is mostly a sky mirror and reads
            # pale blue-grey, so the specular lobe itself is tinted warm --
            # which is what muddy water does to the sky it reflects.
            sts = bsdf.inputs.get("Specular Tint")
            if sts is not None:
                sts.default_value = _lin(spec["specTint"])
        if spec.get("translucent", 0.0) > 0.0:
            # Backlit foliage: a translucent lobe lets the sun through the
            # flat leaflets, so a backlit frond glows leaf-green instead of
            # going black (the field pass read the near palm crown as a black
            # spiky mass). The lobe is tinted with the leaf tone.
            outn = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"]
            if outn:
                ts = nt.nodes.new("ShaderNodeBsdfTranslucent")
                ts.inputs["Color"].default_value = _lin(spec["hex"])
                msh = nt.nodes.new("ShaderNodeMixShader")
                msh.inputs["Fac"].default_value = spec["translucent"]
                nt.links.new(bsdf.outputs["BSDF"], msh.inputs[1])
                nt.links.new(ts.outputs["BSDF"], msh.inputs[2])
                nt.links.new(msh.outputs["Shader"], outn[0].inputs["Surface"])
        out[name[5:] if name.startswith("farm_") else name] = m
    return out


def build_algae(P, rigid, mats, mkmod=None, level_mm=None):
    """Sparse floating algae patches near water edges (M13; never a blanket)."""
    stats = {"objects": 0, "tris": 0}
    al = P.get("algae")
    _touch(P, "algae", al)
    wat = P.get("water")
    inset = P.get("bunds.baseMm") / 2.0
    ch = P.get("channel")
    level = float(level_mm) if (wat["levelFromContract"] and level_mm is not None) else wat["levelMm"]
    prng = _rng(int(al["seed"]))
    seg = max(3, int(al["segmentsMm"]))
    verts, faces = [], []

    def patch(cx, cz, cy, r):
        base = len(verts)
        verts.append((cx, cy + r * al["squash"], cz))
        for k in range(seg):
            a = 2.0 * math.pi * k / seg
            verts.append((cx + math.cos(a) * r, cy, cz + math.sin(a) * r))
        for k in range(seg):
            faces.append((base, base + 1 + k, base + 1 + (k + 1) % seg))

    ponds = []
    for p in P.get("plots.list"):
        if not p.get("water"):
            continue
        ponds.append((p["bundRectMm"][0] + inset, p["bundRectMm"][1] - inset,
                      p["bundRectMm"][2] + inset, p["bundRectMm"][3] - inset))
    m = al["marginMm"]
    for _q in range(int(al["plotCountMm"])):
        if not ponds:
            break
        x0, x1, z0, z1 = ponds[min(len(ponds) - 1, int(prng(0, len(ponds))))]
        e = int(prng(0, 4))
        if e == 0:
            gx, gz = prng(x0, x1), z0 + prng(0, m)
        elif e == 1:
            gx, gz = prng(x0, x1), z1 - prng(0, m)
        elif e == 2:
            gx, gz = x0 + prng(0, m), prng(z0, z1)
        else:
            gx, gz = x1 - prng(0, m), prng(z0, z1)
        patch(gx, gz, level + al["levelOffsetMm"], prng(al["rMm"][0], al["rMm"][1]))
    lvl = ch["waterLevelMm"]
    f = (ch["bermYMm"] - lvl) / (ch["bermYMm"] - ch["bedLevelMm"])
    hw = ch["halfBedMm"] + (ch["halfTopMm"] - ch["halfBedMm"]) * f
    for _q in range(int(al["channelCountMm"])):
        gx = prng(ch["startXMm"], ch["endXMm"])
        s = -1.0 if prng() < 0.5 else 1.0
        gz = ch["centreZMm"] + s * (hw - prng(0, al["channelMarginMm"]))
        patch(gx, gz, lvl + al["levelOffsetMm"], prng(al["rMm"][0], al["rMm"][1]))
    _emit("Farm_Algae", verts, faces, (mats or {}).get("algae"), rigid, stats)
    return stats


def preview_plan(P):
    """The five preview cameras; views.* read here so the stats and
    preview_farm.py consume the same list."""
    views = P.get("views")
    _touch(P, "views", views)
    out = []
    for i, v in enumerate(views["list"]):
        _touch(P, "views.list.%d" % i, v)
        out.append({"name": v["name"], "posMm": list(v["posMm"]), "targetMm": list(v["targetMm"]),
                    "lensMm": v["lensMm"], "sunLampRadiusMm": views["sunLampRadiusMm"],
                    "softAreaRefMm": views["softAreaRefMm"]})
    return out


def _accum(stats, s):
    for k in ("objects", "tris", "instances"):
        stats[k] = stats.get(k, 0) + s.get(k, 0)
    if s.get("bboxMin") is not None:
        lo = stats.setdefault("bboxMin", [float("inf")] * 3)
        hi = stats.setdefault("bboxMax", [float("-inf")] * 3)
        for k in range(3):
            lo[k] = min(lo[k], s["bboxMin"][k])
            hi[k] = max(hi[k], s["bboxMax"][k])


def _wetlined(mat, spec):
    """Waterline-darkened copy of a blade material (field read: contact line).

    The ponded reference shows blade bases darker where they cross the water:
    wet sheen just above the line and murk just under it. A vertical gradient
    in the blade's own object space (Y = JS up, because farm meshes are built
    in the JS frame -- row meshes and clump protos alike put Y=0 at the base)
    is the cheap honest version of that, with no extra geometry. The node
    build's shared studio materials must stay untouched, so this always
    copies; `water.bladeWetline` carries the range and tone.
    """
    if mat is None or not hasattr(mat, "copy"):
        return mat
    try:
        m = mat.copy()
        nt = m.node_tree
        bsdf = nt.nodes.get("Principled BSDF")
        if nt is None or bsdf is None:
            return mat
        coord = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(coord.outputs["Object"], sep.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.clamp = True
        mr.inputs["From Min"].default_value = spec["fromMm"]
        mr.inputs["From Max"].default_value = spec["toMm"]
        mr.inputs["To Min"].default_value = 1.0
        mr.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
        sm = nt.nodes.new("ShaderNodeMath")
        sm.operation = "MULTIPLY"
        sm.inputs[1].default_value = spec["strength"]
        nt.links.new(mr.outputs["Result"], sm.inputs[0])
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MIX"
        mix.inputs["Color2"].default_value = _lin(spec["hexDark"])
        bc = bsdf.inputs["Base Color"]
        if bc.links:
            src = bc.links[0].from_socket
            for lk in list(bc.links):
                nt.links.remove(lk)
            nt.links.new(src, mix.inputs["Color1"])
        else:
            mix.inputs["Color1"].default_value = tuple(bc.default_value)
        nt.links.new(sm.outputs[0], mix.inputs["Fac"])
        nt.links.new(mix.outputs["Color"], bc)
        return m
    except Exception:
        return mat


def build_environment(rigid, mkmod, materials, contract=None, params=None):
    """Build the whole paddy farm under `rigid`; returns the stats dict."""
    P = params or _params()
    contract = contract or {}
    reuse = P.get("reuse")
    _touch(P, "reuse", reuse)
    if materials is None:
        raise KeyError("build_environment: materials dict required (reuse: %s / %s / %s)"
                       % (reuse["blade"], reuse["bladeAlt"], reuse["grain"]))
    for k in ("blade", "bladeAlt", "grain"):
        if reuse[k] not in materials:
            raise KeyError("build_environment: node material %r missing - the farm must not "
                           "re-invent the node's greens." % reuse[k])
    mats = _make_materials(P, contract)
    mats["paddy"] = materials[reuse["blade"]]
    mats["paddyLeaf"] = materials[reuse["bladeAlt"]]
    mats["riceGrain"] = materials[reuse["grain"]]
    wetline = P.get("water.bladeWetline")
    _touch(P, "water.bladeWetline", wetline)
    if wetline is not None:
        # Contact darkening where a blade crosses the ponding level (copies,
        # so the node build's shared studio materials stay untouched).
        for k in ("paddy", "paddyLeaf", "paddyRipe", "paddyStressed"):
            if mats.get(k) is not None:
                mats[k] = _wetlined(mats[k], wetline)
    wat = P.get("water")
    cl = contract.get("siteContext", {}).get("waterLevel")
    level = float(cl) if (wat["levelFromContract"] and cl is not None) else wat["levelMm"]
    # The stilling tube rides a boom off the mast (layout rule: mast od/2 +
    # boom + tube od/2); crop must leave its acoustic cone clear.
    tube_spot = None
    rev = (contract.get("revisions") or {}).get("rev1")
    if isinstance(rev, dict) and "mast" in rev and "stillingTube" in rev:
        rip = P.get("water.ripple")
        tube_spot = (rev["mast"]["od"] / 2.0 + rip["tubeXOffsetMm"]
                     + rev["stillingTube"]["od"] / 2.0, rip["tubeZMm"])
    stats = {"objects": 0, "tris": 0, "instances": 0}
    for part in (build_plots, build_bunds, build_bund_detail, build_channel,
                 build_path, build_weeds, build_awd, build_horizon):
        _accum(stats, part(P, rigid, mats, mkmod))
    _accum(stats, build_crop(P, rigid, mats, mkmod, tube_spot=tube_spot))
    _accum(stats, build_water(P, rigid, mats, mkmod, level_mm=level))
    _accum(stats, build_algae(P, rigid, mats, mkmod, level))
    if HAVE_BPY:
        stats["materials"] = sorted(mats)
    else:
        names = [n[5:] if n.startswith("farm_") else n
                 for n in list(P.get("materials")) + list(P.get("waterMaterials"))
                 if not n.startswith("$")]
        stats["materials"] = sorted(names + [reuse["blade"], reuse["bladeAlt"], reuse["grain"]])
    stats["views"] = [v["name"] for v in preview_plan(P)]
    stats["groundPitchMm"] = P.get("horizon.groundFarMm")
    stats["ripples"] = [[c[0], c[1]] for c in _ring_centers(P, contract)]
    return stats


def _leaf_paths(node, prefix=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if not k.startswith("$"):
                for p in _leaf_paths(v, prefix + k + "."):
                    yield p
    elif isinstance(node, list):
        for i, v in enumerate(node):
            for p in _leaf_paths(v, "%s%d." % (prefix, i)):
                yield p
    elif node is not None:
        yield prefix[:-1]


def audit(P):
    """Leaf paths farm-world.json holds that this run never read."""
    return [p for p in _leaf_paths(P.data) if p not in P.seen]


def main(argv=None):
    """--selftest: read every parameter, build the plan for real, audit leaves."""
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    P = _params()
    contract = {}
    cpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mechanical-contract.json")
    if os.path.exists(cpath):
        with open(cpath, "r", encoding="utf-8") as fh:
            contract = json.load(fh)
    stub = {"paddy": None, "paddyLeaf": None, "riceGrain": None}
    stats = build_environment(None, None, stub, contract, params=P)
    missing = audit(P)
    print("farm_world selftest")
    print("  objects   : %d" % stats["objects"])
    print("  triangles : %d  (budget 1500000)" % stats["tris"])
    print("  instances : %d" % stats["instances"])
    print("  bbox mm   : %s .. %s" % (stats.get("bboxMin"), stats.get("bboxMax")))
    print("  materials : %s" % ", ".join(stats["materials"]))
    print("  views     : %s" % ", ".join(stats["views"]))
    print("  ripples   : %s" % stats["ripples"])
    if missing:
        print("  UNREAD LEAVES (%d):" % len(missing))
        for p in missing[:60]:
            print("    " + p)
        return 1
    print("  leaf coverage: complete (%d paths read)" % len(P.seen))
    return 0


if __name__ == "__main__":
    import sys as _sys
    _sys.exit(main())
