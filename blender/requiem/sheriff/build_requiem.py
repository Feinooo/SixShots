# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff LÉGENDAIRE « REQUIEM » (V2 Sculptée)
Reliquaire gothique maudit — direction artistique inspirée de l'atmosphère sombre, aristocratique
et surnaturelle de Reaver, design 100 % original conçu pour SixShot Revolvers.

Contrats respectés :
  - Repères, échelle et mécanique de `docs/skins_basiques/CONTRAT_MODELE.md`
  - Pipeline 2048x2048 5 cartes PBR + Émissif (`Couleur`, `Metal`, `Rugosite`, `Normale`, `Emissif`)
  - Zéro sous-chaîne interdite dans les noms de pièces
  - Garde vérifiée avec `Bras.fbx`, 0 collision BVH sur toutes les poses mécaniques + surnaturelles, visée ADS dégagée.

Lancement headless :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
  Variables d'environnement optionnelles :
    RQ_ETAPES=geo     : géométrie + vérifications BVH / bras / ADS seulement
    RQ_ETAPES=apercu  : + rendus rapides sans bake (RQ_ECH=28)
    RQ_ETAPES=tout    : bake 2048 + rendus complets + export FBX + fiche.json (défaut)
"""
import os
import io
import re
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

ID = "Requiem"
D = r"C:\Users\User\Documents\SixShots\blender\requiem\sheriff"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("RQ_ETAPES", "tout")
APERCU_DIR = os.environ.get("RQ_APERCU_DIR", "") or os.path.join(D, "apercu")
NOM_SCENE = "Requiem_Sheriff"
BUDGET = (11000, 19500)
T0 = time.time()


def preparer():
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

# =================================================================== PALETTE & CONSTANTES (mètres)
# Fer forgé obsidienne profond (jamais gris lavande, jamais noir pur bouché dans Roblox : base 42..58, metal 0.62)
FER_SOMBRE = (44, 42, 54)        # fer forgé sépulcral sombre (obsidienne-anthracite subtilement violacée)
FER_CLAIR = (58, 56, 70)         # grain brossé subtil
FER_ARETE = (108, 110, 130)      # fine usure d'arête (uniquement sur les angles vifs, Pointiness > 0.52)
FER_CREUX = (32, 30, 42)         # panneaux en bas-relief sombres pour fort contraste avec le filigrane d'argent

# Filigrane gothique en argent vieilli / étain funéraire (contraste aristocratique net sur le fer sombre)
ARGENT_VIEIL = (162, 166, 184)
ARGENT_OMBRE = (82, 84, 98)

# Cuir funéraire sombre gainé + bandes nervurées
CUIR_OMBRE = (38, 34, 46)
CUIR_NERF = (58, 52, 70)

# Cartouches maudites
DOUILLE_ARG = (118, 116, 134)
POINTE_AMETH = (98, 28, 188)
AMORCE_OR = (192, 168, 114)

# Énergie spectrale : améthyste royale profonde (évite toute dérive rose bonbon / magenta !)
AME_VIOLET = (104, 24, 245)      # repos : violet royal profond et mystérieux
AME_CLAIRE = (158, 72, 255)      # éveillé / tir / inspection : améthyste brillante mais jamais rose
TEINTE_EMISSIF = (122, 36, 255)  # Roblox EmissiveTint pour les fines gravures
FORCE_EMISSIF = 1.25

# Repères du contrat SixShots (alignés au millimètre sur la prise en main et la visée ADS)
ZB = 0.060                       # axe du canon = chambre haute
OFF_CH = 0.0138                  # rayon du cercle des 6 chambres
ZC = ZB - OFF_CH                 # 0.0462 : axe du barillet (tolérance 3 mm autour de 0.0465)
CY0, CY1 = -0.0422, 0.0052       # avant / arrière du barillet (longueur 47.4 mm)
YC = (CY0 + CY1) * 0.5           # -0.0185
R_BAR = 0.0214                   # rayon extérieur du barillet
R_CH = 0.0044                    # rayon d'une chambre (parois solides entre chambres et cannelures)
Z_PONT = 0.0848                  # dessus du pont de carcasse
VISEE_Z = 0.0942                 # Marqueur_Visee
Z_CRAN = 0.0908                  # fond du cran de mire arrière
X_CRAN = 0.0038                  # demi-largeur du cran de mire
GUIDON_Z = 0.0938                # sommet du guidon (strictement sous la ligne de mire)
Y_AR_CANON = -0.0505             # départ du canon devant la carcasse
Y_BOUT = -0.235                  # bouche du canon

PRISE = Vector((0.0, 0.028, -0.014))
HAUT = Vector((0.0, 0.028, 0.106))
BOUT = Vector((0.0, Y_BOUT, ZB))
CENTRE = Vector((0.0, YC, ZC))
VISEE = Vector((0.0, 0.0285, VISEE_Z))
AXE_CHIEN = Vector((0.0, 0.0225, 0.0415))
AXE_DETENTE = Vector((0.0, -0.0075, 0.0110))
AXE_GRUE = Vector((0.0092, -0.0468, 0.0165))
CAM_ADS = Vector((0.0, 0.3367, VISEE_Z))

# Repères articulés exclusifs REQUIEM (exportés auto par ArenaServer en AxeLinceul_G, AxeLinceul_D, AxeCouronne, AxeSceau)
AXE_LINCEUL_G = Vector((0.0138, -0.108, 0.0620))
AXE_LINCEUL_D = Vector((-0.0138, -0.108, 0.0620))
AXE_COURONNE = Vector((0.0, -0.225, ZB))
AXE_SCEAU = Vector((-0.0146, 0.0195, 0.0520))

# Pièces lumineuses dynamiques (non cuites dans l'atlas, matériau Neon en jeu, animées par AnimsRequiem)
PIECES_AME = {"Ame_Conduit", "Ame_Sceau", "Ame_Pommeau", "Barillet_Ame", "Ame_Linceul_G", "Ame_Linceul_D"}
DETAIL = {}


# =================================================================== MATÉRIAUX PROCÉDURAUX (1 Principled par mat)
def _tex_coord(nodes):
    tc = nodes.new("ShaderNodeTexCoord")
    tc.location = (-1300, 0)
    return tc


def creer_materiaux():
    mats = {}

    # 1. Fer forgé obsidienne sépulcral : sombre, brossé longitudinalement, arêtes finement patinées (sans jamais pâlir les plats)
    m, n, l, b = B["nouveau_mat"]("RQ_FerSombre")
    tc = _tex_coord(n)
    geom = n.new("ShaderNodeNewGeometry")
    geom.location = (-1100, 350)

    # Brossage directionnel longitudinal (le long de Y = axe du canon)
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (45.0, 7.5, 45.0)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.58
    l.new(mp.outputs["Vector"], noise.inputs["Vector"])

    # Micro-grain martelé fin (jamais de craquelures de pierre !)
    grain = n.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 135.0
    grain.inputs["Detail"].default_value = 4.0
    l.new(tc.outputs["Object"], grain.inputs["Vector"])

    # Patine d'arête STRICTEMENT > 0.518 (les faces planes à 0.50 restent 100 % sombres !)
    cr_pt = n.new("ShaderNodeValToRGB")
    cr_pt.color_ramp.elements[0].position = 0.518
    cr_pt.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_pt.color_ramp.elements[1].position = 0.585
    cr_pt.color_ramp.elements[1].color = (0.72, 0.72, 0.72, 1.0)
    l.new(geom.outputs["Pointiness"], cr_pt.inputs["Fac"])

    # AO profonde dans les recoins
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.015
    cr_ao = n.new("ShaderNodeValToRGB")
    cr_ao.color_ramp.elements[0].position = 0.18
    cr_ao.color_ramp.elements[0].color = (0.58, 0.58, 0.58, 1.0)
    cr_ao.color_ramp.elements[1].position = 0.85
    cr_ao.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    l.new(ao.outputs["AO"], cr_ao.inputs["Fac"])

    cr_c = n.new("ShaderNodeValToRGB")
    cr_c.color_ramp.elements[0].position = 0.25
    cr_c.color_ramp.elements[0].color = B["srgb"](FER_SOMBRE)
    cr_c.color_ramp.elements[1].position = 0.80
    cr_c.color_ramp.elements[1].color = B["srgb"](FER_CLAIR)
    l.new(noise.outputs["Fac"], cr_c.inputs["Fac"])

    mix_edge = n.new("ShaderNodeMix")
    mix_edge.data_type = "RGBA"
    mix_edge.inputs["B"].default_value = B["srgb"](FER_ARETE)
    l.new(cr_pt.outputs["Color"], mix_edge.inputs["Factor"])
    l.new(cr_c.outputs["Color"], mix_edge.inputs["A"])

    mix_ao = n.new("ShaderNodeMix")
    mix_ao.data_type = "RGBA"
    mix_ao.blend_type = "MULTIPLY"
    mix_ao.inputs["Factor"].default_value = 0.65
    l.new(mix_edge.outputs["Result"], mix_ao.inputs["A"])
    l.new(cr_ao.outputs["Color"], mix_ao.inputs["B"])
    l.new(mix_ao.outputs["Result"], b.inputs["Base Color"])

    # Métal équilibré pour Roblox (lisible sous ciel clair comme en intérieur sombre)
    b.inputs["Metallic"].default_value = 0.64
    mr_r = n.new("ShaderNodeMapRange")
    mr_r.inputs["From Min"].default_value = 0.20
    mr_r.inputs["From Max"].default_value = 0.80
    mr_r.inputs["To Min"].default_value = 0.35
    mr_r.inputs["To Max"].default_value = 0.48
    l.new(noise.outputs["Fac"], mr_r.inputs["Value"])
    l.new(mr_r.outputs["Result"], b.inputs["Roughness"])

    # Relief métallique fin brossé + micro-martelage
    mix_b = n.new("ShaderNodeMix")
    mix_b.data_type = "FLOAT"
    mix_b.inputs["Factor"].default_value = 0.38
    l.new(noise.outputs["Fac"], mix_b.inputs["A"])
    l.new(grain.outputs["Fac"], mix_b.inputs["B"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    bump.inputs["Distance"].default_value = 0.0006
    l.new(mix_b.outputs["Result"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Emission Strength"].default_value = 0.0
    mats["Fer"] = m

    # 2. Fer Creusé / Panneaux Sombres à Gravures Chevrons Gothiques Subtiles (zéro tiret LCD aléatoire !)
    m, n, l, b = B["nouveau_mat"]("RQ_FerRunes")
    tc = _tex_coord(n)
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 48.0
    noise.inputs["Detail"].default_value = 6.0
    l.new(tc.outputs["Object"], noise.inputs["Vector"])

    # Chevrons gothiques symétriques et réguliers gravés dans le métal sombre (subtle normal + lueur très fine)
    mp_r = n.new("ShaderNodeMapping")
    mp_r.inputs["Scale"].default_value = (1.0, 26.0, 26.0)
    l.new(tc.outputs["Object"], mp_r.inputs["Vector"])
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(mp_r.outputs["Vector"], sep.inputs["Vector"])

    # Motif géométrique en losanges/ogives croisées (|sin(y+z)| et |sin(y-z)| -> gravure héraldique propre)
    add_yz = n.new("ShaderNodeMath")
    add_yz.operation = "ADD"
    l.new(sep.outputs["Y"], add_yz.inputs[0])
    l.new(sep.outputs["Z"], add_yz.inputs[1])

    sub_yz = n.new("ShaderNodeMath")
    sub_yz.operation = "SUBTRACT"
    l.new(sep.outputs["Y"], sub_yz.inputs[0])
    l.new(sep.outputs["Z"], sub_yz.inputs[1])

    s1 = n.new("ShaderNodeMath")
    s1.operation = "SINE"
    l.new(add_yz.outputs["Value"], s1.inputs[0])
    a1 = n.new("ShaderNodeMath")
    a1.operation = "ABSOLUTE"
    l.new(s1.outputs["Value"], a1.inputs[0])

    s2 = n.new("ShaderNodeMath")
    s2.operation = "SINE"
    l.new(sub_yz.outputs["Value"], s2.inputs[0])
    a2 = n.new("ShaderNodeMath")
    a2.operation = "ABSOLUTE"
    l.new(s2.outputs["Value"], a2.inputs[0])

    mn_d = n.new("ShaderNodeMath")
    mn_d.operation = "MINIMUM"
    l.new(a1.outputs["Value"], mn_d.inputs[0])
    l.new(a2.outputs["Value"], mn_d.inputs[1])

    # Sillon fin en ogive (épaisseur très fine ~4 % du pas)
    cr_gr = n.new("ShaderNodeValToRGB")
    cr_gr.color_ramp.elements[0].position = 0.0
    cr_gr.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    cr_gr.color_ramp.elements[1].position = 0.055
    cr_gr.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    l.new(mn_d.outputs["Value"], cr_gr.inputs["Fac"])

    # Atténuation douce pour que seule la trame gravée reluise très discrètement (élégant, jamais flashy)
    em_soft = n.new("ShaderNodeMath")
    em_soft.operation = "MULTIPLY"
    em_soft.inputs[1].default_value = 0.35
    l.new(cr_gr.outputs["Color"], em_soft.inputs[0])

    mix_bc = n.new("ShaderNodeMix")
    mix_bc.data_type = "RGBA"
    mix_bc.inputs["A"].default_value = B["srgb"](FER_CREUX)
    mix_bc.inputs["B"].default_value = B["srgb"]((128, 58, 224))
    l.new(em_soft.outputs["Value"], mix_bc.inputs["Factor"])
    l.new(mix_bc.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Metallic"].default_value = 0.56
    b.inputs["Roughness"].default_value = 0.44
    b.inputs["Emission Color"].default_value = B["srgb"](TEINTE_EMISSIF)
    l.new(em_soft.outputs["Value"], b.inputs["Emission Strength"])

    inv_g = n.new("ShaderNodeMath")
    inv_g.operation = "SUBTRACT"
    inv_g.inputs[0].default_value = 1.0
    l.new(cr_gr.outputs["Color"], inv_g.inputs[1])
    bump_r = n.new("ShaderNodeBump")
    bump_r.inputs["Strength"].default_value = 0.24
    bump_r.inputs["Distance"].default_value = 0.0012
    l.new(inv_g.outputs["Value"], bump_r.inputs["Height"])
    l.new(bump_r.outputs["Normal"], b.inputs["Normal"])
    mats["FerRunes"] = m

    # 3. Filigrane d'Argent Vieilli / Étain Funéraire (fort contraste noble sur le fer sombre)
    m, n, l, b = B["nouveau_mat"]("RQ_Argent")
    tc = _tex_coord(n)
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = 0.010
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 72.0
    noise.inputs["Detail"].default_value = 6.0
    l.new(tc.outputs["Object"], noise.inputs["Vector"])

    cr_ag = n.new("ShaderNodeValToRGB")
    cr_ag.color_ramp.elements[0].position = 0.22
    cr_ag.color_ramp.elements[0].color = B["srgb"](ARGENT_OMBRE)
    cr_ag.color_ramp.elements[1].position = 0.82
    cr_ag.color_ramp.elements[1].color = B["srgb"](ARGENT_VIEIL)
    l.new(ao.outputs["AO"], cr_ag.inputs["Fac"])
    l.new(cr_ag.outputs["Color"], b.inputs["Base Color"])

    b.inputs["Metallic"].default_value = 0.86
    mr_ag = n.new("ShaderNodeMapRange")
    mr_ag.inputs["To Min"].default_value = 0.30
    mr_ag.inputs["To Max"].default_value = 0.42
    l.new(noise.outputs["Fac"], mr_ag.inputs["Value"])
    l.new(mr_ag.outputs["Result"], b.inputs["Roughness"])

    bump_a = n.new("ShaderNodeBump")
    bump_a.inputs["Strength"].default_value = 0.06
    bump_a.inputs["Distance"].default_value = 0.0005
    l.new(noise.outputs["Fac"], bump_a.inputs["Height"])
    l.new(bump_a.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Emission Strength"].default_value = 0.0
    mats["Argent"] = m

    # 4. Cuir d'Ombre Bandelé (lanières diagonales tendues + grain fin cuir, jamais « coussin » !)
    m, n, l, b = B["nouveau_mat"]("RQ_Cuir")
    tc = _tex_coord(n)
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (math.radians(26), 0.0, 0.0)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])

    w_band = n.new("ShaderNodeTexWave")
    w_band.wave_type = "BANDS"
    w_band.bands_direction = "Z"
    w_band.wave_profile = "SAW"
    w_band.inputs["Scale"].default_value = 30.0
    w_band.inputs["Distortion"].default_value = 0.35
    l.new(mp.outputs["Vector"], w_band.inputs["Vector"])

    # Fine rainure entre les bandes de cuir enroulé
    cr_b = n.new("ShaderNodeValToRGB")
    cr_b.color_ramp.elements[0].position = 0.0
    cr_b.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    cr_b.color_ramp.elements[1].position = 0.16
    cr_b.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    l.new(w_band.outputs["Fac"], cr_b.inputs["Fac"])

    grain = n.new("ShaderNodeTexNoise")
    grain.inputs["Scale"].default_value = 210.0
    grain.inputs["Detail"].default_value = 6.0
    l.new(tc.outputs["Object"], grain.inputs["Vector"])

    mix_cu = n.new("ShaderNodeMix")
    mix_cu.data_type = "RGBA"
    mix_cu.inputs["A"].default_value = B["srgb"](CUIR_OMBRE)
    mix_cu.inputs["B"].default_value = B["srgb"](CUIR_NERF)
    l.new(cr_b.outputs["Color"], mix_cu.inputs["Factor"])
    l.new(mix_cu.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Roughness"].default_value = 0.72
    mix_hc = n.new("ShaderNodeMix")
    mix_hc.data_type = "FLOAT"
    mix_hc.inputs["Factor"].default_value = 0.30
    l.new(cr_b.outputs["Color"], mix_hc.inputs["A"])
    l.new(grain.outputs["Fac"], mix_hc.inputs["B"])
    bump_c = n.new("ShaderNodeBump")
    bump_c.inputs["Strength"].default_value = 0.22
    bump_c.inputs["Distance"].default_value = 0.0012
    l.new(mix_hc.outputs["Result"], bump_c.inputs["Height"])
    l.new(bump_c.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Emission Strength"].default_value = 0.0
    mats["Cuir"] = m

    # 5. Cartouches maudites
    mats["Douille"] = B["mat_uni"]("RQ_Douille", DOUILLE_ARG, 0.84, 0.35)
    mats["Amorce"] = B["mat_uni"]("RQ_Amorce", AMORCE_OR, 0.85, 0.36)
    m_pt, _, _, b_pt = B["nouveau_mat"]("RQ_Pointe")
    b_pt.inputs["Base Color"].default_value = B["srgb"](POINTE_AMETH)
    b_pt.inputs["Metallic"].default_value = 0.45
    b_pt.inputs["Roughness"].default_value = 0.28
    b_pt.inputs["Emission Color"].default_value = B["srgb"](TEINTE_EMISSIF)
    b_pt.inputs["Emission Strength"].default_value = 0.30
    mats["Pointe"] = m_pt

    # 6. Alésage & chambres internes sombres
    mats["AmeCanon"] = B["mat_uni"]("RQ_AmeCanon", (24, 22, 32), 0.35, 0.82)

    # 7. Matériau Neon d'aperçu pour les pièces Ame_* / Barillet_Ame (améthyste royale profonde, jamais rose)
    m_am, _, _, b_am = B["nouveau_mat"]("RQ_Ame")
    b_am.inputs["Base Color"].default_value = B["srgb"](AME_VIOLET)
    b_am.inputs["Emission Color"].default_value = B["srgb"](AME_VIOLET)
    b_am.inputs["Emission Strength"].default_value = 2.0
    mats["Ame"] = m_am

    return mats


MAT = creer_materiaux()


# =================================================================== OUTILS GÉOMÉTRIE
def bm_prisme(bm, pts, a0, a1, axe="X", mat_idx=0):
    if a0 > a1:
        a0, a1 = a1, a0
    propre = []
    for p in pts:
        if not propre or (Vector(p) - Vector(propre[-1])).length > 1e-7:
            propre.append(p)
    if len(propre) > 1 and (Vector(propre[0]) - Vector(propre[-1])).length < 1e-7:
        propre.pop()

    def P(u, v, w):
        if axe == "X":
            return Vector((w, u, v))
        if axe == "Y":
            return Vector((u, w, v))
        return Vector((u, v, w))

    v0 = [bm.verts.new(P(u, v, a0)) for (u, v) in propre]
    v1 = [bm.verts.new(P(u, v, a1)) for (u, v) in propre]
    f0 = bm.faces.new(v0)
    f1 = bm.faces.new(list(reversed(v1)))
    f0.material_index = mat_idx
    f1.material_index = mat_idx
    n = len(propre)
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
        f.material_index = mat_idx


def bm_boite(bm, mini, maxi, mat_idx=0):
    c = [(mini[i] + maxi[i]) * 0.5 for i in range(3)]
    t = [abs(maxi[i] - mini[i]) for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))
    for f in bm.faces:
        if all(v in r["verts"] for v in f.verts):
            f.material_index = mat_idx


def bm_cyl(bm, r, a0, a1, c2, seg=16, axe="Y", r2=None, rot=0.0, mat_idx=0):
    if r2 is None:
        r2 = r
    L = abs(a1 - a0)
    mid = (a0 + a1) * 0.5
    if a1 < a0:
        r, r2 = r2, r
    if axe == "Y":
        M = Matrix.Translation((c2[0], mid, c2[1])) @ Matrix.Rotation(-math.pi / 2.0, 4, "X")
    elif axe == "X":
        M = Matrix.Translation((mid, c2[0], c2[1])) @ Matrix.Rotation(math.pi / 2.0, 4, "Y")
    else:
        M = Matrix.Translation((c2[0], c2[1], mid))
    M = M @ Matrix.Rotation(rot, 4, "Z")
    avant = set(bm.faces)
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r2, depth=L, matrix=M)
    for f in bm.faces:
        if f not in avant:
            f.material_index = mat_idx


def bm_loft(bm, sections, mat_idx=0, fermer=True):
    rings = [[bm.verts.new(Vector(p)) for p in sec] for sec in sections]
    n = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(n):
            f = bm.faces.new((A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]))
            f.material_index = mat_idx
    if fermer:
        f0 = bm.faces.new(list(reversed(rings[0])))
        f1 = bm.faces.new(rings[-1])
        f0.material_index = mat_idx
        f1.material_index = mat_idx


def bm_tube(bm, pts, rayons, seg=10, mat_idx=0, cap0=True, cap1=True, rot0=0.0):
    pts = [Vector(p) for p in pts]
    rings = []
    n_pts = len(pts)
    prev_u = None
    for i, p in enumerate(pts):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n_pts - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        if prev_u is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            u = (ref - t * ref.dot(t)).normalized()
        else:
            u = (prev_u - t * prev_u.dot(t))
            u = u.normalized() if u.length > 1e-6 else t.orthogonal().normalized()
        v = t.cross(u).normalized()
        prev_u = u
        r = rayons[i]
        if isinstance(r, (tuple, list)):
            rx, ry = r
        else:
            rx, ry = r, r
        if max(rx, ry) < 1e-7:
            rings.append([bm.verts.new(p)])
        else:
            ring = []
            for k in range(seg):
                a = rot0 + 2.0 * math.pi * k / seg
                ring.append(bm.verts.new(p + u * (math.cos(a) * rx) + v * (math.sin(a) * ry)))
            rings.append(ring)
    for A, Bb in zip(rings, rings[1:]):
        if len(A) == 1 and len(Bb) == 1:
            continue
        for k in range(seg):
            j = (k + 1) % seg
            if len(A) == 1:
                f = bm.faces.new((A[0], Bb[k], Bb[j]))
            elif len(Bb) == 1:
                f = bm.faces.new((A[k], A[j], Bb[0]))
            else:
                f = bm.faces.new((A[k], A[j], Bb[j], Bb[k]))
            f.material_index = mat_idx
    if cap0 and len(rings[0]) > 1:
        f = bm.faces.new(list(reversed(rings[0])))
        f.material_index = mat_idx
    if cap1 and len(rings[-1]) > 1:
        f = bm.faces.new(rings[-1])
        f.material_index = mat_idx


def bm_gemme(bm, centre, rx, ry, rz, seg=6, mat_idx=0):
    c = Vector(centre)
    haut = bm.verts.new(c + Vector((0, 0, rz)))
    bas = bm.verts.new(c + Vector((0, 0, -rz)))
    ring_h, ring_b = [], []
    for k in range(seg):
        a1 = 2.0 * math.pi * k / seg
        a2 = 2.0 * math.pi * (k + 0.5) / seg
        ring_h.append(bm.verts.new(c + Vector((math.cos(a1) * rx, math.sin(a1) * ry, rz * 0.28))))
        ring_b.append(bm.verts.new(c + Vector((math.cos(a2) * rx * 0.90, math.sin(a2) * ry * 0.90, -rz * 0.28))))
    for k in range(seg):
        j = (k + 1) % seg
        for tri in ((haut, ring_h[k], ring_h[j]),
                    (ring_h[k], ring_b[k], ring_h[j]),
                    (ring_h[j], ring_b[k], ring_b[j]),
                    (bas, ring_b[j], ring_b[k])):
            f = bm.faces.new(tri)
            f.material_index = mat_idx


def creer_obj(nom, bm, mats, biseau=0.0, seg_biseau=1, lisse=True, angle_lisse=38.0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = B["obj_bm"](nom, bm)
    for m in mats:
        o.data.materials.append(m)
    if lisse:
        for p in o.data.polygons:
            p.use_smooth = True
    if biseau > 0:
        mod = o.modifiers.new("Bevel", "BEVEL")
        mod.width = biseau
        mod.segments = int(seg_biseau)
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(angle_lisse)
        mod.harden_normals = False
    mod_t = o.modifiers.new("Tri", "TRIANGULATE")
    mod_t.min_vertices = 4
    deps = bpy.context.evaluated_depsgraph_get()
    o_eval = o.evaluated_get(deps)
    me_new = bpy.data.meshes.new_from_object(o_eval)
    me_old = o.data
    o.modifiers.clear()
    o.data = me_new
    bpy.data.meshes.remove(me_old)
    if lisse:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def couper_bool(cible, coupeur):
    # Assurer une géométrie parfaitement orientée (normales sortantes + triangulée) sur le coupeur
    bm_fix = bmesh.new()
    bm_fix.from_mesh(coupeur.data)
    bmesh.ops.triangulate(bm_fix, faces=bm_fix.faces)
    bmesh.ops.recalc_face_normals(bm_fix, faces=bm_fix.faces)
    bm_fix.to_mesh(coupeur.data)
    bm_fix.free()
    if cible.data.materials and not coupeur.data.materials:
        coupeur.data.materials.append(cible.data.materials[0])
    mod = cible.modifiers.new("Bool", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = coupeur
    deps = bpy.context.evaluated_depsgraph_get()
    me_new = bpy.data.meshes.new_from_object(cible.evaluated_get(deps))
    me_old = cible.data
    cible.modifiers.clear()
    cible.data = me_new
    bpy.data.meshes.remove(me_old)
    me_c = coupeur.data
    bpy.data.objects.remove(coupeur, do_unlink=True)
    bpy.data.meshes.remove(me_c)


def joindre(nom, liste, mats):
    bm = bmesh.new()
    for o in liste:
        mat_map = {}
        for idx, slot in enumerate(o.material_slots):
            m = slot.material
            if m not in mats:
                mats.append(m)
            mat_map[idx] = mats.index(m)
        temp = bmesh.new()
        temp.from_mesh(o.data)
        temp.transform(o.matrix_world)
        for f in temp.faces:
            f.material_index = mat_map.get(f.material_index, 0)
        vmap = {v.index: bm.verts.new(v.co) for v in temp.verts}
        for f in temp.faces:
            try:
                nf = bm.faces.new([vmap[v.index] for v in f.verts])
                nf.material_index = f.material_index
                nf.smooth = f.smooth
            except ValueError:
                pass
        temp.free()
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o_out = B["obj_bm"](nom, bm)
    for m in mats:
        o_out.data.materials.append(m)
    DETAIL[(nom, "total")] = B["triangles"](o_out)
    return o_out


# =================================================================== 1. CORPS_CARCASSE (Reliquaire Gothique)
def construire_carcasse():
    mats = [MAT["Fer"], MAT["FerRunes"], MAT["Argent"]]
    morceaux = []

    # 1a. Carcasse monolithique 100 % MANIFOLD (un seul prisme continu + découpes booléennes propres)
    # Barillet + Anneau : Y in [-0.0422, +0.0058], R_max <= 0.0232 -> Z in [0.0230, 0.0694]
    # Fenêtre carcasse  : Y in [-0.0456, +0.0076], Z in [0.0208, 0.0734] -> marge >= 2 mm partout !
    bm = bmesh.new()
    pts_carc_complet = [
        (-0.0565, 0.0155),   # nez bas avant (rejoint la quille du canon sans cassure !)
        (-0.0565, 0.0760),   # nez haut avant (rejoint la bande du canon !)
        (-0.0470, 0.0848),   # haut du pont avant
        ( 0.0140, 0.0850),   # épaule haute vers la hausse
        ( 0.0295, 0.0844),   # crête arrière
        ( 0.0400, 0.0735),
        ( 0.0415, 0.0555),
        ( 0.0525, 0.0420),   # queue de castor gothique acérée
        ( 0.0565, 0.0340),
        ( 0.0465, 0.0215),
        ( 0.0425, 0.0060),
        ( 0.0155, -0.0040),  # gorge de crosse (ancre l'arrière du pontet !)
        ( 0.0060,  0.0045),
        (-0.0410,  0.0072),  # rail inférieur continu sous le barillet (ancre solidement l'avant du pontet !)
        (-0.0510,  0.0092),
    ]
    bm_prisme(bm, pts_carc_complet, -0.0132, 0.0132, axe="X", mat_idx=0)
    # 1. Créer la forme brute propre SANS biseau avant les booléens (garantit des découpes 100 % sans artefact !)
    carc_base = creer_obj("_CarcBase", bm, mats, biseau=0.0, lisse=False)

    # Découpe propre de la fenêtre du barillet (traversante en X, Y = -0.0456 .. +0.0076, Z = 0.0208 .. 0.0734)
    bm_fen = bmesh.new()
    bm_boite(bm_fen, (-0.0220, -0.0456, 0.0208), (0.0220, 0.0076, 0.0734), mat_idx=0)
    couper_bool(carc_base, B["obj_bm"]("_CutFen", bm_fen))

    # Découpe nette du logement du chien (X = ±0.0045, Y >= 0.0135 -> 0 collision chien abattu & armé !)
    bm_slot = bmesh.new()
    bm_boite(bm_slot, (-0.0045, 0.0135, 0.0350), (0.0045, 0.0600, 0.0890), mat_idx=0)
    couper_bool(carc_base, B["obj_bm"]("_SlotChien", bm_slot))

    # Découpe propre du logement de pivot & bras de Grue uniquement sur le coin avant-gauche (+X) !
    bm_grcut = bmesh.new()
    bm_boite(bm_grcut, (0.0052, -0.0522, 0.0115), (0.0180, -0.0428, 0.0520), mat_idx=0)
    couper_bool(carc_base, B["obj_bm"]("_CutGrue", bm_grcut))
    bm_grbas = bmesh.new()
    bm_boite(bm_grbas, (0.0048, -0.0460, 0.0050), (0.0180, 0.0080, 0.0220), mat_idx=0)
    couper_bool(carc_base, B["obj_bm"]("_CutGrueBas", bm_grbas))

    # Découpe du logement de la détente (X = ±0.0036, Y = -0.0135 .. -0.0015) -> 0 collision détente 0° & 26° !
    bm_detcut = bmesh.new()
    bm_boite(bm_detcut, (-0.0036, -0.0135, 0.0000), (0.0036, -0.0015, 0.0165), mat_idx=0)
    couper_bool(carc_base, B["obj_bm"]("_CutDet", bm_detcut))

    # Biseau propre APRÈS les découpes (chanfreine aussi la fenêtre barillet et les bords externes !)
    mod_b = carc_base.modifiers.new("Bevel", "BEVEL")
    mod_b.width = 0.0009
    mod_b.segments = 2
    mod_b.limit_method = "ANGLE"
    mod_b.angle_limit = math.radians(38.0)
    mod_b.use_clamp_overlap = True
    mod_t = carc_base.modifiers.new("Tri", "TRIANGULATE")
    mod_t.min_vertices = 4
    deps = bpy.context.evaluated_depsgraph_get()
    me_n = bpy.data.meshes.new_from_object(carc_base.evaluated_get(deps))
    me_o = carc_base.data
    carc_base.modifiers.clear()
    carc_base.data = me_n
    bpy.data.meshes.remove(me_o)
    for p in carc_base.data.polygons:
        p.use_smooth = True

    morceaux.append(carc_base)

    # 1b. Panneaux latéraux gothiques sculptés en ogive + filigrane cathédrale d'argent vieilli
    bm_pan = bmesh.new()
    for sx in (-1.0, 1.0):
        x0 = sx * 0.0128
        x1 = sx * 0.0142
        # Panneau ogival sombre gravé en chevrons
        pts_p = [
            (0.0098, 0.024),
            (0.0098, 0.066),
            (0.0190, 0.077),
            (0.0340, 0.065),
            (0.0365, 0.041),
            (0.0275, 0.018),
            (0.0165, 0.014),
        ]
        bm_prisme(bm_pan, pts_p, min(x0, x1), max(x0, x1), axe="X", mat_idx=1)
        # Double cadre gothique d'argent ciselé (ogive externe + pointe haute)
        bord = [(sx * 0.0144, y, z) for (y, z) in pts_p + [pts_p[0]]]
        bm_tube(bm_pan, bord, [0.0011] * len(bord), seg=6, mat_idx=2, cap0=False, cap1=False)
        # Nervures intérieures d'argent en croix-ogive encadrant le Sceau central
        yc_s, zc_s = AXE_SCEAU.y, AXE_SCEAU.z
        for a0, a1 in (((yc_s, zc_s + 0.021), (yc_s, zc_s + 0.011)),
                       ((yc_s, zc_s - 0.020), (yc_s, zc_s - 0.011)),
                       ((yc_s - 0.0085, zc_s), (yc_s - 0.0045, zc_s)),
                       ((yc_s + 0.0115, zc_s), (yc_s + 0.0055, zc_s))):
            bm_tube(bm_pan, [(sx * 0.0146, a0[0], a0[1]), (sx * 0.0146, a1[0], a1[1])], [0.0008, 0.0007], seg=5, mat_idx=2)

        # Cadre losange-reliquaire en argent autour du Sceau sur les DEUX flancs
        los_sc = [
            (sx * 0.0148, yc_s, zc_s + 0.0125),
            (sx * 0.0148, yc_s + 0.0072, zc_s + 0.0038),
            (sx * 0.0148, yc_s + 0.0092, zc_s),
            (sx * 0.0148, yc_s + 0.0072, zc_s - 0.0038),
            (sx * 0.0148, yc_s, zc_s - 0.0125),
            (sx * 0.0148, yc_s - 0.0072, zc_s - 0.0038),
            (sx * 0.0148, yc_s - 0.0092, zc_s),
            (sx * 0.0148, yc_s - 0.0072, zc_s + 0.0038),
            (sx * 0.0148, yc_s, zc_s + 0.0125),
        ]
        bm_tube(bm_pan, los_sc, [0.0010] * len(los_sc), seg=6, mat_idx=2, cap0=False, cap1=False)

        # Contrefort gothique ciselé sur le bloc avant (au-dessus de la découpe de grue du côté +X)
        z_bot_ca = 0.053 if sx > 0 else 0.023
        pts_ca = [(-0.0550, z_bot_ca), (-0.0550, 0.072), (-0.0472, 0.079), (-0.0472, z_bot_ca)]
        bm_prisme(bm_pan, pts_ca, min(sx * 0.0130, sx * 0.0148), max(sx * 0.0130, sx * 0.0148), axe="X", mat_idx=2)

    morceaux.append(creer_obj("_CarcPanneaux", bm_pan, mats, biseau=0.0004, seg_biseau=1))

    # 1c. Couronnement supérieur, dos FPS travaillé (arches cathédrales encadrant le chien) & hausse bifide ADS
    bm_ag = bmesh.new()
    # Deux rails d'argent le long du pont supérieur
    for sx in (-1.0, 1.0):
        pts_r = [(-0.050, 0.0838), (0.013, 0.0842), (0.015, 0.0865), (-0.048, 0.0862)]
        bm_prisme(bm_ag, pts_r, sx * 0.0076 - 0.0014, sx * 0.0076 + 0.0014, axe="X", mat_idx=2)
        # Nervure-épine gothique d'argent descendant sur les épaules ARRIÈRE (zone #1 vue en FPS !)
        dos_nerv = [
            (sx * 0.0092, 0.0270, 0.0848),
            (sx * 0.0102, 0.0390, 0.0745),
            (sx * 0.0104, 0.0418, 0.0555),
            (sx * 0.0085, 0.0525, 0.0415),
            (sx * 0.0045, 0.0568, 0.0340),
        ]
        bm_tube(bm_ag, dos_nerv, [0.0013, 0.0015, 0.0014, 0.0012, 0.0007], seg=6, mat_idx=2)

    # Canal runique sombre sur le pont supérieur
    bm_boite(bm_ag, (-0.0056, -0.047, 0.0835), (0.0056, 0.012, 0.0853), mat_idx=1)

    # Hausse arrière gothique bifide : fond de cran Z_CRAN = 0.0908, largeur 7.6 mm (ADS ultra-clair !)
    bm_boite(bm_ag, (-0.0094, 0.0120, 0.0842), (0.0094, 0.0245, Z_CRAN), mat_idx=0)
    for sx in (-1.0, 1.0):
        x_in = sx * X_CRAN
        x_out = sx * 0.0108
        pts_h = [
            (0.0120, Z_CRAN - 0.001),
            (0.0145, 0.0954),   # flèche gothique de la joue de hausse
            (0.0225, 0.0942),
            (0.0270, 0.0878),
            (0.0235, 0.0842),
            (0.0120, 0.0842),
        ]
        bm_prisme(bm_ag, pts_h, min(x_in, x_out), max(x_in, x_out), axe="X", mat_idx=2)

    # 1d. Pontet gothique continu solidement ancré dans la carcasse à l'avant ET à l'arrière !
    pontet_pts = [
        (0.0, -0.0355, 0.0155),   # ancré 6 mm DANS le bossage sous le barillet !
        (0.0, -0.0350, 0.0020),
        (0.0, -0.0325, -0.0125),
        (0.0, -0.0275, -0.0225),
        (0.0, -0.0175, -0.0268),
        (0.0, -0.0040, -0.0265),
        (0.0,  0.0075, -0.0215),
        (0.0,  0.0135, -0.0110),
        (0.0,  0.0165,  0.0025),  # ancré solidement dans la gorge de crosse !
    ]
    pontet_r = [
        (0.0042, 0.0026), (0.0038, 0.0022), (0.0034, 0.0020), (0.0034, 0.0022),
        (0.0034, 0.0022), (0.0034, 0.0022), (0.0036, 0.0020), (0.0038, 0.0022), (0.0042, 0.0026),
    ]
    bm_tube(bm_ag, pontet_pts, pontet_r, seg=8, mat_idx=2, cap0=True, cap1=True)
    # Éperon gothique effilé sous le coude avant du pontet
    pts_ep = [(-0.0320, -0.0145), (-0.0410, -0.0275), (-0.0245, -0.0240), (-0.0270, -0.0155)]
    bm_prisme(bm_ag, pts_ep, -0.0024, 0.0024, axe="X", mat_idx=2)

    morceaux.append(creer_obj("_CarcArgent", bm_ag, mats, biseau=0.0004, seg_biseau=1))
    return joindre("Corps_Carcasse", morceaux, mats)


# =================================================================== 2. CORPS_CANON (Canon Lance Gothique)
def construire_canon():
    mats = [MAT["Fer"], MAT["FerRunes"], MAT["Argent"], MAT["AmeCanon"]]
    morceaux = []

    # 2a. Tube octogonal-ogive effilé (Y de -0.0505 à -0.236)
    bm = bmesh.new()

    def sec_canon(y, scale_w=1.0, scale_h=1.0):
        t = (y - Y_AR_CANON) / (-0.236 - Y_AR_CANON)
        w = (0.0106 - 0.0014 * t) * scale_w
        h_up = (0.0132 - 0.0014 * t) * scale_h
        h_dn = (0.0110 - 0.0014 * t) * scale_h
        return [
            (0.0, y, ZB + h_up),
            (-w * 0.56, y, ZB + h_up * 0.78),
            (-w, y, ZB + h_up * 0.25),
            (-w, y, ZB - h_dn * 0.35),
            (-w * 0.62, y, ZB - h_dn),
            (0.0, y, ZB - h_dn * 1.08),
            (w * 0.62, y, ZB - h_dn),
            (w, y, ZB - h_dn * 0.35),
            (w, y, ZB + h_up * 0.25),
            (w * 0.56, y, ZB + h_up * 0.78),
        ]

    ys = [-0.0505, -0.068, -0.105, -0.155, -0.205, -0.228, -0.236]
    bm_loft(bm, [sec_canon(y) for y in ys], mat_idx=0, fermer=True)
    canon_o = creer_obj("_CanonTube", bm, mats, biseau=0.0006, seg_biseau=1)

    # Alésage réel du canon
    bm_al = bmesh.new()
    bm_cyl(bm_al, 0.0046, -0.242, -0.194, (0.0, ZB), seg=16, axe="Y", mat_idx=3)
    al_o = B["obj_bm"]("_Alesage", bm_al)
    al_o.data.materials.append(MAT["AmeCanon"])
    couper_bool(canon_o, al_o)
    morceaux.append(canon_o)

    # 2b. Bande supérieure cathédrale ventilée (4 fines fenêtres lancettes, s'arrête à Y=-0.219 derrière la Couronne)
    bm_top = bmesh.new()
    pts_bande = [
        (-0.0505, 0.0715),
        (-0.2160, 0.0710),
        (-0.2195, 0.0758),
        (-0.2120, 0.0796),
        (-0.0505, 0.0820),
    ]
    bm_prisme(bm_top, pts_bande, -0.0054, 0.0054, axe="X", mat_idx=0)
    bande_o = creer_obj("_CanonBande", bm_top, mats, biseau=0.0004, seg_biseau=1)

    for y0 in (-0.076, -0.111, -0.146, -0.181):
        bm_cut = bmesh.new()
        pts_arc = [
            (y0 + 0.0095, 0.0720),
            (y0 + 0.0085, 0.0756),
            (y0,          0.0778),
            (y0 - 0.0085, 0.0756),
            (y0 - 0.0095, 0.0720),
        ]
        bm_prisme(bm_cut, pts_arc, -0.008, 0.008, axe="X", mat_idx=0)
        couper_bool(bande_o, B["obj_bm"]("_CutBande", bm_cut))
    morceaux.append(bande_o)

    # 2c. Quille inférieure en lame gothique effilée (s'arrête à Y=-0.217 pour dégager 100 % la Couronne rotative !)
    bm_sub = bmesh.new()
    pts_quille = [
        (-0.0550, 0.0480),
        (-0.0550, 0.0365),
        (-0.0840, 0.0308),
        (-0.1480, 0.0298),
        (-0.1960, 0.0332),
        (-0.2175, 0.0432),   # croc avant affûté juste derrière la Couronne
        (-0.2080, 0.0485),
        (-0.0550, 0.0495),
    ]
    bm_prisme(bm_sub, pts_quille, -0.0050, 0.0050, axe="X", mat_idx=0)

    # Lame-tranchant inférieure en argent vieilli
    pts_tr = [
        (-0.0780, 0.0315),
        (-0.1480, 0.0265),
        (-0.1980, 0.0308),
        (-0.2185, 0.0418),
        (-0.2090, 0.0445),
        (-0.1940, 0.0342),
        (-0.1480, 0.0310),
        (-0.0840, 0.0328),
    ]
    bm_prisme(bm_sub, pts_tr, -0.0017, 0.0017, axe="X", mat_idx=2)

    # 2 fines arêtes d'argent le long de la bande supérieure (unifie visuellement la ligne FPS)
    for sx in (-1.0, 1.0):
        bm_tube(bm_sub, [(sx * 0.0052, -0.052, 0.0818), (sx * 0.0046, -0.210, 0.0794)], [0.0009, 0.0007], seg=5, mat_idx=2)

    # 3 colliers gothiques d'argent vieilli cerclant le canon
    for yc_b, ep in ((-0.062, 0.0042), (-0.128, 0.0040), (-0.194, 0.0046)):
        bm_loft(bm_sub, [sec_canon(yc_b + ep, 1.13, 1.09), sec_canon(yc_b - ep, 1.13, 1.09)], mat_idx=2, fermer=True)

    # Guidon lame gothique acérée en argent (sommet exact GUIDON_Z = 0.0938, ultra-net en ADS)
    pts_g = [
        (-0.2035, 0.0780),
        (-0.2145, 0.0768),
        (-0.2192, GUIDON_Z),
        (-0.2148, GUIDON_Z),
        (-0.2055, 0.0830),
    ]
    bm_prisme(bm_sub, pts_g, -0.0011, 0.0011, axe="X", mat_idx=2)
    bm_boite(bm_sub, (-0.0026, -0.2185, 0.0760), (0.0026, -0.2025, 0.0802), mat_idx=0)

    morceaux.append(creer_obj("_CanonDetails", bm_sub, mats, biseau=0.0004, seg_biseau=1))
    return joindre("Corps_Canon", morceaux, mats)


# =================================================================== 3. LINCEUL_G & LINCEUL_D (Ailes-Lames Flottantes)
def construire_linceul(cote):
    """Lames gothiques effilées et ajourées en 3 lancettes parfaitement propres (prisme manifold biseauté).
    Flottent à ~2 mm du canon et s'écartent sur tir / inspection sans jamais couper le canon."""
    nom = "Linceul_G" if cote > 0 else "Linceul_D"
    nom_ame = "Ame_Linceul_G" if cote > 0 else "Ame_Linceul_D"
    mats = [MAT["Fer"], MAT["FerRunes"], MAT["Argent"]]

    bm = bmesh.new()
    x_in = cote * 0.0130   # > colliers canon (12.0 mm) -> 0 collision au repos !
    x_out = cote * 0.0182

    # Profil 2D pur (Y <= -0.0595 pour rester 3 mm devant la carcasse -> 0 collision !)
    pts_l = [
        (-0.0620, 0.0728),
        (-0.0820, 0.0768),
        (-0.1400, 0.0748),
        (-0.1880, 0.0715),
        (-0.2080, 0.0668),   # croc supérieur avant
        (-0.1840, 0.0600),   # échancrure en croissant
        (-0.2050, 0.0518),   # croc inférieur avant
        (-0.1720, 0.0448),
        (-0.1120, 0.0430),
        (-0.0660, 0.0482),
        (-0.0595, 0.0600),   # pointe arrière nette devant la carcasse
    ]
    bm_prisme(bm, pts_l, min(x_in, x_out), max(x_in, x_out), axe="X", mat_idx=0)
    linc_o = creer_obj("_LincBase_" + nom, bm, mats, biseau=0.0, lisse=False)

    # 3 fenêtres-lancettes gothiques ajourées proprement de part en part AVANT biseau (zéro artefact !)
    for y_f, L_f, h_f in ((-0.084, 0.0110, 0.0044), (-0.124, 0.0140, 0.0052), (-0.162, 0.0115, 0.0042)):
        bm_f = bmesh.new()
        pts_f = [
            (y_f + L_f, 0.0600),
            (y_f + L_f * 0.15, 0.0600 + h_f),
            (y_f - L_f, 0.0600),
            (y_f + L_f * 0.15, 0.0600 - h_f),
        ]
        bm_prisme(bm_f, pts_f, min(x_in, x_out) - 0.006, max(x_in, x_out) + 0.006, axe="X", mat_idx=0)
        couper_bool(linc_o, B["obj_bm"]("_CutLinc", bm_f))

    # Biseau fin sur le contour externe et les 3 fenêtres lancettes
    mod_lb = linc_o.modifiers.new("Bevel", "BEVEL")
    mod_lb.width = 0.0007
    mod_lb.segments = 1
    mod_lb.limit_method = "ANGLE"
    mod_lb.angle_limit = math.radians(38.0)
    mod_lb.use_clamp_overlap = True
    mod_lt = linc_o.modifiers.new("Tri", "TRIANGULATE")
    mod_lt.min_vertices = 4
    deps = bpy.context.evaluated_depsgraph_get()
    me_ln = bpy.data.meshes.new_from_object(linc_o.evaluated_get(deps))
    me_lo = linc_o.data
    linc_o.modifiers.clear()
    linc_o.data = me_ln
    bpy.data.meshes.remove(me_lo)

    # Filigrane sculptural d'argent vieilli suivant les bords + chevrons gothiques entre les 3 fenêtres
    bm_orn = bmesh.new()
    cr_haut = [
        (cote * 0.0180, -0.063, 0.0724),
        (cote * 0.0188, -0.084, 0.0762),
        (cote * 0.0188, -0.140, 0.0742),
        (cote * 0.0184, -0.188, 0.0708),
        (cote * 0.0172, -0.207, 0.0668),
    ]
    bm_tube(bm_orn, cr_haut, [0.0009, 0.0013, 0.0012, 0.0010, 0.00045], seg=6, mat_idx=2)
    cr_bas = [
        (cote * 0.0178, -0.067, 0.0485),
        (cote * 0.0186, -0.112, 0.0436),
        (cote * 0.0184, -0.168, 0.0454),
        (cote * 0.0170, -0.204, 0.0518),
    ]
    bm_tube(bm_orn, cr_bas, [0.0009, 0.0013, 0.0012, 0.00045], seg=6, mat_idx=2)
    for y_p in (-0.103, -0.143):
        chev = [
            (cote * 0.0184, y_p + 0.004, 0.0705),
            (cote * 0.0192, y_p - 0.002, 0.0600),
            (cote * 0.0184, y_p + 0.004, 0.0495),
        ]
        bm_tube(bm_orn, chev, [0.0008, 0.0011, 0.0008], seg=5, mat_idx=2)
    orn_o = creer_obj("_LincOrn_" + nom, bm_orn, mats, biseau=0.0003, seg_biseau=1)
    linc_final = joindre(nom, [linc_o, orn_o], mats)

    # Fine veine améthyste interne qui brille subtilement à travers les 3 lancettes
    bm_am = bmesh.new()
    veine_pts = [
        (cote * 0.0144, -0.074, 0.0600),
        (cote * 0.0148, -0.124, 0.0600),
        (cote * 0.0144, -0.172, 0.0600),
    ]
    bm_tube(bm_am, veine_pts, [0.0006, 0.0012, 0.0006], seg=6, mat_idx=0)
    ame_o = creer_obj(nom_ame, bm_am, [MAT["Ame"]], lisse=True)
    DETAIL[(nom_ame, "total")] = B["triangles"](ame_o)
    return linc_final, ame_o


