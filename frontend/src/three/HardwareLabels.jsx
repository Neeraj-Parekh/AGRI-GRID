/**
 * AGRI-GRID -- the DOM label layer for the 3D hardware views.
 *
 * OWNER: hardware visualization engineer. The same architecture the instrument
 * page uses (Scene.jsx's ProjectionDriver plus Overlay.jsx chips) rather than
 * drei <Html>. drei <Html> was tried here first and dropped the first label of
 * every list in this React 19 / drei 10.7.9 pairing, which silently deleted a
 * node label and a flow-mode card. Real DOM text is also better on its own
 * terms: selectable, reachable by a screen reader, and still readable with the
 * canvas hidden.
 *
 * HOW IT WORKS. This file exports pure anchor maps (no three, no React) so the
 * 3D scene and the DOM layer read the SAME coordinates. ProductViewer renders
 * <ProjectionDriver> inside the canvas and <LabelLayer> as a DOM sibling of it;
 * the driver writes each chip's transform every frame, so a chip costs zero
 * React re-renders per frame.
 */

import { useEffect, useRef } from 'react';
import { GRID, FLOW, RF, PARTS, nodePos } from './hardware.js';

/** Grid-mode anchors in metres: node symbol tops, link midpoints, cloud, scale. */
// oxlint-disable-next-line react/only-export-components -- pure data function, not a component
export function gridAnchors() {
  const a = {};
  const gw = GRID.gateway;
  a.gw = [gw.pos[0], 3.0, gw.pos[2]];
  for (const n of GRID.nodes) {
    a[n.id] = [n.pos[0], 3.0, n.pos[2]];
    a['link' + n.id] = [
      (n.pos[0] + gw.pos[0]) / 2, 3.1, (n.pos[2] + gw.pos[2]) / 2,
    ];
  }
  a.cloud = [0, 18.4, 22];
  a.scale = [-34 + GRID.scaleBarMm / 1000 / 2, 1.4, 14];
  return a;
}

/** Flow-mode anchors in centimetres, lifted clear of the parts they name. */
// oxlint-disable-next-line react/only-export-components -- pure data function, not a component
export function flowAnchors(explodeAmount = 0) {
  const m = nodePos('heltecBoard', explodeAmount);
  return {
    data: [m[0] - 26, m[1] + 14, m[2] - 26],
    power: [m[0] + 30, m[1] + 10, m[2] + 22],
    screen: [m[0], m[1] - 6, m[2] + 22],
  };
}

/**
 * Node-mode anchors in centimetres: one per BOM row, lifted 2 cm so a chip never
 * covers the part it names. Used by the exploded view, where the labels have to
 * follow the parts as they separate.
 */
// oxlint-disable-next-line react/only-export-components -- pure data function, not a component
export function nodeAnchors(explodeAmount = 0) {
  const a = {};
  for (const p of PARTS) {
    const q = nodePos(p.id, explodeAmount);
    a[p.id] = [q[0], q[1] + 2.0, q[2]];
  }
  return a;
}

/** km distance of each grid link at the declared render scale. */
// oxlint-disable-next-line react/only-export-components -- pure data function, not a component
export function linkKm() {
  const out = {};
  const gw = GRID.gateway;
  for (const n of GRID.nodes) {
    out[n.id] = Math.hypot(n.pos[0] - gw.pos[0], n.pos[2] - gw.pos[2]) / GRID.modelMetresPerKm;
  }
  return out;
}

/** One chip: a <button> so it is keyboard-focusable and screen-reader reachable. */
function Chip({ nodes, name, className, children, title }) {
  const ref = useRef(null);
  // The chip registers itself into the shared map the projection driver reads,
  // exactly as Overlay.jsx does for the instrument chips: a DOM element is a
  // mutable handle, not state, and it must not trigger a re-render.
  // oxlint-disable-next-line react/immutability
  useEffect(() => {
    if (ref.current && nodes) nodes[name] = ref.current;
    return () => { if (nodes) delete nodes[name]; };
  }, [nodes, name]);
  return (
    <div ref={ref} className={`hw-chip ${className || ''}`} data-chip={name}>
      <button type="button" className={className} title={title}>
        {children}
      </button>
    </div>
  );
}

