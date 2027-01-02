# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN : LES FORMES. numpy seul, aucun fichier écrit. Tout en MILLIMÈTRES, dans le plan (Y, Z).
Seule source des contours : le modèle (pieces_blackthorn.py) et la peinture (peindre_blackthorn.py) lisent les mêmes fonctions.
Un vrai revolver lourd, forgé comme le Bowie : canon = la lame (bande à dents de scie, gorge, large biseau qui court dessous et remonte à la bouche, contre-tranchant devant), un vrai tube d'acier en sort ;
carcasse noire à garde saillante, pontet à quillon, crosse à deux plaquettes de micarta boulonnées, pommeau en bec. Sous le canon, la baïonnette : le même Bowie en petit, rangé dans une fente comme un couteau pliant.
Proportions relevées sur la photo redressée : ventre à 27 % de la pointe, biseau 39 % de la hauteur au talon et 33 % au ventre, dents de 39 à 87 % de la longueur, gorge à 20 % sous le dos, pointe à 40 % de la hauteur.
Repère : X = flanc gauche vu en jeu, -Y = avant, Z = haut.
"""
import math
import numpy as np
V = np.array


# ------------------------------------------------------------------ OUTILS 2D
def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def longueur(P):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def le_long(P, s):
    L = longueur(P)
    return np.stack([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])], -1)


def courbe(pts, n=8):
    """Catmull-Rom centripète (pas de boucle quand les points sont inégaux)"""
    P = V(pts, float)
    P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        t0 = 0.0
        t1 = t0 + np.linalg.norm(p1 - p0) ** 0.5
        t2 = t1 + np.linalg.norm(p2 - p1) ** 0.5
        t3 = t2 + np.linalg.norm(p3 - p2) ** 0.5
        for t in np.linspace(t1, t2, n, endpoint=False):
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    out.append(P[-2])
    return V(out)


def simplifier(P, tol, ferme=True):
    """Douglas-Peucker"""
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


def aire(P):
    return 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])


def direct(P):
    """contour dans le sens direct"""
    P = np.asarray(P, float)
    return P if aire(P) > 0 else P[::-1]


def propre(P, e=1e-3):
    P = np.asarray(P, float)
    return P[np.linalg.norm(P - np.roll(P, 1, 0), axis=1) > e]


def normales(P):
    """normale sortante (contour direct) de chaque segment i -> i+1"""
    e = np.roll(P, -1, 0) - P
    e = e / (np.linalg.norm(e, axis=1, keepdims=True) + 1e-12)
    return np.stack([e[:, 1], -e[:, 0]], 1)


def decaler(P, d):
    """décale un contour direct vers l'extérieur (d > 0), à l'onglet, sans pli (les points trop serrés avancent moins)"""
    n = normales(P)
    m = n + np.roll(n, 1, 0)
    m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-12
    c = np.clip(np.sum(m * n, 1), 0.5, 1)
    pas = m * (d / c)[:, None]
    n_ = len(P)
    t = np.ones(n_)
    for _ in range(40):
        Q = P + pas * t[:, None]
        e = np.roll(Q, -1, 0) - Q
        mal = np.sum(e * (np.roll(P, -1, 0) - P), 1) <= 1e-9        # arête retournée
        for i in range(n_):                                         # arêtes qui se croisent
            w = Q - Q[i]
            den = e[i, 0] * e[:, 1] - e[i, 1] * e[:, 0]
            den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            u, v = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den, (w[:, 0] * e[i, 1] - w[:, 1] * e[i, 0]) / den
            k = (u > 0) & (u < 1) & (v > 0) & (v < 1)
            k[[i, (i + 1) % n_, i - 1]] = False
            if k.any():
                mal[i] = True
                mal |= k
        if not mal.any():
            break
        t[mal | np.roll(mal, 1)] *= 0.75
    return P + pas * t[:, None]


def dist_ligne(Y, Z, P, r=None):
    D = np.full(np.shape(Y), 99.0, np.float32)
    r = np.zeros(len(P)) if r is None else np.asarray(r, float)
    for (a, b, ra, rb) in zip(P[:-1], P[1:], r[:-1], r[1:]):
        d = b - a
        L2 = d @ d
        if L2 < 1e-14:
            continue
        t = np.clip(((Y - a[0]) * d[0] + (Z - a[1]) * d[1]) / L2, 0, 1)
        D = np.minimum(D, np.hypot(Y - a[0] - t * d[0], Z - a[1] - t * d[1]) - (ra + (rb - ra) * t))
    return D


def dedans(Y, Z, P):
    ok = np.zeros(np.shape(Y), bool)
    for (y0, z0), (y1, z1) in zip(P, np.roll(P, -1, 0)):
        if z0 != z1:
            ok ^= ((z0 > Z) != (z1 > Z)) & (Y < (y1 - y0) * (Z - z0) / (z1 - z0) + y0)
    return ok


def cercle(c, r, n=16, a0=0.0):
    t = a0 + 2 * math.pi * np.arange(n) / n
    return np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], -1)


def arrondir(pts, n=5):
    """polygone [(y, z, rayon)] -> contour à coins ronds"""
    P = V([p[:2] for p in pts], float)
    r = [p[2] if len(p) > 2 else 0.0 for p in pts]
    out, N = [], len(P)
    for i in range(N):
        a, b, c = P[i - 1], P[i], P[(i + 1) % N]
        if r[i] <= 0:
            out.append(b)
            continue
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        an = math.acos(np.clip(u @ v, -1, 1))
        d = min(r[i] / math.tan(an / 2), 0.49 * np.linalg.norm(a - b), 0.49 * np.linalg.norm(c - b))
        R = d * math.tan(an / 2)
        o = b + (u + v) / np.linalg.norm(u + v) * (R / math.sin(an / 2))
        p0, p1 = b + u * d - o, b + v * d - o
        t0 = math.atan2(p0[1], p0[0])
        dt = (math.atan2(p1[1], p1[0]) - t0 + math.pi) % (2 * math.pi) - math.pi
        m = max(2, int(math.ceil(n * abs(dt) / (math.pi / 2))) + 1)
        out += [o + R * V([math.cos(t0 + dt * k / (m - 1)), math.sin(t0 + dt * k / (m - 1))]) for k in range(m)]
    return propre(V(out))


# ------------------------------------------------------------------ COTES GÉNÉRALES
ZB = 60.0                                                          # axe du canon
ZC = 46.5                                                          # axe du barillet
CY0, CY1 = -42.0, 5.6                                              # faces avant / arrière du barillet
R_BAR, OFF_CH, R_CH = 21.6, 13.5, 4.6
VISEE = 90.0
BOUT_Y = -236.0
AXE_CHIEN, AXE_DETENTE, AXE_GRUE = (0.0, 21.0, 41.0), (0.0, -7.5, 11.5), (9.0, -45.5, 14.0)
X_INT, X_FLANC = 3.4, 11.6                                          # flanc intérieur (passage du chien), flanc de la carcasse
X_AME = 5.0
R_TUBE, R_AME = 9.8, 5.7                                            # le vrai tube, dans l'axe de la chambre du haut


def fy(P):
    """ligne (y croissant ou non) -> z(y)"""
    P = np.asarray(P, float)
    P = P[np.argsort(P[:, 0], kind="stable")]
    return lambda y: np.interp(y, P[:, 0], P[:, 1])


# ------------------------------------------------------------------ LA LAME (canon)
Y_AR = -49.6                                                        # elle entre dans la garde
E_LAME, E_JOUE, E_BANDE = 10.6, 4.9, 4.0                            # demi-épaisseurs : plat, bas du biseau (les deux joues de la fente), bande à dents
Y_TALON = -71.0                                                     # le talon : là finit le biseau
DENT_0, DENT_1, N_DENTS = -65.0, -163.0, 10
Z_CRETE, Z_CREUX = 84.4, 79.5


def dents(y0, y1, n, haut, creux, graine=5, fl=0.0):
    """dents de scie de y0 (côté garde) à y1 : chaque dent monte en pente douce vers la garde, puis tombe raide (photo). Points de y0 vers y1. Irrégulières, comme faites à la lime."""
    r = np.random.default_rng(graine)
    l = 1 + r.uniform(-0.13, 0.13, n)
    b = y0 + (y1 - y0) * np.concatenate([[0], np.cumsum(l) / l.sum()])
    out = []
    for a, c in zip(b[:-1], b[1:]):
        p = c - a
        h, k = haut + r.uniform(-0.35, 0.15) * abs(haut - creux) / 5, creux + r.uniform(-0.25, 0.35) * abs(haut - creux) / 5
        out += [(a + 0.02 * p, k + (h - k) * 0.25), (a + 0.10 * p, k), (a + 0.24 * p, k + (h - k) * 0.04), (a + 0.36 * p, k + (h - k) * 0.34), (a + 0.90 * p, h - (h - k) * 0.06), (a + 0.985 * p, h)]
    return out


_d = dents(DENT_0, DENT_1, N_DENTS, Z_CRETE, Z_CREUX)
CLIP = courbe([(-173.0, 85.0), (-182.0, 81.0), (-193.0, 77.2), (-205.0, 74.2), (-218.0, 72.0), (-230.6, 70.6)], 5)
DOS_L = np.concatenate([V([(Y_AR, 82.3), (-64.0, 82.3)]), V(_d), V([(-164.2, 82.0), (-168.6, 82.4)]), CLIP])       # le dos, de la garde à la bouche
VENTRE = courbe([(-227.4, 51.4), (-218.5, 43.8), (-208.0, 38.0), (-196.0, 34.0), (-183.0, 32.4), (-166.0, 33.4), (-146.0, 36.0), (-120.0, 39.2), (-94.0, 41.3), (Y_TALON, 42.4)], 6)      # le fil : de la bouche au talon
BISEAU = courbe([(-226.5, 62.0), (-216.0, 56.2), (-205.0, 52.4), (-192.0, 50.2), (-178.0, 49.8), (-162.0, 51.0), (-142.0, 53.4), (-118.0, 55.8), (-94.0, 57.0), (Y_TALON, 57.3)], 6)
TALON = V([(Y_TALON, 42.4), (-70.5, 44.6), (-69.2, 46.0), (-67.4, 46.0), (-66.2, 44.6), (-65.6, 40.6), (-62.0, 38.6), (-57.0, 38.0), (Y_AR, 38.0)])      # le petit cran du talon, puis le ricasso
ze_dos = fy([(Y_AR, 84.0), (-166.0, 84.0)] + [tuple(p) for p in CLIP])      # l'enveloppe du dos, sans les dents
z_fil, z_bis = fy(VENTRE), fy(BISEAU)
EPAULE = fy(courbe([(Y_AR, 73.6), (-120.0, 73.6), (-160.0, 73.6), (-174.0, 72.6), (-188.0, 69.8), (-204.0, 66.8), (-230.6, 64.4)], 6))      # bas de l'épaule, puis du contre-tranchant
PIED = fy(courbe([(Y_AR, 77.6), (-150.0, 77.6), (-166.0, 77.8), (-176.0, 79.6), (-186.0, 82.0), (-231.0, 84.0)], 6))      # pied de la bande à dents
GORGE = (V([-54.0, 68.6]), V([-148.0, 68.6]), 2.35, 1.5)            # bouts, demi-largeur, profondeur
L_FIL = 1.7
# la fente de la baïonnette
PIV = V([-184.0, 29.5])                                             # l'axe de la baïonnette, sous la bouche
X_FENTE, FENTE_Y = 2.75, (-206.5, -72.5)
Z_FENTE = 49.3
OUV = 185.6                                                         # course : couchée 0 -> ouverte, à l'horizontale


def e_lame(y, z, fente=True):
    """demi-épaisseur du canon-lame au point (y, z)"""
    y, z = np.asarray(y, float), np.asarray(z, float)
    E = E_LAME - 4.6 * doux(-y, 178.0, 232.0) ** 1.15                # la lame s'amincit vers la pointe : le tube en sort
    zf, zb, zs, zp, zd = z_fil(y), z_bis(y), EPAULE(y), PIED(y), ze_dos(y)
    joue = E_JOUE - 4.3 * doux(-y, 204.0, 224.0)                     # devant la fente, un vrai fil
    t = np.clip((z - zf) / np.maximum(zb - zf, 1e-3), 0, 1)
    bis = joue + (E - joue) * t
    e = np.where(z < zb, bis, E)
    # le talon : le biseau s'arrête net
    k = doux(y, Y_TALON - 1.6, Y_TALON + 0.9)
    ric = np.minimum(E_LAME, E_LAME - 1.5 + np.clip(z - 38.0, 0, 1.5))
    e = np.where(z < 66.0, e + (ric - e) * k, e)
    # épaule et contre-tranchant
    eb = E_BANDE - 2.3 * doux(-y, 178.0, 228.0)
    hp = np.minimum(zp, zd)
    t = np.clip((z - zs) / np.maximum(hp - zs, 1e-3), 0, 1)
    e = np.where(z > zs, E + (eb - E) * t, e)
    # gorge
    a, b, l, p = GORGE
    q = np.hypot(y - np.clip(y, b[0], a[0]), z - a[1]) / l
    return e - p * np.sqrt(np.clip(1 - q * q, 0, 1))


COUPE = V([(-166.0, 73.5), (-173.0, 85.0)])                           # là où l'épaule devient contre-tranchant


def region_lame(y, z):
    """0 plat, 1 fil, 2 biseau, 3 contre-tranchant, 4 épaule, 5 bande à dents, 6 gorge, 7 plongée du talon"""
    y, z = np.asarray(y, float), np.asarray(z, float)
    zf, zb, zs = z_fil(y), z_bis(y), EPAULE(y)
    hp = np.minimum(PIED(y), ze_dos(y))
    a, b, l, _ = GORGE
    r = np.zeros(y.shape, int)
    q = np.hypot(y - np.clip(y, b[0], a[0]), z - a[1]) < l
    r = np.where(q, 6, r)
    r = np.where(z > zs, np.where(y < COUPE[0][0] + (z - COUPE[0][1]) * (COUPE[1][0] - COUPE[0][0]) / (COUPE[1][1] - COUPE[0][1]), 3, 4), r)
    r = np.where((z > hp) & (y > -186.0), 5, r)
    r = np.where((z < zb) & (y < Y_TALON + 0.5), np.where(z < zf + np.minimum(L_FIL, 0.3 * (zb - zf)), 1, 2), r)
    return np.where((y > Y_TALON - 1.2) & (y < Y_TALON + 0.7) & (z < zb), 7, r)


def _sortie_tube():
    """demi-ouvertures (dessus, dessous) de la lame autour du tube, à chaque y : son bord reste caché juste sous la peau du tube, l'âme reste libre"""
    Y = np.arange(-231.0, -184.0, 0.5)
    h = np.arange(0, 9.75, 0.05)
    tx = np.sqrt(R_TUBE ** 2 - h ** 2)
    out = []
    for y in Y:
        r = []
        for s in (1, -1):
            z = ZB + s * h
            k = np.nonzero(tx - 0.35 < e_lame(np.full(len(h), y), np.clip(z, z_fil(y), ze_dos(y))))[0]
            r.append(h[k[0]] if len(k) else 9.3)
        out.append((y, *r))
    out = V(out)
    i = int(np.argmax(np.minimum(out[:, 1], out[:, 2]) < 0.3))
    return out[:i + 1]


