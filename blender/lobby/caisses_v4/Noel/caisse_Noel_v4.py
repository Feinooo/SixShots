# -*- coding: utf-8 -*-
"""
SIXSHOT REVOLVERS -- CHRISTMAS CRATE v4 (Id « Noel »), mission LOBBY v4 (2026-12-12, nuit).
Contrat : docs/lobby_v4/CONTRAT_CAISSES_V4.md (+ docs/lobby_v3/CONTRAT_CAISSES_V3.md pour les conventions) ;
règles Blender : docs/lobby_v2/REGLES_BLENDER.md. Ce script est la copie de caisse_Noel_v3.py qui évolue.

MÊME MODÈLE que la v3 (même silhouette, même gabarit, mêmes pièces nommées, même charnière, mêmes marqueurs) : coffret
de Noël royal, socle vert sapin et or sur pieds boules, coffret en laque rouge à filigrane d'or (flocons + émeraudes),
couvercle coiffé de 4 coussins de neige + glaçons, ruban en croix doré, gros noeud doré avec un flocon de glace qui
tourne (Anim_Flocon_C + Neon_Coeur_C), houx + 2 grelots qui se balancent, étoile-fermoir à coeur de rubis (Serrure).
CE QUE LA v4 POUSSE (beauté pure, finition, éclat, vie) :
  * NETTETÉ : atlas refait (chaque zone dépliée à part, densité voulue par zone, îles en anneau coupées) : les
    panneaux passent de 63 à ~117 px/stud (le filigrane ne bave plus en gros plan), le noeud de 55 à ~85 ;
  * matières : noeud en or SATINÉ (liserés, reflet central, intérieur ambre, boucles pincées ; attribut « Peinture »
    cuit puis retiré), coeur du noeud plissé, contour sombre autour du filigrane des panneaux, halo chaud sous le
    liseré lumineux, neige pailletée (plus de points bleus « sales »), houx verni à nervures (vraie nervure en
    géométrie), baies à calice, grelots nets (ceinture + fente à trous) ;
  * détails : rang de perles d'or serti sur la jupe du couvercle, glaçons aussi à l'ARRIÈRE (la caisse tourne au
    lobby), boucles du noeud plus lisses (34 / 24 segments), grelots à 12 côtés ;
  * éclat : Marqueur_Eclat_7_C (pointe d'un glaçon) ; vie : flocon qui tourne « à la brise » (rotation + oscillation
    qui s'ajoutent), grelots qui balancent + frissonnent (deux oscillations qui s'ajoutent) ;
  * budget : marqueurs en tétraèdres (4 triangles au lieu de 12), perles des pilastres en calottes.
Atlas : la caisse est coupée en deux (x >= 0) pour les UV puis recopiée en miroir (texels partagés) ;
la cuisson se fait SANS marge (en multi-objets, la marge d'un objet écrase les îlots des autres) puis on dilate.

UN script, deux façons de le lancer :
  * EN DIRECT dans le Blender du user (scène CV4_Noel, préfixe CV4_Noel_, la scène affichée ne change pas) :
      p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\lobby\\caisses_v4\\Noel\\caisse_Noel_v4.py"
      G = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)
      G["etape"]("depart") ; G["etape"]("socle") ; ... ; G["etape"]("assembler")   (voir ETAPES)
      G["importer_final"]()      # remplace l'aperçu par le modèle texturé fait en arrière-plan
  * EN ARRIÈRE-PLAN (headless) : tout (construction, UV, cuisson, peinture, FBX, fiche, rendus, icône) :
      "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce script> -- [options]
      options : --geo (construction + compte seulement ; --bilan : triangles par sous-pièce), --bilan-uv (atlas par
                zone, puis stop), --rapide (rendus d'essai), --sans-rendus, --sans-fbx, --sortie <dossier des rendus>,
                --debug (garde les cartes cuites dans %TEMP%\\cv4_noel_travail), --repeindre (repart des cartes
                cuites gardées par --debug : peinture + rendus, sans recuire),
                --rendus vitrine,sombre,ouverte,gros_plan,lobby,icone,comparaison,dos (sélection)

Unités : 1 unité Blender = 1 stud. Avant de la caisse = -Y, haut = +Z ; Roblox (x, y, z) = Blender (x, z, -y).
"""
import bpy
import bmesh
import math
import os
import sys
import json
import time
import random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

ID = "Noel"
NOM = "CV4_Noel"
PFX = "CV4_Noel_"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v4\Noel"
V3_DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v3\Noel"
V3_VITRINE = os.path.join(V3_DOSSIER, "rendus", "vitrine.png")
TRAVAIL = os.path.join(os.environ.get("TEMP", DOSSIER), "cv4_noel_travail")
BLEND_FINAL = os.path.join(TRAVAIL, "CV4_Noel_final.blend")
RES = 1024
ECH = 12.0                       # cartes de position cuites : [-6, 6] studs -> [0, 1]
DIRECT = (__name__ == "direct")
ARGS = sys.argv[sys.argv.index("--") + 1:] if ("--" in sys.argv and not DIRECT) else []
RAPIDE = "--rapide" in ARGS
SORTIE_RENDUS = ARGS[ARGS.index("--sortie") + 1] if "--sortie" in ARGS else os.path.join(DOSSIER, "rendus")
ENCRE = (30, 22, 34)

# ----------------------------------------------------------------------------------------------- DIMENSIONS
XB, YB, RB = 2.15, 1.60, 0.24            # coffret (demi-largeur, demi-profondeur, rayon des coins)
ZB0, ZB1, TB = 0.46, 2.62, 0.16          # bas / haut du coffret, épaisseur des parois
XL, YL, RL = 2.27, 1.72, 0.30            # couvercle
ZL0, ZL1, TL, TLH = 2.28, 2.98, 0.08, 0.14
BIS_L = 0.085                            # arrondi du bord haut du couvercle
RUB, EPR = 0.28, 0.04                    # ruban : demi-largeur, épaisseur
KN = Vector((0.0, -0.02, 3.30))          # centre du noeud
FLOCON_C = Vector((0.0, -0.49, 3.72))    # centre du flocon de glace (pivot de l'animation)
FLOCON_R = 0.6
GRELOT_R = 0.17
# v3 : brin de houx un peu plus au bord et 3e feuille tournée, grelot un peu plus en avant : le grelot peut se
# balancer sans toucher le houx, et le flocon qui tourne ne frôle plus le grelot (v2 : (-0.9, -0.82) / 250° / (0.28, 0.19))
HOUX_C = Vector((-1.0, -0.86, 0.0))       # centre du brin de houx de gauche
HOUX_ANGLES = (95, 175, 225)              # orientation des 3 feuilles
GRELOT_D = (0.36, 0.16, 0.0)              # grelot : décalage depuis le brin de houx (côté gauche)
PROFIL_GRELOT = [(0.0, -GRELOT_R), (GRELOT_R * 0.55, -GRELOT_R * 0.84), (GRELOT_R * 0.9, -GRELOT_R * 0.42),
                 (GRELOT_R, 0.0), (GRELOT_R * 0.88, GRELOT_R * 0.48), (GRELOT_R * 0.5, GRELOT_R * 0.88),
                 (GRELOT_R * 0.3, GRELOT_R * 1.02), (GRELOT_R * 0.3, GRELOT_R * 1.2), (GRELOT_R * 0.16, GRELOT_R * 1.32),
                 (0.0, GRELOT_R * 1.34)]
ETOILE_C = Vector((0.0, -YL - EPR * 1.7 - 0.075, ZL0 + 0.01))   # étoile-fermoir (Serrure)
Z_FOND = ZB0 + 0.16                      # fond intérieur
CHARNIERE_A = (1.6, YL + 0.03, ZL0)
CHARNIERE_B = (-1.6, YL + 0.03, ZL0)

SUIT = {"Neon_Fente": "Corps", "Neon_Interieur": "Corps", "Neon_Socle": "Corps",
        "Neon_Coeur_C": "Couvercle", "Anim_Flocon_C": "Couvercle", "Anim_Grelot_G_C": "Couvercle",
        "Anim_Grelot_D_C": "Couvercle"}
TEXTUREES = ("Corps", "Couvercle", "Serrure", "Anim_Flocon_C", "Anim_Grelot_G_C", "Anim_Grelot_D_C")

# v3 : gemmes au coeur des flocons des panneaux (centre des panneaux peints, voir motif_panneaux)
PAN_U0 = RUB + 0.17                                     # bord intérieur des panneaux (à côté du ruban)
PAN_U1_Y = XB - RB - 0.27                               # bord extérieur, faces avant/arrière
PAN_U1_X = YB - RB - 0.27                               # bord extérieur, flancs
PAN_ZC = (ZB0 + 0.2 + ZL0 - 0.17) / 2                   # milieu en hauteur
GEMME_R_Y, GEMME_R_X = 0.115, 0.085                     # rayon des gemmes (avant/arrière, flancs)
PERLES_Z = (0.78, 1.36, 1.94)                           # perles d'or sur les pilastres
GRELOT_BASCULE = 11.0                                   # balancement des grelots en attente (degrés, +/-)
GRELOT_FRISSON = 3.5                                    # v4 : + petit frisson rapide (s'ajoute : 14,5° au plus)
FLOCON_RAFALE = 28.0                                    # v4 : oscillation qui s'ajoute à la rotation du flocon

# couleurs (sRGB 0-255)
ROUGE = (206, 8, 34)
ROUGE_SOMBRE = (96, 0, 16)
ROUGE_CLAIR = (255, 100, 104)
OR = (255, 196, 48)
OR_OMBRE = (232, 138, 18)
OR_ECLAT = (255, 248, 206)
NEIGE = (250, 253, 255)
NEIGE_OMBRE = (132, 178, 250)
GLACE = (128, 212, 255)
VERT_HOUX = (20, 156, 64)
VERT_VELOURS = (16, 120, 64)
ACCENT = (255, 196, 70)                  # couleur des néons pour les rendus (le jeu choisit la sienne)
RARETE_RENDU = (255, 165, 40)            # LEGENDARY : couleur des néons du rendu « ouverte »


# =====================================================================================================  OUTILS
def lin(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def c01(c):
    return np.array(c[:3], np.float32) / 255.0


INFOS = {}       # v3 : résultats des vérifications (pour la fiche)
BILAN = {}       # v4 : (étape, pièce, zone) -> triangles (bilan du budget, option --bilan)
ETAPE_EN_COURS = ["depart"]
PIECES = {}      # pièce -> [objets temporaires]
ZID = {}         # zone -> id (1..)
MAT_ZONE = {}    # nom du matériau -> zone

APERCU = {       # zone -> (couleur, rugosité, métal) pour l'aperçu en direct
    "Laque": (ROUGE, 0.22, 0.0), "Laque_C": (ROUGE, 0.22, 0.0), "Dessous": (ROUGE_SOMBRE, 0.7, 0.0),
    "Dessous_C": (ROUGE_SOMBRE, 0.6, 0.0), "Or": (OR, 0.3, 0.3), "Or_C": (OR, 0.3, 0.3),
    "Ruban": (OR, 0.32, 0.3), "Ruban_C": (OR, 0.32, 0.3), "Noeud": (OR, 0.28, 0.3), "Etoile": (OR, 0.25, 0.3), "Grelot": (OR, 0.25, 0.3),
    "Pan": (OR, 0.28, 0.3), "Coeur_Noeud": ((240, 170, 36), 0.3, 0.3),
    "Rubis": ((220, 20, 50), 0.05, 0.0), "Neige": (NEIGE, 0.5, 0.0), "Glace": (GLACE, 0.08, 0.0),
    "Gemme": ((90, 200, 255), 0.05, 0.0), "Houx": (VERT_HOUX, 0.35, 0.0), "Baie": ((228, 20, 40), 0.2, 0.0),
    "Velours": (VERT_VELOURS, 0.85, 0.0), "Velours_C": (VERT_VELOURS, 0.85, 0.0),
    "Laque_Dessus": (ROUGE, 0.22, 0.0), "Sapin": ((18, 128, 66), 0.22, 0.0), "Perle": (OR, 0.22, 0.3),
    "Emeraude": ((20, 190, 90), 0.05, 0.0),
}


def SC():
    return bpy.data.scenes[NOM]


def COL():
    return bpy.data.collections[NOM]


def preparer_scene():
    if DIRECT:
        sc = bpy.data.scenes.get(NOM) or bpy.data.scenes.new(NOM)
    else:
        sc = bpy.context.scene
        sc.name = NOM
    col = bpy.data.collections.get(NOM) or bpy.data.collections.new(NOM)
    if col.name not in sc.collection.children:
        sc.collection.children.link(col)
    sc.unit_settings.scale_length = 1.0
    return sc


def nettoyer():
    """retire seulement MES objets et datablocks (préfixe CV4_Noel_)"""
    PIECES.clear()
    ZID.clear()
    MAT_ZONE.clear()
    sc = SC()
    for o in list(COL().objects) + list(sc.collection.objects):
        if o.name.startswith(PFX):
            bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras, bpy.data.lights,
                 bpy.data.worlds):
        for x in list(coll):
            if x.name.startswith(PFX) and x.users == 0:
                coll.remove(x)


def evaluer(o):
    """applique les modificateurs de o (depsgraph de MA scène, même si elle n'est pas affichée)"""
    sc = SC()
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    vieux = o.data
    nom = vieux.name
    o.modifiers.clear()
    o.data = me
    bpy.data.meshes.remove(vieux)
    me.name = nom


def mat_zone(z):
    nom = PFX + "Z_" + z
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        if z.startswith("Neon_"):
            c = lin(ACCENT)
            b.inputs["Base Color"].default_value = c
            b.inputs["Emission Color"].default_value = c
            b.inputs["Emission Strength"].default_value = 4.0
        else:
            col, r, mt = APERCU.get(z, ((255, 0, 255), 0.5, 0.0))
            b.inputs["Base Color"].default_value = lin(col)
            b.inputs["Roughness"].default_value = r
            b.inputs["Metallic"].default_value = mt
            m.diffuse_color = lin(col)
    if z not in ZID:
        ZID[z] = len(ZID) + 1
    MAT_ZONE[m.name] = z
    return m


# ------------------------------------------------------------------------------------------- géométrie (bmesh)
def _pt(p, a, axe):
    if axe == "z":
        return (p[0], p[1], a)
    if axe == "x":
        return (a, p[0], p[1])
    return (p[0], a, p[1])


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
    """décale une polyligne ouverte de t vers sa gauche"""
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


def rrect(X, Y, r, n=4):
    """rectangle à coins arrondis (CCW), centré"""
    return rrect_xy(-X, X, -Y, Y, (r, r, r, r), n)


def rrect_xy(x0, x1, y0, y1, rs, n=4):
    """rectangle [x0,x1]x[y0,y1] à coins arrondis ; rs = rayons (bas-droite, haut-droite, haut-gauche, bas-gauche)"""
    pts = []
    coins = ((x1 - rs[0], y0 + rs[0], -90, rs[0]), (x1 - rs[1], y1 - rs[1], 0, rs[1]),
             (x0 + rs[2], y1 - rs[2], 90, rs[2]), (x0 + rs[3], y0 + rs[3], 180, rs[3]))
    for cx, cy, a0, r in coins:
        if r <= 1e-6:
            pts.append((cx, cy))
            continue
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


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
    """coffret ouvert : murs extérieurs + fond + rebord (l'intérieur : bm_cuve)"""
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


