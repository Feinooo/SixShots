# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau ANDROMEDA : LA PEINTURE. Écrit les cartes 2048 de l'atlas (numpy + OpenImageIO), d'après _cache/ (cuire_andromeda.py).
  python.exe -I -B peindre_andromeda.py              les 5 cartes : Andromeda_Couleur, _Metal, _Rugosite, _Normale, _Emissif.png
  python.exe -I -B peindre_andromeda.py couleurs     les 4 couleurs : couleurs/K_Andromeda_<Nom>_Couleur.png et _Emissif.png

Pour chaque texel on connaît sa place exacte sur le couteau : tout se peint EN VOLUME, par calcul.
LA GALAXIE est une seule fonction du plan de la lame (galaxie()) : le disque qui tourne et la fenêtre la lisent au même endroit, donc rien ne se
coupe au repos. Noyau, deux bras en spirale logarithmique, poussières sombres au bord intérieur des bras, foyers roses, étoiles de trois tailles ;
le bras du haut se déroule dans le croissant jusqu'à la pointe.
Émissif : un masque RVB presque neutre, car Roblox le MULTIPLIE par la carte de couleur.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_andromeda as Fo, palettes_andromeda as Pa
from formes_andromeda import doux
RES = 2048
ACIER, NUIT, OR, CONST, ORBITE, PLANETE, GALAXIE = range(7)
rgb = lambda c: np.array(c, np.float32) / 255

_G = {}


def bruit(X, Y, g=0):
    if g not in _G:
        _G[g] = np.random.default_rng(700 + g).random((256, 256)).astype(np.float32)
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


# ------------------------------------------------------------------ rasterisation (lasttrain)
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


# ------------------------------------------------------------------ LA GALAXIE
R0 = Fo.R_DISQUE
ENROULE, PHASE = 2.35, 0.10                         # enroulement des bras ; où ils passent


def proche(U, V):
    """(s, écart à la ligne médiane) du point (u, v) : pour les texels du disque"""
    g = np.linspace(0.02, 0.62, 240)
    p, t = Fo.mediane(g)
    s = np.zeros(len(U), np.float32)
    for k in range(0, len(U), 40000):
        d = (U[k:k + 40000, None] - p[None, :, 0]) ** 2 + (V[k:k + 40000, None] - p[None, :, 1]) ** 2
        s[k:k + 40000] = g[np.argmin(d, 1)]
    for _ in range(2):
        p, t = Fo.mediane(s)
        s = s + ((U - p[:, 0]) * t[:, 0] + (V - p[:, 1]) * t[:, 1]) / Fo.L_LAME
    p, t = Fo.mediane(s)
    return s, -(U - p[:, 0]) * t[:, 1] + (V - p[:, 1]) * t[:, 0]


def semis():
    """les étoiles : (u, v, taille, sorte). Tirées une fois pour toutes dans la fenêtre."""
    rng = np.random.default_rng(31)
    def dans(n, marge, s0=0.05, s1=0.82):
        o = []
        while len(o) < n:
            s = rng.uniform(s0, s1)
            _, _, c, g = Fo.lame_rangs(np.array([s]))
            if rng.random() > g[0] / 0.20:
                continue
            q = c[0] + rng.uniform(-1, 1) * max(g[0] - marge, 0)
            o.append(Fo.lame_point(np.array([s]), np.array([q]))[0])
        return o
    L = [(*p, rng.uniform(0.0026, 0.0042), 0) for p in dans(430, 0.006)]
    L += [(*p, rng.uniform(0.0062, 0.0085), 1) for p in dans(46, 0.016)]
    petites = len(L)
    # les neuf grandes : posées à la main (s, place en travers -1..1, taille), pour que le croissant scintille jusqu'à la pointe
    for s, k, t in ((0.145, 0.55, 0.0110), (0.185, -0.62, 0.0125), (0.395, 0.72, 0.0130), (0.430, -0.58, 0.0115), (0.520, 0.15, 0.0140), (0.590, -0.50, 0.0100), (0.655, 0.28, 0.0115), (0.735, -0.05, 0.0100), (0.300, 0.86, 0.0095)):
        _, _, c, g = Fo.lame_rangs(np.array([s]))
        L.append((*Fo.lame_point(np.array([s]), c + k * g)[0], t, 2))
    G = np.array([l[:2] for l in L[petites:]])                                      # aucune petite collée à une grande
    return [l for l in L[:petites] if np.hypot(*(G - l[:2]).T).min() > 0.024] + L[petites:]


