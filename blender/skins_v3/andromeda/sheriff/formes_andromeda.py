# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA v3 (id « Andromeda ») : LES COTES. numpy seul. Le modèle et la peinture lisent les mêmes nombres.
Millimètres ; +X = flanc GAUCHE (côté joueur), -Y = avant, +Z = haut.
Les contours du karambit (lame, manche, anneau) sont relevés sur la référence, en pixels ; LAME et POIGNEE les posent sur le revolver :
  la griffe = la lame, tournée (tranchant creux vers le canon) ; la crosse et son anneau = le manche, vu de l'autre côté.
"""
import importlib.util
import math
import os
import sys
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


def longueur(P):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def repartir(P, n, serre=None):
    """n points à abscisse régulière (ou serre(f)) le long de P"""
    s = longueur(P)
    f = np.linspace(0, 1, n)
    f = f if serre is None else serre(f)
    return np.stack([np.interp(f * s[-1], s, P[:, k]) for k in range(P.shape[1])], 1)


# ------------------------------------------------------------------ REPÈRES DU JEU (mm)
PRISE, HAUT, BOUT = (0, 28, -14), (0, 28, 106), (0, -235.5, 60)
CENTRE, VISEE = (0, -18.5, 46.5), (0, 28.5, 90.0)
AXE_CHIEN, AXE_DETENTE, AXE_GRUE = (0, 21, 41), (0, -7.5, 11.5), (9.0, -45.7, 14.0)
COURSE_CHIEN, COURSE_DETENTE, COURSE_GRIFFE = 24.0, 26.0, 100.0

# ------------------------------------------------------------------ LE KARAMBIT : les contours du couteau, LUS dans son dossier (jamais recopiés)
ICI = os.path.dirname(os.path.abspath(__file__))
COUTEAU = os.path.normpath(os.path.join(ICI, "..", "couteau"))


def du_couteau(nom):
    """un module du couteau, chargé sous un autre nom (les deux dossiers ont un formes_andromeda.py)"""
    k = "couteau_" + nom
    if k not in sys.modules:
        sp = importlib.util.spec_from_file_location(k, os.path.join(COUTEAU, nom + ".py"))
        m = importlib.util.module_from_spec(sp)
        av = sys.modules.pop("formes_andromeda", None) if nom != "formes_andromeda" else None
        if nom != "formes_andromeda":
            sys.modules["formes_andromeda"] = du_couteau("formes_andromeda")
        sys.path.insert(0, COUTEAU)
        sys.modules[k] = m
        try:
            sp.loader.exec_module(m)
        finally:
            sys.path.remove(COUTEAU)
            if nom != "formes_andromeda":
                sys.modules.pop("formes_andromeda", None)
                if av is not None:
                    sys.modules["formes_andromeda"] = av
    return sys.modules[k]


Kn = du_couteau("formes_andromeda")
_O, _a = Z_([338.9, 1681.2]), math.radians(69.0)     # le centre du trou et l'axe du manche sur la référence (relever.py du couteau)
_AU, _AV = Z_([math.cos(_a), -math.sin(_a)]), Z_([math.sin(_a), math.cos(_a)])


def px_uv(P):
    """pixels -> (u, v) du couteau, en studs"""
    P = Z_(P, float) - _O
    return np.stack([P @ _AU, P @ _AV], -1) * Kn.ECHELLE / 1000


def uv_px(Q):
    Q = Z_(Q, float) * 1000 / Kn.ECHELLE
    return _O + Q[..., :1] * _AU + Q[..., 1:] * _AV


LANGUETTE_PX = tuple(uv_px(Kn.POINT))                # la languette ronde au point rouge
ANNEAU_PX, R_TROU_PX, R_ANNEAU_PX = (338, 1680), (148.0, 138.0), 205.0
# le manche, de la première prise de doigt à l'anneau, puis le long de l'anneau, le talon, les gros crans, le dos, la bosse, les stries fines
BOSSE_PX = (283, 861)
PRISES_PX = [(636, 853), (611, 860), (593, 871), (574, 888), (561, 905), (552, 923), (545, 944), (541, 966), (541, 1005), (547, 1027), (555, 1046), (553, 1054), (547, 1062), (520, 1076), (499, 1096), (489, 1112), (481, 1128), (472, 1157), (467, 1184), (467, 1211),
             (473, 1245), (485, 1271), (482, 1283), (477, 1291), (460, 1301), (441, 1320), (429, 1340), (417, 1379), (417, 1400), (418, 1422), (427, 1446), (438, 1469), (437, 1480), (431, 1491), (420, 1501)]
CRANS_PX = [(131, 1603), (114, 1617), (97, 1613), (81, 1602), (76, 1590), (84, 1524), (102, 1518), (108, 1510), (102, 1501), (88, 1493), (91, 1472), (114, 1462), (117, 1456), (113, 1451), (96, 1440), (99, 1420), (118, 1414), (125, 1405), (122, 1397), (106, 1386), (110, 1366), (129, 1362), (135, 1352),
            (131, 1344), (118, 1335), (121, 1315), (141, 1311), (147, 1300), (143, 1289), (131, 1280), (138, 1256)]
DOS_MANCHE_PX = [(163, 1164), (190, 1080), (211, 1024), (232, 969), (252, 923), (272, 882), (283, 861)]


# ------------------------------------------------------------------ LA GRIFFE : la lame du couteau, tranchant creux vers le canon
AXE_GRIFFE = (0.0, -82.0, 19.0)                     # au centre de la languette, sous le point rouge
S_LAME, A_LAME = 0.0955, 22.5                       # mm par pixel ; de combien la pointe remonte (degrés)


def LAME(P):
    """pixels -> (y, z) mm : demi-tour, puis la pointe remonte de A_LAME, autour de la languette"""
    P = Z_(P, float)
    f, h = (P[..., 0] - LANGUETTE_PX[0]) * S_LAME, (P[..., 1] - LANGUETTE_PX[1]) * S_LAME
    a = math.radians(A_LAME)
    return np.stack([AXE_GRIFFE[1] - (f * math.cos(a) - h * math.sin(a)), AXE_GRIFFE[2] + f * math.sin(a) + h * math.cos(a)], -1)


def LAME_INV(P):
    """(y, z) mm -> pixels du karambit : la griffe porte exactement la peinture de la lame"""
    P = Z_(P, float)
    a = math.radians(A_LAME)
    d, e = AXE_GRIFFE[1] - P[..., 0], P[..., 1] - AXE_GRIFFE[2]
    f, h = d * math.cos(a) + e * math.sin(a), -d * math.sin(a) + e * math.cos(a)
    return np.stack([f / S_LAME + LANGUETTE_PX[0], h / S_LAME + LANGUETTE_PX[1]], -1)


K_EPAIS = 3.3 / Kn.X_LAME                           # studs du couteau -> mm : la griffe est un peu plus épaisse, à cette échelle, que la lame
S_TALON = -0.022                                    # la soie, cachée entre les joues


def griffe(S):
    """-> I (fil), O (dos) en (y, z) mm, q et x (mm) : les rangs en travers de la lame du couteau, à chaque abscisse S (0 au talon, 1 à la pointe)"""
    f, d, e, w = Kn.lame_bords(S)
    q, x = Kn.lame_rangs(S)
    return LAME(uv_px(f)), LAME(uv_px(d)), q * 1000 / Kn.ECHELLE * S_LAME, x * K_EPAIS


def coord_griffe(Y, Z):
    """(y, z) mm -> (u, v) du couteau : la griffe porte exactement la peinture de la lame"""
    return px_uv(LAME_INV(np.stack([Y, Z], -1)))


# ------------------------------------------------------------------ LE CANON : une lame, elle aussi. Dessus d'une seule courbe, de la hausse à la bouche
ZB = 60.0
R_AME = 5.0
Y_BOUCHE = -235.5
DESSUS_ = [(24.0, 78.6), (8.0, 79.8), (-20.0, 80.8), (-50.0, 80.8), (-90.0, 79.9), (-130.0, 78.0), (-170.0, 75.4), (-205.0, 72.4), (-236.0, 68.9)]      # jamais au-dessus du rayon œil - fond du berceau
_D = courbe(DESSUS_, 12)
dessus = lambda y: float(np.interp(-y, -_D[:, 0], _D[:, 1]))
DESSOUS_ = [(-50.0, 48.6), (-80.0, 49.2), (-120.0, 50.4), (-160.0, 51.2), (-236.0, 51.6)]
dessous = lambda y: float(np.interp(-y, [-p[0] for p in DESSOUS_], [p[1] for p in DESSOUS_]))
COUPE = [(51.0, -186.0), (53.5, -193.5), (57.0, -202.0), (60.5, -209.5), (64.0, -217.5), (66.5, -224.5), (68.3, -230.5), (70.0, -234.5)]      # l'avant de la lame : le tranchant remonte vers la pointe, au-dessus du tube (z, y)
coupe = lambda z: float(np.interp(z, [p[0] for p in COUPE], [p[1] for p in COUPE]))
X_LAME = 8.9                                        # demi-épaisseur à hauteur de l'âme
Z_GUIDON = VISEE[2]
GUIDON = [(-224.5, 68.0), (-221.5, 72.4), (-217.0, 78.6), (-211.6, 84.6), (-207.2, 88.6), (-205.2, Z_GUIDON), (-203.0, Z_GUIDON), (-203.1, 87.0), (-202.4, 83.0), (-200.2, 79.0), (-196.0, 75.9), (-190.0, 74.4), (-186.0, 72.0)]
Z_CRAN = 82.6

# ------------------------------------------------------------------ LA GARDE : deux joues noires qui tiennent le canon et la griffe ; le bec passe entre les deux lames
X_GARDE = (3.95, 10.4)                              # dedans, dehors
R_LANGUETTE, R_POINT = 7.4, 1.95
GARDE = [(-49.5, 72.6), (-57.2, 73.2), (-61.5, 68.0), (-68.5, 59.5), (-78.0, 53.6), (-95.0, 49.0), (-94.2, 46.6), (-90.0, 41.0), (-86.6, 34.0), (-84.6, 27.2)]      # puis la languette, puis le bas
GARDE_BAS = [(-76.4, 10.4), (-74.0, 3.6), (-70.0, -0.6), (-60.0, -1.8), (-49.5, 1.6)]

TRIANGLE = [(-54.6, 65.0), (-88.5, 47.6), (-54.6, 3.2)]      # le panneau strié du manche, devant la lame

# ------------------------------------------------------------------ CARCASSE
X_CADRE = 11.5
CY = (4.0, -43.0)                                   # barillet : face arrière, face avant
R_BAR, R_CERCLE, R_CHAMBRE = 21.4, 13.5, 4.75
Y_AR = 9.3                                          # bord arrière de la fenêtre du barillet = avant du dos
#        z     dos    demi-largeur   demi-largeur devant ; en bas, le bec : le haut du manche s'évase, comme la garde du couteau
DOS_ = [(18.4, 41.6, 12.2, 11.8), (19.3, 42.4, 12.9, 12.6), (24.0, 45.4, 13.3, 12.9), (27.4, 47.6, 13.6, 12.9), (29.0, 48.2, 13.8, 12.8), (31.0, 47.8, 13.9, 12.3), (34.0, 46.6, 13.9, 10.2), (42.0, 44.0, 13.8, 8.4), (50.0, 41.8, 13.5, 8.2), (58.0, 39.2, 13.0, 8.5),
        (64.0, 36.6, 12.6, 9.4), (69.0, 33.6, 12.2, 10.3), (73.0, 30.4, 11.7, 10.4), (76.0, 27.2, 11.0, 10.2), (79.0, 23.2, 10.0, 9.6), (81.0, 19.8, 8.9, 8.6), (82.2, 17.2, 7.7, 7.5)]
X_FENTE, Z_FENTE, Y_FENTE = 3.4, 34.0, 12.4


def dos(z):
    D = Z_(DOS_)
    return [np.interp(z, D[:, 0], D[:, i]) for i in (1, 2, 3)]


def demi_dos(yb, w, xf, fente, ya=None):
    """contour gauche d'une tranche du dos, de l'avant vers l'arrière : [(x, y)...] (nombre de points fixe)"""
    Y_A = Y_AR if ya is None else ya
    L = yb - Y_A
    P = [(xf - 0.9, Y_A), (xf, Y_A + 0.9)]
    for s in (0.10, 0.18, 0.27, 0.40, 0.55, 0.68):
        f = math.sin(math.pi / 2 * min(1, s / 0.27))
        x = xf + (w - xf) * f
        if s > 0.27:
            x = w * (1 - 0.06 * (s - 0.27) / 0.41)
        P.append((x, Y_A + s * L))
    x0 = w * 0.94
    uf = (1 - (X_FENTE / x0) ** (1 / 0.60)) ** (1 / 3.0)
    for q in (0.36, 0.62, 0.82, 0.94):
        u = q * uf
        P.append((x0 * (1 - u ** 3.0) ** 0.60, Y_A + (0.68 + 0.32 * u) * L))
    yf = Y_A + L * (0.68 + 0.32 * (1 - (X_FENTE / x0) ** (1 / 0.60)) ** (1 / 3.0))
    yc = Y_A + L * (0.68 + 0.32 * (1 - (X_FENTE / 2 / x0) ** (1 / 0.60)) ** (1 / 3.0))
    return P + [(X_FENTE, yf), (X_FENTE, Y_FENTE) if fente else (X_FENTE / 2, yc)]


