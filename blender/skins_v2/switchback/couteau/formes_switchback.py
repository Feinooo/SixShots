# -*- coding: utf-8 -*-
"""
SWITCHBACK : LES FORMES (la seule source, lue par le modèle, la peinture et le contrôle). Plan (y, z) du modèle : -y la pointe, z+ le bas de l'écran.
Les courbes viennent du relevé au pixel (relever.py, caler.py) ; chaque point est une lecture de la référence, redressée et mise à l'échelle.
"""
import math
import numpy as np
Z = np.array

BOUT = (-2.30, -0.01578)
PA, PB = (-1.0315, 0.0877), (-0.9269, -0.0877)      # les deux axes (A en bas de l'écran, B en haut)
TOUR_B = 1.6                                        # degrés : le manche B s'écarte d'autant (comme sur la référence)
# ---------------------------------------------------------------- épaisseurs |x|
X_LAME = 0.029
X0, X1 = 0.036, 0.078                               # flasques : intérieur, extérieur


def doux(x, a, b):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- courbes
def spline(P, n=8, ferme=False, bouts=None):
    """spline cubique naturelle paramétrée par la corde ; n points par tronçon (le dernier compris si ouverte)"""
    P = Z(P, float)
    if ferme:
        Q = np.vstack([P[-3:], P, P[:3]])
        r = spline(Q, n)
        return r[3 * n:-(3 - 1) * n - 1]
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
    """courbe z(y) passant par des points : interpolation cubique monotone (PCHIP), prolongée droit"""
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


def tourner(P, deg, c=(0, 0)):
    a = math.radians(deg)
    P = Z(P, float) - c
    return np.stack([P[:, 0] * math.cos(a) - P[:, 1] * math.sin(a), P[:, 0] * math.sin(a) + P[:, 1] * math.cos(a)], 1) + c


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
    return P + m * (k * d)[:, None] if np.ndim(k * d) else P, m


def simplifier(P, tol, ferme=True):
    """Douglas-Peucker"""
    P = Z(P, float)

    def dp(a, b):
        if b <= a + 1:
            return []
        d = P[b] - P[a]
        q = P[a + 1:b] - P[a]
        t = np.clip(q @ d / max(d @ d, 1e-15), 0, 1)
        e = np.hypot(*(q - t[:, None] * d).T)
        i = int(np.argmax(e))
        return [] if e[i] < tol else dp(a, a + 1 + i) + [a + 1 + i] + dp(a + 1 + i, b)
    n = len(P)
    if not ferme:
        return P[[0] + dp(0, n - 1) + [n - 1]]
    k = int(np.argmax(np.hypot(*(P - P[0]).T)))
    i = [0] + dp(0, k) + [k]
    Q = np.roll(P, -k, 0)
    sauve, P = P, Q
    j = [0] + dp(0, n - k) if n - k < n else [0]
    P = sauve
    return P[sorted(set(i + [(k + v) % n for v in j]))]


# ================================================================ LA LAME (relevé)
DOS1 = [(-2.3000, -0.0165), (-2.2693, -0.0108), (-2.2347, -0.0029), (-2.1999, 0.0029), (-2.1500, 0.0068), (-2.1000, 0.0069), (-2.0501, 0.0036), (-2.0003, -0.0032), (-1.9508, -0.0129), (-1.9016, -0.0256),
        (-1.8526, -0.0414), (-1.8047, -0.0596), (-1.7750, -0.0722), (-1.7570, -0.0795)]
DOS2 = [(-1.7570, -0.0795), (-1.7001, -0.0679), (-1.6501, -0.0594), (-1.6000, -0.0539), (-1.5000, -0.0511), (-1.4000, -0.0589), (-1.3001, -0.0799), (-1.1990, -0.1120)]
DOS3 = [(-1.1990, -0.1120), (-1.1762, -0.0968), (-1.1499, -0.0849), (-1.1200, -0.0806), (-1.0884, -0.0875), (-1.0665, -0.1014), (-1.0476, -0.1217), (-1.0309, -0.1347), (-1.0102, -0.1410), (-0.9850, -0.1430),
        (-0.9600, -0.1435)]
FIL = [(-2.3000, -0.0150), (-2.2546, 0.0372), (-2.2053, 0.0792), (-2.1549, 0.1132), (-2.1036, 0.1401), (-2.0016, 0.1769), (-1.9001, 0.1988), (-1.8000, 0.2102), (-1.7000, 0.2137), (-1.5998, 0.2115), (-1.4996, 0.2042),
       (-1.3995, 0.1915), (-1.3108, 0.1738)]
