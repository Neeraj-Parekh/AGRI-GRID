# AGRI-GRID V2 — Round 2 Download Manifest

Generated for the AGRI-GRID V2 paddy field sensor node. Every file below was fetched from
the live network and verified by magic bytes (`%PDF-` for PDFs, `ISO-10303-21` for STEP)
plus a terminating `END-ISO-10303-21` check. No HTML error page was saved under a `.pdf`
or `.step` extension: failed fetches were deleted, not kept as placeholders.

- **Source tiers** — T1 = manufacturer owns the document. T2 = reputable distributor/
  CDN serving a manufacturer's document. T3 = third-party mirror or reseller.
  A T2/T3 *host* carrying a T1 *document* is marked in the notes.
- **Trust levels (CAD)** — HIGH = manufacturer outline, use for cutting.
  MEDIUM = real commercial part, verify before committing.
  LOW = simplified/idealised solid, **visual stand-in, do not manufacture from it.**

## Totals

| Bucket | Files | Bytes |
|---|---:|---:|
| `documentation/round2/datasheets/` | 19 PDF | 33,230,647 (31.7 MiB) |
| `documentation/round2/cad/` | 23 STEP + 7 STL + 30 TXT (13+13 pre-existing, 10+7+17 Agent CAD) | 7,296,261 (7.0 MiB) |
| **Total downloaded** | **79 files** | **40,526,908 bytes (38.7 MiB)** |

This is inside the expected "a few tens of MB" band. One outlier was caught and
discarded during collection: a 44,282,754-byte CNLINKO *company catalogue* (not a
YM-20 datasheet) was deleted rather than kept, because a single 44 MB file would have
doubled the deliverable. The focused 3-page YM-20 datasheet was kept instead.

---

## 1. Datasheets obtained

| Part | File | Bytes | Source URL | Tier |
|---|---|---:|---|---|
| ESP32-C3 (chip) | `esp32-c3-espressif.pdf` | 900,158 | https://www.espressif.com/sites/default/files/documentation/esp32-c3_datasheet_en.pdf | T1 |
| ESP32-C3 (chip) | `esp32-c3-technical-reference-manual-espressif.pdf` | 9,623,028 | https://www.espressif.com/sites/default/files/documentation/esp32-c3_technical_reference_manual_en.pdf | T1 |
| ESP32-C3-WROOM-02 (module) | `esp32-c3-wroom-02-espressif.pdf` | 958,836 | https://www.espressif.com/sites/default/files/documentation/esp32-c3-wroom-02_datasheet_en.pdf | T1 |
| RFM95W / RFM96W / RFM98W | `rfm95w-hoperf.pdf` | 3,775,271 | https://cdn.sparkfun.com/assets/a/9/6/1/0/RFM95W-V2.0.pdf | T2 host, T1 document |
| TP4056 | `tp4056-top-power.pdf` | 703,991 | https://datasheet.lcsc.com/Icsc/1809261820_TOPPOWER-Nanjing-Extension-Microelectronics-TP4056-42-ESOP8_C16581.pdf | T2 host, T1 document |
| JSN-SR04T v3.0 | `jsn-sr04t-3.0-manorshi.pdf` | 320,193 | https://rjrorwxhjiilll5q.ldycdn.com/JSN-SR04T-3.0-aidnqBpoKliRljSlqnqkilqj.pdf | T3 host, T1 document |
| JSN-SR04T v2.0 | `jsn-sr04t-2.0-manorshi.pdf` | 178,730 | https://www.makerguides.com/wp-content/uploads/2019/02/JSN-SR04T-Datasheet.pdf | T3 host, T1 document |
| DFRobot A02YYUW / SEN0311 | `a02yyuw-dfrobot.pdf` | 1,009,696 | https://pdf.direnc.net/upload/a02yyuw-su-gecirmez-ultrasonik-sensor-datasheet.pdf | T2 host, T1 document |
| DS18B20 | `ds18b20-digikey.pdf` | 224,247 | https://media.digikey.com/pdf/Data%20Sheets/Maxim%20PDFs/DS18B20%20.pdf | T2 host, T1 document |
| DS18B20 waterproof probe (SEN-11050) | `ds18b20-waterproof-probe-sen11050-sparkfun.pdf` | 361,267 | https://media.digikey.com/pdf/Data%20Sheets/Sparkfun%20PDFs/SEN-11050_Web.pdf | T1 |
| ADS1115 | `ads1115-ti.pdf` | 2,654,255 | https://www.ti.com/lit/ds/symlink/ads1115.pdf | T1 |
| GORE ePTFE vent — Screw-In Series | `gore-ptv-screw-in-datasheet.pdf` | 2,176,288 | https://www.gore.com/sites/default/files/resources/pdf/2025-09/gore-ptv-screwin-datasheet-en.pdf | T1 |
| GORE ePTFE vent — Adhesive Series | `gore-ptv-adhesive-series-datasheet.pdf` | 784,242 | https://kr.gore.com/sites/default/files/2017-08/GORE_PTV_AdhesiveVents_EN_WEB.pdf | T1 |
| GORE ePTFE vent — Snap-In Series | `gore-ptv-snap-in-series-datasheet.pdf` | 779,483 | https://www.gore.de/sites/g/files/ypyipe116/files/2017-06/PTV-Datasheet-Snap-In-Series-EN.pdf | T1 |
| CNLINKO YM-20 | `cnlinko-ym20-diverse-electronics.pdf` | 1,445,863 | https://www.diverseelectronics.com/upload/documents/CNLINKO-YM-20-Datasheet.pdf | T2 host, T1 document |
| 18650 INR18650-26E | `inr18650-26e-dmegc.pdf` | 1,405,502 | http://www.dmegc-battery.com/upload/img/2025-03/67dccce800ee9.pdf | T1 |
| 18650 INR18650-26E (cross-check) | `inr18650-26e-jauch.pdf` | 753,398 | https://www.jauch.com/downloadfile/66ec231146ffa3bfba6468c3bbd6f918b/251589_-_li_inr18650-26e.pdf | T1 |
| HDPE pipe (40 mm row) | `hdpe-pipe-unilon.pdf` | 4,209,270 | https://trikarya.id/oagloovu/2022/05/Brosur-HDPE-UNILON.pdf | T3 host, T1 document |
| IEC 60529 Amendment 2 (preview) | `iec-60529-amd2-preview-iteh.pdf` | 966,929 | https://cdn.standards.iteh.ai/samples/15713/811423a7681f4b22bf176a4e6435e5d0/IEC-60529-1989-AMD2-2013.pdf | T3 (reseller preview) |

