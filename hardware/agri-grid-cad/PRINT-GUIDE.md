# AGRI-GRID P1 dual-track: print and assembly guide

This is CAD version v2.4, made on 12 Dec 2026 for the Bambu Lab A1 printer (256 mm bed, 0.4 mm nozzle) and PETG HF 1.75 mm filament.

Every STL file is already turned the way it should sit on the bed, so load it and slice it without rotating it.

v2.4 makes the printed parts fit the real hardware you are buying:

- The two Stream 2 oscillator boards now sit on 22 mm perfboard strips that slide into slots inside each C-ring cartridge, right behind their copper bands. The board, both IC adapters, the parts, the solder tails and the 6-core cable are modelled inside the probe, and nothing touches.
- Two new top spacers (S2-06) fill the probe from the boards up into the cap, so the stack can lift at most 4 mm and the boards can't slide out of their cartridges.
- The electronics box hangs on a post (new E-04 bracket) with its 8 cable glands facing down, so rain runs off them. Every gland has an engraved name, and section 8 gives the cable for each one and its length.
- Every part carries an engraved part number, and the lid carries a nameplate, so the set looks like one finished instrument.
- `docs/SYSTEM-STORY.md` explains how the ground node and the Sentinel-1 SAR work fit together for the judges. `docs/OSCILLATOR-BOARD.md` is the wiring and build sheet for the probe boards. `research/part-dimensions.md` has the measured sizes of every bought part, with sources.

Two independent reviews checked v2.4. The first found 1 blocker, 12 should-fix and 12 small problems in the CAD and docs. The second checked this guide line by line against the CAD and found no blockers and 15 should-fix items, mostly in the probe build order and a few claims that were stronger than the evidence. All of them are fixed and rechecked (section 0).

## 0. What changed in v2.4, and what the review found

### New in v2.4

| Part or file | What it does |
|---|---|
| Oscillator strip slots in `S2_01` | Two 2.0 mm slots, 22.4 mm apart, hold a 22 × 68.6 mm strip of 1.6 mm perfboard. The strip carries the 74AC14 on a SOP14 adapter and the 74HC4040 (or 74VHC4040) on a SOP16 adapter. Closest approach inside the cartridge: solder tails 0.67 mm, adapters 0.78 mm, low parts 0.69 mm |
| `S2_06_spacer_C1_109.0mm`, `S2_06_spacer_C2_top_109.0mm` | Fill the conduit from cartridge CH1 up into the cap. C2 stands 3 mm above the conduit end and stops 4 mm under the gland lock nut. C2 has a 12 mm groove where the cap screw tip lands, and a 1.5 mm chamfer that marks its top end |
| `S2_04_top_cap_pg7` | Fixed 29.8 mm chamber, so it takes C2 on every conduit size. Flat 8 mm spot face for the screw's sealing washer |
| `E_04_post_bracket` | Bolts to the box's 4 floor ears with M5 bolts and captive nuts, sits on a 25 to 50 mm post in two 90° V-blocks, and straps on through two 14 × 3 mm tunnels |
| Gland labels on `E_01` | 1A-US, 1A-TA, 1A-TW, 1B-RD (top row) and S2-CR, PUMP, DC-IN, VENT (bottom row), 5 mm letters, 0.8 mm deep, readable when the box hangs glands-down |
| Lid and tray text | Lid nameplate "AGRI-GRID / DUAL-TRACK GROUND-TRUTH NODE / WATER TABLE + SOIL MOISTURE / NODE 01 / GLANDS DOWN". Each tray pocket is named after its module |
| `renders/carrier_sections.png` | 4 slices through a cartridge with the strip, adapters and cable in place |
| `renders/field_layout.png` | Plan and side view of one node in the field, with every cable run measured |
| `renders/labels_check.png` | Lid, gland wall and tray text as printed. The gland wall is shown as printed: turn the picture 180° to see it as it hangs |

### What the first independent review found (all fixed)

| # | Problem | Fix |
|---|---|---|
| 1 | **Blocker.** On conduit 28.2 mm or more inside, which includes the light-gauge conduit you're most likely to buy, spacer C2 hit the inside of the probe cap | The cap chamber is now a fixed 29.8 mm. Every conduit size rebuilt: no clash, 0.55 to 1.95 mm of side gap |
| 2 | The cap screw sits above the O-ring, so its hole could let water in | Flat spot face, M3 × 6 with a sealing washer and silicone on the thread (section 8) |
| 3 | The groove in C2 had a flat roof that would sag | 45° roof, prints without support |
| 4 | The cap screw tip could miss C2's groove if the conduit was cut a little long or short | Groove 7 → 12 mm, C2 top 6 → 3 mm above the conduit, cut length 450 ±2 mm |
| 5 | 1.8 mm strip slots would grip a 1.6 mm board too hard once PETG shrinks | Slots 2.0 mm |
| 6 | Some PG7 lock nuts are 19 mm across flats and didn't fit the 20 mm recess | Recess 23 mm |
| 7 | Gland labels were too small and upside down when hung | 5 mm letters, 0.8 mm deep, turned the right way |
| 8 | 5.2 mm ear holes print at about 5.0 mm, too tight for M5 | 5.5 mm |
| 9 | JSN-SR04T board pocket too short for some boards | 42 × 29 mm |
| 10 | Lower copper band wired to ground, upper to the oscillator | Lower band to the oscillator input (pin 1), upper band to ground, so the reading favours the deeper soil (wiring sheet) |
| 11 | Docs overstated some figures (band pairs, dry-soil range, sensing volume) | `docs/SYSTEM-STORY.md` corrected |
| 12 | Cap gland hole tight for some PG7 threads; C spacers had a wire slot they don't need; tray text too shallow | Cap hole 12.9 mm, no slot on C1 and C2, tray text 0.6 mm deep |

### What the second independent review found (all fixed)

| # | Problem | Fix |
|---|---|---|
| 1 | The probe build order never put on the gland's lock nut, and the cap went on the cable the wrong way round | Gland and nut go on the cap first, then the cable goes in through the gland (section 8) |
| 2 | Sealing the nose hole while the cap was still off would let the stack slide out, and runny epoxy would reach CH2 | The nose is sealed last, nose-up, with putty epoxy |
| 3 | The collar can't pass the cap, and its screw wasn't on the list | Collar goes on from the nose end; M3 × 16 self-tapping screw added |
| 4 | Each band had one tuck slit, so the second tape end had to cross the bare land and close the ring | CAD change: a tuck slit at both edges of every land |
| 5 | The guide and the wiring sheet gave different build orders | One order in both, with the cap pilot drilled first and the jacket stripped before soldering |
| 6 | "1.4 mm play" was the strip in its cartridge, not the stack | Both numbers given: strip 1.4 mm, stack 4 mm |
| 7 | The cap screw's gap to C2 was measured from the wrong radius | CAD check corrected (section 8 gives the true gap) |
| 8 | Wrong bridge size, insert hole depth and practice part in sections 3 and 7 | Corrected |
| 9 | Gland order was listed right to left | Corrected, and the label picture's orientation is explained |
| 10 | Stream 1B lacked the tube length, reed positions, resistor values, cable and install depth, and at the old depth the float couldn't reach −15 cm | All given (section 8); the well now sits 1 cm deeper so the float reaches −15.0 cm |
| 11 | The 8 conduit-size sets were said to be in `audit.json` but weren't, and the coupon's 26.2 mm ring had no folder | A 26.2 set was added, and every set's check is now in `audit.json` |
| 12 | O-ring squeeze and fill were quoted for a groove that prints undersize | Figures restated for the groove as designed (section 10) |
| 13 | Some science claims were stronger than the evidence: the cartridge gap, the plastic's effect, the float resolution, the satellite pixel size and the probe's reach | Reworded in sections 2, 8 and 10 |
| 14 | Small things: 7 glands plus a vent (not 8 glands), a missing nameplate line, the 1A pipe too short for the water probe, gland nuts modelled at 15 mm, missing zip ties and battery strap | All corrected |

