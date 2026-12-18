"""Magnetic check for the Stream 1B float (2 x N52 8x3 mm discs at r = 13.35 mm, same pole up)
against the reed ladder inside the 12 mm tube. Needs: pip install magpylib numpy
It prints the axial field Bz along the rod axis and, for a ladder of reeds at a given pitch,
how often more than one reed is closed, how often none is, and whether the
"highest closed reed" reading ever runs backwards as the float rises.
Reed pull-in is given in mT. Datasheets give ampere-turns (AT); a common rule of thumb is
roughly 0.1 mT per AT, uncertain by about 2x, so bench-test one reed with the real float."""
import numpy as np
import magpylib as magpy

BR = 1.43            # T, N52 remanence (about 1.42-1.48)
MAG_D, MAG_H, MAG_R = 8.0, 3.0, 13.35
BLADE = 10.0         # mm of reed blade the field is averaged over


def float_magnets(z0=0.0):
    mags = []
    for ang in (0.0, 180.0):
        x = MAG_R * np.cos(np.radians(ang)); y = MAG_R * np.sin(np.radians(ang))
        mags.append(magpy.magnet.Cylinder(polarization=(0, 0, BR), dimension=(MAG_D, MAG_H),
                                          position=(x, y, z0)))
    return magpy.Collection(*mags)


def bz_avg(coll, zc):
    zs = np.linspace(zc - BLADE / 2, zc + BLADE / 2, 11)
    obs = np.c_[np.zeros_like(zs), np.zeros_like(zs), zs] / 1000.0   # magpylib uses metres
    c = coll.copy(); c.position = np.array(c.position) / 1000.0
    for ch in c.children:
        ch.position = np.array(ch.position) / 1000.0
        ch.dimension = np.array(ch.dimension) / 1000.0
    return float(np.mean(magpy.getB(c, obs)[:, 2])) * 1000.0         # mT


def ladder(pitch, pull_mT, n=8, step=0.5):
    reeds = np.arange(n) * pitch
    zs = np.arange(-pitch, reeds[-1] + pitch, step)
    coll = float_magnets()
    multi = none = rev = 0; last = None
    for zf in zs:
        closed = [i for i, zr in enumerate(reeds) if abs(bz_avg(coll, zr - zf)) >= pull_mT]
        if len(closed) > 1: multi += 1
        if not closed: none += 1
        top = max(closed) if closed else last
        if last is not None and top is not None and top < last: rev += 1
        last = top
    k = len(zs)
    return round(100 * multi / k), round(100 * none / k), rev


if __name__ == "__main__":
    coll = float_magnets()
    print("Bz (mT) on the axis, blade-averaged, vs distance from the magnet plane:")
    for d in (0, 3, 6, 9, 12, 15, 20, 25, 30):
        print(f"  {d:3d} mm  {bz_avg(coll, d):7.2f}")
    print("\npitch  pull-in  %>1 closed  %none closed  reversals")
    for pitch in (12.5, 15.0, 25.0):
        for pull in (1.5, 2.5, 4.0):
            print(f"{pitch:5.1f}  {pull:5.1f} mT  {ladder(pitch, pull)}")
