"""
AGRI-GRID P1 — Stream 1 (Track 1 v2.3a — geometry unchanged since v2.2,
relabelled so the finals pack carries one version):

v2.3a note (19 Dec 2026 review): the Ø8x3 mm N52 float magnet closes a reed only when
it is within about 6 mm of it, so with reeds 5 cm apart the ladder reads "open" for
most of the float's travel. The v2.3a firmware holds the last reed level in between;
report the reed track as 8 positions, -20 to +15 cm, 5 cm apart.
Output folder can be set with the AGRI_TRACK1_OUT environment variable.

Original header:
Decoupled AWD Piezometer CAD (Bambu Lab A1, 0.4 mm nozzle, PETG HS).

v2.2 Patch Highlights (Rigorous Physics & 3D-Printing Audit):
- CRITICAL FLOAT BUOYANCY FIX (03_mag_float_anti_jam):
  * v2.1 solid float (32.98 cm3 PETG = 41.9 g + 2.26 g magnets) SANK in water!
  * Redesigned to OD=42.0 mm, ID=13.4 mm (12 mm smooth rod), H=42.0 mm
    (5.0 mm radial clearance inside 52 mm ID well) with an EXPLICIT SEALED
    INTERNAL HOLLOW AIR CAVITY (>=2.0 mm watertight outer/inner/top/bottom walls,
    45-deg self-supporting upper cavity chamfer for clean bridging).
  * Uses 1x Ø8x3 mm N52 disc magnet oriented AXIALLY (N-S vertical) at r=14.5 mm
    inside a solid radial boss (>=2.0 mm wall all around), plus an opposite-side
    solid PETG balancing boss at r=-14.5 mm so the float sits dead-level with
    low center of gravity (Z_cg < Z_cb) and avoids multi-reed over-drive.
  * Computes exact displaced volume, PETG mass (1.27 g/cm3), magnet mass
    (1.13 g), net buoyancy margin, center-of-mass balance, and 0.20 mm pause
    layer Z, and ASSERTS buoyancy margin >= 40%.
- Retains v2.1 clash-free 60 mm reed top cap spigot relief and SmartWT 110 mm
  ultrasonic cap unblocked ceiling vent plenum.
"""

import json
import math
import os
import cadquery as cq

OUT_DIR = os.environ.get("AGRI_TRACK1_OUT", "/home/mitaoe/agri-grid-dual-track/track1")
STEP_DIR = os.path.join(OUT_DIR, "step")
STL_DIR = os.path.join(OUT_DIR, "stl_print")
os.makedirs(STEP_DIR, exist_ok=True)
os.makedirs(STL_DIR, exist_ok=True)

# ── Variant 1B: Compact 60 mm Stackable Magnetic Float + Reed Ladder ────────
WELL_OD = 60.0
WELL_ID = 52.0
SEG_H = 120.0
LIP_H = 10.0
LIP_CLEAR = 0.25

SUMP_H = 25.0
SUMP_BASE_T = 4.0

ROD_OD = 12.0
ROD_BORE_CLEAR = 1.4

# ── v2.2 Hollow Buoyant Float Parameters ────────────────────────────────────
FLOAT_OD = 42.0
FLOAT_ID = ROD_OD + ROD_BORE_CLEAR  # 13.4 mm
FLOAT_H = 42.0
FLOAT_WALL_RAD = 2.0     # Watertight outer & inner radial walls (>=2.0 mm)
FLOAT_WALL_Z = 2.2       # Watertight bottom & top walls (>=2.0 mm, exact 0.20 mm multiple)
FLOAT_BORE_CHAM = 1.0    # Anti-jam entry chamfer on inner bore

# 1x Ø8x3 mm N52 magnet oriented AXIALLY (flat on XY -> N-S vertical)
MAG_D = 8.4              # 8.0 mm magnet + 0.4 mm XY clearance
MAG_H = 3.4              # 3.0 mm magnet + 0.4 mm Z clearance (nozzle-safe)
MAG_R = 14.5             # Center radius: outer wall=2.30 mm, inner wall=3.60 mm
MAG_Z0 = FLOAT_WALL_Z    # 2.20 mm (sits on 2.20 mm solid bottom floor)
MAG_BOSS_D = MAG_D + 2.0 * FLOAT_WALL_RAD  # 12.4 mm -> >=2.0 mm solid boss wall
MAG_BOSS_H = MAG_Z0 + MAG_H + 2.0          # 7.60 mm (2.0 mm roof above magnet)
BAL_BOSS_H = 13.6        # Opposite-side PETG balancing boss (matches magnet + boss moment)

