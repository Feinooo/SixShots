# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « HOLLYQUILL » (bundle exclusif Noël 2026) : le skin le plus rare du jeu.
Contrats : docs/hollyquill/CONTRAT_SHERIFF.md + docs/hollyquill/DIRECTION_ARTISTIQUE.md
           (+ docs/skins_basiques/CONTRAT_MODELE.md pour les repères et la mécanique).

Intention : un HÉRISSON DE NOËL. Un vrai revolver 6 coups, précieux comme une décoration de sapin :
  - carcasse en laque rouge de Noël à paillettes, double filet doré ciselé sur les flancs ;
  - DOS de HÉRISSON : 3 rangées de gros piquants « cartoon » (brun châtaigne, pointe givrée franche) sur le dos de
    la carcasse, au-dessus de la main, couchés vers l'arrière, qui se hérissent en vague (Epines_1..6 = 3 rangées
    en deux moitiés, chacune autour de son axe parallèle à X) ;
  - barillet en POMME DE PIN dorée (écailles en tuiles), canon rouge qui se couvre de givre en fougère vers la
    bouche, coiffé d'une capsule de boule de Noël couronnée et d'une ÉTOILE dorée à facettes en guidon ;
  - guirlande lumineuse (fil vert torsadé, douilles dorées) le long du canon : 6 ampoules = les 6 balles ;
  - houx (feuilles dentelées + baies) sous le canon et en médaillon sur la crosse, loquet en feuille de houx dorée ;
  - crosse en émail vert sapin, dos rouge, culot doré couronné avec un anneau (le crochet de la boule de Noël).

