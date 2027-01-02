# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau ANDROMEDA (MYTHIC ; identifiants « Andromeda » / « K_Andromeda ») : LES FORMES. numpy seul, aucun fichier écrit.
Seule source des contours : le modèle (build_andromeda.py), la peinture (peindre_andromeda.py) et les contrôles (banc_tenue.py) lisent ces fonctions.

DEUX REPÈRES
  modèle : celui de blender/Knife.fbx (-y = pointe du Classic, prise en y = 0 ; z+ = bas de l'écran ; x- = vers l'oeil ; 1 unité = 1 stud).
  couteau (u, v, w) : origine = centre de l'anneau ; u = le long du manche, de l'anneau vers la lame ; v = dans le plan de la lame, vers le haut de
           l'écran (la pointe remonte vers v+) ; w = la normale du plat, vers l'oeil. Tout se dessine ici ; TENUE place ce repère dans le modèle.
LA TENUE : prise inversée. L'anneau sort à gauche du poing, la lame à droite, elle remonte en croissant. Tranchant dehors (v-, puis u+).
"""
import math
import numpy as np

Z = np.array


def norme(v):
    v = Z(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# ------------------------------------------------------------------ LA TENUE (réglée sur la capture du user : banc_tenue.py)
TILT = 24.0            # (degrés) le manche s'éloigne de l'oeil vers la droite : il traverse le poing au plus court
PENTE = 10.0             # (degrés) il descend vers la droite de l'écran
CENTRE = Z([-0.584, -0.584, -0.392])     # centre de l'anneau, repère du modèle


def _base():
    t, p = math.radians(TILT), math.radians(PENTE)
    u = Z([math.sin(t), math.cos(t) * math.cos(p), math.cos(t) * math.sin(p)])
    w = norme(Z([-1.0, 0, 0]) - u * (Z([-1.0, 0, 0]) @ u))             # le plat, aussi face à l'oeil que possible
    v = np.cross(w, u)
    if v[2] > 0:
        v = -v
    return np.stack([u, v, w])


BASE = _base()         # lignes : u, v, w dans le modèle


def vers_modele(p):
    return CENTRE + np.asarray(p, float) @ BASE


def dir_modele(d):
    return np.asarray(d, float) @ BASE


def vers_couteau(p):
    return (np.asarray(p, float) - CENTRE) @ BASE.T


# ------------------------------------------------------------------ outils
def courbe(pts, n=8):
    """Catmull-Rom centripète : passe par tous les points"""
    P = [Z(p, float) for p in pts]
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
    return Z(out)


def longueur(P):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def table(pts):
    P = courbe(pts, 24)
    return lambda s: np.interp(s, P[:, 0], P[:, 1])


# ------------------------------------------------------------------ L'ANNEAU et son orbite
R_INT, R_EXT, W_ANNEAU = 0.222, 0.360, 0.072        # le doigt, le bord, la demi-épaisseur
# demi-profil de l'anneau : (rayon, demi-épaisseur) ; deux gradins, entre eux un sillon de feu (l'accrétion)
PROFIL_ANNEAU = [(0.222, 0.030), (0.231, 0.056), (0.246, 0.068), (0.276, 0.072), (0.282, 0.050), (0.303, 0.050), (0.309, 0.066), (0.336, 0.056), (0.353, 0.040), (0.360, 0.020)]
SILLON = (0.279, 0.306)                             # le sillon, en rayon
R_ORBITE, INCL, DIR_INCL = 0.470, 42.0, 38.0        # le second anneau : rayon, inclinaison, côté où il vient vers l'oeil (degrés depuis u+)
_i, _d = math.radians(INCL), math.radians(DIR_INCL)
AXE_ORBITE = Z([-math.sin(_i) * math.cos(_d), -math.sin(_i) * math.sin(_d), math.cos(_i)])     # (u, v, w)
LARGE_ORBITE, EPAIS_ORBITE = 0.0225, 0.0125          # demi-largeur (dans son plan), demi-épaisseur
R_PLANETE, A_PLANETE = 0.058, 128.0                 # la planète ; sa place au repos sur l'orbite (degrés)
GONFLE = 0.045                                      # l'anneau grossit vers le manche


def anneau_bord(a):
    """de combien le bord extérieur s'écarte vers le manche (a = angle depuis u+)"""
    d = np.angle(np.exp(1j * np.asarray(a, float)))
    return GONFLE * np.exp(-(d / 0.40) ** 2)


def repere_orbite():
    """(e1, e2, axe) : e1 = la direction du plan de l'orbite la plus proche de u+"""
    e1 = norme(Z([1.0, 0, 0]) - AXE_ORBITE * AXE_ORBITE[0])
    return e1, np.cross(AXE_ORBITE, e1), AXE_ORBITE


def sur_orbite(deg, r=None):
    e1, e2, _ = repere_orbite()
    a = np.radians(deg)
    return (R_ORBITE if r is None else r) * (np.cos(a)[..., None] * e1 + np.sin(a)[..., None] * e2)


