# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH (id « BigCatch ») : LES FORMES. numpy seul, cotes en MILLIMÈTRES, aucun fichier écrit.
Seule source des contours : le modèle (build_sheriff_bigcatch.py) et la peinture (peindre_sheriff_bigcatch.py) lisent les mêmes fonctions.

Repère : X+ = flanc GAUCHE vu en jeu, -Y = la bouche du canon, Z = haut. 1 stud du couteau = 114,3 mm ici (1 m = 8,75 studs).
Le poisson est UNE SEULE PEAU, du museau à la queue : deux lignes (le dos D, le ventre V) marchent ensemble, une station t = une section.
  t de 0 (museau) à 1 (bord de la queue) ; en travers, b de +1 (ventre) à -1 (dos), comme sur le couteau.
Trois morceaux s'y découpent : Corps_Poisson, Corps_Carcasse, Corps_Crosse ; une ligature de fil d'or cache chaque jointure.
"""
import os, sys, math
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
COUTEAU = os.path.normpath(os.path.join(ICI, "..", "..", "..", "couteaux", "bigcatch"))
if COUTEAU not in sys.path:
    sys.path.insert(0, COUTEAU)
import formes_bigcatch as Kn                        # les formes du couteau
from formes_bigcatch import courbe, doux, longueur, le_long
STUD = 1000 / 8.75                                  # mm par stud

# ------------------------------------------------------------------ REPÈRES
ZB, ZC = 60.0, 46.5                                 # axe du canon ; axe du barillet
CY0, CY1 = -42.5, 5.5                               # faces avant et arrière du barillet
OFF_CH, R_CH = 13.5, 4.7
VISEE = (0.0, 28.5, 94.2)
PRISE, HAUT = (0.0, 28.0, -14.0), (0.0, 28.0, 106.0)
BOUT = (0.0, -235.0, ZB)
CENTRE = (0.0, -18.5, ZC)
AXE_CHIEN = (0.0, 21.0, 41.0)
AXE_DETENTE = (0.0, -7.5, 11.5)
AXE_GRUE = (8.5, -45.5, 15.0)
AXE_MACHOIRE = (0.0, -172.0, 50.0)
R_FEN = 22.9                                        # fenêtre du barillet
Y_FEN = (CY0 - 0.9, CY1 + 2.3)

# ------------------------------------------------------------------ LA PEAU : stations (dos y z, ventre y z, demi-largeur, carré)
#   carré : 1 = ellipse, plus petit = flancs plus plats
STATIONS = [
    ((-202.0, 71.4), (-202.0, 48.6), 10.6, 0.92),
    ((-195.0, 73.0), (-195.0, 46.9), 11.4, 0.90),
    ((-185.0, 76.6), (-185.0, 43.6), 12.8, 0.88),
    ((-173.0, 79.6), (-173.0, 40.4), 14.0, 0.88),      # 3 : le coin de la gueule
    ((-160.0, 81.4), (-160.0, 37.9), 15.0, 0.88),
    ((-147.0, 82.2), (-147.0, 36.6), 15.5, 0.88),
    ((-133.0, 82.0), (-133.0, 36.9), 15.5, 0.88),
    ((-117.0, 81.0), (-117.0, 39.6), 14.8, 0.88),
    ((-100.0, 79.6), (-100.0, 44.2), 13.4, 0.88),
    ((-84.0, 78.4), (-84.0, 48.6), 11.9, 0.88),
    ((-70.0, 77.8), (-71.0, 50.8), 11.1, 0.86),
    ((-59.5, 78.0), (-61.5, 48.6), 11.1, 0.84),        # 11 : ligature d'or
    ((-53.5, 78.5), (-56.8, 40.0), 11.7, 0.79),
    ((-49.0, 79.0), (-55.0, 27.0), 12.4, 0.73),
    ((-43.5, 79.4), (-51.6, 15.0), 12.8, 0.70),
    ((-34.0, 80.2), (-41.5, 7.4), 13.0, 0.69),
    ((-20.0, 81.3), (-24.0, 5.2), 13.1, 0.69),
    ((-6.0, 82.3), (-8.0, 4.4), 13.3, 0.69),
    ((5.0, 82.6), (0.5, 3.4), 13.8, 0.71),
    ((14.0, 80.6), (5.5, 2.0), 14.6, 0.74),
    ((22.5, 75.4), (8.8, 0.2), 15.2, 0.76),
    ((30.0, 67.6), (11.0, -2.0), 15.3, 0.78),
    ((36.0, 58.0), (12.8, -4.6), 15.0, 0.79),
    ((40.4, 47.0), (14.3, -7.6), 14.4, 0.80),
    ((43.4, 35.0), (15.7, -11.0), 13.7, 0.81),
    ((45.4, 23.0), (17.3, -15.0), 13.1, 0.82),
    ((47.0, 11.0), (19.2, -20.0), 12.7, 0.83),         # 26 : ligature d'or
    ((49.0, -2.0), (21.5, -26.5), 12.5, 0.84),
    ((51.8, -16.0), (24.6, -34.5), 12.3, 0.85),
    ((55.2, -31.0), (29.0, -44.0), 11.9, 0.86),
    ((58.9, -45.0), (34.2, -54.0), 11.0, 0.87),
    ((62.2, -57.0), (38.6, -64.0), 9.8, 0.88),          # 31 : la virole, l'endroit le plus mince
    ((66.0, -68.4), (41.2, -75.0), 8.6, 0.89),
    ((70.6, -79.0), (41.8, -87.0), 7.5, 0.90),         # 33 : la queue s'ouvre
    ((76.0, -87.8), (40.8, -98.6), 6.6, 0.90),
    ((81.8, -94.6), (39.2, -108.4), 5.8, 0.90),
    ((87.0, -99.8), (38.0, -116.0), 5.1, 0.90),
    ((89.8, -103.8), (38.2, -121.0), 4.4, 0.90),
    ((88.2, -107.4), (42.2, -123.4), 3.8, 0.90),
]
NST = len(STATIONS) - 1
I_MORD, I_LIG1, I_LIG2, I_QUEUE = 3, 11, 26, 32
SOUS = 12                                            # sous-pas entre deux stations
_D = courbe([s[0] for s in STATIONS], SOUS)
_V = courbe([s[1] for s in STATIONS], SOUS)
_u = np.linspace(0, NST, NST * SOUS + 1)
_W = np.interp(_u, *courbe([(i, s[2]) for i, s in enumerate(STATIONS)], SOUS).T)
_X = np.interp(_u, *courbe([(i, s[3]) for i, s in enumerate(STATIONS)], SOUS).T)
FOURCHE = 7.5                                        # creux du bord de la queue


def dv(t):
    """t en stations (0..NST) -> (dos (..,2), ventre (..,2), demi-largeur, carré)"""
    t = np.asarray(t, float)
    f = lambda A: np.stack([np.interp(t, _u, A[:, k]) for k in (0, 1)], -1)
    return f(_D), f(_V), np.interp(t, _u, _W), np.interp(t, _u, _X)


def b_de(th, ex):
    c = np.cos(th)
    return np.sign(c) * np.abs(c) ** ex


def th_de(b, ex):
    """angle (0 = ventre, pi = dos) d'un b donné"""
    b = np.clip(b, -1, 1)
    return np.arccos(np.sign(b) * np.abs(b) ** (1 / np.asarray(ex, float)))


