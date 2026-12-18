"""
AGRI-GRID P1 - Dual-Track v2.4 printable CAD (all printed parts, one script)
==========================================================================
Printer : Bambu Lab A1 (256 x 256 x 256 mm), 0.4 mm nozzle, PETG HF 1.75 mm
Units   : mm.  Every part is modelled in its *installed* orientation and is
          turned to its *print* orientation only at STL export.

Parts
-----
Stream 1B  (60 mm float + reed-ladder well, no ultrasonic)
  01_perf_segment_120mm       x2  stackable perforated well segment
  02_bottom_silt_sump_cap     x1  25 mm silt sump + rod socket
  03_mag_float_anti_jam       x1  float with 2 x (8x3 mm) magnet pockets, pause print
  04_reed_top_cap_60mm        x1  top cap, rod bore, DS18B20 bore, vent
  06_reed_ladder_jig          x1  strip that spaces the reeds inside the 12 mm tube
Stream 1A  (110 mm PVC ultrasonic well, SmartWT style)
  05_smartwt_110mm_ultrasonic_cap   x1
  05b_110_socket_fit_ring           x1  14 g test ring: print before the cap
Stream 2   (8-15 MHz C-ring VWC probe inside 32 mm PVC conduit)
  S2_00_conduit_fit_coupon    x1  stepped plug: tells you the carrier OD to use
  S2_01_cring_cartridge       x2  carrier for 2 copper C-rings + oscillator board
  S2_02_spacer_A / _B         x1 each  set the depth of each cartridge
  S2_03_nose_plug             x1  epoxied nose, 3.5 mm breather
  S2_04_top_cap_pg7           x1  O-ring sealed top cap with PG7 gland hole
  S2_05_surface_collar_120    x1  anti-bypass collar
  S2_06_spacer_C1 / C2_top    x1 each  lock the stack up to the cap (C2: big chamber up)
Electronics
  E_01_enclosure_base         x1  sealed box, 8 x PG7, 2 mm silicone-cord groove
  E_02_enclosure_lid          x1
  E_03_component_tray         x1  removable tray: ESP32 perfboard, JSN board, SD, BMS,
                                  relay, 2S2P pack bay
  E_04_post_bracket           x1  hangs the box glands-down on a 25-50 mm post

v2.2, v2.3 and v2.4 changes from the supplied Track 1 v2.1 script are listed in CHANGES at the
bottom of this file and in the print guide.
"""

import json
import math
import os
import sys

import cadquery as cq

ROOT = os.environ.get("AGRI_CAD_OUT", "/mnt/project-files/agri-grid-cad")
STEP_DIR = os.path.join(ROOT, "step")
STL_DIR = os.path.join(ROOT, "stl")
for d in (STEP_DIR, STL_DIR):
    os.makedirs(d, exist_ok=True)

# --------------------------------------------------------------------------
# PETG-on-A1 fit allowances (see print guide section "Tolerances")
# Printed holes come out ~0.1-0.2 mm under size on the diameter and outer
# walls ~0.05-0.1 mm over size, so nominal CAD values below already include:
FIT_SLIP_HOLE = 0.35     # diameter added to a hole that must slide on a part
FIT_PRESS_HOLE = 0.15    # diameter added for a snug / glued fit
LAYER = 0.20
FIRST_LAYER = 0.20

# ==========================================================================
# STREAM 1B - 60 mm stackable well with magnetic float + reed ladder
# ==========================================================================
WELL_OD = 60.0
WELL_ID = 52.0
SEG_H = 120.0
LIP_H = 10.0
LIP_CLEAR = 0.25          # radial, spigot -> next segment bore
PERF_D = 5.0
PERF_Z = (28.0, 60.0, 92.0)
N_SEGMENTS = 2            # +5 to -15 cm span needs >= 200 mm of slotted well

SUMP_H = 25.0
SUMP_BASE_T = 4.0
SUMP_SOCK_D = 12.0

ROD_OD = 12.0             # smooth PVC/acrylic TUBE 12 OD (reeds ride inside)
ROD_ID = 8.0              # assumed tube bore - measure yours
ROD_SOCK_D = ROD_OD + FIT_PRESS_HOLE + 0.20   # 12.35 as in v2.1
FLOAT_OD = 40.0
FLOAT_ID = ROD_OD + 1.4                       # 13.4 -> ~0.6 mm radial play printed
FLOAT_H = 30.0
MAG_D_NOM, MAG_H_NOM = 8.0, 3.0               # N52 disc magnets as bought
MAG_D = 8.5
MAG_H = 3.4
MAG_Z0 = 13.0
MAG_R = 13.35             # 2.40 mm solid wall inside and outside the pocket

TOPCAP_H = 30.0
TOPCAP_SOCK = 12.0

# ==========================================================================
# STREAM 1A - 110 mm PVC ultrasonic cap
# IS 13592 (SWR) 110 mm: mean OD 110.0-110.4, any-point OD 108.6-111.4,
# wall Type A 2.2-2.7, Type B 3.2-3.8   -> ID 102.4 .. 105.6
# ==========================================================================
PVC110_OD_MAX_MEAN = 110.4
PVC110_ID_MIN = 110.0 - 2 * 3.8         # 102.4 (Type B, thickest)
CAP110_SOCK_D = 111.0                   # v2.1 had 110.6 -> too tight (0.1 mm/side
                                        # at max mean OD before PETG shrink)
CAP110_OD = 119.0
CAP110_SOCK_H = 22.0
CAP110_PLENUM_H = 8.0
CAP110_ROOF_T = 10.0
CAP110_H = CAP110_SOCK_H + CAP110_PLENUM_H + CAP110_ROOF_T     # 40
CAP110_PLENUM_D = 101.6                 # stays inside ID_min so the rim seats
# JSN-SR04T(-2.0) transducer: body ~21.5-23.5 dia x 19-20 long, front ring 25,
# maker mounting hole 23 mm with rubber grip ribs (protosupplies, makerguides)
ULTRA_BORE = 23.0
ULTRA_FLANGE_D = 25.0
ULTRA_FLANGE_SEAT_D = 26.0
ULTRA_FLANGE_SEAT_T = 1.5
ULTRA_BODY_L = 20.0
DS18_PROBE_D = 6.0                      # stainless capsule 6 x 50 mm
DS18_AIR_BORE = DS18_PROBE_D + 0.6
CAP110_SCREW_D = 2.8                    # 2x radial M3 self-tapping into the PVC
# v2.3: both DS18B20 bores moved out from r 32 to r 44 so the hanging water-probe
# cable runs close to the pipe wall, not through the middle of the sonar cone
# (JSN-SR04T beam ~60-75 deg; wall echoes are the known failure in pipes, SmartWT 2025)
DS18_R_110 = 44.0

# ==========================================================================
# STREAM 2 - 32 mm PVC conduit C-ring probe
# IS 9537-3 32 mm rigid conduit: OD 32.0 (-0.4); min ID light 28.6,
# medium 27.8, heavy 26.6  (Finolex catalogue)
# ==========================================================================
CONDUIT_OD = 32.0
CONDUIT_ID = float(os.environ.get("AGRI_CONDUIT_ID", "28.0"))   # MEASURE YOURS
CART_RADIAL_CLEAR = 0.15
CART_OD = CONDUIT_ID - 2 * CART_RADIAL_CLEAR
CART_BORE = 20.0
CART_L = 70.0
TAPE_W = 10.0             # 10 mm copper tape
BAND_W = TAPE_W + 0.2
BAND_GAP = 10.0           # edge-to-edge between the two C-rings
GROOVE_DEPTH = 0.04       # plan value; below FDM resolution, see guide
C_GAP_ARC = 4.0           # open land of the "C" (stops a shorted turn)
TUCK_SLIT_W = 1.0         # tape tail tucks through here into the bore
CARD_SLOT_W = 2.0         # v2.4 review: 1.8 printed ~1.65, too tight for a 1.6 +/-0.15 board
CARD_SLOT_DEPTH = 1.2
ENTRY_CHAMFER = 0.40

# v2.4: the oscillator board, its wiring and the stack lock.
# One perfboard strip per channel slides in the two card slots (board plane
# through the bore axis, YZ plane). Perfboard is 1.6 mm FR4/phenolic, 2.54 mm
# pitch (Robu / Probots listings), so a 22.0 mm strip is a 9-row strip with its
# edges sanded; the two edge rows sit in the slots and carry no parts.
CARRIER_W = 22.0
CARRIER_T = 1.6
CARRIER_L = 68.6          # 27 holes; the spacers' 20 mm bores trap it (1.4 mm axial play)
# component side = +X, the side of the C-ring land and tuck slits (key notch side)
ADAPT14 = (17.8, 17.8, 1.6)   # SOP14->DIP14 board (Probots/Kitsguru 17.78 sq), flush-soldered
ADAPT16 = (21.5, 17.5, 1.6)   # SOP16->DIP16 board, covers the 21 x 15.6 and 20 x 17 variants
ADAPT14_Z = (14.0, 31.8)      # cartridge-local z span of each adapter on the strip
ADAPT16_Z = (36.0, 57.5)
SOIC_KEEP_H = 2.0             # SOIC body 1.75 + solder
PIN_TAIL = 2.0                # header tails cut to 1.5 mm + solder fillet, cable side
CABLE6_OD = 6.5               # 6 x 0.25 mm2 shielded (Lapp 6.0 OD) + 0.5 envelope
CABLE6_X = -6.4               # cable runs on the -X (solder) side, clear of pin tails
CH2_BUNDLE_D = 3.5            # 3 x 26 AWG silicone wires CH1 -> CH2 (EN2, OUT2, GND)
S2_CAP_SCREW = (3.0, 6.0)     # M3 x 6 self-tapping pin through the cap into the conduit
SPACER_C_TOP_ABOVE_CONDUIT = 3.0   # top spacer pokes 3 mm into the cap chamber, 4 mm under the lock nut
SPACER_C_RELIEF = (24.6, 12.0)     # groove OD / height round the cap screw: conduit cut 450 +/-2 mm still clears

# probe depths (Z = 0 is the soil surface, negative is below ground)
CH1_CENTRE = -100.0
CH2_CENTRE = -200.0
CONDUIT_BOTTOM = -300.0
CONDUIT_TOP = +150.0      # cut the conduit to 450 mm
NOSE_SPIGOT_L = 20.0
NOSE_CONE_L = 35.0
NOSE_TIP_D = 16.0         # blunt 16 mm flat: bed contact for tip-down printing
BREATHER_D = 3.5

S2CAP_SOCK_D = CONDUIT_OD + 0.4
S2CAP_SOCK_H = 25.0
S2CAP_CHAMBER_H = 12.0
S2CAP_ROOF_T = 3.0        # PG7 thread is 8 mm long: 3 mm roof + ~5 mm locknut
S2CAP_CHAMBER_D = 29.8    # v2.4 review: fixed, not CONDUIT_ID, so every conduit variant's C2 fits
S2CAP_PG7_HOLE = 12.9     # vertical printed hole comes out ~0.2 small
S2CAP_WALL = 3.0
PG7_HOLE = 12.7           # PG7 major dia 12.5; +0.2 for PETG
ORING_CS = 2.0            # O-ring 31 x 2 (or 30 x 2) NBR
COLLAR_D = 120.0

# ==========================================================================
# ELECTRONICS ENCLOSURE
# ==========================================================================
ENC_IN_L, ENC_IN_W, ENC_IN_H = 200.0, 130.0, 62.0
ENC_WALL = 5.4          # v2.3: groove 2.7 wide leaves 1.35 mm each side
ENC_FLOOR = 3.0
ENC_R_OUT = 9.0         # v2.3: groove centre-line corner radius 6.3 >= 3 x cord dia
GASKET_W, GASKET_D = 2.7, 1.5       # 2.0 mm cord: 25 % squeeze, 78 % gland fill
                                    # (v2.2 had 2.4 wide = 87 % fill, over the 85 % limit)