SORTIE = _sortie_tube()
Y_FOND = float(SORTIE[np.minimum(SORTIE[:, 1], SORTIE[:, 2]) > R_AME + 0.15, 0].max())      # jusque-là l'âme est libre : le fond du trou


def contour_lame():
    """dehors du canon-lame (sens direct), avec les sommets imposés aux bouts de la fente ; l'avant s'ouvre en V caché dans le tube"""
    v = simplifier(VENTRE, 0.05, False)
    y = np.array(sorted(set(np.round(v[:, 0], 4)) | set(FENTE_Y)))
    v = np.stack([y, z_fil(y)], 1)
    h = np.concatenate([DOS_L[:-len(CLIP)], simplifier(CLIP, 0.05, False)])
    S = SORTIE[(SORTIE[:, 0] >= -229.0)]
    av = np.concatenate([np.stack([S[:, 0], ZB + S[:, 1]], 1), np.stack([S[:, 0], ZB - S[:, 2]], 1)[::-1][1:]])
    av = simplifier(av, 0.06, False)
    av = av[~((av[:, 1] < ZB) & (av[:, 0] < -226.9))]
    return direct(propre(np.concatenate([h, av, v, TALON[1:]])))


# ------------------------------------------------------------------ LE GUIDON : la plus grosse dent du dos
GUIDON = np.concatenate([courbe([(-199.0, 73.2), (-207.0, 75.4), (-214.0, 79.0), (-219.0, 84.0), (-222.0, VISEE)], 4), courbe([(-225.0, VISEE), (-226.4, 84.0), (-228.6, 77.4), (-231.6, 70.2)], 3), V([(-226.0, 67.8), (-203.0, 69.6)])])
E_GUIDON = 2.4
GRAIN = (V([-220.6, 86.6]), V([0.93, 0.36]))                         # centre du grain de laiton, direction (vers l'oeil)

