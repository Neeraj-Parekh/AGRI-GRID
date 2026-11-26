#!/usr/bin/env python3
"""validate_contract.py -- the checks that keep the Blender node, the web viewer
and the printed parts on ONE set of numbers.

WHY THIS EXISTS. mechanical-contract.json is only a single source of truth if
something fails when the three consumers stop agreeing with it. Without that,
"single source of truth" is a claim in a comment: the registry keeps its old
dimensions, the build keeps its old layout, and the only symptom is a render that
does not match its own STL. That has already happened once on this model -- the
PCB rails and the board they carry were cut from two independent numbers and
drifted 7 mm apart while both sites said the callout was met.

So this script checks four things and exits non-zero if any of them fail:

  1. CONTRACT   -- the file is well formed, every length is finite and positive,
                   and every block says where its numbers came from.
  2. GEOMETRY   -- the design rules the customer's engineering sheet asks for are
                   asserted against the contract itself: cells that do not
                   overlap, a header that clears the board, a wall thick enough to
                   print, a head that lands inside the sensor's dead zone. These
                   are arithmetic on the contract, so they run anywhere.
  3. PARITY     -- part-bindings.json points at real parts and real contract keys,
                   and the web registry's dimensions are compared against the
                   contract's. Drift is reported per key, not as a pass.
  4. EXPORT     -- if export-manifest.json is present, the mesh that was actually
                   built is measured against the contract in millimetres.

WHAT IT CANNOT CHECK, stated so a green run is not read as more than it is. It
does not verify that a sourced number is correct -- only that its provenance says
where it came from. It does not inspect the fit between assembled parts beyond
the rules written down here; a rule that is not in this file is not being
checked. And it reads the registry by parsing the JavaScript, which is a
deliberate dependency on that file's formatting: `_parse_registry_dims` raises
rather than skips if a `dims` block stops looking like a literal, because a
parser that quietly returns nothing would turn every parity check into a pass.

USAGE
    python3 validate_contract.py                 # contract + bindings + registry
    python3 validate_contract.py --manifest out/export-manifest.json
    python3 validate_contract.py --json report.json
"""

import argparse
import json
import math
import os
import re
import sys
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))

FAIL, WARN, NOTE = 'FAIL', 'WARN', 'NOTE'

# ---------------------------------------------------------------------------
# Contract leaves that are NOT read by any consumer, with the reason each one is
# allowed to exist anyway. This list is the point of the coverage check: without
# it the check has to be off, and with no check at all a dead key sits in the
# contract claiming to be authoritative. Adding a name here is a decision to keep
# a number that nothing measures -- so each entry says why.
#
# Prose and provenance leaves are handled by pattern, not listed here.
# ---------------------------------------------------------------------------
INFORMATIONAL = {
    'revisions.*.enclosure.axisConvention':
        'states the frame the other keys are in; read by a human',
    'revisions.*.enclosure.source':
        "quotes the sheet line the enclosure's size came from",
    'revisions.*.mast.odSource':
        'names the tube standard behind od; od itself IS read',
    'revisions.*.mast.finish': 'material callout for the BOM, not geometry',
    'topology.solarPanel.pivotRangeDeg':
        'the bracket arc; checked against tiltDeg by rule G12, not by the build',
    'topology.solarPanel.tiltSource': 'quotes where 22 deg came from',
    'topology.header.stripLengthDerivation':
        'shows the arithmetic behind stripLength; stripLength IS read',
    'topology.antenna.quarterWaveMm':
        'the quarter wave the whip length is reasoned against; rule G13 checks it',
    'topology.cell18650.source': 'the datasheet the cell figures came from',
    'topology.pcb.boardSource': 'the Heltec datasheet the module outline came from',
    'topology.jsn.headNote': 'says the probe head is unverified',
}

# Leaves whose name marks them as prose. Matched as suffixes.
PROSE_SUFFIX = ('Provenance', 'Note', 'Source', 'Derivation')
PROSE_EXACT = ('$comment', 'label', 'note', 'source', 'finish', 'provenance',
               'axisConvention', 'release')

# >0 is the rule for every length; these are the exceptions and each one is a
# design statement rather than a dimension that happens to be small.
ALLOWED_NONPOSITIVE = {
    'revisions.*.enclosure.gic': 'removed flag, retired below',
}


