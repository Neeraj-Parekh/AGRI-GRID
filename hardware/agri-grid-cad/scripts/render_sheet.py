"""Offscreen renders of every part and section views of each assembly."""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, os.path.dirname(__file__))
import agri_grid_cad as A
import cadquery as cq

OUT = os.path.join(A.ROOT, "renders")
os.makedirs(OUT, exist_ok=True)
LIGHT = np.array([0.4, -0.5, 0.8]); LIGHT /= np.linalg.norm(LIGHT)


def tri(shape, tol=0.15):
    vs, fs = shape.val().tessellate(tol, 0.3)
    v = np.array([[p.x, p.y, p.z] for p in vs])
    f = np.array(fs)
    return v, f


def draw(ax, shape, color, alpha=1.0, tol=0.15):
    v, f = tri(shape, tol)
    t = v[f]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    nn = np.linalg.norm(n, axis=1, keepdims=True); nn[nn == 0] = 1
    n = n / nn
    sh = 0.35 + 0.65 * np.clip(n @ LIGHT, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(color))
    cols = np.clip(base[None, :] * sh[:, None], 0, 1)
    pc = Poly3DCollection(t, facecolors=np.c_[cols, np.full(len(cols), alpha)], edgecolors="none")
    ax.add_collection3d(pc)
    return v


def frame(ax, vs, elev=22, azim=-60):
    v = np.vstack(vs)
    mn, mx = v.min(0), v.max(0)
    c = (mn + mx) / 2; r = (mx - mn).max() / 2
    ax.set_xlim(c[0] - r, c[0] + r); ax.set_ylim(c[1] - r, c[1] + r); ax.set_zlim(c[2] - r, c[2] + r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev, azim); ax.set_axis_off()


def half(shape, keep="y<0", big=2000):
    box = cq.Workplane("XY").box(big, big, big).translate((0, -big / 2.0, 0))
    return shape.intersect(box)


def sheet_parts():
    parts = [
        ("01 perf segment (x2)", A.make_perf_segment(), "#8a9099"),
        ("02 silt sump cap", A.make_bottom_silt_sump_cap(), "#8a9099"),
        ("03 magnet float", A.make_mag_float_anti_jam(), "#c9a227"),
        ("04 reed top cap", A.make_reed_top_cap_60mm(), "#8a9099"),
        ("05 110 mm ultrasonic cap", A.make_smartwt_110mm_ultrasonic_cap(), "#8a9099"),
        ("06 reed ladder jig", A.make_reed_ladder_jig()[0], "#8a9099"),
        ("S2-00 conduit coupon", A.make_conduit_fit_coupon()[0], "#8a9099"),
        ("S2-01 C-ring cartridge (x2)", A.make_cring_cartridge(), "#b87333"),
        ("S2-02 spacers A 30 / B 45", A.make_spacer(30.0), "#8a9099"),
        ("S2-03 nose plug", A.make_nose_plug(), "#8a9099"),
        ("S2-04 top cap PG7", A.make_s2_top_cap()[0], "#8a9099"),
        ("S2-05 surface collar", A.make_surface_collar(), "#8a9099"),
        ("S2-06 top spacers C1 + C2", A.make_spacer_c(True), "#8a9099"),
        ("E-01 enclosure base", A.make_enclosure_base(), "#7d8590"),
        ("E-02 lid", A.make_enclosure_lid(), "#7d8590"),
        ("E-03 component tray", A.make_component_tray(), "#5b7a99"),
        ("E-04 post bracket", A.make_post_bracket(), "#7d8590"),
    ]
    fig = plt.figure(figsize=(24, 15), dpi=110)
    for i, (t, s, c) in enumerate(parts):
        ax = fig.add_subplot(4, 5, i + 1, projection="3d")
        v = draw(ax, s, c)
        frame(ax, [v])
        ax.set_title(t, fontsize=11)
    fig.suptitle("AGRI-GRID P1 dual-track v2.4 - printed parts (installed orientation, target design, not printed yet)",
                 fontsize=14)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "parts_sheet.png"))
    plt.close(fig)


