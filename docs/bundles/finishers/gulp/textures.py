# -*- coding: utf-8 -*-
"""
SIX SHOTS, finisher GULP : l'eau et les petites images, dessinées par le calcul, en blanc et gris (le code les teinte).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I textures.py
SB_Eau.png     512 : la surface d'un rond d'eau vue de dessus, plate et nette : fond plus profond au milieu, bord clair, deux reflets courbes.
SB_Cercle.png  256 : un cercle fin qui court sur l'eau.      SB_Goutte.png 256 : une goutte, la pointe en haut.
SB_Bulle.png   256 : une bulle, deux reflets.                SB_Clac.png   256 : six traits courts en étoile, le « clac » de dessin animé.
"""
import os
import struct
import zlib
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
S = 3


def png(nom, gris, alpha):
    N = len(gris) // S
    q = lambda M: M.reshape(N, S, N, S).mean((1, 3))
    A = q(alpha)
    G = np.where(A > .002, q(gris * alpha) / np.maximum(A, 1e-4), 1.0)
    im = np.zeros((N, N, 4), np.uint8)
    im[..., :3] = np.clip(np.round(G * 255), 0, 255).astype(np.uint8)[..., None]
    im[..., 3] = np.clip(np.round(A * 255), 0, 255).astype(np.uint8)
    brut = b"".join(b"\0" + im[y].tobytes() for y in range(N))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    assert im[0, :, 3].max() == im[-1, :, 3].max() == im[:, 0, 3].max() == im[:, -1, 3].max() == 0, "l'image touche son bord"
    with open(os.path.join(D, nom), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("  ", nom, N, "opacité moyenne %.2f" % A.mean())


def grille(N):
    g = (np.arange(N * S) + .5) / (N * S) * 2 - 1
    X, Y = np.meshgrid(g, -g)
    return X, Y, np.hypot(X, Y), np.arctan2(Y, X)


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bande(x, c, l, f):
    return 1 - lisse(np.abs(x - c), l, l + f)


# --- le rond d'eau : le bord ondule à peine, comme dessiné à la main
X, Y, R, A = grille(512)
bord = .955 + .012 * np.sin(5 * A + .6) + .008 * np.sin(8 * A + 2)
r = R / bord
g = .60 + .16 * lisse(r, .15, .90)                               # plus profond au milieu
g = np.maximum(g, .86 * bande(r, .86, .020, .020))               # une ride claire, juste avant le bord
g = np.maximum(g, 1.0 * lisse(r, .905, .925))                    # le bord
for c, l, a0, da in ((.66, .030, 2.25, .62), (.50, .018, 2.05, .34), (.68, .020, -.85, .36)):        # les reflets, effilés aux bouts
    k = np.clip(1 - np.abs((A - a0 + np.pi) % (2 * np.pi) - np.pi) / da, 0, 1) ** .5
    g = np.maximum(g, .98 * (1 - lisse(np.abs(r - c), l * k, l * k + .012)) * (k > 0))
al = (1 - lisse(r, .985, 1.0)) * (.80 + .20 * lisse(r, .80, .92))
png("SB_Eau.png", g, al)
# --- le cercle
X, Y, R, A = grille(256)
l = .030 * (1 + .45 * np.sin(A * 2 + .8) + .25 * np.sin(A * 5))
png("SB_Cercle.png", np.ones_like(R), 1 - lisse(np.abs(R - .90), l, l + .022))
# --- la goutte : ronde en bas, la pointe en haut
yy = np.clip((Y + .78) / 1.62, 0, 1)
w = .47 * np.sqrt(np.clip(1 - ((Y + .31) / .47) ** 2, 0, 1)) * (Y < -.08) + (Y >= -.08) * .415 * np.clip(1 - (Y + .08) / .92, 0, 1) ** 1.25
d = w - np.abs(X)
al = lisse(d, 0, .03) * (Y > -.80)
g = .82 - .16 * lisse(np.hypot(X - .10, Y + .42), .42, .10) + .18 * (1 - lisse(d, .05, .10))
g = np.maximum(g, 1.0 * (1 - lisse(np.hypot((X + .17) / .62, (Y + .22)), .10, .14)))
png("SB_Goutte.png", np.clip(g, 0, 1), al)
# --- la bulle
al = np.maximum(bande(R, .86, .035, .03), .22 * (R < .88) + .25 * lisse(R, .45, .86) * (R < .88))
k = np.clip(1 - np.abs((A - 2.3 + np.pi) % (2 * np.pi) - np.pi) / .50, 0, 1) ** .5
al = np.maximum(al, .95 * (1 - lisse(np.abs(R - .62), .075 * k, .075 * k + .02)) * (k > 0))
al = np.maximum(al, .8 * (1 - lisse(np.hypot(X - .40, Y + .42), .07, .10)))
png("SB_Bulle.png", np.ones_like(R), al)
# --- le clac : six traits courts, gros au dehors, effilés vers le dedans
al = np.zeros_like(R)
for i in range(6):
    a = np.radians(90 + 60 * i + (8 if i % 2 else -6))
    u, v = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a)
    L0, L1 = .56, (.94 if i % 2 == 0 else .84)
    k = np.clip((u - L0) / (L1 - L0), 0, 1)
    al = np.maximum(al, (1 - lisse(np.abs(v), .012 + .050 * k, .030 + .050 * k)) * (u > L0) * (1 - lisse(u, L1, L1 + .02)))
png("SB_Clac.png", np.ones_like(R), al)
