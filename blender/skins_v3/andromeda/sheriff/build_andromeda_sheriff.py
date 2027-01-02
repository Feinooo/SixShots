# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA v3 (MYTHIC ; id « Andromeda ») : LE MODÈLE. Le karambit devenu revolver : canon, barillet, griffe et anneau coupés dans la galaxie, le reste en polymère noir quadrillé.
Commande : docs/skins_v3/DIRECTION_ARTISTIQUE.md §1 ; contrat : docs/bundles/CONTRAT_SHERIFFS.md.

Lancer (toujours par lancer_blender.sh) :
  bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh C:/.../build_andromeda_sheriff.py [-- etapes...]
  étapes : modele (pièces, FBX, fiche.json, triangles.txt, .blend) ; fiche ; blend ; direct (essai de monter_en_direct).
  La géométrie, l'atlas et la cuisson se font sans Blender : sans_blender/essai.py atlas, chocs.py, cuire_np.py ; puis peindre_andromeda_sheriff.py.
Blender ouvert : import build_andromeda_sheriff as b ; b.monter_en_direct("ANDROMEDA", 0.15)

Construction en millimètres, objets en mètres. +X = flanc gauche, -Y = avant, +Z = haut. Chaque pièce est faite de volumes fermés.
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
from build_sections import section
from maille_andromeda import (Maille, Repere, FLANC, DOS, DESSUS, PL, prisme, tour, loft, loft_sym, coussin, lisse, decaler, arrondir, arc, trianguler, norme, cache, nc,
                              NOIR, GALAXIE, ARGENT, ACIER, FIL, ROUGE, SUIE, LAITON, PLOMB, LISSE)
Z = np.array
ID = "Andromeda"
FBX = os.path.join(ICI, "Sheriff_Andromeda.fbx")
CACHE = os.path.join(ICI, "_cache")

FIXES = ["Corps_Carcasse", "Corps_Canon", "Corps_Crosse", "Corps_Anneau"]
CARTOUCHES = ["Barillet_Cartouche_%d" % i for i in range(1, 7)]
PIECES = FIXES + ["Griffe", "Barillet"] + CARTOUCHES + ["Grue", "Chien", "Detente"]
AXE_Y = lambda x, z: Repere((x, 0, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))            # tour autour d'un axe parallèle à Y ; h = y
AXE_X = lambda y, z: Repere((0, y, z), (0, 1, 0), (0, 0, 1), (1, 0, 0))            # axe parallèle à X ; h = x
REPERES = {"Prise": F.PRISE, "Haut": F.HAUT, "Bout": F.BOUT, "Centre": F.CENTRE, "Visee": F.VISEE, "AxeChien": F.AXE_CHIEN, "AxeDetente": F.AXE_DETENTE, "AxeGrue": F.AXE_GRUE,
           "AxeGriffe": F.AXE_GRIFFE, "AxeAnneau": (0.0, *F.ANNEAU_C)}


def autour(p, n, vers=(0, 0, 1)):
    """repère posé en p, normale n, V le plus près possible de « vers »"""
    n = norme(n)
    v = Z(vers, float)
    v = norme(v - n * (v @ n))
    return Repere(p, np.cross(v, n), v, n)


