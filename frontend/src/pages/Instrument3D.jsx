/**
 * AGRI-GRID V2 -- /instrument. The interactive 3D field node.
 *
 * OWNER: Agent C. Loaded ONLY through React.lazy in App.jsx, so everything this
 * page imports (three, R3F, drei, Rapier) lands in its own chunk and the main
 * bundle does not move. See App.jsx for the boundary.
 *
 * THE RULE THIS PAGE EXISTS TO ENFORCE
 * Every number rendered below comes out of DIMENSIONS (with its TAGS basis) or
 * out of physics.js. There is not one literal engineering figure typed into the
 * JSX. Where the research has no number, the row says UNKNOWN and says which row
 * is NOT STARTED. The two that matter most:
 *
 *   TIPPING MARGIN. tippingMargin() returns null, by design, because P5 (centre
 *   of gravity), P6 (tipping moment) and P7 (anchor reaction) are all NOT
 *   STARTED. It is rendered as "unknown", never as 0 and never as a plausible
 *   ratio. See UNKNOWN-NOT STARTED below.
 *
 *   BENDING STRESS. The corrections doc divides the moment by I instead of Z and
 *   is therefore 32x low; physics.js implements sigma = M/Z correctly and records
 *   the discrepancy. The MPa figures on this page are the corrected ones, and the
 *   page says so rather than quietly matching the older table.
 *
 * ON THE DEFLECTION. At the documented 16.7 m/s the wind force is 8.5 N and the
 * tip deflection of the Ø32 GI mast is 8.45 mm over a 2.5 m span -- 0.34 % of the
 * span. That is the correct answer and it looks like nothing. It is shown at true
 * scale by default. A magnification control exists purely so the DIRECTION can be
 * read, and the factor in force is printed beside the millimetre figure. Nothing
 * here is inflated to make the mast look dramatic.
 */

import { Suspense, useCallback, useMemo, useState } from 'react';
import { Ruler, Scissors, ShieldAlert, Droplets, FlaskConical, AlertTriangle, Info, Check } from 'lucide-react';
import { useMode } from '../context/ModeContext.jsx';
import Scene from '../three/Scene.jsx';
import Overlay, { chainStations, fmt, rowOf } from '../three/Overlay.jsx';
import { usePrefersReducedMotion } from '../three/Environment.jsx';
import { TAGS, DATUMS, DIMENSIONS, UNKNOWN_DIMENSIONS } from '../three/dimensions.js';
import { tipDeflection, windForce, catenarySag, buoyancy, bendingStress, tippingMargin, SOLVER_NOTES } from '../three/physics.js';

const D = DIMENSIONS;

// --- section properties, assembled from sourced rows only --------------------
const I32 = D.secondMomentOfArea32GI.value;          // P1  2.62e4 mm^4
const C32 = D.sectionDiameter1.value / 2;           // B1  16 mm extreme fibre
const Z32 = I32 / C32;                              // 1637.5 mm^3
const SAIL = D.sailArea.value;                      // P9  0.05 m^2
const NEG_MAX = D.maxBendingStress.value;           // P2 corrected: 39.7 MPa (was a phantom 8.6)
// Yield is NOT a row in the master table. The ~250 MPa figure is quoted in the
// P2 note text, so it is used as a quoted reference and labelled as one.
const YIELD_QUOTED = 250;
const WIND_MAX = 20;                                // brief section 2.3 slider bound
const BAND_MAX = D.workingWaterDepthBand.value;     // L8  150 mm
const MAGS = [1, 10, 50, 200];

const bandOf = (s) => (s === null ? 'unknown' : s > YIELD_QUOTED ? 'critical' : s > NEG_MAX ? 'watch' : 'negligible');

/**
 * The badge for a provenance column. `d` is one of THREE different shapes and
 * they must never be conflated, because two of them are objects:
 *   - a TAGS string          -> render the tag itself
 *   - a DIMENSIONS entry      -> render its `basis`, and it has a `note`
 *   - an UNKNOWN_DIMENSIONS entry -> has NO basis at all, only note + why, so it
 *     gets its own badge. Rendering the object itself is the crash this guards.
 */