# =================================================================== 4. COURONNE_AVANT (Museau Maudit)
def construire_couronne():
    """Couronne gothique de 4 lames-crocs à 42°/138°/222°/318° autour de la bouche (haut 90° 100 % libre pour ADS)."""
    mats = [MAT["Fer"], MAT["Argent"]]
    bm = bmesh.new()
    yc = AXE_COURONNE.y

    # Bague octogonale ajourée autour de la bouche (Y=-0.225, devant bande/guidon/quille -> 0 collision sur 360° !)
    n_seg = 16
    r_in, r_out = 0.0124, 0.0144
    v0i, v0o, v1i, v1o = [], [], [], []
    for k in range(n_seg):
        a = 2.0 * math.pi * k / n_seg
        c, s = math.cos(a), math.sin(a)
        v0i.append(bm.verts.new((c * r_in, yc + 0.0024, ZB + s * r_in)))
        v0o.append(bm.verts.new((c * r_out, yc + 0.0024, ZB + s * r_out)))
        v1i.append(bm.verts.new((c * r_in, yc - 0.0024, ZB + s * r_in)))
        v1o.append(bm.verts.new((c * r_out, yc - 0.0024, ZB + s * r_out)))
    for k in range(n_seg):
        j = (k + 1) % n_seg
        for quad in ((v0o[k], v0o[j], v1o[j], v1o[k]),
                     (v1i[k], v1i[j], v0i[j], v0i[k]),
                     (v0i[k], v0i[j], v0o[j], v0o[k]),
                     (v1o[k], v1o[j], v1i[j], v1i[k])):
            f = bm.faces.new(quad)
            f.material_index = 1

    # 4 crocs-lames gothiques effilés devant la bouche (Y = -0.221 .. -0.250)
    for deg in (42, 138, 222, 318):
        rad = math.radians(deg)
        ux, uz = math.cos(rad), math.sin(rad)
        tx, tz = -uz, ux
        pts_croc = [
            (ux * 0.0138, yc + 0.004, ZB + uz * 0.0138),
            (ux * 0.0164, yc - 0.003, ZB + uz * 0.0164),
            (ux * 0.0168, yc - 0.012, ZB + uz * 0.0168),
            (ux * 0.0136, yc - 0.021, ZB + uz * 0.0136),
            (ux * 0.0102, yc - 0.026, ZB + uz * 0.0102),
        ]
        tailles = [(0.0024, 0.0016), (0.0034, 0.0022), (0.0032, 0.0020), (0.0016, 0.0010), (0.00025, 0.00025)]
        secs = []
        for p, (dr, dt) in zip(pts_croc, tailles):
            pv = Vector(p)
            secs.append([
                pv + Vector((ux * dr, 0.0, uz * dr)),
                pv + Vector((tx * dt, 0.0, tz * dt)),
                pv - Vector((ux * dr * 0.7, 0.0, uz * dr * 0.7)),
                pv - Vector((tx * dt, 0.0, tz * dt)),
            ])
        bm_loft(bm, secs, mat_idx=0, fermer=True)
        ar_pts = [Vector(p) + Vector((ux * 0.0026, 0.0, uz * 0.0026)) for p in pts_croc[:4]]
        bm_tube(bm, ar_pts, [0.0008, 0.0010, 0.0008, 0.00035], seg=5, mat_idx=1)

    o = creer_obj("Couronne_Avant", bm, mats, biseau=0.00035, seg_biseau=1)
    DETAIL[("Couronne_Avant", "total")] = B["triangles"](o)
    return o


