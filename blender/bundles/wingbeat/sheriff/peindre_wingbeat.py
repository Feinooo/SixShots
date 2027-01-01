# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff WINGBEAT : LA PEINTURE. Python seul :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B peindre_wingbeat.py [couleur] [dossier]
Lit _cache/ (cuire_wingbeat.py), peint EN VOLUME : chaque texel connaît sa place sur l'arme (mm), sa normale, son repère de panneau, son ombre, son arête.
Mêmes recettes et mêmes teintes que le couteau (blender/couteaux/monarch/peindre_monarch.py). La palette est un paramètre : peindre(palette, dossier).
"""
import os, sys, time, math
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_wingbeat as F
import palettes as Pa
from palettes import rgb
RES = 2048
V = np.array
doux = F.doux


def mel(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


_G = {}


def bruit(X, Y, g=0):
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


def bruit3(P, e, g=0, n=3):
    """bruit en volume (mm) : deux plans croisés suffisent, sans couture visible"""
    x, y, z = P[:, 0] / e, P[:, 1] / e, P[:, 2] / e
    return 0.5 * (fbm(y + 0.37 * x, z - 0.29 * x, n, g) + fbm(y - 0.41 * z + 9, x + 0.33 * z + 5, n, g + 20))


def ecailles(ray, ang, p=1.15, q=0.95, pas=4.6):
    """les écailles d'une aile de papillon (mm), comme sur le couteau"""
    a = ray / p
    l = np.maximum(np.round(ray / pas) * pas, pas)
    k = np.floor(a)
    b = ang * l / q + 0.5 * (k % 2)
    b = b - np.floor(b) - 0.5
    t = a + 0.9 * b * b
    return (t - np.floor(t)).astype(np.float32)


def brosse(A, B, g, long=0.024, fin=3.6):
    """stries d'acier brossé le long de A (mm)"""
    return 0.55 * bruit(A * long, B * fin, g) + 0.30 * bruit(A * long * 3, B * fin * 0.45, g + 1) + 0.15 * bruit(A * 0.012, B * 0.65, g + 2) - 0.5


class Couche:
    """les texels d'une matière : couleur, métal, rugosité, hauteur (mm), émission (RVB)"""

    def __init__(s, n, c, m, r):
        s.c = np.tile(np.asarray(c, np.float32), (n, 1)) if np.ndim(c) == 1 else np.array(c, np.float32)
        s.m, s.r = np.full(n, m, np.float32), np.full(n, r, np.float32)
        s.h, s.e = np.zeros(n, np.float32), np.zeros((n, 3), np.float32)

    def pose(s, t, c=None, m=None, r=None):
        t = np.clip(t, 0, 1).astype(np.float32)
        if c is not None:
            s.c += (np.asarray(c, np.float32) - s.c) * t[:, None]
        if m is not None:
            s.m += (m - s.m) * t
        if r is not None:
            s.r += (r - s.r) * t


def email(C, q, r, aa, c, b, h=0.34, haut=True):
    """une goutte d'émail de rayon r ; q = distance au centre"""
    t = 1 - doux(q, r - aa, r + aa)
    C.pose(t, c, 0.0, 0.43)
    C.pose(0.35 * t * doux(q, 0.62 * r, r), b)
    C.h += (0.18 - C.h) * t
    C.h += h * np.sqrt(np.clip(1 - (q / (r * 1.06)) ** 2, 0, 1))
    C.e *= (1 - t)[:, None]


def laque(T, p, graine=3, centre=(21.0, 41.0), loin=True):
    """laque noire à micro-écailles, en volume ; les écailles rayonnent autour d'un point du flanc (ou du dos)"""
    P, N = T["pos"], T["nor"]
    n = bruit3(P, 10.5, graine)
    C = Couche(len(P), p["laque"], p["laque_m"], 0.41)
    C.c *= (1 - p["cadre_var"] / 2 + p["cadre_var"] * n)[:, None]
    C.r = 0.38 + 0.06 * n
    w = doux(np.abs(N[:, 0]), 0.45, 0.75)
    y, z = P[:, 1] - centre[0], P[:, 2] - centre[1]
    a = ecailles(np.hypot(y, z), np.arctan2(z, y))
    b = ecailles(np.hypot(P[:, 0], P[:, 2] - 30 + 0.4 * P[:, 1]) + 2, np.arctan2(P[:, 2] - 30 + 0.4 * P[:, 1], P[:, 0]))
    ec = np.where(w > 0.5, a, b)
    k = (1 - T["ar"]) * np.abs(w - 0.5) * 2
    C.h += 0.013 * k * ec                                          # laque polie : les écailles ne font qu'un grain, pas des ronds
    C.r += k * 0.05 * (0.5 - ec)
    C.c += (p["ecaille_f"] * k * doux(ec, 0.55, 1.0))[:, None] * p["ecaille"]
    us = 0.35 + 0.65 * doux(bruit3(P, 6.5, graine + 9), 0.42, 0.62)
    C.pose((0.45 + 0.55 * us) * p["laque_f"] * doux(T["ar"], 0.22, 0.75) * doux(T["ao"], 0.45, 0.8), p["laque_use"], None, 0.36)
    return C


