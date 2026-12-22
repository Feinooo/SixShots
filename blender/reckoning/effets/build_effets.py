# -*- coding: utf-8 -*-
"""
SIX SHOTS : objets d'effets du skin « RECKONING » (balance géante, maillet, Juge, sceaux, astre).
Contrat : docs/reckoning/CONTRAT_EFFETS.md. Livre Reckoning_Effets.fbx + fiche.json. Couleurs de sommet, aucune texture.

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
puis verifier_effets.py (contrôles) et rendre_effets.py (images), qui relisent le FBX livré.
"""
import bpy
import json
import math
import os
import random
from mathutils import Vector, Matrix

D = r"C:\Users\User\Documents\SixShots\blender\reckoning\effets"
G_ = {"__name__": "maille"}
exec(compile(open(os.path.join(D, "maille.py"), encoding="utf-8").read(), "maille.py", "exec"), G_)
Mail, Piece, finir = G_["Mail"], G_["Piece"], G_["finir"]
lin, adouci, seg, doux, sp, bezier, ATTR = (G_[n] for n in ("lin", "adouci", "seg", "doux", "sp", "bezier", "ATTR"))
FBX, FICHE = os.path.join(D, "Reckoning_Effets.fbx"), os.path.join(D, "fiche.json")
PI = math.pi

BUDGET = {"Balance_Pied": 1100, "Balance_Fleau": 700, "Balance_Paupiere_H": 200, "Balance_Paupiere_B": 200, "Lueur_Balance_Oeil": 200, "Balance_Plateau": 700,
          "Maillet_Tete": 700, "Maillet_Manche": 400, "Lueur_Maillet": 160, "Juge_Robe": 1800, "Juge_Capuchon": 900, "Juge_Etole": 400,
          "Juge_Epaule_D": 1100, "Juge_Bras_D": 1100, "Juge_Bras_G": 700, "Lueur_Juge_Oeil": 120, "Juge_Paupiere_H": 100, "Juge_Paupiere_B": 100,
          "Sceau": 350, "Sceau_Eclat_1": 200, "Sceau_Eclat_2": 200, "Sceau_Eclat_3": 200, "Sceau_Eclat_4": 200, "Feuille_Or": 40, "Eclat_Marbre": 40,
          "Astre": 200, "Lueur_Couronne": 500}
TOTAUX = {"Balance_Oeil": (("Balance_Paupiere_H", "Balance_Paupiere_B", "Lueur_Balance_Oeil"), 400), "Juge_bras_D": (("Juge_Epaule_D", "Juge_Bras_D"), 1100),
          "Juge_paupieres": (("Juge_Paupiere_H", "Juge_Paupiere_B"), 200), "Sceau_eclats": (tuple("Sceau_Eclat_%d" % i for i in range(1, 5)), 400)}

# ------------------------------------------------------------------ COTES
PIV = Vector((0, 0, .900))                       # pivot du fléau = centre de l'oeil de la balance
BRAS, CRO_Z = .418, .878                         # crochets : (+-BRAS, 0, CRO_Z)
PLAT_H, PLAT_R = .53, .17                        # contrat : 0,42 ; il faut 0,53 pour qu'un personnage de 6 studs tienne debout (K = 13)
OE_A, OE_R = .108, .066                          # oeil de la balance : fuseau de révolution autour de X (demi-longueur, rayon)

EP = Vector((-.235, -.020, .665))                # Marqueur_Epaule_D (droite du Juge = -X)
CO = Vector((-.235, -.245, .665))                # Marqueur_Coude_D
MA = Vector((-.235, -.460, .620))                # Marqueur_Main_D : axe du manche
OJ = Vector((0, -.030, .884))                    # centre de l'oeil du Juge
OJ_A, OJ_R, OJ_INC = .058, .072, math.radians(-24)   # demi-largeur et rayon de l'oeil (fuseau autour de X), regard vers le bas
P = {}                                           # nom -> Piece
PRUNELLE_JUGE = True


def rx(a):
    return Matrix.Rotation(a, 3, "X")


# ================================================================== BALANCE
def carre(hx, hy, ch, z):
    return [Vector((x, y, z)) for x, y in ((-hx + ch, -hy), (hx - ch, -hy), (hx, -hy + ch), (hx, hy - ch), (hx - ch, hy), (-hx + ch, hy), (-hx, hy - ch), (-hx, -hy + ch))]


