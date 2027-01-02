# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau ANDROMEDA (MYTHIC ; « Andromeda » / « K_Andromeda ») : LE MODÈLE. Commande : docs/skins_v2/DIRECTION_ARTISTIQUE.md §2.
Un croissant taillé dans une lame d'acier, qui contient une galaxie ; un anneau d'or à deux orbites. Prise inversée, comme la capture du user.

Lancer :  bash blender/bundles/lancer_blender.sh <ce fichier> [-- etapes]
  étapes : modele (pièces, atlas, contrôles, FBX, fiche.json, verification.txt) ; cuire (ombres et arêtes vers _cache/) ; rien = les deux.
  Puis la peinture : python -I -B peindre_andromeda.py ; les rendus : rendre_andromeda.py.

Repère du modèle : blender/Knife.fbx (-y = pointe du Classic, prise en y = 0, z+ = bas de l'écran, x- = vers l'oeil, 1 unité = 1 stud).
Repère de dessin : (x, u, v) de formes_andromeda.py (x = -w) ; TENUE le pose dans le modèle. Chaque pièce est faite de volumes FERMÉS ;
la lame est UN SEUL maillage soudé ; deux pièces fixes voisines se rentrent dedans d'au moins 0,02.
"""
import bpy, os, sys, math, json, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_andromeda as Fo, outils_maille as Om
from outils_maille import Maille, PL, cache, plaque, norme
Z = np.array
FBX, CACHE = os.path.join(ICI, "Knife_Andromeda.fbx"), os.path.join(ICI, "_cache")
RES = Om.RES
ACIER, NUIT, OR, CONST, ORBITE, PLANETE, GALAXIE = range(7)                       # matières (lues par la peinture)
FIXES = ["Teinte_Lame", "Corps_Manche", "Corps_Anneau", "Corps_Collier", "Corps_Constellation"]
GROUPES = {"Anneau": FIXES, "Galaxie": ["Galaxie"], "Orbite": ["Anneau_Orbite"], "Planete": ["Planete"]}
PIECES = [n for g in GROUPES.values() for n in g]
L3 = lambda p: (-p[2], p[0], p[1])                                                # (u, v, w) -> (x, u, v)
# (x, u, v) -> modèle
R_ = np.stack([-Fo.BASE[2], Fo.BASE[0], Fo.BASE[1]])
MODELE = lambda p: Fo.CENTRE + np.asarray(p, float) @ R_
DIR = lambda d: np.asarray(d, float) @ R_
AXE_W, AXE_O = DIR((-1.0, 0, 0)), Fo.dir_modele(Fo.AXE_ORBITE)                    # sens + = inverse des aiguilles d'une montre, vu de l'oeil
C_DISQUE = MODELE((0, *Fo.DISQUE))
BOUT = (0.0, -2.30, -0.015778)
REPERES = {"Prise": (0, 0, 0), "Haut": (0, 0, 1), "Bout": BOUT, "AxeAnneau": Fo.CENTRE, "AxeGalaxie": C_DISQUE, "AxeOrbite": Fo.CENTRE, "AxePlanete": Fo.CENTRE,
           "Planete": Fo.vers_modele(Fo.sur_orbite(Z([Fo.A_PLANETE]))[0]), "Pointe": MODELE((0, *Fo.mediane(1.0)[0]))}


# ------------------------------------------------------------------ LES PIÈCES
def lame(M):
    """un seul volume soudé : fil, biseau, filet d'or en relief, fenêtre (4 centièmes plus bas), filet, dos ; sur l'oeil et sur l'autre face"""
    M.volume()
    s0, a = Fo.ENCOCHE[:2]
    e = Z([-1, -0.72, -0.48, -0.28, -0.14, -0.05, 0, 0.05, 0.14, 0.28, 0.48, 0.72, 1]) * a / Fo.L_LAME + s0
    S = np.concatenate([[0.0, 0.03], e, np.linspace(s0 + a / Fo.L_LAME + 0.016, 0.80, 26), np.linspace(0.815, 0.985, 12)])
    assert (np.diff(S) > 0.002).all()                                              # deux stations croisées = une lame repliée
    q, x, _, _ = Fo.lame_rangs(S)
    k = q.shape[1]
    P = np.stack([Fo.lame_point(S, q[:, j]) for j in range(k)], 1)                 # (stations, rangs, 2)
    pt = Fo.mediane(1.0)[0]
    U = lambda i, j: (S[i] * Fo.L_LAME, q[i, j] - Fo.LARGE(S[i]) / 2)
    d0 = len(M.f)
    liss = [1, 2, 3, 4, 5, 6, 6, 7, 8, 9, 10, 11]
    n = len(S)
    for j in range(k - 1):
        M.liss = liss[j]
        for i in range(n - 1):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            M.face([(-x[c_], *P[c_]) for c_ in c], [U(*c_) for c_ in c], "lame", ACIER)
        M.face([(-x[n - 1, j], *P[n - 1, j]), (0, *pt), (-x[n - 1, j + 1], *P[n - 1, j + 1])], [U(n - 1, j), (Fo.L_LAME, 0), U(n - 1, j + 1)], "lame", ACIER)
    # les tranches (jusqu'au plan x = 0) : le fil, le dos ; et le bout caché dans le collier
    for j, pl in ((0, "lame_fil"), (k - 1, "lame_dos")):
        M.liss = 20 + j
        for i in range(n - 1):
            M.face([(-x[i, j], *P[i, j]), (-x[i + 1, j], *P[i + 1, j]), (0, *P[i + 1, j]), (0, *P[i, j])],
                   [(S[i] * Fo.L_LAME, x[i, j]), (S[i + 1] * Fo.L_LAME, x[i + 1, j]), (S[i + 1] * Fo.L_LAME, 0), (S[i] * Fo.L_LAME, 0)], pl, ACIER, 0.7)
        M.face([(-x[n - 1, j], *P[n - 1, j]), (0, *pt), (0, *P[n - 1, j])], [(S[n - 1] * Fo.L_LAME, x[n - 1, j]), (Fo.L_LAME, 0), (S[n - 1] * Fo.L_LAME, 0)], pl, ACIER, 0.7)
    M.liss = -1
    f = [(0, *P[0, 0])] + [(-x[0, j], *P[0, j]) for j in range(k)] + [(0, *P[0, k - 1])]
    M.pleine([f], [cache(f)], "cache_0", ACIER, 0.2)
    M.miroir(d0, True)


