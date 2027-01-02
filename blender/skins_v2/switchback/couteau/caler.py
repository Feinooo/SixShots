# -*- coding: utf-8 -*-
"""SWITCHBACK : pose nos contours sur la référence redressée et mesure l'écart. Images dans le dossier PRIVÉ.  python.exe -I -B caler.py"""
import os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
from outils import *
import formes_switchback as F
import relever as R


def planche(im, y0, y1, z0, z1, e, f, lignes):
    W, H = int((y1 - y0) * e), int((z1 - z0) * e)
    X, Y = np.meshgrid((np.arange(W) + .5) / e + y0, (np.arange(H) + .5) / e + z0)
    P = R.vers_photo(np.stack([X, Y], -1))
    A = prendre(im, P[..., 0], P[..., 1])
    for (L, c, ferme) in lignes:
        trait(A, (np.asarray(L) - [y0, z0]) * e, c, 1.3, ferme)
    ecrire(A, R.SORTIE + f)


def distance(P, C):
    """distance de chaque point de P à la ligne brisée fermée C"""
    a, b = C, np.roll(C, -1, 0)
    d = b - a
    t = np.clip(((P[:, None] - a) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1)
    return np.hypot(*np.moveaxis(P[:, None] - a - t[..., None] * d, -1, 0)).min(1)


if __name__ == "__main__":
    im = lire(R.PHOTO)[..., :3]
    L, zone = F.contour_lame()
    M = F.contour_manche()
    A, B = F.dans_manche(M, "A"), F.dans_manche(M, "B")
    J, V, K, Bl = (1, .85, 0), (0.1, 1, .2), (1, .25, .1), (.1, .9, 1)
    lig = [(L, J, True), (F.BISEAU, V, False), (F.CONTRE, V, False), (F.PLONGEE, V, False), (A, Bl, True), (B, Bl, True), (F.arc(F.GOUJON, F.R_GOUJON, 0, 360, 40), K, True)]
    for c in "AB":
        for p, r in ((F.TROU1, F.R_TROU1), (F.TROU2, F.R_TROU2), ((0, 0), 0.0385), ((0, 0), 0.022)):
            lig.append((F.dans_manche(F.arc(p, r, 0, 360, 40), c), K, True))
        for l in F.L_PIL:
            lig.append((F.dans_manche(F.pilule(F.PIL0, F.PIL1, l), c), K, True))
    planche(im, -2.34, 0.50, -0.27, 0.27, 800, "calage.png", lig)
    planche(im, -2.34, -1.10, -0.18, 0.25, 1500, "calage_lame.png", lig)
    planche(im, -1.35, -0.35, -0.20, 0.24, 1700, "calage_talon.png", lig)
    c = np.load(R.SORTIE + "contours.npz")["c0"][::4]
    tout = {"lame": L, "manche A": A, "manche B": B}
    D = np.stack([distance(c, q) for q in tout.values()])
    k = D.argmin(0)
    for i, n in enumerate(tout):
        d = D[i][k == i]
        print("%-9s écart moyen %.4f, 95 %% sous %.4f, plus grand %.4f (unités ; 1 px de la photo = 0,0012)" % (n, d.mean(), np.percentile(d, 95), d.max()))
