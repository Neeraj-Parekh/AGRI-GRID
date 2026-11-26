# AGRI-GRID V2 — Cycle 5 Plan: Make It Real (SPACE layer, components, and the logic)

**Date:** 2026-09-30 · **Run:** `exp-run-muk0xvzn` · **Status:** plan ready, awaiting
fabrication answers

---

## 1. Setup summary (brief §-compliant)

| Field | Value |
|---|---|
| **Goal** | Replace the `SIMULATED` SAR with a **measured, real** space layer, and turn the research into a buildable parts list a student team can actually assemble |
| **Scope** | `backend/agri_api.py` (evidence layer), new `backend/space/` optical+SAR adapter, `documentation/round2/`, `frontend/src/three/`, remote Blender box (light use only) |
| **Metric** | `round2_score` v3 (higher) — method compliance + claim discipline, with 15 pts locked behind real bench measurements |
| **Direction** | higher |
| **Verify** | `python3 score_round2.py` |
| **Guard** | `python3 guard_round2.py` |
| **Run mode** | foreground, continuous |
| **Stop** | user stop · configured condition · needs_human · completion requires review |
| **Blocked on** | `QUESTIONNAIRE-FABRICATION.md` — 5 answers change the design |

---

## 2. The SAR audit changed the story — for the better

**The 51 GB tree contains a real, measured, honestly-audited model.** But not the one the
headline number refers to.

| Lineage | State | Measured accuracy | Usable? |
|---|---|---|---|
| **Gujarat 2026** `quick_report/gujarat_2026/` | **LIVE** (Sep 2026, today) | per-chip mIoU **0.4192**; 3-seed band **[0.4050, 0.4192] mean 0.4122 ±0.0071**; **protocol-clean official 90-chip test = 0.3817**; Bolivia OOD **0.4382** | **YES — this is the one** |
| Pune `UNet6ChRobust` | stale | "Best IoU 0.8955" is a **training-set** number; transfer collapsed to **0.077 / 0.037 / 0.344** | **NO — never quote 0.8955** |
| CatBoost | dead | 200 iterations logged, `test_metrics: []`, no `.cbm` anywhere | NO |
| `change_detection/` | **empty directory** | — | must be written |

**Architecture:** ResNet-34 U-Net (`smp`), input `[VV_dB, VH_dB, PR=VV−VH]`, BCE+Dice, 512²,
trained on **Sen1Floods11** (4,384 weak + 431 hand-labelled).

### What the owner's own audit already retracted — use this, it is gold

Their `autoresearch-memory.md` retracts eight of its own claims. That self-audit is the
single most credible thing in the repository, and **judges should be shown it**:

- The SimCLR negative result is **INVALID** (batch-interleaving bug).
- The "+0.0303 label gain" is **CONFOUNDED**.
- The ledger's `pass/pass` was **hard-coded** for 23 rows.
- `autoresearch_verify.py` **never touches the real data loader**.
- A CRF was **never run**.
- **82.7 % of weak chips (3626/4384) share events with val/test**, inflating validation
  by ~0.036 — this is *why* the official clean number is 0.3817 and not higher.

`ABLATION_COMPLETE_V3_READY.md` is headed "ABLATION COMPLETE" but every number in it is
**`Expected: 0.78-0.86 IoU`** — a projection, with no results file anywhere. **Never cite it.**

### ⚠ Security — act on this
`results/autoresearch-memory.md:102` contains **an SSH password in cleartext**. Rotate that
credential before sharing or submitting anything from that tree.

### The prize, stated honestly
Today AGRI-GRID's SPACE layer is a **function that returns a string**. It could become: a
real Sentinel-1 model with a **protocol-clean 0.3817 per-chip mIoU**, a 3-seed
**0.4122 ± 0.0071**, an out-of-distribution test at **0.4382**, plus a 99-site all-India
transfer curve — a published-grade, independently-audited number **no hackathon demo will
have**. Plus a real preprocessing chain (RTC, Gamma-MAP despeckle, PR, LOS→ESRD,
WorldCover∩WorldPop masks) that is MIT and unit-tested.

---

## 3. Open-source decision (verified via GitHub/PyPI/HF APIs)