# ------------------------------------------------------------------ LE CANON : une lame laquée autour d'un vrai tube ; la bouche d'acier ; le guidon
def canon(M):
    R = []
    for y, e in ((-184.0, 1.0), (-182.0, 0.955), (-178.0, 0.86), (-172.0, 0.70), (-164.0, 0.48), (-155.0, 0.25), (-145.0, 0.07)):      # l'avant suit la coupe ; les rangs se redressent peu à peu
        S = section(y - 26 * e)
        zt, zb = S[0][1], S[-1][1]
        q = []
        for x, z in S:
            for _ in range(3):
                yy = y + (F.coupe(z) + 184.0) * e
                zz = F.dessus(yy) - (zt - z) * (F.dessus(yy) - F.dessous(yy)) / (zt - zb)
            f = float(np.interp(yy, [-234, -215, -195], [0.50, 0.80, 1.0]))                     # la pointe s'amincit
            if zz < 69.2 and yy < -190:
                f = max(f, min(1.0, math.sqrt(max(0.0, 8.35 ** 2 - (zz - 60.0) ** 2)) / max(x, 0.1) + 0.05))      # jamais plus étroite que le tube qu'elle habille
            q.append((x * min(f, 1.0), yy, zz))
        R.append(q)
    for y in (-136.0, -124.0, -112.0, -100.0, -88.0, -78.0, -70.0, -62.0, -55.0):
        R.append([(x, y, z) for x, z in section(y)])
    for y in (-54.0, -45.0, -34.0, -23.0, -12.0, -1.0, 7.0, 13.0):
        R.append([(x, y, z) for x, z in section(y, True)])
    k = len(R[0])
    R = [q[::-1] + [(-x, y, z) for x, y, z in q] for q in R]                  # du dessous, par la gauche, au dessus, puis la droite : la couture du dessin est sous le canon
    mats = [FIL] + [GALAXIE] * (k - 1) + [GALAXIE] * (k - 2) + [FIL, FIL]
    mats = [[m] * 15 + [GALAXIE] * 40 for m in mats]
    M.volume()
    V = Z(R, float)
    lu = np.linalg.norm(np.roll(V, -1, 1) - V, axis=2).max(0)
    U = np.concatenate([[0], np.cumsum(lu)])
    n = len(R)
    for i in range(n - 1):
        for j in range(2 * k):
            q = (j + 1) % (2 * k)
            P = [V[i, j], V[i, q], V[i + 1, q], V[i + 1, j]]
            M.face([tuple(p) for p in P], [(U[j], P[0][1]), (U[j + 1], P[1][1]), (U[j + 1], P[2][1]), (U[j], P[3][1])], "lame", mats[j][i], 1.45)
    for j in range(k - 1):                                                    # la coupe avant : le fil d'acier remonte jusqu'à la pointe
        a, b = 2 * k - 1 - j, 2 * k - 2 - j
        P = [V[0, j], V[0, j + 1], V[0, b], V[0, a]]
        s = [float(np.linalg.norm(V[0, :j + 1][-1] - V[0, 0])), float(np.linalg.norm(V[0, j + 1] - V[0, 0]))]
        M.face([tuple(p) for p in P], [(P[0][0], s[0]), (P[1][0], s[1]), (P[2][0], s[1]), (P[3][0], s[0])], "coupe", FIL, 0.8)
    P = [tuple(p) for p in V[-1]]
    M.pleine([[(p[0], p[2]) for p in P]], [P], [cache(len(P))], nc(SUIE), SUIE, 0.2)      # on l'aperçoit au fond de la fente du chien : sombre
    # le vrai tube d'acier, sa couronne, l'âme
    p = [(-176.0, 0), (-176.0, 8.3), (-224.4, 8.3), (-224.7, 7.8), (-225.7, 7.8), (-226.0, 9.3), (-226.8, 9.8), (-232.4, 9.8), (-234.2, 9.1), (-235.5, 7.4), (F.Y_BOUCHE, 5.7), (F.Y_BOUCHE + 0.9, F.R_AME), (-205.0, F.R_AME), (-205.0, 0)]
    m = [ACIER] * 11 + [SUIE, SUIE]
    n = len(p) - 1
    tour(M, "tube", AXE_Y(0, F.ZB), p, 26, m, angle0=-math.pi / 2, dens=1.0, caches=(0, n - 2, n - 1), etages={n - 4: "bouche", n - 5: "bouche"})
    prisme(M, "guidon", FLANC, F.GUIDON, -1.6, 1.6, LISSE, c0=0.45, c1=0.45, bout0=True, dens=1.1, dens_chant=1.2)


