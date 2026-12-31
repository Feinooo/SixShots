# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau QUICKDRAW : LES FORMES. numpy seul, aucun fichier écrit.
Seule source des profils et du dessin des gravures : le modèle (build_quickdraw.py) et la peinture (peindre_quickdraw.py) lisent
les mêmes fonctions.

Repère du modèle : -y = la pointe, prise en y = 0 ; z+ = bas de l'écran, z- = haut ; x- = vers l'oeil. 1 unité = 1 stud.
Le manche est une barre à section octogonale aplatie (un canon de vieux revolver). Sa peau se déplie le long de s :
s = 0 au milieu du flanc, |s| grandit vers le pan coupé puis vers le dessus (s < 0) ou le dessous (s > 0).
"""
import math
import numpy as np

BOUT = (-2.30, -0.015778)                         # Marqueur_Bout du Classic
# ------------------------------------------------------------------ MANCHE
Y_BOUCHE, Y_FIN = -1.040, 0.720
H, E, C = 0.134, 0.078, 0.036                     # demi-hauteur (z), demi-épaisseur (x), pan coupé (45°)
HN, EN_, CN = 0.115, 0.063, 0.029                 # le nez, plus étroit d'un cran
Y_NEZ = -0.972                                    # fin du nez
ARR = 0.0065                                      # arrondi des arêtes
CAV_X, CAV_Z, CAV_Y = 0.0325, 0.1005, 0.500       # la gaine de la lame (demi-largeur, demi-hauteur, fond)
RAIN = (-0.888, -0.440, 0.0345, 0.024)            # la rainure du poussoir : y0, y1, demi-largeur, profondeur
COURSE_LAME, COURSE_POUSSOIR = 1.30, 0.20
# ------------------------------------------------------------------ LAME
E_LAME, H_LAME = 0.026, 0.094                     # demi-épaisseur, demi-hauteur
Y_RACINE = -0.860
GORGE = (-1.150, -1.900, 0.0270, 0.0115)          # y0, y1, demi-hauteur, profondeur


# ------------------------------------------------------------------ courbes (mêmes outils que formes_monarch.py)
def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def courbe(pts, n=8):
    """Catmull-Rom centripète : passe par tous les points"""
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


def bezier(p0, p1, p2, n=20):
    t = np.linspace(0, 1, n + 1)[:, None]
    p0, p1, p2 = (np.array(p, float) for p in (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t ** 2 * p2


def dist_ligne(Y, W, P, r=None):
    """distance de chaque point (Y, W) à la ligne brisée P ; r = demi-largeur en chaque point de P (retirée)"""
    D = np.full(Y.shape, 9.0, np.float32)
    P = np.asarray(P, float)
    r = np.zeros(len(P)) if r is None else np.asarray(r, float)
    for (a, b, ra, rb) in zip(P[:-1], P[1:], r[:-1], r[1:]):
        d = b - a
        L2 = d @ d
        if L2 < 1e-14:
            continue
        t = np.clip(((Y - a[0]) * d[0] + (W - a[1]) * d[1]) / L2, 0, 1)
        D = np.minimum(D, np.hypot(Y - a[0] - t * d[0], W - a[1] - t * d[1]) - (ra + (rb - ra) * t))
    return D


# ------------------------------------------------------------------ SECTION DU MANCHE
def flanc(h=H, e=E, c=C, r=ARR):
    """un flanc, du bord du dessus au bord du dessous : [(x > 0, z, nx, nz, s)]. s est celui de la section pleine, pour tous les tronçons"""
    n1, n2, n3, n4, n5 = (0, -1), (0.70711, -0.70711), (1, 0), (0.70711, 0.70711), (0, 1)
    P = [(e - c, -h), (e, -h + c), (e, h - c), (e - c, h)]
    k = r * 0.70711
    pts = [((P[0][0] - r, P[0][1]), n1), ((P[0][0] + k, P[0][1] + k), n2), ((P[1][0] - k, P[1][1] - k), n2), ((P[1][0], P[1][1] + r), n3),
           ((P[2][0], P[2][1] - r), n3), ((P[2][0] - k, P[2][1] + k), n4), ((P[3][0] + k, P[3][1] - k), n4), ((P[3][0] - r, P[3][1]), n5)]
    return [(x, z, nx, nz, s) for ((x, z), (nx, nz)), s in zip(pts, ABSC)]


_a = [H - C - ARR, H - C + ARR * 0.9, H - C + C * 1.41421 - ARR * 0.9, H - C + C * 1.41421 + ARR]
ABSC = [-_a[3], -_a[2], -_a[1], -_a[0], _a[0], _a[1], _a[2], _a[3]]
S_PLAT, S_PAN = H - C, H - C + C * 1.41421        # bord du plat, bord du pan coupé


def deplier(s):
    """s -> (|x|, z) sur la section pleine"""
    a = np.abs(s)
    p = np.clip((a - S_PLAT) / (C * 1.41421), 0, 1)
    x = E - C * p - np.maximum(a - S_PAN, 0)
    return x, np.sign(s) * np.minimum(np.minimum(a, S_PLAT) + C * p, H)


# tronçons du manche, de la bouche au talon : (y, demi-hauteur, demi-épaisseur, pan, inclinaison de la normale vers l'avant en degrés)
def _t(y, d, incl, nez=False):
    h, e, c = (HN, EN_, CN) if nez else (H, E, C)
    return (y, h - d, e - d, max(c - d * 0.3, 0.012), incl)


TRONCONS = [_t(Y_BOUCHE, 0.0100, 80, True), _t(Y_BOUCHE + 0.0085, 0.0008, 12, True), _t(Y_BOUCHE + 0.012, 0, 0, True), _t(Y_NEZ - 0.004, 0, 0, True), _t(Y_NEZ, -0.0012, 42, True),
            _t(Y_NEZ + 0.0165, 0.0025, 42), _t(Y_NEZ + 0.022, 0, 0), _t(0.660, 0, 0), _t(0.668, 0.0030, -40), _t(0.704, 0.0390, -47), _t(0.713, 0.0480, -60), _t(Y_FIN, 0.0600, -85)]


# ------------------------------------------------------------------ GRAVURES : un rinceau (volutes d'armurier) sur chaque flanc
PAS, Y_V0, NV = 0.166, -0.842, 8                  # pas des volutes, centre de la première, nombre
AMP = 0.0800
VIS = ((Y_V0, 0.0, 0.0245), (Y_V0 + PAS * 7, 0.0, 0.0245))     # l'oeil de la 1re et de la dernière volute est une vis


def gravures():
    """[(points (y, s), demi-largeurs)] : la tige, les volutes, les feuilles. Traits fins et pleins comme au burin : la couleur doit dominer"""
    L = []
    y = np.linspace(Y_V0 - 0.078, Y_V0 + PAS * (NV - 0.52), 260)
    ph = (y - Y_V0) / PAS * math.pi
    z = -AMP * np.cos(ph)
    bord = doux(y, y[0], y[0] + 0.06) * (1 - doux(y, y[-1] - 0.05, y[-1]))
    L.append((np.stack([y, z], 1), (0.0062 + 0.0016 * np.abs(np.cos(ph))) * (0.2 + 0.8 * bord)))
    for k in range(NV):
        yc, sg = Y_V0 + k * PAS, -1 if k % 2 == 0 else 1
        vis = k in (0, NV - 1)
        tours, r1 = (1.02, 0.0440) if vis else (1.55, 0.0150)
        t = np.linspace(0, 1, 110)
        a = sg * math.pi / 2 - sg * t * tours * 2 * math.pi    # part de la crête et tourne dans le sens de la tige
        r = AMP + (r1 - AMP) * (1 - (1 - t) ** 1.25)
        P = np.stack([yc + r * np.cos(a), r * np.sin(a)], 1)
        L.append((P, 0.0074 - 0.0040 * t))
        if not vis:
            L.append((P[-2:], np.array([0.0105, 0.0105])))      # la boule au bout
        # une feuille en virgule sur le dehors de la volute, vers le coin libre ; pas sur la première, elle déborderait sur l'anneau
        if k == 0:
            continue
        for (b, l, cr) in ((0.50, 0.056, 0.55),):
            a0 = sg * math.pi / 2 + sg * b * math.pi / 2
            p0 = np.array([yc + AMP * math.cos(a0), AMP * math.sin(a0)])
            d = np.array([math.cos(a0 + sg * cr), math.sin(a0 + sg * cr)])
            p1 = p0 + d * l * 0.5
            p2 = p0 + d * l * 0.7 + np.array([-l * 0.45, sg * l * 0.12])
            Q = bezier(p0, p1, p2, 14)
            Q[:, 1] = np.clip(Q[:, 1], -0.0905, 0.0905)
            u = np.linspace(0, 1, len(Q))
            L.append((Q, 0.0078 * np.sin(math.pi * np.clip(u * 0.85 + 0.12, 0, 1)) + 0.0008))
    return L


ETOILE = (0.545, 0.0, 0.062, 0.026)               # y, s, rayon dehors, rayon dedans


def etoile():
    y, z, R, r = ETOILE
    return np.array([(y + q * math.cos(a), z + q * math.sin(a)) for i in range(10) for q, a in [((R, r)[i % 2], math.pi + i * math.pi / 5)]])


# ------------------------------------------------------------------ LAME : profil
def milieu(y):
    """la pointe est 0,016 au-dessus de l'axe (comme le Classic)"""
    return BOUT[1] * doux(-np.asarray(y, float), 1.84, 2.30)