def galaxie(U, V, s, k, pal):
    """couleur (n, 3) 0..1, lueur (n, 3), pour les points (u, v) du plan ; s = place sur la lame, k = place en travers de la fenêtre (-1..1)"""
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    X, Y = (U - Fo.DISQUE[0]) / R0, (V - Fo.DISQUE[1]) / R0
    r = np.hypot(X, Y) + 1e-6
    th = np.arctan2(Y, X)
    lr = np.log(r)
    psi = th - ENROULE * lr - PHASE
    # bruit étiré le long des bras (même valeur de part et d'autre du raccord d'angle)
    cs, sn = np.cos(psi), np.sin(psi)
    n1 = fbm(cs * 2.6 + lr * 3.4 + 20, sn * 2.6 - lr * 1.3 + 20, 4, 10)
    n2 = fbm(X * 7.5 + 40, Y * 7.5 + 40, 4, 20)
    n3 = fbm(X * 3.0 + 9 + 0.8 * n2, Y * 3.0 + 9 - 0.8 * n1, 4, 30)
    tors = 0.55 * (n1 - 0.5) + 0.35 * (n2 - 0.5)
    onde = 0.5 + 0.5 * np.cos(2 * psi + tors * 2.2)
    bras = onde ** 1.75
    env = doux(r, 0.12, 0.34) * np.exp(-np.maximum(r - 0.80, 0) / 0.42)
    fond = 0.44 * np.exp(-r / 0.46)
    grumeau = 0.50 + 1.05 * doux(n1, 0.30, 0.72)
    fins = (0.5 + 0.5 * np.cos(2 * psi + 2.5 + tors * 3.0)) ** 3 * doux(r, 0.34, 0.55) * np.exp(-np.maximum(r - 0.85, 0) / 0.35)      # deux bras secondaires, plus pâles
    lum = fond + 0.98 * bras * env * grumeau + 0.34 * fins * grumeau
    # le bras du haut se déroule dans le croissant : une voie lactée fendue, qui s'affine vers la pointe
    flot = 0.10 * np.sin(s * 21 + 1.0) + 0.30 * (n3 - 0.5)
    voie = np.exp(-((k - 0.02 - flot) / (0.50 - 0.18 * doux(s, 0.45, 0.80))) ** 2) * doux(s, 0.34, 0.50) * (1 - 0.72 * doux(s, 0.60, 0.83))
    fente = np.exp(-((k + 0.06 - 1.4 * flot + 0.18 * np.sin(s * 34)) / 0.17) ** 2) * doux(n2, 0.36, 0.58)
    lum = np.maximum(lum, 0.90 * voie * (0.42 + 0.95 * doux(n3 * 0.55 + n2 * 0.45, 0.34, 0.66)))
    # poussières : au bord intérieur des bras, et la fente de la voie lactée
    lane = (0.5 + 0.5 * np.cos(2 * psi - 1.55 + tors * 2.6)) ** 5 * doux(r, 0.16, 0.34) * (1 - doux(r, 1.05, 1.5)) * doux(n2, 0.30, 0.52)
    sombre = np.clip(np.maximum(0.92 * lane, 0.80 * fente * doux(voie, 0.25, 0.7)), 0, 1)
    lum = lum * (1 - 0.86 * sombre)
    # rampe de couleur : ciel, bras, clair ; près du centre, la lumière est chaude
    def rampe(x, pts):
        c = np.zeros((len(x), 3), np.float32)
        xs = [a for a, _ in pts]
        for j in range(3):
            c[:, j] = np.interp(x, xs, [b[j] for _, b in pts])
        return c
    nuage = 0.16 * doux(n3, 0.40, 0.75)
    c = rampe(np.clip(lum + nuage, 0, 1.25), [(0, p["ciel0"]), (0.16, p["ciel1"]), (0.44, p["bras0"]), (0.80, p["bras1"]), (1.15, p["bras2"])])
    c += (p["poussiere"] - c) * (0.72 * sombre)[:, None]
    chaud = np.exp(-(r / 0.36) ** 2)
    c += (rampe(np.clip(lum + 0.35 * chaud, 0, 1), [(0, p["poussiere"]), (0.5, p["noyau1"] * 0.75), (1.0, p["noyau1"])]) - c) * (0.80 * chaud * (1 - 0.7 * sombre))[:, None]
    # nébuleuse : foyers roses enfilés le long des bras, et deux nuages dans le croissant
    rng = np.random.default_rng(12)
    rose = np.zeros(len(U), np.float32)
    for i in range(17):
        ra = [0.36, 0.44, 0.52, 0.60, 0.68, 0.76, 0.84, 0.92, 1.02, 1.14, 1.28][i % 11] * rng.uniform(0.96, 1.04)
        a = PHASE + ENROULE * math.log(ra) + math.pi * (i % 2) + rng.uniform(-0.10, 0.24)
        t = rng.uniform(0.045, 0.080)
        rose = np.maximum(rose, rng.uniform(0.75, 1.0) * np.exp(-((X - ra * math.cos(a)) ** 2 + (Y - ra * math.sin(a)) ** 2) / t ** 2))
    nu = np.zeros(len(U), np.float32)
    for s0, k0, ls, lk, f in ((0.475, 0.42, 0.060, 0.42, 1.0), (0.625, -0.34, 0.055, 0.45, 0.85), (0.13, -0.35, 0.040, 0.40, 0.7)):
        nu = np.maximum(nu, f * np.exp(-((s - s0) / ls) ** 2 - ((k - k0) / lk) ** 2))
    nu = nu * doux(0.6 * n2 + 0.4 * n3, 0.34, 0.62) * (1 - 0.8 * sombre)
    c += (p["neb0"] - c) * (0.85 * np.clip(nu, 0, 1))[:, None]
    c += (p["neb1"] - c) * (0.80 * doux(nu, 0.62, 0.95) * doux(n2, 0.48, 0.66))[:, None]
    c += (p["neb1"] - c) * (0.92 * rose)[:, None]
    # le noyau
    coeur = np.exp(-(r / 0.200) ** 2.2)
    c += (p["noyau"] - c) * np.clip(1.12 * coeur, 0, 1)[:, None]
    l = np.clip(1.0 * np.clip(lum - 0.10, 0, 1.1) ** 1.25 + 0.75 * nu + 0.85 * rose + 1.0 * coeur + 0.35 * chaud, 0, 1)
    tinte = 0.55 + 0.45 * c / (c.max(1, keepdims=True) + 1e-6)
    e = tinte * l[:, None]
    # étoiles
    o = np.argsort(U)
    Us = U[o]
    rs = np.random.default_rng(5)
    for (a, b, t, sorte) in semis():
        ray = t * (2.2 if sorte < 2 else 4.6)
        i0, i1 = np.searchsorted(Us, (a - ray, a + ray))
        z = o[i0:i1]
        z = z[np.abs(V[z] - b) < ray]
        if not len(z):
            continue
        dx, dy = U[z] - a, V[z] - b
        d = np.hypot(dx, dy)
        I = np.exp(-(d / (t * (0.72 if sorte == 2 else 0.80))) ** 4)
        if sorte == 2:
            bord = np.clip(1 - d / ray, 0, 1)
            I = np.maximum(I, np.maximum(np.exp(-(dx / (0.17 * t + 0.25 * t * bord)) ** 2), np.exp(-(dy / (0.17 * t + 0.25 * t * bord)) ** 2)) * bord ** 0.8)
        f = {0: rs.uniform(0.45, 0.95), 1: 1.0, 2: 1.0}[sorte]
        q = np.clip(I * f, 0, 1)[:, None]
        cc = p["etoile_c"] if rs.random() < 0.3 else p["etoile"]
        c[z] += (cc - c[z]) * q
        e[z] += (np.ones(3, np.float32) * (0.95 if sorte else 0.7) - e[z]) * q
    return np.clip(c, 0, 235 / 255), np.clip(e, 0, 1)


