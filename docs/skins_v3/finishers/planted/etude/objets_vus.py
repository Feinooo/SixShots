# -*- coding: utf-8 -*-
"""Les objets seuls, vus de près (aperçu rapide) :  python.exe -I -B objets_vus.py <dossier de travail> <planted | roped_in> <image.jpg> [largeur] [lieu]"""
import os
import sys
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import apercu as A
# teinte, matière : celles que pose le code du jeu
ROLES = {"Lame": ((104, 108, 112), "SmoothPlastic"), "Biseau": ((206, 209, 213), "Metal"), "Garde": ((58, 60, 62), "SmoothPlastic"), "Manche": ((158, 166, 146), "SmoothPlastic"), "Boulons": ((150, 154, 158), "Metal"),
         "Fantome": ((200, 206, 212), "SmoothPlastic"), "Dalle": ((170, 176, 190), "SmoothPlastic"), "Caillou": ((170, 176, 190), "SmoothPlastic"), "Fissure": ((34, 34, 38), "SmoothPlastic"), "Copeau": ((206, 209, 213), "Metal"),
         "Quart": ((158, 166, 146), "SmoothPlastic"), "Boucle": ((158, 166, 146), "SmoothPlastic"), "Noeud": ((158, 166, 146), "SmoothPlastic"), "Bout": ((158, 166, 146), "SmoothPlastic")}


def vue(z, L, oeil, vise, fov, W, H, lieu):
    """L : [(pièce, place (x, y, z), échelle, rotation 3x3 ou None)]"""
    v = A.Vue(oeil, vise, fov, W, H, lieu)
    v.boites([((-60, -4, -60), (60, 0, 60), "sol", 1)])
    for nom, p, k, R in L:
        V, G, N = z[nom + ".V"] * k, z[nom + ".G"], z[nom + ".N"]
        if R is not None:
            V, N = V @ np.array(R).T, N @ np.array(R).T
        c, mat = ROLES[nom]
        v.triangles(V + np.array(p), N, A.lin(np.array(c) / 255) * A.lin(G)[..., None], A.MATIERES[mat])
    return np.asarray(v.image(), np.float32)


if __name__ == "__main__":
    z = np.load(os.path.join(sys.argv[1], sys.argv[2] + ".npz"))
    W = int(sys.argv[4]) if len(sys.argv) > 4 else 700
    lieu = sys.argv[5] if len(sys.argv) > 5 else "clair"
    ry = lambda a: [[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]
    if sys.argv[2] == "planted":
        B = [(n, (0, .6, 0), 1, None) for n in ("Lame", "Biseau", "Garde", "Manche", "Boulons")]
        T = [(n, (0, .6, 0), 1, ry(-.7)) for n in ("Lame", "Biseau", "Garde", "Manche", "Boulons")]
        D = [("Dalle", (-2, .5, 0), 1, ry(.4)), ("Caillou", (-.6, .5, 0), 1, None), ("Copeau", (.6, .5, 0), 1, ry(.5)), ("Fissure", (2, .02, 0), 1, None)]
        R = [vue(z, B, (0, 4.2, 9), (0, 4.2, 0), 52, W * 5 // 8, W, lieu), vue(z, T, (2, 5, 8.5), (0, 4.2, 0), 52, W * 5 // 8, W, lieu), vue(z, B, (.3, 3.2, 3.6), (.1, 3.2, 0), 52, W * 5 // 8, W, lieu), vue(z, D, (0, 2.6, 4.4), (0, .3, 0), 52, W, W, lieu)]
    else:
        C = []
        for j in range(3):
            C += [("Quart", (0, .7 + .42 * j, 0), 1.45, ry(-np.pi / 2 * i)) for i in range(4)]
        R = [vue(z, C + [("Noeud", (0, 1.2, 1.6), 1, None)], (0, 2.6, 5), (0, 1.1, 0), 50, W, W, lieu), vue(z, [("Boucle", (0, .16, 0), 1.45, None), ("Boucle", (.1, .44, 0), 1.45, ry(.5))], (0, 2.6, 5), (0, .3, 0), 50, W, W, lieu),
             vue(z, [("Noeud", (-.6, 1, 0), 1, None), ("Bout", (.2, 1, 0), 1, None)], (0, 1.4, 2.4), (0, 1, 0), 50, W, W, lieu)]
    A.ecrire(A.planche(R, len(R)), sys.argv[3], 90)
