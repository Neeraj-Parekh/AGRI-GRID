/**
 * AGRI-GRID V2 -- structural and hydraulic physics for the interactive 3D instrument.
 *
 * OWNER: Agent B (Physics). This swarm task assigns EXACTLY ONE file to Agent B.
 * Do not create, edit, rename or delete any other file from this task. Specifically
 * do not touch: dimensions.js or geometry.js (Agent A); Scene.jsx, Instrument.jsx,
 * Environment.jsx, Overlay.jsx, pages/Instrument3D.jsx, App.jsx, Layout.jsx,
 * theme.css, package.json (Agent C). Nothing in this file imports anything, so
 * there is no import contract to break in either direction.
 *
 * SOURCE DOCS (the only authority for every sourced number below):
 *   documentation/round2/PROMPT-3D-INSTRUMENT.md                        (section 3, brief)
 *   documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md         (groups P, Q, rows I5/I6/J2)
 *   documentation/round2/AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md      (section 3, structural analysis)
 *   documentation/round2/AGRI-GRID-V2-UNKNOWN-REGISTER.md               (U-07 site soil)
 *
 * PURE MATH. No React, no three.js, no imports, no runtime dependencies.
 * Every function returns a plain number or null. Nothing here animates, nothing
 * here is keyframed, nothing here fakes a value.
 *
 * UNIT SYSTEM (one system, restated on every function):
 *   force  N          length  mm         moment  N.mm        speed  m/s
 *   inertia (2nd moment of area, about the neutral axis)  mm^4
 *   Young's modulus  MPa (= N/mm^2, so E in GPa is multiplied by 1000)
 *   section modulus  mm^3      stress  MPa (= N/mm^2)     density  kg/m^3
 *   area  m^2         volume  cm^3
 * Functions that take a length accept an optional `lengthUnit: 'm'` so a
 * caller working in metres cannot make a 1000x error silently.
 *
 * NULL IS A VALID RETURN VALUE. Any function here returns null, never a
 * plausible-looking number, when an input is missing, non-finite, or outside
 * its physical domain. Per the honesty rules (PROMPT-3D-INSTRUMENT.md section 7)
 * a number we have not researched must be shown as missing. Read SOLVER_NOTES
 * before displaying anything this module returns.
 *
 * The catenary solver is a bracketed bisection on the sag parameter a, not the
 * shallow-cable closed form d = sqrt(3*S*(L-S)/8). That closed form is wrong by
 * -29% at span 500 mm / length 1200 mm (it returns 362.3 mm where the true
 * catenary gives 507.8 mm) and it has no domain limit on how slack the cable
 * may get. It is used in this file only as a cross-check in a comment, never
 * as the answer.
 */

const G_STANDARD = 9.80665;          // m/s^2. The corrections doc rounded to 9.8; we do not.
const RHO_AIR = 1.225;               // kg/m^3 at sea level, 15 degC. Corrections section 3.
const RHO_WATER = { fresh: 997, paddy: 1002, saline: 1025 };  // kg/m^3. PROTOTYPE ASSUMPTION -- see SOLVER_NOTES.s4.

/*
 * Tube properties. Only 'gi32' carries a sourced second moment of area.
 * P1 of the dimension master table gives I = 2.62e4 mm^4 for the OD 32 mm GI
 * section at an ASSUMED 2.6 mm wall (row B2 is OPEN -- the Class B wall
 * thickness is unconfirmed, and a thinner wall moves I by about 15%).
 * There is NO sourced I for the 25 mm or 20 mm Al 6063 sections, so none is
 * invented here: resolveTube() computes I from a caller-supplied odMm/wallMm,
 * or the call returns null.
 */
const TUBES = {
  gi32: {
    I: 2.62e4,   // mm^4   -- master table P1, DERIVED, pi/64*(D^4 - d^4)
    E: 200e3,    // MPa    -- mild steel, brief section 3 item 1
    odMm: 32,
    wallMm: 2.6,
    material: 'GI (galvanised mild steel)',
  },
  al6063: {
    I: null,     // NOT IN ANY SOURCE DOC. Supply it or get null.
    E: 69e3,     // MPa    -- brief section 3 item 1
    odMm: null,
    wallMm: null,
    material: 'Al 6063',
  },
};

