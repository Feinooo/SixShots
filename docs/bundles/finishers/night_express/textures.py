# -*- coding: utf-8 -*-
"""
SIX SHOTS : les images de NIGHT EXPRESS, dessinées par le calcul, en blanc et gris (le code les teinte). 256 x 256, fond transparent.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I textures.py
NE_Nuit.png     une flaque ronde au bord perdu : la nuit (teintée bleu nuit).
NE_Semis.png    les étoiles de cette nuit-là, à poser dessus.
NE_Etoile.png   l'étoile de la fin : un coeur et quatre branches fines, deux longues, deux courtes.
NE_Faisceau.png le faisceau du phare (le long de u : du fanal vers le loin).
La vapeur est celle du couteau : LT_Bouffee et LT_Rond, déjà en ligne.
"""
import os
import struct
import zlib
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
N, S = 256, 3


def png(nom, gris, alpha, bord=True):
    q = lambda M: M.reshape(N, S, N, S).mean((1, 3))
    a = q(alpha)
    g = np.where(a > .002, q(gris * alpha) / np.maximum(a, 1e-4), 1)
    im = np.zeros((N, N, 4), np.uint8)
    im[..., :3] = np.clip(np.round(g * 255), 0, 255).astype(np.uint8)[..., None]
    im[..., 3] = np.clip(np.round(a * 255), 0, 255).astype(np.uint8)
    brut = b"".join(b"\0" + im[y].tobytes() for y in range(N))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    if bord:
        assert im[0, :, 3].max() == im[-1, :, 3].max() == im[:, 0, 3].max() == im[:, -1, 3].max() == 0, nom + " touche son bord"
    with open(os.path.join(D, nom), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("  ", nom, "opacité moyenne %.2f, max %.2f" % (a.mean(), a.max()))


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


g = (np.arange(N * S) + .5) / (N * S) * 2 - 1
X, Y = np.meshgrid(g, -g)
r, th = np.hypot(X, Y), np.arctan2(Y, X)
# la nuit : pleine au milieu, un bord qui s'effiloche en douceur (jamais un disque net)
b = .80 + .055 * np.sin(3 * th + .6) + .035 * np.sin(5 * th + 2.1) + .02 * np.sin(9 * th)
png("NE_Nuit.png", np.ones_like(r) * .92 + .08 * lisse(r, .2, .8), 1 - lisse(r, b * .50, b * 1.06))
# le semis : 46 étoiles, quelques grosses, rangées pour ne pas se toucher
rng = np.random.default_rng(11)
a = np.zeros_like(r)
pts = []
while len(pts) < 46:
    p = rng.uniform(-.78, .78, 2)
    if np.hypot(*p) < .74 and all(np.hypot(*(p - q)) > .13 for q in pts):
        pts.append(p)
for i, p in enumerate(pts):
    d = np.hypot(X - p[0], Y - p[1])
    s = .030 if i < 6 else .019 if i < 20 else .012
    f = (1 if i < 20 else .8) * (1 - .6 * lisse(np.hypot(*p), .45, .78))
    a = np.maximum(a, f * np.exp(-(d / s) ** 2))
    if i < 6:
        for u, v in ((X - p[0], Y - p[1]), (Y - p[1], X - p[0])):
            a = np.maximum(a, f * .8 * np.exp(-(v / .006) ** 2) * np.clip(1 - np.abs(u) / .085, 0, 1) ** 1.5)
png("NE_Semis.png", np.ones_like(r), np.clip(a, 0, 1))
# l'étoile
u, v = np.abs(X), np.abs(Y)
br = lambda l, w, lo: np.exp(-(w / (.030 * np.clip(1 - l / lo, .02, 1))) ** 2) * np.clip(1 - l / lo, 0, 1) ** .7
d1, d2 = np.abs(X + Y) / 2 ** .5, np.abs(X - Y) / 2 ** .5
a = np.maximum.reduce([br(v, u, .97), br(u, v, .80), .55 * br(d1, d2, .34), .55 * br(d2, d1, .34)])
a = 1 - (1 - a) * (1 - np.exp(-(r / .115) ** 2)) * (1 - .34 * np.clip(1 - r / .62, 0, 1) ** 2.4)
png("NE_Etoile.png", np.ones_like(r), np.clip(a, 0, 1) * (1 - lisse(r, .90, .985)))
# le faisceau : u = la longueur (de gauche à droite), v = la largeur ; doux en travers, il se perd au bout
uu, vv = (X + 1) / 2, np.abs(Y)
png("NE_Faisceau.png", np.ones_like(r), np.clip(1 - vv, 0, 1) ** 1.6 * (1 - lisse(uu, .25, 1)) * .95, False)
