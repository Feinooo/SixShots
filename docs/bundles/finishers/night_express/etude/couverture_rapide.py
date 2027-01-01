# -*- coding: utf-8 -*-
"""
La même question que couverture.py (combien de temps un adversaire est-il caché ?), sans Blender : on dessine en noir, avec leurs vraies opacités, le
train, la voie et la vapeur vus par le tueur (apercu.py), et on compte les pixels du rectangle de 2 x 5 studs d'un adversaire debout 5 ou 10 studs
derrière l'hélice. Caché = plus de 70 % de ses pixels laissent passer moins de la moitié de la lumière.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" couverture_rapide.py <scene.json> [...]
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import numpy as np
import apercu as A

for f in sys.argv[1:]:
    D = json.load(open(f, encoding="utf-8"))
    o, piv, k = np.array(D["camera"]), np.array(D["pivot"]), D["k"]
    w, h, v = 384, 216, np.array((0, piv[1] + 3.4, 0))
    ims = [i for i in D["images"] if .9 < i["t"] < 2.3]
    dt, H = ims[1]["t"] - ims[0]["t"], {}
    for im in ims:
        E = A.Ecran(o, v, 80, w, h)
        E.c[:] = 1
        for p in im["pieces"]:
            if p["nom"] not in A.MAILLES or p["nom"] == "cube" or p["tr"] > .97:
                continue
            V, T, _ = A.MAILLES[p["nom"]]
            x, y, z, *r = p["cf"]
            P = (V * np.array(p["taille"])) @ np.array(r).reshape(3, 3).T + np.array((x, y, z))
            N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
            for t in T[((o - P[T[:, 0]]) * N).sum(1) > 0]:
                E.tri(P[t], np.zeros((3, 3)), 1 - p["tr"], ecrit=False)
        for q in im["particules"]:
            if q["im"] == "bouffee" and q["tr"] < .97:
                c = np.array(q["p"])
                z = (o - c) / np.linalg.norm(o - c)
                x = np.cross((0, 1, 0), z)
                x /= np.linalg.norm(x)
                A.carre(E, c, x * q["s"] / 2, np.cross(z, x) * q["s"] / 2, np.zeros(3), 1 - q["tr"], A.IM["bouffee"])
        for d in (5, 10):
            for x in range(-14, 15):
                c = []
                for X in (x - 1, x + 1):
                    for Y in (piv[1] - .2, piv[1] + 4.8):
                        q = (np.array((X, Y, piv[2] - 12 * k - d)) - o) @ E.R.T
                        c.append((w / 2 + q[0] / q[2] * E.f, h / 2 - q[1] / q[2] * E.f))
                a, b = np.floor(np.min(c, 0)).astype(int), np.ceil(np.max(c, 0)).astype(int)
                M = E.c[max(a[1], 0):b[1], max(a[0], 0):b[0], 0]
                H.setdefault((d, x), []).append(bool(M.size) and (M < .5).mean() > .7)
    for d in (5, 10):
        def suite(l):
            m = n = 0
            for q in l:
                n = n + 1 if q else 0
                m = max(m, n)
            return m * dt
        L = [l for q, l in H.items() if q[0] == d]
        print("%s, adversaire %d studs derrière : %.3f s d'affilée, %.3f s en tout" % (os.path.basename(f), d, max(map(suite, L)), max(map(sum, L)) * dt), flush=True)
