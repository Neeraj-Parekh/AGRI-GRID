/**
 * AGRI-GRID -- capacitive soil moisture v1.2 (BOM row 8, prompt section 4.4).
 * Two tines 98 x 23 x 5 mm with a 15 mm gap, gold contact pads on the inner
 * faces, joined by a top block, cable out of the joining block.
 */

import { useEffect, useMemo } from 'react';
import * as THREE from 'three';
import { PART, cm, OFFSETS } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { partTransform } from './HardwarePart.jsx';

const D = PART('soil').dims;
// prompt section 9: every component file also exports its dimensions for the spec table.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: D.tineL, h: D.tineW, d: D.tineT, unit: 'mm' };

const CABLE_PTS_MM = [
  [0, D.tineL / 2, 0],
  [-8, 120, 26],
  [-2, 300, 30],
  [16, 460, 12],
  [40, 545, 0],
];

export default function SoilMoisture({ explodeAmount = 0 }) {
  const t = partTransform('soil', { explodeAmount });
  // The tines run along local -Y from the assembly row, so the fork is built
  // top-down: the joining block is at local y = 0 and the tines hang below it.
  const gap = cm(D.gap + D.tineT);          // centre-to-centre: 15 gap + 5 thickness
  const half = gap / 2;

  const cable = useMemo(() => {
    const pts = CABLE_PTS_MM.map((p) => new THREE.Vector3(cm(p[0]), cm(p[1]), cm(p[2])));
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.4), 20, cm(OFFSETS.soilCableDiaMm) / 2, 6, false);
  }, []);
  useEffect(() => () => cable.dispose(), [cable]);

  return (
    <group position={t.position}>
      {/* joining block */}
      <mesh position={[0, cm(OFFSETS.soilBlockMm) / 2, 0]} castShadow>
        <boxGeometry args={[gap + cm(D.tineT), cm(OFFSETS.soilBlockMm), cm(D.tineW)]} />
        <meshStandardMaterial {...matProps('pcbGreen')} />
      </mesh>
      {[-1, 1].map((s) => (
        <group key={s} position={[s * half, 0, 0]}>
          <mesh position={[0, -cm(D.tineL) / 2 - cm(OFFSETS.soilBootMm), 0]} castShadow receiveShadow>
            <boxGeometry args={[cm(D.tineT), cm(D.tineL), cm(D.tineW)]} />
            <meshStandardMaterial {...matProps('pcbGreen')} />
          </mesh>
          {/* gold contact pad on the inner face */}
          <mesh position={[-s * cm(D.tineT) / 2, -cm(D.tineL) / 2 - cm(OFFSETS.soilBootMm), 0]}>
            <boxGeometry args={[0.012, cm(D.tineL) * 0.7, cm(D.tineW) * 0.8]} />
            <meshStandardMaterial {...matProps('gold')} />
          </mesh>
        </group>
      ))}
      <mesh geometry={cable} castShadow>
        <meshStandardMaterial {...matProps('nylonPa66')} />
      </mesh>
    </group>
  );
}
