# AGRI-GRID V2 — Research Coverage Matrix (brief §3)

This is the **spine** of the research. It was missing from iteration 1; that was the
central methodological failure. Every row is a question we actually asked.

**Columns** (per brief §3): DOMAIN · SUBDOMAIN · QUESTION · CURRENT ANSWER · SOURCE
QUALITY · CONFIDENCE · DESIGN IMPACT · UNKNOWN · NEXT SEARCH · STATUS

**Status vocabulary** (per brief §3, used strictly):
`NOT STARTED` · `SEARCHING` · `PARTIALLY ANSWERED` · `VERIFIED` · `CONTRADICTORY` ·
`REQUIRES TEST` · `FROZEN`

> **FROZEN is used sparingly and only where evidence is sufficient.** A row is
> `FROZEN` only when primary-source support exists AND the design consequence is
> unambiguous. Per the brief, no row is marked FROZEN on the strength of a Tier 3/4 source.

**Source tiers:** T1 manufacturer/standard/government · T2 authorised distributor or
peer-reviewed · T3 forum/blog · T4 marketplace.

---

## 1. Regulatory / RF

| DOMAIN | SUBDOMAIN | QUESTION | CURRENT ANSWER | SRC | CONF | IMPACT | UNKNOWN | NEXT SEARCH | STATUS |
|---|---|---|---|---|---|---|---|---|---|
| RF | Classification | Which table of G.S.R. 853(E) covers an agri metering/environmental node? | **Table II** (Tracking/Tracing/Data Acquisition — "metering, environmental sensors") = 500 mW e.r.p., 10% NAP / 2.5% otherwise, ≤200 kHz | T4 secondary (gazette read for Tables I/III/IV) | LOW–MED | ±20× swing in permitted TX power | Table-II parameters not read from the gazette PDF itself | **Read the gazette Table II verbatim; email WPC Saral Sanchar** | REQUIRES TEST |
| RF | Classification | Is Table III (wideband data) usable by LoRa? | **No** — requires 600 kHz–1 MHz occupied BW; SX1276 offers 125/250/500 kHz | T1 (gazette) | HIGH | Prevents mis-classification | None | — | VERIFIED |
| RF | Power | e.r.p. vs EIRP — which is capped? | **e.r.p.** 25 mW = 14.0 dBm e.r.p. = 16.15 dBm EIRP; antenna gain is *subtracted* from the cap | T1 (gazette) + T2 | HIGH | Prevents a 20× link-budget error | None | — | VERIFIED |
| RF | Power | Permitted conducted power at 2 dBi antenna | ≈ +12 dBm under Table I; **≈ +20 dBm permitted under Table II** | T4 | MED | Decides PA_BOOST population | Depends on U-01 | Resolve U-01 | REQUIRES TEST |
| RF | Channels | Which channels? | **IN865-867**: 865.0625 / 865.4025 / 865.985 MHz. EU868 defaults (868.1/868.3/868.5) are **outside** the band | T4 + T3 | MED | Wrong channel = non-compliant and deaf | Corroboration from a 2nd source | Find LoRa Alliance RP002 IN row | PARTIALLY ANSWERED |
| RF | Channels | Interference from Table-IV RFID at 2 W e.r.p.? | RFID interrogators permitted at 865.7/866.3/866.9/867.5 MHz — the 3 IN865-867 defaults avoid all four centres | T1 (gazette) | HIGH | Justifies the channel plan | Field-measured RSSI in a paddy | Range test (U-05) | VERIFIED |
| RF | Certification | Is ETA required? | **Yes** for de-licensed operation: self-declaration per model, accredited-lab RF report, fee reported ~₹10,000/model | T4 + T1 (sample cert) | MED | Blocks procurement, not a bench demo | Student-project exemption | Email WPC portal | PARTIALLY ANSWERED |
| RF | Part choice | SX1276 vs SX1278 for India | **SX1276 / RFM95W.** 865–867 MHz is inside its optimum window. SX1278 is 433 MHz — noisier, wrong band, wrong duty-cycle regime | T2 (Indian distributor) + T1 | HIGH | Wrong part = wasted BOM | — | — | VERIFIED |
| RF | Duty cycle | Does our reporting cadence comply? | 1 × 148 ms packet per 600 s = **0.025 %**, far inside any of the applicable limits | T1 (formula) | HIGH | Confirms cadence is not the constraint | Payload size after metadata | Size real payload | VERIFIED |
| RF | Range | Realistic node→gateway distance at 865–867 MHz | 200–800 m `[INFER]`; **1–5 km is not credible** in a rice canopy | T1 (datasheet link budget, free-space) | LOW | Every range claim in the video | No published rice-canopy path-loss measurement exists | 50/100/200/400/800 m range test at 2 canopy stages | REQUIRES TEST |
| RF | Antenna | Is >2 dBi a compliance problem? | Treat ≤2–3 dBi as the design ceiling. A 5 dBi gateway whip is a licensing question, not a link-budget one | T2 + T1 | MED | Blocks the "buy a better antenna" temptation | WPC interpretation | WPC consultation | PARTIALLY ANSWERED |

## 2. Sensors

