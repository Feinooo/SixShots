# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau WINGBEAT (identifiants « Monarch ») : LES FORMES. numpy seul, aucun fichier écrit.
Seule source des contours et du dessin des ailes : le modèle (build_monarch.py) et la peinture (peindre_monarch.py) lisent
les mêmes fonctions, donc une nervure peinte tombe exactement sur la nervure en relief.

Repère du modèle : -y = la pointe, prise en y = 0 ; z+ = bas de l'écran ; x- = vers l'oeil. 1 unité = 1 stud.
Une aile est décrite dans le repère du Manche A : (y, w), w = z pour A, w = -z pour B (B est le miroir de A).
"""
import math
import numpy as np

PA, PB = (-0.98, 0.085), (-0.98, -0.085)          # les deux pivots (y, z)
BOUT = (-2.30, -0.015778)                         # Marqueur_Bout du Classic
# épaisseurs (|x|) : la lame, puis B, puis A. Rien ne partage la même couche.
X_LAME = 0.029
X_B = (0.035, 0.070)
X_A = (0.076, 0.111)
EP_JADE = 0.010                                   # doublure de jade, côté intérieur de chaque flasque
PROF = 0.010                                      # creux des cellules
PROF_POING = 0.0040                               # creux derrière y = -0,45 : le poing y coupe l'aile de biais, un creux profond hache la coupe
PENTE = 0.007                                     # largeur de la paroi des cellules
CHANF = 0.010                                     # chanfrein extérieur du cadre


# vis et goupille de A, vis de B (y, w, rayon) : posées sur des bossages de laque
VIS_A, GOUPILLE = (0.372, 0.104, 0.0190), (-0.200, 0.0360, 0.0165)
VIS_B = ((0.020, -0.006, 0.0140), (0.402, 0.040, 0.0160))


# ------------------------------------------------------------------ courbes
def courbe(pts, n=8):
    """Catmull-Rom centripète : passe par tous les points (même calcul que docs/couteaux/silhouettes.py)."""
    P = [np.array(p, float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        t = [0.0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            t.append(t[-1] + max(1e-6, np.linalg.norm(b - a)) ** 0.5)
        for k in range(n):
            u = t[1] + (t[2] - t[1]) * k / n
            A1 = (t[1]-u)/(t[1]-t[0])*p0 + (u-t[0])/(t[1]-t[0])*p1
            A2 = (t[2]-u)/(t[2]-t[1])*p1 + (u-t[1])/(t[2]-t[1])*p2
            A3 = (t[3]-u)/(t[3]-t[2])*p2 + (u-t[2])/(t[3]-t[2])*p3
            B1 = (t[2]-u)/(t[2]-t[0])*A1 + (u-t[0])/(t[2]-t[0])*A2
            B2 = (t[3]-u)/(t[3]-t[1])*A2 + (u-t[1])/(t[3]-t[1])*A3
            out.append((t[2]-u)/(t[2]-t[1])*B1 + (u-t[1])/(t[2]-t[1])*B2)
    out.append(P[-2])
    return np.array(out)


def bezier(p0, p1, p2, n=24):
    t = np.linspace(0, 1, n + 1)[:, None]
    p0, p1, p2 = (np.array(p, float) for p in (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t ** 2 * p2


def longueur(P):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def le_long(P, s):
    """points de la ligne brisée P aux abscisses curvilignes s"""
    L = longueur(P)
    return np.stack([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])], -1)


def simplifier(P, tol, ferme=True):
    """Douglas-Peucker : garde la forme à « tol » près, avec le moins de points."""
    P = np.asarray(P, float)

    def dp(i, j):
        if j <= i + 1:
            return []
        a, b = P[i], P[j]
        d = b - a
        L = np.hypot(*d)
        q = P[i + 1:j] - a
        e = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / L if L > 1e-12 else np.hypot(q[:, 0], q[:, 1])
        k = int(np.argmax(e))
        if e[k] <= tol:
            return []
        k += i + 1
        return dp(i, k) + [k] + dp(k, j)
    if not ferme:
        return P[[0] + dp(0, len(P) - 1) + [len(P) - 1]]
    k = int(np.argmax(np.hypot(*(P - P[0]).T)))
    n = len(P)
    P = np.concatenate([P, P[:1]])
    return P[[0] + dp(0, k) + [k] + dp(k, n)]


def decaler_contour(P, d):
    """décale un contour fermé vers l'extérieur (d > 0), point par point (bissectrice)."""
    P = np.asarray(P, float)
    e = np.roll(P, -1, 0) - P
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-12
    aire = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    n = np.stack([e[:, 1], -e[:, 0]], 1) * (1 if aire > 0 else -1)
    m = n + np.roll(n, 1, 0)
    m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-12
    c = np.clip(np.sum(m * n, 1), 0.6, 1)
    return P + m * (d / c)[:, None], m