_prof = courbe([(-0.80, H_LAME), (-1.30, H_LAME), (-1.76, H_LAME), (-1.90, 0.0905), (-2.05, 0.0720), (-2.18, 0.0430), (-2.30, 0.0022)], 16)


def demi_haut(y):
    return np.interp(-np.asarray(y, float), -_prof[:, 0], _prof[:, 1])


def biseau(y):
    """hauteur du biseau : nulle au ricasso, 0,036 sur la lame, puis les deux biseaux se rejoignent en arête"""
    y = np.asarray(y, float)
    t = np.clip((-1.085 - y) / 0.075, 0, 1)
    dep = np.sqrt(1 - (1 - t) ** 2)
    h = demi_haut(y)
    f = (H_LAME - 0.036) * (1 - np.clip((-y - 1.84) / 0.270, 0, 1) ** 1.35)          # demi-hauteur du plat
    f = np.maximum(f, 0.0022)
    return np.minimum(dep * np.maximum(h - f, 0.0), h * 0.92)


def epais(y):
    return np.interp(-np.asarray(y, float), [0.8, 1.86, 2.10, 2.30], [E_LAME, E_LAME, E_LAME * 0.74, 0.0040])


def gorge(y):
    """(demi-hauteur, profondeur) de la gorge ; bouts ronds"""
    y = np.asarray(y, float)
    a, b, g, p = GORGE
    d = np.minimum(a - y, y - b)
    r = np.sqrt(np.clip(1 - (1 - np.clip(d / g, 0, 1)) ** 2, 0, 1))
    return np.maximum(g * r, 0.0012), p * r


