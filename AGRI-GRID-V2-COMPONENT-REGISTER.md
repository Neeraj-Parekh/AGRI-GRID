# AGRI-GRID V2 — COMPONENT REGISTER

**Gate:** research baseline R0.1, 16 October 2026.
**Status: NOT RELEASED FOR MANUFACTURE.**

This is Step 1 of the V2 plan — *lock the actual components* — written down. Every
item below is either a real, named part with a documented envelope, or it is
marked as a placeholder so that no substitute geometry in the model can later be
mistaken for a manufacturer's drawing.

It is **not** `mechanical-contract.json`. The contract holds the numbers the
model consumes. This register holds the *candidate basis* those numbers will come
from, including the ones still open. When a component is frozen, its envelope
moves into the contract's `revisions.v2` and stops being a candidate.

Sources: `AGRI_GRID_V2_Component_Spec_and_CAD_Report.docx` (baseline R0.1),
`CAD_Acquisition_and_Modeling_Manifest.md`, `datasheet_download_queue.csv`
(S01–S19), and the V2.1 CAD review pack (renders and status notes only — no
STEP/IGES was supplied with it).

Machine-readable copy: `frontend/public/blender/components-register.json`.

## Status vocabulary

| Status | Means |
| --- | --- |
| `model-now` | Real part, envelope and interface documented well enough to model the part itself. |
| `envelope-only` | Real part, outer envelope documented; mounting features (holes, frame section, terminals) not yet retrieved. Model as a marked placeholder inside the envelope. |
| `provisional` | Candidate with unverified dimensions. Anything modelled from it is marked as such and re-cut when the drawing arrives. |
| `TBD` | No part chosen yet. Nothing is modelled. An empty slot in the assembly, not a shape. |

## Components

