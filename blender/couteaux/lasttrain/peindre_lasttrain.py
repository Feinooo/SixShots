# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau LAST TRAIN (identifiants « LastTrain ») : LA PEINTURE. Écrit les 5 cartes 2048 de l'atlas (numpy + OpenImageIO).
Lancer seul : "...\\5.3\\python\\bin\\python.exe" -I -B peindre_lasttrain.py [apercu]      (ou par build_lasttrain.py)

On relit _cache/ (cuire_lasttrain.py) : pour chaque texel, sa place exacte sur le couteau, sa normale, sa matière, son ombre et ses arêtes.
La peinture se décide donc EN VOLUME : l'usure suit les vraies arêtes, la suie suit la cheminée, l'acier suit les lignes de la lame.
Relief : une hauteur en studs, dont la carte de normales (OpenGL, Y+) est la pente.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_lasttrain as Fo
from formes_lasttrain import doux
RES = 2048
LAME, FONTE, LAITON, ROUGE, ACIER, BOIS, CHARBON, FOYER = range(8)


def rgb(*c):
    return np.array(c, np.float32) / 255


# ------------------------------------------------------------------ PALETTE (DA §4.3, ajustée sur image)
PLAT_D, PLAT_F = rgb(138, 145, 158), rgb(158, 165, 177)      # le plat : vers le dos, vers le fil
TREMPE = rgb(180, 186, 195)                                  # l'acier trempé, sous la ligne d'ondes
AME = rgb(92, 98, 111)                                       # l'âme du rail, brute de forge
POLI, VIF, GRAVE = rgb(214, 219, 227), rgb(236, 239, 243), rgb(62, 67, 78)
FONTE_, FONTE_U, FONTE_S = rgb(72, 82, 102), rgb(146, 156, 174), rgb(34, 34, 42)
LAITON_, LAITON_C, LAITON_S = rgb(216, 160, 70), rgb(242, 204, 124), rgb(106, 62, 24)
ROUGE_, ROUGE_U, ROUGE_S = rgb(142, 22, 12), rgb(184, 60, 38), rgb(52, 10, 10)
ACIER_, SUIE = rgb(186, 192, 201), rgb(30, 28, 30)
BOIS_, BOIS_C, BOIS_S = rgb(88, 48, 30), rgb(136, 82, 50), rgb(42, 22, 16)


# ------------------------------------------------------------------ bruit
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


def vol(P, f, n=4, g=0):
    """bruit en volume : deux plans croisés, sans couture entre les faces"""
    x, y, z = P[:, 0] * f, P[:, 1] * f, P[:, 2] * f
    return 0.5 * fbm(y + 0.61 * x, z - 0.53 * x, n, g) + 0.5 * fbm(x + 0.37 * y + 11, z + 0.41 * y + 5, n, g + 9)


# ------------------------------------------------------------------ rasterisation de l'atlas
def rasteriser(D):
    """pour chaque texel : position, normale, matière, pièce, densité (px par stud)"""
    P, N = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES, 3), np.float32)
    M, Q, K = np.full((RES, RES), -1, np.int8), np.zeros((RES, RES), np.int8), np.zeros((RES, RES), np.float32)
    B = np.full((RES, RES), -9.0, np.float32)       # on garde le triangle le plus « dedans » : le bord déborde d'un demi-texel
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
        h = np.minimum(np.minimum(u, v), w) * abs(det) / L      # ~ distance au bord en px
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
    """les bords de chaque dessin débordent de n px dans le vide (pour les mipmaps)"""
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
    """tout le vide de l'atlas prend la couleur moyenne des dessins voisins : aux petites tailles, aucun bord ne tire vers le noir"""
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
    """les texels d'une matière : couleur, métal, rugosité, hauteur (studs), émission"""

    def __init__(s, n, c, m, r):
        s.c = np.tile(np.asarray(c, np.float32), (n, 1))
        s.m, s.r = np.full(n, m, np.float32), np.full(n, r, np.float32)
        s.h, s.e = np.zeros(n, np.float32), np.zeros(n, np.float32)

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


