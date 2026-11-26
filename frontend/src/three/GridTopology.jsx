/**
 * AGRI-GRID -- the star grid (prompt section 4.10). THE "GRID" IN AGRI-GRID.
 *
 * One gateway, three field nodes at their documented zones, dashed LoRa links
 * with animated pulses, one solid Wi-Fi uplink to the cloud, and a scale bar so
 * the geometry is read at the right distance. Node B carries the emphasis flag
 * for the demo story.
 *
 * SCALE, STATED UP FRONT. Real spacing between a Zone NW edge node and a Zone S
 * centre node is kilometres, so 5 model metres stand for 1 km (GRID
 * .modelMetresPerKm) and the view is labelled DEMO. The link labels show the
 * distance each link implies at that scale, all of which must land inside the
 * 3-5 km dense-crop band of documentation/lora-technical/06.
 *
 * Node symbols are drawn oversized -- the same convention as a map symbol --
 * because a 0.9 m node at a 5 m/km scale is a dot. The scale bar measures the
 * SPACING, not the symbol.
 */

import { useMemo, useRef } from 'react';
import { useFrame } from '@react-three/fiber';
import * as THREE from 'three';
import { GRID } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import FieldNode from './FieldNode.jsx';

const LINK_Y = 2.1;
const NODE_SCALE = 1.35;

/**
 * A two-point line. LineDashedMaterial reads a `lineDistance` attribute, which
 * normally comes from THREE.Line.computeLineDistances() -- but that method lives
 * on Line, not on BufferGeometry, so calling it here throws. For a two-point
 * segment the attribute is trivially [0, length], so it is written directly.
 */
function lineGeometry(a, b, dashed) {
  const A = new THREE.Vector3(...a);
  const B = new THREE.Vector3(...b);
  const g = new THREE.BufferGeometry().setFromPoints([A, B]);
  if (dashed) g.setAttribute('lineDistance', new THREE.Float32BufferAttribute([0, A.distanceTo(B)], 1));
  return g;
}

function Pulse({ from, to, colour, speed, phase, motion }) {
  const ref = useRef(null);
  const a = useMemo(() => new THREE.Vector3(...from), [from]);
  const b = useMemo(() => new THREE.Vector3(...to), [to]);
  useFrame(({ clock }) => {
    const m = ref.current;
    if (!m) return;
    const t = motion ? (clock.elapsedTime * speed + phase) % 1 : 0.5;
    m.position.lerpVectors(a, b, t);
    m.visible = motion ? true : phase === 0;
  });
  return (
    <mesh ref={ref}>
      <sphereGeometry args={[0.16, 10, 10]} />
      <meshBasicMaterial color={colour} toneMapped={false} />
    </mesh>
  );
}

export default function GridTopology({ motion = true }) {
  const gw = GRID.gateway;
  const nodes = GRID.nodes;

  const links = useMemo(() => nodes.map((n) => ({
    node: n,
    km: Math.hypot(n.pos[0] - gw.pos[0], n.pos[2] - gw.pos[2]) / GRID.modelMetresPerKm,
    from: [n.pos[0], LINK_Y, n.pos[2]],
    to: [gw.pos[0], LINK_Y, gw.pos[2]],
  })), [gw, nodes]);

  const cloud = [0, 15, 22];

  return (
    <group name="grid-topology">
      {/* ground: a paddy plot. Scene furniture. */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.06, 0]} receiveShadow>
        <planeGeometry args={[140, 140]} />
        <meshStandardMaterial {...matProps('soil')} />
      </mesh>
      {[-46, 0, 46].map((x, i) => (
        <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[x, -0.04, -10]}>
          <planeGeometry args={[38, 96]} />
          <meshStandardMaterial color="#4E7A3A" roughness={1} />
        </mesh>
      ))}

      {/* ---- the four nodes ---------------------------------------------- */}
      {[gw, ...nodes].map((n) => (
        <group key={n.id} position={[n.pos[0], 0, n.pos[2]]} scale={NODE_SCALE}>
          <FieldNode
            wiring={false}
            signal={n === gw || n.emphasis}
            emphasis={n.emphasis}
            labels={false}
            shell={1}
          />
        </group>
      ))}

      {/* ---- dashed LoRa links, node -> gateway --------------------------- */}
      {links.map((l, i) => (
        <group key={l.node.id}>
          <line geometry={lineGeometry(l.from, l.to, true)}>
            <lineDashedMaterial color="#9DBDB0" dashSize={0.7} gapSize={0.45} transparent opacity={0.75} />
          </line>
          <Pulse from={l.from} to={l.to} colour="#8FE9B4" speed={0.16} phase={i * 0.33} motion={motion} />
        </group>
      ))}

      {/* ---- gateway -> cloud uplink -------------------------------------- */}
      <line geometry={lineGeometry([gw.pos[0], LINK_Y + 0.4, gw.pos[2]], [cloud[0], cloud[1] - 1.1, cloud[2]], false)}>
        <lineBasicMaterial color="#F2C744" transparent opacity={0.85} />
      </line>

      {/* ---- the cloud ---------------------------------------------------- */}
      <group position={cloud}>
        <mesh position={[0, 0, 0]}>
          <sphereGeometry args={[2.1, 16, 12]} />
          <meshStandardMaterial color="#E7EDE9" roughness={0.9} />
        </mesh>
        <mesh position={[-1.5, -0.5, 0.4]}>
          <sphereGeometry args={[1.5, 16, 12]} />
          <meshStandardMaterial color="#E7EDE9" roughness={0.9} />
        </mesh>
        <mesh position={[1.6, -0.6, -0.3]}>
          <sphereGeometry args={[1.7, 16, 12]} />
          <meshStandardMaterial color="#E7EDE9" roughness={0.9} />
        </mesh>

      </group>

      {/* ---- scale bar ---------------------------------------------------- */}
      <group position={[-34, 0.1, 14]}>
        <line geometry={lineGeometry([0, 0, 0], [GRID.scaleBarMm / 1000, 0, 0], false)}>
          <lineBasicMaterial color="#EAF3EC" />
        </line>
        {[0, 1].map((i) => (
          <line key={i} geometry={lineGeometry([i * (GRID.scaleBarMm / 1000), 0, -0.4], [i * (GRID.scaleBarMm / 1000), 0, 0.4], false)}>
            <lineBasicMaterial color="#EAF3EC" />
          </line>
        ))}
        {/* the tick at the far end, so the bar reads as a bar and not a line */}
        {[0.25, 0.5, 0.75].map((f) => (
          <line key={f} geometry={lineGeometry([GRID.scaleBarMm / 1000 * f, 0, -0.22], [GRID.scaleBarMm / 1000 * f, 0, 0.22], false)}>
            <lineBasicMaterial color="#9DBDB0" />
          </line>
        ))}
      </group>

      {/* ---- the honesty banner ------------------------------------------
          Rendered as DOM by HardwareLabels.jsx / the viewer chrome, not inside
          the scene: it is prose, and prose belongs in the document. */}
      {/* ---- node, link, cloud and scale labels ----------------------------
          These are DOM chips rendered by HardwareLabels.jsx from the same
          anchor map this component is built from (gridAnchors()), so a label can
          never sit somewhere other than where the part is. The 3D geometry here
          is deliberately label-free: the scale bar, the torus and the arcs are
          what the labels point AT, and the text lives in selectable DOM. */}
    </group>
  );
}