def bm_perle(c, r, d, u=8, v=4):
    """v4 : demi-perle (calotte) : sphère dont le pôle regarde d, sans la moitié arrière (plantée dans la pièce)"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    rot = Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot, verts=bm.verts)
    dn = Vector(d).normalized()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median() - Vector(c)).dot(dn) < -0.1 * r],
                     context="FACES")
    return bm


def couche_peinture(bm):
    """v4 : attribut « Peinture » (couleur flottante par sommet) cuit dans une carte à part : il donne à la peinture
    des coordonnées propres à la pièce (travers / long d'un ruban, côté intérieur / extérieur d'une boucle, nervure
    d'une feuille). Retiré avant l'export."""
    return bm.verts.layers.float_color.get("Peinture") or bm.verts.layers.float_color.new("Peinture")


def bm_tour(profil, n=16, c=(0, 0, 0), M=None):
    """volume de révolution autour de Z : profil = [(r, z)] de bas en haut (r = 0 aux pôles)"""
    bm = bmesh.new()
    anneaux = []
    for r, z in profil:
        if r < 1e-6:
            anneaux.append([bm.verts.new((0, 0, z))])
        else:
            anneaux.append([bm.verts.new((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z))
                            for k in range(n)])
    for a, b in zip(anneaux[:-1], anneaux[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(n):
                bm.faces.new((a[0], b[k], b[(k + 1) % n]))
        elif len(b) == 1:
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[0]))
        else:
            for k in range(n):
                bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if len(anneaux[0]) > 1:
        bm.faces.new(list(reversed(anneaux[0])))
    if len(anneaux[-1]) > 1:
        bm.faces.new(anneaux[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    T = Matrix.Translation(Vector(c)) @ (M if M is not None else Matrix.Identity(4))
    bmesh.ops.transform(bm, matrix=T, verts=bm.verts)
    return bm


def bm_tore(c, axe, R, r, n=16, m=8):
    bm = bmesh.new()
    a = Vector(axe).normalized()
    t1 = a.orthogonal().normalized()
    t2 = a.cross(t1)
    anneaux = []
    for i in range(n):
        th = 2 * math.pi * i / n
        d = t1 * math.cos(th) + t2 * math.sin(th)
        anneaux.append([bm.verts.new(Vector(c) + d * (R + r * math.cos(2 * math.pi * k / m)) +
                                     a * (r * math.sin(2 * math.pi * k / m))) for k in range(m)])
    for i in range(n):
        A, B = anneaux[i], anneaux[(i + 1) % n]
        for k in range(m):
            bm.faces.new((A[k], A[(k + 1) % m], B[(k + 1) % m], B[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_gemme(c, axe, r, h_haut, h_bas, n=8, table=0.58):
    a = Vector(axe).normalized()
    t1 = a.orthogonal().normalized()
    t2 = a.cross(t1)
    bm = bmesh.new()
    C = Vector(c)
    tb = [bm.verts.new(C + a * h_haut + (t1 * math.cos(2 * math.pi * (i + 0.5) / n) +
                                         t2 * math.sin(2 * math.pi * (i + 0.5) / n)) * r * table) for i in range(n)]
    rond = [bm.verts.new(C + (t1 * math.cos(2 * math.pi * i / n) + t2 * math.sin(2 * math.pi * i / n)) * r)
            for i in range(n)]
    pointe = bm.verts.new(C - a * h_bas)
    bm.faces.new(tb)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rond[i], rond[j], tb[i]))
        bm.faces.new((tb[i], rond[j], tb[j]))
        bm.faces.new((rond[j], rond[i], pointe))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_ruban(pts, ups, largeurs, ep, ferme=False, encoche=0.0, milieu=True, peint=False):
    """ruban épais à bords arrondis (section à 10 sommets) balayé le long de pts ; ups = direction de la largeur ;
    encoche = queue d'aronde au dernier point ; v4 peint=True : attribut Peinture = (travers 0..1, long 0..1,
    côté : 1 = face extérieure de la boucle / face du dessus du pan, 0 = face intérieure)"""
    bm = bmesh.new()
    n = len(pts)
    lay = couche_peinture(bm) if peint else None
    centre = sum(pts, Vector()) / n
    anneaux = []
    for i in range(n):
        if ferme:
            t = pts[(i + 1) % n] - pts[i - 1]
        else:
            t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        t = t.normalized()
        w = (ups[i] - t * ups[i].dot(t)).normalized()
        nr = t.cross(w).normalized()
        hw = largeurs[i] / 2
        he = ep / 2
        c = min(he * 0.85, hw * 0.3)
        rec = encoche if (not ferme and i == n - 1) else 0.0
        sec = [(hw - c, he), (0, he), (-(hw - c), he), (-hw, he - c), (-hw, -(he - c)), (-(hw - c), -he),
               (0, -he), (hw - c, -he), (hw, -(he - c)), (hw, he - c)]
        if not milieu:
            sec = [q for k, q in enumerate(sec) if k not in (1, 6)]
        if ferme:
            dehors = pts[i] - centre                        # boucle : vers l'extérieur
        else:
            dehors = Vector((0.7 * (1 if pts[i].x >= 0 else -1), 0.0, 0.7))   # pan : vers le haut et le dehors
        sg = 1.0 if nr.dot(dehors) >= 0 else -1.0
        anneau = []
        for k, (a, b) in enumerate(sec):
            p = pts[i] + w * a + nr * b
            if milieu and k in (1, 6):
                p = p - t * rec
            v = bm.verts.new(p)
            if lay is not None:
                v[lay] = (min(1.0, max(0.0, a / (2 * hw) + 0.5)), i / (n if ferme else max(1, n - 1)),
                          1.0 if b * sg > 0 else 0.0, 1.0)
            anneau.append(v)
        anneaux.append(anneau)
    m = n if ferme else n - 1
    ns = len(anneaux[0])
    for i in range(m):
        a, b = anneaux[i], anneaux[(i + 1) % n]
        for k in range(ns):
            bm.faces.new((a[k], a[(k + 1) % ns], b[(k + 1) % ns], b[k]))
    if not ferme:
        for an, inv in ((anneaux[0], True), (anneaux[-1], False)):
            moit = [[an[0], an[1], an[6], an[7], an[8], an[9]], [an[1], an[2], an[3], an[4], an[5], an[6]]]
            for f in moit:
                bm.faces.new(list(reversed(f)) if inv else f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_etoile3d(C, R, ri, t, h, branches=5):
    """étoile à facettes dans le plan XZ (face avant vers -Y), pointe vers +Z"""
    bm = bmesh.new()
    pts = []
    for k in range(2 * branches):
        a = math.pi / 2 + k * math.pi / branches
        r = R if k % 2 == 0 else ri
        pts.append((r * math.cos(a), r * math.sin(a)))
    av = [bm.verts.new(C + Vector((x, -t / 2, z))) for x, z in pts]
    ar = [bm.verts.new(C + Vector((x, t / 2, z))) for x, z in pts]
    ca = bm.verts.new(C + Vector((0, -t / 2 - h, 0)))
    cr = bm.verts.new(C + Vector((0, t / 2 + h, 0)))
    n = len(pts)
    for k in range(n):
        j = (k + 1) % n
        bm.faces.new((ca, av[j], av[k]))
        bm.faces.new((cr, ar[k], ar[j]))
        bm.faces.new((av[k], av[j], ar[j], ar[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def chanfreiner(bm, filtre, largeur, seg=1, profil=0.5):
    ed = [e for e in bm.edges if filtre(e)]
    if ed:
        bmesh.ops.bevel(bm, geom=ed, offset=largeur, offset_type="OFFSET", segments=seg, profile=profil,
                        affect="EDGES", clamp_overlap=True)
    return bm


def transformer(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    return bm


def joindre_bm(*bms):
    me = bpy.data.meshes.new(PFX + "tmpjoin")
    out = bmesh.new()
    for b in bms:
        b.to_mesh(me)
        out.from_mesh(me)
        b.free()
    bpy.data.meshes.remove(me)
    return out


# ------------------------------------------------------------------------------------- pièces + modificateurs
def ajouter(piece, bm, zone, biseau=0.0, seg=2, angle=35, zones_faces=None, lisse=True, prof=0.5):
    """crée une partie (objet temporaire, visible en direct) de la pièce « piece », biseau appliqué."""
    zs = [zone]
    if zones_faces:
        caches = []
        for f in bm.faces:
            z = zones_faces(f)
            if z == "Cache":
                caches.append(f)
                continue
            if z and z not in zs:
                zs.append(z)
            f.material_index = zs.index(z) if z else 0
        if caches:
            bmesh.ops.delete(bm, geom=caches, context="FACES")
    for f in bm.faces:
        f.smooth = lisse
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < math.radians(angle)
        else:
            e.smooth = False
    me = bpy.data.meshes.new(PFX + "tmp_" + piece)
    bm.to_mesh(me)
    bm.free()
    for z in zs:
        me.materials.append(mat_zone(z))
    o = bpy.data.objects.new(PFX + "tmp_" + piece, me)
    COL().objects.link(o)
    if biseau > 0:
        b = o.modifiers.new("Biseau", "BEVEL")
        b.width = biseau
        b.segments = seg
        b.profile = prof
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(angle)
        b.use_clamp_overlap = True
        b.harden_normals = False
        evaluer(o)
    cle = (ETAPE_EN_COURS[0], piece, zone)
    BILAN[cle] = BILAN.get(cle, 0) + triangles(o)
    PIECES.setdefault(piece, []).append(o)
    return o


def assembler():
    """joint les parties de chaque pièce (bmesh, sans opérateur), puis normales pondérées"""
    objs = {}
    for piece, lst in list(PIECES.items()):
        mats = []
        bm = bmesh.new()
        for o in lst:
            me = o.data
            remap = []
            for m in me.materials:
                if m not in mats:
                    mats.append(m)
                remap.append(mats.index(m))
            n0 = len(bm.faces)
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            for f in bm.faces[n0:]:
                f.material_index = remap[f.material_index] if remap else 0
        for o in lst:
            me = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.meshes.remove(me)
        nom = PFX + piece
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(nom, me)
        COL().objects.link(ob)
        if not piece.startswith("Neon_"):
            w = ob.modifiers.new("Normales", "WEIGHTED_NORMAL")
            w.keep_sharp = True
            w.mode = "FACE_AREA"
            evaluer(ob)
        objs[piece] = ob
    PIECES.clear()
    return objs


def objets_finaux():
    objs = {}
    for o in COL().objects:
        if o.name.startswith(PFX) and not o.name.startswith(PFX + "tmp"):
            objs[o.name[len(PFX):]] = o
    return objs


def marqueur(nom, pos):
    """v4 : tétraèdre régulier (4 triangles au lieu des 12 d'un cube) : le centre de sa boîte englobante (ce que
    Roblox appelle Position) ET la moyenne de ses sommets tombent exactement sur pos ; boîte de 0,1 stud comme avant"""
    bm = bmesh.new()
    P = Vector(pos)
    vs = [bm.verts.new(P + Vector(p) * 0.05) for p in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]
    for f in ((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(PFX + nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_zone("Marqueur"))
    o = bpy.data.objects.new(PFX + nom, me)
    COL().objects.link(o)
    o.hide_render = True
    return o


def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# =====================================================================================================  LA CAISSE
def miroirs4():
    return ((1, 1), (-1, 1), (1, -1), (-1, -1))


def trouer_dessus(bm, marge):
    """retire le milieu de la face du dessus (caché sous la pièce posée dessus) : on garde un anneau"""
    haut = max(bm.faces, key=lambda f: f.calc_center_median().z if f.normal.z > 0.9 else -9)
    r = bmesh.ops.inset_individual(bm, faces=[haut], thickness=marge, use_even_offset=True)
    bmesh.ops.delete(bm, geom=[haut], context="FACES")
    return bm


def etape_socle():
    """pieds boules + socle doré à deux gradins"""
    pied = [(0.0, 0.0), (0.11, 0.006), (0.19, 0.04), (0.235, 0.1), (0.245, 0.15), (0.225, 0.2), (0.17, 0.24),
            (0.0, 0.25)]
    for sx, sy in miroirs4():
        ajouter("Corps", bm_tour(pied, 9, (sx * 2.0, sy * 1.45, 0.0)), "Or", 0.0, angle=50,
                zones_faces=lambda f: "Cache" if f.calc_center_median().z > 0.2 else None)

    def dessous(f):
        return "Dessous" if f.normal.z < -0.9 else None

    def cache_dessous(f):
        return "Cache" if f.normal.z < -0.9 else None
    prof_socle = rrect(2.40, 1.85, 0.40, 4)
    ajouter("Corps", trouer_dessus(bm_prisme(prof_socle, 0.17, 0.33), 0.2), "Sapin", 0.065, 2,
            zones_faces=dessous)
    ajouter("Corps", trouer_dessus(bm_prisme(rrect(2.27, 1.72, 0.32, 4), 0.33, ZB0), 0.22), "Or", 0.04, 2,
            zones_faces=cache_dessous)
    # v3 : liseré lumineux tout autour du socle vert (le jeu l'allume : la caisse « flotte » sur une ligne de lumière)
    ajouter("Neon_Socle", bm_anneau(inset(prof_socle, -0.014), inset(prof_socle, 0.01), 0.226, 0.274),
            "Neon_Socle", 0, lisse=False)


def etape_corps():
    """coffret en laque rouge (creux), rubans verticaux, liseré lumineux, intérieur en velours"""
    prof = rrect(XB, YB, RB, 4)

    ajouter("Corps", bm_coque(prof, ZB0, ZB1, TB), "Laque", 0.035, 2,
            zones_faces=lambda f: "Cache" if f.normal.z < -0.9 else None)
    inner = inset(prof, TB)
    ajouter("Corps", bm_cuve(inner, Z_FOND, ZB1, fond=False), "Velours", 0.0)
    ajouter("Neon_Interieur", bm_prisme(inner, Z_FOND - 0.04, Z_FOND, "z"), "Neon_Interieur", 0, lisse=False)
    for sy in (-1, 1):
        y0, y1 = sorted((sy * (YB - 0.02), sy * (YB + 0.05)))
        ajouter("Corps", bm_boite(-RUB, RUB, y0, y1, ZB0, ZL0 - 0.008), "Ruban", 0.014, 1)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * (XB - 0.02), sx * (XB + 0.05)))
        ajouter("Corps", bm_boite(x0, x1, -RUB, RUB, ZB0, ZL0 - 0.008), "Ruban", 0.014, 1)
    # cornières dorées sur les 4 arêtes verticales (coffret à bijoux)
    for sx, sy in miroirs4():
        cx, cy = XB - RB, YB - RB
        L = 0.16
        ext, intr = [], []
        ro, ri = RB + 0.055, RB - 0.03
        ext.append((XB + 0.055, cy - L))
        intr.append((XB - 0.03, cy - L))
        for k in range(5):
            a = math.radians(90 * k / 4)
            ext.append((cx + ro * math.cos(a), cy + ro * math.sin(a)))
            intr.append((cx + ri * math.cos(a), cy + ri * math.sin(a)))
        ext.append((cx - L, YB + 0.055))
        intr.append((cx - L, YB - 0.03))
        poly = ext + intr[::-1]
        poly = [(sx * x, sy * y) for x, y in poly]
        if sx * sy < 0:
            poly = poly[::-1]
        ajouter("Corps", bm_prisme(poly, ZB0, ZL0 - 0.115, "z"), "Or", 0.022, 1)
        # v3 : 3 perles d'or sur l'arrondi du pilastre (côté visible à 45°) ; v4 : pôle tourné vers l'extérieur,
        # seule la calotte visible est gardée (24 triangles au lieu de 52, contour rond vu de face)
        ux, uy = sx * math.cos(math.radians(45)), sy * math.sin(math.radians(45))
        for zp in PERLES_Z:
            c = Vector((sx * cx + ux * (ro - 0.012), sy * cy + uy * (ro - 0.012), zp))
            ajouter("Corps", bm_perle(c, 0.064, Vector((ux, uy, 0))), "Perle", 0.0, angle=60)
    # v3 : émeraudes taillées au coeur des flocons des panneaux (peintes : elles restent belles dans le menu, où un
    # néon serait un disque plat), serties d'or (serti peint dans motif_panneaux)
    for sx in (-1, 1):
        for sy in (-1, 1):
            uc = (PAN_U0 + PAN_U1_Y) / 2
            ajouter("Corps", bm_gemme((sx * uc, sy * (YB + 0.006), PAN_ZC), (0, sy, 0), GEMME_R_Y, 0.06, 0.05,
                                      8, 0.52), "Emeraude", 0.0, angle=5)
            uc = (PAN_U0 + PAN_U1_X) / 2
            ajouter("Corps", bm_gemme((sx * (XB + 0.006), sy * uc, PAN_ZC), (sx, 0, 0), GEMME_R_X, 0.045, 0.04,
                                      8, 0.52), "Emeraude", 0.0, angle=5)
    # liseré lumineux : la lumière « fuit » sous le couvercle
    ajouter("Neon_Fente", bm_anneau(inset(prof, -0.066), inset(prof, 0.02), ZL0 - 0.095, ZL0 - 0.012),
            "Neon_Fente", 0, lisse=False)


def profil_ruban(L, Z0, Z1, r, n=4):
    """polyligne (s, z) qui suit le couvercle : flanc -L, dessus, flanc +L (coins arrondis r)"""
    pts = [(-L, Z0), (-L, Z1 - r)]
    for k in range(1, n):
        a = math.radians(180 - 90 * k / n)
        pts.append((-L + r + r * math.cos(a), Z1 - r + r * math.sin(a)))
    pts += [(-L + r, Z1), (L - r, Z1)]
    for k in range(1, n):
        a = math.radians(90 - 90 * k / n)
        pts.append((L - r + r * math.cos(a), Z1 - r + r * math.sin(a)))
    pts += [(L, Z1 - r), (L, Z0)]
    return pts


def etape_couvercle():
    """couvercle « boîte à chapeau » en laque, intérieur velours, ruban en croix"""
    prof = rrect(XL, YL, RL, 4)
    bm = bm_couvercle_creux(prof, ZL0, ZL1, TL, TLH)
    ext = set((round(x, 5), round(y, 5)) for x, y in prof)

    def est_ext(v):
        return (round(v.co.x, 5), round(v.co.y, 5)) in ext

    chanfreiner(bm, lambda e: all(est_ext(v) and abs(v.co.z - ZL1) < 1e-5 for v in e.verts), BIS_L, 3)
    bm.edges.ensure_lookup_table()
    chanfreiner(bm, lambda e: all(abs(v.co.z - ZL0) < 1e-5 for v in e.verts) and len(e.link_faces) == 2
                and e.calc_face_angle(0) > 1.2, 0.018, 1)

    def zones(f):
        c = f.calc_center_median()
        if c.z < ZL0 + 0.004 and f.normal.z < -0.9:
            return "Dessous_C"
        if c.z > ZL1 - 0.01 and f.normal.z > 0.95:
            return "Laque_Dessus"
        radial = Vector((c.x, c.y, 0))
        if (f.normal.z < -0.5 and c.z > ZL0 + 0.01) or (radial.length > 1e-6 and f.normal.dot(radial) < -0.3 * radial.length
                                                        and abs(f.normal.z) < 0.5):
            return "Velours_C"
        return None
    ajouter("Couvercle", bm, "Laque_C", 0.0, angle=35, zones_faces=zones)
    # ruban en croix (suit l'arrondi du bord)
    base = profil_ruban(XL - 0.004, ZL0, ZL1 - 0.004, BIS_L)
    ajouter("Couvercle", bm_bande(decaler_ligne(base, EPR), base, -RUB, RUB, "y"), "Ruban_C", 0.012, 1)
    base = profil_ruban(YL - 0.004, ZL0, ZL1 - 0.004, BIS_L)
    ajouter("Couvercle", bm_bande(decaler_ligne(base, EPR * 1.7), base, -RUB + 0.004, RUB - 0.004, "x"), "Ruban_C",
            0.012, 1)


def gouttes_neige(rng):
    """coussins de neige (un par quart, entre les rubans) + bourrelet le long du bord + coulures"""
    parts = []
    x0, x1 = RUB + 0.07, XL + 0.05
    y0, y1 = RUB + 0.07, YL + 0.05
    gl = []                                       # (x, y, z_bas, r) des coulures (pour les glaçons)
    var = {sy: [(rng.uniform(-0.07, 0.07), rng.uniform(0.85, 1.15)) for _ in range(8)] for sy in (-1, 1)}
    for sx, sy in miroirs4():
        prof = rrect_xy(x0, x1, y0, y1, (0.14, RL + 0.05, 0.14, 0.14), 4)
        prof = [(sx * x, sy * y) for x, y in prof]
        if sx * sy < 0:
            prof = prof[::-1]
        bm = bm_prisme(prof, ZL1 - 0.05, ZL1 + 0.17, "z")
        chanfreiner(bm, lambda e: all(v.co.z > ZL1 + 0.1 for v in e.verts), 0.12, 2)
        parts.append(bm)
        # chemin du bourrelet : bord avant/arrière, coin arrondi, flanc
        chemin = []
        xa = XL - RL
        ya = YL - RL
        for x in np.linspace(x0 + 0.06, xa, 9):
            chemin.append((x, YL + 0.03))
        for k in range(1, 6):
            a = math.radians(90 - 90 * k / 6)
            chemin.append((xa + (RL + 0.03) * math.cos(a), ya + (RL + 0.03) * math.sin(a)))
        for y in np.linspace(ya, y0 + 0.06, 7)[1:]:
            chemin.append((XL + 0.03, y))
        for x, y in chemin:
            parts.append(bm_sphere((sx * x, sy * y, ZL1 - 0.015), 0.085, 8, 6))
        # coulures : le long du bord avant/arrière (|y| = YL) puis du flanc (|x| = XL)
        long_bord = [(0.64, 0.34, 0.11), (1.12, 0.19, 0.095), (1.58, 0.42, 0.12)]
        long_flanc = [(0.66, 0.25, 0.1), (1.12, 0.40, 0.115)]
        vv = iter(var[sy])
        for (a, L, r) in long_bord:
            da, dl = next(vv)
            a += da
            L *= dl
            cx, cy = sx * a, sy * (YL + r * 0.42)
            gl.append((cx, cy, ZL1 - 0.06 - L, r, "y", sy))
        for (a, L, r) in long_flanc:
            da, dl = next(vv)
            a += da * 0.8
            L *= dl
            cx, cy = sx * (XL + r * 0.42), sy * a
            gl.append((cx, cy, ZL1 - 0.06 - L, r, "x", sx))
    for cx, cy, zb, r, _, _ in gl:
        zt = ZL1 - 0.01
        parts.append(bm_cyl((cx, cy, (zt + zb + r) / 2), (0, 0, 1), r * 0.72, zt - (zb + r), 10, r2=r * 0.95))
        parts.append(bm_sphere((cx, cy, zb + r), r * 1.06, 10, 7))
    return parts, gl


def bosse_neige(x, y):
    """surélévation des coussins de neige (bombés au centre de chaque quart)"""
    x0, x1 = RUB + 0.07, XL + 0.05
    y0, y1 = RUB + 0.07, YL + 0.05
    fx = math.sin(math.pi * min(1, max(0, (abs(x) - x0) / (x1 - x0))))
    fy = math.sin(math.pi * min(1, max(0, (abs(y) - y0) / (y1 - y0))))
    return 0.17 * (max(0.0, fx) * max(0.0, fy)) ** 0.6


def etape_neige():
    rng = random.Random(12)
    parts, gl = gouttes_neige(rng)
    bm = joindre_bm(*parts)
    me = bpy.data.meshes.new(PFX + "tmp_neige")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_zone("Neige"))
    o = bpy.data.objects.new(PFX + "tmp_Neige", me)
    COL().objects.link(o)
    r = o.modifiers.new("Remesh", "REMESH")
    r.mode = "VOXEL"
    r.voxel_size = 0.02
    r.adaptivity = 0.0
    s = o.modifiers.new("Lisse", "SMOOTH")
    s.factor = 0.75
    s.iterations = 10
    evaluer(o)
    # coussins bombés (le centre de chaque coussin monte un peu)
    me = o.data
    for v in me.vertices:
        if v.co.z > ZL1 + 0.02:
            v.co.z += bosse_neige(v.co.x, v.co.y) * min(1.0, (v.co.z - ZL1 - 0.02) / 0.12)
    n = len(me.polygons)
    d = o.modifiers.new("Decimer", "DECIMATE")
    d.decimate_type = "COLLAPSE"
    d.ratio = min(1.0, 950.0 / max(1, n))        # ~1900 triangles pour toute la neige
    evaluer(o)
    bm = bmesh.new()
    bm.from_mesh(o.data)

    def enfoui(f):
        c = f.calc_center_median()
        if c.z > ZL1 - 0.012:
            return False
        q = (abs(c.x) - XL + RL, abs(c.y) - YL + RL)
        d = math.hypot(max(q[0], 0), max(q[1], 0)) + min(max(q[0], q[1]), 0) - RL
        return d < -0.012
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if enfoui(f)], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    BILAN[("neige", "Couvercle", "Neige")] = triangles(o)
    PIECES.setdefault("Couvercle", []).append(o)
    # glaçons sous les plus longues coulures de l'avant et des flancs ; v4 : la caisse TOURNE sur son socle au lobby,
    # on voit aussi son dos -> un glaçon sous la plus longue coulure arrière de chaque côté (la v3 n'en avait pas)
    dos = [g for g in gl if g[4] == "y" and g[5] > 0 and g[0] > 0]
    dos_long = min(dos, key=lambda g: g[2])[2] if dos else -9
    GLACONS.clear()
    for cx, cy, zb, rr, axe, sg in gl:
        if zb > ZL1 - 0.06 - 0.3:
            continue
        if axe == "y" and sg > 0 and abs(zb - dos_long) > 1e-6:
            continue
        L = 0.2 + 0.12 * ((abs(cx) * 7.3 + cy * 3.1) % 1.0)
        r2 = rr * 0.62
        prof = [(0.0, -L), (r2 * 0.32, -L * 0.72), (r2 * 0.7, -L * 0.35), (r2, 0.0), (r2 * 0.6, 0.04), (0.0, 0.05)]
        ajouter("Couvercle", bm_tour(prof, 7, (cx, cy, zb + 0.03)), "Glace", 0.0, angle=40)
        GLACONS.append((cx, cy, zb + 0.03 - L))


def boucle(K, direction, inclin, L, H, larg, ep, n=24, avance=0.0, kb=1.0):
    u = Vector(direction).normalized()
    z = Vector((0, 0, 1))
    uu = u * math.cos(inclin) + z * math.sin(inclin)
    ww = -u * math.sin(inclin) + z * math.cos(inclin)
    v = u.cross(z).normalized()
    if avance:
        v = (v + Vector((0, 0, avance))).normalized()
    pts, ups, ls = [], [], []
    for i in range(n):
        s = 2 * math.pi * i / n
        x = L * (1 - math.cos(s)) / 2
        y = H * math.sin(s) * (0.55 + 0.45 * (1 - math.cos(s)) / 2) * (1.0 if s <= math.pi else kb)
        pts.append(K + uu * x + ww * y)
        ups.append(v)
        ls.append(larg * (0.40 + 0.60 * math.sin(s / 2)))
    return bm_ruban(pts, ups, ls, ep, ferme=True, milieu=False, peint=True)


def etape_noeud():
    """gros noeud doré : 2 grandes boucles, 2 boucles arrière, 2 pans à queue d'aronde, coeur ;
    v4 : boucles plus lisses (34 / 24 segments au lieu de 28 / 22 : le contour ne fait plus « polygone » en gros plan),
    attribut Peinture pour peindre le satin (liserés, reflet central, intérieur plus profond), coeur à part (plis)"""
    K = KN
    for sx in (-1, 1):
        ajouter("Couvercle", boucle(K + Vector((0, 0.04, 0.0)), (sx, 0.05, 0), math.radians(26), 1.86, 0.98, 0.8,
                                    0.15, 34, kb=0.4), "Noeud", 0.0, angle=40)
        ajouter("Couvercle", boucle(K + Vector((0, 0.12, 0.0)), (sx * 0.62, 0.8, 0), math.radians(36), 1.3, 0.68,
                                    0.62, 0.12, 24, kb=0.4), "Noeud", 0.0, angle=40)
    # pans : sous les grandes boucles, le long du ruban, puis ils pendent sur les flancs du couvercle
    zt = ZL1 - 0.004 + EPR + 0.04
    cx_, cz_, rr = XL - 0.004 - BIS_L, ZL1 - 0.004 - BIS_L, BIS_L + EPR + 0.038
    for sx in (-1, 1):
        pts = [K + Vector((sx * 0.12, 0.02, -0.22)), Vector((sx * 0.6, 0.05, zt + 0.03)),
               Vector((sx * 1.1, 0.07, zt + 0.015)), Vector((sx * 1.6, 0.08, zt + 0.005)),
               Vector((sx * cx_, 0.09, cz_ + rr)),
               Vector((sx * (cx_ + rr * 0.72), 0.095, cz_ + rr * 0.72)),
               Vector((sx * (cx_ + rr), 0.1, cz_)), Vector((sx * (cx_ + rr + 0.01), 0.12, ZL1 - 0.28)),
               Vector((sx * (cx_ + rr + 0.025), 0.16, ZL1 - 0.5))]
        ups = [Vector((0, 1, 0)) for _ in pts]
        ajouter("Couvercle", bm_ruban(pts, ups, [0.3, 0.31, 0.32, 0.33, 0.34, 0.34, 0.35, 0.37, 0.39], 0.075,
                                      encoche=0.14, peint=True), "Pan", 0.0, angle=40)
    bm = bm_boite(K.x - 0.36, K.x + 0.36, K.y - 0.3, K.y + 0.28, K.z - 0.27, K.z + 0.29)
    ajouter("Couvercle", bm, "Coeur_Noeud", 0.15, 3)


def bm_barre(a, b, larg, ep, p0=0.18, p1=0.3):
    """cristal allongé de a à b (plan XZ, épaisseur selon Y) : section en losange, pointes aux deux bouts"""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    L = (b - a).length
    nv = Vector((0, -1, 0))
    s = t.cross(nv).normalized()
    bm = bmesh.new()
    va, vb = bm.verts.new(a), bm.verts.new(b)
    anneaux = []
    for f in (p0, 1 - p1):
        c = a + t * L * f
        anneaux.append([bm.verts.new(c + s * larg / 2), bm.verts.new(c + nv * ep / 2),
                        bm.verts.new(c - s * larg / 2), bm.verts.new(c - nv * ep / 2)])
    A, B = anneaux
    for k in range(4):
        j = (k + 1) % 4
        bm.faces.new((va, A[j], A[k]))
        bm.faces.new((A[k], A[j], B[j], B[k]))
        bm.faces.new((B[k], B[j], vb))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def etape_flocon():
    """flocon de cristal de glace épinglé sur le coeur du noeud (pièce animée : il tourne dans son plan)"""
    C, R = FLOCON_C, FLOCON_R
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        d = Vector((math.cos(a), 0, math.sin(a)))
        ajouter("Anim_Flocon_C", bm_barre(C + d * 0.04, C + d * R, 0.125, 0.1, 0.2, 0.3), "Gemme", 0.0, angle=5)
        for f, L in ((0.48, 0.36), (0.74, 0.24)):
            base = C + d * (R * f)
            for sg in (-1, 1):
                b = a + sg * math.radians(55)
                db = Vector((math.cos(b), 0, math.sin(b)))
                ajouter("Anim_Flocon_C", bm_barre(base - db * 0.01, base + db * (R * L), 0.08, 0.07, 0.25, 0.35),
                        "Gemme", 0.0, angle=5)
    # v3 : le coeur du flocon est un cristal lumineux (le jeu l'allume ; il tourne avec le flocon)
    for sg in (-1, 1):
        ajouter("Neon_Coeur_C", bm_gemme(C + Vector((0, sg * 0.035, 0)), (0, sg, 0), 0.16, 0.065, 0.045, 6, 0.55),
                "Neon_Coeur_C", 0, lisse=False)


def hauteur_neige():
    """renvoie z_neige(x, y) : lancer de rayon vers le bas sur la neige déjà construite"""
    o = bpy.data.objects.get(PFX + "tmp_Neige")
    if o is None:
        return lambda x, y: ZL1 + 0.17 + bosse_neige(x, y)
    me = o.data
    arbre = BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [list(p.vertices) for p in me.polygons])

    def z(x, y):
        hit = arbre.ray_cast(Vector((x, y, 9.0)), Vector((0, 0, -1)))
        return hit[0].z if hit[0] is not None else ZL1 + 0.17 + bosse_neige(x, y)
    return z


BAIES = []       # v4 : centres des baies (x >= 0 : la peinture est repliée sur la moitié droite)
GLACONS = []     # v4 : pointes des glaçons (x, y, z) (pour un point d'éclat)


def bm_feuille(contour, ep):
    """v4 : feuille de houx à NERVURE : le dessus est fait de bandes entre la nervure centrale (x = 0) et le bord
    (pli net au milieu, plus de longs triangles qui ombraient mal en gros plan) ; pas de dessous (posée sur la
    neige, jamais vue) -> même nombre de triangles que la v3. contour : base (0,0), côté droit 1..6, pointe 7,
    côté gauche 8..13 (symétrique). Attribut Peinture = (x / 0,5 + 0,5 : 0,5 = nervure, y / 0,65 : base -> pointe)"""
    bm = bmesh.new()
    lay = couche_peinture(bm)
    n = len(contour)
    m = n // 2

    def pv(x, y, z):
        v = bm.verts.new((x, y, z))
        v[lay] = (x / 0.5 + 0.5, y / 0.65, 1.0, 1.0)
        return v
    haut = [pv(x, y, ep / 2) for x, y in contour]
    bas = [pv(x, y, -ep / 2) for x, y in contour]
    mid = [pv(0.0, contour[k][1], ep / 2) for k in range(1, m)]
    bm.faces.new((haut[0], haut[1], mid[0]))
    bm.faces.new((haut[0], mid[0], haut[n - 1]))
    for k in range(1, m - 1):
        bm.faces.new((haut[k], haut[k + 1], mid[k], mid[k - 1]))
        bm.faces.new((haut[n - k], mid[k - 1], mid[k], haut[n - k - 1]))
    bm.faces.new((haut[m - 1], haut[m], mid[m - 2]))
    bm.faces.new((haut[m], haut[m + 1], mid[m - 2]))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    return bm


def etape_houx():
    """brins de houx posés sur la neige (épousent sa surface) : 3 feuilles + 3 baies + 1 grelot doré"""
    feuille = [(0.0, 0.0), (0.12, 0.08), (0.1, 0.18), (0.2, 0.25), (0.16, 0.37), (0.24, 0.45), (0.12, 0.5),
               (0.0, 0.62), (-0.12, 0.5), (-0.24, 0.45), (-0.16, 0.37), (-0.2, 0.25), (-0.1, 0.18), (-0.12, 0.08)]
    feuille = [(x * 1.05, y * 1.05) for x, y in feuille]
    zn = hauteur_neige()
    BAIES.clear()
    for sx in (-1, 1):
        S = Matrix.Diagonal((sx * -1, 1, 1, 1))          # brin modèle à gauche, miroir à droite
        H0 = HOUX_C.copy()
        for ang in HOUX_ANGLES:
            bmf = bm_feuille(feuille, 0.044)
            for v in bmf.verts:
                v.co.z += 0.16 * abs(v.co.x) + 0.05 * v.co.y      # feuille pliée sur sa nervure, pointe relevée
            transformer(bmf, S @ Matrix.Translation(H0) @ Matrix.Rotation(math.radians(ang), 4, "Z"))
            for v in bmf.verts:
                v.co.z += zn(v.co.x, v.co.y) + 0.034
            if sx > 0:                                    # (le miroir retourne les faces)
                bmesh.ops.reverse_faces(bmf, faces=bmf.faces)
            ajouter("Couvercle", bmf, "Houx", 0.0, angle=14)
        for p in ((-0.09, 0.03, 0.0), (0.08, -0.04, 0.0), (0.0, 0.08, 0.07)):
            c = H0 + Vector(p)
            c.x = c.x if sx < 0 else -c.x
            c.z = zn(c.x, c.y) + 0.056 + 0.1 + p[2]
            ajouter("Couvercle", bm_sphere(c, 0.1, 9, 6), "Baie", 0.0, angle=60)
            if sx > 0:
                BAIES.append((c.x, c.y, c.z))
        # grelot doré niché à côté des baies (v3 : pièce animée, il se balance) ; posé sur la VRAIE neige ;
        # v4 : 12 côtés au lieu de 10 (contour rond en gros plan)
        g = position_grelot(sx, zn)
        ajouter("Anim_Grelot_G_C" if sx < 0 else "Anim_Grelot_D_C", bm_tour(PROFIL_GRELOT, 12, tuple(g)), "Grelot",
                0.0, angle=50)


ENFONCE_GRELOT = 0.7                       # centre du grelot à 0,7 rayon au-dessus de la neige (la base s'y enfonce)


def position_grelot(sx, zn=None):
    """centre du grelot de gauche (sx < 0, x < 0) ou de droite (sx > 0) : lu sur le grelot déjà construit s'il
    existe (même valeur partout : marqueurs, peinture), sinon calculé (zn = hauteur de la neige par lancer de rayon)"""
    cote = "G" if sx < 0 else "D"
    for nom in (PFX + "Anim_Grelot_%s_C" % cote, PFX + "tmp_Anim_Grelot_%s_C" % cote):
        o = bpy.data.objects.get(nom)
        if o is not None and o.type == "MESH" and len(o.data.vertices):
            pts = [o.matrix_world @ v.co for v in o.data.vertices]
            xs, ys = [p.x for p in pts], [p.y for p in pts]
            return Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, min(p.z for p in pts) + GRELOT_R))
    x, y = HOUX_C.x + GRELOT_D[0], HOUX_C.y + GRELOT_D[1]
    x = x if sx < 0 else -x
    zs = zn(x, y) if zn is not None else ZL1 + 0.17 + bosse_neige(x, y)
    return Vector((x, y, zs + GRELOT_R * ENFONCE_GRELOT))


def pivot_grelot(sx):
    """pivot du balancement = CENTRE du grelot : sa moitié basse est une demi-sphère de rayon GRELOT_R, elle tourne
    sur elle-même (elle ne creuse pas la neige) ; seul le haut (l'anneau) dodeline"""
    return position_grelot(sx)


def etape_serrure():
    """étoile-fermoir dorée à cœur de rubis (Serrure : elle saute à l'ouverture) + gâche dorée sur le coffret"""
    C = ETOILE_C
    ajouter("Serrure", bm_etoile3d(C, 0.47, 0.215, 0.12, 0.085), "Etoile", 0.022, 2, angle=20)
    ajouter("Serrure", bm_gemme(C + Vector((0, -0.125, 0)), (0, -1, 0), 0.12, 0.055, 0.07, 8), "Rubis", 0.0, angle=5)
    # gâche (plaque dorée) sur le ruban du coffret, derrière la moitié basse de l'étoile
    bm = bm_boite(-0.25, 0.25, C.y + 0.06, -YB - 0.03, ZL0 - 0.42, ZL0 - 0.1)
    ajouter("Corps", bm, "Or", 0.04, 2)


ETAPES = ["depart", "socle", "corps", "couvercle", "neige", "noeud", "flocon", "houx", "serrure", "assembler"]


def etape(nom):
    t0 = time.time()
    ETAPE_EN_COURS[0] = nom
    if nom == "depart":
        preparer_scene()
        nettoyer()
    elif nom == "socle":
        etape_socle()
    elif nom == "corps":
        etape_corps()
    elif nom == "couvercle":
        etape_couvercle()
    elif nom == "neige":
        etape_neige()
    elif nom == "noeud":
        etape_noeud()
    elif nom == "flocon":
        etape_flocon()
    elif nom == "houx":
        etape_houx()
    elif nom == "serrure":
        etape_serrure()
    elif nom == "assembler":
        reprendre_pieces()
        objs = assembler()
        poser_marqueurs(objs)
        tot = 0
        for n, o in objs.items():
            print("   %-16s %6d triangles" % (n, triangles(o)))
            tot += triangles(o)
        print("   TOTAL %d triangles (budget v4 : 11 000)" % tot)
        if "--bilan" in ARGS:
            for k, v in sorted(BILAN.items(), key=lambda kv: -kv[1]):
                print("   bilan %-10s %-16s %-14s %5d" % (k[0], k[1], k[2], v))
    print("étape %s : %.2f s" % (nom, time.time() - t0))


def reprendre_pieces():
    """en direct, chaque étape est un appel séparé : on retrouve TOUTES les parties déjà créées (y compris celles
    des appels précédents, même si des étapes ont déjà rempli PIECES dans cet appel)"""
    deja = set(o.name for lst in PIECES.values() for o in lst)
    for o in COL().objects:
        if o.name.startswith(PFX + "tmp_") and o.name not in deja:
            piece = o.name[len(PFX + "tmp_"):].split(".")[0]
            if piece == "Neige":
                piece = "Couvercle"
            PIECES.setdefault(piece, []).append(o)


def points_eclat(objs):
    """v3 : points brillants où le jeu fait scintiller une étincelle de temps en temps (suffixe _C = suit le couvercle)"""
    cv = objs["Couvercle"]
    # sommet de la grande boucle gauche du noeud (le point le plus haut du couvercle côté x < -0.4)
    haut = max((cv.matrix_world @ v.co for v in cv.data.vertices if v.co.x < -0.4), key=lambda p: p.z)
    a45 = math.radians(45)
    pil = Vector((-(XB - RB) - (RB + 0.11) * math.cos(a45), -(YB - RB) - (RB + 0.11) * math.sin(a45), PERLES_Z[2]))
    g = position_grelot(1)
    uc = (PAN_U0 + PAN_U1_Y) / 2
    pts = [
        ("Marqueur_Eclat_1_C", tuple(haut + Vector((0.0, 0.0, -0.02)))),            # boucle du noeud
        ("Marqueur_Eclat_2_C", tuple(FLOCON_C + Vector((0.0, -0.11, 0.0)))),         # coeur du flocon
        ("Marqueur_Eclat_3", tuple(pil)),                                            # perle haute du pilastre avant gauche
        ("Marqueur_Eclat_4", (uc, -YB - 0.06, PAN_ZC)),                              # gemme du panneau avant droit
        ("Marqueur_Eclat_5_C", tuple(g + Vector((0.0, -0.05, GRELOT_R * 0.9)))),     # grelot de droite
        ("Marqueur_Eclat_6", (-1.2, -1.72 - 0.02, 0.40)),                            # marche dorée, à l'avant
    ]
    # v4 : la pointe du plus long glaçon de l'avant, côté gauche (un éclat de lumière sur la glace)
    avant = [p for p in GLACONS if p[1] < -YL + 0.2 and p[0] < -0.3]
    if avant:
        x, y, z = min(avant, key=lambda p: p[2])
        pts.append(("Marqueur_Eclat_7_C", (x, y - 0.02, z + 0.05)))
    return pts


def poser_marqueurs(objs):
    pieces = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    mn, mx, _ = boite_englobante(pieces)
    liste = [("Marqueur_Charniere_A", CHARNIERE_A), ("Marqueur_Charniere_B", CHARNIERE_B),
             ("Marqueur_Centre", (0, 0, (mn.z + mx.z) / 2)), ("Marqueur_Dessous", (0, 0, mn.z)),
             ("Marqueur_Avant", (0, -YB - 1.0, (ZB0 + ZB1) / 2)),
             ("Marqueur_Pivot_Flocon_C", tuple(FLOCON_C)),
             ("Marqueur_Pivot_Grelot_G_C", tuple(pivot_grelot(-1))),
             ("Marqueur_Pivot_Grelot_D_C", tuple(pivot_grelot(1))),
             ("Marqueur_Lueur", (0.0, -0.8, 3.7)),                       # devant le coeur du flocon (lumière douce)
             ("Marqueur_Jaillissement", (0.0, 0.0, Z_FOND + 0.06))]      # fond de la caisse
    liste += points_eclat(objs)
    for nom, p in liste:
        objs[nom] = marqueur(nom, p)


def construire_tout():
    for e in ETAPES:
        etape(e)
    return objets_finaux()


# =====================================================================================================  UV + BAKE
def gpu():
    sc = SC()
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
    for o in SC().objects:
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


# v4 : densité de texels VOULUE par zone (relative ; 1 = moyenne). En v3, la neige (dépliée à part) avait pris 30 %
# de l'atlas à 124 px/stud et le dessus du couvercle caché sous la neige 8 %, pendant que les panneaux (le détail
# qu'on voit en grand à l'ouverture) n'avaient que 63 px/stud. Maintenant chaque zone est dépliée à part, toutes les
# îles sont remises à la même densité (aire 3D / aire UV), puis multipliées par ce facteur avant le rangement.
UV_REGLAGES = {"angle": 55, "marge": 0.003, "forme": "CONCAVE"}     # (essais : 58 % de l'atlas rempli, v3 : 47 %)
ECHELLE_UV = {"Laque": 1.5, "Laque_C": 1.3, "Emeraude": 1.5, "Etoile": 1.35, "Rubis": 1.4, "Grelot": 1.4,
              "Perle": 1.2, "Houx": 1.3, "Baie": 1.1, "Noeud": 1.1, "Pan": 1.0, "Coeur_Noeud": 1.1,
              "Ruban": 1.0, "Ruban_C": 1.0, "Or": 0.95, "Gemme": 1.0, "Glace": 1.0, "Sapin": 0.85,
              "Neige": 0.6, "Laque_Dessus": 0.2, "Velours": 0.42, "Velours_C": 0.5, "Dessous": 0.2, "Dessous_C": 0.5}


def _selectionner(objs, garder):
    for o in objs:
        bm = bmesh.from_edit_mesh(o.data)
        noms = [MAT_ZONE.get(s.material.name, "") if s.material else "" for s in o.material_slots]
        for f in bm.faces:
            f.select_set(garder(noms[f.material_index]))
        bmesh.update_edit_mesh(o.data)


def uv_atlas(tex):
    zones = set()
    for o in tex:
        for s in o.material_slots:
            if s.material:
                zones.add(MAT_ZONE.get(s.material.name, ""))

    def depl():
        # v4 : une zone à la fois -> aucune île ne mélange deux zones (on peut donc régler la densité par zone)
        for z in sorted(zones):
            _selectionner(tex, lambda zz, z=z: zz == z)
            bpy.ops.uv.smart_project(angle_limit=math.radians(78 if z == "Neige" else UV_REGLAGES["angle"]),
                                     island_margin=0.002,
                                     area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.mesh.select_all(action="SELECT")
    _mode_edition(tex, depl)
    for o in tex:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        noms = [MAT_ZONE.get(s.material.name, "") if s.material else "" for s in o.material_slots]
        for ilot in _ilots(bm, uvl):
            a3, auv = 0.0, 0.0
            for f in ilot:
                a3 += f.calc_area()
                pts = [l[uvl].uv for l in f.loops]
                for k in range(1, len(pts) - 1):
                    auv += abs((pts[k] - pts[0]).cross(pts[k + 1] - pts[0])) / 2
            if auv < 1e-12 or a3 < 1e-12:
                continue
            k = ECHELLE_UV.get(noms[ilot[0].material_index], 1.0)
            if all(f.normal.z < -0.7 and f.calc_center_median().z < 0.5 for f in ilot):
                k = min(k, 0.2)                                    # dessous de la caisse (jamais vu)
            k *= math.sqrt(a3 / auv) * 0.1                         # même densité partout, puis le facteur de zone
            uvs = [l[uvl] for f in ilot for l in f.loops]
            c = sum((u.uv for u in uvs), Vector((0, 0))) / len(uvs)
            for u in uvs:
                u.uv = c + (u.uv - c) * k
            # v4 : une île en anneau ou en long ruban courbe (bord du coffret, marche, dessus du socle, rubans,
            # pans) remplit mal sa boîte : le rangement laissait la moitié de l'atlas vide. On la coupe en morceaux
            # d'environ 0,7 stud (décalés d'un rien pour qu'ils deviennent des îles séparées).
            us = [u.uv for u in uvs]
            bb = (max(u.x for u in us) - min(u.x for u in us)) * (max(u.y for u in us) - min(u.y for u in us))
            if len(ilot) > 4 and bb > 1e-9 and (auv * k * k) / bb < 0.45:
                groupes = {}
                for f in ilot:
                    cc = f.calc_center_median()
                    groupes.setdefault((math.floor(cc.x / 0.7), math.floor(cc.y / 0.7), math.floor(cc.z / 0.7)),
                                       []).append(f)
                for gi, fs in enumerate(groupes.values()):
                    for f in fs:
                        for l in f.loops:
                            l[uvl].uv = l[uvl].uv + Vector((0.0013 * gi, 0.0007 * gi))
        bm.to_mesh(o.data)
        bm.free()
    _mode_edition(tex, lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION",
                                                       margin=UV_REGLAGES["marge"],
                                                       shape_method=UV_REGLAGES["forme"]))


def positions_boucles(o):
    """position du sommet de chaque coin de face (sert à vérifier que la géométrie n'a pas bougé)"""
    me = o.data
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)[vi]


