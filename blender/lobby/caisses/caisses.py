# -*- coding: utf-8 -*-
"""
SIX SHOTS (SixShot Revolvers) -- les 5 CAISSES du lobby : Starter, Outlaw, Bounty, Vault, Noel.
Contrat : docs/lobby/CONTRAT_CAISSES_ICONES.md (partie B1). 2026-12-11.

Lancer (HEADLESS uniquement, chemins absolus) :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P
      C:\\Users\\User\\Documents\\SixShots\\blender\\lobby\\caisses\\caisses.py -- [Starter Outlaw Bounty Vault Noel] [--rapide]
Sans id : les 5 caisses. --rapide : rendus d'aperçu (peu d'échantillons), pas de FBX ni de fiche.

Pour chaque caisse <Id>, dans blender/lobby/caisses/<Id>/ :
  Caisse_<Id>.fbx, <Id>_Couleur.png, <Id>_Normale.png, <Id>_Rugosite.png, <Id>_Metal.png, fiche.json,
  rendus/vitrine.png, rendus/ouverte.png, icone_<Id>.png (512 x 512, fond transparent).

Unités : 1 unité Blender = 1 stud. Avant de la caisse = -Y, haut = +Z ; Roblox = Blender (x, z, -y).
Pièces : Corps (fixe), Couvercle (s'ouvre), Serrure (saute), Neon_* (sans texture ; chacun « suit » le Corps ou le
Couvercle, voir fiche.json), Marqueur_* (petits cubes de 0,1 stud).
Textures : peintes en numpy à partir de cartes de données cuites par Cycles (zone, position, normale, arêtes, AO),
puis normale tangente (OpenGL, Y+) calculée depuis une carte de hauteur dans l'espace UV.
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

RACINE = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses"
RES = 1024
ECH = 12.0                      # cartes de position : [-6, 6] studs -> [0, 1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TOUS = ["Starter", "Outlaw", "Bounty", "Vault", "Noel"]
RAPIDE = "--rapide" in ARGS
CHOIX = [a for a in ARGS if a in TOUS] or TOUS
if not bpy.app.background:
    raise SystemExit("caisses.py : headless seulement (blender -b --factory-startup -P caisses.py -- ...)")


# =====================================================================================================  OUTILS
def lin(c):
    """couleur sRGB 0-255 -> RGBA linéaire (pour les nœuds)"""
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def c01(c):
    return np.array(c[:3], np.float32) / 255.0


PIECES = {}     # nom de pièce -> [objets temporaires à joindre]
MATS = {}       # zone -> matériau
ZID = {}        # zone -> id (1..)
NEON_MATS = {}


def remise_a_zero():
    PIECES.clear()
    MATS.clear()
    ZID.clear()
    NEON_MATS.clear()
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras,
                 bpy.data.worlds):
        for x in list(coll):
            coll.remove(x)
    for im in list(bpy.data.images):
        if im.type == "IMAGE":
            bpy.data.images.remove(im)
    sc = bpy.context.scene
    sc.unit_settings.scale_length = 1.0
    sc.world = bpy.data.worlds.new("Monde")
    sc.render.film_transparent = False


def mat_zone(z):
    if z not in MATS:
        m = bpy.data.materials.new("Z_" + z)
        ZID[z] = len(ZID) + 1
        MATS[z] = m
    return MATS[z]


def mat_neon(nom, couleur, force=6.0):
    m = bpy.data.materials.new(nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(couleur)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    b.inputs["Roughness"].default_value = 0.3
    return m


# ------------------------------------------------------------------------------------------- géométrie (bmesh)
def _pt(p, a, axe):
    if axe == "z":
        return (p[0], p[1], a)
    if axe == "x":
        return (a, p[0], p[1])
    return (p[0], a, p[1])          # axe "y" : profil dans (x, z)


def inset(profil, t):
    """décale un polygone CCW vers l'intérieur de t (t < 0 : vers l'extérieur)"""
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
    """décale une polyligne ouverte de t vers sa gauche (normale moyenne aux sommets)"""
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
    """volume entre deux polylignes (même nombre de points), extrudé de a0 à a1 ; ferme = anneau"""
    bm = bmesh.new()
    n = len(ext)
    eb = [bm.verts.new(_pt(p, a0, axe)) for p in ext]
    eh = [bm.verts.new(_pt(p, a1, axe)) for p in ext]
    ib = [bm.verts.new(_pt(p, a0, axe)) for p in intr]
    ih = [bm.verts.new(_pt(p, a1, axe)) for p in intr]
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


def bm_anneau(ext, intr, z0, z1, axe="z"):
    return bm_bande(ext, intr, z0, z1, axe, ferme=True)


def bm_coque(profil, z0, z1, t):
    """caisse ouverte : murs extérieurs + fond + rebord (l'intérieur est fourni par Neon_Interieur)"""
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


def bm_cuve(profil, z0, z1, fond=True):
    """intérieur (murs + fond), normales vers l'intérieur"""
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    if fond:
        bm.faces.new(vb)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[j], vb[i], vh[i], vh[j]))
    return bm