Lancer :
  en direct (Blender du user, MCP ; prendre le verrou commun blender/.verrou_blender d'abord) :
      p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\hollyquill\\sheriff\\build_hollyquill.py"
      exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
      -> scène « Hollyquill_Sheriff » (aperçu, rien n'est sauvegardé)
  headless (UV, bake 2048, rendus, export) :
      "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
      HQ_ETAPES=geo     : géométrie + contrôles seulement (rapport imprimé)
      HQ_ETAPES=apercu  : + rendus rapides sans bake dans HQ_APERCU_DIR (défaut <dossier>/apercu)
      HQ_ETAPES=tout    : tout (défaut)

Convention : mètres, X = flanc GAUCHE vu en jeu (le barillet sort de ce côté), -Y = avant, Z = haut.
"""
import re
import os
import io
import json
import math
import time
import random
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

ID = "Hollyquill"
D = r"C:\Users\User\Documents\SixShots\blender\hollyquill\sheriff"
REN = os.path.join(D, "rendus")
SRC = os.path.join(D, "sources")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("HQ_ETAPES", "tout")
APERCU_DIR = os.environ.get("HQ_APERCU_DIR", "") or os.path.join(D, "apercu")
NOM_SCENE = "Hollyquill_Sheriff"
BUDGET = (12000, 20000)
T0 = time.time()


def preparer():
    """Scène « Hollyquill_Sheriff » (en direct) ou scène vidée (headless) + collection du même nom vidée.
    Ne touche à rien d'autre (remplace B["preparer"], qui nommerait la scène « Skin_<id> »)."""
    if EN_DIRECT:
        sc = bpy.data.scenes.get(NOM_SCENE) or bpy.data.scenes.new(NOM_SCENE)
        try:
            bpy.context.window.scene = sc
        except Exception:
            pass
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
ZB = 0.060                          # axe du canon = chambre du haut
OFF_CH = 0.0135                     # rayon du cercle des chambres
ZC = ZB - OFF_CH                    # 0.0465 : axe du barillet
CY0, CY1 = -0.0425, 0.0055          # face avant / face arrière du barillet (48 mm)
YC = (CY0 + CY1) / 2.0
R_CH = 0.0047                       # chambres
DEMI = 0.0135                       # demi-épaisseur de la carcasse
Z_PONT = 0.0850
VISEE_Z = 0.0942                    # Marqueur_Visee (caméra de visée)
Z_CRAN = 0.0905                     # fond du cran de mire (on voit 7 mm de la branche haute de l'étoile en visée)
Z_ETOILE = 0.0950                   # pointe haute de l'étoile = sommet du guidon (0,8 mm au-dessus de la visée)
X_CRAN = 0.0040                     # demi-largeur du cran (8 mm)
Y_AR_CANON, Y_BOUCHE = -0.0500, -0.2375
Y_FIN_TUBE = -0.2362                # le tube s'arrête sous la capsule de bouche
R_ARRIERE, R_BOUCHE = 0.0092, 0.0083
R_TIGE, R_TETE = 0.0022, 0.0029
Y_TETE0, Y_TETE1 = -0.1010, -0.1085
PRISE = Vector((0.0, 0.028, -0.014))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DETENTE = Vector((0.0, -0.0075, 0.0115))
AXE_GRUE = Vector((0.0100, -0.0480, 0.0135))
CAM_ADS = Vector((0.0, 0.3367, VISEE_Z))  # caméra de visée du jeu (2,7 studs derrière la prise, à la hauteur de visée)
# en ADS, rien des crêtes ne monte au-dessus de z = 87 mm vu depuis la hausse (3,5 mm sous le fond du cran) : la
# silhouette de la hausse et du cran reste nette, même avec les éventails de côté hérissés
ELEV_MAX_ADS = (0.0870 - VISEE_Z) / (CAM_ADS.y - 0.010)


def r_canon(y):
    t = (y - Y_BOUCHE) / (Y_AR_CANON - Y_BOUCHE)
    return R_BOUCHE + (R_ARRIERE - R_BOUCHE) * t


# =================================================================== OUTILS GÉOMÉTRIE (repris de Service)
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


def bm_revolution(bm, profil, seg, centre, axe="Y"):
    """Profil FERMÉ [(a, r)] tourné autour de l'axe (Y ou X) passant par centre (2 coords)."""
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
            bm.faces.new((A[i], A[j], Bb[j], Bb[i]))


def bm_rev_axe(bm, profil, seg, origine, axe, rot0=0.0):
    """Profil OUVERT [(a, r)] (a le long de axe depuis origine) tourné autour d'un axe quelconque. Les extrémités
    à r = 0 deviennent des pôles, sinon elles sont fermées par un n-gone."""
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


def bm_loft(bm, sections):
    rings = [[bm.verts.new(p) for p in sec] for sec in sections]
    n = len(rings[0])
    for A, Bb in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((A[k], A[(k + 1) % n], Bb[(k + 1) % n], Bb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def bm_sphere(bm, r, centre, su=10, sv=7):
    res = bmesh.ops.create_uvsphere(bm, u_segments=su, v_segments=sv, radius=r)
    for v in res["verts"]:
        v.co = v.co + Vector(centre)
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


# =================================================================== TEXTURES CALCULÉES (numpy) -> sources/
GIVRE_PNG = os.path.join(SRC, "givre.png")
FILI_PNG = os.path.join(SRC, "filigrane.png")
GIVRE_TUILE = 0.046                         # une tuile de givre couvre 46 mm
FILI_BORNES = (-0.0760, 0.0800, -0.1250, 0.1060)   # Y0, Y1, Z0, Z1 de l'image des filets dorés
FILI_PPM = 10000.0                           # 10 pixels par mm


def sauver_gris(fichier, a):
    """a : tableau float (H, W) 0..1, ligne 0 = BAS de l'image (convention des pixels Blender)."""
    import numpy as np
    H, W = a.shape
    img = bpy.data.images.new("HQ_tmp_png", W, H, alpha=False)
    px = np.ones((H, W, 4), np.float32)
    px[..., 0] = px[..., 1] = px[..., 2] = np.clip(a, 0.0, 1.0)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = fichier
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def gen_givre(fichier, N=1024, graine=23):
    """Givre en FOUGÈRES DE GLACE (dendrites fines, ramifiées à 60°), tuile qui se raccorde sur ses bords."""
    import numpy as np
    rng = random.Random(graine)
    P = 64
    T = N + 2 * P
    img = np.zeros((T, T), np.float32)

    def trait(a, b, w, inten):
        ax, ay = a
        bx, by = b
        sx = math.floor(min(ax, bx) / N) * N
        sy = math.floor(min(ay, by) / N) * N
        ax, bx, ay, by = ax - sx, bx - sx, ay - sy, by - sy
        x0 = int(max(0, math.floor(min(ax, bx) - w - 2) + P))
        x1 = int(min(T, math.ceil(max(ax, bx) + w + 2) + P + 1))
        y0 = int(max(0, math.floor(min(ay, by) - w - 2) + P))
        y1 = int(min(T, math.ceil(max(ay, by) + w + 2) + P + 1))
        if x1 <= x0 or y1 <= y0:
            return
        xs = np.arange(x0, x1, dtype=np.float32) - P + 0.5
        ys = np.arange(y0, y1, dtype=np.float32) - P + 0.5
        X, Y = np.meshgrid(xs, ys)
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy + 1e-9
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0.0, 1.0)
        d = np.hypot(X - ax - t * dx, Y - ay - t * dy)
        v = np.clip(w - d + 0.5, 0.0, 1.0) * inten
        bloc = img[y0:y1, x0:x1]
        np.maximum(bloc, v, out=bloc)

    def branche(p, ang, L, w, inten, prof):
        pas = 4.0
        n = max(2, int(L / pas))
        courbe = rng.gauss(0.0, 0.006)
        cote = rng.choice((-1, 1))
        ecart = (3, 2, 2)[2 - prof] if prof >= 0 else 99
        for i in range(n):
            s = i / n
            q = (p[0] + pas * math.cos(ang), p[1] + pas * math.sin(ang))
            trait(p, q, max(0.45, w * (1.0 - 0.55 * s)), inten)
            if prof > 0 and i >= 2 and s < 0.9 and i % ecart == 0:
                lb = L * (0.36 if prof == 2 else 0.42) * (1.0 - s) ** 0.8 * rng.uniform(0.6, 1.1)
                if lb > 6.0:
                    a2 = ang + cote * math.radians(rng.uniform(55, 62))
                    branche(q, a2, lb, w * 0.55, inten * 0.82, prof - 1)
                cote = -cote
            ang += courbe + rng.gauss(0.0, 0.02)
            p = q

    for _ in range(22):
        p = (rng.uniform(0, N), rng.uniform(0, N))
        branche(p, rng.uniform(0, 2 * math.pi), rng.uniform(200, 420), 1.9, 1.0, 2)
    for _ in range(3200):                                            # givre « sucré » : petits grains
        p = (rng.uniform(0, N), rng.uniform(0, N))
        trait(p, (p[0] + 0.01, p[1]), rng.uniform(0.5, 1.1), rng.uniform(0.2, 0.5))
    idx = (np.arange(T) - P) % N
    tmp = np.zeros((N, T), np.float32)
    np.maximum.at(tmp, idx, img)
    fin = np.zeros((N, N), np.float32)
    np.maximum.at(fin.T, idx, tmp.T)
    k = (np.roll(fin, 1, 0) + np.roll(fin, -1, 0) + np.roll(fin, 1, 1) + np.roll(fin, -1, 1)) * 0.125 + fin * 0.5
    sauver_gris(fichier, k)


def _dist_segments(Y, Z, poly, ferme=True):
    import numpy as np
    d = np.full(Y.shape, 1e9, np.float32)
    n = len(poly)
    for i in range(n if ferme else n - 1):
        a, b = poly[i], poly[(i + 1) % n]
        dy, dz = b[0] - a[0], b[1] - a[1]
        L2 = dy * dy + dz * dz + 1e-14
        t = np.clip(((Y - a[0]) * dy + (Z - a[1]) * dz) / L2, 0.0, 1.0)
        np.minimum(d, np.hypot(Y - a[0] - t * dy, Z - a[1] - t * dz), out=d)
    return d


def _dedans(Y, Z, poly):
    import numpy as np
    ins = np.zeros(Y.shape, bool)
    n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]
        if abs(b[1] - a[1]) < 1e-12:
            continue
        cond = (a[1] > Z) != (b[1] > Z)
        yi = a[0] + (Z - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
        ins ^= cond & (Y < yi)
    return ins


def gen_filigrane(fichier, contour, trous, vert):
    """Double filet doré ciselé qui suit le bord des flancs de la carcasse (distance au contour, trous exclus), et
    celui de l'émail vert de la crosse. Image en coordonnées (Y, Z) des flancs."""
    import numpy as np
    Y0, Y1, Z0, Z1 = FILI_BORNES
    W = int(round((Y1 - Y0) * FILI_PPM))
    H = int(round((Z1 - Z0) * FILI_PPM))
    ys = Y0 + (np.arange(W, dtype=np.float32) + 0.5) / FILI_PPM
    zs = Z0 + (np.arange(H, dtype=np.float32) + 0.5) / FILI_PPM
    Y, Z = np.meshgrid(ys, zs)
    px = 1.0 / FILI_PPM

    def ligne(d, d0, w):
        return np.clip((w / 2.0 - np.abs(d - d0)) / px + 0.5, 0.0, 1.0)
    d = _dist_segments(Y, Z, contour)
    ins = _dedans(Y, Z, contour)
    for t in trous:
        d = np.minimum(d, _dist_segments(Y, Z, t))
        ins &= ~_dedans(Y, Z, t)
    m = np.maximum(ligne(d, 0.0029, 0.00058), ligne(d, 0.0039, 0.00030)) * ins
    d2 = _dist_segments(Y, Z, vert)
    ins2 = _dedans(Y, Z, vert)
    m2 = np.maximum(ligne(d2, 0.0027, 0.00055), ligne(d2, 0.0036, 0.00028)) * ins2
    sauver_gris(fichier, np.maximum(m, m2))


# =================================================================== MATÉRIAUX (un seul Principled BSDF chacun)
class Graphe:
    def __init__(self, nom):
        self.m, self.n, self.l, self.b = B["nouveau_mat"](nom)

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

    def normale(self):
        sp = self.nd("ShaderNodeSeparateXYZ")
        self.l.new(self.nd("ShaderNodeNewGeometry").outputs["Normal"], sp.inputs[0])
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

    def cellules(self, vec, echelle):
        """valeur aléatoire 0..1 par cellule de Voronoi (paillettes)."""
        vo = self.nd("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = echelle
        self.l.new(vec, vo.inputs["Vector"])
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

    def image(self, fichier, vec, boite=False):
        t = self.nd("ShaderNodeTexImage")
        t.image = bpy.data.images.load(fichier, check_existing=True)
        t.image.colorspace_settings.name = "Non-Color"
        if boite:
            t.projection = "BOX"
            t.projection_blend = 0.25
        else:
            t.extension = "CLIP"
        self.l.new(vec, t.inputs["Vector"])
        return t.outputs["Color"]

    def bosse(self, hauteur, force, distance):
        bp = self.nd("ShaderNodeBump")
        bp.inputs["Strength"].default_value = force
        bp.inputs["Distance"].default_value = distance
        self.l.new(hauteur, bp.inputs["Height"])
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


def givre_masque(g, force=1.0):
    """Fougères de glace (tuile calculée, projection boîte en coordonnées Object)."""
    v = g.coords((1.0 / GIVRE_TUILE,) * 3)
    c = g.image(GIVRE_PNG, v, boite=True)
    sp = g.nd("ShaderNodeSeparateColor")
    g.l.new(c, sp.inputs[0])
    return g.op("MULTIPLY", sp.outputs[0], force)


ROUGE_A, ROUGE_B = (168, 16, 32), (198, 28, 42)
OR = (226, 172, 62)
GIVRE_C = (230, 238, 250)


def filets(g, seuil=(0.86, 0.96), x_min=None):
    """Masque des filets dorés (image calculée, projetée de côté sur les faces de flanc ; x_min : seulement là où
    |x| dépasse x_min, pour ne pas dorer l'intérieur du cran de mire ou des fentes)."""
    x, y, z = g.xyz()
    Y0, Y1, Z0, Z1 = FILI_BORNES
    u = g.op("MULTIPLY", g.op("SUBTRACT", y, Y0), 1.0 / (Y1 - Y0))
    w = g.op("MULTIPLY", g.op("SUBTRACT", z, Z0), 1.0 / (Z1 - Z0))
    cxyz = g.nd("ShaderNodeCombineXYZ")
    g.brancher(u, cxyz.inputs[0])
    g.brancher(w, cxyz.inputs[1])
    im = g.image(FILI_PNG, cxyz.outputs[0])
    sp = g.nd("ShaderNodeSeparateColor")
    g.l.new(im, sp.inputs[0])
    nx, _, _ = g.normale()
    flanc = g.plage(g.op("ABSOLUTE", nx), seuil[0], seuil[1], 0.0, 1.0)
    if x_min is not None:
        flanc = g.op("MULTIPLY", flanc, g.plage(g.op("ABSOLUTE", x), x_min - 0.0004, x_min, 0.0, 1.0))
    return g.op("MULTIPLY", sp.outputs[0], flanc)


def mat_laque(nom, filigrane=False, givre=False, bord=None):
    """Laque rouge de Noël métallisée à paillettes fines (métal 0,4, rugosité 0,36-0,42) ; options :
    filigrane = double filet doré sur les flancs (image calculée) ; givre = fougères de glace qui gagnent vers la
    bouche du canon ; bord = attribut 0 (milieu) -> 1 (bord) : liseré doré (ruban)."""
    g = Graphe(nom)
    v = g.coords()
    x, y, z = g.xyz()
    nuage = g.plage(g.bruit(v, 30.0, 3.0), 0.35, 0.65, 0.0, 1.0)
    base = g.melange(nuage, lin(ROUGE_A), lin(ROUGE_B))
    pail = g.plage(g.cellules(v, 2400.0), 0.82, 0.94, 0.0, 1.0)              # ~10 % de paillettes (0,4 mm)
    col = g.melange(g.op("MULTIPLY", pail, 0.3), base, lin((222, 44, 56)))
    usure = g.op("MULTIPLY", masque_arete(g, 0.0009), 0.55)
    col = g.melange(usure, col, lin((214, 44, 56)))                          # arêtes polies plus vives
    metal = g.plage(pail, 0.0, 1.0, 0.45, 0.60)
    rugo = g.plage(pail, 0.0, 1.0, g.plage(nuage, 0.0, 1.0, 0.37, 0.42), 0.34)
    haut = g.op("MULTIPLY", pail, 0.10)
    dores = []
    if filigrane:
        dores.append(filets(g, x_min=DEMI - 0.0012))
    if bord:
        dores.append(g.plage(g.attr(bord), 0.86, 0.885, 0.0, 1.0))
    for fil in dores:
        col = g.melange(fil, col, lin((232, 180, 70)))
        metal = g.plage(fil, 0.0, 1.0, metal, 1.0)
        rugo = g.plage(fil, 0.0, 1.0, rugo, 0.33)
        haut = g.op("ADD", haut, g.op("MULTIPLY", fil, 1.0))
    if givre:
        f = givre_masque(g)
        # le givre gagne vers la bouche : rien derrière y = -0.10, plein vers y = -0.22
        grad = g.plage(y, -0.105, -0.222, 0.0, 1.0)
        tache = g.plage(g.bruit(g.coords(), 18.0, 2.0), 0.30, 0.62, 0.45, 1.0)
        f = g.op("MULTIPLY", f, g.op("MULTIPLY", grad, tache))
        f = g.op("MINIMUM", g.op("MULTIPLY", f, 1.15), 1.0)
        col = g.melange(f, col, lin(GIVRE_C))
        metal = g.plage(f, 0.0, 1.0, metal, 0.12)
        rugo = g.plage(f, 0.0, 1.0, rugo, 0.52)
        haut = g.op("ADD", haut, g.op("MULTIPLY", f, 0.6))
    g.sortie(col, metal, rugo)
    g.bosse(haut, 0.35, 0.00025)
    return g.m


def mat_or():
    """Or des décorations : métal 1, rugosité 0,34-0,40 (pas miroir), patine sombre au fond des creux (écailles
    de la pomme de pin), arêtes plus vives."""
    g = Graphe("HQ_Or")
    v = g.coords()
    t = g.plage(g.bruit(v, 180.0, 3.0), 0.3, 0.7, 0.0, 1.0)
    base = g.melange(t, lin((216, 162, 54)), lin((236, 184, 74)))
    creux = masque_creux(g, 0.0022, 0.96, 0.62)
    col = g.melange(g.op("MULTIPLY", creux, 0.85), base, lin((140, 94, 34)))
    arete = g.op("MULTIPLY", masque_arete(g, 0.0007), 0.6)
    col = g.melange(arete, col, lin((250, 214, 124)))
    rugo = g.plage(t, 0.0, 1.0, 0.34, 0.39)
    rugo = g.op("ADD", rugo, g.op("MULTIPLY", creux, 0.12))
    g.sortie(col, 1.0, rugo)
    g.bosse(g.bruit(g.coords((900.0, 900.0, 900.0)), 1.0, 2.0), 0.04, 0.0001)
    return g.m


def mat_vert(nom="HQ_Vert", filigrane=False):
    """Émail vert sapin satiné (rugosité 0,45) à fines paillettes ; arêtes plus claires ; option : double filet
    doré qui suit le bord de l'émail (boule de Noël ancienne)."""
    g = Graphe(nom)
    v = g.coords()
    nuage = g.plage(g.bruit(v, 40.0, 3.0), 0.35, 0.65, 0.0, 1.0)
    base = g.melange(nuage, lin((24, 96, 60)), lin((34, 122, 74)))
    pail = g.plage(g.cellules(v, 2600.0), 0.86, 0.96, 0.0, 1.0)
    col = g.melange(g.op("MULTIPLY", pail, 0.35), base, lin((70, 170, 110)))
    arete = g.op("MULTIPLY", masque_arete(g, 0.0010), 0.5)
    col = g.melange(arete, col, lin((60, 150, 96)))
    rugo = g.plage(pail, 0.0, 1.0, 0.45, 0.38)
    metal = g.plage(pail, 0.0, 1.0, 0.05, 0.35)
    haut = g.op("MULTIPLY", pail, 0.10)
    if filigrane:
        fil = filets(g, (0.30, 0.50))
        col = g.melange(fil, col, lin((232, 180, 70)))
        metal = g.plage(fil, 0.0, 1.0, metal, 1.0)
        rugo = g.plage(fil, 0.0, 1.0, rugo, 0.33)
        haut = g.op("ADD", haut, fil)
    g.sortie(col, metal, rugo)
    g.bosse(haut, 0.3, 0.0002)
    return g.m


def mat_givre_acier():
    """Acier givré (chien, détente, étoile d'éjection, tige) : (196, 214, 230), métal 1, rugosité 0,32-0,38,
    fougères de glace plus claires et plus mates."""
    g = Graphe("HQ_AcierGivre")
    v = g.coords()
    t = g.plage(g.bruit(v, 150.0, 3.0), 0.3, 0.7, 0.0, 1.0)
    base = g.melange(t, lin((176, 196, 218)), lin((196, 214, 230)))
    f = g.op("MINIMUM", g.op("MULTIPLY", givre_masque(g), 0.9), 1.0)
    col = g.melange(f, base, lin((228, 238, 250)))
    arete = g.op("MULTIPLY", masque_arete(g, 0.0007), 0.6)
    col = g.melange(arete, col, lin((226, 236, 246)))
    g.sortie(col, g.plage(f, 0.0, 1.0, 1.0, 0.82), g.plage(f, 0.0, 1.0, g.plage(t, 0, 1, 0.32, 0.37), 0.45))
    g.bosse(f, 0.25, 0.0002)
    return g.m


def mat_piquant():
    """Piquants : brun châtaigne à la base, bande crème, brun, puis pointe GIVRÉE blanc-bleuté « sucrée ».
    Attributs : qt = 0 à la racine -> 1 à la pointe ; qr = aléa par piquant (teinte, position des bandes)."""
    g = Graphe("HQ_Piquant")
    t = g.attr("qt")
    r = g.attr("qr")
    t2 = g.op("ADD", t, g.op("MULTIPLY", g.op("SUBTRACT", r, 0.5), 0.04))
    rp = g.nd("ShaderNodeValToRGB")
    g.brancher(t2, rp.inputs["Fac"])
    els = rp.color_ramp.elements
    # gros piquants « cartoon » : brun châtaigne, une bande caramel (le piquant de hérisson est rayé), puis une
    # pointe givrée blanche FRANCHE sur le dernier tiers (lisible de loin, comme sur le couteau Hollyquill)
    stops = [(0.00, (66, 41, 26)), (0.22, (102, 64, 40)), (0.32, (124, 80, 50)), (0.36, (178, 134, 90)),
             (0.43, (184, 140, 94)), (0.47, (118, 76, 47)), (0.55, (126, 82, 52)), (0.585, (232, 240, 252)),
             (1.00, (247, 251, 255))]
    els[0].position, els[0].color = stops[0][0], (*lin(stops[0][1]), 1.0)
    els[1].position, els[1].color = stops[-1][0], (*lin(stops[-1][1]), 1.0)
    for pos, c in stops[1:-1]:
        e = els.new(pos)
        e.color = (*lin(c), 1.0)
    teinte = g.plage(r, 0.0, 1.0, 0.86, 1.08)
    mx = g.nd("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 1.0
    gris = g.couleur([teinte, teinte, teinte])
    g.l.new(rp.outputs["Color"], mx.inputs[6])
    g.l.new(gris, mx.inputs[7])
    givre = g.plage(t2, 0.57, 0.63, 0.0, 1.0)
    grain = g.bruit(g.coords((1.0, 1.0, 1.0)), 2200.0, 2.0)
    col_fin = mx.outputs[2]
    g.brancher(col_fin, g.b.inputs["Base Color"])
    g.brancher(0.0, g.b.inputs["Metallic"])
    g.brancher(g.plage(givre, 0.0, 1.0, 0.55, g.plage(grain, 0.3, 0.7, 0.42, 0.62)), g.b.inputs["Roughness"])
    g.bosse(g.op("MULTIPLY", grain, givre), 0.35, 0.00015)
    return g.m


def mat_houx():
    """Feuille de houx : vert sombre ciré, nervure centrale plus claire (attribut hv = 0 sur la nervure)."""
    g = Graphe("HQ_Houx")
    hv = g.attr("hv")
    nerv = g.plage(hv, 0.0, 0.10, 1.0, 0.0)
    v = g.coords()
    nuage = g.plage(g.bruit(v, 60.0, 3.0), 0.3, 0.7, 0.0, 1.0)
    base = g.melange(nuage, lin((24, 90, 46)), lin((32, 108, 54)))
    bord = g.plage(hv, 0.75, 1.0, 0.0, 1.0)
    col = g.melange(g.op("MULTIPLY", bord, 0.5), base, lin((70, 120, 52)))
    col = g.melange(g.op("MULTIPLY", nerv, 0.8), col, lin((150, 176, 96)))
    g.sortie(col, 0.0, g.plage(nerv, 0.0, 1.0, 0.32, 0.42))
    g.bosse(g.op("SUBTRACT", 1.0, nerv), 0.25, 0.0002)
    return g.m


def mat_simple(nom, c, metal, rugo, bruit=0.0):
    g = Graphe(nom)
    if bruit:
        t = g.plage(g.bruit(g.coords(), 200.0, 2.0), 0.3, 0.7, 0.0, 1.0)
        c2 = tuple(min(255, int(k * (1 + bruit))) for k in c)
        g.sortie(g.melange(t, lin(c), lin(c2)), metal, rugo)
    else:
        g.sortie(list(lin(c)), metal, rugo)
    return g.m


def mat_fil():
    """Fil de guirlande vert torsadé (2 brins) : sillons en hélice calculés avec les attributs cu (mm le long du
    fil), cc / cs (cosinus / sinus de l'angle autour du fil)."""
    g = Graphe("HQ_Fil")
    u = g.attr("cu")
    cc = g.attr("cc")
    cs = g.attr("cs")
    ph = g.op("MULTIPLY", u, 2.0 * math.pi / 1.6)                       # pas de torsade 1,6 mm (2 brins)
    a = g.op("SUBTRACT", g.op("MULTIPLY", g.op("COSINE", ph), cc), g.op("MULTIPLY", g.op("SINE", ph), cs))
    # 2 brins : cos(2(phase + angle)) = 2 cos² - 1 ; ici a = cos(phase + angle)
    s = g.op("SUBTRACT", g.op("MULTIPLY", g.op("MULTIPLY", a, a), 2.0), 1.0)
    sillon = g.plage(s, -1.0, -0.55, 1.0, 0.0)
    col = g.melange(sillon, lin((34, 84, 48)), lin((18, 50, 30)))
    g.sortie(col, 0.0, 0.5)
    g.bosse(g.op("SUBTRACT", 1.0, sillon), 0.6, 0.0002)
    return g.m


def mat_ampoule(nom, c):
    m, n, l, b = B["nouveau_mat"](nom)
    b.inputs["Base Color"].default_value = B["srgb"](c)
    b.inputs["Roughness"].default_value = 0.25
    b.inputs["Emission Color"].default_value = B["srgb"](c)
    b.inputs["Emission Strength"].default_value = 6.0
    return m


COULEURS_AMPOULES = [(255, 54, 54), (60, 230, 110), (255, 196, 70), (255, 54, 54), (60, 230, 110), (255, 196, 70)]


def creer_materiaux():
    os.makedirs(SRC, exist_ok=True)
    if not os.path.exists(GIVRE_PNG) or os.environ.get("HQ_TEXTURES") == "1":
        t = time.time()
        gen_givre(GIVRE_PNG)
        print("  givre.png calculé en %.1f s" % (time.time() - t))
    if not os.path.exists(FILI_PNG) or os.environ.get("HQ_TEXTURES") == "1":
        t = time.time()
        gen_filigrane(FILI_PNG, [tuple(p) for p in spline(contour_carcasse(), 1, ferme=True)], TROUS_FLANC,
                      contour_vert())
        print("  filigrane.png calculé en %.1f s" % (time.time() - t))
    M = {
        "Laque": mat_laque("HQ_Laque"),
        "LaqueC": mat_laque("HQ_Laque_Carcasse", filigrane=True),
        "LaqueG": mat_laque("HQ_Laque_Canon", givre=True),
        "Or": mat_or(),
        "Vert": mat_vert(),
        "VertF": mat_vert("HQ_Vert_Crosse", filigrane=True),
        "Ruban": mat_laque("HQ_Ruban", bord="bx"),
        "Givre": mat_givre_acier(),
        "Piquant": mat_piquant(),
        "Houx": mat_houx(),
        "Baie": mat_simple("HQ_Baie", (214, 26, 40), 0.0, 0.25, 0.08),
        "Calice": mat_simple("HQ_Calice", (58, 44, 34), 0.0, 0.6),
        "Brindille": mat_simple("HQ_Brindille", (96, 66, 42), 0.0, 0.55, 0.1),
        "Fil": mat_fil(),
        "Laiton": mat_simple("HQ_Laiton", (206, 156, 74), 1.0, 0.36, 0.06),
        "Amorce": mat_simple("HQ_Amorce", (200, 194, 182), 1.0, 0.36),
        "Pointe": mat_simple("HQ_Pointe", (200, 30, 42), 0.3, 0.32, 0.06),
        "Ame": mat_simple("HQ_Ame", (56, 32, 36), 0.3, 0.6),
    }
    for i, c in enumerate(COULEURS_AMPOULES):
        M["Amp%d" % (i + 1)] = mat_ampoule("HQ_Ampoule_%d" % (i + 1), c)
    return M


# ------------------------------------------------------------------ pièces, coupes, figer (repris de Service)
PIECES = []
COUPEURS = []
MAT = {}


def piece(nom, construire, groupe, mat, biseau=0.0, segs=2, angle=30, profil=0.5, lisse=True, pondere=True, vif=50,
          recalc=True):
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
    o.data.materials.append(MAT[mat])
    rec = dict(o=o, groupe=groupe, reglage=(biseau, segs, angle, profil, pondere), coupes=[])
    PIECES.append(rec)
    return rec


def ajouter_mat(rec, cle):
    """Ajoute un matériau à la pièce et renvoie son index (pour les sous-parties d'un même bmesh)."""
    me = rec["o"].data
    m = MAT[cle]
    for i, s in enumerate(me.materials):
        if s == m:
            return i
    me.materials.append(m)
    return len(me.materials) - 1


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
    """Creuse la pièce (booléen EXACT, morceaux répartis en lots sans chevauchement)."""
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
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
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
# hausse et dos de la carcasse = ceux du Service (validés en jeu : le chien reste bien visible au-dessus du dos)
HAUSSE = [(-0.0200, 0.0852), (-0.0110, 0.0868), (-0.0030, 0.0900), (0.0040, 0.0945), (0.0090, 0.0962),
          (0.0168, 0.0962), (0.0195, 0.0949), (0.0213, 0.0906)]
DOS_CTRL = [(0.0248, 0.0838), (0.0322, 0.0800), (0.0390, 0.0735), (0.0445, 0.0646), (0.0478, 0.0545),
            (0.0492, 0.0432), (0.0495, 0.0332), (0.0493, 0.0270)]
# profil du chien (y, z), modelé ABATTU (repris du Service : validé pour la ligne de mire et la carcasse)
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


# fenêtre du barillet + logement de la grue (vu du flanc gauche) : trou des flancs pour les filets dorés
TROUS_FLANC = [[(-0.0500, 0.0088), (-0.0425, 0.0088), (-0.0425, 0.0240), (0.0080, 0.0240), (0.0080, 0.0702),
                (-0.0436, 0.0702), (-0.0436, 0.0525), (-0.0500, 0.0525)]]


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


# crosse (celle du Service : la main du jeu la tient bien) : devant, dos, largeur, exposant de la super-ellipse
AVANT_CROSSE = [(0.0125, 0.0025), (0.0150, -0.0060), (0.0178, -0.0170), (0.0196, -0.0300), (0.0208, -0.0450),
                (0.0222, -0.0620), (0.0250, -0.0760), (0.0300, -0.0880), (0.0368, -0.0990), (0.0460, -0.1060)]
ARRIERE_CROSSE = [(0.0493, 0.0270), (0.0522, 0.0120), (0.0565, -0.0060), (0.0612, -0.0280), (0.0652, -0.0520),
                  (0.0680, -0.0720), (0.0690, -0.0880), (0.0668, -0.0995), (0.0608, -0.1068), (0.0530, -0.1100)]
LARGEUR = [0.0148, 0.0160, 0.0168, 0.0173, 0.0176, 0.0177, 0.0177, 0.0176, 0.0174, 0.0170, 0.0164, 0.0156, 0.0145,
           0.0130, 0.0110, 0.0082, 0.0052]
EXPOSANT = [3.6, 3.1, 2.8, 2.7, 2.7, 2.6, 2.4, 2.2]
K_CROSSE, N_CROSSE = 15, 24
K_CULOT = 13                         # le culot doré couvre les anneaux 13..15 (+ le pôle)


def courbe_dos():
    """Dos complet (plan Y-Z, x = 0) : dos de la carcasse puis dos de la crosse. Renvoie points, abscisses, et
    l'abscisse de la jonction carcasse / crosse."""
    a = [Vector(p) for p in spline(DOS_CTRL, 10)]
    b = [Vector(p) for p in spline(ARRIERE_CROSSE, 10)]
    pts = a + b[1:]
    L = [0.0]
    for p, q in zip(pts, pts[1:]):
        L.append(L[-1] + (q - p).length)
    return pts, L, L[len(a) - 1]


DOS_PTS, DOS_L, L_CARC = courbe_dos()
L_ARR = DOS_L[-1] - L_CARC


def point_dos(s):
    """Point du dos à l'abscisse curviligne s (m), tangente (vers le bas du dos) et normale extérieure (Y, Z)."""
    for i in range(len(DOS_PTS) - 1):
        if DOS_L[i + 1] >= s:
            u = (s - DOS_L[i]) / max(1e-12, DOS_L[i + 1] - DOS_L[i])
            p = DOS_PTS[i].lerp(DOS_PTS[i + 1], u)
            t = (DOS_PTS[i + 1] - DOS_PTS[i]).normalized()
            n = Vector((-t.y, t.x))
            if n.x < 0:
                n = -n
            return p, t, n
    raise ValueError("s hors du dos")


def contour_vert():
    """Silhouette (vue de côté) de l'émail vert de la crosse : sous la carcasse, devant le ruban, au-dessus du culot."""
    av = reechantillonner(spline(AVANT_CROSSE, 4), 61)
    ar = reechantillonner(spline(ARRIERE_CROSSE, 4), 61)
    n = int(round(12.2 / K_CROSSE * 60))
    dos = []
    for i in range(n + 1):
        a, b = ar[max(i - 1, 0)], ar[min(i + 1, 60)]
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x))
        if nn.x < 0:
            nn = -nn
        dos.append(ar[i] - nn * 0.0022)          # bord du ruban, un peu en avant du milieu du dos
    return [tuple(q) for q in av[:n + 1]] + [tuple(q) for q in reversed(dos)]


# RUBAN : ruban rouge bordé d'or, en relief de 2 mm sur tout le dos (carcasse puis crosse), fendu en queue
# d'aronde au-dessus du culot = le lit des crêtes de piquants
EP_RUBAN = 0.0020
S_RUBAN0 = 0.0030
S_RUBAN1 = L_CARC + L_ARR * (K_CULOT - 0.55) / K_CROSSE - 0.0035


def ep_ruban(s):
    a = min(1.0, max(0.0, (s - S_RUBAN0) / 0.0060))
    return 0.0002 + (EP_RUBAN - 0.0002) * a * a * (3 - 2 * a)


def x_ruban(s):
    t = min(1.0, max(0.0, (s - (L_CARC - 0.0040)) / 0.0140))
    t = t * t * (3 - 2 * t)
    u = min(1.0, max(0.0, (s - L_CARC) / (S_RUBAN1 - L_CARC)))
    return 0.0130 + (0.0112 - 0.0130) * t - 0.0008 * u


# =================================================================== CRÊTES DE PIQUANTS : implantation
# Piquants « cartoon propre » : cônes épais (base 4 à 5,6 mm de diamètre, au moins 2,5 mm à mi-longueur, soit plus
# de 0,02 stud), peu nombreux, brun châtaigne et pointe givrée franche. Tous sur le DOS DE LA CARCASSE, au-dessus de
# la main : le bras du jeu (Bras.fbx, posé comme en jeu) ne monte pas au-dessus de z = 16 mm et descend vers
# l'arrière ; les piquants le longent à plus d'1 cm, couchés comme hérissés (vérifié contre le maillage du bras,
# voir etude_cretes et triangles.txt).
# 3 rangées (basse, milieu, haute) coupées en deux moitiés (gauche x > 0, droite x < 0) = 6 crêtes, numérotées de
# l'ARRIÈRE vers l'AVANT (la vague du jeu part de Epines_1) : 1-2 rangée basse, 3-4 milieu, 5-6 haute (derrière la
# hausse). Chaque crête = des rouleaux bruns (cylindres d'axe X : ils tournent sur eux-mêmes) posés sur le ruban,
# d'où partent ses piquants.
# Couloirs en x : la rangée du milieu n'occupe que |x| dans X_I (le chien passe entre ses deux moitiés) ; les rangées
# haute et basse n'occupent que |x| >= X_O[0] (éventail qui déborde des flancs) ; la basse a en plus une colonne
# centrale |x| <= X_C[1] (sous le chien, qui ne descend pas jusque-là). Deux crêtes voisines n'ont jamais le même x :
# elles ne peuvent pas se toucher, quels que soient leurs angles ; haute et basse (même couloir) sont à 4 cm l'une de
# l'autre (vérifié sur la grille de toutes les combinaisons d'angles, voir paires_cretes).
X_C = (0.0004, 0.0044)
X_I = (0.0050, 0.0095)
X_O = (0.0100, 0.0140)
JEU_ROULEAU = 0.0003                 # les rouleaux flottent 0,3 mm au-dessus du ruban
# un piquant = (x de la racine, direction au repos en degrés depuis +Y (vers l'arrière) vers +Z (vers le haut),
#               écart vers l'extérieur en degrés, longueur, rayon à la base)
# éventail extérieur : 7 directions (au moins 18° entre deux piquants, ils restent distincts dès la racine)
EVENTAIL = [(-46.0, 4.0, 1.00, 1.00), (-22.0, 12.0, 0.96, 1.00), (-38.0, 30.0, 0.86, 0.97), (-10.0, 36.0, 0.80, 0.96),
            (-30.0, 54.0, 0.70, 0.93), (4.0, 62.0, 0.64, 0.90), (-42.0, 80.0, 0.55, 0.86)]   # (θ, écart, L, R) relatifs


def eventail(dtheta, L, R):
    return [(0.0114 + 0.0002 * k, th + dtheta, sp, L * fl, R * fr) for k, (th, sp, fl, fr) in enumerate(EVENTAIL)]


RANGEES = [
    dict(nom="basse", s=0.0490, groupes=[
        dict(x=X_C, piq=[(0.0024, -30.0, 0.0, 0.0360, 0.0020), (0.0024, -4.0, 0.0, 0.0300, 0.0020)]),
        dict(x=X_O, piq=eventail(6.0, 0.0440, 0.0028))]),
    dict(nom="milieu", s=0.0290, groupes=[
        dict(x=X_I, piq=[(0.00725, -66.0, 0.0, 0.0450, 0.0022), (0.00725, -46.0, 0.0, 0.0420, 0.0022),
                         (0.00725, -26.0, 0.0, 0.0370, 0.0022), (0.00725, -6.0, 0.0, 0.0300, 0.0022)])]),
    dict(nom="haute", s=0.0090, groupes=[
        dict(x=X_O, piq=eventail(-14.0, 0.0380, 0.0028))]),
]
RANGS_EPINES = []
for _rg in RANGEES:
    _p, _t, _n = point_dos(_rg["s"])
    _rr = max(q[4] for g in _rg["groupes"] for q in g["piq"]) + 0.0002
    _h = ep_ruban(_rg["s"]) + _rr + JEU_ROULEAU
    for _sg in (1.0, -1.0):
        _xs = [_sg * x for g in _rg["groupes"] for x in g["x"]]
        RANGS_EPINES.append(dict(rangee=_rg["nom"], cote=_sg, s=_rg["s"], P=_p, t=_t, n=_n, groupes=_rg["groupes"],
                                 rr=_rr, axe=Vector(((min(_xs) + max(_xs)) / 2.0, _p.x + _n.x * _h, _p.y + _n.y * _h))))


# =================================================================== CONSTRUCTION
MAT.update(creer_materiaux())
print("matériaux prêts (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 1) CARCASSE (Corps_Carcasse)
carcasse = piece("Carcasse", lambda bm: bm_prisme(bm, contour_carcasse(), -DEMI, DEMI), "Corps_Carcasse", "LaqueC",
                 biseau=0.0020, segs=2, angle=30)
couper(carcasse, lambda bm: (
    bm_boite(bm, (-0.05, -0.0436, 0.0240), (0.05, 0.0080, 0.0702)),          # fenêtre du barillet
    bm_boite(bm, (-0.0065, -0.0500, 0.0088), (0.05, -0.0425, 0.0525)),       # logement de la grue (ouvert à gauche)
    bm_prisme(bm, contour_balaye(CHIEN), -0.0036, 0.0036),                   # fente du chien (volume balayé)
    bm_boite(bm, (-0.0034, -0.0135, -0.0050), (0.0034, 0.0020, 0.0165)),     # fente de la détente
))
couper(carcasse, lambda bm: bm_prisme(bm, contour_balaye(CRETE), -0.0044, 0.0044))   # passage de la crête du chien
couper(carcasse, lambda bm: (
    bm_boite(bm, (-X_CRAN, -0.0060, Z_CRAN), (X_CRAN, 0.0250, 0.1000)),      # CRAN DE MIRE
    bm_boite(bm, (-0.0013, -0.0460, Z_PONT - 0.0010), (0.0013, -0.0045, 0.0950)),   # gouttière de visée
), apres=True)

# pontet doré
GARDE = spline([(-0.0405, 0.0105), (-0.0470, 0.0030), (-0.0494, -0.0065), (-0.0455, -0.0185), (-0.0285, -0.0268),
                (-0.0080, -0.0255), (0.0062, -0.0158), (0.0118, -0.0020), (0.0128, 0.0060)], 2)
piece("Pontet", lambda bm: bm_prisme(bm, ruban(GARDE, 0.0046), -0.0036, 0.0036), "Corps_Carcasse", "Or",
      biseau=0.0014, segs=1, angle=30)


def contour_houx(L, W):
    """Contour (u, v) d'une feuille de houx : u = 0 (tige) -> L (pointe), 3 piquants de chaque côté."""
    st = [(0.00, 0.10), (0.07, 0.42), (0.17, 0.80), (0.25, 1.12), (0.33, 0.74), (0.46, 1.10), (0.55, 0.70),
          (0.68, 1.00), (0.78, 0.52), (0.90, 0.30)]
    haut = [(u * L, v * W / 2.0) for u, v in st]
    bas = [(u, -v) for u, v in reversed(haut)]
    return haut + [(L, 0.0)] + bas


# loquet du barillet en FEUILLE DE HOUX dorée (flanc gauche, sous le chien), nervure creusée
def _loquet(bm):
    pts = [(0.0130 + u, 0.0435 + v) for u, v in contour_houx(0.0150, 0.0082)]
    bm_prisme(bm, pts, DEMI - 0.0005, DEMI + 0.0022)


loquet = piece("Loquet", _loquet, "Corps_Carcasse", "Or", biseau=0.0005, segs=1, angle=30)
couper(loquet, lambda bm: bm_boite(bm, (DEMI + 0.0016, 0.0150, 0.04325), (DEMI + 0.0040, 0.0272, 0.04375)), apres=True)


def vis(y, z, angle, x0, r=0.0019, rec_cible="Corps_Carcasse"):
    rec = piece("Vis", lambda bm: bm_cyl(bm, r, x0 - 0.0004, x0 + 0.0005, (y, z), seg=8, axe="X"), rec_cible, "Or",
                biseau=0.0, vif=50)
    a = math.radians(angle)
    couper(rec, lambda bm: bm_boite_orient(bm, (x0 + 0.0006, y, z), (1, 0, 0), (0, math.cos(a), math.sin(a)),
                                           (0, -math.sin(a), math.cos(a)), 0.0008, 2.6 * r, 0.00055))
    return rec


vis(0.0335, 0.0290, 35, DEMI)
vis(-0.0300, 0.0160, -20, DEMI)
rafraichir()

# ------------------------------------------------------------------ 2) CANON (Corps_Canon) rouge givré
canon = piece("Canon", lambda bm: bm_cyl(bm, R_ARRIERE, Y_AR_CANON, Y_FIN_TUBE, (0.0, ZB), seg=28, r2=r_canon(Y_FIN_TUBE)),
              "Corps_Canon", "LaqueG", biseau=0.0006, segs=1, angle=40)
couper(canon, lambda bm: (bm_cyl(bm, 0.0042, Y_FIN_TUBE + 0.045, Y_FIN_TUBE - 0.002, (0.0, ZB), seg=16),
                          bm_cyl(bm, 0.0042, Y_FIN_TUBE + 0.0012, Y_FIN_TUBE - 0.0010, (0.0, ZB), seg=16, r2=0.0060)),
       mat="Ame", apres=True)
piece("Cone", lambda bm: bm_cyl(bm, 0.0068, -0.0432, Y_AR_CANON, (0.0, ZB), seg=16), "Corps_Canon", "Laque",
      biseau=0.0004, segs=1, angle=40)


# filet doré sur le dessus du canon (s'effile vers la bouche)
def _filet(bm):
    secs = []
    for y in (-0.0640, -0.2230):
        r = r_canon(y)
        w = 0.0013 if y > -0.1 else 0.0011
        z0, z1 = ZB + r - 0.0006, ZB + r + 0.0010
        secs.append([(w, y, z0), (w, y, z1 - 0.0004), (w * 0.55, y, z1), (-w * 0.55, y, z1), (-w, y, z1 - 0.0004),
                     (-w, y, z0)])
    bm_loft(bm, secs)


piece("Filet", _filet, "Corps_Canon", "Or", biseau=0.0, vif=50)

# bague dorée à la sortie de la carcasse (perles)
BAGUE = [(-0.0652, 0.0089), (-0.0652, 0.0100), (-0.0660, 0.0105), (-0.0681, 0.0102), (-0.0702, 0.0105),
         (-0.0710, 0.0100), (-0.0710, 0.0089)]
piece("Bague", lambda bm: bm_revolution(bm, BAGUE, 20, (0.0, ZB)), "Corps_Canon", "Or", vif=60)


def _capsule(bm):
    """Capsule de boule de Noël à la bouche : cannelures, perle, et COURONNE à 10 pointes posée sur le rouge."""
    NA = 24
    prof = [(-0.2375, 0.0057), (-0.2375, 0.0094), (-0.2366, 0.0102), (-0.2300, 0.0102),
            (-0.2280, 0.0106), (-0.2256, 0.0100)]
    rings = []
    for i, (y, r) in enumerate(prof):
        ring = []
        for k in range(NA):
            th = 2 * math.pi * k / NA
            rr = r
            if i == 3:
                rr -= 0.00035 * (0.5 + 0.5 * math.cos(8 * th))           # cannelures
            ring.append(bm.verts.new((rr * math.sin(th), y, ZB + rr * math.cos(th))))
        rings.append(ring)
    # couronne : bord arrière en dents (triangle wave), puis retour à l'intérieur sous la couronne
    dent, retour = [], []
    for k in range(NA):
        th = 2 * math.pi * k / NA
        f = 1.0 - abs(((k / 3.0) % 1.0) * 2.0 - 1.0)                     # 0 creux .. 1 pointe (8 dents)
        y = -0.2246 + 0.0042 * f
        r = r_canon(y) + 0.0007 + 0.0003 * (1 - f)
        dent.append(bm.verts.new((r * math.sin(th), y, ZB + r * math.cos(th))))
        r2 = r_canon(y) - 0.0002
        retour.append(bm.verts.new((r2 * math.sin(th), y, ZB + r2 * math.cos(th))))
    rings.append(dent)
    rings.append(retour)
    fond = []
    for k in range(NA):
        th = 2 * math.pi * k / NA
        r = r_canon(-0.2360) - 0.0002
        fond.append(bm.verts.new((r * math.sin(th), -0.2362, ZB + r * math.cos(th))))
    rings.append(fond)
    inner = []
    for k in range(NA):
        th = 2 * math.pi * k / NA
        inner.append(bm.verts.new((0.0057 * math.sin(th), -0.2362, ZB + 0.0057 * math.cos(th))))
    rings.append(inner)
    rings.append(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(NA):
            j = (k + 1) % NA
            bm.faces.new((A_[k], A_[j], B_[j], B_[k]))


piece("Capsule", _capsule, "Corps_Canon", "Or", vif=55)
rafraichir()

# ------------------------------------------------------------------ 3) ÉTOILE (Corps_Etoile) : guidon
Y_ET, R_E, R_I = -0.2296, 0.0086, 0.0036
Z_ET = Z_ETOILE - R_E
E_RIM, E_C = 0.0014, 0.0022


def _etoile(bm):
    rim_p, rim_m = [], []
    for k in range(10):
        th = math.radians(36 * k)
        R = R_E if k % 2 == 0 else R_I
        y, z = Y_ET + R * math.sin(th), Z_ET + R * math.cos(th)
        rim_p.append(bm.verts.new((E_RIM, y, z)))
        rim_m.append(bm.verts.new((-E_RIM, y, z)))
    ap = bm.verts.new((E_C, Y_ET, Z_ET))
    am = bm.verts.new((-E_C, Y_ET, Z_ET))
    for k in range(10):
        j = (k + 1) % 10
        bm.faces.new((ap, rim_p[k], rim_p[j]))
        bm.faces.new((am, rim_m[j], rim_m[k]))
        bm.faces.new((rim_p[j], rim_p[k], rim_m[k], rim_m[j]))


piece("Etoile", _etoile, "Corps_Etoile", "Or", lisse=False, pondere=False, vif=0)
piece("Tige_Etoile", lambda bm: bm_cyl(bm, 0.0015, ZB + 0.0098, Z_ET - R_I + 0.0010, (0.0, Y_ET), seg=8, axe="Z",
                                         r2=0.0011), "Corps_Etoile", "Or", vif=50)
piece("Perle_Etoile", lambda bm: bm_sphere(bm, 0.0017, (0.0, Y_ET, ZB + 0.0158), 10, 6), "Corps_Etoile", "Or", vif=0)

# ------------------------------------------------------------------ 4) GUIRLANDE (Corps_Guirlande + Ampoule_1..6)
Y_DOUILLES = [-0.0800 - 0.0268 * k for k in range(6)]
PHI_DOUILLE, PHI_CREUX = math.radians(50), math.radians(67)
R_FIL = 0.00060


def phi_fil(y):
    s = math.sin(math.pi * (y - Y_DOUILLES[0]) / 0.0268)
    return PHI_DOUILLE + (PHI_CREUX - PHI_DOUILLE) * s * s


def pt_canon(y, phi, dr):
    r = r_canon(y) + dr
    return Vector((r * math.sin(phi), y, ZB + r * math.cos(phi)))


def _fil(bm):
    n = 48
    pts = [pt_canon(-0.0700 + (-0.2262 + 0.0700) * i / n, phi_fil(-0.0700 + (-0.2262 + 0.0700) * i / n), R_FIL * 0.9)
           for i in range(n + 1)]
    lu, lc, ls = couche(bm, "cu"), couche(bm, "cc"), couche(bm, "cs")
    cotes = 5
    prev = None
    u_mm = 0.0
    rings = []
    tg_prev = None
    up = Vector((0.0, 0.0, 1.0))
    for i, p in enumerate(pts):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n)]
        tg = (b - a).normalized()
        if tg_prev is None:
            nrm = tg.cross(Vector((1, 0, 0))).normalized()
        else:
            nrm = (nrm - tg * nrm.dot(tg)).normalized()
        tg_prev = tg
        bin_ = tg.cross(nrm)
        if i > 0:
            u_mm += (p - pts[i - 1]).length * 1000.0
        ring = []
        for k in range(cotes):
            th = 2 * math.pi * k / cotes
            v = bm.verts.new(p + (nrm * math.cos(th) + bin_ * math.sin(th)) * R_FIL)
            v[lu], v[lc], v[ls] = u_mm, math.cos(th), math.sin(th)
            ring.append(v)
        rings.append(ring)
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(cotes):
            j = (k + 1) % cotes
            bm.faces.new((A_[k], A_[j], B_[j], B_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


piece("Fil", _fil, "Corps_Guirlande", "Fil", vif=0)


def axe_ampoule(y):
    return Vector((math.sin(PHI_DOUILLE), -0.22, math.cos(PHI_DOUILLE))).normalized()


DOUILLE = [(-0.0006, 0.0), (-0.0006, 0.0017), (0.0004, 0.0021), (0.0012, 0.0021), (0.0014, 0.0018), (0.0031, 0.0018),
           (0.0033, 0.0)]
AMPOULE = [(0.0027, 0.0), (0.0027, 0.0015), (0.0039, 0.0024), (0.0056, 0.0029), (0.0076, 0.0028), (0.0095, 0.0021),
           (0.0110, 0.0011), (0.0118, 0.0)]
for _k, _y in enumerate(Y_DOUILLES):
    _o = pt_canon(_y, PHI_DOUILLE, 0.0002)
    _a = axe_ampoule(_y)
    piece("Douille", lambda bm, o=_o, a=_a: bm_rev_axe(bm, DOUILLE, 6, o, a), "Corps_Guirlande", "Or", vif=60)
    piece("Ampoule", lambda bm, o=_o, a=_a: bm_rev_axe(bm, AMPOULE, 8, o, a), "Ampoule_%d" % (_k + 1),
          "Amp%d" % (_k + 1), vif=0)
rafraichir()

# ------------------------------------------------------------------ 5) HOUX : brin sous le canon (Corps_Houx)


def feuille(bm, placer, L, W, ondule=1.0, ep=0.00045):
    """Feuille de houx épaisse (dessus + dessous + tranche), pliée en V le long de la nervure, piquants ondulés.
    placer(u, v, w) -> point monde (u le long, v en travers, w vers le haut de la feuille)."""
    hv = couche(bm, "hv")
    st = [(0.00, 0.10), (0.07, 0.42), (0.17, 0.80), (0.25, 1.12), (0.33, 0.74), (0.46, 1.10), (0.55, 0.70),
          (0.68, 1.00), (0.78, 0.52), (0.90, 0.30)]
    pointes = {3: 1.0, 5: -0.6, 7: 0.8}
    cols = (-1.0, -0.5, 0.0, 0.5, 1.0)
    haut, bas = [], []
    for i, (uf, vf) in enumerate(st):
        u = uf * L
        arche = 0.0011 * math.sin(math.pi * uf)
        rh, rb = [], []
        for c in cols:
            v = c * vf * W / 2.0
            w = arche + 0.00055 * abs(c)
            if abs(c) == 1.0 and i in pointes:
                w += 0.00045 * pointes[i] * ondule * (1 if c > 0 else -1) * (1 if i != 5 else -1)
            a = bm.verts.new(placer(u, v, w))
            b = bm.verts.new(placer(u, v, w - ep))
            a[hv] = b[hv] = abs(c)
            rh.append(a)
            rb.append(b)
        haut.append(rh)
        bas.append(rb)
    apex_h = bm.verts.new(placer(L, 0.0, 0.0002))
    apex_b = bm.verts.new(placer(L, 0.0, 0.0002 - ep))
    apex_h[hv] = apex_b[hv] = 0.0
    nc = len(cols)
    for A_, B_, sgn in ((haut, apex_h, 1), (bas, apex_b, -1)):
        for i in range(len(st) - 1):
            for k in range(nc - 1):
                q = (A_[i][k], A_[i][k + 1], A_[i + 1][k + 1], A_[i + 1][k])
                bm.faces.new(q if sgn > 0 else tuple(reversed(q)))
        for k in range(nc - 1):
            t = (A_[-1][k], A_[-1][k + 1], B_)
            bm.faces.new(t if sgn > 0 else tuple(reversed(t)))
    # tranche : bords gauche, droit, et talon
    for k in (0, nc - 1):
        for i in range(len(st) - 1):
            bm.faces.new((haut[i][k], haut[i + 1][k], bas[i + 1][k], bas[i][k]))
        bm.faces.new((haut[-1][k], apex_h, apex_b, bas[-1][k]))
    for k in range(nc - 1):
        bm.faces.new((haut[0][k], bas[0][k], bas[0][k + 1], haut[0][k + 1]))


def placer_canon(y0, phi0, dphi, sens=-1.0):
    """Feuille posée sur le canon : u vers l'avant (sens -Y), v autour du canon, w vers l'extérieur."""
    def f(u, v, w):
        y = y0 + sens * u
        r = r_canon(y) + 0.0003 + w
        phi = phi0 + dphi * (u / 0.026) + v / r
        return Vector((r * math.sin(phi), y, ZB + r * math.cos(phi)))
    return f


BAIES_CANON = [(0.0010, -0.1126, 0.0492), (0.0040, -0.1150, 0.0505), (-0.0030, -0.1154, 0.0502)]
piece("Feuille_A", lambda bm: feuille(bm, placer_canon(-0.1150, math.radians(150), math.radians(-16)), 0.026, 0.0112),
      "Corps_Houx", "Houx", vif=0)
piece("Feuille_B", lambda bm: feuille(bm, placer_canon(-0.1160, math.radians(206), math.radians(14)), 0.023, 0.0100,
                                      ondule=-1.0), "Corps_Houx", "Houx", vif=0)


def _baies(bm, liste, r=0.0027):
    for c in liste:
        bm_sphere(bm, r, c, 7, 5)


def _calices(bm, liste, r=0.0027, vers=None):
    for c in liste:
        c = Vector(c)
        d = (vers(c) if vers else Vector((0, -1, 0))).normalized()
        bm_rev_axe(bm, [(r - 0.0003, 0.0), (r - 0.0002, 0.0007), (r + 0.00015, 0.0)], 5, c, d)


piece("Baies", lambda bm: _baies(bm, BAIES_CANON), "Corps_Houx", "Baie", vif=0)
piece("Calices", lambda bm: _calices(bm, BAIES_CANON, vers=lambda c: Vector((c.x, -0.4, c.z - ZB))), "Corps_Houx",
      "Calice", vif=0)
rafraichir()

# ------------------------------------------------------------------ 6) BARILLET en POMME DE PIN dorée
# noyau lisse (bandes avant / arrière pleines) + 50 écailles en tuiles (10 x 5 rangées décalées), lèvres vers
# l'arrière : vue de derrière (caméra du jeu), chaque rangée montre sa lèvre ombrée.
R_NOYAU, R_BANDE = 0.0190, 0.0206
H_EC = 0.0024
N_EC, RANGS_EC = 10, 5
Y_ZONE0, Y_ZONE1 = 0.0027, -0.0397
PAS_EC = (Y_ZONE0 - Y_ZONE1) / (RANGS_EC - 1 + 1.35)
L_EC = 1.35 * PAS_EC


def _noyau(bm):
    prof = [(CY1, 0.0001), (CY1, 0.0196), (CY1 - 0.0005, R_BANDE), (Y_ZONE0 + 0.0003, R_BANDE), (Y_ZONE0, R_NOYAU),
            (Y_ZONE1, R_NOYAU), (Y_ZONE1 - 0.0003, R_BANDE), (CY0 + 0.0005, R_BANDE), (CY0, 0.0196), (CY0, 0.0001)]
    bm_revolution(bm, prof, 40, (0.0, ZC))


def _ecailles(bm):
    nu, nv = 5, 4
    dth = 2 * math.pi / N_EC
    for j in range(RANGS_EC):
        y_r = Y_ZONE1 + j * PAS_EC
        for k in range(N_EC):
            thc = (k + 0.5 * (j % 2)) * dth
            top = []
            for iv in range(nv):
                ligne = []
                for iu in range(nu):
                    u = -1.0 + 2.0 * iu / (nu - 1)
                    v = (1.0 - 0.32 * u * u) * iv / (nv - 1)
                    th = thc + u * dth * 0.60
                    h = H_EC * (v ** 0.7) * math.sqrt(max(0.0, 1.0 - u * u)) * (1.0 + 0.12 * (1.0 - abs(u)))
                    r = R_NOYAU - 0.0002 + h
                    ligne.append(bm.verts.new((r * math.sin(th), y_r + v * L_EC, ZC + r * math.cos(th))))
                top.append(ligne)
            pied = []
            for iu in range(nu):
                q = top[-1][iu].co
                d = Vector((q.x, 0.0, q.z - ZC))
                d = d.normalized() * (R_NOYAU - 0.0004)
                pied.append(bm.verts.new((d.x, q.y, ZC + d.z)))
            for iv in range(nv - 1):
                for iu in range(nu - 1):
                    bm.faces.new((top[iv][iu], top[iv][iu + 1], top[iv + 1][iu + 1], top[iv + 1][iu]))
            for iu in range(nu - 1):
                bm.faces.new((top[-1][iu], top[-1][iu + 1], pied[iu + 1], pied[iu]))


def pos_ch(a, r=OFF_CH):
    return (math.sin(a) * r, ZC + math.cos(a) * r)


barillet = piece("Barillet", _noyau, "Barillet", "Or", vif=50, pondere=False)
couper(barillet, lambda bm: [bm_cyl(bm, R_CH, CY0 - 0.002, CY1 + 0.002, pos_ch(math.radians(60 * i)), seg=12)
                             for i in range(6)], mat="Ame")
piece("Ecailles", _ecailles, "Barillet", "Or", vif=50, pondere=False, recalc=False)
etoile_ej = piece("Ejecteur", lambda bm: bm_cyl(bm, 0.0092, CY1 - 0.0005, CY1 + 0.0008, (0.0, ZC), seg=18), "Barillet",
                  "Givre", vif=50)
couper(etoile_ej, lambda bm: [bm_cyl(bm, 0.0054, CY1 - 0.002, CY1 + 0.002, pos_ch(math.radians(60 * i)), seg=10)
                              for i in range(6)])
piece("Moyeu", lambda bm: bm_cyl(bm, 0.0034, CY1, CY1 + 0.0015, (0.0, ZC), seg=10), "Barillet", "Givre", vif=50)
piece("Tige", lambda bm: bm_cyl(bm, R_TIGE, CY0 + 0.002, Y_TETE0, (0.0, ZC), seg=10), "Barillet", "Givre", vif=50)
piece("Tete", lambda bm: bm_revolution(bm, [(Y_TETE0 + 0.0002, 0.0001), (Y_TETE0 + 0.0002, 0.0024), (Y_TETE0, R_TETE),
                                            (-0.1040, R_TETE + 0.0002), (-0.1062, R_TETE), (Y_TETE1 + 0.0004, 0.0025),
                                            (Y_TETE1, 0.0015), (Y_TETE1, 0.0001)], 10, (0.0, ZC)),
      "Barillet", "Or", vif=50)
rafraichir()

# ------------------------------------------------------------------ 7) CARTOUCHES (une pièce entière par chambre)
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
    piece("Douille_C", _cart, n_c, "Laiton", vif=50)
    piece("Amorce", _amorce, n_c, "Amorce", vif=50)
    piece("Pointe", _pointe, n_c, "Pointe", vif=60)

# ------------------------------------------------------------------ 8) GRUE (bras devant le barillet + charnière dorée)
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


bras_g = piece("Grue", lambda bm: bm_prisme(bm, contour_grue(), -0.0478, -0.0430, axe="Y"), "Grue", "Laque",
               biseau=0.0005, segs=1, angle=30)
couper(bras_g, lambda bm: bm_cyl(bm, R_TIGE + 0.0003, -0.050, -0.040, (0.0, ZC), seg=10))
piece("Charniere", lambda bm: bm_cyl(bm, X_GRUE - AXE_GRUE.x - 0.0003, -0.0482, -0.0426, (AXE_GRUE.x, AXE_GRUE.z),
                                     seg=12), "Grue", "Or", biseau=0.0003, segs=1, angle=40)
rafraichir()

# ------------------------------------------------------------------ 9) CHIEN (abattu) et DÉTENTE en acier givré
piece("Chien", lambda bm: bm_prisme(bm, spline(CHIEN, 2, ferme=True), -X_CHIEN, X_CHIEN), "Chien", "Givre",
      biseau=0.0008, segs=1, angle=30)
crete = piece("Chien_Crete", lambda bm: bm_prisme(bm, spline(CRETE, 2, ferme=True), -X_CRETE, X_CRETE), "Chien",
              "Givre", biseau=0.0006, segs=1, angle=30)


def _quadrillage(bm):
    for k in range(6):
        p, tg = le_long(DESSUS_CRETE, 0.12 + 0.15 * k)
        n = Vector((-tg.y, tg.x))
        if n.y < 0:
            n = -n
        bm_boite_orient(bm, (0.0, p.x, p.y), (1, 0, 0), (0, tg.x, tg.y), (0, n.x, n.y), 0.0110, 0.0007, 0.0014)
    for a, b in zip(DESSUS_CRETE, DESSUS_CRETE[1:]):
        a, b = Vector(a), Vector(b)
        tg = (b - a).normalized()
        n = Vector((-tg.y, tg.x))
        if n.y < 0:
            n = -n
        m = (a + b) / 2
        bm_boite_orient(bm, (0.0, m.x, m.y), (1, 0, 0), (0, tg.x, tg.y), (0, n.x, n.y), 0.0006, (b - a).length + 0.0008,
                        0.0014)


couper(crete, _quadrillage, apres=True)
DETENTE = [(-0.0118, 0.0135), (-0.0030, 0.0135), (-0.0030, 0.0065), (-0.0044, -0.0005), (-0.0066, -0.0075),
           (-0.0094, -0.0125), (-0.0128, -0.0156), (-0.0146, -0.0160), (-0.0150, -0.0146), (-0.0130, -0.0112),
           (-0.0114, -0.0060), (-0.0108, 0.0000), (-0.0110, 0.0070)]
piece("Detente", lambda bm: bm_prisme(bm, spline(DETENTE, 2, ferme=True), -0.0029, 0.0029), "Detente", "Givre",
      biseau=0.0010, segs=1, angle=30)
rafraichir()


# ------------------------------------------------------------------ 10) CROSSE : émail vert, échine rouge, culot doré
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


def _crosse(bm):
    anneaux, av, ar = anneaux_crosse()
    rv = [[bm.verts.new(p) for p in ring] for ring in anneaux]
    N = N_CROSSE
    for r0, r1 in zip(rv, rv[1:]):
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rv[0])))
    F, Bk = av[-1], ar[-1]
    mid = (F + Bk) / 2
    d = Bk - F
    n2 = Vector((d.y, -d.x)).normalized()
    if n2.dot(mid - (av[-2] + ar[-2]) / 2) < 0:
        n2 = -n2
    pole = bm.verts.new((0.0, *(mid + n2 * 0.0018)))
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((rv[-1][i], rv[-1][j], pole))


crosse = piece("Crosse", _crosse, "Corps_Crosse", "VertF", biseau=0.0, pondere=False, vif=55)



def _culot(bm):
    """Culot doré couronné : coque 0,6 mm au-dessus du bas de la crosse, bord haut en 12 dents, rebord rentrant."""
    ext, av, ar = anneaux_crosse(gonfle=0.0006)
    inte, _, _ = anneaux_crosse()
    N = N_CROSSE
    rings = []
    k0 = K_CULOT
    # bord haut en dents : un sommet sur deux remonte vers l'anneau précédent
    haut = []
    for i in range(N):
        p = ext[k0][i]
        if i % 2 == 0:
            p = p.lerp(ext[k0 - 1][i], 0.55)
        haut.append(p)
    rings.append([bm.verts.new(p) for p in haut])
    for k in range(k0 + 1, K_CROSSE + 1):
        rings.append([bm.verts.new(p) for p in ext[k]])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    F, Bk = av[-1], ar[-1]
    mid = (F + Bk) / 2
    d = Bk - F
    n2 = Vector((d.y, -d.x)).normalized()
    if n2.dot(mid - (av[-2] + ar[-2]) / 2) < 0:
        n2 = -n2
    pole = bm.verts.new((0.0, *(mid + n2 * 0.0026)))
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((rings[-1][i], rings[-1][j], pole))
    # rebord : du bord haut vers la surface de la crosse (ferme la coque)
    bord_in = []
    for i in range(N):
        p = inte[k0][i]
        if i % 2 == 0:
            p = p.lerp(inte[k0 - 1][i], 0.55)
        bord_in.append(bm.verts.new(p))
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((bord_in[i], bord_in[j], rings[0][j], rings[0][i]))


piece("Culot", _culot, "Corps_Crosse", "Or", vif=60)


def bas_crosse():
    _, av, ar = anneaux_crosse()
    F, Bk = av[-1], ar[-1]
    mid = (F + Bk) / 2
    d = Bk - F
    n2 = Vector((d.y, -d.x)).normalized()
    if n2.dot(mid - (av[-2] + ar[-2]) / 2) < 0:
        n2 = -n2
    return Vector((0.0, *(mid + n2 * 0.0026))), Vector((0.0, n2.x, n2.y))


_pb, _nb = bas_crosse()
_oeil = _pb + _nb * 0.0012
piece("Oeil", lambda bm: bm_sphere(bm, 0.0019, _oeil, 8, 5), "Corps_Crosse", "Or", vif=0)


def _anneau(bm):
    """Anneau de dragonne = le crochet d'une boule de Noël (tore dans le plan Y-Z)."""
    c = _oeil + _nb * 0.0046
    tg = Vector((0.0, -_nb.z, _nb.y))
    R, r = 0.0042, 0.00085
    nu, nv = 14, 5
    rings = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        ctr = c + (_nb * math.cos(a) + tg * math.sin(a)) * R
        radial = (_nb * math.cos(a) + tg * math.sin(a))
        ring = []
        for j in range(nv):
            b = 2 * math.pi * j / nv
            ring.append(bm.verts.new(ctr + (radial * math.cos(b) + Vector((1, 0, 0)) * math.sin(b)) * r))
        rings.append(ring)
    for i in range(nu):
        A_, B_ = rings[i], rings[(i + 1) % nu]
        for j in range(nv):
            k = (j + 1) % nv
            bm.faces.new((A_[j], A_[k], B_[k], B_[j]))


piece("Anneau", _anneau, "Corps_Crosse", "Or", vif=0)


# RUBAN rouge bordé d'or sur tout le dos (Corps_Carcasse) : lit des crêtes, fendu en queue d'aronde en bas
def _ruban(bm):
    lbx = couche(bm, "bx")
    ss = []
    s = S_RUBAN0
    while s < S_RUBAN1 - 0.0062:
        ss.append(s)
        s += 0.0048
    ss += [S_RUBAN1 - 0.0055, S_RUBAN1]
    secs = []
    for idx, s in enumerate(ss):
        p, t, n = point_dos(s)
        X, E = x_ruban(s), ep_ruban(s)
        prof = [(-X, -0.0030), (-X, E * 0.55), (-X + 0.0012, E), (0.0, E), (X - 0.0012, E), (X, E * 0.55),
                (X, -0.0030), (0.0, -0.0030)]
        ring = []
        for (x, h) in prof:
            dt = -0.0042 if (idx == len(ss) - 1 and abs(x) < 1e-9) else 0.0     # queue d'aronde
            q = p + n * h + t * dt
            v = bm.verts.new((x, q.x, q.y))
            v[lbx] = abs(x) / X
            ring.append(v)
        secs.append(ring)
    m = len(secs[0])
    for A_, B_ in zip(secs, secs[1:]):
        for k in range(m):
            bm.faces.new((A_[k], A_[(k + 1) % m], B_[(k + 1) % m], B_[k]))
    bm.faces.new(list(reversed(secs[0])))
    bm.faces.new(secs[-1])


ruban = piece("Ruban", _ruban, "Corps_Carcasse", "Ruban", vif=40)
couper(ruban, lambda bm: (bm_prisme(bm, contour_balaye(CHIEN), -0.0036, 0.0036),
                          bm_prisme(bm, contour_balaye(CRETE), -0.0044, 0.0044)))


_ARBRE_CROSSE = []


def surface_crosse(y, z, cote=1.0):
    if not _ARBRE_CROSSE:
        me = crosse["o"].data
        _ARBRE_CROSSE.append(BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]))
    arbre = _ARBRE_CROSSE[0]
    hit = arbre.ray_cast(Vector((0.05 * cote, y, z)), Vector((-cote, 0.0, 0.0)))
    return hit[0].x if hit[0] is not None else 0.0175 * cote