GLAND_SPOT_D = 23.0     # inside spot-face round each PG7 hole: lock nuts are 15-19 AF (19 AF corners 21.9)
GLAND_WALL_AT_NUT = 3.0 # PG7 thread is 8 mm long: 3 mm wall + ~5 mm lock nut
LID_T = 3.5
LUG_D = 10.0
INSERT_HOLE_D, INSERT_HOLE_DEPTH = 4.0, 7.0   # M3 x 5.7 heat-set insert
M3_CLEAR = 3.4
M5_EAR_HOLE = 5.5        # v2.4 review: 5.2 printed ~5.0 = no clearance for M5
TRAY_T = 3.0
TRAY_BOSS_H = 5.0

# module footprints (L x W x max height), measured/catalogue values
ESP32_DEVKIT = (51.8, 28.2)          # DOIT DevKit V1 30-pin (mischianti)
PERFBOARD = (90.0, 70.0)             # 7 x 9 cm prototype board carrying ESP32
JSN_BOARD = (42.0, 29.0, 20.0)       # v2.4 research: 41-42 x 28.5-29 (datasheet, Hubtronics, v2.0)
MICROSD = (44.5, 24.5, 12.0)         # SPI micro-SD adapter: PCB 42, 45 with the card in
                                     # (v2.2 pocket 42.6 was too short for the card end)
DS3231 = (38.0, 22.0, 15.0)          # ZS-042 with CR2032 holder (sits on the perfboard)
BMS_2S = (50.0, 25.0, 8.0)           # generic 2S BMS envelope
RELAY_1CH = (50.0, 26.0, 19.0)       # 1-channel 5 V relay module
PACK_2S2P = (72.0, 40.0, 40.0)       # 4 x 18650 (18.4 x 65) in a 2x2 stack + wrap
BAY_IN = (82.0, 44.0)


# --------------------------------------------------------------------------
def cyl(d, h, z0=0.0, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2.0).extrude(h)


def tube(od, idd, h, z0=0.0):
    return cq.Workplane("XY").workplane(offset=z0).circle(od / 2.0).circle(idd / 2.0).extrude(h)


def radial_hole(d, length, z, ang_deg, r_start=0.0):
    """Horizontal hole along +X rotated by ang about Z, starting at r_start."""
    h = (cq.Workplane("YZ").workplane(offset=r_start).circle(d / 2.0).extrude(length)
         .translate((0, 0, z)).rotate((0, 0, 0), (0, 0, 1), ang_deg))
    return h


