# -*- coding: utf-8 -*-
"""
SIX SHOTS : les objets du finisher METAMORPHOSIS (Sheriff WINGBEAT).
    bash blender/bundles/lancer_blender.sh <ce fichier>            (Blender en arrière-plan, jamais celui du user)
Livre SheriffWingbeat_Effets.fbx (ReplicatedStorage.SheriffWingbeatEffets, lu par OutilsPremium.gabarits) et fiche.json.
Écrit en repère du JEU (x à droite, y en haut, -z devant), 1 unité = 1 stud, puis passé dans Blender : (x, y, z) -> (-x, z, y).
  Aile_Av_* / Aile_Ar_*      le cadre de laque et ses points blancs (couleurs finies) ; Vitrail_Av_* / Vitrail_Ar_* : les cellules, en GRIS (Color les teinte)
                             charnière = l'axe y, en x = 0 ; D = la droite de la victime (+x)
  Coque_Bas, Coque_Haut      l'émail d'un tiers de chrysalide, en gris ; Or_Bas, Or_Haut : fils, anneau, perles (blanc = l'or, noir = la laque)
  Vitrail_Bas                les six cellules de lumière, en gris. Un tiers va de -60 à +60 degrés autour de y, son milieu est devant (-z). Cloné trois fois.
  Soie, Attache, Antennes
"""
import json
import math
import os
import sys
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import formes as G
Fo = G.Fo
FBX = os.path.join(D, "SheriffWingbeat_Effets.fbx")
ATTR, BUDGET = "Couleur", 6000
rgb = lambda *c: tuple(x / 255 for x in c)
NOIR, NOIR_C, NOIR_F, BLANC, BLANC_B = rgb(26, 24, 28), rgb(66, 60, 64), rgb(15, 14, 16), rgb(240, 236, 226), rgb(190, 184, 176)


def gris(g):
    g = max(0.0, min(1.0, g))
    return (g, g, g)


class Maille:
    def __init__(self):
        self.v, self.f, self.c = [], [], []

    def tri(self, a, b, c, col):
        n = len(self.v)
        self.v += [tuple(a), tuple(b), tuple(c)]
        self.f.append((n, n + 1, n + 2))
        self.c += list(col) if isinstance(col[0], (tuple, list)) else [col] * 3

    def quad(self, a, b, c, d, ca, cb=None, cc=None, cd=None):
        cb, cc, cd = cb or ca, cc or ca, cd or ca
        self.tri(a, b, c, [ca, cb, cc])
        self.tri(a, c, d, [ca, cc, cd])

    def miroir(self):
        m = Maille()
        m.v = [(-x, y, z) for x, y, z in self.v]
        m.f = [(c, b, a) for a, b, c in self.f]
        m.c = list(self.c)
        return m


def remplir(boucles, trous=(), points=()):
    """triangles (sens direct) de l'intérieur d'une boucle moins des trous, avec des points en plus : (sommets, triangles)"""
    v, e = [], []
    for b in list(boucles) + list(trous):
        n = len(v)
        v += [Vector(p) for p in b]
        e += [(n + i, n + (i + 1) % len(b)) for i in range(len(b))]
    v += [Vector(p) for p in points]
    V, _, T, *_ = delaunay_2d_cdt(v, e, [], 0, 1e-5)
    V = np.array([tuple(p) for p in V])
    T = np.array([t for t in T if len(t) == 3])
    c = V[T].mean(1)
    ok = np.zeros(len(T), bool)
    for b in boucles:
        ok |= Fo.dedans(c[:, 0], c[:, 1], np.asarray(b))
    for b in trous:
        ok &= ~Fo.dedans(c[:, 0], c[:, 1], np.asarray(b))
    T = T[ok]
    s = np.array([G.aire(V[t]) for t in T])
    T[s < 0] = T[s < 0][:, ::-1]
    return V, T