# ------------------------------------------------------------------ LA LAME : une ligne médiane qui tourne, deux bords
TALON = Z([2.02, -0.075])                           # où la lame sort du collier
A0, A1 = 0.0, 118.0                                 # direction au talon, à la pointe (degrés)
L_LAME = 1.85
X_LAME = 0.040                                      # demi-épaisseur
_s = np.linspace(0, 1, 1601)
_a = np.radians(A0 + (A1 - A0) * _s ** 0.86)
_M = TALON + np.stack([np.concatenate([[0], np.cumsum(0.5 * (np.cos(_a[1:]) + np.cos(_a[:-1])))]), np.concatenate([[0], np.cumsum(0.5 * (np.sin(_a[1:]) + np.sin(_a[:-1])))])], 1) * L_LAME / 1600
LARGE = table([(0, 0.46), (0.10, 0.560), (0.22, 0.635), (0.34, 0.630), (0.48, 0.550), (0.62, 0.425), (0.76, 0.275), (0.88, 0.135), (0.96, 0.045), (1.0, 0.0)])
_FB = table([(0, 0.300), (0.45, 0.310), (0.62, 0.345), (0.78, 0.420), (0.88, 0.500), (1.0, 0.52)])      # part du biseau
_FD = table([(0, 0.085), (0.45, 0.095), (0.62, 0.140), (0.78, 0.270), (0.88, 0.420), (1.0, 0.46)])      # part de la bande d'acier du dos
ENCOCHE = (0.126, 0.125, 0.098, 0.80)               # l'échancrure du talon : place (s), demi-largeur, profondeur, exposant (branche d'étoile)
S_FENETRE = 0.845                                   # la fenêtre se ferme là


def mediane(s):
    s = np.asarray(s, float)
    p = np.stack([np.interp(s, _s, _M[:, k]) for k in (0, 1)], -1)
    a = np.interp(s, _s, _a)
    return p, np.stack([np.cos(a), np.sin(a)], -1)


def lame_bords(s):
    """(bord du tranchant, bord du dos, unité tranchant -> dos, largeur)"""
    p, t = mediane(s)
    e = np.stack([-t[..., 1], t[..., 0]], -1)       # vers le dos : le creux du croissant
    w = np.maximum(LARGE(s), 0.0)
    return p - e * (w / 2)[..., None], p + e * (w / 2)[..., None], e, w


def encoche(s):
    s0, a, h, p = ENCOCHE
    x = np.clip(np.abs(np.asarray(s, float) - s0) * L_LAME / a, 0, 1)
    return h * (1 - x ** p) ** (1 / p)


def lame_rangs(s):
    """les rangs en travers, du fil (q = 0) au dos (q = largeur) : distances q, demi-épaisseurs x ; et la fenêtre (centre c, demi-largeur g)"""
    s = np.asarray(s, float)
    w = np.maximum(LARGE(s), 0.0)
    n = encoche(s)
    kf = doux(w, 0.10, 0.24)
    X = X_LAME * np.clip(w / 0.25, 0, 1) ** 0.75
    b = np.maximum(_FB(s) * w, n + 0.055 * np.clip(w / 0.3, 0, 1))
    d = _FD(s) * w
    f = 0.0225 * kf
    g = np.maximum((w - d - b) / 2 - f, 0.0) * (1 - doux(s, S_FENETRE - 0.10, S_FENETRE)) + 0.004 * w      # (jamais nulle : pas de face aplatie)
    c = (w - d + b) / 2
    f = np.minimum(f, (w - d - b) / 2 - g)
    q = [n, n + 0.027 * np.clip(w / 0.3, 0, 1), c - g - f, c - g - 0.74 * f, c - g - 0.26 * f, c - g, c, c + g, c + g + 0.26 * f, c + g + 0.74 * f, c + g + f, w - np.minimum(0.45 * d, 0.030), w]
    cr, fo = X + 0.010 * kf, X - 0.006 * kf
    fin = doux(s, 0.40, 0.80)
    x = [np.minimum(0.0022, 0.4 * X), 0.30 * X, X, cr, cr, fo, fo, fo, cr, cr, X, X * 0.86, X * (0.50 - 0.42 * fin)]
    return np.stack(q, -1), np.stack(x, -1), c, g


def lame_point(s, q):
    T, _, e, _ = lame_bords(s)
    return T + e * np.asarray(q, float)[..., None]


# la galaxie : un disque bombé au plus large de la fenêtre ; il tourne sur place
S_DISQUE = 0.285
_q, _x, _c, _g = lame_rangs(Z([S_DISQUE]))
DISQUE = lame_point(Z([S_DISQUE]), _c)[0]            # (u, v)
R_DISQUE = float(_g[0]) * 0.985
X_DISQUE = X_LAME - 0.006                            # le fond de la fenêtre à cet endroit


