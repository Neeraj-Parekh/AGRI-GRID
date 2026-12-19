"""
AGRI-GRID P1 — Field Node A1 Weatherproof Enclosure (v2.3a)

v2.3a review fixes (19 Dec 2026):
  - Lid tongue 1.60 -> 0.50 mm: a 2.0 mm cord in the 2.0 mm groove is now squeezed
    about 25% (normal for a static face seal) instead of ~80% (lid would not close).
  - The five loose-module boss sets are replaced by one carrier board (the AGRI-GRID
    Node A1 mainboard, 95 x 60 mm, or the 90 x 70 mm perfboard cut to 95 x 60) on four
    8 mm M3 bosses, plus the 2S2P holder turned lengthwise along the left wall.
    Real ESP32 DevKit, buck, RTC and microSD modules do not have four corner holes.
  - Output folder can be set with the AGRI_ENCLOSURE_OUT environment variable.
Target Printer: Bambu Lab A1 (256 x 256 x 256 mm, 0.4 mm nozzle, PETG HS, 0.20 mm layers)

Outer Envelope: 150.0 x 110.0 x 70.0 mm (Base 58.0 mm + Lid 12.0 mm)

Parts exported to enclosure_v23/stl_print/ and enclosure_v23/step/:
  (a) 01_enclosure_base (150 x 110 x 58 mm):
      - 3.0 mm perimeter walls & 3.0 mm solid waterproof floor, R=8.0 mm outer corners.
      - Internal M3 mounting bosses (Ø6.4 mm OD, Ø2.8 mm pilot, 6.0 mm standoff height)
        arranged with >= 4 mm routing channels and zero clash for (v2.3a):
          * 2S2P 18650 Battery Holder (42 x 76 mm, lengthwise on the left wall)
          * Node A1 carrier board 95 x 60 mm on 4x 8 mm M3 bosses at the board's own
            holes (ESP32 DevKit, RTC, microSD and 5 V regulator all sit on the board)
      - 4 full-height corner M4 bosses at (+/-65.0, +/-45.0 mm) with blind top M4
        lid-screw bores (14 mm deep) and blind rear M4 pole-bracket bores (10 mm deep,
        zero floor penetration into the waterproof electronics cavity).
      - 2.5 mm wide x 2.0 mm deep perimeter gasket groove on the 5.5 mm upper rim lip.
      - 3 cable gland ports on bottom (-Y) wall: 2x PG7 (Ø12.5 mm) + 1x PG9 (Ø15.2 mm).
  (b) 02_enclosure_lid (150 x 110 x 12 mm):
      - Perimeter compression tongue (2.10 mm wide x 0.50 mm tall -> 0.20 mm radial
        clearance on both walls of the 2.50 mm base gasket groove; squeezes a 2.0 mm
        silicone cord by 0.5 mm = 25%).
      - 4 counterbored M4 holes (Ø4.4 mm through, Ø8.2 x 4.5 mm SHCS counterbore).
  (c) 03_pole_mount_bracket:
      - Rear cylindrical saddle engineered for 110 mm OD PVC stilling well riser
        (R_saddle = 55.5 mm) with 4x M4 mounting holes matching the base corner columns
        and dual upper/lower stainless hose-clamp / heavy-duty zip-tie channels
        (14.0 x 4.2 mm slots).
"""

import json
import os
import cadquery as cq

OUT_DIR = os.environ.get("AGRI_ENCLOSURE_OUT", "/home/mitaoe/agri-grid-dual-track/enclosure_v23")
STEP_DIR = os.path.join(OUT_DIR, "step")
STL_DIR = os.path.join(OUT_DIR, "stl_print")
os.makedirs(STEP_DIR, exist_ok=True)
os.makedirs(STL_DIR, exist_ok=True)

# ── Primary Outer Dimensions (mm) ───────────────────────────────────────────
BOX_L = 150.0           # X dimension
BOX_W = 110.0           # Y dimension
BASE_H = 58.0           # Base housing height (Z: 0..58)
LID_H = 12.0            # Lid body height (Z: 58..70 assembled -> 70.0 mm total)
TOTAL_H = BASE_H + LID_H
CORNER_R = 8.0          # Outer corner fillet radius

WALL_T = 3.0            # Main perimeter wall thickness
FLOOR_T = 3.0           # Solid bottom/rear floor thickness
RIM_T = 5.5             # Top thickened gasket rim width (Z: 50..58 mm)
RIM_Z0 = 50.0           # Start of thickened top rim (with 45-deg printable ramp below)

