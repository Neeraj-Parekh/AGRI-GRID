/**
 * AGRI-GRID -- JSN-SR04T waterproof ultrasonic (BOM row 6, prompt section 4.2).
 *
 * The head is modelled with its emitting face at local -Y, so it points DOWN
 * with no assembly rotation, and it sits inside the stilling tube. The cable is
 * a drooping tube along a CatmullRomCurve3, drawn shorter than the BOM length so
 * it stays inside the frame (CABLE_RENDER in hardware.js).
 */

import { useEffect, useMemo } from 'react';
import * as THREE from 'three';
import { PART, cm, OFFSETS } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { partTransform } from './HardwarePart.jsx';

const D = PART('jsn').dims;
// prompt section 9: every component file also exports its dimensions for the spec table.
// The probe head leads, because that is the part that goes in the water; the PCB
// module is carried too so the spec table shows the datasheet-sized part.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: D.headD, h: D.headL, d: D.cableL, unit: 'mm' };

// Cable control points, in mm, in the BOARD/FIELD node frame: the cable leaves
// the top of the head and runs up to the gland in the box underside.
const CABLE_PTS_MM = [
  [0, D.headL / 2, 0],
  [0, 60, 22],
  [12, 140, 20],
  [30, 205, 6],
  [42, 244, 0],
];

export default function JSNUltrasonic({ explodeAmount = 0, emphasis = false }) {
  const t = partTransform('jsn', { explodeAmount });

  const cable = useMemo(() => {
    const pts = CABLE_PTS_MM.map((p) => new THREE.Vector3(cm(p[0]), cm(p[1]), cm(p[2])));
    const curve = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', 0.4);
    return new THREE.TubeGeometry(curve, 20, cm(D.cableD) / 2, 6, false);
  }, []);
  useEffect(() => () => cable.dispose(), [cable]);

  return (
    <group position={t.position}>
      {/* sealed resin body */}
      <mesh castShadow receiveShadow>
        <cylinderGeometry args={[cm(D.headD) / 2, cm(D.headD) / 2, cm(D.headL), 20]} />
        <meshStandardMaterial {...matProps('greenResin')} />
      </mesh>
      {/* silver emitting face, DOWN, pulsing under emphasis: ultrasound firing */}
      <mesh position={[0, -cm(D.headL) / 2 + cm(OFFSETS.transducerFaceMm) / 2, 0]}>
        <cylinderGeometry args={[cm(D.headD) / 2 - OFFSETS.transducerInset, cm(D.headD) / 2 - OFFSETS.transducerInset, cm(OFFSETS.transducerFaceMm), 20]} />
        <meshStandardMaterial
          {...matProps('silver')}
          emissive={emphasis ? '#5FE3D0' : '#000000'}
          emissiveIntensity={emphasis ? 1.4 : 0}
        />
      </mesh>
      {/* strain relief boot at the cable exit */}
      <mesh position={[0, cm(D.headL) / 2, 0]}>
        <coneGeometry args={[cm(D.cableD) / 2 + OFFSETS.transducerInset, cm(OFFSETS.bootMm), 10]} />
        <meshStandardMaterial {...matProps('greenResin')} />
      </mesh>
      <mesh geometry={cable} castShadow>
        <meshStandardMaterial {...matProps('nylonPa66')} />
      </mesh>
      {/* The PCB module at the far end of the cable. This is the part the JSN
          datasheet actually sizes -- 41 x 29 x 12 mm -- and it was previously not
          modelled at all, so the only hard number available was going unused.
          It sits inside the enclosure at the cable exit, because the module is
          NOT waterproof: only the probe goes in the water. */}
      <mesh
        position={[cm(42), cm(244), 0]}
        castShadow
        receiveShadow
      >
        <boxGeometry args={[cm(D.moduleW), cm(D.moduleD), cm(D.moduleH)]} />
        <meshStandardMaterial {...matProps('pcbBlue')} />
      </mesh>
    </group>
  );
}