# ------------------------------------------------------------------ LA BAÏONNETTE : le même Bowie, en petit, couché (0 degré) : fil en haut dans la fente, dents dessous, pointe vers la garde
ALPHA = math.radians(5.6)                                           # il suit la montée du fil du canon
BU, BV = V([math.cos(ALPHA), math.sin(ALPHA)]), V([math.sin(ALPHA), -math.cos(ALPHA)])      # le long (vers la pointe), vers son dos
E_BAI = 2.3
R_OEIL = 6.0


def bai(P):
    P = np.asarray(P, float)
    return PIV + P[..., :1] * BU + P[..., 1:2] * BV


def bai_uv(y, z):
    """(y, z) -> (le long, vers le dos) de la baïonnette couchée"""
    dy, dz = np.asarray(y, float) - PIV[0], np.asarray(z, float) - PIV[1]
    return dy * BU[0] + dz * BU[1], dy * BV[0] + dz * BV[1]


_bd = [(-a, b) for a, b in dents(-22.0, -63.0, 6, 5.8, 3.4, 9)]
B_CLIP = courbe([(68.5, 6.0), (76.0, 3.7), (85.0, 1.7), (95.0, 0.1), (105.0, -1.2)], 4)
B_DOS = np.concatenate([V([(2.0, 5.65), (21.0, 5.6)]), V(_bd), V([(64.4, 5.0), (66.0, 5.2)]), B_CLIP])
B_FIL = courbe([(105.0, -1.2), (102.0, -4.2), (97.0, -7.3), (90.0, -9.5), (80.0, -10.4), (68.0, -10.1), (52.0, -8.9), (36.0, -7.9), (20.0, -7.5)], 5)
B_BIS = courbe([(101.5, -1.2), (96.0, -3.2), (88.0, -4.9), (78.0, -5.4), (66.0, -4.9), (50.0, -3.4), (36.0, -2.6), (20.0, -2.3)], 5)
B_TALON = V([(20.0, -7.5), (19.6, -5.9), (18.2, -5.4), (17.0, -6.0), (16.4, -7.4), (13.0, -7.2), (6.0, -4.6)])
b_fil, b_bis = fy(B_FIL), fy(B_BIS)
b_dos = fy([(0.0, 5.65), (64.0, 5.65)] + [tuple(p) for p in B_CLIP])
b_ctr = fy([(0.0, 20.0), (62.0, 20.0), (64.0, 4.4), (74.0, 1.8), (86.0, -0.2), (96.0, -1.2), (105.0, -1.3)])      # bas de son contre-tranchant


