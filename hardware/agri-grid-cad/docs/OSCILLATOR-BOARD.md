# Stream 2 oscillator board: where it goes and how it is wired (CAD v2.4)

There is one board per C-ring channel. Both channels are identical. The board lives **inside the cartridge's 20 mm bore**, held in the two card slots, right behind its own copper bands. This keeps the high-frequency lead from the bands to the oscillator about 20 mm long, which the 8–15 MHz design needs. A long lead would add its own capacitance and swamp the soil signal.

The cross-section drawing is `renders/carrier_sections.png`, and the 3D check is in `step/ASSY_stream2_cring_probe.step` (parts named `ref_CH1_*`, `ref_CH2_*`, `ref_cable6_*`).

## 1. The carrier strip

| Item | Size (mm) | Why |
|---|---|---|
| Perfboard strip | 22.0 × 68.6 × 1.6 | Cut a 9-row strip (22.86 wide) and sand both long edges to 22.0. 68.6 mm is 27 holes. |
| Fit in the cartridge | Slots 2.0 wide, 22.4 slot to slot | 0.2 mm per side across the width. The slot was 1.8 until the review: a printed 1.8 slot comes out about 1.65, too tight for a 1.6 ±0.15 board. The edge rows sit inside the slots and carry no parts. |
| Axial lock | 1.4 mm total play inside the cartridge | The spacers above and below have a 20 mm bore, so the 22 mm strip cannot leave the cartridge once the stack is built. |
| Parts side | +X: the side of the C-ring's bare land and its tuck slits | The copper-tape tails come into the bore on this side. |
| Solder side | −X | The cable end and the 3 wires to CH2 run here. The wires pass the pin tails 1.85 mm clear. |

Positions along the strip, measured from its **top end** (the end nearer the soil surface):

| From top (mm) | What | Notes |
|---|---|---|
| 2–10 | 3 wire pads: VCC_EN, OUT, GND (+ 3 more on CH1 for the CH2 wires) | The cable lands here from the solder side. Put the 74HC4040's 100 nF right on its adapter, pin 16 to pin 8. |
| 12–33.5 | SOP16→DIP16 adapter with the 74HC4040 | The adapter is soldered flush: pull the black plastic off the header pins, push the adapter onto the strip, solder, and cut the tails to 1.5 mm. |
| 37.5–55.3 | SOP14→DIP14 adapter with the 74AC14 | Flush, the same way. |
| 56.3–66.3 | Rf, 2 × 100 nF, 10 k bleed, 1 k series | Through-hole resistors lying flat, or 0805 parts. |

The tallest part is the SOIC chip on its adapter, which stands 4.4 mm off the strip centre. The bore allows 9.5 mm there. The narrowest gap anywhere is 0.67 mm, between the pin tails and the bore wall.

## 2. Circuit (one channel)

Pin numbers are the standard JEDEC ones for these packages. Check them against the datasheet of the exact chips you buy.

