# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau ANDROMEDA v3 : LA PEINTURE. Écrit les cartes 2048 de l'atlas (numpy + OpenImageIO), d'après _cache/ (build_andromeda.py -- cuire).
  python.exe -I -B peindre_andromeda.py              Andromeda_{Couleur,Metal,Rugosite,Normale,Emissif}.png
  python.exe -I -B peindre_andromeda.py couleurs     couleurs/K_Andromeda_<Nom>_{Couleur,Emissif}.png
  puis masques_gris.py (Roblox veut un masque gris pour la lueur).
Pour chaque texel on connaît sa place exacte sur le couteau (x, u, v) : tout se peint EN VOLUME. Le ciel vient de ciel_andromeda.py, le même sur la lame et l'anneau.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import numpy as np
import formes_andromeda as Fo, palettes_andromeda as Pa, ciel_andromeda as Ci
from formes_andromeda import doux
from ciel_andromeda import bruit, fbm, rgb
RES = 2048


def vol(P, f, n=4, g=0):
    x, y, z = P[:, 0] * f, P[:, 1] * f, P[:, 2] * f
    return 0.5 * fbm(y + 0.61 * x, z - 0.53 * x, n, g) + 0.5 * fbm(x + 0.37 * y + 11, z + 0.41 * y + 5, n, g + 9)


# ------------------------------------------------------------------ rasterisation (la même que les autres couteaux)
def rasteriser(D):
    P, N = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES, 3), np.float32)
    M, Q = np.full((RES, RES), -1, np.int8), np.zeros((RES, RES), np.int8)
    B = np.full((RES, RES), -9.0, np.float32)
    for uv, p, n, m, q in zip(D["uv"] * RES, D["pos"], D["nor"], D["mat"], D["pl"]):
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
        M[z][k], Q[z][k] = m, q
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    return P, N, M, Q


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


def combler(c, plein):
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
    """couleur, métal, rugosité, hauteur (studs), lueur (RVB)"""

    def __init__(s, n, c, m, r):
        s.c = np.tile(np.asarray(c, np.float32), (n, 1))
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
        return s


def bande(x, a, b, aa):
    return doux(x, a - aa, a + aa) * (1 - doux(x, b - aa, b + aa))


# ------------------------------------------------------------------ distances rapides : une grille par contour, lue en bilinéaire
_CH = {}


def champ(nom, C, pas=0.004, ferme=True):
    """distance signée au contour C (négative dedans), pour des points (n, 2)"""
    if nom not in _CH:
        o, h = C.min(0) - 0.12, C.max(0) + 0.12
        n = np.ceil((h - o) / pas).astype(int) + 1
        U, V = np.meshgrid(o[0] + np.arange(n[0]) * pas, o[1] + np.arange(n[1]) * pas)
        _CH[nom] = (o, pas, Fo.distance(np.stack([U, V], -1), C, ferme).astype(np.float32))
    o, p, T = _CH[nom]

    def lire(q):
        x, y = np.clip((q[:, 0] - o[0]) / p, 0, T.shape[1] - 1.001), np.clip((q[:, 1] - o[1]) / p, 0, T.shape[0] - 1.001)
        i, j = x.astype(int), y.astype(int)
        a, b = (x - i).astype(np.float32), (y - j).astype(np.float32)
        return (T[j, i] * (1 - a) + T[j, i + 1] * a) * (1 - b) + (T[j + 1, i] * (1 - a) + T[j + 1, i + 1] * a) * b
    return lire


_COTES = {}


def cotes(q):
    """les fines côtes du haut du dos : le profil de la silhouette elle-même, prolongé vers l'intérieur (il tombe donc toujours en face). 0 dans le creux, 1 sur la côte ; et la part où il y en a"""
    if not _COTES:
        C = Fo.SECTIONS["dos"]
        C = C[np.argsort(C[:, 0])]
        C = C[(C[:, 0] > 0.74 * Fo.ECHELLE) & (C[:, 0] < 1.14 * Fo.ECHELLE)]
        g = np.arange(C[0, 0], C[-1, 0], 0.001)
        v = np.interp(g, C[:, 0], C[:, 1])
        n = 45
        f = np.convolve(np.pad(v, n, mode="edge"), np.ones(2 * n + 1) / (2 * n + 1), "valid")
        r = f - v                                                                  # + = la silhouette sort
        am = np.sqrt(np.convolve(np.pad(r * r, n, mode="edge"), np.ones(2 * n + 1) / (2 * n + 1), "valid")) + 1e-5
        _COTES.update(g=g, r=0.5 + 0.5 * np.clip(r / (1.3 * am), -1, 1), f=doux(am, 0.0009, 0.0018), pente=np.gradient(f, g))
    g = _COTES["g"]
    # elles sont perpendiculaires au dos : on remonte le long de la normale
    u0 = q[:, 0]
    d = champ("manche", Fo.MANCHE)(q)
    p = np.interp(u0, g, _COTES["pente"])
    u1 = u0 + d * p / np.sqrt(1 + p * p) * -1.0
    return np.interp(u1, g, _COTES["r"]).astype(np.float32), (np.interp(u1, g, _COTES["f"]) * (u1 > g[0]) * (u1 < g[-1])).astype(np.float32)