# =================================================================== 5. BARILLET SOLIDE + ANNEAU + VEINES D'ÂME + 6 CARTOUCHES
def construire_barillet():
    mats = [MAT["Fer"], MAT["FerRunes"], MAT["Argent"], MAT["AmeCanon"]]
    bm = bmesh.new()

    # Corps du barillet 100 % MANIFOLD (un seul loft 4 anneaux sans cloisons internes -> booléens parfaits !)
    def ring_bar(y, r):
        return [(math.cos(2 * math.pi * k / 36.0) * r, y, ZC + math.sin(2 * math.pi * k / 36.0) * r) for k in range(36)]

    bm_loft(bm, [
        ring_bar(CY0, R_BAR - 0.0009),
        ring_bar(CY0 + 0.0024, R_BAR),
        ring_bar(CY1 - 0.0024, R_BAR),
        ring_bar(CY1, R_BAR - 0.0009),
    ], mat_idx=0, fermer=True)
    bar_o = creer_obj("_BarCorps", bm, mats, biseau=0.0003, seg_biseau=1)

    # Percer les 6 chambres propres (paroi solide garantie partout : OFF_CH=13.8mm, R_CH=4.4mm)
    for k in range(6):
        a = math.radians(90.0 - k * 60.0)
        cx, cz = math.cos(a) * OFF_CH, ZC + math.sin(a) * OFF_CH
        bm_ch = bmesh.new()
        bm_cyl(bm_ch, R_CH, CY0 - 0.004, CY1 + 0.004, (cx, cz), seg=14, axe="Y", mat_idx=3)
        ch_o = B["obj_bm"]("_Ch", bm_ch)
        ch_o.data.materials.append(MAT["AmeCanon"])
        couper_bool(bar_o, ch_o)

    # 6 cannelures gothiques élégantes ENTRE les chambres (profondeur 1.4 mm seulement -> barillet 100 % massif et lisible !)
    for k in range(6):
        a = math.radians(60.0 - k * 60.0)
        fx, fz = math.cos(a) * (R_BAR + 0.0020), ZC + math.sin(a) * (R_BAR + 0.0020)
        bm_fl = bmesh.new()
        bm_cyl(bm_fl, 0.0034, CY0 + 0.0085, CY1 - 0.0060, (fx, fz), seg=12, axe="Y", mat_idx=1)
        fl_o = B["obj_bm"]("_Fl", bm_fl)
        fl_o.data.materials.append(MAT["FerRunes"])
        couper_bool(bar_o, fl_o)

    # Orfèvrerie d'argent sur le barillet : 6 nervures-arêtes sur les ponts + étoile d'éjection arrière (reste <= CY1 + 0.0008 < 0.0078 !)
    bm_det = bmesh.new()
    for k in range(6):
        a = math.radians(90.0 - k * 60.0)
        ax, az = math.cos(a), math.sin(a)
        p0 = (ax * (R_BAR + 0.0002), CY0 + 0.0085, ZC + az * (R_BAR + 0.0002))
        p1 = (ax * (R_BAR + 0.0008), YC + 0.001, ZC + az * (R_BAR + 0.0008))
        p2 = (ax * (R_BAR + 0.0002), CY1 - 0.0040, ZC + az * (R_BAR + 0.0002))
        bm_tube(bm_det, [p0, p1, p2], [0.0009, 0.0013, 0.0009], seg=6, mat_idx=2)
    # Bague arrière ciselée en argent autour du culot du barillet
    v_r0, v_r1, v_r2, v_r3 = [], [], [], []
    for k in range(24):
        a = 2.0 * math.pi * k / 24.0
        c, s = math.cos(a), math.sin(a)
        r_i, r_o = R_BAR - 0.0004, R_BAR + 0.0007
        v_r0.append(bm_det.verts.new((c * r_i, CY1 - 0.0048, ZC + s * r_i)))
        v_r1.append(bm_det.verts.new((c * r_o, CY1 - 0.0048, ZC + s * r_o)))
        v_r2.append(bm_det.verts.new((c * r_o, CY1 - 0.0020, ZC + s * r_o)))
        v_r3.append(bm_det.verts.new((c * r_i, CY1 - 0.0020, ZC + s * r_i)))
    for k in range(24):
        j = (k + 1) % 24
        for q in ((v_r0[k], v_r0[j], v_r1[j], v_r1[k]), (v_r1[k], v_r1[j], v_r2[j], v_r2[k]),
                  (v_r2[k], v_r2[j], v_r3[j], v_r3[k]), (v_r3[k], v_r3[j], v_r0[j], v_r0[k])):
            f = bm_det.faces.new(q)
            f.material_index = 2
    # Étoile d'éjection arrière (reste à Y <= CY1 + 0.0009 = 0.0061, marge 1.7 mm devant bouclier à 0.0078 !)
    bm_cyl(bm_det, 0.0056, CY1 - 0.0010, CY1 + 0.0009, (0.0, ZC), seg=12, axe="Y", mat_idx=2)
    # Moyeu avant court (reste à Y >= CY0 - 0.0014 = -0.0436, marge 2.2 mm derrière bloc avant à -0.0458 !)
    bm_cyl(bm_det, 0.0048, CY0 - 0.0014, CY0 + 0.0010, (0.0, ZC), seg=12, axe="Y", mat_idx=2)
    det_o = creer_obj("_BarDet", bm_det, mats, biseau=0.00025, seg_biseau=1)
    bar_final = joindre("Barillet", [bar_o, det_o], mats)

    # 5b. Barillet_Anneau : bague-couronne runique contrarotative en argent vieilli (R_max = R_BAR + 0.0016 = 23.0 mm -> 0 collision !)
    bm_an = bmesh.new()
    y_an0, y_an1 = CY0 + 0.0012, CY0 + 0.0068
    r_i, r_o = R_BAR + 0.0003, R_BAR + 0.0013
    n_an = 24
    v0i, v0o, v1i, v1o = [], [], [], []
    for k in range(n_an):
        a = 2.0 * math.pi * k / n_an
        ro_k = r_o + (0.0005 if (k % 2 == 0) else 0.0)
        c, s = math.cos(a), math.sin(a)
        v0i.append(bm_an.verts.new((c * r_i, y_an0, ZC + s * r_i)))
        v0o.append(bm_an.verts.new((c * ro_k, y_an0, ZC + s * ro_k)))
        v1i.append(bm_an.verts.new((c * r_i, y_an1, ZC + s * r_i)))
        v1o.append(bm_an.verts.new((c * ro_k, y_an1, ZC + s * ro_k)))
    for k in range(n_an):
        j = (k + 1) % n_an
        for q in ((v0o[k], v0o[j], v1o[j], v1o[k]),
                  (v1i[k], v1i[j], v0i[j], v0i[k]),
                  (v0i[k], v0i[j], v0o[j], v0o[k]),
                  (v1o[k], v1o[j], v1i[j], v1i[k])):
            f = bm_an.faces.new(q)
            f.material_index = 0
    anneau_o = creer_obj("Barillet_Anneau", bm_an, [MAT["Argent"]], biseau=0.00025, seg_biseau=1)
    DETAIL[("Barillet_Anneau", "total")] = B["triangles"](anneau_o)

    # 5c. Barillet_Ame : 6 fines veines d'améthyste en lancette nichées AU FOND des 6 cannelures (subtiles et raffinées !)
    bm_ba = bmesh.new()
    for k in range(6):
        a = math.radians(60.0 - k * 60.0)
        r_v = R_BAR - 0.0011
        vx, vz = math.cos(a) * r_v, ZC + math.sin(a) * r_v
        bm_tube(bm_ba, [(vx, CY0 + 0.0110, vz), (vx, YC + 0.0010, vz), (vx, CY1 - 0.0085, vz)],
                [0.00035, 0.00095, 0.00035], seg=6, mat_idx=0)
    bar_ame = creer_obj("Barillet_Ame", bm_ba, [MAT["Ame"]], lisse=True)
    DETAIL[("Barillet_Ame", "total")] = B["triangles"](bar_ame)

    # 5d. Les 6 cartouches maudites individuelles (Barillet_Cartouche_1..6)
    cart_objs = []
    mats_c = [MAT["Douille"], MAT["Pointe"], MAT["Amorce"]]
    for k in range(6):
        a = math.radians(90.0 - k * 60.0)
        cx, cz = math.cos(a) * OFF_CH, ZC + math.sin(a) * OFF_CH
        bm_c = bmesh.new()
        bm_cyl(bm_c, 0.0042, CY1 - 0.0015, CY1 + 0.0004, (cx, cz), seg=12, axe="Y", mat_idx=0)
        bm_cyl(bm_c, 0.0016, CY1 + 0.0003, CY1 + 0.0007, (cx, cz), seg=8, axe="Y", mat_idx=2)
        bm_cyl(bm_c, 0.0039, CY0 + 0.0105, CY1 - 0.0014, (cx, cz), seg=12, axe="Y", mat_idx=0)
        bm_cyl(bm_c, 0.0037, CY0 + 0.0052, CY0 + 0.0108, (cx, cz), seg=12, axe="Y", r2=0.0028, mat_idx=1)
        bm_cyl(bm_c, 0.0028, CY0 + 0.0014, CY0 + 0.0054, (cx, cz), seg=12, axe="Y", r2=0.0006, mat_idx=1)
        co = creer_obj("Barillet_Cartouche_%d" % (k + 1), bm_c, mats_c, lisse=True)
        DETAIL[(co.name, "total")] = B["triangles"](co)
        cart_objs.append(co)

    return bar_final, anneau_o, bar_ame, cart_objs