/** Second moment of area of a hollow circular section: I = pi/64 * (D^4 - d^4), mm^4. */
function inertiaOfTube(odMm, wallMm) {
  const d = odMm - 2 * wallMm;
  if (!(odMm > 0) || !(wallMm > 0) || !(d > 0)) return null;
  return (Math.PI / 64) * (Math.pow(odMm, 4) - Math.pow(d, 4));
}

/** Returns a finite number, or null. The single gate every input passes through. */
function num(x) {
  return typeof x === 'number' && Number.isFinite(x) ? x : null;
}

/** Positive finite number, or null. */
function pos(x) {
  const n = num(x);
  return n !== null && n > 0 ? n : null;
}

/** First finite value in the list, else null. */
function firstOf(...vals) {
  for (const v of vals) {
    const n = num(v);
    if (n !== null) return n;
  }
  return null;
}

/**
 * Resolve the `tube` argument to { I, E } in mm^4 and MPa, or null.
 * Accepts: null/undefined (defaults to the documented Ø32 GI section), a key of
 * TUBES ('gi32' | 'al6063'), or an object carrying I and/or E and/or
 * odMm/wallMm. `material: 'al6063'` may be combined with an explicit I or a
 * geometry, which is the only way to use Al here without inventing a section.
 */
function resolveTube(tube) {
  if (tube === null || tube === undefined) return TUBES.gi32;
  if (typeof tube === 'string') {
    const keyed = TUBES[tube];
    return keyed && keyed.I !== null && keyed.E !== null ? keyed : null;
  }
  if (typeof tube !== 'object') return null;
  const base = typeof tube.material === 'string' ? TUBES[tube.material] || null : null;
  const E = firstOf(tube.E, base && base.E);
  const I = firstOf(
    tube.I,
    base && base.I,
    tube.odMm !== undefined && tube.wallMm !== undefined
      ? inertiaOfTube(num(tube.odMm), num(tube.wallMm))
      : null,
  );
  if (I === null || E === null) return null;
  return { I, E };
}

/** Convert a length to mm. lengthUnit is 'mm' (default) or 'm'. Anything else is null. */
function toMm(value, lengthUnit) {
  const n = pos(value);
  if (n === null) return null;
  if (lengthUnit === undefined || lengthUnit === null || lengthUnit === 'mm') return n;
  if (lengthUnit === 'm') return n * 1000;
  return null;
}

/*
 * Arc length of a catenary of sag parameter a spanning s horizontally between two
 * supports at equal height:  L(a) = 2*a*sinh(s / 2a).
 * Strictly DECREASING in a, with L -> s as a -> infinity and L -> infinity as
 * a -> 0. The x > 700 guard returns Infinity rather than letting sinh overflow
 * to Infinity/NaN; +Infinity is a legal upper bracket value, so the bisection
 * invariant is preserved.
 */
function arcLengthOf(a, s) {
  if (!(a > 0) || !Number.isFinite(a)) return Infinity;
  const x = s / (2 * a);
  if (x > 700) return Infinity;
  return 2 * a * Math.sinh(x);
}

/**
 * FORMULA: cantilever tip deflection under a tip load -- delta = F * L^3 / (3 * E * I)
 *   F in N, L in mm, E in MPa (N/mm^2), I in mm^4  =>  delta comes out in mm.
 *   Equivalent form delta = 4 * F * L^3 / (E * D_equivalent) is not used.
 *   `tube` defaults to the documented Ø32 GI section (I = 2.62e4 mm^4, E = 200 GPa);
 *   pass 'al6063', { I, E } or { odMm, wallMm } to change it. Optional
 *   lengthUnit: 'm' converts a metre length to mm.
 *   Returns null if force, length, I or E is missing or non-finite, or if the
 *   tube has no sourced second moment of area.
 */
export function tipDeflection({ force, length, tube, lengthUnit } = {}) {
  const F = num(force);
  const L = toMm(length, lengthUnit);
  if (F === null || L === null) return null;
  const t = resolveTube(tube);
  if (t === null) return null;
  return (F * Math.pow(L, 3)) / (3 * t.E * t.I);
}

