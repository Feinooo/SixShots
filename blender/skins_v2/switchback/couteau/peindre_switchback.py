# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau SWITCHBACK : LA PEINTURE. Écrit les 4 cartes 2048 (numpy + OpenImageIO), moins d'une minute.
  python.exe -I -B peindre_switchback.py            la base : Switchback_Couleur / _Metal / _Rugosite / _Normale.png
  python.exe -I -B peindre_switchback.py couleurs [noms]   les couleurs : couleurs/K_Switchback_<Nom>_Couleur.png (et _Metal quand il change)
Tout dépend d'un dictionnaire de palette (BASE ; les couleurs : palettes_switchback.py n'en changent que ce qu'il faut).

On relit _cache/ (cuire_switchback.py) : pour chaque texel, sa place exacte sur le couteau, sa normale, sa matière, son ombre et ses arêtes.
La peinture se décide EN VOLUME : le brossé suit les courbes de la lame, le filet clair suit la rainure, l'usure suit les vraies arêtes.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_switchback as F
from formes_switchback import doux
RES = 2048
LAME, TITANE, VIS, LAITON, GOUJON = range(5)


def rgb(c):
    return np.array(c, np.float32) / 255


# ------------------------------------------------------------------ PALETTE (DA §1, mesurée sur la référence, ajustée sur image)
BASE = dict(
    plat=(160, 163, 167), plat_reflet=(226, 228, 231), biseau=(60, 61, 65), biseau_clair=(168, 170, 174), fil=(224, 227, 230), contre=(216, 218, 221),
    chanfrein=(206, 209, 213), tranche=(168, 171, 176), plongee=(60, 61, 65), metal_plat=0.82, metal_biseau=0.85, rug_plat=0.40, rug_biseau=0.35,
    titane=(92, 104, 107), arete=(154, 168, 171), creux=(50, 59, 65), sillon=(38, 46, 52), filet=(118, 131, 136), titane_metal=0.42, titane_rug=0.48,
    vis=(164, 171, 174), vis_creux=(40, 44, 48), vis_clair=(206, 211, 214), laiton=(198, 164, 104), goujon=(94, 106, 110), goujon_arete=(150, 162, 166), goujon_metal=0.6,
    matiere="titane")


# ------------------------------------------------------------------ bruit
_G = {}


def bruit(X, Y, g=0):
    if g not in _G:
        _G[g] = np.random.default_rng(900 + g).random((256, 256)).astype(np.float32)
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


def vol(P, f, n=4, g=0):
    x, y, z = P[:, 0] * f, P[:, 1] * f, P[:, 2] * f
    return 0.5 * fbm(y + 0.61 * x, z - 0.53 * x, n, g) + 0.5 * fbm(x + 0.37 * y + 11, z + 0.41 * y + 5, n, g + 9)


# ------------------------------------------------------------------ rasterisation de l'atlas
def rasteriser(D):
    P, N = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES, 3), np.float32)
    M, Q, K = np.full((RES, RES), -1, np.int8), np.zeros((RES, RES), np.int8), np.zeros((RES, RES), np.float32)
    B = np.full((RES, RES), -9.0, np.float32)
    for uv, p, n, m, q, d in zip(D["uv"] * RES, D["pos"], D["nor"], D["mat"], D["piece"], D["dens"]):
        x0, y0 = np.maximum(np.floor(uv.min(0) - 1).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(uv.max(0) + 1).astype(int) + 1, RES)
        a, b, c = uv
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-6:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
        w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
        u = 1 - v - w
        L = max(np.hypot(*(b - a)), np.hypot(*(c - a)), np.hypot(*(c - b)))
        h = np.minimum(np.minimum(u, v), w) * abs(det) / L
        z = (slice(y0, y1), slice(x0, x1))
        k = (h > -0.75) & (h > B[z])
        if not k.any():
            continue
        B[z][k] = h[k]
        s = np.stack([u, v, w], -1)[k]
        P[z][k], N[z][k] = s @ p, s @ n
        M[z][k], Q[z][k], K[z][k] = m, q, d
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    return P, N, M, Q, K


