# -*- coding: utf-8 -*-
"""Où sont, sur l'arme, les dessins de la peinture que le module allume : noeuds des constellations d'or, coeurs des galaxies, étoiles du croissant.
Part des places écrites dans AnimsSheriffAndromeda.lua, regarde la peinture AUTOUR de chacune sur le maillage (le dépliage peut changer), et dit de combien
la tache d'or (ou la plus claire) s'en écarte. À RELANCER si le modèle ou la peinture change :  python -I -B points.py   (écart de plus de 0,5 mm : recopier)
Mètres, axes de Roblox : X droite, Y haut, -Z la bouche ; flanc gauche."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
import numpy as np
import maillage
from rendu import lire8, MOD
M = maillage.charger(); T = lire8(os.path.join(MOD, "Andromeda_Couleur.png")).astype(float); H = T.shape[0]
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AnimsSheriffAndromeda.lua"), encoding="utf-8").read()
def table(nom): a = SRC.index("local %s = {" % nom); return [tuple(float(x) for x in v) for v in re.findall(r"Vector3\.new\((-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\)", SRC[a:SRC.index("\nlocal ", a + 5)])]
def sous(piece, y, z, cote):
    """points (y, z) en mm de Blender -> x de la surface la plus à l'extérieur de ce côté, et sa couleur"""
    P, N, UV = M[piece]; a, b, c = P[:, 0, 1:], P[:, 1, 1:], P[:, 2, 1:]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); d = np.where(abs(d) < 1e-9, 1e-9, d)
    X, C = np.full(len(y), np.nan), np.zeros((len(y), 3)); bon = np.where((P[..., 1].min(1) < y.max()) & (P[..., 1].max(1) > y.min()) & (P[..., 2].min(1) < z.max()) & (P[..., 2].max(1) > z.min()))[0]
    for i in bon:
        b1 = ((y - a[i, 0]) * (c[i, 1] - a[i, 1]) - (c[i, 0] - a[i, 0]) * (z - a[i, 1])) / d[i]; b2 = ((b[i, 0] - a[i, 0]) * (z - a[i, 1]) - (y - a[i, 0]) * (b[i, 1] - a[i, 1])) / d[i]
        w = np.stack([1 - b1 - b2, b1, b2], 1); m = (w > -1e-6).all(1); x = w @ P[i][:, 0]; m &= np.isnan(X) | (x * cote > X * cote)
        if m.any(): X[m] = x[m]; uv = w[m] @ UV[i]; C[m] = T[np.clip(((1 - uv[:, 1]) * H).astype(int), 0, H - 1), np.clip((uv[:, 0] * H).astype(int), 0, H - 1)]
    return X, C
def dit(titre, L, piece, or_=True, r=1.6, leve=.25):
    print("--", titre, "(%s)" % piece); pas = np.arange(-r, r + .01, .1); Y, Z = (q.ravel() for q in np.meshgrid(pas, pas)); ok = np.hypot(Y, Z) <= r; Y, Z = Y[ok], Z[ok]
    for p in L:
        y0, z0 = p[2] * 1000, p[1] * 1000
        for _ in range(3):                           # la fenêtre suit la tache
            X, C = sous(piece, y0 + Y, z0 + Z, 1); g = np.clip(C[:, 0] - C[:, 2] - 50, 0, None) if or_ else np.clip(C.sum(1) - 430, 0, None); g = np.where(np.isnan(X), 0, g)
            if g.sum() < 1: break
            y0, z0 = y0 + (g * Y).sum() / g.sum(), z0 + (g * Z).sum() / g.sum()
        x = sous(piece, np.array([y0]), np.array([z0]), 1)[0][0]
        if g.sum() < 1 or np.isnan(x): print("   ?? rien autour de", p); continue
        q = (-(x + leve) / 1000, z0 / 1000, y0 / 1000); print("   Vector3.new(%.5f, %.5f, %.5f), -- écart %.1f mm en plan, %.1f mm en épaisseur" % (*q, 1000 * np.hypot(q[1] - p[1], q[2] - p[2]), 1000 * abs(q[0] - p[0])))
dit("GRANDE", table("GRANDE"), "Corps_Carcasse"); dit("PETITE", table("PETITE"), "Corps_Carcasse")
N = table("NOYAUX"); dit("NOYAUX, hanche", N[:1], "Galaxie_G", False, 2.5); dit("NOYAUX, croissant", N[2:3], "Corps_Croissant", False, 2.5)
dit("SEMIS", table("SEMIS"), "Corps_Croissant", False, 1.2)
