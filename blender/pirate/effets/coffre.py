# -*- coding: utf-8 -*-
"""Groupe COFFRE : coffre de capitaine. Flancs renflés comme une coque, bordages de bois noir, ferrures d'or ancien, plaque de serrure où un
crâne tient le trou de serrure à la place du nez. Largeur 1,0 ; origine = centre du dessous ; charnière derrière."""
import math
import random
from mathutils import Vector, Matrix
from maille import agrandir, Mail, Nappe, Piece, lin, adouci, seg, doux, plaque, direct, retrait, dans, mel, PI
import crane

Z0, Z1 = .052, .418                                                # bas et haut de la caisse
CH = Vector((0, .288, .424))                                       # charnière
REPERES = {"Charniere": tuple(CH)}
NOTES = {"Coffre_Couvercle": "modélisé FERMÉ ; tourner autour de l'axe X passant par Marqueur_Charniere : -105° dans Blender (+105° autour de X dans le cadre du code) = ouvert, penché en arrière",
         "Lueur_Coffre": "nappe de lumière SOUS les pièces : elle ne se voit que par les interstices du tas (et par la fente si le couvercle est entrouvert)",
         "Lueur_Serrure": "le trou de serrure (le nez du crâne) et un liseré qui dépasse derrière la plaque"}


def hx(z):
    return adouci(z, [(.052, .400), (.14, .428), (.24, .445), (.34, .452), (.418, .449)])


def hy(z):
    return adouci(z, [(.052, .226), (.14, .252), (.24, .269), (.34, .276), (.418, .272)])


def devant(a, z, h):
    return Vector((a, -hy(z) - h, z))


def derriere(a, z, h):
    return Vector((a, hy(z) + h, z))


def coin(sx, sy):
    """Tôle pliée sur l'arête : s < 0 sur la grande face, s > 0 sur le petit côté."""
    def f(s, z, h):
        return Vector((sx * (hx(z) + h + min(s, 0)), sy * (hy(z) + h - max(s, 0)), z))
    return f


def cadre(m, coupe, zc, g, t, k=None):
    """Bandeau rectangulaire fermé : coupe = [(débord, z)] ; suit le contour de la caisse à la hauteur zc."""
    A = []
    for d, z in coupe:
        x, y = hx(zc) + d, hy(zc) + d
        A.append([m.pt(p) for p in ((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z))])
    n = len(A)
    fk = k or (lambda i: 1.0)
    for i in range(n):
        a, b = A[i], A[(i + 1) % n]
        for j in range(4):
            q = (j + 1) % 4
            m.quad(a[j], a[q], b[q], b[j], g + "%d_%d" % (i, j), t, fk(i), fk(i), fk((i + 1) % n), fk((i + 1) % n))


def clou(m, carte, a, z, r=.0135, h=.016, base=.012, t="or"):
    """Clou forgé en pointe de diamant."""
    q = [m.pt(carte(a + dx * r, z + dz * r, base - .003)) for dx, dz in ((0, -1), (1, 0), (0, 1), (-1, 0))]
    c = m.pt(carte(a, z, base + h))
    for i in range(4):
        m.tri(q[i], q[(i + 1) % 4], c, "cl%d" % i, t, .8, .8, 1.5)
    m.tri(q[0], q[2], q[1], "clb", t)
    m.tri(q[0], q[3], q[2], "clb", t)


PLQ = [(0, .398), (.072, .392), (.098, .352), (.134, .318), (.122, .238), (.098, .150), (.052, .094), (0, .066)]
PLAQUE = [(-a, z) for a, z in PLQ] + [(a, z) for a, z in reversed(PLQ[1:-1])]
SK = (0, .226, .252)                                               # centre et taille du crâne de la plaque
SER = [(0, -.040), (.040, -.056), (.054, -.096), (.030, -.134), (.066, -.218)]
SER_F = [(0, -.050), (.032, -.063), (.043, -.096), (.022, -.136), (.051, -.209)]
MIR = lambda l: l + [(-a, z) for a, z in reversed(l[1:])]


