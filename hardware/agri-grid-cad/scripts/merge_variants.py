"""Collect the per-conduit-size checks (stl/S2_by_conduit_ID/*/variant_check.json)
into audit.json under "conduit_variants"."""
import glob, json, os
ROOT = os.environ.get("AGRI_CAD_OUT", "/mnt/project-files/agri-grid-cad")
rows = []
for f in sorted(glob.glob(os.path.join(ROOT, "stl", "S2_by_conduit_ID", "ID_*", "variant_check.json"))):
    with open(f) as fh:
        rows.append(json.load(fh))
ap = os.path.join(ROOT, "audit.json")
with open(ap) as fh:
    a = json.load(fh)
a["conduit_variants"] = rows
a["conduit_variants_all_ok"] = bool(rows) and all(
    all(r["watertight"].values()) and r["cap_vs_C2_clash_mm3"] == 0 for r in rows)
with open(ap, "w") as fh:
    json.dump(a, fh, indent=1)
print(len(rows), "variants, all ok:", a["conduit_variants_all_ok"])
