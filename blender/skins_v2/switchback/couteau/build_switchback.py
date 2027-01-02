# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau SWITCHBACK (LEGENDARY) : LE MODÈLE. Couteau papillon de précision : lame en cimeterre, deux manches percés.
Commande : docs/skins_v2/DIRECTION_ARTISTIQUE.md §0 et §1. Formes : formes_switchback.py (relevé au pixel).

  bash blender/bundles/lancer_blender.sh <ici>/build_switchback.py [-- etapes]
  étapes : modele (pièces, atlas, FBX, fiche.json, verification.txt) ; cuire (ombres et arêtes -> _cache/) ; rien = les deux.
  La peinture : python -I -B peindre_switchback.py. Les rendus : rendre_switchback.py.

Repère : celui de blender/Knife.fbx. -y = la pointe, prise en y = 0, z+ = bas de l'écran, x- = vers l'oeil. 1 unité = 1 stud. Couteau OUVERT.
TRANCHANT EN HAUT : les formes et la peinture sont écrites dans le repère de la référence (tranchant en bas) ; l'export fait un demi-tour autour de
l'axe prise -> pointe (formes_switchback.finale). Les repères Marqueur_ ne bougent pas.
Mécanique (celle du Monarch) : Manche B (côté dos, dans la main) <- Lame (pivot B) <- Manche A (côté éperon, libre, pivot A).
Épaisseurs : lame |x| <= 0,029 ; flasques de 0,036 à 0,078. Les deux manches ne se recouvrent jamais : ils ont la même épaisseur, comme un vrai.
Chaque pièce est faite de volumes FERMÉS ; la lame (plat, biseaux, tranches, talon, éperon) est UN SEUL maillage soudé.
On modèle la moitié tournée vers l'oeil (x < 0) ; l'autre est son miroir et relit les mêmes textures.
"""
import bpy, os, sys, math, json, time, subprocess, collections
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_switchback as F
Z = np.array
FBX = os.path.join(ICI, "Knife_Switchback.fbx")
CACHE = os.path.join(ICI, "_cache")
RES = 2048
GROUPES = {"Roulis": ["Corps_MancheB", "Corps_VisB"], "Lame": ["Teinte_Lame", "Corps_Goujon"], "MancheA": ["Corps_MancheA", "Corps_VisA"]}
PIECES = ["Corps_MancheA", "Corps_VisA", "Teinte_Lame", "Corps_Goujon", "Corps_MancheB", "Corps_VisB"]      # (ordre lu par la peinture)
Y_AXE = round((F.PA[0] + F.PB[0]) / 2, 4)
REPERES = {"Prise": (0, 0, 0), "Haut": (0, 0, 1), "Bout": (0, *F.BOUT), "AxeLame": (0, *F.PB_F), "AxeMancheA": (0, *F.PA_F),
           "AxeRoulis": (0, Y_AXE, 0), "AxeAvance": (0, Y_AXE, 0)}
# matières (numéro lu par la peinture)
LAME, TITANE, VIS, LAITON, GOUJON = range(5)


def norme(v):
    v = Z(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


# ------------------------------------------------------------------ MAILLE : faces avec normales écrites à la main, et leur dessin dans l'atlas
PL = {}                                             # dessin -> [min u, min v, max u, max v, densité]
_vol = [0]


class Maille:
    def __init__(s):
        s.f = []                                    # (points, normales, uv locaux, dessin, matière, copie)

    def face(s, pts, nrm, uvs, pl, mat, dens=1.0, copie=False):
        q = [(Z(p, float), Z(n, float), (float(u[0]), float(u[1]))) for p, n, u in zip(pts, nrm, uvs)]
        q = [c for i, c in enumerate(q) if np.abs(c[0] - q[i - 1][0]).max() > 2e-6]
        if len(q) < 3:
            return
        g = sum((np.cross(q[i][0] - q[0][0], q[i + 1][0] - q[0][0]) for i in range(1, len(q) - 1)), np.zeros(3))
        if np.linalg.norm(g) < 1e-13:
            return
        if g @ sum(c[1] for c in q) < 0:
            q = q[::-1]
        if not copie:
            a = PL.setdefault(pl, [9e9, 9e9, -9e9, -9e9, dens])
            for c in q:
                a[0], a[1], a[2], a[3] = min(a[0], c[2][0]), min(a[1], c[2][1]), max(a[2], c[2][0]), max(a[3], c[2][1])
        s.f.append(([tuple(c[0]) for c in q], [tuple(norme(c[1])) for c in q], [c[2] for c in q], pl, mat, copie))

    def bande(s, A, B, NA, NB, UA, UB, pl, mat, ferme=True, dens=1.0, copie=False):
        n = len(A)
        for i in range(n if ferme else n - 1):
            j, k = (i + 1) % n, i + 1                # (les uv d'une bande déroulée ont un point de plus)
            ua, ub = UA[k % len(UA)], UB[k % len(UB)]
            s.face([A[i], A[j], B[j], B[i]], [NA[i], NA[j], NB[j], NB[i]], [UA[i], ua, ub, UB[i]], pl, mat, dens, copie)

    def facettes(s, A, B, n, UA, UB, pl, mat, dens=1.0, copie=False):
        """bande fermée à facettes nettes ; n(i) = la normale de la facette i"""
        for i in range(len(A)):
            j, k = (i + 1) % len(A), i + 1
            s.face([A[i], A[j], B[j], B[i]], [n(i)] * 4, [UA[i], UA[k % len(UA)], UB[k % len(UB)], UB[i]], pl, mat, dens, copie)

    def pleine(s, boucles, n, uvs, pl, mat, dens=1.0, copie=False):
        """face plane (dans le plan y, z) à trous"""
        P, U = [p for b in boucles for p in b], [u for b in uvs for u in b]
        for t in tessellate_polygon([[Vector((p[1], p[2], 0)) for p in b] for b in boucles]):
            s.face([P[i] for i in t], [n] * 3, [U[i] for i in t], pl, mat, dens, copie)

    def miroir(s, debut=0):
        for (P, N, U, pl, m, c) in s.f[debut:]:
            s.f.append(([(-p[0], p[1], p[2]) for p in P][::-1], [(-n[0], n[1], n[2]) for n in N][::-1], U[::-1], pl, m, True))


def cache(n):
    return [(0.001 * (i % 2), 0.001 * (i // 2 % 2)) for i in range(n)]


def longueurs(P):
    return np.concatenate([[0], np.cumsum(np.hypot(*(np.roll(P, -1, 0) - P).T))])


cercle = lambda c, r, n, dep=0.0: Z([(c[0] + r * math.cos(dep + 2 * math.pi * i / n), c[1] + r * math.sin(dep + 2 * math.pi * i / n)) for i in range(n)])
TILT = (32, 58)                                     # un chanfrein : facette presque plate, à peine arrondie (elle accroche un trait de lumière)


def incline(m, a):
    """normale entre le dessus (-1, 0, 0) et le côté m, a degrés"""
    a = math.radians(a)
    return Z([-math.cos(a), *(Z(m) * math.sin(a))])


# ------------------------------------------------------------------ LA LAME
def lame(M):
    C, zone = F.contour_lame()
    n = len(C)
    bis, con = F.fonction(F.BISEAU), F.fonction(F.CONTRE)
    fil, dos1 = F.fonction(F.FIL), F.fonction(F.DOS1)
    Y_JOINT, Y_PIC = F.CONTRE[0][0], F.CONTRE[-1][0]
    fin = F.BISEAU[-1]
    plonge = F.spline(F.PLONGEE, 2)
    yp = lambda z: np.interp(z, plonge[:, 1], plonge[:, 0])
    E = F.X_LAME

    def T(y):                                       # épaisseur du plat : elle s'affine vers la pointe
        return E - 0.020 * np.clip((F.DOS2[0][0] - np.asarray(y, float)) / 0.55, 0, 1) ** 1.25
    arete = lambda y: bis(y)
    bas = lambda y: np.where(np.asarray(y) < F.FIL[-1][0], fil(y), F.FIL[-1][1] + (np.asarray(y) - F.FIL[-1][0]) * -0.2083)   # le tranchant, prolongé sous les encoches
    HE, HC = 0.0070, 0.0075

    def h_bis(y, z):
        a, b = arete(y), bas(y)
        t = np.clip((z - a) / np.maximum(b - a, 2e-3), 0, 1)
        return T(y) * (1 - t) + np.minimum(HE, 0.6 * T(y)) * t

    def h_con(y, z):
        a, b = np.where(y < Y_JOINT, arete(y), con(y)), dos1(y)
        t = np.clip((a - z) / np.maximum(a - b, 2e-3), 0, 1)
        return T(y) * (1 - t) + np.minimum(HC, 0.6 * T(y)) * t
    # --- l'anneau intérieur : chanfrein de largeur variable
    _, mn = F.decaler(C, 0.0)
    larg = np.select([zone == 0, zone == 1, zone == 2, zone == 3, zone == 4], [0.0115, 0.0045, 0.0070, 0.0070, 0.0050])
    local = np.array([min(abs(float(fil(y)) - float(dos1(y))), 1) if y < -1.9 else 1 for y in C[:, 0]])
    larg = np.minimum(larg, 0.16 * local)
    pres = np.array([0.35 * max(float(con(p[0])) - p[1], 0) if z == 4 and p[0] > Y_JOINT else 1 for p, z in zip(C, zone)])
    larg = np.minimum(larg, np.maximum(pres, 0.0008))                     # le contre-tranchant finit en coin : l'anneau reste de son côté
    for v in (C[0],):                               # la pointe : rien
        larg[0] = 0.0006
    i_pic = int(np.argmin(np.hypot(*(C - F.DOS1[-1]).T)))
    larg[i_pic] = 0.0016
    larg = np.minimum(larg, 0.0030 + 0.15 * np.maximum(np.hypot(*(C - (-0.9650, 0.1970)).T) - 0.012, 0))      # bout de l'éperon : fin
    I, _ = F.decaler(C, -larg)
    # --- sommets et arêtes imposées du dessus
    pts, aretes = [tuple(p) for p in I], [(i, (i + 1) % n) for i in range(n)]

    def ligne(P, debut=None, fin_=None):
        ids = [] if debut is None else [debut]
        for p in P:
            pts.append(tuple(p)); ids.append(len(pts) - 1)
        if fin_ is not None:
            ids.append(fin_)
        aretes.extend(zip(ids, ids[1:]))
        return ids
    yb = np.concatenate([np.linspace(-2.262, Y_JOINT, 6), np.linspace(Y_JOINT, -1.42, 17)[1:], np.linspace(-1.42, fin[0], 8)[1:]])
    lb = ligne(np.stack([yb, arete(yb)], 1), 0)
    i_j = lb[6]
    yc = np.linspace(Y_JOINT, Y_PIC, 13)[1:-1]
    ligne(np.stack([yc, con(yc)], 1), i_j, i_pic)
    i_p = int(np.argmin(np.hypot(*(C - plonge[-1]).T)))
    ligne(plonge[1:-1] - [0.0, 0.0], lb[-1], i_p)
    sl = np.linspace(0, 1, len(plonge))
    p2 = plonge + np.stack([0.013 * np.sqrt(sl), 0 * sl], 1)
    # le second bord de la plongée finit sur le point suivant du contour
    i_p2 = (i_p + 1) % n
    ligne(p2[1:-1], lb[-1], i_p2)
    vs, _, fs, orig, _, _ = delaunay_2d_cdt([Vector(p) for p in pts], aretes, [], 1, 1e-7)
    V = Z([tuple(v) for v in vs])
    ajoutes = [tuple(V[i]) for i, o in enumerate(orig) if len(o) != 1]
    assert len(V) == len(pts) and not ajoutes, "sommets ajoutés ou confondus : %s (sommet, points) %s" % (ajoutes, [[pts[k] for k in o] for o in orig if len(o) != 1])
    ren = {o[0]: i for i, o in enumerate(orig)}
    for o, i in ren.items():                         # Blender rend des nombres arrondis (32 bits) : on remet les nôtres, sinon deux sommets jumeaux ne se soudent pas
        V[i] = pts[o]

    def region(c):
        y, z = c
        if z > float(arete(y)) and y < fin[0] + 0.03:
            d = y - float(yp(z))
            if z <= fin[1]:
                return "plat"
            if d < 0:
                return "bis"
            if d < float(np.interp(z, p2[:, 1], p2[:, 0] - plonge[:, 0])) - 1e-6:
                return "plongee"
            return "plat"
        if y < Y_JOINT and z <= float(arete(y)):
            return "contre"
        if y < Y_PIC and z < float(con(y)):
            return "contre"
        return "plat"

    def hauteur(p, r):
        y, z = p
        return float(h_bis(y, z) if r == "bis" else h_con(y, z) if r == "contre" else T(y))

    def normale(p, r):
        if r == "plat":
            e = 2e-3
            return Z([-1, -(float(T(p[0] + e)) - float(T(p[0] - e))) / (2 * e), 0.0])
        h = h_bis if r == "bis" else h_con
        y, z = p
        e = 1.5e-3
        a, b = (arete(y), bas(y)) if r == "bis" else ((arete(y) if y < Y_JOINT else con(y)), dos1(y))
        L = max(abs(float(b - a)), 6e-3)
        he = min(HE if r == "bis" else HC, 0.6 * float(T(y)))
        dz = (he - float(T(y))) / L * (1 if r == "bis" else -1)
        zm = float(a + b) / 2
        f = float(z - a) / float(b - a) if abs(float(b - a)) > 1e-4 else 0.5
        f = min(max(f, 0), 1)

        def au(yy):                                  # même fraction du biseau : la pente dans la longueur
            return float(T(yy)) * (1 - f) + min(HE if r == "bis" else HC, 0.6 * float(T(yy))) * f
        aa = (lambda yy: float(arete(yy) + (bas(yy) - arete(yy)) * f)) if r == "bis" else (lambda yy: float((arete(yy) if yy < Y_JOINT else con(yy)) * (1 - f) + dos1(yy) * f))
        dy = (au(y + e) - au(y - e)) / (2 * e) - dz * (aa(y + e) - aa(y - e)) / (2 * e)
        return norme([-1, -dy, -dz])
    regs, H = [], {}
    for t in fs:
        r = region(V[list(t)].mean(0))
        regs.append(r)
        for i in t:                                  # un sommet sur une ligne vaut T des deux côtés ; sur l'anneau, la valeur de sa région
            h = hauteur(V[i], r) if r != "plongee" else None
            if h is not None:
                H[i] = max(H.get(i, 0), h)
    print("  lame :", len(V), "sommets dessus,", len(fs), "triangles,", collections.Counter(regs))
    for i in range(len(V)):
        H.setdefault(i, E)
    # le premier bord de la plongée est au fond du biseau, le second en haut
    for o, p in enumerate(pts):
        i = ren[o]
        d = np.hypot(*(plonge - Z(p)).T).min()
        if (d < 1e-6 and o not in lb) or o == i_p:
            H[i] = float(h_bis(*p))
    P3 = lambda i: (-H[i], *V[i])
    for t, r in zip(fs, regs):
        p = [P3(i) for i in t]
        if r == "plongee":
            g = norme(np.cross(Z(p[1]) - p[0], Z(p[2]) - p[0]))
            nr = [g if g[0] < 0 else -g] * 3
        else:
            nr = [normale(V[i], r) for i in t]
        M.face(p, nr, [tuple(V[i]) for i in t], "lame", LAME)
    # --- le chanfrein, puis la demi-tranche
    hi = Z([H[ren[i]] for i in range(n)])
    hc = np.select([zone == 0, zone == 1, zone == 2, zone == 3, zone == 4],
                   [np.full(n, 0.0022), np.maximum(hi - 0.0045, 0.0030), hi - 0.0070, hi - 0.0070, np.maximum(hi - 0.0045, 0.0030)])
    hc = np.maximum(np.minimum(hc, hi * 0.75), 0.0016)
    Ls = longueurs(C)
    i_t = int(np.argmin(np.hypot(*(C - (-0.9577, 0.1923)).T)))          # les tranches se déroulent en deux bandes : tranchant, dos
    gs = []
    for i in range(n):
        j = (i + 1) % n
        a, b, b2, a2 = Z((-hi[i], *I[i])), Z((-hi[j], *I[j])), Z((-hc[j], *C[j])), Z((-hc[i], *C[i]))
        g = np.cross(b2 - a, a2 - b)
        g = norme(g) if np.linalg.norm(g) > 1e-12 else Z([-1.0, 0, 0])
        gs.append(g if g[0] < 0 else -g)
    incl = Z([math.atan2(math.hypot(g[1], g[2]), -g[0]) for g in gs])
    poids = np.hypot(*(np.roll(C, -1, 0) - C).T)
    for _ in range(3):                               # pente du chanfrein lissée dans la longueur : le reflet du fil coule d'un trait
        incl = Z([np.average([incl[i - 1], incl[i], incl[(i + 1) % n]], weights=[poids[i - 1] * _doux(C, i), 2 * poids[i], poids[(i + 1) % n] * _doux(C, (i + 1) % n)]) for i in range(n)])
    for i in range(n):
        j = (i + 1) % n
        a, b, a2, b2 = (-hi[i], *I[i]), (-hi[j], *I[j]), (-hc[i], *C[i]), (-hc[j], *C[j])
        g = gs[i]
        # lissé dans la longueur quand le contour tourne doucement
        def nc(k, autre):
            w = 0.5 * (incl[k - 1] + incl[k])
            return norme([-math.cos(w), *(mn[k] * math.sin(w))]) if _doux(C, k) else g
        M.face([a, b, b2, a2], [nc(i, j), nc(j, i), nc(j, i), nc(i, j)], [tuple(I[i]), tuple(I[j]), tuple(C[j]), tuple(C[i])], "lame", LAME)
        e = C[j] - C[i]
        q = norme([0, e[1], -e[0]])
        q = q if q[1:] @ (mn[i] + mn[j]) > 0 else -q
        ni, nj = [(Z([0, *mn[k]]) if _doux(C, k) else q) for k in (i, j)]
        pl = "tranche_fil" if i < i_t else "tranche_dos"
        M.face([a2, b2, (hc[j], *C[j]), (hc[i], *C[i])], [ni, nj, nj, ni], [(Ls[i], -hc[i]), (Ls[i + 1], -hc[j]), (Ls[i + 1], hc[j]), (Ls[i], hc[i])], pl, LAME, 0.62)
    # l'autre face
    demi = [f for f in M.f if f[3] == "lame"]
    for (P, N, U, pl, m, c) in demi:
        M.f.append(([(-p[0], p[1], p[2]) for p in P][::-1], [(-q[0], q[1], q[2]) for q in N][::-1], U[::-1], pl, m, True))


def _doux(C, k, seuil=0.80):
    a, b = C[k] - C[k - 1], C[(k + 1) % len(C)] - C[k]
    return (a @ b) / (np.hypot(*a) * np.hypot(*b) + 1e-12) > seuil


def goujon(M):
    c, r, n = F.GOUJON, F.R_GOUJON, 28
    x0, x1, ch = F.X_LAME - 0.006, 0.0325, 0.0030
    a, b = cercle(c, r, n), cercle(c, r - ch, n)
    m = [norme(p - Z(c)) for p in a]
    M.pleine([[(-x0, *p) for p in a]], (1, 0, 0), [cache(n)], "cache_goujon", GOUJON, 0.2)
    M.bande([(-x0, *p) for p in a], [(-(x1 - ch), *p) for p in a], [(0, *q) for q in m], [(0, *q) for q in m], [tuple(p) for p in F.decaler(a, 0.004)[0]], [tuple(p) for p in a], "goujon", GOUJON)
    M.bande([(-(x1 - ch), *p) for p in a], [(-x1, *p) for p in b], [incline(q, 58) for q in m], [incline(q, 32) for q in m], [tuple(p) for p in a], [tuple(p) for p in b], "goujon", GOUJON)
    M.pleine([[(-x1, *p) for p in b]], (-1, 0, 0), [[tuple(p) for p in b]], "goujon", GOUJON)
    M.miroir()


# ------------------------------------------------------------------ UN MANCHE
CH, CH_T, PROF, LAMAGE = F.CH, F.CH_T, 0.0115, 0.0100
R_LAMAGE, R_VIS = 0.0430, 0.0365


def manche(M, cote):
    d0 = len(M.f)
    x0, x1 = F.X0, F.X1
    nom = "manche" + cote
    copie = cote == "B"                             # les dessins cachés (chants, dedans) sont partagés par les deux manches
    w = lambda P, x: [(-x, *p) for p in F.dans_manche(P, cote)]
    tourne = lambda m: F.tourner(m, F.TOUR_B if cote == "B" else 0)
    u = lambda P: [tuple(p) for p in P]
    P = F.contour_manche()
    _, m = F.decaler(P, 0.0)
    mt = tourne(m)
    I, _ = F.decaler(P, -CH)
    haut = [w(I, x1)]
    hu = [u(I)]
    M.bande(w(I, x1), w(P, x1 - CH), [incline(q, TILT[0]) for q in mt], [incline(q, TILT[1]) for q in mt], u(I), u(P), nom, TITANE)
    L = longueurs(P)
    M.bande(w(P, x1 - CH), w(P, x0), [(0, *q) for q in mt], [(0, *q) for q in mt], [(l, 0) for l in L], [(l, x1 - CH - x0) for l in L], "chant", TITANE, dens=0.45, copie=copie)
    bas = [w(P, x0)]
    bu = [u(P)]
    # --- trous ronds traversants
    for k, (c, r, n) in enumerate(((F.TROU1, F.R_TROU1, 32), (F.TROU2, F.R_TROU2, 32))):
        a, b = cercle(c, r + CH_T, n), cercle(c, r, n)
        q = tourne((b - Z(c)) / r)
        haut.append(w(a, x1)); hu.append(u(a))
        M.bande(w(a, x1), w(b, x1 - CH_T), [incline(-v, TILT[0]) for v in q], [incline(-v, TILT[1]) for v in q], u(a), u(b), nom, TITANE)
        L = longueurs(b)
        M.bande(w(b, x1 - CH_T), w(b, x0), [(0, *-v) for v in q], [(0, *-v) for v in q], [(l, 0) for l in L], [(l, x1 - CH_T - x0) for l in L], "trou%d" % k, TITANE, dens=0.8, copie=copie)
        bas.append(w(b, x0)); bu.append(u(b))
    # --- le sillon de la rainure « pilule » : un vrai canal
    pente = 0.0035
    O, D = F.pilule(F.PIL0, F.PIL1, F.L_PIL[0], 20, 9), F.pilule(F.PIL0 + F.L_PIL[0] - F.L_PIL[1], F.PIL1 - F.L_PIL[0] + F.L_PIL[1], F.L_PIL[1], 20, 9)
    n_ = tourne(F.decaler(O, 0)[1])
    O2, D2 = O + (D - O) * (pente / np.hypot(*(D - O).T))[:, None], D + (O - D) * (pente / np.hypot(*(D - O).T))[:, None]
    haut.append(w(O, x1)); hu.append(u(O))
    a = math.degrees(math.atan2(PROF, pente))
    M.bande(w(O, x1), w(O2, x1 - PROF), [incline(-v, a) for v in n_], [incline(-v, a) for v in n_], u(O), u(O2), nom, TITANE)
    M.bande(w(O2, x1 - PROF), w(D2, x1 - PROF), [(-1, 0, 0)] * len(O), [(-1, 0, 0)] * len(O), u(O2), u(D2), nom, TITANE)
    M.bande(w(D2, x1 - PROF), w(D, x1), [incline(v, a) for v in n_], [incline(v, a) for v in n_], u(D2), u(D), nom, TITANE)
    M.pleine([w(D, x1)], (-1, 0, 0), [u(D)], nom, TITANE)
    # --- le lamage de la vis
    n = 36
    a, b = cercle((0, 0), R_LAMAGE + 0.003, n), cercle((0, 0), R_LAMAGE, n)
    q = tourne(b / R_LAMAGE)
    haut.append(w(a, x1)); hu.append(u(a))
    M.bande(w(a, x1), w(b, x1 - 0.003), [incline(-v, TILT[0]) for v in q], [incline(-v, TILT[1]) for v in q], u(a), u(b), nom, TITANE)
    M.bande(w(b, x1 - 0.003), w(b, x1 - LAMAGE), [(0, *-v) for v in q], [(0, *-v) for v in q], u(b), u(b * 0.97), nom, TITANE)
    M.pleine([w(b, x1 - LAMAGE)], (-1, 0, 0), [u(b * 0.97)], nom, TITANE)
    M.pleine(haut, (-1, 0, 0), hu, nom, TITANE)
    M.pleine(bas, (1, 0, 0), bu, "dedans", TITANE, 0.45, copie)
    M.miroir(d0)
    # --- l'entretoise (elle rentre de 0,005 dans les flasques), percée au bout
    E = F.entretoise(cote)
    _, m = F.decaler(E, 0.0)
    m = tourne(m)
    c, r = F.TROU2, F.R_TROU2 + 0.0035
    b = cercle(c, r, 28)
    q = tourne((b - Z(c)) / r)
    x = x0 + 0.005
    L, Lb = longueurs(E), longueurs(b)
    vif = [(0, *v) for v in m]
    nom2 = "entretoise" + cote
    for i in range(len(E)):
        j = (i + 1) % len(E)
        e = E[j] - E[i]
        g = tourne([norme([e[1], -e[0]]) * (1 if F.aire(E) > 0 else -1)])[0]
        ni, nj = [(vif[k] if _doux(E, k) else (0, *g)) for k in (i, j)]
        A, B = w(E[[i, j]], x), w(E[[i, j]], -x)
        M.face([A[0], A[1], B[1], B[0]], [ni, nj, nj, ni], [(L[i], 0), (L[i + 1], 0), (L[i + 1], 2 * x), (L[i], 2 * x)], nom2, TITANE, 0.5)
    M.bande(w(b, x), w(b, -x), [(0, *-v) for v in q], [(0, *-v) for v in q], [(l, 0) for l in Lb], [(l, 2 * x) for l in Lb], "trou_bout", TITANE, dens=0.7, copie=copie)
    for s in (1, -1):
        M.pleine([w(E, s * x), w(b, s * x)], (-s, 0, 0), [cache(len(E)), cache(len(b))], "cache_titane", TITANE, 0.2)


def visserie(M, cote):
    """la vis six pans (acier), sa rondelle (laiton) ; B : le petit verrou à cran dans le trou du bout"""
    c = F.PA if cote == "A" else F.PB
    copie = cote == "B"
    n = 36
    x1 = F.X1 + 0.0020
    ch, prof, rh = 0.0055, 0.0105, 0.0215
    dep = math.radians(30 if cote == "A" else 38)
    a, b, h, h2 = cercle(c, R_VIS, n), cercle(c, R_VIS - ch, n), cercle(c, rh, 6, dep), cercle(c, rh - 0.0022, 6, dep)
    cen = Z(c)
    l = lambda P: [tuple(p) for p in F.tourner(Z(P) - cen, 30 - math.degrees(dep))]
    m = (a - cen) / R_VIS
    xb = F.X1 - LAMAGE - 0.004
    p = lambda P, x: [(-x, *q) for q in P]
    M.pleine([p(a, xb)], (1, 0, 0), [cache(n)], "cache_vis", VIS, 0.2, copie)
    La = longueurs(a)
    M.bande(p(a, xb), p(a, x1 - ch * 0.7), [(0, *v) for v in m], [(0, *v) for v in m], [(k, 0) for k in La], [(k, x1 - ch * 0.7 - xb) for k in La], "vis_flanc", VIS, copie=copie)
    M.bande(p(a, x1 - ch * 0.7), p(b, x1), [incline(v, 52) for v in m], [incline(v, 26) for v in m], l(a), l(b), "vis", VIS, dens=1.3, copie=copie)
    M.pleine([p(b, x1), p(h, x1)], (-1, 0, 0), [l(b), l(h)], "vis", VIS, 1.3, copie)
    mil = lambda i: norme(-(h[i] + h[(i + 1) % 6] - 2 * cen))
    M.facettes(p(h, x1), p(h2, x1 - 0.0022), lambda i: incline(mil(i), 45), l(h), l(h2), "vis", VIS, 1.3, copie)
    h3 = cen + (h2 - cen) * 0.93
    M.facettes(p(h2, x1 - 0.0022), p(h3, x1 - prof), lambda i: (0, *mil(i)), l(h2), l(h3), "vis", VIS, 1.3, copie)
    M.pleine([p(h3, x1 - prof)], (-1, 0, 0), [l(h3)], "vis", VIS, 1.3, copie)
    # rondelle : elle rentre de 0,003 dans le talon (même axe que la rotation : elle y tourne sur place) et de 0,004 dans la flasque
    r, xa, xb = 0.0520, F.X_LAME - 0.003, F.X0 + 0.004
    a = cercle(c, r, 30)
    m = (a - cen) / r
    La = longueurs(a)
    M.bande(p(a, xa), p(a, xb), [(0, *v) for v in m], [(0, *v) for v in m], [(k, 0) for k in La], [(k, xb - xa) for k in La], "rondelle", LAITON, copie=copie)
    M.pleine([p(a, xa)], (1, 0, 0), [cache(30)], "cache_laiton", LAITON, 0.2, copie)
    M.pleine([p(a, xb)], (-1, 0, 0), [cache(30)], "cache_laiton", LAITON, 0.2, copie)
    M.miroir()
    if cote == "B":
        t = F.TROU2
        V = np.concatenate([F.arc(t, F.R_TROU2 - 0.0085, -28, 34, 8), F.arc(t, F.R_TROU2 + 0.0085, 34, -28, 8)])
        _, m = F.decaler(V, 0.0)
        W, mt = F.dans_manche(V, "B"), F.tourner(m, F.TOUR_B)
        x = 0.017
        for i in range(len(V)):
            j = (i + 1) % len(V)
            e = W[j] - W[i]
            g = norme([e[1], -e[0]]) * (1 if F.aire(W) > 0 else -1)
            M.face([(-x, *W[i]), (-x, *W[j]), (x, *W[j]), (x, *W[i])], [(0, *g)] * 4, [(V[i][0], 0), (V[j][0], 0), (V[j][0], 2 * x), (V[i][0], 2 * x)], "verrou", VIS, 0.6)
        for s in (1, -1):
            M.pleine([[(-s * x, *q) for q in W]], (-s, 0, 0), [[tuple(q) for q in V]], "verrou_face", VIS, 0.6, s < 0)


# ------------------------------------------------------------------ ATLAS
PLACE, GEO = {}, {}


def ranger():
    """étagères : chaque dessin à sa densité x l'échelle commune, la plus grande qui tienne"""
    marge = 7
    noms = sorted(PL, key=lambda k: -(PL[k][3] - PL[k][1]) * PL[k][4])

    def essai(e):
        x = y = marge
        h = 0
        r = {}
        for k in noms:
            a = PL[k]
            d = e * a[4]
            w, t = (a[2] - a[0]) * d, (a[3] - a[1]) * d
            if w + 2 * marge > RES:
                return None
            if x + w + marge > RES:
                x, y, h = marge, y + h + 2 * marge, 0
            r[k] = (x - a[0] * d, y - a[1] * d, d)
            x += w + 2 * marge
            h = max(h, t)
        return r if y + h + marge <= RES else None
    a, b = 200.0, 3000.0
    for _ in range(40):
        m = (a + b) / 2
        a, b = (m, b) if essai(m) else (a, m)
    PLACE.update(essai(a))
    print("  atlas : %.0f px par stud, %d dessins" % (a, len(noms)))