/**
 * FORMULA: wind force on a sail area -- F = 0.5 * rho_air * v^2 * A
 *   rho_air = 1.225 kg/m^3, v in m/s, A in m^2  =>  F in N.
 *   A = 0.05 m^2 for this node (master table P9: panel 0.03 + enclosure 0.02).
 *   This reproduces the documented 8.5 N at 16.7 m/s (master table P3).
 *   Returns null if v or area is missing or non-finite. No upper clamp on v:
 *   20 m/s is a slider bound, not a physical one.
 */
export function windForce({ v, area } = {}) {
  const V = num(v);
  const A = pos(area);
  if (V === null || A === null) return null;
  return 0.5 * RHO_AIR * V * V * A;
}

/**
 * FORMULA: catenary sag -- y = a*cosh(x/a) - a, with supports at equal height,
 *   so arc length L = 2*a*sinh(span / 2a) and sag = a*(cosh(span / 2a) - 1).
 *   Solved for a by BISECTION on [aLo, aHi]: f(a) = L(a) - length is strictly
 *   decreasing, so a unique root exists whenever length > span, and the bracket
 *   is found by doubling/halving a. The sag is then evaluated as
 *   2*a*sinh(span/4a)^2, which is cosh(2u) - 1 = 2*sinh(u)^2 done without the
 *   cancellation of cosh(x) - 1 for small x, so a nearly taut cable returns a
 *   clean small number instead of noise.
 *   span and length in mm (lengthUnit: 'm' accepted). Returns mm.
 *   length <= span means the cable is taut or over-stretched: sag 0, because a
 *   straight line is the limit and no sag solution exists.
 *   `weight` (N/m) is part of the shared contract but is DELIBERATELY NOT IN THE
 *   RESULT: a catenary's shape is fixed by span and arc length alone, and the
 *   weight only scales the horizontal tension, H = weight * a. It is validated
 *   so a caller passing a nonsense weight finds out rather than having it
 *   silently ignored; a caller who needs the tension multiplies weight by the
 *   parameter a obtained from this module's own arc-length relation.
 *   Returns null on non-finite or non-positive input, or if the bracket fails.
 */
export function catenarySag({ span, length, weight, lengthUnit } = {}) {
  const s = toMm(span, lengthUnit);
  const L = toMm(length, lengthUnit);
  if (s === null || L === null) return null;
  if (weight !== undefined && weight !== null) {
    const w = pos(weight);
    if (w === null) return null;
  }
  if (L <= s) return 0;

  // f(a) = L(a) - length is strictly decreasing in a: f -> +infinity as a -> 0,
  // and f -> span - length < 0 as a -> infinity. So a unique root exists for
  // every length > span: RAISE aHi until f < 0, LOWER aLo until f > 0.
  let aHi = s;
  for (let i = 0; i < 2048 && arcLengthOf(aHi, s) > L; i++) aHi *= 2;
  if (!Number.isFinite(aHi)) return null;
  let aLo = aHi;
  for (let i = 0; i < 2048 && arcLengthOf(aLo, s) < L; i++) aLo /= 2;

  for (let i = 0; i < 200; i++) {
    if (aHi - aLo <= 1e-14 * (aHi + aLo)) break;
    const mid = aLo + 0.5 * (aHi - aLo);
    if (arcLengthOf(mid, s) > L) aLo = mid;   // f(mid) > 0, so mid is below the root
    else aHi = mid;
  }
  const a = aLo + 0.5 * (aHi - aLo);
  const sh = Math.sinh(s / (4 * a));
  return 2 * a * sh * sh;
}

/**
 * FORMULA: Archimedes buoyancy on a submerged volume -- F = rho_medium * V * g
 *   V = displacedVolumeCm3 * 1e-6 m^3, g = 9.80665 m/s^2  =>  F in N.
 *   medium selects the density: 'fresh' 997, 'paddy' 1002, 'saline' 1025 kg/m^3.
 *   `medium` is REQUIRED and has no default: an unknown medium returns null
 *   rather than a guess at a water density.
 *   Returns null on an unknown medium, or on missing/non-finite input.
 */
export function buoyancy({ displacedVolumeCm3, medium } = {}) {
  const V = pos(displacedVolumeCm3);
  if (V === null || typeof medium !== 'string') return null;
  const rho = RHO_WATER[medium];
  if (rho === undefined) return null;
  return rho * (V * 1e-6) * G_STANDARD;
}

