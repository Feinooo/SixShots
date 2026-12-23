# -*- coding: utf-8 -*-
"""L'eau du Water Gun, neutre, pour ses 4 couleurs :  blender -b --factory-startup -P eau_neutre.py
Son bleu est dans les couleurs de sommet, et Roblox les MULTIPLIE par la couleur de la pièce : une limonade y resterait verte. Ici le
dégradé devient gris (sombre au fond, blanc en surface) et le jeu donne la teinte (CouleursSkins). Lecture seule sur blender/watergun/."""
import bpy, os
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, "..", "..", "watergun", "WaterGun_Jeu.fbx"); OUT = os.path.join(ICI, "Eau_Neutre.fbx")


def lire(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f)
    return {o.name: o for o in bpy.data.objects}


o1 = lire(SRC)
lum = {}
for n, o in list(o1.items()):
    if o.type != "MESH" or not n.startswith("Eau_"):
        bpy.data.objects.remove(o, do_unlink=True); del o1[n]; continue
    o.select_set(True)
    lum[n] = np.array([sum(a * b for a, b in zip(tuple(x.color_srgb)[:3], (0.25, 0.55, 0.20))) for x in o.data.color_attributes[0].data])
tout = np.concatenate(list(lum.values())); bas, haut = np.percentile(tout, 1), np.percentile(tout, 99)
print("EAU luminance %.3f .. %.3f" % (bas, haut), len(o1), "pièces")
for n, o in o1.items():
    for x, v in zip(o.data.color_attributes[0].data, lum[n]):
        u = min(1.0, max(0.0, (v - bas) / (haut - bas)))
        g = 0.58 + 0.42 * u ** 0.8
        x.color_srgb = (g, g, g, 1)
bpy.context.view_layer.objects.active = next(iter(o1.values()))
tailles = {n: tuple(round(v, 5) for v in o.dimensions) for n, o in o1.items()}
bpy.ops.export_scene.fbx(filepath=OUT, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                         apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
o2 = lire(OUT)
print("EAU objets", len(o2), "attendu", len(tailles), "écart", max(max(abs(a - b) for a, b in zip(tailles[n], o2[n].dimensions)) for n in tailles))