# =================================================================== 6. GRUE, CHIEN, DÉTENTE (0 collision BVH garantie)
def construire_grue():
    """Grue logée dans la découpe avant-gauche (+X) : pivote proprement de 0° à 80° sans toucher la carcasse."""
    mats = [MAT["Fer"], MAT["Argent"]]
    bm = bmesh.new()
    # Pivot cylindrique dans la découpe X in [0.0052..0.0180], Y in [-0.0522..-0.0428]
    bm_cyl(bm, 0.0026, -0.0508, -0.0442, (AXE_GRUE.x, AXE_GRUE.z), seg=10, axe="Y", mat_idx=0)
    # Bras élégant reliant le pivot à l'axe du barillet juste devant CY0 (Y = -0.0442, strictement dans la fenêtre)
    pts_g = [
        (AXE_GRUE.x,        -0.0442, AXE_GRUE.z),
        (AXE_GRUE.x * 0.72, -0.0442, (AXE_GRUE.z + ZC) * 0.50),
        (0.0018,            -0.0442, ZC),
    ]
    bm_tube(bm, pts_g, [(0.0022, 0.0011), (0.0022, 0.0011), (0.0026, 0.0011)], seg=8, mat_idx=1)
    # Palier avant du barillet (Y = -0.0448 .. -0.0426)
    bm_cyl(bm, 0.0036, -0.0448, -0.0426, (0.0, ZC), seg=12, axe="Y", mat_idx=0)
    o = creer_obj("Grue", bm, mats, biseau=0.0003, seg_biseau=1)
    DETAIL[("Grue", "total")] = B["triangles"](o)
    return o