def etaler(cartes, plein, n):
    plein = plein.copy()
    for _ in range(n):
        g = np.zeros(plein.shape, np.float32)
        S = [np.zeros_like(c) for c in cartes]
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = np.roll(plein, d, (0, 1))
            g += q
            for s, c in zip(S, cartes):
                s += np.roll(c, d, (0, 1)) * (q[..., None] if c.ndim == 3 else q)
        k = ~plein & (g > 0)
        for s, c in zip(S, cartes):
            c[k] = s[k] / (g[k][:, None] if c.ndim == 3 else g[k])
        plein |= k
    return cartes


def combler(c, plein):
    """le vide prend la couleur moyenne des dessins voisins : aux petites tailles, aucun bord ne tire vers le noir"""
    if c.shape[0] <= 2:
        return
    w = plein.astype(np.float32)
    v = c * (w[..., None] if c.ndim == 3 else w)
    q = lambda a: a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]
    wp, vp = q(w), q(v)
    p = vp / np.maximum(wp, 1e-6)[..., None] if c.ndim == 3 else vp / np.maximum(wp, 1e-6)
    combler(p, wp > 0)
    g = np.repeat(np.repeat(p, 2, 0), 2, 1)
    c[~plein] = g[~plein]


class Couche:
    def __init__(s, n, c, m, r):
        s.c = np.tile(np.asarray(c, np.float32), (n, 1))
        s.m, s.r, s.h = np.full(n, m, np.float32), np.full(n, r, np.float32), np.zeros(n, np.float32)

    def pose(s, t, c=None, m=None, r=None):
        t = np.clip(t, 0, 1).astype(np.float32)
        if c is not None:
            s.c += (np.asarray(c, np.float32) - s.c) * t[:, None]
        if m is not None:
            s.m += (m - s.m) * t
        if r is not None:
            s.r += (r - s.r) * t
        return s


def bande(x, a, b, aa):
    return doux(x, a - aa, a + aa) * (1 - doux(x, b - aa, b + aa))


# ------------------------------------------------------------------ LA LAME
_bis, _con, _fil, _d1, _d2, _d3 = (F.fonction(v) for v in (F.BISEAU, F.CONTRE, F.FIL, F.DOS1, F.DOS2, F.DOS3))


def _brosse(y):
    """la ligne que suit le brossé : le milieu de la lame, sans les angles du dos"""
    t = np.linspace(-2.6, -0.8, 361)
    a = np.clip(_bis(np.maximum(t, -2.3)), -1, 0.117)
    d = np.where(t < F.DOS1[-1][0], _d1(np.maximum(t, -2.3)), np.where(t < F.DOS2[-1][0], _d2(t), 0))
    m = 0.5 * (a + np.clip(d, -0.11, 0))
    g = np.exp(-(np.arange(-60, 61) / 26.0) ** 2)
    m = np.convolve(np.pad(m, 60, mode="edge"), g / g.sum(), "valid")
    return np.interp(y, t, m).astype(np.float32)


