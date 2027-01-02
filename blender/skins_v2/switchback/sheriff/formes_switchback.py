# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff SWITCHBACK : LES FORMES. numpy seul, aucun fichier écrit. Tout en MILLIMÈTRES, dans le plan (Y, Z).
Seule source des contours : le modèle (pieces_switchback.py) et la peinture (peindre_switchback.py) lisent les mêmes fonctions.
L'arme EST le couteau papillon plié à la prise : canon = la lame (dos droit puis creusé, ventre plein, pointe qui remonte = le guidon), crosse = les deux manches
côte à côte avec un vrai jour entre eux. Proportions relevées sur la photo du user : trou du haut à 24 % du manche, rainure de 41 à 85 %, flèche du manche 6,7 %,
largeur de la lame 22 % de sa longueur, grand biseau 42 % de la largeur, contre-tranchant sur les derniers 45 %.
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
X_INT, X_PLAQUE, X_CROSSE = 3.4, 12.0, 13.6                         # flanc intérieur des plaques, flanc de la carcasse, flanc de la crosse
X_AME = 5.0                                                        # demi-épaisseur de l'âme d'acier (elle entre de 1,6 mm dans les plaques)
CH = 1.25                                                          # grand chanfrein des plaques


# ------------------------------------------------------------------ LE MANCHE (crosse ET bras articulés) : une seule forme, celle de la photo
def manche(axe, w, R0, R1, trou, trou_bout, pil=(0.415, 0.845), lp=0.56, bec=1, n_arc=14, tol=0.09):
    """axe = ligne du centre de la vis au centre du trou du bout. w = demi-largeur du corps. R0 = oeil de la vis, R1 = bout rond.
    bec = côté (+1 / -1) où l'oeil déborde et où le manche se creuse juste après. Rend contour, trous, rainure (dehors, dedans)."""
    A = le_long(V(axe, float), np.linspace(0, longueur(V(axe, float))[-1], 81))
    L = longueur(A)[-1]
    T = np.gradient(A, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    s = np.linspace(0, L, 81)
    at = lambda q, h: V([np.interp(q, s, A[:, k]) + h * np.interp(q, s, N[:, k]) for k in (0, 1)]).T
    t0, n0 = T[0], N[0]
    t1, n1 = T[-1], N[-1]
    R = lambda a: A[0] + R0 * (t0 * math.cos(a) + n0 * math.sin(a))
    # largeur : du bord de l'oeil vers le corps, puis vers le bout
    def bord(sg):
        creux = sg == bec
        d0 = R0 * (0.74 if creux else 0.12)
        h0 = math.sqrt(R0 ** 2 - d0 ** 2)
        if creux:
            pts = [(d0, h0), (d0 + 0.22 * R0, w * 0.80), (R0 * 1.42, w * 0.80), (R0 * 1.95, w * 0.98), (R0 * 2.5, w), (L * 0.60, w), (L * 0.90, (w + R1) / 2), (L, R1)]
        else:
            pts = [(d0, h0), (R0 * 0.9, (R0 + w) / 2 + 0.2), (R0 * 1.9, w), (L * 0.60, w), (L * 0.90, (w + R1) / 2), (L, R1)]
        c = courbe(pts, 10)
        return at(c[:, 0], sg * c[:, 1]), math.atan2(h0, d0)
    haut, a_h = bord(1)
    bas, a_b = bord(-1)
    oeil = [R(a) for a in np.linspace(2 * math.pi - a_b, a_h, n_arc + 8)][1:-1]
    bout = [A[-1] + R1 * (t1 * math.sin(a) + n1 * math.cos(a)) for a in np.linspace(0, math.pi, n_arc)][1:-1]
    C = direct(simplifier(propre(np.concatenate([V(oeil), haut, V(bout), bas[::-1]])), tol))
    a, b = pil[0] * L, pil[1] * L
    def pilule(r):
        q = np.linspace(a, b, 15)
        h, g = at(q, r), at(q, -r)
        pa, pb = at(V([a]), 0)[0], at(V([b]), 0)[0]
        ta, na = [V([np.interp(a, s, X[:, k]) for k in (0, 1)]) for X in (T, N)]
        tb, nb = [V([np.interp(b, s, X[:, k]) for k in (0, 1)]) for X in (T, N)]
        ar = lambda p, t, n, sg: [p + r * (t * sg * math.sin(x) + n * math.cos(x)) for x in np.linspace(0, math.pi, 9)][1:-1]
        return direct(simplifier(np.concatenate([h, V(ar(pb, tb, nb, 1)), g[::-1], V(ar(pa, ta, na, -1))[::-1]]), 0.05))
    re = w * lp
    d = dict(contour=C, axe=A, L=L, w=w, R0=R0, R1=R1, vis=A[0], bout=A[-1], trou=at(V([0.238 * L]), 0)[0], r_trou=trou, r_bout=trou_bout, pilule=pilule(re), ilot=pilule(re - 2.0), re=re, pil=(a, b))
    return d


# ------------------------------------------------------------------ LES BRAS : couchés le long du canon, vis vers l'avant
PIV = V([-159.0, 65.5])
_fin = V([-66.5, 62.0])
def _arc(a, b, fl, n=41):
    """arc de parabole de a à b, flèche fl du côté de la normale (gauche de a -> b)"""
    t = np.linspace(0, 1, n)[:, None]
    d = b - a
    nn = V([-d[1], d[0]]) / np.linalg.norm(d)
    return a + d * t + nn * (4 * t * (1 - t)) * fl


M_BRAS = manche(_arc(PIV, _fin, 5.6), 8.3, 10.2, 8.3, 4.1, 4.5, bec=-1)
X_BR0, X_BR1 = 10.4, 16.6                                          # un bras occupe 10,4 < |x| < 16,6
R_TOUR = float(np.hypot(*(M_BRAS["contour"] - PIV).T).max())       # rayon balayé

# ------------------------------------------------------------------ LA CROSSE : les deux manches refermés, et le jour entre eux
W_CR, JOUR = 8.7, 3.4
AXE_AR = courbe([(21.0, 41.0), (34.0, 18.0), (46.5, -8.0), (56.5, -38.0), (62.0, -71.0), (63.0, -108.0)], 14)      # le premier point est l'axe du chien
def _parallele(P, d, a, b):
    """la ligne parallèle à P, d mm vers l'avant, de l'abscisse a à L - b"""
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    Q = P - np.stack([-T[:, 1], T[:, 0]], 1) * d
    return le_long(Q, np.linspace(a, longueur(Q)[-1] - b, 61))


M_AR = manche(AXE_AR, W_CR, 11.4, 9.0, 4.3, 4.8, bec=-1, tol=0.14)
M_AV = manche(_parallele(AXE_AR, 2 * W_CR + JOUR, 17.0, 8.0), W_CR, 10.6, 8.8, 4.3, 4.8, bec=-1, tol=0.14)
_q = le_long(AXE_AR, V([longueur(AXE_AR)[-1] * 0.90]))[0]
VERROU = arrondir([(_q[0] - 15.5, _q[1] + 4.2, 1.2), (_q[0] - 15.5, _q[1] - 1.4, 1.2), (_q[0] - 5.0, _q[1] - 2.2, 1.2), (_q[0] - 5.0, _q[1] + 3.4, 1.2)], 3)     # la petite barre d'acier qui tient les deux manches

# ------------------------------------------------------------------ LA LAME (canon)
DOS_L = np.concatenate([courbe([(-49.6, 76.5), (-70.0, 75.6), (-100.0, 75.2), (-130.0, 76.6), (-152.0, 79.2), (-168.0, 81.6)], 6),
                        courbe([(-168.0, 81.6), (-177.0, 78.0), (-188.0, 75.6), (-200.0, 74.8), (-211.0, 75.6), (-221.0, 78.0), (-230.0, 81.8), (-237.0, 86.2), (-242.0, VISEE)], 6)[1:]])
COIN = V([-168.0, 81.6])                                           # l'angle du dos : là commence le contre-tranchant
VENTRE = courbe([(-242.0, VISEE), (-241.6, 83.0), (-239.0, 74.0), (-234.4, 64.5), (-227.8, 55.5), (-218.5, 46.8), (-205.5, 38.8), (-189.0, 32.2), (-170.0, 27.4), (-150.0, 24.4), (-128.0, 23.2), (-106.0, 24.0),
                 (-86.0, 26.4), (-66.0, 29.6), (-49.6, 32.4)], 6)
BISEAU = courbe([(-242.0, VISEE), (-238.0, 82.8), (-231.4, 74.6), (-222.6, 66.8), (-211.0, 59.4), (-197.0, 53.0), (-182.0, 48.2), (-165.0, 45.0), (-145.0, 43.4), (-122.0, 43.0), (-100.0, 43.8), (-80.0, 45.6), (-49.6, 48.8)], 6)
CONTRE = courbe([(-168.0, 81.4), (-178.0, 75.4), (-190.0, 71.4), (-201.0, 69.9), (-212.0, 70.6), (-222.0, 73.4), (-231.0, 78.6), (-238.0, 85.2), (-242.0, VISEE)], 6)
ENCOCHES = [((-98.0, 23.6), 7.4), ((-82.6, 27.2), 7.0)]
GOUJON, R_GOUJON = V([-86.0, 44.6]), 4.2
E_LAME, E_FIL, E_CONTRE = 6.2, 0.45, 1.25                          # demi-épaisseurs : plat, fil, crête du contre-tranchant
EPERON = [(-70.0, 30.0), (-68.2, 21.0), (-66.6, 14.0), (-66.4, 9.0), (-67.6, 4.4), (-63.4, 7.2), (-59.6, 12.4), (-56.4, 19.0), (-54.0, 26.0)]


def contour_lame():
    """dehors de la lame, encoches comprises (sens direct)"""
    L = longueur(VENTRE)
    v = le_long(VENTRE, np.arange(0, L[-1], 0.5))
    out, i = [], 0
    k = np.zeros(len(v), int)
    for j, (c, r) in enumerate(ENCOCHES):
        k[np.hypot(*(v - c).T) < r] = j + 1
    while i < len(v):
        if k[i] == 0:
            out.append(v[i]); i += 1
            continue
        j = k[i]
        c, r = ENCOCHES[j - 1]
        d = i
        while i < len(v) and k[i] == j:
            i += 1
        a, b = v[d] - c, v[i - 1] - c
        ta, tb = math.atan2(a[1], a[0]), math.atan2(b[1], b[0])
        dt = -((ta - tb) % (2 * math.pi))                          # de l'avant vers l'arrière en passant par le haut
        out += [V(c) + r * V([math.cos(ta + dt * q), math.sin(ta + dt * q)]) for q in np.linspace(0, 1, 15)]
    b = simplifier(V(out), 0.06, False)
    # le logement du canon : la lame est fendue dans l'épaisseur du tube (caché), pour que l'âme soit un vrai trou
    zi, yi = le_long(VENTRE, np.arange(0, L[-1], 0.05)).T[::-1]
    y_ = lambda z: float(yi[int(np.argmin(np.abs(zi - z) + 1e3 * (yi > -200)))])
    k = (b[:, 1] > ZB - 7.2) & (b[:, 1] < ZB + 7.2) & (b[:, 0] < -200)
    i0, i1 = np.nonzero(k)[0][[0, -1]]
    b = np.concatenate([b[:i0], V([[y_(ZB + 7.0), ZB + 7.0], [-204.0, ZB + 7.0], [-204.0, ZB - 7.0], [y_(ZB - 7.0), ZB - 7.0]]), b[i1 + 1:]])
    h = simplifier(DOS_L, 0.05, False)
    return direct(propre(np.concatenate([h, b[1:]])))


L_FIL = 2.1                                                        # largeur du fil poli
E_FIL2 = 1.9                                                       # demi-épaisseur en haut du fil
I_COIN = int(np.argmin(np.hypot(*(DOS_L - COIN).T)))
CH_DOS = 1.0


def e_lame(y, z):
    """demi-épaisseur de la lame au point (y, z)"""
    y, z = np.asarray(y, float), np.asarray(z, float)
    dv, db = dist_ligne(y, z, VENTRE), dist_ligne(y, z, BISEAU)
    sous = dedans(y, z, np.concatenate([VENTRE, BISEAU[::-1]])) | (dv < 0.08)
    lar = np.maximum(dv + db, 1e-3)
    lf = np.minimum(L_FIL, 0.34 * lar)
    b = np.where(dv < lf, E_FIL + (E_FIL2 - E_FIL) * dv / lf, E_FIL2 + (E_LAME - E_FIL2) * (dv - lf) / np.maximum(lar - lf, 1e-3))
    e = np.where(sous, b, E_LAME)
    D = DOS_L[I_COIN:]
    dd, dc = dist_ligne(y, z, D), dist_ligne(y, z, CONTRE)
    sur = (dedans(y, z, np.concatenate([D, CONTRE[::-1]])) | (dd < 0.08)) & (dv > 0.1)
    e = np.where(sur, E_CONTRE + (E_LAME - E_CONTRE) * dd / np.maximum(dd + dc, 1e-3), e)
    e = np.minimum(e, E_LAME - CH_DOS + dist_ligne(y, z, DOS_L[:I_COIN + 1]))
    p = doux(z, 68.0, 82.0) * doux(-y, 214.0, 230.0)                # la pointe s'amincit : c'est le guidon
    return np.minimum(e, E_LAME + (1.8 - E_LAME) * p)


R_TUBE, R_AME = 9.8, 5.7                                           # le canon : un vrai tube, du barillet à la bouche, dans l'axe de la chambre du haut ; la lame l'habille

# ------------------------------------------------------------------ LA CARCASSE
# plaque du flanc, derrière et sous le barillet
PL_AR = arrondir([(7.8, 24.0, 2.0), (7.8, 79.0, 2.5), (14.6, 79.0, 5.0), (19.6, 62.0, 20.0), (27.6, 49.0, 6.0), (29.0, 38.0, 6.0), (26.4, 24.0, 6.0), (17.0, 8.0, 5.0), (12.0, 3.4, 5.0),
                  (-24.0, 3.4, 10.0), (-42.6, 6.0, 2.0), (-42.6, 24.0, 2.0)], 6)
# plaque du flanc droit : la même, plus le montant d'avant
PL_AV_G = arrondir([(-48.6, 77.6, 3.6), (-56.2, 77.6, 3.6), (-56.2, 5.6, 3.6), (-48.6, 5.6, 3.6)], 6)
PL_AV_D = arrondir([(-48.8, 77.0, 2.0), (-56.2, 77.0, 9.0), (-56.2, 9.0, 9.0), (-43.0, 6.2, 0.0), (-40.0, 6.0, 0.0), (-40.0, 23.4, 1.0), (-46.6, 23.8, 2.0), (-48.8, 27.0, 2.0)], 6)
# l'oeil posé sur la racine de la lame (comme le manche sur le talon de la photo), |x| < 9,8 : il passe SOUS les bras
def _oeil(c, R, a, w):
    """rond de centre c, prolongé jusqu'en a par une patte de demi-largeur w (sa fin se cache sous le montant d'avant : rien ne dépasse vers le barillet)"""
    c, a = V(c, float), V(a, float)
    L = float(np.hypot(*(a - c)))
    t = (a - c) / L
    n = V([-t[1], t[0]])
    b = math.acos(w / R * 0.98)
    C = [c + R * (-t * math.cos(x) + n * math.sin(x)) for x in np.linspace(-math.pi + 0.95, math.pi - 0.95, 22)]
    return dict(contour=direct(simplifier(V(C + [a + n * w, a - n * w]), 0.10)), vis=c, axe=V([c + (a - c) * q for q in np.linspace(0, 1, 9)]))


OEIL = _oeil((-62.5, 29.5), 10.0, (-54.2, 25.5), 7.2)
X_OEIL = 9.7
# la bande du dessus : l'âme de la carcasse, percée, qui s'avance sur le dos de la lame
BANDE = arrondir([(15.2, 70.4, 0.5), (15.2, 82.6, 3.5), (3.0, 82.8, 6.0), (-46.0, 82.4, 30.0), (-76.0, 80.4, 5.4), (-76.0, 69.8, 5.3), (-58.0, 70.4, 4.0)], 6)
TROUS_BANDE = [(-31.5, 76.2, 3.2), (-17.5, 76.3, 3.2), (-3.5, 76.4, 3.2)]
X_BANDE = 9.6
# l'âme d'acier derrière et dessous
AME_BAS = arrondir([(7.9, 24.0, 1.0), (7.9, 79.0, 1.0), (13.6, 79.0, 2.0), (13.8, 52.0, 3.0), (11.6, 41.0, 4.0), (13.6, 32.4, 6.0), (20.0, 30.6, 5.0), (27.0, 30.0, 4.0), (26.0, 20.0, 5.0), (15.0, 8.6, 4.0), (10.0, 5.0, 2.0),
                    (4.4, 5.0, 0.0), (4.4, 18.0, 1.0), (-14.6, 18.0, 1.0), (-14.6, 5.2, 0.0), (-42.4, 7.4, 1.0), (-42.4, 22.0, 1.0), (-40.0, 24.0, 0.5)], 5)
AME_AV = arrondir([(-48.9, 79.0, 1.0), (-55.4, 79.0, 2.0), (-55.4, 8.0, 2.0), (-48.9, 7.0, 1.0)], 4)
PONT_EXT = courbe([(-53.0, 12.0), (-57.4, 2.0), (-58.0, -9.0), (-53.0, -19.6), (-43.0, -26.2), (-29.0, -28.6), (-14.0, -27.4), (-1.0, -23.0), (8.0, -16.4), (14.6, -8.6), (17.4, -1.0)], 8)
PONT_INT = courbe([(-46.0, 9.0), (-48.6, 2.0), (-49.2, -7.0), (-46.0, -15.2), (-39.0, -20.4), (-28.0, -22.8), (-15.0, -22.2), (-4.2, -18.2), (3.4, -12.4), (8.4, -5.4), (10.4, 4.5)], 8)
PONTET = direct(propre(np.concatenate([simplifier(PONT_EXT, 0.07, False), simplifier(PONT_INT, 0.07, False)[::-1]])))
TROU_PONT = (-53.6, -5.6, 2.3)

def _pilule_droite(a, b, r, n=9):
    """pilule droite de a à b (centres des bouts)"""
    a, b = V(a, float), V(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    m = V([-t[1], t[0]])
    w = np.linspace(0, math.pi, n)
    return direct(np.concatenate([[b + r * (t * math.sin(x) + m * math.cos(x)) for x in w], [a - r * (t * math.sin(x) + m * math.cos(x)) for x in w]]))


PIL_BAS = (_pilule_droite((-35.5, 13.9), (-13.5, 13.9), 5.0), _pilule_droite((-35.5, 13.9), (-13.5, 13.9), 3.0))      # sous le barillet : la même rainure que les manches

# ------------------------------------------------------------------ CHIEN, DÉTENTE (profils)
CHIEN = [(14.9, 57.4, 0.6), (14.9, 62.6, 0.6), (18.6, 66.6, 2.0), (23.6, 68.8, 3.0), (28.0, 73.4, 5.0), (34.6, 77.4, 4.0), (43.2, 78.6, 0.8), (39.0, 74.2, 5.0), (33.4, 68.6, 5.0), (30.2, 61.0, 6.0), (28.6, 50.0, 6.0), (27.6, 41.0, 6.4),
         (21.0, 34.4, 6.4), (14.6, 41.0, 6.2), (16.6, 52.0, 4.0)]
DETENTE = [(-11.8, 13.5), (-3.0, 13.5), (-3.2, 6.5), (-4.8, -0.5), (-7.0, -7.5), (-10.4, -11.3), (-14.2, -14.3), (-17.0, -13.7), (-16.5, -12.0), (-14.0, -10.6), (-11.8, -7.0), (-10.6, 0.0), (-10.8, 7.0)]
CRETE = [(32.6, 74.4, 1.0), (36.4, 78.3, 1.2), (43.4, 79.0, 0.7), (41.0, 76.0, 1.0), (36.6, 72.0, 1.0)]

# ------------------------------------------------------------------ VIS, HAUSSE, GRUE
R_VIS, R_LOG = 5.9, 7.5                                            # grande vis six pans et son logement
R_VIS2, R_LOG2 = 5.3, 6.4
AILERON = arrondir([(-15.0, 80.6, 0.4), (-15.0, 82.9, 0.6), (-6.0, 83.8, 30.0), (3.0, 87.6, 22.0), (8.6, 94.0, 1.6), (12.6, 94.2, 1.2), (12.6, 80.6, 0.4)], 5)      # (Y, Z) : les deux oreilles de la hausse, en aileron, la courbe de la lame
X_HAUSSE = (4.6, 9.2)
TROU_HAUSSE = (8.0, 88.2, 2.1)
GRUE = arrondir([(-5.0, 52.0, 4.6), (5.0, 52.0, 4.6), (7.4, 42.0, 9.0), (12.0, 33.0, 6.0), (12.0, 8.4, 2.2), (4.6, 8.4, 3.0), (4.0, 24.0, 8.0), (-5.0, 41.0, 4.6)], 5)               # (X, Z)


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
