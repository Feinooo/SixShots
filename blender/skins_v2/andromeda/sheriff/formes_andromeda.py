# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA (id « Andromeda ») : LES COTES. numpy seul. Le modèle et la peinture lisent les mêmes nombres.
Millimètres ; +X = flanc GAUCHE (côté joueur), -Y = avant, +Z = haut.
"""
import math
import numpy as np
STUD = 1000 / 8.75                                 # mm par stud
Z_ = np.array


def doux(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def norme(v):
    v = Z_(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def courbe(pts, n=4):
    """Catmull-Rom centripète, dimension quelconque"""
    P = [Z_(p, float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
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


# ------------------------------------------------------------------ REPÈRES DU JEU (mm)
PRISE, HAUT, BOUT = (0, 28, -14), (0, 28, 106), (0, -235.5, 60)
CENTRE, VISEE = (0, -18.5, 46.5), (0, 28.5, 90.0)
AXE_CHIEN, AXE_DETENTE, AXE_GRUE = (0, 21, 41), (0, -7.5, 11.5), (9.0, -45.7, 14.0)
COURSE_CHIEN, COURSE_DETENTE = 24.0, 26.0

# ------------------------------------------------------------------ CANON
ZB = 60.0
R_AME = 5.0
Y_BOUCHE = -235.5
CANON = [(-50.0, 0), (-50.0, 9.0), (-54.0, 9.0), (-54.2, 10.6), (-55.0, 11.2), (-58.6, 11.2), (-59.4, 10.6), (-59.6, 9.0), (-62.0, 8.5), (-100.0, 8.2), (-146.0, 7.8), (-146.2, 8.7), (-149.4, 8.7), (-149.6, 7.75),
         (-190.0, 7.45), (-222.0, 7.2), (-222.2, 9.2), (-223.4, 10.6), (-225.6, 11.2), (-228.0, 11.0), (-230.0, 10.0), (-231.2, 8.6), (-231.4, 7.9), (-234.6, 7.7), (Y_BOUCHE, 6.9), (Y_BOUCHE, 5.4),
         (Y_BOUCHE + 0.8, R_AME), (-212.0, R_AME), (-212.0, 0)]
# bande du dessus : y, demi-largeur en bas, demi-largeur en haut, dessus
BANDE = [(13.0, 6.2, 4.6, 78.6), (-10.0, 6.2, 4.6, 79.2), (-34.0, 6.0, 4.4, 79.4), (-54.0, 5.6, 4.1, 78.9), (-76.0, 5.0, 3.7, 77.4), (-104.0, 4.6, 3.4, 75.6), (-136.0, 4.3, 3.2, 74.4), (-170.0, 4.1, 3.0, 73.9), (-205.0, 4.0, 2.9, 73.9), (-221.0, 3.8, 2.6, 74.0)]
Z_GUIDON = VISEE[2]
GUIDON = [(-220.5, 72.6), (-216.5, 77.6), (-211.6, 83.4), (-207.4, 88.4), (-205.6, Z_GUIDON), (-203.2, Z_GUIDON), (-202.9, 88.2), (-201.9, 84.4), (-199.4, 80.2), (-195.2, 76.8), (-189.0, 74.4), (-184.0, 72.8)]
Z_CRAN = 82.8

# ------------------------------------------------------------------ LE CROISSANT (la lame du karambit, en grand)
# Un vrai croissant : deux arcs de cercle. CREUX_C = bord creux, FIL_C = tranchant : (centre y, centre z, rayon)
CREUX_C, FIL_C = (-126.0, 113.0, 100.0), (-112.0, 72.4, 91.9)
RAYONS_C = (-118.0, 90.0)                           # les barreaux du maillage partent de là
Y_TALON = -55.5


def _perce(c, a):
    """point du cercle c dans la direction a (degrés, 0 = vers le bas, + = vers l'avant) depuis RAYONS_C"""
    d = Z_([-math.sin(math.radians(a)), -math.cos(math.radians(a))])
    o = Z_(RAYONS_C) - Z_(c[:2])
    k = o @ d
    return Z_(RAYONS_C) + d * (-k + math.sqrt(k * k - o @ o + c[2] ** 2))


def _bout():
    """angle de la pointe : les deux arcs s'y rejoignent, à 0,5 mm près"""
    lo, hi = 0.0, 80.0
    o = Z_(RAYONS_C)
    for _ in range(50):
        m = (lo + hi) / 2
        g = np.linalg.norm(_perce(FIL_C, m) - o) - np.linalg.norm(_perce(CREUX_C, m) - o)
        lo, hi = (m, hi) if g > 0.5 else (lo, m)
    return lo


V_FEN = (3.9, 0.615)                                # la fenêtre de ciel : du bord creux + 3,9 mm à 61,5 % de la largeur
T_FEN = (0.045, 0.80)                               # où elle s'ouvre et se ferme (part du croissant)
T_MILIEU = 0.30
L_FILET, H_FILET, CREUX = 1.45, 0.55, 0.40          # filet d'or : largeur, relief ; fenêtre en retrait


def croissant(n=3):
    """-> I, O (2D), demi-épaisseur, t (0 au talon, 1 à la pointe), s (mm le long du milieu)"""
    N, k = 11 * n + 1, 3 * n
    a0, a1 = -26.0, _bout()                                                   # a0 : le premier barreau rayonnant
    z_c = lambda c, y: c[1] - np.sqrt(np.maximum(c[2] ** 2 - (y - c[0]) ** 2, 0))
    I, O = [], []
    for i in range(N):
        if i >= k:
            f = (i - k) / (N - 1 - k)
            a = a0 + (a1 - a0) * (f + 0.12 * math.sin(math.pi * f) * f)       # plus serré vers la pointe
            I.append(_perce(CREUX_C, a)); O.append(_perce(FIL_C, a))
    for i in range(k)[::-1]:                                                  # le talon est droit : il entre dans la garde, puis les barreaux s'inclinent
        f = i / k
        y, v = [Y_TALON + (q - Y_TALON) * f for q in (I[-(N - k)][0], O[-(N - k)][0])]
        I.insert(0, Z_([y, z_c(CREUX_C, y)])); O.insert(0, Z_([v, z_c(FIL_C, v)]))
    I, O = Z_(I), Z_(O)
    m = (I + O) / 2
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(m, axis=0), axis=1))])
    t = s / s[-1]
    e = np.interp(t, [0, 0.30, 0.50, 0.70, 0.84, 0.94, 1], [4.7, 4.65, 4.4, 3.8, 2.7, 1.4, 0.35])
    return I, O, e, t, s


