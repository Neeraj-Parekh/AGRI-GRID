"""v2.4 field layout: plan view + side view of one AGRI-GRID node, with the
cable run for every gland. Writes renders/field_layout.png and returns the
cable table (also printed as JSON so the guide can quote it)."""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.environ.get("AGRI_CAD_OUT", "/mnt/project-files/agri-grid-cad")

# --- decisions (metres, soil surface = 0) ---------------------------------
BOX_GLAND_H = 0.70     # gland wall (box bottom) above soil: clear of +15 cm flood and splash
POST = (0.0, 0.0)
WELL_1A = (0.40, 0.00)  # 110 mm ultrasonic well
WELL_1B = (0.40, 0.30)  # 60 mm float well, 30 cm from 1A
PROBE_S2 = (0.40, -0.35)  # 32 mm C-ring probe, >= 30 cm from both wells
TOP_1A, TOP_1B, TOP_S2 = 0.37, 0.09, 0.19   # v2.4b: 1B cap top +9 cm puts the float's reach at -15.0 .. +4.7 cm
#   # 1A rim +37 cm: face 2 mm under the rim stays >= 30 cm over +5 cm water   # tops above soil (S2: conduit 0.15 + cap 0.04)
LOW_WATER = -0.15
SLACK = 0.30           # drip loop + service loop
S2_INSIDE = 0.19 + 0.073   # cap top down to the CH1 cable pads (CH1 top -65 mm, pads 8 mm lower)


def run(target, top, extra=0.0):
    dx = ((target[0] - POST[0]) ** 2 + (target[1] - POST[1]) ** 2) ** 0.5
    return round(max(BOX_GLAND_H - top, 0.0) + dx + SLACK + extra, 2)


def cable_table():
    rows = [
        ("1A-US", "JSN-SR04T transducer coax", run(WELL_1A, TOP_1A), 2.5, "fixed 2.5 m lead, coil the spare at the post"),
        ("1A-TA", "DS18B20 air probe", run(WELL_1A, TOP_1A, 0.05), 2.0, "buy the 2 m probe"),
        ("1A-TW", "DS18B20 water probe", run(WELL_1A, TOP_1A, TOP_1A - LOW_WATER + 0.10), 2.0,
         "the 1 m probe is too short: it must reach 10 cm below the lowest water"),
        ("1B-RD", "reed ladder, 2-core shielded", run(WELL_1B, TOP_1B, 0.05), 2.0, "cut 2 m"),
        ("S2-CR", "C-ring probe, 6-core shielded", run(PROBE_S2, TOP_S2, S2_INSIDE), 2.0, "cut 2 m, thread the cap and gland first"),
        ("PUMP", "relay to 12 V pump, 2-core 0.75 mm2", None, None, "length depends on where the pump sits"),
        ("DC-IN", "solar panel / charger, 2-core 0.75 mm2", 1.0, 1.5, "panel on the same post, above the box"),
    ]
    return [{"gland": g, "what": w, "needed_m": n, "buy_m": b, "note": t} for g, w, n, b, t in rows]


