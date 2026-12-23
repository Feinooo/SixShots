# -*- coding: utf-8 -*-
"""MOSQUITO : objets des finishers (la Reine, l'essaim, nervures, perle). Tout est calculé ici, rien d'extérieur.
blender -b --factory-startup -P build_effets.py      -> Mosquito_Effets.fbx, fiche.json, temoins.json   (~10 s)
Repère : +Z haut, -Y avant (la tête), +X = gauche de l'insecte. Chaque groupe est monté à l'origine (groupes superposés)."""
import bpy
import json
import math
import os
import random
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt

D = os.path.dirname(os.path.abspath(__file__))
FBX, FICHE = os.path.join(D, "Mosquito_Effets.fbx"), os.path.join(D, "fiche.json")
exec(compile(open(os.path.join(D, "maille.py"), encoding="utf-8").read(), "maille.py", "exec"))

BUDGET = {"Reine_Corps": 1600, "Reine_Abdomen_1": 900, "Reine_Abdomen_2": 900, "Reine_Abdomen_3": 900, "Reine_Abdomen_4": 900,
          "Lueur_Abdomen_1": 500, "Lueur_Abdomen_2": 500, "Lueur_Abdomen_3": 500, "Lueur_Abdomen_4": 500, "Reine_Trompe": 350, "Lueur_Aiguille": 60,
          "Reine_Membrane_G": 500, "Reine_Membrane_D": 500, "Reine_Nervure_G": 700, "Reine_Nervure_D": 700, "Reine_Cuisse": 220, "Reine_Tibia": 220,
          "Reine_Tarse": 220, "Lueur_Yeux": 400, "Moustique": 260, "Moustique_Aile_G": 24, "Moustique_Aile_D": 24, "Moustique_Pose": 300,
          "Nervures_Corps": 600, "Perle": 120}
TOTAUX = {"abdomen (coque)": (["Reine_Abdomen_%d" % i for i in range(1, 5)], 900), "abdomen (lumière)": (["Lueur_Abdomen_%d" % i for i in range(1, 5)], 500)}
P, REPERES = {}, {"Origine": (0, 0, 0), "Haut": (0, 0, 1), "Avant": (0, -1, 0)}
rad = math.radians


# ================================================================== PETITS OUTILS
def bande(m, A, B, g, t, ka=1.0, kb=1.0):
    """Couture entre deux files de sommets de tailles différentes (A parcourue à l'envers, B à l'endroit)."""
    i = j = 0
    na, nb = len(A) - 1, len(B) - 1
    while i < na or j < nb:
        if j >= nb or (i < na and (i + 1) / na <= (j + 1) / nb + 1e-9):
            m.tri(A[i + 1], A[i], B[j], g, t, ka, ka, kb)
            i += 1
        else:
            m.tri(B[j], B[j + 1], A[i], g, t, kb, kb, ka)
            j += 1


def coque(m, ext, int_, g, t, k=None, g_int="int", t_int="laque_b", g_bord="bord", t_bord="laque"):
    """Coque épaisse : nappe extérieure ext[i][j], nappe intérieure int_[i][j] (plus grossière), quatre bords cousus."""
    fg = g if callable(g) else (lambda i, j: g)
    ft = t if callable(t) else (lambda i, j: t)
    fk = k if k else (lambda i, j: 1.0)
    E, I = [[m.pt(p) for p in l] for l in ext], [[m.pt(p) for p in l] for l in int_]
    for i in range(len(E) - 1):
        for j in range(len(E[0]) - 1):
            m.quad(E[i][j], E[i][j + 1], E[i + 1][j + 1], E[i + 1][j], fg(i, j), ft(i, j), fk(i, j), fk(i, j + 1), fk(i + 1, j + 1), fk(i + 1, j))
    for i in range(len(I) - 1):
        for j in range(len(I[0]) - 1):
            m.quad(I[i][j + 1], I[i][j], I[i + 1][j], I[i + 1][j + 1], g_int, t_int)
    bande(m, E[0], I[0], g_bord + "0", t_bord)
    bande(m, I[-1], E[-1], g_bord + "1", t_bord)
    bande(m, [l[-1] for l in E], [l[-1] for l in I], g_bord + "2", t_bord)
    bande(m, [l[0] for l in I], [l[0] for l in E], g_bord + "3", t_bord)


def base_de(axe, haut=(0, 0, 1)):
    """Matrice (cote, haut, axe) : l'axe z local devient `axe`."""
    a = Vector(axe).normalized()
    c = Vector(haut).cross(a)
    c = c.normalized() if c.length > 1e-6 else Vector((1, 0, 0))
    return Matrix((c, a.cross(c), a)).transposed()


def ellipsoide(m, centre, B, r, n, lat, g="e", t="laque", k=None):
    """r = demi-axes dans la base B (l'axe z local = le pôle) ; lat = nombre de bandes."""
    c = Vector(centre)
    an = []
    for i in range(lat + 1):
        th = PI * i / lat
        if i in (0, lat):
            an.append([c + B @ Vector((0, 0, r[2] * math.cos(th)))])
        else:
            an.append([c + B @ Vector((r[0] * math.sin(th) * math.cos(2 * PI * j / n), r[1] * math.sin(th) * math.sin(2 * PI * j / n), r[2] * math.cos(th))) for j in range(n)])
    m.loft(an, g, t, k)


def tube(m, pts, ray, n, g="t", t="laque", k=None, haut=(0, 0, 1), aplat=1.0, phase=0.0, cap0=None, cap1=None):
    """Tube de rayon variable le long de pts ; rayon 0 au bout = pointe. t / g : valeur ou fonction (bande, côté)."""
    f = ray if callable(ray) else (lambda u: lin(u, ray))
    N = len(pts) - 1

    def sec(i, u):
        r = f(u)
        return [(r * math.cos(phase + 2 * PI * j / n), r * aplat * math.sin(phase + 2 * PI * j / n)) for j in range(n)]
    p0, p1 = f(0) <= 1e-6, f(1) <= 1e-6
    t0, t1 = (t(0, 0), t(N - 1, 0)) if callable(t) else (t, t)
    m.balayage(pts, sec, g, t, k, haut, cap0 or ("c0", t0), cap1 or ("c1", t1), p0, p1)