# Physics constants
PETG_DENSITY_G_CM3 = 1.27
WATER_DENSITY_G_CM3 = 1.00
MAGNET_MASS_G = 1.13
LAYER_H_MM = 0.20

# ── Variant 1A: SmartWT/IRRI 110 mm Standard Indian PVC Pipe Ultrasonic Cap ─
PVC110_OD = 110.0
CAP110_OD = 118.0
CAP110_SOCK_H = 22.0
CAP110_PLENUM_H = 8.0  # Unblocked internal vent plenum Z=22..30 mm
CAP110_H = 40.0        # Solid roof Z=30..40 mm (10 mm thick)
ULTRA_BORE = 22.5
DS18_AIR_BORE = 6.6


def make_perf_segment():
    body = (
        cq.Workplane("XY")
        .circle(WELL_OD / 2.0)
        .circle(WELL_ID / 2.0)
        .extrude(SEG_H)
    )
    spigot_od = WELL_ID - 2 * LIP_CLEAR
    spigot_id = spigot_od - 4.0
    spigot = (
        cq.Workplane("XY")
        .workplane(offset=SEG_H)
        .circle(spigot_od / 2.0)
        .circle(spigot_id / 2.0)
        .extrude(LIP_H)
    )
    # v2.3b: the spigot (r 23.75-25.75) sat inside the 26 mm bore with a 0.25 mm gap, so it was
    # a separate ring floating above the bore. A 45-degree inward shoulder now joins it to the wall
    # (printable with no supports; the top bore narrows to the spigot ID, still clear of the 42 mm float).
    r_w = WELL_ID / 2.0
    r_i = spigot_id / 2.0
    z_b = SEG_H - (r_w - r_i)
    shoulder = (
        cq.Workplane("XZ")
        .polyline([(r_i, SEG_H), (r_w + 0.5, SEG_H), (r_w + 0.5, z_b - 0.5), (r_w, z_b - 0.5), (r_w, z_b)])
        .close()
        .revolve(360.0, (0, 0, 0), (0, 1, 0))
    )
    spigot = (
        cq.Workplane("XY")
        .workplane(offset=SEG_H - 0.5)
        .circle(spigot_od / 2.0)
        .circle(spigot_id / 2.0)
        .extrude(LIP_H + 0.5)
    )
    seg = body.union(shoulder).union(spigot)

    for z in (28.0, 60.0, 92.0):
        for i in range(8):
            ang = i * 45.0
            cyl = (
                cq.Workplane("YZ")
                .circle(2.5)
                .extrude(WELL_OD + 4.0, both=True)
                .rotate((0, 0, 0), (0, 0, 1), ang)
                .translate((0, 0, z))
            )
            seg = seg.cut(cyl)
    return seg


def make_bottom_silt_sump_cap():
    skirt_od = WELL_OD + 6.0
    skirt_id = WELL_OD + 2 * LIP_CLEAR
    base = cq.Workplane("XY").circle(skirt_od / 2.0).extrude(SUMP_H + 12.0)
    upper_cut = (
        cq.Workplane("XY")
        .workplane(offset=SUMP_H)
        .circle(skirt_id / 2.0)
        .extrude(14.0)
    )
    sump_cut = (
        cq.Workplane("XY")
        .workplane(offset=SUMP_BASE_T)
        .circle((WELL_ID - 6.0) / 2.0)
        .extrude(SUMP_H - SUMP_BASE_T + 2.0)
    )
    cap = base.cut(upper_cut).cut(sump_cut)

    boss = (
        cq.Workplane("XY")
        .workplane(offset=SUMP_BASE_T)
        .circle(9.5)
        .extrude(SUMP_H - SUMP_BASE_T)
    )
    rod_sock = (
        cq.Workplane("XY")
        .workplane(offset=SUMP_BASE_T + 2.0)
        .circle((ROD_OD + 0.35) / 2.0)
        .extrude(SUMP_H)
    )
    return cap.union(boss).cut(rod_sock)


