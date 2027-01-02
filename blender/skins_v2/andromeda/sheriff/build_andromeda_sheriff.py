# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA (MYTHIC ; id « Andromeda ») : LE MODÈLE. Le karambit d'acier qui contient une galaxie, devenu revolver.
Commande : docs/skins_v2/DIRECTION_ARTISTIQUE.md §2 ; contrat : docs/bundles/CONTRAT_SHERIFFS.md.

Lancer (toujours par lancer_blender.sh) :
  bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh C:/.../build_andromeda_sheriff.py [-- etapes...]
  étapes : modele (pièces, atlas, FBX, fiche.json, triangles.txt, .blend) ; cuire (ombres et arêtes) ; peindre ; rien = tout.
  Les rendus : rendre_andromeda_sheriff.py. La peinture seule : python -I -B peindre_andromeda_sheriff.py
Blender ouvert : import build_andromeda_sheriff as b ; b.monter_en_direct("ANDROMEDA", 0.15)

Construction en millimètres, objets en mètres. +X = flanc gauche, -Y = avant, +Z = haut. Chaque pièce est faite de volumes fermés.
Le flanc droit est le miroir du gauche et relit les mêmes textures.
"""
import bpy, os, sys, math, json, time, hashlib, pickle
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_andromeda as F
import maille_andromeda as Ma
from maille_andromeda import (Maille, Repere, FLANC, DOS, DESSUS, PL, prisme, tour, loft, tube, lisse, rivet, boulon, anneau, decaler, arrondir, arc, trianguler, norme, cache, nc,
                              CIEL, GALAXIE, OR, ACIER, POLI, PLANETE, SUIE, LAITON, PLOMB, MANCHE)
Z = np.array
ID = "Andromeda"
FBX = os.path.join(ICI, "Sheriff_Andromeda.fbx")
CACHE = os.path.join(ICI, "_cache")

FIXES = ["Corps_Carcasse", "Corps_Canon", "Corps_Croissant", "Corps_Crosse"]
CARTOUCHES = ["Barillet_Cartouche_%d" % i for i in range(1, 7)]
PLANETES = ["Barillet_Planete_%d" % i for i in range(1, 7)]
GYRO = ["Planete", "Anneau_1", "Anneau_2"]
DISQUES = ["Galaxie_G", "Galaxie_D"]
PIECES = FIXES + ["Barillet"] + CARTOUCHES + PLANETES + ["Grue", "Chien", "Detente"] + GYRO + DISQUES
AXE_Y = lambda x, z: Repere((x, 0, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))            # tour autour d'un axe parallèle à Y ; h = y
AXE_X = lambda y, z: Repere((0, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0))            # axe parallèle à X ; h = x


def x_dos(y, z):
    """flanc du dos de la carcasse en (y, z)"""
    P = Z(F.demi_dos(*[float(v) for v in F.dos(z)], False))
    return float(np.interp(y, P[:, 1], P[:, 0]))


MED_C = (x_dos(*F.MED) + 0.15, *F.MED)
REPERES = {"Prise": F.PRISE, "Haut": F.HAUT, "Bout": F.BOUT, "Centre": F.CENTRE, "Visee": F.VISEE, "AxeChien": F.AXE_CHIEN, "AxeDetente": F.AXE_DETENTE, "AxeGrue": F.AXE_GRUE,
           "AxePlanete": F.GYRO, "AxeGalaxie_G": MED_C, "AxeGalaxie_D": (-MED_C[0], *F.MED)}


def autour(p, n, vers=(0, 0, 1)):
    """repère posé en p, normale n, V le plus près possible de « vers »"""
    n = norme(n)
    v = Z(vers, float)
    v = norme(v - n * (v @ n))
    return Repere(p, np.cross(v, n), v, n)


# ------------------------------------------------------------------ LE CANON : tube d'acier, bande, guidon en croissant, bague d'or
def canon(M):
    p = F.CANON
    m = []
    for (a, ra), (b, rb) in zip(p, p[1:]):
        y = (a + b) / 2
        m.append(OR if (-59.55 < y < -54.0 or -149.6 < y < -146.0 or -231.3 < y < -222.0) else SUIE if y > F.Y_BOUCHE and ra <= 5.4 and rb <= 5.4 else ACIER)
    n = len(p) - 1
    tour(M, "tube", AXE_Y(0, F.ZB), p, 28, m, angle0=-math.pi / 2, dens=1.0, caches=(0, n - 2, n - 1), etages={n - 4: "bouche", n - 5: "bouche"})
    # la bande : flancs de ciel, dessus d'acier
    R = []
    for y, a, b, z in F.courbe(F.BANDE, 2):
        o = 64.0 if y < -53 else 71.8                                          # au-dessus du barillet, elle reste dans l'épaisseur du cadre
        R.append([(a, y, o), (a, y, z - 1.9), (b + 0.3, y, z - 0.5), (b - 0.3, y, z), (-b + 0.3, y, z), (-b - 0.3, y, z - 0.5), (-a, y, z - 1.9), (-a, y, o)])
    loft(M, "bande", R, ACIER, 1.0, mats=[CIEL, CIEL, ACIER, ACIER, ACIER, CIEL, CIEL, CIEL], bouts=(False, True))
    # le guidon : une corne de croissant
    prisme(M, "guidon", FLANC, F.GUIDON, -1.55, 1.55, ACIER, c0=0.45, c1=0.45, bout0=True, dens=1.2, dens_chant=1.2)


# ------------------------------------------------------------------ LE CROISSANT
def croissant(M):
    I, O, e, t, s = F.croissant(3)
    d = norme
    w = np.linalg.norm(O - I, axis=1)
    c, k, g = F.fenetre(t, w)
    G = []
    for i in range(len(t)):
        ei, wi = e[i], w[i]
        f = F.L_FILET * g[i]
        h = F.H_FILET * g[i]
        fo = ei + h - (h + F.CREUX) * min(1.0, k[i] / 0.8)                    # le fond de la fenêtre ; là où elle se ferme, il rejoint le filet
        a, b = c[i] - k[i], c[i] + k[i]                                       # bords de la fenêtre
        ch = 0.24 * ei                                                        # proportionnel : l'angle du chanfrein ne change pas, donc le reflet ne casse pas en route
        biseau = b + f + 0.12 * g[i]
        fil = wi - min(2.3, 0.18 * wi)
        L = [(0.0, 0.60 * ei), (ch, ei), (a - f - 0.1 * g[i], ei), (a - f, ei + h), (a, ei + h), (a, fo), (c[i], fo), (b, fo), (b, ei + h), (b + f, ei + h), (biseau, ei),
             (biseau + 0.55 * (fil - biseau), ei * 0.66), (fil, max(0.24 * ei, 0.35)), (wi, 0.16)]
        G.append(L)
    mats = [ACIER, ACIER, OR, OR, OR, GALAXIE, GALAXIE, OR, OR, OR, ACIER, ACIER, POLI]
    U = lambda i, n: (float(s[i]), float(n))

    def pt(i, n, x):
        q = I[i] + (O[i] - I[i]) / w[i] * n
        return (x, float(q[0]), float(q[1]))
    M.volume()
    N = len(t)
    for cote, cp in ((1, False), (-1, True)):
        for j in range(len(mats)):
            for i in range(N - 1):
                a0, a1, b0, b1 = G[i][j], G[i][j + 1], G[i + 1][j], G[i + 1][j + 1]
                off = lambda q, jj: q[0] + (0.9 if jj >= 5 else 0) + (0.9 if jj >= 8 else 0)          # les deux petites parois prennent leur place dans le dessin
                uv = [U(i, off(a0, j)), U(i, off(a1, j + 1)), U(i + 1, off(b1, j + 1)), U(i + 1, off(b0, j))]
                M.face([pt(i, a0[0], cote * a0[1]), pt(i, a1[0], cote * a1[1]), pt(i + 1, b1[0], cote * b1[1]), pt(i + 1, b0[0], cote * b0[1])], uv, "croissant", mats[j], 1.55, cp)
    for i in range(N - 1):                                                    # le dos creux, et le fil
        x0, x1 = G[i][0][1], G[i + 1][0][1]
        M.face([pt(i, 0, x0), pt(i, 0, -x0), pt(i + 1, 0, -x1), pt(i + 1, 0, x1)], [(s[i], x0), (s[i], -x0), (s[i + 1], -x1), (s[i + 1], x1)], "creux", ACIER, 0.8)
        M.face([pt(i, w[i], 0.16), pt(i, w[i], -0.16), pt(i + 1, w[i + 1], -0.16), pt(i + 1, w[i + 1], 0.16)], cache(4), nc(POLI), POLI, 0.2)
    for i in (0, N - 1):
        q = G[i] + [(n, -x) for n, x in G[i][::-1]]
        if i:                                                                 # la pointe : un tout petit méplat convexe
            q = [q[0], q[1], q[12], q[13], q[14], q[15], q[-2], q[-1]]
            M.np += 1
        q = [p for k_, p in enumerate(q) if math.dist(p, q[k_ - 1]) > 1e-3]       # au talon la fenêtre est fermée : ses points se confondent, Blender les refuse
        P = [pt(i, n, x) for n, x in q]
        if i:
            P = [pt(i, n, x) for n, x in G[i]] + [pt(i, n, -x) for n, x in G[i][::-1]]
            o = tuple(np.mean(P, 0) + Z((0, -0.5, 0.5)))
            for a, b in zip(P, P[1:] + P[:1]):
                M.face([a, b, o], cache(3), nc(POLI), POLI, 0.2, suite=True)
        else:
            M.pleine([q], [P], [cache(len(q))], nc(ACIER), ACIER, 0.2)
    # la garde d'or : le serti entre la carcasse et la lame
    C = arrondir([(-53.0, -6.2), (-53.0, 36.6), (-58.6, 33.2), (-58.2, -8.4)], [0, 0, 1.6, 2.0], 2)
    prisme(M, "serti", FLANC, C, -6.9, 6.9, OR, c0=0.9, c1=0.9, seg=2, bout0=True, dens=1.0, dens_chant=0.8)


# ------------------------------------------------------------------ LA CARCASSE
def cadre(M):
    """le C de la carcasse : dessus, avant, dessous ; le dos le referme"""
    X = F.X_CADRE
    a, b = F.Y_AR, 11.6
    C = [(-54.6, 75.4), (-54.6, 1.5), (-50.5, -1.5), (-45.0, 4.6), (-17.5, 7.4), (-17.5, 17.5), (4.5, 17.5), (4.5, 7.4), (15.0, 2.5), (15.0, 23.4),
         (-43.0, 23.4), (-43.0, 10.2), (-48.6, 10.2), (-48.6, 69.3), (b, 69.3), (b, 78.0), (-30.0, 78.0)]
    C = arrondir(C, [3.0, 2.4, 2.4, 6.0, 0, 0, 0, 0, 0, 0, 0, 0.8, 0.8, 2.5, 0, 0, 20.0], 3)
    prisme(M, "cadre", FLANC, C, -X, X, CIEL, c0=1.3, c1=1.3, seg=2, bout0=0.6, dens=1.15, dens_chant=0.55)
    prisme(M, "bouchon", FLANC, [(-50, 8.6), (-50, 24.4), (-42.0, 24.4), (-42.0, 8.6)], -10.2, 4.2, CIEL, dens=0.3, dens_chant=0.3)
    # platines de la détente : elles ferment la fosse
    d0 = len(M.f)
    P = arrondir([(-21.5, 6.6), (9.0, 6.6), (9.0, 20.6), (-21.5, 20.6)], [3.0, 3.0, 3.0, 3.0], 3)
    prisme(M, "platine", FLANC, P, 3.1, F.X_FLASQUE, CIEL, c1=0.7, seg=2, dens=1.1, dens_chant=0.4)
    vis(M, Repere((F.X_FLASQUE, F.AXE_DETENTE[1], F.AXE_DETENTE[2]), (0, 1, 0), (0, 0, 1)), 2.9)
    for y, z in ((-50.8, 60.5), (-50.8, 30.0)):
        vis(M, Repere((X, y, z), (0, 1, 0), (0, 0, 1)), 2.0)
    M.miroir(d0)


_VIS = set()


def vis(M, G, r):
    """tête de vis d'or bombée (fente peinte)"""
    nom = "vis_%d" % round(10 * r)
    cp = nom in _VIS
    _VIS.add(nom)
    tour(M, nom, G, [(-1.6, 0), (-1.6, r), (0.55, r), (1.0, r * 0.82), (1.15, 0)], 10, OR, dens=1.3, plat=(2, 3), caches=(0, 1), copie=cp)


