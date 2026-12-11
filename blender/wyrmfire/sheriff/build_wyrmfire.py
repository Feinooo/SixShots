# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « WYRMFIRE » (MYTHIC, 10e et dernier revolver du LOADOUT) : un revolver FORGÉ DANS UN DRAGON.
Contrats : docs/wyrmfire/CONTRAT_SHERIFF.md + docs/wyrmfire/DIRECTION_ARTISTIQUE.md
           (+ docs/skins_basiques/CONTRAT_MODELE.md pour les repères et la mécanique).

Intention : une relique de dragon, pas un jouet.
  - carcasse et barillet en ÉCAILLES D'OBSIDIENNE (brun-rouge, pas noir) : grandes plaques en recouvrement (vraie
    géométrie) sur les flancs, le dos et le barillet, fines écailles dans la carte normale ; la LAVE respire dans
    certaines fentes (pièces Lave_* que le jeu allume) et dans de fines craquelures (carte d'émission) ;
  - le canon est le COU du dragon (écailles plus fines, plaques ventrales, collier de bronze, fissure de lave
    sinueuse sur chaque flanc) et finit en TÊTE longue et basse (crocodile / serpent) : arcades, yeux, naseaux,
    deux CORNES de bronze couchées le long du cou, dents d'ivoire, petite corne frontale de bronze = le guidon ;
  - MÂCHOIRE inférieure mobile (charnière derrière la gueule, joues de bronze-obsidienne qui cachent l'articulation),
    gueule tapissée de lave (Lave_Gorge) ; la balle sort de la gueule (Marqueur_Bout) ;
  - barillet « ŒUF DE DRAGON » : coque d'écailles, 6 cannelures remplies de lave (Barillet_Lave), bagues et bords des
    chambres en bronze ;
  - crosse gainée de CUIR DE DRAGON, bague de bronze d'où partent 4 serres qui tiennent une BRAISE (Lave_Braise).
  Rien du Hollyquill (pas de piquants, pas de crête, pas de rangée de lumières, pas d'or ciselé façon décoration).

Lancer :
  en direct (Blender du user, MCP ; prendre le verrou commun blender/.verrou_blender d'abord) :
      p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\wyrmfire\\sheriff\\build_wyrmfire.py"
      exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
      -> scène « Wyrmfire_Sheriff » (aperçu pièce par pièce, rien n'est sauvegardé)
  headless (UV, bake 2048 des 5 cartes, rendus, export) :
      "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
      WF_ETAPES=geo     : géométrie + contrôles seulement (rapport imprimé)
      WF_ETAPES=apercu  : + rendus rapides sans bake dans WF_APERCU_DIR (WF_PLANS=jeu,gueule,ads,hero,profil,detail,
                          vgueule,meca ; WF_ECH = échantillons)
      WF_ETAPES=tout    : tout (défaut)

Convention : mètres, X = flanc GAUCHE vu en jeu (le barillet sort de ce côté), -Y = avant, Z = haut.
Outils réécrits ici (commun_basique.py n'est pas modifié) : scène « Wyrmfire_Sheriff », vérification des noms
Machoire / Lave_ / Yeux et du budget 12 000-18 000, 5e carte (émissif), matériau cuit avec émission, pose de la
mâchoire, étude de la mâchoire (angle maxi, trajectoire de la balle), garde de la griffe au bras du jeu.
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

ID = "Wyrmfire"
D = r"C:\Users\User\Documents\SixShots\blender\wyrmfire\sheriff"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("WF_ETAPES", "tout")
APERCU_DIR = os.environ.get("WF_APERCU_DIR", "") or os.path.join(D, "apercu")
NOM_SCENE = "Wyrmfire_Sheriff"
BUDGET = (12000, 18000)
T0 = time.time()


def preparer():
    """Scène « Wyrmfire_Sheriff » (en direct) ou scène vidée (headless) + collection du même nom vidée.
    Ne touche à rien d'autre : en direct, une collection étrangère liée à cette scène est seulement détachée."""
    if EN_DIRECT:
        # Blender PARTAGÉ (un autre agent travaille dans une autre scène) : on ne vise QUE la scène et la collection
        # « Wyrmfire_Sheriff », par leur nom ; la fenêtre affiche notre scène pendant la construction.
        sc = bpy.data.scenes.get(NOM_SCENE) or bpy.data.scenes.new(NOM_SCENE)
        win = bpy.context.window or bpy.context.window_manager.windows[0]
        win.scene = sc
        for c in list(sc.collection.children):
            if c.name != NOM_SCENE:
                sc.collection.children.unlink(c)          # détachée, pas supprimée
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


def rafraichir():
    if EN_DIRECT:
        try:
            with ctx():
                bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
        except Exception:
            pass


# =================================================================== COTES (mètres)
ZB = 0.060                          # axe du canon = chambre du haut = axe de la gueule
OFF_CH = 0.0135                     # rayon du cercle des chambres
ZC = ZB - OFF_CH                    # 0.0465 : axe du barillet
CY0, CY1 = -0.0425, 0.0055          # face avant / face arrière du barillet
YC = (CY0 + CY1) / 2.0
R_CH = 0.0047
DEMI = 0.0135                       # demi-épaisseur de la carcasse
Z_PONT = 0.0850
VISEE_Z = 0.0942                    # Marqueur_Visee (caméra de visée)
Z_CRAN = 0.0905                     # fond du cran de mire
X_CRAN = 0.0040
Y_AR_CANON = -0.0500
R_TIGE, R_TETE_TIGE = 0.0022, 0.0026
Y_TIGE1 = -0.0995                   # bout de la tige d'éjection (avant le bouton de bronze)
PRISE = Vector((0.0, 0.028, -0.014))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DETENTE = Vector((0.0, -0.0075, 0.0115))
AXE_GRUE = Vector((0.0100, -0.0480, 0.0135))
CAM_ADS = Vector((0.0, 0.3367, VISEE_Z))  # caméra de visée du jeu (2,7 studs derrière la prise)
BOUT = Vector((0.0, -0.235, ZB))

# --- tête
ZL = 0.0605                         # dessous de la mâchoire du HAUT (lèvre)
ZJ = 0.0597                         # dessus de la mâchoire du BAS (fermée)
CHARN = Vector((0.0, -0.1855, 0.0570))   # charnière de la mâchoire = Marqueur_AxeMachoire (axe parallèle à X)
R_ARC_GORGE = 0.0145                # face avant de la gorge : arc de cercle autour de la charnière
R_ARC_MACH = 0.0156                 # paroi arrière de la mâchoire : arc concentrique (la mâchoire glisse sans toucher)
Y_GORGE = -0.2004                   # fond de la gueule (lave)
GUIDON_Z = 0.0939                   # sommet de la corne frontale (guidon), sous la ligne de mire

# profil de la tête : y, demi-largeur à la lèvre W, hauteur au-dessus de la lèvre H, exposant de la super-ellipse,
# hauteur de la cavité de la gueule Pc (0 = pas de gueule : crâne plein)
TETE = [
    (-0.2445, 0.0030, 0.0048, 2.3, 0.0018),
    (-0.2432, 0.0050, 0.0074, 2.3, 0.0030),
    (-0.2410, 0.0062, 0.0090, 2.4, 0.0038),
    (-0.2380, 0.0068, 0.0097, 2.5, 0.0042),     # renflement des naseaux
    (-0.2340, 0.0065, 0.0096, 2.5, 0.0042),
    (-0.2290, 0.0065, 0.0098, 2.5, 0.0043),
    (-0.2240, 0.0069, 0.0103, 2.5, 0.0044),
    (-0.2180, 0.0075, 0.0113, 2.5, 0.0046),
    (-0.2120, 0.0081, 0.0127, 2.5, 0.0048),
    (-0.2060, 0.0088, 0.0146, 2.4, 0.0050),
    (-0.2000, 0.0094, 0.0170, 2.4, 0.0052),
    (-0.1960, 0.0100, 0.0194, 2.4, 0.0),        # arcades
    (-0.1920, 0.0106, 0.0207, 2.3, 0.0),
    (-0.1880, 0.0111, 0.0209, 2.3, 0.0),
    (-0.1840, 0.0112, 0.0199, 2.2, 0.0),
    (-0.1800, 0.0109, 0.0180, 2.2, 0.0),
    (-0.1760, 0.0103, 0.0154, 2.1, 0.0),
    (-0.1720, 0.0097, 0.0127, 2.05, 0.0),
    (-0.1680, 0.0092, 0.0103, 2.0, 0.0),
    (-0.1640, 0.0089, 0.0085, 2.0, 0.0),         # se fond dans le cou
]


def tete(y):
    """(W, H, n, Pc) interpolés le long de la tête."""
    if y <= TETE[0][0]:
        return TETE[0][1:]
    for a, b in zip(TETE, TETE[1:]):
        if a[0] <= y <= b[0]:
            t = (y - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, 5))
    return TETE[-1][1:]


def arche(W, H, n, N, z0=ZL):
    """Super-ellipse de la lèvre droite (x = +W) à la lèvre gauche (x = -W) en passant par le dessus."""
    pts = []
    for i in range(N + 1):
        a = math.pi * i / N
        c, s = math.cos(a), math.sin(a)
        pts.append((W * math.copysign(abs(c) ** (2.0 / n), c), z0 + H * abs(s) ** (2.0 / n)))
    return pts


def point_tete(y, a):
    """Point de la surface de la tête à l'abscisse y, angle a de la super-ellipse (0 = lèvre droite... ici a mesuré
    depuis la lèvre GAUCHE +X : a = 0 -> x = +W), et sa normale extérieure approchée."""
    W, H, n, _ = tete(y)
    c, s = math.cos(a), math.sin(a)
    p = Vector((W * math.copysign(abs(c) ** (2.0 / n), c), y, ZL + H * abs(s) ** (2.0 / n)))
    a2 = a + 0.01
    c2, s2 = math.cos(a2), math.sin(a2)
    q = Vector((W * math.copysign(abs(c2) ** (2.0 / n), c2), y, ZL + H * abs(s2) ** (2.0 / n)))
    t = (q - p).normalized()
    nrm = Vector((t.z, 0.0, -t.x))
    if nrm.dot(Vector((p.x, 0.0, p.z - ZL))) < 0:
        nrm = -nrm
    return p, nrm.normalized()


def w_haut(y):
    return tete(y)[0]


def w_bas(y):
    """demi-largeur de la mâchoire du bas (2,4 mm plus étroite : les dents du haut tombent à l'extérieur)."""
    return max(0.0026, w_haut(y) - 0.0024)


def rn(y):
    """rayon du cou (canon) : 10 mm à la sortie de la carcasse -> 9,2 mm sous la tête."""
    t = min(1.0, max(0.0, (y - Y_AR_CANON) / (-0.172 - Y_AR_CANON)))
    return 0.0100 + (0.0092 - 0.0100) * t ** 0.8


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


def tuile(bm, surf, u0, u1, v0, v1, h0=0.00012, h1=0.0011, dome=0.00030, a=0.45, n_arc=6, base=-0.0003,
          anneau=0.62, mat=0):
    """ÉCAILLE EN RECOUVREMENT (vraie géométrie) posée sur une surface paramétrée surf(u, v, h) -> point à la hauteur
    h au-dessus de la surface. u = sens de la longueur : u0 = bord avant (glissé sous l'écaille précédente, presque à
    plat), u1 = LÈVRE libre (arrondie, relevée) ; v = sens de la largeur. Ouverte en dessous (posée dans la surface).
    Attribut « es » (0 à l'avant -> 1 à la lèvre) pour le matériau."""
    es = couche(bm, "es")
    cont = [(0.0, -0.80), (0.0, 0.80)]
    for i in range(n_arc + 1):
        psi = math.pi * i / n_arc
        cont.append((1.0 - a + a * math.sin(psi), math.cos(psi)))
    vc = (v0 + v1) / 2.0

    def P(s, t, h):
        return surf(u0 + s * (u1 - u0), vc + t * (v1 - v0) / 2.0, h)

    def haut(s, t):
        return h0 + (h1 - h0) * max(0.0, s) ** 0.8
    sc = 0.55
    faces = []
    ext = []
    pied = []
    for s, t in cont:
        v = bm.verts.new(P(s, t, haut(s, t) * 0.80))
        v[es] = s
        ext.append(v)
        w = bm.verts.new(P(s, t, base))
        w[es] = s
        pied.append(w)
    n = len(cont)
    centre = bm.verts.new(P(sc, 0.0, haut(sc, 0.0) + dome * 1.15))
    centre[es] = sc
    if anneau:
        inn = [(sc + (s - sc) * anneau, t * anneau) for s, t in cont]
        mid = []
        for s, t in inn:
            v = bm.verts.new(P(s, t, haut(s, t) + dome * (1.0 - t * t)))
            v[es] = s
            mid.append(v)
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((ext[i], ext[j], mid[j], mid[i])))
            faces.append(bm.faces.new((mid[i], mid[j], centre)))
    else:
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((ext[i], ext[j], centre)))
    for i in range(1, n):                  # bord avant (0 -> 1) : à plat, glissé sous l'écaille précédente, pas de jupe
        j = (i + 1) % n
        faces.append(bm.faces.new((pied[i], pied[j], ext[j], ext[i])))
    ref = P(sc, 0.0, haut(sc, 0.0) * 0.35)
    for f in faces:
        f.material_index = mat
        f.normal_update()
        if f.normal.dot(f.calc_center_median() - ref) < 0:
            f.normal_flip()
    return faces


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

    def emission(self, masque):
        """Masque d'émission 0..1 sur « Emission Strength » (c'est lui qui est cuit dans _Emissif.png)."""
        self.b.inputs["Emission Color"].default_value = B["srgb"](TEINTE_EMISSIF)
        self.brancher(masque, self.b.inputs["Emission Strength"])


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


# palette (sRGB 0-255)
OBS_A, OBS_B, OBS_BORD = (88, 42, 34), (102, 50, 40), (122, 62, 47)
BRONZE = (206, 134, 58)
OS = (232, 214, 180)
CUIR_A, CUIR_B = (128, 30, 26), (150, 40, 30)
ACIER = (88, 92, 104)
LAVE = (150, 40, 12)                 # couleur unie des pièces Lave_* (le jeu les allume en Neon)
LAVE_CHAUDE = (255, 96, 16)
LAVE_BLANCHE = (255, 196, 80)
YEUX = (255, 150, 40)
TEINTE_EMISSIF = (255, 110, 28)      # teinte proposée pour le masque _Emissif.png
FORCE_EMISSIF = 1.5


def mat_obsidienne(nom, cellule, fentes=0.0, allonge=0.8, eclair=0.0):
    """Obsidienne brun-rouge (pas noire) : fines écailles en relief (Voronoi), bord des écailles plus clair, rainures
    sombres ; fentes > 0 : de fines craquelures de lave brillent dans certaines rainures (masque d'émission)."""
    g = Graphe(nom)
    v = g.coords((1.0, allonge, 1.0))
    ech = 1.0 / cellule
    dte = g.voronoi(v, ech, "DISTANCE_TO_EDGE").outputs["Distance"]
    rnd = g.cellules(v, ech)
    plaque = g.plage(dte, 0.0, 0.07, 0.0, 1.0)
    bombe = g.plage(dte, 0.0, 0.30, 0.0, 1.0)
    k = 1.0 + eclair
    base = g.melange(rnd, lin(tuple(min(255, c * k) for c in OBS_A)), lin(tuple(min(255, c * k) for c in OBS_B)))
    bord = g.op("MULTIPLY", g.plage(dte, 0.03, 0.16, 1.0, 0.0), plaque)
    col = g.melange(g.op("MULTIPLY", bord, 0.8), base, lin(OBS_BORD))
    col = g.melange(g.op("MULTIPLY", g.op("SUBTRACT", 1.0, plaque), 0.85), col, lin((54, 26, 22)))
    usure = g.op("MULTIPLY", masque_arete(g, 0.0010), 0.40)
    col = g.melange(usure, col, lin((146, 80, 58)))
    emi = 0.0
    if fentes > 0:
        zone = g.plage(g.bruit(g.coords(), 40.0, 2.0), 0.70 - 0.08 * fentes, 0.74 - 0.08 * fentes, 0.0, 1.0)
        fente = g.op("MULTIPLY", g.plage(dte, 0.0, 0.025, 1.0, 0.0), zone)
        col = g.melange(fente, col, lin(LAVE_CHAUDE))
        emi = fente
    metal = g.plage(plaque, 0.0, 1.0, 0.15, 0.34)
    rugo = g.plage(plaque, 0.0, 1.0, 0.62, 0.45)
    g.sortie(col, metal, rugo)
    g.emission(emi)
    g.bosse(bombe, 0.55, 0.0004)
    return g.m


def mat_tuile(nom, sombre=(74, 36, 30), clair=(118, 58, 44)):
    """Grande écaille d'obsidienne : plus sombre à l'avant (sous l'écaille précédente), plus claire vers la lèvre,
    stries de croissance parallèles à la lèvre, arêtes usées brun-rouge clair (lisibles en jeu)."""
    g = Graphe(nom)
    es = g.attr("es")
    v = g.coords()
    t = g.plage(g.bruit(v, 260.0, 3.0), 0.3, 0.7, 0.0, 1.0)
    f = g.op("ADD", g.op("MULTIPLY", es, 0.85), g.op("MULTIPLY", t, 0.25))
    col = g.melange(f, lin(sombre), lin(clair))
    stries = g.op("SINE", g.op("MULTIPLY", es, 2.0 * math.pi * 4.5))
    arete = g.op("MULTIPLY", masque_arete(g, 0.0009), 0.65)
    col = g.melange(arete, col, lin((160, 88, 62)))
    g.sortie(col, g.plage(t, 0.0, 1.0, 0.30, 0.38), g.plage(t, 0.0, 1.0, 0.40, 0.47))
    g.emission(0.0)
    g.bosse(g.op("ADD", g.op("MULTIPLY", stries, 0.25), g.op("MULTIPLY", t, 0.3)), 0.3, 0.00015)
    return g.m


def mat_bronze():
    """Bronze ancien : métal 1, rugosité 0,36-0,42, patine sombre et un peu de vert-de-gris au fond des creux."""
    g = Graphe("WF_Bronze")
    v = g.coords()
    t = g.plage(g.bruit(v, 160.0, 3.0), 0.3, 0.7, 0.0, 1.0)
    base = g.melange(t, lin((196, 124, 52)), lin((216, 144, 66)))
    creux = masque_creux(g, 0.0022, 0.96, 0.62)
    col = g.melange(g.op("MULTIPLY", creux, 0.8), base, lin((104, 64, 32)))
    vert = g.op("MULTIPLY", creux, g.plage(g.bruit(v, 90.0, 2.0), 0.52, 0.66, 0.0, 1.0))
    col = g.melange(g.op("MULTIPLY", vert, 0.65), col, lin((76, 122, 98)))
    arete = g.op("MULTIPLY", masque_arete(g, 0.0007), 0.6)
    col = g.melange(arete, col, lin((240, 180, 100)))
    rugo = g.op("ADD", g.plage(t, 0.0, 1.0, 0.36, 0.42), g.op("MULTIPLY", creux, 0.10))
    g.sortie(col, g.plage(vert, 0.0, 1.0, 1.0, 0.35), g.plage(vert, 0.0, 1.0, rugo, 0.72))
    g.emission(0.0)
    g.bosse(g.bruit(g.coords((900.0, 900.0, 900.0)), 1.0, 2.0), 0.04, 0.0001)
    return g.m


def mat_os():
    """Os / ivoire (dents, bout des cornes) : plus jaune et sombre à la racine (attribut dt : 0 racine -> 1 pointe)."""
    g = Graphe("WF_Os")
    dt = g.attr("dt")
    t = g.plage(g.bruit(g.coords(), 500.0, 2.0), 0.3, 0.7, 0.0, 1.0)
    f = g.op("ADD", g.op("MULTIPLY", dt, 0.9), g.op("MULTIPLY", t, 0.15))
    col = g.melange(f, lin((178, 146, 102)), lin(OS))
    g.sortie(col, 0.0, g.plage(t, 0.0, 1.0, 0.46, 0.54))
    g.emission(0.0)
    g.bosse(t, 0.1, 0.0001)
    return g.m


def mat_cuir():
    """Cuir de dragon de la crosse : grain d'écailles fines (1,7 mm), rainures sombres, bord des grains plus clair."""
    g = Graphe("WF_Cuir")
    v = g.coords((1.0, 1.0, 0.8))
    dte = g.voronoi(v, 1.0 / 0.0017, "DISTANCE_TO_EDGE").outputs["Distance"]
    rnd = g.cellules(v, 1.0 / 0.0017)
    plaque = g.plage(dte, 0.0, 0.10, 0.0, 1.0)
    base = g.melange(rnd, lin(CUIR_A), lin(CUIR_B))
    col = g.melange(g.op("SUBTRACT", 1.0, plaque), base, lin((70, 16, 14)))
    usure = g.op("MULTIPLY", masque_arete(g, 0.0012), 0.5)
    col = g.melange(usure, col, lin((176, 64, 46)))
    g.sortie(col, 0.0, g.plage(plaque, 0.0, 1.0, 0.74, 0.62))
    g.emission(0.0)
    g.bosse(g.plage(dte, 0.0, 0.3, 0.0, 1.0), 0.5, 0.0003)
    return g.m


def mat_acier():
    """Acier bleui : (88, 92, 104), métal 0,8, rugosité 0,38 ; arêtes plus claires."""
    g = Graphe("WF_Acier")
    t = g.plage(g.bruit(g.coords(), 150.0, 3.0), 0.3, 0.7, 0.0, 1.0)
    base = g.melange(t, lin(ACIER), lin((98, 102, 116)))
    arete = g.op("MULTIPLY", masque_arete(g, 0.0007), 0.6)
    col = g.melange(arete, base, lin((146, 150, 164)))
    g.sortie(col, 0.8, g.plage(t, 0.0, 1.0, 0.36, 0.41))
    g.emission(0.0)
    return g.m


def mat_bouche():
    """Intérieur de la mâchoire du bas (langue) : chair rouge sombre veinée de lave (veines dans la carte
    d'émission : on ne les voit que gueule ouverte)."""
    g = Graphe("WF_Bouche")
    v = g.coords((1.0, 0.6, 1.0))
    dte = g.voronoi(v, 1.0 / 0.0024, "DISTANCE_TO_EDGE").outputs["Distance"]
    veine = g.plage(dte, 0.0, 0.07, 1.0, 0.0)
    col = g.melange(veine, lin((118, 30, 18)), lin(LAVE_CHAUDE))
    g.sortie(col, 0.0, 0.5)
    g.emission(g.op("MULTIPLY", veine, 0.85))
    g.bosse(g.op("SUBTRACT", 1.0, veine), 0.3, 0.0002)
    return g.m


def mat_simple(nom, c, metal, rugo, bruit=0.0):
    g = Graphe(nom)
    if bruit:
        t = g.plage(g.bruit(g.coords(), 200.0, 2.0), 0.3, 0.7, 0.0, 1.0)
        c2 = tuple(min(255, int(k * (1 + bruit))) for k in c)
        g.sortie(g.melange(t, lin(c), lin(c2)), metal, rugo)
    else:
        g.sortie(list(lin(c)), metal, rugo)
    g.emission(0.0)
    return g.m


def mat_uni(nom, c, emi=None, force=0.0, rugo=0.4):
    """Matériau UNI (pièces Lave_*, Barillet_Lave, Yeux : pas dans l'atlas, le jeu les allume en Neon)."""
    m, n, l, b = B["nouveau_mat"](nom)
    b.inputs["Base Color"].default_value = B["srgb"](c)
    b.inputs["Roughness"].default_value = rugo
    b.inputs["Emission Color"].default_value = B["srgb"](emi or c)
    b.inputs["Emission Strength"].default_value = force
    return m


def creer_materiaux():
    return {
        "Obs": mat_obsidienne("WF_Obsidienne", 0.0055, fentes=0.8),
        "ObsCou": mat_obsidienne("WF_Obsidienne_Cou", 0.0026, fentes=0.5, allonge=0.65),
        "ObsTete": mat_obsidienne("WF_Obsidienne_Tete", 0.0019, fentes=0.25, allonge=0.7, eclair=0.06),
        "Tuile": mat_tuile("WF_Tuile"),
        "TuileCou": mat_tuile("WF_Tuile_Cou", (76, 38, 31), (120, 61, 46)),
        "Ventre": mat_tuile("WF_Ventre", (100, 58, 44), (146, 90, 64)),
        "Bronze": mat_bronze(),
        "Os": mat_os(),
        "Cuir": mat_cuir(),
        "Acier": mat_acier(),
        "Bouche": mat_bouche(),
        "Ame": mat_simple("WF_Ame", (40, 30, 30), 0.3, 0.65),
        "Laiton": mat_simple("WF_Laiton", (206, 156, 74), 1.0, 0.36, 0.06),
        "Cuivre": mat_simple("WF_Cuivre", (196, 104, 62), 1.0, 0.38, 0.06),
        "Amorce": mat_simple("WF_Amorce", (200, 194, 182), 1.0, 0.36),
        "Lave": mat_uni("WF_Lave", LAVE, LAVE_CHAUDE, 3.0),
        "Yeux": mat_uni("WF_Yeux", YEUX, YEUX, 3.0, rugo=0.25),
    }


# ------------------------------------------------------------------ pièces, coupes, figer
PIECES = []
COUPEURS = []
MAT = {}


def piece(nom, construire, groupe, mat, biseau=0.0, segs=2, angle=30, profil=0.5, lisse=True, pondere=True, vif=50,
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


# =================================================================== CONTOURS (profils dans le plan Y-Z)
# hausse, dos de la carcasse, chien, crosse = ceux du Service (validés en jeu : prise en main, chien visible)
HAUSSE = [(-0.0200, 0.0852), (-0.0110, 0.0868), (-0.0030, 0.0900), (0.0040, 0.0945), (0.0090, 0.0962),
          (0.0168, 0.0962), (0.0195, 0.0949), (0.0213, 0.0906)]
DOS_CTRL = [(0.0248, 0.0838), (0.0322, 0.0800), (0.0390, 0.0735), (0.0445, 0.0646), (0.0478, 0.0545),
            (0.0492, 0.0432), (0.0495, 0.0332), (0.0493, 0.0270)]
CHIEN = [(0.0132, 0.0700), (0.0132, 0.0480), (0.0150, 0.0385), (0.0195, 0.0325), (0.0250, 0.0318), (0.0298, 0.0350),
         (0.0320, 0.0420), (0.0335, 0.0525), (0.0378, 0.0630), (0.0440, 0.0715), (0.0500, 0.0778), (0.0540, 0.0820),
         (0.0547, 0.0853), (0.0512, 0.0875), (0.0440, 0.0870), (0.0365, 0.0848), (0.0290, 0.0812), (0.0215, 0.0770),
         (0.0160, 0.0735)]
CRETE = [(0.0330, 0.0825), (0.0367, 0.0850), (0.0440, 0.0872), (0.0512, 0.0877), (0.0549, 0.0855), (0.0542, 0.0820),
         (0.0503, 0.0780), (0.0455, 0.0763), (0.0385, 0.0772)]
DESSUS_CRETE = CRETE[1:5]
X_CHIEN, X_CRETE = 0.0030, 0.0040


def contour_carcasse():
    nez_haut = [(-0.0655, 0.0842), (-0.0600, 0.0848), (-0.0500, 0.0850), (-0.0260, Z_PONT)]
    dessous = [(0.0125, 0.0025), (0.0090, 0.0060), (0.0040, 0.0075), (-0.0455, 0.0075), (-0.0476, 0.0088),
               (-0.0484, 0.0118), (-0.0484, 0.0510), (-0.0640, 0.0510), (-0.0652, 0.0580), (-0.0656, 0.0720)]
    return nez_haut + spline(HAUSSE, 2) + spline(DOS_CTRL, 2) + dessous


def z_dessus(y):
    """hauteur du dessus de la carcasse (avant la hausse)."""
    pts = [(-0.0655, 0.0842), (-0.0600, 0.0848), (-0.0500, 0.0850), (-0.0260, Z_PONT), (-0.0200, 0.0852)]
    for a, b in zip(pts, pts[1:]):
        if a[0] <= y <= b[0]:
            return a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0])
    return Z_PONT


def contour_balaye(profil, marge=0.0007):
    """Volume balayé par une pièce du chien de abattu (0) à armé (-0,42 rad autour de AxeChien), + marge."""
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


AVANT_CROSSE = [(0.0125, 0.0025), (0.0150, -0.0060), (0.0178, -0.0170), (0.0196, -0.0300), (0.0208, -0.0450),
                (0.0222, -0.0620), (0.0250, -0.0760), (0.0300, -0.0880), (0.0368, -0.0990), (0.0460, -0.1060)]
ARRIERE_CROSSE = [(0.0493, 0.0270), (0.0522, 0.0120), (0.0565, -0.0060), (0.0612, -0.0280), (0.0652, -0.0520),
                  (0.0680, -0.0720), (0.0690, -0.0880), (0.0668, -0.0995), (0.0608, -0.1068), (0.0530, -0.1100)]
LARGEUR = [0.0148, 0.0160, 0.0168, 0.0173, 0.0176, 0.0177, 0.0177, 0.0176, 0.0174, 0.0170, 0.0164, 0.0156, 0.0145,
           0.0130, 0.0110, 0.0082, 0.0052]
EXPOSANT = [3.6, 3.1, 2.8, 2.7, 2.7, 2.6, 2.4, 2.2]
K_CROSSE, N_CROSSE = 15, 24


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
        W, ex = interp(LARGEUR, s) + gonfle, interp(EXPOSANT, s)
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


def bas_crosse():
    _, av, ar = anneaux_crosse()
    F, Bk = av[-1], ar[-1]
    mid = (F + Bk) / 2
    d = Bk - F
    n2 = Vector((d.y, -d.x)).normalized()
    if n2.dot(mid - (av[-2] + ar[-2]) / 2) < 0:
        n2 = -n2
    return Vector((0.0, *(mid + n2 * 0.0018))), Vector((0.0, n2.x, n2.y))


# =================================================================== CONSTRUCTION
MAT.update(creer_materiaux())
print("matériaux prêts (%.1f s)" % (time.time() - T0))


def miroir(f):
    """construit f(bm, s) pour les deux flancs (s = +1 : flanc gauche +X, s = -1 : flanc droit -X)."""
    return lambda bm: (f(bm, 1.0), f(bm, -1.0))


# ------------------------------------------------------------------ 1) CARCASSE (Corps_Carcasse)
carcasse = piece("Carcasse", lambda bm: bm_prisme(bm, contour_carcasse(), -DEMI, DEMI), "Corps_Carcasse", "Obs",
                 biseau=0.0018, segs=1, angle=30)
couper(carcasse, lambda bm: (
    bm_boite(bm, (-0.05, -0.0436, 0.0240), (0.05, 0.0080, 0.0702)),          # fenêtre du barillet
    bm_boite(bm, (-0.0065, -0.0500, 0.0088), (0.05, -0.0425, 0.0525)),       # logement de la grue (ouvert à gauche)
    bm_prisme(bm, contour_balaye(CHIEN), -0.0036, 0.0036),                   # fente du chien (volume balayé)
    bm_boite(bm, (-0.0034, -0.0135, -0.0050), (0.0034, 0.0020, 0.0165)),     # fente de la détente
))
couper(carcasse, lambda bm: bm_prisme(bm, contour_balaye(CRETE), -0.0044, 0.0044))   # passage de la crête du chien
couper(carcasse, lambda bm: (
    bm_boite(bm, (-X_CRAN, -0.0060, Z_CRAN), (X_CRAN, 0.0250, 0.1000)),      # CRAN DE MIRE
    bm_boite(bm, (-0.0014, -0.0632, Z_PONT - 0.0013), (0.0014, -0.0042, 0.0950)),   # sillon de l'échine (lave)
), apres=True)

# pontet de bronze
GARDE = spline([(-0.0405, 0.0105), (-0.0470, 0.0030), (-0.0494, -0.0065), (-0.0455, -0.0185), (-0.0285, -0.0268),
                (-0.0080, -0.0255), (0.0062, -0.0158), (0.0118, -0.0020), (0.0128, 0.0060)], 2)
piece("Pontet", lambda bm: bm_prisme(bm, ruban(GARDE, 0.0046), -0.0036, 0.0036), "Corps_Carcasse", "Bronze",
      biseau=0.0014, segs=1, angle=30)
# goupille du chien (tête de bronze sur chaque flanc)
piece("Goupille", miroir(lambda bm, s: bm_cyl(bm, 0.0024, s * (DEMI - 0.0003), s * (DEMI + 0.0010),
                                               (AXE_CHIEN.y, AXE_CHIEN.z), seg=10, axe="X")),
      "Corps_Carcasse", "Bronze", biseau=0.0004, segs=1, angle=40)


# grandes écailles des flancs, EN RECOUVREMENT (comme des tuiles) : chaque écaille glisse son bord avant sous la lèvre
# arrondie de la précédente ; une rangée au-dessus du barillet, rangs décalés sur le nez et sur le bouclier arrière.
# Des FISSURES de lave (Lave_Flanc, en creux dans la carcasse) passent là où des écailles sont tombées.
CONTOUR = contour_carcasse()
FISSURES = [   # (y, z, demi-largeur) ; mêmes sur les deux flancs
    [(0.0372, 0.0255, 0.0006), (0.0338, 0.0318, 0.0013), (0.0352, 0.0392, 0.0017), (0.0296, 0.0470, 0.0018),
     (0.0306, 0.0540, 0.0017), (0.0240, 0.0606, 0.0018), (0.0196, 0.0688, 0.0017), (0.0128, 0.0742, 0.0015),
     (0.0080, 0.0786, 0.0008), (0.0058, 0.0796, 0.0003)],
    [(-0.0458, 0.0776, 0.0004), (-0.0478, 0.0762, 0.0012), (-0.0506, 0.0742, 0.0015), (-0.0540, 0.0690, 0.0016),
     (-0.0582, 0.0640, 0.0015), (-0.0600, 0.0575, 0.0010), (-0.0628, 0.0540, 0.0004)],
]
CENTRE_GOUPILLE = (AXE_CHIEN.y, AXE_CHIEN.z)


def dans_poly(p, poly):
    y, z = p
    c = False
    n = len(poly)
    for i in range(n):
        (y1, z1), (y2, z2) = poly[i], poly[(i + 1) % n]
        if (z1 > z) != (z2 > z):
            if y < y1 + (z - z1) * (y2 - y1) / (z2 - z1):
                c = not c
    return c


def dist_poly(p, poly, ferme=True):
    P = Vector(p)
    m = 1.0
    n = len(poly)
    for i in range(n if ferme else n - 1):
        a, b = Vector(poly[i][:2]), Vector(poly[(i + 1) % n][:2])
        ab = b - a
        t = max(0.0, min(1.0, (P - a).dot(ab) / max(ab.length_squared, 1e-14)))
        m = min(m, (a + ab * t - P).length)
    return m


def ruban_var(chemin):
    """ruban 2D de demi-largeur variable [(y, z, demi)] (pointes fines aux deux bouts)."""
    n = len(chemin)
    g, d = [], []
    for i, (y, z, w) in enumerate(chemin):
        a = Vector(chemin[max(i - 1, 0)][:2])
        b = Vector(chemin[min(i + 1, n - 1)][:2])
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x)) * w
        g.append(tuple(Vector((y, z)) + nn))
        d.append(tuple(Vector((y, z)) - nn))
    return g + list(reversed(d))


