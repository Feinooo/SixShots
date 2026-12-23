# -*- coding: utf-8 -*-
"""À part : Doublon, Doublon_Simple, Rose_Vents, Rose_Fleche, Fissures_Corps."""
import math
import random
from mathutils import Vector
from maille import agrandir, Mail, Nappe, Piece, retrait, bezier, seg, doux, PI
import crane

ROT = lambda a: Vector((math.sin(a), math.cos(a)))                 # azimut depuis +Z, vers +X


def bord_piece(n, graine=7):
    """Bord d'une pièce frappée à la main : presque ronde, deux méplats, une entaille."""
    al = random.Random(graine)
    r = []
    for j in range(n):
        a = 2 * PI * j / n
        f = 1 - .006 * (1 + math.sin(2 * a + .8)) - .005 * (1 + math.sin(5 * a + 2.1)) - .006 * al.random()
        for c, l, p in ((2.15, .55, .030), (5.05, .36, .020)):
            d = (a - c + PI) % (2 * PI) - PI
            f -= p * max(0, 1 - (d / l) ** 2)
        r.append(f)
    m = max(r)
    return [.5 * f / m for f in r]


def doublon(P):
    m = Mail()
    n, e = 28, .046                                                # demi-épaisseur
    R = bord_piece(n)
    ang = [2 * PI * j / n for j in range(n)]

    def an(f, y, d=0.0):
        return [Vector((math.sin(a) * (r * f - d), y, math.cos(a) * (r * f - d))) for a, r in zip(ang, R)]
    # listel de la face, tranche, listel du revers
    li = [an(1, -e, .092), an(1, -e - .010, .074), an(1, -e - .010, .026), an(1, -e * .55), an(1, e * .55), an(1, e + .010, .026), an(1, e + .010, .078)]
    cor = lambda j: 1.32 if j % 2 else .74                         # grènetis : perles claires et creux, par la couleur
    L = m.loft(li, lambda i, j: ("l", "l", "bi", "tr", "bi2", "l2")[i], lambda i, j: "or" if 0 < i < 6 else "or",
               lambda i, j: (.55, cor(j), 1.18, .95 + .25 * (j % 2), .95 + .25 * (j % 2), 1.18, .8)[i])
    # face : le crâne
    N = Nappe()
    ids = {}
    for j, p in enumerate(an(1, 0, .092)):
        q = N.pt(p.x, p.z, 0, .55)
        ids[q] = L[0][j]
        N.e.append((q, N.pt(*[(an(1, 0, .092)[(j + 1) % n])[c] for c in (0, 2)], 0, .55)))
    cont = [(p.x, p.z) for p in an(1, 0, .092)]
    sk = crane.relief(N, .060, 0, -.004, .700)
    from maille import dans
    N.poser(m, lambda a, b, h: Vector((a, -e - h, b)), cont, lambda a, b, h: "~crane" if dans((a, b), sk) else "champ", lambda a, b, h: "or_sombre" if not dans((a, b), sk) else "vide" if h < .0170 and abs(a) < .19 and -.16 < b < .06 else "or", ids=ids)
    # revers : rose des vents à facettes
    N = Nappe()
    ids = {}
    r0 = an(1, 0, .078)
    for j in range(n):
        q = N.pt(r0[j].x, r0[j].z, 0, .62)
        ids[q] = L[-1][j]
        N.e.append((q, N.pt(r0[(j + 1) % n].x, r0[(j + 1) % n].z, 0, .62)))
    et = []
    for i in range(16):
        a = 2 * PI * i / 16
        rr = (.352, .100, .232, .100)[i % 4]
        d = ROT(a) * rr
        et.append((d.x, d.y))
    q = N.ligne([(x, z, .004, .8) for x, z in et], True)
    c = N.pt(0, 0, .046, 1.4)
    N.e += [(c, i) for i in q]
    N.poser(m, lambda a, b, h: Vector((a, e + h, b)), [(p.x, p.z) for p in r0], lambda a, b, h: "e%d" % int((math.atan2(a, b) % (2 * PI)) / (PI / 8)) if dans((a, b), et) else "champ2",
            lambda a, b, h: "or" if dans((a, b), et) else "or_sombre", ids=ids, inv=True)
    P["Doublon"] = Piece("Doublon", m, 700)

    # vue de loin : le relief est suggéré par la couleur (deux orbites et un nez sombres)
    m = Mail()
    n = 9
    A = [m.pt((math.sin(2 * PI * j / n) * .5, -.050, math.cos(2 * PI * j / n) * .5)) for j in range(n)]
    B = [m.pt((m.v[i].x, .050, m.v[i].z)) for i in A]
    for j in range(n):
        q = (j + 1) % n
        m.quad(A[j], A[q], B[q], B[j], "t", "or", 1.25 if j % 2 else .85, .85 if j % 2 else 1.25, .85 if j % 2 else 1.25, 1.25 if j % 2 else .85)
    N = Nappe()
    ids = {}
    for j, i in enumerate(A):
        q = N.pt(m.v[i].x, m.v[i].z, 0, 1.22)
        ids[q] = i
        N.e.append((q, N.pt(m.v[A[(j + 1) % n]].x, m.v[A[(j + 1) % n]].z, 0, 1.22)))
    for i in range(5):                                             # champ sombre en couronne, relief clair au milieu
        N.pt(math.sin(2 * PI * i / 5) * .285, math.cos(2 * PI * i / 5) * .300, 0, .12)
    N.pt(0, .02, 0, 1.45)
    N.poser(m, lambda a, b, h: Vector((a, -.050, b)), [(m.v[i].x, m.v[i].z) for i in A], "f", "or", ids=ids)
    for j in range(1, n - 1):
        m.tri(B[0], B[j], B[j + 1], "g", "or", 1.1, .95, .95)
    P["Doublon_Simple"] = Piece("Doublon_Simple", m, 44)


