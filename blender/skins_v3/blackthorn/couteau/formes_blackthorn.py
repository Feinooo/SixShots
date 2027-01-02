# -*- coding: utf-8 -*-
"""
BLACKTHORN : LES FORMES (la seule source, lue par le modèle, la peinture, le contrôle, et le Sheriff assorti). Plan (y, z) du modèle : -y la pointe,
z+ le tranchant (repère de DESSIN, celui de la photo : tranchant en bas). Chaque point est une lecture de la photo redressée (relever.py), en studs.
Le modèle exporté fait ensuite un demi-tour autour de la ligne prise -> pointe (finale()), pour tenir le couteau comme dans la vidéo du user.
"""
import math
import numpy as np
Z = np.array
BOUT = (-2.30, -0.01578)                            # Marqueur_Bout du Classic
TRANCHANT_EN_HAUT = True                            # tenue de la vidéo du user (et du SWITCHBACK) ; False = comme sur la photo


# ---------------------------------------------------------------- outils de courbes (repris de formes_switchback.py)
def doux(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def spline(P, n=8):
    """spline cubique naturelle paramétrée par la corde ; n points par tronçon (le dernier compris)"""
    P = Z(P, float)
    t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T) ** 0.5)])
    m = len(P)
    h = np.diff(t)
    A, B = np.zeros((m, m)), np.zeros((m, 2))
    for i in range(1, m - 1):
        A[i, i - 1], A[i, i], A[i, i + 1] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        B[i] = 6 * ((P[i + 1] - P[i]) / h[i] - (P[i] - P[i - 1]) / h[i - 1])
    A[0, 0] = A[-1, -1] = 1
    M = np.linalg.solve(A, B)
    r = []
    for i in range(m - 1):
        for u in np.linspace(0, 1, n, endpoint=False):
            x = u * h[i]
            a, b = (h[i] - x) / h[i], x / h[i]
            r.append(a * P[i] + b * P[i + 1] + ((a ** 3 - a) * M[i] + (b ** 3 - b) * M[i + 1]) * h[i] ** 2 / 6)
    r.append(P[-1])
    return Z(r)


def fonction(P):
    """courbe z(y) passant par des points : interpolation cubique monotone, prolongée droit"""
    P = Z(sorted(map(tuple, P)), float)
    x, y = P.T
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.zeros(len(x))
    for i in range(1, len(x) - 1):
        m[i] = (d[i - 1] * h[i] + d[i] * h[i - 1]) / (h[i - 1] + h[i])
    m[0], m[-1] = 2 * d[0] - m[1] if len(x) > 2 else d[0], 2 * d[-1] - m[-2] if len(x) > 2 else d[-1]

    def f(q):
        q = np.asarray(q, float)
        i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1)
        t = (q - x[i]) / h[i]
        r = (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]
        r = np.where(q < x[0], y[0] + (q - x[0]) * m[0], r)
        return np.where(q > x[-1], y[-1] + (q - x[-1]) * m[-1], r)
    return f


def arc(c, r, a0, a1, n):
    return Z([(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)])


def aire(P):
    P = Z(P)
    return 0.5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))


def decaler(P, d):
    """contour fermé décalé de d vers le dehors (d : nombre ou un par point) ; rend (points, normales dehors)"""
    P = Z(P, float)
    a, b = P - np.roll(P, 1, 0), np.roll(P, -1, 0) - P
    a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-12
    b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-12
    s = 1 if aire(P) > 0 else -1
    na, nb = s * np.stack([a[:, 1], -a[:, 0]], 1), s * np.stack([b[:, 1], -b[:, 0]], 1)
    m = na + nb
    m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-12
    k = 1 / np.clip((m * na).sum(1), 0.5, 1)
    return P + m * (k * d)[:, None], m


