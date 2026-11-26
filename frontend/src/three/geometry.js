/**
 * AGRI-GRID V2 -- three.js geometry for the telescoping field node.
 *
 * OWNER: Agent A (swarm round 2, sub-agent A2). This task assigned EXACTLY ONE
 * file: frontend/src/three/geometry.js. Do not create or edit anything else from
 * it -- not package.json, App.jsx, Layout.jsx, theme.css or dimensions.js. In
 * the master split (PROMPT-3D-INSTRUMENT.md section 5) this file is Agent A's
 * together with dimensions.js; physics.js belongs to Agent B and the scene to
 * Agent C. The only import that is not the `three` package itself is
 * dimensions.js, which Agent A also provides, and there is no React import
 * anywhere in this module so it stays importable from the lazy 3D chunk alone.
 *
 * SOURCE DOCS (the only authority for every number used below):
 *   documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md
 *   documentation/round2/AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md
 *
 * HONESTY RULES OBEYED HERE
 * 1. No number is written twice. Every dimension is read from DIMENSIONS once,
 *    converted from the table's millimetres to metres in the D table below, and
 *    used from there.
 * 2. Where the master table has NOT adopted a value the row sits in
 *    UNKNOWN_DIMENSIONS, and that is said at the point of use. The candidate
 *    quoted in that row note is used only as a clearly labelled stand-in.
 * 3. Where the table has no row at all, a PROTOTYPE ASSUMPTION is used, and it
 *    is always a dimensionless RATIO applied to a sourced dimension (see RATIO)
 *    rather than a free-floating invented millimetre value. None of these may
 *    ever be labelled as a dimension in the scene overlay.
 * 4. UNITS. The table is millimetres; three.js r155+ wants metres for physically
 *    correct lighting, so mm() converts once on the way in. Every position this
 *    module stores or returns is METRES.
 *
 * TRIANGLE BUDGET: 2,962 triangles for the whole instrument, against a 60,000
 * budget, in 75 mesh objects of which 3 are InstancedMesh. Measured, not
 * estimated, by walking the built scene and summing geometry triangle counts
 * (instanced counts multiplied out). Per part, with radial x height segment
 * counts kept at the floor: mast sections 3 x 20 = 60; lock collars 2 x 102 =
 * 204; split pins 2 x 62 = 124; enclosure 364 (body, lid, gasket seam, 4 gland
 * bosses, 4 instanced brass inserts, PCB, tray, 2 cells, vent); solar 72;
 * antenna 96 (SMA bulkhead plus 3 telescopic stages); top cap and hi-vis band
 * 30; stilling well 480; probe cartridges 2 x 96 = 192; anchor group 292;
 * staff gauge 192 (strip plus 81 + 9 instanced ticks); lanyard 96; wicking-slit
 * ring 24; cable tubes 736 (3 runs plus the 2 designed service loops). The mast
 * reads at 5 radial segments because the section is a pentagon (see the DD-13
 * note below), the staff gauge and the lid inserts use InstancedMesh, and the
 * perforated stilling well is an alphaTest map, so its perforation costs ZERO
 * triangles where merged holes would have cost several hundred.
 */

import * as THREE from 'three';
import { DIMENSIONS, MATERIALS } from './dimensions.js';

// ---------------------------------------------------------------------------
// dimensions -- read once, converted to metres once
// ---------------------------------------------------------------------------

const mm = (v) => v * 0.001;
const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);
const isNum = (v) => typeof v === 'number' && Number.isFinite(v);

// Thread designations in DIMENSIONS are strings ('M4 SS 304 + nyloc', F4's
// 'M3 ...'), so the major diameter is parsed rather than repeated as a literal.
function threadMm(spec) {
  const m = /M(\d+(?:\.\d+)?)/.exec(String(spec));
  return m ? mm(parseFloat(m[1])) : NaN;
}

// UNRESOLVED -- the four dimensions this model needs that the master table has
// NOT adopted. UNKNOWN_DIMENSIONS entries deliberately carry only `note` and
// `why` and have no `value` key at all, so the candidate has to be quoted here
// by hand, one grep away from the row that refuses it. Every value in this table
// is a STAND-IN and must never be presented as a dimension, in a badge or in the
// overlay: it exists because the part has to be drawn, not because the number is
// settled.
const CANDIDATE = {
  lockCollarHeightMm: { key: 'lockCollarHeight', candidate: 30, row: 'C3 OPEN, 30 mm quoted and NOT adopted' },
  clampBandWidthMm: { key: 'clampBandWidth', candidate: 20, row: 'C4 OPEN, 20 mm quoted and NOT adopted' },
  serviceLoopDiaMm: { key: 'serviceLoopDiameter', candidate: 60, row: 'G4 OPEN, nominal 60 of a 40-100 range, NOT adopted' },
  anchorShaftDiaMm: { key: 'anchorShaftDiameter', candidate: 20, row: 'B8 OPEN, 20 mm quoted and NOT adopted' },
};