# Perimeter Gasket Groove (Base) & Compression Tongue (Lid)
GROOVE_W = 2.50         # Groove width (mm)
GROOVE_D = 2.00         # Groove depth into base top face (Z: 56..58 mm)
GROOVE_OUTER_OFF = 1.50 # Distance from outer perimeter to groove outer edge
TONGUE_CLEAR = 0.20     # Clearance on BOTH inner & outer walls of groove
TONGUE_W = GROOVE_W - 2.0 * TONGUE_CLEAR  # 2.10 mm
TONGUE_H = 0.50         # v2.3a: was 1.60 (crushed a 2 mm cord by 80%). 0.50 -> 25% squeeze
GASKET_CORD_D = 2.00    # Ø2.0 mm silicone cord laid in the groove
GASKET_SQUEEZE_RANGE = (0.15, 0.35)  # usual static face-seal squeeze

# 4 Corner M4 Bosses (solid full-height columns cleanly merged into rim shelf)
CORNER_BOSS_XY = [(-65.5, -45.5), (65.5, -45.5), (-65.5, 45.5), (65.5, 45.5)]
CORNER_BOSS_OD = 9.4    # r=4.7 -> reaches 70.2/50.2 (0.7 mm merge into rim, 0.8 mm clear of groove)
M4_PILOT_D = 3.5        # Self-tapping M4 pilot bore in PETG (or ream for heat-set)
M4_CLEAR_D = 4.4        # M4 clearance hole in lid & bracket
M4_CBORE_D = 8.2        # M4 socket-head cap screw counterbore
M4_CBORE_D_DEPTH = 4.5

# Cable Gland Ports on bottom (-Y) wall
GLAND_Z = 24.0
PG7_D = 12.5
PG9_D = 15.2
GLAND_PORTS = [
    ("PG7_left",  -38.0, PG7_D),
    ("PG9_mid",     0.0, PG9_D),
    ("PG7_right",  38.0, PG7_D),
]

# Internal boards (v2.3a): (name, cx, cy, size_x, size_y, [boss xy...], boss_height)
# Carrier board frame: KiCad x right / y down from the board's top-left corner,
# mapped as X = -24.5 + x_pcb, Y = 30.0 - y_pcb (screw terminals face the -Y glands).
CARRIER_X0, CARRIER_Y0 = -24.5, 30.0
CARRIER_HOLES_PCB = [(3.5, 3.5), (91.5, 3.5), (4.0, 40.3), (88.5, 56.5)]
CARRIER_BOSS_H = 8.0    # clears THT leads and solder on the underside
BATT_CX, BATT_CY, BATT_SX, BATT_SY, BATT_INSET = -49.5, -2.0, 42.0, 76.0, 4.0
MODULES = [
    ("battery_2s2p_18650", BATT_CX, BATT_CY, BATT_SX, BATT_SY,
     [(BATT_CX + sx * (BATT_SX / 2 - BATT_INSET), BATT_CY + sy * (BATT_SY / 2 - BATT_INSET))
      for sx in (-1, 1) for sy in (-1, 1)], 6.0),
    ("node_a1_carrier_95x60", CARRIER_X0 + 47.5, CARRIER_Y0 - 30.0, 95.0, 60.0,
     [(CARRIER_X0 + x, CARRIER_Y0 - y) for x, y in CARRIER_HOLES_PCB], CARRIER_BOSS_H),
]
WALL_MARGIN = 1.5

M3_BOSS_OD = 6.4
M3_BOSS_H = 6.0         # Standoff height above internal floor (top at Z=9.0 mm)
M3_PILOT_D = 2.8        # Self-tapping M3 bore in PETG (5.5 mm blind depth)
M3_PILOT_DEPTH = 5.5

# Pole Mount Bracket (for 110 mm OD PVC Stilling Well Riser)
PVC_RISER_OD = 110.0
SADDLE_R = PVC_RISER_OD / 2.0 + 0.5  # 55.5 mm (0.5 mm radial clearance)
BRACKET_L = 144.0
BRACKET_W = 104.0
BRACKET_PLATE_T = 5.0
BRACKET_TOTAL_D = 24.0   # Depth behind enclosure base (Z: -24..0 mm)
STRAP_SLOT_W = 14.0      # Fits 12.7 mm stainless hose clamp or heavy-duty UV zip ties
STRAP_SLOT_T = 4.2       # Strap thickness passage
STRAP_Y_POS = (-26.0, 26.0)

