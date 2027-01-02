# -*- coding: utf-8 -*-
"""
Les maillages des deux finishers du BLACKTHORN, tels qu'ils partent dans le jeu : boîtes et triangles dans fiche.json (partie « objets », le reste de la fiche
est gardé), et un cache .npz pour l'aperçu.      python.exe -I -B mailles.py <dossier de travail>
"""
import json
import os
import sys
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import forme as F


def planted():
    l, b = F.lame()
    m, v = F.manche()
    return {"Lame": l, "Biseau": b, "Garde": F.garde(), "Manche": m, "Boulons": v, "Fantome": F.fantome(), "Dalle": F.dalle(), "Caillou": F.caillou(), "Fissure": F.fissure(), "Ombre": F.ombre(), "Copeau": F.copeau()}


def roped_in():
    return {"Quart": F.quart(), "Boucle": F.boucle(), "Noeud": F.noeud(), "Bout": F.bout()}


TOUS = {"planted": planted, "roped_in": roped_in}


def charger(nom):
    """-> { pièce : (sommets (n,3,3), gris (n,3), normales (n,3,3)) }"""
    return {k: l.tableaux() for k, l in TOUS[nom]().items()}


if __name__ == "__main__":
    for nom in TOUS:
        M = charger(nom)
        p = os.path.join(ICI, "..", nom, "fiche.json")
        fiche = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        fiche["repere"] = "jeu : x la droite du tueur, y le haut, z vers le tueur ; l'avant (-z) s'éloigne de lui. Blender : (-x, z, y). 1 = 1 stud."
        fiche["objets"] = {k: {"triangles": len(V), "min": [round(float(x), 4) for x in V.reshape(-1, 3).min(0)], "max": [round(float(x), 4) for x in V.reshape(-1, 3).max(0)]} for k, (V, G, N) in M.items()}
        fiche["triangles"] = sum(o["triangles"] for o in fiche["objets"].values())
        json.dump(fiche, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        np.savez(os.path.join(sys.argv[1], nom + ".npz"), **{k + s: a for k, t in M.items() for s, a in zip((".V", ".G", ".N"), t)})
        # contrôle : un objet fermé a un volume positif (les faces regardent dehors)
        vol = {k: float((np.cross(V[:, 0], V[:, 1]) * V[:, 2]).sum() / 6) for k, (V, G, N) in M.items()}
        print(nom, fiche["triangles"], {k: (o["triangles"], round(vol[k], 3)) for k, o in fiche["objets"].items()})
