# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- LOBBY v2 « façon Arène » : la caisse BOUNTY (BOUNTY CRATE, 4 000 pièces). 2026-12-12.
Contrat : docs/lobby_v2/CONTRAT_CAISSES_V2.md ; règles Blender : docs/lobby_v2/REGLES_BLENDER.md.

Coffre de prime : laque violette en larges planches bombées, ferrures d'or épaisses et arrondies, couvercle bombé,
grosse gemme sertie dans une coupelle d'or sur le devant du dôme (Neon_Gemme_C), étoile de shérif en or à boules
qui verrouille la jointure (Serrure : elle saute à l'ouverture), liseré lumineux entre corps et couvercle
(Neon_Fente), fond lumineux (Neon_Interieur), velours capitonné dedans et sous le couvercle.

DIRECT (Blender du user ; scène CV2_Bounty seulement ; tout est préfixé CV2_Bounty_ ; la scène affichée ne change pas) :
    p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\lobby\\caisses_v2\\Bounty\\caisse_Bounty.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "direct", "ETAPE": 6})
  ETAPE 1..6 : construit la caisse jusqu'à l'étape (matériaux d'aperçu, pas de cuisson ni d'export) ;
  ETAPE "final" : charge la caisse finie (textures cuites) depuis Bounty_final.blend (écrit par le headless).
HEADLESS (construction + UV + cuisson + peinture numpy + FBX + fiche + rendus + icône) :
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier> -- [--rapide]
  --rapide : rendus d'aperçu (peu d'échantillons). --sans-rendus : pas de rendus.

Unités : 1 unité Blender = 1 stud. Avant de la caisse = -Y, haut = +Z ; Roblox (x, y, z) = Blender (x, z, -y).
"""
import bpy
import bmesh
import math
import os
import sys
import json
import time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

ID = "Bounty"
NOM_JEU = "BOUNTY CRATE"
SCENE = "CV2_" + ID
PFX = SCENE + "_"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v2\Bounty"
V1_VITRINE = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses\Bounty\rendus\vitrine.png"
FINAL_BLEND = os.path.join(DOSSIER, "Bounty_final.blend")
RES = 1024
ECH = 12.0
HEADLESS = (__name__ == "__main__") and bpy.app.background
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS
SANS_RENDUS = "--sans-rendus" in ARGS

ACCENT = (165, 90, 245)        # EPIC : couleur des néons au repos (vitrine)
OUVERTURE = (255, 165, 40)     # LEGENDARY : néons du rendu « ouverte »
ENCRE = (30, 22, 34)           # contour des icônes du lobby
AZ, EL = -35.0, 22.0           # caméra commune des icônes (3/4 gauche)

SC = None
COL = None
PIECES = {}
MATS = {}
ZID = {}
ZONE_DE = {}
NEON_MATS = {}


# =====================================================================================================  OUTILS
def lin(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def c01(c):
    return np.array(c[:3], np.float32) / 255.0


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def preparer_scene(nom):
    """ma scène + ma collection ; supprime seulement MES objets / datablocks (préfixe)"""
    global SC, COL
    if HEADLESS:
        SC = bpy.context.scene
        SC.name = nom
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        SC = bpy.data.scenes.get(nom) or bpy.data.scenes.new(nom)
    COL = bpy.data.collections.get(nom)
    if COL is None:
        COL = bpy.data.collections.new(nom)
    if COL.name not in [c.name for c in SC.collection.children]:
        SC.collection.children.link(COL)
    for o in list(COL.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.lights, bpy.data.cameras, bpy.data.materials, bpy.data.images):
        for x in list(coll):
            if x.name.startswith(PFX) and x.users == 0:
                coll.remove(x)
    if SC.world is None or not SC.world.name.startswith(PFX):
        SC.world = bpy.data.worlds.get(PFX + "Monde") or bpy.data.worlds.new(PFX + "Monde")
    SC.unit_settings.scale_length = 1.0
    SC.render.film_transparent = False
    for d in (PIECES, MATS, ZID, ZONE_DE, NEON_MATS):
        d.clear()


def lier(o):
    COL.objects.link(o)
    return o


APERCU = {"Trou": (36, 10, 60), "Violet": (118, 48, 208), "Violet_Dome": (128, 56, 220), "Dessous": (52, 20, 90),
          "Dessous_C": (104, 42, 176), "Interieur": (92, 36, 156), "Or": (255, 188, 40), "Or_Fonce": (226, 140, 28),
          "Or_Rivet": (255, 214, 90), "Or_Etoile": (255, 200, 50), "Or_Serrure": (255, 205, 70)}


def mat_zone(z):
    if z not in MATS:
        m = bpy.data.materials.new(PFX + "Z_" + z)
        c = lin(APERCU.get(z, (200, 200, 200)))
        b = bsdf(m)
        b.inputs["Base Color"].default_value = c
        b.inputs["Roughness"].default_value = 0.32
        b.inputs["Metallic"].default_value = 0.3 if z.startswith("Or") else 0.0
        m.diffuse_color = c
        ZID[z] = len(ZID) + 1
        MATS[z] = m
        ZONE_DE[m.name] = z
    return MATS[z]


def mat_neon(nom, couleur, force=4.0):
    m = bpy.data.materials.new(PFX + nom)
    b = bsdf(m)
    c = lin(couleur)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    b.inputs["Roughness"].default_value = 0.3
    m.diffuse_color = c
    return m


# ------------------------------------------------------------------------------------------- géométrie (bmesh)
def _pt(p, a, axe):
    if axe == "z":
        return (p[0], p[1], a)
    if axe == "x":
        return (a, p[0], p[1])
    return (p[0], a, p[1])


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


def decaler_ligne(pts, t):
    """décale une polyligne ouverte de t vers sa gauche (t < 0 : vers la droite)"""
    P = [Vector(p) for p in pts]
    res = []
    for i in range(len(P)):
        ds = []
        if i > 0:
            ds.append((P[i] - P[i - 1]).normalized())
        if i < len(P) - 1:
            ds.append((P[i + 1] - P[i]).normalized())
        ns = [Vector((-d.y, d.x)) for d in ds]
        nm = sum(ns, Vector((0, 0))).normalized()
        k = 1.0 / max(0.35, nm.dot(ns[0]))
        res.append(P[i] + nm * t * k)
    return [(v.x, v.y) for v in res]


def rect(X, Y, c=0.0):
    if c <= 0:
        return [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    return [(-X + c, -Y), (X - c, -Y), (X, -Y + c), (X, Y - c), (X - c, Y), (-X + c, Y), (-X, Y - c), (-X, -Y + c)]


def bm_boite(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    return bm


def bm_prisme(profil, a0, a1, axe="z"):
    bm = bmesh.new()
    bas = [bm.verts.new(_pt(p, a0, axe)) for p in profil]
    haut = [bm.verts.new(_pt(p, a1, axe)) for p in profil]
    n = len(profil)
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(haut)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.connect_verts_concave(bm, faces=bm.faces)
    return bm


def bm_bande(ext, intr, a0, a1, axe="z", ferme=False):
    bm = bmesh.new()
    lay = bm.verts.layers.int.new("ext")             # côté visible : seul biseauté (biseau « ext »)
    n = len(ext)
    eb = [bm.verts.new(_pt(p, a0, axe)) for p in ext]
    eh = [bm.verts.new(_pt(p, a1, axe)) for p in ext]
    ib = [bm.verts.new(_pt(p, a0, axe)) for p in intr]
    ih = [bm.verts.new(_pt(p, a1, axe)) for p in intr]
    for v in eb + eh:
        v[lay] = 1
    m = n if ferme else n - 1
    for i in range(m):
        j = (i + 1) % n
        bm.faces.new((eb[i], eb[j], eh[j], eh[i]))
        bm.faces.new((ih[i], ih[j], ib[j], ib[i]))
        bm.faces.new((eh[i], eh[j], ih[j], ih[i]))
        bm.faces.new((ib[i], ib[j], eb[j], eb[i]))
    if not ferme:
        bm.faces.new((eb[0], eh[0], ih[0], ib[0]))
        bm.faces.new((eb[-1], ib[-1], ih[-1], eh[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_anneau(ext, intr, z0, z1):
    return bm_bande(ext, intr, z0, z1, "z", ferme=True)


def bm_coque(profil, z0, z1, t):
    """caisse ouverte : murs extérieurs + fond + rebord"""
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
    """murs intérieurs, normales vers l'intérieur"""
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[j], vb[i], vh[i], vh[j]))
    return bm


def bm_cyl(c, axe, r, L, n=12, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r,
                          radius2=r if r2 is None else r2, depth=L)
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axe).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot, verts=bm.verts)
    return bm