# ------------------------------------------------------------------ LES MATIÈRES
ACIER_M = 0.62                                      # le fil n'est pas 100 % métal : il reste gris clair quand il ne reflète que du sombre
def laque(C, i, c, e, k=1.0):
    """le ciel sous une laque brillante, sur l'acier"""
    C.c[i], C.e[i] = c, e * k
    C.m[i], C.r[i] = 0.25, 0.36


loin_ = lambda P: doux(np.hypot(P[:, 1] - Fo.NOYAU[0], P[:, 2] - Fo.NOYAU[1]), 0.10, 0.34)


def p_lame(P, ao, ar, aa, pal, loc, nom):
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    n = len(P)
    s = np.clip(loc[:, 0] / Fo.L_LAME, -0.06, 1)
    Q, _ = Fo.lame_rangs(s)
    Q = Q.astype(np.float32)
    L = loc[:, 0]
    C = Couche(n, p["acier_d"], 1.0, 0.38)
    c, e = Ci.ciel(P[:, 1], P[:, 2], pal, nom == "lame")                           # sur les tranches, pas d'étoiles : elles s'étireraient en traits
    laque(C, slice(None), c, e)
    k = doux(s, Fo.S_NOTCH + 0.0005, Fo.S_NOTCH + 0.0035)                          # le tranchant commence au petit cran
    q = loc[:, 1] if nom == "lame" else np.zeros(n, np.float32) if nom == "lame_fil" else Q[:, 8]
    g = 0.55 * bruit(L * 260, q * 14, 20) + 0.45 * bruit(L * 560, q * 22, 22) - 0.5
    if nom == "lame":
        # la ligne de meulage accroche la lumière ; le chanfrein du dos est un peu usé
        g0 = np.clip((q - Q[:, 1]) / np.maximum(Q[:, 5] - Q[:, 1], 1e-4), 0, 1)     # 0 au bord de l'acier, 1 à la ligne de meulage
        C.c *= (1 - 0.16 * loin_(P) * doux(g0, 0.35, 0.97) * (1 - doux(q, Q[:, 5] - 0.003, Q[:, 5] + 0.003)) * doux(s, 0.05, 0.16))[:, None]           # le haut de la gorge est à l'ombre
        loin = loin_(P)                     # elle s'efface sur le coeur : un trait clair y ferait une rayure
        C.pose(0.20 * loin * np.exp(-((q - Q[:, 5] - 0.0015) / 0.0040) ** 2) * doux(s, 0.03, 0.12), p["bras1"])
        ch = doux(q, Q[:, 7] - aa, Q[:, 7] + aa)
        C.pose(0.20 * ch, p["bras1"])
        C.pose(0.45 * np.exp(-((q - Q[:, 7]) / 0.0036) ** 2) * doux(vol(P, 22, 3, 41), 0.42, 0.60), p["acier_f"], 0.8, 0.36)
        # le fil d'acier : du vrai acier, affûté en travers, un filet clair tout au bord
        f = (1 - doux(q, Q[:, 1] - aa, Q[:, 1] + aa)) * k
        t = np.clip(q / np.maximum(Q[:, 1], 1e-4), 0, 1)
        a = p["acier_f"] + (p["acier_d"] - p["acier_f"]) * doux(t, 0.15, 0.95)[:, None]
        C.pose(f, a * (1 + 0.13 * g)[:, None], ACIER_M, 0.38)
        C.pose(f * (1 - doux(t, 0.20, 0.34)), p["fil"], ACIER_M, 0.35)
        C.e *= (1 - f)[:, None]
        C.h += 0.00045 * g * f
        C.pose(0.85 * k * np.exp(-((q - Q[:, 1] - 0.0022) / 0.0030) ** 2), p["ciel0"] * 0.55, 0.3, 0.42)           # l'ombre à la limite de la laque
    elif nom == "lame_fil":
        C.pose(k, p["fil"] * (1 + 0.05 * g)[:, None], ACIER_M, 0.35)
        C.e *= (1 - k)[:, None]
    else:
        C.c *= 0.86
    C.c *= (0.45 + 0.55 * doux(ao, 0.05, 0.75))[:, None]
    C.e *= (0.35 + 0.65 * doux(ao, 0.05, 0.60))[:, None]
    return C