def assembler(M):
    """-> tableaux (sommets soudés, faces, normales, uv, matière, dessin, copie)"""
    ids, pos, faces, N, U, mat, pl, cop = {}, [], [], [], [], [], [], []
    for (P, n, u, p, m, c) in M.f:
        k0, k1, d = PLACE[p]
        q = []
        for v in P:
            k = tuple(round(x, 6) for x in v)
            if k not in ids:
                ids[k] = len(pos)
                pos.append(v)
            q.append(ids[k])
        # triangles : un quadrilatère se coupe par sa plus courte diagonale
        if len(q) == 4:
            court = np.linalg.norm(Z(P[0]) - P[2]) <= np.linalg.norm(Z(P[1]) - P[3])
            T = ((0, 1, 2), (0, 2, 3)) if court else ((0, 1, 3), (1, 2, 3))
        else:
            T = [(0, i, i + 1) for i in range(1, len(q) - 1)]
        for t in T:
            if len({q[i] for i in t}) < 3:
                continue
            faces.append([q[i] for i in t])
            N += [n[i] for i in t]
            U += [((u[i][0] * d + k0) / RES, (u[i][1] * d + k1) / RES) for i in t]
            mat.append(m); pl.append(p); cop.append(c)
    return dict(pos=pos, faces=faces, N=N, U=U, mat=mat, pl=pl, copie=cop)