# ------------------------------------------------------------------ LA GRIFFE : la lame du karambit, la même, en plus petit
def griffe(M):
    N = F.Kn.S_NOTCH
    S = np.concatenate([[F.S_TALON, 0.012, N * 0.55, N - 0.006, N + 0.004, N + 0.016], np.linspace(N + 0.045, 0.60, 12), np.linspace(0.655, 0.965, 8), [0.985, 0.9975]])
    I, O, q, x = F.griffe(S)
    s = F.longueur((I + O) / 2)
    w = q[:, -1]
    n = len(S)
    K = q.shape[1]

    def pt(i, j, c):
        p = I[i] + (O[i] - I[i]) * (q[i, j] / w[i])
        return (c * x[i, j], float(p[0]), float(p[1]))
    M.volume()
    for c, cp in ((1, False), (-1, True)):
        for i in range(n - 1):
            for j in range(K - 1):
                mat = FIL if j == 0 and S[i] > N - 0.001 else GALAXIE
                uv = [(s[i], q[i, j]), (s[i], q[i, j + 1]), (s[i + 1], q[i + 1, j + 1]), (s[i + 1], q[i + 1, j])]
                M.face([pt(i, j, c), pt(i, j + 1, c), pt(i + 1, j + 1, c), pt(i + 1, j, c)], uv, "griffe", mat, 1.6, cp)
    for i in range(n - 1):
        a, b = x[i, 0], x[i + 1, 0]
        M.face([pt(i, 0, 1), pt(i, 0, -1), pt(i + 1, 0, -1), pt(i + 1, 0, 1)], [(s[i], a), (s[i], -a), (s[i + 1], -b), (s[i + 1], b)], "griffe_f", FIL if S[i] > N - 0.001 else GALAXIE, 0.5)
        a, b = x[i, -1], x[i + 1, -1]
        M.face([pt(i, K - 1, 1), pt(i, K - 1, -1), pt(i + 1, K - 1, -1), pt(i + 1, K - 1, 1)], [(s[i], a), (s[i], -a), (s[i + 1], -b), (s[i + 1], b)], "griffe_d", GALAXIE, 0.9)
    for i, mt in ((0, GALAXIE), (n - 1, FIL)):
        P = [pt(i, j, 1) for j in range(K)] + [pt(i, j, -1) for j in range(K)][::-1]
        Q = [(q[i, j], x[i, j]) for j in range(K)] + [(q[i, j], -x[i, j]) for j in range(K)][::-1]
        M.pleine([[(a * 50, b * 50) for a, b in Q] if i else Q], [P], [cache(len(P))], nc(mt), mt, 0.2)


# ------------------------------------------------------------------ LA CARCASSE
_VIS = set()


def vis(M, G, r, nom=None):
    """tête de vis d'argent, plate, à l'empreinte en étoile (peinte, en creux) ; toutes relisent le même dessin"""
    nom = nom or "vis"
    cp = nom in _VIS
    _VIS.add(nom)
    tour(M, nom, G, [(-1.8, 0), (-1.8, r), (0.45, r), (0.85, r * 0.86), (0.85, 0)], 14, ARGENT, dens=1.5, plat=(2, 3), caches=(0, 1), copie=cp)


def point(M, G, r, nom="point"):
    cp = nom in _VIS
    _VIS.add(nom)
    tour(M, nom, G, [(-1.5, 0), (-1.5, r), (0.25, r), (0.55, 0.72 * r), (0.65, 0)], 12, ROUGE, dens=1.3, plat=(2, 3), caches=(0, 1), copie=cp)