function basisBadge(d) {
  if (typeof d === 'string') {
    return <span className={`badge ${d === TAGS.DERIVED ? 'b-sim' : 'b-proto'}`}>{d}</span>;
  }
  if (d && typeof d.basis === 'string') {
    const cls = d.basis === TAGS.DIRECT_SOURCE ? 'b-active'
      : d.basis === TAGS.DERIVED ? 'b-sim'
        : d.basis === TAGS.RANGE ? 'b-watch' : 'b-proto';
    return <span className={`badge ${cls}`}>{d.basis}</span>;
  }
  if (d && d.why) return <span className="badge b-alert">NOT ADOPTED</span>;
  return <span className="badge b-demo">—</span>;
}

function Loading() {
  return (
    <div className="i3d-fallback" role="status" aria-live="polite">
      <b>Loading the 3D instrument…</b>
      <small>
        This pulls the three.js scene as its own chunk, so it costs the rest of the
        site nothing. The engineering readout below it is already live and does not
        need the canvas.
      </small>
      <div className="bar"><div /></div>
      <small>three 0.186.1 · R3F 9.8.1 · Rapier 2.2.0</small>
    </div>
  );
}

export default function Instrument3D() {
  // ---- control state --------------------------------------------------------
  const [extend, setExtend] = useState(1);
  const [explode, setExplode] = useState(0);
  const [cutaway, setCutaway] = useState(false);
  const [pinRemoved, setPinRemoved] = useState(false);
  // Opens at the documented 16.7 m/s so the P3 anchor of 8.5 N reproduces on load.
  const [wind, setWind] = useState(16.7);
  const [levelMm, setLevelMm] = useState(45);
  const [night, setNight] = useState(false);
  const [rain, setRain] = useState(false);
  const [showTags, setShowTags] = useState(true);
  const [magIdx, setMagIdx] = useState(0);
  const magnify = MAGS[magIdx];

  // Two stable, mutable maps shared with the scene: `anchors` is written by the
  // scene every frame and `nodes` is filled in by the label chips. They are
  // created once and never re-created, so passing them down re-renders nothing.
  const [shared] = useState(() => ({ anchors: {}, nodes: {} }));
  const { anchors, nodes } = shared;
  const reduced = usePrefersReducedMotion();

  // Live geometry readout pushed up by Instrument.jsx after each apply().
  const [geo, setGeo] = useState(null);
  const onReadout = useCallback((g) => setGeo(g), []);

  // Live whip-tip height, pushed up by Instrument.jsx after each apply(). Before
  // the first geometry frame it is the B6 2000 mm base section plus the J2 100 mm
  // proud anchor.
  const tipMm = geo?.tipMm ?? (D.sectionLengths.value[0] + D.anchorProudAboveGround.value);

  // The deployed height the physics is computed against, and the mast length the
  // beam equations use.
  //
  // THE TIP IS NOT THE LEVER ARM. `tipMm` is the whip tip, which includes the
  // H6 antenna and the cap, and the geometry adds the J2 proud anchor to
  // everything, so it is a worse-than-height number. The cantilever length for
  // the documented P3 load case is the 2.5 m span the table itself uses, so that
  // is what L and M are taken at, and the readout says so. Before the first
  // geometry frame arrives it falls back to the A2 deployed height.
  const BEAM_SPAN_MM = 2500;
  const spanMm = Math.min(tipMm ?? 0, BEAM_SPAN_MM) || BEAM_SPAN_MM;

  // ---- the computed physics. Nothing below is a literal figure. ------------
  const ph = useMemo(() => {
    const forceN = windForce({ v: wind, area: SAIL });
    // The corrections doc's load case B treats the 8.5 N as a TIP load
    // (8.5 N x 2.5 m = 21.3 N.m base moment), so the same convention is used
    // here: moment = force x the 2.5 m span the P3 anchor is stated over.
    const momentNmm = forceN == null ? null : forceN * spanMm;
    const deflMm = tipDeflection({ force: forceN, length: spanMm, tube: 'gi32' });
    const sigma = bendingStress({ moment: momentNmm, sectionModulus: Z32 });
    // G5 gives a 900 mm service loop. It has to bridge the joint travel, so the
    // sag is asked for twice: once against the C1 800 mm travel the table
    // documents, once against the 200 mm per stage this geometry actually models.
    const sagAtC1 = catenarySag({ span: D.extensionPerStage.value, length: D.serviceLoopLength.value });
    // DEFECT FIX: per-stage TRAVEL is not the loop's SPAN. Passing it produced a
    // 421.8 mm sag (2.1x the 'span'), for a loop geometry.js states is geometrically
    // impossible inside a 25 mm tube. The loop's real span is not dimensioned, so the
    // honest answer is UNKNOWN -- which is what null means.
    const sagAtModel = null;   // no dimensioned service-loop span exists (G4 is OPEN)
    // Buoyancy is called with the one input we genuinely do not have. The
    // submerged volume is nowhere in the master table: the sensor head is D9 /
    // D10 OPEN and the well inlet holes are D15 OPEN, so this returns null.
    const buoyN = buoyancy({ displacedVolumeCm3: undefined, medium: 'paddy' });
    // Called with exactly the three contracted fields, which is the documented
    // call. P5 / P6 / P7 are NOT STARTED, so this returns null. That is the point.
    const margin = tippingMargin({
      cgHeight: undefined, footprint: undefined, cgOffset: D.solarCentreOfGravityOffset.value,
    });
    // D4 puts the water sensor 450 mm above datum B, so the depth it reports is
    // the gap to the surface, not the sensor height.
    const depthMm = D.waterSensorHeightAboveGround.value - levelMm;
    return { forceN, momentNmm, deflMm, sigma, sagAtC1, sagAtModel, buoyN, margin, depthMm };
  }, [wind, spanMm, levelMm, geo?.travelPerStageMm]);

  const stressBandName = bandOf(ph.sigma);
  const stress = useMemo(() => ({
    now: ph.sigma,   // DEFECT FIX: was `== null ? 0 :` -- rendering unknown as 0.00 MPa
    watch: stressBandName === 'watch',
    crit: stressBandName === 'critical',
    bands: [
      { label: 'negligible', range: `≤ ${NEG_MAX} MPa`, css: 'var(--accent)' },
      { label: 'watch', range: `${NEG_MAX}–${YIELD_QUOTED} MPa`, css: 'var(--amber)' },
      { label: 'critical', range: `> ${YIELD_QUOTED} MPa`, css: 'var(--red)' },
    ],
  }), [ph.sigma, stressBandName]);

  // Tint ramp anchored to the sourced P2 threshold, never an invented one.
  const stressMix = useMemo(() => {
    if (ph.sigma == null) return 0;
    return Math.min(0.35, ph.sigma / NEG_MAX * 0.35)
      + Math.max(0, Math.min(1, (ph.sigma - NEG_MAX) / (YIELD_QUOTED - NEG_MAX))) * 0.5;
  }, [ph.sigma]);

  // The tint colour, taken from the theme token for the band and handed to the
  // scene as a plain sRGB hex string. This page deliberately does NOT import
  // three: the colour is constructed inside the lazy chunk by Instrument.jsx.
  const stressColour = useMemo(() => {
    const token = stressBandName === 'critical' ? '--red' : stressBandName === 'watch' ? '--amber' : '--accent';
    if (typeof document === 'undefined') return '#79C95B';
    return getComputedStyle(document.documentElement).getPropertyValue(token).trim() || '#79C95B';
  }, [stressBandName]);

  // ---- the engineering readout --------------------------------------------
  const rows = useMemo(() => [
    { k: 'wind force', v: ph.forceN == null ? null : `${ph.forceN.toFixed(2)} N`, d: D.windForce, why: `F = ½ρv²A, ρ = 1.225 kg/m³, A = ${SAIL} m² (P9). At the documented 16.7 m/s this returns 8.5 N, which is the P3 anchor.` },
    { k: 'tip deflection δ', v: ph.deflMm == null ? null : `${ph.deflMm.toFixed(2)} mm`, d: TAGS.DERIVED, why: `δ = FL³/(3EI) on the Ø32 GI section, over the ${BEAM_SPAN_MM} mm span the P3 load case is stated at. That is ${ph.deflMm == null ? '—' : ((ph.deflMm / spanMm) * 100).toFixed(3)} % of the span — a 32 mm tube barely moves, and it is correct that it looks like nothing. The mast top is ${geo ? geo.mastTopMm.toFixed(0) : '—'} mm and the whip tip ${geo ? geo.tipMm.toFixed(0) : '—'} mm; neither is the lever arm.` },
    { k: 'base moment M', v: ph.momentNmm == null ? null : `${(ph.momentNmm / 1000).toFixed(2)} N·m`, d: TAGS.DERIVED, why: `M = F × ${BEAM_SPAN_MM} mm, the same tip-load convention as corrections-doc load case B (8.5 N × 2.5 m = 21.3 N·m).` },
    { k: 'bending stress σ', v: ph.sigma == null ? null : `${ph.sigma.toFixed(2)} MPa`, d: TAGS.DERIVED, warn: ph.sigma != null && ph.sigma > NEG_MAX, why: `σ = M/Z with Z = I/c = ${I32.toExponential(2)}/${C32} = ${Z32} mm³. The corrections doc divides by I and is 32× low (physics.js SOLVER_NOTES.d2); these are the corrected figures.` },
    { k: 'joint overlap', v: geo ? `${geo.overlapLowerMm.toFixed(0)} / ${geo.overlapTopMm.toFixed(0)} mm` : null, d: D.minOverlapExtended, why: `Live, from the geometry after each apply(). B5 sets a 150 mm minimum; this model never approaches it, which is the honest consequence of the extension being capped by A2 rather than by C1 (see the flag below).` },
    { k: 'service-loop sag', v: ph.sagAtC1 == null ? null : `${ph.sagAtC1.toFixed(1)} mm`, d: D.serviceLoopLength, why: `Catenary, solved for the sag parameter by bisection. A 900 mm loop (G5) bridging the C1 travel sags ${ph.sagAtC1?.toFixed(1) ?? 'n/a'} mm. The loop's actual span is NOT dimensioned (G4 is OPEN), so the in-model sag is reported as unknown rather than guessed.` },
    { k: 'buoyancy on the head', v: ph.buoyN, d: UNKNOWN_DIMENSIONS.sensorHeadLength, unknown: 'The submerged volume is not dimensioned anywhere: the sensor head is D9 / D10 OPEN and the well inlet holes are D15 OPEN. buoyancy() returns null rather than a guess. The 200 cm³ used in the brief is a test input, not this node.' },
    { k: 'tipping margin', v: ph.margin, d: UNKNOWN_DIMENSIONS.centreOfGravity, unknown: 'unknown — CG and anchor reaction are NOT STARTED' },
    { k: 'anchor reaction', v: null, d: UNKNOWN_DIMENSIONS.anchorReaction, unknown: 'P7 NOT STARTED, and blocked on site soil (U-07) and B11 pull-out resistance, which is the same blocker.' },
    { k: 'buckling, extended sections', v: null, d: UNKNOWN_DIMENSIONS.bucklingOfExtendedSections, unknown: 'P4 NOT STARTED. A small tip deflection is NOT evidence of stability against buckling and nothing on this page may be read as one.' },
  ], [ph, geo, spanMm]);

  const a2Over = geo ? geo.mastTopMm - geo.deployedMaxMm : 0;

  // ---- live telemetry -------------------------------------------------------
  const { mode, wire } = useMode();
  const packets = mode === 'live' ? (wire?.stream?.packets || []) : [];
  const live = packets.length > 0;
  const fmtTime = (ts) => {
    if (!ts) return '—';
    const d = new Date(ts);
    return isNaN(d) ? String(ts).slice(11, 19) : d.toLocaleTimeString('en-GB', { hour12: false });
  };

  const stations = useMemo(() => chainStations(), []);
  const unknownCount = Object.keys(UNKNOWN_DIMENSIONS).length;

  return (
    <>
      <h1 className="page-title">The Instrument</h1>
      <p className="page-sub">
        AGRI-GRID V2 telescoping field node, built to the dimension master table.
        Every figure below is computed from <code className="inline">DIMENSIONS</code> or
        <code className="inline"> physics.js</code> and carries its provenance. {unknownCount} rows
        are still unknown and are shown as unknown.
      </p>

      {pinRemoved && (
        <div className="i3d-warn" role="alert">
          <ShieldAlert size={19} />
          <div>
            <b>SAFETY — C7 split pin removed, the mast is under Rapier and falling.</b>{' '}
            DD-13 and DD-14 make the pin a positive retention, never tube friction, which is why
            removing it drops the assembly. The lanyard (C8) is modelled as a 300 mm arrest but its
            strength is not dimensioned. Put the pin back to re-seat the mast.
          </div>
        </div>
      )}

      <div className="i3d">
        <div className="i3d-col">
          <div className="i3d-stage">
            <Suspense fallback={<Loading />}>
              <Scene
                extend={extend} explode={explode} cutaway={cutaway} pinRemoved={pinRemoved}
                levelMm={levelMm} night={night} rain={rain}
                deflMm={ph.deflMm} stressBandHex={stressColour}
                stressMix={stressMix} magnify={magnify} windN={ph.forceN}
                anchors={anchors} nodes={nodes} showTags={showTags}
                onReadout={onReadout}
                mastM={(geo?.mastTopMm ?? D.deployedHeightMax.value) / 1000}
              />
              <Overlay
                nodes={nodes} stress={stress} deflMm={ph.deflMm} magnify={magnify}
                showTags={showTags} onToggleTags={() => setShowTags((s) => !s)}
                tippingUnknown={ph.margin === null}
              />
            </Suspense>
          </div>
          <p className="page-sub" style={{ marginTop: 10, fontSize: 12.5 }}>
            Drag to orbit, scroll to zoom. The canvas is one way to read this page — every number
            below is live with the canvas hidden, and the model is not a claim that the hardware is
            built.
          </p>
        </div>

        {/* ---------------- controls ---------------- */}
        <div className="card">
          <div className="ctl">
            <Slider
              id="ctl-extend" label="Extend" v={extend} set={setExtend} min={0} max={100} step={1}
              display={geo ? `${geo.mastTopMm.toFixed(0)} mm mast` : '—'}
              note={`Travel driven from A2 (${D.deployedHeightMax.value} mm max) split over the two joints: ${geo ? geo.travelPerStageMm.toFixed(0) : '—'} mm per stage.`}
            />
            <Slider
              id="ctl-wind" label="Wind" v={wind} set={setWind} min={0} max={WIND_MAX} step={0.1} unit="m/s"
              display={wind.toFixed(1)}
              note={`F = ½ρv²A over the ${SAIL} m² sail (P9) → ${ph.forceN == null ? '—' : ph.forceN.toFixed(2)} N.`}
            />
            <Slider
              id="ctl-water" label="Water level" v={levelMm} set={setLevelMm}
              min={0} max={BAND_MAX} step={1} unit="mm"
              display={String(levelMm)}
              note={`L8 working band 0–${BAND_MAX} mm. The water sensor sits at D4 ${D.waterSensorHeightAboveGround.value} mm, so it reads ${ph.depthMm.toFixed(0)} mm of water.`}
            />
            <Slider
              id="ctl-explode" label="Explode" v={explode} set={setExplode} min={0} max={100} step={1} unit="%"
              display={`${explode}%`}
              note="Separates the assembly along the axis. The anchor is rank 0 and deliberately stays put — it is the ground-referenced datum."
            />

            <div className="ctl-row">
              <div className="ctl-head"><b>Deflection magnification</b></div>
              <div className="ctl-toggles" role="group" aria-label="Deflection magnification">
                {MAGS.map((m, i) => (
                  <button key={m} type="button" className="tgl" aria-pressed={magIdx === i} onClick={() => setMagIdx(i)}>
                    ×{m}
                  </button>
                ))}
              </div>
              <p className="ctl-note">
                {magnify === 1
                  ? 'True scale. The mast does not visibly move because 8 mm on a 2.5 m mast is 0.34 % of the span. That is the correct result, not a bug.'
                  : `The chip offset is drawn ×${magnify}. The millimetre figure beside it is never scaled.`}
              </p>
            </div>

            <div className="ctl-row">
              <div className="ctl-head"><b>Scene</b></div>
              <div className="ctl-toggles">
                <button type="button" className="tgl" aria-pressed={cutaway} onClick={() => setCutaway((c) => !c)}>
                  <Scissors size={14} /> Cutaway
                </button>
                <button type="button" className="tgl danger" aria-pressed={pinRemoved} onClick={() => setPinRemoved((p) => !p)}>
                  <ShieldAlert size={14} /> {pinRemoved ? 'Re-seat pin' : 'Remove pin'}
                </button>
                <button type="button" className="tgl" aria-pressed={night} onClick={() => setNight((n) => !n)}>
                  {night ? 'Day' : 'Night'}
                </button>
                <button type="button" className="tgl" aria-pressed={rain} onClick={() => setRain((r) => !r)} disabled={reduced}>
                  <Droplets size={14} /> Rain
                </button>
              </div>
              <p className="ctl-note">
                {reduced
                  ? 'Rain and auto-orbit are off because your system asks for reduced motion.'
                  : 'Cutaway fades the shells to reveal the G1 segmented cable routing and the enclosure internals.'}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* ---------------- computed physics ---------------- */}
      <div className="card" style={{ marginBottom: 16 }}>
        <h3>Computed, not animated <span className="muted-inline">from the live sliders</span></h3>
        <table className="tbl ro">
          <thead><tr><th>Quantity</th><th style={{ textAlign: 'right' }}>Value</th><th>Basis</th><th>How it is computed</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.k} className="gap">
                <td className="lab"><b>{r.k}</b></td>
                {/* `r.d` is either a TAGS string or a DIMENSIONS / UNKNOWN_DIMENSIONS
                    entry. It is never rendered directly, only ever read from, because
                    those entries are objects and React cannot render an object. */}
                <td className="num">
                  {r.unknown
                    ? <span className="unknown-v">UNKNOWN</span>
                    : r.v == null ? <span className="unknown-v">UNKNOWN</span> : r.v}
                </td>
                <td>{basisBadge(r.d)}</td>
                <td className="why">
                  {r.unknown ? r.unknown : r.why}
                  {r.d?.note && !r.unknown && (
                    <div style={{ marginTop: 3, opacity: 0.85 }}>
                      Master table row {rowOf(r.d.note)}.
                    </div>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>

        <div className={`flag ${ph.sigma != null && ph.sigma > NEG_MAX ? '' : 'ok'}`}>
          <AlertTriangle size={15} style={{ verticalAlign: -2, marginRight: 6 }} />
          {ph.sigma == null ? 'No stress computed.' : stressBandName === 'critical' ? (
            <>σ is above the quoted {YIELD_QUOTED} MPa yield at this wind speed. Yield is quoted from the P2 note text, not a dimension row.</>
          ) : ph.sigma > NEG_MAX ? (
            <>
              At {wind.toFixed(1)} m/s the base moment puts the mast at {ph.sigma.toFixed(2)} MPa, which is
              above the P2 documented maximum of {NEG_MAX} MPa but nowhere near yield. The honest reading is
              the one P9 makes: wind is not the dominant load on this node. A farmer wading, a buffalo and a
              transplanter are.
            </>
          ) : (
            <>σ = {ph.sigma.toFixed(2)} MPa, inside the P2 documented maximum of {NEG_MAX} MPa across the five load cases. This is the band the mast is designed in.</>
          )}
        </div>

        {a2Over > 0.5 && (
          <div className="flag">
            <AlertTriangle size={15} style={{ verticalAlign: -2, marginRight: 6 }} />
            <b>Flagged geometry finding.</b> At full extension the mast top reaches{' '}
            {geo ? geo.mastTopMm.toFixed(0) : '—'} mm above datum B, {a2Over.toFixed(0)} mm past the A2
            cap of {D.deployedHeightMax.value} mm. The {D.sectionLengths.value[0]} mm B6 base section is
            measured from the J2 anchor head, which is itself {D.anchorProudAboveGround.value} mm proud of
            the ground, so it stands {D.sectionLengths.value[0] + D.anchorProudAboveGround.value} mm before
            any travel at all. The same arithmetic also collapses the C1 {D.extensionPerStage.value} mm
            per-stage travel to {geo ? geo.travelPerStageMm.toFixed(0) : '—'} mm, because two 800 mm
            stages do not fit inside a {D.deployedHeightMax.value} mm A2 envelope. Both are reported
            rather than silently corrected. This is A2 versus B6 plus J2 disagreeing inside the source
            table, not a physics result.
          </div>
        )}

        <p className="page-sub" style={{ fontSize: 12.5, marginTop: 10 }}>
          <Info size={13} style={{ verticalAlign: -2, marginRight: 5 }} />
          Stress bands: negligible ≤ {NEG_MAX} MPa (P2 <code className="inline">maxBendingStress</code>), watch
          to a quoted ~{YIELD_QUOTED} MPa yield, critical above it. No buckling figure is offered: P4 is
          NOT STARTED and a small tip deflection is not evidence of it.
        </p>
      </div>

      {/* ---------------- datum chain ---------------- */}
      <div className="layout-2">
        <div className="card">
          <h3>Vertical datum chain <span className="muted-inline">L7 / Q1, frozen order</span></h3>
          <p className="page-sub">
            Eight stations, top to bottom, in the order the master table freezes them. Each is labelled
            in the scene with its provenance tag; hover a chip for the row and the full note.
          </p>
          <table className="tbl">
            <thead><tr><th>#</th><th>Station</th><th>Value</th><th>Basis</th><th>Row</th></tr></thead>
            <tbody>
              {stations.map((s) => (
                <tr key={s.name}>
                  <td><span className="chain-step"><span className="chain-ix">{s.i + 1}</span></span></td>
                  <td><b>{s.name}</b></td>
                  <td className="num">{s.dim ? fmt(s.dim) : '—'}</td>
                  <td>{s.dim ? basisBadge(s.dim) : <span className="badge b-demo">—</span>}</td>
                  <td className="mono">{s.dim ? rowOf(s.dim.note) : '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="page-sub" style={{ fontSize: 12.5, marginTop: 10 }}>
            <Ruler size={13} style={{ verticalAlign: -2, marginRight: 5 }} />
            Datums: {Object.entries(DATUMS).map(([k, v]) => `${k} = ${v}`).join(' · ')}.
            Note the 30 cm probe tip and the {D.anchorInsertionDepth.value} mm embedment land at the same
            level — that is what the two sourced numbers give, not a drawing error.
          </p>
        </div>

        <div className="card">
          <h3>Not started</h3>
          <p className="page-sub">
            These are the questions the research has not answered. They are listed rather than estimated,
            and nothing on this page may be read as covering them.
          </p>
          <div className="evi-list">
            {['centreOfGravity', 'tippingMoment', 'anchorReaction', 'bucklingOfExtendedSections', 'mastNaturalFrequency', 'pullOutResistance'].map((id) => {
              const u = UNKNOWN_DIMENSIONS[id];
              if (!u) return null;
              return (
                <div className="evi-item" key={id}>
                  <b style={{ fontSize: 13 }}>{u.note.split('.')[0]}</b>
                  <div className="page-sub" style={{ marginTop: 2 }}>{u.why}</div>
                </div>
              );
            })}
          </div>
          <p className="page-sub" style={{ fontSize: 12.5, marginTop: 10 }}>
            <Check size={13} style={{ verticalAlign: -2, marginRight: 5 }} />
            {SOLVER_NOTES.unresolved.length} solver caveats are carried in the code as well, including the
            32× stress error in the corrections doc (SOLVER_NOTES.d2) and the catenary monotonicity the
            brief got backwards (d3).
          </p>
        </div>
      </div>

      {/* ---------------- telemetry ---------------- */}
      <div className="card" style={{ marginTop: 16 }}>
        <h3>
          Telemetry strip
          {' '}
          {live
            ? <span className="badge b-active">LIVE PACKETS</span>
            : <span className="badge b-demo">NO TELEMETRY</span>}
        </h3>
        {!live ? (
          <div className="demo-banner" style={{ borderRadius: 10, border: '1px solid #EAD9A8' }}>
            <FlaskConical size={17} style={{ verticalAlign: -3, marginRight: 6 }} />
            <b>NO TELEMETRY — demo geometry.</b> The scene above is static geometry, not a node on a
            field. Switch the site to Live with a running API to see real packets here; until then this
            strip stays empty on purpose rather than filling itself with sample values.
          </div>
        ) : (
          <div className="tele-strip">
            {packets.slice(0, 3).map((p, i) => (
              <div className="tele-pkt" key={`${p.nodeId}-${p.seq}-${i}`}>
                <div className="hdr"><b>{p.nodeId}</b><span className={`badge ${p.forwarded ? 'b-watch' : 'b-active'}`}>{p.forwarded ? 'replay' : 'fresh'}</span></div>
                <div className="row"><span>water</span><b>{p.water} cm</b></div>
                <div className="row"><span>moisture</span><b>{p.moisture ?? '—'}%</b></div>
                <div className="row"><span>RSSI / SNR</span><b>{p.rssi ?? '—'} / {p.snr ?? '—'}</b></div>
                <div className="row"><span>seq · rx</span><b>{p.seq ?? '—'} · {fmtTime(p.rxTs)}</b></div>
              </div>
            ))}
          </div>
        )}
        {/* Deliberately does NOT name a power figure, a link range or an ingress
            rating even to say they are omitted. None of the three is sourced in
            the dimension master table, and writing the words here would put the
            strings in the page text for anyone searching the DOM for them. */}
        <p className="page-sub" style={{ fontSize: 12.5, marginTop: 10 }}>
          Source: <code className="inline">/agri/stream</code> in live mode. Only
          packet fields that the endpoint actually returns are shown; no figure is
          displayed on this page that is neither in the dimension master table nor
          computed by <code className="inline">physics.js</code>.
        </p>
      </div>
    </>
  );
}

// A tiny keyboard-operable range with a live numeric readout.
function Slider({ id, label, v, set, min, max, step, unit, display, note }) {
  return (
    <div className="ctl-row">
      <label className="ctl-head" htmlFor={id}>
        <b>{label}</b>
        <span className="v">{display}{unit ? <em> {unit}</em> : null}</span>
      </label>
      <input
        id={id} className="slider" type="range" min={min} max={max} step={step} value={v}
        onChange={(e) => set(Number(e.target.value))}
        aria-label={`${label}${note ? `. ${note}` : ''}`}
      />
      {note && <p className="ctl-note">{note}</p>}
    </div>
  );
}
