"""v2.4: cross-sections of the S2 cartridge with the oscillator strip, parts and
cable inside, to check the fit by eye (writes renders/carrier_sections.png)."""
import os, sys, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agri_grid_cad as A

OUT = os.environ.get("AGRI_CAD_OUT", "/mnt/project-files/agri-grid-cad")


def section_xy(shape, z):
    pl = cq.Face.makePlane(200, 200, basePnt=cq.Vector(0, 0, z), dir=cq.Vector(0, 0, 1))
    sec = shape.val().intersect(cq.Workplane("XY").add(pl.extrude(cq.Vector(0, 0, 0.001))).val()) \
        if False else shape.section(z).val() if hasattr(shape, "section") else None
    return sec


def plot_slice(ax, solids, z, title):
    for name, sol, col in solids:
        try:
            sl = sol.intersect(cq.Workplane("XY").workplane(offset=z - 0.05).rect(80, 80).extrude(0.1))
            for f in sl.faces(">Z").vals():
                for w in [f.outerWire()] + f.innerWires():
                    pts = [w.positionAt(t / 120.0) for t in range(121)]
                    ax.plot([p.x for p in pts], [p.y for p in pts], color=col, lw=1.0)
                if name == "cartridge":
                    continue
                pts = [f.outerWire().positionAt(t / 120.0) for t in range(121)]
                ax.fill([p.x for p in pts], [p.y for p in pts], color=col, alpha=0.25)
        except Exception as e:
            pass
    th = [i * 2 * math.pi / 200 for i in range(201)]
    ax.plot([A.CONDUIT_ID / 2 * math.cos(t) for t in th], [A.CONDUIT_ID / 2 * math.sin(t) for t in th], "k--", lw=0.7)
    ax.set_aspect("equal"); ax.set_xlim(-16, 16); ax.set_ylim(-16, 16)
    ax.set_title(title, fontsize=9); ax.grid(alpha=0.3)
    ax.set_xlabel("x mm (+X = parts side, C-ring land)"); ax.set_ylabel("y mm")


def main():
    cart = A.make_cring_cartridge()
    env = A.carrier_envelopes()
    cols = {"board": "tab:green", "adapter14": "tab:red", "ic14": "k", "adapter16": "tab:red", "ic16": "k",
            "passives_low": "tab:orange", "wire_pads": "tab:orange", "pin_tails": "tab:purple",
            "passive_tails": "tab:purple"}
    sols = [("cartridge", cart, "tab:blue")] + [(n, s, cols[n]) for n, s in env]
    cable = A.cyl(A.CH2_BUNDLE_D, 70, 0, A.CABLE6_X, 0)
    cable6 = A.cyl(A.CABLE6_OD, 8, 62, A.CABLE6_X, 0)
    sols += [("bundle", cable, "tab:brown"), ("cable6", cable6, "tab:gray")]
    fig, axs = plt.subplots(1, 4, figsize=(18, 5))
    for ax, z, t in zip(axs, (8.0, 22.9, 46.75, 64.0),
                        ("z 8: Rf, caps, resistors", "z 22.9: 74AC14 on SOP14 board", "z 46.8: 74HC4040 on SOP16 board",
                         "z 64: cable lands on the pads")):
        plot_slice(ax, sols, z, t)
    fig.suptitle("Stream 2 cartridge, oscillator strip inside the 20 mm bore (cartridge-local z, dashed = conduit ID)")
    fig.tight_layout()
    os.makedirs(os.path.join(OUT, "renders"), exist_ok=True)
    fig.savefig(os.path.join(OUT, "renders", "carrier_sections.png"), dpi=110)


if __name__ == "__main__":
    main()