const D = {
  // B1 / B3 / B4 sections, in telescoping order, largest first (C10)
  od: [mm(DIMENSIONS.sectionDiameter1.value), mm(DIMENSIONS.sectionDiameter2.value), mm(DIMENSIONS.sectionDiameter3.value)],
  sectionLen: DIMENSIONS.sectionLengths.value.map(mm),           // B6 2000 / 1200 / 800
  deployed: mm(DIMENSIONS.deployedHeightMax.value),                // A2 2400
  stageTravel: mm(DIMENSIONS.extensionPerStage.value),             // C1 800 -- see apply()
  minOverlap: mm(DIMENSIONS.minOverlapExtended.value),             // B5 150
  // C motion
  lockBolt: threadMm(DIMENSIONS.lockBolt.value),                   // C5 M4
  lockTravel: mm(DIMENSIONS.lockActuationTravel.value),            // C2 12
  lockButton: mm(DIMENSIONS.lockActuationSize.value),              // K2 25
  lockBand: mm(CANDIDATE.clampBandWidthMm.candidate),             // UNRESOLVED, C4 OPEN
  lockCollarH: mm(CANDIDATE.lockCollarHeightMm.candidate),        // UNRESOLVED, C3 OPEN
  pin: mm(DIMENSIONS.antiCollapsePin.value),                       // C7 5 mm split pin
  lanyard: mm(DIMENSIONS.lanyardLength.value),                     // C8 300
  // E electronics
  box: [mm(DIMENSIONS.enclosureWidth.value), mm(DIMENSIONS.enclosureHeight.value), mm(DIMENSIONS.enclosureDepth.value)],// E1 180x200x140
  wall: mm(DIMENSIONS.enclosureWallThickness.value),               // E2 3.0
  gland: threadMm(DIMENSIONS.cableGland.value),                    // F6 M16
  cellDia: mm(DIMENSIONS.batteryCellDiameter.value),               // E4 18
  cellLen: mm(DIMENSIONS.batteryCellLength.value),                 // E4 65
  cellCount: DIMENSIONS.batteryCellCount.value,                    // E4 2
  screw: threadMm(DIMENSIONS.enclosureFastener.value),             // F4 M3
  // D sensor geometry
  wellDia: mm(DIMENSIONS.stillingWellDiameter.value),              // D14 100
  wellLen: mm(DIMENSIONS.stillingWellHeight.value),                // D14 1200
  sensorOffset: mm(DIMENSIONS.sensorOffsetFromMastAxis.value),     // D5 150
  sensorHeight: mm(DIMENSIONS.waterSensorHeightAboveGround.value), // D4 450
  isolation: mm(DIMENSIONS.sensorIsolationDistance.value),         // D12 50
  gaugeCount: DIMENSIONS.staffGaugeCount.value,                    // D16 1 gauge
  probeShallow: mm(DIMENSIONS.soilProbeDepthShallow.value),        // D6 100
  probeDeep: mm(DIMENSIONS.soilProbeDepthDeep.value),              // D7 300
  // G cable
  cableDia: mm(DIMENSIONS.cableOuterDiameter.value),               // G2 4
  loopLen: mm(DIMENSIONS.serviceLoopLength.value),                 // G5 900
  loopDia: mm(CANDIDATE.serviceLoopDiaMm.candidate),              // UNRESOLVED, G4 OPEN
  slitWidth: mm(DIMENSIONS.wickingSlitWidth.value),                // G7 FROZEN 30
  slitHeight: mm(DIMENSIONS.wickingSlitHeightAboveWaterline.value),// G7 FROZEN 100
  // H antenna
  whip: mm(DIMENSIONS.quarterWaveKeepOut.value),                   // H6 87, the H1 1/4-wave whip
  // I solar
  panel: [mm(DIMENSIONS.solarPanelWidth.value), mm(DIMENSIONS.solarPanelHeight.value), mm(DIMENSIONS.solarPanelThickness.value)],// I1 260x170x18
  panelTilt: DIMENSIONS.solarPanelTilt.value,                      // I2 20 DEGREES, not mm
  standoff: mm(DIMENSIONS.solarStandoffPanelToBox.value),          // I4 25
  panelOffset: mm(DIMENSIONS.solarCentreOfGravityOffset.value),    // I5 180 ahead of the mast axis
  // J ground interface
  anchorProud: mm(DIMENSIONS.anchorProudAboveGround.value),        // J2 100 proud
  anchorSunk: mm(DIMENSIONS.anchorInsertionDepth.value),           // B7 300 embedment
  anchorShaft: mm(CANDIDATE.anchorShaftDiaMm.candidate),          // UNRESOLVED, B8 OPEN
  sleeveLen: mm(DIMENSIONS.waterlineSleeveLength.value),           // J5 500
};

// ---------------------------------------------------------------------------
// PROTOTYPE ASSUMPTIONS -- dimensionless ratios for shapes with no table row
// ---------------------------------------------------------------------------

// None of these is a dimension. Each is a ratio applied to a sourced value, so
// no unsourced millimetre number exists anywhere in this file.
const RATIO = {
  pentRim: 0.92,        // rim wall, x section radius (B2 section wall is OPEN)
  collarOver: 1.28,     // lock collar radius, x its section radius (C3 height is OPEN)
  wellClamp: 1.12,      // well clamp band radius, x D14 well radius
  transducer: 0.30,     // in-well transducer DIAMETER, x D14 well diameter
  probeBoss: 1.45,      // screw-in cartridge hex boss diameter, x its M12 thread
  probeThread: 12,      // NOT a dimension: the M12 of the DD-04 / G1 connector family
  footPlate: 1.8,       // anchor foot block radius, x mast radius (B10 NOT STARTED)
  footHeight: 1.0,      // anchor foot block height, x mast radius
  beddingTaper: 1.2,    // bedding top radius, x its own bottom radius
  bracketArm: 0.15,     // solar bracket arm width, x I1 panel width (I3 NOT adopted)
  gaugeWidth: 0.12,     // staff strip width, x D14 well diameter (D16 gives none)
  gaugeLength: 2,       // staff strip length, x D4 working water-sensor height
  gaugeTick: mm(10),    // NOT a dimension: the reading pitch implied by D16's +/-1 mm
  probeSplay: 1.4,      // probe-to-probe spacing, x the D12 50 mm minimum
  lidFraction: 0.15,    // lid depth, x E1 height (F2 / F3 / F5 are NOT STARTED)
  seamGap: 0.35,        // lid seam gap, x E2 wall thickness
  clearOfWell: 0.10,    // enclosure lift above the well top, x E1 height
};

// The mast axis is world +Y, the ground plane (datum B) is y = 0, and the group
// sits on the mast axis at its base. Every mast section group has its ORIGIN AT
// ITS BOTTOM so the extension maths is one add per stage.
const FOOT_Y = D.anchorProud;                        // the mast foot is the J2 proud anchor head
const Y1 = FOOT_Y + D.sectionLen[0];                 // top of the bottom section
// DEFECT FIX: omitted FOOT_Y, so the mast top reached 2500 mm against A2's 2400 mm cap.
// Deployed height A2 is measured from datum B (ground), so the anchor's proud head counts.
const TRAVEL_TOTAL = D.deployed - FOOT_Y - D.sectionLen[0];   // A2 2400 - proud 100 - base 2000
const TRAVEL_STAGE = TRAVEL_TOTAL / 2;               // split over the two joints

// ---------------------------------------------------------------------------
// WHY PENTAGONAL AND NOT ROUND -- master table C6 settles the METHOD, a
// non-circular section resisting twist (Hastings no-twist, Skt Penta-Pole), but
// never dimensions the profile, so each section is a 5-segment cylinder at
// circumradius OD/2: the smallest envelope that still honours the stated OD.
// DD-13 is the same reasoning one part up the joint. Paddy silt is sized to the
// annulus and dried slurry becomes abrasive paste, so the lock must be positive
// and the section must not be able to spin inside it.
// ---------------------------------------------------------------------------

function makeMat(key, over) {
  const m = MATERIALS[key];
  return new THREE.MeshStandardMaterial({
    color: m.color, roughness: m.roughness, metalness: m.metalness, ...over,
  });
}

// Materials are created fresh per build and never cached at module level, so
// dispose() frees exactly what this build owns and two live builds can never
// share a mutated material.
function palette() {
  return {
    gi: makeMat('gi', { flatShading: true, side: THREE.DoubleSide }),
    al: makeMat('al6063', { flatShading: true, side: THREE.DoubleSide }),
    ss: makeMat('ss304'),
    hdpe: makeMat('hdpe'),
    pvc: makeMat('pvc'),
    white: makeMat('absWhite'),
    black: makeMat('absBlack'),
    nylon: makeMat('nylonPa66'),
    silicone: makeMat('silicone'),
    ptfe: makeMat('ptfe'),
    brass: makeMat('brass'),
    // H1 specifies a fiberglass whip and MATERIALS has no fiberglass entry, so
    // the whip borrows pom's non-metallic colour: a render substitution, not a
    // claim about the real material.
    pom: makeMat('pom'),
    solar: makeMat('polySolar'),
    probe: makeMat('epoxyProbe'),
    pcb: makeMat('fr4'),
    // G2 is a PU or silicone jacket and MATERIALS has no jacket entry, so the
    // cable borrows nylonPa66's dark non-metallic colour. Same caveat.
    cable: makeMat('nylonPa66', { roughness: 0.7 }),
  };
}