def lame(m, a, b, larg, ep, nor, g, t, k0=1.0, k1=1.0, creux=0.0):
    """Lame fine à 3 arêtes de a (base) vers b (pointe) : un tétraèdre étiré, fermé (4 triangles)."""
    a, b, nor = Vector(a), Vector(b), Vector(nor).normalized()
    c = (b - a).cross(nor).normalized()
    i, j, h, q = m.pt(a + c * larg / 2), m.pt(a - c * larg / 2), m.pt(a + (b - a) * .42 + nor * ep), m.pt(b)
    m.tri(i, j, q, g + "x", t, k0, k0, k1)
    m.tri(i, q, h, g, t, k0, k1, k0)
    m.tri(j, h, q, g, t, k0, k0, k1)
    m.tri(i, h, j, g + "y", t, k0)


def penne(m, a, b, larg, ep, nor, g, t, k0=1.0, k1=1.0):
    """Barbe de plume : feuille étroite à la base, large au tiers, pointue ; fermée (6 triangles)."""
    a, b, nor = Vector(a), Vector(b), Vector(nor).normalized()
    c = (b - a).cross(nor).normalized()
    q = a + (b - a) * .38
    i, j, l, r, h = m.pt(a), m.pt(b), m.pt(q + c * larg / 2), m.pt(q - c * larg / 2), m.pt(q + nor * ep)
    km = (k0 + k1) / 2
    for x, y, z, kx, ky, kz, gg in ((i, l, h, k0, km, km, g), (l, j, h, km, k1, km, g), (j, r, h, k1, km, km, g), (r, i, h, km, k0, km, g), (i, r, l, k0, km, km, g + "d"), (r, j, l, km, k1, km, g + "d")):
        m.tri(x, y, z, gg, t, kx, ky, kz)


# ================================================================== LA REINE : CORPS
YE = (.021, -.186, -.048)                                          # centre d'un oeil
AXE_OEIL = (.76, -.60, .20)
R_OEIL = (.0355, .0475, .031)                                        # largeur, hauteur, saillie
PIV_TROMPE = (0, -.214, -.084)
DIR_TROMPE = Vector((0, -.40, -.92)).normalized()
PIV_AILE = (.066, -.014, .064)
HANCHES = [(.040, -.080, -.086), (.050, -.012, -.094), (.044, .056, -.082)]
PATTES = [(.062, -.100, -.122), (.082, -.016, -.128), (.068, .076, -.116)]

# profil du thorax : y, demi-largeur, dessus, dessous (bosse en avant de l'attache des ailes : elle surplombe la tête)
TX = [(-.140, .024, -.020, -.064), (-.126, .044, .024, -.078), (-.100, .064, .070, -.090), (-.060, .079, .102, -.098), (-.010, .085, .112, -.100),
      (.040, .080, .100, -.095), (.080, .066, .070, -.082), (.108, .048, .034, -.068), (.128, .030, .000, -.054)]
COL = [-180, -150, -120, -94, -68, -42, -27, -6, 6, 27, 42, 68, 94, 120, 150]


def surf_thorax(y, a, e=0.0):
    w, zt, zb = (adouci(y, [(q[0], q[k]) for q in TX]) for k in (1, 2, 3))
    zc = lin(y, [(-.14, -.040), (-.05, -.012), (.05, -.010), (.128, -.026)])
    s, c = math.sin(a), math.cos(a)
    h = (zt - zc) if c > 0 else (zc - zb)
    return Vector((w * sp(s, .92), y, zc + h * sp(c, .96))) + Vector((s, 0, c)) * e