# ------------------------------------------------------------------ LES MATIÈRES
def dore(P, ao, ar, pal, g=0, grain=None):
    """l'or : patine dans les creux, arêtes usées claires, brossage"""
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    C = Couche(len(P), p["oro"], pal["or_m"], 0.35)
    g1, g2 = vol(P, 110, 3, 90 + g), vol(P, 12, 4, 95 + g)
    b = (grain - 0.5) if grain is not None else (g1 - 0.5)
    C.c *= (0.90 + 0.14 * g2 + 0.13 * b)[:, None]
    C.r = 0.345 + 0.05 * g2 + 0.06 * np.abs(b)
    C.h = 0.00025 * b
    C.pose(0.82 * (1 - doux(ao, 0.16, 0.66)), p["or_s"], 0.9, 0.52)
    n = vol(P, 34, 3, 99 + g)
    C.pose(0.85 * np.clip(ar * doux(ao, 0.45, 0.75) * (0.55 + 0.9 * doux(n, 0.25, 0.5)), 0, 1), p["or_c"], pal["or_m"], 0.33)
    return C, p


def p_lame(P, N, ao, ar, aa, pal, loc):
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    s = np.clip(loc[:, 0] / Fo.L_LAME, 0, 1)
    w = np.maximum(Fo.LARGE(s), 1e-4)
    q = loc[:, 1] + w / 2
    Q, _, c0, g0 = Fo.lame_rangs(s)
    Q = Q.astype(np.float32)
    k = np.where(g0 > 0.002, (q - c0) / np.maximum(g0, 0.002), 9 * np.sign(q - c0))
    L = s * Fo.L_LAME
    C = Couche(len(P), p["acier_d"], 1.0, 0.40)
    # --- l'acier : meulé en travers, du plus sombre (au pied) au plus clair (au fil) ; un reflet peint court sur la courbe
    t = np.clip((Q[:, 2] - q) / np.maximum(Q[:, 2] - Q[:, 0], 1e-3), 0, 1)           # 0 au filet, 1 au fil
    bi = q < Q[:, 2]
    b = 0.50 * bruit(L * 300, q * 5, 20) + 0.30 * bruit(L * 130, q * 3, 21) + 0.20 * bruit(L * 620, q * 9, 22) - 0.5
    refl = np.interp(s, [0, 0.10, 0.17, 0.25, 0.33, 0.37, 0.43, 0.50, 0.55, 0.585, 0.62, 0.70, 0.80, 0.90, 1.0], [0.84, 0.90, 1.04, 1.14, 1.10, 0.86, 0.74, 0.88, 1.12, 1.14, 0.94, 0.78, 0.98, 1.10, 1.14])
    dec = np.interp(s - 0.035 * (1 - t), [0, 1], [0, 1])
    refl = 0.45 * refl + 0.55 * np.interp(dec, [0, 0.10, 0.17, 0.25, 0.33, 0.37, 0.43, 0.50, 0.55, 0.585, 0.62, 0.70, 0.80, 0.90, 1.0], [0.84, 0.90, 1.05, 1.16, 1.10, 0.86, 0.76, 0.90, 1.14, 1.18, 0.94, 0.80, 0.98, 1.12, 1.16])
    a = p["acier_d"] + (p["acier_f"] - p["acier_d"]) * doux(t, 0.0, 0.95)[:, None]
    C.c = a * (refl * (1 + 0.20 * b))[:, None]
    C.c = np.where(C.c > 0.80, 0.80 + 0.45 * (C.c - 0.80), C.c)                       # les reflets gardent leur grain : rien au-dessus de 235
    C.r = 0.37 + 0.08 * np.abs(b) + 0.03 * (1 - t)
    C.h = 0.0005 * b
    C.pose(0.80 * np.exp(-((q - Q[:, 2] + 0.004) / 0.006) ** 2) * bi, p["acier_s"] * 0.95, 1.0, 0.46)               # ombre au pied du filet
    # le fil : un second biseau, poli
    fil = 1 - doux(q, Q[:, 1] - aa, Q[:, 1] + aa)
    C.pose(fil, p["fil"] * (1 + 0.03 * b)[:, None], 1.0, 0.33)
    C.h = C.h * (1 - fil)
    C.pose(0.60 * np.exp(-((q - Q[:, 1] - 0.0035) / 0.0032) ** 2), p["acier_s"], 1.0, 0.44)
    # --- le dos d'acier, et son chanfrein
    dos = doux(q, Q[:, 10] - aa, Q[:, 10] + aa)
    lo = 0.6 * bruit(L * 4, q * 330, 24) + 0.4 * bruit(L * 9, q * 150, 25) - 0.5
    C.pose(dos, (p["acier_d"] * 0.88) * (1 + 0.16 * lo)[:, None] * (0.80 + 0.25 * refl)[:, None], 1.0, 0.40)
    C.pose(doux(q, Q[:, 11] - aa, Q[:, 11] + aa), p["fil"] * (0.90 + 0.05 * lo)[:, None], 1.0, 0.34)
    # --- la fenêtre : laque et galaxie
    fe = doux(q, Q[:, 5] - aa, Q[:, 5] + aa) * (1 - doux(q, Q[:, 7] - aa, Q[:, 7] + aa)) * (g0 > 0.0015)
    i = np.nonzero(fe > 0.001)[0]
    gc, ge = galaxie(P[i, 1], P[i, 2], s[i], k[i], pal)
    loin = doux(np.hypot(P[i, 1] - Fo.DISQUE[0], P[i, 2] - Fo.DISQUE[1]) / R0, 1.02, 1.40)          # 0 contre le disque : lui ne reçoit ni ombre ni vignette, le raccord se verrait
    vign = np.clip(1 - 0.55 * loin * doux(np.abs(k[i]), 0.86, 1.02), 0, 1)[:, None]                 # elle s'assombrit sous le filet : il y a du fond
    ao = ao.copy()
    ao[i] += (1 - ao[i]) * (1 - loin) * fe[i]
    C.c[i] += (gc * vign - C.c[i]) * fe[i][:, None]
    C.e[i] = ge * fe[i][:, None] * vign
    C.m *= 1 - fe
    C.r += (0.45 - C.r) * fe
    C.h *= 1 - fe
    # --- les deux filets d'or ; après la fenêtre, ils se rejoignent en un seul trait qui meurt vers la pointe
    f1 = doux(q, Q[:, 2] - aa, Q[:, 2] + aa) * (1 - doux(q, Q[:, 5] - aa, Q[:, 5] + aa))
    f2 = doux(q, Q[:, 7] - aa, Q[:, 7] + aa) * (1 - doux(q, Q[:, 10] - aa, Q[:, 10] + aa))
    f = np.clip(f1 + f2, 0, 1) * (1 - doux(s, 0.885, 0.90))
    fl = 0.5 * bruit(L * 46, q * 300, 27) + 0.5 * bruit(L * 15, q * 40, 28) - 0.5
    C.pose(f, p["oro"] * (1.02 + 0.14 * fl)[:, None], pal["or_m"], 0.35)
    for x0, x1 in ((3, 4), (8, 9)):
        C.pose(0.85 * f * doux(q, Q[:, x0] - aa, Q[:, x0] + aa) * (1 - doux(q, Q[:, x1] - aa, Q[:, x1] + aa)), p["or_c"], pal["or_m"], 0.33)
    for x in (5, 7):
        C.pose(0.70 * f * np.exp(-((q - Q[:, x]) / 0.0030) ** 2), p["or_s"], 0.9, 0.5)
    C.h *= 1 - f
    C.c *= (0.50 + 0.50 * doux(ao, 0.05, 0.75))[:, None]
    return C