# ------------------------------------------------------------------ LES MATIÈRES
def p_lame(P, N, ao, ar, aa):
    y, z = P[:, 1], P[:, 2]
    ye = np.clip(y, -2.2985, -0.75)
    a, b, c, d, e, zb = [v.astype(np.float32) for v in Fo.bandes(ye)]
    S, F, kr, ka = Fo.dos(ye), Fo.fil(ye), Fo.k_rail(ye), Fo.k_ame(ye)
    C = Couche(len(y), PLAT_D, 1.0, 0.44)
    # --- le plat : satiné dans la longueur, de larges ondes de forge, la ligne de trempe au-dessus du fil
    s = 0.55 * bruit(y * 2.2, z * 330, 20) + 0.30 * bruit(y * 7, z * 150, 21) + 0.15 * bruit(y * 1.1, z * 60, 22) - 0.5
    onde = fbm(y * 9 + 2 * bruit(y * 4, z * 4, 30), z * 11, 3, 31)
    t = np.clip((z - e) / np.maximum(zb - e, 1e-3), 0, 1)
    C.c = PLAT_D + (PLAT_F - PLAT_D) * t[:, None]
    C.c *= (1 + 0.11 * s + 0.16 * (onde - 0.5))[:, None]
    C.r = 0.42 + 0.07 * s + 0.05 * (onde - 0.5)
    C.h = 0.0003 * s + 0.0016 * onde
    haut = np.minimum(1, (zb - e) / 0.16)
    zt = zb - haut * (0.050 + 0.012 * np.sin(y * 31 + 1.4 * np.sin(y * 9.5)) + 0.0035 * np.sin(y * 74 + 2.0 * np.sin(y * 21)))
    tr = doux(z, zt - 0.0025, zt + 0.0035)
    C.pose(tr * (0.90 - 0.35 * np.clip((z - zt) / 0.05, 0, 1)), TREMPE * (1 + 0.10 * (bruit(y * 60, z * 16, 34) - 0.5))[:, None], 1.0, 0.40)
    C.pose(0.75 * np.exp(-((z - zt) / 0.0034) ** 2), rgb(206, 211, 219), 1.0, 0.37)
    C.pose(0.45 * np.exp(-((z - zt + 0.0095) / 0.0055) ** 2), rgb(100, 106, 119), 1.0, 0.46)
    # --- le rail : champignon poli, âme brute de forge, patin
    corps = 1 - ka
    brut = vol(P, 46, 4, 40)
    C.pose(bande(z, a - 0.001, c + 0.002, aa) * corps, AME * (0.80 + 0.42 * brut)[:, None], 0.92, 0.54)
    C.h += 0.0022 * brut * bande(z, a, c, 0.004) * corps
    C.pose(bande(z, c - 0.001, e + 0.001, aa) * corps, POLI * 0.93, 1.0, 0.36)
    C.pose(0.85 * bande(z, e + 0.0005, e + 0.0065, aa) * corps, GRAVE, 0.8, 0.5)
    C.h -= 0.0026 * bande(z, e, e + 0.007, 0.0015) * corps
    # bout de l'âme : un filet qui referme la gorge
    tete = 1 - doux(z, a - aa, a + aa)
    s2 = bruit(y * 3, z * 420, 24) - 0.5
    C.pose(tete, POLI * (1 + 0.05 * s2)[:, None], 1.0, 0.33)
    C.h = np.where(tete > 0.5, 0.0002 * s2, C.h)
    C.pose(0.75 * bande(z, a - 0.0055, a + 0.0010, aa) * (1 - kr), rgb(112, 118, 131), 1.0, 0.44)          # dessous du champignon, dans l'ombre
    C.pose(0.80 * bande(z, a - 0.0015, a + 0.0040, aa) * doux(kr, 0.3, 0.9), GRAVE, 0.85, 0.48)            # ligne du contre-tranchant
    C.h -= 0.0020 * bande(z, a - 0.001, a + 0.004, 0.0015) * doux(kr, 0.3, 0.9)
    C.pose(0.7 * (1 - doux(z, S + 0.003, S + 0.007)), VIF, 1.0, 0.33)
    # le joint des deux rails, au milieu de l'éclisse
    yj = sum(Fo.ECLISSE) / 2
    j = bande(y, yj - 0.0035, yj + 0.0035, aa) * tete
    C.pose(j, GRAVE, 0.7, 0.55)
    C.h -= 0.004 * j
    # --- le biseau, poli ; le fil accroche la lumière
    bis = doux(z, zb - aa, zb + aa) * doux(-y, 1.212, 1.216)
    s3 = bruit(y * 210 + z * 40, z * 5, 26) - 0.5
    C.pose(bis, POLI * (1 + 0.045 * s3)[:, None], 1.0, 0.33)
    C.h = C.h * (1 - bis) + 0.0001 * s3 * bis
    C.pose(0.55 * bande(z, zb - 0.0045, zb + 0.0005, aa) * doux(-y, 1.214, 1.25), rgb(104, 110, 123), 1.0, 0.46)
    C.pose(bis * doux(z, F - 0.0095, F - 0.0045), VIF, 1.0, 0.33)
    # --- gravures : le numéro en laiton incrusté (recto), la roue entre deux fers (verso)
    y0, z0, h = Fo.NUMERO
    w = np.nonzero((P[:, 0] < 0) & (y > y0 - 0.03) & (y < y0 + 2.4 * h) & (z > z0 - 0.03) & (z < z0 + h + 0.03))[0]
    dn = np.full(len(y), 9.0, np.float32)
    dn[w] = Fo.d_numero((y[w] - y0) / h, (z[w] - z0) / h) * h
    w = np.nonzero((P[:, 0] > 0) & (np.abs(y + 1.42) < 0.26) & (np.abs(z - 0.103) < 0.10))[0]
    dn[w] = Fo.d_roue_gravee((y[w] + 1.440) / 0.078, (z[w] - 0.103) / 0.078) * 0.078
    C.pose(1 - doux(dn, 0.0085 - aa, 0.0085 + aa), GRAVE * 0.95, 0.80, 0.52)
    C.h -= 0.0030 * (1 - doux(dn, 0.004, 0.0095))
    lt = LAITON_ * (0.94 + 0.12 * bruit(y * 40, z * 40, 44))[:, None]
    C.pose(1 - doux(dn, 0.0012 - aa, 0.0012 + aa), lt, 1.0, 0.36)
    C.h = np.where(dn < 0.0085, -0.0030 * (1 - doux(dn, 0.004, 0.0085)) + 0.0032 * (1 - doux(dn, -0.0030, 0.0020)), C.h)
    C.pose(0.7 * bande(dn, -0.0050, -0.0010, aa), LAITON_C, 1.0, 0.34)
    # --- suie et chaleur près du foyer
    C.pose(0.50 * doux(y, -0.99, -0.86) * (0.5 + 0.8 * onde), rgb(88, 84, 88), 0.9, 0.52)
    ombre = 0.42 + 0.58 * doux(ao, 0.05, 0.80)
    C.c *= ombre[:, None]
    return C


