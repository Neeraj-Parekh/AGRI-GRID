/**
 * AGRI-GRID V2 -- dimension data module (single source of truth for the 3D view).
 *
 * OWNER: Agent A. This swarm task assigns EXACTLY ONE file to Agent A and no
 * other. Do not create, edit, rename or delete any other file from this task.
 * Re-derive nothing here: if a number is wrong, fix it against the source docs
 * and say so, never by inventing a plausible value.
 *
 * SOURCE DOCS (the only authority for every number in this file):
 *   documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md
 *   documentation/round2/AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md
 *
 * Group letters A..Q are the taxonomy groups of the dimension master table.
 * The master-table row id (A2, B7, D14, ...) is named at the start of every
 * note so any value can be traced back in one grep.
 *
 * RULES THIS FILE OBEYS (from the master table preamble, brief section 44):
 * 1. Every DIMENSIONS entry carries one of exactly four TAGS in its `basis`.
 * 2. Anything the master table marks OPEN or NOT STARTED lives in
 *    UNKNOWN_DIMENSIONS, never in DIMENSIONS. Where such a row still shows a
 *    candidate number in the table, that candidate is quoted inside `why` and
 *    is explicitly NOT adopted as a dimension.
 * 3. No invented numbers. A blank with a reason beats a precise-looking guess.
 * 4. The master table also uses two basis tags that are not in the four-tag
 *    section-44 scheme -- [ENGINEERING INFERENCE], [DESIGN RECOMMENDATION],
 *    [ENGINEERING RECOMMENDATION], [DESIGN RECOMMENDATION] and plain prose --
 *    so each entry maps it to the nearest TAGS value and records the original
 *    wording in its note. Rows whose basis column holds only a justification
 *    and no tag are mapped to TAGS.RANGE with that same caveat.
 * 5. Not dimensions, therefore deliberately absent from DIMENSIONS: the three
 *    frozen datums (exported as DATUMS), the frozen vertical chain (exported
 *    as DATUM_CHAIN), and the qualitative method/verdict rows (M8, M9, N4, N6,
 *    O7, O8, O9, O10, P10). Cross-referenced rows are held once only (F10 not
 *    repeated as N4, Q4 not repeated from D6/D7).
 * 6. Anchor concept: only the ADOPTED concept (J6 = Concept B + J4 + J5) is in
 *    DIMENSIONS. Rejected concepts J1 (A) and J3 (C) are in
 *    UNKNOWN_DIMENSIONS so a renderer cannot pick them up by accident.
 * 7. MATERIALS carries no sourced PBR data. The master table has no colours,
 *    roughnesses or metalness values, so those are conventional render
 *    parameters and every material note says so.
 *
 * All strings are ASCII and single-quoted; there are no template literals in
 * this file, so the module parses as plain ESM with no imports.
 */

export const TAGS = {
  DIRECT_SOURCE: 'DIRECT SOURCE',
  DERIVED: 'DERIVED CALCULATION',
  RANGE: 'ENGINEERING RANGE',
  ASSUMPTION: 'PROTOTYPE ASSUMPTION',
};

export const DATUMS = {
  A: 'mast axis',
  B: 'ground / plot floor',
  C: 'enclosure plane',
};

// Master table L7 / Q1, adopted verbatim as the frozen vertical datum chain,
// top to bottom. NOTE: L7 also names a "20 cm" step between the 10 cm and
// 30 cm probes, while D8 places the temperature probe at 150 mm. That
// inconsistency is unresolved, so the 8 items specified for this chain are
// used and the discrepancy is recorded in UNKNOWN_DIMENSIONS.
export const DATUM_CHAIN = [
  'solar panel',
  'electronics enclosure',
  'waterline',
  'water sensor',
  'soil surface',
  'soil probe 10 cm',
  'soil probe 30 cm',
  'anchor',
];