def p_galaxie(P, N, ao, ar, aa, pal):
    C = Couche(len(P), rgb(pal["ciel0"]), 0.0, 0.45)
    s, d = proche(P[:, 1], P[:, 2])
    q = d + Fo.LARGE(s) / 2
    _, _, c0, g0 = Fo.lame_rangs(s)
    C.c, C.e = galaxie(P[:, 1], P[:, 2], s, (q - c0) / np.maximum(g0, 0.002), pal)
    return C


def p_manche(P, N, ao, ar, aa, pal, loc):
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    C = Couche(len(P), p["manche"], 0.0, 0.52)
    g1, g2 = vol(P, 150, 3, 50), vol(P, 7, 4, 60)
    C.c *= (0.90 + 0.20 * g1)[:, None]
    C.pose(0.85 * doux(g2, 0.44, 0.66), p["manche_n"])                                # une brume de ciel
    C.pose(0.60 * doux(vol(P, 4.5, 4, 66), 0.52, 0.72), p["manche_g"])
    C.r += 0.06 * (g1 - 0.5)
    C.h = 0.0006 * g1
    # des orbites gravées, centrées sur l'anneau : elles servent de stries
    r = np.hypot(P[:, 1], P[:, 2] - 0.30)
    x = np.abs(P[:, 0])
    flanc = doux(x, 0.030, 0.046)
    for k in range(17):
        r0 = 0.60 + 0.085 * k
        l = (1 - doux(np.abs(r - r0), 0.0016, 0.0034)) * (1.0 if k % 2 == 0 else 0.55) * flanc
        if k % 4 == 1:                                                              # une orbite sur quatre est un fil d'or : ce sont les orbites de l'anneau
            l = (1 - doux(np.abs(r - r0), 0.0022, 0.0042)) * flanc
            C.pose(0.90 * l, p["oro"] * 0.92, pal["or_m"], 0.36)
        else:
            C.pose(0.85 * l, p["manche_g"], 0.25, 0.42)
        C.h -= 0.0016 * l
    # la soie d'or : elle court sur la tranche, dessus et dessous, entre deux filets sombres
    so = 1 - doux(x, 0.0205 - aa, 0.0205 + aa)
    C.pose(0.9 * bande(x, 0.0205, 0.0285, aa), p["manche"] * 0.45, 0.0, 0.6)
    C.h -= 0.002 * bande(x, 0.0205, 0.0285, 0.002)
    lo = bruit(P[:, 1] * 6, x * 330, 61) - 0.5
    C.pose(so, p["oro"] * (1 + 0.14 * lo)[:, None], pal["or_m"], 0.36)
    C.h = C.h * (1 - so)
    # petites étoiles peintes, éteintes
    rng = np.random.default_rng(8)
    L, H = Fo.L_MANCHE, float(loc[:, 1].max())
    for _ in range(70):
        a, b, t = rng.uniform(0.02, 0.98) * L, rng.uniform(0.14, 0.86) * H, rng.choice([0.0030, 0.0030, 0.0048])
        d = np.hypot(loc[:, 0] - a, loc[:, 1] - b)
        C.pose(0.80 * np.exp(-(d / t) ** 4), p["manche_a"] * 1.7, 0.0, 0.5)
    C.pose(0.55 * np.clip(ar, 0, 1) * (1 - so), p["manche_a"], 0.1, 0.42)
    C.c *= (0.42 + 0.58 * doux(ao, 0.10, 0.80))[:, None]
    return C