def reine_corps():
    m = Mail()
    # ---- thorax : cinq plaques qui se recouvrent, liseré d'argent, lyre d'argent sur le dos
    plaques = [(-.136, -.106, .012), (-.106, -.052, .009), (-.052, .018, .010), (.018, .072, .010), (.072, .112, .009)]
    an, info = [], []
    for q, (y0, y1, e) in enumerate(plaques):
        for u, f, quoi in ((0.0, 0.0, "a"), (.45, .55, "p"), (.86, 1.0, "p"), (1.0, 1.02, "lis"), (1.0, 0.0, "saut")):
            if (u == 0 and q > 0) or (u == .45 and q in (0, 4)):
                continue
            y = y0 + (y1 - y0) * u
            an.append([surf_thorax(y + (.010 * (1 - math.cos(rad(a))) * (u > .4) if abs(a) < 120 else .010), rad(a + (0 if abs(a) not in (27, 42) else math.copysign((-15 + 25 * doux(seg(y, -.115, -.030)) - 24 * doux(seg(y, .000, .070))) * (1 if abs(a) == 27 else .80), a))),
                                   e * f * (1 - doux(seg(abs(a), 84, 128)))) for a in COL])
            info.append((q, quoi))
    an.append([Vector((0, .134, -.030))])
    an.insert(0, [Vector((0, -.142, -.044))])
    info = [(0, "a")] + info + [(9, "fin")]

    def mat(i, j):
        q, quoi = info[i + 1]
        a = COL[j] + 1e-3
        if quoi == "lis" and -94 <= a <= 94 - 26 + 1:
            return "argent" if q in (0, 3) or j in (5, 9) and q < 3 else "laque"
        if quoi == "saut":
            return "laque_b"
        if q in (1, 2) and j in (5, 9):
            return "argent"
        return "laque" if -121 < a < 120 else "laque_b"
    pc = lambda i, j: 1.55 if 0 < i < len(info) and info[i][1] == "lis" and abs(COL[j]) < 95 else 1.0
    m.loft(an, lambda i, j: "%s%d" % ("l" if info[i + 1][1] in ("lis", "saut") else "t", info[i + 1][0] if info[i + 1][1] != "saut" else info[i + 1][0] + 20), mat, pc)

    # ---- cou
    tube(m, [(0, -.120, -.036), (0, -.140, -.045), (0, -.160, -.050)], [(0, .024), (.5, .017), (1, .024)], 6, "cou", lambda i, j: "argent" if i == 0 else "laque_b")
    # ---- tête : petite, tout en yeux ; bande d'argent entre les yeux
    tete = [(-.142, .016, .012), (-.158, .030, .032), (-.182, .034, .042), (-.206, .025, .036), (-.224, .011, .016)]
    an = [[Vector((0, -.138, -.050))]]
    for y, w, h in tete:
        an.append([Vector((w * math.sin(rad(a)), y, -.050 + (h if abs(a) < 90 else h * 1.02) * math.cos(rad(a)))) for a in (-180, -130, -85, -45, -14, 14, 45, 85, 130)])
    an.append([Vector((0, -.230, -.056))])
    m.loft(an, "tete", lambda i, j: "argent" if j == 4 and i >= 1 else "laque")
    # ---- globes sombres des yeux (les facettes de lumière sont posées dessus) et leur cerne d'argent
    for s in (1, -1):
        B = base_de((AXE_OEIL[0] * s, AXE_OEIL[1], AXE_OEIL[2]), (.42 * s, 0, 1))
        ellipsoide(m, (YE[0] * s, YE[1], YE[2]), B, [r * .985 for r in R_OEIL], 9, 5, "oe%d" % s, "oeil")
    # ---- antennes : une tige arquée et des plumes larges, espacées, comme un diadème
    for s in (1, -1):
        ch = bezier([(.012 * s, -.210, -.020), (.038 * s, -.242, .034), (.098 * s, -.250, .104), (.186 * s, -.222, .148), (.270 * s, -.170, .146)], 2)
        ellipsoide(m, (.013 * s, -.209, -.018), base_de((s * .4, -.6, .7)), (.0105, .0105, .009), 6, 3, "ped%d" % s, "argent")
        tube(m, ch, [(0, .0056), (.6, .0040), (1, 0)], 3, "ant%d" % s, "laque", lambda i, j: 1.25)
        for q in range(9):
            u = .17 + .80 * q / 8
            x = u * (len(ch) - 1)
            i = min(int(x), len(ch) - 2)
            p = ch[i].lerp(ch[i + 1], x - i)
            tg = (ch[i + 1] - ch[i]).normalized()
            nr = tg.cross(Vector((0, -1, .25))).normalized()
            L = .096 * math.sin(PI * (.16 + .72 * (1 - u))) ** .9 + .010
            for c in (1, -1):
                penne(m, p, p + (nr * c * .62 + tg * .80 + Vector((0, .16, 0))) * L * (1 if c * s < 0 else .82), .0135, .0030, (0, -1, .3), "pl%d%d%d" % (s, q, c), "plume", .30, 1.55)
    # ---- hanches : six attaches effilées, bague d'argent
    for s in (1, -1):
        for q, (h, p) in enumerate(zip(HANCHES, PATTES)):
            a, b = Vector((h[0] * s, h[1], h[2])), Vector((p[0] * s, p[1], p[2]))
            d = (b - a).normalized()
            tube(m, [a - d * .012, a.lerp(b, .48), a.lerp(b, .80), b, b + d * .008], [(0, .022), (.25, .0180), (.5, .0135), (.75, .0115), (1, 0)], 6, "ha%d%d" % (s, q), lambda i, j: "argent" if i == 1 else "laque")
            REPERES["Patte_%d" % (q + 1 + (3 if s < 0 else 0))] = tuple(b)
    # ---- attaches des ailes et balanciers
    for s in (1, -1):
        ellipsoide(m, (PIV_AILE[0] * s * .97, PIV_AILE[1] + .004, PIV_AILE[2] - .003), base_de((s, -.1, .45)), (.021, .015, .013), 7, 3, "at%d" % s, "laque")
        tube(m, [(.044 * s, .072, .030), (.074 * s, .096, .044)], [(0, .0045), (1, .0030)], 3, "ba%d" % s, "laque")
        ellipsoide(m, (.082 * s, .102, .048), base_de((s * .7, .55, .3)), (.0085, .0085, .013), 5, 3, "bb%d" % s, "argent")
    P["Reine_Corps"] = Piece("Reine_Corps", m, BUDGET["Reine_Corps"])
    REPERES["AileReine_G"], REPERES["AileReine_D"] = PIV_AILE, (-PIV_AILE[0], PIV_AILE[1], PIV_AILE[2])
    REPERES["Trompe"] = PIV_TROMPE


def lueur_yeux():
    """Dix-neuf facettes hexagonales par oeil (nid d'abeille), séparées par un filet sombre."""
    m = Mail()
    al, ro = 27.5, 27.5 / math.sqrt(3) * .885
    hexs = [(0, 0)]
    for n in (1, 2):
        for c in range(6):
            a, b = [Vector((math.cos(rad(60 * k)), math.sin(rad(60 * k)))) * al * n for k in (c, c + 1)]
            hexs += [tuple(a.lerp(b, q / n)) for q in range(n)]
    for s in (1, -1):
        B = base_de((AXE_OEIL[0] * s, AXE_OEIL[1], AXE_OEIL[2]), (.42 * s, 0, 1))
        C = Vector((YE[0] * s, YE[1], YE[2]))

        def S(px, py, r):
            t, a = rad(math.hypot(px, py)), math.atan2(py, px)
            return C + B @ Vector((R_OEIL[0] * r * math.sin(t) * math.cos(a), R_OEIL[1] * r * math.sin(t) * math.sin(a), R_OEIL[2] * r * math.cos(t)))
        for q, (hx, hy) in enumerate(hexs):
            coin = [m.pt(S(hx + ro * math.cos(rad(30 + 60 * k)), hy + ro * math.sin(rad(30 + 60 * k)), 1.045)) for k in range(6)]
            bas = m.pt(S(hx, hy, .90))
            for k in range(1, 5):
                m.tri(coin[0], coin[k], coin[k + 1], "f%d%d" % (s, q), "lueur")
            for k in range(6):
                m.tri(coin[(k + 1) % 6], coin[k], bas, "f%d%db" % (s, q), "lueur")
    P["Lueur_Yeux"] = Piece("Lueur_Yeux", m, BUDGET["Lueur_Yeux"])


# ================================================================== LA REINE : ABDOMEN
AX_AB = bezier([(0, .100, -.026), (0, .200, -.026), (0, .360, -.052), (0, .510, -.110), (0, .612, -.190)], 12)
R_AB = [(0, .024), (.10, .036), (.24, .051), (.42, .057), (.62, .049), (.80, .034), (.93, .019), (1.0, .009)]
COUPES = [0, .27, .53, .77, 1.0]


def cadre_ab(s):
    x = max(0, min(1, s)) * (len(AX_AB) - 1)
    i = min(int(x), len(AX_AB) - 2)
    p = AX_AB[i].lerp(AX_AB[i + 1], x - i)
    a, b = AX_AB[max(i - 1, 0)], AX_AB[min(i + 2, len(AX_AB) - 1)]
    t = (b - a).normalized()
    return p + t * max(0, s - 1) * .55, t, Vector((1, 0, 0)).cross(t) * -1