def bm_sphere(c, r, u=8, v=6, ech=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    for x in bm.verts:
        x.co = Vector((x.co.x * ech[0], x.co.y * ech[1], x.co.z * ech[2])) + Vector(c)
    return bm


def bm_bouton(c, axe, r, h=0.55, u=10, v=4):
    """rivet cartoon : demi-sphère aplatie posée sur la surface (c = point de la surface, axe = normale)"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    bmesh.ops.delete(bm, geom=[x for x in bm.verts if x.co.z < -1e-4], context="VERTS")
    for x in bm.verts:
        x.co.z *= h
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    a = Vector(axe).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(a).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c) - a * 0.012) @ rot, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_gemme(c, axe, r, h_haut, h_bas, n=12):
    """gemme taillée : table, couronne, culasse en pointe (facettes nettes)"""
    a = Vector(axe).normalized()
    t1 = a.orthogonal().normalized()
    t2 = a.cross(t1)
    bm = bmesh.new()
    C = Vector(c)
    table = [bm.verts.new(C + a * h_haut + (t1 * math.cos(2 * math.pi * (i + 0.5) / n) +
                                            t2 * math.sin(2 * math.pi * (i + 0.5) / n)) * r * 0.56) for i in range(n)]
    rond = [bm.verts.new(C + (t1 * math.cos(2 * math.pi * i / n) + t2 * math.sin(2 * math.pi * i / n)) * r)
            for i in range(n)]
    pointe = bm.verts.new(C - a * h_bas)
    bm.faces.new(table)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rond[i], rond[j], table[i]))
        bm.faces.new((table[i], rond[j], table[j]))
        bm.faces.new((rond[j], rond[i], pointe))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_etoile(r_ext, r_int, ep, relief, n=5):
    """étoile de shérif à facettes : dos plat (z = 0), flancs d'épaisseur ep, pyramide de hauteur relief (+z)"""
    bm = bmesh.new()
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + i * math.pi / n
        r = r_ext if i % 2 == 0 else r_int
        pts.append((r * math.cos(a), r * math.sin(a)))
    dos = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    face = [bm.verts.new((x, y, ep)) for x, y in pts]
    sommet = bm.verts.new((0.0, 0.0, ep + relief))
    centre = bm.verts.new((0.0, 0.0, 0.0))
    m = 2 * n
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new((dos[i], dos[j], face[j], face[i]))
        bm.faces.new((face[i], face[j], sommet))
        bm.faces.new((dos[j], dos[i], centre))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def transformer(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    return bm


def coin_L(X, Y, e, ti, a, sx, sy):
    """cornière en L autour du coin (sx*X, sy*Y) : e = débord extérieur, ti = profondeur dans le mur, a = ailes"""
    ext = [(X + e, Y - a), (X + e, Y + e), (X - a, Y + e)]
    intr = [(X - ti, Y - a), (X - ti, Y - ti), (X - a, Y - ti)]
    f = lambda p: (p[0] * sx, p[1] * sy)
    return [f(p) for p in ext], [f(p) for p in intr]


# ------------------------------------------------------------------------------------- pièces + modificateurs
def ajouter(piece, bm, zone, biseau=0.0, seg=2, angle=35, zones_faces=None, lisse=True, ext=False):
    """ext = True : seules les arêtes du côté visible d'une bande (sommets marqués « ext ») sont biseautées"""
    zs = [zone]
    if ext:
        if bm.edges.layers.float.get("bevel_weight_edge") is None:
            bm.edges.layers.float.new("bevel_weight_edge")
        lay = bm.verts.layers.int.get("ext")
        bw = bm.edges.layers.float.get("bevel_weight_edge")
        for e in bm.edges:
            if (len(e.link_faces) == 2 and e.verts[0][lay] and e.verts[1][lay]
                    and e.calc_face_angle(0.0) >= math.radians(angle)):
                e[bw] = 1.0
    if zones_faces:
        for f in bm.faces:
            z = zones_faces(f)
            if z and z not in zs:
                zs.append(z)
            f.material_index = zs.index(z) if z else 0
    for f in bm.faces:
        f.smooth = lisse
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < math.radians(angle)
        else:
            e.smooth = False
    me = bpy.data.meshes.new(PFX + piece + "_tmp")
    bm.to_mesh(me)
    bm.free()
    for z in zs:
        me.materials.append(NEON_MATS[z] if z in NEON_MATS else mat_zone(z))
    o = lier(bpy.data.objects.new(PFX + piece + "_tmp", me))
    if biseau > 0:
        b = o.modifiers.new("Biseau", "BEVEL")
        b.width = biseau
        b.segments = seg
        if ext:
            b.limit_method = "WEIGHT"
        else:
            b.limit_method = "ANGLE"
            b.angle_limit = math.radians(angle)
        b.use_clamp_overlap = True
        b.harden_normals = False
    if lisse:
        w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
        w.keep_sharp = True
        w.mode = "FACE_AREA"
    PIECES.setdefault(piece, []).append(o)
    return o


def appliquer_et_assembler():
    vl = SC.view_layers[0]
    vl.update()
    dg = vl.depsgraph
    for lst in PIECES.values():
        for o in lst:
            if o.modifiers:
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
                vieux = o.data
                o.modifiers.clear()
                o.data = me
                bpy.data.meshes.remove(vieux)
                me.name = PFX + "tmp"
    objs = {}
    for piece, lst in PIECES.items():
        if len(lst) > 1:
            with bpy.context.temp_override(scene=SC, view_layer=vl, active_object=lst[0], object=lst[0],
                                           selected_objects=lst, selected_editable_objects=lst):
                bpy.ops.object.join()
        o = lst[0]
        o.name = PFX + piece
        o.data.name = PFX + piece
        objs[piece] = o
    return objs


def marqueur(nom, pos):
    bm = bm_boite(-0.05, 0.05, -0.05, 0.05, -0.05, 0.05)
    me = bpy.data.meshes.new(PFX + nom)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.get(PFX + "Marqueur") or bpy.data.materials.new(PFX + "Marqueur")
    me.materials.append(m)
    o = lier(bpy.data.objects.new(PFX + nom, me))
    o.data.transform(Matrix.Translation(Vector(pos)))
    o.hide_render = True
    return o


def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# =====================================================================================================  LA CAISSE
X, Y = 2.12, 1.42          # demi-largeur / demi-profondeur du coffre (bois)
ZB, ZH = 0.20, 1.76        # bas / haut du corps
GAP = 0.05                 # jour entre corps et couvercle (le liseré lumineux s'y voit)
ZL = ZH + GAP              # bas du couvercle
ZS = ZH + GAP / 2          # hauteur de la jointure (centre de l'étoile, axe des charnières)
JUPE = 0.24
ZC = ZL + JUPE             # naissance du dôme
HD = 1.06                  # hauteur du dôme
PEXP = 2.5                 # dôme en super-ellipse (un peu « carré », cartoon)
T = 0.26                   # épaisseur des parois
E1, E2 = 0.07, 0.10        # débords : ceintures / ferrures en relief
ZF = 0.56                  # fond de la cavité
CH_Y = Y + 0.14            # axe des charnières (à l'arrière)
XS = 1.02                  # sangles du couvercle et du corps (et charnières)
Z_ETOILE = ZS - 0.12       # centre de l'étoile-serrure (à cheval sur la jointure)
A_GEMME = None             # angle du dôme où est sertie la gemme (calculé)


def dome(a, d=0.0):
    """point (y, z) du profil du dôme à l'angle a (0 = arrière, pi = avant), décalé de d vers l'extérieur"""
    k = 2.0 / PEXP
    c, s = math.cos(a), math.sin(a)
    y = Y * math.copysign(abs(c) ** k, c)
    z = ZC + HD * abs(s) ** k
    if d:
        ny, nz = dome_normale(a)
        y, z = y + ny * d, z + nz * d
    return (y, z)


def dome_normale(a):
    e = 1e-4
    y0, z0 = dome(min(max(a - e, 0.0), math.pi))
    y1, z1 = dome(min(max(a + e, 0.0), math.pi))
    ty, tz = y1 - y0, z1 - z0
    l = math.hypot(ty, tz)
    return (tz / l, -ty / l)


def arc(n=21):
    return [dome(a) for a in np.linspace(0, math.pi, n)]


def angle_gemme(elev=50.0):
    """angle du dôme dont la normale monte de « elev » degrés au-dessus de l'horizontale (côté avant)"""
    best, ab = 1e9, math.pi * 0.6
    for a in np.linspace(math.pi / 2, math.pi, 400):
        ny, nz = dome_normale(a)
        el = math.degrees(math.atan2(nz, -ny))
        if abs(el - elev) < best:
            best, ab = abs(el - elev), a
    return float(ab)


def construire_caisse(etape=99):
    global A_GEMME
    for n in ("Neon_Fente", "Neon_Interieur", "Neon_Gemme_C", "Neon_Gemmes_C"):
        NEON_MATS[n] = mat_neon("NeonZ_" + n, ACCENT)
    # ---------------------------------------------------------------- 1. le coffre nu + pieds + cavité
    for sx in (-1, 1):
        for sy in (-1, 1):
            ajouter("Corps", bm_cyl((sx * (X - 0.24), sy * (Y - 0.22), (ZB + 0.06) / 2), (0, 0, 1), 0.25, ZB + 0.06,
                                    14, r2=0.31), "Or_Fonce", 0.075, 2)
    ajouter("Corps", bm_coque(rect(X, Y), ZB, ZH, T), "Violet", 0.09, 3,
            zones_faces=lambda f: "Dessous" if f.normal.z < -0.9 else None)
    cav = rect(X - T, Y - T)
    ajouter("Corps", bm_cuve(cav, ZF, ZH), "Interieur", 0.0)
    ajouter("Neon_Interieur", bm_prisme(cav, ZF - 0.04, ZF, "z"), "Neon_Interieur", 0, lisse=False)
    # ---------------------------------------------------------------- 2. ferrures du corps
    if etape >= 2:
        for z0, z1 in ((ZB - 0.02, ZB + 0.30), (ZH - 0.27, ZH)):
            ajouter("Corps", bm_anneau(rect(X + E1, Y + E1), rect(X - 0.02, Y - 0.02), z0, z1), "Or", 0.035, 3, ext=True)
        for sx in (-1, 1):
            for sy in (-1, 1):
                e, i = coin_L(X, Y, E2, 0.22, 0.42, sx, sy)
                ajouter("Corps", bm_bande(e, i, ZB + 0.01, ZH - 0.02), "Or", 0.045, 3, ext=True)
                ajouter("Corps", bm_bouton((sx * (X + E2), sy * (Y - 0.21), 0.99), (sx, 0, 0), 0.08), "Or_Rivet", 0,
                        angle=70)
                if sy < 0:
                    for z in (0.80, 1.18):
                        ajouter("Corps", bm_bouton((sx * (X - 0.21), sy * (Y + E2), z), (0, sy, 0), 0.075),
                                "Or_Rivet", 0, angle=70)
        for xs in (-XS, XS):          # sangles du corps (prolongent celles du couvercle)
            for sy in (-1, 1):
                e = [(xs - 0.17, sy * (Y + 0.09)), (xs + 0.17, sy * (Y + 0.09))]
                i = [(xs - 0.17, sy * (Y - 0.02)), (xs + 0.17, sy * (Y - 0.02))]
                if sy > 0:
                    e, i = e[::-1], i[::-1]
                ajouter("Corps", bm_bande(e, i, ZB - 0.01, ZH - 0.01), "Or", 0.04, 2, ext=True)
                if sy < 0:
                    for z in (0.80, 1.18):
                        ajouter("Corps", bm_bouton((xs, -(Y + 0.09), z), (0, -1, 0), 0.07), "Or_Rivet", 0, angle=70)
        for xs in (-XS, XS):          # charnières (côté corps)
            ajouter("Corps", bm_boite(xs - 0.21, xs + 0.21, Y - 0.02, Y + 0.12, 1.30, ZH - 0.02), "Or_Fonce", 0.035, 2)
            ajouter("Corps", bm_cyl((xs, CH_Y, ZS), (1, 0, 0), 0.12, 0.42, 12), "Or_Fonce", 0.03, 2)
        ajouter("Neon_Fente", bm_anneau(rect(X - 0.03, Y - 0.03), rect(X - 0.12, Y - 0.12), ZH - 0.05,
                                        ZL - 0.008), "Neon_Fente", 0, lisse=False)
    # ---------------------------------------------------------------- 3. couvercle bombé
    if etape >= 3:
        prof = [(-Y, ZL), (Y, ZL)] + arc()
        ajouter("Couvercle", bm_prisme(prof, -X, X, "x"), "Violet_Dome", 0.12, 3, angle=30,
                zones_faces=lambda f: "Dessous_C" if f.normal.z < -0.9 else None)
    # ---------------------------------------------------------------- 4. ferrures du couvercle
    if etape >= 4:
        ligne = [(Y, ZL + 0.012)] + arc(17) + [(-Y, ZL + 0.012)]
        ajouter("Couvercle", bm_anneau(rect(X + E1, Y + E1), rect(X - 0.02, Y - 0.02), ZL, ZL + 0.25), "Or",
                0.035, 3, ext=True)
        l_e, l_i = decaler_ligne(ligne, -E2), decaler_ligne(ligne, 0.30)
        for x0, x1 in ((X - 0.32, X + 0.08), (-X - 0.08, -X + 0.32)):
            ajouter("Couvercle", bm_bande(l_e, l_i, x0, x1, "x"), "Or", 0.045, 2, angle=30, ext=True)
        s_e, s_i = decaler_ligne(ligne, -E2), decaler_ligne(ligne, 0.03)
        for xs in (-XS, XS):
            ajouter("Couvercle", bm_bande(s_e, s_i, xs - 0.18, xs + 0.18, "x"), "Or", 0.045, 2, angle=30, ext=True)
        for xs in (-(X - 0.12), X - 0.12):
            for a in (0.55, math.pi / 2, math.pi - 0.55):
                y, z = dome(a, E2)
                ny, nz = dome_normale(a)
                ajouter("Couvercle", bm_bouton((xs, y, z), (0, ny, nz), 0.08), "Or_Rivet", 0, angle=70)
        for xs in (-XS, XS):
            for a in (math.pi - 0.42, math.pi - 1.05):
                y, z = dome(a, E2)
                ny, nz = dome_normale(a)
                ajouter("Couvercle", bm_bouton((xs, y, z), (0, ny, nz), 0.075), "Or_Rivet", 0, angle=70)
    # ---------------------------------------------------------------- 5. serrure : étoile de shérif
    if etape >= 5:
        C0 = Vector((0.0, -(Y + 0.09) - 0.004, Z_ETOILE))
        M = Matrix.Translation(C0) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        r_ext, ep = 0.70, 0.14
        ajouter("Serrure", transformer(bm_etoile(r_ext, 0.33, ep, 0.18), M), "Or_Etoile", 0.022, 2, angle=40)
        for i in range(5):
            a = math.pi / 2 + i * 2 * math.pi / 5
            p = M @ Vector(((r_ext + 0.02) * math.cos(a), (r_ext + 0.02) * math.sin(a), ep * 0.55))
            ajouter("Serrure", bm_sphere(p, 0.11, 10, 6), "Or_Rivet", 0, angle=70)
        ajouter("Serrure", transformer(bm_cyl((0, 0, 0.245), (0, 0, 1), 0.22, 0.21, 16), M), "Or_Serrure", 0.035, 2)
        cle = [(0.06 * math.cos(a), 0.035 + 0.06 * math.sin(a)) for a in np.linspace(math.radians(-60),
                                                                                       math.radians(240), 13)]
        cle += [(-0.05, -0.115), (0.05, -0.115)]
        ajouter("Serrure", transformer(bm_prisme(cle, 0.335, 0.3535, "z"), M), "Trou", 0.0, lisse=False)
    # ---------------------------------------------------------------- 6. gemme sertie sur le dôme
    if etape >= 6:
        A_GEMME = angle_gemme(58.0)
        y, z = dome(A_GEMME)
        ny, nz = dome_normale(A_GEMME)
        P, N = Vector((0.0, y, z)), Vector((0.0, ny, nz))
        ajouter("Couvercle", bm_cyl(P - N * 0.10, N, 0.44, 0.36, 20, r2=0.60), "Or", 0.06, 3)
        ajouter("Couvercle", bm_cyl(P + N * 0.12, N, 0.49, 0.12, 20), "Or_Rivet", 0.045, 2)
        ajouter("Neon_Gemme_C", bm_gemme(P + N * 0.24, N, 0.42, 0.19, 0.24, 12), "Neon_Gemme_C", 0, lisse=False)
        t1 = Vector((1, 0, 0))
        t2 = N.cross(t1).normalized()
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            p = P + N * 0.24 + (t1 * math.cos(a) + t2 * math.sin(a)) * 0.42
            ajouter("Couvercle", bm_sphere(p, 0.08, 8, 6), "Or_Rivet", 0, angle=70)
        zb = (ZL + 0.25 + ZC + HD - 0.30) / 2 + 0.05          # médaillons des flancs du couvercle
        for sx in (-1, 1):
            c = Vector((sx * X, 0.0, zb))
            ax = Vector((sx, 0, 0))
            ajouter("Couvercle", bm_cyl(c - ax * 0.03, ax, 0.27, 0.16, 16), "Or", 0.045, 2)
            ajouter("Neon_Gemmes_C", bm_gemme(c + ax * 0.045, ax, 0.19, 0.08, 0.10, 8), "Neon_Gemmes_C", 0,
                    lisse=False)
    cfg = dict(
        charniere_A=(XS + 0.21, CH_Y, ZS), charniere_B=(-(XS + 0.21), CH_Y, ZS), rayon_charniere=0.13,
        centre_cavite=(0.0, 0.0, 1.05), avant=(0.0, -(Y + E2) - 1.0, None),
        note_serrure="étoile de shérif en or (à boules, facettes, trou de serrure au centre) posée sur la jointure "
                     "avant : elle saute avant l'ouverture",
    )
    return cfg


def suit(nom):
    return "Couvercle" if nom.endswith("_C") or nom == "Couvercle" else ("Serrure" if nom == "Serrure" else "Corps")


def construire(nom_scene=SCENE, etape=99):
    t0 = time.time()
    preparer_scene(nom_scene)
    cfg = construire_caisse(etape)
    objs = appliquer_et_assembler()
    if etape >= 6:
        mn, mx, _ = boite_englobante(list(objs.values()))
        av = list(cfg["avant"])
        av[2] = (mn.z + mx.z) / 2
        for nom, p in (("Marqueur_Charniere_A", cfg["charniere_A"]), ("Marqueur_Charniere_B", cfg["charniere_B"]),
                       ("Marqueur_Centre", (0.0, 0.0, (mn.z + mx.z) / 2)), ("Marqueur_Dessous", (0.0, 0.0, mn.z)),
                       ("Marqueur_Avant", av)):
            objs[nom] = marqueur(nom, p)
    tot = 0
    for n, o in objs.items():
        if not n.startswith("Marqueur"):
            tot += triangles(o)
            print("   %-16s %6d triangles" % (n, triangles(o)))
    print("   TOTAL %d triangles (budget 8000) ; étape %s ; %.1f s" % (tot, etape, time.time() - t0))
    return objs, cfg


# =====================================================================================================  UV + BAKE
def gpu():
    SC.render.engine = "CYCLES"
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
                    SC.cycles.device = "GPU"
                    return backend
            except Exception:
                continue
    except Exception:
        pass
    SC.cycles.device = "CPU"
    return "CPU"


def _mode_edition(objs, fn):
    vl = SC.view_layers[0]
    for o in SC.objects:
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


REDUCTION_UV = {"Dessous": 0.3, "Interieur": 0.5, "Dessous_C": 0.75}


def uv_atlas(tex):
    _mode_edition(tex, lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(52), island_margin=0.002,
                                                        area_weight=0.0, correct_aspect=True,
                                                        scale_to_bounds=False))
    for o in tex:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        noms = [ZONE_DE.get(s.material.name, "") if s.material else "" for s in o.material_slots]
        for ilot in _ilots(bm, uvl):
            k = 1.0
            for f in ilot:
                kf = REDUCTION_UV.get(noms[f.material_index], 1.0)
                if f.normal.z < -0.7 and f.calc_center_median().z < 0.45:
                    kf = 0.3
                k = kf if f is ilot[0] else max(k, kf)
            if k < 1.0:
                uvs = [l[uvl] for f in ilot for l in f.loops]
                c = sum((u.uv for u in uvs), Vector((0, 0))) / len(uvs)
                for u in uvs:
                    u.uv = c + (u.uv - c) * k
        bm.to_mesh(o.data)
        bm.free()
    _mode_edition(tex, lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="SCALED",
                                                       margin=0.0045, shape_method="CONCAVE"))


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
    zid = ZID.get(ZONE_DE.get(m.name, ""), 0)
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
        bv.inputs["Radius"].default_value = 0.045
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        nt.links.new(bv.outputs["Normal"], d.inputs[0])
        nt.links.new(g.outputs["True Normal"], d.inputs[1])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "SUBTRACT"
        mm.inputs[0].default_value = 1.0
        nt.links.new(d.outputs["Value"], mm.inputs[1])
        nt.links.new(mm.outputs[0], em.inputs["Color"])


