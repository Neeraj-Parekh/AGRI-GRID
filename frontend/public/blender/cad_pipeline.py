#!/usr/bin/env python3
"""AGRI-GRID CAD pipeline: download component CAD, convert it, report it.

WHAT THIS SOLVES
    Blender cannot read STEP natively, and FreeCAD's headless CLI has two traps
    that silently do nothing:

      1. freecadcmd treats EVERY positional argument as a document to open, so
         `freecadcmd conv.py in.step out.stl` runs the script and then tries to
         open out.stl as a CAD file. Paths are passed by environment variable.
      2. Mesh.export() walks App.ActiveDocument.Objects and reports "None of the
         objects can be exported to a mesh file" for a bare meshFromShape result.
         The mesh object's own write() goes straight to disk instead.

    Both are handled below so a batch of files either converts or reports why.

USAGE
    cad_pipeline.py fetch <manifest.json>   download every github_url to cad/
    cad_pipeline.py convert                 cad/*.step -> out/<name>.stl
    cad_pipeline.py report                  bounding box + face count per STL

The manifest is a JSON list of {"name": ..., "github_url": ...}.
"""

import json
import os
import subprocess
import sys

AGRI = os.path.expanduser("~/agri-grid-3d")
CAD_DIR = os.path.join(AGRI, "cad")
OUT_DIR = os.path.join(AGRI, "out")
CONVERTER = os.path.join(AGRI, "step2stl.py")

# The KiCad official 3D model library. Every entry here is a real manufacturer
# or library footprint, CC-BY-SA licensed, downloadable with no account.
KICAD = "https://raw.githubusercontent.com/KiCad/kicad-packages3D/master/"

# Curated for the AGRI-GRID field node. Each is a real component that replaces a
# hand-placed box with actual geometry.
MANIFEST = [
    # ---- the display: a real SSD1306 module PCB, glass, bezel and connector
    {
        "name": "oled_module",
        "github_url": KICAD + "Display.3dshapes/Adafruit_SSD1306.step",
        "replaces": "the 27.8 mm module box on the board",
    },
    # ---- the Heltec's 2 x 18 headers, at the real 2.54 mm pitch
    {
        "name": "pinheader_1x18",
        "github_url": KICAD + "Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x18_P2.54mm_Vertical.step",
        "replaces": "the 36 hand-placed gold cylinders",
    },
    # ---- a real USB connector. NOTE: this is Micro-B, not the C the Heltec
    # uses; there is no USB-C in this library. Kept because a real connector
    # beats a box, and the substitution is recorded, not hidden.
    {
        "name": "usb_microb",
        "github_url": KICAD + "Connector_USB.3dshapes/USB_Micro-B_Molex_47346-0001.step",
        "replaces": "the 9 x 7 x 3 nickel box",
    },
    # ---- real SMD passives. These are the ones that read as "electronics" on
    # the board: black body, silver terminations, correct 0402/0603 scale.
    {
        "name": "r_0603",
        "github_url": KICAD + "Resistor_SMD.3dshapes/R_0603_1608Metric.step",
        "replaces": "nothing yet -- board detail pass",
    },
    {
        "name": "c_0805",
        "github_url": KICAD + "Capacitor_SMD.3dshapes/C_0805_2012Metric.step",
        "replaces": "nothing yet -- board detail pass",
    },
    # ---- a real QFN package: leads, exposed pad, body. Stands in for the
    # ESP32-S3 and the SX1262, both of which are QFN.
    {
        "name": "qfn_48",
        "github_url": KICAD + "Package_DFN_QFN.3dshapes/QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm.step",
        "replaces": "the 8 x 8 x 1 Tier-3 block",
    },
    # ---- a real 2.45 GHz chip antenna. The node runs 865 MHz, so this is a
    # placeholder for form, not a frequency-accurate part.
    {
        "name": "chip_antenna",
        "github_url": KICAD + "RF_Antenna.3dshapes/Johanson_2450AT43F0100.step",
        "replaces": "nothing yet",
    },
]


def fetch(manifest=MANIFEST):
    os.makedirs(CAD_DIR, exist_ok=True)
    ok, bad = [], []
    for item in manifest:
        dest = os.path.join(CAD_DIR, item["name"] + ".step")
        if os.path.isfile(dest) and os.path.getsize(dest) > 1000:
            ok.append((item["name"], "cached"))
            continue
        r = subprocess.run(
            ["curl", "-sL", "--max-time", "90", "-o", dest, item["github_url"]],
            capture_output=True, text=True)
        if r.returncode != 0 or not os.path.isfile(dest):
            bad.append((item["name"], "curl rc=%s" % r.returncode))
            continue
        size = os.path.getsize(dest)
        # A GitHub 404 body is small and starts with "404:" -- catch it here
        with open(dest, "rb") as f:
            head = f.read(32)
        if size < 2000 or not head.startswith(b"ISO-10303-21"):
            bad.append((item["name"], "not a STEP (%d bytes)" % size))
            continue
        ok.append((item["name"], "%d bytes" % size))
    print("FETCHED %d" % len(ok))
    for name, note in ok:
        print("  OK   %-16s %s" % (name, note))
    for name, note in bad:
        print("  FAIL %-16s %s" % (name, note))
    return len(bad) == 0


def convert():
    os.makedirs(OUT_DIR, exist_ok=True)
    srcs = sorted(f for f in os.listdir(CAD_DIR) if f.lower().endswith(".step"))
    ok, bad = 0, 0
    for f in srcs:
        stem = f[:-5]
        src = os.path.join(CAD_DIR, f)
        dst = os.path.join(OUT_DIR, stem + ".stl")
        env = dict(os.environ, STEP_SRC=src, STEP_DST=dst)
        r = subprocess.run(["freecadcmd", CONVERTER],
                           capture_output=True, text=True, env=env, timeout=300)
        out = (r.stdout or "") + (r.stderr or "")
        wrote = os.path.isfile(dst) and os.path.getsize(dst) > 100
        tris = ""
        for line in out.splitlines():
            if line.startswith("TRIANGLES"):
                tris = line.split()[-2] + " tris"
        if wrote:
            ok += 1
            print("  OK   %-16s %d bytes %s" % (stem, os.path.getsize(dst), tris))
        else:
            bad += 1
            print("  FAIL %-16s %s" % (stem, out.strip().splitlines()[-1][:80]))
    print("CONVERTED %d, FAILED %d" % (ok, bad))
    return bad == 0


def report():
    import struct
    files = sorted(f for f in os.listdir(OUT_DIR) if f.endswith(".stl"))
    if not files:
        print("no STL in", OUT_DIR)
        return
    print("%-18s %10s %9s %7s" % ("file", "bytes", "tris", "bbox mm"))
    for f in files:
        p = os.path.join(OUT_DIR, f)
        size = os.path.getsize(p)
        with open(p, "rb") as fh:
            fh.seek(80)
            n = struct.unpack("<I", fh.read(4))[0]
            lo = [1e18] * 3
            hi = [-1e18] * 3
            for _ in range(n):
                fh.read(12)
                for _v in range(3):
                    xyz = struct.unpack("<3f", fh.read(12))
                    for i in range(3):
                        lo[i] = min(lo[i], xyz[i])
                        hi[i] = max(hi[i], xyz[i])
                fh.read(2)
        bbox = "%.1f x %.1f x %.1f" % (
            hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2])
        print("%-18s %10d %9d %7s" % (f, size, n, bbox))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fetch"
    {"fetch": fetch, "convert": convert, "report": report}[cmd]()
