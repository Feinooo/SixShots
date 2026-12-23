# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- outils communs « meubles et caisses » (Blender 5.3, arrière-plan), 2026-12-23.
Repris du script de la caisse OUTLAW v4 (caisses_v4/Outlaw/caisse_Outlaw_v4.py : géométrie bmesh, normales pondérées,
cuisson des cartes de données, rendus studio, icône, export FBX) ; en plus : cuisson à 2048 puis réduction propre à 1024
(motifs peints sans crénelage), balayages, sections empilées, plaques trouées, bruit doux, métaux peints par rampe.
Le script qui s'en sert règle d'abord : PRE, ZONES, ACCENT, RES (carte cuite), RES_FINALE (texture livrée).
Unités : 1 unité = 1 stud. Avant = -Y (Blender) ; Roblox (x, y, z) = Blender (x, z, -y).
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

PRE = "OBJ_"
RES = 2048                       # cartes cuites et peinture
RES_FINALE = 1024                # textures livrées
ECH = 24.0                       # cartes de position : [-12, 12] studs -> [0, 1]
ZONES = []
ACCENT = (255, 226, 176)
ENCRE = (30, 22, 34)
COMPTES = {}


# ===================================================================================================  OUTILS
def lin(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def c01(c):
    return np.array(c[:3], np.float32) / 255.0


def materiau(zone):
    """matière de travail d'une zone (sert seulement à la cuisson)"""
    nom = PRE + "Z_" + zone
    return bpy.data.materials.get(nom) or bpy.data.materials.new(nom)


# ------------------------------------------------------------------------------------------ géométrie (bmesh)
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


def rect(x, y, c=0.0):
    if c <= 0:
        return [(-x, -y), (x, -y), (x, y), (-x, y)]
    return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]


