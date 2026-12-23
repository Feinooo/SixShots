# -*- coding: utf-8 -*-
"""Ailes neutres du Mosquito, pour ses 4 couleurs :  blender -b --factory-startup -P ailes_neutres.py
Les 8 pièces d'aile de Sheriff_Mosquito.fbx portent un dégradé fumé -> grenat en couleurs de sommet. Dans Roblox il se MULTIPLIE avec la
couleur de la pièce : une aile claire, verte ou bleue y est impossible. Ici : mêmes maillages, mêmes places, mêmes repères, dégradé en gris clair.
-> Ailes_Neutres.fbx (relu et comparé à l'original à la fin). Lecture seule sur blender/moustique/."""
import bpy, os
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, "..", "..", "moustique", "sheriff", "Sheriff_Mosquito.fbx"); OUT = os.path.join(ICI, "Ailes_Neutres.fbx")


def gris(c):
    y = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]          # même formule que rendre.py : 0,70 à la racine, 1,0 au milieu de l'aile
    return 0.70 + 0.30 * min(1.0, max(0.0, (y - 0.19) / 0.22))


def lire(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
    return {o.name: o for o in bpy.data.objects}


def releve(objs):
    return {n: (np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]), [tuple(p.vertices) for p in o.data.polygons]) for n, o in objs.items() if o.type == "MESH"}


o1 = lire(SRC); garde = [n for n in o1 if n.startswith(("Membrane_", "Nervure_", "Marqueur_"))]
avant = {n: v for n, v in releve(o1).items() if n in garde}
for n, o in o1.items():
    if n not in garde:
        bpy.data.objects.remove(o, do_unlink=True); continue
    o.select_set(True)
    if n.startswith(("Membrane_", "Nervure_")):
        for x in o.data.color_attributes[0].data:
            g = gris(tuple(x.color_srgb)[:3]); x.color_srgb = (g, g, g, 1)
bpy.context.view_layer.objects.active = bpy.data.objects[garde[0]]
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                         apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
o2 = lire(OUT); apres = releve(o2)
ecart = max(np.abs(avant[n][0] - apres[n][0]).max() for n in avant)
faces = all(avant[n][1] == apres[n][1] for n in avant)
c = np.array([tuple(x.color_srgb)[:3] for n, o in o2.items() if n.startswith(("Membrane_", "Nervure_")) for x in o.data.color_attributes[0].data])
print("AILES : %d objets (attendu %d), écart max %.5f mm, faces identiques %s, gris de %.2f à %.2f, teinte max %.4f" % (
    len(apres), len(avant), ecart * 1000, faces, c.min(), c.max(), (c.max(1) - c.min(1)).max()))
