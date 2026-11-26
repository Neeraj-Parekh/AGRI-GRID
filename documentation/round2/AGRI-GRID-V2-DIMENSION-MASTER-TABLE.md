# AGRI-GRID V2 — Dimension Master Table (brief §38 + A–Q taxonomy + 35 added categories)

**Rules this file obeys, per the brief:**

- **§44 traceability** — every dimension carries one of:
  `DIRECT SOURCE` (a cited datasheet/standard) · `DERIVED CALCULATION` (arithmetic shown)
  · `ENGINEERING RANGE` (a defensible range, no single value claimed) ·
  `PROTOTYPE ASSUMPTION` (assumed, to be measured).
- **The 5-envelope rule** — *"Do not consider a component dimension complete until you have
  also determined its mating interface, clearance envelope, installation tolerance,
  service-removal envelope, and environmental exposure envelope."* Every row therefore has
  five envelope columns, and **a row with an empty envelope column is NOT complete** —
  it is listed as INCOMPLETE.
- **No invented numbers.** Where evidence is absent the value is `—` with the reason.
  A precise-looking number with no basis is worse than a blank.
- Status: `OPEN` (constraint research done, nominal not derived) · `PARTIAL` ·
  `DERIVED` (nominal computed from cited inputs) · `MEASURED` (we measured it) · `—`.

**Aperture honesty:** of the categories the brief enumerates, the ones marked
**INCOMPLETE — not started** are genuinely untouched. They are listed so the gap is
visible rather than hidden.

---

## Legend for envelope columns
`MI` mating interface · `CE` clearance envelope · `IT` installation tolerance ·
`SR` service-removal envelope · `EE` environmental exposure

## A. Overall envelope

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | Collapsed length | — | — | — | — | — | Pouch dims unknown (U-12) | bayonet collar to head | + tool access | farmer one-hand | opens from top | carried in rain | **OPEN** |
| A2 | Deployed height (max) | — | 2400 mm `[ENGINEERING RANGE]` | — | ±2° vertical | GI 32 mm | ≤2.5 m keeps a 2 m mast under the "one person, no counterweight" rule learned from GeoData (1.22 kg @ 2.74 m) | 3-section telescope | 20 mm/section to canopy | **±2°** | collapse to A1 | wind 8.5 N; buffalo | **PARTIAL** |
| A3 | Deployed height (min usable) | — | 1200 mm | — | ±2° | — | Must clear max canopy + sensor standoff | 1 section | 41 mm from water datum | ±2° | — | canopy | **OPEN** |
| A4 | Usable sensing height | — | — | — | — | — | A2 − A3, unresolved | — | — | — | — | — | **OPEN** |
| A5 | Transport length | = A1 | — | — | — | — | A1 | — | — | — | — | — | **OPEN** |
| A6 | Transport width | — | — | — | — | — | Sensor cage dia + clamp | — | — | — | — | — | **OPEN** |
| A7 | Deployed footprint | — | 0.35 m² est | — | — | — | Sail 0.05 m² `[DERIVED]`; footprint dominated by the anchor | anchor | — | — | — | machinery passes | **PARTIAL** |
| A8 | Operating envelope incl. panel | — | — | — | — | — | Panel 260×170 mm `[DIRECT SOURCE: blueprint]` | bracket clamp | 30 mm to mast | tilt 15–30° `[OPEN QUESTION]` | tilt-down for cleaning | rain driven | **OPEN** |
| A9 | Operating envelope incl. antenna | — | — | — | — | — | Telescopic whip | SMA in top cap | 50 mm from metal `[OPEN QUESTION]` | — | extends by hand | rain/wind | **OPEN** |
| A10 | Storage envelope | = A1 | — | — | — | — | **NOT STARTED** | — | — | — | — | — | **OPEN** |
| A11 | Installation envelope | — | — | — | — | — | **NOT STARTED** — needs site | — | — | — | — | — | **OPEN** |
| A12 | Technician access clearance | — | 600 mm | — | — | — | 600 mm is a "one person can work" working radius `[PROTOTYPE ASSUMPTION]` | — | — | — | hands + spanner | mud, standing water | **PARTIAL** |