def peau(t, th, dehors=0.0):
    """point (x>=0, y, z) de la peau ; dehors = gonflement le long de la normale approchée (mm)"""
    t, th = np.broadcast_arrays(np.asarray(t, float), np.asarray(th, float))
    d, v, w, ex = dv(t)
    b = b_de(th, ex)
    x = np.abs(np.sin(th)) ** ex * w
    m, h = (d + v) / 2, (v - d) / 2                  # h : du milieu vers le ventre
    p = m + h * b[..., None]
    k = doux(t, I_QUEUE + 0.6, NST)                   # la queue est fourchue
    e = h / np.linalg.norm(h, axis=-1, keepdims=True)
    av = np.stack([-e[..., 1], e[..., 0]], -1)        # le long du corps, vers la queue
    av = np.where((av[..., :1] * 0.4 - av[..., 1:] * 0.9) < 0, -av, av)
    p = p - av * (FOURCHE * k * (1 - b ** 2) ** 1.2)[..., None]
    if np.ndim(dehors) or dehors:
        L = np.linalg.norm(h, axis=-1)
        nx, nb = np.abs(np.sin(th)) ** (2 - ex) / w, np.sign(np.cos(th)) * np.abs(np.cos(th)) ** (2 - ex) / L
        n = np.hypot(nx, nb)
        x = x + dehors * nx / n
        p = p + e * (dehors * nb / n)[..., None]
    return np.stack([x, p[..., 0], p[..., 1]], -1)


