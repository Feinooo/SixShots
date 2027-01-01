# -*- coding: utf-8 -*-
"""
ÉQUITÉ : combien de temps le leurre cache-t-il un point de l'écran ? Calcul sur les vrais maillages, aux places données par le vrai module (banc.py, 120
images par seconde) : des rayons partent de l'oeil du tueur vers des points placés 3, 8 et 15 studs derrière la victime, du sol à 5,5 studs.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I couverture.py <dossier des gulp_equite_*.json>
Rend la durée la plus longue sur tous les points, et la durée pendant laquelle un adversaire entier (2 x 5 studs) est caché à plus de 70 %.
"""
import glob
import json
import os
import sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mailles

T = mailles.lire()
for f in sorted(glob.glob(os.path.join(sys.argv[1], "gulp_equite_*.json"))):
    d = json.load(open(f, encoding="utf-8"))
    nom = os.path.basename(f)[12:-5]
    oeil = np.array(d["tueur"]) + (0, 1.6, 0)
    dt = d["images"][1]["t"] - d["images"][0]["t"]
    X, H = np.arange(-16, 10.1, 1.0), np.arange(.5, 5.6, .5)
    # tous les points, ramenés sur le plan z = 1 devant l'oeil (l'oeil regarde vers -z)
    G = np.array([[(x - oeil[0], h - oeil[1]) for h in H] for x in X])
    dur = {}
    for recul in (3, 8, 15):
        prof = oeil[2] + recul
        Q = (G / prof).reshape(-1, 2)
        vu = []
        for im in d["images"]:
            m = np.zeros(len(Q), bool)
            for p in im["pieces"]:
                if not p["nom"].startswith("Leurre") or p["tr"] > .5:
                    continue
                V, F, _ = T[p["nom"]]
                A, c = mailles.matrice(p)
                W = V @ A.T + c - oeil
                z = np.maximum(-W[:, 2], .05)
                S = W[:, :2] / z[:, None]
                a, b, c = S[F[:, 0]], S[F[:, 1]], S[F[:, 2]]
                ok = z[F].min(1) > .06
                a, b, c = a[ok], b[ok], c[ok]
                r = Q[~m]
                w0 = (b[:, 0] - a[:, 0]) * (r[:, None, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (r[:, None, 0] - a[:, 0])
                w1 = (c[:, 0] - b[:, 0]) * (r[:, None, 1] - b[:, 1]) - (c[:, 1] - b[:, 1]) * (r[:, None, 0] - b[:, 0])
                w2 = (a[:, 0] - c[:, 0]) * (r[:, None, 1] - c[:, 1]) - (a[:, 1] - c[:, 1]) * (r[:, None, 0] - c[:, 0])
                m[~m] = (((w0 >= 0) & (w1 >= 0) & (w2 >= 0)) | ((w0 <= 0) & (w1 <= 0) & (w2 <= 0))).any(1)
            vu.append(m.reshape(len(X), len(H)))
        vu = np.array(vu)
        du = vu.sum(0) * dt
        cor = [((vu[:, i:i + 3].reshape(len(vu), -1).mean(1) > .7).sum() * dt) for i in range(len(X) - 2)]
        i, j = np.unravel_index(du.argmax(), du.shape)
        print("tueur %-6s à %2d studs derrière : le pire point %.3f s (x %.0f, h %.1f) ; un adversaire caché à plus de 70 %% : %.3f s au pire (x %.0f)" % (nom, recul, du.max(), X[i], H[j], max(cor), X[int(np.argmax(cor)) + 1]), flush=True)
