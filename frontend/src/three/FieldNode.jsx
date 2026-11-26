/**
 * AGRI-GRID -- the assembled field node (prompt sections 4 and 5).
 *
 * OWNER: hardware visualization engineer. This is the ASSEMBLY file: it composes
 * the component files, places each one from ASSEMBLY in ./hardware.js and passes
 * the shared props down. It states no dimension and no position of its own.
 *
 * It also owns the one thing that belongs to the node as a whole rather than to
 * one part: THE MOUNTING POLE. The 14-line BOM has no pole -- a node deployed in
 * a field has to be held up -- so it is drawn as clearly labelled SCENE FURNITURE
 * in the mast section material (B1, 32 mm), exactly the way Environment.jsx
 * labels its bunds and blades. No dimension is claimed for it.
 *
 * The exploded-view labels are NOT here: they are DOM chips in
 * HardwareLabels.jsx, reading the same anchor map this file is built from.
 */

import { cm, SCENE } from './hardware.js';
import { matProps } from './hardwareMaterials.js';
import HeltecBoard from './HeltecBoard.jsx';
import JSNUltrasonic from './JSNUltrasonic.jsx';
import DS18B20 from './DS18B20.jsx';
import SoilMoisture from './SoilMoisture.jsx';
import BatteryPack from './BatteryPack.jsx';
import SolarPanel from './SolarPanel.jsx';
import Enclosure from './Enclosure.jsx';
import Antenna from './Antenna.jsx';
import StillTube from './StillTube.jsx';
import Wiring from './Wiring.jsx';

const POLE_R = SCENE.poleDiaMm / 2;
const POLE_H = SCENE.poleTopMm;

export default function FieldNode({
  explodeAmount = 0, shell = 1, wiring = true, signal = false, emphasis = false,
}) {
  return (
    <group name="field-node">
      {/* mounting pole -- scene furniture, not a BOM item */}
      <group name="pole">
        <mesh position={[0, POLE_H / 2, 0]} castShadow receiveShadow>
          <cylinderGeometry args={[cm(POLE_R), cm(POLE_R), cm(POLE_H), 16]} />
          <meshStandardMaterial {...matProps('gi')} />
        </mesh>
        {/* stilling-tube bracket arm, also scene furniture */}
        <mesh position={[cm(-SCENE.bracketArmMm[0] / 2 - 0.4), cm(SCENE.bracketY), 0]} castShadow>
          <boxGeometry args={[cm(SCENE.bracketArmMm[0]), cm(SCENE.bracketArmMm[1]), cm(SCENE.bracketArmMm[2])]} />
          <meshStandardMaterial {...matProps('pom')} />
        </mesh>
      </group>

      <StillTube explodeAmount={explodeAmount} />
      <Enclosure explodeAmount={explodeAmount} shell={shell} />
      <HeltecBoard explodeAmount={explodeAmount} emphasis={emphasis} />
      <BatteryPack explodeAmount={explodeAmount} />
      <SolarPanel explodeAmount={explodeAmount} />
      <Antenna explodeAmount={explodeAmount} signal={signal} />
      <JSNUltrasonic explodeAmount={explodeAmount} emphasis={emphasis} />
      <DS18B20 explodeAmount={explodeAmount} />
      <SoilMoisture explodeAmount={explodeAmount} />
      <Wiring explodeAmount={explodeAmount} show={wiring} />
    </group>
  );
}