def revolve_profile(pts):
    """pts: list of (r, z) closed polygon in the XZ plane, revolved about Z."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360.0, (0, 0, 0), (0, 1, 0))


def chamfer_ring(r, z_edge, ch, bottom):
    """Ring that removes a 45 deg x ch chamfer from the outer edge of a cylinder
    of radius r at height z_edge (bottom=True: edge is the bottom face)."""
    if bottom:
        pts = [(r - ch, z_edge - 0.01), (r + 0.5, z_edge - 0.01), (r + 0.5, z_edge + ch + 0.5), (r, z_edge + ch)]
        pts = [(r - ch - 0.01, z_edge - 0.01), (r + 0.5, z_edge - 0.01), (r + 0.5, z_edge + ch + 0.51)]
    else:
        pts = [(r - ch - 0.01, z_edge + 0.01), (r + 0.5, z_edge + 0.01), (r + 0.5, z_edge - ch - 0.51)]
    return revolve_profile(pts)


# ==========================================================================
# STREAM 1B
# ==========================================================================
def make_perf_segment():
    seg = tube(WELL_OD, WELL_ID, SEG_H)
    sp_od = WELL_ID - 2 * LIP_CLEAR
    sp_id = sp_od - 4.0
    # v2.1 BUG FIX: the spigot (OD 51.5) never touched the 52 mm bore, so it was a
    # separate floating ring. An inward collar with a 45 deg underside now carries it.
    r_w, r_s = WELL_ID / 2.0, sp_id / 2.0
    collar = revolve_profile([(r_w + 0.3, SEG_H - 6.0 - (r_w - r_s) - 0.3), (r_s, SEG_H - 6.0),
                              (r_s, SEG_H), (r_w + 0.3, SEG_H)])
    seg = seg.union(collar)
    seg = seg.union(tube(sp_od, sp_id, LIP_H, SEG_H))
    for z in PERF_Z:
        for i in range(8):
            seg = seg.cut(radial_hole(PERF_D, WELL_OD, z, i * 45.0 + (22.5 if z == 60.0 else 0.0),
                                      r_start=WELL_ID / 2.0 - 2.0))
    # 0.8 mm entry chamfer inside the bottom so the next spigot finds the bore
    ch = (cq.Workplane("XY").workplane(offset=-0.01).circle(WELL_ID / 2.0 + 0.8)
          .workplane(offset=0.81).circle(WELL_ID / 2.0).loft())
    return seg.cut(ch)


def make_bottom_silt_sump_cap():
    skirt_od = WELL_OD + 6.0
    skirt_id = WELL_OD + 2 * LIP_CLEAR
    cap = cyl(skirt_od, SUMP_H + SUMP_SOCK_D)
    cap = cap.cut(cyl(skirt_id, SUMP_SOCK_D + 2.0, SUMP_H))
    cap = cap.cut(cyl(WELL_ID - 6.0, SUMP_H - SUMP_BASE_T + 2.0, SUMP_BASE_T))
    cap = cap.union(cyl(19.0, SUMP_H - SUMP_BASE_T, SUMP_BASE_T))
    cap = cap.cut(cyl(ROD_SOCK_D, SUMP_H, SUMP_BASE_T + 2.0))
    return cap


def float_pocket_solids():
    out = []
    for ang in (0.0, 180.0):
        px = MAG_R * math.cos(math.radians(ang))
        py = MAG_R * math.sin(math.radians(ang))
        out.append(cyl(MAG_D, MAG_H, MAG_Z0, px, py))
    return out


def make_mag_float_anti_jam():
    body = tube(FLOAT_OD, FLOAT_ID, FLOAT_H)
    top_cham = (cq.Workplane("XY").workplane(offset=FLOAT_H - 1.5).circle(FLOAT_ID / 2.0)
                .workplane(offset=1.6).circle(FLOAT_ID / 2.0 + 1.6).loft())
    bot_cham = (cq.Workplane("XY").workplane(offset=-0.1).circle(FLOAT_ID / 2.0 + 1.6)
                .workplane(offset=1.6).circle(FLOAT_ID / 2.0).loft())
    body = body.cut(top_cham).cut(bot_cham)
    # 0.6 mm outer edge breaks: less snagging on the well wall / spigot rings
    body = body.faces(">Z or <Z").edges(cq.selectors.RadiusNthSelector(1)).chamfer(0.6)
    for p in float_pocket_solids():
        body = body.cut(p)
    return body


def make_reed_top_cap_60mm():
    cap_od = WELL_OD + 6.0
    body = cyl(cap_od, TOPCAP_H)
    body = body.cut(cyl(WELL_OD + 2 * LIP_CLEAR, TOPCAP_SOCK))
    body = body.cut(cyl(WELL_ID + 0.2, 11.5, TOPCAP_SOCK - 0.5))
    body = body.cut(cyl(ROD_OD + FIT_SLIP_HOLE, TOPCAP_H + 2.0, -1.0))
    body = body.cut(cyl(DS18_PROBE_D + 0.6, TOPCAP_H + 2.0, -1.0, 18.0, 0.0))
    body = body.cut(cyl(3.0, TOPCAP_H + 2.0, -1.0, -18.0, 0.0))
    return body


def make_reed_ladder_jig(n_reeds=8, pitch=25.0):
    """Strip that slides inside the 12 mm rod tube (ID ~8) and fixes reed pitch.
    Cross-section 6.6 x 3.0 (diagonal 7.25 < 8.0). Top channel 2.6 wide x 1.8 deep
    for 2 mm glass reeds, 1/4 W resistors and the 2 wires; edge notches mark
    each reed centre. Print lying flat."""
    w, t = 6.6, 3.0
    margin = 15.0
    L = (n_reeds - 1) * pitch + 2 * margin
    strip = cq.Workplane("XY").box(L, w, t, centered=(False, True, False))
    strip = strip.cut(cq.Workplane("XY").workplane(offset=t - 1.8)
                      .center(L / 2.0, 0).rect(L - 4.0, 2.6).extrude(2.0))
    for i in range(n_reeds):
        x = margin + i * pitch
        for sy in (-1, 1):
            strip = strip.cut(cq.Workplane("XY").center(x, sy * (w / 2.0))
                              .rect(0.8, 1.0).extrude(t + 1.0))
    # zero mark: a full-width V at the datum end
    strip = strip.cut(cq.Workplane("XY").center(margin - pitch / 2.0, 0)
                      .rect(0.6, w + 1.0).extrude(0.5))
    return strip, {"length_mm": round(L, 1), "pitch_mm": pitch, "reeds": n_reeds,
                   "first_reed_from_end_mm": margin}


# ==========================================================================
# STREAM 1A
# ==========================================================================
def make_smartwt_110mm_ultrasonic_cap():
    body = cyl(CAP110_OD, CAP110_H)
    body = body.cut(cyl(CAP110_SOCK_D, CAP110_SOCK_H))
    # 1 mm x 45 deg lead-in on the socket mouth
    lead = (cq.Workplane("XY").workplane(offset=-0.01).circle(CAP110_SOCK_D / 2.0 + 1.0)
            .workplane(offset=1.01).circle(CAP110_SOCK_D / 2.0).loft())
    body = body.cut(lead)
    body = body.cut(cyl(CAP110_PLENUM_D, CAP110_PLENUM_H + 0.5, CAP110_SOCK_H - 0.5))
    body = body.cut(cyl(ULTRA_BORE, CAP110_H + 2.0, -1.0))
    body = body.cut(cyl(ULTRA_FLANGE_SEAT_D, ULTRA_FLANGE_SEAT_T + 0.01,
                        CAP110_H - ULTRA_FLANGE_SEAT_T))
    for x in (DS18_R_110, -DS18_R_110):
        body = body.cut(cyl(DS18_AIR_BORE, CAP110_H + 2.0, -1.0, x, 0.0))
    vz = CAP110_SOCK_H + CAP110_PLENUM_H / 2.0
    for ang in (45.0, 135.0, 225.0, 315.0):
        body = body.cut(radial_hole(5.0, CAP110_OD, vz, ang, r_start=CAP110_PLENUM_D / 2.0 - 1.0))
    for ang in (0.0, 180.0):
        body = body.cut(radial_hole(CAP110_SCREW_D, 10.0, CAP110_SOCK_H / 2.0, ang + 90.0,
                                    r_start=CAP110_SOCK_D / 2.0 - 1.0))
    return body


def make_110_socket_fit_ring():
    r = cyl(CAP110_OD, 8.0).cut(cyl(CAP110_SOCK_D, 10.0, -1.0))
    lead = (cq.Workplane("XY").workplane(offset=-0.01).circle(CAP110_SOCK_D / 2.0 + 1.0)
            .workplane(offset=1.01).circle(CAP110_SOCK_D / 2.0).loft())
    return r.cut(lead)


# ==========================================================================
# STREAM 2
# ==========================================================================
def band_centres_local():
    """Band centre Z in cartridge-local coordinates (cartridge 0..CART_L)."""
    c = CART_L / 2.0
    off = (BAND_W + BAND_GAP) / 2.0
    return (c - off, c + off)


def make_cring_cartridge():
    r_out = CART_OD / 2.0
    body = tube(CART_OD, CART_BORE, CART_L)
    # entry chamfers 0.4 mm on both outer ends
    body = body.cut(chamfer_ring(r_out, 0.0, ENTRY_CHAMFER, True))
    body = body.cut(chamfer_ring(r_out, CART_L, ENTRY_CHAMFER, False))
    # C-ring grooves (0.04 deep) leaving the C land at angle 0
    gap_half_ang = math.degrees((C_GAP_ARC / 2.0) / r_out)
    for zc in band_centres_local():
        z0 = zc - BAND_W / 2.0
        ring = tube(CART_OD + 2.0, CART_OD - 2 * GROOVE_DEPTH, BAND_W, z0)
        land = (cq.Workplane("XY").workplane(offset=z0 - 1.0)
                .polyline([(0, 0), ((r_out + 3) * math.cos(math.radians(gap_half_ang)),
                                    (r_out + 3) * math.sin(math.radians(gap_half_ang))),
                           ((r_out + 3) * math.cos(math.radians(-gap_half_ang)),
                            (r_out + 3) * math.sin(math.radians(-gap_half_ang)))]).close()
                .extrude(BAND_W + 2.0))
        body = body.cut(ring.cut(land))
        # tuck slits at BOTH edges of the land (v2.4b review: one slit made the second
        # tape end cross the land), through the wall, band height
        for sgn in (1.0, -1.0):
            slit = (cq.Workplane("XY").workplane(offset=z0)
                    .center(0, 0).rect(r_out + 2.0, TUCK_SLIT_W, centered=(False, True)).extrude(BAND_W)
                    .rotate((0, 0, 0), (0, 0, 1),
                            sgn * (gap_half_ang + math.degrees((TUCK_SLIT_W / 2.0) / r_out))))
            body = body.cut(slit.cut(cyl(CART_BORE - 0.5, CART_L + 2, -1)))
    # card guides at +/-90 deg
    for ang in (90.0, 270.0):
        slot = (cq.Workplane("XY").workplane(offset=-1.0)
                .center(CART_BORE / 2.0 - 0.5 + (CARD_SLOT_DEPTH + 0.5) / 2.0, 0)
                .rect(CARD_SLOT_DEPTH + 0.5, CARD_SLOT_W).extrude(CART_L + 2.0)
                .rotate((0, 0, 0), (0, 0, 1), ang))
        body = body.cut(slot)
    # orientation key: 1 x 0.6 mm notch at the TOP end, aligned with the C land
    key = (cq.Workplane("XY").workplane(offset=CART_L - 3.0).center(r_out - 0.3, 0)
           .rect(1.2, 1.2).extrude(3.1))
    return body.cut(key)


def make_spacer(length, relief_z=None, wire_slot=True, top_mark=False):
    sp = tube(CART_OD, CART_BORE, length)
    sp = sp.cut(chamfer_ring(CART_OD / 2.0, 0.0, ENTRY_CHAMFER, True))
    # the top spacer C2 gets a big 1.5 mm chamfer on its top end: "big chamfer goes up"
    sp = sp.cut(chamfer_ring(CART_OD / 2.0, length, 1.5 if top_mark else ENTRY_CHAMFER, False))
    if wire_slot:
        # wire slot so leads can pass beside a board edge
        sp = sp.cut(cq.Workplane("XY").workplane(offset=-1).center(CART_BORE / 2.0, 0)
                    .rect(2.4, 4.0).extrude(length + 2))
    if relief_z is not None:
        # relief groove where the top cap's M3 pin screw passes. The UPPER flank
        # (the roof, facing down while printing) is the 45 deg one.
        g_od, g_h = SPACER_C_RELIEF
        r0, r1 = g_od / 2.0, CART_OD / 2.0 + 0.5
        z0 = relief_z - g_h / 2.0
        sp = sp.cut(revolve_profile([(r0, z0), (r1, z0), (r1, z0 + g_h + (r1 - r0)), (r0, z0 + g_h)]))
    return sp


def spacer_c_lengths():
    """Two equal top spacers from the CH1 top to SPACER_C_TOP_ABOVE_CONDUIT above
    the conduit end. They lock the stack: nose -> B -> CH2 -> A -> CH1 -> C1 -> C2 -> cap."""
    ch1_top = CH1_CENTRE + CART_L / 2.0
    total = CONDUIT_TOP + SPACER_C_TOP_ABOVE_CONDUIT - ch1_top
    return ch1_top, total / 2.0


def cap_screw_z_abs():
    return CONDUIT_TOP - S2CAP_SOCK_H + 19.0


def make_spacer_c(top=False):
    ch1_top, lc = spacer_c_lengths()
    if not top:
        return make_spacer(lc, wire_slot=False)
    z_local = cap_screw_z_abs() - (ch1_top + lc)
    return make_spacer(lc, relief_z=z_local, wire_slot=False, top_mark=True)


def carrier_envelopes():
    """Oscillator strip + adapters + parts + solder tails, cartridge-local coords.
    Board plane is YZ (x = 0), parts on +X, solder side and cable on -X."""
    def box(x0, x1, y0, y1, z0, z1):
        return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0)
                .translate(((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0)))
    t = CARRIER_T / 2.0
    zb = (CART_L - CARRIER_L) / 2.0
    out = [("board", box(-t, t, -CARRIER_W / 2.0, CARRIER_W / 2.0, zb, zb + CARRIER_L))]
    for nm, (lz, wy, th), (z0, z1), ic in (("adapter14", ADAPT14, ADAPT14_Z, (9.0, 6.4)),
                                         ("adapter16", ADAPT16, ADAPT16_Z, (10.3, 6.4))):
        out.append((nm, box(t, t + th, -wy / 2.0, wy / 2.0, z0, z1)))
        zc = (z0 + z1) / 2.0
        out.append((nm.replace("adapter", "ic"), box(t + th, t + th + SOIC_KEEP_H, -ic[1] / 2.0, ic[1] / 2.0,
                                                    zc - ic[0] / 2.0, zc + ic[0] / 2.0)))
    out.append(("passives_low", box(t, t + 3.0, -8.5, 8.5, 3.0, 13.0)))
    out.append(("wire_pads", box(t, t + 1.5, -6.0, 6.0, 59.0, 67.0)))
    out.append(("pin_tails", box(-t - PIN_TAIL, -t, -8.9, 8.9, ADAPT14_Z[0], ADAPT16_Z[1])))
    out.append(("passive_tails", box(-t - 1.2, -t, -8.5, 8.5, 3.0, 13.0)))
    return out


def seg_cyl(d, p0, p1):
    v = cq.Vector(p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
    s = cq.Solid.makeCylinder(d / 2.0, v.Length, cq.Vector(*p0), v.normalized())
    return cq.Workplane("XY").add(s)


def make_nose_plug():
    """Installed orientation: shoulder at z=0 (butts the conduit end), spigot
    up into the conduit, cone down."""
    sp_od = CONDUIT_ID - FIT_PRESS_HOLE * 2.0      # glue fit
    r_sh = CONDUIT_OD / 2.0
    prof = [(0, -NOSE_CONE_L), (NOSE_TIP_D / 2.0, -NOSE_CONE_L), (r_sh, -2.0), (r_sh, 0.0),
            (sp_od / 2.0 - 0.6, 0.0), (sp_od / 2.0, 0.6), (sp_od / 2.0, NOSE_SPIGOT_L - 0.8),
            (sp_od / 2.0 - 0.8, NOSE_SPIGOT_L), (0, NOSE_SPIGOT_L)]
    plug = revolve_profile(prof)
    for zg in (6.0, 13.0):                         # epoxy key grooves 0.6 x 2
        plug = plug.cut(tube(sp_od + 2, sp_od - 1.2, 2.0, zg))
    plug = plug.cut(cyl(BREATHER_D, NOSE_CONE_L + NOSE_SPIGOT_L + 2, -NOSE_CONE_L - 1))
    csk = (cq.Workplane("XY").workplane(offset=-NOSE_CONE_L - 0.01).circle(3.5)
           .workplane(offset=1.76).circle(BREATHER_D / 2.0).loft())
    return plug.cut(csk)


def make_s2_top_cap():
    od = S2CAP_SOCK_D + 2 * S2CAP_WALL
    H = S2CAP_SOCK_H + S2CAP_CHAMBER_H + S2CAP_ROOF_T
    cap = cyl(od, H)
    cap = cap.cut(cyl(S2CAP_SOCK_D, S2CAP_SOCK_H + 0.01, -0.01))
    cap = cap.cut(cyl(S2CAP_CHAMBER_D, S2CAP_CHAMBER_H + 0.02, S2CAP_SOCK_H))
    # 0.5 x 45 deg lead-in at the chamber mouth, so the top spacer enters cleanly
    cap = cap.cut(cq.Workplane("XY").workplane(offset=S2CAP_SOCK_H - 0.01).circle(S2CAP_CHAMBER_D / 2.0 + 0.5)
                  .workplane(offset=0.51).circle(S2CAP_CHAMBER_D / 2.0).loft())
    cap = cap.cut(cyl(S2CAP_PG7_HOLE, S2CAP_ROOF_T + 2, H - S2CAP_ROOF_T - 1))
    # O-ring groove (bore seal on the conduit OD), 45 deg face toward the mouth
    r_in = S2CAP_SOCK_D / 2.0
    r_g = CONDUIT_OD / 2.0 + ORING_CS * 0.80   # 20 % squeeze on 2 mm cord
    zg = 10.0
    w = ORING_CS * 1.35
    groove = revolve_profile([(r_in - 0.1, zg - (r_g - r_in)), (r_g, zg), (r_g, zg + w),
                              (r_in - 0.1, zg + w)])
    cap = cap.cut(groove)
    lead = (cq.Workplane("XY").workplane(offset=-0.01).circle(r_in + 0.8)
            .workplane(offset=0.81).circle(r_in).loft())
    cap = cap.cut(lead)
    cap = cap.cut(radial_hole(2.8, 8.0, 19.0, 90.0, r_start=r_in - 0.5))
    # v2.4 review: flat 8 mm spot face so a sealing washer seats under the pin screw
    cap = cap.cut(cq.Workplane("XZ").workplane(offset=-(od / 2.0 - 0.5)).center(0, 19.0).circle(4.0).extrude(-3.0))
    return cap, {"oring_groove_dia": round(2 * r_g, 2), "oring_suggested": "31 x 2 NBR (30 x 2 also fits)"}


def make_surface_collar():
    hub_id = CONDUIT_OD + 0.4
    hub_od = hub_id + 10.0
    prof = [(hub_id / 2.0, 0), (COLLAR_D / 2.0, 0), (COLLAR_D / 2.0, 2.5), (hub_od / 2.0, 4.0),
            (hub_od / 2.0, 24.0), (hub_id / 2.0, 24.0)]
    col = revolve_profile(prof)
    # clamp block sits on the disc so it prints without support
    boss = (cq.Workplane("XY").workplane(offset=2.0).center(hub_id / 2.0 + 7.0, 0).rect(14.0, 10.0)
            .extrude(17.0))
    col = col.union(boss)
    col = col.cut(radial_hole(2.6, 20.0, 14.0, 0.0, r_start=hub_id / 2.0 - 1.0))
    # radial drain ribs would trap water; keep the top a plain cone
    return col


COUPON_TIERS = (29.0, 28.6, 28.2, 27.8, 27.4, 27.0, 26.6, 26.2)   # bottom -> top


def make_conduit_fit_coupon():
    """Stepped plug, 8 tiers x 5 mm, absolute ODs 29.0 (bottom) .. 26.2 (top).
    Push the narrow end into the conduit; the widest tier that still slides in
    tells you the conduit ID. Tier number from the top = number of notches."""
    part = None
    z = 0.0
    for od in COUPON_TIERS:
        t = tube(od, 14.0, 5.0, z)
        part = t if part is None else part.union(t)
        z += 5.0
    n_t = len(COUPON_TIERS)
    for i, od in enumerate(COUPON_TIERS):
        n = n_t - i
        for k in range(n):
            notch = (cq.Workplane("XY").workplane(offset=i * 5.0 + 1.5)
                     .center(od / 2.0, 0).rect(1.4, 1.2).extrude(2.0)
                     .rotate((0, 0, 0), (0, 0, 1), k * 20.0))
            part = part.cut(notch)
    return part, {"tiers_bottom_to_top_od_mm": list(COUPON_TIERS),
                  "notches_bottom_to_top": [n_t - i for i in range(n_t)]}


# ==========================================================================
# ELECTRONICS ENCLOSURE
# ==========================================================================
def enc_outer_dims():
    return ENC_IN_L + 2 * ENC_WALL, ENC_IN_W + 2 * ENC_WALL, ENC_IN_H + ENC_FLOOR


def lug_positions():
    L, W, _ = enc_outer_dims()
    off = LUG_D / 2.0 - 1.0        # lug centre just outside the wall face
    xs = (-L / 2.0 - off, L / 2.0 + off)
    pos = []
    for y in (-W / 2.0 + 14.0, W / 2.0 - 14.0):
        for x in xs:
            pos.append((x, y))
    for y in (-W / 2.0 - off, W / 2.0 + off):
        pos.append((0.0, y))
    return pos


def gland_positions():
    """(y, z) of PG7 holes on the +X short wall, z from the inside floor."""
    out = []
    for z in (22.0, 46.0):
        for y in (-39.0, -13.0, 13.0, 39.0):
            out.append((y, z))
    return out


def teardrop_x(r, z_flat, y, z, x0, length):
    """Hole along +X from x0, circle radius r at (y, z) plus a 45 deg point upward
    cut flat at z_flat above the centre (prints without support on a wall)."""
    t = r / math.sqrt(2.0)
    apex = r * math.sqrt(2.0)
    zf = min(z_flat, apex)
    w = apex - zf
    poly = [(0.0, 0.0), (t, t), (w, zf), (-w, zf), (-t, t)]
    if w < 0.05:
        poly = [(0.0, 0.0), (t, t), (0.0, apex), (-t, t)]
    circ = cq.Workplane("YZ").workplane(offset=x0).center(y, z).circle(r).extrude(length)
    tip = (cq.Workplane("YZ").workplane(offset=x0)
           .polyline([(y + a, z + b) for a, b in poly]).close().extrude(length))
    return circ.union(tip)


def lug_gusset(x, y):
    """45 deg web under a screw lug, from the wall face out to the lug's outer edge."""
    L, W, H = enc_outer_dims()
    top = H - 12.0
    if abs(abs(x) - L / 2.0) < abs(abs(y) - W / 2.0) or abs(y) < W / 2.0 - 1.0:
        sgn = 1.0 if x > 0 else -1.0
        out = abs(x) + LUG_D / 2.0 - L / 2.0          # how far the lug sticks out
        prof = [(L / 2.0 - 1.0, top), (L / 2.0 + out, top), (L / 2.0 - 1.0, top - out - 1.0)]
        g = (cq.Workplane("XZ").polyline(prof).close().extrude(LUG_D / 2.0, both=True)
             .translate((0, y, 0)))
        return g if sgn > 0 else g.mirror("YZ")
    sgn = 1.0 if y > 0 else -1.0
    out = abs(y) + LUG_D / 2.0 - W / 2.0
    prof = [(W / 2.0 - 1.0, top), (W / 2.0 + out, top), (W / 2.0 - 1.0, top - out - 1.0)]
    g = (cq.Workplane("YZ").polyline(prof).close().extrude(LUG_D / 2.0, both=True)
         .translate((x, 0, 0)))
    return g if sgn > 0 else g.mirror("XZ")