# médaillon de houx sur le flanc gauche de la crosse
def placer_crosse(y0, z0, ang, cote=1.0):
    d = Vector((math.cos(ang), math.sin(ang)))
    p = Vector((-d.y, d.x))

    def f(u, v, w):
        q = Vector((y0, z0)) + d * u + p * v
        return Vector((surface_crosse(q.x, q.y, cote) + cote * (0.0002 + w), q.x, q.y))
    return f


BAIES_CROSSE = []
for _dy, _dz in ((0.0, 0.0), (0.0042, 0.0022), (0.0036, -0.0028)):
    _y, _z = 0.0405 + _dy, -0.0335 + _dz
    BAIES_CROSSE.append((surface_crosse(_y, _z) + 0.0018, _y, _z))
piece("Feuille_C", lambda bm: feuille(bm, placer_crosse(0.0420, -0.0310, math.radians(64)), 0.0200, 0.0098),
      "Corps_Houx", "Houx", vif=0)
piece("Feuille_D", lambda bm: feuille(bm, placer_crosse(0.0390, -0.0360, math.radians(-118)), 0.0180, 0.0090,
                                      ondule=-1.0), "Corps_Houx", "Houx", vif=0)
piece("Baies_C", lambda bm: _baies(bm, BAIES_CROSSE, 0.0024), "Corps_Houx", "Baie", vif=0)
piece("Calices_C", lambda bm: _calices(bm, BAIES_CROSSE, 0.0024, vers=lambda c: Vector((1, 0, 0))), "Corps_Houx",
      "Calice", vif=0)