ENCOCHES = [(-1.3108, 0.1738), (-1.3080, 0.1616), (-1.3018, 0.1470), (-1.2893, 0.1358), (-1.2731, 0.1308), (-1.2540, 0.1351), (-1.2390, 0.1466), (-1.2335, 0.1558)], \
           [(-1.2335, 0.1558), (-1.2288, 0.1593), (-1.2232, 0.1589), (-1.2201, 0.1557)], \
           [(-1.2201, 0.1557), (-1.2184, 0.1404), (-1.2109, 0.1255), (-1.1975, 0.1160), (-1.1819, 0.1123), (-1.1654, 0.1162), (-1.1504, 0.1273), (-1.1385, 0.1400)]
TALON_BAS = [(-1.1385, 0.1400), (-1.0904, 0.1281)]
# la ligne du grand biseau, puis la ligne du contre-tranchant (elles se rejoignent en une seule arête vers la pointe)
BISEAU = [(-2.3000, -0.0158), (-2.2660, 0.0090), (-2.2367, 0.0271), (-2.1990, 0.0438), (-2.1533, 0.0583), (-2.1000, 0.0738), (-2.0617, 0.0854), (-2.0000, 0.0958), (-1.9450, 0.1029),
          (-1.8990, 0.1075), (-1.8490, 0.1117), (-1.7990, 0.1142), (-1.7490, 0.1158), (-1.7000, 0.1160), (-1.6500, 0.1135), (-1.6000, 0.1070), (-1.5500, 0.0965), (-1.5000, 0.0855), (-1.4500, 0.0755),
          (-1.4000, 0.0665), (-1.3500, 0.0595), (-1.3000, 0.0543), (-1.2500, 0.0490), (-1.2000, 0.0422), (-1.1500, 0.0337), (-1.1175, 0.0268)]
CONTRE = [(-2.1470, 0.0600), (-2.1120, 0.0603), (-2.0870, 0.0585), (-2.0490, 0.0529), (-2.0030, 0.0438), (-1.9575, 0.0313), (-1.9030, 0.0138), (-1.8620, -0.0075), (-1.8280, -0.0283),
          (-1.7990, -0.0508), (-1.7740, -0.0688), (-1.7570, -0.0795)]
PLONGEE = [(-1.1175, 0.0268), (-1.1085, 0.0420), (-1.1030, 0.0600), (-1.1005, 0.0800), (-1.0990, 0.1050), (-1.0975, 0.1298)]     # fin du biseau, au talon
GOUJON, R_GOUJON = (-1.1895, -0.0275), 0.0262
# le talon caché sous les manches, puis l'éperon
TALON = [(-0.9600, -0.1435), (-0.9150, -0.1400), (-0.8790, -0.1150), (-0.8610, -0.0800), (-0.8546, -0.0400), (-0.8560, -0.0154), (-0.8620, 0.0040), (-0.8820, 0.0260), (-0.9120, 0.0550), (-0.9400, 0.0920),
         (-0.9700, 0.1240), (-0.9800, 0.1385)]
EPERON = [(-0.9800, 0.1385), (-0.9731, 0.1577), (-0.9615, 0.1808), (-0.9577, 0.1923)], [(-0.9577, 0.1923), (-0.9615, 0.2019), (-0.9692, 0.2027)], \
         [(-0.9692, 0.2027), (-0.9846, 0.1923), (-1.0038, 0.1750), (-1.0185, 0.1596), (-1.0400, 0.1420), (-1.0650, 0.1300), (-1.0904, 0.1281)]

# ================================================================ UN MANCHE (repère : axe du pivot en 0,0 ; y vers le bout ; relevé sur A)
R_TETE = 0.0695
HAUT_M = [(-1.0346, 0.0168), (-1.0000, 0.0116), (-0.9000, 0.0026), (-0.8000, -0.0087), (-0.7000, -0.0157), (-0.6000, -0.0223), (-0.5000, -0.0298), (-0.4000, -0.0367), (-0.3000, -0.0422), (-0.2000, -0.0442), (-0.1000, -0.0402), (0.0000, -0.0292), (0.1000, -0.0133), (0.2000, 0.0070), (0.2800, 0.0269), (0.3135, 0.0363)]
BAS_M = [(-0.8840, 0.1150), (-0.8420, 0.1116), (-0.7000, 0.1011), (-0.6001, 0.0939), (-0.5000, 0.0873), (-0.4000, 0.0801), (-0.2999, 0.0739), (-0.2000, 0.0704), (-0.1001, 0.0735), (-0.0002, 0.0842), (0.0999, 0.1021),
         (0.1998, 0.1258), (0.2755, 0.1455)]
