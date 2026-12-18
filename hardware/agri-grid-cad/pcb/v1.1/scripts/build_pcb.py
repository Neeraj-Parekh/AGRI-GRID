"""Build the AGRI-GRID boards with the KiCad 7 python API.

usage: python3 build_pcb.py A|OSC16|OSC22 OUTDIR [--route]
Places parts from design.py, assigns nets, draws the outline, adds the
antenna keep-out and GND pours, optionally autoroutes with Freerouting,
fills zones and writes a DRC report.
"""
import sys, os, subprocess, itertools
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D

FP = "/usr/share/kicad/footprints/"
FR = os.environ.get("FREEROUTING_JAR", "/home/user/dl_fr/freerouting.jar")
mm = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))


def new_board():
    b = pcbnew.BOARD()
    b.SetCopperLayerCount(2)
    ds = b.GetDesignSettings()
    ds.m_TrackMinWidth = mm(0.2)
    ds.m_ViasMinSize = mm(0.6)
    ds.m_MinThroughDrill = mm(0.3)
    ds.m_CopperEdgeClearance = mm(0.4)
    ds.m_HoleClearance = mm(0.25)
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(mm(0.2))
    nc.SetTrackWidth(mm(0.3))
    nc.SetViaDiameter(mm(0.7))
    nc.SetViaDrill(mm(0.35))
    return b


class Builder:
    def __init__(self, title):
        self.b = new_board()
        self.nets = {}
        self.title = title

    def net(self, name):
        if name not in self.nets:
            n = pcbnew.NETINFO_ITEM(self.b, name)
            self.b.Add(n)
            self.nets[name] = n
        return self.nets[name]

    def place(self, ref, lib, fpn, val, x, y, rot, padnets, note):
        f = pcbnew.FootprintLoad(FP + lib + ".pretty", fpn)
        assert f is not None, (lib, fpn)
        f.SetFPID(pcbnew.LIB_ID(lib, fpn))
        f.SetReference(ref)
        f.SetValue(val)
        self.b.Add(f)
        f.SetPosition(V(x, y))
        f.SetOrientationDegrees(rot)
        if ref in getattr(self, "bottom", set()):
            f.Flip(f.GetPosition(), False)
        for p in f.Pads():
            n = padnets.get(p.GetNumber())
            if n:
                p.SetNet(self.net(n))
        f.Value().SetVisible(False)
        f.Reference().SetTextSize(V(0.8, 0.8))
        f.Reference().SetTextThickness(mm(0.12))
        return f

    def outline(self, w, h, r=1.5):
        L = pcbnew.Edge_Cuts
        segs = [((r, 0), (w - r, 0)), ((w, r), (w, h - r)), ((w - r, h), (r, h)), ((0, h - r), (0, r))]
        for a, c in segs:
            s = pcbnew.PCB_SHAPE(self.b)
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetStart(V(*a)); s.SetEnd(V(*c)); s.SetLayer(L); s.SetWidth(mm(0.1))
            self.b.Add(s)
        for cx, cy, sx, sy in [(r, r, 0, r), (w - r, r, w - r, 0), (w - r, h - r, w, h - r), (r, h - r, r, h)]:
            s = pcbnew.PCB_SHAPE(self.b)
            s.SetShape(pcbnew.SHAPE_T_ARC)
            s.SetCenter(V(cx, cy)); s.SetStart(V(sx, sy)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T))
            s.SetLayer(L); s.SetWidth(mm(0.1))
            self.b.Add(s)
        self.w, self.h = w, h

    def zone(self, layer, netname, x0, y0, x1, y1, keepout=False, prio=0):
        z = pcbnew.ZONE(self.b)
        if keepout:
            z.SetIsRuleArea(True)
            z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
            z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
            ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu)
            z.SetLayerSet(ls)
        else:
            z.SetLayer(layer)
            z.SetNet(self.net(netname))
            z.SetLocalClearance(mm(0.3))
            z.SetMinThickness(mm(0.25))
            z.SetThermalReliefGap(mm(0.4))
            z.SetThermalReliefSpokeWidth(mm(0.4))
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
            z.SetAssignedPriority(prio)
        o = z.Outline(); o.NewOutline()
        for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
            o.Append(mm(x), mm(y))
        self.b.Add(z)
        return z

    def text(self, s, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0):
        t = pcbnew.PCB_TEXT(self.b)
        t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer)
        t.SetTextSize(V(size, size)); t.SetTextThickness(mm(size * 0.15))
        t.SetTextAngleDegrees(rot)
        if layer == pcbnew.B_SilkS:
            t.SetMirrored(True)
        self.b.Add(t)

    def overlaps(self):
        fps = list(self.b.GetFootprints())
        bad = []
        for a, c in itertools.combinations(fps, 2):
            if a.IsFlipped() != c.IsFlipped():
                continue
            lay = pcbnew.B_CrtYd if a.IsFlipped() else pcbnew.F_CrtYd
            ca, cc = a.GetCourtyard(lay), c.GetCourtyard(lay)
            if ca.OutlineCount() == 0 or cc.OutlineCount() == 0:
                ba, bc = a.GetBoundingBox(False, False), c.GetBoundingBox(False, False)
                if ba.Intersects(bc):
                    bad.append((a.GetReference(), c.GetReference(), "bbox"))
                continue
            if ca.Collide(cc.Outline(0)) or cc.Collide(ca.Outline(0)):
                bad.append((a.GetReference(), c.GetReference(), "courtyard"))
        # off-board
        eb = pcbnew.BOX2I(V(0, 0), V(self.w, self.h))
        for f in fps:
            bb = f.GetBoundingBox(False, False)
            if not eb.Contains(bb):
                bad.append((f.GetReference(), "EDGE", f"{bb.GetX()/1e6:.1f},{bb.GetY()/1e6:.1f}..{bb.GetRight()/1e6:.1f},{bb.GetBottom()/1e6:.1f}"))
        return bad