def disque(M, nseg=36):
    """la galaxie qui tourne : une pièce de monnaie bombée qui traverse la lame ; son bord plonge sous le fond de la fenêtre"""
    M.volume()
    d0 = len(M.f)
    R, x0 = Fo.R_DISQUE, Fo.X_DISQUE
    prof = [(0.0, x0 + 0.0120), (0.36 * R, x0 + 0.0108), (0.68 * R, x0 + 0.0072), (0.90 * R, x0 + 0.0026), (R, x0 - 0.0016), (R * 1.0, 0.0)]
    A = np.linspace(0, 2 * math.pi, nseg + 1)
    pt = lambda r, x, a: (-x, Fo.DISQUE[0] + r * math.cos(a), Fo.DISQUE[1] + r * math.sin(a))
    uv = lambda r, a: (r * math.cos(a), r * math.sin(a))
    for i in range(nseg):
        a, b = A[i], A[(i + 1) % nseg]
        M.liss = 1
        M.face([pt(0, prof[0][1], 0), pt(*prof[1], a), pt(*prof[1], b)], [uv(0, 0), uv(prof[1][0], a), uv(prof[1][0], b)], "galaxie", GALAXIE)
        for p, q in zip(prof[1:-2], prof[2:-1]):
            M.face([pt(*p, a), pt(*q, a), pt(*q, b), pt(*p, b)], [uv(p[0], a), uv(q[0], a), uv(q[0], b), uv(p[0], b)], "galaxie", GALAXIE)
        M.liss = 2
        p, q = prof[-2:]
        f = [pt(*p, a), pt(*q, a), pt(*q, b), pt(*p, b)]
        M.face(f, cache(f), "cache_6", GALAXIE, 0.2)
    M.liss = -1
    M.miroir(d0, True)


