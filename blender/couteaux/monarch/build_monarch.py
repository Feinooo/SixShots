# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau WINGBEAT (LEGENDARY ; identifiants « Monarch ») : LE MODÈLE.
Un vrai couteau papillon dont les deux manches sont les ailes d'un monarque. Commande : docs/couteaux/DIRECTION_ARTISTIQUE.md §1.

Lancer :
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P build_monarch.py [-- etapes]
  étapes : modele (pièces, vérification, FBX, fiche.json, .blend) ; textures (les 5 cartes) ; rien = les deux.
  Les rendus : rendre_monarch.py.
EN DIRECT (Blender ouvert du user) : exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__", "__file__": p})
  -> monte l'arme pièce par pièce dans SA collection « SIX_Monarch » ; rien d'autre n'est touché, rien n'est enregistré.

Repère : celui de blender/Knife.fbx. -y = la pointe, prise en y = 0, z+ = bas de l'écran, x- = vers l'oeil. 1 unité = 1 stud.
Le couteau est construit OUVERT. Mécanique : Manche A (fixe) <- Lame (pivot A) <- Manche B (pivot B).
Épaisseurs : lame |x| <= 0,029 ; B de 0,035 à 0,070 ; A de 0,076 à 0,111. Fermé, B rentre dans A et la lame dans B.
VOLUMES FERMÉS : le contour du jeu (Highlight) dessine un rond noir autour de la moindre fente, même plus fine qu'un pixel. Donc chaque
pièce est un volume fermé (chaque arête = 2 faces), la lame est un seul maillage soudé, et deux pièces voisines se RENTRENT dedans
(ENCASTRE), jamais bord à bord.
Écrit : Knife_Monarch.fbx, Monarch.blend, fiche.json, verification.txt.
"""
import bpy, os, sys, math, json, time, subprocess
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
try:
    ICI = os.path.dirname(os.path.abspath(__file__))
except NameError:
    ICI = r"C:\Users\User\Documents\SixShots\blender\couteaux\monarch"
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import importlib
import formes_monarch as Fo, peindre_monarch as Pe
if not bpy.app.background:
    importlib.reload(Fo); importlib.reload(Pe)
uv = Pe.uv
EN_DIRECT = not bpy.app.background
COLLECTION = "SIX_Monarch"
FBX = os.path.join(ICI, "Knife_Monarch.fbx")
Z = np.array

GROUPES = {"Roulis": ["Corps_MancheA", "Corps_JadeA", "Corps_PivotA"],
           "Lame": ["Teinte_Lame", "Corps_Talon"],
           "MancheB": ["Corps_MancheB", "Corps_JadeB", "Corps_PivotB"]}
REPERES = {"Prise": (0, 0, 0), "Haut": (0, 0, 1), "Bout": (0, *Fo.BOUT), "AxeLame": (0, *Fo.PA), "AxeMancheB": (0, *Fo.PB),
           "AxeRoulis": (0, -0.98, 0), "AxeAvance": (0, -0.98, 0)}


# ------------------------------------------------------------------ MAILLE : des faces à coins (position, normale, uv)
class Maille:
    """Les normales sont écrites à la main : c'est ce qui arrondit les chanfreins avec très peu de triangles."""

    def __init__(s):
        s.f = []

    def face(s, coins):
        """coins = [(p, n, uv)...] ; le sens est remis d'après les normales ; deux coins confondus n'en font qu'un"""
        coins = [c for i, c in enumerate(coins) if np.linalg.norm(Z(c[0], float) - Z(coins[i - 1][0], float)) > 2e-6]
        if len(coins) < 3:
            return
        p = [Z(c[0], float) for c in coins]
        g = np.zeros(3)
        for i in range(1, len(p) - 1):
            g += np.cross(p[i] - p[0], p[i + 1] - p[0])
        if np.linalg.norm(g) < 1e-12:
            return
        if g @ sum(Z(c[1], float) for c in coins) < 0:
            coins = coins[::-1]
        s.f.append([(tuple(map(float, c[0])), tuple(map(float, c[1])), tuple(map(float, c[2]))) for c in coins])

    def bande(s, a, b, ferme=True):
        """relie deux anneaux [(p, n, uv)...] de même longueur"""
        n = len(a)
        for i in range(n if ferme else n - 1):
            j = (i + 1) % n
            s.face([a[i], a[j], b[j], b[i]])

    def pleine(s, boucles):
        """face plane à trous : boucles[0] = dehors, les autres = trous"""
        tous = [c for b in boucles for c in b]
        n = Z(tous[0][1], float)
        k = int(np.argmax(np.abs(n)))
        ax = [i for i in range(3) if i != k]
        plat = [[Vector((c[0][ax[0]], c[0][ax[1]], 0)) for c in b] for b in boucles]
        for t in tessellate_polygon(plat):
            s.face([tous[i] for i in t])

    def objet(s, nom, mat):
        ids, pos, faces = {}, [], []
        for f in s.f:
            q = []
            for c in f:
                k = tuple(round(v, 6) for v in c[0])
                if k not in ids:
                    ids[k] = len(pos)
                    pos.append(c[0])
                q.append(ids[k])
            faces.append(q)
        garde = [i for i, q in enumerate(faces) if len(set(q)) == len(q)]
        me = bpy.data.meshes.new(nom)
        me.from_pydata(pos, [], [faces[i] for i in garde])
        coins = [c for i in garde for c in s.f[i]]
        assert len(me.loops) == len(coins), nom
        u = me.uv_layers.new(name="UVMap")
        u.data.foreach_set("uv", Z([c[2] for c in coins], np.float32).ravel())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        nr = Z([c[1] for c in coins], float)
        nr /= np.linalg.norm(nr, axis=1, keepdims=True)
        me.normals_split_custom_set([tuple(v) for v in nr])
        me.materials.append(mat)
        me.update()
        return me


