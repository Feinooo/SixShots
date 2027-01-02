# -*- coding: utf-8 -*-
"""L'avant-bras et l'arme : ce que l'oeil VERRAIT entrer.  python -I -B bras.py [scène ...]   (banc.py s'en sert aussi)
Vu : des points de l'arme dans la boîte du bras, à moins de 0,12 stud sous une face tournée vers l'oeil, dans l'écran. La crosse et l'anneau ont le
droit d'être dans la main (les 0,62 premiers studs du bras)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
import maillage
from scenes import jouer
from maths import outil
M4 = lambda q: np.vstack([np.array(q).reshape(3, 4), [0, 0, 0, 1]])
def serre(P, pas=1.6):
    """des points serrés (mm) sur les faces"""
    q = [P.reshape(-1, 3)]; L = np.linalg.norm(P - np.roll(P, 1, 1), axis=2).max(1)
    for n_ in (2, 4, 8, 16, 32):
        t = P[(L > pas * n_ / 2) & (L <= pas * n_ if n_ < 32 else True)]; a = np.linspace(0, 1, n_ + 1); q += [t[:, 0] + (t[:, 1] - t[:, 0]) * u + (t[:, 2] - t[:, 0]) * v for u in a for v in a if u + v <= 1 + 1e-9]
    return np.unique(np.round(np.concatenate(q) * 2) / 2, axis=0)
Q = None
def points():
    global Q
    if Q is None: G = maillage.charger(); Q = {n: (lambda p: np.c_[outil(p / 1000), np.ones(len(p))])(serre(G[n][0])) for n in G if not n.startswith("Barillet_")}
    return Q
def entre(im):
    """-> nombre de points vus en train d'entrer, pièce la plus touchée"""
    A4 = M4(im["bras"]); A = np.linalg.inv(A4); N = {}
    for n, P in points().items():
        x = P @ (A @ M4(im["pieces"][n]))[:3].T; z0 = .62 if n in ("Corps_Crosse", "Corps_Anneau") else .12; x = x[(np.abs(x[:, 0]) < .288) & (np.abs(x[:, 1]) < .279) & (x[:, 2] > z0) & (x[:, 2] < 4.8)]
        if not len(x): continue
        oeil = A[:3, 3]; prof = np.full(len(x), 9.)
        for ax, h in ((0, .288), (1, .279)):
            for s_ in (-1, 1):
                if s_ * oeil[ax] > h: prof = np.minimum(prof, h - s_ * x[:, ax])
        if oeil[2] < 0: prof = np.minimum(prof, x[:, 2])
        y = x @ A4[:3, :3].T + A4[:3, 3]; N[n] = int(((prof < .12) & (y[:, 2] < -.3) & (np.abs(y[:, 1] / y[:, 2]) < .84) & (np.abs(y[:, 0] / y[:, 2]) < 1.5)).sum())
    return sum(N.values()), max(N, key=N.get) if N else ""
def scene(nom): return [(i["t"],) + entre(i) for i in jouer(nom) if i["t"] >= -1e-6]
if __name__ == "__main__":
    for nom in sys.argv[1:] or ("sortie", "inspection", "attente_tour", "attente_griffe"): print(nom, " ".join("%.2f:%d(%s)" % (t, n, q) for t, n, q in scene(nom) if n > 12) or "jamais")