_CEL = {}


def profondeur(nom, champ, A, B, Fc, *a, **k):
    """vraie distance (mm) au bord de la cellule, à l'intérieur : le champ des formes plafonne à 1,6 mm (il ne sert qu'à tracer les contours)"""
    if nom not in _CEL:
        _CEL[nom] = F.cellules(champ, *a, **k)
    i = Fc > 0
    d = np.full(int(i.sum()), 99.0, np.float32)
    de = np.zeros(len(d), bool)
    for c in _CEL[nom]:
        de |= F.dedans(A[i], B[i], c)
        d = np.minimum(d, F.dist_ligne(A[i], B[i], np.concatenate([c, c[:1]])))
    G = Fc.copy()
    G[i] = np.where(de | (d < 0.5), np.maximum(np.minimum(Fc[i], d), d), -1.2)      # une cellule trop petite n'est pas creusée : elle reste en laque
    return G


def ambre(T, p, champ, pente, graine, racines, pts, filets=(), prof_h=0.45, lueur=1.0, cel=None, ampli=1.0, rug=0.43):
    """un panneau de monarque : laque, cellules d'ambre au coeur lumineux, fibres, points d'émail. T["loc"] = (a, b, h)"""
    A, B, H = T["loc"].T
    Fc, d = champ(A, B)
    if cel:
        Fc = profondeur(cel[0], champ, A, B, Fc, *cel[1], **cel[2])
    aa = 0.7 / np.maximum(T["dens"], 2)
    n = fbm(A / 10.5, B / 10.5, 4, graine)
    C = Couche(len(A), p["cadre"], p["cadre_m"], 0.45)
    C.c *= (1 - p["cadre_var"] / 2 + p["cadre_var"] * n)[:, None]
    C.r = rug + 0.05 * n
    us = 0.35 + 0.65 * doux(fbm(A / 6.8, B / 6.8, 3, graine + 9), 0.42, 0.62)
    C.pose(us * p["use_f"] * np.exp(-((d - 0.55) / 0.34) ** 2), p["cadre_use"], None, 0.38)
    C.pose(us * p["use_f"] * 0.9 * np.exp(-((Fc + 0.26) / 0.24) ** 2) * (d > 1.8), p["nerv_use"], None, 0.38)
    # racine des fibres : la plus proche
    r0 = [np.hypot(A - a, B - b) for a, b in racines]
    k = np.argmin(r0, 0) if len(racines) > 1 else np.zeros(len(A), int)
    R0 = V(racines)[k]
    ang, ray = np.arctan2(B - R0[:, 1], A - R0[:, 0]), np.hypot(B - R0[:, 1], A - R0[:, 0])
    fib = 0.6 * bruit(ang * 46, ray / 19.0, graine + 3) + 0.4 * bruit(ang * 110, ray / 10.5, graine + 4)
    f = (Fc - pente) * ampli                                        # ampli : petites cellules (dos), le coeur lumineux arrive plus vite
    pan = doux(Fc, pente - aa, pente + aa)
    coeur = doux(f, 0.15, 3.9)
    c = mel(np.broadcast_to(p["bord"], C.c.shape), p["coeur"], coeur * (0.86 + 0.28 * (fib - 0.5)))
    c = mel(c, p["pied"], 0.55 * (1 - doux(f, 0.0, 0.62)))
    c = mel(c, p["fibre"], p["fibre_f"] * doux(fib, 0.55, 0.85) * (1 - 0.5 * coeur))
    lar = 1.05 * ray / max(np.percentile(ray[pan > 0.5], 95), 1e-3) if (pan > 0.5).any() else ray
    z = dict(nom=cel[0] if cel else "", champ=champ, r=lar, aa=aa, c=c, f=f, fib=fib, ang=ang, ray=ray, k=k, coeur=coeur, a=A, b=B, d=d, pan=pan)
    if p["panneau"]:
        c = p["panneau"](z)
    C.c = mel(C.c, c, pan)
    C.m += (p["pan_m"] - C.m) * pan
    C.r += (p["pan_r"] + 0.05 * fib - C.r) * pan
    C.e = (pan * (0.22 + 0.78 * coeur) * (0.75 + 0.25 * fib) * lueur)[:, None]
    C.h = pan * (prof_h * doux(f, -0.3, 4.2) + 0.03 * fib)
    C.h += (1 - pan) * 0.20 * doux(-Fc, -0.2, 1.1)
    ec = ecailles(ray, ang)
    noir = (1 - pan) * doux(d, 0.4, 1.0) * doux(-Fc, 0.35, 0.9)
    C.h += noir * 0.034 * ec + pan * 0.011 * ec
    C.r += noir * 0.05 * (0.5 - ec)
    C.c += (noir * p["ecaille_f"] * doux(ec, 0.55, 1.0))[:, None] * p["ecaille"]
    if p["motif"]:
        p["motif"](C, z)
    for i, (a, b, r) in enumerate(pts):
        q = np.hypot(A - a, B - b)
        j = q < r * 1.3
        if j.any():
            v = sous(C, j)
            email(v, q[j], r, aa[j], p["points"][i % len(p["points"])], p["points_b"])
            rendre(C, v, j)
    for a, b, r, e in filets:                                      # filet d'or autour d'une vis
        q = np.abs(np.hypot(A - a, B - b) - r)
        t = 1 - doux(q, e / 2 - aa, e / 2 + aa)
        C.pose(t, p["or"], 1.0, 0.36)
        C.h += 0.10 * t
        C.e *= (1 - t)[:, None]
    return C


