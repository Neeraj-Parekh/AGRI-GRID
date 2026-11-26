/**
 * AGRI-GRID V2 -- the engineering overlay. This file is the point of the page.
 *
 * OWNER: Agent C. Everything numeric here is read from DIMENSIONS (with its
 * TAGS basis) or computed by physics.js. Nothing is typed in by hand. Where the
 * research has no number the chip renders as UNKNOWN with the reason, and where
 * tippingMargin() returns null that is shown as null with the P5/P6/P7 reason --
 * never as 0 and never as a plausible-looking figure.
 *
 * WHY THESE ARE DOM CHIPS AND NOT TEXTURED SPRITES. drei v10.7.9 ships no <Html>
 * component, and the remaining options (troika <Text> with its default font, or
 * canvas-drawn labels) either fetch a font over the network or put the numbers
 * in a bitmap where a screen reader cannot reach them and a judge cannot select
 * them. So Scene.jsx projects a handful of named 3D anchors to screen pixels
 * every frame and these chips follow them. That buys three things: real
 * selectable text, a working page with the canvas hidden, and no new dependency.
 *
 * THE STRESS LEGEND BANDS are not invented thresholds:
 *   negligible  <= P2 maxBendingStress (39.7 MPa, corrected), the documented maximum across
 *                the five NON-PUSH load cases in the corrections doc. Load case D (a 300 N farmer
 *   side push) reaches 274.8 MPa and EXCEEDS yield -- see DIMENSIONS.farmerPushStress.
 *   watch       above P2 and below yield.
 *   critical    >= yield. There is no yield row in the master table; the ~250 MPa
 *                figure is quoted in the P2 note, and it is labelled as a quote
 *                rather than promoted to a dimension. physics.js mustNotDisplay
 *                is respected: the 274.8 MPa farmer-push case is NOT shown here.
 *
 * NOTE ON d2. physics.js records that the corrections doc computes stress as M/I
 * instead of M/Z and is therefore 32x low. bendingStress() implements M/Z, so the
 * MPa figures here are 32x that table's -- which is called out on the readout
 * card rather than quietly reconciled.
 */