def arriere(M):
    """le dos : un galet lisse, étroit derrière le barillet (on voit les planètes), fendu pour le chien"""
    ZS = [1.5, 3.0, 5.5, 9.0, 13.0, 18.0, 23.0, 28.0, 33.99, 34.0, 39.0, 44.0, 49.0, 54.0, 59.0, 63.5, 67.5, 71.0, 73.8, 76.2, 78.2]
    R = []
    for i, z in enumerate(ZS):
        ya = F.Y_AR + 7.0 * max(0.0, 1 - z / 10.0) ** 1.8                     # le coin du bas, sous la platine, est arrondi
        g = F.demi_dos(*[float(v) for v in F.dos(z)], i >= 9, ya)
        R.append([(0.0, ya, z)] + [(x, y, z) for x, y in g] + [(-x, y, z) for x, y in g[::-1]])
    k = len(R[0])
    m = [CIEL] * k
    q = (k - 1) // 2
    m[q - 1] = m[q] = m[q + 1] = [ACIER] * 8 + [SUIE] * (len(R) - 9)          # en bas, la soie d'acier de la crosse remonte jusqu'à la fente ; au-dessus, l'intérieur de la fente
    # deux volumes superposés au même plan donneraient une fente : la marche est dans le même loft
    loft(M, "arriere", R, CIEL, 1.35, mats=m, bouts=(False, True), plans=[(p[0], p[1]) for p in R[-1]])
    # médaillons : la bague d'or ; le disque est une pièce à part
    d0 = len(M.f)
    G = autour(MED_C, F.N_MED)
    r0, r1 = F.R_MED + 0.25, F.R_SERTI
    tour(M, "serti_m", G, [(-5.0, r0), (-5.0, r1), (0.75, r1), (1.45, r1 - 0.55), (1.45, r1 - 1.15), (0.8, r0 + 0.25), (0.3, r0)], 32, OR, dens=1.3, plat=(1, 2, 3, 4, 5), caches=(0, 6), ferme=True)
    M.miroir(d0)
    # la hausse : un berceau en croissant
    a = math.degrees(math.asin((88.7 - 86.0) / 9.4))
    ext = arc(0, 86.0, 9.4, a, 0, 2) + [(9.3, 80.5), (8.4, 76.5), (-8.4, 76.5), (-9.3, 80.5)] + arc(0, 86.0, 9.4, 180, 180 - a, 2)
    inn = arc(0, 89.0, 6.2, 180 + 2.8, 360 - 2.8, 12)
    d1 = len(M.f)
    prisme(M, "hausse", DOS, ext + inn, 1.8, 11.6, CIEL, c0=0.5, c1=0.5, bout0=True, dens=1.2, dens_chant=1.0)
    for i in range(d1, len(M.f)):                                             # de profil : une ailette couchée vers l'arrière, pas un bloc
        f = M.f[i]
        M.f[i] = type(f)([[(x, y + (z - 76.5) * (0.58 * (11.6 - y) + 0.17 * (y - 1.8)) / 9.8, z) for x, y, z in f[0]], *f[1:]])
    # bague d'or entre la carcasse et la crosse
    A, B = F.CROSSE[0], F.CROSSE[1]
    bag = [(3.6, 0.55), (3.2, 1.0), (0.2, 1.0), (-0.2, 0.55)]
    loft(M, "bague", [section(*[a_ + (b_ - a_) * (A[1] - z) / (A[1] - B[1]) for a_, b_ in zip(A, B)], g=g, z=z) for z, g in [(3.6, -1.0)] + bag + [(-0.2, -1.0)]], OR, 0.9)