def write_netclasses(path):
    """Add the Power/Supply net classes to the .kicad_pro next to the board."""
    import json
    pro = path.replace(".kicad_pcb", ".kicad_pro")
    b = pcbnew.LoadBoard(path)
    pcbnew.SaveBoard(path, b)            # makes sure a project file exists
    p = json.load(open(pro))
    ns = p.setdefault("net_settings", {})
    base = dict(ns["classes"][0])
    ns["classes"] = [ns["classes"][0]]
    pats = []
    for name, c in D.NET_CLASSES.items():
        k = dict(base); k.update(name=name, track_width=c["track_width"], clearance=c["clearance"],
                                 via_diameter=c["via_diameter"], via_drill=c["via_drill"])
        ns["classes"].append(k)
        pats += [{"netclass": name, "pattern": n} for n in c["nets"]]
    ns["netclass_patterns"] = pats
    json.dump(p, open(pro, "w"), indent=2)


def fix_silk(B):
    """Move or hide reference texts that would sit on other parts' pads or silkscreen."""
    fps = list(B.b.GetFootprints())
    def obstacles(skip):
        out = []
        for f in fps:
            for p in f.Pads():
                out.append(p.GetBoundingBox())
            if f is skip:
                continue
            for g in f.GraphicalItems():
                if g.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                    out.append(g.GetBoundingBox())
        for d in B.b.GetDrawings():
            if d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
                out.append(d.GetBoundingBox())
        return out
    edge = pcbnew.BOX2I(V(0.3, 0.3), V(B.w - 0.6, B.h - 0.6))
    moved = hidden = 0
    for f in fps:
        t = f.Reference()
        if not t.IsVisible():
            continue
        obs = [o for o in obstacles(f)]
        def clash():
            bb = t.GetBoundingBox()
            bb.Inflate(mm(0.15))
            return (not edge.Contains(bb)) or any(bb.Intersects(o) for o in obs)
        if not clash():
            continue
        start = t.GetPosition()
        fb = f.GetBoundingBox(False, False)
        cands = []
        for dy in (-1, 1):
            cands.append(pcbnew.VECTOR2I(f.GetPosition().x, (fb.GetTop() - mm(0.7)) if dy < 0 else (fb.GetBottom() + mm(0.7))))
        for dx in (-1, 1):
            cands.append(pcbnew.VECTOR2I((fb.GetLeft() - mm(1.6)) if dx < 0 else (fb.GetRight() + mm(1.6)), f.GetPosition().y))
        ok = False
        for c in cands:
            t.SetPosition(c)
            if not clash():
                ok = True; moved += 1
                break
        if not ok:
            t.SetPosition(start); t.SetVisible(False); hidden += 1
    return moved, hidden