vis(0.0445, -0.0560, 60, surface_crosse(0.0445, -0.0560) + 0.0002, r=0.0016, rec_cible="Corps_Crosse")
rafraichir()


# ------------------------------------------------------------------ 11) CRÊTES DE PIQUANTS (Epines_1..6)
T_PIQ = (0.0, 0.18, 0.42, 0.66, 0.85)          # anneaux le long du piquant (0 = racine, 1 = pointe)
F_PIQ = (1.0, 0.96, 0.80, 0.56, 0.30)          # rayon relatif : ogive pleine, 0,72 du rayon à mi-longueur


def piquant(bm, racine, d, L, R, qr, cotes=6):
    """Un gros piquant de hérisson « cartoon » : ogive à 6 pans, base large (cachée dans le rouleau), pointe nette.
    Attributs : qt = 0 à la racine -> 1 à la pointe (bandes du matériau), qr = aléa du piquant."""
    lt, lr = couche(bm, "qt"), couche(bm, "qr")
    u = d.cross(Vector((1.0, 0.0, 0.0)))
    if u.length < 1e-6:
        u = d.orthogonal()
    u.normalize()
    v = d.cross(u)
    rings = []
    for t, f in zip(T_PIQ, F_PIQ):
        c = racine + d * (L * t)
        ring = []
        for k in range(cotes):
            th = 2 * math.pi * k / cotes
            vv = bm.verts.new(c + (u * math.cos(th) + v * math.sin(th)) * R * f)
            vv[lt], vv[lr] = t, qr
            ring.append(vv)
        rings.append(ring)
    tip = bm.verts.new(racine + d * L)
    tip[lt], tip[lr] = 1.0, qr
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(cotes):
            j = (k + 1) % cotes
            bm.faces.new((A_[k], A_[j], B_[j], B_[k]))
    for k in range(cotes):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % cotes], tip))
    bm.faces.new(list(reversed(rings[0])))