def p_lame(P, N, ao, ar, aa, Q, V):
    y, z = P[:, 1], P[:, 2]
    a = _bis(y).astype(np.float32)
    S = np.where(y < F.DOS1[-1][0], _d1(y), np.where(y < F.DOS2[-1][0], _d2(y), _d3(np.minimum(y, -0.96)))).astype(np.float32)
    E = np.where(y < F.FIL[-1][0], _fil(y), F.FIL[-1][1] - 0.2083 * (y - F.FIL[-1][0])).astype(np.float32)
    c = np.where(y < F.CONTRE[0][0], a, np.where(y < F.CONTRE[-1][0], _con(y), -9)).astype(np.float32)
    pl = F.spline(F.PLONGEE, 4)
    yp = np.interp(z, pl[:, 1], pl[:, 0])
    face = np.abs(N[:, 0])
    dessus = face > 0.30
    avant = doux(yp - y, -aa, aa)                                                  # devant la plongée
    bis = doux(z - a, -aa, aa) * avant * (y < F.BISEAU[-1][0] + 0.03)
    con = doux(c - z, -aa, aa) * (1 - bis)
    C = Couche(len(y), rgb(V["plat"]), V["metal_plat"], V["rug_plat"])
    # --- le plat : brossé long, qui suit la courbe du dos et du biseau ; un large reflet doux au milieu de la lame
    k = doux(y, -1.20, -1.02)
    v = z - _brosse(y) * (1 - k)
    s1 = bruit(y * 2.6, v * 620, 1) - 0.5
    s2 = bruit(y * 1.3 + 3, v * 210, 2) - 0.5
    s3 = bruit(y * 0.9 + 9, v * 70, 3) - 0.5
    s4 = bruit(y * 5.5, v * 900, 4) - 0.5
    s = 0.40 * s1 + 0.12 * s2 + 0.02 * s3 + 0.34 * s4
    refl = 0.95 * np.exp(-((y + 1.38 + 0.65 * (z - 0.03)) / 0.17) ** 2) + 0.35 * np.exp(-((y + 1.93 + 0.6 * z) / 0.08) ** 2) - 0.30 * np.exp(-((y + 1.70 + 0.5 * z) / 0.10) ** 2)
    C.c = rgb(V["plat"]) + (rgb(V["plat_reflet"]) - rgb(V["plat"])) * np.clip(refl, -0.3, 1)[:, None]
    C.c *= (1 + 0.18 * s + 0.05 * (fbm(y * 7, z * 9, 3, 6) - 0.5))[:, None]
    C.r = V["rug_plat"] + 0.10 * s
    C.h = 0.00030 * s
    # --- le grand biseau : sombre, son brossé légèrement de travers ; il s'éclaircit vers le talon
    t = np.clip((z - a) / np.maximum(E - a, 1e-3), 0, 1)
    vb = t * 0.10 + 0.05 * y
    b1, b2, b3 = bruit(y * 3.2, vb * 640, 11) - 0.5, bruit(y * 1.6, vb * 230, 12) - 0.5, bruit(y * 1.1, vb * 80, 13) - 0.5
    sb = 0.52 * b1 + 0.13 * b2 + 0.02 * b3
    cl = doux(y, -1.64, -1.12) ** 1.3 * 0.97 + 0.10 * (1 - t)
    cb = rgb(V["biseau"]) + (rgb(V["biseau_clair"]) - rgb(V["biseau"])) * np.clip(cl, 0, 1)[:, None]
    cb = cb * (1 + 0.28 * sb)[:, None]
    C.pose(bis, cb, V["metal_biseau"], None)
    C.r = C.r * (1 - bis) + (V["rug_biseau"] + 0.09 * sb) * bis
    C.h = C.h * (1 - bis) + 0.00032 * sb * bis
    # l'arête haute du biseau : un trait de lumière, puis un trait d'ombre
    ligne = (y < F.BISEAU[-1][0]) * (1 - doux(np.abs(z - a + 0.0012), 0.0012, 0.0030))
    C.pose(0.55 * ligne, rgb(V["chanfrein"]), None, 0.34)
    C.pose(0.45 * bis * (1 - doux(z - a, 0.0012, 0.0070)), rgb(V["biseau"]) * 0.80, None, None)
    # --- le contre-tranchant, clair et poli
    sc = bruit(y * 4, (z - S) * 480, 21) - 0.5
    C.pose(con, rgb(V["contre"]) * (1 + 0.07 * sc)[:, None], 0.95, 0.33)
    C.h = C.h * (1 - con) + 0.0002 * sc * con
    # --- la plongée, au talon : une facette dans l'ombre
    C.pose(bande(y - yp, -0.0005, 0.0135 * np.sqrt(np.clip((z - F.PLONGEE[0][1]) / 0.103, 0, 1)) + 0.0005, aa) * (z > F.PLONGEE[0][1]) * (face < 0.985), rgb(V["plongee"]), 0.8, 0.48)
    # --- chanfreins (la facette se lit dans la normale), fil poli, tranches
    cote = np.hypot(N[:, 1], N[:, 2])
    pente = np.gradient(_fil(np.linspace(-2.3, F.FIL[-1][0], 400)), np.linspace(-2.3, F.FIL[-1][0], 400))
    loin = (E - z) / np.hypot(1, np.interp(y, np.linspace(-2.3, F.FIL[-1][0], 400), pente))      # distance au tranchant : un bord net, sans escalier
    l = np.minimum(0.0118, 0.165 * np.maximum(E - S, 0.004))
    fil = bis * dessus * (1 - doux(loin, l - aa, l + aa)) * (y < F.FIL[-1][0] + 0.004)
    C.pose(fil, rgb(V["fil"]), 0.62, 0.33)
    chf = dessus * doux(cote, 0.42, 0.56) * (1 - fil) * (1 - bis * (y < F.FIL[-1][0] - 0.004))
    C.pose(chf, rgb(V["chanfrein"]), 0.72, 0.34)
    C.h *= 1 - np.clip(fil + chf, 0, 1)
    st = bruit(P[:, 0] * 900, (y + z) * 3, 25) - 0.5
    C.pose(~dessus * 1.0, rgb(V["tranche"]) * (1 + 0.12 * st)[:, None], 0.9, 0.38)
    # --- le talon : un peu plus mat ; l'ombre des manches y est cuite
    C.pose(0.30 * doux(y, -1.16, -1.06) * dessus * (1 - chf), rgb(V["plat"]) * 0.92, None, 0.44)
    # de rares rayures fines, en travers
    r = ray(y, z, 77, 12, 0.07, 0.00040) * dessus * (1 - chf)
    C.pose(0.14 * r, rgb(V["chanfrein"]), None, 0.42)
    return C