def dist_ligne(Y, W, P, r=None):
    """distance de chaque point (Y, W) à la ligne brisée P ; r = demi-largeur en chaque point de P (retirée)."""
    D = np.full(Y.shape, 9.0, np.float32)
    r = np.zeros(len(P)) if r is None else np.asarray(r, float)
    for (a, b, ra, rb) in zip(P[:-1], P[1:], r[:-1], r[1:]):
        d = b - a
        L2 = d @ d
        if L2 < 1e-14:
            continue
        t = np.clip(((Y - a[0]) * d[0] + (W - a[1]) * d[1]) / L2, 0, 1)
        D = np.minimum(D, np.hypot(Y - a[0] - t * d[0], W - a[1] - t * d[1]) - (ra + (rb - ra) * t))
    return D


def dedans(Y, W, P):
    ok = np.zeros(Y.shape, bool)
    for (y0, z0), (y1, z1) in zip(P, np.roll(P, -1, 0)):
        if z0 != z1:
            ok ^= ((z0 > W) != (z1 > W)) & (Y < (y1 - y0) * (W - z0) / (z1 - z0) + y0)
    return ok


def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def mini_doux(a, b, k):
    """minimum adouci : arrondit les rencontres de nervures (rayon ~ k)"""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


# ------------------------------------------------------------------ CONTOUR DE L'AILE (repère du Manche A)
# (DA : creux entre les lobes en y = -0,27. Ici -0,20 : au repos le poing coupait juste après le creux et laissait dépasser une épine.)
_ext = np.concatenate([courbe([(-1.066, 0.072), (-1.052, 0.128), (-0.98, 0.170), (-0.88, 0.205), (-0.76, 0.275), (-0.635, 0.350),
                               (-0.475, 0.390), (-0.325, 0.364), (-0.226, 0.297), (-0.200, 0.288)], 14),
                       courbe([(-0.200, 0.288), (-0.174, 0.297), (-0.080, 0.345), (0.075, 0.362), (0.225, 0.300), (0.36, 0.185), (0.455, 0.065),
                               (0.480, -0.010)], 14)[1:]])
_int = courbe([(0.480, -0.010), (0.430, -0.055), (0.25, -0.058), (0.00, -0.040), (-0.28, -0.012), (-0.46, 0.022), (-0.60, 0.042),
               (-0.80, 0.044), (-0.93, 0.030), (-1.00, 0.016), (-1.046, 0.032), (-1.066, 0.072)], 14)
BORD_EXT, BORD_INT = simplifier(_ext, 8e-5, False), simplifier(_int, 8e-5, False)     # chant ouvert (dehors), chant côté jour (dedans)
AILE = np.concatenate([BORD_EXT, BORD_INT[1:-1]])


