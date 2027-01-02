# -*- coding: utf-8 -*-
"""
SIX SHOTS, ANDROMEDA : LE CIEL. Une galaxie qui a une structure (noyau, deux bras spiraux, poussières sombres, nébuleuses roses, étoiles de trois tailles).
numpy seul. Coordonnées en mm ; les couleurs sont en sRGB 0..1. galaxie() rend (couleur, lumière en couleurs sur fond noir).
"""
import numpy as np


def rgb(*c):
    return np.array(c, np.float32) / 255


def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return (t * t * (3 - 2 * t)).astype(np.float32)


# ------------------------------------------------------------------ PALETTE (direction artistique §2)
CIEL = dict(
    fond=rgb(10, 12, 34), fond_2=rgb(22, 26, 70), bras_1=rgb(58, 92, 190), bras_2=rgb(96, 168, 226), pointe=rgb(206, 226, 244),
    nebuleuse=rgb(196, 62, 140), nebuleuse_2=rgb(232, 118, 150), noyau=rgb(255, 226, 178), coeur=rgb(255, 246, 226), halo=rgb(214, 150, 128), poussiere=rgb(20, 12, 26), etoile=rgb(226, 236, 250), etoile_2=rgb(255, 226, 178))

_T = {}


def bruit(X, Y, g=0):
    if g not in _T:
        _T[g] = np.random.default_rng(7100 + g).random((256, 256)).astype(np.float32)
    T = _T[g]
    i, j = np.floor(X).astype(np.int32), np.floor(Y).astype(np.int32)
    u, v = (X - i).astype(np.float32), (Y - j).astype(np.float32)
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    i0, i1, j0, j1 = i & 255, (i + 1) & 255, j & 255, (j + 1) & 255
    return (T[i0, j0] * (1 - u) + T[i1, j0] * u) * (1 - v) + (T[i0, j1] * (1 - u) + T[i1, j1] * u) * v


def fbm(X, Y, n=4, g=0):
    s, a, t = 0, 1.0, 0
    c, d = 0.8, 0.6
    for k in range(n):
        s = s + a * bruit(X + 13.7 * k, Y + 5.3 * k, g + k)
        t += a
        a *= 0.5
        X, Y = 2.03 * (c * X - d * Y), 2.03 * (d * X + c * Y)
    return s / t


def etoiles(X, Y, pas, r0, r1, part, g, aa, croix=0.0, garde=None):
    """semis d'étoiles : une par case au plus, place et taille tirées au sort. -> (éclat 0..1, tirage de couleur 0..1)"""
    R = np.random.default_rng(900 + g)
    T = R.random((4, 128, 128)).astype(np.float32)
    i0, j0 = np.floor(X / pas).astype(np.int32), np.floor(Y / pas).astype(np.int32)
    out, teinte = np.zeros(len(X), np.float32), np.zeros(len(X), np.float32)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = i0 + di, j0 + dj
            a, b, c, d = (T[k, i & 127, j & 127] for k in range(4))
            x, y = (i + 0.15 + 0.7 * a) * pas, (j + 0.15 + 0.7 * b) * pas
            r = r0 + (r1 - r0) * d ** 2.2
            la = c < part
            if garde is not None:
                la = la & garde(x, y)
            dx, dy = np.abs(X - x), np.abs(Y - y)
            q = np.hypot(dx, dy)
            e = 1 - doux(q, np.maximum(r - aa, 0), r + aa)
            e = np.maximum(e, 0.42 * np.exp(-(q / (1.9 * r)) ** 2))
            if croix:
                for p, t in ((dx, dy), (dy, dx)):
                    e = np.maximum(e, 0.95 * np.clip(1 - p / (croix * r), 0, 1) ** 1.6 * (1 - doux(t, 0.10 * r, 0.10 * r + 1.6 * aa + 0.22 * r * np.clip(1 - p / (croix * r), 0, 1))))
            e = e * la
            k = e > out
            out[k], teinte[k] = e[k], ((a * 7.3 + b * 3.1) % 1)[k]
    return out, teinte