def sheet_sections():
    fig = plt.figure(figsize=(20, 11), dpi=110)
    # 1B well section
    ax = fig.add_subplot(1, 4, 1, projection="3d")
    vs = []
    vs.append(draw(ax, half(A.make_bottom_silt_sump_cap()), "#8a9099"))
    for i in range(A.N_SEGMENTS):
        vs.append(draw(ax, half(A.make_perf_segment().translate((0, 0, A.SUMP_H + i * A.SEG_H))), "#9aa3ad"))
    vs.append(draw(ax, half(A.make_reed_top_cap_60mm().translate((0, 0, A.SUMP_H + A.N_SEGMENTS * A.SEG_H - A.TOPCAP_SOCK))), "#8a9099"))
    rod = A.tube(A.ROD_OD, A.ROD_ID, 279.0, A.SUMP_BASE_T + 2.0)
    vs.append(draw(ax, half(rod), "#e8e8e8"))
    vs.append(draw(ax, half(A.make_mag_float_anti_jam().translate((0, 0, A.SUMP_H + 80))), "#c9a227"))
    frame(ax, vs, elev=8, azim=-90); ax.set_title("Stream 1B well, half section (float mid-travel)")
    # 1A cap section
    ax = fig.add_subplot(1, 4, 2, projection="3d")
    vs = [draw(ax, half(A.make_smartwt_110mm_ultrasonic_cap()), "#8a9099")]
    pipe = A.tube(110.4, 102.4, 60.0, -60.0 + A.CAP110_SOCK_H)
    vs.append(draw(ax, half(pipe), "#e8e8e8"))
    xd = A.cyl(21.5, 20.0, A.CAP110_H - 20.0).union(A.cyl(25.0, 1.5, A.CAP110_H - 1.5))
    vs.append(draw(ax, half(xd), "#333333"))
    frame(ax, vs, elev=10, azim=-90); ax.set_title("Stream 1A cap on 110 pipe + JSN-SR04T head")
    # S2 probe section
    ax = fig.add_subplot(1, 4, 3, projection="3d")
    ch1_bot = A.CH1_CENTRE - A.CART_L / 2.0; ch2_top = A.CH2_CENTRE + A.CART_L / 2.0
    ch2_bot = A.CH2_CENTRE - A.CART_L / 2.0; nose_top = A.CONDUIT_BOTTOM + A.NOSE_SPIGOT_L
    vs = []
    vs.append(draw(ax, half(A.tube(A.CONDUIT_OD, A.CONDUIT_ID, A.CONDUIT_TOP - A.CONDUIT_BOTTOM, A.CONDUIT_BOTTOM)), "#e8e8e8", 0.55))
    vs.append(draw(ax, half(A.make_nose_plug().translate((0, 0, A.CONDUIT_BOTTOM))), "#8a9099"))
    vs.append(draw(ax, half(A.make_spacer(ch2_bot - nose_top).translate((0, 0, nose_top))), "#9aa3ad"))
    vs.append(draw(ax, half(A.make_cring_cartridge().translate((0, 0, ch2_bot))), "#b87333"))
    vs.append(draw(ax, half(A.make_spacer(ch1_bot - ch2_top).translate((0, 0, ch2_top))), "#9aa3ad"))
    vs.append(draw(ax, half(A.make_cring_cartridge().translate((0, 0, ch1_bot))), "#b87333"))
    vs.append(draw(ax, half(A.make_s2_top_cap()[0].translate((0, 0, A.CONDUIT_TOP - A.S2CAP_SOCK_H))), "#8a9099"))
    vs.append(draw(ax, half(A.make_surface_collar()), "#6b8e5a"))
    frame(ax, vs, elev=6, azim=-90); ax.set_title("Stream 2 probe, half section (Z=0 soil)")
    # enclosure
    ax = fig.add_subplot(1, 4, 4, projection="3d")
    L, W, H = A.enc_outer_dims()
    vs = [draw(ax, A.make_enclosure_base(), "#7d8590", 0.35)]
    vs.append(draw(ax, A.make_component_tray().translate((0, 0, A.ENC_FLOOR + A.TRAY_BOSS_H)), "#5b7a99"))
    tz = A.ENC_FLOOR + A.TRAY_BOSS_H + A.TRAY_T
    for name, (x0, y0), (lx, ly), ledge, fh, envh in A.tray_layout():
        b = cq.Workplane("XY").workplane(offset=tz + ledge).center(x0 + lx / 2, y0 + ly / 2).rect(lx - 0.6, ly - 0.6).extrude(envh)
        vs.append(draw(ax, b, "#3f8f5f" if "pack" not in name else "#b03a2e", 0.8))
    frame(ax, vs, elev=35, azim=-55); ax.set_title("Enclosure, lid off, module envelopes")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "assembly_sections.png"))
    plt.close(fig)


def cartridge_closeup():
    fig = plt.figure(figsize=(12, 6), dpi=120)
    c = A.make_cring_cartridge()
    for i, az in enumerate((-30, 150)):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d")
        v = draw(ax, c, "#b87333", tol=0.05)
        frame(ax, [v], elev=15, azim=az)
    fig.suptitle("C-ring cartridge: C land + tuck slit (front), card-guide slots, top key notch")
    fig.savefig(os.path.join(OUT, "cartridge_closeup.png"))
    plt.close(fig)


if __name__ == "__main__":
    which = sys.argv[1:] or ["parts", "sections", "cart"]
    if "parts" in which:
        sheet_parts()
    if "sections" in which:
        sheet_sections()
    if "cart" in which:
        cartridge_closeup()
    print("renders in", OUT)