def manche(M, ns=36, nt=12):
    M.volume()
    d0 = len(M.f)
    S = np.linspace(0, 1, ns + 1)
    T = np.linspace(0, math.pi, nt + 1)
    G = [Fo.peau(s, T) for s in S]
    for g in G:
        g[0, 0] = g[-1, 0] = 0.0
    m = Fo.peau(0.5, np.linspace(0, math.pi, 200))
    lt = np.interp(T, np.linspace(0, math.pi, 200), Fo.longueur(m))                # la hauteur dans l'atlas : l'arc d'une section moyenne
    M.liss = 1
    for i in range(ns):
        M.bande(G[i], G[i + 1], [(S[i] * Fo.L_MANCHE, v) for v in lt], [(S[i + 1] * Fo.L_MANCHE, v) for v in lt], "manche", NUIT)
    M.liss = -1
    for g in (G[0], G[-1]):
        M.pleine([list(g)], [cache(g)], "cache_1", NUIT, 0.2)
    M.miroir(d0, True)


def virole(M, nom, prof, axe, dens=1.0, nt=10, expo=0.80):
    """loft d'or le long d'un axe droit : axe(l) -> (centre, direction). prof = [(l, demi-hauteur, demi-épaisseur)]"""
    M.volume()
    d0 = len(M.f)
    T = np.linspace(0, math.pi, nt + 1)
    an, v, V = [], 0.0, []
    for i, (l, h, e) in enumerate(prof):
        c, t = axe(l)
        n = Z([-t[1], t[0]])
        cs = np.sign(np.cos(T)) * np.abs(np.cos(T)) ** expo
        sn = np.abs(np.sin(T)) ** expo
        sn[0] = sn[-1] = 0.0
        an.append([(-e * sn[k], *(c + n * h * cs[k])) for k in range(nt + 1)])
        if i:
            v += math.hypot(l - prof[i - 1][0], max(abs(h - prof[i - 1][1]), abs(e - prof[i - 1][2])))
        V.append(v)
    Hm = max(p[1] for p in prof)
    w = np.linspace(0, 2.4 * Hm, nt + 1)
    for a, b, va, vb in zip(an, an[1:], V, V[1:]):
        M.bande(a, b, [(va, k) for k in w], [(vb, k) for k in w], nom, OR, False, dens)
    for g in (an[0], an[-1]):
        M.pleine([g], [cache(g)], "cache_2", OR, 0.2)
    M.miroir(d0, True)


def anneau(M, na=48):
    """la bague : deux gradins et le sillon de feu, sur les deux faces ; elle grossit vers le manche"""
    M.volume()
    d0 = len(M.f)
    pr = Fo.PROFIL_ANNEAU
    pr = [(pr[0][0] - 0.001, 0.0)] + pr + [(pr[-1][0] + 0.001, 0.0)]
    L = Fo.longueur(Z(pr))
    A = np.linspace(0, 2 * math.pi, na + 1)
    def pt(a, k):
        r, x = pr[k]
        r = r + float(Fo.anneau_bord(a)) * max(0.0, (r - 0.306) / 0.055)
        return (-x, r * math.cos(a), r * math.sin(a))
    for i in range(na):
        a, b, b2 = A[i], A[(i + 1) % na], A[i + 1]
        for k in range(len(pr) - 1):
            M.face([pt(a, k), pt(b, k), pt(b, k + 1), pt(a, k + 1)], [(0.33 * a, L[k]), (0.33 * b2, L[k]), (0.33 * b2, L[k + 1]), (0.33 * a, L[k + 1])], "anneau", OR)
    M.miroir(d0, True)


