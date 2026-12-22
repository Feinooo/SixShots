# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « DAWNLOTUS » (LEGENDARY) : un étang de lotus à l'aube, tenu dans la main.
Contrats : docs/dawnlotus/CONTRAT_SHERIFF.md + docs/dawnlotus/DIRECTION_ARTISTIQUE.md
           (+ docs/skins_basiques/CONTRAT_MODELE.md pour les repères et la mécanique).

Intention : une plante qui a poussé en revolver, pas un revolver décoré.
  - CARCASSE en brins de laque prune fondus les uns dans les autres (remaillage voxel lissé) : deux brins passent
    au-dessus du barillet et encadrent le chien, un troisième remonte en S sous le canon ; entre eux, du vide ;
  - un GRAND LOTUS (6 pétales extérieurs, 5 intérieurs, cœur d'or) sur chaque flanc, porté par une courte tige et
    tourné vers l'arrière et le haut : c'est la direction d'où la caméra du jeu regarde l'arme ;
  - canon fin comme une TIGE ; bouche en BOUTON de lotus (5 pétales) ; trois grands pétales couchés dessous (quille) ;
  - tiges d'OR ROSE : une tige maîtresse au-dessus du canon (elle finit en guidon), une vrille autour du canon ;
  - barillet = RÉCEPTACLE du lotus (or miel, lobé), cartouches = ses GRAINES (bille nacrée rose) ;
  - feuille de nénuphar en coupe, à l'arrière-gauche, avec sa GOUTTE de rosée.

Lancer :
  en direct (Blender du user, verrou blender/.verrou_blender pris d'abord) :
      p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\dawnlotus\\sheriff\\build_dawnlotus.py"
      exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
  arrière-plan (UV, cuisson 2048, rendus, export) :
      "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
      DL_ETAPES=geo     : géométrie + contrôles
      DL_ETAPES=apercu  : + rendus rapides sans cuisson dans DL_APERCU_DIR
                          (DL_PLANS=jeu,ferme,ouvert,ads,adsouvert,clair,hero,profil,detail,dos,vouvert,meca ; DL_ECH)
      DL_ETAPES=tout    : tout (défaut)

Convention : mètres, X = flanc GAUCHE vu en jeu (le barillet sort de ce côté), -Y = avant, Z = haut.
Pétales mobiles : axe de charnière = (axe de la fleur) x (direction radiale) -> un angle POSITIF ouvre, partout.
"""
import re
import os
import io
import json
import math
import time
import contextlib
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_tri_2d

P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), B)
CS = B["CS"]

ID = "Dawnlotus"
D = r"C:\Users\User\Documents\SixShots\blender\dawnlotus\sheriff"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("DL_ETAPES", "tout")
APERCU_DIR = os.environ.get("DL_APERCU_DIR", "") or os.path.join(D, "apercu")
NOM_SCENE = "Dawnlotus_Sheriff"
BUDGET = (14000, 20000)
B["BUDGET"] = BUDGET
T0 = time.time()


def preparer():
    """Scène « Dawnlotus_Sheriff » (en direct) ou scène vidée (arrière-plan) + collection du même nom vidée.
    En direct, une collection étrangère liée à cette scène est seulement détachée, jamais vidée."""
    if EN_DIRECT:
        sc = bpy.data.scenes.get(NOM_SCENE) or bpy.data.scenes.new(NOM_SCENE)
        win = bpy.context.window or bpy.context.window_manager.windows[0]
        win.scene = sc
        for c in list(sc.collection.children):
            if c.name != NOM_SCENE:
                sc.collection.children.unlink(c)
    else:
        sc = bpy.context.scene
        for o in list(sc.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    coll = bpy.data.collections.get(NOM_SCENE) or bpy.data.collections.new(NOM_SCENE)
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)
    for o in list(coll.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    sc.unit_settings.scale_length = 1.0
    B["SCENE"], B["COLL"] = sc, coll
    CS["SCENE"], CS["COLL"] = sc, coll
    return sc, coll


SCENE, COLL = preparer()
lin = lambda c: tuple(B["srgb"](c)[:3])          # sRGB 0-255 -> linéaire


def ctx(**kw):
    base = dict(scene=SCENE, view_layer=SCENE.view_layers[0])
    if EN_DIRECT:
        win = bpy.context.window or bpy.context.window_manager.windows[0]
        base.update(window=win, screen=win.screen)
    base.update(kw)
    return bpy.context.temp_override(**base)


def rafraichir(pause=0.0):
    if EN_DIRECT:
        try:
            with ctx():
                bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            if pause:
                time.sleep(pause)
        except Exception:
            pass


# =================================================================== OUTILS GÉOMÉTRIE
def bm_prisme(bm, pts, a0, a1, axe="X"):
    if a0 > a1:
        a0, a1 = a1, a0
    propre = []
    for p in pts:
        if not propre or (Vector(p) - Vector(propre[-1])).length > 1e-7:
            propre.append(p)
    if (Vector(propre[0]) - Vector(propre[-1])).length < 1e-7:
        propre.pop()

    def P(u, v, w):
        if axe == "X":
            return Vector((w, u, v))
        if axe == "Y":
            return Vector((u, w, v))
        return Vector((u, v, w))
    v0 = [bm.verts.new(P(u, v, a0)) for (u, v) in propre]
    v1 = [bm.verts.new(P(u, v, a1)) for (u, v) in propre]
    bm.faces.new(v0)
    bm.faces.new(list(reversed(v1)))
    n = len(propre)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))


def bm_boite(bm, mini, maxi):
    c = [(mini[i] + maxi[i]) / 2.0 for i in range(3)]
    t = [abs(maxi[i] - mini[i]) for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))


def bm_boite_orient(bm, centre, ax, ay, az, tx, ty, tz):
    r = bmesh.ops.create_cube(bm, size=1.0)
    M = Matrix(((ax[0] * tx, ay[0] * ty, az[0] * tz, centre[0]),
                (ax[1] * tx, ay[1] * ty, az[1] * tz, centre[1]),
                (ax[2] * tx, ay[2] * ty, az[2] * tz, centre[2]),
                (0.0, 0.0, 0.0, 1.0)))
    bmesh.ops.transform(bm, matrix=M, verts=r["verts"])


def bm_cyl(bm, r, a0, a1, c2, seg=16, axe="Y", r2=None, rot=0.0):
    if r2 is None:
        r2 = r
    L = abs(a1 - a0)
    mid = (a0 + a1) / 2.0
    if a1 < a0:
        r, r2 = r2, r
    if axe == "Y":
        M = Matrix.Translation((c2[0], mid, c2[1])) @ Matrix.Rotation(-math.pi / 2.0, 4, "X")
    elif axe == "X":
        M = Matrix.Translation((mid, c2[0], c2[1])) @ Matrix.Rotation(math.pi / 2.0, 4, "Y")
    else:
        M = Matrix.Translation((c2[0], c2[1], mid))
    M = M @ Matrix.Rotation(rot, 4, "Z")
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r2, depth=L, matrix=M)


def bm_revolution(bm, profil, seg, centre, axe="Y", mats=None):
    """Profil FERMÉ [(a, r)] tourné autour de l'axe (Y ou X) passant par centre (2 coords) ; mats = index de
    matériau par segment du profil."""
    cx, cz = centre
    anneaux = []
    for k in range(seg):
        t = 2.0 * math.pi * k / seg
        s, c = math.sin(t), math.cos(t)
        if axe == "Y":
            anneaux.append([bm.verts.new((cx + r * s, a, cz + r * c)) for a, r in profil])
        else:
            anneaux.append([bm.verts.new((a, cx + r * s, cz + r * c)) for a, r in profil])
    n = len(profil)
    for k in range(seg):
        A, Bb = anneaux[k], anneaux[(k + 1) % seg]
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((A[i], A[j], Bb[j], Bb[i]))
            if mats:
                f.material_index = mats[i]


def bm_rev_axe(bm, profil, seg, origine, axe, rot0=0.0):
    """Profil OUVERT [(a, r)] (a le long de axe depuis origine) tourné autour d'un axe quelconque."""
    axe = Vector(axe).normalized()
    u = axe.orthogonal().normalized()
    v = axe.cross(u)
    rings = []
    for a, r in profil:
        c = Vector(origine) + axe * a
        if r < 1e-8:
            rings.append([bm.verts.new(c)])
        else:
            rings.append([bm.verts.new(c + (u * math.cos(rot0 + 2 * math.pi * k / seg) +
                                             v * math.sin(rot0 + 2 * math.pi * k / seg)) * r) for k in range(seg)])
    for A, Bb in zip(rings, rings[1:]):
        if len(A) == 1 and len(Bb) == 1:
            continue
        for k in range(seg):
            j = (k + 1) % seg
            if len(A) == 1:
                bm.faces.new((A[0], Bb[k], Bb[j]))
            elif len(Bb) == 1:
                bm.faces.new((A[k], A[j], Bb[0]))
            else:
                bm.faces.new((A[k], A[j], Bb[j], Bb[k]))
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    return rings


def bm_loft(bm, sections, mats=None, fermer=True):
    """Sections fermées de même nombre de points ; mats = index de matériau par arête de section."""
    rings = [[bm.verts.new(p) for p in sec] for sec in sections]
    n = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(n):
            f = bm.faces.new((A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]))
            if mats:
                f.material_index = mats[k]
    if fermer:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    return rings


def bm_tube(bm, pts, rayons, seg=8, haut=(0.0, 0.0, 1.0), couche=None, valeurs=None, mat=0):
    """Tube balayé le long d'une polyligne 3D (repère transporté), rayon par point ; rayon 0 -> pointe."""
    P = [Vector(p) for p in pts]
    n = len(P)
    T = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]
    h = Vector(haut)
    N = h - T[0] * h.dot(T[0])
    if N.length < 1e-6:
        N = T[0].orthogonal()
    N.normalize()
    rings = []
    for i in range(n):
        if i > 0:
            N = T[i - 1].rotation_difference(T[i]) @ N
            N = (N - T[i] * N.dot(T[i])).normalized()
        Bv = T[i].cross(N)
        r = rayons[i]
        if r < 1e-7:
            ring = [bm.verts.new(P[i])]
        else:
            ring = [bm.verts.new(P[i] + (N * math.cos(2 * math.pi * k / seg) + Bv * math.sin(2 * math.pi * k / seg)) * r)
                    for k in range(seg)]
        if couche is not None and valeurs is not None:
            for v in ring:
                v[couche] = valeurs[i]
        rings.append(ring)
    faces = []
    for A_, B_ in zip(rings, rings[1:]):
        if len(A_) == 1 and len(B_) == 1:
            continue
        for k in range(seg):
            j = (k + 1) % seg
            if len(A_) == 1:
                faces.append(bm.faces.new((A_[0], B_[k], B_[j])))
            elif len(B_) == 1:
                faces.append(bm.faces.new((A_[k], A_[j], B_[0])))
            else:
                faces.append(bm.faces.new((A_[k], A_[j], B_[j], B_[k])))
    if len(rings[0]) > 1:
        faces.append(bm.faces.new(list(reversed(rings[0]))))
    if len(rings[-1]) > 1:
        faces.append(bm.faces.new(rings[-1]))
    for f in faces:
        f.material_index = mat
    return rings


def bm_ellipsoide(bm, c, ax, ay, az, su=10, sv=6, mat=0):
    res = bmesh.ops.create_uvsphere(bm, u_segments=su, v_segments=sv, radius=1.0)
    M = Matrix(((ax[0], ay[0], az[0], c[0]), (ax[1], ay[1], az[1], c[1]), (ax[2], ay[2], az[2], c[2]), (0, 0, 0, 1)))
    bmesh.ops.transform(bm, matrix=M, verts=res["verts"])
    for f in set(f for v in res["verts"] for f in v.link_faces):
        f.material_index = mat
    return res["verts"]


def spline(pts, par_segment=4, ferme=False):
    """Catmull-Rom : courbe douce passant par les points."""
    P = [Vector(p) for p in pts]
    n = len(P)
    out = []
    nseg = n if ferme else n - 1
    for i in range(nseg):
        p0 = P[(i - 1) % n] if ferme else P[max(i - 1, 0)]
        p1, p2 = P[i], P[(i + 1) % n]
        p3 = P[(i + 2) % n] if ferme else P[min(i + 2, n - 1)]
        for k in range(par_segment):
            t = k / par_segment
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
    if not ferme:
        out.append(tuple(P[-1]))
    return out


def ruban(chemin, largeur):
    n = len(chemin)
    g, d = [], []
    for i, p in enumerate(chemin):
        a = Vector(chemin[max(i - 1, 0)])
        b = Vector(chemin[min(i + 1, n - 1)])
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x)) * (largeur / 2.0)
        g.append(tuple(Vector(p) + nn))
        d.append(tuple(Vector(p) - nn))
    return g + list(reversed(d))


def reechantillonner(pts, n):
    P = [Vector(p) for p in pts]
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    out, j = [], 0
    for k in range(n):
        s = L[-1] * k / (n - 1)
        while j < len(P) - 2 and L[j + 1] < s:
            j += 1
        t = (s - L[j]) / max(1e-12, L[j + 1] - L[j])
        out.append(P[j].lerp(P[j + 1], min(1.0, max(0.0, t))))
    return out


def le_long(poly, t):
    P = [Vector(p) for p in poly]
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    s = L[-1] * t
    for i in range(len(P) - 1):
        if L[i + 1] >= s:
            u = (s - L[i]) / max(1e-12, L[i + 1] - L[i])
            return P[i].lerp(P[i + 1], u), (P[i + 1] - P[i]).normalized()
    return P[-1], (P[-1] - P[-2]).normalized()


def interp(liste, s):
    x = min(max(s, 0.0), 1.0) * (len(liste) - 1)
    i = min(int(x), len(liste) - 2)
    t = x - i
    return liste[i] * (1 - t) + liste[i + 1] * t


