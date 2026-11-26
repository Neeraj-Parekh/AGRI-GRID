# AUDIT — ELECTRONICS (adversarial placement audit)

**Agent:** AGENT ELECTRONICS
**Scope:** `heltecBoard_pcb`, `sx1262Can`, `esp32s3_block`, `usbC`, `oled`, `shield`, `cell_0`, `cell_1`, `cell_label`, `ds18b20_probe`, `ds18b20_boot`, and the 36 header pins `pin_00_*`…`pin_17_*`.
**Model:** `~/agri-grid-3d/out/agri-grid-node.blend` (130 objects, 71 materials, scene unit METRIC `scale_length = 1.0`).
**Session evidence:** `~/agri-grid-3d/out/audit-electronics/` — `measure1.json`, `measure2.json`, and 6 PNGs.
**All lengths are millimetres. Nothing in this report is scaled by 1000.**

---

## 0. HEADLINE: the lead I was given is REFUTED

`[EVIDENCE]` **The OLED does NOT overlap the SX1262 can.** Measured AABB separation:

| | X | Y | Z |
|---|---|---|---|
| `oled` | −55.0 … −41.0 | −5.0 … 5.0 | 591.6 … 593.1 |
| `sx1262Can` | −15.0 … −1.0 | −7.0 … 7.0 | 591.6 … 594.6 |
| **gap** | **26.000** | 0 (Y ranges overlap) | 0 (Z ranges overlap) |

Overlap volume **0.00 mm³**, penetration **0.00 mm**. The two parts are 26 mm apart in X. There is no collision, and none against `heltecBoard_pcb`, `shield`, or `esp32s3_block` either — the full `oled`-vs-everything sweep is in `measure1.json`.

`[EVIDENCE]` The suspicion was reasonable but the OLED is **not** where the real defects are. It is modelled at 14 × 10 × 1.5 mm, which is the size of the **glass**, not of a 0.96" module PCB — and that is a *dimension* error, not a *collision*. Meanwhile three genuinely fatal placement errors exist that nobody had flagged: the two cells interpenetrate by 6.4 mm, the DS18B20 boot resistor is 470 mm outside the box, and the USB-C is 25.9 mm inside it.

---

## 1. VERDICT TABLE

| part | exists | position (mm) | size (mm) | verdict | one-line defect |
|---|---|---|---|---|---|
| `heltecBoard_pcb` | yes | (−26.0, 0.0, 590.0) | 50.2 × 25.5 × 1.6 | **WARN** | Floats **26.70 mm** above the enclosure floor with no mount; contradicts Master-Table E3 (80 × 55 nom) |
| `sx1262Can` | yes | (−8.0, 0.0, 593.1) | 14.0 × 14.0 × 3.0 | **FAIL** | 14 × 14 contradicts the cited **QFN 6 × 6**; eats 15.3 % of board area; centred inside the mast footprint |
| `esp32s3_block` | yes | (−24.0, 5.0, 592.1) | 8.0 × 8.0 × 1.0 | **FAIL** | Intersects **4 header pins** by 0.50 mm; floats 0.80 mm above the PCB |
| `usbC` | yes | (−49.6, 0.0, 595.1) | 9.0 × 7.0 × 3.0 | **FAIL** | Buried **25.9 mm** inside the enclosure — no real USB cable can reach it; overhangs the PCB by 3.0 mm |
| `oled` | yes | (−48.0, 0.0, 592.35) | 14.0 × 10.0 × 1.5 | **FAIL** | Modelled as *glass*, not module; overhangs the PCB by **3.90 mm** (39.0 mm² cantilevered); floats 0.80 mm |
| `shield` | yes | (42.0, 0.0, 578.0) | 55 × 30 × 22 local / 55 × 22 × 30 world | **WARN** | 0.50 mm off the floor, 1.80 mm under the cells; **cannot be a cell holder** (55 < 65, 22 < 36.8); 1.50 mm mast intersection |
| `cell_0` | yes | (42.0, 0.0, 604.0) | 65.0 × 18.4 × 18.4 | **FAIL** | **Interpenetrates `cell_1` by 6.40 mm (7654.41 mm³)**; no terminals, so polarity is unmodellable |
| `cell_1` | yes | (42.0, −12.0, 604.0) | 65.0 × 18.4 × 18.4 | **FAIL** | Centre only 12.0 mm from `cell_0`; needs ≥ 18.4; no holder exists |
| `cell_label` | yes | (42.0, 12.0, 636.0) | 12.0 × 0.3 × 34.0 | **FAIL** | Pierces the lid (11.0 mm) and the enclosure top (15.5 mm); 2.65 mm off the cell; attached to nothing |
| `ds18b20_probe` | yes | (35.0, 32.0, 35.0) | 6.0 × 6.0 × 50.0 | **FAIL** | **502.5 mm below the enclosure floor**; no cable modelled to the board; Ø6 vs datasheet Ø7 |
| `ds18b20_boot` | yes | (70.0, 64.0, 95.0) | Ø6.8 × 6.0 | **FAIL** | **467.5 mm below the floor AND 5.6 mm outside the enclosure wall**; a 6.8 mm-Ø "resistor" is ~20× a 0603 |
| `pin_00_*` … `pin_17_*` (36) | yes (36/36) | y = 8.25 (all) | 2.54 × 2.54 × 5.0 each | **FAIL** | Pitch is perfect (2.54), but each post is a 2.54 mm **square** — 4× too fat; both "rows" are stacked in **Z**, both above the board |

**Existence:** 11/11 named parts present. 36/36 pins present (18 indices × 2). `[EVIDENCE]`

### Sourcing / honesty mapping — CONFIRMED ABSENT