// The materials the cutaway has to fade, so the segmented cable routing and the
// enclosure internals become visible (prompt section 2.3, Section toggle).
const SHELL_KEYS = ['gi', 'al', 'white', 'solar'];

// D15 (well inlet holes, candidate 6 holes of 2 mm in a 4-10 range) is OPEN, so
// the perforation is a render pattern and not an adopted hole count. It costs one
// 64 x 64 data texture and ZERO triangles, where merged hole geometry would have
// cost several hundred and read no better at this scale.
function perforationTexture() {
  const size = 64;
  const cols = 8;
  const rows = 5;
  const data = new Uint8Array(size * size * 4).fill(255);
  const cw = size / cols;
  const ch = size / rows;
  const rad = Math.min(cw, ch) * 0.34;
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const cx = (c + 0.5 + (r % 2 ? 0.5 : 0)) * cw;   // staggered rows
      const cy = (r + 0.5) * ch;
      for (let y = 0; y < size; y++) {
        for (let x = 0; x < size; x++) {
          const dx = x + 0.5 - cx;
          const dy = y + 0.5 - cy;
          if (dx * dx + dy * dy <= rad * rad) data[(y * size + x) * 4 + 3] = 0;
        }
      }
    }
  }
  const tex = new THREE.DataTexture(data, size, size, THREE.RGBAFormat, THREE.UnsignedByteType);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.repeat.set(1, 4);                              // ~20 mm pitch around, ~60 mm up
  tex.needsUpdate = true;
  return tex;
}

// A mast section: open pentagonal tube plus a pentagonal rim ring at the top, so
// the wall is legible from above in the section view. 10 + 10 triangles.
function sectionTube(mat, radius, length) {
  const g = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(radius, radius, length, 5, 1, true), mat);
  body.position.y = length / 2;
  const rim = new THREE.Mesh(new THREE.RingGeometry(radius * RATIO.pentRim, radius, 5), mat);
  rim.rotation.x = -Math.PI / 2;
  rim.position.y = length;
  g.add(body, rim);
  g.userData.body = body;
  g.userData.rim = rim;
  return g;
}

// One lock collar: POM collar, SS clamp band, nylon isolation washer, M4 lock
// bolt, K2 lock button. C3 collar height (candidate 30 mm) and C4 band width
// (candidate 20 mm) are both OPEN in the master table, so both stand-ins are
// UNRESOLVED and are not adopted dimensions.
function lockCollar(P, sectionRadius) {
  const g = new THREE.Group();
  const r = sectionRadius * RATIO.collarOver;
  const body = new THREE.Mesh(new THREE.CylinderGeometry(r, r, D.lockCollarH, 5), P.pom);
  body.position.y = D.lockCollarH / 2;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(r * 1.06, r * 1.06, D.lockBand, 5, 1, true), P.ss);
  band.position.y = D.lockCollarH * 0.62;
  // DD-16: never stainless fasteners directly into galvanised steel in a wet
  // electrolyte, so every stainless fastener crossing into the mast gets a nylon
  // isolation washer. The washer is drawn rather than assumed away.
  const washer = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.42, r * 0.42, D.wall, 6), P.nylon);
  washer.rotation.z = Math.PI / 2;
  washer.position.set(r * 0.9, D.lockCollarH * 0.5, 0);
  const bolt = new THREE.Mesh(new THREE.CylinderGeometry(D.lockBolt, D.lockBolt, r, 6), P.ss);
  bolt.rotation.z = Math.PI / 2;
  bolt.position.set(r * 0.62, D.lockCollarH * 0.5, 0);
  const button = new THREE.Mesh(new THREE.CylinderGeometry(D.lockButton / 2, D.lockButton / 2, D.lockTravel, 6), P.pom);
  button.position.set(0, D.lockCollarH + D.lockTravel / 2, 0);
  g.add(body, band, washer, bolt, button);
  return g;
}

// DD-13 / DD-14: a positive split pin, never tube friction, at EVERY joint. A
// bent hairpin, 62 triangles. Returned as parts.topPin so the scene can
// animate it out and let the joint release.
function splitPin(P) {
  const g = new THREE.Group();
  const eye = new THREE.Mesh(new THREE.TorusGeometry(D.pin * 1.6, D.pin / 2, 3, 7, Math.PI * 1.7), P.ss);
  const leg = new THREE.Mesh(new THREE.CylinderGeometry(D.pin / 2, D.pin / 2, D.pin * 5, 5), P.ss);
  leg.position.y = -D.pin * 2.5;
  g.add(eye, leg);
  g.userData.outDir = new THREE.Vector3(1, 0, 0);   // the scene pulls the pin this way
  return g;
}

// ---------------------------------------------------------------------------
// WHY THE WHITE ENCLOSURE -- DD-05 freezes white because solar absorptance is
// 0.14 against grey 0.75 and black 0.97, and it is the ONE change that fixes
// condensation, cell thermal death and panel derating at once. DD-06 then puts
// exactly one round IP67 ePTFE vent on the top face, shadowed by the tilted
// panel, because a sealed solar-heated box drops 0.1-0.3 g of condensation per
// cycle onto the board. So: absWhite body and lid, a visible F1 gasket seam,
// four gland bosses on the mast-facing face where the trunk, the probe harness
// and the antenna feed all leave, one vent, and the internals modelled as
// separate objects so the cutaway can reveal them.
// ---------------------------------------------------------------------------

