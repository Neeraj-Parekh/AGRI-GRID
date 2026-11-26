# AGRI-GRID V2 — Hardware Engineering Package (Round 2)

> ## ⚠ PARTIALLY SUPERSEDED — read this first
>
> Parts of this document are **wrong** and are corrected in
> **`AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md`**. Known-bad sections in this file:
>
> | Section here | Status |
> |---|---|
> | §2.3 "one 18650 gives ~2 days; 6–10 months not achievable" | **WRONG by 1000×** — a mAh/Ah unit error. Corrected: 2 cells give ~689 days at 10-min cadence. |
> | §2.2 "the PA_BOOST path must be left unconnected; ≤ +11.8 dBm" | **WITHDRAWN** — AGRI-GRID is a metering/environmental device and belongs under **Table II (500 mW e.r.p.)**, not Table I. +20 dBm conducted is permitted. |
> | §2.4 / §4.3 "replace the ESP32 to cut active current ~20×" | **WITHDRAWN** — that term is already negligible; buy the C3 for development speed. |
> | §4.3 energy table (all rows) | **WRONG** — divide by 1000. See corrections §1.1. |
> | §4.4 "the battery is the bottleneck" | **HALF WRONG** — the panel is oversized, but the binding constraints are **cell thermal life** and **charge-path integrity**, not capacity. |
> | §4 condensation (desiccant only) | **SUPERSEDED** — see corrections §6: IP67 + one round IP67 vent + conformal coat + white enclosure + panel standoff. |
> | §9 test matrix E-score | Only the software row (T11) is genuinely DONE. **No hardware row has a measurement.** |
>
> Everything not listed above still stands, and is still marked with the six-tag scheme
> used in this file. The corrections file uses the brief's five-tag scheme.

**Status:** research baseline, pre-prototype. Nothing in this document is a measured
result. Every number carries an evidence tag. Dimensions are **not** frozen.

**Evidence tags used throughout**

| Tag | Meaning |
|---|---|
| `[DATASHEET]` | Value taken from a manufacturer datasheet, cited below |
| `[REG]` | Value from a government/regulatory notification, cited below |
| `[CALC]` | Arithmetic done here; inputs are shown so it can be re-checked |
| `[INFER]` | Engineering judgement, not measured — needs a test to confirm |
| `[TARGET]` | A design goal we are not yet meeting |
| `[OPEN]` | Unresolved; listed in §10 Unknown register |

---

## 1. Scope

One field node, plus the gateway and the mechanical mast it sits on. The goal is a
**sensing-and-relay** node: measure water level, soil moisture and temperature, and
deliver an identified packet. Intelligence belongs in the gateway/backend, not on the
node — see §8.

Deliberately out of scope: actuators, pumps, gates, camera payloads, and any node-side
neural network.

---

## 2. Decisive findings that change the blueprint

These came out of this research pass and are the most important content here. Each one
invalidates a specific line on the original sketch.

### 2.1 The water-depth target is not physically reachable with a JSN-SR04T — `[DATASHEET]`

The sketch asks for **water depth 0–20 cm, accuracy ±0.5 cm** using a JSN-SR04T.

Two datasheet facts block this:

1. The JSN-SR04T's minimum range is **21–23 cm** `[DATASHEET]`. That is a *blind
   distance*, not a depth limit, so it does not forbid shallow water — but it does set a
   hard geometric constraint (§3.1).
2. Its accuracy is **±1 cm** `[DATASHEET]`, i.e. **2× worse than the ±0.5 cm target**.

`±1 cm` is also worse than the change we want to resolve. At a realistic AWD drying rate
of ~0.1 cm/h (§4.2), the water level moves **0.5 mm per 30-minute cycle**. A ±1 cm sensor
cannot see that at all. Reporting more often than roughly hourly therefore buys *no
information* with this sensor — the cadence should be set by sensor resolution, not by
taste.

**Recommendation:** make the primary water sensor a **hydrostatic pressure transducer
(0–30 cm H₂O column, ≤1 % FS → ±0.3 cm)**, mounted in a perforated stilling cage to keep
silt out. Keep the ultrasonic as a redundant/backup channel. Rationale: no 21 cm dead
zone, better accuracy, immune to foam and floating debris, and it reads a *depth* directly.

