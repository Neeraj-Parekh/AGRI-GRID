# AGRI-GRID v2.3a: review fixes applied to your v2.3 "Finals Ready" pack

19 Dec 2026. Your original v2.3 files are unchanged. Everything here is a copy with the
fixes from REVIEW-v2.3.md applied, rebuilt and checked. `diffs/` shows every changed line.

## 1. Reed water-table track (firmware): honest 8 levels, hold between reeds

**Problem.** The Ø8×3 mm N52 float magnet closes a reed only when it is within about 6 mm
of it. With reeds 5 cm apart, the ladder reads "open" (≈0 V) for roughly 70–80% of the
float's travel, and two reeds can never be closed together, so the 2.5 cm midpoints
never happen. v2.3 reported NAN for most of the travel.

**Fix (sender and logger).**
- `decodeReedWithHold()` keeps the last good reed level while the ladder reads open
  (below `REED_OPEN_MV` = 150 mV). A reading that is neither a level nor open (a fault,
  for example a broken ladder wire) still gives NAN.
- Sender: payload flag bit 3 (0x08) = "reed level held". Bit 1 stays set while held, so the
  relay fallback and the gateway keep working unchanged. The gateway comment documents bit 3.
- Matching uses the 8 single-reed levels only (`REED_USE_MIDPOINTS = false`). Turn it on
  only if you ever move the reeds to about 25 mm spacing.
- Comments now claim what the hardware does: 8 reed positions, −20 to +15 cm, 5 cm apart.

**For the judges:** "8 discrete positions at 5 cm; between positions the node holds the last
confirmed level and flags it; the ultrasonic channel gives the continuous reading."

## 2. Reed ladder loading (firmware): table computed from the real pull-down

**Problem.** The 100 kΩ pull-down on GPIO36 loads the ladder (each tap has 10 kΩ + up to
2.2 kΩ behind it). With the fixed ideal table, reeds 3–8 decoded 2.5–5 cm low.

**Fix.** `computeReedLevels()` runs at boot and builds the table from the actual network
(Thevenin model of each tap). Set one constant to the resistor you fitted:

```
static constexpr float REED_PULLDOWN_OHMS = 1000000.0f;   // 1M: AGRI-GRID PCB and perfboard
// static constexpr float REED_PULLDOWN_OHMS = 100000.0f; // 100k: original v2.3 wiring
```

Checked on the host (g++, the same decode code): all 8 reeds decode to the right level
with ±80 mV of ADC error, for both 100k and 1M.

| Reed | ideal mV | with 1M | with 100k |
|---|---|---|---|
| 1 (−20 cm) | 366.7 | 362.7 | 330.7 |
| 4 (−5 cm) | 1466.7 | 1449.0 | 1306.9 |
| 8 (+15 cm) | 2933.3 | 2901.7 | 2645.3 |

**Not done here:** compiling for the ESP32. The Arduino download site is blocked from my
workspace, so compile once in the Arduino IDE (ESP32 core) before flashing. The changes use
only plain C (`float`, `fabsf`, `isnan`), so no new libraries are needed.

## 3. Lid seal (enclosure): tongue 1.60 → 0.50 mm

**Problem.** A 2.0 mm silicone cord in the 2.0 mm deep groove fills it to the rim face. The
1.60 mm tongue would squeeze it by 80%, so the lid would not close on the screws.

**Fix.** `TONGUE_H = 0.50` → 0.5 mm squeeze = 25%, the usual range (15–35%) for a static
face seal. The script now asserts the squeeze is in range and that the tongue bottom sits
0.50 mm below the rim. Use Ø2.0 mm silicone cord, joined with a dab of silicone sealant.

## 4. Internal mounting (enclosure): one carrier board instead of five module boss sets

**Problem.** v2.3 put four corner bosses under the ESP32 DevKit, buck, RTC and microSD
modules. The real modules don't have four corner holes (the DevKit has none), so most of
those bosses would never take a screw.

**Fix.**
- One 95 × 60 mm carrier board on four 8 mm M3 bosses at the board's own holes. This is the
  AGRI-GRID Node A1 mainboard from `pcb/` (ESP32 in sockets, RTC, microSD, 5 V regulator and
  terminals on board), or your perfboard cut to 95 × 60 with holes drilled at the same places.