def direction_piquant(r, theta, ecart):
    th, sp = math.radians(theta), math.radians(ecart)
    return Vector((r["cote"] * math.sin(sp), math.cos(sp) * math.cos(th), math.cos(sp) * math.sin(th))).normalized()


def _crete(bm, r, graine):
    rnd = random.Random(graine)
    lt, lr = couche(bm, "qt"), couche(bm, "qr")
    a, sg, rr = r["axe"], r["cote"], r["rr"]
    for g in r["groupes"]:
        # rouleau brun (le « dos » du hérisson) : coaxial, il tourne sur lui-même
        x0, x1 = g["x"]
        prof = [(x0, 0.0), (x0, rr * 0.62), (x0 + 0.0004, rr * 0.93), (x0 + 0.0009, rr), (x1 - 0.0009, rr),
                (x1 - 0.0004, rr * 0.93), (x1, rr * 0.62), (x1, 0.0)]
        av = len(bm.verts)
        bm_rev_axe(bm, prof, 8, (0.0, a.y, a.z), (sg, 0.0, 0.0))
        bm.verts.ensure_lookup_table()
        for v in bm.verts[av:]:
            v[lt], v[lr] = 0.02, 0.5
        for (x, th, sp, L, R) in g["piq"]:
            d = direction_piquant(r, th + rnd.uniform(-1.5, 1.5), sp)
            piquant(bm, Vector((sg * x, a.y, a.z)), d, L * rnd.uniform(0.97, 1.03), R, rnd.random())


