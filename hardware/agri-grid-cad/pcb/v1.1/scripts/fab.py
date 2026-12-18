"""Export Gerbers + drill + renders for one routed board into OUT/<name>/ and zip it."""
import subprocess, sys, os, zipfile, glob
sys.path.insert(0, "/home/user/pcb")
from render import render
pcb, name, out = sys.argv[1], sys.argv[2], sys.argv[3]
g = os.path.join(out, name + "_gerbers"); os.makedirs(g, exist_ok=True)
run = lambda *a: subprocess.run(list(a), check=True, capture_output=True, text=True)
run("kicad-cli", "pcb", "export", "gerbers", "--layers",
    "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts",
    "--subtract-soldermask", "--use-drill-file-origin", "-o", g + "/", pcb)
run("kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--excellon-separate-th",
    "--generate-map", "--map-format", "pdf", "-o", g + "/", pcb)
run("kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both",
    "-o", os.path.join(out, name + "_pick_and_place.csv"), pcb)
files = sorted(glob.glob(g + "/*"))
z = os.path.join(out, name + "_gerbers.zip")
with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
    for p in files:
        f.write(p, os.path.basename(p))
render(pcb, os.path.join(out, name + "_top.png"), "F.Cu,F.SilkS,F.Mask,Edge.Cuts", 1600)
render(pcb, os.path.join(out, name + "_bottom.png"), "B.Cu,B.SilkS,Edge.Cuts", 1600, mirror=True)
render(pcb, os.path.join(out, name + "_assembly_top.png"), "F.Fab,Edge.Cuts", 1600)
render(pcb, os.path.join(out, name + "_assembly_bottom.png"), "B.Fab,Edge.Cuts", 1600, mirror=True)
print(name, len(files), "files ->", z)
