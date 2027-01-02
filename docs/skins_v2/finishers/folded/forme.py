# -*- coding: utf-8 -*-
"""
Les formes du SWITCHBACK en géant, communes aux deux finishers (FOLDED : les deux manches ; FANNED OUT : les neuf lames). Python et numpy seulement :
l'aperçu (etude/apercu.py) et la fabrique des FBX (objets.py) lisent les mêmes maillages.
Contours relevés au pixel sur la référence du user (redressée, lame vers la gauche) ; les manches sont élargis (x 1,7) pour qu'une personne tienne dedans.
Repère du JEU : x = la droite du tueur, y = le haut, z = vers le tueur. 1 = 1 stud.
Les couleurs de sommet sont des gris (albédo relatif) : le code du jeu pose la teinte.
"""
import math
import numpy as np

PI = math.pi


# ------------------------------------------------------------------ un maillage : des triangles, un gris par coin, lisse ou à facettes
class Lot:
    def __init__(s):
        s.T, s.C, s.L = [], [], []

    def tri(s, a, b, c, g, lisse=False):
        s.T.append((a, b, c))
        s.C.append(tuple(g) if isinstance(g, (list, tuple)) else (g, g, g))
        s.L.append(lisse)

    def quad(s, a, b, c, d, g, lisse=False):
        g = tuple(g) if isinstance(g, (list, tuple)) else (g,) * 4
        s.tri(a, b, c, (g[0], g[1], g[2]), lisse)
        s.tri(a, c, d, (g[0], g[2], g[3]), lisse)

    def anneau(s, A, B, ga, gb, lisse=False, ferme=True):
        """la peau entre deux boucles de même longueur (A puis B) ; la normale sort à droite quand on suit A avec B devant soi"""
        n = len(A)
        for i in range(n if ferme else n - 1):
            j = (i + 1) % n
            f = lambda g, k: g[k] if isinstance(g, (list, tuple, np.ndarray)) else g
            s.quad(A[i], A[j], B[j], B[i], (f(ga, i), f(ga, j), f(gb, j), f(gb, i)), lisse)

    def plus(s, o, M=None):
        for (a, b, c), g, l in zip(o.T, o.C, o.L):
            q = [tuple(M @ np.array([*p, 1.0]))[:3] for p in (a, b, c)] if M is not None else (a, b, c)
            s.T.append(tuple(q))
            s.C.append(g)
            s.L.append(l)
        return s

    def tableaux(s):
        """-> sommets (n, 3, 3), gris (n, 3), normales par coin (n, 3, 3) : lissées seulement entre faces lisses (angle < 50 degrés)"""
        V, G = np.array(s.T, float), np.array(s.C, float)
        n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])
        aire = np.linalg.norm(n, axis=1)
        ok = aire > 1e-9
        V, G, n, aire = V[ok], G[ok], n[ok], aire[ok]
        L = np.array(s.L)[ok]
        u = n / aire[:, None]
        N = np.repeat(u[:, None], 3, 1)
        cle = {}
        for i in np.flatnonzero(L):
            for k in range(3):
                cle.setdefault(tuple(np.round(V[i, k], 4)), []).append((i, k))
        for l in cle.values():
            I = np.array([i for i, _ in l])
            for i, k in l:
                w = (u[I] @ u[i]) > .64
                m = n[I[w]].sum(0)
                N[i, k] = m / max(np.linalg.norm(m), 1e-9)
        return V, G, N


# ------------------------------------------------------------------ géométrie plane
def aire(P):
    P = np.asarray(P)
    Q = np.roll(P, -1, 0)
    return float((P[:, 0] * Q[:, 1] - Q[:, 0] * P[:, 1]).sum() / 2)


def direct(P, s=1):
    return list(P) if aire(P) * s > 0 else list(P)[::-1]