def contour_bai():
    a = [V([R_OEIL * math.cos(t), R_OEIL * math.sin(t)]) for t in np.linspace(math.radians(72), math.radians(310), 15)]
    return direct(propre(bai(np.concatenate([V(a), B_TALON[::-1], simplifier(B_FIL, 0.05, False)[::-1][1:], B_DOS[::-1][1:-1]]))))


def e_bai(y, z):
    u, v = bai_uv(y, z)
    zf, zb = b_fil(u), b_bis(u)
    t = np.clip((v - zf) / np.maximum(zb - zf, 1e-3), 0, 1)
    k = doux(-u, -20.6, -19.2)
    e = np.where((v < zb) & (u > 19.0), (0.35 + (E_BAI - 0.35) * t) * (1 - k) + E_BAI * k, E_BAI)
    zs, zd = b_ctr(u), b_dos(u)
    s = np.clip((v - zs) / np.maximum(zd - zs, 1e-3), 0, 1)
    e = np.where((v > zs) & (u > 62.0), np.minimum(e, E_BAI + (0.9 - E_BAI) * s), e)
    return np.minimum(e, 0.3 + (105.0 - u) * 0.16)


def region_bai(y, z):
    u, v = bai_uv(y, z)
    zf, zb = b_fil(u), b_bis(u)
    r = np.where((v < zb) & (u > 19.6), np.where(v < zf + np.minimum(0.9, 0.3 * (zb - zf)), 1, 2), 0)
    return np.where((v > b_ctr(u)) & (u > 63.0) & (r == 0), 3, r)