def section(y, zz, av, ar, l, g=0.0, z=None, t=None):
    """anneau de la crosse : superellipse, soie d'acier devant et derrière ; g = agrandie de g"""
    th = np.linspace(0.20, math.pi - 0.20, 9)
    av, ar, l = av + g, ar + g, l + g
    n = Z((1.0, 0.0)) if t is None else t                                     # vers l'arrière, dans le plan (y, z)
    zz = zz if z is None else z
    q = [(1.9, ar + 0.25)] + [(1.9 + (l - 1.9) * math.sin(a) ** 0.66, (ar if math.cos(a) > 0 else av) * math.copysign(abs(math.cos(a)) ** 0.82, math.cos(a))) for a in th] + [(1.9, -av - 0.25)]
    q = q + [(-x, v) for x, v in q[::-1]]
    return [(x, y + n[0] * v, zz + n[1] * v) for x, v in q]


def pontet(M):
    """la sous-garde : un croissant d'acier, mince aux bouts, épais au milieu"""
    P = lisse(F.PONTET, 2)
    T = np.gradient(P, axis=0)
    R = []
    for i, (p, t) in enumerate(zip(P, T)):
        t = norme(t)
        n = Z((t[1], -t[0]))
        c = Z((-15.0, 0.0))
        n = n if (p - c) @ n > 0 else -n
        f = math.sin(math.pi * i / (len(P) - 1)) ** 0.8
        h, l = 1.45 + 1.15 * f, 3.3 + 0.9 * f
        R.append([(x, *(p + n * u)) for x, u in ((l, -0.4 * h), (l, 0.35 * h), (0.55 * l, h), (-0.55 * l, h), (-l, 0.35 * h), (-l, -0.4 * h), (-0.6 * l, -0.85 * h), (0.6 * l, -0.85 * h))])
    M.liss = 1000
    loft(M, "pontet", R, ACIER, 0.8)
    M.liss = -1