def pt_ab(s, a, r):
    p, t, n = cadre_ab(s)
    n = n if n.z > 0 else -n
    return p + Vector((1, 0, 0)) * (r * math.sin(a)) + n * (r * 1.04 * math.cos(a))


def abdomen():
    for q in range(4):
        s0, s1 = COUPES[q] - (.035 if q else 0), COUPES[q + 1]
        dern = q == 3
        R = lambda s: adouci(s, R_AB)
        # ---- coque du dessus : lisse, bande d'argent en pointe vers l'avant sur le dos, bord arrière relevé
        m = Mail()
        AN = [-112, -92, -70, -46, -22, 0, 22, 46, 70, 92, 112]
        U = [0, .22, .48, .70, .84, .97, 1.0]
        ext = []
        for i, u in enumerate(U):
            l = []
            for a in AN:
                v = u - (.13 * math.cos(rad(a * .8)) ** 2 if i in (3, 4) else 0) * (1 if i == 3 else .55) + (.05 if i in (3, 4) else 0)
                s = s0 + (s1 - s0) * v
                e = .0015 + .0085 * u ** 2.2 if not dern else .0015 + .004 * u
                l.append(pt_ab(s, rad(a), R(s) + (e if i < 6 else e - .0045)))
            ext.append(l)
        int_ = [[pt_ab(s0 + (s1 - s0) * u, rad(a), max(.003, R(s0 + (s1 - s0) * u) - .0035 + (.005 * u if not dern else 0))) for a in (-104, -40, 40, 104)] for u in (.02, .5, .985)]
        coque(m, ext, int_, lambda i, j: "co" if i < 5 else "bo", lambda i, j: "argent" if i == 3 else "laque")
        if not dern:                                               # cerceau : il ferme l'ampoule de lumière par dessous
            A3 = [109, 130, 155, 180, 205, 230, 251]
            sv = lambda u: s0 + (s1 - s0) * u
            coque(m, [[pt_ab(sv(u), rad(a), R(sv(u)) * 1.02 + e) for a in A3] for u, e in ((.90, .003), (.95, .0085), (1.0, .003))],
                  [[pt_ab(sv(u), rad(a), R(sv(u)) * .86) for a in (109, 180, 251)] for u in (.90, 1.0)], "ce", "laque")
        if dern:                                                   # deux cerques d'argent, fins
            for s in (1, -1):
                p, t, n = cadre_ab(.985)
                lame(m, p + Vector((s * .004, 0, 0)), p + t * .046 + Vector((s * .015, 0, -.004)), .012, .005, n, "ce%d" % s, "argent", 1, 1.2)
        nom = "Reine_Abdomen_%d" % (q + 1)
        P[nom] = Piece(nom, m, 900)
        # ---- ventre de lumière : un bombé par segment, comme une ampoule
        m = Mail()
        A2 = [98, 116, 136, 158, 180, 202, 224, 244, 262]
        ext = []
        for u in (0, .12, .34, .60, .84, 1.0):
            s = s0 + (s1 - s0) * (.03 + .95 * u)
            g = math.sin(PI * min(1, .06 + u * .90)) ** .7
            ext.append([pt_ab(s, rad(a), R(s) * (.89 + .27 * g * math.sin(PI * seg(a, 90, 270)) ** .8)) for a in A2])
        int_ = [[pt_ab(s0 + (s1 - s0) * (.03 + .95 * u), rad(a), R(s0 + (s1 - s0) * u) * .55) for a in (100, 180, 260)] for u in (0, 1)]
        coque(m, ext, int_, "v", "lueur", t_int="lueur", t_bord="lueur")
        nom = "Lueur_Abdomen_%d" % (q + 1)
        P[nom] = Piece(nom, m, 500)


# ================================================================== LA REINE : TROMPE, AIGUILLE
def trompe():
    m = Mail()
    o, d = Vector(PIV_TROMPE), DIR_TROMPE
    av = Vector((0, -1, 0)) - d * (Vector((0, -1, 0)).dot(d))
    av.normalize()
    L = .352
    ch = [o - d * .012 + (d * (L + .012)) * u + av * (.016 * math.sin(PI * u)) for u in (0, .06, .20, .40, .455, .50, .72, .90, .955, 1.0)]
    r = [(0, .0135), (.06, .0145), (.20, .0112), (.40, .0095), (.455, .0112), (.50, .0095), (.72, .0082), (.90, .0095), (.955, .0072), (1, 0)]
    tube(m, ch, r, 7, "tr", lambda i, j: "argent" if i in (3, 4, 7) else "laque", haut=(1, 0, 0))
    # palpes : deux lames courbes, bout d'argent, qui encadrent la base de la trompe
    for s in (1, -1):
        c = bezier([o + Vector((s * .012, .006, .004)), o + d * .045 + Vector((s * .030, -.010, 0)), o + d * .100 + Vector((s * .034, -.020, 0)), o + d * .158 + Vector((s * .020, -.024, 0))], 3)
        tube(m, c, [(0, .0060), (.35, .0085), (.75, .0095), (1, 0)], 5, "pa%d" % s, lambda i, j: "argent" if i >= 6 else "laque", haut=(s, 0, 0), aplat=.62)
    P["Reine_Trompe"] = Piece("Reine_Trompe", m, BUDGET["Reine_Trompe"])
    REPERES["Trompe_Pointe"] = tuple(ch[-1])
    m = Mail()
    m.revolution([(0, 0), (.015, -.030), (.019, -.12), (.014, -.50), (.008, -.86), (0, -1)], 5, g="ai", t="lueur")
    P["Lueur_Aiguille"] = Piece("Lueur_Aiguille", m, BUDGET["Lueur_Aiguille"])


# ================================================================== LA REINE : AILES
L_AILE, CORDE = .800 - PIV_AILE[0], 1.06
AVANT_A = [(0, .0085), (.05, .012), (.12, .024), (.26, .042), (.45, .053), (.64, .056), (.80, .047), (.90, .031), (.965, .012), (1, -.016)]
ARRIERE_A = [(0, -.0085), (.04, -.014), (.09, -.034), (.16, -.066), (.28, -.103), (.44, -.126), (.60, -.131), (.75, -.117), (.87, -.088), (.95, -.054), (1, -.016)]