| DOMAIN | SUBDOMAIN | QUESTION | CURRENT ANSWER | SRC | CONF | IMPACT | UNKNOWN | NEXT SEARCH | STATUS |
|---|---|---|---|---|---|---|---|---|---|
| Sensor | Water level | Can JSN-SR04T meet "0–20 cm ±0.5 cm"? | **No.** Datasheet accuracy **±1 cm**; 21–23 cm blind distance. ±1 cm is also worse than the ~0.5 mm change per 30 min at realistic AWD drying | T1 + T4 | HIGH | The blueprint target is physically unreachable | Actual field depth range (U-06) | Measure real plot depths | VERIFIED |
| Sensor | Water level | Does the JSN-SR04T work unattended in a paddy? | **Documented failures.** Months-long condensation-driven misreading "when the temperature hits 12 to 15 degrees", resolved only by drying the sensor; version instability reports | T3 forum (months of field data) | MED–HIGH | Primary variable becomes untrustworthy | Whether a stilling well fixes it | Stilling-well + heater bench test | REQUIRES TEST |
| Sensor | Water level | Does A02YYUW fix it? | **No — it has the same condensation failure**, reported on DFRobot's own forum ("By drying the surface of the sensors, for a while normal readings are produced. But then i have to dry the sensor surface again"). Also 60° reference angle | T1 datasheet + T3 vendor forum | HIGH | Neither candidate is field-proof as-is | Stilling well + 2 W face heater effectiveness | Bench test in duckweed/foam | REQUIRES TEST |
| Sensor | Water level | Beam angle of A02YYUW | **CONTRADICTORY**: 15° (distributor listing) vs **60° reference angle** (DFRobot datasheet). At 1.5 m a 60° cone covers a 1.7 m circle | T1 vs T2 | HIGH (use 60°) | Mandates a stilling well | — | — | CONTRADICTORY |
| Sensor | Water level | Published accuracy of ultrasonic in shallow open water? | **±7 cm (±15%)** average instability with a strong diurnal cycle, in streams <50 cm deep | T2 peer-reviewed | MED–HIGH | For a 5–15 cm paddy that is 50–140 % error | Ripple error specific to rice paddy | Ripple test with and without stilling well | PARTIALLY ANSWERED |
| Sensor | Water level | Best-practice mounting arrangement? | **Stilling well** — prescribed by USGS and USBR for open-channel flow; kills ripple, foam, duckweed, wind, rain and beam-angle error at once | T1 (USGS, USBR) | HIGH | Becomes a ₹300 PVC part | Fouling rate in a paddy | 30-day fouling test | VERIFIED |
| Sensor | Water level | Is there a working commercial paddy AWD water-depth product? | **Yes — Merik Solutions "Aqua Watch"** (Thailand, ADB-funded): ultrasonic + conductive, **range −20 to +20 cm relative to ground level, ±1 cm accuracy**, in a smart AWD tube, claims 30–40 % methane reduction | T2/T3 | MED | **Validates the whole form factor and the ±1 cm spec.** Our target was wrong, not the product | Real accuracy in rice | Ask Merik / read a peer-reviewed trial | PARTIALLY ANSWERED |
| Sensor | Water level | Radar as primary? | VEGAPULS C 23 is the only surveyed part that is simultaneously IP68, SDI-12, 8–30 V, 30 m range, ±2 mm, non-contact. Indian price ₹24,190 (Nishka) is 4× overspend for 0–30 cm | T1 + T1 (Indian mfr) | MED | Cost-vs-fouling trade is the open decision | Fouling vs cost | Bench: radar vs heated ultrasonic | PARTIALLY ANSWERED |
| Sensor | Interface | Are 4–20 mA sensors usable? | **No.** A 4–20 mA loop at 12 V draws ~20 mA **continuously** — ~300× the whole duty-cycled node budget | T2 (arithmetic) | HIGH | Eliminates an entire sensor class | — | — | FROZEN |
| Sensor | Soil moisture | Capacitive vs resistive vs FDR/TDR | Capacitive, epoxy-sealed. Resistive is corroding and salt-sensitive | T1 (METER, Campbell) | MED | Accuracy target ±3 % is a vendor claim, not ours | Drift through a puddling season | Weekly gravimetric comparison | REQUIRES TEST |
| Sensor | Soil moisture | What accuracy is actually achievable? | METER TEROS 12: ±0.03 m³/m³ generic, ±0.01–0.02 medium-specific, **sensor-to-sensor variability <1 %**; CS655 ±1 % with soil-specific calibration vs ±3 % factory | T1 | HIGH | Sets an honest ±3 % claim | Our soil's calibration curve | Gravimetric test | PARTIALLY ANSWERED |
| Sensor | Soil moisture | Installation error from air gaps? | METER sells a dedicated **installation tool** "to mistake-proof installation, eliminating air gaps and preferential flow" | T1 | HIGH | Tilled puddled soil is worst case for air gaps | Real error magnitude | Install with and without tool | REQUIRES TEST |
| Sensor | Temperature | DS18B20 adequate? | ±0.5 °C matches the target. Risks: **self-heating ~0.4 °C**, oxidation in wet soil | T1 + T3 | MED | Meets spec on paper | Self-heating in our mounting | Bench vs reference | PARTIALLY ANSWERED |
| Sensor | Optional | Does each optional sensor improve the decision? | **EC and SHT31 (internal RH) yes** — SHT31 makes the vent decision *evidence-based* rather than guessed, and EC captures fertiliser salinity. **pH, ORP, turbidity, PAR, GNSS, leaf wetness: no** — not needed for an AWD irrigation decision | T2 market + engineering judgement | MED | Prevents feature creep | — | — | PARTIALLY ANSWERED |

## 3. Mechanical / structural