def main():
    tab = cable_table()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 8.0), gridspec_kw={"width_ratios": [1, 1.25]})
    # plan view
    a1.add_patch(Rectangle((-0.06, -0.07), 0.065, 0.14, color="tab:gray", alpha=0.6))
    a1.add_patch(Circle(POST, 0.016, color="k"))
    a1.text(-0.10, 0.10, "post + box\n(glands down,\nlid facing the path)", fontsize=8, ha="left")
    for (x, y), d, lab, col in ((WELL_1A, 0.110, "1A ultrasonic well\n110 mm", "tab:blue"),
                                (WELL_1B, 0.060, "1B float well\n60 mm", "tab:cyan"),
                                (PROBE_S2, 0.032, "S2 C-ring probe\n32 mm", "tab:green")):
        a1.add_patch(Circle((x, y), d / 2.0, color=col, alpha=0.7))
        a1.annotate(lab, (x, y), (x + 0.10, y), fontsize=8, va="center", arrowprops=dict(arrowstyle="-", lw=0.5))
        a1.plot([POST[0], x], [POST[1], y], "k:", lw=0.8)
    a1.annotate("", WELL_1A, WELL_1B, arrowprops=dict(arrowstyle="<->", lw=0.8))
    a1.text(0.43, 0.15, "30 cm", fontsize=8)
    a1.annotate("", WELL_1A, PROBE_S2, arrowprops=dict(arrowstyle="<->", lw=0.8))
    a1.text(0.43, -0.18, "35 cm", fontsize=8)
    a1.text(0.15, 0.03, "40 cm", fontsize=8)
    a1.add_patch(Rectangle((-0.12, -0.45), 0.85, 0.90, fill=False, ls="--", lw=0.8, color="tab:red"))
    a1.text(-0.11, -0.43, "whole node fits in < 1 m: one Sentinel-1 10 m pixel", fontsize=8, color="tab:red")
    a1.set_aspect("equal"); a1.set_xlim(-0.15, 0.85); a1.set_ylim(-0.50, 0.50)
    a1.set_title("Plan view (m): every hole >= 30 cm from the next", fontsize=10)
    a1.grid(alpha=0.3)
    # side view (looking north): x = distance from post, z = height
    a2.axhspan(-0.5, 0.0, color="saddlebrown", alpha=0.25)
    a2.axhspan(0.0, 0.05, color="tab:blue", alpha=0.15)
    a2.axhline(LOW_WATER, color="tab:blue", ls="--", lw=0.8)
    a2.text(0.04, LOW_WATER - 0.08, "AWD low\nwater -15 cm", fontsize=8, color="tab:blue")
    a2.text(0.47, 0.07, "flooded +5 cm", fontsize=8, color="tab:blue")
    a2.plot([0, 0], [-0.60, 1.00], color="k", lw=3)
    a2.add_patch(Rectangle((0.02, BOX_GLAND_H), 0.07, 0.211, color="tab:gray", alpha=0.7))
    a2.text(0.11, BOX_GLAND_H + 0.08, "enclosure, 211 mm tall,\nhung glands-down,\nbottom 70 cm above soil", fontsize=8)
    a2.add_patch(Rectangle((WELL_1A[0] - 0.055, -0.33), 0.11, 0.33 + TOP_1A, color="tab:blue", alpha=0.35))
    a2.add_patch(Rectangle((WELL_1A[0] - 0.06, TOP_1A - 0.018), 0.12, 0.04, color="tab:blue"))
    a2.text(WELL_1A[0] + 0.07, TOP_1A, "1A cap: transducer >= 30 cm\nabove the highest water", fontsize=8)
    for k, (lab, x0) in enumerate((("1A-US/TA/TW", WELL_1A[0]),)):
        a2.plot([0.06, 0.06, x0, x0], [BOX_GLAND_H, TOP_1A + 0.10, TOP_1A + 0.10, TOP_1A + 0.02], "k-", lw=1)
    a2.plot([WELL_1A[0] - 0.045, WELL_1A[0] - 0.045], [TOP_1A, LOW_WATER - 0.10], color="tab:orange", lw=1.2)
    a2.text(WELL_1A[0] - 0.04, -0.33, "water DS18B20\nclipped to the wall", fontsize=7, color="tab:orange", ha="center")
    # S2 probe (drawn beside, true depth)
    xs2 = 0.75
    a2.add_patch(Rectangle((xs2 - 0.016, -0.30), 0.032, 0.30 + 0.15, color="tab:green", alpha=0.35))
    for zc in (-0.10, -0.20):
        a2.add_patch(Rectangle((xs2 - 0.02, zc - 0.035), 0.04, 0.07, color="tab:green"))
    a2.text(xs2 + 0.03, -0.10, "CH1 -10 cm", fontsize=8)
    a2.text(xs2 + 0.03, -0.20, "CH2 -20 cm", fontsize=8)
    a2.text(xs2 - 0.02, 0.22, "S2 (35 cm\nbehind 1A)", fontsize=8, ha="center")
    a2.set_xlim(-0.1, 0.95); a2.set_ylim(-0.6, 1.0); a2.set_aspect("equal")
    a2.set_title("Side view (m): cables down the post, across a tie-bar, drip loop at each gland", fontsize=10)
    a2.grid(alpha=0.3)
    txt = "\n".join(f"{r['gland']:6s} {r['what']:40s} " + (f"need {r['needed_m']:.2f} m  buy {r['buy_m']:.1f} m"
                     if r['needed_m'] else r['note']) for r in tab)
    fig.tight_layout(rect=(0, 0.16, 1, 1))
    fig.text(0.05, 0.02, "Cable per gland (run = drop to the well top + distance + 0.30 m drip/service loop)\n" + txt,
             fontsize=9, family="monospace", va="bottom", bbox=dict(facecolor="white", lw=0.5))
    os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
    fig.savefig(os.path.join(OUT, "renders", "field_layout.png"), dpi=110)
    print(json.dumps(tab, indent=1))
    return tab


if __name__ == "__main__":
    main()