def pt_aile(u, f, dz=0.0):
    """(envergure 0..1, corde en unités, + = avant) -> 3D, aile GAUCHE (+X), relief compris."""
    x = PIV_AILE[0] + L_AILE * u
    y = PIV_AILE[1] - f * CORDE + .050 * u ** 1.6
    z = PIV_AILE[2] + .050 * u + .026 * math.sin(PI * min(1, u * .95)) - .030 * u ** 4 - 1.15 * (f + .02) ** 2 - .10 * f * u
    return Vector((x, y, z + dz))


def bord(u, avant, r=0.0):
    f = adouci(u, AVANT_A if avant else ARRIERE_A)
    return f - r if avant else f + r


def nervures_aile():
    """Dessin des nervures d'une vraie aile de moustique, simplifié : (points (u, f), largeur, traverse ?)."""
    B = lambda pts, n=4: [tuple(q)[:2] for q in bezier([(a, b, 0) for a, b in pts], n)]
    e = .0030
    N = {}
    N["costa"] = [(u, bord(u, True, e)) for u in (0, .06, .15, .28, .42, .54, .66, .77, .86, .925, .97, .995)]
    N["marge"] = [(u, bord(u, False, .0022)) for u in (.99, .955, .91, .85, .77, .68, .58, .47, .36, .27, .19, .125, .075, .03)]
    N["R1"] = B([(.01, .003), (.16, .012), (.40, .031), (.64, .036), (.835, bord(.835, True, e))], 2)
    N["Rs"] = B([(.20, .015), (.32, .010), (.50, .012), (.66, .012)], 3)
    N["R2"] = B([(.66, .012), (.75, .023), (.84, .024), (.925, bord(.925, True, e))], 2)
    N["R3"] = B([(.66, .012), (.78, .007), (.90, .001), (.985, -.004)], 2)
    N["R5"] = B([(.32, .010), (.46, -.008), (.70, -.020), (.972, -.034)], 3)
    N["M"] = B([(.01, -.001), (.16, -.012), (.40, -.036), (.62, -.050)], 3)
    N["M1"] = B([(.62, -.050), (.76, -.049), (.945, bord(.945, False, .002))], 3)
    N["M2"] = B([(.62, -.050), (.74, -.066), (.855, bord(.855, False, .002))], 3)
    N["Cu"] = B([(.02, -.004), (.14, -.028), (.30, -.064)], 3)
    N["Cu1"] = B([(.30, -.064), (.50, -.083), (.715, bord(.715, False, .002))], 3)
    N["Cu2"] = B([(.30, -.064), (.40, -.090), (.50, bord(.50, False, .002))], 2)
    N["A"] = B([(.14, -.028), (.20, -.060), (.275, bord(.275, False, .002))], 2)
    N["t1"] = [(.46, -.008), (.44, -.0395)]
    N["t2"] = [(.46, -.0405), (.43, -.0765)]
    N["t3"] = [(.52, .0345), (.53, .0125)]
    return N


def ailes():
    N = nervures_aile()
    uv, ar = [], []

    def ajoute(l, ferme=False):
        d = len(uv)
        uv.extend(Vector((u * L_AILE, f)) for u, f in l)
        ar.extend((d + i, d + i + 1) for i in range(len(l) - 1))
        if ferme:
            ar.append((d + len(l) - 1, d))
        return list(range(d, d + len(l)))
    cont = [(u, bord(u, True)) for u in (0, .05, .12, .20, .30, .42, .54, .66, .77, .86, .925, .97)] + [(1, -.016)] + \
           [(u, bord(u, False)) for u in (.955, .91, .85, .77, .68, .58, .47, .36, .27, .19, .125, .075, .03, 0)]
    ajoute(cont, True)
    for n in ("R1", "Rs", "R3", "R5", "M", "M1", "Cu", "Cu1", "A", "M2", "Cu2", "R2"):
        l = [q for q in N[n] if bord(q[0], False) + .008 < q[1] < bord(q[0], True) - .008]
        l = l[::2] + ([l[-1]] if len(l) % 2 == 0 else [])
        if len(l) > 1:
            ajoute(l)
    v, _, fa, *_ = delaunay_2d_cdt(uv, ar, [list(range(len(cont)))], 1, .0022)
    v = [(p.x / L_AILE, p.y) for p in v]
    som = {}
    for a in fa:
        for i in range(3):
            c = (a[i], a[(i + 1) % 3])
            som[c] = som.get(c, 0) + 1
    au_bord = {i for (a, b) in som if (b, a) not in som for i in (a, b)}

    def teinte(p, n, tag, c, k):
        u = seg(abs(p.x), PIV_AILE[0], .80)
        f = (PIV_AILE[1] + .050 * u ** 1.6 - p.y) / CORDE
        ha, hb = bord(u, True) - f, f - bord(u, False)
        b = 1 - doux(seg(min(ha * 1.3, hb), .000, .036))           # près du bord
        c = mel((86, 58, 104), (130, 98, 144), doux(seg(u, .02, .45)))
        c = mel(c, (104, 112, 176), .55 * math.exp(-((f + .028 + .05 * (u - .5)) / .024) ** 2) * math.sin(PI * u) ** .6)   # irisation bleu nuit au coeur
        c = mel(c, (170, 40, 66), min(1, b * (.35 + .60 * u) + .70 * doux(seg(u, .76, 1.0))))
        return mel(c, (232, 78, 104), .55 * b * doux(seg(u, .55, 1.0)))
    for s, cote in ((1, "G"), (-1, "D")):
        m = Mail()
        X = lambda q: Vector((q.x * s, q.y, q.z))
        haut = [m.pt(X(pt_aile(u, f, .0016 if i not in au_bord else 0))) for i, (u, f) in enumerate(v)]
        bas = [haut[i] if i in au_bord else m.pt(X(pt_aile(u, f, -.0016))) for i, (u, f) in enumerate(v)]
        for a, b, c in fa:
            m.tri(haut[a], haut[b], haut[c], "h", "blanc")
            if a in au_bord and b in au_bord and c in au_bord:     # triangle tout au bord : le dessous a besoin d'un sommet à lui
                q = m.pt((m.v[haut[a]] + m.v[haut[b]] + m.v[haut[c]]) / 3 - Vector((0, 0, .001)))
                for x, y in ((b, a), (c, b), (a, c)):
                    m.tri(bas[x], bas[y], q, "b", "blanc")
            else:
                m.tri(bas[c], bas[b], bas[a], "b", "blanc")
        nom = "Reine_Membrane_" + cote
        P[nom] = Piece(nom, m, 500)
        P[nom].teinte = teinte
        # ---- nervures : tubes fins qui dépassent des deux côtés de la membrane
        m = Mail()
        LARG = {"costa": (.0098, .0040), "marge": (.0030, .0044), "R1": (.0062, .0036), "M": (.0056, .0038), "Cu": (.0056, .0040), "Rs": (.0042, .0036), "t1": (.0026, .0026), "t2": (.0026, .0026), "t3": (.0026, .0026)}
        for n, l in N.items():
            a, b = LARG.get(n, (.0040, .0024))
            pts = [X(pt_aile(u, f)) for u, f in l]
            nb = 4 if n == "costa" else 3
            tube(m, pts, [(0, a), (1, b)], nb, "n" + n, "bronze", lambda i, j, z=len(pts) - 1: 1.0 - .28 * i / z, aplat=.80 if nb == 4 else .95, phase=PI / 2 if nb == 3 else 0)
        nom = "Reine_Nervure_" + cote
        P[nom] = Piece(nom, m, 700)


