# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff WINGBEAT : l'image de l'éclat du tir, dessinée par le calcul, en gris (le code la teinte en orange et en crème).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I -B textures.py
SW_Ailes.png  512 x 512, planche 2 x 2, lue une fois (OneShot) : deux ailes de lumière qui s'ouvrent d'un coup, puis s'effrangent. Les nervures et le contour
              sont ceux du couteau WINGBEAT (formes_monarch.champ_aile), comme sur l'arme.
"""
import os, struct, sys, zlib
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\Users\User\Documents\SixShots\blender\couteaux\monarch")
import formes_monarch as K


def png(nom, gris, alpha):
    h, w = gris.shape
    im = np.zeros((h, w, 4), np.uint8)
    im[..., :3] = np.clip(np.round(gris * 255), 0, 255).astype(np.uint8)[..., None]
    im[..., 3] = np.clip(np.round(alpha * 255), 0, 255).astype(np.uint8)
    brut = b"".join(b"\0" + im[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(os.path.join(ICI, nom), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print(nom, w, "x", h, "opacité max %.2f" % (im[..., 3].max() / 255))


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def flou(a, r):
    """flou gaussien (rayon en pixels), bords à zéro"""
    n = a.shape[0]
    f = np.fft.rfftfreq(n * 2), np.fft.fftfreq(n * 2)
    g = np.exp(-2 * (np.pi * r) ** 2 * (f[0][None] ** 2 + f[1][:, None] ** 2))
    q = np.zeros((n * 2, n * 2))
    q[:n, :n] = a
    return np.clip(np.fft.irfft2(np.fft.rfft2(q) * g, (n * 2, n * 2))[:n, :n], 0, 1)


_alea = np.random.default_rng(5).random((512, 512))


def image(ouv, usure, n=256, s=2):
    """ouv : 0..1 (ailes à demi relevées -> grandes ouvertes) ; usure : 0..1 (elle s'effrange par le bord)"""
    m = n * s
    g = (np.arange(m) + .5) / m * 2 - 1
    X, Y = np.meshgrid(g, -g)
    X = np.abs(X)                                              # deux ailes en miroir
    larg = 0.40 + 0.60 * ouv                                   # de chant -> à plat
    a = np.radians(24 - 4 * ouv)                               # le haut de l'aile part vers le dehors
    x, y = X / larg - 0.015, Y + 0.02
    u, v = x * np.sin(a) + y * np.cos(a), x * np.cos(a) - y * np.sin(a)
    Yk, Wk = -0.30 + u * 0.98, -0.050 + v * 0.60               # le grand lobe en haut, le petit en bas, la charnière contre le corps
    F, d, _ = K.champs(Yk, Wk)
    hors = (Yk < -1.12) | (Yk > 0.54) | (Wk < -0.11) | (Wk > 0.45)
    F, d = np.where(hors, -0.2, F), np.where(hors, -0.2, d)
    r = np.hypot(X, Y)
    grain = flou(_alea, 9 * s / 2)
    grain = np.clip((grain - grain.mean()) / grain.std() * 0.25 + 0.5, 0, 1)
    garde = lisse(1.15 - 0.8 * r - usure * (0.45 + 0.85 * grain), 0.0, 0.16)
    cell = lisse(F, -0.004, 0.022) * garde
    bord = (d > 0) * garde
    forme = np.clip(cell + 0.38 * bord, 0, 1)
    halo = flou(cell, 15 * s / 2)
    coeur = np.exp(-((X / 0.21) ** 2 + (Y / 0.36) ** 2))
    alpha = 1 - (1 - forme * (1 - 0.25 * usure)) * (1 - 0.62 * halo) * (1 - 1.0 * coeur * (1 - 0.8 * usure))
    alpha *= lisse(1 - np.maximum(X, np.abs(Y)), 0.0, 0.07)
    gris = np.clip(0.70 + 0.30 * cell + 0.4 * coeur, 0, 1)
    red = lambda q: q.reshape(n, s, n, s).mean((1, 3))
    return red(gris), red(alpha)


L = [image(0.0, 0.0), image(0.75, 0.0), image(1.0, 0.35), image(1.0, 0.75)]
G = np.block([[L[0][0], L[1][0]], [L[2][0], L[3][0]]])
A = np.block([[L[0][1], L[1][1]], [L[2][1], L[3][1]]])
png("SW_Ailes.png", G, A)
if "--voir" in sys.argv:
    fond = 0.22
    import tempfile
    v = fond * (1 - A) + G * A
    png(os.path.join(sys.argv[sys.argv.index("--voir") + 1], "voir_ailes.png"), v, np.ones_like(v))
