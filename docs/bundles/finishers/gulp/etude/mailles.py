# -*- coding: utf-8 -*-
"""Les maillages de leurre.py sans Blender (la géométrie y est du calcul pur) : {nom: (sommets dans une boîte de 1, triangles, UV par coin)}, repère du jeu."""
import os
import sys
import types
import numpy as np
sys.dont_write_bytecode = True
MON = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, MON)
sys.modules.setdefault("bpy", types.ModuleType("bpy"))
import leurre


def lire():
    r = {}
    for nom, f in leurre.PIECES.items():
        M = f()
        V = np.concatenate(M.v)[:, [0, 2, 1]] * (-1, 1, 1)
        a, b = V.min(0), V.max(0)
        r[nom] = ((V - (a + b) / 2) / np.maximum(b - a, 2e-3), np.array(M.f), np.array(M.t))
    return r


def matrice(p):
    """la place d'une pièce (JSON du banc) : sommets de la boîte de 1 -> monde"""
    x, y, z, *m = p["cf"]
    R = np.array(m).reshape(3, 3)
    return R * np.array(p["taille"]), np.array((x, y, z))