def sous(C, j):
    v = object.__new__(Couche)
    v.c, v.m, v.r, v.h, v.e = C.c[j], C.m[j], C.r[j], C.h[j], C.e[j]
    return v


def rendre(C, v, j):
    C.c[j], C.m[j], C.r[j], C.h[j], C.e[j] = v.c, v.m, v.r, v.h, v.e


def jade_nu(n, v, p, q="jade"):
    """q = "bar" : la teinte du barillet, si la couleur en a une à elle"""
    q = q if p.get(q) is not None else "jade"
    c = mel(np.broadcast_to(p[q], (len(n), 3)), p[q + "_c"], doux(v, 0.36, 0.68))
    return mel(c, p[q + "_f"], 0.45 * doux(1 - v, 0.58, 0.82))


def jade_aile(T, p, quoi, graine):
    A, B, H = T["loc"].T
    aa = 0.7 / np.maximum(T["dens"], 2)
    Fc, d = F.champ_aile(A, B, quoi)
    n = fbm(A / 13.5, B / 13.5, 4, graine)
    v = fbm(A / 19 + 3 * n, B / 6 + 3 * n, 4, graine + 5)
    C = Couche(len(A), jade_nu(n, v, p), 0.0, 0.40)
    C.r = 0.40 + 0.04 * n
    # les nervures de l'aile se devinent dans l'émail : un sillon sombre, comme un cloisonné vu par-derrière
    g = np.full(len(A), 99.0, np.float32)
    for P_, l0, l1 in (F.NERV_AV if quoi == "av" else F.NERV_AR):
        Q_ = F.bezier(*P_)
        g = np.minimum(g, F.dist_ligne(A, B, Q_, np.linspace(l0, l1, len(Q_)) * 0.36))
    t = (1 - doux(g, -0.1, 0.5)) * doux(d, 3.4, 4.6)
    C.pose(0.55 * t, p["jade_f"])
    C.h -= 0.10 * t
    bord = 2.3
    for k in (0, 1):
        for a, b, r in F.points_or(quoi, k):
            q = np.hypot(A - a, B - b)
            C.pose(0.6 * (1 - doux(q, r, r * 1.6)), p["jade_f"])
            t = 1 - doux(q, r - aa, r + aa)
            C.pose(t, p["or_j"], 0.45, 0.36)
            if p["ocelle_j"] is not None and r > 1.2:              # le revers brun du morpho : chaque point d'or devient un petit oeil
                C.pose(1 - doux(q, 0.62 * r - aa, 0.62 * r + aa), p["ocelle_j"][0])
                C.pose(1 - doux(q, 0.26 * r - aa, 0.26 * r + aa), p["ocelle_j"][1])
            C.h += 0.40 * np.sqrt(np.clip(1 - (q / (r * 1.08)) ** 2, 0, 1))
            C.e *= (1 - t)[:, None]
    t = 1 - doux(d, bord - aa, bord + aa)
    C.pose(t, p["cadre"], p["cadre_m"], 0.45)
    C.e *= (1 - t)[:, None]
    t = doux(d, bord - aa, bord + aa) * (1 - doux(d, bord + 0.6 - aa, bord + 0.6 + aa))
    C.pose(t, p["or_j"], 0.45, 0.36)
    C.h += 0.10 * t
    return C


