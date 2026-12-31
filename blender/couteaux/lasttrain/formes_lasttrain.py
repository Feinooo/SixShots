# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau LAST TRAIN (identifiants « LastTrain ») : LES FORMES. numpy seul, aucun fichier écrit.
Seule source des contours et des cotes : le modèle (build_lasttrain.py) et la peinture (peindre_lasttrain.py) lisent les mêmes fonctions.

Repère du modèle : -y = la pointe, prise en y = 0 ; z+ = bas de l'écran ; x- = vers l'oeil. 1 unité = 1 stud.
Contour de la lame, roues, foyer, cheminée : docs/couteaux/DIRECTION_ARTISTIQUE.md §4.1 et silhouettes.py (last_train).
"""
import math
import numpy as np

BOUT = (-2.30, -0.015778)                         # Marqueur_Bout du Classic = la pointe visible

# ------------------------------------------------------------------ LE MÉCANISME (ne bouge plus : l'agent des gestes s'appuie dessus)
ROUE_A, ROUE_B = (-0.625, 0.330), (-1.000, 0.330)  # centres (y, z)
R_MANETON, A_MANETON = 0.092, 20.0                # le maneton : distance au centre, angle au repos (vers la main, un peu en bas)
MANETON = (R_MANETON * math.cos(math.radians(A_MANETON)), R_MANETON * math.sin(math.radians(A_MANETON)))
AXE_BIELLE = (ROUE_A[0] + MANETON[0], ROUE_A[1] + MANETON[1])
R_BOUDIN, R_ROUE = 0.170, 0.164                   # boudin (côté châssis), bandage
X_ROUE = (0.084, 0.148)                           # |x| de la roue ; moyeu jusqu'à 0,155
X_BIELLE = (0.160, 0.187)
R_AXE, R_PALIER = 0.030, 0.035                    # l'essieu et son trou dans le châssis
R_TOURILLON, R_ALESAGE = 0.0160, 0.0192           # le maneton et le trou de la bielle
CHEMINEE = (-0.620, -0.500)                       # Marqueur_Cheminee (y, z)

# ------------------------------------------------------------------ LE FOYER
FEN = (-0.760, -0.500, -0.140, 0.080)             # fenêtre : y0, y1, z haut (clé de l'arc), z bas
BLOC = (-0.850, -0.420, -0.225, 0.130)
X_BLOC, X_FOYER, X_FOND = 0.120, 0.080, 0.050     # flanc ; surface des braises ; fond du creux (derrière les braises)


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


def doux(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def mel(a, b, t):
    return a + (b - a) * t


def arc(cy, cz, r, a0, a1, n):
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def decaler_contour(P, d):
    """décale un contour fermé vers l'extérieur (d > 0), point par point (bissectrice). -> (points, directions)"""
    P = np.asarray(P, float)
    e = np.roll(P, -1, 0) - P
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-12
    aire = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    n = np.stack([e[:, 1], -e[:, 0]], 1) * (1 if aire > 0 else -1)
    m = n + np.roll(n, 1, 0)
    m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-12
    c = np.clip(np.sum(m * n, 1), 0.5, 1)
    return P + m * (d / c)[:, None], m


def dist_ligne(Y, W, P, r=0.0):
    """distance de chaque point (Y, W) à la ligne brisée P, moins r"""
    P = np.asarray(P, float)
    D = np.full(np.shape(Y), 9.0, np.float32)
    for a, b in zip(P[:-1], P[1:]):
        d = b - a
        L2 = d @ d
        if L2 < 1e-14:
            continue
        t = np.clip(((Y - a[0]) * d[0] + (W - a[1]) * d[1]) / L2, 0, 1)
        D = np.minimum(D, np.hypot(Y - a[0] - t * d[0], W - a[1] - t * d[1]))
    return D - r


def dedans(Y, W, P):
    ok = np.zeros(np.shape(Y), bool)
    P = np.asarray(P, float)
    for (y0, z0), (y1, z1) in zip(P, np.roll(P, -1, 0)):
        if z0 != z1:
            ok ^= ((z0 > W) != (z1 > W)) & (Y < (y1 - y0) * (W - z0) / (z1 - z0) + y0)
    return ok


def poly(Y, W, P):
    """distance signée à un polygone (négative dedans)"""
    d = dist_ligne(Y, W, np.concatenate([P, P[:1]]))
    return np.where(dedans(Y, W, P), -d, d)


# ------------------------------------------------------------------ LA LAME (un Bowie dont le dos est un vrai rail)
_dos = np.concatenate([[(-0.70, -0.185), (-1.62, -0.185)], courbe([(-1.62, -0.185), (-1.74, -0.150), (-1.90, -0.085), (-2.08, -0.040), BOUT], 16)[1:]])
_fil = np.concatenate([[(-0.70, 0.215), (-1.200, 0.215), (-1.206, 0.222), (-1.213, 0.250), (-1.219, 0.281), (-1.227, 0.300)],
                       courbe([(-1.227, 0.300), (-1.42, 0.318), (-1.62, 0.320), (-1.86, 0.290), (-2.05, 0.215), (-2.20, 0.105), BOUT], 16)[1:]])