def maillage(nom, g, mats, garde=None):
    me = bpy.data.meshes.new(nom)
    ii = [i for i in range(len(g["faces"])) if garde is None or garde[i]]
    dep = np.concatenate([[0], np.cumsum([len(f) for f in g["faces"]])])
    me.from_pydata([tuple(p) for p in F.finale(g["pos"])], [], [g["faces"][i] for i in ii])
    l = np.concatenate([np.arange(dep[i], dep[i + 1]) for i in ii])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", Z(g["U"], np.float32)[l].ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set([tuple(v) for v in F.finale(g["N"])[l]])
    for m in mats:
        me.materials.append(m)
    me.update()
    return me


def construire():
    M = {n: Maille() for n in PIECES}
    lame(M["Teinte_Lame"])
    goujon(M["Corps_Goujon"])
    for c in "AB":
        manche(M["Corps_Manche" + c], c)
        visserie(M["Corps_Vis" + c], c)
    ranger()
    for n in PIECES:
        GEO[n] = assembler(M[n])


# ------------------------------------------------------------------ MATIÈRE ET SCÈNE
def matiere(nom="Switchback_PBR", prefixe="Switchback", dossier=ICI, base="Switchback"):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc):
        t = n.new("ShaderNodeTexImage")
        f = os.path.join(dossier, "%s_%s.png" % (prefixe, suf))
        if not os.path.exists(f):
            f = os.path.join(ICI, "%s_%s.png" % (base, suf))
        if os.path.exists(f):
            t.image = bpy.data.images.load(f, check_existing=False)
            t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t.outputs[0]
    l.new(tex("Couleur", False), b.inputs["Base Color"])
    l.new(tex("Metal", True), b.inputs["Metallic"])
    l.new(tex("Rugosite", True), b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True), nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    return m