export default function LabelLayer({ mode, nodes, explode = 0, labels = true }) {
  const km = linkKm();

  if (mode === 'grid') {
    return (
      <div className="hw-chip-layer" role="group" aria-label="Grid topology labels">
        <Chip nodes={nodes} name="gw" className="grid-node" title="Gateway node: ESP32 + SX1262 + Wi-Fi uplink, on USB power per the BOM">
          <b>Gateway</b><span>Wi-Fi / MQTT uplink</span>
        </Chip>
        {GRID.nodes.map((n) => (
          <Chip key={n.id} nodes={nodes} name={n.id} className={`grid-node${n.emphasis ? ' emph' : ''}`}
            title={`${n.name}: ${n.zone}, ${n.place}. ${km[n.id].toFixed(1)} km to the gateway at the declared render scale.`}>
            <b>{n.name}</b><span>{n.zone} · {n.place}</span>
            <em>{km[n.id].toFixed(1)} km to gateway</em>
            {n.emphasis && <strong className="grid-flag">DEMO: rapid water-level decline</strong>}
          </Chip>
        ))}
        {GRID.nodes.map((n) => (
          <Chip key={'l' + n.id} nodes={nodes} name={'link' + n.id} className="grid-link"
            title={`LoRa link ${n.name} to the gateway: ${GRID.linkLabel}, ${GRID.rssiLabel}.`}>
            {GRID.linkLabel} · {GRID.rssiLabel}
          </Chip>
        ))}
        <Chip nodes={nodes} name="cloud" className="grid-cloud" title="Gateway uplinks over Wi-Fi / MQTT to ThingsBoard and Agri Stack">
          <b>ThingsBoard + Agri Stack</b><span>Wi-Fi / MQTT from the gateway</span>
        </Chip>
        <Chip nodes={nodes} name="scale" className="grid-scale"
          title={`Scale bar. ${GRID.modelMetresPerKm} model metres stand for 1 real kilometre. Dense-crop LoRa range at SF12 is ${RF.range.denseCropKm[0]}-${RF.range.denseCropKm[1]} km.`}>
          1 km at this render scale · {GRID.modelMetresPerKm} model m = 1 km
        </Chip>
      </div>
    );
  }

  if (mode === 'flow') {
    return (
      <div className="hw-chip-layer" role="group" aria-label="Flow path callouts">
        <Chip nodes={nodes} name="data" className="flow-card data" title="Data path, exactly as the architecture documents it">
          <b>Data path</b>
          <ol>
            {FLOW.dataPath.map((s) => (
              <li key={s.id}><strong>{s.label}</strong><em>{s.sub}</em></li>
            ))}
          </ol>
          <small>
            Packet: {FLOW.samplePacket.join(', ')}. {RF.in865.payloadBytes.low} B at DR0-DR2, {RF.in865.payloadBytes.high} B at DR3-DR5.
          </small>
        </Chip>
        <Chip nodes={nodes} name="power" className="flow-card power" title="Power path and the honest battery claim">
          <b>Power path</b>
          <ol>
            {FLOW.powerPath.map((s) => (
              <li key={s.id}><strong>{s.label}</strong><em>{s.sub}</em></li>
            ))}
          </ol>
          <small>{FLOW.deepSleep}</small>
          <small className="warn">{FLOW.batteryHonest}</small>
          <small>{FLOW.batteryArithmetic}</small>
        </Chip>
        <Chip nodes={nodes} name="screen" className="flow-card screen" title="The OLED readout painted on the board in the 3D scene">
          <b>OLED (demo readout)</b>
          <small>{'AGRI-GRID · AWD C3 · H2O 4.5cm · T 28.4C · BAT 87%'}</small>
          <small>DEMO screen, not a live packet. 4.5 cm matches the scene water level.</small>
        </Chip>
      </div>
    );
  }

  if (mode === 'node') {
    // The assembled view used to return null here, which is what made the model
    // look "incomplete in dimensions": the only place a reader could see a
    // dimension was the table further down the page, or by dragging the explode
    // slider first. The Labels button was also dead -- ProductViewer held a
    // `labels` state but never passed it down.
    //
    // Now the assembled view labels the parts you can actually SEE from outside
    // the closed IP65 box (PARTS[].extern), each with its real dimensions, and
    // the exploded view still labels every part. Both honour the toggle.
    if (!labels) return null;
    if (explode > 0.02) {
      return (
        <div className="hw-chip-layer" role="group" aria-label="Node part labels">
          {PARTS.map((p) => (
            <Chip key={p.id} nodes={nodes} name={p.id} className={`hw-label t${p.tier}`}
              title={`${p.name} — ${p.role}. Tier ${p.tier} detail. ${p.note}`}>
              <b>{p.name}</b>
              <em>{dimText(p.dims)}</em>
              <span className="hw-tier">T{p.tier}</span>
            </Chip>
          ))}
        </div>
      );
    }
    return (
      <div className="hw-chip-layer" role="group" aria-label="Node assembly dimensions">
        {PARTS.filter((p) => p.extern).map((p) => (
          <Chip key={p.id} nodes={nodes} name={p.id} className={`hw-label t${p.tier} extern`}
            title={`${p.name} — ${p.role}. ${p.note}`}>
            <b>{p.name}</b>
            <em>{dimText(p.dims)}</em>
            <span className="hw-tier">T{p.tier}</span>
          </Chip>
        ))}
      </div>
    );
  }

  return null;
}

/** Dimension text for a chip, mirroring the spec table on the page. */
function dimText(d) {
  if (d.headD != null) return `head Ø${d.headD}×${d.headL}`;
  if (d.probeD != null) return `probe Ø${d.probeD}×${d.probeL}`;
  if (d.tineL != null) return `${d.tineL}×${d.tineW}×${d.tineT}/tine`;
  return ['w', 'h', 'd'].filter((k) => d[k] != null).map((k) => d[k]).join('×');
}