def moelle(c, pas):
    """quelques points au coeur d'une cellule : c'est là que la lumière est la plus vive"""
    c = np.asarray(c)
    a, b = c.min(0), c.max(0)
    X, Y = np.meshgrid(np.arange(a[0], b[0], .03), np.arange(a[1], b[1], .03))
    d = np.where(Fo.dedans(X, Y, c), Fo.dist_ligne(X, Y, np.concatenate([c, c[:1]])), 0)
    out, dmax = [], d.max()
    while len(out) < 4:
        i = np.unravel_index(np.argmax(d), d.shape)
        if d[i] < .62 * dmax or d[i] < .05:
            break
        out.append((X[i], Y[i], d[i]))
        d = np.where(np.hypot(X - X[i], Y - Y[i]) < pas, 0, d)
    return out


# ------------------------------------------------------------------ LES AILES
EP, ARETE = .078, .030            # demi-épaisseur du cadre, et de son arête
CREUX, SOUS = .036, .05           # les vitraux sont en retrait, et passent sous le cadre : pas de paroi à modeler


def aile(a, decale):
    """(cadre, vitrail) de l'aile droite, à plat dans le plan xy ; decale = sa place en profondeur"""
    cadre, vit = Maille(), Maille()
    C, cel = a.contour, a.cellules()
    if G.aire(C) < 0:
        C = C[::-1]
    R, _ = Fo.decaler_contour(C, -.055)                 # le plat du cadre ; autour, un biseau
    for cote in (1, -1):
        z = lambda e: decale - cote * e                 # (cote 1 : la face de devant, vers -z)

        def face(m, p, q, r, cols):
            m.tri(*((p, r, q) if cote > 0 else (p, q, r)), (cols[0], cols[2], cols[1]) if cote > 0 else cols)
        V, T = remplir([R], cel)
        for t in T:
            face(cadre, *[(*V[i], z(EP)) for i in t], [NOIR] * 3)
        n = len(C)
        for i in range(n):
            j = (i + 1) % n
            A, B, E, F_ = (*C[i], z(ARETE)), (*C[j], z(ARETE)), (*R[j], z(EP)), (*R[i], z(EP))
            face(cadre, A, B, E, [NOIR_C] * 3)
            face(cadre, A, E, F_, [NOIR_C, NOIR_C, NOIR_C])
        for (x, y, r) in a.points:
            p = [(x + r * math.cos(k * math.pi / 3 + .3), y + r * math.sin(k * math.pi / 3 + .3), z(EP + .004)) for k in range(6)]
            for k in range(6):
                face(cadre, p[k], p[(k + 1) % 6], (x, y, z(EP + .05)), [BLANC_B, BLANC_B, BLANC])
        for c in cel:
            g, _ = Fo.decaler_contour(c, SOUS)
            co = moelle(c, .62)
            V, T = remplir([g], (), [p[:2] for p in co])
            bord = lambda i: i < len(g)
            for t in T:
                cols, P = [], []
                for i in t:
                    coeur = not bord(i)
                    cols.append(gris(1.0 if coeur else .66))
                    P.append((*V[i], z(CREUX + (.030 if coeur else 0))))
                face(vit, *P, cols)
    n = len(C)                                          # la tranche
    for i in range(n):
        j = (i + 1) % n
        f0, f1, d0, d1 = (*C[i], decale - ARETE), (*C[j], decale - ARETE), (*C[i], decale + ARETE), (*C[j], decale + ARETE)
        cadre.quad(f0, f1, d1, d0, NOIR)
    return cadre, vit


# ------------------------------------------------------------------ LA CHRYSALIDE (un tiers)
TH = [-60, -52, -30, -8, 8, 30, 52, 60]
EPAIS = .13
# une vraie chrysalide : une goutte, la pointe en bas, le plus large à l'anneau ; un dôme à trois segments et sa tige
BAS = [(0, .14), (.16, .50), (.55, .84), (1.15, 1.11), (1.95, 1.31), (2.80, 1.42), (3.60, 1.45), (4.24, 1.41)]
HAUT = [(4.66, 1.39), (5.02, 1.38), (5.10, 1.27), (5.20, 1.29), (5.58, 1.13), (5.66, 1.01), (5.76, 1.01), (6.10, .74), (6.32, .40), (6.40, .16)]
SILLONS = (1.27, 1.01)


