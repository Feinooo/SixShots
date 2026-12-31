# -*- coding: utf-8 -*-
"""
SIX SHOTS : les deux images du finisher BUTTERFLY EFFECT (couteau WINGBEAT), dessinées par le calcul, en gris (le code les teinte).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I textures.py
MN_Ecaille.png  512 x 512, planche 4 x 4 : une écaille d'aile de papillon qui fait un tour sur elle-même (16 images, bouclable).
MN_Souffle.png  256 x 256 : l'air d'un croissant. Symétrique dans les deux sens ET par échange u <-> v : quelle que soit la façon dont
                Roblox pose l'image sur un Beam, c'est la même.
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


def ecaille():
    N, S = 128, 4
    n = N * S
    g = (np.arange(n) + .5) / n * 2 - 1
    X, Y = np.meshgrid(g, -g)                       # Y vers le haut, -1..1
    planche_g, planche_a = np.ones((N * 4, N * 4)), np.zeros((N * 4, N * 4))
    for i in range(16):
        a = 2 * np.pi * i / 16
        # l'écaille tourne autour d'un axe un peu penché ; sa largeur suit le cosinus (jamais tout à fait nulle)
        p = .38
        x, y = X * np.cos(p) + Y * np.sin(p), -X * np.sin(p) + Y * np.cos(p)
        c = np.cos(a)
        ec = np.sign(c or 1) * max(abs(c), .10)
        u, v = x / ec / .60, y / .80                 # repère de l'écaille
        # forme : éventail arrondi, pied étroit en bas, trois lobes en haut
        larg = np.where(v < .25, .26 + .74 * lisse(v, -1.0, .25) ** .8, 1.0)
        haut = .82 + .13 * np.cos(u * np.pi * 3)
        bord = np.minimum(larg - np.abs(u), np.minimum((haut - v) * 1.2, (v + .97) * 1.6))
        ronde = (np.maximum(np.abs(u) - .55, 0) / .52) ** 2 + (np.maximum(v - .38, 0) / .58) ** 2
        bord = np.minimum(bord, (1 - ronde) * .5)
        al = lisse(bord, 0.0, .05)
        # nervures fines dans la longueur, liseré clair, et un éclat quand elle fait face
        nerv = .5 + .5 * np.cos(u * np.pi * 7)
        face = abs(c)
        g_ = .86 + .12 * nerv + .12 * lisse(bord, .16, .02) + .06 * v
        g_ *= (.90 if c < 0 else .98) * (.84 + .16 * face)
        g_ += .42 * np.exp(-((a - .5) / .42) ** 2) * (.5 + .5 * lisse(v, -.6, .8))
        g_ = np.clip(g_, 0, 1)
        A = al.reshape(N, S, N, S).mean((1, 3))
        G = (g_ * al).reshape(N, S, N, S).mean((1, 3)) / np.maximum(A, 1e-4)
        l, k = divmod(i, 4)
        planche_a[l * N:(l + 1) * N, k * N:(k + 1) * N] = A
        planche_g[l * N:(l + 1) * N, k * N:(k + 1) * N] = np.where(A > .002, G, .8)
    png("MN_Ecaille.png", planche_g, planche_a)


def souffle():
    n = 256
    g = np.abs((np.arange(n) + .5) / n * 2 - 1)
    U, V = np.meshgrid(g, g)
    # losange arrondi, plein, au bord presque net : étiré et courbé par le Beam, il donne un croissant d'air aux pointes effilées
    # (essayé : un liseré et des filets concentriques, ça se lisait comme un oeil ; des bords très fondus, on ne voyait rien passer)
    r = (U ** 1.35 + V ** 1.35) ** (1 / 1.35)
    a = (1 - lisse(r, .55, .97)) * (.82 + .18 * lisse(r, .15, .65))
    gris = .90 + .10 * lisse(r, .2, .8)
    assert np.allclose(a, a.T) and np.allclose(a, a[::-1]) and np.allclose(a, a[:, ::-1])
    assert a[0].max() == 0 and a[:, 0].max() == 0
    png("MN_Souffle.png", gris, a)


ecaille()
souffle()
