/**
 * AGRI-GRID -- 6V / 1W solar panel with bracket (BOM row 11, prompt section 4.6).
 * Panel 84 x 70 x 3 with a 4 x 2 cell grid, aluminium bracket arm and a clamp
 * block. `tilt` is in DEGREES and defaults to the assembly value, which is the
 * sourced I2 20 deg of dimensions.js (the prompt's 30 deg sits inside the
 * sourced 15-30 deg band; see HARDWARE_UNKNOWN.solarRevision).
 */

import { PART, cm, OFFSETS } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { partTransform } from './HardwarePart.jsx';

const D = PART('solar').dims;
// prompt section 9: every component file also exports its dimensions for the spec table.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: D.w, h: D.h, d: D.d, unit: 'mm' };

export default function SolarPanel({ explodeAmount = 0, tilt }) {
  const t = partTransform('solar', { explodeAmount, rotation: tilt == null ? undefined : [tilt, 0, 0] });
  const back = D.bracketD;

  return (
    <group position={t.position} rotation={t.rotation}>
      <mesh castShadow receiveShadow>
        <boxGeometry args={[cm(D.w), cm(D.h), cm(D.d)]} />
        <meshStandardMaterial {...matProps('solarCell')} />
      </mesh>
      {/* 4 x 2 cell grid lines, thin darker boxes on the face */}
      {[1, 2, 3].map((i) => (
        <mesh key={`v${i}`} position={[-cm(D.w) / 2 + (cm(D.w) * i) / 4, 0, cm(D.d) / 2 + 0.005]}>
          <planeGeometry args={[0.02, cm(D.h) * 0.94]} />
          <meshStandardMaterial color="#0B1830" roughness={0.4} />
        </mesh>
      ))}
      <mesh position={[0, 0, cm(D.d) / 2 + 0.005]}>
        <planeGeometry args={[cm(D.w) * 0.94, 0.02]} />
        <meshStandardMaterial color="#0B1830" roughness={0.4} />
      </mesh>

      {/* bracket: arm from the panel back edge down to a clamp block */}
      <mesh position={[0, -cm(D.h) / 2 - cm(back) / 2, 0]} castShadow>
        <boxGeometry args={[cm(D.bracketW), cm(back), cm(OFFSETS.bracketArmMM)]} />
        <meshStandardMaterial {...matProps('alu')} />
      </mesh>
      <mesh position={[0, -cm(D.h) / 2 - cm(back) - cm(OFFSETS.bracketClampMm[0]) / 2, 0]} castShadow>
        <boxGeometry args={[cm(D.bracketW), cm(OFFSETS.bracketClampMm[0]), cm(OFFSETS.bracketClampMm[1])]} />
        <meshStandardMaterial {...matProps('alu')} />
      </mesh>
    </group>
  );
}