def make_enclosure_base():
    L, W, H = enc_outer_dims()
    box = (cq.Workplane("XY").rect(L, W).extrude(H).edges("|Z").fillet(ENC_R_OUT))
    cav = (cq.Workplane("XY").workplane(offset=ENC_FLOOR).rect(ENC_IN_L, ENC_IN_W)
           .extrude(ENC_IN_H + 1).edges("|Z").fillet(max(ENC_R_OUT - ENC_WALL, 1.0)))
    box = box.cut(cav)
    # gasket groove centred on the wall top
    mid_l, mid_w = ENC_IN_L + ENC_WALL, ENC_IN_W + ENC_WALL
    r_mid = max(ENC_R_OUT - ENC_WALL / 2.0, 1.5)
    outer = (cq.Workplane("XY").workplane(offset=H - GASKET_D).rect(mid_l + GASKET_W, mid_w + GASKET_W)
             .extrude(GASKET_D + 1).edges("|Z").fillet(r_mid + GASKET_W / 2.0))
    inner = (cq.Workplane("XY").workplane(offset=H - GASKET_D - 1).rect(mid_l - GASKET_W, mid_w - GASKET_W)
             .extrude(GASKET_D + 3).edges("|Z").fillet(max(r_mid - GASKET_W / 2.0, 0.6)))
    box = box.cut(outer.cut(inner))
    # screw lugs carried by a 45 deg gusset that starts ON the wall face.
    # v2.2 used a cone whose tip floated 4 mm off the wall (PrusaSlicer:
    # "collapsing overhang"); the gusset has no unsupported start.
    for (x, y) in lug_positions():
        box = box.union(cyl(LUG_D, 12.0, H - 12.0, x, y)).union(lug_gusset(x, y))
        box = box.cut(cyl(INSERT_HOLE_D, INSERT_HOLE_DEPTH + 0.01, H - INSERT_HOLE_DEPTH, x, y))
    # PG7 holes on the +X wall: clipped teardrop (flat top 7 mm above centre, a
    # ~4 mm bridge) so the hole roof prints cleanly; the gland washer and the
    # AF15 lock nut (inscribed r 7.5) both cover the 7 mm point.
    for (y, z) in gland_positions():
        box = box.cut(teardrop_x(PG7_HOLE / 2.0, 7.0, y, ENC_FLOOR + z,
                                 L / 2.0 - ENC_WALL - 1.0, ENC_WALL + 2.0))
        # inside spot face so the 8 mm PG7 thread passes a 3 mm wall + lock nut.
        # Flat top 13.5 above centre: the upper and lower recesses overlap by 1 mm
        # (no knife-edge between them) and still stop 1 mm under the gasket groove.
        box = box.cut(teardrop_x(GLAND_SPOT_D / 2.0, GLAND_SPOT_D / 2.0 + 2.0, y, ENC_FLOOR + z,
                                 L / 2.0 - ENC_WALL - 1.0, ENC_WALL - GLAND_WALL_AT_NUT + 1.0))
    # 4 floor bosses for the tray, M3 heat-set
    for (x, y) in tray_boss_xy():
        box = box.union(cyl(9.0, TRAY_BOSS_H, ENC_FLOOR - 0.01, x, y))
        box = box.cut(cyl(INSERT_HOLE_D, 6.0 + 0.01, ENC_FLOOR + TRAY_BOSS_H - 6.0, x, y))
    # mounting ears at floor level on the long sides (Ø5 hole + zip-tie slot)
    for x in (-ENC_IN_L / 2.0 + 30.0, ENC_IN_L / 2.0 - 40.0):
        for sy in (-1, 1):
            ear = (cq.Workplane("XY").center(x, sy * (W / 2.0 + 7.0)).rect(18.0, 16.0).extrude(4.0)
                   .edges("|Z").fillet(3.0))
            box = box.union(ear)
            box = box.cut(cyl(M5_EAR_HOLE, 6.0, -1.0, x - 3.5, sy * (W / 2.0 + 8.0)))
            box = box.cut(cq.Workplane("XY").center(x + 5.0, sy * (W / 2.0 + 8.0)).rect(2.4, 8.0)
                          .extrude(6.0).translate((0, 0, -1.0)))
    # v2.4 gland map recessed beside each gland (outer +X wall)
    for (y, z), lab in GLAND_LABELS.items():
        zl = ENC_FLOOR + z + (13.0 if z > 30 else -13.0)
        box = deboss_on_plus_x_wall(box, lab, y, zl)
    return box


FONT = "DejaVu Sans"

# v2.4 gland map, +X wall. The box hangs on its post with this wall facing DOWN
# (drip-safe: water runs off the glands, never into them).
GLAND_LABELS = {(-39.0, 46.0): "1A-US", (-13.0, 46.0): "1A-TA", (13.0, 46.0): "1A-TW", (39.0, 46.0): "1B-RD",
                (-39.0, 22.0): "S2-CR", (-13.0, 22.0): "PUMP", (13.0, 22.0): "DC-IN", (39.0, 22.0): "VENT"}
GLAND_MEANING = {"1A-US": "Stream 1A ultrasonic transducer coax (JSN-SR04T, 2.5 m)",
                 "1A-TA": "Stream 1A DS18B20 air probe (in the 110 mm cap)",
                 "1A-TW": "Stream 1A DS18B20 water probe (hangs in the 110 mm well)",
                 "1B-RD": "Stream 1B reed ladder, 2-core shielded",
                 "S2-CR": "Stream 2 C-ring probe, 6-core shielded",
                 "PUMP": "Relay output to the 12 V pump (2-core)",
                 "DC-IN": "Charger / solar input to the 2S BMS",
                 "VENT": "PG7 or M12 breather vent (keeps condensation out)"}


def text_solid(txt, size, depth, font=FONT):
    return cq.Workplane("XY").text(txt, size, depth, kind="bold", font=font, halign="center", valign="center",
                                   combine=False)


def deboss_on_plus_x_wall(body, txt, y, z, size=5.0, depth=0.8):
    """Recess text into the outer face of the +X wall, reading upright (+Z up)
    when you look at that face from outside."""
    L, _, _ = enc_outer_dims()
    t = text_solid(txt, size, depth + 0.5)
    # text lies in XY with +Y up; turn it so its normal is +X and its up is -Z,
    # so it reads right for someone in front of the hung box looking up at it
    t = t.rotate((0, 0, 0), (1, 0, 0), 90.0).rotate((0, 0, 0), (0, 0, 1), 90.0)
    t = t.rotate((0, 0, 0), (1, 0, 0), 180.0)
    t = t.translate((L / 2.0 - depth, y, z))
    return body.cut(t)


POST_BRK_T = 8.0          # arm / spine thickness
POST_V_TOP = 30.0         # V-block top above the box face
POST_D_RANGE = (25.0, 50.0)
M5_CLEAR, M5_NUT_AF, M5_NUT_T = 5.5, 8.0, 4.0


def ear_hole_xy():
    _, W, _ = enc_outer_dims()
    return [(x - 3.5, sy * (W / 2.0 + 8.0)) for x in (-ENC_IN_L / 2.0 + 30.0, ENC_IN_L / 2.0 - 40.0)
            for sy in (-1, 1)]


def post_v_centre_z(d):
    """Post centre height (bracket coords) when a post of dia d sits in the 90 deg V."""
    apex = 12.0 - 4.0
    return apex + d / 2.0 * math.sqrt(2.0)


def make_post_bracket():
    """v2.4 E_04: bolts to the 4 floor ears (M5 + captive nuts) and straps to a
    25-50 mm post with 2 hose clamps or 8 mm UV cable ties. z = 0 is the face
    that touches the box (printed on the bed); the post runs along X, so the box
    hangs with its +X gland wall facing down."""
    T = POST_BRK_T
    xs = sorted({round(x, 3) for x, _ in ear_hole_xy()})
    ymax = max(abs(y) for _, y in ear_hole_xy()) + 9.0
    brk = None
    for x in xs:
        arm = cq.Workplane("XY").center(x, 0).rect(22.0, 2 * ymax).extrude(T).edges("|Z").fillet(6.0)
        brk = arm if brk is None else brk.union(arm)
    spine = (cq.Workplane("XY").center((xs[0] + xs[1]) / 2.0, 0).rect(xs[1] - xs[0] + 22.0, 52.0)
             .extrude(T).edges("|Z").fillet(4.0))
    brk = brk.union(spine)
    vb_x = (xs[0] + 25.0, xs[1] - 25.0)
    for xc in vb_x:
        blk = cq.Workplane("XY").workplane(offset=T - 0.01).center(xc, 0).rect(34.0, 52.0).extrude(POST_V_TOP - T)
        brk = brk.union(blk)
        # strap tunnel under the V, across the spine (14 x 3, bridges 14 mm)
        brk = brk.cut(cq.Workplane("XY").workplane(offset=2.5).center(xc, 0).rect(14.0, 60.0).extrude(3.0))
    vgroove = (cq.Workplane("YZ").workplane(offset=xs[0] - 20.0)
               .polyline([(-4.0, 12.0), (4.0, 12.0), (22.0, POST_V_TOP + 0.01), (30.0, POST_V_TOP + 0.01),
                           (30.0, POST_V_TOP + 5), (-30.0, POST_V_TOP + 5), (-30.0, POST_V_TOP + 0.01),
                           (-22.0, POST_V_TOP + 0.01)]).close()
               .extrude(xs[1] - xs[0] + 40.0))
    brk = brk.cut(vgroove)
    for (x, y) in ear_hole_xy():
        brk = brk.cut(cyl(M5_CLEAR, T + 2, -1, x, y))
        nut = (cq.Workplane("XY").workplane(offset=T - M5_NUT_T - 0.2).center(x, y)
               .polygon(6, (M5_NUT_AF + 0.3) / math.cos(math.radians(30))).extrude(M5_NUT_T + 1))
        brk = brk.cut(nut)
    # ID and "up" mark on the back, reading with -X up like the lid
    t = text_solid("E-04  UP", 6.0, 1.2).rotate((0, 0, 0), (0, 0, 1), 90.0).translate(
        ((xs[0] + xs[1]) / 2.0 - 8.0, 0, T - 0.6))
    return brk.cut(t)