# ------------------------------------------------------------------ LA CROSSE : le manche du couteau, vu de l'autre flanc
S_MANCHE, A_MANCHE = 0.112, 5.0                    # mm par pixel ; inclinaison ajoutée (degrés)
BOSSE = (46.5, -1.0)                                # la bosse du dos du manche, en (y, z)
X_MANCHE, X_MUR = 11.9, 6.6                         # demi-épaisseur ; demi-largeur du chant (l'épaule est arrondie entre les deux)


def POIGNEE(P):
    """pixels -> (y, z) mm"""
    P = Z_(P, float)
    a, b = (BOSSE_PX[0] - P[..., 0]) * S_MANCHE, -(P[..., 1] - BOSSE_PX[1]) * S_MANCHE
    t = math.radians(A_MANCHE)
    return np.stack([BOSSE[0] + a * math.cos(t) - b * math.sin(t), BOSSE[1] + a * math.sin(t) + b * math.cos(t)], -1)


def POIGNEE_INV(P):
    """(y, z) mm -> pixels du karambit : même quadrillage, même platine, mêmes creux"""
    P = Z_(P, float)
    t = math.radians(A_MANCHE)
    u, v = P[..., 0] - BOSSE[0], P[..., 1] - BOSSE[1]
    a, b = u * math.cos(t) + v * math.sin(t), -u * math.sin(t) + v * math.cos(t)
    return np.stack([BOSSE_PX[0] - a / S_MANCHE, BOSSE_PX[1] - b / S_MANCHE], -1)