def usure(P, ao, ar, g, seuil=0.35):
    """0..1 : là où la main et le chiffon ont poli la matière (arêtes saillantes, par endroits)"""
    n = vol(P, 34, 3, g)
    return np.clip(ar * doux(ao, 0.45, 0.75) * (0.55 + 0.9 * doux(n, seuil, seuil + 0.25)), 0, 1)


def p_fonte(P, N, ao, ar, aa):
    C = Couche(len(P), FONTE_, 0.60, 0.55)
    g1, g2 = vol(P, 150, 3, 50), vol(P, 26, 4, 60)
    C.c *= (0.86 + 0.20 * g2 + 0.10 * g1)[:, None]
    C.r += 0.10 * (g2 - 0.5)
    C.h = 0.0012 * g1 + 0.0016 * g2                                              # grain de moulage
    C.pose(0.72 * (1 - doux(ao, 0.15, 0.62)), FONTE_S, 0.6, 0.68)
    C.pose(0.30 * (1 - doux(ao, 0.25, 0.70)) * doux(vol(P, 18, 3, 70), 0.48, 0.62), rgb(92, 54, 36), 0.6, 0.72)      # un peu de rouille dans les creux
    u = usure(P, ao, ar, 80)
    C.pose(0.80 * u, FONTE_U, 0.82, 0.40)
    # suie autour de la bouche de la cheminée
    C.pose(0.75 * (1 - doux(P[:, 2], -0.485, -0.455)) * doux(vol(P, 22, 3, 75), 0.30, 0.55), SUIE * 1.3, 0.6, 0.78)
    # le reflet du feu : flancs des barreaux et du cadre, d'autant plus fort qu'on est près des braises
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    y0, y1, z0, z1 = Fo.FEN
    dans = bande(y, y0 - 0.014, y1 + 0.014, 0.006) * doux(z, Fo.haut_fenetre(y) - 0.022, Fo.haut_fenetre(y) - 0.004) * (1 - doux(z, z1 + 0.004, z1 + 0.018))
    pres = np.exp(-np.clip(x - Fo.X_FOYER - 0.006, 0, 1) / 0.022)
    flanc = np.clip(np.hypot(N[:, 1], N[:, 2]), 0, 1)
    C.e = np.clip(dans * (x < Fo.X_BLOC + 0.016) * (pres * (0.20 + 0.80 * flanc) + 0.10), 0, 1)
    C.pose(0.55 * C.e, rgb(150, 70, 44), 0.65, 0.5)                                  # même éteint, le métal a chauffé là
    return C


