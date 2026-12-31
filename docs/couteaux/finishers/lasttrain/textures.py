# -*- coding: utf-8 -*-
"""
SIX SHOTS : la vapeur des finishers du LAST TRAIN, dessinée par le calcul, en gris (le code la teinte).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I textures.py
LT_Bouffee.png  256 x 256 : une bouffée ronde et joufflue, éclairée du dessus (le code la fait à peine tourner : son ombre reste dessous).
LT_Rond.png     256 x 256 : un rond de vapeur, joufflu lui aussi.
Aucune planche animée : un téléphone léger peut les désactiver (doc officielle), et une image fixe qui grossit suffit.
"""
import os
import struct
import zlib
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
N, S = 256, 3


def png(nom, gris, alpha):
    im = np.zeros((N, N, 4), np.uint8)
    im[..., :3] = np.clip(np.round(gris * 255), 0, 255).astype(np.uint8)[..., None]
    im[..., 3] = np.clip(np.round(alpha * 255), 0, 255).astype(np.uint8)
    brut = b"".join(b"\0" + im[y].tobytes() for y in range(N))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    assert im[0, :, 3].max() == im[-1, :, 3].max() == im[:, 0, 3].max() == im[:, -1, 3].max() == 0, "l'image touche son bord"
    with open(os.path.join(D, nom), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("  ", nom, N, "x", N, "opacité moyenne %.2f, gris de %.2f à %.2f" % (alpha.mean(), gris[alpha > .5].min(), gris[alpha > .5].max()))


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


g = (np.arange(N * S) + .5) / (N * S) * 2 - 1
X, Y = np.meshgrid(g, -g)


def boules(B):
    """des boules qui fondent l'une dans l'autre : hauteur, ombre, bord"""
    H = np.zeros_like(X)
    for x, y, r in B:
        d = 1 - ((X - x) ** 2 + (Y - y) ** 2) / r ** 2
        H = np.log(np.exp(9 * H) + np.exp(9 * np.sqrt(np.clip(d, 0, 1)) * r / .45) - 1) / 9
    h = H * .45
    e = 2 / (N * S)
    gy, gx = np.gradient(h, e)
    n = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    lum = np.clip((.30 * gx + .80 * gy + .52) * n, 0, 1)   # la lumière vient d'en haut, un peu de gauche
    a = lisse(H, .10, .62)
    gris = .66 + .34 * lisse(lum, .05, .95)
    q = lambda M: M.reshape(N, S, N, S).mean((1, 3))
    A = q(a)
    return np.where(A > .002, q(gris * a) / np.maximum(A, 1e-4), .85), A


rng = np.random.default_rng(5)
B = [(0, -.02, .52)]
for i in range(8):
    t = 2 * np.pi * (i + .15 * rng.uniform(-1, 1)) / 8 + .3
    r = rng.uniform(.27, .36)
    B.append((.50 * np.cos(t), .50 * np.sin(t) - .01, r))
png("LT_Bouffee.png", *boules(B))
B = []
for i in range(26):
    t = 2 * np.pi * i / 26 + .2
    B.append(((.68 + .015 * np.sin(4 * t)) * np.cos(t), (.68 + .015 * np.sin(4 * t)) * np.sin(t), .205 + .045 * np.cos(i * np.pi * 2 / 2.89)))
png("LT_Rond.png", *boules(B))