def rect_rond(x, y, r, seg=4):
    """rectangle à coins ronds, CCW, demi-tailles x, y"""
    pts = []
    for cx, cy, a0 in ((x - r, -y + r, -90), (x - r, y - r, 0), (-x + r, y - r, 90), (-x + r, -y + r, 180)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def cercle(cx, cy, r, n, depart=0.0):
    return [(cx + r * math.cos(depart + 2 * math.pi * k / n), cy + r * math.sin(depart + 2 * math.pi * k / n))
            for k in range(n)]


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


def bm_prisme_plan(profil, a0, a1, O, U, V, W):
    """profil 2D (u, v) posé dans le plan (O, U, V), extrudé le long de W de a0 à a1"""
    bm = bmesh.new()
    O, U, V, W = Vector(O), Vector(U), Vector(V), Vector(W)
    bas = [bm.verts.new(O + U * p[0] + V * p[1] + W * a0) for p in profil]
    haut = [bm.verts.new(O + U * p[0] + V * p[1] + W * a1) for p in profil]
    n = len(profil)
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(haut)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_bande(ext, intr, a0, a1, axe="z", ferme=False, sans_interieur=False):
    """volume entre deux polylignes (même nombre de points), extrudé de a0 à a1 ; ferme = anneau ;
    sans_interieur : pas de face côté intr (elle est noyée dans le mur : triangles économisés)"""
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
        if not sans_interieur:
            bm.faces.new((ih[i], ih[j], ib[j], ib[i]))
        bm.faces.new((eh[i], eh[j], ih[j], ih[i]))
        bm.faces.new((ib[i], ib[j], eb[j], eb[i]))
    if not ferme:
        bm.faces.new((eb[0], eh[0], ih[0], ib[0]))
        bm.faces.new((eb[-1], ib[-1], ih[-1], eh[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_anneau(ext, intr, z0, z1, sans_interieur=False):
    return bm_bande(ext, intr, z0, z1, "z", ferme=True, sans_interieur=sans_interieur)


def _orienter(bm, c, axe):
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axe).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot, verts=bm.verts)


def bm_cyl(c, axe, r, L, n=12, r2=None, sans_bas=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r,
                          radius2=r if r2 is None else r2, depth=L)
    if sans_bas:
        f = min(bm.faces, key=lambda f: f.calc_center_median().z)
        bm.faces.remove(f)
    _orienter(bm, c, axe)
    return bm

def bm_tore(c, axe, R, r, nu=10, nv=4):
    bm = bmesh.new()
    rangs = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        ca, sa = math.cos(a), math.sin(a)
        rangs.append([bm.verts.new(((R + r * math.cos(2 * math.pi * j / nv)) * ca,
                                    (R + r * math.cos(2 * math.pi * j / nv)) * sa,
                                    r * math.sin(2 * math.pi * j / nv))) for j in range(nv)])
    for i in range(nu):
        i2 = (i + 1) % nu
        for j in range(nv):
            j2 = (j + 1) % nv
            bm.faces.new((rangs[i][j], rangs[i2][j], rangs[i2][j2], rangs[i][j2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _orienter(bm, c, axe)
    return bm


def bm_revolution(profil, O, d, n=24, depart=0.0):
    """solide de révolution autour de l'axe O + d*s : profil = [(r, s)] parcouru avec la matière à DROITE (la
    normale sortante est donc à gauche du sens de parcours) ; r = 0 -> un seul sommet (pointe / centre)"""
    bm = bmesh.new()
    O, d = Vector(O), Vector(d).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    rangs = []
    for r, s in profil:
        if r < 1e-7:
            rangs.append([bm.verts.new(O + d * s)])
        else:
            rangs.append([bm.verts.new(O + d * s + (u * math.cos(depart + 2 * math.pi * k / n)
                                                    + w * math.sin(depart + 2 * math.pi * k / n)) * r)
                          for k in range(n)])
    attendu = {}
    for i, (a, b) in enumerate(zip(rangs[:-1], rangs[1:])):
        (r0, s0), (r1, s1) = profil[i], profil[i + 1]
        n2 = (-(s1 - s0), (r1 - r0))                          # normale 2D sortante (r, s)
        for k in range(n):
            k2 = (k + 1) % n
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                f = bm.faces.new((a[0], b[k], b[k2]))
            elif len(b) == 1:
                f = bm.faces.new((a[k], a[k2], b[0]))
            else:
                f = bm.faces.new((a[k], a[k2], b[k2], b[k]))
            attendu[f] = n2
    bm.normal_update()
    for f, (nr, ns) in attendu.items():
        c = f.calc_center_median()
        rad = (c - O) - d * (c - O).dot(d)
        rad = rad.normalized() if rad.length > 1e-9 else u
        if f.normal.dot(rad * nr + d * ns) < 0:
            f.normal_flip()
    bm.normal_update()
    return bm


def bm_cadre_plan(poly, o_in, o_out, a0, a1, O, U, V, W):
    """cadre (lunette) autour d'un polygone 2D CCW posé dans le plan (O, U, V) : de o_in à o_out à l'extérieur du
    polygone, extrudé le long de W de a0 à a1 ; murs extérieur et intérieur + dessus (le dessous est posé)"""
    ext, intr = inset(poly, -o_out), inset(poly, -o_in)
    O, U, V, W = Vector(O), Vector(U), Vector(V), Vector(W)
    bm = bmesh.new()

    def pt(p, a):
        return bm.verts.new(O + U * p[0] + V * p[1] + W * a)
    eb, eh = [pt(p, a0) for p in ext], [pt(p, a1) for p in ext]
    ib, ih = [pt(p, a0) for p in intr], [pt(p, a1) for p in intr]
    n = len(poly)
    attendu = {}
    for i in range(n):
        j = (i + 1) % n
        dx, dy = poly[j][0] - poly[i][0], poly[j][1] - poly[i][1]
        dehors = U * dy - V * dx                       # normale sortante de l'arête (polygone CCW)
        attendu[bm.faces.new((eb[i], eb[j], eh[j], eh[i]))] = dehors
        attendu[bm.faces.new((ih[i], ih[j], ib[j], ib[i]))] = -dehors
        attendu[bm.faces.new((eh[i], eh[j], ih[j], ih[i]))] = W
    bm.normal_update()
    for f, v in attendu.items():
        if f.normal.dot(v) < 0:
            f.normal_flip()
    bm.normal_update()
    return bm


def bm_empile(sections, bas=True, haut=True):
    """volume fait de sections horizontales empilées : [(profil2D, z)] (même nombre de points, CCW), de bas en haut ;
    les replis (même z, profil plus petit) sont permis"""
    bm = bmesh.new()
    rangs = [[bm.verts.new((p[0], p[1], z)) for p in prof] for prof, z in sections]
    n = len(rangs[0])
    for a, b in zip(rangs[:-1], rangs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if bas:
        bm.faces.new(list(reversed(rangs[0])))
    if haut:
        bm.faces.new(rangs[-1])
    bm.normal_update()
    return bm


def bm_balaye(section, chemin, ferme=False, bouts=True, haut=(0, 0, 1)):
    """section 2D [(u, v)] (CCW vue depuis l'avant du chemin) balayée le long d'une ligne brisée 3D ; u = côté, v = haut"""
    pts = [Vector(p) for p in chemin]
    n = len(pts)
    h0 = Vector(haut)
    bm = bmesh.new()
    rangs = []
    for i, p in enumerate(pts):
        if ferme:
            t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        elif i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = ((pts[i + 1] - p).normalized() + (p - pts[i - 1]).normalized()).normalized()
        cote = t.cross(h0)
        if cote.length < 1e-4:
            cote = t.orthogonal()
        cote.normalize()
        v = cote.cross(t).normalized()
        rangs.append([bm.verts.new(p + cote * a + v * b) for a, b in section])
    m = len(section)
    for i in range(n if ferme else n - 1):
        a, b = rangs[i], rangs[(i + 1) % n]
        for k in range(m):
            k2 = (k + 1) % m
            bm.faces.new((a[k], a[k2], b[k2], b[k]))
    if bouts and not ferme:
        bm.faces.new(list(reversed(rangs[0])))
        bm.faces.new(rangs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_plaque_trouee(contour, trous, O, U, V):
    """face plane (normale U x V) bordée par contour (CCW) avec des trous [(polygone CCW)] ; -> bm, triangulée"""
    bm = bmesh.new()
    O, U, V = Vector(O), Vector(U), Vector(V)
    aretes = []
    for poly in [contour] + list(trous):
        vs = [bm.verts.new(O + U * p[0] + V * p[1]) for p in poly]
        for i in range(len(vs)):
            aretes.append(bm.edges.new((vs[i], vs[(i + 1) % len(vs)])))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=aretes)
    w = U.cross(V)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.dot(w) < 0:
            f.normal_flip()
    bm.normal_update()
    return bm


def bm_tube_plan(poly, a0, a1, O, U, V, W, dedans=False):
    """paroi seule : le polygone 2D (CCW) tiré le long de W de a0 à a1 ; dedans = normales vers l'intérieur"""
    bm = bmesh.new()
    O, U, V, W = Vector(O), Vector(U), Vector(V), Vector(W)
    b = [bm.verts.new(O + U * p[0] + V * p[1] + W * a0) for p in poly]
    h = [bm.verts.new(O + U * p[0] + V * p[1] + W * a1) for p in poly]
    n = len(poly)
    att = {}
    for i in range(n):
        j = (i + 1) % n
        dx, dy = poly[j][0] - poly[i][0], poly[j][1] - poly[i][1]
        d = U * dy - V * dx
        att[bm.faces.new((b[i], b[j], h[j], h[i]))] = -d if dedans else d
    bm.normal_update()
    for f, d in att.items():
        if f.normal.dot(d) < 0:
            f.normal_flip()
    bm.normal_update()
    return bm


def bm_polygone(poly, O, U, V):
    """une face plane, normale U x V"""
    bm = bmesh.new()
    O, U, V = Vector(O), Vector(U), Vector(V)
    f = bm.faces.new([bm.verts.new(O + U * p[0] + V * p[1]) for p in poly])
    bm.normal_update()
    if f.normal.dot(U.cross(V)) < 0:
        f.normal_flip()
    bm.normal_update()
    return bm


def transformer(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    if M.determinant() < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.normal_update()
    return bm


def miroir_x(bm):
    return transformer(bm, Matrix.Diagonal((-1, 1, 1, 1)))


def tourner(bm, centre, axe, angle_deg):
    c = Vector(centre)
    return transformer(bm, Matrix.Translation(c) @ Matrix.Rotation(math.radians(angle_deg), 4, axe) @ Matrix.Translation(-c))


# ------------------------------------------------------------------------------- pièces (accumulées puis posées)
ACC = {}


def ajouter(piece, bm, zone, biseau=0.0, seg=2, angle=35, zones_faces=None, lisse=True, lissage=50, filtre=None,
            cachee=None):
    """ajoute une partie à une pièce : biseau (limite par angle), zone par face, arêtes vives au-delà de « lissage »
    degrés ; cachee(point) -> True pour un point noyé : les faces dont tous les sommets le sont sont supprimées"""
    bm.normal_update()
    if biseau > 0:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(angle)
              and (filtre is None or filtre(e))]
        if ed:
            bmesh.ops.bevel(bm, geom=ed, offset=biseau, offset_type="OFFSET", segments=seg, profile=0.5,
                            affect="EDGES", clamp_overlap=True)
    if cachee is not None:
        mortes = [f for f in bm.faces if all(cachee(v.co) for v in f.verts)]
        if mortes:
            bmesh.ops.delete(bm, geom=mortes, context="FACES")
    bm.normal_update()
    zi = ZONES.index(zone)
    for f in bm.faces:
        z = zones_faces(f) if zones_faces else None
        f.material_index = ZONES.index(z) if z else zi
        f.smooth = lisse
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = lisse and e.calc_face_angle(0.0) < math.radians(lissage)
        else:
            e.smooth = False
    fr = sys._getframe(1)
    cle = "%s:%d %s/%s" % (fr.f_code.co_name, fr.f_lineno, piece, zone)
    COMPTES[cle] = COMPTES.get(cle, 0) + sum(len(f.verts) - 2 for f in bm.faces)
    me = bpy.data.meshes.new(PRE + "tmp")
    bm.to_mesh(me)
    bm.free()
    if piece not in ACC:
        ACC[piece] = bmesh.new()
    ACC[piece].from_mesh(me)
    bpy.data.meshes.remove(me)


def normales_ponderees(me, expo=2.0):
    """normales « pondérées par l'aire » (comme le modificateur Weighted Normal) : les grandes faces restent
    plates, les biseaux s'arrondissent. Calcul numpy, sans opérateur (marche dans le Blender du user)."""
    n = len(me.polygons)
    if n == 0:
        return
    me.polygons.foreach_set("use_smooth", [True] * n)
    pn = np.empty(n * 3, np.float32)
    me.polygons.foreach_get("normal", pn)
    pn = pn.reshape(n, 3)
    pa = np.empty(n, np.float32)
    me.polygons.foreach_get("area", pa)
    lt = np.empty(n, np.int32)
    me.polygons.foreach_get("loop_total", lt)
    nl = len(me.loops)
    lv = np.empty(nl, np.int32)
    me.loops.foreach_get("vertex_index", lv)
    lp = np.repeat(np.arange(n), lt)
    grp, ng = me.calc_smooth_groups(use_bitflags=False)
    g = np.asarray(grp, np.int64)[lp]
    cle = lv.astype(np.int64) * (int(ng) + 2) + g
    _, inv = np.unique(cle, return_inverse=True)
    inv = inv.ravel()
    w = (np.maximum(pa, 1e-9) ** expo)[lp]
    acc = np.zeros((inv.max() + 1, 3))
    np.add.at(acc, inv, pn[lp] * w[:, None])
    ln = acc[inv]
    ln /= np.maximum(np.linalg.norm(ln, axis=1, keepdims=True), 1e-12)
    me.normals_split_custom_set([tuple(v) for v in ln])


def nouvelle_scene(nom):
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.name = nom
    if sc.world is None:
        sc.world = bpy.data.worlds.new(PRE + "Monde")
    coll = bpy.data.collections.new(nom)
    sc.collection.children.link(coll)
    return sc, coll


def poser_pieces(coll, ordre=None):
    """ACC -> objets (un par pièce) ; -> {nom: objet}"""
    objs = {}
    noms = sorted(ACC, key=lambda p: (ordre.index(p) if ordre and p in ordre else 99, p.startswith("Anim_"),
                                      p.startswith("Neon_"), p))
    for piece in noms:
        bm = ACC[piece]
        me = bpy.data.meshes.new(piece)
        bm.to_mesh(me)
        bm.free()
        for z in ZONES:
            me.materials.append(materiau(z))
        normales_ponderees(me)
        o = bpy.data.objects.new(piece, me)
        coll.objects.link(o)
        objs[piece] = o
    ACC.clear()
    return objs


def poser_marqueur(coll, nom, pos, taille=0.1):
    t = taille / 2
    bm = bm_boite(-t, t, -t, t, -t, t)
    bmesh.ops.translate(bm, vec=Vector(pos), verts=bm.verts)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    coll.objects.link(o)
    o.hide_render = True
    return o


def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ===================================================================================================  UV + cuisson
def gpu(sc):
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

def uv_atlas(tex, poids, angle=60, marge=0.0035):
    """un atlas pour les pièces texturées ; poids(objet, zone, face) -> facteur de taille des îlots"""
    _mode_edition(tex, lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.002,
                                                        area_weight=0.0, correct_aspect=True, scale_to_bounds=False))
    for o in tex:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        for ilot in _ilots(bm, uvl):
            k = max(poids(o.name, ZONES[f.material_index], f) for f in ilot)
            if abs(k - 1.0) > 1e-6:
                uvs = [l[uvl] for f in ilot for l in f.loops]
                c = sum((u.uv for u in uvs), Vector((0, 0))) / len(uvs)
                for u in uvs:
                    u.uv = c + (u.uv - c) * k
        bm.to_mesh(o.data)
        bm.free()
    _mode_edition(tex, lambda: bpy.ops.uv.pack_islands(rotate=True, rotate_method="ANY", scale=True,
                                                       margin_method="FRACTION", margin=marge, shape_method="CONCAVE"))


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


def _passe(m, zid, quoi, img):
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.nodes.active = t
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
    elif quoi in ("nor", "nls"):
        g = nt.nodes.new("ShaderNodeNewGeometry")
        vm = nt.nodes.new("ShaderNodeVectorMath")
        vm.operation = "MULTIPLY_ADD"
        vm.inputs[1].default_value = (0.5, 0.5, 0.5)
        vm.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(g.outputs["True Normal" if quoi == "nor" else "Normal"], vm.inputs[0])
        nt.links.new(vm.outputs[0], em.inputs["Color"])
    elif quoi == "bord":
        g = nt.nodes.new("ShaderNodeNewGeometry")
        bv = nt.nodes.new("ShaderNodeBevel")
        bv.samples = 8
        bv.inputs["Radius"].default_value = 0.03
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        nt.links.new(bv.outputs["Normal"], d.inputs[0])
        nt.links.new(g.outputs["True Normal"], d.inputs[1])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "SUBTRACT"
        mm.inputs[0].default_value = 1.0
        nt.links.new(d.outputs["Value"], mm.inputs[1])
        nt.links.new(mm.outputs[0], em.inputs["Color"])


def cuire_donnees(sc, tex, ecarter=(), dist_ao=0.7, dist_creux=0.07, ech_ao=128):
    """cartes de données (float) : zone, position, normale vraie, normale lissée, arêtes, AO large, AO des creux.
    Pendant l'AO large, les groupes « ecarter » sont éloignés (rien de noir n'apparaît quand ils bougent)."""
    gpu(sc)
    sc.render.bake.margin = 0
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
    for quoi, typ, ech in (("id", "EMIT", 1), ("pos", "EMIT", 1), ("nor", "EMIT", 1), ("nls", "EMIT", 1),
                           ("bord", "EMIT", 24), ("ao", "AO", ech_ao), ("aoc", "AO", 64)):
        t0 = time.time()
        img = bpy.data.images.new("D_" + quoi, RES, RES, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in mats:
            _passe(m, ZONES.index(m.name[len(PRE) + 2:]) + 1, quoi, img)
        sc.cycles.samples = ech
        sc.world.light_settings.distance = dist_creux if quoi == "aoc" else dist_ao
        if quoi == "ao":
            for k, g in enumerate(ecarter):
                for o in g:
                    o.matrix_world = Matrix.Translation((0, 0, 40 + 40 * k)) @ o.matrix_world
        bpy.ops.object.bake(type=typ, margin=0, use_clear=True)
        if quoi == "ao":
            for g in ecarter:
                for o in g:
                    o.matrix_world = Matrix.Identity(4)
        a = np.empty(RES * RES * 4, np.float32)
        img.pixels.foreach_get(a)
        res[quoi] = a.reshape(RES, RES, 4)
        bpy.data.images.remove(img)
        print("   cuisson %-5s %.1f s" % (quoi, time.time() - t0))
    return res


# ===================================================================================================  PEINTURE (numpy)
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    a = np.asarray(a, np.float32)
    b = np.asarray(b, np.float32)
    if t.ndim == 1:
        t = t[:, None]
    return a * (1 - t) + b * t


def _dir(az, el):
    a, e = math.radians(az), math.radians(el)
    return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)], np.float32)




def lisse_bande(d, demi, flou):
    """1 dans la bande |d| < demi, bord adouci sur « flou »"""
    return 1 - sstep(demi - flou / 2, demi + flou / 2, np.abs(d))


def _h(i, j, k, g):
    n = (i * 374761393 + j * 668265263 + k * 1274126177 + g * 974711) & 0x7FFFFFFF
    n = ((n ^ (n >> 13)) * 1103515245 + 12345) & 0x7FFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF).astype(np.float32) / 65535.0


def bruit(P, echelle, graine=0):
    """bruit de valeur doux 3D (0 à 1) ; echelle = (x, y, z) taille d'une maille en studs, ou un nombre"""
    e = np.array(echelle if hasattr(echelle, "__len__") else (echelle,) * 3, np.float64)
    q = P.astype(np.float64) / e[None, :] + 1000.0
    i = np.floor(q).astype(np.int64)
    f = (q - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    r = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = ((f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2]))
                r = r + w * _h(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, graine)
    return r.astype(np.float32)


def rampe(t, points):
    """t (n,) -> couleur (n, 3) ; points = [(position, (r, g, b))]"""
    xs = np.array([p[0] for p in points], np.float32)
    cs = np.array([p[1] for p in points], np.float32) / 255.0
    return np.stack([np.interp(t, xs, cs[:, k]) for k in range(3)], axis=-1).astype(np.float32)


class Toile:
    """les pixels d'une zone : position, normale vraie, normale lissée, arêtes, AO, creux -> couleur, rugosité, métal,
    hauteur (la hauteur donne la carte de normales)"""

    def __init__(self, P, N, NL, B, AO, AOC):
        self.P, self.N, self.NL, self.B, self.AO, self.AOC = P, N, NL, B, AO, AOC
        n = len(P)
        self.C = np.zeros((n, 3), np.float32)
        self.R = np.full(n, 0.35, np.float32)
        self.M = np.zeros(n, np.float32)
        self.H = np.zeros(n, np.float32)

    def poser(self, couleur, masque):
        """mélange une couleur (r, g, b) 0-255 ou un tableau (n, 3) 0-1 selon le masque"""
        c = c01(couleur)[None, :] if isinstance(couleur, tuple) else couleur
        self.C[:] = mix(self.C, c, np.clip(masque, 0, 1))


def lobe(nl, az, el, dur):
    """tache de lumière douce autour d'une direction (dur grand = petite tache)"""
    return np.exp(dur * (nl @ _dir(az, el) - 1.0))


def reflets(nl):
    """environnement de studio PEINT (0 = sombre, 1 = blanc) lu selon la normale lissée : ciel clair en haut, boîte à
    lumière à gauche, petit contour à droite, horizon sombre, retour de sol"""
    z = nl[:, 2]
    e = 0.40 + 0.20 * sstep(0.0, 0.9, z) - 0.14 * sstep(0.05, 0.8, -z)
    e = e + 0.60 * lobe(nl, -52, 14, 16.0) + 0.42 * lobe(nl, 48, 12, 26.0) + 0.24 * lobe(nl, 150, 20, 8.0)
    e = e + 0.30 * lobe(nl, -122, 12, 14.0)
    e = e - 0.26 * lobe(nl, 8, -6, 12.0) - 0.22 * lobe(nl, 88, -5, 12.0) - 0.26 * lobe(nl, -88, -6, 16.0)
    return e


def usure_claire(Tl):
    """arêtes saillantes qui prennent la lumière (0 à 1)"""
    convexe = sstep(0.80, 0.95, Tl.AOC)
    return np.clip(Tl.B * 2.6, 0, 1) * convexe * np.clip(Tl.AO * 1.3, 0, 1) ** 2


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

def peindre(D, specs, tex_s):
    """cartes cuites -> couleur, rugosité, métal, normale à RES ; specs = {zone: fonction(Toile)}"""
    Z = np.rint(D["id"][..., 0] * 255).astype(np.int32)
    P = (D["pos"][..., :3] - 0.5) * ECH

    def unit(a):
        a = a * 2 - 1
        return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-6)
    N, NL = unit(D["nor"][..., :3]), unit(D["nls"][..., :3])
    valide = Z > 0
    B = flou_continu(D["bord"][..., 0], P, valide, tex_s, 3)
    AO = flou_continu(np.clip(D["ao"][..., 0], 0, 1), P, valide, tex_s, 5)
    AOC = flou_continu(np.clip(D["aoc"][..., 0], 0, 1), P, valide, tex_s, 3)
    C = np.zeros((RES, RES, 3), np.float32)
    R = np.full((RES, RES), 0.5, np.float32)
    M = np.zeros((RES, RES), np.float32)
    H = np.zeros((RES, RES), np.float32)
    for zid in np.unique(Z[valide]):
        msk = Z == zid
        Tl = Toile(P[msk], N[msk], NL[msk], B[msk], AO[msk], AOC[msk])
        specs[ZONES[int(zid) - 1]](Tl)
        C[msk], R[msk], M[msk], H[msk] = Tl.C, Tl.R, Tl.M, Tl.H
    Nrm = normale_depuis_hauteur(H, P, valide, tex_s)
    return np.clip(C, 0, 1), np.clip(R, 0.04, 1), np.clip(M, 0, 1), Nrm, valide


def reduire(img, valide, n=24):
    """RES -> RES_FINALE (moyenne des pixels valides seulement) puis marge de n pixels autour des îlots"""
    f = RES // RES_FINALE
    a = img if img.ndim == 3 else img[..., None]
    h = RES_FINALE
    v = valide.astype(np.float32)[..., None]
    s = (a * v).reshape(h, f, h, f, -1).sum(axis=(1, 3))
    w = v.reshape(h, f, h, f, 1).sum(axis=(1, 3))
    ok = w[..., 0] > 0
    out = np.where(w > 0, s / np.maximum(w, 1), 0).astype(np.float32)
    out = dilater(out, ok, n)
    return out if img.ndim == 3 else out[..., 0]


def ecrire_textures(dossier, ident, C, R, M, Nrm, valide):
    C, R, M, Nrm = [reduire(x, valide) for x in (C, R, M, Nrm)]
    n = Nrm * 2 - 1
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    vide = np.abs(Nrm).sum(-1) < 1e-6
    n[vide] = (0, 0, 1)
    sauver_png(os.path.join(dossier, ident + "_Couleur.png"), C, True)
    sauver_png(os.path.join(dossier, ident + "_Rugosite.png"), np.repeat(R[..., None], 3, -1), False)
    sauver_png(os.path.join(dossier, ident + "_Metal.png"), np.repeat(M[..., None], 3, -1), False)
    sauver_png(os.path.join(dossier, ident + "_Normale.png"), n * 0.5 + 0.5, False)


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


def lire_png(chemin):
    """-> tableau (h, w, 4) float 0-1, ligne 0 = bas de l'image (convention Blender)"""
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)