The first review's full notes are in `docs/REVIEW-v2.4.md`. The v2.2 → v2.3 recheck is in section 13.

## 1. What is in this folder

| Folder | What it holds |
|---|---|
| `stl/` | 20 print-ready parts, already turned for printing |
| `stl/S2_by_conduit_ID/ID_xx.x/` | Stream 2 cartridge, spacers A, B, C1, C2 and nose plug for other conduit inner diameters (26.2 to 29.0 mm), each with its own `variant_check.json` |
| `step/` | The same parts as STEP files for editing in any CAD program, plus 4 assemblies (`ASSY_*.step`) |
| `renders/` | Part sheet, assembly cross-sections, cartridge close-ups, the board carrier slices, the field layout and the label check |
| `docs/` | `SYSTEM-STORY.md` (ground node + SAR story), `OSCILLATOR-BOARD.md` (probe board wiring and build order), `REVIEW-v2.4.md` (the independent review) |
| `research/` | `part-dimensions.md`: measured sizes of every bought part, with sources |
| `scripts/` | The scripts listed below |
| `audit.json` | Every check result: watertight, single body, fits the A1, clashes, inside gaps, fits, walls, seals, slicer grams, times and warnings |

What's in `scripts/`:

- `agri_grid_cad.py` makes every part and the 4 assembly checks.
- `run_all.sh` runs everything below in order.
- `slice_check.py` slices every part and records grams, times and warnings. `a1_petg.ini` is the slicer profile.
- `carrier_section.py`, `field_layout.py`, `label_check.py`, `section_plots.py` and `render_sheet.py` make the pictures.
- `merge_variants.py` copies each conduit-size check into `audit.json`.
- `reed_field_check.py` is the magnet and reed simulation.
- `parse_mod.py` reads KiCad footprints.

**Checks that passed on every part (v2.4 run):**

- Each part is a closed, watertight mesh and one solid body, including all 9 conduit-size sets (`conduit_variants` in `audit.json`).
- Each part fits the A1.
- PrusaSlicer gives no warnings with the A1 + PETG profile.
- No part clashes with another in any of the four assemblies:
  - the well with the float at both ends of its travel;
  - the 110 mm cap on a pipe at its largest size, with the transducer and both probes;
  - the Stream 2 probe stack, now with both oscillator strips, their IC adapters, solder tails, the 6-core cable, the gland lock nut and the cap screw inside it;
  - the enclosure with every module envelope, tray screw head and gland nut, hung on a 32 mm post with the E-04 bracket and its M5 bolts.

To rebuild everything (Python, with `pip install cadquery trimesh networkx scipy magpylib matplotlib`; PrusaSlicer for the slicing step):

```
./scripts/run_all.sh
```

## 2. Do these two test prints first (about 1.5 h, 28 g)

1. **`05b_110_socket_fit_ring`** is an 8 mm slice of the 110 mm cap's socket. Push it onto your actual 110 mm pipe. It should slide on by hand with a little friction.
   - If it's too tight, raise `CAP110_SOCK_D` in the script by 0.2 and rebuild.
   - If it's too loose, that's fine: the two M3 self-tapping screws still hold the cap.
2. **`S2_00_conduit_fit_coupon`** is a stepped plug with 8 rings. From the bottom up, the rings are 29.0, 28.6, 28.2, 27.8, 27.4, 27.0, 26.6 and 26.2 mm across.
   - Push it into your 32 mm conduit. The biggest ring that goes in snugly tells you the conduit's inner diameter.
   - Then print the Stream 2 parts from `stl/S2_by_conduit_ID/ID_<that number>/`.
   - The parts in plain `stl/` are for a 28.0 mm inner diameter. Each folder holds the cartridge, spacers A, B, C1 and C2, and the nose plug; the top cap is the same for every size.

Why this matters: Indian 32 mm conduit (IS 9537-3) has a minimum inner diameter of 28.6 mm (light), 27.8 mm (medium) or 26.6 mm (heavy), according to Finolex's catalogue. The cartridge is made 0.3 mm smaller than the conduit's inside, so with the coupon's 0.4 mm steps it ends up 0.15 to 0.35 mm inside the wall on each side. Much more than that and the copper bands sit in an air gap, which weakens the reading.

To make parts for another inner diameter:

```
AGRI_CONDUIT_ID=27.6 AGRI_S2_VARIANT_ONLY=1 python3 scripts/agri_grid_cad.py
```

## 3. Filament and printer settings