PETG_DENSITY_G_CM3 = 1.27
STL_TOLERANCE_MM = 0.02


def rounded_rect_prism(length, width, height, radius, z0=0.0):
    """Create a Z-extruded rounded rectangle centered on XY from z0 to z0+height."""
    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .rect(length, width)
        .extrude(height)
        .edges("|Z")
        .fillet(radius)
    )


def verify_module_layout_clearances():
    """Assert zero overlap between internal PCB footprints, walls, and corner bosses."""
    inner_x = BOX_L / 2.0 - WALL_T  # 72.0
    inner_y = BOX_W / 2.0 - WALL_T  # 52.0
    boxes = []
    for name, cx, cy, sx, sy, holes, _bh in MODULES:
        x0, x1 = cx - sx / 2.0, cx + sx / 2.0
        y0, y1 = cy - sy / 2.0, cy + sy / 2.0
        assert x0 >= -inner_x + WALL_MARGIN and x1 <= inner_x - WALL_MARGIN, f"{name} breaches X wall"
        assert y0 >= -inner_y + 8.0 and y1 <= inner_y - WALL_MARGIN, f"{name} breaches Y wall/glands"
        for hx, hy in holes:
            assert x0 + 3.0 <= hx <= x1 - 3.0 and y0 + 3.0 <= hy <= y1 - 3.0, f"{name} boss off board"
        for bx, by in CORNER_BOSS_XY:
            br = CORNER_BOSS_OD / 2.0 + 0.5
            # Check bounding box clearance against corner boss circle
            dx = max(x0 - bx, 0.0, bx - x1)
            dy = max(y0 - by, 0.0, by - y1)
            dist = (dx * dx + dy * dy) ** 0.5
            assert dist >= br, f"{name} collides with corner boss ({bx},{by}): dist={dist:.2f}"
        boxes.append((name, x0, x1, y0, y1))

    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            n1, ax0, ax1, ay0, ay1 = boxes[i]
            n2, bx0, bx1, by0, by1 = boxes[j]
            ox = min(ax1, bx1) - max(ax0, bx0)
            oy = min(ay1, by1) - max(ay0, by0)
            assert not (ox > -4.0 and oy > -4.0), (
                f"Modules {n1} and {n2} too close (<4 mm channel): ox={ox:.1f}, oy={oy:.1f}"
            )