def cube(nom, p, c=0.02):
    h = c / 2
    v = [(p[0] + a * h, p[1] + b * h, p[2] + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.uv_layers.new(name="UVMap")
    return me


def monter():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    construire()
    S = bpy.context.scene
    mat = bpy.data.materials.new("Switchback_PBR")
    objs = {}
    for n in PIECES:
        o = bpy.data.objects.new(n, maillage(n, GEO[n], [mat]))
        S.collection.objects.link(o)
        objs[n] = o
    for n, p in REPERES.items():
        o = bpy.data.objects.new("Marqueur_" + n, cube("Marqueur_" + n, p))
        S.collection.objects.link(o)
        o.hide_render = True
        objs[o.name] = o
    return objs


def pivot(p, axe, deg):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-p)


def matrices(L=0.0, A=0.0, Av=0.0, Ro=0.0, Dos=0.0, Pa=0.0):
    """les mêmes axes que fiche.json. Av : le long du manche (la main recule) ; Dos : vers l'oeil ; Pa : tout pivote dans la paume"""
    R = Matrix.Translation((-Dos, 0, 0)) @ pivot((0, 0, 0), (-1, 0, 0), Pa) @ Matrix.Translation((0, -Av, 0)) @ pivot((0, Y_AXE, 0), (0, 1, 0), Ro)
    la = R @ pivot((0, *F.PB_F), (-1, 0, 0), L)
    return {"Roulis": R, "Lame": la, "MancheA": la @ pivot((0, *F.PA_F), (-1, 0, 0), A)}


def triangles(objs):
    r = {}
    for n in PIECES:
        objs[n].data.calc_loop_triangles()
        r[n] = len(objs[n].data.loop_triangles)
    return r


def exporter(objs):
    for o in objs.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs["Teinte_Lame"]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=True, path_mode="STRIP")
    print("EXPORT :", FBX, os.path.getsize(FBX), "octets")