ANNEAU_C = POIGNEE(ANNEAU_PX)
R_ANNEAU, R_TROU = R_ANNEAU_PX * S_MANCHE, tuple(r * S_MANCHE for r in R_TROU_PX)
E_ANNEAU = 3.5                                      # demi-épaisseur


def anneau_bord():
    """contour extérieur de l'anneau (ergot et méplats compris) ; la partie cachée dans le manche est un simple arc"""
    px = [(483, 1549), (502, 1569), (516, 1588), (529, 1612), (537, 1637), (541, 1660), (543, 1684), (542, 1708), (535, 1743), (520, 1779), (508, 1799), (493, 1817), (466, 1841), (428, 1863), (395, 1873), (360, 1876), (326, 1877), (258, 1913), (114, 1691), (114, 1677), (124, 1628)]
    cache = [(160, 1580), (210, 1520), (270, 1487), (338, 1475), (410, 1488), (452, 1512)]
    rond = [tuple(p) for p in courbe(px[:17], 3)]                               # le rond, lissé ; l'ergot garde ses angles
    return POIGNEE(rond + px[17:] + cache)


def trou(n=28):
    a = np.linspace(0, 2 * math.pi, n + 1)[:-1]
    return POIGNEE(np.stack([ANNEAU_PX[0] + R_TROU_PX[0] * np.cos(a), ANNEAU_PX[1] + R_TROU_PX[1] * np.sin(a)], 1))