def rayon(th, R):
    """section : un hexagone adouci (arêtes à 0 et ±60), comme le barillet du Sheriff"""
    a = abs(th)
    a = min(max(a, 8), 52)
    return R * (.34 + .66 * math.cos(math.radians(30)) / math.cos(math.radians(a - 30)))


def pt(th, h, R, plus=0.0):
    r = rayon(th, R) + plus
    return (r * math.sin(math.radians(th)), h, -r * math.cos(math.radians(th)))


def tour(m, prof, ths, col, ferme=False):
    """surface extérieure balayée le long du profil [(h, R, couleur?)]"""
    for (a, b) in zip(prof, prof[1:]):
        for s, t in zip(ths, ths[1:]):
            A, B, C, E = pt(s, a[0], a[1]), pt(t, a[0], a[1]), pt(t, b[0], b[1]), pt(s, b[0], b[1])
            m.quad(A, E, C, B, col(s, *a), col(s, *b), col(t, *b), col(t, *a))


def eventail(m, P, c, sens):
    V, T = remplir([[(math.hypot(p[0], p[2]), p[1]) for p in P]])
    for t in T:
        q = [P[i] for i in t]
        m.tri(*(q if sens > 0 else q[::-1]), c)


def coque(prof):
    m = Maille()
    hm, hM = prof[0][0], prof[-1][0]

    def col(th, h, R):
        u = (h - hm) / (hM - hm)
        g = .74 + .22 * math.sin(math.pi * min(1, u * .55 + .05))
        if abs(th) in (8, 52, 60):
            g += .06                                    # les arêtes accrochent la lumière
        if hm > 1:                                      # le haut : un sillon sombre entre les segments
            g = .96 - .34 * (R in SILLONS and h < 5.7)
        return gris(g)
    tour(m, prof, TH, col)
    d = lambda p: (p[0], max(p[1] - EPAIS, .05))
    din = [d(p) for p in (prof[::3] if (len(prof) - 1) % 3 == 0 else prof[::3] + prof[-1:])]
    thi = [-60, -20, 20, 60]
    for a, b in zip(din, din[1:]):                      # le dedans, plus clair : c'est lui qui luit quand elle s'ouvre
        for s, t in zip(thi, thi[1:]):
            m.quad(pt(s, *a), pt(t, *a), pt(t, *b), pt(s, *b), gris(1.0))
    for th in (-60, 60):                                # les tranches
        P = [pt(th, *p) for p in prof] + [pt(th, *p) for p in din[::-1]]
        eventail(m, P, gris(.66), th)
    for k, (o, i) in ((1, (prof[-1], din[-1])), (-1, (prof[0], din[0]))):
        P = [pt(t, *o) for t in TH] + [pt(t, *i) for t in thi[::-1]]
        V, T = remplir([[(p[0], p[2]) for p in P]])
        for t in T:
            q = [P[j] for j in t]
            m.tri(*(q[::-1] if k > 0 else q), gris(.66))
    return m


def R_bas(h):
    return float(np.interp(h, [p[0] for p in BAS], [p[1] for p in BAS]))