def distance(P, L, ferme=True):
    """distance de chaque point de P à la ligne brisée L"""
    P, L = np.asarray(P, np.float32), Z(L, float)
    r = np.full(len(P), 9.0, np.float32)
    for a, b in zip(L if ferme else L[:-1], np.roll(L, -1, 0) if ferme else L[1:]):
        e = b - a
        t = np.clip(((P[:, 0] - a[0]) * e[0] + (P[:, 1] - a[1]) * e[1]) / (e @ e + 1e-15), 0, 1)
        r = np.minimum(r, np.hypot(P[:, 0] - a[0] - t * e[0], P[:, 1] - a[1] - t * e[1]))
    return r


def dedans(P, L):
    """chaque point de P est-il dans le contour fermé L ?"""
    P, r = np.atleast_2d(Z(P, float)), None
    r = np.zeros(len(P), bool)
    for a, b in zip(L, np.roll(Z(L, float), -1, 0)):
        k = (a[1] > P[:, 1]) != (b[1] > P[:, 1])
        if k.any():
            r ^= k & (P[:, 0] < (b[0] - a[0]) * (P[:, 1] - a[1]) / ((b[1] - a[1]) or 1e-12) + a[0])
    return r


# ================================================================ LA LAME (relevé)
X_LAME = 0.031                                      # demi-épaisseur
FIL = [(-2.3000, -0.0150), (-2.2840, 0.0070), (-2.2500, 0.0360), (-2.2150, 0.0610), (-2.1750, 0.0845), (-2.1200, 0.1095), (-2.0700, 0.1265), (-2.0000, 0.1440), (-1.9500, 0.1515), (-1.9000, 0.1560),
       (-1.8500, 0.1580), (-1.8000, 0.1580), (-1.7500, 0.1562), (-1.7000, 0.1522), (-1.6500, 0.1457), (-1.6000, 0.1375), (-1.5500, 0.1285), (-1.5000, 0.1202), (-1.4500, 0.1140), (-1.4000, 0.1092),
       (-1.3500, 0.1058), (-1.3000, 0.1036), (-1.2500, 0.1025), (-1.2000, 0.1023), (-1.1500, 0.1034), (-1.1000, 0.1057), (-1.0500, 0.1086), (-1.0000, 0.1118), (-0.9500, 0.1152), (-0.9300, 0.1185)]
CLIP = [(-2.3000, -0.0165), (-2.2500, -0.0150), (-2.2000, -0.0167), (-2.1500, -0.0205), (-2.1000, -0.0265), (-2.0500, -0.0340), (-2.0000, -0.0445), (-1.9500, -0.0590), (-1.9000, -0.0780), (-1.8500, -0.1005),
        (-1.8180, -0.1155)]                         # le contre-tranchant, de la pointe au pic
DOS_PIC = [(-1.8180, -0.1155), (-1.7700, -0.1083), (-1.7110, -0.1000), (-1.6920, -0.0985)]
MARCHE = [(-1.6920, -0.0985), (-1.6895, -0.1065), (-1.6810, -0.1120)]
DOS_AV = [(-1.6810, -0.1120), (-1.6300, -0.1085), (-1.5950, -0.1055)]              # du bord du contre-tranchant à la première dent
DOS_AR = [(-0.9100, -0.0985), (-0.8300, -0.0975), (-0.8170, -0.1065), (-0.7550, -0.1055)]
TALON_BAS = [(-0.9300, 0.1185), (-0.9312, 0.1260), (-0.9255, 0.1340), (-0.9000, 0.1385), (-0.8475, 0.1410), (-0.8340, 0.1390), (-0.7935, 0.1185), (-0.7525, 0.1020)]
# arêtes du dessus : le grand biseau (de la pointe au talon), le contre-tranchant, la plongée du talon
JOINT = (-2.1500, -0.0025)
BISEAU = [(-2.3000, -0.0158), (-2.2200, -0.0045), JOINT, (-2.1250, 0.0100), (-2.1000, 0.0215), (-2.0700, 0.0340), (-2.0450, 0.0420), (-2.0000, 0.0505), (-1.9500, 0.0580), (-1.9000, 0.0625), (-1.8500, 0.0648), (-1.8000, 0.0665),
          (-1.7750, 0.0662), (-1.7500, 0.0640), (-1.7000, 0.0568), (-1.6500, 0.0495), (-1.6000, 0.0425), (-1.5500, 0.0360), (-1.5000, 0.0298), (-1.4500, 0.0238), (-1.4000, 0.0195), (-1.3500, 0.0168), (-1.3000, 0.0153),
          (-1.2500, 0.0146), (-1.2000, 0.0143), (-1.1500, 0.0147), (-1.1000, 0.0165), (-1.0500, 0.0192), (-1.0000, 0.0222), (-0.9500, 0.0262), (-0.9190, 0.0340)]