def bm_couvercle_creux(profil, z0, z1, t, t_haut):
    inner = inset(profil, t)
    zi = z1 - t_haut
    bm = bmesh.new()
    n = len(profil)
    eb = [bm.verts.new((x, y, z0)) for x, y in profil]
    eh = [bm.verts.new((x, y, z1)) for x, y in profil]
    ib = [bm.verts.new((x, y, z0)) for x, y in inner]
    ih = [bm.verts.new((x, y, zi)) for x, y in inner]
    bm.faces.new(eh)
    bm.faces.new(list(reversed(ih)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((eb[i], eb[j], eh[j], eh[i]))
        bm.faces.new((eb[j], eb[i], ib[i], ib[j]))
        bm.faces.new((ib[j], ib[i], ih[i], ih[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_cyl(c, axe, r, L, n=12, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r,
                          radius2=r if r2 is None else r2, depth=L)
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axe).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot, verts=bm.verts)
    return bm


def bm_sphere(c, r, u=10, v=7, ech=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    for x in bm.verts:
        x.co = Vector((x.co.x * ech[0], x.co.y * ech[1], x.co.z * ech[2])) + Vector(c)
    return bm


def bm_rivet(c, axe, r=0.075, h=0.05, n=8):
    """tête de rivet : tronc de cône posé sur la surface (c = point de la surface, axe = normale)"""
    a = Vector(axe).normalized()
    return bm_cyl(Vector(c) + a * (h / 2), a, r, h, n, r2=r * 0.62)


def bm_gemme(c, axe, r, h_haut, h_bas, n=8):
    """gemme taillée : table, rondiste, culasse en pointe (facettes nettes)"""
    a = Vector(axe).normalized()
    t1 = a.orthogonal().normalized()
    t2 = a.cross(t1)
    bm = bmesh.new()
    C = Vector(c)
    table = [bm.verts.new(C + a * h_haut + (t1 * math.cos(2 * math.pi * (i + 0.5) / n) +
                                            t2 * math.sin(2 * math.pi * (i + 0.5) / n)) * r * 0.58) for i in range(n)]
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


def bm_ruban(pts, ups, largeur, epaisseur, ferme=False, encoche=0.0, largeurs=None):
    """ruban : section rectangulaire (6 sommets) balayée le long de pts ; ups = direction de la largeur ;
    encoche = queue d'aronde au dernier point (bouts de ruban de Noël)"""
    bm = bmesh.new()
    n = len(pts)
    anneaux = []
    for i in range(n):
        if ferme:
            t = (pts[(i + 1) % n] - pts[i - 1])
        else:
            t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        t = t.normalized()
        w = ups[i] - t * ups[i].dot(t)
        w = w.normalized()
        nr = t.cross(w).normalized()
        hw = (largeurs[i] if largeurs else largeur) / 2
        he = epaisseur / 2
        recul = encoche if (not ferme and i == n - 1) else 0.0
        sec = [w * hw + nr * he, -t * recul + nr * he, -w * hw + nr * he,
               -w * hw - nr * he, -t * recul - nr * he, w * hw - nr * he]
        anneaux.append([bm.verts.new(pts[i] + s) for s in sec])
    m = n if ferme else n - 1
    for i in range(m):
        a, b = anneaux[i], anneaux[(i + 1) % n]
        for k in range(6):
            bm.faces.new((a[k], a[(k + 1) % 6], b[(k + 1) % 6], b[k]))
    if not ferme:
        bm.faces.new(list(reversed(anneaux[0])))
        bm.faces.new(anneaux[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def chanfreiner(bm, filtre, largeur, seg=1):
    """chanfrein bmesh sur les arêtes choisies par filtre(arête)"""
    ed = [e for e in bm.edges if filtre(e)]
    if ed:
        bmesh.ops.bevel(bm, geom=ed, offset=largeur, offset_type="OFFSET", segments=seg, profile=0.5,
                        affect="EDGES", clamp_overlap=True)
    return bm


def transformer(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    return bm


# ------------------------------------------------------------------------------------- pièces + modificateurs
def _appliquer_mods(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    vieux = o.data
    o.modifiers.clear()
    o.data = me
    bpy.data.meshes.remove(vieux)


def ajouter(piece, bm, zone, biseau=0.0, seg=2, angle=35, zones_faces=None, lisse=True):
    """crée une partie (objet temporaire) de la pièce « piece », biseau + normales pondérées appliqués.
    zones_faces(face) -> nom de zone (ou None) pour donner une autre zone à certaines faces."""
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
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < math.radians(angle)
        else:
            e.smooth = False
    me = bpy.data.meshes.new(piece + "_tmp")
    bm.to_mesh(me)
    bm.free()
    for z in zs:
        me.materials.append(NEON_MATS[z] if z in NEON_MATS else mat_zone(z))
    o = bpy.data.objects.new(piece + "_tmp", me)
    bpy.context.scene.collection.objects.link(o)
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
    if o.modifiers:
        _appliquer_mods(o)
    PIECES.setdefault(piece, []).append(o)
    return o


def assembler():
    objs = {}
    for piece, lst in PIECES.items():
        if len(lst) > 1:
            with bpy.context.temp_override(active_object=lst[0], object=lst[0], selected_objects=lst,
                                           selected_editable_objects=lst):
                bpy.ops.object.join()
        o = lst[0]
        o.name = piece
        o.data.name = piece
        objs[piece] = o
    return objs


def marqueur(nom, pos):
    bm = bm_boite(-0.05, 0.05, -0.05, 0.05, -0.05, 0.05)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.get("Marqueur") or bpy.data.materials.new("Marqueur")
    me.materials.append(m)
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.transform(Matrix.Translation(Vector(pos)))
    o.hide_render = True
    return o


def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# =====================================================================================================  UV + BAKE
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


REDUCTION_UV = {"Dessous": 0.33, "Interieur": 0.55, "Dessous_C": 0.8}


def uv_atlas(tex):
    """UN atlas pour toutes les pièces texturées. Les faces cachées (dessous, zones « petites ») reçoivent
    3 fois moins de place."""
    _mode_edition(tex, lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(52), island_margin=0.002,
                                                        area_weight=0.0, correct_aspect=True,
                                                        scale_to_bounds=False))
    for o in tex:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        noms = [s.material.name[2:] if s.material else "" for s in o.material_slots]
        for ilot in _ilots(bm, uvl):
            k = 1.0
            for f in ilot:
                kf = REDUCTION_UV.get(noms[f.material_index], 1.0)
                if f.normal.z < -0.7 and f.calc_center_median().z < 0.45:
                    kf = 0.33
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
    """studs par pixel de l'atlas (médiane sur les faces visibles)"""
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
    zid = ZID.get(m.name[2:], 0)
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
        nt.links.new(g.outputs["True Normal"], vm.inputs[0])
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


def cuire_donnees(tex, ecarter=()):
    """cuit les cartes de données (float) : id de zone, position, normale, arêtes, AO.
    ecarter = objets éloignés pendant l'AO (serrure, couvercle) : rien de noir n'apparaît quand ils bougent"""
    sc = bpy.context.scene
    gpu()
    sc.render.bake.margin = 10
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
    res = {}
    sc.world.light_settings.distance = 0.7
    for quoi, typ, ech in (("id", "EMIT", 1), ("pos", "EMIT", 1), ("nor", "EMIT", 1), ("bord", "EMIT", 16),
                           ("ao", "AO", 160)):
        t0 = time.time()
        img = bpy.data.images.new("D_" + quoi, RES, RES, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in mats:
            _passe(m, quoi, img)
        sc.cycles.samples = ech
        if quoi == "ao":
            for k, o in enumerate(ecarter):
                o.matrix_world = Matrix.Translation((0, 0, 40 + 20 * k)) @ o.matrix_world
        bpy.ops.object.bake(type=typ, margin=10, margin_type="EXTEND", use_clear=True)
        if quoi == "ao":
            for o in ecarter:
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
    t = np.asarray(t)
    if a.ndim == 2 or (hasattr(b, "ndim") and b.ndim == 2):
        t = t[..., None]
    return a * (1 - t) + b * t


def etoile_sdf(px, py, r, rapport=0.45, branches=5, rot=0.0):
    """distance signée (approx.) à une étoile centrée en 0 (pointe vers +y)"""
    ang = np.arctan2(px, py) - rot
    secteur = 2 * np.pi / branches
    a = np.mod(ang + secteur / 2, secteur) - secteur / 2
    rr = np.hypot(px, py)
    x, y = rr * np.sin(np.abs(a)), rr * np.cos(a)
    # segment entre la pointe (0, r) et le creux (r*rapport*sin(s/2), r*rapport*cos(s/2))
    qx, qy = r * rapport * math.sin(secteur / 2), r * rapport * math.cos(secteur / 2)
    ex, ey = qx - 0.0, qy - r
    wx, wy = x, y - r
    h = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
    dx, dy = wx - ex * h, wy - ey * h
    d = np.hypot(dx, dy)
    signe = np.sign(ex * wy - ey * wx)
    return d * signe


class Toile:
    """sous-ensemble de texels d'une zone : P (n,3), N (n,3), u, v, dom, bord, ao"""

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


def f_bois(T, base, sombre, largeur=0.48, orig_cote=0.0, orig_dessus=0.0, grain=0.28, var=0.07, sillon=0.04,
           prof=0.018, rugo=0.74, vernis=False, dome=None, sens="auto", seed=3, couleur_grain=None):
    u, v, dom = T.u, T.v, T.dom
    if dome is not None:                            # couvercle bombé : planches le long de X, suivant l'arc
        yc, zc, ry, rz = dome
        phi = np.arctan2((T.P[:, 2] - zc) / rz, T.P[:, 1] / ry)
        bout = np.abs(T.N[:, 0]) > 0.6               # bouts plats : planches horizontales classiques
        v = np.where(bout, T.P[:, 2], phi * (ry + rz) / 2)
        u = np.where(bout, T.P[:, 1], T.P[:, 0])
        o = 0.0
    else:
        o = np.where(dom == 2, orig_dessus, orig_cote)
    if sens == "long":                              # planche unique : veinage le long de la plus grande dimension
        t = np.zeros_like(v)
        k = np.zeros_like(v)
        d = np.full_like(v, 10.0)
    else:
        t = (v - o) / largeur
        k = np.floor(t)
        f = t - k
        d = np.minimum(f, 1 - f) * largeur
    joint = 1 - sstep(sillon * 0.5, sillon * 0.5 + 0.022, d)
    hp = hash2(k + 31 * dom, dom, seed)
    gu, gv = (u, v) if sens != "vertical" else (v, u)
    g = fbm(gu * 0.55 + hp * 11.0, gv * 7.5 + k * 3.1, 3, seed)
    veine = sstep(0.56, 0.72, g) * 0.75 + sstep(0.45, 0.5, fbm(gu * 1.6, gv * 22.0, 2, seed + 5)) * 0.25
    b = c01(base)[None, :] * (1 + (hp[:, None] - 0.5) * 2 * var)
    cg = c01(couleur_grain if couleur_grain else tuple(x * 0.78 for x in base))
    C = mix(b, np.broadcast_to(cg, b.shape), veine * grain)
    C = mix(C, np.broadcast_to(c01(sombre), C.shape), joint * 0.9)
    T.C[:] = C
    T.R[:] = rugo + 0.1 * joint - (0.0 if not vernis else 0.05 * (1 - veine))
    T.M[:] = 0.0
    T.H[:] = -prof * sstep(sillon * 0.5 + 0.03, sillon * 0.25, d) - 0.0025 * veine


def f_peinture_planches(T, base, sombre, largeur=0.44, orig_cote=0.0, orig_dessus=0.0, prof=0.016, rugo=0.55,
                        var=0.035, seed=5):
    """bois peint : joints de planches, très peu de veinage, teinte presque unie (cartoon)"""
    o = np.where(T.dom == 2, orig_dessus, orig_cote)
    t = (T.v - o) / largeur
    k = np.floor(t)
    f = t - k
    d = np.minimum(f, 1 - f) * largeur
    joint = 1 - sstep(0.018, 0.04, d)
    hp = hash2(k + 31 * T.dom, T.dom, seed)
    g = fbm(T.u * 0.5 + hp * 7, T.v * 6.0 + k * 2.3, 3, seed)
    b = c01(base)[None, :] * (1 + (hp[:, None] - 0.5) * 2 * var) * (1 - 0.05 * sstep(0.55, 0.75, g)[:, None])
    T.C[:] = mix(b, np.broadcast_to(c01(sombre), b.shape), joint * 0.85)
    T.R[:] = rugo + 0.1 * joint
    T.M[:] = 0.0
    T.H[:] = -prof * sstep(0.05, 0.015, d)


def f_metal(T, base, eclat, rugo=0.38, metal=0.85, brosse=0.0, seed=7, ao_force=0.5):
    n = fbm(T.u * 2.0, T.v * 2.0, 3, seed)
    b = c01(base)[None, :] * (0.94 + 0.12 * n[:, None])
    if brosse > 0:
        s = fbm(T.u * 0.8, T.v * 40.0, 2, seed + 3)
        b = b * (1 - brosse * 0.5 + brosse * s[:, None])
    e = np.clip(T.B * 3.2, 0, 1)
    T.C[:] = mix(b, np.broadcast_to(c01(eclat), b.shape), e * 0.85)
    T.R[:] = rugo + 0.08 * (n - 0.5) - 0.12 * e
    T.M[:] = metal
    T.H[:] = 0.0


def f_or(T, base=(246, 184, 58), eclat=(255, 236, 160), rugo=0.27, seed=11):
    f_metal(T, base, eclat, rugo=rugo, metal=1.0, seed=seed)


def f_peinture(T, base, eclat=None, rugo=0.5, metal=0.0, usure=None, seed=13):
    n = fbm(T.u * 1.5, T.v * 1.5, 3, seed)
    b = c01(base)[None, :] * (0.97 + 0.06 * n[:, None])
    e = np.clip(T.B * 3.2, 0, 1)
    if usure is not None:                           # arêtes usées : la matière dessous apparaît
        T.C[:] = mix(b, np.broadcast_to(c01(usure), b.shape), sstep(0.25, 0.55, e * (0.7 + 0.6 * n)))
    elif eclat is not None:
        T.C[:] = mix(b, np.broadcast_to(c01(eclat), b.shape), e * 0.6)
    else:
        T.C[:] = b
    T.R[:] = rugo
    T.M[:] = metal
    T.H[:] = 0.0


def f_velours(T, base, sombre, bouton=None, pas=0.46, rugo=0.86):
    """velours capitonné en losanges (doublure de coffre), boutons dorés aux croisements"""
    q1, q2 = (T.u + T.v) / pas, (T.u - T.v) / pas
    d1, d2 = np.abs(q1 - np.round(q1)), np.abs(q2 - np.round(q2))
    dm = np.minimum(d1, d2)
    couture = 1 - sstep(0.02, 0.07, dm)
    coussin = np.sqrt(np.clip(dm * 2, 0, 1))
    b = c01(base)[None, :] * (0.72 + 0.28 * coussin[:, None])
    T.C[:] = mix(b, np.broadcast_to(c01(sombre), b.shape), couture * 0.7)
    T.R[:] = rugo
    T.M[:] = 0.0
    T.H[:] = 0.035 * coussin
    if bouton is not None:
        bt = 1 - sstep(0.07, 0.1, np.hypot(d1, d2))
        T.C[:] = mix(T.C, np.broadcast_to(c01(bouton), T.C.shape), bt)
        T.M[:] = bt
        T.R[:] = T.R * (1 - bt) + 0.3 * bt
        T.H[:] = T.H * (1 - bt) + 0.04 * bt


def f_uni(T, base, rugo=0.7, metal=0.0):
    T.C[:] = c01(base)[None, :]
    T.R[:] = rugo
    T.M[:] = metal
    T.H[:] = 0.0


TYPES = {"bois": f_bois, "planches_peintes": f_peinture_planches, "metal": f_metal, "or": f_or,
         "peinture": f_peinture, "uni": f_uni, "velours": f_velours}


def peindre(D, specs, tex_s, hauteur_totale):
    """D = cartes cuites ; specs = {zone: dict(type=..., ao=..., motifs=[fn(T)], ...)}"""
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
        sp = dict(specs.get(z, {"type": "uni", "base": (255, 0, 255)}))
        msk = Z == zid
        T = Toile(P[msk], N[msk], B[msk], AO[msk])
        typ = sp.pop("type")
        aof = sp.pop("ao", 0.55)
        motifs = sp.pop("motifs", [])
        degrade = sp.pop("degrade", 0.12)
        TYPES[typ](T, **sp)
        for mf in motifs:
            mf(T)
        # dégradé cartoon (un peu plus sombre en bas) + occlusion ambiante
        g = 1 - degrade + degrade * np.clip(T.P[:, 2] / hauteur_totale, 0, 1)
        T.C *= (g * (1 - aof + aof * T.AO))[:, None]
        C[msk], R[msk], M[msk], H[msk] = T.C, T.R, T.M, T.H
    # carte de normales tangente depuis la hauteur (dans l'espace UV, continuité vérifiée par la position)
    Nrm = normale_depuis_hauteur(H, P, valide, tex_s)
    # remplir le fond (mipmaps propres)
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
        g = np.where(okp & okm, (hp - hm) / (2 * s), np.where(okp, (hp - H) / s, np.where(okm, (H - hm) / s, 0)))
        return g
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
    img = bpy.data.images.new(os.path.basename(chemin), w, h, alpha=alpha is not None, float_buffer=False)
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


def mat_cuit(nom, dossier, Id):
    m = bpy.data.materials.new(nom)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(suffixe, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(dossier, "%s_%s.png" % (Id, suffixe)), check_existing=False)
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
            if exclure:
                c = o.matrix_world @ p.center
                if exclure(c):
                    continue
            fs.append([base + i for i in p.vertices])
    return BVHTree.FromPolygons(vs, fs)


def angle_max_libre(objs, cfg):
    """plus grand angle d'ouverture (pas de 5°) sans que le couvercle traverse le corps (hors charnières)"""
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    axe = (B - A).normalized()

    def pres_axe(c):
        d = (c - A) - axe * (c - A).dot(axe)
        return d.length < cfg.get("rayon_charniere", 0.2) + 0.12
    fixes = [o for n, o in objs.items() if n == "Corps" or cfg["suit"].get(n) == "Corps"]
    mobiles = [o for n, o in objs.items() if n == "Couvercle" or cfg["suit"].get(n) == "Couvercle"]
    t_fixe = bvh(fixes, exclure=pres_axe)
    dernier = 0
    for ang in range(5, 181, 5):
        t_mob = bvh(mobiles, M=mat_ouverture(cfg, ang), exclure=None)
        if t_fixe.overlap(t_mob):
            # tolère les contacts juste sur l'axe
            break
        dernier = ang
    return dernier


# =====================================================================================================  RENDUS
def boite_englobante(objs, M=None):
    pts = []
    for o in objs:
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            pts.append(p)
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs))), pts


def camera_auto(direction, lens, remplir, res, objs, vise_decal=(0, 0, 0)):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    cd = bpy.data.cameras.new("Cam")
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cam = bpy.data.objects.new("Cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    mn, mx, pts = boite_englobante(objs)
    c = (mn + mx) / 2 + Vector(vise_decal)
    d = Vector(direction).normalized()
    dist = (mx - mn).length * lens / 30.0
    cd.clip_start, cd.clip_end = 0.05, 500
    for it in range(8):
        cam.location = c + d * dist
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        pr = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(p.x for p in pr), max(p.x for p in pr)
        y0, y1 = min(p.y for p in pr), max(p.y for p in pr)
        cx, cy = (x0 + x1) / 2 - 0.5, (y0 + y1) / 2 - 0.5
        asp = res[1] / res[0]
        cd.shift_x += cx * (1.0 if res[0] >= res[1] else res[0] / res[1])
        cd.shift_y += cy * (asp if res[0] >= res[1] else 1.0)
        k = max((x1 - x0) / remplir[0], (y1 - y0) / remplir[1])
        dist *= 0.35 + 0.65 * k
    return cam


def lampe(nom, pos, vise, energie, taille, couleur=(1, 1, 1), typ="AREA"):
    d = bpy.data.lights.new(nom, typ)
    d.energy = energie
    d.color = couleur
    if typ == "AREA":
        d.size = taille
        d.shape = "DISK"
    else:
        d.shadow_soft_size = taille
    o = bpy.data.objects.new(nom, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def monde_degrade(bas, haut, force=1.0):
    w = bpy.context.scene.world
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
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.40, 0.75
    ramp.color_ramp.elements[0].color = lin(bas)
    ramp.color_ramp.elements[1].color = lin(haut)
    nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = force


def monde_uni(c, force):
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = lin(c)
    bg.inputs["Strength"].default_value = force
    nt.links.new(bg.outputs[0], out.inputs[0])


def nettoyer_studio():
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(("Studio_", "Cam", "Lueur")):
            bpy.data.objects.remove(o, do_unlink=True)


def regler_rendu(ech, transparent=False):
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
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"


def studio_vitrine(cfg, visibles):
    nettoyer_studio()
    sc = bpy.context.scene
    monde_degrade((16, 18, 26), (58, 64, 82), 1.0)
    mn, mx, _ = boite_englobante(visibles)
    c = (mn + mx) / 2
    # sol sombre brillant
    bm = bm_boite(-60, 60, -60, 60, -0.02, 0.0)
    me = bpy.data.meshes.new("Studio_Sol")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("Studio_Sol")
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin((22, 24, 32))
    b.inputs["Roughness"].default_value = 0.32
    me.materials.append(m)
    sol = bpy.data.objects.new("Studio_Sol", me)
    sc.collection.objects.link(sol)
    lampe("Studio_Cle", c + Vector((6.5, -8.5, 5.5)), c, 4200, 6.0, (1.0, 0.97, 0.92))
    lampe("Studio_Appoint", c + Vector((-9.0, -5.0, 3.5)), c, 1900, 7.0, (0.92, 0.95, 1.0))
    lampe("Studio_Contour", c + Vector((-4.0, 8.5, 6.5)), c, 5200, 3.5, (0.88, 0.93, 1.0))
    lampe("Studio_Dessus", c + Vector((0.0, 2.0, 9.0)), c, 450, 8.0)
    sc.view_settings.exposure = -0.55


def appliquer_neons(objs, cfg, force=6.0):
    for n, o in objs.items():
        if n.startswith("Neon_"):
            m = mat_neon("NeonRendu_" + n, cfg["accent"], force)
            o.data.materials.clear()
            o.data.materials.append(m)


def rendre(chemin):
    sc = bpy.context.scene
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    sc.render.filepath = chemin
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("   rendu %.1f s -> %s" % (time.time() - t0, chemin))


def poser_couvercle(objs, cfg, angle):
    M = mat_ouverture(cfg, angle)
    for n, o in objs.items():
        if n == "Couvercle" or cfg["suit"].get(n) == "Couvercle":
            o.matrix_world = M


def rendus(objs, cfg, dossier):
    Id = cfg["id"]
    visibles = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    ech = 24 if RAPIDE else 160
    # --- vitrine (3/4, fond studio)
    regler_rendu(ech)
    studio_vitrine(cfg, visibles)
    appliquer_neons(objs, cfg, 2.2)
    camera_auto((0.78, -1.0, 0.52), 60, (0.62, 0.74), (1920, 1080), visibles)
    rendre(os.path.join(dossier, "rendus", "vitrine.png"))
    # --- ouverte (couvercle à 110°, serrure partie, lumière qui jaillit)
    nettoyer_studio()
    poser_couvercle(objs, cfg, 110)
    objs["Serrure"].hide_render = True
    studio_vitrine(cfg, visibles)
    appliquer_neons(objs, cfg, 2.6)
    ci = Vector(cfg["centre_cavite"])
    lampe("Lueur_Interieur", ci, ci + Vector((0, 0, 3)), 350, 1.2, tuple(x for x in lin(cfg["accent"])[:3]),
          typ="POINT")
    lampe("Lueur_Jaillit", ci + Vector((0, 0, 1.2)), ci + Vector((0, 3, 3)), 600, 1.5,
          tuple(x for x in lin(cfg["accent"])[:3]), typ="POINT")
    vis2 = [o for n, o in objs.items() if not n.startswith("Marqueur") and n != "Serrure"]
    camera_auto((0.62, -1.0, 0.8), 55, (0.66, 0.84), (1920, 1080), vis2)
    rendre(os.path.join(dossier, "rendus", "ouverte.png"))
    poser_couvercle(objs, cfg, 0)
    objs["Serrure"].hide_render = False
    # --- icône 512, fond transparent
    nettoyer_studio()
    regler_rendu(32 if RAPIDE else 192, transparent=True)
    appliquer_neons(objs, cfg, 2.0)
    monde_uni((96, 102, 118), 0.42)
    mn, mx, _ = boite_englobante(visibles)
    c = (mn + mx) / 2
    lampe("Studio_Cle", c + Vector((6.0, -8.5, 6.5)), c, 3800, 6.0, (1.0, 0.97, 0.93))
    lampe("Studio_Appoint", c + Vector((-8.0, -6.0, 3.0)), c, 1500, 7.0)
    lampe("Studio_Contour", c + Vector((-3.0, 9.0, 7.0)), c, 4200, 3.5, (0.9, 0.94, 1.0))
    bpy.context.scene.view_settings.exposure = -0.2
    camera_auto((0.66, -1.0, 0.62), 70, (0.86, 0.86), (1024, 1024), visibles)
    brut = os.path.join(dossier, "rendus", "_icone_brute.png")
    rendre(brut)
    icone(brut, os.path.join(dossier, "icone_%s.png" % Id))
    os.remove(brut)                                 # rendu brut 1024 : intermédiaire, pas livré
    nettoyer_studio()


def icone(source, cible, rayon=4.0, couleur=(22, 18, 30)):
    """réduit 1024 -> 512 (moyenne prémultipliée) + contour sombre anticrénelé"""
    im = bpy.data.images.load(source, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    a = a.reshape(h, w, 4)
    pm = a[..., :3] * a[..., 3:4]
    pm = pm.reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
    al = a[..., 3].reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3))
    col = np.where(al[..., None] > 1e-4, pm / np.maximum(al[..., None], 1e-4), 0)
    R = int(math.ceil(rayon + 1))
    ad = np.zeros_like(al)
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            dist = math.hypot(dx, dy)
            k = min(1.0, max(0.0, rayon + 0.5 - dist))
            if k <= 0:
                continue
            ad = np.maximum(ad, _voisin(al, dy, dx) * k)
    oc = c01(couleur)[None, None, :]
    out_a = al + ad * (1 - al)
    out_c = (col * al[..., None] + oc * (ad * (1 - al))[..., None]) / np.maximum(out_a[..., None], 1e-4)
    sauver_png(cible, out_c, True, out_a)


# =====================================================================================================  EXPORT + FICHE
def finaliser_materiaux(objs, dossier, Id, cfg):
    mc = mat_cuit("Caisse_" + Id, dossier, Id)
    for n, o in objs.items():
        if n in ("Corps", "Couvercle", "Serrure"):
            o.data.materials.clear()
            o.data.materials.append(mc)
        elif n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon("Neon", cfg["accent"]))


def exporter_fbx(objs, chemin):
    vl = bpy.context.view_layer
    for o in bpy.context.scene.objects:
        o.select_set(False)
    liste = [o for o in objs.values()]
    for o in liste:
        o.select_set(True)
    vl.objects.active = liste[0]
    for o in liste:                                 # triangulé ici : Roblox ne redécoupe pas les n-gones concaves
        md = o.modifiers.new("Triangule", "TRIANGULATE")
        md.quad_method, md.ngon_method, md.keep_custom_normals = "FIXED", "CLIP", True
    bpy.ops.export_scene.fbx(filepath=chemin, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
                             mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    for o in liste:
        o.modifiers.remove(o.modifiers["Triangule"])
    print("   FBX", chemin, os.path.getsize(chemin), "octets")


def vers_roblox(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


def ecrire_fiche(objs, cfg, dossier, angle_libre, tex_s):
    Id = cfg["id"]
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite_englobante(list(pieces.values()))
    tri = {n: triangles(o) for n, o in pieces.items()}
    mk = {n: list(sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
          for n, o in objs.items() if n.startswith("Marqueur")}
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    fiche = {
        "id": Id,
        "nom_jeu": cfg["nom"],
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
            "pieces_qui_tournent": ["Couvercle"] + [n for n, s in cfg["suit"].items() if s == "Couvercle"],
        },
        "serrure": cfg.get("note_serrure", "pièce libre : elle saute / tourne avant l'ouverture"),
        "textures": {"Couleur": "%s_Couleur.png" % Id, "Normale": "%s_Normale.png" % Id,
                     "Rugosite": "%s_Rugosite.png" % Id, "Metal": "%s_Metal.png" % Id,
                     "sur": ["Corps", "Couvercle", "Serrure"],
                     "note": "un seul atlas 1024 pour les 3 pièces (SurfaceAppearance identique) ; normale tangente "
                             "OpenGL (Y+) ; les Neon_* n'ont pas de texture",
                     "studs_par_pixel": round(tex_s, 4)},
        "accent_vitrine": list(cfg["accent"]),
        "triangles_total": sum(tri.values()),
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
            e["suit"] = cfg["suit"].get(n, "Corps")
        pmn, pmx, _ = boite_englobante([o])
        e["centre_blender"] = [round(x, 3) for x in (pmn + pmx) / 2]
        fiche["pieces"][n] = e
    with open(os.path.join(dossier, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    return fiche


# =====================================================================================================  LES 5 CAISSES
X0, Y0 = 2.25, 1.6          # demi-gabarit commun (4,5 x 3,2)


def coin_L(X, Y, c, e, ti, a, sx, sy):
    """polylignes (extérieure, intérieure) d'une cornière en L autour du coin (sx*X, sy*Y) d'un rectangle
    chanfreiné (c) ; e = débord extérieur, ti = profondeur dans le mur, a = longueur des ailes"""
    O = inset(rect(X, Y, c), -e)
    I = inset(rect(X, Y, c), ti)
    if c > 0:
        oc, ic = [O[3], O[4]], [I[3], I[4]]
    else:
        oc, ic = [O[2]], [I[2]]
    ext = [(X + e, Y - c - a)] + oc + [(X - c - a, Y + e)]
    intr = [(X - ti, Y - c - a)] + ic + [(X - c - a, Y - ti)]
    f = lambda p: (p[0] * sx, p[1] * sy)
    ext, intr = [f(p) for p in ext], [f(p) for p in intr]
    if sx * sy < 0:
        ext, intr = ext[::-1], intr[::-1]
    return ext, intr


def cuve_lumineuse(poly, z_fond, z_haut, zone="Interieur"):
    """murs intérieurs (texturés, sombres) + fond lumineux Neon_Interieur (dalle de 0,04 stud)"""
    ajouter("Corps", bm_cuve(poly, z_fond, z_haut, fond=False), zone, 0.0)
    ajouter("Neon_Interieur", bm_prisme(poly, z_fond - 0.04, z_fond, "z"), "Neon_Interieur", 0, lisse=False)


def neon_init(cfg, noms):
    for n in noms:
        NEON_MATS[n] = mat_neon("NeonZ_" + n, cfg["accent"])


# ------------------------------------------------------------------------------------------------- STARTER
def starter():
    cfg = dict(id="Starter", nom="STARTER CRATE", accent=(80, 195, 110))
    Hc, gap, Ht = 2.28, 0.08, 3.2
    Hl = Hc + gap
    xp, yp, t = 2.15, 1.5, 0.4
    cav = (xp - t, yp - t)
    neon_init(cfg, ["Neon_Fente", "Neon_Interieur"])
    # --- corps : coque en planches, ceintures haut/bas, montants d'angle, feuillards de fer
    ajouter("Corps", bm_coque(rect(xp, yp), 0, Hc - 0.03, t), "Bois", 0.03, 2)
    for z0, z1 in ((0.0, 0.42), (Hc - 0.42, Hc)):
        ajouter("Corps", bm_anneau(rect(xp + 0.06, yp + 0.06), rect(xp, yp), z0, z1), "Cadre_H", 0.025, 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (X0 - 0.5), sx * X0))
            y0, y1 = sorted((sy * (Y0 - 0.5), sy * Y0))
            ajouter("Corps", bm_boite(x0, x1, y0, y1, 0, Hc), "Cadre_V", 0.05, 2)
    for xs in (-1.2, 1.2):
        for sy in (-1, 1):
            y0, y1 = sorted((sy * 1.56, sy * 1.67))
            ajouter("Corps", bm_boite(xs - 0.17, xs + 0.17, y0, y1, 0.0, Hc), "Fer", 0.025, 2)
            for z in (0.21, Hc / 2, Hc - 0.21):
                ajouter("Corps", bm_rivet((xs, sy * 1.67, z), (0, sy, 0)), "Fer_Rivet", 0, angle=40)
        # charnières (sur l'axe)
        ajouter("Corps", bm_cyl((xs, 1.72, Hc + gap / 2), (1, 0, 0), 0.12, 0.42, 10), "Fer", 0.02, 1)
    # --- couvercle
    ajouter("Couvercle", bm_boite(-xp, xp, -yp, yp, Hl, Ht - 0.1), "Bois_C", 0.03, 2,
            zones_faces=lambda f: "Dessous_C" if f.normal.z < -0.9 else None)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (X0 - 0.5), sx * X0))
            y0, y1 = sorted((sy * (Y0 - 0.5), sy * Y0))
            ajouter("Couvercle", bm_boite(x0, x1, y0, y1, Hl, Ht + 0.02), "Cadre_V", 0.05, 2,
                    zones_faces=lambda f: "Dessous" if f.normal.z < -0.9 else None)
    # cadre du dessus (peint en vert)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (Y0 - 0.5), sy * Y0))
        ajouter("Couvercle", bm_boite(-X0 + 0.5, X0 - 0.5, y0, y1, Ht - 0.22, Ht), "Vert", 0.035, 2)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (X0 - 0.5), sx * X0))
        ajouter("Couvercle", bm_boite(x0, x1, -Y0 + 0.5, Y0 - 0.5, Ht - 0.22, Ht), "Vert", 0.035, 2)
    for xs in (-1.2, 1.2):
        ext = [(-1.67, Hl + 0.04), (-1.67, Ht + 0.07), (1.67, Ht + 0.07), (1.67, Hl + 0.04)]
        intr = [(-1.6, Hl + 0.04), (-1.6, Ht), (1.6, Ht), (1.6, Hl + 0.04)]
        ajouter("Couvercle", bm_bande(ext, intr, xs - 0.17, xs + 0.17, axe="x"), "Fer", 0.02, 1)
        ajouter("Couvercle", bm_rivet((xs, -1.67, Hl + 0.25), (0, -1, 0)), "Fer_Rivet", 0, angle=40)
        ajouter("Couvercle", bm_rivet((xs, 1.67, Hl + 0.25), (0, 1, 0)), "Fer_Rivet", 0, angle=40)
        for y in (-1.2, 0.0, 1.2):
            ajouter("Couvercle", bm_rivet((xs, y, Ht + 0.07), (0, 0, 1)), "Fer_Rivet", 0, angle=40)
    # moraillon (sur le couvercle) + crampillon
    ajouter("Couvercle", bm_boite(-0.2, 0.2, -1.66, -1.56, 1.98, Hl + 0.36), "Fer", 0.025, 2)
    ajouter("Couvercle", bm_boite(-0.06, 0.06, -1.86, -1.62, 2.07, 2.15), "Fer", 0.015, 1)
    ajouter("Couvercle", bm_rivet((0, -1.66, Hl + 0.2), (0, -1, 0), 0.06), "Fer_Rivet", 0, angle=40)
    # --- serrure : cadenas
    ajouter("Serrure", bm_boite(-0.3, 0.3, -1.9, -1.7, 1.48, 2.02), "Cadenas", 0.07, 2)
    arc_e = [(0.22, 1.98)] + [(0.22 * math.cos(a), 2.06 + 0.22 * math.sin(a)) for a in np.linspace(0, math.pi, 11)] + [(-0.22, 1.98)]
    arc_i = [(0.13, 1.98)] + [(0.13 * math.cos(a), 2.06 + 0.13 * math.sin(a)) for a in np.linspace(0, math.pi, 11)] + [(-0.13, 1.98)]
    ajouter("Serrure", bm_bande(arc_e, arc_i, -1.84, -1.76, axe="y"), "Fer_Clair", 0.012, 1)
    # --- néons
    ajouter("Neon_Fente", bm_anneau(rect(cav[0] + 0.25, cav[1] + 0.25), rect(*cav), Hc - 0.06, Hl - 0.005),
            "Neon_Fente", 0, lisse=False)
    cuve_lumineuse(rect(*cav), 0.3, Hc - 0.03)
    cfg.update(
        Hc=Hc, Ht=Ht, rayon_charniere=0.12,
        charniere_A=(1.45, 1.72, Hc + gap / 2), charniere_B=(-1.45, 1.72, Hc + gap / 2),
        centre_cavite=(0, 0, 1.2), avant=(0, -Y0 - 1.0, Ht / 2),
        suit={"Neon_Fente": "Corps", "Neon_Interieur": "Corps"},
        note_serrure="cadenas en fer accroché au moraillon du couvercle : il saute (et peut tourner) avant que le couvercle s'ouvre",
    )
    bois = (226, 162, 92)
    specs = {
        "Bois": dict(type="bois", base=bois, sombre=(118, 68, 34), largeur=0.48, orig_cote=0.42, orig_dessus=0.0),
        "Bois_C": dict(type="bois", base=bois, sombre=(118, 68, 34), largeur=0.43, orig_cote=Hl, orig_dessus=-1.1,
                       seed=9),
        "Cadre_H": dict(type="bois", base=(196, 128, 66), sombre=(110, 62, 30), sens="long", grain=0.4, seed=21),
        "Cadre_V": dict(type="bois", base=(196, 128, 66), sombre=(110, 62, 30), sens="vertical", largeur=9.0,
                        grain=0.4, seed=23),
        "Vert": dict(type="peinture", base=(62, 182, 92), usure=(196, 128, 66), rugo=0.72),
        "Fer": dict(type="metal", base=(74, 82, 98), eclat=(150, 160, 178), rugo=0.42, metal=0.75, ao=0.45),
        "Fer_Rivet": dict(type="metal", base=(104, 112, 128), eclat=(190, 198, 212), rugo=0.35, metal=0.8, ao=0.3),
        "Fer_Clair": dict(type="metal", base=(150, 158, 172), eclat=(220, 226, 236), rugo=0.3, metal=0.9, ao=0.3),
        "Cadenas": dict(type="metal", base=(112, 120, 136), eclat=(200, 208, 222), rugo=0.32, metal=0.85, ao=0.35,
                        motifs=[motif_trou_serrure((0, 1.75), "y", (26, 28, 36))]),
        "Dessous": dict(type="uni", base=(96, 62, 34), rugo=0.85),
        "Dessous_C": dict(type="bois", base=(170, 112, 60), sombre=(92, 52, 26), largeur=0.5, orig_dessus=-1.5,
                          seed=31, degrade=0.0),
        "Interieur": dict(type="bois", base=(150, 96, 50), sombre=(80, 44, 20), largeur=0.5, orig_cote=0.3, seed=41,
                          degrade=0.0, ao=0.3),
    }
    return cfg, specs


def motif_trou_serrure(centre, axe_face, couleur, taille=1.0):
    """trou de serrure peint (cercle + trapèze) sur les faces qui regardent -Y (axe_face="y") ou +Z ("z")"""
    def f(T):
        if axe_face == "y":
            m = T.N[:, 1] < -0.8
            px, py = T.P[:, 0] - centre[0], T.P[:, 2] - centre[1]
        else:
            m = T.N[:, 2] > 0.8
            px, py = T.P[:, 0] - centre[0], T.P[:, 1] - centre[1]
        px, py = px / taille, py / taille
        rond = np.hypot(px, py - 0.03) - 0.065
        larg = 0.035 + (0.03 - py) * 0.18
        fente = np.maximum(np.abs(px) - larg, np.maximum(py - 0.03, -0.13 - py))
        d = np.minimum(rond, fente)
        a = (1 - sstep(-0.006, 0.006, d)) * m
        T.C[:] = mix(T.C, np.broadcast_to(c01(couleur), T.C.shape), a)
        T.R[:] = T.R * (1 - a) + 0.9 * a
        T.M[:] = T.M * (1 - a)
        T.H[:] = T.H - 0.02 * a
    return f


# ------------------------------------------------------------------------------------------------- OUTLAW
def outlaw():
    cfg = dict(id="Outlaw", nom="OUTLAW CRATE", accent=(70, 140, 255))
    Hc, gap, Ht = 2.2, 0.08, 3.18
    Hl = Hc + gap
    X, Y, c, t = 2.15, 1.55, 0.24, 0.42      # X réduit + poignées plates : largeur hors tout ~4,65 studs
    prof = rect(X, Y, c)
    cav = inset(prof, t)
    neon_init(cfg, ["Neon_Fente", "Neon_Interieur", "Neon_Voyants"])
    # --- corps peint
    ajouter("Corps", bm_coque(prof, 0, Hc - 0.03, t), "Bleu", 0.03, 2)
    # ceinture basse en acier
    ajouter("Corps", bm_anneau(inset(prof, -0.05), prof, 0.0, 0.24), "Acier", 0.02, 2)
    # cornières d'acier (bas)
    for sx in (-1, 1):
        for sy in (-1, 1):
            e, i = coin_L(X, Y, c, 0.07, 0.3, 0.42, sx, sy)
            ajouter("Corps", bm_bande(e, i, 0.0, 0.62), "Acier", 0.04, 2)
            for zz in (0.42,):
                for (px, py, nx, ny) in ((sx * (X - c - 0.24), sy * (Y + 0.07), 0, sy), (sx * (X + 0.07), sy * (Y - c - 0.24), sx, 0)):
                    ajouter("Corps", bm_rivet((px, py, zz), (nx, ny, 0), 0.06), "Acier_Rivet", 0, angle=40)
    # poignées latérales
    for sx in (-1, 1):
        for yy in (-0.55, 0.55):
            x0, x1 = sorted((sx * X, sx * (X + 0.19)))
            ajouter("Corps", bm_boite(x0, x1, yy - 0.07, yy + 0.07, 1.36, 1.6), "Acier", 0.025, 1)
        ajouter("Corps", bm_cyl((sx * (X + 0.15), 0, 1.48), (0, 1, 0), 0.065, 1.26, 8), "Acier_Fonce", 0.0)
    # loquets (corps) + voyants
    for xs in (-1.3, 1.3):
        ajouter("Corps", bm_boite(xs - 0.26, xs + 0.26, -Y - 0.08, -Y + 0.02, 1.62, Hc - 0.02), "Acier", 0.025, 2)
        lev = [(xs - 0.15, 1.7), (xs + 0.15, 1.7), (xs + 0.11, Hc + 0.22), (xs - 0.11, Hc + 0.22)]
        ajouter("Corps", bm_prisme(lev, -Y - 0.16, -Y - 0.07, axe="y"), "Acier_Fonce", 0.02, 1)
        ajouter("Neon_Voyants", bm_boite(xs - 0.1, xs + 0.1, -Y - 0.11, -Y - 0.06, 1.72, 1.8), "Neon_Voyants", 0,
                lisse=False)
    # --- couvercle
    def dessous(f):
        return "Dessous" if f.normal.z < -0.9 else None
    bmc = bm_prisme(prof, Hl, Ht, "z")
    chanfreiner(bmc, lambda e: all(abs(v.co.z - Ht) < 1e-4 for v in e.verts), 0.16)
    ajouter("Couvercle", bmc, "Bleu_C", 0.03, 2,
            zones_faces=lambda f: "Dessous_C" if f.normal.z < -0.9 else ("Acier" if 0.2 < f.normal.z < 0.95 else None))
    for sx in (-1, 1):
        for sy in (-1, 1):
            e, i = coin_L(X, Y, c, 0.07, 0.3, 0.42, sx, sy)
            bmk = bm_bande(e, i, Ht - 0.56, Ht + 0.05)
            ajouter("Couvercle", bmk, "Acier", 0.05, 2, zones_faces=dessous)
            for (px, py, nx, ny) in ((sx * (X - c - 0.24), sy * (Y + 0.07), 0, sy), (sx * (X + 0.07), sy * (Y - c - 0.24), sx, 0)):
                ajouter("Couvercle", bm_rivet((px, py, Ht - 0.3), (nx, ny, 0), 0.06), "Acier_Rivet", 0, angle=40)
    for xs in (-1.3, 1.3):
        ajouter("Couvercle", bm_boite(xs - 0.2, xs + 0.2, -Y - 0.06, -Y + 0.02, Hl - 0.02, Hl + 0.34), "Acier", 0.02,
                2, zones_faces=dessous)
    # charnières
    for xs in (-1.3, 1.3):
        ajouter("Corps", bm_cyl((xs, Y + 0.13, Hc + gap / 2), (1, 0, 0), 0.13, 0.5, 10), "Acier_Fonce", 0.02, 1)
        ajouter("Corps", bm_boite(xs - 0.22, xs + 0.22, Y - 0.02, Y + 0.06, Hc - 0.4, Hc), "Acier", 0.02, 1)
        ajouter("Couvercle", bm_boite(xs - 0.22, xs + 0.22, Y - 0.02, Y + 0.06, Hl, Hl + 0.4), "Acier", 0.02, 1,
                zones_faces=dessous)
    # --- serrure : boîtier à pince au centre
    corps_s = [(-0.36, 1.66), (0.36, 1.66), (0.42, 1.78), (0.42, 2.44), (0.3, 2.56), (-0.3, 2.56), (-0.42, 2.44),
               (-0.42, 1.78)]
    ajouter("Serrure", bm_prisme(corps_s, -Y - 0.2, -Y - 0.02, axe="y"), "Acier_Serrure", 0.035, 2)
    ajouter("Serrure", bm_boite(-0.24, 0.24, -Y - 0.27, -Y - 0.18, 1.92, 2.3), "Bleu_Vif", 0.025, 2)
    # --- néons
    ajouter("Neon_Fente", bm_anneau(inset(prof, t - 0.25), cav, Hc - 0.06, Hl - 0.005), "Neon_Fente", 0, lisse=False)
    cuve_lumineuse(cav, 0.3, Hc - 0.03)
    cfg.update(
        Hc=Hc, Ht=Ht, rayon_charniere=0.13,
        charniere_A=(1.55, Y + 0.13, Hc + gap / 2), charniere_B=(-1.55, Y + 0.13, Hc + gap / 2),
        centre_cavite=(0, 0, 1.2), avant=(0, -Y0 - 1.0, Ht / 2),
        suit={"Neon_Fente": "Corps", "Neon_Interieur": "Corps", "Neon_Voyants": "Corps"},
        note_serrure="boîtier de fermeture en acier à cheval sur la fente : il saute avant l'ouverture",
    )
    bleu, bleu_s = (40, 84, 186), (20, 42, 104)
    specs = {
        "Bleu": dict(type="planches_peintes", base=bleu, sombre=bleu_s, largeur=0.46, orig_cote=0.24, rugo=0.66,
                     motifs=[motif_outlaw_flancs()]),
        "Bleu_C": dict(type="planches_peintes", base=bleu, sombre=bleu_s, largeur=0.5, orig_cote=Hl, rugo=0.78,
                       orig_dessus=-1.25, motifs=[motif_outlaw_dessus()]),
        "Bleu_Vif": dict(type="peinture", base=(70, 140, 255), eclat=(190, 215, 255), rugo=0.35),
        "Acier": dict(type="metal", base=(112, 122, 140), eclat=(214, 222, 236), rugo=0.3, metal=0.9, ao=0.45),
        "Acier_Fonce": dict(type="metal", base=(62, 68, 82), eclat=(150, 160, 178), rugo=0.36, metal=0.85, ao=0.45),
        "Acier_Rivet": dict(type="metal", base=(150, 160, 176), eclat=(230, 236, 246), rugo=0.28, metal=0.9, ao=0.3),
        "Acier_Serrure": dict(type="metal", base=(86, 94, 110), eclat=(200, 210, 226), rugo=0.3, metal=0.9, ao=0.4,
                              motifs=[motif_trou_serrure((0, 1.79), "y", (20, 24, 34), 0.8)]),
        "Dessous": dict(type="uni", base=(22, 34, 66), rugo=0.8),
        "Dessous_C": dict(type="planches_peintes", base=(30, 56, 130), sombre=(14, 28, 70), largeur=0.5,
                          orig_dessus=-1.5, rugo=0.7, degrade=0.0),
        "Interieur": dict(type="planches_peintes", base=(26, 48, 110), sombre=(12, 24, 60), largeur=0.46,
                          orig_cote=0.3, rugo=0.75, degrade=0.0, ao=0.3),
    }
    return cfg, specs


def motif_outlaw_dessus():
    """deux chevrons qui pointent vers l'avant (bleu vif cerclé de blanc) sur le dessus du couvercle"""
    def f(T):
        m = (T.N[:, 2] > 0.9).astype(np.float32)
        x, y = T.P[:, 0], T.P[:, 1]
        a = np.zeros_like(x)
        liser = np.zeros_like(x)
        for y0 in (-0.85, 0.05):
            d = (y - y0) - np.abs(x) * 0.62
            dans = (1 - sstep(-0.01, 0.01, np.abs(d - 0.21) - 0.21)) * (1 - sstep(-0.01, 0.01, np.abs(x) - 1.25))
            bord = (1 - sstep(-0.01, 0.01, np.abs(d - 0.21) - 0.28)) * (1 - sstep(-0.01, 0.01, np.abs(x) - 1.32))
            a = np.maximum(a, dans)
            liser = np.maximum(liser, bord)
        liser = liser * m
        a = a * m
        T.C[:] = mix(T.C, np.broadcast_to(c01((236, 242, 252)), T.C.shape), liser)
        T.C[:] = mix(T.C, np.broadcast_to(c01((70, 140, 255)), T.C.shape), a)
        T.R[:] = T.R * (1 - liser) + 0.4 * liser
    return f


def motif_outlaw_flancs():
    """bande bleu vif + filet blanc qui font le tour du corps (faces verticales)"""
    def f(T):
        m = (np.abs(T.N[:, 2]) < 0.5).astype(np.float32)
        z = T.P[:, 2]
        bande = (1 - sstep(-0.008, 0.008, np.abs(z - 1.0) - 0.16)) * m
        filet = (1 - sstep(-0.008, 0.008, np.abs(z - 1.27) - 0.035)) * m
        T.C[:] = mix(T.C, np.broadcast_to(c01((70, 140, 255)), T.C.shape), bande)
        T.C[:] = mix(T.C, np.broadcast_to(c01((236, 242, 252)), T.C.shape), filet)
        T.R[:] = T.R * (1 - np.maximum(bande, filet)) + 0.5 * np.maximum(bande, filet)
    return f


# ------------------------------------------------------------------------------------------------- BOUNTY
def bounty():
    cfg = dict(id="Bounty", nom="BOUNTY CRATE", accent=(165, 90, 245))
    zp, Hc, gap = 0.2, 2.02, 0.07
    Hl = Hc + gap
    xp, yp, t = 2.13, 1.48, 0.38
    cav = (xp - t, yp - t)
    hjupe, hdome = 0.2, 0.95
    zc = Hl + hjupe
    Ht = zc + hdome
    neon_init(cfg, ["Neon_Fente", "Neon_Interieur", "Neon_Gemme"])
    # --- corps : bois laqué violet, ferrures dorées, pieds dorés
    ajouter("Corps", bm_coque(rect(xp, yp), zp, Hc - 0.03, t), "Violet", 0.03, 2,
            zones_faces=lambda f: "Dessous" if f.normal.z < -0.9 else None)
    for z0, z1 in ((zp, zp + 0.24), (Hc - 0.24, Hc)):
        ajouter("Corps", bm_anneau(rect(xp + 0.05, yp + 0.05), rect(xp, yp), z0, z1), "Or", 0.02, 2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            e, i = coin_L(xp, yp, 0.0, 0.09, 0.3, 0.3, sx, sy)
            ajouter("Corps", bm_bande(e, i, zp, Hc), "Or", 0.03, 2)
            x0, x1 = sorted((sx * (xp - 0.42), sx * (xp + 0.09)))
            y0, y1 = sorted((sy * (yp - 0.42), sy * (yp + 0.09)))
            ajouter("Corps", bm_boite(x0, x1, y0, y1, 0.0, zp + 0.02), "Or_Fonce", 0.06, 2)
    for xs in (-1.32, 1.32):
        for sy in (-1, 1):
            y0, y1 = sorted((sy * yp, sy * (yp + 0.08)))
            ajouter("Corps", bm_boite(xs - 0.15, xs + 0.15, y0, y1, zp, Hc), "Or", 0.02, 2)
            for z in (zp + 0.48, (zp + Hc) / 2 + 0.12, Hc - 0.48):
                ajouter("Corps", bm_rivet((xs, sy * (yp + 0.08), z), (0, sy, 0), 0.06), "Or_Rivet", 0, angle=40)
    for xs in (-0.75, 0.75):
        ajouter("Corps", bm_cyl((xs * 2.2, yp + 0.12, Hc + gap / 2), (1, 0, 0), 0.11, 0.42, 10), "Or_Fonce", 0.02, 1)
    # --- couvercle bombé
    arc = [(yp * math.cos(a), zc + hdome * math.sin(a)) for a in np.linspace(0, math.pi, 15)]
    profil = [(-yp, Hl), (yp, Hl)] + arc
    ajouter("Couvercle", bm_prisme(profil, -xp, xp, "x"), "Violet_Dome", 0.03, 2, angle=30,
            zones_faces=lambda f: "Dessous_C" if f.normal.z < -0.9 else None)
    ligne = [(yp, Hl)] + arc + [(-yp, Hl)]
    ligne_e = decaler_ligne(ligne, -0.06)
    ligne_i = decaler_ligne(ligne, 0.30)
    for x0, x1 in ((xp - 0.24, xp + 0.04), (-xp - 0.04, -xp + 0.24)):
        ajouter("Couvercle", bm_bande(ligne_e, ligne_i, x0, x1, "x"), "Or", 0.03, 2, angle=30)
    for xs in (-1.32, 1.32):
        ajouter("Couvercle", bm_bande(decaler_ligne(ligne, -0.07), ligne, xs - 0.15, xs + 0.15, "x"), "Or", 0.02, 2,
                angle=30)
        for a in (0.35, 0.95, 1.57, 2.19, 2.79):
            p = Vector((xs, (yp + 0.07) * math.cos(a), zc + (hdome + 0.07) * math.sin(a)))
            nrm = Vector((0, math.cos(a) / yp, math.sin(a) / hdome)).normalized()
            ajouter("Couvercle", bm_rivet(p, nrm, 0.06), "Or_Rivet", 0, angle=40)
    # médaillon + gemme à l'avant du dôme
    a = math.radians(118)
    p = Vector((0, (yp + 0.0) * math.cos(a), zc + hdome * math.sin(a)))
    nrm = Vector((0, math.cos(a) / yp, math.sin(a) / hdome)).normalized()
    ajouter("Couvercle", bm_cyl(p + nrm * 0.02, nrm, 0.36, 0.14, 16), "Or", 0.035, 2)
    ajouter("Couvercle", bm_cyl(p + nrm * 0.1, nrm, 0.27, 0.06, 16), "Or_Fonce", 0.015, 1)
    ajouter("Neon_Gemme", bm_gemme(p + nrm * 0.17, nrm, 0.22, 0.1, 0.12, 8), "Neon_Gemme", 0, lisse=False)
    # languette du moraillon
    ajouter("Couvercle", bm_boite(-0.16, 0.16, -yp - 0.14, -yp - 0.06, 1.74, Hl + 0.3), "Or", 0.02, 2)
    # --- serrure : platine en écusson
    ecu = [(-0.36, 2.0), (0.36, 2.0), (0.36, 1.6), (0.24, 1.42), (0.0, 1.28), (-0.24, 1.42), (-0.36, 1.6)]
    ajouter("Serrure", bm_prisme(ecu, -yp - 0.26, -yp - 0.15, axe="y"), "Or_Serrure", 0.03, 2)
    ajouter("Serrure", bm_rivet((-0.24, -yp - 0.26, 1.88), (0, -1, 0), 0.045), "Or_Rivet", 0, angle=40)
    ajouter("Serrure", bm_rivet((0.24, -yp - 0.26, 1.88), (0, -1, 0), 0.045), "Or_Rivet", 0, angle=40)
    # --- néons
    ajouter("Neon_Fente", bm_anneau(rect(cav[0] + 0.24, cav[1] + 0.24), rect(*cav), Hc - 0.06, Hl - 0.005),
            "Neon_Fente", 0, lisse=False)
    cuve_lumineuse(rect(*cav), zp + 0.28, Hc - 0.03)
    cfg.update(
        Hc=Hc, Ht=Ht, rayon_charniere=0.11,
        charniere_A=(1.86, yp + 0.12, Hc + gap / 2), charniere_B=(-1.86, yp + 0.12, Hc + gap / 2),
        centre_cavite=(0, 0, 1.2), avant=(0, -Y0 - 1.0, Ht / 2),
        suit={"Neon_Fente": "Corps", "Neon_Interieur": "Corps", "Neon_Gemme": "Couvercle"},
        note_serrure="platine dorée en écusson devant la languette du couvercle : elle saute avant l'ouverture",
    )
    violet, violet_s = (96, 40, 166), (46, 16, 86)
    specs = {
        "Violet": dict(type="bois", base=violet, sombre=violet_s, largeur=0.4, orig_cote=zp + 0.24, grain=0.35,
                       var=0.05, rugo=0.52, vernis=True, couleur_grain=(74, 30, 132)),
        "Violet_Dome": dict(type="bois", base=violet, sombre=violet_s, largeur=0.36, orig_cote=Hl, grain=0.35,
                            var=0.05, rugo=0.52, vernis=True, dome=(0.0, zc, yp, hdome), couleur_grain=(74, 30, 132),
                            seed=8),
        "Dessous_C": dict(type="velours", base=(118, 52, 190), sombre=(50, 16, 90), bouton=(255, 200, 90),
                          degrade=0.0, ao=0.2),
        "Interieur": dict(type="velours", base=(110, 46, 180), sombre=(46, 14, 84), bouton=(255, 200, 90),
                          degrade=0.0, ao=0.3),
        "Or": dict(type="or", ao=0.4),
        "Or_Fonce": dict(type="or", base=(206, 140, 40), eclat=(255, 214, 120), ao=0.45),
        "Or_Rivet": dict(type="or", base=(255, 206, 90), eclat=(255, 246, 200), ao=0.25),
        "Or_Serrure": dict(type="or", ao=0.35, motifs=[motif_trou_serrure((0, 1.7), "y", (40, 18, 60), 1.15)]),
        "Dessous": dict(type="uni", base=(48, 20, 80), rugo=0.8),
    }
    return cfg, specs


# ------------------------------------------------------------------------------------------------- VAULT
def vault():
    cfg = dict(id="Vault", nom="LEGEND VAULT", accent=(255, 165, 40))
    zp, Hc, gap, Ht = 0.22, 2.24, 0.07, 3.16
    Hl = Hc + gap
    X, Y, c, t = 2.16, 1.48, 0.32, 0.42
    prof = rect(X, Y, c)
    cav = inset(prof, t)
    neon_init(cfg, ["Neon_Fente", "Neon_Interieur", "Neon_Bandes", "Neon_Bandes_C", "Neon_Cadran", "Neon_Gemme"])

    def dessous(f):
        return "Dessous" if f.normal.z < -0.9 else None
    # --- corps blindé, une seule ceinture dorée en bas, pieds sombres
    ajouter("Corps", bm_coque(prof, zp, Hc - 0.03, t), "Blindage", 0.035, 2, zones_faces=dessous)
    ajouter("Corps", bm_anneau(inset(prof, -0.05), prof, zp, zp + 0.22), "Or", 0.02, 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (X - 0.66), sx * (X - 0.06)))
            y0, y1 = sorted((sy * (Y - 0.6), sy * (Y - 0.06)))
            ajouter("Corps", bm_boite(x0, x1, y0, y1, 0.0, zp + 0.02), "Blindage_Fonce", 0.07, 1)
    # pare-chocs d'angle massifs (bas) + gros boulon doré sur chaque chanfrein
    for sx in (-1, 1):
        for sy in (-1, 1):
            e, i = coin_L(X, Y, c, 0.1, 0.3, 0.36, sx, sy)
            ajouter("Corps", bm_bande(e, i, zp - 0.02, zp + 0.66), "Blindage_Fonce", 0.06, 1)
            nrm = Vector((sx, sy, 0)).normalized()
            pc = Vector((sx * (X - c / 2), sy * (Y - c / 2), zp + 0.32)) + nrm * (0.1 * 1.0)
            ajouter("Corps", bm_rivet(pc, nrm, 0.1, 0.07, 8), "Or_Rivet", 0, angle=40)
    # plaques orange (avant x2, côtés, arrière) + boulons dorés
    def plaque(axe_n, signe, cu, demi_u, z0, z1):
        pr = rect(demi_u, (z1 - z0) / 2, 0.12)
        pr = [(u + cu, v + (z0 + z1) / 2) for u, v in pr]
        if axe_n == "y":
            a0, a1 = sorted((signe * (Y - 0.02), signe * (Y + 0.07)))
            bm = bm_prisme(pr, a0, a1, axe="y")
        else:
            a0, a1 = sorted((signe * (X - 0.02), signe * (X + 0.07)))
            bm = bm_prisme(pr, a0, a1, axe="x")
        ajouter("Corps", bm, "Orange", 0.03, 1)
        for du in (-demi_u + 0.14, demi_u - 0.14):
            for z in (z0 + 0.14, z1 - 0.14):
                if axe_n == "y":
                    pos, n = (cu + du, signe * (Y + 0.07), z), (0, signe, 0)
                else:
                    pos, n = (signe * (X + 0.07), cu + du, z), (signe, 0, 0)
                ajouter("Corps", bm_rivet(pos, n, 0.06, 0.05, 6), "Or_Rivet", 0, angle=40)
    zb, zh = 0.92, Hc - 0.3
    for cu in (-1.3, 1.3):
        plaque("y", -1, cu, 0.4, zb, zh)
    plaque("y", 1, 0.0, 1.3, zb, zh)
    for sx in (-1, 1):
        plaque("x", sx, 0.0, 0.78, zb, zh)
    # néons verticaux sur les 4 chanfreins : corps (du pare-choc à la fente) et couvercle (jusqu'à l'arête dorée)
    def bande(sx, sy, z0, z1):
        cx, cy = sx * (X - c / 2), sy * (Y - c / 2)
        n = Vector((sx, sy)).normalized()
        tg = Vector((-n.y, n.x))
        pts = [Vector((cx, cy)) + tg * s * 0.09 + n * d for s, d in ((-1, -0.02), (1, -0.02), (1, 0.05), (-1, 0.05))]
        return bm_prisme([(p.x, p.y) for p in pts], z0, z1, "z")
    for sx in (-1, 1):
        for sy in (-1, 1):
            ajouter("Neon_Bandes", bande(sx, sy, zp + 0.7, Hc - 0.02), "Neon_Bandes", 0, lisse=False)
            ajouter("Neon_Bandes_C", bande(sx, sy, Hl + 0.02, Ht - 0.42), "Neon_Bandes_C", 0, lisse=False)
    # cadran (serrure) + anneau lumineux
    zc_d = (zb + zh) / 2
    n_c = 20
    cercle = lambda r: [(r * math.cos(a), zc_d + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n_c + 1)[:-1]]
    ajouter("Neon_Cadran", bm_anneau(cercle(0.8), cercle(0.68), -Y - 0.1, -Y - 0.04, axe="y"), "Neon_Cadran", 0,
            lisse=False)
    ajouter("Corps", bm_cyl((0, -Y - 0.02, zc_d), (0, -1, 0), 0.9, 0.08, n_c), "Or_Fonce", 0.02, 1)
    ajouter("Serrure", bm_cyl((0, -Y - 0.11, zc_d), (0, -1, 0), 0.64, 0.16, n_c), "Or_Cadran", 0.035, 2)
    ajouter("Serrure", bm_cyl((0, -Y - 0.26, zc_d), (0, -1, 0), 0.25, 0.16, 12), "Or", 0.03, 1)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        d = Vector((math.cos(a), 0, math.sin(a)))
        cpos = Vector((0, -Y - 0.32, zc_d)) + d * 0.45
        ajouter("Serrure", bm_cyl(cpos, d, 0.06, 0.5, 6), "Or", 0.0)
        ajouter("Serrure", bm_sphere(Vector((0, -Y - 0.32, zc_d)) + d * 0.74, 0.12, 8, 6), "Or_Rivet", 0.0)
    # charnières
    for xs in (-1.3, 1.3):
        ajouter("Corps", bm_cyl((xs, Y + 0.17, Hc + gap / 2), (1, 0, 0), 0.17, 0.62, 10), "Blindage_Fonce", 0.025, 1)
        for d in (-0.34, 0.34):
            ajouter("Corps", bm_cyl((xs + d, Y + 0.17, Hc + gap / 2), (1, 0, 0), 0.18, 0.06, 10), "Or", 0.01, 1)
    # --- couvercle blindé : arête dorée chanfreinée, plaque orange, emblème doré + gemme
    bmc = bm_prisme(prof, Hl, Ht - 0.1, "z")
    chanfreiner(bmc, lambda e: all(abs(v.co.z - (Ht - 0.1)) < 1e-4 for v in e.verts), 0.24)
    ajouter("Couvercle", bmc, "Blindage_C", 0.03, 2,
            zones_faces=lambda f: "Dessous_C" if f.normal.z < -0.9 else ("Or" if 0.2 < f.normal.z < 0.95 else None))
    pl = bm_prisme(rect(1.3, 0.76, 0.2), Ht - 0.14, Ht, "z")
    chanfreiner(pl, lambda e: all(abs(v.co.z - Ht) < 1e-4 for v in e.verts), 0.06)
    ajouter("Couvercle", pl, "Orange", 0.02, 1, zones_faces=dessous)
    los = [(0, -0.6), (0.6, 0), (0, 0.6), (-0.6, 0)]
    em = bm_prisme(los, Ht - 0.02, Ht + 0.12, "z")
    chanfreiner(em, lambda e: all(abs(v.co.z - (Ht + 0.12)) < 1e-4 for v in e.verts), 0.07)
    ajouter("Couvercle", em, "Or", 0.015, 1, zones_faces=dessous)
    ajouter("Neon_Gemme", bm_gemme((0, 0, Ht + 0.12), (0, 0, 1), 0.36, 0.16, 0.12, 8), "Neon_Gemme", 0, lisse=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ajouter("Couvercle", bm_rivet((sx * 1.08, sy * 0.56, Ht), (0, 0, 1), 0.07, 0.06, 6), "Or_Rivet", 0,
                    angle=40)
    # --- néons fente + intérieur (velours noir capitonné)
    ajouter("Neon_Fente", bm_anneau(inset(prof, t - 0.25), cav, Hc - 0.06, Hl - 0.005), "Neon_Fente", 0, lisse=False)
    cuve_lumineuse(cav, zp + 0.3, Hc - 0.03)
    cfg.update(
        Hc=Hc, Ht=Ht + 0.28, rayon_charniere=0.18,
        charniere_A=(1.7, Y + 0.17, Hc + gap / 2), charniere_B=(-1.7, Y + 0.17, Hc + gap / 2),
        centre_cavite=(0, 0, 1.3), avant=(0, -Y0 - 1.0, Ht / 2),
        suit={"Neon_Fente": "Corps", "Neon_Interieur": "Corps", "Neon_Bandes": "Corps", "Neon_Cadran": "Corps",
              "Neon_Bandes_C": "Couvercle", "Neon_Gemme": "Couvercle"},
        note_serrure="cadran doré à 3 branches (axe = -Y Blender / +Z Roblox, centre = centre_blender) : il tourne puis saute",
    )
    specs = {
        "Blindage": dict(type="metal", base=(46, 50, 62), eclat=(130, 138, 156), rugo=0.56, metal=0.45, brosse=0.25,
                         ao=0.5),
        "Blindage_C": dict(type="metal", base=(46, 50, 62), eclat=(130, 138, 156), rugo=0.6, metal=0.4, brosse=0.25,
                           ao=0.5),
        "Blindage_Fonce": dict(type="metal", base=(32, 34, 44), eclat=(110, 116, 132), rugo=0.48, metal=0.6, ao=0.5),
        "Orange": dict(type="peinture", base=(255, 140, 22), eclat=(255, 210, 140), rugo=0.42, metal=0.15, ao=0.45),
        "Or": dict(type="or", base=(252, 192, 64), ao=0.4),
        "Or_Fonce": dict(type="or", base=(214, 146, 40), eclat=(255, 220, 130), ao=0.45),
        "Or_Rivet": dict(type="or", base=(255, 210, 96), eclat=(255, 248, 210), ao=0.25),
        "Or_Cadran": dict(type="or", base=(252, 192, 64), ao=0.35, motifs=[motif_graduations((0, zc_d), 0.64)]),
        "Dessous": dict(type="uni", base=(26, 28, 34), rugo=0.8),
        "Dessous_C": dict(type="velours", base=(40, 36, 46), sombre=(14, 12, 18), bouton=(255, 196, 80), degrade=0.0,
                          ao=0.2),
        "Interieur": dict(type="velours", base=(40, 36, 46), sombre=(14, 12, 18), bouton=(255, 196, 80), degrade=0.0,
                          ao=0.3),
    }
    return cfg, specs


def motif_graduations(centre, r):
    """graduations sombres autour du cadran (face avant)"""
    def f(T):
        m = (T.N[:, 1] < -0.8).astype(np.float32)
        px, pz = T.P[:, 0] - centre[0], T.P[:, 2] - centre[1]
        rr = np.hypot(px, pz)
        ang = np.arctan2(pz, px)
        k = 24
        a = np.mod(ang * k / (2 * np.pi) + 0.5, 1.0) - 0.5
        trait = (1 - sstep(0.07, 0.12, np.abs(a))) * sstep(r - 0.17, r - 0.15, rr) * (1 - sstep(r - 0.05, r - 0.03, rr))
        grand = (np.abs(np.mod(ang * 4 / (2 * np.pi) + 0.5, 1.0) - 0.5) < 0.03) * sstep(r - 0.27, r - 0.25, rr) * (1 - sstep(r - 0.05, r - 0.03, rr))
        anneau = (1 - sstep(0.008, 0.016, np.abs(rr - (r - 0.3))))
        a2 = np.clip(np.maximum(np.maximum(trait, grand), anneau) * m, 0, 1)
        T.C[:] = mix(T.C, np.broadcast_to(c01((70, 40, 10)), T.C.shape), a2)
        T.R[:] = T.R * (1 - a2) + 0.6 * a2
        T.M[:] = T.M * (1 - a2) + 0.4 * a2
        T.H[:] = T.H - 0.012 * a2
    return f


# ------------------------------------------------------------------------------------------------- NOEL
def noel():
    cfg = dict(id="Noel", nom="CHRISTMAS CRATE", accent=(255, 196, 70))
    Hc = 2.62
    xb, yb, t = 2.15, 1.5, 0.3
    cav = (xb - t, yb - t)
    xl, yl, tl = 2.27, 1.62, 0.07
    z0l, Ht = 2.30, 3.02
    rub, ep = 0.25, 0.035
    neon_init(cfg, ["Neon_Fente", "Neon_Interieur"])

    def dessous(f):
        return "Dessous" if f.normal.z < -0.9 else None
    # --- corps : boîte en papier cadeau
    ajouter("Corps", bm_coque(rect(xb, yb), 0, Hc, t), "Papier", 0.03, 2, zones_faces=dessous)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * yb, sy * (yb + ep)))
        ajouter("Corps", bm_boite(-rub, rub, y0, y1, 0.0, 2.22), "Ruban", 0.01, 1, zones_faces=dessous)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * xb, sx * (xb + ep)))
        ajouter("Corps", bm_boite(x0, x1, -rub, rub, 0.0, 2.22), "Ruban", 0.01, 1, zones_faces=dessous)
    # --- couvercle creux qui coiffe la boîte
    ajouter("Couvercle", bm_couvercle_creux(rect(xl, yl), z0l, Ht, tl, 0.12), "Papier_C", 0.03, 2,
            zones_faces=lambda f: "Dessous" if (f.normal.z < -0.9 or abs(f.calc_center_median().x) < xl - 0.01
                                                and abs(f.calc_center_median().y) < yl - 0.01
                                                and f.calc_center_median().z < Ht - 0.05) else None)
    extA = [(-xl - ep, z0l), (-xl - ep, Ht + ep), (xl + ep, Ht + ep), (xl + ep, z0l)]
    intA = [(-xl, z0l), (-xl, Ht), (xl, Ht), (xl, z0l)]
    ajouter("Couvercle", bm_bande(extA, intA, -rub, rub, "y"), "Ruban", 0.01, 1)
    extB = [(-yl - ep * 2, z0l), (-yl - ep * 2, Ht + ep * 2), (yl + ep * 2, Ht + ep * 2), (yl + ep * 2, z0l)]
    intB = [(-yl, z0l), (-yl, Ht), (yl, Ht), (yl, z0l)]
    ajouter("Couvercle", bm_bande(extB, intB, -rub, rub, "x"), "Ruban", 0.01, 1)
    # --- noeud : 4 boucles, 2 pans, coeur
    zt = Ht + ep * 2
    K = Vector((0, 0, zt + 0.16))

    def boucle(direction, inclin, L, H, larg, n=22):
        u = Vector(direction).normalized()
        z = Vector((0, 0, 1))
        uu = u * math.cos(inclin) + z * math.sin(inclin)
        ww = -u * math.sin(inclin) + z * math.cos(inclin)
        v = u.cross(z).normalized()
        pts, ups, ls = [], [], []
        for i in range(n):
            s = 2 * math.pi * i / n
            x = L * (1 - math.cos(s)) / 2
            y = H * math.sin(s) * (0.55 + 0.45 * (1 - math.cos(s)) / 2)
            pts.append(K + uu * x + ww * y)
            ups.append(v)
            ls.append(larg * (0.42 + 0.58 * math.sin(s / 2)))
        return bm_ruban(pts, ups, larg, 0.06, ferme=True, largeurs=ls)
    for d in ((1, 0.1, 0), (-1, -0.1, 0)):
        ajouter("Couvercle", boucle(d, math.radians(27), 1.32, 0.62, 0.66, 24), "Noeud", 0.0, angle=40)
    for sx in (-1, 1):
        pts = [K + Vector((sx * 0.12, -0.1, -0.12)), Vector((sx * 0.42, -0.5, zt + 0.07)),
               Vector((sx * 0.72, -0.95, zt + 0.045)), Vector((sx * 0.95, -1.35, zt + 0.035)),
               Vector((sx * 1.06, -1.62, zt - 0.06)), Vector((sx * 1.1, -yl - 0.1, zt - 0.36))]
        ups = [Vector((1, -0.45 * sx, 0)) for _ in pts]
        ajouter("Couvercle", bm_ruban(pts, ups, 0.5, 0.06, encoche=0.2), "Noeud", 0.0, angle=40)
    ajouter("Couvercle", bm_boite(-0.3, 0.3, -0.27, 0.27, zt - 0.02, zt + 0.46), "Noeud", 0.13, 2)
    # houx : 3 grandes feuilles + 3 baies, posées sur le devant du coeur (bien visibles de 3/4 face)
    feuille = [(0.0, 0.0), (0.12, 0.08), (0.1, 0.18), (0.2, 0.25), (0.16, 0.37), (0.24, 0.45), (0.12, 0.5),
               (0.0, 0.62), (-0.12, 0.5), (-0.24, 0.45), (-0.16, 0.37), (-0.2, 0.25), (-0.1, 0.18), (-0.12, 0.08)]
    feuille = [(x * 1.45, y * 1.45) for x, y in feuille]
    H0 = K + Vector((0, -0.3, 0.24))
    for ang, incl in ((-52, 14), (52, 14), (0, 38)):
        bmf = bm_prisme(feuille, -0.025, 0.025, "z")
        for v in bmf.verts:                         # pli le long de la nervure : la feuille prend du volume
            v.co.z += 0.26 * abs(v.co.x)
        M = (Matrix.Translation(H0) @ Matrix.Rotation(math.radians(ang + 180), 4, "Z") @
             Matrix.Rotation(math.radians(incl), 4, "X"))
        transformer(bmf, M)
        ajouter("Couvercle", bmf, "Houx", 0.012, 1)
    for p in ((-0.12, -0.1, 0.1), (0.12, -0.1, 0.1), (0.0, -0.02, 0.27)):
        ajouter("Couvercle", bm_sphere(H0 + Vector(p), 0.13, 10, 7), "Baie", 0.0, angle=60)
    # --- serrure : grelot doré accroché sous le ruban, devant
    gc = Vector((0, -yl - ep * 2 - 0.2, z0l - 0.2))
    ajouter("Serrure", bm_sphere(gc, 0.22, 14, 10), "Grelot", 0.0, angle=60)
    ajouter("Serrure", bm_cyl(gc + Vector((0, 0, 0.2)), (0, 0, 1), 0.08, 0.07, 10), "Ruban", 0.0)
    cy, cz = gc.y + 0.07, gc.z + 0.3
    ajouter("Serrure", bm_bande([(cy + 0.08 * math.cos(a), cz + 0.08 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]],
                                [(cy + 0.045 * math.cos(a), cz + 0.045 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]],
                                -0.025, 0.025, "x", ferme=True), "Ruban", 0.0)
    # --- néons : liseré lumineux sous le couvercle + intérieur
    ajouter("Neon_Fente", bm_anneau(rect(xb + 0.045, yb + 0.045), rect(xb - 0.02, yb - 0.02), z0l - 0.08, z0l),
            "Neon_Fente", 0, lisse=False)
    cuve_lumineuse(rect(*cav), 0.25, Hc)
    cfg.update(
        Hc=Hc, Ht=zt + 0.9, rayon_charniere=0.05,
        charniere_A=(1.6, yl + 0.02, z0l), charniere_B=(-1.6, yl + 0.02, z0l),
        centre_cavite=(0, 0, 1.4), avant=(0, -Y0 - 1.0, Ht / 2),
        suit={"Neon_Fente": "Corps", "Neon_Interieur": "Corps"},
        note_serrure="grelot doré pendu au ruban, devant le couvercle : il saute (et tinte) avant l'ouverture",
    )
    rouge, or_ = (214, 28, 50), (255, 196, 70)
    specs = {
        "Papier": dict(type="peinture", base=rouge, rugo=0.68, motifs=[motif_papier(or_)], ao=0.5),
        "Papier_C": dict(type="peinture", base=rouge, rugo=0.68, motifs=[motif_papier(or_)], ao=0.5),
        "Interieur": dict(type="peinture", base=(240, 214, 160), rugo=0.75, degrade=0.0, ao=0.35),
        "Ruban": dict(type="or", base=(252, 190, 64), eclat=(255, 240, 180), rugo=0.3, ao=0.35,
                      motifs=[motif_ruban()]),
        "Noeud": dict(type="or", base=(252, 186, 58), eclat=(255, 240, 180), rugo=0.3, ao=0.45),
        "Houx": dict(type="peinture", base=(36, 160, 84), eclat=(140, 230, 150), rugo=0.35, ao=0.4),
        "Baie": dict(type="peinture", base=(232, 24, 44), eclat=(255, 150, 150), rugo=0.22, ao=0.3),
        "Grelot": dict(type="or", base=(255, 196, 70), ao=0.3, motifs=[motif_grelot(gc)]),
        "Dessous": dict(type="uni", base=(130, 16, 32), rugo=0.7),
    }
    return cfg, specs


def motif_papier(or_):
    """papier cadeau : petites étoiles dorées en quinconce + points blancs (motif sur chaque face)"""
    def f(T):
        pas = 0.74
        u, v = T.u / pas, T.v / pas
        j = np.floor(v)
        u2 = u + 0.5 * (np.mod(j, 2))
        i = np.floor(u2)
        lx, ly = (u2 - i - 0.5) * pas, (v - j - 0.5) * pas
        rot = (hash2(i, j, 4) - 0.5) * 0.8
        taille = np.where(hash2(i, j, 9) > 0.5, 0.14, 0.1)
        d = etoile_sdf(lx, ly, taille, 0.46, 5, rot)
        etoile = 1 - sstep(-0.006, 0.006, d)
        T.C[:] = mix(T.C, np.broadcast_to(c01(or_), T.C.shape), etoile)
        T.M[:] = T.M * (1 - etoile) + 0.35 * etoile
        T.R[:] = T.R * (1 - etoile) + 0.45 * etoile
    return f


def motif_ruban():
    """deux fins liserés plus clairs le long des bords du ruban (effet satin)"""
    def f(T):
        x, y = T.P[:, 0], T.P[:, 1]
        # distance au bord du ruban : |x| ou |y| proche de 0.25 selon l'orientation
        d = np.minimum(np.abs(np.abs(x) - 0.19), np.abs(np.abs(y) - 0.19))
        a = (1 - sstep(0.012, 0.022, d)) * 0.6
        T.C[:] = mix(T.C, np.broadcast_to(c01((255, 244, 200)), T.C.shape), a)
    return f


def motif_grelot(gc):
    def f(T):
        p = T.P - np.array(gc)[None, :]
        fente_h = (1 - sstep(0.014, 0.024, np.abs(p[:, 2] + 0.05))) * (p[:, 1] < 0.1)
        fente_v = (1 - sstep(0.014, 0.024, np.abs(p[:, 0]))) * (p[:, 2] < -0.05)
        trous = np.maximum(fente_h, fente_v)
        T.C[:] = mix(T.C, np.broadcast_to(c01((60, 30, 10)), T.C.shape), trous)
        T.M[:] = T.M * (1 - trous)
        T.R[:] = T.R * (1 - trous) + 0.8 * trous
        T.H[:] = T.H - 0.015 * trous
    return f


CAISSES = {"Starter": starter, "Outlaw": outlaw, "Bounty": bounty, "Vault": vault, "Noel": noel}


# =====================================================================================================  PRINCIPAL
def construire(Id):
    t0 = time.time()
    print("=" * 30, Id)
    remise_a_zero()
    dossier = os.path.join(RACINE, Id)
    os.makedirs(os.path.join(dossier, "rendus"), exist_ok=True)
    cfg, specs = CAISSES[Id]()
    objs = assembler()
    pieces = {n: o for n, o in objs.items()}
    mn, mx, _ = boite_englobante(list(pieces.values()))
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    for nom, p in (("Marqueur_Charniere_A", A), ("Marqueur_Charniere_B", B),
                   ("Marqueur_Centre", Vector((0, 0, (mn.z + mx.z) / 2))), ("Marqueur_Dessous", Vector((0, 0, mn.z))),
                   ("Marqueur_Avant", Vector(cfg["avant"]))):
        objs[nom] = marqueur(nom, p)
    tex = [objs[n] for n in ("Corps", "Couvercle", "Serrure")]
    for n, o in objs.items():
        if not n.startswith("Marqueur"):
            print("   %-16s %6d triangles" % (n, triangles(o)))
    total = sum(triangles(o) for n, o in objs.items() if not n.startswith("Marqueur"))
    print("   TOTAL %d triangles (budget 6000)" % total)
    uv_atlas(tex)
    s = taille_texel(tex)
    print("   texel : %.4f stud/px (%.0f px/stud)" % (s, 1 / s))
    ecarter = [objs["Serrure"]] + [o for n, o in objs.items() if n == "Couvercle" or cfg["suit"].get(n) == "Couvercle"]
    D = cuire_donnees(tex, ecarter)
    C, R, M, Nrm = peindre(D, specs, s, mx.z - mn.z)
    sauver_png(os.path.join(dossier, Id + "_Couleur.png"), C, True)
    sauver_png(os.path.join(dossier, Id + "_Rugosite.png"), np.repeat(R[..., None], 3, -1), False)
    sauver_png(os.path.join(dossier, Id + "_Metal.png"), np.repeat(M[..., None], 3, -1), False)
    sauver_png(os.path.join(dossier, Id + "_Normale.png"), Nrm, False)
    finaliser_materiaux(objs, dossier, Id, cfg)
    angle = angle_max_libre(objs, cfg)
    print("   ouverture libre jusqu'à %d°" % angle)
    if not RAPIDE:
        exporter_fbx(objs, os.path.join(dossier, "Caisse_%s.fbx" % Id))
        f = ecrire_fiche(objs, cfg, dossier, angle, s)
        print("   fiche : %s" % json.dumps(f["taille_studs"]))
    rendus(objs, cfg, dossier)
    print("   %s fini en %.0f s" % (Id, time.time() - t0))


for _id in CHOIX:
    construire(_id)
print("CAISSES TERMINEES :", ", ".join(CHOIX))