# ================================================================== ROSE DES VENTS
def lame(m, a, r1, r0, w, z0, z1, g, clair=1.35, sombre=.30, tag="or"):
    """Une branche : losange long, une moitié claire, une moitié sombre (gravure de carte marine). r0 = pied (rentrant), w = demi-largeur au ventre."""
    d, c = Vector((math.sin(a), math.cos(a), 0)), Vector((math.cos(a), -math.sin(a), 0))
    rb = r0 + (r1 - r0) * .20
    H = [m.pt(p + Vector((0, 0, z1))) for p in (d * r0, d * rb + c * w, d * r1, d * rb - c * w)]
    B = [m.pt(m.v[i] - Vector((0, 0, z1 - z0))) for i in H]
    m.tri(H[0], H[2], H[1], g + "c", tag, clair, clair * 1.1, clair)
    m.tri(H[0], H[3], H[2], g + "s", "or_sombre" if tag == "or" else tag, sombre, sombre, sombre * 1.2)
    m.tri(B[0], B[1], B[2], g + "b", tag, .6)
    m.tri(B[0], B[2], B[3], g + "b", tag, .6)
    for i in range(4):
        j = (i + 1) % 4
        m.quad(H[i], H[j], B[j], B[i], g + "t%d" % i, tag, 1.0)


def cercle(m, n, ra, rb, za, zb, g, k=1.0, tag="or"):
    """Anneau fin en ruban à deux faces (bord intérieur à za, extérieur à zb) : assez de côtés pour rester rond à 10 studs de large."""
    A = []
    for i in range(n):
        u = Vector((math.sin(2 * PI * i / n), math.cos(2 * PI * i / n), 0))
        A.append((m.pt(u * ra + Vector((0, 0, za))), m.pt(u * rb + Vector((0, 0, zb)))))
    for i in range(n):
        a, b = A[i], A[(i + 1) % n]
        m.quad(a[0], a[1], b[1], b[0], g, tag, k)
        m.quad(a[1], a[0], b[0], b[1], g + "z", tag, k)