def carcasse(M):
    _VIS.clear()
    cadre(M)
    arriere(M)
    pontet(M)


# ------------------------------------------------------------------ LA CROSSE : le manche du karambit, et son anneau
def crosse(M):
    C = F.courbe(F.CROSSE, 2)
    T = np.gradient(C[:, :2], axis=0)
    R = []
    for (y, z, av, ar, l), t in zip(C, T):
        t = norme(t)
        n = Z((-t[1], t[0]))
        n = n if n[0] > 0 else -n
        R.append(section(y, z, av, ar, l, t=n))
    k = len(R[0])
    soie = {0, 9, 10, 11, 20, 21}
    loft(M, "crosse", R, MANCHE, 1.0, mats=[ACIER if j in soie else MANCHE for j in range(k)])
    d1 = len(M.f)
    # l'anneau d'or, traversé par le doigt
    cy, cz = F.ANNEAU_C
    r0, r1, h = F.R_ANNEAU
    p = [(-h, r0 + 1.5), (-h, r1 - 1.7), (-h + 0.6, r1 - 0.6), (-h + 1.8, r1), (h - 1.8, r1), (h - 0.6, r1 - 0.6), (h, r1 - 1.7), (h, r0 + 1.5), (h - 1.5, r0), (-h + 1.5, r0)]
    tour(M, "anneau_k", AXE_X(cy, cz), p, 32, OR, dens=0.95, ferme=True, etages={0: "face", 6: "face"})
    # le collet qui tient l'anneau
    e = norme(Z(F.ANNEAU_C) - C[-3][:2])
    n = Z((-e[1], e[0]))
    n = n if n[0] > 0 else -n
    q0 = C[-4][:2]
    R = []
    for d, g in ((0.0, -0.6), (0.0, 0.7), (0.6, 1.1), (3.6, 1.1), (4.2, 0.7), (4.2, -0.6)):
        o = q0 + e * d
        i = np.interp(np.linalg.norm(o - C[0][:2]), np.linalg.norm(C[:, :2] - C[0][:2], axis=1), np.arange(len(C)))
        av, ar, l = [float(np.interp(i, np.arange(len(C)), C[:, j])) for j in (2, 3, 4)]
        R.append(section(float(o[0]), float(o[1]), av, ar, l, g=g, t=n))
    loft(M, "collet", R, OR, 0.8)


