/**
 * AGRI-GRID -- hardware data module (single source of truth for the 3D NODE).
 *
 * OWNER: hardware visualization engineer (prompt AGRI-GRID-3D-MODEL-PROMPT.md).
 * This module is the NODE side of the model. It deliberately mirrors the
 * conventions of the sibling registry ../three/dimensions.js, which owns the
 * TELESCOPING INSTRUMENT (the mast). The two are different products of the same
 * project and their numbers are kept in separate files so neither can silently
 * pick up the other's dimensions.
 *
 *   src/three/dimensions.js  -> AGRI-GRID V2 telescoping mast instrument
 *   src/three/hardware.js    -> AGRI-GRID Rev 1 field node (this file)
 *
 * RULES THIS FILE OBEYS, inherited from dimensions.js:
 * 1. Every value carries its provenance: a `source` naming the document, and a
 *    `basis` from TAGS_H (DIRECT SOURCE / DERIVED / RANGE / ASSUMPTION).
 * 2. Anything not settled lives in HARDWARE_UNKNOWN with only `note` + `why`,
 *    never a fabricated value.
 * 3. No number is written twice: components import it, they never restate it.
 * 4. Units. Every dimension in this file is MILLIMETRES, exactly like
 *    dimensions.js. The scene works in CENTIMETRES (prompt section 3.2: 1 unit
 *    = 1 cm), so cm() converts once, here, at the boundary. No component ever
 *    multiplies by 0.1 itself.
 *
 * SOURCE DOCS (the only authority for every number in this file):
 *   AGRI-GRID-3D-MODEL-PROMPT.md section 3.1/3.2/3.3 (the verified datasheet
 *     figures -- Heltec 50.2 x 25.5 x 10.2, SX1262 +22 dBm / -134 dBm / 170 dB,
 *     IN865 865-867 MHz 30 dBm EIRP, dense crop 3-5 km).
 *   AGRI-GRID-BUILD-PLAN.md sections 3 (BOM), 4 (sensor specs), 16 (power).
 *   documentation/lora-technical/01..07 (Heltec, SX1262, IN865, deep sleep,
 *     ESP32-S3, range, ThingsBoard).
 *
 * WHERE THIS FILE DELIBERATELY DISAGREES WITH THE MAST REGISTRY. dimensions.js
 * describes the V2 re-engineered node: a 180 x 200 x 140 mm white IP67 box
 * (E1), a 260 x 170 x 18 mm 10 W panel (I1) and a 20 deg tilt (I2). The Rev 1
 * hackathon node modelled here is the smaller product actually on the bench:
 * a 160 x 110 x 75 mm grey IP65 box and an 84 x 70 x 3 mm 6V/1W panel. The
 * prompt is the authority for the node, so the node values are used and the
 * disagreement is recorded in HARDWARE_UNKNOWN.enclosureRevision and
 * HARDWARE_UNKNOWN.solarRevision rather than silently reconciled. Where the
 * two agree (cells, glands, PCB material) the mast registry's MATERIALS keys
 * are reused instead of a second palette being defined.
 *
 * CONTRACT BINDING, added with the Blender rebuild. The rule above says a
 * number is written once. The rebuild made that rule checkable: the geometry
 * lives in `public/blender/mechanical-contract.json`, Blender builds the node
 * from it, and `mechanicalContract.js` binds each part below to its contract
 * block. `CONTRACT_PARITY` is computed BEFORE the binding is applied, so it is
 * a record of what this registry used to claim, and `applyContract` then writes
 * the contract's values in. Anything the two sides still disagree on shows up
 * in `CONTRACT_PARITY.mismatches` instead of in a render that does not match
 * its own STL.
 */

import {
  CONTRACT, CONTRACT_REV, REVISION, TOPOLOGY, SITE, RENDER_PARAMS, BINDINGS,
  CONTRACT_PATH, CONTRACT_MM, CONTRACT_SUMMARY, contractParity, applyContract,
} from './mechanicalContract.js';

export const TAGS_H = {
  DIRECT_SOURCE: 'DIRECT SOURCE',
  DERIVED: 'DERIVED',
  RANGE: 'RANGE',
  ASSUMPTION: 'SCENE ASSUMPTION',
};

// The three detail tiers of prompt section 7.2. Every part carries one, and the
// viewer prints the tier next to the part so nobody reads a can as silicon.
export const TIER = {
  BOARD: { n: 1, label: 'Tier 1 board-level' },
  SUB: { n: 2, label: 'Tier 2 sub-assembly' },
  IC: { n: 3, label: 'Tier 3 IC-level (labelled block only)' },
};

// ---------------------------------------------------------------------------
// SOURCES
// ---------------------------------------------------------------------------
export const SOURCES = {
  prompt: 'AGRI-GRID-3D-MODEL-PROMPT.md s3.1/3.2/3.3 (verified datasheet figures)',
  plan: 'AGRI-GRID-BUILD-PLAN.md s3 BOM, s4 sensors, s16 power',
  heltec: 'documentation/lora-technical/01-heltec-wifi-lora-32-v3-specs.md',
  sx1262: 'documentation/lora-technical/02-sx1262-lora-chip-specifications.md',
  in865: 'documentation/lora-technical/03-lorawan-india-frequency-plan.md',
  sleep: 'documentation/lora-technical/04-esp32-deep-sleep-power.md',
  soc: 'documentation/lora-technical/05-esp32-soc-overview.md',
  range: 'documentation/lora-technical/06-lora-range-calculation.md',
  thingsboard: 'documentation/lora-technical/07-thingsboard-integration.md',
  render: 'render parameter, not sourced (conventional PBR approximation)',
  furniture: 'scene furniture, no master-table row, labelled as such in the UI',
  // ---- datasheet lookups, 2026-10-10. Each of these was fetched and read, and
  // each is cited so a reader can re-check the figure against the PDF.
  cell18650: 'Tenergy ICR18650 datasheet: diameter (max) 18.40 mm, height (max) 65.00 mm. https://www.datasheetcafe.com/18650-datasheet/',
  jsnDatasheet: 'JSN-SR04T-3.0 datasheet (Manorshi): module 41 x 29 x 12 mm, 21-600 cm, +-3 mm, 75 deg beam angle. https://www.manorshi.com',
  jsnProbe: 'PLACEHOLDER: the JSN-SR04T datasheet gives the PCB module size only, not the probe head. Head 22 x 13 mm is unverified.',
  soilMoisture: 'Capacitive soil moisture v1.2: 98 x 23 mm sensing area. https://componentindex.net/components/soil-moisture/',
  ds18b20Chip: 'Maxim/Analog DS18B20 datasheet covers the BARE CHIP only (8-pin SO 150 mil / uSOP / 3-pin TO-92). It states no probe dimensions. https://www.analog.com/media/en/technical-documentation/data-sheets/DS18B20.pdf',
  ds18b20Probe: 'PLACEHOLDER: the waterproof probe assembly is an aftermarket item with no datasheet. 6 x 50 mm is unverified.',
  oledModule: 'PLACEHOLDER: the 14 x 10 x 1.5 figure describes the glass area, not the module PCB. A generic 0.96 in SSD1306 I2C module measures about 27-28 mm square, which is materially different and unresolvable without the Heltec board in hand.',
  placeholder: 'PLACEHOLDER: chosen to occupy space in the model. Not a sourced, ordered or measured part.',
  // The build contract. Where a PARTS dims key is bound in
  // mechanicalContract.js, THIS file is no longer the authority for that number
  // -- the contract is, and applyContract() below writes it in. Blender reads the
  // same JSON, so a render and this viewer cannot disagree about a dimension
  // without the parity table saying so.
  contract: 'frontend/public/blender/mechanical-contract.json (the same file build_agri_grid_node.py reads to produce the renders and the STLs)',
};