| From | To | Part |
|---|---|---|
| Cable VCC_EN (ESP32 GPIO 25 for CH1, 26 for CH2) | 74AC14 pin 14, 74HC4040 pin 16 | 100 nF to GND at each chip's VCC pin |
| VCC_EN | GND | 10 kΩ bleed (the plan's rail bleed, so the rail drops fast when gated off) |
| 74AC14 pin 2 (1Y) | 74AC14 pin 1 (1A) | **Rf 3.9 kΩ** to start (the plan allows 3.3–4.7 kΩ) |
| **Lower** copper band (fly wire, 30 AWG) | 74AC14 pin 1 (1A) | The 74AC14 sits right behind the lower band, so this sensitive lead stays under 15 mm and doesn't pass the counter |
| Upper copper band (fly wire) | GND | |
| 74AC14 pin 2 (1Y) | 74AC14 pin 3 (2A) | The second gate buffers the oscillator from the counter |
| 74AC14 pin 4 (2Y) | 74HC4040 pin 10 (clock) | |
| 74HC4040 pin 11 (reset) | GND | Reset is active-high, so it must be tied low |
| 74HC4040 pin 13 (÷256) | Cable OUT through **1 kΩ** | Goes to ESP32 GPIO 34 (CH1) or 35 (CH2), which are input-only and count with PCNT |
| 74AC14 pins 5, 9, 11, 13 (unused inputs) | GND | CMOS inputs must never float |
| 74AC14 pin 7, 74HC4040 pin 8 | GND | |

At 8–15 MHz, ÷256 gives 31–59 kHz on the cable, which a 2 m cable carries easily. The firmware powers a channel, waits 10 ms, counts for 250 ms and powers it off again, as in the plan.

### Two changes from the plan, decided after the review

- **Buy the 74VHC4040 (same SOIC-16 pinout) if you can get it.** TI guarantees the 74HC4040 only up to about 13.5–17 MHz at 3.3 V, and the oscillator can reach about 17 MHz in dry soil with Rf 3.9 kΩ. The VHC part is specified for 3.3 V with a wide margin. If you can only get the 74HC4040, start with **Rf 4.7 kΩ** and check on the bench that the frequency in dry air stays under 12 MHz at 3.0 V.
- **Switch each channel's power with a P-MOSFET, not straight from the GPIO.** In the box, put an AO3401 (or any logic-level P-MOSFET in SOT-23) between the regulated 3.3 V and each channel's VCC_EN wire. Its gate gets a 10 kΩ pull-up to 3.3 V and goes to GPIO 25 / 26. **A LOW turns the channel on**, so the firmware's logic is inverted. A GPIO pin sags by 0.1–0.3 V under the chip's load, and the oscillator frequency moves with its supply, which would show up as a false moisture change.

## 3. Wiring through the probe

- **One 6-core shielded cable** (6 × 0.25 mm², about 6.0 mm OD, within PG7's 3–6.5 mm range) runs from the box gland `S2-CR` through the probe's top cap and down the top spacers to the **CH1** strip. Its cores are EN1, OUT1, EN2, OUT2, GND, GND. Connect the shield to GND **at the box end only**.
- Strip the cable's outer jacket about **20 mm above the CH1 cartridge** and run the cores loose from there. The cable has to move from the centre of the bore to its side over about 16 mm, which is too tight a bend for the whole cable.
- On the CH1 strip, EN1/OUT1/GND serve CH1. EN2, OUT2 and one GND continue as **3 silicone wires (26 AWG)**, about 140 mm long, down the solder side of CH1, through spacer A and onto the CH2 strip's top pads.

## 4. Build order

The 22 mm strips can't pass through the spacers' 20 mm bores, so every spacer has to go onto the wires **before** the solder joint that would trap it. This is the same order as `PRINT-GUIDE.md` section 8, where each step has more detail.

1. **Conduit and cap first.** Cut the conduit to **450 mm, ±2 mm, with a square end** and take the sharp outer edge off the top. Push the cap onto the empty conduit, drill a 2.5 mm pilot through its side hole, mark both, and take the cap off. Fit the PG7 gland body through the cap roof and screw its lock nut on from inside.
2. **Bands.** Stick 91 mm of copper tape on each band and push one end into each of the two tuck slits, one at each edge of the bare land. Lock them with epoxy.
3. **Strips.** Build both strips as in section 1, with all solder tails cut to 1.5 mm.
4. **Cable end.** Take the jacket off the probe end so the loose cores reach from 20 mm above CH1 down to the CH1 pads.
5. **Thread.** Push the cable's probe end in through the gland on the cap, out of the cap's open end, then through spacer **C2** (the end with the 1.5 mm chamfer towards the cap), then spacer **C1**.
6. **Solder.** Solder the cores to the CH1 strip. Thread **spacer A** onto the 3 wires for CH2 (about 140 mm), then solder them to the CH2 strip.
7. **Fit and wire.** Slide each strip into its cartridge, parts towards the bare land, and solder the band fly wires (lower band to pin 1, upper band to GND). Test both channels on the bench (the plan's bench test).
8. **Stack.** Glue the nose plug into the conduit (epoxy in its 2 grooves). Drop in spacer B (45 mm). Lower the chain in: CH2 cartridge, spacer A, CH1 cartridge, C1, C2, pushing gently with a dowel.
9. **Silica.** Push a thin 1 g silica gel sachet (about 15 × 20 mm, no more than 3 mm thick) into the top of C2's bore, beside the cable.
10. **Cap.** Grease the O-ring, push the cap on lined up with the marks, and tighten the gland. C2 stands 3 mm above the conduit end, inside the cap, and stops 4 mm under the gland's lock nut.
11. **Pin.** Fit **one M3 × 6 self-tapping screw with a sealing washer** (nylon or EPDM) on the flat spot face, with a dab of neutral-cure silicone on the thread. This screw sits above the O-ring, so the washer and silicone are what keep water out. **Don't use an M3 × 10**: it would reach into spacer C2 and could reach the wires. The M3 × 6's tip stops 0.4 mm short of C2, inside its 12 mm relief groove.
12. **Nose last.** With the cap pinned, turn the probe nose-up and fill the 3.5 mm breather with putty-type epoxy (runny epoxy would flow down onto CH2).

How much things can move: each strip has 1.4 mm of play inside its cartridge, and the whole stack can lift at most 4 mm before C2 meets the lock nut (6 mm on a conduit cut 2 mm long). If the cap won't seat, the conduit is too short: sand C2's top by the difference.

## 5. Not verified yet

- The SOP16→DIP16 adapter's row spacing (15.24 or 12.7) does not matter here, because the strip is perfboard. Its outline must be at most 21.5 × 17.5.
- The oscillator frequency and the Rf value need the bench test. The CAD only guarantees that the parts fit.