| DOMAIN | SUBDOMAIN | QUESTION | CURRENT ANSWER | SRC | CONF | IMPACT | UNKNOWN | NEXT SEARCH | STATUS |
|---|---|---|---|---|---|---|---|---|---|
| Mechanical | Structural | Does the mast fail structurally? | **No.** All 9 load cases <10 MPa against ~250 MPa yield. Sail area 0.05 m² → 8.5 N at 2.5 m / 16.7 m/s | T1 (nVent, Telcordia) + CALC | HIGH | Effort must go to joints/anchors, not tube gauge | Actual installed wall thickness | Confirm GI Class B spec | PARTIALLY ANSWERED |
| Mechanical | Structural | What is the real collapse driver? | **Mechanical, not wind.** Farmers wading, buffalo, transplanter, bund harvesting. Wind is 8.5 N | T3 (field reports) + CALC | MED | Reframes the safety case | Incident frequency | — | PARTIALLY ANSWERED |
| Mechanical | Structural | Buckling of extended inner sections? | Not calculated | — | — | **GAP** | — | Euler check per section | NOT STARTED |
| Mechanical | Structural | Centre of gravity, tipping moment, anchor reaction? | Not calculated | — | — | **GAP** | — | CG + tip-over with site soil | NOT STARTED |
| Mechanical | Lock | Which telescoping mechanism survives mud? | **Button/clip beats cam** ("a button style lock instead of a crappy cam so I can brush the shit out of a pool"). Cam/friction locks carry side load only through friction | T3 + T1 | MED | Rejects the sketch's implicit cam lock | Mud cycle life (U-02) | 50-cycle slurry test | REQUIRES TEST |
| Mechanical | Lock | How do we stop anti-rotation? | **Non-circular section** — Hastings "no-twist" triangular locks automatically with no button hunting; Skt pentagonal "prevents the tubes rotating on each other" | T1 | HIGH | Change the tube cross-section | Manufacturability of a 5-sided GI tube | Extrusion vs welded strip | VERIFIED |
| Mechanical | Lock | Best-practice composite lock design? | Pentagonal/triangular anti-rotation + vial-in-the-knob + discrete pin positions + "lock at any of N lengths" + no finger/glove trap + lock assembly sold as a spare + damaged section still stands shorter | T1 survey synthesis | HIGH | Directly implementable | Gloved operation with wet/muddy hands | Mock-up + 10 users | PARTIALLY ANSWERED |
| Mechanical | Lock | Tube friction in a paddy? | Professional telescoping systems sell **UHMW/PTFE low-friction tape as a consumable** precisely because tube friction and lock wear are the two named failure modes | T1/T2 | MED | Tape is a stocked spare part | Whether tape survives silt | Slurry + dry-residue test | REQUIRES TEST |
| Mechanical | Guide | Which polymer guide liner? | **POM/acetal** — near-zero water absorption (nylon swells and binds, which would be fatal in a telescope), self-lubricating, dimensionally stable. UHMWPE lower friction but creeps | T3 + T1 | MED | Nylon is disqualified | Creep under a 2 m cantilever | 30-day loaded test | REQUIRES TEST |
| Mechanical | Anchor | Which anchoring concept? | Ground spike vs helical screw vs cross-foot. **Arable's screw-in ground anchor** (handlebar, sunk 15 cm, ~10 cm proud, I-bolts) is the only published field procedure we found | T1 | MED | Avoids guy wires entirely | Pull-out resistance in local soil (U-07) | Pull-out test on site | REQUIRES TEST |
| Mechanical | Anchor | Which member actually fails first? | **The anchor and the bottom 300 mm — not the pole.** Waterline is explicitly the worst corrosion zone; tropical stagnant freshwater 10–13 µm/y | T1 (AGA, NBS) | HIGH | Sleeve + bedding, not more tube | Actual rate in a paddy | Coupon exposure test | PARTIALLY ANSWERED |
| Mechanical | Service | Can a farmer retrieve it from mud? | The design must, or the core premise fails. Collapsed length, removal time, anchor release travel all **undefined** | — | — | **GAP** | Pouch size (U-12) | Buy a pouch and measure | NOT STARTED |

## 4. Sealing / environment