def p_anneau(P, N, ao, ar, aa, pal):
    r, a = np.hypot(P[:, 1], P[:, 2]), np.arctan2(P[:, 2], P[:, 1])
    x = np.abs(P[:, 0])
    ca, sa = np.cos(a), np.sin(a)
    strie = 0.6 * bruit(r * 620, ca * 3 + 9, 70) + 0.4 * bruit(r * 240 + 5, sa * 3 + 9, 71)
    C, p = dore(P, ao, ar, pal, 0, strie)
    # le gradin du dehors : des graduations, comme un astrolabe
    g = a * 72 / (2 * math.pi)
    i = np.round(g)
    d = np.abs(g - i) * 2 * math.pi / 72 * r
    haut = np.where(i % 6 == 0, 0.335, 0.325)
    tr = (1 - doux(d, 0.0014, 0.0032)) * doux(r, 0.3115, 0.3135) * (1 - doux(r, haut - 0.001, haut + 0.001)) * (x > 0.045)
    C.pose(0.85 * tr, p["or_s"] * 0.8, 0.9, 0.5)
    C.h -= 0.0020 * tr
    # le gradin du dedans : trois lignes fines
    for r0 in (0.2530, 0.2610, 0.2690):
        l = (1 - doux(np.abs(r - r0), 0.0009, 0.0022)) * (x > 0.055)
        C.pose(0.60 * l, p["or_s"], 0.9, 0.48)
        C.h -= 0.0012 * l
    # le sillon de feu
    s = bande(r, Fo.SILLON[0], Fo.SILLON[1], 0.0015) * (x < 0.0645) * (x > 0.030)
    f = 0.55 * fbm(ca * 5 + r * 30, sa * 5 - r * 22, 4, 73) + 0.45 * bruit(r * 300, ca * 4 + sa * 3 + 12, 74)
    f = doux(f, 0.28, 0.72)
    C.pose(s, np.minimum(p["feu_s"] + (p["feu"] - p["feu_s"]) * f[:, None], 235 / 255), 0.0, 0.55)
    C.e = np.array((1.0, 0.92, 0.80), np.float32) * (s * (0.60 + 0.40 * f))[:, None]
    for r0 in Fo.SILLON:                                                            # ses deux lèvres, sombres : il se détache de l'or en plein soleil
        C.pose(0.90 * (1 - doux(np.abs(r - r0), 0.0016, 0.0042)) * (x > 0.046), p["or_s"] * 0.7, 0.9, 0.5)
    return C