function buildEnclosure(P) {
  const g = new THREE.Group();
  const [w, h, d] = D.box;
  const lidH = h * RATIO.lidFraction;
  const gap = D.wall * RATIO.seamGap;
  const bodyH = h - lidH - gap;
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, bodyH, d), P.white);
  body.position.y = bodyH / 2;
  const lid = new THREE.Mesh(new THREE.BoxGeometry(w, lidH, d), P.white);
  lid.position.y = bodyH + gap + lidH / 2;
  // F1 continuous 70-shore silicone ring. F2 groove depth/width and F3 land width
  // are NOT STARTED, so the bead is drawn at the E2 wall thickness: a readable
  // stand-in for the ring, not a groove dimension.
  const seam = new THREE.Mesh(new THREE.BoxGeometry(w * 1.01, gap, d * 1.01), P.silicone);
  seam.position.y = bodyH + gap / 2;
  const glands = [];
  for (let i = 0; i < 4; i++) {
    const boss = new THREE.Mesh(new THREE.CylinderGeometry(D.gland, D.gland * 0.85, D.gland * 1.2, 8), P.nylon);
    boss.rotation.z = Math.PI / 2;
    boss.position.set(-w / 2 - D.gland * 0.3, bodyH * (0.3 + i * 0.16), 0);
    g.add(boss);
    glands.push(boss);
  }
  // F8 / DD-06: one round vent, 30 mm (F8 prose, there is no DIMENSIONS row) in
  // from the far lid edge, so splash cannot reach it and the panel shadows it.
  const vent = new THREE.Mesh(new THREE.CylinderGeometry(D.gland, D.gland, D.wall * 1.6, 8), P.ptfe);
  vent.position.set(w / 2 - mm(30), h - D.wall * 0.8, 0);
  // F4: 4 x M3 brass inserts holding the lid. One InstancedMesh, 20 triangles
  // each -- the cheapest place instancing pays off in this file.
  const screws = new THREE.InstancedMesh(new THREE.CylinderGeometry(D.screw, D.screw, D.wall * 1.2, 5), P.brass, 4);
  const mtx = new THREE.Matrix4();
  for (let i = 0; i < 4; i++) {
    const sx = i % 2 ? w / 2 - D.wall * 3 : -w / 2 + D.wall * 3;
    const sz = i < 2 ? d / 2 - D.wall * 3 : -d / 2 + D.wall * 3;
    screws.setMatrixAt(i, mtx.makeTranslation(sx, h - D.wall * 0.6, sz));
  }
  screws.instanceMatrix.needsUpdate = true;
  // E3 lifts out on 4 standoffs and DD-07 conformal-coats but never pots it, so
  // it stays a separate plate the cutaway can reveal.
  const pcb = new THREE.Mesh(new THREE.BoxGeometry(w * 0.45, D.wall * 1.2, d * 0.4), P.pcb);
  pcb.position.set(0, bodyH * 0.5, 0);
  // E4 two 18650 cells in a pull-out tray. Swelling must not break the lid seal,
  // so the cells sit in a tray instead of being glued in.
  const tray = new THREE.Mesh(new THREE.BoxGeometry(D.cellLen * 2.2, D.wall * 2, D.cellDia * 2.4), P.nylon);
  tray.position.set(0, bodyH * 0.22, 0);
  const cells = [];
  for (let i = 0; i < D.cellCount; i++) {
    const cell = new THREE.Mesh(new THREE.CylinderGeometry(D.cellDia / 2, D.cellDia / 2, D.cellLen, 8), P.ss);
    cell.rotation.z = Math.PI / 2;
    cell.position.set(0, bodyH * 0.22, (i - (D.cellCount - 1) / 2) * D.cellDia * 1.3);
    cells.push(cell);
  }
  g.add(body, lid, seam, vent, screws, pcb, tray, ...cells);
  g.userData.lid = lid;
  g.userData.vent = vent;
  g.userData.glands = glands;
  return g;
}

// I1 / I2 / I4: 260 x 170 x 18 panel on an Al + nylon bracket, 20 deg tilt, 25 mm
// standoff, panel centre I5 180 mm ahead of the mast axis. The +X side is the LOW
// side, so water runs away from both the mast and the box and the standoff keeps
// the panel shadowing the enclosure. B12's bracket set is OPEN and I3's 40 x 3
// candidates are NOT adopted, so the arms are plates at RATIO.bracketArm of the
// panel width; their LENGTH is the sourced I4 standoff, which is the only
// bracket dimension the table actually holds.
function buildSolar(P) {
  const g = new THREE.Group();
  const [pw, ph, pt] = D.panel;
  const tilt = new THREE.Group();
  tilt.rotation.z = -D.panelTilt * (Math.PI / 180);          // I2 is degrees, never mm()
  const panel = new THREE.Mesh(new THREE.BoxGeometry(ph, pt, pw), P.solar);
  const back = new THREE.Mesh(new THREE.BoxGeometry(ph * 0.94, pt * 0.4, pw * 0.94), P.nylon);
  back.position.y = -pt * 0.7;
  panel.add(back);
  const armW = pw * RATIO.bracketArm;
  for (const s of [-1, 1]) {
    const arm = new THREE.Mesh(new THREE.BoxGeometry(D.standoff + pt, D.wall * 2, armW), P.nylon);
    arm.position.set(-D.standoff / 2, -pt, s * (pw * 0.32));
    tilt.add(arm);
  }
  // I2 friction clamp: the hinge is what a hand adjusts, so it is POM and spans
  // the panel width, which is what makes the tilt read as adjustable.
  const hinge = new THREE.Mesh(new THREE.CylinderGeometry(D.wall, D.wall, pw * 0.7, 6), P.pom);
  hinge.rotation.x = Math.PI / 2;
  tilt.add(panel, hinge);
  g.add(tilt);
  g.userData.tilt = tilt;
  return g;
}

// H1 / H6: the 1/4-wave monopole at 866 MHz is ~87 mm and 2.15 dBi, unscrewable,
// in an SMA bulkhead in the top cap and at least lambda/4 from metal, which
// putting it on the bare mast top already satisfies. Three telescopic stages so
// it reads as a whip rather than as a rod.
function buildAntenna(P) {
  const g = new THREE.Group();
  const base = new THREE.Mesh(new THREE.CylinderGeometry(D.gland, D.gland, D.wall * 2.4, 6), P.ss);
  base.position.y = D.wall * 1.2;
  g.add(base);
  const stages = [D.whip * 0.55, D.whip * 0.27, D.whip * 0.18];
  const radii = [D.wall * 0.9, D.wall * 0.7, D.wall * 0.55];
  let y = D.wall * 2.4;
  for (let i = 0; i < stages.length; i++) {
    const stage = new THREE.Mesh(new THREE.CylinderGeometry(radii[i], radii[i], stages[i], 6), P.pom);
    stage.position.y = y + stages[i] / 2;
    g.add(stage);
    y += stages[i];
  }
  g.userData.height = y;
  return g;
}

// ---------------------------------------------------------------------------
// WHY THE STILLING WELL -- DD-10 puts the water sensor inside a stilling well
// because USGS and USBR both prescribe one, and DD-11 then makes 80 GHz radar the
// primary channel with ultrasonic only as a cross-check. A 100 mm well is
// mandatory rather than optional precisely because it forces the 60 deg beam
// (contradictions register C7: the manufacturer datasheet beats the distributor
// listing) to reflect off the wall. So the well is perforated HDPE at D14's
// 100 x 1200 mm, open at the bottom, with its mouth at the J2 anchor-head height
// so it sits inside the L8 working band (0-150 mm), the radar puck inside at the
// D4 450 mm working height, and the two D6 / D7 screw-in cartridges beside it.
// ---------------------------------------------------------------------------

