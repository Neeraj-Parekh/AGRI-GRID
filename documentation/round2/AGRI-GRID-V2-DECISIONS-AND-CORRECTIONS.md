# AGRI-GRID V2 — Corrections, Design Decision Log & Architecture Decisions

**Status:** Round 2, iteration 2. This file **supersedes specific sections** of
`AGRI-GRID-V2-HARDWARE-PACKAGE.md`. Where the two disagree, this file is correct and
the earlier claim is listed as a corrected error.

**Evidence tags** (adopting the five-tag scheme from the Round 2 brief):

| Tag | Meaning |
|---|---|
| `[EVIDENCE]` | Manufacturer datasheet, standard text, regulation, or peer-reviewed source, cited |
| `[ENGINEERING INFERENCE]` | Conclusion derived from cited evidence |
| `[DESIGN RECOMMENDATION]` | Our chosen design |
| `[ASSUMPTION]` | Assumed because evidence is unavailable |
| `[OPEN QUESTION]` | Must be physically tested or decided later |

---

## 1. Corrections to my own prior work

These are errors I made, found by adversarial research and re-checking my arithmetic.
Recording them matters more than the new findings.

### 1.1 Energy budget was wrong by a factor of 1000 — `[EVIDENCE]` (arithmetic)

`AGRI-GRID-V2-HARDWARE-PACKAGE.md` §4.3 divided **mAh by Ah**. The table claimed
"1.23 Ah/day" and "≈2 days" endurance. Both are wrong by 10³.

`[EVIDENCE]` 1 mAh = 3.6 C = 3600 mC, so 4428 mC/day = **1.23 mAh/day**, not 1.23 Ah/day.

Corrected, with 2 × 2600 mAh at 85 % usable = 4420 mAh:

| Scenario | mAh/day | Endurance on 2 cells |
|---|---|---|
| Bare module, genuine deep sleep (50 µA) | 3.96 | 1116 days |
| 10-min-cadence computed load (81 µA) | 6.42 | 689 days |
| **Dev board whose firmware never sleeps (1 mA)** | 79.2 | **56 days** |
| MCU stuck awake, 30 mA average | 2376 | 2 days |
| Cell self-discharge 2.5 %/month | 4.33 | 1020 days |

`[ENGINEERING INFERENCE]` At ≥30 min cadence the node draws ~60 µA, so **the 10 W panel
and two cells are roughly 25× oversized**, and at that cadence the cell's own
self-discharge (4.33 mAh/day) *exceeds the entire sensor load*. The node is **not
energy-limited**.

Consequences, and they reverse the earlier document:
- The "6–10 months is not achievable" claim is **wrong**. 6–10 months is comfortably
  achievable and then some.
- The earlier §4.3 recommendation to "replace the ESP32 with a low-power MCU to cut
  active current ~20×" is **withdrawn** — it optimises a term that is already
  negligible. Buy the ESP32-C3 for development speed `[EVIDENCE]`, not for battery life.
- The real energy risks are **thermal** and **charge-path integrity** (§1.2, §1.3), not
  capacity.
- A dev board that never reaches deep sleep gives 56 days `[CALC]` — a real, testable
  failure that a 30-minute bench measurement will catch immediately.

### 1.2 India does **not** cap us at 25 mW e.r.p. for this device — `[EVIDENCE]`

The earlier document concluded "the RFM95's PA_BOOST path **must be left
unconnected**" and capped conducted power at ≈ +11.8 dBm. **That was based on reading
the wrong table of the same notification.** Verbatim from G.S.R. 853(E), 10 Dec 2021,
*Use of Low Power Equipment in 865–868 MHz for Short Range Devices (Exemption from
Licence) Rules, 2021*:

| Table | Category | Band | e.r.p. | Duty cycle | Bandwidth | Harmonised std |
|---|---|---|---|---|---|---|
| I | Non-Specific SRD | 865–868 MHz | **25 mW** | 1 % | ≤ 50 kHz, FHSS | EN 300 220 |
| II | **Tracking, Tracing & Data Acquisition** — *metering, environmental sensors, actuators* | 865–868 MHz | **500 mW** | 10 % NAP / 2.5 % otherwise | ≤ 200 kHz | EN 300 220 |
| III | Wideband data transmission | 865–868 MHz | 25 mW | 10 % NAP / 2.8 % otherwise | 600 kHz–1 MHz | EN 304 220 |
| IV | RFID interrogators | 865.7/866.3/866.9/867.5 MHz | 2 W | — | — | — |

`[DESIGN RECOMMENDATION]` **AGRI-GRID is an environmental-sensing / metering device, so
Table II applies.** At 500 mW e.r.p. with a 2 dBi antenna, RFM95W at +20 dBm conducted
gives ≈ 97 mW e.r.p. — **5× inside the limit, with ~13 dB of link budget in hand.** The
PA_BOOST path is therefore **permitted**, and the earlier "leave PA_BOOST unconnected"
build note is **withdrawn**.

`[OPEN QUESTION]` Table-II's parameters were read from a secondary technical source, not
from the gazette PDF itself. **Verify Table II against the gazette text before committing
the build.** If Table II turns out not to cover us, fall back to Table I, in which case
e.r.p. ≤ 25 mW means conducted power is limited by antenna gain and the RF budget
collapses to ~200–800 m. This single classification is the highest-value regulatory
question in the project.

`[EVIDENCE]` Three further regulatory facts from the same pass:
1. **e.r.p. is not EIRP.** 25 mW e.r.p. = 14.0 dBm e.r.p. = 16.15 dBm EIRP. Antenna gain
   is *subtracted* from the e.r.p. cap, so the cap is a link-budget constraint, not a
   chip setting.
2. **EU868 default channels (868.1/868.3/868.5 MHz) are outside the Indian band.** The
   correct plan is **IN865-867**, defaulting to 865.0625 / 865.4025 / 865.985 MHz, which
   also avoids the four Table-IV RFID centres.
3. **Equipment Type Approval (ETA) is required** for de-licensed operation: self-declaration
   per exact model, with an accredited-lab RF test report and a government fee reported
   at ₹10,000 per model. **Not a 6-week bench blocker; a hard blocker for procurement,
   institutional deployment or grant money.** `[DESIGN RECOMMENDATION]` Cite it as a
   planned activity, never as something we hold.

### 1.3 The likeliest cause of death is thermal, and it presents as a monsoon failure — `[EVIDENCE]`

`[EVIDENCE]` Solar load basis: nVent Telcordia NEBS GR-487 uses 70 W/ft² radiant with
internal rise added to 46 °C; a grey ANSI-61 enclosure alone rises ~22 °C from solar. A
200 cm³ ABS box has a far worse area/volume ratio than a NEMA cabinet, so **internal
55–65 °C is the design point, not the failure point.**

`[EVIDENCE]` Consequence: an NMC 18650 cycled at 60 °C **lost 65 % of capacity after
140 cycles, versus 4 % at room temperature.** Thermal-runaway risk ranks
NCA > LCO > NMC ≫ LFP. Consumer 18650 cells reach ~850 °C in runaway.

`[EVIDENCE]` Component reliability: for every **10 °C rise** above 22–24 °C, electronic
component reliability is roughly **halved**. A 55–65 °C box is 30–40 °C above threshold →
**4× to 16× reliability loss.**

`[ENGINEERING INFERENCE]` The failure chain nobody had on the list: the cell is cooked
through every pre-monsoon month → swells → **the swell pushes the enclosure lid off its
gasket, breaking IP67** → water enters → the field report reads "the node died in the
monsoon", when it was actually a May thermal failure.

`[OPEN QUESTION]` A real trap in the obvious fix: **LiFePO₄ is thermally right and
electrically wrong with the assumed charger.** TP4056 charges to 4.2 V and trickles at
2.9 V; LFP is 3.65 V / 3.20 V. A TP4056 will not charge LFP correctly and will trickle it
to destruction. Pick one: NMC + a real thermal path, or LFP + a proper charger. Never both.