def tuile_flanc_ok(y0, y1, z0, z1):
    for y in (y0, (y0 + y1) / 2, y1):
        for z in (z0, (z0 + z1) / 2, z1):
            p = (y, z)
            if not dans_poly(p, CONTOUR) or dist_poly(p, CONTOUR) < 0.0012:
                return False
            if -0.0448 < y < 0.0084 and 0.0228 < z < 0.0714:          # fenêtre du barillet (+ marge)
                return False
            if (Vector(p) - Vector(CENTRE_GOUPILLE)).length < 0.0036:
                return False
    c = (y0 + (y1 - y0) * 0.6, (z0 + z1) / 2)
    return all(dist_poly(c, f, ferme=False) > 0.0026 for f in FISSURES)


L_EC, PAS_EC, H_EC, PAS_Z = 0.0108, 0.0080, 0.0078, 0.0082


def grille_flanc():
    out = []
    y = -0.0452                                   # rangée au-dessus du barillet (la plus vue en jeu)
    while y + 0.0116 <= 0.0160:
        if tuile_flanc_ok(y, y + 0.0116, 0.0719, 0.0827):
            out.append((y, y + 0.0116, 0.0719, 0.0827, True))
        y += 0.0086
    fin_bande = y - 0.0086 + 0.0116
    for j in range(10):                           # nez et bouclier arrière : rangs décalés
        z0 = 0.0232 + j * PAS_Z
        z1 = z0 + H_EC
        dec = 0.5 * PAS_EC if j % 2 else 0.0
        nez = [(-0.0640 + dec + c * PAS_EC, -0.0640 + dec + c * PAS_EC + L_EC) for c in range(3)]
        if j % 2:
            nez = [(-0.0640, -0.0640 + dec + L_EC)] + nez
        arr = [(0.0086 + dec + c * PAS_EC, 0.0086 + dec + c * PAS_EC + L_EC) for c in range(6)]
        if j % 2:
            arr = [(0.0086, 0.0086 + dec + L_EC * 0.75)] + arr
        for y0, y1 in nez + arr:
            if y0 < fin_bande and y1 > -0.0452 and z1 > 0.0719 and z0 < 0.0827:
                continue                          # (la rangée du haut couvre déjà ce morceau)
            if y1 > -0.0448 and y0 < 0.0084 and z0 < 0.0714:
                continue
            if tuile_flanc_ok(y0, y1, z0, z1):
                out.append((y0, y1, z0, z1, False))
    return out


