# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- LOBBY v2 « façon Arène » -- la caisse STARTER (STARTER CRATE, 300 pièces). 2026-12-12.
Contrat : docs/lobby_v2/CONTRAT_CAISSES_V2.md ; règles Blender : docs/lobby_v2/REGLES_BLENDER.md.

Direction : la « première caisse ». Caisse en bois trapue et sympathique, style cartoon épais et brillant :
planches peintes VERT vif (couleur dominante), cadre en bois miel aux gros arrondis, coins d'acier clair bombés,
poignées latérales, cadenas trapu, pochoir crème en forme de barillet sur la face avant. Pas d'or, pas de gemme.

DIRECT (Blender du user, scène CV2_Starter, étapes courtes, modificateurs laissés vivants) :
    p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\lobby\\caisses_v2\\Starter\\caisse_Starter.py"
    G = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)
    G["construire"]("CV2_Starter", etapes=["corps"])            # puis "couvercle", "ferrures", "serrure", "neons"
HEADLESS (tout : construction, UV, cuisson, textures, FBX, fiche, rendus, icône) :
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier> -- [--rapide]
        [--rendus=vitrine,sombre,ouverte,gros_plan,lobby,icone,comparaison] [--sans-rendu]

Unités : 1 unité Blender = 1 stud. Avant = -Y, haut = +Z ; Roblox (x, y, z) = Blender (x, z, -y).
Pièces (noms EXACTS dans le FBX) : Corps, Couvercle, Serrure, Neon_Fente, Neon_Interieur, Marqueur_*.
"""
import bpy
import bmesh
import math
import os
import sys
import json
import time
import zlib
import struct
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

ID = "Starter"
NOM_JEU = "STARTER CRATE"
SCENE = "CV2_Starter"
PRE = "CV2_Starter_"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v2\Starter"
V1_VITRINE = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses\Starter\rendus\vitrine.png"
RES = 1024
ECH = 12.0                       # cartes de position cuites : [-6, 6] studs -> [0, 1]
ACCENT = (80, 195, 110)          # vert UNCOMMON (vitrine)
RARE = (70, 140, 255)            # couleur de rareté pour le rendu « ouverte »
ENCRE = (30, 22, 34)

# ----------------------------------------------------------------------------------------------- GABARIT
X, Y = 2.08, 1.565               # faces extérieures des montants d'angle
XF, YF = 2.03, 1.515             # faces des ceintures (bandes en bois miel)
XP, YP = 1.99, 1.475             # faces des planches vertes
XC, YC = 1.94, 1.425             # coque (fond des rainures)
XI, YI = 1.76, 1.245             # cavité
POTEAU = 0.40                    # côté des montants d'angle
CAPE = 0.045                     # débord des coins d'acier
HC, JEU, HT = 2.0, 0.08, 3.30    # haut du corps, jeu, haut du couvercle
HL = HC + JEU                    # bas du couvercle (2,08)
AXE_Y, AXE_Z, AXE_X = 1.64, 2.04, 1.25
CHARNIERE_A = (AXE_X, AXE_Y, AXE_Z)
CHARNIERE_B = (-AXE_X, AXE_Y, AXE_Z)

# zones (ordre fixe -> identifiants de cuisson stables)
ZONES = ["Vert", "Vert_Fond", "Miel", "Miel_V", "Acier", "Rivet", "Cadenas", "Interieur", "Dessous", "Dessous_C",
         "Vert_B", "Trou"]
APERCU = {   # couleurs de prévisualisation (sRGB) + rugosité + métal (direct, avant cuisson)
    "Vert": ((44, 178, 70), 0.36, 0.0), "Vert_B": ((56, 190, 80), 0.36, 0.0), "Vert_Fond": ((28, 104, 56), 0.6, 0.0),
    "Miel": ((244, 170, 74), 0.4, 0.0), "Miel_V": ((236, 160, 66), 0.4, 0.0),
    "Acier": ((172, 186, 206), 0.28, 0.2), "Rivet": ((200, 212, 228), 0.26, 0.2),
    "Cadenas": ((180, 194, 214), 0.26, 0.2), "Interieur": ((150, 92, 46), 0.6, 0.0),
    "Dessous": ((120, 74, 36), 0.8, 0.0), "Dessous_C": ((200, 130, 62), 0.5, 0.0), "Trou": ((34, 30, 46), 0.8, 0.0),
}

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS


# =====================================================================================================  OUTILS
def lin(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def c01(c):
    return np.array(c[:3], np.float32) / 255.0


def rect(x, y):
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


def inset(profil, t):
    n = len(profil)
    res = []
    for i in range(n):
        p0, p1, p2 = Vector(profil[i - 1]), Vector(profil[i]), Vector(profil[(i + 1) % n])
        d1, d2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
        a, b = p1 + n1 * t, p1 + n2 * t
        den = d1.x * d2.y - d1.y * d2.x
        if abs(den) < 1e-9:
            res.append(a)
        else:
            s = ((b.x - a.x) * d2.y - (b.y - a.y) * d2.x) / den
            res.append(a + d1 * s)
    return [(v.x, v.y) for v in res]


# ------------------------------------------------------------------------------------------- géométrie (bmesh)
def bm_boite(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    return bm


def bm_prisme(profil, z0, z1):
    bm = bmesh.new()
    bas = [bm.verts.new((p[0], p[1], z0)) for p in profil]
    haut = [bm.verts.new((p[0], p[1], z1)) for p in profil]
    n = len(profil)
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(haut)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_anneau(ext, intr, z0, z1):
    bm = bmesh.new()
    n = len(ext)
    eb = [bm.verts.new((p[0], p[1], z0)) for p in ext]
    eh = [bm.verts.new((p[0], p[1], z1)) for p in ext]
    ib = [bm.verts.new((p[0], p[1], z0)) for p in intr]
    ih = [bm.verts.new((p[0], p[1], z1)) for p in intr]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((eb[i], eb[j], eh[j], eh[i]))
        bm.faces.new((ih[i], ih[j], ib[j], ib[i]))
        bm.faces.new((eh[i], eh[j], ih[j], ih[i]))
        bm.faces.new((ib[i], ib[j], eb[j], eb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_coque(profil, z0, z1, t):
    """murs extérieurs + fond + rebord plat vers l'intérieur (l'intérieur : bm_cuve)"""
    inner = inset(profil, t)
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    vi = [bm.verts.new((x, y, z1)) for x, y in inner]
    bm.faces.new(list(reversed(vb)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[i], vb[j], vh[j], vh[i]))
        bm.faces.new((vh[i], vh[j], vi[j], vi[i]))
    return bm


def bm_cuve(profil, z0, z1):
    """murs intérieurs, normales vers l'intérieur (sans fond : le fond est Neon_Interieur)"""
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[j], vb[i], vh[i], vh[j]))
    return bm