def spirale(u, v, tour=2.6, g=0, trouble=0.26):
    """u, v en rayons de galaxie (1 = le bord). -> bras (0..1), poussière (0..1), r, bruits : n1 large, n2 fin, n3 filé le long des bras"""
    r = np.hypot(u, v)
    a = np.arctan2(v, u)
    n1 = fbm(u * 2.6 + 9, v * 2.6 + 4, 4, 40 + g)
    n2 = fbm(u * 8.5 + 2, v * 8.5 + 8, 4, 50 + g)
    f0 = a + tour * np.log(r + 0.045)                              # dans ce repère les bras sont droits : un bruit serré en travers et long en long donne des filaments
    lr = np.log(r + 0.10)
    n3 = fbm(np.cos(f0) * 3.4 + 0.9 * lr + 20, np.sin(f0) * 3.4 - 0.7 * lr + 20, 5, 45 + g)
    f = f0 + trouble * (n1 - 0.5) * 2 + 0.34 * (n3 - 0.5) * 2 + 0.12 * (n2 - 0.5) * 2
    c = 0.5 + 0.5 * np.cos(2 * f)
    bras = c ** (2.5 - 0.8 * np.clip(r, 0, 1))
    pous = (0.5 + 0.5 * np.cos(2 * f - 1.25)) ** 6.0
    fin = 0.5 + 0.5 * np.cos(4 * f + 2.3)                          # deux bras secondaires, plus pâles
    return bras, pous, r, n1, n2, n3, fin ** 4


def noeuds(u, v, tour, g=0):
    """les foyers roses : un chapelet de petits nuages ronds le long des deux bras"""
    R = np.random.default_rng(61 + g)
    k = np.zeros(len(u), np.float32)
    w1, w2 = fbm(u * 9 + 3, v * 9 + 6, 4, 64 + g) - 0.5, fbm(u * 9 + 13, v * 9 + 26, 4, 66 + g) - 0.5
    u, v = u + 0.085 * w1, v + 0.085 * w2                          # des nuages déchirés, jamais des ronds
    for i in range(40):
        r = 0.25 + 0.85 * R.random() ** 0.9                         # semés au hasard : jamais un pointillé régulier
        a = -tour * np.log(r + 0.045) + np.pi * (i % 2) + R.uniform(-0.26, 0.16)
        t = (0.012 + 0.046 * R.random() ** 3.0) * (0.8 + 0.5 * r)
        x, y = u - r * np.cos(a), v - r * np.sin(a)                # allongés le long du bras
        q = np.hypot(x * np.cos(a) + y * np.sin(a), 0.42 * (-x * np.sin(a) + y * np.cos(a))) / t
        k = np.maximum(k, R.uniform(0.35, 1.0) * np.exp(-q ** 2))
    return k


def galaxie(u, v, mm, p=CIEL, g=0, tour=2.6, aa=0.05, etoile=1.0, bord=1.0, ech_et=1.0, xy=None):
    """u, v en rayons de galaxie ; mm = mm par rayon ; aa = un demi-texel en mm ; etoile = quantité ; xy = coordonnées (mm) où semer les étoiles, rondes"""
    b, d, r, n1, n2, n3, b2 = spirale(u, v, tour, g)
    X, Y = (u * mm, v * mm) if xy is None else xy
    un = lambda t: np.clip(t, 0, 1)[:, None].astype(np.float32)
    mix = lambda A, B, t: A + (B - A) * un(t)
    env = np.exp(-(r / 0.80) ** 2.2) * bord
    # --- le ciel, jamais uni
    c = mix(np.tile(p["fond"], (len(u), 1)), p["fond_2"], 0.10 + 0.70 * doux(n1, 0.40, 0.74) + 0.35 * env)
    # --- le disque : lueur diffuse, bras filés, grumeaux bleus
    c = mix(c, p["bras_1"], 0.26 * env * doux(n3, 0.25, 0.75) + 0.50 * b2 * env)
    B = b * doux(r, 0.05, 0.17) * np.clip(1.55 * env, 0, 1)
    fil = doux(n3, 0.30, 0.64)
    c = mix(c, p["bras_1"], 1.35 * B * (0.55 + 0.7 * fil))
    c = mix(c, p["bras_2"], 1.55 * B ** 1.25 * (0.30 + 0.95 * fil) * doux(n2, 0.24, 0.54))
    c = mix(c, p["pointe"], 1.05 * B ** 1.9 * doux(0.35 * n2 + 0.65 * n3, 0.48, 0.64))
    # --- la nébuleuse : un voile au bord des bras, et un chapelet de foyers
    ro = doux(fbm(u * 3.4 + 31, v * 3.4 + 17, 3, 60 + g), 0.52, 0.70) * np.clip(1.5 * env, 0, 1) * doux(r, 0.20, 0.40)
    c = mix(c, p["nebuleuse"], 0.66 * ro * np.clip(0.25 + 1.1 * b, 0, 1))
    no = noeuds(u, v, tour, g) * np.clip(1.7 * env, 0, 1) * (0.65 + 0.7 * n2)
    c = mix(c, p["nebuleuse"], 0.80 * doux(no, 0.08, 0.62) * doux(n2, 0.26, 0.54))
    c = mix(c, p["nebuleuse_2"], 0.80 * doux(no, 0.36, 0.95) * doux(n2, 0.34, 0.62))
    # --- les poussières, des filaments sombres qui coupent le bord intérieur des bras
    D = d * doux(r, 0.09, 0.20) * (1 - doux(r, 0.85, 1.20)) * doux(0.55 * n3 + 0.45 * n2, 0.34, 0.56)
    c = mix(c, p["poussiere"], 0.90 * D)
    # --- le noyau
    c = mix(c, p["halo"], 0.80 * np.exp(-(r / 0.225) ** 2) * (1 - 0.60 * D))
    c = mix(c, p["noyau"], 1.15 * np.exp(-(r / 0.140) ** 2))
    c = mix(c, p["coeur"], 1.10 * np.exp(-(r / 0.075) ** 2))
    L = np.clip(0.10 * env + 0.95 * B * (0.35 + 0.8 * fil) + 0.8 * no + 0.3 * ro * b + 1.4 * np.exp(-(r / 0.20) ** 2), 0, 1) * (1 - 0.85 * D)
    # --- les étoiles, de trois tailles
    k = ech_et
    hors = lambda q: 1 - np.clip(1.25 * np.exp(-(r / 0.27) ** 4), 0, 1)
    for pas, r0, r1, part, gr, cr, f in ((0.95, 0.05, 0.09, 0.55, 1, 0.0, 0.60), (2.0, 0.10, 0.18, 0.44, 2, 0.0, 0.90), (5.4, 0.26, 0.40, 0.46, 3, 5.0, 1.0)):
        e, t = etoiles(X / k, Y / k, pas, r0, r1, min(1, part * etoile), gr + 10 * g, aa / k, cr)
        e = e * f * hors(0)
        ce = np.where((t > 0.66)[:, None], p["etoile_2"], p["etoile"])
        c = c + (ce - c) * un(e)
        L = np.maximum(L, e)
    return c.astype(np.float32), (c * un(L)).astype(np.float32)