def tray_boss_xy():
    # placed in the gaps between pockets so no screw head sits under a module
    return [(-4.2, -40.0), (75.0, 53.0), (26.0, 60.3), (88.0, -16.5)]


def make_enclosure_lid():
    L, W, _ = enc_outer_dims()
    lid = (cq.Workplane("XY").rect(L, W).extrude(LID_T).edges("|Z").fillet(ENC_R_OUT))
    for (x, y) in lug_positions():
        lid = lid.union(cyl(LUG_D, LID_T, 0, x, y))
        # web from lug to plate
    lid = lid.edges("|Z").fillet(0.8) if False else lid
    for (x, y) in lug_positions():
        lid = lid.cut(cyl(M3_CLEAR, LID_T + 2, -1, x, y))
    # stiffening rib frame on the outside (top), 1.6 high, keeps the lid flat
    rib = (cq.Workplane("XY").workplane(offset=LID_T).rect(L - 24, W - 24).extrude(1.6)
           .cut(cq.Workplane("XY").workplane(offset=LID_T - 1).rect(L - 28.8, W - 28.8).extrude(4)))
    lid = lid.union(rib)
    # v2.4 nameplate, recessed 0.6 mm in the outside face. The box hangs with
    # the gland wall (+X) down, so the lines run along Y and read with -X up.
    lines = (("AGRI-GRID", 13.0, -52.0), ("DUAL-TRACK GROUND-TRUTH NODE", 5.0, -30.0),
             ("WATER TABLE + SOIL MOISTURE", 4.5, -18.0),
             ("NODE 01", 9.0, 8.0), ("GLANDS DOWN", 4.5, 70.0))
    for txt, size, xpos in lines:
        t = text_solid(txt, size, 1.2).rotate((0, 0, 0), (0, 0, 1), 90.0).translate((xpos, 0, LID_T - 0.6))
        lid = lid.cut(t)
    return lid


def tray_layout():
    """Pocket inner rectangles in tray coordinates (tray centred on origin).
    Each entry: name, (x0, y0) inner corner, (lx, ly) inner size, ledge height,
    fence height above the tray top, module envelope height."""
    tL, tW = ENC_IN_L - 4.0, ENC_IN_W - 4.0
    ox, oy = -tL / 2.0, -tW / 2.0
    c = 0.6
    P = []
    P.append(("pack_2S2P", (ox + 5.6, oy + 5.6), BAY_IN, 0.0, 6.0, PACK_2S2P[2]))
    P.append(("bms_2S", (ox + 100.0, oy + 9.0), (BMS_2S[0] + c, BMS_2S[1] + c), 2.0, 5.0, BMS_2S[2]))
    P.append(("ldo_terminal", (ox + 156.0, oy + 9.0), (30.0, 30.0), 0.0, 4.0, 18.0))
    P.append(("perfboard_esp32", (ox + 5.6, oy + 53.8), (PERFBOARD[0] + c, PERFBOARD[1] + c), 5.0, 8.0, 30.0))
    P.append(("jsn_sr04t_board", (ox + 104.0, oy + 56.0), (JSN_BOARD[0] + c, JSN_BOARD[1] + c), 4.0, 7.0, JSN_BOARD[2]))
    P.append(("microsd", (ox + 103.0, oy + 93.5), (MICROSD[0] + c, MICROSD[1] + c), 4.0, 7.0, MICROSD[2]))
    P.append(("relay_1ch", (ox + 153.5, oy + 54.0), (RELAY_1CH[1] + c, RELAY_1CH[0] + c), 2.0, 6.0, RELAY_1CH[2]))
    return P


def _slot_hits_fence(sx, sy, own, half=(1.1, 2.0), fence_t=1.6, margin=0.6):
    """True if a 2.2 x 4 zip-tie slot at (sx, sy) would undercut another pocket's fence."""
    for name, (x0, y0), (lx, ly), *_ in tray_layout():
        if name == own:
            continue
        if (sx + half[0] > x0 - fence_t - margin and sx - half[0] < x0 + lx + fence_t + margin and
                sy + half[1] > y0 - fence_t - margin and sy - half[1] < y0 + ly + fence_t + margin):
            return True
    return False


def make_component_tray():
    tL, tW = ENC_IN_L - 4.0, ENC_IN_W - 4.0
    tray = cq.Workplane("XY").rect(tL, tW).extrude(TRAY_T).edges("|Z").fillet(3.0)
    fence_t = 1.6
    for name, (x0, y0), (lx, ly), ledge, fence_h, _env in tray_layout():
        outer = (cq.Workplane("XY").workplane(offset=TRAY_T - 0.01)
                 .center(x0 + lx / 2.0, y0 + ly / 2.0).rect(lx + 2 * fence_t, ly + 2 * fence_t).extrude(fence_h))
        inner = (cq.Workplane("XY").workplane(offset=TRAY_T - 1)
                 .center(x0 + lx / 2.0, y0 + ly / 2.0).rect(lx, ly).extrude(fence_h + 2))
        tray = tray.union(outer.cut(inner))
        if ledge > 0:
            # perimeter ledge 2.5 wide so the underside of the board stays clear
            lo = (cq.Workplane("XY").workplane(offset=TRAY_T - 0.01).center(x0 + lx / 2.0, y0 + ly / 2.0)
                  .rect(lx, ly).extrude(ledge))
            li = (cq.Workplane("XY").workplane(offset=TRAY_T - 1).center(x0 + lx / 2.0, y0 + ly / 2.0)
                  .rect(lx - 5.0, ly - 5.0).extrude(ledge + 2))
            tray = tray.union(lo.cut(li))
        # fence cut-outs at each corner-middle so a finger / zip tie gets in
        for (cx, cy, rx, ry) in ((x0 + lx / 2.0, y0 - fence_t / 2.0, 10.0, fence_t + 0.2),
                                 (x0 + lx / 2.0, y0 + ly + fence_t / 2.0, 10.0, fence_t + 0.2)):
            tray = tray.cut(cq.Workplane("XY").workplane(offset=TRAY_T + max(ledge, 0.0) + 0.6)
                            .center(cx, cy).rect(rx, ry).extrude(fence_h + 1))
        # zip-tie slots 4 x 2.2 through the tray, either side of the pocket
        for (sx, sy) in ((x0 - fence_t - 3.2, y0 + ly / 2.0), (x0 + lx + fence_t + 3.2, y0 + ly / 2.0)):
            if abs(sx) < tL / 2.0 - 3.0 and not _slot_hits_fence(sx, sy, name):
                tray = tray.cut(cq.Workplane("XY").center(sx, sy).rect(2.2, 4.0).extrude(TRAY_T + 1).translate((0, 0, -0.5)))
    # battery strap slots (20 mm hook-and-loop strap) across the pack bay
    name, (x0, y0), (lx, ly), *_ = tray_layout()[0]
    for xs in (x0 + 18.0, x0 + lx - 18.0):
        for ys in (y0 + 1.6, y0 + ly - 1.6):      # inside the bay: strap runs up beside the pack
            tray = tray.cut(cq.Workplane("XY").center(xs, ys).rect(22.0, 3.0).extrude(TRAY_T + 1).translate((0, 0, -0.5)))
    # v2.4 module names recessed in each pocket floor (assembly map)
    names = {"pack_2S2P": "2S2P 18650", "bms_2S": "BMS 2S", "ldo_terminal": "5V LDO",
             "perfboard_esp32": "ESP32 + RTC", "jsn_sr04t_board": "JSN-SR04T", "microsd": "MICRO-SD",
             "relay_1ch": "RELAY"}
    for name, (x0, y0), (lx, ly), *_ in tray_layout():
        t = text_solid(names[name], 4.0, 1.2).translate((x0 + lx / 2.0, y0 + ly / 2.0, TRAY_T - 0.6))
        tray = tray.cut(t)
    # tray fixing holes
    for (x, y) in tray_boss_xy():
        tray = tray.cut(cyl(M3_CLEAR, TRAY_T + 2, -1, x, y))
    # wire pass-through windows
    for (wx, wy) in ((-20.0, 0.0), (75.0, -17.0)):
        tray = tray.cut(cq.Workplane("XY").center(wx, wy).rect(16.0, 6.0).extrude(TRAY_T + 1).translate((0, 0, -0.5)))
    return tray


# ==========================================================================
# EXPORT + AUDIT
# ==========================================================================
def to_print(shape, flip=False, lie_flat_axis=None):
    s = shape
    if flip:
        s = s.rotate((0, 0, 0), (1, 0, 0), 180.0)
    bb = s.val().BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2.0, -(bb.ymin + bb.ymax) / 2.0, -bb.zmin))


def mesh_report(stl_path):
    import numpy as np
    import trimesh
    m = trimesh.load(stl_path, force="mesh")
    n = m.face_normals
    c = m.triangles_center
    a = m.area_faces
    # downward facing (> 45 deg past vertical), not on the bed
    down = (n[:, 2] < -0.7072) & (c[:, 2] > 0.25)
    near_flat = (n[:, 2] < -0.985) & (c[:, 2] > 0.25)
    rep = {
        "watertight": bool(m.is_watertight),
        "winding_consistent": bool(m.is_winding_consistent),
        "shells": int(len(m.split(only_watertight=False))),
        "solid_bodies": int(sum(1 for b in m.split(only_watertight=False) if b.volume > 0)),
        "sealed_cavities": int(sum(1 for b in m.split(only_watertight=False) if b.volume < 0)),
        "triangles": int(len(m.faces)),
        "overhang_area_mm2_gt45deg": round(float(a[down].sum()), 1),
        "flat_ceiling_area_mm2": round(float(a[near_flat].sum()), 1),
        "bed_contact_area_mm2": round(float(a[(n[:, 2] < -0.985) & (c[:, 2] <= 0.25)].sum()), 1),
    }
    # biggest bridge span: for flat ceilings, split into connected regions and report max extent
    if near_flat.any():
        sub = m.submesh([np.where(near_flat)[0]], append=True)
        parts = sub.split(only_watertight=False)
        spans = []
        for p in parts:
            ext = p.bounds[1] - p.bounds[0]
            ctr = (p.bounds[0] + p.bounds[1]) / 2.0
            spans.append((float(min(ext[0], ext[1])), float(p.area), float(p.bounds[0][2]), float(ctr[0]), float(ctr[1])))
        spans.sort(key=lambda s: -s[0])
        rep["flat_ceiling_regions"] = [
            {"min_span_mm": round(s[0], 2), "area_mm2": round(s[1], 1), "z_mm": round(s[2], 2),
             "xy": [round(s[3], 1), round(s[4], 1)]} for s in spans[:6]]
    return rep