TUILES_FLANC = grille_flanc()
print("écailles de flanc : %d par côté" % len(TUILES_FLANC))


def _ecailles_flanc(bm, s):
    surf = lambda u, v, h: Vector((s * (DEMI + h), u, v))
    for y0, y1, z0, z1, rond in TUILES_FLANC:
        tuile(bm, surf, y0, y1, z0, z1, h1=0.0012 if rond else 0.0010, dome=0.00035 if rond else 0.0003,
              n_arc=5 if rond else 4, anneau=0.62 if rond else 0)


piece("Ecailles_Flanc", miroir(_ecailles_flanc), "Corps_Carcasse", "Tuile", recalc=False, vif=45, pondere=False)

# grandes écailles sur l'ARRIÈRE de la carcasse (le « dos » qu'on voit en jeu derrière le chien) : deux colonnes de
# part et d'autre de la fente du chien, lèvres vers le bas, décalées d'une demi-écaille
DOS_COURBE = reechantillonner(spline([(0.0213, 0.0906)] + DOS_CTRL, 6), 80)
_LONG_DOS = [0.0]
for _a, _b in zip(DOS_COURBE, DOS_COURBE[1:]):
    _LONG_DOS.append(_LONG_DOS[-1] + (_b - _a).length)


def point_dos(s_):
    s_ = min(max(s_, 0.0), _LONG_DOS[-1])
    for i in range(len(DOS_COURBE) - 1):
        if _LONG_DOS[i + 1] >= s_:
            t = (s_ - _LONG_DOS[i]) / max(1e-12, _LONG_DOS[i + 1] - _LONG_DOS[i])
            p = DOS_COURBE[i].lerp(DOS_COURBE[i + 1], t)
            tg = (DOS_COURBE[i + 1] - DOS_COURBE[i]).normalized()
            return p, Vector((-tg.y, tg.x))          # la courbe descend : (-dz, dy) pointe vers l'arrière
    return DOS_COURBE[-1], Vector((1.0, 0.0))


def surf_dos(u, v, h):
    p, n = point_dos(u)
    return Vector((v, p.x + n.x * h, p.y + n.y * h))