def ray(y, z, graine, n, long_, l):
    """n rayures fines au hasard (distance à des segments)"""
    rng = np.random.default_rng(graine)
    r = np.zeros(len(y), np.float32)
    for _ in range(n):
        p = np.array([rng.uniform(-2.25, -0.95), rng.uniform(-0.12, 0.20)])
        a, L = rng.normal(0.12, 0.35), long_ * rng.uniform(0.3, 1)
        d = np.array([math.cos(a), math.sin(a)])
        u, w = (y - p[0]) * d[0] + (z - p[1]) * d[1], (y - p[0]) * -d[1] + (z - p[1]) * d[0]
        r = np.maximum(r, (np.abs(u) < L / 2) * (1 - doux(np.abs(w + 0.03 * u * u / L), l, l * 2.4)) * rng.uniform(0.3, 1) * (1 - (2 * u / L) ** 2).clip(0, 1))
    return r


# ------------------------------------------------------------------ LES MANCHES
def local(P, Q):
    """repère du manche (axe du pivot en 0, 0)"""
    R = P[:, 1:3].astype(np.float64).copy()
    for i, (c, a) in enumerate(((F.PA, 0), (F.PB, F.TOUR_B))):
        k = Q == (0 if i == 0 else 4)                                              # Corps_MancheA = 0, Corps_MancheB = 4 (ordre de PIECES)
        R[k] = F.tourner(R[k] - c, -a)
    return R[:, 0].astype(np.float32), R[:, 1].astype(np.float32)


def d_pilule(u, v):
    """distance à la ligne du milieu de la rainure"""
    l = F.L_PIL[0]
    c = np.linspace(F.PIL0 + l, F.PIL1 - l, 240)
    m = F.milieu(c)[0]
    uu = np.clip(u, c[0], c[-1])
    mm = np.interp(uu, c, m)
    g = np.interp(uu, c, np.gradient(m, c))
    return np.where((u > c[0]) & (u < c[-1]), np.abs(v - mm) / np.hypot(1, g), np.hypot(u - uu, v - mm))