# ------------------------------------------------------------------ POUSSOIR : un chien de revolver couché (y, z), pour la course 0
PT_BAS = 0.0215                                   # ce qui descend dans la rainure


def poussoir():
    """contour (y, z) : une rampe creuse et striée pour le pouce, qui monte vers un éperon tourné vers l'arrière ; dessous, la gorge du chien"""
    z0 = -H
    rampe = courbe([(-0.856, 0.0250), (-0.820, 0.0370), (-0.778, 0.0520), (-0.738, 0.0730), (-0.708, 0.0970)], 6)
    dents, n = [], 6
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rampe, axis=0), axis=1))])
    pt = lambda u: np.array([np.interp(u * s[-1], s, rampe[:, 0]), np.interp(u * s[-1], s, rampe[:, 1])])
    for i in range(n):
        a, b = pt((i + 0.10) / n), pt((i + 0.72) / n)
        d = (b - a) / np.linalg.norm(b - a)
        nr = np.array([-d[1], d[0]])                # vers le haut
        dents += [tuple(a), tuple(b + nr * 0.0105), tuple(b + d * 0.0035 + nr * 0.0085)]
    haut = [(-0.872, -PT_BAS), (-0.872, 0.0100), (-0.866, 0.0190)] + dents + \
           [(-0.702, 0.1060), (-0.688, 0.1120), (-0.672, 0.1110), (-0.662, 0.1020), (-0.661, 0.0900), (-0.670, 0.0760), (-0.684, 0.0600), (-0.695, 0.0420),
            (-0.699, 0.0260), (-0.699, 0.0100), (-0.690, 0.0040), (-0.668, 0.0030), (-0.668, -PT_BAS)]
    return [(y, z0 - h) for y, h in haut]