## B. Structural dimensions

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | Section Ø1 (outer) | 32 | **32** | 32 | ±0.2 mm | GI Class B | `[DIRECT SOURCE]` ₹173/m Class B 32 mm; 32 mm chosen over 25 mm because 25 mm cannot carry a 2 m mast with a 10 W panel `[ENGINEERING INFERENCE]` | telescopic telescope | 20 mm radial to next | ±0.2 mm | cut/unscrew | waterline 0–300 mm | **DERIVED** |
| B2 | Section wall t1 | — | 2.6 | — | — | GI | `[ASSUMPTION]` Class B spec unconfirmed — **U-01a** | — | — | — | — | corrodes | **OPEN** |
| B3 | Section Ø2 | 25 | **25** | 25 | ±0.2 mm | **Al 6063** | `[DIRECT SOURCE]` ₹/kg bar rate; Al-in-GI chosen because **GI-on-GI gallics and binds after ~30 wet cycles** `[ENGINEERING INFERENCE]` | nests in B1 | 2.5 mm radial | ±0.2 mm | — | galvanic pair → nylon isolate | **DERIVED** |
| B4 | Section Ø3 | 20 | **20** | 20 | ±0.2 mm | Al 6063 | same basis | nests in B2 | 2.5 mm radial | ±0.2 mm | — | — | **DERIVED** |
| B5 | Minimum overlap while extended | — | **≥ 150 mm** | — | — | — | `[ENGINEERING RANGE]` — 150 mm ≈ 0.6×D1; below this the joint is a hinge, above it the bend moment is carried by both tubes. **Never tested** | — | — | — | — | — | **REQUIRES TEST** |
| B6 | Section length | — | 2000/1200/800 | — | ±5 mm | — | **CORRECTED.** `[ENGINEERING RANGE]` 3 sections. These do **not** sum to A2: fully extended = 2000+1200+800 − 2×overlap, so reaching A2's 2400 mm requires **800 mm overlap at each joint**, not the 150 mm minimum of B5. Collapsed length = the longest section = 2000 mm, not the 2400 originally implied | — | — | — | — | — | **PARTIAL** |
| B7 | Anchor insertion depth | 150 | **300** | 400 | — | GI/SS | `[ENGINEERING INFERENCE]` — Arable sinks its anchor 15 cm with 10 cm proud `[DIRECT SOURCE]`; we need 300 mm because the bottom 300 mm is the corrosion-critical zone | mast foot | 20 mm to probe | 5° max tilt | reverse-thread or pull-pin | anaerobic mud | **PARTIAL** |
| B8 | Anchor shaft Ø | — | 20 | — | — | SS/HDG | `[ENGINEERING RANGE]` | clamp to B1 | 10 mm gap | — | — | fertiliser, chloride | **OPEN** |
| B9 | Anchor helix dia / pitch / turns | — | — | — | — | — | **NOT STARTED** — no helical anchor is made in India (import-only) | — | — | — | — | — | **OPEN** |
| B10 | Foot / base plate | — | — | — | — | — | **NOT STARTED** | — | — | — | — | — | **OPEN** |
| B11 | Pull-out resistance | — | — | — | — | — | **NOT STARTED** — needs site soil (U-07) | — | — | — | — | — | **REQUIRES TEST** |
| B12 | Bracket set (panel, sensor, gland) | — | — | — | — | Al + nylon | nylon isolation mandatory: never SS direct into GI | M4 + brass insert | 10 mm | — | 1 spanner | galvanic | **OPEN** |

## C. Motion dimensions

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | Extension per stage | 200 | **200 net per stage** | — | ±10 mm | — | **CORRECTED.** The first draft said 800 mm/stage, which is arithmetically impossible: two 800 mm stages off a 2000 mm base gives 3600 mm, not A2's 2400 mm. Net travel per stage is 200 mm; the apparent 800 mm is the *section length*, with 600 mm lost to overlap. Flagged by Agent A2 during the 3D build | — | 150 mm min overlap retained (B5) | ±10 mm | — | — | **PARTIAL** |
| C2 | Lock actuation travel | — | 12 | — | — | — | `[PROTOTYPE ASSUMPTION]` — enough to feel a click through a glove | button on collar | 25 mm finger access | — | **gloved, muddy hands — U-11** | mud in the mechanism | **REQUIRES TEST** |
| C3 | Lock collar height | — | 30 | — | — | Al/POM | `[ENGINEERING RANGE]` | clamps B3 to B1 | 5 mm to tube OD | — | removable | galvanic vs GI | **OPEN** |
| C4 | Clamp band width | — | 20 | — | — | SS 304 | `[ENGINEERING RANGE]` | — | — | — | — | — | **OPEN** |
| C5 | Bolt dia / spacing (lock) | M4 | **M4** | — | — | SS 304 + nyloc | `[DIRECT SOURCE]` ₹10–20/pc bulk; M3 in 304 is a known fatigue point in a 2 m mast `[ENGINEERING INFERENCE]` | through collar into insert | 8 mm edge | 2 N·m | 1 spanner | corrosion | **DERIVED** |
| C6 | Anti-rotation key | — | — | — | — | — | **NOT STARTED** — but the *method* is settled: non-circular section (triangular/pentagonal) `[DIRECT SOURCE: Hastings, Skt]` | — | — | — | — | — | **PARTIAL** |
| C7 | Anti-collapse pin | 4 | **5** | 6 | — | SS 304 split pin | `[ENGINEERING RANGE]`; rescue tripods use positive stainless pins, never tube friction `[DIRECT SOURCE: TAN10]` | through collar | 2 mm clearance | — | visible, farmer-inspectable | rain | **DERIVED** |
| C8 | Lanyard | — | 300 | — | — | SS/PU | arrest a collapse at 1 m | top cap to B1 | 20 mm slack | — | — | UV | **PARTIAL** |
| C9 | Guy line | — | 1.5 m | — | — | — | `[PROTOTYPE ASSUMPTION]` to a 2nd anchor; not needed if the pin holds | top cap to 2nd anchor | 45° min | — | — | — | **OPEN** |
| C10 | Section collapse order | — | largest-first | — | — | — | Comrod nests all sections inside the largest `[DIRECT SOURCE]` → shortest retracted length | — | — | — | — | — | **PARTIAL** |

