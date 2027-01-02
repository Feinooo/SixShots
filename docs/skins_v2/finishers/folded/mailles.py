# -*- coding: utf-8 -*-
"""
Les maillages des deux finishers, tels qu'ils partent dans le jeu : écrit fiche.json (boîtes, triangles) à côté de chaque finisher, et un cache .npz pour l'aperçu.
    python.exe -I -B mailles.py <dossier de travail>
"""
import json
import os
import sys
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import forme as F

ECART = .125                                # (éventail) entre deux lames : 9 lames = 1 stud d'épaisseur au plus large


def folded():
    r = {"Talon": F.talon()}
    for c, n in ((-1, "G"), (1, "D")):
        for k, l in F.manche(c).items():
            r["%s_%s" % (k, n)] = l
    return r


def fanned_out():
    return {"Lame": F.lame(), **F.moyeu(.62)}


TOUS = {"folded": folded, "fanned_out": fanned_out}


def charger(nom):
    """-> { pièce : (sommets (n,3,3), gris (n,3), normales (n,3,3)) }"""
    return {k: l.tableaux() for k, l in TOUS[nom]().items()}


if __name__ == "__main__":
    for nom in TOUS:
        M = charger(nom)
        D = os.path.join(ICI, "..", nom)
        fiche = {"repere": "jeu : x la droite du tueur, y le haut, z vers le tueur ; l'avant (-z) s'éloigne de lui. Blender : (-x, z, y). 1 = 1 stud.",
                 "objets": {k: {"triangles": len(V), "min": [round(float(x), 4) for x in V.reshape(-1, 3).min(0)], "max": [round(float(x), 4) for x in V.reshape(-1, 3).max(0)]} for k, (V, G, N) in M.items()}}
        fiche["triangles"] = sum(o["triangles"] for o in fiche["objets"].values())
        json.dump(fiche, open(os.path.join(D, "fiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        np.savez(os.path.join(sys.argv[1], nom + ".npz"), **{k + s: a for k, t in M.items() for s, a in zip((".V", ".G", ".N"), t)})
        print(nom, fiche["triangles"], {k: o["triangles"] for k, o in fiche["objets"].items()})