def cadre(M):
    """le bas et l'avant de la carcasse ; la lame du canon ferme le haut, le dos ferme l'arrière"""
    X = F.X_CADRE
    C = [(-54.6, 73.2), (-54.6, 2.4), (-51.0, -0.8), (-44.0, 3.4), (-17.5, 6.4), (-17.5, 17.5), (4.5, 17.5), (4.5, 6.4), (15.0, 3.0), (15.0, 23.4), (-43.0, 23.4), (-43.0, 10.2), (-48.6, 10.2), (-48.6, 73.2)]
    C = arrondir(C, [2.6, 2.4, 2.4, 6.0, 0, 0, 0, 0, 0, 0, 0, 0.8, 0.8, 1.6], 3)
    prisme(M, "cadre", FLANC, C, -X, X, NOIR, c0=1.2, c1=1.2, seg=2, bout0=0.6, dens=1.0, dens_chant=0.45)
    prisme(M, "bouchon", FLANC, [(-50, 8.6), (-50, 24.4), (-42.0, 24.4), (-42.0, 8.6)], -10.2, 4.2, NOIR, dens=0.3, dens_chant=0.3)
    d0 = len(M.f)
    P = arrondir([(-20.0, 7.6), (8.0, 7.6), (11.0, 20.4), (-23.0, 20.4)], [3.0, 3.0, 3.0, 3.0], 3)
    prisme(M, "platine", FLANC, P, 3.1, F.X_FLASQUE, LISSE, c1=0.7, seg=2, dens=1.1, dens_chant=0.4)
    vis(M, Repere((F.X_FLASQUE - 0.1, F.AXE_DETENTE[1], 13.8), (0, 1, 0), (0, 0, 1)), 2.7)
    M.miroir(d0)


def contour_garde():
    cy, cz = F.AXE_GRIFFE[1:]
    C = [tuple(p) for p in F.GARDE] + arc(cy, cz, F.R_LANGUETTE, 106, 306, 12) + [tuple(p) for p in F.GARDE_BAS]
    return arrondir(C, [0, 1.6, 3.0, 6.0, 8.0, 0.9, 1.0, 6.0, 4.0, 3.0] + [0] * 13 + [3.0, 3.0, 3.0, 3.0, 0], 2)


def garde(M):
    """les deux joues : elles tiennent le canon, la griffe tourne entre elles ; la languette ronde et son point rouge sont l'axe"""
    a, b = F.X_GARDE
    cy, cz = F.AXE_GRIFFE[1:]
    C = contour_garde()
    d0 = len(M.f)
    prisme(M, "garde", FLANC, C, a, b, NOIR, c0=0.35, c1=1.1, seg=2, dens=1.15, dens_chant=0.7)
    point(M, Repere((b - 0.05, cy, cz), (0, 1, 0), (0, 0, 1)), F.R_POINT)
    prisme(M, "triangle", FLANC, arrondir([F.TRIANGLE[0], F.TRIANGLE[1], F.TRIANGLE[2]], [3.0, 2.2, 3.0], 3), b - 1.0, b + 0.75, LISSE, c1=0.5, dens=1.5, dens_chant=0.5)
    M.miroir(d0)
    prisme(M, "voile", FLANC, [(-57.4, 49.5), (-57.4, 1.0), (-50.0, 1.0), (-50.0, 49.5)], -9.4, 9.4, NOIR, c0=0.0, c1=0.0, dens=0.35, dens_chant=0.35)


def arriere(M):
    """le dos : un galet, étroit derrière le barillet (on voit les culots), fendu pour le chien ; il se fond dans la crosse"""
    ZS = [d[0] for d in F.DOS_]
    i0 = ZS.index(34.0)
    ZS = ZS[:i0] + [33.99, 34.0] + [38.0] + ZS[i0 + 1:]
    R = []
    for z in ZS:
        g = F.demi_dos(*[float(v) for v in F.dos(z)], z >= 34.0)
        R.append([(0.0, F.Y_AR, z)] + [(x, y, z) for x, y in g] + [(-x, y, z) for x, y in g[::-1]])
    k = len(R[0])
    m = [NOIR] * k
    q = (k - 1) // 2
    nb = ZS.index(34.0)
    m[q - 1] = m[q] = m[q + 1] = [NOIR] * (nb - 1) + [SUIE] * (len(R) - nb)
    loft_sym(M, "arriere", R, NOIR, 1.35, mats=m, dens_mil=0.4, bouts=(False, True), plans=[(p[0], p[1]) for p in R[-1]])
    d0 = len(M.f)
    yc, zc = F.AXE_CHIEN[1:]
    D = F.dos(zc)
    P = Z(F.demi_dos(*[float(v) for v in D], True))
    x = float(np.interp(yc, P[:8, 1], P[:8, 0]))
    vis(M, autour((x - 0.05, yc, zc), (1.0, 0.02, 0.0)), 3.4, "vis_c")
    M.miroir(d0)
    # la hausse : un berceau, deux pointes de griffe qui encadrent le guidon ; dessous, le point rouge
    a = math.degrees(math.asin((88.6 - 86.2) / 9.6))
    ext = arc(0, 86.2, 9.6, a, -18, 3) + [(9.6, 79.0), (9.2, 76.0), (-9.2, 76.0), (-9.6, 79.0)] + arc(0, 86.2, 9.6, 198, 180 - a, 3)
    inn = arc(0, 88.9, 6.3, 180 + 2.8, 360 - 2.8, 12)
    d1 = len(M.f)
    prisme(M, "hausse", DOS, ext + inn, 3.0, 12.8, NOIR, c0=0.5, c1=0.5, bout0=True, dens=1.2, dens_chant=1.0)
    for i in range(d1, len(M.f)):                                             # de profil, elle monte vers l'arrière
        f = M.f[i]
        M.f[i] = type(f)([[(a_, y + max(0.0, z - 78.5) * 0.60 * (12.8 - y) / 9.8 + max(0.0, z - 80.5) * 0.10, z) for a_, y, z in f[0]], *f[1:]])