# ------------------------------------------------------------------ LA GUEULE (vue de côté) : la ligne des lèvres
COIN = (-174.0, 57.6)
_lh = courbe([(-206.0, 64.8), (-200.0, 64.2), (-192.0, 62.0), (-184.0, 59.6), (-178.0, 58.0), COIN], 10)
_lb = courbe([(-206.0, 52.2), (-198.0, 53.2), (-191.0, 54.8), (-184.0, 56.2), (-178.0, 57.2), COIN], 10)
z_haut = lambda y: np.interp(y, _lh[:, 0], _lh[:, 1])
z_bas = lambda y: np.interp(y, _lb[:, 0], _lb[:, 1])

# ------------------------------------------------------------------ ANNEAU-PONTET
ANNEAU = (-17.5, -7.5)                               # centre (y, z)
AN_INT, AN_EXT, AN_X = 17.6, 24.0, 5.2

# ------------------------------------------------------------------ PLACE SUR LA PEAU
_corps = _u <= 10.0
t_de_y = lambda y: np.interp(y, _D[_corps, 0], _u[_corps])      # pour le corps seulement : dos et ventre à la même abscisse


def b_de_z(t, z):
    d, v, _, _ = dv(t)
    return ((d + v)[..., 1] / 2 - z) / ((d - v)[..., 1] / 2)


def sur_peau(t, b, cote=1.0, dehors=0.0):
    """(point, normale dehors) sur le flanc (cote = +1 gauche, -1 droite)"""
    f = lambda t_, b_: peau(t_, th_de(b_, dv(t_)[3]), dehors)
    p = f(t, b)
    n = np.cross(f(t + 0.03, b) - f(t - 0.03, b), f(t, min(b + 0.03, 0.999)) - f(t, max(b - 0.03, -0.999)))
    n /= np.linalg.norm(n)
    d, v, _, _ = dv(t)
    m = np.array([0, *((d + v) / 2)])
    if n @ (p - m) < 0:
        n = -n
    return p * (cote, 1, 1), n * (cote, 1, 1)


T_OUIE = 4.20                                        # le bord de l'ouïe, courbé comme sur le couteau
arc_ouie = lambda b: -0.70 * np.abs(np.asarray(b, float) + 0.05) ** 2.2


def relief(t, b):
    """la tête n'est pas lisse : l'ouïe est une plaque en relief, une arcade surplombe l'oeil (l'air têtu)"""
    dt = t - T_OUIE - arc_ouie(b)
    o = 1.45 * doux(dt, -0.75, -0.05) * (dt <= 0.004) * (1 - doux(np.abs(b), 0.84, 0.985))
    a = 1.15 * np.exp(-((b + 0.66 - 0.05 * (t - 2.6)) / 0.15) ** 2) * doux(t, 1.3, 2.2) * (1 - doux(t, 3.3, 4.0))
    return o + a


# ------------------------------------------------------------------ L'OEIL
OEIL_YZ, R_VU, R_BILLE = (-178.5, 67.0), 5.5, 6.5    # place, rayon visible, rayon de la bille
P_OEIL = math.sqrt(R_BILLE ** 2 - R_VU ** 2)