### 2.2 The stated range and transmit power are non-compliant in India — `[REG]`

The sketch assumes a RFM95/SX1276 at up to **+20 dBm** for a **1–5 km** range.

India's low-power rules (`G.S.R. 853(E)`, 10 Dec 2021) allocate **865–868 MHz** to short-range
devices with an effective-radiated-power cap of **25 mW e.r.p.** for non-specific and
wideband-data categories `[REG]`. The RFM95's +20 dBm (100 mW conducted) path is therefore
**not permitted** as configured in India.

Converting the cap back to the chip pin, with a passive 3 dBi antenna and ~0.8 dB feed loss
(≈ +2.2 dBi net): `[CALC]` 25 mW ÷ 10^(2.2/10) = 15 mW → **≈ +11.8 dBm conducted**.

> **CORRECTED — see the decisions file §1.2.** The 25 mW cap is **Table I (Non-Specific
> SRD)**, which is the wrong table for us. AGRI-GRID is a metering/environmental-sensing
> device, so **Table II (Tracking, Tracing & Data Acquisition) applies: 500 mW e.r.p.**,
> duty cycle 10 % NAP / 2.5 % otherwise. At 500 mW e.r.p. with a 2 dBi antenna,
> RFM95W at +20 dBm conducted gives ≈ 97 mW e.r.p. — 5x inside the limit. The
> `PA_BOOST` path is therefore **permitted**; the earlier "leave PA_BOOST unconnected"
> build note is withdrawn. `OPEN QUESTION`: Table-II parameters were read from a secondary
> source, not the gazette PDF — verify before committing the build. If Table II does not
> cover us, fall back to Table I and the RF budget collapses.

**Consequence for range:** the "1–5 km" figure is not credible at 25 mW e.r.p. in a rice
canopy. At 865–868 MHz, a 1–1.5 m rice canopy absorbs heavily; the `RFM95`/datasheet link
budget of ~168 dB `[DATASHEET]` is a free-space figure. **Realistic pilot expectation:
200–800 m** `[INFER]`, to be measured at the actual site. Rice is a crop-season-dependent
parameter, so range must be re-measured per season, not quoted once.

Duty cycle is not the binding constraint: one 0.15 s packet per 600 s is **0.025 %**, well
inside the 1 % non-specific limit `[CALC]`.

> ### 2.3 Energy is a NON-ISSUE — the earlier calculation here was wrong by 1000× `[CALC]`

> **CORRECTED — see the decisions file §1.1.** An earlier version of this section divided
> mAh by Ah and concluded "~2 days". That was a unit error. 1 mAh = 3600 mC, so a daily
> charge of 4428 mC is **1.23 mAh/day**, not 1.23 Ah/day. Corrected figures with 2 ×
> 2600 mAh at 85 % usable (4420 mAh):
>
> | Scenario | mAh/day | Endurance |
> |---|---|---|
> | Genuine deep sleep, 50 µA | 3.96 | 1116 days |
> | 10-min-cadence computed load, 81 µA | 6.42 | 689 days |
> | **Firmware never sleeps (dev board, 1 mA)** | 79.2 | **56 days** |
> | Cell self-discharge, 2.5 %/month | 4.33 | 1020 days |
>
> **The node is not energy-limited.** At ≥30 min cadence the load (~60 µA) is *below* the
> cell's own self-discharge, and the 10 W panel is ~25× oversized. The 6–10 month claim is
> therefore comfortably achievable. The real energy risks are **cell thermal life** and
> **charge-path integrity** (decisions file §1.3–1.4), not capacity.

### 2.4 "Edge AI" on this node is not credible — `[INFER]`

The sketch lists Edge AI on the node. An ESP32 has no accelerator; any useful model would
consume more energy per inference than the entire sensing budget (§4), and the anomaly
logic we actually need is threshold-plus-peer-deviation arithmetic that the **backend**
already does from real packet history (`backend/agri_api.py` → `detect_for`, `infer_for`).

