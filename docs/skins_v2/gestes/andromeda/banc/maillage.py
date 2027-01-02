# -*- coding: utf-8 -*-
"""Le maillage complet du Sheriff ANDROMEDA (mm, axes de Blender), d'après _cache/geo.npz du modèle. Ce fichier ne garde que les faces dessinées : les flancs
droits (miroirs qui relisent la même peinture) et cinq cartouches n'y sont pas. Ils sont refaits ici. numpy seul, rien n'est écrit chez le modèle.
   python -I -B maillage.py   -> pieces.json (centre de chaque pièce, en mètres)"""
import json, math, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", ".."))
MOD = os.path.join(RAC, "blender", "skins_v2", "andromeda", "sheriff"); CENTRE = np.array([0, -18.5, 46.5])
def cle(p): return {tuple(x) for x in np.round(p.mean(1) / .25).astype(int).tolist()}
def ajoute(P, N, UV, P2, N2):
    """les faces de P2 qui ne sont pas déjà là (à un quart de millimètre près)"""
    vu = {(a + i, b + j, c + k) for a, b, c in cle(P) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)}; ok = np.array([tuple(x) not in vu for x in np.round(P2.mean(1) / .25).astype(int).tolist()], bool)
    return np.concatenate([P, P2[ok]]), np.concatenate([N, N2[ok]]), np.concatenate([UV, UV[:len(P2)][ok]])
def charger():
    """-> { nom : (positions, normales, uv) } par triangle"""
    g = np.load(os.path.join(MOD, "_cache", "geo.npz")); noms = [str(x) for x in g["pieces"]]; o = {}
    for i, n in enumerate(noms):
        k = g["piece"] == i
        if k.any(): o[n] = (g["pos"][k], g["nor"][k], g["uv"][k])
    mir = np.array([-1., 1, 1])
    for n in ("Corps_Carcasse", "Corps_Croissant"):
        P, N, UV = o[n]; o[n] = ajoute(P, N, UV, P * mir, N * mir)
    if "Galaxie_D" not in o: P, N, UV = o["Galaxie_G"]; o["Galaxie_D"] = (P * mir, N * mir, UV)
    def tourne(x, a, c=CENTRE): cs, s = math.cos(a), math.sin(a); R = np.array([[cs, 0, s], [0, 1, 0], [-s, 0, cs]]); return (x - c) @ R.T + c
    for i in range(1, 7):                                # la chambre i : 60 degrés de plus, du haut vers le flanc gauche
        for q in ("Cartouche", "Planete"):
            n, n1 = "Barillet_%s_%d" % (q, i), "Barillet_%s_1" % q
            if n not in o: P, N, UV = o[n1]; a = math.radians(60 * (i - 1)); o[n] = (tourne(P, a), tourne(N, a, 0), UV)
    P, N, UV = o["Barillet"]; m = P.mean(1); k = np.hypot(m[:, 0], m[:, 2] - 60) < 5.6                                   # (le dedans des chambres)
    for i in range(1, 6): a = math.radians(60 * i); q = o["Barillet"]; o["Barillet"] = tuple(np.concatenate([x, y]) for x, y in zip(q, (tourne(P[k], a), tourne(N[k], a, 0), UV[k])))
    return {n: o[n] for n in noms}
if __name__ == "__main__":
    M = charger(); F = json.load(open(os.path.join(MOD, "fiche.json"), encoding="utf-8"))["triangles"]; c = {}
    for n, (P, N, UV) in M.items():
        v = P.reshape(-1, 3) / 1000; c[n] = [round(float(x), 6) for x in (v.min(0) + v.max(0)) / 2]; print("%-22s %5d triangles (fiche : %d)" % (n, len(P), F.get(n, 0)), c[n])
    json.dump(c, open(os.path.join(ICI, "pieces.json"), "w"), indent=0)
