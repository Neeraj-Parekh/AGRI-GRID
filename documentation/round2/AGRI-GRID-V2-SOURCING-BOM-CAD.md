# AGRI-GRID V2 — India Sourcing, Three-Level BOM, CAD Tooling & Market Benchmarks

Material that **was researched but never written into a project document** is collected
here (brief §27, §33, §34, §35, §36). Prices are INR incl. GST unless stated. Source
tiers: T1 manufacturer/Indian supplier official · T2 authorised distributor/established
seller · T3 IndiaMART/TradeIndia/aggregator · T4 blog/derived-from-kg estimate.

**Hard rule honoured throughout: no invented price.** Where none exists the line reads
`NOT FOUND` / `IMPORT ONLY — NO INR PRICE`. `⚠` marks a line excluded from the
"verified-price floor".

---

## 1. India sourcing — the lines that decide the design (brief §35)

| Category | Part | Price | Tier | Note |
|---|---|---|---|---|
| Mast | GI pipe Class B 20 / 25 / 32 / 40 / 50 mm | ₹108 / 133 / **173** / 191 / 266 per m | T3 | 32 mm is the Round-2 choice |
| Mast | Aluminium 6063 round bar 25 mm | ₹234–350 per kg | T3 | **No Indian supplier publishes a 6063 tube per-metre rate** — only plate and bar. A prototype must quote a local extrusion house and eat the min-bill |
| Mast | FRP/GRP pole, 2–12 m | ₹1,200–8,000 | T3 | **The telescopic FRP niche is unserved in India.** Recommendation: do not use FRP for telescoping sections |
| Fasteners | SS 304 socket-head M3–M52 | ₹10/pc (MOQ 50) | T3 | 5–8× cheaper than Western distributors |
| Fasteners | Brass M3/M4 heat-set insert | **₹2.30 / ₹3.80** | T2 | 3×4 / 4×6 mm |
| Enclosure | **ABS IP67 180×80×100** | **₹185** | T3 | Level-1 choice |
| Enclosure | **ABS IP67 280×200×140** (Argt Solutions, **Pune**) | **₹620** | T3 | Level-2 choice; separate battery compartment |
| Enclosure | ABS IP67 240×200×100 heavy | ₹1,150 | T3 | gateway |
| Enclosure | Fibox ARCA-class PC | **₹9,000–14,000 (₹105–162 US$)** | T2 | **15–22× the Indian ABS equivalent.** Fibox buys NEMA 4X / UL / IK10 / lifetime gasket — not needed for a hackathon |
| Connectors | **CNLINKO YM20 8-pin IP68** (socket+plug) | **₹499 ex / ₹589 incl** | T2 | Mumbai stock, ships 24 h. The serviceability workhorse |
| Connectors | True Hirose/Amphenol/TE M12 A-coded IP67 | **IMPORT ONLY** | — | US$25–60 equivalent. **Do not pay for wet-mate** — the connector sits above the waterline |
| Glands | Nylon PG7–PG48 IP67/IP68 | **₹15 (MOQ 100)** | T1 | Power Connect India, Faridabad |
| Glands | M12 nylon, 3–6.5 mm | ₹20 | T3 | |
| Gaskets | EPDM sheet 60/65 Shore A | ₹1,040–1,127 per m² | T2 | Zenith Rubber, Mumbai |
| Gaskets | Silicone ring gasket | ₹11 | T3 | cheaper than EPDM for an O-ring land |
| Liners | **POM/acetal rod 6–150 mm** | **₹200–350/pc** | T3 | the guide-bush material (nylon swells and binds) |
| Liners | PTFE / UHMWPE rod | ₹100/kg / ₹350/pc | T3 | UHMWPE creeps under a 2 m cantilever |
| **Vent** | **Gore ePTFE protective vent** | **NOT FOUND — quote-only, incl. India** | T1 | Mumbai office +91 22 6768 7000; "Order a Sample". **Request the quote and a free sample before ordering anything else** |
| Power | 18650 DMEGC 2600 mAh | **₹112** | T2 | 4× cheaper than a Molicel P30B, but a much lower-spec cell |
| Power | 21700 4500 mAh | ₹145 | T2 | +73 % energy for +29 % cost — check enclosure volume first |
| Power | 1S BMS + protection | ₹46 | T2 | **non-optional in a rice paddy** |
| Power | TP4056 module | ₹38 | T2 | **abs-max input 8.0 V vs a 6 V panel's 7.2–8.4 V Voc** |
| Power | **Solar 3 W/6 V** | **₹240 (₹80/W)** | T2 | |
| Power | **Solar 15 W/6 V** | **₹786 (₹52/W)** | T2 | **the single most consequential upgrade** |
| Radio | **RFM95W 868 MHz** | **₹676** | T2 | buy the **-868S2 band-limited** part |
| Radio | SX1276 868 MHz | ₹583 | T3 | |
| Radio | SX1278 / Ra-02 433 MHz | listed, price not rendered | — | **wrong band for India** |
| Radio | E32-868T30D | ₹1,925 | T2 | |
| Radio | 868 MHz helical/whip with SMA | **IMPORT ONLY** | — | EU €1.70–113. Genuine sourcing gap. An **FPC antenna on the PCB is the practical answer** |
| Radio | Milesight UG65 gateway (IN865 listed) | **₹46,214–55,100** | T2 | an Indian distributor stocks it |
| Radio | RAK WisGate Edge Lite 2 (IN865) | **₹20,789 ex-GST** | T2 | **IP30 — indoor only**, needs a shelter |
| MCU | **ESP32-C3 SuperMini** | **₹259–269** | T2 | |
| MCU | ESP32-S3 DevKit N16R8 | ₹249–1,040 | T2 | |
| MCU | STM32L0/L4 board in India | **NOT FOUND** | — | the Indian market is overwhelmingly ESP32/Arduino |
| Sensor | **DFRobot A02YYUW** IP67, 3–450 cm, UART | **₹2,254** | T2 | 3 cm blind spot, 1 m sealed cable. **But see contradiction C7: the datasheet says a 60° reference angle, not 15°** |
| Sensor | JSN-SR04T | ₹225–581 | T2 | 20–25 cm blind zone, non-waterproof PCB |
| Sensor | Hydrostatic 0–1 m, 4–20 mA, SS316 | **₹6,952** (Nishka, Nashik) | T1 | **3–5× cheaper than the West, but 4–20 mA draws ~20 mA continuously — unusable here** |
| Sensor | 80 GHz radar | ₹24,190 (Nishka) | T1 | 4× overspend for 0–30 cm |
| Sensor | Capacitive soil moisture 3.3 V | **₹52** | T2 | |
| Sensor | ADS1115 breakout / bare IC | ₹138 / ₹144 | T2 | ESP32-C3's 12-bit SAR is too coarse |
| Sensor | 16×2 LCD + 4×4 keypad | ₹139 + ₹54 | T2 | Balaji's Indian AWS has both; lets a tech verify a node on site without a laptop |
| Field | HDPE 40 mm PLB duct | **₹50/m** | T3 | the stilling/access tube |
| Field | PVC 40 mm garden pipe | ₹95/m | T3 | HDPE is cheaper and far more robust |
| Field | Helical ground anchor | **IMPORT ONLY** | — | **no Indian manufacturer publishes a rate.** Concept B (screw-in ground anchor) is also import-led |