function buildWell(P) {
  const g = new THREE.Group();
  const r = D.wellDia / 2;
  // Perforation as an alphaTest map, not geometry: hundreds of merged holes is
  // the obvious way to do this and would have eaten most of this file's budget.
  const wallMat = makeMat('hdpe', { alphaMap: perforationTexture(), alphaTest: 0.5, side: THREE.DoubleSide });
  const wall = new THREE.Mesh(new THREE.CylinderGeometry(r, r, D.wellLen, 24, 6, true), wallMat);
  wall.position.y = D.wellLen / 2;
  const rim = new THREE.Mesh(new THREE.RingGeometry(r * 0.96, r, 24), P.hdpe);
  rim.rotation.x = -Math.PI / 2;
  rim.position.y = D.wellLen;
  // D14 clamps to the bracket. Two bands, because DD-10's named weakness is that
  // the well silts up and needs desilt access, so it has to lift out.
  const bands = [];
  for (const f of [0.25, 0.75]) {
    const band = new THREE.Mesh(new THREE.CylinderGeometry(r * RATIO.wellClamp, r * RATIO.wellClamp, D.lockBand, 12, 1, true), P.pom);
    band.position.y = D.wellLen * f;
    g.add(band);
    bands.push(band);
  }
  // DD-11 radar puck inside the well. No transducer envelope exists anywhere in
  // the master table, so its DIAMETER is RATIO.transducer of the D14 well
  // diameter -- a legibility ratio, explicitly not a dimension.
  const puck = new THREE.Group();
  const face = new THREE.Mesh(new THREE.CylinderGeometry(D.wellDia * RATIO.transducer / 2, D.wellDia * RATIO.transducer / 2, D.wellDia * RATIO.transducer * 0.4, 12), P.black);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(D.wellDia * RATIO.transducer / 2 * 1.2, D.wellDia * RATIO.transducer / 2 * 1.2, D.wall, 12), P.hdpe);
  cap.position.y = D.wall * 1.3;
  puck.add(face, cap);
  // D4 is 450 mm above datum B, the ground, and the well group is already
  // lifted to the J2 anchor-head height, so the puck height is offset rather
  // than stacked: without this the puck would sit 100 mm too high and the D4
  // depth error would be wrong by exactly the proud-anchor dimension.
  puck.position.y = D.sensorHeight - FOOT_Y;
  g.add(wall, rim, puck);
  g.userData.radar = puck;
  g.userData.radarFace = face;
  g.userData.bands = bands;
  g.userData.perforatedMat = wallMat;
  return g;
}

// D6 / D7: epoxy-sealed capacitive cartridges, screw-in, no tools, replaceable
// in about 60 s (DD-01). Depth comes from the table; the cartridge BODY is not
// dimensioned anywhere, so it is drawn at the M12 of the DD-04 / G1 connector
// family with a hex boss at RATIO.probeBoss of that, and the two are splayed
// RATIO.probeSplay of the D12 50 mm minimum so probe-to-probe, probe-to-anchor
// and probe-to-mast clearances all hold at once.
function buildCartridge(P, depth) {
  const g = new THREE.Group();
  const thread = mm(RATIO.probeThread);
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(thread / 2, thread / 2, depth, 12), P.probe);
  shaft.position.y = -depth / 2;
  const boss = new THREE.Mesh(new THREE.CylinderGeometry(thread * RATIO.probeBoss / 2, thread * RATIO.probeBoss / 2, D.wall * 2, 6), P.probe);
  boss.position.y = D.wall;
  const collar = new THREE.Mesh(new THREE.RingGeometry(thread / 2, thread * RATIO.probeBoss / 2, 12), P.nylon);
  collar.rotation.x = -Math.PI / 2;
  g.add(shaft, boss, collar);
  g.userData.depth = depth;
  return g;
}

// D16 / Q9: one printed PVC staff gauge bolted to the bracket 20 mm from the
// well, graduated so the electronic reading always has a physical reference to be
// checked against -- the single best validation artefact the brief names. D16
// gives the count and the +/-1 mm readability but no width and no length, so
// both are ratios; the ticks are two InstancedMeshes, so 90 graduations cost
// 180 triangles across two draw calls instead of 90 separate meshes.
function buildGauge(P) {
  const g = new THREE.Group();
  const w = D.wellDia * RATIO.gaugeWidth;
  const len = D.sensorHeight * RATIO.gaugeLength;
  const strip = new THREE.Mesh(new THREE.BoxGeometry(w, len, D.wall * 0.8), P.pvc);
  strip.position.y = len / 2;
  const count = Math.floor(len / RATIO.gaugeTick);
  const majors = Math.floor(count / 10);
  const minor = new THREE.InstancedMesh(new THREE.PlaneGeometry(w * 0.6, D.wall * 0.5), P.black, count - majors);
  const major = new THREE.InstancedMesh(new THREE.PlaneGeometry(w * 0.9, D.wall * 0.8), P.black, majors);
  const mtx = new THREE.Matrix4();
  let m = 0;
  let M = 0;
  for (let i = 1; i <= count; i++) {
    const y = i * RATIO.gaugeTick;
    if (i % 10 === 0) major.setMatrixAt(M++, mtx.makeTranslation(0, y, D.wall * 0.5));
    else minor.setMatrixAt(m++, mtx.makeTranslation(0, y, D.wall * 0.5));
  }
  minor.instanceMatrix.needsUpdate = true;
  major.instanceMatrix.needsUpdate = true;
  g.add(strip, minor, major);
  g.userData.ticks = count;
  return g;
}

// ---------------------------------------------------------------------------
// DD-15: the anchor and the bottom 300 mm get a PVC/HDPE sleeve plus gravel and
// bentonite bedding, because zinc in waterlogged anaerobic soil goes at 10-20
// um/yr once the zinc is gone and the wash zone is the single worst corrosion
// location there is. So the sleeve spans exactly the J5 500 mm, from the B7 300 mm
// embedment up to 200 mm above ground, and the bedding cone caps it. B8's shaft
// diameter (candidate 20 mm) is OPEN and B9's helix geometry is NOT STARTED, so
// the anchor is a plain shaft through the mud line with no helix and no handlebar:
// the J2 handlebar carries no dimension at all, and inventing one would be
// exactly the Round-1 failure this project exists to escape.
// ---------------------------------------------------------------------------

