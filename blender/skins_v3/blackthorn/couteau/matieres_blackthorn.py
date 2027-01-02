# -*- coding: utf-8 -*-
"""
BLACKTHORN : LES MATIÈRES, en numpy. Module commun au couteau et au Sheriff assorti : rien ici ne connaît la forme du couteau.
Chaque fonction reçoit les points à peindre (coordonnées en STUDS, prises sur le modèle, pas dans l'atlas) et rend une Couche :
  c (n, 3) couleur 0-1 sRGB, m (n) métal, r (n) rugosité, h (n) relief en studs (carte de relief : peindre_blackthorn.normale(h, px par stud)).

  acier_noirci(l, t, ao, ar, V)   l = le long du brossé, t = en travers ; plat de lame, flancs du canon, barillet
  biseau_clair(l, f, ao, V)       l = le long du tranchant, f = 0 à l'arête haute .. 1 au fil ; renvoie aussi le masque « fil »
  noir_mat(P, ao, ar, V)          garde, pommeau, carcasse : P (n, 3) en studs
  micarta(l, t, x, ao, ar, V)     l = le long de la crosse, t = en travers (déroulé), x = la profondeur (les couches de toile font des courbes de niveau)
  boulon(p, q, face, ao, V)       p, q = depuis le centre de la tête, en fraction du rayon (p le long de la fente)
  marque (formes_blackthorn.marque_encre) puis graver(C, encre, V)
V = une palette : BASE, ou {**BASE, **palettes_blackthorn.COULEURS[nom]["peinture"]}.
ao : 1 = dégagé, 0 = au fond d'un creux ; ar : 1 = arête vive (cuire_blackthorn.py).
"""
import math
import numpy as np


def rgb(c):
    return np.array(c, np.float32) / 255


