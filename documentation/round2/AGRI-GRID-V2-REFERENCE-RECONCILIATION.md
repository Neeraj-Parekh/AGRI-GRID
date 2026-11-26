# AGRI-GRID V2 — Reference-to-CAD reconciliation

**Scope.** The five AI-generated hardware sheets (`AGRI_GRID_V2_Exterior_Reference.png`,
`AGRI_GRID_V2_Enclosure_Internal_Reference.png`, `1Untitled.png` … `5Untitled.png`) are the
only accepted layout authority for the mechanical build. They are not a dimensioned drawing
set: they disagree with each other and with the purchased parts. This file records, element by
element, what the sheets show, what is now in `AGRI-GRID-V2-MASTER.FCStd`, and why any number
differs.

**Rule applied.** Component set and composition follow the sheets. Dimensions follow the
purchased or verified part where one exists; otherwise the sheet's proportion is used and the
value is tagged `PROXY`. No element outside the sheets' component set was added.

Legend: `DIRECT` = vendor/official geometry · `SHEET` = taken from the reference image ·
`PROXY` = envelope built to the sheet's proportion, no verified drawing · `DERIVED` = arithmetic.

---

## 1. Exterior sheet

| Element | Sheet shows | In the master | Basis | Note |
|---|---|---|---|---|
| Enclosure | 255 × 180 × 150, landscape, lid to viewer | 255 W × 180 H × 151.6 D (base 101.6 + lid 50), lid at +X | `DIRECT` Fibox PC 200/150 HG (P/N 6011329) | Closing base and lid gives 151.6; the sheet rounds to 150 |
| Mast | vertical pole, "Ø50 mm typical" | Ø60.3 × 2400, grade −400 to +2000 | `DIRECT` OD / `PROXY` height | Ø50 reads as nominal bore; 2 inch NB pipe is 60.3 OD, which is what the clamps are bored for |
| Solar panel | 450 mm across, 20 W, "example size, check actual model" | 485 × 350 × 22 envelope, 35° above horizontal, centre (170, 0, 1600) | `PROXY` | Matches the 485 × 350 × 22 / 1.98 kg / Voc 21.17 V 20 W SKU; slotted bracket |
| Panel bracket | two arms to the mast, diagonal stay | mast collar at Z 1516–1560, two Ø26 arms to the back rails, Ø24 stay to a second collar at Z 1320, 2 rails + crossbar | `PROXY` | Slotted for either candidate module |
| Radiation shield | Ø120 × 120/140 louvred stack, "Temp & Humidity Sensor (in radiation shield)" | Ø120 stack, 8 louvred plates on 15 mm pitch (Z 1180–1311), 3 posts at r 62, 140 × 140 base, T/H element Ø18 × 52 + PCB in the central well | `SHEET` Ø, `PROXY` stack | Stack 131 tall; the sheet gives both 120 and 140 for its height |
| Water-level sensor | DFRobot SEN0311, 100 mm above the water, drawn as Ø70 × 139 | A02YYUW under a Ø70 × 100 rain cowl on a Ø90 flange, face at Z 252, drop cable from the boom end | `SHEET` layout, `DIRECT` sensor | Water datum Z 150 in the model, so the face is 102 mm above water. The real sensor (63.6 wide, 84.6 ears) does not fit inside a Ø70 can, so it hangs under the cowl |
| Boom | horizontal arm from the mast over the water, braced | Ø20 tube, X −1085…−34 at Z 1161–1181, Ø16 stay to a mast collar at Z 936 | `PROXY` | The shield and the water-sensor drop both hang from the boom end |
| Soil probe | DFRobot SEN0602, 45 wide × 143 tall, prongs below, cable from the top | 45 × 25 × 143 body, 3 × Ø3.6 prongs to Z −75, gland, cable to the Y −95 gland | `SHEET` form | Modelled to the inset's proportions, not to a vendor drawing |
| Antenna | ANT-868-CW-HW-SMA, 135.5 mm, coax to the box | SMA bulkhead on the bottom wall (Y 0), L-bracket at Z 1881–1940, whip 135.5 (tip Z 2087.3), coax down the mast to the bulkhead | `SHEET` length, `PROXY` bracket | |
| Ground anchor | concrete or screw-in, about 300 mm deep | concrete pier, Ø184 → Ø172, Z −300…250 | `SHEET` type, `PROXY` size | Field-poured; the mast is embedded |
| Cable glands | 4 × M20, 1 × M12 vent, 1 × SMA, all on the bottom wall | 4 × M20 at Y −95 / −45 / +45 / +95, M12 vent at Y 118, SMA at Y 0, all on the X = 80 wall | `SHEET` count/positions | |
| Cables | panel, probe and antenna cables visible | panel Ø5.2 to the Y −95 gland, probe Ø5.2 to the Y −95 gland, antenna Ø5.2 to the SMA gland, two saddles on the mast | `SHEET` | The sheet shows the runs; only the minimum hardware (junction box, saddles) was added |

## 2. Internal sheet