def metal_dore(T, p, graine=11):
    P = T["pos"]
    s = bruit3(P, 3.2, graine) - 0.5
    C = Couche(len(P), p["or"], 1.0, 0.36)
    C.c *= (1 + 0.14 * s)[:, None]
    C.pose(0.50 * (1 - doux(T["ao"], 0.35, 0.80)), p["or_f"])
    C.pose(0.55 * doux(T["ar"], 0.35, 0.95) * doux(T["ao"], 0.6, 0.9), p["or_c"], 1.0, 0.33)
    C.r += 0.05 * s
    return C


def tete_vis(T, p):
    a, b, h = T["loc"].T
    q, an = np.hypot(a, b), np.arctan2(b, a)
    s = 0.6 * bruit(q * 26, an * 1.2, 40) + 0.4 * bruit(q * 12, an * 2.5, 41) - 0.5
    C = Couche(len(a), p["or"], 1.0, 0.36)
    C.c *= (1 + 0.07 * s)[:, None]
    C.c = mel(C.c, p["or_c"], 0.5 * np.exp(-((q - 0.62) / 0.06) ** 2))
    C.pose(0.75 * (1 - doux(T["ao"], 0.30, 0.72)), p["or_f"] * 0.62)
    C.pose(0.5 * doux(T["ar"], 0.4, 0.95), p["or_c"])
    C.r = 0.36 + 0.05 * s
    return C


def lame(T, p):
    """la feuille d'acier : plat brossé, gravure, biseaux polis, trait de fil (recette du couteau)"""
    P, N = T["pos"], T["nor"]
    X, Y, Z = P.T
    aa = 0.7 / np.maximum(T["dens"], 2)
    s = brosse(Y, Z, 20)
    voile = 0.5 + 0.5 * np.sin(Y * 0.085 + Z * 0.065 + 0.8)
    C = Couche(len(Y), mel(np.broadcast_to(p["plat_f"], (len(Y), 3)), p["plat_d"], np.clip((Z - 46) / 28, 0, 1)), 1.0, 0.40)
    C.c *= (1 + 0.10 * s + 0.05 * (voile - 0.5))[:, None]
    C.r = 0.40 + 0.06 * s + 0.03 * (1 - voile)
    C.h = 0.012 * s
    if p["plat"]:
        C.c = p["plat"](C.c, np.clip((-187.0 - Y) / 49.0, 0, 1))
    zh, zb, bs = F.l_haut(Y), F.l_bas(Y), F.biseau(Y)
    plat = doux(np.abs(N[:, 0]), 0.90, 0.97) * doux(np.minimum(zh - bs - Z, Z - zb - bs), 0.1, 0.5)
    g = np.minimum(F.dist_traits(Y, Z, F.nervures_lame()), F.dist_ligne(Y, Z, F.ARETE_LAME[0], V([F.ARETE_LAME[1], F.ARETE_LAME[2]])))
    grave(C, g, plat, aa, p)
    bis = (1 - doux(np.abs(N[:, 0]), 0.90, 0.97)) * doux(np.hypot(X, Z - F.ZB), 5.2, 5.8)
    C.pose(bis, p["poli"], 1.0, 0.34)
    C.c *= (1 + 0.035 * brosse(Z * 0.6 + Y * 0.8, Y, 31, 0.065, 2.3) * bis)[:, None]
    C.pose(0.8 * bis * doux(T["ar"], 0.3, 0.9) * doux(T["ao"], 0.6, 0.9), p["fil"], 1.0, 0.33)
    # guidon : sa tranche arrière porte une goutte d'ambre, on la pose sous la cible
    t = doux(Z, 86.0, 86.5) * doux(N[:, 1], 0.25, 0.45)
    C.pose(t, p["coeur"] if p["mire"] is None else p["mire"], 0.0, 0.5)                                 # goutte d'ambre : se détache du ciel clair comme du hangar sombre
    C.e += t[:, None] * 0.9
    # l'âme du canon
    t = (1 - doux(np.hypot(X, Z - F.ZB), 4.45, 4.7)) * (Y > -236.3)
    C.pose(t, rgb(20, 20, 23), 0.3, 0.6)
    return C