- The screw terminals face the −Y wall, where the cable glands are.
- The 2S2P 18650 holder now runs lengthwise along the left wall (42 × 76 mm, 4 × 6 mm bosses,
  4 mm in from each corner). **Check your holder's holes** before printing. If they differ,
  change `BATT_INSET` (or the hole list) at the top of the script and rerun it.
- `enclosure/enclosure_base_v23a_layout.png` shows the layout.

Carrier boss positions (enclosure coordinates, mm): (−21, 26.5), (67, 26.5), (−20.5, −10.3),
(64, −26.5). Board top sits at Z = 12.6 mm, so the DevKit in sockets is about 38 mm tall, well
under the 58 mm base.

## 5. Stream 2 cartridge: all nine 32 mm conduit sizes, plus a coupon to pick one

**Problem.** The cartridge was sized for one conduit ID (28.4 mm). Indian 32 mm conduit runs
from about 26.2 to 29.0 mm inside, depending on make and class.

**Fix.**
- `AGRI_CONDUIT_ID=27.4 python3 track2_modular_vwc_cartridge.py` builds one size, and
  `--all-sizes` builds all nine into `track2/by_conduit_ID/ID_26.2 … ID_29.0`.
- `track2/stl_print/00_conduit_id_coupon_print.stl` is a stepped plug (29.0 at the base down to
  26.2 at the tip, 0.4 mm steps, 6 mm each). Each step has tick marks (1 tick = 26.2 …
  8 ticks = 29.0). Push it into a clean cut end of your pipe: the widest step that goes fully
  in by hand is your ID. Then print the matching `ID_xx.x` folder. If you have 28.4 mm pipe,
  the ID_28.4 set is the same as your v2.3 parts.
- The nose plug is now checked against its exact solid volume at every size (the old fixed
  20.6 cm³ check only worked for 28.4 mm).
- The thinnest cartridge wall is 3.25 mm (26.2 mm ID); the script refuses anything under 3 mm.

## 6. Track 1

The geometry is unchanged. Only the labels changed (the script still said v2.2 inside a v2.3
pack), plus a header note on the reed spacing. Float buoyancy margin is still 47.99%.

## Checks run

- All three scripts rebuilt in CadQuery 2.8: 54 STL files, every one watertight with
  consistent normals, 0 non-manifold edges, all fit the Bambu A1, 0 mm³ clash in all 11
  assemblies (Track 1, enclosure, and Track 2 at each of the 9 sizes).
- Enclosure: 150 × 110 × 70 mm outside, as before. Total PETG is about 510 g (v2.3: 514 g).
- Firmware decode tested on the host for both pull-down values, plus the hold and fault cases.

## Scripts and output folders

Every script still writes to your `/home/mitaoe/agri-grid-dual-track/...` folders by default.
Set `AGRI_TRACK1_OUT`, `AGRI_TRACK2_OUT` or `AGRI_ENCLOSURE_OUT` to write somewhere else.

## Print check, 19 Dec 2026 (two more fixes)

Every part was sliced in PrusaSlicer with the A1 PETG profile (0.2 mm layers, 4 walls,
5 top/bottom layers, 25% gyroid, no supports). Two parts came out unprintable and are fixed:

1. **Perf segment (Track 1):** the 10 mm male spigot on top sat inside the 52 mm bore with a
   0.25 mm gap, so it was a separate ring floating in mid-air over the bore. This was already in
   v2.3. A 45° inward shoulder (2.25 mm wide) now joins it to the wall. It prints without supports,
   the spigot size and fit are unchanged, and the top of the bore narrows to 47.5 mm, still clear
   of the 42 mm float.
2. **Pole bracket (enclosure):** it was exported standing 104 mm tall on a 667 mm² foot, with
   floating bridges. It now prints flat, front face on the bed (144 × 104 × 24 mm). The strap
   tunnels become 14 mm bridges, which PETG handles.

After the fixes no part has a slicer stability warning except these, which are fine as they are:
- **Flex cartridge** (27 mm wide, 108 mm tall): add a 5 mm brim.
- **Nose plug:** the 32 mm shoulder steps out 2.5 mm over the spigot; it prints as a short ledge.
- **Float:** the sealed cavity's top is a 6.3 mm bridge, as designed.

One full set (one of each part, conduit size 27.4, plus the coupon) is 14 parts, about 811 g of
PETG and about 41 hours in PrusaSlicer's estimate. Bambu Studio on the A1 is usually faster.

Suggested order: the conduit coupon first (find your size), then one flex cartridge for that size,
then the enclosure lid (short print, checks the seal tongue), then the rest.