**Three genuine sourcing gaps, all in the sensor/vent/anchor band, all of which are
consequence-bearing: the ePTFE vent, any 868 MHz antenna, and any helical anchor.**

---

## 2. Three BOM levels (brief §36)

### LEVEL 1 — cheapest working prototype (2 nodes + 1 gateway)
Per node **₹3,865** · gateway **₹1,930** · **TOTAL ₹9,660** · verified-price floor **₹8,160**
· declare +20 % contingency → **₹11,590**

| Line | Part | Qty | ₹ | Tier |
|---|---|---|---|---|
| L1.1 | GI Class B 25 mm, 1.5 m | 1.5 m | 200 | T3 |
| L1.2 | GI Class B 20 mm, 0.9 m | 0.9 m | 97 | T3 |
| L1.3 | 3D-printed POM collar + cam latch | 1 set | 150 | T4 build cost, **not a purchase** |
| L1.4 | ABS IP67 180×80×100 | 1 | 185 | T3 |
| L1.5 | Nylon gland M12 | 2 | 40 | T3 |
| L1.6 | Brass M3 insert | 4 | 10 | T2 |
| L1.7 | SS 304 M3 fixings | 1 kit | 30 | T4 |
| L1.8 | EPDM gasket strip 2 mm | 1 | 60 | T4 |
| L1.9 | JSN-SR04T | 1 | 400 | T2 (₹225–581 band) |
| L1.10 | ADS1115 breakout | 1 | 138 | T2 |
| L1.11 ⚠ | DS18B20 probe | 1 | 150 | **NOT FOUND** |
| … | remainder: ESP32-C3, RFM95W, 18650 ×2 + BMS, TP4056, 3 W panel, antenna ⚠, wiring, printed parts | | ~1,600 | mixed |