def corps(P):
    m = Mail()
    al = random.Random(3)
    # la caisse : quatre bordages renflés, joints creux, puis la lèvre, la paroi intérieure et le fond
    xs, ys = [-1, -.52, .10, .60, 1], [-1, .1, 1]
    per = [("av", x) for x in xs[:-1]] + [("d", y) for y in ys[:-1]] + [("ar", -x) for x in xs[:-1]] + [("g", -y) for y in ys[:-1]]

    def an(z, d):
        X, Y = hx(z) + d, hy(z) + d
        return [Vector((u * X, -Y, z)) if c == "av" else Vector((X, u * Y, z)) if c == "d" else Vector((u * X, Y, z)) if c == "ar" else Vector((-X, u * Y, z)) for c, u in per]
    nb, li, kk = 4, [], []
    tons = [[1 + al.uniform(-.24, .26) for _ in per] for _ in range(nb)]
    zs = [Z0 + (Z1 - Z0) * i / nb for i in range(nb + 1)]
    for i in range(nb):
        a, b = zs[i], zs[i + 1]
        if i:
            li.append(an(a, -.013))
            kk.append([.25] * len(per))
        li += [an(a + .008, 0), an(b - .008, 0)]
        kk += [tons[i], [q * .92 for q in tons[i]]]
    li += [an(Z1, -.012), an(Z1, -.040), an(.262, -.046)]
    kk += [[.8] * len(per), [.8] * len(per), [.45] * len(per)]
    n = len(li)
    cote = lambda j: per[j][0]
    m.loft(li, lambda i, j: "%s%d" % (cote(j), i), lambda i, j: "bois" if i < n - 3 else "bois_int", lambda i, j: kk[i][j], ("fond", "bois_int"), ("dedans", "bois_int"))
    # ferrures : socle, bandeau de lèvre (bronze), arêtes pliées à taille fine
    cadre(m, [(-.006, .043), (.018, .043), (.021, .066), (-.004, .078)], .062, "so", "or", lambda i: (.7, .9, 1.3, .8)[i])
    cadre(m, [(-.004, .386), (.012, .390), (.016, .412), (.008, .4215), (-.036, .4215), (-.040, .404)], .404, "le", "bronze", lambda i: (.7, .9, 1.3, 1.2, .9, .6)[i])
    C = [(0, .066), (.108, .066), (.092, .092), (.040, .112), (.021, .160), (.021, .312), (.040, .356), (.092, .374), (.108, .398), (0, .398)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = C if sy < 0 else [(0, .066), (.030, .066), (.026, .240), (.030, .398), (0, .398)]
            ct = c + [(-a, z) for a, z in reversed(c[1:-1])]
            plaque(m, ct, coin(sx, sy), .013, .0055 if sy < 0 else 0, "co%d%d" % (sx, sy), lambda i: "or" if i else "or_sombre", 1.0, 1.35, plis=[(0, len(c) - 1)], fond=-.012)
    # deux pentures devant et derrière : fer de lance vers le bas, ventre au milieu
    B = [(0, .104), (.021, .152), (.012, .200), (.030, .262), (.014, .330), (.028, .396)]
    ct = B + [(-a, z) for a, z in reversed(B[1:])]
    for s in (-1, 1):
        plaque(m, [(s * .268 + a, z) for a, z in ct], devant, .013, .005, "pe%d" % s, lambda i: "or" if i else "or_sombre", 1.0, 1.35, fond=-.014)
        plaque(m, [(s * .268 + a, z) for a, z in ((.022, .100), (.022, .396), (-.022, .396), (-.022, .100))], derriere, .011, 0, "pa%d" % s, "or", .95, fond=-.014)
        clou(m, devant, s * .268, .262, .0145)
        for z in (.084, .386):
            clou(m, coin(s, -1), -.076, z, .0125)
            clou(m, coin(s, -1), .076, z, .0125)
    # poignées de fer forgé sur les petits côtés : elles tiennent toutes seules, rien ne pend
    for s in (-1, 1):
        X = lambda y, z, h: Vector((s * (hx(z) + h), y, z))
        for y in (-.088, .088):
            m.loft([[X(y + a, .268 + b, -.004) for a, b in ((-.024, 0), (0, -.034), (.024, 0), (0, .034))], [X(y + a * .62, .268 + b * .62, .017) for a, b in ((-.024, 0), (0, -.034), (.024, 0), (0, .034))]],
                   lambda i, j: "pt%d" % j, "bronze", lambda i, j: 1.3 if i else .7, ("p0", "bronze"), ("p1", "bronze"))
        ch = [X(-.088, .268, .010), X(-.080, .250, .040), X(-.044, .226, .049), X(0, .218, .050), X(.044, .226, .049), X(.080, .250, .040), X(.088, .268, .010)]
        r = (.009, .0105, .0115, .0135, .0115, .0105, .009)
        m.balayage(ch, lambda i, u: [(r[i], 0), (0, r[i]), (-r[i], 0), (0, -r[i])], g=lambda i, j: "an%d" % j, t="bronze", k=lambda i, j: 1.2 if j in (0, 1) else .8, haut=(s, 0, .15), cap0=("b", "bronze"), cap1=("b", "bronze"))
    # pieds : griffes trapues
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = lambda w, z, d: [Vector((sx * (.372 + d + a * w), sy * (.204 + d + b * w), z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            m.loft([q(.040, 0, .024), q(.047, .016, .020), q(.030, .046, .004)], lambda i, j: "pi%d%d" % (i, j), "bronze", lambda i, j: (.7, 1.3, .7)[i], ("p0", "bronze"), ("p1", "bronze"))
    # plaque de serrure et son crâne en bas-relief
    n = len(PLAQUE)
    h0, h1 = .012, .017
    int_ = retrait(PLAQUE, .009)
    A = [m.pt(devant(a, z, -.014)) for a, z in PLAQUE]
    B = [m.pt(devant(a, z, h0)) for a, z in PLAQUE]
    C2 = [m.pt(devant(a, z, h1)) for a, z in int_]
    int2 = retrait(PLAQUE, .017)
    D2 = [m.pt(devant(a, z, h0 - .002)) for a, z in int2]
    for i in range(n):
        j = (i + 1) % n
        m.quad(A[i], A[j], B[j], B[i], "sf%d" % i, "or", .7, .7, 1.1, 1.1)
        m.quad(B[i], B[j], C2[j], C2[i], "sb%d" % i, "or", 1.35)
        m.quad(C2[i], C2[j], D2[j], D2[i], "sc%d" % i, "or", 1.2, 1.2, .5, .5)
        if 1 < i < n:
            m.tri(A[0], A[i], A[i - 1], "sz", "or_sombre")
    N = Nappe()
    ids = {}
    for i, (a, z) in enumerate(int2):
        q, w = N.pt(a, z, h0 - .002, .75), N.pt(*int2[(i + 1) % n], h0 - .002, .75)
        ids[q] = D2[i]
        N.e.append((q, w))
    sk = crane.relief(N, .030, SK[0], SK[1], SK[2], h0 - .002, dents=False, serrure=(MIR(SER), MIR(SER_F)))
    trou = [(SK[0] + a * SK[2], SK[1] + z * SK[2]) for a, z in MIR(SER)]
    N.poser(m, devant, int2, lambda a, b, h: "~crane" if dans((a, b), sk) else "champ",
            lambda a, b, h: "or_sombre" if not dans((a, b), sk) else "vide" if (h < h0 + .0045 and abs(a) < .072 and .19 < b < .245) or dans((a, b), trou) else "or", ids=ids)
    P["Coffre_Corps"] = Piece("Coffre_Corps", m, 1500)
    P["Coffre_Corps"].reglages = dict(portee=.10, ombres=("Coffre_Corps",))
    P["Coffre_Corps"].teinte = usure

    # lumière de la serrure
    m = Mail()
    li = MIR(SER_F)
    carte = lambda a, z, h: devant(SK[0] + a * SK[2], SK[1] + z * SK[2], h)
    pris(m, li, carte, h0 - .001, h0 + .019, "t")
    c = [(a * 1.0, z) for a, z in retrait(PLAQUE, -.0042)]
    c = [c[i] for i in (0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13)]
    pris(m, c, devant, -.010, .0045, "l")
    P["Lueur_Serrure"] = Piece("Lueur_Serrure", m, 80)


def pris(m, ct, carte, h0, h1, g, t="lueur"):
    """Prisme plat : contour quelconque."""
    ct = direct(ct)[0]
    n = len(ct)
    A, B = [m.pt(carte(a, z, h0)) for a, z in ct], [m.pt(carte(a, z, h1)) for a, z in ct]
    for i in range(n):
        j = (i + 1) % n
        m.quad(A[i], A[j], B[j], B[i], g + "f%d" % i, t)
    N = Nappe()
    ids = [N.pt(a, z) for a, z in ct]
    N.e += [(ids[i], ids[(i + 1) % n]) for i in range(n)]
    for a, b, c in N.triangles(ct):
        m.tri(B[a], B[b], B[c], g + "d", t)
        m.tri(A[a], A[c], A[b], g + "z", t)


def usure(p, n, tag, c, k):
    """Le bois est plus sombre vers le bas et près des ferrures, l'or garde de la crasse brune dans le bas."""
    if tag == "bois":
        return mel(c, (16, 10, 9), .38 * (1 - seg(p.z, .06, .26)))
    if tag in ("or", "bronze", "or_sombre"):
        c = mel(c, (58, 37, 22), .36 * (1 - seg(p.z, .04, .22)))
        # vert-de-gris : des plaques irrégulières dans les creux et vers le bas, jamais sur les arêtes polies ni sur le crâne
        f = .5 + .5 * math.sin(p.x * 23 + 1.7 * math.sin(p.z * 19 + p.y * 11) + p.y * 17)
        f *= (1 - doux(seg(k, .9, 1.2))) * (.35 + .65 * (1 - seg(p.z, .05, .42)))
        if abs(p.x) < .10 and p.y < -.2 and p.z < .40:
            f *= .25
        return mel(c, (52, 104, 90), .62 * doux(seg(f, .30, .85)))
    return c


# ================================================================== COUVERCLE
ZB, JU, LB = .4245, .026, .286                                     # bas du couvercle, jupe droite, demi-profondeur


def haut_de(x):
    return .206 + .046 * (abs(x) / .45) ** 2.2                      # tonture : le dos se relève aux deux bouts, comme un pont de galion


def arc(t, x, d=0.0):
    """t = 0 devant en bas .. 1 derrière en bas ; d = débord. La jupe est droite puis le bombé commence."""
    s = PI * t
    c, w = math.cos(s), math.sin(s)
    c = math.copysign(abs(c) ** .82, c)
    return Vector((x, -(LB + d) * c, ZB + JU * min(1, w / .12) + (haut_de(x) + d) * w ** .92 if w > 1e-6 else ZB))


def ruban(m, x, larg, ep, g, t, ns, enf=-.010, k=1.0, t0=0.0, t1=1.0):
    """Penture qui épouse le bombé."""
    li = []
    for i in range(ns + 1):
        q = t0 + (t1 - t0) * i / ns
        li.append([arc(q, x - larg / 2, enf), arc(q, x - larg / 2 * .92, ep), arc(q, x + larg / 2 * .92, ep), arc(q, x + larg / 2, enf)])
    m.loft(li, lambda i, j: g + ("%d" % j if j != 1 else "dessus"), lambda i, j: t, lambda i, j: k * (1.25 if j in (1, 2) else .7), (g + "a", t), (g + "b", t))


def bouts(m, coupe, xs, n):
    """Ferme les deux bouts de la coque en arche (cachés par les demi-lunes)."""
    deb = len(m.v) - n * len(xs)
    c = [(p.y, p.z) for p in coupe(xs[0])]
    N = Nappe()
    ids = [N.pt(a, z) for a, z in c]
    N.e += [(ids[i], ids[(i + 1) % n]) for i in range(n)]
    for a, b, d in N.triangles(c):
        m.tri(deb + a, deb + b, deb + d, "fa", "bois_int")
        f = deb + n * (len(xs) - 1)
        m.tri(f + a, f + d, f + b, "fb", "bois_int")


def couvercle(P):
    m = Mail()
    al = random.Random(8)
    nd, X = 7, .440
    # douves : arêtes et joints creux ; la coupe est une boucle (dehors puis dedans), tirée dans la longueur
    ts = [(0, 0, 1.0)]
    for i in range(nd):
        a, b = i / nd, (i + 1) / nd
        if i:
            ts.append((a, -.011, .22))
        ts += [(a + (.013 if i else .035), 0, 1.0), (b - (.013 if i < nd - 1 else .035), 0, 1.0)]
    ts.append((1, 0, 1.0))
    dd = [1, .86, .79, .72, .645, .57, .50, .43, .355, .28, .21, .14, 0]
    xs = [-X, -.22, .20, X]
    ton = [[1 + al.uniform(-.24, .26) for _ in range(nd)] for _ in xs]

    def coupe(x):
        return [arc(t, x, d) for t, d, _ in ts] + [arc(t, x, -.024) - Vector((0, 0, 0)) for t in dd]
    no = len(ts)

    def kk(i, j):
        if j < no:
            t, d, k = ts[j]
            return k * (ton[i][min(nd - 1, int(t * nd))] if k > .5 else 1)
        return 1.0 if (j - no) % 2 == 0 else .30
    m.loft([coupe(x) for x in xs], lambda i, j: "o%d" % j if j < no - 1 else "bas" if j in (no - 1, no + len(dd) - 1) else "in", lambda i, j: "bois" if j < no - 1 else "bois_int", kk, None, None)
    bouts(m, coupe, xs, len(ts) + len(dd))
    # les deux bouts (demi-lunes pleines, un peu bombées), et leur cercle d'or
    dm = [0, .09, .2, .32, .44, .56, .68, .8, .91, 1]
    for s in (-1, 1):
        f = lambda t, x, d: arc(t, x, d)
        li = [[f(t, s * (X - .020), -.012) for t in dm], [f(t, s * (X + .002), -.008) for t in dm], [Vector((s * (X + .010), q.y * .72, ZB + .012 + (q.z - ZB) * .72)) for q in (f(t, s * X, 0) for t in dm)]]
        m.loft(li, lambda i, j: "e%d%d" % (s, i), "bois", lambda i, j: (.5, .75, 1.05)[i], ("ei", "bois_int"), ("ee%d" % s, "bois"))
        ruban(m, s * (X - .001), .036, .015, "bo%d" % s, "or", 9, -.012, 1.05)
        ruban(m, s * .268, .044, .012, "pe%d" % s, "or", 9, -.012)
        for t in (.075, .30):
            clou_arc(m, t, s * .268)
    # bandeau du bas
    A = []
    for d, z in ((-.006, ZB + .0005), (.012, ZB + .0005), (.015, ZB + .018), (-.004, ZB + .025)):
        x, y = X + d + .004, LB + d
        A.append([m.pt(p) for p in ((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z))])
    for i in range(4):
        a, b = A[i], A[(i + 1) % 4]
        for j in range(4):
            q = (j + 1) % 4
            m.quad(a[j], a[q], b[q], b[j], "bd%d_%d" % (i, j), "or", (.7, 1.0, 1.3, .8)[i], None, (.7, 1.0, 1.3, .8)[(i + 1) % 4], (.7, 1.0, 1.3, .8)[(i + 1) % 4])
    # moraillon : une langue d'or qui descend sur le haut de la plaque
    MO = [(0, .364), (.020, .380), (.028, .406), (.018, .440), (.036, .470), (.022, .500), (0, .524)]
    ct = MO + [(-a, z) for a, z in reversed(MO[1:-1])]

    def mor(a, z, h):
        y = -LB - .006 - .008 * seg(z, .43, .45) if z < .452 else arc(max(.02, .06 + (z - .452) * 1.15), 0, 0).y - .004
        return Vector((a, min(y, -LB + .10) - h, z))
    plaque(m, ct, mor, .014, .0055, "mo", "or", 1.05, 1.4, fond=-.004)
    # charnières
    for s in (-1, 1):
        m.revolution([(.0125, -.042), (.0125, .042)], 6, axe="X", centre=(s * .268, CH.y + .006, CH.z + .002), g=lambda i, j: "ch%d" % j, t="bronze", k=lambda i, j: 1.0, cap0=("c", "bronze"), cap1=("c", "bronze"))
    p = P["Coffre_Couvercle"] = Piece("Coffre_Couvercle", m, 900)
    p.reglages = dict(portee=.10)

    def teinte(q, n, tag, c, k):
        if tag in ("or", "bronze"):                                # patine : crasse brune en nappes, un peu de vert-de-gris près du bas
            f = .5 + .5 * math.sin(q.x * 17 + 2.1 * math.sin(q.z * 15 + q.y * 9) + q.y * 13)
            c = mel(c, (70, 44, 24), .52 * doux(seg(f, .35, .95)) * (.55 + .45 * abs(n.y)))
            return mel(c, (52, 104, 90), .50 * doux(seg(1 - f, .55, .95)) * (1 - seg(q.z, ZB + .01, ZB + .16)))
        """L'intérieur garde la lumière chaude du trésor, plus vive près de la charnière et au milieu."""
        if tag == "bois_int":
            f = (1 - seg(q.z, ZB, ZB + .24)) * .55 + .25
            return mel(c, (168, 104, 40), f * (1 - .55 * abs(q.x) / .45))
        return c
    p.teinte = teinte


def clou_arc(m, t, x, r=.0145, h=.015, base=.011, tag="or"):
    dt = r / .74
    q = [m.pt(arc(t + b * dt, x + a * r, base - .004)) for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0))]
    c = m.pt(arc(t, x, base + h))
    for i in range(4):
        m.tri(q[i], q[(i + 1) % 4], c, "cl%d" % i, tag, .8, .8, 1.5)
    m.tri(q[0], q[2], q[1], "clb", tag)
    m.tri(q[0], q[3], q[2], "clb", tag)


# ================================================================== LE TRÉSOR
def tas(x, y):
    """Hauteur du tas : bombé, un peu plus haut derrière et à droite."""
    u, v = min(1, abs(x) / .405), min(1, abs(y) / .232)
    return .402 + (.128 + .022 * x / .4 + .020 * y / .23) * (1 - u ** 2.4) * (1 - v ** 2.2)


def normale(x, y):
    e = .01
    return Vector((tas(x - e, y) - tas(x + e, y), tas(x, y - e) - tas(x, y + e), 2 * e)).normalized()


def jeton(m, c, n, r, e, lis, tag, k, ph=0.0, N=8):
    """Une pièce : tranche fine, listel clair et champ sombre pour les plus visibles."""
    n = n.normalized()
    u = n.orthogonal().normalized()
    w = n.cross(u)
    R = lambda q, h: [c + (u * math.cos(2 * PI * j / N + ph) + w * math.sin(2 * PI * j / N + ph)) * q + n * h for j in range(N)]
    A, B = [m.pt(p) for p in R(r * .98, -e / 2)], [m.pt(p) for p in R(r, e / 2)]
    for j in range(N):
        q = (j + 1) % N
        m.quad(A[j], A[q], B[q], B[j], "t%d" % (j // 2), tag, .55 * k, .55 * k, 1.25 * k, 1.25 * k)
    for j in range(1, N - 1):
        m.tri(A[0], A[j + 1], A[j], "z", tag, .5)
        if not lis:
            m.tri(B[0], B[j], B[j + 1], "h", tag, 1.05 * k)
    if lis:
        C = [m.pt(p) for p in R(r * .70, e * .22)]
        for j in range(N):
            q = (j + 1) % N
            m.quad(B[j], B[q], C[q], C[j], "li%d" % j, tag, 1.35 * k, 1.35 * k, .45 * k, .45 * k)
        for j in range(1, N - 1):
            m.tri(C[0], C[j], C[j + 1], "h", tag, .85 * k)


def joyau(m, c, n, r, tag, N=6):
    n = n.normalized()
    u = n.orthogonal().normalized()
    w = n.cross(u)
    R = lambda q, h: [c + (u * math.cos(2 * PI * j / N) + w * math.sin(2 * PI * j / N)) * q + n * h for j in range(N)]
    m.loft([[c - n * r * .85], R(r, 0), R(r * .60, r * .42)], lambda i, j: "j%d_%d" % (i, j), tag, lambda i, j: (.4, 1.0 + .35 * (j % 2), 1.5 - .5 * (j % 2))[i], None, ("jt", tag))


TROUS = {(1, 1), (1, 6), (1, 8), (1, 11), (2, 0), (2, 5), (2, 9), (2, 12), (3, 3), (3, 9), (3, 12)}       # creux du tas d'où sort la lumière


def rond(N, j, f):
    """Point j sur N d'un contour presque rectangulaire (l'intérieur de la caisse), réduit de f."""
    a = 2 * PI * (j + .5) / N
    ca, sa = math.cos(a), math.sin(a)
    q = max(abs(ca), abs(sa)) ** -.86
    return .402 * f * ca * q, .226 * f * sa * q


def tresor(P):
    m = Mail()
    al = random.Random(21)
    # l'assise : une nappe d'or bosselée, avec des creux d'où monte la lueur
    N, li, ks = 14, [], []
    for r, f in enumerate((1.0, .97, .76, .50, .24)):
        an, kk = [], []
        for j in range(N):
            x, y = rond(N, j, f)
            creux = (r, j) in TROUS
            z = .33 if r == 0 else tas(x, y) + (-.056 if creux else al.uniform(-.006, .012)) - (.012 if r == 1 else 0)
            an.append(Vector((x, y, z)))
            kk.append(.3 if creux or r == 0 else al.choice((.6, .85, 1.15)))
        li.append(an)
        ks.append(kk)
    li.append([Vector((0, 0, tas(0, 0)))])
    ks.append([1.0] * N)
    m.loft(li, lambda i, j: "~tas", "or_vif", lambda i, j: ks[i][j], ("tb", "or_sombre"))
    # les pièces : une couche posée, une couche jetée, deux plantées sur la tranche
    pose_ = [(-.320, -.160), (-.225, -.172), (-.075, -.176), (.012, -.150), (.165, -.176), (.250, -.160), (-.300, -.030), (-.050, -.045), (.330, -.020), (-.190, .040), (.020, .060), (.330, .120), (-.100, .150), (.130, .160)]
    jete = [(-.255, -.105), (.150, -.100), (-.010, -.095), (-.115, .045), (.075, .075), (-.320, .085)]
    for i, (x, y) in enumerate(pose_ + jete):
        haut = i >= len(pose_)
        n, a = normale(x, y), al.uniform(0, 2 * PI)
        n = (n + Vector((math.cos(a), math.sin(a) - .35, 0)) * (al.uniform(.35, .75) if haut else al.uniform(.08, .30))).normalized()
        r = al.uniform(.058, .070)
        jeton(m, Vector((x, y, tas(x, y) + (.026 if haut else .009))), n, r, .016, haut or i in (1, 3, 5), "or_vif", al.uniform(.80, 1.10), al.uniform(0, 1))
    for x, y, az, pe in ((-.215, .110, .5, .35), (.045, .155, -.4, .25)):
        jeton(m, Vector((x, y, tas(x, y) + .034)), Vector((math.sin(az), -math.cos(az), pe)), .068, .016, True, "or_vif", 1.0, .3)
    # un calice couché, à moitié enseveli
    (cx, cy, _), ax = OBJETS[0], Vector((.50, -.40, .76)).normalized()
    c = Vector((cx, cy, tas(cx, cy) - .012))
    d = len(m.v)
    m.revolution([(.028, .004), (.015, .022), (.046, .050), (.060, .112), (.050, .112), (.034, .062)], 7, g=lambda i, j: "ca%d" % (2 if i in (1, 2) else i), t=lambda i, j: "or_vif" if i < 4 else "or_sombre",
                 k=lambda i, j: (1.2, .7, 1.0, 1.45, 1.2, .3)[i], cap0=("cb", "or_vif"), cap1=("cf", "or_sombre"))
    q = Vector((0, 0, 1)).rotation_difference(ax).to_matrix()
    m.transformer(lambda p: c + q @ p, d)
    for (x, y, r), n, t in zip(OBJETS[1:], ((-.25, -.75, .8), (.2, -.8, .75), (.3, -.7, .8)), ("turquoise", "grenat", "turquoise")):
        joyau(m, Vector((x, y, tas(x, y) + r * .62)), Vector(n), r, t)
    P["Coffre_Or"] = Piece("Coffre_Or", m, 1100)
    P["Coffre_Or"].reglages = dict(portee=.07, force=1.0, bosse=.5)
    # la lumière dessous : elle affleure dans les creux et le long des parois
    m = Mail()
    N = 10
    an = lambda f, dz: [Vector((x, y, tas(x, y) + dz)) for x, y in (rond(N, j, f) for j in range(N))]
    m.loft([[Vector((p.x, p.y, .30)) for p in an(1, 0)], an(1, -.034), an(.70, -.030), [Vector((0, 0, tas(0, 0) - .030))]], "lu", "lueur", None, ("lb", "lueur"))
    P["Lueur_Coffre"] = Piece("Lueur_Coffre", m, 60)


OBJETS = [(.225, .030, .06), (-.150, -.100, .050), (.085, -.140, .038), (.310, -.120, .032)]      # calice, puis trois joyaux (x, y, rayon)


def construire(P):
    avant = set(P)
    corps(P)
    couvercle(P)
    tresor(P)
    agrandir([P[n] for n in P if n not in avant], .5 / max(v.co.x for v in P["Coffre_Corps"].bm.verts), REPERES)      # largeur 1,0, poignées comprises
