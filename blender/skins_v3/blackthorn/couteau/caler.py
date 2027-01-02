# -*- coding: utf-8 -*-
"""BLACKTHORN : pose nos contours sur la photo redressée et mesure l'écart. Images dans le dossier PRIVÉ.  python.exe -I -B caler.py"""
import os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
from outils import *
import formes_blackthorn as F
import relever as R

if __name__ == "__main__":
    im, a = R.photo()
    f = im * a[..., None] + 0.5 * (1 - a[..., None])
    L, zone = F.contour_lame()
    y = np.linspace(-0.66, 0.31, 90)
    manche = np.concatenate([np.stack([y, F.haut_m(y)], 1), np.stack([y, F.bas_m(y)], 1)[::-1]])
    u = np.linspace(0, 1, 60)
    mic = np.concatenate([np.stack(F.micarta_plan(u, 0 * u)[:2], 1), np.stack(F.micarta_plan(0 * u + 1, u)[:2], 1), np.stack(F.micarta_plan(u, 0 * u + 1)[:2], 1)[::-1], np.stack(F.micarta_plan(0 * u, u)[:2], 1)[::-1]])
    t = F.TETON
    teton = np.array([(t["y0"], t["z"] - t["ecrou"][1]), (t["ecrou"][0], t["z"] - t["ecrou"][1]), (t["ecrou"][0], t["z"] - t["filet"][1]), (t["filet"][0], t["z"] - t["filet"][1]),
                      (t["filet"][0], t["z"] + t["filet"][1]), (t["ecrou"][0], t["z"] + t["filet"][1]), (t["ecrou"][0], t["z"] + t["ecrou"][1]), (t["y0"], t["z"] + t["ecrou"][1])])
    J, V, K, B = (1, .85, 0), (0.1, 1, .2), (1, .3, .1), (.1, .9, 1)
    lig = [(L, J, True), (F.BISEAU, V, False), (F.CONTRE[0], V, False), (F.CONTRE[1], V, False), (F.PLONGEE, V, False), (F.PLONGEE2, V, False), (F.MEULE, B, False), (F.GARDE, B, True), (manche, J, True), (mic, V, True),
           (F.POMMEAU, B, True), (teton, K, True), (F.POUCE, K, False)] + [(F.arc(c, F.R_BOULON, 0, 360, 40), K, True) for c in F.BOULONS]
    lig += [(np.array(F.GORGE) + (0, s * F.L_GORGE), K, False) for s in (-1, 1)] + [(F.marque()[0] * F.R_MARQUE + F.MARQUE, K, True)]
    for nom, (y0, y1, z0, z1, e) in dict(calage=(-2.36, 0.56, -0.26, 0.36, 690), calage_lame=(-2.33, -1.45, -0.18, 0.22, 1900), calage_dents=(-1.65, -0.70, -0.2, 0.2, 1900), calage_manche=(-0.80, 0.54, -0.26, 0.34, 1300)).items():
        A = R.redresser(f, e, y0, y1, z0, z1)
        for (l, c, ferme) in lig:
            trait(A, (np.asarray(l) - [y0, z0]) * e, c, 1.2, ferme)
        ecrire(A, R.SORTIE + nom + ".png")
    c = np.load(R.SORTIE + "contours.npz")["c0"][::3]
    tout = {"lame": L, "garde": np.array(F.GARDE), "manche": manche, "pommeau": np.array(F.POMMEAU), "téton": teton}
    D = np.stack([F.distance(c, q) for q in tout.values()])
    k = D.argmin(0)
    for i, n in enumerate(tout):
        d = D[i][k == i]
        print("%-9s écart moyen %.4f, 95 %% sous %.4f, plus grand %.4f (studs ; 1 px de la photo = 0,0053)" % (n, d.mean(), np.percentile(d, 95), d.max()))
    print("ensemble : moyen %.4f" % D.min(0).mean())