def mat_cuit(dossier, ident):
    m = bpy.data.materials.new(PRE + "Cuit")
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(suffixe, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(dossier, "%s_%s.png" % (ident, suffixe)), check_existing=False)
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t
    nt.links.new(tex("Couleur", False).outputs[0], b.inputs["Base Color"])
    nt.links.new(tex("Metal", True).outputs[0], b.inputs["Metallic"])
    nt.links.new(tex("Rugosite", True).outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normale", True).outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def mat_neon(nom, couleur, force):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(couleur)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    b.inputs["Roughness"].default_value = 0.3
    return m


def un_seul_materiau(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))


# ------------------------------------------------------------------------------------------- charnière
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


# ===================================================================================================  RENDUS
def boite(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))), pts)


def direction(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def camera(sc, coll, dirv, lens, remplir, res, objs, cible=None, decal=(0.0, 0.0)):
    from bpy_extras.object_utils import world_to_camera_view
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    cd = bpy.data.cameras.new("Studio_Cam")
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cam = bpy.data.objects.new("Studio_Cam", cd)
    coll.objects.link(cam)
    sc.camera = cam
    mn, mx, pts = boite(objs)
    c = Vector(cible) if cible is not None else (mn + mx) / 2
    d = Vector(dirv).normalized()
    dist = (mx - mn).length * lens / 30.0
    cd.clip_start, cd.clip_end = 0.05, 600
    for _ in range(10):
        cam.location = c + d * dist
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        pr = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(p.x for p in pr), max(p.x for p in pr)
        y0, y1 = min(p.y for p in pr), max(p.y for p in pr)
        cx, cy = (x0 + x1) / 2 - 0.5 - decal[0], (y0 + y1) / 2 - 0.5 - decal[1]
        asp = res[1] / res[0]
        cd.shift_x += cx * (1.0 if res[0] >= res[1] else res[0] / res[1])
        cd.shift_y += cy * (asp if res[0] >= res[1] else 1.0)
        k = max((x1 - x0) / remplir[0], (y1 - y0) / remplir[1])
        dist *= 0.35 + 0.65 * k
    return cam


def lampe(coll, nom, pos, vise, energie, taille, couleur=(1, 1, 1), typ="AREA"):
    d = bpy.data.lights.new(nom, typ)
    d.energy = energie
    d.color = couleur
    if typ == "AREA":
        d.size = taille
        d.shape = "DISK"
    elif typ == "SUN":
        d.angle = math.radians(taille)
    else:
        d.shadow_soft_size = taille
    o = bpy.data.objects.new(nom, d)
    coll.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def monde(sc, haut, bas=None, force=1.0):
    w = sc.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    if bas is None:
        bg.inputs["Color"].default_value = lin(haut)
    else:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.8
        ramp.color_ramp.elements[0].color = lin(bas)
        ramp.color_ramp.elements[1].color = lin(haut)
        nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = force


def cyclo(coll, sol, mur, rugo=0.55, hauteur_degrade=(0.0, 7.0), damier=None, avec_mur=True):
    """fond studio : sol + mur courbe derrière (pas d'horizon visible) ; couleur sol -> mur selon la hauteur.
    damier = (clair, fonce, pas) : sol quadrillé (rendu « lobby »)."""
    bm = bmesh.new()
    if avec_mur:
        prof = [(-60.0, 0.0)]
        R, y0 = 9.0, 7.0
        for k in range(0, 13):
            a = math.radians(-90 + 90 * k / 12)
            prof.append((y0 + R * math.cos(a), R + R * math.sin(a)))
        prof.append((y0 + R, 60.0))
    else:
        prof = [(-300.0, 0.0), (300.0, 0.0)]
    rangs = []
    for x in ((-80.0, 80.0) if avec_mur else (-300.0, 300.0)):
        rangs.append([bm.verts.new((x, y, z)) for (y, z) in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rangs[0][i], rangs[1][i], rangs[1][i + 1], rangs[0][i + 1]))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new("Studio_Cyclo")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("Studio_Cyclo")
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rugo
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = hauteur_degrade
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = lin(sol)
    ramp.color_ramp.elements[1].color = lin(mur)
    nt.links.new(mr.outputs[0], ramp.inputs["Fac"])
    if damier:
        ck = nt.nodes.new("ShaderNodeTexChecker")
        ck.inputs["Color1"].default_value = lin(damier[0])
        ck.inputs["Color2"].default_value = lin(damier[1])
        ck.inputs["Scale"].default_value = 1.0
        mp = nt.nodes.new("ShaderNodeVectorMath")
        mp.operation = "SCALE"
        mp.inputs["Scale"].default_value = 1.0 / damier[2]
        nt.links.new(geo.outputs["Position"], mp.inputs[0])
        nt.links.new(mp.outputs[0], ck.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(mr.outputs[0], mx.inputs["Factor"])
        nt.links.new(ck.outputs["Color"], mx.inputs[6])
        mx.inputs[7].default_value = lin(mur)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    me.materials.append(m)
    o = bpy.data.objects.new("Studio_Cyclo", me)
    coll.objects.link(o)
    return o


def nettoyer_studio(coll):
    for o in list(coll.objects):
        if o.name.startswith(("Studio_", "Lueur")):
            bpy.data.objects.remove(o, do_unlink=True)


def regler_rendu(sc, ech, transparent=False):
    dev = gpu(sc)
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
    sc.view_settings.exposure = 0.0
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"


def rendre(sc, chemin):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    sc.render.filepath = chemin
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("   rendu %.1f s -> %s" % (time.time() - t0, chemin))


FOND_CLAIR = dict(bas=(222, 234, 255), haut=(108, 172, 255), halo=(255, 255, 255), halo_force=0.5)
FOND_SOMBRE = dict(bas=(20, 24, 40), haut=(7, 9, 16), halo=(36, 62, 130), halo_force=0.55)


def sol_ombre(coll):
    """sol invisible qui ne garde que l'ombre (attrape-ombre) : le fond est composé ensuite en numpy"""
    bm = bm_boite(-80, 80, -80, 80, -0.01, 0.0)
    me = bpy.data.meshes.new("Studio_Sol")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Studio_Sol", me)
    coll.objects.link(o)
    o.is_shadow_catcher = True
    return o


def composer(brut, cible, bas, haut, halo, halo_force=0.5, centre=(0.5, 0.52), rayon=0.42, masque=None,
             ombre=0.5, teinte=(0.45, 0.55, 0.85)):
    """rendu transparent (caisse + ombre) posé sur un fond dégradé + halo doux derrière la caisse ;
    masque = alpha de la caisse seule : l'ombre est séparée, adoucie et teintée"""
    A = lire_png(brut)
    h, w = A.shape[:2]
    yy = (np.arange(h, dtype=np.float32) + 0.5)[:, None] / h            # 0 = bas de l'image
    xx = (np.arange(w, dtype=np.float32) + 0.5)[None, :] / w
    t = sstep(0.0, 1.0, yy * 1.15 - 0.1)
    bg = c01(bas)[None, None, :] * (1 - t[..., None]) + c01(haut)[None, None, :] * t[..., None]
    bg = np.broadcast_to(bg, (h, w, 3)).copy()
    d = np.hypot((xx - centre[0]) * (w / h), yy - centre[1]) / rayon
    g = np.clip(1 - d, 0, 1) ** 1.6 * halo_force
    bg = bg * (1 - g[..., None]) + c01(halo)[None, None, :] * g[..., None]
    a = A[..., 3:4]
    if masque is None:
        out = A[..., :3] * a + bg * (1 - a)
    else:
        ac = np.clip(lire_png(masque)[..., 3:4], 0, 1)
        sh = np.clip((a - ac) / np.maximum(1 - ac, 1e-4), 0, 1) * ombre
        bg = bg * (1 - sh * (1 - np.array(teinte, np.float32)[None, None, :]))
        prem = A[..., :3] * a                                 # ce que la caisse apporte (prémultiplié)
        out = prem * (ac / np.maximum(a, 1e-4)) + bg * (1 - ac)
        os.remove(masque)
    sauver_png(cible, out, True)
    os.remove(brut)


def rendu_compose(sc, coll, chemin, fond, ombre=0.5):
    brut = chemin[:-4] + "_brut.png"
    rendre(sc, brut)
    # masque : la caisse seule (sans sol attrape-ombre), peu d'échantillons
    sol = coll.objects.get("Studio_Sol")
    ech, dn = sc.cycles.samples, sc.cycles.use_denoising
    sol.hide_render = True
    sc.cycles.samples, sc.cycles.use_denoising = 16, False
    msk = chemin[:-4] + "_masque.png"
    rendre(sc, msk)
    sol.hide_render = False
    sc.cycles.samples, sc.cycles.use_denoising = ech, dn
    composer(brut, chemin, fond["bas"], fond["haut"], fond["halo"], fond["halo_force"], masque=msk, ombre=ombre)


def distance_px(masque, rmax):
    """distance (px) au pixel True le plus proche (exacte jusqu'à rmax) - repris de icones.py"""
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


def icone(source, cible, contour=12.0):
    """rendu 1024 transparent -> contour ENCRE de 12 px (à 512) -> réduction 2x -> 512 x 512"""
    A = lire_png(source)
    rgb, a = A[..., :3], A[..., 3]
    Rr = contour * 2
    oa = np.clip(Rr + 0.5 - distance_px(a > 0.5, Rr + 1), 0, 1)
    enc = c01(ENCRE)[None, None, :]
    fa = a + oa * (1 - a)
    frgb = (rgb * a[..., None] + enc * (oa * (1 - a))[..., None]) / np.maximum(fa, 1e-6)[..., None]
    pm = (frgb * fa[..., None]).reshape(512, 2, 512, 2, 3).mean(axis=(1, 3))
    aa = fa.reshape(512, 2, 512, 2).mean(axis=(1, 3))
    out = pm / np.maximum(aa, 1e-6)[..., None]
    out[aa < 1e-4] = 0
    sauver_png(cible, out, True, aa)


# ------------------------------------------------------------------------------------------- export + fiche
def exporter_fbx(sc, objs, chemin):
    vl = bpy.context.view_layer
    for o in sc.objects:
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


def verifier_fbx(chemin, objs):
    """réimporte le FBX et compare tailles + triangles"""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=chemin)
    neufs = [o for o in bpy.data.objects if o not in avant]
    r = {}
    for o in neufs:
        if o.type != "MESH":
            continue
        mn, mx, _ = boite([o])
        r[o.name] = (round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3),
                     sum(len(p.vertices) - 2 for p in o.data.polygons))
    for o in neufs:
        bpy.data.objects.remove(o, do_unlink=True)
    return r


def vers_roblox(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