`[EVIDENCE]` **`bpy.data.texts` is empty: `len(bpy.data.texts) == 0`.** The value→source honesty mapping is **NOT** embedded in the `.blend`. Additionally **zero objects carry custom properties** (`bpy.data.objects[*].keys()` is empty for every object), so there is no per-object source string anywhere in the file. A viewer opening the `.blend` sees geometry and colours only — no provenance, no confidence tag, no `NOT FOUND` marker.

`[EVIDENCE]` **`COMPONENT-SIZES.json` has 26 keys. None of them is any of my parts' names.** Full key list:

`a02yyuw, ads1115, cell_18650, cnlinko_ym20, ds18b20, enclosure, esp12_esp8266, esp32_c3_supermini, esp32_c3_wroom_02, fastener_m3, fastener_m4, gland_m16, hdpe_40, holder_18650, insert_brass, jsn_sr04t, keypad_4x4, lcd_16x2, rfm95w, solar_panel, split_pin, stilling_well, tp4056, vent_eptfe, washer, whip_antenna`

- **No entry at all** (worse than `NOT FOUND` — simply absent): `heltec` / Heltec WiFi LoRa 32 V3, `sx1262`, `oled`, `usb_c`, `shield`, `esp32_s3` / `esp32s3`, `pinheader`, `ds18b20_boot`, `resistor`.
- **Covered:** `cell_18650` (DMEGC p3) and `ds18b20` (SparkFun p1) only.
- `[EVIDENCE]` The two `esp32_c3_*` keys cover the **alternative BOM that was never shipped**, not the bench board. The `rfm95w` key likewise belongs to the C3+RFM95W either/or option. So the parts actually modelled have strictly *less* sourcing than the parts that were abandoned.
- `[EVIDENCE]` **Cross-audit integrity defect:** `documentation/round2/AUDIT-ELECTRICAL-POWER.md` lines 25 and 235 cite "`COMPONENT-SIZES.json` … `sx1262`" and "QFN 6 × 6 mm (`COMPONENT-SIZES.json` sx1262)". **That key does not exist in the file.** The QFN 6 × 6 number is correct, but its stated provenance is phantom. Not my file to fix; flagging it.
- `[EVIDENCE]` `AGRI-GRID-V2-DIMENSION-MASTER-TABLE.md` contains **no object-name rows** for any of my parts. Section E has generic rows only: E3 (PCB L×W, nominal **80 × 55**), E4 (2 × Ø18×65), E5 (regulator clearance). **`heltecBoard_pcb` is 50.2 × 25.5 — the model and the master table disagree about what the PCB is.** One of them is wrong and nothing records which.

### Dimension check against the only local sources

| part | modelled | source | doc path | verdict |
|---|---|---|---|---|
| `heltecBoard_pcb` | 50.2 × 25.5 | 50.2 × 25.5 × 10.2 | `documentation/lora-technical/01-heltec-wifi-lora-32-v3-specs.md:23` | **MATCH** ✓ |
| `cell_0`/`cell_1` | Ø18.4 × 65.0 | Ø18.25 ±0.2 × 64.95 ±0.2 | `documentation/round2/datasheets/inr18650-26e-dmegc.pdf` p3, via `COMPONENT-SIZES.json:cell_18650` | **within tolerance** ✓ |
| `sx1262Can` | 14 × 14 × 3 | **QFN 6 × 6 mm (48-pin)** | `documentation/lora-technical/02-sx1262-lora-chip-specifications.md:34` | **CONTRADICTION** — 14 × 14 is not the SX1262 package |
| `ds18b20_probe` | Ø6.0 × 50.0 | Ø7 × 26 mm probe, 6 ft cable | `COMPONENT-SIZES.json:ds18b20` (`ds18b20-waterfront-probe-sen11050-sparkfun.pdf` p1) | **DEVIATION** — 1 mm thin, 24 mm long; no cable modelled |
| `oled` | 14 × 10 × 1.5 | "0.96-inch 128×64 OLED", no module dims published | `01-heltec-wifi-lora-32-v3-specs.md:21` | **UNSOURCED** `[ASSUMPTION]` |
| `usbC`, `shield`, `esp32s3_block`, `cell_label`, `ds18b20_boot`, 36 pins | — | — | — | **UNSOURCED**, no doc path exists |

`[ENGINEERING INFERENCE]` **`sx1262Can` is a fabricated part.** A 14 × 14 mm metal can is 196 mm², **15.3 %** of the 50.2 × 25.5 board. The cited source says the SX1262 is a 6 × 6 mm QFN, 36 mm², **2.8 %** of the board. The modelled can is 5.4× the correct footprint area. It is almost certainly the RF shield region mistaken for the chip, and it drives the whole radio-end layout.

`[ENGINEERING INFERENCE]` The ESP32-S3FN8 8 × 8 mm footprint is right, but the block is **1.0 mm** tall and — more damningly — sits at y = 1.0 … 9.0, which is the *same y band as the header row* (y = 6.98 … 9.52). The MCU and the connector occupy the same 8 mm of board.

---

## 2. HEADER-PIN PITCH VERIFICATION

`[EVIDENCE]` Measured directly from the 36 pin `location` vectors.