def tore(M, nom, mat, R, sec, e1, e2, n_, na, c=(0, 0, 0), dens=1.0):
    """anneau de section libre : sec = [(dr, h)] dans le plan (rayon, axe) ; e1, e2, n_ en (u, v, w)"""
    M.volume()
    A = np.linspace(0, 2 * math.pi, na + 1)
    L = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(sec, sec[1:] + sec[:1])])])
    pt = lambda a, k: L3(Z(c) + (R + sec[k][0]) * (math.cos(a) * e1 + math.sin(a) * e2) + sec[k][1] * n_)
    m = len(sec)
    for i in range(na):
        a, b = A[i], A[(i + 1) % na]
        for k in range(m):
            M.face([pt(a, k), pt(b, k), pt(b, (k + 1) % m), pt(a, (k + 1) % m)], [(R * a, L[k]), (R * A[i + 1], L[k]), (R * A[i + 1], L[k + 1]), (R * a, L[k + 1])], nom, mat, dens)


def boule(M, nom, mat, c, R, pole, e1, nu=14, nv=9, dens=1.0):
    """sphère : pole, e1 en (u, v, w)"""
    M.volume()
    e2 = np.cross(pole, e1)
    f = lambda i, j: (lambda a, t: L3(Z(c) + R * (math.sin(t) * (math.cos(a) * e1 + math.sin(a) * e2) + math.cos(t) * pole)))(2 * math.pi * (i % nu) / nu, math.pi * j / nv)
    uv = lambda i, j: (R * 2 * math.pi * i / nu, R * math.pi * j / nv)
    for i in range(nu):
        for j in range(nv):
            c_ = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if j == 0:
                c_ = c_[1:]
                c_[0] = (i, 0)
                c_ = [(i, 0), (i + 1, 1), (i, 1)]
            elif j == nv - 1:
                c_ = [(i, j), (i + 1, j), (i, nv)]
            M.face([f(*k) for k in c_], [uv(*k) for k in c_], nom, mat, dens)


def orbite(M):
    e1, e2, n = Fo.repere_orbite()
    l, h = Fo.LARGE_ORBITE, Fo.EPAIS_ORBITE
    tore(M, "orbite", ORBITE, Fo.R_ORBITE, [(-l, 0.25 * h), (-0.55 * l, h), (0.55 * l, h), (l, 0.25 * h), (l, -0.25 * h), (0.55 * l, -h), (-0.55 * l, -h), (-l, -0.25 * h)], e1, e2, n, 44)
    for k in range(3):                                                             # trois perles : on voit l'anneau tourner
        a = math.radians(Fo.A_PLANETE + 60 + 120 * k)
        d = math.cos(a) * e1 + math.sin(a) * e2
        boule(M, "perle%d" % k, ORBITE, Fo.R_ORBITE * d, 0.0335, n, d, 8, 6, 0.8)


def planete(M):
    e1, e2, n = Fo.repere_orbite()
    a = math.radians(Fo.A_PLANETE)
    d, t = math.cos(a) * e1 + math.sin(a) * e2, -math.sin(a) * e1 + math.cos(a) * e2
    c = Fo.R_ORBITE * d
    pole = norme(0.66 * Z([0, 1.0, 0]) + 0.68 * Z([0, 0, 1.0]) + 0.34 * Z([1.0, 0, 0]))         # elle penche, comme Saturne : son anneau se voit de l'oeil
    a1 = norme(np.cross(pole, (0.2, 0, 1.0)))
    boule(M, "planete", PLANETE, c, Fo.R_PLANETE, pole, a1, 16, 10, 1.5)
    r = Fo.R_PLANETE
    tore(M, "planete_anneau", ORBITE, 1.50 * r, [(-0.24 * r, 0.0), (-0.10 * r, 0.0075), (0.14 * r, 0.0075), (0.26 * r, 0.0), (0.14 * r, -0.0075), (-0.10 * r, -0.0075)], a1, np.cross(pole, a1), pole, 22, c, 0.9)
    return c


