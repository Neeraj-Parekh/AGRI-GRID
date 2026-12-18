"""Perfboard (2.54 mm) version of the NODE-A1 mainboard, through-hole parts only.
Board: 90 x 70 mm perfboard (35 x 27 holes). Holes are (col, row), row 0 at top.
Modules (DS3231 ZS-042 RTC, microSD SPI module, opto-relay) plug into male headers
with Dupont leads and screw onto the enclosure bosses, as the v2.3 enclosure intends.
Writes: perf_top.png (parts side), perf_bottom.png (wiring side, mirrored),
perf_wiring.md (one line per wire link), BOM_perfboard.csv.
"""
import sys, csv, collections, itertools
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import design as D

COLS, ROWS = 35, 27
P = []   # (ref, kind, value, {(c, r): net}, note, body (c0, r0, c1, r1) or None)

def add(ref, kind, value, pins, note="", body=None):
    P.append((ref, kind, value, pins, note, body))

# ---- ESP32 DevKit V1 30-pin in two 1x15 female headers (rows 2 and 12 = 25.4 mm)
for row, nets, ref in ((2, D.DK_A, "XA"), (12, D.DK_B, "XB")):
    add(ref, "socket", "1x15 female", {(17 - i, row): (n or f"NC_{ref}{i+1}") for i, n in enumerate(nets)},
        "DevKit pin 1 (EN / D23) at col 17, USB end at col 3")
# ---- resistors under the DevKit (lie flat, 0.4 in = 4 holes, rows 5..9)
under = [("R2", "2.2k", "ECHO_5V", "ECHO_3V", "echo divider top"),
         ("R3", "3.3k", "ECHO_3V", "GND", "echo divider bottom (3.0 V max)"),
         ("R1", "4.7k", "+3V3", "DQ", "DS18B20 pull-up"),
         ("R4", "1k", "REED_W", "REED_ADC", "reed series"),
         ("R5", "1M", "REED_ADC", "GND", "reed pull-down: 1M, NOT 100k"),
         ("R6", "100k 1%", "VBATP", "VBAT_ADC", "battery divider top"),
         ("R7", "33k 1%", "VBAT_ADC", "GND", "battery divider bottom"),
         ("R11", "100R", "OUT1", "PCNT1", "probe 1 series"),
         ("R12", "100k", "PCNT1", "GND", "probe 1 pull-down"),
         ("R16", "100R", "OUT2", "PCNT2", "probe 2 series"),
         ("R17", "100k", "PCNT2", "GND", "probe 2 pull-down"),
         ("R18", "10k", "+3V3", "RELAY", "relay OFF at boot"),
         ("R19", "10k", "+3V3", "SD_CS", "GPIO5 strap HIGH")]
for i, (ref, val, a, b, note) in enumerate(under):
    c = 4 + i
    add(ref, "res", val, {(c, 5): a, (c, 9): b}, note, (c - 0.3, 5, c + 0.3, 9))