def norme(v):
    v = Z(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


# ------------------------------------------------------------------ ÉCAILLES (flasques) DES MANCHES
ENCASTRE = 0.004                                   # de combien deux pièces voisines d'un même groupe se rentrent dedans
PLI = 0.024                                        # sur l'atlas, le chant se déplie autour de l'aile


_CEL = {}


def flasque(M, J, ile, ile_j, sg, x0, x1, cote):
    """une écaille : cadre laqué chanfreiné, cellules creusées ; sa doublure de jade va dans J.
    sg : +1 aile A, -1 aile B (miroir) ; cote : -1 face vue, +1 l'autre."""
    P = Fo.simplifier(Fo.AILE, 0.0006)
    Pi, m = Fo.decaler_contour(P, -Fo.CHANF)
    Pu, _ = Fo.decaler_contour(P, PLI)
    nx = (cote, 0, 0)

    def pt(q, x):
        return (cote * x, q[0], sg * q[1])

    def nn(v, x=0.0):
        return norme((cote * x, v[0], sg * v[1]))
    haut = [(pt(q, x1), nx, uv(ile, *q)) for q in Pi]
    arr = [(pt(q, x1 - Fo.CHANF), nn(v, 0.12), uv(ile, *q)) for q, v in zip(P, m)]
    bas = [(pt(q, x0 + Fo.EP_JADE - 0.001), nn(v), uv(ile, *o)) for q, v, o in zip(P, m, Pu)]
    M.bande(haut, arr)
    M.bande(arr, bas)
    trous = []
    if ile not in _CEL:
        _CEL[ile] = Fo.cellules(ile[-1])            # le dessin des panneaux, une fois par aile
    for c in _CEL[ile]:
        b, mc = Fo.decaler_contour(c, -Fo.PENTE)
        xb = x1 - Fo.creux(b[:, 0])
        k = Fo.creux(c[:, 0])
        trous.append([(pt(q, x1), nx, uv(ile, *q)) for q in c])
        h = [(pt(q, x1), nn(-v * g, Fo.PENTE), uv(ile, *q)) for q, v, g in zip(c, mc, k)]
        f = [(pt(q, x), nn(-v * g, Fo.PENTE), uv(ile, *q)) for q, v, g, x in zip(b, mc, k, xb)]
        M.bande(h, f)
        M.pleine([[(pt(q, x), nx, uv(ile, *q)) for q, x in zip(b, xb)]])
    M.pleine([haut] + trous)
    M.pleine([[(c[0], (-cote, 0, 0), uv("noir", 0.15 + 0.08 * q[0], 0.05 + 0.3 * q[1])) for c, q in zip(bas, P)]])      # dessous du cadre, caché par le jade
    # doublure de jade
    Q = Fo.simplifier(Fo.AILE, 0.0012)
    Q, mq = Fo.decaler_contour(Q, -0.002)
    Qu, _ = Fo.decaler_contour(Q, 0.014)
    J.pleine([[(pt(q, x0), (-cote, 0, 0), uv(ile_j, *q)) for q in Q]])
    chant = [(pt(q, x0 + Fo.EP_JADE), nn(v), uv(ile_j, *o)) for q, v, o in zip(Q, mq, Qu)]
    fond = [(pt(q, x0 + Fo.EP_JADE + ENCASTRE), nn(v), uv(ile_j, *o)) for q, v, o in zip(Q, mq, Qu)]
    J.bande([(pt(q, x0), nn(v), uv(ile_j, *q)) for q, v in zip(Q, mq)], chant)
    J.bande(chant, fond)                                                                    # rentre dans le cadre laqué
    J.pleine([[(c[0], (cote, 0, 0), uv(ile_j, *q)) for c, q in zip(fond, Q)]])


def prisme(M, contour, sg, x0, x1, ile_haut, ile, enfonce=0.0):
    """bloc entre x0 et x1. Les faces tournées vers le chant ouvert (w+) prennent l'île « fond » (jade à points d'or)."""
    P = Z(contour, float)
    _, m = Fo.decaler_contour(P, 0.001)
    e = np.roll(P, -1, 0) - P
    aire = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    for i in range(len(P)):
        j = (i + 1) % len(P)
        n = norme((e[i][1], -e[i][0])) * (1 if aire > 0 else -1)
        N = (0, n[0], sg * n[1])
        haut = n[1] > 0.45
        mi = 0.5 * (P[i] + P[j])
        dans = (haut and Fo.dedans(Z([mi[0]]), Z([mi[1]]), P)[0] is not None)

        def u(q, x):
            return uv(ile_haut, q[0], x) if dans else uv(ile, 0.06 + abs(x) - enfonce, 0.02 + (q[0] + 0.6) * 0.2)
        M.face([((x0, P[i][0], sg * P[i][1]), N, u(P[i], x0)), ((x0, P[j][0], sg * P[j][1]), N, u(P[j], x0)),
                ((x1, P[j][0], sg * P[j][1]), N, u(P[j], x1)), ((x1, P[i][0], sg * P[i][1]), N, u(P[i], x1))])
    for x, s in ((x0, -1), (x1, 1)):
        M.pleine([[((x, q[0], sg * q[1]), (s, 0, 0), uv(ile, 0.05 + (q[0] + 0.6) * 0.25, 0.1 + q[1] * 0.25)) for q in P]])


# ------------------------------------------------------------------ VIS ET GOUPILLES (or)
def cercle(r, n, dep=0.0):
    return [(r * math.cos(dep + 2 * math.pi * i / n), r * math.sin(dep + 2 * math.pi * i / n)) for i in range(n)]


def vis(M, y, z, cote, x0, h, R, n=10, angle=30.0, fente=0.17, collerette=True):
    """tête ronde fendue : deux demi-lunes bombées sur une collerette. n = points par demi-lune."""
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    def pt(a, b, x):
        return (cote * x, y + a * ca - b * sa, z + a * sa + b * ca)

    def nn(a, b, x):
        return norme((cote * x, a * ca - b * sa, a * sa + b * ca))
    k = 0.054 / (R * 1.16)                          # la tête, quelle que soit sa taille, lit tout le disque de l'atlas
    ut = lambda a, b: uv("tete", a * k, b * k)
    if collerette:
        c0, c1 = cercle(R * 1.16, 2 * n), cercle(R * 1.16 - h * 0.22, 2 * n)
        hc = x0 + h * 0.30
        a = [(pt(*q, x0 - ENCASTRE), nn(*q, 0), uv("or", 0.02 + i * 0.01, 0.02 - 0.03 * (ENCASTRE - 0.002) / (h * 0.20 + 0.002))) for i, q in enumerate(c0)]
        b = [(pt(*q, hc - h * 0.10), nn(*q, 0.5), uv("or", 0.02 + i * 0.01, 0.05)) for i, q in enumerate(c0)]
        d = [(pt(*q, hc), nn(0, 0, 1), ut(*q)) for q in c1]
        M.bande(a, b)
        M.bande(b, d)
        M.pleine([d])
        M.pleine([[(c[0], nn(0, 0, -1), uv("or", 0.2, 0.2)) for c in a]])
        x0 = hc
    haut, h0 = x0 + h * 0.70, h                     # hauteurs visibles
    f = R * fente
    t0 = math.asin(f / R)
    for s in (1, -1):
        arc = [(R * math.cos(t), s * R * math.sin(t)) for t in np.linspace(t0, math.pi - t0, n)]
        r2 = R * 0.80
        t2 = math.asin(f / r2)
        arc2 = [(r2 * math.cos(t), s * r2 * math.sin(t)) for t in np.linspace(t2, math.pi - t2, n)]
        bas = [(pt(*q, x0), nn(*q, 0), uv("or", 0.02 + 0.01 * i, 0.10)) for i, q in enumerate(arc)]
        mil = [(pt(*q, haut - (h0 * 0.25)), nn(*q, 0.35), ut(*q)) for q in arc]
        top = [(pt(*q, haut), nn(*q, 3.0 * R), ut(*q)) for q in arc2]
        pied = [((c[0][0] - cote * ENCASTRE * 0.75, *c[0][1:]), c[1], c[2]) for c in bas] if collerette else bas      # rentre dans la collerette
        if collerette:
            M.bande(pied, bas, False)
        M.bande(bas, mil, False)
        M.bande(mil, top, False)
        M.pleine([[(c[0], nn(0, 0, 1), c[2]) for c in top]])
        M.pleine([[(c[0], nn(0, 0, -1), uv("or", 0.2, 0.2)) for c in pied]])
        for a, b in ((pied, bas), (bas, mil), (mil, top))[0 if collerette else 1:]:       # flanc de la fente
            q = [a[0], a[-1], b[-1], b[0]]
            M.face([(c[0], nn(0, -s, 0), uv("or", 0.2, 0.2)) for c in q])


def rondelle(M, y, z, x0, x1, R, n=16, v0=None):
    """cylindre d'or fermé entre x0 et x1 (ses bouts sont cachés dans les pièces voisines)"""
    c = cercle(R, n)
    v0 = x0 if v0 is None else v0                    # v0 : le bord du dessin (la partie enfoncée ne décale pas l'UV)
    M.bande([((x0, y + a, z + b), (0, a, b), uv("or", 0.02 + 0.25 * i / n, 0.15 + x0 - v0)) for i, (a, b) in enumerate(c)],
            [((x1, y + a, z + b), (0, a, b), uv("or", 0.02 + 0.25 * i / n, 0.15 + x1 - v0)) for i, (a, b) in enumerate(c)])
    for x, k in ((x0, -1), (x1, 1)):
        M.pleine([[((x, y + a, z + b), (k, 0, 0), uv("or", 0.2, 0.2)) for a, b in c]])


# ------------------------------------------------------------------ LAME
SOIE = 0.024                                       # la lame rentre d'autant dans le talon


def stations():
    a = list(np.linspace(Fo.Y_TALON + 0.004, -1.140, 2)) + list(np.linspace(-1.150, -1.260, 7)) + list(np.linspace(-1.320, -2.080, 13)) \
        + list(np.linspace(-2.120, -2.285, 6))
    return np.array(a)


def lame(M):
    """plat, biseaux et tranches : UN SEUL volume fermé, sommets partagés ; il finit 0,024 à l'intérieur du talon"""
    S = stations()
    ar, lf, ld, bf, bd, e = Fo.arete(S), Fo.ligne_fil(S), Fo.ligne_dos(S), Fo.fil(S), Fo.dos(S), Fo.epais(S)
    aff_f, aff_d = Fo.depart(S, -1.140, 0.10), Fo.depart(S, -1.165, 0.13)
    xl = e * Fo.CREUX                               # épaisseur aux lignes de biseau
    xf, xd = xl * (1 - aff_f) + 0.0022 * aff_f, xl * (1 - aff_d) + 0.0022 * aff_d
    tip = Z([0.0, *Fo.BOUT])
    L = lambda y, z: uv("lame", y, z)
    n = len(S)

    def nplan(p, q, r, cote):
        g = norme(np.cross(Z(q) - Z(p), Z(r) - Z(p)))
        return g if g[0] * cote > 0 else -g
    for c in (-1, 1):
        A = [(c * e[i], S[i], ar[i]) for i in range(n)]
        F = [(c * xl[i], S[i], lf[i]) for i in range(n)]
        D = [(c * xl[i], S[i], ld[i]) for i in range(n)]
        BF = [(c * xf[i], S[i], bf[i]) for i in range(n)]
        BD = [(c * xd[i], S[i], bd[i]) for i in range(n)]
        ta = (c * 0.0040, tip[1], tip[2])
        # normales lissées dans la longueur, nettes en travers : chaque pan est un plan qui file

        def lisse(U, V):
            q = [nplan(U[i], U[min(i + 1, n - 1)] if i + 1 < n else U[i - 1], V[i], c) for i in range(n)]
            return [norme(q[max(0, i - 1)] + q[i]) for i in range(n)]
        for (U, V) in ((A, F), (A, D)):
            N = lisse(U, V)
            for i in range(n - 1):
                M.face([(U[i], N[i], L(*U[i][1:])), (U[i + 1], N[i + 1], L(*U[i + 1][1:])), (V[i + 1], N[i + 1], L(*V[i + 1][1:])), (V[i], N[i], L(*V[i][1:]))])
            M.face([(U[-1], N[-1], L(*U[-1][1:])), (ta, N[-1], L(*ta[1:])), (V[-1], N[-1], L(*V[-1][1:]))])
        for (U, V, l, j0) in ((F, BF, Fo.l_fil(S), 0), (D, BD, Fo.l_dos(S), 0)):
            k = [i for i in range(n) if l[i] > 1e-4]
            j0 = max(0, k[0] - 1)
            N = []
            for i in range(n):
                i2 = min(i + 1, n - 1)
                q = U[i2] if i2 != i else U[i - 1]
                N.append(nplan(U[i], q, V[i], c) if l[i] > 1e-4 else Z([c, 0, 0.0]))
            N = [norme(N[max(j0, i - 1)] * (l[max(j0, i - 1)] > 1e-4) + N[i]) if i > j0 else N[i] for i in range(n)]
            N[j0] = N[k[0]]
            for i in range(j0, n - 1):
                M.face([(U[i], N[i], L(*U[i][1:])), (U[i + 1], N[i + 1], L(*U[i + 1][1:])), (V[i + 1], N[i + 1], L(*V[i + 1][1:])), (V[i], N[i], L(*V[i][1:]))])
            M.face([(U[-1], N[-1], L(*U[-1][1:])), (ta, N[-1], L(*ta[1:])), (V[-1], N[-1], L(*V[-1][1:]))])
    # tranches : le fil et le dos (0,004 d'épaisseur, il brille), pleine épaisseur au ricasso
    for (b, x, s) in ((bf, xf, -1), (bd, xd, 1)):
        for i in range(n - 1):
            v = norme((0, -(b[i + 1] - b[i]), (S[i + 1] - S[i]))) * 1.0
            v = v if v[2] * s > 0 else -v
            M.face([((q * x[k], S[k], b[k]), v, uv("acier", 0.05 + 0.4 * (S[k] + 2.4), 0.10 + q * x[k])) for q, k in ((-1, i), (1, i), (1, i + 1), (-1, i + 1))])
        i = n - 1
        v = norme((0, -0.5, s))
        M.face([((-x[i], S[i], b[i]), v, uv("acier", 0.1, 0.1)), ((x[i], S[i], b[i]), v, uv("acier", 0.1, 0.12)), ((0.004, *Fo.BOUT), v, uv("acier", 0.14, 0.11)),
                 ((-0.004, *Fo.BOUT), v, uv("acier", 0.14, 0.10))])
    # la soie : la section du départ, resserrée, file à l'intérieur du talon et s'y ferme (aucune jointure bord à bord)
    k = 0.80
    o = [(-e[0], ar[0]), (-xl[0], lf[0]), (xl[0], lf[0]), (e[0], ar[0]), (xl[0], ld[0]), (-xl[0], ld[0])]
    y1 = Fo.Y_TALON + SOIE
    dedans = [(x * k, ar[0] + (z - ar[0]) * k) for x, z in o]
    n2 = [norme((x / e[0], 0, 2 * (z - ar[0]) / (ld[0] - lf[0]))) for x, z in o]
    M.bande([((x, S[0], z), v, uv("acier", 0.3, 0.2 + 0.2 * z)) for (x, z), v in zip(o, n2)],
            [((x, y1, z), v, uv("acier", 0.32, 0.2 + 0.2 * z)) for (x, z), v in zip(dedans, n2)])
    M.pleine([[((x, y1, z), (0, 1, 0), uv("acier", 0.3 + x, 0.2 + 0.2 * z)) for x, z in dedans]])
    return S


def talon(M):
    """le talon : deux oreilles rondes autour des pivots, une encoche avant la lame, l'anneau d'or incrusté (peint)"""
    R = 0.056
    y0 = Fo.Y_TALON
    arcA = [(Fo.PA[0] + R * math.cos(math.radians(a)), Fo.PA[1] + R * math.sin(math.radians(a))) for a in np.linspace(128, 0, 9)]
    arcB = [(Fo.PB[0] + R * math.cos(math.radians(a)), Fo.PB[1] + R * math.sin(math.radians(a))) for a in np.linspace(0, -118, 9)]
    C = [(y0, float(Fo.dos(y0)))] + [(-1.075, 0.092), (-1.048, 0.098)] + arcA + [(-0.918, 0.035), (-0.906, 0.0), (-0.918, -0.035)] + arcB \
        + [(-1.040, -0.104), (-1.062, -0.098), (-1.082, -0.106)] + [(y0, float(Fo.fil(y0)))]
    C = Z(C)
    Ci, m = Fo.decaler_contour(C, -0.006)
    Ci[0], Ci[-1] = (y0, C[0][1] - 0.006), (y0, C[-1][1] + 0.006)
    e = Fo.X_LAME
    z0 = float(Fo.arete(y0))
    for c in (-1, 1):
        # face : même profil que le plat en y0 (l'arête au milieu), puis plane. On coupe en deux par l'arête.
        f = [((c * e, q[0], q[1]), (c, 0, 0), uv("lame", *q)) for q in Ci]
        ch = [((c * (e - 0.006), q[0], q[1]), norme((0.15 * c, v[0], v[1])), uv("lame", *q)) for q, v in zip(C, m)]
        M.pleine([f])
        M.bande(f, ch, False)
    ha = [((-(e - 0.006), q[0], q[1]), (0, v[0], v[1]), uv("acier", 0.1 + 0.05 * i, 0.10)) for i, (q, v) in enumerate(zip(C, m))]
    hb = [(((e - 0.006), q[0], q[1]), (0, v[0], v[1]), uv("acier", 0.1 + 0.05 * i, 0.12)) for i, (q, v) in enumerate(zip(C, m))]
    ha = [(p, n, uv("acier", 0.02 + 0.5 * (i / len(C)), 0.10)) for i, (p, n, _) in enumerate(ha)]
    hb = [(p, n, uv("acier", 0.02 + 0.5 * (i / len(C)), 0.14)) for i, (p, n, _) in enumerate(hb)]
    M.bande(ha, hb, False)
    # face avant (petite marche au départ du plat, qui est creusé vers les bords)
    M.pleine([[((x, y0, zz), (0, -1, 0), uv("acier", 0.3 + x, 0.2 + 0.2 * zz)) for x, zz in
               ((-e, C[0][1] - 0.006), (-e + 0.006, C[0][1]), (e - 0.006, C[0][1]), (e, C[0][1] - 0.006), (e, C[-1][1] + 0.006), (e - 0.006, C[-1][1]),
                (-e + 0.006, C[-1][1]), (-e, C[-1][1] + 0.006))]])


# ------------------------------------------------------------------ ENTRETOISES (repère de l'aile : y, w)
# Le pont de queue de A : la seule zone que ni B ouvert, ni B fermé, ni la lame n'occupent.
PONT_A = [(0.318, 0.086), (0.345, 0.076), (0.405, 0.076), (0.418, 0.090), (0.400, 0.118), (0.366, 0.142), (0.338, 0.126)]
# L'échine de jade de A : mince (|x| < 0,028), entre B et le dos de la lame rentrée ; elle tient au pont et à la goupille.
ECHINE = [(-0.300, 0.026), (-0.220, 0.028), (-0.150, 0.041), (0.000, 0.054), (0.150, 0.068), (0.330, 0.082), (0.350, 0.110), (0.300, 0.120),
          (0.200, 0.106), (0.080, 0.088), (-0.050, 0.066), (-0.160, 0.054), (-0.240, 0.046), (-0.300, 0.038)]
GOUPILLE, VIS_A, VIS_B = Fo.GOUPILLE, Fo.VIS_A, Fo.VIS_B
R_GOUPILLE = 0.0108
# La portée du pivot A : elle rentre de 0,003 dans le talon. Même axe que la rotation de la lame : elle y tourne sur place, sans rien heurter.
PORTEE_X, PORTEE_R = Fo.X_LAME - 0.003, 0.050
ENTRE_B = [(-0.120, -0.022), (-0.040, -0.031), (0.080, -0.042), (0.250, -0.050), (0.420, -0.047), (0.462, -0.012), (0.440, 0.050), (0.395, 0.112),
           (0.374, 0.110), (0.372, 0.050), (0.330, 0.086), (0.200, 0.066), (0.100, 0.040), (0.000, 0.016), (-0.070, 0.000), (-0.120, -0.008)]


def construire(mat):
    """[(nom, maillage)] dans l'ordre du montage"""
    M = {n: Maille() for g in GROUPES.values() for n in g}
    lame(M["Teinte_Lame"])
    talon(M["Corps_Talon"])
    for c in (-1, 1):
        flasque(M["Corps_MancheA"], M["Corps_JadeA"], "aileA", "jadeA", 1, *Fo.X_A, c)
        flasque(M["Corps_MancheB"], M["Corps_JadeB"], "aileB", "jadeB", -1, *Fo.X_B, c)
    prisme(M["Corps_JadeA"], PONT_A, 1, -Fo.X_A[0] - ENCASTRE, Fo.X_A[0] + ENCASTRE, "fondA", "jade", ENCASTRE - 0.001)
    prisme(M["Corps_JadeA"], ECHINE, 1, -0.027, 0.027, "fondA", "jade")
    prisme(M["Corps_JadeB"], ENTRE_B, -1, -Fo.X_B[0] - ENCASTRE, Fo.X_B[0] + ENCASTRE, "fondB", "jade", ENCASTRE - 0.001)
    V = M["Corps_PivotA"]
    for c in (-1, 1):
        vis(V, *Fo.PA, c, Fo.X_A[1], 0.018, 0.0365, 12, 28)
        vis(V, *VIS_A[:2], c, Fo.X_A[1], 0.009, VIS_A[2], 5, -20, 0.2)
        vis(V, *GOUPILLE[:2], c, Fo.X_A[1], 0.009, GOUPILLE[2], 5, 70, 0.2)
        rondelle(V, *Fo.PA, *sorted((c * PORTEE_X, c * (Fo.X_A[0] + ENCASTRE))), PORTEE_R, 16, 0.0305 if c > 0 else -Fo.X_A[0] - 0.001)
    rondelle(V, *GOUPILLE[:2], -Fo.X_A[0] - ENCASTRE, Fo.X_A[0] + ENCASTRE, R_GOUPILLE, 8, -Fo.X_A[0] - 0.001)
    V = M["Corps_PivotB"]
    for c in (-1, 1):
        vis(V, *Fo.PB, c, Fo.X_B[1], 0.018, 0.0365, 12, 28)
        for (y, w, r) in VIS_B:
            vis(V, y, -w, c, Fo.X_B[1] - 0.004, 0.009, r, 5, 15, 0.2, False)
    ordre = ["Teinte_Lame", "Corps_Talon", "Corps_JadeA", "Corps_MancheA", "Corps_JadeB", "Corps_MancheB", "Corps_PivotA", "Corps_PivotB"]
    return [(n, M[n].objet(n, mat)) for n in ordre]


# ------------------------------------------------------------------ MATIÈRE
def matiere(nom="Monarch_PBR", force_emission=0.35):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc):
        t = n.new("ShaderNodeTexImage")
        f = os.path.join(ICI, "Monarch_%s.png" % suf)
        if os.path.exists(f):
            t.image = bpy.data.images.load(f, check_existing=True)
            t.image.reload()
            t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t.outputs[0]
    l.new(tex("Couleur", False), b.inputs["Base Color"])
    l.new(tex("Metal", True), b.inputs["Metallic"])
    l.new(tex("Rugosite", True), b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True), nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    # lueur : masque x teinte (orange ; vert sur le jade). Dans Roblox, une teinte par pièce (voir fiche.json).
    teinte = n.new("ShaderNodeAttribute")
    teinte.attribute_type, teinte.attribute_name = "OBJECT", "teinte_lueur"
    mx = n.new("ShaderNodeVectorMath")
    mx.operation = "MULTIPLY"
    l.new(tex("Emissif", True), mx.inputs[0])
    l.new(teinte.outputs["Color"], mx.inputs[1])
    l.new(mx.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    return m


def lin(c):
    return tuple(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)


LUEUR = {"ambre": ((235, 118, 20), 0.50), "jade": ((60, 196, 140), 0.45)}


def teinter(o):
    c, f = LUEUR["jade" if "Jade" in o.name else "ambre"]
    o["teinte_lueur"] = [v * f for v in lin(c)]


# ------------------------------------------------------------------ SCÈNE
def collection():
    s = bpy.context.scene
    c = bpy.data.collections.get(COLLECTION) or bpy.data.collections.new(COLLECTION)
    if c.name not in s.collection.children:
        s.collection.children.link(c)
    for o in list(c.objects):
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(me, bpy.types.Mesh) and me.users == 0:
            bpy.data.meshes.remove(me)
    return c


def montrer(pause=0.35):
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass


def cube(nom, p, c=0.02):
    h = c / 2
    v = [(p[0] + a * h, p[1] + b * h, p[2] + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.uv_layers.new(name="UVMap")
    return me


def monter():
    if not EN_DIRECT:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    C = collection()
    mat = matiere("SIX_Monarch_PBR" if EN_DIRECT else "Monarch_PBR")
    objs = {}
    for nom, me in construire(mat):
        o = bpy.data.objects.new(nom, me)
        C.objects.link(o)
        teinter(o)
        objs[nom] = o
        montrer()
    for nom, p in REPERES.items():
        o = bpy.data.objects.new("Marqueur_" + nom, cube("Marqueur_" + nom, p))
        C.objects.link(o)
        o.hide_render = True
        o.display_type = "WIRE"
        objs[o.name] = o
        if EN_DIRECT:
            o.hide_set(True)
    return objs


# ------------------------------------------------------------------ POSES (les mêmes axes que fiche.json)
def pivot(p, axe, deg):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-p)


def matrices(L=0.0, B=0.0, Av=0.0, Ro=0.0):
    A = Matrix.Translation((-Av, 0, 0)) @ pivot((0, -0.98, 0), (0, 1, 0), Ro)
    la = A @ pivot((0, *Fo.PA), (-1, 0, 0), L)
    return {"Roulis": A, "Lame": la, "MancheB": la @ pivot((0, *Fo.PB), (-1, 0, 0), B)}


# ------------------------------------------------------------------ VÉRIFICATION
def fentes(objs, noms, zone, dirs, pas=0.002, secousse=0.0, taille=30):
    """Des rayons traversent les pièces au repos. Une fente = une tache de fond ENFERMÉE dans la silhouette, de moins de `taille` rayons
    (les vraies fenêtres, comme l'espace entre les ailes, sont bien plus grandes). secousse : chaque pièce est décalée au hasard d'autant,
    comme le ferait un arrondi à l'import. -> (fentes, rayons, où)"""
    rng = np.random.default_rng(7)
    v, f = [], []
    for n in noms:
        me = objs[n].data
        me.calc_loop_triangles()
        d, q = len(v), rng.normal(size=3)
        q = Vector(q / np.linalg.norm(q) * secousse)
        v += [objs[n].matrix_world @ x.co + q for x in me.vertices]
        f += [tuple(d + i for i in t.vertices) for t in me.loop_triangles]
    t = BVHTree.FromPolygons(v, f, all_triangles=True)
    (y0, y1), (z0, z1) = zone
    ys, zs = np.arange(y0, y1, pas), np.arange(z0, z1, pas)
    tot, ou = 0, []
    for d in dirs:
        d = Vector(d).normalized()
        vide = Z([[t.ray_cast(Vector((0, y, z)) - d * 3, d)[0] is None for z in zs] for y in ys])
        tot += vide.size
        dehors = np.zeros_like(vide)
        dehors[[0, -1], :], dehors[:, [0, -1]] = vide[[0, -1], :], vide[:, [0, -1]]
        while True:
            g = dehors.copy()
            g[1:] |= dehors[:-1]; g[:-1] |= dehors[1:]; g[:, 1:] |= dehors[:, :-1]; g[:, :-1] |= dehors[:, 1:]
            g &= vide
            if (g == dehors).all():
                break
            dehors = g
        reste = {tuple(k) for k in np.argwhere(vide & ~dehors)}
        while reste:
            pile = [reste.pop()]
            tache = list(pile)
            while pile:
                i, j = pile.pop()
                for k in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if k in reste:
                        reste.remove(k); pile.append(k); tache.append(k)
            if len(tache) < taille:
                ou.append((round(float(ys[tache[0][0]]), 3), round(float(zs[tache[0][1]]), 3)))
    return len(ou), tot, ou


def portee(p):
    """ce triangle appartient-il à la portée du pivot A (cylindre d'or, même axe que la rotation de la lame) ?"""
    return all(math.hypot(q[1] - Fo.PA[0], q[2] - Fo.PA[1]) < PORTEE_R + 1e-4 and PORTEE_X - 1e-4 < abs(q[0]) < Fo.X_A[0] + ENCASTRE + 1e-4 for q in p)


def verifier(objs, pas=2):
    t0 = time.time()
    geo = {}
    for g, noms in GROUPES.items():
        v, f, qui = [], [], []
        for n in noms:
            me = objs[n].data
            d = len(v)
            v += [x.co.copy() for x in me.vertices]
            me.calc_loop_triangles()
            f += [tuple(d + i for i in t.vertices) for t in me.loop_triangles]
            qui += [n] * len(me.loop_triangles)
        geo[g] = (v, f, qui)

    def arbre(g, M):
        v, f, _ = geo[g]
        return BVHTree.FromPolygons([M @ p for p in v], f, all_triangles=True)
    fixe = arbre("Roulis", Matrix.Identity(4))
    v, f, qui = geo["Roulis"]
    axe = {i for i, t in enumerate(f) if qui[i] == "Corps_PivotA" and portee([v[k] for k in t])}
    fautes = {}

    def note(g1, g2, etat, paires):
        for a, b in paires:
            if g1 == "Roulis" and a in axe and geo[g2][2][b] == "Corps_Talon":
                continue                                 # la portée tourne sur place dans le talon : même axe, aucun heurt
            k = (geo[g1][2][a], geo[g2][2][b])
            fautes.setdefault(k, []).append(etat)
    ang = list(range(0, 181, pas))
    lame_seule = arbre("Lame", Matrix.Identity(4))
    for L in range(0, 181):
        note("Roulis", "Lame", (L, "-"), fixe.overlap(arbre("Lame", matrices(L)["Lame"])))
    for B in range(0, 181):
        note("Lame", "MancheB", ("-", B), lame_seule.overlap(arbre("MancheB", pivot((0, *Fo.PB), (-1, 0, 0), B))))
    # témoin : le contrôle voit-il un vrai contact ? lame décalée de 0,010 en épaisseur, fermée dans B
    temoin = len(lame_seule.overlap(arbre("MancheB", Matrix.Translation((0.010, 0, 0)) @ pivot((0, *Fo.PB), (-1, 0, 0), 180))))
    n = 0
    for L in ang:
        for B in ang:
            n += 1
            note("Roulis", "MancheB", (L, B), fixe.overlap(arbre("MancheB", matrices(L, B)["MancheB"])))
    # jeu minimal en largeur : distance entre les groupes sur une grille plus lâche
    jeu = {}
    sans_axe = BVHTree.FromPolygons(v, [t for i, t in enumerate(f) if i not in axe], all_triangles=True)
    for (g1, g2) in (("Roulis", "Lame"), ("Lame", "MancheB"), ("Roulis", "MancheB")):
        d = (9.0, None)
        for L in range(0, 181, 15):
            for B in range(0, 181, 15):
                m = matrices(L, B)
                R = m[g1].inverted() @ m[g2]
                t = sans_axe if g1 == "Roulis" else lame_seule
                for p in geo[g2][0][::3]:
                    r = t.find_nearest(R @ p, d[0])
                    if r[3] is not None and r[3] < d[0]:
                        d = (r[3], (L, B))
        jeu[g1 + " / " + g2] = d
    print("  vérification : %d fautes, %.0f s" % (len(fautes), time.time() - t0))
    return fautes, jeu, n, temoin


def triangles(objs):
    r = {}
    for g in GROUPES.values():
        for n in g:
            objs[n].data.calc_loop_triangles()
            r[n] = len(objs[n].data.loop_triangles)
    return r


# ------------------------------------------------------------------ EXPORT
def exporter(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs["Teinte_Lame"]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=True, path_mode="STRIP")
    print("EXPORT :", FBX, os.path.getsize(FBX), "octets")


MESURE = r'''
import bpy, json, collections
def ouvertes(me):
    n = collections.Counter(me.loops[i].edge_index for p in me.polygons for i in p.loop_indices); chef = list(range(len(me.vertices)))
    def tete(i):
        while chef[i] != i: chef[i] = chef[chef[i]]; i = chef[i]
        return i
    for e in me.edges: chef[tete(e.vertices[0])] = tete(e.vertices[1])
    return [sum(n[i] != 2 for i in range(len(me.edges))), len(me.edges), len({tete(i) for i in range(len(chef))})]
r = {}
for k, f in (("classic", %r), ("monarch", %r)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); bpy.context.view_layer.update(); d = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        p = [o.matrix_world @ v.co for v in o.data.vertices]; o.data.calc_loop_triangles()
        d[o.name] = {"min": [min(q[i] for q in p) for i in range(3)], "max": [max(q[i] for q in p) for i in range(3)], "tris": len(o.data.loop_triangles), "ouvertes": ouvertes(o.data), "uv": [u.name for u in o.data.uv_layers]}
    r[k] = d
print("MESURE_JSON" + json.dumps(r))
'''


def mesurer():
    """réimporte le Classic et ce couteau dans un Blender à part"""
    p = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-expr", MESURE % (os.path.join(ICI, "..", "..", "Knife.fbx"), FBX)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    for l in p.stdout.splitlines():
        if l.startswith("MESURE_JSON"):
            return json.loads(l[11:])
    raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])