R_BAI = float(np.hypot(*(contour_bai() - PIV).T).max())             # rayon balayé
CHAPE = arrondir([(-178.6, 41.0, 1.0), (-177.0, 29.5, 7.4), (-180.5, 22.4, 7.0), (-187.5, 22.4, 7.0), (-191.2, 29.5, 7.4), (-191.4, 41.0, 1.0)], 5)
X_CHAPE = (X_FENTE, 6.9)
R_BOULON_B = 4.5

# ------------------------------------------------------------------ LA CARCASSE
# flanc (les deux côtés) : sous le barillet, le bouclier derrière, la racine de la poignée ; il s'arrête sous le haut de la plaquette
HAUT_CR = courbe([(12.6, 11.5), (14.4, 19.5), (19.0, 27.0), (26.0, 33.6), (34.3, 40.0)], 4)
_sous = HAUT_CR[2:-2] + V([2.0, -2.0])
FLANC_C = np.concatenate([arrondir([(14.4, 11.0, 0.0), (12.6, 4.6, 1.0), (9.0, 2.4, 3.0), (-24.0, 2.4, 9.0), (-42.7, 5.0, 2.0), (-42.7, 23.5, 1.2), (7.9, 23.5, 0.8), (7.9, 79.5, 1.0), (14.8, 79.5, 4.5), (19.4, 64.0, 16.0), (25.0, 54.6, 9.0), (31.4, 48.0, 6.0),
                    (34.6, 41.4, 3.0), (34.6, 37.6, 0.0), (14.4, 11.0, 0.0)], 5)[:-1], _sous[::-1]])