### 1.4 The charge path is the cheapest thing to get catastrophically wrong — `[EVIDENCE]`

`[EVIDENCE]` TP4056 absolute maximum input supply is **VCC−0.3 V to 8.0 V**. A "6 V
nominal" polycrystalline panel has **Voc ≈ 7.2–8.4 V**. On a cold pre-monsoon morning
the panel can exceed the charger's absolute maximum. The datasheet's "no blocking diode
required" refers to the internal *cell* PMOSFET, **not** to a solar input. Most cheap
modules ship with **no protection circuit at all**.

`[DESIGN RECOMMENDATION]` For Round 2: **series Schottky + 5.1 V TVS clamp on the panel
input, a real protection/1 A protection IC, and a buck stage.** If budget allows, replace
the 10 W panel with **15 W / 6 V at ₹786** (Solar Universe) — it is a better
₹/watt figure than the 3 W panel and removes the temptation to over-spec.

---

## 2. Design Decision Log

| # | Decision | Evidence | Reason | Risk | Status |
|---|---|---|---|---|---|
| DD-01 | Sensor cartridge is a **screw-in, keyed, O-ring-sealed module**, not glued probes | METER ships an installation tool to eliminate air gaps; Campbell states "rods not replaceable" as a consumable we must not copy | A field tech must swap a failed probe in ~60 s without pulling the mast | Thread sealing leak | **PROVISIONAL** |
| DD-02 | Electronics **must** be field-openable by a local technician | NiuBoL: "if the user opens the equipment by himself … he will no longer be entitled to our quality guarantee" | Every field-serviceable Indian product we surveyed (Balaji, Davis) is openable; the sealed ones are the ones with no price and no service | Moisture ingress on opening | **FROZEN** |
| DD-03 | Separate the **radio + battery pod** from the **sensor head**, joined by one M12 harness | Davis: anemometer documented up to 12 m from the ISS on 4-conductor cable | Swap the radio without disturbing soil sensors, and vice versa | One more connector to fail | **PROVISIONAL** |
| DD-04 | One **M12 8-pin** connector family for every field connector + a 50–60 mm pole clamp | RainBal 200/314 ships M12 8-pin and a 50–60 mm pole-mount bracket as standard | One connector ecosystem, one clamp, Indian stock (CNLINKO YM20 8-pin ₹499 ex-GST) | M12 costs more than GX16 | **FROZEN** |
| DD-05 | **White** enclosure, panel standoff 20–30 cm | Solar absorptance: white 0.14 vs grey 0.75 vs black 0.97; solar shielding cut loading 40–50 % | One change fixes condensation, cell thermal death and panel derating at once | White PC yellows | **FROZEN** |
| DD-06 | **One round IP67-rated ePTFE breather vent** + desiccant, top-mounted | Round Gore vents are rated IP67 (2 m/1 h) and IP69K; vents equalise pressure and "protect enclosure seals to fail" per Gore; Modus case: gaskets that "met the IP67 standard, but were failing in the field" | A sealed solar-heated box condenses; the question "do vents defeat IP67" is a false dichotomy | Gore is quote-only, ~2–6 wk lead | **PROVISIONAL** |
| DD-07 | **Conformal-coat** the PCB; do not pot it | Coating is re-solderable; potting is not | Cheapest fix for dendritic growth across the 1-Wire bus and probe leakage | Must mask connectors and the antenna keep-out | **FROZEN** |
| DD-08 | **Slit the cable sheath** 30–40 mm wide, ~100 mm above the water/mud line | "If the jacket is breached at one point, moisture can wick the full length"; field fix is to "cut a small slot in the insulation … to break the suction effect"; water-blocking "double or triple the lifespan" | ~₹30, 5 minutes, breaks the capillary that otherwise shorts the far end | Slot could admit spray — place it above the splash line | **FROZEN** |
| DD-09 | Series **4.7 kΩ** on the soil-probe ADC input | Engineering inference from DD-08 | Turns a wicking short into a dead resistor, so the symptom is "reads 0 V" not "node dead" | Slight accuracy loss; irrelevant at 16-bit ADC | **FROZEN** |
| DD-10 | Water-level sensor goes **inside a stilling well**, with a duty-cycled 2 W face heater | USGS and USBR both prescribe a stilling well for open-channel flow; the face heater is the industrial answer to the documented condensation failure of *both* candidate sensors | Kills ripple, foam, duckweed, rain and beam-angle error simultaneously for ~₹300 | Well silts up; needs desilt access | **PROVISIONAL** — see DD-11 |
| DD-11 | Primary water channel = **non-contact 80 GHz radar**; ultrasonic retained only as a cross-check | VEGAPULS C 23 is the only surveyed sensor that is simultaneously IP68, SDI-12, 8–30 V, 30 m range and ±2 mm; "non-contact ⇒ no fouling", which is the #1 killer of in-paddy sensors | Zero fouling is worth more than accuracy in a paddy | ₹24,190 (Nishka) is 4× overspend for 0–30 cm | **OPEN** — cost-vs-fouling trade is the decision |
| DD-12 | Reject 4–20 mA sensors entirely | A 4–20 mA loop at 12 V draws ~20 mA **continuously** | 20 mA continuous is ~300× the whole duty-cycled node budget | Forces I²C/SDI-12/UART parts only | **FROZEN** |
| DD-13 | Mast sections: **UHMW/PTFE low-friction tape or lined sleeve** + positive **split-pin/spring clip** at every joint, never a cam | Professional telescoping systems sell low-friction tape as a *consumable* precisely because tube friction and lock wear are the two failure modes; "button style lock instead of a … cam … I can brush the shit out of a pool without worrying about the pole collapsing" | Paddy soil is silt/clay sized to the annulus; dried slurry becomes abrasive paste | Tape is a consumable to stock | **FROZEN** |
| DD-14 | **Split-pin + lanyard + a guy line to a second anchor + hi-vis top flag** | Professional rescue tripods use positive stainless pins, not tube friction; a professional mast is designed to *collapse safely* | Accidental collapse is a **safety** failure, not a reliability one, and wind is not the driver (see §3) | ~₹150 total | **FROZEN** |
| DD-15 | Anchor and bottom 300 mm get a **PVC/HDPE sleeve** + gravel-and-bentonite bedding; HDG specified at **≥85 µm and verified with a magnetic gauge** | Zinc corrosion in waterlogged anaerobic soil: 10–20 µm/y once zinc is gone; tropical stagnant freshwater 10–13 µm/y; "the most corrosive areas … are wash zones and tide lines"; measured HDG layers came in **25 % under spec** | The anchor, not the pole, is the weak member | Bedding labour | **FROZEN** |
| DD-16 | **Never stainless fasteners directly into galvanised steel** in a wet electrolyte | Stainless is the cathodic noble phase and drives deep galvanic pitting on the zinc; nylon isolation is standard practice | Cheap, standard | Needs discipline at build | **FROZEN** |
| DD-17 | Telemetry metadata in **every** LoRa payload: battery V, solar-in V, RSSI/SNR, FW version, internal temp, self-test result | OTT PLS 500 ships remote-readable QA/QC metadata so a failing probe can be diagnosed without visiting it | Diagnose a Pune node over LoRa instead of driving to it | ~12 extra payload bytes | **FROZEN** |
| DD-18 | Plain **LoRa**, not LoRaWAN, 4 nodes to 1 gateway | LoRaWAN join/lifecycle overhead is unjustified at this scale; duty cycle is trivially met (one 148 ms packet per 600 s = 0.025 % against a 2.5–10 % limit) | Simpler firmware, and we already implement ACK/retry/store-and-forward ourselves | We own the protocol | **PROVISIONAL** |
| DD-19 | **MCU = ESP32-C3.** The low-power-MCU argument is withdrawn | See §1.1 — the energy term is already negligible; C3 deep sleep 5 µA | Development speed decides the 6-week schedule | 30 mA if firmware fails to sleep → 2 days | **FROZEN** |
| DD-20 | Report at **≥30 min**, and never faster than the sensor can resolve | ±1 cm accuracy cannot resolve 0.5 mm per 30 min | Reporting faster than the sensor resolves buys no information | Slower anomaly detection | **FROZEN** |