def stries(n=13, creux=0.75):
    """le haut du dos : la courbe creuse, taillée de fines stries (vraies), de la bosse vers le haut"""
    C = courbe([(45.9, 1.4), (42.9, 5.2), (40.2, 10.5), (39.0, 16.5), (39.4, 22.5), (41.2, 27.5)], 8)
    P = repartir(C, 4 * n + 1)
    T = np.gradient(P, axis=0)
    N = np.stack([T[:, 1], -T[:, 0]], 1)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    N = np.where((N[:, :1] > 0), N, -N)                                       # vers l'arrière
    out = []
    for i, (p, v) in enumerate(zip(P, N)):
        k = i % 4
        out.append(p - v * (creux if k in (2, 3) else 0.0))
    return Z_(out[:-2])


def contour_manche():
    """tout le tour, en (y, z) : prises de doigts, tour de l'anneau, talon, gros crans, dos, bosse, stries, puis le haut, caché dans la carcasse"""
    av, cr, ds = POIGNEE(PRISES_PX[2:]), POIGNEE(CRANS_PX), POIGNEE(DOS_MANCHE_PX)
    a0, a1 = [math.atan2(*(p - ANNEAU_C)[::-1]) for p in (av[-1], cr[0])]
    if a1 > a0:
        a1 -= 2 * math.pi
    r0, r1 = np.linalg.norm(av[-1] - ANNEAU_C), np.linalg.norm(cr[0] - ANNEAU_C)
    R = R_ANNEAU * 0.955
    arc = []
    for f in np.linspace(0, 1, 13)[1:-1]:
        a = a0 + (a1 - a0) * f
        r = R + (r0 - R) * max(0, 1 - f / 0.12) + (r1 - R) * max(0, 1 - (1 - f) / 0.12)
        arc.append(ANNEAU_C + r * Z_([math.cos(a), math.sin(a)]))
    haut = Z_([(36.0, 29.0), (22.0, 27.0), (13.6, 24.4), (12.6, 14.0), (11.0, 2.0), (10.6, -5.0)])
    return np.concatenate([av, arc, cr, ds, stries(), haut])


