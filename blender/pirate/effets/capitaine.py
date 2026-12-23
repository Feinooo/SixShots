# -*- coding: utf-8 -*-
"""Groupe CAPITAINE : buste spectral, hauteur 1,0. Crâne d'ivoire doré sous un tricorne usé, mèches et manteau de fumée brune à galons d'or,
mains d'os sorties de manchettes. Regarde vers -Y, origine = bas du buste. Sa droite (D) = -X. Ni tentacule, ni crochet, ni cache-oeil."""
import math
import random
import numpy as np
from mathutils import Vector, Matrix
from maille import agrandir, Mail, Nappe, Piece, lin, adouci, seg, doux, sp, bezier, plaque, dans, mel, PI
import crane

S = .318                                                           # hauteur du crâne
TETE = Vector((0, -.012, .7285))                                   # centre du crâne avant inclinaison
COU, PENCHE = Vector((0, .03, .640)), math.radians(9)              # il baisse le regard vers sa proie
POIGNET = Vector((.415, -.175, .400))
REPERES = {"Poignet_G": tuple(POIGNET), "Poignet_D": (-POIGNET.x, POIGNET.y, POIGNET.z), "Cou": tuple(COU)}
NOTES = {"Capitaine_Main_G / _D / Poing_D": "axe de l'avant-bras = +Z, paume vers -Y (vers la victime), pivot = Marqueur_Poignet_G / _D ; la paume se couche sur le couvercle avec +90° autour de X dans Blender (-90° autour de X dans le cadre du code)",
         "Capitaine_Tete": "Marqueur_Cou = pivot pour incliner la tête et Lueur_Orbites ensemble"}
RX = Matrix.Rotation(PENCHE, 3, "X")


def tete(p):
    """Repère de la tête (mètres, droit) -> buste."""
    return COU + RX @ (Vector(p) - COU)


def du_crane(p):
    return tete(TETE + Vector(p) * S)


# ================================================================== LE CRÂNE
def rayon(o, d, creux=False):
    """Premier point de la surface implicite le long de o + t d (repère du crâne)."""
    t = np.linspace(0, 1.2, 1600)
    F = crane.volume(*(o[i] + d[i] * t for i in range(3)), creux=creux)
    i = int(np.argmax(F < 0))
    if F[i] >= 0:
        raise ValueError("rayon perdu %s %s" % (o, d))
    q = t[i] - (t[i] - t[i - 1]) * F[i] / (F[i] - F[i - 1])
    return Vector([o[k] + d[k] * q for k in range(3)])


AXE = .05                                                          # l'axe vertical autour duquel on déroule le crâne