# ------------------------------------------------------------------ LE BARILLET, les cartouches, les planètes, la grue
def barillet(M):
    y0, y1 = F.CY
    R, zc = F.R_BAR, F.CENTRE[2]
    an = [(-19.5, 0.0), (-13.5, 0.62), (-5.0, 1.0), (5.0, 1.0), (13.5, 0.62), (19.5, 0.0)]
    sect = [(60 * q + 30 + a, g) for q in range(6) for a, g in an] + []
    sect = sorted(sect + [(60 * q + a, 0.0) for q in range(6) for a in (-6.0, 6.0)])
    sect = [(a % 360, g) for a, g in sect]
    sect.sort()
    B_ = y0 - 7.6
    st = [(y0, R - 0.8, 0), (y0 - 0.8, R, 0), (y0 - 4.6, R, 0), (y0 - 5.0, R - 0.8, 0), (y0 - 6.0, R - 0.8, 0), (y0 - 6.4, R - 0.15, 0), (B_ - 2.0, R - 0.15, 0.0), (B_ - 3.6, R - 0.15, 0.62), (B_ - 7.0, R - 0.15, 1.0),
          (y1 + 9.5, R - 0.15, 1.0), (y1 + 3.5, R - 0.15, 0.98), (y1 + 0.9, R - 0.15, 0.95), (y1, R - 1.0, 0.95)]
    A = [(math.radians(a), g) for a, g in sect]
    n = len(A)
    ring = lambda y, r, k: [((r - 4.7 * g * k) * math.sin(a), y, zc + (r - 4.7 * g * k) * math.cos(a)) for a, g in A]
    M.volume()
    U = [R * (a - A[0][0]) for a, _ in A] + [R * 2 * math.pi]
    v = 0.0
    for i, (s, t) in enumerate(zip(st, st[1:])):
        a, b = ring(*s), ring(*t)
        l = math.hypot(s[0] - t[0], s[1] - t[1])
        for j in range(n):
            q = (j + 1) % n
            gorge = A[j][1] + A[q][1] > 0.01
            m = OR if i < 3 else ACIER if i < 6 or not gorge else CIEL
            M.face([a[j], a[q], b[q], b[j]], [(U[j], v), (U[j + 1], v), (U[j + 1], v + l), (U[j], v + l)], "barillet", m, 1.25)
        v += l
    ch = [(60 * i) for i in range(6)]
    xz = lambda P: [(p[0], p[2] - zc) for p in P]
    trous = [[(F.R_CERCLE * math.sin(math.radians(c)) + F.R_CHAMBRE * math.sin(math.radians(t)), F.R_CERCLE * math.cos(math.radians(c)) + F.R_CHAMBRE * math.cos(math.radians(t))) for t in np.linspace(0, 360, 13)[:-1]] for c in ch]
    for y, r, nm, mt in ((y0, ring(*st[0]), "bar_ar", CIEL), (y1, ring(*st[-1]), "bar_av", ACIER)):
        B = [xz(r)] + trous
        M.pleine(B, [[(u, y, zc + w) for u, w in b] for b in B], B, nm, mt, 1.0 if y == y0 else 0.75)
    for i, t in enumerate(trous):
        a, b = [(u, y0, zc + w) for u, w in t], [(u, y1, zc + w) for u, w in t]
        M.bande(a, b, [(2.5 * k, 0) for k in range(13)], [(2.5 * k, 48) for k in range(13)], "chambre", SUIE, True, 0.16, i > 0)
    tour(M, "ejecteur", AXE_Y(0, zc), [(y0 - 1.0, 0), (y0 - 1.0, 7.0), (y0 + 0.8, 6.7), (y0 + 1.5, 4.6), (y0 + 2.4, 3.2), (y0 + 2.7, 0)], 16, OR, plat=(2, 3, 4), caches=(0, 1), dens=1.0)
    tour(M, "tige", AXE_Y(0, zc), [(y1 + 2.0, 0), (y1 + 2.0, 2.2), (-48.0, 2.2), (-48.0, 0)], 10, ACIER, dens=0.3, caches=(0, 2))


def chambre(i):
    a = math.radians(60 * i)
    return F.R_CERCLE * math.sin(a), F.CENTRE[2] + F.R_CERCLE * math.cos(a)


def cartouche(M, i):
    y = F.CY[0]
    p = [(-37.5, 0), (-35.0, 2.5), (-30.1, 4.05), (-30.0, 4.35), (y + 0.02, 4.35), (y + 0.06, 5.15), (y + 1.1, 5.0), (y + 1.25, 4.6), (y + 1.25, 0)]
    m = [PLOMB, PLOMB, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON]
    tour(M, "cartouche", AXE_Y(*chambre(i)), p, 10, m, plat=(6, 7), copie=i > 0, dens=0.55)


def planete_culot(M, i):
    """la planète coiffe le culot de la cartouche i"""
    y, r, yb = F.CY[0], F.R_CALOTTE, F.Y_CALOTTE
    p = [(y + 0.06, 0), (y + 0.06, r), (y + 0.9, r), (y + 2.1, 0.90 * r), (y + 3.2, 0.70 * r), (y + 4.0, 0.40 * r), (yb, 0)]
    tour(M, "planete_%d" % (i + 1), AXE_Y(*chambre(i)), p, 14, PLANETE, plat=(2, 3, 4, 5), caches=(0,), dens=1.9)


def grue(M):
    ym = -45.85
    bras = lisse([(2.7, 44.0, 2.0, 2.9), (4.6, 42.0, 2.0, 2.9), (8.4, 34.5, 2.0, 2.8), (10.2, 25.0, 2.0, 2.9), (9.9, 18.0, 2.0, 3.0), (9.0, 14.0, 2.0, 2.8)], 2)
    T = np.gradient(bras[:, :2], axis=0)
    R = []
    for (x, z, a, b), t in zip(bras, T):
        n = norme((t[1], -t[0]))
        R.append([(x + n[0] * b * c, ym + a * s_, z + n[1] * b * c) for c, s_ in ((1, -0.55), (1, 0.55), (0.6, 1), (-0.6, 1), (-1, 0.55), (-1, -0.55), (-0.6, -1), (0.6, -1))])
    loft(M, "grue", R, ACIER, 0.6)
    tour(M, "grue_t", AXE_Y(0, F.CENTRE[2]), [(-43.6, 2.7), (-43.6, 4.6), (-47.7, 4.6), (-48.1, 4.2), (-48.1, 2.7)], 14, OR, dens=0.5, ferme=True, caches=(4,))
    tour(M, "grue_p", AXE_Y(F.AXE_GRUE[0], F.AXE_GRUE[2]), [(-43.6, 0), (-43.6, 3.1), (-48.0, 3.1), (-48.0, 0)], 12, ACIER, dens=0.5, plat=(0, 2))


