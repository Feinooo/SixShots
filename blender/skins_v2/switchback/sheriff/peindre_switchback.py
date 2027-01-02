# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff SWITCHBACK : LA PEINTURE. Python seul :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B peindre_switchback.py [couleur] [dossier]
Lit _cache/ (cuire_switchback.py), peint EN VOLUME : chaque texel connaît sa place sur l'arme (mm), sa normale, son genre (face, chanfrein, rainure, trou...), son ombre, son arête.
La palette est un paramètre : peindre(palette, dossier, prefixe).
"""
import os, sys, time, math
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_switchback as F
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


def aa_(T):
    return 0.7 / np.maximum(T["dens"], 2)


def trait(q, l, aa):
    """1 sur une ligne de demi-largeur l, q = distance au milieu"""
    return 1 - doux(np.abs(q), l - aa, l + aa)


def titane(T, p, sombre=1.0, bois=None):
    """titane anodisé satiné : grain de sablage très fin, chanfreins éclaircis, rainures au fond plus sombre, chant à deux flasques"""
    P, N = T["pos"], T["nor"]
    g = np.rint(T["loc"][:, 0]).astype(int)
    aa = aa_(T)
    n = bruit3(P, 17.0, 3)
    gr = bruit3(P, 0.55, 9, 2) - 0.5
    C = Couche(len(P), np.asarray(p["ti"]) * sombre, p["ti_m"], p["ti_r"])
    C.c *= (1 + 0.09 * (n - 0.5) + 0.055 * gr)[:, None]
    C.r += 0.05 * (n - 0.5) + 0.05 * gr
    C.h = 0.010 * gr
    # satiné : des traits très fins dans la longueur de la pièce, plus visibles dans l'éclat que dans la couleur
    droit = P[:, 2] * 0.95 + P[:, 1] * 0.2 if T.get("sens") != "z" else P[:, 1] * 0.95 - P[:, 2] * 0.35
    long_ = P[:, 1] * 0.95 - P[:, 2] * 0.2 if T.get("sens") != "z" else P[:, 2] * 0.95 + P[:, 1] * 0.35
    st = brosse(long_, droit + 0.6 * P[:, 0], 15, 0.022, 3.4)
    pl = (g == 0) | (g == 2)
    C.c *= (1 + 0.055 * st * pl)[:, None]
    C.r += 0.055 * st * pl + 0.05 * (bruit3(P, 30.0, 16) - 0.5)
    # un dégradé à peine sensible : le dessus prend la lumière
    C.c *= (1 + 0.05 * np.clip(N[:, 2], -1, 1))[:, None]
    if bois is not None:
        k = ((g == 0) | (g == 1) | (g == 2) | (g == 3)).astype(np.float32)
        bois(C, T, p, k)
    ch = (g == 1) | (g == 6)
    s = brosse(P[:, 1] * 0.8 + P[:, 2] * 0.6, P[:, 2] - P[:, 1] + P[:, 0], 14, 0.05, 2.2)
    C.pose(ch * p["ti_af"], p["ti_a"], p["ti_am"], p["ti_r"] - 0.06)
    C.c *= (1 + 0.07 * s * ch)[:, None]
    fond, par, mur = (g == 4), (g == 3), (g == 5)
    C.pose(fond * 1.0, p["rain"], p["rain_m"], 0.58)
    C.pose(par * 0.85, p["filet"], p["rain_m"], 0.46)
    C.pose(mur * 0.85, p["trou"], p["rain_m"], 0.58)
    C.pose((g == 7) * 1.0, p["trou"], p["rain_m"], 0.58)
    us = 0.45 + 0.55 * doux(bruit3(P, 6.5, 12), 0.40, 0.62)
    C.pose(us * 0.60 * doux(T["ar"], 0.25, 0.8) * doux(T["ao"], 0.45, 0.8) * (g < 4), p["ti_a2"], None, p["ti_r"] - 0.08)
    C.pose(0.75 * (1 - doux(T["ao"], 0.28, 0.72)) * (g < 4), p["ti_c"])
    return C


def fente(C, T, p, x0, l=0.55, fort=1.0):
    """le joint entre les deux flasques, au milieu du chant"""
    P, N = T["pos"], T["nor"]
    g = np.rint(T["loc"][:, 0]).astype(int)
    aa = aa_(T)
    q = np.abs(P[:, 0]) - x0
    dans = (g == 2).astype(np.float32)
    t = trait(q, l, aa) * dans * fort
    C.pose(t, p["trou"], p["rain_m"], 0.6)
    C.h -= 0.35 * (1 - doux(np.abs(q), l - 0.3, l + 0.15)) * dans * fort
    b = (trait(np.abs(q) - l - 0.28, 0.2, aa)) * dans * fort
    C.pose(0.5 * b, p["ti_a"])


def bras(T, p):
    C = titane(T, p, bois=p["bois"])
    fente(C, T, p, (F.X_BR0 + F.X_BR1) / 2)
    # au revers, la même rainure, seulement gravée
    P, N = T["pos"], T["nor"]
    g = np.rint(T["loc"][:, 0]).astype(int)
    k = (g == 0) & (np.abs(P[:, 0]) < F.X_BR0 + 0.3)
    if k.any():
        d = F.M_BRAS
        q = np.full(len(P), 9.0, np.float32)
        i = np.nonzero(k)[0]
        q[i] = np.minimum(F.dist_ligne(P[i, 1], P[i, 2], np.concatenate([d["pilule"], d["pilule"][:1]])), 9)
        de = np.zeros(len(P), bool)
        de[i] = F.dedans(P[i, 1], P[i, 2], d["pilule"]) & ~F.dedans(P[i, 1], P[i, 2], d["ilot"])
        aa = aa_(T)
        C.pose(de * 1.0, p["rain"], p["rain_m"], 0.58)
        C.pose(0.6 * trait(q, 0.3, aa) * k, p["filet"])
        C.h -= 0.30 * de
    return C


def acier(T, p, teinte=None, sens="y", graine=27):
    """acier brossé long"""
    P = T["pos"]
    g = np.rint(T["loc"][:, 0]).astype(int)
    A, B = (P[:, 1], P[:, 2] + 0.7 * P[:, 0]) if sens == "y" else (P[:, 2], P[:, 1] + 0.7 * P[:, 0])
    s = brosse(A, B, graine)
    C = Couche(len(P), p["acier"] if teinte is None else teinte, p["ac_m"], 0.40)
    C.c *= (1 + 0.16 * s)[:, None]
    C.r = 0.40 + 0.06 * s
    C.h = 0.010 * s
    C.pose(0.55 * (g == 1), p["poli"], p["ac_m"], 0.35)
    C.pose(0.55 * doux(T["ar"], 0.3, 0.9) * doux(T["ao"], 0.55, 0.9), p["poli"], p["ac_m"], 0.34)
    C.pose(0.55 * (1 - doux(T["ao"], 0.25, 0.75)), np.asarray(p["acier"]) * 0.45, p["ac_m"] - 0.2, 0.5)
    return C


def lame(T, p):
    """LE canon : plat brossé long dont les traits suivent la courbe, grand biseau sombre, fil poli, contre-tranchant clair (recette du couteau)"""
    P, N = T["pos"], T["nor"]
    X, Y, Z = P.T
    g = np.rint(T["loc"][:, 0]).astype(int)
    aa = aa_(T)
    db = F.dist_ligne(Y, Z, F.BISEAU)
    dv = F.dist_ligne(Y, Z, F.VENTRE)
    # travers de la lame, en mm depuis le tranchant : les traits de brosse suivent la courbe du ventre à l'avant, celle du dos à l'arrière
    trav = np.where(Y < -150, dv, dv + (Z - 50) * 0.02)
    s = brosse(Y * 0.96 + Z * 0.2, trav, 20, 0.020, 3.2)
    fin = bruit(Y * 0.09, trav * 7.5, 25) - 0.5
    voile = 0.5 + 0.5 * np.sin(Y * 0.052 + Z * 0.060 + 2.2 + 1.3 * fbm(Y / 60, Z / 30, 2, 41))      # les larges plages de lumière de la photo
    plat = mel(np.broadcast_to(p["plat_f"], (len(Y), 3)), p["plat_d"], 0.15 + 0.75 * voile)
    C = Couche(len(Y), plat, p["ac_m"], 0.40)
    C.c *= (1 + 0.17 * s + 0.07 * fin)[:, None]
    C.r = 0.405 + 0.06 * s + 0.03 * (1 - voile)
    C.h = 0.011 * s + 0.006 * fin
    # grand biseau
    bi = (g == 22).astype(np.float32)
    sb = brosse(Y * 0.96 + Z * 0.2, dv, 31, 0.030, 3.0)
    tb = np.clip(doux(-Y, 168, 236) + 0.45 * doux(Y, -116, -88), 0, 1)
    lar = dv + db + 1e-3
    c = mel(np.broadcast_to(p["bis_f"], (len(Y), 3)), p["bis_c"], tb) * (1 + 0.26 * sb + 0.16 * (dv / lar - 0.5))[:, None]
    C.c = mel(C.c, c, bi)
    C.m += (p["bis_m"] - C.m) * bi
    C.r += (0.40 + 0.06 * sb - C.r) * bi
    C.h += (0.011 * sb - C.h) * bi
    # fil et contre-tranchant polis
    sp = brosse(Y, Z, 44, 0.05, 2.0)
    C.pose(g == 21, np.asarray(p["fil"]), 0.9, 0.33)
    C.pose(g == 23, p["contre"], 0.9, 0.34)
    C.pose(g == 24, p["poli"], p["ac_m"], 0.35)
    C.c *= (1 + 0.06 * sp * ((g == 21) | (g == 23)))[:, None]
    C.pose(g == 29, np.asarray(p["plat_d"]), p["ac_m"], 0.38)
    # les arêtes de taille : un trait de lumière entre plat et biseau, entre plat et contre-tranchant
    C.pose(0.85 * trait(db, 0.20, aa) * ((g == 20) | (g == 22)), p["fil"], 0.9, 0.34)
    dc = F.dist_ligne(Y, Z, F.CONTRE)
    C.pose(0.55 * trait(dc, 0.16, aa) * ((g == 20) | (g == 23)), p["fil"], 0.9, 0.34)
    # noyure du goujon, ombre douce sous lui
    q = np.hypot(Y - F.GOUJON[0], Z - F.GOUJON[1])
    plan = np.abs(N[:, 0]) > 0.6
    C.pose(0.75 * (1 - doux(q, F.R_GOUJON + 0.1, F.R_GOUJON + 1.0)) * plan, p["ti_c"], 0.5, 0.5)
    C.pose(0.55 * doux(T["ar"], 0.35, 0.95) * doux(T["ao"], 0.6, 0.9) * (g != 22), p["fil"], 0.9, 0.34)
    return C


def tourne_(T, p, teinte, graine=50, autour=(0.0, 60.0), rug=0.39):
    """acier tourné : traits en cercles autour de l'axe Y"""
    P, N = T["pos"], T["nor"]
    X, Z = P[:, 0] - autour[0], P[:, 2] - autour[1]
    r, an = np.hypot(X, Z), np.arctan2(X, Z)
    face = doux(np.abs(N[:, 1]), 0.6, 0.85)
    u = P[:, 1] * (1 - face) + r * face
    s = 0.6 * bruit(u * 4.4, an * 0.9, graine) + 0.4 * bruit(u * 1.9, an * 1.7, graine + 1) - 0.5
    C = Couche(len(P), teinte, p["ac_m"], rug)
    C.c *= (1 + 0.15 * s)[:, None]
    C.r = rug + 0.05 * s
    C.h = 0.008 * s
    return C, s, an, r