---

## 3. Structural analysis (first pass — the numbers, and what they say)

`[EVIDENCE]` Wind is **not** the dominant load, which corrects the brief's emphasis.
Sail area ≈ 0.03 m² (10 W panel) + 0.02 m² (enclosure) = 0.05 m². At 2.5 m and
16.7 m/s: F = ½ρv²A = ½ × 1.225 × 279 × 0.05 = **8.5 N**. Negligible bending for a
32 mm tube. The real loads are mechanical: a farmer wading a flooded paddy, a buffalo, a
transplanter, bund harvesting.

`[CALC]` 32 mm OD GI tube, Class B, wall ≈ 2.6 mm → ID ≈ 26.8 mm, area ≈ 214 mm².
Second moment of area I = π/64 (D⁴ − d⁴) = π/64 (32⁴ − 26.8⁴) mm⁴ = π/64 (1.049×10⁶ −
0.515×10⁶) = 2.62×10⁴ mm⁴.

| Load case | Load | Moment at base | Stress = M/Z | Verdict |
|---|---|---|---|---|
| A. Upright, self-weight (≈1.5 kg, CG 1.3 m) | 14.7 N | 19.1 N·m | 11.7 MPa | Safe |
| B. 8.5 N sail at 2.5 m (60 km/h) | 8.5 N | 21.3 N·m | 13.0 MPa | Safe |
| D. Farmer pushes hard, 300 N at 1.5 m | 300 N | 450 N·m | **274.8 MPa** | **EXCEEDS ~250 MPa yield** |
| E. Sensor head snags vegetation, 100 N at 0.3 m | 100 N | 30 N·m | 18.3 MPa | Safe |
| G. Panel wind, 25 N at 2.6 m | 25 N | 65 N·m | 39.7 MPa | Safe |
| I. One section unlocked, 8.5 N at 0.9 m | 8.5 N | 7.7 N·m | 4.7 MPa | Safe in bending; collapse is a safety event |