**Recommendation:** node = sense + identify + transmit. Gateway = buffer, retry, dedupe,
forward. Backend = detect + infer + evidence. This also means the demo's "AI" claims are
defensible, because the numbers shown on screen are computed from packets the API received.

---

## 3. Dimension master table

A dimension is **not complete** until it has a mating interface, clearances, installation
tolerance, service-removal envelope and environmental exposure. Status column reflects
that bar.

| # | Dimension | Current value | Status | Mating interface | Clearance / tolerance | Service envelope | Exposure | Owner decision needed |
|---|---|---|---|---|---|---|---|---|
| D1 | Transducer height above plot floor `H` | `H ≥ 41 cm` `[CALC]` | **OPEN** | Mounts to mast head collar | +5 mm | Lift out of head upward, no tools | IP67, direct rain/sun | Accept 41 cm min? |
| D2 | Mast tube OD | Ø32 mm `[TARGET]` | **OPEN** | Telescopic sections, 2–3 | OD ±0.2 mm so sections slide | Sections must be removable with wet hands | IP67 at joints | Confirm 2 or 3 sections |
| D3 | Extended height | ~870 mm `[TARGET]` | **OPEN** | Section 3 locks into section 2 | — | Must carry a 1.5 m lateral wind load | Wind, rain | Structural calc required |
| D4 | Collapsed height | `OPEN` — must fit the carry pouch | **OPEN** | Cap over section 1 | — | One-hand collapse | — | Pouch size unknown → blocked |
| D5 | Anchor | `OPEN` | **OPEN** | Spike into bund/soil | 150 mm embedment `[INFER]` | Pull-out, no tools if possible | Mud, corrosion | Site soil unknown |
| D6 | Enclosure internal | 200 × 150 × 100 mm `[TARGET]` | **OPEN** | 4× M3 lid, gasket | Seal compression 15–25 % `[INFER]` | Lid + 1 PCB + battery out via 1 face | IP67 target | Confirm 1-face service |
| D7 | Sensor head interface | `OPEN` — **deliberately modular** | **OPEN** | Threaded M12 or 4-pin IP67 bayonet | Keyed, cannot mis-seat | Swap head without opening body | Submerged + spray | **This is the main design decision** |
| D8 | Cable entry | `OPEN` | **OPEN** | IP67 gland + breathable membrane | 4–6 mm² for 2.5 m probe `[INFER]` | — | Constant wet | Confirm membrane part |
| D9 | Probe drop below head | 250 mm `[DATASHEET]` | **OK** | Screw-on at head | — | Unscrew to clean silt | Submerged | — |
| D10 | Antenna | Telescopic whip, 1/4-wave ≈ 87 mm, ~2.15 dBi `[CALC]` | **OPEN** | Base-mount in top cap | Must clear 50 mm of metal | Extend by hand | Rain, wind | Pick whip vs fixed 3 dBi |
| D11 | Solar panel | 10 W / 6 V `[TARGET]` | **OPEN** | Bracket on section 2, 15–30° tilt | 4× M4, torque to bracket spec | Tilt adjustable without tools | UV, rain | **Panel is oversized — see §4.4** |
| D12 | Battery bay | 1 × 18650 `[TARGET]` | **OPEN` | 2-slot holder | — | Pull-out tray, no tools | Inside enclosure | Decide 1 or 2 cells |
| D13 | Stilling cage | `OPEN` | **OPEN** | Threads onto pressure sensor | 40–60 mm dia to settle flow | Unscrew to descilt | Submerged, silty | New part, not in BOM yet |

**Dimensions still blocked, and why:** D4 depends on a pouch size we do not have; D5 depends
on site soil; D7 has no chosen connector; D13 is a new part; D3 needs a structural
calculation before it is a number at all.

---

## 4. Energy budget

All `[CALC]` from datasheet currents `[DATASHEET]` and a 10-minute cadence (144 packets/day).
Usable cell capacity taken as **2 500 mAh** `[INFER]` — 80 % of 3 400 mAh after regulator
losses, temperature derating and self-discharge.

### 4.1 Per-packet charge

| Stage | Assumption | Charge |
|---|---|---|
| ESP32 wake → process → sleep | 40 mA × 0.25 s | 10.0 mC |
| Deep sleep between packets | 50 µA × 598 s | 29.9 mC |
| Ultrasonic (JSN-SR04T) | 8 mA × 0.1 s | 0.8 mC |
| Capacitive soil probe | 1 mA × 0.1 s | 0.1 mC |
| DS18B20, 9-bit conversion | 1.2 mA × 0.094 s | 0.11 mC |
| SX1276 TX @ +11 dBm (RFO pin) | 29 mA × 0.15 s | 4.35 mC |
| SX1276 ACK window | 11 mA × 0.2 s | 2.2 mC |
| Battery divider (switched) | 2 µA × 600 s | 1.2 mC |
| **Total** | | **≈ 48.7 mC** |

Airtime note `[CALC]`: SF9 / BW125 / CR4/5 / 12-byte payload / CRC on / explicit header
→ 36.25 symbols × 4.096 ms ≈ **148 ms**.

Why a switched battery divider: an always-on 100 kΩ/100 kΩ divider across a 3.7 V cell draws
~18.5 µA continuously — on its own that is 1.6 Ah/day, i.e. it would consume the cell in
under two days. A MOSFET-gated divider costs ~2 µA.

### 4.2 The drying-rate reference used by the backend

Tropical paddy reference ET0 is ~4–6 mm/day, and seepage adds to it, so a healthy puddled
field under AWD loses roughly **0.5–2.5 cm/day = 0.02–0.10 cm/h** `[INFER]`. The backend uses
**0.10 cm/h** as its "normal drying" reference and flags a leak above 4× that. An earlier
draft of the backend used 0.5 cm/h — about 10× too high, which would have made every real
field look like a rupture. This number must be re-calibrated per field; it is a demo
threshold, not a validated model.

### 4.3 What that costs per day

> **SUPERSEDED — this table is wrong by 1000× (mAh/Ah unit error).** Corrected table is in
> the decisions file §1.1. The 1-minute/5-minute rows and the whole endurance column should
> be read there, not here.

**Verdict: the battery alone cannot deliver months at any cadence.** Sleep and ESP32 active
draw dominate; the sensors and the radio are minor. Three fixes, in order of leverage:

1. **Sleep current 50 µA → <10 µA.** Requires a bare ESP32 module (not a WROVER-class board
   with a quiescent LDO), a load switch, and killing the sensor's own standby draw. The
   Espressif figure is 10 µA for the *chip* in deep sleep `[DATASHEET]`; a board with
   sensors attached is never that good.
2. **Replace the ESP32's active role.** 10 mC/packet is 57 % of active draw. A
   low-power MCU at 1–2 mA for the same work cuts this ~20×. This is the single biggest
   win available.
3. **Cadence ≥ 30 min.** Justified by §2.1: the sensor cannot resolve faster anyway.

### 4.4 Solar

A 10 W / 6 V panel in Pune (≈4.5 peak-sun-hours/day `[INFER]`, 0.75 system derate) harvests
≈ **33.8 Wh/day** `[CALC]`, against a node load of 4.55 Wh/day at the 10-minute cadence. The
panel is roughly **7× oversized** for that load.

Two honest conclusions, and they cut opposite ways:

- The energy *harvest* is not the risk; the **battery is the bottleneck** for multi-day
  dark periods (monsoon, cloudy spells).
- Because the panel is oversized, the cheapest large win is **battery capacity**, not panel
  area. Going 1 → 2 cells and fixing sleep current matters far more than the panel.

Consequently: **the 6–10 month claim is comfortably achievable and is no longer the
binding risk** (decisions file §1.1). What now needs measuring is cell internal
temperature, sleep current, and charge-path integrity — §9 T4/T6 plus U-03/U-09.

---

## 5. Contradictions register

| # | Claim A | Claim B | Resolution |
|---|---|---|---|
| C1 | JSN-SR04T draws **8 mA** `[DATASHEET]` | Creasol's spec sheet states **40 mA** `[DATASHEET]` | Unresolved. Design to **40 mA** until bench-measured. If 40 mA is right, §4.1 changes by 2.6 mC/packet. |
| C2 | JSN-SR04T beam angle **75°** `[DATASHEET]` | Creasol states **30°** `[DATASHEET]` | Unresolved. Wider beam reads the water surface at an angle and over-reads depth. Measure angle before trusting absolute depth. |
| C3 | JSN-SR04T accuracy **±1 cm** `[DATASHEET]` | Creasol claims **up to 3 mm** `[DATASHEET]` | Treat ±1 cm as the spec. 3 mm is not claimed by the manufacturer. |
| C4 | Sketch: 5 V supply for the ultrasonic | Vendor notes 3.3 V operation is unreliable `[DATASHEET]` | Run the radio from 3.3 V; give the ultrasonic a switched 5 V rail with level shifting, or move to the pressure sensor and drop the problem. |
| C5 | Sketch: ±0.5 cm water depth | Ultrasonic is ±1 cm `[DATASHEET]` | Resolved in favour of the datasheet → pressure sensor (§2.1). |
| C6 | Sketch: +20 dBm, 1–5 km | India caps 25 mW e.r.p. `[REG]` | Resolved in favour of the regulator (§2.2). |

Sound speed in water varies with temperature (~0.17 %/°C `[DATASHEET]`), so an uncorrected
ultrasonic depth reading drifts with the DS18B20 reading it is measuring next to. Another
reason the pressure sensor is the better primary.

---

## 6. FMEA (top failure modes)

Severity/occurrence/detection 1–10; RPN = product. Scores `[INFER]`.

| # | Failure mode | Effect | S | O | D | RPN | Mitigation |
|---|---|---|---|---|---|---|---|
| F1 | Ultrasonic fooled by foam/debris | Wrong depth → wrong advice | 7 | 7 | 6 | 294 | Pressure primary; stilling cage; flag implausible rates |
| F2 | Battery divider left always-on | Cell flat in <2 days | 8 | 5 | 4 | 160 | MOSFET-gated divider; verify sleep current on the bench |
| F3 | PA_BOOST populated → over 25 mW e.r.p. | Non-compliant RF in India | 9 | 4 | 5 | 180 | Leave PA_BOOST unconnected; build note; bench power check |
| F4 | Condensation inside enclosure | Corrosion, false readings | 7 | 6 | 7 | 294 | Breathable membrane; conformal coat; desiccant |
| F5 | Mast lifts in wind / soft bund | Node in the mud, data lost | 8 | 5 | 5 | 200 | Proper anchor; structural calc; retrieval test |
| F6 | Battery over-discharge in monsoon | Permanent cell damage | 6 | 5 | 4 | 120 | Low-voltage cutoff; 2-cell option |
| F7 | Store-and-forward replay burst | False flood alerts | 5 | 6 | 4 | 120 | `burst-replay` guard in `detect_for` (implemented) |
| F8 | Duplicate/replayed packet counted twice | Inflated evidence confidence | 5 | 5 | 3 | 75 | `seq` dedupe per node (implemented) |
| F9 | DS18B20 self-heating | Temp reads ~0.4 °C high | 3 | 6 | 5 | 90 | Mount away from board heat; use 9-bit conversion |
| F10 | Silting of pressure port | Drifting depth | 6 | 6 | 6 | 216 | Stilling cage; descilt at each visit |

---

## 7. BOM (3 tiers)

Not yet priced in rupees; parts are placeholders to be sourced in India. `[TARGET]` tier is
the minimum that can demonstrate the loop.

| Part | Tier A (min) | Tier B (target) | Tier C (stretch) | Note |
|---|---|---|---|---|
| MCU | ESP32-C3 / low-power MCU | ESP32-C3 | ESP32-C6 | §4.3 item 2 |
| LoRa | RFM95-868S2, **PA_BOOST unconnected** | same, SF9/SF12 selectable | + second radio for gateway | §2.2 |
| Water | JSN-SR04T (prototype only) | 0–30 cm pressure transducer + cage | + ultrasonic redundant | §2.1 |
| Soil | Capacitive v1.2 | Capacitive v1.2 | + temp/RH | needs own bias-current note |
| Temp | DS18B20 | DS18B20 | SHT31 | ±0.5 °C target met by DS18B20 |
| Battery | 1 × 18650 protected | 2 × 18650 | LiFePO₄ pack | §4.4 |
| Solar | 6 V 5 W | 10 W | 10 W + MPPT | panel is oversized already |
| Regulator | Low-Iq buck/LDO | Low-Iq + load switch | + fuel gauge | Iq is the sleep budget |
| Enclosure | ABS box + gasket | IP67 ABS/PC 200×150×100 | same + vent membrane | D6, D8 |
| Mast | 2 × GI tube + clamps | 3 sections, lockable | anodised alloy | D2, D3 |

---

## 8. Architecture after these findings

```
sensor head (swappable)  ──D7 bayonet──┐
                                        │  node: sense → identify(seq,crc) → TX