def enveloppe(pts):
    P = sorted(set((round(a, 7), round(b, 7)) for a, b in pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for p in P:
        while len(bas) >= 2 and cross(bas[-2], bas[-1], p) <= 0:
            bas.pop()
        bas.append(p)
    for p in reversed(P):
        while len(haut) >= 2 and cross(haut[-2], haut[-1], p) <= 0:
            haut.pop()
        haut.append(p)
    return bas[:-1] + haut[:-1]


def couche(bm, nom):
    return bm.verts.layers.float.get(nom) or bm.verts.layers.float.new(nom)



def bm_tube_ell(bm, pts, seg=14, cote=(1.0, 0.0, 0.0), ex=2.0):
    """Tube fermé à section super-elliptique le long de pts = [(x, y, z, a, b)] : a = demi-largeur vers « cote »,
    b = demi-épaisseur dans l'autre sens."""
    P = [Vector(p[:3]) for p in pts]
    n = len(P)
    rings = []
    for i in range(n):
        T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        S = Vector(cote)
        S = (S - T * S.dot(T)).normalized()
        U = T.cross(S)
        a, b = pts[i][3], pts[i][4]
        ring = []
        for k in range(seg):
            t = 2.0 * math.pi * k / seg
            c, s = math.cos(t), math.sin(t)
            ring.append(bm.verts.new(P[i] + S * (a * math.copysign(abs(c) ** (2 / ex), c))
                                     + U * (b * math.copysign(abs(s) ** (2 / ex), s))))
        rings.append(ring)
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new((A_[k], A_[j], B_[j], B_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return rings


def mm(pts):
    """liste de points en millimètres -> mètres."""
    return [tuple(c / 1000.0 for c in p) for p in pts]


def lisse_nd(pts, par_segment=4):
    """Catmull-Rom sur des points de dimension quelconque (position + demi-axes)."""
    n, out = len(pts), []
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        for k in range(par_segment):
            t = k / par_segment
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(tuple(pts[-1]))
    return out


# =================================================================== PÉTALES
# Largeur d'un pétale de lotus le long de sa longueur (0 = charnière, 1 = pointe) : base étroite, ventre au milieu, pointe
PROFIL_LOTUS = [(0.0, 0.36), (0.12, 0.57), (0.28, 0.83), (0.43, 0.98), (0.54, 1.0), (0.67, 0.90), (0.79, 0.67), (0.90, 0.35),
                (0.96, 0.13), (1.0, 0.0)]


def largeur(u, profil=PROFIL_LOTUS):
    for a, b in zip(profil, profil[1:]):
        if u <= b[0] + 1e-9:
            t = (u - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * t
    return 0.0


def feuille_courbe(bm, us, C, M, S, w, alpha, ep, nv=4, ep_bord=0.0005, onde=0.0, phase=0.0, tranche=True, pu0=0.0,
                   pu1=1.0, mat=0, dv=0.0, echelle_uv=1.0):
    """Pétale ÉPAIS et BOMBÉ posé sur une ligne centrale.
    us = abscisses 0..1 ; C = points ; M = normales du côté INTÉRIEUR (creux) ; S = direction latérale ;
    w = demi-largeurs ; alpha = demi-angle de creux (rad) ; ep = épaisseur au centre ; nv = divisions en travers.
    La pointe (w = 0) se ferme en un point. Attributs : pu (0 base -> 1 pointe), pv (-1..1 en travers), pf (1 = face
    intérieure). UV propres : une île par face, la tranche collée à l'île extérieure."""
    LU, LV, LF = couche(bm, "pu"), couche(bm, "pv"), couche(bm, "pf")
    uvl = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    fl = bm.faces.layers.int.get("ile") or bm.faces.layers.int.new("ile")
    vs = [-1.0 + 2.0 * k / nv for k in range(nv + 1)]
    n = len(us)
    L = [0.0]
    for a, b in zip(C, C[1:]):
        L.append(L[-1] + (b - a).length)
    inn, out, uvi = [], [], []
    for i in range(n):
        if w[i] < 1e-6:
            pts = [(C[i], M[i], 0.0)]
        else:
            a = max(alpha[i], 1e-3)
            R = w[i] / math.sin(a) if a < math.pi / 2 else w[i]
            pts = []
            for v in vs:
                p = C[i] + S[i] * (R * math.sin(v * a)) + M[i] * (R * (1.0 - math.cos(v * a)))
                nr = M[i] * math.cos(v * a) - S[i] * math.sin(v * a)
                p = p + M[i] * (onde * v * v * math.sin(us[i] * 9.0 + phase + 1.7 * (v > 0)))
                pts.append((p, nr, R * v * a))
        ri, ro, ru = [], [], []
        for (p, nr, lat), v in zip(pts, vs if len(pts) > 1 else [0.0]):
            e = ep_bord + (ep - ep_bord) * (1.0 - abs(v) ** 2.2) * (1.0 - 0.75 * us[i] ** 3)
            if len(pts) == 1:
                e = ep_bord * 0.6
            vi = bm.verts.new(p)
            vo = vi if (not tranche and (len(pts) == 1 or abs(v) > 0.999)) else bm.verts.new(p - nr * e)
            for x, f in ((vi, 1.0), (vo, 0.0)):
                x[LU] = pu0 + (pu1 - pu0) * us[i]
                x[LV] = max(-1.0, min(1.0, v + dv))
                x[LF] = f
            ri.append(vi)
            ro.append(vo)
            ru.append((lat, L[i]))
        inn.append(ri)
        out.append(ro)
        uvi.append(ru)
    k_uv = echelle_uv
    dec = Vector((0.0, 0.0))

    def face(vv, uu, ile):
        f = bm.faces.new(vv)
        f.material_index = mat
        f[fl] = ile
        for l, (a, b) in zip(f.loops, uu):
            l[uvl].uv = (a * k_uv, b * k_uv)
        return f
    grandes = []
    for cote, (G, sens, ile) in enumerate(((inn, 1, 1), (out, -1, 1))):
        dx = 0.0 if cote == 0 else 0.5           # île extérieure décalée (rangée au moment de l'emballage)
        for i in range(n - 1):
            A_, B_, ua, ub = G[i], G[i + 1], uvi[i], uvi[i + 1]
            if len(B_) == 1:
                for j in range(nv):
                    vv = [A_[j], A_[j + 1], B_[0]]
                    uu = [(ua[j][0] + dx, ua[j][1]), (ua[j + 1][0] + dx, ua[j + 1][1]), (ub[0][0] + dx, ub[0][1])]
                    if sens < 0:
                        vv.reverse()
                        uu.reverse()
                    grandes.append(face(vv, uu, ile))
                continue
            for j in range(nv):
                vv = [A_[j], A_[j + 1], B_[j + 1], B_[j]]
                uu = [(ua[j][0] + dx, ua[j][1]), (ua[j + 1][0] + dx, ua[j + 1][1]), (ub[j + 1][0] + dx, ub[j + 1][1]),
                      (ub[j][0] + dx, ub[j][1])]
                if sens < 0:
                    vv.reverse()
                    uu.reverse()
                grandes.append(face(vv, uu, ile))
    # tranche (deux côtés) + base
    for j, s in ((0, -1.0), (nv, 1.0)) if tranche else ():
        for i in range(n - 1):
            ja, jb = (j if len(inn[i]) > 1 else 0), (j if len(inn[i + 1]) > 1 else 0)
            a0, a1 = inn[i][ja], inn[i + 1][jb]
            b0, b1 = out[i][ja], out[i + 1][jb]
            ua, ub = uvi[i][ja], uvi[i + 1][jb]
            e = s * ep_bord * 1.2
            uu = [(ua[0] + 0.5 + e, ua[1]), (ub[0] + 0.5 + e, ub[1]), (ub[0] + 0.5, ub[1]), (ua[0] + 0.5, ua[1])]
            vv = [a0, a1, b1, b0]
            if s > 0:
                vv.reverse()
                uu.reverse()
            face(vv, uu, 1)
    base_v = inn[0] + list(reversed(out[0] if tranche else out[0][1:-1]))
    base_u = [(a + 0.5, -0.0004) for a, _ in uvi[0]] + [(a + 0.5, 0.0) for a, _ in reversed(uvi[0] if tranche else uvi[0][1:-1])]
    face(list(reversed(base_v)), list(reversed(base_u)), 1)
    return inn, out


US_EXT = (0.0, 0.14, 0.31, 0.49, 0.66, 0.81, 0.92, 1.0)
US_INT = (0.0, 0.16, 0.38, 0.59, 0.78, 0.92, 1.0)
US_MINI = (0.0, 0.28, 0.58, 0.84, 1.0)


def petale(bm, P, n, e, L, W, phi, courbe=62.0, reflet_deg=22.0, creux=50.0, ep=0.0010, us=US_EXT, nv=4, torsion=0.0,
           onde=0.0002, phase=0.0, tranche=True, profil=PROFIL_LOTUS, ep_bord=0.0005, pu0=0.0, pu1=1.0, mat=0):
    """Pétale rayonnant : P = charnière, n = axe de la fleur, e = direction radiale (sortante), phi = inclinaison (deg)
    de la corde par rapport à n (0 = dressé, 90 = à plat). « courbe » = cintrage en longueur (deg) : la base part vers
    l'extérieur, la pointe revient ; « reflet_deg » = la pointe rebique vers l'extérieur."""
    n, e, P = Vector(n).normalized(), Vector(e).normalized(), Vector(P)
    s = n.cross(e).normalized()
    fin = 60
    pos, C, M, S = P.copy(), [], [], []
    k = 0
    for i in range(fin + 1):
        u = i / fin
        psi = math.radians(phi + courbe * (0.5 - u) + reflet_deg * max(0.0, (u - 0.72) / 0.28) ** 1.5)
        d = n * math.cos(psi) + e * math.sin(psi)
        m = -e * math.cos(psi) + n * math.sin(psi)
        while k < len(us) and us[k] <= u + 1e-9:
            tw = math.radians(torsion) * us[k]
            C.append(pos.copy())
            S.append(s * math.cos(tw) + m * math.sin(tw))
            M.append(m * math.cos(tw) - s * math.sin(tw))
            k += 1
        pos = pos + d * (L / fin)
    w = [W / 2.0 * largeur(u, profil) for u in us]
    al = [math.radians(creux) * (0.55 + 0.45 * math.sin(math.pi * min(1.0, u * 1.15 + 0.12))) for u in us]
    return feuille_courbe(bm, us, C, M, S, w, al, ep, nv=nv, onde=onde, phase=phase, tranche=tranche, ep_bord=ep_bord,
                          pu0=pu0, pu1=pu1, mat=mat)


def petale_couche(bm, ligne, cote, W, creux=50.0, ep=0.0012, us=US_EXT, nv=6, profil=PROFIL_LOTUS, vers=None, onde=0.0003,
                  phase=0.0, ep_bord=0.0006, pu0=0.0, pu1=1.0, tranche=True):
    """Pétale posé sur une ligne libre (3D) ; cote = direction latérale approchée ; vers = côté du creux."""
    P = reechantillonner(ligne, 81)
    C, M, S = [], [], []
    for u in us:
        i = min(80, int(round(u * 80)))
        T = (P[min(i + 1, 80)] - P[max(i - 1, 0)]).normalized()
        s = Vector(cote)
        s = (s - T * s.dot(T)).normalized()
        m = s.cross(T).normalized()
        if (M and m.dot(M[-1]) < 0) or (not M and vers is not None and m.dot(Vector(vers)) < 0):
            m, s = -m, -s                          # « vers » choisit le creux au départ, puis on garde le même côté
        C.append(P[i])
        M.append(m)
        S.append(s)
    w = [W / 2.0 * largeur(u, profil) for u in us]
    al = [math.radians(creux) * (0.65 + 0.35 * math.sin(math.pi * min(1.0, u * 1.1 + 0.1))) for u in us]
    return feuille_courbe(bm, us, C, M, S, w, al, ep, nv=nv, onde=onde, phase=phase, ep_bord=ep_bord, pu0=pu0, pu1=pu1,
                          tranche=tranche)


def nenuphar(bm, C, N, R, tete, coupe=0.35, sect=14, rayons=(0.45, 0.80, 1.0), fente=20.0, ep=0.0008, bord=0.0, mat=0):
    """Feuille de nénuphar : disque fendu, en coupe (coupe = profondeur / rayon) ; tete = direction de la fente."""
    LU, LV = couche(bm, "pu"), couche(bm, "pv")
    N = Vector(N).normalized()
    A = Vector(tete)
    A = (A - N * A.dot(N)).normalized()
    Bv = N.cross(A)
    C = Vector(C)

    def pt(r, t, h):
        z = coupe * R * r * r + bord * R * max(0.0, r - 0.8) * 5.0 * math.sin(3.0 * t)
        return C + (A * math.cos(t) + Bv * math.sin(t)) * (r * R) + N * (z + h)
    f0 = math.radians(fente / 2.0)
    ang = [f0 + (2 * math.pi - 2 * f0) * k / sect for k in range(sect + 1)]
    faces = []
    dess, dessous = [], []
    for h, res in ((0.0, dess), (-ep, dessous)):
        c = bm.verts.new(pt(0.0, 0.0, h))
        c[LU], c[LV] = 0.0, 0.0
        res.append([c])
        for r in rayons:
            ring = []
            for k, t in enumerate(ang):
                rr = r * (0.90 if (k in (0, sect) and r == rayons[-1]) else 1.0)
                v = bm.verts.new(pt(rr, t, h * (1.0 if r < 0.99 else 0.6)))
                v[LU], v[LV] = r, k / sect
                ring.append(v)
            res.append(ring)
    for res, sens in ((dess, 1), (dessous, -1)):
        for i in range(len(res) - 1):
            a, b = res[i], res[i + 1]
            for k in range(sect):
                vv = [a[0], b[k], b[k + 1]] if len(a) == 1 else [a[k], b[k], b[k + 1], a[k + 1]]
                faces.append(bm.faces.new(vv if sens > 0 else list(reversed(vv))))
    a, b = dess[-1], dessous[-1]
    for k in range(sect):
        faces.append(bm.faces.new((a[k + 1], a[k], b[k], b[k + 1])))
    for i in range(len(dess) - 1):                     # lèvres de la fente
        for k, s in ((0, 1), (sect, -1)):
            p, q = dess[i][k if len(dess[i]) > 1 else 0], dess[i + 1][k]
            p2, q2 = dessous[i][k if len(dessous[i]) > 1 else 0], dessous[i + 1][k]
            faces.append(bm.faces.new((p, p2, q2, q) if s > 0 else (p, q, q2, p2)))
    for f in faces:
        f.material_index = mat


def bourgeon(bm, C, n, L, r, seg=8, pu0=0.10, pu1=0.92, mat=0):
    """Bourgeon clos : goutte pointue à 4 côtes douces. Attribut pu : vert d'or -> rose -> magenta."""
    LU, LV = couche(bm, "pu"), couche(bm, "pv")
    n = Vector(n).normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)
    prof = [(0.0, 0.45), (0.18, 0.86), (0.38, 1.0), (0.60, 0.84), (0.82, 0.42), (1.0, 0.0)]
    rings = []
    for t, k in prof:
        c = Vector(C) + n * (L * t)
        if k == 0.0:
            rr = [bm.verts.new(c)]
        else:
            rr = []
            for i in range(seg):
                a = 2 * math.pi * i / seg + 0.6 * t
                q = r * k * (1.0 + 0.07 * math.cos(4 * a))
                rr.append(bm.verts.new(c + (u * math.cos(a) + v * math.sin(a)) * q))
        for i, x in enumerate(rr):
            x[LU] = pu0 + (pu1 - pu0) * t
            x[LV] = -1.0 + 2.0 * abs(2.0 * i / max(1, len(rr)) - 1.0) if len(rr) > 1 else 0.0
        rings.append(rr)
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            f = bm.faces.new((a[i], a[j], b[0]) if len(b) == 1 else (a[i], a[j], b[j], b[i]))
            f.material_index = mat
    bm.faces.new(list(reversed(rings[0]))).material_index = mat


# =================================================================== MATÉRIAUX (un seul Principled BSDF chacun)
class Graphe:
    def __init__(self, nom):
        self.m, self.n, self.l, self.b = B["nouveau_mat"](nom)
        self.b.inputs["Emission Strength"].default_value = 0.0

    def nd(self, typ):
        return self.n.new(typ)

    def brancher(self, src, dst):
        if isinstance(src, (int, float)):
            dst.default_value = src
        else:
            self.l.new(src, dst)

    def coords(self, ech=(1.0, 1.0, 1.0)):
        tc = self.nd("ShaderNodeTexCoord")
        mp = self.nd("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = ech
        self.l.new(tc.outputs["Object"], mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def xyz(self):
        tc = self.nd("ShaderNodeTexCoord")
        sp = self.nd("ShaderNodeSeparateXYZ")
        self.l.new(tc.outputs["Object"], sp.inputs[0])
        return sp.outputs["X"], sp.outputs["Y"], sp.outputs["Z"]

    def attr(self, nom):
        a = self.nd("ShaderNodeAttribute")
        try:
            a.attribute_type = "GEOMETRY"
        except Exception:
            pass
        a.attribute_name = nom
        return a.outputs["Fac"]

    def bruit(self, vec, echelle, detail=3.0, rugo=0.5):
        nz = self.nd("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = echelle
        nz.inputs["Detail"].default_value = detail
        nz.inputs["Roughness"].default_value = rugo
        self.l.new(vec, nz.inputs["Vector"])
        return nz.outputs["Fac"]

    def voronoi(self, vec, echelle, mode="F1"):
        vo = self.nd("ShaderNodeTexVoronoi")
        try:
            vo.feature = mode
        except Exception:
            pass
        vo.inputs["Scale"].default_value = echelle
        self.l.new(vec, vo.inputs["Vector"])
        return vo

    def cellules(self, vec, echelle):
        """valeur aléatoire 0..1 par cellule de Voronoi."""
        vo = self.voronoi(vec, echelle, "F1")
        sp = self.nd("ShaderNodeSeparateColor")
        self.l.new(vo.outputs["Color"], sp.inputs[0])
        return sp.outputs[0]

    def plage(self, v, a, b, c, d):
        mr = self.nd("ShaderNodeMapRange")
        self.brancher(v, mr.inputs["Value"])
        mr.inputs["From Min"].default_value = a
        mr.inputs["From Max"].default_value = b
        self.brancher(c, mr.inputs["To Min"])
        self.brancher(d, mr.inputs["To Max"])
        return mr.outputs["Result"]

    def op(self, operation, a, b=None):
        x = self.nd("ShaderNodeMath")
        x.operation = operation
        self.brancher(a, x.inputs[0])
        if b is not None:
            self.brancher(b, x.inputs[1])
        return x.outputs[0]

    def couleur(self, canaux):
        cc = self.nd("ShaderNodeCombineColor")
        for i, v in enumerate(canaux):
            self.brancher(v, cc.inputs[i])
        return cc.outputs[0]

    def melange(self, f, ca, cb):
        return [self.plage(f, 0.0, 1.0, ca[i], cb[i]) for i in range(3)]

    def bosse(self, hauteur, force, distance):
        bp = self.nd("ShaderNodeBump")
        bp.inputs["Strength"].default_value = force
        bp.inputs["Distance"].default_value = distance
        self.brancher(hauteur, bp.inputs["Height"])
        self.l.new(bp.outputs["Normal"], self.b.inputs["Normal"])

    def sortie(self, couleur, metal, rugo):
        self.brancher(self.couleur(couleur) if isinstance(couleur, list) else couleur, self.b.inputs["Base Color"])
        self.brancher(metal, self.b.inputs["Metallic"])
        self.brancher(rugo, self.b.inputs["Roughness"])


def masque_arete(g, distance=0.0012, a=0.975, b=0.86):
    """Arêtes saillantes (AO « intérieure »). 1 = arête, 0 = plat."""
    ao = g.nd("ShaderNodeAmbientOcclusion")
    ao.inside = True
    ao.only_local = True
    ao.samples = 16
    ao.inputs["Distance"].default_value = distance
    return g.plage(ao.outputs["AO"], a, b, 0.0, 1.0)


def masque_creux(g, distance=0.0025, a=0.97, b=0.6):
    """Creux (AO extérieure locale) : 1 = fond de creux."""
    ao = g.nd("ShaderNodeAmbientOcclusion")
    ao.only_local = True
    ao.samples = 16
    ao.inputs["Distance"].default_value = distance
    return g.plage(ao.outputs["AO"], a, b, 0.0, 1.0)



# palette (sRGB 0-255) : la lumière du jeu est très vive, donc saturer plutôt qu'éclaircir
P_BASE, P_PALE, P_ROSE, P_POINTE = (255, 230, 222), (255, 192, 200), (246, 114, 152), (218, 46, 108)
OR_ROSE, OR_ROSE_CREUX, OR_ROSE_VIF = (232, 172, 124), (206, 132, 96), (246, 196, 152)
PRUNE, PRUNE_ARETE = (102, 44, 88), (140, 72, 116)
JADE, JADE_BORD = (74, 152, 110), (150, 204, 136)
OR_MIEL, OR_MIEL_CREUX = (228, 180, 90), (190, 128, 62)
ALVEOLE = (104, 46, 92)
COEUR = (255, 200, 84)
GOUTTE = (170, 224, 236)


def rampe(g, t, arrets):
    """dégradé [(position, couleur sRGB)], en linéaire."""
    r = g.nd("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[1].position = arrets[0][0], arrets[-1][0]
    e[0].color, e[1].color = (*lin(arrets[0][1]), 1.0), (*lin(arrets[-1][1]), 1.0)
    for m, c in arrets[1:-1]:
        e.new(m).color = (*lin(c), 1.0)
    g.l.new(t, r.inputs["Fac"])
    sp = g.nd("ShaderNodeSeparateColor")
    g.l.new(r.outputs["Color"], sp.inputs[0])
    return [sp.outputs[i] for i in range(3)]


def triangle(g, v, k):
    """onde triangulaire 0..1..0 de v * k (1 = au milieu de chaque période)."""
    x = g.op("PINGPONG", g.op("MULTIPLY", v, k), 0.5)
    return g.op("MULTIPLY", x, 2.0)


def mat_petale(nom="DL_Petale", c=P_POINTE, nervures=0.36):
    """Pétale satiné : crème rosé à la base -> rose -> magenta à la pointe ; nervures en éventail (couleur + relief)."""
    g = Graphe(nom)
    u, v, f = g.attr("pu"), g.attr("pv"), g.attr("pf")
    n = g.bruit(g.coords((420.0, 420.0, 420.0)), 1.0, 2.0)
    t = g.op("ADD", u, g.op("MULTIPLY", g.op("SUBTRACT", n, 0.5), 0.10))
    av = g.op("ABSOLUTE", v)
    t = g.op("ADD", t, g.op("MULTIPLY", g.op("POWER", av, 2.6), 0.12))         # bords un peu plus roses
    t = g.op("ADD", t, g.op("MULTIPLY", g.op("SUBTRACT", 1.0, f), 0.20))        # dos du pétale plus soutenu
    col = rampe(g, t, [(0.10, P_BASE), (0.42, P_PALE), (0.72, P_ROSE), (1.0, P_POINTE)])
    fin = triangle(g, v, 4.5)
    trait = g.plage(fin, 0.80, 0.97, 0.0, 1.0)
    masque = g.op("MULTIPLY", g.plage(u, 0.02, 0.16, 0.0, 1.0), g.plage(u, 0.78, 0.98, 1.0, 0.0))
    nerv = g.op("MULTIPLY", trait, masque)
    fonce = [lin(c)[0] * 0.86, lin(c)[1] * 0.55, lin(c)[2] * 0.80]
    g.sortie(g.melange(g.op("MULTIPLY", nerv, nervures), col, fonce), 0.0, g.plage(n, 0.3, 0.7, 0.46, 0.54))
    g.bosse(g.op("SUBTRACT", g.op("MULTIPLY", fin, 0.35), nerv), 0.45, 0.00035)
    return g.m


def mat_or(nom, c=OR_ROSE, creux=OR_ROSE_CREUX, vif=OR_ROSE_VIF, metal=1.0, rugo=0.38):
    g = Graphe(nom)
    n = g.bruit(g.coords((160.0, 160.0, 160.0)), 1.0, 3.0)
    ar, cr = masque_arete(g, 0.0010), masque_creux(g, 0.0022)
    col = g.melange(g.op("MULTIPLY", cr, 0.8), g.melange(g.op("MULTIPLY", ar, 0.6), lin(c), lin(vif)), lin(creux))
    g.sortie(col, metal, g.plage(n, 0.3, 0.7, rugo - 0.03, rugo + 0.04))
    return g.m


# ondes d'eau gravées dans la laque : centres (|x|, y, z), rayon, en mètres ; des ronds qui se croisent
ONDES = [(0.0105, 0.0240, 0.0310, 0.0150), (0.0100, -0.0040, 0.0150, 0.0170), (0.0090, -0.0420, 0.0150, 0.0165),
         (0.0140, 0.0370, -0.0220, 0.0200), (0.0140, 0.0480, -0.0440, 0.0180), (0.0130, 0.0310, -0.0580, 0.0190),
         (0.0130, 0.0500, -0.0760, 0.0200), (0.0080, -0.0760, 0.0610, 0.0140), (0.0066, -0.1180, 0.0620, 0.0150),
         (0.0060, -0.1390, 0.0590, 0.0130), (0.0060, -0.1780, 0.0610, 0.0150), (0.0100, 0.0450, 0.0560, 0.0130)]


def mat_laque(nom="DL_Laque", a=PRUNE, b=PRUNE_ARETE, ondes=0.85, rugo=0.36):
    """Laque prune : arêtes plus claires, ondes d'eau à l'or très fin (cercles concentriques qui se croisent)."""
    g = Graphe(nom)
    tc = g.nd("ShaderNodeTexCoord")
    ab = g.nd("ShaderNodeVectorMath")
    ab.operation = "ABSOLUTE"
    g.l.new(tc.outputs["Object"], ab.inputs[0])
    total = None
    for x, y, z, R in ONDES:
        # |y| et |z| seraient faux : on ne replie que x (miroir gauche / droite)
        sp = g.nd("ShaderNodeSeparateXYZ")
        g.l.new(tc.outputs["Object"], sp.inputs[0])
        cb = g.nd("ShaderNodeCombineXYZ")
        g.l.new(g.op("ABSOLUTE", sp.outputs["X"]), cb.inputs[0])
        g.l.new(sp.outputs["Y"], cb.inputs[1])
        g.l.new(sp.outputs["Z"], cb.inputs[2])
        di = g.nd("ShaderNodeVectorMath")
        di.operation = "DISTANCE"
        g.l.new(cb.outputs[0], di.inputs[0])
        di.inputs[1].default_value = (x, y, z)
        d = di.outputs["Value"]
        trait = g.plage(triangle(g, d, 1.0 / 0.0026), 0.84, 0.97, 0.0, 1.0)
        m = g.op("MULTIPLY", trait, g.plage(d, R * 0.45, R, 1.0, 0.0))
        total = m if total is None else g.op("MAXIMUM", total, m)
    total = g.op("MULTIPLY", total, ondes)
    n = g.bruit(g.coords((60.0, 60.0, 60.0)), 1.0, 3.0)
    ar, cr = masque_arete(g, 0.0022, 0.97, 0.80), masque_creux(g, 0.0040)
    fond = g.melange(g.plage(n, 0.3, 0.7, 0.0, 0.35), lin(a), lin(b))
    fond = g.melange(g.op("MULTIPLY", ar, 0.75), fond, lin(b))
    fond = g.melange(g.op("MULTIPLY", cr, 0.35), fond, [c * 0.62 for c in lin(a)])
    g.sortie(g.melange(g.op("MULTIPLY", total, 0.72), fond, lin(OR_ROSE)), g.op("MULTIPLY", total, 0.80), rugo)
    g.bosse(g.op("SUBTRACT", 1.0, total), 0.30, 0.0003)
    return g.m


def mat_jade(nom="DL_Jade"):
    """Feuille de nénuphar : jade -> bord clair, nervures rayonnantes."""
    g = Graphe(nom)
    u, v = g.attr("pu"), g.attr("pv")
    n = g.bruit(g.coords((300.0, 300.0, 300.0)), 1.0, 2.0)
    t = g.op("ADD", g.plage(u, 0.45, 1.0, 0.0, 1.0), g.op("MULTIPLY", g.op("SUBTRACT", n, 0.5), 0.25))
    trait = g.op("MULTIPLY", g.plage(triangle(g, v, 7.0), 0.0, 0.16, 1.0, 0.0), g.plage(u, 0.05, 0.9, 1.0, 0.25))
    col = g.melange(g.op("MULTIPLY", trait, 0.55), g.melange(t, lin(JADE), lin(JADE_BORD)), lin(JADE_BORD))
    g.sortie(col, 0.0, 0.50)
    g.bosse(trait, 0.35, 0.0003)
    return g.m


def mat_simple(nom, c, metal, rugo, bruit=0.0):
    g = Graphe(nom)
    if bruit:
        n = g.bruit(g.coords((200.0, 200.0, 200.0)), 1.0, 3.0)
        g.sortie(g.melange(g.plage(n, 0.3, 0.7, 0.0, 1.0), lin(c), [x * (1.0 - 3.0 * bruit) for x in lin(c)]), metal,
                 g.plage(n, 0.3, 0.7, rugo - bruit / 2, rugo + bruit / 2))
    else:
        g.sortie(list(lin(c)), metal, rugo)
    return g.m


def mat_receptacle(nom="DL_Receptacle"):
    """Or miel du réceptacle : sillons entre les lobes plus profonds (attribut sl), fines stries verticales."""
    g = Graphe(nom)
    s = g.attr("sl")
    n = g.bruit(g.coords((220.0, 60.0, 220.0)), 1.0, 3.0)
    ar = masque_arete(g, 0.0012)
    _, y, _ = g.xyz()
    long_ = g.op("MULTIPLY", g.plage(y, CY0 + 0.0030, CY0 + 0.0120, 0.0, 1.0), g.plage(y, CY1 - 0.0100, CY1 - 0.0030, 1.0, 0.0))
    cote = g.op("MULTIPLY", g.plage(triangle(g, g.attr("an"), 2.0), 0.80, 0.98, 0.0, 1.0), long_)
    col = g.melange(g.op("MULTIPLY", s, 0.85), lin(OR_MIEL), lin(OR_MIEL_CREUX))
    col = g.melange(g.op("MULTIPLY", ar, 0.45), col, lin((248, 212, 132)))
    col = g.melange(g.op("MULTIPLY", cote, 0.60), col, lin((166, 98, 44)))
    g.sortie(col, 0.70, g.plage(n, 0.3, 0.7, 0.37, 0.45))
    g.bosse(g.op("SUBTRACT", g.op("MULTIPLY", n, 0.15), cote), 0.50, 0.0004)
    return g.m


def mat_lueur(nom, c, force):
    g = Graphe(nom)
    g.sortie(list(lin(c)), 0.0, 0.4)
    g.b.inputs["Emission Color"].default_value = B["srgb"](c)
    g.b.inputs["Emission Strength"].default_value = force
    return g.m


def mat_goutte(nom="DL_Goutte"):
    g = Graphe(nom)
    g.sortie(list(lin(GOUTTE)), 0.0, 0.04)
    g.b.inputs["Transmission Weight"].default_value = 0.75
    g.b.inputs["IOR"].default_value = 1.33
    g.b.inputs["Emission Color"].default_value = B["srgb"](GOUTTE)
    g.b.inputs["Emission Strength"].default_value = 0.10
    return g.m


def creer_materiaux():
    return {
        "Laque": mat_laque(),
        "Petale": mat_petale(),
        "Or": mat_or("DL_OrRose"),
        "Miel": mat_receptacle(),
        "Alveole": mat_simple("DL_Alveole", ALVEOLE, 0.0, 0.42, 0.05),
        "Jade": mat_jade(),
        "Laiton": mat_simple("DL_Culot", (238, 184, 92), 0.9, 0.36, 0.05),
        "Graine": mat_simple("DL_Graine", (196, 150, 92), 0.2, 0.46, 0.06),
        "Perle": mat_simple("DL_Perle", (250, 150, 188), 0.0, 0.30),
        "Ame": mat_simple("DL_Ame", (58, 34, 56), 0.0, 0.65),
        "Coeur": mat_lueur("DL_Coeur", COEUR, 0.8),
        "Goutte": mat_goutte(),
    }


# =================================================================== COTES (mètres)
ZB = 0.060                          # axe du canon = chambre du haut
OFF_CH = 0.0135                     # rayon du cercle des chambres
ZC = ZB - OFF_CH                    # 0.0465 : axe du barillet
CY0, CY1 = -0.0425, 0.0055          # face avant / face arrière du barillet
YC = (CY0 + CY1) / 2.0
R_CH = 0.0047
VISEE_Z = 0.0900                    # Marqueur_Visee (caméra de visée)
Z_CRAN = 0.0852                     # fond du cran de mire
Y_CRAN = 0.0130
Z_GUIDON = 0.0897                   # sommet du guidon-bourgeon
Y_GUIDON = -0.2010
R_TIGE = 0.0021
Y_TIGE1 = -0.0640                   # bout de la tige d'éjection
PRISE = Vector((0.0, 0.028, -0.014))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DETENTE = Vector((0.0, -0.0075, 0.0115))
AXE_GRUE = Vector((0.0090, -0.0455, 0.0140))
CAM_ADS = Vector((0.0, 0.3367, VISEE_Z))
BOUT = Vector((0.0, -0.235, ZB))

# --- grands lotus : centre de la base et axe (flanc gauche) ; le droit est le miroir
LOTUS_C = Vector((0.0246, 0.0300, 0.0502))
LOTUS_N = Vector((0.78, 0.50, 0.375)).normalized()
# (rayon de charnière, longueur, largeur, inclinaison modélisée, fermé, grand ouvert) ; angles de la corde / axe de la fleur
EXT = [dict(r=0.0050, L=0.0178, W=0.0170, mod=40.0, ferme=-8.0, ouvert=80.0),      # rang du dessus (pétales 1, 3, 5)
       dict(r=0.0063, L=0.0183, W=0.0174, mod=49.0, ferme=-5.0, ouvert=88.0)]      # rang du dessous (2, 4, 6)
INT = dict(L=0.0152, W=0.0106, mod=25.0, ferme=-9.0, ouvert=52.0)
R_INT = (0.0026, 0.0034, 0.0026, 0.0034, 0.0041)
# --- bouche
Y_BOUCHE = -0.2130
R_BOUCHE = 0.0066
BOUCHE = dict(L=0.0245, W=0.0122, mod=-6.0, ferme=-13.0, ouvert=50.0)
L_BOUCHE_HAUT = 0.0165
AXE_BOUCHE = Vector((0.0, Y_BOUCHE, ZB))


def base_radiale(n, vers=(0.0, 0.0, 1.0)):
    """(e0, e1) : repère orthonormé du plan de la fleur ; e0 = « haut » projeté."""
    n = Vector(n).normalized()
    e0 = Vector(vers)
    e0 = (e0 - n * e0.dot(n)).normalized()
    return e0, n.cross(e0).normalized()


def lotus_petales(cote):
    """Liste ordonnée (nom, charnière P, axe a, direction radiale e, réglages, index) des 11 pétales d'un flanc.
    cote = +1 : gauche (+X), -1 : droit (miroir exact)."""
    n = Vector(LOTUS_N)
    e0, e1 = base_radiale(n)
    out = []
    lettre = "G" if cote > 0 else "D"
    mir = lambda v: Vector((v.x * cote, v.y, v.z))
    for i in range(6):
        k = EXT[i % 2]
        a = math.radians(60.0 * i + 30.0)
        e = e0 * math.cos(a) + e1 * math.sin(a)
        P = LOTUS_C + e * k["r"]
        out.append(("Lotus_%s_Ext_%d" % (lettre, i + 1), mir(P), mir(e), k, i))
    for i in range(5):
        a = math.radians(72.0 * i + 60.0)
        e = e0 * math.cos(a) + e1 * math.sin(a)
        P = LOTUS_C + e * R_INT[i] + n * 0.0012
        out.append(("Lotus_%s_Int_%d" % (lettre, i + 1), mir(P), mir(e), INT, i))
    return out, mir(n), mir(LOTUS_C)


# ------------------------------------------------------------------ pièces, coupes, figer
PIECES = []
COUPEURS = []
MAT = {}


def piece(nom, construire, groupe, mat, biseau=0.0, segs=2, angle=30, profil=0.5, lisse=True, pondere=False, vif=50,
          recalc=True):
    """mat = clé de matériau, ou liste de clés (les faces choisissent par material_index)."""
    bm = bmesh.new()
    construire(bm)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = lisse
    if vif:
        lim = math.radians(vif)
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
                e.smooth = False
    o = B["obj_bm"](nom, bm)
    for cle in ([mat] if isinstance(mat, str) else mat):
        o.data.materials.append(MAT[cle])
    rec = dict(o=o, groupe=groupe, reglage=(biseau, segs, angle, profil, pondere), coupes=[])
    PIECES.append(rec)
    rafraichir(0.04)
    return rec


def _morceaux(bm):
    vus, out = set(), []
    for v in bm.verts:
        if v.index in vus:
            continue
        pile, comp = [v], []
        vus.add(v.index)
        while pile:
            a = pile.pop()
            comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in vus:
                    vus.add(b.index)
                    pile.append(b)
        out.append(comp)
    return out


def couper(rec, construire, mat=None, apres=False):
    """Creuse la pièce (booléen EXACT, morceaux répartis en lots sans chevauchement) ; le coupeur reçoit le matériau
    de la cible (ou mat) : pas de slot vide au bake."""
    bm = bmesh.new()
    construire(bm)
    bm.verts.index_update()
    comps = _morceaux(bm)
    boites = []
    for comp in comps:
        lo = Vector((min(v.co.x for v in comp), min(v.co.y for v in comp), min(v.co.z for v in comp)))
        hi = Vector((max(v.co.x for v in comp), max(v.co.y for v in comp), max(v.co.z for v in comp)))
        boites.append((lo, hi))
    lots = []
    for i, (lo, hi) in enumerate(boites):
        for lot in lots:
            if all(any(hi[k] < boites[j][0][k] - 1e-6 or lo[k] > boites[j][1][k] + 1e-6 for k in range(3)) for j in lot):
                lot.append(i)
                break
        else:
            lots.append([i])
    for lot in lots:
        b2 = bmesh.new()
        garder = set()
        for i in lot:
            garder.update(v.index for v in comps[i])
        me_tmp = bpy.data.meshes.new("tmp")
        bm.to_mesh(me_tmp)
        b2.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)
        b2.verts.ensure_lookup_table()
        bmesh.ops.delete(b2, geom=[v for v in b2.verts if v.index not in garder], context="VERTS")
        bmesh.ops.recalc_face_normals(b2, faces=b2.faces)
        c = B["obj_bm"](rec["o"].name + "_coupe", b2)
        c.data.materials.append(MAT[mat] if mat else rec["o"].data.materials[0])
        c.display_type = "WIRE"
        c.hide_render = True
        if EN_DIRECT:
            c.hide_set(True)
        COUPEURS.append(c)
        rec["coupes"].append((c, apres))
    bm.free()


def figer():
    for rec in PIECES:
        o = rec["o"]
        b, s, a, prof, pond = rec["reglage"]

        def booleen(c):
            m = o.modifiers.new("Coupe", "BOOLEAN")
            m.operation = "DIFFERENCE"
            m.solver = "EXACT"
            m.use_self = True
            m.material_mode = "TRANSFER"
            m.object = c
        for c, apres in rec["coupes"]:
            if not apres:
                booleen(c)
        if b > 0:
            m = o.modifiers.new("Biseau", "BEVEL")
            m.width = b
            m.segments = int(s)
            m.limit_method = "ANGLE"
            m.angle_limit = math.radians(a)
            m.use_clamp_overlap = True
            m.profile = prof
            m.harden_normals = True
        for c, apres in rec["coupes"]:
            if apres:
                booleen(c)
        if pond:
            w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
            w.keep_sharp = True
            w.weight = 50
        t = o.modifiers.new("Tri", "TRIANGULATE")
        t.min_vertices = 4
        t.keep_custom_normals = True
    vl = SCENE.view_layers[0]                     # NOTRE scène, jamais la scène active d'un autre
    vl.update()
    deps = vl.depsgraph
    groupes, detail = {}, {}
    for rec in PIECES:
        o = rec["o"]
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        cle = (rec["groupe"], B["base"](o.name))
        detail[cle] = detail.get(cle, 0) + sum(len(p.vertices) - 2 for p in me.polygons)
        n = bpy.data.objects.new(rec["groupe"], me)
        COLL.objects.link(n)
        groupes.setdefault(rec["groupe"], []).append(n)
    for rec in PIECES:
        me = rec["o"].data
        bpy.data.objects.remove(rec["o"], do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    for c in COUPEURS:
        me = c.data
        bpy.data.objects.remove(c, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    finaux = {}
    for g, objs in groupes.items():
        if len(objs) > 1:
            with ctx(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
                bpy.ops.object.join()
        j = objs[0]
        j.name = g
        j.data.name = g
        finaux[g] = j
    return finaux, detail



def miroir(f):
    """construit f(bm, s) pour les deux flancs (s = +1 : flanc gauche +X, s = -1 : flanc droit -X)."""
    return lambda bm: (f(bm, 1.0), f(bm, -1.0))


# =================================================================== CONTOURS
# chien : même axe et même course que les autres Sheriffs, crête plus basse (la carcasse est plus basse)
CHIEN = [(0.0132, 0.0660), (0.0132, 0.0480), (0.0150, 0.0385), (0.0195, 0.0325), (0.0250, 0.0318), (0.0298, 0.0350),
         (0.0312, 0.0420), (0.0318, 0.0510), (0.0345, 0.0595), (0.0392, 0.0665), (0.0440, 0.0715), (0.0490, 0.0755),
         (0.0535, 0.0795), (0.0555, 0.0832), (0.0530, 0.0838), (0.0480, 0.0815), (0.0410, 0.0795), (0.0330, 0.0775),
         (0.0240, 0.0740), (0.0170, 0.0700)]
X_CHIEN = 0.0030


def contour_balaye(profil, marge=0.0007):
    """Volume balayé par le chien de abattu (0) à armé (-0,42 rad autour de AxeChien), + marge."""
    pts = []
    for k in range(7):
        t = -0.42 * k / 6
        c, s = math.cos(t), math.sin(t)
        for (y, z) in spline(profil, 2, ferme=True):
            ry, rz = y - AXE_CHIEN.y, z - AXE_CHIEN.z
            yy, zz = AXE_CHIEN.y + c * ry - s * rz, AXE_CHIEN.z + s * ry + c * rz
            for k2 in range(8):
                a = math.pi * k2 / 4
                pts.append((yy + marge * math.cos(a), zz + marge * math.sin(a)))
    return enveloppe(pts)


# crosse : lignes de prise validées en jeu (celles du Service), silhouette plus fine
AVANT_CROSSE = [(0.0125, 0.0025), (0.0150, -0.0060), (0.0178, -0.0170), (0.0196, -0.0300), (0.0212, -0.0450),
                (0.0240, -0.0610), (0.0285, -0.0750), (0.0335, -0.0870), (0.0395, -0.0970), (0.0470, -0.1035)]
ARRIERE_CROSSE = [(0.0493, 0.0270), (0.0522, 0.0120), (0.0565, -0.0060), (0.0608, -0.0260), (0.0632, -0.0460),
                  (0.0645, -0.0640), (0.0660, -0.0800), (0.0668, -0.0930), (0.0630, -0.1020), (0.0555, -0.1062)]
LARGEUR_CR = [0.0114, 0.0126, 0.0138, 0.0145, 0.0148, 0.0148, 0.0146, 0.0142, 0.0138, 0.0135, 0.0133, 0.0131, 0.0126,
              0.0114, 0.0096, 0.0072, 0.0046]
EXPOSANT = [2.6, 2.5, 2.4, 2.4, 2.4, 2.3, 2.2, 2.1]
K_CROSSE, N_CROSSE = 15, 20


def anneaux_crosse(K=K_CROSSE, N=N_CROSSE, gonfle=0.0):
    av = reechantillonner(spline(AVANT_CROSSE, 4), K + 1)
    ar = reechantillonner(spline(ARRIERE_CROSSE, 4), K + 1)
    out = []
    for k in range(K + 1):
        s = k / K
        F, Bk = av[k], ar[k]
        mid, demi = (F + Bk) / 2, (Bk - F) / 2
        dl = demi.length
        demi = demi * ((dl + gonfle) / dl)
        W, ex = interp(LARGEUR_CR, s) + gonfle, interp(EXPOSANT, s)
        ring = []
        for i in range(N):
            ph = 2 * math.pi * i / N
            c, sn = math.cos(ph), math.sin(ph)
            u = math.copysign(abs(c) ** (2 / ex), c)
            xx = math.copysign(abs(sn) ** (2 / ex), sn)
            q = mid + demi * u
            ring.append(Vector((W * xx, q.x, q.y)))
        out.append(ring)
    return out, av, ar


def _crosse(bm):
    anneaux, av, ar = anneaux_crosse()
    rv = [[bm.verts.new(p) for p in ring] for ring in anneaux]
    N = N_CROSSE
    for r0, r1 in zip(rv, rv[1:]):
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rv[0])))
    bm.faces.new(rv[-1])


# =================================================================== CONSTRUCTION
MAT.update(creer_materiaux())
if EN_DIRECT:
    B["montrer"](Vector((0.0, -0.07, 0.005)), 0.50)
print("matériaux prêts (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 1) CARCASSE : brins de laque fondus
BRIN = mm([(3.8, -70, 65.5, 3.4, 3.4), (5.4, -61, 70.3, 3.9, 3.6), (6.9, -48, 73.6, 4.1, 3.6), (7.7, -30, 75.0, 4.1, 3.5),
           (7.9, -10, 75.2, 4.2, 3.6), (8.2, 8, 75.4, 4.6, 4.1), (8.6, 21, 74.2, 4.7, 4.6), (8.8, 32, 68.6, 4.5, 4.9),
           (8.7, 40, 58.5, 4.4, 5.0), (8.2, 44, 46.0, 4.5, 5.4), (7.4, 45.3, 33.5, 4.9, 5.9), (5.8, 44.6, 21.0, 5.2, 6.4),
           (3.6, 42.5, 9.0, 5.0, 6.0), (2.0, 39.0, -2.0, 3.6, 4.0)])
NOYAU_ARR = mm([(0, 31.0, 1.0, 11.4, 17.5), (0, 30.2, 10.0, 11.8, 18.2), (0, 27.8, 20.0, 11.2, 17.6), (0, 24.6, 31.0, 10.0, 15.2),
                (0, 20.8, 42.0, 9.2, 12.2), (0, 17.8, 53.0, 8.6, 9.4), (0, 15.8, 63.0, 8.0, 7.8), (0, 15.0, 72.0, 7.4, 6.8)])
BRIN_BAS = mm([(0, 32, 9.0, 10.0, 6.8), (0, 14, 13.4, 9.8, 6.2), (0, -4, 14.0, 9.4, 5.3), (0, -22, 13.4, 9.2, 4.8),
               (0, -38, 14.4, 9.2, 5.0), (0, -51, 18.6, 8.6, 5.2), (0, -62, 27.0, 7.4, 4.9), (0, -70, 37.5, 6.2, 4.5),
               (0, -78, 47.0, 5.2, 4.2), (0, -88, 53.0, 4.6, 3.8), (0, -99, 56.0, 4.0, 3.2)])


def _carcasse_brute(bm):
    for s in (1.0, -1.0):
        bm_tube_ell(bm, [(p[0] * s,) + p[1:] for p in lisse_nd(BRIN, 4)], seg=16)
    # noyau : section dans le plan horizontal, b le long de y
    pts = lisse_nd(NOYAU_ARR, 4)
    rings = []
    for x, y, z, a, b in pts:
        ring = []
        for k in range(24):
            t = 2 * math.pi * k / 24
            c, sn = math.cos(t), math.sin(t)
            ex = 2.5
            ring.append(bm.verts.new((a * math.copysign(abs(c) ** (2 / ex), c),
                                      y + b * math.copysign(abs(sn) ** (2 / ex), sn), z)))
        rings.append(ring)
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(24):
            bm.faces.new((A_[k], A_[(k + 1) % 24], B_[(k + 1) % 24], B_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bm_tube_ell(bm, lisse_nd(BRIN_BAS, 4), seg=16, ex=2.3)
    # bague du canon et petit pont de la hausse
    bm_tube_ell(bm, mm([(0, -44.0, 60, 9.0, 9.0), (0, -52, 60, 10.0, 10.0), (0, -62, 60, 9.8, 9.8), (0, -72, 60, 8.8, 8.8),
                        (0, -76, 60, 8.0, 8.0)]), seg=20)
    bm_tube_ell(bm, mm([(-9, 13, 77.2, 4.8, 3.2), (0, 13, 78.6, 5.0, 3.4), (9, 13, 77.2, 4.8, 3.2)]), seg=12, cote=(0, 1, 0))


def fondre(nom, construire, voxel=0.0006, lissages=14, triangles=3400):
    """Union organique : remaillage voxel + lissage (congés naturels aux jonctions), puis allègement symétrique.
    Renvoie (maillage léger, maillage dense) ; le dense sert à cuire le galbe dans la carte normale."""
    bm = bmesh.new()
    construire(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = B["obj_bm"]("tmp_" + nom, bm)
    r = o.modifiers.new("R", "REMESH")
    r.mode = "VOXEL"
    r.voxel_size = voxel
    s = o.modifiers.new("S", "SMOOTH")
    s.factor, s.iterations = 0.5, lissages
    vl = SCENE.view_layers[0]
    vl.update()

    def evaluer():
        vl.update()
        return bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph), depsgraph=vl.depsgraph)
    dense = evaluer()
    n = sum(len(p.vertices) - 2 for p in dense.polygons)
    d = o.modifiers.new("D", "DECIMATE")
    d.ratio = triangles / n
    d.use_symmetry = True
    d.symmetry_axis = "X"
    leger = evaluer()
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
    print("fondu %s : %d -> %d triangles" % (nom, n, sum(len(p.vertices) - 2 for p in leger.polygons)))
    return leger, dense


TRI_CARCASSE = int(os.environ.get("DL_TRI_CARCASSE", "2700"))
ME_LEGER, ME_DENSE = fondre("Carcasse", _carcasse_brute, triangles=TRI_CARCASSE)
carcasse = piece("Carcasse", lambda bm: bm.from_mesh(ME_LEGER), "Corps_Carcasse", "Laque", vif=0)
dense = None
if not EN_DIRECT and ETAPES == "tout":              # (long : booléens sur 160 000 triangles)
    dense = piece("Dense", lambda bm: bm.from_mesh(ME_DENSE), "DENSE", "Laque", vif=0)


def _coupe_carcasse_1(bm):
    bm_cyl(bm, 0.0222, -0.0434, 0.0078, (0.0, ZC), seg=40)                              # fenêtre du barillet
    bm_boite(bm, (0.0042, -0.0488, 0.0060), (0.05, -0.0422, 0.0400))                    # logement de la grue
    bm_prisme(bm, contour_balaye(CHIEN), -0.0038, 0.0038)                               # fente du chien
    bm_boite(bm, (-0.0032, -0.0135, 0.0000), (0.0032, 0.0020, 0.0165))                  # fente de la détente


def _coupe_carcasse_2(bm):
    bm_boite(bm, (-0.0052, -0.0488, 0.0390), (0.05, -0.0422, 0.0524))                   # moyeu de la grue


for rec in (carcasse, dense):
    if rec:
        couper(rec, _coupe_carcasse_1)
        couper(rec, _coupe_carcasse_2)

# ------------------------------------------------------------------ 2) CANON : une tige de laque, ses bagues d'or, l'âme
CANON = [(-0.0434, 0.0052), (-0.0434, 0.0072), (-0.0445, 0.0080), (-0.0700, 0.0080), (-0.0850, 0.0073), (-0.1050, 0.0067),
         (-0.1300, 0.0063), (-0.1550, 0.0061), (-0.1800, 0.0061), (-0.1980, 0.0063), (-0.2070, 0.0068), (-0.2128, 0.0074),
         (-0.2136, 0.0070), (-0.2136, 0.0047)]
AME = [(-0.1900, 0.0044), (-0.1900, 0.0001)]
piece("Canon", lambda bm: bm_revolution(bm, CANON + AME + [(-0.0470, 0.0001), (-0.0470, 0.0046)], 16, (0.0, ZB),
                                        mats=[0] * 13 + [1, 1, 1, 1, 1]), "Corps_Canon", ["Laque", "Ame"], vif=48)


def bague(bm, y, r, l=0.0022, e=0.0011, seg=18):
    bm_revolution(bm, [(y - l / 2, r - 0.0006), (y - l / 3, r + e), (y + l / 3, r + e), (y + l / 2, r - 0.0006)], seg, (0.0, ZB))


piece("Bagues", lambda bm: (bague(bm, -0.0775, 0.0080, 0.0030, 0.0014), bague(bm, -0.2055, 0.0066, 0.0024, 0.0010),
                            bague(bm, -0.2090, 0.0070, 0.0020, 0.0008)), "Corps_Canon", "Or", vif=60)


# collerette de sépales d'or sous le bouton de la bouche
def _collerette(bm):
    for i in range(5):
        a = math.radians(90.0 + 72.0 * i + 36.0)
        e = Vector((math.cos(a), 0.0, math.sin(a)))
        petale(bm, (e.x * 0.0070, Y_BOUCHE + 0.0046, ZB + e.z * 0.0070), (0, -1, 0), e, 0.0100, 0.0070, 30.0,
               courbe=20.0, reflet_deg=45.0, creux=40.0, ep=0.0006, us=US_MINI, nv=2, onde=0.0, tranche=False)


piece("Collerette", _collerette, "Corps_Canon", "Or", vif=60)


# guidon : bourgeon d'or au bout de la tige maîtresse (Y_GUIDON), pointe à Z_GUIDON
def _guidon(bm):
    bm_rev_axe(bm, [(0.0, 0.0012), (0.0014, 0.0022), (0.0034, 0.0024), (0.0058, 0.0017), (0.0078, 0.0008), (0.0086, 0.0)], 8,
               (0.0, Y_GUIDON, Z_GUIDON - 0.0086), (0.0, 0.0, 1.0), rot0=math.pi / 8)
    for s in (1.0, -1.0):                          # deux sépales qui le tiennent
        petale(bm, (0.0014 * s, Y_GUIDON, Z_GUIDON - 0.0092), (0, 0, 1), (s, 0, 0), 0.0058, 0.0044, 16.0, courbe=40.0,
               reflet_deg=40.0, creux=36.0, ep=0.0005, us=US_MINI, nv=2, onde=0.0, tranche=False)
    P = spline([(0.0, Y_GUIDON + 0.0140, ZB + 0.0050), (0.0, Y_GUIDON + 0.0050, ZB + 0.0090), (0.0, Y_GUIDON + 0.0004, ZB + 0.0150),
                (0.0, Y_GUIDON, Z_GUIDON - 0.0080)], 3)
    bm_tube(bm, P, [0.0021 - 0.0007 * i / (len(P) - 1) for i in range(len(P))], seg=7)


piece("Guidon", _guidon, "Corps_Canon", "Or", vif=0)

# ------------------------------------------------------------------ 3) TIGES D'OR ROSE
TIGE_G = [(5.6, 51.5, 24), (6.3, 51.2, 36), (6.9, 49.0, 48), (7.3, 45.0, 59), (7.8, 36.5, 70.5), (8.2, 24, 77.6),
          (8.2, 8, 78.3), (7.9, -12, 77.6), (7.3, -32, 77.4), (5.6, -50, 77.6), (2.8, -66, 77.4), (0.4, -84, 76.2),
          (-1.0, -104, 75.6), (0.3, -126, 75.6), (1.1, -148, 76.0), (0.2, -168, 76.4), (0.0, -184, 76.8), (0.0, -195, 77.6),
          (0.0, -201, 78.6)]
TIGE_D = [(-5.6, 51.5, 24), (-6.3, 51.2, 36), (-6.9, 49.0, 48), (-7.3, 45.0, 59), (-7.8, 36.5, 70.5), (-8.2, 24, 77.6),
          (-8.2, 8, 78.3), (-7.9, -12, 77.6), (-7.3, -32, 77.4), (-5.4, -50, 76.6), (-0.8, -66, 73.6)]


def vrille(y0, y1, tours, a0, marge, n):
    """hélice posée sur le canon (rayon du canon + marge)."""
    prof = [(a, r) for a, r in CANON[2:12]]

    def rc(y):
        for (ya, ra), (yb, rb) in zip(prof, prof[1:]):
            if yb <= y <= ya:
                return ra + (rb - ra) * (ya - y) / (ya - yb)
        return prof[-1][1]
    out = []
    for k in range(n + 1):
        t = k / n
        y = y0 + (y1 - y0) * t
        a = a0 + 2 * math.pi * tours * t
        r = rc(y) + marge
        out.append((r * math.cos(a), y, ZB + r * math.sin(a)))
    return out


def _tiges(bm):
    P = spline(mm(TIGE_G), 2)
    n = len(P)
    bm_tube(bm, P, [0.0024 - 0.0010 * (i / (n - 1)) for i in range(n)], seg=6)
    V = vrille(-0.0830, -0.2030, 1.75, math.radians(62), 0.0008, 26)
    P = spline(mm(TIGE_D), 2)
    P = P[:-1] + [tuple(p) for p in reechantillonner(spline([P[-1], (0.0032, -0.0755, 0.0695), V[0]], 4), 4)][:-1] + V
    n = len(P)
    bm_tube(bm, P, [max(0.0010, 0.0024 - 0.0017 * (i / (n - 1)) ** 0.8) for i in range(n)], seg=5)


piece("Tiges", _tiges, "Corps_Tiges", "Or", vif=0)

# pontet : une tige recourbée, avec sa petite vrille à l'avant
PONTET = [(-44.0, 12.0), (-48.6, 4.0), (-50.0, -6.5), (-45.6, -18.0), (-29.0, -26.6), (-9.0, -25.6), (5.5, -16.5), (12.0, -4.0), (13.5, 6.0)]


def _pontet(bm):
    P = spline([(y / 1000, z / 1000) for y, z in PONTET], 2)
    n = len(P)
    bm_tube_ell(bm, [(0.0, y, z, 0.0034 - 0.0008 * abs(2 * i / (n - 1) - 1.0), 0.0021) for i, (y, z) in enumerate(P)], seg=7)
    T = [(0, -49.8, -5.0), (0.4, -54.5, -9.5), (1.0, -61.0, -8.6), (1.6, -64.6, -2.6), (2.0, -62.0, 3.2), (2.2, -56.8, 3.0),
         (2.2, -55.2, -1.2), (2.0, -58.2, -3.2)]
    P = spline(mm(T), 2)
    n = len(P)
    bm_tube(bm, P, [0.0017 - 0.0010 * i / (n - 1) for i in range(n)], seg=6)


piece("Pontet", _pontet, "Corps_Tiges", "Or", vif=0)


# tige porteuse de chaque grand lotus + réceptacle d'or (calice) sous les pétales
def _porteuse(bm, s):
    n = Vector((LOTUS_N.x * s, LOTUS_N.y, LOTUS_N.z))
    C = Vector((LOTUS_C.x * s, LOTUS_C.y, LOTUS_C.z))
    pts = [Vector((0.0070 * s, 0.0270, 0.0400)), Vector((0.0118 * s, 0.0262, 0.0425)), C - n * 0.0062, C - n * 0.0030]
    P = spline([tuple(p) for p in pts], 2)
    m = len(P)
    bm_tube(bm, P, [0.0036 - 0.0008 * math.sin(math.pi * i / (m - 1)) for i in range(m)], seg=8)
    bm_rev_axe(bm, [(-0.0044, 0.0028), (-0.0034, 0.0052), (-0.0018, 0.0070), (-0.0004, 0.0076), (0.0004, 0.0068), (0.0002, 0.0)],
               12, C, n)


piece("Porteuses", miroir(_porteuse), "Corps_Tiges", "Or", vif=60)


# feuille d'or qui court dans le dos de la crosse
def _dos_crosse(bm):
    _, av, ar = anneaux_crosse()
    P = [(0.0, p.x + 0.0002, p.y) for p in ar[0:14]]
    n = len(P)
    bm_tube_ell(bm, [(x, y, z, 0.0030 - 0.0012 * i / (n - 1), 0.0016) for i, (x, y, z) in enumerate(P)], seg=6)


piece("Dos_Crosse", _dos_crosse, "Corps_Tiges", "Or", vif=0)


def _anneau_haut(bm):
    """la couture carcasse / crosse disparaît sous une tige d'or nouée autour."""
    r, _, _ = anneaux_crosse(gonfle=0.0006)
    P = [tuple(r[0][i].lerp(r[1][i], 0.10)) for i in range(N_CROSSE)]
    P = P + P[:2]
    bm_tube(bm, P, [0.0017] * len(P), seg=5)


piece("Anneau_Haut", _anneau_haut, "Corps_Tiges", "Or", vif=0)


def _rinceau(bm, s):
    """une tige fine serpente sur chaque flanc de la crosse et porte deux feuilles d'or."""
    b2 = bmesh.new()
    _crosse(b2)
    b2.normal_update()
    t = BVHTree.FromBMesh(b2)

    def sur(y, z, h=0.0004):
        p, n_, _, _ = t.ray_cast(Vector((0.05 * s, y / 1000.0, z / 1000.0)), Vector((-s, 0, 0)))
        return p + n_ * (h if n_.x * s > 0 else -h), (n_ if n_.x * s > 0 else -n_)
    ch = reechantillonner(spline([(16.0, 2.5), (26.0, -10.5), (42.0, -23.0), (50.0, -36.0), (47.0, -50.0), (39.0, -61.0), (37.0, -73.0),
                                  (43.0, -83.0)], 8), 22)
    P = [sur(*q)[0] for q in ch]
    m = len(P)
    bm_tube(bm, P, [0.0017 - 0.0007 * i / (m - 1) for i in range(m)], seg=4, haut=(s, 0, 0))
    for (y, z), (dy, dz), L in (((45.0, -26.0), (-0.75, -1.0), 0.0170), ((43.5, -56.0), (0.55, -1.0), 0.0170)):
        p, n_ = sur(y, z, 0.0012)
        d = Vector((0.0, dy, dz)).normalized()
        ligne = [sur((p.y + d.y * L * q) * 1000, (p.z + d.z * L * q) * 1000, 0.0006 + 0.0013 * math.sin(math.pi * q))[0]
                 for q in (0.0, 0.25, 0.5, 0.75, 1.0)]
        petale_couche(bm, ligne, d.cross(n_), L * 0.46, creux=26.0, ep=0.0009, us=US_MINI, nv=2, vers=-n_, onde=0.0, tranche=False)
    b2.free()


piece("Rinceaux", miroir(_rinceau), "Corps_Tiges", "Or", vif=60)

# hausse : une feuille de nénuphar d'or, dressée face au tireur ; sa fente naturelle EST le cran de mire
def _hausse(bm):
    nenuphar(bm, (0.0, Y_CRAN, Z_CRAN), (0.0, 1.0, 0.10), 0.0074, (0.0, 0.0, 1.0), coupe=-0.10, sect=14, rayons=(0.55, 1.0),
             fente=72.0, ep=0.0016)
    bm_tube_ell(bm, [(-0.0050, Y_CRAN, 0.0802, 0.0024, 0.0016), (0.0, Y_CRAN, 0.0808, 0.0030, 0.0020),
                     (0.0050, Y_CRAN, 0.0802, 0.0024, 0.0016)], seg=8, cote=(0, 1, 0))


piece("Hausse", _hausse, "Corps_Tiges", "Or", vif=60)
print("carcasse, canon, tiges (%.1f s)" % (time.time() - T0))


# ------------------------------------------------------------------ 4) GRANDS PÉTALES FIXES
def _quille(bm):
    """trois grands pétales couchés sous le canon : ils partent du brin bas et embrassent le canon."""
    def ligne(ang, y0, y1, r0, rm, r1):
        a = math.radians(ang)
        d = Vector((math.cos(a), 0.0, math.sin(a)))
        pts = []
        for t, r in ((0.0, r0), (0.22, (r0 + rm) * 0.52), (0.50, rm), (0.78, (rm + r1) * 0.53), (1.0, r1)):
            pts.append(tuple(Vector((0.0, y0 + (y1 - y0) * t, ZB)) + d * r))
        return spline(pts, 8)
    us = (0.0, 0.08, 0.20, 0.36, 0.52, 0.68, 0.82, 0.93, 1.0)
    for ang, y0, y1, r0, rm, r1, W, ph in ((-28.0, -0.0790, -0.1400, 0.0085, 0.0150, 0.0105, 0.0205, 0.0),
                                           (208.0, -0.0790, -0.1400, 0.0085, 0.0150, 0.0105, 0.0205, 2.0),
                                           (-90.0, -0.0740, -0.1640, 0.0110, 0.0185, 0.0105, 0.0250, 1.0)):
        a = math.radians(ang)
        petale_couche(bm, ligne(ang, y0, y1, r0, rm, r1), (math.sin(a), 0.0, -math.cos(a)), W, creux=52.0, ep=0.0014,
                      us=us, nv=6, vers=(-math.cos(a), 0.0, -math.sin(a)), onde=0.0004, phase=ph)


piece("Quille", _quille, "Corps_Petales", "Petale", vif=60)


def _talon(bm):
    """la crosse finit en grand pétale qui s'enroule vers l'arrière ; deux pétales plus courts tiennent le talon."""
    L = spline(mm([(0, 30.5, -86.5), (0, 34.5, -96.0), (0, 42.0, -105.0), (0, 53.5, -111.4), (0, 66.0, -113.6), (0, 77.5, -111.4),
                   (0, 86.0, -106.0), (0, 91.0, -99.6), (0, 92.6, -93.6)]), 6)
    us = (0.0, 0.11, 0.24, 0.37, 0.50, 0.62, 0.73, 0.83, 0.92, 1.0)
    prof = [(0.0, 0.52), (0.14, 0.84), (0.32, 1.0), (0.50, 0.97), (0.66, 0.78), (0.80, 0.52), (0.91, 0.26), (1.0, 0.0)]
    petale_couche(bm, L, (1, 0, 0), 0.0285, creux=56.0, ep=0.0014, us=us, nv=4, profil=prof, vers=(0, 1, 0.5), onde=0.0002)
    for s in (1.0, -1.0):
        L = spline(mm([(10.4 * s, 36.0, -86.5), (13.8 * s, 43.0, -92.0), (14.6 * s, 52.0, -97.5), (13.6 * s, 62.0, -100.5),
                       (13.4 * s, 74.0, -100.5)]), 6)
        petale_couche(bm, L, (0, 0.45, 1), 0.0190, creux=44.0, ep=0.0012, nv=4, vers=(-s, 0, 0), phase=s)


piece("Talon", _talon, "Corps_Petales", "Petale", vif=60)


def _tang(bm):
    """un pétale dressé dans le dos de la carcasse (ce que la caméra du jeu voit au milieu)."""
    L = spline(mm([(0, 51.0, 21.0), (0, 55.4, 27.0), (0, 57.6, 35.0), (0, 58.0, 43.0), (0, 59.6, 50.0)]), 6)
    petale_couche(bm, L, (1, 0, 0), 0.0150, creux=48.0, ep=0.0012, nv=4, vers=(0, -1, 0))


piece("Petale_Dos", _tang, "Corps_Petales", "Petale", vif=60)

# ------------------------------------------------------------------ 5) FEUILLES DE NÉNUPHAR + GOUTTE
COUPE_C = Vector((0.0165, 0.0560, 0.0232))          # fond de la coupe (Marqueur_AxeGoutte)
COUPE_N = Vector((0.16, 0.20, 1.0)).normalized()
COUPE_R, COUPE_K = 0.0082, 0.42
R_GOUTTE, K_GOUTTE = 0.0029, 0.82


def _feuilles(bm):
    nenuphar(bm, COUPE_C, COUPE_N, COUPE_R, (0.3, -1.0, 0.0), coupe=COUPE_K, sect=14)
    # même feuille, plus plate, à droite (sans goutte)
    nenuphar(bm, (-0.0165, 0.0555, 0.0232), (-0.20, 0.24, 1.0), 0.0078, (-0.3, -1.0, 0.0), coupe=0.22, sect=12,
             rayons=(0.6, 1.0))
    # au pied du brin bas (des deux côtés) et au bout de la vrille du pontet
    nenuphar(bm, (0.0072, -0.0700, 0.0330), (0.80, -0.35, 0.48), 0.0092, (0.2, 0.6, -0.6), coupe=0.20, sect=12, rayons=(0.6, 1.0))
    nenuphar(bm, (-0.0072, -0.0690, 0.0340), (-0.80, -0.35, 0.48), 0.0092, (-0.2, 0.6, -0.6), coupe=0.20, sect=12, rayons=(0.6, 1.0))
    nenuphar(bm, (0.0030, -0.0560, 0.0010), (0.86, -0.30, 0.40), 0.0062, (0.1, 0.6, -0.6), coupe=0.22, sect=10, rayons=(0.6, 1.0))


piece("Feuilles", _feuilles, "Corps_Feuilles", "Jade", vif=55)


def _queues(bm):
    for a, b, c in ((mm([(5.5, 50.0, 17.5)])[0], mm([(11.5, 54.5, 18.0)])[0], tuple(COUPE_C - COUPE_N * 0.0006)),
                    (mm([(-5.5, 50.0, 17.5)])[0], mm([(-11.5, 54.0, 18.0)])[0], (-0.0165, 0.0555, 0.0226))):
        P = spline([a, b, c], 3)
        bm_tube(bm, P, [0.0014 - 0.0004 * i / (len(P) - 1) for i in range(len(P))], seg=5)


piece("Queues", _queues, "Corps_Tiges", "Or", vif=0)
GOUTTE_C = COUPE_C + COUPE_N * (R_GOUTTE * K_GOUTTE + 0.00025)


def _goutte(bm):
    a = COUPE_N.orthogonal().normalized()
    b = COUPE_N.cross(a)
    bm_ellipsoide(bm, GOUTTE_C, a * R_GOUTTE, b * R_GOUTTE, COUPE_N * (R_GOUTTE * K_GOUTTE), su=12, sv=7)


piece("Goutte", _goutte, "Goutte", "Goutte", vif=0)

# ------------------------------------------------------------------ 6) LES DEUX GRANDS LOTUS (22 pétales mobiles + 2 cœurs)
MOBILES = []          # dict(nom, charniere, axe, ferme_deg, ouvert_deg) -> fiche.json
for cote in (1.0, -1.0):
    liste, _n, _c = lotus_petales(cote)
    for nom, P, e, k, i in liste:
        ext = "_Ext_" in nom
        var = 1.0 + (0.035 if i % 3 == 0 else -0.02 if i % 3 == 1 else 0.0)
        piece(nom, lambda bm, P=P, e=e, k=k, i=i, ext=ext, var=var, _n=_n: petale(
            bm, P, _n, e, k["L"] * var, k["W"], k["mod"], courbe=52.0 if ext else 50.0, reflet_deg=38.0 if ext else 30.0,
            creux=50.0 if ext else 54.0, ep=0.0011 if ext else 0.0009, us=US_EXT if ext else US_INT, nv=4,
            onde=0.00025, phase=1.3 * i, pu0=0.0 if ext else 0.06, pu1=1.0), nom, "Petale", vif=60)
        axe = _n.cross(e).normalized()
        MOBILES.append(dict(nom=nom, charniere=P, axe=axe, ferme_deg=k["ferme"] - k["mod"], ouvert_deg=k["ouvert"] - k["mod"]))

    def _coeur(bm, _n=_n, _c=_c):
        """couronne d'étamines : un petit dôme et deux rangs de grains."""
        bm_rev_axe(bm, [(0.0002, 0.0024), (0.0016, 0.0025), (0.0026, 0.0018), (0.0030, 0.0)], 8, _c, _n)
        e0, e1 = base_radiale(_n)
        for rang, (nb, r, h, g, dec) in enumerate(((9, 0.0031, 0.0040, 0.00075, 0.0), (6, 0.0016, 0.0050, 0.00080, 0.3))):
            for k_ in range(nb):
                a = 2 * math.pi * k_ / nb + dec
                d = e0 * math.cos(a) + e1 * math.sin(a)
                bas, haut_ = _c + d * r * 0.75 + _n * 0.0008, _c + d * r + _n * h
                ax = (haut_ - bas).normalized()
                bm_rev_axe(bm, [(0.0, 0.00030), ((haut_ - bas).length - g, 0.00030), ((haut_ - bas).length, g),
                                ((haut_ - bas).length + g * 1.1, 0.0)], 4, bas, ax)
    nom_c = "Coeur_G" if cote > 0 else "Coeur_D"
    piece(nom_c, _coeur, nom_c, "Coeur", vif=0)
print("lotus (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 7) BOUTON DE LA BOUCHE (5 pétales mobiles)
for i in range(5):
    a = math.radians(90.0 + 72.0 * i)
    e = Vector((math.cos(a), 0.0, math.sin(a)))
    P = AXE_BOUCHE + e * (R_BOUCHE - 0.0006 * (i % 2))
    nB = Vector((0.0, -1.0, 0.0))
    L = L_BOUCHE_HAUT if i == 0 else BOUCHE["L"]
    nom = "Bouche_%d" % (i + 1)
    piece(nom, lambda bm, P=P, e=e, L=L, i=i: petale(bm, P, nB, e, L, BOUCHE["W"], BOUCHE["mod"], courbe=48.0, reflet_deg=26.0,
                                                     creux=48.0, ep=0.0010, us=US_INT, nv=4, onde=0.0002, phase=i), nom, "Petale", vif=60)
    MOBILES.append(dict(nom=nom, charniere=P, axe=nB.cross(e).normalized(), ferme_deg=BOUCHE["ferme"] - BOUCHE["mod"],
                        ouvert_deg=BOUCHE["ouvert"] - BOUCHE["mod"]))

# ------------------------------------------------------------------ 8) 4 BOURGEONS ET LEURS FLEURS, sur la tige maîtresse
# (centre de la fleur, axe, rayon) : dessus-gauche, tournées vers la caméra du jeu
FLEURS = [(Vector((0.0118, -0.0560, 0.0755)), 0.0100), (Vector((0.0092, -0.0960, 0.0745)), 0.0094),
          (Vector((0.0098, -0.1360, 0.0748)), 0.0088), (Vector((0.0088, -0.1750, 0.0762)), 0.0082)]
FLEUR_N = Vector((0.62, 0.56, 0.55)).normalized()
FLEUR_PHI = 66.0
ATTACHES = [(0.0046, -0.0545, 0.0776), (-0.0004, -0.0930, 0.0758), (0.0007, -0.1330, 0.0757), (0.0002, -0.1720, 0.0772)]
for i, (C, R) in enumerate(FLEURS):
    e0, e1 = base_radiale(FLEUR_N)

    def _fleur(bm, C=C, R=R, i=i):
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.2 * i
            e = e0 * math.cos(a) + e1 * math.sin(a)
            haut_ = k % 2
            petale(bm, C + e * (0.0017 + 0.0006 * (1 - haut_)) - FLEUR_N * 0.0022, FLEUR_N, e, R * (1.02 if haut_ else 1.08),
                   R * 0.70, FLEUR_PHI - (16.0 if haut_ else 0.0), courbe=52.0, reflet_deg=30.0, creux=44.0, ep=0.0009,
                   us=US_MINI, nv=2, onde=0.0, tranche=False)
    rec = piece("Fleur_%d" % (i + 1), _fleur, "Fleur_%d" % (i + 1), "Petale", vif=60)
    Fc = B["pos"](rec["o"])                        # centre lu par Roblox : la fleur grandit autour de lui
    piece("Bourgeon_%d" % (i + 1), lambda bm, Fc=Fc, R=R: bourgeon(bm, Fc - FLEUR_N * R * 0.43, FLEUR_N, R * 0.86, R * 0.30, seg=6),
          "Bourgeon_%d" % (i + 1), "Petale", vif=0)


def _pedoncules(bm):
    for (C, R), A in zip(FLEURS, ATTACHES):
        bas = C - FLEUR_N * (R * 0.36)
        P = spline([A, tuple((Vector(A) + bas) / 2 + Vector((0.0004, 0.0008, -0.0012))), tuple(bas + FLEUR_N * 0.0004)], 3)
        bm_tube(bm, P, [0.0011] * (len(P) - 1) + [0.0016], seg=5)
    # deux petits étais entre le canon et la tige maîtresse
    for y, x in ((-0.1130, -0.0006), (-0.1560, 0.0008)):
        P = spline([(0.0, y + 0.0070, ZB + 0.0050), (x * 2.5, y + 0.0020, ZB + 0.0105), (x, y - 0.0040, ZB + 0.0158)], 3)
        bm_tube(bm, P, [0.0013] * len(P), seg=5)


piece("Pedoncules", _pedoncules, "Corps_Tiges", "Or", vif=0)
print("fleurs, bouche (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 9) BARILLET : le réceptacle du lotus
NOYAU_B = [  # y, rayon aux lobes, creux des sillons
    (CY1, 0.0184, 0.08), (CY1 - 0.0010, 0.0200, 0.12), (CY1 - 0.0036, 0.0210, 0.17), (-0.0060, 0.0207, 0.23), (-0.0180, 0.0202, 0.26),
    (-0.0300, 0.0198, 0.25), (-0.0385, 0.0194, 0.19), (CY0 + 0.0012, 0.0187, 0.12), (CY0, 0.0177, 0.08)]


def r_bar(y, theta):
    """rayon du réceptacle à l'abscisse y et à l'angle theta (0 = chambre du haut)."""
    pts = sorted(NOYAU_B)
    y = min(max(y, pts[0][0]), pts[-1][0])
    for a, b in zip(pts, pts[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            R, d = a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t
            return R * (1.0 - d * (0.5 - 0.5 * math.cos(6.0 * theta)) ** 1.6)
    return pts[-1][1]


def pos_ch(a, r=OFF_CH):
    return (math.sin(a) * r, ZC + math.cos(a) * r)


def _noyau_b(bm):
    SL, AN = couche(bm, "sl"), couche(bm, "an")
    seg = 48
    rings = []
    for y, R, d in NOYAU_B:
        ring = []
        for k in range(seg):
            t = 2 * math.pi * k / seg
            q = r_bar(y, t)
            v = bm.verts.new((q * math.sin(t), y, ZC + q * math.cos(t)))
            v[SL] = (0.5 - 0.5 * math.cos(6.0 * t)) ** 1.5
            v[AN] = abs((math.degrees(t) + 1e-6) % 60.0 - 30.0) / 30.0      # 1 au milieu du lobe, 0 au fond du sillon
            ring.append(v)
        rings.append(ring)
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((A_[k], A_[(k + 1) % seg], B_[(k + 1) % seg], B_[k]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


def chambres(bm):
    for i in range(6):
        bm_cyl(bm, R_CH, CY0 - 0.002, CY1 + 0.002, pos_ch(math.radians(60 * i)), seg=12)


noyau = piece("Receptacle", _noyau_b, "Barillet", ["Miel"], vif=42)
couper(noyau, chambres, mat="Alveole")


def _alveoles(bm):
    for i in range(6):
        c = pos_ch(math.radians(60 * i))
        bm_revolution(bm, [(CY0 - 0.0004, R_CH + 0.0003), (CY0 + 0.0006, R_CH + 0.0013), (CY0 + 0.0006, R_CH + 0.00005)], 10, c)


piece("Alveoles", _alveoles, "Barillet", "Alveole", vif=60)


def _nervures_b(bm):
    """six fines tiges d'or rose dans les sillons, nouées à l'arrière et à l'avant."""
    for k in range(6):
        t = math.radians(30 + 60 * k)
        pts = []
        for y in (0.0034, -0.0040, -0.0170, -0.0300, -0.0396):
            q = r_bar(y, t) + 0.0003
            pts.append((q * math.sin(t), y, ZC + q * math.cos(t)))
        bm_tube(bm, pts, [0.0007, 0.0011, 0.0010, 0.0010, 0.0006], seg=5)


piece("Nervures_B", _nervures_b, "Barillet", "Or", vif=0)
etoile_ej = piece("Ejecteur", lambda bm: bm_cyl(bm, 0.0090, CY1 - 0.0005, CY1 + 0.0008, (0.0, ZC), seg=18), "Barillet", "Or", vif=50)
couper(etoile_ej, lambda bm: [bm_cyl(bm, 0.0054, CY1 - 0.002, CY1 + 0.002, pos_ch(math.radians(60 * i)), seg=10) for i in range(6)])
piece("Moyeu", lambda bm: bm_cyl(bm, 0.0032, CY1, CY1 + 0.0015, (0.0, ZC), seg=8), "Barillet", "Or", vif=50)
piece("Tige", lambda bm: bm_revolution(bm, [(CY0 + 0.0020, 0.0001), (CY0 + 0.0020, R_TIGE), (Y_TIGE1 + 0.0040, R_TIGE),
                                            (Y_TIGE1 + 0.0032, 0.0029), (Y_TIGE1 + 0.0012, 0.0031), (Y_TIGE1 - 0.0006, 0.0022),
                                            (Y_TIGE1 - 0.0020, 0.0009), (Y_TIGE1 - 0.0022, 0.0001)], 10, (0.0, ZC)),
      "Barillet", "Or", vif=60)

# ------------------------------------------------------------------ 10) CARTOUCHES = GRAINES (une pièce entière par chambre)
for _i in range(6):
    _a = -math.radians(60 * _i)                   # _1 = haut, puis sens horaire vu de derrière
    _c = pos_ch(_a)
    Y_CUL = CY1 + 0.0013
    L_DOU = Y_CUL - CY0 - 0.0140

    def _culot(bm, c=_c):
        bm_rev_axe(bm, [(0.0000, 0.0044), (-0.0004, 0.0050), (-0.0015, 0.0050), (-0.0015, 0.0042)], 8,
                   (c[0], Y_CUL, c[1]), (0.0, 1.0, 0.0))

    def _corps_g(bm, c=_c):
        bm_rev_axe(bm, [(0.0, 0.0042), (L_DOU * 0.75, 0.0041), (L_DOU + 0.0040, 0.0031), (L_DOU + 0.0090, 0.0)], 8, (c[0], Y_CUL - 0.0014, c[1]), (0.0, -1.0, 0.0))

    def _perle(bm, c=_c):
        bm_rev_axe(bm, [(-0.0002, 0.0028), (0.0008, 0.0021), (0.0013, 0.0)], 8, (c[0], Y_CUL, c[1]), (0.0, 1.0, 0.0))
    n_c = "Barillet_Cartouche_%d" % (_i + 1)
    piece("Culot", _culot, n_c, "Laiton", vif=55)
    piece("Graine", _corps_g, n_c, "Graine", vif=55)
    piece("Perle", _perle, n_c, "Perle", vif=0)


# ------------------------------------------------------------------ 11) GRUE : une branche d'or qui porte le réceptacle
def _grue(bm):
    ym = -0.0455
    bm_tube_ell(bm, lisse_nd(mm([(0, ym * 1000, 46.5, 2.0, 3.2), (4.4, ym * 1000, 42.6, 2.0, 2.4), (8.6, ym * 1000, 34.5, 2.0, 2.2),
                                 (10.4, ym * 1000, 25.0, 2.0, 2.3), (10.0, ym * 1000, 18.0, 2.0, 2.4), (9.0, ym * 1000, 14.0, 2.0, 2.2)]), 2),
                seg=8, cote=(0, 1, 0), ex=2.4)
    bm_cyl(bm, 0.0043, -0.0478, -0.0432, (0.0, ZC), seg=14)
    bm_cyl(bm, 0.0032, -0.0482, -0.0428, (AXE_GRUE.x, AXE_GRUE.z), seg=12)


piece("Grue", _grue, "Grue", "Or", vif=50)

# ------------------------------------------------------------------ 12) CHIEN (abattu) et DÉTENTE
piece("Chien", lambda bm: bm_prisme(bm, spline(CHIEN, 2, ferme=True), -X_CHIEN, X_CHIEN), "Chien", "Or", biseau=0.0009, segs=1,
      angle=30, pondere=True)


def _crete(bm):
    """la crête du chien : un petit pétale d'or relevé."""
    L = spline(mm([(0, 33.5, 77.6), (0, 41.5, 80.0), (0, 47.5, 81.8), (0, 52.0, 83.2), (0, 54.6, 84.6)]), 6)
    petale_couche(bm, L, (1, 0, 0), 0.0076, creux=30.0, ep=0.0013, us=(0.0, 0.18, 0.40, 0.62, 0.82, 1.0), nv=2, vers=(0, 0, 1),
                  onde=0.0, ep_bord=0.0009)


piece("Chien_Crete", _crete, "Chien", "Or", vif=60)
DETENTE = [(-0.0118, 0.0135), (-0.0030, 0.0135), (-0.0030, 0.0065), (-0.0044, -0.0005), (-0.0066, -0.0075),
           (-0.0094, -0.0125), (-0.0128, -0.0156), (-0.0150, -0.0158), (-0.0152, -0.0142), (-0.0130, -0.0112),
           (-0.0114, -0.0060), (-0.0108, 0.0000), (-0.0110, 0.0070)]
piece("Detente", lambda bm: bm_prisme(bm, spline(DETENTE, 2, ferme=True), -0.0026, 0.0026), "Detente", "Or",
      biseau=0.0009, segs=1, angle=30, pondere=True)


# ------------------------------------------------------------------ 13) CROSSE de laque + anneau d'or
piece("Crosse", _crosse, "Corps_Crosse", "Laque", vif=60)
K_BAGUE = (12, 13)


def _bague_crosse(bm):
    ext, _, _ = anneaux_crosse(gonfle=0.0012)
    inte, _, _ = anneaux_crosse(gonfle=-0.0004)
    N = N_CROSSE
    k0, k1 = K_BAGUE
    a = [ext[k0][i].lerp(ext[k1][i], 0.30) for i in range(N)]
    b = [ext[k0][i].lerp(ext[k1][i], 0.72) for i in range(N)]
    c0, c1 = inte[k0], inte[k1]
    R = [[bm.verts.new(p) for p in r] for r in (c0, a, b, c1)]
    for r0, r1 in zip(R, R[1:]):
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((R[0][j], R[0][i], R[3][i], R[3][j]))


piece("Bague_Crosse", _bague_crosse, "Corps_Crosse", "Or", vif=50)
rafraichir()

# =================================================================== FIGER + REPÈRES
FINAUX, DETAIL = figer()
DENSE = FINAUX.pop("DENSE", None)
if DENSE is not None:
    COLL.objects.unlink(DENSE)                      # version dense : gardée à part pour la cuisson de la normale
    DETAIL = {k: v for k, v in DETAIL.items() if k[0] != "DENSE"}
print("géométrie figée (%.1f s)" % (time.time() - T0))
B["marqueur"]("Prise", tuple(PRISE))
B["marqueur"]("Haut", (0.0, 0.028, 0.106))
B["marqueur"]("Bout", tuple(BOUT))
B["marqueur"]("Centre", (0.0, YC, ZC))
B["marqueur"]("Visee", (0.0, Y_CRAN, VISEE_Z))
B["marqueur"]("AxeChien", tuple(AXE_CHIEN))
B["marqueur"]("AxeDetente", tuple(AXE_DETENTE))
B["marqueur"]("AxeGrue", tuple(AXE_GRUE))
B["marqueur"]("AxeLotus_G", tuple(LOTUS_C))
B["marqueur"]("AxeLotus_D", (-LOTUS_C.x, LOTUS_C.y, LOTUS_C.z))
B["marqueur"]("AxeBouche", tuple(AXE_BOUCHE))
B["marqueur"]("AxeGoutte", tuple(COUPE_C))
objs = B["objets"]()


def arbre(liste, M=None):
    verts, polys = [], []
    for o in liste:
        mw = M if M is not None else o.matrix_world
        i0 = len(verts)
        verts += [mw @ v.co for v in o.data.vertices]
        polys += [tuple(i0 + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0)


def limiter_ouverture():
    """Chaque pétale s'ouvre autant que possible sans entrer dans la laque ni dans une tige (contacts à plus de 5,5 mm de
    la charnière), avec 2 deg de marge ; même angle à gauche et à droite."""
    fixes = [arbre([objs[n]]) for n in ("Corps_Carcasse", "Corps_Tiges", "Corps_Canon")]
    par_nom = {m["nom"]: m for m in MOBILES}
    for m in MOBILES:
        o, c = objs[m["nom"]], m["charniere"]
        a = a0 = m["ouvert_deg"]
        while a > a0 - 40.0:
            M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, m["axe"]) @ Matrix.Translation(-c)
            t = arbre([o], M)
            me = o.data
            if not any(((sum((M @ me.vertices[v].co for v in me.polygons[i].vertices), Vector())
                         / len(me.polygons[i].vertices)) - c).length > 0.0055 for f in fixes for i, _ in t.overlap(f)):
                break
            a -= 1.0
        if a < a0:
            m["ouvert_deg"] = a - 2.0
    for nom, m in par_nom.items():
        if nom.startswith("Lotus_G"):
            j = par_nom[nom.replace("_G_", "_D_")]
            j["ouvert_deg"] = m["ouvert_deg"] = min(m["ouvert_deg"], j["ouvert_deg"])
    print("ouverture :", ", ".join("%s %+.0f" % (m["nom"], m["ouvert_deg"]) for m in MOBILES if "_D_" not in m["nom"]))


# =================================================================== FICHE (écrite tôt : tout le reste la RELIT)
def fiche():
    r5 = lambda v: [round(float(c), 6) for c in v]
    return {
        "id": ID, "nom": "Dawnlotus", "modele": "SheriffMesh_Dawnlotus", "rarete": "LEGENDARY",
        "corps": list(PRUNE), "crosse": list(PRUNE_ARETE), "detail": list(OR_ROSE), "accent": list(P_ROSE),
        "reperes": {b[len("Marqueur_"):]: r5(B["pos"](o)) for b, o in sorted(objs.items()) if b.startswith("Marqueur_")},
        "lotus": {"G": {"centre": r5(LOTUS_C), "normale": r5(LOTUS_N)},
                  "D": {"centre": r5((-LOTUS_C.x, LOTUS_C.y, LOTUS_C.z)), "normale": r5((-LOTUS_N.x, LOTUS_N.y, LOTUS_N.z))}},
        "convention_petales": "repère Blender en mètres, règle de la main droite ; 0 deg = pose modélisée ; un angle positif "
                              "OUVRE le pétale, un angle négatif le ferme ; pos = charniere + R(axe, angle) * (pos0 - charniere)",
        "petales": [{"nom": m["nom"], "charniere": r5(m["charniere"]), "axe": r5(m["axe"]),
                     "ferme_deg": round(m["ferme_deg"], 2), "ouvert_deg": round(m["ouvert_deg"], 2)} for m in MOBILES],
        "fleurs": [{"nom": "Fleur_%d" % (i + 1), "bourgeon": "Bourgeon_%d" % (i + 1),
                    "centre": r5(B["pos"](objs["Fleur_%d" % (i + 1)])), "normale": r5(FLEUR_N), "rayon_m": R}
                   for i, (C, R) in enumerate(FLEURS)],
        "goutte": {"coupe": r5(COUPE_C), "normale": r5(COUPE_N), "rayon_m": COUPE_R,
                   "rayon_goutte_m": R_GOUTTE, "debattement_m": round(COUPE_R - R_GOUTTE - 0.0010, 5),
                   "centre_goutte": r5(GOUTTE_C), "creux": COUPE_K, "couleur": list(GOUTTE)},
        "coeur": {"couleur": list(COEUR), "pieces": ["Coeur_G", "Coeur_D"]},
        "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png", "rugosite": ID + "_Rugosite.png",
                     "normale": ID + "_Normale.png"}}


if not EN_DIRECT:
    limiter_ouverture()
F_FICHE = os.path.join(D if ETAPES == "tout" and not EN_DIRECT else APERCU_DIR, "fiche.json")
if not EN_DIRECT:
    os.makedirs(os.path.dirname(F_FICHE), exist_ok=True)
    with open(F_FICHE, "w", encoding="utf-8") as f:
        json.dump(fiche(), f, ensure_ascii=False, indent=2)
    with open(F_FICHE, encoding="utf-8") as f:
        FICHE = json.load(f)                        # on travaille avec les valeurs ÉCRITES (arrondies), pas avec les variables
else:
    FICHE = fiche()


def poser_petales(objs, k=0.0, prefixes=("Lotus_G", "Lotus_D"), rang=None):
    """Pose les pétales mobiles d'après fiche.json : k = -1 fermé, 0 pose modélisée, +1 grand ouvert (linéaire entre
    les deux). Renvoie une fonction qui remet tout en place."""
    sauve = {}
    for p in FICHE["petales"]:
        if not p["nom"].startswith(tuple(prefixes)) or (rang and rang not in p["nom"]):
            continue
        o = objs[p["nom"]]
        sauve[p["nom"]] = o.matrix_world.copy()
        ang = math.radians(p["ouvert_deg"] * k if k >= 0 else -p["ferme_deg"] * k)
        c = Vector(p["charniere"])
        o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(ang, 4, Vector(p["axe"])) @ Matrix.Translation(-c) @ o.matrix_world

    def remettre():
        for b, m in sauve.items():
            objs[b].matrix_world = m
    return remettre


# =================================================================== CONTRÔLES
CARTOUCHES = tuple("Barillet_Cartouche_%d" % i for i in range(1, 7))
PREFIXES = ("Corps_", "Barillet", "Grue", "Chien", "Detente", "Lotus_", "Coeur_", "Bouche_", "Bourgeon_", "Fleur_", "Goutte")
INTERDITS = tuple(B["INTERDITS"]) + ("Epines", "Ampoule", "Grelot", "Etoile", "Lave", "Yeux", "Machoire", "Ame_", "Linceul",
                                     "Couronne", "Lueur")
OBLIG = (("Corps_Carcasse", "Corps_Canon", "Corps_Crosse", "Corps_Tiges", "Corps_Petales", "Corps_Feuilles", "Barillet", "Grue",
          "Chien", "Detente", "Coeur_G", "Coeur_D", "Goutte") + CARTOUCHES
         + tuple("Lotus_%s_Ext_%d" % (c, i) for c in "GD" for i in range(1, 7))
         + tuple("Lotus_%s_Int_%d" % (c, i) for c in "GD" for i in range(1, 6))
         + tuple("Bouche_%d" % i for i in range(1, 6)) + tuple("Bourgeon_%d" % i for i in range(1, 5))
         + tuple("Fleur_%d" % i for i in range(1, 5)))
REPERES_PLUS = ("AxeLotus_G", "AxeLotus_D", "AxeBouche", "AxeGoutte")
UNIS = lambda b: b.startswith("Coeur_") or b == "Goutte"
MOBILE_PETALE = lambda b: b.startswith("Lotus_") or b.startswith("Bouche_")


def textures_dl(objs):
    """Pièces de l'atlas : tout sauf les repères, les cœurs et la goutte."""
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and not UNIS(b)]


def autres(objs, sauf):
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and o not in sauf]


def verifier_dl(objs, uv=False):
    """Contrôle du contrat Dawnlotus (B["verifier"] ne connaît ni les pétales, ni les cœurs, ni ce budget)."""
    err = []
    pieces = {b: o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")}
    for b in OBLIG:
        if b not in pieces:
            err.append("pièce obligatoire absente : " + b)
    for b in pieces:
        if not b.startswith(PREFIXES):
            err.append("nom de pièce hors contrat : " + b)
        for x in INTERDITS:
            if x in b:
                err.append("sous-chaîne interdite « %s » dans %s" % (x, b))
        if "Chien" in b and not b.startswith("Chien"):
            err.append("« Chien » ailleurs qu'au début du nom : " + b)
        if b.startswith("Corps_") and ("Barillet" in b or "Chien" in b):
            err.append("pièce fixe avec un nom animé : " + b)
    for nom, ref in B["REF"].items():
        o = objs.get("Marqueur_" + nom)
        if not o:
            err.append("repère absent : Marqueur_" + nom)
            continue
        p = B["pos"](o)
        for i, axe in enumerate("XYZ"):
            if abs(p[i] - ref[i]) > B["TOL"][nom][i] + 1e-6:
                err.append("Marqueur_%s : %s = %.4f (référence %.4f ± %.4f)" % (nom, axe, p[i], ref[i], B["TOL"][nom][i]))
    for nom in tuple(B["REPERES_NOUVEAUX"]) + REPERES_PLUS:
        if "Marqueur_" + nom not in objs:
            err.append("repère absent : Marqueur_" + nom)
    if "Marqueur_AxeGrue" in objs:
        g, c = B["pos"](objs["Marqueur_AxeGrue"]), B["pos"](objs["Marqueur_Centre"])
        if not (0.002 <= g.x - c.x <= 0.012 and 0.020 <= c.z - g.z <= 0.034):
            err.append("Marqueur_AxeGrue mal placé (dx %.4f, dz %.4f)" % (g.x - c.x, c.z - g.z))
    t = B["compter"](objs, afficher=False)
    tot = sum(t.values())
    if not (BUDGET[0] <= tot <= BUDGET[1]):
        err.append("triangles : %d hors budget %d-%d" % (tot, BUDGET[0], BUDGET[1]))
    for b, n in t.items():
        if n > 9500:
            err.append("%s : %d triangles (> 9 500)" % (b, n))
        if b.startswith("Lotus_") and not 90 <= n <= 220:
            err.append("%s : %d triangles (contrat : 90 à 220 par pétale)" % (b, n))
    for b, o in pieces.items():
        if any(abs(s - 1.0) > 1e-4 for s in o.scale) or any(abs(r) > 1e-4 for r in o.rotation_euler) or o.location.length > 1e-4:
            err.append("%s : transformation non appliquée" % b)
        if not o.data.materials or any(s.material is None for s in o.material_slots):
            err.append("%s : slot de matériau vide" % b)
        if UNIS(b):
            if len(o.data.materials) != 1:
                err.append("%s : une pièce unie = UN matériau" % b)
        elif uv and not o.data.uv_layers:
            err.append("%s : pas d'UV" % b)
        zmax = max((o.matrix_world @ v.co).z for v in o.data.vertices)
        if zmax > VISEE_Z + 1e-6 and b not in ("Corps_Tiges",):       # la hausse est dans Corps_Tiges (contrôlée à part)
            err.append("%s dépasse la ligne de mire (z max %.4f > %.4f)" % (b, zmax, VISEE_Z))
    hors = [v.co for v in pieces["Corps_Tiges"].data.vertices if v.co.z > VISEE_Z and abs(v.co.y - Y_CRAN) > 0.012]
    if hors:
        err.append("Corps_Tiges : %d sommets au-dessus de la ligne de mire hors de la hausse" % len(hors))
    for i in range(1, 5):                          # le jeu agrandit la fleur autour de son centre : il doit être sur le bourgeon
        d = (B["pos"](objs["Fleur_%d" % i]) - B["pos"](objs["Bourgeon_%d" % i])).length
        if d > 0.0015:
            err.append("Fleur_%d : centre à %.2f mm de celui du bourgeon" % (i, d * 1000))
    print("VERIFICATION : %d erreur(s), %d triangles" % (len(err), tot))
    for e in err:
        print("  - " + e)
    return err


ETATS = (("fermé", -1.0), ("demi", 0.0), ("ouvert", 1.0))


def paires(objs, mobiles, fixes):
    out = set()
    for m in mobiles:
        tm = arbre([m])
        for f in fixes:
            if tm.overlap(arbre([f])):
                out.add("%s/%s" % (B["base"](m.name), B["base"](f.name)))
    return sorted(out)


def collisions_jeu(objs):
    """Poses du jeu contre toutes les autres pièces, lotus et bouche fermés / à demi / grands ouverts."""
    lignes, total = [], 0
    barils, grue, chiens, detentes = B["pieces_animees"](objs)
    poses = [("chien armé 24°", dict(chien=0.42), chiens), ("chien abattu", {}, chiens),
             ("détente tirée 26°", dict(detente=0.45), detentes)]
    for a in (0, 15, 30, 45, 60):
        poses.append(("barillet tourné %d°" % a, dict(chien=0.42, barillet=math.radians(a)), barils + grue))
    for a in range(10, 81, 10):
        poses.append(("ouverture %d°" % a, dict(chien=0.42, ouverture=math.radians(a)), barils + grue))
    for nom, kw, mobiles in poses:
        res = []
        for etat, k in ETATS:
            r1 = B["poser"](objs, **kw)
            r2 = poser_petales(objs, k, ("Lotus", "Bouche"))
            fixes = autres(objs, mobiles)
            n = len(arbre(fixes).overlap(arbre(mobiles)))
            total += n
            res.append("%s %s" % (etat, "OK" if n == 0 else "%d (%s)" % (n, ", ".join(paires(objs, mobiles, fixes)))))
            r2()
            r1()
        lignes.append("   %-22s lotus %s" % (nom, " | ".join(res)))
    return lignes, total


def petales_contre_corps(objs):
    """Un pétale mobile coupe-t-il une pièce fixe (hors du calice d'or où il est planté) ?"""
    lignes = []
    fixes = [o for b, o in objs.items() if b in ("Corps_Carcasse", "Corps_Crosse", "Corps_Petales", "Corps_Feuilles",
                                                "Goutte") or b.startswith(("Bourgeon_", "Fleur_"))]
    arbres_or = {n: arbre([objs[n]]) for n in ("Corps_Tiges", "Corps_Canon")}
    for etat, k in ETATS:
        r = poser_petales(objs, k, ("Lotus", "Bouche"))
        mob = [o for b, o in objs.items() if MOBILE_PETALE(b)]
        p = paires(objs, mob, fixes)
        # tiges d'or : la charnière est dans le calice, on ne compte que les contacts à plus de 5 mm de la charnière
        loin = set()
        ch = {q["nom"]: Vector(q["charniere"]) for q in FICHE["petales"]}
        for o in mob:
            b = B["base"](o.name)
            a = arbre([o])
            me, mw = o.data, o.matrix_world
            for nf, tt in arbres_or.items():
                for i, _ in a.overlap(tt):
                    c = sum((mw @ me.vertices[v].co for v in me.polygons[i].vertices), Vector()) / len(me.polygons[i].vertices)
                    if (c - ch[b]).length > 0.0055:
                        loin.add(b + "/" + nf)
        p += sorted(loin)
        lignes.append("   %-8s %s" % (etat, "OK" if not p else ", ".join(p)))
        r()
    return lignes




def bras_jeu(objs):
    """Bras du jeu (Bras.fbx) posé EXACTEMENT comme dans B["rendu_jeu"]. Renvoie l'arbre BVH de la peau (coordonnées
    de l'arme), ou None en direct / sans fichier."""
    f = os.path.join(B["RACINE"], "Bras.fbx")
    if EN_DIRECT or not os.path.exists(f):
        return None
    prise = B["pos"](objs["Marqueur_Prise"])
    bout = B["pos"](objs["Marqueur_Bout"])
    haut = (B["pos"](objs["Marqueur_Haut"]) - prise).normalized()
    av = bout - prise
    av = av - haut * av.dot(haut)
    k = 2.3 / av.length
    rbx = Matrix(((-1.0 / k, 0.0, 0.0, prise.x), (0.0, 0.0, 1.0 / k, prise.y), (0.0, 1.0 / k, 0.0, prise.z),
                  (0.0, 0.0, 0.0, 1.0)))
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f)
    nouv = [o for o in bpy.data.objects if o not in avant]
    mm = {B["base"](o.name): o for o in nouv}
    arbre_bras = None
    try:
        peau = mm["Peau_Bras"]
        p_main = mm["Marqueur_Main"].matrix_world.translation.copy()
        p_coude = mm["Marqueur_Coude"].matrix_world.translation.copy()
        hm = next((o for b, o in mm.items() if b.startswith("Marqueur_Haut")), None)
        p_haut = hm.matrix_world.translation.copy() if hm else p_main + Vector((0, 0, 1))
        z = (p_coude - p_main).normalized()
        y = p_haut - p_main
        y = (y - z * y.dot(z)).normalized()
        x = y.cross(z).normalized()
        rep = Matrix(((x.x, y.x, z.x, p_main.x), (x.y, y.y, z.y, p_main.y), (x.z, y.z, z.z, p_main.z), (0, 0, 0, 1)))
        ech = 4.8 / max(0.01, (p_coude - p_main).length)
        me = peau.data.copy()
        me.transform(rep.inverted() @ peau.matrix_world)
        me.transform(Matrix.Diagonal((ech * 0.6, ech * 0.6, ech, 1.0)))

        def regard(pos, cible, up=Vector((0, 1, 0))):
            lk = (cible - pos).normalized()
            dr = lk.cross(up).normalized()
            u = dr.cross(lk)
            return Matrix(((dr.x, u.x, -lk.x, pos.x), (dr.y, u.y, -lk.y, pos.y), (dr.z, u.z, -lk.z, pos.z), (0, 0, 0, 1)))
        h0 = Matrix.Translation((1.05, -1.25, -2.6)) @ B["_angles"](0.12, 0.24, 0.16)
        grip = h0 @ Vector((0.0, -0.12, 0.14))
        coude = Vector((0.9, -1.05, 1.5)).normalized()
        M = rbx @ (h0.inverted() @ regard(grip, grip - coude))
        arbre_bras = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons],
                                          epsilon=0.0)
        bpy.data.meshes.remove(me)
    finally:
        for o in nouv:
            me = o.data if o.type == "MESH" else None
            bpy.data.objects.remove(o, do_unlink=True)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)
    return arbre_bras


def garde_bras(objs, arbre_bras):
    """Plus petite distance (mm) entre le bras du jeu et les pièces proches, dans les trois états du lotus."""
    out = []
    ch = [("Lotus gauche", lambda b: b.startswith("Lotus_G")), ("Lotus droit", lambda b: b.startswith("Lotus_D")),
          ("Goutte", lambda b: b == "Goutte"), ("Feuilles", lambda b: b == "Corps_Feuilles"),
          ("Pétales fixes (dos)", lambda b: b == "Corps_Petales"), ("Pétales fixes (talon)", lambda b: b == "Corps_Petales")]
    for nom, f in ch:
        vals = []
        for etat, k in ETATS if nom.startswith("Lotus") else (ETATS[1],):
            r = poser_petales(objs, k)
            m = 1.0
            for b, o in objs.items():
                if f(b):
                    for v in o.data.vertices:
                        p = o.matrix_world @ v.co
                        if ("dos" in nom and p.z < 0.0) or ("talon" in nom and p.z > 0.0):
                            continue
                        h = arbre_bras.find_nearest(p)
                        if h[0] is not None:
                            s = -1.0 if (p - h[0]).dot(h[1]) < 0 else 1.0
                            m = min(m, s * h[3])
            vals.append("%s %.1f mm" % (etat, m * 1000) if nom.startswith("Lotus") else "%.1f mm" % (m * 1000))
            r()
        out.append("   garde %-22s <-> bras : %s" % (nom, " | ".join(vals)))
    return out


def etude_mire(objs):
    """Fenêtre du cran vue de la caméra de visée : rien d'autre que le guidon ne doit y apparaître au-dessus du fond."""
    lignes = []
    d0 = CAM_ADS.y - Y_CRAN
    fond = (Z_CRAN - VISEE_Z) / d0
    demi = 0.0026 / d0
    haut_g = (Z_GUIDON - VISEE_Z) / (CAM_ADS.y - Y_GUIDON)
    lignes.append("   fond du cran %.4f rad, sommet du guidon %.4f rad : %.1f mm de guidon visibles" % (
        fond, haut_g, (haut_g - fond) * (CAM_ADS.y - Y_GUIDON) * 1000))
    for etat, k in ETATS:
        for nom_pose, kw in (("armé", dict(chien=0.42)), ("abattu", {})):
            r1 = B["poser"](objs, **kw)
            r2 = poser_petales(objs, k, ("Lotus", "Bouche"))
            intrus, haut_l = {}, -9.0
            for b, o in objs.items():
                if o.type != "MESH" or b.startswith("Marqueur"):
                    continue
                mw = o.matrix_world
                for v in o.data.vertices:
                    p = mw @ v.co
                    if p.y > CAM_ADS.y - 0.02:
                        continue
                    dy = CAM_ADS.y - p.y
                    el, az = (p.z - VISEE_Z) / dy, abs(p.x) / dy
                    if b.startswith(("Lotus", "Bouche", "Fleur", "Bourgeon")):
                        haut_l = max(haut_l, el)
                    if el > fond + 0.0004 and az < demi:
                        if b in ("Corps_Canon", "Corps_Tiges") and p.y < Y_GUIDON + 0.012:
                            continue                                   # le guidon et sa tige
                        if b == "Corps_Tiges" and abs(p.y - Y_CRAN) < 0.006:
                            continue                                   # la hausse
                        intrus[b] = max(intrus.get(b, -9.0), el)
            lignes.append("   lotus %-7s chien %-7s cran %s ; pétale le plus haut à %.4f rad (%s la mire)" % (
                etat, nom_pose, "dégagé" if not intrus else "GÊNÉ par " + ", ".join("%s (%.4f)" % x for x in sorted(intrus.items())),
                haut_l, "sous" if haut_l < 0 else "AU-DESSUS DE"))
            r2()
            r1()
    return lignes


def diametres(objs):
    """Diamètre des lotus (dans leur plan) fermé / demi / ouvert, mesuré sur la géométrie posée d'après fiche.json."""
    out = []
    for c in "GD":
        C, N = Vector(FICHE["lotus"][c]["centre"]), Vector(FICHE["lotus"][c]["normale"])
        vals = []
        for etat, k in ETATS:
            r = poser_petales(objs, k)
            m = h = 0.0
            for b, o in objs.items():
                if b.startswith("Lotus_" + c):
                    for v in o.data.vertices:
                        d = o.matrix_world @ v.co - C
                        a = d.dot(N)
                        m, h = max(m, (d - N * a).length), max(h, a)
            vals.append("%s Ø %.1f mm, haut %.1f mm" % (etat, m * 2000, h * 1000))
            r()
        out.append("   lotus %s : %s" % (c, " | ".join(vals)))
    return out


def controles(objs, uv=False):
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        print("=== Sheriff « Dawnlotus » : triangles par pièce ===")
        B["compter"](objs)
        print("\n=== Détail par sous-pièce ===")
        for (g, n), t in sorted(DETAIL.items(), key=lambda kv: (kv[0][0], -kv[1])):
            if g.startswith(("Corps_", "Barillet", "Chien")) and "Cartouche" not in g:
                print("   %-22s %-18s %6d" % (g, n, t))
        print("\n=== verifier_dl(objs, uv=%s) (contrat Dawnlotus ; budget %d-%d) ===" % (uv, BUDGET[0], BUDGET[1]))
        err = verifier_dl(objs, uv=uv)
    texte = re.sub(r"\(budget \d+-\d+\)", "(budget %d-%d)" % BUDGET, tampon.getvalue())
    print(texte)
    return err, texte


ERR, RAPPORT = controles(objs)
ETUDE = []
if not EN_DIRECT:
    t0 = time.time()
    L_COL, N_COL = collisions_jeu(objs)
    ETUDE += ["", "=== Collisions des pièces animées (arbres BVH, poses du jeu, pétales posés d'après fiche.json) ==="] + L_COL
    ETUDE.append("   TOTAL : %d paire(s) de triangles en contact" % N_COL)
    ETUDE += ["", "=== Pétales mobiles contre les pièces fixes (calice d'or exclu : c'est leur charnière) ==="] + petales_contre_corps(objs)
    ETUDE += ["", "=== Diamètre des grands lotus (contrat : 4 à 5 cm ouverts) ==="] + diametres(objs)
    ARBRE_BRAS = bras_jeu(objs)
    ETUDE += ["", "=== Bras du jeu (Bras.fbx posé comme dans rendu_jeu ; contrat : 5 mm au moins pour les pétales) ==="]
    ETUDE += garde_bras(objs, ARBRE_BRAS) if ARBRE_BRAS else ["   non vérifié (Bras.fbx absent)"]
    ETUDE += ["", "=== Visée (caméra du jeu à %.1f mm derrière la prise, z = %.1f mm) ===" % (
        (CAM_ADS.y - PRISE.y) * 1000, CAM_ADS.z * 1000)] + etude_mire(objs)
    print("\n".join(ETUDE))
    print("études : %.1f s" % (time.time() - t0))


# =================================================================== UV, CUISSON, RENDUS, EXPORT
def facteur_ilot(o, mats):
    """densité de texture : plus pour les grands lotus (la vedette), moins pour ce qu'on ne voit pas."""
    if o.name.startswith("Lotus_"):
        return 1.30
    if o.name.startswith("Barillet_Cartouche_"):
        return 0.55
    if mats and all(m == "DL_Ame" for m in mats):
        return 0.25
    return 1.0


def reduire_ilots(tex):
    total = 0
    for o in tex:
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        uv = bm.loops.layers.uv.active
        bm.faces.ensure_lookup_table()
        parent = list(range(len(bm.faces)))

        def tr(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for e in bm.edges:
            if len(e.link_loops) != 2:
                continue
            l1, l2 = e.link_loops
            if ((l1[uv].uv - l2.link_loop_next[uv].uv).length < 1e-6 and
                    (l1.link_loop_next[uv].uv - l2[uv].uv).length < 1e-6):
                a, b = tr(l1.face.index), tr(l2.face.index)
                if a != b:
                    parent[a] = b
        ilots = {}
        for f in bm.faces:
            ilots.setdefault(tr(f.index), []).append(f)
        noms = [m.name if m else "" for m in me.materials]
        for faces in ilots.values():
            k = facteur_ilot(o, set(noms[f.material_index] for f in faces if f.material_index < len(noms)))
            if abs(k - 1.0) < 1e-3:
                continue
            lps = [l for f in faces for l in f.loops]
            c = sum((l[uv].uv for l in lps), Vector((0.0, 0.0))) / len(lps)
            for l in lps:
                l[uv].uv = c + (l[uv].uv - c) * k
            total += 1
        bm.to_mesh(me)
        bm.free()
    print("atlas : %d îlots remis à l'échelle (âme, cartouches ; lotus agrandis)" % total)


def neutraliser_uv(objs):
    """Faces d'aire nulle et UV qui se chevauchent : UV ramenés sur une voisine saine (repris du Service)."""
    tris, voisins = [], {}
    for o in textures_dl(objs):
        uvd = o.data.uv_layers.active.data
        par_arete = {}
        base = len(tris)
        for p in o.data.polygons:
            tris.append((uvd, list(p.loop_indices), p.area, [uvd[li].uv.copy() for li in p.loop_indices]))
            for ek in p.edge_keys:
                par_arete.setdefault(ek, []).append(base + p.index)
        for fs in par_arete.values():
            for a in fs:
                voisins.setdefault(a, set()).update(b for b in fs if b != a)
    G = 512
    grille = {}
    for k, (_, _, _, uv) in enumerate(tris):
        xs, ys = [v.x for v in uv], [v.y for v in uv]
        for gx in range(int(min(xs) * G), int(max(xs) * G) + 1):
            for gy in range(int(min(ys) * G), int(max(ys) * G) + 1):
                grille.setdefault((gx, gy), []).append(k)
    cibles, nulles = set(), 0
    for k, (_, _, ar, uv) in enumerate(tris):
        if ar < 1e-10:
            cibles.add(k)
            nulles += 1
            continue
        c = sum(uv, Vector((0.0, 0.0))) / len(uv)
        for k2 in grille.get((int(c.x * G), int(c.y * G)), ()):
            if k2 != k:
                uv2 = tris[k2][3]
                if any(intersect_point_tri_2d(c, uv2[0], uv2[i], uv2[i + 1]) for i in range(1, len(uv2) - 1)):
                    cibles.add(k if ar <= tris[k2][2] else k2)
    for k in cibles:
        uvd, lis, _, uv = tris[k]
        point, vus, front = uv[0], {k}, [k]
        for _ in range(6):
            suivant = []
            for a in front:
                for b in voisins.get(a, ()):
                    if b not in vus:
                        vus.add(b)
                        suivant.append(b)
            saines = [b for b in suivant if b not in cibles]
            if saines:
                uvb = tris[max(saines, key=lambda b: tris[b][2])][3]
                point = sum(uvb, Vector((0.0, 0.0))) / len(uvb)
                break
            front = suivant
        for li in lis:
            uvd[li].uv = point
    print("atlas : %d faces nulles + %d faces en chevauchement neutralisées" % (nulles, len(cibles) - nulles))


def uv_atlas_dl(objs, angle=66, marge=0.0022):
    """Pétales : dépliage propre écrit à la construction (attribut de face « ile ») ; le reste en smart project ;
    puis même densité partout, petites pièces cachées réduites, grands lotus agrandis, et rangement commun."""
    tex = textures_dl(objs)
    vl = bpy.context.view_layer
    vl.update()
    for o in tex:
        me = o.data
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        me.uv_layers.active = me.uv_layers["UVMap"]
        a = me.attributes.get("ile")
        ile = [0] * len(me.polygons)
        if a is not None:
            a.data.foreach_get("value", ile)
        me.vertices.foreach_set("select", [False] * len(me.vertices))
        me.edges.foreach_set("select", [False] * len(me.edges))
        me.polygons.foreach_set("select", [i == 0 for i in ile])
    for o in vl.objects:
        if o is not None:
            o.select_set(False)
    for o in tex:
        o.select_set(True)
    vl.objects.active = tex[0]
    bpy.context.scene.tool_settings.mesh_select_mode = (False, False, True)
    with bpy.context.temp_override(active_object=tex[0], object=tex[0], selected_objects=tex, selected_editable_objects=tex):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.002, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode="OBJECT")
        reduire_ilots(tex)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        try:
            bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=marge)
        except TypeError:
            bpy.ops.uv.pack_islands(rotate=True, margin=marge)
        bpy.ops.object.mode_set(mode="OBJECT")
    for o in tex:
        for d in o.data.uv_layers.active.data:
            d.uv = (0.5 + (d.uv[0] - 0.5) * 0.99, 0.5 + (d.uv[1] - 0.5) * 0.99)
    occ = sum(abs(sum(a.x * b.y - b.x * a.y for a, b in zip(uv, uv[1:] + uv[:1]))) / 2
              for o in tex for uv in ([o.data.uv_layers.active.data[li].uv for li in p.loop_indices] for p in o.data.polygons))
    print("atlas : occupation %.0f %%" % (occ * 100))


def galbe_dense(objs):
    """Carte normale de la carcasse : le galbe de la version dense (voxel) cuit sur la version légère."""
    img = bpy.data.images[ID + "_Normale"]
    c = objs["Corps_Carcasse"]
    COLL.objects.link(DENSE)
    noeuds = []
    for m in set(s.material for s in c.material_slots):
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img
        m.node_tree.nodes.active = t
        noeuds.append((m, t))
    bpy.ops.object.select_all(action="DESELECT")
    DENSE.select_set(True)
    c.select_set(True)
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", use_selected_to_active=True, use_clear=False, margin=6,
                        cage_extrusion=0.0007, max_ray_distance=0.0020)
    img.save()
    for m, t in noeuds:
        m.node_tree.nodes.remove(t)
    COLL.objects.unlink(DENSE)
    print("galbe de la carcasse cuit dans la normale")


def combler_fond(objs, dossier):
    """Remplit le fond NOIR des 4 cartes par la couleur de l'îlot le plus proche : en jeu l'arme est petite, Roblox lit les
    versions réduites de l'atlas (mipmaps) et le noir baverait sur le bord des pétales et des tiges. L'intérieur des
    îlots (masque tracé d'après les UV) n'est pas touché."""
    import numpy as np
    n = None
    for nom in ("Couleur", "Metal", "Rugosite", "Normale"):
        f = os.path.join(dossier, ID + "_" + nom + ".png")
        img = bpy.data.images.load(f, check_existing=False)
        img.colorspace_settings.name = "Non-Color"                    # valeurs brutes du fichier
        if n is None:
            n = img.size[0]
            plein = np.zeros((n, n), dtype=bool)
            for o in textures_dl(objs):
                uv, me = o.data.uv_layers.active.data, o.data
                me.calc_loop_triangles()
                for t in me.loop_triangles:
                    P = np.array([uv[i].uv[:] for i in t.loops]) * n - 0.5
                    x0, y0 = np.maximum(np.floor(P.min(0)).astype(int), 0)
                    x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int), n - 1)
                    d = (P[1, 0] - P[0, 0]) * (P[2, 1] - P[0, 1]) - (P[1, 1] - P[0, 1]) * (P[2, 0] - P[0, 0])
                    if abs(d) < 1e-9 or x1 < x0 or y1 < y0:
                        continue
                    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                    a = ((P[1, 0] - X) * (P[2, 1] - Y) - (P[1, 1] - Y) * (P[2, 0] - X)) / d
                    b = ((P[2, 0] - X) * (P[0, 1] - Y) - (P[2, 1] - Y) * (P[0, 0] - X)) / d
                    plein[y0:y1 + 1, x0:x1 + 1] |= (a >= 0) & (b >= 0) & (a + b <= 1)
        px = np.empty(n * n * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(n, n, 4)
        avant = px[plein].copy()
        # réductions successives (moyenne des seuls pixels pleins), puis remontée dans les trous
        niveaux = [(px[..., :3] * plein[..., None], plein.astype(np.float32))]
        while niveaux[-1][1].shape[0] > 1:
            c, w = niveaux[-1]
            k = w.shape[0] // 2
            cs = (c * w[..., None]).reshape(k, 2, k, 2, 3).sum((1, 3))
            ws = w.reshape(k, 2, k, 2).sum((1, 3))
            niveaux.append((cs / np.maximum(ws, 1e-6)[..., None], (ws > 0).astype(np.float32)))
        c = niveaux[-1][0]
        for cf, wf in reversed(niveaux[:-1]):
            g = c.repeat(2, 0).repeat(2, 1)
            c = np.where(wf[..., None] > 0, cf, g)
        px[..., :3] = c
        assert np.abs(px[plein] - avant).max() < 1e-6
        img.pixels.foreach_set(px.ravel())
        img.filepath_raw, img.file_format = f, "PNG"
        img.save()
        bpy.data.images.remove(img)
        ancienne = bpy.data.images.get(ID + "_" + nom)
        if ancienne is not None and ancienne.filepath_raw:
            ancienne.reload()
    print("fond des cartes comblé (%.0f %% de l'atlas est occupé)" % (100.0 * plein.mean()))


def appliquer_cuit_dl(objs):
    m = CS["mat_cuit"]("DL_Cuit", D, ID)
    for o in textures_dl(objs):
        o.data.materials.clear()
        o.data.materials.append(m)
        for poly in o.data.polygons:
            poly.material_index = 0


def allumer(k):
    """force du cœur d'or : 0 fermé, 0,5 demi, 1 grand ouvert (en jeu c'est le client qui la règle)."""
    b = B["bsdf"](MAT["Coeur"])
    b.inputs["Emission Strength"].default_value = 0.5 + 1.9 * k


def nettoyer_attributs(objs):
    for o in objs.values():
        if o.type != "MESH":
            continue
        for nom in ("pu", "pv", "pf", "ile", "sl", "an"):
            a = o.data.attributes.get(nom)
            if a is not None:
                o.data.attributes.remove(a)


def rendu_jeu(objs, fichier, k=0.0, echantillons=64, **kw):
    r = poser_petales(objs, k)
    allumer((k + 1.0) / 2.0)
    B["rendu_jeu"](objs, fichier, echantillons=echantillons, **kw)
    allumer(0.5)
    r()


VUE_LOTUS = tuple(LOTUS_C + LOTUS_N * 0.006)


def rendu_vitrine(objs, dossier, plans, echantillons=96, k=0.0, chien=0.42, resolution=(1920, 1080), prefixe="vitrine"):
    """Studio de la skill blender-armes ; « detail » = le grand lotus, « dos » = l'angle de la caméra du jeu, de près."""
    G = {"__name__": "studio"}
    exec(compile(open(B["STUDIO"], encoding="utf-8").read(), B["STUDIO"], "exec"), G)
    G["PLANS"]["detail"] = dict(dir=(1.0, 0.62, 0.42), lens=135, cadre=0.40)
    G["PLANS"]["dos"] = dict(dir=(0.52, 0.86, 0.42), lens=100, cadre=0.62)
    G["PLANS"]["ouvert"] = dict(dir=(1.0, 0.42, 0.30), lens=90, cadre=0.98)
    G["PLANS"]["bouche"] = dict(dir=(1.0, -0.9, 0.45), lens=120, cadre=0.50)
    G["PLANS"]["droite"] = dict(dir=(-1.0, -0.30, 0.25), lens=90, cadre=1.0)
    r1 = B["poser"](objs, chien=chien)
    r2 = poser_petales(objs, k)
    allumer((k + 1.0) / 2.0)
    arme = [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]
    centre, dim = G["studio"](cibles=[o.name for o in arme], ambiance="studio")
    G["PLANS"]["dos"]["vise"] = tuple((Vector((0.004, 0.012, 0.040)) - centre) / dim.length)
    G["PLANS"]["bouche"]["vise"] = tuple((Vector((0.0, -0.150, 0.060)) - centre) / dim.length)
    for p in plans:
        G["rendre"](dossier, plans=[p], echantillons=echantillons, prefixe=prefixe, vise_detail=VUE_LOTUS if p == "detail" else None,
                    resolution=resolution)
    G["demonter"]()
    allumer(0.5)
    r2()
    r1()


CIEL_CLAIR = dict(ciel=(0.86, 0.93, 1.0), soleil=4.6)
CIEL_SOMBRE = dict(ciel=(0.16, 0.18, 0.24), soleil=1.6)


def tous_les_rendus():
    rendu_jeu(objs, os.path.join(REN, "vue_jeu.png"))
    rendu_jeu(objs, os.path.join(REN, "vue_jeu_ferme.png"), -1.0)
    rendu_jeu(objs, os.path.join(REN, "vue_jeu_ouvert.png"), 1.0)
    rendu_jeu(objs, os.path.join(REN, "vue_ads.png"), mode="ads")
    rendu_jeu(objs, os.path.join(REN, "vue_ads_ouvert.png"), 1.0, mode="ads")
    rendu_jeu(objs, os.path.join(REN, "vue_jeu_clair.png"), **CIEL_CLAIR)
    rendu_jeu(objs, os.path.join(REN, "vue_jeu_sombre.png"), **CIEL_SOMBRE)
    B["rendu_planche_mecanique"](objs, REN)
    rendu_vitrine(objs, REN, ["hero", "profil", "detail", "dos"])
    rendu_vitrine(objs, REN, ["ouvert"], k=1.0)


F_BLEND = os.path.join(D, "Dawnlotus_Sheriff.blend")
if EN_DIRECT:
    B["montrer"](Vector((0.0, -0.07, 0.005)), 0.50)
    rafraichir()
elif ETAPES == "geo":
    pass
elif ETAPES == "apercu":
    d = APERCU_DIR
    ech = int(os.environ.get("DL_ECH", "24"))
    plans = os.environ.get("DL_PLANS", "jeu,ouvert,ferme,ads,hero,profil,detail,dos").split(",")
    for p, k, kw in (("jeu", 0.0, {}), ("ferme", -1.0, {}), ("ouvert", 1.0, {}), ("ads", 0.0, dict(mode="ads")),
                     ("adsouvert", 1.0, dict(mode="ads")), ("clair", 0.0, CIEL_CLAIR), ("sombre", 0.0, CIEL_SOMBRE)):
        if p in plans:
            rendu_jeu(objs, os.path.join(d, "vue_%s.png" % p), k, echantillons=ech, **kw)
    vit = [p for p in ("hero", "profil", "detail", "dos", "bouche", "droite") if p in plans]
    if vit:
        rendu_vitrine(objs, d, vit, echantillons=ech, resolution=(1440, 810))
    for p, q, k in (("vouvert", "ouvert", 1.0), ("vdetailo", "detail", 1.0), ("vdoso", "dos", 1.0), ("vdetailf", "detail", -1.0),
                    ("vdosf", "dos", -1.0)):
        if p in plans:
            rendu_vitrine(objs, d, [q], echantillons=ech, k=k, resolution=(1440, 810), prefixe={1.0: "o", -1.0: "f"}[k])
    if "meca" in plans:
        B["rendu_planche_mecanique"](objs, d, echantillons=10)
    print("APERCU : %s (%.1f s)" % (d, time.time() - T0))
else:
    assert not ERR, "le modèle ne respecte pas le contrat (voir VERIFICATION)"
    uv_atlas_dl(objs)
    neutraliser_uv(objs)
    ERR, RAPPORT = controles(objs, uv=True)
    assert not ERR
    CS["cuire"](objs, D, ID, res=2048, cibles=textures_dl(objs))
    galbe_dense(objs)
    combler_fond(objs, D)
    appliquer_cuit_dl(objs)
    allumer(0.5)
    nettoyer_attributs(objs)
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write("SIX SHOTS — Sheriff « Dawnlotus » : triangles, contrat, collisions, bras, visée\n\n")
        f.write(RAPPORT)
        f.write("\n".join(ETUDE) + "\n")
    bpy.ops.wm.save_as_mainfile(filepath=F_BLEND, copy=True, relative_remap=True)
    tous_les_rendus()
    print("TOUT : %.1f s" % (time.time() - T0))