def bm_plaque_y(profil_xz, y0, y1):
    """plaque plate : profil (x, z) fermé (sens trigo vu de -Y) extrudé de y0 à y1"""
    bm = bmesh.new()
    av = [bm.verts.new((x, y0, z)) for x, z in profil_xz]
    ar = [bm.verts.new((x, y1, z)) for x, z in profil_xz]
    n = len(profil_xz)
    bm.faces.new(av)
    bm.faces.new(list(reversed(ar)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((av[i], ar[i], ar[j], av[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.connect_verts_concave(bm, faces=bm.faces)
    return bm


def bm_u_x(ext, intr, x0, x1):
    """volume entre deux polylignes ouvertes (y, z) de même longueur, extrudé le long de X (feuillard en U)"""
    bm = bmesh.new()
    n = len(ext)
    e0 = [bm.verts.new((x0, p[0], p[1])) for p in ext]
    e1 = [bm.verts.new((x1, p[0], p[1])) for p in ext]
    i0 = [bm.verts.new((x0, p[0], p[1])) for p in intr]
    i1 = [bm.verts.new((x1, p[0], p[1])) for p in intr]
    for k in range(n - 1):
        bm.faces.new((e0[k], e0[k + 1], e1[k + 1], e1[k]))
        bm.faces.new((i1[k], i1[k + 1], i0[k + 1], i0[k]))
        bm.faces.new((e0[k], i0[k], i0[k + 1], e0[k + 1]))
        bm.faces.new((e1[k + 1], i1[k + 1], i1[k], e1[k]))
    bm.faces.new((e0[0], e1[0], i1[0], i0[0]))
    bm.faces.new((e0[-1], i0[-1], i1[-1], e1[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_cyl(c, axe, r, L, n=12):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=r, depth=L)
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axe).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot, verts=bm.verts)
    return bm


def bm_rivet(c, axe, r=0.07, h=0.045, n=10):
    """rivet bombé (dôme bas), posé sur la surface ; sans fond (enfoncé dans la pièce)"""
    a = Vector(axe).normalized()
    t1 = a.orthogonal().normalized()
    t2 = a.cross(t1)
    C = Vector(c)
    bm = bmesh.new()
    anneaux = []
    for rr, hh in ((r, -0.015), (r * 0.86, h * 0.55)):
        anneaux.append([bm.verts.new(C + a * hh + (t1 * math.cos(2 * math.pi * i / n) +
                                                   t2 * math.sin(2 * math.pi * i / n)) * rr) for i in range(n)])
    som = bm.verts.new(C + a * h)
    a0, a1 = anneaux
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a0[i], a0[j], a1[j], a1[i]))
        bm.faces.new((a1[i], a1[j], som))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_tube(pts, r, n=8, ferme=False, normale0=None):
    """tube de section ronde le long de pts (transport parallèle du repère)"""
    pts = [Vector(p) for p in pts]
    m = len(pts)
    tang = []
    for i in range(m):
        if ferme:
            t = pts[(i + 1) % m] - pts[i - 1]
        else:
            t = pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]
        tang.append(t.normalized())
    nr = Vector(normale0) if normale0 is not None else tang[0].orthogonal()
    nr = (nr - tang[0] * nr.dot(tang[0])).normalized()
    bm = bmesh.new()
    anneaux = []
    for i in range(m):
        nr = (nr - tang[i] * nr.dot(tang[i])).normalized()
        b = tang[i].cross(nr)
        anneaux.append([bm.verts.new(pts[i] + (nr * math.cos(2 * math.pi * k / n) +
                                               b * math.sin(2 * math.pi * k / n)) * r) for k in range(n)])
    for i in range(m if ferme else m - 1):
        a, c = anneaux[i], anneaux[(i + 1) % m]
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]))
    if not ferme:
        bm.faces.new(list(reversed(anneaux[0])))
        bm.faces.new(anneaux[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# =====================================================================================================  SCÈNE / ATELIER
def scene_a_moi(nom_scene):
    sc = bpy.data.scenes.get(nom_scene)
    if sc is None:
        sc = bpy.data.scenes.new(nom_scene)
    coll = bpy.data.collections.get(nom_scene)
    if coll is None:
        coll = bpy.data.collections.new(nom_scene)
    if sc.collection.children.get(coll.name) is None:
        sc.collection.children.link(coll)
    sc.unit_settings.scale_length = 1.0
    return sc, coll


def nettoyer(nom_scene):
    """supprime SEULEMENT ce qui porte le préfixe CV2_Starter_ (objets de ma collection compris)"""
    coll = bpy.data.collections.get(nom_scene)
    if coll is not None:
        for o in list(coll.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.name.startswith(PRE):
            bpy.data.objects.remove(o, do_unlink=True)
    for coll_data in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images,
                      bpy.data.worlds):
        for x in list(coll_data):
            if x.name.startswith(PRE) and x.users == 0:
                coll_data.remove(x)


class Atelier:
    def __init__(self, sc, coll, appliquer):
        self.sc, self.coll, self.appliquer = sc, coll, appliquer
        self.parts = {}
        self.k = 0

    def mat_zone(self, z):
        nom = PRE + "Z_" + z
        m = bpy.data.materials.get(nom)
        if m is None:
            m = bpy.data.materials.new(nom)
            col, rugo, met = APERCU[z]
            b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Base Color"].default_value = lin(col)
            b.inputs["Roughness"].default_value = rugo
            b.inputs["Metallic"].default_value = met
            m.diffuse_color = lin(col)
            m.roughness = rugo
        return m

    def mat_neon(self, nom, couleur=ACCENT, force=4.0):
        n = PRE + nom
        m = bpy.data.materials.get(n)
        if m is None:
            m = bpy.data.materials.new(n)
            b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            c = lin(couleur)
            b.inputs["Base Color"].default_value = c
            b.inputs["Emission Color"].default_value = c
            b.inputs["Emission Strength"].default_value = force
            b.inputs["Roughness"].default_value = 0.3
            m.diffuse_color = c
        return m

    def ajouter(self, piece, bm, zone, biseau=0.0, seg=2, angle=35, zones_faces=None, lisse=True, cacher=None):
        if cacher:                                   # faces toujours cachées : ni triangles ni place dans l'atlas
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if cacher(f)], context="FACES_ONLY")
        zs = [zone]
        if zones_faces:
            for f in bm.faces:
                z = zones_faces(f)
                if z and z not in zs:
                    zs.append(z)
                f.material_index = zs.index(z) if z else 0
        for f in bm.faces:
            f.smooth = lisse
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(angle)
        self.k += 1
        nom = "%s%s_%03d" % (PRE, piece, self.k)
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        for z in zs:
            me.materials.append(self.mat_neon(z) if z.startswith("Neon_") else self.mat_zone(z))
        o = bpy.data.objects.new(nom, me)
        o["piece"] = piece
        self.coll.objects.link(o)
        if biseau > 0:
            b = o.modifiers.new("Biseau", "BEVEL")
            b.width = biseau
            b.segments = seg
            b.limit_method = "ANGLE"
            b.angle_limit = math.radians(angle)
            b.use_clamp_overlap = True
            b.harden_normals = False
        if lisse:
            w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
            w.keep_sharp = True
            w.mode = "FACE_AREA"
        if self.appliquer and o.modifiers:
            dg = bpy.context.evaluated_depsgraph_get()
            me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            vieux = o.data
            o.modifiers.clear()
            o.data = me2
            bpy.data.meshes.remove(vieux)
            o.data.name = nom
        self.parts.setdefault(piece, []).append(o)
        return o

    def marqueur(self, nom, pos):
        bm = bm_boite(-0.05, 0.05, -0.05, 0.05, -0.05, 0.05)
        n = PRE + nom
        me = bpy.data.meshes.new(n)
        bm.transform(Matrix.Translation(Vector(pos)))
        bm.to_mesh(me)
        bm.free()
        m = bpy.data.materials.get(PRE + "Marqueur") or bpy.data.materials.new(PRE + "Marqueur")
        me.materials.append(m)
        o = bpy.data.objects.new(n, me)
        o["piece"] = nom
        o.hide_render = True
        o.display_type = "WIRE"
        self.coll.objects.link(o)
        self.parts.setdefault(nom, []).append(o)
        return o


def dessous(zone_bas="Dessous", zmax=0.05):
    return lambda f: zone_bas if (f.normal.z < -0.9 and f.calc_center_median().z < zmax) else None


def interieur_anneau(f):
    """face verticale d'un anneau qui regarde vers le centre de la caisse (noyée dans la coque)"""
    c = f.calc_center_median()
    return abs(f.normal.z) < 0.1 and (f.normal.x * c.x + f.normal.y * c.y) < 0


def dessous_couvercle(f):
    return "Dessous_C" if (f.normal.z < -0.9 and f.calc_center_median().z < HL + 0.02) else None


# =====================================================================================================  LA CAISSE
def planches_face(A, piece, axe, signe, zs, demi, ext, epais=0.08, chanfrein=0.04, depart=0):
    """planches horizontales sur la face axe=+-x ou +-y : zs = [(z0, z1)...], demi = demi-longueur,
    ext = position de la face extérieure (valeur absolue) ; teintes alternées Vert / Vert_B"""
    for k, (z0, z1) in enumerate(zs):
        zone = "Vert" if (k + depart) % 2 == 0 else "Vert_B"
        if axe == "y":
            y0, y1 = sorted((signe * (ext - epais), signe * ext))
            A.ajouter(piece, bm_boite(-demi, demi, y0, y1, z0, z1), zone, chanfrein, 2,
                      cacher=lambda f: f.normal.y * signe < -0.9)
        else:
            x0, x1 = sorted((signe * (ext - epais), signe * ext))
            A.ajouter(piece, bm_boite(x0, x1, -demi, demi, z0, z1), zone, chanfrein, 2,
                      cacher=lambda f: f.normal.x * signe < -0.9)


def decoupe(z_bas, z_haut, n, jeu=0.036, deb=0.07):
    """n planches entre z_bas et z_haut séparées par un jeu ; la 1re et la dernière s'enfoncent sous les ceintures"""
    p = (z_haut - z_bas) / n
    res = []
    for k in range(n):
        a = z_bas + k * p + (jeu / 2 if k > 0 else -deb)
        b = z_bas + (k + 1) * p - (jeu / 2 if k < n - 1 else -deb)
        res.append((a, b))
    return res


def poteaux(A, piece, z0, z1):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (X - POTEAU), sx * X))
            y0, y1 = sorted((sy * (Y - POTEAU), sy * Y))
            A.ajouter(piece, bm_boite(x0, x1, y0, y1, z0, z1), "Miel_V", 0.085, 2,
                      zones_faces=dessous() if piece == "Corps" else dessous_couvercle,
                      cacher=lambda f, sx=sx, sy=sy: f.normal.x * sx < -0.9 or f.normal.y * sy < -0.9)


def coins_acier(A, piece, z0, z1, rivet_z):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (X - POTEAU - 0.06), sx * (X + CAPE)))
            y0, y1 = sorted((sy * (Y - POTEAU - 0.06), sy * (Y + CAPE)))
            A.ajouter(piece, bm_boite(x0, x1, y0, y1, z0, z1), "Acier", 0.1, 2,
                      zones_faces=dessous() if piece == "Corps" else None)
            cx = sx * (X - POTEAU / 2 + 0.01)
            cy = sy * (Y - POTEAU / 2 + 0.01)
            A.ajouter(piece, bm_rivet((cx, sy * (Y + CAPE), rivet_z), (0, sy, 0)), "Rivet", 0)
            A.ajouter(piece, bm_rivet((sx * (X + CAPE), cy, rivet_z), (sx, 0, 0)), "Rivet", 0)


def etape_corps(A):
    # coque (fond des rainures, vert sombre) + murs intérieurs
    A.ajouter("Corps", bm_coque(rect(XC, YC), 0.0, 1.70, XC - XI), "Vert_Fond", 0.0, lisse=False,
              zones_faces=dessous())
    A.ajouter("Corps", bm_cuve(rect(XI, YI), 0.26, 1.72), "Interieur", 0.0, lisse=False)
    # planches vertes : 3 par face
    zs = decoupe(0.34, 1.68, 3)
    for s in (-1, 1):
        planches_face(A, "Corps", "y", s, zs, X - 0.2, YP)
        planches_face(A, "Corps", "x", s, zs, Y - 0.2, XP)
    # ceintures en bois miel (bas et haut ; le haut forme le rebord de la cavité)
    A.ajouter("Corps", bm_anneau(rect(XF, YF), rect(XC - 0.06, YC - 0.06), 0.0, 0.34), "Miel", 0.07, 2,
              zones_faces=dessous(), cacher=interieur_anneau)
    A.ajouter("Corps", bm_anneau(rect(XF, YF), rect(XI, YI), 1.68, HC - 0.015), "Miel", 0.07, 2)
    poteaux(A, "Corps", 0.0, HC - 0.005)


def etape_couvercle(A):
    # âme pleine (dessous peint en planches) + ceinture basse + planches + cadre du dessus + planches du dessus
    A.ajouter("Couvercle", bm_boite(-XC, XC, -YC, YC, HL, 3.22), "Vert_Fond", 0.0, lisse=False,
              zones_faces=dessous_couvercle)
    A.ajouter("Couvercle", bm_anneau(rect(XF, YF), rect(XC - 0.06, YC - 0.06), HL, HL + 0.30), "Miel", 0.07, 2,
              zones_faces=dessous_couvercle, cacher=interieur_anneau)
    zs = decoupe(HL + 0.30, 2.99, 2)
    for s in (-1, 1):
        planches_face(A, "Couvercle", "y", s, zs, X - 0.2, YP, depart=1)
        planches_face(A, "Couvercle", "x", s, zs, Y - 0.2, XP, depart=1)
    A.ajouter("Couvercle", bm_anneau(rect(XF, YF), rect(XF - 0.40, YF - 0.40), 2.99, HT - 0.015), "Miel", 0.07, 2)
    yb = YF - 0.40
    p = 2 * yb / 3
    for k in range(3):
        y0 = -yb + k * p + (0.018 if k > 0 else -0.08)
        y1 = -yb + (k + 1) * p - (0.018 if k < 2 else -0.08)
        A.ajouter("Couvercle", bm_boite(-(XF - 0.32), XF - 0.32, y0, y1, 3.17, HT - 0.045),
                  "Vert" if k % 2 == 0 else "Vert_B", 0.04, 2, cacher=lambda f: f.normal.z < -0.9)
    poteaux(A, "Couvercle", HL, HT - 0.005)