def sur_facette(u, h, cote, plus):
    """un point du dessin de la facette (u : de l'arête vers la couture), posé sur l'émail"""
    t = u / G.U_ECH
    th = 30 + math.degrees(math.atan((t - .5) * 2 * math.tan(math.radians(30))))
    R = R_bas(h)
    # (comme les vraies faces : droites entre deux rayons voisins)
    ths = [0, 8, 30, 52, 60]
    k = max(i for i in range(4) if th >= ths[i] - 1e-6)
    A, B = pt(ths[k] or -8, h, R), pt(ths[k + 1], h, R)
    if k == 0:
        A = pt(-8, h, R)
        w = (math.tan(math.radians(th)) * -A[2] - A[0]) / (B[0] - A[0])
    else:
        da, db = math.radians(ths[k]), math.radians(ths[k + 1])
        ra, rb, a = math.hypot(A[0], A[2]), math.hypot(B[0], B[2]), math.radians(th)
        w = ra * math.sin(a - da) / (ra * math.sin(a - da) + rb * math.sin(db - a))
    x, z = A[0] + (B[0] - A[0]) * w, A[2] + (B[2] - A[2]) * w
    n = math.radians(30)
    return ((x + plus * math.sin(n)) * cote, h, z - plus * math.cos(n))


HS = [p[0] for p in BAS[2:-1]]


def couper(c):
    """les côtés coupés là où l'émail fait un pli : ils le suivent au lieu de passer dessous"""
    out = []
    for a, b in zip(c, np.roll(c, -1, 0)):
        out.append(a)
        t = sorted((h - a[1]) / (b[1] - a[1]) for h in HS if (h - a[1]) * (h - b[1]) < -1e-4)
        out += [a + (b - a) * x for x in t]
    return np.array(out)


def plis(c):
    """dans une cellule : un point au milieu de chaque pli de l'émail"""
    out = []
    for h in HS:
        u = np.arange(0, 1.4, .01)
        ok = u[(Fo.dedans(u, np.full(u.shape, h), c)) & (Fo.dist_ligne(u, np.full(u.shape, h), np.concatenate([c, c[:1]])) > .05)]
        if len(ok):
            out.append((float(ok.mean()), h))
    return out


def decor():
    """(or du bas, vitraux du bas)"""
    o, v = Maille(), Maille()
    f = G.Facette()
    cel = [couper(Fo.simplifier(c, .04)) for c in f.niveau(0)]
    bord = max(f.niveau(-.055), key=lambda c: G.aire(c))
    bord = couper(Fo.simplifier(bord, .04))
    large, _ = Fo.decaler_contour(bord, .05)
    for cote in (1, -1):
        def face(m, p, c):
            p = [sur_facette(x, h, cote, e) for x, h, e in p]
            m.tri(*((p[0], p[2], p[1]) if cote > 0 else p), (c[0], c[2], c[1]) if cote > 0 else c)
        V, T = remplir([bord], cel)
        for t in T:
            face(o, [(*V[i], .070) for i in t], [gris(1)] * 3)
        n = len(bord)
        for i in range(n):                              # la pente du fil d'or vers l'émail
            j = (i + 1) % n
            A, B, C, E = (*large[i], -.02), (*large[j], -.02), (*bord[j], .070), (*bord[i], .070)
            face(o, [A, B, C], [gris(.55), gris(.55), gris(.86)])
            face(o, [A, C, E], [gris(.55), gris(.86), gris(.86)])
        for c in cel:
            g, _ = Fo.decaler_contour(c, .030)
            V, T = remplir([g], (), plis(c))
            for t in T:
                face(v, [(*V[i], .030 if i < len(g) else .050) for i in t], [gris(.55 if i < len(g) else 1) for i in t])
        for x, h, q in ((.30, .50, .085), (.92, .62, .095)):
            p = [(x + q * math.cos(k * math.pi / 3) * 1.15, h + q * math.sin(k * math.pi / 3), .0) for k in range(6)]
            for k in range(6):
                face(o, [p[k], p[(k + 1) % 6], (x, h, .07)], [gris(.72), gris(.72), gris(1)])
    N, B1 = gris(.085), gris(1)
    # la pointe d'or cernée de noir ; l'anneau d'or entre deux listels noirs
    for prof in ([(-.03, .04, B1), (.04, .30, B1), (.15, .40, B1)], [(.13, .44, N), (.24, .53, N)],
                 [(4.00, 1.38, N), (4.06, 1.53, N), (4.18, 1.53, N)], [(4.16, 1.515, B1), (4.205, 1.605, B1), (4.60, 1.605, B1), (4.645, 1.515, B1)],
                 [(4.625, 1.53, N), (4.745, 1.53, N), (4.79, 1.33, N)]):
        for a, b in zip(prof, prof[1:]):
            for s, t in zip(TH, TH[1:]):
                o.quad(pt(s, *a[:2]), pt(s, *b[:2]), pt(t, *b[:2]), pt(t, *a[:2]), a[2], b[2], b[2], a[2])
    for th in (-60, 60):
        eventail(o, [pt(th, *p) for p in ((4.00, 1.34), (4.06, 1.53), (4.205, 1.605), (4.60, 1.605), (4.745, 1.53), (4.79, 1.33))], gris(.45), th)
    return o, v


