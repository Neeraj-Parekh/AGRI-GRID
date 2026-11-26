/**
 * AGRI-GRID -- 18650 cells + battery shield (BOM rows 9-10, prompt section 4.5).
 * Two cells side by side with a 6 mm gap, blue wrap with a white label, and the
 * black shield box below with a charging LED.
 */

import { PART, cm, OFFSETS } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { partTransform } from './HardwarePart.jsx';

const CELL = PART('cell').dims;
const SHIELD = PART('shield').dims;
// prompt section 9: every component file also exports its dimensions for the spec table.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: CELL.l, h: CELL.d, d: CELL.d * 2 + 6, unit: 'mm' };
// prompt section 9: every component file also exports its dimensions for the spec table.
// oxlint-disable-next-line react/only-export-components
export const shieldDim = { w: SHIELD.w, h: SHIELD.h, d: SHIELD.d, unit: 'mm' };

const CELL_GAP = OFFSETS.cellGapMm;   // E4 in dimensions.js: 2-slot holder with 5 mm clearance

export default function BatteryPack({ explodeAmount = 0 }) {
  const cells = partTransform('cell', { explodeAmount });
  const shield = partTransform('shield', { explodeAmount });
  const span = cm(CELL_GAP + CELL.d);

  return (
    <group>
      {/* 2 x 18650, axis along x */}
      <group position={cells.position} rotation={cells.rotation}>
        {[-1, 1].map((s) => (
          <group key={s} position={[0, 0, s * span / 2]}>
            <mesh castShadow receiveShadow rotation={[0, 0, Math.PI / 2]}>
              <cylinderGeometry args={[cm(CELL.d) / 2, cm(CELL.d) / 2, cm(CELL.l), 16]} />
              <meshStandardMaterial {...matProps('blueWrap')} />
            </mesh>
            {/* white label wrap */}
            <mesh position={[0, cm(CELL.d) / 2 + 0.02, 0]}>
              <planeGeometry args={[cm(CELL.l) * 0.55, cm(CELL.d) * 0.6]} />
              <meshStandardMaterial color="#F5F5F2" roughness={0.6} />
            </mesh>
          </group>
        ))}
      </group>

      {/* battery shield */}
      <group position={shield.position}>
        <mesh castShadow receiveShadow>
          <boxGeometry args={[cm(SHIELD.w), cm(SHIELD.h), cm(SHIELD.d)]} />
          <meshStandardMaterial {...matProps('fr4Dark')} />
        </mesh>
        {/* charging LED */}
        <mesh position={[cm(SHIELD.w) / 2 - cm(OFFSETS.ledOffsetMm), cm(SHIELD.h) / 2 - cm(OFFSETS.ledOffsetMm), cm(SHIELD.d) / 2]}>
          <sphereGeometry args={[0.09, 8, 8]} />
          <meshStandardMaterial color="#3F9B4F" emissive="#3F9B4F" emissiveIntensity={1.2} />
        </mesh>
      </group>
    </group>
  );
}
