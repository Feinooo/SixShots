# -*- coding: utf-8 -*-
"""
Les objets des deux finishers du BLACKTHORN. PLANTED : le Bowie géant (le même que celui du joueur), le sol qui éclate, les copeaux.
ROPED IN : la corde vert-de-gris (quart de tour, boucle, nœud, bout). L'aperçu (etude/) et la fabrique des FBX (objets.py) lisent ces maillages.
Contours relevés au pixel sur la référence privée redressée (les mêmes axes que blender/skins_v3/blackthorn/couteau/relever.py : x le long, pointe
à -2,30 ; d vers le tranchant). Le géant est élargi (x 1,5) : vu à 14 studs, derrière quelqu'un, le vrai couteau serait un trait.
Repère du JEU : x = la droite du tueur, y = le haut, z = vers le tueur. Le Bowie : la pointe en (0, 0, 0), le manche en haut, le fil à droite.
"""
import math
import numpy as np
from geometrie import Lot, PI, direct, remplir, decaler, cercle, arc, plaque, balayer

# ------------------------------------------------------------------ LE BOWIE
X0, LG, LD = -2.303, 2.70, 4.05                     # la pointe ; studs par unité, en long et en large
TOTAL = (.504 - X0) * LG                            # 7,58 studs de la pointe au téton
FIL = [(-2.303, -.012), (-2.238, .046), (-2.153, .096), (-2.014, .142), (-1.911, .158), (-1.722, .157), (-1.58, .134), (-1.44, .112), (-1.294, .102), (-1.12, .106), (-.963, .113), (-.928, .117)]
BISEAU = [(-2.303, -.012), (-2.15, .002), (-2.02, .036), (-1.89, .063), (-1.795, .069), (-1.667, .055), (-1.457, .024), (-1.23, .014), (-1.005, .021), (-.928, .032)]      # le haut du grand biseau clair
DOS = [(-2.303, -.012), (-2.181, -.015), (-2.041, -.034), (-1.893, -.077), (-1.817, -.116), (-1.73, -.103)]
CONTRE = [(-2.303, -.012), (-2.15, -.001), (-1.99, -.034), (-1.89, -.064), (-1.82, -.086), (-1.73, -.084)]           # le contre-tranchant creusé
BASE = -.080                                        # le pied des dents
PICS = [(-1.5800, .034), (-1.5026, .045), (-1.4200, .045), (-1.3430, .046), (-1.2670, .047), (-1.1880, .050), (-1.1090, .047), (-1.0270, .050), (-.9500, .047)]   # la pointe de chaque dent, sa hauteur (les neuf du vrai couteau, un peu plus hautes)
GARDE_A = -.70                                      # la lame entre dans la garde
RAIN = (-1.53, -.735, -.062, -.046)                 # la gorge : de, à, haut, bas
EP = .105                                           # demi-épaisseur du plat (studs)


def m(x, d, z=0.0):
    return (d * LD, (x - X0) * LG, z)


def courbe(P):
    X, Y = np.array([p[0] for p in P]), np.array([p[1] for p in P])
    return lambda x: float(np.interp(x, X, Y))


def epais(x):
    return EP * min(1, .22 + .78 * (x - X0) / .42)


def deux(o, pts, g, lisse=False):
    """un triangle ou un quadrilatère posé sur les deux flancs (pts : sens direct vu du tueur)"""
    q = list(pts)
    k = list(g) if isinstance(g, (list, tuple)) else [g] * len(q)
    f = o.tri if len(q) == 3 else o.quad
    f(*q, k, lisse)
    f(*[(x, y, -z) for x, y, z in q[::-1]], k[::-1], lisse)


def plat(x, d):
    """le noirci usé : plus sombre vers la garde, de larges traits de meulage en travers, un reflet couché au ventre"""
    u = (x - X0) / 1.6
    return .58 + .10 * math.exp(-((u - .33) / .16) ** 2) - .07 * math.exp(-((u - .95) / .18) ** 2) + .035 * math.sin(37 * x + 9 * d)