def etape_ferrures(A):
    # coins d'acier bombés (8) + rivets
    coins_acier(A, "Corps", 0.0, 0.34, 0.17)
    coins_acier(A, "Couvercle", 2.99, HT + 0.035, 3.15)
    # cerclage : 2 feuillards d'acier qui ceinturent la caisse (alignés sur les charnières)
    for sx in (-1, 1):
        x0, x1 = sx * FEUILLARD_X - 0.15, sx * FEUILLARD_X + 0.15
        for sy in (-1, 1):
            y0, y1 = sorted((sy * (YP - 0.03), sy * (YF + 0.045)))
            A.ajouter("Corps", bm_boite(x0, x1, y0, y1, 0.03, HC - 0.03), "Acier", 0.035, 2,
                      cacher=lambda f, sy=sy: f.normal.y * sy < -0.9)
        for z in (0.17, 1.83):
            A.ajouter("Corps", bm_rivet((sx * FEUILLARD_X, -(YF + 0.045), z), (0, -1, 0)), "Rivet", 0)
        ye, yi = YF + 0.045, YP - 0.03
        ext = [(-ye, HL + 0.02), (-ye, HT + 0.045), (ye, HT + 0.045), (ye, HL + 0.02)]
        intr = [(-yi, HL + 0.02), (-yi, HT - 0.05), (yi, HT - 0.05), (yi, HL + 0.02)]
        A.ajouter("Couvercle", bm_u_x(ext, intr, x0, x1), "Acier", 0.035, 2)
        A.ajouter("Couvercle", bm_rivet((sx * FEUILLARD_X, -(YF + 0.045), HL + 0.15), (0, -1, 0)), "Rivet", 0)
        A.ajouter("Couvercle", bm_rivet((sx * FEUILLARD_X, -0.75, HT + 0.045), (0, 0, 1)), "Rivet", 0)
    # poignées latérales : plaques + anse en U horizontale
    zh, L, d, rc = 1.22, 0.46, 0.15, 0.1
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (XP - 0.01), sx * (XP + 0.055)))
            A.ajouter("Corps", bm_boite(x0, x1, sy * L - 0.13, sy * L + 0.13, zh - 0.17, zh + 0.17), "Acier", 0.035, 1)
        x0p = XP + 0.03
        pts = [(-0.04, -L), (d - rc, -L)]
        pts += [(d - rc + rc * math.cos(a), -L + rc + rc * math.sin(a)) for a in np.linspace(-math.pi / 2, 0, 4)[1:]]
        pts += [(d - rc + rc * math.cos(a), L - rc + rc * math.sin(a)) for a in np.linspace(0, math.pi / 2, 4)[:-1]]
        pts += [(d - rc, L), (-0.04, L)]
        P3 = [(sx * (x0p + a), b, zh) for a, b in pts]
        A.ajouter("Corps", bm_tube(P3, 0.075, 8, normale0=(0, 0, 1)), "Acier", 0.0)
    # charnières (à l'arrière, sur l'axe) : nœud sur le corps, plaques sur le corps et le couvercle
    for sx in (-1, 1):
        cx = sx * AXE_X
        A.ajouter("Corps", bm_cyl((cx, AXE_Y, AXE_Z), (1, 0, 0), 0.105, 0.5, 12), "Acier", 0.02, 1)
        A.ajouter("Corps", bm_boite(cx - 0.21, cx + 0.21, YF - 0.01, YF + 0.06, 1.72, 1.98), "Acier", 0.03, 1)
        A.ajouter("Couvercle", bm_boite(cx - 0.21, cx + 0.21, YF - 0.01, YF + 0.06, 2.12, 2.36), "Acier", 0.03, 1)
    # moraillon (couvercle) : plaque qui descend devant la ceinture du corps + piton (anneau) pour le cadenas
    lang = [(-0.21, HL + 0.30)] + [(0.21 * math.cos(a), 1.91 + 0.21 * math.sin(a))
                                   for a in np.linspace(math.pi, 2 * math.pi, 9)] + [(0.21, HL + 0.30)]
    A.ajouter("Couvercle", bm_plaque_y(lang, -(YF + 0.075), -(YF + 0.007)), "Acier", 0.045, 2)
    A.ajouter("Couvercle", bm_rivet((0, -(YF + 0.07), 2.25), (0, -1, 0), 0.065), "Rivet", 0)
    eye = [(0, PITON_Y + 0.12 * math.cos(a), PITON_Z + 0.12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]
    A.ajouter("Couvercle", bm_tube(eye, 0.036, 8, ferme=True, normale0=(1, 0, 0)), "Acier", 0.0)


PITON_Y, PITON_Z = -1.73, 1.86
FEUILLARD_X = AXE_X     # centre du piton (anneau du moraillon) où passe l'anse du cadenas


def etape_serrure(A):
    # gros cadenas trapu (point focal de la face avant) : corps arrondi + anse ronde passée dans le piton
    A.ajouter("Serrure", bm_boite(-0.40, 0.40, -1.93, -1.62, 0.98, 1.62), "Cadenas", 0.13, 4)
    zk = 1.29
    A.ajouter("Serrure", bm_cyl((0, -1.93, zk), (0, 1, 0), 0.165, 0.05, 20), "Rivet", 0.012, 1)
    trou = [(0.055 * math.cos(a), zk + 0.035 + 0.055 * math.sin(a)) for a in np.linspace(-math.pi * 0.28, math.pi * 1.28, 12)]
    trou += [(-0.032, zk - 0.095), (0.032, zk - 0.095)]
    trou = [trou[-1]] + trou[:-1]
    A.ajouter("Serrure", bm_plaque_y(trou[::-1], -1.962, -1.94), "Trou", 0.0, lisse=False)
    r, zc = 0.24, PITON_Z - 0.24
    pts = [(-r, PITON_Y, zc - 0.1), (-r, PITON_Y, zc)] + \
          [(r * math.cos(a), PITON_Y, zc + r * math.sin(a)) for a in np.linspace(math.pi, 0, 13)[1:-1]] + \
          [(r, PITON_Y, zc), (r, PITON_Y, zc - 0.1)]
    A.ajouter("Serrure", bm_tube(pts, 0.06, 12, normale0=(0, 1, 0)), "Acier", 0.0)


def etape_neons(A):
    A.ajouter("Neon_Fente", bm_anneau(rect(XF - 0.09, YF - 0.09), rect(XF - 0.19, YF - 0.19), 1.97, HC + 0.062),
              "Neon_Fente", 0.0, lisse=False)
    A.ajouter("Neon_Interieur", bm_prisme(rect(XI + 0.01, YI + 0.01), 0.22, 0.26), "Neon_Interieur", 0.0, lisse=False)
    A.marqueur("Marqueur_Charniere_A", CHARNIERE_A)
    A.marqueur("Marqueur_Charniere_B", CHARNIERE_B)
    A.marqueur("Marqueur_Centre", (0, 0, (HT + 0.035) / 2))
    A.marqueur("Marqueur_Dessous", (0, 0, 0))
    A.marqueur("Marqueur_Avant", (0, -(Y + CAPE) - 1.0, (HT + 0.035) / 2))


ETAPES = {"corps": etape_corps, "couvercle": etape_couvercle, "ferrures": etape_ferrures,
          "serrure": etape_serrure, "neons": etape_neons}
ORDRE = ["corps", "couvercle", "ferrures", "serrure", "neons"]


def construire(nom_scene=SCENE, etapes=None, appliquer=False, repartir=None):
    """construit la caisse dans la scène nom_scene (collection du même nom). etapes = sous-ensemble de ORDRE ;
    repartir (défaut : seulement si l'étape « corps » est demandée) efface d'abord ce qui porte mon préfixe."""
    etapes = etapes or ORDRE
    if repartir is None:
        repartir = "corps" in etapes
    if repartir:
        nettoyer(nom_scene)
    sc, coll = scene_a_moi(nom_scene)
    A = Atelier(sc, coll, appliquer)
    A.k = len(coll.objects) + 1
    for e in ORDRE:
        if e in etapes:
            ETAPES[e](A)
    n = sum(len(v) for v in A.parts.values())
    print("construire %s : %d objets ajoutés (%s)" % (nom_scene, n, ", ".join(etapes)))
    return A


# =====================================================================================================  HEADLESS
def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def assembler(A):
    """joint chaque pièce et lui donne son nom EXACT (headless : aucun autre agent dans ce Blender)"""
    objs = {}
    for piece, lst in A.parts.items():
        if len(lst) > 1:
            with bpy.context.temp_override(active_object=lst[0], object=lst[0], selected_objects=lst,
                                           selected_editable_objects=lst):
                bpy.ops.object.join()
        o = lst[0]
        o.name = piece
        o.data.name = piece
        objs[piece] = o
    return objs


def gpu():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA"):
            try:
                cp.compute_device_type = backend
                cp.get_devices()
                ok = False
                for d in cp.devices:
                    d.use = d.type != "CPU"
                    ok = ok or d.use
                if ok:
                    sc.cycles.device = "GPU"
                    return backend
            except Exception:
                continue
    except Exception:
        pass
    sc.cycles.device = "CPU"
    return "CPU"


def _mode_edition(objs, fn):
    vl = bpy.context.view_layer
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    vl.objects.active = objs[0]
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs,
                                   selected_editable_objects=objs, objects_in_mode=objs):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        fn()
        bpy.ops.object.mode_set(mode="OBJECT")


def _ilots(bm, uvl):
    parent = list(range(len(bm.faces)))

    def trouver(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    bm.faces.ensure_lookup_table()
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        f1, f2 = e.link_faces
        ok = True
        for v in e.verts:
            l1 = next(l for l in f1.loops if l.vert == v)
            l2 = next(l for l in f2.loops if l.vert == v)
            if (l1[uvl].uv - l2[uvl].uv).length > 1e-5:
                ok = False
        if ok:
            a, b = trouver(f1.index), trouver(f2.index)
            if a != b:
                parent[a] = b
    groupes = {}
    for f in bm.faces:
        groupes.setdefault(trouver(f.index), []).append(f)
    return list(groupes.values())


REDUCTION_UV = {"Dessous": 0.3, "Interieur": 0.6, "Dessous_C": 0.75, "Vert_Fond": 0.35, "Rivet": 0.5, "Trou": 0.4}


def uv_atlas(tex):
    _mode_edition(tex, lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.002,
                                                        area_weight=0.0, correct_aspect=True,
                                                        scale_to_bounds=False))
    for o in tex:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        noms = [s.material.name[len(PRE) + 2:] if s.material else "" for s in o.material_slots]
        for ilot in _ilots(bm, uvl):
            k = max(REDUCTION_UV.get(noms[f.material_index], 1.0) for f in ilot)
            if k < 1.0:
                uvs = [l[uvl] for f in ilot for l in f.loops]
                c = sum((u.uv for u in uvs), Vector((0, 0))) / len(uvs)
                for u in uvs:
                    u.uv = c + (u.uv - c) * k
        bm.to_mesh(o.data)
        bm.free()
    _mode_edition(tex, lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION",
                                                       margin=0.0055, shape_method="CONCAVE"))