def p_or(P, N, ao, ar, aa, pal, nom, loc):
    C, p = dore(P, ao, ar, pal, 3, 0.6 * bruit(P[:, 1] * 500, P[:, 2] * 4 + P[:, 0] * 4, 80) + 0.4 * bruit(P[:, 1] * 190, P[:, 2] * 7, 81))
    if nom == "collier":
        a = math.radians(Fo.A_COLLIER)
        l = Fo.TALON[0] + (P[:, 1] - Fo.TALON[0]) * math.cos(a) + (P[:, 2] - Fo.TALON[1]) * math.sin(a)
        # 0..1 du dessus au dessous, par l'angle autour de l'axe (l'abscisse de la maille, interpolée facette par facette, faisait onduler les rayons)
        m = -(P[:, 1] - Fo.TALON[0]) * math.sin(a) + (P[:, 2] - Fo.TALON[1]) * math.cos(a)
        K = np.array(Fo.COLLIER)
        an = np.arctan2(m / np.interp(l, K[:, 0], K[:, 1]), np.abs(P[:, 0]) / np.interp(l, K[:, 0], K[:, 2])) / math.pi + 0.5
        t0, bo = loc[:, 1] / loc[:, 1].max(), np.linspace(0, 1, 41)
        if np.corrcoef(an, t0)[0, 1] < 0:
            an = 1 - an
        me = np.array([np.median(t0[z]) if z.any() else np.nan for z in ((an >= u0) & (an <= u1) for u0, u1 in zip(bo[:-1], bo[1:]))])
        ce = (bo[1:] + bo[:-1]) / 2
        me = np.maximum.accumulate(np.interp(ce, ce[~np.isnan(me)], me[~np.isnan(me)]))
        me = (me + 1 - me[::-1]) / 2 if abs(me[0] + me[-1] - 1) < 0.25 else me
        t = np.clip(np.interp(an, np.r_[0, ce, 1], np.r_[0, me, 1]), 0, 0.9999)
        # un rang de perles
        n = 15
        d = np.hypot((t * n - np.floor(t * n) - 0.5) * 0.030, l - 1.903) / 0.0115
        b = bande(l, 1.890, 1.916, 0.0015)
        C.pose(0.90 * b * doux(d, 0.80, 1.15), p["or_s"] * 0.85, 0.9, 0.55)
        C.pose(0.80 * b * (1 - doux(d, 0.20, 0.75)), p["or_c"], pal["or_m"], 0.33)
        C.h += 0.0055 * b * np.sqrt(np.clip(1 - d * d, 0, 1))
        # l'évasement : des rayons, comme un soleil qui se lève sur la lame
        g = bande(l, 1.962, 2.074, 0.002)
        n = 11
        x = np.abs(t * n - np.floor(t * n) - 0.5) * 2                                  # 0 au milieu d'un rayon, 1 entre deux
        C.pose(0.62 * g * doux(x, 0.76, 0.98), p["or_s"], 0.9, 0.5)
        C.pose(0.45 * g * (1 - doux(x, 0.0, 0.45)), p["or_c"], pal["or_m"], 0.33)
        C.h += 0.0045 * g * np.sqrt(np.clip(1 - x * x, 0, 1))
        for l0 in (1.960, 2.076):
            C.pose(0.75 * (1 - doux(np.abs(l - l0), 0.0012, 0.0032)), p["or_s"] * 0.9, 0.9, 0.5)
    elif nom == "languette":
        a = math.radians(Fo.A_COLLIER)
        m = np.abs(-(P[:, 1] - Fo.TALON[0]) * math.sin(a) + (P[:, 2] - Fo.TALON[1]) * math.cos(a))
        C.pose(0.75 * (1 - doux(m, 0.0016, 0.0040)), p["or_s"], 0.9, 0.5)               # une nervure
        C.h -= 0.002 * (1 - doux(m, 0.001, 0.005))
    return C


