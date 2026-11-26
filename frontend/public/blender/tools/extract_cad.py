"""Read dimensions out of a STEP or DXF file without a CAD kernel.

WHY THIS EXISTS. The V2 model is built from the manufacturer's own files now
(Fibox enclosure STEP, Espressif DevKitC DXF, Pololu regulator STEP). Blender
imports neither format, and installing a CAD kernel (cadquery/OCP) is a heavy
dependency for what is really a measurement job: the numbers are already in the
file, in plain text.

STEP (ISO 10303-21) is text. What matters is not the vertex cloud -- a supplier's
part is usually ROTATED in the file's own coordinate frame, so a bounding box is
meaningless -- but the FACES. Every flat face is a PLANE with a placement and a
normal, and every boss or hole is a CYLINDRICAL_SURFACE with a radius and an axis
direction. Grouping the planes by canonical normal direction gives the part's own
three axes, and the offsets along a normal give its true dimensions including
wall thicknesses: the gap between an outer face and the face behind it IS the
wall.

DXF (ASCII) is text in (code, value) pairs. Entities give the outline; TEXT and
MTEXT entities often carry the supplier's own dimension callouts, which is the
best evidence available short of a datasheet.

This is a MEASURING tool, not a converter. It prints evidence; the model is built
from the printed numbers with a comment recording where each came from.
"""
import json
import re
import sys
from collections import Counter

ENT_RE = re.compile(r'#(\d+)\s*=\s*([A-Z_0-9]+)\s*\((.*?)\)\s*;', re.S)
REF_RE = re.compile(r'#(\d+)')
TRIPLE_RE = re.compile(r'\(\s*(-?[\d.eE+-]+)\s*,\s*(-?[\d.eE+-]+)\s*,\s*'
                       r'(-?[\d.eE+-]+)\s*\)')
SPIKE_TOL = 0.02     # planes closer than this are the same plane


def cluster(values, tol=SPIKE_TOL):
    """Sorted distinct values (mm) with hit counts."""
    if not values:
        return []
    values = sorted(values)
    out, start, hits = [], values[0], 1
    for v in values[1:]:
        if v - start > tol:
            out.append((start, hits))
            start, hits = v, 1
        else:
            hits += 1
    out.append((start, hits))
    return out


def canonical(d):
    """Fold a direction to one sign so +z and -z faces share an axis."""
    big = max(range(3), key=lambda i: abs(d[i]))
    return tuple(-c if d[big] < 0 else c for c in d)


def read_step(path):
    text = open(path, 'r', errors='ignore').read()
    ents = {}
    for m in ENT_RE.finditer(text):
        ents[int(m.group(1))] = (m.group(2), m.group(3))

    def vec(eid, kind):
        t, a = ents.get(eid, ('', ''))
        if t == kind:
            mm = TRIPLE_RE.search(a)
            if mm:
                return tuple(float(x) for x in mm.groups())
        return None

    def placement(eid):
        """AXIS2_PLACEMENT_3D -> (origin point, axis direction)."""
        t, a = ents.get(eid, ('', ''))
        if t != 'AXIS2_PLACEMENT_3D':
            return None, None
        refs = [int(r) for r in REF_RE.findall(a)]
        p = vec(refs[0], 'CARTESIAN_POINT') if refs else None
        d = vec(refs[1], 'DIRECTION') if len(refs) > 1 else None
        return p, d

    planes, cyls, radii_all, hits = [], [], Counter(), []
    for _, (t, a) in ents.items():
        refs = [int(r) for r in REF_RE.findall(a)]
        if t == 'PLANE' and refs:
            p, d = placement(refs[-1])
            if p and d:
                d = canonical(d)
                planes.append((tuple(round(c, 4) for c in d),
                               sum(pi * di for pi, di in zip(p, d))))
        elif t == 'CYLINDRICAL_SURFACE':
            p, d = placement(refs[-1]) if refs else (None, None)
            tail = a.rsplit(',', 1)[-1]
            mnum = re.search(r'(-?[\d.eE+-]+)', tail)
            if p and d and mnum:
                r = float(mnum.group(1))
                cyls.append((r, canonical(d)))
                radii_all[round(r, 2)] += 1
                hits.append((r, canonical(d), tuple(p)))

    axes = Counter(d for d, _ in planes)
    out = {'file': path, 'kind': 'step', 'entities': len(ents),
           'planes_total': len(planes), 'cylinders_total': len(cyls),
           'axes': []}
    for direction, count in axes.most_common(6):
        offs = [o for d, o in planes if d == direction]
        lo, hi = min(offs), max(offs)
        out['axes'].append({
            'normal': direction, 'faces': count, 'extent': round(hi - lo, 3),
            'range': [round(lo, 3), round(hi, 3)],
            'planes': [[round(v, 3), n] for v, n in cluster(offs)]})
    out['cylinder_radii'] = sorted(radii_all.items(), key=lambda kv: -kv[1])[:20]
    out['cylinder_axes'] = [[list(d), n] for d, n in
                            Counter(d for _, d in cyls).most_common(5)]
    # Centres of the most common cylinders (bosses, screws, holes). The axis
    # origin is a point ON the axis; for placement work the two coordinates
    # perpendicular to the axis direction are the position.
    top_r = [r for r, _ in sorted(radii_all.items(),
                                  key=lambda kv: -kv[1])[:4]]
    out['centres'] = []
    for r in top_r:
        pts = [p for rr, _, p in hits if round(rr, 2) == r]
        out['centres'].append({'radius': r, 'count': len(pts),
                               'points': [[round(c, 2) for c in p]
                                          for p in pts[:60]]})
    return out


