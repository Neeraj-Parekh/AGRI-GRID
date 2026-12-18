"""Simplified 3D models of the AGRI-GRID boards, for fit checks and the enclosure assembly.

usage: python3 gen3d.py BOARD.kicad_pcb OUT_PREFIX [--enclosure ENCLOSURE_BASE.step ENCLOSURE_LID.step]

Each part is drawn as a plain box (or cylinder) over its courtyard, at the height in
HEIGHTS below. The board itself is exact (outline, holes). This is for checking space
and fit, not for photo renders: real part shapes differ, the outer sizes are kept
on the large side so that a fit here is a fit in real life.
Writes OUT_PREFIX.step (board + parts) and, with --enclosure, OUT_PREFIX_in_enclosure.step
plus a clash report.
"""
import sys, json, math
import pcbnew
import cadquery as cq

BOARD_T = 1.6
# (match on footprint name, height above the board in mm, note)
HEIGHTS = [
    ("PinSocket_1x15", 8.5, "female header"),
    ("PinSocket_1x10", 8.5, "female header"),
    ("PinHeader_1x04", 8.5, "header"),
    ("PinHeader_1x03", 8.5, "header"),
    ("PinHeader_1x06", 8.5, "header"),
    ("TerminalBlock_Phoenix", 9.5, "3.5 mm screw terminal"),
    ("CP_Radial_D6.3", 11.5, "6.3 x 11 mm electrolytic"),
    ("microSD_HC_Molex", 2.0, "push-push socket"),
    ("BatteryHolder_Keystone_3034", 4.2, "CR2032 holder"),
    ("ESP-12E", 3.2, "ESP-12F with shield"),
    ("SOIC-16W", 2.65, ""), ("SOIC-18W", 2.65, ""), ("SOIC-16", 1.75, ""), ("SOIC-14", 1.75, ""),
    ("SOT-223", 1.8, ""), ("SOT-23", 1.15, ""),
    ("SW_SPST_B3U", 1.6, ""),
    ("Fuse_1812", 1.8, ""), ("_1206_", 1.3, ""), ("_0805_", 0.9, ""),
    ("SolderJumper", 0.05, ""), ("TestPoint", 0.05, ""), ("MountingHole", 0.0, ""),
]
# Modules that plug into sockets: (socket refs, body box in board coords, z0, z1, name)
# x0, y0, x1, y1 are in KiCad board mm (y down).
MODULES = {
    "A": [
        # ESP32 DevKit V1 30-pin, 51.5 x 28.3 mm: USB end ~4.5 mm past pin 15, antenna end ~11.4 mm past pin 1
        ((41.0 - 14 * 2.54 - 4.5, 21.7 - 14.15, 41.0 + 11.4, 21.7 + 14.15), 8.5, 8.5 + 1.6 + 3.4, "ESP32 DevKit V1"),
        # USB plug body sticking out of the DevKit's USB end (for the access check)
        ((41.0 - 14 * 2.54 - 4.5 - 1.0, 21.7 - 3.9, 41.0 - 14 * 2.54 - 4.5 + 5.0, 21.7 + 3.9), 8.5 + 1.6, 8.5 + 1.6 + 3.0, "DevKit micro-USB socket"),
        # 5 V regulator (K7805 SIP, 11.6 x 7.6 x 10.2) standing in U3 holes 2-4
        ((19.54 - 1.0 - 1.27 - 1.0, 47.5 - 3.8, 24.62 + 1.27 + 1.0, 47.5 + 3.8), 0.0, 10.4 + 2.0, "K7805 or D24V5F5 regulator"),
    ],
    "A12": [
        # ADS1115 module standing upright in J11 (GY-ADS1115 28 x 17.7 mm, board 1.6 mm)
        ((9.0 - 2.0, 6.0 - 0.8, 9.0 + 9 * 2.54 + 2.6, 6.0 + 0.8), 8.5, 8.5 + 17.7, "ADS1115 module (upright)"),
        ((19.54 - 1.0 - 1.27 - 1.0, 47.5 - 3.8, 24.62 + 1.27 + 1.0, 47.5 + 3.8), 0.0, 10.4 + 2.0, "K7805 or D24V5F5 regulator"),
    ],
}


def fp_height(name):
    for key, h, _ in HEIGHTS:
        if key in name:
            return h
    return 2.0


def courtyard_box(f):
    lay = pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd
    c = f.GetCourtyard(lay)
    if c.OutlineCount():
        bb = c.BBox()
    else:
        bb = f.GetBoundingBox(False, False)
    return bb.GetX() / 1e6, bb.GetY() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6


def board_solid(b):
    eb = b.GetBoardEdgesBoundingBox()
    lw = 0.1                                     # edge line width is counted in the bbox
    W, H = eb.GetWidth() / 1e6 - lw, eb.GetHeight() / 1e6 - lw
    x0, y0 = eb.GetX() / 1e6 + lw / 2, eb.GetY() / 1e6 + lw / 2
    s = (cq.Workplane("XY").box(W, H, BOARD_T, centered=False)
         .translate((x0, -(y0 + H), -BOARD_T)).edges("|Z").fillet(1.4))
    holes = []
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetDrillSize().x > 0:
                d = p.GetDrillSize().x / 1e6
                x, y = p.GetPosition().x / 1e6, p.GetPosition().y / 1e6
                holes.append((x, -y, d))
    for x, y, d in holes:
        s = s.cut(cq.Workplane("XY").center(x, y).circle(d / 2).extrude(BOARD_T * 3).translate((0, 0, -BOARD_T * 2)))
    return s, (W, H)