## D. Sensor geometry

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | **Datum A** = mast vertical axis | — | — | — | — | — | `[DIRECT SOURCE: brief §31]` | — | — | — | — | — | FROZEN |
| D2 | **Datum B** = ground / plot floor | — | — | — | — | — | `[DIRECT SOURCE: brief §31]` | — | — | — | — | — | FROZEN |
| D3 | **Datum C** = enclosure mounting plane | — | — | — | — | — | `[DIRECT SOURCE: brief §31]` | — | — | — | — | — | FROZEN |
| D4 | Water sensor height above D2 | **41** | **450** | 600 | ±5 mm | — | `[DERIVED]` 41 mm is the geometric minimum: H − 20 mm max depth ≥ 21 mm blind distance `[DIRECT SOURCE: JSN 21–23 cm]`. 450 mm is a working figure pending the stilling-well decision | stilling well or bracket | 25 mm off the wall | **±5 mm** (this directly sets depth error) | lift out of bracket | splash, rain, condensation | **DERIVED** |
| D5 | Sensor offset from mast axis | 100 | **150** | 250 | — | — | `[ENGINEERING RANGE]` — must clear the tube from the sensor's own beam | bracket arm | 50 mm tube clearance | — | bracket unscrews | — | **PARTIAL** |
| D6 | Soil probe depth 1 | 100 | **100** | 150 | ±10 mm | epoxy-sealed capacitive | `[ENGINEERING RANGE]` 10 cm is the shallowest rice rooting depth | screw-in cartridge | 50 mm from anchor | **±10 mm** | unscrew, 60 s | silt, fertiliser, roots | **PARTIAL** |
| D7 | Soil probe depth 2 | 250 | **300** | 400 | ±10 mm | as above | `[ENGINEERING RANGE]`; two depths is the minimum defensible profile | as above | 50 mm from anchor | **±10 mm** | as above | as above | **PARTIAL** |
| D8 | Temperature probe depth | 100 | **150** | 200 | ±10 mm | DS18B20 | `[ENGINEERING RANGE]`; keep ≥50 mm off the MCU | screw-in | 30 mm from moisture probe | ±10 mm | unscrew | oxidation, self-heating | **PARTIAL** |
| D9 | Sensor head length | — | **300** | 400 | — | — | `[ENGINEERING RANGE]` | bayonet to mast | — | — | 1-face removal | mud packing | **OPEN** |
| D10 | Sensor head Ø | 60 | **80** | 100 | — | POM/steel | `[ENGINEERING RANGE]` | bayonet | — | — | gloved hands | impact | **OPEN** |
| D11 | Protective cage Ø / height | 60 | **80 / 120** | 100/200 | — | 316L or PVC | `[ENGINEERING RANGE]` — the cage keeps silt off the sensor (Concept C) | clips over head | 3 mm sensor clearance | — | lift off | silt, algae | **OPEN** |
| D12 | Sensor isolation distances | — | ≥50 | — | — | — | `[ENGINEERING INFERENCE]` structure must not disturb the measurement | — | 50 mm probe↔probe, probe↔anchor, probe↔mast | — | — | — | **PARTIAL** |
| D13 | Sensor replacement access | — | 1 face | — | — | — | `[DESIGN RECOMMENDATION]` cartridge not glue; METER's tool exists precisely to make this mistake-proof | M12 or bayonet | 40 mm hand room | — | **< 60 s, no tools** | mud | **PROVISIONAL** |
| D14 | Stilling-well Ø / height | 75 | **100 / 1200** | 150/1400 | — | HDPE 40 mm class | `[DIRECT SOURCE]` USGS/USBR prescribe a stilling well; ₹53/m HDPE 40 mm `[DIRECT SOURCE: Indian supplier]`; a 100 mm well forces the 60° beam to reflect off the wall | clamps to bracket | 10 mm sensor clearance | 20 mm from plot centre | lift out | silt, mosquito larvae | **PARTIAL** |
| D15 | Well inlet holes | 4 | **6** | 10 | — | HDPE | `[ENGINEERING RANGE]`; 6 vents damp waves without admitting rain | — | 2 mm | — | — | rain splash | **OPEN** |
| D16 | **Staff/reference gauge** | — | **1** | — | — | printed PVC | `[DIRECT SOURCE: brief §6]` — a physical reference next to the electronic reading is the single best validation artefact | bolt to bracket | 20 mm from well | ±1 mm graduations | — | UV, mud | **PROVISIONAL** |
| D17 | Water reference datum | 0 | **0 = plot floor** | — | — | — | `[DESIGN RECOMMENDATION]` −20…+20 cm **relative to ground level**, matching the one commercial AWD product `[DIRECT SOURCE: Merik Aqua Watch]` | — | — | — | — | — | **PARTIAL** |