# ================================================================== LA REINE : PATTE EN TROIS TRONÇONS (attache à l'origine, vers -Z)
def patte():
    def tronc(nom, prof, argent, n=7, ergots=()):
        m = Mail()
        zs = [z for z, _ in prof]
        m.revolution([(r, -z) for z, r in prof], n, g=lambda i, j: "a" if any(a <= (zs[i] + zs[i + 1]) / 2 <= b for a, b in argent) else "l",
                     t=lambda i, j: "argent" if any(a <= (zs[i] + zs[i + 1]) / 2 <= b for a, b in argent) else "laque")
        for z, a, l, r in ergots:
            u = Vector((math.cos(rad(a)), math.sin(rad(a)), 0))
            lame(m, u * r + Vector((0, 0, -z)), u * (r + l * .55) + Vector((0, 0, -z - l)), .010, .004, u, "er%d" % a, "argent")
        P[nom] = Piece(nom, m, BUDGET[nom])
    tronc("Reine_Cuisse", [(0, 0), (.004, .012), (.03, .019), (.07, .0205), (.20, .0265), (.40, .0290), (.62, .0250), (.80, .0195), (.905, .0170), (.915, .0205), (.945, .0232), (.975, .0215), (.995, .012), (1, 0)], [(.91, 1)])
    tronc("Reine_Tibia", [(0, 0), (.003, .0100), (.018, .0132), (.040, .0122), (.047, .0104), (.18, .0098), (.40, .0090), (.408, .0104), (.455, .0104), (.463, .0088), (.70, .0082), (.93, .0092), (.94, .0112), (.985, .0106), (1, 0)],
          [(0, .045), (.405, .458), (.935, 1)], 7, ((.952, 40, .045, .009), (.952, 140, .045, .009)))
    tronc("Reine_Tarse", [(0, 0), (.006, .0135), (.05, .0150), (.056, .0118), (.36, .0104), (.366, .0128), (.415, .0124), (.421, .0098), (.60, .0088), (.606, .0110), (.645, .0106), (.651, .0082), (.80, .0074), (.806, .0092), (.835, .0088), (1, 0)],
          [(0, .053), (.363, .418), (.603, .648), (.803, .838)], 7)


# ================================================================== L'ESSAIM
def corps_moustique(m, pose):
    """Une seule pièce : tête, thorax bossu, abdomen, trompe, antennes, six pattes. pose = posé (True) ou en vol."""
    pi_ = rad(-14) if pose else 0.0                                # posé : le corps pique un peu du nez
    R = Matrix.Rotation(-pi_, 3, "X")
    X = lambda p: R @ Vector(p)
    an = [(-.268, 0, -.050, -.050), (-.244, .036, -.014, -.086), (-.206, .047, .004, -.090), (-.168, .024, -.012, -.064), (-.136, .048, .052, -.074), (-.070, .070, .100, -.088),
          (.012, .066, .090, -.082), (.076, .038, .040, -.060), (.112, .023, .008, -.040), (.200, .040, .022, -.060), (.330, .044, .000, -.092), (.452, .030, -.040, -.110), (.530, 0, -.104, -.104)]
    L = []
    for y, w, a, b in an:
        c, h = (a + b) / 2, (a - b) / 2
        L.append([X((0, y, c))] if w == 0 else [X((w * math.sin(rad(q)), y, c + h * math.cos(rad(q)))) for q in (0, 60, 120, 180, 240, 300)])

    def mat(i, j):
        if i in (1, 2) or i == 0:
            return "grenat" if j in (1, 4) else "nuit"
        if i >= 8:
            return "grenat" if j in (1, 2, 3, 4) or i >= 10 else "nuit"
        return "nuit"
    m.loft(L, lambda i, j: "c", mat, lambda i, j: 1.0 + .5 * seg(i, 8, 12))
    tube(m, [X((0, -.236, -.058)), X((0, -.330, -.116)), X((0, -.470, -.204))] if not pose else [X((0, -.230, -.056)), X((0, -.270, -.120)), X((0, -.312, -.1965))], [(0, .0175), (.45, .0125), (1, 0)], 3, "tr", "patte", lambda i, j: .5 + i * .8)
    for s in (1, -1):
        lame(m, X((s * .016, -.240, -.012)), X((s * .130, -.350, .085)), .026, .006, (0, -1, 1), "an%d" % s, "patte", .5, 1.8)
    if not pose:
        pat = [([(.036, -.085, -.064), (.155, -.200, -.010), (.120, -.150, -.250)], 2), ([(.044, -.010, -.074), (.220, .040, .030), (.190, .180, -.270)], 2),
               ([(.036, .050, -.064), (.180, .200, .115), (.215, .430, -.060), (.180, .620, .080)], 3)]
    else:
        pat = [([(.036, -.085, -.064), (.190, -.180, .080), (.290, -.290, -.262)], 2), ([(.044, -.010, -.074), (.245, .020, .115), (.380, .040, -.262)], 2),
               ([(.036, .050, -.064), (.200, .200, .230), (.300, .420, -.262)], 2)]
    for s in (1, -1):
        for q, (l, k) in enumerate(pat):
            tube(m, [(X((x * s, y, z)) if i == 0 or not pose else Vector((x * s, y, z))) for i, (x, y, z) in enumerate(l)], [(0, .0165), (.5, .0135), (1, 0)] if k == 2 else [(0, .0165), (.34, .0140), (.67, .0100), (1, 0)], 3,
                 "pa%d%d" % (s, q), "patte", lambda i, j, k=k: .12 + 1.25 * i / k)
    return X