| metric | measured | nominal | deviation |
|---|---|---|---|
| pin count | **36** | 2 × 18 | 0 ✓ |
| unique X positions | 18 | 18 | 0 ✓ |
| unique Y positions | **1** (all y = 8.25) | 2 (dual-row) | **−1 row** ✗ |
| consecutive X pitch (all 17 deltas) | **2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54, 2.54** | 2.54 | **0.000 mm on every gap** ✓ |
| first-to-last centre span | 43.180 | 17 × 2.54 = 43.180 | **0.000** ✓ |
| Y pitch | **0.000 mm** | 2.54 | **−2.54 mm** ✗ |
| Z separation between the two "rows" | 2.300 | — | see below |
| pin cross-section | **2.54 × 2.54 mm square** | ~0.64 × 0.64 mm square | **4.0× too fat** ✗ |
| pin length | 5.000 | ~5.5 mm post | −0.5 mm, acceptable |
| header inset from board ends | 2.24 mm / 2.24 mm | `[PROTOTYPE ASSUMPTION]` | unknown |

**Pitch verdict: PASS, exactly.** `[EVIDENCE]` Every one of the 17 inter-pin gaps is 2.5400 mm. The span is 43.180 mm. There is no drift.

**Everything else about the header: FAIL.** `[EVIDENCE]`

1. **The `_4.6` / `_11.9` suffixes are Z centres, not a second row.** The task brief describes them as "two per index: `_4.6` and `_11.9`" implying a dual-row 1×18. They are not. All 36 pins sit at **y = 8.25**. `_4.6` pins have z = 594.6, `_11.9` pins have z = 601.9. The header is a **single row in Y, duplicated vertically in Z**.
2. **Both rows are above the board.** `[EVIDENCE]` `01-heltec-wifi-lora-32-v3-specs.md:25` says "2×18 header pins". On the real part the second 18-pin header is on the **underside** of the PCB. Here: PCB spans z 589.2 … 590.8; lower pin row spans z 592.1 … 597.1; upper row spans z 599.4 … 604.4. **Both rows are on top**, and neither touches the board.
3. **The lower row floats 1.30 mm above the PCB.** `[EVIDENCE]` A header pin is soldered through the board. Here its lowest face is at 592.1 and the board top is at 590.8 — a 1.30 mm air gap across all 18 pins, with no plated holes, no solder fillets, and nothing joining pin to board.
4. **2.30 mm of nothing between the two rows.** `[EVIDENCE]` Visually obvious in `electronics-pins-on.png` — two floating gold combs, one above the other, with a visible gap, hovering over a black board they do not touch.
5. **The posts are 2.54 mm square.** `[EVIDENCE]` Volume 32.26 mm³ per pin; a real 2.54 mm post is ≈ 2.25 mm³. The builder appears to have used the **pitch** as the post **width** — 36 pins totalling 1161.3 mm³ of gold-plated brass where the real part is ≈ 81 mm³, a **14× volume error**.
6. **The ESP32-S3 block is driven through four of them.** See §3.

---

## 3. INTERFERENCE TABLE

`[EVIDENCE]` Full AABB pairwise sweep over all 130 scene objects → 281 overlapping pairs. 184 of those involve the 44 `dimlead_*` / `dim_*` annotation helpers, which are 0.5 mm-thick leader lines that trivially intersect everything and are excluded. Below are the 97 remaining, filtered to those involving my parts.

### 3a. IMPORTANT METHOD NOTE — the enclosure is a solid brick

`[EVIDENCE]` `enclosure` has **16 vertices and 6 faces**. It is a closed box with **no interior cavity**. So *"part X overlaps `enclosure` by N mm³"* is a **false positive** for every part inside it — you cannot be "inside" a model with no inside. Rows marked *(FP)* below are exactly that. This also means the IP67 wall, the 3.0 mm wall thickness (E2), and the 10 mm gasket land (F3) **do not exist in the geometry at all**, and no interior fit can be verified from this model.

### 3b. Real overlaps involving my parts

| # | part A | part B | overlap mm³ | penetration mm | nature |
|---|---|---|---|---|---|
| **1** | **`cell_0`** | **`cell_1`** | **7654.41** | **6.400** | **HARD FAIL — two physical cells occupy the same space** |
| 2 | `cell_0` | `pole` | 1817.92 | 6.500 | mast driven 6.5 mm into a cell |
| 3 | `cell_1` | `pole` | 1304.16 | 6.500 | same |
| 4 | `ds18b20_probe` | `soil` | 1224.00 | 6.000 | probe buried in soil — probably intended, see §5 |
| 5 | `heltecBoard_pcb` | `pole` | 616.07 | 1.600 | PCB jammed flat against the mast |
| 6 | `sx1262Can` | `pole` | 588.00 | 3.000 | **radio can nested inside the 32 × 32 mast footprint** |
| 7 | `shield` | `pole` | 990.00 | 1.500 | mast through the shield brick |
| 8 | `cell_label` | `enclosure` | 66.60 | 0.300 | label plate clipping the box wall |
| 9 | `cell_label` | `lid` | 39.60 | 0.300 | label plate clipping the lid |
| 10 | `pin_13`–`pin_17` `_11.9` | `pole` | 32.26 each | 2.540 | five upper-row pins inside the mast |
| 11 | `esp32s3_block` | `pin_09_4.6` | 2.57 | 0.500 | **MCU block driven through the header post** |
| 12 | `esp32s3_block` | `pin_10_4.6` | 2.57 | 0.500 | same |
| 13 | `esp32s3_block` | `pin_08_4.6` | 2.02 | 0.500 | same |
| 14 | `esp32s3_block` | `pin_11_4.6` | 0.93 | 0.500 | same |
| 15 | `pin_12` `_4.6`/`_11.9` | `pole` | 2.03 each | 0.160 | grazing the mast |
| 16 | `pin_14`–`pin_17` `_4.6` | `sx1262Can` | 0.13 each | 0.020 | can edge grazes four posts |
| 17 | `pin_13_4.6` | `sx1262Can` | 0.08 | 0.020 | same |
| 18 | `heltecBoard_pcb` | `enclosure` *(FP)* | 2048.13 | 1.600 | entire board inside a solid brick |
| 19 | `cell_0`, `cell_1` | `enclosure` *(FP)* | 22006.43 each | 18.400 | ditto |
| 20 | `oled`, `usbC`, `sx1262Can`, `esp32s3_block` | `enclosure` *(FP)* | 210 / 189 / 588 / 64 | — | ditto |
| 21 | all 36 pins | `enclosure` *(FP)* | 32.26 each | 2.540 | ditto |

