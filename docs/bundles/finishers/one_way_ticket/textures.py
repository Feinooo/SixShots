# -*- coding: utf-8 -*-
"""
Le souffle du train invisible : une traînée d'air, en blanc (le code la teinte). La vapeur, elle, est celle du couteau (LT_Bouffee, déjà en ligne).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I textures.py
OW_Visage.png : le visage gravé. OW_Souffle.png, 256 x 256, debout (le haut de l'image suit la vitesse : ParticleOrientation.VelocityParallel).
"""
import os
import struct
import zlib
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
N, S = 256, 2
g = (np.arange(N * S) + .5) / (N * S) * 2 - 1
X, Y = np.meshgrid(g, -g)
A = np.zeros_like(X)
rng = np.random.default_rng(3)
for i, (x, e, y0, y1, k) in enumerate(((0, .060, -.93, .86, 1), (-.15, .030, -.70, .60, .62), (.14, .034, -.52, .78, .70), (.25, .018, -.30, .40, .42), (-.27, .016, -.15, .55, .36))):
    t = np.clip((Y - y0) / (y1 - y0), 0, 1)
    v = t ** 1.3 * np.clip((1 - t) / .10, 0, 1) ** .7           # une tête franche, une longue queue
    q = (X - x - .012 * np.sin(Y * 4 + i)) / (e * (.35 + .65 * t))
    A = np.maximum(A, k * v * np.exp(-q * q))
A = A.reshape(N, S, N, S).mean((1, 3))
A[:2] = A[-2:] = 0
A[:, :2] = A[:, -2:] = 0


def png(nom, A):
    im = np.zeros((N, N, 4), np.uint8)
    im[..., :3] = 255
    im[..., 3] = np.clip(np.round(A * 255), 0, 255)
    bloc = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(os.path.join(D, nom), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(b"".join(b"\0" + im[y].tobytes() for y in range(N)), 9)) + bloc(b"IEND", b""))
    print(nom, "%.3f" % A.mean())


png("OW_Souffle.png", A)

# OW_Visage.png : un visage gravé, un peu surpris (des yeux ronds, les sourcils levés, une petite bouche en O), au trait ; le code le teinte à l'encre
F = np.zeros_like(X)
net = N * S / 2
plein = lambda d: np.clip(.5 - d * net, 0, 1)
trait = lambda d, e: np.clip(.5 - (np.abs(d) - e / 2) * net, 0, 1)


def encre(a):
    global F
    F = np.maximum(F, a)


def ell(x, y, a, b):
    k0, k1 = np.hypot((X - x) / a, (Y - y) / b), np.hypot((X - x) / a ** 2, (Y - y) / b ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-3)


for s in (-1, 1):
    oeil = ell(s * .36, .12, .165, .235)
    encre(trait(oeil, .050))
    encre(plein(ell(s * .36 + .01, .10, .085, .125)) * (1 - plein(ell(s * .36 - .025, .155, .030, .040))))
    arc = np.hypot(X - s * .36, (Y + .02) * .92) - .50          # le sourcil, haut levé, plus gras au milieu
    th = np.arctan2(Y + .02, X - s * .36)
    encre(trait(arc, .085 * np.clip(1 - ((th - np.pi / 2 + s * .10) / .62) ** 2, 0, 1) + 1e-3) * (np.abs(th - np.pi / 2 + s * .10) < .6))
    for j in range(5):                                          # la joue : cinq tailles fines
        y = -.26 - .065 * j
        lg = .15 - .018 * abs(j - 2)
        encre(trait(Y - y - .10 * (X - s * .60) * s, .022) * (np.abs(X - s * .62) < lg) * .75)
encre(trait(np.hypot((X - .02) * 1.5, Y + .17) - .085, .034) * (Y < -.17))         # le nez : un petit arc
b = ell(0, -.52, .115, .150)
encre(plein(b) * (1 - .0 * X))
F = F * (1 - .85 * plein(ell(0, -.60, .060, .040)))             # la langue, un rien plus claire
png("OW_Visage.png", F.reshape(N, S, N, S).mean((1, 3)))
