"""Draw readable schematics for the AGRI-GRID boards with schemdraw.

Every net name matches design.py, so the drawing, the PCB and the perfboard
wiring list all use the same names.
"""
import sys
import schemdraw
import schemdraw.elements as elm
import schemdraw.logic as logic
import matplotlib
matplotlib.use("Agg")

schemdraw.config(fontsize=10, lw=1.1)


def lab(d, text, at, loc="right", color="#1f4e79"):
    return d.add(elm.Label().at(at).label(text, loc=loc, color=color))


def gnd(d, at):
    d.add(elm.Ground().at(at))


def power_sheet(path):
    with schemdraw.Drawing(file=path, show=False, dpi=170) as d:
        d.add(elm.Label().at((0, 8.5)).label("SHEET 1  POWER  (NODE-A1 mainboard)", loc="right", fontsize=13))
        # battery terminal
        j1 = d.add(elm.Battery().up().at((0, 0)).label("J1  2S2P 18650\n6.0-8.4 V", loc="left"))
        gnd(d, j1.start)
        d.add(elm.Line().right(1).at(j1.end))
        f1 = d.add(elm.Fuse().right().label("F1 PTC\n0.5 A hold", loc="top"))
        q1 = d.add(elm.PFet().right().anchor("drain").label("Q1 AO3401A\nreverse-polarity", loc="bottom", ofst=(0, -0.6)))
        # gate
        d.add(elm.Line().down(1.2).at(q1.gate))
        d.add(elm.Resistor().down().label("R25 100k", loc="top"))
        gnd(d, d.here)
        d.add(elm.Line().right(1.8).at(q1.source))
        node = d.here
        d.add(elm.Dot())
        lab(d, "VBATP", node, loc="top")
        d.add(elm.Line().right(1.4).at(node))
        d.add(elm.Dot())
        d.add(elm.Capacitor().down().label("C10\n10 uF", loc="bottom"))
        gnd(d, d.here)
        d.add(elm.Line().right(3.6).at(node))
        u3 = d.add(elm.Ic(pins=[elm.IcPin(name="VIN", side="left"), elm.IcPin(name="GND", side="bot"),
                                elm.IcPin(name="VOUT", side="right")],
                          size=(3.4, 2.2))
                   .anchor("VIN"))
        d.add(elm.Label().at((u3.center[0], u3.center[1] + 1.7)).label("U3  5 V buck (SIP-3)\nK7805-1000R3 or Pololu D24V5F5", loc="center", fontsize=9))
        gnd(d, u3.GND)
        d.add(elm.Line().right(1).at(u3.VOUT))
        v5 = d.here
        d.add(elm.Dot())
        lab(d, "+5V", v5, loc="top")
        d.add(elm.Capacitor().down().at(v5).label("C11 22 uF\nC1 100 uF\nC12 100 nF", loc="bottom"))
        gnd(d, d.here)
        d.add(elm.Line().right(2.5).at(v5))
        d.add(elm.LED().down().label("D1 PWR", loc="bottom"))
        d.add(elm.Resistor().down().label("R26 2.2k", loc="bottom"))
        gnd(d, d.here)
        d.add(elm.Line().right(2.0).at((v5[0] + 2.5, v5[1])))
        lab(d, "to DevKit VIN, J4 pin 1, J7 pin 1", d.here, loc="right")
        # battery divider, drawn on its own and joined by the net name VBATP
        bx, by = node[0] + 15.0, -1.0
        lab(d, "VBATP", (bx, by), loc="left")
        d.add(elm.Resistor().right().at((bx, by)).label("R6 100k 1%", loc="top"))
        vb = d.here
        d.add(elm.Dot())
        d.add(elm.Resistor().down().at(vb).label("R7 33k 1%", loc="bottom"))
        gnd(d, d.here)
        d.add(elm.Line().right(1.8).at(vb))
        d.add(elm.Capacitor().down().label("C3 100 nF", loc="bottom"))
        gnd(d, d.here)
        d.add(elm.Line().right(1.0).at((vb[0] + 1.8, vb[1])))
        lab(d, "VBAT_ADC -> GPIO39 (8.4 V -> 2.08 V)", d.here, loc="right")
        # 3V3 note
        d.add(elm.Label().at((0, -6.8)).label(
            "+3V3 comes from the DevKit's own 3.3 V regulator (pin 3V3). It feeds DS3231, microSD, DS18B20, reed ladder and both probe switches.",
            loc="right", fontsize=9))


