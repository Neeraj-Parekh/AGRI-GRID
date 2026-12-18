# AGRI-GRID: purchased-part dimensions for CAD (research notes)

Compiled 2026-12-11 for the PETG housings (Bambu A1, CadQuery). Every URL below was opened and read for this note.
Confidence: **H** = manufacturer drawing or two sources that agree; **M** = one good seller listing, or sources that roughly agree; **L** = one weak source, sources that conflict, or my inference.
Rule of thumb: cheap modules from Indian sellers vary between batches. Measure the actual parts with calipers before the final print, and keep the CadQuery parameters at the top of the script.

---

## 1. SOIC to DIP adapter PCBs and IC packages

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| SOP14/SSOP14/TSSOP14 to DIP14 (common blue/green) | Board L x W | 17.78 x 17.78 mm (square) | Probots | https://probots.co.in/sop14-ssop14-tssop14-smd-to-dip-pcb-adapter-board.html | M |
| same | DIP row spacing | 15.24 mm (0.6") | Probots | same | M |
| same | Output hole dia | 1.0 mm, 2.54 mm pitch, headers NOT included | Probots | same | M |
| same | Price | Rs 40 incl. GST | Probots | same | H |
| SOP14 variant (Kitsguru table) | Board L x W | 17.8 x 17.8 mm | Kitsguru | https://kitsguru.com/products/ssop14-0-65-and-1-27mm-pitch-adapter-board | M |
| same | Price | Rs 36 | Kitsguru | same | H |
| SOP14 to DIP14 (Hubtronics) | Board size | not listed; Rs 23.60 incl. GST | Hubtronics | https://hubtronics.in/1750?tag=SOP14 | - |
| SOIC14 to DIP14 (US ProtoSupplies version, a different layout) | Board | 17.78 x 15.62 mm, 1.6 mm thick, rows 12.7 mm (0.5") apart | ProtoSupplies | https://protosupplies.com/product/pcb-soic-tssop-14-to-dip-adapter-enig-pins/ | H (for that board) |
| SOIC14 to DIP14 (US Amplified Parts version) | Board | 26.1 x 9.9 x 1.6 mm (1.028 x 0.389 x 0.063 in) | Amplified Parts | https://www.amplifiedparts.com/products/pcb-smd-thru-hole-adapter-soic-14-dip-14 | H (for that board) |
| SOP16 to DIP16 (Kitsguru table) | Board L x W | 21 x 15.6 mm | Kitsguru | https://kitsguru.com/products/ssop16-0-65-and-1-27mm-pitch-adapter-board | M |
| SOP16/SSOP16 to DIP16 (Probots V2) | Board L x W | 21 x 15 mm; claims 15.24 mm row spacing | Probots | https://probots.co.in/v2-sop16-ssop16-wide-body-smd-to-dip-adapter-board.html | L (a 15.24 mm row on a 15 mm wide board is impossible, so the row spacing is probably 12.7 mm) |
| same | Price | Rs 40 incl. GST | Probots | same | H |
| SOP16 to DIP16 (FlyRobo) | Board L x W x t | 20 x 17 x 1.5 mm | FlyRobo | https://www.flyrobo.in/sop16-transfer-dip16-ic-adapter-plate-pcb-board | M |
| same | Price | Rs 6.26 each incl. GST (min. order 5) | FlyRobo | same | H |
| SOP16 to DIP16 (Robu, pack of 5) | Size | not listed; Rs 31 | Robu | https://robu.in/product/sop16-transfer-to-dip16-ic-adapter-converter-adapter-plate | - |
| SOP16/SOP28 combo adapter (ElectronicsComp) | Board | 37 x 18.5 x 1.5 mm | ElectronicsComp | https://www.electronicscomp.com/sop16-sop28-to-dip16-dip28-pcb-adapter | M |
| 2.54 mm male header (for the adapters) | Plastic body / mating pin / tail | 2.5 mm / 6 mm / 3 mm (total 11.5 mm) | LCSC (Kinghelm KH-2.54PH180 L11.5) | https://www.lcsc.com/product-detail/C2905487.html | H |
| 74AC14 SOIC-14 (onsemi 74AC14SC, case 751A-03) | D x E (body) | 8.55-8.75 x 3.80-4.00 mm | onsemi datasheet | https://www.onsemi.com/pdf/datasheet/74ac14-d.pdf | H |
| same | H (lead tip to lead tip) | 5.80-6.20 mm | onsemi | same | H |
| same | A (height) | 1.35-1.75 mm; pitch 1.27 mm | onsemi | same | H |
| SN74AC14 SOIC-14 (TI D) | Body / with leads / height | 8.65 x 3.9 mm nom.; 5.8-6.2 mm; 1.75 mm max | TI datasheet | https://www.ti.com/lit/gpn/sn74ac14 | H |
| SN74AC14 PDIP-14 (TI N) | Body | 19.3 x 6.35 mm nom.; 9.4 mm with pins | TI | same | H |
| 74HC4040 SO16 (Nexperia SOT109-1) | D x E / HE / A | 9.8-10.0 x 3.8-4.0 / 5.8-6.2 / 1.75 max mm | Nexperia datasheet (mirror) | https://pdf.elecfans.com/p/6793280.html | H |
| SN74HC4040 SOIC-16 (TI D) | Body | 9.90 x 3.90 mm nom. | TI datasheet | https://www.ti.com/lit/gpn/SN74HC4040 | H |
| SN74HC4040 PDIP-16 (TI N) | Body | 19.31 x 6.35 mm nom. (rows 7.62 mm, the JEDEC standard) | TI | same | H body / M rows |

Note: Nexperia no longer lists a DIP-16 74HC4040 (74HC4040N was removed from the datasheet). If you want a DIP-16 part in India, use TI's SN74HC4040N or CD74HC4040E.

## 2. Perfboard / stripboard

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| 7x9 cm double-sided proto board (FR4) | Size / thickness | 90 x 70 mm, 1.6 mm, FR4 | Quartz Components | https://quartzcomponents.com/products/7x9cm-double-sided-universal-pcb-prototype-board | M |
| same | Price | Rs 48 | Quartz | same | H |
| same | Size / thick / pitch | 90 x 70 mm, 1.6, 0.1" (2.54 mm) pitch, FR4, HASL; Rs 88.50 incl. GST | Zbotic | https://zbotic.in/product/7-x-9-cm-universal-pcb-prototype-board-double-sided/ | M |
| same | Thick / pitch / hole | 1.6 mm, 2.54 mm, about 1 mm hole; Rs 54.28 incl. GST | DNA Technology | https://www.dnatechindia.com/zero-pcb-7X9-double-sided-glass-india.html | M |
| Phenolic (brown) "zero PCB" | Material / thick / pitch / hole | FR1/FR2 paper phenolic, 1.6 mm, 2.54 mm, about 1 mm | DNA Technology | https://www.dnatechindia.com/zero-pcb-9X15-single-sided-paper-india.html | M |
| Vero matrix board (FR4 reference) | Thick / pitch / hole | 1.6 mm, 2.54 mm, 1.0-1.02 mm | RS (Vero 0434605) | https://uk.rs-online.com/web/p/matrix-boards/0434605 | H |
| Large FR4 board (cut-to-size source) | Thick / pitch / hole | 1.6 mm, 2.54 mm, about 1 mm; 18 x 30 cm; Rs 260 | ThinkRobotics | https://thinkrobotics.com/collections/prototyping-accessories-online/products/universal-pcb-board-5x7-7x5cm | M |

**Cutting a 22.0 x ~62 mm strip:** I found no seller figure for a minimum cut width; the numbers below are my own arithmetic.
- A strip cut halfway between hole rows is N x 2.54 mm wide: 8 rows = 20.32 mm, 9 rows = 22.86 mm.
- 22.0 mm is therefore not a natural width. Cut 9 rows (22.86 mm) and sand 0.43 mm off each edge. That leaves about 0.34 mm of material outside the outer holes, so treat the two edge rows as "rail only" (no pads, no solder).
- Alternatively, make the slot 20.3-20.4 mm and use an 8-row strip.
- The length is fine: 62 mm is about 24.4 pitches. Cut at 24 holes = 60.96 mm or 25 holes = 63.5 mm.
- FR4 cuts cleanly by scoring and snapping, or with a hacksaw and file. Phenolic chips and cracks more easily on a 1-row margin.
- Thickness: nominal 1.6 mm. Assume normal laminate tolerance (about +/-0.15 mm). FlyRobo and ElectronicsComp list some small boards as 1.5 mm.

## 3. Waterproof DS18B20 stainless probe

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| DFRobot DFR0198 (reference design) | Tube | 6 mm dia x 35 mm long | DFRobot | https://www.dfrobot.com/product-689.html | H |
| same | Cable OD / length | 4 mm / 95 cm | DFRobot | same | H |
| Robocraze generic 1 m | Tube | 6 mm dia; length given as 30 mm in the text but 50 mm in the spec table (the page conflicts) | Robocraze | https://robocraze.com/products/ds18b20-waterproof-digital-thermometer-sensor-probe | M dia / L length |
| same | Cable OD / length / price | 4 mm / about 91-100 cm / Rs 73 | Robocraze | same | M |
| 7Semi 2 m | Price | Rs 258 (dimensions not given) | Robocraze | https://robocraze.com/products/7semi-ds18b20-2m-cable-waterproof-digital-temperature-probe | H price |
| 7Semi 3 m | Probe / price | "2-inch" (about 50 mm) probe, listed as 5 x 0.6 x 0.6 cm; Rs 345 | Robocraze | https://robocraze.com/products/ds18b20-digital-temperature-sensor-probe-with-3m-waterproof-cable-7semi | M |
| Okystar 5 m (EU, size reference) | Probe | 6 x 50 mm, 5 m cable | Botland | https://botland.store/waterproof-probes/16556-waterproof-probe-with-temperature-sensor-ds18b20-okystar-5m-5904422307059.html | M |

Lengths sold in India: 1 m (common, about Rs 70-110), 2 m (Rs 258) and 3 m (Rs 345) at Robocraze. I did not find a 5 m version at an Indian seller I could open.

## 4. JSN-SR04T (v2.0/v3.0) and A02YYUW

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| JSN-SR04T v3.0 transducer | Body dia x length | 21.5 x 19 mm | ProtoSupplies | https://protosupplies.com/product/jsn-sr04t-v3-0-waterproof-ultrasonic-range-finder/ | M |
| same | Front outer ring dia | 25 mm | ProtoSupplies | same | M |
| same | Panel hole | "approximately 23 mm" | ProtoSupplies; also the HEStore datasheet | same; https://www.hestore.eu/prod_getfile.php?id=18743 | M |
| JSN-SR04T (2.0) | Panel hole | 22 mm | Bastelgarage | https://www.bastelgarage.ch/jsn-sr04t-waterproof-ultrasonic-distance-sensor | M |
| JSN-SR04T | "Sensor dimensions" | 23.5 x 20 mm; "mounting hole 18 mm" (unclear which part this refers to) | Makerguides copy (UMN PDF) | https://saliterman.umn.edu/sites/saliterman.umn.edu/files/files/general/arduino_waterproof_jsn-sr04t_ultrasonic_sensor_2_examples.pdf | L |
| Cable length | | 2.5 m (several sources); DroneBot says 2 m | ProtoSupplies, Components101, Hubtronics, HEStore | https://components101.com/sensors/jsnsr04t-waterproof-ultrasonic-sensor-pinout-datasheet-working-application-alternative | H (2.5 m) |
| Cable type | | Coax, plugged into a socket on the back of the board | MySensors forum, UMN PDF | https://forum.mysensors.org/post/114271 | M |
| Cable OD | | NOT FOUND | - | - | - |
| Control board v3.0 | L x W x H | 41 x 28 x 20 mm, four M3 holes | ProtoSupplies | (ProtoSupplies URL above) | M |
| Control board v2.0 | L x W x H | 41.3 x 28.5 x 17.8 mm; holes about 2.5 mm, spaced 36 x 23.3 mm centre to centre | Make Electronics | https://make.net.za/product/0me1205/ | M |
| Control board | Size | 42 x 29 x 12 mm | JSN-SR04T-2.0 datasheet; Bastelgarage | https://www.mikrocontroller.net/attachment/541933/JSN-SR04T-2.0.pdf | M |
| same | Size / price | 41 x 29 x 12 mm; Rs 313 incl. GST (v3.0) | Hubtronics | https://hubtronics.in/sensors/other-sensors/jsn-sr04t-3.0-ultrasonic-sensor | M |
| Board signal header | | 1 x 4 pins: 5V, RX/TRIG, TX/ECHO, GND | ProtoSupplies, HEStore | (above) | H |
| A02YYUW (DFRobot SEN0311) | Connector / IP | PH2.0-4P connector, IP67; price USD 15.90 | DFRobot | https://dfrobot.com/product-1935.html ; https://wiki.dfrobot.com/_A02YYUW_Waterproof_Ultrasonic_Sensor_SKU_SEN0311 | H |
| same | India price | Rs 1,709.82 incl. GST (Evelta) | Evelta | https://evelta.com/a02yyuw-waterproof-ultrasonic-distance-sensor-3-450cm-uart-ip67 | H |
| same | Outer dimensions, cable length | NOT FOUND in text. The dimensions exist only as an image on the DFRobot wiki and Core Electronics pages. | - | https://core-electronics.com.au/a02yyuw-waterproof-ultrasonic-sensor.html.plain.md | - |

(The Arduino-forum figures of 16/12.5 mm diameter and 10 mm height, https://forum.arduino.cc/t/jsn-sr04t-dimensions/386215/3, describe a different or bare transducer, not the rubber-sleeved head. Ignore them.)

## 5. PG7 nylon cable gland

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| PG7 thread (DIN 40430) | OD / core / pitch | 12.5 / 11.3 / 1.27 mm | Lapp/SOS T21 thread table | https://www.soselectronic.com/docs/1/1937/T21%20Thread%20dimensions%20for%20cable%20glands_Tightening%20torques%20and%20installation%20dimensions%20for%20cable%20glands.pdf | H |
| PG7 clearance hole | | 12.8 mm (-0.2), i.e. 12.6-12.8 | same | same | H |
| Jacob Perfect PA7001 PG7 | Thread length / AF / height / clamp | 8 mm / 15 mm / 30.5 mm / 3-6.5 mm | Jacob datasheet (Farnell) | https://www.farnell.com/datasheets/3680044.pdf | H |
| Jacob 50.007 PA (DigiKey India) | Thread length / clamp / price | 8.00 mm / 3.00-6.50 mm / Rs 131 each | DigiKey India | https://www.digikey.in/en/products/detail/jacob-gmbh/50-007-PABSSW/11674493 | H |
| Lapp SKINTOP ST PG7 | Clamp / thread length / AF / overall length | 2.5-6.5 / 8 / 15 / 32 mm | Lapp APAC catalogue | https://t3.lappcdn.com/fileadmin/DAM/Lapp_APAC/One_Asia_Catalogue_FY20_21/Skintop/SKINTOP_ST_PG_COMBI_PACK_pg144.pdf | H |
| PG7 plastic locknut (Weidmuller SKMU) | AF / thickness / OD over corners | 19 mm / 5 mm / 21.95 mm | Weidmuller datasheet | https://mouser.com/datasheet/2/575/1697440000_SKMU_PG7_K_GR_en-2463730.pdf | H (for that nut) |
| RS PRO nylon PG7 (generic) | Clamp | 3-6.5 mm | RS | https://uk.rs-online.com/web/p/cable-glands/2101373 | H |

Generic Chinese PG7 glands sold on Amazon.in and IndiaMART follow the same pattern (8 mm thread, 15 mm hex, 3-6.5 mm clamping), but their locknut AF varies between brands: I saw 15-19 mm.

## 6. Small multi-core shielded cable

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| 4-core 0.22 mm2 (24 AWG) screened | OD | 4.4 mm | RS PRO 6600439 | https://uk.rs-online.com/web/p/twisted-pair-multicore-data-cable/6600439 | H |
| Lapp UNITRONIC LiYCY 6 x 0.25 mm2 screened | OD | 6.0 mm | RS 4918680 | https://uk.rs-online.com/web/p/twisted-pair-multicore-data-cable/4918680 | H |
| Lapp UNITRONIC PUR CP 3 x 0.25 | OD | 4.7 mm | Lapp India | https://e.lapp.com/in/p/low-frequency-data-transmission/unitronic-pur-cp-3x0-25-0032801 | H |
| Lapp 6 x 0.25 shielded (India) | Price | Rs 495/m (IndiaMART listing) | IndiaMART | https://m.indiamart.com/impcat/multicore-shielded-cables.html | M |

All of these fit the PG7 range (3-6.5 mm). A 6-core 0.25 mm2 cable at about 6.0 mm sits near the top of that range, so choose a 3.5-6.5 mm gland, not a 2-5 mm one.

## 7. 14 mm glass reed switch

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| Generic "2x14 mm" NO reed (Robu Y213) | Glass dia / glass length / overall | 2 mm / 14 mm / 45 mm; Rs 14 | Robu | https://st.robu.in/product/white-reed-switch-y213-2x14mm-normal-open | M |
| same (Kitsguru) | same | 2 / 14 / 45 mm; 0.55 A, 10 W; Rs 23 | Kitsguru | https://kitsguru.com/products/reed-tube-magnetic-control-switch-2-14mm-reed-tube-normally-open-2x14mm-long-brand-new | M |
| ElectronicsComp / Probots 2x14 | AT | not listed (Rs 12 + GST / Rs 30) | ElectronicsComp, Probots | https://www.electronicscomp.com/white-reed-switch-y213-214mm-normal-open ; https://probots.co.in/14mm-reed-switch-magnetic-control.html | - |
| Littelfuse/Hamlin MDSR-7 | Glass | 12.7 x 1.8 mm (NOT 14 mm) | Littelfuse datasheet (Farnell) | https://www.farnell.com/datasheets/1838882.pdf | H |
| same | AT range | 10-25 AT only (rated at 20 AT); 0.5 A, 10 W, 200 V | same | same | H |
| Littelfuse MDSR-4-22-38 | Glass / AT | 15.24 x 2.28 mm / 22-38 AT | RS | https://uk.rs-online.com/web/p/reed-switches/9058910 | H |
| Littelfuse MDSR-4-12-23 | AT | 12-23 AT | DigiKey | https://www.digikey.com/en/products/detail/littelfuse-inc/MDSR-4-12-23/200302 | H |
| Standex/Meder ORD 324/35-40 AT | Glass length / dia / overall | 14 mm / 2.2 mm / 44.3 mm; 0.5 A, 10 VA, 200 V | datasheets.com | https://www.datasheets.com/standex-meder-electronics/ord-324-35-40-at | H |
| Standex KSK-1A35-3035 | AT / body | 30-35 AT; 10.5 x 2.2 mm body | DigiKey | https://www.digikey.com/en/products/detail/standex-meder-electronics/KSK-1A35-1-3035/5168655 | H |

Findings:
- Indian sellers do not list an AT value for the generic 2x14 mm reeds, so their sensitivity is unknown.
- MDSR-7 cannot meet a 30-40 AT target: it is 12.7 mm long and only goes up to 25 AT.
- A real 14 mm glass part sold in a 30-35 or 35-40 AT band is the Standex/Meder ORD 324 (a search listing showed both ORD 324/30-35 AT and /35-40 AT). The nearest Littelfuse part is MDSR-4-22-38 (15.24 mm glass, 22-38 AT).
- In AT terms, a higher number means less sensitive: 10-15 AT is very sensitive, 20-25 AT is mid, and 30-40 AT is "less sensitive" (needs a stronger magnet or a closer approach).
- Lead diameter: not found in any source I read.

## 8. Pipes

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| 32 mm rigid conduit, IS 9537 (Part 3):2021 | OD / tolerance | 32 mm, -0.4 mm (so 31.6-32.0) | BIS training copy of IS 9537-3:2021, Table 1 | https://www.services.bis.gov.in/php/BIS_2.0/trainings/assets/uploads/90739_19052022114319_1.pdf | H |
| same | Min ID, light / medium / heavy | 28.6 / 27.8 / 26.6 mm (so wall at most about 1.7 / 2.1 / 2.7 mm) | same | same | H (ID) / M (wall, derived) |
| Polyline 32 mm conduit (example) | OD / wall | 32 mm / 2 mm | L&T SuFin | https://lntsufin.com/product/polyline-pvc-rigid-electrical-conduit-3-m-2-mm/17573-298 | M |
| 110 mm SWR, IS 13592:1992 | Mean OD | 110.0-110.4 mm; any point 108.6-111.4 | IS 13592 (law.resource.org) | https://law.resource.org/pub/in/bis/S03/is.13592.1992.pdf | H (1992 edition) |
| same | Wall, Type A / Type B | 2.2-2.7 / 3.2-3.8 mm | same | same | H |

## 9. Boards and modules

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| ESP32 DevKit V1 DOIT 30-pin | L x W | 51.8 x 28.2 mm | Mischianti | https://mischianti.org/2021/02/17/doit-esp32-dev-kit-v1-high-resolution-pinout-and-specs/ | M |
| same | L x W | 51.45 x 28.33 mm | espboards.dev | https://www.espboards.dev/esp32/esp32doit-devkit-v1/ | M |
| same | Overall incl. headers | 51.4 x 28.5 x 15 mm | tinkered.ai | https://tinkered.ai/components/esp32-devkit-v1 | L |
| same | (conflicting) | "51 x 25.4 mm" (25.4 is probably the row spacing) | Cirkit Designer | https://docs.cirkitdesigner.com/component/dcc669d4-c07d-400a-a222-de627b6e2c09/esp32-devkit-v1-30-pin | L |
| DS3231 ZS-042 | L x W x H | 38 x 22 x 14 mm | tronic.lk | https://tronic.lk/product/ds3231-precision-rtc-real-time-clock-module-without-bat | M |
| same | W x L x H | 43.2 x 22.4 x 14.7 mm (probably including the header pins) | Pimoroni | https://shop.pimoroni.com/products/rtc-ds3231-module | M |
| Micro-SD SPI module (6-pin, with regulator) | L x W, holes | about 42 x 24 mm, 4 x M2 holes of 2.2 mm (spacing not given) | Envistia | https://envistiamall.com/blogs/learn/micro-sd-card-spi-module-user-guide | M |
| 2S 8A BMS (narrow strip type) | L x W x t | 41 x 8 x 2.2 mm | Kunkune | https://kunkune.co.uk/shop/uncategorized/2s-8a-7-4v-8-4v-18650-li-ion-lithium-battery-charger-protection-board-bms/ | L (many 2S boards exist; Robu also sells a round HX-2S-A2) |
| AMS1117-3.3 mini module | L x W | 13 x 9 mm | ProtoSupplies | https://protosupplies.com/product/ams1117-5v-to-3-3v-step-down-regulator-module/ | M |
| AMS1117 4-pin module (ElectronicsComp) | Size / price | not listed; 2 mounting holes; Rs 19 + GST | ElectronicsComp | https://www.electronicscomp.com/ams1117-3.3v-power-supply-module | - |
| 1-ch 5V relay (optocoupler) | L x W x H, holes | 38 x 26 x 18 mm, 4 holes of 3.1 mm; Rs 29 | Robu | https://aws.robu.in/product/1-channel-isolated-5v-relay-module-opto-coupler-for-arduino-pic-avr-dsp-arm | M |
| 1-ch 5V relay (Jaycar XC4419) | L x W x H | 40 x 27 x 18 mm | Jaycar datasheet | https://assets.jaycar.com.au/XC4419_datasheetMain_67844.pdf | M |
| 1-ch relay (Robocraze) | Size | "3 x 2 x 1 cm"; Rs 49 | Robocraze | https://robocraze.com/products/1-ch-5v-relay-board | L |
| LM2940 module | | NOT FOUND (no standard breakout; it is usually a TO-220 on perfboard) | - | - | - |

## 10. Breathable vent plug (M12)

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| Gore PolyVent Standard M12x1.5 | Height / width | 15.55 mm / 17 mm; IP68; GBP 5.89 | RS | https://uk.rs-online.com/web/p/enclosure-ventilation/2821505 | H |
| Gore screw-in M12x1.5 | Hex AF / hole / O-ring / torque | 16 mm / 12.2 +/-0.1 mm through-hole with chamfer / 10x2 silicone O-ring / 0.7 Nm | Gore datasheet | https://kr.gore.com/system/files/2025-04/gore-ptv-screwin-datasheet-en.pdf | H |
| Amphenol LTW VENT-MS1NME (M12x1.5, metal, 17) | India price | Rs 499.61 (DigiKey India) | DigiKey India | https://www.digikey.in/en/products/detail/amphenol-ltw/VENT-MS1NME-O8001/9486400 | H price |
| Generic M12 polyamide air-vent plug (Faridabad supplier) | Price | Rs 39 (no dimensions given) | aajjo / IndiaMART-style listing | https://www.aajjo.com/product/m12-air-vent-plug-polyamide-in-faridabad-eleczar-private-limited | L |

## 11. 12 V pump and 2-pin waterproof connector

| Item | Dimension | Value | Source | URL | Conf. |
|---|---|---|---|---|---|
| R385 diaphragm pump | Size / port / current / price | 90 x 40 x 34 mm; tube 9 mm OD / 6 mm ID; 0.5-0.7 A; Rs 209 | Robocraze | https://robocraze.com/products/r385-dc-pump | M |
| R385 (Robu) | Price | Rs 179 | Robu | https://robu.in/product/dc6-12v-mini-aquarium-water-pump-r385 | H price |
| AD20P-1230C brushless submersible | Cable / current / price | 45 cm lead, 5.5 mm DC jack, 0.3-0.35 A; Rs 394 incl. GST | Zbotic | https://zbotic.in/product/ad20p-1230c-ultra-quiet-dc-12v-3m-240l-h-brushless-submersible-water-pump-with-cable-45cm/ | M |
| Pump lead OD | | NOT FOUND (the R385 has bare tabs or flying leads) | - | - | - |
| 2-pin IP68 "W13" cable connector | Cable range / body | 4-6.5 mm cable; 48 x 18.8 mm; 13 A | Maplin | https://pro.maplin.co.uk/products/2-pin-waterproof-w13-male-plug-cable-connector-ip68 | M |
| SP17 2-pin IP68 (RS PRO) | Shell / current | 17 mm shell, 10 A | RS | https://sg.rs-online.com/web/p/industrial-circular-connectors/0304398 | M |

---

## Recommended CAD envelopes (mm, clearance included, for PETG on an A1)

General: add +0.2 mm per side (+0.4 on a diameter) for sliding or loose fits, and +0.1 per side for snug fits. Print test coupons first.

1. **SOP14 to DIP14 adapter:** pocket 18.2 x 18.2, board thickness 1.6 (slot 1.9). DIP rows 15.24 apart (Indian Probots/Kitsguru type); keep a parameter for 12.7 in case the board is a different layout. Header envelope 11.5 total (3 below the board, 2.5 plastic body, 6 above). Height over the board top: 1.75 for the SOIC body plus solder, so allow 2.5.
   **SOP16 to DIP16 adapter:** pocket 21.5 x 17.5 (covers the 21 x 15.6 and 20 x 17 variants), t = 1.6 (slot 1.9). Measure the row spacing; the most likely value is 12.7.
   **IC keep-outs:** SOIC-14 9.0 x 6.4 x 2.0; SOIC-16 10.3 x 6.4 x 2.0; DIP-16 body 19.8 x 6.8, 7.62 row spacing.
2. **Perfboard strip in a 20 mm bore:** slot width 1.9 (1.6 board; 0.3 allows for a 1.75 board and PETG shrink). Recommended strip width 22.0 is possible only by sanding a 9-row strip; slot-to-slot distance 22.4 (0.2 per side). Slot depth at least 1.5 per side. The bore chord at 22.4 is wider than a 20 mm bore, so the slots must sit in the wall material. Length cut 61.0 (24 holes), pocket 61.6. Alternative: an 8-row strip of 20.3, slot-to-slot 20.7.
3. **DS18B20 capsule:** bore 6.4 dia x 52 long (covers 6 x 50; the DFRobot 6 x 35 also fits). Cable channel 4.4 dia (4.0 cable). The crimp end where tube meets cable has a heat-shrink transition, so allow 6.4 for a further 10 mm.
4. **JSN-SR04T head:** panel through-hole 22.5 (sources say 22-23; the rubber sleeve grips the hole). Counterbore for the front ring 25.6 dia x about 2 deep if you want it flush. Rear clearance 22.5 dia x 21 long behind the panel. Cable channel 5.0 dia (OD not verified; measure it).
   **Control board:** pocket 42.0 x 29.5, height 20 (v3.0 is 20 tall; v2.0 is 12-18 tall). Holes M3 / 2.5 at 36.0 x 23.3 centres (v2.0 source). Make the standoffs slotted ±0.5.
5. **PG7 gland:** panel hole 12.7 (12.6-12.8). Wall thickness at most 6 (thread length 8, minus 5 for the locknut, gives about 3-6). Body hex clearance circle 18.0 (15 AF = 17.3 across corners). Locknut clearance circle 23.0 (19 AF worst case = 21.95 across corners), nut thickness 5. Height above the panel about 23-25 (30.5-32 overall minus 8 thread). For a thread printed directly into PETG, use the 12.5 OD with 1.27 pitch, but a through-hole plus locknut is more reliable.
6. **Cable for the PG7:** 4-core 24 AWG about 4.4; 6-core 0.25 mm2 about 6.0. Cable channel 6.5.
7. **Reed switch 2 x 14:** groove 2.4 dia x 15 long glass pocket. Leads: 0.6 wide channels, total length 45. Do not bend the leads within 2 mm of the glass.
8. **32 mm conduit:** socket ID 32.3 (accepts 31.6-32.0). Insert into conduit: OD at most 26.4 for heavy gauge or 28.4 for light gauge; measure the pipe you buy.
   **110 mm SWR:** clamp or socket ID 110.8 (covers 108.6-111.4 out-of-round, mean 110.0-110.4). Insert into the pipe: OD at most 102.0 for Type B (ID at least 102.4) or 104.2 for Type A (ID at least 104.6).
9. **ESP32 DevKit V1:** pocket 52.4 x 29.0. Header rows probably 25.4 apart (measure). Height envelope 15 above the carrier including headers; plan 13 above the board top for the USB plug and module. Keep the USB end open.
   **DS3231 ZS-042:** 38.6 x 22.6, height 15 (CR2032 holder on the back).
   **Micro-SD module:** 42.6 x 24.6, M2 bosses 2.2 dia (measure spacing).
   **Relay:** 40.5 x 27.5 x 19, M3 bosses 3.1.
   **2S BMS:** depends on the board you buy; reserve 42 x 16 x 4 (strip type).
   **AMS1117 module:** 13.5 x 9.5 x 5 (mini) or reserve 25 x 12 for the 4-pin type.
10. **M12 vent:** M12x1.5 hole 12.2 (Gore spec), 18 dia clearance for the 16 AF hex, 16 head clearance height, flat O-ring face at least 14.5 dia.
11. **Pump and connector:** R385 pocket 91 x 41 x 35, 9 mm hose barb. 2-pin W13 connector: 19.5 dia x 50; cable 4-6.5.

## Could not verify

- JSN-SR04T transducer cable OD, and the connector type and pitch on the board for the transducer coax (described only as a plug or socket).
- Mounting-hole spacing of the JSN-SR04T v3.0 board (the only spacing found, 36 x 23.3, is for a v2.0-style board).
- A02YYUW (SEN0311) outer dimensions and cable length (the drawing exists only as an image).
- DIP row spacing of SOP16 to DIP16 boards (Probots says 15.24, which does not fit their own 15 mm board width).
- Lead diameter of the 2x14 mm reed switch, and the AT band of generic Indian 2x14 reeds (never listed).
- Whether any Indian retailer stocks an ORD 324 30-35/35-40 AT reed (it is a DigiKey or Mouser import).
- ESP32 DevKit V1 header row spacing (probably 25.4) and the micro-SD and DS3231 hole positions.
- 12 V pump lead OD; LM2940 module size; the price and dimensions of a generic Gore-style vent at an Indian electronics retailer (only industrial listings and a DigiKey India price were found).
- A 5 m DS18B20 probe at an Indian retailer.
- The 2013 revision of IS 13592 (only the 1992 text was read).
