"""Shaded isometric render of gen3d.py meshes with matplotlib (no OpenGL needed)."""
import sys, numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
prefix, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
cols = {"pcb": (0.08, 0.42, 0.2), "parts": (0.72, 0.72, 0.75), "modules": (0.15, 0.3, 0.7)}
fig = plt.figure(figsize=(11, 7.5)); ax = fig.add_subplot(111, projection="3d")
light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
allv = []; T = []; F = []
for g, c in cols.items():
    try:
        m = trimesh.load(f"{prefix}_{g}.stl")
    except Exception:
        continue
    tri = m.vertices[m.faces]; allv.append(m.vertices)
    sh = 0.45 + 0.55 * np.clip(m.face_normals @ light, 0, 1)
    fc = np.clip(np.outer(sh, c), 0, 1)
    T.append(tri); F.append(fc)
pc = Poly3DCollection(np.vstack(T), facecolors=np.vstack(F), edgecolors="none", linewidths=0)
pc.set_zsort("max")
ax.add_collection3d(pc)
V = np.vstack(allv); mn, mx = V.min(0), V.max(0)
ax.set_xlim(mn[0], mx[0]); ax.set_ylim(mn[1], mx[1]); ax.set_zlim(mn[2], mn[2] + (mx[0] - mn[0]) * 0.35)
ax.set_box_aspect((mx[0] - mn[0], mx[1] - mn[1], (mx[0] - mn[0]) * 0.35))
ax.dist = 7
ax.view_init(elev=32, azim=-62); ax.set_axis_off()
ax.set_title(title, fontsize=12)
plt.tight_layout(); plt.savefig(out, dpi=110)