def pontet(M):
    D, I = F.courbe(F.PONTET_D[3:], 3), F.courbe(F.PONTET_I, 3)
    C = arrondir([tuple(p) for p in F.PONTET_D[:3]] + [tuple(p) for p in D] + [tuple(p) for p in I], [0, 4, 5, 1.0] + [0] * (len(D) - 1 + len(I)), 2)
    prisme(M, "pontet", FLANC, C, -3.9, 3.9, NOIR, c0=1.0, c1=1.0, seg=2, bout0=0.6, dens=0.8, dens_chant=0.7)


def carcasse(M):
    _VIS.clear()
    cadre(M)
    garde(M)
    arriere(M)
    pontet(M)


# ------------------------------------------------------------------ LA CROSSE : le manche du karambit ; et son anneau
def epais(P, d):
    uv = F.uv_manche(P[:, 0], P[:, 1])
    k = F.Kn.dos_de(uv)
    H = np.full(len(P), F.X_MANCHE)
    for c, r in F.Kn.DOIGTS:                                                  # les prises se creusent, en cuvettes
        q = np.linalg.norm(uv - c, axis=1) / r
        H -= 3.0 * np.clip(1 - q * q, 0, 1)
    R = 3.0 + 3.2 * k
    m = mur_manche(P)
    t = np.clip(d / R, 0, 1)
    return np.where(d <= 0, m, m + (np.maximum(H, m + 0.3) - m) * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)))


def mur_manche(P):
    uv = F.uv_manche(P[:, 0], P[:, 1])
    k = F.Kn.dos_de(uv)
    H = np.full(len(P), 8.8 - 2.2 * k)
    for c, r in F.Kn.DOIGTS:
        q = np.linalg.norm(uv - c, axis=1) / r
        H -= 1.9 * np.clip(1 - q * q, 0, 1) * (1 - k)
    return H


def crosse(M):
    coussin(M, "crosse", FLANC, F.contour_manche(), mur_manche, epais, (0.55, 1.5, 3.0, 5.0), 6.0, NOIR, dens=1.15, dens_chant=0.85)
    d0 = len(M.f)
    for y, z in F.VIS_M:
        vis(M, Repere((F.X_MANCHE - 0.45, y, z), (0, 1, 0), (0, 0, 1)), 2.6, "vis_m")
    M.miroir(d0)


def anneau(M):
    e = F.E_ANNEAU
    C = [Z(p, float) for p in F.anneau_bord()]                                 # les grands côtés de l'ergot coupés court : sinon une facette enjambe l'épaule et raye le plat
    C = [tuple(a + (b - a) * i / n) for a, b in zip(C, C[1:] + C[:1]) for n in [max(1, int(math.ceil(np.linalg.norm(b - a) / 2.6)))] for i in range(n)]
    coussin(M, "anneau", FLANC, C, lambda P: np.full(len(P), e - 1.15), lambda P, d: np.where(d < 0.3, e - 1.15, e), (0.75,), 9.0, GALAXIE, dens=1.45, dens_chant=0.8, trous=[F.trou(44)], dens_trou=0.8)