def parts(b, kind):
    out = []
    for f in b.GetFootprints():
        name = f.GetFPID().GetLibItemName().wx_str() if hasattr(f.GetFPID().GetLibItemName(), "wx_str") else str(f.GetFPID().GetLibItemName())
        h = fp_height(name)
        if h <= 0:
            continue
        x0, y0, x1, y1 = courtyard_box(f)
        if "CP_Radial" in name:
            cx, cy = f.GetPosition().x / 1e6 + 1.25, f.GetPosition().y / 1e6
            body = cq.Workplane("XY").center(cx, -cy).circle(3.15).extrude(h)
        else:
            body = cq.Workplane("XY").box(x1 - x0 - 0.3, y1 - y0 - 0.3, h, centered=False).translate((x0 + 0.15, -y1 + 0.15, 0))
        if f.IsFlipped():
            body = body.mirror("XY").translate((0, 0, -BOARD_T))
        out.append((f.GetReference(), name, body, h, f.IsFlipped()))
        # through-hole leads stick out ~2 mm under the board
        if any(p.GetDrillSize().x > 0 for p in f.Pads()) and not f.IsFlipped() and "MountingHole" not in name:
            lead = cq.Workplane("XY").box(x1 - x0 - 0.6, y1 - y0 - 0.6, 2.0, centered=False).translate((x0 + 0.3, -y1 + 0.3, -BOARD_T - 2.0))
            out.append((f.GetReference() + "_leads", name, lead, 2.0, True))
    for (x0, y0, x1, y1), z0, z1, nm in MODULES.get(kind, []):
        body = cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, -y1, z0))
        out.append((nm, nm, body, z1, False))
    return out


def main():
    pcb, prefix = sys.argv[1], sys.argv[2]
    kind = "A12" if "esp12" in pcb else ("A" if "node_a1" in pcb else "B")
    b = pcbnew.LoadBoard(pcb)
    brd, (W, H) = board_solid(b)
    ps = parts(b, kind)
    assy = cq.Assembly(name=prefix.split("/")[-1])
    assy.add(brd, name="pcb", color=cq.Color(0.05, 0.35, 0.15))
    for ref, name, body, h, bot in ps:
        col = cq.Color(0.15, 0.15, 0.15) if "Socket" in name or "Terminal" in name else cq.Color(0.75, 0.75, 0.78)
        if "ESP" in ref or "DevKit" in ref or "ADS" in ref:
            col = cq.Color(0.1, 0.2, 0.6)
        assy.add(body, name=ref.replace(" ", "_").replace("(", "").replace(")", "").replace(".", ""), color=col)
    assy.save(prefix + ".step")
    # one mesh per colour group for quick renders
    import cadquery.occ_impl.exporters as _e
    groups = {"pcb": [brd], "modules": [], "parts": []}
    for ref, name, body, h, bot in ps:
        groups["modules" if ("ESP" in ref or "DevKit" in ref or "ADS" in ref or "regulator" in ref) else "parts"].append(body)
    for g, bodies in groups.items():
        if bodies:
            comp = cq.Compound.makeCompound([bd.val() for bd in bodies])
            cq.exporters.export(cq.Workplane().add(comp), f"{prefix}_{g}.stl", tolerance=0.05)
    tops = max(z for *_, z, bot in [(p[0], p[1], p[2], p[3], p[4]) for p in ps] if not bot)
    rep = {"board_mm": [round(W, 2), round(H, 2), BOARD_T], "parts": len(ps),
           "tallest_above_board_mm": round(tops, 2)}
    if "--enclosure" in sys.argv:
        i = sys.argv.index("--enclosure")
        base = cq.importers.importStep(sys.argv[i + 1])
        lid = cq.importers.importStep(sys.argv[i + 2]).translate((0, 0, 58.0))
        # carrier placement: X = -24.5 + x_pcb, Y = 30 - y_pcb, board underside on the 8 mm bosses (Z = 11)
        T = (-24.5, 30.0, 3.0 + 8.0 + BOARD_T)
        solids = [("pcb", brd)] + [(r, bd) for r, n, bd, h, bt in ps]
        placed = [(r, s.translate(T)) for r, s in solids]
        clashes = []
        for r, s in placed:
            for en, e in (("base", base), ("lid", lid)):
                v = s.intersect(e).val().Volume()
                if v > 0.5:
                    clashes.append({"part": r, "with": en, "mm3": round(v, 1)})
        top_z = max(s.val().BoundingBox().zmax for r, s in placed)
        lid_inner_z = 58.0
        rep.update({"in_enclosure_clashes": clashes, "highest_part_z_mm": round(top_z, 2),
                    "lid_seat_z_mm": lid_inner_z, "headroom_to_rim_mm": round(lid_inner_z - top_z, 2)})
        ea = cq.Assembly(name=prefix.split("/")[-1] + "_in_enclosure")
        ea.add(base, name="enclosure_base", color=cq.Color(0.85, 0.85, 0.8, 0.6))
        ea.add(lid, name="enclosure_lid", color=cq.Color(0.85, 0.85, 0.8, 0.4))
        sub = cq.Assembly(name="board")
        sub.add(brd, name="pcb", color=cq.Color(0.05, 0.35, 0.15))
        for ref, name, body, h, bot in ps:
            sub.add(body, name=ref.replace(" ", "_").replace("(", "").replace(")", "").replace(".", ""), color=cq.Color(0.6, 0.6, 0.65))
        ea.add(sub, loc=cq.Location(cq.Vector(*T)))
        ea.save(prefix + "_in_enclosure.step")
    json.dump(rep, open(prefix + "_3d.json", "w"), indent=2)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