// id -> { value, unit, basis, note, group, [min], [max], [tol] }
export const DIMENSIONS = {
  // ---- A. Overall envelope -------------------------------------------------
  deployedHeightMax: {
    value: 2400, unit: 'mm', basis: TAGS.RANGE, group: 'A',
    note: 'A2. Deployed height max; <= 2.5 m keeps a 2 m mast under the one-person, no-counterweight rule learned from GeoData (1.22 kg at 2.74 m). 3-section telescope, 20 mm per section to canopy. Mast is GI 32 mm. Environmental exposure wind 8.5 N and buffalo. Status PARTIAL.',
  },
  deployedFootprint: {
    value: 0.35, unit: 'm^2', basis: TAGS.DERIVED, group: 'A',
    note: 'A7. Nominal estimate only. The 0.05 m^2 sail is derived (P9); the footprint itself is dominated by the anchor. Machinery must still be able to pass. Status PARTIAL.',
  },
  technicianAccessClearance: {
    value: 600, unit: 'mm', basis: TAGS.ASSUMPTION, group: 'A',
    note: 'A12. 600 mm is a one-person-can-work working radius. Needs hands plus a spanner, in mud and standing water. Status PARTIAL.',
  },

  // ---- B. Structural dimensions -------------------------------------------
  sectionDiameter1: {
    value: 32, unit: 'mm', min: 32, max: 32, tol: 0.2, basis: TAGS.DIRECT_SOURCE, group: 'B',
    note: 'B1. GI Class B 32 mm at Rs 173/m. 32 chosen over 25 because 25 mm cannot carry a 2 m mast with a 10 W panel [ENGINEERING INFERENCE]. Telescopic to itself, 20 mm radial to the next section, cut/unscrew for service, waterline exposure 0-300 mm. Status DERIVED.',
  },
  sectionDiameter2: {
    value: 25, unit: 'mm', min: 25, max: 25, tol: 0.2, basis: TAGS.DIRECT_SOURCE, group: 'B',
    note: 'B3. Al 6063 at the Rs/kg bar rate. Al-in-GI because GI-on-GI gallics and binds after ~30 wet cycles [ENGINEERING INFERENCE]. Nests in B1 with 2.5 mm radial clearance. Galvanic pair, so nylon isolation is mandatory (DD-16). Status DERIVED.',
  },
  sectionDiameter3: {
    value: 20, unit: 'mm', min: 20, max: 20, tol: 0.2, basis: TAGS.DIRECT_SOURCE, group: 'B',
    note: 'B4. Al 6063, same basis as B3. Nests in B2 with 2.5 mm radial clearance. Status DERIVED.',
  },
  minOverlapExtended: {
    value: 150, unit: 'mm (minimum)', basis: TAGS.RANGE, group: 'B',
    note: 'B5. 150 mm is about 0.6 x D1; below this the joint behaves as a hinge, above it the bend moment is carried by both tubes. Explicitly never tested. Status REQUIRES TEST.',
  },
  sectionLengths: {
    value: [2000, 1200, 800], unit: 'mm', tol: 5, basis: TAGS.RANGE, group: 'B',
    note: 'B6. Three sections summing to the 2400 mm of A2. The array is the section lengths in telescoping order (largest first, per C10), not a range. Status PARTIAL.',
  },
  anchorInsertionDepth: {
    value: 300, unit: 'mm', min: 150, max: 400, basis: TAGS.DERIVED, group: 'B',
    note: 'B7 [ENGINEERING INFERENCE]. We need 300 mm because the bottom 300 mm is the corrosion-critical zone. Arable sinks its anchor 15 cm with 10 cm proud (that procedure is J2). Mating interface is the mast foot, 20 mm to the probe, max 5 deg tilt, reverse-thread or pull-pin withdrawal, anaerobic mud. Status PARTIAL.',
  },

  // ---- C. Motion dimensions ------------------------------------------------
  extensionPerStage: {
    value: 800, unit: 'mm', min: 800, tol: 10, basis: TAGS.RANGE, group: 'C',
    note: 'C1. Equals the third B6 section length and retains the B5 150 mm minimum overlap. The table basis column holds a justification (A2 - A1 staged), not an evidence tag, so TAGS.RANGE is the nearest fit. Status PARTIAL.',
  },
  lockActuationTravel: {
    value: 12, unit: 'mm', basis: TAGS.ASSUMPTION, group: 'C',
    note: 'C2. Enough travel to feel a click through a glove. Button on the collar, 25 mm finger access. Open issue U-11: gloved, muddy hands. Status REQUIRES TEST.',
  },
  lockBolt: {
    value: 'M4 SS 304 + nyloc', unit: 'thread', basis: TAGS.DIRECT_SOURCE, group: 'C',
    note: 'C5. Rs 10-20 per piece in bulk. M3 in 304 is a known fatigue point in a 2 m mast, hence M4 [ENGINEERING INFERENCE]. Through the collar into the insert, 8 mm edge distance, 2 N.m, one spanner, corrosion exposure. Status DERIVED.',
  },
  antiCollapsePin: {
    value: 5, unit: 'mm', min: 4, max: 6, basis: TAGS.RANGE, group: 'C',
    note: 'C7. SS 304 split pin. Rescue tripods use positive stainless pins, never tube friction [DIRECT SOURCE: TAN10], which matches DD-13/DD-14. 2 mm clearance through the collar, visible and farmer-inspectable. Status DERIVED.',
  },
  lanyardLength: {
    value: 300, unit: 'mm', basis: TAGS.RANGE, group: 'C',
    note: 'C8. SS/PU lanyard that arrests a collapse at 1 m; top cap to B1 with 20 mm slack. The table basis column holds a justification, not an evidence tag, so TAGS.RANGE is the nearest fit. Status PARTIAL.',
  },
  antiRotationSection: {
    value: 'non-circular, triangular or pentagonal', unit: 'section profile', basis: TAGS.DIRECT_SOURCE, group: 'C',
    note: 'C6. The method is settled even though the profile is not dimensioned: a non-circular section resists twist [DIRECT SOURCE: Hastings, Skt]. Profile dimensions themselves are not in the master table. Status PARTIAL.',
  },
  sectionCollapseOrder: {
    value: 'largest section first', unit: 'collapse order', basis: TAGS.DIRECT_SOURCE, group: 'C',
    note: 'C10. Comrod nests all sections inside the largest, which gives the shortest retracted length. Status PARTIAL.',
  },

  // ---- D. Sensor geometry (D1/D2/D3 are the datums, exported as DATUMS) ----
  waterSensorHeightAboveGround: {
    value: 450, unit: 'mm', min: 41, max: 600, tol: 5, basis: TAGS.DERIVED, group: 'D',
    note: 'D4. Height above datum B (ground). 41 mm is the geometric minimum: H - 20 mm max depth >= 21 mm blind distance [DIRECT SOURCE: JSN 21-23 cm]. 450 mm is a working figure pending the stilling-well decision. Mounts in the stilling well (D14) or a bracket, 25 mm off the wall. This tolerance directly sets depth error. Status DERIVED.',
  },
  sensorOffsetFromMastAxis: {
    value: 150, unit: 'mm', min: 100, max: 250, basis: TAGS.RANGE, group: 'D',
    note: 'D5. Must clear the tube from the sensor own beam; 50 mm tube clearance. Mating interface is a bracket arm that unscrews for removal. Status PARTIAL.',
  },
  soilProbeDepthShallow: {
    value: 100, unit: 'mm', min: 100, max: 150, tol: 10, basis: TAGS.RANGE, group: 'D',
    note: 'D6. Epoxy-sealed capacitive probe. 10 cm is the shallowest rice rooting depth. Screw-in cartridge, 50 mm from the anchor, unscrews in 60 s, silt/fertiliser/root exposure. Status PARTIAL.',
  },
  soilProbeDepthDeep: {
    value: 300, unit: 'mm', min: 250, max: 400, tol: 10, basis: TAGS.RANGE, group: 'D',
    note: 'D7. Epoxy-sealed capacitive probe as D6. Two depths is the minimum defensible profile. 50 mm from the anchor. Status PARTIAL.',
  },
  temperatureProbeDepth: {
    value: 150, unit: 'mm', min: 100, max: 200, tol: 10, basis: TAGS.RANGE, group: 'D',
    note: 'D8. DS18B20; keep >= 50 mm off the MCU and 30 mm from the moisture probe. Oxidation and self-heating exposure. Status PARTIAL. The frozen L7 chain names a 20 cm step that this row does not match -- see UNKNOWN_DIMENSIONS.datumChain20cmStep.',
  },
  sensorIsolationDistance: {
    value: 50, unit: 'mm (minimum)', basis: TAGS.DERIVED, group: 'D',
    note: 'D12 [ENGINEERING INFERENCE]. The structure must not disturb the measurement: 50 mm probe-to-probe, probe-to-anchor and probe-to-mast. Status PARTIAL.',
  },
  sensorReplacementAccess: {
    value: '1 face, cartridge, no tools', unit: 'access', basis: TAGS.ASSUMPTION, group: 'D',
    note: 'D13. Table basis is [DESIGN RECOMMENDATION], mapped to the nearest TAGS value: cartridge not glue, because METER ships a tool precisely to make that mistake-proof. M12 or bayonet mating, 40 mm hand room, target under 60 s in mud. Status PROVISIONAL. See DD-01 and O1.',
  },
  stillingWellDiameter: {
    value: 100, unit: 'mm', min: 75, max: 150, basis: TAGS.DIRECT_SOURCE, group: 'D',
    note: 'D14 diameter. HDPE 40 mm class at Rs 53/m [DIRECT SOURCE: Indian supplier]; USGS and USBR both prescribe a stilling well. A 100 mm well forces the 60 deg beam (not 15 deg, per contradictions register C7) to reflect off the wall, which is why it is mandatory rather than optional. Clamps to the bracket, 10 mm sensor clearance, 20 mm from plot centre, lift out, silt and mosquito larvae. Status PARTIAL. See DD-10/DD-11.',
  },
  stillingWellHeight: {
    value: 1200, unit: 'mm', max: 1400, basis: TAGS.DIRECT_SOURCE, group: 'D',
    note: 'D14 height. The table gives no minimum height, only the 1400 mm maximum. Status PARTIAL. The well silts up and needs desilt access (DD-10).',
  },
  staffGaugeCount: {
    value: 1, unit: 'reference gauges', basis: TAGS.DIRECT_SOURCE, group: 'D',
    note: 'D16. Printed PVC staff/reference gauge bolted to the bracket, 20 mm from the well, +/-1 mm graduations [DIRECT SOURCE: brief section 6]. A physical reference next to the electronic reading is the single best validation artefact, and it is the calibration truth (Q9). Status PROVISIONAL.',
  },
  waterReferenceDatum: {
    value: 0, unit: 'mm relative to plot floor (datum B)', basis: TAGS.ASSUMPTION, group: 'D',
    note: 'D17. 0 = plot floor; the usable band is -20 to +20 cm relative to ground level, matching the one commercial AWD product surveyed [DIRECT SOURCE: Merik Aqua Watch]. Table basis is [DESIGN RECOMMENDATION], mapped to the nearest TAGS value. Status PARTIAL.',
  },

  // ---- E. Electronics geometry ---------------------------------------------
  enclosureWidth: {
    value: 180, unit: 'mm', tol: 0.5, basis: TAGS.DIRECT_SOURCE, group: 'E',
    note: 'E1 external W x H x D = 180 x 200 x 140 mm, ABS IP67 at Rs 620 (catalogue 280 x 200 x 140 box, Argt Solutions, Pune). The extra volume lets the battery sit in a separate compartment so a leaking cell cannot kill the node. 4 x M3 brass inserts, 20 mm wall, lid opens 100 deg, IP67 plus vent. Status DERIVED.',
  },
  enclosureHeight: {
    value: 200, unit: 'mm', tol: 0.5, basis: TAGS.DIRECT_SOURCE, group: 'E',
    note: 'E1 external H, same catalogue source and same status DERIVED. See enclosureWidth for the full context.',
  },
  enclosureDepth: {
    value: 140, unit: 'mm', tol: 0.5, basis: TAGS.DIRECT_SOURCE, group: 'E',
    note: 'E1 external D, same catalogue source and same status DERIVED. See enclosureWidth for the full context.',
  },
  enclosureWallThickness: {
    value: 3.0, unit: 'mm', min: 2.0, max: 4.0, tol: 0.3, basis: TAGS.RANGE, group: 'E',
    note: 'E2. Typical IP67 ABS. Impact exposure. Status PARTIAL.',
  },
  batteryCellDiameter: {
    value: 18, unit: 'mm', tol: 1, basis: TAGS.DIRECT_SOURCE, group: 'E',
    note: 'E4. DMEGC 2600 mAh 18650 cell. 2-slot holder plus BMS, 5 mm expansion clearance, pull-out tray. Swelling must not break the lid seal, which is the documented monsoon failure chain (corrections 1.3). 21700 4500 mAh is Rs 145 against Rs 112 for +73 % energy, hence 18650. Status DERIVED.',
  },
  batteryCellLength: {
    value: 65, unit: 'mm', tol: 1, basis: TAGS.DIRECT_SOURCE, group: 'E',
    note: 'E4. The 65 in the 18650 format, same source and same status DERIVED as batteryCellDiameter.',
  },
  batteryCellCount: {
    value: 2, unit: 'cells', basis: TAGS.DIRECT_SOURCE, group: 'E',
    note: 'E4. Two cells give 4420 mAh usable at 85 %, which is 689 days at a 10 min cadence -- energy is not the constraint (corrections 1.1). Status DERIVED.',
  },
  serviceToolClearance: {
    value: 10, unit: 'mm', basis: TAGS.ASSUMPTION, group: 'E',
    note: 'E8. 10 mm spanner plus 40 mm hand room, gloved, in mud. Status PARTIAL. Companion to DD-02: electronics must be field-openable by a local technician.',
  },

  // ---- F. Sealing geometry -------------------------------------------------
  lidGasket: {
    value: 'continuous 70-shore silicone O-ring', unit: 'seal', basis: TAGS.DIRECT_SOURCE, group: 'F',
    note: 'F1. A documented case had gaskets that met the IP67 standard but were still failing in the field, because of uneven compression; a continuous ring beats flat foam. O-ring groove in the lid, 2 mm minimum land, groove depth +/-0.1 mm, replaceable, compression-set and UV exposure. Status DERIVED. See DD-06.',
  },
  enclosureFastener: {
    value: 'M3 SS 304 + brass insert', unit: 'thread', basis: TAGS.DIRECT_SOURCE, group: 'F',
    note: 'F4. Brass M3 insert at Rs 2.30-3.00, heat-set into the lid. 8 mm edge distance, 1 N.m, one driver. Galvanic corrosion against a GI bracket, hence the nylon isolation of DD-16. Status DERIVED. Bore for the insert is M5 (2.9-3.1 mm).',
  },
  cableGland: {
    value: 'M16 nylon IP67 (PA66)', unit: 'thread', basis: TAGS.DIRECT_SOURCE, group: 'F',
    note: 'F6. Rs 20 for an M12 nylon gland up to Rs 50; M16 chosen for the sensor trunk. Needs at least 12 mm between adjacent glands. Panel hole diameter per the chosen gland datasheet -- that value is NOT STARTED in F7. Status DERIVED.',
  },
  ventCount: {
    value: 1, unit: 'vents', basis: TAGS.DIRECT_SOURCE, group: 'F',
    note: 'F8. ONE round ePTFE vent, top-mounted, screw-in or adhesive, 30 mm from the lid edge and splash-shielded. Round vents are rated IP67/IP68/IP69K and prevent the pressure differential that stresses a gasket. One is enough for 200 cm3 -- the pair-on-opposite-sides rule is for large cabinets. If it is not a Gore part, say so explicitly. Status DERIVED. See DD-06.',
  },
  drainageStrategy: {
    value: 'vent, not drain', unit: 'strategy', basis: TAGS.ASSUMPTION, group: 'F',
    note: 'F10. Table basis is [DESIGN RECOMMENDATION], mapped to the nearest TAGS value: drainage and a breather solve the same problem, so a sealed box should vent, not drain, or it admits water it cannot shed. 10 mm above the lowest internal point, must be clearable, silt exposure. Status PARTIAL. Cross-referenced from N4, which is not duplicated here.',
  },

  // ---- G. Cable geometry ---------------------------------------------------
  cableRoutingArchitecture: {
    value: 'segmented with a designed service loop per joint', unit: 'architecture', basis: TAGS.ASSUMPTION, group: 'G',
    note: 'G1. Table basis is [DESIGN RECOMMENDATION], mapped to the nearest TAGS value: a continuous full-length cable must flex at every extension and cannot be replaced, so segmented routing concentrates flexing at one designed point. M12 at each joint, 5 mm to the tube wall, per-segment replaceable. Status DERIVED. Corrections section 7 and DD-04/DD-13.',
  },
  cableOuterDiameter: {
    value: 4, unit: 'mm', basis: TAGS.DIRECT_SOURCE, group: 'G',
    note: 'G2. 2-core shielded flexible-rated UV-stable polyurethane or silicone jacket, range 4-6 mm. This entry holds the 4 mm floor of that range; use 6 mm for clearance and bend-radius checks. 5 mm to the wall, UV and water-wicking exposure. Status PARTIAL.',
  },
  serviceLoopLength: {
    value: 900, unit: 'mm', min: 600, max: 1200, basis: TAGS.DERIVED, group: 'G',
    note: 'G5. Explicit arithmetic: travel (800, from C1) + 100 slack. Must absorb the extension without tension; 20 mm to the tube, pinch exposure. Status PARTIAL.',
  },
  wickingSlitWidth: {
    value: 30, unit: 'mm', tol: 10, basis: TAGS.ASSUMPTION, group: 'G',
    note: 'G7. ONE slit in the cable sheath, 30-40 mm wide (this entry holds the 30 mm floor of the range), +/-10 mm. Table basis is [DESIGN RECOMMENDATION], mapped to the nearest TAGS value: the documented field fix is to cut a small slot in the insulation to break the suction effect, and without it water at the near end shorts the far end. Must sit ABOVE the splash line. Status FROZEN. See DD-08 and DD-09.',
  },
  wickingSlitHeightAboveWaterline: {
    value: 100, unit: 'mm above the waterline', tol: 10, basis: TAGS.ASSUMPTION, group: 'G',
    note: 'G7/DD-08. The slit height is a frozen value; only its width is ranged. Status FROZEN.',
  },
  cableFlexCycleLife: {
    value: 500, unit: 'extension cycles (minimum)', basis: TAGS.ASSUMPTION, group: 'G',
    note: 'G8. Nobody publishes a cycle count for this geometry (open issue U-08). Status REQUIRES TEST. Corrections section 7: stop searching, must be tested.',
  },

  // ---- H. RF geometry ------------------------------------------------------
  antennaType: {
    value: 'telescopic whip, 2-3 dBi or less', unit: 'antenna', basis: TAGS.DIRECT_SOURCE, group: 'H',
    note: 'H1. Fiberglass whip in an SMA bulkhead in the top cap, at least 50 mm from metal, unscrewable, rain and wind exposure. A 1/4-wave monopole at 866 MHz is about 87 mm and about 2.15 dBi [DERIVED]. Above 2 dBi is a licensing question, not a link-budget one: Table II of G.S.R. 853(E) permits 500 mW e.r.p. for metering and environmental sensing. Status PARTIAL.',
  },
  antennaHeightAboveCanopy: {
    value: 500, unit: 'mm', min: 300, max: 800, basis: TAGS.RANGE, group: 'H',
    note: 'H2. Arable deploys 3-4 ft above max canopy [DIRECT SOURCE]. Wet vegetation exposure. Status PARTIAL.',
  },
  quarterWaveKeepOut: {
    value: 87, unit: 'mm (minimum)', min: 87, basis: TAGS.DERIVED, group: 'H',
    note: 'H6. At least lambda/4 from metal is the standard keep-out for conductive obstructions [DERIVED]. Detuning exposure. Status PARTIAL.',
  },
  loraChannelPlanMhz: {
    value: [865.0625, 865.4025, 865.985], unit: 'MHz', basis: TAGS.DIRECT_SOURCE, group: 'H',
    note: 'H7. IN865-867. The EU868 defaults (868.1/868.3/868.5) are OUTSIDE the Indian band, and these three also avoid the four Table IV RFID centres (865.7/866.3/866.9/867.5). Status PARTIAL. Contradictions register C11.',
  },

  // ---- I. Solar geometry ---------------------------------------------------
  solarPanelWidth: {
    value: 260, unit: 'mm', basis: TAGS.DIRECT_SOURCE, group: 'I',
    note: 'I1. Polycrystalline panel from the supplied blueprint, 260 x 170 x 18 mm. 4 x M4 bolt pattern, lift off for service, rain and hail exposure. Status PARTIAL.',
  },
  solarPanelHeight: {
    value: 170, unit: 'mm', basis: TAGS.DIRECT_SOURCE, group: 'I',
    note: 'I1. Same blueprint source and same status PARTIAL as solarPanelWidth.',
  },
  solarPanelThickness: {
    value: 18, unit: 'mm', basis: TAGS.DIRECT_SOURCE, group: 'I',
    note: 'I1. Same blueprint source and same status PARTIAL as solarPanelWidth. Note the electrical trap in corrections 1.4: a 6 V nominal poly module has Voc 7.2-8.4 V, which exceeds the TP4056 absolute maximum, hence the series Schottky plus 5.1 V TVS clamp.',
  },
  solarPanelTilt: {
    value: 20, unit: 'deg', min: 15, max: 30, tol: 2, basis: TAGS.DIRECT_SOURCE, group: 'I',
    note: 'I2. The blueprint says 15-30 deg. The single highest-value dimension on the node: tilt plus standoff is what keeps the box at 40 degC instead of 65 degC. Friction clamp, 20 mm to the mast, hand-adjustable, tilts down for cleaning. Status PARTIAL.',
  },
  solarStandoffPanelToBox: {
    value: 25, unit: 'mm', min: 20, max: 40, basis: TAGS.RANGE, group: 'I',
    note: 'I4. Solar shielding cut loading 40-50 % [DIRECT SOURCE]. Status PARTIAL. DD-05 freezes the standoff at 20-30 cm; corrections 1.1 notes the 10 W panel and two cells are roughly 25x oversized at 30 min cadence, so the standoff is doing thermal work the panel size is not.',
  },
  solarCentreOfGravityOffset: {
    value: 180, unit: 'mm ahead of the mast axis', basis: TAGS.DERIVED, group: 'I',
    note: 'I5. Panel mass ahead of the mast axis, which is the tipping driver. Status PARTIAL. Not to be confused with the six-state centre-of-gravity analysis, which is NOT STARTED (P5).',
  },
  solarProjectedArea: {
    value: 0.03, unit: 'm^2', basis: TAGS.DERIVED, group: 'I',
    note: 'I6. From 260 x 170 mm. Wind exposure. Status DERIVED.',
  },

  // ---- J. Ground interface (adopted concept J6 = Concept B + J4 + J5) ------
  anchorConcept: {
    value: 'Concept B + J4 + J5', unit: 'concept', basis: TAGS.ASSUMPTION, group: 'J',
    note: 'J6, the RECOMMENDED anchor. Table basis is [ENGINEERING RECOMMENDATION], mapped to the nearest TAGS value: it avoids guy wires, matches the one documented field procedure, and protects the actual weak member. Status PROVISIONAL. The rejected concepts J1 (spike) and J3 (cross-foot) are in UNKNOWN_DIMENSIONS.',
  },
  anchorProudAboveGround: {
    value: 100, unit: 'mm above ground', basis: TAGS.DIRECT_SOURCE, group: 'J',
    note: 'J2, Concept B screw-in ground anchor with a handlebar, sunk 150 mm and left 100 mm proud, retained by I-bolts. The only published field procedure we found [DIRECT SOURCE: Arable]. Status PARTIAL. Cross-reference: B7 puts the corrosion-critical embedment at 300 mm.',
  },
  anchorSunkDepth: {
    value: 150, unit: 'mm', basis: TAGS.DIRECT_SOURCE, group: 'J',
    note: 'J2, the Arable-documented sunk depth, paired with anchorProudAboveGround. Status PARTIAL. This is NOT the same quantity as B7 anchorInsertionDepth (300 mm): J2 is the documented procedure, B7 is the embedment we actually need. Both are retained because the source doc states both.',
  },
  anchorBeddingGravel: {
    value: 20, unit: 'kg of gravel + bentonite', basis: TAGS.ASSUMPTION, group: 'J',
    note: 'J4. About Rs 200 in total. Table basis is [ENGINEERING RECOMMENDATION], mapped to the nearest TAGS value: the most effective cheap corrosion mitigation for a ground anchor. Status PROVISIONAL. See DD-15.',
  },
  anchorBeddingHeight: {
    value: 300, unit: 'mm above the final mud line', basis: TAGS.ASSUMPTION, group: 'J',
    note: 'J4. The top of the gravel-and-bentonite bedding sits 300 mm above the final mud line, which is the same 300 mm corrosion-critical zone as B7. Status PROVISIONAL. See DD-15.',
  },
  waterlineSleeveLength: {
    value: 500, unit: 'mm', basis: TAGS.DIRECT_SOURCE, group: 'J',
    note: 'J5. PVC/HDPE sleeve, sealed at the top, about Rs 150. Removes the mast from the wash zone, which is the single worst corrosion location [DIRECT SOURCE: AGA]. Status DERIVED. See DD-15.',
  },

  // ---- K. Human interface (the weakest group in the master table) -----------
  lockActuationSize: {
    value: 25, unit: 'mm', min: 20, max: 30, basis: TAGS.DIRECT_SOURCE, group: 'K',
    note: 'K2. A large and very robust red POM/SS button that cannot trap a finger or a glove [DIRECT SOURCE: Skt]. Interfaces with the C2 12 mm travel, 25 mm finger access, gloved, mud. Status PARTIAL.',
  },
  lockActuationForce: {
    value: 40, unit: 'N (maximum)', basis: TAGS.ASSUMPTION, group: 'K',
    note: 'K3. One hand, in mud, possibly wet. Status REQUIRES TEST.',
  },
  transportWeightMax: {
    value: 2.5, unit: 'kg (maximum)', basis: TAGS.RANGE, group: 'K',
    note: 'K4. The learnable constraint is 1.22 kg at 2.74 m [DIRECT SOURCE: GeoData H9c]; we allow 2x for the 10 W panel plus two cells. One-hand carry is a hard requirement. Status PARTIAL.',
  },
  hiVisMarking: {
    value: 'reflective band at the top', unit: 'marking', basis: TAGS.ASSUMPTION, group: 'K',
    note: 'K7. A mast invisible in a flooded paddy is a hazard; Vaisala uses red/white banding. Table basis is [ENGINEERING RECOMMENDATION], mapped to the nearest TAGS value. Sun and fade exposure. Status PARTIAL.',
  },

  // ---- L. Agricultural interface -------------------------------------------
  harvestRemovalTime: {
    value: 60, unit: 's (maximum)', basis: TAGS.ASSUMPTION, group: 'L',
    note: 'L5. Collapse, pull pin, lift. No tools. The brief asks whether a farmer can remove the node before harvesting and the answer must be yes. Status REQUIRES TEST. Same 60 s target as O1/DD-01.',
  },
  workingWaterDepthBand: {
    value: 150, unit: 'mm (top of band)', min: 0, basis: TAGS.DERIVED, group: 'L',
    note: 'L8 [ENGINEERING INFERENCE]. 0-150 mm is realistic; the 0-20 cm target is unverified (open issue U-06). If fields are about 100 mm deep, the 21-25 cm blind zone matters far less than assumed. Status REQUIRES TEST.',
  },

  // ---- M. Manufacturing dimensions -----------------------------------------
  heatSetInsertBoreM3: {
    value: 2.9, unit: 'mm', max: 3.1, basis: TAGS.DIRECT_SOURCE, group: 'M',
    note: 'M5. Bore range 2.9-3.1 mm for an M3 heat-set insert; this entry holds the 2.9 mm floor, use 3.1 mm as the upper limit. The insert itself is 3 x 4 mm. Status DERIVED.',
  },
  printBedEnvelope: {
    value: 200, unit: 'mm (200 x 200 envelope)', basis: TAGS.DERIVED, group: 'M',
    note: 'M6. All printed parts must fit this envelope. The master table states no evidence tag on this row, so TAGS.DERIVED is the nearest fit. Status DERIVED. Printed parts are PETG or POM on FDM (M1, M8).',
  },

  // ---- N. Environmental ----------------------------------------------------
  condensationWaterPerCycle: {
    value: 0.3, unit: 'g per cycle in 200 cm3 (top of range)', min: 0.1, basis: TAGS.DERIVED, group: 'N',
    note: 'N1. Range 0.1-0.3 g; this entry holds the 0.3 g design case. Psychrometrics for 50 degC at 40 % RH cooling to 24 degC saturation. Orders of magnitude more than needed to bridge a 3.3 V rail. Status VERIFIED. See DD-06/DD-07.',
  },
  internalDesignTemperature: {
    value: 65, unit: 'degC (top of band)', min: 55, basis: TAGS.DIRECT_SOURCE, group: 'N',
    note: 'N2. 55-65 degC [DIRECT SOURCE: nVent / Telcordia GR-487]; 65 degC is the design point per corrections 1.3. An NMC 18650 cycled at 60 degC lost 65 % of capacity after 140 cycles against 4 % at room temperature, and component reliability halves per 10 degC above 22-24 degC, so a 55-65 degC box is a 4x to 16x reliability loss. Status REQUIRES TEST.',
  },
  enclosureSolarAbsorptanceWhite: {
    value: 0.14, unit: 'solar absorptance', basis: TAGS.DIRECT_SOURCE, group: 'N',
    note: 'N3. White 0.14, grey 0.75, black 0.97 [DIRECT SOURCE: nVent]. Status FROZEN. DD-05: white is the one change that fixes condensation, cell thermal death and panel derating at once. See MATERIALS.absWhite, absGrey, absBlack.',
  },

  // ---- O. Maintenance ------------------------------------------------------
  sensorReplacementTime: {
    value: 60, unit: 's (maximum)', basis: TAGS.ASSUMPTION, group: 'O',
    note: 'O1/DD-01. Screw-in, keyed, O-ring-sealed cartridge, no tools. Status REQUIRES TEST. What fails first is the battery divider if it is ungated, then the cell thermally, then the vent filter, then the sensor (O8).',
  },
  batteryReplacementTime: {
    value: 120, unit: 's', basis: TAGS.ASSUMPTION, group: 'O',
    note: 'O2/DD-03. Pull-out tray, no tools, radio+battery pod separable from the sensor head. Status PARTIAL.',
  },
  pcbReplacementTime: {
    value: 300, unit: 's', basis: TAGS.ASSUMPTION, group: 'O',
    note: 'O3. Lifts out on 4 standoffs. Status PARTIAL. Conformal-coated, not potted (DD-07), so it stays re-solderable.',
  },
  cableReplacementScope: {
    value: 'per segment at M12 joints', unit: 'scope', basis: TAGS.DERIVED, group: 'O',
    note: 'O4, inherited from G1. Status DERIVED.',
  },
  solarReplacementFastener: {
    value: '4 x M4, lift off', unit: 'fastening', basis: TAGS.ASSUMPTION, group: 'O',
    note: 'O6, inherited from the I1 bolt pattern. Status PARTIAL.',
  },

  // ---- P. Analysis dimensions ----------------------------------------------
  secondMomentOfArea32GI: {
    value: 2.62e4, unit: 'mm^4', basis: TAGS.DERIVED, group: 'P',
    note: 'P1. pi/64 x (D^4 - d^4) for 32 mm OD GI, wall 2.6 mm, ID 26.8 mm [CALC, corrections section 3]. This value INHERITS the 2.6 mm wall assumption, which is itself open (B2): a thinner wall changes I by about 15 %, which changes no verdict in the table. Status DERIVED.',
  },
  // CORRECTED by Agent D. The previous value here was 8.6 MPa, which appeared in NO
  // source document -- it was the pre-correction M/I figure for load case D, struck
  // out of the corrections file, then re-quoted here with a P2 citation and a
  // "VERIFIED" status. sigma = M/Z, and Z = I/c = 1637.5 mm^3.
  maxBendingStress: {
    value: 39.7, unit: 'MPa (max across the five non-push load cases A/B/E/G/I)', basis: TAGS.DERIVED, group: 'P',
    note: 'P2, corrected. Stress is M/Z, never M/I. The five environmental/handling cases run 4.7-39.7 MPa, i.e. 6x inside the ~250 MPa yield, so the tube is not the weak member for those loads.',
  },
  farmerPushStress: {
    value: 274.8, unit: 'MPa (load case D: 300 N side load at 1.5 m)', basis: TAGS.DERIVED, group: 'P',
    note: 'P2, corrected. 300 N x 1.5 m = 450 N.m over Z = 1637.5 mm^3 = 274.8 MPa, which EXCEEDS the ~250 MPa yield. This is the single most important structural result in the project: the tube survives wind and handling, but a farmer side-push reaches yield, and that load is reacted by the LOCK COLLAR AND SPLIT PIN, not the tube wall. Which is why DD-13/DD-14 are the primary structural safety case, not cheap insurance. Found by Agent B, confirmed by Agent D by independent re-derivation.',
  },
  sectionModulusZ: {
    value: 1637.5, unit: 'mm^3', basis: TAGS.DERIVED, group: 'P',
    note: 'P1b. Z = I/c with I = 2.62e4 mm^4 (P1) and c = OD/2 = 16 mm. Bending stress is M/Z; dividing by I instead omits 1/c and understates every stress by 16x.',
  },
  windForce: {
    value: 8.5, unit: 'N at 2.5 m and 16.7 m/s', basis: TAGS.DERIVED, group: 'P',
    note: 'P3. F = 1/2 x rho x v^2 x A with A = 0.05 m^2. Status VERIFIED. Wind is not the dominant load; the real loads are mechanical (a farmer wading, a buffalo, a transplanter, bund harvesting).',
  },
  sailArea: {
    value: 0.05, unit: 'm^2', basis: TAGS.DERIVED, group: 'P',
    note: 'P9. Centre-of-pressure / wind area = panel 0.03 m^2 + enclosure 0.02 m^2. This is the area used by the P3 wind force. Status DERIVED.',
  },

  // ---- Q. Installation -----------------------------------------------------
  verticalityTolerance: {
    value: 2, unit: 'deg (plus/minus)', basis: TAGS.RANGE, group: 'Q',
    note: 'Q2. A built-in vial (SECO, Geomaster, SitePro all do this) is the check. Applies to A2 and A3. Status PROVISIONAL.',
  },
  soilProbeDepthTolerance: {
    value: 10, unit: 'mm (plus/minus)', basis: TAGS.DERIVED, group: 'Q',
    note: 'Q4, inherited from the D6/D7 tolerances. Status PARTIAL.',
  },
  installationTimeTarget: {
    value: 600, unit: 's (maximum, i.e. 10 min)', basis: TAGS.ASSUMPTION, group: 'Q',
    note: 'Q6. One person, one spanner, no loose parts. Arable equivalent: connect the post, the sensors and a solar panel, no other know-how required. Status REQUIRES TEST.',
  },
  installationSteps: {
    value: 'arrive, extend, anchor, position sensor, activate, verify signal, calibrate, leave', unit: 'steps', basis: TAGS.DIRECT_SOURCE, group: 'Q',
    note: 'Q7 [DIRECT SOURCE: brief section 24]. Status PARTIAL.',
  },
  installationTools: {
    value: '13 mm spanner (I-bolts), 10 mm spanner (enclosure), optional magnetic coating gauge', unit: 'tools', basis: TAGS.DIRECT_SOURCE, group: 'Q',
    note: 'Q8. Arable uses a 13 mm spanner. The coating gauge exists to verify the DD-15 requirement of HDG at 85 um or more, because measured layers came in 25 % under spec. Status PARTIAL.',
  },
  calibrationProcedure: {
    value: '2-point at 0 and max depth against the staff gauge', unit: 'procedure', basis: TAGS.ASSUMPTION, group: 'Q',
    note: 'Q9. Makes the physical reference the calibration truth (D16). Status PROVISIONAL.',
  },
};