# ------------------------------------------------------------------ LE BARILLET, les cartouches, la grue
def barillet(M):
    y0, y1 = F.CY
    R, zc = F.R_BAR, F.CENTRE[2]
    an = [(-17.0, 0.0), (-14.0, 0.50), (-6.0, 1.0), (6.0, 1.0), (14.0, 0.50), (17.0, 0.0)]      # cannelures nettes
    sect = [(60 * q + 30 + a, g) for q in range(6) for a, g in an] + [(60 * q + a, 0.0) for q in range(6) for a in (-7.0, 7.0)]
    sect = sorted((a % 360, g) for a, g in sect)
    B_ = y0 - 11.0
    st = [(y0, R - 0.9, 0), (y0 - 0.9, R, 0), (y0 - 3.4, R, 0), (y0 - 3.6, R - 0.45, 0), (y0 - 4.5, R - 0.45, 0), (y0 - 4.7, R, 0), (B_, R, 0.0), (B_ - 1.6, R, 0.62), (B_ - 4.6, R, 1.0),
          (y1 + 9.5, R, 1.0), (y1 + 2.0, R, 1.0), (y1 + 0.9, R - 0.1, 1.0), (y1, R - 1.1, 0.95)]
    A = [(math.radians(a), g) for a, g in sect]
    n = len(A)
    ring = lambda y, r, k: [((r - 4.3 * g * k) * math.sin(a), y, zc + (r - 4.3 * g * k) * math.cos(a)) for a, g in A]
    M.volume()
    U = [R * (a - A[0][0]) for a, _ in A] + [R * 2 * math.pi]
    v = 0.0
    for i, (s, t) in enumerate(zip(st, st[1:])):
        a, b = ring(*s), ring(*t)
        l = math.hypot(s[0] - t[0], s[1] - t[1])
        for j in range(n):
            q = (j + 1) % n
            M.face([a[j], a[q], b[q], b[j]], [(U[j], v), (U[j + 1], v), (U[j + 1], v + l), (U[j], v + l)], "barillet", ACIER if i < 5 else GALAXIE, 1.45)
        v += l
    ch = [(60 * i) for i in range(6)]
    xz = lambda P: [(p[0], p[2] - zc) for p in P]
    trous = [[(F.R_CERCLE * math.sin(math.radians(c)) + F.R_CHAMBRE * math.sin(math.radians(t)), F.R_CERCLE * math.cos(math.radians(c)) + F.R_CHAMBRE * math.cos(math.radians(t))) for t in np.linspace(0, 360, 13)[:-1]] for c in ch]
    for y, r, nm, mt in ((y0, ring(*st[0]), "bar_ar", ACIER), (y1, ring(*st[-1]), "bar_av", ACIER)):
        B = [xz(r)] + trous
        M.pleine(B, [[(u, y, zc + w) for u, w in b] for b in B], B, nm, mt, 0.9 if y == y0 else 0.7)
    for i, t in enumerate(trous):
        a, b = [(u, y0, zc + w) for u, w in t], [(u, y1, zc + w) for u, w in t]
        M.bande(a, b, [(2.5 * k, 0) for k in range(13)], [(2.5 * k, 48) for k in range(13)], "chambre", SUIE, True, 0.16, i > 0)
    tour(M, "ejecteur", AXE_Y(0, zc), [(y0 - 1.0, 0), (y0 - 1.0, 7.0), (y0 + 0.8, 6.7), (y0 + 1.5, 4.6), (y0 + 2.4, 3.2), (y0 + 2.7, 0)], 16, ARGENT, plat=(2, 3, 4), caches=(0, 1), dens=0.9)
    tour(M, "tige", AXE_Y(0, zc), [(y1 + 2.0, 0), (y1 + 2.0, 2.2), (-48.0, 2.2), (-48.0, 0)], 10, ACIER, dens=0.3, caches=(0, 2))


