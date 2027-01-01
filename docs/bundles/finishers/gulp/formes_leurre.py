# -*- coding: utf-8 -*-
"""
SIX SHOTS, finisher GULP (Sheriff BIG CATCH) : LES FORMES du leurre géant. numpy seul, aucun fichier écrit.
Seule source des contours : le modèle (leurre.py) et la peinture (peindre_leurre.py) lisent les mêmes fonctions.

Repère Blender : y = 0 au bout du museau, y = 9 au bout de la queue ; +z = le dos ; x = les flancs. 1 unité = 1 stud. Dans le jeu : (-x, z, y).
Le corps est du bois tourné : une section ovale le long d'un axe droit. th = l'angle dans la section, 0 au ventre, pi au dos.
"""
import math
import numpy as np

LONG = 9.0                                         # du museau au bout de la queue
L = 7.3                                            # longueur peinte du corps (museau -> racine de la queue)
EXPO = 0.88                                        # section un peu plus carrée qu'une ellipse (la même que le couteau)
Y_COU, Y_JOINT, Y_QUEUE = 2.95, 5.45, 7.10         # les articulations : tête / avant / arrière / queue (sur l'axe, z = 0)
CHARNIERE = (2.45, -0.10)                          # (y, z) l'axe de la mâchoire
OEIL = (1.62, 0.66)                                # (y, z) le centre de l'oeil
R_OEIL, SAILLIE = 0.54, 0.27                       # la bille, et ce qui en dépasse du flanc


def courbe(pts, n=8):
    """Catmull-Rom centripète (celle de formes_bigcatch.py)"""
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


def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def table(pts):
    P = courbe(pts, 24)
    return lambda s: np.interp(s, P[:, 0], P[:, 1])


# ------------------------------------------------------------------ LE CORPS : dos, ventre (vers le bas), demi-largeur, ligne de la bouche
DOS = table([(0, 0.74), (0.40, 1.04), (1.0, 1.36), (2.0, 1.68), (3.1, 1.84), (4.3, 1.68), (5.45, 1.24), (6.4, 0.80), (7.3, 0.56)])
VENTRE = table([(0, 0.58), (0.40, 0.92), (1.0, 1.26), (2.0, 1.64), (3.1, 1.88), (4.3, 1.70), (5.45, 1.18), (6.4, 0.70), (7.3, 0.50)])
LARGE = table([(0, 0.74), (0.40, 0.95), (1.0, 1.14), (2.0, 1.32), (3.1, 1.40), (4.3, 1.28), (5.45, 0.94), (6.4, 0.60), (7.3, 0.40)])
BOUCHE = table([(0, -0.08), (0.7, -0.27), (1.5, -0.34), (2.45, -0.10)])      # elle remonte au coin : la bouche fermée, il sourit
LEVRE = 0.30                                       # épaisseur peinte d'une lèvre

_TH = np.linspace(0, math.pi, 2001)
_b = np.sign(np.cos(_TH)) * np.abs(np.cos(_TH)) ** EXPO
_x = np.abs(np.sin(_TH)) ** EXPO
_Q = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_b * 1.80), np.diff(_x * 1.36)))])
H_PEAU = float(_Q[-1])                             # demi-tour de peau d'une section moyenne, en studs
_Q = _Q / _Q[-1]


def q_de(th):
    return np.interp(th, _TH, _Q)


def th_de(q):
    return np.interp(q, _Q, _TH)


def th_bouche(y):
    """l'angle où la section croise la ligne de la bouche (un peu sous l'axe)"""
    b = np.clip(-BOUCHE(y) / VENTRE(y), 0, 0.95)
    return np.arccos(b ** (1 / EXPO))


def ouie(q):
    """(y) le bord de l'ouïe, une courbe ouverte vers l'avant"""
    q = np.asarray(q, float)
    return 3.28 - 0.60 * np.abs((q - 0.42) / np.where(q < 0.42, 0.42, 0.58)) ** 2.2