def taille_texel(tex):
    r = []
    for o in tex:
        me = o.data
        uv = me.uv_layers.active.data
        for p in me.polygons:
            if p.normal.z < -0.7:
                continue
            pts = [uv[i].uv for i in p.loop_indices]
            a = 0.0
            for k in range(1, len(pts) - 1):
                a += abs((pts[k] - pts[0]).cross(pts[k + 1] - pts[0])) / 2
            if a > 1e-9 and p.area > 1e-6:
                r.append(p.area / a)
    return math.sqrt(float(np.median(r))) / RES


def _passe(m, quoi, img):
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.nodes.active = t
    z = m.name[len(PRE) + 2:]
    zid = ZONES.index(z) + 1 if z in ZONES else 0
    if quoi == "id":
        em.inputs["Color"].default_value = (zid / 255.0, 0, 0, 1)
    elif quoi == "pos":
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vm = nt.nodes.new("ShaderNodeVectorMath")
        vm.operation = "MULTIPLY_ADD"
        vm.inputs[1].default_value = (1 / ECH, 1 / ECH, 1 / ECH)
        vm.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(tc.outputs["Object"], vm.inputs[0])
        nt.links.new(vm.outputs[0], em.inputs["Color"])
    elif quoi == "nor":
        g = nt.nodes.new("ShaderNodeNewGeometry")
        vm = nt.nodes.new("ShaderNodeVectorMath")
        vm.operation = "MULTIPLY_ADD"
        vm.inputs[1].default_value = (0.5, 0.5, 0.5)
        vm.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(g.outputs["Normal"], vm.inputs[0])
        nt.links.new(vm.outputs[0], em.inputs["Color"])
    elif quoi == "bord":
        g = nt.nodes.new("ShaderNodeNewGeometry")
        bv = nt.nodes.new("ShaderNodeBevel")
        bv.samples = 8
        bv.inputs["Radius"].default_value = 0.05
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        nt.links.new(bv.outputs["Normal"], d.inputs[0])
        nt.links.new(g.outputs["Normal"], d.inputs[1])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "SUBTRACT"
        mm.inputs[0].default_value = 1.0
        nt.links.new(d.outputs["Value"], mm.inputs[1])
        nt.links.new(mm.outputs[0], em.inputs["Color"])