def _bouchons(bm, r):
    """Tête d'épingle dorée au bout extérieur des rouleaux de l'éventail (coaxiale : elle tourne sur place)."""
    a, sg, rr = r["axe"], r["cote"], r["rr"]
    for g in r["groupes"]:
        if g["x"] is X_O:
            bm_rev_axe(bm, [(0.0, 0.0), (0.0, rr * 0.66), (0.0005, rr * 0.58), (0.0010, rr * 0.34), (0.0013, 0.0)],
                       8, (sg * g["x"][1], a.y, a.z), (sg, 0.0, 0.0))


for _i, _r in enumerate(RANGS_EPINES):
    nom = "Epines_%d" % (_i + 1)
    piece("Crete", lambda bm, r=_r, i=_i: _crete(bm, r, 101 + i), nom, "Piquant", vif=0, pondere=False)
    if any(g["x"] is X_O for g in _r["groupes"]):
        piece("Bouchons", lambda bm, r=_r: _bouchons(bm, r), nom, "Or", vif=60)
rafraichir()

# =================================================================== FIGER + REPÈRES
FINAUX, DETAIL = figer()
print("géométrie figée (%.1f s)" % (time.time() - T0))
B["marqueur"]("Prise", tuple(PRISE))
B["marqueur"]("Haut", (0.0, 0.028, 0.106))
B["marqueur"]("Bout", (0.0, -0.235, ZB))
B["marqueur"]("Centre", (0.0, YC, ZC))
B["marqueur"]("Visee", (0.0, 0.0120, VISEE_Z))
B["marqueur"]("AxeChien", tuple(AXE_CHIEN))
B["marqueur"]("AxeDetente", tuple(AXE_DETENTE))
B["marqueur"]("AxeGrue", tuple(AXE_GRUE))
for _i, _r in enumerate(RANGS_EPINES):
    B["marqueur"]("AxeEpines_%d" % (_i + 1), tuple(_r["axe"]))