def make_enclosure_base():
    """Part (a): 150 x 110 x 58 mm waterproof enclosure base."""
    verify_module_layout_clearances()

    # 1. Outer shell prism
    outer = rounded_rect_prism(BOX_L, BOX_W, BASE_H, CORNER_R, z0=0.0)

    # 2. Main internal cavity (3.0 mm walls, 3.0 mm floor) up to RIM_Z0 = 50.0 mm
    main_cav_l = BOX_L - 2.0 * WALL_T
    main_cav_w = BOX_W - 2.0 * WALL_T
    main_cav_r = max(CORNER_R - WALL_T, 2.0)
    ramp_h = RIM_T - WALL_T  # 2.5 mm -> exact 45-degree printable ramp!
    cav_lower = rounded_rect_prism(
        main_cav_l, main_cav_w, (RIM_Z0 - ramp_h) - FLOOR_T + 0.5, main_cav_r, z0=FLOOR_T
    )

    # Upper narrower cavity (leaves 5.5 mm thick top gasket rim)
    rim_cav_l = BOX_L - 2.0 * RIM_T
    rim_cav_w = BOX_W - 2.0 * RIM_T
    rim_cav_r = max(CORNER_R - RIM_T, 1.5)
    cav_upper = rounded_rect_prism(
        rim_cav_l, rim_cav_w, BASE_H - (RIM_Z0 - ramp_h) + 1.0, rim_cav_r, z0=RIM_Z0 - ramp_h - 0.1
    )

    # Clean 45-deg stepped loft between rounded-rectangle sketches (zero non-manifold slivers)
    s_bot = cq.Sketch().rect(main_cav_l, main_cav_w).vertices().fillet(main_cav_r)
    s_top = cq.Sketch().rect(rim_cav_l, rim_cav_w).vertices().fillet(rim_cav_r)
    cav_ramp = (
        cq.Workplane("XY")
        .workplane(offset=RIM_Z0 - ramp_h)
        .placeSketch(s_bot, s_top.moved(cq.Location((0, 0, ramp_h))))
        .loft()
    )

    base = outer.cut(cav_lower).cut(cav_ramp).cut(cav_upper)

    # 3. 2.5 x 2.0 mm perimeter gasket groove on top rim (Z: 56.0..58.0 mm)
    g_out_l = BOX_L - 2.0 * GROOVE_OUTER_OFF
    g_out_w = BOX_W - 2.0 * GROOVE_OUTER_OFF
    g_out_r = max(CORNER_R - GROOVE_OUTER_OFF, 1.5)
    g_in_off = GROOVE_OUTER_OFF + GROOVE_W  # 4.0 mm
    g_in_l = BOX_L - 2.0 * g_in_off
    g_in_w = BOX_W - 2.0 * g_in_off
    g_in_r = max(CORNER_R - g_in_off, 1.5)

    groove_outer = rounded_rect_prism(g_out_l, g_out_w, GROOVE_D + 0.5, g_out_r, z0=BASE_H - GROOVE_D)
    groove_inner = rounded_rect_prism(g_in_l, g_in_w, GROOVE_D + 1.0, g_in_r, z0=BASE_H - GROOVE_D - 0.2)
    groove = groove_outer.cut(groove_inner)
    base = base.cut(groove)

    # 4. 4 Full-height corner M4 bosses (solid columns Z: 0..58 mm)
    for bx, by in CORNER_BOSS_XY:
        col = (
            cq.Workplane("XY")
            .center(bx, by)
            .circle(CORNER_BOSS_OD / 2.0)
            .extrude(BASE_H)
        )
        base = base.union(col)

    # Cut blind top M4 lid-screw pilot holes (14 mm deep) & blind rear M4 bracket holes (10 mm deep)
    for bx, by in CORNER_BOSS_XY:
        top_hole = (
            cq.Workplane("XY")
            .workplane(offset=BASE_H - 14.0)
            .center(bx, by)
            .circle(M4_PILOT_D / 2.0)
            .extrude(15.0)
        )
        rear_hole = (
            cq.Workplane("XY")
            .workplane(offset=-0.5)
            .center(bx, by)
            .circle(M4_PILOT_D / 2.0)
            .extrude(10.5)
        )
        base = base.cut(top_hole).cut(rear_hole)

    # 5. Internal M3 mounting bosses for all 5 electronics modules
    boss_solid = None
    hole_solid = None
    for _, cx, cy, sx, sy, holes, boss_h in MODULES:
        for px, py in holes:
                b = (
                    cq.Workplane("XY")
                    .workplane(offset=FLOOR_T - 0.5)
                    .center(px, py)
                    .circle(M3_BOSS_OD / 2.0)
                    .extrude(boss_h + 0.5)
                )
                h = (
                    cq.Workplane("XY")
                    .workplane(offset=FLOOR_T + boss_h - M3_PILOT_DEPTH)
                    .center(px, py)
                    .circle(M3_PILOT_D / 2.0)
                    .extrude(M3_PILOT_DEPTH + 0.5)
                )
                boss_solid = b if boss_solid is None else boss_solid.union(b)
                hole_solid = h if hole_solid is None else hole_solid.union(h)

    base = base.union(boss_solid).cut(hole_solid)

    # 6. 3 Cable gland ports on bottom (-Y) wall (2x PG7 Ø12.5 mm, 1x PG9 Ø15.2 mm)
    for _, gx, gd in GLAND_PORTS:
        bore = (
            cq.Workplane("XZ")
            .workplane(offset=BOX_W / 2.0 - 8.0)
            .center(gx, GLAND_Z)
            .circle(gd / 2.0)
            .extrude(14.0)
        )
        base = base.cut(bore)

    return base


