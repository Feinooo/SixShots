# -*- coding: utf-8 -*-
"""Moustiques et ailes de la Reine, neutres, pour les 4 couleurs du Mosquito :  blender -b --factory-startup -P effets_neutres.py
Même raison que ailes_neutres.py : leurs couleurs de sommet (rouge, grenat) se multiplient avec la couleur de la pièce dans Roblox.
Ici les parties lumineuses deviennent blanches, le corps gris sombre : le jeu donne la teinte. Lecture seule sur blender/moustique/."""
import bpy, os
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, "..", "..", "moustique", "effets", "Mosquito_Effets.fbx"); OUT = os.path.join(ICI, "Effets_Neutres.fbx")
NOMS = ("Moustique", "Reine_Membrane_", "Reine_Nervure_")


def lire(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
    return {o.name: o for o in bpy.data.objects}


def gris(n, c):
    v = max(c[:3])
    if n.startswith("Reine_"):
        return 0.70 + 0.30 * min(1.0, max(0.0, (v - 0.45) / 0.35))
    if "Aile" in n:
        return 0.82 + 0.18 * min(1.0, max(0.0, (v - 0.6) / 0.4))
    return 0.24 + 0.76 * min(1.0, max(0.0, (v - 0.32) / 0.6))


o1 = lire(SRC)
for n, o in list(o1.items()):
    if o.type != "MESH" or not (n.startswith(NOMS) or n.startswith("Marqueur_")):
        bpy.data.objects.remove(o, do_unlink=True); del o1[n]; continue
    o.select_set(True)
    if n.startswith(NOMS):
        a = np.array([tuple(x.color_srgb)[:3] for x in o.data.color_attributes[0].data])
        for x in o.data.color_attributes[0].data:
            g = gris(n, tuple(x.color_srgb)); x.color_srgb = (g, g, g, 1)
        b = np.array([x.color_srgb[0] for x in o.data.color_attributes[0].data])
        print("NEUTRE %-18s max avant %.2f..%.2f  gris %.2f..%.2f" % (n, a.max(1).min(), a.max(1).max(), b.min(), b.max()))
bpy.context.view_layer.objects.active = next(iter(o1.values()))
tailles = {n: tuple(round(v, 5) for v in o.dimensions) for n, o in o1.items()}
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                         apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
o2 = lire(OUT)
print("NEUTRE objets", len(o2), "attendu", len(tailles), "écart", max(max(abs(a - b) for a, b in zip(tailles[n], o2[n].dimensions)) for n in tailles))