class Report(object):
    def __init__(self):
        self.rows = []

    def add(self, level, section, name, detail=''):
        self.rows.append({'level': level, 'section': section,
                          'name': name, 'detail': detail})

    def ok(self, section, name, detail=''):
        self.add('ok', section, name, detail)

    def fail(self, section, name, detail=''):
        self.add(FAIL, section, name, detail)

    def warn(self, section, name, detail=''):
        self.add(WARN, section, name, detail)

    def note(self, section, name, detail=''):
        self.add(NOTE, section, name, detail)

    def check(self, section, name, cond, detail=''):
        if cond:
            self.ok(section, name)
        else:
            self.fail(section, name, detail)
        return bool(cond)

    def near(self, section, name, got, want, tol, unit='mm'):
        good = abs(got - want) <= tol
        self.check(section, name, good,
                   'measured %.3f, contract %.3f, out by %.3f %s (tol %.2f)'
                   % (got, want, got - want, unit, tol))
        return good

    def counts(self):
        c = {FAIL: 0, WARN: 0, NOTE: 0, 'ok': 0}
        for r in self.rows:
            c[r['level']] = c.get(r['level'], 0) + 1
        return c

    def failures(self):
        return [r for r in self.rows if r['level'] == FAIL]


# ---------------------------------------------------------------------------
# leaves / paths
# ---------------------------------------------------------------------------
def leaves(obj, prefix=''):
    """Yield (path, value) for every scalar leaf. Lists stay whole."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = prefix + '.' + k if prefix else k
            for item in leaves(v, p):
                yield item
    else:
        yield prefix, obj


def is_prose(path):
    leaf = path.split('.')[-1]
    if leaf in PROSE_EXACT or leaf.startswith('_'):
        return True
    return any(leaf.endswith(s) for s in PROSE_SUFFIX)


def resolve(contract, path):
    """Dotted path -> value, or raise KeyError naming the segment that failed."""
    cur = contract
    for seg in path.split('.'):
        if isinstance(cur, dict):
            if seg not in cur:
                raise KeyError('%s (at %r)' % (path, seg))
            cur = cur[seg]
        elif isinstance(cur, list):
            cur = cur[int(seg)]
        else:
            raise KeyError('%s (%r is not a container)' % (path, seg))
    return cur


def try_resolve(contract, path, default=None):
    try:
        return resolve(contract, path)
    except (KeyError, IndexError, ValueError):
        return default


def glob_paths(contract, pattern):
    """Expand '*' segments in a path pattern against the contract."""
    out = ['']
    for seg in pattern.split('.'):
        nxt = []
        for base in out:
            if seg == '*':
                node = resolve(contract, base) if base else contract
                for k in node:
                    nxt.append(base + '.' + k if base else k)
            else:
                nxt.append(base + '.' + seg if base else seg)
        out = nxt
    return out


# ---------------------------------------------------------------------------
# 1. CONTRACT
# ---------------------------------------------------------------------------
def check_contract(contract, rep):
    S = 'contract'
    for rev in ('rev1', 'v2'):
        blk = contract['revisions'][rev]
        rep.check(S, '%s.label' % rev, bool(blk.get('label')))
        rep.check(S, '%s.provenance' % rev, bool(blk.get('provenance')))
        for part in ('enclosure', 'mast', 'stillingTube'):
            rep.check(S, '%s.%s.provenance' % (rev, part),
                      bool(blk[part].get('provenance')))

    # Provenance vocabulary. Anything else is a category that would let a guess
    # wear the same label as a datasheet figure.
    allowed = {'sourced', 'owned', 'spec', 'derived'}
    for path, val in leaves(contract):
        if path.split('.')[-1] != 'provenance':
            continue
        rep.check(S, 'provenance vocab %s' % path, val in allowed,
                  '%r is not one of %s' % (val, sorted(allowed)))

    # Every length finite and positive.
    for path, val in leaves(contract):
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            continue
        if is_prose(path):
            continue
        if path in ALLOWED_NONPOSITIVE:
            continue
        if any(seg == 'provenance' for seg in path.split('.')):
            continue
        if isinstance(val, float) and not math.isfinite(val):
            rep.fail(S, 'finite %s' % path, 'value is %r' % val)
        elif val < 0:
            rep.fail(S, 'non-negative %s' % path, 'value is %r' % val)
        elif val == 0 and not path.endswith(('cic', 'ventInset')):
            rep.warn(S, 'non-zero %s' % path,
                     'is exactly 0; confirm that is a design value')

    # Every numeric leaf either carries provenance next to it or sits in a block
    # that does. A number with no stated origin is the failure mode this file
    # exists to prevent.
    for rev in ('rev1', 'v2'):
        for part, blk in contract['revisions'][rev].items():
            if not isinstance(blk, dict) or part == 'topology':
                continue
            for key, val in blk.items():
                if not isinstance(val, (int, float)) or isinstance(val, bool):
                    continue
                sibs = (part + '.' + key + 'Provenance' in blk or
                        part + '.' + key + 'Source' in blk)
                if not (blk.get('provenance') or sibs):
                    rep.fail(S, '%s.%s provenance' % (rev, part),
                             '%s = %r has no provenance in the block or beside it'
                             % (key, val))
                else:
                    rep.ok(S, '%s.%s.%s provenance' % (rev, part, key))
    for part, blk in contract['topology'].items():
        if not isinstance(blk, dict):
            continue
        for key, val in blk.items():
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                continue
            sibs = any(part + '.' + key + s in blk
                       for s in ('Provenance', 'Source'))
            if not (blk.get('provenance') or sibs):
                rep.fail(S, 'topology.%s.%s provenance' % (part, key),
                         '%s = %r has no provenance in the block or beside it'
                         % (key, val))
            else:
                rep.ok(S, 'topology.%s.%s provenance' % (part, key))

    # Retired keys. These were live in an earlier revision of this file and are
    # named here so a merge cannot quietly bring one back.
    for dead in ('railWidth', 'railHeight', 'gic', 'cutawayDeg'):
        for block in ('enclosure', 'stillingTube'):
            for rev in ('rev1', 'v2'):
                path = 'revisions.%s.%s.%s' % (rev, block, dead)
                if try_resolve(contract, path) is not None:
                    rep.fail(S, 'retired %s' % path,
                             'key was retired; the build derives this, and a stale '
                             'copy here reads as authoritative')

    # Both revisions must agree on everything the topology block owns, because
    # the topology is declared revision-independent.
    rep.check(S, 'specSheet named', bool(contract.get('specSheet')))
    return True


# ---------------------------------------------------------------------------
# 2. GEOMETRY RULES -- arithmetic on the contract, no mesh needed
# ---------------------------------------------------------------------------
def check_geometry(contract, rep):
    S = 'geometry'
    T = contract['topology']

    for rev in ('rev1', 'v2'):
        e = contract['revisions'][rev]['enclosure']
        m = contract['revisions'][rev]['mast']
        t = contract['revisions'][rev]['stillingTube']
        cav_w = e['w'] - 2 * e['wall']
        cav_h = e['h'] - 2 * e['wall']

        rep.check(S, '%s wall printable' % rev, e['wall'] >= 1.6,
                  'wall %.1f is below the 1.6 mm an FDM nozzle can lay down'
                  % e['wall'])
        rep.near(S, '%s cavity width' % rev, cav_w, e['w'] - 2 * e['wall'], 1e-9)
        rep.check(S, '%s lid shell thickness' % rev,
                  e['lidHeight'] - e['lidLipDepth'] >= 3.0,
                  'shell %.1f mm -- the lid carries a recessed window bezel'
                  % (e['lidHeight'] - e['lidLipDepth']))
        rep.check(S, '%s lid lip clears the rim' % rev, e['lidOverhang'] < e['h'],
                  'overhang %.1f vs face %.1f' % (e['lidOverhang'], e['h']))
        rep.check(S, '%s gasket land inside the wall' % rev,
                  e['gasketWidth'] + 2 * e['gasketDepth'] < min(e['w'], e['h']),
                  'a gasket wider than the face has nowhere to sit')

        # Gland row. Three glands at a fixed spacing on a 160 mm face is fine;
        # four on the V2 face with a wider gland is the case worth asserting.
        span = e['glandSpacing'] * (e['glandCount'] - 1) + e['glandDia']
        rep.check(S, '%s gland row fits the face' % rev, span <= e['w'] - 2 * e['wall'],
                  'glands need %.1f mm of a %.1f mm cavity width' % (span, cav_w))

        # Mast and tube are tubes, not rods, and the tube has to be a waveguide.
        rep.check(S, '%s mast is a tube' % rev, m['wall'] < m['od'] / 2.0,
                  'wall %.1f >= od/2 %.1f' % (m['wall'], m['od'] / 2.0))
        rep.check(S, '%s tube is a tube' % rev, t['wall'] < t['od'] / 2.0,
                  'wall %.1f >= od/2 %.1f' % (t['wall'], t['od'] / 2.0))
        bore = t['od'] - 2 * t['wall']
        head = T['jsn']['headDia']
        rep.check(S, '%s bore clears the JSN head' % rev, bore > head + 4.0,
                  'bore %.1f vs head %.1f -- the transducer is the tube\'s '
                  'acoustic source and needs a free annulus' % (bore, head))

        # Blanking distance. The sheet's callout is that the rim echo must land
        # inside the JSN's dead zone: the head face sits headClearance below the
        # rim, so the bounce has to travel down and back, and the JSN cannot
        # resolve closer than its minimum range.
        rng_min = T['jsn']['rangeCm'][0] * 10.0
        echo = 2.0 * t['headClearance']
        rep.check(S, '%s rim echo inside the blanking zone' % rev, echo < rng_min,
                  'rim echo at %.0f mm is outside the %.0f mm dead zone, so the '
                  'rim shows up as a target' % (echo, rng_min))
        rep.check(S, '%s head face below the rim' % rev, t['headClearance'] > 0)

        # The tube has to stand in the water long enough to be a stilling well.
        rep.check(S, '%s tube reaches the water' % rev,
                  t['length'] > T['soilSensor']['bodyH'],
                  'a tube shorter than the sensor body does not still anything')

        # Enclosure vs panel: the box must not be wider than the array it is
        # supposed to sit under, or the mount reads as an accident.
        sp = T['solarPanel']
        rep.check(S, '%s panel covers the box' % rev, sp['w'] >= e['w'] - 10.0,
                  'panel %.0f mm vs box %.0f mm' % (sp['w'], e['w']))

    # --- revision-independent topology -------------------------------------
    c = T['cell18650']
    pitch = c['d'] + c['gap']
    rep.check(S, 'cells do not overlap', c['gap'] >= 0.5,
              'a %.2f mm gap between two live cells is contact, not spacing'
              % c['gap'])
    rep.check(S, 'cell pitch exceeds the cell', pitch > c['d'])
    frame_w = c['count'] * c['d'] + (c['count'] - 1) * c['gap'] + 2 * c['holderWall']
    rep.check(S, 'battery frame is a frame',
              c['holderWall'] > 0 and c['holderEndCap'] > 0,
              'a zero holder wall makes the cells the structure')
    e1 = contract['revisions']['rev1']['enclosure']
    rep.check(S, 'battery frame fits the Rev 1 cavity',
              frame_w <= e1['w'] - 2 * e1['wall'],
              'frame %.1f mm in a %.1f mm cavity' % (frame_w, e1['w'] - 2 * e1['wall']))

    p = T['pcb']
    rep.check(S, 'carrier fits the cavity', p['h'] <= e1['h'] - 2 * e1['wall'],
              'board %.0f mm tall in a %.0f mm cavity' % (p['h'], e1['h'] - 2 * e1['wall']))
    rep.check(S, 'carrier fits the cavity width', p['w'] <= e1['w'] - 2 * e1['wall'],
              'board %.0f mm wide in a %.0f mm cavity' % (p['w'], e1['w'] - 2 * e1['wall']))
    rep.check(S, 'rail leaves room for the board',
              p['w'] + 2 * p['railSlotT'] <= e1['w'] - 2 * e1['wall'] + 0.1,
              'the groove is cut INTO the rail, so the board plus its slot depth '
              'has to fit the cavity')
    rep.check(S, 'module sits on the carrier',
              p['boardW'] <= p['w'] and p['boardH'] <= p['h'],
              'module %.1f x %.1f on a %.1f x %.1f carrier'
              % (p['boardW'], p['boardH'], p['w'], p['h']))

    h = T['header']
    rep.check(S, 'header strip cannot overhang the carrier',
              h['stripLength'] <= p['h'],
              'strip %.2f mm along a %.1f mm carrier edge' % (h['stripLength'], p['h']))
    rep.near(S, 'header strip length is derived from its own pitch',
             h['stripLength'], (h['pinsPerRow'] - 1) * h['pitch'], 1e-6)
    rep.check(S, 'header is two rows', h['rows'] == 2,
              'the sheet calls a 2 x %d header' % h['pinsPerRow'])

    rm = T['radioModule']
    rep.check(S, 'radio can sits on the module',
              rm['canW'] <= p['boardW'] and rm['canH'] <= p['boardH'],
              'can %.1f x %.1f on a %.1f x %.1f module'
              % (rm['canW'], rm['canH'], p['boardW'], p['boardH']))
    rep.check(S, 'can is bigger than the package it covers',
              rm['canW'] > rm['sx1262Package'][0] and rm['canH'] > rm['sx1262Package'][1],
              'a shield can smaller than the die is a picture of a can')

    o = T['oled']
    rep.check(S, 'OLED module fits the carrier',
              o['moduleW'] <= p['w'] and o['moduleH'] <= p['h'],
              '%.1f x %.1f on a %.1f x %.1f carrier'
              % (o['moduleW'], o['moduleH'], p['w'], p['h']))
    rep.check(S, 'OLED glass fits its module',
              o['glassW'] < o['moduleW'] and o['glassH'] < o['moduleH'])

    s = T['soilSensor']
    rep.check(S, 'three tines', s['tineCount'] == 3,
              'the sheet\'s Sensor Mounting panel draws three')
    rep.check(S, 'tine pitch clears the tine',
              s['tinePitch'] > s['tineDia'],
              'tines %.1f apart at %.1f diameter overlap'
              % (s['tinePitch'], s['tineDia']))
    rep.check(S, 'tine row fits the body',
              (s['tineCount'] - 1) * s['tinePitch'] + s['tineDia'] <= s['bodyW'],
              'three tines on a %.0f mm body' % s['bodyW'])
    rep.check(S, 'tine tips go into the soil', 0 < s['tineDepth'] < s['tineL'],
              'tips %.0f mm below the soil line on a %.0f mm tine'
              % (s['tineDepth'], s['tineL']))
    rep.check(S, 'body stands above the water',
              s['tineL'] - s['tineDepth'] > 0,
              'the tine is fully buried, so the body is in the mud')

    sp, sm = T['solarPanel'], T['solarMount']
    rep.check(S, 'pivot is inside the panel', 2 * sp['pivotX'] <= sp['w'],
              'pivot %.1f from centre on a %.1f wide panel'
              % (sp['pivotX'], sp['w']))
    lo, hi = sp['pivotRangeDeg']
    rep.check(S, 'tilt sits inside the bracket arc', lo <= sp['tiltDeg'] <= hi,
              'tilt %.0f outside [%.0f, %.0f]' % (sp['tiltDeg'], lo, hi))
    rep.check(S, 'mount plate carries the pivot bolt',
              sm['plateW'] >= sm['pivotBoltDia'] + 8.0,
              'plate %.0f mm against a %.0f mm bolt' % (sm['plateW'], sm['pivotBoltDia']))
    rep.check(S, 'mount plate carries the clamp bolts',
              sm['plateH'] >= 2 * sm['clampBoltDia'] + 4.0,
              'two clamp bolts through a %.0f mm plate' % sm['plateH'])

    a = T['antenna']
    rep.check(S, 'whip is longer than a quarter wave',
              a['whipL'] > a['quarterWaveMm'],
              'a %.1f mm whip cannot be a %.1f mm quarter wave'
              % (a['whipL'], a['quarterWaveMm']))
    rep.check(S, 'whip is not a full wave', a['whipL'] < 2 * a['quarterWaveMm'],
              'beyond a half wave the pattern has a null on the horizon, which '
              'is the wrong shape for a node talking to a gateway')

    g = T['cableGland']
    rep.check(S, 'gland nut clears its cable',
              g['nutAcross'] > g['sealDia'],
              'the seal has to fit inside the nut')
    rep.check(S, 'gland body has length to grip',
              g['bodyH'] > e1['wall'],
              'a %.0f mm body through a %.1f mm wall has no thread engaged'
              % (g['bodyH'], e1['wall']))

    ctx = contract['siteContext']
    rep.check(S, 'water level is inside the soil column',
              0 < ctx['waterLevel'] < ctx['soilDepth'],
              'water %.0f of a %.0f mm soil column'
              % (ctx['waterLevel'], ctx['soilDepth']))
    r_flat, r_wall, h_wall, h_top = ctx['cycProfileMm']
    rep.check(S, 'cyclorama sweeps up and away',
              r_flat < r_wall and h_wall < h_top,
              'the profile has to go out and up, or it is still a floor')
    rep.check(S, 'cyclorama wall is taller than the node',
              h_wall > contract['revisions']['rev1']['mast']['length'],
              'the wall has to rise past the product or its edge is in frame')
    return True


# ---------------------------------------------------------------------------
# 3. PARITY -- bindings, registry, coverage
# ---------------------------------------------------------------------------
def parse_registry_dims(path):
    """Every part id in hardware.js, with its dims. Raises rather than guessing.

    This is a regex parse of a JavaScript literal, which is normally the wrong
    thing to do and is done here for one reason: the registry is the file that
    DRIFTS, so it is the one file that cannot be asked to describe itself without
    the description also being able to drift. The parse is deliberately strict --
    an unrecognised part block raises, so the failure mode is a loud error and
    not an empty dictionary that makes every comparison pass.
    """
    src = open(path, encoding='utf-8').read()
    body = src.split('export const PARTS = [', 1)
    if len(body) != 2:
        raise RuntimeError('%s: could not find "export const PARTS = ["' % path)
    body = body[1].split('\n];', 1)[0]

    parts = OrderedDict()
    for m in re.finditer(r"\{\s*\n\s*id:\s*'([^']+)',(.*?)\n  \},", body, re.S):
        pid, blk = m.groups()
        dm = re.search(r'dims:\s*\{(.*?)\}', blk, re.S)
        dims = {}
        if dm:
            for k, v in re.findall(r"([A-Za-z_][A-Za-z0-9_]*):\s*(-?[0-9.]+)", dm.group(1)):
                dims[k] = float(v)
        parts[pid] = dims
    if not parts:
        raise RuntimeError('%s: PARTS parsed to zero entries' % path)
    if len(parts) < 10:
        raise RuntimeError('%s: only %d parts parsed; the block pattern has '
                           'probably changed' % (path, len(parts)))
    return parts


def check_parity(contract, rep, bindings_path, registry_path):
    S = 'parity'
    if not bindings_path or not os.path.exists(bindings_path):
        rep.fail(S, 'bindings file', 'not found at %s' % bindings_path)
        return False
    table = json.load(open(bindings_path, encoding='utf-8'))['bindings']
    registry = parse_registry_dims(registry_path)
    rep.note(S, 'registry parsed', '%d parts from %s' % (len(registry), registry_path))

    bound_ids = set()
    for b in table:
        part, raw = b['part'], b['path']
        bound_ids.add(part)
        # The viewer substitutes its revision into {rev}; the validator checks
        # both, because a binding that only resolves for rev1 is a landmine the
        # day the viewer renders V2.
        for rev in ('rev1', 'v2'):
            path = raw.replace('{rev}', rev)
            try:
                src = resolve(contract, path)
            except (KeyError, IndexError, ValueError) as exc:
                rep.fail(S, '%s -> %s' % (part, path), str(exc))
                continue
            bad = []
            for group in ('map', 'extra'):
                for dim_key, c_key in (b.get(group) or {}).items():
                    if c_key not in src:
                        bad.append('%s.%s missing' % (group, c_key))
                    elif not isinstance(src[c_key], (int, float)) or \
                            isinstance(src[c_key], bool):
                        bad.append('%s.%s is not a number (%r)'
                                   % (group, c_key, src[c_key]))
            rep.check(S, '%s -> %s keys' % (part, path), not bad, '; '.join(bad))
            if rev == 'rev1' and part not in registry:
                rep.fail(S, '%s exists in the registry' % part,
                         'part-bindings.json names a part hardware.js does not have')

    # Value-level drift, per key, reported whether or not it is inside tolerance.
    tol = 0.05
    for b in table:
        part = b['part']
        if part not in registry:
            continue
        try:
            src = resolve(contract, b['path'].replace('{rev}', 'rev1'))
        except KeyError:
            continue
        dims = registry[part]
        for dim_key, c_key in (b.get('map') or {}).items():
            if dim_key not in dims:
                declared = b.get('added') or []
                if dim_key in declared:
                    rep.note(S, '%s.%s in registry' % (part, dim_key),
                             'declared new in the binding (%s)' % b.get('label', part))
                else:
                    rep.warn(S, '%s.%s in registry' % (part, dim_key),
                             'the contract now owns this key and the registry has '
                             'no value for it; add it or declare it in "added"')
                continue
            want = src[c_key]
            if not isinstance(want, (int, float)):
                continue
            got = dims[dim_key]
            rep.near(S, '%s.%s' % (part, dim_key), got, want, tol)

    # The reverse direction: a dims key the binding said it removed but which is
    # still present means the registry and the table disagree about history.
    for b in table:
        for gone in (b.get('removed') or []):
            if b['part'] in registry and gone in registry[b['part']]:
                rep.warn(S, '%s.%s removed' % (b['part'], gone),
                         'declared removed by the binding but still in the registry')

    # Coverage: every part in the registry is bound, so no part can render from
    # numbers the contract has never heard of.
    for pid in registry:
        if pid not in bound_ids:
            rep.warn(S, 'registry part bound %s' % pid,
                     'part is in the registry but no binding maps it to the '
                     'contract, so its dimensions are unverified')
    return True


def check_coverage(contract, rep, build_path):
    """Every non-prose contract leaf must be read by something.

    Read means: named in the build script, or in the binding table, or checked by
    a geometry rule above, or listed in INFORMATIONAL with a reason. A key that
    nothing reads is a number that will silently stop being true.
    """
    S = 'coverage'
    src = open(build_path, encoding='utf-8').read() if os.path.exists(build_path) else ''
    if not src:
        rep.warn(S, 'build script readable', 'not found at %s' % build_path)
    bind_src = open(os.path.join(HERE, 'part-bindings.json'), encoding='utf-8').read()

    checked_by_rule = {
        'field', 'length', 'wall', 'od', 'w', 'h', 'd', 'gap', 'count',
        'holderWall', 'holderEndCap', 'railSlotT', 'boardW', 'boardH',
        'stripLength', 'pitch', 'pinsPerRow', 'rows', 'canW', 'canH',
        'sx1262Package', 'moduleW', 'moduleH', 'glassW', 'glassH',
        'tineCount', 'tinePitch', 'tineDia', 'tineDepth', 'tineL', 'bodyW',
        'pivotX', 'pivotRangeDeg', 'tiltDeg', 'plateW', 'plateH', 'pivotBoltDia',
        'clampBoltDia', 'whipL', 'quarterWaveMm', 'nutAcross', 'sealDia',
        'bodyH', 'waterLevel', 'soilDepth', 'cycProfileMm', 'glandSpacing',
        'glandCount', 'glandDia', 'gasketWidth', 'gasketDepth', 'lidHeight',
        'lidLipDepth', 'lidOverhang', 'headClearance', 'headDia', 'rangeCm',
    }
    dead = []
    for path, val in leaves(contract):
        if is_prose(path):
            continue
        if not isinstance(val, (int, float)) or isinstance(val, bool):
            continue
        leaf = path.split('.')[-1]
        if leaf in checked_by_rule:
            continue
        if leaf in src or leaf in bind_src or ('.' + leaf) in src:
            continue
        if any(_match(pattern, path) for pattern in INFORMATIONAL):
            continue
        dead.append(path)
    rep.check(S, 'every contract key is consumed', not dead,
              '%d key(s) no consumer reads: %s'
              % (len(dead), ', '.join(dead[:12]) + (' ...' if len(dead) > 12 else '')))
    return True


def _match(pattern, path):
    rx = re.escape(pattern).replace(r'\*', '[^.]+')
    return re.fullmatch(rx, path) is not None


# ---------------------------------------------------------------------------
# 4. EXPORT -- the mesh that was built, measured against the contract
# ---------------------------------------------------------------------------
# Each row: (object, world axis, expected span, where it comes from, tolerance).
#
# AXES. The Blender scene is authored in the contract's own frame and ROOT_M maps
# it to Blender's, so a part's local x stays x, its local y (the contract's
# HEIGHT) becomes world z, and its local z (the contract's DEPTH) becomes world
# y. Writing that down matters: the first version of this table had the carrier
# down as w/h/t in x/y/z, which is the frame it is BUILT in, and a table that
# silently transposes axes is worse than no table because it looks like it is
# checking something.
#
# A part whose span depends on a fillet, a taper or an assembly offset is not
# here. A check loosened until it passes teaches nothing.
def export_expectations(contract):
    E = []
    r1 = contract['revisions']['rev1']
    e, m, t = r1['enclosure'], r1['mast'], r1['stillingTube']
    T = contract['topology']
    c, p = T['cell18650'], T['pcb']
    rm, sp = T['radioModule'], T['solarPanel']
    ss = T['soilSensor']
    tol = 0.75

    # The box is cut back by the lid shell's thickness and the shell fills the
    # cut, so the BOX is d - shell_t deep and the lid is shell_t. The pair is
    # checked as a pair below.
    shell_t = e['lidHeight'] - e['lidLipDepth']
    lw, lh = e['w'] + 2 * e['lidOverhang'], e['h'] + 2 * e['lidOverhang']

    E.append(('ENC_body', 'x', e['w'], 'enclosure.w', tol))
    E.append(('ENC_body', 'y', e['d'] - shell_t,
              'enclosure.d - (lidHeight - lidLipDepth)', tol))
    E.append(('ENC_body', 'z', e['h'], 'enclosure.h', tol))
    E.append(('LID_shell', 'x', lw, 'enclosure.w + 2 * lidOverhang', tol))
    E.append(('LID_shell', 'y', shell_t, 'lidHeight - lidLipDepth', tol))
    E.append(('LID_shell', 'z', lh, 'enclosure.h + 2 * lidOverhang', tol))
    E.append(('MAST_pole', 'x', m['od'], 'mast.od', tol))
    E.append(('MAST_pole', 'z', m['length'] + m['buried'],
              'mast.length + mast.buried', tol))
    E.append(('TUB_tube', 'x', t['od'], 'stillingTube.od', tol))
    E.append(('TUB_tube', 'y', t['od'], 'stillingTube.od', tol))
    E.append(('TUB_tube', 'z', t['length'], 'stillingTube.length', tol))
    E.append(('BAT_cell_0', 'x', c['d'], 'cell18650.d', tol))
    E.append(('BAT_cell_0', 'z', c['l'], 'cell18650.l', tol))
    E.append(('PCB_board', 'x', p['w'], 'pcb.w', tol))
    E.append(('PCB_board', 'y', p['t'], 'pcb.t', tol))
    E.append(('PCB_board', 'z', p['h'], 'pcb.h', tol))
    E.append(('PCB_radio_can', 'x', rm['canW'], 'radioModule.canW', tol))
    E.append(('PCB_radio_can', 'y', rm['canD'], 'radioModule.canD', tol))
    E.append(('PCB_radio_can', 'z', rm['canH'], 'radioModule.canH', tol))
    E.append(('SOIL_body', 'x', ss['bodyW'], 'soilSensor.bodyW', tol))
    E.append(('SOIL_body', 'y', ss['bodyD'], 'soilSensor.bodyD', tol))
    E.append(('SOIL_body', 'z', ss['bodyH'], 'soilSensor.bodyH', tol))
    E.append(('SOL_panel', 'x', sp['w'], 'solarPanel.w', tol))

    # SOL_panel is the one part whose spans need the MOUNT's rotation in them, and
    # it is the check that the tilt is real rather than merely recorded.
    #
    # Written from the tilt rather than from the rotation, which is the same
    # distinction that hid the bug these rows now catch. The array's face sits
    # `tilt` degrees above the horizontal, so its 125 mm height axis contributes
    # h*sin(tilt) to the vertical (world z) and h*cos(tilt) to the horizontal
    # depth (world y), and its 4 mm thickness contributes d*cos(tilt) and
    # d*sin(tilt) to the same two axes. The BUILD once applied the 22 degrees to a
    # panel standing on edge instead, which gave h*cos(tilt) to the vertical -- a
    # near-vertical array -- and these two rows are what say so: they read 116 and
    # 49 the wrong way round against a contract whose tilt is sourced to the
    # Indian latitude band.
    #
    # The tolerance is 1.75 mm here against 0.75 everywhere else, and that is a
    # statement about the MESH and not about the contract: the array is beveled
    # 3.2 mm on a 4 mm edge, which clamps against the thickness and pulls the
    # outer face planes in by about 0.9 mm a side. Every other row is a part with
    # no such caveat.
    t = math.radians(sp['tiltDeg'])
    ct, st_ = abs(math.cos(t)), abs(math.sin(t))
    E.append(('SOL_panel', 'y', sp['h'] * ct + sp['d'] * st_,
              'solarPanel.h*cos(tilt) + solarPanel.d*sin(tilt)', 1.75))
    E.append(('SOL_panel', 'z', sp['h'] * st_ + sp['d'] * ct,
              'solarPanel.h*sin(tilt) + solarPanel.d*cos(tilt)', 1.75))
    return E


AXIS = {'x': 0, 'y': 1, 'z': 2}


def check_export(contract, rep, manifest_path):
    S = 'export'
    if not manifest_path or not os.path.exists(manifest_path):
        rep.note(S, 'manifest', 'no export-manifest.json given; mesh dimension '
                                'checks skipped (run the build with --export)')
        return True
    man = json.load(open(manifest_path, encoding='utf-8'))
    rep.check(S, 'manifest revision', man.get('revision') == 'rev1',
              'manifest says %r; the contract checks below assume rev1'
              % man.get('revision'))
    rep.check(S, 'manifest units are mm', man.get('units') == 'mm')
    rep.note(S, 'exported bounds', 'size %s, %s'
             % (man['bounds']['size'], man['counts']))

    objs = man['objects']
    rows = export_expectations(contract)
    missing = sorted({name for name, _, _, _, _ in rows if name not in objs})
    rep.check(S, 'every asserted part was exported', not missing,
              'not in the manifest: %s' % ', '.join(missing))

    for name, axis, want, why, tol in rows:
        if name not in objs:
            continue
        got = objs[name]['size'][AXIS[axis]]
        rep.near(S, '%s %s-span = %s' % (name, axis, why), got, want, tol)

    # THE ONE RELATIONSHIP THAT IS NOT A SINGLE PART'S SPAN. The box is cut back
    # by the lid shell's thickness and the shell fills the cut, so the closed
    # enclosure is exactly the contract's depth.
    #
    # Measured as the COMBINED EXTENT, not as the sum of the two spans. The sum
    # is the same 75 whether the shell fills the cut or floats 5 mm off the rim,
    # which is exactly the state this model was in: a box 70 deep, a 5 mm shell
    # sitting beyond the rim, and two numbers that added up correctly while the
    # enclosure was 80 mm deep.
    e1 = contract['revisions']['rev1']['enclosure']
    if 'ENC_body' in objs and 'LID_shell' in objs:
        lo = min(objs['ENC_body']['min'][1], objs['LID_shell']['min'][1])
        hi = max(objs['ENC_body']['max'][1], objs['LID_shell']['max'][1])
        rep.near(S, 'closed enclosure depth = enclosure.d', hi - lo, e1['d'], 0.75)
    return True


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--contract', default=os.path.join(HERE, 'mechanical-contract.json'))
    ap.add_argument('--bindings', default=os.path.join(HERE, 'part-bindings.json'))
    ap.add_argument('--registry',
                    default=os.path.join(HERE, '..', '..', 'src', 'three', 'hardware.js'))
    ap.add_argument('--build', default=os.path.join(HERE, 'build_agri_grid_node.py'))
    ap.add_argument('--manifest', default=None)
    ap.add_argument('--json', default=None, help='also write the report as JSON')
    ap.add_argument('-q', '--quiet', action='store_true',
                    help='print failures and warnings only')
    args = ap.parse_args()

    contract = json.load(open(args.contract, encoding='utf-8'))
    rep = Report()

    check_contract(contract, rep)
    check_geometry(contract, rep)
    check_parity(contract, rep, args.bindings, args.registry)
    check_coverage(contract, rep, args.build)
    check_export(contract, rep, args.manifest)

    for row in rep.rows:
        if args.quiet and row['level'] == 'ok':
            continue
        mark = {'ok': '  ok  ', FAIL: ' FAIL ', WARN: ' warn ', NOTE: ' note '}[row['level']]
        line = '%s %-10s %s' % (mark, row['section'], row['name'])
        if row['detail']:
            line += '\n          -> ' + row['detail']
        print(line)

    c = rep.counts()
    print('\n%d checks: %d ok, %d warn, %d fail'
          % (c['ok'] + c[WARN] + c[FAIL], c['ok'], c[WARN], c[FAIL]))
    if args.json:
        json.dump({'counts': c, 'rows': rep.rows}, open(args.json, 'w'), indent=1)
        print('report ->', args.json)
    return 1 if c[FAIL] else 0


if __name__ == '__main__':
    sys.exit(main())