### Content verified by text extraction (not just by filename)

These were the claims the round-2 documents exist to settle. Each was confirmed with
`pdftotext`, not inferred from the URL:

- **TP4056 8.0 V abs-max input — CONFIRMED.** `tp4056-top-power.pdf` p.3 states
  `Input Supply Voltage(VCC)：-0.3V～8V` under ABSOLUTE MAXIMUM RATINGS, and the
  Electrical Characteristics table gives `VCC Input Supply Voltage ● 4.0 / 5 / 8.0 V`.
  This is the genuine NanJing Top Power ASIC document (REV_2.4), not a retyped copy.
- **A02YYUW beam angle — the conflict is WORSE than "15° vs 60°".** Three values exist:
  - `a02yyuw-dfrobot.pdf` (the DFRobot wiki document) says **`Sensing Angle: 100°`**
  - the current DFRobot product page says `Reference Angle: 60°`
  - `15°` is an HC-SR04-family figure that has propagated into reseller copy
  The datasheet itself says **100°**. Do not quote 60° or 15° as the datasheet value.
  Datasheet also confirms: blind zone 3 cm, range 3–450 cm, IP67.
- **DS18B20 — genuine Maxim document.** 22 pages, headed
  "Programmable Resolution 1-Wire Digital Thermometer", `www.maxim-ic.com`.
- **INR18650-26E — genuine DMEGC document.** 14 pages, model `INR18650-26E`,
  cycle life `Cap(1000th)/Cap(Av10) ≥ 80%` after 1000 cycles at 25 °C. Jauch's
  cross-check sheet gives charge 0…+50 °C / discharge −20…+60 °C, 2600 mAh nominal,
  2500 mAh minimum, ≤25 mΩ ACIR, ~47 g.
- **CNLINKO YM-20 — note a rating contradiction.** The catalogue datasheet tabulates
  `IP65/IP67` for YM-20, while CNLINKO's current product pages advertise `IP68 / IPX9K`.
  The catalogue document is the older of the two. Cite the datasheet value and treat
  IP68/IPX9K as a newer vendor claim, not a datasheeted figure.