def fiche(mes, tri):
    m = mes["monarch"]
    centre = lambda d: [round((a + b) / 2, 5) for a, b in zip(d["min"], d["max"])]
    dim = lambda d: [round(b - a, 5) for a, b in zip(d["min"], d["max"])]
    f = {
        "id": "Monarch", "nom_affiche": "WINGBEAT", "modele": "KnifeMesh_Monarch", "fbx": "Knife_Monarch.fbx",
        "pose_exportee": "ouvert, prêt à frapper : toutes les articulations à 0",
        "repere": "Blender du modèle, comme blender/Knife.fbx : -y la pointe, z+ le bas de l'écran, x- vers l'oeil. Outil Roblox = (-x, z, y).",
        "groupes": GROUPES,
        "articulations": [
            {"nom": "Avance", "parent": None, "type": "glisse", "axe": [0, -0.98, 0], "direction": [-1, 0, 0], "direction_outil": "Vector3.xAxis", "min": 0, "max": 0.85},
            {"nom": "Roulis", "parent": "Avance", "type": "pivot", "axe": [0, -0.98, 0], "direction": [0, 1, 0], "direction_outil": "Vector3.zAxis", "min": -360, "max": 360},
            {"nom": "Lame", "parent": "Roulis", "type": "pivot", "axe": [0, *Fo.PA], "direction": [-1, 0, 0], "direction_outil": "Vector3.xAxis", "min": 0, "max": 180},
            {"nom": "MancheB", "parent": "Lame", "type": "pivot", "axe": [0, *Fo.PB], "direction": [-1, 0, 0], "direction_outil": "Vector3.xAxis", "min": 0, "max": 180}],
        "sens": "angle + = sens inverse des aiguilles d'une montre à l'écran ; 0 = ouvert, 180 = fermé",
        "reperes": {n: centre(d) for n, d in sorted(m.items()) if n.startswith("Marqueur")},
        "ecart_reperes_classic": {k: round(max(abs(a - b) for a, b in zip(centre(m["Marqueur_" + k]), centre(mes["classic"]["Marqueur_" + k]))), 6) for k in ("Prise", "Haut", "Bout")},
        "lame": {"centre": centre(m["Teinte_Lame"]), "taille": dim(m["Teinte_Lame"])},
        "pieces": {n: {"triangles": tri[n], "centre": centre(m[n]), "taille": dim(m[n])} for g in GROUPES.values() for n in g},
        "triangles": sum(tri.values()),
        "textures": {"taille": Pe.RES, "couleur": "Monarch_Couleur.png", "metal": "Monarch_Metal.png", "rugosite": "Monarch_Rugosite.png", "normale": "Monarch_Normale.png",
                     "emissif": "Monarch_Emissif.png"},
        "emissif": {"carte": "masque gris : blanc = brille", "teinte": list(LUEUR["ambre"][0]), "force": LUEUR["ambre"][1],
                    "par_piece": {n: {"teinte": list(LUEUR["jade"][0]), "force": LUEUR["jade"][1]} for n in ("Corps_JadeA", "Corps_JadeB")},
                    "note": "une SurfaceAppearance par pièce, mêmes images ; seule la teinte de la lueur change sur le jade. Sans lueur, le couteau reste juste."},
    }
    with open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(f, h, ensure_ascii=False, indent=1)
    return f