def or_haut():
    o = Maille()

    def perle(th, h, R, r):
        c = np.array(pt(th, h, R, -.01))
        n = np.array([math.sin(math.radians(30 * np.sign(th))) * .93, .36, -math.cos(math.radians(30)) * .93])
        n /= np.linalg.norm(n)
        a = np.cross((0, 1, 0), n)
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        p = [c + r * (a * math.cos(k * math.pi / 3) + b * math.sin(k * math.pi / 3)) for k in range(6)]
        for k in range(6):
            o.tri(p[k], p[(k + 1) % 6], c + n * r * .62, [gris(.72), gris(.72), gris(1)])
    for s in (-1, 1):
        for th, r in ((16, .12), (44, .12)):
            perle(s * th, 4.90, 1.385, r)
        perle(s * 30, 5.40, 1.21, .095)
    # la tige noire du sommet, un filet d'or à son pied
    N, B1 = gris(.085), gris(1)
    for prof in ([(6.33, .36, B1), (6.37, .38, B1), (6.43, .24, B1)], [(6.40, .22, N), (6.54, .12, N), (6.66, .15, N), (6.74, .001, N)]):
        for a, b in zip(prof, prof[1:]):
            for s, t in ((-60, 0), (0, 60)):
                o.quad(pt(s, *a[:2]), pt(s, *b[:2]), pt(t, *b[:2]), pt(t, *a[:2]), a[2], b[2], b[2], a[2])
    return o


def soie():
    """un ruban de soie qui s'enroule : rayon 1, hauteur 1, 2,5 tours, plus large au milieu"""
    m = Maille()
    n, tours = 32, 2.5
    P = []
    for i in range(n + 1):
        u = i / n
        a, l = u * tours * 2 * math.pi, .050 * math.sin(math.pi * u) ** .6 * (.72 + .28 * math.sin(u * 19)) + .003
        r = .84 + .16 * math.sin(math.pi * min(1, .2 + .8 * u))
        P.append(((r * math.sin(a), u - l, -r * math.cos(a)), (r * .975 * math.sin(a), u + l, -r * .975 * math.cos(a)), .70 + .30 * math.sin(math.pi * u)))
    for (a, b, g), (c, d, k) in zip(P, P[1:]):
        m.quad(a, b, d, c, gris(g), gris(1), gris(1), gris(k))
        m.quad(c, d, b, a, gris(k * .9), gris(.9), gris(.9), gris(g * .9))
    return m