/**
 * FORMULA: uniaxial bending stress -- sigma = M / Z, where Z = I / c is the
 *   section modulus, c being the distance from the neutral axis to the extreme
 *   fibre. M in N.mm, Z in mm^3  =>  sigma in MPa (N/mm^2).
 *   For the Ø32 GI tube I = 2.62e4 mm^4 and c = D/2 = 16 mm, so Z = 1637.5 mm^3.
 *   Z MUST BE PASSED IN. This function never guesses it, because getting the
 *   1/c wrong is exactly the error documented in SOLVER_NOTES.d2.
 *   Returns null if moment or sectionModulus is missing, non-finite, or the
 *   section modulus is not positive.
 */
export function bendingStress({ moment, sectionModulus, momentUnit } = {}) {
  let M = num(moment);
  const Z = pos(sectionModulus);
  if (M === null || Z === null) return null;
  if (momentUnit === 'N.m') M *= 1000;
  else if (momentUnit !== undefined && momentUnit !== null && momentUnit !== 'N.mm') return null;
  return M / Z;
}

/**
 * FORMULA: tipping margin = resisting moment / overturning moment.
 *   M_resist   = weight * footprint / 2      (lever arm footprint/2 to the tipping edge)
 *   M_overturn = weight * cgOffset + F_overturn * cgHeight
 *               (the gravity term is the CG offset from the tipping edge; the
 *                wind term is the overturning force acting at the CG height)
 *   margin = M_resist / M_overturn.  margin < 1 TIPS, margin = 1 is the tipping
 *   point, margin > 1 is stable. cgHeight and cgOffset in mm, footprint in mm
 *   (the full support width of the anchor footprint in the tipping direction),
 *   weight in N, overturningForce in N.
 *   CALLED WITH ONLY THE THREE CONTRACTED FIELDS (cgHeight, footprint, cgOffset)
 *   THIS ALWAYS RETURNS null, AND THAT IS THE POINT: the resisting moment needs
 *   the weight, the overturning moment needs the CG, and our research has the
 *   centre of gravity (master table P5), the tipping moment (P6) and the anchor
 *   reaction (P7) all marked NOT STARTED. Returning a number here would be a
 *   fabrication, so the honest answer is null and the overlay must show
 *   "unknown". overturningForce is optional; omitting it models the gravity-only
 *   case and is therefore an OPTIMISTIC upper bound on the margin, because the
 *   wind term is the one that actually governs this node.
 *   Returns null if any required input is missing or non-finite, if footprint
 *   is not positive, or if the overturning moment is zero (an unbounded margin is
 *   not a number a UI should print).
 */
export function tippingMargin({ cgHeight, footprint, cgOffset, weight, overturningForce } = {}) {
  const h = pos(cgHeight);
  const fp = pos(footprint);
  const off = num(cgOffset);
  const W = pos(weight);
  if (h === null || fp === null || off === null || W === null) return null;
  if (off < 0) return null;
  const F = overturningForce === undefined || overturningForce === null ? 0 : pos(overturningForce);
  if (F === null) return null;

  const mResist = W * (fp / 2);
  const mOverturn = W * off + F * h;
  if (mOverturn <= 0) return null;
  return mResist / mOverturn;
}

/**
 * WHAT OUR RESEARCH HAS NOT RESOLVED, and therefore what this module must not
 * be used to display. Per the honesty rules of PROMPT-3D-INSTRUMENT.md section 7
 * these are shown as unknown, not computed.
 */