def _ecailles_arriere(bm):
    L = _LONG_DOS[-1]
    for s, dec in ((1.0, 0.0), (-1.0, 0.0045)):
        u = 0.0030 + dec
        while u + 0.0100 <= L - 0.0035:
            v0, v1 = (0.0050, 0.0118) if s > 0 else (-0.0118, -0.0050)
            tuile(bm, surf_dos, u, u + 0.0100, v0, v1, h1=0.0011, dome=0.0003, a=0.5, n_arc=4, anneau=0)
            u += 0.0088


piece("Ecailles_Arriere", _ecailles_arriere, "Corps_Carcasse", "Tuile", recalc=False, vif=45, pondere=False)


# grandes plaques du dos de la carcasse, de part et d'autre du sillon de lave (décalées gauche / droite)
def _plaques_dos(bm):
    for s, y_debut in ((1.0, -0.0628), (-1.0, -0.0574)):
        y = y_debut
        while y + 0.0110 <= -0.0205:
            surf = lambda u, v, h: Vector((v, u, z_dessus(u) + h))
            v0, v1 = (0.0019, 0.0110) if s > 0 else (-0.0110, -0.0019)
            tuile(bm, surf, y, y + 0.0118, v0, v1, h1=0.0010, dome=0.0003, a=0.5, n_arc=5, anneau=0)
            y += 0.0100


piece("Plaques_Dos", _plaques_dos, "Corps_Carcasse", "Tuile", recalc=False, vif=45, pondere=False)

# fissures : creusées dans la carcasse (0,7 mm), la lave au fond (0,4 mm sous la surface)
couper(carcasse, lambda bm: [bm_prisme(bm, ruban_var(f), s * (DEMI - 0.0007), s * (DEMI + 0.003))
                             for f in FISSURES for s in (1.0, -1.0)], apres=True)
rafraichir()


def _lave_flanc(bm):
    for s in (1.0, -1.0):
        for f in FISSURES:
            large = [(y, z, w + 0.00015) for y, z, w in f]
            bm_prisme(bm, ruban_var(large), s * (DEMI - 0.0010), s * (DEMI - 0.0004))
    bm_boite(bm, (-0.0013, -0.0630, Z_PONT - 0.0013), (0.0013, -0.0044, Z_PONT - 0.0006))


piece("Lave_Flanc", _lave_flanc, "Lave_Flanc", "Lave", vif=40, pondere=False)

# ------------------------------------------------------------------ 2) COU = CANON (Corps_Canon) + Lave_Cou
piece("Cone", lambda bm: bm_cyl(bm, 0.0068, -0.0432, Y_AR_CANON, (0.0, ZB), seg=16), "Corps_Canon", "Acier",
      biseau=0.0004, segs=1, angle=40)


CREUX_COU = 0.0006        # la chair du cou est 0,6 mm sous la base des écailles : joints profonds, lave dedans


def _cou(bm):
    ys = [Y_AR_CANON + (-0.1700 - Y_AR_CANON) * k / 8 for k in range(9)]
    secs = []
    for y in ys:
        r = rn(y) - CREUX_COU
        secs.append([(r * math.sin(2 * math.pi * k / 18), y, ZB + r * math.cos(2 * math.pi * k / 18)) for k in range(18)])
    bm_loft(bm, secs)


piece("Cou", _cou, "Corps_Canon", "ObsCou", vif=0, pondere=False)

# collier de bronze à la sortie de la carcasse (trois bourrelets), aplati dessous (la tige d'éjection passe)
COLLIER = [(-0.0650, 0.0094), (-0.0652, 0.0113), (-0.0674, 0.0115), (-0.0680, 0.0108), (-0.0688, 0.0116),
           (-0.0710, 0.0116), (-0.0716, 0.0108), (-0.0722, 0.0113), (-0.0744, 0.0110), (-0.0749, 0.0092)]
collier = piece("Collier", lambda bm: bm_revolution(bm, COLLIER, 18, (0.0, ZB)), "Corps_Canon", "Bronze", vif=55)
couper(collier, lambda bm: bm_boite(bm, (-0.02, -0.08, 0.030), (0.02, -0.06, ZC + R_TETE_TIGE + 0.0008)))

surf_cou = lambda u, v, h: Vector((math.sin(v) * (rn(u) + h), u, ZB + math.cos(v) * (rn(u) + h)))
PAS_COU, LONG_COU = 0.0074, 0.0096
N_RANGS_COU = 13
Y0_COU = -0.1680
LARG_COU = math.radians(27.0)


def phi_fissure(y):
    """angle (depuis le dessus) de la fissure de lave qui serpente, irrégulière, sur chaque flanc du cou."""
    t = y + 0.17
    return math.radians(66.0 + 13.0 * math.sin(t * 165.0) + 6.0 * math.sin(t * 520.0 + 1.0))


def rangs_cou():
    out = []
    for j in range(N_RANGS_COU):
        y0 = Y0_COU + j * PAS_COU
        cs = []
        for k in range(-4, 5):
            phi = math.radians(30.0) * (k + 0.5 * (j % 2))
            if abs(phi) <= math.radians(101.0):
                cs.append(phi)
        out.append((y0, cs))
    return out


def _ecailles_cou(bm):
    for y0, cs in rangs_cou():
        yc = y0 + LONG_COU * 0.6
        for phi in cs:
            if abs(abs(phi) - phi_fissure(yc)) < math.radians(15.5) and y0 > -0.1700:
                continue                                        # écaille tombée : la lave se voit
            tuile(bm, surf_cou, y0, y0 + LONG_COU, phi - LARG_COU / 2, phi + LARG_COU / 2, h1=0.0010, dome=0.00025,
                  n_arc=3, anneau=0, base=-0.0009)


piece("Ecailles_Cou", _ecailles_cou, "Corps_Canon", "TuileCou", recalc=False, vif=45, pondere=False)


def _ventre(bm):
    for y0, _ in rangs_cou():
        tuile(bm, surf_cou, y0, y0 + LONG_COU, math.radians(104.0), math.radians(256.0), h0=0.00008, h1=0.00045,
              dome=0.00012, a=0.30, n_arc=5, anneau=0, base=-0.0009)


piece("Ventre", _ventre, "Corps_Canon", "Ventre", recalc=False, vif=45, pondere=False)


def _lave_cou(bm):
    """Fissure de lave sous les écailles tombées, sur chaque flanc du cou (dalle mince entre la chair et les
    écailles : ne se voit que là où une écaille manque)."""
    ny, nv = 16, 3
    y_a, y_b = -0.1690, -0.0760
    for s in (1.0, -1.0):
        haut, bas = [], []
        for i in range(ny + 1):
            y = y_a + (y_b - y_a) * i / ny
            pf = phi_fissure(y)
            lh, lb = [], []
            for k in range(nv + 1):
                phi = s * (pf + math.radians(-21.0 + 42.0 * k / nv))
                lh.append(bm.verts.new(surf_cou(y, phi, -0.00012)))
                lb.append(bm.verts.new(surf_cou(y, phi, -CREUX_COU - 0.0001)))
            haut.append(lh)
            bas.append(lb)
        for i in range(ny):
            for k in range(nv):
                f = bm.faces.new((haut[i][k], haut[i][k + 1], haut[i + 1][k + 1], haut[i + 1][k]))
        for i in range(ny):
            for k in (0, nv):
                bm.faces.new((haut[i][k], haut[i + 1][k], bas[i + 1][k], bas[i][k]))
        for i in (0, ny):
            for k in range(nv):
                bm.faces.new((haut[i][k], bas[i][k], bas[i][k + 1], haut[i][k + 1]))


piece("Lave_Cou", _lave_cou, "Lave_Cou", "Lave", vif=40, pondere=False)
rafraichir()

# ------------------------------------------------------------------ 3) TÊTE (Corps_Tete), MÂCHOIRE, GORGE, YEUX
N_ARC = 16


def section_tete(y):
    W, H, n, _ = tete(y)
    out = arche(W, H, n, N_ARC)                       # lèvre +X -> dessus -> lèvre -X
    out += [(-W * 0.55, ZL), (W * 0.55, ZL)]          # dessous plat (la lèvre), retour
    return [(x, y, z) for x, z in out]


def _tete(bm):
    bm_loft(bm, [section_tete(r[0]) for r in TETE])


tete_rec = piece("Tete", _tete, "Corps_Tete", "ObsTete", vif=60, pondere=False)


def _cavite(bm):
    """Volume de la gueule (creusé dans la tête) : sous la voûte du palais, ouvert vers le bas."""
    secs = []
    for r in TETE:
        y = r[0]
        if y < -0.2428 or y > -0.2000:
            continue
        W, H, n, Pc = tete(y)
        Wi = W - 0.0014
        pts = arche(Wi, Pc, 3.0, 10)
        pts += [(-Wi, ZL - 0.004), (Wi, ZL - 0.004)]
        secs.append([(x, y, z) for x, z in pts])
    y = Y_GORGE + 0.0004            # fond de la gueule
    W, H, n, Pc = tete(-0.2000)
    Wi = W - 0.0014
    pts = arche(Wi, Pc, 3.0, 10) + [(-Wi, ZL - 0.004), (Wi, ZL - 0.004)]
    secs[-1] = [(x, y, z) for x, z in pts]
    bm_loft(bm, secs)


couper(tete_rec, _cavite, mat="ObsTete")


def _gorge_os(bm):
    """Gosier sous la tête, entre les deux branches de la mâchoire ; face avant en arc autour de la charnière."""
    ys = [-0.2000, -0.1960, -0.1900, -0.1820, -0.1740, -0.1650]
    secs = []
    for i, y in enumerate(ys):
        zb = 0.0505 + 0.0007 * i / (len(ys) - 1)
        pts = [(0.0056, ZL + 0.0007), (0.0056, 0.0545), (0.0047, zb + 0.0012), (0.0028, zb + 0.0002), (0.0, zb),
               (-0.0028, zb + 0.0002), (-0.0047, zb + 0.0012), (-0.0056, 0.0545), (-0.0056, ZL + 0.0007)]
        sec = []
        for x, z in pts:
            yy = y
            if i == 0:
                yy = CHARN.y - math.sqrt(R_ARC_GORGE ** 2 - (z - CHARN.z) ** 2)
            sec.append((x, yy, z))
        secs.append(sec)
    bm_loft(bm, secs)


piece("Gosier", _gorge_os, "Corps_Tete", "ObsTete", vif=60, pondere=False)

# joues : plaques qui couvrent l'articulation de la mâchoire (à l'extérieur des branches)
JOUE = [(-0.1940, 0.0617), (-0.1930, 0.0578), (-0.1898, 0.0550), (-0.1855, 0.0539), (-0.1812, 0.0546),
        (-0.1782, 0.0572), (-0.1768, 0.0617)]
piece("Joues", lambda bm: [bm_ellipsoide(bm, (s * 0.0103, -0.1872, 0.0590), (0.0014, 0, 0), (0, 0.0100, 0),
                                         (0, 0, 0.0052), su=12, sv=7) for s in (1.0, -1.0)],
      "Corps_Tete", "ObsTete", vif=0, pondere=False)


# arcades sourcilières + cornes de bronze couchées le long du cou (bout en ivoire)
def chemin_corne(s):
    return [(s * 0.0060, -0.1918, 0.0780), (s * 0.0084, -0.1838, 0.0808), (s * 0.0104, -0.1748, 0.0814),
            (s * 0.0118, -0.1658, 0.0805), (s * 0.0127, -0.1572, 0.0793), (s * 0.0130, -0.1497, 0.0789),
            (s * 0.0128, -0.1432, 0.0797)]


R_CORNE = [0.0038, 0.0035, 0.0030, 0.0024, 0.0017, 0.0010, 0.0001]
N_CORNE, COUPE_CORNE = 20, 14


def _cornes(bm, s, partie):
    """corne de bronze annelée, couchée vers l'arrière, pointe d'ivoire légèrement relevée."""
    dt = couche(bm, "dt")
    pts = reechantillonner(spline(chemin_corne(s), 4), N_CORNE)
    rs = [interp(R_CORNE, i / (N_CORNE - 1)) * (1.0 + 0.09 * math.cos(i * 2.3)) for i in range(N_CORNE)]
    rs[-1] = 0.00005
    c = COUPE_CORNE
    if partie == "bronze":
        bm_tube(bm, pts[:c + 1], rs[:c + 1], seg=8, couche=dt, valeurs=[0.0] * (c + 1))
    else:
        bm_tube(bm, pts[c:], rs[c:], seg=8, couche=dt,
                valeurs=[(i - c) / (N_CORNE - 1 - c) for i in range(c, N_CORNE)])


piece("Cornes", miroir(lambda bm, s: _cornes(bm, s, "bronze")), "Corps_Tete", "Bronze", vif=0, pondere=False)
piece("Cornes_Pointe", miroir(lambda bm, s: _cornes(bm, s, "os")), "Corps_Tete", "Os", vif=0, pondere=False)


def _arcades(bm, s):
    pts = [(s * 0.0044, -0.2100, 0.0738), (s * 0.0062, -0.2055, 0.0766), (s * 0.0069, -0.2005, 0.0780),
           (s * 0.0067, -0.1960, 0.0788), (s * 0.0061, -0.1918, 0.0786)]
    bm_tube(bm, reechantillonner(spline(pts, 3), 9), [0.0006, 0.0014, 0.0020, 0.0023, 0.0023, 0.0023,
                                                        0.0024, 0.0026, 0.0028], seg=6)


piece("Arcades", miroir(_arcades), "Corps_Tete", "ObsTete", vif=0, pondere=False)


