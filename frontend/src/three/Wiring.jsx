/**
 * AGRI-GRID -- GPIO-coloured wiring (prompt section 3.3).
 *
 * THE RULE THIS FILE EXISTS FOR: one wire per documented pin, in the documented
 * colour, and nothing else. The five flying leads below are the five non-internal
 * rows of the GPIO map; the SPI bus and the antenna feed are internal traces and
 * are drawn as traces on the board, not as leads. There is no sixth wire and no
 * invented colour.
 *
 * Wires are rebuilt when the explode amount changes so they stay attached to the
 * parts as they separate. The rebuild is keyed on a quantised amount, so a slider
 * drag allocates a handful of geometries, not one per frame.
 */

import { useEffect, useMemo } from 'react';
import * as THREE from 'three';
import { GPIO_PINS, PART, cm, CABLE_RENDER, OFFSETS } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { offsetInNode } from './HardwarePart.jsx';
import { nodePos } from './hardware.js';

const PIN_PITCH = PART('headerPins').dims.w;   // 2.54 mm
const PIN_SPAN_MM = (18 - 1) * PIN_PITCH;      // 43.18 mm across the 18 columns

// Which column of the 2 x 18 header each lead lands on. The column choice is a
// harness routing decision, not a dimension: only the PIN NUMBER is documented,
// and it is printed in the label.
const PICK = { TRIG: 1, ECHO: 3, ONEWIRE: 6, SOIL: 9, BATT: 13 };

function pinPos(pick) {
  const col = PICK[pick];
  // the offset is stated in the header's own MILLIMETRE frame
  return offsetInNode('headerPins', [-PIN_SPAN_MM / 2 + col * PIN_PITCH, 0, 0]);
}

function curve(start, end, sag, bulge) {
  const a = new THREE.Vector3(...start);
  const b = new THREE.Vector3(...end);
  const lateral = new THREE.Vector3(0, 0, 1);
  const pts = [
    a.clone(),
    a.clone().lerp(b, 0.22).add(new THREE.Vector3(0, cm(OFFSETS.wireLiftMm), 0)).addScaledVector(lateral, bulge * OFFSETS.wireBulgeFrac[0]),
    a.clone().lerp(b, 0.5).add(new THREE.Vector3(0, -cm(sag), 0)).addScaledVector(lateral, bulge * OFFSETS.wireBulgeFrac[1]),
    a.clone().lerp(b, 0.78).add(new THREE.Vector3(0, -cm(sag * OFFSETS.wireSagFrac[0]), 0)).addScaledVector(lateral, bulge * OFFSETS.wireBulgeFrac[2]),
    b.clone(),
  ];
  return new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.4);
}

// lead -> (start, end) in node centimetres, plus its droop and bow.
function leads(explodeAmount) {
  const jsn = nodePos('jsn', explodeAmount);
  const ds = nodePos('ds18b20', explodeAmount);
  const soil = nodePos('soil', explodeAmount);
  const shield = nodePos('shield', explodeAmount);
  const y = (p, dy) => [p[0], p[1] + dy, p[2]];
  return [
    { key: 'GPIO 12', pin: 'TRIG', from: pinPos('TRIG'), to: y(jsn, cm(PART('jsn').dims.headL / 2)), sag: CABLE_RENDER.sagMm, bulge: 0.5 },
    { key: 'GPIO 13', pin: 'ECHO', from: y(pinPos('ECHO'), cm(-2)), to: y(jsn, cm(PART('jsn').dims.headL / 2) - 0.05), sag: CABLE_RENDER.sagMm, bulge: -0.6 },
    { key: 'GPIO 15', pin: 'ONEWIRE', from: pinPos('ONEWIRE'), to: y(ds, cm(PART('ds18b20').dims.probeL / 2)), sag: CABLE_RENDER.sagMm, bulge: 0.7 },
    { key: 'GPIO 34', pin: 'SOIL', from: pinPos('SOIL'), to: y(soil, cm(PART('soil').dims.tineL / 2)), sag: CABLE_RENDER.sagMm, bulge: -0.9 },
    { key: 'GPIO 35', pin: 'BATT', from: pinPos('BATT'), to: y(shield, cm(PART('shield').dims.h / 2)), sag: 10, bulge: 0.3 },
  ];
}

// prompt section 9: every component file also exports its dimensions for the spec table.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: 2.54, h: 5, d: 0, unit: 'mm' };

export default function Wiring({ explodeAmount = 0, show = true }) {
  const q = Math.round(explodeAmount * 20) / 20;   // quantised: a rebuild per 5 %

  const wires = useMemo(() => {
    if (!show) return [];
    const out = [];
    // GPIO_PINS order is TRIG, ECHO, ONEWIRE, SOIL, BATT -- the same order as
    // leads() below, so the index lines the pin up with its own curve.
    for (const spec of GPIO_PINS.filter((p) => !p.trace).map((p, i) => ({ ...p, i }))) {
      const l = leads(q)[spec.i];
      if (!l) continue;
      out.push({ ...spec, geom: new THREE.TubeGeometry(curve(l.from, l.to, l.sag, l.bulge), 22, cm(OFFSETS.wireRadiusMm), 6, false) });
    }
    return out;
  }, [q, show]);

  useEffect(() => () => { for (const w of wires) w.geom.dispose(); }, [wires]);

  // SPI: three internal traces MCU -> SX1262 can, plus the antenna coax feed.
  // Traces, not leads: both links are on the same PCB. They are fixed offsets on
  // the board, so they are built once and never rebuilt.
  const traces = useMemo(() => {
    if (!show) return null;
    const mcu = offsetInNode('heltecBoard', cm(OFFSETS.mcuMm));
    const can = offsetInNode('sx1262Can', cm(OFFSETS.canOffsetMm));
    return [
      [mcu, [can[0] - 0.05, can[1], can[2] + 0.03]],
      [mcu, [can[0] - 0.05, can[1] - 0.02, can[2]]],
      [mcu, [can[0] - 0.05, can[1] + 0.02, can[2] - 0.03]],
    ].map(([a, b]) => ({
      geom: new THREE.TubeGeometry(
        new THREE.LineCurve3(new THREE.Vector3(...a), new THREE.Vector3(...b)), 1, OFFSETS.traceRadius, 4,
      ),
    }));
  }, [show]);

  useEffect(() => () => { if (traces) for (const t of traces) t.geom.dispose(); }, [traces]);

  if (!show) return null;
  return (
    <group name="wiring">
      {wires.map((w) => (
        <mesh key={w.pin} geometry={w.geom} castShadow>
          <meshStandardMaterial color={w.hex} roughness={0.6} metalness={0.05} />
        </mesh>
      ))}
      {traces.map((t, i) => (
        <mesh key={`tr${i}`} geometry={t.geom}>
          <meshStandardMaterial {...matProps('coax')} />
        </mesh>
      ))}
    </group>
  );
}
