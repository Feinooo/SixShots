# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau WINGBEAT (identifiants « Monarch ») : LA PEINTURE. Écrit les 5 cartes 2048 de l'atlas (numpy + OpenImageIO).
Lancer seul : "...\\5.3\\python\\bin\\python.exe" -I -B peindre_monarch.py       (ou par build_monarch.py)

Pas de cuisson : l'atlas est fait de rectangles, chacun est un PLAN du couteau (l'aile vue de côté, la lame vue de côté...).
On calcule la matière de chaque texel d'après sa place sur le couteau. build_monarch.py donne aux faces les UV du même plan.
Relief : une hauteur en studs, dont la carte de normales (OpenGL, Y+) est la pente. Les gros volumes (cellules creusées,
chanfreins, biseaux) sont dans le modèle ; la carte ne porte que ce que le modèle n'a pas.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_monarch as Fo
from formes_monarch import doux

RES = 2048
# ------------------------------------------------------------------ ATLAS : nom -> (x, y, densité, a0, a1, b0, b1, tourné)
# x, y = coin bas gauche en px ; (a, b) = coordonnées du plan ; tourné : a va vers le haut de l'image, b vers la droite.
DA, DJ, DL = 990, 760, 1000
ILES = {
    "aileA": (2, 2, DA, -1.110, 0.525, -0.100, 0.432, False),        # a = y, b = w
    "aileB": (2, 534, DA, -1.110, 0.525, -0.100, 0.432, False),
    "jadeA": (2, 1068, DJ, -1.110, 0.525, -0.100, 0.432, False),
    "jadeB": (2, 1478, DJ, -1.110, 0.525, -0.100, 0.432, False),
    "lame": (1626, 2, DL, -2.330, -0.870, -0.205, 0.165, True),      # a = y (vertical), b = z (horizontal)
    "fondA": (2, 1890, 800, -0.540, 0.480, -0.078, 0.078, False),    # le fond du canal de A : a = y, b = x
    "fondB": (830, 1890, 800, -0.200, 0.500, -0.078, 0.078, False),
    "tete": (1626, 1470, 1500, -0.056, 0.056, -0.056, 0.056, False),  # dessus des vis (repère du centre de la vis)
    "or": (1800, 1470, 600, 0, 0.3, 0, 0.28, False),
    "acier": (1626, 1645, 600, 0, 0.6, 0, 0.28, False),
    "noir": (1626, 1820, 600, 0, 0.3, 0, 0.3, False),
    "jade": (1810, 1820, 600, 0, 0.35, 0, 0.35, False),
}


def taille(nom):
    x, y, d, a0, a1, b0, b1, t = ILES[nom]
    w, h = int(round((a1 - a0) * d)), int(round((b1 - b0) * d))
    return (h, w) if t else (w, h)


def uv(nom, a, b):
    """coordonnées du plan -> UV (0..1)"""
    x, y, d, a0, a1, b0, b1, t = ILES[nom]
    u, v = (a - a0) * d, (b - b0) * d
    if t:
        u, v = v, u
    return ((x + u) / RES, (y + v) / RES)


def plan(nom):
    """(A, B) : les coordonnées du plan pour chaque texel (ligne 0 = bas)"""
    x, y, d, a0, a1, b0, b1, t = ILES[nom]
    w, h = taille(nom)
    U, V = np.meshgrid((np.arange(w) + 0.5) / d, (np.arange(h) + 0.5) / d)
    return (V + a0, U + b0) if t else (U + a0, V + b0)


# ------------------------------------------------------------------ outils
def rgb(*c):
    return np.array(c, np.float32) / 255