# ------------------------------------------------------------------ DESSIN DE L'AILE
L_EXT, L_INT = 0.058, 0.026                       # largeur du bord noir : dehors (avec les points blancs) et dedans
R_ROND = 0.080                                    # laque pleine autour du pivot
_B0, _B1 = (-0.935, 0.098), (-0.425, 0.052)       # d'où partent les nervures de chaque lobe
NERVURES = [                                      # (points de Bézier, largeur au départ, largeur à l'arrivée)
    ((_B0, (-0.640, 0.115), (-0.555, 0.388)), 0.024, 0.026),
    ((_B0, (-0.510, 0.078), (-0.345, 0.380)), 0.026, 0.026),
    (((-0.198, 0.305), (-0.275, 0.120), (-0.470, 0.010)), 0.060, 0.030),        # la séparation des deux lobes
    ((_B1, (-0.150, 0.125), (-0.080, 0.360)), 0.028, 0.026),
    ((_B1, (-0.030, 0.085), (0.055, 0.375)), 0.028, 0.026),
    ((_B1, (0.040, 0.040), (0.200, 0.180)), 0.026, 0.024),
]
APEX = bezier((0.185, 0.360), (0.125, 0.130), (0.245, -0.070))                 # au-delà : la pointe noire de l'aile
FENETRES = [(0.236, 0.190, 0.050, 0.025, -52), (0.274, 0.082, 0.058, 0.025, -72), (0.340, 0.050, 0.040, 0.019, -72)]


def creux(y):
    """profondeur des cellules le long de l'aile"""
    return PROF + (PROF_POING - PROF) * doux(np.asarray(y, float), -0.60, -0.42)


def champ_aile(Y, W, cote="A"):
    """cote : "A" ou "B" (même dessin, mais chaque aile a ses vis, posées sur un bossage de laque).
    F > 0 : panneau d'ambre (F = distance au noir) ; F < 0 : laque noire. d = distance au contour (+ dedans)."""
    dent = dedans(Y, W, AILE)
    de, di = dist_ligne(Y, W, BORD_EXT), dist_ligne(Y, W, BORD_INT)
    d = np.minimum(de, di)
    d = np.where(dent, d, -d)
    F = np.minimum(np.where(dent, de, -de) - L_EXT, np.where(dent, di, -di) - L_INT)
    F = mini_doux(F, np.hypot(Y - PA[0], W - PA[1]) - R_ROND, 0.02)
    F = np.where(Y < PA[0] + 0.03, np.minimum(F, -0.02), F)
    for (p, l0, l1) in NERVURES:
        P = bezier(*p)
        F = mini_doux(F, dist_ligne(Y, W, P, np.linspace(l0, l1, len(P)) / 2), 0.018)
    # pointe noire
    j = np.interp(W, APEX[::-1, 1], APEX[::-1, 0])
    F = mini_doux(F, (j - Y) * 0.9, 0.018)
    for (cy, cw, a, b, ang) in FENETRES:
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        u, v = (Y - cy) * c + (W - cw) * s, -(Y - cy) * s + (W - cw) * c
        r = np.hypot(u / a, v / b)
        F = np.maximum(F, (1 - r) * b * 0.95)
    for (y, w, r) in ((GOUPILLE,) if cote == "A" else (VIS_B[0],)):
        F = mini_doux(F, np.hypot(Y - y, W - w) - r - 0.012, 0.012)
    return F.astype(np.float32), d.astype(np.float32), de.astype(np.float32)


_GRILLE = {}


def champs(Y, W, cote="A", pas=0.002):
    """champ_aile lu sur une grille calculée une seule fois (bien plus rapide pour peindre)"""
    y0, w0 = -1.13, -0.12
    if cote not in _GRILLE:
        y, w = np.arange(y0, 0.55, pas), np.arange(w0, 0.455, pas)
        _GRILLE[cote] = champ_aile(*np.meshgrid(y, w), cote)
    i, j = (W - w0) / pas, (Y - y0) / pas
    n, m = _GRILLE[cote][0].shape
    i0, j0 = np.clip(i.astype(np.int32), 0, n - 2), np.clip(j.astype(np.int32), 0, m - 2)
    u, v = (i - i0).astype(np.float32), (j - j0).astype(np.float32)
    return [(G[i0, j0] * (1 - u) + G[i0 + 1, j0] * u) * (1 - v) + (G[i0, j0 + 1] * (1 - u) + G[i0 + 1, j0 + 1] * u) * v for G in _GRILLE[cote]]