def construire_chien():
    """Chien en griffe-faux gothique ajourée (X = ±0.0026 dans fente ±0.0045, Y >= 0.0165 -> 0 collision à 0° & 24°)."""
    mats = [MAT["Fer"], MAT["Argent"]]
    bm = bmesh.new()
    pts_ch = [
        (0.0185, 0.0385),
        (0.0162, 0.0565),
        (0.0180, 0.0725),
        (0.0265, 0.0790),
        (0.0425, 0.0835),   # pointe-faux arrière
        (0.0490, 0.0865),   # éperon gothique acéré
        (0.0445, 0.0762),
        (0.0345, 0.0705),
        (0.0310, 0.0575),
        (0.0270, 0.0410),
    ]
    bm_prisme(bm, pts_ch, -0.0026, 0.0026, axe="X", mat_idx=0)
    # Crête d'argent ciselée sur le dos de l'éperon
    pts_sp = [(0.030, 0.0785), (0.0490, 0.0865), (0.0468, 0.0808), (0.033, 0.0750)]
    bm_prisme(bm, pts_sp, -0.0031, 0.0031, axe="X", mat_idx=1)
    ch_o = creer_obj("Chien", bm, mats, biseau=0.0004, seg_biseau=1)

    bm_trou = bmesh.new()
    bm_cyl(bm_trou, 0.0032, -0.006, 0.006, (0.0260, 0.0685), seg=10, axe="X", mat_idx=0)
    couper_bool(ch_o, B["obj_bm"]("_TrouChien", bm_trou))
    # Trianguler Chien après le booléen pour un export FBX Tangent Space 100 % propre !
    bm_tri = bmesh.new()
    bm_tri.from_mesh(ch_o.data)
    bmesh.ops.triangulate(bm_tri, faces=bm_tri.faces)
    bm_tri.to_mesh(ch_o.data)
    bm_tri.free()
    DETAIL[("Chien", "total")] = B["triangles"](ch_o)
    return ch_o


