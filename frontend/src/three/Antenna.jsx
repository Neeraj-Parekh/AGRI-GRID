/**
 * AGRI-GRID -- 865 MHz SMA whip (BOM row 13, prompt section 4.7).
 * A slightly bent tube whip, a hex SMA base, and the signal shell: a vertical
 * whip radiates a DONUT, not a sphere, so the shell is a horizontal torus at
 * opacity 0.06, additive, in the prompt's signal blue.
 */

import { useMemo } from 'react';
import * as THREE from 'three';
import { PART, cm, RENDER, OFFSETS } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { partTransform } from './HardwarePart.jsx';

const D = PART('antenna').dims;
// prompt section 9: every component file also exports a `dim` for the spec table.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: D.d, h: D.l, d: D.d, unit: 'mm' };

export default function Antenna({ explodeAmount = 0, signal = false }) {
  const t = partTransform('antenna', { explodeAmount });

  const whip = useMemo(() => {
    const h = cm(D.l);
    // OFFSETS.whipBendMm is [x, fraction of whip length, z] per control point,
    // so the bend scales with the whip instead of being four magic numbers.
    const pts = OFFSETS.whipBendMm.map(([x, f, z]) => new THREE.Vector3(cm(x), h * f, cm(z)));
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, cm(D.d) / 2, 8, false);
  }, []);

  return (
    <group position={t.position} rotation={t.rotation}>
      {/* hex SMA base */}
      <mesh position={[0, cm(OFFSETS.antennaBaseMm[2]), 0]} castShadow>
        <cylinderGeometry args={[cm(OFFSETS.antennaBaseMm[0]), cm(OFFSETS.antennaBaseMm[0]), cm(OFFSETS.antennaBaseMm[1]), 6]} />
        <meshStandardMaterial {...matProps('nickel')} />
      </mesh>
      <mesh geometry={whip} castShadow>
        <meshStandardMaterial {...matProps('rubberBlack')} />
      </mesh>
      {signal && (
        <mesh position={[0, cm(D.l) * 0.5, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <torusGeometry args={[RENDER.signalShellRadiusCm, 0.12, 2, 64]} />
          <meshBasicMaterial color="#2D78B7" transparent opacity={0.06} additive depthWrite={false} />
        </mesh>
      )}
    </group>
  );
}
