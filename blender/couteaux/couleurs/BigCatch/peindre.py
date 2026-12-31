# -*- coding: utf-8 -*-
"""
SIX SHOTS, BIG CATCH (id BigCatch) : LES 4 COULEURS. Copie de blender/couteaux/bigcatch/peindre_bigcatch.py où toutes les teintes viennent
d'une palette P (palettes.py), avec un crochet P["flanc"] pour les rayures et les bandes propres à un poisson. Même atlas, même relief.
  python -I -B peindre.py [FireTiger Bobber Bluegill RainbowTrout]   peint et livre <id>_Couleur.png (1024), et la carte métal si P["metal_a_elle"]
  python -I -B peindre.py verif                                      la palette « base » doit redonner les cartes d'origine
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.path.dirname(ICI), os.path.join(os.path.dirname(os.path.dirname(ICI)), "bigcatch")]
import commun_couleurs as Co
import formes_bigcatch as Fo
from formes_bigcatch import doux

RES = 2048
EV = {"queue": (0.50, 0.24), "ventrale": (0.42, 0.17), "dorsale": (0.42, 0.13)}     # (u, v) = 1 -> studs dans l'atlas
# ------------------------------------------------------------------ ATLAS : nom -> (x, y, densité, a0, a1, b0, b1)
DC, DL = 1180, 1150
ILES = {
    "corpsA": (2, 2, DC, 0, 0.941, 0, 0.4235),            # flanc côté oeil du joueur : a = du museau à la queue, b = du ventre au dos
    "corpsB": (2, 506, DC, 0, 0.941, 0, 0.4235),          # l'autre flanc
    "lame": (2, 1010, DL, -2.115, -0.565, 0.030, 0.600),  # a = y, b = z
    "anneau": (2, 1670, 850, 0, 1.18, 0, 0.36),           # a = autour de l'anneau, b = autour du jonc
    "queue": (1118, 2, 1000, 0, 0.50, 0, 0.24),
    "ventrale": (1118, 246, 1000, 0, 0.42, 0, 0.17),
    "dorsale": (1118, 420, 1000, 0, 0.42, 0, 0.13),
    "virole": (1118, 554, 1000, 0, 0.62, 0, 0.09),
    "oeil": (1318, 650, 2000, -0.082, 0.082, -0.082, 0.082),
    "bavette": (1652, 650, 1000, 0, 0.20, 0, 0.33),
    "tete": (1624, 2, 1500, -0.050, 0.050, -0.050, 0.050),
    "bouche": (1624, 160, 600, 0, 0.2, 0, 0.2),
}


def taille(nom):
    x, y, d, a0, a1, b0, b1 = ILES[nom]
    return int(round((a1 - a0) * d)), int(round((b1 - b0) * d))


def uv(nom, a, b):
    x, y, d, a0, a1, b0, b1 = ILES[nom]
    return ((x + (a - a0) * d) / RES, (y + (b - b0) * d) / RES)


def plan(nom):
    """(A, B) : la place de chaque texel sur sa surface (ligne 0 = bas)"""
    x, y, d, a0, a1, b0, b1 = ILES[nom]
    w, h = taille(nom)
    U, V = np.meshgrid((np.arange(w) + 0.5) / d, (np.arange(h) + 0.5) / d)
    return U + a0, V + b0


# ------------------------------------------------------------------ outils
def rgb(*c):
    return np.array(c, np.float32) / 255


def mel(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


_G = {}


def bruit(X, Y, g=0):
    """bruit de valeur lisse, une case = une unité, 0..1"""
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


def cellules(X, Y, g=0):
    """Voronoï : (distance au bord entre deux cellules)"""
    r = np.random.default_rng(1300 + g).random((64, 64, 2)).astype(np.float32)
    i, j = np.floor(X).astype(np.int32), np.floor(Y).astype(np.int32)
    d1, d2 = np.full(X.shape, 9.0, np.float32), np.full(X.shape, 9.0, np.float32)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            q = r[(i + a) & 63, (j + b) & 63]
            d = np.hypot(i + a + q[..., 0] - X, j + b + q[..., 1] - Y)
            m = d < d1
            d2 = np.where(m, d1, np.minimum(d2, d))
            d1 = np.where(m, d, d1)
    return d2 - d1


class Couche:
    """couleur, métal, rugosité, hauteur (studs) d'un rectangle"""

    def __init__(s, forme, c=(0, 0, 0), m=0.0, r=0.45):
        s.c = np.zeros(forme + (3,), np.float32)
        s.c[:] = c
        s.m, s.r, s.h = np.full(forme, m, np.float32), np.full(forme, r, np.float32), np.zeros(forme, np.float32)
        s.fy = 1.0                                  # étirement de b sur la vraie surface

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


# ------------------------------------------------------------------ PALETTE (DA §2.3, ajustée sur image)
P = {}                                              # la palette en cours (palettes.py)