| Element | Sheet shows | In the model | Basis | Note |
|---|---|---|---|---|
| Mounting plate | 223 × 148 × 1.5 | MIV 200 plate, 223 × 148 × 1.5, on 4 standoffs | `DIRECT` Fibox MIV 200 (P/N 5514080) | |
| Charge controller | Genasun GV-5, top-left | GV-5 110 × 56 × 29 at the top-left (proxy still 74 × 46) | `DIRECT` (real GV-5 class) | Sunforge spec + official STEP: 110 × 56 × 29; the sheet's 74 × 46 key panel was wrong |
| Battery | top-centre, drawn about 66 mm wide | 3S 18650 pack 151 W × 95 H × 65 D, top-centre | `DERIVED` (real cells) | Sheet drawing is not to scale, see §3.3 |
| Regulators | 5 V / 3.3 V board, top-right | D24V50F5 + D24V22F3 on a carrier, **bottom-right** | `SHEET` parts, `DERIVED` position | 74 + 151 + 35 = 260 > 223, see §3.4 |
| ESP32 | DevKitC, bottom-left | 55 × 28 DevKitC envelope on a carrier, bottom-left | `PROXY` | Carrier variant still open |
| LoRa | E22-900M22S, bottom-centre | E22 on a 36 × 26 carrier, bottom-centre | `PROXY` | No neutral vendor STEP exists |
| RS485 | DFR0845, bottom-right | DFR0845 board, bottom-right | `SHEET` | |
| Terminals + fuse | bottom edge, fuse inline | 3 terminal blocks at Y −106…−39, inline fuse at X 140–150 | `SHEET` | |
| Wiring | red / black / yellow | red +24 V, black 0 V, yellow RS485 pair, blue LoRa UART | `SHEET` colours | |
| Glands | along the bottom wall | as §1 | `SHEET` | |

## 3. Conflicts and how each was closed

### 3.1 Solar panel SKU
Two candidate modules: 516 × 460 × 40, 3.5 kg vs 485 × 350 × 22, 1.98 kg, Voc 21.17 V. The
sheet dimensions 450 mm across and calls itself a 20 W example, which matches the 485 × 350
class. The CAD now uses that envelope and a bracket with slotted rails. **Status: OPEN** until
the SKU is ordered.

### 3.2 GV-5 envelope
The sheet's key panel gives 74 × 46 × 22, but Sunforge's GV-5 product page and the official
1591MSFLBK STEP give **110 × 56 × 29** (4.3 × 2.2 × 1.14 in, 80 g). The sheet was wrong; the
smaller value is not the GV-5. The P1 base was re-laid out for the real unit in v1.4. The
master proxy is still 74 × 46 × 22 and needs re-scaling; the Fibox has room, so this is a
proxy fix, not an enclosure change. **Closed on dimensions; master proxy open.**

### 3.3 Battery
The sheet draws the pack about 66 mm wide on a 223 mm plate. A real 3S 18650 pack is
151 × 65 × 95; the drawn size cannot hold 3 cells in any orientation. Real pack used.
**Closed, documented deviation.**

### 3.4 Regulator position
The sheet puts the regulator board top-right. With the real GV-5 rotated 56 wide, GV-5 (56)
+ battery (151) + regulators (35) = 242 mm on a 223 mm plate, so the board cannot be top-right
without overhanging the battery. It sits bottom-right, adjacent to the RS485 board it feeds.
**Closed, arithmetic.**

### 3.5 Lid offset (old master)
The previous master had the lid starting at the box's back (X 56) instead of the parting line
(X 157.6). Rebuilt from the Fibox STEP with the lid closed at X 157.6–207.6, using a proper
rotation. **Closed.**

### 3.6 Orientation (old master)
The previous master was portrait (255 tall) with the internal layout rotated against the sheet.
Rebuilt landscape: 255 wide (Y), 180 tall (Z), opening +X, internal plate on the back wall.
**Closed.**

### 3.7 Shield vs ultrasonic (old master)
The first station build put the ultrasonic under the radiation shield. The sheet separates
them: the shield holds the temperature/humidity sensor, and the SEN0311 water-level sensor
hangs at the water surface. Both are now in their sheet positions. **Closed.**

### 3.8 Sensor housing size
The sheet draws the water sensor as a Ø70 × 139 body. The purchased A02YYUW is 63.6 wide with
84.6 mm mounting ears, so it cannot sit inside a Ø70 can. It is carried under a Ø70 × 100 rain
cowl on a Ø90 flange; the face still sits 100 mm above the water. **Closed, documented
deviation.**

## 4. Deliberately not in the model

Nothing outside the sheets' component set: no LTE modem, no camera, no second enclosure, no
guy wires, no separate sensor pole, no enclosure window. The only additions are the panel
junction box, two cable saddles, the antenna coax and the probe cable: the cable runs the
sheets show, with the minimum hardware to make them buildable.

## 5. Still open

1. Solar panel SKU (the 485 × 350 class is modelled), and therefore the final bracket holes.
2. DevKitC board variant (carrier plate holes).
3. E22-900M22S neutral STEP (currently an envelope carrier).
4. Transducer face protector: perforation pattern and mounting.
5. Soil probe and T/H element: vendor part numbers beyond the sheet's SEN0602 and the
   unspecified "Temp & Humidity Sensor".
6. Sensor height above water: 100 mm modelled against a Z 150 water datum, set at installation.
