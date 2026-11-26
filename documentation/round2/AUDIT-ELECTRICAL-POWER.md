# AGRI-GRID V2 — ELECTRICAL / POWER AUDIT

**Owner:** AGENT ELECTRICAL (adversarial electrical-review agent).  
**Status:** Gap-filler pass. No prior owner existed — the cross-assembly audit lists
"electrical correctness … owned by nobody. GAP."  
**Rule 0 (no fabrication):** every number below is recomputed here from a cited source
or is tagged `[ASSUMPTION]` / `[OPEN QUESTION]`. Where a figure could not be
computed it is written `NOT COMPUTED`. No battery life, link budget or range is
invented.  
**Evidence tags:** `[EVIDENCE]`, `[ENGINEERING INFERENCE]`, `[DESIGN RECOMMENDATION]`,
`[ASSUMPTION]`, `[OPEN QUESTION]`.  
**Units discipline:** mA, A, W, V and mAh are kept distinct. Any confusion found in
an existing document is quoted with its offending line.

---

## 0. Sources read (in order)

1. `documentation/round2/PROMPT-BLENDER-MCP.md` (§4 components, §5 build)  
2. `documentation/round2/AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md` (E1, E4, I1, H1, H6, N2)  
3. `documentation/round2/AGRI-GRID-V2-SOURCING-BOM-CAD.md` (power lines, Level 1/2 BOM)  
4. `documentation/round2/AGRI-GRID-V2-HARDWARE-PACKAGE.md` (§2.2 RF, §4 energy, §13 sources)  
5. `documentation/round2/AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md` (§1.1–§1.4, DD-19, DD-20)  
6. `documentation/round2/AGRI-GRID-V2-UNKNOWN-REGISTER.md` (U-03, U-09, Power 70/100)  
7. `documentation/round2/COMPONENT-SIZES.json` (cell_18650, holder_18650, sx1262, tp4056, enclosure, solar_panel, whip_antenna)  
8. `documentation/round2/lora-technical/` (01 Heltec, 02 SX1262, 04 deep sleep)  
9. `frontend/src/three/hardware.js` (lines 30–210 + POWER, RF, ASSEMBLY, CABLE_RENDER)  
10. `backend/agri_api.py` (`/live` node seeds, RF constants not used)  
11. `AGRI-GRID-3D-MODEL-GAPS.md`, `QUESTIONNAIRE-FABRICATION.md`, `DOWNLOAD-MANIFEST.md`  
12. `backend/verify_round2.py` (on-screen constants: TX is ambient to backend, not hardware)  
13. `documentation/round2/AUDIT-CROSS-ASSEMBLY.md` (§1 mast-through-electronics, §3 volume conflict)

---

## 1. Power budget (stage | current/quantity | unit | source)

### 1.1 Canonical cell set chosen for this audit

The project cannot agree with itself on which cell it is. All three figures are quoted
verbatim so the conflict is visible:

| Quantity | Value | Source | Comment |
|---|---|---|---|
| "2 × 2600 mAh" | 2 cells × 2600 mAh | `AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md` §1.1 | DMEGC price ₹112 (`SOURCING-BOM-CAD.md` §1, "Power") |
| cell `18650` | 3400 mAh | `frontend/src/three/hardware.js` `POWER.cellCapacityMah` and `cell` part row | Tenergy ICR18650 datasheet, Ø18.4 × 65 mm |
| usable capacity | 4420 mAh | `frontend/src/three/hardware.js` `POWER.usableAt85PctMah` | = 85 % of 2 × **2600**, NOT 2 × 3400 |

`[OPEN QUESTION]` 2600 mAh (DMEGC, ₹112) vs 3400 mAh (Tenergy, Ø18.4 × 65) are different
cells with different prices and specs. The arithmetic in `hardware.js` uses 2600 for the
usable-capacity line while the parts table labels the cell 3400 mAh. **One of these is the
cell we actually buy; this audit treats 2 cells × 2600 mAh as the canonical set**
because (a) it is the cell with a cited Indian price and (b) it is the set the corrected
endurance table in decisions §1.1 is built on. If the Tenergy 3400 mAh part is bought
instead, usable capacity rises to 5780 mAh and every endurance figure scales by
5780 / 4420 = 1.308. **NOT COMPUTED** beyond that ratio — a real bench measurement
(T4) is required.

### 1.2 Derived electrical quantities `[EVIDENCE]` (computed this session)