objs = B["objets"]()


def arbre(liste, mats=None):
    verts, polys = [], []
    for o in liste:
        mw = o.matrix_world
        i0 = len(verts)
        verts += [mw @ v.co for v in o.data.vertices]
        polys += [tuple(i0 + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0)


def composantes(me):
    parent = list(range(len(me.vertices)))

    def trouver(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for e in me.edges:
        a, b = trouver(e.vertices[0]), trouver(e.vertices[1])
        if a != b:
            parent[a] = b
    comp = {}
    for i in range(len(me.vertices)):
        comp.setdefault(trouver(i), []).append(i)
    return list(comp.values())


def bras_jeu(objs):
    """Bras du jeu (Bras.fbx) posé EXACTEMENT comme dans B["rendu_jeu"] (repère de la main collé à l'arme, le même
    en hanche et en ADS). Renvoie l'arbre BVH de la peau (coordonnées de l'arme), ou None en direct / sans fichier."""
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


ARBRE_BRAS = bras_jeu(objs)
ANGLE_NEG = 3.0                       # le jeu peut coucher les crêtes jusqu'à -5 % de « dressé » (~ -2,5°)


def ajuster_repos(objs, pas=0.5, max_deg=25.0):
    """Au repos, chaque piquant doit flotter au-dessus du dos (laque, ruban, chien abattu ou armé, autres crêtes,
    bras du jeu), et encore à -3° : un piquant qui touche est relevé autour de l'axe de SA crête (même rotation que
    l'animation, donc il reste accroché à son rouleau) par pas de 0,5° jusqu'à ne plus rien toucher."""
    lignes = []
    for i, r in enumerate(RANGS_EPINES):
        o = objs["Epines_%d" % (i + 1)]
        me = o.data
        qt = me.attributes.get("qt")
        vals = [0.0] * len(me.vertices)
        if qt is not None:
            qt.data.foreach_get("value", vals)
        fixes = [x for b, x in objs.items() if x.type == "MESH" and not b.startswith("Marqueur") and x is not o]
        arbres = [ARBRE_BRAS] if ARBRE_BRAS else []
        for ch in (0.0, 0.42):
            rem = B["poser"](objs, chien=ch)
            arbres.append(arbre(fixes))
            rem()
        releves = []
        for comp in composantes(me):
            if max(vals[k] for k in comp) < 0.5:
                continue                                   # rouleau ou épingle
            ens = set(comp)
            polys = [tuple(pl.vertices) for pl in me.polygons if pl.vertices[0] in ens]
            co0 = {k: me.vertices[k].co.copy() for k in comp}
            idx = {k: j for j, k in enumerate(comp)}
            faces = [tuple(idx[v] for v in pl) for pl in polys]

            def touche(angle):
                M = Matrix.Translation(r["axe"]) @ Matrix.Rotation(math.radians(angle), 4, "X") @ Matrix.Translation(-r["axe"])
                t = BVHTree.FromPolygons([M @ co0[k] for k in comp], faces, epsilon=0.0)
                return any(t.overlap(x) for x in arbres)
            a = 0.0
            while (touche(a) or touche(a - ANGLE_NEG)) and a < max_deg:
                a += pas
            if a > 0:
                M = Matrix.Translation(r["axe"]) @ Matrix.Rotation(math.radians(a), 4, "X") @ Matrix.Translation(-r["axe"])
                for k in comp:
                    me.vertices[k].co = M @ co0[k]
                releves.append(a)
        me.update()
        lignes.append("   Epines_%d : %d piquant(s) relevé(s) au repos%s" % (
            i + 1, len(releves), (" (de %.1f à %.1f°)" % (min(releves), max(releves))) if releves else ""))
    return lignes


AJUSTEMENTS = ajuster_repos(objs)
print("\n".join(AJUSTEMENTS))

# =================================================================== CONTRÔLES
CARTOUCHES = tuple("Barillet_Cartouche_%d" % i for i in range(1, 7))
AMPOULES = tuple("Ampoule_%d" % i for i in range(1, 7))
N_EPINES = len(RANGS_EPINES)
PREFIXES = ("Corps_", "Barillet", "Grue", "Chien", "Detente", "Epines_", "Ampoule_")


def textures_hq(objs):
    """Pièces de l'atlas : tout sauf les repères et les ampoules (couleur unie)."""
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and not b.startswith("Ampoule_")]


def verifier_hq(objs, uv=False):
    """Contrôle du contrat Hollyquill (réécrit : B["verifier"] ne connaît ni Epines_ ni Ampoule_ ni le budget
    12 000-20 000)."""
    err = []
    pieces = {b: o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")}
    oblig = ("Barillet", "Grue", "Chien", "Detente", "Corps_Etoile", "Corps_Guirlande") + CARTOUCHES + AMPOULES
    for b in oblig:
        if b not in pieces:
            err.append("pièce obligatoire absente : " + b)
    ep = sorted(b for b in pieces if b.startswith("Epines_"))
    if not (3 <= len(ep) <= 6):
        err.append("il faut 3 à 6 crêtes Epines_ (trouvé %d)" % len(ep))
    for i in range(1, len(ep) + 1):
        if "Epines_%d" % i not in pieces:
            err.append("crêtes non numérotées 1..N : Epines_%d manque" % i)
        if "Marqueur_AxeEpines_%d" % i not in objs:
            err.append("repère absent : Marqueur_AxeEpines_%d" % i)
    if not any(b.startswith("Corps_") for b in pieces):
        err.append("aucune pièce Corps_")
    for b in pieces:
        if not b.startswith(PREFIXES):
            err.append("nom de pièce hors contrat : " + b)
        for x in B["INTERDITS"]:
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
    for nom in B["REPERES_NOUVEAUX"]:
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
        if b.startswith("Ampoule_"):
            if len(o.data.materials) != 1:
                err.append("%s : une ampoule = UN matériau uni" % b)
        elif uv and not o.data.uv_layers:
            err.append("%s : pas d'UV" % b)
    print("VERIFICATION : %d erreur(s), %d triangles" % (len(err), tot))
    for e in err:
        print("  - " + e)
    return err


def tourner_crete(o, r, angle):
    a = r["axe"]
    M = Matrix.Translation(a) @ Matrix.Rotation(angle, 4, "X") @ Matrix.Translation(-a)
    o.matrix_world = M @ o.matrix_world


def poser_cretes(objs, angles):
    """Hérisse les crêtes (angles en radians, un par crête). Renvoie une fonction qui remet tout en place."""
    sauve = {}
    for i, r in enumerate(RANGS_EPINES):
        o = objs["Epines_%d" % (i + 1)]
        sauve[o.name] = o.matrix_world.copy()
        if angles[i]:
            tourner_crete(o, r, angles[i])

    def remettre():
        for i in range(len(RANGS_EPINES)):
            o = objs["Epines_%d" % (i + 1)]
            o.matrix_world = sauve[o.name]
    return remettre


def autres(objs, sauf):
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and o not in sauf]


def bvh_crete(o, r, angle_deg, mw=None):
    """Arbre BVH de la crête tournée de angle_deg autour de son axe (sans toucher à l'objet)."""
    M = (Matrix.Translation(r["axe"]) @ Matrix.Rotation(math.radians(angle_deg), 4, "X") @
         Matrix.Translation(-r["axe"]) @ (mw or o.matrix_world))
    return BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons],
                                epsilon=0.0)


def angle_max_crete(objs, i, pas=1.0, max_deg=120.0):
    """Angle (deg, positif) au-delà duquel la crête i touche quelque chose : le reste de l'arme au repos (chien
    armé puis abattu) et le bras du jeu. Part de -3° (le jeu couche un peu les crêtes). Renvoie (angle, ce qui
    touche)."""
    o = objs["Epines_%d" % (i + 1)]
    r = RANGS_EPINES[i]
    resultat = (max_deg, "rien jusqu'à %d°" % max_deg)
    for chien in (0.42, 0.0):
        rem_chien = B["poser"](objs, chien=chien)
        fixes = autres(objs, [o])
        t_fixes = {b: arbre([x]) for b, x in objs.items() if x in fixes}
        if ARBRE_BRAS:
            t_fixes["BRAS DU JEU"] = ARBRE_BRAS
        mw = o.matrix_world.copy()
        a = -ANGLE_NEG
        while a <= resultat[0] + 1e-6:
            tc = bvh_crete(o, r, a, mw)
            touche = [b for b, t in t_fixes.items() if tc.overlap(t)]
            if touche:
                resultat = (max(-ANGLE_NEG, a - pas), ", ".join(sorted(touche)) + (" (chien abattu)" if chien == 0 else ""))
                break
            a += pas
        rem_chien()
    return resultat


def marge_bras(objs, i, angles):
    """Plus petite distance (m) entre la crête i (aux angles donnés) et la peau du bras du jeu."""
    if not ARBRE_BRAS:
        return None
    o = objs["Epines_%d" % (i + 1)]
    r = RANGS_EPINES[i]
    m = 1.0
    for a in angles:
        M = (Matrix.Translation(r["axe"]) @ Matrix.Rotation(math.radians(a), 4, "X") @ Matrix.Translation(-r["axe"]) @
             o.matrix_world)
        for v in o.data.vertices:
            h = ARBRE_BRAS.find_nearest(M @ v.co)
            if h[0] is not None:
                m = min(m, h[3])
    return m


def z_min_crete(objs, i, angles):
    o = objs["Epines_%d" % (i + 1)]
    r = RANGS_EPINES[i]
    z = 1.0
    for a in angles:
        M = (Matrix.Translation(r["axe"]) @ Matrix.Rotation(math.radians(a), 4, "X") @ Matrix.Translation(-r["axe"]) @
             o.matrix_world)
        z = min(z, min((M @ v.co).z for v in o.data.vertices))
    return z


def paires_cretes(objs, infos, pas=5.0):
    """Toutes les combinaisons d'angles de deux crêtes (de -3° à leur angle maxi, par pas de 5°, + dressé et maxi) :
    renvoie le nombre de combinaisons où elles se touchent, par paire."""
    grilles = []
    for i, x in enumerate(infos):
        o = objs["Epines_%d" % (i + 1)]
        r = RANGS_EPINES[i]
        angs = {-ANGLE_NEG, 0.0, x["dresse"], x["amax"]}
        a = pas
        while a < x["amax"]:
            angs.add(a)
            a += pas
        mw = o.matrix_world.copy()
        grilles.append([(b, bvh_crete(o, r, b, mw)) for b in sorted(angs)])
    lignes, total = [], 0
    for i in range(len(infos)):
        for j in range(i + 1, len(infos)):
            n = sum(1 for _, ti in grilles[i] for _, tj in grilles[j] if ti.overlap(tj))
            total += n
            if n:
                lignes.append("  Epines_%d x Epines_%d : %d combinaison(s) d'angles sur %d se touchent" % (
                    i + 1, j + 1, n, len(grilles[i]) * len(grilles[j])))
    lignes.insert(0, "  toutes les paires de crêtes, toutes les combinaisons d'angles (-3° .. maxi, pas de %.0f°) : %s" % (
        pas, "OK" if total == 0 else "%d contact(s)" % total))
    return lignes, total


def elevation_ads_max(o):
    """Plus grande élévation (rad) d'un sommet de la pièce vue depuis la caméra de visée du jeu."""
    mw = o.matrix_world
    m = -1.0
    for v in o.data.vertices:
        p = mw @ v.co
        m = max(m, (p.z - CAM_ADS.z) / max(1e-6, CAM_ADS.y - p.y))
    return m


def limite_ads(objs, i, max_deg=90.0):
    o = objs["Epines_%d" % (i + 1)]
    r = RANGS_EPINES[i]
    sauve = o.matrix_world.copy()
    lim = 0.0
    a = 0.0
    while a <= max_deg:
        o.matrix_world = sauve
        tourner_crete(o, r, math.radians(a))
        if elevation_ads_max(o) > ELEV_MAX_ADS:
            break
        lim = a
        a += 1.0
    o.matrix_world = sauve
    return lim