R_BORD = 2.2


def e_flanc(y, z):
    """demi-épaisseur de la carcasse : plate dessous, bombée en bouclier derrière le barillet, resserrée vers la bande du dessus"""
    y, z = np.asarray(y, float), np.asarray(z, float)
    base_ = X_FLANC - 1.9 * doux(z, 62.0, 78.0) - 1.3 * doux(y, 24.0, 36.0)
    Rs = 19.4 - 9.5 * np.clip((y - 11.0) / 11.0, 0, 1.3) ** 1.6
    b = np.sqrt(np.clip(Rs ** 2 - (z - ZC) ** 2, 0, None))
    k = 1.1                                                         # raccord doux
    h = np.clip(0.5 + 0.5 * (b - base_) / k, 0, 1)
    return base_ + (b - base_) * h + k * h * (1 - h)


BANDE = arrondir([(16.6, 71.0, 0.5), (16.6, 82.4, 4.0), (6.0, 83.2, 6.0), (-44.0, 82.5, 9.0), (-57.6, 82.3, 2.0), (-63.0, 83.9, 0.7), (-62.0, 78.0, 3.0), (-58.0, 71.5, 2.0)], 5)      # la bande du dessus ; son bec d'avant = le petit quillon du dos
X_BANDE = 9.4
AME_BAS = arrondir([(7.9, 24.0, 1.0), (7.9, 79.0, 1.0), (13.6, 79.0, 2.0), (13.8, 52.0, 3.0), (11.6, 41.0, 4.0), (13.6, 32.4, 6.0), (20.0, 30.6, 5.0), (29.0, 31.0, 4.0), (27.0, 20.0, 5.0), (15.0, 8.6, 4.0), (10.0, 4.6, 2.0),
                    (4.4, 4.6, 0.0), (4.4, 18.0, 1.0), (-14.6, 18.0, 1.0), (-14.6, 4.6, 0.0), (-42.2, 7.0, 1.0), (-42.2, 22.0, 1.0), (-40.0, 23.2, 0.5)], 4)
# la garde : une plaque en travers, plus large que le canon (plan X, Z)
GARDE = arrondir([(-10.2, 85.4, 3.0), (10.2, 85.4, 3.0), (13.6, 74.0, 8.0), (15.2, 56.0, 30.0), (14.4, 30.0, 20.0), (9.5, 9.0, 8.0), (5.0, 3.0, 3.0), (-5.0, 3.0, 3.0), (-9.5, 9.0, 8.0), (-14.4, 30.0, 20.0), (-15.2, 56.0, 30.0), (-13.6, 74.0, 8.0)], 5)
GARDE_Y = (-57.6, -48.9)
# pontet et son quillon
PONT_EXT = np.concatenate([courbe([(-54.0, 12.0), (-58.6, 4.0), (-63.4, -3.0), (-69.6, -10.6), (-76.2, -17.6)], 5), V([(-77.2, -20.2), (-74.0, -22.6)]),
                           courbe([(-71.4, -21.6), (-66.0, -17.8), (-60.6, -16.6), (-55.6, -19.4), (-47.0, -24.8), (-36.0, -28.0), (-22.0, -28.6), (-8.0, -26.0), (3.0, -20.6), (12.0, -12.4), (18.0, -2.0)], 6)])
PONT_INT = courbe([(-46.0, 9.0), (-49.4, 1.0), (-50.0, -7.0), (-46.6, -14.8), (-39.0, -20.2), (-28.0, -22.8), (-15.0, -22.2), (-4.2, -18.2), (3.4, -12.4), (8.4, -5.4), (10.4, 4.5)], 7)
PONTET = direct(propre(np.concatenate([simplifier(PONT_EXT, 0.07, False), simplifier(PONT_INT, 0.07, False)[::-1]])))