// id -> { note, why } -- everything the master table marks OPEN or NOT STARTED,
// plus the rejected anchor concepts and one unresolved source inconsistency.
export const UNKNOWN_DIMENSIONS = {
  // ---- A. Overall envelope -------------------------------------------------
  collapsedLength: {
    note: 'A1. Bayonet collar to the head, with a farmer one-hand carry, opens from the top, carried in rain.',
    why: 'OPEN. Pouch dimensions are unknown (open issue U-12), so the retracted length cannot be derived. No value adopted. A5 transport length and A10 storage envelope both resolve to A1 and are blocked with it.',
  },
  deployedHeightMinUsable: {
    note: 'A3. One section, 41 mm from the water datum, must clear max canopy plus sensor standoff.',
    why: 'OPEN. The value column shows 1200 mm but the row status is OPEN and no basis is given, so it is not adopted. Blocked on A1.',
  },
  usableSensingHeight: {
    note: 'A4. The usable band between max deployed height and min usable height.',
    why: 'OPEN. Defined as A2 minus A3, and A3 is itself OPEN, so it is unresolved by construction.',
  },
  transportLength: {
    note: 'A5. Equals A1.',
    why: 'OPEN. Derived from A1, which is OPEN.',
  },
  transportWidth: {
    note: 'A6. Sensor cage diameter plus the clamp.',
    why: 'OPEN. The sensor cage diameter (D11) is itself OPEN, so the transport width cannot be bounded.',
  },
  operatingEnvelopeInclPanel: {
    note: 'A8. Bracket clamp, 30 mm to the mast, tilts down for cleaning, rain driven. Panel is 260 x 170 mm [DIRECT SOURCE: blueprint].',
    why: 'OPEN, and the panel tilt is an open question. The bracket, standoff and tilt-down geometry are not closed, so the envelope cannot be drawn. I2 carries the 20 deg nominal.',
  },
  operatingEnvelopeInclAntenna: {
    note: 'A9. Telescopic whip, SMA in the top cap, extends by hand, rain and wind.',
    why: 'OPEN. The 50 mm keep-out from metal is an open question here; H1 and H6 carry the sourced whip figures.',
  },
  storageEnvelope: {
    note: 'A10. Equals A1.',
    why: 'OPEN. The row is marked NOT STARTED, and A1 is OPEN too.',
  },
  installationEnvelope: {
    note: 'A11.',
    why: 'OPEN. The row is marked NOT STARTED; it needs a site, which we do not have.',
  },

  // ---- B. Structural dimensions -------------------------------------------
  sectionWallThickness: {
    note: 'B2. GI Class B wall for the 32 mm section; corrodes in the waterline band.',
    why: 'OPEN, marked [ASSUMPTION] with the Class B spec unconfirmed (open issue U-01a). Corrections section 3 carries the arithmetic at 2.6 mm as an assumption only: a thinner wall changes the second moment by about 15 %. That assumed 2.6 mm is the basis of P1 and is flagged in its note, but it is not adopted here as a dimension.',
  },
  anchorShaftDiameter: {
    note: 'B8. SS or HDG, clamps to B1, 10 mm gap, exposed to fertiliser and chloride.',
    why: 'OPEN. The table shows a candidate of 20 mm, but it is marked [ENGINEERING RANGE] on a row whose status is OPEN, so 20 mm is NOT adopted. Verify against an anchor datasheet first.',
  },
  anchorHelixGeometry: {
    note: 'B9. Helix diameter, pitch and turn count.',
    why: 'OPEN, marked NOT STARTED. No helical anchor is manufactured in India, so this is import-only and there is nothing to dimension against.',
  },
  footBasePlate: {
    note: 'B10. Foot or base plate geometry.',
    why: 'OPEN, marked NOT STARTED.',
  },
  pullOutResistance: {
    note: 'B11. Anchor pull-out strength.',
    why: 'OPEN, marked NOT STARTED and needs site soil (open issue U-07). Corresponds to the unquantified pull-out in saturated clay named in J1.',
  },
  bracketSet: {
    note: 'B12. Panel, sensor and gland brackets in Al plus nylon; nylon isolation is mandatory, never SS direct into GI (DD-16).',
    why: 'OPEN. Mating interface and clearances are sketched but the bracket set itself is not dimensioned.',
  },

  // ---- C. Motion dimensions ------------------------------------------------
  lockCollarHeight: {
    note: 'C3. Al or POM collar clamping B3 to B1, 5 mm to the tube OD, removable, galvanic risk against GI.',
    why: 'OPEN. The table shows a candidate of 30 mm on a row whose status is OPEN, so 30 mm is NOT adopted.',
  },
  clampBandWidth: {
    note: 'C4. SS 304 band width on the lock.',
    why: 'OPEN. The table shows a candidate of 20 mm on a row whose status is OPEN, so 20 mm is NOT adopted.',
  },
  guyLine: {
    note: 'C9. SS/PU guy line from the top cap to a second anchor, 45 deg minimum angle.',
    why: 'OPEN. The table shows a candidate of 1.5 m marked [PROTOTYPE ASSUMPTION] on an OPEN row, so 1.5 m is NOT adopted. It is also conditional: not needed if the split pin holds, and the adopted anchor concept J6 explicitly avoids guy wires.',
  },

  // ---- D. Sensor geometry --------------------------------------------------
  sensorHeadLength: {
    note: 'D9. Head on a bayonet to the mast, one-face removal, mud packing.',
    why: 'OPEN. The table shows a candidate of 300 mm nominal against 400 mm max on an OPEN row, so neither is adopted.',
  },
  sensorHeadDiameter: {
    note: 'D10. POM or steel head, bayonet, sized for gloved hands and impact.',
    why: 'OPEN. Candidate 60/80/100 mm is not adopted. L3 depends on this, and L3 is also OPEN.',
  },
  protectiveCage: {
    note: 'D11. 316L or PVC cage that keeps silt off the sensor, the Concept C part recommended in corrections section 4. Clips over the head, 3 mm sensor clearance, lift off.',
    why: 'OPEN. Candidates 60/80/100 mm diameter and 120/200 mm height are not adopted, so A6 transport width is blocked with it.',
  },
  wellInletHoles: {
    note: 'D15. HDPE inlet holes in the stilling well; 6 vents damp waves without admitting rain, 2 mm each.',
    why: 'OPEN. Candidate 6 holes (4 to 10) is not adopted.',
  },

  // ---- E. Electronics geometry ---------------------------------------------
  pcbDimensions: {
    note: 'E3. FR4 board, 4 x M3 standoffs 6 mm, 10 mm to the wall, +/-0.2 mm, lifts out.',
    why: 'OPEN. Candidate 80 x 55 mm (50 x 30 to 100 x 70) is not adopted.',
  },
  regulatorClearance: {
    note: 'E5. Hot-component clearance inside a sealed sun-baked box: 10 mm to the wall, 20 mm to the cell, thermal path rather than conduction.',
    why: 'OPEN. Candidate 8/10/15 mm is not adopted. This is thermally the most important internal dimension, because internal design temperature is 55-65 degC (N2).',
  },
  internalFreeVolume: {
    note: 'E6. Free volume left inside the 180 x 200 x 140 mm enclosure once everything is fitted.',
    why: 'OPEN, marked NOT STARTED. It cannot be computed until E1-E5 are derived, and it is what catches everything-fits-individually-but-not-with-cables-fitted. Deliberately not guessed.',
  },
  antennaConnectorClearance: {
    note: 'E7. SMA bulkhead needs 20 mm radial; one spanner.',
    why: 'OPEN. Candidate 15/20/30 mm is not adopted.',
  },

  // ---- F. Sealing geometry -------------------------------------------------
  oringGrooveGeometry: {
    note: 'F2. Groove depth and width for the 70-shore silicone O-ring of F1.',
    why: 'OPEN, marked NOT STARTED. It needs the squeeze percentage from the ring datasheet (typically 20-30 % for a 70-shore ring) and must never be invented.',
  },
  gasketLandWidth: {
    note: 'F3. ABS/PC land under the gasket, +/-0.3 mm flatness.',
    why: 'OPEN. Candidate 8/10/14 mm is not adopted. Note that the max unsupported span is a sealing dimension, not a cosmetic one.',
  },
  maxUnsupportedGasketSpan: {
    note: 'F5. The span beyond which the lid bows and gasket compression becomes uneven, which is the documented field failure.',
    why: 'OPEN. Candidate 150 mm is not adopted, so F3 and the lid design stay unresolved.',
  },
  glandPanelHole: {
    note: 'F7. Panel-hole diameter and gland body length for the M16 gland of F6.',
    why: 'OPEN, marked NOT STARTED. It must be taken from the chosen gland datasheet and never invented. Blocks F6 clearance checks.',
  },
  ventMembraneArea: {
    note: 'F9. Membrane area of the single ePTFE vent of F8.',
    why: 'OPEN, marked NOT STARTED. It comes from the vent datasheet.',
  },
  sealingStackUpDrawing: {
    note: 'F11. Outside, wall, gasket, lid, fastener, gland, cable, coating, PCB.',
    why: 'OPEN, marked NOT STARTED. One of the 16 required drawings in the brief, and the drawing that would close F2, F3, F5 and F7 at once.',
  },

  // ---- G. Cable geometry ---------------------------------------------------
  cableMinBendRadius: {
    note: 'G3. 4-6 x OD is typical for flexible PU; flex-fatigue exposure.',
    why: 'OPEN. Candidate 20 mm is not adopted.',
  },
  serviceLoopDiameter: {
    note: 'G4. Must absorb the 800 mm of travel (C1) without tension, 20 mm to the tube, pinch exposure.',
    why: 'OPEN. Candidate 40/60/100 mm is not adopted. Only the loop LENGTH (G5) is derived, so a loop radius must not be inferred from it.',
  },
  strainReliefLength: {
    note: 'G6. At least 5 x cable OD at the gland; this is the classic pull-out failure.',
    why: 'OPEN. Candidate 25/40/60 mm is not adopted.',
  },
  shieldedTrunkFill: {
    note: 'G9. Fill of the shielded trunk cable.',
    why: 'OPEN, marked NOT STARTED.',
  },

  // ---- H. RF geometry ------------------------------------------------------
  antennaToElectronicsSeparation: {
    note: 'H3. 200/250/400 mm. The whip sits outside the enclosure, so this is mostly about the feed; detuning exposure.',
    why: 'OPEN. Candidate 250 mm is not adopted.',
  },
  antennaToPanelSeparation: {
    note: 'H4. 150/250 mm, with 100 mm clearance. A solar panel is a reflector, so the whip must be kept clear.',
    why: 'OPEN. Candidate 250 mm is not adopted.',
  },
  coaxMinBendRadius: {
    note: 'H5. 10 x the coax OD is the usual rule.',
    why: 'OPEN. Candidate 25 mm is not adopted, and the coax OD it is a multiple of is not dimensioned anywhere in the table.',
  },

  // ---- I. Solar geometry ---------------------------------------------------
  solarBracketGeometry: {
    note: 'I3. Al plus nylon bracket, 40 mm wide and 3 mm thick, M4, 10 mm clearance, galvanic isolation.',
    why: 'OPEN. Both candidates are not adopted, which leaves A8 (operating envelope incl. panel) open too.',
  },
  solarCableExit: {
    note: 'I7. Cable exits on the underside, shaded side, 50 mm bend radius, 50 mm from the panel edge; water exposure.',
    why: 'OPEN. Candidate 50 mm is not adopted.',
  },

  // ---- J. Ground interface -------------------------------------------------
  groundSpikeConceptA: {
    note: 'J1, Concept A: a 300 mm GI spike, hand-driven, cheapest option. Listed here rather than in DIMENSIONS so no renderer adopts it, even though 300 mm appears in the table.',
    why: 'Not adopted by the source doc. J6 recommends Concept B + J4 + J5, and J1 pull-out in saturated clay is explicitly unquantified. It is recorded rather than used, and the 300 mm figure also collides numerically with B7 anchorInsertionDepth, which is a different quantity.',
  },
  crossFootConceptC: {
    note: 'J3, Concept C: cross-foot or base plate, needs concrete or a heavy foot.',
    why: 'OPEN and not adopted. The table notes a flooded paddy favours not using a concrete foot, which is consistent with J6 avoiding a base plate.',
  },

  // ---- K. Human interface --------------------------------------------------
  gripDiameter: {
    note: 'K1. A 32 mm tube is already a usable grip; wet and muddy hands.',
    why: 'OPEN. Candidate 25/30/35 mm is not adopted. This is one of the reasons the whole K group is flagged as the weakest in the master table.',
  },
  carryingHandle: {
    note: 'K5. Handle integrated at the collar, M4, 30 mm finger access.',
    why: 'OPEN. The table gives no dimension, only the statement that it is integrated at the collar.',
  },
  statusIndicator: {
    note: 'K6. One bicolour LED plus a buzz, visible in sun. Arable uses one-button green/yellow deploy feedback.',
    why: 'OPEN. No geometry given; this is a function row, not a dimension row.',
  },
  buildHeightTarget: {
    note: 'K8. Comfortable stoop-work height in mud, during assembly.',
    why: 'OPEN. The table shows a candidate of 0.6 m marked [PROTOTYPE ASSUMPTION] on an OPEN row, so 0.6 m is NOT adopted.',
  },

  // ---- L. Agricultural interface -------------------------------------------
  minClearanceFromRicePlants: {
    note: 'L1. The node must not shade or touch the crop.',
    why: 'OPEN. The table shows 100 mm marked [ENGINEERING RANGE] on an OPEN row, so 100 mm is NOT adopted. N5 links environmental clearance back to this row.',
  },
  distanceFromCropRow: {
    note: 'L2. On the bund, not in the planting zone.',
    why: 'OPEN. Candidate at least 300 mm is not adopted.',
  },
  sensorHeadWidthVsRowSpacing: {
    note: 'L3. An 80 mm head against a typical 200 mm row must fit between rows without a transplanter strike.',
    why: 'OPEN. Both numbers here depend on D10 and on a row-spacing survey we have not done, so neither 80 mm nor 200 mm is adopted.',
  },
  machineryClearance: {
    note: 'L4. Harvester or tiller passes.',
    why: 'OPEN. Candidate 500 mm from the bund centre is not adopted.',
  },
  storageFootprintBetweenSeasons: {
    note: 'L6. Storage footprint equals A1 times A6.',
    why: 'OPEN. Both A1 (collapsed length) and A6 (transport width) are OPEN, so the product is uncomputable.',
  },

  // ---- M. Manufacturing dimensions -----------------------------------------
  minWallThickness3dPrint: {
    note: 'M1. PETG or POM on FDM.',
    why: 'OPEN. Candidate 1.2 mm is not adopted.',
  },
  minFeatureThickness: {
    note: 'M2. Minimum printable feature.',
    why: 'OPEN. The table gives 1.0 mm with no basis tag at all, so it is not adopted.',
  },
  holeTolerancePrinted: {
    note: 'M3. Printed-hole tolerance.',
    why: 'OPEN. The table gives +/-0.2 mm with no basis tag, so it is not adopted. Note that the 0.2 mm used for cut GI/Al tube stock is a different tolerance (B1, B3, B4).',
  },
  pressFitSnapClearance: {
    note: 'M4. Press-fit or snap clearance for printed parts.',
    why: 'OPEN. The table gives 0.2 mm with no basis tag, so it is not adopted.',
  },
  machiningAllowance: {
    note: 'M7. Allowance for the later CNC route.',
    why: 'OPEN. The table gives 0.5 mm with no basis tag, so it is not adopted.',
  },

  // ---- N. Environmental ----------------------------------------------------
  environmentalClearance: {
    note: 'N5. Clearance from ground, water, mud and canopy.',
    why: 'OPEN. The row only cross-references L1, L7 and D4; L1 and L7 are themselves OPEN, so this cannot be closed by pointer alone.',
  },

  // ---- O. Maintenance ------------------------------------------------------
  connectorCleaningAccess: {
    note: 'O5. Cleaning connectors without opening the box; cross-references E7.',
    why: 'OPEN, and doubly blocked because E7 (SMA clearance) is also OPEN.',
  },

  // ---- P. Analysis dimensions ----------------------------------------------
  bucklingOfExtendedSections: {
    note: 'P4. Euler buckling check per section of the extended inner tubes.',
    why: 'OPEN, marked NOT STARTED. This is the most consequential of the four missing P analyses: it is the one that could overturn the conclusion that the mast will not fail structurally.',
  },
  centreOfGravity: {
    note: 'P5. Six states: empty, assembled, deployed, collapsed, full battery, wet head.',
    why: 'OPEN, marked NOT STARTED. solarCentreOfGravityOffset (I5) is the panel offset only and must not be read as a whole-instrument CG.',
  },
  tippingMoment: {
    note: 'P6. Tipping moment of the deployed assembly.',
    why: 'OPEN, marked NOT STARTED, and blocked on P5 and P7.',
  },
  anchorReaction: {
    note: 'P7. Reaction at the anchor.',
    why: 'OPEN, marked NOT STARTED and needs site soil (open issue U-07), which is the same blocker as B11 pull-out resistance.',
  },
  mastNaturalFrequency: {
    note: 'P8. Natural frequency of the deployed mast.',
    why: 'OPEN, marked NOT STARTED. Relevant to buffeting and to whether a 2 m mast plus a panel is a resonant whip in monsoon wind.',
  },

  // ---- Q. Installation -----------------------------------------------------
  ultrasonicAlignmentTolerance: {
    note: 'Q3. +/-3 deg. A 60 deg beam tolerates misalignment, which is one argument for the wide-beam part inside a well.',
    why: 'OPEN. Candidate +/-3 deg is not adopted. Do not apply it: the installed mast is held to verticalityTolerance (+/-2 deg, Q2).',
  },
  gpsLocationTolerance: {
    note: 'Q5. Zone identity matters more than exact position.',
    why: 'OPEN. Candidate +/-3 m is not adopted, on an OPEN row.',
  },

  // ---- Source inconsistency found while transcribing ------------------------
  datumChain20cmStep: {
    note: 'The frozen L7 datum chain reads solar, electronics, WATERLINE, water sensor, soil surface, 10 cm probe, 20 cm, 30 cm probe, anchor. The 8-item DATUM_CHAIN exported above follows the chain as specified for this module and omits the 20 cm step, because D8 places the temperature probe at 150 mm, not 200 mm.',
    why: 'UNRESOLVED CONFLICT between two frozen/sourced rows (L7 vs D8), not a missing number. Either L7 names a step that has no probe, or D8 is the wrong depth. Raise it against the master table; do not silently pick one.',
  },
};