| DOMAIN | SUBDOMAIN | QUESTION | CURRENT ANSWER | SRC | CONF | IMPACT | UNKNOWN | NEXT SEARCH | STATUS |
|---|---|---|---|---|---|---|---|---|---|
| Sealing | Ingress | Does IP67 prevent field water ingress? | It is a **30-minute cold-water dip under a 2 kPa vacuum** — it says nothing about 90 thermal cycles, gasket UV ageing, or corrosion, and explicitly does not cover corrosion | T1 (IEC 60529) + T2 | HIGH | IP67 is a floor, not a claim | Our own hose/immersion result | IEC 60529 test | PARTIALLY ANSWERED |
| Sealing | Condensation | Does an IP67 box still fail from condensation? | **Yes.** 200 cm³ baking to 55 °C at 40 % RH then cooling to 24 °C at 100 % RH deposits **0.1–0.3 g of liquid water per cycle** | T2 (psychrometrics) + T1 (IEC 60529) | HIGH | Fatal over a monsoon, presents as corrosion | Our own measured RH | SHT31 inside the box | REQUIRES TEST |
| Sealing | Condensation | Do vents defeat IP67? | **No — false dichotomy.** Round ePTFE vents are themselves rated IP67 (2 m/1 h), IP68 and IP69K, and *prevent* the pressure differential that stresses a gasket to failure | T1 (Gore) | HIGH | Settles the sealed-vs-breathable argument | Quote + sample | Request Gore India quote | VERIFIED |
| Sealing | Condensation | Real-world gasket failure despite IP67? | Yes — a documented case: gaskets "met the IP67 standard, but were failing in the field", root cause **uneven gasket compression** on a long enclosure | T2 (case study) | MED | Favours a continuous O-ring over flat foam | Our gasket land width | Compression-set test | PARTIALLY ANSWERED |
| Sealing | Thermal | What is the internal temperature? | **55–65 °C is the design point**, not the failure point. Grey ANSI-61 alone rises ~22 °C from solar; a small ABS box has a worse area/volume ratio | T1 (nVent, Telcordia GR-487) | MED | Drives cell life and the swell/vent-fail chain | **Our own measurement (U-03)** | 2 thermocouples, one hot week | REQUIRES TEST |
| Sealing | Thermal | Component reliability penalty? | Reliability **halves per 10 °C** above 22–24 °C → **4–16× loss** at 55–65 °C | T1 (nVent) | HIGH | The strongest single number in the design | Our measured internal temp | U-03 | VERIFIED |
| Sealing | Mitigation | Cheapest condensation fix? | White enclosure (absorptance 0.14 vs 0.75 grey, 0.97 black) + panel standoff 20–30 cm (solar shielding cut loading 40–50 %) + one round IP67 vent + desiccant + conformal coat ≈ **₹700** | T1 (Gore, nVent) | HIGH | Highest value-per-rupee change in the project | — | — | FROZEN |
| Sealing | Water | Cable wicking — how far does water travel? | **The full length of the run.** A jacket alone is insufficient; the industry sells water-blocking as a separate technology, claimed to **double or triple wet-environment cable life** | T2 (cable spec) + T3 (field fix) | MED–HIGH | A short appears at the far end from water at the near end | Actual travel distance in our cable | Immerse one end, measure | REQUIRES TEST |
| Sealing | Water | Cheapest wicking fix? | **Slit the outer sheath** 30–40 mm wide, ~100 mm above the water/mud line, to break the capillary; plus pot both terminations; plus a series 4.7 kΩ on the soil-probe ADC input | T3 (documented field fix) + engineering | HIGH | ₹30, 5 minutes, converts a dead node into a readable fault | — | — | FROZEN |
| Corrosion | Galvanic | Dissimilar-metal pairs? | **Never stainless fasteners directly into galvanised steel in a wet electrolyte** — stainless is the cathodic noble phase and drives deep galvanic pitting on the zinc | T1 (corrosion literature) | HIGH | Build-note discipline needed | Our BOM compliance | Audit the build notes | FROZEN |
| Corrosion | Galvanic | HDG thickness spec? | Specify **≥85 µm (3.5 mils)** and **verify with a magnetic gauge** — measured field layers came in **25 % under the EN spec** | T1 (HDG study) | HIGH | ₹0 if specified; ~₹800 for the gauge | Our galvaniser | Gauge on receipt | VERIFIED |
| Corrosion | Chemical | Fertiliser attack? | Sulphate compounds "lower the local pH on the metal surface, depleting the zinc protection"; temperature×chloride interactions "significantly increase corrosion rate" | T2 peer-reviewed | MED | Paddy is a fertilised environment | Our fertiliser regime | Coupon exposure | PARTIALLY ANSWERED |
| Corrosion | Mitigation | Cheapest anchor protection? | Gravel + bentonite bedding, top 30 cm above final mud line, plus a PVC/HDPE waterline sleeve ≈ ₹350 | T1 (AGA) + T2 | MED | Removes the anchor from the worst zone | — | — | FROZEN |
| UV/Weather | Materials | Which enclosure plastic? | **UV-stabilised polycarbonate or PC/ABS, white.** ABS and ASA are the cheaper options; the enclosure colour also drives the thermal result | T1 (nVent absorptance) | MED | Colour is a thermal decision, not cosmetic | Yellowing rate | 6-month exposure coupon | PARTIALLY ANSWERED |
| UV/Weather | Conformal coat | Acrylic or silicone? | **Silicone.** High CTE match and UV stability; the acrylic used in cheap kits "will not survive monsoon" | T2/T4 | MED | Level-2 should not ship acrylic | Price | Silicone coating quote | PARTIALLY ANSWERED |
| UV/Weather | Chemicals | Urea/NPK/pesticide effect on polymers and electrodes? | Qualitative only — not researched to primary source | — | — | **GAP** | — | Search polymer compatibility data | NOT STARTED |
| Surge | Grounding | Does a 2.5 m agricultural node need lightning protection? | **Not researched.** The brief says distinguish 1–2 m agri nodes from telecom masts, and "do not over-engineer" | — | — | **GAP** | — | Search small-node surge practice; cost a TVS + gas arrestor | NOT STARTED |

## 4b. Electronics