def chambre(i):
    a = math.radians(60 * i)
    return F.R_CERCLE * math.sin(a), F.CENTRE[2] + F.R_CERCLE * math.cos(a)


def cartouche(M, i):
    y = F.CY[0]
    p = [(-37.5, 0), (-35.0, 2.5), (-30.1, 4.05), (-30.0, 4.35), (y + 0.02, 4.35), (y + 0.06, 5.55), (y + 1.2, 5.45), (y + 1.5, 4.9), (y + 1.5, 2.15), (y + 1.25, 1.95), (y + 1.25, 0)]
    m = [PLOMB, PLOMB, ARGENT, ARGENT, ARGENT, ARGENT, ARGENT, ARGENT, SUIE, LAITON]
    tour(M, "cartouche", AXE_Y(*chambre(i)), p, 12, m, plat=(6, 7, 8, 9), copie=i > 0, dens=0.8)


def grue(M):
    ym = -45.85
    bras = lisse([(2.7, 44.0, 2.0, 2.9), (4.6, 42.0, 2.0, 2.9), (8.4, 34.5, 2.0, 2.8), (10.2, 25.0, 2.0, 2.9), (9.9, 18.0, 2.0, 3.0), (9.0, 14.0, 2.0, 2.8)], 2)
    T = np.gradient(bras[:, :2], axis=0)
    R = []
    for (x, z, a, b), t in zip(bras, T):
        n = norme((t[1], -t[0]))
        R.append([(x + n[0] * b * c, ym + a * s_, z + n[1] * b * c) for c, s_ in ((1, -0.55), (1, 0.55), (0.6, 1), (-0.6, 1), (-1, 0.55), (-1, -0.55), (-0.6, -1), (0.6, -1))])
    loft(M, "grue", R, ACIER, 0.6)
    tour(M, "grue_t", AXE_Y(0, F.CENTRE[2]), [(-43.6, 2.7), (-43.6, 4.6), (-47.7, 4.6), (-48.1, 4.2), (-48.1, 2.7)], 14, ACIER, dens=0.5, ferme=True, caches=(4,))
    tour(M, "grue_p", AXE_Y(F.AXE_GRUE[0], F.AXE_GRUE[2]), [(-43.6, 0), (-43.6, 3.1), (-48.0, 3.1), (-48.0, 0)], 12, ACIER, dens=0.5, plat=(0, 2))


# ------------------------------------------------------------------ CHIEN et DÉTENTE
def chien(M):
    cy, cz = F.AXE_CHIEN[1:]
    bas = arc(cy, cz, 6.4, 150, 395, 12)
    C = bas + [(26.4, 52.0), (26.2, 60.0), (19.4, 62.0), (14.6, 61.0), (13.4, 59.6), (13.4, 56.0), (15.4, 51.5)]
    prisme(M, "corps_c", FLANC, C, -2.6, 2.6, ACIER, c0=0.5, c1=0.5, bout0=True, dens=0.8, dens_chant=0.6)
    # la crête : une petite griffe couchée, dos arrondi strié pour le pouce
    K = F.courbe(F.CHIEN, 3)
    K = np.vstack([K, [K[-1][0] + 0.9, K[-1][1] + 0.9, 1.5, 0.45]])
    T = np.gradient(K[:, :2], axis=0)
    R = []
    for (y, z, l, h), t in zip(K, T):
        t = norme(t)
        n = Z((-t[1], t[0]))                                                  # vers le haut et l'avant : le dos de la griffe
        P = []
        for a in np.radians(np.arange(75, 75 - 360, -22.5)):                  # un ovale carré : rien que des angles doux
            c, s_ = math.cos(a), math.sin(a)
            P.append((l * math.copysign(abs(c) ** 0.8, c), *(Z((y, z)) + n * h * math.copysign(abs(s_) ** 0.85, s_))))
        R.append(P)
    loft(M, "corne", R, ACIER, 1.3)