def points_blancs(cote="A"):
    """(y, w, rayon) des points du bord : une rangée, au milieu du bord noir."""
    P, _ = decaler_contour(np.concatenate([BORD_EXT, BORD_INT[1:-1]]), -0.0325)
    P = P[:len(BORD_EXT)]
    L = longueur(P)
    out = []
    i0, i1 = np.argmin(np.hypot(P[:, 0] + 0.815, P[:, 1] - 0.21)), np.argmin(np.hypot(P[:, 0] - 0.42, P[:, 1] - 0.03))
    ic = np.argmin(np.hypot(P[:, 0] + 0.198, P[:, 1] - 0.262))
    for a, b, n in ((L[i0], L[ic] - 0.052, 8), (L[ic] + 0.052, L[i1], 8)):
        for k, s in enumerate(np.linspace(a, b, n)):
            t = k / (n - 1)
            y, w = le_long(P, s)
            v = VIS_A if cote == "A" else VIS_B[1]
            if math.hypot(y - v[0], w - v[1]) < 0.042:
                continue                          # une vis tient déjà la place
            out.append((float(y), float(w), 0.0170 + 0.0050 * math.sin(math.pi * min(1, t * 1.15 + 0.1))))
    return out


def points_or(rangee=0):
    """points d'or du jade : une grande rangée près du chant ouvert, une petite derrière."""
    d, esp, r = ((0.062, 0.098, 0.0190), (0.112, 0.098, 0.0105))[rangee]
    P, _ = decaler_contour(np.concatenate([BORD_EXT, BORD_INT[1:-1]]), -d)
    P = P[:len(BORD_EXT)]
    P = P[(P[:, 0] > -0.86) & (P[:, 0] < 0.36)]
    L = longueur(P)
    s = np.arange(0.02 + (esp / 2 if rangee else 0), L[-1], esp)
    return [(float(y), float(w), r) for y, w in le_long(P, s)]


# ------------------------------------------------------------------ contours des cellules (carrés marchants)
def contours(F, y0, w0, pas, niveau=0.0):
    """lignes fermées F = niveau sur la grille F[i, j] (i -> w, j -> y)."""
    G = F - niveau
    S = G > 0
    seg = {}

    def coupe(i, j, k):                            # point sur l'arête : k = 0 horizontale (i, j)-(i, j+1), 1 verticale (i, j)-(i+1, j)
        a, b = G[i, j], (G[i, j + 1] if k == 0 else G[i + 1, j])
        t = a / (a - b)
        return (y0 + (j + (t if k == 0 else 0)) * pas, w0 + (i + (t if k == 1 else 0)) * pas)
    c = S[:-1, :-1] * 1 + S[:-1, 1:] * 2 + S[1:, 1:] * 4 + S[1:, :-1] * 8
    for i, j in zip(*np.nonzero((c > 0) & (c < 15))):
        b, d, h, g = (i, j, 0), (i, j + 1, 1), (i + 1, j, 0), (i, j, 1)
        t = {1: [(g, b)], 2: [(b, d)], 3: [(g, d)], 4: [(d, h)], 5: [(g, h), (d, b)], 6: [(b, h)], 7: [(g, h)], 8: [(h, g)], 9: [(h, b)],
             10: [(b, g), (h, d)], 11: [(h, d)], 12: [(d, g)], 13: [(d, b)], 14: [(b, g)]}[int(c[i, j])]
        for a, e in t:
            seg[a] = e
    out = []
    while seg:
        a0, a = next(iter(seg.items()))
        L = [a0]
        del seg[a0]
        while a != a0 and a in seg:
            L.append(a)
            a = seg.pop(a)
        out.append(np.array([coupe(*k) for k in L]))
    return out