# ------------------------------------------------------------------ CHIEN et DÉTENTE
def chien(M):
    cy, cz = F.AXE_CHIEN[1:]
    # le corps, dans la fente
    bas = arc(cy, cz, 6.4, 150, 395, 12)
    C = bas + [(26.4, 52.0), (26.2, 60.0), (19.4, 62.0), (14.6, 61.0), (13.4, 59.6), (13.4, 56.0), (15.4, 51.5)]
    prisme(M, "corps_c", FLANC, C, -2.6, 2.6, ACIER, c0=0.5, c1=0.5, bout0=True, dens=0.9, dens_chant=0.6)
    # la corne : une griffe de karambit
    K = F.courbe(F.CHIEN, 3)
    T = np.gradient(K[:, :2], axis=0)
    R = []
    for (y, z, l, h), t in zip(K, T):
        t = norme(t)
        n = Z((-t[1], t[0]))                                                  # vers le haut et l'avant : le dos de la griffe
        R.append([(x * l, *(Z((y, z)) + n * u * h)) for x, u in [(math.copysign(abs(math.cos(a)) ** 0.9, math.cos(a)), math.sin(a) * (1.0 if math.sin(a) > 0 else 0.96)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]]])
    loft(M, "corne", R, ACIER, 1.3)


def detente(M):
    D = F.DETENTE
    P = lisse([D[i] for i in (2, 3, 4, 5, 6)], 2)
    Q = lisse([D[i] for i in (8, 9, 10, 11, 12)], 2)
    C = [D[0], D[1]] + [tuple(p) for p in P] + [D[7]] + [tuple(p) for p in Q]
    prisme(M, "detente", FLANC, C, -2.5, 2.5, OR, c0=0.7, c1=0.7, bout0=True, dens=0.8)


# ------------------------------------------------------------------ LE GYROSCOPE et les GALAXIES
def planete(M):
    r = F.R_PLANETE
    a = np.linspace(-90, 90, 13)
    p = [(r * math.sin(math.radians(t)), r * math.cos(math.radians(t)) if abs(t) < 89 else 0) for t in a]
    tour(M, "planete", autour(F.GYRO, F.N_1, (1, 0, 0)), p, 24, PLANETE, dens=1.2)


def anneau_1(M):
    r0, r1, h = F.ANNEAU_1
    G = autour(F.GYRO, F.N_1, F.AXE_1)
    tour(M, "anneau_1", G, [(-h, r0), (-h, r1), (h, r1), (h, r0)], 40, OR, dens=1.6, ferme=True, etages={0: "face", 2: "face"})


def anneau_2(M):
    r0, r1, h = F.ANNEAU_2
    G = autour(F.GYRO, F.N_2, F.AXE_2)
    c = 0.6
    tour(M, "anneau_2", G, [(-h, r0 + 0.35), (-h, r1 - c), (-h + c, r1), (h - c, r1), (h, r1 - c), (h, r0 + 0.35), (h - 0.35, r0), (-h + 0.35, r0)], 40, OR, dens=1.3, ferme=True, etages={0: "face", 4: "face"})
    for s in (1, -1):                                                         # deux perles sur l'axe de bascule
        o = Z(F.GYRO) + F.AXE_2 * ((F.ANNEAU_2[0] + F.ANNEAU_2[1]) / 2) * s
        q = 1.85
        tour(M, "perle", autour(o, F.N_2, F.AXE_2), [(q * math.sin(math.radians(t)), q * math.cos(math.radians(t)) if abs(t) < 89 else 0) for t in (-90, -50, -15, 15, 50, 90)], 10, OR, dens=1.2, copie=s < 0)