// ---------------------------------------------------------------------------
// BILL OF MATERIALS. Order IS the assembly order used by the explode view
// (prompt section 3.2 numbering). `dims` are millimetres.
// ---------------------------------------------------------------------------
export const PARTS = [
  {
    id: 'heltecBoard', name: 'Heltec WiFi LoRa 32 V3', file: 'HeltecBoard.jsx',
    tier: TIER.BOARD.n, mat: 'pcb', hex: '#1A1A1A',
    dims: { w: 50.2, h: 25.5, d: 10.2 },
    role: 'ESP32-S3 + SX1262 + OLED main board',
    note: 'E3 board is the same FR4 as MATERIALS.fr4 in dimensions.js, but the Heltec PCB is black and carries the radio can, the OLED and the headers, so its outline is the prompt 3.1 figure.',
    source: SOURCES.prompt,
  },
  {
    id: 'sx1262Can', name: 'SX1262 RF shield can', file: 'HeltecBoard.jsx',
    tier: TIER.IC.n, mat: 'silver', hex: '#C0C0C0',
    dims: { w: 15, h: 15, d: 2.6 },
    role: 'shielded can over the 6 x 6 mm QFN radio',
    note: 'Tier 3: the silicon is not modelled. The QFN 6 x 6 mm package is shown as this can and nothing finer is drawn.',
    source: SOURCES.prompt,
  },
  {
    id: 'oled', name: '0.96 in OLED display', file: 'HeltecBoard.jsx',
    tier: TIER.SUB.n, mat: 'oledGlass', hex: '#0D1B12',
    // GENERIC 0.96 in SSD1306 I2C module, not a Heltec-specific figure: the
    // module PCB measures about 27.8 mm square, and the glass active area is
    // about 21.7 x 10.8 mm inside it. The previous 14 x 10 x 1.5 described the
    // GLASS only and so drew the display roughly half the size of the module it
    // ships on -- which also put it on top of the SX1262 can.
    dims: { w: 27.8, h: 27.8, d: 1.6, glassW: 21.7, glassH: 10.8 },
    role: '128 x 64 local readout',
    note: 'Generic module PCB. The scanline plane is emissive and lights with the `emphasis` prop; the glyphs are drawn procedurally on a canvas at runtime, so no font is fetched.',
    source: SOURCES.prompt,
  },
  {
    id: 'usbC', name: 'USB-C connector', file: 'HeltecBoard.jsx',
    tier: TIER.SUB.n, mat: 'nickel', hex: '#B0B7BC',
    dims: { w: 9, h: 7, d: 3 },
    role: 'service / flash port',
    note: 'Nickel shell. Reuses the ss304 steel of the mast registry in tone; this is a separate render entry because the connector is a different assembly.',
    source: SOURCES.prompt,
  },
  {
    id: 'headerPins', name: '2 x 18 header pins', file: 'HeltecBoard.jsx',
    tier: TIER.SUB.n, mat: 'gold', hex: '#C9A227',
    dims: { w: 2.54, h: 5, d: 2.54, stripLength: 43.18 },
    role: 'where the sensor harness lands',
    note: '2.54 mm pitch, 5 mm tall, gold. The GPIO wires in Wiring.jsx attach to these pins.',
    source: SOURCES.prompt,
  },
  {
    id: 'jsn', name: 'JSN-SR04T-3.0 waterproof ultrasonic', file: 'JSNUltrasonic.jsx',
    extern: true,
    tier: TIER.SUB.n, mat: 'greenResin', hex: '#2E7D46',
    // headD / headL / cableL / cableD describe the PROBE and its cable. The
    // PCB MODULE at the other end of the cable is moduleW / moduleH / moduleD,
    // taken from the datasheet. The module was previously not modelled at all,
    // so the one hard number the datasheet gives was going unused.
    dims: { headD: 24, headL: 42, cableL: 3000, cableD: 6,
            moduleW: 41, moduleH: 29, moduleD: 12 },
    role: 'paddy water depth (AWD)',
    note: 'Datasheet: 21-600 cm range, +-3 mm accuracy, 75 deg beam angle, 40 kHz, 3.0-5.5 V, max 8 mA. Probe head is IP67 with the silver emitting face DOWN into the stilling tube. Cable 3 m long is drawn shortened; see CABLE_RENDER. The 41 x 29 x 12 mm PCB module is a DATASHEET figure; the 22 x 13 mm head is NOT - see SOURCES.jsnProbe.',
    source: SOURCES.jsnDatasheet,
  },
  {
    id: 'ds18b20', name: 'DS18B20 waterproof probe', file: 'DS18B20.jsx',
    extern: true,
    tier: TIER.SUB.n, mat: 'steel', hex: '#B0B7BC',
    dims: { probeD: 6, probeL: 50, cableL: 1000, cableD: 4 },
    role: 'water temperature',
    note: 'Submerged in the paddy water in the Rev 1 node. The V2 mast registry instead puts the probe at 150 mm in soil (D8). The Maxim datasheet states the BARE CHIP packages (8-pin SO 150 mil / uSOP / 3-pin TO-92) and no probe dimensions, so probeD and probeL are placeholders for an aftermarket assembly.',
    source: SOURCES.ds18b20Chip,
  },
  {
    id: 'soil', name: 'Capacitive soil moisture v1.2', file: 'SoilMoisture.jsx',
    extern: true,
    tier: TIER.SUB.n, mat: 'pcbGreen', hex: '#2F7D46',
    dims: { tineL: 160, tineDia: 11, pitch: 19,
            bodyW: 58, bodyH: 52, bodyD: 34 },
    role: 'soil moisture, corrosion-free',
    note: 'Fork-style: two tines 98 x 23 x 5 mm with a 15 mm gap, gold contact pads on the inner faces.',
    source: SOURCES.prompt,
  },
  {
    id: 'cell', name: '18650 Li-ion 3400 mAh', file: 'BatteryPack.jsx',
    tier: TIER.BOARD.n, mat: 'blueWrap', hex: '#1565C0',
    dims: { d: 18.4, l: 65 },
    role: 'energy store, 2 cells',
    note: 'Diameter is the MAXIMUM from the Tenergy ICR18650 datasheet (18.40 mm), not a nominal 18 -- a 2-slot holder has to clear the largest cell that fits, so the maximum is the figure that matters. Height 65.00 mm, also a maximum.',
    source: SOURCES.cell18650,
  },
  {
    id: 'shield', name: '18650 battery shield', file: 'BatteryPack.jsx',
    tier: TIER.BOARD.n, mat: 'fr4Dark', hex: '#22252A',
    dims: { w: 55, h: 30, d: 22 },
    role: 'charge + MOSFET cut between reads',
    note: 'The MOSFET cut is the documented fix for the Heltec quiescent current (BUILD-PLAN s16).',
    source: SOURCES.prompt,
  },
  {
    id: 'solar', name: 'Solar panel 6V / 1W', file: 'SolarPanel.jsx',
    extern: true,
    tier: TIER.BOARD.n, mat: 'solarCell', hex: '#1C3D8A',
    dims: { w: 200, h: 125, d: 4, bracketW: 58, bracketD: 30, bracketH: 58 },
    role: 'recharge, nodes only (gateway on USB)',
    note: 'Tilt default is the sourced I2 20 deg of the mast registry, which sits inside the prompt 30 deg and the sourced 15-30 deg band. See HARDWARE_UNKNOWN.solarRevision.',
    source: SOURCES.prompt,
  },
  {
    id: 'enclosure', name: 'IP65 junction box', file: 'Enclosure.jsx',
    extern: true,
    tier: TIER.BOARD.n, mat: 'absGreyLight', hex: '#D8DBDE',
    dims: { w: 160, h: 110, d: 75 },
    role: 'enclosure',
    note: 'Grey ABS, lid + gasket + 2 cable glands. See HARDWARE_UNKNOWN.enclosureRevision for the V2 white IP70 box this replaces.',
    source: SOURCES.prompt,
  },
  {
    id: 'antenna', name: 'SMA antenna 865 MHz', file: 'Antenna.jsx',
    extern: true,
    tier: TIER.BOARD.n, mat: 'rubberBlack', hex: '#1A1A1A',
    dims: { d: 11, l: 168 },
    role: 'IN865 uplink whip',
    note: 'A >=87 mm 1/4-wave at 866 MHz is about 2.15 dBi (H6 derived, dimensions.js). A vertical whip radiates a DONUT, so the signal shell is a torus, not a sphere.',
    source: SOURCES.prompt,
  },
  {
    id: 'stillTube', name: 'PVC stilling tube', file: 'StillTube.jsx',
    extern: true,
    tier: TIER.BOARD.n, mat: 'pvcWhite', hex: '#EFEFEF',
    dims: { d: 75, l: 430, t: 2.6 },
    role: 'damps wave ripple on the ultrasonic head',
    note: 'Open at both ends with two ingress slots so the interior and the head stay visible; D15 inlet-hole count is OPEN, so the slots are a render pattern.',
    source: SOURCES.prompt,
  },
];