def tube(T, p):
    C, s, an, r = tourne_(T, p, p["acier"])
    C.pose(0.6 * doux(T["ar"], 0.3, 0.9) * doux(T["ao"], 0.55, 0.9), p["poli"], p["ac_m"], 0.34)
    Y, aa = T["pos"][:, 1], aa_(T)
    for y0 in (-220.3, -224.5):                                     # les deux gorges
        C.pose(0.8 * trait(Y - y0, 0.55, aa) * (r > F.R_AME + 1), p["ti_c"], 0.5, 0.5)
    C.pose(0.75 * (Y < F.BOUT_Y + 1.35) * (r > F.R_AME + 0.3), p["poli"], p["ac_m"], 0.34)      # la couronne fraisée
    fond = (r < F.R_AME + 0.25) & (Y > F.BOUT_Y + 2.1)
    C.pose(fond * 1.0, rgb(24, 25, 27), 0.3, 0.62)
    return C


def vis(T, p):
    P = T["pos"]
    g = np.rint(T["loc"][:, 0]).astype(int)
    d = np.min([np.hypot(P[:, 1] - c[0], P[:, 2] - c[1]) for c in (F.M_BRAS["vis"], F.M_AR["vis"], F.M_AV["vis"], F.OEIL["vis"])], 0)
    s = bruit(d * 5.2, np.zeros(len(d)) + 3.0, 60) - 0.5
    C = Couche(len(P), p["vis"], p["vis_m"], 0.36)
    C.c *= (1 + 0.13 * s)[:, None]
    C.r = 0.36 + 0.05 * s
    C.h = 0.008 * s
    C.pose((g == 11) * 0.7, p["vis_c"], p["vis_m"], 0.34)
    C.pose(((g == 13) | (g == 14)) * 1.0, p["creux"], 0.5, 0.55)
    C.pose(0.6 * (g == 12), p["creux"], 0.5, 0.5)
    C.pose(0.6 * doux(T["ar"], 0.35, 0.95) * (g == 10), p["vis_c"], p["vis_m"], 0.34)
    return C