# guidon : petite corne frontale de bronze (bout en ivoire), sommet juste sous la ligne de mire
def _guidon(bm, partie):
    dt = couche(bm, "dt")
    pts = reechantillonner(spline([(0.0, -0.2012, 0.0768), (0.0, -0.2000, 0.0835), (0.0, -0.1978, 0.0888),
                                   (0.0, -0.1950, 0.0924), (0.0, -0.1918, GUIDON_Z - 0.0002)], 3), 12)
    rs = [0.0026, 0.0024, 0.0022, 0.0020, 0.0018, 0.0016, 0.0014, 0.0012, 0.0010, 0.0007, 0.0004, 0.00005]
    if partie == "bronze":
        bm_tube(bm, pts[:9], rs[:9], seg=8, couche=dt, valeurs=[0.0] * 9)
    else:
        bm_tube(bm, pts[8:], rs[8:], seg=8, couche=dt, valeurs=[0.0, 0.4, 0.8, 1.0])


piece("Guidon", lambda bm: _guidon(bm, "bronze"), "Corps_Tete", "Bronze", vif=0, pondere=False)
piece("Guidon_Pointe", lambda bm: _guidon(bm, "os"), "Corps_Tete", "Os", vif=0, pondere=False)

# yeux (Yeux : une pièce, deux yeux) dans le flanc haut de la tête, sous les arcades ; fente de pupille d'obsidienne
Y_OEIL = -0.2030
A_OEIL = math.radians(52.0)


def oeil(s):
    p, nrm = point_tete(Y_OEIL, A_OEIL)
    p = Vector((s * p.x, p.y, p.z))
    nrm = Vector((s * nrm.x, 0.0, nrm.z))
    t = Vector((0.0, 1.0, 0.0))
    b = nrm.cross(t).normalized()
    return p, nrm, t, b


def _yeux(bm):
    for s in (1.0, -1.0):
        p, nrm, t, b = oeil(s)
        bm_ellipsoide(bm, p + nrm * 0.0002, nrm * 0.0012, t * 0.0026, b * 0.0016, su=10, sv=6)


piece("Yeux", _yeux, "Yeux", "Yeux", vif=0, pondere=False)


def _pupilles(bm):
    for s in (1.0, -1.0):
        p, nrm, t, b = oeil(s)
        bm_ellipsoide(bm, p + nrm * 0.00135, nrm * 0.00018, t * 0.00034, b * 0.0013, su=6, sv=4)


piece("Pupilles", _pupilles, "Corps_Tete", "Ame", vif=0, pondere=False)


# naseaux : deux bosses au bout du museau, trou sombre
def _naseaux(bm, partie):
    for s in (1.0, -1.0):
        x = s * 0.0027
        W, H, n, _ = tete(-0.2392)
        zt = ZL + H * (1.0 - (abs(x) / W) ** n) ** (1.0 / n)
        if partie == "bosse":
            bm_ellipsoide(bm, (x, -0.2392, zt - 0.0002), (0.0013, 0, 0), (0, 0.0019, 0), (0, 0, 0.0009), su=8, sv=5)
        else:
            bm_ellipsoide(bm, (x * 1.08, -0.2399, zt + 0.0005), (0.00062, 0, 0), (0, 0.00085, 0), (0, 0, 0.00022),
                          su=6, sv=4)


piece("Naseaux", lambda bm: _naseaux(bm, "bosse"), "Corps_Tete", "ObsTete", vif=0, pondere=False)
piece("Narines", lambda bm: _naseaux(bm, "trou"), "Corps_Tete", "Ame", vif=0, pondere=False)

# dents du HAUT (à l'extérieur de la mâchoire du bas) : y, longueur ; crocs plus longs
DENTS_HAUT = [(-0.2405, 0.0034), (-0.2352, 0.0020), (-0.2300, 0.0027), (-0.2245, 0.0018), (-0.2185, 0.0021),
              (-0.2125, 0.0016), (-0.2068, 0.0014)]
DENTS_BAS = [(-0.2378, 0.0028), (-0.2322, 0.0017), (-0.2268, 0.0021), (-0.2212, 0.0015), (-0.2155, 0.0018),
             (-0.2098, 0.0013)]


def dent(bm, x, y, z, L, sens, r=0.00075):
    """croc conique légèrement recourbé vers l'arrière ; sens = -1 (pointe en bas) ou +1 (pointe en haut)."""
    dt = couche(bm, "dt")
    pts = [(x, y, z - sens * 0.0004), (x, y + 0.04 * L, z + sens * 0.35 * L), (x, y + 0.14 * L, z + sens * 0.72 * L),
           (x, y + 0.26 * L, z + sens * L)]
    bm_tube(bm, pts, [r, r * 0.80, r * 0.45, 0.00003], seg=4, couche=dt, valeurs=[0.0, 0.35, 0.75, 1.0])


def _dents_haut(bm):
    for s in (1.0, -1.0):
        for y, L in DENTS_HAUT:
            dent(bm, s * (w_haut(y) - 0.0007), y, ZL, L, -1.0, r=0.0008 if L > 0.0025 else 0.0007)


piece("Dents_Haut", _dents_haut, "Corps_Tete", "Os", vif=0, pondere=False)


# fond de la gueule : bouche du canon (âme sombre) au centre de la gorge de lave
piece("Bouche_Canon", lambda bm: bm_cyl(bm, 0.0040, Y_GORGE - 0.0002, Y_GORGE + 0.0010, (0.0, ZB), seg=14),
      "Corps_Tete", "Ame", vif=40, pondere=False)


# Lave_Gorge : tapisse la voûte de la gueule + fond de la gueule + face avant du gosier
def _lave_gorge(bm):
    secs = []
    for y in (-0.2422, -0.2370, -0.2290, -0.2190, -0.2090, Y_GORGE):
        W, H, n, Pc = tete(min(y, -0.2000))
        Wi = W - 0.0014
        dehors = arche(Wi + 0.0001, Pc + 0.0001, 3.0, 6)
        dedans = arche(Wi - 0.00030, Pc - 0.00030, 3.0, 6)
        pts = dehors + list(reversed(dedans))
        secs.append([(x, y, z) for x, z in pts])
    bm_loft(bm, secs)
    # fond de la gueule (au-dessus de la lèvre)
    W, H, n, Pc = tete(-0.2000)
    Wi = W - 0.0014
    poly = arche(Wi + 0.0001, Pc + 0.0001, 3.0, 6) + [(-Wi - 0.0001, ZL - 0.0004), (Wi + 0.0001, ZL - 0.0004)]
    v0 = [bm.verts.new((x, Y_GORGE - 0.0001, z)) for x, z in poly]
    v1 = [bm.verts.new((x, Y_GORGE + 0.0006, z)) for x, z in poly]
    bm.faces.new(v0)
    bm.faces.new(list(reversed(v1)))
    for i in range(len(poly)):
        j = (i + 1) % len(poly)
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
    # face avant du gosier (sous la lèvre) : coque mince en arc autour de la charnière
    nx, nz = 5, 6
    zs = [0.0509 + (ZL - 0.0002 - 0.0509) * k / nz for k in range(nz + 1)]

    def demi(z):        # le gosier est en U : la lave suit sa forme
        return 0.0053 * min(1.0, max(0.0, (z - 0.0503) / (0.0545 - 0.0503)) ** 0.5)

    def p(x, z, r):
        return (x, CHARN.y - math.sqrt(r * r - (z - CHARN.z) ** 2), z)
    av = [[bm.verts.new(p(-demi(z) + 2 * demi(z) * i / nx, z, R_ARC_GORGE + 0.0003)) for i in range(nx + 1)] for z in zs]
    ar = [[bm.verts.new(p(-demi(z) + 2 * demi(z) * i / nx, z, R_ARC_GORGE - 0.0003)) for i in range(nx + 1)] for z in zs]
    for k in range(nz):
        for i in range(nx):
            bm.faces.new((av[k][i], av[k][i + 1], av[k + 1][i + 1], av[k + 1][i]))
            bm.faces.new((ar[k][i], ar[k + 1][i], ar[k + 1][i + 1], ar[k][i + 1]))
    for k in range(nz):
        for i in (0, nx):
            bm.faces.new((av[k][i], av[k + 1][i], ar[k + 1][i], ar[k][i]))
    for k in (0, nz):
        for i in range(nx):
            bm.faces.new((av[k][i], ar[k][i], ar[k][i + 1], av[k][i + 1]))


piece("Lave_Gorge", _lave_gorge, "Lave_Gorge", "Lave", vif=50, pondere=False)
rafraichir()


# MÂCHOIRE (Machoire) : corps en auge (langue), deux branches qui remontent vers la charnière, dents d'ivoire
MACH = [  # y, fond z
    (-0.2435, 0.0553), (-0.2420, 0.0541), (-0.2380, 0.0532), (-0.2330, 0.0526), (-0.2270, 0.0520),
    (-0.2200, 0.0514), (-0.2130, 0.0509), (-0.2060, 0.0504), (-0.2010, 0.0501)]


def section_machoire(y, zb):
    W = w_bas(y)
    d = ZJ - zb
    dt_ = min(0.0026, d * 0.45)          # auge profonde : sa paroi intérieure (veinée de lave) se voit gueule ouverte
    pts = [(-W, ZJ), (-W + 0.0010, ZJ), (-W + 0.0014, ZJ - dt_), (0.0, ZJ - dt_ - 0.0002), (W - 0.0014, ZJ - dt_),
           (W - 0.0010, ZJ), (W, ZJ), (W * 0.97, ZJ - 0.35 * d), (W * 0.82, ZJ - 0.72 * d), (W * 0.50, zb + 0.0004),
           (0.0, zb), (-W * 0.50, zb + 0.0004), (-W * 0.82, ZJ - 0.72 * d), (-W * 0.97, ZJ - 0.35 * d)]
    return pts


MATS_MACH = [0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]    # 1 = intérieur de la gueule (langue)


def _machoire(bm):
    secs = []
    for i, (y, zb) in enumerate(MACH):
        sec = []
        for x, z in section_machoire(y, zb):
            yy = y
            if i == len(MACH) - 1:
                yy = CHARN.y - math.sqrt(R_ARC_MACH ** 2 - (z - CHARN.z) ** 2)
            sec.append((x, yy, z))
        secs.append(sec)
    bm_loft(bm, secs, mats=MATS_MACH)


piece("Machoire", _machoire, "Machoire", ["ObsTete", "Bouche"], vif=50, pondere=False)

XI_BRANCHE, XO_BRANCHE = 0.0061, 0.0083


def _branches(bm):
    """branches montantes de la mâchoire (de chaque côté du gosier) + rotule autour de l'axe de la charnière."""
    for s in (1.0, -1.0):
        secs = []
        for y, zb in ((-0.2040, 0.0502), (-0.2000, 0.0503), (-0.1960, 0.0509), (-0.1915, 0.0522), (-0.1878, 0.0540)):
            wo = min(XO_BRANCHE, w_bas(y))        # même galbe que la mâchoire : pas de marche à la jonction
            d = ZJ - zb
            pts = [(XI_BRANCHE, ZJ), (wo, ZJ), (wo * 0.985, ZJ - 0.35 * d), (wo * 0.93, ZJ - 0.72 * d),
                   (max(XI_BRANCHE + 0.0004, wo * 0.80), zb + 0.0003), (XI_BRANCHE, zb)]
            if s < 0:
                pts = [(-x, z) for x, z in reversed(pts)]
            secs.append([(x, y, z) for x, z in pts])
        bm_loft(bm, secs)
        x0, x1 = sorted((s * XI_BRANCHE, s * XO_BRANCHE))
        bm_cyl(bm, 0.0027, x0, x1, (CHARN.y, CHARN.z), seg=14, axe="X")


piece("Branches", _branches, "Machoire", "ObsTete", vif=50, pondere=False)


def _dents_bas(bm):
    for s in (1.0, -1.0):
        for y, L in DENTS_BAS:
            dent(bm, s * (w_bas(y) - 0.0006), y, ZJ, L, 1.0, r=0.00065)


piece("Dents_Bas", _dents_bas, "Machoire", "Os", vif=0, pondere=False)
rafraichir()

# ------------------------------------------------------------------ 4) BARILLET « ŒUF DE DRAGON »
# coque d'obsidienne bombée, 6 cannelures remplies de lave (Barillet_Lave) entre les chambres, grandes écailles en
# relief sur les 6 côtes, bagues de bronze à l'avant et à l'arrière, faces en acier bleui, bords des chambres en bronze
NOYAU = [(CY1, 0.0001), (CY1, 0.0186), (CY1 - 0.0030, 0.0196), (0.0010, 0.0199), (-0.0050, 0.0202),
         (-0.0185, 0.0204), (-0.0320, 0.0202), (-0.0375, 0.0199), (CY0 + 0.0030, 0.0196), (CY0, 0.0186),
         (CY0, 0.0001)]
MATS_NOYAU = [1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0]          # 1 = faces avant / arrière en acier bleui


def r_noyau(y):
    pts = sorted((a, r) for a, r in NOYAU[2:-2])
    for a, b in zip(pts, pts[1:]):
        if a[0] <= y <= b[0]:
            return a[1] + (b[1] - a[1]) * (y - a[0]) / (b[0] - a[0])
    return 0.0196


def pos_ch(a, r=OFF_CH):
    return (math.sin(a) * r, ZC + math.cos(a) * r)