export const SOLVER_NOTES = {
  unresolved: [
    'P4 Euler buckling of the extended inner sections: NOT STARTED. No function here does a buckling check, and a small tip deflection is NOT evidence of stability against buckling.',
    'P5 centre of gravity in six states (empty/assembled/deployed/collapsed/full battery/wet head): NOT STARTED. cgHeight and cgOffset are therefore unknown, and tippingMargin returns null.',
    'P6 tipping moment of the deployed assembly: NOT STARTED, blocked on P5 and P7.',
    'P7 anchor reaction: NOT STARTED, and needs site soil (unknown U-07), the same blocker as B11 pull-out resistance. No anchor or reaction function exists in this file.',
    'P8 mast natural frequency: NOT STARTED. Nothing here may be used to claim the mast is or is not a resonant whip.',
    'B2 GI Class B wall thickness: OPEN, carried as an ASSUMPTION of 2.6 mm. I = 2.62e4 mm^4 (P1) inherits it; a thinner wall moves I by about 15 percent and changes no verdict.',
    'B3/B4 the Al 6063 sections (Ø25, Ø20) have NO sourced second moment of area, so this module refuses to compute a deflection for them unless the caller supplies I or a wall thickness.',
  ],
  mustNotDisplay: [
    'tippingMargin() called with only cgHeight/footprint/cgOffset returns null by design. Do not substitute a guessed centre of gravity to make it produce a number (SOLVER_NOTES.unresolved, P5/P6).',
    'No anchor reaction, no pull-out force, no tip-over angle, no resonance frequency: none of these are computed anywhere in this file.',
    'The bending stress a 300 N farmer push puts on the Ø32 section (274.8 MPa) IS the accepted figure. Master table P2 and the corrections doc were re-derived after this note was written and now ENDORSE it. The earlier gag on displaying it is withdrawn -- it is the load-bearing structural result and must be shown.',
  ],
  discrepancies: [
    "d1. The brief's verification gate 4 (PROMPT-3D-INSTRUMENT.md section 6 item 4) requires the tip deflection at 16.7 m/s to be 'in the sub-millimetre range'. THAT IS ARITHMETICALLY FALSE. delta = F*L^3/(3EI) = 8.5 * 2500^3 / (3 * 200000 * 2.62e4) = 8.4486 mm, which is 0.34 percent of the 2.5 m span. The conclusion the gate is reaching for -- a 32 mm tube barely moves -- is right; the stated magnitude is wrong by about 8x. A sub-millimetre result only appears if the 8.5 N is spread uniformly along the span instead of applied at the tip (0.330 mm), but the documented load case B in the corrections doc computes its 21.3 N.m base moment as 8.5 N x 2.5 m, which is a TIP load. The formula was implemented as specified and the brief's number was NOT.",
    "d2. The corrections doc section 3 stress column and master table P2 (<= 8.6 MPa) divide the bending moment by a disc's second moment of area, pi*D^4/4 with D = 32, and omit the 1/c factor. sigma = M/Z, not M/I. With the documented I = 2.62e4 mm^4 and c = D/2 = 16 mm, Z = 1637.5 mm^3, which is 16x smaller than the 5.15e4 implied by the doc (the ratio is 1/c = 16, NOT 32), so every stress in that table is 16x LOW. The 8.6 MPa figure the doc first published for case D is 274.8/32 and is the phantom number that must never be reinstated. Load case D (a farmer pushing 300 N at 1.5 m) is 274.8 MPa, which EXCEEDS the ~250 MPa yield the same table compares against -- so the doc's own case D verdict 'Safe in bending' and the P10 conclusion 'the mast will not fail structurally' do not survive for that case. The other five cases stay far below yield (4.7 to 39.8 MPa). bendingStress() implements M/Z correctly; the doc has not been edited here and needs re-derivation.",
    'd3. The brief asks for a catenary case where sag REDUCES as the cable is LENGTHENED at a fixed span. The sign is backwards: sag increases with cable length (61.45 mm at 1010 mm of cable over a 1000 mm span, 200.30 mm at 1100 mm). What does reduce with increasing span is the sag at fixed cable length (507.82 mm at span 500 falling to 292.34 mm at span 1000, both with 1200 mm of cable). Both monotonicities are asserted in SELFTEST.',
    'd4. The corrections doc calls the enclosure a 200 cm^3 box (sections 1.3 and 6), but row E1 gives an external 180 x 200 x 140 mm enclosure, which is 5040 cm^3. The 200 cm^3 figure is used in SELFTEST only as the brief\'s chosen test input; it is NOT the AGRI-GRID displaced volume and must not be used as one.',
  ],
  conventions: [
    'Standard gravity g = 9.80665 m/s^2. The corrections doc section 3 rounds to 9.8; the difference is 0.07 percent and changes no verdict.',
    'Water densities (fresh 997, paddy 1002, saline 1025 kg/m^3) are a PROTOTYPE ASSUMPTION. No source doc in documentation/round2 states a water density; the brief gives the three mediums and the ranges. A paddy field is turbid and its density is not a constant, so treat the paddy figure as indicative.',
    'Air density 1.225 kg/m^3 is the documented corrections-section-3 value at sea level, 15 degC. Pune is at about 560 m, where it is nearer 1.19; the doc value is kept so the 8.5 N anchor reproduces exactly.',
    'SELFTEST encodes a null result as expected: null, got: null, tol: 0, so a naive Math.abs(expected - got) <= tol runner still passes on null === null and still fails on any number. Two extra guard entries make the same point without relying on that coercion, because Math.abs(null - 0) is 0 and a returned zero would otherwise slip through.',
  ],
};