def laiton(T, p):
    P = T["pos"]
    s = bruit3(P, 1.3, 71) - 0.5
    C = Couche(len(P), p["laiton"], 1.0, 0.37)
    C.c *= (1 + 0.10 * s)[:, None]
    C.pose(0.5 * (1 - doux(T["ao"], 0.25, 0.7)), np.asarray(p["laiton"]) * 0.45)
    C.pose(0.5 * doux(T["ar"], 0.35, 0.95), p["laiton_c"])
    return C


def etui(T, p):
    """laiton pâle : gorge du culot, amorce"""
    _, r, y = T["loc"].T
    P = T["pos"]
    C = Couche(len(r), p["etui"], 1.0, 0.37)
    C.c *= (1 + 0.10 * (bruit3(P, 2.5, 71) - 0.5))[:, None]
    cul = doux(T["nor"][:, 1], 0.7, 0.9)
    C.pose(cul * trait(r - 2.3, 0.26, 0.1), rgb(96, 72, 40), 0.8, 0.5)
    C.pose(cul * (1 - doux(r, 1.7, 2.0)), p["amorce"], 1.0, 0.36)
    C.pose(cul * trait(r - 4.1, 0.22, 0.1) * 0.7, rgb(112, 84, 46), 0.85, 0.5)
    C.pose(doux(-y, -F.CY1 + 34.2, -F.CY1 + 34.6), p["plomb"], 1.0, 0.40)
    C.pose(0.5 * doux(T["ar"], 0.4, 0.95) * doux(T["ao"], 0.6, 0.9), p["laiton_c"])
    return C