def p_constellation(P, N, ao, ar, aa, pal, nom):
    C, p = dore(P, np.ones_like(ao), ar, pal, 5)
    C.pose(np.full(len(P), 0.55), p["or_c"], pal["or_m"], 0.34)
    C.pose(0.7 * (1 - doux(ao, 0.25, 0.60)), p["or_s"], 0.9, 0.5)
    C.e[:] = np.array((1.0, 0.95, 0.86), np.float32) * (1.0 if nom.startswith("etoile") else 0.80)
    return C


def p_orbite(P, N, ao, ar, aa, pal, nom):
    C, p = dore(P, ao, ar, pal, 7)
    C.pose(np.full(len(P), 0.40), p["or_c"], pal["or_m"], 0.34)
    if nom == "orbite":
        e1, e2, _ = Fo.repere_orbite()
        q = np.stack([P[:, 1], P[:, 2], -P[:, 0]], 1)
        a, r = np.arctan2(q @ e2, q @ e1) * 48 / (2 * math.pi), np.hypot(q @ e1, q @ e2) - Fo.R_ORBITE
        d = np.abs(a - np.round(a)) * 2 * math.pi / 48 * Fo.R_ORBITE
        rail = 1 - doux(np.abs(r + 0.004), 0.0018, 0.0040)                          # une gorge tout le long (des traits en travers faisaient du bambou)
        cran = (1 - doux(d, 0.0014, 0.0030)) * doux(r, -0.004, -0.002) * (1 - doux(r, 0.0085, 0.0105))
        C.pose(0.85 * np.maximum(rail, cran), p["or_s"] * 0.8, 0.9, 0.5)
        C.h -= 0.0016 * np.maximum(rail, cran)
    elif nom.startswith("perle"):
        C.pose(np.full(len(P), 0.75), p["or_c"] * 1.0, pal["or_m"], 0.33)
        C.e[:] = np.array((1.0, 0.95, 0.86), np.float32) * 0.5
    else:                                            # l'anneau de la planète : deux bandes, une coupure
        c = Fo.sur_orbite(np.array([Fo.A_PLANETE]))[0]
        r = np.linalg.norm(np.stack([P[:, 1], P[:, 2], -P[:, 0]], 1) - c, axis=1) / Fo.R_PLANETE
        C.pose(0.85 * (1 - doux(np.abs(r - 1.58), 0.020, 0.050)), p["or_s"] * 0.7, 0.9, 0.5)
    return C


POLE = Fo.norme(np.array([0.34, 0.66, 0.68]))        # (u, v, w), comme build_andromeda.planete


