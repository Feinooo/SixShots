# -*- coding: utf-8 -*-
"""
SIX SHOTS — skin de base « Service » du Sheriff (revolver de DÉPART, prix 0) — 2026-12-10.
Contrat : docs/skins_basiques/CONTRAT_MODELE.md (axes, repères, noms, budget, textures, livrables).

Intention : le revolver de service le plus sobre et le plus « revolver classique », celui avec lequel tout le
monde apparaît. Acier bronzé bleu-noir satiné (lisible en jeu : base bleu-gris ~90/255, rugosité ≥ 0,36),
canon ROND EFFILÉ coiffé d'une fine bande de visée pleine et d'un guidon en rampe, tige d'éjection APPARENTE
sous le canon tenue par un petit tenon, carcasse moyenne aux arêtes adoucies, cran de mire creusé à l'arrière
du pont, barillet à cannelures courtes, pontet rond, chien à crête quadrillée, crosse ARRONDIE (« round butt »)
en polymère noir finement quadrillé. Pas de texte, pas de logo.

Lancer :
  en direct (Blender du user, MCP) :
      p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\skins_basiques\\Service\\build_service.py"
      exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
      -> scène « Skin_Service » (aperçu, rien n'est sauvegardé)
  headless (UV, bake, rendus, export) :
      "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
      SERVICE_ETAPES=apercu (+ SERVICE_APERCU_DIR=<dossier>) : géométrie + rendus rapides seulement.

Convention : mètres, X = flanc GAUCHE vu en jeu (le barillet sort de ce côté), -Y = avant, Z = haut.
"""
import os
import sys
import io
import json
import math
import contextlib
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_tri_2d

P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), B)

ID = "Service"
D = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\Service"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("SERVICE_ETAPES", "tout")
APERCU_DIR = os.environ.get("SERVICE_APERCU_DIR", "")

COLL = B["preparer"](ID)
SCENE = B["SCENE"]
lin = lambda c: tuple(B["srgb"](c)[:3])          # sRGB 0-255 -> linéaire