// ---------------------------------------------------------------------------
// CONTRACT BINDING
// ---------------------------------------------------------------------------
// PARITY FIRST, BIND SECOND. The order matters: contractParity() reads the dims
// this file was written with, so it is a truthful record of the drift between
// the registry and the geometry. applyContract() then overwrites those dims
// with the contract's, so every component downstream renders the same numbers
// Blender does. Doing it the other way round would report a clean table every
// time by comparing the contract against itself.
export const CONTRACT_PARITY = contractParity(PARTS);
applyContract(PARTS);

export {
  CONTRACT, CONTRACT_REV, REVISION, TOPOLOGY, SITE, RENDER_PARAMS, BINDINGS,
  CONTRACT_PATH, CONTRACT_MM, CONTRACT_SUMMARY,
};

export const dim = (id) => {
  const p = PARTS.find((x) => x.id === id);
  if (!p) throw new Error('hardware.js: no part with id ' + id);
  return { w: p.dims.w, h: p.dims.h ?? p.dims.headL, d: p.dims.d, unit: 'mm', id };
};

export const PART = (id) => {
  const p = PARTS.find((x) => x.id === id);
  if (!p) throw new Error('hardware.js: no part with id ' + id);
  return p;
};

// ---------------------------------------------------------------------------
// GPIO PIN MAP (prompt section 3.3). This is the wiring story: Wiring.jsx draws
// one drooping wire per row, in the colour below, from the named header pin to
// the named part. Nothing else is drawn, so there is no unexplained wire.
// `trace` marks the two links that are internal PCB traces rather than a wire.
// ---------------------------------------------------------------------------
export const GPIO_PINS = [
  {
    pin: 'GPIO 12', net: 'JSN-SR04T TRIG', partId: 'jsn', colour: 'Yellow', hex: '#F2C744',
    note: 'Trigger pulse out. Drives the sealed transducer inside the stilling tube.',
    source: SOURCES.prompt,
  },
  {
    pin: 'GPIO 13', net: 'JSN-SR04T ECHO', partId: 'jsn', colour: 'Green', hex: '#3F9B4F',
    note: 'Echo time-of-flight in. With TRIG this is the AWD water-depth channel.',
    source: SOURCES.prompt,
  },
  {
    pin: 'GPIO 15', net: 'DS18B20 DATA (OneWire, +4.7 kOhm pull-up)', partId: 'ds18b20', colour: 'White', hex: '#EDEDED',
    note: 'OneWire bus. The 4.7 kOhm pull-up is drawn on the board and is named in the label.',
    source: SOURCES.plan,
  },
  {
    pin: 'GPIO 34', net: 'Capacitive soil moisture (analog)', partId: 'soil', colour: 'Blue', hex: '#2F6FD0',
    note: 'ADC input. ESP32-S3 has 34 GPIO and a 12-bit ADC over 18 channels.',
    source: SOURCES.prompt,
  },
  {
    pin: 'GPIO 35', net: 'Battery voltage (divide-by-2 divider, 2 x 100 kOhm)', partId: 'shield', colour: 'Orange', hex: '#E08A2E',
    note: 'Divider scaled so a 2S pack reads inside the ADC range. Alert below 20 %.',
    source: SOURCES.plan,
  },
  {
    pin: 'SPI', net: 'SX1262 SCK / MISO / MOSI / NSS', partId: 'sx1262Can', colour: 'Grey', hex: '#9AA3AD',
    trace: true,
    note: 'Internal traces on the board, not a flying lead: the radio is on the same PCB.',
    source: SOURCES.prompt,
  },
  {
    pin: 'IPEX1.0', net: '865 MHz SMA antenna', partId: 'antenna', colour: null, hex: null,
    trace: true,
    note: 'RF feed, coax. No wire colour is documented for it and none is invented.',
    source: SOURCES.prompt,
  },
];