add("C2", "cer", "100nF", {(7, 10): "REED_ADC", (8, 10): "GND"}, "reed ADC filter")
add("C3", "cer", "100nF", {(9, 10): "VBAT_ADC", (10, 10): "GND"}, "VBAT ADC filter")
add("C9", "cer", "100nF", {(18, 13): "+3V3", (19, 13): "GND"}, "3V3 decoupling")
# ---- power: J1 -> PTC -> 1N5819 -> K7805 SIP-3 buck -> +5V
add("F1", "ptc", "PTC 0.5A", {(1, 22): "BAT_IN", (3, 22): "BAT_F"}, "radial PTC, 0.5 A hold (RXEF050)", (0.6, 21.6, 3.4, 22.4))
add("D1", "diode", "1N5819", {(3, 20): "BAT_F", (7, 20): "VBATP"}, "reverse-polarity, band toward col 7", (3, 19.7, 7, 20.3))
add("U3", "sip3", "K7805-1000R3", {(6, 17): "VBATP", (7, 17): "GND", (8, 17): "+5V"}, "5 V switching regulator, pin 1 = +Vin", (5.6, 16.5, 8.4, 17.5))
add("C10", "elec", "10uF 25V", {(4, 17): "VBATP", (4, 18): "GND"}, "buck input, + at row 17", (3.4, 16.4, 4.6, 18.6))
add("C11", "elec", "22uF 16V", {(10, 17): "+5V", (10, 18): "GND"}, "buck output", (9.4, 16.4, 10.6, 18.6))
add("C1", "elec", "100uF 16V", {(12, 17): "+5V", (12, 18): "GND"}, "ultrasonic burst reserve", (11.2, 16.2, 12.8, 18.8))
add("C12", "cer", "100nF", {(14, 17): "+5V", (14, 18): "GND"}, "")
add("D2", "led", "LED 3mm", {(16, 17): "+5V", (16, 18): "LED_K"}, "power LED, long leg row 17")
add("R26", "res", "2.2k", {(17, 18): "LED_K", (21, 18): "GND"}, "LED resistor", (17, 17.7, 21, 18.3))
# ---- probe power switches: PNP high side (BC557), GPIO LOW = probe ON (same as AO3401 logic)
for ch, r0 in ((1, 13), (2, 18)):
    q, rb, rp, rbl, cc = (("Q2", "R8", "R10", "R9", "C4") if ch == 1 else ("Q3", "R13", "R15", "R14", "C5"))
    vp, b = f"VP{ch}", f"B{ch}"
    add(q, "to92", "BC557B", {(28, r0): vp, (29, r0): b, (30, r0): "+3V3"}, "TO-92 flat face toward row 0: C-B-E", (27.6, r0 - 0.5, 30.4, r0 + 0.4))
    add(rb, "res", "1k", {(23, r0 + 1): f"EN{ch}_G", (27, r0 + 1): b}, f"base resistor from GPIO{25 if ch == 1 else 26}", (23, r0 + 0.7, 27, r0 + 1.3))
    add(rp, "res", "10k", {(23, r0 + 2): b, (27, r0 + 2): "+3V3"}, "base pull-up: probe OFF at boot", (23, r0 + 1.7, 27, r0 + 2.3))
    add(rbl, "res", "10k", {(23, r0 + 3): vp, (27, r0 + 3): "GND"}, "rail bleed", (23, r0 + 2.7, 27, r0 + 3.3))
    add(cc, "cer", "1uF", {(29, r0 + 2): vp, (30, r0 + 2): "GND"}, "probe rail decoupling")
# ---- field terminals, KF301 5.08 mm (2 holes per pin), row 25 = cable side
tb = [("J1", ["BAT_IN", "GND"], 1, "BATT 2S 7.4V"), ("J4", ["+5V", "TRIG", "ECHO_5V", "GND"], 5, "JSN-SR04T"),
      ("J2", ["+3V3", "DQ", "GND"], 13, "DS18B20 air"), ("J3", ["+3V3", "DQ", "GND"], 19, "DS18B20 water"),
      ("J5", ["+3V3", "REED_W", "GND"], 25, "reed ladder")]
for ref, nets, c0, lab in tb:
    pins = {(c0 + 2 * i, 25): n for i, n in enumerate(nets)}
    add(ref, "tb", lab, pins, "KF301 5.08 mm screw terminal", (c0 - 0.9, 24.0, c0 + 2 * (len(nets) - 1) + 0.9, 26.6))
add("J6", "tb", "VWC probe", {(33, 12 + 2 * i): n for i, n in enumerate(["VP1", "OUT1", "VP2", "OUT2", "GND", "GND"])},
    "KF301 x3 (2P), wire entry toward right edge", (32.4, 11.1, 34.6, 22.9))
# ---- module headers (male 2.54), modules on Dupont leads
hdr = [("H1", ["+3V3", "GND", "SDA", "SCL"], 1, "DS3231 ZS-042 (VCC GND SDA SCL)"),
       ("H2", ["GND", "+5V", "MISO", "MOSI", "SCK", "SD_CS"], 3, "microSD module (GND VCC MISO MOSI SCK CS)"),
       ("H3", ["+5V", "RELAY", "GND"], 5, "opto-relay (VCC IN GND)"),
       ("H4", ["+3V3", "SDA", "SCL", "IO32", "IO33", "GND"], 7, "expansion")]