def make_enclosure_lid():
    """Part (b): 150 x 110 x 12 mm lid with compression tongue & 4 counterbored M4 holes."""
    # Assembled coordinate frame: lid main body Z = 0..12.0 mm, tongue Z = -1.6..0.0 mm
    lid_roof_t = 3.5

    outer = rounded_rect_prism(BOX_L, BOX_W, LID_H, CORNER_R, z0=0.0)
    # Subtle 1.0 mm top perimeter chamfer for clean industrial aesthetics
    outer = outer.faces(">Z").edges().chamfer(1.0)

    # Hollow underside recess (leaves 3.5 mm roof + 5.5 mm outer wall)
    cav_l = BOX_L - 2.0 * RIM_T
    cav_w = BOX_W - 2.0 * RIM_T
    cav_r = max(CORNER_R - RIM_T, 1.5)
    cavity = rounded_rect_prism(cav_l, cav_w, LID_H - lid_roof_t + 0.5, cav_r, z0=-0.5)
    lid = outer.cut(cavity)

    # Reinforce 4 corner M4 bosses inside lid cavity
    for bx, by in CORNER_BOSS_XY:
        pad = (
            cq.Workplane("XY")
            .center(bx, by)
            .circle((M4_CBORE_D + 3.0) / 2.0)
            .extrude(LID_H - 0.5)
        )
        lid = lid.union(pad)

    # Compression tongue fitting base gasket groove with 0.20 mm clearance on both sides
    t_out_off = GROOVE_OUTER_OFF + TONGUE_CLEAR         # 1.70 mm
    t_in_off = GROOVE_OUTER_OFF + GROOVE_W - TONGUE_CLEAR  # 3.80 mm
    t_out_l = BOX_L - 2.0 * t_out_off
    t_out_w = BOX_W - 2.0 * t_out_off
    t_out_r = max(CORNER_R - t_out_off, 1.5)
    t_in_l = BOX_L - 2.0 * t_in_off
    t_in_w = BOX_W - 2.0 * t_in_off
    t_in_r = max(CORNER_R - t_in_off, 1.5)

    tongue_outer = rounded_rect_prism(t_out_l, t_out_w, TONGUE_H + 0.5, t_out_r, z0=-TONGUE_H)
    tongue_inner = rounded_rect_prism(t_in_l, t_in_w, TONGUE_H + 1.0, t_in_r, z0=-TONGUE_H - 0.2)
    tongue = tongue_outer.cut(tongue_inner)
    lid = lid.union(tongue)

    # 4 Counterbored M4 holes
    for bx, by in CORNER_BOSS_XY:
        thru = (
            cq.Workplane("XY")
            .workplane(offset=-TONGUE_H - 1.0)
            .center(bx, by)
            .circle(M4_CLEAR_D / 2.0)
            .extrude(LID_H + TONGUE_H + 2.0)
        )
        cbore = (
            cq.Workplane("XY")
            .workplane(offset=LID_H - M4_CBORE_D_DEPTH)
            .center(bx, by)
            .circle(M4_CBORE_D / 2.0)
            .extrude(M4_CBORE_D_DEPTH + 1.0)
        )
        lid = lid.cut(thru).cut(cbore)

    return lid