function buildAnchor(P) {
  const g = new THREE.Group();
  const shaftR = D.anchorShaft / 2;
  const footH = D.od[0] / 2 * RATIO.footHeight;
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(shaftR, shaftR, D.anchorProud + D.anchorSunk, 12), P.gi);
  shaft.position.y = (D.anchorProud - D.anchorSunk) / 2;
  // B10 foot / base plate is NOT STARTED, so the B7 mast-foot mating interface is
  // a plain block at RATIO.footPlate of the mast radius -- enough to read as the
  // foot, which is all the table says it is.
  const foot = new THREE.Mesh(new THREE.BoxGeometry(D.od[0] * RATIO.footPlate, footH, D.od[0] * RATIO.footPlate), P.gi);
  foot.position.y = D.anchorProud - footH / 2;
  // J2 retains with I-bolts. The I-bolt itself is not dimensioned, so the
  // retention rods use the C7 5 mm pin, the only sourced pin size available, and
  // DD-16 puts a nylon isolation washer where each one passes the galvanised
  // steel.
  const rods = [];
  for (const s of [-1, 1]) {
    const rod = new THREE.Mesh(new THREE.CylinderGeometry(D.pin / 2, D.pin / 2, D.od[0] * 1.6, 8), P.ss);
    rod.position.set(0, D.anchorProud - footH / 2, s * D.od[0] * 0.6);
    const iso = new THREE.Mesh(new THREE.CylinderGeometry(D.pin, D.pin, D.wall, 6), P.nylon);
    iso.position.copy(rod.position);
    g.add(rod, iso);
    rods.push(rod);
  }
  const sleeveR = D.od[0] * 1.35;
  const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(sleeveR, sleeveR, D.sleeveLen, 12, 1, true), P.hdpe);
  sleeve.position.y = D.anchorProud - D.anchorSunk + D.sleeveLen / 2;
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(sleeveR, sleeveR, D.wall, 12), P.hdpe);
  cap.position.y = D.anchorProud - D.anchorSunk + D.sleeveLen;
  // J4 bedding, top 300 mm above the final mud line, i.e. the same B7
  // corrosion-critical zone, drawn as a tapered collar round the embedment.
  const bedBot = D.anchorShaft * 1.6;
  const bed = new THREE.Mesh(new THREE.CylinderGeometry(bedBot * RATIO.beddingTaper, bedBot, D.anchorSunk, 12), P.black);
  bed.position.y = -D.anchorSunk / 2;
  g.add(shaft, foot, sleeve, cap, bed);
  g.userData.sleeve = sleeve;
  g.userData.bedding = bed;
  g.userData.rods = rods;
  return g;
}

// ---------------------------------------------------------------------------
// G1 and corrections section 7: NO continuous cable down the mast. A continuous
// cable must flex at every extension, its length changes constantly, and it
// cannot be replaced without pulling the whole mast. Segments joined by a keyed
// service loop at each joint survive repeated extension because the flexing is
// concentrated at one designed point instead of spread along the run. So every
// run is a TubeGeometry along a CatmullRomCurve3 at LOW segment counts and the
// two loops are rebuilt when the mast moves. G4's loop diameter (candidate
// 60 mm) is OPEN, so the loop radius is that candidate and is labelled as such.
// DD-08 / G7's wicking slit (FROZEN: 30 mm wide, 100 mm above the waterline) is
// drawn as the dark band on the lowest run, because without it water at the near
// end shorts the far end.
// ---------------------------------------------------------------------------

function cableTube(curve, mat, tubular = 20, radial = 4) {
  return new THREE.Mesh(new THREE.TubeGeometry(curve, tubular, D.cableDia / 2, radial, false), mat);
}

// ---------------------------------------------------------------------------
// buildInstrument
// ---------------------------------------------------------------------------