def construire_detente():
    """Détente en lame courbe dans le logement découpé (X = ±0.0020 dans ±0.0036 -> 0 collision à 0° & 26°)."""
    mats = [MAT["Fer"], MAT["Argent"]]
    bm = bmesh.new()
    pts_d = [
        (0.0, -0.0075, 0.0110),
        (0.0, -0.0080, 0.0025),
        (0.0, -0.0105, -0.0062),
        (0.0, -0.0078, -0.0145),
        (0.0, -0.0032, -0.0175),
    ]
    bm_tube(bm, pts_d, [(0.0018, 0.0026), (0.0018, 0.0024), (0.0017, 0.0022), (0.0014, 0.0018), (0.0007, 0.0009)],
            seg=8, mat_idx=1)
    o = creer_obj("Detente", bm, mats, biseau=0.00025, seg_biseau=1)
    DETAIL[("Detente", "total")] = B["triangles"](o)
    return o


# =================================================================== 7. CORPS_CROSSE + POMMEAU RELIQUAIRE
def anneaux_crosse():
    """Sections ergonomiques de la poignée centrées sur Marqueur_Prise (0, 0.028, -0.014)."""
    specs = [
        (0.0300,  0.0155, 0.0124, 0.0172),
        (0.0315,  0.0040, 0.0130, 0.0182),
        (0.0335, -0.0100, 0.0136, 0.0192),   # zone de Marqueur_Prise
        (0.0385, -0.0280, 0.0142, 0.0202),
        (0.0455, -0.0480, 0.0146, 0.0210),
        (0.0535, -0.0680, 0.0148, 0.0216),
        (0.0615, -0.0860, 0.0150, 0.0220),
        (0.0670, -0.1000, 0.0138, 0.0200),   # collerette du pommeau (sous la main -> garde bras vérifiée !)
    ]
    rings = []
    n_seg = 16
    for yc, zc, rx, ry in specs:
        ring = []
        for k in range(n_seg):
            a = 2.0 * math.pi * k / n_seg
            c, s = math.cos(a), math.sin(a)
            px = math.copysign(abs(c) ** 0.85, c) * rx
            py = yc + math.copysign(abs(s) ** 0.85, s) * ry
            ring.append((px, py, zc))
        rings.append(ring)
    return rings, specs


def construire_crosse():
    mats = [MAT["Cuir"], MAT["Fer"], MAT["Argent"]]
    morceaux = []
    rings, specs = anneaux_crosse()

    # 7a. Corps de crosse gainé de cuir sombre bandelé
    bm = bmesh.new()
    bm_loft(bm, rings, mat_idx=0, fermer=True)
    morceaux.append(creer_obj("_CrosseCuir", bm, mats, biseau=0.0005, seg_biseau=1))

    # 7b. Armature métallique aristocratique (dos de crosse en fer & argent, médaillons 3D, collerette + 4 serres)
    bm_arm = bmesh.new()
    dos_pts = [(0.0, y + ry * 0.96, z) for (y, z, _, ry) in specs]
    bm_tube(bm_arm, dos_pts, [(0.0050, 0.0034)] * len(dos_pts), seg=8, mat_idx=1)
    dos_ag = [(0.0, y + ry * 1.04, z) for (y, z, _, ry) in specs[1:]]
    bm_tube(bm_arm, dos_ag, [0.0013] * len(dos_ag), seg=6, mat_idx=2)
    av_pts = [(0.0, y - ry * 0.94, z) for (y, z, _, ry) in specs]
    bm_tube(bm_arm, av_pts, [(0.0044, 0.0030)] * len(av_pts), seg=8, mat_idx=1)

    # Collerette gothique du pommeau (Z ≈ -0.100)
    y_pom, z_pom, rx_p, ry_p = specs[-1]
    bm_loft(bm_arm, [
        [(math.cos(2 * math.pi * k / 16) * (rx_p + 0.0020), y_pom + math.sin(2 * math.pi * k / 16) * (ry_p + 0.0020), z_pom + 0.0025) for k in range(16)],
        [(math.cos(2 * math.pi * k / 16) * (rx_p + 0.0024), y_pom + math.sin(2 * math.pi * k / 16) * (ry_p + 0.0024), z_pom - 0.0040) for k in range(16)],
        [(math.cos(2 * math.pi * k / 16) * (rx_p * 0.72), y_pom + math.sin(2 * math.pi * k / 16) * (ry_p * 0.72), z_pom - 0.0075) for k in range(16)],
    ], mat_idx=2, fermer=True)

    # 4 serres recourbées d'argent enserrant l'éclat d'âme Ame_Pommeau
    centre_gem = Vector((0.0, y_pom + 0.002, z_pom - 0.0170))
    for deg in (35, 145, 215, 325):
        rad = math.radians(deg)
        ux, uy = math.cos(rad), math.sin(rad)
        serre = [
            (ux * 0.0120, y_pom + uy * 0.0155, z_pom - 0.0035),
            (ux * 0.0132, y_pom + uy * 0.0164, z_pom - 0.0120),
            (ux * 0.0105, y_pom + uy * 0.0124, z_pom - 0.0205),
            (ux * 0.0048, y_pom + uy * 0.0058, z_pom - 0.0248),
        ]
        bm_tube(bm_arm, serre, [0.0020, 0.0018, 0.0013, 0.00045], seg=6, mat_idx=2)

    # Écussons gothiques sculptés (croix-ogive d'argent + cadre fer) sur les deux flancs de la crosse
    for sx in (-1.0, 1.0):
        # Bordure verticale fine en argent encadrant la plaquette de cuir
        bord_av = [(sx * (rx * 0.84), y - ry * 0.56, z) for (y, z, rx, ry) in specs[1:-1]]
        bord_ar = [(sx * (rx * 0.84), y + ry * 0.56, z) for (y, z, rx, ry) in specs[1:-1]]
        bm_tube(bm_arm, bord_av, [0.0011] * len(bord_av), seg=5, mat_idx=2)
        bm_tube(bm_arm, bord_ar, [0.0011] * len(bord_ar), seg=5, mat_idx=2)
        # Médaillon-ogive central en argent ciselé
        yc_m, zc_m = 0.0475, -0.052
        xm = sx * 0.0148
        los = [(xm, yc_m, zc_m + 0.0145), (xm, yc_m + 0.0068, zc_m),
               (xm, yc_m, zc_m - 0.0145), (xm, yc_m - 0.0068, zc_m), (xm, yc_m, zc_m + 0.0145)]
        bm_tube(bm_arm, los, [0.0011] * len(los), seg=5, mat_idx=2, cap0=False, cap1=False)
        # Petite flèche verticale dans le médaillon
        bm_tube(bm_arm, [(xm, yc_m, zc_m + 0.009), (xm, yc_m, zc_m - 0.009)], [0.0007, 0.0007], seg=5, mat_idx=2)

    morceaux.append(creer_obj("_CrosseArmature", bm_arm, mats, biseau=0.00035, seg_biseau=1))
    crosse_final = joindre("Corps_Crosse", morceaux, mats)

    # 7c. Ame_Pommeau : cristal facetté d'améthyste royale entre les 4 serres
    bm_g = bmesh.new()
    bm_gemme(bm_g, centre_gem, 0.0052, 0.0064, 0.0096, seg=6, mat_idx=0)
    gem_o = creer_obj("Ame_Pommeau", bm_g, [MAT["Ame"]], lisse=False)
    DETAIL[("Ame_Pommeau", "total")] = B["triangles"](gem_o)
    return crosse_final, gem_o


