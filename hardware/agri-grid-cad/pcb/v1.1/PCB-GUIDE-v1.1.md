# AGRI-GRID PCB v1.1 (final for ordering)

This replaces the PCB part of v1.0. The perfboard plan in `../PCB-GUIDE.md` still holds.
What each board carries, part by part, is in `BOARD-CONTENTS.md`.

## Folders

| Folder | Board | Files |
|---|---|---|
| `A/` | Mainboard, ESP32 DevKit version, 95 × 60 mm | KiCad board, Gerber zip, pick-and-place CSV, DRC report, top/bottom renders, assembly drawings, 3D STEP + STL, the board fitted in the enclosure (STEP), 3D render |
| `A12/` | Mainboard, ESP-12F version, 95 × 60 mm | same set |
| `osc16/` | Probe oscillator, 16 × 40 mm (v2.3 cartridge) | same set, no enclosure fit |
| `osc22/` | Probe oscillator, 22 × 68.6 mm (v2.4 cartridge) | same set, no enclosure fit |
| `bom/` | Parts lists for the ESP32 mainboard, the ESP-12F mainboard and the probe board | CSV |
| `scripts/` | The Python that makes all of the above from `design.py` | |

## What the second check found and fixed (v1.0 → v1.1)

1. **5 V regulator socket:** it had 3 holes, but the Pololu D24V5F5 has 4 pins
   (SHDN, VIN, GND, VOUT). It now has 4 holes. The Pololu uses all 4; the Mornsun K7805 goes in holes 2–4.
2. **Track widths:** every track was 0.3 mm. Battery and 5 V tracks are now 0.8 mm, and 3.3 V,
   ground and probe-power tracks are 0.5 mm. Signals stay 0.3 mm.
3. **Silkscreen:** about 10 labels sat on pads or on each other. Labels were moved; the few that
   didn't fit are hidden and shown on the assembly drawing instead.
4. **Power LED:** it draws about 1.5 mA all the time, which matters over weeks on a battery.
   D1 and R26 are now marked optional.
5. **ESP32 DevKit USB:** inside the enclosure the DevKit's USB socket ends up about 4–5 mm from the
   battery holder, so a cable won't fit. Program the DevKit before you push it into its sockets.
6. **USB and battery together:** with USB plugged into the DevKit, the DevKit's diode feeds USB power
   onto the 5 V rail. Unplug the battery while the DevKit is on USB.
7. **K7805 dropout:** the Mornsun K7805 needs about 6.5 V in, so it stops near the bottom of a 2S pack.
   The Pololu D24V5F5 runs lower and is the better choice.

Checked and fine: reverse-battery MOSFET, probe power switches, every pin against the v2.3a
firmware, DS3231 wiring, microSD pinout, ESP32 boot-strap pins, and the no-copper zone under the antenna.

## Design check results

| Board | Unconnected | Clearance / short errors | Remaining warnings |
|---|---|---|---|
| ESP32 mainboard | 0 | 0 | only "footprint not in library table" notes, which come from my build setup and don't affect the Gerbers |
| ESP-12F mainboard | 0 | 0 | same |
| Probe board 16 mm and 22 mm | 0 | 0 | same |

## 3D files

- `*.step` opens in Fusion 360, FreeCAD, Onshape or SolidWorks. `*_in_enclosure.step` is the board on
  its bosses inside the v2.3a enclosure base, with the lid in place.
- Parts are simple boxes at their real outline and height, not detailed models, which is enough for fit
  checks and judge renders. The tallest items: ESP32 DevKit 13.5 mm above the board, the upright ADS1115
  module on the ESP-12F board 26.2 mm.
- Fit check against the enclosure: no part touches the base or the lid on either board. Space left
  above the tallest part to the lid rim: 31.9 mm (ESP32) and 19.2 mm (ESP-12F).

## Ordering

Any fab (JLCPCB, PCBWay and similar). Upload the board's `*_gerbers.zip` as it is.
Settings: 2 layers, FR-4, 1.6 mm, 1 oz copper, HASL, any colour, min track 0.2 mm, min hole 0.3 mm.
If you want the fab to solder the small parts, upload the BOM CSV and the `*_pick_and_place.csv` too.

No board has been built yet, so treat the first one as a test: check the rails at TP1–TP3 with no
modules fitted before you plug anything in.

## Programming the ESP-12F board

1. Connect a 3.3 V USB-serial adapter to J9: GND to GND, its RX to TX, its TX to RX. Never 5 V.
2. Power the board from the battery (the adapter doesn't power it).
3. Hold FLASH, tap RESET, let go of FLASH. Upload.
4. Tap RESET to run. Close JP1 once the firmware uses deep sleep.

The ESP-12F board needs its own firmware port. `BOARD-CONTENTS.md` lists what changes.