def aile_essaim(m, pts, s, ep=.004, g="w"):
    """Lentille : contour + un sommet dessus, un dessous."""
    c = sum((Vector(p) for p in pts), Vector()) / len(pts)
    a, b = m.pt(c + Vector((0, 0, ep))), m.pt(c - Vector((0, 0, ep)))
    o = [m.pt(p) for p in pts]
    for i in range(len(o)):
        j = (i + 1) % len(o)
        m.tri(o[i], o[j], a, g + "h", "blanc", s)
        m.tri(o[j], o[i], b, g + "b", "blanc", s)


def essaim():
    m = Mail()
    corps_moustique(m, False)
    P["Moustique"] = Piece("Moustique", m, 260)

    def ty(p, n, tag, c, k):
        u = seg(abs(p.x), .03, .70)
        return mel(mel((112, 78, 128), (156, 110, 160), u), (226, 52, 84), doux(seg(u, .35, 1.0)))
    for s, cote in ((1, "G"), (-1, "D")):
        m = Mail()
        co = [(0, .012, 0), (.10, -.030, .052), (.26, -.052, .085), (.44, -.050, .100), (.58, -.026, .104), (.660, .022, .102), (.640, .070, .098), (.54, .106, .092), (.40, .120, .082), (.26, .104, .070), (.13, .064, .054), (.04, .030, .025)]
        aile_essaim(m, [Vector((x * s, y, z)) for x, y, z in co], 1.0)
        P["Moustique_Aile_" + cote] = Piece("Moustique_Aile_" + cote, m, 24)
        P["Moustique_Aile_" + cote].teinte = ty
    m = Mail()
    X = corps_moustique(m, True)
    for s in (1, -1):
        co = [(.022, -.030, .100), (.070, .080, .112), (.098, .240, .100), (.098, .400, .070), (.070, .530, .040), (.026, .500, .052), (.010, .300, .090)]
        aile_essaim(m, [X((x * s, y, z)) for x, y, z in co], 1.0, .003, "w%d" % s)
    P["Moustique_Pose"] = Piece("Moustique_Pose", m, 300)

    def tp(p, n, tag, c, k):
        return c if tag != "blanc" else mel((128, 88, 140), (222, 54, 84), doux(seg(p.y, .15, .55)))
    P["Moustique_Pose"].teinte = tp
    REPERES["Pose_Contact"] = (0, 0, -.262)


# ================================================================== NERVURES DU CORPS, PERLE
TRONCS = [  # (largeur au départ, au bout, points (abscisse, hauteur)) : départs inégaux, courbes souples : ni étoile, ni araignée
    (.026, .012, [(0, 0), (.08, .13), (.26, .25), (.52, .30), (.80, .39), (.95, .5)]),
    (.022, .011, [(0, 0), (-.09, .15), (-.07, .33), (-.15, .5)]),
    (.028, .009, [(0, 0), (-.20, .07), (-.46, .05), (-.76, .13), (-1.08, .20), (-1.42, .11)]),
    (.024, .012, [(0, 0), (-.12, -.13), (-.33, -.20), (-.51, -.34), (-.55, -.5)]),
    (.018, .010, [(0, 0), (.08, -.17), (.05, -.34), (.13, -.5)]),
    (.028, .009, [(0, 0), (.22, -.03), (.48, -.10), (.80, -.07), (1.12, -.15), (1.48, -.08)])]
RAMEAUX = [
    (.013, [(.26, .25), (.35, .37), (.33, .5)]), (.014, [(.52, .30), (.80, .27), (1.06, .34), (1.22, .5)]), (.013, [(-.20, .07), (-.32, .20), (-.35, .36), (-.45, .5)]),
    (.012, [(-.76, .13), (-.89, .29), (-.86, .5)]), (.014, [(-.46, .05), (-.70, -.05), (-.96, -.07), (-1.19, -.17), (-1.24, -.33)]), (.010, [(-1.08, .20), (-1.27, .32), (-1.30, .5)]),
    (.013, [(-.33, -.20), (-.58, -.20), (-.82, -.31), (-.90, -.5)]), (.012, [(-.12, -.13), (-.20, -.31), (-.27, -.5)]), (.013, [(.22, -.03), (.33, -.19), (.38, -.35), (.35, -.5)]),
    (.013, [(.48, -.10), (.65, -.27), (.67, -.5)]), (.013, [(.80, -.07), (1.02, .04), (1.28, .05), (1.52, .15)]), (.011, [(1.12, -.15), (1.26, -.30), (1.22, -.5)]), (.011, [(-.09, .15), (.05, .30), (.08, .5)])]
TRAVERSES = [[(-.335, .28), (-.075, .30)], [(.345, .40), (.075, .41)], [(.60, -.22), (.365, -.29)], [(-.60, -.205), (-.68, -.045)], [(1.06, .042), (1.03, .325)], [(-.88, .29), (-1.21, .28)]]


def nervures_corps():
    """Réseau plaqué sur un cylindre de rayon 0,5 : (abscisse le long du tour, hauteur). Centre (0, 0) = la morsure, côté -Y."""
    m = Mail()

    def S(p, r=0.0):
        a = p.x / .5
        return Vector((math.sin(a) * (.5 - r), -math.cos(a) * (.5 - r), max(-.5, min(.5, p.y))))
    clair = lambda p: 1 - .60 * min(1, p.length / 1.45)

    def ruban(pts, l0, l1, n, gros):
        """gros : section en triangle (arête dehors) ; sinon ruban à deux faces."""
        c = [Vector(q) for q in pts] if n == 1 else [q.to_2d() for q in bezier([(x, z, 0) for x, z in pts], n)]
        A = []
        for i, p in enumerate(c):
            u = i / (len(c) - 1)
            t = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized()
            d = Vector((-t.y, t.x)) * (l0 + (l1 - l0) * u) / 2
            A.append(([m.pt(S(p + d, .004)), m.pt(S(p - d, .004))] + ([m.pt(S(p))] if gros else []), clair(p)))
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
    for a, b, q in TRONCS:
        ruban(q, a, b, 2, True)
    for a, q in RAMEAUX:
        ruban(q, a, a * .5, 2, False)
    for q in TRAVERSES:
        ruban(q, .009, .009, 1, False)
    P["Nervures_Corps"] = Piece("Nervures_Corps", m, 600)
    P["Nervures_Corps"].defauts = (P["Nervures_Corps"].defauts[0], 0)   # rubans à deux faces : arêtes de couture partagées, c'est voulu