for ref, nets, r, note in hdr:
    add(ref, "hdr", f"1x{len(nets)} male", {(26 + i, r): n for i, n in enumerate(nets)}, note,
        (25.6, r - 0.4, 26 + len(nets) - 0.6, r + 0.4))

# ---------------------------------------------------------------- checks
occ = {}
for ref, kind, val, pins, note, body in P:
    for h, n in pins.items():
        c, r = h
        assert 0 <= c < COLS and 0 <= r < ROWS, (ref, h)
        assert h not in occ, f"hole {h} used by {occ[h]} and {ref}"
        occ[h] = ref
nets = collections.defaultdict(list)
for ref, kind, val, pins, note, body in P:
    for h, n in pins.items():
        if not n.startswith("NC_"):
            nets[n].append((ref, h))
single = [n for n, v in nets.items() if len(v) < 2]
assert not single, f"nets with one pin: {single}"
# antenna area must stay empty: cols 18-23, rows 3-11
for (c, r), ref in occ.items():
    assert not (18 <= c <= 23 and 3 <= r <= 11), f"{ref} in antenna area at {(c, r)}"

def mst(pts):
    """Prim's minimum spanning tree on Manhattan distance -> list of links."""
    done, links = [pts[0]], []
    rest = pts[1:]
    while rest:
        best = min(((a, b) for a in done for b in rest),
                   key=lambda ab: abs(ab[0][1][0] - ab[1][1][0]) + abs(ab[0][1][1] - ab[1][1][1]))
        links.append(best); done.append(best[1]); rest.remove(best[1])
    return links

LINKS = {n: mst(v) for n, v in nets.items()}

# ---------------------------------------------------------------- outputs
COL = collections.defaultdict(lambda: "#7f7f7f", {"GND": "#222222", "+3V3": "#d62728", "+5V": "#ff7f0e",
      "VBATP": "#8c564b", "BAT_IN": "#8c564b", "BAT_F": "#8c564b"})
PAL = ["#1f77b4", "#2ca02c", "#9467bd", "#17becf", "#bcbd22", "#e377c2", "#1f4e79", "#006400", "#4b0082"]
for i, n in enumerate(sorted(n for n in nets if n not in COL)):
    COL[n] = PAL[i % len(PAL)]