def esp_sheet(path):
    with schemdraw.Drawing(file=path, show=False, dpi=170) as d:
        d.add(elm.Label().at((0, 12.5)).label("SHEET 2  ESP32 DevKit V1 + SENSOR INTERFACES  (NODE-A1 mainboard)", loc="right", fontsize=13))
        pins_l = ["VP/36 REED_ADC", "VN/39 VBAT_ADC", "34 PCNT1", "35 PCNT2", "32 IO32", "33 IO33",
                  "25 EN1_G", "26 EN2_G", "27 RELAY", "GND", "VIN +5V"]
        pins_r = ["23 MOSI", "22 SCL", "21 SDA", "19 MISO", "18 SCK", "5 SD_CS", "17 ECHO_3V",
                  "16 TRIG", "4 DQ", "GND", "3V3 +3V3"]
        ic = d.add(elm.Ic(pins=[elm.IcPin(name=n, side="left") for n in pins_l] +
                               [elm.IcPin(name=n, side="right") for n in pins_r],
                          size=(5.2, 7.5), label="ESP32 DevKit V1\n(30-pin, socketed)").at((6, 3)))
        x0, x1 = 6, 6 + 5.2
        # interface blocks as text tables, next to the IC (net names are the wiring truth)
        left = [
            "J5 REED LADDER: 3V3 | REED_W | GND",
            "   REED_W -R4 1k- REED_ADC ; R5 1M + C2 100nF to GND",
            "   (1M, not 100k: 100k loads the ladder and shifts readings",
            "    by up to 2 reed steps; see review)",
            "J6 PROBE: VP1 | OUT1 | VP2 | OUT2 | GND | GND",
            "   Q2/Q3 AO3401A: S=+3V3, D=VPn, G=ENn_G",
            "   R8/R13 10k gate pull-up (probe OFF at boot)",
            "   R9/R14 10k bleed, C4/C5 1uF on VPn",
            "   OUTn -R11/R16 100R- PCNTn ; R12/R17 100k to GND",
            "J7 RELAY: +5V | RELAY | GND ; R18 10k pull-up to 3V3",
            "J8 EXP: 3V3 | SDA | SCL | IO32 | IO33 | GND",
        ]
        right = [
            "J4 ULTRASONIC: +5V | TRIG | ECHO_5V | GND",
            "   ECHO_5V -R2 2.2k- ECHO_3V -R3 3.3k- GND (3.00 V max)",
            "   C1 100uF + C12 100nF on +5V near J4",
            "J2/J3 DS18B20: 3V3 | DQ | GND ; R1 4.7k DQ pull-up",
            "U2 DS3231SN: VCC=3V3, GND, VBAT=BT1 CR2032,",
            "   SDA/SCL with R20/R21 4.7k ; pins 5-12 to GND ; C6 100nF",
            "J10 microSD (SPI): CS=SD_CS(2) MOSI(3) VDD(4) SCK(5)",
            "   GND(6) MISO(7) ; R19 10k CS pull-up (GPIO5 strap HIGH)",
            "   R22-R24 10k pull-ups on MISO, DAT1, DAT2 ; C7 10uF, C8 100nF",
        ]
        for i, t in enumerate(left):
            d.add(elm.Label().at((-11.5, 9.8 - i * 0.62)).label(t, loc="right", fontsize=8.5))
        for i, t in enumerate(right):
            d.add(elm.Label().at((x1 + 3.2, 9.8 - i * 0.62)).label(t, loc="right", fontsize=8.5))
        d.add(elm.Label().at((-11.5, -5.4)).label(
            "Pin map = node_a1_esp32_espnow_sender.ino v2.3. Unused DevKit pins (EN, 14, 12, 13, TX0, RX0, 2, 15) are left open.",
            loc="right", fontsize=9))


