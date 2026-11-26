/**
 * AGRI-GRID -- IP65 junction box (BOM row 12, prompt section 4.8).
 * Body, separate lid, gasket bead, two cable glands on the bottom face, one
 * ePTFE vent and a small AGRI-GRID plate on the lid. `shell` fades the body so
 * the board and cells inside stay visible without exploding the model.
 */

import { useEffect, useMemo } from 'react';
import { PART, cm, RENDER, OFFSETS } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import { partTransform } from './HardwarePart.jsx';
import { textTexture, disposeAll } from './hwTextures.js';

const D = PART('enclosure').dims;
// prompt section 9: every component file also exports its dimensions for the spec table.
// oxlint-disable-next-line react/only-export-components
export const dim = { w: D.w, h: D.h, d: D.d, unit: 'mm' };   // BOM order: 160 x 110 x 75

// The BOM gives 160 x 110 x 75 without saying which is which. The node mounts
// this on a pole, so 75 is the vertical axis and 110 is the depth.
const W = cm(D.w), H = cm(D.d), DEPTH = cm(D.h);

export default function Enclosure({ explodeAmount = 0, shell = 1 }) {
  const box = partTransform('enclosure', { explodeAmount });
  const lid = partTransform('lid', { explodeAmount });

  const plate = useMemo(
    () => textTexture({ lines: ['AGRI-GRID'], w: 512, h: 128, font: 'bold 84px ui-monospace, monospace', fg: '#8A9099' }),
    [],
  );
  useEffect(() => () => disposeAll(plate), [plate]);

  const fade = shell < 1;
  const body = { ...matProps('absGreyLight'), transparent: fade, opacity: fade ? Math.max(0.18, shell) : 1, depthWrite: !fade };

  return (
    <group position={box.position}>
      {/* body */}
      <mesh castShadow={!fade} receiveShadow>
        <boxGeometry args={[W, H, DEPTH]} />
        <meshStandardMaterial {...body} />
      </mesh>

      {/* gasket bead at the seam: the IP65 seal. F2 groove geometry is NOT STARTED. */}
      <mesh position={[0, H / 2, 0]}>
        <boxGeometry args={[W * 1.004, cm(RENDER.lidSeamMm), DEPTH * 1.004]} />
        <meshStandardMaterial {...matProps('silicone')} />
      </mesh>

      {/* two cable glands on the bottom face */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * cm(OFFSETS.glandSpacingMm), -H / 2 - cm(OFFSETS.glandBossMm[2]) / 2, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[cm(RENDER.glandDiaMm) / 2, cm(RENDER.glandDiaMm) / 2 * 0.85, cm(OFFSETS.glandBossMm[2]), 12]} />
          <meshStandardMaterial {...matProps('nylonPa66')} />
        </mesh>
      ))}

      {/* one ePTFE breather vent on the top face (F8 / DD-06) */}
      <mesh position={[cm(D.w / 2 - OFFSETS.ventInsetMm), H / 2 - cm(RENDER.lidSeamMm), 0]}>
        <cylinderGeometry args={[cm(RENDER.glandDiaMm) / 2, cm(RENDER.glandDiaMm) / 2, cm(OFFSETS.ventBossMm), 12]} />
        <meshStandardMaterial {...matProps('ptfe')} />
      </mesh>

      {/* lid: a separate part, lifted by its own explode offset */}
      <group position={lid.position}>
        <mesh castShadow={!fade} receiveShadow>
          <boxGeometry args={[W + cm(RENDER.lidOverhangMm * 2), cm(RENDER.lidHeightMm), DEPTH + cm(RENDER.lidOverhangMm * 2)]} />
          <meshStandardMaterial {...matProps('absGreyLight')} />
        </mesh>
        <mesh position={[0, cm(RENDER.lidHeightMm) / 2 + 0.005, 0]}>
          <planeGeometry args={[cm(RENDER.plateMm[0]), cm(RENDER.plateMm[1])]} />
          <meshBasicMaterial map={plate} transparent toneMapped={false} />
        </mesh>
      </group>
    </group>
  );
}
