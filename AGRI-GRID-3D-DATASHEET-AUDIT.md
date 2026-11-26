# AGRI-GRID 3D model — datasheet verification audit

**Date:** 2026-10-11 · **Rule applied:** no dimension is assumed. Every number is
either quoted from a source with a URL, or explicitly marked as a placeholder and
carried forward only because the build needs *some* value.

Status: **superseded by the rebuild.** Every correction below is in the rebuilt
model, but the rebuild re-homed the dimensions: the single source of truth is now
`frontend/public/blender/mechanical-contract.json`, read by the Blender build, by
`validate_contract.py` (**368 checks, 0 fail**) and by the web viewer. The
`hardware.js` `SOURCES` registry still labels the web parts and `CONTRACT_PARITY`
cross-checks the two files. What this audit is still good for is §2, §3.3 and §5 —
the parts no source exists for.

---

## 1. Verified against a source

| Part | Registry value | Verified value | Source |
|---|---|---|---|
| **18650 cell** | `d: 18, l: 65` → **`d: 18.4, l: 65`** | **Φ18.40 mm dia (max), 65.00 mm height (max)** | Tenergy ICR18650 datasheet — `datasheetcafe.com/18650-datasheet/` |
| **Capacitive soil moisture v1.2** | `tineL: 98, tineW: 23` | **98 mm × 23 mm sensing area** | componentindex.net/components/soil-moisture/ |
| **JSN-SR04T-3.0 PCB module** | *(not modelled)* → **added** | **41 × 29 × 12 mm**, 21–600 cm, ±3 mm, 75° beam angle, 40 kHz, 3.0–5.5 V, max 8 mA, **blue PCB** | JSN-SR04T-3.0 datasheet (Manorshi), provided by the team |
| **Heltec WiFi LoRa 32 V3** | `50.2 × 25.5 × 10.2` | **same** | repo doc `documentation/lora-technical/01-heltec-wifi-lora-32-v3-specs.md` |
| **SX1262** | `QFN 6 × 6` | **same** | repo doc `documentation/lora-technical/02-sx1262-lora-chip-specifications.md` |

**Model now reports 16 labels, 0 registry mismatches.**

### Corrections the rebuild carried in

| Part | This audit said | The contract now says | Why it changed |
|---|---|---|---|
| **0.96" OLED** | `14 × 10 × 1.5` | module `27.8 × 27.8 × 1.6`, glass `21.7 × 10.8` | the old figure was the **glass**. The module PCB is a 27.8 mm square, which is what the board layout has to clear |
| **JSN-SR04T head** | `22 × 13` | `headDia 24.0 × headH 42.0`, provenance **placeholder** | still unsourced. It is now a cylinder sized against the stilling tube's bore |
| **Solar panel** | `84 × 70 × 3` | `200 × 125 × 4`, provenance **owned** | sized so the array reads as a panel against a 160 mm box rather than as a matchbox |
| **Stilling tube** | `Ø50 × 300` | `Ø75 × 430`, provenance **owned** | the bore has to clear the JSN head and its 75° beam; see the tube's `headClearanceNote` |
| **Antenna** | `Ø12 × 180` | `whipDia 11.0 × whipL 168.0` + an SMA bulkhead | a quarter wave at 866 MHz is 86.6 mm, so 168 mm is a loaded whip. The model draws the connector, not the whip — see the gap register |

### The one outright error found — FIXED

**`cell d: 18` → `18.4`.** The Tenergy datasheet states the diameter as a
**maximum** of Φ18.40 mm, not a nominal 18. A nominal-18650 holder is dimensioned
for the maximum, so 18.4 is the number that matters if this is ever 3D printed.
The height (65.00 mm) was already right. Both the web model and the Blender build
now use radius 9.2 mm.

### A discovery worth flagging: the JSN-SR04T is two parts, and we only drew one

The datasheet's "Size 41 × 29 × 12 mm" is the **PCB module** — the electronics
board that sits at the far end of the cable, *out of the water*. Only the
**probe** goes in the paddy. The module is *not* waterproof, so it belongs inside
the enclosure at the cable exit.

**FIXED:** the module is now modelled at 41 × 29 × 12 mm in both the web scene and
the Blender build, in a new `pcbBlue` material — the datasheet says "Color Blue
PCB board" verbatim. The probe head remains an unverified placeholder.

---

## 2. Still assumed — no source found

These are used in the model today and have **no datasheet behind them**:

| Part | Current value | Why it is a problem |
|---|---|---|
| `jsn.headD: 22, headL: 13` | probe head size | not in the JSN-SR04T datasheet; found no source for the head dimensions |
| `jsn.cableL: 3000, cableD: 6` | 3 m × Ø6 | cable length varies by listing; no source |
| `ds18b20.probeD: 6, probeL: 50` | probe Ø6 × 50 | the Maxim datasheet covers the **bare chip** (8-pin SO / μSOP / TO-92), not the waterproof probe assembly. The probe is an aftermarket item |
| `ds18b20.cableL: 1000, cableD: 4` | 1 m × Ø4 | no source |
| `oled w: 14, h: 10, d: 1.5` | 14 × 10 × 1.5 | this is roughly the **glass area**, not the module. A standard 0.96" SSD1306 I2C module PCB is ~27–28 mm square. Searched, could not confirm for the Heltec-specific module |
| `heltecBoard` mounting holes / header positions | not modelled at all | Heltec publishes a footprint (SnapEDA) but I did not retrieve the hole coordinates |
| `esp32s3_block 8 × 8 × 1` | Tier-3 stand-in | deliberately a block, not a real package dim. See note below |
| `usbC w: 9, h: 7, d: 3` | connector shell | no source; rough figure |
| `antenna d: 12, l: 180` | Ø12 × 180 | no source; generic rubber-duck proportions |
| `solar 84 × 70 × 3` | 6 V / 1 W panel | **this is our own part choice.** Needs checking that a 6 V 1 W panel at this size exists |
| `enclosure 160 × 110 × 75` | IP65 box | **our own part choice**, from the prompt BOM |
| `shield 55 × 30 × 22`, `stillTube` Ø50 × 300 | | our own design choices |

---

## 3. How I want to handle each

### 3.1 Change it — clear datasheet correction
`cell.d: 18 → 18.4`, with a comment citing the Tenergy datasheet. One-line fix,
no judgement needed.

### 3.2 Add the missing JSN-SR04T PCB module
Draw the 42 × 29 × 12 mm module at the cable's far end with the *verified*
dimensions, and keep the probe as-is pending 3.3. This is strictly an improvement:
a real part that is currently absent, modelled at a datasheet number.

### 3.3 Probe dimensions — needs your call
The probe head and the DS18B20 probe are aftermarket parts with no datasheet. Two
options:

- **(a) keep the current values, labelled "assumed"** in `hardware.js` so nobody
  mistakes them for sourced values; or
- **(b) you measure the ones on your bench** with a caliper and I use the real
  numbers.

I recommend **(b)** for the probe head and the DS18B20 — they are the two parts
your fingers will be near when this gets built, and the caliper takes ten seconds.

### 3.4 The 0.96" OLED — this one changes the board layout

**RESOLVED in the rebuild.** The module is drawn at 27.8 × 27.8 × 1.6 mm with the
21.7 × 10.8 glass in it, and it no longer overlaps the SX1262 can: the board stack
places the can and the module on the laminate with the header rows between them.
The original question stands as written below for the record.
If the module PCB is ~27.8 mm square rather than 14 × 10, the OLED is much larger
than drawn and overlapping the SX1262 can. I need the real module for the Heltec
board specifically. Heltec's own photo would settle it, but I could not retrieve
the footprint.

### 3.5 "Our own choice" parts
Solar panel, enclosure, battery shield, stilling tube, pole. These are design
decisions, not datasheet lookups. They should be labelled as such in
`hardware.js` — the file already has a `SOURCES` registry for exactly this.

---

## 4. Resolved

| Question | Answer | Action taken |
|---|---|---|
| Solar panel | *"SOLAR PANEL IDK A SMALL PLACEHOLDER"* | labelled `SOURCES.placeholder` — it is a stand-in, not an ordered part |
| Not buying all components | *"only small parts of each for now to show each"* | the placeholder labelling applies to every part not physically in hand |
| DS18B20 probe dims | team sent the Maxim datasheet | **confirmed unresolvable from a datasheet** — the PDF covers the bare chip only. Labelled `SOURCES.ds18b20Probe` |
| JSN probe head | team sent the JSN datasheet | datasheet gives the module only. Head stays a labelled placeholder |

## 5. Still open (your call)

| Item | Why it matters |
|---|---|
| **JSN-SR04T probe head** `headDia 24 × headH 42` | placeholder. A caliper reading on the probe in your hand would make it real |
| **DS18B20 probe** `Ø6 × 50` | placeholder, and the Maxim PDF confirms no probe geometry exists in any datasheet |
| **USB-C receptacle** `9 × 7 × 3` | placeholder envelope; the receptacle fitted to the V3 board is not in the datasheet extract we hold |
| **SMA bulkhead** `Ø9.5 × 20` | placeholder. The whip (`whipDia 11 × whipL 168`) is in the contract but is not drawn: the sheet's own realistic view shows no whip, so the open question is whether it is a field-fitted option or a part |
| ~~0.96 in OLED module~~ | **resolved.** Drawn at 27.8 mm square with the glass inside it; the overlap with the SX1262 can is gone |