def visage(m):
    """Topologie dessinée : les lignes du crâne (arcade, orbite, nez, pommette, mâchoire) posées sur la surface implicite, déroulées autour
    de l'axe vertical, triangulées, puis refermées dessous et sous le chapeau. Une moitié, puis son miroir."""
    F = lambda x, z, k=1.0, dy=0.0: (rayon((x, -.62, z), (0, 1, 0)) + Vector((0, dy, 0)), k)
    G = lambda th, z, k=1.0: (rayon((math.sin(math.radians(th)) * .8, AXE - math.cos(math.radians(th)) * .8, z), (-math.sin(math.radians(th)), math.cos(math.radians(th)), 0)), k)
    X = lambda x, y, z, k=1.0: (Vector((x, y, z)), k)
    N, V3, ke = Nappe(), {}, {}

    def poser(p, plat=None):
        """plat : point de la surface d'avant perçage qui donne la place dans le déroulé."""
        v, k = p
        q = plat if plat is not None else v
        i = N.pt(math.atan2(q.x, AXE - q.y) * .30, q.z)
        V3[i], ke[i] = v, k
        return i

    def ligne(ps, ferme=False):
        L = [poser(*p) if isinstance(p[0], tuple) else poser(p) for p in ps]
        N.e.extend((a, b) for a, b in zip(L, L[1:] + L[:1] if ferme else L[1:]))
        return L
    haut = ligne([G(t, .235, .8) for t in (0, 24, 48, 72, 102, 140, 180)])
    ligne([F(0, .165), F(.105, .172, 1.05), F(.195, .182, 1.05), G(66, .160, .9), G(100, .120, .6), G(140, .09, .5), G(180, .09, .5)])
    ligne([F(0, .096, .85), F(.048, .086, 1.15), F(.122, .142, 1.35), F(.222, .162, 1.35), F(.286, .122, 1.2)])           # crête de l'arcade
    ORB = [(.046, .006), (.112, .074), (.228, .100), (.284, .044), (.266, -.066), (.170, -.122), (.072, -.084)]
    orb = [F(x, z, k) for (x, z), k in zip(ORB, (.85, .62, .62, 1.0, 1.25, 1.3, 1.0))]
    lo = ligne(orb, True)
    FO = [(.076, .000), (.130, .050), (.214, .068), (.252, .030), (.236, -.046), (.166, -.092), (.096, -.060)]
    ca, cz = (sum(N.p[i][q] for i in lo) / len(lo) for q in (0, 1))
    lf = []
    for (x, z), i in zip(FO, lo):                                  # le fond de l'orbite : dans le déroulé, le bord ramené vers le centre
        j = N.pt(ca + .78 * (N.p[i][0] - ca), cz + .78 * (N.p[i][1] - cz))
        V3[j], ke[j] = Vector((x, -.150 + .10 * abs(x - .16), z)), .10
        lf.append(j)
    N.e += [(a, b) for a, b in zip(lf, lf[1:] + lf[:1])]
    ligne([F(0, .096, .85), F(0, .030, .95), F(0, -.050, 1.35, -.006)])                                                  # dos du nez
    ligne([F(0, .030, .95), F(.046, .006, .85)])
    nez = [F(0, -.050, 1.35, -.006), F(.030, -.098, 1.2), F(.058, -.178, 1.15), F(.024, -.202, 1.2), F(0, -.182, 1.3, -.010)]
    ligne(nez)
    nf = [(X(0, -.245, -.100, .10), F(0, -.100)[0]), (X(.017, -.245, -.126, .10), F(.017, -.126)[0]), (X(.034, -.245, -.168, .10), F(.034, -.168)[0]), (X(0, -.245, -.164, .10), F(0, -.164)[0])]
    ligne(nf)
    ligne([F(.100, -.152, 1.05), F(.186, -.166, 1.3), F(.262, -.134, 1.3), X(.314, -.120, -.086, 1.2), X(.334, .010, -.058, 1.05), X(.318, .120, -.040, .7)])       # pommette et son arcade
    ligne([F(.284, .044, 1.0), X(.316, -.110, -.020, 1.1), X(.322, .010, -.014, .8), X(.306, .110, .004, .55)])
    ligne([X(.246, -.150, -.176, .42), X(.262, .000, -.130, .30)])                                                      # creux sous la pommette
    ligne([G(66, .160, .9), G(72, .050, .50), G(102, .040, .42), G(140, -.010, .45), G(180, -.010, .5)])                 # tempe creuse
    ligne([F(0, -.226, .8, .012), F(.074, -.224, .9, .010), F(.146, -.216, .9, .006), X(.196, -.190, -.222, .55)])       # au-dessus des dents
    ligne([X(0, -.300, -.318, .12), X(.090, -.288, -.318, .12), X(.158, -.226, -.318, .25), X(.186, -.120, -.262, .25)])
    ligne([F(0, -.402, .7, .012), F(.078, -.400, .75, .010), X(.140, -.232, -.386, .8), X(.196, -.130, -.352, .85), X(.236, -.010, -.282, .7), X(.262, .040, -.180, .6), X(.262, .050, -.075, .5)])
    ligne([F(0, -.440, 1.2), F(.072, -.440, 1.15), X(.140, -.232, -.386, .8)])
    bas = ligne([X(0, -.286, -.500, 1.0), X(.076, -.276, -.496, 1.05), X(.132, -.226, -.462, 1.05), X(.188, -.120, -.412, .95), X(.242, .010, -.340, .9), X(.272, .078, -.255, .8), X(.278, .104, -.150, .6),
                 X(.262, .150, -.075, .45), X(.200, .270, -.085, .4), X(.110, .370, -.080, .4), X(0, .410, -.075, .4)])
    dos = [i for i in (haut[-1], N.pt(math.pi * .30, .09), N.pt(math.pi * .30, -.010), bas[-1])]
    N.e += [(a, b) for a, b in zip(dos, dos[1:])]
    axe = sorted((i for i in range(len(N.p)) if abs(N.p[i][0]) < 1e-6), key=lambda i: -N.p[i][1])
    N.e += [(a, b) for a, b in zip(axe, axe[1:])]
    P2 = lambda L: [N.p[i][:2] for i in L]
    ct = P2(haut) + P2(dos[1:-1]) + P2(reversed(bas)) + P2(reversed(axe[1:-1]))
    tri = N.triangles(ct)
    noir = [P2(lf), P2([poser(*p) for p in nf])]
    for s in (1, -1):
        ids = {i: (m.pt(du_crane((v.x * s, v.y, v.z))) if s > 0 or v.x > 1e-6 else None) for i, v in V3.items()}
        if s > 0:
            un = ids
        ids = {i: (j if j is not None else un[i]) for i, j in ids.items()}
        for a, b, c in tri:
            ce = [sum(N.p[i][q] for i in (a, b, c)) / 3 for q in (0, 1)]
            t = "vide" if any(dans(ce, z) for z in noir) else "os"
            q = (a, b, c) if s > 0 else (a, c, b)
            m.tri(ids[q[0]], ids[q[1]], ids[q[2]], "~vis", t, *(ke[i] for i in q))
        hc = un.setdefault("haut", m.pt(du_crane((0, .06, .235))) if s > 0 else None)
        bc = un.setdefault("bas", m.pt(du_crane((0, -.02, -.235))) if s > 0 else None)
        for L, c, sens in ((haut, hc, 1), (bas, bc, -1)):
            for a, b in zip(L, L[1:]):
                q = (ids[a], ids[b]) if s * sens > 0 else (ids[b], ids[a])
                m.tri(c, *q, "~fer", "vide", .4)