def p_anneau(P, ao, ar, aa, pal, loc, nom):
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    C = Couche(len(P), p["ciel0"], 0.25, 0.36)
    c, e = Ci.ciel(P[:, 1], P[:, 2], pal, nom == "anneau")
    laque(C, slice(None), c, e)
    if nom != "anneau":
        C.c *= 0.88
    n = vol(P, 26, 3, 44)
    C.pose(0.16 * np.clip(ar, 0, 1), p["bras1"])
    C.pose(0.70 * np.clip(ar * 1.2, 0, 1) * doux(n, 0.50, 0.66), p["acier_f"], 0.85, 0.36)      # la laque s'est usée sur les arêtes
    C.c *= (0.45 + 0.55 * doux(ao, 0.05, 0.75))[:, None]
    C.e *= (0.35 + 0.65 * doux(ao, 0.05, 0.60))[:, None]
    return C


def p_manche(P, ao, ar, aa, pal, loc, nom):
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    n = len(P)
    q = P[:, 1:3].astype(np.float32)
    C = Couche(n, p["manche"], 0.0, 0.58)
    g = vol(P, 170, 3, 50)
    g2 = vol(P, 6, 3, 56)
    C.c *= (0.90 + 0.14 * g + 0.10 * (g2 - 0.5))[:, None]
    C.h = 0.0006 * g
    plat = nom == "manche"
    d = -champ("manche", Fo.MANCHE)(q)
    co, cf = cotes(q)
    ba = np.interp(q[:, 0], *np.array(sorted(map(tuple, Fo.BANDE))).T)               # la limite de la bande lisse du dos
    dos = (1 - doux(q[:, 1] - ba, -0.004, 0.004)) * (q[:, 0] < 1.19 * Fo.ECHELLE) * (q[:, 0] > 0.28 * Fo.ECHELLE)
    if plat:
        dp, dl, db = (champ(k, c)(q) for k, c in (("panneau", Fo.PANNEAU), ("platine", Fo.PLATINE), ("barre", Fo.BARRE)))
        cr = np.min([champ("cran%d" % i, Fo.capsule(a, b, Fo.R_CRAN))(q) for i, (a, b) in enumerate(Fo.CRANS)], 0)
        dd = np.min([np.linalg.norm(q - c, axis=1) / r for c, r in Fo.DOIGTS], 0)
        creux = (1 - doux(dd, 0.985, 1.015)) * doux(dl, 0.0, 0.004)
        libre = doux(dp, 0.006, 0.010) * doux(dl, 0.006, 0.010) * doux(cr, 0.006, 0.012) * (1 - dos) * doux(d, 0.004, 0.012)
        # --- le quadrillé : fin sur le plat, plus gros dans les creux des doigts
        a_ = math.radians(6)
        u, v = q[:, 0] * math.cos(a_) + q[:, 1] * math.sin(a_), -q[:, 0] * math.sin(a_) + q[:, 1] * math.cos(a_)
        r1, r2 = Fo.quadrille(u, v, 1.0), Fo.quadrille(u, v, 1.45)
        r = r1 * (1 - creux) + r2 * creux
        li = np.exp(-((dd - 1.0) * 0.15 / 0.0045) ** 2) * libre * (np.abs(dl) > 0.004)   # le trait qui borde chaque creux
        r = r * (1 - li)
        C.h += 0.0042 * r * libre * (1 + 0.5 * creux)
        C.pose(0.62 * libre * (1 - r), p["manche_s"], 0.0, 0.66)
        C.pose(0.42 * libre * doux(r, 0.55, 1.0), p["manche_a"], 0.0, 0.50)
        # --- le panneau strié
        st = Fo.stries(q[:, 1] + 0.10 * (q[:, 0] - 1.6) ** 2)
        k = 1 - doux(dp, -0.0075, -0.0045)
        C.pose(k, p["manche"] * (1.16 + 0.10 * (g - 0.5))[:, None], 0.0, 0.50)
        C.pose(0.85 * k * (1 - st), p["manche_s"], 0.0, 0.66)
        C.h += 0.0028 * st * k
        # --- la platine grainée, sa barre lisse ; quelques poussières d'étoiles, éteintes
        k = 1 - doux(dl, -0.0075, -0.0045)
        C.pose(k, p["manche"] * (1.02 + 0.26 * (vol(P, 90, 2, 58) - 0.5))[:, None], 0.0, 0.56)
        kb = 1 - doux(db, -0.0065, -0.0035)
        C.pose(kb, p["manche"] * (0.80 + 0.08 * (bruit(q[:, 0] * 6, q[:, 1] * 260, 59) - 0.5))[:, None], 0.15, 0.42)
        C.h *= 1 - 0.8 * kb
        rng = np.random.default_rng(8)
        lo, hi = Fo.PLATINE.min(0), Fo.PLATINE.max(0)
        for _ in range(46):
            c_, t = lo + rng.random(2) * (hi - lo), rng.choice([0.0026, 0.0026, 0.0026, 0.0042])
            z = np.nonzero((np.abs(q[:, 0] - c_[0]) < 0.02) & (np.abs(q[:, 1] - c_[1]) < 0.02))[0]
            i = 0.62 * np.exp(-(np.linalg.norm(q[z] - c_, axis=1) / t) ** 4) * (dl[z] < -0.012) * (np.abs(db[z]) > 0.005)
            C.c[z] += ((p["bras1"] if rng.random() < 0.6 else p["neb1"]) * 0.80 - C.c[z]) * i[:, None]
        for x in (dp, dl, db):                                                    # un trait sombre au pied de chaque marche
            C.pose(0.70 * np.exp(-((x + 0.004) / 0.0032) ** 2), p["manche_s"] * 0.7, 0.0, 0.7)
        C.pose(0.75 * (1 - doux(cr, -0.005, 0.0)), p["manche_s"], 0.0, 0.62)
        C.pose(0.35 * np.exp(-((cr - 0.004) / 0.004) ** 2), p["manche_a"])
    else:
        if nom in ("chant_creux", "chant_bec"):
            r = Fo.quadrille(loc[:, 0], loc[:, 1] + 0.01, 1.45)
            C.h += 0.0045 * r
            C.pose(0.55 * (1 - r), p["manche_s"], 0.0, 0.66)
            C.pose(0.35 * doux(r, 0.55, 1.0), p["manche_a"], 0.0, 0.50)
    # --- les fines côtes du haut du dos
    k = cf * (dos if plat else float(nom == "chant_dos")) * (1 - doux(d, 0.050, 0.064))
    C.pose(0.75 * k * (1 - co), p["manche_s"], 0.0, 0.66)
    C.pose(0.45 * k * doux(co, 0.6, 1.0), p["manche_a"], 0.0, 0.5)
    C.h += 0.0045 * co * k
    C.pose(0.50 * np.clip(ar, 0, 1), p["manche_a"], 0.0, 0.48)
    C.c *= (0.45 + 0.55 * doux(ao, 0.08, 0.80))[:, None]
    return C