Y_LAME0 = -0.775                                  # où la lame finit, à l'intérieur du bloc
STATIONS = np.array([Y_LAME0, -0.88, -1.02, -1.14, -1.200, -1.206, -1.213, -1.219, -1.227, -1.238, -1.250, -1.265, -1.285, -1.31, -1.36, -1.43, -1.50, -1.55,
                     -1.585, -1.620, -1.655, -1.69, -1.725, -1.765, -1.81, -1.86, -1.91, -1.96, -2.01, -2.06, -2.11, -2.155, -2.195, -2.23, -2.260, -2.282])


def dos(y):
    return np.interp(-np.asarray(y, float), -_dos[:, 0], _dos[:, 1])


def fil(y):
    return np.interp(-np.asarray(y, float), -_fil[:, 0], _fil[:, 1])


def k_rail(y):
    """0 = champignon de rail, 1 = contre-tranchant"""
    return doux(-np.asarray(y, float), 1.585, 1.765)


def k_ame(y):
    """0 = âme creusée du rail, 1 = plus de creux"""
    return doux(-np.asarray(y, float), 1.50, 1.70)


def affute(y):
    """0 au talon, 1 sur la lame affûtée : le biseau démarre en quart de rond"""
    t = np.clip((-1.212 - np.asarray(y, float)) / 0.095, 0, 1)
    return np.sqrt(1 - (1 - t) ** 2)


def bandes(y):
    """les lignes qui courent le long de la lame, du dos au fil :
    (bas du champignon, haut de l'âme, bas de l'âme, haut du patin, bas du patin, ligne du biseau)"""
    y = np.asarray(y, float)
    S, F = dos(y), fil(y)
    L = np.maximum(F - S, 1e-6)
    q = np.minimum(1, L / 0.30)
    k, ka = k_rail(y), k_ame(y)
    hh = mel(0.056, np.minimum(0.062, 0.30 * L), k)
    a = S + hh
    b = a + 0.013 * q
    c = b + 0.070 * (1 - 0.72 * ka) * q
    d = c + 0.014 * q
    e = d + 0.016 * q
    zb = F - affute(y) * np.minimum(0.092, 0.36 * L)
    return a, b, c, d, e, np.maximum(zb, e + 0.002 * q)


def epais(y):
    return 1 - 0.72 * doux(-np.asarray(y, float), 1.66, 2.30) ** 1.2


def section(y):
    """demi-section de la lame en y : [(|x|, z)...] du dos au fil, 13 points"""
    S, F = float(dos(y)), float(fil(y))
    a, b, c, d, e, zb = [float(v) for v in bandes(y)]
    k, ka, ep, af = float(k_rail(y)), float(k_ame(y)), float(epais(y)), float(affute(y))
    g = 0.0270 * ep                               # demi-épaisseur du plat
    hh = a - S
    rail = [(0.0300, S), (0.0415, S + 0.0100), (0.0430, S + 0.0200), (0.0430, a - 0.0100), (0.0350, a)]
    t = lambda u: (0.0024 + (g - 0.0024) * u, S + hh * u)
    contre = [t(0), t(0.22), t(0.45), t(0.80), t(1.0)]
    P = [(mel(r[0], s[0], k), mel(r[1], s[1], k)) for r, s in zip(rail, contre)]
    w = mel(0.0170, g, ka)
    f = mel(0.0300, g, ka)
    xb = 0.0205 * ep
    P += [(w, b), (w, c), (f, d), (f, e), (mel(0.0262, g, ka), e + 0.004 * min(1, (F - S) / 0.3)), (xb, zb), (mel(xb, 0.0022, af), F)]
    return P


# ------------------------------------------------------------------ CONTOURS DU CHÂSSIS (y, z)
def contour_fenetre(m=0.0, n=8):
    """porte du foyer : bas droit, haut en arc surbaissé ; m = agrandie de m"""
    y0, y1, z0, z1 = FEN[0] - m, FEN[1] + m, FEN[2] - m, FEN[3] + m
    c, l = (y0 + y1) / 2, (y1 - y0) / 2
    fl = 0.070                                    # flèche de l'arc
    r = (l * l + fl * fl) / (2 * fl)
    a = math.degrees(math.asin(l / r))
    return [(y0, z1)] + arc(c, z0 + r, r, -90 - a, -90 + a, n) + [(y1, z1)]


def haut_fenetre(y, m=0.0):
    """z du haut de la fenêtre en y"""
    y0, y1 = FEN[0] - m, FEN[1] + m
    c, l, fl = (y0 + y1) / 2, (y1 - y0) / 2, 0.070
    r = (l * l + fl * fl) / (2 * fl)
    return FEN[2] - m + r - np.sqrt(np.maximum(r * r - (np.asarray(y, float) - c) ** 2, 0))