### 3c. Tight-but-clear clearances (no overlap, but worth naming)

| pair | gap (X, Y, Z) mm | comment |
|---|---|---|
| **`oled` ↔ `sx1262Can`** | **26.000, 0, 0** | **the suspected defect — 26 mm clear, REFUTED** |
| `oled` ↔ `usbC` | 0, 0, **0.500** | USB-C stacked 0.5 mm above the display |
| `oled` ↔ `heltecBoard_pcb` | 0, 0, **0.800** | display floats 0.8 mm off the board |
| `heltecBoard_pcb` ↔ `sx1262Can` | 0, 0, **0.800** | radio floats 0.8 mm off the board |
| `heltecBoard_pcb` ↔ `esp32s3_block` | 0, 0, **0.800** | MCU floats 0.8 mm off the board |
| `oled` ↔ `pin_XX_4.6` | 0, **1.980**, 0 | 2 mm from the header row |
| `sx1262Can` ↔ `cell_0` | 10.5, 0, **0.200** | radio can 0.2 mm below the cell |
| `shield` ↔ `cell_0`/`cell_1` | 0, 0, **1.800** | cells balance on the brick across 1.8 mm of air |
| `cell_0` ↔ `cell_label` | 0, **2.650**, 5.8 | label floating 2.65 mm off the cell |

`[ENGINEERING INFERENCE]` **Every mounted component on the PCB floats a uniform 0.80 mm above it** (SX1262, ESP32-S3, OLED all sit at z-base 591.6 vs board top 590.8). That is a builder offset, not solder. Combined with the 1.30 mm header float, **no electrical component in this model is in contact with the PCB.** Nothing is soldered, nothing is plugged in.

---

## 4. MOUNTING — IS THERE ANY PCB MOUNT AT ALL?

**No. There is no modelled PCB mounting feature.** `[EVIDENCE]`

I scanned all 130 object names for `holder, tray, clip, standoff, boss, mount, carrier, post, screw, insert`. **Exactly one hit: `vent_boss`** (8 × 8 × 2, which is the vent boss, at z 636.5 … 638.5, i.e. on the lid). There is **no standoff, no tray, no clip, no PCB support, and no cell holder anywhere in the scene.**

### Clearance measurements

`[EVIDENCE]` Enclosure solid spans z 562.5 … 637.5. Lid solid spans z 632.0 … 643.0.

| item | z-min | z-max | clearance to floor (562.5) | headroom to ceiling (637.5) | headroom to lid underside (632.0) |
|---|---|---|---|---|---|
| `heltecBoard_pcb` | 589.2 | 590.8 | **26.700 mm — FLOATING** | 46.700 mm | 41.200 mm |
| `sx1262Can` | 591.6 | 594.6 | 29.100 | 42.900 | 37.400 |
| `esp32s3_block` | 591.6 | 592.6 | 29.100 | 44.900 | 37.400 |
| `usbC` | 593.6 | 596.6 | 31.100 | 40.900 | 35.400 |
| `oled` | 591.6 | 593.1 | 29.100 | 44.400 | 37.900 |
| `shield` | 563.0 | 593.0 | **0.500 mm** (effectively on the floor) | 44.500 | 39.000 |
| `cell_0` / `cell_1` | 594.8 | 613.2 | 32.300 | **24.300** | **18.800** |
| `cell_label` | 619.0 | 653.0 | 56.500 | **−15.500 (OUTSIDE)** | **−24.000 (OUTSIDE)** |
| `ds18b20_probe` | 10.0 | 60.0 | **−552.500 (OUTSIDE)** | 577.500 | — |
| `ds18b20_boot` | 92.0 | 98.0 | **−470.500 (OUTSIDE)** | 539.500 | — |

`[EVIDENCE]` **`heltecBoard_pcb` is floating 26.70 mm in mid-air.** The enclosure floor is at 562.5 and the board underside is at 589.2. There is a 26.7 mm air gap and nothing spanning it. The board would fall 26.7 mm the moment the lid is removed. The only reason it is not also "floating" is that the mast happens to pass beneath it — and the mast is jammed into the board (`heltecBoard_pcb ↔ pole`, 616.07 mm³, 1.60 mm penetration). **The board's only support is the defect it is colliding with.**

`[EVIDENCE]` Master Table **E3** specifies the PCB mounting as "**4× M3 standoffs 6 mm**" with the note "lift out". **Zero standoffs are modelled.** E3 also gives PCB nominal **80 × 55** mm; the model is **50.2 × 25.5**. The model implements a Heltec dev board; the master table specifies a custom carrier. These are two different products and the model does not say which one it is.

`[EVIDENCE]` `shield` is the only part actually resting on anything — 0.50 mm above the floor, material `AGRI_fr4Dark` (the same material as the PCB). `[ENGINEERING INFERENCE]` It is a brick the battery pack balances on. It is not a mount for anything: it is 55 mm long (cells are 65 mm, so cells overhang it 5.0 mm at **each** end), it is 22 mm wide (two 18.4 mm cells need 36.8 mm), and it stands 30 mm tall directly under a 1.8 mm air gap to the cells.

### Interlock — the honest answer