def cuire_donnees(tex, groupes_ecartes):
    """cartes de données (float) : id de zone, position, normale lissée, arêtes, AO.
    groupes_ecartes : groupes d'objets éloignés ENSEMBLE pendant l'AO (couvercle + ses néons ; serrure)"""
    gpu()
    SC.render.bake.margin = 10
    vl = SC.view_layers[0]
    for o in SC.objects:
        o.select_set(False)
    for o in tex:
        o.select_set(True)
    vl.objects.active = tex[0]
    mats = []
    for o in tex:
        for s in o.material_slots:
            if s.material and s.material not in mats:
                mats.append(s.material)
    res = {}
    SC.world.light_settings.distance = 0.7
    for quoi, typ, ech in (("id", "EMIT", 1), ("pos", "EMIT", 1), ("nor", "EMIT", 1), ("bord", "EMIT", 16),
                           ("ao", "AO", 160)):
        t0 = time.time()
        img = bpy.data.images.new(PFX + "D_" + quoi, RES, RES, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in mats:
            _passe(m, quoi, img)
        SC.cycles.samples = ech
        if quoi == "ao":
            for k, g in enumerate(groupes_ecartes):
                for o in g:
                    o.matrix_world = Matrix.Translation((0, 0, 40 + 25 * k)) @ o.matrix_world
        bpy.ops.object.bake(type=typ, margin=10, margin_type="EXTEND", use_clear=True)
        if quoi == "ao":
            for g in groupes_ecartes:
                for o in g:
                    o.matrix_world = Matrix.Identity(4)
        a = np.empty(RES * RES * 4, np.float32)
        img.pixels.foreach_get(a)
        res[quoi] = a.reshape(RES, RES, 4)
        bpy.data.images.remove(img)
        print("   bake %-5s %.1f s" % (quoi, time.time() - t0))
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


def mix(a, b, t):
    t = np.asarray(t, dtype=np.float32)
    if a.ndim == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def rampe(t, pts):
    t = np.clip(t, 0, 1)
    pos = [p for p, _ in pts]
    cols = [c01(c) for _, c in pts]
    return np.stack([np.interp(t, pos, [c[k] for c in cols]) for k in range(3)], axis=-1).astype(np.float32)


LK = np.array([-0.55, -0.50, 0.67], np.float32)
LK /= np.linalg.norm(LK)         # lumière clé peinte (haut gauche, comme les icônes)


class Toile:
    def __init__(self, P, N, B, AO):
        self.P, self.N, self.B, self.AO = P, N, B, AO
        ax = np.abs(N)
        self.dom = np.argmax(ax, axis=1)
        self.u = np.where(self.dom == 0, P[:, 1], P[:, 0])
        self.v = np.where(self.dom == 2, P[:, 1], P[:, 2])
        n = len(P)
        self.C = np.zeros((n, 3), np.float32)
        self.R = np.full(n, 0.6, np.float32)
        self.M = np.zeros(n, np.float32)
        self.H = np.zeros(n, np.float32)


def lumiere_peinte(T, f=1.0):
    up = T.N[:, 2]
    k = np.clip(T.N @ LK, 0, 1)
    return 0.90 + f * (0.10 * np.clip(up, 0, 1) - 0.16 * np.clip(-up, 0, 1) + 0.10 * k)


def f_laque(T, bas, haut, sombre, clair, largeur=0.33, orig=0.0, dome=False, var=0.025, rugo=0.30, seed=5,
            reflet=0.0, z0=ZB, z1=ZH):
    """bois laqué cartoon : larges planches bombées, joints sombres francs, arête claire, vernis ;
    dégradé doux de « bas » (indigo profond) à « haut » (violet vif) selon la hauteur"""
    P, N = T.P, T.N
    if dome:
        phi = np.arctan2((P[:, 2] - ZC) / HD, P[:, 1] / Y)
        bout = np.abs(N[:, 0]) > 0.6
        v = np.where(bout, P[:, 2] - orig, (phi - math.pi / 2) * (Y + HD) / 2 + largeur / 2)
        plat = np.zeros(len(P), bool)
    else:
        phi = None
        bout = np.zeros(len(P), bool)
        v = P[:, 2] - orig
        plat = np.abs(N[:, 2]) > 0.8
    t = v / largeur
    k = np.floor(t)
    f = t - k
    d = np.minimum(f, 1 - f) * largeur
    pl = (~plat).astype(np.float32)
    joint = (1 - sstep(0.009, 0.024, d)) * pl
    bombe = np.where(plat, 0.75, 1 - (2 * f - 1) ** 2)
    hp = hash2(k + 40 * bout, 3, seed)
    g = sstep(0.0, 1.0, np.clip((P[:, 2] - z0) / (z1 - z0), 0, 1))
    base = mix(np.broadcast_to(c01(bas), (len(P), 3)), np.broadcast_to(c01(haut), (len(P), 3)), g)
    b = base * (1 + (hp[:, None] - 0.5) * 2 * var)
    C = b * (0.86 + 0.18 * bombe[:, None])
    if reflet and dome:
        r = np.exp(-((phi - 2.0) / 0.17) ** 2) * (~bout)
        C = mix(C, np.broadcast_to(c01(clair), C.shape), r * reflet)
    lisere = sstep(0.022, 0.034, d) * (1 - sstep(0.040, 0.075, d)) * pl
    C = mix(C, np.broadcast_to(c01(clair), C.shape), lisere * 0.20)
    C = mix(C, np.broadcast_to(c01(sombre), C.shape), joint * 0.92)
    C = C * lumiere_peinte(T)[:, None]
    T.C[:] = C
    T.R[:] = rugo + 0.25 * joint
    T.M[:] = 0.0
    T.H[:] = -0.024 * (1 - sstep(0.006, 0.032, d)) * pl - 0.005 * (1 - bombe)


def f_or(T, profond=(150, 50, 0), ombre=(230, 112, 0), base=(255, 168, 8), clair=(255, 206, 36),
         eclat=(255, 236, 132), rugo=0.24, metal=0.12, bord=0.6):
    """or cartoon peint : rampe orange profond -> or -> jaune clair selon l'orientation, arêtes très claires"""
    k = np.clip(T.N @ LK, 0, 1)
    t = np.clip(0.50 + 0.28 * T.N[:, 2] + 0.20 * k, 0, 1)
    C = rampe(t, [(0.0, profond), (0.30, ombre), (0.55, base), (0.80, clair), (1.0, eclat)])
    e = np.clip(T.B * 3.0, 0, 1)
    C = mix(C, np.broadcast_to(c01(eclat), C.shape), e * bord)
    T.C[:] = C
    T.R[:] = rugo - 0.08 * e
    T.M[:] = metal
    T.H[:] = 0.0


def f_velours(T, base, sombre, bouton=None, pas=0.62, rugo=0.86):
    """velours capitonné en losanges, boutons dorés aux croisements"""
    q1, q2 = (T.u + T.v) / pas, (T.u - T.v) / pas
    d1, d2 = np.abs(q1 - np.round(q1)), np.abs(q2 - np.round(q2))
    dm = np.minimum(d1, d2)
    couture = 1 - sstep(0.02, 0.07, dm)
    coussin = np.sqrt(np.clip(dm * 2, 0, 1))
    b = c01(base)[None, :] * (0.74 + 0.30 * coussin[:, None])
    T.C[:] = mix(b, np.broadcast_to(c01(sombre), b.shape), couture * 0.7)
    T.R[:] = rugo
    T.M[:] = 0.0
    T.H[:] = 0.035 * coussin
    if bouton is not None:
        bt = 1 - sstep(0.07, 0.1, np.hypot(d1, d2))
        T.C[:] = mix(T.C, np.broadcast_to(c01(bouton), T.C.shape), bt)
        T.M[:] = 0.2 * bt
        T.R[:] = T.R * (1 - bt) + 0.3 * bt
        T.H[:] = T.H * (1 - bt) + 0.04 * bt


def f_uni(T, base, rugo=0.7, metal=0.0):
    T.C[:] = c01(base)[None, :]
    T.R[:] = rugo
    T.M[:] = metal
    T.H[:] = 0.0


def specs_peinture():
    bas, haut, violet_s, violet_c = (84, 26, 170), (138, 58, 232), (44, 10, 92), (214, 164, 255)
    return {
        "Violet": dict(f=f_laque, bas=bas, haut=haut, sombre=violet_s, clair=violet_c, largeur=0.33,
                       orig=ZB + 0.30, ao=0.45, degrade=0.0),
        "Violet_Dome": dict(f=f_laque, bas=(108, 40, 206), haut=(148, 70, 244), sombre=violet_s, clair=violet_c,
                            largeur=0.47, orig=ZL, dome=True, reflet=0.22, ao=0.45, seed=8, z0=ZL, z1=ZC + HD,
                            degrade=0.0),
        "Trou": dict(f=f_uni, base=(34, 8, 58), rugo=0.85, ao=0.0, degrade=0.0),
        "Dessous": dict(f=f_uni, base=(50, 18, 88), rugo=0.8, ao=0.3),
        "Dessous_C": dict(f=f_velours, base=(126, 56, 204), sombre=(56, 18, 104), bouton=(255, 204, 80), degrade=0.0,
                          ao=0.2),
        "Interieur": dict(f=f_velours, base=(112, 46, 188), sombre=(48, 14, 90), bouton=(255, 204, 80), degrade=0.0,
                          ao=0.35),
        "Or": dict(f=f_or, ao=0.40),
        "Or_Fonce": dict(f=f_or, profond=(128, 40, 0), ombre=(204, 92, 0), base=(240, 146, 6),
                         clair=(255, 190, 36), ao=0.45),
        "Or_Rivet": dict(f=f_or, base=(255, 186, 30), clair=(255, 222, 80), ao=0.2),
        "Or_Etoile": dict(f=f_or, ao=0.25, bord=0.85),
        "Or_Serrure": dict(f=f_or, ao=0.25),
    }


def peindre(D, specs, tex_s, hauteur_totale):
    Z = np.rint(D["id"][..., 0] * 255).astype(np.int32)
    P = (D["pos"][..., :3] - 0.5) * ECH
    N = D["nor"][..., :3] * 2 - 1
    N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    B = D["bord"][..., 0]
    AO = np.clip(D["ao"][..., 0], 0, 1)
    valide = Z > 0
    AO = flou_continu(AO, P, valide, tex_s, 2)
    C = np.zeros((RES, RES, 3), np.float32)
    R = np.full((RES, RES), 0.6, np.float32)
    M = np.zeros((RES, RES), np.float32)
    H = np.zeros((RES, RES), np.float32)
    nom_de = {i: z for z, i in ZID.items()}
    for zid in np.unique(Z[valide]):
        z = nom_de.get(int(zid))
        sp = dict(specs.get(z, {"f": f_uni, "base": (255, 0, 255)}))
        msk = Z == zid
        T = Toile(P[msk], N[msk], B[msk], AO[msk])
        fn = sp.pop("f")
        aof = sp.pop("ao", 0.5)
        motifs = sp.pop("motifs", [])
        degrade = sp.pop("degrade", 0.10)
        fn(T, **sp)
        for mf in motifs:
            mf(T)
        g = 1 - degrade + degrade * np.clip(T.P[:, 2] / hauteur_totale, 0, 1)
        T.C *= (g * (1 - aof + aof * T.AO))[:, None]
        C[msk], R[msk], M[msk], H[msk] = T.C, T.R, T.M, T.H
    Nrm = normale_depuis_hauteur(H, P, valide, tex_s)
    C, R, M, Nrm = [dilater(x, valide, 24) for x in (C, R[..., None], M[..., None], Nrm)]
    return np.clip(C, 0, 1), np.clip(R[..., 0], 0.04, 1), np.clip(M[..., 0], 0, 1), Nrm


def _voisin(a, dy, dx):
    return np.roll(np.roll(a, -dy, axis=0), -dx, axis=1)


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


def sauver_png(chemin, rgb, srgb=True, alpha=None):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(PFX + "tmp_png", w, h, alpha=alpha is not None, float_buffer=False)
    img.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(rgb, 0, 1)
    if alpha is not None:
        px[..., 3] = np.clip(alpha, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = chemin
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def lire_png(chemin):
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)


def mat_cuit():
    m = bpy.data.materials.new(PFX + "Caisse")
    nt = m.node_tree
    b = bsdf(m)

    def tex(suffixe, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(DOSSIER, "%s_%s.png" % (ID, suffixe)), check_existing=False)
        t.image.name = PFX + suffixe
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t
    nt.links.new(tex("Couleur", False).outputs[0], b.inputs["Base Color"])
    nt.links.new(tex("Metal", True).outputs[0], b.inputs["Metallic"])
    nt.links.new(tex("Rugosite", True).outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normale", True).outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


# =====================================================================================================  CHARNIÈRE
def mat_ouverture(cfg, angle_deg):
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    axe = (B - A).normalized()
    return Matrix.Translation(A) @ Matrix.Rotation(math.radians(angle_deg), 4, axe) @ Matrix.Translation(-A)


def bvh(objs, M=None, exclure=None):
    vs, fs = [], []
    for o in objs:
        me = o.data
        base = len(vs)
        for v in me.vertices:
            p = o.matrix_world @ v.co
            vs.append(M @ p if M is not None else p)
        for p in me.polygons:
            if exclure and exclure(o.matrix_world @ p.center):
                continue
            fs.append([base + i for i in p.vertices])
    return BVHTree.FromPolygons(vs, fs)


def angle_max_libre(objs, cfg):
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    axe = (B - A).normalized()

    def pres_axe(c):
        d = (c - A) - axe * (c - A).dot(axe)
        return d.length < cfg["rayon_charniere"] + 0.14
    fixes = [o for n, o in objs.items() if not n.startswith("Marqueur") and suit(n) == "Corps"]
    mobiles = [o for n, o in objs.items() if not n.startswith("Marqueur") and suit(n) == "Couvercle"]
    t_fixe = bvh(fixes, exclure=pres_axe)
    dernier = 0
    for ang in range(5, 181, 5):
        if t_fixe.overlap(bvh(mobiles, M=mat_ouverture(cfg, ang), exclure=pres_axe)):
            break
        dernier = ang
    return dernier


# =====================================================================================================  RENDUS
def boite_englobante(objs):
    pts = []
    for o in objs:
        for v in o.data.vertices:
            pts.append(o.matrix_world @ v.co)
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs))), pts