def grave(C, g, dans, aa, p):
    t = (1 - doux(g, -aa, aa)) * dans
    bord = np.exp(-((g - 0.28) / 0.20) ** 2) * (1 - t) * dans
    C.pose(0.60 * bord, p["grave_bord"], 1.0, 0.34)
    C.pose(t, p["grave"], 0.80, 0.50)
    C.h -= 0.32 * (1 - doux(g, -0.55, 0.05)) * dans


def rail(T, p):
    """le dessus du canon : la gravure de la lame continue jusqu'à la carcasse"""
    P, N = T["pos"], T["nor"]
    X, Y, Z = P.T
    aa = 0.7 / np.maximum(T["dens"], 2)
    s = brosse(Y, X, 24)
    C = Couche(len(Y), p["plat_f"], 1.0, 0.41)
    C.c *= (1 + 0.10 * s)[:, None]
    C.r = 0.41 + 0.06 * s
    C.h = 0.012 * s
    if p["plat"]:
        C.c = p["plat"](C.c, np.clip((-55.0 - Y) / 132.0, 0, 1) * 0.92)
    dessus = doux(N[:, 2], 0.80, 0.9)
    g = np.minimum(F.dist_traits(Y, X, F.nervures_rail()), F.dist_ligne(Y, X, F.ARETE_RAIL[0], V([F.ARETE_RAIL[1], F.ARETE_RAIL[2]])))
    grave(C, g, dessus * doux(F.X_RAIL - 0.5 - np.abs(X), 0, 0.3), aa, p)
    C.pose(0.7 * doux(T["ar"], 0.3, 0.9) * doux(T["ao"], 0.6, 0.9), p["poli"], 1.0, 0.34)
    return C


def acier(T, p, c=None, g=27):
    P = T["pos"]
    s = brosse(P[:, 1], P[:, 2] + P[:, 0] * 0.7, g)
    C = Couche(len(P), p["acier"] if c is None else c, 1.0, 0.41)
    C.c *= (1 + 0.10 * s)[:, None]
    C.r = 0.41 + 0.06 * s
    C.pose(0.6 * doux(T["ar"], 0.3, 0.9) * doux(T["ao"], 0.6, 0.9), p["poli"], 1.0, 0.34)
    return C