def lame():
    """-> (Lame : l'acier noirci, dents comprises ; Biseau : tout l'acier clair, marque au barillet comprise)"""
    o, b = Lot(), Lot()
    fil, bis, con = courbe(FIL), courbe(BISEAU), courbe(CONTRE)
    # le plat, d'un seul tenant, la gorge en creux
    a, z, h, c = RAIN
    haut = [(-2.303, -.012)] + [(x, con(x) - .004) for x, _ in CONTRE[1:-1]] + [(-1.73, -.088), (-1.53, BASE), (-1.3, BASE), (-1.1, BASE), (-.9, BASE), (GARDE_A, BASE)]
    bas = [(GARDE_A, .118), (-.80, .135), (-.848, .142), (-.926, .135), (-.930, .033)] + [(x, d + .004) for x, d in BISEAU[1:-1]][::-1]
    G = [(a + .05, h), (-1.3, h), (-1.0, h), (z, h), (z, c), (-1.0, c), (-1.3, c), (a + .05, c), (a, (h + c) / 2)]
    P2 = [(d, x) for x, d in haut + bas]                # (d à droite, x en haut : sens direct = face au tueur)
    for t in remplir(P2, [[(d, x) for x, d in G]]):
        deux(o, [m(x, d, epais(x)) for d, x in t], [plat(x, d) for d, x in t])
    n = len(G)
    for s in (-1, 1):                                   # les parois de la gorge, son fond
        for i in range(n):
            p, q = G[i], G[(i + 1) % n]
            k = [m(*p, s * EP), m(*q, s * EP), m(*q, s * (EP - .045)), m(*p, s * (EP - .045))]
            o.quad(*(k if s < 0 else k[::-1]), .30)
        for t in remplir([(d, x) for x, d in G]):
            k = [m(x, d, s * (EP - .045)) for d, x in t]
            o.tri(*(k if s > 0 else k[::-1]), .26)
    # le trait clair au bord de la gorge (sur la photo, c'est lui qu'on voit de loin)
    L = [a + .02, -1.3, -1.0, z]
    for p, q in zip(L, L[1:]):
        deux(b, [m(p, c + .0075, EP + .006), m(q, c + .0075, EP + .006), m(q, c - .001, EP + .006), m(p, c - .001, EP + .006)], [.55, .60, .60, .55] if p > -1.1 else [.80, .62, .62, .80])
    # le dos : droit, puis les dents, puis droit
    def crete(x0, x1, d0, d1, g0=.92, g1=.92, e=.055):
        deux(o, [m(x0, d0, e), m(x0, BASE, EP), m(x1, BASE, EP), m(x1, d1, e)], [g0, .66, .66, g1])
        o.quad(m(x0, d0, -e), m(x0, d0, e), m(x1, d1, e), m(x1, d1, -e), 1.0)
    crete(-1.73, PICS[0][0] - .060, -.103, -.100)
    crete(PICS[-1][0] + .016, GARDE_A, -.103, -.103)
    for i, (x, hd) in enumerate(PICS):                  # elle monte vers la garde, puis tombe net
        x0 = PICS[i - 1][0] + .016 if i else x - .060
        V = [(x0, .006, .36), (x - .034, hd * .74, .60), (x, hd, .72), (x + .008, .012, .44), (x + .016, .006, .36)]
        ep = lambda h_: .030 + (EP - .030) * max(0, 1 - h_ / .05)
        for (p, hp, gp), (q, hq, gq) in zip(V, V[1:]):
            deux(b, [m(p, BASE - hp, ep(hp)), m(p, BASE + .006, EP + .001), m(q, BASE + .006, EP + .001), m(q, BASE - hq, ep(hq))], [gp, .34, .34, gq])
            b.quad(m(p, BASE - hp, -ep(hp)), m(p, BASE - hp, ep(hp)), m(q, BASE - hq, ep(hq)), m(q, BASE - hq, -ep(hq)), (gp + gq) / 2)
    # le contre-tranchant (acier noirci, plus clair que le plat), jusqu'à la pointe
    D = courbe(DOS)
    X = [-2.303, -2.24, -2.15, -2.041, -1.95, -1.893, -1.817, -1.73]
    for p, q in zip(X, X[1:]):
        e = lambda x: .018 if x < -1.8 else .05
        r = [m(p, D(p), e(p)), m(p, con(p), epais(p)), m(q, con(q), epais(q)), m(q, D(q), e(q))]
        deux(b, r, [.58, .44, .44, .58])
        b.quad(m(p, D(p), -e(p)), m(p, D(p), e(p)), m(q, D(q), e(q)), m(q, D(q), -e(q)), .8)
    # LE GRAND BISEAU : sombre contre le plat, clair vers le fil, et le fil vif
    X = [-2.303, -2.24, -2.153, -2.08, -2.014, -1.911, -1.82, -1.722, -1.58, -1.44, -1.294, -1.12, -.963, -.928]
    for p, q in zip(X, X[1:]):
        def rang(x):
            f, h_ = fil(x), bis(x)
            w = f - h_
            e = epais(x)
            v = .92 if x > -2.2 else .8
            return [(h_, e, .58), (h_ + w * .40, e * .62 + .003, .78), (h_ + w * .84, .024, .92), (h_ + w * .84, .024, 1.0), (f, .006, 1.0)] if w > .001 else [(f, e, .8)] * 3 + [(f, .01, 1.0)] * 2
        A, B = rang(p), rang(q)
        for i in (0, 1, 3):
            (d0, z0, g0), (d1, z1, g1) = A[i], A[i + 1]
            (d2, z2, g2), (d3, z3, g3) = B[i], B[i + 1]
            deux(b, [m(p, d0, z0), m(p, d1, z1), m(q, d3, z3), m(q, d2, z2)], [g0, g1, g3, g2])
        b.quad(m(p, fil(p), .006), m(p, fil(p), -.006), m(q, fil(q), -.006), m(q, fil(q), .006), 1.0)
    # le petit mur au bout du biseau, le talon
    o.quad(m(-.928, .032, EP), m(-.928, .118, .01), m(-.926, .135, EP), m(-.930, .033, EP), .9)
    o.quad(m(-.930, .033, -EP), m(-.926, .135, -EP), m(-.928, .118, -.01), m(-.928, .032, -EP), .9)
    T = [(-.926, .135), (-.848, .142), (-.80, .135), (GARDE_A, .118)]
    for p, q in zip(T, T[1:]):
        o.quad(m(*p, EP), m(*p, -EP), m(*q, -EP), m(*q, EP), .8)
    o.quad(m(-.928, .118, -.01), m(-.926, .135, -EP), m(-.926, .135, EP), m(-.928, .118, .01), .8)
    # la marque : un barillet vu de face, gravé à travers le noirci (l'acier clair dessous)
    cx, cy, _ = m(-.830, .033)
    # (celle du couteau du joueur : blender/skins_v3/blackthorn/couteau/formes_blackthorn.py, marque() : six cannelures, six trous, l'axe)
    R_ = .225
    corps = []
    for i in range(36):
        a_ = PI / 2 + 2 * PI * i / 36
        k = min(max(math.sin(3 * a_) ** 2 / .16, 0), 1)
        r = R_ * (1 - .13 * (1 - k * k * (3 - 2 * k)))
        corps.append((cx + r * math.cos(a_), cy + r * math.sin(a_)))
    trous = [cercle(cx + .60 * R_ * math.cos(PI / 6 + i * PI / 3), cy + .60 * R_ * math.sin(PI / 6 + i * PI / 3), .215 * R_, 7)[::-1] for i in range(6)] + [cercle(cx, cy, .14 * R_, 6)[::-1]]
    T = remplir(corps, trous)
    for s in (-1, 1):
        for t in T:
            q = [(x, y, s * (EP + .006)) for x, y in t]
            b.tri(*(q if s > 0 else q[::-1]), .72)
    return o, b