def constellation(M):
    """les étoiles : des clous d'or bombés ; les traits : du fil d'or incrusté. Une moitié, et son miroir."""
    d0 = len(M.f)
    for k, (s, b, r) in enumerate(Fo.ETOILES):
        p, n = Fo.peau_normale(s, b)
        a = norme(np.cross(n, (1.0, 0.2, 0.1)))
        c = np.cross(n, a)
        M.volume()
        ns = 9 if r > 0.025 else 7
        pr = [(1.0, -0.024), (1.0, 0.0035), (0.84, 0.0110), (0.46, 0.0170)]
        an = [[tuple(p + n * h + (a * math.cos(t) + c * math.sin(t)) * r * q) for t in 2 * math.pi * np.arange(ns) / ns] for q, h in pr]
        un = [[(r * q * math.cos(t), r * q * math.sin(t)) for t in 2 * math.pi * np.arange(ns) / ns] for q in (1.25, 1.0, 0.84, 0.46)]
        M.pleine([an[0]], [cache(an[0])], "cache_3", CONST, 0.2)
        for x, y, ux, uy in zip(an, an[1:], un, un[1:]):
            M.bande(x, y, ux, uy, "etoile%d" % k, CONST, True, 1.2)
        M.pleine([an[-1]], [un[-1]], "etoile%d" % k, CONST, 1.2)
    for k, (i, j) in enumerate(Fo.TRAITS):
        a, b = Z(Fo.ETOILES[i]), Z(Fo.ETOILES[j])
        n = 5 if abs(a[0] - b[0]) > 0.12 else 3
        t = np.linspace(0, 1, n + 1)
        sb = a[:2] + (b[:2] - a[:2]) * t[:, None]
        p, no = Fo.peau_normale(sb[:, 0], sb[:, 1])
        g = norme(np.gradient(p, axis=0))
        c = norme(np.cross(no, g))
        M.volume()
        h = 0.0085
        an = [[tuple(p[q] + c[q] * e * h + no[q] * z) for e, z in ((-1, -0.020), (-1, 0.0025), (-0.45, 0.0062), (0.45, 0.0062), (1, 0.0025), (1, -0.020))] for q in range(n + 1)]
        ut = [(e, 0) for e in (0, 0.0225, 0.032, 0.040, 0.049, 0.072)]
        lo = Fo.longueur(p)
        for q in range(n):
            M.bande(an[q], an[q + 1], [(lo[q], e[0]) for e in ut], [(lo[q + 1], e[0]) for e in ut], "trait%d" % k, CONST, False, 0.8)
            f = [an[q][0], an[q + 1][0], an[q + 1][5], an[q][5]]
            M.face(f, cache(f), "cache_3", CONST, 0.2)
        for g_ in (an[0], an[-1]):
            M.pleine([g_], [cache(g_)], "cache_3", CONST, 0.2)
    M.miroir(d0)


def collier(M):
    a = math.radians(Fo.A_COLLIER)
    t = Z([math.cos(a), math.sin(a)])
    o = Fo.TALON - t * (Fo.TALON[0] / t[0])
    axe = lambda l: (o + t * l / t[0], t)
    virole(M, "collier", Fo.COLLIER, axe)
    # la languette : une pointe d'or couchée sur la lame, vers la galaxie
    l0, lg, h = Fo.LANGUETTE
    n = Z([-t[1], t[0]])
    c0 = axe(l0)[0]
    x = np.linspace(0, 1, 9)
    y = h * (1 - x) ** 1.7
    haut = [c0 + t * lg * i + n * j for i, j in zip(x, y)]
    bas = [c0 + t * lg * i - n * j for i, j in zip(x[:-1], y[:-1])][::-1]
    plaque(M, "languette", [tuple(p) for p in haut + bas], Fo.X_LAME + 0.016, 0.007, OR, xa=Fo.X_LAME - 0.030, seg=1)


