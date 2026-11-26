# AGRI-GRID V2 — Unknown Register & Research Coverage Scorecard

Companion to `AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md`. Numbers here are deliberately
unflattering: the point is to expose what we do not know, not to look complete.

---

## 1. Unknown register

Priority: **P1** = blocks the Round 2 build, **P2** = blocks a claim in the video,
**P3** = good to know.

| # | Question | Why unknown | Why it matters | How to resolve | Physical test? | Effort | Priority |
|---|---|---|---|---|---|---|---|
| U-01 | **Does AGRI-GRID fall under Table II (500 mW e.r.p.) or Table I (25 mW e.r.p.) of G.S.R. 853(E)?** | Table-II parameters were read from a secondary source, not the gazette PDF | Decides permitted TX power and therefore expected range. Highest-value single unknown | Read the gazette text; confirm with a WPC spectrum consultant | No | 2 h | **P1** |
| U-02 | **Will the telescopic joints bind in paddy silt?** | No published mud test for any telescopic mechanism exists; we searched and found none | If they bind, the farmer cannot retrieve the node, and the core premise fails | Build 1 joint, cycle it 50× in saturated clay slurry with dried residue | **YES** | 1 day | **P1** |
| U-03 | What is the **actual internal temperature** of a sealed ABS box with a standoofed panel at 0.8–2.0 m in Pune in May? | We have the nVent/Telcordia basis but not our own geometry | Sets cell life, component reliability and the IP67-vs-swell interaction | Log 2 thermocouples in the real box through one pre-monsoon week | **YES** | 1 day + a week of wait | **P1** |
| U-04 | Is the ultrasonic **actually** unreadable in paddy, or does a stilling well + 2 W face heater fix it? | Both candidate sensors have documented condensation failures; the heater fix is industrial practice, not field-proven for these parts | Decides the primary water channel (ultrasonic vs ₹24k radar) | Stilling well + heater in a real tub with duckweed, foam and nightly condensation | **YES** | 1 day | **P1** |
| U-05 | Actual LoRa range through a **rice canopy** at 868 MHz | No published path-loss measurement for 865–867 MHz in a standing rice crop | Every range claim in the video | 50/100/200/400/800 m range test at two canopy stages | **YES** | 1 day per canopy stage | **P2** |
| U-06 | Is the **water depth in a real paddy plot** even in the 0–20 cm band the brief assumes? | Never verified on a site | If fields are ~10 cm, the 21–25 cm blind zone matters far less and the whole water-channel debate softens | Measure 10 points on a real plot | **YES** | 2 h | **P1** |
| U-07 | Soil type and **anchor bearing capacity** at the site | No site visit | Gates the anchor design, pull-out force and tip-over margin | Site visit + a pull-out test on a real anchor | **YES** | 0.5 day | **P1** |
| U-08 | **Flex-cycle life** of the segmented cable + service loop | No published cycle data for this geometry | Determines whether the design survives a season of deployments | 500 extension/retraction cycles, count failures | **YES** | 1 day | **P2** |
| U-09 | Does a **4.2 V NMC cell at 55–65 °C** actually swell enough to break the gasket, as the evidence chain in the corrections file predicts? | Chain is inferred from LBNL cycle data + enclosure thermal basis, not observed in our design | This is the predicted cause of death; if true, a 2 mm lid clearance change prevents it | Charge a cell in the real box through one hot week and measure lid gap + cell diameter | **YES** | 1 day + a week | **P1** |
| U-10 | **LoRa payload budget** at 500 mW e.r.p. / Table II duty cycle with the DD-17 metadata added | We know the airtime formula, not the final payload size | Sets SF and reporting cadence | Size the real payload and compute airtime | No | 1 h | **P2** |
| U-11 | Whether the **jaw/thread on the sensor cartridge** can be made repeatable enough to hold IP67 after 50 swaps | Manufacturing, not physics | DD-01 depends on it | Print 5 cartridges, swap each 10×, hose-test | **YES** | 1 day | **P2** |
| U-12 | **Pouch/carry dimensions** for the collapsed instrument | We have no bag | Gates the collapsed-length dimension | Buy a soft pouch, measure | No | 1 h | **P3** |
| U-13 | Does the **capacitive soil probe** hold calibration through a season of puddling and fertiliser | No season-long data for this part in this soil | ±3 % target is a vendor claim, not ours | Weekly comparison against a gravimetric reference | **YES** | Season-long | **P2** |
| U-14 | **Mosquito larvae / spider webs / rodent** damage to the vent tube and cable entry | The failure is obvious; no rate is published | Vent clog is a real recurring field liability | Leave one instrument out for a month and inspect | **YES** | passive | **P3** |
| U-15 | Whether **ETA** is needed for a hackathon demo at all, and who signs the self-declaration | Regulatory process, not engineering | Blocks procurement/institutional deployment, not a bench demo | Email the WPC Saral Sanchar portal | No | days | **P3** |

**STOP SEARCHING — THESE CANNOT BE ANSWERED BY ANY AMOUNT OF INTERNET RESEARCH:**
U-02, U-03, U-04, U-05, U-06, U-07, U-08, U-09, U-11, U-13, U-14. All require the physical
node in real mud under a real monsoon sky. Any plan that assumes otherwise is fiction.