def garde():
    """la garde à deux quillons dissymétriques et le pommeau en bec : noir mat, arêtes usées"""
    C = [(-.752, -.198), (-.722, -.205), (-.668, -.145), (-.652, -.100), (-.660, .030), (-.650, .100), (-.622, .200), (-.606, .290), (-.648, .300), (-.690, .235), (-.722, .175), (-.732, .110), (-.732, -.110), (-.752, -.155)]
    o = plaque([m(x, d)[:2] for x, d in C], [], .40, lambda x, y: .74 + .10 * abs(x) / 1.2, 1.0, .07, .62)
    P = [(.288, -.090), (.400, -.097), (.446, -.083), (.459, -.050), (.466, .060), (.470, .150), (.462, .200), (.420, .212), (.386, .198), (.368, .145), (.340, .118), (.296, .100)]
    o.plus(plaque([m(x, d)[:2] for x, d in P], [], .33, lambda x, y: .74 + .08 * x, 1.0, .09, .60))
    return o


HAUT_M = [(-.655, -.105), (-.60, -.098), (-.53, -.095), (-.44, -.096), (-.30, -.101), (-.15, -.107), (0, -.111), (.10, -.106), (.20, -.098), (.30, -.090)]
BAS_M = [(-.655, .190), (-.61, .145), (-.555, .102), (-.492, .084), (-.42, .098), (-.313, .139), (-.246, .148), (-.10, .142), (.05, .126), (.20, .102), (.30, .100)]