def attache():
    """le dos : une plaque de laque et les quatre vis d'or fendues du couteau. Blanc = l'or. Posée sur le dos (z = 0), vers +z"""
    m = Maille()
    N, NC = gris(.10), gris(.22)
    c = [(.0, .62), (.34, .52), (.47, .18), (.36, -.10), (.44, -.40), (.25, -.74), (.0, -.82)]
    P = c + [(-x, y) for x, y in c[-2:0:-1]]
    P = np.array(P)[::-1]
    R, _ = Fo.decaler_contour(P, -.07)
    V, T = remplir([R])
    for t in T:
        m.tri(*[(*V[i], .17) for i in t], N)
    n = len(P)
    for i in range(n):
        j = (i + 1) % n
        m.quad((*P[i], -.10), (*P[j], -.10), (*P[j], .11), (*P[i], .11), N)
        m.quad((*P[i], .11), (*P[j], .11), (*R[j], .17), (*R[i], .17), NC)
    for x in (-.24, .24):
        for y, r, inc in ((.30, .135, .5), (-.34, .115, 1.9)):
            p = [(x + r * math.cos(k * math.pi / 3), y + r * math.sin(k * math.pi / 3)) for k in range(6)]
            for k in range(6):
                a, b = p[k], p[(k + 1) % 6]
                m.quad((*a, .15), (*b, .15), (*b, .22), (*a, .22), gris(.62))
                m.tri((*a, .22), (*b, .22), (x, y, .255), [gris(.86), gris(.86), gris(1)])
            dx, dy = math.cos(inc), math.sin(inc)       # la fente
            e = .024
            q = [(x + dx * s * r * .9 - dy * t * e, y + dy * s * r * .9 + dx * t * e, .252) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            m.quad(*q, gris(.12))
    return m


def antennes():
    """deux antennes à bout renflé, plantées dans les cheveux ; charnière = l'origine, elles penchent vers l'avant"""
    m = Maille()
    for s in (-1, 1):
        pts = [np.array(p) for p in ((s * .17, -.12, 0), (s * .26, .36, -.05), (s * .44, .78, -.20), (s * .66, 1.06, -.42))]
        ray = [.052, .044, .038, .040]
        sec = []
        for i, p in enumerate(pts):
            t = pts[min(i + 1, 3)] - pts[max(i - 1, 0)]
            t /= np.linalg.norm(t)
            a = np.cross(t, (0, 0, 1))
            a /= np.linalg.norm(a)
            b = np.cross(t, a)
            sec.append([p + ray[i] * (a * math.cos(k * 2 * math.pi / 3) + b * math.sin(k * 2 * math.pi / 3)) for k in range(3)])
        for P, Q in zip(sec, sec[1:]):
            for k in range(3):
                j = (k + 1) % 3
                m.quad(P[k], P[j], Q[j], Q[k], gris(.10))
        # le bouton : un petit fuseau d'or
        t = pts[3] - pts[2]
        t /= np.linalg.norm(t)
        a = np.cross(t, (0, 0, 1))
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        c = pts[3]
        A = [c + .115 * (a * math.cos(k * math.pi / 3) + b * math.sin(k * math.pi / 3)) + t * .10 for k in range(6)]
        for k in range(6):
            j = (k + 1) % 6
            m.tri(c - t * .07, A[j], A[k], [gris(.5), gris(1), gris(1)])
            m.tri(c + t * .25, A[k], A[j], [gris(1), gris(.92), gris(.92)])
    return m


# ------------------------------------------------------------------ sortie
def orienter(m, dehors):
    """contrôle : combien de faces regardent vers l'intérieur (dehors(centre, normale) doit être > 0)"""
    n = 0
    for f in m.f:
        a, b, c = (np.array(m.v[i]) for i in f)
        k = np.cross(b - a, c - a)
        n += dehors((a + b + c) / 3, k) < -1e-9
    return n


def objet(nom, m, mat, lisse=38):
    me = bpy.data.meshes.new(nom)
    idx, v, f, garde = {}, [], [], []
    for n, t in enumerate(m.f):
        q = []
        for i in t:
            x, y, z = m.v[i]
            c = (round(-x, 5), round(z, 5), round(y, 5))
            if c not in idx:
                idx[c] = len(v)
                v.append(c)
            q.append(idx[c])
        if len(set(q)) == 3:
            f.append(q)
            garde += [m.c[i] for i in t]
    me.from_pydata(v, [], f)
    at = me.color_attributes.new(ATTR, "BYTE_COLOR", "CORNER")
    at.data.foreach_set("color_srgb", [x for c in garde for x in (*c, 1.0)])
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    if lisse:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=math.radians(lisse))
    return o