def dents(m):
    n = 12
    C = []
    """Les dents serrées : une bande à part, dents claires, joints creusés, une ligne d'ombre entre les deux mâchoires."""
    for i in range(n + 1):
        x = .134 * math.copysign(abs(-1 + 2 * i / n) ** 1.10, -1 + 2 * i / n)
        dent = i % 2 == 1
        y = -.352 + 3.4 * x * x + (0 if dent else .008)
        cr = .10 * x * x * 10
        k = 1.0 if dent else .52
        C.append([m.pt(du_crane((x, y + dy, z + cr * .12))) for dy, z in ((.012, -.248), (0, -.3115), (.018, -.318), (0, -.3245), (.016, -.388))] + [m.pt(du_crane((x * .8, -.22, -.318)))])
        C[-1].append(k)
    for a, b in zip(C, C[1:]):
        for j in range(6):
            q = (j + 1) % 6
            kj = (.70, 1.15, .10, 1.10, .62, .3)
            m.quad(a[j], a[q], b[q], b[j], "de%d" % (0 if j < 1 else 1 if j < 3 else 2), "dent", a[6] * kj[j], a[6] * kj[q], b[6] * kj[q], b[6] * kj[j])
    for L, s in ((C[0], 1), (C[-1], -1)):
        c = m.pt(sum((m.v[i] for i in L[:6]), Vector()) / 6)
        for j in range(6):
            q = (j + 1) % 6
            m.tri(c, *((L[q], L[j]) if s > 0 else (L[j], L[q])), "dx", "os", .4)


# ================================================================== LE TRICORNE
HB = Vector((0, .004, .798))                                       # centre, à la hauteur du front


def chapeau(m):
    al = random.Random(4)
    ea, eb = .106, .130

    def P(th, dr, z):
        """th = 0 devant ; dr = distance au-delà de la calotte."""
        s, c = math.sin(th), math.cos(th)
        r = 1 / math.sqrt((s / ea) ** 2 + (c / eb) ** 2)
        return tete(HB + Vector((s * (r + dr), -c * (r + dr), z)))
    N = 33
    A = []
    for j in range(N):
        th = 2 * PI * j / N
        t = (1 + math.cos(3 * th)) / 2                             # 1 aux trois cornes, 0 au milieu des bords relevés
        av = (1 + math.cos(th)) / 2
        fo = .012 + .060 * t ** 1.6                                # pli du bas
        eo = .040 + (.108 + .020 * av) * t ** 1.25                 # bord
        eh = .118 - .082 * t ** .85 + .016 * (1 - av)              # le bord de derrière monte plus haut
        us = {5: -.020, 6: -.005, 15: -.024, 16: -.008, 24: -.015, 28: -.010}.get(j, al.uniform(-.004, .003))      # feutre mordu par le temps
        eh += us
        d = Vector((0, 0, 0))
        q = lambda u: (fo + (eo - fo) * u ** .8, -.012 + (eh + .012) * u)
        a, b = q(.82), q(1)
        A.append([m.pt(P(th, -.030, -.010)), m.pt(P(th, fo, -.014)), m.pt(P(th, a[0] + .004, a[1])), m.pt(P(th, b[0] + .004, b[1])),
                  m.pt(P(th, b[0] - .007, b[1] + .001)), m.pt(P(th, a[0] - .010, a[1] - .003)), m.pt(P(th, fo * .55 - .002, .006)), m.pt(P(th, -.030, .010))])
    M_ = len(A[0])
    tags = ("drap_b", "drap", "or", "or", "or", "drap_b", "drap_b", "drap_b")
    for i in range(N):
        a, b = A[i], A[(i + 1) % N]
        for j in range(M_):
            q = (j + 1) % M_
            kj = (.5, .9, 1.0, 1.25, 1.2, .9, .5, .4)
            m.quad(a[j], a[q], b[q], b[j], "ha%d" % (j if j in (0, 1, 2, 3, 4) else 5), tags[j], kj[j], kj[q], kj[q], kj[j])
    # la calotte, basse et carrée
    n = 16
    an = []
    for dr, z in ((.000, -.004), (-.003, .060), (-.016, .096), (-.050, .110)):
        an.append([P(2 * PI * j / n, dr, z + .005 * math.cos(4 * PI * j / n)) for j in range(n)])
    an.append([tete(HB + Vector((0, 0, .106)))])
    m.loft(an, lambda i, j: "cal", "drap", lambda i, j: (.5, .8, 1.15, 1.0, .9)[i], ("cb", "drap_b"))
    # cocarde : un petit doublon et une pierre, sur le bord relevé de sa gauche
    th = math.radians(38)
    c, n_ = P(th, .064, .046), (P(th, .10, .046) - P(th, .03, .028)).normalized()
    u = n_.cross(Vector((0, 0, 1))).normalized()
    w = u.cross(n_)
    R = lambda r, h, N=7: [c + (u * math.sin(2 * PI * j / N) + w * math.cos(2 * PI * j / N)) * r + n_ * h for j in range(N)]
    m.loft([R(.026, -.012), R(.026, .006), R(.017, .010), R(.012, .006), [c + n_ * .015]], lambda i, j: "co%d" % i, lambda i, j: "turquoise" if i == 3 else "or", lambda i, j: (.6, 1.1, 1.35, .7, 1.4)[i], ("cz", "or"))