def p_laiton(P, N, ao, ar, aa):
    C = Couche(len(P), LAITON_, 0.90, 0.36)
    g1, g2 = vol(P, 120, 3, 90), vol(P, 14, 4, 95)
    C.c *= (0.90 + 0.12 * g2 + 0.05 * g1)[:, None]
    C.r = 0.345 + 0.07 * g2
    C.h = 0.0002 * g1 + 0.0004 * vol(P, 40, 3, 97)
    C.pose(0.80 * (1 - doux(ao, 0.18, 0.66)), LAITON_S, 0.9, 0.55)                    # patine dans les creux
    C.pose(0.30 * doux(g2, 0.52, 0.70), rgb(176, 118, 52), 1.0, 0.44)
    C.pose(0.75 * usure(P, ao, ar, 99, 0.25), LAITON_C, 1.0, 0.33)
    y, z = P[:, 1], P[:, 2]
    # deux filets tournés sur le collier-garde et le cerclage, deux sur le cône de la cheminée
    g = np.zeros(len(P), np.float32)
    for k in (-0.8615, -0.8425, -0.4530, -0.4370):
        g = np.maximum(g, 1 - doux(np.abs(y - k), 0.0012, 0.0030))
    g *= np.abs(P[:, 0]) < 0.140
    ch = np.abs(y - Fo.CHEMINEE[0]) < 0.15
    for k in (-0.300, -0.366, -0.376, -0.408):
        g = np.maximum(g, (1 - doux(np.abs(z - k), 0.0010, 0.0026)) * ch * (z < -0.255))
    C.pose(0.70 * g, LAITON_S, 0.9, 0.5)
    C.h -= 0.0022 * g
    s = (1 - doux(z, -0.475, -0.418 + 0.03 * (vol(P, 20, 3, 101) - 0.5))) * (P[:, 1] > -0.80) * (P[:, 1] < -0.44)
    C.pose(0.42 * s * doux(vol(P, 24, 4, 103), 0.38, 0.62), rgb(74, 54, 40), 0.8, 0.62)
    return C