def collisions_jeu(objs, angles_dresses):
    """Poses du jeu (chien, détente, barillet tourné, ouverture) contre les pièces fixes, crêtes couchées puis
    hérissées : nombre de paires de triangles qui se coupent."""
    lignes = []
    barils, grue, chiens, detentes = B["pieces_animees"](objs)
    poses = [("chien armé 24°", dict(chien=0.42), chiens), ("chien abattu", {}, chiens),
             ("détente tirée 26°", dict(detente=0.45), detentes)]
    for a in (0, 15, 30, 45, 60):
        poses.append(("barillet tourné %d°" % a, dict(chien=0.42, barillet=math.radians(a)), barils + grue))
    for a in range(10, 81, 10):
        poses.append(("ouverture %d°" % a, dict(chien=0.42, ouverture=math.radians(a)), barils + grue))
    for etat, angles in (("crêtes couchées", [0.0] * N_EPINES), ("crêtes hérissées", angles_dresses)):
        rem_c = poser_cretes(objs, angles)
        for nom, kw, mobiles in poses:
            rem = B["poser"](objs, **kw)
            fixes = [o for o in autres(objs, mobiles)]
            n = len(arbre(fixes).overlap(arbre(mobiles)))
            rem()
            lignes.append("  %-17s %-22s %s" % (etat, nom, "OK" if n == 0 else "%d paires de triangles se coupent" % n))
        rem_c()
    # toutes les crêtes hérissées ensemble : entre elles et contre le reste (chien armé puis abattu)
    rem_c = poser_cretes(objs, angles_dresses)
    for ch in (0.42, 0.0):
        rem = B["poser"](objs, chien=ch)
        cretes = [objs["Epines_%d" % (i + 1)] for i in range(N_EPINES)]
        n = 0
        for c in cretes:
            n += len(arbre([c]).overlap(arbre(autres(objs, [c]))))
        rem()
        lignes.append("  %-17s %-22s %s" % ("crêtes hérissées", "chien " + ("armé" if ch else "abattu") + ", entre elles",
                                            "OK" if n == 0 else "%d paires" % n))
    rem_c()
    return lignes


def compter_detail(objs):
    t = B["compter"](objs, afficher=False)
    return t, sum(t.values())


def controles(objs, uv=False):
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        print("=== Sheriff « Hollyquill » : triangles par pièce ===")
        B["compter"](objs)
        print("\n=== Détail par sous-pièce ===")
        for (g, n), t in sorted(DETAIL.items(), key=lambda kv: (kv[0][0], -kv[1])):
            print("   %-22s %-14s %6d" % (g, n, t))
        print("\n=== verifier_hq(objs, uv=%s) (contrat Hollyquill ; budget %d-%d) ===" % (uv, BUDGET[0], BUDGET[1]))
        err = verifier_hq(objs, uv=uv)
    texte = tampon.getvalue()
    print(texte)
    return err, texte


ERR, RAPPORT = controles(objs)


ANGLE_VISE = 50.0


def etude_cretes(objs):
    """Pour chaque crête : angle maxi sans collision (arme + bras du jeu), limite de la visée ADS, angle maxi publié
    = le plus petit des deux (le jeu ne dépasse jamais cet angle), angle « dressé » proposé, garde au bras."""
    infos = []
    for i, r in enumerate(RANGS_EPINES):
        acoll, quoi = angle_max_crete(objs, i)
        lads = limite_ads(objs, i, max_deg=min(90.0, acoll))
        amax = min(acoll, lads)
        dresse = max(0.0, min(ANGLE_VISE, amax - 8.0))
        marge = marge_bras(objs, i, (-ANGLE_NEG, 0.0, dresse, amax))
        zmin = z_min_crete(objs, i, (-ANGLE_NEG, 0.0, dresse, amax))
        infos.append(dict(nom="Epines_%d" % (i + 1), axe=[round(c, 5) for c in r["axe"]], amax=amax, acoll=acoll,
                          quoi=quoi, lads=lads, dresse=dresse, marge=marge, zmin=zmin, rangee=r["rangee"],
                          cote="gauche" if r["cote"] > 0 else "droite"))
    return infos


if os.environ.get("HQ_SANS_ETUDE") != "1":
    t0 = time.time()
    INFOS_EPINES = etude_cretes(objs)
    ANGLES = [math.radians(x["dresse"]) for x in INFOS_EPINES]
    COLL_RAPPORT = collisions_jeu(objs, ANGLES)
    PAIRES, N_PAIRES = paires_cretes(objs, INFOS_EPINES)
    lignes = ["", "=== Crêtes : dressé proposé, maxi publié = min(collision, visée ADS), garde au bras du jeu ==="]
    for x in INFOS_EPINES:
        lignes.append("   %-9s %-6s %-6s axe (%+.4f, %.4f, %.4f)  dressé %+5.1f°  maxi %+5.1f°  (collision %+5.1f° : %s ;"
                      " limite ADS %+5.1f°)  bras : %s, z mini %.1f mm" % (
                          x["nom"], x["rangee"], x["cote"], x["axe"][0], x["axe"][1], x["axe"][2], x["dresse"],
                          x["amax"], x["acoll"], x["quoi"], x["lads"],
                          ("garde %.1f mm" % (x["marge"] * 1000)) if x["marge"] is not None else "non vérifié",
                          x["zmin"] * 1000))
    lignes += ["", "=== Crêtes entre elles ==="] + PAIRES
    lignes += ["", "=== Collisions des pièces animées (arbres BVH, poses du jeu) ==="] + COLL_RAPPORT
    RAPPORT += "\n".join(lignes) + "\n"
    print("\n".join(lignes))
    print("étude des crêtes : %.1f s" % (time.time() - t0))
else:
    INFOS_EPINES = [dict(nom="Epines_%d" % (i + 1), axe=list(r["axe"]), amax=0, quoi="", lads=0, dresse=55.0)
                    for i, r in enumerate(RANGS_EPINES)]
    ANGLES = [math.radians(55.0)] * N_EPINES


# =================================================================== UV, BAKE, RENDUS, EXPORT
def uv_atlas_hq(objs, angle=72, marge=0.0025):
    tex = textures_hq(objs)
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
    # bord de l'image libre (la marge de cuisson ne déborde pas de l'image)
    for o in tex:
        for d in o.data.uv_layers.active.data:
            d.uv = (0.5 + (d.uv[0] - 0.5) * 0.99, 0.5 + (d.uv[1] - 0.5) * 0.99)


def facteur_ilot(o, mats):
    """Échelle de texels d'un îlot UV : piquants (simple dégradé) et âmes sombres en basse définition."""
    if o.name.startswith("Epines_"):
        return 0.55
    if o.name.startswith("Barillet_Cartouche_"):
        return 0.50
    if mats and all(m == "HQ_Ame" for m in mats):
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
            if k >= 0.999:
                continue
            lps = [l for f in faces for l in f.loops]
            c = sum((l[uv].uv for l in lps), Vector((0.0, 0.0))) / len(lps)
            for l in lps:
                l[uv].uv = c + (l[uv].uv - c) * k
            total += 1
        bm.to_mesh(me)
        bm.free()
    print("atlas : %d îlots réduits (piquants, âmes, cartouches)" % total)


def neutraliser_uv(objs):
    """(repris de Service) faces d'aire nulle et UV qui se chevauchent : UV ramenés sur une voisine saine."""
    tris, voisins = [], {}
    for o in textures_hq(objs):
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


def appliquer_cuit_hq(objs):
    m = CS["mat_cuit"]("HQ_Cuit", D, ID)
    for o in textures_hq(objs):
        o.data.materials.clear()
        o.data.materials.append(m)


def nettoyer_attributs(objs):
    for o in objs.values():
        if o.type != "MESH":
            continue
        for nom in ("qt", "qr", "hv", "cu", "cc", "cs", "bx"):
            a = o.data.attributes.get(nom)
            if a is not None:
                o.data.attributes.remove(a)


def renommer(src, dst):
    if os.path.exists(dst):
        os.remove(dst)
    os.replace(src, dst)


PLAN_DOS = dict(dir=(1.0, 0.62, 0.52), lens=85, cadre=0.95)    # 3/4 arrière gauche, en hauteur : le dos du hérisson


def rendu_vitrine_hq(objs, dossier, prefixe, plans, echantillons=96, chien=0.42):
    """Comme B["rendu_vitrine"] (studio de la skill blender-armes), avec en plus le plan « dos »."""
    G = {"__name__": "studio"}
    exec(compile(open(B["STUDIO"], encoding="utf-8").read(), B["STUDIO"], "exec"), G)
    G["PLANS"]["dos"] = PLAN_DOS
    remettre = B["poser"](objs, chien=chien)
    arme = B["textures"](objs)
    G["studio"](cibles=[o.name for o in arme], ambiance="studio")
    G["rendre"](dossier, plans=list(plans), echantillons=echantillons, prefixe=prefixe,
                vise_detail=tuple(B["pos"](objs["Marqueur_Centre"])))
    G["demonter"]()
    remettre()


def rendus_herisses(objs, dossier, echantillons_jeu=64, echantillons_vitrine=96, vitrine=True, ads=False):
    if vitrine:
        rendu_vitrine_hq(objs, dossier, "vitrine", ("dos",), echantillons_vitrine)
    rem = poser_cretes(objs, ANGLES)
    B["rendu_jeu"](objs, os.path.join(dossier, "vue_jeu_herisse.png"), echantillons=echantillons_jeu)
    if ads:
        B["rendu_jeu"](objs, os.path.join(dossier, "vue_ads_herisse.png"), mode="ads", echantillons=echantillons_jeu)
    if vitrine:
        rendu_vitrine_hq(objs, dossier, "vitrine_herisse", ("dos",), echantillons_vitrine)
        renommer(os.path.join(dossier, "vitrine_herisse_dos.png"), os.path.join(dossier, "vitrine_herisse.png"))
    rem()


def fiche(objs):
    ep = []
    for x in INFOS_EPINES:
        ep.append({"nom": x["nom"], "axe": [round(c, 5) for c in x["axe"]], "angle_dresse_deg": round(x["dresse"], 1),
                   "angle_max_sans_collision_deg": round(x["amax"], 1)})
    amp = []
    for i in range(6):
        o = objs["Ampoule_%d" % (i + 1)]
        amp.append({"nom": "Ampoule_%d" % (i + 1), "couleur": list(COULEURS_AMPOULES[i]),
                    "position": [round(c, 5) for c in B["pos"](o)]})
    return {"id": ID, "nom": "Hollyquill", "modele": "SheriffMesh_Hollyquill",
            "corps": [190, 28, 42], "crosse": [28, 108, 66], "detail": list(OR), "accent": [238, 246, 255],
            "epines": ep, "ampoules": amp,
            "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                         "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png"}}


if EN_DIRECT:
    B["montrer"](Vector((0.0, -0.07, 0.0)), 0.55)
    rafraichir()
elif ETAPES == "geo":
    pass
elif ETAPES == "apercu":
    d = APERCU_DIR
    ech = int(os.environ.get("HQ_ECH", "24"))
    plans = os.environ.get("HQ_PLANS", "jeu,ads,hero,profil,herisse").split(",")
    if "jeu" in plans:
        B["rendu_jeu"](objs, os.path.join(d, "vue_jeu.png"), echantillons=ech)
    if "ads" in plans:
        B["rendu_jeu"](objs, os.path.join(d, "vue_ads.png"), mode="ads", echantillons=ech)
    vit = tuple(p for p in ("hero", "profil", "detail") if p in plans)
    if vit:
        B["rendu_vitrine"](objs, d, plans=vit, echantillons=ech)
    if "herisse" in plans:
        rendus_herisses(objs, d, ech, ech, vitrine=True, ads=True)
    if "meca" in plans:
        B["rendu_planche_mecanique"](objs, d, echantillons=10)
    print("APERCU : %s (%.1f s)" % (d, time.time() - T0))
else:
    assert not ERR, "le modèle ne respecte pas le contrat (voir VERIFICATION)"
    uv_atlas_hq(objs)
    neutraliser_uv(objs)
    ERR, RAPPORT_UV = controles(objs, uv=True)
    assert not ERR
    CS["cuire"](objs, D, ID, res=2048, cibles=textures_hq(objs))
    appliquer_cuit_hq(objs)
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu.png"))
    B["rendu_jeu"](objs, os.path.join(REN, "vue_ads.png"), mode="ads")
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu_sombre.png"), ciel=(0.16, 0.18, 0.24), soleil=1.6)
    B["rendu_planche_mecanique"](objs, REN)
    B["rendu_vitrine"](objs, REN)
    rendus_herisses(objs, REN, ads=True)
    nettoyer_attributs(objs)
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write("SIX SHOTS — Sheriff « Hollyquill » : triangles, vérification du contrat, crêtes, collisions\n\n")
        # le tableau commun affiche le budget des skins de base : on y remet celui du Hollyquill
        f.write(re.sub(r"\(budget \d+-\d+\)", "(budget %d-%d)" % BUDGET, RAPPORT_UV))
        f.write(RAPPORT[RAPPORT.find("\n=== Crêtes"):] if "=== Crêtes" in RAPPORT else "")
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche(objs), f, ensure_ascii=False, indent=2)
    print("HOLLYQUILL : livrables écrits dans %s (%.0f s)" % (D, time.time() - T0))