def fenetre(t, w):
    """-> milieu et demi-largeur de la fenêtre de ciel, et force du filet d'or (1 -> 0 vers la pointe)"""
    a, b = V_FEN[0], V_FEN[1] * w
    c, d = np.minimum((a + b) / 2, 0.5 * w), np.maximum((b - a) / 2, 0)      # vers la pointe, trop étroite pour une fenêtre, tout se range au milieu
    t0, t1 = T_FEN
    u = np.clip((t - t0) / 0.075, 0, 1)
    k = np.sqrt(np.clip(1 - (1 - u) ** 2, 0, 1)) * (1 - np.clip((t - T_MILIEU) / (t1 - T_MILIEU), 0, 1) ** 2)
    k = np.where((t <= t0 + 1e-9) | (t >= t1 - 1e-9), 0, np.minimum(k, 1))
    return c, d * k, 1 - doux(t, 0.86, 0.95)


_G = {}


def coord_croissant(Y, Z):
    """point du plan (y, z) -> t, n (mm depuis le bord creux), w (largeur), s (mm le long du milieu)"""
    if "c" not in _G:
        _G["c"] = croissant(24)
    I, O, e, t, s = _G["c"]
    D = O - I
    w = np.linalg.norm(D, axis=1)
    out = np.zeros((4, len(Y)), np.float32)
    for k in range(0, len(Y), 20000):
        q = slice(k, k + 20000)
        dy, dz = Y[q][:, None] - I[:, 0], Z[q][:, None] - I[:, 1]
        x = (D[:, 0] * dz - D[:, 1] * dy) / w               # distance signée à chaque barreau
        v = (dy * D[:, 0] + dz * D[:, 1]) / w
        g = np.abs(x) + 3.0 * np.maximum(np.maximum(-v, v - w), 0)
        i = np.argmin(g, 1)
        r = np.arange(len(i))
        x0 = x[r, i]
        j = np.where(i == 0, 1, np.where(i == len(s) - 1, i - 1, np.where(np.abs(x[r, np.minimum(i + 1, len(s) - 1)]) < np.abs(x[r, np.maximum(i - 1, 0)]), i + 1, i - 1)))
        x1 = x[r, j]
        f = np.clip(x0 / np.where(np.abs(x0 - x1) < 1e-9, 1e-9, x0 - x1), 0, 1)
        m = lambda a, b: a + (b - a) * f
        out[0, q], out[3, q], out[2, q], out[1, q] = m(t[i], t[j]), m(s[i], s[j]), m(w[i], w[j]), m(v[r, i], v[r, j])
    return out