def couper_moitie(o):
    """garde la moitié x >= 0 (la caisse est symétrique : l'autre moitié réutilise les mêmes UV)"""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0),
                           plane_no=(1, 0, 0), clear_inner=True)
    for v in bm.verts:
        if abs(v.co.x) < 1e-5:
            v.co.x = 0.0
    bm.to_mesh(o.data)
    bm.free()


def miroir_uv(o):
    """recrée la moitié x < 0 par symétrie, avec les MÊMES UV (texels partagés gauche/droite)"""
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv.active
    faces, edges = list(bm.faces), list(bm.edges)
    vmap = {v: bm.verts.new((-v.co.x, v.co.y, v.co.z)) for v in list(bm.verts)}
    for lay in bm.verts.layers.float_color.values():          # v4 : l'attribut Peinture suit le miroir
        for v, nv in vmap.items():
            nv[lay] = v[lay]
    for f in faces:
        try:
            nf = bm.faces.new([vmap[v] for v in reversed(f.verts)])
        except ValueError:
            continue
        nf.material_index = f.material_index
        nf.smooth = f.smooth
        for ln, lo in zip(nf.loops, reversed(f.loops)):
            ln[uvl].uv = lo[uvl].uv
    for e in edges:
        ne = bm.edges.get([vmap[e.verts[0]], vmap[e.verts[1]]])
        if ne is not None:
            ne.smooth = e.smooth
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if abs(v.co.x) < 1e-6], dist=1e-5)
    bm.to_mesh(me)
    bm.free()
    w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
    w.keep_sharp = True
    w.mode = "FACE_AREA"
    evaluer(o)


