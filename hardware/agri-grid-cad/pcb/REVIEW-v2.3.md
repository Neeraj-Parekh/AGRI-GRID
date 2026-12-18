# Review of the v2.3 "Finals Ready" design (18 Dec 2026)

What I checked: the Track 1, Track 2 and enclosure CAD scripts and STLs, the firmware
(`node_a1_esp32_espnow_sender.ino`, gateway), MASTER_DUAL_TRACK_PLAN.md, the phase summaries
and the verification report. The deck was skipped, as asked.

## Verdict

v2.3 is a good base and the right one to take to the finals, because the firmware, plan and
deck already match it. The system split (ESP-NOW node to a NodeMCU gateway, watchdog, DS3231,
echo divider, glands facing down on a vertical riser) is sound.

Four things will not work as drawn. Each has a small fix.

## 1. Reed ladder spacing (Stream 1B): most of the travel gives no reading

I modelled the float magnet (one 8 x 3 mm N52 at r = 14.5 mm from the rod axis) with magpylib.
Axial field at the reed, against vertical offset dz between magnet and reed:

| dz (mm) | 0 | 7.5 | 10 | 17.5 | 25 |
|---|---|---|---|---|---|
| Bz (mT) | -6.08 | -1.32 | +0.05 | +1.18 | +0.89 |

A typical glass reed (10-25 AT) pulls in at about 1.5-3 mT, so a reed is closed only while
|dz| < 5.5-7.5 mm: about 11-15 mm of every 50 mm. With reeds 5 cm apart:

- for about 70-80% of the float's travel no reed is closed, so the ladder reads open (NaN);
- two reeds 50 mm apart can never close together, so the 2.5 cm "midpoint" levels cannot happen.
  The claim of 15 levels at 2.5 cm is not physical with this magnet and spacing;
- the field flips sign around 10 mm and has a second lobe of about 1.2 mT at 15-20 mm. A sensitive
  reed can close twice per pass.

Fix, pick one:

1. **For the finals (no reprint):** keep 8 reeds at 5 cm and change the firmware to hold the last
   valid level while the ladder reads open. Claim 8 levels at 5 cm resolution, not 15 at 2.5 cm.
2. **Better resolution:** reeds 20-25 mm apart (v2.4 uses 25 mm), so neighbouring reeds overlap
   and at least one is always closed. Needs a new ladder strip and more reeds for the same range.

## 2. Reed ladder decoding: readings shift by up to 2 levels

The divider is 9 x 1k across 3.3 V, each reed through 10k to the wiper on GPIO36, with a 100k
pull-down and 100 nF. Solving the network with the 100k load, the single-reed voltages are:

| reed | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| mV | 331 | 657 | 982 | 1307 | 1634 | 1964 | 2301 | 2645 |

`decodeReedWaterTableCm()` uses unloaded thresholds, so reeds 3-8 decode 2.5-5 cm wrong
(reed 8 comes out as +10 cm instead of +15 cm).

Fix: change the pull-down to **1M** (all 8 then decode correctly with the existing table), or keep
100k and rebuild the table from these loaded voltages. The PCB and perfboard here use 1M.

## 3. Enclosure lid gasket: the lid won't close

Groove 2.5 wide x 2.0 deep, tongue 2.10 wide x 1.6 tall, 2 mm silicone cord.

- gap under the tongue = 0.4 mm, so the cord is squeezed 80% (O-ring practice is 15-30%);
- free groove area after the tongue = 5.0 - 3.36 = 1.64 mm2 against 3.14 mm2 of cord, so the
  groove is about 190% full. The cord has nowhere to go and the lid stands proud.

Fix: tongue **0.5 mm tall** (gap 1.5 mm, 25% squeeze, about 80% fill), or keep the tongue and use
a 1.0 mm cord. Change one number in the enclosure script.

## 4. Module bosses: real modules don't have 4 corner holes

The enclosure puts 4 bosses at inset corners for each module. In practice:

- the ESP32 DevKit V1 (51.8 x 28.2 mm) has no reliable mounting holes;
- a 43 x 21 mm buck module is the LM2596 size, which is non-synchronous and wastes battery at the node's small load;
- the DS3231 ZS-042 has holes at one end only, and its charging circuit will charge a CR2032,
  which is unsafe. Remove its 200 ohm resistor (or the diode) or use an LIR2032.

Fix: mount one carrier board on 4 bosses instead. The PCB here (95 x 60 mm) or the 90 x 70 mm
perfboard carries everything. Hole positions are in PCB-GUIDE.md.

## Smaller points

- **Stream 2 fit:** the cartridge OD (28.70 with 0.15 mm preload) suits only a 28.4 mm conduit ID.
  Indian "32 mm" conduit measures about 26.2-29.0 mm ID. The v2.4 set has 9 sized variants. Port those.
- **Relay pin floats at boot (GPIO27):** an active-LOW relay can click on at reset. The boards add a
  10k pull-up.
- **PCNT inputs float when a probe is off (GPIO34/35 have no internal pull):** the boards add 100k
  pull-downs.
- **GPIO5 (SD CS) is a strapping pin:** keep it high at boot. The boards add a 10k pull-up.
- **Track 1 audit file** still says v2.2 in its header.
- **Opto-relay modules:** many 5 V modules don't switch fully off from a 3.3 V GPIO. Use one that is
  marked for 3.3 V logic, or test it on the bench before the finals.

## What we'll do with v2.3

1. Keep v2.3 as the base design for the finals.
2. Port in: the firmware hold-last + 1M ladder (or the new table), the 0.5 mm tongue, a carrier-board
   mount, and the v2.4 conduit-size variants for the Stream 2 cartridge.
3. Build the node on the perfboard first (perf_top.png / perf_wiring.md), then order the PCB.