def build(kind, out):
    os.makedirs(out, exist_ok=True)
    if kind in ("A", "A12"):
        esp12 = kind == "A12"
        B = Builder("AGRI-GRID NODE-A1 MAINBOARD v1.1" + (" ESP-12F" if esp12 else ""))
        B.bottom = D.A12_BOTTOM if esp12 else D.A_BOTTOM
        B.outline(D.A_W, D.A_H)
        for p in (D.A12_PARTS if esp12 else D.A_PARTS):
            B.place(*p)
        x0, y0, x1, y1 = D.A12_KEEPOUT if esp12 else D.A_KEEPOUT
        B.zone(None, None, x0, y0, x1, y1, keepout=True)
        if esp12:
            B.text("AGRI-GRID NODE-A1 v1.1 ESP-12F", 20.0, 2.0, 1.0)
            B.text("ANTENNA: NO COPPER", (x0 + x1) / 2, 0.9 + (y1 - y0) / 2 + 3.4, 0.8, layer=pcbnew.B_SilkS)
            B.text("ADS1115 module", 20.5, 8.3, 0.8)
            B.text("PROG: FLASH + RESET", 79.5, 35.0, 0.8)
        else:
            B.text("AGRI-GRID NODE-A1 v1.1", 30.0, 2.2, 1.2)
            B.text("ANTENNA: NO COPPER", x1 - 2.0, (y0 + y1) / 2, 0.8, rot=90)
            B.text("<- USB  ESP32 DevKit V1 30-pin", 21.0, 12.2, 0.8)
        labels = [("J1", "BATT+ GND"), ("J4", "5V TRG ECH GND"), ("J2", "3V3 DQ GND"), ("J3", "3V3 DQ GND"),
                  ("J5", "3V3 WIP GND"), ("J6", "V1 O1 V2 O2 G G")]
        fpm = {f.GetReference(): f for f in B.b.GetFootprints()}
        for ref, lab in labels:
            f = fpm[ref]
            pads = sorted(f.Pads(), key=lambda p: p.GetPosition().x)
            cx = (pads[0].GetPosition().x + pads[-1].GetPosition().x) / 2e6
            B.text(f"{ref} {lab}", cx, D.TB_Y - 4.4, 0.8)
            f.Reference().SetVisible(False)
        name = "agrigrid_node_a1_esp12" if esp12 else "agrigrid_node_a1"
        w, h = D.A_W, D.A_H
    else:
        w, h = D.B_VARIANTS[kind]
        B = Builder(f"AGRI-GRID {kind}")
        B.bottom = set()
        B.outline(w, h, r=1.0)
        for p in D.b_parts(w, h):
            B.place(*p)
        B.text(f"AGRI-GRID {kind} v1.0", w / 2, 21.8 if h < 45 else h - 9.0, 0.8, layer=pcbnew.B_SilkS)
        B.text("VIN OUT GND", w / 2, 5.2, 0.8, layer=pcbnew.B_SilkS)
        B.text("G1 SNS G2", w / 2, h - 5.0, 0.8, layer=pcbnew.B_SilkS)
        name = f"agrigrid_{kind.lower()}"
        for f in B.b.GetFootprints():          # references that would hang off a narrow board
            bb = f.Reference().GetBoundingBox()
            if bb.GetLeft() < mm(0.6) or bb.GetRight() > mm(w - 0.6):
                f.Reference().SetVisible(False)
    bad = B.overlaps()
    print("silk refs moved/hidden:", fix_silk(B))
    if kind == "A12":   # crowded pairs left after the automatic pass (DRC review, v1.1)
        for f in B.b.GetFootprints():
            if f.GetReference() in ("R28", "C17", "R3", "R29", "TP2"): f.Reference().SetVisible(False)
    path = os.path.join(out, name + ".kicad_pcb")
    B.b.Save(path)
    write_netclasses(path)
    return B, path, bad