| ID | Component | Part | Envelope (mm) | Status | Caution |
| --- | --- | --- | --- | --- | --- |
| C01 | Solar panel 20 W | WAAREE WS-20/12V | 485 × 350 × 22 | envelope-only | Need frame section, hole coordinates, junction box. Cold-corrected Voc not yet verified. |
| C02 | LiFePO₄ battery | Himax 12.8 V 6 Ah | ~151 × 65 × 95 | provisional | Envelope **approximate**. Terminals, pigtail, BMS low-temperature charge unverified. See X2. |
| C03 | MPPT controller | Genasun GV-5-Li-14.2V | 110 × 56 × 29 | model-now | IP40, must go inside the enclosure. Panel Voc margin at STC is only ~0.83 V. |
| C04 | Electronics enclosure | Hammond 1554V2GY | 239 × 160 × 89 | model-now | Manufacturer states **IP66**, not IP67. See X1. |
| C05 | MCU module | ESP32-WROOM-32E-N4 | 25.5 × 18 × 3.1 | model-now | Antenna area must not be shadowed by battery or a metal wall. |
| C06 | LoRa radio module | EBYTE E22-900M22S | 20 × 14 × 2.8 | model-now | Confirm SPI variant, pad layout, antenna interface. |
| C07 | LoRa antenna | TE Linx ANT-868-CW-HWR-SMA | 142 × Ø10 | model-now | Male SMA. Field-fitted option in Rev 1. |
| C08 | Ultrasonic water level | DFRobot A02YYUW / SEN0311 | not published | provisional | 60° nominal beam vs a narrow stilling pipe. See X4. |
| C09 | Soil moisture (low cost) | DFRobot SEN0193 | 98 × 23 | envelope-only | Exposed PCB; lab/PoC only, needs protection and field calibration. |
| C10 | Soil probe (rugged) | DFRobot SEN0602 | 127 × 45 × 15 | envelope-only | 0.5 W continuous — too much for a solar node without duty cycling. |
| C11 | Soil moisture (reference) | METER TEROS 10 | 51 × 24, needles 54 | envelope-only | The defensible VWC choice. Needs the installation guide. |
| C12 | Soil temperature | DFRobot DFR0198 (DS18B20) | Ø6 × 35, cable Ø4 × 900 | envelope-only | Supply variants change wire colours and pin mapping. |
| C13 | Humidity/temperature | Sensirion SHT31-DIS-B | 2.5 × 2.5 × 0.9 | model-now | Needs a radiation shield open to air. |
| C14 | Shielded sensor cable | LAPP LiYCY 4×0.34 (0034504) | Ø5.7 | model-now | Occasional-flex minimum bend radius 85.5 mm. Service loops only. |
| C15 | M12 cable gland | Phoenix Contact 1424513 | Ø12.2 × 35 | model-now | Needs a flat sealing land; hole Ø12.1–12.2. |
| C16 | Outer mast tube | Siddhi telescopic profile | Ø38.10, ID 34.86, wall 1.62 | provisional | 6061-T6 unproven without certificate; capacity needs bench test. See X5. |
| C17 | Middle mast tube | Siddhi telescopic profile | Ø31.75, ID 28.51, wall 1.62 | provisional | Guide rings, stops, minimum overlap not supplier-defined. |
| C18 | Inner mast tube | Siddhi standard 25.4 | Ø25.4, ID 24.0, wall 0.70 | provisional | 0.70 mm wall may be too flexible for the top stage. |
| C19 | Cam lock / collar / wiper | custom, no SKU | — | TBD | A wipe seal is not a 1 mm-grit guarantee. |
| C20 | Stake / anchor / base plate | concept, no MPN | — | TBD | A 485 × 350 panel at the mast top sets the overturning moment. |
| C21 | MCU + LoRa PCB | custom | ~70 × 40 | TBD | The image's board size is **not validated**. |
| C22 | Power distribution PCB | custom | ~60 × 40 | TBD | Buck/LDO/monitor parts not selected. |
| C23 | ADC/interface/RS485 board | custom | ~50 × 30 | TBD | Topology depends on the frozen sensor set. |
| C24 | RF coax + bulkhead | depends on antenna variant | — | TBD | No 865 MHz through an unqualified thin signal wire. |
| C25 | Sensor connectors | M12 sealed family | — | TBD | One sealed serviceable family, not two by accident. |
| C26 | Battery fuse/disconnect | not selected | — | TBD | Size to C02's 6 A continuous discharge, not the old 15 A note. |
| C27 | PV input protection | TVS/reverse MOSFET/fuse | — | TBD | TVS voltage from C01's cold Voc, not the 12 V label. |
| C28 | PCB plate/standoffs | TBD from enclosure STEP | — | TBD | Internal dimensions ≠ free cavity volume. |
| C29 | Vent / desiccant / coating | strategy not frozen | — | TBD | No drilled hole in an IP66 box without a rated vent. |
| C30 | Radiation shield | custom prototype | — | TBD | Louvered PETG prototype. |
| C31 | Open-beam mount + datum | custom | — | TBD | The render's narrow perforated tube around a 60° beam is a design error, not a part. |
| C32 | Multi-depth moisture set | 3 elements or profile probe | — | TBD | Depth coordinates are design requirements, not part dimensions. |
| C33 | LED / light pipe / reset | custom features | — | TBD | Every aperture needs a chosen part and a seal. |
| C34 | Field gateway / backhaul | separate gateway BOM | — | TBD | Decide private LoRa star vs LoRaWAN first. |
| C35 | Cable retention / guides | clips + service loop | — | TBD | C14's 85.5 mm bend radius sets the loop. |
| C36 | Fasteners / brackets | standard sizes | — | TBD | Don't hard-lock M4/M5/M6 before the panel frame and box mount freeze. |
| C37 | Test pads / IDs / telemetry | PCB + test plan | — | TBD | The concept render's boards show generic placement only. |
| C38 | 3D-printed sensor mounts | PETG prototype | — | TBD | Not certified weatherproof or structural. |