def make_float_outer_envelope():
    """Watertight external displaced volume envelope of the v2.2 float."""
    outer_r = FLOAT_OD / 2.0
    inner_r = FLOAT_ID / 2.0
    body = (
        cq.Workplane("XY")
        .circle(outer_r)
        .circle(inner_r)
        .extrude(FLOAT_H)
    )
    c = FLOAT_BORE_CHAM
    top_cham = (
        cq.Workplane("XY")
        .workplane(offset=FLOAT_H - c)
        .circle(inner_r)
        .workplane(offset=c + 0.1)
        .circle(inner_r + c + 0.1)
        .loft()
    )
    bot_cham = (
        cq.Workplane("XY")
        .workplane(offset=-0.1)
        .circle(inner_r + c + 0.1)
        .workplane(offset=c + 0.1)
        .circle(inner_r)
        .loft()
    )
    return body.cut(top_cham).cut(bot_cham)


def make_mag_float_anti_jam():
    """
    v2.2 Hollow Buoyant Anti-Jam Magnetic Float (OD=42, ID=13.4, H=42 mm).
    - Sealed internal annular air cavity with >=2.0 mm watertight walls all around
      and a 2.0 mm 45-deg self-supporting upper ceiling chamfer for sag-free bridging.
    - Solid radial boss on +X (r=+14.5 mm) enclosing 1x Ø8x3 mm N52 axial magnet.
    - Solid PETG balancing boss on -X (r=-14.5 mm) to zero out static X-tilt.
    Returns (float_solid, physics_report_dict).
    """
    outer_r = FLOAT_OD / 2.0
    inner_r = FLOAT_ID / 2.0
    cav_r_out = outer_r - FLOAT_WALL_RAD   # 19.0 mm
    cav_r_in = inner_r + FLOAT_WALL_RAD    # 8.7 mm
    cav_z0 = FLOAT_WALL_Z                  # 2.2 mm
    cav_z1 = FLOAT_H - FLOAT_WALL_Z        # 39.8 mm
    cham = 2.0                             # 45-deg top bridge-span reducer (10.3 -> 6.3 mm)

    envelope = make_float_outer_envelope()

    # Revolved annular cavity profile in XZ plane (r, z) -> 360 deg around Z
    # Self-supporting 45-deg top chamfers shrink ceiling bridge to 6.3 mm
    cav_pts = [
        (cav_r_in, cav_z0),
        (cav_r_out, cav_z0),
        (cav_r_out, cav_z1 - cham),
        (cav_r_out - cham, cav_z1),
        (cav_r_in + cham, cav_z1),
        (cav_r_in, cav_z1 - cham),
    ]
    raw_cavity = (
        cq.Workplane("XZ")
        .polyline(cav_pts)
        .close()
        .revolve(360.0, (0, 0, 0), (0, 1, 0))
    )

    # Solid radial boss around magnet pocket (+X side, grows from solid bottom floor)
    mag_boss = (
        cq.Workplane("XY")
        .workplane(offset=cav_z0 - 0.1)
        .center(MAG_R, 0.0)
        .circle(MAG_BOSS_D / 2.0)
        .extrude(MAG_BOSS_H - cav_z0 + 0.1)
    )
    # Opposite-side solid PETG balancing boss (-X side, grows from solid bottom floor)
    bal_boss = (
        cq.Workplane("XY")
        .workplane(offset=cav_z0 - 0.1)
        .center(-MAG_R, 0.0)
        .circle(MAG_BOSS_D / 2.0)
        .extrude(BAL_BOSS_H - cav_z0 + 0.1)
    )

    # Subtract bosses from the air cavity so they remain 100% solid PETG inside
    sealed_cavity = raw_cavity.cut(mag_boss).cut(bal_boss)

    # Cut sealed internal air cavity from outer envelope
    body = envelope.cut(sealed_cavity)

    # Cut 1x axial N52 magnet pocket inside the solid +X boss (completely enclosed)
    mag_pocket = (
        cq.Workplane("XY")
        .workplane(offset=MAG_Z0)
        .center(MAG_R, 0.0)
        .circle(MAG_D / 2.0)
        .extrude(MAG_H)
    )
    body = body.cut(mag_pocket)

    # ── Exact Physics & Buoyancy Verification ──────────────────────────────
    v_disp_cm3 = envelope.val().Volume() / 1000.0
    v_petg_cm3 = body.val().Volume() / 1000.0
    v_pocket_cm3 = mag_pocket.val().Volume() / 1000.0
    v_air_cavity_cm3 = sealed_cavity.val().Volume() / 1000.0

    # Conservation sanity check (envelope = PETG + air cavity + magnet pocket)
    vol_residual = abs(v_disp_cm3 - (v_petg_cm3 + v_air_cavity_cm3 + v_pocket_cm3))
    assert vol_residual < 0.05, f"Volume conservation error: {vol_residual:.4f} cm3"

    m_petg_g = v_petg_cm3 * PETG_DENSITY_G_CM3
    m_total_g = m_petg_g + MAGNET_MASS_G
    m_water_disp_g = v_disp_cm3 * WATER_DENSITY_G_CM3
    net_buoyancy_g = m_water_disp_g - m_total_g

    # Freeboard / reserve buoyancy margin as % of displaced water mass (strict definition)
    buoyancy_margin_pct = (net_buoyancy_g / m_water_disp_g) * 100.0
    # Excess lift over float mass
    excess_lift_over_mass_pct = (net_buoyancy_g / m_total_g) * 100.0
    draft_fraction = m_total_g / m_water_disp_g
    submerged_depth_mm = draft_fraction * FLOAT_H

    # Verify single connected solid
    solids = body.solids().vals()
    assert len(solids) == 1, f"Expected 1 connected float solid, got {len(solids)}"

    # Combined Center of Mass (PETG solid + N52 magnet at (MAG_R, 0, MAG_Z0 + 1.5))
    petg_com = cq.Shape.centerOfMass(body.val())
    mag_z_mid = MAG_Z0 + 1.5  # 3.0 mm magnet resting on pocket floor
    com_x_mm = (m_petg_g * petg_com.x + MAGNET_MASS_G * MAG_R) / m_total_g
    com_y_mm = (m_petg_g * petg_com.y) / m_total_g
    com_z_mm = (m_petg_g * petg_com.z + MAGNET_MASS_G * mag_z_mid) / m_total_g

    # Pause layer Z for 0.20 mm slicing (pause right at pocket ceiling before roof layer)
    pause_z_mm = round(MAG_Z0 + MAG_H, 2)
    completed_layers_at_pause = int(round(pause_z_mm / LAYER_H_MM))
    bambu_pause_before_layer = completed_layers_at_pause + 1

    outer_wall_at_mag = outer_r - (MAG_R + MAG_D / 2.0)
    inner_wall_at_mag = (MAG_R - MAG_D / 2.0) - inner_r
    radial_well_clearance = (WELL_ID - FLOAT_OD) / 2.0

    # MANDATORY ASSERTIONS
    assert buoyancy_margin_pct >= 40.0, (
        f"CRITICAL BUOYANCY FAILURE: margin={buoyancy_margin_pct:.2f}% < 40.0%"
    )
    assert outer_wall_at_mag >= 2.0 and inner_wall_at_mag >= 2.0, (
        f"Magnet wall < 2.0 mm: outer={outer_wall_at_mag:.2f}, inner={inner_wall_at_mag:.2f}"
    )
    assert abs(com_x_mm) < 0.5, f"Float unbalanced in X: com_x={com_x_mm:.3f} mm"
    assert com_z_mm < (FLOAT_H / 2.0), f"Float top-heavy: com_z={com_z_mm:.2f} mm"

    physics = {
        "float_od_mm": FLOAT_OD,
        "float_id_mm": FLOAT_ID,
        "float_h_mm": FLOAT_H,
        "radial_clearance_in_52mm_well_mm": round(radial_well_clearance, 2),
        "wall_thickness_mm": {
            "outer_shell_mm": FLOAT_WALL_RAD,
            "inner_shell_mm": FLOAT_WALL_RAD,
            "top_bottom_shell_mm": FLOAT_WALL_Z,
            "magnet_outer_wall_mm": round(outer_wall_at_mag, 2),
            "magnet_inner_wall_mm": round(inner_wall_at_mag, 2),
            "magnet_boss_roof_mm": round(MAG_BOSS_H - (MAG_Z0 + MAG_H), 2),
        },
        "magnet_spec": "1x Ø8x3 mm N52 disc (axial N-S vertical, r=14.5 mm)",
        "balancing_boss": "1x solid PETG boss at r=-14.5 mm, H=13.6 mm",
        "displaced_volume_cm3": round(v_disp_cm3, 3),
        "petg_volume_cm3": round(v_petg_cm3, 3),
        "sealed_air_cavity_cm3": round(v_air_cavity_cm3, 3),
        "magnet_pocket_cm3": round(v_pocket_cm3, 3),
        "petg_density_g_cm3": PETG_DENSITY_G_CM3,
        "petg_mass_g": round(m_petg_g, 2),
        "magnet_mass_g": MAGNET_MASS_G,
        "total_mass_g": round(m_total_g, 2),
        "water_displaced_mass_g": round(m_water_disp_g, 2),
        "net_buoyancy_g": round(net_buoyancy_g, 2),
        "buoyancy_margin_pct": round(buoyancy_margin_pct, 2),
        "excess_lift_over_mass_pct": round(excess_lift_over_mass_pct, 2),
        "submerged_draft_mm": round(submerged_depth_mm, 2),
        "center_of_mass_mm": [round(com_x_mm, 3), round(com_y_mm, 3), round(com_z_mm, 2)],
        "pause_z_mm": pause_z_mm,
        "pause_completed_layers_0p20mm": completed_layers_at_pause,
        "bambu_studio_pause_layer_0p20mm": bambu_pause_before_layer,
    }
    return body, physics