def mel(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


def flou(a, r):
    """flou par boîtes répétées, rayon r en px"""
    r = int(r)
    if r < 1:
        return a
    for ax in (0, 1):
        for _ in range(2):
            p = np.concatenate([np.repeat(np.take(a, [0], ax), r, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax)
            c = np.cumsum(p, ax, dtype=np.float64)
            c = np.concatenate([np.zeros_like(np.take(c, [0], ax)), c], ax)
            n = a.shape[ax]
            a = ((np.take(c, np.arange(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, np.arange(0, n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


_G = {}


def bruit(X, Y, g=0):
    """bruit de valeur lisse, une case = une unité, 0..1"""
    if g not in _G:
        _G[g] = np.random.default_rng(500 + g).random((256, 256)).astype(np.float32)
    T = _G[g]
    i, j = np.floor(X).astype(np.int32), np.floor(Y).astype(np.int32)
    u, v = (X - i).astype(np.float32), (Y - j).astype(np.float32)
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    i0, i1, j0, j1 = i & 255, (i + 1) & 255, j & 255, (j + 1) & 255
    return (T[i0, j0] * (1 - u) + T[i1, j0] * u) * (1 - v) + (T[i0, j1] * (1 - u) + T[i1, j1] * u) * v


def fbm(X, Y, n=4, g=0):
    s, a, t = 0, 1.0, 0
    for k in range(n):
        s = s + a * bruit(X * 2 ** k + 7.1 * k, Y * 2 ** k + 3.7 * k, g + k)
        t += a
        a *= 0.5
    return s / t


def autour(nom, a, b, r):
    """la fenêtre (tranches) d'un petit rond : évite de calculer sur toute l'île"""
    x, y, d, a0, a1, b0, b1, t = ILES[nom]
    w, h = taille(nom)
    u, v, k = (a - a0) * d, (b - b0) * d, r * d + 2
    return slice(max(0, int(v - k)), min(h, int(v + k) + 1)), slice(max(0, int(u - k)), min(w, int(u + k) + 1))


class Couche:
    """couleur, métal, rugosité, hauteur (studs), émission d'un rectangle"""

    def __init__(s, forme):
        s.c = np.zeros(forme + (3,), np.float32)
        s.m, s.r, s.h, s.e = (np.zeros(forme, np.float32) for _ in range(4))

    def vue(s, z):
        """la même couche, réduite à une fenêtre (les tableaux sont partagés)"""
        v = object.__new__(Couche)
        v.c, v.m, v.r, v.h, v.e, v.sur = s.c[z], s.m[z], s.r[z], s.h[z], s.e[z], (s, z)
        return v

    def rendre(s):
        """remet une fenêtre dans sa couche"""
        g, z = s.sur
        g.c[z], g.m[z], g.r[z], g.h[z], g.e[z] = s.c, s.m, s.r, s.h, s.e

    def pose(s, t, c=None, m=None, r=None):
        """pose une matière là où t = 1"""
        t = np.clip(t, 0, 1)
        if c is not None:
            s.c = mel(s.c, c, t)
        if m is not None:
            s.m = s.m + (m - s.m) * t
        if r is not None:
            s.r = s.r + (r - s.r) * t
        return s


# ------------------------------------------------------------------ PALETTE (DA §1.3, ajustée sur image)
BORD, COEUR = rgb(222, 82, 2), rgb(235, 138, 14)
LAQUE = rgb(13, 12, 14)
BLANC = rgb(236, 232, 222)
JADE, JADE_C, JADE_F = rgb(42, 166, 124), rgb(118, 218, 176), rgb(18, 104, 80)
OR, OR_J = rgb(216, 166, 72), rgb(235, 184, 78)            # OR_J : l'or du jade, à moitié métal, sinon il s'éteint dans l'ombre du canal
PLAT, POLI = rgb(188, 194, 204), rgb(214, 219, 227)
PLAT_D, PLAT_F, GRAVE = rgb(130, 137, 148), rgb(150, 157, 168), rgb(60, 65, 76)    # le plat : du dos vers le fil ; la gravure


def ecailles(ray, ang, p=0.0125, q=0.0100):
    """les écailles d'une aile de papillon : des tuiles minuscules couchées vers le bord. 0..1, monte puis retombe net au bout"""
    a = ray / p
    l = np.maximum(np.round(ray / 0.05) * 0.05, 0.05)                                # largeur à peu près constante
    k = np.floor(a)
    b = ang * l / q + 0.5 * (k % 2)
    b = b - np.floor(b) - 0.5
    t = a + 0.9 * b * b
    return (t - np.floor(t)).astype(np.float32)


def aile(nom, graine):
    Y, W = plan(nom)
    F, d, de = Fo.champs(Y, W, nom[-1])
    px = 1 / ILES[nom][2]
    aa = 0.8 * px
    C = Couche(Y.shape)
    # --- laque noire
    n = fbm(Y * 9, W * 9, 4, graine)
    C.c[:] = LAQUE
    C.c *= (0.94 + 0.12 * n)[..., None]
    C.m[:] = 0.0
    C.r[:] = 0.43 + 0.05 * n
    # fin liseré clair sur l'arête du cadre et sur le bord des nervures (usure presque nulle)
    us = 0.35 + 0.65 * doux(fbm(Y * 14, W * 14, 3, graine + 9), 0.42, 0.62)
    C.pose(us * 0.55 * np.exp(-((d - 0.006) / 0.0035) ** 2), rgb(92, 86, 88), None, 0.38)
    C.pose(us * 0.50 * np.exp(-((F + 0.0030) / 0.0026) ** 2) * (d > 0.02), rgb(86, 70, 62), None, 0.38)
    # --- panneaux d'ambre : bord profond, coeur lumineux ; fines fibres qui partent de l'attache, comme une vraie aile
    p = doux(F, -aa + Fo.PENTE, aa + Fo.PENTE)
    lob = doux(Y, -0.40, -0.36)
    ang = np.where(lob > 0.5, np.arctan2(W - Fo._B1[1], Y - Fo._B1[0]), np.arctan2(W - Fo._B0[1], Y - Fo._B0[0]))
    ray = np.where(lob > 0.5, np.hypot(W - Fo._B1[1], Y - Fo._B1[0]), np.hypot(W - Fo._B0[1], Y - Fo._B0[0]))
    fib = 0.6 * bruit(ang * 46, ray * 5, graine + 3) + 0.4 * bruit(ang * 110, ray * 9, graine + 4)
    f = F - Fo.PENTE
    coeur = doux(f, 0.002, 0.044)
    c = mel(np.broadcast_to(BORD, C.c.shape), COEUR, coeur * (0.86 + 0.28 * (fib - 0.5)))
    c = mel(c, rgb(150, 44, 2), 0.55 * (1 - doux(f, 0.0, 0.007)))                    # ombre au pied de la paroi
    c = mel(c, rgb(188, 66, 8), 0.40 * doux(fib, 0.55, 0.85) * (1 - 0.5 * coeur))
    C.c = mel(C.c, c, p)
    C.r = C.r + (0.42 + 0.06 * fib - C.r) * p
    C.e = p * (0.22 + 0.78 * coeur) * (0.75 + 0.25 * fib)
    # relief : dôme de verre, nervures arrondies
    C.h = p * (0.0050 * doux(f, -0.004, 0.045) + 0.0003 * fib)
    C.h += (1 - p) * 0.0022 * doux(-F, -0.002, 0.012)
    # micro-écailles : on ne les voit que de très près, elles font vivre la laque
    ec = ecailles(ray, ang)
    noir = (1 - p) * doux(d, 0.004, 0.010) * doux(-F, 0.004, 0.010) * doux(np.hypot(Y - Fo.PA[0], W - Fo.PA[1]), 0.062, 0.075)
    C.h += noir * 0.00038 * ec
    C.r += noir * 0.05 * (0.5 - ec)
    C.c += (noir * 0.018 * doux(ec, 0.55, 1.0))[..., None] * rgb(255, 236, 226)
    C.h += p * 0.00012 * ec
    # --- points blancs : gouttes d'émail
    for (y, w, r) in Fo.points_blancs(nom[-1]):
        if nom == "aileB":
            r = r * 0.98
        z = autour(nom, y, w, r * 1.3)
        V = C.vue(z)
        q = np.hypot(Y[z] - y, W[z] - w)
        t = 1 - doux(q, r - aa, r + aa)
        V.pose(t, BLANC, 0.0, 0.42)
        V.pose(0.35 * t * doux(q, 0.62 * r, r), rgb(176, 168, 158))
        V.h += (0.0022 - V.h) * t                        # pas d'écailles sous l'émail
        V.h += 0.0042 * np.sqrt(np.clip(1 - (q / (r * 1.08)) ** 2, 0, 1))
        V.rendre()
    # filet d'or autour du pivot
    q = np.hypot(Y - Fo.PA[0], W - Fo.PA[1])
    t = doux(q, 0.0520 - aa, 0.0520 + aa) * (1 - doux(q, 0.0560 - aa, 0.0560 + aa))
    C.pose(t, OR, 1.0, 0.36)
    C.h += 0.0010 * t
    # deux micro-rayures près du pivot
    for (a, b) in (((-0.925, 0.150), (-0.868, 0.166)), ((-0.93, 0.055), (-0.885, 0.062))):
        t = np.clip(1 - Fo.dist_ligne(Y, W, np.array([a, b])) / 0.0016, 0, 1)
        C.pose(0.5 * t, rgb(84, 80, 84), 0.0, 0.5)
        C.h -= 0.0004 * t
    return C


def jade(nom, graine):
    Y, W = plan(nom)
    F, d, de = Fo.champs(Y, W, nom[-1])
    aa = 0.8 / ILES[nom][2]
    C = Couche(Y.shape)
    n = fbm(Y * 7, W * 7, 4, graine)
    v = fbm(Y * 5 + 3 * n, W * 16 + 3 * n, 4, graine + 5)
    C.c = mel(np.broadcast_to(JADE, C.c.shape), JADE_C, doux(v, 0.42, 0.72))
    C.c = mel(C.c, JADE_F, 0.55 * doux(1 - v, 0.55, 0.8))
    C.m[:] = 0
    C.r[:] = 0.34 + 0.03 * n
    # la laque noire du cadre revient de 0,026 à l'intérieur : au repos, aucun vert ne dépasse sous l'aile
    C.pose(1 - doux(d, 0.026 - aa, 0.026 + aa), LAQUE, 0.0, 0.45)
    t = doux(d, 0.026 - aa, 0.026 + aa) * (1 - doux(d, 0.0325 - aa, 0.0325 + aa))
    C.pose(t, OR_J, 0.45, 0.36)
    C.h += 0.0010 * t
    for k in (0, 1):
        for (y, w, r) in Fo.points_or(k):
            z = autour(nom, y, w, r * 1.7)
            V = C.vue(z)
            q = np.hypot(Y[z] - y, W[z] - w)
            V.pose(0.6 * (1 - doux(q, r, r * 1.6)), JADE_F)
            t = 1 - doux(q, r - aa, r + aa)
            V.pose(t, OR_J, 0.45, 0.36)
            V.h += 0.0050 * np.sqrt(np.clip(1 - (q / (r * 1.08)) ** 2, 0, 1))
            V.rendre()
    C.e = 0.60 * doux(d, 0.026, 0.034) * (1 - doux(C.m, 0.1, 0.4))
    return C


def fond(nom, graine):
    """le fond du canal (dos en jade) : une rangée de points d'or au milieu"""
    Y, X = plan(nom)
    aa = 0.8 / ILES[nom][2]
    C = Couche(Y.shape)
    n = fbm(Y * 7, X * 9, 4, graine)
    C.c = mel(np.broadcast_to(JADE, C.c.shape), JADE_C, doux(n, 0.40, 0.70))
    C.r[:] = 0.34
    for k, y in enumerate(np.arange(-0.46, 0.46, 0.049)):
        r = 0.0150 if k % 2 == 0 else 0.0075
        q = np.hypot(Y - y, X)
        t = 1 - doux(q, r - aa, r + aa)
        C.pose(0.5 * (1 - doux(q, r, r * 1.6)), JADE_F)
        C.pose(t, OR_J, 0.45, 0.36)
        C.h += 0.0040 * np.sqrt(np.clip(1 - (q / (r * 1.08)) ** 2, 0, 1))
    C.e = 0.60 * (1 - doux(C.m, 0.1, 0.4))
    return C


def brosse(A, B, graine, long=2.2, fin=330):
    """stries d'acier brossé le long de A"""
    s = 0.55 * bruit(A * long, B * fin, graine) + 0.30 * bruit(A * long * 3, B * fin * 0.45, graine + 1) + 0.15 * bruit(A * 1.1, B * 60, graine + 2)
    return s - 0.5


def lame():
    Y, Z = plan("lame")
    aa = 0.8 / ILES["lame"][2]
    C = Couche(Y.shape)
    ye = np.clip(Y, -2.2995, -1.0)
    ar, lf, ld, bf, bd = Fo.arete(ye), Fo.ligne_fil(ye), Fo.ligne_dos(ye), Fo.fil(ye), Fo.dos(ye)
    s = brosse(Y, Z, 20)
    # --- plat satiné : chaque moitié a son brossage, un voile large donne l'éclair d'acier
    voile = 0.5 + 0.5 * np.sin(Y * 8.0 + Z * 6.0 + 0.8)
    # (vu en jeu sur GRIDLOCK : un plat trop clair devient blanc sous un ciel clair ; il reste bien sous le biseau, qui, lui, brille)
    C.c = mel(np.broadcast_to(PLAT_F, C.c.shape), PLAT_D, np.clip((Z - lf) / np.maximum(ld - lf, 1e-3), 0, 1))
    C.c *= (1 + 0.10 * s + 0.05 * (voile - 0.5))[..., None]
    C.m[:] = 1.0
    C.r = 0.385 + 0.07 * s + 0.03 * (1 - voile)
    C.h = 0.00035 * s
    plat_ = (Y < Fo.Y_TALON - 0.004) & (Z > lf) & (Z < ld)
    # --- gravure : l'arête et 5 paires de nervures ; bord de trait poli (le métal remonté par le burin)
    g = np.full(Y.shape, 9.0, np.float32)
    for (P, cote) in Fo.nervures_lame():
        g = np.minimum(g, Fo.dist_ligne(Y, Z, P, np.linspace(0.0076, 0.0032, len(P))))
    ax = np.array([(y, float(Fo.arete(y))) for y in np.linspace(-1.150, -2.235, 60)])
    g = np.minimum(g, Fo.dist_ligne(Y, Z, ax, np.linspace(0.0092, 0.0026, 60)))
    dans = doux(np.minimum(Z - lf, ld - Z), 0.004, 0.009) * doux(-Y, 1.128, 1.136)
    t = (1 - doux(g, -aa, aa)) * dans
    bord = np.exp(-((g - 0.0032) / 0.0022) ** 2) * (1 - t) * dans
    C.pose(0.60 * bord, rgb(200, 206, 215), 1.0, 0.34)
    C.pose(t, GRAVE, 0.75, 0.50)
    C.h -= 0.0036 * (1 - doux(g, -0.0065, 0.0005)) * dans
    C.h += 0.0004 * bord
    # --- biseaux polis
    bis = np.maximum(doux(lf - Z, -aa, aa), doux(Z - ld, -aa, aa)) * doux(-Y, 1.138, 1.142)
    C.pose(bis, POLI, 1.0, 0.33)
    s2 = brosse(Z * 0.6 + Y * 0.8, Y, 31, 6, 210)                                   # affûtage en travers, très fin
    C.c *= (1 + 0.035 * s2 * bis)[..., None]
    # fil : trait de lumière au ras du tranchant
    bord_ = np.minimum(np.abs(Z - bf), np.abs(Z - bd))
    C.pose(bis * (1 - doux(bord_, 0.004, 0.008)), rgb(232, 236, 241), 1.0, 0.33)
    # --- talon : acier satiné, filets noirs et anneau d'or incrustés
    tal = doux(Y, Fo.Y_TALON - 0.001, Fo.Y_TALON + 0.001)
    C.pose(tal, PLAT_F * (1 + 0.10 * s)[..., None], 1.0, 0.40)
    for (y0, y1, c, m, r, h) in ((-1.118, -1.074, OR, 1.0, 0.36, 0.0015), (-1.122, -1.116, rgb(60, 56, 58), 0.6, 0.5, -0.002),
                                 (-1.0755, -1.0695, rgb(60, 56, 58), 0.6, 0.5, -0.002)):
        t = doux(Y, y0 - aa, y0 + aa) * (1 - doux(Y, y1 - aa, y1 + aa))
        C.pose(t, c, m, r)
        C.h += h * t
    C.r = np.maximum(C.r, 0.325)
    return C


def tete():
    A, B = plan("tete")
    q, an = np.hypot(A, B), np.arctan2(B, A)
    C = Couche(A.shape)
    s = 0.6 * bruit(q * 900, an * 1.2, 40) + 0.4 * bruit(q * 420, an * 2.5, 41) - 0.5
    C.c[:] = OR
    C.c = C.c * (1 + 0.07 * s)[..., None]
    C.c = mel(C.c, rgb(236, 196, 112), 0.5 * np.exp(-((q - 0.0385) / 0.0022) ** 2))
    C.m[:] = 1
    C.r = 0.36 + 0.05 * s
    C.h = 0.00008 * s
    return C


def uni(nom, c, m, r, var=0.06, brosse_=False, g=60):
    A, B = plan(nom)
    C = Couche(A.shape)
    n = brosse(A, B, g) if brosse_ else fbm(A * 12, B * 12, 4, g) - 0.5
    C.c[:] = c
    C.c = C.c * (1 + 2 * var * n)[..., None]
    C.m[:] = m
    C.r = r + 0.06 * n
    return C


def normale(h, d, force=1.0):
    gy, gx = np.gradient(h.astype(np.float64) * d * force)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return (n * 0.5 + 0.5).astype(np.float32)


def ecrire(a, f):
    import OpenImageIO as oiio
    a = np.clip(a, 0, 1).astype(np.float32)
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, 2)
    a = np.ascontiguousarray(a[::-1])                                               # ligne 0 = bas -> haut d'abord
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    if not b.write(f):
        raise RuntimeError(b.geterror())


def peindre(dossier=ICI, seulement=None):
    t0 = time.time()
    couches = {"aileA": lambda: aile("aileA", 1), "aileB": lambda: aile("aileB", 2), "jadeA": lambda: jade("jadeA", 3), "jadeB": lambda: jade("jadeB", 4),
               "lame": lame, "fondA": lambda: fond("fondA", 5), "fondB": lambda: fond("fondB", 6), "tete": tete,
               "or": lambda: uni("or", OR, 1.0, 0.37), "acier": lambda: uni("acier", PLAT, 1.0, 0.40, 0.05, True),
               "noir": lambda: uni("noir", LAQUE, 0.0, 0.45), "jade": lambda: uni("jade", JADE, 0.0, 0.35, 0.12)}
    K, M, R, N, E = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.45, np.float32), \
        np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32)
    K[:] = LAQUE
    N[:] = (0.5, 0.5, 1.0)
    pris = np.zeros((RES, RES), bool)
    for k in "AB":                                   # le dessin de chaque aile, une seule fois
        Fo.champs(np.zeros((1, 1)), np.zeros((1, 1)), k)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        faites = {n: ex.submit(f) for n, f in couches.items() if not seulement or n in seulement}
        faites = {n: f.result() for n, f in faites.items()}
    for nom in couches:
        x, y = ILES[nom][:2]
        w, h = taille(nom)
        assert x + w <= RES and y + h <= RES, (nom, x + w, y + h)
        z = (slice(y, y + h), slice(x, x + w))
        assert not pris[z].any(), "l'île %s en recouvre une autre" % nom
        pris[z] = True
        if seulement and nom not in seulement:
            continue
        C = faites[nom]
        # rugosité : jamais sous 0,32 ; métal : jamais plus sombre que 85
        K[z], M[z], R[z], E[z] = C.c, C.m, np.clip(C.r, 0.32, 1), C.e
        N[z] = normale(C.h, ILES[nom][2])
        print("  %-6s %4d x %-4d  %.1f s" % (nom, w, h, time.time() - t0), flush=True)
    s = M > 0.86
    k = K.max(-1)
    K[s & (k < 86 / 255)] *= (86 / 255 / np.maximum(k[s & (k < 86 / 255)], 1e-3))[:, None]
    for nom, a in (("Couleur", K), ("Metal", M), ("Rugosite", R), ("Normale", N), ("Emissif", E)):
        ecrire(a, os.path.join(dossier, "Monarch_%s.png" % nom))
    print("PEINT en %.1f s, atlas rempli à %.0f %%" % (time.time() - t0, 100 * pris.mean()), flush=True)
    return K, M, R, N, E


if __name__ == "__main__":
    peindre()