# =================================================================== 8. PIÈCES D'ÂME (Conduit + Sceau 3D Bilatéral)
def construire_ames():
    # 8a. Ame_Conduit : fin filament spectral interne (lueur mystérieuse vue par les 4 arches + ouverture linceuls)
    bm_c = bmesh.new()
    bm_cyl(bm_c, 0.0015, -0.202, -0.060, (0.0, 0.0736), seg=10, axe="Y", mat_idx=0)
    for sx in (-1.0, 1.0):
        pts_v = [(sx * 0.0104, -0.066, 0.060), (sx * 0.0108, -0.130, 0.060), (sx * 0.0100, -0.192, 0.060)]
        bm_tube(bm_c, pts_v, [0.0010, 0.0016, 0.0009], seg=6, mat_idx=0)
    conduit = creer_obj("Ame_Conduit", bm_c, [MAT["Ame"]], lisse=True)
    DETAIL[("Ame_Conduit", "total")] = B["triangles"](conduit)

    # 8b. Ame_Sceau : étoile-reliquaire gothique 3D sculptée sur LES DEUX flancs (évolue avec les kills 1 -> 5+ !)
    bm_s = bmesh.new()
    yc_s, zc_s = AXE_SCEAU.y, AXE_SCEAU.z
    pts_sc = [
        (yc_s + 0.0068, zc_s),
        (yc_s + 0.0020, zc_s + 0.0024),
        (yc_s,          zc_s + 0.0102),
        (yc_s - 0.0020, zc_s + 0.0024),
        (yc_s - 0.0068, zc_s),
        (yc_s - 0.0020, zc_s - 0.0024),
        (yc_s,          zc_s - 0.0102),
        (yc_s + 0.0020, zc_s - 0.0024),
    ]
    for sx in (-1.0, 1.0):
        x_in = sx * 0.0138
        x_out = sx * 0.0156   # bien saillant et lisible en FPS (-X) comme en vitrine (+X) !
        bm_prisme(bm_s, pts_sc, min(x_in, x_out), max(x_in, x_out), axe="X", mat_idx=0)
    sceau = creer_obj("Ame_Sceau", bm_s, [MAT["Ame"]], lisse=False)
    DETAIL[("Ame_Sceau", "total")] = B["triangles"](sceau)
    return conduit, sceau


# =================================================================== CONSTRUCTION COMPLÈTE
construire_carcasse()
construire_canon()
construire_linceul(+1.0)
construire_linceul(-1.0)
construire_couronne()
construire_barillet()
construire_grue()
construire_chien()
construire_detente()
construire_crosse()
construire_ames()

# Repères obligatoires + exclusifs REQUIEM (tous préfixés Axe* pour export auto par ArenaServer !)
B["marqueur"]("Prise", PRISE)
B["marqueur"]("Haut", HAUT)
B["marqueur"]("Bout", BOUT)
B["marqueur"]("Centre", CENTRE)
B["marqueur"]("Visee", VISEE)
B["marqueur"]("AxeChien", AXE_CHIEN)
B["marqueur"]("AxeDetente", AXE_DETENTE)
B["marqueur"]("AxeGrue", AXE_GRUE)
B["marqueur"]("AxeLinceul_G", AXE_LINCEUL_G)
B["marqueur"]("AxeLinceul_D", AXE_LINCEUL_D)
B["marqueur"]("AxeCouronne", AXE_COURONNE)
B["marqueur"]("AxeSceau", AXE_SCEAU)

objs = B["objets"]()
B["appliquer_transformations"](list(objs.values()))
objs = B["objets"]()


# =================================================================== VÉRIFICATIONS SPÉCIFIQUES REQUIEM
def textures_rq(objs_):
    return [o for b, o in objs_.items() if o.type == "MESH" and not b.startswith("Marqueur") and b not in PIECES_AME]


def verifier_rq(objs_, uv=False):
    err = []
    pieces = {b: o for b, o in objs_.items() if o.type == "MESH" and not b.startswith("Marqueur")}
    requis = ("Corps_Carcasse", "Corps_Canon", "Corps_Crosse", "Barillet", "Barillet_Anneau", "Barillet_Ame",
              "Grue", "Chien", "Detente", "Linceul_G", "Linceul_D", "Couronne_Avant",
              "Ame_Conduit", "Ame_Sceau", "Ame_Pommeau", "Ame_Linceul_G", "Ame_Linceul_D") + B["CARTOUCHES"]
    for b in requis:
        if b not in pieces:
            err.append("pièce requise absente : " + b)
    interdits = B["INTERDITS"] + ("Epines", "Ampoule", "Grelot", "Etoile", "Machoire", "Lave_", "Yeux")
    for b in pieces:
        for x in interdits:
            if x in b:
                err.append("sous-chaîne interdite « %s » dans %s" % (x, b))
        if "Chien" in b and not b.startswith("Chien"):
            err.append("« Chien » hors début de nom : " + b)
    for nom, ref in B["REF"].items():
        o = objs_.get("Marqueur_" + nom)
        if not o:
            err.append("repère absent : Marqueur_" + nom)
            continue
        p = B["pos"](o)
        for i, axe in enumerate("XYZ"):
            if abs(p[i] - ref[i]) > B["TOL"][nom][i] + 1e-6:
                err.append("Marqueur_%s : %s=%.4f (ref %.4f)" % (nom, axe, p[i], ref[i]))
    for nom in ("AxeDetente", "AxeGrue", "AxeLinceul_G", "AxeLinceul_D", "AxeCouronne", "AxeSceau"):
        if "Marqueur_" + nom not in objs_:
            err.append("repère absent : Marqueur_" + nom)
    t = B["compter"](objs_, afficher=False)
    tot = sum(t.values())
    if not (BUDGET[0] <= tot <= BUDGET[1]):
        err.append("triangles : %d hors budget %d-%d" % (tot, BUDGET[0], BUDGET[1]))
    for b, n in t.items():
        if n > 9500:
            err.append("%s : %d tris (> 9500 limite MeshPart Roblox)" % (b, n))
    for b, o in pieces.items():
        if any(abs(s - 1.0) > 1e-4 for s in o.scale) or any(abs(r) > 1e-4 for r in o.rotation_euler) or o.location.length > 1e-4:
            err.append("%s : transformation non appliquée" % b)
        if not o.data.materials or any(s.material is None for s in o.material_slots):
            err.append("%s : slot de matériau vide" % b)
        if uv and b not in PIECES_AME and not o.data.uv_layers:
            err.append("%s : pas d'UV" % b)
    print("VERIFICATION REQUIEM : %d erreur(s), %d triangles" % (len(err), tot))
    for e in err:
        print("  - " + e)
    return err


def poser_requiem(objs_, linceul_deg=0.0, linceul_ecart=0.0, couronne_deg=0.0, couronne_av=0.0):
    cibles = [objs_[n] for n in ("Linceul_G", "Ame_Linceul_G", "Linceul_D", "Ame_Linceul_D", "Couronne_Avant") if n in objs_]
    sauve = {o.name: o.matrix_world.copy() for o in cibles}
    if linceul_deg or linceul_ecart:
        ag = B["pos"](objs_["Marqueur_AxeLinceul_G"])
        ad = B["pos"](objs_["Marqueur_AxeLinceul_D"])
        # Écartement latéral + ouverture en aile de cathédrale (bascule externe sans jamais rentrer dans le canon)
        mg = Matrix.Translation((linceul_ecart, 0.0, 0.0015)) @ Matrix.Translation(ag) @ Matrix.Rotation(math.radians(linceul_deg), 4, "Y") @ Matrix.Translation(-ag)
        md = Matrix.Translation((-linceul_ecart, 0.0, 0.0015)) @ Matrix.Translation(ad) @ Matrix.Rotation(math.radians(-linceul_deg), 4, "Y") @ Matrix.Translation(-ad)
        for n in ("Linceul_G", "Ame_Linceul_G"):
            objs_[n].matrix_world = mg @ objs_[n].matrix_world
        for n in ("Linceul_D", "Ame_Linceul_D"):
            objs_[n].matrix_world = md @ objs_[n].matrix_world
    if couronne_deg or couronne_av:
        ac = B["pos"](objs_["Marqueur_AxeCouronne"])
        mc = Matrix.Translation((0.0, -couronne_av, 0.0)) @ Matrix.Translation(ac) @ Matrix.Rotation(math.radians(couronne_deg), 4, "Y") @ Matrix.Translation(-ac)
        objs_["Couronne_Avant"].matrix_world = mc @ objs_["Couronne_Avant"].matrix_world

    def remettre():
        for o in cibles:
            if o.name in sauve:
                o.matrix_world = sauve[o.name]
    return remettre


def allumer_ame(intensite=0.45):
    c = tuple(AME_VIOLET[i] + (AME_CLAIRE[i] - AME_VIOLET[i]) * intensite for i in range(3))
    b = B["bsdf"](MAT["Ame"])
    b.inputs["Base Color"].default_value = B["srgb"](c)
    b.inputs["Emission Color"].default_value = B["srgb"](c)
    b.inputs["Emission Strength"].default_value = 1.65 + 1.45 * intensite


def verifier_ads(objs_):
    fond = (Z_CRAN - CAM_ADS.z) / (CAM_ADS.y - 0.0150)
    o = objs_["Corps_Canon"]
    mw = o.matrix_world
    e_guidon, e_autre, z_g = -1.0, -1.0, 0.0
    for v in o.data.vertices:
        p = mw @ v.co
        e = (p.z - CAM_ADS.z) / (CAM_ADS.y - p.y)
        if abs(p.x) < 0.0030 and -0.222 < p.y < -0.200 and p.z > 0.082:
            if e > e_guidon:
                e_guidon, z_g = e, p.z
        elif abs(p.x) < 0.008:
            e_autre = max(e_autre, e)
    vis_mm = (e_guidon - fond) * (CAM_ADS.y + 0.216) * 1000.0
    return fond, e_guidon, e_autre, z_g, vis_mm