def ctx(**kw):
    """Contexte des opérateurs (en direct : la fenêtre du user, sur NOTRE scène)."""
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
ZB = 0.060                         # axe du canon = chambre du haut
R_CYL = 0.0215                     # rayon du barillet (Ø 43 mm)
OFF_CH = 0.0135                    # rayon du cercle des chambres
ZC = ZB - OFF_CH                   # 0.0465 : axe du barillet
CY0, CY1 = -0.0425, 0.0055         # face avant / face arrière du barillet (48 mm)
YC = (CY0 + CY1) / 2.0             # -0.0185
R_CH = 0.0047                      # rayon des chambres
DEMI = 0.0135                      # demi-épaisseur de la carcasse (le barillet déborde de 8 mm de chaque côté)
Z_PONT = 0.0850                    # dessus du pont (top strap)
VISEE_Z = 0.0942                   # Marqueur_Visee (caméra de visée)
Z_CRAN = 0.0910                    # fond du cran de mire (3,2 mm sous la caméra : on voit bien le guidon dans le cran)
Z_GUIDON = 0.0948                  # sommet du guidon (0,6 mm au-dessus : il ne disparaît pas « par la tranche »)
X_CRAN = 0.0040                    # demi-largeur du cran (8 mm) ; guidon : 4,8 mm de large
Y_AR_CANON, Y_BOUCHE = -0.0500, -0.2375
R_ARRIERE, R_BOUCHE = 0.0090, 0.0076            # canon rond effilé
Z_BANDE_AR, Z_BANDE_AV = 0.0838, 0.0815         # dessus de la bande de visée (s'effile vers la bouche)
R_TIGE, R_TETE = 0.0022, 0.0029                 # tige d'éjection et sa tête moletée
Y_TETE0, Y_TETE1 = -0.1010, -0.1085
PRISE = Vector((0.0, 0.028, -0.014))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DETENTE = Vector((0.0, -0.0075, 0.0115))
AXE_GRUE = Vector((0.0100, -0.0480, 0.0135))    # sous le barillet, flanc gauche (dx 10 mm, dz 33 mm) : charnière
                                                 # cachée dans la carcasse, barillet bien dégagé une fois ouvert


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

    def bruit(self, vec, echelle, detail=3.0, rugo=0.5):
        nz = self.nd("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = echelle
        nz.inputs["Detail"].default_value = detail
        nz.inputs["Roughness"].default_value = rugo
        self.l.new(vec, nz.inputs["Vector"])
        return nz.outputs["Fac"]

    def plage(self, v, a, b, c, d):
        """v : [a, b] -> [c, d] (borné) ; c et d peuvent être des sorties de nœud (= interpolation)."""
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
        """couleur = ca -> cb selon f (ca, cb : triplets linéaires ou listes de 3 sorties)."""
        return [self.plage(f, 0.0, 1.0, ca[i], cb[i]) for i in range(3)]

    def bosse(self, hauteur, force, distance):
        bp = self.nd("ShaderNodeBump")
        bp.inputs["Strength"].default_value = force
        bp.inputs["Distance"].default_value = distance
        self.l.new(hauteur, bp.inputs["Height"])
        self.l.new(bp.outputs["Normal"], self.b.inputs["Normal"])

    def geo(self, sortie):
        return self.nd("ShaderNodeNewGeometry").outputs[sortie]


def masque_arete(g, distance=0.0012, a=0.975, b=0.86):
    """Arêtes saillantes : occlusion ambiante « intérieure » (rayons lancés DANS la pièce : près d'une arête
    convexe ils ressortent vite par la face voisine). Indépendant de la densité du maillage (Pointiness faisait
    des taches sur les grands plats) et voit aussi les arêtes déjà arrondies par le biseau. 1 = arête, 0 = plat."""
    ao = g.nd("ShaderNodeAmbientOcclusion")
    ao.inside = True
    ao.only_local = True
    ao.samples = 16
    ao.inputs["Distance"].default_value = distance
    return g.plage(ao.outputs["AO"], a, b, 0.0, 1.0)


def mat_bleu():
    """Acier bronzé bleu-noir SATINÉ : bleu-gris assez clair pour ne pas sortir noir dans Roblox, brossage léger
    le long du canon, arêtes vives un peu usées (acier nu plus clair)."""
    g = Graphe("SKB_Service_Bleu")
    v = g.coords()
    nuage = g.plage(g.bruit(v, 45.0, 3.0), 0.36, 0.64, 0.0, 1.0)
    brosse = g.bruit(g.coords((700.0, 5.0, 700.0)), 1.0, 2.0)
    usure = g.op("MULTIPLY", masque_arete(g), g.plage(g.bruit(v, 170.0, 4.0), 0.36, 0.64, 0.10, 0.80))
    base = g.melange(nuage, lin((74, 84, 104)), lin((82, 92, 112)))
    g.brancher(g.couleur(g.melange(usure, base, lin((136, 144, 156)))), g.b.inputs["Base Color"])
    g.brancher(g.plage(usure, 0.0, 1.0, 0.64, 0.90), g.b.inputs["Metallic"])


    g.brancher(g.plage(usure, 0.0, 1.0, g.plage(brosse, 0.3, 0.7, 0.37, 0.46), 0.31), g.b.inputs["Roughness"])
    g.bosse(brosse, 0.03, 0.0001)
    return g.m


def mat_trempe():
    """Acier trempé gris (chien, détente, tige d'éjection, loquet) : marbrure discrète, un ton plus clair que le
    bronzé pour que la mécanique se lise."""
    g = Graphe("SKB_Service_Trempe")
    v = g.coords()
    tache = g.plage(g.bruit(v, 230.0, 3.0, 0.6), 0.30, 0.70, 0.0, 1.0)
    usure = g.op("MULTIPLY", masque_arete(g, 0.0008), 0.8)
    base = g.melange(tache, lin((112, 116, 124)), lin((142, 145, 152)))
    g.brancher(g.couleur(g.melange(usure, base, lin((184, 187, 192)))), g.b.inputs["Base Color"])
    g.brancher(g.plage(usure, 0.0, 1.0, 0.86, 0.95), g.b.inputs["Metallic"])
    g.brancher(g.plage(usure, 0.0, 1.0, g.plage(tache, 0.0, 1.0, 0.31, 0.38), 0.28), g.b.inputs["Roughness"])
    return g.m


def mat_polymere():
    """Polymère noir mat finement QUADRILLÉ (pas 1,6 mm) sur les flancs de la crosse ; bord lisse en haut, en bas
    et sur les dos (masque selon la normale)."""
    g = Graphe("SKB_Service_Polymere")
    x, y, z = g.xyz()
    k = 1.0 / 0.0016
    u = g.op("MULTIPLY", g.op("ADD", y, z), k)
    w = g.op("MULTIPLY", g.op("SUBTRACT", y, z), k)
    du = g.op("ABSOLUTE", g.op("SUBTRACT", g.op("FRACT", u), 0.5))
    dw = g.op("ABSOLUTE", g.op("SUBTRACT", g.op("FRACT", w), 0.5))
    h = g.op("MULTIPLY", g.op("SUBTRACT", 0.5, g.op("MAXIMUM", du, dw)), 2.0)        # 0 creux .. 1 sommet
    sn = g.nd("ShaderNodeSeparateXYZ")
    g.l.new(g.geo("Normal"), sn.inputs[0])
    flanc = g.plage(g.op("ABSOLUTE", sn.outputs["X"]), 0.62, 0.82, 0.0, 1.0)
    haut = g.plage(z, -0.0040, -0.0095, 0.0, 1.0)
    bas = g.plage(z, -0.0960, -0.0905, 0.0, 1.0)
    masque = g.op("MULTIPLY", g.op("MULTIPLY", flanc, haut), bas)
    relief = g.op("MULTIPLY", h, masque)
    quad = g.melange(h, lin((44, 45, 49)), lin((56, 57, 61)))
    g.brancher(g.couleur(g.melange(masque, lin((52, 53, 57)), quad)), g.b.inputs["Base Color"])
    g.brancher(0.0, g.b.inputs["Metallic"])
    g.brancher(g.plage(masque, 0.0, 1.0, 0.60, g.plage(h, 0.0, 1.0, 0.82, 0.64)), g.b.inputs["Roughness"])
    g.bosse(relief, 0.9, 0.00035)
    return g.m


def mat_laiton():
    g = Graphe("SKB_Service_Laiton")
    t = g.plage(g.bruit(g.coords(), 400.0, 2.0), 0.3, 0.7, 0.0, 1.0)
    g.brancher(g.couleur(g.melange(t, lin((186, 140, 64)), lin((210, 166, 86)))), g.b.inputs["Base Color"])
    g.brancher(1.0, g.b.inputs["Metallic"])
    g.brancher(g.plage(t, 0.0, 1.0, 0.33, 0.40), g.b.inputs["Roughness"])
    return g.m


MAT = {
    "Bleu": mat_bleu(),
    "Trempe": mat_trempe(),
    "Poly": mat_polymere(),
    "Laiton": mat_laiton(),
    "Amorce": B["mat_uni"]("SKB_Service_Amorce", (198, 190, 174), 1.0, 0.36),
    "Cuivre": B["mat_uni"]("SKB_Service_Cuivre", (192, 118, 74), 1.0, 0.38),
    "Ame": B["mat_uni"]("SKB_Service_Ame", (36, 38, 42), 0.5, 0.62),
}


# =================================================================== OUTILS GÉOMÉTRIE
def bm_prisme(bm, pts, a0, a1, axe="X"):
    """Profil 2D (u, v) extrudé de a0 à a1 le long de l'axe (X : u=y v=z ; Y : u=x v=z ; Z : u=x v=y)."""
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
    """Boîte de tailles (tx, ty, tz) le long des axes (ax, ay, az), centrée sur centre."""
    r = bmesh.ops.create_cube(bm, size=1.0)
    M = Matrix(((ax[0] * tx, ay[0] * ty, az[0] * tz, centre[0]),
                (ax[1] * tx, ay[1] * ty, az[1] * tz, centre[1]),
                (ax[2] * tx, ay[2] * ty, az[2] * tz, centre[2]),
                (0.0, 0.0, 0.0, 1.0)))
    bmesh.ops.transform(bm, matrix=M, verts=r["verts"])


def bm_cyl(bm, r, a0, a1, c2, seg=16, axe="Y", r2=None, rot=0.0):
    """Cylindre (ou cône si r2) d'axe X/Y/Z ; c2 = les deux autres coordonnées ; r à a0, r2 à a1."""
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


def bm_anneau(bm, r_in, r_out, y0, y1, c2, seg=16):
    """Tube annulaire fermé d'axe Y (gorge creusée autour d'une pièce ronde)."""
    bm_revolution(bm, [(y0, r_in), (y0, r_out), (y1, r_out), (y1, r_in)], seg, c2, axe="Y")


def bm_revolution(bm, profil, seg, centre, axe="Y"):
    """Profil FERMÉ [(a, r)] (a le long de l'axe, r > 0) tourné autour de l'axe passant par centre (2 coords)."""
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


def bm_loft(bm, sections):
    rings = [[bm.verts.new(p) for p in sec] for sec in sections]
    n = len(rings[0])
    for A, Bb in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((A[k], A[(k + 1) % n], Bb[(k + 1) % n], Bb[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def bm_capsule(bm, r, y0, y1, cx, cz, su=12, sv=8):
    """Gélule d'axe Y (cannelure à bouts ronds) de y0 à y1, centrée sur (cx, cz)."""
    res = bmesh.ops.create_uvsphere(bm, u_segments=su, v_segments=sv, radius=r)
    h = max(0.0, abs(y1 - y0) / 2.0 - r)
    ym = (y0 + y1) / 2.0
    for v in res["verts"]:
        x, y, z = v.co
        z += h if z > 0 else -h
        v.co = Vector((cx + x, ym + z, cz + y))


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
    """Bande 2D de largeur constante le long d'un chemin (pontet)."""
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
    """n points régulièrement espacés le long de la polyligne pts (2D)."""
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
    """Point et tangente (2D) à la fraction t (longueur) d'une polyligne."""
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


# ------------------------------------------------------------------ pièces, coupes, figer
PIECES = []
COUPEURS = []


def piece(nom, construire, groupe, mat, biseau=0.0, segs=2, angle=30, profil=0.5, lisse=True, pondere=True, vif=50):
    """Une sous-pièce (bmesh) -> objet avec réglages : biseau (limite par angle), normales pondérées, arêtes vives
    (> vif degrés) marquées pour garder les fonds plats. groupe = nom de la pièce finale (contrat)."""
    bm = bmesh.new()
    construire(bm)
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


def _morceaux(bm):
    """Morceaux d'un seul tenant d'un bmesh -> listes de sommets."""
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
    """Creuse la pièce (booléen EXACT). Le coupeur porte le matériau de la cible (ou mat : ex. fond sombre des
    chambres, transféré aux faces creusées). apres=True : coupe nette faite APRÈS le biseau.
    Piège (signalé par Ironclad) : deux volumes qui se chevauchent dans UN même booléen EXACT peuvent laisser une
    paroi fantôme -> les morceaux sont répartis en lots SANS chevauchement (boîtes englobantes), un booléen par lot."""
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
    """Booléens -> biseau -> booléens nets -> normales pondérées -> triangles ; puis fige et joint par pièce."""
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
        bpy.data.objects.remove(rec["o"], do_unlink=True)
    for c in COUPEURS:
        bpy.data.objects.remove(c, do_unlink=True)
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


# =================================================================== 1) CARCASSE (Corps_Carcasse)
# profil du chien (y, z), modelé ABATTU : sert aussi à tailler sa fente dans la carcasse
CHIEN = [(0.0132, 0.0700), (0.0132, 0.0480), (0.0150, 0.0385), (0.0195, 0.0325), (0.0250, 0.0318), (0.0298, 0.0350),
         (0.0320, 0.0420), (0.0335, 0.0525), (0.0378, 0.0630), (0.0440, 0.0715), (0.0500, 0.0778), (0.0540, 0.0820),
         (0.0547, 0.0853), (0.0512, 0.0875), (0.0440, 0.0870), (0.0365, 0.0848), (0.0290, 0.0812), (0.0215, 0.0770),
         (0.0160, 0.0735)]


def enveloppe(pts):
    """Enveloppe convexe 2D (chaîne monotone)."""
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


def contour_fente_chien(marge=0.0007):
    """Fente du chien = volume balayé par le chien de abattu (0) à armé (-0,42 rad autour de AxeChien), + marge.
    Le dos de la carcasse reste plein sous la crête (plus de fente noire vue de derrière)."""
    pts = []
    for k in range(6):
        t = -0.42 * k / 5
        c, s = math.cos(t), math.sin(t)
        for (y, z) in spline(CHIEN, 2, ferme=True):
            ry, rz = y - AXE_CHIEN.y, z - AXE_CHIEN.z
            yy, zz = AXE_CHIEN.y + c * ry - s * rz, AXE_CHIEN.z + s * ry + c * rz
            for k2 in range(8):
                a = math.pi * k2 / 4
                pts.append((yy + marge * math.cos(a), zz + marge * math.sin(a)))
    return enveloppe(pts)


def contour_carcasse():
    nez_haut = [(-0.0655, 0.0842), (-0.0600, 0.0848), (-0.0500, 0.0850), (-0.0260, Z_PONT)]
    # hausse fixe intégrée au pont : le pont monte en rampe douce (pas de « tour »), le cran y sera creusé
    hausse = spline([(-0.0200, 0.0852), (-0.0110, 0.0868), (-0.0030, 0.0900), (0.0040, 0.0945), (0.0090, 0.0962),
                     (0.0168, 0.0962), (0.0195, 0.0949), (0.0213, 0.0906)], 2)
    # dos de la carcasse autour du chien, qui file dans la crosse
    dos = spline([(0.0248, 0.0838), (0.0322, 0.0800), (0.0390, 0.0735), (0.0445, 0.0646), (0.0478, 0.0545),
                  (0.0492, 0.0432), (0.0495, 0.0332), (0.0493, 0.0270)], 2)
    # devant bas = face avant de la grue (y -0,0484) ; nez relevé à 0,0510 (= dessous du canon) : la tige
    # d'éjection passe dessous sans entaille, même pendant l'ouverture (sommet de la tige 0,0502 au plus haut)
    dessous = [(0.0125, 0.0025), (0.0090, 0.0060), (0.0040, 0.0075), (-0.0455, 0.0075), (-0.0476, 0.0088),
               (-0.0484, 0.0118), (-0.0484, 0.0510), (-0.0640, 0.0510), (-0.0652, 0.0580), (-0.0656, 0.0720)]
    return nez_haut + hausse + dos + dessous


carcasse = piece("Carcasse", lambda bm: bm_prisme(bm, contour_carcasse(), -DEMI, DEMI), "Corps_Carcasse", "Bleu",
                 biseau=0.0020, segs=2, angle=30)
couper(carcasse, lambda bm: (
    bm_boite(bm, (-0.05, -0.0436, 0.0240), (0.05, 0.0080, 0.0702)),        # fenêtre du barillet
    bm_boite(bm, (-0.0065, -0.0500, 0.0088), (0.05, -0.0425, 0.0525)),     # logement de la grue (ouvert à gauche)
    bm_prisme(bm, contour_fente_chien(), -0.0036, 0.0036),                 # fente du chien (volume balayé)
    bm_boite(bm, (-0.0034, -0.0135, -0.0050), (0.0034, 0.0020, 0.0165)),   # fente de la détente
))
couper(carcasse, lambda bm: (
    bm_boite(bm, (-X_CRAN, -0.0060, Z_CRAN), (X_CRAN, 0.0250, 0.1000)),    # CRAN DE MIRE (traverse toute la hausse)
    bm_boite(bm, (-0.0013, -0.0460, Z_PONT - 0.0010), (0.0013, -0.0045, 0.0950)),   # gouttière de visée sur le pont
), apres=True)

# pontet rond (bande arrondie, plus étroite que la carcasse) ; il part de sous la fenêtre, derrière la grue
GARDE = spline([(-0.0405, 0.0105), (-0.0470, 0.0030), (-0.0494, -0.0065), (-0.0455, -0.0185), (-0.0285, -0.0268),
                (-0.0080, -0.0255), (0.0062, -0.0158), (0.0118, -0.0020), (0.0128, 0.0060)], 3)
piece("Pontet", lambda bm: bm_prisme(bm, ruban(GARDE, 0.0046), -0.0036, 0.0036), "Corps_Carcasse", "Bleu",
      biseau=0.0014, segs=1, angle=30)

# loquet du barillet (flanc gauche, sous le chien), poussoir strié
LOQUET = [(0.0130, 0.0420), (0.0145, 0.0395), (0.0250, 0.0390), (0.0270, 0.0410), (0.0270, 0.0455),
          (0.0250, 0.0475), (0.0145, 0.0470), (0.0130, 0.0445)]
loquet = piece("Loquet", lambda bm: bm_prisme(bm, LOQUET, DEMI - 0.0005, DEMI + 0.0027), "Corps_Carcasse", "Trempe",
               biseau=0.0007, segs=1, angle=30)
couper(loquet, lambda bm: [bm_boite(bm, (DEMI + 0.0018, 0.0172 + 0.0024 * i, 0.0384), (DEMI + 0.0040, 0.0180 + 0.0024 * i, 0.0481))
                           for i in range(3)], apres=True)


# vis de carcasse (8 côtés, sans biseau) : flanc gauche, vues en jeu
def vis(bm_cible_rec_nom, y, z, angle, x0, r=0.0021):
    rec = piece(bm_cible_rec_nom, lambda bm: bm_cyl(bm, r, x0 - 0.0004, x0 + 0.0005, (y, z), seg=8, axe="X"),
                "Corps_Carcasse", "Bleu", biseau=0.0, vif=50)
    a = math.radians(angle)
    couper(rec, lambda bm: bm_boite_orient(bm, (x0 + 0.0006, y, z), (1, 0, 0), (0, math.cos(a), math.sin(a)),
                                           (0, -math.sin(a), math.cos(a)), 0.0008, 2.6 * r, 0.00055))
    return rec


vis("Vis", 0.0335, 0.0290, 35, DEMI)
vis("Vis", -0.0300, 0.0160, -20, DEMI)
rafraichir()


# =================================================================== 2) CANON (Corps_Canon)
def r_canon(y):
    t = (y - Y_BOUCHE) / (Y_AR_CANON - Y_BOUCHE)
    return R_BOUCHE + (R_ARRIERE - R_BOUCHE) * t


def z_bande(y):
    t = (y - Y_BOUCHE) / (Y_AR_CANON - Y_BOUCHE)
    return Z_BANDE_AV + (Z_BANDE_AR - Z_BANDE_AV) * t


def section_canon(y, n_arc=21):
    """Canon ROND + fine bande de visée pleine raccordée par des congés (section en goutte inversée)."""
    r, zr = r_canon(y), z_bande(y)
    wt, wb, th0 = 0.0023, 0.0036, math.radians(42)
    P0 = Vector((r * math.sin(th0), ZB + r * math.cos(th0)))
    t = (P0.x - wb) / math.cos(th0)
    C = Vector((wb, P0.y + t * math.sin(th0)))
    P2 = Vector((wb, C.y + 0.0016))

    def bez2(a, b, c, u):
        return a * (1 - u) ** 2 + b * 2 * u * (1 - u) + c * u * u
    conge = [bez2(P0, C, P2, u) for u in (0.75, 0.5, 0.25)]          # de P2 vers P0
    droite = [Vector((0.0015, zr - 0.0002)), Vector((wt, zr - 0.0010)), P2] + conge + [P0]
    arc = []
    for k in range(1, n_arc + 1):
        a = th0 + (2 * math.pi - 2 * th0) * k / (n_arc + 1)
        arc.append(Vector((r * math.sin(a), ZB + r * math.cos(a))))
    gauche = [Vector((-p.x, p.y)) for p in reversed(droite)]
    sec = [Vector((0.0, zr))] + droite + arc + gauche
    return [(p.x, y, p.y) for p in sec]


canon = piece("Canon", lambda bm: bm_loft(bm, [section_canon(Y_AR_CANON), section_canon(Y_BOUCHE)]),
              "Corps_Canon", "Bleu", biseau=0.0008, segs=1, angle=40)
# âme (fond sombre) + couronne chanfreinée à la bouche
couper(canon, lambda bm: (bm_cyl(bm, 0.0042, Y_BOUCHE + 0.045, Y_BOUCHE - 0.002, (0.0, ZB), seg=16),
                          bm_cyl(bm, 0.0042, Y_BOUCHE + 0.0015, Y_BOUCHE - 0.0010, (0.0, ZB), seg=16, r2=0.0067)),
       mat="Ame", apres=True)
# cône de forcement : le bout du canon dépasse de 0,4 mm dans la fenêtre, contre le barillet
piece("Cone", lambda bm: bm_cyl(bm, 0.0068, -0.0432, Y_AR_CANON, (0.0, ZB), seg=16), "Corps_Canon", "Bleu",
      biseau=0.0004, segs=1, angle=40)

# guidon EN RAMPE sur la bande (stries anti-reflet sur la pente)
Y_RAMPE0, Y_RAMPE1 = -0.1920, -0.2245
RAMPE = [(Y_RAMPE0, z_bande(Y_RAMPE0) - 0.0012), (Y_RAMPE0, z_bande(Y_RAMPE0) - 0.0001), (Y_RAMPE1, Z_GUIDON),
         (-0.2298, Z_GUIDON), (-0.2343, z_bande(-0.2343) + 0.0035), (-0.2350, z_bande(-0.2350) - 0.0010)]
rampe = piece("Guidon", lambda bm: bm_prisme(bm, RAMPE, -0.0024, 0.0024), "Corps_Canon", "Bleu",
              biseau=0.0004, segs=1, angle=35)       # 4,8 mm de large : la pointe se lit dans le cran en visée


def _stries_rampe(bm):
    a = Vector((Y_RAMPE0, z_bande(Y_RAMPE0) - 0.0001))
    b = Vector((Y_RAMPE1, Z_GUIDON))
    d = (b - a).normalized()
    nrm = Vector((-d.y, d.x)) if d.x < 0 else Vector((d.y, -d.x))
    if nrm.y < 0:
        nrm = -nrm
    for k in range(6):
        p = a.lerp(b, 0.18 + 0.13 * k)
        bm_boite_orient(bm, (0.0, p.x, p.y), (1, 0, 0), (0, d.x, d.y), (0, nrm.x, nrm.y), 0.006, 0.0006, 0.0011)


couper(rampe, _stries_rampe, apres=True)

# tenon d'éjecteur sous le canon (la tête de la tige vient s'y appuyer)
TENON = [(-0.1090, 0.0530), (-0.1090, 0.0452), (-0.1103, 0.0428), (-0.1126, 0.0418), (-0.1186, 0.0418),
         (-0.1216, 0.0440), (-0.1240, 0.0498), (-0.1248, 0.0530)]
piece("Tenon", lambda bm: bm_prisme(bm, TENON, -0.0034, 0.0034), "Corps_Canon", "Bleu", biseau=0.0010, segs=2, angle=30)
rafraichir()


# =================================================================== 3) BARILLET (+ étoile, tige d'éjection coaxiale)
def pos_ch(a, r=OFF_CH):
    return (math.sin(a) * r, ZC + math.cos(a) * r)


barillet = piece("Barillet", lambda bm: bm_cyl(bm, R_CYL, CY0, CY1, (0.0, ZC), seg=36), "Barillet", "Bleu",
                 biseau=0.0009, segs=1, angle=35)


def _cannelures(bm):
    for i in range(6):
        a = math.radians(30 + 60 * i)
        cx, cz = pos_ch(a, R_CYL + 0.0012)
        bm_capsule(bm, 0.0040, -0.0375, -0.0145, cx, cz, su=8, sv=6)            # cannelures COURTES (avant)


couper(barillet, _cannelures)
couper(barillet, lambda bm: [bm_cyl(bm, R_CH, CY0 - 0.002, CY1 + 0.002, pos_ch(math.radians(60 * i)), seg=12)
                             for i in range(6)], mat="Ame")                     # 6 chambres PERCÉES


etoile = piece("Etoile", lambda bm: bm_cyl(bm, 0.0092, CY1 - 0.0005, CY1 + 0.0008, (0.0, ZC), seg=18), "Barillet",
               "Trempe", biseau=0.0, vif=50)
couper(etoile, lambda bm: [bm_cyl(bm, 0.0051, CY1 - 0.002, CY1 + 0.002, pos_ch(math.radians(60 * i)), seg=10)
                           for i in range(6)])
piece("Moyeu", lambda bm: bm_cyl(bm, 0.0034, CY1, CY1 + 0.0015, (0.0, ZC), seg=10), "Barillet", "Trempe", vif=50)
piece("Tige", lambda bm: bm_cyl(bm, R_TIGE, CY0 + 0.002, Y_TETE0, (0.0, ZC), seg=10), "Barillet", "Trempe", vif=50)
piece("Tete", lambda bm: bm_cyl(bm, R_TETE, Y_TETE0, Y_TETE1, (0.0, ZC), seg=12), "Barillet", "Trempe",
      biseau=0.0005, segs=1, angle=40)                                           # tête lisse, chanfreinée
rafraichir()


# =================================================================== 4) CARTOUCHES (culots laiton + amorces + balles en retrait)
def _culots(bm):
    for i in range(6):
        c = pos_ch(math.radians(60 * i))
        bm_cyl(bm, 0.0052, CY1 - 0.0003, CY1 + 0.0013, c, seg=12)


def _amorces(bm):
    for i in range(6):
        c = pos_ch(math.radians(60 * i))
        bm_cyl(bm, 0.0019, CY1 + 0.0011, CY1 + 0.00145, c, seg=8)


def _balles(bm):
    # ogive simple (tronc de cône) en retrait de 3,4 mm dans la chambre : se voit barillet ouvert, de face
    for i in range(6):
        c = pos_ch(math.radians(60 * i))
        bm_cyl(bm, 0.0043, CY0 + 0.0120, CY0 + 0.0034, c, seg=8, r2=0.0015)


piece("Culots", _culots, "Barillet_Cartouches", "Laiton", vif=50)
piece("Amorces", _amorces, "Barillet_Cartouches", "Amorce", vif=50)
piece("Balles", _balles, "Barillet_Cartouches", "Cuivre", vif=50)


# =================================================================== 5) GRUE (bras devant le barillet + charnière)
X_GRUE = DEMI - 0.0002                        # face visible de la grue, 0,2 mm en retrait du flanc


def contour_grue():
    """Bras de grue vu de face (x, z) : moyeu autour de la tige, charnière, et tout le logement du flanc gauche
    rempli jusqu'au flanc (fermé, on ne voit qu'un joint). Tout point tourne vers +X/bas à l'ouverture : rien ne
    remonte au-dessus de 0,0522 (haut du logement 0,0525)."""
    p = Vector((AXE_GRUE.x, AXE_GRUE.z))
    h = Vector((0.0, ZC))
    d = (h - p).normalized()
    nrm = Vector((-d.y, d.x))                 # côté -X (intérieur)
    a_n = math.atan2(nrm.y, nrm.x) % (2 * math.pi)      # ~197°
    pts = []
    for k in range(7):                        # dessus du moyeu : de 70° (vers le flanc) à a_n en passant par le haut
        a = math.radians(70) + (a_n - math.radians(70)) * k / 6
        pts.append(h + Vector((math.cos(a), math.sin(a))) * 0.0042)
    rp = X_GRUE - p.x                         # arc sous la charnière, de a_n jusqu'au flanc (360°)
    for k in range(7):
        a = a_n + (2 * math.pi - a_n) * k / 6
        pts.append(p + Vector((math.cos(a), math.sin(a))) * rp)
    pts.append(Vector((X_GRUE, 0.0510)))      # remonte le long du flanc
    return [(q.x, q.y) for q in pts]


bras = piece("Grue", lambda bm: bm_prisme(bm, contour_grue(), -0.0478, -0.0430, axe="Y"), "Grue", "Bleu",
             biseau=0.0005, segs=1, angle=30)
couper(bras, lambda bm: bm_cyl(bm, R_TIGE + 0.0003, -0.050, -0.040, (0.0, ZC), seg=10))
# nœud de charnière : dépasse de 0,4 mm devant et derrière le bras (rayon un peu plus petit : pas de faces confondues)
piece("Charniere", lambda bm: bm_cyl(bm, X_GRUE - AXE_GRUE.x - 0.0003, -0.0482, -0.0426, (AXE_GRUE.x, AXE_GRUE.z),
                                     seg=12), "Grue", "Bleu", biseau=0.0003, segs=1, angle=40)
rafraichir()


# =================================================================== 6) CHIEN (modelé ABATTU) à crête quadrillée
CRETE = [(0.0330, 0.0825), (0.0367, 0.0850), (0.0440, 0.0872), (0.0512, 0.0877), (0.0549, 0.0855), (0.0542, 0.0820),
         (0.0503, 0.0780), (0.0455, 0.0763), (0.0385, 0.0772)]
DESSUS_CRETE = CRETE[1:5]
piece("Chien", lambda bm: bm_prisme(bm, spline(CHIEN, 2, ferme=True), -0.0030, 0.0030), "Chien", "Trempe",
      biseau=0.0008, segs=1, angle=30)
crete = piece("Chien_Crete", lambda bm: bm_prisme(bm, spline(CRETE, 2, ferme=True), -0.0046, 0.0046), "Chien", "Trempe",
              biseau=0.0006, segs=1, angle=30)


def _quadrillage(bm):
    for k in range(6):                                    # stries transversales
        p, tg = le_long(DESSUS_CRETE, 0.12 + 0.15 * k)
        n = Vector((-tg.y, tg.x))
        if n.y < 0:
            n = -n
        bm_boite_orient(bm, (0.0, p.x, p.y), (1, 0, 0), (0, tg.x, tg.y), (0, n.x, n.y), 0.0120, 0.0007, 0.0014)
    for sx in (0,):                                       # strie longitudinale centrale -> quadrillage
        for a, b in zip(DESSUS_CRETE, DESSUS_CRETE[1:]):
            a, b = Vector(a), Vector(b)
            tg = (b - a).normalized()
            n = Vector((-tg.y, tg.x))
            if n.y < 0:
                n = -n
            m = (a + b) / 2
            bm_boite_orient(bm, (sx * 0.0016, m.x, m.y), (1, 0, 0), (0, tg.x, tg.y), (0, n.x, n.y),
                            0.0006, (b - a).length + 0.0008, 0.0014)


couper(crete, _quadrillage, apres=True)


# =================================================================== 7) DÉTENTE (lisse, arrondie)
DETENTE = [(-0.0118, 0.0135), (-0.0030, 0.0135), (-0.0030, 0.0065), (-0.0044, -0.0005), (-0.0066, -0.0075),
           (-0.0094, -0.0125), (-0.0128, -0.0156), (-0.0146, -0.0160), (-0.0150, -0.0146), (-0.0130, -0.0112),
           (-0.0114, -0.0060), (-0.0108, 0.0000), (-0.0110, 0.0070)]
piece("Detente", lambda bm: bm_prisme(bm, spline(DETENTE, 2, ferme=True), -0.0029, 0.0029), "Detente", "Trempe",
      biseau=0.0010, segs=2, angle=30)
rafraichir()


# =================================================================== 8) CROSSE ARRONDIE en polymère (Corps_Crosse)
AVANT_CROSSE = [(0.0125, 0.0025), (0.0150, -0.0060), (0.0178, -0.0170), (0.0196, -0.0300), (0.0208, -0.0450),
                (0.0222, -0.0620), (0.0250, -0.0760), (0.0300, -0.0880), (0.0368, -0.0990), (0.0460, -0.1060)]
ARRIERE_CROSSE = [(0.0493, 0.0270), (0.0522, 0.0120), (0.0565, -0.0060), (0.0612, -0.0280), (0.0652, -0.0520),
                  (0.0680, -0.0720), (0.0690, -0.0880), (0.0668, -0.0995), (0.0608, -0.1068), (0.0530, -0.1100)]
LARGEUR = [0.0148, 0.0160, 0.0168, 0.0173, 0.0176, 0.0177, 0.0177, 0.0176, 0.0174, 0.0170, 0.0164, 0.0156, 0.0145,
           0.0130, 0.0110, 0.0082, 0.0052]
EXPOSANT = [4.0, 3.2, 2.8, 2.7, 2.7, 2.6, 2.4, 2.2]


def _crosse(bm, K=15, N=20):
    """Poignée « round butt » : anneaux en super-ellipse entre le devant et le dos, cul arrondi en dôme."""
    av = reechantillonner(spline(AVANT_CROSSE, 4), K + 1)
    ar = reechantillonner(spline(ARRIERE_CROSSE, 4), K + 1)
    anneaux = []
    for k in range(K + 1):
        s = k / K
        F, Bk = av[k], ar[k]
        mid, demi = (F + Bk) / 2, (Bk - F) / 2
        W, ex = interp(LARGEUR, s), interp(EXPOSANT, s)
        ring = []
        for i in range(N):
            ph = 2 * math.pi * i / N
            c, sn = math.cos(ph), math.sin(ph)
            u = math.copysign(abs(c) ** (2 / ex), c)
            xx = math.copysign(abs(sn) ** (2 / ex), sn)
            q = mid + demi * u
            ring.append(bm.verts.new((W * xx, q.x, q.y)))
        anneaux.append(ring)
    for r0, r1 in zip(anneaux, anneaux[1:]):
        for i in range(N):
            j = (i + 1) % N
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(anneaux[0])))
    F, Bk = av[-1], ar[-1]
    mid = (F + Bk) / 2
    d = Bk - F
    n2 = Vector((d.y, -d.x)).normalized()
    if n2.dot(mid - (av[-2] + ar[-2]) / 2) < 0:
        n2 = -n2
    pole = bm.verts.new((0.0, *(mid + n2 * 0.0018)))
    for i in range(N):
        j = (i + 1) % N
        bm.faces.new((anneaux[-1][i], anneaux[-1][j], pole))


crosse = piece("Crosse", _crosse, "Corps_Crosse", "Poly", biseau=0.0, pondere=False, vif=55)


def surface_crosse(y, z):
    me = crosse["o"].data
    arbre = BVHTree.FromPolygons([v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    hit = arbre.ray_cast(Vector((0.05, y, z)), Vector((-1.0, 0.0, 0.0)))
    return hit[0].x if hit[0] is not None else 0.0175


# vis de crosse dans une rosace lisse (flanc gauche)
VIS_CROSSE = (0.0445, -0.0470)
_xs = surface_crosse(*VIS_CROSSE)
piece("Rosace", lambda bm: bm_revolution(bm, [(_xs - 0.0012, 0.0040), (_xs + 0.0003, 0.0040), (_xs + 0.0007, 0.0034),
                                              (_xs + 0.0007, 0.0001), (_xs - 0.0012, 0.0001)], 12, VIS_CROSSE, axe="X"),
      "Corps_Crosse", "Bleu", vif=50)
vis("Vis", VIS_CROSSE[0], VIS_CROSSE[1], 60, _xs + 0.0009, r=0.0020)
rafraichir()


# =================================================================== FIGER + REPÈRES
FINAUX, DETAIL = figer()
B["marqueur"]("Prise", tuple(PRISE))
B["marqueur"]("Haut", (0.0, 0.028, 0.106))
B["marqueur"]("Bout", (0.0, -0.235, ZB))
B["marqueur"]("Centre", (0.0, YC, ZC))
B["marqueur"]("Visee", (0.0, 0.0125, VISEE_Z))
B["marqueur"]("AxeChien", tuple(AXE_CHIEN))
B["marqueur"]("AxeDetente", tuple(AXE_DETENTE))
B["marqueur"]("AxeGrue", tuple(AXE_GRUE))
objs = B["objets"]()


def controles(objs, uv=False):
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        print("=== Sheriff « Service » : triangles par pièce (B[\"compter\"]) ===")
        B["compter"](objs)
        print("\n=== Détail par sous-pièce ===")
        for (g, n), t in sorted(DETAIL.items(), key=lambda kv: (kv[0][0], -kv[1])):
            print("   %-22s %-14s %6d" % (g, n, t))
        print("\n=== B[\"verifier\"](objs, uv=%s) ===" % uv)
        err = B["verifier"](objs, uv=uv)
    texte = tampon.getvalue()
    print(texte)
    return err, texte


ERR, RAPPORT = controles(objs)

if EN_DIRECT:
    B["montrer"]()
    rafraichir()
elif ETAPES == "apercu":
    d = APERCU_DIR or os.path.join(D, "apercu")
    B["rendu_jeu"](objs, os.path.join(d, "vue_jeu.png"), echantillons=20)
    B["rendu_jeu"](objs, os.path.join(d, "vue_ads.png"), mode="ads", echantillons=20)
    B["rendu_vitrine"](objs, d, plans=("hero", "profil"), echantillons=20)
    if os.environ.get("SERVICE_MECA") == "1":
        B["rendu_planche_mecanique"](objs, d, echantillons=10)
else:
    assert not ERR, "le modèle ne respecte pas le contrat (voir VERIFICATION)"
    B["uv_atlas"](objs)
    # correctif local (outil commun non modifié) : les booléens laissent des triangles d'aire NULLE ; smart_project
    # leur donne quand même une surface UV que l'empaquetage pose PAR-DESSUS d'autres îlots, et la cuisson y écrit
    # une valeur parasite (points gris/blancs le long du canon). On neutralise (UV ramenés au centre UV d'une face
    # VOISINE saine : rien de cuit, même teinte que la voisine, topologie et normales inchangées) les faces nulles
    # et, à chaque chevauchement d'UV, la plus petite des deux faces.
    def neutraliser_uv():
        tris, voisins = [], {}
        for o in B["textures"](objs):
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
        G = 256
        grille = {}
        for k, (_, _, _, uv) in enumerate(tris):
            xs, ys = [v.x for v in uv], [v.y for v in uv]
            for gx in range(int(min(xs) * G), int(max(xs) * G) + 1):
                for gy in range(int(min(ys) * G), int(max(ys) * G) + 1):
                    grille.setdefault((gx, gy), []).append(k)
        cibles, nulles = set(), 0
        for k, (_, _, ar, uv) in enumerate(tris):
            if ar < 1e-9:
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
            for _ in range(6):                    # voisine saine la plus proche (jusqu'à 6 anneaux)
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
    # l'empaquetage colle aussi des îlots au BORD de l'image, où la marge de cuisson ne peut pas s'étendre :
    # l'atlas est resserré de 1,5 % vers le centre (≈ 8 px de bord libre en 1024)
    for o in B["textures"](objs):
        for d in o.data.uv_layers.active.data:
            d.uv = (0.5 + (d.uv[0] - 0.5) * 0.985, 0.5 + (d.uv[1] - 0.5) * 0.985)
    neutraliser_uv()
    ERR, RAPPORT = controles(objs, uv=True)
    assert not ERR
    B["cuire_atlas"](objs, D, ID)
    B["appliquer_cuit"](objs, D, ID)
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu.png"))
    B["rendu_jeu"](objs, os.path.join(REN, "vue_ads.png"), mode="ads")
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu_sombre.png"), ciel=(0.16, 0.18, 0.24), soleil=1.6)
    B["rendu_planche_mecanique"](objs, REN)
    B["rendu_vitrine"](objs, REN)
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write(RAPPORT)
    fiche = {"id": ID, "nom": "Service", "prix": 0, "niveau": 1, "famille": "Service", "profil": "Basique",
             "finisher": "Ragdoll", "modele": "SheriffMesh_Service",
             "corps": [78, 88, 108], "matCorps": "Metal", "crosse": [50, 51, 55], "matCrosse": "SmoothPlastic",
             "detail": [128, 131, 138], "accent": [156, 162, 172],
             "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                          "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png"}}
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    print("SERVICE : livrables écrits dans", D)