def manche():
    """-> (Manche : les deux plaquettes de micarta ; Boulons : la soie d'acier entre elles, les deux boulons, le téton)"""
    o, a = Lot(), Lot()
    h, b = courbe(HAUT_M), courbe(BAS_M)
    X = [-.66, -.62, -.575, -.53, -.49, -.43, -.35, -.27, -.17, -.05, .08, .19, .30]
    SZ = .070                                           # la demi-épaisseur de la soie
    prof = lambda x: .36 + .05 * math.exp(-((x + .18) / .2) ** 2) - .05 * math.exp(-((x + .5) / .09) ** 2)
    for s in (-1, 1):
        R, G = [], []
        for x in X:
            d0, d1 = h(x), b(x)
            e = prof(x)
            # de l'arête du dos à celle du ventre : chant, épaule frottée, plat, épaule, chant
            w = d1 - d0
            creux = math.exp(-((x + .49) / .07) ** 2)
            Q = [(d0, SZ, .80), (d0 + .010, e * .55, .92), (d0 + .034, e * .90, 1.0), (d0 + w * .32, e, .72 - .18 * creux), (d0 + w * .68, e, .68 - .30 * creux), (d1 - .034, e * .88, .98 - .25 * creux), (d1 - .010, e * .52, .86), (d1, SZ, .66)]
            R.append([m(x, d, s * z) for d, z, _ in Q])
            G.append([g * (1 + .05 * math.sin(91 * x + 5 * i)) for i, (_, _, g) in enumerate(Q)])
        for (p, q), (gp, gq) in zip(zip(R, R[1:]), zip(G, G[1:])):
            for i in range(len(p) - 1):
                k, g = [p[i], p[i + 1], q[i + 1], q[i]], [gp[i], gp[i + 1], gq[i + 1], gq[i]]
                o.quad(*(k if s > 0 else k[::-1]), g if s > 0 else g[::-1], True)
    for x0, x1 in zip(X, X[1:]):                        # la soie : un liseré d'acier, au dos et au ventre
        for f, s in ((h, -1), (b, 1)):
            d0, d1 = f(x0) + s * .003, f(x1) + s * .003
            Z_ = SZ + .03                                   # (elle recouvre le chant des plaquettes : aucun jour)
            k = [m(x0, d0, Z_), m(x0, d0, -Z_), m(x1, d1, -Z_), m(x1, d1, Z_)]
            a.quad(*(k if s > 0 else k[::-1]), .55)
    for x in (-.317, .102):                             # les boulons, fendus
        cx, cy, _ = m(x, -.004)
        z0 = prof(x)
        for s in (-1, 1):
            w = lambda r, z, n=14: [(px, py, s * (z0 + z)) for px, py in cercle(cx, cy, r, n)]
            for r0, r1, za, zb, g0, g1 in ((.185, .185, -.05, .025, .30, .55), (.185, .150, .025, .060, .95, 1.0), (.150, .0001, .060, .085, .62, .80)):
                p, q = w(r0, za), w(r1, zb)
                a.anneau(p, q, g0, g1, True) if s > 0 else a.anneau(q, p, g1, g0, True)
            f = .16 if s > 0 else -.16
            c_, s_ = math.cos(.6), math.sin(.6)
            k = [(cx + u * c_ * .13 - v * s_ * .022, cy + u * s_ * .13 + v * c_ * .022, s * (z0 + .088)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            a.quad(*(k if s > 0 else k[::-1]), .10)
    for r0, r1, x0, x1, g in ((.11, .11, .455, .472, .5), (.075, .075, .472, .480, .25), (.105, .105, .480, .490, .6), (.105, .05, .490, .504, .7)):   # le téton fileté, au bout
        p, q = [[(u, m(x, 0)[1], v) for u, v in cercle(m(0, .035)[0], 0, r, 9)] for r, x in ((r0, x0), (r1, x1))]
        a.anneau(q, p, g, g)
    return o, a


def fantome():
    """la silhouette du couteau, une feuille mince : les deux fantômes de la vibration"""
    P = [(-2.303, -.012), (-2.153, .096), (-1.911, .158), (-1.722, .157), (-1.44, .112), (-.963, .113), (-.74, .117), (-.69, .24), (-.606, .29), (-.643, .182), (-.55, .10), (-.492, .086), (-.313, .139), (-.246, .148), (.20, .102), (.38, .19),
         (.462, .20), (.459, -.05), (.40, -.097), (0, -.111), (-.53, -.095), (-.65, -.10), (-.722, -.205), (-.752, -.17), (-.735, -.103), (-1.73, -.103), (-1.817, -.116), (-2.041, -.034)]
    o = Lot()
    for t in remplir([m(x, d)[:2] for x, d in P]):
        deux(o, [(x, y, .01) for x, y in t], [.35 + .65 * min(y / 6, 1) for _, y in t])
    return o


# ------------------------------------------------------------------ LE SOL QUI ÉCLATE, LES COPEAUX
def dalle():
    """un éclat de sol : 1 stud de large, épais, le dessous brisé ; posé à plat, le bord qui se soulève vers -x"""
    C = [(-.50, -.30), (-.10, -.44), (.40, -.30), (.52, .10), (.16, .42), (-.34, .34)]
    o = Lot()
    C = direct(C)
    H, B = [(x, 0, -z) for x, z in C], [(x * .72 + .03 * (-1) ** i, -.26 - .05 * (i % 2), -z * .70) for i, (x, z) in enumerate(C)]
    HI = [(x * .90, .0, z * .88) for x, _, z in H]
    HB = [(x, -.035, z) for x, _, z in H]
    for i in range(1, len(C) - 1):
        o.tri(HI[0], HI[i], HI[i + 1], [1.0, .94, .97])
        o.tri(B[0], B[i + 1], B[i], .34)
    o.anneau(HB, HI, 1.12, 1.12)
    o.anneau(B, HB, .42, .66)
    return o


def caillou():
    """un éclat de sol : un bloc à sept facettes, cassé de travers (pas un dé, pas un octaèdre)"""
    bas = [(-.40, -.20, .18), (.10, -.26, .34), (.44, -.16, .02), (.16, -.22, -.34), (-.34, -.24, -.24)]
    hau = [(-.26, .20, .10), (.16, .30, .20), (.28, .12, -.10), (-.10, .24, -.24)]
    V = np.array(bas + hau)
    F = [(0, 1, 5), (1, 6, 5), (1, 2, 7), (1, 7, 6), (2, 3, 7), (3, 8, 7), (3, 4, 8), (4, 0, 5), (4, 5, 8), (5, 6, 7), (5, 7, 8), (0, 4, 1), (1, 4, 3), (1, 3, 2)]
    o = Lot()
    for f in F:
        a, b, c = V[list(f)]
        n = np.cross(b - a, c - a)
        if n @ ((a + b + c) / 3 - V.mean(0)) < 0:
            b, c = c, b
        n = np.cross(b - a, c - a)
        o.tri(tuple(a), tuple(b), tuple(c), float(.82 + .18 * max(n[1] / np.linalg.norm(n), -.8)))
    return o


def fissure():
    """l'étoile de fissures, à plat (visible de dessus) : sept branches brisées, 1 stud de rayon"""
    r = np.random.default_rng(11)
    o, n = Lot(), 7
    coeur = []
    for i in range(n):
        a = 2 * PI * (i + r.uniform(-.22, .22)) / n
        L = r.uniform(.72, 1.0) * (1 if i % 2 else .78)
        P, l_ = [np.array([math.cos(a), math.sin(a)]) * .20], [.085]
        for t, w in ((.48, .055), (.76, .030), (1.0, .0)):
            a += r.uniform(-.35, .35)
            P.append(P[-1] + np.array([math.cos(a), math.sin(a)]) * (L * t - np.linalg.norm(P[-1])))
            l_.append(w)
        D = np.gradient(np.array(P), axis=0)
        D /= np.linalg.norm(D, axis=1)[:, None]
        N = np.stack([-D[:, 1], D[:, 0]], 1)
        W = np.array(l_)[:, None]
        A, B = np.array(P) + N * W, np.array(P) - N * W
        w = lambda p: (float(p[0]), 0.0, float(-p[1]))
        for k in range(3):
            q = (w(B[k]), w(B[k + 1]), w(A[k + 1]), w(A[k]))
            o.quad(*q, 1.0) if k < 2 else o.tri(q[0], q[1], q[3], 1.0)
        coeur += [w(B[0]), w(A[0])]
    for i in range(len(coeur)):
        o.tri((0, .03, 0), coeur[i], coeur[(i + 1) % len(coeur)], 1.0)      # (un rien bombée : une pièce sans épaisseur est refusée)
    return o


def ombre(n=18):
    """l'ombre du couteau qui arrive : un ovale à plat, de rayon 1 (visible de dessus)"""
    o = Lot()
    P = [(math.cos(2 * PI * i / n), 0.0, -math.sin(2 * PI * i / n)) for i in range(n)]
    for i in range(n):
        o.tri((0, .03, 0), P[i], P[(i + 1) % n], 1.0)
    return o


def copeau():
    """un copeau d'acier : un ruban qui s'enroule, comme ce qui tombe d'un tour"""
    o, n = Lot(), 11
    R = []
    for k in range(n + 1):
        t = k / n
        a, r = 4.4 * PI * t / 2, .20 + .16 * t
        w = .11 * math.sin(PI * min(1, .12 + t)) ** .5 + .02
        c = (math.cos(a) * r, math.sin(a) * r, (t - .5) * .55)
        R.append(((c[0], c[1], c[2] - w), (c[0], c[1], c[2] + w)))
    for (a, b), (c, d) in zip(R, R[1:]):
        o.quad(a, c, d, b, .98, True)
        o.quad(b, d, c, a, .58, True)
    return o


# ------------------------------------------------------------------ LA CORDE : trois torons, le creux sombre entre eux
R_CORDE = .150
TORONS = [(R_CORDE * r * math.cos(2 * PI * i / 9), R_CORDE * r * math.sin(2 * PI * i / 9)) for i, r in enumerate((.72, 1, 1) * 3)]
GRIS = [.42, .98, .90] * 3
PUISS = 2 / 2.5                                     # la boucle qui serre quelqu'un est un cercle un peu carré (elle passe autour des bras)


def _tour(a, rond):
    c, s = math.cos(a), math.sin(a)
    if rond:
        return (c, 0, s)
    f = lambda v: math.copysign(abs(v) ** PUISS, v)
    return (f(c), 0, f(s))


def quart(n=12):
    """un quart de tour de corde, de rayon 1 (au milieu de la corde), de +x vers +z ; torsion : un nombre entier de torons, tout se raccorde"""
    o = Lot()
    A = np.linspace(0, PI / 2, 60)
    P = np.array([_tour(a, False) for a in A])
    l_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    t = np.interp(np.linspace(0, l_[-1], n + 1), l_, A)
    P = [_tour(a, False) for a in t]
    P = [tuple(np.array(P[0]) * 1.0)] + P[1:]
    k = 1 / 1.45                                    # (rayon 1,45 une fois posée : la corde garde sa grosseur)
    balayer(o, np.array(P), [(x * k, y * k) for x, y in TORONS], GRIS, tourne=2 * PI * 4 / 3, bouts=True)
    return o


def boucle(n=40):
    """un tour complet, refermé, rond, de rayon 1 : la boucle vide qui tombe"""
    o = Lot()
    k = 1 / 1.45
    balayer(o, np.array([_tour(2 * PI * i / n, True) for i in range(n)]), [(x * k, y * k) for x, y in TORONS], GRIS, ferme=True, tourne=2 * PI * 4)
    return o


def noeud(n=46):
    """le nœud : une vraie demi-clé, serrée, plus large que haute ; posé devant (vers +z), centré en 0"""
    o = Lot()
    P = []
    Q = np.array([((math.sin(t) + 2.7 * math.sin(2 * t)) * .142, (math.cos(t) - 2.7 * math.cos(2 * t)) * .118, -math.sin(3 * t) * .135) for t in np.linspace(0, 2 * PI, 721)])
    l_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])      # (2,7 : le cœur reste ouvert ; pas réguliers : la corde ne se pince pas)
    P = [[float(np.interp(l_[-1] * i / n, l_, Q[:, k])) for k in range(3)] for i in range(n)]
    balayer(o, np.array(P), [(x * .78, y * .78) for x, y in TORONS], GRIS, haut=(0, 0, 1), ferme=True, tourne=2 * PI * 3)
    return o