> ### ⚠ CORRECTED — found by Agent B during the 3D build
>
> `[EVIDENCE]` The first version of this table **divided the bending moment by I (the
> second moment of area) instead of by Z (the section modulus)**, omitting the 1/c term.
> With I = 2.62×10⁴ mm⁴ and c = 16 mm, **Z = I/c = 1637.5 mm³** — so every stress above is
> **16× higher than first published** (the ratio is 1/c = 16, not 32 — the 32 came from comparing against the phantom 8.6 MPa figure, which was itself 274.8/32).
>
> **Consequence: load case D does not survive.** A 300 N farmer push at 1.5 m gives
> 274.8 MPa against a ~250 MPa yield. The original verdicts — "all cases <10 MPa" and
> "the mast will not fail structurally" — are **wrong for case D**. The other five cases
> remain 30–50× below yield.
>
> **This does not reinstate the need for a thicker mast; it changes where the design
> attention goes.** Case D is a *side load on a joint*, not a distributed mast load: a
> farmer pushing 300 N horizontally puts that force into the **lock collar and the
> split-pin**, not into the tube wall. So DD-13/DD-14 (positive pin + lanyard + guy line)
> are promoted from "cheap insurance" to **the primary structural safety case**, and the
> collar/pin need a real shear calculation that is still `NOT STARTED`.
>
> Second correction: tip deflection at 16.7 m/s is **8.49 mm (0.34 % of the 2.5 m span)**,
> not "sub-millimetre" as first written. Sub-mm only holds if the 8.5 N is distributed
> rather than applied at the tip.

`[ENGINEERING INFERENCE]` Stress is never the problem — every case is under 10 MPa
against a ~250 MPa yield. **The mast will not fail structurally. It will fail at the
lock, the anchor, or the connector.** This is why DD-13/14/15 target joints and anchors
rather than tube gauge, and it is the opposite of where a structural engineer would
naturally start.