def copier_miroir(src, dst):
    """v3 : dst = src retourné en x (mêmes UV) -- le grelot de gauche partage les texels de celui de droite"""
    bm = bmesh.new()
    bm.from_mesh(src.data)
    uvl = bm.loops.layers.uv.active
    out = bmesh.new()
    uvo = out.loops.layers.uv.new(uvl.name if hasattr(uvl, "name") else "UVMap")
    vmap = {v: out.verts.new((-v.co.x, v.co.y, v.co.z)) for v in bm.verts}
    for f in bm.faces:
        nf = out.faces.new([vmap[v] for v in reversed(f.verts)])
        nf.material_index = f.material_index
        nf.smooth = f.smooth
        for ln, lo in zip(nf.loops, reversed(f.loops)):
            ln[uvo].uv = lo[uvl].uv
    for e in bm.edges:
        ne = out.edges.get([vmap[e.verts[0]], vmap[e.verts[1]]])
        if ne is not None:
            ne.smooth = e.smooth
    me = dst.data
    nom = me.name
    neuf = bpy.data.meshes.new(nom + "_m")
    out.to_mesh(neuf)
    out.free()
    bm.free()
    for m in src.data.materials:
        neuf.materials.append(m)
    dst.data = neuf
    bpy.data.meshes.remove(me)
    neuf.name = nom
    w = dst.modifiers.new("Normales", "WEIGHTED_NORMAL")
    w.keep_sharp = True
    w.mode = "FACE_AREA"
    evaluer(dst)