CONTRE = [JOINT, (-2.1000, -0.0095), (-2.0500, -0.0175), (-2.0000, -0.0280), (-1.9500, -0.0405), (-1.9000, -0.0555), (-1.8500, -0.0725), (-1.8150, -0.0845)], \
         [(-1.8150, -0.0845), (-1.7650, -0.0805), (-1.7350, -0.0780), (-1.7120, -0.0815), (-1.6980, -0.0890), (-1.6920, -0.0985)]
PLONGEE = [(-0.9190, 0.0340), (-0.9165, 0.0500), (-0.9180, 0.0700), (-0.9225, 0.0950), (-0.9300, 0.1185)]
PLONGEE2 = [(-0.9190, 0.0340), (-0.9060, 0.0480), (-0.9050, 0.0700), (-0.9100, 0.0980), (-0.9255, 0.1340)]
# les dents : le pic de chacune (photo), le creux rond juste après, côté garde
PICS = [(-1.5800, -0.1075), (-1.5026, -0.1185), (-1.4200, -0.1185), (-1.3430, -0.1190), (-1.2670, -0.1200), (-1.1880, -0.1225), (-1.1090, -0.1200), (-1.0270, -0.1225), (-0.9500, -0.1200)]
FOND_DENT, L_CREUX = -0.0785, 0.0190
MEULE = [(-1.5950, -0.1055), (-1.5850, -0.0715), (-0.9250, -0.0705), (-0.9100, -0.0985)]   # la facette meulée où les dents sont taillées
GORGE = [(-1.5230, -0.0635), (-1.4700, -0.0618), (-1.2000, -0.0612), (-0.9500, -0.0608), (-0.7300, -0.0595)]      # ligne du milieu de la gorge
L_GORGE, P_GORGE = 0.0062, 0.0070                   # demi-largeur, profondeur (un V taillé)
GORGE_FIN = -0.7000                                 # (cachée dans la garde)
MARQUE, R_MARQUE = (-0.8300, 0.0330), 0.0530        # à la place du crâne de la photo : notre barillet


def dents():
    """le dos denté, de la pointe vers la garde : une dent qui monte, un creux rond derrière elle"""
    P = [DOS_AV[-1]]
    for i, (y, z) in enumerate(PICS):
        P += [(y, z), (y + 0.0030, FOND_DENT - 0.0085), (y + 0.0030 + L_CREUX * 0.42, FOND_DENT), (y + 0.0015 + L_CREUX * 0.86, FOND_DENT - 0.0085)]
        if i < len(PICS) - 1:
            P += [(y + L_CREUX + 0.0020, -0.1095), (y + L_CREUX + 0.0150, -0.1010)]
        else:
            P += [(y + L_CREUX + 0.0020, -0.1060)]
    return Z(P + [DOS_AR[0]])