ESP32-C3 + RFM95 (PA_BOOST open) ───────┤  sleep <10 µA between packets
18650 ×2 + low-Iq reg + load switch ───┘
        │  LoRa 865–868 MHz ≤ +11 dBm, 25 mW e.r.p.
   gateway: queue → dedupe by seq → retry → forward
        │  HTTP POST /agri/ingest
   backend: detect (rate of change) → infer (peer z-score) → evidence → alert
        │
   frontend /live  (every figure names the packet it came from)
```

The gateway is deliberately dumb: it exists so a node's data survives a dead link, which
is what `/agri/links` and the `forwarded` packet flag measure.

---

## 9. Test matrix

| # | Test | Method | Pass criterion | Status |
|---|---|---|---|---|
| T1 | Water depth accuracy | Staff gauge at 3 set depths (2/10/20 cm) | ≤ ±1 cm vs pressure sensor | `OPEN` |
| T2 | LoRa delivery | seq continuity per node over 24 h | ≥ 99 % at 300 m, canopy height | `OPEN` |
| T3 | Range vs height | 50/100/200/400/800 m, log RSSI/SNR | Curve recorded, not a single number | `OPEN` |
| T4 | Sleep current | Current probe, 10 min, node idle | **< 10 µA** (blocks §4.3) | `OPEN` |
| T5 | TX power compliance | RF power meter + antenna gain | ≤ 25 mW e.r.p. (§2.2) | `OPEN` |
| T6 | Battery endurance | Log mV per packet, extrapolate | Weeks, not months, until proven | `OPEN` |
| T7 | Ingress IP67 | IEC 60529 hose + immersion | No ingress, no condensation | `OPEN` |
| T8 | Store-and-forward | Kill gateway 6 h, restore | All packets replayed, `forwarded=true` | `OPEN` |
| T9 | Structural / mast | Lateral load + retrieval in mud | Stands 2× expected wind; recoverable | `OPEN` |
| T10 | Sensor drift | Weekly vs reference, 30 days | < 1 cm drift | `OPEN` |
| T11 | Backend detector | Unit + end-to-end (`backend/verify_round2.py`) | Passes, incl. burst-replay guard | **DONE** |

Software-side equivalents of T1–T10 are already surfaced in `/agri/validation`, which marks
a row `measured-live` only when the API actually received the data behind it. Nothing else
is allowed to claim a measurement.

---

## 10. Unknown register

Open unknowns, each with what would close it:

1. C1/C2 — is the ultrasonic 8 mA or 40 mA, and 75° or 30°? → bench measurement (T-series).
2. Actual sleep current of the assembled board → T4. Everything in §4 depends on it.
3. Water depth achievable → T1.
4. Real LoRa range through a rice canopy → T3, re-measured each season.
5. Whether 25 mW e.r.p. is enough for a 2.4 ha field → T2/T3. If not, the honest response is
   a taller gateway, not more power.
6. Soil type and bearing capacity for the anchor → site visit; gates D5.
7. Pouch dimensions → gates D4.
8. Whether the pressure sensor survives silt and algae → T10, stilling cage D13.
9. Panel tilt and shading over a crop season → harvest log over ≥ 1 month.
10. Whether the field actually has a 0–20 cm depth range to measure → the sketch's range is
    itself unverified; if fields are 10 cm deep, the 21 cm blind zone matters much less.

## 11. Adversarial pass — how this design fails

- **The field is shallower than the sketch says.** Depth range unverified (U10). If fields
  are ~10 cm, the ultrasonic blind zone still forces `H ≥ 31 cm`, and the pressure sensor
  becomes clearly right rather than merely better.
- **A week of monsoon cloud.** Panel oversized but battery is the bottleneck; without T6
  the node dies every few days and the demo shows an empty stream. Mitigation is capacity
  and sleep current, not panel area.
- **The rice grows.** Antenna at 1 m becomes 1.5 m of attenuating canopy; range collapses
  mid-season. Range measured pre-season is not range measured in-season.
- **Somebody builds it with PA_BOOST connected.** Silent non-compliance; only T5 catches it.
- **The demo runs on a laptop with no field data.** The `/live` page is designed to look
  *empty* rather than fake, which is a credibility risk and a deliberate choice.
- **Everything is "engineering" and nothing is validated.** Guarded by T11 + the
  `[TARGET]`/`[OPEN]` tagging and by `/agri/validation` refusing to report unmeasured rows.

## 12. Standards to align to (not yet claimed)

IEC 60529 (IP ratings) · IEC 61000-6-2 / 61000-6-4 (immunity/emissions) · EN 300 220-2
(wideband data transmission, the harmonised standard named in the Indian notification) ·
EN 301 489-x (EMC for LoRa) · ISO 9001 (build process). Claiming compliance is a test
activity, not a design activity.

## 13. Sources

- Espressif **ESP32 datasheet v5.3** — deep sleep 10 µA, light sleep 0.8 mA, modem sleep
  30–68 mA, hibernate 5 µA, supply 2.3–3.6 V. `documentation/lora-technical/`
- HopeRF **RFM95 / SX1276 datasheet** — TX 29 mA @ +13 dBm (RFO), 87 mA @ +17 dBm,
  120 mA @ +20 dBm (PA_BOOST); RX 9.9–12 mA; sleep ≤ 0.2 µA; sensitivity −111…−148 dBm;
  ~168 dB link budget; synth wake 250 µs; sleep→TX ≈ 1.6 ms.
- **JSN-SR04T** datasheet v3.0 — 21–600 cm, ±1 cm, ≤8 mA, 3.0–5.5 V, 40 kHz, 75° cone,
  41×29×12 mm, −20…+70 °C, 2.5 m transducer cable, sound speed ≈ 0.17 %/°C.
- **Creasol** SR04T spec (rev 2.0) — conflicting 25–450 cm, 3 mm, 40 mA, 5 V, 30°; recorded
  as contradiction C1–C3.
- **MoC, G.S.R. 853(E), 10 Dec 2021** — Use of Low Power Equipment in 865–868 MHz for SRD
  (Exemption from Licence) Rules, 2021: 25 mW e.r.p. caps, duty-cycle limits, EN 300 220.
- **LoRa Alliance RP002** — India region IN865-867.

## 14. What changed versus the original sketch

| Sketch said | This package says |
|---|---|
| Water 0–20 cm ±0.5 cm, JSN-SR04T | ±1 cm spec ⇒ pressure transducer primary (§2.1) |
| RFM95 at +20 dBm, 1–5 km | +20 dBm conducted is **permitted under Table II (500 mW e.r.p.)**; 200–800 m `[INFER]` until measured (§2.2) |
| 1 × 18650, 6–10 months | **Achievable** — 2 cells give ~689 days at 10-min cadence. The risks are thermal, not capacity (§2.3) |
| Edge AI on the node | Sense/transmit on node; detect/infer in backend (§2.4) |
| Condensation managed by desiccant alone | Sealed IP67 + one round IP67 vent + conformal coat + white box + panel standoff |
| 10 W solar as the endurance fix | Energy is a non-issue; the real limits are **cell thermal life** and **charge-path integrity** (§4.4) |
| 10-minute reporting | ≥ 30 min, because ±1 cm cannot resolve faster (§2.1) |