---

## 2. Datasheets wanted but NOT obtained

| Part | Why not obtained |
|---|---|
| **SX1276 (Semtech) official datasheet** | **Gated.** Every candidate path on semtech.com returns 404, and the download endpoint 302-redirects to `https://info.semtech.com/find-documentation`, a request-a-form wall. The public product page no longer links the PDF. Substituted with the genuine HopeRF RFM95W datasheet (same SX1276 silicon, V2.0, 123 pp), which is the part the BOM actually buys. A pre-2013 Rev 0.0 copy exists on Adafruit's CDN but is superseded and was not used. |
| **IEC 60529 full standard** | **Paid.** The IEC webstore lists IEC 60529:1989 at **CHF 260** and Amendment 2 at **CHF 40** (https://webstore.iec.ch/en/publication/2447); ANSI's OVE/EN mirror is USD 449. Only a watermarked reseller *preview* of Amendment 2 is free, and that is what was saved. **The full normative text was not obtained and is not in this repo.** The free authoritative summary is the IEC's own web page https://www.iec.ch/ip-ratings (HTML, so not saved as a PDF) — it states the two-numeral structure and 0–6 / 0–9 scales, and explicitly refers the reader to IEC 60529 for test conditions. |
| **DS18B20 from the manufacturer's own site** | **Network-unreachable, not paywalled.** `analog.com` and `maximintegrated.com` both resolve to an Akamai edge that fails this client: HTTP/2 `INTERNAL_ERROR` over `https`, and a 90 s timeout over forced HTTP/1.1. `datasheets.maximintegrated.com` 301s into the same blocked path. Worked around with DigiKey's CDN, which serves the identical T1 Maxim PDF — the document is genuine, only the host differs. |
| CNLINKO YM-20 from cnlinko.com | Not a wall, a gap: CNLINKO's "Download Center" requires "more detailed specifications" via a portal, and no direct 8-pin YM-20 PDF is published. The distributor-hosted copy of the official catalogue datasheet was used instead. |
| GORE vent part-specific spec sheet | Gore publishes portfolio-level datasheets (all obtained) but per-part-number spec sheets are quote-gated. The portfolio sheets do carry the airflow, thread, torque and IEC 60529 IP data needed for the design. |
| 40 mm HDPE spec for the exact stilling-well duty | Obtained a real manufacturer HDPE pipe table (UNILON, SNI 4829.2:2012, PE80/PE100, includes a 40 mm OD row) but it is a pressure-pipe table, not a stilling-well/field-installation spec. Dimensions are usable; duty rating is not. |

---

## 3. CAD models obtained

All 13 files are `ISO-10303-21` STEP, all terminated correctly, and **all 13 declare
`SI_UNIT(.MILLI.,.METRE.)` with zero `CONVERSION_BASED_UNIT` entries** — so units are
millimetres in every case, verified in-file rather than assumed. Each has a same-named
`.txt` recording URL, licence, units and trust.

| Part | File | Format | Source URL | Licence | Units | Trust |
|---|---|---|---|---|---|---|
| M16 cable gland body | `cable-gland-body-m16-stepparts.step` | STEP AP214 | github.com/earthtojake/step.parts `cable_gland_body_m16.step` | MIT | mm | **LOW — stand-in** |
| M12 cable gland body | `cable-gland-body-m12-stepparts.step` | STEP AP214 | same repo `cable_gland_body_m12.step` | MIT | mm | **LOW — stand-in** |
| M16 panel hole cutter | `cable-gland-hole-cutter-m16-stepparts.step` | STEP AP214 | same repo `cable_gland_panel_hole_cutter_m16.step` | MIT | mm | **LOW/SUSPECT** |
| M12 panel hole cutter | `cable-gland-hole-cutter-m12-stepparts.step` | STEP AP214 | same repo `cable_gland_panel_hole_cutter_m12.step` | MIT | mm | **LOW/SUSPECT** |
| 18650 holder, single | `18650-holder-single-stepparts.step` | STEP AP214 | same repo `battery_18650_single_holder.step` | MIT | mm | MEDIUM-LOW |
| 18650 holder, dual | `18650-holder-dual-stepparts.step` | STEP AP214 | same repo `battery_18650_dual_holder.step` | MIT | mm | **LOW/SUSPECT** |
| 18650 holder, Keystone 1042 | `18650-holder-keystone-1042-kicad3d.step` | STEP AP214 | github.com/KiCad/kicad-packages3D `Battery.3dshapes/…` | CERN-OHL-S-2.0 | mm | MEDIUM |
| 18650 holder, MPD BH-18650-PC2 | `18650-holder-mpd-bh-18650-pc2-kicad3d.step` | STEP AP214 | same repo `Battery.3dshapes/…` | CERN-OHL-S-2.0 | mm | MEDIUM |
| Cotter / split pin, ISO 1234 d4×63 | `cotter-pin-iso1234-d4-l63-stepparts.step` | STEP AP214 | same repo `iso_1234_cotter_pin_d4_l063_simple.step` | MIT | mm | MEDIUM |
| M3 brass heat-set insert | `heat-set-insert-m3-long-stepparts.step` | STEP AP214 | same repo `heat_set_insert_m3_long_generic_simple.step` | MIT | mm | **LOW — stand-in** |
| M4 brass heat-set insert | `heat-set-insert-m4-long-stepparts.step` | STEP AP214 | same repo `heat_set_insert_m4_long_generic_simple.step` | MIT | mm | **LOW — stand-in** |
| Enclosure 180×120×90 (Hammond 1554T2GY) | `enclosure-180x120x90-hammond-1554T2GY.step` | STEP AP214 | hammfg.com/files/parts/stp/1554T2GY.zip | free download, no open licence | mm | **HIGH** (with caveat) |
| Enclosure 300×200×90 (Hammond 1554X2GY) | `enclosure-300x200x90-hammond-1554X2GY.step` | STEP AP214 | hammfg.com/files/parts/stp/1554X2GY.zip | free download, no open licence | mm | **HIGH** (with caveat) |

### Trust caveats found by measuring the geometry, not by reading filenames

Bounding boxes were computed from every `CARTESIAN_POINT` in each file. That surfaced
four things worth stating plainly:

1. **Hammond enclosures: the naive bounding box is wrong, the part is not.** 1554X2GY
   measures 300 × 400 × 289 mm raw, against a catalogue outline of 300 × 200 × 90 mm.
   Cause: the files carry **two PRODUCTs** — base and lid — with the lid placed
   offset/exploded, plus 4 far-field referencing points. The 400 mm Y and 289 mm Z are
   placement artefacts. Re-close the assembly after import or you will cut the wrong
   footprint. Also: **the material is polycarbonate, not ABS**, and Hammond's
   Type 4X / 6P is a *NEMA* rating — these must not be relabelled "IP67" per IEC 60529.
2. **The two "panel hole cutter" files are unusable as cutters.** Despite the filename,
   each is the *same length as the gland body* (M16: 75.20 mm; M12: 56.40 mm) — a
   panel-hole cutter should be a short disc. Cutting with them yields a 75 mm-deep hole.
   Take panel-hole diameters from the purchased gland's datasheet.
3. **The "dual" 18650 holder looks like a single holder.** 65.00 × 26.22 × 6.90 mm. Two
   18 mm cells side by side need ~38 mm minimum, and 65.00 mm is exactly one cell length.
   The filename is unreliable — do not lay out a 2-cell pack from it. Use the two KiCad
   models (real Keystone 1042 and MPD BH-18650-PC2 parts) instead.
4. **The M3/M4 heat-set inserts are undersized.** M3 reads 3.24 mm OD, M4 reads 4.32 mm
   OD, both 0 mm thick in Y (revolved 2D profile, no knurl). Common inserts are
   4.0–4.6 mm and 5.0–5.7 mm OD respectively. Size bosses from the insert you buy.
5. KiCad holder bboxes include solder-tail/pad geometry, so the 103.25 mm and 104.50 mm
   lengths are **not** footprint lengths; the 19.83 mm and 22.20 mm heights are the
   meaningful cell-slot dimensions.

---

## 3b. CAD models obtained — Agent CAD hunt (10 STEP + 7 STL + 17 TXT, 1,258,526 bytes)

All 10 STEP files are `ISO-10303-21`, all terminated correctly, and **all 10 declare
`SI_UNIT(.MILLI.,.METRE.)` with zero `CONVERSION_BASED_UNIT` entries** — millimetres
in every case, verified in-file. All 7 STL files are generated ASCII parametrics
modelled in mm (STL carries no unit metadata; each was re-parsed to confirm facet
counts and bounding boxes) and are CC0. Each model has a same-named `.txt` sidecar
recording URL, licence, units and trust.

| Part | File | Format | Source URL | Licence | Units | Trust |
|---|---|---|---|---|---|---|
| Split pin, ISO 1234 d5×80 (**C7 size**) | `cotter-pin-iso1234-d5-l80-stepparts.step` | STEP AP214 | github.com/earthtojake/step.parts `iso_1234_cotter_pin_d5_l080_simple.step` | MIT | mm | MEDIUM |
| Split pin, ISO 1234 d3.2×50 | `cotter-pin-iso1234-d3p2-l50-stepparts.step` | STEP AP214 | same repo `iso_1234_cotter_pin_d3p2_l050_simple.step` | MIT | mm | MEDIUM |
| Flat washer, DIN 125A M3 | `washer-din125-m3-stepparts.step` | STEP AP214 | same repo `din125_flat_washer_m3.step` | MIT | mm | **HIGH (dims)** |
| Flat washer, ISO 7093 large M4 | `washer-iso7093-m4-large-stepparts.step` | STEP AP214 | same repo `iso7093din9021_m4flatwasher.step` | MIT | mm | **HIGH (dims)** |
| Flat washer, DIN 7349 heavy M4 | `washer-din7349-m4-heavy-stepparts.step` | STEP AP214 | same repo `din7349_m4flatwasher.step` | MIT | mm | **HIGH (dims)** |
| Nylon locknut M3 (tall pattern) | `nut-nyloc-m3-stepparts.step` | STEP AP214 | same repo `nylon_locknut_m3_simple.step` | MIT | mm | MEDIUM-LOW |
| Nylon locknut M4 (tall pattern, C5 nut) | `nut-nyloc-m4-stepparts.step` | STEP AP214 | same repo `nylon_locknut_m4_simple.step` | MIT | mm | MEDIUM-LOW |
| Split lock washer M3 | `washer-splitlock-m3-stepparts.step` | STEP AP214 | same repo `split_lock_washer_m3_simple.step` | MIT | mm | MEDIUM-LOW |
| 16×2 LCD module WC1602A | `lcd-1602-wc1602a-stepparts.step` | STEP AP214 | same repo `wc1602a.step` | MIT | mm | MEDIUM-HIGH |
| SMA jack, Amphenol 132291 vertical | `sma-jack-amphenol-132291-vertical-stepparts.step` | STEP AP214 | same repo `sma_amphenol_132291_vertical.step` | MIT | mm | MEDIUM-LOW |
| Flat washer, ISO 7089 normal M4 | `washer-iso7089-m4-normal-parametric.stl` | STL | generated in-repo (no download) | CC0 | mm by construction | MEDIUM |
| 40 mm pipe section, SDR17 | `pipe-40mm-od-sdr17-parametric.stl` | STL | generated in-repo (no download) | CC0 | mm by construction | **LOW — stand-in** |
| Whip element 87 mm (H1) | `whip-87mm-h1-parametric.stl` | STL | generated in-repo (no download) | CC0 | mm by construction | **LOW — stand-in** |
| DS18B20 probe capsule | `ds18b20-probe-sen11050-parametric.stl` | STL | generated in-repo (no download) | CC0 | mm by construction | **LOW — stand-in** |
| JSN-SR04T v2.0 assembly | `jsn-sr04t-v2-parametric.stl` | STL | generated in-repo (no download) | CC0 | mm by construction | **LOW — stand-in** |
| A02YYUW probe assembly | `a02yyuw-sen0311-parametric.stl` | STL | generated in-repo (no download) | CC0 | mm by construction | **LOW — stand-in** |
| 4×4 membrane keypad outline | `keypad-4x4-membrane-parametric.stl` | STL | generated in-repo (no download) | CC0 | mm by construction | **LOW — stand-in** |

### Trust notes for the Agent CAD batch (all from measuring, plus dimension-tracing)

1. **The d5 split pin is the C7 pin.** 10.00 × 5.00 × 80.00 mm: wire Ø5, eye span
   10 (= 2d), length 80 — self-consistent with ISO 1234 d5×80. The pre-existing d4
   file is a correct d4 pin but is **undersized for C7**, which calls for Ø5.
2. **The three kept washers are standards-exact.** DIN 125 M3: radii ID 1.60 /
   OD 3.50 × h 0.50 = 3.2/7/0.5 ✓. ISO 7093 M4: 2.15/6.00 × 1.00 = 4.3/12/1.0 ✓.
   DIN 7349 M4: 2.15/6.00 × 1.60 = 4.3/12/1.6 ✓. All three are 2D revolved
   profiles (zero Y extent) — re-revolve after import if a true solid is needed.
3. **The normal-series M4 flat is a parametric, deliberately.** No open catalogue
   offers a correct one: DIN 125 M4 404s; the ISO 7091 M4 file measures ID 4.5
   (nominal 4.3); the ISO 7092 M4 file measures h 0.5 (nominal 0.8); the
   `flat_washer_normal_m4` file measures h 1.8 (nominal 0.8). None of those was
   saved. The STL is a plain annulus at the ISO 7089 table values (ID 4.3 / OD 9 /
   h 0.8).
4. **Both ISO 4032 hex-nut files were rejected, not saved.** M3 measures
   5.5 × 6.35 × 5.58 (height 5.58 vs 2.4 nominal); M4 measures
   7.54 × 7.08 × 7.24 (height 7.24 vs 3.2 nominal) — the Z histograms show solid
   geometry across the full height, not far-field artefacts, so the models are
   genuinely 2×+ too tall. The nyloc files kept instead have correct
   across-flats/corners (M3: 5.5/6.35; M4: 7.0/8.08) but tall-pattern heights
   (4.8/6.4) — confirm against the purchased nyloc before committing stack height.
5. **LCD: only the WC1602A matches the 80×36 standard.** 80.00 × 36.00 × 15.00.
   `hy1602e` (122 mm long) and `rc1602a` (84×44) are not 1602 outlines and were
   not saved; neither were the 80×6×3 "bezel/mounting-window" strips (single
   rails, not frames) nor the 50×30 "i2c envelope" (unidentified object).
6. **SMA: the jack is an idealised revolve, and its "cutout" companion is a
   trap.** The 132291 file has the right flange class (Ø7.0) but no hex/thread —
   verify against the Amphenol drawing, and take the panel hole from that drawing
   too, because `panel_cutout_sma_bulkhead.step` is a plain 100×50×2 plate with
   **no hole cut** (same cutter-trap as the gland files) and was not saved.
7. **Parametric envelopes and what each one trusts.** Pipe: OD 40 / wall 2.4 =
   the SDR17 row of the UNILON SNI 4829.2 table, read by Agent CAD from a render
   of `hdpe-pipe-unilon.pdf` p.3 (40 row: 3.7/3.0/2.4 for SDR11/13.6/17).
   Whip element: 87 mm from H1, mount nominal. DS18B20 capsule: Ø7×26 + cable
   from `ds18b20-waterproof-probe-sen11050-sparkfun.pdf` p.1. JSN-SR04T board:
   42×29×12 from `jsn-sr04t-2.0-manorshi.pdf` p.1 (its p.2 mechanical drawing is
   blank); probe Ø21.5×19 / ring Ø25 / 23 mm hole from the ProtoSupplies
   distributor table (T3). A02YYUW: **traced from the genuine DFRobot Dimension
   Diagram** (`SEN0311_Web.pdf` p.3, DigiKey-hosted T1 document — the in-repo
   2019 wiki PDF's Installation Dimension section is blank; the DigiKey copy is
   the newer revision that carries the drawing): 84.6/63.6/72.6/29.6/Ø18@34.0/
   12.5+16.5=29.0 deep/cable 300/PH2.0-4P; ear holes not cut, cable stubbed at
   40 mm. Keypad: 70×77×1 outline only (Parallax 27899: 69×76 corroborates the
   class); keys/ribbon omitted as unverifiable.
8. **Taoglas FW.86 free STEP deliberately not saved.** The manufacturer file
   (`taoglas.com/assets/3d-models/FW.86.B.SMA.M_Web.STEP`, fetched with a browser
   User-Agent past Cloudflare) is real AP214 in mm — but contains 108
   VERTEX_POINTs and **zero solids** (wireframe preview only). It is also a
   240 mm loaded whip, a different part from the H1 87 mm monopole.

---

## 4. CAD models wanted but NOT obtained

| Part | Why not obtained |
|---|---|
| **M12 circular connector, 8-pin, panel-mount + panel-mount receptacle** | The only free source found is binder-usa.com, and its CAD endpoint is `…action=tracepartsDownload…` — i.e. it is **TraceParts, which is out of scope for this task**, so it was deliberately not attempted. The M12 *gland* models above are not a substitute: a circular connector receptacle and a cable gland are different parts with different panel cut-outs. Get the STEP from the connector vendor's own portal after account registration, or model the cut-out from the vendor 2D drawing. |
| **DS18B20 waterproof probe assembly (3D)** | Not found free. Printables returns **403** to non-browser clients, GrabCAD returns **401** (login-walled), Thingiverse pages load but file downloads require an account. The bare TO-92 package models on GitHub are the IC, **not** the probe assembly — substituting one for the other would be misleading, so neither was saved. The probe's *datasheet* was obtained (`ds18b20-waterproof-probe-sen11050-sparkfun.pdf`, 7 mm probe Ø). |
| **JSN-SR04T (3D)** | Not found free. No open-source or manufacturer STEP exists; the datasheet (obtained) is the only 2D source. Its probe is a bought part, so use the vendor drawing. |
| **A02YYUW / SEN0311 (3D)** | Not found free. DFRobot publishes no STEP/STL; the datasheet (obtained) carries the installation dimension drawing, which is what should be used. |
| **ABS IP67 enclosure 180×80×100** | Partially substituted. No free STEP exists for that exact size in ABS. Closest free download is Hammond 1554T2GY (180×120×90, **polycarbonate**), obtained. Width and height differ; material differs; NEMA 4X/6P ≠ IEC IP67. |
| **ABS IP67 enclosure 280×200×140** | Partially substituted. Hammond 1554X2GY (300×200×90, polycarbonate) obtained — width matches at 200 mm, but the 1554 family tops out at ~95 mm so **140 mm height is unavailable for free**. If 140 mm is a hard requirement, this part is unsuitable. |
| **40 mm pipe / tubing cross-section** | Not found free as a CAD solid. The `step.parts` catalogue has only 4–8 mm *heat pipes*, no tube/pipe. The HDPE dimension table was obtained as a datasheet instead; the 40 mm cross-section should be drawn from it (DN 40 = 40 mm OD; wall 2.4 mm at SDR 17, 3.0 mm at SDR 13.6, 3.7 mm at SDR 11). |
| **868 MHz whip antenna (3D)** | Not found free. Taoglas publishes free *datasheets* with mm mechanical drawings (e.g. FW.86.B.SMA.M, 868 MHz, IP65, 240 mm) but no free 3D file — the site exposes no STEP/STL link. No open-source antenna model exists. Use the datasheet drawing. |

---

## 4b. CAD models wanted but NOT obtained — Agent CAD hunt

| Part | Why not obtained |
|---|---|
| **M12 8-pin circular receptacle (any real solid)** | **No free path.** Manufacturer tier: binder-usa's M12-8pin page (99 3481 351 08) serves CAD through **`action=tracepartsDownload` (TraceParts — out of scope)** behind a "Verify to download" gate (73 TraceParts markers on the page, verified 2026-10-10); TE.com returns **403 Access Denied** (Akamai) to direct fetch; phoenixcontact.com returns **403**; CNLINKO publishes no STEP (portal only, as previously established). Open tier: step.parts has no circular connector at all (`m12` query returns only a panel-cutout plate and JST headers; `circular/gx16/aviation/binder/8-pin` all return zero). Community tier: GrabCAD copy exists but is **login-walled** (Angular shell, "Log in", no direct file links); Printables returns **403** even with a browser User-Agent; Thingiverse thing pages are JS shells with account-gated file downloads; 3dsearch mirrors are **Cloudflare challenge-walled**; Sketchfab copies are **premium — out of scope**. Nothing was faked: no gland, no JST header, and no generated solid was substituted for a connector. **Path forward:** model the panel cut-out from the CNLINKO YM-20 distributor datasheet already in-repo (`cnlinko-ym20-diverse-electronics.pdf`) for the BOM connector, or register with the chosen receptacle vendor and pull their native STEP. |
| **DS18B20 waterproof probe assembly (downloaded solid)** | No open/manufacturer solid exists; only mounts/holders in community catalogues. Saved a dims-from-datasheet parametric envelope instead (`ds18b20-probe-sen11050-parametric.stl`, Ø7×26 per the in-repo SEN-11050 doc). The bare TO-92 models were deliberately not substituted (IC ≠ probe assembly). |
| **JSN-SR04T (downloaded solid)** | No open/manufacturer solid exists: the lazystones copy is coin-paywalled, the GrabCAD copy is login-walled, the 3dsearch mirror is Cloudflare-walled. Saved a dims-from-datasheet parametric envelope instead (`jsn-sr04t-v2-parametric.stl`). |
| **A02YYUW (downloaded solid)** | DFRobot publishes no 3D; the GrabCAD copy (`grabcad.com/library/a02yyuw-1`) is login-walled. Saved a T1-dimension-traced parametric envelope instead (`a02yyuw-sen0311-parametric.stl`). Useful find for Specs/Build: the DigiKey-hosted `SEN0311_Web.pdf` (T2 host, T1 document) is a newer revision than the in-repo 2019 wiki print and **does carry the Dimension Diagram** (p.3) — worth adding to `datasheets/` by whoever owns that tree. |
| **40 mm pipe/tube (downloaded solid)** | step.parts `round_tube` tops out at dia 25. Saved a parametric section from the verified UNILON table instead (`pipe-40mm-od-sdr17-parametric.stl`). |
| **868 MHz whip (downloaded solid)** | Taoglas free STEP is wireframe-only (see §3b note 8). Saved an H1-dimensioned parametric instead (`whip-87mm-h1-parametric.stl`). |
| **Correct-dim M4 normal flat washer (downloaded)** | No open catalogue offers one (DIN 125 M4 404s; ISO 7091/7092/`flat_washer_normal` M4 files all fail measurement — details in §3b note 3, none saved). Saved a parametric annulus at ISO 7089 values instead. |
| **Correct-dim M4 spring/split-lock washer (any)** | step.parts `split_lock_washer_m4` measures ~Ø3.5 ID vs 4.1 nominal and the detailed `din127_spring_washer_m4` carries stray far-field points with an unreliable bbox — neither verifiable, neither saved. The M3 split-lock sibling verified self-consistent and was saved. For M4 locking, use the saved M4 nyloc instead. |
| **Correct-dim ISO 4032 hex nuts M3/M4 (downloaded)** | Both step.parts files measure 2×+ over nominal height with solid (not artefactual) geometry — rejected, not saved (see §3b note 4). Tall-pattern nylocs saved as the locking-nut answer. |
| **Standard 4×4 membrane keypad (downloaded solid)** | No fetchable open model (see sidecar for the per-site evidence). Saved an outline-only parametric plate (70×77×1). |
| **Keystone-style correct M3/M4 heat-set inserts** | Out of hunt scope (pre-existing stand-ins already flagged), but noted: step.parts carries only the same undersized generic `heat_set_insert_m3/m4_long_generic_simple` pair already in-repo — no correct-dim upgrade available there. |

---

## 5. Reproducing this

The two working open CAD sources are both plain GitHub, and neither needs a login:

- `https://github.com/earthtojake/step.parts` — MIT, ~16,800 STEP files, but the repo
  uses **Git LFS**, so `raw.githubusercontent.com` returns a 130-byte pointer, not the
  model. Use the LFS media host instead:
  `https://media.githubusercontent.com/media/earthtojake/step.parts/main/catalog/step/<file>`
- `https://github.com/KiCad/kicad-packages3D` — CERN-OHL, no LFS, plain raw URLs work.

Two gotchas that cost time and are worth not repeating:

- `file(1)` reports STEP files as "ASCII text", so a plain `.step`/`.pdf` check is
  insufficient. Verify `head -c 12` == `ISO-10303-21` **and** that `END-ISO-10303-21`
  is present. ("ISO-10303-21" is 12 bytes, not 11 — an off-by-one here silently
  rejects every valid file.)
- Always check the declared length unit. Every file here is `SI_UNIT(.MILLI.,.METRE.)`
  with no `CONVERSION_BASED_UNIT`, but that is a result of checking, not a safe default:
  GrabCAD and Printables models in particular are frequently exported in inches.