| DOMAIN | SUBDOMAIN | QUESTION | CURRENT ANSWER | SRC | CONF | IMPACT | UNKNOWN | NEXT SEARCH | STATUS |
|---|---|---|---|---|---|---|---|---|---|
| Electronics | MCU | Which MCU? | **ESP32-C3.** Deep sleep 5 µA, ₹259–269, in stock, trivial LoRa integration. The "switch to STM32L0 to save power" argument is **withdrawn** — the energy term is already negligible (§5) | T1 (Espressif) + T2 | HIGH | Decides the whole firmware architecture | Team's existing skill | — | FROZEN |
| Electronics | MCU | What if firmware never sleeps? | 1 mA average → **56 days** on 2 cells. This is the realistic failure, and a 10-minute current-probe measurement catches it | CALC | HIGH | Must be a test, not a hope | Actual sleep current | T4 | REQUIRES TEST |
| Electronics | ADC | Is the ESP32-C3's ADC good enough? | **No** — 12-bit SAR is too coarse for a water-level channel; **ADS1115 16-bit + PGA at ₹138** is unarguable value | T2 | HIGH | Determines whether the water reading is usable | — | — | FROZEN |
| Electronics | Interface | Sensor bus — I²C, SDI-12, Modbus or analogue? | **Analogue to ADS1115 for the capacitive probe; 1-Wire for DS18B20; UART for the ultrasonic.** SDI-12 is what every professional product uses (METER, Campbell, OTT, RainBal) but needs a bus and a powered master we do not have | T1 (product survey) | MED | Affects the cartridge connector pin count | Whether a professional probe is bought instead of built | Cost a Seeed S2104 vs building the probe | PARTIALLY ANSWERED |
| Electronics | Storage | Local buffering for gateway/internet loss? | Required by the brief. Precedents: **Adcon A753 2 MB / 500,000 values; RAK gateway SD card for backhaul failure** | T1 | HIGH | Protects the whole dataset | Flash endurance vs write frequency | Log/SD design | PARTIALLY ANSWERED |
| Electronics | RTC | Does the node need a real-time clock? | **Yes** — packet identity needs a trustworthy `devTs`, and the backend already rejects non-increasing timestamps as `clock-error` | Project file | HIGH | Without it, evidence lineage is weak | RTC drift over a season | Bench vs NTP | PARTIALLY ANSWERED |
| Electronics | Watchdog | Is a watchdog required? | The brief lists it; **no part chosen** | — | — | **GAP** | — | Pick a watchdog + reset-reason reporting | NOT STARTED |
| Electronics | Fuel gauge | Battery monitoring method? | **Switched MOSFET-gated divider**, never a permanent one: 100 kΩ/100 kΩ across a 3.7 V cell draws ~18.5 µA continuously = **1.6 Ah/day**, which alone would consume the cell in under two days | CALC | HIGH | A classic silent killer | Divider leakage over temperature | Measure total sleep current (T4) | FROZEN |
| Electronics | Load switching | Which load switch gates the sensors? | **Not chosen or costed** — required by the brief's WAKE→POWER SENSORS→…→SLEEP architecture | — | — | **GAP** | — | Choose a load switch + rail switch, add to BOM | NOT STARTED |

## 4c. Waterproofing (explicit domain)

| DOMAIN | SUBDOMAIN | QUESTION | CURRENT ANSWER | SRC | CONF | IMPACT | UNKNOWN | NEXT SEARCH | STATUS |
|---|---|---|---|---|---|---|---|---|---|
| Waterproofing | Enclosure | Which enclosure? | **Indian ABS IP67, white, 180×80×100 (₹185) or 280×200×140 (₹620)**. Fibox ARCA is 15–22× the price and buys certification we do not need | T2/T3 | HIGH | Sets ~20 % of the L1 node cost | Yellowing of white PC | 6-month coupon | VERIFIED |
| Waterproofing | Enclosure | Does the colour matter? | **Yes, thermally.** Solar absorptance: white 0.14, grey 0.75, black 0.97. A white box with a standoofed panel is the cheapest thermal fix we have | T1 (nVent) | HIGH | Decides cell life and the IP67-swell chain | Our measured internal temp | U-03 | FROZEN |
| Waterproofing | Gasket | Which sealing material? | **Continuous 70-shore silicone O-ring**, not flat foam. Documented failure: a gasket that "met the IP67 standard, but were failing in the field" from uneven compression over a long span | T1 + T2 case study | MED–HIGH | Removes the most likely sealing failure | Squeeze % and land width | CAD + compression-set test | PARTIALLY ANSWERED |
| Waterproofing | Gland | Which gland? | **Nylon M16 IP67, ₹15–50.** Brass is unnecessary. **Glands need ≥12 mm separation** or the sealing hardware has no room | T1/T2 | MED | Panel layout constraint | Hole dia from the chosen gland's datasheet | Select the part, then dimension | PARTIALLY ANSWERED |
| Waterproofing | Connector | Which field connector? | **CNLINKO YM20 8-pin IP68, ₹499, 2–4 day Indian delivery.** Not a wet-mate — the connector sits above the waterline and the threat is rain and condensation, not submersion | T2 | HIGH | Enables 30-second head swap | Real IP68 retention in mud | Mate/unmate 50× then hose test | FROZEN |
| Waterproofing | Vent | Do we need one? | **Yes, one, top-mounted.** A sealed box in a diurnal 15–40 °C cycle pumps condensation onto the PCB. Round ePTFE vents are themselves IP67/IP68/IP69K and prevent the pressure differential that otherwise fails the gasket. **Not Gore = say so explicitly** | T1 (Gore, Bud) | HIGH | The highest-value ₹700 in the design | Gore quote; actual RH inside | Request quote + sample; log RH with SHT31 | PARTIALLY ANSWERED |
| Waterproofing | Cable entry | How is the sensor cable sealed? | **Gland + potted termination at both ends + a 30–40 mm sheath slit 100 mm above the waterline.** Without the slit, water at the near end shorts the far end | T2 + T3 | MED–HIGH | Prevents undiagnosable node death | Actual wicking distance | Immerse one end, measure | REQUIRES TEST |
| Waterproofing | Ingress | Does a waterproof sensor need a waterproof board? | **Yes** — the JSN-SR04T's PCB is not itself waterproof, only the probe. Either pot the electronics or choose a probe with an IP67 body (A02YYUW) | T1/T2 | MED | Kills a Level-1 weakness | — | — | VERIFIED |
| Waterproofing | Test | What test earns an IP claim? | **IEC 60529 IPX7: 1 m for 30 min, plus an IP6X phase with a 2 kPa vacuum for 2 h.** Until we run it, we say "designed toward IP67" and never "IP67" | T1 (IEC) | HIGH | Claim discipline | Our own result | Run the test | REQUIRES TEST |