def chrysalide(T, p):
    """le barillet : émail de jade, filets noirs autour de l'anneau d'or, liseré d'or à l'avant"""
    P, N = T["pos"], T["nor"]
    X, Y, Z = P.T
    aa = 0.7 / np.maximum(T["dens"], 2)
    th = np.arctan2(X, Z - F.ZC)
    n = bruit3(P, 13.0, 61, 4)
    v = bruit3(P * V([1, 0.45, 1], np.float32) + 9 * (n[:, None] - 0.5), 6.0, 66, 4)
    C = Couche(len(Y), jade_nu(n, v, p, "bar"), 0.0, 0.40)
    J = "bar" if p.get("bar") is not None else "jade"
    # profondeur d'émail : les arêtes douces s'éclairent, les bouts s'assombrissent
    k = (th + math.pi / 6) % (math.pi / 3) - math.pi / 6
    C.c = mel(C.c, p[J + "_c"], 0.35 * doux(np.abs(k), 0.36, 0.52))
    C.c = mel(C.c, p[J + "_f"], 0.45 * np.maximum(1 - doux(F.CY1 - Y, 0, 4.5), 1 - doux(Y - F.CY0, 1.0, 8.0)))
    C.r = 0.40 + 0.04 * n
    C.e = np.full((len(Y), 3), p["lueur_bar"], np.float32)
    cyl = doux(np.hypot(X, Z - F.ZC), 18.2, 18.8)
    for y0, y1, c, m, r in ((F.Y_ANNEAU[0] - 1.9, F.Y_ANNEAU[1] + 1.9, p["cadre"], p["cadre_m"], 0.44), (-39.0, -38.1, p["or"], 1.0, 0.36)):
        t = doux(Y, y0 - aa, y0 + aa) * (1 - doux(Y, y1 - aa, y1 + aa)) * cyl
        C.pose(t, c, m, r)
        C.h += 0.06 * t
        C.e *= (1 - t)[:, None]
    # petits traits d'or qui descendent de l'anneau sur chaque arête, comme les stries d'une chrysalide
    for dy, L_ in ((0.0, 9.0),):
        g = np.hypot((np.abs(k) - math.pi / 6) * 21.0, np.maximum(0, np.maximum(-16.0 - L_ - Y, Y + 16.0)))
        t = (1 - doux(g, 0.42 - aa, 0.42 + aa)) * cyl
        C.pose(t, p["or_j"], 0.45, 0.36)
        C.h += 0.08 * t
    # faces percées : laque noire, liseré d'or autour des chambres
    face = doux(np.abs(N[:, 1]), 0.92, 0.98)
    C.pose(face, p["cadre"], p["cadre_m"], 0.46)
    C.e *= (1 - face)[:, None]
    for i in range(6):
        a = math.radians(60 * i)
        q = np.hypot(X - F.OFF_CH * math.sin(a), Z - F.ZC - F.OFF_CH * math.cos(a))
        t = (1 - doux(np.abs(q - F.R_CH - 0.55), 0.32 - aa, 0.32 + aa)) * face
        C.pose(t, p["or"], 1.0, 0.36)
    C.pose(0.4 * doux(T["ar"], 0.4, 0.9) * doux(T["ao"], 0.6, 0.9) * (1 - face), p[J + "_c"])
    if p["ocelle_j"] is not None:                                  # autour des six points : un oeil, comme au revers du morpho
        for i in range(6):
            a = math.radians(60 * i)
            da = (th - a + math.pi) % (2 * math.pi) - math.pi
            q = np.hypot(da * 20.5, Y - F.Y_POINT)
            C.pose((1 - doux(q, F.R_POINT * 1.72 - aa, F.R_POINT * 1.72 + aa)) * cyl, p["or_j"])
            C.pose((1 - doux(q, F.R_POINT * 1.48 - aa, F.R_POINT * 1.48 + aa)) * cyl, p["ocelle_j"][0])
    return C


def laiton(T, p):
    r, y, _ = T["loc"].T
    P = T["pos"]
    C = Couche(len(r), p["laiton"], 1.0, 0.37)
    C.c *= (1 + 0.10 * (bruit3(P, 2.5, 71) - 0.5))[:, None]
    cul = doux(T["nor"][:, 1], 0.7, 0.9)
    C.pose(cul * (1 - doux(np.abs(r - 2.25), 0.18, 0.36)), rgb(104, 74, 36), 0.8, 0.5)
    C.pose(cul * (1 - doux(r, 1.6, 1.9)), p["amorce"], 1.0, 0.36)
    C.pose(cul * (1 - doux(np.abs(r - 3.9), 0.16, 0.34)) * 0.6, rgb(104, 74, 36), 0.85, 0.5)
    C.pose(doux(-y, F.CY0 * -1 - 13.6, F.CY0 * -1 - 13.2), p["plomb"], 1.0, 0.40)
    C.pose(0.5 * doux(T["ar"], 0.4, 0.95) * doux(T["ao"], 0.6, 0.9), p["or_c"])
    return C