Numbers with a `~` are the report's own "approximate" values and are carried as
such. No dimension in this table was rounded, invented, or inferred from the
concept render.

## Conflicts carried into the model

### Decisions locked

**Superseded on 16 October 2026.** The Round-2 implementation pack arrived after
these two answers and overrides both. They are kept because the reasoning is what
this register was first built on, and because the same question comes back at the
next gate.

| Decision | Answer | State |
| --- | --- | --- |
| V2 enclosure | Hammond 1554V2GY — 239 × 160 × 89 mm, IP66 | **superseded.** Round 2 keeps the enclosure SKU and IP target OPEN and states the Hammond is not selected for the current layout. The basis is now a **target envelope 280 × 200 × 120 mm**: no MPN, no rating claimed. |
| V2 mast | Named Siddhi profiles — 38.10/34.86, 31.75/28.51, 25.4/24.0 mm | **superseded.** Round 2's reference CAD uses **design-study sections OD 50 / 40 / 30 mm, wall 2 mm, lengths 1100 / 1000 / 900 mm with 150 mm overlaps**, and states these are not released tube sizes. |

## v0.5 acquisitions (17 October 2026) — real manufacturer files

The handoff came back with the actual supplier CAD/drawings in a resource archive
(`AGRI_GRID_V2_Official_Manufacturer_Resources`). What that changes:

| Item | Now have | Consequence for the model |
| --- | --- | --- |
| Enclosure | **Fibox PC 200/150 HG, P/N 6011329** official STEP; 255 × 180 × 150 mm; TPE lid gasket; MIV 200 / MII200HB plate 223 × 148 × 1.5 | The enclosure is modelled from the real part, not a target envelope. IP66/IP67 and IK08 are PRODUCT ratings and do not certify the finished assembly. The 280 × 200 × 120 (Round 2) and 300 × 200 × 90 (review pack) envelopes are superseded. |
| Controller | Espressif **DevKitC V4** dimension DXF + schematic + PCB layout | Board outline and holes come from the DXF. Never substitute bare WROOM module geometry, and keep the variant/header setup consistent with the board actually purchased. |
| Radio | EBYTE **E22-900M22S** manual + Altium footprint; 20 × 14 mm; SPI; 1.8–3.7 V; TX 114–124 mA at 22 dBm; RX 4.8–5.9 mA | Body is built from the vendor footprint/drawing only (no neutral STEP exists). Antenna-feed variant (IPEX/coax vs castellated) still to confirm on the ordered part. |
| Battery | **Himax 1306** datasheet: 12.8 V 6 Ah, 76.8 Wh, ≈151 × 65 × 95 mm, 0.9 kg, charge 14.2–14.6 V, 6 A max continuous discharge, IP65 | Candidate envelope only. Terminal type, position, polarity and lead bend are not frozen: no restraint design until the pack is measured. |
| MPPT | Genasun GV-5 manual + dimension drawing + housing STEP | Still on hold: PV cold-corrected Voc margin unresolved. |
| Rails | Pololu **D24V22F5** (5 V) and **D24V22F3** (3.3 V) STEP + drill guide | Real outlines for both rails; current/thermal and quiescent checks still owed. |
| RS-485 | **DFR0845** datasheet + dimension + schematic; ≈37 × 47 × 1.6 mm, holes ≈30 × 40 mm; isolated 12 V / 2 W | Real outline. Check the SEN0602 demand against the ≈160 mA field-side output. |
| Antenna | TE/Linx **ANT-868-CW-HW-SMA** (non-swivel, not HWR), 135.5 × 10.7 mm, 855–880 MHz, VSWR ≤ 2 | Bulkhead, nut/washer/seal and coax pigtail still to specify. The radio must run the Indian IN865–867 channel plan, not EU868. |
| Gland / vent | LAPP **SKINTOP ST-M M20 × 1.5** (P/N 53111220, 6–13 mm cable OD, 25 mm spanner); icotek **PCE 12** (P/N 99190, M12 × 1.5) | Candidates. Pick each gland from the real cable OD and wall land. Decide vented vs sealed-with-desiccant before cutting the hole. |