def d_contour(u, v):
    """distance au bord du manche"""
    c = F.contour_manche()
    a, b = c, np.roll(c, -1, 0)
    r = np.full(len(u), 9.0, np.float32)
    for (ay, az), (by, bz) in zip(a, b):
        ey, ez = by - ay, bz - az
        t = np.clip(((u - ay) * ey + (v - az) * ez) / (ey * ey + ez * ez + 1e-15), 0, 1)
        r = np.minimum(r, np.hypot(u - ay - t * ey, v - az - t * ez))
    return r


def p_titane(P, N, ao, ar, aa, Q, V):
    u, v = local(P, Q)
    L = np.stack([P[:, 0], u, v], 1)
    face = np.abs(N[:, 0])
    dessus = doux(face, 0.90, 0.97)
    C = Couche(len(P), rgb(V["titane"]), V["titane_metal"], V["titane_rug"])
    g1, g2, g3 = vol(L, 420, 2, 31), vol(L, 60, 3, 35), vol(L, 7, 3, 39)
    d = d_pilule(u, v)
    l0, l1 = F.L_PIL
    plateau = (1 - doux(d, l1 - aa, l1 + aa)) * (np.abs(P[:, 0]) > F.X0 + 0.01)
    if V["matiere"] == "bois":
        bois(C, L, u, v, V, plateau)
    else:
        # microbillé satiné ; le plateau de la rainure est brossé dans la longueur
        C.c *= (1 + 0.035 * (g1 - 0.5) + 0.03 * (g2 - 0.5) + 0.06 * (g3 - 0.5))[:, None]
        C.r += 0.05 * (g1 - 0.5) + 0.05 * (g3 - 0.5)
        C.h = 0.00008 * g1
        m = F.milieu(np.clip(u, 0, 1.3))[0]
        s = 0.5 * bruit(u * 3, (v - m) * 560, 41) + 0.5 * bruit(u * 1.6, (v - m) * 190, 42) - 0.5
        C.c *= (1 + plateau * (0.05 + 0.05 * s))[:, None]
        C.r += plateau * (-0.04 + 0.05 * s)
        C.h = C.h * (1 - plateau) + plateau * 0.00008 * s
    # creux : d'après l'ombre cuite
    C.pose(0.80 * (1 - doux(ao, 0.10, 0.72)), rgb(V["creux"]), None, 0.58)
    # les chanfreins et les lèvres : arêtes claires, à peine polies par la main
    bord = np.minimum(d_contour(u, v), np.minimum(*(np.abs(np.hypot(u - c[0], v - c[1]) - r) - (F.CH_T - F.CH) for c, r in ((F.TROU1, F.R_TROU1), (F.TROU2, F.R_TROU2)))))
    chf = (1 - doux(bord, F.CH - aa, F.CH + aa)) * (np.abs(P[:, 0]) > F.X1 - F.CH - 0.0005) * doux(face, 0.20, 0.35)      # à la distance, pas à la normale : un bord net
    C.pose(chf * (0.80 + 0.20 * g2), rgb(V["arete"]), V["titane_metal"], V["titane_rug"] - 0.08)
    C.pose(0.55 * ar * doux(ao, 0.55, 0.85) * (1 - chf) * (face < 0.3), rgb(V["arete"]), None, V["titane_rug"] - 0.05)
    # la rainure : fond sombre, filet clair sur ses lèvres
    dehors = np.abs(P[:, 0]) > F.X0 + 0.02
    sil = bande(d, l1 - 0.0004, l0 + 0.0004, aa) * dehors
    fil = np.maximum(bande(d, l0, l0 + 0.0050, aa), bande(d, l1 - 0.0045, l1, aa)) * dehors * dessus
    C.pose(0.75 * fil, rgb(V["filet"]), None, V["titane_rug"] - 0.07)
    C.pose(sil, rgb(V["sillon"]) * (0.92 + 0.16 * g2)[:, None], 0.45, 0.60)
    # le lamage de la vis : le même creux sombre
    r = np.hypot(u, v)
    C.pose((1 - doux(r, 0.0425, 0.0435)) * dehors, rgb(V["sillon"]), 0.45, 0.60)
    C.pose(0.55 * bande(r, 0.0460, 0.0500, aa) * dehors * dessus, rgb(V["filet"]), None, None)
    return C