**What Level 1 explicitly does NOT prove** (its own source says so, and it is correct):
IP67 does not survive a real monsoon with an acrylic coat; the 20 cm blind zone cannot
read a near-full stilling well; **there is no pressure-equalising vent, so condensation
inside the enclosure is a certain failure**; and the SR04T's PCB is not itself waterproof.

### LEVEL 2 — robust field prototype (4 nodes + 1 gateway)  ← **RECOMMENDED**
Per node **₹9,780** (of which ⚠ ₹1,200 unverified/import) · gateway **₹4,345** ·
**TOTAL ₹43,465** · verified-price floor **₹37,065** · +20 % → **₹52,160**

| Line | Part | Qty | ₹ | Tier | Why it is in Level 2 |
|---|---|---|---|---|---|
| L2.1 | **GI Class B 32 mm, 2.0 m** | 2 m | 346 | T3 | carries the 2 m mast + panel + 2 cells |
| L2.2 | **Al 6063 tube 25 mm, 2.4 m** (2 inner) | 2.4 m | 300 | ⚠ T4 derived from ₹280/kg | **the most important mechanical upgrade** — GI-on-GI gallics and binds after ~30 wet cycles; Al-in-GI does not |
| L2.3 | SS 304 guide tube 25 mm, 1.0 m | 1 m | 120 | ⚠ T4 | a rigid datum so the probe cannot be knocked out of alignment |
| L2.4 | **POM guide bushes, 4 off** | 4 | 180 | T3 | near-zero water absorption; nylon would swell and bind |
| L2.5 | SS 304 **M4** cap screws + nylocks | 1 set | 400 | T3 | M3 in 304 is a known fatigue point in a 2 m monsoon mast |
| L2.8 | **ABS IP67 280×200×140** | 1 | 620 | T3 | battery in a **separate compartment** so a leaking cell cannot kill the node |
| L2.10 | **CNLINKO YM20 8-pin IP68 pair** | 1 pr | 900 | T2 | **the biggest serviceability win** — unplug the whole sensor head in 30 s |
| L2.11 | **A02YYUW** | 1 | 2,254 | T2 | 3 cm blind zone vs 20 cm; IP67 body; IPEX/UART |
| L2.13 ⚠ | SHT31 | 1 | 250 | **NOT FOUND** | makes the **vent decision evidence-based** — you can measure RH inside and prove the vent works |
| L2.22 | **Solar 15 W/6 V** | 1 | 786 | T2 | ₹52/W vs ₹80/W and 5× the harvest; in an overcast Sept–Oct Pune monsoon 3 W dies and 15 W keeps reporting |
| L2.24 ⚠ | **ePTFE breather vent** | 1 | 400 | **NOT FOUND (Gore quote-only)** | **a sealed IP67 enclosure without a vent is a condensation generator** |
| L2.25 | Conformal coat, acrylic | 0.35 | 150 | T3 | still acrylic — see L3.21 for the silicone upgrade |
| L2.27 | **HDPE 40 mm, 1.5 m** | 1.5 m | 80 | T3 | the stilling/access tube; cheaper and far more robust than PVC |
| | remainder: glands, inserts, gaskets, ESP32-C3, RFM95W, antenna ⚠ ₹400, 18650 ×2, BMS, TP4056, brackets, trunk cable, label, sensor cap, desiccant | | ~2,900 | mixed |

Gateway: ESP32-C3 269 + RFM95W 676 + antenna ⚠ 400 + **IP67 heavy 240×200×100 1,150** +
12 V adapter 450 + USB-serial 200 + **5 dBi whip ⚠ 1,200 (carried to show the cost of the
temptation, not as a recommendation — ≤2 dBi is the defensible choice)**.

### LEVEL 3 — production direction (per node @ 100 units) — **INCOMPLETE**
The research pass was cut off at line **L3.27** with **no per-node total, no gateway
table and no roll-up**. Lines L3.1–L3.27 exist. **Do not present a Level-3 total.**