// ---------------------------------------------------------------------------
// VERIFIED RF / SOC SPECS (prompt section 3.1, traced to documentation/).
// ---------------------------------------------------------------------------
export const RF = {
  board: {
    model: 'Heltec WiFi LoRa 32 V3',
    sizeMm: [50.2, 25.5, 10.2],
    mcu: 'ESP32-S3FN8 (Xtensa LX7 dual-core, 240 MHz)',
    radio: 'SX1262',
    display: '0.96 in 128 x 64 OLED',
    ports: 'Type-C USB, SH1.25 battery header, IPEX1.0 antenna connector, 2 x 18 headers',
    note: 'The Heltec datasheet states max TX power 21 +/- 1 dBm as shipped; +22 dBm is the SX1262 chip maximum. Both are shown and neither is inflated.',
    source: SOURCES.heltec,
  },
  sx1262: {
    package: 'QFN 6 x 6 mm, 48-pin, under the shield can',
    band: '150-960 MHz',
    txDbm: 22, sensDbm: -134, linkBudgetDb: 170, sensNote: 'SF12 / BW125',
    current: { txMa: 120, rxMa: 5, sleepUa: 1 },
    voltage: '1.8-3.7 V', spi: 'up to 16 MHz',
    source: SOURCES.sx1262,
  },
  esp32: {
    gpio: 34, adcBits: 12, adcChannels: 18,
    deepSleepUa: 10, hibernationUa: 5, cores: 2, mhz: 240,
    source: SOURCES.soc,
  },
  in865: {
    band: 'IN865-867 (865-867 MHz)', eirpDbm: 30,
    dutyCycle: 'no mandatory duty-cycle restriction in India',
    channelsMhz: [865.0625, 865.4025, 865.985],
    dataRates: [
      { dr: 'DR0', sf: 'SF12', bw: 'BW125', bps: 250 },
      { dr: 'DR5', sf: 'SF7', bw: 'BW125', bps: 5470 },
    ],
    payloadBytes: { low: 51, high: 115, lowRange: 'DR0-DR2', highRange: 'DR3-DR5' },
    source: SOURCES.in865,
  },
  range: {
    denseCropKm: [3, 5], lightVegKm: [5, 10], openFieldKm: [10, 15],
    note: 'Dense crops (corn, sugarcane, paddy) 3-5 km at SF12; light vegetation 5-10 km; open field 10-15 km.',
    source: SOURCES.range,
  },
};

// ---------------------------------------------------------------------------
// POWER (prompt section 7.1 flow callouts). The 295-day figure is ARITHMETIC
// from the plan, not a measurement, and the honest claim is the 6-10 month band
// with the 1-3 month failure mode named.
// ---------------------------------------------------------------------------
export const POWER = {
  cellCapacityMah: 3400,
  cellCount: 2,
  usableAt85PctMah: 4420,
  txCyclesPerDay: 288,
  activeSecondsPerCycle: 2.1,
  avgDrawMa: 0.48,
  solarMa: 160,
  deepSleepUa: 10,
  heltecQuiescentUa: 100,
  monthsClaim: [6, 10],
  monthsIfQuiescent: [1, 3],
  batteryOnlyDays: 295,
  fix: 'MOSFET cut of board power between reads, because the Heltec V3 quiescent current (~100 uA+) otherwise dominates and drops the 6-10 months to 1-3.',
  note: 'Arithmetic: 3400 mAh / 0.48 mA = 7083 h = 295 days. That is a power-budget calculation, not a field measurement -- the plan lists battery-life measurement as a next step.',
  source: SOURCES.plan,
};

// ---------------------------------------------------------------------------
// SCENE CONSTANTS. Millimetres, same as dimensions.js. The mast axis is +Y,
// datum B (ground / plot floor) is y = 0, exactly as in dimensions.js, so the
// two models share a vertical convention. The water plane sits at 45 mm, which
// is the default level the instrument page opens at and is inside the L8
// 0-150 mm working band of dimensions.js.workingWaterDepthBand.
// ---------------------------------------------------------------------------
export const SCENE = {
  groundY: 0,
  waterLevelMm: 45,
  waterBandMm: 150,               // L8, dimensions.js.workingWaterDepthBand
  soilPlaneMm: 3000,              // scene furniture extent
  poleDiaMm: 32,                  // scene furniture: the GI 32 mm section (B1, dimensions.js)
  poleTopMm: 545,
  bracketArmMm: [14, 90, 14],     // scene furniture: stilling-tube bracket (B12 bracket set is OPEN)
  bracketY: 170,
  labelHeightMm: 24,             // how far an Html callout floats above its part
};