GORGE = [(-0.9781, 0.1412), (-0.9586, 0.1202), (-0.9445, 0.1134), (-0.9250, 0.1115), (-0.9051, 0.1130), (-0.8840, 0.1150)]
TROU1, R_TROU1 = (-0.7147, 0.0432), 0.0428
TROU2, R_TROU2 = (0.2980, 0.0915), 0.0432
R_BOUT = 0.0575
CH, CH_T = 0.0090, 0.0034                            # chanfreins : bord du manche, trous (la chair autour du trou du bout ne fait que 0,0135)
loc = lambda P: Z(P, float) - PA
haut_m, bas_m = fonction(loc(HAUT_M)), fonction(loc(BAS_M))
TROU1, TROU2 = tuple(loc([TROU1])[0]), tuple(loc([TROU2])[0])


# ================================================================ CONTOURS COMPLETS
def contour_lame():
    """contour fermé de la lame, tranchant d'abord (pointe -> talon), puis talon, éperon, dos (talon -> pointe). Rend (points, zone par point) ;
    zone : 0 fil, 1 encoches et talon bas (sous le biseau), 2 talon et éperon (pleine épaisseur), 3 dos plein, 4 contre-tranchant"""
    P, Q = [], []

    def ajoute(c, z):
        for p in c[:-1]:
            P.append(p); Q.append(z)
    f = fonction(FIL)
    y = np.concatenate([np.linspace(FIL[0][0], -2.0, 12)[:-1], np.linspace(-2.0, FIL[-1][0], 15)])
    ajoute(np.stack([y, f(y)], 1), 0)
    ajoute(spline(ENCOCHES[0], 2), 1)
    ajoute(spline(ENCOCHES[1], 1), 1)
    ajoute(spline(ENCOCHES[2], 2), 1)
    ajoute(Z([TALON_BAS[0], PLONGEE[-1], TALON_BAS[1]]), 1)
    ajoute(spline(EPERON[2][::-1], 2), 2)
    ajoute(spline(EPERON[1][::-1], 2), 2)
    ajoute(spline(EPERON[0][::-1], 1), 2)
    ajoute(simplifier(spline(TALON[::-1], 2), 0.0012, False), 2)
    ajoute(spline(DOS3[::-1], 2), 3)
    g = fonction(DOS2)
    y = np.linspace(DOS2[-1][0], DOS2[0][0], 12)
    ajoute(np.stack([y, g(y)], 1), 3)
    g = fonction(DOS1)
    y = np.concatenate([np.linspace(DOS1[-1][0], -2.1, 10)[:-1], np.linspace(-2.1, DOS1[0][0], 8)])
    ajoute(np.stack([y, g(y)], 1), 4)
    return Z(P), Z(Q)


def contour_manche(n_tete=18, n_bout=12, long_=15):
    """contour fermé d'un manche dans son repère local : tête ronde, dos, bout rond, ventre, gorge"""
    h0 = loc(HAUT_M)
    cb = Z(TROU2)
    hb, bb = h0[-1], loc(BAS_M)[-1]
    y = np.linspace(h0[0][0], hb[0], long_)
    haut = np.stack([y, haut_m(y)], 1)
    a0, a1 = [math.degrees(math.atan2(*(q - cb)[::-1])) for q in (hb, bb)]
    bout = cb + (arc((0, 0), 1, a0, a1, n_bout)) * np.linspace(np.hypot(*(hb - cb)), np.hypot(*(bb - cb)), n_bout)[:, None]
    y = np.linspace(bb[0], loc(BAS_M)[0][0], long_ - 1)
    bas = np.stack([y, bas_m(y)], 1)
    g = spline(loc(GORGE)[::-1], 2)
    a2, a3 = math.degrees(math.atan2(*g[-1][::-1])), math.degrees(math.atan2(*h0[0][::-1])) + 360
    t = arc((0, 0), 1, a2, a3, n_tete) * np.linspace(np.hypot(*g[-1]), np.hypot(*h0[0]), n_tete)[:, None]
    return np.concatenate([haut[:-1], bout[:-1], bas[:-1], g[:-1], t[:-1]])


def milieu(y):
    """ligne du milieu d'un manche et demi-largeur"""
    a, b = haut_m(y), bas_m(y)
    return (a + b) / 2, (b - a) / 2


def pilule(y0, y1, l, n=14, nb=7):
    """la rainure : contour fermé autour de la ligne du milieu, demi-largeur l, bouts ronds (y0, y1 = les extrémités)"""
    y = np.linspace(y0 + l, y1 - l, n)
    m = milieu(y)[0]
    d = np.gradient(m, y)
    k = np.hypot(1, d)
    N = np.stack([-d / k, 1 / k], 1)                 # vers le bas
    C = np.stack([y, m], 1)
    h, b = C - l * N, C + l * N
    def bout(c, t, s):
        a = math.degrees(math.atan2(*(t * s)[::-1]))
        return arc(c, l, a - 90, a + 90, nb)[1:-1]
    T = np.stack([1 / k, d / k], 1)
    return np.concatenate([h, bout(C[-1], T[-1], 1), b[::-1], bout(C[0], T[0], -1)])