def chambres(bm):
    for i in range(6):
        bm_cyl(bm, R_CH, CY0 - 0.002, CY1 + 0.002, pos_ch(math.radians(60 * i)), seg=12)


def stade(bm, theta, r0, r1, y0, y1, l):
    """prisme radial en forme de stade (cannelure) d'axe Y, à l'angle theta autour de l'axe du barillet."""
    pts = []
    for k in range(5):
        a = math.pi / 2 + math.pi * k / 4
        pts.append((y0 + l + l * math.cos(a), l * math.sin(a)))
    for k in range(5):
        a = -math.pi / 2 + math.pi * k / 4
        pts.append((y1 - l + l * math.cos(a), l * math.sin(a)))

    def P(y, v, r):
        return Vector((r * math.sin(theta) + v * math.cos(theta), y, ZC + r * math.cos(theta) - v * math.sin(theta)))
    b0 = [bm.verts.new(P(y, v, r0)) for y, v in pts]
    b1 = [bm.verts.new(P(y, v, r1)) for y, v in pts]
    bm.faces.new(b0)
    bm.faces.new(list(reversed(b1)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((b0[i], b0[j], b1[j], b1[i]))


CAN_Y0, CAN_Y1, CAN_L = -0.0362, -0.0048, 0.0023
noyau = piece("Noyau", lambda bm: bm_revolution(bm, NOYAU, 30, (0.0, ZC), mats=MATS_NOYAU), "Barillet",
              ["Obs", "Acier"], vif=50, pondere=False)
couper(noyau, chambres, mat="Ame")
couper(noyau, lambda bm: [stade(bm, math.radians(30 + 60 * k), 0.0174, 0.026, CAN_Y0, CAN_Y1, CAN_L)
                          for k in range(6)])
BAGUE_AV = [(CY0 - 0.0001, 0.0184), (CY0 - 0.0001, 0.0199), (CY0 + 0.0006, 0.0206), (CY0 + 0.0030, 0.0206),
            (CY0 + 0.0034, 0.0201), (CY0 + 0.0034, 0.0184)]
BAGUE_AR = [(CY1 + 0.0001, 0.0189), (CY1 + 0.0001, 0.0200), (CY1 - 0.0006, 0.0206), (CY1 - 0.0054, 0.0206),
            (CY1 - 0.0060, 0.0200), (CY1 - 0.0060, 0.0189)]
piece("Bague_Av", lambda bm: bm_revolution(bm, BAGUE_AV, 32, (0.0, ZC)), "Barillet", "Bronze", vif=55, pondere=False)
piece("Bague_Ar", lambda bm: bm_revolution(bm, BAGUE_AR, 32, (0.0, ZC)), "Barillet", "Bronze", vif=55, pondere=False)


def _bords(bm):
    for i in range(6):
        c = pos_ch(math.radians(60 * i))
        bm_revolution(bm, [(CY0 - 0.0002, R_CH + 0.0001), (CY0 - 0.0002, R_CH + 0.0011), (CY0 + 0.0006, R_CH + 0.0013),
                           (CY0 + 0.0006, R_CH + 0.0001)], 10, c)


piece("Bords_Chambres", _bords, "Barillet", "Bronze", vif=55, pondere=False)

surf_bar = lambda u, v, h: Vector((math.sin(v) * (r_noyau(u) + h), u, ZC + math.cos(v) * (r_noyau(u) + h)))


def _ecailles_bar(bm):
    for k in range(6):
        th = math.radians(60 * k)
        for i, (y0, y1) in enumerate(((-0.0386, -0.0256), (-0.0266, -0.0136), (-0.0146, -0.0016))):
            dw = math.radians(20.5 if i != 1 else 19.0)
            tuile(bm, surf_bar, y0, y1, th - dw, th + dw, h1=0.0011, dome=0.0004, a=0.42, n_arc=4)


piece("Ecailles_Barillet", _ecailles_bar, "Barillet", "Tuile", recalc=False, vif=45, pondere=False)
piece("Barillet_Lave", lambda bm: [stade(bm, math.radians(30 + 60 * k), 0.0170, 0.0189, CAN_Y0 + 0.0003,
                                         CAN_Y1 - 0.0003, CAN_L - 0.0003) for k in range(6)],
      "Barillet_Lave", "Lave", vif=40, pondere=False)

etoile_ej = piece("Ejecteur", lambda bm: bm_cyl(bm, 0.0092, CY1 - 0.0005, CY1 + 0.0008, (0.0, ZC), seg=18), "Barillet",
                  "Acier", vif=50)
couper(etoile_ej, lambda bm: [bm_cyl(bm, 0.0054, CY1 - 0.002, CY1 + 0.002, pos_ch(math.radians(60 * i)), seg=10)
                              for i in range(6)])
piece("Moyeu", lambda bm: bm_cyl(bm, 0.0034, CY1, CY1 + 0.0015, (0.0, ZC), seg=10), "Barillet", "Acier", vif=50)
piece("Tige", lambda bm: bm_cyl(bm, R_TIGE, CY0 + 0.002, Y_TIGE1, (0.0, ZC), seg=10), "Barillet", "Acier", vif=50)
piece("Bouton", lambda bm: bm_revolution(bm, [(Y_TIGE1 + 0.0002, 0.0001), (Y_TIGE1 + 0.0002, 0.0021),
                                              (Y_TIGE1, R_TETE_TIGE), (-0.1022, R_TETE_TIGE), (-0.1036, 0.0022),
                                              (-0.1045, 0.0012), (-0.1045, 0.0001)], 10, (0.0, ZC)),
      "Barillet", "Bronze", vif=50)
rafraichir()

# ------------------------------------------------------------------ 5) CARTOUCHES (une pièce entière par chambre)
for _i in range(6):
    _a = -math.radians(60 * _i)                   # _1 = haut, puis sens horaire vu de derrière (vers -X)
    _c = pos_ch(_a)

    def _cart(bm, c=_c):
        bm_rev_axe(bm, [(0.0, 0.0), (0.0, 0.0050), (-0.0005, 0.0052), (-0.0016, 0.0052), (-0.0016, 0.00435),
                        (-(CY1 + 0.0013 - CY0 - 0.0122), 0.00435), (-(CY1 + 0.0013 - CY0 - 0.0122), 0.0)], 8,
                   (c[0], CY1 + 0.0013, c[1]), (0.0, 1.0, 0.0))

    def _amorce(bm, c=_c):
        bm_cyl(bm, 0.0019, CY1 + 0.0011, CY1 + 0.00148, c, seg=6)

    def _pointe(bm, c=_c):
        bm_rev_axe(bm, [(0.0, 0.0), (0.0, 0.0041), (0.0044, 0.0038), (0.0072, 0.0026), (0.0088, 0.0)], 8,
                   (c[0], CY0 + 0.0124, c[1]), (0.0, -1.0, 0.0))
    n_c = "Barillet_Cartouche_%d" % (_i + 1)
    piece("Douille", _cart, n_c, "Laiton", vif=50)
    piece("Amorce", _amorce, n_c, "Amorce", vif=50)
    piece("Pointe", _pointe, n_c, "Cuivre", vif=60)

# ------------------------------------------------------------------ 6) GRUE
X_GRUE = DEMI - 0.0002


def contour_grue():
    p = Vector((AXE_GRUE.x, AXE_GRUE.z))
    h = Vector((0.0, ZC))
    d = (h - p).normalized()
    nrm = Vector((-d.y, d.x))
    a_n = math.atan2(nrm.y, nrm.x) % (2 * math.pi)
    pts = []
    for k in range(7):
        a = math.radians(70) + (a_n - math.radians(70)) * k / 6
        pts.append(h + Vector((math.cos(a), math.sin(a))) * 0.0042)
    rp = X_GRUE - p.x
    for k in range(7):
        a = a_n + (2 * math.pi - a_n) * k / 6
        pts.append(p + Vector((math.cos(a), math.sin(a))) * rp)
    pts.append(Vector((X_GRUE, 0.0510)))
    return [(q.x, q.y) for q in pts]


bras_g = piece("Grue", lambda bm: bm_prisme(bm, contour_grue(), -0.0478, -0.0430, axe="Y"), "Grue", "Obs",
               biseau=0.0005, segs=1, angle=30)
couper(bras_g, lambda bm: bm_cyl(bm, R_TIGE + 0.0003, -0.050, -0.040, (0.0, ZC), seg=10))
piece("Charniere", lambda bm: bm_cyl(bm, X_GRUE - AXE_GRUE.x - 0.0003, -0.0482, -0.0426, (AXE_GRUE.x, AXE_GRUE.z),
                                     seg=12), "Grue", "Bronze", biseau=0.0003, segs=1, angle=40)

# ------------------------------------------------------------------ 7) CHIEN (abattu) et DÉTENTE en acier bleui
piece("Chien", lambda bm: bm_prisme(bm, spline(CHIEN, 2, ferme=True), -X_CHIEN, X_CHIEN), "Chien", "Acier",
      biseau=0.0008, segs=1, angle=30)
crete = piece("Chien_Crete", lambda bm: bm_prisme(bm, spline(CRETE, 2, ferme=True), -X_CRETE, X_CRETE), "Chien",
              "Acier", biseau=0.0006, segs=1, angle=30)


def _stries(bm):
    for k in range(4):
        p, tg = le_long(DESSUS_CRETE, 0.18 + 0.20 * k)
        n = Vector((-tg.y, tg.x))
        if n.y < 0:
            n = -n
        bm_boite_orient(bm, (0.0, p.x, p.y), (1, 0, 0), (0, tg.x, tg.y), (0, n.x, n.y), 0.0110, 0.0008, 0.0014)


couper(crete, _stries, apres=True)
DETENTE = [(-0.0118, 0.0135), (-0.0030, 0.0135), (-0.0030, 0.0065), (-0.0044, -0.0005), (-0.0066, -0.0075),
           (-0.0094, -0.0125), (-0.0128, -0.0156), (-0.0146, -0.0160), (-0.0150, -0.0146), (-0.0130, -0.0112),
           (-0.0114, -0.0060), (-0.0108, 0.0000), (-0.0110, 0.0070)]
piece("Detente", lambda bm: bm_prisme(bm, spline(DETENTE, 2, ferme=True), -0.0029, 0.0029), "Detente", "Acier",
      biseau=0.0010, segs=1, angle=30)
rafraichir()


# ------------------------------------------------------------------ 8) CROSSE : cuir de dragon, griffe, braise
def _crosse(bm):
    anneaux, av, ar = anneaux_crosse()
    rv = [[bm.verts.new(p) for p in ring] for ring in anneaux]
    N = N_CROSSE
    for r0, r1 in zip(rv, rv[1:]):
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rv[0])))
    pole = bm.verts.new(bas_crosse()[0])
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((rv[-1][i], rv[-1][j], pole))


piece("Crosse", _crosse, "Corps_Crosse", "Cuir", biseau=0.0, pondere=False, vif=55)

K_BAGUE = (12, 13)              # sous la main du jeu (Bras.fbx : la paume couvre jusqu'à l'anneau 11)


def _bague_crosse(bm):
    """bague de bronze (cheville de la griffe) autour du bas de la poignée."""
    ext, _, _ = anneaux_crosse(gonfle=0.0009)
    inte, _, _ = anneaux_crosse(gonfle=-0.0003)
    N = N_CROSSE
    k0, k1 = K_BAGUE
    o0 = [bm.verts.new(p) for p in ext[k0]]
    o1 = [bm.verts.new(p) for p in ext[k1]]
    i0 = [bm.verts.new(p) for p in inte[k0]]
    i1 = [bm.verts.new(p) for p in inte[k1]]
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((o0[i], o0[j], o1[j], o1[i]))
        bm.faces.new((i0[i], i1[i], i1[j], i0[j]))
        bm.faces.new((i0[i], i0[j], o0[j], o0[i]))
        bm.faces.new((o1[i], o1[j], i1[j], i1[i]))


piece("Bague_Crosse", _bague_crosse, "Corps_Crosse", "Bronze", vif=50, pondere=False)

R_BRAISE = 0.0072
_POLE, _NB = bas_crosse()
CENTRE_BRAISE = _POLE + _NB * (R_BRAISE - 0.0016)


def _braise(bm):
    vs = bm_ellipsoide(bm, CENTRE_BRAISE, (R_BRAISE, 0, 0), (0, R_BRAISE, 0), (0, 0, R_BRAISE), su=14, sv=9)
    for v in vs:                                       # pierre de braise un peu irrégulière
        d = v.co - CENTRE_BRAISE
        f = 1.0 + 0.06 * math.sin(d.x * 900.0 + 1.3) * math.cos(d.y * 700.0) + 0.04 * math.sin(d.z * 1100.0)
        v.co = CENTRE_BRAISE + d * f


piece("Lave_Braise", _braise, "Lave_Braise", "Lave", vif=0, pondere=False)