Highest-signal lines from it:
- **L3.1 custom 4-layer PCB + PCBA ₹800 — `NOT VERIFIED`, a placeholder, not a price.**
  "Get 3 real quotes before you present this number." At 100 units it plausibly replaces
  ₹1,129 of Level-1 discretes, but that is an argument, not a quotation.
- **L3.2 3 dBi FPC antenna ₹150–250 @100** — eliminates the SMA, the pigtail, the whip
  **and much of the IP67 sealing problem**. "A compliance win, not a link-budget win."
- **L3.21 upgrade the conformal coat to SILICONE** — "the Level-2 acrylic coat will not
  survive monsoon"; silicone has the right CTE match and UV stability.
- **L3.26 assembly labour ₹150/h × 3 h = ₹450/node** — a defensible Indian rate.
- L3.18 solar at volume ₹600 (₹40/W); L3.19 moulded bracket ₹100 + ₹25–60k tool amortised.

**Consequence for the plan: Level 3 needs re-running, and three PCB quotes must be
obtained before any Level-3 number is shown to a judge.**

---

## 3. CAD tooling (brief §27) — **this section was never written by the research pass; done here**

| Tool | Cost / student access | Parametric | Assemblies | Drawings | BOM | Collaboration | Export | FEA | Fit for a 12-assembly telescopic product |
|---|---|---|---|---|---|---|---|---|---|
| **FreeCAD** | **Free forever, commercial use allowed**, no student licence | Yes | Yes | Yes | Yes (via extension) | File-based; git works | STEP, STL, DXF | Via CalculiX | **Recommended primary.** No licence cliff, no watermark, no expiry. 1.0 fixed the topological-naming pain |
| Autodesk Inventor | Free via **Educational Network, 36 months, renewable while enrolled**; commercial use forbidden, actively audited | Yes | Excellent | Excellent | Yes | Vault/PDM | STEP, STL, DWG | Inventor Simulation | **Recommended fallback** — 36 months is safer than 12, and it is the industry-standard skill |
| SOLIDWORKS Design **Standard** for Students | **Free worldwide since 1 Jul 2026** (was 6 countries incl. India), 1 year, renewable by re-registering; educational use only; **output watermarked** | Yes | Yes | Yes | Yes | Yes | STEP, STL, DXF | **NO — Simulation excluded** | Good core modelling, but no FEA, and the 12-month re-registration plus watermark are friction |
| SOLIDWORKS Design **Premium** for Students | **US$60/yr** | Yes | Yes | Yes | Yes | Yes | as above | **Yes** + **3D routing for pipes/tubes/cables** | The 3D-routing module is directly relevant to our cable-routing domain — worth it only if the free tier proves insufficient |
| Fusion 360 | Free for students/educators; personal tier 3 yr, self-attested revenue < US$1,000/yr, **commercial use forbidden under that tier** | Yes | Yes | Yes | Yes | Cloud | STEP, STL, DXF, 3MF | Yes | Good, but the revenue self-attestation is a trap for a project that might become a product |
| **Onshape Free** | **$0 — but ALL documents are PUBLIC**, non-commercial only | Yes | Yes | Yes | Limited | **Best-in-class real-time** | STEP, STL | Limited | **Rejected: a competition project's CAD is not something to publish.** (The free *Education* plan for students/educators is private and is the acceptable route) |
| SolveSpace / Blender / OpenSCAD | Free | SolveSpace: constrained 2D/3D; Blender: mesh; OpenSCAD: script-generated | Weak / none / none | Poor / none / none | No | No | STL, DXF | No | Not credible for a 12-assembly product with drawings. Fine for a one-off printed bracket |

**Recommendation: FreeCAD as primary, Autodesk Inventor (Educational Network, 36 months)
as fallback.** Chosen over the more obvious options for three specific reasons:
1. **FreeCAD never expires**, so a 6-week prototype that slips into November does not
   stop working on day 366 — which is the single most likely failure mode for a
   time-boxed student project.
2. **No watermark.** Every SOLIDWORKS student file is watermarked, and Dassault reserves
   the right to block commercial SolidWorks from reading student-version files.
3. **Commercial use is allowed**, so the same model can become the V2.1 production design
   instead of being thrown away at the end of the hackathon.

**Verify before relying on it:** whether the department already holds an institutional
SOLIDWORKS or Autodesk education licence, which would change the recommendation entirely.

---

## 4. Market benchmarks that change the design (brief §33/§34, condensed)

