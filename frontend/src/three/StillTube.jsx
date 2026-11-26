/**
 * AGRI-GRID -- PVC stilling tube (BOM row 14, prompt section 4.9).
 * White PVC cylinder, open at both ends with a thetaLength cut-away so the
 * ultrasonic head inside stays visible, two ingress slots near the bottom, and a
 * mounting collar at the top where it clamps to the bracket.
 */

import * as THREE from 'three';
import { PART, cm, RENDER, OFFSETS } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { partTransform } from './HardwarePart.jsx';

const D = PART('stillTube').dims;
// prompt section 9: every component file also exports its dimensions for the spec table.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: D.d, h: D.l, d: D.d, unit: 'mm' };

export default function StillTube({ explodeAmount = 0 }) {
  const t = partTransform('stillTube', { explodeAmount });
  const cut = (RENDER.tubeCutawayDeg * Math.PI) / 180;

  return (
    <group position={t.position}>
      {/* open-ended shell with a cut-away so the interior is visible */}
      <mesh castShadow receiveShadow>
        <cylinderGeometry args={[cm(D.d) / 2, cm(D.d) / 2, cm(D.l), 28, 1, true, 0, cut]} />
        <meshStandardMaterial {...matProps('pvcWhite')} side={THREE.DoubleSide} />
      </mesh>
      {/* bottom rim */}
      <mesh position={[0, -cm(D.l) / 2, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[cm(D.d) / 2 - OFFSETS.tubeWallInset, cm(D.d) / 2, 28]} />
        <meshStandardMaterial {...matProps('pvcWhite')} side={THREE.DoubleSide} />
      </mesh>
      {/* two ingress / egress slots as darker bands near the bottom */}
      {[0, Math.PI].map((a, i) => (
        <mesh key={i} position={[Math.cos(a) * cm(D.d) / 2 * 0.98, -cm(D.l) / 2 + cm(OFFSETS.tubeSlotYmm), Math.sin(a) * cm(D.d) / 2 * 0.98]} rotation={[0, -a, 0]}>
          <planeGeometry args={[cm(RENDER.tubeSlotWidthMm), cm(OFFSETS.tubeSlotHeightMM)]} />
          <meshStandardMaterial color="#B9BDBE" roughness={0.9} side={THREE.DoubleSide} />
        </mesh>
      ))}
      {/* mounting collar at the top, where the tube clamps to the bracket */}
      <mesh position={[0, cm(D.l) / 2 - cm(RENDER.tubeCollarHeightMm) / 2, 0]}>
        <cylinderGeometry args={[cm(D.d) / 2 + OFFSETS.tubeCollarOver, cm(D.d) / 2 + OFFSETS.tubeCollarOver, cm(RENDER.tubeCollarHeightMm), 20, 1, true]} />
        <meshStandardMaterial {...matProps('pom')} side={THREE.DoubleSide} />
      </mesh>
    </group>
  );
}