def make_reed_top_cap_60mm():
    """
    Top cap for Variant 1B (60 mm Reed-Ladder Well — NO ultrasonic).
    Includes Ø52.2 mm x 11 mm internal spigot-relief bore above the 12 mm outer
    well socket so it clears 01_perf_segment_120mm's 10 mm male spigot cleanly.
    """
    cap_od = WELL_OD + 6.0
    cap_h = 30.0
    body = cq.Workplane("XY").circle(cap_od / 2.0).extrude(cap_h)
    well_sock = (
        cq.Workplane("XY")
        .circle((WELL_OD + 2 * LIP_CLEAR) / 2.0)
        .extrude(12.0)
    )
    spigot_relief = (
        cq.Workplane("XY")
        .workplane(offset=11.5)
        .circle((WELL_ID + 0.2) / 2.0)
        .extrude(11.5)
    )
    rod_bore = (
        cq.Workplane("XY")
        .circle((ROD_OD + 0.35) / 2.0)
        .extrude(cap_h + 2.0)
    )
    ds_bore = (
        cq.Workplane("XY")
        .center(18.0, 0.0)
        .circle(3.3)
        .extrude(cap_h + 2.0)
    )
    vent = (
        cq.Workplane("XY")
        .center(-18.0, 0.0)
        .circle(1.5)
        .extrude(cap_h + 2.0)
    )
    return body.cut(well_sock).cut(spigot_relief).cut(rod_bore).cut(ds_bore).cut(vent)