# ------------------------------------------------------------------ LE GYROSCOPE, dans le creux
GYRO = (0.0, -112.0, 32.7)
R_LIBRE = 18.2                                      # sphère balayée : tout le gyroscope tient dedans, dans tous les sens
R_PLANETE = 9.4
ANNEAU_1 = (10.5, 14.0, 0.42)                        # dedans, dehors, demi-épaisseur : un disque plat, l'anneau de la planète
ANNEAU_2 = (14.6, 17.6, 1.55)                       # anneau d'or épais
N_1 = norme((0.36, -0.10, 0.93))                    # normale de chaque anneau au repos
N_2 = norme((0.80, 0.34, -0.50))


def diametre(n, vers):
    """axe de bascule : le diamètre de l'anneau le plus proche de « vers »"""
    v = Z_(vers, float)
    return norme(v - n * (v @ n))


AXE_1 = diametre(N_1, (0, 1, 0))
AXE_2 = diametre(N_2, (0, 0, 1))

# ------------------------------------------------------------------ CARCASSE
X_CADRE = 11.5
CY = (4.0, -43.0)                                   # barillet : face arrière, face avant
R_BAR, R_CERCLE, R_CHAMBRE = 21.4, 13.5, 4.75
R_CALOTTE, Y_CALOTTE = 5.75, 8.35
Y_AR = 9.3                                          # bord arrière de la fenêtre du barillet = avant du dos
#        z     dos    demi-largeur   demi-largeur devant
DOS_ = [(1.5, 44.5, 11.4, 10.4), (8.0, 43.0, 12.1, 10.8), (16.0, 42.3, 12.8, 10.9), (23.0, 42.6, 13.3, 10.0), (30.0, 43.4, 13.6, 8.9), (34.0, 43.8, 13.7, 8.5), (42.0, 44.3, 13.7, 8.2), (50.0, 44.2, 13.5, 8.2), (58.0, 42.6, 13.1, 8.5),
        (64.0, 39.8, 12.8, 9.4), (69.0, 35.8, 12.4, 10.4), (73.0, 31.0, 11.8, 10.4), (76.0, 25.6, 10.6, 9.6), (78.2, 19.0, 8.6, 8.0)]
X_FENTE, Z_FENTE, Y_FENTE = 3.4, 34.0, 12.4


def dos(z):
    D = Z_(DOS_)
    return [np.interp(z, D[:, 0], D[:, i]) for i in (1, 2, 3)]