def carcasse(T, p):
    C = laque(T, p)
    P, N = T["pos"], T["nor"]
    X, Y, Z = P.T
    aa = 0.7 / np.maximum(T["dens"], 2)
    flanc = doux(np.abs(N[:, 0]), 0.45, 0.6)
    # filet d'or autour de la fenêtre du barillet
    c, e = V([(F.CY0 - 0.9 + 7.9) / 2, F.ZC]), V([(7.9 + 0.9 - F.CY0) / 2, F.R_FEN])
    q = np.maximum(np.abs(Y - c[0]) - e[0], np.abs(Z - c[1]) - e[1])
    for d0, l, cc, m, r in ((1.35, 1.05, p["or"], 1.0, 0.36),):
        t = (1 - doux(np.abs(q - d0), l / 2 - aa, l / 2 + aa)) * flanc * (Y < 9.3)
        C.pose(t, cc, m, r)
        C.h += 0.10 * t
    # pontet : un filet d'or court au milieu de la face du dehors
    d = np.full(len(Y), 99.0, np.float32)
    L = V([(y, z) for y, z, *_ in PONTET])
    i = (Z < 12) & (np.abs(X) < 6)
    d[i] = F.dist_ligne(Y[i], Z[i], L[1:-1])
    t = (1 - doux(np.abs(X), 0.65 - aa, 0.65 + aa)) * (d < 2.6) * (1 - doux(np.abs(N[:, 0]), 0.3, 0.5))
    C.pose(t, p["or"], 1.0, 0.36)
    C.h += 0.06 * t
    return C


PONTET = [(-48.4, 14.6), (-52.2, 6.6), (-54.2, -2.6), (-52.8, -12.0), (-46.8, -19.6), (-36.8, -24.8), (-24.0, -27.2), (-11.0, -26.4), (0.0, -22.4), (8.6, -16.2), (14.6, -10.6), (18.6, -8.0)]


def abdomen(T, p):
    C = laque(T, p, 15, (-118.0, 120.0))
    P = T["pos"]
    for i in range(1, 7):                                          # un fil d'or à chaque segment
        y = -52.0 - 132.0 / 7 * i
        t = 1 - doux(np.abs(P[:, 1] - y), 0.34, 0.62)
        C.pose(t, p["or"], 1.0, 0.38)
    return C


def jade_crosse(T, p):
    P = T["pos"]
    n = bruit3(P, 13.0, 81, 4)
    v = bruit3(P + 8 * (n[:, None] - 0.5), 7.0, 86, 4)
    C = Couche(len(P), jade_nu(n, v, p), 0.0, 0.40)
    C.r = 0.40 + 0.04 * n
    return C


def matiere(zone, piece, T, p):
    if zone == "aile":
        q = "av" if piece.endswith("_1") else "ar"
        rac = [tuple(F.PIV)] if q == "av" else [tuple(F.kn(-0.425, 0.03))]
        fil = [(F.PIV[0], F.PIV[1], 5.0, 0.62)] if q == "av" else [(F.VIS_AR[0], F.VIS_AR[1], 4.4, 0.55)]
        return ambre(T, p, lambda a, b: F.champ_aile(a, b, q), F.PENTE, 1 if q == "av" else 2, rac, F.points_aile(q), fil, cel=(q, (-206, -56, 0, 62), {}), rug=0.49)
    if zone == "dos":
        return ambre(dict(T, loc=np.abs(T["loc"]) * V([1, 1, 1], np.float32)), p, F.champ_dos, 0.5, 5, [(46.0, 8.0)], F.points_dos(), prof_h=0.35, cel=("dos", (5, 70, 0, 26), dict(aire=3.0)), ampli=2.2)
    if zone == "crosse":
        return ambre(T, p, F.champ_crosse, 0.7, 7, [F._BC], F.points_crosse(), [(a, b, r + 1.0, 0.6) for a, b, r in F.VIS_CR], cel=("crosse", (10, 86, -113, 20), dict(tol=0.2, aire=45.0)), ampli=1.15)
    if zone == "jade":
        return jade_aile(T, p, "av" if piece.endswith("_1") else "ar", 3)
    if zone == "laque":
        return carcasse(T, p) if piece == "Corps_Carcasse" else laque(T, p, 6)
    if zone == "cache":
        return Couche(len(T["pos"]), p["cadre"], 0.0, 0.5)
    if zone == "ame":
        return Couche(len(T["pos"]), rgb(22, 21, 24), 0.3, 0.6)
    return {"or": metal_dore, "vis": tete_vis, "lame": lame, "rail": rail, "acier": acier, "detente": acier, "chrysalide": chrysalide, "laiton": laiton, "abdomen": abdomen, "jade_crosse": jade_crosse}[zone](T, p)


