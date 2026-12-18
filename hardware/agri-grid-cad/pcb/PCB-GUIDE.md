# AGRI-GRID electronics: perfboard first, PCB later

> **PCB v1.1 is the version to order.** It is in `v1.1/`, with the ESP32 and ESP-12F mainboards, 3D files and the fixes from the second check. See `v1.1/PCB-GUIDE-v1.1.md`. The PCB notes below are for v1.0.

Two boards, made from one design file (`scripts/design.py`), so the perfboard, the PCB and the
firmware all use the same pins.

| Board | Size | What it carries |
|---|---|---|
| NODE-A1 mainboard | 95 x 60 mm, 2 layers | ESP32 DevKit V1 (socketed), battery input, 5 V regulator, DS3231 RTC, microSD, ultrasonic echo divider, DS18B20 pull-up, reed-ladder input, battery monitor, two probe power switches, relay and expansion headers, screw terminals for every field cable |
| OSC probe board | 16 x 40 mm (v2.3 cartridge) or 22 x 68.6 mm (v2.4 cartridge), 2 layers | 74AC14 Schmitt oscillator + 74VHC4040 divide-by-256 for one soil probe |

The pin map is exactly the v2.3 firmware (`node_a1_esp32_espnow_sender.ino`):
DQ 4, TRIG 16, ECHO 17, REED 36, VBAT 39, PCNT 34/35, probe enable 25/26 (LOW = on), RELAY 27
(active LOW), SD CS 5, SCK 18, MISO 19, MOSI 23, SDA 21, SCL 22. Two spare ADC pins (32, 33)
go to the expansion header.

## Step 1: build it on perfboard

Files: `perfboard/perf_top.png` (parts side), `perfboard/perf_bottom.png` (wiring side, mirrored),
`perfboard/perf_wiring.md` (102 wire links, grouped by net), `perfboard/BOM_perfboard.csv`.

- Board: 90 x 70 mm perfboard (35 x 27 holes, 2.54 mm). Holes are numbered (col, row), row 0 at the top.
- All parts are through-hole. The SMD-only parts of the PCB have through-hole stand-ins:
  - probe switches: BC557B PNP + 1k base resistor + 10k base pull-up (GPIO LOW = probe on, same as the PCB);
  - reverse-polarity protection: 1N5819 Schottky (0.3 V drop; the PCB uses a MOSFET with almost no drop);
  - DS3231 and microSD: plug-in modules on Dupont leads to headers H1 and H2, screwed to the enclosure.
    The ZS-042 RTC module already has I2C pull-ups. **Remove its charging resistor (200 ohm) or diode if you
    fit a CR2032.** The common microSD module takes 5 V on VCC, so H2 carries +5V.
- Wire the power nets first (GND, +3V3, +5V), then check with a meter before the DevKit goes in:
  1. no short between BAT_IN, +5V, +3V3 and GND;
  2. battery in, 5 V at U3 pin 3 (col 8, row 17), then plug in the DevKit and check 3.3 V on XB pin 15.
- Keep the area marked KEEP CLEAR (under the DevKit's antenna) free of parts and wires.
- The resistors under the DevKit lie flat; the female headers lift the DevKit about 8.5 mm above them.

Probe oscillator on perfboard: use DIP parts on a small strip of stripboard right at the electrodes
(not in the box; cable capacitance would swamp the soil signal):
74HC14 pin 1 = SENSE electrode, 4.7k from pin 2 to pin 1, pin 2 to pin 3, pin 4 through 47 ohm to
74HC4040 pin 10 (CP); 74HC4040 pin 11 (MR) to GND, pin 13 (divide by 256) through 1k to OUT;
pin 14 (74HC14) and pin 16 (74HC4040) to VIN through 10 ohm with 1 uF + 100 nF; pins 7 and 8 to GND;
unused 74HC14 inputs 5, 9, 11, 13 to GND. With 74HC parts use R_f = 4.7k (2.2k is for 74AC/74VHC).

## Step 2: order the PCB when you have the money

Files per board in `pcb/`: KiCad board file, Gerber zip, BOM CSV, top and bottom renders, DRC report.

Order settings (any fab, e.g. JLCPCB or PCBWay): 2 layers, FR-4, 1.6 mm, 1 oz copper, HASL,
any mask colour, min track 0.2 mm (the design uses 0.3 mm), min hole 0.3 mm. Upload the
`*_gerbers.zip` as it is; it holds the copper, mask, silk, paste, outline and drill files.

Parts are 0805 resistors and capacitors, SOT-23 MOSFETs, SOIC chips: hand-solderable with a fine
tip and flux. The fab can also assemble them from the BOM if you prefer.

### Mainboard notes

- 5 V regulator socket U3 (SIP-3, pin 1 VIN, 2 GND, 3 VOUT): Mornsun K7805-1000R3. A Pololu
  D24V5F5 also works, but it has 4 pins (SHDN, VIN, GND, VOUT): check its silkscreen and leave
  SHDN unconnected.
- Reverse-polarity MOSFET Q1 (AO3401A): battery on the drain, gate to GND through 100k.
- RTC: DS3231SN on board with a CR2032 holder on the back. No charging circuit, so a CR2032 is safe.
- Antenna: no copper on either layer under the DevKit's antenna end (marked on the silk).
- Mounting: 4 x M3 holes at (3.5, 3.5), (91.5, 3.5), (4.0, 40.3) and (88.5, 56.5) mm from the top-left
  corner. Print 4 bosses at these positions in place of the per-module bosses (see REVIEW-v2.3.md, item 4).
  Terminal blocks face the bottom edge, which should face the glands.

### Probe board notes

- Six pads: VIN, OUT, GND at the cable end; SENSE (active band), GND, GND (guard bands) at the
  electrode end.
- The top-side ground pour is kept about 1 mm away from the SENSE trace, so less fixed capacitance
  sits on the oscillator node.
- Expected output: about 43-63 kHz into the ESP32 counter with 74AC14 + 74VHC4040 and R_f 2.2k.
  Calibrate dry and wet soil as before; the board's own capacitance is part of the calibration.

## Firmware changes that go with these boards

1. Reed ladder: with the 1M pull-down the existing threshold table decodes all 8 reeds correctly.
   Add "hold last valid level" while the ladder reads open (see REVIEW-v2.3.md, item 1).
2. Nothing else changes: the pull-ups on RELAY and SD CS and the pull-downs on the counter inputs only
   fix the boot and idle states.

## Regenerating

`scripts/` holds everything: `design.py` (parts, nets, positions), `build_pcb.py` (KiCad board +
Freerouting + ground pours + DRC), `fab.py` (Gerbers, drill, renders), `schematic.py`,
`perfboard.py`, `bom.py`. KiCad 7 and Freerouting 1.9 are needed for the PCB step.