// ---------------------------------------------------------------------------
// ASSEMBLY TRANSFORMS. The prompt section 5 table is NOT used verbatim and the
// reason is recorded rather than hidden: it places the board at [-25, 0, 20]
// cm and the soil probe at [60, 20, -45] cm, i.e. 25-60 cm from a 16 x 11 cm
// box, which no board can be inside of. The INTENT of every row is kept (board
// laid flat inside the box, battery opposite it, antenna through the top right,
// ultrasonic head down inside the stilling tube, tube hanging below the box,
// probe submerged, tines buried, panel tilted on a bracket) and the coordinates
// are derived from the section 3.2 dimensions instead. Each row states the
// derivation in `why`.
//
// rank is the section 3.2 BOM index, foot to tip, and drives the explode offset
// rank * EXPLODE_STEP along `dir`.
// ---------------------------------------------------------------------------
export const EXPLODE_STEP_MM = 18;   // prompt 5: dir * (i * 18), in scene mm

export const ASSEMBLY = [
  {
    id: 'heltecBoard', rank: 0, dir: [0, 1, 0],
    pos: [-26, 590, 0], rot: [-90, 0, 0],
    why: 'Laid flat inside the box: 50.2 along x, 25.5 along z after the -90 deg roll. x -26 keeps it inside the 160 mm interior with the wall at 3 mm (E2).',
  },
  // The four rows below are BOARD-LOCAL offsets in millimetres, not world
  // positions: they are placed by HeltecBoard.jsx as children of the board group
  // (prompt section 3.2 puts all four in that one file), and their explode offset
  // lifts them clear of the board.
  {
    id: 'sx1262Can', rank: 1, dir: [0, 1, 0], localTo: 'heltecBoard',
    pos: [18, 0, 3.1], rot: [0, 0, 0],
    why: 'Right third of the board, per prompt 4.1: the radio can the antenna is anchored to. z 3.1 = 1.6 PCB + 1.5 of the 3 mm can height.',
  },
  {
    id: 'oled', rank: 2, dir: [0, 1, 0], localTo: 'heltecBoard',
    pos: [-22, 0, 2.35], rot: [0, 0, 0],
    why: 'Left third of the board, per prompt 4.1. z 2.35 = 1.6 PCB + 0.75 of the 1.5 mm module.',
  },
  {
    id: 'usbC', rank: 3, dir: [1, 0, 0], localTo: 'heltecBoard',
    pos: [-23.6, 0, 5.1], rot: [0, 0, 0],
    why: 'On the short edge of the laid-flat board, protruding 3 mm past the 50.2 mm outline.',
  },
  {
    id: 'headerPins', rank: 4, dir: [0, 1, 0], localTo: 'heltecBoard',
    pos: [0, 8.25, 1.6], rot: [0, 0, 0],
    why: 'Two rows of 18 at the 2.54 mm pitch along the long edge (18 x 2.54 = 45.7 mm fits the 50.2 mm board); the GPIO wires land here.',
  },
  {
    id: 'jsn', rank: 5, dir: [0, 1, 0],
    pos: [-108, 306, 0], rot: [0, 0, 0],
    why: 'Head inside the top of the stilling tube. The part is modelled with its emitting face already pointing at local -Y, so it needs no assembly rotation: 306 mm is 261 mm above the 45 mm water plane, which clears the JSN 21-23 cm blind distance recorded in dimensions.js D4.',
  },
  {
    id: 'ds18b20', rank: 6, dir: [1, 0, 0],
    pos: [35, 35, -32], rot: [0, 0, 0],
    why: 'Submerged in the paddy water: probe spans 10-60 mm against the 45 mm water plane. Kept off the MCU and off the moisture probe per D8.',
  },
  {
    id: 'soil', rank: 7, dir: [1, 0, -0.35],
    pos: [115, -49, 25], rot: [0, 0, 0],
    why: 'Buried in the soil, tines 98 mm long running from the soil surface down. 115 mm is clear of the stilling tube and of the mast.',
  },
  {
    id: 'cell', rank: 8, dir: [0, 1, 0],
    pos: [42, 604, 0], rot: [0, 0, 90],
    why: 'Two 18650 cells lying along x inside the box, 6 mm apart, on the side opposite the board.',
  },
  {
    id: 'shield', rank: 9, dir: [0, -1, 0],
    pos: [42, 578, 0], rot: [0, 0, 0],
    why: 'Below the cells inside the box; this is the MOSFET-cut board.',
  },
  {
    id: 'solar', rank: 10, dir: [0, 1, -0.6],
    pos: [0, 690, -85], rot: [-20, 0, 0],
    why: 'Tilted 20 deg, the sourced I2 value, on a bracket that stands off the box top. +Z is the low edge so water runs away from the enclosure.',
  },
  {
    id: 'enclosure', rank: 11, dir: [0, -1, 0],
    pos: [0, 600, 0], rot: [0, 0, 0],
    why: 'Sits on the mounting pole top; the pole top is scene furniture, not a BOM item.',
  },
  {
    id: 'lid', rank: 11, dir: [0, 1, 0], localTo: 'enclosure',
    pos: [0, 37.5, 0], rot: [0, 0, 0],
    why: 'Board-local to the enclosure: the lid is a separate part sitting on the seam, 1.5 mm above the 75 mm top face. It shares rank 11 with the box but lifts UP while the box drops, which is the exploded-view convention for a lid.',
  },
  {
    id: 'antenna', rank: 12, dir: [0, 1, 0],
    pos: [66, 639, 26], rot: [-12, 0, 9],
    why: 'Emerges through the box top right with a slight tilt. 66 x 26 puts it clear of the 80 mm box half-width and still short of the 87 mm H6 keep-out from metal.',
  },
  {
    id: 'stillTube', rank: 13, dir: [-1, 0, 0],
    pos: [-108, 170, 0], rot: [0, 0, 0],
    why: 'Hangs below the box on a bracket, bottom 25 mm into the 45 mm water plane, top 320 mm, which is above the head it carries.',
  },
];

// Cables are drawn SHORTENED. A 3 m ultrasonic run and a 1 m OneWire run cannot
// be shown inside a node frame that is itself under a metre tall without the
// cable leaving the viewport, so the drawn length is a render stand-in and the
// true length is printed in the label. The mast registry records the same
// compromise for its G5 service loop.
export const CABLE_RENDER = {
  jsnMm: 250,        // drawn; true length 3000 mm (the run only has to reach the gland)
  ds18b20Mm: 480,    // drawn; true length 1000 mm
  soilMm: 520,       // drawn; NO cable length is documented for the soil sensor at all
  shieldMm: 120,     // drawn; internal harness, no BOM length
  sagMm: 26,         // droop at mid-span, a render choice
  soilSource: 'render value - the prompt documents no soil-sensor cable length',
  note: 'Cable LENGTHS above are render stand-ins for viewport fit. The BOM lengths (3000 / 1000 mm) are the documented ones and appear in the labels and the spec table.',
};