def detente(M):
    D = F.DETENTE
    P = lisse([D[i] for i in (2, 3, 4, 5, 6)], 2)
    Q = lisse([D[i] for i in (8, 9, 10, 11, 12)], 2)
    C = [D[0], D[1]] + [tuple(p) for p in P] + [D[7]] + [tuple(p) for p in Q]
    n = 1 + len(P)
    C = arrondir(C, [0] * n + [1.5, 1.0, 1.5] + [0] * (len(C) - n - 3), 3)      # le bout se finit en rond
    prisme(M, "detente", FLANC, C, -2.5, 2.5, ACIER, c0=0.7, c1=0.7, bout0=True, dens=0.8)


def construire():
    Ma.remise_a_zero()
    M = {n: Maille(n) for n in PIECES}
    carcasse(M["Corps_Carcasse"])
    canon(M["Corps_Canon"])
    crosse(M["Corps_Crosse"])
    anneau(M["Corps_Anneau"])
    griffe(M["Griffe"])
    barillet(M["Barillet"])
    for i in range(6):
        cartouche(M[CARTOUCHES[i]], i)
    grue(M["Grue"])
    chien(M["Chien"])
    detente(M["Detente"])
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
    x = n.new("ShaderNodeVectorMath")
    x.operation = "MULTIPLY"                                 # comme dans Roblox : masque x carte de couleur x force
    l.new(tex("Emissif", False), x.inputs[0])
    l.new(tex("Couleur", False), x.inputs[1])
    l.new(x.outputs[0], b.inputs["Emission Color"])
    l.new(t.outputs["Fac"], b.inputs["Emission Strength"])
    return m


UNIES = {NOIR: ((48, 48, 52), 0.0, 0.66), GALAXIE: ((66, 60, 170), 0.3, 0.37), ARGENT: ((196, 199, 205), 1, 0.36), ACIER: ((160, 164, 172), 1, 0.40), FIL: ((210, 213, 219), 1, 0.34), ROUGE: ((214, 44, 40), 0, 0.45),
         SUIE: ((26, 26, 30), 0, 0.8), LAITON: ((206, 158, 74), 1, 0.38), PLOMB: ((150, 120, 96), 0.8, 0.45), LISSE: ((42, 42, 46), 0, 0.58)}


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
    for f in ("formes_andromeda.py", "maille_andromeda.py", "build_sections.py"):
        h.update(open(os.path.join(ICI, f), "rb").read())
    Kn, S = F.Kn, np.linspace(-0.05, 1, 211)                          # du couteau : les valeurs qui comptent, pas le texte du fichier
    for a in (*Kn.lame_bords(S), *Kn.lame_rangs(S), Kn.VIS, Kn.POINT, [Kn.ECHELLE, Kn.S_NOTCH, Kn.X_LAME], [(*c, r) for c, r in Kn.DOIGTS], Kn.dos_de(np.stack([S * 2.4, S * 0 - 0.2], 1))):
        h.update(np.round(np.asarray(a, float), 6).tobytes())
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
    ordre = ["Corps_Anneau", "Corps_Crosse", "Corps_Carcasse", "Detente", "Chien", "Grue", "Barillet"] + CARTOUCHES + ["Corps_Canon", "Griffe"]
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


def matrices(chien=0.0, detente=0.0, barillet=0.0, ouverture=0.0, griffe=0.0):
    """degrés. chien : 24 = armé. ouverture : 80 = barillet sorti à gauche. griffe : 0 repliée, 100 ouverte."""
    T = {}
    g = pivot(F.AXE_GRUE, (0, 1, 0), ouverture)
    b = g @ pivot(F.CENTRE, (0, 1, 0), -barillet)
    for n in PIECES:
        T[n] = b if n.startswith("Barillet") else g if n == "Grue" else Matrix.Identity(4)
    T["Chien"] = pivot(F.AXE_CHIEN, (1, 0, 0), -chien)
    T["Detente"] = pivot(F.AXE_DETENTE, (1, 0, 0), detente)
    T["Griffe"] = pivot(F.AXE_GRIFFE, (1, 0, 0), griffe)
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
