# -*- coding: utf-8 -*-
"""Le maillage complet du Sheriff ANDROMEDA v3 (mm, axes de Blender), d'après _cache/geometrie.pkl du modèle. numpy seul, rien n'est écrit chez le modèle.
   python -I -B maillage.py   -> pieces.json (centre de chaque pièce, en mètres)"""
import json, os, pickle
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.normpath(os.path.join(ICI, *[".."] * 6))
MOD = os.path.join(RAC, "blender", "skins_v3", "andromeda", "sheriff")
def geometrie():
    return pickle.load(open(os.path.join(MOD, "_cache", "geometrie.pkl"), "rb"))[2]
def charger(matieres=False):
    """-> { nom : (positions, normales, uv[, matière]) } par triangle"""
    G = geometrie(); return {n: (g["pos"][g["faces"]], g["nor"], g["uv"]) + ((g["mat"],) if matieres else ()) for n, g in G.items()}
if __name__ == "__main__":
    M = charger(); F = json.load(open(os.path.join(MOD, "fiche.json"), encoding="utf-8"))["triangles"]; c = {}
    for n, (P, N, UV) in M.items():
        v = P.reshape(-1, 3) / 1000; c[n] = [round(float(x), 6) for x in (v.min(0) + v.max(0)) / 2]; print("%-22s %5d triangles (fiche : %d)" % (n, len(P), F.get(n, 0)), c[n])
    json.dump(c, open(os.path.join(ICI, "pieces.json"), "w"), indent=0)