def verifier_collisions_meca(objs_):
    def arbre_noms(liste):
        verts, polys, noms, off = [], [], [], 0
        for o in liste:
            mw = o.matrix_world
            verts += [mw @ v.co for v in o.data.vertices]
            for p in o.data.polygons:
                polys.append(tuple(off + i for i in p.vertices))
                noms.append(o.name)
            off += len(o.data.vertices)
        return BVHTree.FromPolygons(verts, polys, epsilon=0.0), noms

    def tester(fix, mob):
        af, nf = arbre_noms(fix)
        am, nm = arbre_noms(mob)
        ov = af.overlap(am)
        qui = sorted(set("%s<->%s" % (nf[i], nm[j]) for i, j in ov)) if ov else []
        if ov:
            # Afficher le centre exact des premiers triangles en collision
            def centres(liste):
                cs = []
                for o in liste:
                    mw = o.matrix_world
                    for p in o.data.polygons:
                        cs.append((o.name, mw @ p.center))
                return cs
            cf, cm = centres(fix), centres(mob)
            for i0, j0 in ov[:3]:
                print("    [DIAG] %s @ (%.4f,%.4f,%.4f) <-> %s @ (%.4f,%.4f,%.4f)" % (
                    cf[i0][0], cf[i0][1].x, cf[i0][1].y, cf[i0][1].z,
                    cm[j0][0], cm[j0][1].x, cm[j0][1].y, cm[j0][1].z))
        return len(ov), (" (" + ", ".join(qui) + ")" if qui else "")

    fixes_base = [objs_["Corps_Carcasse"], objs_["Corps_Canon"], objs_["Corps_Crosse"]]
    barils, grue, chiens, detentes = B["pieces_animees"](objs_)
    poses = [
        ("chien armé 24°", dict(chien=0.42), chiens, fixes_base),
        ("chien abattu 0°", dict(chien=0.0), chiens, fixes_base),
        ("détente tirée 26°", dict(detente=0.45), detentes, fixes_base),
        ("barillet +30°", dict(chien=0.42, barillet=math.radians(30)), barils, fixes_base),
        ("barillet ouvert 80°", dict(chien=0.42, ouverture=math.radians(80)), barils + grue, fixes_base),
    ]
    out = []
    tot_col = 0
    for nom, kw, mob, fix in poses:
        rem = B["poser"](objs_, **kw)
        n, qui = tester(fix, mob)
        rem()
        tot_col += n
        out.append("   %-24s %s" % (nom, "OK" if n == 0 else "%d paires%s" % (n, qui)))
    # Pose surnaturelle éveillée & repos
    mob_rq = [objs_["Linceul_G"], objs_["Linceul_D"], objs_["Couronne_Avant"]]
    rem_rq = poser_requiem(objs_, linceul_deg=26.0, linceul_ecart=0.0080, couronne_deg=45.0, couronne_av=0.009)
    n_rq, qui_rq = tester(fixes_base, mob_rq)
    rem_rq()
    tot_col += n_rq
    out.append("   %-24s %s" % ("linceuls + couronne", "OK" if n_rq == 0 else "%d paires%s" % (n_rq, qui_rq)))
    n_rep, qui_rep = tester(fixes_base, mob_rq)
    tot_col += n_rep
    out.append("   %-24s %s" % ("linceuls/couronne repos", "OK" if n_rep == 0 else "%d paires%s" % (n_rep, qui_rep)))
    return out, tot_col


def bras_jeu(objs_):
    """Bras du jeu (`Bras.fbx`) posé exactement comme dans B['rendu_jeu']."""
    f = os.path.join(B["RACINE"], "Bras.fbx")
    if EN_DIRECT or not os.path.exists(f):
        return None
    prise = B["pos"](objs_["Marqueur_Prise"])
    bout = B["pos"](objs_["Marqueur_Bout"])
    haut = (B["pos"](objs_["Marqueur_Haut"]) - prise).normalized()
    av = bout - prise
    av = av - haut * av.dot(haut)
    k = 2.3 / av.length
    rbx = Matrix(((-1.0 / k, 0.0, 0.0, prise.x), (0.0, 0.0, 1.0 / k, prise.y), (0.0, 1.0 / k, 0.0, prise.z), (0.0, 0.0, 0.0, 1.0)))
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
        arbre_bras = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], epsilon=0.0)
        bpy.data.meshes.remove(me)
    finally:
        for o in nouv:
            me = o.data if o.type == "MESH" else None
            bpy.data.objects.remove(o, do_unlink=True)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)
    return arbre_bras


def garde_bras(objs_, arbre_bras):
    if arbre_bras is None:
        return None
    z_col = -0.097
    out = {}
    for b in ("Corps_Crosse", "Ame_Pommeau"):
        o = objs_[b]
        mw = o.matrix_world
        m = 1.0
        for v in o.data.vertices:
            p = mw @ v.co
            if b == "Corps_Crosse" and p.z > z_col:
                continue
            loc, nrm, _, d = arbre_bras.find_nearest(p)
            if loc is not None:
                if (p - loc).dot(nrm) < 0:
                    d = -d
                m = min(m, d)
        out[b] = m
    return out


# =================================================================== UV ATLAS + BAKE 2048 (5 CARTES)
def uv_atlas_rq(objs_, angle=62, marge=0.0025):
    tex = textures_rq(objs_)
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
        bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.0025, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        try:
            bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=marge)
        except TypeError:
            bpy.ops.uv.pack_islands(rotate=True, margin=marge)
        bpy.ops.object.mode_set(mode="OBJECT")
    for o in tex:
        for d in o.data.uv_layers.active.data:
            d.uv = (0.5 + (d.uv[0] - 0.5) * 0.99, 0.5 + (d.uv[1] - 0.5) * 0.99)


def neutraliser_uv_rq(objs_):
    tris, voisins = [], {}
    for o in textures_rq(objs_):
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


def mat_cuit_rq():
    m, n, l, b = B["nouveau_mat"]("RQ_Cuit")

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
    em = tex("Emissif", True, -900)
    mul = n.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = FORCE_EMISSIF * 1.6
    l.new(em.outputs[0], mul.inputs[0])
    l.new(mul.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = B["srgb"](TEINTE_EMISSIF)
    return m


def appliquer_cuit_rq(objs_):
    m = mat_cuit_rq()
    for o in textures_rq(objs_):
        o.data.materials.clear()
        o.data.materials.append(m)
        for p in o.data.polygons:
            p.material_index = 0


def rendu_vitrine_rq(objs_, dossier, prefixe, plans, echantillons=64, ouvert=False):
    G = {"__name__": "studio"}
    exec(compile(open(B["STUDIO"], encoding="utf-8").read(), B["STUDIO"], "exec"), G)
    remettre = B["poser"](objs_, chien=0.42)
    rem_rq = poser_requiem(objs_, linceul_deg=26.0, linceul_ecart=0.0080, couronne_deg=45.0, couronne_av=0.009) if ouvert else None
    allumer_ame(0.85 if ouvert else 0.30)
    arme = [o for b, o in objs_.items() if o.type == "MESH" and not b.startswith("Marqueur")]
    G["studio"](cibles=[o.name for o in arme], ambiance="studio")
    G["rendre"](dossier, plans=list(plans), echantillons=echantillons, prefixe=prefixe,
                vise_detail=(0.0, -0.055, 0.055))
    G["demonter"]()
    if rem_rq:
        rem_rq()
    remettre()


def fiche_json():
    return {
        "id": ID, "nom": "Requiem", "rarete": "LEGENDARY", "modele": "SheriffMesh_Requiem",
        "corps": list(FER_SOMBRE), "crosse": list(CUIR_OMBRE),
        "detail": list(ARGENT_VIEIL), "accent": list(AME_VIOLET),
        "axes": {
            "linceul_g": [round(c, 5) for c in AXE_LINCEUL_G],
            "linceul_d": [round(c, 5) for c in AXE_LINCEUL_D],
            "couronne": [round(c, 5) for c in AXE_COURONNE],
            "sceau": [round(c, 5) for c in AXE_SCEAU],
        },
        "ames": sorted(PIECES_AME),
        "emissif": {"teinte": list(TEINTE_EMISSIF), "force": FORCE_EMISSIF},
        "textures": {
            "couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
            "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png",
            "emissif": ID + "_Emissif.png",
        },
    }


# =================================================================== EXÉCUTION
tampon = io.StringIO()
with contextlib.redirect_stdout(tampon):
    print("=== Sheriff LÉGENDAIRE « Requiem » V2 : triangles par pièce ===")
    B["compter"](objs)
    ERR = verifier_rq(objs, uv=False)
RAPPORT = re.sub(r"\(budget \d+-\d+\)", "(budget %d-%d)" % BUDGET, tampon.getvalue())
print(RAPPORT)

col_lignes, TOT_COL = verifier_collisions_meca(objs)
ETUDE = ["", "=== Collisions mécaniques & surnaturelles (BVH) ==="] + col_lignes
ARBRE_BRAS = bras_jeu(objs)
gb = garde_bras(objs, ARBRE_BRAS)
ETUDE += ["", "=== Bras du jeu (Bras.fbx) ==="]
if gb:
    ETUDE.append("   garde pommeau (serres/collerette) <-> bras : %.1f mm" % (gb["Corps_Crosse"] * 1000.0))
    ETUDE.append("   garde cristal (Ame_Pommeau)       <-> bras : %.1f mm" % (gb["Ame_Pommeau"] * 1000.0))
else:
    ETUDE.append("   non vérifié (Bras.fbx absent)")
fond, eg, ea, zg, vis = verifier_ads(objs)
ETUDE += [
    "",
    "=== Visée ADS ===",
    "   guidon : z=%.1f mm, %.2f mm visibles au-dessus du fond du cran" % (zg * 1000, vis),
    "   canon hors guidon : %.4f rad vs fond cran %.4f rad (%s)" % (ea, fond, "DÉGAGÉ" if ea < fond else "VISIBLE"),
]
print("\n".join(ETUDE))

if EN_DIRECT:
    allumer_ame(0.35)
    B["montrer"](Vector((0.0, -0.07, 0.0)), 0.55)
elif ETAPES == "geo":
    pass
elif ETAPES == "apercu":
    os.makedirs(APERCU_DIR, exist_ok=True)
    ech = int(os.environ.get("RQ_ECH", "28"))
    allumer_ame(0.30)
    B["rendu_jeu"](objs, os.path.join(APERCU_DIR, "vue_jeu.png"), echantillons=ech)
    B["rendu_jeu"](objs, os.path.join(APERCU_DIR, "vue_ads.png"), mode="ads", echantillons=ech)
    rem_o = poser_requiem(objs, linceul_deg=26.0, linceul_ecart=0.0080, couronne_deg=45.0, couronne_av=0.009)
    allumer_ame(0.85)
    B["rendu_jeu"](objs, os.path.join(APERCU_DIR, "vue_jeu_eveille.png"), echantillons=ech)
    rem_o()
    rendu_vitrine_rq(objs, APERCU_DIR, "vitrine", ["hero", "profil", "detail"], echantillons=ech, ouvert=False)
    rendu_vitrine_rq(objs, APERCU_DIR, "vitrine_eveille", ["hero"], echantillons=ech, ouvert=True)
    print("APERCU V2 TERMINÉ en %.1f s" % (time.time() - T0))
else:
    assert not ERR, "Erreurs contrat Requiem : " + str(ERR)
    assert TOT_COL == 0, "Collisions mécaniques détectées : %d" % TOT_COL
    os.makedirs(REN, exist_ok=True)
    uv_atlas_rq(objs)
    neutraliser_uv_rq(objs)
    ERR_UV = verifier_rq(objs, uv=True)
    assert not ERR_UV
    CS["cuire"](objs, D, ID, res=2048, emissif=True, cibles=textures_rq(objs))
    appliquer_cuit_rq(objs)
    allumer_ame(0.32)
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu.png"), echantillons=48)
    B["rendu_jeu"](objs, os.path.join(REN, "vue_ads.png"), mode="ads", echantillons=48)
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu_sombre.png"), ciel=(0.14, 0.14, 0.22), soleil=1.6, echantillons=48)
    rem_o = poser_requiem(objs, linceul_deg=26.0, linceul_ecart=0.0080, couronne_deg=45.0, couronne_av=0.009)
    allumer_ame(0.88)
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu_eveille.png"), echantillons=48)
    rem_o()
    allumer_ame(0.32)
    B["rendu_planche_mecanique"](objs, REN, echantillons=20)
    rendu_vitrine_rq(objs, REN, "vitrine", ["hero", "profil", "detail"], echantillons=64, ouvert=False)
    rendu_vitrine_rq(objs, REN, "vitrine_eveille", ["hero"], echantillons=64, ouvert=True)
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write(RAPPORT + "\n".join(ETUDE) + "\n")
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche_json(), f, ensure_ascii=False, indent=2)
    print("REQUIEM SHERIFF V2 TERMINÉ en %.1f s -> %s" % (time.time() - T0, D))