def export_part(name, shape, flip=False, qty=1, notes=None):
    step_path = os.path.join(STEP_DIR, f"{name}.step")
    stl_path = os.path.join(STL_DIR, f"{name}.stl")
    cq.exporters.export(shape, step_path)
    ps = to_print(shape, flip)
    cq.exporters.export(ps, stl_path, tolerance=0.02, angularTolerance=0.1)
    bb = ps.val().BoundingBox()
    vol = ps.val().Volume()
    area = ps.val().Area()
    valid = ps.val().isValid()
    # rough grams only (4 walls x 0.42 on every surface + 25 % infill core, PETG
    # 1.27 g/cm3). v2.2 halved the shell by mistake and under-read by ~30 %.
    # slice_check.py replaces this with real PrusaSlicer grams in audit.json.
    shell = min(vol, area * 1.68)
    est_g = (shell + max(vol - shell, 0.0) * 0.25) * 1.27e-3
    rep = {
        "name": name, "qty": qty, "valid_brep": bool(valid),
        "print_bbox_mm": [round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2)],
        "fits_A1_256": bool(max(bb.xlen, bb.ylen, bb.zlen) <= 254.0),
        "solid_volume_cm3": round(vol / 1000.0, 2),
        "est_filament_g_each": round(est_g, 1),
        "printed_upside_down": flip,
    }
    rep.update(mesh_report(stl_path))
    if notes:
        rep["notes"] = notes
    print(f"  {name:34s} bbox={rep['print_bbox_mm']} vol={rep['solid_volume_cm3']:7.2f} "
          f"wt={rep['watertight']} bodies={rep['solid_bodies']} cav={rep['sealed_cavities']} overhang={rep['overhang_area_mm2_gt45deg']}")
    return rep


def clash(a, b):
    try:
        v = a.intersect(b).val().Volume()
    except Exception:
        v = 0.0
    return v


def min_dist(a, b):
    return a.val().distance(b.val())


def export_s2_variant():
    """Only the conduit-ID dependent Stream 2 parts, into stl/S2_by_conduit_ID/."""
    d = os.path.join(STL_DIR, "S2_by_conduit_ID", f"ID_{CONDUIT_ID:.1f}")
    os.makedirs(d, exist_ok=True)
    ch1_bot = CH1_CENTRE - CART_L / 2.0
    ch2_top = CH2_CENTRE + CART_L / 2.0
    ch2_bot = CH2_CENTRE - CART_L / 2.0
    nose_top = CONDUIT_BOTTOM + NOSE_SPIGOT_L
    import trimesh
    out = {}
    for name, shp, flip in (("S2_01_cring_cartridge", make_cring_cartridge(), False),
                            (f"S2_02_spacer_A_{ch1_bot - ch2_top:.0f}mm", make_spacer(ch1_bot - ch2_top), False),
                            (f"S2_02_spacer_B_{ch2_bot - nose_top:.0f}mm", make_spacer(ch2_bot - nose_top), False),
                            ("S2_03_nose_plug", make_nose_plug(), False),
                            (f"S2_06_spacer_C1_{spacer_c_lengths()[1]:.1f}mm", make_spacer_c(False), False),
                            (f"S2_06_spacer_C2_top_{spacer_c_lengths()[1]:.1f}mm", make_spacer_c(True), False)):
        p = os.path.join(d, f"{name}_ID{CONDUIT_ID:.1f}.stl")
        cq.exporters.export(to_print(shp, flip), p, tolerance=0.02, angularTolerance=0.1)
        out[name] = bool(trimesh.load(p, force="mesh").is_watertight)
    # the cap is the same for every conduit: check its chamber against this C2
    ch1_top, lc = spacer_c_lengths()
    cap, _ = make_s2_top_cap()
    v = clash(cap.translate((0, 0, CONDUIT_TOP - S2CAP_SOCK_H)), make_spacer_c(True).translate((0, 0, ch1_top + lc)))
    gap = round((S2CAP_CHAMBER_D - CART_OD) / 2.0, 2)
    print(f"variant ID {CONDUIT_ID}: cart OD {CART_OD:.2f} watertight {out} cap|C2 clash {v:.3f} mm3, radial gap {gap}")
    import json
    with open(os.path.join(d, "variant_check.json"), "w") as f:
        json.dump({"conduit_id_mm": CONDUIT_ID, "cartridge_od_mm": round(CART_OD, 2),
                   "watertight": out, "cap_vs_C2_clash_mm3": round(v, 3),
                   "cap_chamber_radial_gap_mm": gap}, f, indent=1)