`[OPEN QUESTION]` **Nothing in the model is interlocked, clipped, snapped, screwed, glued, or crimped.** There is no fastener, no boss, no snap feature, no adhesive geometry. The physics of the assembly are: the PCB floats, the components float above the PCB, the header floats above the PCB, the cells float 1.8 mm above a brick that is 10 mm shorter than they are, the label floats unsupported and pierces the lid, and the DS18B20 boot resistor floats 470 mm outside the enclosure attached to nothing. `[DESIGN RECOMMENDATION]` Every interlock is a **missing object**, not a misplaced one.

---

## 5. CELLS

### Holder verification — the trap is confirmed live

`[EVIDENCE]` Measured against `COMPONENT-SIZES.json:holder_18650`, whose own note flags the trap: *"TRAP: 'dual' 65.00 mm = EXACTLY ONE 18650 cell length and 26.22 mm wide is too narrow for two 18 mm cells — mislabelled single footprint, do NOT lay out 2-cell pack from it."*

**Is there a 2-cell holder modelled? No.** `[EVIDENCE]` `cell_holder_modelled == False`. A name sweep for `holder/tray/clip/carrier` returns nothing. The two cells are naked cylinders resting on a brick called `shield` that is 55 × 22 × 30.

`[ENGINEERING INFERENCE]` **`shield` cannot be a holder, on two independent counts:**
- It is **55 mm** long. A single 18650 is **65 mm**. It cannot even span one cell, let alone hold two.
- It is **22 mm** wide. Two 18.4 mm cells side by side need **36.8 mm**. It is 40 % too narrow.
- It is *below* the cells (z 563 … 593) rather than surrounding them (cells z 594.8 … 613.2), separated by 1.8 mm of air. A holder encloses; this one is a pedestal.

So the documented 18650-holder trap has **not been avoided** — it has been reproduced. The cells are placed as if a 2-cell pack exists, with nothing holding them.

### Polarity — UNVERIFIABLE

`[EVIDENCE]` Each cell is **64 vertices / 34 faces** — a 32-segment capped cylinder — with exactly **one** material slot (`AGRI_blueWrap`) and **no terminal geometry whatsoever**. There is no positive button, no negative flat, no insulator ring, no wrapper seam, no print.

`[ENGINEERING INFERENCE]` **Because no terminals are modelled, series vs parallel cannot be determined from the geometry, and neither can polarity.** Both cells have identical rotation `[90°, −90°, 0°]`, so they are at least consistently oriented. But a model that cannot distinguish + from − cannot be used to check a wiring error, and E4 explicitly requires a "2-slot holder + **BMS**" — **no BMS object exists.** For two 18650s in parallel, a BMS is not optional: one cell reaching 4.25 V while the other sits at 3.4 V is a thermal-runaway path. There is no modelled protection of any kind.

### The interpenetration

`[EVIDENCE]`

| quantity | measured |
|---|---|
| `cell_0` centre | (42.0, **0.0**, 604.0) |
| `cell_1` centre | (42.0, **−12.0**, 604.0) |
| centre-to-centre separation | **12.000 mm** (pure Y) |
| minimum separation for two Ø18.4 cells | **18.400 mm** |
| **overlap** | **6.400 mm** |
| **overlap volume** | **7654.41 mm³** (65.0 × 6.4 × 18.4) |
| `cell_0` AABB | x 9.5 … 74.5, y −9.2 … 9.2, z 594.8 … 613.2 |
| `cell_1` AABB | x 9.5 … 74.5, y −21.2 … −2.8, z 594.8 … 613.2 |
| cell length | 65.0 both (datasheet 64.95 ±0.2 ✓) |
| cell diameter | 18.4 both (datasheet 18.25 ±0.2 ✓) |

**The two cells are driven 6.4 mm into each other.** 7654 mm³ of two lithium cells is the same physical volume. This is a build-stopper, not a tolerance issue. It is also invisible in a render when both cells share one material — see `cells-interpenetration-persp.png`, where `cell_1` has been recoloured red **in memory only** to make the intrusion obvious: the red cylinder's surface bulges through the blue one along its whole length.

`[DESIGN RECOMMENDATION]` `cell_1.location.y` must move from **−12.0** to **−18.4** (or further, to leave the 5 mm expansion clearance E4 requires → **−19.9**). This is a one-number fix.

### Thermal and sealing

`[EVIDENCE]` Object sweep for `heat/sink/fin/thermal/cool/heatsink` returns **`[]` — zero thermal objects in the scene.** The only vent-related object is `vent_boss` (8 × 8 × 2 mm) on the lid, which is a boss, not a membrane: there is no ePTFE disc geometry anywhere.

`[EVIDENCE]` Placement relative to the enclosure:
- Cells sit at z 594.8 … 613.2; the lid underside is at 632.0 → **18.8 mm of nominal headroom** for swelling.
- They rest **1.8 mm** above the `shield` brick, with a **metallic-looking** mass directly beneath them and **0 mm of air gap**.
- `cell_to_shield_gap_mm = 1.8`. `cell_top_to_lid_mm = 18.8`. `cell_to_ceiling_mm = 24.3`.

`[EVIDENCE]` `AGRI-GRID-V2-UNKNOWN-REGISTER.md` still carries **U-03** ("actual internal temperature of a sealed ABS box… sets cell life") and **U-09** ("does a 4.2 V NMC cell at 55–65 °C actually swell enough to break the gasket") as open **P1** items. Line 76 of that file restates the failure: *"65 % capacity loss after 140…"*.