def barillet(T, p, zone):
    P, N = T["pos"], T["nor"]
    X, Y, Z = P.T
    g = np.rint(T["loc"][:, 0]).astype(int)
    aa = aa_(T)
    C, s, an, r = tourne_(T, p, p["bar"], 52, (0.0, F.ZC), 0.385)
    # le jour tourne avec le fût : légère variation d'une face à l'autre, pour que la rotation se voie
    C.c *= (1 + 0.05 * np.sin(an * 6 + 0.8))[:, None]
    cyl = (g == 30).astype(np.float32)
    for y0, l, f in ((-39.2, 0.32, 0.85), (-7.55, 0.30, 0.85)):
        C.pose(f * trait(Y - y0, l, aa) * cyl, p["ti_c"], 0.5, 0.5)
        C.pose(0.5 * trait(np.abs(Y - y0) - l - 0.25, 0.16, aa) * cyl, p["fil"])
        C.h -= 0.22 * (1 - doux(np.abs(Y - y0), l - 0.15, l + 0.2)) * cyl
    C.pose(0.75 * (g == 31), p["poli"], p["ac_m"], 0.34)
    C.pose(0.65 * (g == 33), p["filet"], 0.6, 0.45)
    face = (g == 32).astype(np.float32)
    C.pose(0.30 * face, p["ti_a"], 0.75, 0.44)
    for i in range(6):
        a = math.radians(60 * i)
        q = np.hypot(X - F.OFF_CH * math.sin(a), Z - F.ZC - F.OFF_CH * math.cos(a))
        C.pose(trait(q - F.R_CH - 0.55, 0.34, aa) * face, p["poli"], p["ac_m"], 0.34)
    k = (g == 34).astype(np.float32)
    if zone == "cannelure":
        n = bruit3(P, 9.0, 55)
        C.c = np.tile(np.asarray(p["cann"], np.float32), (len(Y), 1)) * (1 + 0.10 * (n - 0.5))[:, None]
        C.m[:], C.r[:] = p["rain_m"], 0.50
        C.h[:] = 0
        C.c *= (0.80 + 0.35 * doux(Y, -36, -12))[:, None]
    else:
        C.pose(0.8 * k, p["ti_c"], 0.5, 0.5)
    C.pose(0.6 * doux(T["ar"], 0.35, 0.95) * doux(T["ao"], 0.55, 0.9) * (g < 34), p["fil"], p["ac_m"], 0.34)
    C.pose(0.5 * (1 - doux(T["ao"], 0.25, 0.7)) * (g < 33), p["ti_c"])
    return C