def make_pole_mount_bracket():
    """
    Part (c): Rear mounting bracket with cylindrical 110 mm PVC saddle & dual
    hose-clamp / zip-tie strap tunnels.
    Assembled coordinate frame: Z = -24.0..0.0 mm (front face mates to base Z=0.0).
    """
    # 1. Flat rear mounting plate matching base corner bolt pattern (+/-65, +/-45)
    plate = rounded_rect_prism(BRACKET_L, BRACKET_W, BRACKET_PLATE_T, 6.0, z0=-BRACKET_PLATE_T)

    # 2. Central saddle block extending backward to embrace 110 mm PVC stilling well
    saddle_x = 96.0
    saddle_y = 92.0
    saddle_blk = rounded_rect_prism(
        saddle_x, saddle_y, BRACKET_TOTAL_D - BRACKET_PLATE_T + 1.0, 4.0, z0=-BRACKET_TOTAL_D
    )
    bracket = plate.union(saddle_blk)

    # 3. Cut cylindrical saddle for 110 mm PVC riser (axis along Y, apex at Z = -11.0 mm)
    # Center of PVC pipe sits at (X=0, Z = -(11.0 + SADDLE_R) = -66.5 mm)
    pipe_center_z = -(11.0 + SADDLE_R)
    pipe_cut = (
        cq.Workplane("XZ")
        .workplane(offset=-BRACKET_W / 2.0 - 5.0)
        .center(0.0, pipe_center_z)
        .circle(SADDLE_R)
        .extrude(BRACKET_W + 10.0)
    )
    bracket = bracket.cut(pipe_cut)

    # 4. Dual horizontal hose-clamp / heavy-duty zip-tie pass-through channels (Y = +/-26 mm)
    # Tunnels run straight through X between Z = -8.6..-4.4 mm (4.2 mm tall x 14.0 mm wide),
    # leaving 4.4 mm solid front wall and 2.4 mm solid bridge behind the strap.
    for sy in STRAP_Y_POS:
        slot = (
            cq.Workplane("XY")
            .workplane(offset=-8.6)
            .center(0.0, sy)
            .rect(saddle_x + 10.0, STRAP_SLOT_W)
            .extrude(STRAP_SLOT_T)
        )
        bracket = bracket.cut(slot)

    # 5. Weight-saving relief windows on left & right mounting wings (X=+/-60, Y=0)
    for wx in (-60.0, 60.0):
        win = (
            cq.Workplane("XY")
            .workplane(offset=-BRACKET_PLATE_T - 1.0)
            .center(wx, 0.0)
            .rect(12.0, 56.0)
            .extrude(BRACKET_PLATE_T + 2.0)
            .edges("|Z")
            .fillet(4.0)
        )
        bracket = bracket.cut(win)

    # 6. 4 M4 mounting clearance holes on plate corners matching base columns (+/-65.5, +/-45.5)
    for bx, by in CORNER_BOSS_XY:
        hole = (
            cq.Workplane("XY")
            .workplane(offset=-BRACKET_TOTAL_D - 1.0)
            .center(bx, by)
            .circle(M4_CLEAR_D / 2.0)
            .extrude(BRACKET_TOTAL_D + 2.0)
        )
        bracket = bracket.cut(hole)

    return bracket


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


def export_part(name, shape, print_rot_x=0.0):
    step_path = os.path.join(STEP_DIR, f"{name}.step")
    stl_path = os.path.join(STL_DIR, f"{name}_print.stl")
    cq.exporters.export(shape, step_path)

    print_shape = (
        shape.rotate((0, 0, 0), (1, 0, 0), print_rot_x)
        if abs(print_rot_x) > 1e-6
        else shape
    )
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
    mass_g = vol_cm3 * PETG_DENSITY_G_CM3
    nm = check_stl_non_manifold(stl_path)
    fits_a1 = (bb2.xlen <= 250.0 and bb2.ylen <= 250.0 and bb2.zlen <= 250.0)
    assert nm == 0, f"Non-manifold edges detected in {name}: nm={nm}"
    assert fits_a1, f"Part {name} exceeds Bambu A1 build volume!"
    print(
        f"  {name:26s} | bbox={bb2.xlen:5.1f}x{bb2.ylen:5.1f}x{bb2.zlen:5.1f} mm "
        f"| vol={vol_cm3:6.2f} cm3 | mass={mass_g:6.1f} g | nm={nm} | A1={fits_a1}"
    )
    return {
        "name": name,
        "print_bbox_mm": [round(bb2.xlen, 2), round(bb2.ylen, 2), round(bb2.zlen, 2)],
        "assembled_bbox_mm": [
            round(shape.val().BoundingBox().xlen, 2),
            round(shape.val().BoundingBox().ylen, 2),
            round(shape.val().BoundingBox().zlen, 2),
        ],
        "volume_cm3": round(vol_cm3, 2),
        "est_petg_mass_g": round(mass_g, 1),
        "non_manifold_edges": nm,
        "fits_bambu_a1": fits_a1,
    }


