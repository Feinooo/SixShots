# -*- coding: utf-8 -*-
"""
SIX SHOTS : les objets de ONE WAY TICKET (Sheriff LAST TRAIN).
    bash blender/bundles/lancer_blender.sh <ce fichier>
Livre SheriffLastTrain_Effets.fbx (ReplicatedStorage.SheriffLastTrainEffets, lu par OutilsPremium.gabarits) et fiche.json.
Repère Blender : -Y = l'avant (vers le tueur), +Z = le haut, 1 unité = 1 stud. Dans le jeu : (x, y, z) -> (-x, z, y).
  Billet_1 à Billet_9 : le billet en bandes, de bas en haut ; face, dos et tranche ; UV dans OW_Billet.png. Billet_9G, Billet_9D : la même bande du
    haut, roue de gauche ou de droite vraiment découpée (la gauche et la droite de celui qui lit).
  Fente : la bouche de laiton d'où il sort. Pince_* : la pince du contrôleur, le bec en (0, 0, 0), les branches vers +X, elle s'ouvre en Z autour de
    PIVOT. Confetti : un jour de la roue. Hachures : les tailles du burin, dans un carré de 1. Tampon : l'oblitération.
Le laiton, l'acier et l'encre sont en gris de sommet : le code pose la teinte. Aucune matière, aucune texture dans le fichier.
"""
import bpy
import bmesh
import json
import math
import os
import sys
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import forme_billet as F

FBX = os.path.join(D, "SheriffLastTrain_Effets.fbx")
PI = math.pi
EP = .080                                   # épaisseur du carton
COUPES = [0, 1, 2, 3, 4, 5, 6, 6.85, 7.70, 9]  # les bords des bandes (3 studs par « tac » ; la roue tient dans celle du haut)
PIVOT = (1.30, 0.0)                         # la vis de la pince (x, z)


class Lot:
    def __init__(s):
        s.v, s.f, s.c, s.uv, s.l = [], [], [], [], []

    def tri(s, P, ton, uv=None, lisse=False):
        n = len(s.v)
        s.v += [tuple(p) for p in P]
        s.f.append((n, n + 1, n + 2))
        s.c += list(ton) if isinstance(ton, (list, tuple)) else [ton] * 3
        s.uv += uv or [(0, 0)] * 3
        s.l.append(lisse)

    def bm(s, b, ton, lisse=True):
        """un maillage bmesh fermé, normales vers le dehors ; ton(p, n) -> gris ; les faces marquées lisses prennent la normale du sommet"""
        bmesh.ops.triangulate(b, faces=b.faces[:])
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        b.normal_update()
        for f in b.faces:
            d = lisse and f.smooth
            s.tri([v.co for v in f.verts], [max(.02, min(1, ton(v.co, v.normal if d else f.normal))) for v in f.verts], None, d)
        b.free()

    def objet(s, nom, mat):
        # (les sommets confondus sont soudés : des normales lisses, un maillage léger)
        cle, v, ind = {}, [], []
        for p in s.v:
            k = tuple(round(x, 5) for x in p)
            if k not in cle:
                cle[k] = len(v)
                v.append(p)
            ind.append(cle[k])
        me = bpy.data.meshes.new(nom)
        me.from_pydata(v, [], [tuple(ind[i] for i in f) for f in s.f])
        assert len(me.polygons) == len(s.f)
        a = me.color_attributes.new("Couleur", "BYTE_COLOR", "CORNER")
        a.data.foreach_set("color_srgb", [x for g in s.c for x in (g, g, g, 1.0)])
        u = me.uv_layers.new(name="UV")
        for i, q in enumerate(s.uv):
            u.data[i].uv = q
        for p, l in zip(me.polygons, s.l):
            p.use_smooth = l
        me.materials.append(mat)
        o = bpy.data.objects.new(nom, me)
        bpy.context.scene.collection.objects.link(o)
        return o


# ------------------------------------------------------------------ LE BILLET
def uv_face(x, y):
    a, b = F.FACE
    return ((a + (x / F.L + .5) * (b - a)) / F.IW, y / F.H)