def draw(path, bottom):
    fig, ax = plt.subplots(figsize=(13, 10.4), dpi=150)
    ax.set_xlim(-1.5, COLS + 0.5); ax.set_ylim(ROWS + 0.5, -1.8); ax.set_aspect("equal"); ax.axis("off")
    if bottom: ax.invert_xaxis()
    ax.add_patch(Rectangle((-0.9, -0.9), COLS + 0.8, ROWS + 0.8, fc="#f3e6c4", ec="#8a6d3b", lw=1.5))
    for c in range(COLS):
        for r in range(ROWS):
            ax.add_patch(Circle((c, r), 0.13, fc="white", ec="#b59b6a", lw=0.4))
    ax.add_patch(Rectangle((17.6, 2.6), 6.0, 9.0, fc="none", ec="#c00", ls="--", lw=1))
    ax.text(20.6, 7, "KEEP CLEAR\nESP32 antenna", ha="center", va="center", fontsize=7, color="#c00")
    ax.add_patch(Rectangle((1.3, 1.45), 22.4, 11.1, fc="none", ec="#1f4e79", ls=":", lw=1))
    ax.text(12, 0.6, "ESP32 DevKit V1 (51.8 x 28.2 mm) sits here on the sockets (USB end left)", ha="center", fontsize=7, color="#1f4e79")
    for c in range(0, COLS, 5):
        ax.text(c, -1.4, str(c), ha="center", fontsize=6, color="#555")
    for r in range(0, ROWS, 5):
        ax.text(-1.3, r, str(r), va="center", fontsize=6, color="#555")
    if bottom:
        for n, links in LINKS.items():
            for (ra, a), (rb, b) in links:
                (ca, rra), (cb, rrb) = a, b
                ax.plot([ca, cb], [rra, rrb], color=COL[n], lw=1.6 if n in ("GND", "+3V3", "+5V") else 1.2,
                        solid_capstyle="round", alpha=0.9)
        for (c, r), ref in occ.items():
            ax.add_patch(Circle((c, r), 0.26, fc="#c0c0c0", ec="#555", lw=0.5))
        ax.set_title("NODE-A1 perfboard: WIRING SIDE (mirrored, as you see it when soldering).  "
                     "Each line is one insulated wire link (colour = net); see perf_wiring.md.", fontsize=9)
    else:
        for ref, kind, val, pins, note, body in P:
            if body:
                c0, r0, c1, r1 = body
                ax.add_patch(Rectangle((c0, r0), c1 - c0, r1 - r0, fc="#dfe9f5", ec="#1f4e79", lw=0.8, alpha=0.9))
            for (c, r), n in pins.items():
                ax.add_patch(Circle((c, r), 0.27, fc="#c0c0c0", ec="#333", lw=0.6))
            cs = [h[0] for h in pins]; rs = [h[1] for h in pins]
            if kind == "socket":
                ax.text(min(cs) - 0.6, rs[0], ref, ha="right", va="center", fontsize=7, weight="bold")
                for (c, r), n in pins.items():
                    ax.text(c, r + (-0.55 if r == 2 else 0.75), n.replace("NC_XA", "").replace("NC_XB", "") if not n.startswith("NC_") else "-",
                            ha="center", va="center", fontsize=4.2, rotation=90, color="#333")
            elif kind == "res" and min(cs) == max(cs):
                ax.text(cs[0], 7, f"{ref}\n{val}", ha="center", va="center", fontsize=4.6, rotation=90)
            else:
                ax.text(sum(cs) / len(cs), min(rs) - 0.55, f"{ref} {val}", ha="center", va="bottom", fontsize=5.2)
            if kind in ("tb", "hdr"):
                for (c, r), n in pins.items():
                    if ref == "J6":
                        ax.text(c - 0.5, r, n, ha="right", va="center", fontsize=5)
                    else:
                        ax.text(c, r + (0.75 if kind == "hdr" else -1.25), n, ha="center", va="center", fontsize=4.6,
                                rotation=90 if kind == "hdr" else 0)
        ax.set_title("NODE-A1 perfboard: PARTS SIDE  (90 x 70 mm, 2.54 mm grid, col/row numbers on the edges)", fontsize=9)
    fig.savefig(path, bbox_inches="tight"); plt.close(fig)

out = sys.argv[1]
draw(f"{out}/perf_top.png", False)
draw(f"{out}/perf_bottom.png", True)
with open(f"{out}/perf_wiring.md", "w") as f:
    f.write("# NODE-A1 perfboard wiring list\n\nHoles are (col, row) as numbered on perf_top.png; row 0 is the top edge.\n"
            "Each line is one wire link on the back. Use bare tinned wire only for links between neighbouring holes; use insulated\n"
            "wire (30 AWG wire-wrap or thin hook-up wire) for every other link. Power nets (GND, +3V3, +5V) first.\n\n")
    order = ["GND", "+3V3", "+5V", "BAT_IN", "BAT_F", "VBATP"] + sorted(n for n in nets if n not in
             ("GND", "+3V3", "+5V", "BAT_IN", "BAT_F", "VBATP"))
    nl = 0
    for n in order:
        f.write(f"\n## {n}  ({len(nets[n])} pins)\n\n")
        for (ra, a), (rb, b) in LINKS[n]:
            nl += 1
            f.write(f"- {ra} {a}  to  {rb} {b}\n")
    f.write(f"\nTotal: {len(nets)} nets, {nl} links.\n")
with open(f"{out}/BOM_perfboard.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Qty", "Refs", "Value", "Kind", "Note"])
    g = collections.OrderedDict()
    for ref, kind, val, pins, note, body in P:
        g.setdefault((val, kind), []).append((ref, note))
    for (val, kind), v in g.items():
        w.writerow([len(v), " ".join(r for r, _ in v), val, kind, v[0][1]])
print("parts", len(P), "nets", len(nets), "links", sum(len(l) for l in LINKS.values()))