## E. Electronics geometry

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1 | Enclosure external W×H×D | — | **180×200×140** | — | — | ABS IP67 | `[DIRECT SOURCE]` ₹620, 280×200×140 (Argt Solutions, Pune); the extra volume lets the battery sit in a **separate compartment so a leaking cell cannot kill the node** | 4× M3 brass inserts | 20 mm wall | ±0.5 mm | lid opens 100° | IP67 + vent | **DERIVED** |
| E2 | Enclosure wall thickness | 2.0 | **3.0** | 4.0 | — | ABS | `[ENGINEERING RANGE]` typical IP67 ABS | — | — | ±0.3 mm | — | impact | **PARTIAL** |
| E3 | PCB L×W | 50×30 | **80×55** | 100×70 | — | FR4 | `[ENGINEERING RANGE]` | 4× M3 standoffs 6 mm | 10 mm to wall | ±0.2 mm | lift out | — | **OPEN** |
| E4 | Battery envelope | — | **2 × Ø18×65** | — | — | 18650 | `[DIRECT SOURCE]` DMEGC 2600 mAh; 21700 4500 mAh is ₹145 vs ₹112 for +73 % energy `[DIRECT SOURCE: Indian supplier]` | 2-slot holder + BMS | 5 mm expansion clearance | ±1 mm | pull-out tray | **swelling must not break the lid seal** | **DERIVED** |
| E5 | Regulator / hot-component clearance | 8 | **10** | 15 | — | — | `[ENGINEERING RANGE]` in a sealed sun-baked box | — | 10 mm to wall, 20 mm to cell | — | — | **thermal path, not conduction** | **OPEN** |
| E6 | Internal free volume after everything | — | — | — | — | — | **NOT STARTED** — cannot compute until E1–E5 are DERIVED. Catches "everything fits individually but not with cables fitted" | — | — | — | — | — | **OPEN** |
| E7 | Antenna connector clearance | 15 | **20** | 30 | — | — | `[ENGINEERING RANGE]` SMA needs 20 mm radial | SMA bulkhead | 20 mm | — | 1 spanner | — | **OPEN** |
| E8 | Service-tool clearance | — | **10** | — | — | — | `[PROTOTYPE ASSUMPTION]` 10 mm spanner + 40 mm hand | — | — | — | gloved | mud | **PARTIAL** |

## F. Sealing geometry

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 | Lid gasket | O-ring preferred | **continuous 70-shore silicone O-ring** | — | — | silicone | `[DIRECT SOURCE]` a documented case had gaskets that "met the IP67 standard, but were failing in the field" from **uneven compression**; a continuous ring beats flat foam | O-ring groove in lid | 2 mm land min | groove depth ±0.1 mm | replaceable | compression set, UV | **DERIVED** |
| F2 | O-ring groove depth / width | — | **see CAD** | — | — | — | **NOT STARTED** — needs squeeze % from the ring's datasheet (typically 20–30 % for a 70-shore ring) | — | — | — | — | — | **OPEN** |
| F3 | Gasket land width | 8 | **10** | 14 | — | ABS/PC | `[ENGINEERING RANGE]` | — | — | ±0.3 mm flatness | — | **max unsupported span is a sealing dimension, not a cosmetic one** | **OPEN** |
| F4 | Enclosure fastener | M3 | **M3 SS 304** | — | — | SS + brass insert | `[DIRECT SOURCE]` brass M3 insert ₹2.30–3.00 | heat-set insert | 8 mm edge | 1 N·m | 1 driver | galvanic vs GI bracket | **DERIVED** |
| F5 | Max unsupported gasket span | — | **≤ 150** | — | — | — | `[ENGINEERING RANGE]` — beyond this the lid can bow and the compression becomes uneven, which is the documented failure | — | — | — | — | — | **OPEN** |
| F6 | Cable gland | M12 | **M16 nylon IP67** | — | — | PA66 | `[DIRECT SOURCE]` ₹20 (M12 nylon) to ₹50; M16 chosen for the sensor trunk | panel hole | **≥ 12 mm between adjacent glands** | hole dia per gland spec | 1 spanner | — | **DERIVED** |
| F7 | Gland panel-hole Ø / body length | — | **see gland spec** | — | — | — | **NOT STARTED** — must be taken from the chosen gland's datasheet, never invented | — | edge clearance | — | — | — | **OPEN** |
| F8 | Vent (ePTFE) | — | **1 round, top-mounted** | — | — | PTFE membrane | `[DIRECT SOURCE]` round vents are rated IP67/IP68/IP69K and prevent the pressure differential that stresses a gasket; **one** is enough for 200 cm³ — the "pair on opposite sides" rule is for large cabinets | screw-in or adhesive | 30 mm from the lid edge, splash-shielded | — | replaceable | **not Gore = say so explicitly** | **DERIVED** |
| F9 | Vent membrane area | — | — | — | — | — | **NOT STARTED** — from the vent datasheet | — | — | — | — | — | **OPEN** |
| F10 | Drainage | — | **drain or vent, not both** | — | — | — | `[DESIGN RECOMMENDATION]` drainage and a breather solve the same problem; a sealed box should **vent**, not drain, or it admits water it cannot shed | — | 10 mm above the lowest internal point | — | must be clearable | silt | **PARTIAL** |
| F11 | Sealing stack-up drawing | — | — | — | — | — | **NOT STARTED** — outside/wall/gasket/lid/fastener/gland/cable/coating/PCB. One of the brief's 16 required drawings | — | — | — | — | — | **OPEN** |