def perle():
    m = Mail()
    pr = [(0, -.500), (.064, -.474), (.112, -.408), (.134, -.312), (.126, -.195), (.096, -.040), (.058, .140), (.026, .320), (0, .500)]
    m.revolution([(r, y) for r, y in pr], 8, axe="Y", g="p", t="blanc", k=lambda i, j: 1.0 - .45 * seg(pr[i][1], -.1, .5))
    P["Perle"] = Piece("Perle", m, 120)


# ================================================================== REPÈRES, FICHE, EXPORT
def repere(nom, pos, blanc):
    c = .005
    s = [(-c, -c, -c), (c, -c, -c), (c, c, -c), (-c, c, -c), (-c, -c, c), (c, -c, c), (c, c, c), (-c, c, c)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    tri = [t for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
    me = bpy.data.meshes.new("Marqueur_" + nom)
    me.from_pydata([tuple(Vector(p) + Vector(pos)) for p in s], [], tri)
    at = me.color_attributes.new(ATTR, "BYTE_COLOR", "CORNER")
    at.data.foreach_set("color_srgb", [1.0, 0.0, 1.0, 1.0] * (3 * len(tri)))
    me.materials.append(blanc)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("Marqueur_" + nom, me))


NOTES = {
    "couleurs": "couleurs de sommet partout, Color = blanc dans le jeu (la couleur de sommet est multipliée). Lueur_* : blanc uni. Nervures_Corps et Perle : blanc -> gris (clair au centre / à la tête, plus sombre au bout) : le jeu donne la teinte.",
    "Lueur_Aiguille": "base à l'origine, pointe vers -Z",
    "Reine_Cuisse / Tibia / Tarse": "attache à l'origine, vers -Z, longueur 1,0 ; mise à l'échelle UNIFORME (les trois coordonnées), les épaisseurs sont réglées pour cela",
    "Moustique_Aile_G / _D": "même repère que Moustique : poser au même CFrame ; battement autour de l'axe Y (l'axe du corps) passant par l'origine",
    "Moustique_Pose": "les pattes et la pointe de la trompe touchent la surface à z = -0,262 (Marqueur_Pose_Contact)",
    "Nervures_Corps": "cylindre vertical centré à l'origine, rayon 0,5, z de -0,5 à +0,5, morsure en (0, -0,5, 0)",
    "Perle": "tête de goutte vers -Y (l'avant), traîne vers +Y : elle avance comme un moustique (CFrame.lookAt)",
    "Marqueur_Patte_1..3": "côté gauche (+X), de l'avant vers l'arrière ; 4..6 : côté droit (-X), pareil",
}


def fiche():
    objs = {}
    for o in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        co = [v.co for v in o.data.vertices]
        objs[o.name] = {"min": [round(min(c[i] for c in co), 4) for i in range(3)], "max": [round(max(c[i] for c in co), 4) for i in range(3)], "triangles": len(o.data.polygons)}
    tot = {k: {"triangles": sum(objs[n]["triangles"] for n in noms), "budget": b} for k, (noms, b) in TOTAUX.items()}
    d = {"repere": "Blender : +Z haut, -Y avant (la tête), +X = gauche de l'insecte, metres. Dans le cadre du code (Roblox) : (-x, z, y). Groupes superposes a l'origine.",
         "objets": objs, "totaux": tot, "budget": BUDGET, "reperes": {"Marqueur_" + n: [round(x, 4) for x in p] for n, p in REPERES.items()}, "notes": NOTES}
    ph = os.path.join(D, "pose_reine.json")
    if os.path.exists(ph):
        d["pose_conseillee"] = json.load(open(ph, encoding="utf-8"))
    with open(FICHE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    for n, t in tot.items():
        print("  total %-20s %d / %d%s" % (n, t["triangles"], t["budget"], "   !!! HORS BUDGET" if t["triangles"] > t["budget"] else ""))
    for n, b in BUDGET.items():
        if objs[n]["triangles"] > b:
            print("  !!! HORS BUDGET", n, objs[n]["triangles"], ">", b)
    print("  total livré : %d triangles" % sum(objs[n]["triangles"] for n in BUDGET))


def main():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    blanc = bpy.data.materials.new("Mosquito_Blanc")
    blanc.use_nodes = True
    b = next(n for n in blanc.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Roughness"].default_value = .35
    print("MOSQUITO : objets d'effets")
    for f in (reine_corps, lueur_yeux, abdomen, trompe, ailes, patte, essaim, nervures_corps, perle):
        f()
    corps = ["Reine_Corps", "Reine_Trompe"] + ["Reine_Abdomen_%d" % i for i in range(1, 5)]
    ombres = {n: corps for n in corps}
    for n in BUDGET:
        finir(P[n], [P[q] for q in ombres.get(n, (n,))], portee=.09 if n.startswith("Reine") else .15, blanc=blanc, bosse=.9, force=.85, teinte=getattr(P[n], "teinte", None))
    for n, p in REPERES.items():
        repere(n, p, blanc)
    fiche()
    tem = {}
    for o in bpy.context.scene.objects:
        me = o.data
        at, n = me.color_attributes[ATTR], len(me.loops)
        tem[o.name] = [[i, [round(x, 5) for x in me.vertices[me.loops[i].vertex_index].co], [round(c * 255) for c in at.data[i].color_srgb[:3]],
                        [round(x, 4) for x in me.corner_normals[i].vector]] for i in sorted({int(k * (n - 1) / 31) for k in range(32)})]
    with open(os.path.join(D, "temoins.json"), "w", encoding="utf-8") as f:
        json.dump(tem, f)
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = bpy.context.scene.objects[0]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
    print("EXPORT", FBX, os.path.getsize(FBX), "octets")


main()
