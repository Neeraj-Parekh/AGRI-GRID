"""
AGRI-GRID P1 — Stream 2 (Track 2 v2.3a — Sealed Solid Nose-Plug & Witness-Ring Flush):
Modular Spring-Flex C-Ring MHz VWC Probe inside Seamless 32 mm Indian PVC Conduit.

v2.3a (19 Dec 2026, review fixes):
- Indian 32 mm conduit is sold with inner diameters from about 26.2 to 29.0 mm
  (wall thickness differs by make and class). A cartridge built for 28.4 mm only
  fits one of them. The conduit ID is now a parameter:
    AGRI_CONDUIT_ID=27.4 python3 track2_modular_vwc_cartridge.py   (one size)
    python3 track2_modular_vwc_cartridge.py --all-sizes            (all 9 sizes)
  --all-sizes writes by_conduit_ID/ID_26.2 ... ID_29.0 plus one stepped fit coupon
  (00_conduit_id_coupon) to find which set fits your pipe.
- Nose plug solidity is checked against its exact analytic volume (the old fixed
  20.6 cm3 limit only held for 28.4 mm).
- Output folder can be set with AGRI_TRACK2_OUT.

v2.3 Fixes (Burial Waterproofing & Tolerance Audit):
- CRITICAL WATERPROOF SEAL FIX (02_bottom_nose_plug):
  * Completely removed/sealed the v2.2 Ø3.5 mm through-hole breather in the
    bottom nose plug so mud and groundwater can NEVER flood the 32 mm PVC tube
    or destroy the 74AC14 + 74VHC4040 VWC PCBs upon burial.
  * Air displacement during cartridge insertion vents cleanly upward through
    the full-length 2.6 mm C-ring axial slit and open top PVC end before
    sealing the top PG7 gland cap.
- Retains all v2.2 verified parameters:
  * GROOVE_DEPTH = 0.0 mm (completely smooth cylindrical OD under all three
    copper bands so 0.06 mm copper foil tape presses dead-flush against the
    32 mm PVC inner wall with ZERO air gap).
  * PRELOAD_RADIAL = 0.15 mm (OD 28.70 mm inside 28.4 mm ID PVC).
  * 6x crisp printable circumferential witness-ring alignment notches
    (0.50 mm deep x 0.80 mm tall = 4 layers @ 0.20 mm) at
    Z = 19.2, 30.0, 41.7, 57.5, 69.2, 80.0 mm.
  * Tightened STL export tolerance = 0.02 mm across all 5 parts.
  * 120 mm surface anti-bypass collar and 0.40 mm entry chamfers.
"""

import json
import math
import os
import subprocess
import sys
import cadquery as cq

OUT_DIR = os.environ.get("AGRI_TRACK2_OUT", "/home/mitaoe/agri-grid-dual-track/track2")
STEP_DIR = os.path.join(OUT_DIR, "step")
STL_DIR = os.path.join(OUT_DIR, "stl_print")
os.makedirs(STEP_DIR, exist_ok=True)
os.makedirs(STL_DIR, exist_ok=True)

PVC_OD = 32.0
PVC_ID = float(os.environ.get("AGRI_CONDUIT_ID", "28.4"))   # measure yours: see coupon
CONDUIT_IDS = (26.2, 26.6, 27.0, 27.4, 27.8, 28.2, 28.4, 28.6, 29.0)
COUPON_STEPS = (26.2, 26.6, 27.0, 27.4, 27.8, 28.2, 28.6, 29.0)   # tip -> base
assert 25.0 <= PVC_ID <= 30.0, f"conduit ID {PVC_ID} outside the 32 mm conduit range"
PRELOAD_RADIAL = 0.15   # Gentle 0.15 mm radial preload (OD 28.70 mm)
CART_OD = PVC_ID + 2.0 * PRELOAD_RADIAL  # 28.70 mm for a 28.4 mm ID
CART_ID = 20.0          # Houses 16x35 mm SOIC-14 74AC14 + 74VHC4040/74HC4040 board
CART_H = 100.0
SLIT_W = 2.6            # Axial flex slit + copper tuck-in slot + air vent

GROOVE_DEPTH = 0.0      # Smooth cylindrical OD -> 0.06 mm copper tape sits dead-flush!
NOTCH_DEPTH = 0.50      # Crisp printable circumferential witness-ring depth (mm)
NOTCH_H = 0.80          # 4 layers @ 0.20 mm layer height (mm)
WITNESS_NOTCH_Z = (19.2, 30.0, 41.7, 57.5, 69.2, 80.0)
STL_TOLERANCE_MM = 0.02