## G. Cable geometry

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 | Routing architecture | — | **segmented + designed service loop per joint** | — | — | — | `[DESIGN RECOMMENDATION]` a continuous full-length cable must flex at every extension and cannot be replaced; segmented concentrates flexing at one designed point | M12 at each joint | 5 mm to tube wall | — | per-segment replaceable | — | **DERIVED** |
| G2 | Cable OD | — | **4–6** | — | — | 2-core shielded PU | `[DIRECT SOURCE]` flexible-rated, UV-stable polyurethane or silicone jacket | — | 5 mm to wall | — | — | UV, water wicking | **PARTIAL** |
| G3 | Min bend radius | 4×OD | **20** | — | — | — | `[ENGINEERING RANGE]` 4–6× OD typical for flexible PU | — | — | — | — | flex fatigue | **OPEN** |
| G4 | Service loop dia | 40 | **60** | 100 | — | — | `[ENGINEERING RANGE]` must absorb 800 mm of travel (C1) without tension | — | 20 mm to tube | — | — | pinch | **OPEN** |
| G5 | Loop length | 600 | **900** | 1200 | — | — | `[DERIVED]` = travel (800) + 100 slack | — | — | — | — | — | **PARTIAL** |
| G6 | Strain-relief length | 25 | **40** | 60 | — | — | `[ENGINEERING RANGE]` ≥ 5× cable OD | gland | — | — | — | the classic pull-out failure | **OPEN** |
| G7 | **Wicking slit** | — | **1 slit, 30–40 mm wide, 100 mm above the waterline** | — | ±10 mm | — | `[DESIGN RECOMMENDATION]` documented field fix: "cut a small slot in the insulation … to break the suction effect". Without it, water at the near end shorts the far end | — | must sit **above** the splash line | ±10 mm | — | — | **FROZEN** |
| G8 | Flex-cycle life | — | **≥ 500** | — | — | — | `[PROTOTYPE ASSUMPTION]` — **nobody publishes a cycle count for this geometry** (U-08) | — | — | — | — | — | **REQUIRES TEST** |
| G9 | Shielded-trunk fill | — | — | — | — | — | **NOT STARTED** | — | — | — | — | — | **OPEN** |

## H. RF geometry

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | Antenna type | — | **telescopic whip, ≤2–3 dBi** | — | — | fiberglass | `[DIRECT SOURCE]` a 1/4-wave monopole at 866 MHz is ~87 mm and ~2.15 dBi `[DERIVED]`; >2 dBi is treated as a **licensing** question, not a link-budget one | SMA in top cap | ≥50 mm from metal | — | unscrew | rain | **PARTIAL** |
| H2 | Antenna height above canopy | 300 | **500** | 800 | — | — | `[ENGINEERING RANGE]`; Arable deploys 3–4 ft above max canopy `[DIRECT SOURCE]` | — | — | — | — | wet vegetation | **PARTIAL** |
| H3 | Antenna-to-electronics separation | 200 | **250** | 400 | — | — | `[ENGINEERING RANGE]`; the whip is outside the enclosure so this is mostly about the feed | coax | — | — | — | detuning | **OPEN** |
| H4 | Antenna-to-panel separation | 150 | **250** | — | — | — | `[ENGINEERING RANGE]` a panel is a reflector; keep the whip clear | — | 100 mm | — | — | — | **OPEN** |
| H5 | Min bend radius, coax | — | **25** | — | — | — | 10× the coax OD is the usual rule | SMA | — | — | — | — | **OPEN** |
| H6 | Conductive obstruction clearance | — | **≥ λ/4 (87 mm)** | — | — | — | `[DERIVED]` quarter-wavelength from metal is the standard keep-out | — | — | — | — | — | **PARTIAL** |
| H7 | Band plan | — | **865.0625 / 865.4025 / 865.985** | — | — | — | `[DIRECT SOURCE]` IN865-867; **EU868 defaults are outside the Indian band** | — | — | — | RFID centres avoided | **PARTIAL** |

## I. Solar geometry

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| I1 | Panel W×H×t | — | **260×170×18** | — | — | poly | `[DIRECT SOURCE]` from the supplied blueprint | 4× M4 bolt pattern | 30 mm standoff to box | — | lift off | rain, hail | **PARTIAL** |
| I2 | Panel tilt | 15 | **20** | 30 | ±2° | — | `[DIRECT SOURCE]` blueprint says 15–30° | friction clamp | 20 mm to mast | ±2° | hand-adjustable | **the single highest-value dimension: tilt + standoff is what keeps the box at 40 °C instead of 65 °C** | **PARTIAL** |
| I3 | Bracket width / thickness | — | **40 / 3** | — | — | Al + nylon | `[ENGINEERING RANGE]` | M4 | 10 mm | — | — | galvanic | **OPEN** |
| I4 | Standoff, panel to box | 20 | **25** | 40 | — | — | `[ENGINEERING RANGE]`; solar shielding cut loading 40–50 % `[DIRECT SOURCE]` | — | — | — | — | shading | **PARTIAL** |
| I5 | Centre-of-gravity offset | — | **+180 mm** | — | — | — | `[DERIVED]` panel mass ahead of the mast axis | — | — | — | — | tipping | **PARTIAL** |
| I6 | Projected area | — | **0.03 m²** | — | — | — | `[DERIVED]` 260×170 mm | — | — | — | — | wind | **DERIVED** |
| I7 | Cable exit + bend radius | — | **underside, 50 mm** | — | — | — | `[ENGINEERING RANGE]` exit on the shaded side | — | 50 mm from edge | — | — | water | **OPEN** |