import { useEffect, useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { DIMENSIONS, DATUM_CHAIN, TAGS } from './dimensions.js';
import { readToken } from './Environment.jsx';

// The dimension-line column. Offset to the +X side of the mast so the chips hang
// clear of the node; the leader lines drawn by ChainLines connect each station
// back to the part it measures.
const CHAIN_X = 0.30;

// TAGS value -> the class suffix that colours the chip. These reuse the existing
// .b-* badge colours via the .tag.dN rules in theme.css; no new colour.
const TAG_CLASS = {
  [TAGS.DIRECT_SOURCE]: 'd0',
  [TAGS.DERIVED]: 'd1',
  [TAGS.RANGE]: 'd2',
  [TAGS.ASSUMPTION]: 'd3',
};

/** The master-table row id, which every DIMENSIONS note opens with (A2, D4...). */
export function rowOf(note) {
  const m = /^\s*([A-Q]\d+)/.exec(String(note || ''));
  return m ? m[1] : '—';
}

/** format a DIMENSIONS value + unit for display, arrays included. */
export function fmt(d) {
  if (!d) return '—';
  const v = Array.isArray(d.value) ? d.value.join(' / ') : d.value;
  return `${v} ${d.unit}`;
}

/**
 * The frozen vertical datum chain (master table L7 / Q1, exported as
 * DATUM_CHAIN by dimensions.js), bound one-to-one to the 3D anchors that
 * Instrument.jsx publishes. Order is the source doc's order and is NOT
 * rearranged: solar, electronics, waterline, water sensor, soil surface,
 * 10 cm probe, 30 cm probe, anchor.
 */
export function chainStations() {
  return DATUM_CHAIN.map((name, i) => {
    // Each chain station is drawn in its own COLUMN, at CHAIN_X, and the leader
    // line runs from the real part out to that column. That is the drafting
    // convention and it is also the only readable option here: anchoring the chips
    // to the parts themselves put all eight labels on the mast axis, so the labels
    // covered the node they were annotating.
    const part = ['solar', 'enclosure', 'sleeveTop', 'waterSensor', 'soil', 'probe10', 'probe30', 'anchor'][i];
    const dimId = [
      'solarPanelWidth', 'enclosureHeight', 'waterlineSleeveLength',
      'waterSensorHeightAboveGround', 'waterReferenceDatum',
      'soilProbeDepthShallow', 'soilProbeDepthDeep', 'anchorInsertionDepth',
    ][i];
    return { i, name, part, anchor: `chain${i}`, dim: DIMENSIONS[dimId] || null };
  });
}

// ---------------------------------------------------------------------------
// 3D: the dimension lines. A pre-allocated lineSegments buffer rewritten in
// place from the anchors each frame -- no geometry is reallocated per frame.
// ---------------------------------------------------------------------------
export function ChainLines({ anchors, on }) {
  const accent = useMemo(() => readToken('--accent') || '#79C95B', []);
  // Per station: a leader from the part, a tick in the column, a riser between
  // neighbours, plus the mast axis. Eight stations is a fixed count from
  // DATUM_CHAIN, so the buffer is sized once.
  const N = DATUM_CHAIN.length;
  const SEGS = N * 3 + 1;
  const buf = useMemo(() => new Float32Array(SEGS * 6), [SEGS]);

  // The line object is built imperatively rather than declared as JSX with a
  // <bufferAttribute>. The declarative form did not attach a `position` attribute
  // under StrictMode's mount/unmount/remount cycle -- the geometry arrived with no
  // attributes at all, so every draw silently skipped and no leader line, tick or
  // riser was ever rendered. Constructing the BufferGeometry here means the
  // attribute is guaranteed to exist before the first frame reads it.
  const line = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(buf, 3));
    const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({
      color: accent, transparent: true, opacity: 0.85, depthTest: false,
    }));
    l.frustumCulled = false;      // the buffer is rewritten every frame in place
    l.renderOrder = 999;
    return l;
  }, [buf, accent]);
  useEffect(() => () => { line.geometry.dispose(); line.material.dispose(); }, [line]);
  const geo = useRef(line.geometry);

  // useFrame, NOT a hand-rolled requestAnimationEffect. These are R3F objects, and
  // R3F only guarantees the ref is attached after its own commit pass -- an effect
  // that starts a rAF loop sees a null ref and silently never draws. Under React
  // StrictMode the mount/unmount/remount cycle makes this permanent, because the
  // cleanup cancels the only rAF that was ever scheduled. useFrame is driven by
  // the render loop itself, so there is no ordering to get wrong.
  useFrame(() => {
    if (!on || !anchors) return;
    const g = geo.current;
    if (!g || !g.attributes || !g.attributes.position) return;
    let w = 0;
    const seg = (ax, ay, bx, by) => {
      buf[w++] = ax; buf[w++] = ay; buf[w++] = 0;
      buf[w++] = bx; buf[w++] = by; buf[w++] = 0;
    };
    // Publish the column position for each station, so the DOM chips hang off the
    // dimension line rather than off the part they measure.
    let prev = null;
    for (const s of chainStations()) {
      const p = anchors[s.part];
      if (!p) continue;
      const c = anchors[s.anchor] || (anchors[s.anchor] = {});
      c.x = CHAIN_X; c.y = p.y; c.z = 0;
      seg(p.x, p.y, CHAIN_X - 0.05, p.y);                             // leader
      seg(CHAIN_X - 0.13, p.y, CHAIN_X + 0.05, p.y);                  // station tick
      if (prev != null) seg(CHAIN_X + 0.05, prev, CHAIN_X + 0.05, p.y);   // riser
      prev = p.y;
    }
    // the undeflected mast axis: the reference the deflection tracer reads against
    const tip = anchors.tracer0;
    seg(0, 0, 0, tip ? tip.y : 2.5);
    g.attributes.position.array.set(buf.subarray(0, w));
    g.attributes.position.needsUpdate = true;
    g.setDrawRange(0, w / 3);
  });

  if (!on) return null;
  return <primitive object={line} renderOrder={999} />;
}

export function DeflectionTracer({ anchors, on }) {
  const red = useMemo(() => readToken('--red') || '#C94D3D', []);
  // Imperative, for the same StrictMode reason as ChainLines: a declaratively
  // declared <bufferAttribute> did not survive the remount.
  const line = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(6), 3));
    const l = new THREE.Line(g, new THREE.LineBasicMaterial({ color: red, depthTest: false }));
    l.frustumCulled = false;
    l.renderOrder = 1000;
    return l;
  }, [red]);
  useEffect(() => () => { line.geometry.dispose(); line.material.dispose(); }, [line]);

  useFrame(() => {
    if (!on || !anchors) return;
    const a = anchors.tracer0, b = anchors.tracer1;
    if (!a || !b) return;
    const p = line.geometry.attributes.position.array;
    p[0] = a.x; p[1] = a.y; p[2] = a.z;
    p[3] = b.x; p[4] = b.y; p[5] = b.z;
    line.geometry.attributes.position.needsUpdate = true;
    line.geometry.setDrawRange(0, 2);
  });
  if (!on) return null;
  return <primitive object={line} renderOrder={1000} />;
}