**Mast — team decision, 17 October 2026:** the first field prototype uses a **fixed
mast with a removable/adjustable sensor head**. No commercial telescoping tube/lock
kit is verified, and lock, wiper, overlap and cable-travel behaviour all need wet and
gritty testing. The three-section telescopic mast stays a design study. Tube OD
remains a candidate until real stock is measured with calipers.

**On hold:** solar panel and its pairing. The WAAREE shop page (516 × 460 × 40 mm,
3.50 kg) and the L&T-SuFin listing (485 × 350 × 22 mm, 1.98 kg, Voc 21.17 V) disagree.
No bracket, no wind-load model and no controller pairing until the exact manufacturer
datasheet or product label is in hand and cold-corrected Voc is checked.

## Electronics review (17 October 2026)

Assessed against the register as it stood, in priority order. All six are now tracked items, not opinions:

1. **PV margin (C03).** The GV-5-**Li**-14.2 V is the right charge profile, but its *recommended* max PV Voc at STC is 22 V, and Voc rises ~4-5 % on a 10 °C morning. Get the controller's **absolute** input rating and choose the panel against cold-corrected Voc, not the listing.
2. **Surge protection (C27) — required.** TVS + reverse-polarity MOSFET + fuse on the PV, the same discipline on the RS485 bus, and an earth rod at the mast base (C47). Isolation is not surge immunity. This is the most common way field nodes die in monsoon.
3. **Battery protection (C26) — required.** A 12.8 V 6 Ah LiFePO4 can source fault currents past the wiring rating: 5 A fuse at the pack positive, disconnect, wire rated for 6 A.
4. **Time and memory (C44, C45).** The ESP32's internal RTC drifts badly over temperature and a multi-day link outage loses the series. RTC plus a flash ring buffer is the cheapest change with the largest effect on data quality.
5. **Sensor claims.** The water-depth time series (C08) is the defensible AWD evidence. C09/C10 are AWD-phase indicators; pH (C10) is informational only. C11 stays the reference that validates the cheap sensors.
6. **Ultrasonic face (C46).** No stilling tube — that decision stands — but the exposed transducer needs bird/sun protection and a clear 60° cone above the mature canopy.

Confirmed sound: E22 at 22 dBm (158 mW) sits inside India's 865-867 MHz licence-exempt limits with a 0 dBi whip; PC plastic is the right RF-transparent enclosure for a bulkhead antenna; the isolated DFR0845 runs one SEN0602 comfortably.

## Round 2 (16 October 2026) — what the implementation pack settles

Round 2 replaces the concept-image basis with a **reference architecture and a
parametric envelope assembly**. It is still not manufacturing-ready, and it says so
itself: enclosure, MPPT, DC/DC modules, RS485 breakout, mast tubes, locks, brackets
and anchor all remain open.

| Subsystem | Round-2 baseline |
| --- | --- |
| Controller | **ESP32-DevKitC V4** on a removable carrier plate; no custom PCB in Round 2. The official DXF/outline and the exact board revision must be imported before holes or keep-outs freeze. 5 V input only. |
| Radio | EBYTE E22-900M22S (SX1262), SPI; **point-to-point LoRa** for the first demonstrator, not LoRaWAN. |
| Water level | DFRobot A02YYUW, downward-looking, **unobstructed beam, no narrow stilling tube**, with temporal filtering. |
| Soil | **One** DFRobot SEN0602 RS485 probe per node — one local sensing location/depth, not three depths. Verify its 12 V draw before powering it from that rail. |
| Enclosure | **Target envelope 280 × 200 × 120 mm**, no purchasable MPN, no IP rating claimed. |
| Mast | Design-study telescoping tubes OD 50/40/30, wall 2, lengths 1100/1000/900, 150 mm deployed overlaps. Mast top ≈ Z 2700 mm; antenna envelope to ≈ 2840 mm. |
| PV | WAAREE WS-20/12V, mounted **lower on the mast** to cut the tip bending moment. |
| Power rails | 12 V → 5 V buck at ≥ 2 A, plus a dedicated 3.3 V rail at ≥ 500 mA transient. Both MPNs open. |
| MPPT | **No MPN frozen.** PV cold-Voc margin is an open gate; do not order the 22 V-input candidate. |

