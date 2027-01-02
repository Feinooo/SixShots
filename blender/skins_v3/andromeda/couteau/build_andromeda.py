# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau ANDROMEDA v3 (MYTHIC ; « Andromeda » / « K_Andromeda ») : LE MODÈLE. Commande : docs/skins_v3/DIRECTION_ARTISTIQUE.md §1.
Un vrai karambit, au contour de la référence du user : griffe et anneau d'acier laqué de galaxie, manche noir quadrillé à creux de doigts.

Lancer :  bash blender/bundles/lancer_blender.sh <ce fichier> [-- etapes]
  étapes : modele (pièces, atlas, contrôles, FBX, fiche.json, verification.txt) ; cuire (ombres et arêtes vers _cache/) ; rien = les deux.
  Puis la peinture : python -I -B peindre_andromeda.py ; les rendus : rendre_andromeda.py.

Repère du modèle : blender/Knife.fbx (-y = pointe du Classic, prise en y = 0, z+ = bas de l'écran, x- = vers l'oeil, 1 unité = 1 stud).
Repère de dessin : (x, u, v) de formes_andromeda.py (x = -w) ; la TENUE le pose dans le modèle. Chaque pièce est faite de volumes FERMÉS ;
la lame est UN SEUL maillage soudé ; deux pièces voisines se rentrent dedans d'au moins 0,02.
"""
import bpy, os, sys, math, json, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_andromeda as Fo, outils_maille as Om
from outils_maille import Maille, PL, cache, plaque, norme, decaler_contour
from relever import simplifier
from outils import contours
Z = np.array
FBX, CACHE = os.path.join(ICI, "Knife_Andromeda.fbx"), os.path.join(ICI, "_cache")
RES = Om.RES
LAME, ANNEAU, MANCHE, VIS, POINT = range(5)                                       # matières (lues par la peinture)
PIECES = ["Teinte_Lame", "Corps_Anneau", "Corps_Manche", "Corps_Vis"]
FIXES = PIECES
GROUPES = {"Anneau": PIECES}
R_ = np.stack([-Fo.BASE[2], Fo.BASE[0], Fo.BASE[1]])                              # (x, u, v) -> modèle
MODELE = lambda p: Fo.CENTRE + np.asarray(p, float) @ R_
DIR = lambda d: np.asarray(d, float) @ R_
AXE_W = DIR((-1.0, 0, 0))                                                         # sens + = inverse des aiguilles d'une montre, vu de l'oeil
BOUT = (0.0, -2.30, -0.015778)
TALON, POINTE = Fo.lame_point(0.0, Fo.lame_bords(0.0)[3] / 2), Fo.lame_bords(1.0)[0]
REPERES = {"Prise": (0, 0, 0), "Haut": (0, 0, 1), "Bout": BOUT, "AxeAnneau": Fo.CENTRE, "Pointe": MODELE((0, *POINTE)), "Talon": MODELE((0, *TALON))}


# ------------------------------------------------------------------ LES PIÈCES
def lame(M):
    """un seul volume soudé : le fil d'acier, la gorge creuse, la ligne de meulage, le plat, le chanfrein du dos ; des deux côtés"""
    M.volume()
    n0 = Fo.S_NOTCH
    S = np.concatenate([[-0.062, -0.030, 0.0, 0.022, n0 - 0.012, n0 + 0.001, n0 + 0.0030, n0 + 0.0060, n0 + 0.0115, n0 + 0.022], np.linspace(n0 + 0.046, 0.86, 27), np.linspace(0.885, 0.988, 8)])
    assert (np.diff(S) > 0.0015).all()
    q, x = Fo.lame_rangs(S)
    k = q.shape[1]
    P = np.stack([Fo.lame_point(S, q[:, j]) for j in range(k)], 1)                # (stations, rangs, 2)
    pt, L = POINTE, Fo.L_LAME
    U = lambda i, j: (S[i] * L, q[i, j])
    d0, n = len(M.f), len(S)
    liss = [1, 2, 2, 2, 2, 3, 3, 4]                                               # le fil | la gorge | le plat | le chanfrein
    for j in range(k - 1):
        M.liss = liss[j]
        for i in range(n - 1):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            M.face([(-x[c_], *P[c_]) for c_ in c], [U(*c_) for c_ in c], "lame", LAME)
        M.face([(-x[n - 1, j], *P[n - 1, j]), (0, *pt), (-x[n - 1, j + 1], *P[n - 1, j + 1])], [U(n - 1, j), (L, 0), U(n - 1, j + 1)], "lame", LAME)
    for j, pl in ((0, "lame_fil"), (k - 1, "lame_dos")):                          # les tranches, jusqu'au plan x = 0
        M.liss = 20 + j
        for i in range(n - 1):
            M.face([(-x[i, j], *P[i, j]), (-x[i + 1, j], *P[i + 1, j]), (0, *P[i + 1, j]), (0, *P[i, j])],
                   [(S[i] * L, x[i, j]), (S[i + 1] * L, x[i + 1, j]), (S[i + 1] * L, 0), (S[i] * L, 0)], pl, LAME, 0.7)
        M.face([(-x[n - 1, j], *P[n - 1, j]), (0, *pt), (0, *P[n - 1, j])], [(S[n - 1] * L, x[n - 1, j]), (L, 0), (S[n - 1] * L, 0)], pl, LAME, 0.7)
    M.liss = -1
    f = [(0, *P[0, 0])] + [(-x[0, j], *P[0, j]) for j in range(k)] + [(0, *P[0, k - 1])]
    M.pleine([f], [cache(f)], "cache_0", LAME, 0.2)
    M.miroir(d0, True)