def make_flex_cartridge_100mm():
    outer_r = CART_OD / 2.0
    inner_r = CART_ID / 2.0

    body = cq.Workplane("XY").circle(outer_r).circle(inner_r).extrude(CART_H)
    # 0.40 mm entry chamfers on top & bottom rims for snag-free PVC insertion
    body = body.edges(">Z or <Z").chamfer(0.4)

    # Smooth OD under copper bands (GROOVE_DEPTH == 0.0); only cut witness notches
    assert GROOVE_DEPTH == 0.0, "v2.2 requires GROOVE_DEPTH == 0.0 for zero air gap"
    for z0 in WITNESS_NOTCH_Z:
        notch = (
            cq.Workplane("XY")
            .workplane(offset=z0)
            .circle(outer_r + 1.0)
            .circle(outer_r - NOTCH_DEPTH)
            .extrude(NOTCH_H)
        )
        body = body.cut(notch)

    bot_sock = (
        cq.Workplane("XY")
        .circle((CART_ID + 3.2) / 2.0)
        .extrude(8.2)
    )
    body = body.cut(bot_sock)

    top_spigot = (
        cq.Workplane("XY")
        .workplane(offset=CART_H)
        .circle((CART_ID + 2.7) / 2.0)
        .circle(inner_r)
        .extrude(8.0)
    )
    body = body.union(top_spigot)

    # Full-length 2.6 mm axial C-ring flex slit (copper ends tuck & epoxy inside bore)
    slit = (
        cq.Workplane("XY")
        .center(outer_r / 2.0 + 2.0, 0.0)
        .rect(outer_r + 4.0, SLIT_W)
        .extrude(CART_H + 10.0)
    )
    body = body.cut(slit)
    return body


NOSE_BREATHER_DIAM_MM = 0.0  # v2.3: Solid waterproof nose-plug (no through-hole)


def make_bottom_nose_plug():
    """Solid waterproof conical nose-plug (v2.3: zero breather bore)."""
    cone = (
        cq.Workplane("XY")
        .circle(4.0)
        .workplane(offset=22.0)
        .circle(PVC_OD / 2.0)
        .loft()
    )
    shoulder = (
        cq.Workplane("XY")
        .workplane(offset=22.0)
        .circle(PVC_OD / 2.0)
        .extrude(4.0)
    )
    spigot = (
        cq.Workplane("XY")
        .workplane(offset=26.0)
        .circle((PVC_ID - 0.5) / 2.0)
        .extrude(16.0)
    )
    plug = cone.union(shoulder).union(spigot)
    assert NOSE_BREATHER_DIAM_MM == 0.0, "v2.3 requires solid sealed nose-plug"
    return plug


def make_top_pvc_gland_cap():
    cap_od = PVC_OD + 8.0
    cap_h = 28.0
    body = cq.Workplane("XY").circle(cap_od / 2.0).extrude(cap_h)
    pvc_sock = (
        cq.Workplane("XY")
        .circle((PVC_OD + 0.5) / 2.0)
        .extrude(18.0)
    )
    pg7_bore = cq.Workplane("XY").circle(12.7 / 2.0).extrude(cap_h + 2.0)
    return body.cut(pvc_sock).cut(pg7_bore)


def make_pvc_fit_gauge():
    outer_r = CART_OD / 2.0
    inner_r = CART_ID / 2.0
    ring = cq.Workplane("XY").circle(outer_r).circle(inner_r).extrude(20.0)
    ring = ring.edges(">Z or <Z").chamfer(0.4)
    slit = (
        cq.Workplane("XY")
        .center(outer_r / 2.0 + 2.0, 0.0)
        .rect(outer_r + 4.0, SLIT_W)
        .extrude(22.0)
    )
    return ring.cut(slit)


def make_conduit_id_coupon():
    """Stepped plug: 8 steps, 6 mm tall, OD 26.2 (tip) to 29.0 mm (base) in 0.4 mm steps.
    Push the tip into a clean cut end of your conduit. The widest step that goes in
    fully by hand is your conduit ID (within 0.4 mm). One small tick per step on the
    side (1 tick = 26.2 ... 8 ticks = 29.0) so the step can be read after the test."""
    step_h = 6.0
    n = len(COUPON_STEPS)
    body = None
    for i, d in enumerate(reversed(COUPON_STEPS)):          # base (29.0) at Z=0, prints upright
        z0 = i * step_h
        cyl = cq.Workplane("XY").workplane(offset=z0).circle(d / 2.0).extrude(step_h)
        body = cyl if body is None else body.union(cyl)
    body = body.faces(">Z").edges().chamfer(0.4)
    body = body.cut(cq.Workplane("XY").circle(9.0).extrude(n * step_h + 1.0))   # hollow, saves PETG
    for i, d in enumerate(reversed(COUPON_STEPS)):
        ticks = n - i                                        # base = 8 ticks
        z_mid = i * step_h + step_h / 2.0
        for t in range(ticks):
            ang = math.radians(-60.0 + t * 12.0)   # 1.2 mm tick, ~1.7 mm land between
            r = d / 2.0
            tick = (
                cq.Workplane("XY").workplane(offset=z_mid - 1.5)
                .center(r * math.cos(ang), r * math.sin(ang))
                .rect(1.2, 1.2).extrude(3.0)
                .rotate((r * math.cos(ang), r * math.sin(ang), 0), (r * math.cos(ang), r * math.sin(ang), 1), math.degrees(ang))
            )
            body = body.cut(tick)
    return body


