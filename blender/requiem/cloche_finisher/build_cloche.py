# -*- coding: utf-8 -*-
"""
SIX SHOTS — Cloche Sépulcrale du Finisher Spécial 5+ « REQUIEM » (« CATHÉDRALE DU REQUIEM »).
Génère `Requiem_ClocheFinisher.fbx` + rendus de contrôle.
Pièces :
  - `Cloche_Corps`    : cloche gothique nervurée en fer sombre sépulcral + arches ogivales
  - `Cloche_Couronne` : couronne de suspension gothique à pointes + joug en argent vieilli
  - `Cloche_Runes`    : ceinture de runes et 4 croix-sigils améthyste (Neon en jeu)
  - `Cloche_Battant`  : lourd battant facetté (pivote autour de `Marqueur_AxeBattant`)
  - `Marqueur_Pivot` (haut, origine), `Marqueur_AxeBattant`, `Marqueur_Bouche` (centre du bord inférieur)
Hauteur totale normalisée = 1.0 m (redimensionnée dynamiquement dans `FinisherRequiem.lua`).
"""
import os
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

D = r"C:\Users\User\Documents\SixShots\blender\requiem\cloche_finisher"
REN = os.path.join(D, "rendus")
os.makedirs(REN, exist_ok=True)

sc = bpy.context.scene
for o in list(sc.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sc.unit_settings.scale_length = 1.0


def srgb(c):
    out = []
    for v in c:
        v = v / 255.0
        out.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def mat_simple(nom, col, metal=0.75, rugo=0.4, emit=0.0):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = srgb(col)
    b.inputs["Base Color"].default_value = c
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rugo
    if emit > 0:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emit
    return m


M_FER = mat_simple("Cloche_Fer", (44, 42, 54), 0.65, 0.42)
M_ARG = mat_simple("Cloche_Arg", (162, 166, 184), 0.86, 0.34)
M_RUNE = mat_simple("Cloche_Rune", (122, 36, 255), 0.0, 0.25, emit=2.6)
M_MARQ = mat_simple("Cloche_Marq", (80, 220, 255), 0.0, 0.5)


def creer(nom, bm, mat, lisse=True):
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    sc.collection.objects.link(o)
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = lisse
    return o


def marqueur(nom, pos):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.025, matrix=Matrix.Translation(Vector(pos)))
    o = creer("Marqueur_" + nom, bm, M_MARQ)
    o.hide_render = True
    return o


# 1. Cloche_Corps : profil de cloche cathédrale évasée (Z = 0.0 en haut du pivot -> Z = -0.92 à la bouche)
bm_c = bmesh.new()
# Profil (z, r_ext, r_int)
prof = [
    (-0.18, 0.145, 0.090),
    (-0.22, 0.195, 0.145),
    (-0.34, 0.215, 0.172),
    (-0.52, 0.245, 0.205),
    (-0.68, 0.305, 0.260),
    (-0.80, 0.388, 0.335),
    (-0.88, 0.432, 0.375),
    (-0.92, 0.440, 0.398),
]
seg = 24
ext_rings, int_rings = [], []
for z, re, ri in prof:
    re_r, ri_r = [], []
    for k in range(seg):
        a = 2.0 * math.pi * k / seg
        # 8 nervures gothiques saillantes sur la paroi extérieure
        nerv = 0.018 if (k % 3 == 0 and -0.86 <= z <= -0.24) else 0.0
        # feston gothique au bord inférieur
        dz = -0.028 if (z < -0.90 and k % 3 == 0) else 0.0
        re_r.append(bm_c.verts.new((math.cos(a) * (re + nerv), math.sin(a) * (re + nerv), z + dz)))
        ri_r.append(bm_c.verts.new((math.cos(a) * ri, math.sin(a) * ri, z + dz * 0.5)))
    ext_rings.append(re_r)
    int_rings.append(ri_r)

for i in range(len(prof) - 1):
    for k in range(seg):
        j = (k + 1) % seg
        bm_c.faces.new((ext_rings[i][k], ext_rings[i][j], ext_rings[i + 1][j], ext_rings[i + 1][k]))
        bm_c.faces.new((int_rings[i + 1][k], int_rings[i + 1][j], int_rings[i][j], int_rings[i][k]))
# Fond supérieur et lèvre inférieure
bm_c.faces.new(list(reversed(ext_rings[0])))
bm_c.faces.new(int_rings[0])
for k in range(seg):
    j = (k + 1) % seg
    bm_c.faces.new((ext_rings[-1][k], ext_rings[-1][j], int_rings[-1][j], int_rings[-1][k]))
o_corps = creer("Cloche_Corps", bm_c, M_FER)

# 2. Cloche_Couronne : couronne de suspension gothique (Z = 0.0 .. -0.22) + cerclages argent
bm_k = bmesh.new()
# Anneau supérieur & 4 arches ogivales
bmesh.ops.create_cone(bm_k, cap_ends=True, segments=16, radius1=0.14, radius2=0.11, depth=0.07,
                      matrix=Matrix.Translation((0, 0, -0.17)))
for k in range(4):
    a = k * math.pi / 2.0 + math.pi / 4.0
    ux, uy = math.cos(a), math.sin(a)
    pts = [
        Vector((ux * 0.145, uy * 0.145, -0.20)),
        Vector((ux * 0.165, uy * 0.165, -0.12)),
        Vector((ux * 0.142, uy * 0.142, -0.055)),
        Vector((ux * 0.082, uy * 0.082, -0.010)),
        Vector((0.0, 0.0, 0.025)),
    ]
    for p0, p1 in zip(pts, pts[1:]):
        d = p1 - p0
        mid = (p0 + p1) * 0.5
        q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.create_cone(bm_k, cap_ends=True, segments=8, radius1=0.020, radius2=0.017, depth=d.length + 0.012,
                              matrix=Matrix.Translation(mid) @ q)