def ciel_seul(X, Y, mm, p=CIEL, g=0, aa=0.05, etoile=1.0, ech_et=1.0, voie=None, force=1.0, rose=1.0):
    """un ciel profond avec sa Voie lactée : voie = distance signée au milieu de la bande, en demi-largeurs (None = pas de bande)"""
    un = lambda t: np.clip(t, 0, 1)[:, None].astype(np.float32)
    mix = lambda A, B, t: A + (B - A) * un(t)
    n1, n2 = fbm(X / mm * 2.2, Y / mm * 2.2, 4, 70 + g), fbm(X / mm * 7, Y / mm * 7, 4, 80 + g)
    c = mix(np.tile(p["fond"], (len(X), 1)), p["fond_2"], 0.20 + 0.9 * doux(n1, 0.38, 0.70))
    L = np.zeros(len(X), np.float32)
    if voie is not None:
        b = np.exp(-(voie * (1 + 0.5 * (n1 - 0.5))) ** 2)
        d = np.exp(-((voie + 0.55 * (n1 - 0.5)) / 0.20) ** 2) * doux(n2, 0.36, 0.56)
        c = mix(c, p["bras_1"], 0.85 * force * b * (0.5 + n2))
        c = mix(c, p["bras_2"], 1.15 * force * b ** 1.7 * doux(n2, 0.36, 0.60))
        c = mix(c, p["pointe"], 0.80 * force * b ** 2.6 * doux(0.5 * n1 + 0.5 * n2, 0.50, 0.66))
        ro = doux(fbm(X / mm * 3.1 + 9, Y / mm * 3.1, 3, 90 + g), 0.52, 0.66)
        c = mix(c, p["nebuleuse"], 0.8 * rose * ro * b)
        c = mix(c, p["poussiere"], 0.8 * d)
        L = np.clip(0.7 * force * b * (0.3 + n2), 0, 1) * (1 - 0.8 * d)
    for pas, r0, r1, part, gr, cr, f in ((1.2, 0.06, 0.11, 0.45, 4, 0.0, 0.6), (2.6, 0.13, 0.24, 0.42, 5, 0.0, 0.9), (7.5, 0.34, 0.50, 0.40, 6, 4.4, 1.0)):
        e, t = etoiles(X / ech_et, Y / ech_et, pas, r0, r1, min(1, part * etoile), gr + 10 * g, aa / ech_et, cr)
        e = e * f
        ce = np.where((t > 0.66)[:, None], p["etoile_2"], p["etoile"])
        c = c + (ce - c) * un(e)
        L = np.maximum(L, e)
    return c.astype(np.float32), (c * un(L)).astype(np.float32)