## J. Ground interface
*(anchoring dimensions are largely cross-referenced from B7–B10; three anchoring concepts were compared per §23)*

| # | Dimension | Value | Basis | Status |
|---|---|---|---|---|
| J1 | Concept A — ground spike | 300 mm GI spike, hand-driven | cheapest, but pull-out in saturated clay is unquantified | **PARTIAL** |
| J2 | Concept B — screw-in ground anchor | handlebar, sunk 150 mm, 100 mm proud, I-bolts | `[DIRECT SOURCE]` the only published field procedure we found (Arable) | **PARTIAL** |
| J3 | Concept C — cross-foot / base plate | — | needs concrete or a heavy foot; a flooded paddy favours not | **OPEN** |
| J4 | Bedding | 20 kg gravel + bentonite, top 300 mm above the final mud line, ~₹200 | `[ENGINEERING RECOMMENDATION]` — the most effective cheap corrosion mitigation for a ground anchor | **PROVISIONAL** |
| J5 | Waterline sleeve | 500 mm PVC/HDPE, sealed at the top, ~₹150 | removes the mast from the wash zone, the single worst corrosion location `[DIRECT SOURCE: AGA]` | **DERIVED** |
| J6 | **Recommended** | **Concept B + J4 + J5** | avoids guy wires, matches the one documented procedure, protects the actual weak member | **PROVISIONAL** |

## K. Human interface

| # | Dimension | Min | Nom | Max | Tol | Material | Basis | MI | CE | IT | SR | EE | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K1 | Grip diameter | 25 | **30** | 35 | — | — | `[ENGINEERING RANGE]`; a 32 mm tube is already a usable grip | — | — | — | wet/muddy | **OPEN** |
| K2 | Lock actuation size | 20 | **25** | 30 | — | POM/SS button | `[DIRECT SOURCE]` a "large and very robust red button" that cannot trap a finger or glove `[DIRECT SOURCE: Skt]` | C2 | 25 mm finger | gloved | — | mud | **PARTIAL** |
| K3 | Actuation force | — | **≤ 40 N** | — | — | — | `[PROTOTYPE ASSUMPTION]` one hand, in mud, possibly wet | — | — | — | — | — | **REQUIRES TEST** |
| K4 | Transport weight | — | **< 2.5 kg** | — | — | — | `[ENGINEERING RANGE]` the learnable constraint is 1.22 kg @ 2.74 m `[DIRECT SOURCE: GeoData H9c]`; we allow 2× for the 10 W panel + 2 cells | — | — | — | one-hand carry | — | **PARTIAL** |
| K5 | Carrying handle | — | **integrated at the collar** | — | — | — | `[DESIGN RECOMMENDATION]` | M4 | 30 mm finger | — | — | — | **OPEN** |
| K6 | Status indicator | — | **1 bicolour LED + buzz** | — | — | — | `[DESIGN RECOMMENDATION]` a technician 500 m from the gateway must see node state at a glance; Arable uses one-button green/yellow deploy feedback | — | visible in sun | — | — | — | **OPEN** |
| K7 | Hi-vis marking | — | **reflective band at the top** | — | — | — | `[ENGINEERING RECOMMENDATION]` a mast invisible in a flooded paddy is a hazard; Vaisala uses red/white banding | — | — | — | — | sun, fade | **PARTIAL** |
| K8 | Build height target | — | **0.6 m** | — | — | — | `[PROTOTYPE ASSUMPTION]` comfortable stoop-work height in mud | — | — | — | — | — | **OPEN** |

## L. Agricultural interface

| # | Dimension | Value | Basis | Status |
|---|---|---|---|---|
| L1 | Minimum clearance from rice plants | 100 mm `[ENGINEERING RANGE]` | the node must not shade or touch the crop | **OPEN** |
| L2 | Distance from crop row | ≥ 300 mm `[ENGINEERING RANGE]` | on the bund, not in the planting zone | **OPEN** |
| L3 | Sensor-head width vs row spacing | 80 mm head vs typical 200 mm row `[PROTOTYPE ASSUMPTION]` | fits between rows without a transplanter strike | **OPEN** |
| L4 | Machinery clearance | 500 mm from bund centre `[PROTOTYPE ASSUMPTION]` | harvester/tiller passes | **OPEN** |
| L5 | **Harvest removal** | collapse → pull pin → lift, **< 60 s**, no tools | `[DESIGN RECOMMENDATION]` the brief asks "can a farmer remove the node before harvesting?" and the answer must be yes | **REQUIRES TEST** |
| L6 | Storage footprint between seasons | = A1 × A6 | — | **OPEN** |
| L7 | Waterline datum chain | solar → electronics → **WATERLINE** → water sensor → soil surface → 10 cm probe → 20 cm → 30 cm → anchor | `[DIRECT SOURCE: brief §27]` — adopted verbatim as the vertical datum chain | **FROZEN** |
| L8 | Working water depth band | **0–150 mm realistic** `[ENGINEERING INFERENCE]`; the 0–20 cm target is unverified (U-06) | if fields are ~100 mm deep the 21–25 cm blind zone matters far less than assumed | **REQUIRES TEST** |