def _croix(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def remplir(contour, trous=()):
    """triangles (sens direct) d'un polygone à trous, par oreilles ; chaque trou est relié au contour par une coupure"""
    P = [tuple(p) for p in direct(contour)]

    def coupe(a, b, c, d):
        return _croix(a, b, c) * _croix(a, b, d) < -1e-14 and _croix(c, d, a) * _croix(c, d, b) < -1e-14
    restants = [[tuple(p) for p in direct(t, -1)] for t in trous]
    restants.sort(key=lambda t: -max(p[1] for p in t))
    while restants:
        t = restants.pop(0)
        best = None
        for i, a in enumerate(P):
            for j, b in enumerate(t):
                d = math.dist(a, b)
                if best and d >= best[0]:
                    continue
                if any(coupe(a, b, P[k - 1], P[k]) for k in range(len(P))) or any(coupe(a, b, q[k - 1], q[k]) for q in [t] + restants for k in range(len(q))):
                    continue
                # la coupure doit partir vers l'intérieur
                p0, p1 = P[i - 1], P[(i + 1) % len(P)]
                dedans = (_croix(a, p1, b) > 0 and _croix(p0, a, b) > 0) if _croix(p0, a, p1) > 0 else not (_croix(a, p1, b) < 0 and _croix(p0, a, b) < 0)
                if dedans:
                    best = (d, i, j)
        _, i, j = best
        P = P[:i + 1] + t[j:] + t[:j + 1] + P[i:]
    I, T = list(range(len(P))), []
    garde = 0
    while len(I) > 3 and garde < 20000:
        mieux = None
        for k in range(len(I)):
            garde += 1
            a, b, c = P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]]
            x = _croix(a, b, c)
            if x <= 1e-12:
                continue
            if any(_croix(a, b, q) > -1e-12 and _croix(b, c, q) > -1e-12 and _croix(c, a, q) > -1e-12 for q in (P[m] for m in I) if q not in (a, b, c)):
                continue
            l = [math.dist(a, b), math.dist(b, c), math.dist(c, a)]
            note = x / (max(l) ** 2)                       # (les oreilles les plus rondes d'abord : pas d'aiguilles)
            if mieux is None or note > mieux[0]:
                mieux = (note, k)
        if mieux is None:
            k = min(range(len(I)), key=lambda k: abs(_croix(P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]])))
            I.pop(k)
            continue
        k = mieux[1]
        T.append((P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]]))
        I.pop(k)
    if len(I) == 3:
        T.append(tuple(P[i] for i in I))
    return T


def decaler(P, d):
    """le contour rentré de d (sens direct), à sommets égaux"""
    P = np.array(direct(P), float)
    a, b = np.roll(P, 1, 0), np.roll(P, -1, 0)
    u, v = P - a, b - P
    u /= np.maximum(np.linalg.norm(u, axis=1), 1e-9)[:, None]
    v /= np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
    nu, nv = np.stack([-u[:, 1], u[:, 0]], 1), np.stack([-v[:, 1], v[:, 0]], 1)
    m = nu + nv
    m /= np.maximum((m * nu).sum(1), .55 * np.linalg.norm(m, axis=1))[:, None]
    return [tuple(p) for p in P + m * d]


