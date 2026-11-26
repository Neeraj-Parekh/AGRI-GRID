/**
 * AGRI-GRID -- materials for the 3D hardware node.
 *
 * OWNER: hardware visualization engineer. ONE materials file for the whole node,
 * exactly as prompt section 6 asks. It holds no geometry and no dimensions.
 *
 * WHERE THE VALUES COME FROM. Two palettes meet here and the precedence is
 * explicit, because guessing it is how a model ends up with a colour nobody can
 * trace:
 *
 *  1. MATERIALS in ./dimensions.js -- the existing registry. Where the material
 *     is the SAME physical thing (galvanised steel, FR4, PV laminate, ABS, PVC,
 *     PA66 nylon gland, brass insert, POM, ePTFE vent) the entry is READ from
 *     there, so the node cannot drift from the mast model. Nothing is restated.
 *  2. The prompt section 6 palette -- the render parameter for the parts the
 *     registry has no entry for (black PCB, OLED glass, gold pin, blue cell
 *     wrap, rubber antenna sheath, water, soil, paddy). Each is flagged
 *     `render: true` with the reason, because prompt section 6 and the master
 *     table both state these are conventional PBR approximations, not sourced
 *     data.
 *
 * Every entry is a PLAIN descriptor. Components spread it into a
 * <meshStandardMaterial>, so this module never has to own a material lifetime
 * and cannot leak one. There is deliberately no meshBasicMaterial anywhere:
 * prompt section 6 forbids it because it kills the hardware look.
 */

import { MATERIALS } from './dimensions.js';

// Pull one registry entry and flatten it to a material descriptor, keeping the
// provenance note so the viewer can print why the colour is what it is.
function fromRegistry(key) {
  const m = MATERIALS[key];
  if (!m) throw new Error('hardwareMaterials.js: dimensions.js has no MATERIALS.' + key);
  return {
    color: m.color, roughness: m.roughness, metalness: m.metalness,
    from: 'dimensions.js MATERIALS.' + key,
  };
}