def cellules(cote="A", pas=0.002, tol=0.0012):
    """contours des panneaux d'ambre (haut de la paroi), simplifiés"""
    y = np.arange(-1.10, 0.52, pas)
    w = np.arange(-0.09, 0.43, pas)
    Y, W = np.meshgrid(y, w)
    F, _, _ = champ_aile(Y, W, cote)
    out = []
    for c in contours(F, y[0], w[0], pas):
        a = 0.5 * abs(np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]))
        if a > 0.0008:
            # lissage léger, puis simplification
            for _ in range(3):
                c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
            out.append(simplifier(c, tol))
    return out


# ------------------------------------------------------------------ LAME
_fil = courbe([(-1.06, -0.085), (-1.10, -0.118), (-1.32, -0.158), (-1.58, -0.170), (-1.84, -0.146), (-2.08, -0.090), BOUT], 20)
_dos = courbe([(-1.06, 0.092), (-1.32, 0.118), (-1.60, 0.122), (-1.86, 0.098), (-2.10, 0.052), BOUT], 20)
Y_TALON = -1.118                                  # fin du talon, début du plat


def fil(y):
    return np.interp(-np.asarray(y), -_fil[:, 0], _fil[:, 1])


def dos(y):
    return np.interp(-np.asarray(y), -_dos[:, 0], _dos[:, 1])


def arete(y):
    """la nervure centrale : l'arête de la lame"""
    y = np.asarray(y, float)
    m = 0.5 * (fil(y) + dos(y))
    return np.where(y < -1.12, m, m) + 0.004 * np.sin(np.clip((-y - 1.1) / 1.2, 0, 1) * math.pi)


def depart(y, y0=-1.140, l=0.085):
    """0 au ricasso (pas affûté), 1 sur la lame affûtée : le biseau démarre en arc"""
    t = np.clip((y0 - np.asarray(y, float)) / l, 0, 1)
    return np.sqrt(1 - (1 - t) ** 2)


def l_fil(y):
    return depart(y) * np.minimum(0.060, 0.60 * (arete(y) - fil(y)))


def l_dos(y):
    return depart(y, -1.165, 0.11) * np.minimum(0.040, 0.48 * (dos(y) - arete(y)))


def ligne_fil(y):
    return fil(y) + l_fil(y)


def ligne_dos(y):
    return dos(y) - l_dos(y)


def epais(y):
    """demi-épaisseur à l'arête : pleine jusqu'au ventre, puis s'amincit vers la pointe"""
    return X_LAME * (1 - 0.72 * doux(-np.asarray(y, float), 1.62, 2.30) ** 1.2)


CREUX = 0.74                                      # épaisseur aux lignes de biseau / à l'arête


def nervures_lame():
    """5 paires de longues nervures couchées vers la pointe, comme celles d'une aile. [(points, côté)]"""
    out = []
    for k, y0 in enumerate((-1.175, -1.300, -1.430, -1.570, -1.720)):
        for cote in (-1, 1):
            y1 = y0 - 0.400 + 0.020 * k
            z1 = float(ligne_fil(y1) + 0.004) if cote < 0 else float(ligne_dos(y1) - 0.004)
            z0 = float(arete(y0))
            ym = y0 - 0.115
            zm = float(arete(ym)) + 0.78 * (z1 - float(arete(y1)))
            out.append((bezier((y0, z0), (ym, zm), (y1, z1), 20), cote))
    return out


if __name__ == "__main__":
    c = cellules()
    print("aile : %d points ; cellules : %s" % (len(simplifier(AILE, 0.0015)), [len(x) for x in c]))
    print("points blancs :", [(round(a, 3), round(b, 3), round(r, 4)) for a, b, r in points_blancs()])