def galaxie(M, cote):
    G = autour(MED_C, F.N_MED)
    r = F.R_MED
    p = [(-3.6, 0), (-3.6, r), (0.05, r), (0.30, r - 0.7), (0.62, 0.68 * r), (0.86, 0.38 * r), (0.98, 0.14 * r), (1.0, 0)]
    tour(M, "disque", G, p, 32, GALAXIE, dens=2.0, plat=(2, 3, 4, 5, 6), caches=(0, 1))
    if cote == "D":
        M.miroir()
        M.f = M.f[len(M.f) // 2:]


def construire():
    Ma.remise_a_zero()
    M = {n: Maille(n) for n in PIECES}
    carcasse(M["Corps_Carcasse"])
    canon(M["Corps_Canon"])
    croissant(M["Corps_Croissant"])
    crosse(M["Corps_Crosse"])
    barillet(M["Barillet"])
    for i in range(6):
        cartouche(M[CARTOUCHES[i]], i)
        planete_culot(M[PLANETES[i]], i)
    grue(M["Grue"])
    chien(M["Chien"])
    detente(M["Detente"])
    planete(M["Planete"])
    anneau_1(M["Anneau_1"])
    anneau_2(M["Anneau_2"])
    galaxie(M["Galaxie_G"], "G")
    galaxie(M["Galaxie_D"], "D")
    return M


# ------------------------------------------------------------------ MATIÈRES DE BLENDER
def srgb(c):
    return tuple(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)


def matiere(nom="Andromeda_Sheriff_PBR", dossier=ICI, prefixe=ID, secours=(ICI, ID)):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc_):
        t = n.new("ShaderNodeTexImage")
        f = os.path.join(dossier, "%s_%s.png" % (prefixe, suf))
        if not os.path.exists(f):                            # une couleur ne livre que ses cartes qui changent
            f = os.path.join(secours[0], "%s_%s.png" % (secours[1], suf))
        if os.path.exists(f):
            t.image = bpy.data.images.load(f, check_existing=True)
            t.image.reload()
            t.image.colorspace_settings.name = "Non-Color" if nc_ else "sRGB"
        return t.outputs[0]
    l.new(tex("Couleur", False), b.inputs["Base Color"])
    l.new(tex("Metal", True), b.inputs["Metallic"])
    l.new(tex("Rugosite", True), b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True), nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    # la lumière des étoiles : carte émissive en couleurs x force (propriété « lueur » de l'objet)
    t = n.new("ShaderNodeAttribute")
    t.attribute_type, t.attribute_name = "OBJECT", "lueur"
    l.new(tex("Emissif", False), b.inputs["Emission Color"])
    l.new(t.outputs["Fac"], b.inputs["Emission Strength"])
    return m


UNIES = {CIEL: ((34, 38, 66), 0.0, 0.5), GALAXIE: ((58, 92, 190), 0, 0.4), OR: ((212, 162, 74), 1, 0.34), ACIER: ((166, 171, 180), 1, 0.40), POLI: ((224, 227, 232), 1, 0.33), PLANETE: ((226, 150, 130), 0, 0.5),
         SUIE: ((26, 26, 34), 0, 0.8), LAITON: ((206, 158, 74), 1, 0.38), PLOMB: ((150, 120, 96), 0.8, 0.45), MANCHE: ((26, 30, 60), 0, 0.5)}


def mat_unie(k):
    nom = "Uni_%d" % k
    m = bpy.data.materials.get(nom)
    if m:
        return m
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c, me, r = UNIES[k]
    b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = (*srgb(c), 1), me, r
    return m