`[ENGINEERING INFERENCE]` The 60 °C → 65 % capacity-loss chain is a **cell-lifetime** argument. The **swelling-breaks-the-IP67-seal** argument is a *different* claim that depends on U-09, which is still open. The model does nothing to help either case: there is no thermal path modelled, no spacing to a heat source, no cell-to-lid gap that grows with swelling, and no wall to seal. **The 18.8 mm headroom is adequate for 5 mm of expansion, but the cells are currently inside each other, so the headroom question is moot until the 6.4 mm interpenetration is fixed.** `[OPEN QUESTION]` I did not model or measure any thermal behaviour — no material properties, no heat sources, and no ambient were defined in the scene.

---

## 6. PRINTABILITY / FABRICATION — WHAT IS BOUGHT, WHAT IS PRINTED

`[DESIGN RECOMMENDATION]` Stated plainly, because the model blurs this:

### BOUGHT — never printed, never machined

| part | why |
|---|---|
| `heltecBoard_pcb` | A finished Heltec WiFi LoRa 32 V3 dev board, 50.2 × 25.5 mm FR4, with ESP32-S3FN8, SX1262, OLED, USB-C and battery management already on it. Bought as one SKU. |
| `sx1262Can` | Semiconductor package (cited: QFN 6 × 6 mm). Chips are **never** printed. The 14 × 14 can is a *modelling* artefact and the real part should not even be modelled separately — it is inside the Heltec board. |
| `esp32s3_block` | Semiconductor package (FN8 = 8 × 8 QFN). Bought/reflowed, never printed. |
| `usbC` | USB-C receptacle, a bought connector. Not printed. |
| `oled` | 0.96" 128 × 64 OLED module. Bought. |
| `cell_0`, `cell_1` | DMEGC INR18650-26E cells, bought from a supplier at ₹112 each per Master Table E4. **Never printed. Never modelled as printable.** |
| `cell_label` | A printed sticker/label — *bought as consumable*, not 3D printed. |
| `ds18b20_probe` | SparkFun SEN-11050 waterproof DS18B20 probe, bought. |
| `ds18b20_boot` | A resistor. Bought. **Not 3D printed.** |
| all 36 pins | A 2 × 18 through-hole header strip, bought. Note: **on the Heltec V3 these are the board's own headers — they are bought *with* the board, not separately.** |

### PRINTED — the only candidates

| part | verdict |
|---|---|
| `shield` (55 × 30 × 22) | The **only** part of mine that is plausibly printed. `[OPEN QUESTION]` But its material is `AGRI_fr4Dark` — the same FR4 material as the PCB — which contradicts "printed". If it is a printed tray it must be PLA/PETG/ABS and needs its own material; if it is FR4 it is a machined/fab PCB carrier and must be sourced. **As modelled it is a material contradiction and a purpose contradiction.** |
| cell holder | **Does not exist.** Must be designed and printed. A 2 × 18650 holder for Ø18.4 cells needs ≥ 38 mm internal width and ≥ 67 mm length, plus spring contacts and end plates, none of which are in the scene. |
| PCB standoffs / tray | **Does not exist.** Master Table E3 calls for 4 × M3 standoffs 6 mm. Must be printed or bought. |
| `antenna_base` | Not my part (RF/structure). `[EVIDENCE]` 14.287 × 14.318 × 6.505 at (66, −26, 639) — it is a printed part, and it **penetrates the lid by 6.506 mm** (1330.78 mm³). Flagging for the owning agent. |

---

## 7. WHAT IT LOOKS LIKE

Renders: `~/agri-grid-3d/out/audit-electronics/` — Cycles, **32 samples**, denoising on, 1400 × 1000.

**`electronics-closeup.png`** — the board stack, pins hidden. Honestly: it reads as four disconnected blocks on a black slab. From left: a dark-green flat plate (the `oled`) with a light-grey box perched **on top of it** (the `usbC`); a small dark-grey block in the middle (`esp32s3_block`); and a large mirror-finish silver box on the right (`sx1262Can`). The proportion is what gives it away — the "SX1262 can" is nearly **as wide as the board is wide** (14 mm on a 25.5 mm-wide board), and it is the visual centre of gravity of the whole electronics side. A viewer would read this as "a big shielded radio module", which is exactly the misreading the 14 × 14 modelling error invites. The OLED is visibly **hanging off the left edge of the PCB**, cantilevered over nothing. Nothing is touching anything: there are visible air gaps under every block.

**`electronics-pins-on.png`** — the same view with all 36 pins on. This is the most damning image in the set. Two parallel **combs of fat gold cylinders** float above the board, stacked one above the other with a clear air gap between them, and **a visible air gap between the lower comb and the board itself**. Each "pin" is a fat 2.54 mm-diameter cylinder rather than a hair-thin post, so at 4× correct diameter the header reads as a pair of chunky rollers rather than a connector. You can also see the dark `esp32s3_block` **passing straight through the lower comb**.

**`node-interior-lid-off.png`** — the interior with cells and board. The two blue cylinders visibly **pass through one another**: there is a clear lens-shaped intersection band and one cylinder's silhouette bulges out of the other. They rest on a featureless dark brick (`shield`) that is obviously too short and too narrow to be a holder, overhanging at both ends. A translucent white plate (`cell_label`) floats above the pack, unsupported, visibly **passing up through where the lid will be**.

**`cells-interpenetration-persp.png` / `-proof.png`** — the 6.4 mm interpenetration made unmistakable by recolouring `cell_1` red **in memory only; the `.blend` was never saved**. The red cylinder's surface breaks through the blue one along its entire 65 mm length. This is the single most important picture in the audit.