def rapport(fautes, jeu, n, temoin, tri, mes, f, objs):
    m = mes["monarch"]
    L = ["WINGBEAT (Monarch) : vérification écrite par build_monarch.py le %s" % time.strftime("%Y-%m-%d %H:%M"), "",
         "1. TRIANGLES PAR PIÈCE (repères exclus)"]
    L += ["   %-16s %5d" % (k, v) for k, v in tri.items()]
    L += ["   %-16s %5d   (budget 5 000 à 12 000, aucune pièce au-dessus de 6 000)" % ("TOTAL", sum(tri.values())), "",
          "2. RIEN NE SE TRAVERSE : triangles qui se coupent entre les trois groupes (Manche A fixe, Lame, Manche B)",
          "   Lame : tous les degrés de 0 à 180 contre le Manche A ; Manche B : tous les degrés de 0 à 180 contre la lame ;",
          "   Manche B contre Manche A : %d combinaisons (Lame 0 à 180 x MancheB 0 à 180, tous les 2 degrés)." % n]
    if fautes:
        for (a, b), e in fautes.items():
            L.append("   ERREUR %s / %s : %d cas, par exemple %s" % (a, b, len(e), e[:3]))
    else:
        L.append("   Résultat : 0 triangle en contact, sur toute la course des deux pivots.")
    L.append("   Témoin (B décalé exprès de 0,010 en largeur) : %d triangles en contact trouvés, donc le contrôle voit bien les contacts." % temoin)
    L += ["   Jeu le plus petit mesuré (sommets, tous les 15 degrés) :"] + ["     %-20s %.4f stud en %s" % (k, d[0], d[1]) for k, d in jeu.items()]
    L += ["   (La portée du pivot A rentre exprès de 0,003 dans le talon : même axe que la rotation, elle y tourne sur place. Elle est comptée à part.)"]
    L += ["", "3. VOLUMES FERMÉS : arêtes qui n'ont pas exactement deux faces (0 = pièce étanche), dans le FBX réimporté"]
    for k in tri:
        o, t, v = m[k]["ouvertes"]
        L.append("   %-16s %d arête ouverte sur %d, %d volume%s%s" % (k, o, t, v, "s" if v > 1 else "", "   <- la lame : un seul maillage soudé" if k == "Teinte_Lame" and not o and v == 1 else ("   ERREUR" if o else "")))
    vues = [(1, 0, 0), (-1, 0, 0), (1, .25, 0), (1, -.25, 0), (1, 0, .3), (1, 0, -.3), (-1, .3, .3), (-1, -.3, -.3)]
    ici = ((-2.32, -0.88), (-0.24, 0.21))
    a = fentes(objs, GROUPES["Lame"], ici, vues)
    a2 = fentes(objs, GROUPES["Lame"], ici, vues, secousse=0.0015)
    b = fentes(objs, [x for g in GROUPES.values() for x in g], ((-2.32, 0.52), (-0.46, 0.46)), vues[:2] + vues[4:6], 0.003, taille=12)
    L += ["   Fentes (taches de fond enfermées dans la silhouette, 8 directions) : lame et talon %d sur %d rayons ; pièces décalées exprès de 0,0015 : %d ;" % (a[0], a[1], a2[0]),
          "   couteau entier %d sur %d rayons (4 directions).%s" % (b[0], b[1], (" Où : %s" % (a[2] + a2[2] + b[2])[:12]) if a[0] + a2[0] + b[0] else "")]
    L += ["", "4. REPÈRES, FBX réimporté dans un Blender à part (écart maximal avec blender/Knife.fbx)"]
    L += ["   Marqueur_%-6s %.6f" % (k, v) for k, v in f["ecart_reperes_classic"].items()]
    lb = m["Teinte_Lame"]
    L += ["   Pointe visible en y = %.4f (Marqueur_Bout : %.4f)" % (lb["min"][1], f["reperes"]["Marqueur_Bout"][1]), "",
          "5. PIÈCES DU FBX : " + ", ".join(sorted(m)), "   UV : " + ("une seule carte UVMap partout" if all(d["uv"] == ["UVMap"] for d in m.values()) else "ERREUR : " + str({k: d["uv"] for k, d in m.items()}))]
    with open(os.path.join(ICI, "verification.txt"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("\n".join(L))


# ------------------------------------------------------------------ PROGRAMME
if __name__ == "__main__":
    etapes = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv and not EN_DIRECT else set()
    if EN_DIRECT:
        O = monter()
        print("WINGBEAT (en direct) : %d triangles" % sum(triangles(O).values()))
    else:
        if not etapes or "textures" in etapes:
            Pe.peindre()
        if not etapes or "modele" in etapes:
            O = monter()
            tri = triangles(O)
            print(tri, sum(tri.values()))
            exporter(O)
            fa, je, n, te = verifier(O)
            me = mesurer()
            rapport(fa, je, n, te, tri, me, fiche(me, tri), O)
            bpy.context.preferences.filepaths.save_version = 0
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, "Monarch.blend"), compress=True, relative_remap=True)