def ecailles(S, q, pas=0.066, n=6.6):
    """écailles en tuiles, couchées vers la queue. Renvoie (r : 0 au centre, 1 au bord ; parité ; place dans la tuile 0..1 ; identité)"""
    X, Y = S / pas, q * n
    k0 = np.floor(X).astype(int)
    r, par, pl, ident = np.full(S.shape, 9.0), np.zeros(S.shape), np.zeros(S.shape), np.zeros(S.shape, int)
    for dk in (-1, 0, 1):
        k = k0 + dk
        y = Y + 0.5 * (k % 2)
        j = np.floor(y)
        dx, dy = (X - k) / 1.18, (y - j - 0.5) / 0.60
        d = np.hypot(dx, dy)
        z = (r > 1) & (d <= 1) & (dx > -0.6)
        r = np.where(z, d, r)
        par = np.where(z, (j + k // 2) % 2, par)
        pl = np.where(z, X - k, pl)
        ident = np.where(z, (k * 31 + j.astype(int) * 7), ident)
    return r.astype(np.float32), par.astype(np.float32), pl.astype(np.float32), ident


# points rouges : (s, b, rayon) pour chaque flanc ; b = +1 ventre, -1 dos. Peu, et petits : trop gros, on lit « saucisson ».
POINTS = {"corpsA": [(0.408, 0.20, 0.0195), (0.500, 0.02, 0.0235), (0.585, 0.38, 0.0205), (0.690, 0.10, 0.0225), (0.795, 0.30, 0.0165), (0.520, -0.40, 0.0190), (0.800, -0.18, 0.0150)],
          "corpsB": [(0.415, 0.02, 0.0200), (0.505, 0.36, 0.0205), (0.590, 0.06, 0.0235), (0.690, 0.34, 0.0215), (0.775, 0.06, 0.0170), (0.480, -0.40, 0.0185), (0.700, -0.30, 0.0160)]}


def corps(nom, graine):
    S, B = plan(nom)
    s, q = np.clip(S / Fo.L_CORPS, 0, 1), np.clip(B / Fo.H_PEAU, 0, 1)
    th = Fo.th_de(q)
    b = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** Fo.EXPO
    lv, ld = Fo.L_VENTRE(s), Fo.L_DOS(s)
    larg = np.where(b > 0, lv, ld)                   # demi-largeur vraie
    aa = 0.8 / ILES[nom][2]
    C = Couche(S.shape, P["ventre"], 0.0, P["vernis"])
    C.fy = (lv + ld) / 0.32
    n1, n2 = fbm(S * 7, B * 7, 4, graine), fbm(S * 26, B * 26, 3, graine + 5)
    flou_ = 0.10 * (n1 - 0.5) + 0.05 * (n2 - 0.5)     # le bord d'un passage d'aérographe n'est jamais droit
    v = b + flou_
    # --- dégradé d'aérographe : crème, argent verdi, vert, vert profond
    C.pose(1 - doux(v, 0.44, 0.74), P["argent"])
    C.pose(1 - doux(v, -0.20, 0.22), P["flanc_h"])
    C.pose(1 - doux(v, -0.62, -0.28), P["dos"])
    C.pose(1 - doux(v, -0.95, -0.66), P["nuit"])
    # gorge et bas du ventre chauffés à l'orange
    C.pose(P["gorge_f"] * 0.75 * doux(v, 0.42, 0.80) * np.exp(-((s - 0.335) / 0.075) ** 2), P["gorge"])
    C.pose(P["gorge_f"] * 0.55 * doux(v, 0.55, 0.90) * np.exp(-((s - 0.74) / 0.11) ** 2), P["gorge"])
    # --- vermicules olive du dos
    # (même tirage sur les deux flancs : les motifs se referment en miroir sur les coutures du dos et du ventre)
    w = np.abs(fbm(S * 17 + 3 * fbm(S * 7, B * 7, 4, 900), B * 17, 2, 911) - 0.5)
    C.pose(P["verm_f"] * (1 - doux(w, 0.022, 0.050)) * (1 - doux(v, -0.42, -0.24)) * doux(s, 0.05, 0.12), P["verm"])
    # --- écailles au pochoir
    r, par, pl, ide = ecailles(S, q)
    ouie = 0.318 - 0.115 * np.abs((q - 0.40) / 0.42) ** 2.2        # le bord de l'ouïe
    zone = doux(s, ouie + 0.020, ouie + 0.060) * doux(v, -0.70, -0.46) * (1 - doux(v, 0.62, 0.84)) * (1 - doux(s, 0.90, 0.95))
    alea = (np.sin(ide * 12.9898) * 43758.5453) % 1.0
    arg = mel(np.broadcast_to(P["ec_a"][0], C.c.shape), P["ec_a"][1], doux(r, 0.30, 0.75))
    ver = mel(np.broadcast_to(P["ec_b"][0], C.c.shape), P["ec_b"][1], doux(r, 0.30, 0.78))
    base = C.c.copy()
    c = mel(arg, ver, par)
    c = c * (0.93 + 0.14 * alea)[..., None]
    c = mel(c, base, np.full(s.shape, 0.12))
    c = mel(c, c * P["ec_haut"], 1 - doux(v, -0.55, -0.05))    # les écailles du haut sont plus sombres
    filet = doux(r, 0.84, 0.93)
    c = mel(c, P["ec_filet"], P["filet_f"] * filet)
    C.c = mel(C.c, c, zone)
    C.m = C.m + zone * (1 - filet) * np.where(par > 0.5, P["ec_m"][0], P["ec_m"][1])
    C.r = C.r + zone * (0.37 - C.r)
    pente = np.where(par > 0.5, 1.0, -1.0) * 0.20
    C.h += zone * (pente * (pl - 0.5) * 0.066 * (1 - doux(r, 0.80, 1.0)) + 0.0016 * (1 - doux(r, 0.80, 0.98)))
    if P["flanc"]:
        P["flanc"](C, dict(s=s, b=b, v=v, q=q, larg=larg, zone=zone, filet=filet, r=r, par=par, ouie=ouie, nom=nom, graine=graine, S=S, B=B, L=Fo.L_CORPS))
    # --- tête : joue, ouïe
    tete = 1 - doux(s, ouie - 0.004, ouie + 0.004)
    joue = tete * doux(v, -0.42, -0.10) * (1 - doux(v, 0.50, 0.80))
    C.pose(0.55 * joue, P["joue"], P["joue_m"], 0.40)
    C.pose(0.85 * tete * np.exp(-((s - ouie + 0.026) / 0.016) ** 2) * doux(v, -0.55, -0.25) * (1 - doux(v, 0.80, 0.98)), P["croissant"], 0.0)       # croissant orange
    e = (s - ouie) * Fo.L_CORPS
    creux = np.exp(-(np.maximum(e, 0) / 0.016) ** 2) * (e > -0.004) * (1 - doux(v, 0.90, 1.0)) * doux(v, -0.88, -0.66)
    C.pose(0.92 * creux, P["encre"], 0.0)
    C.h += 0.0075 * doux(-e, -0.006, 0.004) * doux(v, -0.95, -0.6)
    e2 = (s - ouie + 0.082) * Fo.L_CORPS                             # le pli de la joue
    pli = np.exp(-(e2 / 0.0040) ** 2) * doux(v, -0.05, 0.10) * (1 - doux(v, 0.62, 0.80))
    C.pose(0.6 * pli, P["pli"], 0.0)
    C.h -= 0.0022 * pli
    # --- lèvres : liseré rouge le long de la bouche, trait noir au coin
    db = np.abs(b) * larg
    ouv = 1 - doux(s, Fo.S_BOUCHE - 0.004, Fo.S_BOUCHE + 0.016)
    lev = (1 - doux(db, 0.019 - aa, 0.019 + aa)) * ouv
    C.pose(lev, P["levre"], 0.0, P["vernis"])
    C.pose((1 - doux(np.abs(db - 0.0215), 0.0015, 0.0035)) * ouv, P["encre"], 0.0)
    trait = (1 - doux(db, 0.0030, 0.0065)) * doux(s, Fo.S_BOUCHE - 0.004, Fo.S_BOUCHE + 0.002) * (1 - doux(s, 0.128, 0.142))
    C.pose(trait, P["encre"], 0.0)
    C.h -= 0.003 * trait
    C.h += 0.003 * lev
    # narine
    dn = np.hypot((s - 0.062) * Fo.L_CORPS, (b + 0.55) * larg)
    C.pose(1 - doux(dn, 0.0075, 0.0105), P["encre"], 0.0)
    C.h -= 0.003 * (1 - doux(dn, 0.004, 0.011))
    # --- autour de l'oeil : cerne sombre, halo clair
    so, bo = Fo.flanc(*Fo.OEIL)
    do = np.hypot((s - so) * Fo.L_CORPS, (b - bo) * larg)
    R = Fo.R_OEIL * 1.22
    C.pose(0.80 * np.exp(-((do - R - 0.014) / 0.011) ** 2), P["cerne"], 0.0)
    C.pose(1 - doux(do, R + 0.003, R + 0.009), P["encre"], 0.0)
    # --- points rouges cerclés de crème, au pinceau (bord un peu irrégulier, coups visibles)
    for i, (ps, pb, pr) in enumerate(POINTS[nom]):
        pr = pr * P["pt_taille"]
        ds, dl = (s - ps) * Fo.L_CORPS, (b - pb) * larg
        d = np.hypot(ds, dl)
        if P["pt"] is not None:
            an = np.arctan2(dl, ds)
            rr = pr * (1 + 0.030 * np.sin(2 * an + i * 1.7) + 0.022 * np.sin(5 * an + i))
            z = d < pr * 1.8
            hal = (1 - doux(d, rr * 1.28 - aa, rr * 1.28 + 2 * aa)) * z
            if P["pt_halo"] is not None:
                C.pose(hal, P["pt_halo"], P["pt_m"], P["vernis"])
            C.h += (0.0010 - C.h * 0.9) * hal
            t = (1 - doux(d, rr - aa, rr + aa)) * z
            coup = bruit(ds * 60 + dl * 40, (dl * 40 - ds * 60) * 2.2, graine + 20 + i)
            C.pose(t, P["pt"], P["pt_m"], P["vernis"])
            C.pose(0.55 * t * (1 - doux(np.hypot(ds + 0.30 * rr, dl - 0.25 * rr), 0.15 * rr, 0.75 * rr)), P["pt_c"])
            C.h += t * (0.0022 * np.sqrt(np.clip(1 - (d / (rr * 1.05)) ** 2, 0, 1)) + 0.0010 + 0.0004 * coup)
    # --- l'épaisseur du vernis : un filet de lumière doux le long du flanc
    lum = np.exp(-((b - 0.56 + 0.06 * np.sin(s * 9)) / 0.050) ** 2) * doux(s, 0.36, 0.44) * (1 - doux(s, 0.80, 0.90)) * doux(fbm(S * 5, B * 3, 2, graine + 40), 0.34, 0.50)
    C.pose(0.34 * lum, P["lum"])
    # --- craquelures d'âge près de la nageoire du ventre
    f = cellules(S * 34, B * 34 * 1.0, 920)
    ou = np.exp(-((s - 0.55) / 0.13) ** 2) * doux(v, 0.50, 0.80)
    k = (1 - doux(f, 0.02, 0.07)) * ou
    C.pose(0.40 * k, P["craque"])
    C.h -= 0.0006 * k
    # --- usure : la peinture partie jusqu'au laiton, sur l'arête du dos et au bout du museau
    us = fbm(S * 24, B * 30, 4, 930)
    ar = doux(q, 0.945, 0.990) * doux(us, 0.50, 0.64) * doux(s, 0.10, 0.20)
    ar = np.maximum(ar, (1 - doux(s, 0.006, 0.030)) * doux(us, 0.40, 0.52))
    bordure = doux(ar, 0.05, 0.35) - doux(ar, 0.45, 0.65)
    C.pose(bordure, P["sous"], 0.0)                         # la sous-couche
    t = doux(ar, 0.45, 0.65)
    C.pose(t, P["use"], 1.0, 0.42)
    C.h -= 0.0014 * doux(ar, 0.25, 0.5)
    return C


# ------------------------------------------------------------------ NAGEOIRES : orange de truite, trait noir, bord crème
def nageoire(nom, graine, rayons, meneur=True):
    A, B = plan(nom)
    la, lo = getattr(Fo, nom.upper()).taille()
    u, v = np.clip(A / EV[nom][0], 0, 1), np.clip(B / EV[nom][1], 0, 1)
    C = Couche(A.shape, P["nag"], 0.0, 0.42)
    C.fy = 1.0
    n = fbm(u * 6, v * 6, 4, graine)
    C.pose(0.85 * (1 - doux(v, 0.05, 0.60)), P["nag_b1"])
    C.pose(0.7 * (1 - doux(v, 0.0, 0.25)), P["nag_b2"])
    # rayons : creux sombres entre des côtes claires
    ph = u * rayons + 0.06 * np.sin(v * 9 + u * 20)
    c = np.abs(ph - np.floor(ph) - 0.5) * 2                          # 0 au milieu de la côte, 1 au creux
    ray = doux(c, 0.52, 0.92) * doux(v, 0.10, 0.30)
    C.pose(0.70 * ray, P["nag_ray"])
    C.pose(0.30 * (1 - doux(c, 0.0, 0.4)) * doux(v, 0.35, 0.6), P["nag_c"])
    if P["nageoire"]:
        P["nageoire"](C, dict(u=u, v=v, la=la, lo=lo, nom=nom, graine=graine))
    cote = 0.0045 * (1 - c ** 2) * doux(v, 0.06, 0.3)
    # bord crème puis trait noir, le long du bord d'attaque
    if nom == "queue":
        d = (1 - v) * lo
        lc, ln = 0.024, 0.016
    else:
        d = np.minimum((1 - v) * lo + 0.10 * doux(u, 0.60, 0.72), u * la * 0.8 + 0.010)     # la pointe garde son bord crème
        lc, ln = 0.024, 0.017
    d = d + 0.003 * (n - 0.5)
    C.h += cote * doux(d, lc + ln - 0.002, lc + ln + 0.014)          # le bord peint est lisse, les côtes meurent avant
    C.pose(1 - doux(d, lc + ln - 0.002, lc + ln + 0.002), P["nag_trait"], 0.0)
    C.pose(1 - doux(d, lc - 0.0015, lc + 0.0015), P["nag_bord"], 0.0)
    C.c *= (0.94 + 0.12 * n)[..., None]
    return C


# ------------------------------------------------------------------ LA LAME
def brosse(A, B, graine, long=2.2, fin=330):
    """stries d'acier brossé le long de A"""
    return 0.55 * bruit(A * long, B * fin, graine) + 0.30 * bruit(A * long * 3, B * fin * 0.45, graine + 1) + 0.15 * bruit(A * 1.1, B * 60, graine + 2) - 0.5


def place_lame(Y, Z):
    """(t, k) : la place d'un point de la lame, t du talon à la pointe, k = distance depuis le dos"""
    y0, y1, z0, z1 = Y.min(), Y.max(), Z.min(), Z.max()
    pas = 0.0025
    gy, gz = np.arange(y0 - pas, y1 + 2 * pas, pas), np.arange(z0 - pas, z1 + 2 * pas, pas)
    P = np.stack(np.meshgrid(gy, gz), -1).reshape(-1, 2)
    T = np.linspace(0, 0.995, 420)
    O, I, d, w = Fo.lame_ligne(T)
    best_t, best = np.zeros(len(P)), np.full(len(P), 9.0)
    prec = None
    for i in range(len(T)):
        r = P - O[i]
        g = r[:, 0] * d[i, 1] - r[:, 1] * d[i, 0]
        k = r @ d[i]
        ec = np.maximum(np.maximum(-k, k - w[i]), 0)                # loin de la lame, on prend la ligne la plus proche
        if prec is not None:
            ch = (g * prec[0] <= 0)
            f = np.clip(prec[0] / np.where(np.abs(prec[0] - g) < 1e-12, 1, prec[0] - g), 0, 1)
            z = ch & (ec < best)
            best = np.where(z, ec, best)
            best_t = np.where(z, T[i - 1] + (T[i] - T[i - 1]) * f, best_t)
        prec = (g,)
    G = best_t.reshape(len(gz), len(gy))
    i, j = (Z - gz[0]) / pas, (Y - gy[0]) / pas
    i0, j0 = np.clip(i.astype(int), 0, len(gz) - 2), np.clip(j.astype(int), 0, len(gy) - 2)
    a, b = i - i0, j - j0
    t = (G[i0, j0] * (1 - a) + G[i0 + 1, j0] * a) * (1 - b) + (G[i0, j0 + 1] * (1 - a) + G[i0 + 1, j0 + 1] * a) * b
    O, I, d, w = Fo.lame_ligne(t)
    return t, np.sum((np.stack([Y, Z], -1) - O) * d, -1)


GRAVE, FILET = 42, 50                               # fond des écailles gravées ; filet sombre au pied du biseau


def rampe(x, pts):
    """gris selon x : passe en douceur par [(x, gris)...]"""
    P = np.array(pts, float)
    i = np.clip(np.searchsorted(P[:, 0], x, "right") - 1, 0, len(P) - 2)
    return P[i, 1] + (P[i + 1, 1] - P[i, 1]) * doux(x, P[i, 0], P[i + 1, 0])


def acier(g):
    """gris 0..255 -> couleur d'acier : bleuté dans les ombres, presque neutre dans les clairs"""
    g = np.clip(np.asarray(g, float), 0, 245)
    f = (1 - g / 245)[..., None]
    return ((g / 255)[..., None] * (1 + f * np.array((-0.085, 0.0, 0.125)) + (1 - f) * np.array((-0.022, 0.0, 0.034)))).astype(np.float32)


def metal_de(c):
    """un métal plus sombre que 86 est rendu noir pur par Roblox : dans les ombres peintes, le métal descend à 0,82"""
    return (0.82 + 0.18 * doux(c.max(-1), 88 / 255, 104 / 255)).astype(np.float32)


def lame():
    Y, Z = plan("lame")
    aa = 0.8 / ILES["lame"][2]
    t, k = place_lame(Y, Z)
    B = Fo.lame_bandes(t)
    A = t * 1.95                                                     # longueur le long de la courbe
    C = Couche(Y.shape, 0, 1.0, 0.42)
    s = brosse(A, k, 20)
    # --- le plat : deux pans. Chacun va du clair au sombre en travers, avec une arête vive entre les deux
    n = (k - B["ch"]) / (B["bi"] - B["ch"])                          # 0 au chanfrein du dos, 0,4 à l'arête, 1 au pied du biseau, plus de 1 sur le biseau
    g = rampe(np.clip(n, 0, 1), [(0, 152), (0.12, 138), (0.36, 98), (0.40, 94), (0.42, 88), (0.62, 106), (0.90, 142), (1, 148)])
    # le long de la courbe : le reflet peint. Sombre sous la queue, clair au milieu, une coupure franche, un éclat, sombre, clair à la pointe
    b = t + 0.15 * (n - 0.5) - 0.05 * np.clip(n * (1 - n), 0, 1)                    # les bandes traversent la lame en biais, un peu courbes
    lo = rampe(np.clip(b, 0, 1), [(0, 0.74), (0.10, 0.84), (0.30, 1.06), (0.42, 1.10), (0.53, 0.80), (0.590, 0.74), (0.603, 1.40), (0.622, 1.40), (0.634, 0.80), (0.655, 0.80), (0.668, 1.52),
                   (0.72, 1.22), (0.80, 0.90), (0.88, 0.86), (0.95, 1.15), (1, 1.2)])
    g = g * lo
    # --- écailles gravées, qui s'effacent vers la pointe : l'acier continue le poisson
    r, par, pl, ide = ecailles(A + 0.02, k / 0.36, 0.088, 4.4)
    fond = 1 - doux(t + 0.05 * (fbm(A * 9, k * 9, 3, 41) - 0.5), 0.36, 0.56)
    dans = doux(k, B["ch"] + 0.004, B["ch"] + 0.012) * (1 - doux(k, B["bi"] - 0.016, B["bi"] - 0.008))
    ec = fond * dans
    g = g * (1 + ec * (rampe(r, [(0, -0.17), (0.35, -0.08), (0.66, 0.30), (0.76, 0.26), (1, 0)])))      # chaque écaille : creux sombre, bord clair
    g = g * (1 + 0.16 * s)
    ar = np.exp(-((k - B["ar"]) / 0.0042) ** 2) * (1 - 0.85 * ec)    # l'arête des deux pans accroche la lumière
    g = g + (186 - g) * 0.75 * ar
    sil = doux(r, 0.745, 0.845) * ec                                 # sillons 1,6 fois plus larges
    if P["grave"] is None:
        g = g + (GRAVE - g) * 0.95 * sil
    C.c = acier(g)
    if P["lame"]:
        C.c = P["lame"](C.c, t, k, B, A).astype(np.float32)
    if P["grave"] is not None:                                       # gravure teintée au fond des sillons
        C.pose(0.95 * sil, P["grave"])
    C.r = 0.42 + 0.07 * s
    C.r += (0.50 - C.r) * 0.9 * sil
    C.h = 0.00035 * s - 0.0048 * sil
    C.h += ec * (1 - doux(r, 0.70, 0.90)) * np.where(par > 0.5, 1, -1) * 0.06 * (pl - 0.5) * 0.088
    # --- biseau (et ardillon) : poli, froid à son pied, clair au fil ; le reflet du plat s'y prolonge, plus doux
    bis = doux(k, B["bi"] - aa, B["bi"] + aa)
    s2 = brosse(k, A, 31, 6, 210)                                    # affûtage en travers, très fin
    kb = np.clip((k - B["bi"]) / np.maximum(B["fil"] - B["bi"], 1e-4), 0, 1)
    gb = rampe(kb, [(0, 154), (0.30, 182), (0.62, 210), (1, 226)]) * (1 + 0.34 * (np.minimum(lo, 1.12) - 1)) * (1 + 0.05 * s2)
    C.pose(bis, acier(gb), 1.0, 0.33)
    fi = np.exp(-(np.maximum(np.abs(k - B["bi"] + 0.0065) - 0.0030, 0) / 0.0026) ** 2)              # le filet sombre entre le plat et le biseau
    C.pose(0.95 * fi, acier(np.full(k.shape, FILET)), 1.0, 0.45)
    C.h -= 0.0016 * fi
    C.pose(bis * doux(k, B["fil"] - 0.012, B["fil"] - 0.007), acier(np.full(k.shape, 232)), 1.0, 0.33)
    # --- contre-tranchant : une bande claire, moins que le fil
    ct = 1 - doux(k, B["ch"] - aa, B["ch"] + aa)
    C.pose(ct, acier(182 * (1 + 0.35 * (np.minimum(lo, 1.12) - 1))), 1.0, 0.34)
    C.pose(0.75 * np.exp(-((k - B["ch"] - 0.0035) / 0.0028) ** 2), acier(np.full(k.shape, 64)), 1.0, 0.45)
    C.r = np.maximum(C.r, 0.33)
    C.m = metal_de(C.c)
    return C


# ------------------------------------------------------------------ MÉTAUX
def anneau():
    A, B = plan("anneau")
    C = Couche(A.shape, 0, 1.0, 0.36)
    k = np.clip(B / 0.36, 0, 1) * 2 * math.pi
    s = brosse(A, B, 50, 3.0, 260)
    cs = np.cos(k)                                                   # +1 dehors, -1 dans le trou
    ec = np.sign(cs) * np.abs(cs) ** 0.62
    da = (A / 1.18 * 2 * math.pi + math.pi) % (2 * math.pi) - math.pi          # angle autour de l'anneau : 0 côté poisson (bas de l'écran), +90° à gauche, 180° en haut
    # acier poli : la moitié basse reflète le sol sombre, un éclat clair en haut à gauche, un rappel étroit en bas à gauche
    g = rampe(da, [(-math.pi, 184), (-2.55, 160), (-1.95, 130), (-1.35, 102), (-0.6, 92), (0.45, 92), (0.95, 100), (1.12, 146), (1.30, 148), (1.48, 104), (1.90, 116), (2.12, 200), (2.62, 216), (math.pi, 184)])
    haut = doux(np.abs(da), 1.55, 2.3)
    # en travers du jonc : bord extérieur sombre, un trait de lumière, puis l'ombre avant le laiton
    g = g * rampe(ec, [(-1, 0.72), (-0.45, 0.72), (-0.10, 0.92), (0.16, 1.06), (0.50, 1.0), (0.72, 0.74), (1, 0.80)])
    g = g + (226 - g) * (0.30 + 0.50 * haut) * np.exp(-((ec - 0.26) / 0.085) ** 2)
    C.c = acier(g * (1 + 0.10 * s)) * P["anneau_t"]
    C.r = 0.36 + 0.05 * s
    C.m = metal_de(C.c)
    # bague intérieure de laiton, un sillon de chaque côté
    prof = (ec + 1) * (Fo.anneau_ext(Fo.A_TIGE + da) - Fo.R_INT) / 2             # distance au trou : la bague garde sa largeur près de la bouche
    lai = 1 - doux(prof, 0.0195, 0.0210)
    sil = np.exp(-((prof - 0.0228) / 0.0018) ** 2)
    n = fbm(A * 12, B * 12, 4, 55)
    C.pose(lai, P["bague"] * (0.96 + 0.10 * (n - 0.5))[..., None], 1.0, 0.36)
    C.pose(0.95 * sil, rgb(60, 54, 48), 0.6, 0.55)
    C.h -= 0.0028 * sil
    return C


def virole():
    A, B = plan("virole")
    C = Couche(A.shape, P["laiton"], 1.0, 0.36)
    d = (B - 0.045) / 0.036
    s = brosse(A, B, 60, 4.0, 300)
    C.c *= (1 + 0.10 * s)[..., None]
    g = 1 - doux(np.abs(d), 0.40, 0.46)
    C.pose(g, P["laiton_f"], 0.85, 0.46)
    # godron : petites encoches obliques dans la gorge
    ph = (A / 0.62) * 30 + d * 0.5
    c = np.abs(ph - np.floor(ph) - 0.5) * 2
    C.pose(g * (1 - doux(c, 0.35, 0.60)), P["laiton_c"], 1.0, 0.36)
    C.h += 0.003 * g * (1 - doux(c, 0.3, 0.7))
    C.pose(np.exp(-((np.abs(d) - 0.47) / 0.05) ** 2), rgb(70, 48, 22), 0.7, 0.5)
    return C


def tete():
    A, B = plan("tete")
    q = np.hypot(A, B)
    C = Couche(A.shape, P["laiton"], 1.0, 0.36)
    f = 1 - doux(np.abs(A), 0.0060, 0.0085)
    f = f * (1 - doux(q, 0.036, 0.040))
    C.pose(f, rgb(60, 40, 20), 0.6, 0.55)
    C.h -= 0.006 * f
    C.pose(0.5 * np.exp(-((q - 0.034) / 0.004) ** 2) * (1 - f), P["laiton_v"], 1.0, 0.35)
    return C


def bavette():
    """acier poli ; une rainure suit le bord ; le bout, qui racle le fond du lac, est éclairci"""
    A, B = plan("bavette")
    u, v = (A - 0.10) / 0.098, B / 0.32
    C = Couche(A.shape, 0, 1.0, 0.36)
    s = brosse(B, A, 70, 3.0, 240)
    C.c = acier(rampe(v + 0.10 * u, [(0, 92), (0.30, 104), (0.46, 164), (0.56, 170), (0.64, 116), (1, 146)]) * (1 + 0.10 * s)) * P["bavette_t"]
    g = np.exp(-((np.abs(u) - 0.72) / 0.05) ** 2) * (1 - doux(v, 0.80, 0.86)) * doux(v, 0.36, 0.42)
    C.pose(0.85 * g, acier(np.full(A.shape, 54)), 1.0, 0.45)
    C.h -= 0.003 * g
    C.pose(doux(np.maximum(np.abs(u), v), 0.88, 0.97), acier(np.full(A.shape, 190)), 1.0, 0.34)
    C.m = metal_de(C.c)
    return C


def oeil():
    """(a vers la queue, b vers le dos) : pupille en goutte, iris d'or, cerne noir, un point de lumière peint"""
    A, B = plan("oeil")
    R = Fo.R_OEIL
    q, an = np.hypot(A, B) / R, np.arctan2(B, A)
    aa = 0.012
    C = Couche(A.shape, P["encre"], 0.0, 0.34)
    fib = 0.6 * bruit(an * 14 + 50, q * 3, 80) + 0.4 * bruit(an * 34 + 90, q * 5, 81)
    iris = mel(np.broadcast_to(P["iris"][0], C.c.shape), P["iris"][1], doux(q + 0.25 * (fib - 0.5), 0.55, 0.92))
    iris = mel(iris, P["iris"][2], 0.6 * doux(fib, 0.60, 0.85) * (1 - doux(q, 0.75, 0.9)))
    C.pose(1 - doux(q, 0.90 - aa, 0.90 + aa), iris, 0.15, 0.34)
    # pupille : ronde, avec une petite pointe vers le museau, comme celle d'une truite
    pr = 0.50 + 0.13 * np.exp(-((np.abs(np.angle(np.exp(1j * (an - math.pi))))) / 0.42) ** 2)
    C.pose(1 - doux(q, pr + 0.035, pr + 0.075), P["iris"][3], 0.0)
    C.pose(1 - doux(q, pr - aa, pr + aa), rgb(10, 10, 12), 0.0, 0.34)
    for (a, b, r, f) in ((-0.30, -0.26, 0.155, 1.0), (0.26, 0.22, 0.075, 0.7)):
        d = np.hypot(A / R - a, B / R - b)
        C.pose(f * (1 - doux(d, r - 0.02, r + 0.02)), rgb(244, 246, 244), 0.0)
    # bourrelet : laque noire, liseré doré
    C.pose(np.exp(-((q - 1.10) / 0.035) ** 2), P["paupiere"], 0.6, 0.38)
    return C


def bouche():
    A, B = plan("bouche")
    n = fbm(A * 30, B * 30, 3, 90)
    C = Couche(A.shape, P["bouche"], 0.0, 0.5)
    C.c *= (0.85 + 0.3 * n)[..., None]
    return C


# ------------------------------------------------------------------ ÉCRITURE
def normale(h, d, fy=1.0):
    gy, gx = np.gradient(h.astype(np.float64) * d)
    gy = gy / np.maximum(fy, 0.2)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return (n * 0.5 + 0.5).astype(np.float32)


COUCHES = {"corpsA": lambda: corps("corpsA", 1), "corpsB": lambda: corps("corpsB", 2), "lame": lame, "anneau": anneau,
           "queue": lambda: nageoire("queue", 3, 13), "ventrale": lambda: nageoire("ventrale", 4, 8), "dorsale": lambda: nageoire("dorsale", 5, 9),
           "virole": virole, "oeil": oeil, "bavette": bavette, "tete": tete, "bouche": bouche}


def peindre(palette):
    global P
    P = palette
    t0 = time.time()
    K, M, R, N = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.45, np.float32), np.zeros((RES, RES, 3), np.float32)
    K[:] = P["dos"]
    N[:] = (0.5, 0.5, 1.0)
    pris = np.zeros((RES, RES), bool)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        faites = {n: ex.submit(f) for n, f in COUCHES.items()}
        faites = {n: f.result() for n, f in faites.items()}
    for nom, C in faites.items():
        x, y = ILES[nom][:2]
        w, h = taille(nom)
        assert x + w <= RES and y + h <= RES, (nom, x + w, y + h)
        z = (slice(y, y + h), slice(x, x + w))
        assert not pris[z].any(), "l'île %s en recouvre une autre" % nom
        pris[z] = True
        K[z], M[z], R[z] = C.c, C.m, np.clip(C.r, 0.32, 1)
        N[z] = normale(C.h, ILES[nom][2], C.fy)
        # deux pixels de marge autour de chaque île (les coins d'UV tombent parfois à côté)
        for T in (K, M, R, N):
            for k in (1, 2):
                if y - k >= 0: T[y - k, x:x + w] = T[y, x:x + w]
                if y + h - 1 + k < RES: T[y + h - 1 + k, x:x + w] = T[y + h - 1, x:x + w]
                if x - k >= 0: T[y:y + h, x - k] = T[y:y + h, x]
                if x + w - 1 + k < RES: T[y:y + h, x + w - 1 + k] = T[y:y + h, x + w - 1]
    # métal : jamais plus sombre que 86 (sinon Roblox le rend noir pur)
    K = Co.pieges(K, M, 0.86)                               # (les ombres peintes de l acier sont à 0,82 : elles restent sombres)
    print("PEINT en %.1f s" % (time.time() - t0), flush=True)
    return K, M, R, N


if __name__ == "__main__":
    import palettes as Pa
    for nom in sys.argv[1:] or list(Pa.COULEURS):
        if nom == "verif":
            for n, a in zip(("Couleur", "Metal", "Rugosite", "Normale"), peindre(Pa.BASE)):
                Co.comparer(n, a, os.path.join(Co.COUTEAUX, "bigcatch", "BigCatch_%s.png" % n))
            continue
        p = Pa.COULEURS[nom]
        K, M, R, N = peindre(p)
        Co.livrer(ICI, "BigCatch_" + nom, K, M if p["metal_a_elle"] else None)