def p_rouge(P, N, ao, ar, aa):
    C = Couche(len(P), ROUGE_, 0.0, 0.52)
    g2 = vol(P, 20, 4, 110)
    C.c *= (0.88 + 0.24 * g2)[:, None]
    C.r += 0.08 * (g2 - 0.5)
    C.h = 0.0004 * vol(P, 90, 3, 112)
    C.pose(0.85 * (1 - doux(ao, 0.12, 0.72)), ROUGE_S, 0.0, 0.62)
    u = usure(P, ao, ar, 115, 0.42)
    C.pose(0.65 * u, ROUGE_U, 0.0, 0.42)
    ec = doux(vol(P, 60, 3, 118), 0.60, 0.66) * doux(u, 0.35, 0.8)                     # éclats de peinture : la fonte dessous
    C.pose(0.85 * ec, FONTE_ * 1.1, 0.6, 0.5)
    return C


def p_acier(P, N, ao, ar, aa, piece):
    C = Couche(len(P), ACIER_, 1.0, 0.37)
    # bandage : rayé dans le sens du roulement
    r = np.hypot(P[:, 1] - Fo.ROUE_A[0], P[:, 2] - Fo.ROUE_A[1])
    an = np.arctan2(P[:, 2] - Fo.ROUE_A[1], P[:, 1] - Fo.ROUE_A[0])
    s = 0.6 * bruit(r * 900, an * 1.6, 120) + 0.4 * bruit(P[:, 0] * 700, an * 2.4, 121) - 0.5
    C.c *= (1 + 0.13 * s + 0.10 * (vol(P, 22, 3, 123) - 0.5))[:, None]
    C.r += 0.07 * s
    C.h = 0.0003 * s
    C.pose(0.75 * (1 - doux(ao, 0.15, 0.62)), rgb(94, 92, 98), 0.9, 0.55)
    C.pose(0.7 * usure(P, ao, ar, 125, 0.2), VIF, 1.0, 0.33)
    b = (r < 0.18) & (r > 0.135)
    C.pose(0.85 * b * (1 - doux(r, 0.1445, 0.1475)), rgb(52, 34, 34), 0.6, 0.6)       # le joint sombre entre le bandage et la jante
    return C


def p_bois(P, N, ao, ar, aa):
    C = Couche(len(P), BOIS_, 0.0, 0.56)
    y, z, x = P[:, 1], P[:, 2], np.abs(P[:, 0])
    k = z * 1.0 + 0.6 * x + 0.03 * fbm(y * 3, z * 6, 3, 130)
    v = 0.55 * bruit(y * 2.0, k * 85, 131) + 0.45 * bruit(y * 5.0, k * 210, 132)
    C.c = BOIS_ + (BOIS_C - BOIS_) * doux(v, 0.35, 0.72)[:, None]
    C.pose(0.75 * doux(1 - v, 0.55, 0.80), BOIS_S)
    C.r = 0.58 - 0.08 * v
    C.h = 0.0016 * v
    C.pose(0.6 * (1 - doux(ao, 0.2, 0.7)), BOIS_S, 0.0, 0.7)
    C.pose(0.35 * usure(P, ao, ar, 135), BOIS_C * 1.15, 0.0, 0.48)
    return C


def p_charbon(P, N, ao, ar, aa):
    C = Couche(len(P), rgb(38, 34, 36), 0.0, 0.66)
    q = vol(P, 40, 3, 140)
    C.c *= (0.6 + 0.9 * doux(q, 0.40, 0.65))[:, None]
    C.h = 0.006 * q
    f = (P[:, 1] > Fo.FEN[0] - 0.03) & (P[:, 1] < Fo.FEN[1] + 0.03) & (P[:, 2] > -0.02)
    C.e = np.clip(f * (0.75 * np.clip(-N[:, 2], 0, 1) + 0.35 * doux(0.05 - (P[:, 2] - 0.02), 0, 0.05) * doux(q, 0.5, 0.65)), 0, 1)
    C.pose((P[:, 2] < -0.4) * 1.0, SUIE * 0.8, 0.0, 0.85)
    return C