---

## 2. Research coverage scorecard

Scored /100. **Nothing here is 100, and nothing is presented as if it were.**

| Domain | Score | Why it is not higher |
|---|---|---|
| **Mechanical** | 55 | We have a first-pass structural calculation (§3 of the corrections file) and a real decision on joints, but **no CAD, no tolerance stack-up, no drawings, and no FEA**. Torsion, buckling of the extended inner sections, and the natural frequency of the assembly are all unexamined. |
| **Electronics** | 40 | Architecture and part choices are made, but **no schematic, no PCB, no firmware, and no current measurement on real hardware**. Every current figure in the energy budget is datasheet-derived, not measured. |
| **Sensor** | 60 | Candidates chosen with real evidence, and the two ultrasonic failures are documented. But **no calibration data of our own**, no repeatability study, and the primary-vs-redundant choice (ultrasonic vs radar) is still open. |
| **Waterproofing** | 65 | The architecture is decided with cited evidence, the ingress chain is enumerated, and the condensation mechanism is quantified. **No IP test performed**; no IP67 or IP69K claim is yet earned. |
| **Corrosion** | 55 | Mechanism, rates and isolation methods are cited; the anchor is identified as the weak member. **No salt/fertiliser exposure test, no measurement of our own galvanising.** |
| **Power** | 70 | The budget is now correct and the thermal failure chain is the central finding. Missing: **measured sleep current, measured harvest over a monsoon week, and the charge-path fix is designed but not built.** |
| **RF** | 60 | Regulation is read from the gazette for Tables I/III/IV, the e.r.p. vs EIRP distinction is correct, and the channel plan is right. **Table II unverified, no range measurement, no APC design.** |
| **Manufacturing** | 35 | Indian sourcing and prices are researched and the two prototype architectures are costed. **No fabrication has happened, no tolerance has been achieved, no print/CNC time measured.** |
| **CAD** | 15 | Only a file-hierarchy sketch. **No CAD software chosen, no model, no drawings.** This is the largest single gap in the project. |
| **Standards** | 50 | IEC 60529, EN 300 220, EN 304 220, MIL-STD-810 and ISO 9060 are identified as applicable, and we are explicit that "designed toward" ≠ certified. **No standard has been read end-to-end, and no test has been performed to any of them.** |
| **Field deployment** | 30 | Installation procedure and anchor method are designed and the crew/pouch constraints are named. **Never performed. No site visit. No installation time measured.** |
| **Testing** | 45 | An 11-row test matrix exists with pass criteria, and the backend side is genuinely tested (47 automated checks). But **10 of 11 hardware rows are untested** — the only completed row is software-side. |
| **Market** | 65 | ~45 real products across 8 categories with prices, IP ratings, power, serviceability and an explicit AGRI-GRID lesson per product. Weakest on **paddy-specific AWD water-depth systems** and on **telescopic agricultural** products specifically — that niche appears unserved. |

### Overall research completeness: **48/100**

`[ENGINEERING INFERENCE]` The distribution is informative and not flattering: **knowledge
of the market, the regulation and the failure modes is strong (60–70); knowledge of our
own hardware is weak (15–45).** That is the correct order in which to be ignorant at the
start of a build — you want to know the hazards before you cut metal — but it is also a
statement that the project is currently at the end of the research phase and the
beginning of the build phase. The honest headline is: **we know what will kill this and
we have not yet built anything.**

---

## 3. What the adversarial pass actually found, in priority order

`[EVIDENCE]`-backed findings that would each independently kill the project as originally
specified:

1. **Condensation inside a "sealed" IP67 box** — 0.1–0.3 g of water per thermal cycle;
   component reliability cut 4–16× above the 25 °C/60 % RH threshold. Fix ≈ ₹700.
2. **Cell thermal destruction at 55–65 °C internal** — 65 % capacity loss after 140
   cycles at 60 °C, then swelling that breaks the IP67 gasket and lets water in. The
   failure will *look* like a monsoon failure but occur in May.
3. **The charge path** — TP4056 abs-max 8.0 V against a panel Voc of 7.2–8.4 V.
4. **Both ultrasonic sensors have documented condensation failures** in exactly this duty
   cycle, including a DFRobot forum report of the replacement part being "useless".
5. **Published ultrasonic instability in shallow open water is ±7 cm (±15 %)** — for a
   5–15 cm paddy that is a 50–140 % error.
6. **The regulatory classification (Table I vs II)** — a 20× swing in permitted power.
7. **Cable wicking** — a short at the far end from water at the near end, undiagnosable.
8. **The anchor and the bottom 300 mm of mast**, not the pole, are the corrosion-critical
   member — the waterline is explicitly the worst corrosion zone.
9. **Accidental collapse is a safety failure**; wind is irrelevant (8.5 N). The drivers
   are farmers, buffalo and machinery.

`[ENGINEERING INFERENCE]` Nine of these nine have a mitigation costing under ₹700 that a
student team can build this week. **The design is not in trouble. The design was just
undisciplined about telling the truth with numbers, which this file is for.**