// ---------------------------------------------------------------------------
// GRID TOPOLOGY (prompt section 4.10). THE STAR. Node positions are in METRES
// and are representative, not surveyed: the real spacing between a Zone NW edge
// node and a Zone S centre node is kilometres, so the render scale below is a
// declared factor and the view says so. Link labels are drawn as text in the
// WebGL scene and repeated as a DOM table so they are selectable.
// ---------------------------------------------------------------------------
export const GRID = {
  gateway: {
    id: 'GW', name: 'Gateway', pos: [0, 0, 18],
    role: 'ESP32 + SX1262 + Wi-Fi uplink + OLED (the gateway is on USB power, not solar, per the BOM)',
    uplink: 'Wi-Fi / MQTT -> ThingsBoard + Agri Stack',
    emphasis: false,
  },
  nodes: [
    {
      id: 'A', name: 'Node A', zone: 'Zone NW', place: 'Field Edge', pos: [-15, 0, 2],
      emphasis: false, note: 'Zone NW / Field Edge. Solar + 18650.',
    },
    {
      id: 'B', name: 'Node B', zone: 'Zone NE', place: 'Field Edge', pos: [15, 0, 2],
      emphasis: true,
      note: 'DEMO STORY: rapid water-level decline. This is the node the callout asks the judge to look at.',
    },
    {
      id: 'C', name: 'Node C', zone: 'Zone S', place: 'Field Center', pos: [0, 0, -6],
      emphasis: false, note: 'Zone S / Field Center. Solar + 18650.',
    },
  ],
  // Render scale, NOT a dimension: 5 model metres stand for 1 real kilometre.
  modelMetresPerKm: 5,
  scaleBarMm: 5000,
  spacingLabel: 'DEMO - representative node spacing. Real spacing is kilometres; 5 model metres = 1 km.',
  linkLabel: 'IN865 865 MHz',
  rssiLabel: 'SF12 / BW125, DR0 250 bps',
  clouds: [
    { label: 'ThingsBoard', sub: 'dashboards, rule engine, alarms' },
    { label: 'Agri Stack', sub: 'farmer identity, UFSI schema' },
    { label: 'FastAPI + IsolationForest', sub: 'on-gateway edge anomaly detection' },
  ],
  source: SOURCES.in865,
};

// ---------------------------------------------------------------------------
// FLOW MODE CALLOUTS (prompt section 7.1). Both paths read exactly as the
// architecture does; no step is added and none is renamed.
// ---------------------------------------------------------------------------
export const FLOW = {
  dataPath: [
    { id: 'jsn', label: 'JSN-SR04T', sub: 'GPIO 12 TRIG / GPIO 13 ECHO', partId: 'jsn' },
    { id: 'ds18b20', label: 'DS18B20', sub: 'GPIO 15 OneWire, +4.7 kOhm', partId: 'ds18b20' },
    { id: 'soil', label: 'Capacitive soil v1.2', sub: 'GPIO 34 analog', partId: 'soil' },
    { id: 'esp32', label: 'ESP32-S3', sub: 'core 0 radio, core 1 inference', partId: 'heltecBoard' },
    { id: 'sx1262', label: 'SX1262', sub: '+22 dBm TX, -134 dBm SF12', partId: 'sx1262Can' },
    { id: 'lora', label: 'LoRa 865 MHz', sub: 'IN865, 30 dBm EIRP', partId: 'antenna' },
    { id: 'gateway', label: 'Gateway', sub: 'star grid, one hop', partId: null },
    { id: 'cloud', label: 'ThingsBoard / Agri Stack', sub: 'Wi-Fi / MQTT', partId: null },
  ],
  powerPath: [
    { id: 'solar', label: 'Solar 6V / 1W', sub: 'nodes only; gateway on USB', partId: 'solar' },
    { id: 'shield', label: 'Battery shield', sub: 'MOSFET cut between reads', partId: 'shield' },
    { id: 'cells', label: '18650 x2', sub: '3.7 V, 3400 mAh each', partId: 'cell' },
    { id: 'board', label: 'Heltec board', sub: '3.3 V rail', partId: 'heltecBoard' },
  ],
  computeLanes: [
    { id: 'radio', label: 'Core 0 - radio', sub: 'LoRa TX/RX, SPI up to 16 MHz' },
    { id: 'inference', label: 'Core 1 - inference', sub: 'on-device anomaly detection, <100 ms' },
  ],
  deepSleep: 'Deep sleep ~10 uA per core (ESP32-S3). Hibernation ~5 uA.',
  batteryHonest: 'Honest claim: 6-10 months battery-only with true deep sleep. The Heltec V3 quiescent current (~100 uA+) can cut that to 1-3 months, which is why a MOSFET cuts board power between reads.',
  batteryArithmetic: '3400 mAh / 0.48 mA average = 295 days. That is a power-budget calculation, not a field measurement.',
  samplePacket: ['nodeId', 'waterLevel (cm)', 'temperature (C)', 'soilMoisture (%)', 'batteryVoltage (V)', 'timestamp'],
};