def _serres(bm):
    """4 serres de bronze qui descendent le long du bas de la poignée et se referment sur la braise."""
    anneaux, av, ar = anneaux_crosse()
    haut = -_NB                                        # vers le haut de la poignée
    for i in (3, 9, 15, 21):
        pts, rs = [], []
        for k, r in ((K_BAGUE[1], 0.0020), (14, 0.0023), (15, 0.0022)):
            ring = anneaux[k]
            c = sum(ring, Vector()) / len(ring)
            q = ring[i]
            pts.append(q + (q - c).normalized() * (r * 0.75))
            rs.append(r)
        d = pts[-1] - CENTRE_BRAISE
        d = (d - haut * d.dot(haut)).normalized()
        for beta, r in ((58, 0.0021), (86, 0.0019), (112, 0.0015), (131, 0.0009)):
            b = math.radians(beta)
            pts.append(CENTRE_BRAISE + (haut * math.cos(b) + d * math.sin(b)) * (R_BRAISE + r * 0.75))
            rs.append(r)
        b = math.radians(146)
        pts.append(CENTRE_BRAISE + (haut * math.cos(b) + d * math.sin(b)) * (R_BRAISE - 0.0003))
        rs.append(0.00005)
        lisse_ = reechantillonner(spline([tuple(p) for p in pts], 3), 12)
        rr = [interp(rs, t / 11) * (1.0 + 0.10 * math.cos(t * 2.8)) for t in range(12)]     # phalanges
        rr[-1] = 0.00005
        bm_tube(bm, lisse_, rr, seg=6)


piece("Serres", _serres, "Corps_Crosse", "Bronze", vif=0, pondere=False)
rafraichir()

# =================================================================== FIGER + REPÈRES
FINAUX, DETAIL = figer()
print("géométrie figée (%.1f s)" % (time.time() - T0))
B["marqueur"]("Prise", tuple(PRISE))
B["marqueur"]("Haut", (0.0, 0.028, 0.106))
B["marqueur"]("Bout", tuple(BOUT))
B["marqueur"]("Centre", (0.0, YC, ZC))
B["marqueur"]("Visee", (0.0, 0.0120, VISEE_Z))
B["marqueur"]("AxeChien", tuple(AXE_CHIEN))
B["marqueur"]("AxeDetente", tuple(AXE_DETENTE))
B["marqueur"]("AxeGrue", tuple(AXE_GRUE))
B["marqueur"]("AxeMachoire", tuple(CHARN))
_W, _H, _n, _ = tete(-0.2394)
NASEAUX = Vector((0.0, -0.2394, ZL + _H + 0.0010))
B["marqueur"]("Naseaux", tuple(NASEAUX))
objs = B["objets"]()


# =================================================================== CONTRÔLES
CARTOUCHES = tuple("Barillet_Cartouche_%d" % i for i in range(1, 7))
PREFIXES = ("Corps_", "Barillet", "Grue", "Chien", "Detente", "Machoire", "Lave_", "Yeux")
INTERDITS = tuple(B["INTERDITS"]) + ("Epines", "Ampoule", "Grelot", "Etoile")
UNIS = lambda b: b.startswith("Lave_") or b == "Barillet_Lave" or b == "Yeux"


def textures_wf(objs):
    """Pièces de l'atlas : tout sauf les repères et les pièces unies (Lave_*, Barillet_Lave, Yeux)."""
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and not UNIS(b)]


def autres(objs, sauf):
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and o not in sauf]


def arbre(liste, M=None):
    verts, polys = [], []
    for o in liste:
        mw = M if M is not None else o.matrix_world
        i0 = len(verts)
        verts += [mw @ v.co for v in o.data.vertices]
        polys += [tuple(i0 + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0)


def verifier_wf(objs, uv=False):
    """Contrôle du contrat Wyrmfire (réécrit : B["verifier"] ne connaît ni Machoire, ni Lave_, ni Yeux, ni le
    budget 12 000-18 000)."""
    err = []
    pieces = {b: o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")}
    oblig = ("Barillet", "Grue", "Chien", "Detente", "Machoire", "Lave_Gorge", "Lave_Braise", "Yeux") + CARTOUCHES
    for b in oblig:
        if b not in pieces:
            err.append("pièce obligatoire absente : " + b)
    if not any(b.startswith("Corps_") for b in pieces):
        err.append("aucune pièce Corps_")
    lave_x = [b for b in pieces if b.startswith("Lave_") and b not in ("Lave_Gorge", "Lave_Braise")]
    if len(lave_x) > 3:
        err.append("trop de pièces Lave_<x> (%d, 3 au plus)" % len(lave_x))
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
    for nom in tuple(B["REPERES_NOUVEAUX"]) + ("AxeMachoire", "Naseaux"):
        if "Marqueur_" + nom not in objs:
            err.append("repère absent : Marqueur_" + nom)
    if "Marqueur_AxeGrue" in objs:
        g = B["pos"](objs["Marqueur_AxeGrue"])
        c = B["pos"](objs["Marqueur_Centre"])
        if not (0.002 <= g.x - c.x <= 0.012 and 0.020 <= c.z - g.z <= 0.034):
            err.append("Marqueur_AxeGrue mal placé")
    t = B["compter"](objs, afficher=False)
    tot = sum(t.values())
    if not (BUDGET[0] <= tot <= BUDGET[1]):
        err.append("triangles : %d hors budget %d-%d" % (tot, BUDGET[0], BUDGET[1]))
    for b, n in t.items():
        if n > 9500:
            err.append("%s : %d triangles (> 9 500)" % (b, n))
    for b, o in pieces.items():
        if any(abs(s - 1.0) > 1e-4 for s in o.scale) or any(abs(r) > 1e-4 for r in o.rotation_euler) or o.location.length > 1e-4:
            err.append("%s : transformation non appliquée" % b)
        if not o.data.materials or any(s.material is None for s in o.material_slots):
            err.append("%s : slot de matériau vide" % b)
        if UNIS(b):
            if len(o.data.materials) != 1:
                err.append("%s : une pièce de lave / les yeux = UN matériau uni" % b)
        elif uv and not o.data.uv_layers:
            err.append("%s : pas d'UV" % b)
    # rien de la tête ni du cou ne dépasse la ligne de mire
    for b in ("Corps_Tete", "Machoire", "Corps_Canon", "Yeux", "Lave_Gorge", "Lave_Cou"):
        if b in pieces:
            zmax = max((pieces[b].matrix_world @ v.co).z for v in pieces[b].data.vertices)
            if zmax > VISEE_Z + 1e-6:
                err.append("%s dépasse la ligne de mire (z max %.4f > %.4f)" % (b, zmax, VISEE_Z))
    print("VERIFICATION : %d erreur(s), %d triangles" % (len(err), tot))
    for e in err:
        print("  - " + e)
    return err


def poser_machoire(objs, angle_deg):
    """Ouvre la gueule : rotation de la Machoire autour de Marqueur_AxeMachoire (axe +X, angle > 0 = la gueule
    s'ouvre vers le bas). Renvoie une fonction qui remet en place."""
    o = objs["Machoire"]
    sauve = o.matrix_world.copy()
    M = Matrix.Translation(CHARN) @ Matrix.Rotation(math.radians(angle_deg), 4, "X") @ Matrix.Translation(-CHARN)
    o.matrix_world = M @ o.matrix_world

    def remettre():
        o.matrix_world = sauve
    return remettre


def etude_machoire(objs, pas=0.5, max_deg=150.0):
    """Angle maxi de la gueule sans toucher (arme au repos, puis barillet ouvert pour la recharge) ; gueule fermée
    sans contact ; trajectoire de la balle (cylindre de 4 mm le long de -Y depuis Marqueur_Bout) libre."""
    o = objs["Machoire"]
    lignes = []
    mw = o.matrix_world.copy()
    resultat = (max_deg, "rien jusqu'à %d°" % max_deg)
    ferme = []
    for nom_pose, pose in (("repos", dict(chien=0.42)), ("barillet ouvert 80°", dict(chien=0.42, ouverture=math.radians(80)))):
        rem = B["poser"](objs, **pose)
        t_fixes = {b: arbre([x]) for b, x in objs.items() if x in autres(objs, [o])}
        t0 = arbre([o], mw)
        ferme += [b for b, t in t_fixes.items() if t0.overlap(t)]
        a = pas
        while a <= resultat[0] + 1e-6:
            M = Matrix.Translation(CHARN) @ Matrix.Rotation(math.radians(a), 4, "X") @ Matrix.Translation(-CHARN) @ mw
            ta = arbre([o], M)
            touche = [b for b, t in t_fixes.items() if ta.overlap(t)]
            if touche:
                resultat = (a - pas, ", ".join(sorted(touche)) + " (%s)" % nom_pose)
                break
            a += pas
        rem()
    lignes.append("   gueule fermée : %s" % ("aucun contact" if not ferme else "CONTACT avec " + ", ".join(sorted(set(ferme)))))
    lignes.append("   angle maxi sans collision : %+.1f° (au-delà, touche : %s)" % (resultat[0], resultat[1]))
    return resultat, lignes


def trajectoire_libre(objs, angle, r=0.0003, seulement=None):
    """Trajectoire de la balle (cylindre fin le long de -Y depuis Marqueur_Bout, sur 25 cm) : pièces touchées."""
    bm = bmesh.new()
    bm_cyl(bm, r, BOUT.y, BOUT.y - 0.25, (0.0, BOUT.z), seg=12)
    me = bpy.data.meshes.new("tmp_balle")
    bm.to_mesh(me)
    bm.free()
    t_balle = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons], epsilon=0.0)
    bpy.data.meshes.remove(me)
    rem = poser_machoire(objs, angle)
    touche = [b for b, x in objs.items() if x in autres(objs, []) and (seulement is None or b in seulement)
              and t_balle.overlap(arbre([x]))]
    rem()
    return touche


def collisions_jeu(objs):
    """Poses du jeu (chien, détente, barillet tourné, ouverture) contre les pièces fixes : paires qui se coupent."""
    lignes = []
    barils, grue, chiens, detentes = B["pieces_animees"](objs)
    poses = [("chien armé 24°", dict(chien=0.42), chiens), ("chien abattu", {}, chiens),
             ("détente tirée 26°", dict(detente=0.45), detentes)]
    for a in (0, 15, 30, 45, 60):
        poses.append(("barillet tourné %d°" % a, dict(chien=0.42, barillet=math.radians(a)), barils + grue))
    for a in range(10, 81, 10):
        poses.append(("ouverture %d°" % a, dict(chien=0.42, ouverture=math.radians(a)), barils + grue))
    for nom, kw, mobiles in poses:
        rem = B["poser"](objs, **kw)
        fixes = [o for o in autres(objs, mobiles)]
        n = len(arbre(fixes).overlap(arbre(mobiles)))
        qui = ""
        if n:
            paires = set()
            for m in mobiles:
                tm = arbre([m])
                for f in fixes:
                    if tm.overlap(arbre([f])):
                        paires.add("%s/%s" % (B["base"](m.name), B["base"](f.name)))
            qui = " (" + ", ".join(sorted(paires)) + ")"
        rem()
        lignes.append("   %-22s %s" % (nom, "OK" if n == 0 else "%d paires de triangles se coupent%s" % (n, qui)))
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
    """Garde (m) entre le bras du jeu et la griffe (serres + bague) et la braise : plus petite distance, et contact
    éventuel. La griffe est dans Corps_Crosse : on ne mesure que ses sommets sous la bague (z < bas de la bague)."""
    if arbre_bras is None:
        return None
    anneaux, av, ar = anneaux_crosse()
    z_bague = max(p.z for p in anneaux[K_BAGUE[0]])
    out = {}
    for b in ("Corps_Crosse", "Lave_Braise"):
        o = objs[b]
        mw = o.matrix_world
        m = 1.0
        for v in o.data.vertices:
            p = mw @ v.co
            if b == "Corps_Crosse" and p.z > z_bague + 0.0005:
                continue
            h = arbre_bras.find_nearest(p)
            if h[0] is not None:
                m = min(m, h[3])
        out[b] = m
    return out, z_bague


def profil_bras(arbre_bras):
    """Diagnostic : pour chaque anneau de la crosse, distance mini (mm) au bras du jeu (négatif = dans la main)."""
    anneaux, _, _ = anneaux_crosse(gonfle=0.0015)
    out = []
    for k, ring in enumerate(anneaux):
        m = 1.0
        for p in ring:
            loc, nrm, _, d = arbre_bras.find_nearest(p)
            if loc is None:
                continue
            if (p - loc).dot(nrm) < 0:
                d = -d
            m = min(m, d)
        out.append("k%02d z=%.1f : %.1f" % (k, sum((p.z for p in ring)) / len(ring) * 1000, m * 1000))
    return out


def vue_ads(objs):
    """Visée : élévations vues de la caméra de visée. Le fond du cran de mire (z 90,5 mm, y ≈ 15 mm) cache tout ce qui
    est plus bas ; on rapporte la hauteur de guidon visible dans le cran et la pièce de la tête la plus haute hors
    guidon."""
    fond = (Z_CRAN - CAM_ADS.z) / (CAM_ADS.y - 0.0150)
    o = objs["Corps_Tete"]
    mw = o.matrix_world
    e_guidon, e_autre, z_guidon = -1.0, -1.0, 0.0
    for v in o.data.vertices:
        p = mw @ v.co
        e = (p.z - CAM_ADS.z) / (CAM_ADS.y - p.y)
        if abs(p.x) < 0.0030 and -0.2030 < p.y < -0.1900 and p.z > 0.0840:
            if e > e_guidon:
                e_guidon, z_guidon = e, p.z
        else:
            e_autre = max(e_autre, e)
    vis_mm = (e_guidon - fond) * (CAM_ADS.y + 0.1918) * 1000.0
    return fond, e_guidon, e_autre, z_guidon, vis_mm