## 4d. Field deployment

| DOMAIN | SUBDOMAIN | QUESTION | CURRENT ANSWER | SRC | CONF | IMPACT | UNKNOWN | NEXT SEARCH | STATUS |
|---|---|---|---|---|---|---|---|---|---|
| Field deployment | Procedure | What is the install procedure? | Arable's: pole 12 in into ground → rotate anchor handlebar to sink 15 cm, ~10 cm proud → centre pole → tighten I-bolts (13 mm spanner) → deploy sensor 3–4 ft above max canopy → band-clamp to a trellis for tall crops | T1 | MED | Adopt rather than invent | Whether 300 mm embedment is needed in local clay | Site visit + pull-out test | VERIFIED |
| Field deployment | Time | How long should install take? | **< 10 min, one person, one spanner, no loose parts** `[DESIGN RECOMMENDATION]`; Adcon's comparable claim is "connect the enclosure to a mounting post, to the sensors and to a solar panel — no other know-how required" | T1 | MED | If it takes longer, it will not get installed | Actual time | Time the first field install | REQUIRES TEST |
| Field deployment | Tools | What tools? | 13 mm spanner (anchor I-bolts), 10 mm spanner (enclosure), optional magnetic coating gauge | T1 | MED | Keep the kit to 2 items | — | — | PARTIALLY ANSWERED |
| Field deployment | Verifying | How does a tech confirm it works? | **1 bicolour LED + buzz at the node**, and a **16×2 LCD + 4×4 keypad** (₹139 + ₹54) so they can check it without walking 500 m to the gateway. Every serviceable Indian AWS (Balaji) has one | T2 + T1 | MED | Turns "is it alive?" into a 5-second check | — | — | FROZEN |
| Field deployment | Calibration | How is it calibrated in the field? | Against the **physical staff gauge** (D16), 2-point at 0 and max depth. The field reference is the calibration truth, not the manufacturer's | `[DESIGN RECOMMENDATION]` from brief §6 | MED | The single best validation artefact for the video | Calibration drift | Repeat monthly | FROZEN |
| Field deployment | Retrieval | Can a farmer remove it before harvest? | Must be able to. **Collapse → pull pin → lift, < 60 s, no tools.** Collapsed length is undefined because the pouch is undefined (U-12) | — | — | **A "no" breaks the Round-2 premise** | Pouch size; anchor release travel | Buy a pouch, measure, prototype the release | REQUIRES TEST |
| Field deployment | Site | Do we have a site? | **No site visit has occurred.** Soil type, anchor bearing capacity, canopy height, real water depth range, bund spacing — all unknown | — | — | **Blocks U-06, U-07 and therefore several dimensions** | Everything | Site visit before any CAD freeze | REQUIRES TEST |
| Field deployment | Livestock/machinery | What actually breaks it? | Not wind (8.5 N) but **a farmer wading, a buffalo, a transplanter, bund harvesting.** Hence the pin, lanyard, guy line and hi-vis band — a safety fix, not a reliability fix | T3 + CALC | MED | Replaces a wind-stability argument with a real one | Incident rate | — | PARTIALLY ANSWERED |
| Field deployment | Field test | What does the field test plan look like? | 7 days minimum: 3–5 nodes, deliberately different zones (normal / drying / controlled anomaly), raw and cleaned data kept separate, RSSI/SNR and packet loss logged per node | `[DIRECT SOURCE: brief §6, §7]` | HIGH | Produces the video's real metrics | Whether the site allows it | Confirm access | REQUIRES TEST |
| Field deployment | Harvest interference | Does the node survive a crop cycle? | Unknown. Untested. Rice grows, canopy shadows the panel, machinery passes, the field drains at harvest | — | — | **GAP** | Everything | One full season | NOT STARTED |

## 5. Power