def repere_cube(nom, p):
    h = 0.0015
    v = [(p[0] / 1000 + a * h, p[1] / 1000 + b * h, p[2] / 1000 + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    me = bpy.data.meshes.new("Marqueur_" + nom)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.uv_layers.new(name="UVMap")
    return me


GEO, PLACE, DENS = {}, {}, [0]


def geometrie(atlas=True):
    """atlas=False : pas de rangement (aperçu des volumes). Gardée dans _cache/ tant que les scripts ne changent pas."""
    t0 = time.time()
    h = hashlib.md5()
    for f in ("formes_andromeda.py", "maille_andromeda.py"):
        h.update(open(os.path.join(ICI, f), "rb").read())
    src = open(os.path.join(ICI, "build_andromeda_sheriff.py"), encoding="utf-8").read()
    h.update(src[:src.index("# ------------------------------------------------------------------ MATIÈRES DE BLENDER")].encode())
    f = os.path.join(CACHE, "geometrie.pkl")
    if os.path.exists(f):
        d = pickle.load(open(f, "rb"))
        if d[0] == h.hexdigest() and (d[1] or not atlas):
            GEO.update(d[2]); PLACE.update(d[3]); DENS[0] = d[4]
            print("  géométrie relue", flush=True)
            return GEO
    M = construire()
    PLACE.clear()
    pl, DENS[0] = Ma.ranger(PL.d) if atlas else ({n: (0, 0, 1, False, d[0], d[1]) for n, d in PL.d.items()}, 1)
    PLACE.update(pl)
    for n in PIECES:
        GEO[n] = Ma.souder(M[n], PLACE)
    os.makedirs(CACHE, exist_ok=True)
    pickle.dump((h.hexdigest(), atlas, dict(GEO), dict(PLACE), DENS[0]), open(f, "wb"))
    print("  géométrie : %.1f s" % (time.time() - t0), flush=True)
    return GEO


def objets(collection, unies=False, noms=None):
    """pose les pièces (en mètres) et les repères dans la collection ; unies = couleurs plates par matière"""
    mat = None if unies else matiere()
    objs = {}
    for n in noms or PIECES:
        g = GEO[n]
        me = Ma.maillage(n, g, mat_unie(0) if unies else mat)
        if unies:
            me.materials.clear()
            for k in range(10):
                me.materials.append(mat_unie(k))
            me.polygons.foreach_set("material_index", g["mat"].astype(np.int32))
        o = bpy.data.objects.new(n, me)
        collection.objects.link(o)
        o["lueur"] = 1.0
        objs[n] = o
    for nom, p in REPERES.items():
        o = bpy.data.objects.new("Marqueur_" + nom, repere_cube(nom, p))
        collection.objects.link(o)
        o.hide_render, o.display_type = True, "WIRE"
        objs[o.name] = o
    return objs


def monter_en_direct(collection, pause=0.15):
    """Pour le pilote, dans le Blender ouvert : pose les pièces une à une dans SA collection (ou son nom), sans rien effacer d'autre."""
    if isinstance(collection, str):
        c = bpy.data.collections.get(collection) or bpy.data.collections.new(collection)
        if c.name not in bpy.context.scene.collection.children:
            bpy.context.scene.collection.children.link(c)
        collection = c
    if not GEO:
        geometrie()
    ordre = ["Corps_Carcasse", "Galaxie_G", "Galaxie_D", "Corps_Crosse", "Detente", "Chien", "Grue", "Barillet"] + CARTOUCHES + PLANETES + ["Corps_Canon", "Corps_Croissant"] + GYRO
    out = {}
    for n in ordre:
        o = bpy.data.objects.new(n, Ma.maillage(n, GEO[n], matiere()))
        collection.objects.link(o)
        o["lueur"] = 1.0
        out[n] = o
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
        except Exception:
            pass
        time.sleep(pause)
    return out


# ------------------------------------------------------------------ POSES : les mêmes axes que fiche.json
def pivot(p, axe, deg):
    p = Vector([float(v) for v in p]) / 1000
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector([float(v) for v in axe])) @ Matrix.Translation(-p)


def matrices(chien=0.0, detente=0.0, barillet=0.0, ouverture=0.0, anneau1=0.0, anneau2=0.0, planete=0.0, galaxie=0.0):
    """degrés. chien : 24 = armé. ouverture : 80 = barillet sorti à gauche. anneau1, anneau2 : bascule ; planete, galaxie : tours sur elles-mêmes."""
    T = {}
    g = pivot(F.AXE_GRUE, (0, 1, 0), ouverture)
    b = g @ pivot(F.CENTRE, (0, 1, 0), -barillet)
    for n in PIECES:
        T[n] = b if n.startswith("Barillet") else g if n == "Grue" else Matrix.Identity(4)
    T["Chien"] = pivot(F.AXE_CHIEN, (1, 0, 0), -chien)
    T["Detente"] = pivot(F.AXE_DETENTE, (1, 0, 0), detente)
    T["Anneau_1"] = pivot(F.GYRO, F.AXE_1, anneau1)
    T["Anneau_2"] = pivot(F.GYRO, F.AXE_2, anneau2)
    T["Planete"] = pivot(F.GYRO, F.N_1, planete)
    for s, n in ((1, "Galaxie_G"), (-1, "Galaxie_D")):
        T[n] = pivot((s * MED_C[0], MED_C[1], MED_C[2]), (s * F.N_MED[0], F.N_MED[1], F.N_MED[2]), s * galaxie)
    return T


def poser(objs, **k):
    for n, m in matrices(**k).items():
        if n in objs:
            objs[n].matrix_world = m


# ------------------------------------------------------------------ EXPORT
def exporter(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs["Corps_Carcasse"]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    print("EXPORT :", FBX, os.path.getsize(FBX), "octets", flush=True)


def enregistrer():
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, "Andromeda_Sheriff.blend"), compress=True, relative_remap=True)


if __name__ == "__main__" and "direct" in sys.argv:                 # essai de monter_en_direct, en arrière-plan : un objet étranger doit rester là
    bpy.ops.wm.read_factory_settings(use_empty=True)
    temoin = bpy.data.objects.new("Temoin", bpy.data.meshes.new("Temoin"))
    bpy.context.scene.collection.objects.link(temoin)
    X = monter_en_direct("ANDROMEDA", 0.0)
    print("DIRECT : %d pièces dans la collection, témoin %s, matériaux %s" % (len(bpy.data.collections["ANDROMEDA"].objects), "intact" if "Temoin" in bpy.data.objects else "EFFACÉ", sorted({m.name for o in X.values() for m in o.data.materials})), flush=True)
    sys.argv = sys.argv[:1] + ["--", "compte"]
if __name__ == "__main__":
    ETAPES = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else set()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    Ma.ESSAI = ETAPES == {"compte"}
    geometrie(ETAPES != {"compte"})
    if "compte" in ETAPES:                                           # essai rapide : géométrie et maillages seulement
        import verifier_andromeda_sheriff as Ve
        print("\n".join(Ve.maillages(sys.modules["__main__"])[0]), flush=True)
    tri = {n: len(GEO[n]["faces"]) for n in PIECES}
    print("\n".join("   %-22s %5d" % (n, t) for n, t in tri.items()), "\n   TOTAL", sum(tri.values()), flush=True)
    col = bpy.context.scene.collection
    if not ETAPES or ETAPES & {"cuire"}:
        import cuire_andromeda_sheriff as Cu
        Cu.cuire(sys.modules["__main__"])
        bpy.ops.wm.read_factory_settings(use_empty=True)
        col = bpy.context.scene.collection
    if not ETAPES or ETAPES & {"peindre"}:
        import peindre_andromeda_sheriff as Pe
        Pe.peindre()
    if not ETAPES or ETAPES & {"modele", "fiche"}:
        O = objets(col)
        import verifier_andromeda_sheriff as Ve
        if not ETAPES or "modele" in ETAPES:
            exporter(O)
        Ve.tout(sys.modules["__main__"], O)
        if not ETAPES or "modele" in ETAPES:
            enregistrer()
    if ETAPES == {"blend"}:
        objets(col)
        enregistrer()
