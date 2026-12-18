"""Make BOM CSVs from design.py (one row per value+footprint, refs grouped)."""
import csv, sys, collections
import design as D
def bom(parts, path, qty_note=""):
    g = collections.OrderedDict()
    for p in parts:
        ref, lib, fp, val, *_r, note = p
        if ref.startswith("H") and lib == "MountingHole": continue
        k = (val, fp)
        g.setdefault(k, {"refs": [], "notes": []})
        g[k]["refs"].append(ref)
        if note: g[k]["notes"].append(f"{ref}: {note}")
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Qty", "Refs", "Value", "Footprint", "Part / note"])
        for (val, fp), v in g.items():
            w.writerow([len(v["refs"]), " ".join(v["refs"]), val, fp, "; ".join(v["notes"])])
    return len(g)
out = sys.argv[1]
print(bom(D.A_PARTS, f"{out}/BOM_node_a1_mainboard.csv"))
print(bom(D.A12_PARTS, f"{out}/BOM_node_a1_esp12_mainboard.csv"))
print(bom(D.b_parts(16, 40), f"{out}/BOM_osc_probe_board.csv"))
