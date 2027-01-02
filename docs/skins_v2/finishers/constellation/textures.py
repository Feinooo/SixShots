# -*- coding: utf-8 -*-
"""
Les images de CONSTELLATION et NEW PLANET, par le calcul, blanches ou grises (le code les teinte). 256 x 256, fond transparent.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I -B textures.py
CO_Nuit.png        un coin de nuit : une tache ronde au bord perdu
CO_Semis.png       ses étoiles, de trois tailles, rangées en deux bras de spirale (la galaxie de l'arme)
CO_Nebuleuse.png   la nébuleuse : deux bras de fumée autour d'un noyau, coupés de poussière
CO_Ombre.png       l'ombre de nuit le long d'un trait de la constellation (douce en travers et aux deux bouts)
CO_Trainee.png     la queue de l'étoile filante (douce en travers, pleine en long)
CO_Eclat.png       l'éclat d'une étoile : un coeur, quatre branches
CO_Lueur.png       une lueur ronde
"""
import os
import struct
import zlib
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
N, S = 256, 3


def png(nom, gris, alpha):
    q = lambda M: M.reshape(N, S, N, S).mean((1, 3))
    alpha = np.clip(alpha, 0, 1)
    a = q(alpha)
    g = np.where(a > .002, q(gris * alpha) / np.maximum(a, 1e-4), 1)
    im = np.zeros((N, N, 4), np.uint8)
    im[..., :3] = np.clip(np.round(g * 255), 0, 255).astype(np.uint8)[..., None]
    im[..., 3] = np.clip(np.round(a * 255), 0, 255).astype(np.uint8)
    im[[0, -1], :, 3] = 0
    if nom != "CO_Trainee.png":
        im[:, [0, -1], 3] = 0
    brut = b"".join(b"\0" + im[y].tobytes() for y in range(N))
    bloc = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(os.path.join(D, nom), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("  ", nom, "opacité moyenne %.2f, max %.2f" % (a.mean(), a.max()))


lisse = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
g = (np.arange(N * S) + .5) / (N * S) * 2 - 1
X, Y = np.meshgrid(g, -g)
r, th = np.hypot(X, Y), np.arctan2(Y, X)
un = np.ones_like(r)
rng = np.random.default_rng(23)


def nuage(f, graine, octaves=4):
    """un bruit doux (valeurs tirées sur une grille, lissées), de 0 à 1"""
    q = np.random.default_rng(graine)
    v, k, tot = np.zeros_like(r), 1.0, 0
    for o in range(octaves):
        n = int(f * 2 ** o) + 2
        G = q.uniform(size=(n + 1, n + 1))
        x, y = (X + 1) / 2 * (n - 1), (Y + 1) / 2 * (n - 1)
        i, j = x.astype(int), y.astype(int)
        u, w = lisse(x - i, 0, 1), lisse(y - j, 0, 1)
        v += k * ((G[j, i] * (1 - u) + G[j, i + 1] * u) * (1 - w) + (G[j + 1, i] * (1 - u) + G[j + 1, i + 1] * u) * w)
        tot += k
        k *= .5
    return v / tot


# la nuit : un trou dans le jour, pleine presque jusqu'au bord ; le bord est fait de petits nuages
bord = .82 + .20 * (nuage(4, 11, 3) - .5) * 2 + .04 * np.sin(3 * th + .6)
png("CO_Nuit.png", un, (1 - lisse(r, bord - .07, bord + .07)) * (1 - lisse(r, .90, .985)))

# les deux bras : phase de la spirale logarithmique
phase = 2 * th + 5.2 * np.log(r + .10)
bras = .5 + .5 * np.cos(phase)
n1, n2 = nuage(5, 2), nuage(9, 7)
neb = bras ** 1.5 * (.45 + .9 * n1) * lisse(r, .05, .22) * (1 - lisse(r, .58, .88))
poussiere = np.exp(-((np.mod(phase - 1.15 + np.pi, 2 * np.pi) - np.pi) / .42) ** 2) * lisse(n2, .38, .62)
neb = neb * (1 - .85 * poussiere) + .95 * np.exp(-(r / .13) ** 2)
png("CO_Nebuleuse.png", un, np.clip(neb, 0, 1) ** 1.15)

# le semis : trois tailles ; les grosses sont loin les unes des autres, les petites suivent les bras
a, P = np.zeros_like(r), []
for taille, combien, ecart in ((.030, 7, .34), (.0165, 20, .15), (.0095, 64, .055)):
    k = 0
    while k < combien:
        p = rng.uniform(-.84, .84, 2)
        d = np.hypot(*p)
        ph = 2 * np.arctan2(p[1], p[0]) + 5.2 * np.log(d + .10)
        if d > .80 or d < .10 or any(np.hypot(*(p - q)) < ecart for q in P) or (taille < .02 and rng.uniform() > .25 + .75 * (.5 + .5 * np.cos(ph))):
            continue
        P.append(p)
        k += 1
        x, y = X - p[0], Y - p[1]
        f = (1 if taille > .01 else .8) * (1 - .55 * lisse(d, .5, .82))
        a = np.maximum(a, f * np.exp(-(np.hypot(x, y) / taille) ** 2))
        if taille > .02:
            for u, v in ((x, y), (y, x)):
                a = np.maximum(a, f * .85 * np.exp(-(v / .0065) ** 2) * np.clip(1 - np.abs(u) / .10, 0, 1) ** 1.5)
png("CO_Semis.png", un, a)

# l'ombre le long d'un trait : u (gauche-droite) = la longueur, v = la largeur
png("CO_Ombre.png", un, (1 - lisse(np.abs(Y), .05, .95)) * (1 - lisse(np.abs(X), .80, .99)))

# la queue de l'étoile filante : pleine du côté de la tête, un fil au bout (les trois morceaux se suivent sans couture)
png("CO_Trainee.png", un, np.exp(-(Y / .30) ** 2) * (1 - lisse(np.abs(Y), .75, .98)))

# l'éclat
u, v = np.abs(X), np.abs(Y)
br = lambda l, w, lo: np.exp(-(w / (.034 * np.clip(1 - l / lo, .02, 1))) ** 2) * np.clip(1 - l / lo, 0, 1) ** .7
d1, d2 = np.abs(X + Y) / 2 ** .5, np.abs(X - Y) / 2 ** .5
a = np.maximum.reduce([br(v, u, .96), br(u, v, .96), .50 * br(d1, d2, .40), .50 * br(d2, d1, .40)])
png("CO_Eclat.png", un, (1 - (1 - a) * (1 - np.exp(-(r / .12) ** 2)) * (1 - .36 * np.clip(1 - r / .62, 0, 1) ** 2.4)) * (1 - lisse(r, .90, .985)))
png("CO_Lueur.png", un, np.clip(1 - r / .98, 0, 1) ** 2.2)