def make_smartwt_110mm_ultrasonic_cap():
    """
    Variant 1A (SmartWT 2025 / IRRI-Compliant 110 mm PVC Ultrasonic Top Cap).
    4x Ø5 mm side anti-condensation vents sit at Z=26.0 mm inside an 8 mm tall
    internal plenum ABOVE the 22 mm PVC socket so the PVC wall never blocks them.
    """
    body = cq.Workplane("XY").circle(CAP110_OD / 2.0).extrude(CAP110_H)
    pvc_sock = (
        cq.Workplane("XY")
        .circle((PVC110_OD + 0.6) / 2.0)
        .extrude(CAP110_SOCK_H)
    )
    plenum = (
        cq.Workplane("XY")
        .workplane(offset=CAP110_SOCK_H - 0.5)
        .circle(51.0)
        .extrude(CAP110_PLENUM_H + 0.5)
    )
    u_bore = cq.Workplane("XY").circle(ULTRA_BORE / 2.0).extrude(CAP110_H + 2.0)
    air_t = (
        cq.Workplane("XY")
        .center(32.0, 0.0)
        .circle(DS18_AIR_BORE / 2.0)
        .extrude(CAP110_H + 2.0)
    )
    wat_t = (
        cq.Workplane("XY")
        .center(-32.0, 0.0)
        .circle(DS18_AIR_BORE / 2.0)
        .extrude(CAP110_H + 2.0)
    )
    cap = body.cut(pvc_sock).cut(plenum).cut(u_bore).cut(air_t).cut(wat_t)

    for ang in (45.0, 135.0, 225.0, 315.0):
        v = (
            cq.Workplane("YZ")
            .circle(2.5)
            .extrude(CAP110_OD + 4.0, both=True)
            .rotate((0, 0, 0), (0, 0, 1), ang)
            .translate((0, 0, CAP110_SOCK_H + CAP110_PLENUM_H / 2.0))
        )
        cap = cap.cut(v)
    return cap