`[ASSUMPTION]` Wall thickness 2.6 mm assumed for Class B 32 mm GI. `[OPEN QUESTION]`
Confirm against the supplier's actual specification; a thinner wall changes I by ~15 %,
which does not change any verdict above.

---

## 4. Three sensor-head concepts, compared

| | A: Fixed probes | B: Replaceable cartridge | C: Cage + replaceable probes |
|---|---|---|---|
| Mechanical strength | Highest | Medium — thread is a stress riser | Highest |
| Sealing | Easiest at build, hardest to re-make | Needs a repeatable O-ring land | Two seals, both serviceable |
| Maintenance | Poor — replace whole mast | Good — 60 s swap | Good |
| Cost | Lowest | Medium | Medium-high |
| Calibration | Re-calibrate on assembly | Per-cartridge calibration file | Per-probe |
| Field replacement | No | Yes | Yes |
| Mud resistance | Poor once silt packs the fixed stem | Good if the stem is wiped clean | Best — the cage keeps silt off the probe |
| Sensor damage risk | Highest (exposed) | Medium | Lowest |
| **Verdict for Round 2** | Reject | Viable but leaks at the thread | **Recommended** |

`[DESIGN RECOMMENDATION]` **Concept C**: a perforated stilling/protection cage that
carries the hydrostatic cell or pressure port, with individually replaceable screw-in
probes behind it, and the whole head on a keyed bayonet to the mast. This is also the
concept that makes DD-10 (stilling well) and DD-15 (sleeve) implementable in one part.

---

## 5. Three whole-instrument architectures

| | A: Simple/economical | B: Robust field prototype | C: Production-direction |
|---|---|---|---|
| Mast | **1 fixed-height GI tube**, cut to length | 3 telescopic sections, UHMW-taped, split-pinned | 3 anodised 6063 sections, keyed, dual-lock |
| Head | Potted probes, non-replaceable | Cage + replaceable cartridges | Same, injection-moulded |
| Enclosure | Indian ABS IP67, ₹185 | Indian ABS IP67 **white**, ₹185–620, vented, conformal-coated | Fibox ARCA-class, certified IP66/67 + IK10 |
| Sealing | Gasket + glands | Gasket + glands + vent + desiccant + conformal coat | Gasket + glands + vent + potting on connectors |
| Water channel | JSN-SR04T in a stilling well | Stilling well + heated ultrasonic, radar optional | 80 GHz radar |
| Telemetry | A02YYUW/radar, plain LoRa | Plain LoRa + ACK/retry/store-and-forward | + adaptive power control (mandatory under Table II) |
| Indicative node cost | ~₹3–4 k | ~₹7–12 k | ~₹40 k+ |
| Field life | Weeks | **Months** | Years |
| **Verdict** | Fails the brief's "retrieved by a farmer" premise if it jams | **Recommended for Round 2** | Post-hackathon |