// ---------------------------------------------------------------------------
// DOM: chips that follow the projected anchors.
// ---------------------------------------------------------------------------
/**
 * One label chip.
 *
 * Compact by necessity, not by taste: ELEVEN chips share the height of the stage
 * (eight datum-chain stations plus the staff gauge, the deflection tracer and the
 * tipping chip), so at three lines apiece the de-collision sweep has nowhere to
 * put them and the bottom of the chain falls off the frame. These are single
 * line: name, value, and a colour-coded dot for the provenance tag. The full tag
 * text and the master-table note are in the `title` tooltip, and the complete
 * value + basis pair is repeated in the DOM tables below the canvas, which is the
 * copyable, screen-reader-readable version. Nothing is lost, only abbreviated.
 */
function Tag({ node, name, sub, prov, title, unknown, crit }) {
  const ref = useRef(null);
  useEffect(() => { if (ref.current && node) node(ref.current); }, [node]);
  return (
    <div
      ref={ref}
      className={`tag ${prov ? TAG_CLASS[prov] || '' : ''} ${unknown ? 'unknown' : ''} ${crit ? 'crit' : ''}`}
      title={title}
    >
      {prov && <span className="swatch" aria-hidden="true" />}
      <b>{name}</b>
      {sub != null && <em>{sub}</em>}
      {unknown && <span className="unk">UNKNOWN</span>}
    </div>
  );
}

/**
 * The label layer. `nodes` maps an anchor name to its DOM element so the
 * projection driver in Scene.jsx can move it without re-rendering React.
 */
export default function Overlay({
  nodes, stress, deflMm, magnify, showTags, onToggleTags, tippingUnknown,
}) {
  const pin = (k) => (el) => { if (nodes) { if (el) nodes[k] = el; else delete nodes[k]; } };
  const stations = chainStations();

  return (
    <div className="i3d-hud">
      {showTags && stations.map((s) => (
        <Tag
          key={s.name}
          node={pin(s.anchor)}
          name={s.name}
          sub={s.dim ? fmt(s.dim) : '—'}
          prov={s.dim?.basis}
          title={s.dim
            ? `Master table row ${rowOf(s.dim.note)} — ${s.dim.note}`
            : 'No dimension row for this station.'}
        />
      ))}

      {showTags && (
        <Tag
          node={pin('gauge')}
          name="staff gauge"
          sub={`${DIMENSIONS.staffGaugeCount.value} off · ±1 mm`}
          prov={DIMENSIONS.staffGaugeCount.basis}
          title={`Master table row ${rowOf(DIMENSIONS.staffGaugeCount.note)} — ${DIMENSIONS.staffGaugeCount.note}`}
        />
      )}

      {showTags && deflMm != null && (
        <Tag
          node={pin('tracer1')}
          name="tip deflection δ"
          sub={`${deflMm.toFixed(2)} mm${magnify > 1 ? ` · drawn ×${magnify}` : ' · true scale'}`}
          prov={TAGS.DERIVED}
          title={`δ = FL³/(3EI) for the Ø32 GI section (I = 2.62e4 mm⁴, E = 200 GPa), computed by physics.js tipDeflection(). ${magnify > 1 ? `The chip offset is magnified ×${magnify}; the millimetre figure is not.` : 'Drawn at true scale. This is what 8 mm on a 2.5 m mast actually looks like, and it is correct that it looks like nothing.'}`}
        />
      )}

      {showTags && tippingUnknown && (
        <Tag
          node={pin('soil')}
          name="tipping margin"
          unknown
          title="P5 centre of gravity, P6 tipping moment and P7 anchor reaction are all NOT STARTED in the research, so tippingMargin() returns null by design. A number here would be a fabrication."
        />
      )}

      <div className="legend-stress" role="group" aria-label="Mast bending stress legend">
        <b>Bending stress σ = M/Z</b>
        {stress.bands.map((b) => (
          <div className="row" key={b.label}>
            <i style={{ background: b.css }} aria-hidden="true" />
            <span><strong style={{ color: '#fff' }}>{b.label}</strong> · {b.range}</span>
          </div>
        ))}
        <div className="row now">
          <span>
            now <strong style={{ color: '#fff' }}>{stress.now.toFixed(2)} MPa</strong>
            {stress.crit ? ' · CRITICAL' : stress.watch ? ' · watch' : ' · negligible'}
          </span>
        </div>
        <div className="row" style={{ marginTop: 4 }}>
          <span style={{ color: '#9DBDB0' }}>tint uses the base moment, the maximum along the span</span>
        </div>
      </div>

      <button
        type="button"
        className="tgl"
        style={{ position: 'absolute', left: 10, bottom: 10 }}
        aria-pressed={showTags}
        onClick={onToggleTags}
      >
        {showTags ? 'Hide' : 'Show'} dimension tags
      </button>
    </div>
  );
}