def cercle(x, y, r, n, a0=0.0):
    return [(x + r * math.cos(a0 + 2 * PI * i / n), y + r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]


def arc(x, y, r, a, b, n):
    return [(x + r * math.cos(a + (b - a) * i / n), y + r * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]


def interp(x, X, Y):
    """courbe douce par des points (Hermite monotone simple)"""
    X, Y = np.array(X, float), np.array(Y, float)
    m = np.gradient(Y, X)
    i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2)
    h = X[i + 1] - X[i]
    t = np.clip((np.asarray(x, float) - X[i]) / h, 0, 1)
    return (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (-2 * t ** 3 + 3 * t ** 2) * Y[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1]


# ------------------------------------------------------------------ LE MANCHE : le pivot en (0, 0), il monte (fermé) ; sa bosse est à gauche
L = 5.80                                    # du pivot au trou du bout
H = .43                                     # demi-largeur
RT = .46                                    # rayon de la tête, autour du pivot
ZP = (.34, .60)                             # les deux plaques : du dedans au dehors (z)
PIVOT = (.50, .25)                          # les deux axes : (-.50, +.25) à gauche, (+.50, -.25) à droite
CH = .055                                   # chanfrein
AXE = ([0, .55, 1.72, 3.28, 4.66, 5.80], [.06, .10, .19, .26, .12, -.20])   # la ligne du milieu : (le long, la bosse)


def milieu(u):
    return float(interp(u, *AXE))


def sur(u, v):
    """un point du manche : u le long, v à gauche de la ligne du milieu (perpendiculaire) -> (x, y)"""
    e = .01
    c, t = milieu(u), (milieu(min(u + e, L)) - milieu(max(u - e, 0))) / (min(u + e, L) - max(u - e, 0))
    n = math.hypot(1, t)
    return (-(c + v / n), u - v * t / n)


def contour_manche():
    G = [sur(u, H) for u in np.linspace(.42, L, 13)]          # le côté gauche, de bas en haut
    D = [sur(u, -H) for u in np.linspace(L, .98, 12)]         # le côté droit, de haut en bas
    x, y = sur(L, 0)
    a0, a1 = math.atan2(G[-1][1] - y, G[-1][0] - x), math.atan2(D[0][1] - y, D[0][0] - x)
    bout = arc(x, y, H, a0, a1 if a1 < a0 else a1 - 2 * PI, 10)[1:-1]
    # le crochet sous la tête, puis la tête
    h = (RT * math.cos(.42), RT * math.sin(.42))
    c = (D[-1][0], .58)
    crochet = [tuple((1 - t) ** 2 * np.array(D[-1]) + 2 * t * (1 - t) * np.array(c) + t * t * np.array(h)) for t in (.3, .55, .8)]
    tete = arc(0, 0, RT, .42, -PI * 1.02, 14)
    return direct(G + bout + D + crochet + tete)


TROU1 = (1.37, .0, .170)                    # le long, de côté, rayon
TROU2 = (L, .0, .215)
PILULE = (2.28, 4.95, .215)                 # de, à, demi-largeur (le bord du dehors) ; le sillon fait .085


def pilule(r):
    a, b, R = PILULE
    a, b = a + R, b - R
    U = np.linspace(a, b, 7)
    P = [sur(u, r) for u in U]
    x, y = sur(b, 0)
    q = sur(b, r)
    t = math.atan2(q[1] - y, q[0] - x)
    P += arc(x, y, r, t, t - PI, 6)[1:-1]
    P += [sur(u, -r) for u in U[::-1]]
    x, y = sur(a, 0)
    q = sur(a, -r)
    t = math.atan2(q[1] - y, q[0] - x)
    P += arc(x, y, r, t, t - PI, 6)[1:-1]
    return direct(P)


def face_manche(x, y):
    """la satinure : un dégradé le long du manche, comme un reflet de ciel couché dessus"""
    return .70 + .07 * math.exp(-((y - 4.3) / .9) ** 2) - .05 * math.exp(-((y - .2) / .6) ** 2)


def manche(cote):
    """cote = -1 : celui de gauche (fermé) ; +1 : celui de droite. Le dos du U est vers le dehors. -> { Manche, Rainure, Vis, Laiton }"""
    M, R, V, B = Lot(), Lot(), Lot(), Lot()
    C = contour_manche()
    n1, n2 = 12, 14
    c1, c2 = sur(TROU1[0], 0), sur(TROU2[0], 0)
    T1, T2 = direct(cercle(*c1, TROU1[2], n1), -1), direct(cercle(*c2, TROU2[2], n2), -1)
    PE, PI_ = pilule(PILULE[2]), pilule(PILULE[2] - .095)
    CI = decaler(C, CH)
    creux = .05
    for s in (-1, 1):                       # s = 1 : la plaque de devant (vers le tueur)
        zd, zi = s * ZP[1], s * ZP[0]
        w = lambda P, z: [(x, y, z) for x, y in P]

        def faces(tris, z, g, dehors):
            for a, b, c in tris:            # (sens direct = normale vers +z)
                q = [(*p, z) for p in (a, b, c)]
                if (dehors > 0) != True:
                    q = q[::-1]
                M.tri(*q, [g(p[0], p[1]) for p in q])
        ch = lambda P, d: decaler(P, d)
        # les bords des trous : un petit chanfrein clair
        T1e, T2e = [tuple(np.array(c1) + (np.array(p) - c1) * (1 + .045 / TROU1[2])) for p in T1], [tuple(np.array(c2) + (np.array(p) - c2) * (1 + .045 / TROU2[2])) for p in T2]
        faces(remplir(CI, [T1e, T2e, PE]), zd, face_manche, s)
        faces(remplir(PI_), zd, lambda x, y: face_manche(x, y) + .03, s)

        def peau(A, zA, B, zB, gA, gB, lisse=False):  # A, B : boucles directes ; la normale vers le dehors du contour
            a, b = w(A, zA), w(B, zB)
            if (zB > zA) == (s > 0) if zA != zB else s > 0:
                pass
            M.anneau(a, b, gA, gB, lisse) if s > 0 else M.anneau(b, a, gB, gA, lisse)
        # la tranche (du dedans au dehors) puis le chanfrein clair
        peau(C, zi, C, zd - s * CH, .50, .62)
        peau(C, zd - s * CH, CI, zd, 1.0, .98)
        for T, Te, c, r in ((T1, T1e, c1, TROU1[2]), (T2, T2e, c2, TROU2[2])):
            peau(T, zi, T, zd - s * .045, .26, .42, True)
            peau(T, zd - s * .045, Te, zd, .95, .95)
        # la rainure : deux petits murs dans la masse, un fond sombre à part
        peau(direct(PE, -1), zd - s * creux, direct(PE, -1), zd, .40, .62)
        peau(PI_, zd - s * creux, PI_, zd, .40, .80)
        a, b = w(PE, zd - s * creux), w(PI_, zd - s * creux)
        n = len(PE)
        for i in range(n):
            j = (i + 1) % n
            q = (a[i], a[j], b[j], b[i])
            R.quad(*(q if s > 0 else q[::-1]), .9)
        # le dedans du U
        faces(remplir(C, [T1, T2]), zi, lambda x, y: .34, -s)
        # la vis six pans au pivot, et sa bague de laiton
        for r0, r1, z0, z1, g0, g1, lot in ((.345, .345, 0, .035, .7, .9, B), (.345, .30, .035, .035, 1, 1, B), (.285, .275, .0, .085, .55, .8, V), (.275, .245, .085, .105, 1, 1, V)):
            a, b = w(cercle(0, 0, r0, 18), zd + s * z0), w(cercle(0, 0, r1, 18), zd + s * z1)
            lot.anneau(a, b, g0, g1) if s > 0 else lot.anneau(b, a, g1, g0)
        a = cercle(0, 0, .245, 18)
        hexa = cercle(0, 0, .135, 6, .2)
        for t in remplir(a, [hexa]):
            q = [(*p, zd + s * .105) for p in t]
            V.tri(*(q if s > 0 else q[::-1]), .80)
        a, b = w(direct(hexa, -1), zd + s * .02), w(direct(hexa, -1), zd + s * .105)
        V.anneau(a, b, .12, .30) if s > 0 else V.anneau(b, a, .30, .12)
        for t in remplir(hexa):
            q = [(*p, zd + s * .02) for p in t]
            V.tri(*(q if s > 0 else q[::-1]), .10)
    # le dos du U : une barre pleine entre les deux plaques, du côté du dehors
    U = np.linspace(.75, L - .35, 9)
    v0, v1 = -cote * (H - .03), -cote * (H - .17)
    A = [sur(u, v0) for u in U]
    Bc = [sur(u, v1) for u in U]
    P = direct(A + Bc[::-1])
    z0, z1 = -ZP[0], ZP[0]
    M.anneau([(x, y, z0) for x, y in P], [(x, y, z1) for x, y in P], .46, .46)
    return {"Manche": M, "Rainure": R, "Vis": V, "Laiton": B}


# ------------------------------------------------------------------ LA LAME (contours en pixels de la référence redressée ; la pointe à gauche)
DOS = [(98, 404), (148, 415), (206, 425), (264, 428), (320, 427), (390, 418), (460, 404), (550, 378), (600, 358), (644, 340), (690, 350), (760, 362), (868, 369), (954, 366), (1030, 355), (1128, 334), (1198, 307),
       (1216, 320), (1242, 334), (1272, 339), (1306, 334), (1335, 318), (1420, 352)]
FIL = [(98, 406), (124, 438), (154, 466), (190, 496), (228, 524), (284, 555), (352, 581), (434, 605), (520, 621), (620, 631), (740, 635), (860, 628), (980, 614), (1078, 599), (1090, 592), (1096, 572), (1108, 557), (1126, 550), (1144, 553), (1160, 565),
       (1174, 581), (1180, 566), (1190, 543), (1208, 534), (1230, 534), (1247, 544), (1262, 561), (1335, 541), (1420, 508)]
BISEAU = [(98, 405), (150, 444), (247, 488), (345, 517), (460, 531), (640, 536), (800, 531), (977, 517), (1149, 486), (1250, 462), (1335, 452)]   # le haut du grand biseau sombre
CONTRE = [(98, 405), (172, 442), (264, 473), (380, 458), (483, 425), (575, 380), (644, 341)]   # le bas du contre-tranchant clair
GOUJON = (1210, 392, 27)


def courbe_x(P):
    X, Y = np.array([p[0] for p in P], float), np.array([p[1] for p in P], float)
    return lambda x: np.interp(x, X, Y)


S = 6.6 / 1382                              # pixels -> studs : du pivot (1480, 430) à la pointe, 6,6 studs
PIV = (1480, 430)
STATIONS = [98, 122, 158, 206, 270, 350, 440, 540, 644, 740, 850, 970, 1078, 1092, 1108, 1126, 1146, 1162, 1177, 1190, 1210, 1236, 1258, 1335, 1420]
EPL = .075                                  # demi-épaisseur du plat


def lame(stations=STATIONS, large=1.10):
    """une lame de l'éventail : le pivot en (0, 0), la pointe en haut, le fil à gauche, le dos à droite"""
    o = Lot()
    fil, biseau, dos = courbe_x(FIL), courbe_x(BISEAU), courbe_x(DOS)
    contre = lambda x: float(courbe_x(CONTRE)(x)) if x < 644 else float(dos(x))
    X = lambda yp: -(yp - PIV[1]) * S * large
    L_ = []
    for xp in stations:
        y = (PIV[0] - xp) * S
        e, d = float(fil(xp)), float(dos(xp))
        b = min(float(biseau(xp)), e - 1)
        c = min(max(contre(xp), d + .5), b - .5) if xp > 98 else d
        f = max(e - 11, b + .3)
        k = min(1, (xp - 98) / 90) ** .7       # la pointe s'amincit
        zc = EPL * (.35 + .65 * k)
        zb = zc
        # les gris : le fil poli, le grand biseau (presque noir vers la pointe, clair au talon), le plat brossé, le contre-tranchant clair
        u = (xp - 98) / (1335 - 98)
        gb = .36 + .34 * max(0, (u - .30) / .7) ** 1.2
        gp = .80 + .18 * math.exp(-((u - .52) / .20) ** 2) - .06 * math.exp(-((u - .85) / .10) ** 2)
        L_.append([(X(e), y, .010, 1.0), (X(f), y, .010 + (zb - .010) * (e - f) / max(e - b, 1), 1.0), (X(b), y, zb, gb), (X(c), y, zc, gp), (X(d), y, .022 if c > d + 1 else zc, .98)])
    for s in (-1, 1):
        for A, B in zip(L_, L_[1:]):        # A plus haut que B (plus près de la pointe)
            for i in range(4):
                if abs(A[i][0] - A[i + 1][0]) + abs(B[i][0] - B[i + 1][0]) < .006:
                    continue
                a, b, c, d = A[i], A[i + 1], B[i + 1], B[i]
                g = [1.0, 1.0, 1.0, 1.0] if i == 0 else [a[3] if i != 1 else A[2][3], b[3] if i != 2 else (A[3][3]), c[3] if i != 2 else B[3][3], d[3] if i != 1 else B[2][3]]
                if i == 2:
                    g = [A[3][3], A[3][3], B[3][3], B[3][3]]
                if i == 3:
                    g = [.96, .98, .98, .96]
                q = [(p[0], p[1], s * p[2]) for p in (a, b, c, d)]
                if s < 0:
                    o.quad(q[0], q[1], q[2], q[3], g)
                else:
                    o.quad(q[3], q[2], q[1], q[0], g[::-1])
    for A, B in zip(L_, L_[1:]):            # les chants : le fil, le dos
        for i, g in ((0, 1.0), (4, .78)):
            a, b = A[i], B[i]
            q = [(a[0], a[1], -a[2]), (b[0], b[1], -b[2]), (b[0], b[1], b[2]), (a[0], a[1], a[2])]
            o.quad(*(q if i == 0 else q[::-1]), g)
    x, y = X(GOUJON[1]), (PIV[0] - GOUJON[0]) * S
    for s in (-1, 1):
        a, b = [(px, py, s * EPL * .9) for px, py in cercle(x, y, .135, 9)], [(px, py, s * (EPL + .035)) for px, py in cercle(x, y, .120, 9)]
        o.anneau(a, b, .30, .42) if s > 0 else o.anneau(b, a, .42, .30)
        for t in remplir(cercle(x, y, .120, 9)):
            q = [(*p, s * (EPL + .035)) for p in t]
            o.tri(*(q if s > 0 else q[::-1]), .40)
    return o


def plaque(C, trous, z, g, gc, ch=.03, tranche=.5):
    """une plaque pleine chanfreinée, d'épaisseur 2 z ; g(x, y) : le gris des faces, gc : celui du chanfrein"""
    o = Lot()
    C = direct(C)
    CI = decaler(C, ch)
    for s in (-1, 1):
        for t in remplir(CI, trous):
            q = [(*p, s * z) for p in t]
            k = [g(*p) for p in t]
            o.tri(*(q if s > 0 else q[::-1]), k if s > 0 else k[::-1])
        a, b = [(*p, s * (z - ch)) for p in C], [(*p, s * z) for p in CI]
        o.anneau(a, b, gc, gc) if s > 0 else o.anneau(b, a, gc, gc)
    o.anneau([(*p, -z + ch) for p in C], [(*p, z - ch) for p in C], tranche, tranche)
    for T in trous:
        T = direct(T, -1)
        o.anneau([(*p, -z) for p in T], [(*p, z) for p in T], .25, .35)
    return o


def vis(x, y, z, r, n=18, cotes=(-1, 1)):
    """une vis six pans posée sur une face à la hauteur z, devant et derrière -> (acier, laiton)"""
    V, B = Lot(), Lot()
    for s in cotes:
        w = lambda P, h: [(a, b, s * (z + h)) for a, b in P]
        for r0, r1, h0, h1, g0, g1, lot in ((1.22, 1.22, 0, .035, .7, .9, B), (1.22, 1.04, .035, .035, 1, 1, B), (1, .96, 0, .085, .55, .8, V), (.96, .86, .085, .105, 1, 1, V)):
            a, b = w(cercle(x, y, r * r0, n), h0), w(cercle(x, y, r * r1, n), h1)
            lot.anneau(a, b, g0, g1) if s > 0 else lot.anneau(b, a, g1, g0)
        hexa = cercle(x, y, r * .47, 6, .2)
        for t in remplir(cercle(x, y, r * .86, n), [hexa]):
            q = w(t, .105)
            V.tri(*(q if s > 0 else q[::-1]), .80)
        a, b = w(direct(hexa, -1), .02), w(direct(hexa, -1), .105)
        V.anneau(a, b, .12, .30) if s > 0 else V.anneau(b, a, .30, .12)
        for t in remplir(hexa):
            q = w(t, .02)
            V.tri(*(q if s > 0 else q[::-1]), .10)
    return V, B


def talon():
    """la racine de la lame, entre les deux manches : les deux axes, le goujon, les encoches, le petit éperon. La personne est posée dessus"""
    p, q = (-PIVOT[0], PIVOT[1]), (PIVOT[0], -PIVOT[1])
    C = [(-.50, 1.18), (-.66, 1.16), (-.70, 1.06)] + arc(-.80, .93, .13, 1.1, -1.5, 5) + [(-.88, .76)] + arc(-.93, .60, .13, .9, -1.2, 4) + [(-.96, .40), (-.93, .05), (-.90, -.08), (-.96, -.22), (-1.06, -.42), (-.98, -.46), (-.82, -.34), (-.66, -.20), (-.42, -.20),
         (-.10, -.34), (.10, -.62), (.38, -.74), (.70, -.72), (.93, -.50), (.99, -.20), (.90, .12), (.70, .34)] + arc(.74, .58, .24, -1.9, -4.1, 6) + [(.66, .86), (.62, 1.14), (.50, 1.18)]
    g = lambda x, y: .82 + .14 * math.exp(-((y - .5) / .35) ** 2)
    o = plaque(C, [], .15, g, .98, .035, .62)
    for s in (-1, 1):
        a, b = [(x, y, s * .14) for x, y in cercle(-.02, .72, .15, 12)], [(x, y, s * .19) for x, y in cercle(-.02, .72, .135, 12)]
        o.anneau(a, b, .30, .42) if s > 0 else o.anneau(b, a, .42, .30)
        for t in remplir(cercle(-.02, .72, .135, 12)):
            k = [(*m, s * .19) for m in t]
            o.tri(*(k if s > 0 else k[::-1]), .40)
    return o


# ------------------------------------------------------------------ LE MOYEU de l'éventail : deux joues de titane, une vis
def moyeu(z):
    """deux joues (devant, derrière) à la distance z du milieu de la pile -> { Moyeu, Moyeu_Vis, Moyeu_Laiton }"""
    M = Lot()
    C = cercle(0, 0, .74, 24)
    T = [cercle(.50 * math.cos(a), .50 * math.sin(a), .105, 7) for a in [PI / 2 + 2 * PI * i / 5 for i in range(5)]]
    for s in (-1, 1):
        D = np.eye(4)[:3]
        D[2, 3] = s * z
        M.plus(plaque(C, T if s > 0 else [], .07, lambda x, y: .70 + .10 * (y / .74), 1.0, .045, .6), D)
    M.anneau([(x, y, -z) for x, y in cercle(0, 0, .36, 12)], [(x, y, z) for x, y in cercle(0, 0, .36, 12)], .62, .62)      # l'axe, entre les joues
    V, B = vis(0, 0, z + .07, .27, 16)
    return {"Moyeu": M, "Moyeu_Vis": V, "Moyeu_Laiton": B}