# ------------------------------------------------------------------ LA CROSSE : deux plaquettes galbées comme le manche (élan, creux du doigt, ventre, puis rétréci), la soie d'acier entre elles
DOS_CR = courbe([(34.3, 40.0), (35.4, 30.0), (38.2, 17.0), (42.6, 3.0), (48.8, -14.0), (54.6, -33.0), (59.6, -53.0), (63.4, -73.0), (66.4, -94.0)], 7)
DEV_CR = courbe([(12.6, 11.5), (14.6, 3.0), (19.0, -6.0), (24.4, -14.0), (26.2, -22.0), (25.2, -32.0), (25.2, -44.0), (28.4, -58.0), (34.4, -74.0), (42.4, -93.0)], 7)
PLAQ = direct(propre(np.concatenate([HAUT_CR, DOS_CR[1:], DEV_CR[::-1][:-1]])))
SOIE = None
X_SOIE, X_PL0 = 4.3, 3.6                                            # demi-épaisseur de la soie ; départ des plaquettes (elles s'enfoncent dans la soie)
AXE_CR = V([0.5 * (le_long(DOS_CR, longueur(DOS_CR)[-1] * t) + le_long(DEV_CR, longueur(DEV_CR)[-1] * t)) for t in np.linspace(0, 1, 41)])      # la ligne du milieu


def _abs_cr(y, z):
    """abscisse relative le long de la crosse (0 en haut, 1 au pommeau)"""
    d = AXE_CR[-1] - AXE_CR[4]
    L = np.hypot(*d)
    return ((np.asarray(y, float) - AXE_CR[0, 0]) * d[0] + (np.asarray(z, float) - AXE_CR[0, 1]) * d[1]) / L / (L * 1.1)


_xs, _xe = [-0.2, 0.0, 0.12, 0.26, 0.45, 0.62, 0.82, 1.0, 1.2], [14.2, 14.2, 13.6, 12.4, 14.9, 15.0, 13.2, 12.2, 12.0]


def e_plaq(y, z):
    """bombé de la plaquette : plein au ventre, serré au doigt"""
    s = _abs_cr(y, z)
    c = courbe(list(zip(np.array(_xs) * 40, _xe)), 6)
    return np.interp(s, c[:, 0] / 40, c[:, 1])


def _haut_bord(y, z):
    """hauteur de l'arrondi du bord : doux partout, franc en haut, où la plaquette bute contre la carcasse"""
    d = dist_ligne(y, z, HAUT_CR)
    return 2.6 + 4.2 * doux(d, 1.0, 12.0)


BORD_PL = (lambda y, z: np.minimum(2.8 + 5.2 * doux(dist_ligne(y, z, HAUT_CR), 1.0, 14.0), 0.5 + 0.45 * np.hypot(np.asarray(y) - HAUT_CR[-1, 0], np.asarray(z) - HAUT_CR[-1, 1])), _haut_bord)      # arrondi du bord : jusqu'à 8 mm vers l'intérieur
_b = lambda t: le_long(AXE_CR, longueur(AXE_CR)[-1] * t)
BOULONS = [_b(0.32) + V([0.8, 0.3]), _b(0.77)]
R_BOULON = 5.0
CREUX = (V([15.6, 0.5]), 14.0, 9.5)                                  # le creux du doigt taillé dans la plaquette : centre, demi-longueur (le long de la crosse), demi-largeur
# pommeau : noir, en bec vers l'avant, un téton fileté dessous
POMMEAU = arrondir([(38.8, -90.0, 1.6), (40.4, -97.0, 7.0), (32.4, -106.0, 9.0), (27.6, -115.4, 4.0), (31.4, -121.4, 4.0), (41.0, -119.6, 8.0), (53.0, -112.6, 14.0), (69.6, -108.8, 5.0), (71.0, -101.0, 5.0), (68.8, -89.6, 2.0)], 6)
X_POM = 12.9
_dp = V([0.33, -0.944])
TETON = (V([57.5, -109.5]), _dp / np.hypot(*_dp), 3.5, 8.5)         # origine, direction, rayon, longueur
SOIE = direct(simplifier(decaler(simplifier(PLAQ, 0.15), 0.75), 0.08))

# ------------------------------------------------------------------ LE POINÇON (la marque gravée) : un barillet vu de face, rond à six trous
MARQUE = (V([2.4, 13.2]), 7.0)                                      # sur les deux flancs de la carcasse, sous l'arrière du barillet (là où les vrais revolvers portent leur poinçon)
VIS_C = [(V([27.2, 44.6]), 2.6), (V([-34.5, 13.2]), 2.7)]             # petites vis de la carcasse