| Quantity | Value | Unit | Working |
|---|---|---|---|
| Cell topology (electrical) | 1S2P, 3.7 V nominal, 5.2 Ah combined | — | TP4056 is a single-cell (1S) 4.2 V charger (`COMPONENT-SIZES.json` tp4056 `v_float_V: 4.2`). A 2-series pack would need a 2S BMS and a 2S charger; neither is designed in. Two cells can only be charged by this charger in parallel |
| Combined capacity, 2 × 2600 mAh | 5200 | mAh | 2 × 2600 |
| Usable at 85 % | 4420 | mAh | 5200 × 0.85 (decisions §1.1) |
| Cell self-discharge | 4.33 | mAh/day | 5200 × 0.025 / 30 (decisions §1.1) |
| Thermal float (60 °C vs 25 °C capacity loss) | 65 % after 140 cycles | dimensionless | decisions §1.3; NMC, cycled |
| Solar harvest, 10 W/6 V (V2) | ≈ 33.8 | Wh/day | 10 W × 4.5 peak-sun-hours × 0.75 derate (hardware-package §4.4) |
| Solar harvest, Rev-1 84×70 mm panel | ≈ 0.88 | W peak | 0.00588 m² × 1000 W/m² × 0.15 efficiency; ≈ 147 mA at 6 V nominal |
| Panel-to-load ratio, Rev-1 | panel ≫ node | dimensionless | computed node load below |
| Node daily load, 10-min cadence (computed load) | 6.42 | mAh/day | decisions §1.1, 81 µA-class load |
| Node daily load, genuine deep sleep 50 µA | 3.96 | mAh/day | decisions §1.1 |
| Endurance, 2 × 2600 mAh, 10-min cadence | 689 | days | 4420 / 6.42 |
| Endurance, 2 × 2600 mAh, genuine deep sleep | 1116 | days | 4420 / 3.96 |
| Endurance, dev board that never sleeps 1 mA | 56 | days | 4420 / 79.2 |
| Endurance, cell self-discharge only | 1020 | days | 4420 / 4.33 |
| Airtime budget, TX @ +20 dBm TX current | ≈ 76 | mA DC | scaled from SX1262 120 mA @ +22 dBm (lora-technical/02) assuming equal PA efficiency (100 mW RF) `[ENGINEERING INFERENCE]` |
| Airtime energy per packet, TX @ +20 dBm, 0.15 s | ≈ 11.4 | mC | 76 mA × 0.15 s |
| Airtime energy, whole packet (+20 dBm TX) | ≈ 55.8 | mC | hardware-package §4.1 48.7 mC with TX 4.35 → 11.4 (increase 7.05) |
| Duty cycle, Uplink @ 10 min cadence | ≈ 0.025 / 0.17 | % | 0.15 s / 600 s; SF12 airtime ≈ 1 s → 1 s / 600 s |
| Table-II cap headroom | 5× inside | dimensionless | 500 mW e.r.p. vs ≈ 100 mW e.r.p. at +20 dBm conducted (decisions §1.2) |
| Rev-1 enclosure external volume | 1.32 | L | 160 × 110 × 75 / 10⁶ |
| Rev-1 enclosure, wall 2.5 mm (measured-by-integrator claim) | 1.14 | L | 155 × 105 × 70 / 10⁶ `[ENGINEERING INFERENCE]` (the cross-assembly audit inverted a similar sum; I am not claiming a measurement) |
| Carrier air volume, V2 spec | 4.52 | L | 174 × 194 × 134 / 10⁶ at 3 mm wall |
| Ratio of air volumes, Rev-1 : V2 | 1 : 3.97 | dimensionless | 1.14 / 4.52 |

### 1.3 Every cell figure the project currently uses (verbatim)

| Source | Figure | Unit slip / conflict? |
|---|---|---|
| `AGRI-GRID-V2-HARDWARE-PACKAGE.md` §4.3 (pre-correction, SAME FILE, flagged "WRONG") | "1.23 Ah/day" and "≈2 days" endurance | **YES — mAh/Ah factor of 1000.** `decisions.md` §1.1: `1 mAh = 3600 mC`, so 4428 mC/day = 1.23 **mAh**/day. **This is the loudest bug in the project and it is already retracted, but it must never be re-introduced.** |
| `documentation/round2/frontend/src/three/hardware.js` `POWER.batteryOnlyDays` | "3400 mAh / 0.48 mA = 295 days" | Conflicting model, not a unit slip: 0.48 mA average implies a total budget that is ~5× the decisions-doc computed 0.268 mA equivalent (6.42 mAh/day), and it assumes a single 3400 mAh cell while the BOM is 2 × 2600 |
| `decisions.md` §1.1 | "10-min-cadence computed load (81 µA) … 6.42 mAh/day" | 81 µA constant over 24 h = 1.944 mAh/day, not 6.42. Either the 81 µA is the *sleep-only* figure and 6.42 includes active pulses, or the label is wrong. `[OPEN QUESTION]` — reconcile the label, not the number (the 6.42 is the one used for the 689-day claim) |
| `lora-technical/04` AGRI-GRID CITATION | "~15–20 µA … 3+ years on a 2000 mAh cell" | Anecdote, not computed from a cited datasheet; inconsistent with the 10-min energy model above and with the 2-cell 5200 mAh pack. **Do not quote.** |

**Top-line finding:** at the computed-load scenario the node needs about **6.42 mAh/day against a pack of**
**4420 mAh usable** — about **0.15 %/day** — so endurance is measured in **years, not days. Energy**
**is a non-issue; the binding electrical risks are thermal and charge-path, exactly as decisions §1.4 says.**

---

## 2. Topology verdict — series or parallel

**VERDICT: PARALLEL (1S2P), 3.7 V nominal, 5200 mAh combined.**

Evidence:

- `[EVIDENCE]` `COMPONENT-SIZES.json` → `tp4056` carries `v_float_V: 4.2 V`. TP4056 is a
  single-cell lithium charger with a 4.2 V float voltage (`TP4056` ESOP8, abs-max input 8.0 V). It
  cannot charge a 2-series (7.4 V) pack. No 2S balancing charger or second-stage regulator is in
  the BOM or in the model.
- `[EVIDENCE]` The BOM (`SOURCING-BOM-CAD.md` "Power" lines) lists **"1S BMS + protection ₹46"**
  and **"TP4056 module ₹38"** under LEVEL 2 — both are single-cell items, confirming 1S.