def read_dxf(path):
    lines = [l.rstrip('\n').rstrip('\r') for l in open(path, 'r', errors='ignore')]
    pairs = [(lines[i].strip(), lines[i + 1].strip())
             for i in range(0, len(lines) - 1, 2)]
    xs, ys, rds, texts, kinds = [], [], [], [], Counter()
    ent = None
    for code, val in pairs:
        if code == '0':
            ent = val
            kinds[ent] += 1
            continue
        if ent == 'LINE' and code in ('10', '11'):
            try:
                xs.append(float(val))
            except ValueError:
                pass
        elif ent == 'LINE' and code in ('20', '21'):
            try:
                ys.append(float(val))
            except ValueError:
                pass
        elif ent == 'CIRCLE' and code == '40':
            try:
                rds.append(float(val))
            except ValueError:
                pass
        elif ent in ('TEXT', 'MTEXT') and code == '1':
            texts.append(val.strip())
    rc = Counter(round(r, 3) for r in rds)
    return {'file': path, 'kind': 'dxf',
            'entities': dict(kinds.most_common(12)),
            'outline_xy': [round(min(xs), 3), round(max(xs), 3),
                           round(min(ys), 3), round(max(ys), 3)] if xs else None,
            'circles': rc.most_common(20), 'text': texts[:120],
            'text_total': len(texts)}


def report(d, as_json):
    if as_json:
        print(json.dumps(d, indent=2))
        return
    print('== %s  (%s)' % (d['file'], d['kind']))
    if d['kind'] == 'step':
        print('   %d entities, %d planes, %d cylinders'
              % (d['entities'], d['planes_total'], d['cylinders_total']))
        for ax in d['axes']:
            n = ax['normal']
            print('   axis n=(%.2f, %.2f, %.2f)  %d faces  extent %.2f mm  '
                  'range %.2f .. %.2f'
                  % (n[0], n[1], n[2], ax['faces'], ax['extent'],
                     ax['range'][0], ax['range'][1]))
            if ax['faces'] >= 4:
                print('      planes: ' + '  '.join('%.2f:%d' % tuple(p)
                                                   for p in ax['planes'][:22]))
        print('   cylinder radii (mm:count): %s'
              % '  '.join('%.2f:%d' % kv for kv in d['cylinder_radii']))
        print('   cylinder axes: %s'
              % '  '.join('(%.2f,%.2f,%.2f):%d' % (a[0][0], a[0][1], a[0][2], a[1])
                          for a in d['cylinder_axes']))
        for grp in d.get('centres', []):
            print('   centres r=%.2f (%d):' % (grp['radius'], grp['count']))
            for p in grp['points'][:24]:
                print('      x %8.2f  y %8.2f  z %8.2f' % tuple(p))
    elif d['kind'] == 'dxf':
        print('   entities: %s' % d.get('entities'))
        if d.get('outline_xy'):
            x0, x1, y0, y1 = d['outline_xy']
            print('   outline xy: %.3f .. %.3f  by  %.3f .. %.3f   '
                  '(%.3f x %.3f)' % (x0, x1, y0, y1, x1 - x0, y1 - y0))
        print('   circle radii: %s' % '  '.join('%.3f:%d' % kv
                                                for kv in d['circles']))
        print('   text (%d):' % d['text_total'])
        for t in d['text']:
            print('      %s' % t[:110])
    else:
        print('   %s' % d.get('error', 'unsupported'))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    as_json = '--json' in sys.argv
    if not args:
        raise SystemExit('usage: extract_cad.py FILE.step|FILE.dxf [...] [--json]')
    for path in args:
        low = path.lower()
        try:
            d = read_step(path) if low.endswith(('.step', '.stp')) \
                else read_dxf(path) if low.endswith('.dxf') \
                else {'file': path, 'kind': 'unsupported'}
        except Exception as exc:
            d = {'file': path, 'kind': 'error', 'error': repr(exc)}
        report(d, as_json)