def bilan_uv(tex):
    """v4 : part de l'atlas et densité (px/stud) par zone (pour donner la place aux détails qu'on voit en grand)"""
    stats = {}
    for o in tex:
        me = o.data
        uv = me.uv_layers.active.data
        noms = [MAT_ZONE.get(s.material.name, "") if s.material else "" for s in o.material_slots]
        for p in me.polygons:
            pts = [uv[i].uv for i in p.loop_indices]
            a = 0.0
            for k in range(1, len(pts) - 1):
                a += abs((pts[k] - pts[0]).cross(pts[k + 1] - pts[0])) / 2
            z = noms[p.material_index]
            s = stats.setdefault(z, [0.0, 0.0])
            s[0] += a
            s[1] += p.area
    tot = sum(s[0] for s in stats.values())
    print("   atlas utilisé : %.1f %%" % (100 * tot))
    for z, (a, A) in sorted(stats.items(), key=lambda kv: -kv[1][0]):
        print("   uv %-14s %5.1f %% de l'atlas  %6.1f px/stud  (%.2f stud2)" % (z, 100 * a, RES * math.sqrt(a / max(A, 1e-9)), A))
    return stats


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
    zid = ZID.get(MAT_ZONE.get(m.name, ""), 0)
    if quoi == "id":
        em.inputs["Color"].default_value = (zid / 255.0, 0, 0, 1)
    elif quoi == "attr":
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_type = "GEOMETRY"
        at.attribute_name = "Peinture"
        nt.links.new(at.outputs["Color"], em.inputs["Color"])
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
        bv.inputs["Radius"].default_value = 0.04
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
    sc = SC()
    gpu()
    sc.render.bake.margin = 0            # marge 0 : en multi-objets, la marge d'un objet écrase les îlots des autres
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
    sc.world.light_settings.distance = 0.6
    for quoi, typ, ech in (("id", "EMIT", 1), ("pos", "EMIT", 1), ("attr", "EMIT", 1), ("nor", "EMIT", 4),
                           ("bord", "EMIT", 16), ("ao", "AO", 192)):
        t0 = time.time()
        img = bpy.data.images.new(PFX + "D_" + quoi, RES, RES, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in mats:
            _passe(m, quoi, img)
        sc.cycles.samples = ech
        if quoi == "ao":
            # v3 : chaque GROUPE (couvercle + ses pièces, serrure) est écarté d'un bloc : l'occlusion reste juste
            # entre les pièces d'un même groupe (neige / grelots / flocon) et le corps ne voit pas le couvercle
            for k, groupe in enumerate(ecarter):
                for o in groupe:
                    o.matrix_world = Matrix.Translation((0, 0, 40 + 20 * k)) @ o.matrix_world
        bpy.ops.object.bake(type=typ, margin=0, use_clear=True)
        if quoi == "ao":
            for groupe in ecarter:
                for o in groupe:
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


def seg_dist(px, py, ax, ay, bx, by):
    ex, ey = bx - ax, by - ay
    h = np.clip(((px - ax) * ex + (py - ay) * ey) / np.maximum(ex * ex + ey * ey, 1e-12), 0, 1)
    return np.hypot(px - ax - ex * h, py - ay - ey * h)


def sdf_rrect(px, py, hx, hy, r):
    qx, qy = np.abs(px) - hx + r, np.abs(py) - hy + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def flocon_dist(px, py, R):
    """distance au dessin d'un flocon (6 branches + 2 paires de rameaux)"""
    d = np.full(px.shape, 9.0, np.float32)
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        ca, sa = math.cos(a), math.sin(a)
        d = np.minimum(d, seg_dist(px, py, 0, 0, R * ca, R * sa))
        for f, L in ((0.5, 0.32), (0.76, 0.2)):
            bx, by = R * f * ca, R * f * sa
            for s in (-1, 1):
                b = a + s * math.radians(42)
                d = np.minimum(d, seg_dist(px, py, bx, by, bx + R * L * math.cos(b), by + R * L * math.sin(b)))
    return d


class Toile:
    def __init__(self, P, N, B, AO, A=None):
        self.P, self.N, self.B, self.AO = P, N, B, AO
        self.A = A if A is not None else np.zeros_like(P)      # v4 : attribut Peinture cuit (r, g, b)
        ax = np.abs(N)
        self.dom = np.argmax(ax, axis=1)
        self.u = np.where(self.dom == 0, P[:, 1], P[:, 0])
        self.v = np.where(self.dom == 2, P[:, 1], P[:, 2])
        n = len(P)
        self.C = np.zeros((n, 3), np.float32)
        self.R = np.full(n, 0.6, np.float32)
        self.M = np.zeros(n, np.float32)
        self.H = np.zeros(n, np.float32)


LUM = np.array([0.0, -0.62, 0.78], np.float32)
LUM /= np.linalg.norm(LUM)


def reflet(T, force=0.8, seuil=(0.86, 0.975), coul=(255, 255, 255)):
    """reflet peint (lumière fixe en haut à gauche, devant) : il reste visible dans un ViewportFrame"""
    d = T.N @ LUM
    s = sstep(seuil[0], seuil[1], d) * force
    T.C[:] = mix(T.C, np.broadcast_to(c01(coul), T.C.shape), s)


def bc(c, T):
    """couleur (0-255) étalée sur toute la toile"""
    return np.broadcast_to(c01(c), T.C.shape)


def f_laque(T, base=ROUGE, sombre=ROUGE_SOMBRE, clair=ROUGE_CLAIR, z0=0.4, z1=3.0, rugo=0.22, bande=None,
            coul_bande=(255, 110, 118)):
    """v3 : laque « bonbon » : dégradé profond (bas sombre -> haut vif), dessus plus clair, reflet de vitrine peint
    (bande douce qui monte par en dessous, bord net au-dessus, + un filet clair), arêtes claires, petit reflet net"""
    z = T.P[:, 2]
    g = sstep(z0, z1, z)
    b = mix(bc(sombre, T), bc(base, T), 0.42 + 0.58 * g)
    haut = np.clip(T.N[:, 2], 0, 1)
    b = mix(b, bc(clair, T), 0.2 * haut)
    if bande:
        zb, lb = bande
        vert = 1 - sstep(0.3, 0.6, np.abs(T.N[:, 2]))
        d = z - zb
        s = sstep(-lb, 0.0, d) ** 2 * (1 - sstep(0.0, lb * 0.18, d))
        b = mix(b, bc(coul_bande, T), s * vert * 0.3)
        s2 = 1 - sstep(0.005, 0.013, np.abs(d - lb * 0.5))
        b = mix(b, bc((255, 170, 176), T), s2 * vert * 0.28)
    e = np.clip(T.B * 3.0, 0, 1)
    T.C[:] = mix(b, bc(clair, T), e * 0.55)
    T.R[:] = rugo - 0.04 * e
    T.M[:] = 0.0
    T.H[:] = 0.0
    reflet(T, 0.6, (0.9, 0.985), (255, 224, 224))


def f_or(T, base=OR, ombre=OR_OMBRE, eclat=OR_ECLAT, rugo=0.22, metal=0.28, clair=(255, 206, 58),
         profond=(196, 96, 8), degrade_z=None):
    """v3 : or « bijou » : bandes franches selon l'orientation (dessous profond, flanc ombré, face dorée, dessus
    clair), arêtes très claires, reflet net blanc-or (lumière fixe : il reste visible dans un ViewportFrame)"""
    l = T.N @ LUM
    b = bc(profond, T)
    b = mix(b, bc(ombre, T), sstep(-0.72, -0.5, l))
    b = mix(b, bc(base, T), sstep(-0.28, -0.08, l))
    b = mix(b, bc(clair, T), sstep(0.48, 0.6, l) * 0.7)
    b = mix(b, bc((255, 228, 120), T), sstep(0.8, 0.88, l) * 0.5)
    if degrade_z:
        # faces droites : dégradé vertical (orangé en bas -> jaune clair en haut), comme un métal qui reflète le sol
        # puis le ciel ; + un filet de reflet vertical net sur les arrondis (pilastres, coins des rubans)
        z0, z1 = degrade_z
        vert = 1 - sstep(0.35, 0.6, np.abs(T.N[:, 2]))
        gz = sstep(z0, z1, T.P[:, 2])
        dz = mix(bc((230, 128, 14), T), bc((255, 210, 66), T), gz)
        b = mix(b, dz, vert * 0.5)
        lv = np.array([0.42, -0.9, 0.0], np.float32)
        lv /= np.linalg.norm(lv)
        filet = sstep(0.975, 0.995, T.N @ lv) * vert
        b = mix(b, bc((255, 252, 230), T), filet * 0.85)
    e = np.clip(T.B * 3.2, 0, 1)
    T.C[:] = mix(b, bc(eclat, T), e * 0.8)
    T.R[:] = rugo - 0.1 * e
    T.M[:] = metal
    T.H[:] = 0.0
    reflet(T, 1.0, (0.9, 0.965), (255, 253, 238))


def f_neige(T):
    """v4 : neige de conte : dessus blanc pur, ombres bleu ciel douces, lisière lumineuse sur les bords arrondis
    tournés vers la lumière, PAILLETTES qui brillent (blanches et très lisses : elles accrochent la lumière) au lieu
    des points bleus de la v3 qui, de loin, faisaient « sale » ; quelques paillettes bleu glace PÂLE dans les ombres"""
    up = np.clip(T.N[:, 2], -1, 1)
    b = mix(bc(NEIGE, T), bc(NEIGE_OMBRE, T), sstep(-0.1, 0.9, -up * 0.85 + 0.3) * 0.58)
    b = mix(b, bc((255, 255, 255), T), sstep(0.75, 0.95, up) * 0.55)
    l = T.N @ LUM
    b = mix(b, bc((255, 255, 255), T), sstep(0.7, 0.92, l) * 0.4)
    # dessous des coulures : bleu plus franc (la neige « pend »)
    b = mix(b, bc((150, 196, 255), T), sstep(-0.35, -0.85, up) * 0.35)
    q = 0.06
    gx, gy, gz = T.P[:, 0] / q, T.P[:, 1] / q, T.P[:, 2] / q
    i, j, k = np.floor(gx), np.floor(gy), np.floor(gz)
    h = hash2(i + 977 * k, j, 31)
    cx = hash2(i, j + 7 * k, 5) * 0.5 + 0.25 - (gx - i)
    cy = hash2(j, i + 3 * k, 9) * 0.5 + 0.25 - (gy - j)
    cz = hash2(k, i + 5 * j, 13) * 0.5 + 0.25 - (gz - k)
    r = np.sqrt(cx * cx + cy * cy + cz * cz * 0.3) * q
    pt = (1 - sstep(0.008, 0.016, r)) * (h > 0.86) * sstep(0.2, 0.6, up)
    b = mix(b, bc((255, 255, 255), T), pt)
    halo = (1 - sstep(0.012, 0.03, r)) * (h > 0.86) * sstep(0.2, 0.6, up) * (1 - pt)
    b = mix(b, bc((236, 246, 255), T), halo * 0.5)
    pt2 = (1 - sstep(0.007, 0.014, r)) * (h < 0.05) * (1 - sstep(0.2, 0.6, up))
    b = mix(b, bc((214, 240, 255), T), pt2 * 0.9)
    T.C[:] = b
    T.R[:] = 0.55 - 0.47 * np.maximum(pt, pt2)
    T.M[:] = 0.0
    T.H[:] = 0.004 * fbm(T.P[:, 0] * 9, T.P[:, 1] * 9 + T.P[:, 2] * 7, 2, 4) + 0.002 * pt


def f_glace(T):
    """v3 : glaçons plus vifs : pointe blanche -> racine bleu profond, filet blanc au milieu, arêtes blanches"""
    zt = ZL1 - 0.1
    g = sstep(zt - 0.6, zt, T.P[:, 2])                # bas (pointe) clair, haut plus profond
    b = mix(bc((236, 250, 255), T), bc((40, 146, 246), T), g * 0.85)
    l = T.N @ LUM
    b = mix(b, bc((255, 255, 255), T), sstep(0.45, 0.6, l) * 0.35)
    e = np.clip(T.B * 3.5, 0, 1)
    T.C[:] = mix(b, bc((255, 255, 255), T), e * 0.75)
    T.R[:] = 0.05
    T.M[:] = 0.0
    T.H[:] = 0.0
    reflet(T, 1.0, (0.75, 0.93))


def f_gemme(T, palette=((10, 92, 236), (80, 200, 255), (232, 251, 255)), recto_verso=False):
    """cristal : chaque facette (plane) prend une teinte selon son orientation -> taille nette, sans bruit ;
    v4 recto_verso : le dos (normale vers +y) est peint comme la face (le flocon, vu de dos quand la caisse tourne
    au lobby, n'est plus bleu nuit)"""
    L2 = np.array([-0.35, -0.75, 0.55], np.float32)
    L2 /= np.linalg.norm(L2)
    N = T.N
    if recto_verso:
        N = N.copy()
        N[:, 1] = -np.abs(N[:, 1])
    d = N @ L2
    prof, moyen, clair = (np.broadcast_to(c01(c), T.C.shape) for c in palette)
    b = mix(prof, moyen, sstep(0.1, 0.25, d))
    b = mix(b, clair, sstep(0.8, 0.9, d))
    e = np.clip(T.B * 4.0, 0, 1)
    T.C[:] = mix(b.astype(np.float32), np.broadcast_to(c01((255, 255, 255)), b.shape), e * 0.85)
    T.R[:] = 0.05
    T.M[:] = 0.0
    T.H[:] = 0.0
    reflet(T, 1.0, (0.86, 0.96))


def f_satin(T, boucle=True, **kw):
    """v4 : ruban d'or SATINÉ du noeud (attribut Peinture : r = travers 0..1, g = long 0..1, b = 1 face extérieure /
    0 face intérieure) : intérieur des boucles plus profond (ambre), reflet doux au milieu, deux liserés clairs le
    long des bords avec un fin sillon à l'intérieur (ruban tissé), boucles pincées (plus sombres) en entrant dans le
    coeur du noeud. Lisible en grand (menu d'ouverture), discret en icône."""
    f_or(T, **kw)
    a = np.clip(T.A[:, 0], 0, 1)
    g = np.clip(T.A[:, 1], 0, 1)
    dehors = np.clip(T.A[:, 2], 0, 1)
    dedans = 1 - dehors
    T.C[:] = mix(T.C, T.C * np.array([0.9, 0.7, 0.42], np.float32), dedans * 0.36)
    mil = 1 - sstep(0.05, 0.24, np.abs(a - 0.5))
    T.C[:] = mix(T.C, bc((255, 236, 140), T), mil * (0.12 + 0.2 * dehors))
    for c in (0.12, 0.88):
        lis = 1 - sstep(0.016, 0.032, np.abs(a - c))
        T.C[:] = mix(T.C, bc((255, 250, 222), T), lis * (0.38 + 0.42 * dehors))
        T.H[:] = T.H + 0.004 * lis
    for c in (0.185, 0.815):
        sil = 1 - sstep(0.008, 0.024, np.abs(a - c))
        T.C[:] = mix(T.C, bc((196, 100, 6), T), sil * 0.4)
        T.H[:] = T.H - 0.003 * sil
    if boucle:
        pince = 1 - sstep(0.03, 0.14, np.minimum(g, 1 - g))
        T.C[:] = mix(T.C, T.C * np.array([0.82, 0.6, 0.34], np.float32), pince * 0.55)


def f_houx(T):
    """v4 : feuille de houx vernie (attribut Peinture : r = 0,5 sur la nervure, g = base 0 -> pointe 1) : vert
    profond à la base -> vert vif à la pointe, nervure claire qui s'affine, nervures secondaires discrètes, bord
    sombre (contour « encre » : la feuille se détache de la neige), reflet verni"""
    lat = T.A[:, 0] - 0.5
    lg = np.clip(T.A[:, 1], 0, 1)
    up = np.clip(T.N[:, 2], 0, 1)
    b = mix(bc((6, 96, 42), T), bc((40, 176, 74), T), sstep(0.0, 0.9, lg))
    l = T.N @ LUM
    b = mix(b, bc((104, 222, 110), T), sstep(0.55, 0.85, l) * 0.4)
    wn = 0.02 * (1 - 0.6 * lg) + 0.006
    nerv = (1 - sstep(wn, wn + 0.014, np.abs(lat))) * sstep(0.02, 0.06, lg) * (1 - sstep(0.9, 0.97, lg))
    b = mix(b, bc((184, 240, 128), T), nerv * 0.85)
    q = (lg - 1.15 * np.abs(lat)) / 0.17
    sec = (1 - sstep(0.05, 0.14, np.abs(q - np.round(q)))) * sstep(0.03, 0.06, np.abs(lat)) * \
        (1 - sstep(0.3, 0.4, np.abs(lat))) * sstep(0.08, 0.14, lg) * (1 - sstep(0.8, 0.88, lg))
    b = mix(b, bc((122, 216, 112), T), sec * 0.32)
    e = np.clip(T.B * 3.0, 0, 1)
    tranche = 1 - sstep(0.35, 0.65, up)
    b = mix(b, bc((4, 58, 28), T), np.maximum(tranche * 0.8, e * 0.55))
    T.C[:] = b
    T.R[:] = 0.22
    T.M[:] = 0.0
    T.H[:] = 0.004 * nerv
    reflet(T, 0.75, (0.9, 0.975))


def f_peinture(T, base, eclat=None, rugo=0.5, metal=0.0, ref=0.0, seuil=(0.8, 0.96)):
    b = np.broadcast_to(c01(base), T.C.shape).copy()
    e = np.clip(T.B * 3.2, 0, 1)
    if eclat is not None:
        b = mix(b, np.broadcast_to(c01(eclat), b.shape), e * 0.6)
    T.C[:] = b
    T.R[:] = rugo
    T.M[:] = metal
    T.H[:] = 0.0
    if ref:
        reflet(T, ref, seuil)


def f_velours(T, base=VERT_VELOURS, sombre=(8, 58, 32), bouton=OR, pas=0.42, rugo=0.86):
    q1, q2 = (T.u + T.v) / pas, (T.u - T.v) / pas
    d1, d2 = np.abs(q1 - np.round(q1)), np.abs(q2 - np.round(q2))
    dm = np.minimum(d1, d2)
    couture = 1 - sstep(0.02, 0.07, dm)
    coussin = np.sqrt(np.clip(dm * 2, 0, 1))
    b = c01(base)[None, :] * (0.7 + 0.3 * coussin[:, None])
    T.C[:] = mix(b, np.broadcast_to(c01(sombre), b.shape), couture * 0.7)
    T.R[:] = rugo
    T.M[:] = 0.0
    T.H[:] = 0.03 * coussin
    bt = 1 - sstep(0.07, 0.1, np.hypot(d1, d2))
    T.C[:] = mix(T.C, np.broadcast_to(c01(bouton), T.C.shape), bt)
    T.M[:] = 0.25 * bt
    T.R[:] = T.R * (1 - bt) + 0.3 * bt
    T.H[:] = T.H * (1 - bt) + 0.035 * bt


def f_uni(T, base, rugo=0.7, metal=0.0):
    T.C[:] = c01(base)[None, :]
    T.R[:] = rugo
    T.M[:] = metal
    T.H[:] = 0.0


TYPES = {"laque": f_laque, "or": f_or, "neige": f_neige, "glace": f_glace, "gemme": f_gemme,
         "peinture": f_peinture, "velours": f_velours, "uni": f_uni, "satin": f_satin, "houx": f_houx}


# ----------------------------------------------------------------------------------------------- motifs
def _peindre_or(T, masque, relief=0.004):
    or_c = c01(OR)
    ecl = c01(OR_ECLAT)
    up = np.clip(T.N[:, 2], 0, 1)
    c = mix(np.broadcast_to(or_c, T.C.shape), np.broadcast_to(ecl, T.C.shape), 0.14 + 0.3 * up)
    T.C[:] = mix(T.C, c, masque)
    T.M[:] = T.M * (1 - masque) + 0.28 * masque
    T.R[:] = T.R * (1 - masque) + 0.3 * masque
    T.H[:] = T.H + relief * masque


def flocon_dist_v3(px, py, R):
    """v3 : flocon des panneaux (6 branches, 2 paires de rameaux placées au-delà du serti de la gemme)"""
    d = np.full(px.shape, 9.0, np.float32)
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        ca, sa = math.cos(a), math.sin(a)
        d = np.minimum(d, seg_dist(px, py, 0, 0, R * ca, R * sa))
        for f, L in ((0.58, 0.3), (0.8, 0.19)):
            bx, by = R * f * ca, R * f * sa
            for s in (-1, 1):
                b = a + s * math.radians(42)
                d = np.minimum(d, seg_dist(px, py, bx, by, bx + R * L * math.cos(b), by + R * L * math.sin(b)))
    return d


def motif_panneaux():
    """filigrane d'or sur la laque du coffret : double cadre arrondi, perles aux coins, grand flocon au centre ;
    v3 : serti d'or à 6 griffes autour de l'émeraude, filigrane EN RELIEF (ombre portée peinte dessous,
    arête claire dessus) et fond du panneau un peu plus profond (le cadre ressort)"""
    def f(T):
        horiz = np.abs(T.N[:, 2]) < 0.6
        face_y = horiz & (np.abs(T.N[:, 1]) >= np.abs(T.N[:, 0]))
        u = np.where(face_y, T.P[:, 0], T.P[:, 1])
        z = T.P[:, 2]
        au = np.abs(u)
        bord_ext = np.where(face_y, PAN_U1_Y, PAN_U1_X)      # avant la cornière dorée
        u0, u1 = PAN_U0, bord_ext
        zc, hz = PAN_ZC, (ZL0 - 0.17 - ZB0 - 0.2) / 2
        uc, hu = (u0 + u1) / 2, (u1 - u0) / 2
        rg = np.where(face_y, GEMME_R_Y, GEMME_R_X)
        R = np.minimum(hu, hz) * 0.78
        dans = horiz & (z > ZB0 + 0.05) & (z < ZL0 + 0.02)

        def masque(px, py, e=0.0):
            """e > 0 : le même dessin épaissi de e (sert au contour sombre)"""
            d1 = sdf_rrect(px, py, hu, hz, 0.12)
            d2 = sdf_rrect(px, py, hu - 0.075, hz - 0.075, 0.07)
            ligne = (1 - sstep(0.012 + e, 0.026 + e, np.abs(d1))) + (1 - sstep(0.005 + e, 0.017 + e, np.abs(d2)))
            perles = np.zeros_like(px)
            for cx_s in (-1, 1):
                for cy_s in (-1, 1):
                    dd = np.hypot(px - cx_s * (hu - 0.075), py - cy_s * (hz - 0.075))
                    perles = np.maximum(perles, 1 - sstep(0.036 + e, 0.046 + e, dd))
            fl = 1 - sstep(0.014 + e, 0.03 + e, flocon_dist_v3(px, py, R))
            r = np.hypot(px, py)
            serti = 1 - sstep(rg + 0.043 + e, rg + 0.051 + e, r)      # disque d'or sous la gemme + anneau
            ang = np.arctan2(py, px)
            griffe = np.zeros_like(px)
            for k in range(6):
                a = math.radians(30 + 60 * k)
                griffe = np.maximum(griffe, 1 - sstep(0.018 + e, 0.025 + e, np.hypot(px - (rg + 0.05) * math.cos(a),
                                                                                       py - (rg + 0.05) * math.sin(a))))
            return np.clip(ligne + perles + fl + serti + griffe, 0, 1), d1, r, ang

        px, py = au - uc, z - zc
        m, d1, r, ang = masque(px, py)
        m_bas, _, _, _ = masque(px, py + 0.016)        # ce qui est juste AU-DESSUS : ombre portée sous le relief
        m_haut, _, _, _ = masque(px, py - 0.011)       # ce qui est juste EN DESSOUS : arête claire en haut du relief
        m_large, _, _, _ = masque(px, py, 0.012)       # v4 : contour sombre (encre bordeaux) autour du filigrane
        ombre = np.clip(m_bas - m, 0, 1) * dans
        arete = np.clip(m - m_haut, 0, 1) * dans
        contour = np.clip(m_large - m, 0, 1) * dans
        m = m * dans
        # fond du panneau : lueur chaude au centre (derrière le flocon), bords plus profonds -> le cadre ressort
        fond = sstep(0.0, -0.08, sdf_rrect(px, py, hu - 0.075, hz - 0.075, 0.07)) * dans
        lueur = (1 - sstep(0.0, 1.0, np.hypot(px / np.maximum(hu, 1e-3), py / hz))) * fond
        T.C[:] = mix(T.C, T.C * np.array([0.9, 0.62, 0.7], np.float32), fond * (1 - lueur) * 0.35)
        T.C[:] = mix(T.C, bc((236, 34, 52), T), lueur * 0.45)
        # v4 : laque « bonbon » vernie : deux reflets de vitrine en diagonale (un large, un fin) dans le haut du
        # panneau, sous le filigrane (peints : ils brillent aussi dans les aperçus du menu)
        qx, qy = px / np.maximum(hu, 1e-3), py / hz
        t = qy + 0.6 * qx
        dans_pan = sstep(0.0, -0.05, sdf_rrect(px, py, hu - 0.075, hz - 0.075, 0.07)) * dans
        large = sstep(0.22, 0.06, np.abs(t - 0.3)) * sstep(0.85, -0.1, qx)
        fin = sstep(0.06, 0.02, np.abs(t - 0.68)) * sstep(0.55, -0.25, qx)
        T.C[:] = mix(T.C, bc((255, 132, 146), T), large * dans_pan * 0.26)
        T.C[:] = mix(T.C, bc((255, 186, 196), T), fin * dans_pan * 0.3)
        T.C[:] = mix(T.C, bc((92, 0, 18), T), contour * 0.5)
        T.C[:] = mix(T.C, bc((70, 0, 14), T), ombre * 0.55)
        # v4 : le liseré lumineux (Neon_Fente) « éclaire » le haut du coffret : halo chaud peint juste en dessous
        zf = ZL0 - 0.095
        halo = (1 - sstep(0.0, 0.3, zf - z)) * (z < zf + 0.01) * horiz
        T.C[:] = mix(T.C, bc((255, 128, 96), T), halo * 0.24)
        # sous le couvercle, le ruban continue en peinture (on le voit quand la caisse est ouverte)
        m = np.maximum(m, (1 - sstep(RUB - 0.01, RUB + 0.005, au)) * horiz * (z > ZL0 - 0.03))
        # le panneau est légèrement en relief (biseau peint dans la normale)
        T.H[:] = T.H + 0.012 * sstep(0.03, -0.02, d1) * horiz
        _peindre_or(T, m)
        T.C[:] = mix(T.C, bc(OR_ECLAT, T), arete * 0.7)
        # serti : anneau plus clair (bord poli) juste autour de la gemme
        poli = (1 - sstep(0.008, 0.016, np.abs(r - (rg + 0.03)))) * dans
        T.C[:] = mix(T.C, bc((255, 240, 170), T), poli * 0.6)
    return f


def centres_perles_jupe(pas=0.1):
    """v4 : centres (x >= 0) d'un rang de perles qui fait le tour de la jupe du couvercle (même pas partout, coins
    compris ; symétrique : pas de perle sur l'axe x = 0)"""
    a, r, b = XL - RL, RL, YL - RL
    L = a + math.pi * r / 2 + 2 * b + math.pi * r / 2 + a
    n = max(1, int(round(L / pas)))
    pas = L / n
    res = []
    for k in range(n):
        s = (k + 0.5) * pas
        if s < a:
            res.append((s, -YL))
        elif s < a + math.pi * r / 2:
            t = (s - a) / r
            res.append((a + r * math.sin(t), -b - r * math.cos(t)))
        elif s < a + math.pi * r / 2 + 2 * b:
            res.append((XL, -b + (s - a - math.pi * r / 2)))
        elif s < a + math.pi * r + 2 * b:
            t = (s - a - math.pi * r / 2 - 2 * b) / r
            res.append((a + r * math.cos(t), b + r * math.sin(t)))
        else:
            res.append((a - (s - a - math.pi * r - 2 * b), YL))
    return np.array(res, np.float32)


def motif_jupe():
    """couvercle : v4 : un RANG DE PERLES D'OR serti entre deux filets fait le tour de la jupe (écho de la marche
    perlée du bas : la caisse est « encadrée » de perles en haut et en bas)"""
    def f(T):
        horiz = np.abs(T.N[:, 2]) < 0.6
        z = T.P[:, 2]
        zp, rp = ZL0 + 0.1, 0.034
        for zf in (zp - 0.058, zp + 0.058):
            l = (1 - sstep(0.007, 0.014, np.abs(z - zf))) * horiz
            _peindre_or(T, l, 0.003)
        on = horiz & (np.abs(z - zp) < 0.06)
        if not on.any():
            return
        idx = np.nonzero(on)[0]
        C = centres_perles_jupe()
        P2 = T.P[idx, :2]
        d2 = ((P2[:, None, :] - C[None, :, :]) ** 2).sum(-1)
        du = np.sqrt(d2.min(axis=1))
        dz = z[idx] - zp
        r = np.hypot(du, dz) / rp
        perle = 1 - sstep(0.86, 1.0, r)
        contour = sstep(0.8, 0.95, r) * (1 - sstep(1.02, 1.22, r))
        dome = np.sqrt(np.clip(1 - r * r, 0, 1))
        Cc = T.C[idx]
        Cc = mix(Cc, np.broadcast_to(c01((120, 10, 20)), Cc.shape), contour * 0.6)
        teinte = mix(np.broadcast_to(c01((214, 120, 14)), Cc.shape), np.broadcast_to(c01((255, 224, 100)), Cc.shape),
                     sstep(-0.9, 0.6, dz / rp))
        Cc = mix(Cc, teinte, perle)
        tache = 1 - sstep(0.0, 0.42, np.hypot(du, dz - rp * 0.4) / rp)
        Cc = mix(Cc, np.broadcast_to(c01((255, 252, 226)), Cc.shape), tache * perle * 0.9)
        T.C[idx] = Cc
        T.H[idx] = T.H[idx] + 0.012 * dome * perle
        T.R[idx] = T.R[idx] * (1 - perle) + 0.16 * perle
        T.M[idx] = T.M[idx] * (1 - perle) + 0.25 * perle
    return f


def motif_socle():
    """socle vert sapin : un filet d'or à mi-hauteur du chant"""
    def f(T):
        horiz = np.abs(T.N[:, 2]) < 0.6
        l = (1 - sstep(0.014, 0.024, np.abs(T.P[:, 2] - 0.25))) * horiz
        _peindre_or(T, l)
    return f


def motif_marche():
    """v3 : rangée de perles d'or peintes (avec leur relief) sur la marche dorée entre le socle et le coffret"""
    def f(T):
        z = T.P[:, 2]
        nh = np.hypot(T.N[:, 0], T.N[:, 1])
        ny = np.abs(T.N[:, 1]) / np.maximum(nh, 1e-6)
        nx = np.abs(T.N[:, 0]) / np.maximum(nh, 1e-6)
        plat = ((ny > 0.985) | (nx > 0.985)) & (np.abs(T.N[:, 2]) < 0.85)
        u = np.where(ny > nx, T.P[:, 0], T.P[:, 1])
        on = plat & (z > 0.335) & (z < 0.455)
        pas, rp, zp = 0.112, 0.04, 0.395
        k = np.round(u / pas)
        du, dz = u - k * pas, z - zp
        r = np.hypot(du, dz) / rp
        perle = (1 - sstep(0.88, 1.0, r)) * on
        contour = sstep(0.8, 0.95, r) * (1 - sstep(1.02, 1.2, r)) * on
        dome = np.sqrt(np.clip(1 - r * r, 0, 1))
        T.C[:] = mix(T.C, bc((150, 64, 4), T), contour * 0.55)
        teinte = mix(bc((214, 120, 14), T), bc((255, 222, 96), T), sstep(-0.9, 0.6, dz / rp))
        T.C[:] = mix(T.C, teinte, perle)
        tache = 1 - sstep(0.0, 0.42, np.hypot(du, dz - rp * 0.4) / rp)
        T.C[:] = mix(T.C, bc((255, 252, 226), T), tache * perle * 0.9)
        T.H[:] = T.H + 0.014 * dome * perle
        T.R[:] = T.R * (1 - perle) + 0.16 * perle
    return f


def motif_ruban():
    """ruban satiné : deux fins liserés clairs près des bords + un sillon au milieu"""
    def f(T):
        x, y = T.P[:, 0], T.P[:, 1]
        dx, dy = np.abs(np.abs(x) - (RUB - 0.065)), np.abs(np.abs(y) - (RUB - 0.065))
        sur_x = np.abs(x) < RUB + 0.01
        sur_y = np.abs(y) < RUB + 0.01
        d = np.where(sur_x & ~sur_y, dx, np.where(sur_y & ~sur_x, dy, np.minimum(dx, dy)))
        a = (1 - sstep(0.01, 0.02, d)) * 0.75
        T.C[:] = mix(T.C, np.broadcast_to(c01((255, 248, 210)), T.C.shape), a)
        T.H[:] = T.H + 0.003 * a
    return f


def motif_houx():
    """nervure claire au milieu de la feuille + bord plus clair"""
    def f(T):
        e = np.clip(T.B * 3.0, 0, 1)
        T.C[:] = mix(T.C, np.broadcast_to(c01((110, 220, 120)), T.C.shape), e * 0.6)
    return f


def motif_grelot():
    """v4 : grelot net : une ceinture (deux filets) à l'équateur et, dessous, la fente classique du grelot qui finit
    par deux trous ronds (avant / arrière), bien noire avec une lèvre claire au-dessus (relief), plus de tache brune"""
    def f(T):
        g = position_grelot(1)                 # (peinture repliée sur x >= 0 : le grelot de droite)
        cx, cy, zc = abs(g.x), g.y, g.z
        dx, dy, dz = np.abs(T.P[:, 0]) - cx, T.P[:, 1] - cy, T.P[:, 2] - zc
        R = GRELOT_R
        rh = np.hypot(dx, dy)
        cote = rh > R * 0.55
        # ceinture : deux filets clairs + un sillon sombre entre eux
        for zz, coul, k in ((R * 0.1, (255, 246, 200), 0.75), (-R * 0.06, (255, 246, 200), 0.75),
                            (R * 0.02, (150, 70, 4), 0.55)):
            l = (1 - sstep(0.006, 0.012, np.abs(dz - zz))) * cote
            T.C[:] = mix(T.C, bc(coul, T), l * k)
        # fente : sous l'équateur, dans le plan avant-arrière (y), qui se termine par deux trous
        sous = dz < -R * 0.32
        fente = (1 - sstep(0.008, 0.016, np.abs(dx))) * sous
        trous = np.zeros_like(dx)
        for sy in (-1, 1):
            # point de la surface à la hauteur du trou, côté avant / arrière
            zt = -R * 0.38
            yt = sy * math.sqrt(max(R * R - zt * zt, 1e-6)) * 0.96
            trous = np.maximum(trous, 1 - sstep(0.022, 0.03, np.hypot(np.hypot(dx, dy - yt), dz - zt)))
        m = np.clip(fente + trous, 0, 1)
        levre = np.clip((1 - sstep(0.012, 0.024, np.abs(dx))) * sous - fente, 0, 1)
        T.C[:] = mix(T.C, bc((255, 236, 150), T), levre * 0.5)
        T.C[:] = mix(T.C, bc((40, 14, 2), T), m)
        T.R[:] = T.R * (1 - m) + 0.7 * m
        T.M[:] = T.M * (1 - m)
        T.H[:] = T.H - 0.008 * m
    return f


def motif_coeur_noeud():
    """v4 : coeur du noeud : deux plis de tissu (sillon ambre + crête claire) qui le pincent, comme un vrai noeud"""
    def f(T):
        ax = np.abs(T.P[:, 0] - KN.x)
        dz = (T.P[:, 2] - KN.z) / 0.29
        xc = 0.1 + 0.075 * np.clip(dz, -1.2, 1.2) ** 2
        pli = 1 - sstep(0.008, 0.022, np.abs(ax - xc))
        crete = 1 - sstep(0.006, 0.018, np.abs(ax - (xc - 0.034)))
        T.C[:] = mix(T.C, bc((172, 82, 4), T), pli * 0.6)
        T.C[:] = mix(T.C, bc((255, 240, 170), T), crete * 0.5)
        T.H[:] = T.H - 0.006 * pli + 0.003 * crete
        mil = 1 - sstep(0.02, 0.07, ax)
        T.C[:] = mix(T.C, bc((255, 226, 110), T), mil * 0.25)
    return f


def motif_baies():
    """v4 : baies de houx : dessous bordeaux, petit calice sombre en étoile au sommet, reflet net (verni)"""
    def f(T):
        if not BAIES:
            return
        C = np.array(BAIES, np.float32)
        P = T.P.copy()
        d = P[:, None, :] - C[None, :, :]
        k = np.argmin((d ** 2).sum(-1), axis=1)
        v = d[np.arange(len(k)), k] / 0.1
        T.C[:] = mix(T.C, bc((140, 0, 24), T), sstep(0.1, -0.9, v[:, 2]) * 0.55)
        r = np.hypot(v[:, 0], v[:, 1])
        ang = np.arctan2(v[:, 1], v[:, 0])
        etoile = 0.17 + 0.08 * np.cos(5 * ang)
        cal = (1 - sstep(etoile - 0.04, etoile, r)) * (v[:, 2] > 0.6)
        T.C[:] = mix(T.C, bc((58, 14, 8), T), cal * 0.92)
        T.R[:] = T.R * (1 - cal) + 0.6 * cal
    return f


def specs_zones():
    return {
        "Laque": dict(type="laque", z0=0.3, z1=2.0, bande=(1.96, 0.22), motifs=[motif_panneaux()], ao=0.5),
        "Laque_C": dict(type="laque", z0=1.8, z1=3.0, bande=(2.68, 0.16), motifs=[motif_jupe()], ao=0.45),
        "Laque_Dessus": dict(type="laque", z0=1.8, z1=3.0, ao=0.5),
        "Sapin": dict(type="laque", base=(10, 132, 66), sombre=(2, 60, 30), clair=(112, 238, 160), z0=0.0, z1=0.4,
                      rugo=0.18, ao=0.5),
        "Dessous": dict(type="uni", base=(110, 10, 26), rugo=0.7),
        "Dessous_C": dict(type="uni", base=(150, 14, 32), rugo=0.5),
        "Or": dict(type="or", degrade_z=(0.5, 2.2), motifs=[motif_marche()], ao=0.5),
        "Or_C": dict(type="or", ao=0.45),
        "Perle": dict(type="or", base=(255, 204, 64), clair=(255, 230, 120), rugo=0.14, ao=0.25),
        "Ruban": dict(type="or", base=(255, 188, 44), degrade_z=(0.5, 2.2), motifs=[motif_ruban()], ao=0.45),
        "Ruban_C": dict(type="or", base=(255, 188, 44), motifs=[motif_ruban()], ao=0.5),
        "Noeud": dict(type="satin", base=(255, 192, 46), ao=0.5),
        "Pan": dict(type="satin", boucle=False, base=(255, 192, 46), ao=0.5),
        "Coeur_Noeud": dict(type="or", base=(250, 180, 40), motifs=[motif_coeur_noeud()], ao=0.45),
        "Etoile": dict(type="or", base=(255, 206, 56), eclat=(255, 252, 222), ao=0.3),
        "Grelot": dict(type="or", base=(255, 202, 52), motifs=[motif_grelot()], ao=0.35),
        "Rubis": dict(type="gemme", palette=((140, 0, 20), (236, 20, 52), (255, 160, 170)), ao=0.1),
        "Emeraude": dict(type="gemme", palette=((0, 92, 44), (18, 200, 96), (196, 255, 220)), ao=0.1),
        "Neige": dict(type="neige", ao=0.42, ao_expo=(1.6, 1.25, 0.75)),
        "Glace": dict(type="glace", ao=0.15),
        "Gemme": dict(type="gemme", recto_verso=True, ao=0.1),
        "Houx": dict(type="houx", ao=0.45),
        "Baie": dict(type="peinture", base=(232, 16, 40), eclat=(255, 120, 120), rugo=0.12, ref=0.95,
                     seuil=(0.92, 0.985), motifs=[motif_baies()], ao=0.35),
        "Velours": dict(type="velours", ao=0.5),
        "Velours_C": dict(type="velours", ao=0.45),
    }


def ombre_coloree(C, k):
    """v3 : occlusion « cartoon » : les canaux faibles foncent plus que le canal fort -> ombres saturées
    (rouge -> bordeaux, or -> ambre, neige -> bleu), jamais grises"""
    k = np.clip(k, 0.05, 1.0)[:, None]
    mx = np.maximum(C.max(axis=1, keepdims=True), 1e-4)
    expo = 1.0 + 0.9 * (1.0 - C / mx)
    return C * k ** expo


def peindre(D, specs, tex_s):
    Z = np.rint(D["id"][..., 0] * 255).astype(np.int32)
    P = (D["pos"][..., :3] - 0.5) * ECH
    N = D["nor"][..., :3] * 2 - 1
    N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    # moitiés gauche/droite partagent les mêmes texels : on replie tout sur la moitié x >= 0
    sg = np.where(P[..., 0] < 0, -1.0, 1.0).astype(np.float32)
    P[..., 0] *= sg
    N[..., 0] *= sg
    B = D["bord"][..., 0]
    AO = np.clip(D["ao"][..., 0], 0, 1)
    AT = D["attr"][..., :3] if "attr" in D else np.zeros_like(P)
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
        T = Toile(P[msk], N[msk], B[msk], AO[msk], AT[msk])
        typ = sp.pop("type")
        aof = sp.pop("ao", 0.5)
        motifs = sp.pop("motifs", [])
        aoe = sp.pop("ao_expo", None)
        TYPES[typ](T, **sp)
        for mf in motifs:
            mf(T)
        ao = np.clip(T.AO, 0, 1)
        if aoe is not None:                    # ombre teintée imposée (neige : ombres bleues)
            T.C[:] = T.C * np.clip(1 - aof + aof * ao, 0.05, 1)[:, None] ** np.array(aoe, np.float32)[None, :]
        else:
            T.C[:] = ombre_coloree(T.C, (1 - aof + aof * ao))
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
    img = bpy.data.images.new(PFX + os.path.basename(chemin), w, h, alpha=alpha is not None, float_buffer=False)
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
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(suffixe, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        im = bpy.data.images.load(os.path.join(DOSSIER, "%s_%s.png" % (ID, suffixe)), check_existing=False)
        im.name = PFX + suffixe
        im.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        t.image = im
        return t
    nt.links.new(tex("Couleur", False).outputs[0], b.inputs["Base Color"])
    nt.links.new(tex("Metal", True).outputs[0], b.inputs["Metallic"])
    nt.links.new(tex("Rugosite", True).outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normale", True).outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def mat_neon(nom, couleur, force=6.0):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(couleur)
    b.inputs["Base Color"].default_value = c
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


def angle_max_libre(objs):
    A, B = Vector(CHARNIERE_A), Vector(CHARNIERE_B)
    axe = (B - A).normalized()

    def pres_axe(c):
        d = (c - A) - axe * (c - A).dot(axe)
        return d.length < 0.12
    fixes = [o for n, o in objs.items() if n == "Corps" or SUIT.get(n) == "Corps"]
    mobiles = [o for n, o in objs.items() if n == "Couvercle" or SUIT.get(n) == "Couvercle"]
    t_fixe = bvh(fixes, exclure=pres_axe)
    dernier = 0
    for ang in range(5, 181, 5):
        if t_fixe.overlap(bvh(mobiles, M=mat_ouverture(ang))):
            break
        dernier = ang
    return dernier


def poser_couvercle(objs, angle):
    M = mat_ouverture(angle)
    for n, o in objs.items():
        if n == "Couvercle" or SUIT.get(n) == "Couvercle":
            o.matrix_world = M


# =====================================================================================================  RENDUS
def boite_englobante(objs):
    pts = []
    for o in objs:
        for v in o.data.vertices:
            pts.append(o.matrix_world @ v.co)
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs))), pts