def cuire_donnees(tex, ecarter=()):
    sc = bpy.context.scene
    gpu()
    sc.render.bake.margin = 4
    vl = bpy.context.view_layer
    for o in sc.objects:
        o.select_set(False)
    for o in tex:
        o.select_set(True)
    vl.objects.active = tex[0]
    mats = []
    for o in tex:
        for s in o.material_slots:
            if s.material and s.material not in mats:
                mats.append(s.material)
    if sc.world is None:
        sc.world = bpy.data.worlds.new(PRE + "Monde")
    sc.world.light_settings.distance = 0.8
    res = {}
    for quoi, typ, ech in (("id", "EMIT", 1), ("pos", "EMIT", 1), ("nor", "EMIT", 4), ("bord", "EMIT", 16),
                           ("ao", "AO", 160 if not RAPIDE else 48)):
        t0 = time.time()
        img = bpy.data.images.new(PRE + "D_" + quoi, RES, RES, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in mats:
            _passe(m, quoi, img)
        sc.cycles.samples = ech
        if quoi == "ao":
            for k, o in enumerate(ecarter):
                o.matrix_world = Matrix.Translation((0, 0, 40 + 20 * k)) @ o.matrix_world
        bpy.ops.object.bake(type=typ, margin=4, margin_type="ADJACENT_FACES", use_clear=True)
        if quoi == "ao":
            for o in ecarter:
                o.matrix_world = Matrix.Identity(4)
        a = np.empty(RES * RES * 4, np.float32)
        img.pixels.foreach_get(a)
        res[quoi] = a.reshape(RES, RES, 4)
        bpy.data.images.remove(img)
        print("   cuisson %-5s %.1f s" % (quoi, time.time() - t0))
    return res


# =====================================================================================================  PEINTURE (numpy)
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def hash2(i, j, seed=0):
    i = np.asarray(i).astype(np.int64)
    j = np.asarray(j).astype(np.int64)
    n = (i * 73856093) ^ (j * 19349663) ^ (seed * 83492791)
    n = (n ^ (n >> 13)) * 1274126177
    n = n ^ (n >> 16)
    return (n & 0xFFFF).astype(np.float32) / 65535.0


def bruit(u, v, seed=0):
    i, j = np.floor(u), np.floor(v)
    fu, fv = u - i, v - j
    fu = fu * fu * (3 - 2 * fu)
    fv = fv * fv * (3 - 2 * fv)
    a, b = hash2(i, j, seed), hash2(i + 1, j, seed)
    c, d = hash2(i, j + 1, seed), hash2(i + 1, j + 1, seed)
    return a + (b - a) * fu + (c - a) * fv + (a - b - c + d) * fu * fv


def fbm(u, v, octaves=3, seed=0):
    s, amp, tot = 0.0, 1.0, 0.0
    for k in range(octaves):
        s = s + amp * bruit(u * (2 ** k), v * (2 ** k), seed + 17 * k)
        tot += amp
        amp *= 0.5
    return s / tot


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 1:
        t = t[:, None]
    return a * (1 - t) + b * t


class Toile:
    """texels d'une zone : P (n,3), N (n,3), B (arêtes), AO ; u = le long des planches, v = en travers"""

    def __init__(self, P, N, B, AO):
        self.P, self.N, self.B, self.AO = P, N, B, AO
        self.dom = np.argmax(np.abs(N), axis=1)
        self.u = np.where(self.dom == 0, P[:, 1], P[:, 0])
        self.v = np.where(self.dom == 2, P[:, 1], P[:, 2])
        n = len(P)
        self.C = np.zeros((n, 3), np.float32)
        self.R = np.full(n, 0.4, np.float32)
        self.M = np.zeros(n, np.float32)
        self.H = np.zeros(n, np.float32)


def p_peint(T, sp):
    """bois peint (planches vertes) : aplat saturé + très légers coups de pinceau dans le sens des planches"""
    base = c01(sp["base"])
    s = fbm(T.u * 0.9 + 3.1, T.v * 9.0, 3, sp.get("seed", 3))
    s2 = fbm(T.u * 0.3, T.v * 2.5, 2, sp.get("seed", 3) + 7)
    k = 1 + 0.045 * (s - 0.5) * 2 + 0.04 * (s2 - 0.5) * 2
    T.C[:] = base[None, :] * k[:, None]
    T.R[:] = sp.get("rugo", 0.36) + 0.04 * (s - 0.5)
    T.H[:] = 0.0015 * (s - 0.5)


def p_bois(T, sp):
    """bois miel cartoon : aplat chaud, grandes ondulations douces et quelques longues veines larges"""
    base = c01(sp["base"])
    veine = c01(sp["veine"])
    along, across = T.u.copy(), T.v.copy()
    if sp.get("vertical"):
        cote = T.dom != 2
        along = np.where(cote, T.P[:, 2], along)
        across = np.where(cote, np.where(T.dom == 0, T.P[:, 1], T.P[:, 0]), across)
    dessus = T.dom == 2
    flanc = np.abs(T.P[:, 0]) > XF - 0.45
    along = np.where(dessus, np.where(flanc, T.P[:, 1], T.P[:, 0]), along)
    across = np.where(dessus, np.where(flanc, T.P[:, 0], T.P[:, 1]), across)
    sd = sp.get("seed", 5)
    s = fbm(along * 0.7 + 1.7, across * 7.0, 3, sd)
    w = fbm(along * 0.35, across * 1.2, 2, sd + 5)
    f = np.mod(across * 3.2 + (w - 0.5) * 2.2 + along * 0.04, 1.0)
    ligne = (1 - sstep(0.035, 0.085, np.abs(f - 0.5))) * sstep(0.35, 0.6, fbm(along * 0.5, across * 3.0, 2, sd + 9))
    C = base[None, :] * (1 + 0.06 * (s[:, None] - 0.5) * 2)
    C = mix(C, np.broadcast_to(veine, C.shape), ligne * 0.33)
    T.C[:] = C
    T.R[:] = sp.get("rugo", 0.4) + 0.06 * ligne
    T.H[:] = -0.004 * ligne


def p_acier(T, sp):
    """acier clair peint cartoon : dessus clair, flancs moyens, dessous sombre (reflet du ciel peint)"""
    base, clair, sombre = c01(sp["base"]), c01(sp["clair"]), c01(sp["sombre"])
    t = np.clip(0.5 + 0.5 * T.N[:, 2], 0, 1)
    C = mix(np.broadcast_to(sombre, (len(t), 3)), np.broadcast_to(base, (len(t), 3)), sstep(0.05, 0.5, t))
    C = mix(C, np.broadcast_to(clair, C.shape), sstep(0.7, 1.0, t) * 0.55)
    n = fbm(T.u * 2.0, T.v * 2.0, 2, sp.get("seed", 7))
    T.C[:] = C * (0.97 + 0.06 * n[:, None])
    T.R[:] = sp.get("rugo", 0.28)
    T.M[:] = sp.get("metal", 0.2)


def p_planches(T, sp):
    """faces cachées / intérieur : aplat + joints de planches peints (pas = sp['pas'], sens = sp['sens'])"""
    base, sombre = c01(sp["base"]), c01(sp["joint"])
    coord = T.P[:, 1] if sp.get("sens") == "y" else np.where(T.dom == 0, T.P[:, 1], T.P[:, 0])
    f = np.mod(coord / sp["pas"] + 0.5, 1.0)
    d = np.minimum(f, 1 - f) * sp["pas"]
    joint = 1 - sstep(0.012, 0.03, d)
    s = fbm(T.u * 0.8, T.v * 6.0, 2, sp.get("seed", 11))
    C = base[None, :] * (1 + 0.05 * (s[:, None] - 0.5) * 2)
    T.C[:] = mix(C, np.broadcast_to(sombre, C.shape), joint * 0.8)
    T.R[:] = sp.get("rugo", 0.6)
    T.H[:] = -0.01 * joint


def p_uni(T, sp):
    T.C[:] = c01(sp["base"])[None, :]
    T.R[:] = sp.get("rugo", 0.7)
    T.M[:] = sp.get("metal", 0.0)


PEINTRES = {"peint": p_peint, "bois": p_bois, "acier": p_acier, "planches": p_planches, "uni": p_uni}


def motif_barillet(cx, cz, r, couleur, opacite=0.92):
    """pochoir crème en forme de barillet de revolver (6 chambres + axe) sur la face avant du corps"""
    def f(T):
        m = (T.N[:, 1] < -0.8) & (T.P[:, 1] < -(YP - 0.02)) & (T.P[:, 2] < 1.70)
        px, pz = (T.P[:, 0] - cx) / r, (T.P[:, 2] - cz) / r
        rr = np.hypot(px, pz)
        ang = np.arctan2(px, pz)
        # disque festonné : 6 encoches entre les chambres
        a6 = np.mod(ang, math.pi / 3) - math.pi / 6                      # 0 au milieu entre deux chambres
        ex, ez = rr * np.cos(a6) - 1.0, rr * np.sin(a6)
        encoche = np.hypot(ex, ez) - 0.2
        disque = rr - 1.0
        d = np.maximum(disque, -encoche)
        # chambres
        a7 = np.mod(ang + math.pi / 6, math.pi / 3) - math.pi / 6
        cx7, cz7 = rr * np.cos(a7) - 0.56, rr * np.sin(a7)
        chambre = np.hypot(cx7, cz7) - 0.2
        axe = rr - 0.12
        d = np.maximum(d, -chambre)
        d = np.maximum(d, -axe)
        px_r = 0.012 / r
        a = (1 - sstep(-px_r, px_r, d)) * m * opacite
        T.C[:] = mix(T.C, np.broadcast_to(c01(couleur), T.C.shape), a)
        T.R[:] = T.R * (1 - a) + 0.42 * a
        T.H[:] = T.H + 0.002 * a
    return f


def motif_serrure(couleur, plaque, cx=0.0, cz=1.27, k=1.25):
    """trou de serrure sombre + plaque ronde plus claire sur la face avant du cadenas (k = échelle)"""
    def f(T):
        m = T.N[:, 1] < -0.8
        px, pz = (T.P[:, 0] - cx) / k, (T.P[:, 2] - cz) / k
        rond = np.hypot(px, pz) - 0.15
        pl = (1 - sstep(-0.006, 0.006, rond)) * m
        T.C[:] = mix(T.C, np.broadcast_to(c01(plaque), T.C.shape), pl * 0.9)
        r1 = np.hypot(px, pz - 0.035) - 0.052
        larg = 0.026 + (0.035 - pz) * 0.16
        fente = np.maximum(np.abs(px) - larg, np.maximum(pz - 0.035, -0.1 - pz))
        d = np.minimum(r1, fente)
        a = (1 - sstep(-0.005, 0.005, d)) * m
        T.C[:] = mix(T.C, np.broadcast_to(c01(couleur), T.C.shape), a)
        T.R[:] = T.R * (1 - a) + 0.8 * a
        T.M[:] = T.M * (1 - a)
        T.H[:] = T.H - 0.012 * a + 0.004 * pl
    return f


VERT = (42, 176, 68)
VERT_B = (56, 190, 80)
VERT_CLAIR = (140, 232, 110)
MIEL = (244, 168, 70)
MIEL_CLAIR = (255, 224, 150)
ACIER = (170, 186, 208)
ACIER_CLAIR = (244, 249, 255)

SPECS = {
    "Vert": dict(type="peint", base=VERT, clair=VERT_CLAIR, rugo=0.34, ao=0.55, arete=0.6),
    "Vert_B": dict(type="peint", base=VERT_B, clair=VERT_CLAIR, rugo=0.34, ao=0.55, arete=0.6, seed=19),
    "Vert_Fond": dict(type="uni", base=(22, 92, 48), rugo=0.62, ao=0.4, arete=0.0, lumiere=0.0),
    "Miel": dict(type="bois", base=MIEL, veine=(206, 120, 46), clair=MIEL_CLAIR, rugo=0.38, ao=0.5, arete=0.65),
    "Miel_V": dict(type="bois", base=(240, 160, 64), veine=(200, 112, 42), clair=MIEL_CLAIR, rugo=0.38, ao=0.5,
                   arete=0.65, vertical=True, seed=8),
    "Acier": dict(type="acier", base=ACIER, clair=ACIER_CLAIR, sombre=(92, 106, 132), rugo=0.27, metal=0.22,
                  ao=0.45, arete=0.75, lumiere=0.0),
    "Rivet": dict(type="acier", base=(196, 208, 226), clair=(255, 255, 255), sombre=(110, 124, 150), rugo=0.24,
                  metal=0.22, ao=0.25, arete=0.5, lumiere=0.0),
    "Cadenas": dict(type="acier", base=(180, 196, 218), clair=ACIER_CLAIR, sombre=(98, 112, 140), rugo=0.25,
                    metal=0.22, ao=0.35, arete=0.75, lumiere=0.0),
    "Trou": dict(type="uni", base=(34, 30, 46), rugo=0.85, ao=0.0, arete=0.0, lumiere=0.0, degrade=0.0),
    "Interieur": dict(type="planches", base=(150, 90, 42), joint=(96, 52, 22), pas=0.44, rugo=0.6, ao=0.35,
                      arete=0.0, lumiere=0.0, degrade=0.0),
    "Dessous": dict(type="uni", base=(120, 74, 36), rugo=0.8, ao=0.2, arete=0.0, lumiere=0.0, degrade=0.0),
    "Dessous_C": dict(type="planches", base=(186, 112, 50), joint=(118, 64, 26), pas=0.5, sens="y", rugo=0.5,
                      ao=0.3, arete=0.3, clair=MIEL_CLAIR, lumiere=0.0, degrade=0.0),
}


def finir(T, sp, H):
    """occlusion douce + lumière du dessus peinte + léger dégradé vertical + arêtes claires (convexes)"""
    aof = sp.get("ao", 0.5)
    lum = 1.0 + sp.get("lumiere", 0.07) * T.N[:, 2]
    deg = sp.get("degrade", 0.10)
    g = 1 - deg + deg * np.clip(T.P[:, 2] / H, 0, 1)
    T.C *= (lum * g * (1 - aof + aof * T.AO))[:, None]
    if sp.get("arete", 0) > 0:
        clair = c01(sp.get("clair", (255, 255, 255)))
        e = np.clip(T.B * 4.0, 0, 1) * sstep(0.62, 0.9, T.AO)
        T.C[:] = mix(T.C, np.broadcast_to(clair, T.C.shape), e * sp["arete"])
        T.R[:] = T.R - 0.06 * e


def flou_continu(img, P, valide, s, n=2):
    out = img.copy()
    for _ in range(n):
        acc = out * 1.0
        poids = np.ones_like(out)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            ok = valide & _voisin(valide, dy, dx) & (np.linalg.norm(_voisin(P, dy, dx) - P, axis=-1) < 3 * s)
            acc = acc + np.where(ok, _voisin(out, dy, dx), 0)
            poids = poids + ok
        out = acc / poids
    return out


def _voisin(a, dy, dx):
    return np.roll(np.roll(a, -dy, axis=0), -dx, axis=1)


def normale_depuis_hauteur(H, P, valide, s):
    def grad(axis):
        d = (0, 1) if axis == 1 else (1, 0)
        hp, hm = _voisin(H, *d), _voisin(H, -d[0], -d[1])
        pp, pm = _voisin(P, *d), _voisin(P, -d[0], -d[1])
        vp, vm = _voisin(valide, *d), _voisin(valide, -d[0], -d[1])
        okp = vp & (np.linalg.norm(pp - P, axis=-1) < 3 * s)
        okm = vm & (np.linalg.norm(pm - P, axis=-1) < 3 * s)
        return np.where(okp & okm, (hp - hm) / (2 * s), np.where(okp, (hp - H) / s, np.where(okm, (H - hm) / s, 0)))
    gx, gy = grad(1), grad(0)
    n = np.stack([-gx, -gy, np.ones_like(H)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def dilater(img, valide, n):
    out = img.copy()
    v = valide.copy()
    for _ in range(n):
        acc = np.zeros_like(out)
        cnt = np.zeros(v.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            vv = _voisin(v, dy, dx)
            acc += np.where(vv[..., None], _voisin(out, dy, dx), 0)
            cnt += vv
        neuf = (~v) & (cnt > 0)
        out[neuf] = acc[neuf] / cnt[neuf][:, None]
        v = v | neuf
    return out


def peindre(D, tex_s, H):
    Z = np.rint(D["id"][..., 0] * 255).astype(np.int32)
    P = (D["pos"][..., :3] - 0.5) * ECH
    N = D["nor"][..., :3] * 2 - 1
    N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    B = D["bord"][..., 0]
    AO = np.clip(D["ao"][..., 0], 0, 1)
    valide = Z > 0
    AO = flou_continu(AO, P, valide, tex_s, 2)
    C = np.zeros((RES, RES, 3), np.float32)
    R = np.full((RES, RES), 0.5, np.float32)
    M = np.zeros((RES, RES), np.float32)
    Hh = np.zeros((RES, RES), np.float32)
    for zid in np.unique(Z[valide]):
        z = ZONES[int(zid) - 1] if 0 < zid <= len(ZONES) else None
        sp = dict(SPECS.get(z, {"type": "uni", "base": (255, 0, 255)}))
        msk = Z == zid
        T = Toile(P[msk], N[msk], B[msk], AO[msk])
        PEINTRES[sp["type"]](T, sp)
        for mf in sp.get("motifs", []):
            mf(T)
        finir(T, sp, H)
        C[msk], R[msk], M[msk], Hh[msk] = T.C, T.R, T.M, T.H
    Nrm = normale_depuis_hauteur(Hh, P, valide, tex_s)
    C, R, M, Nrm = [dilater(x, valide, 24) for x in (C, R[..., None], M[..., None], Nrm)]
    return np.clip(C, 0, 1), np.clip(R[..., 0], 0.05, 1), np.clip(M[..., 0], 0, 0.3), Nrm


# ------------------------------------------------------------------------------------------- PNG (sans bpy)
def ecrire_png(chemin, tab):
    """tab : (h, w, 3|4) en 0-255, ligne 0 = haut de l'image"""
    tab = np.ascontiguousarray(np.clip(np.rint(tab), 0, 255).astype(np.uint8))
    h, w, c = tab.shape
    brut = b"".join(b"\x00" + tab[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    typ = 6 if c == 4 else 2
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, typ, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))


def lire_png(chemin):
    """-> (h, w, 4) float 0-1, ligne 0 = haut"""
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()


def texture_png(chemin, arr01):
    """arr01 : (RES, RES, 3) en 0-1 dans le repère UV (ligne 0 = v=0 = BAS de l'image)"""
    ecrire_png(chemin, arr01[::-1] * 255.0)


def mat_cuit(nom):
    m = bpy.data.materials.new(nom)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(suffixe, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(DOSSIER, "%s_%s.png" % (ID, suffixe)), check_existing=False)
        t.image.name = PRE + suffixe
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t
    nt.links.new(tex("Couleur", False).outputs[0], b.inputs["Base Color"])
    nt.links.new(tex("Metal", True).outputs[0], b.inputs["Metallic"])
    nt.links.new(tex("Rugosite", True).outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normale", True).outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def mat_neon_rendu(nom, couleur, force):
    """néon de rendu : émission pure (base noire) pour garder la couleur saturée de la rareté"""
    m = bpy.data.materials.get(PRE + nom) or bpy.data.materials.new(PRE + nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(couleur)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    b.inputs["Roughness"].default_value = 0.3
    return m


# =====================================================================================================  CHARNIÈRE
def mat_ouverture(angle_deg):
    A, B = Vector(CHARNIERE_A), Vector(CHARNIERE_B)
    axe = (B - A).normalized()
    return Matrix.Translation(A) @ Matrix.Rotation(math.radians(angle_deg), 4, axe) @ Matrix.Translation(-A)


def bvh(objs, M=None, exclure=None):
    vs, fs = [], []
    for o in objs:
        base = len(vs)
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            vs.append(M @ p if M is not None else p)
        for p in o.data.polygons:
            if exclure and exclure(o.matrix_world @ p.center):
                continue
            fs.append([base + i for i in p.vertices])
    return BVHTree.FromPolygons(vs, fs)


def angle_max_libre(objs):
    A, B = Vector(CHARNIERE_A), Vector(CHARNIERE_B)
    axe = (B - A).normalized()

    def pres_axe(c):
        d = (c - A) - axe * (c - A).dot(axe)
        return d.length < 0.105 + 0.14
    fixes = [objs[n] for n in ("Corps", "Neon_Fente", "Neon_Interieur")]
    t_fixe = bvh(fixes, exclure=pres_axe)
    dernier = 0
    for ang in range(5, 181, 5):
        if t_fixe.overlap(bvh([objs["Couvercle"]], M=mat_ouverture(ang))):
            break
        dernier = ang
    return dernier


def collisions_fermee(objs):
    """vérifie qu'aucune pièce ne se traverse caisse fermée (hors contacts voulus : charnières, anse/piton)"""
    res = {}
    noms = ["Corps", "Couvercle", "Serrure", "Neon_Fente", "Neon_Interieur"]
    arbres = {n: bvh([objs[n]]) for n in noms}
    for i, a in enumerate(noms):
        for b in noms[i + 1:]:
            res["%s/%s" % (a, b)] = len(arbres[a].overlap(arbres[b]))
    return res


# =====================================================================================================  RENDUS
def boite_englobante(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs))), pts


def direction(az, el):
    """az = 0 : en face (-Y) ; az < 0 : vers la gauche du spectateur (-X) ; el : au-dessus de l'horizon"""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def camera(az, el, lens, remplir, res, objs, cible=None, pts_extra=()):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    cam = bpy.data.objects.get(PRE + "Cam")
    if cam is None:
        cd = bpy.data.cameras.new(PRE + "Cam")
        cam = bpy.data.objects.new(PRE + "Cam", cd)
        sc.collection.objects.link(cam)
    cd = cam.data
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cd.shift_x = cd.shift_y = 0.0
    cd.dof.use_dof = False
    sc.camera = cam
    mn, mx, pts = boite_englobante(objs)
    pts = list(pts) + [Vector(p) for p in pts_extra]
    c = Vector(cible) if cible is not None else (mn + mx) / 2
    d = direction(az, el)
    dist = (mx - mn).length * lens / 30.0
    cd.clip_start, cd.clip_end = 0.05, 500
    for _ in range(10):
        cam.location = c + d * dist
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        pr = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(p.x for p in pr), max(p.x for p in pr)
        y0, y1 = min(p.y for p in pr), max(p.y for p in pr)
        if cible is None:
            cx, cy = (x0 + x1) / 2 - 0.5, (y0 + y1) / 2 - 0.5
            asp = res[1] / res[0]
            cd.shift_x += cx * (1.0 if res[0] >= res[1] else res[0] / res[1])
            cd.shift_y += cy * (asp if res[0] >= res[1] else 1.0)
        k = max((x1 - x0) / remplir[0], (y1 - y0) / remplir[1])
        dist *= 0.35 + 0.65 * k
    return cam


def lampe(nom, pos, vise, energie, taille, couleur=(1, 1, 1), typ="AREA"):
    sc = bpy.context.scene
    d = bpy.data.lights.new(PRE + nom, typ)
    d.energy = energie
    d.color = couleur
    if typ == "AREA":
        d.size = taille
        d.shape = "DISK"
    elif typ == "SUN":
        d.angle = math.radians(taille)
    else:
        d.shadow_soft_size = taille
    o = bpy.data.objects.new(PRE + "Studio_" + nom, d)
    sc.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def monde(couleur, force, haut=None):
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new(PRE + "Monde")
    nt = sc.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs["Strength"].default_value = force
    if haut is None:
        bg.inputs["Color"].default_value = lin(couleur)
    else:                                           # ciel : dégradé selon la hauteur de la direction
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.85
        ramp.color_ramp.elements[0].color = lin(couleur)
        ramp.color_ramp.elements[1].color = lin(haut)
        nt.links.new(ramp.outputs[0], bg.inputs["Color"])


def demonter_studio():
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(PRE + "Studio_"):
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if d is not None and d.users == 0:
                if isinstance(d, bpy.types.Light):
                    bpy.data.lights.remove(d)
                elif isinstance(d, bpy.types.Mesh):
                    bpy.data.meshes.remove(d)


def sol(nom, mat, taille=80.0):
    sc = bpy.context.scene
    bm = bm_boite(-taille, taille, -taille, taille, -0.02, 0.0)
    me = bpy.data.meshes.new(PRE + "Studio_" + nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(PRE + "Studio_" + nom, me)
    sc.collection.objects.link(o)
    return o


def sol_ombre():
    m = bpy.data.materials.get(PRE + "SolOmbre") or bpy.data.materials.new(PRE + "SolOmbre")
    o = sol("SolOmbre", m)
    o.is_shadow_catcher = True
    return o


def mat_sol_lobby():
    """sol blanc-bleu quadrillé (carreaux de 2 studs, joints bleutés)"""
    m = bpy.data.materials.get(PRE + "SolLobby")
    if m is not None:
        return m
    m = bpy.data.materials.new(PRE + "SolLobby")
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def ligne(sortie):
        a = nt.nodes.new("ShaderNodeMath")
        a.operation = "DIVIDE"
        a.inputs[1].default_value = 2.0
        nt.links.new(sortie, a.inputs[0])
        f = nt.nodes.new("ShaderNodeMath")
        f.operation = "PINGPONG"
        f.inputs[1].default_value = 0.5
        nt.links.new(a.outputs[0], f.inputs[0])
        s = nt.nodes.new("ShaderNodeMath")
        s.operation = "LESS_THAN"
        s.inputs[1].default_value = 0.025
        nt.links.new(f.outputs[0], s.inputs[0])
        return s.outputs[0]
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    nt.links.new(ligne(sep.outputs["X"]), mx.inputs[0])
    nt.links.new(ligne(sep.outputs["Y"]), mx.inputs[1])
    mc = nt.nodes.new("ShaderNodeMix")
    mc.data_type = "RGBA"
    nt.links.new(mx.outputs[0], mc.inputs["Factor"])
    mc.inputs["A"].default_value = lin((236, 242, 252))
    mc.inputs["B"].default_value = lin((176, 196, 236))
    nt.links.new(mc.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    return m


def regler_rendu(ech, transparent=False, expo=0.0):
    sc = bpy.context.scene
    dev = gpu()
    sc.cycles.samples = ech
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPTIX" if dev == "OPTIX" else "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.sample_clamp_indirect = 4.0
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = expo
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    sc.render.image_settings.color_depth = "8"


def rendre(chemin):
    sc = bpy.context.scene
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    sc.render.filepath = chemin
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("   rendu %.1f s -> %s" % (time.time() - t0, os.path.basename(chemin)))


def eclairage_studio(c, cle=1.0, contour=1.0, appoint=1.0, chaud=(1.0, 0.96, 0.9), froid=(0.78, 0.88, 1.0),
                     az_cam=-35.0):
    """clé en haut à gauche (vue de la caméra), contour froid à droite-arrière, appoint doux, douche du dessus"""
    def pos(az, el, d):
        return c + direction(az_cam + az, el) * d
    lampe("Cle", pos(-38, 54, 11), c, 2600 * cle, 6.0, chaud)
    lampe("Contour", pos(150, 30, 10), c, 3200 * contour, 3.5, froid)
    lampe("Appoint", pos(55, 12, 12), c, 700 * appoint, 8.0, (0.96, 0.98, 1.0))
    lampe("Dessus", c + Vector((0, 0.5, 9)), c, 500 * appoint, 7.0)


def appliquer_neons(objs, couleur, force):
    for n, o in objs.items():
        if n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon_rendu("NeonRendu_" + n, couleur, force))


def poser_couvercle(objs, angle):
    objs["Couvercle"].matrix_world = mat_ouverture(angle)


# ------------------------------------------------------------------------------------- composition (numpy)
def fond_degrade(h, w, haut, bas, lueur=None, centre=(0.5, 0.45), rayon=0.55):
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    img = c01(haut)[None, None, :] * (1 - yy) + c01(bas)[None, None, :] * yy
    img = np.broadcast_to(img, (h, w, 3)).copy()
    if lueur is not None:
        Y_, X_ = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((X_ / w - centre[0]) * (w / h), Y_ / h - centre[1]) / rayon
        k = np.clip(1 - d, 0, 1) ** 1.6
        img = img * (1 - k[..., None] * lueur[1]) + c01(lueur[0])[None, None, :] * (k[..., None] * lueur[1])
    return img


def flou_boite(a, r, axe):
    if r < 1:
        return a
    c = np.cumsum(a, axis=axe, dtype=np.float64)
    n = a.shape[axe]
    idx = np.arange(n)
    hi = np.clip(idx + r, 0, n - 1)
    lo = idx - r - 1
    s_hi = np.take(c, hi, axis=axe)
    s_lo = np.where((lo >= 0).reshape([-1 if i == axe else 1 for i in range(a.ndim)]),
                    np.take(c, np.clip(lo, 0, n - 1), axis=axe), 0)
    cnt = (hi - np.maximum(lo, -1)).reshape([-1 if i == axe else 1 for i in range(a.ndim)])
    return ((s_hi - s_lo) / cnt).astype(np.float32)


def flou(a, r):
    for _ in range(3):
        a = flou_boite(flou_boite(a, r, 0), r, 1)
    return a


def halo(rgb, seuil=0.93, force=0.55, r=18):
    """lueur douce autour des zones très claires (néons)"""
    h, w, _ = rgb.shape
    lum = rgb.max(axis=-1)
    br = rgb * sstep(seuil, 1.0, lum)[..., None]
    k = 4
    hh, ww = h // k, w // k
    petit = br[:hh * k, :ww * k].reshape(hh, k, ww, k, 3).mean(axis=(1, 3))
    petit = flou(petit, max(1, r // k))
    grand = np.repeat(np.repeat(petit, k, 0), k, 1)
    out = rgb.copy()
    out[:hh * k, :ww * k] += grand * force
    return np.clip(out, 0, 1)


def composer(brut, fond, sortie, lueur=0.0):
    a = lire_png(brut)
    rgb = a[..., :3] * a[..., 3:4] + fond * (1 - a[..., 3:4])
    if lueur > 0:
        rgb = halo(rgb, force=lueur)
    ecrire_png(sortie, rgb * 255.0)
    os.remove(brut)


# --------------------------------------------------------------------------------------------- icône
def distance(masque, rmax):
    H, W = masque.shape
    idx = np.arange(W, dtype=np.float32)[None, :].repeat(H, 0)
    g = np.where(masque, idx, -1e6)
    gauche = np.maximum.accumulate(g, axis=1)
    d = np.where(masque, idx, 1e6)
    droite = np.minimum.accumulate(d[:, ::-1], axis=1)[:, ::-1]
    dx = np.minimum(idx - gauche, droite - idx)
    cap = rmax + 2
    dx = np.minimum(dx, cap)
    dx2 = dx * dx
    best = dx2.copy()
    for dy in range(1, int(math.ceil(cap)) + 1):
        dd = dy * dy
        np.minimum(best[dy:], dx2[:-dy] + dd, out=best[dy:])
        np.minimum(best[:-dy], dx2[dy:] + dd, out=best[:-dy])
    return np.sqrt(best)


def icone(brut, cible, contour_512=12.0):
    """rendu 1024 transparent -> contour ENCRE (12 px à 512) -> réduction 2x -> 512 x 512"""
    a = lire_png(brut)
    rgb, al = a[..., :3] * 255.0, a[..., 3]
    R = contour_512 * 2
    dist = distance(al > 0.5, R + 1)
    oa = np.clip(R + 0.5 - dist, 0, 1)
    out_a = al + oa * (1 - al)
    enc = np.array(ENCRE, np.float32)[None, None, :]
    out_rgb = (rgb * al[..., None] + enc * (oa * (1 - al))[..., None]) / np.maximum(out_a[..., None], 1e-6)
    h, w = al.shape
    pm = (out_rgb * out_a[..., None]).reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
    aa = out_a.reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3))
    col = pm / np.maximum(aa, 1e-6)[..., None]
    out = np.dstack([col, aa * 255.0])
    out[aa < 1e-4] = 0
    ecrire_png(cible, out)
    os.remove(brut)


def comparaison(v2, v1, sortie):
    a = lire_png(v2)[..., :3]
    b = lire_png(v1)[..., :3]
    def demi(x):
        h, w, _ = x.shape
        return x[:h // 2 * 2, :w // 2 * 2].reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
    a2, b2 = demi(a), demi(b)
    h = max(a2.shape[0], b2.shape[0])
    sep = np.full((h, 8, 3), c01(ENCRE), np.float32)
    out = np.concatenate([b2, sep, a2], axis=1)
    ecrire_png(sortie, out * 255.0)


def faisceau(rgb, xc, yc, w, couleur, force=0.35):
    """lumière qui jaillit de la caisse ouverte : colonne douce qui s'évase et s'efface vers le haut"""
    h, wi, _ = rgb.shape
    Y_, X_ = np.mgrid[0:h, 0:wi].astype(np.float32)
    t = np.clip((yc - Y_) / max(yc, 1), 0, 1)                 # 0 à la cavité, 1 en haut de l'image
    larg = w * (1 + 0.6 * t)
    k = np.exp(-((X_ - xc) / larg) ** 2 * 2.2) * (1 - t) ** 1.6 * (Y_ < yc)
    k *= sstep(0.0, 0.08, t)
    return np.clip(rgb + k[..., None] * c01(couleur)[None, None, :] * force, 0, 1)


def rendre_studio(sortie, fond, visibles, lueur=0.0, teinte=(96, 120, 190), force_ombre=0.62, jaillit=None):
    """2 passes : la caisse seule (fond transparent), puis l'ombre seule sur le sol (caisse invisible à la
    caméra) ; composition sur le fond peint, ombre teintée (jamais un aplat gris)"""
    sc = bpy.context.scene
    rd = os.path.dirname(sortie)
    sol_o = bpy.data.objects[PRE + "Studio_SolOmbre"]
    sol_o.hide_render = True
    brut = os.path.join(rd, "_brut.png")
    rendre(brut)
    sol_o.hide_render = False
    ech = sc.cycles.samples
    sc.cycles.samples = 16 if RAPIDE else 48
    for o in visibles:
        o.visible_camera = False
    ombre = os.path.join(rd, "_ombre.png")
    rendre(ombre)
    for o in visibles:
        o.visible_camera = True
    sc.cycles.samples = ech
    a = lire_png(brut)
    sh = np.clip(lire_png(ombre)[..., 3] * force_ombre, 0, 1)[..., None]
    img = fond * (1 - sh) + fond * c01(teinte)[None, None, :] * sh
    rgb = a[..., :3] * a[..., 3:4] + img * (1 - a[..., 3:4])
    if jaillit is not None:
        rgb = faisceau(rgb, *jaillit)
    if lueur > 0:
        rgb = halo(rgb, force=lueur)
    ecrire_png(sortie, rgb * 255.0)
    os.remove(brut)
    os.remove(ombre)


FOND_CLAIR = dict(haut=(104, 170, 255), bas=(224, 236, 255), lueur=((255, 255, 255), 0.6), centre=(0.5, 0.52),
                  rayon=0.7)
FOND_SOMBRE = dict(haut=(18, 16, 36), bas=(44, 38, 74), centre=(0.5, 0.5), rayon=0.6)


def rendus(objs, quels):
    rd = os.path.join(DOSSIER, "rendus")
    visibles = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    ech = 24 if RAPIDE else 128
    mn, mx, _ = boite_englobante(visibles)
    c = (mn + mx) / 2
    W, H_ = 1920, 1080

    def fond_clair():
        f = FOND_CLAIR
        return fond_degrade(H_, W, f["haut"], f["bas"], lueur=f["lueur"], centre=f["centre"], rayon=f["rayon"])

    def fond_sombre(couleur, force, centre=(0.5, 0.5)):
        f = FOND_SOMBRE
        return fond_degrade(H_, W, f["haut"], f["bas"], lueur=(couleur, force), centre=centre, rayon=f["rayon"])

    if "vitrine" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=True)
        monde((214, 228, 255), 0.6)
        sol_ombre()
        eclairage_studio(c)
        appliquer_neons(objs, ACCENT, 3.0)
        camera(-35, 20, 50, (0.60, 0.76), (W, H_), visibles)
        rendre_studio(os.path.join(rd, "vitrine.png"), fond_clair(), visibles)

    if "sombre" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=True)
        monde((60, 66, 96), 0.35)
        sol_ombre()
        eclairage_studio(c, cle=0.95, contour=1.25, appoint=0.6, froid=(0.7, 0.85, 1.0))
        appliquer_neons(objs, ACCENT, 3.0)
        camera(-35, 20, 50, (0.60, 0.76), (W, H_), visibles)
        rendre_studio(os.path.join(rd, "vitrine_sombre.png"), fond_sombre(ACCENT, 0.16), visibles, lueur=0.4,
                      teinte=(10, 8, 20), force_ombre=0.7)

    if "ouverte" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=True)
        monde((60, 66, 96), 0.35)
        sol_ombre()
        eclairage_studio(c, cle=0.9, contour=1.2, appoint=0.6, froid=(0.7, 0.85, 1.0))
        poser_couvercle(objs, 110)
        objs["Serrure"].hide_render = True
        appliquer_neons(objs, RARE, 1.15)
        ci = Vector((0, 0, 1.0))
        cr = tuple(lin(RARE)[:3])
        lampe("Lueur_Jaillit", ci + Vector((0, -0.2, 2.4)), ci + Vector((0, 0, 4)), 110, 1.8, cr, typ="POINT")
        vis2 = [o for n, o in objs.items() if not n.startswith("Marqueur") and n != "Serrure"]
        cam = camera(-30, 34, 50, (0.62, 0.84), (W, H_), vis2)
        sc = bpy.context.scene
        pc = world_to_camera_view(sc, cam, Vector((0, 0, HC)))
        pg = world_to_camera_view(sc, cam, Vector((-XI, 0, HC)))
        pd = world_to_camera_view(sc, cam, Vector((XI, 0, HC)))
        jaillit = (pc.x * W, (1 - pc.y) * H_, abs(pd.x - pg.x) * W * 0.42, RARE, 0.55)
        print("   faisceau :", [round(x, 1) for x in jaillit[:3]])
        rendre_studio(os.path.join(rd, "ouverte.png"), fond_sombre(RARE, 0.22, (0.5, 0.42)), vis2, lueur=0.5,
                      teinte=(10, 8, 20), force_ombre=0.7, jaillit=jaillit)
        poser_couvercle(objs, 0)
        objs["Serrure"].hide_render = False

    if "gros_plan" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=True)
        monde((214, 228, 255), 0.6)
        sol_ombre()
        eclairage_studio(c)
        appliquer_neons(objs, ACCENT, 3.0)
        cible = Vector((-0.35, -1.75, 1.62))
        cam = camera(-28, 16, 85, (0.9, 0.9), (W, H_), visibles, cible=cible)
        cam.location = cible + direction(-28, 16) * 7.4
        cam.rotation_euler = (cible - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector((0, -1.9, 1.3)) - cam.location).length
        cam.data.dof.aperture_fstop = 5.6
        rendre_studio(os.path.join(rd, "gros_plan.png"), fond_clair(), visibles)

    if "lobby" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=False, expo=-0.1)
        monde((206, 226, 250), 1.0, haut=(110, 170, 245))
        sol("SolLobby", mat_sol_lobby())
        lampe("Soleil", c + direction(-70, 52) * 20, c, 4.2, 2.5, (1.0, 0.97, 0.9), typ="SUN")
        appliquer_neons(objs, ACCENT, 3.0)
        camera(-35, 18, 40, (0.45, 0.55), (W, H_), visibles)
        rendre(os.path.join(rd, "lobby.png"))

    if "debug" in quels:                            # contrôle : la texture couleur seule, sans lumière
        demonter_studio()
        regler_rendu(8, transparent=False)
        monde((255, 255, 255), 0.0)
        for n in ("Corps", "Couvercle", "Serrure"):
            m = objs[n].data.materials[0]
            nt = m.node_tree
            tx = next(x for x in nt.nodes if x.type == "TEX_IMAGE" and "Couleur" in x.image.name)
            em = nt.nodes.new("ShaderNodeEmission")
            nt.links.new(tx.outputs[0], em.inputs[0])
            out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
            nt.links.new(em.outputs[0], out.inputs["Surface"])
        camera(-35, 18, 40, (0.45, 0.55), (W, H_), visibles)
        rendre(os.path.join(rd, "_debug_couleur.png"))

    if "dos" in quels:                              # contrôle (non livré) : arrière 3/4 et dessous
        demonter_studio()
        regler_rendu(ech, transparent=False)
        monde((200, 214, 240), 0.9)
        eclairage_studio(c)
        appliquer_neons(objs, ACCENT, 3.0)
        camera(150, 25, 50, (0.6, 0.7), (W, H_), visibles)
        rendre(os.path.join(rd, "_dos.png"))
        poser_couvercle(objs, 110)
        camera(160, 20, 50, (0.6, 0.7), (W, H_), visibles)
        rendre(os.path.join(rd, "_dos_ouvert.png"))
        poser_couvercle(objs, 0)

    if "icone" in quels:
        demonter_studio()
        regler_rendu(32 if RAPIDE else 160, transparent=True)
        monde((150, 156, 176), 0.45)
        eclairage_studio(c, cle=1.0, contour=1.3, appoint=0.7)
        appliquer_neons(objs, ACCENT, 3.0)
        camera(-35, 22, 35, (0.80, 0.80), (1024, 1024), visibles)
        brut = os.path.join(DOSSIER, "_icone_brute.png")
        rendre(brut)
        icone(brut, os.path.join(DOSSIER, "icone_%s.png" % ID))

    if "comparaison" in quels and os.path.exists(os.path.join(rd, "vitrine.png")):
        comparaison(os.path.join(rd, "vitrine.png"), V1_VITRINE, os.path.join(rd, "comparaison.png"))
    demonter_studio()


# =====================================================================================================  EXPORT + FICHE
def exporter_fbx(objs, chemin):
    vl = bpy.context.view_layer
    for o in bpy.context.scene.objects:
        o.select_set(False)
    liste = list(objs.values())
    for o in liste:
        o.select_set(True)
    vl.objects.active = liste[0]
    for o in liste:
        md = o.modifiers.new("Triangule", "TRIANGULATE")
        md.quad_method, md.ngon_method, md.keep_custom_normals = "FIXED", "CLIP", True
    bpy.ops.export_scene.fbx(filepath=chemin, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
                             mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    for o in liste:
        o.modifiers.remove(o.modifiers["Triangule"])
    print("   FBX", chemin, os.path.getsize(chemin), "octets")


def verifier_fbx(chemin):
    """réimporte le FBX dans une scène jetable et mesure la distance Charniere_A - Charniere_B"""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=chemin)
    neufs = [o for o in bpy.data.objects if o not in avant]
    pos = {}
    for o in neufs:
        if o.type == "MESH":
            ps = [o.matrix_world @ v.co for v in o.data.vertices]
            pos[o.name] = sum(ps, Vector()) / len(ps)
    d = None
    a = next((v for k, v in pos.items() if k.startswith("Marqueur_Charniere_A")), None)
    b = next((v for k, v in pos.items() if k.startswith("Marqueur_Charniere_B")), None)
    if a is not None and b is not None:
        d = (a - b).length
    noms = sorted(o.name for o in neufs)
    for o in neufs:
        bpy.data.objects.remove(o, do_unlink=True)
    return d, noms


def vers_roblox(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


def ecrire_fiche(objs, angle_libre, tex_s, verif):
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite_englobante(list(pieces.values()))
    tri = {n: triangles(o) for n, o in pieces.items()}
    mk = {n: list(sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
          for n, o in objs.items() if n.startswith("Marqueur")}
    A, B = Vector(CHARNIERE_A), Vector(CHARNIERE_B)
    suit = {"Neon_Fente": "Corps", "Neon_Interieur": "Corps"}
    fiche = {
        "id": ID,
        "nom_jeu": NOM_JEU,
        "version": "v2 façon Arène (2026-12-12)",
        "unites": "1 unité Blender = 1 stud. Roblox (x, y, z) = Blender (x, z, -y) : l'avant de la caisse regarde +Z "
                  "dans Roblox (-Y dans Blender). Si l'import n'arrive pas à la bonne taille, multiplier par "
                  "taille_studs.x_largeur / largeur importée (contrôle : distance Charniere_A-Charniere_B).",
        "taille_studs": {"x_largeur": round(mx.x - mn.x, 3), "y_hauteur": round(mx.z - mn.z, 3),
                         "z_profondeur": round(mx.y - mn.y, 3)},
        "pieces": {},
        "marqueurs_blender": {n: [round(x, 4) for x in p] for n, p in mk.items()},
        "marqueurs_roblox": {n: vers_roblox(p) for n, p in mk.items()},
        "charniere": {
            "axe": "Marqueur_Charniere_A -> Marqueur_Charniere_B",
            "axe_roblox": vers_roblox(list((B - A).normalized())),
            "distance_A_B_studs": round((B - A).length, 3),
            "ouverture": "rotation POSITIVE (main droite) autour de l'axe A -> B, pivot = Marqueur_Charniere_A : "
                         "le bord avant du couvercle monte puis part vers l'arrière. Roblox : "
                         "pivot = CFrame.new(A.Position) ; couvercle.CFrame = pivot * CFrame.fromAxisAngle("
                         "(B.Position - A.Position).Unit, math.rad(angle)) * pivot:Inverse() * couvercleFerme",
            "angle_rendu_ouverte_deg": 110,
            "angle_max_sans_collision_deg": angle_libre,
            "pieces_qui_tournent": ["Couvercle"],
        },
        "serrure": "cadenas d'acier trapu dont l'anse passe dans le piton du moraillon (le moraillon est sur le "
                   "Couvercle) : il saute (et peut tourner) avant que le couvercle s'ouvre",
        "animations": [],
        "textures": {"Couleur": "%s_Couleur.png" % ID, "Normale": "%s_Normale.png" % ID,
                     "Rugosite": "%s_Rugosite.png" % ID, "Metal": "%s_Metal.png" % ID,
                     "sur": ["Corps", "Couvercle", "Serrure"],
                     "note": "un seul atlas 1024 pour les 3 pièces (SurfaceAppearance identique) ; normale tangente "
                             "OpenGL (Y+) ; Metal <= 0,22 partout ; les Neon_* n'ont pas de texture",
                     "studs_par_pixel": round(tex_s, 4)},
        "accent_vitrine": list(ACCENT),
        "triangles_total": sum(tri.values()),
        "controle_fbx": {"distance_A_B_reimport": round(verif[0], 4) if verif[0] else None, "objets": verif[1]},
    }
    for n, o in pieces.items():
        e = {"triangles": tri[n]}
        if n == "Corps":
            e["role"] = "fixe (tout ce qui ne bouge pas)"
        elif n == "Couvercle":
            e["role"] = "s'ouvre autour de la charnière (avec le moraillon)"
        elif n == "Serrure":
            e["role"] = "saute à l'ouverture (cadenas)"
        else:
            e["role"] = "Neon : le jeu choisit la couleur (rareté)"
            e["suit"] = suit.get(n, "Corps")
        pmn, pmx, _ = boite_englobante([o])
        e["centre_blender"] = [round(x, 3) for x in (pmn + pmx) / 2]
        fiche["pieces"][n] = e
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    return fiche


# =====================================================================================================  PRINCIPAL
def principal():
    t0 = time.time()
    quels = ["vitrine", "sombre", "ouverte", "gros_plan", "lobby", "icone", "comparaison"]
    for a in ARGS:
        if a.startswith("--rendus="):
            quels = a.split("=", 1)[1].split(",")
    if "--sans-rendu" in ARGS:
        quels = []
    sc = bpy.context.scene
    for o in list(bpy.data.objects):                  # fichier d'usine : cube, caméra, lampe
        bpy.data.objects.remove(o, do_unlink=True)
    sc.name = SCENE
    sc.world = bpy.data.worlds.new(PRE + "Monde")
    A = construire(SCENE, appliquer=True)
    objs = assembler(A)
    for n, o in objs.items():
        if not n.startswith("Marqueur"):
            print("   %-16s %6d triangles" % (n, triangles(o)))
    total = sum(triangles(o) for n, o in objs.items() if not n.startswith("Marqueur"))
    print("   TOTAL %d triangles (budget 8000)" % total)
    tex = [objs[n] for n in ("Corps", "Couvercle", "Serrure")]
    uv_atlas(tex)
    s = taille_texel(tex)
    print("   texel : %.4f stud/px (%.0f px/stud)" % (s, 1 / s))
    mn, mx, _ = boite_englobante([o for n, o in objs.items() if not n.startswith("Marqueur")])
    D = cuire_donnees(tex, ecarter=[objs["Serrure"], objs["Couvercle"]])
    C, R, M, Nrm = peindre(D, s, mx.z - mn.z)
    texture_png(os.path.join(DOSSIER, ID + "_Couleur.png"), C)
    texture_png(os.path.join(DOSSIER, ID + "_Rugosite.png"), np.repeat(R[..., None], 3, -1))
    texture_png(os.path.join(DOSSIER, ID + "_Metal.png"), np.repeat(M[..., None], 3, -1))
    texture_png(os.path.join(DOSSIER, ID + "_Normale.png"), Nrm)
    mc = mat_cuit(PRE + "Caisse")
    for n in ("Corps", "Couvercle", "Serrure"):
        objs[n].data.materials.clear()
        objs[n].data.materials.append(mc)
    for n, o in objs.items():
        if n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon_rendu("Neon", ACCENT, 4.0))
    angle = angle_max_libre(objs)
    print("   ouverture libre jusqu'à %d°" % angle)
    print("   contacts caisse fermée :", collisions_fermee(objs))
    print("   taille : %.3f x %.3f x %.3f (l x h x p)" % (mx.x - mn.x, mx.z - mn.z, mx.y - mn.y))
    if not RAPIDE:
        fbx = os.path.join(DOSSIER, "Caisse_%s.fbx" % ID)
        exporter_fbx(objs, fbx)
        verif = verifier_fbx(fbx)
        print("   réimport FBX : A-B = %s ; objets %s" % (verif[0], verif[1]))
        ecrire_fiche(objs, angle, s, verif)
    rendus(objs, quels)
    print("STARTER fini en %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    principal()