// id -> { name, color, roughness, metalness, note }
// COLOUR, ROUGHNESS AND METALNESS ARE RENDER PARAMETERS, NOT SOURCE DATA. The
// dimension master table specifies no PBR values, so these are conventional
// approximations chosen for legibility and are flagged as unsourced in every
// note. Only the material names and their service conditions come from the docs.
export const MATERIALS = {
  gi: {
    name: 'Galvanised iron (GI) Class B', color: '#b0b6bb', roughness: 0.45, metalness: 1.0,
    note: 'Sections B1 (32 mm) and the anchor B7. DD-15 specifies HDG at 85 um or more, verified with a magnetic gauge, because measured layers came in 25 % under spec. Zinc corrosion in waterlogged anaerobic soil runs 10-20 um/yr once the zinc is gone, which is why the waterline sleeve J5 exists. Render values unsourced.',
  },
  al6063: {
    name: 'Aluminium 6063 (anodised)', color: '#c9ced3', roughness: 0.35, metalness: 1.0,
    note: 'Sections B3 and B4 (25 mm and 20 mm). Chosen over GI because GI-on-GI gallics and binds after about 30 wet cycles. Galvanic pair against GI, so nylon isolation is mandatory (DD-16). Render values unsourced.',
  },
  ss304: {
    name: 'Stainless steel 304', color: '#c8ccd0', roughness: 0.25, metalness: 1.0,
    note: 'Lock bolt C5, anti-collapse split pin C7, clamp band C4, enclosure fastener F4, I-bolts. DD-16: never stainless fasteners directly into galvanised steel in a wet electrolyte. Render values unsourced.',
  },
  ss316l: {
    name: 'Stainless steel 316L', color: '#c5cacf', roughness: 0.28, metalness: 1.0,
    note: 'One of the two options for the protective cage D11, which keeps silt off the sensor. Its dimensions are NOT STARTED. Render values unsourced.',
  },
  hdpe: {
    name: 'HDPE, 40 mm class', color: '#e8eae4', roughness: 0.75, metalness: 0.0,
    note: 'Stilling well D14 (100 mm dia, 1200 mm tall) and the waterline sleeve J5 (500 mm, sealed at the top). Rs 53/m. Silt, algae and mosquito larvae exposure. Render values unsourced.',
  },
  pvc: {
    name: 'PVC', color: '#e6e8ea', roughness: 0.6, metalness: 0.0,
    note: 'Sleeve option in J5 and the printed PVC staff/reference gauge D16. UV and mud exposure. Render values unsourced.',
  },
  absWhite: {
    name: 'ABS IP67, white (catalogue enclosure)', color: '#f2f2f0', roughness: 0.55, metalness: 0.0,
    note: 'E1, 180 x 200 x 140 mm, Rs 185-620. Solar absorptance 0.14 (N3) against grey 0.75 and black 0.97, which is the reason DD-05 freezes the enclosure white. White PC yellows, which is a known long-term risk. Render values unsourced.',
  },
  absGrey: {
    name: 'ABS IP67, grey (alternative)', color: '#9aa0a4', roughness: 0.55, metalness: 0.0,
    note: 'Solar absorptance 0.75 (N3). Rejected by DD-05 on thermal grounds. Render values unsourced.',
  },
  absBlack: {
    name: 'ABS, black (rejected option)', color: '#2b2e31', roughness: 0.5, metalness: 0.0,
    note: 'Solar absorptance 0.97 (N3) -- the failure case DD-05 exists to avoid. Kept in the palette so the contrast is visible in the 3D view. Render values unsourced.',
  },
  pom: {
    name: 'POM (acetal)', color: '#e2e0d8', roughness: 0.4, metalness: 0.0,
    note: 'Lock collar C3, lock button K2, sensor head D10, and 3D-printed collars and bushes (M8). Render values unsourced.',
  },
  petg: {
    name: 'PETG (FDM printed)', color: '#dfe3e6', roughness: 0.75, metalness: 0.0,
    note: 'Manufacturing option alongside POM (M1, M8). Minimum wall and feature thicknesses are NOT STARTED. Render values unsourced.',
  },
  nylonPa66: {
    name: 'PA66 nylon (gland / galvanic isolation)', color: '#2f3336', roughness: 0.5, metalness: 0.0,
    note: 'M16 IP67 cable gland F6, and every nylon isolation piece that keeps stainless out of galvanised steel (DD-16). Render values unsourced.',
  },
  silicone: {
    name: 'Silicone, 70 shore A', color: '#e8d9c8', roughness: 0.8, metalness: 0.0,
    note: 'Continuous lid O-ring F1. Compression set and UV exposure. Groove depth and width are NOT STARTED (F2). Render values unsourced.',
  },
  ptfe: {
    name: 'ePTFE / PTFE (breather vent membrane)', color: '#f5f5f2', roughness: 0.85, metalness: 0.0,
    note: 'The single round top-mounted IP67 vent of F8 / DD-06. Membrane area is NOT STARTED (F9). If it is not a genuine Gore part, say so explicitly. Render values unsourced.',
  },
  brass: {
    name: 'Brass heat-set insert, M3', color: '#b08d57', roughness: 0.4, metalness: 1.0,
    note: 'E1 enclosure inserts, F4 lid fastener, M5 bore 2.9-3.1 mm. Rs 2.30-3.00 each. Brass is chosen because it will not gall into the plastic. Render values unsourced.',
  },
  fr4: {
    name: 'FR4 PCB with conformal coating', color: '#1f6b3a', roughness: 0.5, metalness: 0.0,
    note: 'E3 board, conformally coated and never potted (DD-07) so it stays re-solderable. Board dimensions are NOT STARTED. Lift out on 4 standoffs, 5 min (O3). Render values unsourced.',
  },
  polySolar: {
    name: 'Polycrystalline solar laminate', color: '#12203a', roughness: 0.15, metalness: 0.0,
    note: 'I1 panel, 260 x 170 x 18 mm, from the supplied blueprint. 10 W nominal but with Voc 7.2-8.4 V, which exceeds the TP4056 absolute maximum, hence the series Schottky plus 5.1 V TVS clamp (corrections 1.4). Render values unsourced.',
  },
  coax: {
    name: 'Tinned copper coaxial cable', color: '#c08a4a', roughness: 0.3, metalness: 1.0,
    note: 'Antenna feed from the SMA bulkhead E7/H1. Coax OD and minimum bend radius are both NOT STARTED (H5, G9). Render values unsourced.',
  },
  epoxyProbe: {
    name: 'Epoxy-sealed capacitive probe housing', color: '#dcd6c8', roughness: 0.7, metalness: 0.0,
    note: 'Soil probes D6 (100 mm) and D7 (300 mm), screw-in cartridges, replaced without glue in about 60 s (DD-01). DS18B20 temperature probe D8 at 150 mm uses a similar housing. Render values unsourced.',
  },
};