| Setting | Value | Why |
|---|---|---|
| Filament profile | Bambu PETG HF (or Generic PETG) | |
| Nozzle | 245 °C | Bambu wiki for PETG HF |
| Bed | 70 °C | Bambu wiki for PETG HF |
| Plate | Textured PEI, no glue | On smooth PEI, use glue stick as a release layer: PETG can tear a smooth sheet |
| Drying | About 65 °C for 6 to 8 h, or keep the roll boxed with silica gel | Wet PETG strings and leaves porous walls |
| Layer height | 0.20 mm, first layer 0.20 mm | The magnet pause layer depends on this |
| Wall loops | 4 on every part, float included | 4 walls is where Prusa's watertight tests start |
| Top and bottom shells | 5 layers | |
| Infill | 25% gyroid (15% for the float) | |
| Supports | Off for every part | Checked in PrusaSlicer: no warnings. The largest flat bridges are the two 14 mm strap tunnels in E-04; the next is the 8.5 mm roof over the float's magnet pockets |
| Brim | Only if the nose plug, cartridges or the 109 mm C spacers come loose (they're tall and thin) | |
| Seam | Aligned, on the back | |

The A1 is an open printer, so keep it out of drafts (fans, open windows) during the enclosure base. It's a 14-hour print and the part most likely to warp.

## 4. Part list, filament and time

These figures come from PrusaSlicer 2.7.2 with the profile in `scripts/a1_petg.ini`: 4 walls, 5 top and bottom layers, 25% gyroid, PETG at 1.27 g/cm³. Times are PrusaSlicer's estimate at moderate speeds. Bambu Studio on the A1 will usually show shorter times.

**Total: 1,272 g of filament and about 63 h of printing**, counting 2 well segments and 2 cartridges. Buy 2 rolls, plus a third if you want room for reprints.

| # | File | Qty | g each | Time each | Print notes |
|---|---|---|---|---|---|
| 1 | `01_perf_segment_120mm` | 2 | 100.1 | 5 h 23 | Standing up, spigot on top |
| 2 | `02_bottom_silt_sump_cap` | 1 | 47.6 | 2 h 19 | Flat base down |
| 3 | `03_mag_float_anti_jam` | 1 | 17.9 | 55 min | 15% infill. **Pause for the magnets** (section 5) |
| 4 | `04_reed_top_cap_60mm` | 1 | 35.2 | 1 h 46 | Already flipped, roof on the bed |
| 5 | `05_smartwt_110mm_ultrasonic_cap` | 1 | 113.0 | 6 h 00 | Already flipped, roof on the bed |
| 5b | `05b_110_socket_fit_ring` | 1 | 13.5 | 32 min | Fit test |
| 6 | `06_reed_ladder_jig` | 1 | 4.0 | 15 min | Flat strip, 8 reed slots at a 25 mm pitch |
| S2-00 | `S2_00_conduit_fit_coupon` | 1 | 14.6 | 49 min | Fit test |
| S2-01 | `S2_01_cring_cartridge` | 2 | 25.8 | 1 h 15 | Standing up. Use the folder that matches your conduit |
| S2-02 | `S2_02_spacer_A_30mm` | 1 | 11.2 | 25 min | Standing up |
| S2-02 | `S2_02_spacer_B_45mm` | 1 | 16.8 | 36 min | Standing up |
| S2-03 | `S2_03_nose_plug` | 1 | 17.9 | 1 h 21 | Flat tip down |
| S2-04 | `S2_04_top_cap_pg7` | 1 | 18.9 | 43 min | Already flipped, roof on the bed |
| S2-05 | `S2_05_surface_collar_120` | 1 | 45.5 | 2 h 08 | Disc down |
| S2-06 | `S2_06_spacer_C1_109.0mm` | 1 | 36.8 | 1 h 41 | Standing up. Add a brim if it wobbles (109 mm tall) |
| S2-06 | `S2_06_spacer_C2_top_109.0mm` | 1 | 35.0 | 1 h 34 | Standing up, 1.5 mm chamfer on top. Brim as for C1 |
| E-01 | `E_01_enclosure_base` | 1 | 296.7 | 14 h 09 | Open side up, 229 × 171 mm on the bed |
| E-02 | `E_02_enclosure_lid` | 1 | 100.6 | 4 h 24 | Plate down, text on top |
| E-03 | `E_03_component_tray` | 1 | 97.7 | 4 h 25 | Plate down |
| E-04 | `E_04_post_bracket` | 1 | 97.2 | 5 h 29 | Flat back down. The two strap tunnels are 14 mm bridges, no support needed |

The print order that loses the least if something fails:

1. The two fit tests (05b and S2-00).
2. The Stream 2 parts from the folder that matches your conduit.
3. Stream 1.
4. The enclosure and bracket last.

Start the 14-hour base with a fresh, dry roll that has at least 320 g left on it.

## 5. The float: pausing to drop in the magnets

The float has two hidden pockets, 8.5 mm across and 3.4 mm deep, for two 8 × 3 mm N52 magnets. The pockets run from 13.0 to 16.4 mm above the bed.

1. In Bambu Studio, slice, then open **Preview**.
2. On the layer slider, right-click **+**, choose **Jump to Layer** and enter **83**. The slider shows 16.60 mm.
3. Right-click **+** again and choose **Add Pause**. Bambu Studio pauses *before* that layer prints, so layer 82 (top at 16.40 mm, the last open layer) finishes first.
4. At the pause, put a small drop of epoxy in each pocket and press a magnet in with plastic tweezers. **Both magnets must have the same pole facing up.** Section 10 shows why: with opposite poles, the field on the rod's axis cancels and no reed closes. Mark the poles first by stacking the magnets.
5. The magnet tops sit at 16.0 mm and the nozzle comes back at 16.4 mm. Check that both are below the rim, then resume.

The A1's plate is spring steel, so keep the magnets in a plastic cup away from the bed and the tool head.

After the print, coat the float's **outside only** with a thin layer of epoxy, so water can't creep into the infill. Keep the bore clean, since it has only 0.7 mm of play on the rod.

**Weigh the float.** Here's what the numbers mean:

- The slicer's 17.9 g plus two magnets (1.1 g each) comes to 20.1 g. The float then sits 18 mm deep out of 30 mm.
- It sinks above 33.2 g.
- **Anything up to about 27 g is fine.** That leaves about 6 g of lift to push past friction on the rod.

## 6. Making the wet parts watertight

PETG itself takes up very little water: 0.13% in 24 h, per Eastman's Eastar 6763 data sheet. The leaks in printed parts come through gaps between layers and walls, and Prusa's watertight tests show water gets in at seams.

For every part that sits in water or wet soil:

- Print with 4 or more walls (already in the settings).
- Brush a thin coat of two-part epoxy on the outside. Wear gloves and keep a window open.
- Use the O-ring or gasket with silicone grease.

Parts that need this: the float, the Stream 2 nose plug, the cartridge end faces, the Stream 2 top cap and the outside of the enclosure.

For glue, use two-part epoxy. In Hackaday's 2025 comparison on PETG, the PETG broke before the epoxy joint did, while some superglues weakened PETG.

## 7. Heat-set inserts (enclosure)

You need 10 M3 brass heat-set inserts, 5.7 mm long and 4.6 mm across:

- 6 go in the base's top lugs, and the lid screws into these.
- 4 go in the tray bosses on the floor.

The holes are 4.0 mm across, per QIDI's guide (4.0 mm hole, depth about insert length + 1 mm). The 6 lid lugs are 7.0 mm deep and 10 mm across, which leaves 2.7 mm of plastic round the insert. The 4 tray bosses are 6.0 mm deep in a 9 mm boss, which still takes the 5.7 mm insert.

1. Set the soldering iron to 255 to 265 °C, with a conical or insert tip.
2. Set the insert straight on the hole and heat it for 2 to 3 s. Let it sink with light pressure, and don't force it.
3. Stop when it's flush, press it flat with a piece of metal and let it cool.

If you haven't done this before, practise first on a scrap print or a failed part with a 4.0 mm hole drilled in it.

## 8. Assembly

### Stream 1B: 60 mm float well

Parts:

- printed: 02 sump, 2 × 01 segments, 03 float, 04 top cap, 06 reed jig;
- bought: a 12.0 mm OD tube with about 8 mm ID (PVC or acrylic), 8 reed switches (see section 10 for which), 8 resistors (values below), and 2-core shielded cable.

**The ladder.** Each reed sits in series with its own resistor between the signal wire and ground, so only 2 cores are needed (the shield goes to ground at the box). In the box, a 10 kΩ pull-up runs from 3.3 V to the signal wire and GPIO 36. From the bottom reed (1) to the top reed (8) the resistors are 1.2 k, 2.7 k, 5.1 k, 8.2 k, 12 k, 20 k, 36 k and 82 kΩ, which give evenly spaced voltages of about 0.4, 0.7, 1.1, 1.5, 1.8, 2.2, 2.6 and 2.9 V. With no reed closed the pin reads 3.3 V, and the firmware keeps the last level. These values are my choice: if the plan's firmware already expects a different ladder, use the plan's.

1. **Test one reed first.** Hold one reed against the tube, slide the finished float past it along a ruler, and note where it closes. Section 10 explains what you want to see.
2. Cut the tube to **279 mm**. Lay the 8 reeds in the 06 jig (25 mm pitch, first reed 15 mm from the jig's end) and solder the ladder. Slide it into the tube so **reed 1's centre is 40 mm above the tube's lower end** (put a 25 mm spacer under the jig). The float's magnets never come lower than about 40 mm, so reed 1 closes while the float rests on the sump, which is the "irrigate now" state, and reed 8 sits at 215 mm. Seal both tube ends with epoxy.
3. Epoxy the tube into the sump's 12.35 mm centre socket.
4. Slide the float onto the tube. It works either way up: the magnet pockets sit near its middle.
5. Stack the two segments on the sump: each spigot goes into the next bore with 0.25 mm of play per side. To lock them, add a bead of silicone or 2 short self-tapping screws.
6. Push on the top cap. The tube runs through its 12.35 mm bore.
7. Check the travel: turn the stack upside down, and the float should slide its full 197 mm freely.
8. **Install depth.** Set the well so the top of the 04 cap stands **9 cm above the soil**. The float then reads water from −15.0 cm (resting on the sump, reed 1) up to +4.7 cm, in 2.5 cm steps, which covers the plan's AWD range of −15 to +5 cm.

### Stream 1A: 110 mm ultrasonic cap

1. Push the JSN-SR04T head into the 23 mm bore from the top until its 25 mm front ring sits on the seat, then add a bead of neutral-cure silicone around it.
   - The 23 mm bore matches the maker's mounting hole size.
   - A printed JSN-SR04T mount on GitHub that has been in service for 3 years uses a 22.4 mm bore.
   - So if the head feels loose, a turn of electrical tape around it takes up the gap.
2. Push the two DS18B20 probes through their 6.6 mm holes, which sit 44 mm from the centre.
   - The air probe stays short.
   - Run the water probe's cable straight down **and clip it flat to the pipe wall** with a cable tie or a dab of silicone. A cable hanging in the middle of the pipe gives false echoes.
3. Push the cap onto the pipe until the pipe rim sits on the inner ledge. The transducer face then sits 2 mm below the rim.
4. Drill two 2.5 mm pilot holes through the cap's 2.8 mm side holes and fix the cap with 2 × M3 × 10 self-tapping screws.
5. Keep the 4 side vents open, so the pipe can't build up pressure.

**Pipe length and height.** These follow from section 10:

- The transducer face must be **at least 30 cm above the highest water level** you want to read.
- AWD in the plan runs from +5 cm to −15 cm, so the pipe top must stand **at least 35 cm above the soil**. The field layout uses 37 cm.
- The water probe has to reach 10 cm below the lowest water, to −25 cm, so the pipe needs to go below that. Cut it to about **70 cm**: 37 cm above the soil and 33 cm below.
- Do the plan's Day-1 echo test before planting the pipe in the field.

### Stream 2: C-ring probe

The oscillator boards ride inside the probe, one in each C-ring cartridge, so each copper band pair connects to its oscillator with wires a few centimetres long. `docs/OSCILLATOR-BOARD.md` has the full wiring table, the strip layout and the circuit, and follows the same build order as this section.

**Prepare the conduit and cap**

1. **Cut the 32 mm conduit to 450 mm, ±2 mm, with a square end.** Within ±2 mm the cap screw always lands in spacer C2's groove. Take the sharp edge off the outside of the top end with a file (about 0.5 mm), so it can't cut the O-ring. Measure the conduit's outer diameter (section 12 has the reason).
2. **Drill the cap pilot now, while the conduit is empty.** Push the cap onto the bare conduit, drill a 2.5 mm pilot through the cap's side hole into the conduit, mark the cap and conduit so you can line them up again, and take the cap off.
3. **Fit the gland to the cap.** Push the PG7 gland body through the cap's roof from outside and screw its lock nut on from inside, under the roof.

**Build the two channels**

4. **Copper bands.** Each cartridge has two bands, and each band has a 1.0 mm tuck slit at both edges of its 4 mm bare C-land. Cut 91 mm of 10 mm copper tape per band and stick it round the band. Push one tape end into each slit and lock both with epoxy. The land stays bare, so the tape never closes into a full ring. Smooth the tape flat with a fingernail.
5. **Strips.** Build each oscillator on a 22 × 68.6 mm strip cut from 1.6 mm perfboard (cut 9 rows wide and sand to 22.0). From the strip's top end: the cable pads, then the 74VHC4040 on its SOIC-16 adapter, then the 74AC14 on its SOIC-14 adapter, then the small parts. That puts the 74AC14 right behind the lower copper band. The two edge rows carry no parts, because they ride in the cartridge's slots. Solder the adapters flush and cut every solder tail on the back to 1.5 mm.
6. **Prepare the cable.** At the probe end of the 6-core cable, take off the outer jacket so the loose cores reach from 20 mm above CH1 down to the strip's pads. The whole cable can't make the bend from the centre of the bore to its side.
7. **Thread before you solder.** The strips can't pass through the 20 mm spacer bores, so everything goes onto the cable first. Push the cable's probe end in through the gland on the cap, out of the cap's open end, then through spacer **C2** (the end with the 1.5 mm chamfer towards the cap; every end also has a small 0.4 mm chamfer), then spacer **C1**.
8. **Solder.** Solder the cable cores to the CH1 strip's pads. Thread **spacer A** onto the 3 wires that run on to CH2 (about 140 mm), then solder them to the CH2 strip.
9. **Fit the strips and wire the bands.** Slide each strip into its cartridge's two 2.0 mm slots, with the parts facing the bare C-land side (the side with the small key notch at the cartridge's top). Solder the fly wires from the bands: the lower band of each pair to the oscillator input (74AC14 pin 1), the upper band to ground.
10. **Bench test** both channels before anything goes into the conduit.

**Assemble and seal**

11. **Stack it.** Glue the nose plug into the conduit with epoxy in its 2 grooves. Drop in spacer B (45 mm). Lower the chain in from the top: CH2 cartridge, spacer A, CH1 cartridge, C1, C2. Grease each cartridge lightly and push it down with a dowel. When the collar sits at the soil line, the bands sit at −90/−110 mm (CH1) and −190/−210 mm (CH2).
12. **Dry the inside.** Push a thin 1 g silica gel sachet (about 15 × 20 mm and no more than 3 mm thick) into the top of C2's bore, beside the cable.
13. **Close the top.** Fit the 31 × 2 mm NBR O-ring in the cap's groove and grease it. Push the cap on, lined up with your marks, and tighten the gland on the cable.
14. **Pin the cap.** Fit **one M3 × 6 self-tapping screw with a sealing washer** (nylon or EPDM) through the pilot hole, on the flat spot face, with a dab of neutral-cure silicone on the thread. This screw sits above the O-ring, so the washer and silicone are what keep water out there. **Don't use an M3 × 10**: it would reach into spacer C2 and could reach the cable.
15. **Seal the nose last.** The 3.5 mm hole in the nose let air out while the parts and the cap went on. With the cap pinned, the stack can't fall out, so turn the probe nose-up and press putty-type epoxy into the hole (or drive in a short screw with a dab of epoxy). Runny epoxy would flow down onto CH2.
16. **Collar.** Slide the S2-05 collar onto the conduit from the nose end (it can't pass the cap).
17. **Install it in the field.** Make the hole a little *smaller* than the conduit and push the conduit in, so the soil grips it all round. Don't backfill loose soil around it. Slide the collar down to the soil line and fix it with one M3 × 16 self-tapping screw through its boss.

How much things can move, from the v2.4 assembly check: each strip has 1.4 mm of up-and-down play inside its cartridge. The whole stack sits on the nose and can lift at most 4.0 mm before C2 meets the gland's lock nut (6 mm if the conduit was cut 2 mm long). The cap screw's tip ends 0.4 mm short of C2, inside its groove.

### Electronics enclosure

The box hangs on a post with its gland wall facing down and its lid facing the path, so rain runs off the glands and the nameplate faces anyone walking up.

1. Press in the 10 heat-set inserts (section 7).
2. **Fit the 7 PG7 glands and the vent.** Thread each one in from outside, matching the engraved names:

   | Row | Glands, left to right as you read the labels | What each one carries |
   |---|---|---|
   | Nearer the lid | 1B-RD, 1A-TW, 1A-TA, 1A-US | Reed ladder (2-core shielded); DS18B20 water probe; DS18B20 air probe; ultrasonic transducer coax |
   | Nearer the post | VENT, DC-IN, PUMP, S2-CR | Breather vent; solar or charger input to the BMS; relay to the 12 V pump; C-ring probe (6-core shielded) |

   Inside, the lock nut sits in the 23 mm round recess, where the wall is 3 mm thick, so nuts up to 19 mm across flats fit. Tighten by hand plus a quarter turn with a spanner (the PG7 data sheet gives 3.0 Nm on the body). Put a PG7 or M12 breather vent in VENT and plug any unused gland with a short rod or bolt. Check that your 2-core power cable is no more than 6.5 mm across (2 × 0.5 mm² is usually thinner than 2 × 0.75 mm²), because a PG7 won't seal on anything thicker.
3. **Mount the modules** in their named pockets: 2S2P 18650, BMS 2S, 5V LDO, ESP32 + RTC (on its 9 × 7 cm perfboard), JSN-SR04T, MICRO-SD and RELAY.
   - **Zip-tie every module**, not just glue it, and hold the battery pack with the 20 mm hook-and-loop strap through the bay's slots. Hung glands-down, the box sits on its side, so gravity pulls along the tray, not into it.
   - **Dry-fit your real modules first.** The pockets use datasheet sizes, and the tray is a cheap reprint if one doesn't fit.
   - The battery bay (82 × 44 mm) is for a **wrapped or soldered 2S2P pack** (about 37 × 37 × 70 mm). A flat 4-slot plastic holder is about 80 mm wide and won't fit.
4. Screw the tray to the 4 floor bosses with M3 × 8 screws.
5. Press 2 mm silicone cord into the groove on the base's wall top. It is squeezed 25% when the lid is closed. Put the joint on a straight side as a tight butt joint.
6. Put a silica gel sachet inside, then close the lid with 6 × M3 × 10 screws, tightening in a cross pattern.
7. **Mount the bracket.** Put a drop of epoxy in each of the 4 hex traps on the post side of E-04 (the side with the V-blocks) and press in an M5 nut. Once it has set, bolt the box's 4 floor ears to the bracket with M5 × 16 bolts and washers. The bracket fits either way round; turn it so its engraved "E-04 UP" reads upright when the glands face down.
8. **Strap it to the post** (25 to 50 mm across) through the two 14 × 3 mm tunnels, one strap per V-block: stainless hose clamps (40–64 mm for a 25–40 mm post, 60–80 mm for a 40–50 mm post), or two 300 mm UV-rated cable ties per tunnel. The box bottom (gland wall) should sit about 70 cm above the soil.
9. Leave a drip loop in every cable just below its gland, so water drips off the loop and not into the gland.

### Field layout and cable lengths

`renders/field_layout.png` shows one node to scale. The whole node fits inside a 1 m square. Sentinel-1's ground-range images are gridded at 10 m, but the true resolution cell is about 20 × 22 m, so the node is a point sample inside one cell. Comparing the two assumes the plot is uniform across that cell, which is why `docs/SYSTEM-STORY.md` compares nodes with whole-field radar values, not single pixels.

- The post stands at the edge of the plot, the 110 mm ultrasonic well (1A) 40 cm out from it, the 60 mm float well (1B) 30 cm to one side of 1A and the C-ring probe (S2) 35 cm to the other side. Every hole is at least 30 cm from the next, so digging one doesn't disturb the soil around another.
- The 1A pipe top stands 37 cm above the soil, which keeps the transducer at least 30 cm above a +5 cm flood.
- The 1B cap top stands 9 cm above the soil, so the float covers −15.0 to +4.7 cm.

Cable needed per gland, counting the drop from the box, the run to each well and 30 cm for the drip loop and service slack:

| Gland | Cable | Needed | Buy |
|---|---|---|---|
| 1A-US | JSN-SR04T transducer coax (fixed lead) | 1.03 m | Comes as 2.5 m: coil the spare at the post |
| 1A-TA | DS18B20 air probe | 1.08 m | 2 m probe |
| 1A-TW | DS18B20 water probe | 1.65 m | **2 m probe.** The common 1 m probe is too short: it has to reach 10 cm below the lowest water |
| 1B-RD | Reed ladder, 2-core shielded | 1.46 m | 2 m |
| S2-CR | C-ring probe, 6-core shielded 0.25 mm² | 1.60 m | 2 m |
| PUMP | Relay to 12 V pump, 2-core 0.75 mm² | Depends on where the pump sits | |
| DC-IN | Solar panel or charger, 2-core 0.75 mm² | 1.00 m | 1.5 m (panel on the same post, above the box) |

### Key fits (from `audit.json`)

| Hole or socket | Part in it | Clearance | Kind |
|---|---|---|---|
| Conduit bore (print S2-00 to find yours) | Cartridges, spacers, nose | 0.3 mm on the diameter | Slide; glue the nose |
| Strip slots, 2.0 mm | 1.6 mm perfboard strip | 0.4 mm | Slide |
| Probe cap chamber, 29.8 mm | Spacer C2 on every conduit size | 0.55 to 1.95 mm per side | Clearance |
| Probe cap gland hole, 12.9 mm | PG7 thread, 12.5 mm | 0.4 mm | Clearance |
| Float bore, 13.4 mm | 12 mm reed tube | 1.4 mm | Running: the float must slide freely |
| 110 mm cap socket, 111.0 mm | SWR pipe at its largest, 110.4 mm | 0.6 mm | Slip, plus 2 screws |
| Transducer bore, 23.0 mm | JSN-SR04T head, about 22 mm | 1.0 mm | Rubber sleeve grips it |
| DS18B20 holes, 6.6 mm | 6.0 mm capsule | 0.6 mm | Slip, then sealant |
| Box ear holes and bracket holes, 5.5 mm | M5 bolt | 0.5 mm | Clearance |
| Bracket nut traps, 8.3 mm across flats | M5 nut, 8.0 mm | 0.3 mm | Captive, glued |

## 9. Shopping list

Sizes and Indian prices for most of these, with sources, are in `research/part-dimensions.md`.

**Printing and fixings**

| Item | Qty | Note |
|---|---|---|
| PETG HF 1 kg | **2** (3 with spare) | All the parts take 1,272 g |
| M3 brass heat-set inserts, 5.7 × 4.6 mm | 10 (pack of 50) | |
| M3 × 10 screws | 6 | Lid |
| M3 × 8 screws | 4 | Tray |
| M3 × 10 self-tapping screws | 2 | 110 mm cap |
| M3 × 6 self-tapping screw + M3 sealing washer (nylon or EPDM) | 1 (buy a few) | Stream 2 cap. **Not M3 × 10** |
| M3 × 16 self-tapping screw | 1 | Stream 2 collar |
| Short self-tapping screws, about M3 × 8 | 4 | Optional, to lock the 1B well segments (or use silicone) |
| Small zip ties (2.5 mm) and a 20 mm hook-and-loop strap | a pack, 1 strap | Tray modules and the battery pack |
| M5 × 16 bolts, M5 washers, M5 hex nuts (8 mm across flats) | 4 each | Box to post bracket |
| Stainless hose clamps (40–64 or 60–80 mm, to suit your post) or 300 mm UV-rated cable ties | 2 clamps or 4 ties | Bracket to post |
| Post, 25 to 50 mm across, about 1.5 m | 1 | Bamboo, GI pipe or PVC. About 30 cm goes into the ground, and the solar panel fits above the box |
| PG7 nylon cable glands for 3.5–6.5 mm cable | 8 | 7 for the box, 1 for the Stream 2 cap |
| PG7 or M12 breather vent | 1 | VENT gland |
| NBR O-ring 31 × 2 mm (30 × 2 fits too) | 2 | One spare |
| Silicone cord 2 mm, about 1 m | 1 | Enclosure gasket |
| Two-part epoxy, neutral-cure silicone, silicone grease | 1 each | |
| Silica gel sachets, including 1 g ones | a few | Box and probe |

**Sensors, cables and the probe boards**

| Item | Qty | Note |
|---|---|---|
| N52 disc magnets 8 × 3 mm | 2 (buy 4) | Float |
| Reed switches, 14 mm glass | 8 + spares | You want stiff ones, about 30–40 AT (section 10). Indian sellers don't list AT, so either import Standex/Meder ORD 324/35-40 AT (14 mm glass, fits the jig), or buy about 15 generic 2 × 14 mm reeds and keep the 8 that close in one short zone on the bench |
| 12 mm OD tube, about 8 mm ID | 300 mm | Reed tube, cut to 279 mm |
| DS18B20 waterproof probe, **2 m lead** | 2 | Air and water. The 1 m version is too short for the water probe |
| 6-core shielded cable, 0.25 mm², about 6 mm OD | 2 m | Stream 2 |
| 2-core shielded cable | 2 m | Reed ladder |
| 2-core cable, 0.5 or 0.75 mm², no more than 6.5 mm across | 1.5 m + pump run | DC-IN and PUMP. Thicker cable won't seal in a PG7 |
| Copper foil tape, 10 mm wide | 1 roll | Cartridge bands |
| Perfboard, 1.6 mm, 2.54 mm pitch | 1 small sheet | Two 22 × 68.6 mm strips |
| SOIC-14 to DIP-14 adapter, SOIC-16 to DIP-16 adapter | 2 each (buy spares) | One of each per channel |
| 74AC14 (SOIC-14) | 2 | |
| 74VHC4040 (SOIC-16), or 74HC4040 with Rf 4.7 kΩ | 2 | See `docs/OSCILLATOR-BOARD.md` |
| AO3401 P-MOSFET (SOT-23) and 10 kΩ pull-up | 2 each | Channel power switch, in the box |
| Resistors 3.9 kΩ (and 4.7 kΩ), 10 kΩ, 1 kΩ; 100 nF capacitors | a few each | Per channel |
| Reed ladder resistors 1.2 k, 2.7 k, 5.1 k, 8.2 k, 12 k, 20 k, 36 k, 82 kΩ, plus a 10 kΩ pull-up | 1 each | Stream 1B |
| 26 AWG silicone wire, 30 AWG fly wire | a little | CH1 to CH2, and band leads |

## 10. Why each design choice should work (the science check)

### Ultrasonic well (Stream 1A)

- **What the studies found.** The plan's design follows the SmartWT study (Computers and Electronics in Agriculture, 2025). That study tested a JSN-type waterproof sensor with a 60° beam in perforated pipes 7, 9.5 and 13.5 cm across, and accuracy did not depend on the pipe's diameter. Readings went wrong when the water was closer than 20 to 30 cm, because of echoes off the pipe wall, so the authors recommend **30 cm between the sensor and the highest water level**. They took the median of 10 readings and corrected for air temperature.
  - A second study (MDPI Water 2022, 14(24), 4128) found an HC-SR04 in a 4-inch pipe cap no longer reliable once the pipe ran longer than 30 cm, again because of wall echoes.
  - Forum reports agree: a JSN-SR04T failed in a 2-inch pipe, and its wide beam is described as unsuited to narrow tubes.
- **What that means for this build.** Your 110 mm pipe (102 to 106 mm inside) is within the range SmartWT tested. Three things matter:
  - the 30 cm clearance (section 8);
  - keeping the inside of the pipe clear, which is why the probe moved to the wall;
  - the median filter already in the plan.
- **If the Day-1 echo test fails,** the usual fallbacks are a narrow-beam waterproof sensor (A02YYUW type), a small lidar such as the TF-Luna, or a pressure sensor at the bottom of the pipe.
- **The JSN-SR04T itself:**
  - rcscomponents datasheet: 41 × 28.5 mm board, beam under 50°, blind zone 25 cm, up to 4.5 m.
  - HESTORE: 23 mm mounting hole, a 75° cone, 4 × M3 board holes.
  - The two sources don't agree on the beam angle, which is one more reason for the Day-1 test.

### Float and reed ladder (Stream 1B)

- **The simulation.** `reed_field_check.py` simulates the float's two N52 magnets (8 × 3 mm, 13.35 mm off the axis) with the magpylib library. It averages the field over a 10 mm reed blade on the rod's axis.

  | Distance from the magnets | Field at the reed |
  |---|---|
  | Level with the magnets | 12.0 mT |
  | 9 mm away | Drops through zero |
  | 15 to 25 mm away | Comes back at about 2.0 to 2.6 mT, with the opposite sign |

  A reed closes on the field's strength either way round, so those side lobes can close reeds that are 15 to 25 mm away from the float.

- **What that means for sensitive reeds.** A sensitive reed (10 to 20 AT, roughly 1.5 to 2.5 mT) closes in the side lobes too. At a 25 mm pitch, 28 to 60% of float positions close more than one reed, and the reading jumps backwards 7 times over the travel.
- **What that means for stiffer reeds.** Reeds that need about 4 mT (roughly 30 to 40 AT) close only within ±7 mm of the magnets. Then no two reeds are ever closed together, and the reading never runs backwards.
  - At the plan's 25 mm pitch, no reed is closed for about half the float positions, so **the firmware should keep the last reading while no reed is closed**.
  - That gives a level in 25 mm steps: typically within ±12.5 mm, and up to about 18 mm off just after the float leaves a reed while the firmware holds its level. That's enough for AWD's 5 cm decisions.
  - The plan's claim of 12 to 15 mm resolution, from two neighbouring reeds closing together, isn't supported by the field shape.
  - The data sheet rule turning AT into mT is uncertain by about 2×, so test one reed with the printed float before soldering all 8. You want one clean closed zone about 15 mm long and no second zone further away.
- **Magnet poles.** Both magnets must have the same pole up. With opposite poles, the field on the axis cancels.

### C-ring soil moisture probe (Stream 2)

- **How the commercial version works.** The design copies the principle of the Sentek EnviroSCAN capacitance probe, as described in MDPI Water 2021, 13(6), 837:
  - two metal rings sit 12 mm apart (here 10 mm), with a sensor every 10 cm (here CH1 and CH2, 10 cm apart);
  - each commercial pair reads about ±5 cm above and below its centre, and about 10 cm out into the soil (Paltineanu & Starr 1997; Sentek says up to 14 cm). That reach is for Sentek's probe. This probe's reach hasn't been measured, and with its smaller rings and the PVC wall it is probably only a few centimetres.
- **Contact matters most.** The same paper and a USDA-ARS field study (Kelleners et al. 2004) both stress that air gaps between the access tube and the soil cut the reading, and one tube was discarded for that reason. That's why the conduit is pushed into a slightly smaller hole. Inside the tube, the cartridge is kept within 0.15 to 0.35 mm of the wall for the same reason, though the published studies are about the outside gap.
- **Why the board rides inside the probe.** The oscillator runs at 8–15 MHz, so every centimetre of lead between the bands and the 74AC14 adds capacitance that isn't soil. With the strip behind the bands the sensitive lead is under 15 mm, and only the divided-down 31–59 kHz signal travels up the 2 m cable.
- **What the plastic does.** The copper bands sit on the outside of the PETG cartridge, so the field passes through the small air gap and the PVC conduit wall before it reaches the soil. Those layers act like capacitors in series with the soil, which makes the probe less sensitive in a way that changes with moisture, not as a constant offset. PETG's dielectric constant is 2.4 to 2.6 (Eastman data sheet) and PVC's is about 3, low and stable next to water's 80, so the effect is steady. It still means each probe needs a calibration at several moisture levels against weighed soil samples (gravimetric), not just one dry and one wet point.

### Seals

| Seal | Design rule (O-ring design guides) | This design |
|---|---|---|
| Stream 2 cap, radial O-ring 31 × 2 on a 32 mm conduit | Squeeze 15 to 25%, groove fill 60 to 85%, stretch 5% or less | Groove 35.2 mm across. Stretch 3.2%. Squeeze 20% as designed on a 32.0 mm conduit (about 19% after stretch, a little more if the groove prints undersize), but only about 10% on a 31.6 mm conduit, the thinnest allowed. Fill about 60 to 75%. If your conduit measures under 31.8 mm, add a bead of silicone at the cap joint |
| Enclosure, 2 mm cord in the wall-top groove (face seal) | Squeeze 20 to 30%, fill 85% or less, bend radius at least 3 × the cord | Squeeze 25%, fill 78% (82% as printed), corner radius 6.3 mm |

## 11. Reference models I downloaded and compared

All of these were downloaded from public GitHub repositories, kept separate from the project's own files and only measured, never run.

| Reference | What I measured | Compared with the CAD |
|---|---|---|
| ESP32 DevKit V1 3D model, STEP (EvdokimovAG84/esp32-wroom-case) | Board 28.6 × 51.9 × 1.1 mm, headers 2.54 mm pitch, pins 11.5 mm long | The CAD uses 28.2 × 51.8 on a 90 × 70 perfboard. ✓ The board has no mounting holes, which is why it goes on perfboard |
| ESP32 DOIT V1 KiCad footprints (three repos: tyme2tb, syauqibilfaqih, davidkleymann) | Outline 28.0 × 51.5 and 28.3 × 52.5, header rows 25.4 mm apart | ✓ Same as above |
| JSN-SR04T mount STL, 3 years in service (Jimatec/ESP8266-Fuel-Oil-Tank-Monitor) | Bore 22.4 mm across, 22 mm long | The CAD bore is 23.0 mm, the maker's panel-hole size. Tape takes up any looseness (section 8) |
| 18650 holder STL and KiCad part (ccadic/18650battery) | One-cell holder 87 × 14.9 × 21 mm | Confirms that a holder is much bigger than a bare pack. The bay is sized for a wrapped 2S2P pack (Tenergy and Ufine list about 37 × 37 × 70 mm, 200 g) |

I also checked module sizes against at least two seller or datasheet listings each:

| Module | Listed sizes | Verdict |
|---|---|---|
| Relay | 33.9 × 26.4 board and 38.5 × 26.4 × 19.6 enclosed (auselectronics); about 50 × 26 for the common blue module | The 50 × 26 × 19 pocket fits both ✓ |
| DS3231 | 37 × 22 × 15 and 38 × 22 × 14 | Now 38 × 22 × 15 |
| Micro-SD | 42 board, 45 with the card | **Fixed** |
| 2S BMS | 50 × 22 × 3.5 and 41 × 8 × 2.2 | The 50 × 25 × 8 pocket fits both ✓ |
| JSN-SR04T board | 41 × 28.5 from two sources | ✓ |
| PG7 gland | Thread 12.5 mm, hole 12.8 mm (Hummel table); thread 12.5 mm (Farnell) | Hole 12.7 mm ✓ |

GrabCAD, Printables and Thingiverse could not be reached from my build machine, so there are no downloads from those three sites. GitHub had real STEP and STL files for the ESP32 board and the JSN mount.

## 12. What is verified and what is still assumed

| Item | Status | Basis |
|---|---|---|
| Every part is watertight, one body and fits the A1, including all 9 conduit-size sets | **Verified** | Mesh checks in `audit.json` (v2.4 run) |
| Every part prints without supports or slicer warnings | **Verified** | PrusaSlicer 2.7.2 with an A1 + PETG profile |
| Filament 1,272 g, about 63 h | **Verified** (Bambu times will differ) | PrusaSlicer |
| No clashes in any assembly, including the boards, cable and screws inside the probe and the box on its post | **Verified** | Solid intersection checks |
| Probe cap takes spacer C2 on every conduit from 26.2 to 29.0 mm inside | **Verified** | 9 rebuilt sets, 0.55–1.95 mm side gap, in `audit.json` |
| Oscillator strip and both IC adapters fit inside the cartridge | **Verified in CAD** with the researched adapter sizes (SOIC-14 17.8 × 17.8, SOIC-16 21.5 × 17.5) | Adapter boards vary by seller: measure yours. The narrowest gap is 0.67 mm |
| Gland labels and lid text read the right way up when hung | **Verified** in `renders/labels_check.png` | |
| Bracket fits posts 25–50 mm | **Verified in CAD** | Post sits 1.2–6.4 mm clear of the V's flat bottom |
| ESP32, JSN board, relay, BMS, DS3231, micro-SD, PG7, cable and adapter sizes | **Verified** against 2+ sources each where they exist | Section 11 and `research/part-dimensions.md` |
| Gasket and O-ring squeeze, fill and stretch | **Verified** by calculation against design rules | Section 10 |
| Float floats with margin | **Verified** by calculation from the slicer mass | Weigh yours: under 27 g |
| Magnet field and reed behaviour | **Simulated** | magpylib. Bench-test one reed: the AT to mT rule is only a rule of thumb |
| Generic reed sensitivity | **Unknown** | Indian sellers don't list AT. Bench-sort them (section 9) |
| 74xx pinouts in the wiring sheet | **Checked** against TI and Nexperia datasheets | Check again for the exact chips you buy |
| 74HC4040 speed margin | **Datasheet says it is tight** at 3.3 V | Use the 74VHC4040, or Rf 4.7 kΩ and a bench check |
| Ultrasonic works in a 110 mm pipe with 30 cm clearance | **Supported by published studies**, not tested on your pipe | Day-1 echo test |
| C-ring sensing depth and radius | **Supported by published work** on a commercial probe, not on this probe | Calibrate in your soil |
| Cable lengths | **Calculated** from the field layout | Your post and well positions may differ: measure before cutting |
| Your 110 mm pipe and 32 mm conduit sizes | **Assumed** from IS 13592 and IS 9537-3 | Print 05b and S2-00 |
| Reed ladder resistor values | **My design choice** | Use the plan's values if its firmware already expects others |
| Conduit outer diameter: 32.0 assumed | **Assumed** | At 31.6 the O-ring squeeze drops to about 10%. If yours measures under 31.8 mm, add a bead of silicone at the cap joint |
| 12 mm reed tube: 8 mm inside assumed | **Assumed** | Measure it. The jig needs at least 7.3 mm inside |
| Band layout, probe depths, spacer lengths, the nose as an air bleed | **My design choices**, not fixed by the plan | |
| The plan's 0.04 mm band groove | Too fine for a 0.4 mm nozzle, so the slicer prints it flat | The copper's contact comes from the fit and smoothing the tape |

## 13. Change history

- **v2.1 → v2.2**
  - The spigot ring of the perforated segment was a separate floating ring; it now hangs from a 45° collar.
  - 110 mm cap socket 110.6 → 111.0 mm, transducer bore 23.0 mm with a ring seat, 2 screw holes.
  - Full-stack well check.
  - Magnet pause at layer 83.
  - New parts: 05b, 06, all of Stream 2, the enclosure.
- **v2.3 → v2.4:** see section 0. The full list is in `CHANGES` at the end of `agri_grid_cad.py`.

### The v2.2 → v2.3 recheck

These figures are for v2.3. Section 4 has the current ones.

| # | Problem in v2.2 | How it was found | Fix in v2.3 |
|---|---|---|---|
| 1 | **Filament total was wrong.** The guide said about 784 g. The real figure is **1,105 g**, so you need 2 rolls. | Every part sliced in PrusaSlicer. My script's estimate had halved the wall term by mistake. | `slice_check.py` writes real slicer grams and times into `audit.json`, and the table in section 4 uses them. |
| 2 | **Enclosure base would print badly.** Each screw lug hung from a cone whose tip started 4 mm away from the wall, in mid-air. | PrusaSlicer warned "Detected print stability issues: collapsing overhang" on the v2.2 base. | The cones are replaced by 45° gussets that start on the wall. The v2.3 base slices with no warning. |
| 3 | **The PG7 glands could not be tightened.** A PG7 gland's thread is about 8 mm long, but the wall (5 mm) plus the lock nut (about 5 mm) is 10 mm. | Gland thread length checked against the wall. | There's a 20 mm recess inside each gland hole, so the wall is 3 mm thick where the nut sits. The holes are now teardrop-shaped, so they print without support. |
| 4 | **The lid gasket groove was over-filled:** 87%, while O-ring design guides give 85% as the maximum. The cord also had to bend around 3.3 mm corners. | O-ring gland rules from two O-ring design guides. | The groove is 2.4 → 2.7 mm wide (78% fill, 25% squeeze). The wall is 5.4 mm. The corners are now radius 6.3 mm, which is at least 3 × the cord thickness. |
| 5 | **The micro-SD pocket was 3 mm too short.** The module is 42 mm long, plus the card sticking out = 45 mm. | Two module listings (Wiltronics, Cirkit Designer). | The pocket is 45.1 mm long. The relay pocket moved 1.5 mm to make room. Zip-tie slots that would cut under a neighbouring fence are now left out. |
| 6 | **The water-temperature probe cable hung through the sonar beam** (it was 32 mm off the centre line in the 110 mm cap). | SmartWT 2025 and MDPI 2022 both found that echoes from objects and walls in the pipe are the main failure. | Both DS18B20 holes moved out to 44 mm. Clip the water probe's cable flat to the pipe wall (section 8). |

Other corrections in this guide:

- **Float:** the earlier guide said 6 walls and about 17 g. The sliced float is 17.9 g at 4 walls and 15% infill, or 20.1 g with the magnets, and it floats 18 mm deep with 13 g to spare.
- **Reed switches:** the magnet field simulation shows you need *less* sensitive reeds than you'd expect (section 10).
- **Sump socket:** it is 12.35 mm, not 12.0 mm.

## Sources

Read for this check (named; open them from a search if needed):

- SmartWT: ultrasonic field water-table monitoring in perforated pipes, Computers and Electronics in Agriculture, 2025 (published article PDF on the University of Milan repository)
- Low-cost ultrasonic water level sensing in AWD pipes, MDPI Water 2022, 14(24), 4128
- Capacitance (EnviroSCAN-type) soil moisture probes and sensing volume, MDPI Water 2021, 13(6), 837
- Kelleners et al. 2004, USDA-ARS publication on capacitance probe field calibration
- JSN-SR04T: rcscomponents datasheet, HESTORE product page, JSN-SR04T V3.0 manual
- Relay, DS3231, micro-SD, BMS and 18650 pack sizes: auselectronics, Wiltronics, Cirkit Designer, batteryjunction (Tenergy), Ufine
- PG7 glands: Hummel and SOS T21 gland table, Farnell PA7001 datasheet
- O-ring gland design: JLCMC O-ring design guide, Fictiv O-ring design guide; cord bend radius: hackaday.io project log
- PETG properties: Eastman Eastar 6763 technical data sheet (via Protolabs)
- Reed switch ampere-turns to field: Littelfuse-type reed application note
- Pipe and conduit standards: IS 13592 (SWR pipe), Finolex conduit catalogue (IS 9537-3)
- Bought-part sizes for v2.4 (adapters, perfboard, DS18B20, JSN-SR04T, PG7, cables, conduit, reeds): every source is listed with its link in `research/part-dimensions.md`
- 74AC14 and 74HC4040 / 74VHC4040: Texas Instruments and Nexperia datasheets
- Forum reports on JSN-SR04T in pipes: Core Electronics forum, MySensors forum, martinius96 hladinomer project

Reference model repositories (GitHub):

- https://github.com/EvdokimovAG84/esp32-wroom-case
- https://github.com/Jimatec/ESP8266-Fuel-Oil-Tank-Monitor
- https://github.com/tyme2tb/doit-esp32-devkit-v1
- https://github.com/syauqibilfaqih/ESP32-DevKit-V1-DOIT
- https://github.com/davidkleymann/doit-esp32-devkit-kicad
- https://github.com/ccadic/18650battery

Printing:

- PETG HF settings: [Bambu Lab wiki](https://wiki.bambulab.com/en/filament-acc/filament/pla-basic-and-petg-hf)
- Plates and glue: [Bambu Lab wiki, plates](https://wiki.bambulab.com/en/filament-acc/acc/plates)
- Pause at layer: [Bambu Lab wiki, slicing preview](https://wiki.bambulab.com/en/software/bambu-studio/view-slicing-information)
- Watertight prints: [Prusa blog, watertight printing part 2](https://blog.prusa3d.com/watertight-3d-printing-part-2_53638/)
- Heat-set inserts: [QIDI guide](https://qidi3d.com/blogs/guides/heat-set-inserts-3d-prints)
- Glues for PETG: [Hackaday, Jan 2025](https://hackaday.com/2025/01/30/comparing-adhesives-for-gluing-petg-prints)