CONTOUR_BLOC = [(BLOC[0], BLOC[3]), (BLOC[0], BLOC[2])] + [(-0.462, BLOC[2]), (BLOC[1], -0.180), (BLOC[1], BLOC[3])]
LONGERON = [(-1.186, 0.095), (-1.186, 0.215), (-1.140, 0.300), (-1.060, 0.375), (-0.960, 0.405), (-0.660, 0.405), (-0.560, 0.385), (-0.470, 0.300), (-0.440, 0.220), (-0.440, 0.095)]
X_LONGERON = 0.070
TABLIER = (-1.205, -0.440, 0.098, 0.138)          # y0, y1, z haut, z bas
X_TABLIER = 0.150
TRAVERSE = (-1.206, -1.174, 0.092, 0.222)
ECLISSE = (-1.165, -0.885)                        # la barre boulonnée sur l'âme du rail : y0, y1
BARREAUX = [FEN[0] + (FEN[1] - FEN[0]) * (i + 0.5) / 5 for i in range(5)]
L_BARREAU = 0.0190
RIVETS = [(-0.800, -0.150), (-0.800, -0.040), (-0.800, 0.068), (-0.722, -0.176), (-0.630, -0.187), (-0.538, -0.176)]      # sur le bloc (y, z), rayon 0,0185
R_RIVET = 0.0185


# ------------------------------------------------------------------ DESSINS GRAVÉS
def _n5():
    """« N° 5 », lettres à empattements, dans une boîte de 1 de haut : listes de polygones (u droite, v bas)"""
    R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    N = [R(0.00, 0.00, 0.30, 0.13), R(0.07, 0.00, 0.23, 1.00), R(0.00, 0.87, 0.30, 1.00), R(0.62, 0.00, 0.92, 0.13), R(0.69, 0.00, 0.85, 1.00),
         [(0.13, 0.00), (0.31, 0.00), (0.85, 0.86), (0.85, 1.00), (0.76, 1.00), (0.13, 0.16)]]
    cinq = [R(0.10, 0.00, 0.60, 0.17), R(0.10, 0.00, 0.25, 0.52)]
    ext = arc(0.315, 0.665, 0.335, -128, 142, 26)
    dede = arc(0.300, 0.665, 0.170, 142, -128, 26)
    cinq.append(ext + dede)
    cinq.append([(0.02, 0.76), (0.18, 0.76), (0.20, 0.86), (0.06, 0.90)])
    return N, cinq


N_, CINQ_ = _n5()


def d_numero(U, V):
    """distance (en hauteurs de lettre) au numéro : négative dans la lettre. U : 0 à 2,15 ; V : 0 en haut, 1 en bas"""
    D = np.full(np.shape(U), 9.0, np.float32)
    for p in N_:
        D = np.minimum(D, poly(U, V, np.array(p)))
    q = np.hypot((U - 1.14) / 1.0, (V - 0.20) / 1.08)
    D = np.minimum(D, np.abs(q - 0.125) - 0.052)
    D = np.minimum(D, poly(U, V, np.array([(1.00, 0.46), (1.28, 0.46), (1.28, 0.55), (1.00, 0.55)])))
    for p in CINQ_:
        D = np.minimum(D, poly(U - 1.50, V, np.array(p)))
    return D


NUMERO = (-1.585, 0.030, 0.150)                   # bord gauche (y), haut (z), hauteur


def d_roue_gravee(U, V):
    """le motif du verso : une roue à huit rayons entre deux fers (le même dessin tête en bas). Unité = rayon"""
    q, a = np.hypot(U, V), np.arctan2(V, U)
    D = np.minimum(np.abs(q - 0.90) - 0.085, q - 0.22)
    k = (a / (math.pi / 4) - np.round(a / (math.pi / 4))) * (math.pi / 4)
    D = np.minimum(D, np.where((q > 0.15) & (q < 0.9), np.abs(q * np.sin(k)) - 0.050, 9))
    for s in (-1, 1):
        for v, l, e in ((0.0, 2.40, 0.085), (0.34, 2.00, 0.055), (-0.34, 2.00, 0.055)):
            t = np.clip((s * U - 1.22) / (l - 1.22), 0, 1)
            D = np.minimum(D, np.where(s * U > 0, np.hypot(s * U - (1.22 + t * (l - 1.22)), V - v) - e * (1 - 0.75 * t), 9))
    return D


if __name__ == "__main__":
    for y in (-0.9, -1.25, -1.5, -1.62, -1.7, -1.8, -2.0, -2.2, -2.28):
        s = section(y)
        z = [p[1] for p in s]
        print(y, "ordre", all(b >= a - 1e-9 for a, b in zip(z, z[1:])), [(round(a, 4), round(b, 3)) for a, b in s])