def main():
    if os.environ.get("AGRI_S2_VARIANT_ONLY"):
        export_s2_variant()
        return
    audit = {"version": "Dual-Track v2.4 CAD", "printer": "Bambu Lab A1 256^3, 0.4 nozzle, PETG HF",
             "parameters": {"conduit_id_assumed": CONDUIT_ID, "cart_od": CART_OD,
                            "pvc110_socket_d": CAP110_SOCK_D, "rod_tube": [ROD_OD, ROD_ID]},
             "parts": [], "checks": {}, "assemblies": {}}
    P = audit["parts"]

    print("Building parts ...")
    p01 = make_perf_segment()
    p02 = make_bottom_silt_sump_cap()
    p03 = make_mag_float_anti_jam()
    p04 = make_reed_top_cap_60mm()
    p05 = make_smartwt_110mm_ultrasonic_cap()
    p05b = make_110_socket_fit_ring()
    p06, jig_info = make_reed_ladder_jig()
    s00, coupon_info = make_conduit_fit_coupon()
    s01 = make_cring_cartridge()
    # spacer lengths from the depth plan
    ch1_bot = CH1_CENTRE - CART_L / 2.0
    ch2_top = CH2_CENTRE + CART_L / 2.0
    ch2_bot = CH2_CENTRE - CART_L / 2.0
    nose_top = CONDUIT_BOTTOM + NOSE_SPIGOT_L
    spA_L = ch1_bot - ch2_top
    spB_L = ch2_bot - nose_top
    s02a = make_spacer(spA_L)
    s02b = make_spacer(spB_L)
    s03 = make_nose_plug()
    s04, s2cap_info = make_s2_top_cap()
    s05 = make_surface_collar()
    e01 = make_enclosure_base()
    e02 = make_enclosure_lid()
    e03 = make_component_tray()
    e04 = make_post_bracket()
    s06c1 = make_spacer_c(False)
    s06c2 = make_spacer_c(True)
    ch1_top, spC_L = spacer_c_lengths()

    print("Exporting ...")
    P.append(export_part("01_perf_segment_120mm", p01, qty=N_SEGMENTS))
    P.append(export_part("02_bottom_silt_sump_cap", p02))
    pause_layer = int(round((MAG_Z0 + MAG_H - FIRST_LAYER) / LAYER)) + 2   # first layer that roofs the pocket
    P.append(export_part("03_mag_float_anti_jam", p03, notes={
        "pause_before_layer": pause_layer, "pause_at_layer_top_z_mm": round(FIRST_LAYER + (pause_layer - 1) * LAYER, 2),
        "pocket_top_z_mm": MAG_Z0 + MAG_H, "magnet_top_after_insert_z_mm": MAG_Z0 + MAG_H_NOM}))
    P.append(export_part("04_reed_top_cap_60mm", p04, flip=True))
    P.append(export_part("05_smartwt_110mm_ultrasonic_cap", p05, flip=True))
    P.append(export_part("05b_110_socket_fit_ring", p05b))
    P.append(export_part("06_reed_ladder_jig", p06, notes=jig_info))
    P.append(export_part("S2_00_conduit_fit_coupon", s00, notes=coupon_info))
    P.append(export_part("S2_01_cring_cartridge", s01, qty=2))
    P.append(export_part(f"S2_02_spacer_A_{spA_L:.0f}mm", s02a))
    P.append(export_part(f"S2_02_spacer_B_{spB_L:.0f}mm", s02b))
    # nose prints tip-down: installed orientation already has tip at the bottom
    P.append(export_part("S2_03_nose_plug", s03))
    P.append(export_part("S2_04_top_cap_pg7", s04, flip=True, notes=s2cap_info))
    P.append(export_part("S2_05_surface_collar_120", s05))
    P.append(export_part("E_01_enclosure_base", e01))
    P.append(export_part("E_02_enclosure_lid", e02))
    P.append(export_part("E_03_component_tray", e03))
    P.append(export_part(f"S2_06_spacer_C1_{spC_L:.1f}mm", s06c1, notes={"stack": "sits on CH1, under C2"}))
    P.append(export_part(f"S2_06_spacer_C2_top_{spC_L:.1f}mm", s06c2, notes={
        "stack": "top spacer, pokes 3 mm into the cap chamber; relief groove round the M3 x 6 cap pin"}))
    P.append(export_part("E_04_post_bracket", e04, notes={"post_dia_range_mm": list(POST_D_RANGE)}))

    C = audit["checks"]
    print("Geometric checks ...")
    # ---- float walls measured from the solids, not assumed
    bore = cyl(FLOAT_ID, FLOAT_H + 2, -1)
    outer_skin = tube(FLOAT_OD + 10, FLOAT_OD, FLOAT_H + 2, -1)
    pk = float_pocket_solids()[0]
    C["float_inner_wall_mm"] = round(min_dist(pk, bore), 3)
    C["float_outer_wall_mm"] = round(min_dist(pk, outer_skin), 3)
    C["float_pocket_floor_mm"] = MAG_Z0
    C["float_pocket_roof_mm"] = round(FLOAT_H - (MAG_Z0 + MAG_H), 2)
    mag_vol = math.pi * (MAG_D_NOM / 2) ** 2 * MAG_H_NOM
    fl_vol = p03.val().Volume()
    # buoyancy: mass = est. printed mass + 2 magnets (7.5 g/cm3)
    fl_mass = P[2]["est_filament_g_each"] + 2 * mag_vol * 7.5e-3
    C["float_displacement_full_g"] = round((fl_vol + 2 * mag_vol) / 1000.0, 1)
    C["float_est_mass_g"] = round(fl_mass, 1)
    C["float_draft_mm_est"] = round(FLOAT_H * fl_mass / ((fl_vol + 2 * mag_vol) / 1000.0), 1)
    C["float_radial_play_on_rod_mm"] = round((FLOAT_ID - ROD_OD) / 2.0, 2)
    C["float_radial_gap_to_well_mm"] = round((WELL_ID - FLOAT_OD) / 2.0, 2)
    C["float_radial_gap_to_spigot_ring_mm"] = round((WELL_ID - 2 * LIP_CLEAR - 4.0 - FLOAT_OD) / 2.0, 2)

    # ---- cartridge walls
    cb = cyl(CART_BORE, CART_L + 2, -1)
    cskin = tube(CART_OD + 10, CART_OD - 2 * GROOVE_DEPTH, CART_L + 2, -1)
    C["cartridge_wall_at_band_mm"] = round((CART_OD - 2 * GROOVE_DEPTH - CART_BORE) / 2.0, 2)
    C["cartridge_wall_at_card_slot_mm"] = round((CART_OD - CART_BORE) / 2.0 - CARD_SLOT_DEPTH, 2)
    C["cartridge_band_centres_local_mm"] = [round(z, 2) for z in band_centres_local()]
    C["cartridge_band_arc_length_mm"] = round(math.pi * CART_OD - C_GAP_ARC, 1)
    C["copper_tape_cut_length_per_band_mm"] = round(math.pi * CART_OD - C_GAP_ARC + 8.0, 1)
    C["cap110_socket_wall_mm"] = round((CAP110_OD - CAP110_SOCK_D) / 2.0, 2)
    C["cap110_rim_seat_mm_typeB"] = round((PVC110_ID_MIN - CAP110_PLENUM_D) / 2.0, 2)
    C["cap110_diametral_clear_vs_max_mean_od_mm"] = round(CAP110_SOCK_D - PVC110_OD_MAX_MEAN, 2)
    C["enclosure_gasket_side_walls_mm"] = round((ENC_WALL - GASKET_W) / 2.0, 2)
    C["enclosure_gasket_squeeze_pct"] = round(100 * (ORING_CS - GASKET_D) / ORING_CS, 1)
    C["enclosure_gasket_fill_pct"] = round(100 * math.pi * (ORING_CS / 2) ** 2 / (GASKET_W * GASKET_D), 1)
    C["enclosure_gasket_corner_radius_mm"] = round(max(ENC_R_OUT - ENC_WALL / 2.0, 1.5), 2)
    C["enclosure_wall_at_gland_nut_mm"] = GLAND_WALL_AT_NUT
    C["cap110_ds18_bore_radius_mm"] = DS18_R_110
    C["cap110_ds18_bore_edge_to_pipe_ID_min_mm"] = round(PVC110_ID_MIN / 2.0 - DS18_R_110 - DS18_AIR_BORE / 2.0, 2)
    C["spacer_lengths_mm"] = {"A": spA_L, "B": spB_L, "C1": spC_L, "C2": spC_L}

    # ---- v2.4 fits table: every mating pair, nominal sizes, clearance
    def fit(a, part_a, b, part_b, kind, note=""):
        return {"hole_or_socket": part_a, "size_a_mm": round(a, 2), "shaft_or_part": part_b,
                "size_b_mm": round(b, 2), "clearance_mm": round(a - b, 2), "kind": kind, "note": note}
    C["fits"] = [
        fit(WELL_ID, "1B well segment bore", WELL_ID - 2 * LIP_CLEAR, "next segment spigot", "slip, glue",
            "0.25 per side"),
        fit(ROD_SOCK_D, "sump rod socket", ROD_OD, "12 mm rod tube", "snug, glue"),
        fit(ROD_OD + FIT_SLIP_HOLE, "1B top cap rod hole", ROD_OD, "12 mm rod tube", "slip"),
        fit(FLOAT_ID, "float bore", ROD_OD, "12 mm rod tube", "running", "float must slide freely"),
        fit(WELL_ID, "1B well bore", FLOAT_OD, "float", "running"),
        fit(MAG_D, "float magnet pocket dia", MAG_D_NOM, "8 x 3 N52 magnet", "drop-in"),
        fit(MAG_H, "float magnet pocket depth", MAG_H_NOM, "8 x 3 N52 magnet", "drop-in"),
        fit(CAP110_SOCK_D, "1A cap socket", PVC110_OD_MAX_MEAN, "110 mm SWR pipe (max mean OD)", "slip",
            "2 x M3 x 10 self-tapping hold it"),
        fit(ULTRA_BORE, "1A transducer bore", 22.0, "JSN-SR04T head body (21.5-23)", "rubber-sleeve grip",
            "the transducer's rubber sleeve grips a 22-23 hole"),
        fit(DS18_AIR_BORE, "1A DS18B20 bores", DS18_PROBE_D, "DS18B20 capsule", "slip, sealant"),
        fit(CONDUIT_ID, "32 mm conduit bore (assumed)", CART_OD, "cartridges and spacers", "slide",
            "print S2_00 coupon and pick the ID folder"),
        fit(CONDUIT_ID, "32 mm conduit bore (assumed)", CONDUIT_ID - FIT_PRESS_HOLE * 2.0, "nose spigot", "glue"),
        fit(CARD_SLOT_W, "card slot width", CARRIER_T, "1.6 mm perfboard strip", "slide"),
        fit(CART_BORE + 2 * CARD_SLOT_DEPTH, "slot-to-slot", CARRIER_W, "perfboard strip width", "slide",
            "sand a 9-row strip to 22.0"),
        fit(CART_L, "cartridge length", CARRIER_L, "perfboard strip length", "trapped by spacer ends"),
        fit(S2CAP_SOCK_D, "S2 cap socket", CONDUIT_OD, "32 mm conduit OD", "slip + O-ring",
            f"31 x 2 NBR, groove dia {2 * (CONDUIT_OD / 2.0 + ORING_CS * 0.80):.1f}"),
        fit(S2CAP_CHAMBER_D, "S2 cap chamber", CART_OD, "top spacer C2 end", "slide", "fixed 29.8, fits every conduit variant"),
        fit(PG7_HOLE, "PG7 holes (box, horizontal teardrop)", 12.5, "PG7 thread major dia", "clearance + lock nut"),
        fit(S2CAP_PG7_HOLE, "PG7 hole (S2 cap roof, vertical)", 12.5, "PG7 thread major dia", "clearance + lock nut"),
        fit(INSERT_HOLE_D, "heat-set hole", 4.6, "M3 x 5.7 insert OD", "melt-in", "about 0.6 interference by design"),
        fit(M3_CLEAR, "lid / tray screw holes", 3.0, "M3 screw", "clearance"),
        fit(M5_CLEAR, "bracket bolt holes", 5.0, "M5 bolt", "clearance"),
        fit(M5_EAR_HOLE, "box ear holes", 5.0, "M5 x 16 bolt", "clearance"),
        fit(M5_NUT_AF + 0.3, "bracket nut trap (across flats)", M5_NUT_AF, "M5 nut", "captive"),
    ]

    # ---- ASSEMBLY 1B: sump + 2 segments + top cap + rod + float low/high
    A = audit["assemblies"]
    rod = tube(ROD_OD, ROD_ID, SUMP_H + N_SEGMENTS * SEG_H + 20.0 - (SUMP_BASE_T + 2.0), SUMP_BASE_T + 2.0)
    parts = [("sump", p02)]
    for i in range(N_SEGMENTS):
        parts.append((f"seg{i+1}", p01.translate((0, 0, SUMP_H + i * SEG_H))))
    parts.append(("topcap", p04.translate((0, 0, SUMP_H + N_SEGMENTS * SEG_H - TOPCAP_SOCK))))
    parts.append(("rod", rod))
    float_low = SUMP_H
    float_high = SUMP_H + N_SEGMENTS * SEG_H - TOPCAP_SOCK - FLOAT_H - 1.0
    parts.append(("float_low", p03.translate((0, 0, float_low))))
    parts.append(("float_high", p03.translate((0, 0, float_high))))
    res = {}
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            if {parts[i][0], parts[j][0]} == {"float_low", "float_high"}:
                continue
            v = clash(parts[i][1], parts[j][1])
            if v > 1e-3:
                res[f"{parts[i][0]}|{parts[j][0]}"] = round(v, 3)
    A["stream1B_well"] = {"clash_mm3": res, "max_clash_mm3": max(res.values()) if res else 0.0,
                          "float_travel_mm": round(float_high - float_low, 1),
                          "rod_length_mm": round(SUMP_H + N_SEGMENTS * SEG_H + 20.0 - (SUMP_BASE_T + 2.0), 1),
                          "min_gap_float_rod_mm": round(min_dist(parts[-1][1], rod), 3)}
    assy = cq.Assembly(name="Stream1B_well")
    for n, s in parts:
        if n != "float_high":
            assy.add(s, name=n)
    assy.export(os.path.join(STEP_DIR, "ASSY_stream1B_60mm_well.step"))

    # ---- ASSEMBLY 1A: cap on pipe (max OD / thickest wall), transducer, DS18B20s
    pipe = tube(PVC110_OD_MAX_MEAN, PVC110_ID_MIN, 300.0, -300.0 + CAP110_SOCK_H)
    xdcr = cyl(21.5, ULTRA_BODY_L, CAP110_H - ULTRA_BODY_L).union(
        cyl(ULTRA_FLANGE_D, ULTRA_FLANGE_SEAT_T, CAP110_H - ULTRA_FLANGE_SEAT_T))
    ds_a = cyl(DS18_PROBE_D, 50.0, CAP110_H - 30.0, DS18_R_110, 0.0)
    ds_w = cyl(DS18_PROBE_D, 50.0, CAP110_H - 30.0, -DS18_R_110, 0.0)
    r1a = {}
    for n, s in (("pipe", pipe), ("transducer", xdcr), ("ds_air", ds_a), ("ds_water", ds_w)):
        v = clash(p05, s)
        if v > 1e-3:
            r1a[f"cap|{n}"] = round(v, 3)
    A["stream1A_cap"] = {"clash_mm3": r1a, "max_clash_mm3": max(r1a.values()) if r1a else 0.0,
                         "transducer_face_z_above_pipe_rim_mm": round(CAP110_H - ULTRA_BODY_L - CAP110_SOCK_H, 1),
                         "vent_centre_above_pipe_rim_mm": round(CAP110_PLENUM_H / 2.0, 1)}
    assy = cq.Assembly(name="Stream1A_cap")
    for n, s in (("cap", p05), ("pipe_ref", pipe), ("transducer_ref", xdcr), ("ds_air_ref", ds_a), ("ds_water_ref", ds_w)):
        assy.add(s, name=n)
    assy.export(os.path.join(STEP_DIR, "ASSY_stream1A_110mm_cap.step"))

    # ---- ASSEMBLY S2: conduit + nose + spacers + 2 cartridges + top cap + collar
    conduit = tube(CONDUIT_OD, CONDUIT_ID, CONDUIT_TOP - CONDUIT_BOTTOM, CONDUIT_BOTTOM)
    s2 = [("conduit", conduit),
          ("nose", s03.translate((0, 0, CONDUIT_BOTTOM))),
          ("spacer_B", s02b.translate((0, 0, nose_top))),
          ("cart_CH2", s01.translate((0, 0, ch2_bot))),
          ("spacer_A", s02a.translate((0, 0, ch2_top))),
          ("cart_CH1", s01.translate((0, 0, ch1_bot))),
          ("spacer_C1", s06c1.translate((0, 0, ch1_top))),
          ("spacer_C2", s06c2.translate((0, 0, ch1_top + spC_L))),
          ("top_cap", s04.translate((0, 0, CONDUIT_TOP - S2CAP_SOCK_H))),
          ("collar", s05.translate((0, 0, 0.0)))]
    # v2.4: what goes INSIDE - the two oscillator strips, the 6-core cable, the
    # CH1 -> CH2 wire bundle, the cap's PG7 lock nut and its M3 pin screw
    inside = []
    for ch, zb in (("CH1", ch1_bot), ("CH2", ch2_bot)):
        for nm, sol in carrier_envelopes():
            inside.append((f"{ch}_{nm}", sol.translate((0, 0, zb))))
    cap_roof_top = CONDUIT_TOP - S2CAP_SOCK_H + S2CAP_SOCK_H + S2CAP_CHAMBER_H + S2CAP_ROOF_T
    z_bend = ch1_top + 15.0
    z_pad1 = ch1_bot + 62.0
    z_pad2 = ch2_bot + 62.0
    inside.append(("cable6_axis", cyl(CABLE6_OD, cap_roof_top + 20.0 - z_bend, z_bend)))
    inside.append(("cable6_bend", seg_cyl(CABLE6_OD, (0, 0, z_bend), (CABLE6_X, 0, ch1_top - 1.0))))
    inside.append(("cable6_in_CH1", cyl(CABLE6_OD, ch1_top - 1.0 - z_pad1, z_pad1, CABLE6_X, 0)))
    inside.append(("bundle_CH1_to_CH2", cyl(CH2_BUNDLE_D, z_pad1 - z_pad2, z_pad2, CABLE6_X, 0)))
    nut_z = cap_roof_top - S2CAP_ROOF_T - 5.0
    inside.append(("pg7_locknut", cq.Workplane("XY").workplane(offset=nut_z)
                   .polygon(6, 19.0 / math.cos(math.radians(30))).extrude(5.0)))
    sz = cap_screw_z_abs()
    r_cap = (S2CAP_SOCK_D + 2 * S2CAP_WALL) / 2.0
    # v2.4b: the head seats on the 0.5 mm spot face, so the shank starts at r_cap - 0.5
    inside.append(("cap_pin_M3x6", seg_cyl(S2_CAP_SCREW[0], (0, r_cap - 0.5, sz),
                                            (0, r_cap - 0.5 - S2_CAP_SCREW[1], sz))))
    structural = [n for n, _ in s2]
    rs2 = {}
    allp = s2 + inside
    for i in range(len(allp)):
        for j in range(i + 1, len(allp)):
            a, b = allp[i][0], allp[j][0]
            if a not in structural and b not in structural:
                same_board = a[:3] == b[:3] and a[:3] in ("CH1", "CH2")
                if same_board or a.startswith("cable6") and b.startswith("cable6"):
                    continue        # parts of one board / one cable touch by design
                if {a, b} & {"bundle_CH1_to_CH2"} and ("CH1_wire_pads" in (a, b) or "cable6_in_CH1" in (a, b)):
                    continue        # the bundle starts at the CH1 pads, next to the cable end
            if "cap_pin_M3x6" in (a, b) and {"top_cap", "conduit"} & {a, b}:
                continue            # the screw is meant to pass through the cap wall and tap the conduit
            if "pg7_locknut" in (a, b) and "top_cap" in (a, b):
                continue            # nut bears on the roof
            if "cable6_axis" in (a, b) and {"top_cap", "pg7_locknut"} & {a, b}:
                continue            # cable passes through the gland by design
            v = clash(allp[i][1], allp[j][1])
            if v > 1e-3:
                rs2[f"{a}|{b}"] = round(v, 3)
    gaps = {}
    for ch, zb in (("CH1", ch1_bot), ("CH2", ch2_bot)):
        cart = s01.translate((0, 0, zb))
        for nm, sol in carrier_envelopes():
            if nm == "board":
                continue
            gaps[f"{ch}_{nm}_to_cartridge"] = round(min_dist(sol.translate((0, 0, zb)), cart), 2)
    gaps["cable6_in_CH1_to_pin_tails"] = round(min_dist(inside[[n for n, _ in inside].index("cable6_in_CH1")][1],
                                                        inside[[n for n, _ in inside].index("CH1_pin_tails")][1]), 2)
    gaps["cap_pin_tip_to_spacer_C2"] = round(min_dist(inside[-1][1], s06c2.translate((0, 0, ch1_top + spC_L))), 2)
    gaps["spacer_C2_top_to_locknut"] = round(nut_z - (ch1_top + 2 * spC_L), 2)
    gaps["carrier_axial_play_total"] = round(CART_L - CARRIER_L, 2)
    A_s2_inside = {"min_gaps_mm": gaps, "inside_parts": [n for n, _ in inside],
                   "wiring": {"cable": "6-core shielded 0.25 mm2: EN1, OUT1, EN2, OUT2, GND, GND; shield to GND at the box only",
                              "bundle_CH1_to_CH2_len_mm": round(z_pad1 - z_pad2 + 40.0, 0)}}
    A["stream2_probe"] = {"clash_mm3": rs2, "max_clash_mm3": max(rs2.values()) if rs2 else 0.0,
                          "band_centres_depth_mm": {
                              "CH1": [round(ch1_bot + z, 1) for z in band_centres_local()],
                              "CH2": [round(ch2_bot + z, 1) for z in band_centres_local()]},
                          "conduit_cut_length_mm": CONDUIT_TOP - CONDUIT_BOTTOM,
                          "stack_contact_check": {
                              "nose_top_to_spacerB": 0.0, "spacerB_top": round(nose_top + spB_L, 2),
                              "CH2_bottom": ch2_bot, "spacerA_top": round(ch2_top + spA_L, 2), "CH1_bottom": ch1_bot,
                              "CH1_top": ch1_top, "spacerC2_top": round(ch1_top + 2 * spC_L, 2)},
                          "inside": A_s2_inside}
    assy = cq.Assembly(name="Stream2_probe")
    for n, s in s2 + [(f"ref_{n}", s) for n, s in inside]:
        assy.add(s, name=n)
    assy.export(os.path.join(STEP_DIR, "ASSY_stream2_cring_probe.step"))

    # ---- ASSEMBLY ENCLOSURE: base + tray + module envelopes + lid + glands
    L, W, H = enc_outer_dims()
    tray_z = ENC_FLOOR + TRAY_BOSS_H
    tr = e03.translate((0, 0, tray_z))
    env = []
    for name, (x0, y0), (lx, ly), ledge, fence_h, envh in tray_layout():
        z0 = tray_z + TRAY_T + ledge + 0.05
        env.append((f"env_{name}", cq.Workplane("XY").workplane(offset=z0).center(x0 + lx / 2.0, y0 + ly / 2.0)
                    .rect(lx - 0.6, ly - 0.6).extrude(envh)))
    lid = e02.translate((0, 0, H))
    for k, (x, y) in enumerate(tray_boss_xy()):
        env.append((f"tray_screw_head_{k}", cyl(5.7, 3.0, tray_z + TRAY_T + 0.01, x, y)))
    glands = []
    for (y, z) in gland_positions():
        # v2.4b: inside envelope of thread + the biggest lock nut (19 AF, 21.95 across
        # corners), 9 mm in from the inside wall face
        glands.append((f"gland_in_{len(glands)}", cq.Workplane("YZ").workplane(offset=ENC_IN_L / 2.0 - 9.0)
                       .center(y, ENC_FLOOR + z).circle(21.95 / 2.0).extrude(9.0)))
    brk = e04.rotate((0, 0, 0), (1, 0, 0), 180.0)
    post_len = 400.0
    post = (cq.Workplane("YZ").workplane(offset=-post_len / 2.0).center(0, -post_v_centre_z(32.0))
            .circle(16.0).extrude(post_len))
    bolts = [(f"M5_bolt_{k}", cyl(5.0, 4.0 + POST_BRK_T + 2.0, -POST_BRK_T - 2.0, x, y))
             for k, (x, y) in enumerate(ear_hole_xy())]
    E = [("base", e01), ("tray", tr), ("lid", lid), ("bracket", brk), ("post_32", post)] + env + glands + bolts
    re = {}
    for i in range(len(E)):
        for j in range(i + 1, len(E)):
            if E[i][0].startswith("gland") and E[j][0].startswith("gland"):
                continue
            if E[i][0] == "base" and E[j][0].startswith("gland_in"):
                continue   # glands sit in their holes by design (wall is the interface)
            if E[i][0].startswith("M5_bolt") and E[j][0].startswith("M5_bolt"):
                continue
            if {E[i][0], E[j][0]} == {"bracket", "post_32"}:
                continue   # line contact on both 45 deg V faces by design (gap to the V flat is reported)
            v = clash(E[i][1], E[j][1])
            if v > 1e-3:
                re[f"{E[i][0]}|{E[j][0]}"] = round(v, 3)
    top_of_tallest = max(tray_z + TRAY_T + l[3] + l[5] for l in tray_layout())
    A["enclosure"] = {"clash_mm3": re, "max_clash_mm3": max(re.values()) if re else 0.0,
                      "outer_without_lugs_mm": [round(L, 1), round(W, 1), round(H, 1)],
                      "headroom_over_tallest_module_mm": round(ENC_FLOOR + ENC_IN_H - top_of_tallest, 1),
                      "post_centre_below_box_floor_mm": {str(d): round(post_v_centre_z(d), 1) for d in (25, 32, 40, 50)},
                      "post_gap_to_V_flat_mm": {str(d): round(post_v_centre_z(d) - d / 2.0 - 12.0, 1) for d in (25, 32, 40, 50)},
                      "mounted_orientation": "gland wall (+X) down, lid facing out",
                      "gland_map": {lab: GLAND_MEANING[lab] for lab in GLAND_LABELS.values()}}
    assy = cq.Assembly(name="Enclosure")
    for n, s in E:
        assy.add(s, name=n)
    assy.export(os.path.join(STEP_DIR, "ASSY_electronics_enclosure.step"))

    tot_g = sum(p["est_filament_g_each"] * p["qty"] for p in P)
    audit["total_est_filament_g"] = round(tot_g, 0)
    audit["all_watertight"] = all(p["watertight"] for p in P)
    audit["all_fit_A1"] = all(p["fits_A1_256"] for p in P)
    audit["all_single_body"] = all(p["solid_bodies"] == 1 for p in P)
    with open(os.path.join(ROOT, "audit.json"), "w") as f:
        json.dump(audit, f, indent=2)
    print(json.dumps({k: audit[k] for k in ("total_est_filament_g", "all_watertight", "all_fit_A1", "all_single_body")}))
    print(json.dumps(C, indent=1))
    print(json.dumps(A, indent=1))


