# -*- coding: utf-8 -*-
"""
SIX SHOTS : Andromeda_Effets.fbx (ReplicatedStorage.AndromedaEffets, lu par OutilsPremium.gabarits) et fiche.json, à partir de formes.py.
    bash C:/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh <ce fichier>
Repère Blender : -Y l'avant, +Z le haut, 1 unité = 1 stud. Dans le jeu : (x, y, z) -> (-x, z, y).
Couleurs de sommet en gris (« Couleur »), teintées par le code. Aucune texture.
"""
import bpy
import json
import os
import sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
sys.dont_write_bytecode = True
from formes import formes

FBX = os.path.join(D, "Andromeda_Effets.fbx")
LISSES = {"Bille"}


def objet(nom, v, t, g, mat):
    b = np.stack([-v[:, 0], v[:, 2], v[:, 1]], 1)            # jeu -> Blender
    me = bpy.data.meshes.new(nom)
    me.from_pydata(b.tolist(), [], t.tolist())
    at = me.color_attributes.new("Couleur", "BYTE_COLOR", "CORNER")
    c = np.ones((len(t) * 3, 4))
    c[:, :3] = np.clip(g, 0, 1).reshape(-1, 1)
    at.data.foreach_set("color_srgb", c.ravel())
    for p in me.polygons:
        p.use_smooth = nom in LISSES
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    return o, b


for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o, do_unlink=True)
mat = bpy.data.materials.new("Andromeda_Blanc")
fiche, total = {"repere": "Blender : -Y l'avant, +Z le haut, 1 = 1 stud. Dans le jeu : (-x, z, y).", "objets": {}}, 0
premier = None
for nom, (v, t, g) in formes().items():
    o, b = objet(nom, v, t, g, mat)
    premier = premier or o
    nul = sum(1 for p in o.data.polygons if p.area < 1e-9)
    assert nul == 0, (nom, nul)
    fiche["objets"][nom] = {"triangles": len(t), "min": np.round(b.min(0), 4).tolist(), "max": np.round(b.max(0), 4).tolist()}
    total += len(t)
    print("  %-20s %5d triangles" % (nom, len(t)))
c = .005
cube = np.array([(x, y, z) for x in (-c, c) for y in (-c, c) for z in (-c, c)])
faces = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 1, 0), "Avant": (0, 0, -1)}.items():
    objet("Marqueur_" + nom, cube + np.array(p, float), faces, np.ones((12, 3)), mat)
with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as h:
    json.dump(fiche, h, ensure_ascii=False, indent=1)
for o in bpy.context.scene.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = premier
bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                         apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
print("EXPORT", FBX, os.path.getsize(FBX), "octets,", total, "triangles")