# ------------------------------------------------------------------ LE MANCHE : un fuseau le long d'une ligne courbe
MANCHE = courbe([(0.50, -0.015), (0.72, -0.045), (1.00, -0.078), (1.35, -0.104), (1.70, -0.106), (1.93, -0.090)], 40)
_lm = longueur(MANCHE)
L_MANCHE = float(_lm[-1])
_S = np.linspace(0, 1, 401)
_P = np.stack([np.interp(_S * L_MANCHE, _lm, MANCHE[:, k]) for k in (0, 1)], 1)
_T = norme(np.gradient(_P, axis=0))
EXPO = 0.80                                         # section entre l'ellipse et le rectangle
CREUX = [(0.215, 0.040), (0.465, 0.044), (0.715, 0.042)]                        # trois creux de doigts : place, profondeur
_HAUT = table([(0, 0.128), (0.12, 0.146), (0.50, 0.166), (0.85, 0.172), (1.0, 0.165)])
_BAS = table([(0, 0.128), (0.15, 0.146), (0.40, 0.168), (0.62, 0.168), (0.85, 0.156), (1.0, 0.155)])
EPAIS = table([(0, 0.098), (0.15, 0.110), (0.45, 0.126), (0.75, 0.122), (1.0, 0.112)])


def haut(s):
    s = np.asarray(s, float)
    h = _HAUT(s)
    for c, p in CREUX:
        x = np.clip(np.abs(s - c) / 0.125, 0, 1)
        h = h - p * (0.5 + 0.5 * np.cos(math.pi * x)) ** 0.8
    return h


def axe_manche(s):
    s = np.asarray(s, float)
    p = np.stack([np.interp(s, _S, _P[:, k]) for k in (0, 1)], -1)
    t = norme(np.stack([np.interp(s, _S, _T[:, k]) for k in (0, 1)], -1))
    return p, t


def peau(s, th):
    """peau du manche, moitié tournée vers l'oeil : (x <= 0, u, v) ; th = 0 : dessus (creux des doigts), pi : dessous"""
    s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float))
    p, t = axe_manche(s)
    e = np.stack([-t[..., 1], t[..., 0]], -1)
    c = np.cos(th)
    b = np.sign(c) * np.abs(c) ** EXPO * np.where(c > 0, haut(s), _BAS(s))
    x = -np.abs(np.sin(th)) ** EXPO * EPAIS(s)
    q = p + e * b[..., None]
    return np.stack([x, q[..., 0], q[..., 1]], -1)


def angle_de(b):
    """hauteur relative (+1 dessus, -1 dessous) -> angle"""
    return np.arccos(np.sign(b) * np.minimum(np.abs(b), 0.999) ** (1 / EXPO))


def peau_normale(s, b):
    h = 1e-3
    th = angle_de(Z(b, float))
    n = norme(np.cross(peau(s, th + h) - peau(s, th - h), peau(s + h, th) - peau(s - h, th)))
    return peau(s, th), np.where(n[..., :1] < 0, n, -n)


# la constellation d'Andromède, couchée le long du manche : (s, hauteur -1..1, rayon). La chaîne principale va de l'anneau à la lame.
ETOILES = [(0.115, -0.30, 0.0330), (0.315, -0.10, 0.0225), (0.545, -0.32, 0.0360), (0.860, -0.18, 0.0320),       # Alphératz, delta, Mirach, Almach
           (0.335, -0.58, 0.0170), (0.590, 0.16, 0.0215), (0.655, 0.52, 0.0180)]                             # epsilon ; mu, nu (elles montrent la galaxie)
TRAITS = [(0, 1), (1, 2), (2, 3), (1, 4), (2, 5), (5, 6)]


# ------------------------------------------------------------------ LES VIROLES D'OR : (abscisse le long de l'axe, demi-hauteur, demi-épaisseur)
COL = [(0.318, 0.088, 0.046), (0.362, 0.096, 0.056), (0.405, 0.086, 0.070), (0.445, 0.096, 0.082), (0.470, 0.122, 0.098), (0.484, 0.146, 0.114), (0.502, 0.153, 0.120), (0.526, 0.153, 0.120),
       (0.540, 0.146, 0.114), (0.556, 0.128, 0.096)]
A_COLLIER = 3.0                                     # (degrés) l'axe du collier
COLLIER = [(1.872, 0.150, 0.096), (1.880, 0.178, 0.124), (1.890, 0.186, 0.131), (1.916, 0.186, 0.131), (1.926, 0.176, 0.121), (1.944, 0.182, 0.120), (1.958, 0.200, 0.118),
           (1.992, 0.232, 0.110), (2.034, 0.268, 0.102), (2.070, 0.290, 0.096), (2.086, 0.296, 0.094), (2.106, 0.296, 0.092), (2.118, 0.286, 0.082), (2.122, 0.262, 0.064)]
LANGUETTE = (2.095, 0.175, 0.125)                   # la pointe d'or couchée sur la lame : départ, longueur, demi-hauteur