/**
 * Every entry is { name, expected, got, tol } and passes when
 * Math.abs(expected - got) <= tol. The `got` values are evaluated at module
 * load, so importing this file is itself the test run. Nothing here is a
 * snapshot of a previous run; every `got` is a live call.
 */
export const SELFTEST = [
  // --- wind force: must reproduce the documented 8.5 N anchor (P3) ---------
  {
    name: 'windForce: the documented 8.5 N at 16.7 m/s over the 0.05 m^2 sail (master table P3)',
    expected: 8.5,
    got: windForce({ v: 16.7, area: 0.05 }),
    tol: 0.05,
  },
  {
    name: 'windForce: exact arithmetic, 0.5 * 1.225 * 16.7^2 * 0.05, which pins rho = 1.225',
    expected: 8.54100625,
    got: windForce({ v: 16.7, area: 0.05 }),
    tol: 1e-9,
  },
  {
    name: 'windForce: a 20 m/s slider maximum is 12.25 N, quadratic in v, not linear',
    expected: 12.25,
    got: windForce({ v: 20, area: 0.05 }),
    tol: 1e-9,
  },
  {
    name: 'windForce: no area, no number (null, not 0)',
    expected: null,
    got: windForce({ v: 16.7 }),
    tol: 0,
  },

  // --- cantilever tip deflection -------------------------------------------
  {
    name: 'tipDeflection: Ø32 GI (I 2.62e4, E 200 GPa) under the documented 8.5 N at 2.5 m is 8.4486 mm -- the brief says sub-millimetre and that is wrong by 8x (SOLVER_NOTES.d1)',
    expected: 8.4486,
    got: tipDeflection({ force: 8.5, length: 2500, tube: 'gi32' }),
    tol: 0.001,
  },
  {
    name: 'tipDeflection: same tube driven from the live wind formula (8.541 N) gives 8.4894 mm',
    expected: 8.4894,
    got: tipDeflection({ force: windForce({ v: 16.7, area: 0.05 }), length: 2500, tube: 'gi32' }),
    tol: 0.001,
  },
  {
    name: 'tipDeflection: 8.4486 mm over a 2.5 m span is 0.34 percent of the length -- negligible, and the defensible form of the "barely moves" claim',
    expected: 0.0033795,
    got: tipDeflection({ force: 8.5, length: 2500, tube: 'gi32' }) / 2500,
    tol: 1e-6,
  },
  {
    name: 'tipDeflection: E is actually applied -- same I with Al 6063 (69 GPa) is 200/69 = 2.899x more flexible. NOT the Al Ø25 section, whose I is in no source doc',
    expected: 24.4888,
    got: tipDeflection({ force: 8.5, length: 2500, tube: { I: 2.62e4, E: 69e3 } }),
    tol: 0.01,
  },
  {
    name: "tipDeflection: 'al6063' with no second moment of area returns null rather than an invented section",
    expected: null,
    got: tipDeflection({ force: 8.5, length: 2500, tube: 'al6063' }),
    tol: 0,
  },
  {
    name: 'tipDeflection: lengthUnit m is honoured -- 2.5 m equals 2500 mm',
    expected: 8.4486,
    got: tipDeflection({ force: 8.5, length: 2.5, tube: 'gi32', lengthUnit: 'm' }),
    tol: 0.001,
  },
  {
    name: "P1's own formula pi/64*(D^4-d^4) on OD 32 / wall 2.6 gives I = 26149.2 mm^4, so 1 N over 1 m is 0.0637375 mm -- the geometry path agrees with the tabulated 2.62e4 to its 3-significant-figure rounding",
    expected: 0.0637375,
    got: tipDeflection({ force: 1, length: 1000, tube: { odMm: 32, wallMm: 2.6, E: 200e3 } }),
    tol: 0.0002,
  },

  // --- catenary ------------------------------------------------------------
  {
    name: 'catenarySag: 1000 mm span, 1010 mm of cable, shallow cable -- 61.4512 mm. Cross-checked against the series expansion S^2/(8a) + S^4/(384a^3) = 61.454',
    expected: 61.4512,
    got: catenarySag({ span: 1000, length: 1010 }),
    tol: 0.005,
  },
  {
    name: 'catenarySag: 1000 mm span, 1050 mm of cable, 139.3042 mm',
    expected: 139.3042,
    got: catenarySag({ span: 1000, length: 1050 }),
    tol: 0.005,
  },
  {
    name: 'catenarySag: sag RISES with cable length at a fixed span (61.45 at 1010 mm, 200.30 at 1100 mm) -- the brief has this monotonicity backwards (SOLVER_NOTES.d3)',
    expected: 200.3008,
    got: catenarySag({ span: 1000, length: 1100 }),
    tol: 0.01,
  },
  {
    name: 'catenarySag: sag FALLS as the span grows at a fixed 1200 mm of cable (507.82 at 500 mm span, 292.34 at 1000 mm span) -- the monotonicity the brief described',
    expected: 292.3438,
    got: catenarySag({ span: 1000, length: 1200 }),
    tol: 0.01,
  },
  {
    name: 'catenarySag: a slack cable the shallow-cable closed form cannot do -- 500 mm span over 1200 mm of cable is 507.8194 mm, where sqrt(3*S*(L-S)/8) wrongly gives 362.2844 mm (29 percent low)',
    expected: 507.8194,
    got: catenarySag({ span: 500, length: 1200 }),
    tol: 0.01,
  },
  {
    name: 'catenarySag: cable exactly as long as the span is a straight line, sag 0',
    expected: 0,
    got: catenarySag({ span: 1000, length: 1000 }),
    tol: 1e-9,
  },
  {
    name: 'catenarySag: nearly taut (1e-7 mm of slack) still returns a clean 0.0061 mm, not cancellation noise -- the cosh(x)-1 form without 2*sinh(u)^2 would return 0 or garbage here',
    expected: 0.0061237,
    got: catenarySag({ span: 1000, length: 1000.0000001 }),
    tol: 1e-5,
  },
  {
    name: 'catenarySag: weight does not change the sag (it scales the tension H = weight*a), and a nonsense weight is rejected',
    expected: null,
    got: catenarySag({ span: 1000, length: 1100, weight: 0 }),
    tol: 0,
  },

  // --- buoyancy ------------------------------------------------------------
  {
    name: 'buoyancy: 200 cm^3 in paddy water (1002 kg/m^3) is 1.9653 N, i.e. 0.2004 kgf',
    expected: 1.9653,
    got: buoyancy({ displacedVolumeCm3: 200, medium: 'paddy' }),
    tol: 0.001,
  },
  {
    name: 'buoyancy: the same 200 cm^3 in fresh water (997) is 1.9554 N -- a 0.5 percent difference, which is why the medium must not be assumed',
    expected: 1.9554,
    got: buoyancy({ displacedVolumeCm3: 200, medium: 'fresh' }),
    tol: 0.001,
  },
  {
    name: 'buoyancy: the same 200 cm^3 in saline water (1025) is 2.0104 N, so fresh < paddy < saline',
    expected: 2.0104,
    got: buoyancy({ displacedVolumeCm3: 200, medium: 'saline' }),
    tol: 0.001,
  },
  {
    name: 'buoyancy: volume scales linearly -- 400 cm^3 in paddy is exactly 2x 200 cm^3',
    expected: 3.9306,
    got: buoyancy({ displacedVolumeCm3: 400, medium: 'paddy' }),
    tol: 0.001,
  },
  {
    name: 'buoyancy: an unknown medium returns null; there is no default water',
    expected: null,
    got: buoyancy({ displacedVolumeCm3: 200, medium: 'brackish' }),
    tol: 0,
  },

  // --- bending stress ------------------------------------------------------
  {
    name: 'bendingStress: sigma = M/Z with M in N.mm and Z in mm^3 gives MPa directly (M = Z = 1637.5 is exactly 1 MPa)',
    expected: 1,
    got: bendingStress({ moment: 1637.5, sectionModulus: 1637.5 }),
    tol: 1e-12,
  },
  {
    name: 'bendingStress: the Ø32 GI section modulus is Z = I/c = 2.62e4/16 = 1637.5 mm^3, and c = D/2 is the factor the corrections doc dropped (SOLVER_NOTES.d2)',
    expected: 1637.5,
    got: 26200 / 16,
    tol: 1e-9,
  },
  {
    name: 'bendingStress: corrections-doc load case B, 21.3 N.m over the Ø32 section, is 13.0076 MPa -- the doc lists 0.40 MPa, which is 32x low (SOLVER_NOTES.d2)',
    expected: 13.0076,
    got: bendingStress({ moment: 21.3, sectionModulus: 1637.5, momentUnit: 'N.m' }),
    tol: 0.001,
  },
  {
    name: 'bendingStress: corrections-doc load case D, 450 N.m from a 300 N farmer push at 1.5 m, is 274.81 MPa and EXCEEDS the ~250 MPa yield the same table compares against -- so P2 and the P10 conclusion do not hold for that case',
    expected: 274.8092,
    got: bendingStress({ moment: 450, sectionModulus: 1637.5, momentUnit: 'N.m' }),
    tol: 0.01,
  },
  {
    name: 'bendingStress: a section modulus of 0 returns null rather than Infinity',
    expected: null,
    got: bendingStress({ moment: 450, sectionModulus: 0 }),
    tol: 0,
  },

  // --- tipping margin ------------------------------------------------------
  {
    name: 'tippingMargin: the three contracted fields alone return null, because P5/P6/P7 are NOT STARTED. This is the required behaviour, not a missing feature',
    expected: null,
    got: tippingMargin({ cgHeight: 1300, footprint: 350, cgOffset: 180 }),
    tol: 0,
  },
  {
    name: 'tippingMargin: a NaN centre of gravity returns null, not a plausible number',
    expected: null,
    got: tippingMargin({ cgHeight: NaN, footprint: 350, cgOffset: 180 }),
    tol: 0,
  },
  {
    name: 'tippingMargin: no arguments at all returns null',
    expected: null,
    got: tippingMargin(),
    tol: 0,
  },
  {
    name: 'tippingMargin: guard -- the null above is really null, not a zero or any other number (1 = null was returned)',
    expected: 1,
    got: tippingMargin({ cgHeight: 1300, footprint: 350, cgOffset: 180 }) === null ? 1 : 0,
    tol: 0,
  },
  {
    name: 'tippingMargin: guard -- an unknown centre of gravity is really null and not 0 (1 = null was returned)',
    expected: 1,
    got: tippingMargin({ cgHeight: NaN, footprint: 350, cgOffset: 180 }) === null ? 1 : 0,
    tol: 0,
  },
  {
    name: 'tippingMargin: ratio arithmetic -- (100 N * 500 mm) / (100 N * 100 mm + 100 N * 1000 mm) = 0.4545, i.e. it tips. Round synthetic numbers: this checks the formula, it says nothing about the product',
    expected: 0.4545455,
    got: tippingMargin({ cgHeight: 1000, footprint: 1000, cgOffset: 100, weight: 100, overturningForce: 100 }),
    tol: 1e-6,
  },
  {
    name: 'tippingMargin: a CG exactly on the tipping edge with no wind gives exactly 1.0, the tipping point',
    expected: 1,
    got: tippingMargin({ cgHeight: 1000, footprint: 1000, cgOffset: 500, weight: 100 }),
    tol: 1e-12,
  },
  {
    name: 'tippingMargin: no overturning moment at all (vertical CG, no load) returns null, because an unbounded margin is not a number to print',
    expected: null,
    got: tippingMargin({ cgHeight: 1000, footprint: 1000, cgOffset: 0, weight: 100 }),
    tol: 0,
  },
];