if __name__ == "__main__":
    etapes = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else set()
    t0 = time.time()
    O = monter()
    tri = triangles(O)
    print(tri, sum(tri.values()), "%.1f s" % (time.time() - t0), flush=True)
    if not etapes or "modele" in etapes:
        exporter(O)
    if not etapes or "modele" in etapes or "cuire" in etapes:
        np.savez_compressed(os.path.join(CACHE, "mailles.npz"), **{n + "_" + k: v for n in PIECES for k, v in (
            ("pos", F.finale(Z(GEO[n]["pos"])[Z(GEO[n]["faces"])].reshape(-1, 3)).reshape(-1, 3, 3)), ("nor", F.finale(GEO[n]["N"]).reshape(-1, 3, 3)), ("uv", Z(GEO[n]["U"]).reshape(-1, 3, 2)))})
    if not etapes or "cuire" in etapes:
        import cuire_switchback as Cu
        Cu.cuire(sys.modules["__main__"], O)
        print("cuit, %.1f s" % (time.time() - t0), flush=True)
    if not etapes or "modele" in etapes:
        import verifier_switchback as Ve
        Ve.tout(sys.modules["__main__"], O, tri)
        print("vérifié, %.1f s" % (time.time() - t0), flush=True)
    if not os.path.exists(os.path.join(CACHE, "scene.npz")):
        import rendre_switchback as Re
        Re.cache_apercu()                            # le bras et la pose du jeu, pour apercu.py (qui se passe de Blender)