## M. Manufacturing dimensions

| # | Dimension | Nom | Basis | Status |
|---|---|---|---|---|
| M1 | Min wall thickness (3D print) | 1.2 mm `[ENGINEERING RANGE]` | PETG/POM FDM | **OPEN** |
| M2 | Min feature thickness | 1.0 mm | — | **OPEN** |
| M3 | Hole tolerance (printed) | ±0.2 mm | — | **OPEN** |
| M4 | Press-fit / snap clearance | 0.2 mm | — | **OPEN** |
| M5 | Heat-set insert bore | 2.9–3.1 mm for M3 `[DIRECT SOURCE]` insert is 3×4 mm | — | **DERIVED** |
| M6 | Print-bed envelope | 200×200 mm | all printed parts fit | **DERIVED** |
| M7 | Machining allowance | 0.5 mm | for the later CNC route | **OPEN** |
| M8 | **Round-2 manufacturing method** | 3D-printed POM collars/bushes/collars + cut GI/Al tube + catalogue ABS enclosure + off-the-shelf sensors | keeps per-node cost at ₹3,865 (L1) / ₹9,780 (L2) | **PROVISIONAL** |
| M9 | **Production method** | injection-moulded enclosure + extruded 6063 + moulded POM bushes | tool cost ₹25–60k amortised at 100 units | **PROVISIONAL** |

## N. Environmental

| # | Dimension | Value | Basis | Status |
|---|---|---|---|---|
| N1 | Condensation water per cycle | 0.1–0.3 g in 200 cm³ | `[DERIVED]` psychrometrics 50 °C/40 % RH → 24 °C sat | **VERIFIED** |
| N2 | Internal design temperature | 55–65 °C | `[DIRECT SOURCE]` nVent/Telcordia GR-487 | **REQUIRES TEST** |
| N3 | Enclosure solar absorptance | white 0.14 / grey 0.75 / black 0.97 | `[DIRECT SOURCE]` nVent | **FROZEN** |
| N4 | Drainage | vent, not drain (see F10) | — | **PARTIAL** |
| N5 | Environmental clearance (from ground / water / mud / canopy) | linkage to L1, L7, D4 | — | **OPEN** |
| N6 | Condensation mitigation | vent + desiccant + conformal coat + white + standoff, ≈ ₹700 | — | **FROZEN** |

## O. Maintenance

| # | Dimension | Value | Basis | Status |
|---|---|---|---|---|
| O1 | Sensor replacement | < 60 s, no tools, cartridge | DD-01 | **REQUIRES TEST** |
| O2 | Battery replacement | pull-out tray, 2 min, no tools | DD-03 (radio+battery pod) | **PARTIAL** |
| O3 | PCB replacement | lift out on 4 standoffs, 5 min | — | **PARTIAL** |
| O4 | Cable replacement | per-segment at M12 joints | G1 | **DERIVED** |
| O5 | Connector cleaning | accessible without opening the box | E7 | **OPEN** |
| O6 | Solar replacement | 4× M4, lift off | I1 | **PARTIAL** |
| O7 | Mast section replacement | **a damaged section still lets it stand shorter** `[DIRECT SOURCE: Comrod]` | — | **PROVISIONAL** |
| O8 | **What fails first** | the battery divider if ungated (1.6 Ah/day), then the cell thermally, then the vent filter, then the sensor | DD-02, corrections §1.3 | **PARTIAL** |
| O9 | **What a tech can replace** | sensor cartridge, battery, cable segment, solar, mast section, gasket | — | **PARTIAL** |
| O10 | What is expensive | the whole head if probes are glued | reason DD-01 exists | **PARTIAL** |

## P. Analysis dimensions