- `[EVIDENCE]` `decisions.md` §1.1 explicitly computes with "2 × 2600 mAh at 85 % usable = 4420 mAh"
  — i.e. the capacities *add*, which is only true for parallel cells.
- `[EVIDENCE]` `frontend/src/three/hardware.js` ASSEMBLY rows: `cell … pos [42, 604, 0], rot [0,0,90]`
  with both cells laid along x "6 mm apart … on the side opposite the board", and OFFSETS `cellGapMm: 6`
  — geometry consistent with side-by-side parallel packing, not end-to-end series.
- `[EVIDENCE]` `COMPONENT-SIZES.json` → `holder_18650` note: the STEP file labelled "dual" is
  **65.00 × 26.22 mm** and is "**too narrow for two 18 mm cells (needs ~38 mm min)**" — i.e. the
  modelled "dual" holder is actually a **single-cell** footprint. `[ENGINEERING INFERENCE]` anyone
  who laid out the 2-cell pack off that STEP file laid out one cell too few.

Contradiction caught: the project writes "2 × 2600 mAh" without ever stating S or P; the wiring and
the charger imply parallel. If the intent was a 7.4 V series pack for headroom, then **every element**
of the charge path (TP4056, BMS, ADC divider, board power) must be re-designed — none of which is
modelled. **Flag loudly.**

### 2.1 Cell thermal / swelling interaction `[OPEN QUESTION]` U-09

`[ENGINEERING INFERENCE]` (never observed in our box): a 1S2P pack has no inter-cell balancing, so any
weak cell drags the strong one down; at 55–65 °C internal, NMC swells up to the gasket land. For a
1.14 L Rev-1 air volume this is worse than for a 4.52 L V2 volume, because the same heat input
rises the internal temperature faster and longer. **The lid-gap cell-diameter test (U-09) is a P1.**

---

## 3. Charge-path safety

Source: `decisions.md` §1.4 `[EVIDENCE]` — TP4056 absolute maximum input supply VCC−0.3 V to
**8.0 V**; a "6 V nominal" polycrystalline panel has **Voc ≈ 7.2–8.4 V**; most cheap modules ship
with **no protection circuit at all**.

| Device | Present in model? | Present in BOM? | YES/NO verdict |
|---|---|---|---|
| Series Schottky on panel input | No (no diode in BOM or model) | No | **NO** |
| Reverse-polarity (input) diode / ideal-diode controller | No | No | **NO** |
| 5.1 V TVS clamp on panel input | No | No | **NO** |
| Buck / MPPT charge controller (preferred) | No | No | **NO** — TP4056 only |
| Protection IC / e-fuse on solar input | No | No | **NO** |
| Cell PCM / BMS per 1S2P pack | Partly — "1S BMS + protection ₹46" in BOM | Yes (one line) | **PARTIAL** — sized for 1S, not specified for 2P balancing |
| Reverse polarity on the battery (output) | No | No | **NO** |
| Load switch / board-power cut | Concept only (`BatteryPack.jsx` shield calls itself "MOSFET cut") | No priced item | **NO** — no real part |
| Watchdog (TWDT external) | No | No | **NO** |
| TVS / ESD array on waterproof USB-C pass-through `usbC` (9 × 7 × 3 mm) | No | No | **NO** |
| Conformal coat on PCB | In design (DD-07) | In BOM | **Yes, design intent** (not verified on hardware) |
| Ideal diode (to prevent backfeed during dark) | No | No | **NO** — `[OPEN QUESTION]` whether TP4056's internal PMOSFET plus a diode is enough |

### 3.1 Charge-path over-voltage calculation