| Gap | Decision | Detail |
|---|---|---|
| **Optical water indices** | **ADOPT `spyndex`** | 253★, MIT, `pip install spyndex`. 280 indices. I verified the stored formulas: NDWI (G,N), MNDWI (G,S1), NDMI (N,S1), AWEInsh, NWI, WI1. **~50 lines, no training, no GPU, trivially defensible in a demo** |
| **Paddy/AWD-specific SAR** | **Use as a prior, not a model** | `microsoft/rice-irrigation-mapping-s1s2` — 13★, MIT, **Punjab India, Kharif 2024**, 1,400 field polygons. F1 **0.74** for AWD-vs-continuous-flooding. **But** it is plot-level classification, features are de-identified, and the authors concede S1's 12-day revisit **cannot** see AWD's faster irrigation cycles. Honest framing: "independent prior evidence", never "0.74 IoU" |
| **Fusion** | Optional, **quote no number** | `IBM/terratorch` 863★ Apache-2.0 + `ibm-granite/granite-geospatial-uki-flooddetection` (ungated, Apache-2.0). Card publishes **no metric**. Its σ⁰ dB **clip to [−35, 10]** is a reusable trick for our own pipeline |
| **Temporal change detection** | **Write it yourself (~100 lines)** | `MintPy` 834★ is the only maintained S1 machinery, but it is **InSAR deformation** — the backscatter module is **gone** (`PySAR` now redirects to MintPy) and it is **GPL-3.0**. For ΔdB on co-registered GRD, nothing maintained exists. Cheaper and more controllable to write |
| **Pretrained checkpoints** | **REFUSE ALL** | Every candidate fails: `flood-foundation-*` takes DEM + precipitation and outputs flood-depth *categories* (not a segmenter) with **no numbers**; a SegFormer flood model has licence `other` and empty results. The one real number in the space is a **2022** paper at **0.53–0.81 IoU** — do not let anyone conflate it with the 2025 granite model |
| **Preprocessing** | **DO NOT SWAP** | HyP3 exists and is good, but swapping **retroactively invalidates the 0.3817 measurement** and adds a network service with Earthdata auth to a live demo. Silent numerical drift is the worst outcome. Optionally *add* HyP3 GRD as an independent QA channel |
| **Data access** | Use **eodag** (435★ Apache-2.0) or the Copernicus Data Space API | `sentinelsat` (1018★) is **ARCHIVED** since 2024-10-02 |

**Bottom line:** the fastest real gain is a **50-line optical NDWI/MNDWI branch via
spyndex**, not a downloaded model. A checkpoint with no published number is worse than
15 lines you can explain to a judge.

---

## 4. Component list — what we actually need

Pending printer answers, designed to the conservative envelope: **max printed part
200 × 200 mm, 2.0 mm walls, PLA/PETG only** (no enclosure ⇒ ABS/ASA excluded — they warp
without a heated chamber).

### Per node (×3, or ×4 with the gateway-adjacent node)

| Block | Part | Indian price | Notes |
|---|---|---|---|
| **Compute** | **ESP32-C3 SuperMini** | ₹259–269 | replaces ESP-12/ESP8266: 11 mA TX vs 300+ mA, RISC-V, far more GPIO. **Do not build on ESP-12** |
| **Radio** | **RFM95W-868S2** (SX1276) | ₹676 | must be the **-868S2 band-limited** part. Leave **PA_BOOST unconnected** unless Table II is confirmed |
| | 868 MHz whip ≤2 dBi | import-only ⚠ | the genuine sourcing gap. **FPC antenna is the production answer** |
| **Water** | **A02YYUW** in a 100 mm stilling well | ₹2,254 | **datasheet says 100° beam**, not 15° or 60° — three values in the wild. 3 cm blind spot is the reason it beats JSN-SR04T's 21 cm |
| | 2 W face heater + MOSFET | ~₹150 | industrial fix for the documented condensation failure of *both* ultrasonic parts |
| | Staff gauge, printed | ~₹40 | the physical reference the digital reading is checked against |
| **Soil** | Capacitive probe ×2 (10 cm, 30 cm) | ₹52 ea | in a printed cartridge with its own O-rings |
| **Temp** | DS18B20 | ~₹150 ⚠ | + water temp at the transducer for depth compensation |
| **Power** | 18650 2600 mAh ×2 + 1S BMS | ₹112 ea + ₹46 | **2 cells, not 1** — thermal, not capacity, is the constraint |
| | **15 W / 6 V solar** | **₹786** | ₹52/W vs ₹80/W for the 3 W. Highest-value line in the whole BOM |
| | Schottky + 5.1 V TVS | ~₹30 | **TP4056 abs-max input is 8.0 V; a 6 V panel's Voc is 7.2–8.4 V** |
| | Load switch | ~₹80 | the brief's "power sensors, measure, sleep" — never chosen until now |
| **Sealing** | ABS IP67 280×200×140 | ₹620 | **white** — solar absorptance 0.14 vs 0.97 black. Biggest single thermal decision |
| | CNLINKO YM20 8-pin IP68 | ₹499 | 30-second sensor-head swap |
| | ePTFE vent | **NOT FOUND** ⚠ | quote-only. Get the Gore quote before ordering anything else |
| | 2 × M16 nylon gland | ₹120 | ≥12 mm apart |
| **Printed** | Mast collars, bushings (POM), split-pin guides, anchor, solar bracket, probe cartridges | filament only | **all must be ≤200 mm — this is what the printer answer gates** |
| **Mechanical** | 32/25/20 mm GI + 6063 tube, split pins, guy line, hi-vis band, PVC sleeve | ~₹650 | anchor gets **gravel + bentonite bedding**; the bottom 300 mm gets a sleeve |

**Level 2, 3 nodes + gateway ≈ ₹31,000–35,000** (3 × ~₹9,800 + ₹4,345 gateway), of which
**₹1,200/node is unpriced** (the vent).