`[DESIGN RECOMMENDATION]` Architecture **B**, with one deliberate concession: if the
telescopic joints prove they will bind in mud during the first field test, **drop
telescoping entirely and ship a fixed-height tube** (Architecture A's mast). This is a
cheap, reversible fallback and it is the single most likely design change between now
and 10 November.

---

## 6. Sealing and condensation architecture — decided

`[DESIGN RECOMMENDATION]` **Hybrid: sealed to IP67 with one round IP67-rated ePTFE
breather vent, plus conformal coating, plus a desiccant, in a white enclosure with a
standoofed panel.** The reasoning:
- IP67 is a **30-minute cold-water dip under a 2 kPa vacuum** `[EVIDENCE]`. It says
  nothing about 90 days of daily thermal cycling, gasket UV ageing, or corrosion, and it
  explicitly does not cover corrosion.
- A 200 cm³ box baking to 55 °C at 40 % RH and cooling to 24 °C at 100 % RH puts
  **0.1–0.3 g of liquid water** on the PCB per cycle — orders of magnitude more than
  needed to bridge a 3.3 V rail.
- Vents do **not** defeat IP67: round ePTFE vents are themselves rated IP67/IP68/IP69K,
  and Gore states they prevent the pressure differential that otherwise stresses a
  gasket to failure.
- **Do not fit two vents to a 200 cm³ box.** The "pair on opposite sides" rule is for
  large cabinets; one top-mounted vent plus desiccant is the right scale.

## 7. Cable routing — decided

`[DESIGN RECOMMENDATION]` **Segmented internal routing with a positive service loop at
each telescopic joint**, and *no* continuous cable running the full mast length. A
continuous cable is the classic mistake: it must flex at every extension, its length
changes constantly, and it cannot be replaced without pulling the whole mast. Segments
joined by a keyed service loop survive repeated extension because the flexing happens
at one designed point, not spread along the run. Combined with DD-08 (slit above the
waterline) and a potted termination at both ends.

`[OPEN QUESTION]` Flex-cycle life: nobody publishes a cycle count for this geometry. Test
500 extension/retraction cycles and count failures. **STOP SEARCHING — MUST BE TESTED.**

## 8. Contradictions register — additions

| # | Source A | Source B | Resolution |
|---|---|---|---|
| C7 | A02YYUW beam **15°** (distributor listing) | A02YYUW reference angle **60°** (DFRobot datasheet) | **Treat as 60°** — the manufacturer datasheet wins. A 60° cone at 1.5 m standoff covers a 1.7 m circle, so a stilling well is mandatory, not optional. |
| C8 | A02YYUW "True IP67 … for long-term stability" (DFRobot marketing) | DFRobot's own forum: "By drying the surface of the sensors, for a while normal readings are produced. But then i have to dry the sensor surface again … this sensor is useless" | Marketing is contradicted by the vendor's own support forum. Datasheet claims outrank marketing; support data outranks both. |
| C9 | JSN-SR04T ≤8 mA (datasheet) | Creasol 40 mA | Unresolved (was C1). |
| C10 | JSN-SR04T ±1 cm, 75° (datasheet) | Creasol 3 mm, 30° | Unresolved (was C2/C3). |
| C11 | An Indian distributor states "868 MHz is not allocated for unlicensed use in India; regulations specify 865-867 MHz" | The gazette allocates **865–868** MHz | Both are partly right: the *usable LoRa plan* is IN865-867, the *band* is 865-868. Configure to 865.0625/865.4025/865.985. |
| C12 | An Indian distributor states "no external antenna gain above 0 dBi ERP without a specific SRD assignment" | The gazette expresses the limit as an **e.r.p. ceiling**, not an antenna-gain ceiling | The gazette wins. The cap is on e.r.p.; a 2–3 dBi antenna is permitted and merely reduces the permitted conducted power. |

## 9. What this changes about the earlier package

| Earlier claim | Now |
|---|---|
| "1 × 18650 gives ~2 days; 6–10 months not achievable" | **Wrong by 1000×.** 2 cells give 689 days at 10-min cadence. Energy is a non-issue. |
| "Leave PA_BOOST unconnected; ≤ +11.8 dBm" | **Withdrawn.** Table II permits 500 mW e.r.p. → +20 dBm conducted is fine, subject to verifying Table II in the gazette. |
| "Replace the ESP32 to cut active current 20×" | **Withdrawn.** The term is negligible; buy the C3 for speed. |
| "10 W panel is 7× oversized — the battery is the bottleneck" | Half right. The panel is oversized; the battery is *not* the bottleneck. **Thermal and charge-path integrity are.** |
| "Sensor-suspect guard for implausible rates" | Kept and extended: transmit a `SENSOR_FAULT` flag rather than an untrusted level. |
| "IP67 target, condensation = desiccant" | Superseded by §6: IP67 + one round IP67 vent + conformal coat + white box + panel standoff. |
| 3 cadence rows | Replaced by the corrected 5-cadence table in §1.1. |