**The CAD in the pack is parametric reference geometry, not vendor STEP.** The pack
states its own network access failed, so no manufacturer binary CAD was retrieved.
Its envelopes carry the same honesty flag this register does, and several — the
enclosure, the DevKitC outline, the A02YYUW body, the regulators, the lock hardware
and the wiring route — are explicitly *target or placeholder* shapes.

**Fabrication hold points.** Do not machine the final enclosure; do not order custom
mast collars. Close the P0 gates first: exact enclosure STEP and fit; MPPT/PV
cold-Voc compatibility; exact DevKitC DXF and revision; E22 antenna interface; sensor
power and wiring checks; measured energy per day; tube and anchor mechanical tests.

The conflicts below are kept as written, because the reasoning is what the
decisions were made against.

**X1 — Enclosure IP claim.** The image and the review pack imply IP67 at
200 × 150 × 80. The named real enclosure is IP66 at 239 × 160 × 89, and the
report itself records the discrepancy. → The model must not engrave an IP rating
until the assembled box is tested to one.

**X2 — The battery does not fit the concept enclosure.** C02 needs ~95 mm of
cavity depth plus terminals and a vent gap; a 200 × 150 × 80 box gives ~70 mm
internally. → C04's 89 mm external depth is the working envelope; verify C02's
exact SKU drawing before the internal layout freezes.

**X3 — Panel size differs from the concept image.** Image ≈ 350 × 300 × 25; the
real candidate is 485 × 350 × 22 at 1.98 kg. → Model the published envelope. The
report states the image is a visualization reference only.

**X4 — Ultrasonic beam vs stilling pipe.** A 60° nominal beam cannot illuminate a
narrow stilling pipe without wall reflections inside the 3 cm blind zone. → Open
beam with a defined datum (C31), or a matched well, chosen after beam measurement.

**X5 — Mast tube sizes.** The image suggests 32/38; the named profiles are
38.10/34.86, 31.75/28.51, 25.4/24.0. → Model the named profiles; cam lock and
overlap remain provisional until the fits are measured.

## What can be modelled now, and what cannot

| Item | Can | Need |
| --- | --- | --- |
| C05, C06 modules | Yes, vendor footprints | Exact suffix; antenna keepout |
| C04 enclosure | Yes, from STEP | Wall port zones, board clearance, seal |
| C03 MPPT | Yes, after SKU freeze | Hole centres, terminal access, thermal gap |
| C02 battery | Bounding placeholder only | Exact SKU drawing, terminals, cradle |
| C01 panel | Bounding box only | Frame section, hole coordinates, junction box |
| C08 ultrasonic | **Not from the image** | Official drawing or a measured sample |
| C09–C11 probes | Published envelopes | Chosen sensing approach, board rev, connector heights |
| C15 gland | Vendor drawing, not a cylinder | Wall thickness, nut envelope, seal land |

## Next actions

1. Retrieve manufacturer STEP/drawings in the manifest's order — **Hammond
   1554V2GY first** (the internal cavity sets everything), then Genasun GV-5,
   then the panel frame drawing, then the antenna, then the modules.
2. Give the V2 build path (`--rev2`) this register as an input, and make the
   validator fail on any V2 part drawn without an entry above.
3. Keep every `envelope-only` or `provisional` substitute visibly named as such
   in the model until the vendor geometry replaces it.