def main():
    p_base = make_enclosure_base()
    p_lid = make_enclosure_lid()
    p_bracket = make_pole_mount_bracket()

    print("=== Field Node A1 Enclosure v2.3a Part Exports ===")
    parts_audit = [
        export_part("01_enclosure_base", p_base, print_rot_x=0.0),
        export_part("02_enclosure_lid", p_lid, print_rot_x=180.0),
        export_part("03_pole_mount_bracket", p_bracket, print_rot_x=180.0)  # v2.3b: flat, front face on the bed (was standing 104 mm tall on a 667 mm2 foot),
    ]

    # Check assembled outer envelope (Base Z=0..58 + Lid Z=58..70 = 150 x 110 x 70 mm)
    asm_base = p_base
    asm_lid = p_lid.translate((0.0, 0.0, BASE_H))
    asm_bracket = p_bracket  # already Z = -24..0 mm

    box_bb = asm_base.union(asm_lid).val().BoundingBox()
    assert abs(box_bb.xlen - BOX_L) < 0.05, f"Outer X mismatch: {box_bb.xlen}"
    assert abs(box_bb.ylen - BOX_W) < 0.05, f"Outer Y mismatch: {box_bb.ylen}"
    assert abs(box_bb.zlen - TOTAL_H) < 0.05, f"Outer Z mismatch: {box_bb.zlen}"

    # v2.3a: gasket squeeze check. The cord fills the groove to the rim face (Z=58);
    # the tongue presses it down by TONGUE_H when the lid seats on the rim.
    squeeze = TONGUE_H / GASKET_CORD_D
    assert GROOVE_D >= GASKET_CORD_D - 1e-6, "groove shallower than cord"
    assert GASKET_SQUEEZE_RANGE[0] <= squeeze <= GASKET_SQUEEZE_RANGE[1], f"cord squeeze {squeeze:.2f}"
    tongue_probe = asm_lid.intersect(
        cq.Workplane("XY").box(BOX_L, BOX_W, 5.0, centered=(True, True, False)).translate((0, 0, BASE_H - 5.0))
    )
    tz = tongue_probe.val().BoundingBox()
    assert abs(tz.zmin - (BASE_H - TONGUE_H)) < 0.01, f"tongue bottom at {tz.zmin}"
    print(f"  gasket: tongue {TONGUE_W:.2f} x {TONGUE_H:.2f} mm in {GROOVE_W:.2f} x {GROOVE_D:.2f} groove -> cord squeeze {100*squeeze:.0f}%")

    # Verify ZERO clash across all 3 assembled parts
    asm_shapes = [
        ("enclosure_base", asm_base),
        ("enclosure_lid", asm_lid),
        ("pole_mount_bracket", asm_bracket),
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
    assy.save(os.path.join(STEP_DIR, "AGRI_GRID_FieldNodeA1_Enclosure_v2_3a_assembly.step"))

    total_vol = sum(p["volume_cm3"] for p in parts_audit)
    total_mass = sum(p["est_petg_mass_g"] for p in parts_audit)
    audit = {
        "version": "FieldNodeA1_Enclosure_v2.3a",
        "outer_housing_mm": [BOX_L, BOX_W, TOTAL_H],
        "base_height_mm": BASE_H,
        "lid_height_mm": LID_H,
        "wall_thickness_mm": WALL_T,
        "gasket_groove_mm": {"width": GROOVE_W, "depth": GROOVE_D},
        "lid_tongue_mm": {
            "width": TONGUE_W,
            "height": TONGUE_H,
            "radial_clearance": TONGUE_CLEAR,
            "gasket_cord_d": GASKET_CORD_D,
            "cord_squeeze_pct": round(100.0 * squeeze, 1),
        },
        "cable_gland_ports_mm": [
            {"name": n, "x_mm": x, "z_mm": GLAND_Z, "diameter_mm": d}
            for n, x, d in GLAND_PORTS
        ],
        "internal_modules_mm": [
            {
                "name": n,
                "center_xy_mm": [cx, cy],
                "footprint_mm": [sx, sy],
                "boss_xy_mm": [[round(x, 2), round(y, 2)] for x, y in holes],
                "boss_spec": f"{len(holes)}x M3 (OD 6.4 mm, pilot 2.8 mm, H {bh:.1f} mm)",
            }
            for n, cx, cy, sx, sy, holes, bh in MODULES
        ],
        "pole_mount_pvc_od_mm": PVC_RISER_OD,
        "stl_tolerance_mm": STL_TOLERANCE_MM,
        "petg_density_g_cm3": PETG_DENSITY_G_CM3,
        "parts": parts_audit,
        "total_volume_cm3": round(total_vol, 2),
        "total_est_petg_mass_g": round(total_mass, 1),
        "max_clash_mm3": round(max_clash, 6),
    }
    with open(os.path.join(OUT_DIR, "enclosure_audit.json"), "w") as f:
        json.dump(audit, f, indent=2)

    print(
        f"Enclosure v2.3a COMPLETE | outer={box_bb.xlen:.1f}x{box_bb.ylen:.1f}x{box_bb.zlen:.1f} mm "
        f"| total_vol={total_vol:.2f} cm3 | est_mass={total_mass:.1f} g | max_clash={max_clash:.6f} mm3"
    )


if __name__ == "__main__":
    main()