def check_stl_non_manifold(stl_path):
    try:
        import trimesh
        import numpy as np
        mesh = trimesh.load(stl_path, force="mesh")
        edges = mesh.edges_sorted
        _, counts = np.unique(edges, axis=0, return_counts=True)
        nm = int(np.sum(counts != 2))
        return nm
    except Exception:
        return -1


def export_part(name, shape, print_flip_x=False):
    step_path = os.path.join(STEP_DIR, f"{name}.step")
    stl_path = os.path.join(STL_DIR, f"{name}_print.stl")
    cq.exporters.export(shape, step_path)

    print_shape = shape.rotate((0, 0, 0), (1, 0, 0), 180.0) if print_flip_x else shape
    bb = print_shape.val().BoundingBox()
    print_shape = print_shape.translate((0, 0, -bb.zmin))
    cq.exporters.export(print_shape, stl_path, tolerance=0.02, angularTolerance=0.1)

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
    p1 = make_perf_segment()
    p2 = make_bottom_silt_sump_cap()
    p3, float_physics = make_mag_float_anti_jam()
    p4 = make_reed_top_cap_60mm()
    p5 = make_smartwt_110mm_ultrasonic_cap()

    print("=== Track 1 v2.3a Float Buoyancy Verification (float geometry from v2.2) ===")
    print(
        f"  Displaced Vol = {float_physics['displaced_volume_cm3']:.3f} cm3 "
        f"({float_physics['water_displaced_mass_g']:.2f} g water)"
    )
    print(
        f"  PETG Vol      = {float_physics['petg_volume_cm3']:.3f} cm3 "
        f"({float_physics['petg_mass_g']:.2f} g @ {PETG_DENSITY_G_CM3} g/cm3) "
        f"| Air Cavity = {float_physics['sealed_air_cavity_cm3']:.3f} cm3"
    )
    print(
        f"  Total Mass    = {float_physics['total_mass_g']:.2f} g "
        f"(incl. {MAGNET_MASS_G:.2f} g N52 magnet) "
        f"| Net Buoyancy = +{float_physics['net_buoyancy_g']:.2f} g"
    )
    print(
        f"  Buoyancy Margin = {float_physics['buoyancy_margin_pct']:.2f}% (>=40% ASSERT PASS) "
        f"| Excess Lift/Mass = +{float_physics['excess_lift_over_mass_pct']:.1f}%"
    )
    print(
        f"  Center of Mass  = {float_physics['center_of_mass_mm']} mm "
        f"| Pause Z = {float_physics['pause_z_mm']:.2f} mm "
        f"(after layer {float_physics['pause_completed_layers_0p20mm']}, "
        f"Bambu pause at layer {float_physics['bambu_studio_pause_layer_0p20mm']})"
    )

    print("=== Track 1 v2.3a Part Exports ===")
    parts_audit = [
        export_part("01_perf_segment_120mm", p1, print_flip_x=False),
        export_part("02_bottom_silt_sump_cap", p2, print_flip_x=False),
        export_part("03_mag_float_anti_jam", p3, print_flip_x=False),
        export_part("04_reed_top_cap_60mm", p4, print_flip_x=True),
        export_part("05_smartwt_110mm_ultrasonic_cap", p5, print_flip_x=True),
    ]

    asm_shapes = [
        ("sump", p2),
        ("well", p1.translate((0, 0, SUMP_H))),
        ("float", p3.translate((0, 0, SUMP_H + 20.0))),
        ("top_cap", p4.translate((0, 0, SUMP_H + SEG_H - 12.0))),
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
    assy.save(os.path.join(STEP_DIR, "AGRI_GRID_Track1_v2_3a_AWD_assembly.step"))

    total_vol = sum(p["volume_cm3"] for p in parts_audit)
    audit = {
        "version": "Track1_v2.3a_HollowBuoyantFloat",
        "stl_tolerance_mm": 0.02,
        "parts": parts_audit,
        "total_volume_cm3": round(total_vol, 2),
        "max_clash_mm3": round(max_clash, 6),
        "float_buoyancy_audit": float_physics,
    }
    with open(os.path.join(OUT_DIR, "track1_audit.json"), "w") as f:
        json.dump(audit, f, indent=2)

    print(
        f"Track 1 v2.3a COMPLETE | total_vol={total_vol:.2f} cm3 "
        f"| max_clash={max_clash:.6f} mm3 | margin={float_physics['buoyancy_margin_pct']:.2f}%"
    )


if __name__ == "__main__":
    main()