def dir_cam(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def camera_auto(direction, lens, remplir, res, objs, vise_decal=(0, 0, 0)):
    SC.render.resolution_x, SC.render.resolution_y = res
    SC.render.resolution_percentage = 100
    for o in list(COL.objects):
        if o.name.startswith(PFX + "Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new(PFX + "Cam")
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cam = lier(bpy.data.objects.new(PFX + "Cam", cd))
    SC.camera = cam
    mn, mx, pts = boite_englobante(objs)
    c = (mn + mx) / 2 + Vector(vise_decal)
    d = Vector(direction).normalized()
    dist = (mx - mn).length * lens / 30.0
    cd.clip_start, cd.clip_end = 0.05, 500
    for it in range(10):
        cam.location = c + d * dist
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        SC.view_layers[0].update()
        pr = [world_to_camera_view(SC, cam, p) for p in pts]
        x0, x1 = min(p.x for p in pr), max(p.x for p in pr)
        y0, y1 = min(p.y for p in pr), max(p.y for p in pr)
        cx, cy = (x0 + x1) / 2 - 0.5, (y0 + y1) / 2 - 0.5
        asp = res[1] / res[0]
        cd.shift_x += cx * (1.0 if res[0] >= res[1] else res[0] / res[1])
        cd.shift_y += cy * (asp if res[0] >= res[1] else 1.0)
        k = max((x1 - x0) / remplir[0], (y1 - y0) / remplir[1])
        dist *= 0.35 + 0.65 * k
    return cam


def camera_libre(pos, vise, lens, res, ouverture=None, focus=None):
    SC.render.resolution_x, SC.render.resolution_y = res
    for o in list(COL.objects):
        if o.name.startswith(PFX + "Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new(PFX + "Cam")
    cd.lens = lens
    cd.clip_start, cd.clip_end = 0.05, 500
    cam = lier(bpy.data.objects.new(PFX + "Cam", cd))
    cam.location = pos
    cam.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if ouverture:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = ouverture
        cd.dof.focus_distance = (Vector(focus) - Vector(pos)).length
    SC.camera = cam
    return cam


def lampe(nom, pos, vise, energie, taille, couleur=(1, 1, 1), typ="AREA"):
    d = bpy.data.lights.new(PFX + "Studio_" + nom, typ)
    d.energy = energie
    d.color = couleur
    if typ == "AREA":
        d.size = taille
        d.shape = "DISK"
    elif typ == "SUN":
        d.angle = math.radians(taille)
    else:
        d.shadow_soft_size = taille
    o = lier(bpy.data.objects.new(PFX + "Studio_" + nom, d))
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def pos_rel(c, droite, haut, vers_cam, dist, az=AZ, el=EL):
    """position autour de c dans le repère de la caméra commune (droite, haut, vers la caméra)"""
    f = dir_cam(az, el)                              # du centre vers la caméra
    r = Vector((-f.y, f.x, 0)).normalized()          # droite de l'image
    u = r.cross(-f).normalized()                     # haut de l'image
    d = (r * droite + u * haut + f * vers_cam).normalized()
    return c + d * dist


def monde_degrade(bas, haut, force=1.0, p0=0.40, p1=0.75):
    w = SC.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = p0, p1
    ramp.color_ramp.elements[0].color = lin(bas)
    ramp.color_ramp.elements[1].color = lin(haut)
    nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = force


def monde_uni(c, force):
    nt = SC.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = lin(c)
    bg.inputs["Strength"].default_value = force
    nt.links.new(bg.outputs[0], out.inputs[0])


def nettoyer_studio():
    for o in list(COL.objects):
        if o.name.startswith((PFX + "Studio_", PFX + "Lueur")):
            bpy.data.objects.remove(o, do_unlink=True)


def sol_ombre():
    """sol invisible qui ne garde que l'ombre de la caisse (composée ensuite sur le fond peint)"""
    bm = bm_boite(-80, 80, -80, 80, -0.02, 0.0)
    me = bpy.data.meshes.new(PFX + "Studio_SolOmbre")
    bm.to_mesh(me)
    bm.free()
    o = lier(bpy.data.objects.new(PFX + "Studio_SolOmbre", me))
    o.is_shadow_catcher = True
    return o


def regler_rendu(ech, transparent=False):
    dev = gpu()
    SC.cycles.samples = ech
    SC.cycles.use_denoising = True
    try:
        SC.cycles.denoiser = "OPTIX" if dev == "OPTIX" else "OPENIMAGEDENOISE"
    except TypeError:
        pass
    SC.cycles.max_bounces = 8
    SC.cycles.sample_clamp_indirect = 4.0
    SC.view_settings.view_transform = "Standard"
    SC.view_settings.look = "None"
    SC.view_settings.exposure = 0.0
    SC.render.film_transparent = transparent
    SC.render.image_settings.file_format = "PNG"
    SC.render.image_settings.color_mode = "RGBA" if transparent else "RGB"


def neons(objs, couleur, force):
    for n, o in objs.items():
        if n.startswith("Neon_"):
            f = force * (0.6 if n.startswith("Neon_Gemme") else 1.0)
            m = mat_neon("NeonRendu_" + n, couleur, f)
            o.data.materials.clear()
            o.data.materials.append(m)


def sol_plat(couleur, grille=None, rugo=0.6, pas=2.0):
    bm = bm_boite(-150, 150, -150, 150, -0.02, 0.0)
    me = bpy.data.meshes.new(PFX + "Studio_Sol")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new(PFX + "Studio_Sol")
    b = bsdf(m)
    b.inputs["Base Color"].default_value = lin(couleur)
    b.inputs["Roughness"].default_value = rugo
    if grille:
        nt = m.node_tree
        br = nt.nodes.new("ShaderNodeTexBrick")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        br.offset = 0.0
        br.squash = 1.0
        br.inputs["Color1"].default_value = lin(couleur)
        br.inputs["Color2"].default_value = lin(couleur)
        br.inputs["Mortar"].default_value = lin(grille)
        br.inputs["Scale"].default_value = 1.0 / pas
        br.inputs["Mortar Size"].default_value = 0.022
        br.inputs["Mortar Smooth"].default_value = 0.2
        br.inputs["Brick Width"].default_value = 1.0
        br.inputs["Row Height"].default_value = 1.0
        br.inputs["Bias"].default_value = 0.0
        nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    me.materials.append(m)
    return lier(bpy.data.objects.new(PFX + "Studio_Sol", me))


def compo(bloom):
    """halo léger sur les néons (Glare « Bloom », seuil haut : seuls les néons bavent)"""
    SC.render.use_compositing = bool(bloom)
    if not bloom:
        return
    ng = bpy.data.node_groups.get(PFX + "Compo")
    if ng is None:
        ng = bpy.data.node_groups.new(PFX + "Compo", "CompositorNodeTree")
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        out = ng.nodes.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs["Image"], out.inputs[0])
    gl = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeGlare")
    gl.inputs["Type"].default_value = "Bloom"
    gl.inputs["Threshold"].default_value = 1.0
    gl.inputs["Strength"].default_value = bloom
    SC.compositing_node_group = ng


def studio(ambiance, visibles):
    nettoyer_studio()
    mn, mx, _ = boite_englobante(visibles)
    c = (mn + mx) / 2
    if ambiance == "clair":            # studio clair et saturé façon Arène
        monde_degrade((172, 198, 252), (78, 128, 240), 0.7)
        sol_ombre()
        lampe("Cle", pos_rel(c, -0.75, 0.9, 0.5, 10), c, 2500, 6.0, (1.0, 0.96, 0.9))
        lampe("Appoint", pos_rel(c, 0.9, 0.3, 0.7, 10), c, 420, 8.0, (0.92, 0.95, 1.0))
        lampe("Contour", pos_rel(c, 0.85, 0.6, -0.7, 9), c, 2800, 4.0, (0.75, 0.85, 1.0))
        lampe("Dessus", c + Vector((0, 0, 9)), c, 250, 9.0)
        SC.view_settings.exposure = -0.4
        compo(0)
    elif ambiance == "sombre":         # fond de l'écran d'ouverture
        monde_degrade((12, 10, 24), (34, 26, 60), 0.6)
        sol_ombre()
        lampe("Cle", pos_rel(c, -0.7, 1.1, 0.45, 10), c, 2900, 6.0, (1.0, 0.96, 0.9))
        lampe("Appoint", pos_rel(c, 0.9, 0.6, 0.6, 10), c, 900, 8.0, (0.85, 0.82, 1.0))
        lampe("Contour", pos_rel(c, 0.85, 0.7, -0.7, 9), c, 4000, 4.0, (0.72, 0.80, 1.0))
        lampe("Contour2", pos_rel(c, -0.9, 0.6, -0.7, 9), c, 2400, 4.0, (0.85, 0.6, 1.0))
        lampe("Dessus", c + Vector((0, 0, 9)), c, 350, 9.0)
        SC.view_settings.exposure = -0.3
        compo(0)
    elif ambiance == "lobby":          # soleil franc, ciel clair, sol blanc-bleu quadrillé
        monde_degrade((214, 230, 252), (92, 156, 242), 0.9, 0.48, 0.62)
        sol_plat((226, 234, 250), grille=(150, 180, 232), rugo=0.65, pas=2.0)
        lampe("Soleil", c + Vector((-6, -5, 9)), c, 4.0, 2.0, (1.0, 0.97, 0.9), typ="SUN")
        SC.view_settings.exposure = -0.25
        compo(0.3)
    elif ambiance == "icone":
        monde_uni((96, 104, 124), 0.45)
        lampe("Cle", pos_rel(c, -0.75, 0.85, 0.55, 10), c, 2200, 6.0, (1.0, 0.96, 0.9))
        lampe("Appoint", pos_rel(c, 0.9, 0.2, 0.8, 10), c, 650, 8.0, (0.95, 0.96, 1.0))
        lampe("Contour", pos_rel(c, 0.85, 0.5, -0.75, 9), c, 3600, 4.0, (0.70, 0.82, 1.0))
        SC.view_settings.exposure = -0.25
        compo(0)


# --- composition (numpy) : même fond peint que les autres caisses de la famille
FOND_CLAIR = dict(haut=(104, 170, 255), bas=(224, 236, 255), lueur=((255, 255, 255), 0.6), centre=(0.5, 0.52),
                  rayon=0.7)
FOND_SOMBRE = dict(haut=(18, 16, 36), bas=(44, 38, 74), centre=(0.5, 0.5), rayon=0.6)


def fond_degrade(h, w, haut, bas, lueur=None, centre=(0.5, 0.45), rayon=0.55):
    """image de haut en bas (ligne 0 = haut)"""
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    img = c01(haut)[None, None, :] * (1 - yy) + c01(bas)[None, None, :] * yy
    img = np.broadcast_to(img, (h, w, 3)).copy()
    if lueur is not None:
        Y_, X_ = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((X_ / w - centre[0]) * (w / h), Y_ / h - centre[1]) / rayon
        k = np.clip(1 - d, 0, 1) ** 1.6
        img = img * (1 - k[..., None] * lueur[1]) + c01(lueur[0])[None, None, :] * (k[..., None] * lueur[1])
    return img


def fond_clair(h=1080, w=1920):
    f = FOND_CLAIR
    return fond_degrade(h, w, f["haut"], f["bas"], lueur=f["lueur"], centre=f["centre"], rayon=f["rayon"])


def fond_sombre(couleur, force, centre=(0.5, 0.5), h=1080, w=1920):
    f = FOND_SOMBRE
    return fond_degrade(h, w, f["haut"], f["bas"], lueur=(couleur, force), centre=centre, rayon=f["rayon"])


def flou_boite(a, r, axe):
    if r < 1:
        return a
    c = np.cumsum(a, axis=axe, dtype=np.float64)
    n = a.shape[axe]
    idx = np.arange(n)
    hi = np.clip(idx + r, 0, n - 1)
    lo = idx - r - 1
    forme = [-1 if i == axe else 1 for i in range(a.ndim)]
    s_hi = np.take(c, hi, axis=axe)
    s_lo = np.where((lo >= 0).reshape(forme), np.take(c, np.clip(lo, 0, n - 1), axis=axe), 0)
    cnt = (hi - np.maximum(lo, -1)).reshape(forme)
    return ((s_hi - s_lo) / cnt).astype(np.float32)


def flou(a, r):
    for _ in range(3):
        a = flou_boite(flou_boite(a, r, 0), r, 1)
    return a


def halo(rgb, seuil=0.93, force=0.55, r=18):
    """lueur douce autour des zones très claires (néons, gemmes)"""
    h, w, _ = rgb.shape
    br = rgb * sstep(seuil, 1.0, rgb.max(axis=-1))[..., None]
    k = 4
    hh, ww = h // k, w // k
    petit = br[:hh * k, :ww * k].reshape(hh, k, ww, k, 3).mean(axis=(1, 3))
    petit = flou(petit, max(1, r // k))
    out = rgb.copy()
    out[:hh * k, :ww * k] += np.repeat(np.repeat(petit, k, 0), k, 1) * force
    return np.clip(out, 0, 1)


def faisceau_2d(rgb, xc, yc, w, couleur, force=0.5):
    """lumière qui jaillit de la caisse ouverte : colonne douce qui s'évase et s'efface vers le haut"""
    h, wi, _ = rgb.shape
    Y_, X_ = np.mgrid[0:h, 0:wi].astype(np.float32)
    t = np.clip((yc - Y_) / max(yc, 1), 0, 1)
    larg = w * (1 + 0.6 * t)
    k = np.exp(-((X_ - xc) / larg) ** 2 * 2.2) * (1 - t) ** 1.6 * (Y_ < yc)
    k *= sstep(0.0, 0.08, t)
    return np.clip(rgb + k[..., None] * c01(couleur)[None, None, :] * force, 0, 1)


def rendre_compose(nom, fond, visibles, lueur=0.0, teinte=(96, 120, 190), force_ombre=0.62, jaillit=None):
    """2 passes : la caisse seule (fond transparent), puis l'ombre seule sur le sol (caisse invisible à la
    caméra) ; composition sur le fond peint, ombre teintée (jamais un aplat gris)"""
    sol = bpy.data.objects[PFX + "Studio_SolOmbre"]
    sol.hide_render = True
    brut = rendre("_brut.png")
    sol.hide_render = False
    ech = SC.cycles.samples
    SC.cycles.samples = 16 if RAPIDE else 48
    for o in visibles:
        o.visible_camera = False
    ombre = rendre("_ombre.png")
    for o in visibles:
        o.visible_camera = True
    SC.cycles.samples = ech
    a = lire_png(brut)[::-1]                          # lignes de haut en bas
    sh = np.clip(lire_png(ombre)[::-1][..., 3] * force_ombre, 0, 1)[..., None]
    img = fond * (1 - sh) + fond * c01(teinte)[None, None, :] * sh
    rgb = a[..., :3] * a[..., 3:4] + img * (1 - a[..., 3:4])
    if jaillit is not None:
        rgb = faisceau_2d(rgb, *jaillit)
    if lueur > 0:
        rgb = halo(rgb, force=lueur)
    chemin = os.path.join(DOSSIER, "rendus", nom)
    sauver_png(chemin, rgb[::-1], True)
    os.remove(brut)
    os.remove(ombre)
    print("   composé -> %s" % chemin)
    return chemin


def rendre(nom):
    chemin = os.path.join(DOSSIER, "rendus", nom)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    SC.render.filepath = chemin
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("   rendu %.1f s -> %s" % (time.time() - t0, chemin))
    return chemin


def poser_couvercle(objs, cfg, angle):
    M = mat_ouverture(cfg, angle)
    for n, o in objs.items():
        if not n.startswith("Marqueur") and suit(n) == "Couvercle":
            o.matrix_world = M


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


def icone_contour(source, cible, contour_512=12.0):
    """rendu 1024 transparent -> contour ENCRE (12 px à 512) -> réduction 2x (moyenne prémultipliée)"""
    a = lire_png(source)
    rgb, al = a[..., :3], a[..., 3]
    R = contour_512 * 2
    dist = distance(al > 0.5, R + 1)
    oa = np.clip(R + 0.5 - dist, 0, 1)
    oc = c01(ENCRE)[None, None, :]
    fa = al + oa * (1 - al)
    frgb = (rgb * al[..., None] + oc * (oa * (1 - al))[..., None]) / np.maximum(fa[..., None], 1e-6)
    h, w = al.shape
    pm = (frgb * fa[..., None]).reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
    aa = fa.reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3))
    col = pm / np.maximum(aa[..., None], 1e-6)
    col[aa < 1e-4] = 0
    sauver_png(cible, col, True, aa)


def comparaison(v2, cible):
    """v1 (gauche) | v2 (droite), 960 x 540 chacune"""
    imgs = []
    for p in (V1_VITRINE, v2):
        a = lire_png(p)[..., :3]
        h, w = a.shape[:2]
        a = a[: h - h % 2, : w - w % 2].reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
        imgs.append(a)
    sep = np.full((imgs[0].shape[0], 8, 3), 0.12, np.float32)
    sauver_png(cible, np.concatenate([imgs[0], sep, imgs[1]], axis=1), True)


def rendus(objs, cfg):
    vis = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    ech = 24 if RAPIDE else 128
    W, H = 1920, 1080
    # --- vitrine claire + sombre (même cadrage, caméra commune 3/4 gauche), fond peint commun à la famille
    regler_rendu(ech, transparent=True)
    neons(objs, ACCENT, 1.4)
    camera_auto(dir_cam(AZ, EL + 4), 50, (0.56, 0.74), (W, H), vis)
    studio("clair", vis)
    v2 = rendre_compose("vitrine.png", fond_clair(), vis, lueur=0.15)
    studio("sombre", vis)
    neons(objs, ACCENT, 2.0)
    rendre_compose("vitrine_sombre.png", fond_sombre(ACCENT, 0.16), vis, lueur=0.4, teinte=(10, 8, 20),
                   force_ombre=0.7)
    # --- ouverte : couvercle à 110°, serrure partie, néons d'une rareté (LEGENDARY), lumière qui jaillit
    poser_couvercle(objs, cfg, 110)
    objs["Serrure"].hide_render = True
    vis2 = [o for n, o in objs.items() if not n.startswith("Marqueur") and n != "Serrure"]
    neons(objs, OUVERTURE, 1.0)
    cam = camera_auto(dir_cam(AZ + 8, 36), 45, (0.62, 0.84), (W, H), vis2)
    studio("sombre", vis2)
    ci = Vector(cfg["centre_cavite"])
    lampe("Lueur_Interieur", ci + Vector((0, 0, 0.3)), ci + Vector((0, 0, 3)), 130, 1.2,
          tuple(lin(OUVERTURE)[:3]), typ="POINT")
    lampe("Lueur_Jaillit", ci + Vector((0, -0.3, 1.6)), ci + Vector((0, 3, 3)), 300, 1.5,
          tuple(lin(OUVERTURE)[:3]), typ="POINT")
    SC.view_layers[0].update()
    pc = world_to_camera_view(SC, cam, Vector((0, 0, ZH)))
    pg = world_to_camera_view(SC, cam, Vector((-(X - T), 0, ZH)))
    pd = world_to_camera_view(SC, cam, Vector((X - T, 0, ZH)))
    jaillit = (pc.x * W, (1 - pc.y) * H, abs(pd.x - pg.x) * W * 0.45, OUVERTURE, 0.75)
    rendre_compose("ouverte.png", fond_sombre(OUVERTURE, 0.22, (0.5, 0.42)), vis2, lueur=0.5,
                   teinte=(10, 8, 20), force_ombre=0.7, jaillit=jaillit)
    poser_couvercle(objs, cfg, 0)
    objs["Serrure"].hide_render = False
    # --- gros plan : la gemme sertie et l'étoile de shérif
    neons(objs, ACCENT, 1.4)
    studio("clair", vis)
    y, z = dome(A_GEMME)
    vise = Vector((0.0, (y + -(Y + 0.2)) / 2, (z + Z_ETOILE) / 2 + 0.05))
    camera_libre(vise + dir_cam(-26, 16) * 10.5, vise, 70, (W, H), ouverture=8.0, focus=vise)
    rendre_compose("gros_plan.png", fond_clair(), vis, lueur=0.15)
    # --- lobby : soleil, ciel, sol quadrillé
    regler_rendu(ech)
    neons(objs, ACCENT, 1.4)
    camera_auto(dir_cam(AZ, 16), 35, (0.40, 0.50), (W, H), vis)
    studio("lobby", vis)
    rendre("lobby.png")
    # --- icône 512 (fond transparent, caméra commune 35 mm, azimut -35°, élévation 22°)
    regler_rendu(32 if RAPIDE else 160, transparent=True)
    neons(objs, ACCENT, 1.3)
    camera_auto(dir_cam(AZ, EL), 35, (0.86, 0.85), (1024, 1024), vis)
    studio("icone", vis)
    brut = rendre("_icone_brute.png")
    icone_contour(brut, os.path.join(DOSSIER, "icone_%s.png" % ID))
    os.remove(brut)
    nettoyer_studio()
    comparaison(v2, os.path.join(DOSSIER, "rendus", "comparaison.png"))


def exporter_fbx(objs, chemin):
    vl = SC.view_layers[0]
    for o in SC.objects:
        o.select_set(False)
    liste = list(objs.values())
    noms = {}
    for n, o in objs.items():                       # noms EXACTS du contrat dans le FBX
        noms[o] = (o.name, o.data.name)
        o.name, o.data.name = n, n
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
        o.name, o.data.name = noms[o]
    print("   FBX", chemin, os.path.getsize(chemin), "octets")


def verifier_fbx(chemin):
    """réimport du FBX dans une scène jetable : noms + taille (1 unité = 1 stud)"""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=chemin)
    neufs = [o for o in bpy.data.objects if o not in avant]
    noms = sorted(o.name for o in neufs)
    A = next(o for o in neufs if o.name == "Marqueur_Charniere_A")
    B = next(o for o in neufs if o.name == "Marqueur_Charniere_B")
    ca = sum((A.matrix_world @ v.co for v in A.data.vertices), Vector()) / len(A.data.vertices)
    cb = sum((B.matrix_world @ v.co for v in B.data.vertices), Vector()) / len(B.data.vertices)
    d = (ca - cb).length
    for o in neufs:
        bpy.data.objects.remove(o, do_unlink=True)
    print("   réimport FBX :", noms, "distance charnières %.3f" % d)
    return noms, d


def vers_roblox(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


def ecrire_fiche(objs, cfg, angle_libre, tex_s, reimport):
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite_englobante(list(pieces.values()))
    tri = {n: triangles(o) for n, o in pieces.items()}
    mk = {n: list(sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
          for n, o in objs.items() if n.startswith("Marqueur")}
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    fiche = {
        "id": ID,
        "nom_jeu": NOM_JEU,
        "version": "v2 « façon Arène » (2026-12-12)",
        "unites": "1 unité Blender = 1 stud. Roblox (x, y, z) = Blender (x, z, -y) : l'avant de la caisse regarde +Z "
                  "dans Roblox (-Y dans Blender). Si l'import n'arrive pas à la bonne taille, multiplier par "
                  "taille_studs.x / largeur importée (contrôle : distance Charniere_A-Charniere_B ci-dessous).",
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
            "pieces_qui_tournent": [n for n in pieces if suit(n) == "Couvercle"],
        },
        "serrure": cfg["note_serrure"],
        "animations": [],
        "textures": {"Couleur": "%s_Couleur.png" % ID, "Normale": "%s_Normale.png" % ID,
                     "Rugosite": "%s_Rugosite.png" % ID, "Metal": "%s_Metal.png" % ID,
                     "sur": ["Corps", "Couvercle", "Serrure"],
                     "note": "un seul atlas 1024 pour les 3 pièces (SurfaceAppearance identique) ; normale tangente "
                             "OpenGL (Y+) ; Metal <= 0,2 partout (l'or est peint) ; les Neon_* n'ont pas de texture",
                     "studs_par_pixel": round(tex_s, 4)},
        "accent_vitrine": list(ACCENT),
        "triangles_total": sum(tri.values()),
        "verification_reimport_fbx": {"objets": reimport[0], "distance_charnieres": round(reimport[1], 3)},
    }
    for n, o in pieces.items():
        e = {"triangles": tri[n]}
        if n == "Corps":
            e["role"] = "fixe (tout ce qui ne bouge pas)"
        elif n == "Couvercle":
            e["role"] = "s'ouvre autour de la charnière"
        elif n == "Serrure":
            e["role"] = "saute à l'ouverture"
        else:
            e["role"] = "Neon : le jeu choisit la couleur (rareté)"
            e["suit"] = suit(n)
        pmn, pmx, _ = boite_englobante([o])
        e["centre_blender"] = [round(x, 3) for x in (pmn + pmx) / 2]
        fiche["pieces"][n] = e
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    return fiche


def finaliser_materiaux(objs):
    mc = mat_cuit()
    for n, o in objs.items():
        if n in ("Corps", "Couvercle", "Serrure"):
            o.data.materials.clear()
            o.data.materials.append(mc)
        elif n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon("Neon", ACCENT))


def principal():
    t0 = time.time()
    os.makedirs(os.path.join(DOSSIER, "rendus"), exist_ok=True)
    objs, cfg = construire(SCENE, 99)
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite_englobante(list(pieces.values()))
    print("   taille : %.2f x %.2f x %.2f studs (l x h x p)" % (mx.x - mn.x, mx.z - mn.z, mx.y - mn.y))
    tex = [objs[n] for n in ("Corps", "Couvercle", "Serrure")]
    uv_atlas(tex)
    s = taille_texel(tex)
    print("   texel : %.4f stud/px (%.0f px/stud)" % (s, 1 / s))
    groupes = [[o for n, o in objs.items() if not n.startswith("Marqueur") and suit(n) == "Couvercle"],
               [objs["Serrure"]]]
    D = cuire_donnees(tex, groupes)
    C, R, M, Nrm = peindre(D, specs_peinture(), s, mx.z - mn.z)
    sauver_png(os.path.join(DOSSIER, ID + "_Couleur.png"), C, True)
    sauver_png(os.path.join(DOSSIER, ID + "_Rugosite.png"), np.repeat(R[..., None], 3, -1), False)
    sauver_png(os.path.join(DOSSIER, ID + "_Metal.png"), np.repeat(M[..., None], 3, -1), False)
    sauver_png(os.path.join(DOSSIER, ID + "_Normale.png"), Nrm, False)
    print("   textures : metal max %.2f" % float(M.max()))
    finaliser_materiaux(objs)
    angle = angle_max_libre(objs, cfg)
    print("   ouverture libre jusqu'à %d°" % angle)
    fbx = os.path.join(DOSSIER, "Caisse_%s.fbx" % ID)
    exporter_fbx(objs, fbx)
    reimp = verifier_fbx(fbx)
    f = ecrire_fiche(objs, cfg, angle, s, reimp)
    print("   fiche : %s, %d triangles" % (json.dumps(f["taille_studs"]), f["triangles_total"]))
    # caisse finie (textures cuites) pour le Blender du user (ETAPE « final »)
    for o in list(SC.objects):
        if o.name.startswith((PFX + "Studio_", PFX + "Cam")):
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=FINAL_BLEND, copy=True)
    if not SANS_RENDUS:
        rendus(objs, cfg)
    print("   %s fini en %.0f s" % (ID, time.time() - t0))


def charger_final():
    """DIRECT : remplace ma scène par la caisse finie (textures cuites) du fichier Bounty_final.blend"""
    preparer_scene(SCENE)
    with bpy.data.libraries.load(FINAL_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(PFX) and not n.startswith((PFX + "Studio_", PFX + "Cam"))]
    for o in dst.objects:
        if o is not None:
            lier(o)
    print("   caisse finie chargée :", sorted(o.name for o in COL.objects))


# =====================================================================================================  LANCEMENT
if HEADLESS:
    principal()
elif __name__ == "direct":
    _e = globals().get("ETAPE", 99)
    if _e == "final":
        charger_final()
    else:
        construire(SCENE, int(_e))