// ---------------------------------------------------------------------------
// HARDWARE_UNKNOWN -- everything this model needs that no document settles.
// Same shape as UNKNOWN_DIMENSIONS in dimensions.js: note + why, no value.
// ---------------------------------------------------------------------------
export const HARDWARE_UNKNOWN = {
  enclosureRevision: {
    note: 'The node enclosure is 160 x 110 x 75 mm grey IP65 per the prompt BOM; the V2 mast registry carries 180 x 200 x 140 mm white IP67 (E1) with DD-05 freezing white on thermal grounds.',
    why: 'Two live revisions. The prompt is the authority for the node being modelled, so the smaller grey box is drawn and the white IP67 box is NOT. Which revision ships is not documented, so no single value is adopted.',
  },
  solarRevision: {
    note: 'The node panel is 84 x 70 x 3 mm 6V/1W per the prompt BOM; the V2 registry carries 260 x 170 x 18 mm 10 W poly (I1) with the 1.4 corrections note about Voc 7.2-8.4 V exceeding the TP4056 maximum.',
    why: 'Same revision conflict as the enclosure. The Rev 1 panel is drawn; the electrical trap in the V2 note still applies to any panel over 5 V and is repeated in the flow callout.',
  },
  stillingWellDiameter: {
    note: 'The prompt models a PVC stilling tube at 50 mm; the V2 registry specifies a stilling WELL at 100 mm (D14) and makes the well mandatory because a 100 mm bore forces the 60 deg beam to reflect off the wall.',
    why: 'OPEN conflict, two different parts with the same job. The prompt 50 mm tube is drawn because it is the BOM item; the 100 mm well argument is recorded so nobody reads the tube as wave-damped enough for a wide-beam sensor without the wall reflection.',
  },
  ds18b20Placement: {
    note: 'The prompt puts the DS18B20 probe submerged in the paddy water; the V2 registry puts the temperature probe at 150 mm depth in soil (D8) with a >=50 mm separation from the MCU and 30 mm from the moisture probe.',
    why: 'Two different measurement intents (water temperature for AWD vs soil temperature). The prompt intent is drawn; the D8 separation rule is respected in the placement.',
  },
  gpioPinMap: {
    note: 'A prompt revision had DS18B20 on GPIO 4 and the battery divider on GPIO 36. AGRI-GRID-BUILD-PLAN.md s5 firmware says DS18B20_PIN 15 and BATTERY_ADC 35.',
    why: 'RESOLVED in favour of the build-plan firmware. The plan is the engineering document that will actually be flashed, so it outranks the prompt, and GPIO 34 and 35 are input-only pins on the ESP32-S3, which is exactly right for the two ADC channels. TRIG 12 / ECHO 13 / soil 34 agree in both. The prompt was corrected to match.',
  },
  heltecTxPower: {
    note: 'The prompt quotes +22 dBm as the SX1262 maximum TX; the Heltec product spec quotes 21 +/- 1 dBm as shipped on the board.',
    why: 'Both are true at different levels (chip maximum vs board configuration). Both are shown side by side in the RF table and neither is used alone. The IN865 30 dBm EIRP ceiling is the regulatory limit, not a board capability.',
  },
  mountingPole: {
    note: 'The mounting pole, its bracket arm and the stilling-tube collar are not in the prompt BOM (14 items, none of them a pole).',
    why: 'Drawn as clearly labelled scene furniture, exactly as dimensions.js labels its bunds and blades, because a node deployed in a field has to be held up. No dimension is claimed for them.',
  },
  cableRenderLength: {
    note: 'The drawn cable runs are shorter than the BOM lengths (3000 mm ultrasonic, 1000 mm OneWire).',
    why: 'A 3 m run cannot be shown inside a node frame under a metre tall without leaving the viewport. CABLE_RENDER holds the stand-ins and the true lengths appear in the labels and the spec table.',
  },
  batteryLifeMeasured: {
    note: '6-10 months is a design claim derived from a power budget, not a field measurement.',
    why: 'BUILD-PLAN section 16 lists "battery draw measured (deep sleep)" as an unchecked line. The 295-day arithmetic is shown with the claim so the judge can see what is calculated and what is not.',
  },
  nodeSpacingKm: {
    note: 'True node spacing between Zone NW, Zone NE and Zone S is kilometres.',
    why: 'Representative spacing is drawn at a declared render scale (5 model metres = 1 km) and the view is labelled DEMO, so no one reads the geometry as a surveyed layout.',
  },
  zoneNaming: {
    note: 'The architecture doc and the prompt name the nodes A / B / C against zones NW / NE / S; the dashboard demo data (src/data/demo.js) names nodes A1 / B2 / C3 against zones B1-B4.',
    why: 'Two naming schemes in one project. The 3D grid follows the architecture doc; the difference is recorded so the two views are not read as the same field.',
  },
};

// ---------------------------------------------------------------------------
// HONESTY. Printed in the viewer chrome, not buried in a comment.
// ---------------------------------------------------------------------------
export const HONESTY = {
  visualisationLabel: 'Visualization model - representative geometry, not engineering CAD.',
  icTierNote: 'Tier 3 parts (SX1262, ESP32-S3) are labelled blocks and cans only. Internal silicon geometry is not modelled; the QFN 6 x 6 mm package is shown as a representative can.',
  bomRule: 'No component outside the documented 14-item BOM is modelled. Where a part is needed to hold the node up it is labelled scene furniture.',
  tierLegend: [
    { tier: TIER.BOARD, text: 'Tier 1 board-level: PCB, enclosure, battery, solar, antenna, stilling tube - geometric to spec.' },
    { tier: TIER.SUB, text: 'Tier 2 sub-assembly: sensor bodies, connectors, glands, header pins - geometric to spec.' },
    { tier: TIER.IC, text: 'Tier 3 IC-level: SX1262 and ESP32-S3 as labelled blocks only. No dies, bond wires or traces are drawn.' },
  ],
};

// ---------------------------------------------------------------------------
// UNIT HELPERS. The single conversion boundary between this file's millimetres
// and the scene's centimetres (prompt section 3.2: 1 unit = 1 cm).
// ---------------------------------------------------------------------------
export const CM = 0.1;
export const cm = (v) => (Array.isArray(v) ? v.map(cm) : v * CM);
export const rad = (deg) => (Array.isArray(deg) ? deg.map((d) => (d * Math.PI) / 180) : (deg * Math.PI) / 180);

/** Assembly entry for a part id, converted to scene units. */
export function asm(id) {
  const a = ASSEMBLY.find((x) => x.id === id);
  if (!a) throw new Error('hardware.js: no ASSEMBLY row for ' + id);
  return { ...a, posCm: cm(a.pos), rotRad: rad(a.rot), dirUnit: norm(a.dir) };
}

function norm(v) {
  const l = Math.hypot(v[0], v[1], v[2]) || 1;
  return [v[0] / l, v[1] / l, v[2] / l];
}

/**
 * Node-frame position of any part in CENTIMETRES, composing the board-local
 * chain and every explode offset along it. The DOM label layer and the 3D flow
 * arcs both read the same coordinates from here, so a label can never sit on a
 * different place than the thing it names. This lives in the three-free data
 * module so a DOM-only consumer never has to import three.
 */
export function nodePos(id, explodeAmount = 0) {
  const chain = [];
  let cur = asm(id);
  let guard = 0;
  while (cur && guard++ < 8) {
    chain.push(cur);
    cur = cur.localTo ? asm(cur.localTo) : null;
  }
  let x = 0, y = 0, z = 0;
  for (const item of chain) {
    const d = norm(item.dir);
    const s = item.rank * EXPLODE_STEP_MM * explodeAmount;
    x += item.pos[0] + d[0] * s;
    y += item.pos[1] + d[1] * s;
    z += item.pos[2] + d[2] * s;
  }
  return cm([x, y, z]);
}