def nose_plug_expected_volume_mm3():
    r1, r2, h = 4.0, PVC_OD / 2.0, 22.0
    cone = math.pi * h / 3.0 * (r1 * r1 + r1 * r2 + r2 * r2)
    shoulder = math.pi * r2 * r2 * 4.0
    spigot = math.pi * ((PVC_ID - 0.5) / 2.0) ** 2 * 16.0
    return cone + shoulder + spigot


def make_surface_anti_bypass_collar():
    skirt = (
        cq.Workplane("XY")
        .circle(60.0)
        .workplane(offset=12.0)
        .circle(23.0)
        .loft()
    )
    neck = (
        cq.Workplane("XY")
        .workplane(offset=12.0)
        .circle(23.0)
        .extrude(14.0)
    )
    collar = skirt.union(neck)
    pvc_bore = cq.Workplane("XY").circle((PVC_OD + 0.5) / 2.0).extrude(28.0)
    return collar.cut(pvc_bore)


def check_stl_non_manifold(stl_path):
    try:
        import trimesh
        import numpy as np
        mesh = trimesh.load(stl_path, force="mesh")
        edges = mesh.edges_sorted
        _, counts = np.unique(edges, axis=0, return_counts=True)
        return int(np.sum(counts != 2))
    except Exception:
        return -1


def export_part(name, shape, print_flip_x=False):
    step_path = os.path.join(STEP_DIR, f"{name}.step")
    stl_path = os.path.join(STL_DIR, f"{name}_print.stl")
    cq.exporters.export(shape, step_path)

    print_shape = shape.rotate((0, 0, 0), (1, 0, 0), 180.0) if print_flip_x else shape
    bb = print_shape.val().BoundingBox()
    print_shape = print_shape.translate((0, 0, -bb.zmin))
    cq.exporters.export(
        print_shape,
        stl_path,
        tolerance=STL_TOLERANCE_MM,
        angularTolerance=0.1,
    )

    bb2 = print_shape.val().BoundingBox()
    vol_cm3 = print_shape.val().Volume() / 1000.0
    nm = check_stl_non_manifold(stl_path)
    fits_a1 = (bb2.xlen <= 250.0 and bb2.ylen <= 250.0 and bb2.zlen <= 250.0)
    assert nm == 0, f"Non-manifold edges detected in {name}: nm={nm}"
    assert fits_a1, f"Part {name} exceeds Bambu A1 build volume!"
    print(
        f"  {name:32s} | bbox={bb2.xlen:5.1f}x{bb2.ylen:5.1f}x{bb2.zlen:5.1f} mm "
        f"| vol={vol_cm3:6.2f} cm3 | nm={nm} | A1={fits_a1}"
    )
    return {
        "name": name,
        "bbox_mm": [round(bb2.xlen, 2), round(bb2.ylen, 2), round(bb2.zlen, 2)],
        "volume_cm3": round(vol_cm3, 2),
        "non_manifold_edges": nm,
        "fits_bambu_a1": fits_a1,
    }