# ------------------------------------------------------------------ atlas
def rasteriser(D):
    """pour chaque texel : position, normale, repère local, zone, pièce, densité"""
    P = {k: np.zeros((RES, RES, 3), np.float32) for k in ("pos", "nor", "loc")}
    M, Q, K = np.full((RES, RES), -1, np.int8), np.zeros((RES, RES), np.int8), np.zeros((RES, RES), np.float32)
    B = np.full((RES, RES), -9.0, np.float32)
    for uv, p, n, l, m, q, d in zip(D["uv"] * RES, D["pos"], D["nor"], D["loc"], D["zone"], D["piece"], D["dens"]):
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
        P["pos"][z][k], P["nor"][z][k], P["loc"][z][k] = s @ p, s @ n, s @ l
        M[z][k], Q[z][k], K[z][k] = m, q, d
    P["nor"] /= np.linalg.norm(P["nor"], axis=-1, keepdims=True) + 1e-9
    return P, M, Q, K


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
    """tout le vide de l'atlas prend la couleur moyenne des dessins voisins"""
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


def normale(h, K):
    gy, gx = np.gradient(h.astype(np.float32))
    n = np.stack([-gx * K, -gy * K, np.ones_like(gx)], -1)
    n[..., :2] = np.clip(n[..., :2], -1.4, 1.4)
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


def peindre(p=None, dossier=ICI, prefixe="Wingbeat", cartes=("Couleur", "Metal", "Rugosite", "Normale", "Emissif")):
    """p = palette (palettes.palette(nom)) ; rend les cartes écrites"""
    t0 = time.time()
    p = p or Pa.palette()
    ch = lambda n: os.path.join(ICI, "_cache", n)
    if not _R:
        D = np.load(ch("geo.npz"))
        G, M, Q, K = rasteriser(D)
        plein = M >= 0
        ao, ar = (np.load(ch(n)).astype(np.float32) / 255 for n in ("ombre.npy", "arete.npy"))
        # le bord que Cycles n'a pas cuit reprend la valeur d'à côté
        vus = plein.copy()
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            vus &= np.roll(plein, d, (0, 1))
        etaler([ao, ar], vus, 3)
        _R.update(G=G, M=M, Q=Q, K=K, plein=plein, ao=ao, ar=ar, zones=[str(z) for z in D["zones"]], pieces=[str(z) for z in D["pieces"]])
        print("  rasterisé en %.1f s, atlas rempli à %.0f %%" % (time.time() - t0, 100 * plein.mean()), flush=True)
    G, M, Q, K, plein, ao, ar = (_R[k] for k in ("G", "M", "Q", "K", "plein", "ao", "ar"))
    C_, M_, R_, H_, E_ = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32), np.zeros((RES, RES), np.float32), np.zeros((RES, RES, 3), np.float32)
    for i, zn in enumerate(_R["zones"]):
        for j, pn in enumerate(_R["pieces"]):
            k = (M == i) & (Q == j)
            if not k.any():
                continue
            T = {q: G[q][k] for q in G}
            T.update(dens=K[k], ao=ao[k], ar=ar[k])
            C = matiere(zn, pn, T, p)
            # l'ombre des creux, à peine : Roblox n'en calcule pas
            o = 0.72 + 0.28 * doux(T["ao"], 0.15, 0.85)
            C.c *= o[:, None]
            C_[k], M_[k], R_[k], H_[k], E_[k] = C.c, C.m, C.r, C.h, C.e
    etaler([C_, M_, R_, H_, E_], plein, 4)
    gros = plein.copy()
    for _ in range(4):
        gros |= np.roll(gros, 1, 0) | np.roll(gros, -1, 0) | np.roll(gros, 1, 1) | np.roll(gros, -1, 1)
    for c in (C_, M_, R_):
        combler(c, gros)
    N_ = normale(H_, K)
    N_[~plein] = (0.5, 0.5, 1.0)
    R_ = np.clip(R_, 0.32, 1)
    s = M_ > 0.86                                                  # un métal plus sombre que 85 devient un trou noir dans Roblox
    m = C_.max(-1)
    i = s & (m < 88 / 255)
    C_[i] *= (88 / 255 / np.maximum(m[i], 1e-3))[:, None]
    os.makedirs(dossier, exist_ok=True)
    for nom, a in (("Couleur", C_), ("Metal", M_), ("Rugosite", R_), ("Normale", N_), ("Emissif", E_)):
        if nom in cartes:
            ecrire(a, os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
    print("PEINT en %.1f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    peindre(Pa.palette(a[0] if a else "Base"), a[1] if len(a) > 1 else ICI)