def main():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mat = bpy.data.materials.new("Wingbeat_Blanc")
    mat.use_nodes = True
    next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (1, 1, 1, 1)
    # vue de face (ventre) : les ailes arrière passent devant les ailes avant, comme sur un vrai papillon
    avC, avV = aile(G.AVANT, .085)
    arC, arV = aile(G.ARRIERE, -.085)
    orB, viB = decor()
    L = {"Aile_Av_D": avC, "Aile_Av_G": avC.miroir(), "Aile_Ar_D": arC, "Aile_Ar_G": arC.miroir(),
         "Vitrail_Av_D": avV, "Vitrail_Av_G": avV.miroir(), "Vitrail_Ar_D": arV, "Vitrail_Ar_G": arV.miroir(),
         "Coque_Bas": coque(BAS), "Coque_Haut": coque(HAUT), "Or_Bas": orB, "Or_Haut": or_haut(), "Vitrail_Bas": viB,
         "Soie": soie(), "Attache": attache(), "Antennes": antennes()}
    FOIS = {"Coque_Bas": 3, "Coque_Haut": 3, "Or_Bas": 3, "Or_Haut": 3, "Vitrail_Bas": 3, "Soie": 2}
    plat = lambda d: lambda c, n: (c[2] - d) * n[2]
    rond = lambda c, n: c[0] * n[0] + c[2] * n[2]
    for nom, t in (("Aile_Av_D", plat(.085)), ("Aile_Ar_G", plat(-.085)), ("Vitrail_Av_D", plat(.085)), ("Vitrail_Ar_G", plat(-.085)), ("Or_Bas", rond), ("Vitrail_Bas", rond),
                   ("Coque_Bas", rond)):
        print("  %-14s faces vers le dedans : %d" % (nom, orienter(L[nom], t)))
    fiche = {"repere": "jeu : x a droite, y en haut, -z devant ; 1 = 1 stud", "objets": {}}
    total, poses = 0, 0
    objs = []
    for nom, m in L.items():
        o = objet(nom, m, mat)
        objs.append(o)
        v = np.array([(-a, c, b) for a, b, c in (tuple(x.co) for x in o.data.vertices)])
        n = len(o.data.polygons)
        mi, ma = v.min(0), v.max(0)
        d = {"triangles": n, "fois": FOIS.get(nom, 1), "centre": [round(float(x), 4) for x in (mi + ma) / 2], "taille": [round(float(x), 4) for x in ma - mi]}
        # quelques points vrais de la surface : le banc d'essai vérifie les murs avec eux
        pas = np.linspace(0, len(v) - 1, 1)
        loin = [int(np.argmax(v @ np.array(q, float))) for q in [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]]
        d["points"] = [[round(float(x), 3) for x in v[i]] for i in sorted(set(loin))]
        fiche["objets"][nom] = d
        total += n * d["fois"]
        poses += d["fois"]
        print("  %-14s %5d triangles x %d   taille %s" % (nom, n, d["fois"], d["taille"]))
    for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 1, 0), "Avant": (0, 0, -1)}.items():
        m, c = Maille(), .005
        s = [(p[0] + x * c, p[1] + y * c, p[2] + z * c) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            m.quad(s[q[0]], s[q[1]], s[q[2]], s[q[3]], (1.0, 0.0, 1.0))
        objet("Marqueur_" + nom, m, mat, 0)
    fiche["triangles_a_l_ecran"], fiche["triangles_du_fichier"] = total, sum(x["triangles"] for x in fiche["objets"].values())
    fiche["pieces"] = poses
    print("  TOTAL %d triangles en jeu (budget %d), %d pièces" % (total, BUDGET, poses), "OK" if total <= BUDGET else "!!! HORS BUDGET")
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=1)
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
    print("EXPORT", FBX, os.path.getsize(FBX), "octets")


main()