### From your storage — fill this in tomorrow (D1–D9)
Every item above you already own is free. The BOM is ~60 % cheaper if you have the
sensors, MCUs, LoRa modules and cells already. **A microamp multimeter (D9) is the single
most valuable thing to confirm** — it is the only way to measure sleep current, which is
test T4 and the one measurement the metric explicitly rewards.

---

## 5. The logic — how to tell it, so they understand the system

This is the part judges must leave understanding. Not the dashboard. **The argument.**

> **A paddy field does not behave uniformly.** One sensor tells you what happened at one
> point in one place at one moment. **That is a measurement, not evidence.**
>
> AGRI-GRID is a system for turning one measurement into evidence, and it does it in four
> steps a judge can follow:
>
> **1 — Identity.** Every packet carries node, zone, sequence, device timestamp, CRC, and
> the gateway's own RSSI/SNR. So a number can always be traced to *a place and a moment*,
> and you can prove whether the link that delivered it was healthy. A reading with no
> identity cannot enter an evidence chain.
>
> **2 — Spatial disagreement.** Four nodes in one field, compared against each other. When
> B2 drops at 1.65 cm/h while A1, C3 and D4 are at 0.06 cm/h, that is not an anomaly in a
> reading — it is **evidence the field is not uniform**, which is the actual problem
> statement. (Our own test harness reproduces exactly this.)
>
> **3 — Independent corroboration from space.** A satellite sees the same field without
> touching it. If the ground says wet and space says wet, confidence rises. **If they
> disagree, the system does not average them away — it flags DISCREPANCY and sends a
> human.** That is the entire product.
>
> **4 — Honesty about the instrument itself.** Our satellite model is not a black box
> claiming magic. It is published-grade: **0.3817 per-chip mIoU on a protocol-clean 90-chip
> official test set**, 0.4122 ± 0.0071 over three seeds, 0.4382 out-of-distribution, and
> our own audit **retracts eight of its own claims** because 82.7 % of one label set leaked
> between train and validation. **A judge can trust a number that arrives with its own
> failure analysis attached.**
>
> The moat is not a better map. It is that **every number on the screen can name where it
> came from, how good the link was, whether it is corroborated, and what we do not yet
> know.** Where we have no measurement, the interface says `UNKNOWN` — because a system
> that admits what it cannot do is worth more than one that quietly invents it.

**The 30-second version if you get interrupted:** *"One sensor is a reading. Four sensors
plus a satellite plus an honest confidence number is evidence. We built the part that turns
one into the other, and we publish the accuracy of the satellite so you can check us."*

---

## 6. What this cycle does next

1. **spyndex optical branch** (~50 lines) into the evidence layer — real NDWI/MNDWI, no
   training. Replaces part of the `SIMULATED` string with a computed raster value.
2. **SAR adapter** wrapping the Gujarat model's real output, with the accuracy stated as
   **0.3817**, never 0.8955, and the confidence cap logic already in `/agri/evidence`.
3. **Change detection written ourselves** (~100 lines, ΔdB on co-registered GRD + per-field
   temporal median/MAD) because the directory is empty and nothing maintained exists.
4. **CAD for the printed parts**, gated on the printer answer, to the 200×200/2 mm
   envelope, built on the remote box with Blender 4.2.1 LTS headless — **light work only;
   the 9.9 GB ResNet34 training run must not be disturbed** (2.46 GB RAM free).
5. **The 11 `NOT STARTED` research rows** that only a bench or a site visit can close.

## 7. Traps recorded from this cycle — do not re-step in them

| Trap | Consequence if used |
|---|---|
| Pune 0.8955 IoU | It is a **training-set** number. Quoting it is a lie that a judge with a GitHub link can catch |
| `ABLATION_*.md` "Expected: 0.78-0.86" | Projections with **no results file**. Unmeasured |
| A02YYUW beam angle | **Three** values: datasheet **100°**, product page 60°, reseller 15°. A 100° cone over a 1.5 m standoff covers a 5 m circle — a stilling well is mandatory, not optional |
| "panel hole cutter" STEP files | Same length as the gland **body** (75.2 mm / 56.4 mm) — would cut a **75 mm-deep hole** |
| Heat-set insert STEP models | Read 3.24 / 4.32 mm OD vs real 4.0–4.6 / 5.0–5.7 mm |
| Hammond 1554 enclosures | **Polycarbonate, NEMA 4X/6P — not IP67.** Max ~95 mm height, so the **140 mm** requirement is unavailable free |
| "dual" 18650 holder | Misnamed: 65.00 mm is one cell; two side-by-side need ~38 mm |
| CNLINKO YM20 IP rating | Catalogue says IP65/67; current product pages say IP68/IPX9K. **Catalogue is older** |
| `sentinelsat` | **Archived** 2024-10-02, 1018★ and useless now |
| Every HF flood checkpoint | No published metrics. A checkpoint with no number is worse than 15 lines you can explain |