if __name__ == "__main__":
    main()

CHANGES = """
v2.1 -> v2.2
- 05 cap: socket 110.6 -> 111.0 (IS 13592 mean OD up to 110.4; v2.1 left 0.1 mm/side
  before PETG hole shrink), 1 mm lead-in, plenum 102.0 -> 101.6 so a Type B pipe rim
  (ID >= 102.4) still seats on the ledge, transducer bore 22.5 -> 23.0 (maker hole)
  with a 26 x 1.5 seat for the 25 mm front ring, 2 radial M3 self-tap holes to pin
  the cap to the pipe.
- 01 segment: middle row of holes rotated 22.5 deg (stronger web), 0.8 mm entry
  chamfer at the bottom bore.
- 03 float: 0.6 mm edge breaks on the outer rims; pause layer recomputed from the
  geometry (pause before the first layer that roofs the pocket).
- 01 segment BUG FIX: the v2.1 spigot ring (OD 51.5) never touched the 52 mm bore, so
  it exported as a separate floating ring (2 bodies in one STL; the slicer would have
  printed it loose). It now hangs from a 45 deg inward collar and is one body.
- 04 cap: rod bore kept at 12.35 (slip on a 12.0 rod) and made a through bore.
- Assembly check now covers sump + 2 segments + top cap + rod + float at both ends
  of travel (v2.1 checked one segment and no rod).
- New: 05b socket test ring, 06 reed jig, all Stream 2 parts, the enclosure.

v2.2 -> v2.3 (checked against datasheets, reference footprints, papers and PrusaSlicer)
- E_01 base: screw-lug cones started 4 mm off the wall (tip floating in air; PrusaSlicer
  flagged "collapsing overhang"). Replaced with 45 deg gussets that start on the wall.
- E_01 base: PG7 holes are clipped teardrops (flat roof 7 mm above centre) and get a
  20 mm inside spot face down to a 3 mm wall, because the PG7 thread is only 8 mm long
  and a 5 mm wall + ~5 mm lock nut did not fit on it.
- E_01 base: cord groove 2.4 -> 2.7 wide (gland fill 87 % -> 78 %; O-ring guides give
  <= 85 %), wall 5.0 -> 5.4, outer corner radius 6 -> 9 so the cord bends at r >= 6 mm.
- E_03 tray: micro-SD pocket 42.6 -> 45.1 long (module is 45 mm with the card in),
  relay pocket moved 1.5 mm to make room; zip-tie slots that would undercut a
  neighbouring fence are now skipped.
- 05 cap: DS18B20 bores moved from r 32 to r 44 so the water probe cable hangs near
  the wall, not through the sonar cone.
- Filament estimate: shell term was halved by mistake (v2.2 said ~784 g; PrusaSlicer
  says ~1.1 kg). slice_check.py now writes real slicer grams and times to audit.json.

v2.3 -> v2.4 (hardware fit, wiring, mounting, review fixes)
- Oscillator strip: 22.0 x 68.6 x 1.6 perfboard in the card slots, trapped by the
  spacers; SOP14/SOP16 adapters flush; envelopes + 6-core cable + CH1->CH2 wires
  are in the S2 clash check. Card slot 1.8 -> 2.0.
- New S2_06 spacers C1/C2 lock the stack to the cap; C2 has a 12 mm relief groove
  (45 deg roof) for the M3 x 6 cap pin and a 1.5 mm chamfer marking its top.
- S2 cap: chamber fixed at 29.8 (was the conduit ID: C2 clashed for ID >= 28.6),
  0.5 mm lead-in, PG7 hole 12.9, flat spot face for a sealing washer.
- E_04 post bracket (M5 x 16 + captive nuts, V saddle 25-50 mm posts, 2 strap
  tunnels); box hangs with the gland wall down. Ear holes 5.2 -> 5.5.
- Gland spot faces 20 -> 23 (19 AF lock nuts). Gland labels 5 mm, 0.8 deep,
  reading right when hung; lid nameplate; tray pocket names.
- JSN-SR04T pocket 41.6 x 29.1 -> 42.6 x 29.6; perfboard pocket moved 0.2 mm.

v2.4 -> v2.4b (second independent review)
- Cartridge: a tuck slit at BOTH edges of each C-land, so each tape end has its own.
- Cap screw modelled from the spot face (r_cap - 0.5): true tip gap to C2 is reported.
- Enclosure check: gland lock nuts modelled at 19 AF (21.95 across corners).
- Conduit-size sets: 26.2 added (matches the coupon's top ring); each set writes
  variant_check.json, merged into audit.json by merge_variants.py.
- Docstring and audit text: PETG HF, 14 g fit ring, C2 pokes 3 mm.
"""
