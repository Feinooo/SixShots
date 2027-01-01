# -*- coding: utf-8 -*-
"""
SIX SHOTS : l'image du finisher METAMORPHOSIS (Sheriff WINGBEAT), dessinée par le calcul, en gris (le code la teinte en jade).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I textures.py
SW_Eclat.png  512 x 512, planche 4 x 4 : un éclat d'émail cloisonné qui fait un tour sur lui-même (16 images, bouclable) : tranche claire,
              face sombre au milieu, un coin de fil d'or, un éclair quand la face passe devant la lumière.
(les écailles d'aile de la fin sont celles du couteau jumeau, MN_Ecaille.png, déjà en ligne : rien de plus à charger)
"""
import os
import struct
import zlib
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))


def png(nom, gris, alpha):
    h, w = gris.shape
    im = np.zeros((h, w, 4), np.uint8)
    im[..., :3] = np.clip(np.round(gris * 255), 0, 255).astype(np.uint8)[..., None]
    im[..., 3] = np.clip(np.round(alpha * 255), 0, 255).astype(np.uint8)
    brut = b"".join(b"\0" + im[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(os.path.join(D, nom), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("  ", nom, w, "x", h, "opacité max %.2f" % (im[..., 3].max() / 255))


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def eclat():
    N, S = 128, 4
    n = N * S
    g = (np.arange(n) + .5) / n * 2 - 1
    X, Y = np.meshgrid(g, -g)                       # Y vers le haut, -1..1
    PG, PA = np.ones((N * 4, N * 4)), np.zeros((N * 4, N * 4))
    # cinq côtés cassés : aucun pareil
    a = np.radians([12, 78, 150, 212, 296])
    r = np.array([.92, .66, .88, .60, .84])
    P = np.stack([r * np.cos(a), r * np.sin(a)], 1)
    for i in range(16):
        t = 2 * np.pi * i / 16
        p = .55
        x, y = X * np.cos(p) + Y * np.sin(p), -X * np.sin(p) + Y * np.cos(p)
        c = np.cos(t)
        ec = np.sign(c or 1) * max(abs(c), .16)      # (un morceau épais : jamais une ligne)
        u, v = x / ec / .92, y / .92
        bord = np.full(u.shape, 9.0)
        for k in range(5):
            A, B = P[k], P[(k + 1) % 5]
            d = (B - A) / np.hypot(*(B - A))
            bord = np.minimum(bord, d[0] * (v - A[1]) - d[1] * (u - A[0]))
        al = lisse(bord, 0.0, .05)
        face = abs(c)
        gris = .62 + .30 * lisse(bord, .16, .03)                        # la tranche cassée est claire
        fil = np.abs(u * .5 + v * .87 - .12)
        gris = np.where(fil < .055, 1.0, np.where(fil < .11, .34, gris))    # le fil d'or et son sillon
        gris = gris * (.70 + .30 * face) + .34 * lisse(np.cos(t - .55), .86, 1.0) * lisse(bord, .02, .12)
        def reduire(m):
            return m.reshape(N, S, N, S).mean((1, 3))
        A_ = reduire(al)
        G_ = reduire(np.clip(gris, 0, 1) * al) / np.maximum(A_, 1e-6)
        l, q = divmod(i, 4)
        PG[l * N:(l + 1) * N, q * N:(q + 1) * N] = np.where(A_ > .002, G_, .8)
        PA[l * N:(l + 1) * N, q * N:(q + 1) * N] = A_
    png("SW_Eclat.png", PG, PA)


eclat()