# ------------------------------------------------------------------ PROGRAMME
def normale(h, K):
    gy, gx = np.gradient(h.astype(np.float32))
    n = np.stack([-gx * K, -gy * K, np.ones_like(gx)], -1)
    n[..., :2] = np.clip(n[..., :2], -1.6, 1.6)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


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


def peindre(dossier=ICI):
    t0 = time.time()
    ch = lambda n: os.path.join(ICI, "_cache", n)
    D = np.load(ch("geo.npz"))
    P, N, M, Q, K = rasteriser(D)
    plein = M >= 0
    ao, ar = np.load(ch("ombre.npy")).astype(np.float32) / 255, np.load(ch("arete.npy")).astype(np.float32) / 255
    print("  rasterisé en %.1f s, atlas rempli à %.0f %%" % (time.time() - t0, 100 * plein.mean()), flush=True)
    # les texels du bord que Cycles n'a pas cuits valent 1 : on y étale la valeur voisine
    for a in (ao, ar):
        n = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1) + np.roll(a, (1, 1), (0, 1)) + np.roll(a, (-1, -1), (0, 1))
             + np.roll(a, (1, -1), (0, 1)) + np.roll(a, (-1, 1), (0, 1))) / 9
        a[...] = n                                                                   # et on efface le grain de la cuisson
    c, m, r, h, e = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32), np.zeros((RES, RES), np.float32), np.zeros((RES, RES), np.float32)
    for k, f in ((LAME, p_lame), (FONTE, p_fonte), (LAITON, p_laiton), (ROUGE, p_rouge), (ACIER, p_acier), (BOIS, p_bois), (CHARBON, p_charbon)):
        i = np.nonzero(M == k)
        args = (P[i], N[i], ao[i], ar[i], 0.8 / float(np.median(K[i])))
        C = f(*args, Q[i]) if k == ACIER else f(*args)
        c[i], m[i], r[i], h[i], e[i] = C.c, C.m, C.r, C.h, C.e
        print("  matière %d : %d texels, %.1f s" % (k, len(i[0]), time.time() - t0), flush=True)
    i = np.nonzero(M == FOYER)
    c[i], m[i], r[i], e[i] = rgb(204, 70, 16), 0.0, 0.7, 0.0
    large = plein.copy()
    etaler([c, m, r, h, e, K], large, 6)
    for _ in range(6):
        large |= np.roll(large, 1, 0) | np.roll(large, -1, 0) | np.roll(large, 1, 1) | np.roll(large, -1, 1)
    for a in (c, m, r):
        combler(a, large)
    # pièges de Roblox : rugosité jamais sous 0,32 ; un vrai métal jamais plus sombre que 85
    r = np.clip(r, 0.32, 1)
    s = m > 0.86
    k = c.max(-1)
    z = s & (k < 86 / 255)
    c[z] *= (86 / 255 / np.maximum(k[z], 1e-3))[:, None]
    n = normale(h, K)
    n[M < 0] = (0.5, 0.5, 1.0)
    # au bord d'un dessin, la pente serait fausse : on l'aplanit
    bord = plein & ~(np.roll(plein, 1, 0) & np.roll(plein, -1, 0) & np.roll(plein, 1, 1) & np.roll(plein, -1, 1))
    n[bord] = (0.5, 0.5, 1.0)
    for nom, a in (("Couleur", c), ("Metal", m), ("Rugosite", r), ("Normale", n), ("Emissif", e)):
        ecrire(a, os.path.join(dossier, "LastTrain_%s.png" % nom))
    print("PEINT en %.1f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    peindre()