def route(path, passes=80):
    b = pcbnew.LoadBoard(path)
    dsn = path.replace(".kicad_pcb", ".dsn")
    ses = path.replace(".kicad_pcb", ".ses")
    if os.path.exists(ses) and os.environ.get("REUSE_SES"):
        from ses_import import import_ses
        print("reusing", ses, import_ses(b, ses))
        return b
    if os.path.exists(ses):
        os.remove(ses)
    ok = pcbnew.ExportSpecctraDSN(b, dsn)
    assert ok, "DSN export failed"
    cmd = ["xvfb-run", "-a", "java", "-jar", FR, "-de", dsn, "-do", ses, "-mp", str(passes)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    if not os.path.exists(ses):
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("freerouting produced no SES")
    from ses_import import import_ses
    nt, nv = import_ses(b, ses)
    print(f"imported {nt} track segments, {nv} vias")
    return b


def finish(b, path, pours):
    w = b.GetBoardEdgesBoundingBox()
    W, H = w.GetWidth() / 1e6, w.GetHeight() / 1e6
    gnd = b.FindNet("GND")
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        if not pours:
            break
        z = pcbnew.ZONE(b)
        z.SetLayer(layer); z.SetNet(gnd)
        z.SetLocalClearance(mm(0.3)); z.SetMinThickness(mm(0.25))
        z.SetThermalReliefGap(mm(0.4)); z.SetThermalReliefSpokeWidth(mm(0.4))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        o = z.Outline(); o.NewOutline()
        for x, y in [(0, 0), (W, 0), (W, H), (0, H)]:
            o.Append(mm(x), mm(y))
        b.Add(z)
    sense = b.FindNet("SENSE")
    if pours and sense:
        # keep the top-side GND pour about 1 mm away from the SENSE trace: less fixed
        # parasitic capacitance on the oscillator node, so more of the swing comes from the soil
        import math
        for t in b.GetTracks():
            if t.GetNetCode() != sense.GetNetCode() or t.GetLayer() != pcbnew.F_Cu or t.Type() != pcbnew.PCB_TRACE_T:
                continue
            a, e = t.GetStart(), t.GetEnd()
            dx, dy = e.x - a.x, e.y - a.y
            L = math.hypot(dx, dy)
            if L < mm(2.0):
                continue
            ux, uy = dx / L, dy / L
            g = mm(1.1)
            nx, ny = -uy * g, ux * g
            sx, sy = a.x + ux * mm(0.8), a.y + uy * mm(0.8)   # stop short of the pads
            ex, ey = e.x - ux * mm(0.8), e.y - uy * mm(0.8)
            z = pcbnew.ZONE(b)
            z.SetIsRuleArea(True)
            z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False)
            z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False)
            ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); z.SetLayerSet(ls)
            o = z.Outline(); o.NewOutline()
            for px, py in [(sx + nx, sy + ny), (ex + nx, ey + ny), (ex - nx, ey - ny), (sx - nx, sy - ny)]:
                o.Append(int(px), int(py))
            b.Add(z)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    b.Save(path)
    rpt = path.replace(".kicad_pcb", "_drc.txt")
    pcbnew.WriteDRCReport(b, rpt, pcbnew.EDA_UNITS_MILLIMETRES, True)
    return rpt


if __name__ == "__main__":
    if sys.argv[1] == "--route-only":
        path = sys.argv[2]
        b = route(path)
        rpt = finish(b, path, pours=True)
        print("routed, DRC:", rpt)
        raise SystemExit(0)
    kind, out = sys.argv[1], sys.argv[2]
    B, path, bad = build(kind, out)
    print("saved", path)
    for x in bad:
        print("  OVERLAP", x)
    if "--route" in sys.argv:
        # route in a fresh process so pcbnew reads the net classes just written to the .kicad_pro
        subprocess.run([sys.executable, os.path.abspath(__file__), "--route-only", path], check=True)