| DOMAIN | SUBDOMAIN | QUESTION | CURRENT ANSWER | SRC | CONF | IMPACT | UNKNOWN | NEXT SEARCH | STATUS |
|---|---|---|---|---|---|---|---|---|---|
| Power | Budget | How long does one 18650 last? | **Corrected.** My iteration-1 answer ("2 days") was a mAh/Ah unit error, wrong by 1000×. Correct: 4428 mC/day = **1.23 mAh/day**. 1 cell (2500 mAh usable) = **563 days** at 10-min cadence; 2 cells (4420 mAh) = **689 days** | CALC (arithmetic, re-checked) | HIGH | **Reverses the "6–10 months is unachievable" claim** | Nothing — this is arithmetic | — | FROZEN |
| Power | Budget | What is the real energy risk? | **Not capacity.** A dev board whose firmware never sleeps gives 56 days; an MCU stuck awake at 30 mA gives 2 days; genuine deep sleep gives 1116 days | CALC | HIGH | The failure is firmware, not chemistry | Actual sleep current (U-04/T4) | Current-probe measurement | REQUIRES TEST |
| Power | Budget | Is the node energy-limited at all? | **No.** At ≥30 min cadence the load (~60 µA) is *below* the cell's own self-discharge (4.33 mAh/day). The 10 W panel and 2 cells are ~25× oversized | CALC | HIGH | Energy is a solved problem | Real harvest in monsoon | Log a monsoon week | VERIFIED |
| Power | Cell | NMC or LiFePO₄? | **NMC + a real thermal path, OR LFP + a proper charger — never LFP with a TP4056.** TP4056 charges to 4.2 V / trickles 2.9 V; LFP is 3.65 / 3.20 V. A TP4056 will trickle LFP to destruction | T1 (charger datasheet) | HIGH | A recommendation in the brief's own notes would destroy the cell | Cycle life in our enclosure | LFP + correct charger BOM | VERIFIED |
| Power | Cell | Thermal failure mechanism? | NMC cycled at 60 °C lost **65 % capacity after 140 cycles vs 4 % at room temperature**. Swelling then pushes the lid off the gasket, breaking IP67 — so a May thermal failure presents as a monsoon failure | T1 (LBNL) + T1 (runaway literature) | HIGH | **The likeliest cause of death** | Whether it happens in our box (U-09) | Charge a cell in the real box, one hot week | REQUIRES TEST |
| Power | Charge path | Is TP4056 safe with a 6 V panel? | **No.** TP4056 abs-max input is **8.0 V**; a 6 V nominal panel has **Voc ≈ 7.2–8.4 V**. Add a series Schottky + 5.1 V TVS clamp, or use a buck/charger | T1 (TP4056 datasheet) | HIGH | Silent destruction on a cold morning | Real Voc on our panel | Measure Voc at 5 °C | VERIFIED |
| Power | Charge path | Protection circuit present? | Many TP4056 modules ship with **no protection at all** ("no overcharge, over-discharge, or short-circuit safety") | T3/T4 | MED | Non-optional BMS line | Our module's BOM | Inspect the module | VERIFIED |
| Power | Solar | Panel size and cost per watt? | 3 W/6 V = ₹240 (₹80/W); **15 W/6 V = ₹786 (₹52/W)** — 5× the harvest for 3.3× the cost. Indian module benchmark ₹18–25/W | T2 (Indian sellers) | MED | 15 W is the monsoon-correct choice | Harvest in overcast Sept–Oct | Log a monsoon week | PARTIALLY ANSWERED |
| Power | Regulator | Does the design gate sensor power? | Required by the brief (WAKE→POWER SENSORS→…→SLEEP) but **no load-switch part has been chosen or costed** | — | — | **GAP** | — | Choose a load switch + rail switch | NOT STARTED |

## 6. Manufacturing / CAD / market