def uv_dos(x, y):                           # (vu de derrière, la gauche est à x positif)
    a, b = F.DOS
    return ((a + (.5 - x / F.L) * (b - a)) / F.IW, y / F.H)


def couper(P, y, haut):
    """un polygone coupé par une horizontale (on garde le haut ou le bas)"""
    R, ok = [], (lambda p: p[1] >= y - 1e-9) if haut else (lambda p: p[1] <= y + 1e-9)
    for i in range(len(P)):
        a, b = P[i - 1], P[i]
        if ok(a) != ok(b):
            t = (y - a[1]) / (b[1] - a[1])
            R.append((a[0] + t * (b[0] - a[0]), y))
        if ok(b):
            R.append(b)
    return R


def remplir(contour, trous=()):
    """triangles (en x, y) d'un polygone à trous"""
    V, B = [], []
    for P in (contour, *trous):
        n = len(V)
        V += [Vector(p) for p in P]
        B += [(n + i, n + (i + 1) % len(P)) for i in range(len(P))]
    v, _, f, *_ = delaunay_2d_cdt(V, B, [], 1, 1e-6)

    def dedans(p, P):
        r = False
        for i in range(len(P)):
            (x0, y0), (x1, y1) = P[i - 1], P[i]
            if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) / (y1 - y0) * (x1 - x0):
                r = not r
        return r
    T = []
    for q in f:
        for i in range(1, len(q) - 1):
            t = [v[q[0]], v[q[i]], v[q[i + 1]]]
            c = sum(t, Vector((0, 0))) / 3
            a = (t[1] - t[0]).cross(t[2] - t[0]) / 2
            if abs(a) > 1e-7 and dedans(c, contour) and not any(dedans(c, P) for P in trous):
                T.append(t if a > 0 else [t[0], t[2], t[1]])
    return T


def bande(i, trou=0):
    y0, y1 = COUPES[i], COUPES[i + 1]
    P = F.contour()
    if i > 0:
        P = couper(P, y0, True)
    if i < F.NB - 1:
        P = couper(P, y1, False)
    Q = [p for k, p in enumerate(P) if math.dist(p, P[k - 1]) > 1e-6]
    trous = F.jours(trou) if trou else []
    l, e = Lot(), EP / 2
    for t in remplir(Q, trous):
        l.tri([(p.x, -e, p.y) for p in t], 1.0, [uv_face(*p) for p in t])
        l.tri([(p.x, e, p.y) for p in reversed(t)], 1.0, [uv_dos(*p) for p in reversed(t)])
    # la tranche du carton, plus claire que l'encre ; pas entre deux bandes
    for P, s in [(Q, 1)] + [(t, -1) for t in trous]:
        aire = sum(P[k - 1][0] * P[k][1] - P[k][0] * P[k - 1][1] for k in range(len(P)))
        for k in range(len(P)):
            a, b = P[k - 1], P[k]
            if P is Q and a[1] == b[1] and a[1] in (y0, y1) and abs(a[0] - b[0]) > 4:
                continue
            if aire * s < 0:
                a, b = b, a
            u = [(.985, .965)] * 3          # (un coin de papier nu, au dos)
            A, B, C, E = (a[0], -e, a[1]), (b[0], -e, b[1]), (b[0], e, b[1]), (a[0], e, a[1])
            l.tri([A, C, B][::-1], .86, u)
            l.tri([A, E, C][::-1], .86, u)
    return l


# ------------------------------------------------------------------ LE LAITON
def laiton(p, n):
    """un laiton poli : clair dessus, un reflet de ciel de côté, sombre dessous"""
    c = .60 + .30 * max(n.z, 0) - .28 * max(-n.z, 0) + .16 * max(-n.y, 0)
    a = math.atan2(n.z, -n.y)
    return c + .26 * math.exp(-((a - .75) / .24) ** 2) + .10 * math.exp(-((a + 1.0) / .25) ** 2)