def peau(y, th, levres=True):
    """(x, y, z) de la peau ; le museau s'arrondit VERS la ligne de la bouche : chaque lèvre garde son bord"""
    y, th = np.broadcast_arrays(np.asarray(y, float), np.asarray(th, float))
    c = np.cos(th)
    b = np.sign(c) * np.abs(c) ** EXPO
    z = np.where(c < 0, -b * DOS(y), -b * VENTRE(y))
    x = np.abs(np.sin(th)) ** EXPO * LARGE(y)
    k = np.clip(y / 0.95, 0, 1)
    r = np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1))
    zm = BOUCHE(y)
    d = z - zm
    z = zm + d * (0.56 + 0.44 * r)
    x = x * (0.76 + 0.24 * r)
    yy = y.copy()
    if levres:                                     # le bourrelet des lèvres
        h = np.abs(z - zm)
        g = np.exp(-((h - 0.13) / 0.12) ** 2) * (1 - doux(y, 1.9, 2.4)) * np.clip(x * 4, 0, 1)
        x = x + 0.085 * g
        yy = yy - 0.05 * g * (1 - k)
    return np.stack([x, yy, z], -1)


def angle_de(y, z):
    """th d'un point du flanc vu de côté"""
    w = DOS(y) if z > 0 else VENTRE(y)
    b = -z / w
    return math.acos(np.sign(b) * min(abs(b), 0.999) ** (1 / EXPO))


def x_flanc(y, z):
    return float(peau(y, angle_de(y, z))[0])


# ------------------------------------------------------------------ QUEUE ET NAGEOIRES : des éventails fermés (les mêmes que le couteau)
def longueur(P):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def le_long(P, u):
    l = longueur(P)
    return np.stack([np.interp(np.asarray(u) * l[-1], l, P[:, k]) for k in range(P.shape[1])], -1)


class Eventail:
    """u de 0 à 1 le long de l'attache et du bord libre ; v = 0 à l'attache, 1 au bord"""
    def __init__(s, base, bord, depart, ep, nu, nv):
        s.base, s.bord = courbe(base, 24), courbe(bord, 24)
        s.dep, s.ep_, s.nu, s.nv = np.array(depart, float), ep, nu, nv

    def pt(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a, b = le_long(s.base, u), le_long(s.bord, u)
        c = a + s.dep * np.linalg.norm(b - a, axis=-1, keepdims=True)
        w = v[..., None]
        return (1 - w) ** 2 * a + 2 * w * (1 - w) * c + w ** 2 * b

    def ep(s, u, v):
        return s.ep_(*np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)))


def ep_queue(u, v):
    b = np.abs(2 * u - 1)
    corps = 0.42 * (1 - np.minimum(b * 0.985, 0.999) ** (2 / EXPO)) ** (EXPO / 2)
    lent = 0.07 + 0.13 * np.clip(1 - b ** 2, 0, 1) ** 0.8
    k = doux(v, 0.05, 0.60)
    return np.maximum(corps * (1 - k) + lent * k, 0.07) * (1 - 0.45 * doux(v, 0.55, 1.0))


ep_nag = lambda u, v: 0.13 - 0.08 * v ** 0.75
# (y, z) ; u = 0 en haut
QUEUE = Eventail([(7.02, 0.56), (7.02, 0.0), (7.02, -0.50)],
                 [(8.20, 1.86), (8.68, 2.06), (9.00, 1.98), (8.80, 1.30), (8.46, 0.56), (8.36, 0.02), (8.44, -0.52), (8.68, -1.20), (8.82, -1.84), (8.52, -1.90), (8.12, -1.70)],
                 (0.40, 0.0), ep_queue, 20, 6)
DORSALE = Eventail([(3.55, 1.62), (4.25, 1.52), (4.95, 1.28)], [(3.95, 2.28), (4.40, 2.44), (4.90, 2.30), (5.38, 1.92), (5.42, 1.62)], (0.16, 0.30), ep_nag, 10, 3)
ANALE = Eventail([(5.72, -0.92), (6.10, -0.74), (6.48, -0.58)], [(6.02, -1.36), (6.38, -1.52), (6.74, -1.40), (6.92, -1.12)], (0.16, -0.30), ep_nag, 8, 3)
# la pectorale, à plat : (a : vers l'arrière, b : vers le large), attache sur b = 0
PECTORALE = Eventail([(-0.34, -0.10), (0.04, -0.06), (0.40, -0.10)], [(0.52, 1.52), (0.98, 1.86), (1.44, 1.72), (1.34, 1.16), (1.06, 0.66), (0.78, 0.30)], (0.06, 0.40), ep_nag, 10, 4)
EPAULE = (3.86, -0.62)                             # (y, z) l'attache de la pectorale sur le flanc