**`ds18b20_boot-orphan.png`** — the boot resistor and the probe, shot at their real coordinates. Two objects floating in grey void: a grey steel cylinder (the probe, 6 mm Ø × 50 mm) and a **dark-green 6.8 mm-diameter cylinder** hovering beside it. That green cylinder is supposed to be a pull-up resistor. A 0603 resistor is 1.6 × 0.8 × 0.45 mm; even a fat through-hole resistor is ~2.5 mm Ø. **At 6.8 mm Ø this "resistor" has ~7× the cross-sectional area of a through-hole resistor and ~19× that of a 0603.** It is modelled at the size of a TO-92 transistor can. There is no PCB, no trace, no other component anywhere near it, because there is no PCB near it — it is 470 mm below the enclosure floor and 5.6 mm outside the enclosure wall.

**A note on the first render attempt.** `[EVIDENCE]` My initial close-up returned a **featureless grey field**. The camera was outside the enclosure looking in and could see nothing. That was not a lighting bug — it is the direct visual confirmation that `enclosure` is a **solid 16-vertex, 6-face box with no cavity**. You cannot see into this box because there is no inside.

---

## 8. PRIORITISED FIX LIST

1. **`[DESIGN RECOMMENDATION]` Separate the two cells. Move `cell_1.location.y` from −12.0 to −19.9.** Cost: one number. Fixes 7654.41 mm³ of interpenetration and 6.40 mm of penetration. −18.4 mm is the bare geometric minimum; −19.9 mm delivers the **5 mm expansion clearance** that Master Table E4 already requires, which is also the first line of defence against the swelling-breaks-the-seal failure. **Do this first; nothing else in the battery pack matters until it is done.**

2. **`[DESIGN RECOMMENDATION]` Re-home `ds18b20_boot` and connect it.** It is currently at (70, 64, 95) — 470 mm below the enclosure floor and 5.6 mm outside the wall. A DS18B20 pull-up resistor belongs within ~50 mm of the DS18B20 data line, on the board that reads the sensor. Delete the 6.8 mm Ø cylinder and model a real 0603 (1.6 × 0.8 × 0.45 mm) or 0805 at the ESP32-S3 GPIO. Also give the probe a modelled cable/stem from the enclosure floor to the buried tip — right now there is **no continuous path** between the probe at z 10 … 60 and the board at z 590.

3. **`[DESIGN RECOMMENDATION]` Model a 2-cell 18650 holder, or re-source one.** The documented trap has not been avoided. Minimum internal envelope: **≥ 38 mm wide** (two Ø18.4 cells + wall), **≥ 67 mm long** (64.95 cell + contacts), with spring contacts and end plates. `COMPONENT-SIZES.json:holder_18650` already names three candidates (Keystone 1042, MPD BH-18650-PC2) with the warning that their 103.25 / 104.50 mm bboxes **include solder tails** — use the 19.83 / 22.20 mm cell-slot heights, not the raw bboxes. E4 also mandates a **BMS**; none exists in the model.

4. **`[DESIGN RECOMMENDATION]` Add the PCB mounting that E3 already specifies: 4 × M3 standoffs, 6 mm, with lift-out.** The board currently floats **26.70 mm** above the floor and is held up only by the mast it collides with. Either print a tray with four 3 mm bosses, or model the four standoffs and the matching brass inserts (which Master Table F4 already sources at ₹2.30–3.00 each). Resolve the **80 × 55 vs 50.2 × 25.5** contradiction at the same time — decide whether this is a Heltec dev board in a printed carrier, or a custom 80 × 55 PCB, and make the model and E3 agree.

5. **`[DESIGN RECOMMENDATION]` Cut a real USB-C aperture, and stop burying the connector.** `usbC` sits **25.9 mm** inside the enclosure with 35.4 mm of lid clearance above it. As modelled, the only way to plug in a USB cable is to unbolt the lid and reach into a sealed IP67 box — which destroys the seal every time. Either move the connector to the enclosure wall with a真 aperture plus an IP-rated panel-mount bulkhead, or **delete `usbC` from the sealed volume entirely** and rely on the Heltec's own SH1.25 battery connector for field charging, which is what the board actually has (`01-heltec-wifi-lora-32-v3-specs.md:25`).

*Two runners-up worth one line each:* `[DESIGN RECOMMENDATION]` **Shrink `sx1262Can` from 14 × 14 × 3 to the cited QFN 6 × 6** — or delete it, since it is already inside the Heltec board you are buying, and it currently steals 15.3 % of the board and sits inside the mast keep-out. `[DESIGN RECOMMENDATION]` **Fix `cell_label`**, which currently pierces the lid by 11.0 mm and the enclosure top by 15.5 mm while floating 2.65 mm off the cell it is supposed to label.

---

## 9. WHAT I DID **NOT** CHECK / REMAINS OPEN

### Explicitly not verified