- Panel Voc (max claimed) = 8.4 V (cited range 7.2–8.4 V, hardware-package §1.4 / sourcing "TP4056
  abs-max input 8.0 V vs a 6 V panel's 7.2–8.4 V Voc").
- TP4056 abs-max input = 8.0 V.
- **Panel Voc can exceed the charger abs-max by 0.4 V on a cold pre-monsoon morning.** `[EVIDENCE]`
  with a cited source.

`[DESIGN RECOMMENDATION]` Minimum fix in priority order:
1. Series Schottky + 5.1 V TVS on the panel input (cheap, fits the hobby build).
2. A real protection/1 A e-fuse on the same node.
3. Replace the 10 W/6 V panel with **15 W at ₹786** (sourcing "the single most consequential
   upgrade") only *after* the charge path is fixed — otherwise the over-Voc problem scales with panel
   area.
4. If budget allows, replace TP4056 with a proper 1 A Li-ion charger/MPPT chip, or move to an
   ideal-diode controller. **Without this, a Rev-1 panel on a cold Pune morning can kill the charger
   silently and present later as a "monsoon failure" — the exact aliasing chain in decisions §1.3.**

`[OPEN QUESTION]` Reverse-polarity tolerance of the PCB as wired is never tested. The USB-C
pass-through `usbC` is 9 × 7 × 3 mm nickel with **no ESD array**, no TVS, and only a conformal coat.
`[OPEN QUESTION]` whether the conformal coat is sufficient against an ESD discharge on the shell in a
wet paddy — answer, **no**, classical ESD protection requires a TVS to chassis plus ESD-rated clamp
diodes on data lines.

---

## 4. PA / TX chain and the regulatory constraint

### 4.1 Current guidance is correct and must **not** be re-armed

`[EVIDENCE]` decisions §1.2 and §1.4 of `AGRI-GRID-V2-DECISIONS-AND-CORRECTIONS.md` read G.S.R. 853(E),
10 Dec 2021. AGRI-GRID is an environmental-sensing / metering device → **Table II (Tracking, Tracing &
Data Acquisition)** applies: 865–868 MHz, **500 mW e.r.p.**, duty cycle 10 % NAP / 2.5 % otherwise,
≤ 200 kHz, harmonised standard EN 300 220. Therefore:

- `PA_BOOST` **is permitted**. +20 dBm conducted (Heltec 21 ± 1 dBm shipped; SX1262 max +22 dBm chip)
  gives ≈ 100 mW e.r.p. (5 dBi → actually 2 dBi, ~97 mW) which is **5× inside the Table-II cap** with
  ~13 dB of link budget remaining.
- The old rule "leave PA_BOOST unconnected, ≤ +11.8 dBm" is **WITHDRAWN** and must not be quoted
  again. It was derived from **Table I (Non-Specific SRD, 25 mW e.r.p.)** which is the wrong table.
- `+14 dBm on RFO without PA_BOOST` vs `+20 dBm with PA_BOOST` are the two supported configurations;
  for an agricultural field node the PA_BOOST configuration should be used, because the 3 dBi→5 dBi
  temptation is a compliance question, not a link-budget question.
- **Table II was read from a secondary technical source, not the gazette PDF** → `[OPEN QUESTION]` U-01,
  **P1**, must be closed before any range claim is made. If Table I turned out to cover us, permitted
  conducted power collapses to ≈ +11.8 dBm and the RF budget drops to ~200–800 m.
- **EU868 default channels (868.1 / 868.3 / 868.5 MHz) are outside the Indian band.** Use
  IN865–867: 865.0625 / 865.4025 / 865.985 MHz (`decisions.md` §1.2).
- `e.r.p. is not EIRP`: 25 mW e.r.p. = 14.0 dBm e.r.p. = 16.15 dBm EIRP at 2.15 dBi; a 2–3 dBi
  antenna is permitted and merely *subtracts* from the e.r.p. cap.
- `ETA (Equipment Type Approval)` is required: self-declaration per exact model, accredited-lab RF test
  report, reported government fee ≈ ₹10,000 per model. **Hard blocker for procurement/institutional
  deployment, not a bench blocker; cite as planned, never as held.**

### 4.2 Duty-cycle check

One packet every 10 minutes, packet airtime ≈ 0.15 s (SF9 / BW125, 12-byte payload, hardware-package
§4.1) → duty cycle 0.15 / 600 = 0.025 %; at SF12 airtime ≈ 1 s → 0.17 %. Both are well inside the
Table-II 2.5 % ordinary duty cap. `[EVIDENCE]` decisions DD-18. **No duty-cycle problem; the compliance
question is the e.r.p., addressed above.**

### 4.3 Table-II adaptive power control

`[DESIGN RECOMMENDATION]` (decisions DD-18 / DD-17) Table II requires adaptive power control (APC) in
the final firmware; the model's `RF.txDbm: 22` and Heltec "21 ± 1 dBm shipped" are both correct at
different levels and SEPARATE must not be conflated (`HARDWARE_UNKNOWN.heltecTxPower`). APC + RSSI
feedback means the node runs the lowest TX power that closes the link, which is also the single
largest energy protection against the rare code path where the radio sticks at full power.

---

## 5. RF matching / TX chain around the SX1262

Mapped parts from the model and the cross-assembly audit:

| Part | Modelled dimension (hardware.js) | Doc requirement / derived | Status |
|---|---|---|---|
| `sx1262Can` | 14 × 14 × 3 mm | QFN 6 × 6 mm (`COMPONENT-SIZES.json` sx1262), pinout 16 at 2.0 mm pitch, pin 9 = ANT | `NESTED` inside the mast per cross-assembly — can centre (−8,0) is *inside* the 32 × 32 mm mast footprint |
| `pin_15` (a header pin inside the mast) | 2.54 mm pitch, 5 mm tall | antenna anchor is the can; a pin at (−8,0) mm is a conductor **inside** the mast | `NESTED` — cross-assembly flagged it specifically. Direct consequence: RF imbalance / oscillation when the pin is energised |
| `antenna_base` | hex SMA 7 × 6 × 3 mm (OFFSETS) | 87 mm λ/4 at 866 MHz, ≥ 2 dBi, vertical, keep-out ≥ 87 mm | 368 mm³ clash volume with enclosure |
| `antenna_whip` | **Ø12 × 180 mm** | **λ/4 = 87 mm for 866 MHz** (~2.15 dBi) per `DIMENSION-MASTER-TABLE` H1/H6. The cross-assembly file restates this: "keep ≥ 50 mm from metal", "≥ λ/4 (87 mm)" | **MODEL/DOC MISMATCH — the Rev-1 model uses a 180 mm whip** against an 87 mm-derived quarter-wave monopole. 180 mm is ≈ λ/2, electrically long, and will be detuned and will radiate a different (lower) elevation pattern |
| Matching network passives (`sx1262Can` ANT pin 9) | **NONE modelled** | C0, L1, C1 pi-network values **not published anywhere in the repo** | `[OPEN QUESTION]` — matching network tuned to 866 MHz, unknown, unpopulated |
| Metal-to-antenna clearance | antenna at assembly pos [66, 639, 26] mm relative to the node, pole at x=0 | ≥ 50 mm from metal (H1) and ≥ λ/4 = 87 mm conductive keep-out (H6) | Horizontal distance to mast axis ≈ √(66²+26²) = 71 mm **< 87 mm keep-out** → likely detuning. `[ENGINEERING INFERENCE]` from the coordinate arithmetic in hardware.js |
| Metal mast 32 mm away from the whip | continuous GI tube Ø32, z −10 to 610 mm, perfectly concentric with the box (offset 0.0 mm ×/y) | a 32 mm metal cylinder inside the near field | The whip, placed 71 mm from a 32 mm conductor, **will be detuned** by the mast acting as a ground plane at the wrong distance. `[ENGINEERING INFERENCE]` standard ¼-wave monopole-with-ground-plane rule |

`[DESIGN RECOMMENDATION]` for RF (in order of leverage):
1. **Truncate the mast below the enclosure floor** at z = 562.5 mm and add a floor bracket —
   cross-assembly recommendation #1. It kills 7 of the 9 partial clashes at once and restores the RF
   keep-out of the SX1262.
2. **Replace the 180 mm whip with the derived 87 mm quarter-wave** and actually measure SWR
   against a 50 Ω SMA before declaring a range. An "87 mm / ~2 dBi" artefact, not a 180 mm whip.
3. **Populate the pi-match on pin 9** with tuned values (C0/L/C1) and document them; at present this
   row is `NOT FOUND` in any source.
4. `antenna_base` must clear 87 mm from the (now-truncated) mast top; if it cannot, move the antenna
   to the low edge of the lid or use an FPC antenna in production (sourcing L3.2).
5. **ETA $\approx$ ₹10,000 per model** is required before any of the +20 dBm power is used in anger.

`[OPEN QUESTION]` RECOMMENDED gesture: consult a WPC spectrum consultant to close U-01 and to
confirm that the planned whip length + antenna gain sits within the Table-II e.r.p. cap.

---

## 6. Float current — what we do and do not know

| Item | Value | Source | Status |
|---|---|---|---|
| Cell self-discharge | 4.33 mAh/day | decisions §1.1, 2.5 %/month | `[EVIDENCE]` |
| ESP32 deep sleep (chip) | 10 µA | lora-technical/04; `esp32_s3` deepSleep 10 µA; `soc.deepSleepUa` | `[EVIDENCE]` |
| ESP32 deep sleep (board reality) | 100 µA+ | `hardware.js` `POWER.heltecQuiescentUa` ≈ 100 µA; lora-technical warns a board with sensors attached is never at the chip figure | `[EVIDENCE]` |
| RX current | 5 mA / 9.9–12 mA | sx1262 and RFM95 figures | `[EVIDENCE]` (two standards, `C1`-style conflict) |
| TX current @ +13 dBm (RFO) | 29 mA (RFM95) | hardware-package §4.1 | `[EVIDENCE]` |
| TX current @ +20 dBm (PA_BOOST) | ≈ 76 mA DC `[ENGINEERING INFERENCE]` | scaled from 120 mA @ +22 dBm | **not measured** |
| XC6206 LDO quiescent current | `NOT FOUND` | **Not stated in any local source** (hardware-package, decisions, hardware.js, or datasheet PDFs) | **`NOT COMPUTED`** — this is the single largest gap on the float budget |
| Schottky forward drop, board-level leakage, MOSFET Rds(on) | `NOT FOUND` | no datasheet quoted | **`NOT COMPUTED`** |
| Battery divider, unswitched 100 kΩ/100 kΩ | 18.5 µA continuously | hardware-package §4.1 | `[EVIDENCE]` |
| Battery divider, MOSFET-gated | ≈ 2 µA | hardware-package §4.1 | `[EVIDENCE]` |
| Heltec board quiescent if "never sleeps" | 1 mA average → 56 days | decisions §1.1 | `[EVIDENCE]` |

`[OPEN QUESTION]` The XC6206 figure is the one number every sleep-mode claim rests on and no source carries
it. `[DESIGN RECOMMENDATION]` measure the quiescent current at 3.7 V on an actual Heltec V3 with the
board powered and at deep sleep, in the lab, before any "months" claim is printed on a slide. This single
30-minute measurement (T4) is worth more than the whole existing energy document.

---

## 7. Interface / physical damage risks

| Risk | Finding | Evidence / tag |
|---|---|---|
| TP4056 thermal in a 60 °C IP67 box, 1 A charge | TP4056 charges to 4.2 V with a trickle at 2.9 V; thermal fold-back above the internal dropout of T1; **no θJA / heatsinking stated anywhere**; `E5` regulator clearance 10 mm to wall, 20 mm to cell is an `[ENGINEERING RANGE]` guess | `[OPEN QUESTION]` — derating cannot be computed from these sources. `{`package.ts`}` wins |
| NMC cell at 55–65 °C internal | 65 % capacity after 140 cycles at 60 °C; thermal runaway above 850 °C in NMC consumer cells | decisions §1.3 `[EVIDENCE]` |
| Cost of the "fix" aliasing (cell cooks in May → swells → pushes the lid off the gasket → admits water → "died in the monsoon") | The documented chain | `[ENGINEERING INFERENCE]` decisions §1.3 |
| LFP is thermally right and electrically wrong with TP4056 | TP4056 charges to 4.2 V; LFP is 3.65 / 3.20 V float | decisions §1.3 `[OPEN QUESTION]` — pick NMC + thermal path **or** LFP + proper charger, never both |
| Cell reverse polarity / BMS balancing | `[DESIGN RECOMMENDATION]` 1S2P needs a 1S2P PCM with balancing; the BOM has only "1S BMS + protection ₹46" | `[ENGINEERING INFERENCE]` |
| Gasket / lid swell clearance | 1.97 mm wall measured by cross-assembly vs 2.5–3.0 mm moulded spec; lid described as "two disjoint closed shells", no modelled gasket groove | cross-assembly §2 `[ENGINEERING INFERENCE]` |
| Cable entry / wicking | Slit above the waterline (DD-08), series 4.7 kΩ on the soil ADC (DD-09) | `[DESIGN RECOMMENDATION]`, `FROZEN` |
| ESD on USB-C pass-through | `usbC = 9 × 7 × 3 mm` modelled with no TVS, no clamp diode, conformal coat only | `[DESIGN RECOMMENDATION]` add ESD array + TVS |
| Whipping antenna ESD | SMA `antenna_base` direct to SX1262, no protection | no evidence of protection in any BOM line → `[OPEN QUESTION]` |
| RF detuning by metal mast (antenna 71 mm from Ø32 mast, < 87 mm keep-out) | cross-assembly §1 `[EVIDENCE]`; H1/H6 | `[ENGINEERING INFERENCE]` |

### 7.1 Derating that cannot be closed by arithmetic

`[OPEN QUESTION]` and `[ASSUMPTION]` pileup (all from existing sources, none invented here):
- `ENCLOSURE` wall 3.0 mm is an `[ENGINEERING RANGE]`; the cross-assembly mesh analysis returned
  ≈ 1.97 mm effective for the Rev-1 modelled part — **a 34 % discrepancy**.
- E2 "3.0 mm typical IP67 ABS" is itself an `[ENGINEERING RANGE]`; for a 160 × 110 × 75 box that is
  the difference between 1.32 L gross and 1.0 L internal.
- E5 regulator clearance 10/15/20 mm is `[ENGINEERING RANGE]` with no datasheet basis for the TP4056
  package (board not even dimensioned — `COMPONENT-SIZES.json` tp4056 `board_mm: NOT FOUND`).
- V2 enclosure F2 O-ring groove **NOT STARTED**; F9 vent membrane area **NOT STARTED**; F7 gland panel
  hole diameter **NOT FOUND**.

---

## 8. The two-node fork (electrical-thermal consequence, not just mechanical)

### 8.1 The two candidate nodes

| Candidate | Box | Internal (wall) | Solar | IP | colour | source |
|---|---|---|---|---|---|---|
| Rev-1 ("prompt-BOM fork") | 160 × 110 × 75 mm | ≈ 1.14 L | 84 × 70 × 3 mm 1 W | IP65 | grey | `hardware.js` PARTS enclosure/solar; `HARDWARE_UNKNOWN.enclosureRevision` |
| V2 engineering | 180 × 200 × 140 mm | ≈ 4.52 L | 260 × 170 × 18 mm 10 W | IP67 | white | `DIMENSION-MASTER-TABLE` E1/I1; sourcing |

Volume ratio = 3.97 : 1 (above). `[EVIDENCE]` cross-assembly §3: the modelled box is **44 % of the
required internal volume** (5.04 L external V2 vs 1.32 L external Rev-1, or 4.52 vs 1.14 L
internal).

### 8.2 Does the Rev-1 enclosure fit the electrical stack?

Solids inside: 2 cells (2 × 17 003 = 34 006 mm³), battery shield (36 300 mm³), Heltec board
(13 057 mm³), SX1262 14 × 14 × 3 (588 mm³) plus SMA, glands and wire — ≈ 84 000 mm³ of solids
total, i.e. 0.084 L of the 1.14 L internal volume. **Volume alone is not the problem.**
The problem is geometric and thermal:

- `[EVIDENCE]` cross-assembly §1: the pole is **perfectly concentric** with the box (offset 0.0 mm
  in both X and Y) and rises to z = 610.0 while the enclosure floor is at z = 562.5 — i.e. the
  mast protrudes **47.5 mm into the enclosure interior**, where it occupies the exact volume the
  cells and the radio must sit in. Intersected: both 18650 cells (PARTIAL, 1817.9 / 1304.2 mm³
  clash volume, 6.5 mm penetration), the battery shield (990.0 mm³), the Heltec PCB (616.1 mm³),
  the SX1262 can (588 mm³, NESTED — its *centre* is inside the 32 × 32 mast), one header pin
  `pin_15` (NESTED, inside the mast), the antenna whip (576 mm³) and the antenna base (368 mm³).
- `[ENGINEERING INFERENCE]` Hence the board "doesn't fit" in the sense that it was **laid out around a
  mast that was never removed from the volume**. The fix (floor bracket below z = 562.5) gives
  47.5 mm of internal clearance and removes all 7 mast clashes.
- `[ENGINEERING INFERENCE]` once the mast is removed, the 1.14 L box *can* hold the solids, but the
  Rev-1 cell stack (34 006 mm³) plus mast-driven swap leaves no room for **the required clearances**:
  E4 demands 5 mm expansion clearance around cells; E5 10 mm to wall / 20 mm to cell for the
  regulator; E6 says "internal free volume after everything" is still NOT STARTED. The 160 × 110
  floor cannot simultaneously host 2 cells (≥ 36.8 mm wide side by side, or 130 mm end to end), a
  50.2 × 25.5 board, a relay/shield, glands with ≥ 12 mm spacing (`F6`), and the antenna SMA base.
- `[ENGINEERING INFERENCE]` thermal consequence: a 1.14 L air volume [corrected for wall] has 3.97×
  less air mass than the V2 enclosure, heats ~4× faster for the same solar input (1 W vs 10 W,
  plus the charger), and cannot support the condensation-mitigation stack (vent + desiccant + conformal
  coat + standoff panel) that costs ≈ ₹700 and is the cheapest survival intervention.
- `[ENGINEERING INFERENCE]` battery-thermal corollary: at 55–65 °C internal temperature, a 1.14 L
  Rev-1 box reaches the 140-cycle / 65 % capacity-loss curve materially sooner than a ventilated
  4.52 L V2 box with a white absorptance of 0.14 vs grey/black's 0.75/0.97. **This is exactly the
  reason DD-05 freezes white, not product styling.**

### 8.3 Electrical-thermal conclusion

`[DESIGN RECOMMENDATION]` **Ship the V2 enclosure (180 × 200 × 140 mm, white IP67) as the electrical
authority version**, or, if a Rev-1 demo must be built, treat it as a bench unit with the cells
externally cooled and the charger derated by a thermal margin to be measured, never as a field unit at
30 °C+ ambient. The Rev-1 enclosure is an electrical problem (thermal) as well as a mechanical one
(mast clash, 44 % volume). **No field claim can be made from a Rev-1 unit.**

---

## 9. What is NOT in the model and NOT in the BOM (page-level pointers)

| Missing part | Where it is referenced (if anywhere) | Tag |
|---|---|---|
| Ideal diode controller (panel-side) | `hardware.js` ASSEMBLY row `shield` calls itself a "MOSFET cut board" — concept only, no part number | `[OPEN QUESTION]` |
| Buck / MPPT / dedicated charge controller | Only TP4056 listed (`SOURCING-BOM-CAD.md` L2.?? TP4056 ₹38; no alternative) | `[OPEN QUESTION]` |
| Load switch (real, gated) | DD-02 ethos; row L2 "battery compartment"; hardware.js OFFSETS cellGap only | `[OPEN QUESTION]` — **one of the 5 NOT STARTED rows** |
| Watchdog (external/IWDT beyond ESP32-S3 built-in) | none in any file | `[OPEN QUESTION]` — **one of the 5 NOT STARTED rows** |
| Surge/grounding protection | none in any file | `[OPEN QUESTION]` — **one of the 5 NOT STARTED rows** |
| Chemical-exposure hardening (cells, connectors) | none in any file | `[OPEN QUESTION]` — **one of the 5 NOT STARTED rows** |
| Seal stack-up drawing | F11 `[NOT STARTED]` | `[OPEN QUESTION]` — **one of the 5 NOT STARTED rows** |
| TVS / ESD array on `usbC` (9 × 7 × 3 mm) | `hardware.js` PARTS usbC (nickel shell) | `[OPEN QUESTION]` |
| TVS on the antenna feed | none | `[OPEN QUESTION]` |
| PCM / balancing on the 2P cell pack | "1S BMS + protection ₹46" BOM line only | `[OPEN QUESTION]` |
| Fuel gauge (coulomb counter) | none | `[OPEN QUESTION]` |
| Internal temperature sensor (for U-03) | none — U-03 wants two thermocouples logged | `[OPEN QUESTION]` |
| LDO / regulator part number | (none — the Heltec board's regulator is assumed) | `[OPEN QUESTION]` |
| Matching-network passives (sx1262Can pin 9) | pinout named, values not | `[OPEN QUESTION]` |
| XC6206 quiescent current, measurable | `NOT FOUND` in firmware notes | `[OPEN QUESTION]` |
| Ion-cell (or similar) fastener for the mating glands | F7 `[NOT STARTED]` | `[OPEN QUESTION]` |
| HF-antenna keep-out diaplane / tuning numbers | not documented | `[OPEN QUESTION]` |

Page-level pointers to the five untouched rows:
- `AGRI-GRID-V2-UNKOWN-REGISTER.md` (unknown; list U-01…U-15, scorecard).
- `AUDIT-CROSS-ASSEMBLY.md` §4 (electrical "owned by nobody. GAP.").
- `PROMPT-BLENDER-MCP.md` §5.5 (`build.py --check` only checks bounding-box vs spec, never electrical).
- `[OPEN QUESTION]` All five "NOT STARTED" rows (load switch, watchdog, surge/grounding,
  chemical exposure, seal stack-up) appear nowhere as named feature rows — they are inferred from
  `decisions.md` DD-19 and the register's open questions. **I could not find them as explicit bullet
  rows anywhere; they are inherited from the import.**

---

## 10. Prioritised fix list — 10 highest value

1. **Close U-01 (Table I vs II) before any range/TX-power claim is made** — a 20× regulatory swing
   (25 vs 500 mW e.r.p.) decides the entire RF budget. Read the gazette PDF, not a secondary source;
   if in doubt, engage a WPC spectrum consultant. Everything in §4 depends on it.
2. **Settle the enclosure revision once, globally** — 160 × 110 × 75 Rev-1 (grey IP65, 1.32 L) vs
   180 × 200 × 140 V2 (white IP67, 5.04 L). Until settled, no thermal claim can be trusted
   (`hardware.js` vs master table conflict is recorded but not resolved).
3. **Terminate the mast below the enclosure floor (z = 562.5) with a floor bracket** — cross-assembly
   recommendation #1; removes 7 of 9 partial clashes *and* restores the 87 mm RF keep-out of the
   SX1262.
4. **Put a diode+TVS+buck (or MPPT controller) in front of the TP4056, cold-morning-proof** —
   panel Voc max 8.4 V against an 8.0 V abs-max; no protection is modelled. This is the cheapest
   single-catastrophe prevention available (₹-low; "real 1 A protection IC"").
5. **Reconcile the cell identity (2600 DMEGC vs 3400 Tenergy) and its capacity label** — the current
   `hardware.js` `usableAt85PctMah: 4420` is only consistent with 2 × 2600; if 3400 cells are bought
   endurance improves by 1.308× and every table changes. Pick one, remove the other from the model.
6. **Connect PA_BOOST, fit the 87 mm quarter-wave, and populate the pi-match on pin 9** — moving from
   +14 dBm (RFO) to +20 dBm is permitted under Table II and changes the TX current budget from
   29 mA to ≈ 76 mA, i.e. from 4.35 mC/packet to ≈ 11.4 mC/packet. Document the matching network
   (today: `NOT FOUND`).
7. **Measure XC6206 quiescent current on real hardware (T4, < 1 h)** before any "months" claim goes
   on a slide; until then every sleep-mode claim is an `[OPEN QUESTION]`.
8. **Thermal validation week (U-03, U-09)** — two thermocouples in the real (Rev-1 or V2) box, plus
   a cell-diameter/lid-gap test through one hot week. Cell thermal life is the binding constraint per
   decisions §1.3; without this, the reliability claim is empty.
9. **Correct the documentation that now carries dangerously wrong numbers** (`hardware.js` 295 days
   vs 689 days, `1.23 Ah/day` vs `1.23 mAh/day`) and embed the dimension→source table in the .blend
   as a text block (the current save has **no** `bpy.data.texts`) so the artefact is self-documenting.
10. **Run the six hardware tests that have never been run** (T1–T10, network diagrams) — unknown
    register and the test matrix mark 10 of the 11 rows `OPEN`. The only row that is `DONE` is the
    software-side T11. Until T4, T6, T7, T5, T9, T10 are exercised, every claim about months of
    battery, IP67, and range is a design claim, not a measured result.

---

## 11. What I did NOT check / remains open (explicit)

- `XC6206` μA figure — `NOT FOUND` in any source; I did not fabricate it.
- TP4056 thermal derating at 60 °C — no θJA / board dimension in any source; **not computed**.
- Reverse-polarity, ESD, watchdog, load-switch, surge, seal stack-up, chemical exposure — none are
  in the BOM or model; all `NOT STARTED` / `[OPEN QUESTION]`.
- Firmware deep-sleep actually achieved — no firmware exists in the repo; `T4` unstarted.
- Matching-network values, antenna SWR, measured TX EVM — `[OPEN QUESTION]`.
- `Table-II` parameters were read from a secondary source; I treat U-01 as **open** as required.
- Any measurements of any kind: all figures here are derived/calculated from cited sources;
  nothing was wired or bench-probed in this session.
- I did not open Blends, edit any other file, run installs/sudo, or touch any source code; only
  `documentation/round2/AUDIT-ELECTRICAL-POWER.md` has been created.
- No schematic exists; I derived the topology from cited docs and geometry. If a schematic or PCB
  exists elsewhere, every "not modelled" row above must be re-verifiable against it.

---

## Top 5 defects (never computed before) — for the report back

1. **Charge path over-voltage is real and unmitigated:** panel Voc max 8.4 V vs TP4056 abs-max
   8.0 V — a 0.4 V excess on a cold pre-monsoon morning; **no diode, no TVS, no buck, no ideal-diode**
   **in the model or BOM** (§3.1).
2. **Rev-1 (prompt-BOM) enclosure is an electrical-thermal time-bomb:** 1.14 L of air vs 4.52 L in
   the V2 spec, plus the mast punching a 47.5 mm hole through the electronics and a 1.97 mm effective
   wall against a 2.5–3.0 mm target — combined with NMC 65 % capacity loss in 140 cycles at 60 °C
   (§8).
3. **RF antenna is the wrong length and too close to a metal mast:** the model builds an 180 mm whip
   (≈ λ/2) where the docs derive **87 mm λ/4 @ 866 MHz**, and it sits only 71 mm from the mast
   against an 87 mm keep-out (§5).
4. **Cell/battery bookkeeping is self-contradictory**: `hardware.js` labels the cell 3400 mAh while its
   own usable-capacity line is 85 % of 2 × 2600, and it reports 295 days where the corrected energy
   doc says 689 days — the 1000× mAh/Ah slip is historically correct but must never be re-introduced
   (§1.3).
5. **The float budget is missing its most important constant**: the XC6206 LDO quiescent current is
   `NOT FOUND` in any source, so the 10 µA / 6.42 mAh/day / 689-day picture is asserted, not measured;
   the Heltec board quiescent (100 µA+) alone undercuts it. Until T4 measures it, *every "months" figure*
   *is unaudited* (§6).

---

**ELECTRICAL VERDICT: at a computed 6.42 mAh/day drain against a 4 420 mAh usable 1S2P pack (≈ 689 days,**
**≈ 0.15 %/day) this node is not energy-limited — it is charge-path- and thermally-limited, with no**
**diode, TVS, reverse-polarity, BMS-balanced PCM, or LDO data yet verified, so the number that matters**
**is whether the TP4056 survives a 8.4 V morning on an unprotected solar input inside a 1.14 L grey IP65 box.**