export const MAT = {
  // ---- from the existing registry -----------------------------------------
  gi: { ...fromRegistry('gi'), note: 'Mounting pole and bracket. Scene furniture, drawn in the mast section material because it IS the mast section (B1, 32 mm).' },
  fr4: { ...fromRegistry('fr4'), note: 'Board substrate and the battery shield back plate.' },
  polySolar: { ...fromRegistry('polySolar'), note: 'Solar laminate. The Rev 1 6V/1W panel is smaller than the I1 10 W panel but the same material.' },
  absGrey: { ...fromRegistry('absGrey'), note: 'Rev 1 IP65 junction box, grey. White IP67 (DD-05) is the other revision; see HARDWARE_UNKNOWN.enclosureRevision.' },
  pvc: { ...fromRegistry('pvc'), note: 'Stilling tube and the printed staff gauge.' },
  nylonPa66: { ...fromRegistry('nylonPa66'), note: 'Cable glands and every galvanic isolation piece (DD-16).' },
  brass: { ...fromRegistry('brass'), note: 'Heat-set inserts behind the lid fasteners (F4).' },
  pom: { ...fromRegistry('pom'), note: 'Lock collar / clamp / strain relief.' },
  ptfe: { ...fromRegistry('ptfe'), note: 'The single ePTFE breather vent (F8).' },
  silicone: { ...fromRegistry('silicone'), note: 'Lid gasket bead (F1).' },
  coax: { ...fromRegistry('coax'), note: 'Antenna feed from the IPEX pad. OD and bend radius are both NOT STARTED (H5), so only the colour is used.' },
  epoxyProbe: { ...fromRegistry('epoxyProbe'), note: 'Soil probe housing.' },

  // ---- prompt section 6 palette, flagged as render parameters --------------
  pcb: { color: '#1A1A1A', roughness: 0.75, metalness: 0.1, from: 'prompt s6', note: 'Matte black Heltec PCB.' },
  silver: { color: '#C0C0C0', roughness: 0.25, metalness: 0.9, from: 'prompt s6', note: 'Brushed SX1262 shield can and the ultrasonic emitting face.' },
  oledGlass: { color: '#0D1B12', roughness: 0.15, metalness: 0.2, from: 'prompt s6', note: 'Dark OLED glass; the emissive scanline plane sits on it.' },
  nickel: { color: '#B0B7BC', roughness: 0.3, metalness: 0.85, from: 'prompt s6', note: 'USB-C shell.' },
  gold: { color: '#C9A227', roughness: 0.3, metalness: 0.8, from: 'prompt s6', note: '2 x 18 header pins and the soil contact pads.' },
  greenResin: { color: '#2E7D46', roughness: 0.6, metalness: 0.0, from: 'prompt s6', note: 'Sealed JSN-SR04T resin body.' },
  steel: { color: '#B0B7BC', roughness: 0.2, metalness: 0.95, from: 'prompt s6', note: 'DS18B20 stainless probe, metalness 0.9 per prompt 4.3.' },
  pcbGreen: { color: '#2F7D46', roughness: 0.55, metalness: 0.05, from: 'prompt s6', note: 'Capacitive soil sensor solder mask.' },
  // JSN-SR04T datasheet states "Color Blue PCB board" verbatim. Added so the module
  // is the colour the manufacturer ships rather than the green of the soil sensor.
  pcbBlue: { color: '#1B4F72', roughness: 0.55, metalness: 0.05, from: 'JSN-SR04T-3.0 datasheet, "Blue PCB board"', note: 'JSN-SR04T-3.0 PCB module solder mask.' },
  blueWrap: { color: '#1565C0', roughness: 0.5, metalness: 0.1, from: 'prompt s6', note: '18650 blue wrap with a white label box.' },
  fr4Dark: { color: '#22252A', roughness: 0.55, metalness: 0.05, from: 'prompt s6', note: 'Battery shield box (black FR4).' },
  solarCell: { color: '#1C3D8A', roughness: 0.3, metalness: 0.35, from: 'prompt s6', note: 'Dark blue solar cells.' },
  alu: { color: '#9AA3AD', roughness: 0.4, metalness: 0.7, from: 'prompt s6', note: 'Solar bracket arm and clamp.' },
  absGreyLight: { color: '#D8DBDE', roughness: 0.7, metalness: 0.05, from: 'prompt s6', note: 'Light grey ABS of the Rev 1 box; absGrey above is the darker registry value.' },
  rubberBlack: { color: '#1A1A1A', roughness: 0.85, metalness: 0.0, from: 'prompt s6', note: 'Rubber antenna sheath - deliberately less shiny than the PCB so the whip reads as a different part.' },
  pvcWhite: { color: '#EFEFEF', roughness: 0.8, metalness: 0.0, from: 'prompt s6', note: 'White PVC stilling tube.' },
  white: { color: '#F5F5F2', roughness: 0.6, metalness: 0.0, from: 'prompt s6', note: 'SH1.25 battery header block and the cell label.' },

  // ---- scene furniture. No part in the BOM, no registry entry. -------------
  water: { color: '#2D78B7', roughness: 0.1, metalness: 0.3, from: 'scene furniture', note: 'Paddy water plane. The instrument page reads the same hue from the CSS --water token; here it is a scene value.' },
  soil: { color: '#6D4C41', roughness: 1.0, metalness: 0.0, from: 'prompt s6', note: 'Paddy mud plane.' },
  paddy: { color: '#79C95B', roughness: 0.9, metalness: 0.0, from: 'prompt s6', note: 'Paddy-green backdrop so the node is never read against a void.' },
  signal: { color: '#2D78B7', roughness: 0.4, metalness: 0.0, from: 'prompt s6', note: 'The 865 MHz donut shell: additive, opacity 0.06.' },
};

/** A material descriptor by key, with the same guard as the registry. */
export function material(key, over) {
  const m = MAT[key];
  if (!m) throw new Error('hardwareMaterials.js: no material ' + key);
  return { ...m, ...over };
}

/**
 * PBR-only descriptor for a material, for spreading straight into
 * <meshStandardMaterial>. The provenance fields (`from`, `note`) are stripped so
 * they are never set as properties on the material object.
 */
export function matProps(key, over) {
  const m = MAT[key];
  if (!m) throw new Error('hardwareMaterials.js: no material ' + key);
  const { color, roughness, metalness } = m;
  return { color, roughness, metalness, ...over };
}

/** Provenance for the viewer's materials note: which palette each key came from. */
export const MATERIAL_PROVENANCE = Object.fromEntries(
  Object.entries(MAT).map(([k, v]) => [k, v.from]),
);