/**
 * Explode offset in centimetres for a part: rank * EXPLODE_STEP along its
 * direction, exactly the prompt section 5 formula dir * (i * 18). Components
 * never do this arithmetic themselves.
 */
export function explodeOffset(rank, dir, amount) {
  const d = norm(dir || [0, 1, 0]);
  const s = (rank || 0) * EXPLODE_STEP_MM * (amount || 0) * CM;
  return [d[0] * s, d[1] * s, d[2] * s];
}

// ---------------------------------------------------------------------------
// The OLED demo readout. Painted procedurally onto a canvas texture by
// hwTextures.js, so no font is fetched. It is a representative screen and the
// page says so: the 3D view carries no telemetry claim of its own.
// ---------------------------------------------------------------------------
export const OLED_READOUT = {
  lines: ['AGRI-GRID', 'AWD C3', 'H2O 4.5cm', 'T 28.4C', 'BAT 87%'],
  note: 'DEMO screen, not a live packet. 4.5 cm matches the SCENE water level and the 45 mm the instrument page opens at.',
};

// ---------------------------------------------------------------------------
// Render parameters for the node. These are NOT dimensions: they are the few
// legibility choices the BOM does not cover (lid overhang, seam gap, gland
// bore, tube cut-away angle). Each is stated with the reason it exists, exactly
// as geometry.js does with its RATIO table.
// ---------------------------------------------------------------------------
export const RENDER = {
  glandDiaMm: 8,            // prompt 4.8: two cable glands on the bottom face
  lidOverhangMm: 3,         // prompt 4.8: the lid is slightly larger than the box
  lidHeightMm: 11,          // prompt 4.8: separate lid so the exploded view can open it
  lidSeamMm: 1.5,           // gasket stand-in; F2 groove geometry is NOT STARTED
  tubeCutawayDeg: 110,      // prompt 4.9: thetaLength so the interior is visible
  tubeSlotCount: 2,         // prompt 4.9: two ingress slots; D15 hole count is OPEN
  tubeSlotWidthMm: 30,      // render width of each slot band
  tubeCollarHeightMm: 26,   // prompt 4.9: mounting collar where the tube clamps
  plateMm: [46, 15, 1],     // prompt 4.8: small engraved AGRI-GRID plate on the lid
  signalShellRadiusCm: 30,  // prompt 4.7: 300-500 cm scaled, not literal
  pcbThicknessMm: 1.6,      // Tier 1: the laminate, not the 10.2 mm component stack
  poleBracketMm: [12, 8, 12],
  // WALL THICKNESS of the printed enclosure. NOT a datasheet value: no BOM row
  // states a wall. 2.5 mm is the standard FDM/PETG wall for a box this size --
  // enough for a screw boss to bite and for the gasket to have a land, thin
  // enough that the box still prints without supports on the inside.
  //
  // Recorded as a key rather than a constant because the enclosure is otherwise
  // a 660 cm3 solid brick that costs ~500 g of filament per print; hollowing it
  // is what turns the model from a shape into a part. See
  // AGRI-GRID-3D-MODEL-GAPS.md section 3.1.
  wallThicknessMm: 2.5,
  lidClearanceMm: 0.4,      // lid lip sits 0.4 mm inside the box mouth
  lidLipDepthMm: 8,         // how far the lip reaches down into the box
};

// Node render offsets. These are NOT dimensions: they are the legibility
// stand-ins for the few shapes the BOM does not cover. They live here, and not
// typed into the component files, because prompt section 2 says "never hardcode
// a millimetre in a component file" -- and a reader auditing the model should
// find every number in one file, whatever kind of number it is.
export const OFFSETS = {
  mcuMm: [2, 5, 1.6],            // Tier 3 ESP32-S3 block offset on the board
  mcuBlockMm: [8, 8, 1],         // Tier 3 labelled block, no QFN48 die
  batteryHeaderMm: [4, 5, 3],    // SH1.25 block on the short edge
  nameplateMm: [26, 5],          // procedural AGRI-GRID plate on the PCB face
  transducerFaceMm: 0.5,         // silver emitting disc thickness
  transducerInset: 0.06,          // face recess inside the head diameter
  bootMm: 4,                     // JSN strain-relief boot length
  dsBootMm: 6,                   // DS18B20 strain-relief cone length
  soilBootMm: 6,                 // soil joining-block overhang
  soilBlockMm: 12,               // soil joining block height
  soilCableDiaMm: 4,             // soil sensor lead (no BOM length exists)
  ledOffsetMm: 4,                // charging LED inset on the shield
  cellGapMm: 6,                  // E4: 2-slot holder with 5 mm clearance
  bracketArmMM: 4,               // solar bracket arm thickness
  bracketClampMm: [12, 14],      // solar clamp block
  antennaBaseMm: [7, 6, 3],      // hex SMA base + IPEX stub
  ventInsetMm: 30,               // F8: 30 mm from the lid edge
  glandSpacingMm: 48,            // two glands on the bottom face
  glandBossMm: [4, 2, 6],        // gland boss on the box underside
  tubeWallInset: 0.12,           // PVC tube rim thickness
  tubeSlotYmm: 60,               // slot band centre above the tube bottom
  tubeSlotHeightMM: 30,          // slot band height
  tubeCollarOver: 0.35,          // collar radius over the tube radius
  wireRadiusMm: 2.4,             // GPIO lead radius (G2 cable is 4 mm)
  traceRadius: 0.012,            // SPI / coax trace radius
  traceGapMm: [5, 20, 50],       // MCU-to-can trace splay, mm
  canOffsetMm: [0, 0, 1.5],      // where the SPI traces land on the SX1262 can
  ventBossMm: 2,                 // ePTFE vent boss height on the lid
  // Curve control points. A whip is not a straight rod and a cable is not a
  // straight line; these are the SHAPE of those curves in millimetres, stated
  // here rather than typed into a component file.
  whipBendMm: [[0, 0, 0], [6, 0.35, 3], [10, 0.7, -2], [4, 1, 1]],
  wireLiftMm: 6,                // how far a lead lifts off its pin before it runs
  wireSagFrac: [0.4, 1, 0.5],   // the droop profile across the span
  wireBulgeFrac: [0.4, 1, 0.5], // the lateral bow profile across the span
};
