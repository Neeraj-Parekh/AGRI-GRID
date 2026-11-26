/**
 * AGRI-GRID -- DS18B20 waterproof temperature probe (BOM row 7, prompt 4.3).
 * Stainless probe, OneWire cable, strain-relief cone at the joint. Metalness
 * 0.9 / roughness 0.25 exactly as prompt section 4.3 states.
 */

import { useEffect, useMemo } from 'react';
import * as THREE from 'three';
import { PART, cm, OFFSETS } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { partTransform } from './HardwarePart.jsx';

const D = PART('ds18b20').dims;
// prompt section 9: every component file also exports its dimensions for the spec table.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: D.probeD, h: D.probeL, d: D.cableL, unit: 'mm' };

// Local cable path from the probe top up to the gland in the box underside.
// The probe sits submerged at 10-60 mm, so the run has to cross ~490 mm of air.
const CABLE_PTS_MM = [
  [0, D.probeL / 2, 0],
  [-6, 90, 24],
  [-4, 250, 30],
  [10, 400, 14],
  [30, 484, 0],
];

export default function DS18B20({ explodeAmount = 0 }) {
  const t = partTransform('ds18b20', { explodeAmount });

  const cable = useMemo(() => {
    const pts = CABLE_PTS_MM.map((p) => new THREE.Vector3(cm(p[0]), cm(p[1]), cm(p[2])));
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.4), 20, cm(D.cableD) / 2, 6, false);
  }, []);
  useEffect(() => () => cable.dispose(), [cable]);

  return (
    <group position={t.position}>
      <mesh castShadow receiveShadow>
        <cylinderGeometry args={[cm(D.probeD) / 2, cm(D.probeD) / 2, cm(D.probeL), 16]} />
        <meshStandardMaterial color={matProps('steel').color} roughness={0.25} metalness={0.9} />
      </mesh>
      {/* strain relief cone at the probe / cable joint */}
      <mesh position={[0, cm(D.probeL) / 2 + cm(OFFSETS.dsBootMm) / 2, 0]}>
        <coneGeometry args={[cm(D.cableD) / 2 + OFFSETS.transducerInset, cm(OFFSETS.dsBootMm), 10]} />
        <meshStandardMaterial {...matProps('pom')} />
      </mesh>
      <mesh geometry={cable} castShadow>
        <meshStandardMaterial {...matProps('nylonPa66')} />
      </mesh>
    </group>
  );
}