# ------------------------------------------------------------------ CHIEN, DÉTENTE (profils, place déjà éprouvée)
CHIEN = [(14.9, 57.4, 0.6), (14.9, 62.6, 0.6), (18.6, 66.6, 2.0), (23.6, 68.8, 3.0), (28.0, 73.4, 5.0), (34.6, 77.4, 4.0), (43.2, 78.6, 0.8), (39.0, 74.2, 5.0), (33.4, 68.6, 5.0), (30.2, 61.0, 6.0), (28.6, 50.0, 6.0), (27.6, 41.0, 6.4),
         (21.0, 34.4, 6.4), (14.6, 41.0, 6.2), (16.6, 52.0, 4.0)]
DETENTE = [(-11.8, 13.5), (-3.0, 13.5), (-3.2, 6.5), (-4.8, -0.5), (-7.0, -7.5), (-10.4, -11.3), (-14.2, -14.3), (-17.0, -13.7), (-16.5, -12.0), (-14.0, -10.6), (-11.8, -7.0), (-10.6, 0.0), (-10.8, 7.0)]
CRETE = [(32.6, 74.4, 1.0), (36.4, 78.3, 1.2), (43.4, 79.0, 0.7), (41.0, 76.0, 1.0), (36.6, 72.0, 1.0)]

# ------------------------------------------------------------------ HAUSSE, GRUE
AILERON = simplifier(arrondir([(-10.0, 81.6, 0.4), (-10.0, 83.6, 0.4), (-2.0, 86.4, 14.0), (5.6, 93.9, 0.8), (11.6, 94.1, 0.8), (13.0, 81.6, 0.4)], 4), 0.06)      # une dent de chaque côté du cran
X_HAUSSE = (4.5, 8.7)
GRUE = arrondir([(-5.0, 52.0, 4.6), (5.0, 52.0, 4.6), (7.4, 42.0, 9.0), (12.0, 33.0, 6.0), (12.0, 8.4, 2.2), (4.6, 8.4, 3.0), (4.0, 24.0, 8.0), (-5.0, 41.0, 4.6)], 5)               # (X, Z)

# ------------------------------------------------------------------ BARILLET : cannelures en goutte, ouvertes vers l'avant
RHO, PROF = 5.6, 3.1                                                # rayon du coup de fraise, profondeur
Y_CAN = -13.5                                                       # fin de la cannelure (centre de la boule)


def r_bar(phi, y):
    """rayon du barillet ; phi = angle depuis le milieu d'une cannelure (radians)"""
    phi, y = np.asarray(phi, float), np.asarray(y, float)
    c = R_BAR + RHO - PROF
    q = np.clip(y - Y_CAN, 0, None)
    r2 = RHO ** 2 - q ** 2 - (c * np.sin(phi)) ** 2
    r = c * np.cos(phi) - np.sqrt(np.clip(r2, 0, None))
    return np.where(r2 > 0, np.minimum(r, R_BAR), R_BAR)


def bord_cannelure(y):
    """demi-angle (radians) du bord de la cannelure à l'abscisse y (0 au bout)"""
    c = R_BAR + RHO - PROF
    q = np.clip(np.asarray(y, float) - Y_CAN, 0, None)
    rr = RHO ** 2 - q ** 2
    k = (c ** 2 + R_BAR ** 2 - rr) / (2 * c * R_BAR)
    return np.arccos(np.clip(k, -1, 1))


Y_BOUT_CAN = Y_CAN + math.sqrt(RHO ** 2 - (RHO - PROF) ** 2)        # où la boule sort du cylindre


def sans_cercle(P, c, r):
    """retire d'un contour direct ce qui est à moins de r de c (la coupe est un arc creux)"""
    P, c = np.asarray(P, float), V(c, float)
    L = longueur(np.concatenate([P, P[:1]]))
    Q = le_long(np.concatenate([P, P[:1]]), np.arange(0, L[-1], 0.4))
    k = np.hypot(*(Q - c).T) < r
    i = int(np.nonzero(~k & np.roll(k, 1))[0][0])
    Q, k = np.roll(Q, -i, 0), np.roll(k, -i)
    Q = Q[~k]
    a, b = Q[-1] - c, Q[0] - c
    ta, tb = math.atan2(a[1], a[0]), math.atan2(b[1], b[0])
    dt = (tb - ta + math.pi) % (2 * math.pi) - math.pi
    arc = [c + r * V([math.cos(ta + dt * q), math.sin(ta + dt * q)]) for q in np.linspace(0, 1, 9)[1:-1]]
    return simplifier(np.concatenate([Q, V(arc)]), 0.08)
