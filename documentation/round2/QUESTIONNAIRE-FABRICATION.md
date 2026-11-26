# AGRI-GRID V2 — Fabrication Questionnaire (answer tomorrow)

Everything here is a **hard constraint** I cannot infer. Until it is answered, the CAD
work is frozen at a deliberately conservative default so nothing becomes unprintable.

---

## A. THE 3D PRINTER — the single biggest constraint

**Until answered, I am designing to:** max part **200 × 200 mm**, min wall **2.0 mm**,
**PLA or PETG only**, no support under overhangs steeper than 45°, no more than 2 shells.
That works on almost any college printer. Your answers can only *expand* the design.

| # | Question | Why it matters | Your answer |
|---|---|---|---|
| A1 | **Printer make and model?** (e.g. Ender 3, Anycubic Kobra, Prusa MINI, MP Select) | Bed size, nozzle, open-bed behaviour, filament detection | |
| A2 | **Build volume — W × D × H in mm?** | Absolute max printed part. A 250 mm-tall mast section may not fit at all | |
| A3 | **Nozzle diameter?** (0.4 mm assumed) | Wall thickness, hole diameters, thread modelling | |
| A4 | **Which filament do you actually have, and how much?** PLA / PETG / ABS / ASA / TPU | **Critical.** You have **no enclosure**, so ABS and ASA are effectively excluded: they warp without a heated chamber and emit fumes. PLA/PETG are fine open-bed. If you only have PLA, the printed enclosure and mast collars must be PLA-only | |
| A5 | **Do you have the printer's own PLA/PETG, or must you bring your own?** | You said you'd bring your own plastic — is that a hard rule? | |
| A6 | **What is the max spool mass you can feed?** | Constrains continuous-part length | |
| A7 | Can you print **tall/narrow vertical parts** without support? | The mast sections are long and thin — the worst case for FDM | |
| A8 | Is the printer **shared with others**? Booked slots? | Whether printed parts land the same day or next week | |
| A9 | **Is there a filament dryer or a dry box?** | PETG and nylon are hygroscopic; wet filament ruins dimensions | |
| A10 | Do you have a **calipers / micrometer** for checking printed fit? | §5 tolerance stack-up cannot be closed without measuring | |

## B. OTHER FABRICATION ROUTES

| # | Question | Why it matters | Your answer |
|---|---|---|---|
| B1 | Is a **laser cutter** or **CNC router** available in the college lab? | Would be far better than printing for flat parts: gaskets, brackets, the staff gauge, the solar mount | |
| B2 | Is there a **metal shop / lathe / welding** access? | Anchor, split-pin, and the waterline sleeve are metal in the design | |
| B3 | Is there access to a **3-axis mill or a local job shop** for aluminium? | Production-direction V2.1 is all 6063 aluminium | |
| B4 | Do you have a **heat gun / hot air rework station**? | Shrink tubing, and heat-set brass inserts into printed parts | |
| B5 | Can you buy parts **locally in Pune** (MIDC/Jay Nagar, Laxmi Road)? Several suppliers on the BOM list are local | Decide same-day vs 3–7 day lead times | |

## C. PHYSICAL SITE — gates the whole deployment plan

| # | Question | Why it matters | Your answer |
|---|---|---|---|
| C1 | **Do you have a paddy field you can legally enter**, whose owner's permission you have? | Without this there is no field test and the Round 2 video loses its strongest claim | |
| C2 | Is the field **inside a real agricultural university farm**, or a private plot? | University farm = permission easier, more credible to judges | |
| C3 | **Approximate standing-water depth** in the plots available? (0–5 cm, 5–10, 10–20?) | My whole water-sensor decision hinges on this and it is still `NOT STARTED` | |
| C4 | Is there **irrigation you can control** — can you drain a plot to create a drying zone? | The AWD demo needs a deliberately dry zone next to a wet one | |
| C5 | **Is it accessible by vehicle**, and is there power nearby for the gateway? | Gateway needs mains power; the Arable deployment recipe needs to be repeatable | |
| C6 | How long can a node stay **undisturbed** before judges see it? | Determines whether we can claim a 7-day continuous test | |
| C7 | Is there **mobile network** at the site for the gateway backhaul? | If not, the gateway needs LoRa-to-second-hop or a laptop on site for the demo | |

## D. INVENTORY — what you already own in storage

The earlier pass found 51 GB of SAR work but no component inventory. **This matters a lot:
buying what you already own is free, and the BOM is 60 % cheaper if it is.**

| # | Question | Your answer |
|---|---|---|
| D1 | **Microcontrollers**: do you have ESP32 (classic/WROOM), ESP32-C3, ESP32-S3, **ESP-12 (ESP8266)**, NodeMCU, Arduino Uno/Nano, STM32, Raspberry Pi Pico/Zero? Which revision? | |
| D2 | **LoRa**: RFM95W, SX1276/SX1278 modules, LoRa E32/E22, TTN gateways, antennas (868 MHz? which dBi? SMA pigtails?) | |
| D3 | **Sensors**: JSN-SR04T, A02YYUW, HC-SR04, DHT11/22, BME280, BMP280, SHT31, DS18B20, capacitive soil probes (how many?), float switches, rain sensors, TDS/EC probes, pH, turbidity, pressure transducers | |
| D4 | **Power**: 18650 cells (how many, what mAh, protected?), holders, TP4056 / CN3065 / IP5306 / MPPT modules, boost/buck converters, solar panels (what W and V?) | |
| D5 | **Enclosures**: ABS/PC boxes (what sizes?), aluminium boxes, cable glands, M8/M12 connectors, O-rings, EPDM sheet, heat-shrink | |
| D6 | **Mechanical**: 20/25/32 mm GI or aluminium tube, PVC/HDPE pipe, bolts/nuts/washers, rivnuts, brass inserts, hinges, latches, silicone/epoxy | |
| D7 | **Tools**: soldering iron, multimeter, crimpers, side cutters, hex keys, calipers, drill, 3D-printer scraper, wire strippers | |
| D8 | **Old working projects** worth cannibalising? (the ESP32 cybersecurity folder, the drone, Khojo-Drone, the eYantra 3D printer project) | |
| D9 | Do you have a **multimeter with current/microamp mode**? | **Critical**: it is the only way to measure sleep current, which is test T4 and the one measurement the metric explicitly rewards | |

## E. THE SAR MODEL (for tomorrow — the box is busy today)

| # | Question | Your answer |
|---|---|---|
| E1 | What does `phase1_t5d_in` mean — is "t5d" a 5-day temporal window? | |
| E2 | What does the model **predict**: water extent, change, soil moisture, flooded area? Class count? | |
| E3 | What is the **input** — Sentinel-1 only, or optical too? What bands/polarisations? | |
| E4 | What is the **measured accuracy**, and against what ground truth? | |
| E5 | When does the run finish, and are checkpoints saved? | |
| E6 | Can it be **wrapped as a service** the AGRI-GRID backend calls, replacing the currently `SIMULATED` SAR? | |

---

## HOW TO ANSWER FAST

You do not need to be precise or complete. In priority order, the ones that change the
design most are:

1. **A2** build volume — decides whether a mast section can be printed at all
2. **A4** filament type — decides whether an ABS enclosure is even possible
3. **C3** standing water depth — decides the entire water-sensor strategy
4. **D1/D2/D3** what electronics you already own — decides the real BOM
5. **D9** microamp multimeter — decides whether you can ever move the metric

Short answers, fragments, or "idk" are fine. Anything unknown stays `NOT STARTED` and the
design stays conservative.
