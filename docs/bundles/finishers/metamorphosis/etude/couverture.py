# -*- coding: utf-8 -*-
"""
Équité : combien de temps le finisher cache-t-il un point de l'écran du tueur ? Calcul sur le vrai FBX (mailles.npz, voir croquis.py) et sur ce
que le vrai module a calculé (banc.py -> plein_air.json, 60 images par seconde) : des rayons partent de l'oeil du tueur vers une grille de
points 5 et 10 studs derrière la victime ; une pièce « cache » si elle laisse passer moins de 20 %. Le corps de la victime n'est pas compté :
il était déjà là.
    python.exe -I couverture.py <mailles.npz> <scene.json>
"""
import json
import sys
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
M = np.load(sys.argv[1])
M = {k[:-2]: M[k] for k in M.files if k.endswith("|p")}
d = json.load(open(sys.argv[2], encoding="utf-8"))
oeil = np.array(d["camera"], float)
T = np.array([im["t"] for im in d["images"]])
pas = T[1] - T[0]
X, Y = np.arange(-8, 8.01, .5), np.arange(.5, 5.3, .5)
k = np.linspace(0, 2 * np.pi, 13)


def plan(p):                                          # projection sur le plan z = oeil - 1
    w = np.maximum(oeil[2] - p[..., 2], .05)
    return np.stack([(p[..., 0] - oeil[0]) / w, (p[..., 1] - oeil[1]) / w], -1)


def suite(m):                                         # la plus longue durée d'affilée
    best, c = np.zeros(m.shape[1:]), np.zeros(m.shape[1:])
    for l in m:
        c = np.where(l, c + 1, 0)
        best = np.maximum(best, c)
    return best * pas


SANS_CADRE = "--sans-cadre" in sys.argv                # (le cadre noir des ailes : des nervures de 0,1 stud, on voit entre)
for dist in (5, 10):
    gx, gy = np.meshgrid(X, Y, indexing="ij")
    Q = plan(np.stack([gx, gy, np.full(gx.shape, -float(dist))], -1)).reshape(-1, 2)
    vu = np.zeros((len(T), len(Q)), bool)
    for n, im in enumerate(d["images"]):
        for p in im["pieces"]:
            if p["nom"] not in M or p["tr"] >= .20 or SANS_CADRE and p["nom"].startswith("Aile_"):
                continue
            t = plan((M[p["nom"]] * np.array(p["taille"])) @ np.array(p["cf"][3:]).reshape(3, 3).T + np.array(p["cf"][:3]))
            lo, hi = t.min((0, 1)), t.max((0, 1))
            q = np.nonzero(((Q >= lo) & (Q <= hi)).all(1) & ~vu[n])[0]
            if not len(q):
                continue
            a = [(t[:, (i + 1) % 3, 0] - t[:, i, 0])[:, None] * (Q[q, 1][None] - t[:, i, 1][:, None]) - (t[:, (i + 1) % 3, 1] - t[:, i, 1])[:, None] * (Q[q, 0][None] - t[:, i, 0][:, None]) for i in range(3)]
            vu[n, q] |= (((a[0] >= 0) & (a[1] >= 0) & (a[2] >= 0)) | ((a[0] <= 0) & (a[1] <= 0) & (a[2] <= 0))).any(0)
    vu = vu.reshape(len(T), len(X), len(Y))
    for nom, a, b in (("la chrysalide (0 - 1,05)", 0, 1.05), ("ailes et morceaux (1,05 - 2,80)", 1.05, 3), ("les ailes seules (1,45 - 2,80)", 1.45, 3)):
        m = vu[(T >= a) & (T < b)]
        s = suite(m)
        ent = suite(np.lib.stride_tricks.sliding_window_view(m, 4, axis=1).mean((2, 3)) > .7)
        i, j = np.unravel_index(s.argmax(), s.shape)
        print("%2d studs derrière, %-32s : le pire point %.2f s (x %.1f, y %.1f) ; %2d %% des points cachés plus de 0,25 s ; un adversaire entier caché à plus de 70 %% : %.2f s" % (dist, nom, s.max(), X[i], Y[j], round((s > .26).mean() * 100), ent.max()))
        if "-v" in sys.argv:
            for r in s.T[::-1]:
                print("   ", " ".join("%3d" % round(v * 100) for v in r))