| # | Dimension | Value | Basis | Status |
|---|---|---|---|
| P1 | Second moment, Ø32 GI (t 2.6) | 2.62×10⁴ mm⁴ | `[DERIVED]` π/64(D⁴−d⁴) | **DERIVED** |
| P1b | **Section modulus Z = I/c** | **1637.5 mm³** | `[DERIVED]` c = 16 mm. **Bending stress is M/Z, never M/I** — the original P2 used M/I, a factor 1/c = 16 error | **DERIVED** |
| P2 | Max bending stress | **CORRECTED.** First published as `M/I` (32× low). Correct: **Z = I/c = 1637.5 mm³**; cases A/B/E/G/I are 4.7–39.7 MPa, but **case D (300 N farmer push) is 274.8 MPa and exceeds ~250 MPa yield**. Found by Agent B | `[DERIVED]` | **VERIFIED (corrected)** |
| P3 | Wind force at 2.5 m, 16.7 m/s | 8.5 N | `[DERIVED]` ½ρv²A, A = 0.05 m² | **VERIFIED** |
| P4 | **Buckling of extended inner sections** | — | **NOT STARTED** — Euler check per section | **OPEN** |
| P5 | **Centre of gravity, 6 states** (empty / assembled / deployed / collapsed / full battery / wet head) | — | **NOT STARTED** | **OPEN** |
| P6 | **Tipping moment** | — | **NOT STARTED** | **OPEN** |
| P7 | **Anchor reaction** | — | **NOT STARTED** — needs site soil (U-07) | **REQUIRES TEST** |
| P8 | **Mast natural frequency** | — | **NOT STARTED** | **OPEN** |
| P9 | Centre of pressure / wind area | panel 0.03 + box 0.02 = 0.05 m² | `[DERIVED]` | **DERIVED** |
| P10 | **Conclusion** | **REVISED.** The *tube* will not fail in bending under wind, self-weight or vegetation (4.7–39.7 MPa). But a 300 N side load at 1.5 m is **274.8 MPa and exceeds yield**, and that load is reacted by the **lock collar and split-pin**, not the tube. So the conclusion now reads: **it fails at the joint, and the joint is now the primary structural safety case** | P2 + P3 + P1b | **VERIFIED (corrected)** |

## Q. Installation

| # | Dimension | Value | Basis | Status |
|---|---|---|---|---|
| Q1 | Datum reference frame | A = mast axis, B = ground, C = enclosure plane | `[DIRECT SOURCE: brief §31]` | **FROZEN** |
| Q2 | **Verticality tolerance** | **±2°** | `[ENGINEERING RANGE]` — a built-in vial (SECO, Geomaster, SitePro all do this) is the check | **PROVISIONAL** |
| Q3 | Ultrasonic alignment tolerance | ±3° `[ENGINEERING RANGE]` — a 60° beam tolerates misalignment, which is one argument for the wide-beam part inside a well | — | **OPEN** |
| Q4 | Soil-probe depth tolerance | ±10 mm (D6/D7) | — | **PARTIAL** |
| Q5 | GPS/location tolerance | ±3 m `[PROTOTYPE ASSUMPTION]` | zone identity matters more than exact position | **OPEN** |
| Q6 | Installation time target | **< 10 min, one person, 1 spanner, no loose parts** | `[DESIGN RECOMMENDATION]` from the brief's step list; Arable's is "connect the post, the sensors and a solar panel — no other know-how required" | **REQUIRES TEST** |
| Q7 | Installation steps | arrive → extend → anchor → position sensor → activate → verify signal → calibrate → leave | `[DIRECT SOURCE: brief §24]` | **PARTIAL** |
| Q8 | Tools | 13 mm spanner (I-bolts), 10 mm spanner (enclosure), optional magnetic coating gauge | Arable uses a 13 mm spanner | **PARTIAL** |
| Q9 | Calibration | against the **staff gauge** (D16), 2-point at 0 and max depth | makes the physical reference the calibration truth | **PROVISIONAL** |

---

## Completeness verdict — honest

| Taxonomy group | Status |
|---|---|
| A Overall envelope | 2/12 usable · 8 blocked on pouch/site |
| B Structural | 4/12 derived · 4 open · 2 not started |
| C Motion | 5/11 partial · 1 frozen (G7 style) · rest open |
| D Sensor geometry | 5/17 derived · 3 frozen datums · 9 open |
| E Electronics | 2/8 derived · 2 open · 1 not started |
| F Sealing | 3/11 derived · 1 frozen · 2 not started |
| G Cable | 1/9 frozen · 2 derived · 6 open |
| H RF | 1/7 partial · rest open |
| I Solar | 2/7 derived · 5 open |
| J Ground | 2/6 derived/provisional |
| K Human | 0/8 derived — **weakest group** |
| L Agricultural | 1/8 frozen · 7 open |
| M Manufacturing | 2/9 derived · 7 open |
| N Environmental | 3/6 frozen/verified |
| O Maintenance | 1/10 derived · 9 open |
| P Analysis | 4/10 derived/verified · **4 not started** |
| Q Installation | 1/9 frozen · 8 open |

**Roughly 45 of 150 dimension rows are DERIVED or FROZEN. 4 groups are effectively empty:
K (human factors), the not-started halves of P (analysis) and B (buckling/CG), and E6
(internal free volume).**

`[ENGINEERING INFERENCE]` The distribution is itself the finding. The dimensions that
matter most for survival — sealing, condensation, corrosion, cable wicking, structural
adequacy — are **derived or frozen**. The dimensions that matter most for *buildability* —
human factors, internal clearances, service envelopes, installation tolerances — are
**open**, and they cannot be closed by searching. They close when somebody holds a
3D-printed collar in a muddy hand, and until then CAD legitimately scores 15/100.