def construire():
    M = {n: Maille(n) for n in PIECES}
    lame(M["Teinte_Lame"])
    manche(M["Corps_Manche"])
    anneau(M["Corps_Anneau"])
    virole(M["Corps_Anneau"], "col", Fo.COL, lambda l: (Z([l, -0.06 * Fo.doux(l, 0.30, 0.62) * (l - 0.30)]), norme(Z([1.0, -0.06]))))
    collier(M["Corps_Collier"])
    constellation(M["Corps_Constellation"])
    disque(M["Galaxie"])
    orbite(M["Anneau_Orbite"])
    planete(M["Planete"])
    return M


# ------------------------------------------------------------------ SCÈNE
GEO, PLACE = {}, {}
DENS = {"lame": 980, "galaxie": 1500}


def poser_dans_le_modele(g):
    """les tableaux de souder(), du repère de dessin vers le modèle"""
    h = dict(g)
    h["pos"], h["nor"] = MODELE(g["pos"]), DIR(g["nor"])
    if np.linalg.det(R_) < 0:
        for k in ("faces", "uv", "nor"):
            h[k] = h[k][:, ::-1]
    return h


def materiau_vide():
    m = bpy.data.materials.new("Andromeda_PBR")
    return m


def monter():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PL.d.clear()
    Om.DENS_FIXE.clear()
    Om.DENS_FIXE.update(DENS)
    M = construire()
    PLACE.clear()
    PLACE.update(Om.ranger(PL.d))
    mat = materiau_vide()
    objs = {}
    for n in PIECES:
        GEO[n] = Om.souder(M[n], PLACE)
        o = bpy.data.objects.new(n, Om.maillage(n, poser_dans_le_modele(GEO[n]), mat))
        bpy.context.scene.collection.objects.link(o)
        objs[n] = o
    for nom, p in REPERES.items():
        o = bpy.data.objects.new("Marqueur_" + nom, Om.cube("Marqueur_" + nom, [float(v) for v in p]))
        bpy.context.scene.collection.objects.link(o)
        o.hide_render = True
        objs[o.name] = o
    return objs


# ------------------------------------------------------------------ POSES (les mêmes axes que fiche.json)
def pivot(p, axe, deg):
    p = Vector([float(v) for v in p])
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector([float(v) for v in axe])) @ Matrix.Translation(-p)


def matrices(A=0.0, G=0.0, O=0.0, P=0.0, glisse=(0, 0, 0)):
    """A : tout le couteau autour du doigt ; G : la galaxie ; O : le second anneau ; P : la planète (degrés) ; glisse : (x, y, z) modèle"""
    a = Matrix.Translation(Vector(glisse)) @ pivot(Fo.CENTRE, AXE_W, A)
    return {"Anneau": a, "Galaxie": a @ pivot(C_DISQUE, AXE_W, G), "Orbite": a @ pivot(Fo.CENTRE, AXE_O, O), "Planete": a @ pivot(Fo.CENTRE, AXE_O, P)}


def exporter(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs["Teinte_Lame"]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=True, path_mode="STRIP")
    print("EXPORT :", FBX, os.path.getsize(FBX), "octets")


if __name__ == "__main__":
    etapes = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else set()
    O = monter()
    tri = {n: len(GEO[n]["faces"]) for n in PIECES}
    print(tri, sum(tri.values()))
    if not etapes or "modele" in etapes:
        exporter(O)
        import verifier_andromeda as Ve
        Ve.tout(sys.modules["__main__"], O, tri)
    if not etapes or "cuire" in etapes:
        import cuire_andromeda as Cu
        Cu.cuire(sys.modules["__main__"], O)