def controles(objs, uv=False):
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        print("=== Sheriff « Wyrmfire » : triangles par pièce ===")
        B["compter"](objs)
        print("\n=== Détail par sous-pièce ===")
        for (g, n), t in sorted(DETAIL.items(), key=lambda kv: (kv[0][0], -kv[1])):
            print("   %-22s %-18s %6d" % (g, n, t))
        print("\n=== verifier_wf(objs, uv=%s) (contrat Wyrmfire ; budget %d-%d) ===" % (uv, BUDGET[0], BUDGET[1]))
        err = verifier_wf(objs, uv=uv)
    texte = tampon.getvalue()
    texte = re.sub(r"\(budget \d+-\d+\)", "(budget %d-%d)" % BUDGET, texte)
    print(texte)
    return err, texte


ERR, RAPPORT = controles(objs)
ANGLE_OUVERT = float(os.environ.get("WF_OUVERT", "45"))
ETUDE = []
ANGLE_MAX = None
if not EN_DIRECT:
    t0 = time.time()
    (ANGLE_MAX, QUOI), L_MACH = etude_machoire(objs)
    ANGLE_OUVERT = min(ANGLE_OUVERT, ANGLE_MAX - 4.0)
    traj = trajectoire_libre(objs, ANGLE_OUVERT)
    balayage = sorted(set(b for a in range(0, int(ANGLE_MAX) + 1, 2)
                          for b in trajectoire_libre(objs, float(a), seulement=("Machoire",))))
    ETUDE += ["", "=== Mâchoire (Machoire autour de Marqueur_AxeMachoire %s, angle > 0 = la gueule s'ouvre) ===" %
              str(tuple(round(c, 4) for c in CHARN))] + L_MACH
    ETUDE.append("   angle « ouvert » proposé : %+.1f°" % ANGLE_OUVERT)
    ETUDE.append("   trajectoire de la balle (le long de -Y depuis Marqueur_Bout, 25 cm), gueule ouverte à %+.0f° : %s" % (
        ANGLE_OUVERT, "libre" if not traj else "TOUCHE " + ", ".join(traj)))
    ETUDE.append("   la mâchoire entre-t-elle dans la trajectoire entre 0° et %+.0f° (pas de 2°) : %s" % (
        ANGLE_MAX, "jamais" if not balayage else "OUI"))
    ETUDE += ["", "=== Collisions des pièces animées (arbres BVH, poses du jeu) ==="] + collisions_jeu(objs)
    ARBRE_BRAS = bras_jeu(objs)
    g = garde_bras(objs, ARBRE_BRAS)
    ETUDE += ["", "=== Bras du jeu (Bras.fbx posé comme dans rendu_jeu) ==="]
    if g:
        gb, zb_ = g
        ETUDE.append("   garde griffe (serres + bague, sous z = %.1f mm) <-> bras : %.1f mm" % (zb_ * 1000, gb["Corps_Crosse"] * 1000))
        ETUDE.append("   garde braise (Lave_Braise) <-> bras : %.1f mm" % (gb["Lave_Braise"] * 1000))
        if os.environ.get("WF_DIAG"):
            print("\n".join(profil_bras(ARBRE_BRAS)))
    else:
        ETUDE.append("   non vérifié (Bras.fbx absent)")
    fond, eg, ea, zg, vis = vue_ads(objs)
    ETUDE += ["", "=== Visée ADS (caméra du jeu à %.1f mm derrière la prise, z = %.1f mm) ===" % (
        (CAM_ADS.y - PRISE.y) * 1000, CAM_ADS.z * 1000)]
    ETUDE.append("   guidon (corne frontale) : sommet z = %.1f mm, %.1f mm visibles au-dessus du fond du cran" % (zg * 1000, vis))
    ETUDE.append("   reste de la tête (cornes, arcades...) : élévation maxi %.4f rad < fond du cran %.4f rad : %s" % (
        ea, fond, "caché derrière la hausse" if ea < fond else "VISIBLE dans le cran"))
    RAPPORT += "\n".join(ETUDE) + "\n"
    print("\n".join(ETUDE))
    print("études : %.1f s" % (time.time() - t0))
else:
    ANGLE_MAX = 0.0


# =================================================================== UV, BAKE, RENDUS, EXPORT
def facteur_ilot(o, mats):
    if o.name.startswith("Barillet_Cartouche_"):
        return 0.50
    if mats and all(m in ("WF_Ame", "WF_Amorce") for m in mats):
        return 0.25
    if mats and all(m in ("WF_Os",) for m in mats):
        return 0.6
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
            if k >= 0.999:
                continue
            lps = [l for f in faces for l in f.loops]
            c = sum((l[uv].uv for l in lps), Vector((0.0, 0.0))) / len(lps)
            for l in lps:
                l[uv].uv = c + (l[uv].uv - c) * k
            total += 1
        bm.to_mesh(me)
        bm.free()
    print("atlas : %d îlots réduits (âmes, cartouches, ivoire)" % total)


def uv_atlas_wf(objs, angle=66, marge=0.0022):
    tex = textures_wf(objs)
    vl = bpy.context.view_layer
    vl.update()
    for o in vl.objects:
        if o is not None:
            o.select_set(False)
    for o in tex:
        o.select_set(True)
    vl.objects.active = tex[0]
    with bpy.context.temp_override(active_object=tex[0], object=tex[0], selected_objects=tex, selected_editable_objects=tex):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.002, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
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


def neutraliser_uv(objs):
    """Faces d'aire nulle et UV qui se chevauchent : UV ramenés sur une voisine saine (repris du Service)."""
    tris, voisins = [], {}
    for o in textures_wf(objs):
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


def mat_cuit_wf():
    """Les 5 cartes cuites = ce que Roblox affichera (SurfaceAppearance) ; émission = masque x teinte x force."""
    m, n, l, b = B["nouveau_mat"]("WF_Cuit")

    def tex(suffixe, nc, y):
        f = os.path.join(D, ID + "_" + suffixe + ".png")
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(f, check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        t.location = (-500, y)
        return t
    l.new(tex("Couleur", False, 300).outputs[0], b.inputs["Base Color"])
    l.new(tex("Metal", True, 0).outputs[0], b.inputs["Metallic"])
    l.new(tex("Rugosite", True, -300).outputs[0], b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True, -600).outputs[0], nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    e = tex("Emissif", True, -900)
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = FORCE_EMISSIF * 2.0      # Cycles : un peu plus que la force Roblox proposée
    l.new(e.outputs[0], mul.inputs[0])
    l.new(mul.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = B["srgb"](TEINTE_EMISSIF)
    return m


def appliquer_cuit_wf(objs):
    m = mat_cuit_wf()
    for o in textures_wf(objs):
        o.data.materials.clear()
        o.data.materials.append(m)
        for poly in o.data.polygons:              # un seul slot : plus d'index qui pointe dans le vide
            poly.material_index = 0


def allumer(chaleur=0.4, rage=0.0):
    """Pièces de lave et yeux allumés comme en jeu (Neon) : chaleur 0 = rouge sombre, 1 = jaune-blanc."""
    def mel(a, b, t):
        return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    if chaleur <= 0.5:
        c = mel((200, 46, 12), LAVE_CHAUDE, chaleur / 0.5)
    else:
        c = mel(LAVE_CHAUDE, LAVE_BLANCHE, (chaleur - 0.5) / 0.5)
    m = MAT["Lave"]
    b = B["bsdf"](m)
    b.inputs["Emission Color"].default_value = B["srgb"](c)
    b.inputs["Emission Strength"].default_value = 3.0 + 3.0 * chaleur
    my = MAT["Yeux"]
    by = B["bsdf"](my)
    cy = mel(YEUX, (255, 236, 170), rage)
    by.inputs["Emission Color"].default_value = B["srgb"](cy)
    by.inputs["Emission Strength"].default_value = 4.0 + 3.0 * rage


def nettoyer_attributs(objs):
    for o in objs.values():
        if o.type != "MESH":
            continue
        for nom in ("es", "dt"):
            a = o.data.attributes.get(nom)
            if a is not None:
                o.data.attributes.remove(a)


def renommer(src, dst):
    if os.path.exists(dst):
        os.remove(dst)
    os.replace(src, dst)


CENTRE_TETE = (0.0, -0.2180, 0.0640)


def rendu_vitrine_wf(objs, dossier, prefixe, plans, echantillons=96, chien=0.42, gueule=0.0):
    """Studio de la skill blender-armes ; « detail » cadre la TÊTE ; plan « gueule » = 3/4 avant, gueule ouverte."""
    G = {"__name__": "studio"}
    exec(compile(open(B["STUDIO"], encoding="utf-8").read(), B["STUDIO"], "exec"), G)
    G["PLANS"]["gueule"] = dict(dir=(1.0, -1.25, 0.30), lens=135, cadre=0.40)
    G["PLANS"]["detail"] = dict(dir=(1.0, -0.55, 0.42), lens=135, cadre=0.42)
    remettre = B["poser"](objs, chien=chien)
    rem_g = poser_machoire(objs, gueule) if gueule else None
    arme = [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]
    centre, dim = G["studio"](cibles=[o.name for o in arme], ambiance="studio")
    G["PLANS"]["gueule"]["vise"] = tuple((Vector(CENTRE_TETE) - centre) / dim.length)
    for p in plans:
        G["rendre"](dossier, plans=[p], echantillons=echantillons, prefixe=prefixe,
                    vise_detail=CENTRE_TETE if p in ("detail", "gueule") else None)
    G["demonter"]()
    if rem_g:
        rem_g()
    remettre()


def rendu_jeu_gueule(objs, fichier, echantillons=64):
    rem = poser_machoire(objs, ANGLE_OUVERT)
    allumer(1.0, 1.0)
    B["rendu_jeu"](objs, fichier, echantillons=echantillons)
    allumer(0.4, 0.0)
    rem()


def fiche(objs):
    lave = [{"nom": b, "couleur": list(LAVE)} for b in sorted(objs) if UNIS(b) and b != "Yeux"]
    return {"id": ID, "nom": "Wyrmfire", "modele": "SheriffMesh_Wyrmfire",
            "corps": list(OBS_B), "crosse": list(CUIR_B), "detail": list(BRONZE), "accent": list(LAVE_CHAUDE),
            "machoire": {"axe": [round(c, 5) for c in CHARN], "angle_ouvert_deg": round(ANGLE_OUVERT, 1),
                         "angle_max_deg": round(ANGLE_MAX, 1)},
            "naseaux": [round(c, 5) for c in NASEAUX],
            "lave": lave,
            "yeux": {"nom": "Yeux", "couleur": list(YEUX)},
            "emissif": {"teinte": list(TEINTE_EMISSIF), "force": FORCE_EMISSIF},
            "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png", "rugosite": ID + "_Rugosite.png",
                         "normale": ID + "_Normale.png", "emissif": ID + "_Emissif.png"}}


if EN_DIRECT:
    allumer(0.4, 0.0)
    B["montrer"](Vector((0.0, -0.07, 0.0)), 0.55)
    rafraichir()
elif ETAPES == "geo":
    pass
elif ETAPES == "apercu":
    d = APERCU_DIR
    ech = int(os.environ.get("WF_ECH", "24"))
    plans = os.environ.get("WF_PLANS", "jeu,gueule,ads,hero,profil,detail,vgueule").split(",")
    allumer(0.4, 0.0)
    if "jeu" in plans:
        B["rendu_jeu"](objs, os.path.join(d, "vue_jeu.png"), echantillons=ech)
    if "gueule" in plans:
        rendu_jeu_gueule(objs, os.path.join(d, "vue_jeu_gueule.png"), echantillons=ech)
    if "ads" in plans:
        B["rendu_jeu"](objs, os.path.join(d, "vue_ads.png"), mode="ads", echantillons=ech)
    vit = [p for p in ("hero", "profil", "detail") if p in plans]
    if vit:
        rendu_vitrine_wf(objs, d, "vitrine", vit, echantillons=ech)
    if "vgueule" in plans:
        allumer(1.0, 1.0)
        rendu_vitrine_wf(objs, d, "vitrine", ["gueule"], echantillons=ech, gueule=ANGLE_OUVERT)
        allumer(0.4, 0.0)
    if "meca" in plans:
        B["rendu_planche_mecanique"](objs, d, echantillons=10)
    print("APERCU : %s (%.1f s)" % (d, time.time() - T0))
else:
    assert not ERR, "le modèle ne respecte pas le contrat (voir VERIFICATION)"
    uv_atlas_wf(objs)
    neutraliser_uv(objs)
    ERR, RAPPORT_UV = controles(objs, uv=True)
    assert not ERR
    CS["cuire"](objs, D, ID, res=2048, emissif=True, cibles=textures_wf(objs))
    appliquer_cuit_wf(objs)
    allumer(0.4, 0.0)
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu.png"))
    rendu_jeu_gueule(objs, os.path.join(REN, "vue_jeu_gueule.png"))
    B["rendu_jeu"](objs, os.path.join(REN, "vue_ads.png"), mode="ads")
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu_sombre.png"), ciel=(0.16, 0.18, 0.24), soleil=1.6)
    B["rendu_planche_mecanique"](objs, REN)
    rendu_vitrine_wf(objs, REN, "vitrine", ["hero", "profil", "detail"])
    allumer(1.0, 1.0)
    rendu_vitrine_wf(objs, REN, "vitrine", ["gueule"], gueule=ANGLE_OUVERT)
    allumer(0.4, 0.0)
    nettoyer_attributs(objs)
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write("SIX SHOTS — Sheriff « Wyrmfire » : triangles, vérification du contrat, mâchoire, collisions, bras\n\n")
        f.write(RAPPORT_UV)
        f.write("\n".join(ETUDE) + "\n")
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche(objs), f, ensure_ascii=False, indent=2)
    print("WYRMFIRE : livrables écrits dans %s (%.0f s)" % (D, time.time() - T0))
