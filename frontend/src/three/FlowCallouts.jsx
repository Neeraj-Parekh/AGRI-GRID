/**
 * AGRI-GRID -- FLOW MODE (prompt section 7.1).
 *
 * The 10-second explanation of the whole system, drawn over the assembled node:
 * the data path and the power path as two colour-coded arc chains, and the two
 * ESP32-S3 cores as two lanes on the MCU block. Every step is read from FLOW in
 * ./hardware.js, transcribed from the architecture, so nothing here can drift
 * from the documented path.
 *
 * The callout TEXT is DOM, not 3D text: HardwareLabels.jsx renders the three
 * cards from flowAnchors(), the same coordinates this component uses. Prose
 * belongs in the document, where it is selectable, readable with the canvas
 * hidden, and reachable by a screen reader. What stays in here is what only 3D
 * can show: the two arc chains and the two compute lanes.
 *
 * Colours come from the live CSS custom properties through readToken(), the same
 * way Environment.jsx takes its palette, so the flow lanes use the design
 * system's own accent and amber rather than two new hex values.
 */

import { useEffect, useMemo } from 'react';
import * as THREE from 'three';
import { FLOW, cm } from './hardware.js';
import { readToken } from './Environment.jsx';
import { offsetInNode } from './HardwarePart.jsx';
import { nodePos } from './hardware.js';
import FieldNode from './FieldNode.jsx';

function arcGeometry(a, b, lift) {
  const A = new THREE.Vector3(...a);
  const B = new THREE.Vector3(...b);
  const mid = A.clone().lerp(B, 0.5).add(new THREE.Vector3(0, lift, 0));
  return new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(A, mid, B), 24, 0.055, 6, false);
}

/** Consecutive-part chain of arcs for one path, in its colour. */
function PathArcs({ steps, colour, lift }) {
  const geoms = useMemo(() => {
    const out = [];
    for (let i = 0; i < steps.length - 1; i++) {
      const a = steps[i].partId ? nodePos(steps[i].partId) : null;
      const b = steps[i + 1].partId ? nodePos(steps[i + 1].partId) : null;
      if (a && b) out.push(arcGeometry(a, b, lift));
    }
    return out;
  }, [steps, lift]);
  useEffect(() => () => { for (const g of geoms) g.dispose(); }, [geoms]);
  return (
    <group>
      {geoms.map((g, i) => (
        <mesh key={i} geometry={g}>
          <meshBasicMaterial color={colour} transparent opacity={0.85} />
        </mesh>
      ))}
    </group>
  );
}

export default function FlowCallouts({ explodeAmount = 0 }) {
  const accent = useMemo(() => readToken('--accent') || '#79C95B', []);
  const amber = useMemo(() => readToken('--amber') || '#D99A25', []);

  // The two ESP32-S3 cores as two lanes on the MCU block, anchored to the real
  // block position so the lanes cannot drift away from the silicon they describe.
  const mcuLocal = offsetInNode('heltecBoard', [20, 50, 16]);

  return (
    <group name="flow-callouts">
      <FieldNode explodeAmount={explodeAmount} shell={1} wiring emphasis labels={false} />

      <group position={[mcuLocal[0], mcuLocal[1], mcuLocal[2]]}>
        {FLOW.computeLanes.map((l, i) => (
          <mesh key={l.id} position={[0, cm(4 - i * 3), 0]}>
            <boxGeometry args={[cm(26), cm(1.2), cm(9)]} />
            <meshStandardMaterial
              color={i === 0 ? accent : amber}
              emissive={i === 0 ? accent : amber}
              emissiveIntensity={0.5}
              toneMapped={false}
            />
          </mesh>
        ))}
      </group>

      <PathArcs steps={FLOW.dataPath} colour={accent} lift={2.4} />
      <PathArcs steps={FLOW.powerPath} colour={amber} lift={-1.6} />
    </group>
  );
}
