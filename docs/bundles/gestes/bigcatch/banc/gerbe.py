# -*- coding: utf-8 -*-
"""SB_Gerbe.png : la gerbe d'eau du tir, vue de face (512, blanc et gris, transparente ; les teintes viennent du code). Des langues rondes et inégales autour
d'un anneau mince, quelques perles au bout : de l'eau de bande dessinée, pas une flamme.
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B gerbe.py"""
import math, os, random
import numpy as np
import OpenImageIO as oiio
N, E = 512, 3
ICI = os.path.dirname(os.path.abspath(__file__))
A = random.Random(12)
Y, X = np.mgrid[0:N * E, 0:N * E]; X, Y = (X + .5) / (N * E) * 2 - 1, (Y + .5) / (N * E) * 2 - 1
d = np.full(X.shape, 9.0)                            # distance au bord de l'eau (négatif : dedans)
lis = lambda a, b, k: -np.log(np.exp(-np.minimum(a, 3) * k) + np.exp(-np.minimum(b, 3) * k)) / k
n = 9
R = np.hypot(X, Y)
d = np.abs(R - .30) - .055                           # l'anneau
perles = []
for i in range(n):
    a = (i + A.uniform(-.28, .28)) / n * 2 * math.pi
    L = A.uniform(.56, .80) if i % 2 else A.uniform(.74, .90)
    c, s = math.cos(a), math.sin(a)
    u, v = X * c + Y * s, -X * s + Y * c
    v = v - A.uniform(-.16, .16) * np.clip(u - .3, 0, 1) ** 2 * 2
    t = np.clip((u - .28) / (L - .28), 0, 1)
    r = .075 * (1 - t) ** 1.3 + .020 + .030 * np.clip((t - .72) / .28, 0, 1) ** 1.5   # fine, puis une tête ronde
    d = lis(d, np.hypot(u - (.28 + t * (L - .28)), v) - r, 34)
    if i % 2 == 0 or L < .7: perles.append((c * (L + .085), s * (L + .085), A.uniform(.018, .030)))
for x, y, r in perles: d = np.minimum(d, np.hypot(X - x, Y - y) - r)
al = np.clip(-d * N / 2 / 1.3 + .5, 0, 1)
bord = np.clip(1 + d / .040, 0, 1)                    # 1 au bord, 0 au coeur : un liseré plus sombre, le ventre clair
g = 1 - .30 * bord ** 2 * (d < 0)
haut = np.clip(1 - np.abs(d + .030) / .012, 0, 1) * (Y < -X * .3) * .12
g = np.clip(g + haut, 0, 1)
coeur = np.exp(-(R / .30) ** 4) * .30                # un peu de brume dans l'anneau
al = np.maximum(al, coeur)
def reduire(a): return a.reshape(N, E, N, E).mean((1, 3))
ga, a_ = reduire(g * al), reduire(al)
im = np.dstack([np.where(a_ > 1e-3, ga / np.maximum(a_, 1e-3), 1)] * 3 + [a_]).astype(np.float32)
f = os.path.normpath(os.path.join(ICI, "..", "SB_Gerbe.png"))
o = oiio.ImageOutput.create(f); sp = oiio.ImageSpec(N, N, 4, "uint8"); sp.attribute("oiio:UnassociatedAlpha", 1); o.open(f, sp); o.write_image(im); o.close(); print(f)