def balance_pied():
    m = Mail()
    # socle : deux grandes marches de marbre noir (le sol du jeu passe vers z = 0,20)
    prof = [(.150, .162, .030, 0.0), (.150, .162, .030, .222), (.140, .152, .028, .236), (.112, .124, .022, .236), (.108, .120, .022, .316), (.100, .112, .020, .326)]
    m.loft([carre(*q) for q in prof], lambda i, j: "s%d_%d" % (i, j), "noir", lambda i, j: (.6, 1.0, 1.25, .8, 1.0, 1.25)[i], ("b0", "noir"), ("b1", "noir"))
    # moulure d'or + tore de marbre blanc
    m.revolution([(.092, .322), (.098, .334), (.086, .346), (.074, .350)], 16, g=lambda i, j: "m%d" % i, t="or", k=lambda i, j: (.6, 1.25, 1.0, .7)[i], cap0=("b", "or"), cap1=("b", "or"))
    m.revolution([(.066, .349), (.080, .365), (.062, .384)], 16, g="tore", t="blanc", cap0=("b", "blanc"), cap1=("b", "blanc"))
    # fût cannelé : 12 cannelures à arêtes vives
    ray = [(.0600, .380), (.0610, .395), (.0585, .550), (.0525, .700), (.0540, .712)]
    m.revolution(ray, 24, g=lambda i, j: "f%d" % (((j + 1) // 2) % 12), t="blanc", k=lambda i, j: 1.22 if j % 2 == 1 else .66,
                 mod=lambda i, j: 1.0 if j % 2 == 1 else (.95 if i in (0, 4) else .83), cap0=("b", "blanc"), cap1=("b", "blanc"))
    # bague d'or à mi-hauteur
    m.revolution([(.056, .530), (.071, .539), (.071, .557), (.056, .566)], 16, g="bague", t="or", k=lambda i, j: (.6, 1.25, 1.25, .6)[i],
                 cap0=("b", "or"), cap1=("b", "or"))
    # chapiteau et berceau (arc concentrique au pivot : le sabot du fléau y roule)
    m.revolution([(.050, .700), (.066, .708), (.056, .722), (.074, .748), (.086, .756), (.084, .772)], 16, g=lambda i, j: "c%d" % (0 if i < 2 else 1 if i < 3 else 2 if i < 4 else 3),
                 t="or", k=lambda i, j: (.6, 1.25, .75, 1.0, 1.3, 1.1)[i], cap0=("b", "or"), cap1=("b", "or"))
    an = []
    for i in range(8):
        a = math.radians(-46 + 92 * i / 7)
        u = Vector((math.sin(a), 0, -math.cos(a)))
        e = .020 if i in (0, 7) else .026
        w = .026 if i in (0, 7) else .036
        r0 = .1385 if i in (0, 7) else .1205                      # cornes évasées : le fléau penché à 23 degrés ne les touche pas
        an.append([PIV + u * r0 + Vector((0, -w, 0)), PIV + u * (r0 + e) + Vector((0, -w * .8, 0)), PIV + u * (r0 + e) + Vector((0, w * .8, 0)), PIV + u * r0 + Vector((0, w, 0))])
    m.loft(an, lambda i, j: "ar%d" % j, "or", lambda i, j: 1.2 if j in (0, 3) else .85, ("a0", "or"), ("a1", "or"))
    p = P["Balance_Pied"] = Piece("Balance_Pied", m, 1100)
    N, W = ("noir",), ("blanc",)
    p.veine_auto((-.10, -.162, .10), (.6, 0, 1), .22, .0075, 3, .045, sur=N, branches=1)
    p.veine_auto((.095, -.162, .215), (-.5, 0, -1), .17, .006, 8, .045, sur=N, branches=1)
    p.veine_auto((-.075, -.122, .245), (1, 0, .55), .16, .0075, 5, .04, sur=N, branches=1)
    p.veine_auto((.150, -.05, .12), (0, .5, 1), .13, .0065, 6, .045, sur=N, branches=0)
    p.veine_auto((.05, .124, .245), (-.8, 0, .5), .13, .007, 10, .045, sur=N, branches=0)


def amande(a, R, y, n, k=1.0):
    out = []
    for j in range(n):
        th = 2 * PI * j / n
        x = -a * math.cos(th)
        z = R * (1 - (x / a) ** 2) * (1 if math.sin(th) >= 0 else -1)
        out.append(PIV + Vector((x * k, y, z * k)))
    return out


def balance_fleau():
    m = Mail()
    n = 16
    a, r = OE_A + .011, OE_R + .008
    # médaillon : coque en amande, creusée en cuvette devant (l'oeil y tourne), bombée derrière
    an = [[PIV + Vector((0, r * 1.36, 0))], amande(.160, .100, r * 1.0, n, .62), amande(.160, .100, r * .52, n, .92), amande(.166, .101, -.004, n), amande(.148, .0905, -.036, n),
          amande(a + .012, r + .008, -.034, n), amande(a, r, -.010, n), amande(a, r, r * .35, n), amande(a, r, r * .86, n, .8), [PIV + Vector((0, r * 1.12, 0))]]
    m.loft(an, lambda i, j: ("d", "d", "d", "ext", "crete", "int", "cuv", "cuv", "cuv")[i] + ("" if i in (0, 1, 2, 6, 7, 8) else ("h" if j < n / 2 else "b")),
           lambda i, j: "or" if i < 6 else "or_sombre", lambda i, j: (1.0, 1.0, .9, .8, 1.25, 1.3, .7, .5, .5, .5)[i])
    # prunelle : fixe, posée devant la lumière, sous les paupières
    ro = OE_R * .86
    m.revolution([(0, -OE_R * .895), (.0165, -OE_R * .842), (.0165, -ro * .82)], 10, axe="Y", centre=PIV, g=lambda i, j: "p%d" % (i > 0), t="pupille", cap1=("pf", "pupille"))
    s_ = []
    for i in range(10):
        u = Vector((math.cos(2 * PI * i / 10), 0, math.sin(2 * PI * i / 10)))
        s_.append([PIV + u * .0265 + Vector((0, -OE_R * .795, 0)), PIV + u * .0345 + Vector((0, -OE_R * .690, 0)), PIV + u * .0215 + Vector((0, -OE_R * .70, 0))])
    anneau_ferme(m, s_, lambda i, j: "ir%d" % j, "or", lambda i, j: 1.1 if j == 0 else .8)
    for s in (-1, 1):
        # bras en col de cygne, fini en volute ; plage de marbre noir incrustée
        ch = [(.128, 0), (.158, -.007), (.200, -.010), (.245, .007), (.290, .027), (.335, .037), (.376, .036), (.410, .026), (.437, .008), (.440, -.0145), (.418, -.0225), (.396, -.0160), (.387, -.001)]
        L = len(ch)
        ha = [.014, .029, .028, .0255, .0235, .021, .0180, .0150, .0125, .0100, .0080, .0080, .0060]
        hb = [.020, .024, .021, .019, .018, .017, .016, .015, .014, .013, .012, .010, .008]
        m.balayage([PIV + Vector((s * x, 0, z)) for x, z in ch],
                   lambda i, u: [(ha[i], 0), (ha[i] * .52, hb[i]), (-ha[i] * .52, hb[i]), (-ha[i], 0), (-ha[i] * .52, -hb[i]), (ha[i] * .52, -hb[i])],
                   g=lambda i, j: "b%d_%d" % (s, j), t=lambda i, j: "noir" if j in (1, 4) and 2 <= i <= 5 else "or",
                   k=lambda i, j: 1.3 if j in (0, 3) else .95, haut=(0, 1, 0))
    # sabot : arc qui roule dans le berceau du pied
    an = []
    for i in range(4):
        t = math.radians(-36 + 72 * i / 3)
        u = Vector((math.sin(t), 0, -math.cos(t)))
        an.append([PIV + u * .080 + Vector((0, -.026, 0)), PIV + u * .1165 + Vector((0, -.026, 0)), PIV + u * .1165 + Vector((0, .026, 0)), PIV + u * .080 + Vector((0, .026, 0))])
    m.loft(an, lambda i, j: "sab%d" % j, "or", lambda i, j: .9, ("s0", "or"), ("s1", "or"))
    P["Balance_Fleau"] = Piece("Balance_Fleau", m, 700)


def paupiere(m, C, demi, rayon, ep, levre, phi0, phi1, nx, nphi, inc, tag, signe):
    """Coque de révolution autour de X (elle glisse sur elle-même en tournant) : de l'élévation phi0 (couture) à phi1.
    rayon(x) = rayon intérieur ; signe = +1 haut, -1 bas ; inc = inclinaison du regard."""
    an = [[C + Vector((-demi, 0, 0))]]
    for i in range(1, nx):
        x = -demi * math.cos(PI * i / nx)
        r = rayon(x)
        fin = math.sin(PI * i / nx) ** .5
        q = []
        for j in range(nphi + 1):
            f = phi0 + (phi1 - phi0) * (j / nphi)
            q.append((r + ep * fin + (levre * fin if j == 0 else 0), f))
        for j in range(nphi, -1, -1):
            f = phi0 + (phi1 - phi0) * (j / nphi)
            q.append((r, f))
        an.append([C + Vector((x, -ro * math.cos(signe * f + inc), ro * math.sin(signe * f + inc))) for ro, f in q])
    an.append([C + Vector((demi, 0, 0))])
    N = 2 * (nphi + 1)
    m.loft(an, lambda i, j: "ext" if j < nphi else "dos" if j == nphi else "int" if j < N - 1 else "couture", tag,
           lambda i, j: 1.35 if j in (0, N - 1) else 1.0 if j <= nphi else .7)


def balance_oeil():
    def r(x):
        return OE_R * (1 - (x / OE_A) ** 2)
    for nom, s in (("Balance_Paupiere_H", 1), ("Balance_Paupiere_B", -1)):
        m = Mail()
        paupiere(m, PIV, OE_A, lambda x: r(x) * .945, .0036, .0030, math.radians(.6), math.radians(86), 9, 3, 0.0, "or", s)
        P[nom] = Piece(nom, m, 200)
    m = Mail()
    nx, k = 8, .86
    prof = [(0, -OE_A * .97)] + [(r(OE_A * .97 * math.cos(PI * i / nx)) * k, -OE_A * .97 * math.cos(PI * i / nx)) for i in range(1, nx)] + [(0, OE_A * .97)]
    m.revolution(prof, 10, axe="X", centre=PIV, t="lueur", phase=0)
    P["Lueur_Balance_Oeil"] = Piece("Lueur_Balance_Oeil", m, 200)


def anneau_ferme(m, sections, g, t, k=None):
    """Tore : sections = [liste de points] reliées en boucle."""
    L = m.loft(sections, g, t, k)
    n, a, b = len(L[0]), L[-1], L[0]
    fk = k or (lambda i, j: 1.0)
    for j in range(n):
        j2 = (j + 1) % n
        q = (len(sections) - 1, j)
        m.quad(a[j], a[j2], b[j2], b[j], g(*q) if callable(g) else g, t, fk(q[0], j), fk(q[0], j2), fk(0, j2), fk(0, j))


def maillon(m, a, b, large, ep, travers):
    """Maillon en hexagone allongé entre a et b, dans le plan (ab, travers), section triangulaire."""
    a, b = Vector(a), Vector(b)
    d = (b - a)
    L = d.length
    d.normalize()
    t = (Vector(travers) - d * Vector(travers).dot(d)).normalized()
    n = d.cross(t)
    c = (a + b) / 2
    s = []
    for u, v in ((-.5, 0), (-.24, .5), (.24, .5), (.5, 0), (.24, -.5), (-.24, -.5)):
        o = d * (u * L) + t * (v * large)
        i = d * (u * L * (1 - 2.3 * ep / L)) + t * (v * (large - 2.1 * ep))
        s.append([c + o + n * ep * .62, c + o - n * ep * .62, c + i])
    anneau_ferme(m, s, lambda i, j: "ml%d" % j, "or", lambda i, j: 1.15 if j < 2 else .75)


def perle(m, a, b, r, t="or", n=4):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    m.loft([[a], [(a + b) / 2 + (u * math.cos(2 * PI * j / n) + w * math.sin(2 * PI * j / n)) * r for j in range(n)], [b]], lambda i, j: "pe%d" % j, t, lambda i, j: 1.15 if i != 1 else 1.0)


def balance_plateau():
    m = Mail()
    H, R, n = PLAT_H, PLAT_R, 20
    # coupelle : fond plat (la victime y pose les pieds à 0,12 stud du bas), bord évasé et lèvre
    prof = [(.098, -H), (.148, -H + .020), (R, -H + .054), (.152, -H + .047), (.104, -H + .009)]
    m.revolution(prof, n, g=lambda i, j: ("ext", "ext", "lev", "int")[i], t=lambda i, j: "or_sombre" if i == 3 else "or", k=lambda i, j: (.6, .95, 1.35, 1.1, .8)[i],
                 cap0=("fond", "or"), cap1=("sol", "or_sombre"))
    # crochet : anneau dans le plan YZ passé dans la volute du fléau ; crochet à l'ORIGINE
    s = []
    for i in range(6):
        a = 2 * PI * i / 6 + PI / 6
        u = Vector((0, math.sin(a), math.cos(a)))
        c = Vector((0, 0, -.0065))
        s.append([c + u * .0275 + Vector((.0032, 0, 0)), c + u * .0275 - Vector((.0032, 0, 0)), c + u * .0215])
    anneau_ferme(m, s, lambda i, j: "cr%d" % j, "or", lambda i, j: 1.1)
    # joug à trois branches (large : la tête de la victime passe dessous)
    for q in range(3):
        az = math.radians(90 + 120 * q)
        u, w = Vector((math.cos(az), math.sin(az), 0)), Vector((-math.sin(az), math.cos(az), 0))
        ch = [u * .000 + Vector((0, 0, -.026)), u * .046 + Vector((0, 0, -.021)), u * .090 + Vector((0, 0, -.025)), u * .107 + Vector((0, 0, -.050))]
        ep = [(.010, .0060), (.0085, .0052), (.0072, .0046), (.004, .003)]
        m.balayage(ch, lambda i, x: [(0, ep[i][1]), (ep[i][0], -ep[i][1] * .8), (-ep[i][0], -ep[i][1] * .8)], g=lambda i, j: "jg%d_%d" % (q, j), t="or", k=lambda i, j: 1.25 if j == 0 else .85)
        haut, bas = u * .105 + Vector((0, 0, -.045)), u * .160 + Vector((0, 0, -H + .050))
        def pt(f):
            return haut.lerp(bas, f)
        # 3 grands maillons ouverts + 3 perles allongées
        for i, (f0, f1) in enumerate(((.0, .25), (.335, .585), (.67, .92))):
            maillon(m, pt(f0), pt(f1), .040, .0068, w if i != 1 else (w * .75 + u * .66))
        for f0, f1 in ((.225, .36), (.56, .695), (.895, 1.0)):
            perle(m, pt(f0), pt(f1), .0085)
    P["Balance_Plateau"] = Piece("Balance_Plateau", m, 700)


# ================================================================== MAILLET
def maillet():
    m = Mail()
    n = 16
    # tête : tambour de marbre blanc, deux larges bagues d'or, faces de frappe bombées, gorge lumineuse au milieu
    dm = [(0, .310), (.150, .310), (.190, .270), (.190, .216), (.212, .206), (.212, .148), (.188, .138), (.184, .062), (.160, .048)]
    prof = dm + [(r, -z) for r, z in reversed(dm)]
    kd = [1.0, 1.15, 1.3, .8, 1.3, 1.3, .75, 1.3, .7]
    k = kd + list(reversed(kd))
    or_ = {3, 4, 5, 11, 12, 13}
    m.revolution(prof, n, g=lambda i, j: "h%d" % i, t=lambda i, j: "or" if i in or_ else "or_sombre" if i in (7, 8, 9) else "blanc", k=lambda i, j: k[i])
    # douille d'or où entre le manche (+Y)
    m.revolution([(.088, .150), (.088, .206), (.056, .234)], 9, axe="Y", g=lambda i, j: "d%d" % i, t="or", k=lambda i, j: (.8, 1.3, .8)[i], cap0=("b", "or"), cap1=("b", "or"))
    def lo(a, h, y):
        return [Vector((a * math.sin(2 * PI * j / 8) * (1 if j % 2 == 0 else .92), y, h * math.cos(2 * PI * j / 8) * (1 if j % 4 == 0 else .82))) for j in range(8)]
    m.loft([lo(.080, .118, -.150), lo(.080, .118, -.196), lo(.060, .092, -.212), lo(.044, .070, -.200), [Vector((0, -.214, 0))]], lambda i, j: "am%d" % i, lambda i, j: "noir" if i == 3 else "or",
           lambda i, j: (.7, 1.1, 1.35, .9, 1.4)[i], ("b", "or"))
    p = P["Maillet_Tete"] = Piece("Maillet_Tete", m, 700)
    for i, (d, v) in enumerate((((-.10, -.08, .31), (1, .35, 0)), ((.09, .06, -.31), (-1, -.4, 0)))):
        p.veine_auto(d, v, .20, .013, 24 + i, .08, tag="veine_grise", sur=("blanc",), branches=0)
    # manche : fût noir, deux filets d'or torsadés, prise, pommeau
    m = Mail()
    N, ys = 10, [.200, .270, .340, .410, .480, .550, .620, .690]
    an = []
    for i, y in enumerate(ys):
        tw = 6.4 * (y - .2)
        r = lin(y, [(.2, .052), (.45, .043), (.69, .038)])
        an.append([Vector((r * f * math.cos(tw + a), y, r * f * math.sin(tw + a))) for a, f in
                   [(math.radians(b + 180 * q), f) for q in (0, 1) for b, f in ((-14, 1.0), (0, 1.26), (14, 1.0), (62, .96), (118, .96))]])
    m.loft(an, lambda i, j: "t%d" % (j if j % 5 in (0, 1) else (j // 5) * 5 + 2), lambda i, j: "or" if j % 5 in (0, 1) else "noir", lambda i, j: 1.3 if j % 5 == 1 else .95, ("b", "or"), ("b", "or"))
    m.revolution([(.040, .684), (.050, .692), (.050, .706), (.036, .714), (.034, .800), (.037, .880), (.052, .890), (.062, .912), (.052, .936), (.036, .944), (.050, .956), (.050, .976), (.030, .994), (0, 1.0)],
                 8, axe="Y", g=lambda i, j: "q%d" % (i if i in (0, 1, 2) else 3 if i in (3, 4) else 5 if i < 9 else 9), t=lambda i, j: "noir" if i in (3, 4) or i >= 9 else "or",
                 k=lambda i, j: (.8, 1.25, 1.25, .8, 1.0, .9, 1.0, 1.35, 1.0, .8, 1.2, 1.2, 1.2, 1.2)[i], cap0=("b", "or"))
    P["Maillet_Manche"] = Piece("Maillet_Manche", m, 400)
    m = Mail()
    s = []
    for i in range(16):
        a = 2 * PI * i / 16
        u = Vector((math.cos(a), math.sin(a), 0))
        s.append([u * .158 + Vector((0, 0, .046)), u * .1790 + Vector((0, 0, .022)), u * .1790 - Vector((0, 0, .022)), u * .158 - Vector((0, 0, .046))])
    anneau_ferme(m, s, lambda i, j: "l%d" % j, "lueur")
    P["Lueur_Maillet"] = Piece("Lueur_Maillet", m, 160)


# ================================================================== LE JUGE
A_ = [(-.03, .385), (.02, .365), (.07, .340), (.14, .315), (.24, .290), (.36, .270), (.48, .262), (.58, .268), (.655, .270), (.70, .256), (.735, .218), (.765, .155), (.79, .10)]
B_ = [(-.03, .165), (.02, .155), (.07, .142), (.14, .125), (.24, .115), (.36, .118), (.48, .126), (.58, .130), (.655, .124), (.70, .112), (.735, .098), (.765, .085), (.79, .072)]
C_ = [(-.03, .045), (.07, .040), (.24, .035), (.36, .025), (.48, .010), (.60, .0), (.79, .0)]
OUVRE = [(-.03, .215), (.10, .205), (.25, .180), (.40, .150), (.55, .110), (.66, .072), (.73, .042), (.79, .030)]   # demi-ouverture du manteau
E_ = 2 / 2.35


def corps(psi, z, off=0.0):
    """Volume du Juge : psi = azimut paramétrique depuis l'avant (-Y), + vers +X."""
    a, b, c = adouci(z, A_), adouci(z, B_), adouci(z, C_)
    s, k = math.sin(psi), math.cos(psi)
    n = Vector((s / a, -k / b, 0)).normalized()
    return Vector((a * sp(s, E_), c - b * sp(k, E_), z)) + n * off


def psi_de(x, z):
    return math.asin(max(-1, min(1, sp(x / adouci(z, A_), 1 / E_))))


# plis du manteau : (place 0..1 du bord +X au bord -X en passant par le dos, demi-largeur, amplitude, hauteur où il naît)
PLIS = [(.040, .012, .026, .74), (.088, .013, .034, .62), (.138, .015, .040, .72), (.198, .017, .028, .56), (.268, .021, .040, .68), (.375, .028, .034, .60), (.50, .030, .042, .66),
        (.625, .028, .034, .58), (.732, .021, .038, .70), (.802, .017, .030, .54), (.862, .015, .040, .70), (.912, .013, .032, .60), (.960, .012, .026, .74)]


def juge_robe():
    m = Mail()
    zs = [-.03, .025, .08, .15, .23, .32, .42, .52, .61, .68, .722, .748]
    al = random.Random(11)
    phase = [al.uniform(0, 6.28) for _ in PLIS]
    N = len(PLIS)
    NI = 11                                                       # colonnes de la robe intérieure (5 plis fins)
    an, ks = [], []
    for z in zs:
        li, kk = [], []
        xe = lin(z, OUVRE)
        bas = 1 - seg(z, .02, .45)
        eg, ed = xe + .010 * math.sin(z * 17 + 1) * (.4 + bas), xe + .010 * math.sin(z * 15 + 4) * (.4 + bas)
        # robe intérieure, en retrait
        for j in range(NI):
            u = -1 + 2 * j / (NI - 1)
            x = (ed if u < 0 else eg) * u * .985
            cr = j % 2 == 1
            am = .012 * lin(z, [(0, 1.5), (.35, 1), (.70, .5)])
            li.append(corps(psi_de(x, z), z, -.034 + (am if cr else -am)))
            kk.append(1.12 if cr else .50)
        # galon d'or du manteau (bord +X), manteau par le dos, galon (bord -X)
        def galon(x, s):
            q = [corps(psi_de(s * (x + d), z), z, o) for d, o in ((.0, -.012), (.004, .018), (.022, .021))]
            return q
        g = galon(eg, 1)
        li += g
        kk += [.8, 1.35, 1.05]
        p0, p1 = psi_de(eg + .024, z), 2 * PI - psi_de(ed + .024, z)
        for q, (f, w, amp, zn) in enumerate(PLIS):
            ff = doux((zn + .06 - z) / .34)
            f2 = PLIS[q + 1] if q < N - 1 else (1.02, 0, 0, 0)
            fs = doux((f2[3] + .06 - z) / .34)
            ampl = amp * ff * lin(z, [(0, 1.3), (.10, 1.08), (.35, .85), (.6, .7)])
            ond = (.007 * math.sin(z * 9 + phase[q]) + .004 * math.sin(z * 21 + phase[q] * 2)) * (1 - seg(z, .1, .7))
            for vl, a, off, k in ((0, f - w, ampl, 1.08), (0, f + w * .8, ampl * 1.12, 1.16), (1, (f + f2[0]) / 2 - ond * .3, -max(ampl, f2[2] * fs) * .72, 1 - .55 * max(ff, fs))):
                if q == N - 1 and vl:
                    continue
                psi = p0 + (p1 - p0) * (a + ond)
                li.append(corps(psi, z, off + .012))
                kk.append(k)
        g = galon(ed, -1)
        li += [g[2], g[1], g[0]]
        kk += [1.05, 1.35, .8]
        an.append(li)
        ks.append(kk)
    M = len(an[0])
    # pied : la pierre s'étale en langues irrégulières au ras du sol (sur les côtés et derrière seulement)
    for j in range(NI + 3, M - 3):
        q = (j - NI - 3) // 3
        e = .026 * math.sin(phase[min(q, N - 1)] * 3) + .012
        for i, w in ((0, 1.0), (1, .60), (2, .22)):
            n = Vector((an[i][j].x, an[i][j].y * 2, 0)).normalized()
            an[i][j] += n * e * w * seg(abs(an[i][j].x), .16, .28)

    def tag(i, j):
        return "or" if j in (NI, NI + 1, M - 3, M - 2) else "blanc"

    def grp(i, j):
        return "robe" if j < NI - 1 else "g%d" % j if j in (NI - 1, NI, NI + 1, M - 1, M - 2, M - 3) else "manteau"
    m.loft(an, grp, tag, lambda i, j: ks[i][j] * lin(zs[i], [(0, .80), (.10, .95), (.3, 1.0)]), ("dessous", "blanc"), ("dessus", "blanc"))
    # dalles de marbre noir soulevées et brisées autour de lui (il sort du sol)
    for x, y, az, la, ha, pe in ((-.300, -.128, -28, .060, .058, .55), (.285, -.133, 24, .055, .046, .60), (-.380, -.062, -44, .072, .130, .40), (.384, -.055, 40, .080, .160, .36), (.392, .050, 98, .060, .110, .45),
                                 (-.392, .055, -104, .062, .095, .48), (.300, .165, 145, .066, .085, .5), (-.270, .185, -150, .070, .125, .42), (.02, .225, 182, .080, .070, .55), (.345, -.108, 30, .045, .075, .60)):
        M_ = Matrix.Translation((x, y, -.03)) @ Matrix.Rotation(math.radians(az), 4, "Z") @ Matrix.Rotation(pe, 4, "X")
        e = .008 + .085 * ha                                      # épaisses quand elles sont grandes
        q = [(-la, 0), (la * .9, 0), (la * .82, ha * .62 + .03), (la * .18, ha + .034), (-la * .66, ha * .58 + .03)]
        m.loft([[M_ @ Vector((a, -e, b)) for a, b in q], [M_ @ Vector((a * .9, e, b * .97)) for a, b in q]], lambda i, j: "da%d" % j, "noir", lambda i, j: 1.4 if j in (2, 3, 4) else .75, ("d0", "noir"), ("d1", "noir"))
    p = P["Juge_Robe"] = Piece("Juge_Robe", m, 1800)
    W = ("blanc",)
    for i, (d, v, lo, la, br) in enumerate((((-.17, -.12, .56), (-.25, 0, -1), .42, .0095, 1), ((.165, -.12, .56), (.16, 0, -1), .27, .0095, 0))):
        p.veine_auto(d, v, lo, la, 40 + i, .06, tag="veine_grise", sur=W, branches=br, zigzag=.4)


def boucle(W, up, dn, yt, yb, n, evase=0.0, mod=None, zc=.875):
    """Boucle de capuchon : arrondie en haut, resserrée en pointe douce vers le fermail en bas ; evase = le tissu tombe sur les épaules."""
    out = []
    for j in range(n):
        f = 2 * PI * j / n
        s, c = math.sin(f), math.cos(f)
        k = mod(j) if mod else 1.0
        b = (1 - c) / 2
        x = W * sp(s, .88 + .34 * b * b) * (1 + evase * b * b) * k
        z = zc + (up if c > 0 else dn) * sp(c, .95) * (k if c > 0 else 1)
        out.append(Vector((x, yb + (yt - yb) * (1 + c) / 2, z)))
    return out


def juge_capuchon():
    m = Mail()
    n = 24
    pli = lambda a, d=0: (lambda j: 1 + a * (1 if (j + d) % 2 == 0 else -1))
    st = [(.062, .050, .085, .046, .046, 0), (.067, .091, .104, -.015, -.030, 0), (.067, .085, .112, -.092, -.062, 0), (.071, .080, .122, -.131, -.096, 0), (.080, .090, .131, -.147, -.110, 0), (.092, .099, .138, -.136, -.101, 0),
          (.090, .096, .136, -.112, -.082, .15), (.111, .104, .140, -.080, -.075, .75), (.104, .102, .138, -.050, -.050, .90), (.120, .108, .140, -.010, -.018, 1.25), (.111, .100, .130, .030, .022, 1.2),
          (.104, .078, .120, .078, .072, 1.1)]
    # le tissu retombe : au bas des côtés, chaque rang vient se poser sur l'épaule (azimut, hauteur) puis rentre dessous
    pose_ = {6: (20, .712), 7: (34, .700), 8: (48, .712), 9: (68, .733), 10: (100, .738), 11: (134, .705)}
    an = [[Vector((0, .066, .872))]]
    for i, (w, u, d, yt, yb, ev) in enumerate(st):
        L = boucle(w, u, d, yt, yb, n, ev * .55, pli(.02) if i >= 7 else None)
        if i in pose_:
            az, zt = pose_[i]
            for j in range(n):
                f = 360 * j / n
                g, f = (1, f) if f <= 180 else (-1, 360 - f)
                if f < 92 or (i == 6 and f > 170):
                    continue
                t = doux(seg(f, 90, 146))
                if i == 11 and f > 140:
                    L[j] = corps(math.radians((134 + 46 * (f - 140) / 40) * g), zt - .02 * (f - 140) / 40, .016)
                elif f > 158:
                    L[j] = corps(math.radians(az * (180 - f) / 22 * g), zt + .004, -.022)
                else:
                    L[j] = L[j].lerp(corps(math.radians(az) * g, zt, .024 + (.006 if i % 2 else -.002)), t)
        an.append(L)
    pole = Vector((0, .120, .845))
    an.append([an[-1][j].lerp(pole, .55) + Vector((0, .016 + (.005 if j % 2 else -.005) * (1 if 6 < j < n - 6 else 0), .004)) for j in range(n)])
    an.append([pole + Vector((0, .010, 0))])
    m.loft(an, lambda i, j: ("creux", "creux", "creux", "creux", "bi", "be", "bx")[i] if i < 7 else "drap", lambda i, j: "vide" if i < 4 else "or" if i < 6 or (i == 6 and (j <= 5 or j >= n - 6)) else "blanc",
           lambda i, j: (.6, .65, .7, .9, 1.1, 1.35, .9, .55, 1.15, .55, 1.18, .60, 1.05, 1.0 if not 6 < j < n - 6 else 1.06 if j % 2 else .86, 1.0)[i])
    # diadème : un petit fléau de balance posé sur le capuchon, bouts en volute, amande au front
    for s_ in (-1, 1):
        ch = [(0, .1085), (.030, .1065), (.060, .0940), (.084, .0745), (.102, .0560), (.119, .0510), (.129, .0610), (.124, .0735), (.113, .0700)]
        ha = [.0130, .0125, .0118, .0110, .0102, .0090, .0078, .0066, .004]
        m.balayage([Vector((s_ * x, -.082 + .10 * x, .875 + z)) for x, z in ch], lambda i, u: [(ha[i], 0), (0, ha[i] * 1.1), (-ha[i], 0), (0, -ha[i] * 1.1)], g=lambda i, j: "di%d%d" % (s_, j), t="or",
                   k=lambda i, j: 1.3 if j in (0, 3) else .85, haut=(0, 1, 0), cap0=("b", "or"), cap1=("b", "or"))
    c = Vector((0, -.104, .9775))
    m.loft([[c + Vector((0, -.012, 0))], [c + Vector((x, -.002, z)) for x, z in ((0, .0225), (.019, .012), (.031, 0), (.019, -.010), (0, -.013), (-.019, -.010), (-.031, 0), (-.019, .012))], [c + Vector((0, .020, 0))]],
           lambda i, j: "am%d" % i, "or", lambda i, j: 1.4 if i == 0 else .9)
    # prunelle de marbre noir, flottant juste devant la lumière
    if PRUNELLE_JUGE:
        d = Vector((0, -math.cos(OJ_INC), math.sin(OJ_INC)))
        u = Vector((0, d.z, -d.y))
        c = OJ + d * .0682
        m.loft([[c + d * .0010]] + [[c + (Vector((1, 0, 0)) * math.cos(2 * PI * j / 8) * .0105 + u * math.sin(2 * PI * j / 8) * .0135) * f - d * e for j in range(8)] for f, e in ((1, .0020), )] + [[c - d * .010]],
               "prun", "pupille")
    p = P["Juge_Capuchon"] = Piece("Juge_Capuchon", m, 900)
    for i, (d, v, lo) in enumerate((((.085, -.03, .95), (.1, .6, -.5), .13), ((-.10, -.02, .90), (0, .5, -.8), .12))):
        p.veine_auto(d, v, lo, .0045, 60 + i, .04, tag="veine_grise", sur=("blanc",), branches=0)


def juge_etole():
    m = Mail()
    zs = [.725, .675, .620, .56, .50, .44, .38, .32, .265]
    us = [-1, -.62, -.31, 0, .31, .62, 1]
    av, ar = [], []
    for i, z in enumerate(zs):
        w = lin(z, [(.265, .074), (.45, .060), (.60, .048), (.72, .026)])
        y0 = adouci(z, C_) - adouci(z, B_) + .004
        la, lb = [], []
        for u in us:
            o = .006 * math.cos(u * 4.6 + .7 * math.sin(z * 11)) * lin(z, [(.26, 1.2), (.6, .5)])
            zz = z - (.040 * (1 - abs(u)) if i == len(zs) - 1 else 0) - .010 * (1 - abs(u))
            q = Vector((u * w + .006 * math.sin(z * 13), y0 - o + .014 * u * u, zz))
            la.append(q)
            lb.append(q + Vector((0, .010, 0)))
        av.append(la)
        ar.append(lb)
    n = len(us)
    an = [a + list(reversed(b)) for a, b in zip(av, ar)]
    N = 2 * n
    or_c = {0, n - 2, n - 1, n, 2 * n - 2, 2 * n - 1}
    m.loft(an, lambda i, j: "av" if j < n - 1 else "tr1" if j == n - 1 else "ar" if j < N - 1 else "tr2", lambda i, j: "or" if j in or_c or i == len(zs) - 2 else "rouge",
           lambda i, j: 1.25 if j in (0, n - 1) else (.95 if j in (1, n - 2) else 1.0 + .16 * math.cos(us[j if j < n else N - 1 - j] * 4.6)), ("b0", "or"), ("b1", "or"))
    # fermail : amande d'or et de marbre noir, là où se rejoignent le capuchon et les deux pans du manteau
    zf = .706
    y = adouci(zf, C_) - adouci(zf, B_) - .020

    def lo(a, h, dy):
        return [Vector((a * math.sin(2 * PI * j / 8), y + dy - .10 * h * math.cos(2 * PI * j / 8), zf + h * math.cos(2 * PI * j / 8))) for j in range(8)]
    m.loft([lo(.030, .042, .020), lo(.036, .048, -.004), lo(.026, .036, -.016), lo(.019, .027, -.008), [Vector((0, y - .018, zf))]], lambda i, j: "fe%d" % i,
           lambda i, j: "rouge" if i == 3 else "or", lambda i, j: (.8, 1.2, 1.35, .9, 1.3)[i], ("b", "or"))
    P["Juge_Etole"] = Piece("Juge_Etole", m, 400)


def plis_manche(j, f, y, seed):
    return 1 + f * .085 * (1 if j % 2 else -1.1) * (1 + .4 * math.sin(j * 1.7 + y * 14 + seed))


def main_noire(m, O, f, r, u, ech):
    """Main ouverte, paume vers le bas. O = poignet ; f avant, r côté du petit doigt, u haut."""
    def L(a, b, c):
        return O + (f * a + r * b + u * c) * ech
    st = [(-.105, .024, .023, -.004), (-.010, .0215, .0175, 0), (.012, .031, .0150, .001), (.045, .040, .0140, -.001), (.074, .038, .0110, -.006)]
    m.loft([[L(a, w * sp(math.sin(2 * PI * j / 8), .8), c + h * sp(math.cos(2 * PI * j / 8), .8)) for j in range(8)] for a, w, h, c in st], "main", "noir",
           lambda i, j: 1.2 if j in (0, 1, 7) else .85, ("b0", "noir"), ("b1", "noir"))

    def doigt(a, b, c, az, lo, ra, droop, nom):
        d = f * math.cos(math.radians(az)) + r * math.sin(math.radians(az))
        q = [L(a, b, c)]
        for k, p in zip(droop, (.50, .32, .22)):
            q.append(q[-1] + (d * math.cos(k) - u * math.sin(k)) * lo * p * ech)
        m.balayage(q, lambda i, x: [(math.sin(2 * PI * j / 5) * ra * ech * (1.0, 1.0, .80, 0)[i], math.cos(2 * PI * j / 5) * ra * ech * (1.0, .95, .75, 0)[i]) for j in range(5)],
                   g=nom, t="noir", cap0=("b", "noir"), pointe1=True, k=lambda i, j: 1.25 if j == 0 else .95, haut=tuple(u))
    for i, (b, az, lo, ra) in enumerate(((-.029, -10, .100, .0108), (-.0095, -3, .116, .0114), (.010, 4, .110, .0110), (.0275, 13, .086, .0098))):
        doigt(.064, b, -.006, az, lo, ra, (.14, .50, .85), "dg%d" % i)
    doigt(.022, -.028, -.004, -50, .084, .0118, (.22, .45, .6), "po")


def bras_droit():
    N = 14
    # --- épaule -> coude : grosse boule drapée, brassard d'or au coude (il cache l'articulation)
    m = Mail()
    rows = [(.066, .050, 0), (.030, .080, .3), (-.015, .089, .8), (-.070, .084, 1), (-.130, .077, 1), (-.180, .076, .9), (-.186, .084, 0), (-.204, .087, 0), (-.222, .083, 0), (-.226, .066, 0)]
    an = [[EP + Vector((0, .083, 0))]] + [[EP + Vector((r * plis_manche(j, f, y, 0) * math.sin(2 * PI * j / N + y * 1.6 * min(1, f)), y, r * plis_manche(j, f, y, 0) * math.cos(2 * PI * j / N + y * 1.6 * min(1, f))))
                                           for j in range(N)] for y, r, f in rows]
    m.loft(an, lambda i, j: "e" if i < 6 else "o%d" % i, lambda i, j: "or" if i >= 6 else "blanc",
           lambda i, j: (.9, 1.3, 1.1, .7)[i - 7] if i >= 7 else 1.0 if i == 0 else 1 + (.16 if j % 2 else -.38) * rows[i - 1][2], None, ("b", "vide"))
    p = P["Juge_Epaule_D"] = Piece("Juge_Epaule_D", m, 1100)
    # --- coude -> main : manche en corolle à lèvre d'or, doublure cramoisie, poignet et poing de marbre noir
    m = Mail()
    rows = [(.036, .042, 0, 0), (.004, .058, 0, 0), (-.030, .060, .5, .002), (-.075, .068, 1, .008), (-.118, .084, 1, .020), (-.146, .104, .8, .034), (-.156, .113, .4, .040), (-.165, .105, .4, .038),
            (-.155, .094, .5, .034), (-.100, .056, .5, .010)]

    def an_m(y, r, f, pend):
        out = []
        for j in range(N):
            a = 2 * PI * j / N
            q = r * plis_manche(j, f * 1.1, y, 2)
            out.append(CO + Vector((q * math.sin(a), y, q * math.cos(a) - pend * ((1 - math.cos(a)) / 2) ** 2)))
        return out
    an = [[CO + Vector((0, .056, 0))]] + [an_m(*r) for r in rows] + [[CO + Vector((0, -.080, 0))]]
    m.loft(an, lambda i, j: "m" if i < 6 else "ml%d" % i if i < 8 else "int", lambda i, j: "blanc" if i < 6 else "or" if i < 8 else "rouge",
           lambda i, j: 1.0 if i in (0, 11) else (1 + (.16 if j % 2 else -.42) * rows[i - 1][2]) * (1.0 if i < 7 else (1.35, 1.1, .85, .6)[i - 7]))
    # poignet + dos de la main
    y0 = CO.y
    zc = MA.z + .045
    st = [(y0 - .085, .025, .025, 0), (y0 - .160, .026, .023, 0), (y0 - .182, .036, .022, -.004), (y0 - .218, .040, .021, -.009), (y0 - .254, .036, .018, -.014), (y0 - .268, .024, .010, -.018)]
    m.loft([[Vector((MA.x + a * sp(math.sin(2 * PI * j / 8), .8), y, zc + z + b * sp(math.cos(2 * PI * j / 8), .8))) for j in range(8)] for y, a, b, z in st], "main", "noir",
           lambda i, j: 1.2 if j in (0, 1, 7) else .9, ("b0", "noir"), ("b1", "noir"))

    # quatre doigts en anneau autour du manche, pouce par-dessus
    def doigt(y, a0, a1, r, e, n, w, nom):
        an_ = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            u = Vector((-math.sin(a), 0, math.cos(a)))
            f = 1.0 if i < n else .72
            bo = 1.12 if i in (1, 3) else 1.0
            an_.append([Vector((MA.x, y, MA.z)) + u * (r + da * e * f * bo) + Vector((0, db * w * f, 0)) for da, db in ((1, 0), (.3, 1), (-.9, .6), (-.9, -.6), (.3, -1))])
        m.loft(an_, nom, "noir", lambda i, j: 1.3 if j == 0 else .8, ("da", "noir"), ("db", "noir"))
    for q, dy in enumerate((-.039, -.013, .013, .039)):
        doigt(MA.y + dy, 8, 246 - 6 * abs(q - 1), .0232, .0112, 4, .0132, "d%d" % q)
    m.balayage([MA + Vector((.032, .032, .032)), MA + Vector((.039, .004, .012)), MA + Vector((.034, -.022, -.008)), MA + Vector((.020, -.040, -.020))],
               lambda i, u: [(math.sin(2 * PI * j / 5) * (.014, .0135, .012, 0)[i], math.cos(2 * PI * j / 5) * (.013, .0125, .011, 0)[i]) for j in range(5)], g="pouce", t="noir", pointe1=True,
               cap0=("b", "noir"), k=lambda i, j: 1.1)
    p = P["Juge_Bras_D"] = Piece("Juge_Bras_D", m, 1100)
    p.veine_auto(Vector((MA.x - .01, y0 - .185, zc + .02)), (.3, -1, 0), .075, .005, 74, .035, sur=("noir",), branches=0)


def bras_gauche():
    N = 14
    m = Mail()
    # (centre, rayon, pendant, plis) : l'épaule sort du manteau, la manche s'ouvre et tombe comme une draperie de statue
    st = [((.186, .030, .680), .058, 0, 0), ((.212, .003, .676), .080, 0, .3), ((.243, -.028, .664), .086, 0, .8), ((.282, -.062, .646), .081, .004, 1), ((.318, -.096, .632), .073, .030, 1),
          ((.349, -.130, .625), .068, .080, 1), ((.376, -.163, .626), .068, .140, 1), ((.398, -.193, .630), .074, .190, 1), ((.405, -.202, .631), .081, .200, .5), ((.410, -.209, .632), .074, .192, .5),
          ((.404, -.201, .631), .064, .175, .5), ((.376, -.163, .626), .050, .100, .5)]

    def ann(i):
        c, r, h, f = st[i]
        c = Vector(c)
        a, b = Vector(st[max(0, min(i, 8) - 1)][0]), Vector(st[min(9, min(i, 8) + 1)][0])
        tg = (b - a).normalized()
        co = tg.cross(Vector((0, 0, 1))).normalized()
        ha = co.cross(tg)
        out = []
        for j in range(N):
            t = 2 * PI * j / N
            w = ((1 - math.cos(t)) / 2) ** 1.5
            q = r * (1 + f * .065 * (1 if j % 2 else -1.1) * (1 + .4 * math.sin(j * 1.9 + i)))
            serre = 1 - .40 * w * min(1, h / .10)
            out.append(c + co * (q * math.sin(t) * serre) + ha * (q * math.cos(t)) - Vector((0, 0, h * w)) - tg * (.30 * h * w))
        return out
    an = [[Vector((.160, .055, .682))]] + [ann(i) for i in range(len(st))] + [[Vector((.352, -.133, .600))]]
    m.loft(an, lambda i, j: "m" if i < 8 else "ml%d" % i if i < 11 else "int", lambda i, j: "blanc" if i < 8 else "or" if i < 10 else "rouge",
           lambda i, j: 1.0 if i in (0, 13) else (1 + (.16 if j % 2 else -.42) * st[i - 1][3]) if i < 9 else (1.35, 1.1, .85, .55)[i - 9])
    f = Vector((.64, -.76, -.02)).normalized()
    u = (Vector((0, 0, 1)) - f * f.z).normalized()
    main_noire(m, Vector((.428, -.232, .640)), f, u.cross(f).normalized(), u, 1.22)
    p = P["Juge_Bras_G"] = Piece("Juge_Bras_G", m, 700)
    p.veine_auto((.43, -.24, .658), (.64, -.76, 0), .085, .005, 77, .035, sur=("noir",), branches=0)


def juge_oeil():
    def r(x, k=1.0):
        return OJ_R * k * math.sqrt(max(0.0, 1 - (x / OJ_A) ** 2))
    for nom, s in (("Juge_Paupiere_H", 1), ("Juge_Paupiere_B", -1)):
        m = Mail()
        paupiere(m, OJ, OJ_A, r, .0045, .0030, math.radians(.6), math.radians(76), 7, 3, OJ_INC, "vide", s)
        P[nom] = Piece(nom, m, 100)
    # amande de lumière VERTICALE, seule dans le vide ; les paupières l'enferment par devant
    m = Mail()
    n, E, X = 16, math.radians(43), .0265

    def pt(j, f, k):
        t = 2 * PI * j / n
        e = E * math.cos(t) * f
        x = X * (1 - math.cos(t) ** 2) ** .85 * (1 if math.sin(t) >= 0 else -1) * f
        q = r(x, k)
        return OJ + Vector((x, -q * math.cos(e + OJ_INC), q * math.sin(e + OJ_INC)))
    m.loft([[pt(0, 0, .925)], [pt(j, .58, .915) for j in range(n)], [pt(j, 1, .87) for j in range(n)], [pt(j, .5, .80) for j in range(n)], [pt(0, 0, .79)]], "a", "lueur")
    # l'axe des paupières est le centre de la BOÎTE de cette pièce (code du finisher) : un grain caché dans le tissu, derrière, la recentre sur OJ
    lo = [min(p[i] for p in m.v) - OJ[i] for i in range(3)]
    c = OJ + Vector((0, -lo[1], -lo[2]))
    g = .0012
    m.loft([[c], [c + Vector((g, -g, -g)), c + Vector((-g, -g, -g)), c + Vector((0, 0, -g * 1.5))]], "grain", "lueur", None, None, ("grain", "lueur"))
    P["Lueur_Juge_Oeil"] = Piece("Lueur_Juge_Oeil", m, 120)


# ================================================================== À PART
def sceau():
    m = Mail()
    n = 18
    al = random.Random(5)
    ray = [.5 * (1 - .075 * (1 + math.sin(j * 2 * PI / n * 3 + 1.1)) / 2 - .050 * (1 + math.sin(j * 2 * PI / n * 5 + .4)) / 2 - .025 * al.random()) for j in range(n)]
    ray = [r * .5 / max(ray) for r in ray]

    def an(f, y, plein=0.0):
        return [Vector(((ray[j] * (1 - plein) + .5 * plein) * f * math.sin(2 * PI * j / n), y, (ray[j] * (1 - plein) + .5 * plein) * f * math.cos(2 * PI * j / n))) for j in range(n)]
    m.loft([[Vector((0, .046, 0))], an(.80, .046, .3), an(1.0, .012), an(.90, -.054), an(.69, -.022, 1.0), [Vector((0, -.022, 0))]],
           lambda i, j: ("dos", "bord", "bord", "crete", "champ")[i], "rouge", lambda i, j: (1.0, .85, .9, 1.4, .58, .95)[i])

    def barre(p, q, l0, l1, h=.040):
        p, q = Vector((p[0], -.018, p[1])), Vector((q[0], -.018, q[1]))
        d = (q - p).normalized()
        c = d.cross(Vector((0, 1, 0)))
        H = Vector((0, -h, 0))
        m.loft([[p - c * l0, p - c * l0 * .45 + H, p + c * l0 * .45 + H, p + c * l0], [q - c * l1, q - c * l1 * .45 + H, q + c * l1 * .45 + H, q + c * l1]],
               lambda i, j: "r%d" % j, "rouge", lambda i, j: 1.4 if j in (1, 2) else .8, ("r", "rouge"), ("r", "rouge"))
    barre((0, -.235), (0, .13), .040, .026)
    barre((-.12, -.245), (.12, -.245), .030, .030)
    barre((.016, .1685), (-.235, .115), .036, .020)
    barre((-.016, .1685), (.235, .115), .036, .020)
    for s in (-1, 1):
        x = .225 * s
        m.loft([[Vector((x - .092, -.018, -.045)), Vector((x + .092, -.018, -.045)), Vector((x, -.018, .115))],
                [Vector((x - .050, -.050, -.022)), Vector((x + .050, -.050, -.022)), Vector((x, -.046, .070))]], lambda i, j: "pl%d" % j, "rouge", lambda i, j: 1.35 if i else .8, ("r", "rouge"), ("pf", "rouge"))
        m.loft([[Vector((x - .105, -.018, -.045)), Vector((x + .105, -.018, -.045)), Vector((x + .05, -.018, -.100)), Vector((x - .05, -.018, -.100))],
                [Vector((x - .085, -.054, -.055)), Vector((x + .085, -.054, -.055)), Vector((x + .04, -.054, -.088)), Vector((x - .04, -.054, -.088))]], lambda i, j: "pp%d" % j, "rouge",
               lambda i, j: 1.4 if i else .8, ("r", "rouge"), ("pf", "rouge"))
    P["Sceau"] = Piece("Sceau", m, 350)
    P["Sceau"].nettoyer()


def eclats_sceau():
    """Le même sceau coupé en 4 par une cassure en escalier (jamais deux traits qui se croisent) ; chaque morceau est refermé."""
    import bmesh
    src = P["Sceau"]
    # traits choisis entre les pièces du relief : 1 = en travers du fût, 2 = entre le fût et le plateau, 3 = à côté du pied
    bases = [(Vector((0, 0, -.150)), Vector((.10, .12, 1))), (Vector((.105, 0, 0)), Vector((1, .15, .10))), (Vector((-.150, 0, -.2)), Vector((1, -.12, .42)))]
    for k in range(4):
        p = Piece.__new__(Piece)
        p.nom, p.budget, p.defauts, p.rates, p.base = "Sceau_Eclat_%d" % (k + 1), 100, (0, 0), 0, 0
        bm = p.bm = src.bm.copy()
        L = bm.loops.layers
        p.ln, p.lk, p.lc, p.lt = L.float_vector["nn"], L.float["kk"], L.float["cc"], bm.faces.layers.int["tt"]
        # le relief devient une seule coque fermée par morceau : on coupe tout et on rebouche coque par coque
        coupes = [(bases[0], 1 if k < 2 else -1), (bases[1] if k < 2 else bases[2], 1 if k % 2 == 0 else -1)]
        for (co, no), s in coupes:
            no = no.normalized() * s
            r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=co, plane_no=no, clear_inner=True)
            bords = [e for e in bm.edges if e.is_boundary]
            avant = set(bm.faces)
            bmesh.ops.holes_fill(bm, edges=bords, sides=0)
            for f in set(bm.faces) - avant:
                f[p.lt] = G_["TAGS"].index("rouge")
                f.normal_update()
                if f.normal.dot(no) > 0:
                    f.normal_flip()
                for l in f.loops:
                    l[p.ln], l[p.lk], l[p.lc] = -no, .62, 0.0
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])
        p.nettoyer()
        p.trianguler()
        p.defauts = (sum(1 for e in bm.edges if not e.is_manifold), 0)
        p.base = len(bm.faces)
        P[p.nom] = p


def debris():
    # feuille d'or froissée : longueur 1 suivant Y
    m = Mail()
    lig = [(-.5, 0.0, 0), (-.27, .17, .035), (.02, .25, -.045), (.28, .17, .050), (.5, 0.0, -.01)]
    def pt(i, u, s):
        y, w, z = lig[i]
        return Vector((u * w + .03 * math.sin(i * 2), y + .02 * u, z + (-.075, .035, -.05)[int(round(u)) + 1] * (1 if i % 2 else -.7) * (w / .25) + s * .010))
    an = []
    for i in range(5):
        an.append([pt(i, 0, 0)] if lig[i][1] == 0 else [pt(i, -1, 0), pt(i, 0, 1), pt(i, 1, 0), pt(i, 0, -1)])
    m.loft(an, lambda i, j: "f%d_%d" % (i, j), "or", lambda i, j: 1.35 if (i + j) % 2 else .85)
    P["Feuille_Or"] = Piece("Feuille_Or", m, 40)
    # éclat de marbre : tesson facetté, longueur 1 suivant Y
    m = Mail()
    m.loft([[Vector((.02, -.5, .01))], [Vector((-.13, -.22, -.05)), Vector((.10, -.27, -.06)), Vector((.14, -.20, .06)), Vector((-.07, -.25, .08))],
            [Vector((-.17, .13, -.07)), Vector((.13, .07, -.08)), Vector((.17, .16, .05)), Vector((-.10, .10, .11))], [Vector((-.05, .5, 0))]], lambda i, j: "e%d_%d" % (i, j), "noir",
           lambda i, j: 1.2 if j % 2 else .95)
    p = P["Eclat_Marbre"] = Piece("Eclat_Marbre", m, 40)
    p.veine([(-.02, -.20, .10), (.03, .11, .12)], .035, sur=("noir",), prof=.08, effile=(False, False))


def astre():
    m = Mail()
    n = 28
    m.revolution([(0, -.15), (.45, -.118), (.80, -.052), (1.0, 0), (0, .06)], n, g=lambda i, j: "a" if i < 3 else "b", t="vide", k=lambda i, j: (.75, .8, 1.0, 1.7, .8)[i])
    P["Astre"] = Piece("Astre", m, 200)
    m = Mail()
    al = random.Random(21)
    # éclipse : un croissant de lumière, large d'un côté, presque nul de l'autre
    s, N = [], 34
    for i in range(N):
        a = 2 * PI * i / N
        u = Vector((math.cos(a), math.sin(a), 0))
        e = 1.024 + .110 * ((1 + math.cos(a - 2.2)) / 2) ** 2.2 + .010 * al.random()
        s.append([u * .975, u * ((.975 + e) / 2) + Vector((0, 0, -.012)), u * e])
    anneau_ferme(m, s, "c", "lueur")
    # flammes : lames de lumière couchées dans le même sens, longues du côté du croissant, courtes en face
    for a, gr in ((.25, .16), (.80, .34), (1.18, .20), (1.62, .72), (1.98, .42), (2.36, 1.0), (2.80, .55), (3.12, .84), (3.62, .38), (4.10, .56), (4.62, .22), (5.12, .30), (5.72, .14)):
        L_, W0 = .30 + .52 * gr, .030 + .052 * gr
        H_ = .07 + .40 * gr
        fs, ws = (0, .20, .48, .76, 1), (0, .62, .82, .40, 0)
        pt = [Vector((math.cos(a + L_ * f), math.sin(a + L_ * f), 0)) * (1.004 + H_ * f ** 1.7) for f in fs]
        L = []
        for q in range(5):
            t = (pt[min(q + 1, 4)] - pt[max(q - 1, 0)]).normalized()
            v = Vector((t.y, -t.x, 0))
            w = W0 * ws[q]
            bord = [pt[q] - v * w, pt[q] + v * w]
            bord = [x * max(1, .985 / x.length) for x in bord]
            L.append([pt[q]] if q in (0, 4) else [bord[0], pt[q] + Vector((0, 0, -.012)), bord[1]])
        m.loft(L, "c", "lueur")
    P["Lueur_Couronne"] = Piece("Lueur_Couronne", m, 500)


# ================================================================== REPÈRES, FICHE, EXPORT
REPERES = {"Origine": (0, 0, 0), "Haut": (0, 0, 1), "Avant": (0, -1, 0), "Fleau": tuple(PIV), "Crochet_G": (BRAS, 0, CRO_Z), "Crochet_D": (-BRAS, 0, CRO_Z),
           "Epaule_D": tuple(EP), "Coude_D": tuple(CO), "Main_D": tuple(MA)}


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


def fiche():
    objs = {}
    for o in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        co = [v.co for v in o.data.vertices]
        objs[o.name] = {"min": [round(min(c[i] for c in co), 4) for i in range(3)], "max": [round(max(c[i] for c in co), 4) for i in range(3)], "triangles": len(o.data.polygons)}
    tot = {k: {"triangles": sum(objs[n]["triangles"] for n in noms), "budget": b} for k, (noms, b) in TOTAUX.items()}
    k = math.sin(math.radians(23))
    d = {
        "repere": "Blender : +Z haut, -Y avant, metres. Dans le cadre du code (Roblox) : (-x, z, y). Groupes superposes a l'origine.",
        "objets": objs, "totaux": tot, "budget": {n: BUDGET[n] for n in BUDGET},
        "reperes": {"Marqueur_" + n: [round(x, 4) for x in p] for n, p in REPERES.items()},
        "paupieres": {
            "ATTENTION": "le code (FinisherReckoning.lua, lignes 34-35) a les signes inverses : mettre PAUPIERE_BALANCE = { H = 52, B = -52 } et PAUPIERE_JUGE = { H = 52, B = -52 }",
            "pivot": "axe X passant par le centre de la boite de Lueur_Balance_Oeil / Lueur_Juge_Oeil (ce que fait deja le code)",
            "angle_code_roblox_deg": {"Balance_Paupiere_H": [0, 52], "Balance_Paupiere_B": [0, -52], "Juge_Paupiere_H": [0, 52], "Juge_Paupiere_B": [0, -52]},
            "angle_blender_deg": {"Balance_Paupiere_H": [0, -52], "Balance_Paupiere_B": [0, 52], "Juge_Paupiere_H": [0, -52], "Juge_Paupiere_B": [0, 52]}},
        "balance": {"plateau_hauteur": PLAT_H, "plateau_hauteur_contrat": .42, "plateau_diametre": 2 * PLAT_R, "sol_du_jeu_passe_a_z": round(CRO_Z - PLAT_H - BRAS * k - .08 / 13, 4),
                    "hauteur_visible_au_dessus_du_sol": round(1 - (CRO_Z - PLAT_H - BRAS * k - .08 / 13), 4), "axe_paupieres": [round(x, 4) for x in PIV],
                    "conseil_plafond": "FinisherReckoning.lua ligne 145 : K = (plafond - 0.5) / 0.72 ; fleau penche, le bout haut monte a 0,92 x K au-dessus du sol : mettre 0.92 (sinon il traverse les plafonds de moins de 12 studs)"},
        "juge": {"axe_oeil": [round(x, 4) for x in OJ], "bas_enterre": "la robe descend a z = -0,03 expres (il se penche) ; du sol au sommet = 1,0",
                 "conseil_hauteur": "H = 22 (code) : maillet leve et oeil dans l'ecran d'un joueur a 14 studs, astre a moitie hors champ ; H = 26 : le maillet sort de l'ecran"},
    }
    with open(FICHE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    for n, t in tot.items():
        if t["triangles"] > t["budget"]:
            print("  !!! HORS BUDGET", n, t)
    for n, b in BUDGET.items():
        if objs[n]["triangles"] > b:
            print("  !!! HORS BUDGET", n, objs[n]["triangles"], ">", b)


def main():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    blanc = bpy.data.materials.new("Reckoning_Blanc")
    blanc.use_nodes = True
    b = next(n for n in blanc.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Roughness"].default_value = .5
    print("RECKONING : objets d'effets")
    for f in (balance_pied, balance_fleau, balance_oeil, balance_plateau, maillet, juge_robe, juge_capuchon, juge_etole, bras_droit, bras_gauche, juge_oeil, sceau, eclats_sceau, debris, astre):
        f()
    juge = [P[n] for n in ("Juge_Robe", "Juge_Capuchon", "Juge_Etole")]
    ombres = {"Balance_Pied": ("Balance_Pied",), "Balance_Fleau": ("Balance_Fleau",), "Juge_Robe": ("Juge_Robe", "Juge_Capuchon", "Juge_Etole", "Juge_Bras_G", "Juge_Epaule_D"),
              "Juge_Capuchon": ("Juge_Robe", "Juge_Capuchon"), "Juge_Etole": ("Juge_Robe", "Juge_Capuchon", "Juge_Etole"), "Juge_Bras_G": ("Juge_Bras_G", "Juge_Robe", "Juge_Capuchon")}
    for n in list(BUDGET):
        finir(P[n], [P[q] for q in ombres.get(n, (n,))], portee=.30 if n.startswith("Juge") else .16 if n.startswith("Balance") else .25, blanc=blanc, bosse=.8 if n != "Balance_Plateau" else .5)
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