PIL0, PIL1 = 0.440, 1.172                           # début et fin de la rainure (référence : 0,508 à 1,172 ; avancée pour dépasser du poing)
L_PIL = (0.0395, 0.0245)                            # demi-largeur dehors et dedans du sillon


def dans_manche(P, cote, angle=0.0):
    """repère local d'un manche -> plan du modèle (ouvert)"""
    return tourner(P, angle + (TOUR_B if cote == "B" else 0)) + (PA if cote == "A" else PB)


# ================================================================ ENTRETOISES (repère local du manche) : là où la lame fermée ne passe jamais
JEU_LAME, RETRAIT = 0.013, 0.0085


def entretoise(cote):
    """contour du bloc qui relie les deux flasques : il suit la lame refermée à JEU_LAME, et le bord du manche à RETRAIT"""
    if cote == "A":                                 # le tranchant se couche le long du dos de A : le bloc tient le bout
        y = np.linspace(-2.25, -1.45, 200)
        q = Z(PA) - np.stack([y, fonction(FIL)(y)], 1)
        s, y0, y1 = -1, 0.90, loc(HAUT_M)[-1][0]
    else:                                           # le dos de la lame, refermé dans B : même chose, le bloc tient le bout
        y = np.linspace(-2.25, -1.25, 300)
        d = np.where(y < DOS2[0][0], fonction(DOS1)(y), fonction(DOS2)(y))
        q = tourner(Z(PB) - np.stack([y, d], 1), -TOUR_B)
        s, y0, y1 = 1, 0.880, loc(HAUT_M)[-1][0]              # au milieu, le pic du dos ne laisse pas la place

    def bord(v):                                    # enveloppe des cercles de rayon JEU_LAME posés sur le bord de la lame : juste aussi dans les angles
        e = np.sqrt(np.clip(JEU_LAME ** 2 - (np.asarray(v)[:, None] - q[None, :, 0]) ** 2, 0, None))
        g = s * q[None, :, 1] + np.where(e > 0, e, -9)
        r = g.max(1)
        return np.where(r > -5, s * r, -s * 9)
    v = np.linspace(y0, y1, 70)
    h, b = haut_m(v) + RETRAIT, bas_m(v) - RETRAIT
    if s < 0:
        b = np.minimum(b, bord(v))
    else:
        h = np.maximum(h, bord(v))
    k = b - h > 0.010
    k[:np.nonzero(~k)[0].max(initial=-1) + 1] = False          # d'un seul tenant, jusqu'au bout
    v, h, b = v[k], h[k], b[k]
    c = Z(TROU2)
    ph, pb = Z([v[-1], h[-1]]) - c, Z([v[-1], b[-1]]) - c
    a0, a1 = math.degrees(math.atan2(ph[1], ph[0])), math.degrees(math.atan2(pb[1], pb[0]))
    r = np.linspace(np.hypot(*ph), np.hypot(*pb), 12)
    bout = c + arc((0, 0), 1, a0, a1, 12) * np.minimum(r, R_BOUT - RETRAIT + 0.002)[:, None]
    P = np.concatenate([np.stack([v, h], 1), bout[1:-1], np.stack([v, b], 1)[::-1]])
    return simplifier(P, 0.0006)


# ================================================================ LE DEMI-TOUR (décision du pilote, 2027-01-02) : le couteau est exporté TRANCHANT EN HAUT
# Tout ce fichier, l'atlas et la peinture restent dans le repère de la référence (tranchant en bas). Le modèle exporté a fait un demi-tour (180 degrés)
# autour de l'axe prise -> pointe : la pointe et les trois Marqueur_ ne bougent pas.
_d = Z(BOUT) / math.hypot(*BOUT)


def finale(P):
    """(x, y, z) référence -> modèle exporté ; accepte aussi des points du plan (y, z)"""
    P = np.atleast_2d(Z(P, float))
    q = P[:, -2:]
    r = 2 * (q @ _d)[:, None] * _d - q
    return r if P.shape[1] == 2 else np.column_stack([-P[:, 0], r])


PA_F, PB_F = (tuple(round(float(v), 5) for v in finale([p])[0]) for p in (PA, PB))      # les deux axes dans le modèle exporté (A en haut, B en bas, dans le poing)