def p_vis(P, ao, ar, aa, pal, loc, nom):
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    if nom == "point":
        C = Couche(len(P), p["point"], 0.0, 0.36)
        r = np.hypot(*(P[:, 1:3] - Fo.POINT).T) / Fo.R_POINT
        C.c *= (1.0 - 0.45 * doux(r, 0.78, 1.0))[:, None]
        return C
    c = Fo.VIS[int(nom[3:])]
    x, y = (P[:, 1] - c[0]) / Fo.R_VIS, (P[:, 2] - c[1]) / Fo.R_VIS
    r = np.hypot(x, y)
    C = Couche(len(P), p["vis"], 0.68, 0.36)                                     # pas 100 % métal : elles restent argent à l'ombre
    g = bruit(r * 30, np.arctan2(y, x) * 2 + 9, 75) - 0.5
    C.c *= (0.97 + 0.12 * g)[:, None]
    a = 0.35 + 1.0 * int(nom[3:])
    t = Fo.torx((x * math.cos(a) - y * math.sin(a)) * 0.86, (x * math.sin(a) + y * math.cos(a)) * 0.86)
    C.pose(0.94 * t, p["vis_s"] * 0.55, 0.9, 0.55)
    C.h -= 0.006 * t
    C.pose(0.35 * np.exp(-((r - 0.80) / 0.05) ** 2), p["vis_s"], 0.9, 0.42)
    C.pose(0.70 * doux(r, 0.985, 1.0), p["vis_s"] * 0.8, 0.9, 0.5)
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
    a = np.ascontiguousarray(a[::-1])
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    if not b.write(f):
        raise RuntimeError(b.geterror())
    print("  écrit", os.path.basename(f), flush=True)