def peau(l, A, ton, bouts=(True, True), lisse=True):
    """une peau tendue sur des anneaux fermés"""
    b = bmesh.new()
    R = [[b.verts.new(p) for p in a] for a in A]
    n = len(A[0])
    for P, Q in zip(R, R[1:]):
        for i in range(n):
            b.faces.new((P[i], P[(i + 1) % n], Q[(i + 1) % n], Q[i])).smooth = lisse
    for ok, a in zip(bouts, (R[0], R[-1])):
        if ok:
            b.faces.new(a)
    l.bm(b, ton, lisse)


def tourne(l, prof, c, axe, ton, n=24, lisse=True, a0=0.0):
    """tourné autour d'un axe (« y » ou « z ») passant par c : prof = (rayon, hauteur le long de l'axe)"""
    def p(r, h, a):
        u, v = r * math.cos(a), r * math.sin(a)
        return (c[0] + u, c[1] + h, c[2] + v) if axe == "y" else (c[0] + u, c[1] + v, c[2] + h)
    peau(l, [[p(max(r, 1e-3), h, a0 + 2 * PI * i / n) for i in range(n)] for r, h in prof], ton, lisse=lisse)


def tige(l, C, ton, n=8, puis=.72):
    """une branche forgée : C = (x, y, z, demi-largeur y, demi-épaisseur) ; section arrondie (superellipse)"""
    A = []
    for i, (x, y, z, w, h) in enumerate(C):
        a, b = C[max(i - 1, 0)], C[min(i + 1, len(C) - 1)]
        t = Vector((b[0] - a[0], 0, b[2] - a[2])).normalized()
        u = Vector((-t.z, 0, t.x))          # (perpendiculaire à la branche, dans son plan)
        q = []
        for k in range(n):
            c, s = math.cos(2 * PI * k / n + PI / n), math.sin(2 * PI * k / n + PI / n)
            q.append(Vector((x, y, z)) + Vector((0, 1, 0)) * w * math.copysign(abs(c) ** puis, c) + u * h * math.copysign(abs(s) ** puis, s))
        A.append(q)
    peau(l, A, ton)