def bois(C, L, u, v, V, plateau):
    """bois de rose huilé : veines longues, qui suivent la courbe du manche, sur une carcasse qui reste la même forme"""
    m = F.milieu(np.clip(u, 0, 1.3))[0]
    w = v - m + 0.45 * L[:, 0]
    k = w + 0.022 * fbm(u * 2.2, w * 9, 3, 51)
    a = bruit(u * 0.9, k * 95, 52)
    b = bruit(u * 2.4, k * 260, 53)
    p = bruit(u * 9, k * 620, 54)
    C.c[:] = rgb(V["titane"])
    C.pose(doux(a, 0.45, 0.85) * 0.75, rgb(V["bois_clair"]))
    C.pose(doux(1 - b, 0.50, 0.85) * 0.70, rgb(V["bois_sombre"]))
    C.pose(doux(p, 0.74, 0.90) * 0.45, rgb(V["bois_sombre"]))
    C.r = V["titane_rug"] + 0.10 * (b - 0.5)
    C.h = -0.0008 * doux(p, 0.70, 0.92) + 0.0003 * b


# ------------------------------------------------------------------ VISSERIE
def p_vis(P, N, ao, ar, aa, Q, V):
    y, z = P[:, 1], P[:, 2]
    dA, dB = np.hypot(y - F.PA[0], z - F.PA[1]), np.hypot(y - F.PB[0], z - F.PB[1])
    c = np.where((dA < dB)[:, None], np.array(F.PA), np.array(F.PB))
    r = np.minimum(dA, dB)
    an = np.arctan2(z - c[:, 1], y - c[:, 0])
    C = Couche(len(P), rgb(V["vis"]), 0.95, 0.36)
    s = bruit(r * 1500, an * 1.3 + 9, 61) - 0.5                                     # tournée : stries concentriques
    C.c *= (1 + 0.16 * s)[:, None]
    C.r += 0.08 * s
    C.h = 0.0003 * s
    face = np.abs(N[:, 0])
    C.pose((face < 0.93) * (face > 0.3) * (r > 0.026), rgb(V["vis_clair"]), 0.95, 0.33)
    fond = (r < 0.0192) * (np.abs(P[:, 0]) < F.X1 - 0.002)
    C.pose(fond * 1.0, rgb(V["vis_creux"]), 0.6, 0.5)
    C.pose((face < 0.25) * (r < 0.023), rgb(V["vis_creux"]) * 1.5, 0.7, 0.45)
    C.pose((face < 0.93) * (face > 0.3) * (r <= 0.026) * 1.0, rgb(V["vis_clair"]), 0.95, 0.33)
    C.pose(0.40 * (1 - doux(ao, 0.08, 0.45)) * (1 - fond), rgb(V["vis_creux"]) * 1.4, None, 0.5)
    return C


def p_laiton(P, N, ao, ar, aa, Q, V):
    C = Couche(len(P), rgb(V["laiton"]), 0.95, 0.35)
    C.c *= (1 + 0.10 * (bruit(P[:, 0] * 900, P[:, 1] * 20, 66) - 0.5))[:, None]
    return C


def p_goujon(P, N, ao, ar, aa, Q, V):
    C = Couche(len(P), rgb(V["goujon"]), V["goujon_metal"], 0.44)
    r = np.hypot(P[:, 1] - F.GOUJON[0], P[:, 2] - F.GOUJON[1])
    s = bruit(r * 1300, np.arctan2(P[:, 2] - F.GOUJON[1], P[:, 1] - F.GOUJON[0]) * 1.1 + 9, 71) - 0.5
    C.c *= (1 + 0.10 * s)[:, None]
    C.r += 0.06 * s
    C.pose(np.abs(N[:, 0]) < 0.95, rgb(V["goujon_arete"]), None, 0.36)
    return C