VIS_M = POIGNEE(uv_px(Kn.VIS))                      # les deux vis en étoile de la platine, en (y, z)


def uv_manche(Y, Z):
    """(y, z) mm de la crosse -> (u, v) du manche du couteau : mêmes platine, panneau strié, creux de doigts"""
    return px_uv(POIGNEE_INV(np.stack([Y, Z], -1)))


PONTET_D = [(-45.5, 5.0), (-47.6, -4.0), (-49.0, -12.5), (-51.6, -20.6), (-46.5, -24.6), (-38.0, -27.2), (-26.0, -28.8), (-12.0, -28.6), (0.0, -25.0), (9.0, -18.2), (15.0, -10.0), (18.0, -4.0)]
PONTET_I = [(13.0, -2.0), (9.6, -8.0), (4.2, -14.6), (-3.0, -20.6), (-12.5, -24.4), (-25.5, -24.9), (-36.0, -23.2), (-42.4, -18.6), (-44.2, -11.5), (-43.4, -3.0), (-41.0, 5.0)]
CHIEN = [  # y, z ; demi-largeur ; demi-épaisseur dans le plan (abattu) : l'éperon part en arrière, sa crête large et creuse, striée pour le pouce
    (20.8, 46.0, 2.5, 5.8), (21.6, 53.0, 2.5, 5.8), (23.6, 59.4, 2.5, 5.7), (27.2, 64.0, 2.6, 5.3), (32.0, 66.8, 2.7, 4.5), (37.2, 68.3, 2.9, 3.6), (42.2, 69.6, 4.7, 2.8), (46.6, 71.6, 4.9, 2.1), (49.6, 74.0, 3.7, 1.3)]
DETENTE = [(-11.4, 14.6), (-3.6, 14.6), (-2.9, 8.0), (-4.0, 1.0), (-6.4, -6.0), (-10.2, -11.8), (-15.0, -15.4), (-18.4, -15.6), (-18.6, -13.4), (-15.2, -11.6), (-12.3, -6.6), (-11.0, 0.0), (-11.2, 8.0)]
X_FLASQUE = 12.6


def dir_manche(ny, nz):
    """une direction (y, z) du revolver -> (u, v) du manche du couteau (longueurs gardées)"""
    o = uv_manche(np.zeros(1), np.zeros(1))[0]
    e = np.stack([uv_manche(np.ones(1), np.zeros(1))[0] - o, uv_manche(np.zeros(1), np.ones(1))[0] - o])
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    return np.stack([ny, nz], -1) @ e