def rose(P):
    m = Mail()
    cercle(m, 60, .4835, .5000, .0075, .0065, "ce", 1.25)
    cercle(m, 34, .2965, .3070, .0070, .0060, "ci", 1.05)
    for i in range(8):                                             # grandes branches sur les aires principales, petites entre deux
        gr = i % 2 == 0
        lame(m, 2 * PI * i / 8, .4875 if gr else .3000, .030 if gr else .052, .050 if gr else .036, 0 if gr else .0012, .0100 if gr else .0080, "b%d" % i, 1.45 if gr else 1.25, .75)
    P["Rose_Vents"] = Piece("Rose_Vents", m, 500)
    P["Rose_Vents"].defauts = (P["Rose_Vents"].defauts[0], 0)      # anneaux en ruban à deux faces : arêtes partagées, voulu
    P["Rose_Vents"].reglages = dict(force=0, bosse=.4)             # pas d'ombre peinte : les deux faces d'un ruban se touchent, elle les salirait
    # la flèche : aiguille de boussole ancienne, juste au-dessus de la rose
    m = Mail()
    z0, z1 = .0115, .0200
    lame(m, 0, .415, .018, .030, z0, z1, "n", 1.4, .55, "turquoise")
    lame(m, PI, .250, .018, .024, z0, z1, "s", 1.0, .45, "or")
    m.revolution([(.034, z0), (.034, z1 + .002), (.014, z1 + .010)], 6, g=lambda i, j: "h%d_%d" % (i, j), t="or", k=lambda i, j: (.8, 1.2, 1.4)[i], cap0=("h", "or"), cap1=("i", "or"))
    P["Rose_Fleche"] = Piece("Rose_Fleche", m, 60)