_ETAT = {}


def preparer():
    if _ETAT:
        return _ETAT
    t0 = time.time()
    ch = lambda n: os.path.join(ICI, "_cache", n)
    D = np.load(ch("geo.npz"))
    P, N, M, Q = rasteriser(D)
    place, noms = D["place"], [str(n) for n in D["planches"]]
    K = place[:, 2][Q].astype(np.float32)
    Y, X = np.mgrid[0:RES, 0:RES].astype(np.float32) + 0.5
    pl = place[Q]
    a, b = X - pl[..., 0], Y - pl[..., 1]
    tourne = pl[..., 3] > 0.5
    a, b = np.where(tourne, b, a), np.where(tourne, a, b)
    loc = np.stack([a / pl[..., 2] + pl[..., 4], b / pl[..., 2] + pl[..., 5]], -1).astype(np.float32)
    ao, ar = np.load(ch("ombre.npy")).astype(np.float32) / 255, np.load(ch("arete.npy")).astype(np.float32) / 255
    for c in (ao, ar):
        c[...] = sum(np.roll(c, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
    _ETAT.update(P=P, M=M, Q=Q, K=K, loc=loc, ao=ao, ar=ar, noms=noms)
    print("  rasterisé en %.1f s, atlas rempli à %.0f %%" % (time.time() - t0, 100 * (M >= 0).mean()), flush=True)
    return _ETAT


def peindre(pal, base, suffixes=("Couleur", "Metal", "Rugosite", "Normale", "Emissif")):
    t0 = time.time()
    E = preparer()
    P, M, Q, K, loc, ao, ar = (E[k] for k in ("P", "M", "Q", "K", "loc", "ao", "ar"))
    plein = M >= 0
    c, m, r = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32)
    h, e = np.zeros((RES, RES), np.float32), np.zeros((RES, RES, 3), np.float32)
    for j, nom in enumerate(E["noms"]):
        i = np.nonzero(plein & (Q == j))
        if not len(i[0]):
            continue
        if nom.startswith("cache_"):
            C = Couche(len(i[0]), rgb(pal["manche"]), 0.0, 0.5)
        else:
            f = p_lame if nom.startswith("lame") else p_anneau if nom.startswith("anneau") else p_vis if nom.startswith(("vis", "point")) else p_manche
            C = f(P[i], ao[i], ar[i], 0.8 / float(K[i][0]), pal, loc[i], nom)
        c[i], m[i], r[i], h[i], e[i] = C.c, C.m, C.r, C.h, C.e
    large, KK = plein.copy(), K.copy()
    etaler([c, m, r, h, e, KK], large, 6)
    for _ in range(6):
        large |= np.roll(large, 1, 0) | np.roll(large, -1, 0) | np.roll(large, 1, 1) | np.roll(large, -1, 1)
    for a in (c, m, r):
        combler(a, large)
    c = np.clip(c, 0, 235 / 255)                                                      # au-dessus, Roblox brûle
    r = np.clip(r, 0.33, 1)                                                           # pièges de Roblox : ciel blanc sous 0,32 ; métal sombre = noir pur
    k = c.max(-1)
    z = (m > 0.86) & (k < 86 / 255)
    c[z] *= (86 / 255 / np.maximum(k[z], 1e-3))[:, None]
    if "Normale" in suffixes:
        n = normale(h, KK)
        n[M < 0] = (0.5, 0.5, 1.0)
        bord = plein & ~(np.roll(plein, 1, 0) & np.roll(plein, -1, 0) & np.roll(plein, 1, 1) & np.roll(plein, -1, 1))
        n[bord] = (0.5, 0.5, 1.0)
    for s in suffixes:
        ecrire({"Couleur": lambda: c, "Metal": lambda: m, "Rugosite": lambda: r, "Normale": lambda: n, "Emissif": lambda: e}[s](), base + "_%s.png" % s)
    print("PEINT %s en %.1f s" % (os.path.basename(base), time.time() - t0), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if "couleurs" in a:
        os.makedirs(os.path.join(ICI, "couleurs"), exist_ok=True)
        for n in [x for x in a if x in Pa.COULEURS] or list(Pa.COULEURS):
            peindre(Pa.palette(n), os.path.join(ICI, "couleurs", "K_Andromeda_" + n), ("Couleur", "Emissif"))
    else:
        peindre(Pa.palette(), os.path.join(ICI, "Andromeda"))