def courbe(P, n):
    """une courbe douce par des points (Catmull-Rom), toutes les composantes ensemble"""
    R = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = (P[max(0, min(len(P) - 1, i + k))] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            R.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return R + [tuple(P[-1])]


def roue_relief(l, c, r, z0, z1, ton, s=1):
    """une roue de locomotive en relief sur un disque : jante et cinq rayons ; s = 1 vers le haut, -1 vers le bas"""
    tourne(l, [(r, z0), (r * .98, z1 + s * .012), (r * .80, z1 + s * .012), (r * .76, z0)], c, "z", ton, 24)
    tourne(l, [(r * .30, z0), (r * .28, z1 + s * .03), (r * .12, z1 + s * .055)], c, "z", ton, 10)
    for i in range(5):
        a = PI / 2 + 2 * PI * i / 5
        u, v = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        A = [[Vector(c) + u * q + v * w * k + Vector((0, 0, z)) for k, z in ((-1, z0), (-.7, z1), (.7, z1), (1, z0))] for q, w in ((r * .2, .060), (r * .8, .046))]
        peau(l, A, ton, lisse=False)


def levier(s):
    """une moitié de la pince : s = 1, le bec du haut (et la branche du bas, elles se croisent à la vis) ; s = -1, l'autre"""
    l, a = Lot(), Lot()
    px = PIVOT[0]
    yp = -.105 * s
    C = [(.38, 0, s * .17, .25, .085), (.62, 0, s * .20, .175, .105), (.95, yp * .7, s * .14, .125, .135), (px, yp, 0, .105, .17), (1.62, yp * .75, -s * .17, .12, .135),
         (2.10, yp * .2, -s * .36, .15, .115), (2.70, 0, -s * .48, .165, .110), (3.25, 0, -s * .50, .150, .100), (3.66, 0, -s * .44, .125, .088), (3.86, 0, -s * .41, .105, .078)]
    tige(l, courbe(C, 2), laiton)
    # le bout de la branche : une bague, une boule
    b = Vector((3.92, 0, -s * .40))
    A = []
    for r, h in ((.11, -.10), (.155, -.085), (.155, -.03), (.10, -.015), (.165, .05), (.172, .15), (.11, .24), (.02, .27)):
        A.append([b + Vector((h, r * math.cos(2 * PI * i / 10), r * math.sin(2 * PI * i / 10))) for i in range(10)])
    peau(l, A, laiton)
    # trois gorges sur la poignée, pour le pouce
    for x in (2.52, 2.70, 2.88):
        i = (x - 2.10) / .60 if x < 2.70 else 1 + (x - 2.70) / .55
        z = -s * (.36 + .12 * min(i, 1) + .02 * max(i - 1, 0))
        A = [[Vector((x + h, (.172 + q) * math.cos(t), z + (.117 + q) * math.sin(t))) for t in [2 * PI * k / 10 for k in range(10)]] for q, h in ((-.02, -.05), (.024, 0), (-.02, .05))]
        peau(l, A, laiton)
    # la tête : un gros disque ; sur le dessus, la roue de la machine
    z0, z1 = s * .05, s * .235
    tourne(l, [(.52, z0), (.615, z0 + s * .03), (.635, z0 + s * .08), (.635, z1 - s * .05), (.60, z1)], (0, 0, 0), "z", lambda p, n: laiton(p, n) * (.50 if abs(n.z) > .8 else .95), 24)
    roue_relief(l, (0, 0, 0), .56, z1 - s * .01, z1 + s * .055, lambda p, n: laiton(p, n) * (1.12 if n.z * s > .5 else .8), s)
    # l'acier : le poinçon (en roue) sous le bec du haut ; la matrice, sombre, sur celui du bas
    gris = lambda p, n: .74 + .26 * max(abs(n.y), .4) * (1 if abs(n.z) < .5 else .7)
    if s > 0:
        for P in F.jours(1, 2):
            Q = [(x - F.ROUE[0], y - F.ROUE[1]) for x, y in P]
            peau(a, [[(x, y, .07) for x, y in Q], [(x * .98, y * .98, -.06) for x, y in Q]], gris, lisse=False)
    else:
        tourne(a, [(.52, -.06), (.50, -.030)], (0, 0, 0), "z", lambda p, n: .16 if n.z > .7 else .8, 20, False)
    # la vis : une petite roue, d'un côté et de l'autre (sur la moitié du haut) ; le ressort plat, entre les branches
    if s > 0:
        for t in (-1, 1):
            c = (px, 0, 0)
            tourne(l, [(.265, t * .17), (.272, t * .255), (.235, t * .285), (.195, t * .285), (.185, t * .262), (.085, t * .262), (.06, t * .305)], c, "y", lambda p, n: laiton(p, n) * (.55 if .085 < math.hypot(p.x - px, p.z) < .19 and abs(n.y) > .8 else 1), 16)
            for i in range(5):
                q = 2 * PI * i / 5 + .3
                u, v = Vector((math.cos(q), 0, math.sin(q))), Vector((-math.sin(q), 0, math.cos(q)))
                A = [[Vector(c) + u * r + v * w * k + Vector((0, t * y, 0)) for k, y in ((-1, .25), (-1, .285), (1, .285), (1, .25))] for r, w in ((.06, .022), (.21, .022))]
                peau(l, A, lambda p, n: .85, lisse=False)
        R = courbe([(1.66, 0, .03, .10, .016), (1.95, 0, .20, .10, .016), (2.25, 0, .30, .095, .015), (2.52, 0, .33, .085, .014)], 2)
        for k in (1, -1):
            tige(a, [(x, y, z * k, w, h) for x, y, z, w, h in R], gris, 6, 1)
    return l, a


# ------------------------------------------------------------------ LA FENTE
def fente():
    """la bouche du distributeur : une plaque de laiton aux coins ronds, deux lèvres, une fente noire, quatre vis"""
    l = Lot()

    def cadre(x, y, r, z, n=3):
        q = []
        for sx, sy, a in ((1, 1, 0), (-1, 1, PI / 2), (-1, -1, PI), (1, -1, 3 * PI / 2)):
            for k in range(n + 1):
                t = a + PI / 2 * k / n
                q.append((sx * (x - r) + r * math.cos(t), sy * (y - r) + r * math.sin(t), z))
        return q
    plat = lambda p, n: .70 + .26 * max(n.z, 0) ** 2 + .30 * max(-n.y, 0) * (abs(n.z) < .9) - .2 * max(n.y, 0)
    fond = lambda p, n: .05
    peau(l, [cadre(3.10, .62, .30, 0), cadre(3.10, .62, .30, .07), cadre(3.03, .55, .24, .13), cadre(2.90, .30, .12, .13)], plat, (False, False), False)
    peau(l, [cadre(2.90, .30, .12, .13), cadre(2.85, .24, .09, .28), cadre(2.775, .125, .03, .27)], lambda p, n: .78 + .22 * max(n.z, 0), (False, False), False)
    peau(l, [cadre(2.775, .125, .03, .27), cadre(2.76, .11, .02, .06)], fond, (False, True), False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tourne(l, [(.085, .125), (.080, .16), (.045, .18)], (sx * 2.965, sy * .40, 0), "z", lambda p, n: .95, 7)
    return l


# ------------------------------------------------------------------ L'ENCRE
def confetti():
    """un jour de la roue de droite, celui du haut à gauche, ramené au centre de la roue : tourné de 72 degrés, il remplit les quatre autres"""
    l, e = Lot(), EP / 2
    P = F.jours(1, 2)[0]
    cx, cy = F.ROUE
    Q = [(x - cx, y - cy) for x, y in P]
    for t in remplir(Q):
        l.tri([(p.x, -e, p.y) for p in t], 1.0, [uv_face(cx + p.x, cy + p.y) for p in t])
        l.tri([(p.x, e, p.y) for p in reversed(t)], 1.0, [(.985, .965)] * 3)
    s = 1 if sum(Q[k - 1][0] * Q[k][1] - Q[k][0] * Q[k - 1][1] for k in range(len(Q))) > 0 else -1
    for k in range(len(Q)):
        a, b = (Q[k - 1], Q[k]) if s > 0 else (Q[k], Q[k - 1])
        A, B, C, E = (a[0], -e, a[1]), (b[0], -e, b[1]), (b[0], e, b[1]), (a[0], e, a[1])
        l.tri([B, C, A], .86, [(.985, .965)] * 3)
        l.tri([C, E, A], .86, [(.985, .965)] * 3)
    return l


def hachures():
    """l'ombre au burin : des tailles qui partent du bord droit et s'affinent vers le milieu en suivant la rondeur ; à gauche, de toutes petites"""
    l, n = Lot(), 15
    bosse = lambda x: -.045 * (1 - (2 * x) ** 2)
    for i in range(n):
        y, e = -.5 + (i + .5) / n, .34 / n
        xa, xb, xc = .5, .34, .5 - (.40 + .09 * math.sin(i * 2.1) + .05 * math.sin(i * 5.3))
        ya, yb, yc = y, y + bosse(.34) - bosse(.5), y + bosse(xc)
        l.tri([(xb, 0, yb - e * .62), (xa, 0, ya - e), (xa, 0, ya + e)], 1.0)
        l.tri([(xb, 0, yb - e * .62), (xa, 0, ya + e), (xb, 0, yb + e * .62)], 1.0)
        l.tri([(xc, 0, yc), (xb, 0, yb - e * .62), (xb, 0, yb + e * .62)], 1.0)
        l.tri([(-.5, 0, y - e * .7), (-.5 + .16 + .03 * math.cos(i * 1.7), 0, y - .02), (-.5, 0, y + e * .7)], 1.0)
    # (le carré entier, pour que la boîte fasse exactement 1)
    for s in (-1, 1):
        l.tri([(s * .5, 0, s * .5), (s * .49, 0, s * .5), (s * .5, 0, s * .49)][::s], 1.0)
    return l


def tampon():
    """l'oblitération : deux ronds, une roue, trois ondes. À plat, une seule face"""
    l = Lot()

    def quad(a, b, c, d):
        for t in ((a, b, c), (a, c, d)):
            n = (Vector(t[1]) - Vector(t[0])).cross(Vector(t[2]) - Vector(t[0]))
            t = t if n > 0 else (t[0], t[2], t[1])
            l.tri([(p[0], 0, p[1]) for p in t], 1.0)

    def anneau(r0, r1, n):
        P = lambda r, i: (r * math.cos(2 * PI * i / n), r * math.sin(2 * PI * i / n))
        for i in range(n):
            quad(P(r0, i), P(r1, i), P(r1, i + 1), P(r0, i + 1))
    anneau(.56, .62, 24)
    anneau(.39, .425, 18)
    for i in range(3):
        quad(*[(.085 * math.cos(PI / 4 * k), .085 * math.sin(PI / 4 * k)) for k in (0, 2 * i + 1, 2 * i + 2, min(2 * i + 3, 7))])
    for i in range(5):
        a = PI / 2 + 2 * PI * i / 5
        c, s = math.cos(a), math.sin(a)
        quad(*[(c * r - s * w, s * r + c * w) for r, w in ((.07, -.032), (.40, -.024), (.40, .024), (.07, .032))])
    for i in range(16):                     # une couronne de petits traits, comme un rail en rond
        a = 2 * PI * i / 16
        c, s = math.cos(a), math.sin(a)
        quad(*[(c * r - s * w, s * r + c * w) for r, w in ((.46, -.014), (.53, -.014), (.53, .014), (.46, .014))])
    for y in (-.26, 0, .26):
        for k in range(7):
            x0, x1 = .70 + .1214 * k, .70 + .1214 * (k + 1)
            g = lambda x: y + .055 * math.sin((x - .7) * 11)
            quad((x0, g(x0) - .022), (x1, g(x1) - .022), (x1, g(x1) + .022), (x0, g(x0) + .022))
    return l


def main():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mat = bpy.data.materials.new("OW_Blanc")
    LOTS = {"Billet_%d" % (i + 1): bande(i) for i in range(F.NB)}
    LOTS["Billet_9G"], LOTS["Billet_9D"] = bande(8, -1), bande(8, 1)
    h, ha = levier(1)
    b, ba = levier(-1)
    LOTS.update({"Pince_Haut_Laiton": h, "Pince_Haut_Acier": ha, "Pince_Bas_Laiton": b, "Pince_Bas_Acier": ba, "Fente": fente(), "Confetti": confetti(), "Hachures": hachures(), "Tampon": tampon()})
    fiche = {"repere": "Blender : -Y l'avant (vers le tueur), +Z le haut, 1 = 1 stud. Dans le jeu : (-x, z, y).", "bandes": COUPES, "epaisseur": EP, "pivot_pince": PIVOT,
             "roue": F.ROUE, "objets": {}}
    for nom, l in LOTS.items():
        o = l.objet(nom, mat)
        mi, ma = ([round(f(v[i] for v in l.v), 4) for i in range(3)] for f in (min, max))
        fiche["objets"][nom] = {"triangles": len(l.f), "min": mi, "max": ma}
        nul = sum(1 for p in o.data.polygons if p.area < 1e-8)
        print("  %-18s %5d triangles%s  x %.2f à %.2f, y %.2f à %.2f, z %.2f à %.2f" % (nom, len(l.f), "  !!! %d nuls" % nul if nul else "", mi[0], ma[0], mi[1], ma[1], mi[2], ma[2]))
    N = {k: v["triangles"] for k, v in fiche["objets"].items()}
    total = sum(N["Billet_%d" % i] for i in range(1, 9)) + max(N["Billet_9G"], N["Billet_9D"]) + sum(v for k, v in N.items() if k.startswith("Pince")) + N["Fente"] + 8 * N["Confetti"] + 11 * N["Hachures"] + N["Tampon"]
    fiche["affiches_au_plus"] = total
    print("  au plus à l'écran :", total)
    for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 0, 1), "Avant": (0, -1, 0)}.items():
        m = Lot()
        bb = bmesh.new()
        bmesh.ops.create_cube(bb, size=.01)
        bmesh.ops.translate(bb, vec=p, verts=bb.verts[:])
        m.bm(bb, lambda p, n: 1.0, False)
        m.objet("Marqueur_" + nom, mat)
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as s:
        json.dump(fiche, s, ensure_ascii=False, indent=1)
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
    print("EXPORT", os.path.getsize(FBX), "octets")


main()
