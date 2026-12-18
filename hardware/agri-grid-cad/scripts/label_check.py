import os, sys, trimesh, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT=os.environ.get("AGRI_CAD_OUT","/mnt/project-files/agri-grid-cad")
fig,axs=plt.subplots(1,3,figsize=(20,6))
def draw(ax, mesh, origin, normal, title, swap=False, flipx=False):
    sec=mesh.section(plane_origin=origin, plane_normal=normal)
    for loop in sec.discrete:
        a,b=(loop[:,1],loop[:,0]) if swap else (loop[:,0],loop[:,1])
        if flipx: a=-a
        ax.plot(a,b,'k-',lw=0.6)
    ax.set_aspect('equal'); ax.set_title(title,fontsize=9)
lid=trimesh.load(f"{OUT}/stl/E_02_enclosure_lid.stl")
z=lid.bounds[1][2]-1.6-0.3
# mounted view: up = -X, right = +Y  -> plot (y, -x)
sec=lid.section(plane_origin=[0,0,z],plane_normal=[0,0,1])
for loop in sec.discrete: axs[0].plot(loop[:,1],-loop[:,0],'k-',lw=0.5)
axs[0].set_aspect('equal'); axs[0].set_title("Lid as mounted (slice 0.3 mm inside the nameplate recess)",fontsize=9)
base=trimesh.load(f"{OUT}/stl/E_01_enclosure_base.stl")
x=105.4-0.25
sec=base.section(plane_origin=[x,0,0],plane_normal=[1,0,0])
for loop in sec.discrete: axs[1].plot(loop[:,1],loop[:,2],'k-',lw=0.5)
axs[1].set_aspect('equal'); axs[1].set_title("Gland wall seen from outside (slice 0.25 mm into the labels)",fontsize=9)
tr=trimesh.load(f"{OUT}/stl/E_03_component_tray.stl")
sec=tr.section(plane_origin=[0,0,2.8],plane_normal=[0,0,1])
for loop in sec.discrete: axs[2].plot(loop[:,0],loop[:,1],'k-',lw=0.5)
axs[2].set_aspect('equal'); axs[2].set_title("Tray top, pocket labels",fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/renders/labels_check.png",dpi=100)