def contour_lame():
    """contour fermé, tranchant d'abord (pointe -> talon), puis talon, bout caché, dos (garde -> pointe). Rend (points, zone par point) ;
    zone : 0 fil, 1 talon, 2 bout caché dans la garde, 3 dos plein, 4 contre-tranchant, 5 dents"""
    P, Q = [], []

    def ajoute(c, z):
        for p in c[:-1]:
            P.append(tuple(p)); Q.append(z)
    f = fonction(FIL)
    y = np.concatenate([np.linspace(FIL[0][0], -2.0, 13)[:-1], np.linspace(-2.0, FIL[-1][0], 20)])
    y[1] = -2.2860
    ajoute(np.stack([y, f(y)], 1), 0)
    ajoute(Z(TALON_BAS), 1)
    ajoute(Z([TALON_BAS[-1], (-0.6800, 0.0800), (-0.6800, -0.1000), DOS_AR[-1]]), 2)
    ajoute(Z(DOS_AR)[::-1], 3)
    ajoute(dents()[::-1], 5)
    ajoute(Z(DOS_AV)[::-1], 3)
    ajoute(Z(MARCHE)[::-1], 3)
    g = fonction(DOS_PIC)
    y = np.linspace(DOS_PIC[-1][0], DOS_PIC[0][0], 5)
    ajoute(np.stack([y, g(y)], 1), 4)
    g = fonction(CLIP)
    y = np.concatenate([np.linspace(CLIP[-1][0], -2.1, 9)[:-1], np.linspace(-2.1, CLIP[0][0], 6)])
    ajoute(np.stack([y, g(y)], 1), 4)
    return Z(P), Z(Q)


_cl, _dp = fonction(CLIP), fonction(DOS_PIC)
haut_clip = lambda y: np.where(np.asarray(y) < CLIP[-1][0], _cl(y), _dp(y))
_c1, _c2 = fonction(CONTRE[0]), fonction(CONTRE[1])
arete_contre = lambda y: np.where(np.asarray(y) < CONTRE[0][-1][0], _c1(y), _c2(y))
arete_biseau, fil = fonction(BISEAU), fonction(FIL)
gorge = fonction(GORGE)


def epaisseur(y):
    """demi-épaisseur du plat : elle s'affine vers la pointe"""
    return X_LAME - 0.020 * np.clip((-1.75 - np.asarray(y, float)) / 0.55, 0, 1) ** 1.3


# ================================================================ LA GARDE
GARDE = [(-0.7675, -0.1985), (-0.7365, -0.2040), (-0.6975, -0.1475), (-0.6800, -0.1395), (-0.6660, -0.1295), (-0.6605, -0.1200), (-0.6500, -0.0900), (-0.6420, 0.0000), (-0.6380, 0.1000), (-0.6410, 0.1810),
         (-0.6375, 0.1950), (-0.6275, 0.2200), (-0.6220, 0.2450), (-0.6192, 0.2720), (-0.6195, 0.2995), (-0.6400, 0.2985), (-0.6665, 0.2940), (-0.6650, 0.2760), (-0.6975, 0.2280), (-0.7200, 0.2040),
         (-0.7385, 0.1850), (-0.7415, 0.1550), (-0.7460, 0.1040), (-0.7475, 0.0500), (-0.7470, -0.0500), (-0.7520, -0.1020), (-0.7610, -0.1350), (-0.7675, -0.1600), (-0.7690, -0.1850)]
X_GARDE, CH_GARDE = 0.062, 0.0115                   # demi-épaisseur : plane (une face gauche, découpée en triangles, montrait ses diagonales)


def x_garde(z):
    return X_GARDE + 0 * np.asarray(z, float)


# ================================================================ LE MANCHE
HAUT_M = [(-0.6700, -0.1130), (-0.6510, -0.1110), (-0.6250, -0.1060), (-0.5735, -0.0955), (-0.5560, -0.0950), (-0.5000, -0.0990), (-0.4176, -0.1025), (-0.3320, -0.1015), (-0.2500, -0.1028), (-0.1790, -0.1058),
          (-0.1030, -0.1090), (-0.0410, -0.1105), (0.0206, -0.1100), (0.1000, -0.1050), (0.1500, -0.1000), (0.2000, -0.0935), (0.2500, -0.0865), (0.2985, -0.0810), (0.3300, -0.0790)]