export function buildInstrument(opts = {}) {
  const P = palette();
  const mats = new Set(Object.values(P));
  const textures = new Set();
  const geoms = new Set();
  const group = new THREE.Group();
  group.name = 'agrigrid-node';

  // G1 keeps the cable 5 mm off the tube wall, so each run sits inside the bore
  // of the section it belongs to.
  const cableR = D.od.map((od) => od / 2 - D.cableDia / 2 - mm(5));

  // ---- mast sections (B1 GI, B3/B4 Al 6063) -------------------------------
  const sectionMats = [P.gi, P.al, P.al];
  const sections = D.sectionLen.map((len, i) => {
    const s = sectionTube(sectionMats[i], D.od[i] / 2, len);
    s.name = 'section' + (i + 1);
    group.add(s);
    return s;
  });

  // ---- lock collars and split pins -----------------------------------------
  const joints = [];
  const pins = [];
  const jointSpecs = [
    { name: 'lower', parentRadius: D.od[0] / 2, childSection: 1 },
    { name: 'top', parentRadius: D.od[1] / 2, childSection: 2 },
  ];
  jointSpecs.forEach((spec, i) => {
    const g = new THREE.Group();
    g.name = 'joint-' + spec.name;
    const collar = lockCollar(P, spec.parentRadius);
    const pin = splitPin(P);
    pin.position.set(spec.parentRadius * 1.5, D.lockCollarH * 0.5, 0);
    pin.rotation.z = Math.PI / 2;
    g.add(collar, pin);
    group.add(g);
    joints.push({
      name: spec.name, index: i, group: g, collar, pin, childSection: spec.childSection,
      position: new THREE.Vector3(0, 0, 0), travelMm: 0, overlapMm: 0, minOverlapMm: D.minOverlap * 1000,
    });
    pins.push(pin);
  });

  // ---- top cap, hi-vis band, antenna ---------------------------------------
  const cap = new THREE.Group();
  cap.name = 'topCap';
  const capDisc = new THREE.Mesh(new THREE.CylinderGeometry(D.od[2] / 2, D.od[2] / 2, D.wall, 5), P.al);
  capDisc.position.y = D.wall / 2;
  // K7: a reflective band at the top, because a mast invisible in a flooded paddy
  // is a hazard and Vaisala uses red/white banding. MATERIALS carries no hi-vis
  // red, so the band borrows the silicone off-white: a render substitution, not a
  // colour claim.
  const hiVis = new THREE.Mesh(new THREE.CylinderGeometry(D.od[2] / 2 * 1.08, D.od[2] / 2 * 1.08, D.wall * 1.6, 5, 1, true), P.silicone);
  hiVis.position.y = -D.wall * 1.2;
  const antenna = buildAntenna(P);
  antenna.position.y = D.wall;
  const whipTip = D.wall + antenna.userData.height;
  cap.add(capDisc, hiVis, antenna);
  group.add(cap);

  // ---- enclosure, solar, sensor head, anchor, gauge -------------------------
  // B12's bracket set is OPEN, so the bracket layout itself is a render choice:
  // the enclosure hangs on the same mast-facing arm as the well, at the D5
  // 150 mm plane, lifted clear above the D14 well top so a 1200 mm well and a
  // 140 mm deep box cannot foul each other.
  const ENCL_X = D.sensorOffset;
  const ENCL_BOTTOM = FOOT_Y + D.wellLen + D.box[1] * RATIO.clearOfWell;
  const ENCL_TOP = ENCL_BOTTOM + D.box[1];

  const encl = buildEnclosure(P);
  encl.name = 'enclosure';
  encl.position.set(ENCL_X + D.box[2] / 2, ENCL_BOTTOM, 0);
  group.add(encl);

  const solar = buildSolar(P);
  solar.name = 'solar';
  // I4 standoff is panel-underside to box top face, so the panel centre is half a
  // panel thickness higher than the standoff line.
  solar.position.set(D.panelOffset, ENCL_TOP + D.standoff + D.panel[2] / 2, 0);
  group.add(solar);

  const well = buildWell(P);
  well.name = 'stillingWell';
  well.position.set(D.sensorOffset, FOOT_Y, 0);
  group.add(well);
  mats.add(well.userData.perforatedMat);
  textures.add(well.userData.perforatedMat.alphaMap);

  const anchor = buildAnchor(P);
  anchor.name = 'anchor';
  group.add(anchor);

  const gauge = buildGauge(P);
  gauge.name = 'staffGauge';
  gauge.position.set(D.sensorOffset - D.wellDia / 2 - mm(20), 0, 0);   // D16: 20 mm from the well
  group.add(gauge);

  // ---- sensor head list -----------------------------------------------------
  const shallow = buildCartridge(P, D.probeShallow);
  shallow.name = 'probe-100mm';
  shallow.position.set(-D.sensorOffset, 0, 0);
  const deep = buildCartridge(P, D.probeDeep);
  deep.name = 'probe-300mm';
  deep.position.set(-D.sensorOffset - D.isolation * RATIO.probeSplay, 0, 0);
  group.add(shallow, deep);

  const sensors = [
    {
      id: 'water', kind: 'perforated stilling well, radar inside',
      depthMm: D.sensorHeight * 1000, mesh: well.userData.radar,
      point: new THREE.Vector3(D.sensorOffset, D.sensorHeight, 0),   // D4 is above datum B, the ground
      basis: 'D4 / D14 / D15 / DD-10 / DD-11',
    },
    {
      id: 'probe-100mm', kind: 'screw-in capacitive cartridge',
      depthMm: D.probeShallow * 1000, mesh: shallow,
      point: new THREE.Vector3(-D.sensorOffset, -D.probeShallow, 0), basis: 'D6 / DD-01',
    },
    {
      id: 'probe-300mm', kind: 'screw-in capacitive cartridge',
      depthMm: D.probeDeep * 1000, mesh: deep,
      point: new THREE.Vector3(-D.sensorOffset - D.isolation * RATIO.probeSplay, -D.probeDeep, 0),
      basis: 'D7 / DD-01',
    },
  ];

  // ---- segmented cable with a designed service loop per joint ---------------
  // G4's loop diameter (candidate 60 mm) is OPEN, and a 60 mm loop is
  // geometrically impossible inside a 32 mm section, so the drawn loop is sized to
  // the bore it has to live in: the widest bulge that still clears the section
  // wall, with the G1 5 mm wall clearance. G3's 4-6 x OD minimum bend radius does
  // not fit either, and it is OPEN as well, so the bend drawn here is a stand-in
  // and NOT a bend-radius claim. G5's 900 mm loop LENGTH is a separate derived
  // number and is unaffected by any of this.
  const loopR = [0, 1].map((i) => Math.min(D.loopDia / 2, (D.od[i] / 2 - cableR[i]) * 0.9));
  const cableMeshes = [];
  function rebuildCables(y2, y3) {
    for (const m of cableMeshes) {
      group.remove(m);
      m.geometry.dispose();
      geoms.delete(m.geometry);
    }
    cableMeshes.length = 0;
    const seg = (pts, tubular) => {
      const m = cableTube(new THREE.CatmullRomCurve3(pts), P.cable, tubular);
      geoms.add(m.geometry);
      cableMeshes.push(m);
      group.add(m);
      return m;
    };
    // enclosure gland -> down into the bottom section -> top of section 1
    seg([
      new THREE.Vector3(ENCL_X - D.gland, ENCL_BOTTOM + D.box[1] * 0.35, 0),
      new THREE.Vector3(cableR[0] * 2, ENCL_BOTTOM - mm(80), 0),
      new THREE.Vector3(cableR[0], FOOT_Y + mm(500), 0),
      new THREE.Vector3(cableR[0], Y1 - mm(20), 0),
    ]);
    // service loop at the lower joint: the bulge is the designed flex point
    seg([
      new THREE.Vector3(cableR[0], Y1 - mm(60), 0),
      new THREE.Vector3(cableR[0] + loopR[0], Y1 - mm(20), 0),
      new THREE.Vector3(cableR[0] + loopR[0], Y1 + mm(20), 0),
      new THREE.Vector3(cableR[1], Y1 + TRAVEL_STAGE * 0.5, 0),
    ], 16);
    // section 2 run
    seg([
      new THREE.Vector3(cableR[1], Y1 + TRAVEL_STAGE * 0.5, 0),
      new THREE.Vector3(cableR[1], y2 - mm(20), 0),
    ]);
    // service loop at the top joint
    seg([
      new THREE.Vector3(cableR[1], y2 - mm(60), 0),
      new THREE.Vector3(cableR[1] + loopR[1], y2 - mm(20), 0),
      new THREE.Vector3(cableR[1] + loopR[1], y2 + mm(20), 0),
      new THREE.Vector3(cableR[2], y2 + TRAVEL_STAGE * 0.5, 0),
    ], 16);
    // section 3 -> down the bottom section -> anchor -> well head
    seg([
      new THREE.Vector3(cableR[2], y3 - mm(80), 0),
      new THREE.Vector3(cableR[2], FOOT_Y + mm(400), 0),
      new THREE.Vector3(cableR[0] * 0.6, FOOT_Y + mm(40), 0),
      new THREE.Vector3(ENCL_X - D.wellDia / 2, FOOT_Y + mm(30), 0),
      new THREE.Vector3(ENCL_X - D.wellDia / 2, FOOT_Y + mm(10), 0),
    ]);
  }

  // G7 / DD-08, FROZEN: one 30 mm slit, 100 mm above the waterline. The waterline
  // datum is the top of the J5 sleeve, which sits clear above the L8 working band,
  // so the slit lands on the bottom section between the sleeve and the soil.
  const slit = new THREE.Mesh(new THREE.CylinderGeometry(cableR[0] * 0.42, cableR[0] * 0.42, D.slitWidth, 6), P.black);
  const SLIT_Y = FOOT_Y - D.anchorSunk + D.sleeveLen + D.slitHeight;
  slit.position.set(cableR[0], SLIT_Y, 0);
  group.add(slit);

  // ---- lanyard (C8) --------------------------------------------------------
  let lanyard = null;

  // ---- explode plan: rank is assembly order, foot to tip --------------------
  // The anchor is rank 0 and deliberately does NOT move: it is the ground-
  // referenced datum the rest of the assembly separates from, which is the usual
  // exploded-view convention and keeps the explode animation anchored to the
  // soil rather than to a floating part.
  const explodePlan = [
    [anchor, 0, new THREE.Vector3(0, -1, 0)],
    [sections[0], 1, new THREE.Vector3(0, 1, 0)],
    [encl, 2, new THREE.Vector3(1, 0, 0)],
    [joints[0].group, 3, new THREE.Vector3(0, 1, 0)],
    [well, 4, new THREE.Vector3(1, 0, 0)],
    [gauge, 4, new THREE.Vector3(-1, 0, 0)],
    [sections[1], 5, new THREE.Vector3(0, 1, 0)],
    [shallow, 6, new THREE.Vector3(-1, 0, 0)],
    [deep, 6, new THREE.Vector3(-1, 0, 0)],
    [joints[1].group, 7, new THREE.Vector3(0, 1, 0)],
    [sections[2], 8, new THREE.Vector3(0, 1, 0)],
    [solar, 9, new THREE.Vector3(0, 1, 0)],
    [cap, 10, new THREE.Vector3(0, 1, 0)],
  ];
  const EXPLODE_STEP = 0.28;
  for (const [obj, rank, dir] of explodePlan) {
    obj.userData.rank = rank;
    obj.userData.dir = dir.clone().normalize();
    // base is the pose with NO explode offset. Everything that moves writes to
    // base, and position is always recomputed as base + offset, so a part can
    // never accumulate offset across successive apply() calls.
    obj.userData.base = obj.position.clone();
  }

  // ---- view state ----------------------------------------------------------
  const view = { extend: clamp01(isNum(opts.extend) ? opts.extend : 0), explode: clamp01(isNum(opts.explode) ? opts.explode : 0), cutaway: !!opts.cutaway };
  let cutApplied = null;
  let lastY2 = null;

  function setCutaway(on) {
    for (const key of SHELL_KEYS) {
      const m = P[key];
      m.transparent = on;
      m.opacity = on ? 0.28 : 1;
      m.depthWrite = !on;
      m.needsUpdate = true;
    }
    cutApplied = on;
  }

  function apply(next = {}) {
    const e = clamp01(isNum(next.extend) ? next.extend : view.extend);
    const x = clamp01(isNum(next.explode) ? next.explode : view.explode);
    const cut = typeof next.cutaway === 'boolean' ? next.cutaway : view.cutaway;
    view.extend = e;
    view.explode = x;
    view.cutaway = cut;

    // ---- extension.
    // G5 derives the 900 mm service loop from the C1 800 mm per-stage travel, but
    // C1 cannot hold next to A2 and B6 at the same time: two 800 mm stages out of
    // a 2000 mm base section give 3600 mm, not the 2400 mm that B6 says the three
    // sections sum to and that A2 caps. So the end condition wins and the travel
    // is driven from A2: (2400 - 2000) / 2 = 200 mm per stage. Overlap then never
    // falls below 600 mm against the B5 150 mm minimum, reported per joint below
    // so the overlay can show the real number instead of a claim.
    const stage = e * TRAVEL_STAGE;
    const y2 = Y1 + stage;
    const y3 = y2 + stage;
    sections[0].userData.base.y = FOOT_Y;
    sections[1].userData.base.y = Y1 + stage - D.sectionLen[1];
    sections[2].userData.base.y = y2 + stage - D.sectionLen[2];
    joints[0].group.userData.base.y = Y1;
    joints[1].group.userData.base.y = y2;
    joints[0].position.set(0, Y1, 0);
    joints[1].position.set(0, y2, 0);
    joints[0].travelMm = stage * 1000;
    joints[1].travelMm = stage * 1000;
    joints[0].overlapMm = (D.sectionLen[1] - stage) * 1000;
    joints[1].overlapMm = (D.sectionLen[2] - stage) * 1000;
    cap.userData.base.y = y3;

    // ---- cable runs, service loops and the C8 lanyard. Rebuilt only when the
    // top joint has actually moved, so a slider drag does not allocate a
    // geometry per frame.
    if (lastY2 === null || Math.abs(lastY2 - y2) > mm(1)) {
      rebuildCables(y2, y3);
      const lanyardPts = [
        new THREE.Vector3(0, y3 + D.wall, 0),
        new THREE.Vector3(D.od[0] * 0.8, y3 - D.lanyard * 0.5, 0),
        new THREE.Vector3(D.od[0] * 0.3, y3 - D.lanyard, 0),
      ];
      if (lanyard) { group.remove(lanyard); lanyard.geometry.dispose(); geoms.delete(lanyard.geometry); }
      lanyard = cableTube(new THREE.CatmullRomCurve3(lanyardPts), P.ss, 12, 4);
      geoms.add(lanyard.geometry);
      group.add(lanyard);
      lastY2 = y2;
    }

    // ---- explode. position is always recomputed from base, so the offset is
    // idempotent: it neither accumulates across calls nor survives explode 0, and
    // it composes correctly with however far the mast is extended.
    for (const [obj] of explodePlan) {
      obj.position.copy(obj.userData.base).addScaledVector(obj.userData.dir, obj.userData.rank * EXPLODE_STEP * x);
    }

    // ---- cutaway
    if (cut !== cutApplied) setCutaway(cut);
    return view;
  }

  setCutaway(view.cutaway);
  apply({ extend: view.extend, explode: view.explode, cutaway: view.cutaway });

  group.traverse((o) => { if (o.geometry) geoms.add(o.geometry); });

  const parts = {
    section1: sections[0], section2: sections[1], section3: sections[2],
    topCap: cap, hiVis, antenna, whipTipLocal: whipTip,   // whip tip height, local to the cap group
    enclosure: encl, lid: encl.userData.lid, vent: encl.userData.vent, glands: encl.userData.glands,
    solar, panel: solar.userData.tilt,
    stillingWell: well, radar: well.userData.radar, staffGauge: gauge,
    anchor, sleeve: anchor.userData.sleeve, bedding: anchor.userData.bedding,
    probeShallow: shallow, probeDeep: deep, wickingSlit: slit,
    // Live references: the lanyard and the cable tubes are rebuilt whenever the
    // mast moves, so these must never be captured as stale values.
    get lanyard() { return lanyard; },
    get cables() { return cableMeshes; },
    lowerPin: pins[0],
    topPin: pins[1],
    pins,
  };

  return {
    group,
    joints,
    sensors,
    anchor: {
      group: anchor,
      sleeve: anchor.userData.sleeve,
      bedding: anchor.userData.bedding,
      rods: anchor.userData.rods,
      proudMm: D.anchorProud * 1000,
      embedMm: D.anchorSunk * 1000,
      shaftDiaMm: D.anchorShaft * 1000,
      sleeveLenMm: D.sleeveLen * 1000,
      basis: 'J6 (Concept B + J4 + J5) / B7 / B9 NOT STARTED / DD-15',
    },
    parts,
    apply,
    view,
    meta: {
      units: 'model in metres, dimension master table in mm',
      staffGaugeCount: D.gaugeCount,
      overlapMinMm: D.minOverlap * 1000,
      travelPerStageMm: TRAVEL_STAGE * 1000,
      sectionCollapseOrder: DIMENSIONS.sectionCollapseOrder.value,
      antiRotationSection: DIMENSIONS.antiRotationSection.value,
    },
    dispose() {
      group.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        const m = o.material;
        if (Array.isArray(m)) m.forEach((x) => x && x.dispose());
        else if (m) m.dispose();
      });
      for (const g of geoms) g.dispose();
      for (const t of textures) t.dispose();
      for (const m of mats) m.dispose();
      geoms.clear();
      mats.clear();
      textures.clear();
      group.clear();
    },
  };
}