def p_planete(P, N, ao, ar, aa, pal):
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    q = (np.stack([P[:, 1], P[:, 2], -P[:, 0]], 1) - Fo.sur_orbite(np.array([Fo.A_PLANETE]))[0]) / Fo.R_PLANETE
    z = q @ POLE
    n = fbm(q[:, 0] * 4 + 8, q[:, 1] * 4 + z * 5 + 8, 4, 85)
    b = 0.5 + 0.5 * np.sin(z * 9.5 + 1.6 * (n - 0.5) + 0.6)
    c = p["pla0"] + (p["pla1"] - p["pla0"]) * doux(b, 0.25, 0.75)[:, None]
    c += (p["pla2"] - c) * (0.85 * doux(np.sin(z * 19 + 2.2 * n), 0.55, 0.92) * (np.abs(z) < 0.75))[:, None]
    o = Fo.norme(np.array([0.42, -0.62, 0.55]))                                     # la grande tache, au bord : pas une pupille
    c += (p["pla3"] - c) * (0.90 * (1 - doux(np.linalg.norm((q - o) * (0.7, 1.5, 1.0), axis=1), 0.24, 0.36)))[:, None]
    C = Couche(len(P), (0, 0, 0), 0.0, 0.50)
    C.c = np.clip(c, 0, 235 / 255).astype(np.float32)
    C.e[:] = 0.45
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
        c[...] = (c + np.roll(c, 1, 0) + np.roll(c, -1, 0) + np.roll(c, 1, 1) + np.roll(c, -1, 1) + np.roll(c, (1, 1), (0, 1)) + np.roll(c, (-1, -1), (0, 1)) + np.roll(c, (1, -1), (0, 1)) + np.roll(c, (-1, 1), (0, 1))) / 9
    _ETAT.update(P=P, N=N, M=M, Q=Q, K=K, loc=loc, ao=ao, ar=ar, noms=noms)
    print("  rasterisé en %.1f s, atlas rempli à %.0f %%" % (time.time() - t0, 100 * (M >= 0).mean()), flush=True)
    return _ETAT


def peindre(pal, base, suffixes=("Couleur", "Metal", "Rugosite", "Normale", "Emissif")):
    t0 = time.time()
    E = preparer()
    P, N, M, Q, K, loc, ao, ar = (E[k] for k in ("P", "N", "M", "Q", "K", "loc", "ao", "ar"))
    plein = M >= 0
    c, m, r = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32)
    h, e = np.zeros((RES, RES), np.float32), np.zeros((RES, RES, 3), np.float32)
    for j, nom in enumerate(E["noms"]):
        i = np.nonzero(plein & (Q == j))
        if not len(i[0]):
            continue
        A = (P[i], N[i], ao[i], ar[i], 0.8 / float(K[i][0]), pal)
        if nom.startswith("cache_"):
            k = int(nom[6:])
            C = Couche(len(i[0]), rgb({ACIER: (110, 114, 124), NUIT: pal["manche"], GALAXIE: pal["ciel0"]}.get(k, pal["or_s"])), 0.5, 0.5)
        elif nom.startswith("lame"):
            if nom == "lame":
                C = p_lame(*A, loc[i])
            else:
                C = Couche(len(i[0]), rgb(pal["fil"]) * (0.98 if nom == "lame_fil" else 0.80), 1.0, 0.35)
        elif nom == "galaxie":
            C = p_galaxie(*A)
        elif nom == "manche":
            C = p_manche(*A, loc[i])
        elif nom == "anneau":
            C = p_anneau(*A)
        elif nom.startswith(("etoile", "trait")):
            C = p_constellation(*A, nom)
        elif nom == "planete":
            C = p_planete(*A)
        elif nom.startswith(("orbite", "perle", "planete_anneau")):
            C = p_orbite(*A, nom)
        else:
            C = p_or(*A, nom, loc[i])
        c[i], m[i], r[i], h[i], e[i] = C.c, C.m, C.r, C.h, C.e
    large = plein.copy()
    KK = K.copy()
    etaler([c, m, r, h, e, KK], large, 6)
    for _ in range(6):
        large |= np.roll(large, 1, 0) | np.roll(large, -1, 0) | np.roll(large, 1, 1) | np.roll(large, -1, 1)
    for a in (c, m, r):
        combler(a, large)
    c = np.clip(c, 0, 235 / 255)                                                      # au-dessus, Roblox brûle
    r = np.clip(r, 0.32, 1)                                                           # pièges de Roblox : ciel blanc sous 0,32 ; métal sombre = noir pur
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
        noms = [x for x in a if x in Pa.COULEURS] or list(Pa.COULEURS)
        os.makedirs(os.path.join(ICI, "couleurs"), exist_ok=True)
        for n in noms:
            peindre(Pa.palette(n), os.path.join(ICI, "couleurs", "K_Andromeda_" + n), ("Couleur", "Emissif"))
    else:
        peindre(Pa.palette(), os.path.join(ICI, "Andromeda"))