def chien(T, p):
    C = acier(T, p, p["bar"], "z", 33)
    P, N = T["pos"], T["nor"]
    aa = aa_(T)
    # stries de la crête, en travers
    u = (P[:, 1] * 0.94 + P[:, 2] * 0.34)
    k = doux(np.abs(P[:, 0]), -1, 0) * doux(N[:, 2], 0.25, 0.5) * (P[:, 1] > 35.0) * (P[:, 1] < 42.2) * (P[:, 2] > 74)
    f = (u / 1.25) % 1.0
    t = trait(f - 0.5, 0.20, aa / 1.25) * k
    C.pose(t, p["creux"], 0.5, 0.55)
    C.h -= 0.35 * t
    return C


def hausse(T, p):
    C = titane(T, p, 1.0)
    P, N = T["pos"], T["nor"]
    k = doux(N[:, 1], 0.75, 0.92)                                  # la face que voit le tireur : mate et sombre, le guidon ressort
    C.pose(0.7 * k, p["mire"], 0.35, 0.64)
    return C


def carcasse(T, p):
    C = titane(T, p, bois=p["bois_c"])
    P, N = T["pos"], T["nor"]
    X, Y, Z = P.T
    aa = aa_(T)
    g = np.rint(T["loc"][:, 0]).astype(int)
    # la longue rainure « pilule » du dessus de la bande (celle que le joueur a sous les yeux)
    k = (N[:, 2] > 0.9) & (np.abs(X) < F.X_BANDE) & (Z > 80.0) & (Y < 6.5) & (g == 2)
    if k.any():
        a, b = -62.0, 0.5
        q = np.hypot(X, np.maximum(0, np.maximum(a - Y, Y - b)))
        d = np.abs(q - 4.1)
        t = trait(d, 0.95, aa) * k
        C.pose(t, p["rain"], p["rain_m"], 0.58)
        C.pose(0.7 * trait(d - 1.15, 0.22, aa) * k, p["filet"])
        C.h -= 0.55 * (1 - doux(d, 0.65, 1.05)) * k
    # pontet : le joint des deux flasques court au milieu
    k = (Z < 2.0) & (np.abs(X) < 4.4) & (g == 2)
    t = trait(X, 0.5, aa) * k
    C.pose(t, p["trou"], p["rain_m"], 0.6)
    C.h -= 0.3 * (1 - doux(np.abs(X), 0.2, 0.7)) * k
    return C