def osc_sheet(path):
    with schemdraw.Drawing(file=path, show=False, dpi=170) as d:
        d.add(elm.Label().at((0, 3.6)).label("SHEET 3  OSC probe board (one per cartridge)", loc="right", fontsize=13))
        d.add(elm.Line().right(1.0).at((0, 1.5)))
        lab(d, "P1 VIN (switched 3V3)", (0, 1.5), loc="left")
        d.add(elm.Resistor().right().label("R4 10R", loc="top"))
        vcc = d.here
        d.add(elm.Dot()); lab(d, "VCC", vcc, loc="top")
        d.add(elm.Capacitor().down(1.6).at(vcc).label("C3 1uF\nC1, C2 100nF\n(at each IC)", loc="bottom"))
        gnd(d, d.here)
        # oscillator
        sense = (1.0, -4.0)
        lab(d, "P4 SENSE (active band)", sense, loc="left")
        d.add(elm.Line().right(1.5).at(sense))
        n1 = d.here
        d.add(elm.Dot())
        d.add(elm.Capacitor().down().at(n1).label("C_probe\n(soil, 20-40 pF)", loc="bottom"))
        d.add(elm.Ground())
        d.add(elm.Line().right(0.8).at(n1))
        g1 = d.add(logic.SchmittNot().right().label("U1A 74AC14\npin 1 -> 2", loc="bottom", ofst=(0, -0.3)))
        n2 = d.here
        d.add(elm.Dot())
        d.add(elm.Line().up(1.6).at(n2))
        d.add(elm.Resistor().left().tox(n1[0]).label("R1 R_f 2.2k (VHC) / 4.7k (HC)", loc="top"))
        d.add(elm.Line().down(1.6))
        d.add(elm.Line().right(0.8).at(n2))
        d.add(logic.SchmittNot().right().label("U1B\npin 3 -> 4", loc="bottom", ofst=(0, -0.3)))
        d.add(elm.Resistor().right().label("R2 47R", loc="top"))
        cnt = d.add(elm.Ic(pins=[elm.IcPin(name="CP (10)", side="left"), elm.IcPin(name="MR (11)", side="bot"),
                                 elm.IcPin(name="Q8 /256 (13)", side="right")],
                           size=(4.6, 2.0)).anchor("CP (10)"))
        d.add(elm.Label().at((cnt.center[0], cnt.center[1] + 1.4)).label("U2 74VHC4040 (or 74HC4040)", loc="center", fontsize=10))
        gnd(d, cnt["MR (11)"])
        d.add(elm.Line().right(0.6).at(cnt["Q8 /256 (13)"]))
        d.add(elm.Resistor().right().label("R3 1k", loc="top"))
        lab(d, "P2 OUT -> mainboard PCNT", d.here, loc="right")
        d.add(elm.Label().at((0, -9.3)).label(
            "P5/P6 GND: guard bands. Unused 74AC14 inputs (5, 9, 11, 13) to GND. C4 (DNP) optional trim cap on SENSE.\n"
            "f ~ 1/(k R_f C): 2.2k with 25-40 pF gives about 11-16 MHz; /256 -> 43-63 kHz into the ESP32 PCNT.",
            loc="right", fontsize=9))


if __name__ == "__main__":
    out = sys.argv[1]
    power_sheet(f"{out}/sch1_power.png")
    esp_sheet(f"{out}/sch2_esp32_interfaces.png")
    osc_sheet(f"{out}/sch3_osc_probe.png")
    print("ok")