def main():
    p1 = make_flex_cartridge_100mm()
    p2 = make_bottom_nose_plug()
    p3 = make_top_pvc_gland_cap()
    p4 = make_pvc_fit_gauge()
    p5 = make_surface_anti_bypass_collar()

    print(f"=== Track 2 v2.3a Part Exports (conduit ID {PVC_ID:.1f} mm, cartridge OD {CART_OD:.2f} mm) ===")
    parts_audit = [
        export_part("01_flex_cartridge_100mm", p1, print_flip_x=False),
        export_part("02_bottom_nose_plug", p2, print_flip_x=True),
        export_part("03_top_pvc_gland_cap", p3, print_flip_x=True),
        export_part("04_pvc_fit_gauge", p4, print_flip_x=False),
        export_part("05_surface_anti_bypass_collar", p5, print_flip_x=False),
    ]
    # Verify the nose plug is fully solid: its volume must equal the analytic solid volume
    exp_cm3 = nose_plug_expected_volume_mm3() / 1000.0
    got_cm3 = p2.val().Volume() / 1000.0
    assert abs(got_cm3 - exp_cm3) / exp_cm3 < 0.002, (
        f"Nose plug not solid: {got_cm3:.3f} cm3 vs solid {exp_cm3:.3f} cm3"
    )
    # Cartridge must have real wall around the 20 mm board bore at this conduit size
    cart_wall = (CART_OD - CART_ID) / 2.0
    assert cart_wall >= 3.0, f"cartridge wall {cart_wall:.2f} mm too thin for ID {PVC_ID}"

    asm_shapes = [
        ("nose_plug", p2),
        ("cart_1", p1.translate((0, 0, 44.0))),
        ("cart_2", p1.translate((0, 0, 144.0))),
        ("collar", p5.translate((0, 0, 220.0))),
        ("top_cap", p3.translate((0, 0, 260.0))),
    ]
    max_clash = 0.0
    for i in range(len(asm_shapes)):
        for j in range(i + 1, len(asm_shapes)):
            inter = asm_shapes[i][1].intersect(asm_shapes[j][1])
            v = inter.val().Volume() if inter.val().isValid() else 0.0
            if v > max_clash:
                max_clash = v
    assert max_clash == 0.0, f"Assembly clash detected: {max_clash:.6f} mm3"

    assy = cq.Assembly()
    for nm_k, shp in asm_shapes:
        assy.add(shp, name=nm_k)
    assy.save(os.path.join(STEP_DIR, "AGRI_GRID_Track2_v2_3a_ModularVWC_assembly.step"))

    total_vol = sum(p["volume_cm3"] for p in parts_audit)
    audit = {
        "version": "Track2_v2.3a_SealedSolidNosePlug",
        "conduit_id_mm": PVC_ID,
        "cartridge_od_mm": round(CART_OD, 3),
        "cartridge_wall_mm": round(cart_wall, 3),
        "nose_plug_volume_cm3": {"model": round(got_cm3, 3), "solid_analytic": round(exp_cm3, 3)},
        "groove_depth_mm": GROOVE_DEPTH,
        "radial_preload_mm": PRELOAD_RADIAL,
        "stl_tolerance_mm": STL_TOLERANCE_MM,
        "nose_plug_solid_waterproof": True,
        "nose_breather_diam_mm": NOSE_BREATHER_DIAM_MM,
        "witness_ring_notches": {
            "depth_mm": NOTCH_DEPTH,
            "height_mm": NOTCH_H,
            "z_start_mm": list(WITNESS_NOTCH_Z),
            "copper_bands_mm": [
                {"name": "bottom_guard", "z_start": 20.0, "z_end": 30.0},
                {"name": "active_sense", "z_start": 42.5, "z_end": 57.5},
                {"name": "top_guard", "z_start": 70.0, "z_end": 80.0},
            ],
        },
        "parts": parts_audit,
        "total_volume_cm3": round(total_vol, 2),
        "max_clash_mm3": round(max_clash, 6),
    }
    with open(os.path.join(OUT_DIR, "track2_audit.json"), "w") as f:
        json.dump(audit, f, indent=2)

    print(
        f"Track 2 v2.3a COMPLETE (ID {PVC_ID:.1f}) | total_vol={total_vol:.2f} cm3 "
        f"| max_clash={max_clash:.6f} mm3 | tol={STL_TOLERANCE_MM} mm | nose_solid=True"
    )


def build_all_sizes():
    """Run this script once per conduit ID (each run gets its own constants), then the coupon."""
    base = os.environ.get("AGRI_TRACK2_OUT", OUT_DIR)
    summary = []
    for cid in CONDUIT_IDS:
        out = os.path.join(base, "by_conduit_ID", f"ID_{cid:.1f}")
        env = dict(os.environ, AGRI_CONDUIT_ID=f"{cid:.1f}", AGRI_TRACK2_OUT=out)
        subprocess.run([sys.executable, os.path.abspath(__file__)], env=env, check=True)
        with open(os.path.join(out, "track2_audit.json")) as f:
            a = json.load(f)
        summary.append({"conduit_id_mm": cid, "cartridge_od_mm": a["cartridge_od_mm"],
                        "max_clash_mm3": a["max_clash_mm3"], "folder": f"by_conduit_ID/ID_{cid:.1f}"})
    coupon = make_conduit_id_coupon()
    rec = export_part("00_conduit_id_coupon", coupon, print_flip_x=False)
    with open(os.path.join(base, "conduit_sizes_index.json"), "w") as f:
        json.dump({"sizes": summary, "coupon": rec, "coupon_steps_tip_to_base_mm": list(COUPON_STEPS)}, f, indent=2)
    print(f"All {len(CONDUIT_IDS)} conduit sizes built + ID coupon -> {base}")


if __name__ == "__main__":
    if "--all-sizes" in sys.argv:
        build_all_sizes()
    else:
        main()