# ================================================================== FISSURES
def fissures(P):
    """Coque d'or qui se fend : des lignes BRISÉES (segments droits, angles nets) qui partent d'un éclat et se rejoignent en plaques.
    Abscisse le long du tour (-pi/2 .. pi/2), hauteur -0,5 .. 0,5 ; (0, 0) = l'impact, côté -Y."""
    m = Mail()

    def S(p, r=0.0):
        a = p[0] / .5
        return Vector((math.sin(a) * (.5 - r), -math.cos(a) * (.5 - r), max(-.5, min(.5, p[1]))))
    al = random.Random(16)
    TR = [  # largeur au départ, au bout, points : cinq départs inégaux, jamais une étoile régulière
        (.050, .007, [(.014, .020), (.058, .104), (.036, .176), (.112, .262), (.098, .338), (.176, .420), (.168, .5)]),
        (.056, .007, [(-.022, .004), (-.130, .030), (-.196, -.022), (-.330, .040), (-.420, .010), (-.560, .098), (-.700, .072), (-.860, .150), (-1.00, .110), (-1.24, .190)]),
        (.036, .007, [(-.012, -.020), (-.040, -.120), (-.120, -.176), (-.112, -.262), (-.214, -.340), (-.196, -.420), (-.258, -.5)]),
        (.054, .007, [(.022, -.006), (.118, -.040), (.176, -.012), (.300, -.084), (.392, -.052), (.520, -.130), (.660, -.092), (.800, -.182), (.980, -.140), (1.26, -.224)])]
    RA = [  # rameaux : ils partent d'un angle, rejoignent une autre ligne et découpent des plaques, ou meurent
        (.034, .007, [(-.130, .030), (-.160, .130), (-.118, .206), (-.206, .300), (-.182, .386), (-.270, .5)]),
        (.034, .007, [(.118, -.040), (.140, -.140), (.100, -.214), (.186, -.312), (.164, -.396), (.236, -.5)]),
        (.022, .006, [(.112, .262), (.232, .236), (.300, .310), (.440, .282), (.540, .384), (.660, .5)]),
        (.022, .008, [(.300, -.084), (.356, .040), (.318, .130), (.440, .282)]),
        (.020, .005, [(.660, -.092), (.700, .040), (.820, .084), (.858, .216), (1.00, .270)]),
        (.020, .005, [(-.560, .098), (-.590, .226), (-.710, .290), (-.700, .392), (-.800, .5)]),
        (.020, .007, [(-.330, .040), (-.372, .160), (-.300, .238), (-.206, .300)]),
        (.022, .007, [(-.420, .010), (-.440, -.110), (-.340, -.196), (-.360, -.286), (-.214, -.340)]),
        (.020, .005, [(-.440, -.110), (-.580, -.150), (-.640, -.262), (-.790, -.290), (-.820, -.420)]),
        (.020, .007, [(.520, -.130), (.470, -.250), (.336, -.262), (.186, -.312)]),
        (.018, .005, [(.470, -.250), (.560, -.346), (.536, -.440), (.610, -.5)]),
        (.018, .005, [(-.860, .150), (-.900, .030), (-1.04, -.020), (-1.03, -.140)])]

    def casser(q):
        """Une cassure n'est jamais droite : les longs segments prennent un petit cran."""
        out = [q[0]]
        for a, b in zip(q, q[1:]):
            d = math.hypot(b[0] - a[0], b[1] - a[1])
            if d > .120:
                f, c = al.uniform(.40, .62), al.choice((-1, 1)) * al.uniform(.014, .026)
                out.append((a[0] + (b[0] - a[0]) * f - (b[1] - a[1]) / d * c, a[1] + (b[1] - a[1]) * f + (b[0] - a[0]) / d * c))
            out.append(b)
        return out
    clair = lambda p: 1 - .52 * min(1, math.hypot(*p) / 1.35)

    def ruban(q, l0, l1, gros):
        c = [Vector(p) for p in q]
        A = []
        for i, p in enumerate(c):
            u = i / (len(c) - 1)
            t = ((c[min(i + 1, len(c) - 1)] - p).normalized() + (p - c[max(i - 1, 0)]).normalized())
            t = t.normalized() if t.length > 1e-6 else Vector((1, 0))
            w = (l0 + (l1 - l0) * u ** .7) / 2 * (1.18 if i % 2 else .70)          # largeur irrégulière : une cassure, pas une veine
            d = Vector((-t.y, t.x)) * w
            if gros:
                A.append(([m.pt(S(p + d, .004)), m.pt(S(p - d * .8, .004)), m.pt(S(p, -.002))], clair(p)))
            else:
                A.append(([m.pt(S(p + d, .003)), m.pt(S(p - d, .003))], clair(p) * .92))
        for (a, ka), (b, kb) in zip(A, A[1:]):
            if gros:
                for i, j in ((0, 2), (2, 1), (1, 0)):
                    m.quad(a[i], a[j], b[j], b[i], "r", "blanc", ka, ka, kb, kb)
            else:
                m.quad(a[0], a[1], b[1], b[0], "r", "blanc", ka, ka, kb, kb, "ac")
                m.quad(a[1], a[0], b[0], b[1], "q", "blanc", ka, ka, kb, kb, "ac")
        if gros:
            m.tri(*A[0][0], "k", "blanc", A[0][1])
            m.tri(*reversed(A[-1][0]), "k", "blanc", A[-1][1])
    for a, b, q in TR:
        ruban(casser(q), a, b, False)
    for a, b, q in RA:
        ruban(casser(q), a, b, False)
    # l'impact : un petit éclat anguleux d'où tout part
    c = [(0, .044), (.030, .022), (.050, -.008), (.018, -.040), (-.024, -.034), (-.046, .006)]
    f, d = [m.pt(S(p, .003)) for p in c], m.pt(S((0, 0), -.004))
    b = m.pt(S((0, 0), .006))
    for i in range(6):
        j = (i + 1) % 6
        m.tri(d, f[j], f[i], "im", "blanc", 1)
        m.tri(b, f[i], f[j], "ir", "blanc", 1)
    P["Fissures_Corps"] = Piece("Fissures_Corps", m, 500)
    P["Fissures_Corps"].defauts = (P["Fissures_Corps"].defauts[0], 0)   # rubans à deux faces : arêtes de couture partagées, voulu


def construire(P):
    doublon(P)
    agrandir([P["Doublon"]], .5 / max(abs(c) for v in P["Doublon"].bm.verts for c in (v.co.x, v.co.z)))
    rose(P)
    fissures(P)