1. **Meshes were never saved, exported, or re-imported.** I measured the `.blend` as authored. STL/GLB/OBJ/FBX round-trips were not tested — non-manifold geometry, flipped normals, and unit-scale loss on export are all unchecked. `[EVIDENCE]` I did confirm scene units are METRIC with `scale_length = 1.0`, so the `.blend` itself is in millimetres.
2. **No collision/boolean simulation.** All interference numbers are **axis-aligned bounding box** overlaps. Bounding boxes are conservative: a true mesh-level test would give *smaller* overlaps, never larger. The 7654.41 mm³ cell figure is exact (two coaxial cylinders, axis-aligned), but the curved-part figures are upper bounds.
3. **No thermal analysis.** Zero thermal objects exist in the scene and none were created. I did not model or measure cell heating, enclosure internal temperature, or the 60 °C capacity-loss chain. `AGRI-GRID-V2-UNKNOWN-REGISTER.md` **U-03** and **U-09** remain open and untouched by this audit.
4. **Materials were not analysed.** 71 materials exist; I read only their names. No BSDF parameters, roughness, density, or thermal properties were inspected. The `shield`-is-FR4 contradiction in §6 is inferred from a **material name** only.
5. **No RF simulation.** Antenna keep-out was checked only as a **geometric distance** to the antenna base: 73.594 mm to `sx1262Can`, 43.460 mm to `shield`, 50.077 mm to the mast, 75.021 mm to the PCB. `[OPEN QUESTION]` I did **not** evaluate the 868 MHz whip (the task notes it is import-only/unobtainable), did not check the λ/4 = 87 mm keep-out that `COMPONENT-SIZES.json:whip_antenna` recommends, and note the modelled whip is **180 mm**, not 87 mm. **No RF claim in this report is validated.**
6. **The ePTFE vent was not assessed.** Quote-only from Gore per the task brief. `vent_boss` is an 8 × 8 × 2 boss with **no membrane geometry**; whether it is a Gore PTV or anything else is unresolved.
7. **The alternative BOM (ESP32-C3 SuperMini + RFM95W-868S2) was not modelled or checked.** It is an either/or and never shipped. Note that `COMPONENT-SIZES.json:esp32_c3_supermini.outline_mm` is `NOT FOUND`, so if that option is ever revived its board outline is still unknown.
8. **Board-level electrical correctness was not audited** — no netlist, no schematic, no pin assignment. The "2×18 header" interpretation rests on one line of `01-heltec-wifi-lora-32-v3-specs.md:25`; the individual pin functions, the OLED I²C address, and the DS18B20 data-line routing are unverified.

### Every part of mine still unsourced, or `NOT FOUND`

**No `COMPONENT-SIZES.json` key exists for any of these — they are not even marked `NOT FOUND`, they are simply absent:**

| part | status | note |
|---|---|---|
| `heltecBoard_pcb` | **no key** | outline 50.2 × 25.5 is corroborated by `lora-technical/01-…-specs.md:23`, but **not** in `COMPONENT-SIZES.json`; and it contradicts Master Table E3 (80 × 55) |
| `sx1262Can` | **no key** | modelled 14 × 14 × 3; cited package is **QFN 6 × 6** (`lora-technical/02-…:34`) — a direct contradiction. Cited as a phantom key by `AUDIT-ELECTRICAL-POWER.md` |
| `oled` | **no key** | 14 × 10 × 1.5 is almost certainly the **glass**, not the module PCB. No 0.96" module dimension exists anywhere in the repo. `[ASSUMPTION]` |
| `usbC` | **no key** | 9 × 7 × 3 is a guess. A real USB-C receptacle is ~9 × 7.35 × 3.16 mm `[PROTOTYPE ASSUMPTION]` — close, but unsourced and it may be the shell, not the whole connector |
| `shield` | **no key** | 55 × 30 × 22 has no source and no clear purpose |
| `esp32s3_block` | **no key** | 8 × 8 × 1.0. FN8 8 × 8 is right; **package height is unsourced** |
| `cell_label` | **no key** | 12 × 0.3 × 34, unsourced, and misplaced |
| `ds18b20_boot` | **no key** | 6.8 mm Ø is not a resistor size; no resistor entry exists in the file |
| 36 header pins | **no key** | pitch verified at 2.54; **post cross-section and pin length are unsourced** |

**Parts of mine that ARE sourced, and their deviations:**

| part | key | deviation |
|---|---|---|
| `cell_0` / `cell_1` | `cell_18650` (DMEGC p3, ±0.2 mm) | Ø18.4 vs 18.25 (within tol), 65.0 vs 64.95 (within tol) — **dimensions OK, placement is not** |
| `ds18b20_probe` | `ds18b20` (SparkFun p1) | **Ø6 vs Ø7 — 1 mm under.** Length 50 vs probe 26 mm (the extra is presumably stem/cable, but **no cable is modelled**) |

**`NOT FOUND` fields elsewhere in `COMPONENT-SIZES.json` that bear on my parts (19 total across the file):**
`tp4056.board_mm` (charger module — no board dimensions, so the charge path cannot be laid out) · `whip_antenna.sma_mm` · `gland_m16.panel_hole_dia_mm` · `fastener_m3.head_mm`, `fastener_m3.nut_mm`, `fastener_m4.head_mm`, `fastener_m4.nyloc_mm` (E3/F4 mounting hardware — **directly relevant to the missing PCB standoffs**) · `insert_brass.bore_pilot_design_mm` · `washer.dims_mm`.

**The denominator in the brief needs correcting.** `[EVIDENCE]` The brief specifies `PARTS CLEAN: n/38`. The scene contains **47** objects I own: **11** named parts + **36** individual pin objects. If the pins are counted as one 2 × 18 header part rather than 36, the total is **12**, not 38. Neither 38 nor 12 matches a defensible count, so I report against the true figure of 47 and flag the discrepancy rather than manufacture a denominator.

---

**ELECTRONICS VERDICT: the suspected OLED-vs-SX1262 collision is refuted (26 mm clear), but three worse defects are confirmed — `cell_0` and `cell_1` are driven 6.4 mm into each other with no holder anywhere in the model, `ds18b20_boot` sits 470 mm outside the enclosure attached to nothing, and `usbC` is buried 25.9 mm inside a box with no aperture — leaving not one of my 47 parts clean.**

**PARTS CLEAN: 0/47**
*(Strict: exists + dimensionally sourced + correctly placed + zero unintended interference + mechanically mounted. Three parts are dimensionally sound — `heltecBoard_pcb` matches the Heltec doc exactly, `cell_0`/`cell_1` are within DMEGC tolerance — but all three fail on placement or mounting. See the denominator note above: the brief's `/38` does not match the 47 objects actually present.)*