def meches(m):
    """Des mèches de fumée sombre : elles encadrent le crâne et descendent sur le col."""
    L = [([(.094, .010, .805), (.108, -.010, .735), (.104, -.026, .690), (.092, -.044, .645), (.080, -.056, .606)], .024, .016),
         ([(.100, .058, .806), (.122, .052, .748), (.118, .040, .698), (.104, .026, .652), (.086, .014, .610)], .034, .018),     # la tempe, dans le col
         ([(.052, .100, .806), (.060, .128, .745), (.052, .122, .690), (.044, .104, .640), (.030, .086, .600)], .044, .022)]     # la nuque, dans le col
    for s in (1, -1):
        for q, (ch, la, ep) in enumerate(L):
            c = [tete(Vector((x * s, y, z))) if i < 2 else Vector((x * s, y, z)) for i, (x, y, z) in enumerate(ch)]
            if s < 0:                                              # pas un miroir parfait
                c = [p + Vector((.006, -.004, .012)) * i * .6 for i, p in enumerate(c)]
            fs = (.75, 1.0, .95, .66, 0)
            hors = Vector((s * .8, -.5, 0)) if q < 2 else Vector((s * .2, 1, 0))
            m.balayage(c, lambda i, u: [(la * fs[i], 0), (0, ep * fs[i]), (-la * fs[i], 0), (0, -ep * fs[i])], g=lambda i, j: "me%d%d%d" % (s, q, j // 2), t="meche",
                       k=lambda i, j: (1.25 if j == 1 else .9 if j in (0, 2) else .5) * (1 - .10 * i), haut=tuple(hors), cap0=("b", "meche"), pointe1=True)


def user(c, p):
    """Galon terni : l'or a perdu son éclat par plaques."""
    f = .5 + .5 * math.sin(p.x * 31 + 2.0 * math.sin(p.z * 27 + p.y * 15) + p.y * 21)
    return mel(c, (74, 48, 28), .55 * doux(seg(f, .30, .95)))


def catogan(m):
    """La queue nouée d'un officier : elle tombe droite sur le col, avec son ruban d'or terni."""
    c = [Vector(p) for p in ((0, .150, .812), (0, .212, .786), (0, .243, .735), (0, .226, .655), (.010, .206, .560), (-.004, .196, .450))]
    la, ep = (.034, .032, .024, .034, .026, 0), (.018, .018, .016, .022, .017, 0)
    m.balayage(c, lambda i, u: [(la[i] * a, ep[i] * b) for a, b in ((1, 0), (.5, .87), (-.5, .87), (-1, 0), (-.5, -.6), (.5, -.6))], g=lambda i, j: "ct%d" % (j // 2), t="meche", k=lambda i, j: (1.15 if j in (1, 2) else .75) * (.45 if i < 2 else 1), haut=(0, 1, .2),
               cap0=("b", "meche"), pointe1=True)
    R = lambda z, r, y: [Vector((math.cos(2 * PI * j / 6) * r * 1.12, y + math.sin(2 * PI * j / 6) * r, z)) for j in range(6)]
    m.loft([R(.718, .0245, .238), R(.706, .029, .236), R(.693, .0245, .233)], lambda i, j: "ru%d" % i, "or", lambda i, j: (.8, 1.25, .8)[i], ("r0", "or"), ("r1", "or"))


def tete_piece(P):
    m = Mail()
    visage(m)
    dents(m)
    chapeau(m)
    meches(m)
    catogan(m)
    p = P["Capitaine_Tete"] = Piece("Capitaine_Tete", m, 1600)
    p.reglages = dict(portee=.085, force=.85, bosse=.7, ombres=("Capitaine_Tete",))

    def teinte(q, n, tag, c, k):
        if tag == "os":
            z = (q.z - TETE.z) / S                                 # l'os brunit vers les tempes et la nuque
            return mel(c, (92, 60, 36), .42 * doux(seg(q.y, -.09, .03)) + .16 * seg(z, .02, .24))
        return user(c, q) if tag == "or" else c
    p.teinte = teinte

    m = Mail()
    for s in (1, -1):
        c = Vector((.158 * s, -.262, -.006))
        a = math.radians(19)
        u, w = Vector((math.cos(a) * s, .10, math.sin(a))), Vector((-math.sin(a) * s, 0, math.cos(a)))
        pt = [(-.062, -.006), (-.034, .018), (.012, .030), (.050, .026), (.082, .020), (.046, -.004), (.010, -.024), (-.034, -.022)]
        R = lambda f, h: [du_crane(c + u * (x * f) + w * (z * f) + Vector((0, h, 0))) for x, z in pt]
        m.loft([[du_crane(c + Vector((0, -.030, .002)))], R(.62, -.022), R(1, 0), [du_crane(c + Vector((0, .034, 0)))]], "y", "lueur")
    P["Lueur_Orbites"] = Piece("Lueur_Orbites", m, 80)


# ================================================================== LE MANTEAU
A_ = [(0, .305), (.13, .262), (.24, .232), (.34, .238), (.43, .274), (.50, .304), (.545, .282), (.580, .200), (.612, .122)]
B_ = [(0, .158), (.13, .140), (.24, .130), (.34, .136), (.43, .152), (.50, .156), (.545, .142), (.580, .118), (.612, .094)]
OUV = [(0, .135), (.18, .100), (.30, .072), (.42, .056), (.54, .046), (.612, .034)]
E_ = .84


def corps(psi, z, off=0.0):
    """psi = 0 devant, + vers +X."""
    a, b = adouci(z, A_), adouci(z, B_)
    s, k = math.sin(psi), math.cos(psi)
    n = Vector((s / a, -k / b, 0)).normalized()
    return Vector((a * sp(s, E_), .012 - b * sp(k, E_), z)) + n * off


def psi_de(x, z):
    return math.asin(max(-1, min(1, sp(x / adouci(z, A_), 1 / E_))))


def manteau(P):
    m = Mail()
    al = random.Random(12)
    zs = [None, None, .245, .335, .420, .490, .545, .582, .612]
    ND = 19                                                        # colonnes du drap, d'un bord à l'autre en passant par le dos
    # langues de fumée : une pointe toutes les quatre colonnes, longueurs inégales
    M = 5 + 4 + ND
    PT = [.02, .075, 0.0, .055, .015, .085, .03]
    an, ks = [], []
    for r, z in enumerate(zs):
        li, kk = [], []

        def niveau(j):
            """(hauteur, dérive le long du tour, débord) de la colonne j au rang r"""
            if z is not None:
                return z, 0, 0
            f = (j + 2) % 4
            tip = PT[((j + 2) // 4) % 7]
            bas = tip if f == 2 else .200 + .03 * math.sin(j * 2.3) if f == 0 else .125 + .5 * tip
            u = 1 if r == 0 else .50
            return .245 + (bas - .245) * u, (.115 if f == 2 else .045 if f else .0) * u ** 1.5, (.020 if f == 2 else .004) * u
        J = 0
        for u in (-1, -.45, 0, .45, 1):                            # le gilet sombre, en retrait
            zz, der, deb = niveau(J)
            x = lin(zz, OUV) * u * .98
            li.append(corps(psi_de(x, zz) + der, zz, -.020 + .006 * (1 - abs(u)) + deb))
            kk.append(.9 if u else 1.2)
            J += 1
        for d, o, k in ((0, .010, 1.0), (.017, .016, 1.35)):       # galon du bord +X
            zz, der, deb = niveau(J)
            li.append(corps(psi_de(lin(zz, OUV) + d, zz) + der, zz, o + deb))
            kk.append(k)
            J += 1
        for q in range(ND):
            zz, der, deb = niveau(J)
            p0 = psi_de(lin(zz, OUV) + .019, zz)
            f = (q + .35) / (ND - .3)
            pli = (.011 if q % 2 else -.012) * lin(zz, [(0, 1.9), (.24, 1.5), (.40, .9), (.52, .2), (.60, 0)])
            li.append(corps(p0 + (2 * PI - 2 * p0) * f + der, zz, .008 + pli + deb))
            kk.append(1.42 if q % 2 else .58)
            J += 1
        for d, o, k in ((.017, .016, 1.35), (0, .010, 1.0)):       # galon du bord -X
            zz, der, deb = niveau(J)
            li.append(corps(-psi_de(lin(zz, OUV) + d, zz) + der, zz, o + deb))
            kk.append(k)
            J += 1
        an.append(li)
        ks.append(kk)
    # dedans : la nappe remonte et se ferme
    c = Vector((0, .012, .30))
    fond = [Vector((p.x * .72, .012 + (p.y - .012) * .70, .235)) for p in an[2]]
    an = [[c], fond] + an
    ks = [[.3] * M, [.3] * M] + ks
    m.loft(an, lambda i, j: "dedans" if i < 2 else "gi" if j < 4 else "ga%d" % j if j in (4, 5, 6, M - 1, M - 2, M - 3) else "dr", lambda i, j: "drap_b" if i < 2 or j < 4 else "or" if j in (5, M - 2) else "drap",
           lambda i, j: ks[i][j] if len(ks[i]) > j else 1, None, ("cou", "vide"))
    # col haut : il s'ouvre derrière la tête, deux pointes devant
    n, C = 9, []
    for i in range(n):
        a = math.radians(38 + 284 * i / (n - 1))
        f = abs(i - (n - 1) / 2) / ((n - 1) / 2)                   # 0 au dos, 1 aux pointes
        s, k = math.sin(a), math.cos(a)
        haut = .752 - .040 * f ** 2 + (.012 if f == 1 else 0)
        ra, rb = lin(f, [(0, .150), (.6, .168), (1, .172)]), lin(f, [(0, .196), (.5, .176), (1, .150)])
        dv = Vector((.030 * math.copysign(1, s) * (f == 1), -.020 * (f == 1), 0))
        bas, som = Vector((.128 * s, .014 - .104 * k, .588)), Vector((ra * s, .014 - rb * k, haut)) + dv
        o = Vector((s, -k, 0))
        C.append([m.pt(p) for p in (bas + o * .010, bas.lerp(som, .86) + o * .010, som + o * .006, som - o * .006, bas.lerp(som, .84) - o * .006, bas - o * .012)])
    for a, b in zip(C, C[1:]):
        for j in range(6):
            q = (j + 1) % 6
            kj = (.7, 1.0, 1.3, 1.3, .9, .45)
            m.quad(a[j], a[q], b[q], b[j], "col%d" % j, ("drap", "or", "or", "or", "drap_b", "drap_b")[j], kj[j], kj[q], kj[q], kj[j])
    for L, s in ((C[0], 1), (C[-1], -1)):
        for j in range(1, 5):
            m.tri(L[0], *((L[j + 1], L[j]) if s > 0 else (L[j], L[j + 1])), "colx", "or")
    # revers : deux larges pans pointus bordés d'or
    for s in (1, -1):
        ct = [(.050, .588), (.150, .566), (.196, .520), (.138, .498), (.150, .470), (.074, .300), (.060, .420)]
        plaque(m, [(a * s, z) for a, z in ct], lambda a, z, h: corps(psi_de(a, z), z, .012 + h), .012, .011, "re%d" % s, lambda i: "drap" if i == 2 else "or", 1.05, 1.3, fond=-.006)
    # épaulettes : une coque d'or à godrons courts et rigides
    for s in (1, -1):
        N = 12
        c, nx = Vector((s * .250, .010, .552)), Vector((s * .42, -.10, 1)).normalized()
        u = nx.cross(Vector((0, 1, 0))).normalized()
        w = nx.cross(u)
        R = lambda r, h, mod=0.0: [c + u * (math.cos(2 * PI * j / N) * r * .92) + w * (math.sin(2 * PI * j / N) * r * .98) + nx * (h + .007) * (1 + (mod if j % 2 else -mod)) for j in range(N)]
        m.loft([[c + nx * -.010], R(.074, -.036, .30), R(.080, .002), R(.060, .020), [c + nx * .027]], lambda i, j: "ep%d" % i if i != 1 else "ep1%d" % j, lambda i, j: "or_sombre" if i == 0 else "or" if i < 3 else "drap",
               lambda i, j: (.4, .75 if j % 2 else 1.0, 1.3, 1.25, 1.0)[i])
    # moignons de manche : ils se défont en fumée vers les mains
    for s in (1, -1):
        ch = bezier([(s * .240, .010, .500), (s * .335, -.012, .455), (s * .378, -.055, .385), (s * .372, -.105, .320), (s * .400, -.150, .275)], 1)
        ra = (.062, .066, .052, .030, 0)
        m.balayage(ch, lambda i, x: [(ra[i] * math.sin(2 * PI * j / 6), ra[i] * math.cos(2 * PI * j / 6)) for j in range(6)], g="ma%d" % s, t="drap", k=lambda i, j: (1.1 if j % 2 else .7) * (1 - .12 * i), haut=(0, 1, .2),
                   cap0=("b", "drap"), pointe1=True)
    # martingale : la patte du dos, tenue par la taille
    ct = [(-.112, .366), (-.050, .354), (.050, .354), (.112, .366), (.050, .374), (-.050, .374)]
    plaque(m, ct, lambda a, z, h: corps(PI - psi_de(a, z), z, .021 + h), .012, 0, "mt", "or", 1.1, fond=-.020)
    # jabot : trois rangs de dentelle plissée sous la mâchoire
    for r, (z, la, y) in enumerate(((.452, .026, -.156), (.488, .036, -.158), (.524, .042, -.152))):
        N = 5
        H = [Vector((la * .55 * (-1 + 2 * j / N), y + .016, z + .030)) for j in range(N + 1)]
        B = [Vector((la * (-1 + 2 * j / N), y - (.012 if j % 2 else -.002) + .3 * (la * (-1 + 2 * j / N)) ** 2 * 10, z - .030 * (1 - (abs(-1 + 2 * j / N)) ** 2) + (.006 if j % 2 else 0))) for j in range(N + 1)]
        G = [p + Vector((0, .016, .004)) for p in B]
        jabot(m, H, B, G, r)
    p = P["Capitaine_Manteau"] = Piece("Capitaine_Manteau", m, 1100)
    p.reglages = dict(portee=.10, force=.9, bosse=.7, ombres=("Capitaine_Manteau", "Capitaine_Tete"))

    def teinte(q, n, tag, c, k):
        if tag == "or":
            c = user(c, q)
        """Le bas se perd dans la fumée : de plus en plus sombre ; les moignons de manche aussi."""
        f = 1 - doux(seg(q.z, .03, .40))
        f = max(f, doux(seg(abs(q.x), .345, .41)) * .8)
        return mel(c, (13, 9, 9), .90 * f)
    p.teinte = teinte


def jabot(m, H, B, G, r):
    a, b, c = ([m.pt(p) for p in L] for L in (H, B, G))
    n = len(a) - 1
    for j in range(n):
        m.quad(a[j], b[j], b[j + 1], a[j + 1], "ja%d_%d" % (r, j), "dentelle", .55, 1.3 if j % 2 else .7, .7 if j % 2 else 1.3, .55)
        m.quad(b[j], c[j], c[j + 1], b[j + 1], "jb%d" % r, "dentelle", .6)
        m.quad(c[j], a[j], a[j + 1], c[j + 1], "jc%d" % r, "dentelle", .4)
    m.tri(a[0], c[0], b[0], "jx", "dentelle", .7)
    m.tri(a[n], b[n], c[n], "jx", "dentelle", .7)


# ================================================================== LES MAINS
EM = 1.22                                                          # taille des mains


def main(poing=False, bague=True):
    """Main DROITE dans son repère : poignet à l'origine, doigts vers +Z, paume vers -Y, pouce vers +X (vers l'axe du corps)."""
    m = Mail()

    def os_(pts, ray, ks, nom, n=5, pointe=True, haut=(0, -1, 0)):
        m.balayage(pts, lambda i, u: [(math.sin(2 * PI * j / n) * ray[i], math.cos(2 * PI * j / n) * ray[i] * .92) for j in range(n)], g=nom, t="os", k=lambda i, j: ks[i] * (1.08 if j == 0 else .95), haut=haut,
                   cap0=("b" + nom, "os"), cap1=("e" + nom, "os"), pointe1=pointe)
    ray = (.0112, .0068, .0104, .0060, .0088, .0052, 0)
    ks = (1.2, .72, 1.25, .75, 1.25, .85, 1.3)
    # carpe
    m.loft([[Vector((x, y, z)) for x, y in ((-w, 0), (-w * .5, -.011), (w * .5, -.011), (w, 0), (w * .5, .010), (-w * .5, .010))] for w, z in ((.017, -.030), (.0185, .002), (.026, .018), (.024, .030))], "ca", "os", lambda i, j: (.6, .8, 1.1, .7)[i], ("c0", "os"), ("c1", "os"))
    F = [(.0330, .086, 10, .088, 0), (.0115, .092, 3, .098, 1), (-.0105, .088, -5, .092, 2), (-.0310, .078, -15, .073, 3)]
    for x, zk, ev, lo, q in F:
        k = Vector((x, .004 if q in (1, 2) else .000, zk))
        d = Vector((math.sin(math.radians(ev)), 0, math.cos(math.radians(ev))))
        os_([Vector((x * .55, .002, .020)), Vector((x * .80, .006, .052)), k], (.0074, .0060, .0094), (.8, .75, 1.15), "mc%d" % q, 4, False)
        f = q == 0
        if poing:                                                  # repliés : la deuxième phalange fait face à la victime
            ab = [(0, 14), (0, -84), (0, -188)]
            dirs = [Vector((d.x * .25, -math.cos(math.radians(a)), math.sin(math.radians(a)))) for _, a in ab]
            dirs[0], dirs[2] = Vector((-x * 3.0, -1, .16)), Vector((0, .90, -.42))
        else:                                                      # ouverts et recourbés, comme pour prendre
            cum, dirs = 0, []
            for b in (6 + 3 * q, 20 + 2 * q, 24):
                cum += b
                dirs.append(d * math.cos(math.radians(cum)) - Vector((0, 1, 0)) * math.sin(math.radians(cum)))
        P_ = [k]
        for v, part in zip(dirs, (.44, .38, .26) if poing else (.46, .31, .23)):
            P_.append(P_[-1] + v.normalized() * lo * part)
        pts = [P_[0], P_[0].lerp(P_[1], .5), P_[1], P_[1].lerp(P_[2], .5), P_[2], P_[2].lerp(P_[3], .5), P_[3]]
        if poing:                                                  # le bout du doigt est caché dans la paume
            del pts[5]
        rq = tuple(r * (.88 if q == 3 else 1) * (1.28 if poing else 1) for r in ray)
        os_(pts, rq[:5] + rq[6:] if poing else rq, ks, "do%d" % q, 5, True, haut=(0, -1, .02) if not poing else (1, 0, 0))
        if bague and q == 2:                                       # chevalière : un cercle d'or et une pierre
            a, b = P_[0].lerp(P_[1], .34), P_[0].lerp(P_[1], .62)
            t = (b - a).normalized()
            u = Vector((1, 0, 0)) - t * t.x
            u.normalize()
            w = t.cross(u)
            m.loft([[p + (u * math.cos(2 * PI * j / 6) + w * math.sin(2 * PI * j / 6)) * .0112 for j in range(6)] for p in (a, b)], lambda i, j: "ba%d" % j, "or", lambda i, j: 1.3 if i else .9, ("b0", "or"), ("b1", "or"))
    # pouce
    if poing:
        T_ = [Vector((.020, -.008, .022)), Vector((.043, -.034, .038)), Vector((.028, -.062, .050)), Vector((-.012, -.064, .056))]
    else:
        T_ = [Vector((.018, -.004, .018)), Vector((.050, -.018, .042)), Vector((.074, -.034, .072)), Vector((.078, -.052, .100))]
    pts = [T_[0], T_[0].lerp(T_[1], .5), T_[1], T_[1].lerp(T_[2], .5), T_[2], T_[3]]
    os_(pts, (.0110, .0086, .0122, .0090, .0112, .0070 if poing else 0), ks[:5] + (1.2,), "po", 5, not poing, haut=(0, -1, .1))
    # manchette : revers de drap à deux galons, vide sombre dedans, bas effiloché en fumée
    N = 12
    pr = [(0, -.030, "vide"), (.030, -.022, "vide"), (.0385, -.006, "or"), (.0455, -.010, "or"), (.0440, -.024, "drap"), (.0455, -.058, "or"), (.0440, -.068, "drap"), (.0360, -.098, "drap"), (.024, -.135, "drap_b"), (0, -.075, "drap_b")]
    an = []
    for i, (r, z, _) in enumerate(pr):
        if r == 0:
            an.append([Vector((0, 0, z))])
        else:
            pl = 1 if i < 3 or i == 8 else 0
            an.append([Vector((math.sin(2 * PI * j / N) * r * (1 + (.05 if j % 2 else -.05) * (i > 3)), math.cos(2 * PI * j / N) * r * .86 * (1 + (.05 if j % 2 else -.05) * (i > 3)),
                               z + (((.045, -.012, .030, -.035)[j % 4] + (.010 if j < 6 else 0)) if i == 8 else (.012, -.004, .008, -.010)[j % 4] if i == 7 else 0))) for j in range(N)])
    m.loft(an, lambda i, j: "cu%d" % i if i < 6 else "cuf", lambda i, j: pr[i][2], lambda i, j: (.3, .6, 1.3, 1.25, 1.0, 1.1, .9, .8, .5, .3)[i] * (1 if i < 4 or i > 8 else 1.12 if j % 2 else .78))
    m.transformer(lambda p: p * EM)
    return m


def mains(P):
    def sombre(z0):
        def f(q, n, tag, c, k):
            return mel(c, (13, 9, 9), .92 * (1 - doux(seg(q.z, z0 - .165, z0 - .075))))
        return f
    for nom, cote, b in (("Capitaine_Main_G", 1, 700), ("Capitaine_Main_D", -1, 700), ("Capitaine_Poing_D", -1, 600)):
        m = main("Poing" in nom, cote > 0)
        o = Vector((cote * POIGNET.x, POIGNET.y, POIGNET.z))
        m.transformer(lambda p: o + Vector((-p.x if cote > 0 else p.x, p.y, p.z)))
        p = P[nom] = Piece(nom, m, b)
        p.reglages = dict(portee=.035, force=.85, bosse=.6)
        p.teinte = sombre(POIGNET.z)


def construire(P):
    """Dessiné librement, puis tout le groupe est mis à la hauteur exacte du contrat (1,0 du bas du manteau au sommet du tricorne)."""
    avant = set(P)
    tete_piece(P)
    manteau(P)
    mains(P)
    agrandir([P[n] for n in P if n not in avant], 1.0 / max(v.co.z for v in P["Capitaine_Tete"].bm.verts), REPERES)