# ------------------------------------------------------------------ PROGRAMME
def normale(h, K):
    gy, gx = np.gradient(h.astype(np.float32))
    n = np.stack([-gx * K, -gy * K, np.ones_like(gx)], -1)
    n[..., :2] = np.clip(n[..., :2], -1.0, 1.0)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def ecrire(a, f):
    import OpenImageIO as oiio
    a = np.clip(a, 0, 1).astype(np.float32)
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, 2)
    a = np.ascontiguousarray(a[::-1])
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    if not b.write(f):
        raise RuntimeError(b.geterror())


_R = {}


def relire():
    if not _R:
        ch = lambda n: os.path.join(ICI, "_cache", n)
        P, N, M, Q, K = rasteriser(np.load(ch("geo.npz")))
        ao, ar = np.load(ch("ombre.npy")).astype(np.float32) / 255, np.load(ch("arete.npy")).astype(np.float32) / 255
        for a in (ao, ar):                                                           # on efface le grain de la cuisson
            a[...] = sum(np.roll(a, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
        _R.update(P=P, N=N, M=M, Q=Q, K=K, ao=ao, ar=ar)
    return [_R[k] for k in ("P", "N", "M", "Q", "K", "ao", "ar")]


def peindre(V=BASE, dossier=ICI, prefixe="Switchback", cartes=("Couleur", "Metal", "Rugosite", "Normale")):
    t0 = time.time()
    P, N, M, Q, K, ao, ar = relire()
    plein = M >= 0
    c, m, r, h = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32), np.zeros((RES, RES), np.float32)
    for k, f in ((LAME, p_lame), (TITANE, p_titane), (VIS, p_vis), (LAITON, p_laiton), (GOUJON, p_goujon)):
        i = np.nonzero(M == k)
        C = f(P[i], N[i], ao[i], ar[i], 0.8 / float(np.median(K[i])), Q[i], V)
        c[i], m[i], r[i], h[i] = C.c, C.m, C.r, C.h
    K = K.copy()
    large = plein.copy()
    etaler([c, m, r, h, K], large, 6)
    for _ in range(6):
        large |= np.roll(large, 1, 0) | np.roll(large, -1, 0) | np.roll(large, 1, 1) | np.roll(large, -1, 1)
    for a in (c, m, r):
        combler(a, large)
    r = np.clip(r, 0.32, 1)                                                          # pièges de Roblox : jamais sous 0,32 ; un vrai métal jamais plus sombre que 85
    k = c.max(-1)
    z = (m > 0.86) & (k < 86 / 255)
    c[z] *= (86 / 255 / np.maximum(k[z], 1e-3))[:, None]
    for nom, a in (("Couleur", c), ("Metal", m), ("Rugosite", r)):
        if nom in cartes:
            ecrire(a, os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
    if "Normale" in cartes:
        n = normale(h, K)
        bord = plein & ~(np.roll(plein, 1, 0) & np.roll(plein, -1, 0) & np.roll(plein, 1, 1) & np.roll(plein, -1, 1))
        n[bord | ~plein] = (0.5, 0.5, 1.0)
        ecrire(n, os.path.join(dossier, "%s_Normale.png" % prefixe))
    print("PEINT %s en %.1f s (atlas rempli à %.0f %%)" % (prefixe, time.time() - t0, 100 * plein.mean()), flush=True)
    return c, m, r


if __name__ == "__main__":
    if "couleurs" in sys.argv:
        import palettes_switchback as Pal
        noms = sys.argv[sys.argv.index("couleurs") + 1:] or list(Pal.COULEURS)
        for n in noms:
            V = {**BASE, **Pal.COULEURS[n]["peinture"]}
            peindre(V, os.path.join(ICI, "couleurs"), "K_Switchback_" + n, ("Couleur", "Metal") if Pal.COULEURS[n].get("metal") else ("Couleur",))
    else:
        peindre()