def demi_dos(yb, w, xf, fente, ya=None):
    """contour gauche d'une tranche du dos, de l'avant vers l'arrière : [(x, y)...] (nombre de points fixe)"""
    Y_A = Y_AR if ya is None else ya                 # ya : le bord avant, reculé en bas pour arrondir le coin
    L = yb - Y_A
    P = [(xf - 0.9, Y_A), (xf, Y_A + 0.9)]
    for s in (0.10, 0.18, 0.27, 0.40, 0.55, 0.68):
        f = math.sin(math.pi / 2 * min(1, s / 0.27))
        x = xf + (w - xf) * f
        if s > 0.27:
            x = w * (1 - 0.17 * (s - 0.27) / 0.41)
        P.append((x, Y_A + s * L))
    x0 = w * 0.83
    uf = (1 - (X_FENTE / x0) ** (1 / 0.62)) ** (1 / 2.3)
    for q in (0.36, 0.62, 0.82, 0.94):
        u = q * uf
        P.append((x0 * (1 - u ** 2.3) ** 0.62, Y_A + (0.68 + 0.32 * u) * L))
    yf = Y_A + L * (0.68 + 0.32 * (1 - (X_FENTE / x0) ** (1 / 0.62)) ** (1 / 2.3))
    yc = Y_A + L * (0.68 + 0.32 * (1 - (X_FENTE / 2 / x0) ** (1 / 0.62)) ** (1 / 2.3))
    return P + [(X_FENTE, yf), (X_FENTE, Y_FENTE) if fente else (X_FENTE / 2, yc)]


# le médaillon : une galaxie vue de face, sertie dans chaque hanche ; c'est une pièce qui tourne
MED = (26.6, 46.5)                                  # y, z du centre
R_MED, R_SERTI = 11.4, 13.9
N_MED = norme((1.0, 0.135, 0.055))

# ------------------------------------------------------------------ CROSSE : y, z ; profondeur devant, derrière ; demi-largeur
CROSSE = [(29.6, 6.0, 13.2, 13.8, 11.0), (30.4, -2.0, 14.6, 14.4, 11.6), (31.4, -9.0, 15.6, 14.4, 11.9), (32.9, -16.0, 13.4, 14.2, 11.9), (35.2, -24.0, 15.0, 14.2, 11.8), (38.0, -32.0, 15.4, 14.4, 11.7), (41.0, -39.5, 13.0, 14.6, 11.4),
          (44.6, -47.5, 14.2, 14.6, 11.0), (48.6, -55.5, 14.4, 14.2, 10.5), (52.6, -63.0, 12.0, 13.4, 9.8), (56.6, -70.5, 11.4, 12.2, 9.0), (60.4, -78.0, 10.6, 10.6, 8.0), (63.6, -85.0, 9.6, 9.2, 6.6)]
ANNEAU_C = (69.0, -97.5)                            # anneau du karambit : centre y, z
R_ANNEAU = (10.6, 17.2, 5.2)                        # dedans, dehors, demi-épaisseur

PONTET = [(-49.5, 7.0), (-52.0, -3.0), (-50.5, -13.0), (-44.0, -21.5), (-33.5, -26.6), (-21.0, -28.4), (-8.0, -27.6), (3.5, -23.6), (12.5, -16.4), (17.6, -7.0), (19.8, 2.0)]
CHIEN = [  # y, z ; demi-largeur ; demi-épaisseur dans le plan (abattu)
    (21.0, 47.0, 2.5, 5.6), (21.6, 54.0, 2.5, 5.6), (23.2, 61.0, 2.5, 5.6), (26.6, 67.0, 2.6, 5.4), (31.8, 70.8, 2.75, 5.0), (38.0, 72.8, 3.6, 4.4), (44.4, 74.6, 4.1, 3.5), (50.2, 77.6, 3.0, 2.3), (54.4, 82.6, 0.9, 0.7)]
DETENTE = [(-11.4, 14.6), (-3.6, 14.6), (-2.9, 8.0), (-4.0, 1.0), (-6.4, -6.0), (-10.2, -11.8), (-15.0, -15.4), (-18.4, -15.6), (-18.6, -13.4), (-15.2, -11.6), (-12.3, -6.6), (-11.0, 0.0), (-11.2, 8.0)]
X_FLASQUE = 12.6
