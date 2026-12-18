"""2D cross-sections (exact mesh slices) of each assembly, for fit review."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(__file__))
import agri_grid_cad as A
import cadquery as cq

OUT = os.path.join(A.ROOT, "renders")
os.makedirs(OUT, exist_ok=True)


def to_mesh(shape, tol=0.05):
    vs, fs = shape.val().tessellate(tol, 0.2)
    return trimesh.Trimesh(np.array([[p.x, p.y, p.z] for p in vs]), np.array(fs), process=True)


def slice_plot(ax, items, origin, normal, axes=(0, 2), fill=True):
    for shape, color, label in items:
        m = to_mesh(shape)
        sec = m.section(plane_origin=origin, plane_normal=normal)
        if sec is None:
            continue
        for ent in sec.discrete:
            p = ent[:, axes]
            if fill:
                ax.fill(p[:, 0], p[:, 1], color=color, alpha=0.55, lw=0)
            ax.plot(p[:, 0], p[:, 1], color=color, lw=0.8)
        ax.plot([], [], color=color, lw=4, label=label)
    ax.set_aspect("equal")
    ax.grid(True, lw=0.3, alpha=0.5)


def main():
    fig, axs = plt.subplots(1, 4, figsize=(24, 14), dpi=110,
                            gridspec_kw={"width_ratios": [1.0, 1.6, 0.8, 1.6]})
    # --- 1B
    items = [(A.make_bottom_silt_sump_cap(), "#555555", "02 sump")]
    for i in range(A.N_SEGMENTS):
        items.append((A.make_perf_segment().translate((0, 0, A.SUMP_H + i * A.SEG_H)), "#1f77b4", f"01 segment {i+1}"))
    items.append((A.make_reed_top_cap_60mm().translate((0, 0, A.SUMP_H + A.N_SEGMENTS * A.SEG_H - A.TOPCAP_SOCK)), "#555555", "04 top cap"))
    items.append((A.tube(A.ROD_OD, A.ROD_ID, 279.0, A.SUMP_BASE_T + 2.0), "#999999", "12 mm rod tube"))
    items.append((A.make_mag_float_anti_jam().translate((0, 0, A.SUMP_H)), "#d4a017", "03 float (lowest)"))
    slice_plot(axs[0], items, (0, 0, 0), (0, 1, 0))
    axs[0].set_title("Stream 1B well - section XZ"); axs[0].legend(fontsize=8, loc="lower right")
    # --- 1A
    items = [(A.make_smartwt_110mm_ultrasonic_cap(), "#1f77b4", "05 cap"),
             (A.tube(110.4, 102.4, 50.0, -50.0 + A.CAP110_SOCK_H), "#999999", "110 pipe (max OD, Type B wall)"),
             (A.cyl(21.5, 20.0, A.CAP110_H - 20.0).union(A.cyl(25.0, 1.5, A.CAP110_H - 1.5)), "#222222", "JSN-SR04T head"),
             (A.cyl(6.0, 50.0, A.CAP110_H - 30.0, A.DS18_R_110, 0.0), "#d62728", "DS18B20 air"),
             (A.cyl(6.0, 50.0, A.CAP110_H - 30.0, -A.DS18_R_110, 0.0), "#9467bd", "DS18B20 water")]
    slice_plot(axs[1], items, (0, 0, 0), (0, 1, 0))
    axs[1].set_ylim(-35, 50)
    axs[1].set_title("Stream 1A cap - section XZ (vents at 45 deg, not in this cut)"); axs[1].legend(fontsize=8, loc="lower right")
    # --- S2
    ch1_bot = A.CH1_CENTRE - A.CART_L / 2.0; ch2_top = A.CH2_CENTRE + A.CART_L / 2.0
    ch2_bot = A.CH2_CENTRE - A.CART_L / 2.0; nose_top = A.CONDUIT_BOTTOM + A.NOSE_SPIGOT_L
    items = [(A.tube(A.CONDUIT_OD, A.CONDUIT_ID, A.CONDUIT_TOP - A.CONDUIT_BOTTOM, A.CONDUIT_BOTTOM), "#999999", "32 mm conduit"),
             (A.make_nose_plug().translate((0, 0, A.CONDUIT_BOTTOM)), "#555555", "S2-03 nose"),
             (A.make_spacer(ch2_bot - nose_top).translate((0, 0, nose_top)), "#1f77b4", "spacer B"),
             (A.make_cring_cartridge().translate((0, 0, ch2_bot)), "#b87333", "cartridge CH2"),
             (A.make_spacer(ch1_bot - ch2_top).translate((0, 0, ch2_top)), "#1f77b4", "spacer A"),
             (A.make_cring_cartridge().translate((0, 0, ch1_bot)), "#b87333", "cartridge CH1"),
             (A.make_s2_top_cap()[0].translate((0, 0, A.CONDUIT_TOP - A.S2CAP_SOCK_H)), "#555555", "S2-04 top cap"),
             (A.make_surface_collar(), "#2ca02c", "S2-05 collar")]
    slice_plot(axs[2], items, (0, 0, 0), (0, 1, 0))
    axs[2].axhline(0, color="saddlebrown", lw=1.5, ls="--")
    axs[2].text(-60, 3, "soil Z=0", color="saddlebrown")
    axs[2].set_xlim(-65, 65)
    axs[2].set_title("Stream 2 probe - section XZ"); axs[2].legend(fontsize=8, loc="lower right")
    # --- enclosure plan at tray + 15
    tz = A.ENC_FLOOR + A.TRAY_BOSS_H
    items = [(A.make_enclosure_base(), "#555555", "E-01 base"),
             (A.make_component_tray().translate((0, 0, tz)), "#1f77b4", "E-03 tray")]
    slice_plot(axs[3], items, (0, 0, tz + A.TRAY_T + 2.5), (0, 0, 1), axes=(0, 1))
    for name, (x0, y0), (lx, ly), *_ in A.tray_layout():
        axs[3].add_patch(plt.Rectangle((x0, y0), lx, ly, fill=False, ec="#2ca02c", lw=1.2, ls="--"))
        axs[3].text(x0 + 2, y0 + ly / 2.0, name, fontsize=8, color="#2ca02c")
    for (x, y) in A.tray_boss_xy():
        axs[3].add_patch(plt.Circle((x, y), 2.85, color="#d62728", alpha=0.7))
    for (y, z) in A.gland_positions():
        if z < 30:
            axs[3].add_patch(plt.Rectangle((A.ENC_IN_L / 2.0 - 9.0, y - 8.7), 9.0, 17.4, color="#9467bd", alpha=0.35))
    axs[3].set_title("Enclosure plan - section at tray top + 2.5 mm (green = module pockets, red = tray screws, purple = gland nuts)")
    axs[3].legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "assembly_sections.png"))
    plt.close(fig)

    # cartridge XY section through a band and the C land
    fig, axs = plt.subplots(1, 2, figsize=(14, 7), dpi=120)
    c = A.make_cring_cartridge()
    zc = A.band_centres_local()[0]
    slice_plot(axs[0], [(A.tube(A.CONDUIT_OD, A.CONDUIT_ID, A.CART_L), "#999999", "conduit"), (c, "#b87333", "cartridge")],
               (0, 0, zc), (0, 0, 1), axes=(0, 1))
    axs[0].set_title(f"Cartridge XY at band centre z={zc:.1f}: tuck slit, C land, card slots")
    slice_plot(axs[1], [(c, "#b87333", "cartridge")], (0, 0, 0), (0, 1, 0), axes=(0, 2))
    axs[1].set_title("Cartridge XZ section")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "cartridge_sections.png"))
    plt.close(fig)
    print("ok")


if __name__ == "__main__":
    main()