BAS_M = [(-0.6700, 0.2000), (-0.6435, 0.1820), (-0.6290, 0.1676), (-0.6060, 0.1480), (-0.5735, 0.1200), (-0.5470, 0.1000), (-0.5040, 0.0880), (-0.4735, 0.0865), (-0.4200, 0.0965), (-0.3820, 0.1115), (-0.3440, 0.1270),
         (-0.3120, 0.1378), (-0.2790, 0.1440), (-0.2440, 0.1468), (-0.1910, 0.1465), (-0.1500, 0.1436), (-0.0970, 0.1395), (-0.0440, 0.1355), (0.0000, 0.1315), (0.0500, 0.1240), (0.1000, 0.1160),
         (0.1500, 0.1080), (0.2000, 0.1018), (0.2400, 0.0985), (0.2700, 0.0985), (0.3000, 0.1005), (0.3300, 0.1030)]
NEZ = [(-0.6600, -0.1130), (-0.6690, -0.0700), (-0.6805, -0.0300), (-0.6885, 0.0050), (-0.6900, 0.0400), (-0.6800, 0.0750), (-0.6650, 0.1100), (-0.6500, 0.1500), (-0.6430, 0.1850)]     # bord avant des plaquettes, sur la garde
LISERE_H, LISERE_B = 0.0035, 0.0110                 # la soie d'acier dépasse du micarta (haut, bas)
X_SOIE, X_IN = 0.021, 0.013
haut_m, bas_m = fonction(HAUT_M), fonction(BAS_M)
_nez = fonction([(z, y) for y, z in NEZ])
Y_FIN = 0.3180
BOULONS, R_BOULON = ((-0.3147, 0.0000), (0.1040, -0.0040)), 0.0305
epais_m = fonction([(-0.72, 0.082), (-0.60, 0.083), (-0.46, 0.072), (-0.30, 0.083), (-0.18, 0.088), (0.00, 0.084), (0.15, 0.076), (0.32, 0.072)])      # demi-épaisseur du manche


def micarta_bords(y):
    return haut_m(y) + LISERE_H, bas_m(y) - LISERE_B


def micarta_plan(u, v):
    """(u : 0 le nez, 1 le pommeau ; v : 0 le dos, 1 le ventre) -> (y, z), et la distance au nez"""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    y = np.full(v.shape, -0.66)
    for _ in range(12):
        a, b = micarta_bords(y)
        y = 0.5 * y + 0.5 * _nez(a + v * (b - a))
    n = y
    y = n + (Y_FIN - n) * u
    a, b = micarta_bords(y)
    return y, a + v * (b - a), y - n


POUCE = [(-0.5560, -0.0440), (-0.5090, -0.0670), (-0.4500, -0.0735), (-0.3970, -0.0600), (-0.3640, -0.0390)]     # bord haut du creux de l'index
_p = fonction(POUCE)


def creux_index(y, z, net=1.0):
    """le creux de l'index, 0 à 1 : bord franc devant et en haut, fondu vers l'arrière ; net : largeur du bord"""
    y, z = np.asarray(y, float), np.asarray(z, float)
    dev = doux(y + 0.5600 - 0.10 * np.clip(z, -0.05, 0.10) * -1, 0.000, 0.016 * net)
    ht = doux(z - _p(np.clip(y, -0.5560, -0.3640)), -0.004 * net, 0.016 * net)
    return dev * ht * (1 - doux(y, -0.455, -0.335))


PROF_INDEX = 0.0150