def oeil(cote=1.0):
    """(centre de la bille, axe du regard, vers l'arrière, vers le haut, centre du cerclage)"""
    t = float(t_de_y(OEIL_YZ[0]))
    p, n = sur_peau(t, float(b_de_z(t, OEIL_YZ[1])), 1.0)
    n = n * 0.55 + np.array((0.60, -0.04, 0.06))
    n /= np.linalg.norm(n)
    c = p + n * 0.75
    a = np.array((0, 1.0, 0)) - n * n[1]
    a /= np.linalg.norm(a)
    h = np.cross(n, a) if np.cross(n, a)[2] > 0 else np.cross(a, n)
    s = np.array((cote, 1, 1))
    return (c - n * P_OEIL) * s, n * s, a * s, h * s, c * s


# ------------------------------------------------------------------ NAGEOIRES : des éventails (ceux du couteau), dans un plan local (mm)
EV = Kn.Eventail
ep_nag = lambda u, v: 1.95 + (1.0 - 1.95) * v ** 0.7
# la pectorale : a = vers l'arrière depuis la charnière, h = le long de la charnière
PECTORALE = EV([(0.0, 8.5), (-0.8, 2.8), (-0.8, -2.8), (0.0, -8.5)],
               [(12.0, 15.2), (25.0, 15.6), (36.0, 11.0), (31.6, 4.4), (28.8, -2.0), (26.0, -8.6), (19.0, -14.2), (9.0, -14.8)],
               np.array((0.50, 0.03)), ep_nag, 14, 5, (2,))
FUITE_NAG = 23.0                                     # à 0 degré elle fuit déjà un peu du flanc : à 20, le joueur la voit de face et non par la tranche


def nageoire(cote=1.0):
    """(charnière, axe H, arrière A, dehors N) du flanc gauche ou droit"""
    t = float(t_de_y(-87.0))
    p, n = sur_peau(t, float(b_de_z(t, 57.0)), 1.0)
    H = np.array((-0.08, -0.36, 0.93))                # la charnière penche : la nageoire pointe vers l'arrière et un peu vers le haut, face au joueur
    H /= np.linalg.norm(H)
    A = np.array((0.0, 1.0, 0.0))
    A = A - H * (A @ H)
    A /= np.linalg.norm(A)
    N = np.cross(A, H)
    N = N if N[0] > 0 else -N
    f = math.radians(FUITE_NAG)
    A, N = A * math.cos(f) + N * math.sin(f), N * math.cos(f) - A * math.sin(f)
    s = np.array((cote, 1, 1))
    return (p - n * 0.3) * s, H * s, A * s, N * s


# le guidon : une petite dorsale couchée vers l'arrière (y, z), son sommet à la hauteur de visée
GUIDON = EV([(-186.5, 80.6), (-178.0, 82.8), (-168.5, 83.2)],
            [(-182.0, 86.6), (-177.0, 91.5), (-171.6, 93.35), (-169.3, 92.0), (-168.4, 87.6)],
            np.array((0.05, 0.45)), lambda u, v: 1.9 + (1.35 - 1.9) * v, 10, 4, (2,))


def contour_cote():
    """(nom, polygone y z, trous) : silhouette de côté, pour juger le profil en noir plein"""
    t = np.linspace(0, NST, 400)
    d, v, _, _ = dv(t)
    bord = peau(NST, np.linspace(0, math.pi, 30))[:, 1:]
    P = [("peau", np.concatenate([d, bord[::-1], v[::-1]]))]
    a = np.linspace(0, 2 * math.pi, 60)
    P.append(("canon", np.array([(-235, 50.6), (-235, 69.4), (-229, 69.4), (-228.5, 68.5), (-170, 68.5), (-170, 51.5), (-228.5, 51.5), (-229, 50.6)])))
    P.append(("anneau", np.stack([ANNEAU[0] + AN_EXT * np.cos(a), ANNEAU[1] + AN_EXT * np.sin(a)], 1)))
    return P