def doux(x, a, b):
    t = np.clip((np.asarray(x, np.float32) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bande(x, a, b, aa):
    return doux(x, a - aa, a + aa) * (1 - doux(x, b - aa, b + aa))


# ------------------------------------------------------------------ PALETTE (DA §2, mesurée sur la photo, ajustée sur image à la taille du jeu)
BASE = dict(
    plat=(68, 70, 75), plat_clair=(98, 101, 107), plat_sombre=(48, 49, 53), eclat=(138, 141, 147), metal_plat=0.45, rug_plat=0.43,
    biseau_haut=(90, 90, 94), biseau=(170, 171, 175), biseau_bas=(190, 191, 194), fil=(226, 228, 230), metal_biseau=0.42, rug_biseau=0.37,
    contre=(186, 188, 192), dent=(118, 120, 125), dent_pic=(178, 180, 185), gorge_clair=(196, 198, 203), gorge_sombre=(52, 53, 58), tranche=(92, 94, 99), plongee=(146, 148, 153), marque=(134, 136, 142),
    noir=(54, 56, 60), noir_arete=(136, 139, 145), noir_creux=(26, 27, 30), metal_noir=0.35, rug_noir=0.50,
    micarta=(119, 129, 114), micarta_creux=(69, 78, 69), micarta_arete=(158, 166, 149), micarta_fil=(136, 146, 129), rug_micarta=0.74,
    soie=(84, 86, 91), soie_arete=(146, 149, 154),
    boulon=(78, 80, 86), boulon_arete=(150, 153, 160), boulon_creux=(24, 25, 28), metal_boulon=0.60,
    manche="toile", lame="noircie", brosse=1.0)


# ------------------------------------------------------------------ bruit
_G = {}


def bruit(X, Y, g=0):
    if g not in _G:
        _G[g] = np.random.default_rng(1700 + g).random((256, 256)).astype(np.float32)
    T = _G[g]
    X, Y = np.asarray(X, np.float32), np.asarray(Y, np.float32)
    i, j = np.floor(X).astype(np.int32), np.floor(Y).astype(np.int32)
    u, v = X - i, Y - j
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

    def melange(s, o, t):
        """passe à la couche o là où t = 1"""
        t = np.clip(t, 0, 1).astype(np.float32)
        s.c += (o.c - s.c) * t[:, None]
        for k in "mrh":
            setattr(s, k, getattr(s, k) + (getattr(o, k) - getattr(s, k)) * t)
        return s


def rayures(a, b, zone, graine, n, long_, l, pente=0.12):
    """n rayures fines au hasard dans zone = (a0, a1, b0, b1)"""
    rng = np.random.default_rng(graine)
    r = np.zeros(len(a), np.float32)
    for _ in range(n):
        p = (rng.uniform(*zone[:2]), rng.uniform(*zone[2:]))
        an, L = rng.normal(pente, 0.40), long_ * rng.uniform(0.3, 1)
        c, s = math.cos(an), math.sin(an)
        u, w = (a - p[0]) * c + (b - p[1]) * s, (a - p[0]) * -s + (b - p[1]) * c
        r = np.maximum(r, (np.abs(u) < L / 2) * (1 - doux(np.abs(w + 0.03 * u * u / L), l, l * 2.4)) * rng.uniform(0.3, 1) * (1 - (2 * u / L) ** 2).clip(0, 1))
    return r


# ------------------------------------------------------------------ L'ACIER NOIRCI, usé
TREMPE = ((206, 168, 92), (164, 84, 74), (118, 58, 128), (58, 62, 150), (54, 104, 170), (72, 84, 104))      # couleurs de revenu, du fil vers le dos


def acier_noirci(l, t, ao, ar, V, usure=None):
    """plat de lame : bain noir un peu passé, brossé dans la longueur, nuages gris ; usure (0 à 1) : où le noir est parti (arêtes, frottements)"""
    n = len(l)
    C = Couche(n, rgb(V["plat"]), V["metal_plat"], V["rug_plat"])
    b = V["brosse"]
    s = 0.45 * (bruit(l * 2.6, t * 620, 1) - 0.5) + 0.15 * (bruit(l * 1.3 + 3, t * 210, 2) - 0.5) + 0.36 * (bruit(l * 5.5, t * 900, 4) - 0.5)
    nu = fbm(l * 5.5, t * 15, 4, 6)
    C.pose(0.85 * doux(nu, 0.50, 0.74), rgb(V["plat_clair"]))
    C.pose(0.60 * (1 - doux(nu, 0.28, 0.48)), rgb(V["plat_sombre"]))
    C.c *= (1 + 0.34 * b * s)[:, None]
    C.r += 0.10 * b * s + 0.06 * (nu - 0.5)
    C.h = 0.00026 * b * s
    if V["lame"] == "grenaillee":                    # microbillée : un grain mat, sans direction
        g = bruit(l * 430, t * 430, 8) - 0.5
        C.c *= (1 + 0.13 * g)[:, None]
        C.h += 0.00020 * g
    if usure is not None:
        g = fbm(l * 46, t * 60, 3, 12)
        C.pose(doux(usure + 0.55 * (g - 0.5), 0.42, 0.70) * 0.85, rgb(V["eclat"]), min(V["metal_plat"] + 0.2, 0.85), V["rug_plat"] - 0.04)
    C.pose(0.55 * (1 - doux(ao, 0.15, 0.75)), rgb(V["plat_sombre"]) * 0.75, None, 0.52)
    return C


def trempe(C, k, l, t, force=0.9, teintes=TREMPE):
    """les couleurs de revenu : k = 0 au fil .. 1 au dos, ondulé par la chaleur"""
    k = np.clip(k + 0.16 * (fbm(l * 4.2, t * 6, 3, 15) - 0.5) + 0.05 * np.sin(l * 9), 0, 1)
    x = np.linspace(0, 1, len(teintes))
    c = np.stack([np.interp(k, x, [q[i] / 255 for q in teintes]) for i in range(3)], 1)
    lum = C.c.mean(1, keepdims=True) / 0.36
    C.c += (np.clip(c * np.clip(lum, 0.45, 1.5), 0, 1) - C.c) * force
    return C


def biseau_clair(l, f, ao, V):
    """le grand biseau : sombre contre l'arête haute, clair vers le fil ; meulé en travers"""
    n = len(l)
    q = l + 0.020 * f
    s = 0.50 * (bruit(q * 150, f * 1.6, 21) - 0.5) + 0.34 * (bruit(q * 390, f * 2.6, 22) - 0.5) + 0.30 * (bruit(q * 46, f * 1.2 + 4, 23) - 0.5)
    k = np.clip(f + 0.16 * s, 0, 1)
    c = rgb(V["biseau_haut"]) + (rgb(V["biseau"]) - rgb(V["biseau_haut"])) * doux(k, 0.03, 0.38)[:, None]
    c = c + (rgb(V["biseau_bas"]) - rgb(V["biseau"])) * doux(k, 0.35, 0.90)[:, None]
    C = Couche(n, (0, 0, 0), V["metal_biseau"], V["rug_biseau"])
    C.c = (c * (1 + 0.20 * s)[:, None]).astype(np.float32)
    C.r += 0.09 * s
    C.h = 0.00030 * s
    return C


# ------------------------------------------------------------------ LE NOIR MAT des pièces massives
def noir_mat(P, ao, ar, V, frotte=None):
    """garde, pommeau, carcasse : acier bruni mat, grain fin ; les arêtes frottées sont grises ; frotte (0 à 1) : usure en plus"""
    C = Couche(len(P), rgb(V["noir"]), V["metal_noir"], V["rug_noir"])
    g, n = vol(P, 330, 2, 31), vol(P, 13, 3, 35)
    C.c *= (1 + 0.14 * (g - 0.5) + 0.36 * (n - 0.5))[:, None]
    C.r += 0.07 * (g - 0.5) + 0.08 * (n - 0.5)
    C.h = 0.00013 * g
    C.pose(0.75 * (1 - doux(ao, 0.10, 0.70)), rgb(V["noir_creux"]), None, 0.58)
    u = ar if frotte is None else np.maximum(ar, frotte)
    k = vol(P, 60, 3, 39)
    C.pose(0.85 * doux(u + 0.50 * (k - 0.5), 0.34, 0.80), rgb(V["noir_arete"]), min(V["metal_noir"] + 0.25, 0.8), V["rug_noir"] - 0.10)
    return C


# ------------------------------------------------------------------ LA TOILE DE MICARTA (ou le bois)
FIL_TOILE = 0.0078                                   # un fil de la toile, en studs


def micarta(l, t, x, ao, ar, V):
    """toile prise dans la résine, poncée : le tissage se voit, les couches font des courbes de niveau là où le manche s'arrondit"""
    if V["manche"] == "bois":
        return bois(l, t, x, ao, ar, V)
    n = len(l)
    C = Couche(n, rgb(V["micarta"]), 0.0, V["rug_micarta"])
    w1, w2 = fbm(l * 7, t * 7, 2, 41) - 0.5, fbm(l * 7 + 9, t * 7 + 4, 2, 43) - 0.5
    a = math.radians(38)
    p = ((l + 0.006 * w1) * math.cos(a) + (t + 0.006 * w2) * math.sin(a)) / FIL_TOILE
    q = (-(l + 0.006 * w1) * math.sin(a) + (t + 0.006 * w2) * math.cos(a)) / FIL_TOILE
    i, j = np.floor(p).astype(np.int32), np.floor(q).astype(np.int32)
    dessus = ((i + j) & 1) == 0
    rond = np.where(dessus, np.abs(np.sin(np.pi * p)) ** 0.6 * (0.72 + 0.28 * np.abs(np.sin(np.pi * q))), np.abs(np.sin(np.pi * q)) ** 0.6 * (0.72 + 0.28 * np.abs(np.sin(np.pi * p))))
    ton = np.where(dessus, bruit(i * 1.0, j * 0.13 + 0.5, 45), bruit(j * 1.0, i * 0.13 + 0.5, 46)) - 0.5
    C.c += (rgb(V["micarta_fil"]) - C.c) * (0.70 * doux(rond, 0.45, 0.95) * (0.65 + 0.7 * (ton + 0.5)))[:, None]
    C.c *= (1 - 0.13 * (1 - doux(rond, 0.08, 0.50)) + 0.09 * ton)[:, None]
    C.h = 0.00024 * rond
    couche = np.asarray(x) / 0.0052 + 0.9 * (fbm(l * 5, t * 8, 3, 48) - 0.5)
    C.c *= (1 - 0.030 * doux(np.abs(couche - np.round(couche)), 0.30, 0.46))[:, None]
    nu = fbm(l * 5.0, t * 8.5, 4, 51)
    C.c *= (1 + 0.26 * (nu - 0.5))[:, None]
    C.r += 0.08 * (nu - 0.5) - 0.05 * doux(rond, 0.5, 0.9)
    C.pose(0.85 * (1 - doux(ao, 0.12, 0.82)), rgb(V["micarta_creux"]), None, 0.80)
    C.pose(0.80 * doux(ar + 0.35 * (fbm(l * 40, t * 40, 2, 53) - 0.5), 0.22, 0.75), rgb(V["micarta_arete"]), None, V["rug_micarta"] - 0.06)
    return C


def bois(l, t, x, ao, ar, V):
    """bois rouge verni : veines longues, pores, vernis satiné"""
    n = len(l)
    C = Couche(n, rgb(V["micarta"]), 0.0, V["rug_micarta"])
    k = t + 0.05 * np.asarray(x) + 0.018 * fbm(l * 2.0, t * 8, 3, 61)
    a, b, p = bruit(l * 0.9, k * 105, 62), bruit(l * 2.2, k * 260, 63), bruit(l * 8, k * 600, 64)
    C.pose(doux(a, 0.42, 0.90) * 0.62, rgb(V["bois_clair"]))
    C.pose(doux(1 - b, 0.50, 0.90) * 0.62, rgb(V["bois_sombre"]))
    C.pose(doux(p, 0.74, 0.90) * 0.45, rgb(V["bois_sombre"]))
    C.r += 0.08 * (b - 0.5)
    C.h = -0.0006 * doux(p, 0.70, 0.92) + 0.0002 * b
    C.pose(0.80 * (1 - doux(ao, 0.12, 0.80)), rgb(V["micarta_creux"]), None, V["rug_micarta"] + 0.08)
    C.pose(0.55 * doux(ar + 0.3 * (b - 0.5), 0.25, 0.80), rgb(V["micarta_arete"]), None, V["rug_micarta"] - 0.04)
    return C


# ------------------------------------------------------------------ BOULONS, MARQUE
def boulon(p, q, face, ao, V):
    """tête bombée à fente ; face : |normale| vers l'oeil (1 = à plat)"""
    r, a = np.hypot(p, q), np.arctan2(q, p)
    C = Couche(len(p), rgb(V["boulon"]), V["metal_boulon"], 0.40)
    s = bruit(r * 46, a * 1.3 + 9, 71) - 0.5         # tournée : stries concentriques
    C.c *= (1 + 0.22 * s)[:, None]
    C.r += 0.08 * s
    C.h = 0.00022 * s
    C.pose(0.85 * bande(r, 0.58, 0.72, 0.04) + 0.9 * doux(r, 0.84, 0.92) * (face > 0.15), rgb(V["boulon_arete"]), None, 0.35)
    C.pose((np.abs(q) < 0.165) * (np.abs(p) < 0.60) * 1.0, rgb(V["boulon_creux"]), 0.4, 0.60)
    C.pose(0.5 * bande(np.abs(q), 0.165, 0.235, 0.02) * (np.abs(p) < 0.58), rgb(V["boulon_arete"]), None, 0.36)
    C.pose((face < 0.15) * 1.0, rgb(V["boulon_creux"]) * 1.6, 0.5, 0.5)
    return C


def graver(C, encre, V, profondeur=0.0011, pente=None):
    """l'encre (0 à 1) d'un dessin gravé au burin : métal nu au fond, bords qui accrochent la lumière. pente (-1 à 1) : le bord tourné vers le jour
    (positif, clair) ou vers l'ombre (négatif, foncé) ; c'est elle qui fait lire un creux, pas un autocollant"""
    C.pose(0.90 * encre, rgb(V["marque"]), min(V["metal_plat"] + 0.1, 0.85), 0.42)
    if pente is not None:
        C.pose(0.85 * np.clip(-pente, 0, 1), rgb(V["plat_sombre"]) * 0.6, None, 0.5)
        C.pose(0.80 * np.clip(pente, 0, 1), rgb(V["fil"]), None, 0.36)
    C.h -= profondeur * encre
    return C