def micarta_hauteur(y, z, v, d, net=1.0):
    """demi-épaisseur de la plaquette en un point : section ovale, nez rond sur la garde, creux de l'index"""
    s = np.clip(np.abs(2 * np.asarray(v, float) - 1), 0, 1)
    E = (1 - s ** 2.7) ** 0.52
    q = np.clip(np.asarray(d, float) / 0.045, 0, 1)
    nez = 0.62 + 0.38 * np.sqrt(np.clip(1 - (1 - q) ** 2, 0, 1))
    return X_IN + (epais_m(y) * nez - X_IN) * E - PROF_INDEX * creux_index(y, z, net) * np.clip(E * 1.3, 0, 1)


# ================================================================ LE POMMEAU
POMMEAU = [(0.2985, -0.0890), (0.3050, -0.0915), (0.3500, -0.0905), (0.3930, -0.0900), (0.4150, -0.0955), (0.4350, -0.0895), (0.4475, -0.0825), (0.4555, -0.0680), (0.4610, -0.0400), (0.4650, 0.0000), (0.4700, 0.0500), (0.4740, 0.1000),
           (0.4770, 0.1400), (0.4765, 0.1700), (0.4690, 0.1910), (0.4515, 0.2030), (0.4325, 0.2095), (0.4160, 0.2105), (0.3985, 0.2035), (0.3880, 0.1950), (0.3810, 0.1820), (0.3720, 0.1600), (0.3600, 0.1400),
           (0.3425, 0.1290), (0.3150, 0.1180), (0.3040, 0.1110), (0.2980, 0.1000), (0.2970, 0.0000)]
POMMEAU = [tuple(p) for p in np.concatenate([Z(POMMEAU[:3]), spline(POMMEAU[3:26], 2), Z(POMMEAU[26:])])]      # le bec : deux fois plus de points, sur la même courbe
X_POMMEAU = 0.083
TETON = dict(z=0.0350, y0=0.455, ecrou=(0.4800, 0.0330), filet=(0.5040, 0.0215))      # axe le long de y : l'écrou (fin, rayon), le bout fileté


def x_pommeau(y, z):
    return X_POMMEAU + 0 * np.asarray(z, float)


# ================================================================ NOTRE MARQUE : un barillet vu de face, rond, à six trous
def marque(n=90):
    """(contour du barillet à six cannelures, six trous, trou de l'axe) pour un rayon de 1, centre (0, 0)"""
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    k = np.cos(3 * a) ** 2                           # 1 devant un trou, 0 entre deux
    r = 1 - 0.13 * (1 - doux(k, 0.0, 0.16))
    return np.stack([r * np.cos(a), r * np.sin(a)], 1), [(0.60 * math.cos(i * math.pi / 3), 0.60 * math.sin(i * math.pi / 3), 0.215) for i in range(6)], (0, 0, 0.13)


def marque_encre(p, q, aa):
    """l'encre de la marque (0 à 1) au point (p, q) (rayon 1) ; aa : demi-largeur du bord adouci. Gravé : l'anneau et le corps ; en réserve : les trous."""
    r, a = np.hypot(p, q), np.arctan2(q, p)
    R = 1 - 0.13 * (1 - doux(np.cos(3 * a) ** 2, 0.0, 0.16))
    t = 1 - doux(r - R, -aa, aa)
    for i in range(6):
        t = t * doux(np.hypot(p - 0.60 * math.cos(i * math.pi / 3), q - 0.60 * math.sin(i * math.pi / 3)) - 0.215, -aa, aa)
    return t * doux(r - 0.13, -aa, aa)


# ================================================================ LE DEMI-TOUR : le couteau est exporté TRANCHANT EN HAUT, comme dans la vidéo du user
_d = Z(BOUT) / math.hypot(*BOUT)


def finale(P):
    """(x, y, z) dessin -> modèle exporté ; accepte aussi des points du plan (y, z)"""
    P = np.atleast_2d(Z(P, float))
    if not TRANCHANT_EN_HAUT:
        return P.copy()
    q = P[:, -2:]
    r = 2 * (q @ _d)[:, None] * _d - q
    return r if P.shape[1] == 2 else np.column_stack([-P[:, 0], r])