def crosse(T, p):
    """les manches : chaque flanc est fait de deux flasques, le joint court sur le chant, du haut au bas"""
    C = titane({**T, "sens": "z"}, p, bois=p["bois"])
    fente(C, T, p, 8.9, 0.5)
    return C


def matiere(zone, piece, T, p):
    if p.get("carc") and piece in ("Corps_Carcasse", "Grue"):         # la carcasse peut avoir son propre métal (les manches et les bras gardent le leur)
        p = {**p, **p["carc"]}
    if zone == "titane":
        if piece == "Corps_Crosse":
            return crosse(T, p)
        if piece.startswith("Manche_"):
            return bras(T, p)
        return carcasse(T, p) if piece == "Corps_Carcasse" else titane(T, p, bois=p["bois_c"])
    if zone == "cache":
        return Couche(len(T["pos"]), p["ti_c"], 0.4, 0.6)
    if zone == "ame":
        return Couche(len(T["pos"]), rgb(24, 25, 27), 0.3, 0.62)
    if zone in ("barillet", "cannelure"):
        return barillet(T, p, zone)
    if zone == "goujon":
        C = titane(T, p)
        C.pose(1.0 * (np.rint(T["loc"][:, 0]) != 1), p["goujon"], p["goujon_m"], 0.42)
        C.pose(0.8 * (np.rint(T["loc"][:, 0]) == 1), np.minimum(np.asarray(p["goujon"]) * 1.25 + 0.06, 1), p["goujon_m"], 0.38)
        return C
    if zone == "lunette":
        C, s, an, r = tourne_(T, p, p["contre"], 58, (0.0, 60.0), 0.34)
        return C
    if zone == "detente":
        return acier(T, p, p["bar"], "z", 36)
    return {"acier": acier, "lame": lame, "tube": tube, "vis": vis, "laiton": laiton, "etui": etui, "chien": chien, "hausse": hausse}[zone](T, p)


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


def peindre(p=None, dossier=ICI, prefixe="Switchback", cartes=("Couleur", "Metal", "Rugosite", "Normale")):
    """p = palette (palettes.palette(nom)) ; rend les cartes écrites"""
    t0 = time.time()
    p = p or Pa.palette()
    ch = lambda n: os.path.join(ICI, "_cache", n)
    if not _R:
        D = np.load(ch("geo.npz"))
        G, M, Q, K = rasteriser(D)
        plein = M >= 0
        # pas encore cuit : on peint quand même (essai), sans ombre ni arête
        ao, ar = (np.load(ch(n)).astype(np.float32) / 255 if os.path.exists(ch(n)) else np.full((RES, RES), v, np.float32) for n, v in (("ombre.npy", 1.0), ("arete.npy", 0.0)))
        # le bord que Cycles n'a pas cuit reprend la valeur d'à côté
        vus = plein.copy()
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            vus &= np.roll(plein, d, (0, 1))
        etaler([ao, ar], vus, 3)
        _R.update(G=G, M=M, Q=Q, K=K, plein=plein, ao=ao, ar=ar, zones=[str(z) for z in D["zones"]], pieces=[str(z) for z in D["pieces"]])
        print("  rasterisé en %.1f s, atlas rempli à %.0f %%" % (time.time() - t0, 100 * plein.mean()), flush=True)
    G, M, Q, K, plein, ao, ar = (_R[k] for k in ("G", "M", "Q", "K", "plein", "ao", "ar"))
    C_, M_, R_, H_ = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32), np.zeros((RES, RES), np.float32)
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
            C_[k], M_[k], R_[k], H_[k] = C.c, C.m, C.r, C.h
    etaler([C_, M_, R_, H_], plein, 4)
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
    for nom, a in (("Couleur", C_), ("Metal", M_), ("Rugosite", R_), ("Normale", N_)):
        if nom in cartes:
            ecrire(a, os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
    print("PEINT en %.1f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    peindre(Pa.palette(a[0] if a else "Base"), a[1] if len(a) > 1 else ICI)