def anneau(M):
    plaque(M, "anneau", Fo.ANNEAU, Fo.X_ANNEAU, 0.014, ANNEAU, trous=[(Fo.TROU[::-1], 0.017)], xt=0.0, seg=2)


def resserrer(P, pas):
    """un contour fermé, avec des points en plus sur les longs côtés"""
    out = []
    for a, b in zip(P, np.roll(P, -1, 0)):
        n = max(1, int(round(np.linalg.norm(b - a) / pas)))
        out += [a + (b - a) * i / n for i in range(n)]
    return Z(out)


def manche(M):
    """le plat vu de côté, découpé le long de tous ses contours ; l'épaisseur vient de relief_manche()"""
    C = Fo.MANCHE
    pas = 0.004
    o = C.min(0) - 0.02
    n = np.ceil((C.max(0) + 0.02 - o) / pas).astype(int)
    U, V = np.meshgrid(o[0] + (np.arange(n[0]) + 0.5) * pas, o[1] + (np.arange(n[1]) + 0.5) * pas)
    G = np.stack([U, V], -1)
    D = -Fo.distance(G, C)
    T = D / Fo.largeur_bord(G)
    lignes = [C]
    for niv, tol in ((0.20, 0.0016), (0.52, 0.0020), (1.0, 0.0022)):
        for L in contours(T, niv):
            if len(L) > 20:
                L = o + L * pas
                L = simplifier(np.vstack([L, L[:1]]), tol)[:-1]
                lignes.append(resserrer(L, 0.16))
    for F_ in (Fo.PANNEAU, Fo.PLATINE, Fo.BARRE):
        lignes += [F_, decaler_contour(F_, -0.0045)[0]]
    for a, b in Fo.CRANS:
        lignes += [Fo.capsule(a, b, Fo.R_CRAN), Fo.capsule(a + (b - a) * 0.01, b, Fo.R_CRAN - 0.0042)]
    V2, E = [], []
    for L in lignes:
        i0 = len(V2)
        V2 += [Vector((float(p[0]), float(p[1]))) for p in L]
        E += [(i0 + i, i0 + (i + 1) % len(L)) for i in range(len(L))]
    fixe = Z([p[:] for p in V2])
    libres = []                                                                   # des points dedans : les creux des doigts sont bombés
    for j, v in enumerate(np.arange(o[1], o[1] + n[1] * pas, 0.050)):
        for u in np.arange(o[0] + (0.029 if j % 2 else 0), o[0] + n[0] * pas, 0.058):
            p = Z([u, v])
            creux = min(np.linalg.norm(p - c) / r for c, r in Fo.DOIGTS) < 1.08
            if (creux or j % 2 == 0 or np.linalg.norm(p - Fo.POINT) < 0.20) and np.hypot(*(fixe - p).T).min() > 0.021:
                libres.append(p)
    libres = Z(libres)
    libres = libres[-Fo.distance(libres, C) > 0.02]
    V2 += [Vector((float(p[0]), float(p[1]))) for p in libres]
    r = delaunay_2d_cdt(V2, E, [], 0, 2e-4)
    P = Z([p[:] for p in r[0]])
    F = Z([f[:] for f in r[2] if len(f) == 3])
    F = F[Fo.distance(P[F].mean(1), C) < 0]
    d = np.maximum(-Fo.distance(P, C), 0)
    h = Fo.relief_manche(P, d)
    M.volume()
    d0 = len(M.f)
    Q = [(-float(h[i]), *map(float, P[i])) for i in range(len(P))]
    ce = P[F].mean(1)                                                             # on ne lisse jamais d'une zone à l'autre : les bords des creux restent nets
    zone = np.zeros(len(F), int)
    for k, (C_, i_) in enumerate(((Fo.PANNEAU, -0.0045), (Fo.PLATINE, -0.0045), (Fo.BARRE, -0.0045))):
        dz = Fo.distance(ce, C_)
        zone = np.where(dz < 0, np.where(dz > i_, 40 + k, 10 + k), zone)
    for k, (a, b) in enumerate(Fo.CRANS):
        dz = Fo.distance(ce, Fo.capsule(a, b, Fo.R_CRAN))
        zone = np.where(dz < 0, np.where(dz > -0.0040, 50 + k, 20 + k), zone)
    for f, z in zip(F, zone):
        M.liss = int(z)
        M.face([Q[i] for i in f], [tuple(P[i]) for i in f], "manche", MANCHE)
    # les chants : tout côté de triangle qui n'appartient qu'à un seul
    cote = {}
    for f in F:
        for a, b in zip(f, np.roll(f, -1)):
            cote[(min(a, b), max(a, b))] = cote.get((min(a, b), max(a, b)), 0) + 1
    bords = [k for k, c in cote.items() if c == 1]
    assert max(cote.values()) == 2
    N = np.roll(C, -1, 0) - C
    lon = np.hypot(*N.T)
    cum = np.concatenate([[0], np.cumsum(lon)])
    noms, deb = [], []
    for nom, s in Fo.SECTIONS.items():
        noms += [nom] * len(s)
        deb += [cum[len(noms) - len(s)]] * len(s)
    for a, b in bords:
        m = (P[a] + P[b]) / 2
        t = np.clip(((m - C) * N).sum(1) / np.maximum(lon ** 2, 1e-15), 0, 1)
        i = int(np.argmin(np.hypot(*(C + t[:, None] * N - m).T)))
        ab = [cum[i] + (P[k] - C[i]) @ N[i] / lon[i] - deb[i] for k in (a, b)]
        M.liss = 30
        M.face([Q[a], Q[b], (0, *P[b]), (0, *P[a])], [(ab[0], h[a]), (ab[1], h[b]), (ab[1], 0), (ab[0], 0)], "chant_" + noms[i], MANCHE, 0.7)
    M.liss = -1
    M.miroir(d0, True)
    print("  manche : %d points, %d triangles par face, %d côtés" % (len(P), len(F), len(bords)))