**~45 products across 8 categories** were surveyed with price, dimensions, materials, IP,
sensors, comms, power, deployment, serviceability, standards, strengths, weaknesses and a
specific AGRI-GRID lesson. The 10 lessons that actually moved a design decision:

1. **Non-circular tube section.** Hastings "no-twist" triangular and Skt pentagonal poles
   lock automatically with no button-hunting, and cannot rotate. A farmer extending the
   mast with muddy hands cannot spin the sensor head. **Changes the tube from round to 5-sided.**
2. **Two-stage retention.** SECO/Geomaster: a soft rubber twist knob for clamping force
   **plus** a stainless pin through discrete holes for positive location. The knob takes
   the load; the pin stops creep.
3. **Vial in the lock knob.** SECO, Geomaster and SitePro all do this independently. It
   costs ~₹300 and 30 mm of pole, and lets one person plumb the head.
4. **Continuous O-ring, not flat foam** — a documented case of gaskets that met IP67 and
   still failed from uneven compression.
5. **Telemetry metadata is the cheapest serviceability there is.** OTT PLS 500 ships
   remote-readable QA/QC; ADCON A753 buffers 500,000 values; RAK's gateway has an SD card
   for backhaul failure. **Every AGRI-GRID payload carries battery V, solar-in V, RSSI/SNR,
   FW version, internal temp and a self-test result.**
6. **Merik "Aqua Watch" (Thailand, ADB-funded) is the one product that is actually
   AGRI-GRID.** Smart AWD tube, ultrasonic + conductive, **−20 to +20 cm relative to
   ground level, ±1 cm**, claims 30–40 % methane reduction. This independently
   **validates the form factor and the ±1 cm spec — and therefore confirms that our
   "0–20 cm ±0.5 cm" target was wrong, not that the product is wrong.**
7. **Arable's deployment recipe is the only published field procedure we found**: pole
   12 in into the ground, rotate the anchor handlebar to sink 15 cm (~10 cm proud), centre
   the pole, tighten I-bolts with a 13 mm spanner, deploy the sensor 3–4 ft above max
   canopy, band-clamp to a trellis for tall crops. **Adopt rather than invent.**
8. **A sealed, non-openable unit is unacceptable.** NiuBoL voids warranty if the user
   opens it. Every field-serviceable product in the survey (Balaji, Davis) is openable.
9. **Do not pay for wet-mate connectors.** CNLINKO YM20 8-pin IP68 is ₹499 and 2–4 day
   Indian delivery; a true Hirose M12 is US$25–60 and import-only. The connector sits
   **above the waterline** — the threat is monsoon rain and condensation, not submersion.
10. **Buy the soil sensor rather than build it.** Seeed S2104 is LoRaWAN, **IN865**,
    IP66, 19 dBm, −136 dBm at SF12, 2–10 km, ₹-available in India, Bluetooth-configured,
    LoRa Alliance certified with a published payload codec, and a replaceable 19 Ah
    Li-SOCl₂ battery rated up to 10 years. **[OPEN QUESTION: does using it damage the
    "we built the node" claim? Our judgement is that it strengthens the demo and should
    be offered as a third node type alongside a raw node and the gateway.]**

**Where the market is empty — which is our opportunity and our warning:** no commercial
*telescopic paddy AWD instrument* appears to exist. Closest are Arable (telescoping pole +
anchor, Western subscription, not sold in India) and Merik Aqua Watch (AWD tube, not
telescoping, ADB South-East Asia). **[ENGINEERING INFERENCE]** we therefore have no
direct benchmark, which is exactly why the 17 "REQUIRES TEST" rows in the coverage matrix
cannot be closed by buying something.

---

## 5. What this document changes in the plan

- **Level 2 is the Round-2 target** (₹43,465 for 4 nodes + gateway), not Level 1. Level 1
  has three certain failures, two of them (no vent, no waterproof probe PCB) fatal by design.
- **The single highest-value line item is ₹786** (15 W panel), not any sensor.
- **The single highest-value line item that has no price is the vent.** Get the Gore quote.
- **Level 3 must be re-run** and needs 3 real PCB quotes before any number is published.
- **CAD: FreeCAD primary, Inventor fallback** — chosen for licence permanence, not features.
- **Three questions now newly open**: (a) does buying a Seeed S2104 soil node help or hurt
  the demonstration; (b) can a 6063 tube be extruded locally at a workable min-bill;
  (c) is there an institutional education licence we should use instead.
