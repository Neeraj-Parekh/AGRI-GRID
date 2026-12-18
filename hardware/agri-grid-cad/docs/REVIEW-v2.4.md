# AGRI-GRID CAD v2.4: independent review before printing

> **Status:** every blocker and should-fix item below was fixed in the shipped v2.4 files and rechecked. `PRINT-GUIDE.md` section 0 lists the fixes. File paths below are from the build machine.

Reviewed: `/home/user/work/agri_grid_cad.py` (v2.4), `/home/user/build24/*` (STL, STEP, audit.json, slice.log, renders), `docs/OSCILLATOR-BOARD.md`, `docs/SYSTEM-STORY.md`, `PRINT-GUIDE.md` (v2.3, only for facts that v2.4 changed), `research/part-dimensions.md` and the plan.
Method: I rebuilt parts from the script with my own scripts (`/home/user/review/s2_checks.py`, `textbb.py`, `stem.py`), cut sections, re-ran the cap/C2 clash for every conduit-ID variant, measured font stroke widths, and checked the pinouts against TI and Nexperia datasheets.

Severity: **blocker** = a part will not assemble or work as built. **should-fix** = a real defect or risk; fix it before printing or presenting. **nice-to-have** = polish.

---

## Blockers

### 1. BLOCKER: the S2 top cap does not fit over spacer C2 for conduit IDs of 28.2 mm and above
- **What:** `make_s2_top_cap()` cuts the cap chamber at `CONDUIT_ID`, which is 28.0 in the main build. `export_s2_variant()` re-exports the cartridge, spacers A, B, C1, C2 and the nose for each ID, but **not the cap**. So there is a single cap with a 28.0 mm chamber. Spacer C2 sticks 6 mm up into that chamber (`SPACER_C_TOP_ABOVE_CONDUIT`), and its OD is `ID - 0.3`.
- **Measured** (cap from the 28.0 build intersected with each variant's C2, both in place): ID 28.6 gives C2 OD 28.30 and a **75.2 mm³ clash**. ID 29.0 gives C2 OD 28.70 and a **179.9 mm³ clash**. ID 28.2 gives C2 OD 27.90 with 0.10 mm diametral clearance on paper, which becomes interference once the vertical printed hole comes out 0.1-0.2 mm small. Even at ID 28.0, the 0.3 mm nominal clearance minus the hole shrink, minus up to 0.2 mm of eccentricity in the 32.4/32.0 socket, is about zero. IS 9537-3 light-gauge conduit has a **minimum** ID of 28.6 (research §8), so the light pipe the team is most likely to buy is in the failing range. The audit reports 0 clash only because it checks the 28.0 build.
- **Fix:** make the chamber independent of `CONDUIT_ID`. For example, `S2CAP_CHAMBER_D = 29.8` in `make_s2_top_cap()`. That leaves a 1.1-1.3 mm ledge (r 14.9 to 16.0) for the conduit end to butt against, and fits every variant up to ID 29.0 with 0.55 mm radial clearance. Also add a 0.5 mm × 45° lead-in at the chamber mouth. Alternatively, export `S2_04` into every `ID_xx.x` folder. Add the cap/C2 pair to the per-variant check.

---

## Should-fix

### 2. Should-fix: the M3 cap pin screw sits inside the O-ring seal and makes a leak path into the electronics
- **What:** `make_s2_top_cap()` puts the 2.8 mm screw hole at cap-local z = 19. The O-ring groove is at z = 10-12.7 (mouth at z = 0) and the conduit end is at z = 25. That puts the screw between the O-ring and the sealed interior. Water can get in through the self-tapped PETG thread and under the head, which sits on a curved r 19.2 surface. From there it runs into the 0.2 mm socket gap above the O-ring, round the conduit end into the chamber, and also through the pilot hole drilled in the conduit. Since v2.4, the conduit holds both oscillator boards.
- **Fix:** keep the screw where it is, but add a flat spot face (Ø8 × 0.5 mm) on the cap OD and specify an M3 nylon or EPDM sealing washer plus RTV on the thread. Moving the screw below the O-ring is not enough, because the pilot hole through the conduit then opens the bore to outside water. Also add "drill a 2.5 mm pilot through the cap hole into the conduit" to the build order.

### 3. Should-fix: the C2 relief groove's 45° flank is on the wrong side, leaving a 1.55 mm flat overhang
- **What:** `make_spacer()` with `relief_z` revolves `[(r0,z0),(r1,z0-(r1-r0)),(r1,z0+g_h),(r0,z0+g_h)]`. That chamfers the groove **floor**, which faces up and never needs support. The groove **roof** is left flat. In print orientation, sections give r 12.4 at z 94.9 (the chamfer is at the bottom), r 12.3 at z 101.9, and r 13.85 at z 102.1. That is a flat, downward-facing ring 1.55 mm wide at z = 102. audit.json confirms it: `flat_ceiling` 127.3 mm² at z 102. PrusaSlicer gives no warning for this.
- **Fix:** move the slope to the upper flank: `[(r0,z0),(r1,z0),(r1,z0+g_h+(r1-r0)),(r0,z0+g_h)]`. The comment in the code claims "45 deg lower flank so it prints without support". Correct that too.

### 4. Should-fix: the conduit cut length has no stated tolerance, and the stack lock has only ±2 mm and 1 mm of margin
- **What:** the stack top is 456 mm above the conduit bottom (nose spigot 20 + B 45 + CH2 70 + A 30 + CH1 70 + 2 × 110.5). The nut underside is at Lc + 7, where Lc is the conduit length, so the gap to the nut is 1.0 mm at Lc = 450 and 0 at Lc = 449. The screw sits at Lc − 6 and the groove spans 440.5-447.5. Allowing for the 3 mm screw, the screw stays clear of C2 only for Lc from 448 to 452. A hacksaw cut plus the length tolerance of 7 printed parts (about ±0.5 mm) can easily exceed this. Also, "nothing can move more than 1 mm" holds only for a lock nut with AF of about 17 or more: an AF15 nut's corners (r 8.66) pass inside C2's bore (r 10), so C2 can rise about 6 mm to the roof.
- **Fix:** make `SPACER_C_RELIEF` height 12 mm, set `SPACER_C_TOP_ABOVE_CONDUIT` to 3.0 (4 mm under the nut), and write "cut 450 +1/−1 mm, square" in the guide. Optionally, add a sacrificial 2 mm sanding ring on top of C2.

### 5. Should-fix: the card slot is too narrow for a 1.6 mm board in PETG
- **What:** `CARD_SLOT_W = 1.8` gives 0.2 mm total clearance. The slot is a narrow vertical notch printed with 0.42 mm walls, so it will come out about 1.6-1.7 mm. Perfboard laminate is 1.6 ±0.15 mm (research §2). The research recommends a 1.9 mm slot and at least 1.5 mm slot depth. The CAD has a 1.8 mm slot and 1.2 mm depth.
- **Fix:** set `CARD_SLOT_W = 2.0`. At 1.2 mm depth, the wall behind the slot is 2.65 mm at ID 28 and 1.95 mm at ID 26.6, which is acceptable. Update the fits table and `OSCILLATOR-BOARD.md`.

### 6. Should-fix: the build order in OSCILLATOR-BOARD.md §4 cannot be done as written
- **What:** the 22 mm strips cannot pass through the spacers' 20 mm bores, and the spacers' wire slot is closed to the outside (r 8.8-11.2, OD r 13.85). After step 2, the 140 mm bundle is soldered at both ends, so spacer A can no longer be threaded on. The 6-core cable is soldered to CH1 with the cap and gland already on it, so C1 and C2 cannot go on either. Step 3 ("drop in, threading each part over the wires") would mean desoldering. The doc also no longer says to epoxy the 3.5 mm nose breather, which the v2.3 guide's step 5 did. Without it, a paddy at the water table floods the electronics bay through the bottom.
- **Fix:** step 1: thread the gland, the cap, then C2 (groove end towards the cap), then C1 onto the cable before soldering CH1. Thread spacer A onto the 3-wire bundle before soldering it to the second strip. Add "fill the nose breather with epoxy after the stack is in", and the pilot-hole step from item 2.

### 7. Should-fix: the 74HC4040 at 3.3 V is not guaranteed at the top of the planned frequency range, and the supply is a GPIO
- **Verified correct:** the 74AC14 pinout matches the TI SN74AC14 D-package table: 1A=1, 1Y=2, 2A=3, 2Y=4, unused inputs 5/9/11/13, GND 7, VCC 14. The 74HC4040 pinout matches Nexperia Table 2: CP=10, MR=11 (active HIGH, so tying it to GND is correct), pin 13 = Q7 = ÷256, GND 8, VCC 16. The ÷256 arithmetic (31-59 kHz) is right. GPIO 34/35 are input-only, which is fine for PCNT, and need no pull resistor because the counter drives them. A 10 kΩ bleed with 200 nF gives τ = 2 ms, which is fine.
- **Problem 1:** TI specifies the SN74HC4040 fmax minimum as 5.5 MHz at 2 V and 28 MHz at 4.5 V at 25 °C, or 4.3 and 22 MHz over −40 to 85 °C. Interpolating to 3.3 V gives about 17 MHz guaranteed at 25 °C and about 13.5 MHz over temperature. At 3.0 V, after GPIO sag, it is about 11.4 MHz. My rough estimate for Rf 3.9 kΩ with 14 pF total in dry soil (74AC14 Schmitt at 3.3 V, ln term ≈ 0.87, plus 2 × 6 ns delay) is **about 17 MHz**, above the guaranteed limit. The part typically works, but nothing guarantees it.
- **Problem 2:** VCC comes straight from ESP32 GPIO 25/26. The load is the AC14 crossbar current while its input slews (always, in an RC oscillator), plus Cpd, at about 5-10 mA. That gives a supply droop of 0.1-0.3 V that changes with load and temperature. The oscillator frequency then moves with VCC, which adds error to the VWC reading.
- **Fix:** use the 74VHC4040, which the plan already allows and which is specified at 3.3 V. Switch the rail with a P-MOSFET (for example AO3401, gate from GPIO 25/26 through 10 kΩ, inverted logic) from the regulated 3.3 V. At minimum, add a bench test of frequency against VCC to the plan.

### 8. Should-fix: the box gland spot face is too small for 19 AF lock nuts
- **What:** `GLAND_SPOT_D = 20.0` (the comment says "lock nut AF15, corners 17.3"). The research (§5) found generic PG7 lock nuts from 15 to 19 AF. A Weidmüller SKMU nut is 19 AF, 21.95 mm across corners. Such a nut cannot enter a Ø20 recess, so the wall it clamps is 5.4 mm instead of 3. That leaves 5.4 + 5 = 10.4 mm, more than the 8 mm thread, so the nut cannot be fitted. The S2 cap's clash check uses a 19 AF nut, but the enclosure's check uses 17.4 mm, so the two checks disagree.
- **Fix:** either set `GLAND_SPOT_D = 23` (the research recommendation; the upper and lower recesses then merge, which is fine because both are 3 mm walls), or state "lock nut AF ≤ 16" in the shopping list and the guide.

### 9. Should-fix: the gland labels are at the printability limit and read upside-down on the post
- **What:** `deboss_on_plus_x_wall()` uses size 3.5 and a depth of 0.5, on a **vertical** wall. I measured DejaVu Sans Bold at 0.188 em for a vertical stem and 0.143 em for a horizontal bar. That gives 0.66 mm stems, **0.50 mm horizontal bars (2.5 layers)** and a 2.55 mm cap height (13 layers). Text this small on a vertical FDM wall comes out blurry. Separately, the letters' up direction is +Z (the lid side). Someone standing in front of the lid and looking up at the downward-facing gland wall sees them **rotated 180°**, while the lid nameplate reads correctly when hung, so the two are inconsistent.
- **Fix:** use size 5.0 and depth 0.8, giving 0.94 mm stems and 0.72 mm bars. Each label (about 16 mm wide) still fits in the 26 mm gland pitch. Move the label centres to ±12.5 mm from the gland centres; the wall at the spot face is still 2.2 mm. Add a 180° rotation about X so the labels read correctly from the front when the box is hung. Labels are 9.7-10.6 mm from the gland centres. Check that the gland's sealing face (r ≤ 8.7 for a 15 AF body) stays clear of the recess, because a label under the seal would be a leak path.

### 10. Should-fix: the box ear holes and the bolt length
- **What:** the ear holes are Ø5.2 (`make_enclosure_base`) and print as vertical holes of about 5.0-5.05 mm. An M5 bolt is 4.82-4.98 mm, so the fits table's "0.2 clearance" is really about zero. With a 156.8 × 130 mm bolt pattern, a 0.1% difference in shrink between box and bracket also shifts the holes about 0.15 mm. No bolt length is specified anywhere. With an M5 × 12 and a washer under the head, only 3.2 of the nut's 4 mm is engaged (nut pocket z 3.8-7.8, bolt end at z 7).
- **Fix:** make the ear holes 5.5 (the same as `M5_CLEAR`). Specify **4 × M5 × 16 + 8 washers + 4 nuts** (the bolt then sticks out 3 mm at the arms, clear of the post). Say "press the nuts in with a dab of glue", because the nut traps face the post and the nuts drop out while you fit the box.
- **Checked and fine:** the bolt-head washer (Ø10) clears the wall (hole centre 8.0 mm from the wall face) and the ear end (5.5 mm). There is a straight tool path from above. Bearing load on the 4 mm ears is about 0.1 MPa for a 1 kg box. The tunnels bridge 14 mm, and the post sits in the V at y = 8.8-17.7, inside the faces, for 25-50 mm posts.

### 11. Should-fix: overstated or wrong statements in SYSTEM-STORY.md
- (a) §2 Stream 2: "Two copper bands … **Each band** drives a 74AC14 oscillator". The CAD has **4 bands and 2 oscillators**: each channel's upper band is the sense electrode and its lower band is GND. Say "two band pairs".
- (b) §6: "a fit to within 0.15 mm of the wall (air gaps are the main published error)". The 0.15 mm is the cartridge-to-**conduit-bore** gap. The published air-gap error is between the **conduit and the soil**. Also, the coupon steps are 0.4 mm, so the real radial gap is 0.15-0.35 mm plus FDM error. Reword it.
- (c) §2 sensing volume: "about 10 cm out into the soil" is borrowed from EnviroSCAN. With 10 mm bands and a 10 mm gap, the fringing field reaches roughly the electrode-pitch scale (1-2 cm), and much of it sits in the PVC wall. Say "unknown, probably a few cm; to be measured".
- (d) §5: "agreed only 90% … means the ground truth itself is wrong about 1 time in 10". A disagreement does not say which reading was wrong. Say "the two ground methods disagreed 1 time in 10".
- (e) §6 still says "CAD v2.3 … don't clash in any assembly". It omits E_04, C1/C2 and the strips, and the clash in item 1 exists.
- (f) "dry soil and PETG about 2.4-2.6". Dry mineral soil is about 3-5. Minor.

### 12. Should-fix: PRINT-GUIDE (v2.3) facts that v2.4 invalidates (fix them in the v2.4 guide)
- The shopping list gives "M3 × 10 self-tapping × 3, 110 mm cap **and Stream 2 cap**". v2.4 requires an **M3 × 6** in the S2 cap. An M3 × 10 tip reaches r 9.2, past the groove floor (r 12.3) and into C2 and the wires.
- S2 step 3 ("run the leads through the card slots and up the bore, then fit the board") contradicts the board-in-slots design.
- Add E_04, M5 hardware, 2 hose clamps, C1/C2, the 6-core cable (2 m), the perfboard and the adapters.
- Filament: 1,105 g becomes **1,285.6 g** (slice.log), and print time is 62.4 h.

### 13. Should-fix: the JSN-SR04T board pocket is tighter than the researched board sizes
- **What:** `JSN_BOARD = (41.0, 28.5)` plus 0.6 gives a 41.6 × 29.1 pocket inside 1.6 mm fences. The research gives 42 × 29 (JSN-SR04T-2.0 datasheet), 41 × 29 (Hubtronics v3.0) and 41.3 × 28.5 (v2.0), and recommends a 42.0 × 29.5 pocket. A 29 mm board will not drop into a printed 29.1 mm pocket.
- **Fix:** set `JSN_BOARD = (42.0, 29.0, 20.0)` and c = 0.6, giving a 42.6 × 29.6 pocket. There is room: the pocket is at x0 + 104, next to the micro-SD and relay pockets. Re-run `_slot_hits_fence`.

---

## Nice-to-have

14. **OSCILLATOR-BOARD.md numbers:** "the cable and the wires to CH2 run here, 4.5 mm clear of the pin tails". The 4.5 mm is the cable *end*, which lies axially past the tails. The 3-wire bundle (x = −6.4, Ø3.5) passes the pin tails at **1.85 mm**. "The bore allows 8.9 mm there" is 9.47 at the SOIC edge (y = ±3.2).
15. **Sense-band choice and decoupling:** the upper band (z 40-50.2) sits behind the 74HC4040, and the lower band (z 19.8-30) sits behind the 74AC14. Connect the **lower** band to pin 1 and the upper band to GND, so the high-impedance RC node is shortest and doesn't run past the counter. Put the 4040's 100 nF on its adapter. In the passives zone it is 25-40 mm from pin 16.
16. **6-core cable bend:** the cable goes from the axis to x = −6.4 over 16 mm, an S-bend of R ≈ 11.6 mm. LiYCY 6 × 0.25 (Ø6.0) wants R ≥ 4-6 × OD, which is 24-36 mm. Strip the jacket about 20 mm above CH1 and route the cores individually.
17. **C1 and C2 look identical**, but C2 upside-down puts the screw into the wall. Add a debossed "TOP" or an extra chamfer ring on C2's grooved end.
18. **Silica gel:** a normal sachet (about 25 mm wide) won't fit a 20 mm bore that already holds a 6.5 mm cable. Use loose beads in a 15 mm tube, or put the sachet in the cap chamber.
19. **Post straps:** the strap path is about 162 mm round a 25 mm post (≈ Ø52 clamp) and about 212 mm round a 50 mm post (≈ Ø68). Specify 40-64 mm and 60-80 mm worm-drive clamps, or 300 mm UV cable ties.
20. **Appearance and wording:**
    - The lid reads "NODE A1", which is easy to confuse with "Stream 1A" and with the Bambu A1. Use "NODE 01".
    - The lid also says "SAR CHECK" while the SAR model is not wired. Consider "SATELLITE CROSS-CHECK READY", or drop it.
    - In `field_layout.png`, the plan-view label is clipped ("id facing the path").
    - The cable table is missing PUMP and DC-IN.
    - The 1A transducer face is 2 mm below the pipe rim, so with the rim at +0.35 m it is **29.8 cm** above +5 cm water, not "≥ 30 cm". Raise the rim to +0.37.
    - The script docstring still says "v2.3" and doesn't list E_04 or S2_06.
21. **Tray:** the perfboard pocket's fence reaches y = 63.2, overhanging the tray edge (63.0) by 0.2 mm. This is the 18.8 mm² flat-ceiling item in the audit. Use oy + 53.8.
22. **S2 cap PG7 hole** (Ø12.7, printed as a vertical hole): it will come out about 12.5-12.6, tight on a 12.5 thread. Use 12.9 for this vertical hole. The box holes are horizontal teardrops and are fine.
23. **C2 groove at the wire slot:** where the groove (floor r 12.3) meets the spacer's internal wire slot (r 11.2), the wall is only 1.1 mm over 7 mm. Acceptable, but rotate the slot 90° away from the screw, or skip the slot on C2.
24. **Hung orientation:** gravity now acts along −X, towards the glands. Zip-tie every module and the 18650 pack with straps. Hot glue alone isn't enough. The pack fence is only 6 mm tall on a 40 mm pack.
25. **Lid text:** "WATER TABLE | SOIL MOISTURE | SAR CHECK" at 3.8 mm gives 0.71 mm stems and 0.54 mm bars, which is printable on a top face but soft. 4.5 mm would be crisper. The tray labels are 0.4 mm (2 layers) deep. 0.6 mm reads better.

---

## Checked and found correct
- **Clashes:** I re-ran the 1B well, 1A cap, S2 (at ID 28.0) and enclosure-plus-bracket-plus-post checks, and all are 0. The strip and adapter envelopes fit the 20 mm bore (minimum 0.67 mm, pin tails to wall). 17.8 × 17.8 and 21.5 × 17.5 adapters match the research. DIP 15.24 rows land on the 2.54 grid of a centred 9-row strip.
- **Text on the bed face:** none. The lid, tray and bracket text is on top faces, and the gland labels are on a side wall. Text depth against wall thickness is fine everywhere (at least 2.5 mm remains).
- **Slicer:** slice.log shows no warnings. The only bridges are the bracket tunnels (14 mm) and the PG7 teardrop flats (about 4 mm).
- **Bracket:** the bolt pattern matches the ears (ear_hole_xy is shared). The V geometry holds 25-50 mm posts on the faces. Everything fits the A1 (152 × 175 × 30).
- **Field layout:** cable runs need 1.05-1.65 m, and the bought lengths of 2.0-2.5 m cover them. The 1 m DS18B20 warning is correct.
- **Verra figures:** the 37 projects, 4.5 M credits and "99.9%" figures match the RMI explainer.

Sources: TI SN74AC14 datasheet (https://www.ti.com/lit/gpn/sn74ac14), TI SN74HC4040 datasheet (https://www.ti.com/lit/gpn/SN74HC4040), Nexperia 74HC4040 datasheet mirror (https://pdf.elecfans.com/p/6793280.html), RMI rice-credit explainer (https://rmi.org/resources/technical-explainer-carbon-credits-for-improved-rice-cultivation/).