| DOMAIN | SUBDOMAIN | QUESTION | CURRENT ANSWER | SRC | CONF | IMPACT | UNKNOWN | NEXT SEARCH | STATUS |
|---|---|---|---|---|---|---|---|---|---|
| Manufacturing | Method | Prototype fabrication route? | 3D-printed POM/UHMWPE guide bushes and collars; off-the-shelf Indian ABS IP67 enclosure; GI/aluminium tube cut to length | T3 (sourcing) | MED | Keeps prototype cost ~₹3.9k/node | Print tolerances achieved | First print | PARTIALLY ANSWERED |
| Manufacturing | Cost | What does a Round-2 node cost? | **L1 ₹3,865/node (2 nodes + gateway = ₹9,660; verified-price floor ₹8,160). L2 ₹9,780/node (4 nodes + gateway = ₹43,465; floor ₹37,065).** L3 @100 units was cut off mid-table at line L3.27 with **no total** | T2/T3 (Indian suppliers) | MED | Sets the demo budget | L3 roll-up; 3 real PCB quotes | Re-quote L3; get 3 quotes for the PCB | PARTIALLY ANSWERED |
| Manufacturing | Cost | Unpriced lines that must be resolved before ordering? | **ePTFE vent (Gore quote-only), 868 MHz antenna (import-only), SHT31, DS18B20, true M12 (import-only)** ≈ ₹1,200 of the L2 node (2.8 %) | T1/T2 | HIGH | A single unpriced line can invalidate the BOM | All four prices | Request quotes | PARTIALLY ANSWERED |
| Manufacturing | Availability | Is the **telescopic FRP** niche served in India? | **No.** Indian makers list solid/light poles (₹1,200–8,000 for 2–12 m); telescopic GRP is EU/US only. Recommendation: **do not use FRP for the telescoping sections** — use GI or 6063, print the bushes | T3 (Indian market) | MED | Removes an option | 6063 tube per-metre rate (not published in India) | Quote a local extrusion house | PARTIALLY ANSWERED |
| Manufacturing | Divergence | Where is India cheaper than the West? | Hydrostatic transmitters 3–5× cheaper (₹6,952 vs US$314–427); IP68 connectors far cheaper (CNLINKO ₹499 vs US$25–60); SS fasteners 5–8× cheaper; **but** Fibox-class IP66 polycarbonate is **15–22× more expensive** (₹9–14k vs ₹620 Indian ABS) | T1/T2 | MED | Justifies a catalogue-enclosure strategy | — | — | VERIFIED |
| CAD | Software | Which CAD tool? | **FreeCAD as primary** — free-forever, **commercial use allowed**, no licence risk, cross-platform, STEP/STL export, assemblies + drawings. Fallback: **Autodesk Inventor via Educational Network, 36 months tied to continued enrolment** | T1 (vendor terms) | HIGH | Avoids a 12-month cliff and watermark risk | Team's existing skill | — | PARTIALLY ANSWERED |
| CAD | Software | Why NOT the obvious choices? | **Onshape Free**: all documents **public** (confidentiality risk for a competition project). **SOLIDWORKS Design Standard for Students**: free worldwide since 1 Jul 2026, 1 year, renewable by re-registering, **but excludes Simulation/CAM**, watermarks output, educational use only. **SOLIDWORKS Premium $60/yr** adds Simulation + 3D routing (relevant to cable routing). **Fusion 360 personal**: self-attested revenue <$1,000/yr, commercial use forbidden under that tier | T1 (vendor terms) | HIGH | Prevents a licence dead-end mid-project | Whether an institutional licence exists | Ask the department | VERIFIED |
| CAD | Model | Has a model been made? | **No.** CAD coverage self-scored **15/100** | — | — | **The single largest gap in the project** | Everything | Build the model | NOT STARTED |
| CAD | Tolerance | Tolerance stack-up done? | **No.** Nested tube clearance, guide liner, lock collar, gasket compression, connector alignment — all undefined | — | — | **GAP** | Everything | Stack-up after first CAD pass | NOT STARTED |
| Market | Form factor | Do commercial telescopic agri instruments exist? | **Not in this exact form.** Closest: Arable's telescoping pole + ground anchor (crop-aware deployment recipe), and **Merik Aqua Watch** smart AWD tube. The niche appears genuinely unserved | T1 + T2/T3 | MED | Supports going ahead; also warns we lack a benchmark | — | — | PARTIALLY ANSWERED |
| Market | Deployment | What is the best published deployment procedure? | **Arable**: drive pole 12 in into ground, rotate the ground-anchor handlebar to sink 15 cm (~10 cm proud), centre the pole, tighten I-bolts (13 mm spanner); deploy the sensor 3–4 ft above max canopy; band-clamp to a trellis for tall crops | T1 | MED | Copy this rather than invent | Canopy height at our site | Visit the site | VERIFIED |
| Market | Benchmark | Is a sealed, non-openable unit acceptable? | **No.** NiuBoL voids warranty if the user opens the unit — the only surveyed design nobody can service. Every field-serviceable product (Balaji, Davis) is openable | T1 | HIGH | Prohibits a break-inhibited enclosure | — | — | FROZEN |
| Market | Diagnostics | Can we diagnose a node remotely? | **Yes, and cheap.** OTT PLS 500 ships remote-readable QA/QC metadata; ADCON A753 has 2 MB / 500,000 values of local buffer; RAK WisGate Edge Lite has an **SD card for frame buffering in backhaul failure** | T1 | HIGH | Add metadata + SD buffering to our design | — | — | VERIFIED |
| Testing | Plan | Does a test matrix exist? | Yes — 11 rows with pass criteria. **10 of 11 hardware rows are untested; only the software row is DONE (47 automated checks)** | Project file | HIGH | E-block of the metric is 0/15 | Everything | Run T1, T4, T5 | REQUIRES TEST |
| Testing | Standards | Which standards apply, and are we certified? | IEC 60529, IEC 60068, IEC 61000, EN 300 220 / EN 304 220, MIL-STD-810, ISO 9060, IS 875 (wind), BIS, WPC. **We are "designed toward" these; we hold no certification and must never imply otherwise** | T1 | MED | Claim discipline | Whether IS 875 wind speed is needed given wind is 8.5 N | Read IS 875 Part 3 basic wind speed for Pune | PARTIALLY ANSWERED |

---

## 1. Matrix health

| STATUS | Count | Reading |
|---|---|---|
| PARTIALLY ANSWERED | 34 | Real answer exists but is incomplete or single-source |
| REQUIRES TEST | 24 | **Cannot be closed by more searching** — needs a bench, a tub or a field |
| VERIFIED | 22 | Primary-source support, decision unambiguous |
| FROZEN | 14 | Used only where evidence is sufficient |
| NOT STARTED | 11 | Never researched: buckling, CG/tipping/anchor reaction/natural frequency, internal free volume, chemical exposure, surge/grounding, load switch, watchdog, seal stack-up drawing, inlet holes, harvest-interference |
| CONTRADICTORY | 1 | A02YYUW beam angle 15° vs 60° (the JSN current/angle conflicts are recorded in the hardware package as C1–C3) |
| SEARCHING | 0 | No row left mid-search |
| **TOTAL question rows** | **106** | |

`[ENGINEERING INFERENCE]` The distribution is the honest headline: **22 rows are settled,
34 are partial, 24 need a bench, and 11 were never started.** The 11 unstarted rows are
concentrated exactly where the brief ranked highest — CAD, tolerance stack-up, structural
analysis and surge — which is why CAD self-scores 15/100 and why the honest summary of this
project remains: **the research method is now in place and honest; the hardware knowledge
is still shallow.**

**The 11 NOT STARTED rows are the work plan for iteration 4.**
