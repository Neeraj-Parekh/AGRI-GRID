"""Minimal Specctra SES importer for KiCad 7 python (ImportSpecctraSES needs the GUI board)."""
import re, pcbnew

def tokenize(s):
    return re.findall(r'\(|\)|"[^"]*"|[^\s()]+', s)

def parse(tokens):
    stack = [[]]
    for t in tokens:
        if t == '(':
            stack.append([])
        elif t == ')':
            x = stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t.strip('"'))
    return stack[0][0]

def find(node, key):
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            yield c

def import_ses(board, ses_path):
    tree = parse(tokenize(open(ses_path).read()))
    routes = next(find(tree, 'routes'))
    res = next(find(routes, 'resolution'))
    scale = {'um': 1e-3, 'mil': 0.0254, 'mm': 1.0}[res[1]] / float(res[2])   # SES unit -> mm
    L = {'F.Cu': pcbnew.F_Cu, 'B.Cu': pcbnew.B_Cu}
    vias_def = {}
    lib = next(find(routes, 'library_out'), None)
    if lib:
        for pad in find(lib, 'padstack'):
            name = pad[1]
            m = re.search(r'_(\d+):(\d+)_um', name)
            if m:
                vias_def[name] = (int(m.group(1)) / 1000, int(m.group(2)) / 1000)
    P = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(float(x) * scale), pcbnew.FromMM(-float(y) * scale))
    nt = vt = 0
    no = next(find(routes, 'network_out'))
    for net in find(no, 'net'):
        ni = board.FindNet(net[1])
        for w in find(net, 'wire'):
            path = next(find(w, 'path'))
            layer, width = path[1], float(path[2]) * scale
            pts = path[3:]
            xy = [(pts[i], pts[i + 1]) for i in range(0, len(pts) - 1, 2)]
            for a, b in zip(xy, xy[1:]):
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(P(*a)); t.SetEnd(P(*b)); t.SetWidth(pcbnew.FromMM(width))
                t.SetLayer(L[layer]); t.SetNet(ni)
                board.Add(t); nt += 1
        for v in find(net, 'via'):
            name, x, y = v[1], v[2], v[3]
            dia, drill = vias_def.get(name, (0.7, 0.35))
            via = pcbnew.PCB_VIA(board)
            via.SetPosition(P(x, y)); via.SetWidth(pcbnew.FromMM(dia)); via.SetDrill(pcbnew.FromMM(drill))
            via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); via.SetNet(ni)
            board.Add(via); vt += 1
    return nt, vt