def direction(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def camera_auto(az, el, lens, remplir, res, objs, decal=(0.0, 0.0)):
    """caméra dans la direction (azimut, élévation) qui cadre objs ; remplir = part (x, y) occupée ;
    decal = décalage du centre de l'objet dans l'image (fraction)"""
    sc = SC()
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    cd = bpy.data.cameras.new(PFX + "Cam")
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cam = bpy.data.objects.new(PFX + "Cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    mn, mx, pts = boite_englobante(objs)
    pts = pts[::max(1, len(pts) // 4000)]
    c = (mn + mx) / 2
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
        cx, cy = (x0 + x1) / 2 - 0.5 - decal[0], (y0 + y1) / 2 - 0.5 - decal[1]
        asp = res[1] / res[0]
        cd.shift_x += cx * (1.0 if res[0] >= res[1] else res[0] / res[1])
        cd.shift_y += cy * (asp if res[0] >= res[1] else 1.0)
        k = max((x1 - x0) / remplir[0], (y1 - y0) / remplir[1])
        dist *= 0.35 + 0.65 * k
    return cam, c, d


def lampe(nom, pos, vise, energie, taille, couleur=(1, 1, 1), typ="AREA"):
    d = bpy.data.lights.new(PFX + nom, typ)
    d.energy = energie
    d.color = couleur[:3]
    if typ == "AREA":
        d.size = taille
        d.shape = "DISK"
    elif typ == "SUN":
        d.angle = math.radians(taille)
    else:
        d.shadow_soft_size = taille
    o = bpy.data.objects.new(PFX + nom, d)
    o.visible_camera = False
    SC().collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def monde(fn):
    sc = SC()
    if sc.world is None or not sc.world.name.startswith(PFX):
        sc.world = bpy.data.worlds.new(PFX + "Monde")
    nt = sc.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    fn(nt, bg)


def monde_degrade(bas, haut, force=1.0, p0=0.45, p1=0.8):
    def f(nt, bg):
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
    monde(f)


def monde_studio(bas, haut, force_lum, force_cam=1.0, fond=None):
    """éclairage = dégradé du ciel (force_lum) ; fond vu par la caméra = dégradé d'écran (force_cam)"""
    fb, fh = fond if fond else (bas, haut)

    def f(nt, bg):
        out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.8
        ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = lin(bas), lin(haut)
        nt.links.new(ramp.outputs[0], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = force_lum
        sep2 = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp2 = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Window"], sep2.inputs[0])
        nt.links.new(sep2.outputs["Y"], ramp2.inputs["Fac"])
        ramp2.color_ramp.elements[0].position, ramp2.color_ramp.elements[1].position = 0.0, 1.0
        ramp2.color_ramp.elements[0].color, ramp2.color_ramp.elements[1].color = lin(fb), lin(fh)
        bg2 = nt.nodes.new("ShaderNodeBackground")
        nt.links.new(ramp2.outputs[0], bg2.inputs["Color"])
        bg2.inputs["Strength"].default_value = force_cam
        lp = nt.nodes.new("ShaderNodeLightPath")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
        nt.links.new(bg.outputs[0], mx.inputs[1])
        nt.links.new(bg2.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    monde(f)


def monde_uni(c, force):
    def f(nt, bg):
        bg.inputs["Color"].default_value = lin(c)
        bg.inputs["Strength"].default_value = force
    monde(f)


def nettoyer_studio():
    for o in list(SC().collection.objects):
        if o.name.startswith((PFX + "Studio", PFX + "Cam", PFX + "Lueur", PFX + "Sol")):
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if d is not None and d.users == 0:
                if isinstance(d, bpy.types.Mesh):
                    bpy.data.meshes.remove(d)
                elif isinstance(d, bpy.types.Light):
                    bpy.data.lights.remove(d)
                elif isinstance(d, bpy.types.Camera):
                    bpy.data.cameras.remove(d)


def regler_rendu(ech, transparent=False):
    sc = SC()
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
    sc.view_settings.exposure = 0.0
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"


def sol(couleur, rugo=0.35, damier=None, taille=60, capteur=False):
    bm = bm_boite(-taille, taille, -taille, taille, -0.02, 0.0)
    me = bpy.data.meshes.new(PFX + "Sol")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new(PFX + "Sol")
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rugo
    if damier:
        ch = nt.nodes.new("ShaderNodeTexChecker")
        ch.inputs["Scale"].default_value = damier[2]
        ch.inputs["Color1"].default_value = lin(damier[0])
        ch.inputs["Color2"].default_value = lin(damier[1])
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
        nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = lin(couleur)
    me.materials.append(m)
    o = bpy.data.objects.new(PFX + "Sol", me)
    o.is_shadow_catcher = capteur
    SC().collection.objects.link(o)
    return o


def eclairage_studio(c, d, force=1.0, rim=(0.72, 0.85, 1.0)):
    """clé en haut à gauche (vu de la caméra), contre-jour froid à droite, appoint doux"""
    up = Vector((0, 0, 1))
    r = d.cross(up).normalized() * -1          # droite de la caméra
    lampe("Studio_Cle", c + d * 6.0 - r * 6.0 + up * 7.5, c, 1500 * force, 5.0, (1.0, 0.97, 0.92))
    lampe("Studio_Appoint", c + d * 8.0 + r * 5.0 + up * 1.5, c, 420 * force, 8.0, (0.95, 0.97, 1.0))
    lampe("Studio_Contour", c - d * 6.0 + r * 6.5 + up * 4.0, c, 2600 * force, 3.0, rim)
    lampe("Studio_Dessus", c + up * 9.0 - d * 1.0, c, 250 * force, 8.0)


def rendre(chemin):
    sc = SC()
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    sc.render.filepath = chemin
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("   rendu %.1f s -> %s" % (time.time() - t0, chemin))


def appliquer_neons(objs, couleur, force):
    for n, o in objs.items():
        if n.startswith("Neon_"):
            m = mat_neon(PFX + "NeonRendu_" + n, couleur, force)
            o.data.materials.clear()
            o.data.materials.append(m)


AZ, EL = -35.0, 22.0


def rendus(objs, quoi):
    visibles = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    ech = 32 if RAPIDE else 128
    R = SORTIE_RENDUS
    if "vitrine" in quoi:
        nettoyer_studio()
        regler_rendu(ech)
        monde_studio((190, 214, 250), (70, 140, 245), 0.55, 1.0, fond=((222, 236, 255), (92, 162, 250)))
        sol((214, 226, 248), 0.32, capteur=True)
        appliquer_neons(objs, ACCENT, 3.0)
        cam, c, d = camera_auto(AZ, EL, 50, (0.6, 0.78), (1920, 1080), visibles)
        eclairage_studio(c, d, 1.0)
        rendre(os.path.join(R, "vitrine.png"))
    if "dos" in quoi:
        # v4 : la caisse tourne sur son socle au lobby : on vérifie aussi son dos (même studio que la vitrine)
        nettoyer_studio()
        regler_rendu(ech)
        monde_studio((190, 214, 250), (70, 140, 245), 0.55, 1.0, fond=((222, 236, 255), (92, 162, 250)))
        sol((214, 226, 248), 0.32, capteur=True)
        appliquer_neons(objs, ACCENT, 3.0)
        cam, c, d = camera_auto(AZ + 180, EL, 50, (0.6, 0.78), (1920, 1080), visibles)
        eclairage_studio(c, d, 1.0)
        rendre(os.path.join(R, "dos.png"))
    if "sombre" in quoi:
        nettoyer_studio()
        regler_rendu(ech)
        monde_studio((14, 16, 30), (52, 40, 92), 1.0, 1.0, fond=((12, 12, 24), (48, 36, 86)))
        sol((22, 22, 36), 0.55, capteur=True)
        appliquer_neons(objs, ACCENT, 4.0)
        cam, c, d = camera_auto(AZ, EL, 50, (0.6, 0.78), (1920, 1080), visibles)
        eclairage_studio(c, d, 1.0, (0.6, 0.78, 1.0))
        rendre(os.path.join(R, "vitrine_sombre.png"))
    if "ouverte" in quoi:
        nettoyer_studio()
        regler_rendu(ech)
        poser_couvercle(objs, 110)
        objs["Serrure"].hide_render = True
        monde_degrade((14, 16, 30), (52, 40, 92), 1.0)
        sol((22, 22, 36), 0.55)
        appliquer_neons(objs, RARETE_RENDU, 6.0)
        vis2 = [o for n, o in objs.items() if not n.startswith("Marqueur") and n != "Serrure"]
        cam, c, d = camera_auto(-25, 34, 45, (0.66, 0.84), (1920, 1080), vis2)
        eclairage_studio(c, d, 0.8, (0.6, 0.78, 1.0))
        lc = lin(RARETE_RENDU)[:3]
        lampe("Lueur_Interieur", Vector((0, 0, Z_FOND + 0.5)), Vector((0, 0, 4)), 300, 1.0, lc, typ="POINT")
        lampe("Lueur_Jaillit", Vector((0, -0.3, 3.0)), Vector((0, 2, 5)), 450, 1.2, lc, typ="POINT")
        rendre(os.path.join(R, "ouverte.png"))
        poser_couvercle(objs, 0)
        objs["Serrure"].hide_render = False
    if "gros_plan" in quoi:
        nettoyer_studio()
        regler_rendu(ech)
        monde_studio((205, 226, 255), (96, 160, 250), 0.6, 1.0, fond=((222, 236, 255), (92, 162, 250)))
        sol((232, 240, 255), 0.3, capteur=True)
        appliquer_neons(objs, ACCENT, 3.0)
        # v3 : le détail dont je suis le plus fier = le panneau avant : émeraude sertie d'or au coeur du flocon en
        # relief, perles des pilastres, marche perlée, liseré du socle, étoile-fermoir
        cam, c, d = camera_auto(-24, 12, 85, (0.9, 0.9), (1920, 1080), [objs["Corps"]])
        d = direction(-24, 12)
        cc = Vector((0.85, -1.7, 1.45))
        cam.data.shift_x = cam.data.shift_y = 0
        cam.location = cc + d * 11.0
        cam.rotation_euler = (cc - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = 11.0
        cam.data.dof.aperture_fstop = 5.6
        eclairage_studio(cc, d, 0.75)
        rendre(os.path.join(R, "gros_plan.png"))
        # second gros plan : le noeud, le flocon et son coeur lumineux, les grelots (même cadrage que la v2)
        nettoyer_studio()
        cam, c, d = camera_auto(-28, 16, 85, (0.9, 0.9), (1920, 1080), [objs["Anim_Flocon_C"], objs["Couvercle"]])
        cc = Vector((0, -0.3, 3.55))
        cam.data.shift_x = cam.data.shift_y = 0
        cam.location = cc + d * 6.2
        cam.rotation_euler = (cc - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.use_dof = True
        cam.data.dof.focus_object = objs["Anim_Flocon_C"]
        cam.data.dof.aperture_fstop = 4.0
        eclairage_studio(cc, d, 0.7)
        rendre(os.path.join(R, "gros_plan_noeud.png"))
    if "lobby" in quoi:
        nettoyer_studio()
        regler_rendu(ech)
        monde_degrade((200, 222, 250), (110, 170, 245), 0.9)
        sol(None, 0.45, ((236, 242, 252), (206, 220, 244), 0.25))
        appliquer_neons(objs, ACCENT, 3.0)
        cam, c, d = camera_auto(AZ, 14, 35, (0.42, 0.55), (1920, 1080), visibles)
        lampe("Studio_Soleil", c + Vector((-4, -6, 9)), c, 4.0, 2.0, (1.0, 0.97, 0.9), typ="SUN")
        rendre(os.path.join(R, "lobby.png"))
    if "icone" in quoi:
        nettoyer_studio()
        regler_rendu(32 if RAPIDE else 160, transparent=True)
        monde_uni((110, 118, 136), 0.5)
        appliquer_neons(objs, ACCENT, 3.0)
        cam, c, d = camera_auto(AZ, EL, 35, (0.86, 0.85), (1024, 1024), visibles)
        eclairage_studio(c, d, 1.0)
        brut = os.path.join(TRAVAIL, "icone_brute.png")
        rendre(brut)
        icone(brut, os.path.join(DOSSIER, "icone_%s.png" % ID))
    if "comparaison" in quoi:
        comparaison(os.path.join(R, "comparaison_v3_v4.png"))
    nettoyer_studio()


def distance_px(masque, rmax):
    """distance (px) de chaque pixel au pixel True le plus proche (exacte jusqu'à rmax) -- comme icones.py"""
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
    """rendu 1024 transparent -> contour ENCRE (12 px à 512) -> réduction 512"""
    a = lire_png(source)
    rgb, al = a[..., :3], a[..., 3]
    R = contour * 2
    dist = distance_px(al > 0.5, R + 1)
    oa = np.clip(R + 0.5 - dist, 0, 1)
    enc = c01(ENCRE)[None, None, :]
    out_a = al + oa * (1 - al)
    out_c = (rgb * al[..., None] + enc * (oa * (1 - al))[..., None]) / np.maximum(out_a[..., None], 1e-6)
    h, w = al.shape
    pm = (out_c * out_a[..., None]).reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
    aa = out_a.reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3))
    col = pm / np.maximum(aa, 1e-6)[..., None]
    col[aa < 1e-4] = 0
    sauver_png(cible, col, True, aa)


def comparaison(cible):
    """v3 (gauche) à côté de la v4 (droite), mêmes cadrages, mêmes lumières, sans texte ; 3 rangées : vitrine,
    gros plan du panneau avant, gros plan du noeud (les rendus v3 viennent de caisses_v3/Noel/rendus)"""
    rangees = []
    for nom in ("vitrine.png", "gros_plan.png", "gros_plan_noeud.png"):
        p3, p4 = os.path.join(V3_DOSSIER, "rendus", nom), os.path.join(SORTIE_RENDUS, nom)
        if not (os.path.exists(p3) and os.path.exists(p4)):
            continue
        imgs = []
        for p in (p3, p4):
            a = lire_png(p)[..., :3]
            h, w = a.shape[:2]
            a = a[:h - h % 2, :w - w % 2].reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
            imgs.append(a)
        h = min(i.shape[0] for i in imgs)
        sep = np.ones((h, 8, 3), np.float32) * c01(ENCRE)[None, None, :]
        rangees.append(np.concatenate([imgs[0][:h], sep, imgs[1][:h]], axis=1))
    if not rangees:
        return
    w = min(r.shape[1] for r in rangees)
    sep = np.ones((8, w, 3), np.float32) * c01(ENCRE)[None, None, :]
    morceaux = []
    for r in rangees:
        if morceaux:
            morceaux.append(sep)
        morceaux.append(r[:, :w])
    # (lire_png renvoie les lignes de bas en haut : la 1re rangée doit être la dernière du tableau)
    out = np.concatenate(morceaux[::-1], axis=0)
    sauver_png(cible, out, True)


# =====================================================================================================  EXPORT + FICHE
def exporter_fbx(objs, chemin):
    """les objets prennent leur nom EXACT (Corps, Couvercle...) le temps de l'export"""
    vl = bpy.context.view_layer
    for o in SC().objects:
        o.select_set(False)
    liste = list(objs.items())
    for n, o in liste:
        o.name = n
        o.data.name = n
        o.select_set(True)
    vl.objects.active = liste[0][1]
    for n, o in liste:
        md = o.modifiers.new("Triangule", "TRIANGULATE")
        md.quad_method, md.ngon_method, md.keep_custom_normals = "FIXED", "CLIP", True
    bpy.ops.export_scene.fbx(filepath=chemin, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
                             mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    for n, o in liste:
        o.modifiers.remove(o.modifiers["Triangule"])
        o.name = PFX + n
        o.data.name = PFX + n
    print("   FBX", chemin, os.path.getsize(chemin), "octets")


def verifier_fbx(chemin):
    """réimport dans une scène à part : noms, échelle (distance des charnières), triangles"""
    sc_v = bpy.data.scenes.new(PFX + "Verif")
    avant = set(bpy.data.objects)
    with bpy.context.temp_override(scene=sc_v, view_layer=sc_v.view_layers[0]):
        bpy.ops.import_scene.fbx(filepath=chemin)
    nouveaux = [o for o in bpy.data.objects if o not in avant]
    noms = sorted(o.name for o in nouveaux)
    pos = {}
    for o in nouveaux:
        if o.name.startswith("Marqueur_Charniere"):
            pos[o.name] = sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    dist = (pos["Marqueur_Charniere_A"] - pos["Marqueur_Charniere_B"]).length if len(pos) == 2 else -1
    tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in nouveaux
              if o.type == "MESH" and not o.name.startswith("Marqueur"))
    for o in nouveaux:
        d = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if d is not None and d.users == 0 and isinstance(d, bpy.types.Mesh):
            bpy.data.meshes.remove(d)
    bpy.data.scenes.remove(sc_v)
    print("   réimport FBX :", noms, "charnières A-B = %.3f (attendu 3.2)" % dist, "triangles", tri)
    return noms, dist, tri


def vers_roblox(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


def animations_fiche():
    """v3 : vie sur le socle (attente), secousses, ouverture. « angle » d'une oscillation = amplitude de CHAQUE côté
    (va-et-vient de -angle à +angle, sinusoïde, « duree » = un aller-retour complet)."""
    fl = dict(pivot="Marqueur_Pivot_Flocon_C", axe_roblox=[0, 0, 1])
    anims = []
    for piece in ("Anim_Flocon_C", "Neon_Coeur_C"):
        note = "" if piece == "Anim_Flocon_C" else " (le coeur lumineux tourne avec le flocon : même réglage)"
        anims += [
            dict(piece=piece, type="rotation", angle=360, duree=9.0, vitesse=40, moment="attente", va_et_vient=False,
                 note="v4 : le flocon tourne dans son plan (40 degrés/s) ..." + note, **fl),
            dict(piece=piece, type="oscillation", angle=FLOCON_RAFALE, duree=6.0, moment="attente", va_et_vient=True,
                 phase=0.0, note="v4 : ... et cette oscillation (même axe, même pivot) s'AJOUTE à la rotation : "
                                 "le flocon accélère puis ralentit comme poussé par une brise (vitesse entre 11 et 69 "
                                 "degrés/s, il ne s'arrête jamais et ne repart jamais en arrière)" + note, **fl),
            dict(piece=piece, type="rotation", angle=720, duree=1.2, moment="secousses", va_et_vient=False,
                 note="il tourbillonne pendant les secousses" + note, **fl),
            dict(piece=piece, type="rotation", angle=540, duree=1.0, moment="ouverture", va_et_vient=False,
                 note="dernier tourbillon pendant que le couvercle s'ouvre (ralentit à la fin)" + note, **fl),
        ]
    for cote, phase, phase2 in (("G", 0.0, 0.25), ("D", 0.5, 0.6)):
        gr = dict(piece="Anim_Grelot_%s_C" % cote, pivot="Marqueur_Pivot_Grelot_%s_C" % cote, axe_roblox=[0, 0, 1])
        anims += [
            dict(type="oscillation", angle=GRELOT_BASCULE, duree=2.6, moment="attente", va_et_vient=True,
                 phase=phase, note="le grelot dodeline doucement de gauche à droite (pivot = son centre : sa base "
                                   "ronde tourne sur elle-même dans la neige, seul l'anneau du haut se balance) ; "
                                   "phase = décalage en fraction de période (les 2 grelots ne bougent pas ensemble)",
                 **gr),
            dict(type="oscillation", angle=GRELOT_FRISSON, duree=0.65, moment="attente", va_et_vient=True,
                 phase=phase2, note="v4 : petit frisson rapide qui S'AJOUTE au balancement (même axe, même pivot) : "
                                    "le grelot a l'air de tinter, le mouvement n'est plus mécanique", **gr),
            dict(type="oscillation", angle=26, duree=0.28, moment="secousses", va_et_vient=True, phase=phase,
                 note="il tinte vite pendant les secousses (bon moment pour un son de grelots)", **gr),
        ]
    return anims


def verifier_grelots(objs):
    """v3 : le grelot qui se balance ne doit rien traverser (on ignore sa base, plantée dans la neige)"""
    autres = [o for n, o in objs.items() if (n == "Couvercle" or SUIT.get(n) == "Couvercle")
              and not n.startswith(("Anim_Grelot", "Marqueur"))]
    arbre = bvh(autres)
    axe = Vector((0, -1, 0))                       # = axe Roblox [0, 0, 1]
    res = {}
    for cote, sx in (("G", -1), ("D", 1)):
        o = objs["Anim_Grelot_%s_C" % cote]
        P = pivot_grelot(sx)
        fs = [list(p.vertices) for p in o.data.polygons if p.center.z > P.z]          # moitié haute (la basse tourne sur elle-même)
        libre = 0
        for amp in (4, 8, 12, 16, 20, 26, 30):
            touche = False
            for a in (-amp, amp):
                R = Matrix.Translation(P) @ Matrix.Rotation(math.radians(a), 4, axe) @ Matrix.Translation(-P)
                if arbre.overlap(BVHTree.FromPolygons([R @ v.co for v in o.data.vertices], fs)):
                    touche = True
            if touche:
                break
            libre = amp
        res[cote] = libre
    print("   grelots : balancement libre jusqu'à +/-", res, "degrés")
    # le flocon (+ son coeur) qui tourne ne doit toucher aucun grelot, même penché à +/- GRELOT_BASCULE
    fl = [objs["Anim_Flocon_C"], objs["Neon_Coeur_C"]]
    C = Vector(FLOCON_C)
    contacts = 0
    for af in range(0, 360, 10):
        Rf = Matrix.Translation(C) @ Matrix.Rotation(math.radians(af), 4, axe) @ Matrix.Translation(-C)
        tf = bvh(fl, M=Rf)
        for cote, sx in (("G", -1), ("D", 1)):
            o = objs["Anim_Grelot_%s_C" % cote]
            P = pivot_grelot(sx)
            fs = [list(p.vertices) for p in o.data.polygons]
            amp = GRELOT_BASCULE + GRELOT_FRISSON
            for a in (-amp, 0, amp):
                R = Matrix.Translation(P) @ Matrix.Rotation(math.radians(a), 4, axe) @ Matrix.Translation(-P)
                if tf.overlap(BVHTree.FromPolygons([R @ v.co for v in o.data.vertices], fs)):
                    contacts += 1
    print("   flocon qui tourne contre grelots : %d contacts (0 attendu)" % contacts)
    res["contacts_flocon"] = contacts
    return res


def ecrire_fiche(objs, angle_libre, tex_s, verif):
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite_englobante(list(pieces.values()))
    tri = {n: triangles(o) for n, o in pieces.items()}
    mk = {n: list(sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
          for n, o in objs.items() if n.startswith("Marqueur")}
    A, B = Vector(CHARNIERE_A), Vector(CHARNIERE_B)
    fiche = {
        "id": ID,
        "nom_jeu": "CHRISTMAS CRATE",
        "version": "v4 (mission LOBBY v4, 2026-12-12) : même modèle que la v3 (mêmes pièces, même charnière, mêmes "
                   "marqueurs + Marqueur_Eclat_7_C)",
        "description": "Coffret de Noël royal (même modèle que la v3) : socle vert sapin et or sur pieds boules avec "
                       "un liseré lumineux (Neon_Socle), coffret en laque rouge « bonbon » à filigrane d'or en relief "
                       "cerné de bordeaux (cadres + flocons), une émeraude taillée sertie d'or au coeur de chaque "
                       "flocon, pilastres dorés à perles d'or, marche dorée perlée, couvercle à rang de perles d'or "
                       "serti, coiffé de 4 coussins de neige pailletée qui coulent sur les bords + glaçons (devant, "
                       "sur les flancs et derrière), ruban doré en croix, gros noeud en or satiné à 4 boucles (coeur "
                       "plissé) avec un flocon de cristal de glace qui tourne à la brise (Anim_Flocon_C) autour d'un "
                       "coeur lumineux (Neon_Coeur_C), 2 brins de houx vernis à nervures avec un grelot doré qui se "
                       "balance et frissonne (Anim_Grelot_G_C, Anim_Grelot_D_C), étoile-fermoir dorée à coeur de "
                       "rubis (Serrure), liseré lumineux sous le couvercle (Neon_Fente), fond lumineux "
                       "(Neon_Interieur). Modèle symétrique gauche/droite (les deux moitiés partagent l'atlas).",
        "nouveautes_v4": [
            "atlas refait : densité choisie par zone (panneaux ~117 px/stud au lieu de 63, noeud ~85 au lieu de 55)",
            "noeud en or satiné, coeur plissé, contour bordeaux du filigrane, halo chaud sous Neon_Fente",
            "neige pailletée, houx à nervures, baies à calice, grelots nets, rang de perles sur la jupe du couvercle",
            "glaçons à l'arrière (la caisse tourne au lobby), boucles du noeud plus lisses",
            "Marqueur_Eclat_7_C (pointe d'un glaçon)",
            "animations : flocon « à la brise » (rotation + oscillation sur le même axe, qui s'ajoutent), grelots "
            "qui balancent + frissonnent (deux oscillations qui s'ajoutent) ; le code actuel (Monde.lua et "
            "Ouverture.lua) compose déjà plusieurs entrées d'une même pièce",
            "marqueurs en tétraèdres (4 triangles, même centre, même boîte de 0,1 stud)",
        ],
        "unites": "1 unité Blender = 1 stud. Roblox (x, y, z) = Blender (x, z, -y) : l'avant de la caisse regarde +Z "
                  "dans Roblox (-Y dans Blender). Si l'import n'arrive pas à la bonne taille, multiplier par "
                  "taille_studs.x / largeur importée (contrôle : distance Charniere_A-Charniere_B = 3,2).",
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
            "pieces_qui_tournent": ["Couvercle"] + [n for n, s in SUIT.items() if s == "Couvercle"],
        },
        "serrure": "étoile-fermoir dorée à coeur de rubis, posée sur la fente à l'avant (sur la gâche dorée du "
                   "coffret) : elle saute (en tournoyant) avant l'ouverture",
        "animations": animations_fiche(),
        "effets": {
            "couleur_signature": [255, 46, 86],
            "couleur_secondaire": [255, 196, 70],
            "couleur_neons_attente": [255, 205, 96],
            "eclats": [n for n in sorted(mk) if n.startswith("Marqueur_Eclat_")],
            "lueur": "Marqueur_Lueur",
            "jaillissement": "Marqueur_Jaillissement",
            "ambiance": "En attente : quelques flocons de neige qui tombent doucement autour de la caisse et de "
                        "petites paillettes d'or qui scintillent sur les Marqueur_Eclat_* ; lumière douce or chaud "
                        "(255, 205, 96) au Marqueur_Lueur. À l'ouverture : un jaillissement de lumière de la couleur "
                        "de la rareté depuis Marqueur_Jaillissement, une gerbe de flocons blancs, de confettis rouges "
                        "et verts et de paillettes d'or, et un tintement de grelots pendant les secousses.",
            "note_neons": "Les néons en attente (lobby et menu) rendent mieux en OR CHAUD (couleur_neons_attente) "
                          "qu'en rouge : sur la laque rouge, un néon rose-rouge se perd. À l'ouverture, tous les "
                          "Neon_* prennent la couleur de la rareté sortie.",
        },
        "suit": {"Anim_Flocon_C": "Couvercle (il s'ouvre avec le couvercle : appliquer la même rotation de "
                                  "charnière à la pièce ET à son pivot ; l'axe du flocon tourne aussi avec le couvercle)",
                 "Neon_Coeur_C": "Couvercle (centré sur le pivot du flocon ; il tourne avec lui, voir animations)",
                 "Anim_Grelot_G_C": "Couvercle (pivot Marqueur_Pivot_Grelot_G_C, qui suit aussi le couvercle)",
                 "Anim_Grelot_D_C": "Couvercle (pivot Marqueur_Pivot_Grelot_D_C, qui suit aussi le couvercle)",
                 "Marqueur_Eclat_*_C": "Couvercle",
                 "Neon_Fente": "Corps", "Neon_Interieur": "Corps", "Neon_Socle": "Corps"},
        "textures": {"Couleur": "%s_Couleur.png" % ID, "Normale": "%s_Normale.png" % ID,
                     "Rugosite": "%s_Rugosite.png" % ID, "Metal": "%s_Metal.png" % ID,
                     "sur": list(TEXTUREES),
                     "note": "un seul atlas 1024 pour les %d pièces texturées (SurfaceAppearance identique) ; normale "
                             "tangente OpenGL (Y+) ; Metal <= 0,3 (l'or est peint) ; les Neon_* n'ont pas de texture"
                             % len(TEXTUREES),
                     "studs_par_pixel": round(tex_s, 4)},
        "accent_vitrine": list(ACCENT),
        "grelots_balancement_libre_deg": INFOS.get("grelots_libres_deg"),
        "triangles_total": sum(tri.values()),
        "verification_fbx": {"objets": verif[0], "distance_charnieres": round(verif[1], 4),
                             "triangles": verif[2]},
    }
    for n, o in pieces.items():
        e = {"triangles": tri[n]}
        if n == "Corps":
            e["role"] = "fixe (tout ce qui ne bouge pas)"
        elif n == "Couvercle":
            e["role"] = "s'ouvre autour de la charnière (avec le noeud, la neige, les glaçons, le houx)"
        elif n == "Serrure":
            e["role"] = "saute à l'ouverture (étoile-fermoir)"
        elif n.startswith("Anim_"):
            e["role"] = "pièce animée (voir animations) ; texturée (même atlas)"
            e["suit"] = SUIT.get(n)
        else:
            e["role"] = "Neon : le jeu choisit la couleur (rareté)"
            e["suit"] = SUIT.get(n, "Corps")
        pmn, pmx, _ = boite_englobante([o])
        e["centre_blender"] = [round(x, 3) for x in (pmn + pmx) / 2]
        fiche["pieces"][n] = e
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    return fiche


# =====================================================================================================  PRINCIPAL
def finaliser_materiaux(objs):
    mc = mat_cuit()
    for n, o in objs.items():
        if n in TEXTUREES:
            o.data.materials.clear()
            o.data.materials.append(mc)
        elif n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon(PFX + "Neon", ACCENT, 4.0))


def tout_headless():
    t0 = time.time()
    os.makedirs(os.path.join(DOSSIER, "rendus"), exist_ok=True)
    os.makedirs(TRAVAIL, exist_ok=True)
    for o in list(bpy.data.objects):            # scène d'usine : cube, caméra, lampe
        bpy.data.objects.remove(o, do_unlink=True)
    objs = construire_tout()
    if "--geo" in ARGS:
        if "--apercu" in ARGS:
            q = ARGS[ARGS.index("--apercu") + 1].split(",") if len(ARGS) > ARGS.index("--apercu") + 1 and not ARGS[ARGS.index("--apercu") + 1].startswith("--") else ["vitrine"]
            rendus(objs, q)
        return
    tex = [objs[n] for n in TEXTUREES]
    # les grelots sont chacun d'un seul côté : pas de coupe ; le gauche est refait en miroir du droit (mêmes UV)
    sym = [objs[n] for n in TEXTUREES if not n.startswith("Anim_Grelot")]
    for o in sym:
        couper_moitie(o)
    uv_atlas([o for o in tex if o is not objs["Anim_Grelot_G_C"]])
    for o in sym:
        miroir_uv(o)
    copier_miroir(objs["Anim_Grelot_D_C"], objs["Anim_Grelot_G_C"])
    s = taille_texel(tex)
    print("   texel : %.4f stud/px (%.0f px/stud)" % (s, 1 / s))
    if "--bilan-uv" in ARGS:
        bilan_uv(tex)
        print("   triangles après coupe + miroir :", {n: triangles(objs[n]) for n in TEXTUREES},
              sum(triangles(o) for n, o in objs.items() if not n.startswith("Marqueur")),
              "+ marqueurs", sum(triangles(o) for n, o in objs.items() if n.startswith("Marqueur")))
        for n in ("Couvercle", "Corps"):
            at = objs[n].data.attributes.get("Peinture")
            if at is None:
                print("   attribut Peinture ABSENT sur", n)
            else:
                a = np.empty(len(at.data) * 4, np.float32)
                at.data.foreach_get("color", a)
                a = a.reshape(-1, 4)
                print("   attribut Peinture sur %s : %s, %d sommets, max %s" % (n, at.domain, len(a), a.max(axis=0)))
        return
    ecarter = [[objs["Serrure"]], [o for n, o in objs.items() if (n == "Couvercle" or SUIT.get(n) == "Couvercle")
                                   and not n.startswith("Marqueur")]]
    if not SC().world:
        SC().world = bpy.data.worlds.new(PFX + "Monde")
    npz = os.path.join(TRAVAIL, "donnees.npz")
    D = None
    if "--repeindre" in ARGS and os.path.exists(npz):
        # repart des cartes cuites ET des UV sauvées avec elles (le rangement des îlots UV de Blender varie un peu
        # d'un lancement à l'autre : on remet les UV exactes de la cuisson, sinon la texture serait mélangée)
        Z = dict(np.load(npz))
        ok = True
        for n in TEXTUREES:
            uv = Z.get("uv_" + n)
            me = objs[n].data
            if uv is None or len(me.uv_layers.active.data) * 2 != uv.size:
                ok = False
                break
            # même ordre des sommets ? (sinon les UV gardées tomberaient sur d'autres faces)
            lp = Z.get("lp_" + n)
            if lp is None or lp.shape != positions_boucles(objs[n]).shape or \
                    not np.allclose(lp, positions_boucles(objs[n]), atol=1e-4):
                ok = False
                break
        if ok:
            for n in TEXTUREES:
                objs[n].data.uv_layers.active.data.foreach_set("uv", Z["uv_" + n].ravel())
            D = {k: v for k, v in Z.items() if not k.startswith(("uv_", "lp_"))}
            print("   cartes cuites + UV reprises de", npz)
        else:
            print("   cartes gardées incompatibles (géométrie changée) : on recuit")
    if D is None:
        D = cuire_donnees(tex, ecarter)
        if "--debug" in ARGS:
            uvs = {}
            for n in TEXTUREES:
                a = np.empty(len(objs[n].data.uv_layers.active.data) * 2, np.float32)
                objs[n].data.uv_layers.active.data.foreach_get("uv", a)
                uvs["uv_" + n] = a
                uvs["lp_" + n] = positions_boucles(objs[n])
            np.savez_compressed(npz, **D, **uvs)
    # v4 : l'attribut Peinture a servi (carte « attr ») : on le retire (le FBX reste comme en v3, sans couleurs)
    for o in objs.values():
        at = o.data.attributes.get("Peinture")
        if at is not None:
            o.data.attributes.remove(at)
    C, R, M, Nrm = peindre(D, specs_zones(), s)
    sauver_png(os.path.join(DOSSIER, ID + "_Couleur.png"), C, True)
    sauver_png(os.path.join(DOSSIER, ID + "_Rugosite.png"), np.repeat(R[..., None], 3, -1), False)
    sauver_png(os.path.join(DOSSIER, ID + "_Metal.png"), np.repeat(M[..., None], 3, -1), False)
    sauver_png(os.path.join(DOSSIER, ID + "_Normale.png"), Nrm, False)
    finaliser_materiaux(objs)
    angle = angle_max_libre(objs)
    print("   ouverture libre jusqu'à %d°" % angle)
    INFOS["grelots_libres_deg"] = verifier_grelots(objs)
    if "--sans-fbx" not in ARGS:
        chemin = os.path.join(DOSSIER, "Caisse_%s.fbx" % ID)
        exporter_fbx(objs, chemin)
        verif = verifier_fbx(chemin)
        f = ecrire_fiche(objs, angle, s, verif)
        print("   fiche : %s, %d triangles" % (json.dumps(f["taille_studs"]), f["triangles_total"]))
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_FINAL, copy=True)
    quoi = ["vitrine", "dos", "sombre", "ouverte", "gros_plan", "lobby", "icone", "comparaison"]
    for a in ARGS:
        if a.startswith("--rendus"):
            pass
    if "--rendus" in ARGS:
        quoi = ARGS[ARGS.index("--rendus") + 1].split(",")
    if "--sans-rendus" not in ARGS:
        rendus(objs, quoi)
    print("NOEL v4 fini en %.0f s" % (time.time() - t0))


def importer_final():
    """EN DIRECT : remplace l'aperçu par le modèle texturé sauvé par le passage en arrière-plan"""
    preparer_scene()
    nettoyer()
    with bpy.data.libraries.load(BLEND_FINAL, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(PFX) and not n.startswith((PFX + "Cam", PFX + "Studio",
                                                                                         PFX + "Lueur", PFX + "Sol"))]
    for o in dst.objects:
        if o is not None:
            COL().objects.link(o)
    print("importé :", sorted(o.name for o in dst.objects if o))


if __name__ == "__main__":
    preparer_scene()
    tout_headless()
