# -*- coding: utf-8 -*-
"""
SIX SHOTS : la vapeur des finishers du LAST TRAIN, dessinée par le calcul, en gris (le code la teinte).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I textures.py
LT_Bouffee.png  256 x 256 : une bouffée ronde et douce, éclairée du dessus (le code la fait à peine tourner : son ombre reste dessous).
LT_Rond.png     256 x 256 : un rond de vapeur, de la même pâte.
(2026-12-31, après l'essai en jeu : plus blanches, plus fondues, bord plus doux ; avant, des plis nets et un gris à 0,66 faisaient « caillou ».)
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


def boules(B, fondu=4.5, bord=(.03, .80), sombre=.80):
    """des boules qui fondent l'une dans l'autre : hauteur, ombre légère, bord perdu"""
    H = np.zeros_like(X)
    for x, y, r in B:
        d = np.clip(1 - ((X - x) ** 2 + (Y - y) ** 2) / r ** 2, 0, 1)
        d = d * d * (3 - 2 * d)                             # (le pied de chaque boule s'étale : aucun pli)
        H = np.log(np.exp(fondu * H) + np.exp(fondu * d * r / .45) - 1) / fondu
    e = 2 / (N * S)
    gy, gx = np.gradient(H * .34, e)
    n = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1)
    lum = np.clip((.22 * gx + .62 * gy + .62) * n, 0, 1)    # la lumière vient d'en haut, un peu de gauche
    a = lisse(H, *bord)
    gris = sombre + (1 - sombre) * lisse(lum, .10, .80)
    q = lambda M: M.reshape(N, S, N, S).mean((1, 3))
    A = q(a)
    return np.where(A > .002, q(gris * a) / np.maximum(A, 1e-4), .92), A


rng = np.random.default_rng(5)
B = [(0, -.02, .66)]
for i in range(7):
    t = 2 * np.pi * (i + .2 * rng.uniform(-1, 1)) / 7 + .35
    r = rng.uniform(.36, .46)
    B.append((.46 * np.cos(t), .44 * np.sin(t) - .01, r))
png("LT_Bouffee.png", *boules(B))
B = []
for i in range(48):
    t = 2 * np.pi * i / 48 + .2
    k = .70 + .012 * np.sin(4 * t)
    B.append((k * np.cos(t), k * np.sin(t), .222 + .030 * np.cos(11 * t) + .016 * np.cos(5 * t + 1)))
png("LT_Rond.png", *boules(B, 3.2, (.05, .85)))