# 8 pointes-épines gothiques dressées sur l'épaule de la cloche
for k in range(8):
    a = 2.0 * math.pi * k / 8.0
    ux, uy = math.cos(a), math.sin(a)
    M = Matrix.Translation((ux * 0.195, uy * 0.195, -0.145)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(16), 4, "Y")
    bmesh.ops.create_cone(bm_k, cap_ends=True, segments=4, radius1=0.026, radius2=0.002, depth=0.14, matrix=M)
# 2 cerclages d'argent autour du corps
for z_b, r_b in ((-0.34, 0.228), (-0.78, 0.396)):
    v0, v1, v2, v3 = [], [], [], []
    for k in range(seg):
        a = 2.0 * math.pi * k / seg
        c, s = math.cos(a), math.sin(a)
        v0.append(bm_k.verts.new((c * (r_b - 0.01), s * (r_b - 0.01), z_b + 0.016)))
        v1.append(bm_k.verts.new((c * (r_b + 0.016), s * (r_b + 0.016), z_b + 0.016)))
        v2.append(bm_k.verts.new((c * (r_b + 0.016), s * (r_b + 0.016), z_b - 0.016)))
        v3.append(bm_k.verts.new((c * (r_b - 0.01), s * (r_b - 0.01), z_b - 0.016)))
    for k in range(seg):
        j = (k + 1) % seg
        for q in ((v0[k], v0[j], v1[j], v1[k]), (v1[k], v1[j], v2[j], v2[k]),
                  (v2[k], v2[j], v3[j], v3[k]), (v3[k], v3[j], v0[j], v0[k])):
            bm_k.faces.new(q)
o_cour = creer("Cloche_Couronne", bm_k, M_ARG, lisse=False)

# 3. Cloche_Runes : 4 grands sigils étoiles gothiques facettées (identiques à Ame_Sceau !) + ceinture de losanges fins
bm_r = bmesh.new()


def ajouter_etoile(bm, centre, angle_z, incl_y, h=0.14, w=0.085, ep=0.018):
    M = Matrix.Translation(Vector(centre)) @ Matrix.Rotation(angle_z, 4, "Z") @ Matrix.Rotation(math.radians(incl_y), 4, "Y")
    # Étoile gothique 4 pointes acérées (8 sommets en Y-Z, extrudée finement en X)
    pts = [
        (0.0, h), (w * 0.28, h * 0.24), (w, 0.0), (w * 0.28, -h * 0.24),
        (0.0, -h), (-w * 0.28, -h * 0.24), (-w, 0.0), (-w * 0.28, h * 0.24),
    ]
    v0 = [bm.verts.new(M @ Vector((-ep, y, z))) for y, z in pts]
    v1 = [bm.verts.new(M @ Vector((ep, y, z))) for y, z in pts]
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))


for k in range(4):
    a = k * math.pi / 2.0
    ajouter_etoile(bm_r, (math.cos(a) * 0.268, math.sin(a) * 0.268, -0.56), a, -17.0, h=0.135, w=0.075, ep=0.016)
# Ceinture de 16 losanges gothiques effilés au-dessus du bord
for k in range(16):
    a = 2.0 * math.pi * k / 16.0
    ajouter_etoile(bm_r, (math.cos(a) * 0.354, math.sin(a) * 0.354, -0.73), a, -24.0, h=0.028, w=0.024, ep=0.014)
o_runes = creer("Cloche_Runes", bm_r, M_RUNE, lisse=False)

# 4. Cloche_Battant : tige + lourd cristal/masse de battant (pivote autour de Marqueur_AxeBattant à Z = -0.26)
bm_b = bmesh.new()
bmesh.ops.create_cone(bm_b, cap_ends=True, segments=8, radius1=0.022, radius2=0.018, depth=0.60,
                      matrix=Matrix.Translation((0, 0, -0.56)))
bmesh.ops.create_icosphere(bm_b, subdivisions=1, radius=0.088, matrix=Matrix.Translation((0, 0, -0.89)) @ Matrix.Diagonal((1.0, 1.0, 1.35, 1.0)))
o_bat = creer("Cloche_Battant", bm_b, M_RUNE)

# Repères
marqueur("Pivot", (0.0, 0.0, 0.0))
marqueur("AxeBattant", (0.0, 0.0, -0.26))
marqueur("Bouche", (0.0, 0.0, -0.92))

# Comptage triangles + export FBX
tot = sum(len(o.data.polygons) for o in sc.objects if not o.name.startswith("Marqueur_"))
print("CLOCHE REQUIEM : %d triangles" % tot)

for o in sc.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = o_corps
fbx_path = os.path.join(D, "Requiem_ClocheFinisher.fbx")
bpy.ops.export_scene.fbx(
    filepath=fbx_path, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False,
    mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
    apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP",
)
print("EXPORT CLOCHE FBX :", fbx_path, os.path.getsize(fbx_path), "octets")

# Rendu studio rapide de contrôle visuel
try:
    P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
    B = {"__name__": "commun_basique"}
    exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), B)
    G = {"__name__": "studio"}
    exec(compile(open(B["STUDIO"], encoding="utf-8").read(), B["STUDIO"], "exec"), G)
    cibles = [o.name for o in sc.objects if o.type == "MESH" and not o.name.startswith("Marqueur_")]
    G["studio"](cibles=cibles, ambiance="studio")
    G["rendre"](REN, plans=["hero"], echantillons=24, prefixe="cloche")
    G["demonter"]()
    print("RENDU CLOCHE :", os.path.join(REN, "cloche_hero.png"))
except Exception as ex:
    print("Rendu cloche ignoré :", ex)