def bout(n=8):
    """un bout libre, 1 stud, qui retombe vers +x ; une ligature sombre, puis les fibres qui s'ouvrent"""
    o = Lot()
    u = np.linspace(0, 1, n + 1)
    P = np.stack([.86 * u, .10 * np.sin(PI * u * .9) - .16 * u ** 2, .05 * np.sin(PI * u)], 1)
    balayer(o, P, [(x * .84, y * .84) for x, y in TORONS], GRIS, tourne=2 * PI * 2 / 3, echelle=lambda t: 1 - .08 * t)
    a, d = P[-1], P[-1] - P[-2]
    d /= np.linalg.norm(d)
    v = np.cross(d, (0, 0, 1))
    v /= np.linalg.norm(v)
    w = np.cross(d, v)
    C = lambda x, r, k=10: [tuple(a + d * x + (v * math.cos(2 * PI * i / k) + w * math.sin(2 * PI * i / k)) * r) for i in range(k)]
    for x0, x1, r0, r1, g in ((-.17, -.17, .09, .132, .16), (-.17, -.10, .132, .138, .22), (-.10, -.03, .138, .132, .28), (-.03, -.03, .132, .05, .16)):
        o.anneau(C(x1, r1), C(x0, r0), g, g)
    for i in range(7):
        b = 2 * PI * i / 7
        q = (v * math.cos(b) + w * math.sin(b))
        t = np.cross(d, q)
        L_ = .20 + .06 * (i * 5 % 3)
        p = [a - d * .03 + q * .05 - t * .045, a - d * .03 + q * .05 + t * .045, a + d * L_ + q * (.10 + .05 * (i % 2))]
        o.tri(*[tuple(x) for x in p], [.7, .7, 1.0])
        o.tri(*[tuple(x) for x in p[::-1]], [1.0, .7, .7])
    return o
