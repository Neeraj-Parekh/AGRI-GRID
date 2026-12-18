"""Slice every STL with PrusaSlicer (A1 + PETG profile a1_petg.ini) and write the real
filament grams, print time and any slicer warnings into audit.json.
Usage: python3 slice_check.py   (needs prusa-slicer on PATH; AGRI_CAD_OUT as for the CAD script)
Times are PrusaSlicer's estimate at the speeds in a1_petg.ini; Bambu Studio on an A1
is usually faster. Grams are for 4 walls, 5 top/bottom layers, 25 % gyroid."""
import json, os, re, subprocess, sys, tempfile

ROOT = os.environ.get("AGRI_CAD_OUT", "/mnt/project-files/agri-grid-cad")
HERE = os.path.dirname(os.path.abspath(__file__))
INI = os.environ.get("AGRI_SLICER_INI", os.path.join(HERE, "a1_petg.ini"))
# float is printed lighter (15 % infill) on purpose: it has to float
OVERRIDES = {"03_mag_float_anti_jam": ["--fill-density", "15%"]}


def slice_one(stl, outdir):
    name = os.path.splitext(os.path.basename(stl))[0]
    g = os.path.join(outdir, name + ".gcode")
    cmd = ["prusa-slicer", "--export-gcode", "--load", INI, "--center", "128,128"] + \
        OVERRIDES.get(name, []) + ["-o", g, stl]
    r = subprocess.run(cmd, capture_output=True, text=True)
    log = r.stdout + r.stderr
    warn = [l.strip() for l in log.splitlines() if "warning" in l.lower() or "error" in l.lower()]
    grams = tmin = None
    if os.path.exists(g):
        with open(g, errors="ignore") as f:
            txt = f.read()
        m = re.search(r"; filament used \[g\] = ([\d.]+)", txt)
        grams = float(m.group(1)) if m else None
        m = re.search(r"; estimated printing time \(normal mode\) = (.+)", txt)
        if m:
            t = m.group(1)
            d = dict((u, int(v)) for v, u in re.findall(r"(\d+)([dhms])", t))
            tmin = round(d.get("d", 0) * 1440 + d.get("h", 0) * 60 + d.get("m", 0) + d.get("s", 0) / 60.0)
    return name, {"slicer_g": grams, "slicer_minutes": tmin, "slicer_warnings": warn,
                  "returncode": r.returncode, "infill": "15%" if name in OVERRIDES else "25%"}


def main():
    aud_p = os.path.join(ROOT, "audit.json")
    audit = json.load(open(aud_p))
    out = tempfile.mkdtemp(prefix="agri_slice_")
    res = {}
    for p in audit["parts"]:
        name, r = slice_one(os.path.join(ROOT, "stl", p["name"] + ".stl"), out)
        p.update(r)
        res[name] = r
        print(f"{name:34s} {r['slicer_g']!s:>7} g {r['slicer_minutes']!s:>5} min  warnings={r['slicer_warnings']}")
    tot = sum((p["slicer_g"] or 0) * p["qty"] for p in audit["parts"])
    mins = sum((p["slicer_minutes"] or 0) * p["qty"] for p in audit["parts"])
    audit["total_slicer_filament_g"] = round(tot, 1)
    audit["total_slicer_hours"] = round(mins / 60.0, 1)
    audit["slicer_warnings_any"] = any(p["slicer_warnings"] for p in audit["parts"])
    audit["slicer_profile"] = os.path.basename(INI)
    # float buoyancy from the sliced mass, not the estimate
    fl = next(p for p in audit["parts"] if p["name"].startswith("03_"))
    C = audit["checks"]
    mag_g = 2 * 3.14159 * 4.0 ** 2 * 3.0 * 7.5e-3
    m = fl["slicer_g"] + mag_g
    C["float_mass_from_slicer_g_incl_magnets"] = round(m, 1)
    C["float_draft_from_slicer_mm"] = round(30.0 * m / C["float_displacement_full_g"], 1)
    C["float_reserve_buoyancy_g"] = round(C["float_displacement_full_g"] - m, 1)
    json.dump(audit, open(aud_p, "w"), indent=2)
    print(json.dumps({k: audit[k] for k in ("total_slicer_filament_g", "total_slicer_hours", "slicer_warnings_any")}))
    print({k: C[k] for k in ("float_mass_from_slicer_g_incl_magnets", "float_draft_from_slicer_mm", "float_reserve_buoyancy_g")})


if __name__ == "__main__":
    main()