def bouton(M, nom, mat, c, prof, n):
    """une tête ronde tournée : prof = [(rayon, |x|)], du dehors vers le milieu"""
    M.volume()
    d0 = len(M.f)
    A = 2 * math.pi * np.arange(n) / n
    an = [[(-x, c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in A] for r, x in prof]
    l = [0.0]
    for p, q in zip(prof, prof[1:]):
        l.append(l[-1] + math.hypot(p[0] - q[0], p[1] - q[1]))
    rr = [l[-1] + prof[-1][0] - k for k in l]                                      # déroulé en disque : le rayon de l'atlas suit la peau
    un = [[(r * math.cos(a), r * math.sin(a)) for a in A] for r in rr]
    for a, b, ua, ub in zip(an, an[1:], un, un[1:]):
        M.bande(a, b, ua, ub, nom, mat, True, 1.15)
    M.pleine([an[-1]], [un[-1]], nom, mat, 1.15)
    M.pleine([an[0]], [cache(an[0])], "cache_3", mat, 0.2)
    M.miroir(d0)


def vis(M):
    for k, c in enumerate(Fo.VIS):
        x = Fo.H_MANCHE - 0.013 - 0.005
        R = Fo.R_VIS
        bouton(M, "vis%d" % k, VIS, c, [(R, x - 0.026), (R, x + 0.0070), (0.90 * R, x + 0.0120), (0.72 * R, x + 0.0135)], 16)
    x = float(Fo.relief_manche(Fo.POINT[None])[0])
    R = Fo.R_POINT
    bouton(M, "point", POINT, Fo.POINT, [(R, x - 0.024), (R, x + 0.0030), (0.80 * R, x + 0.0075), (0.42 * R, x + 0.0100)], 12)


def construire():
    M = {n: Maille(n) for n in PIECES}
    lame(M["Teinte_Lame"])
    anneau(M["Corps_Anneau"])
    manche(M["Corps_Manche"])
    vis(M["Corps_Vis"])
    return M


# ------------------------------------------------------------------ SCÈNE
GEO, PLACE = {}, {}
DENS = {}


def poser_dans_le_modele(g):
    """les tableaux de souder(), du repère de dessin vers le modèle"""
    h = dict(g)
    h["pos"], h["nor"] = MODELE(g["pos"]), DIR(g["nor"])
    if np.linalg.det(R_) < 0:
        for k in ("faces", "uv", "nor"):
            h[k] = h[k][:, ::-1]
    return h


def monter():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PL.d.clear()
    Om.DENS_FIXE.clear()
    Om.DENS_FIXE.update(DENS)
    M = construire()
    PLACE.clear()
    PLACE.update(Om.ranger(PL.d))
    mat = bpy.data.materials.new("Andromeda_PBR")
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


def matrices(A=0.0, glisse=(0, 0, 0)):
    """A : tout le couteau autour du doigt (degrés) ; glisse : (x, y, z) modèle"""
    return {"Anneau": Matrix.Translation(Vector(glisse)) @ pivot(Fo.CENTRE, AXE_W, A)}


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
