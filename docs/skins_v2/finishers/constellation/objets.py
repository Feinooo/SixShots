# -*- coding: utf-8 -*-
"""
SheriffAndromeda_Effets.fbx et fiche.json : les volumes de formes.py, passés par Blender (à lancer par la file commune, en tâche de fond) :
    bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh C:/Users/User/Documents/SixShots/docs/skins_v2/finishers/constellation/objets.py
Repère de Blender : (-x, z, y) du jeu. Couleurs de sommet « Couleur », normales de formes.py. Trois repères Marqueur_*.
Relit ensuite le FBX et vérifie : noms, triangles, boîtes, couleurs.
"""
import json
import os
import sys
import bpy
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.join(D, "SheriffAndromeda_Effets.fbx")
sys.path.insert(0, D)
sys.dont_write_bytecode = True
import formes

bpy.ops.wm.read_factory_settings(use_empty=True)
mat = bpy.data.materials.new("Andromeda_Blanc")


def objet(nom, V, T, C, N):
    V = np.stack([-V[:, 0], V[:, 2], V[:, 1]], 1)
    N = np.stack([-N[..., 0], N[..., 2], N[..., 1]], -1)
    # (x retourné, puis y et z échangés : deux miroirs, le sens des triangles ne change pas)
    me = bpy.data.meshes.new(nom)
    me.from_pydata(V.tolist(), [], T.tolist())
    me.materials.append(mat)
    at = me.color_attributes.new("Couleur", "BYTE_COLOR", "CORNER")
    c = np.concatenate([C, np.ones(C.shape[:2] + (1,))], -1).reshape(-1, 4)
    for i, x in enumerate(at.data):
        x.color_srgb = c[i]
    me.polygons.foreach_set("use_smooth", [True] * len(T))
    me.normals_split_custom_set(N.reshape(-1, 3).tolist())
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    assert ((f * N.mean(1)).sum(1) > 0).mean() > .97, nom + " : faces à l'envers"
    nuls = int((np.linalg.norm(f, axis=1) < 1e-9).sum())
    print("  %-14s %5d triangles%s" % (nom, len(T), "  !!! %d nuls" % nuls if nuls else ""))
    return {"triangles": len(T), "min": np.round(V.min(0), 4).tolist(), "max": np.round(V.max(0), 4).tolist()}


fiche = {"repere": "Blender -> jeu : (-x, z, y). Planète de rayon 1, pôles vers le haut ; étoile et rond de la tête de 1, face à l'avant ; trait de 1, debout.", "objets": {}}
for nom, (S, T, C, N) in formes.formes().items():
    fiche["objets"][nom] = objet(nom, S, T, C, N)
for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 1, 0), "Avant": (0, 0, -1)}.items():
    S, T = formes.geode(1)
    objet("Marqueur_" + nom, S * .005 + np.array(p), T, np.ones((len(T), 3, 3)), formes.normales(S, T))
json.dump(fiche, open(os.path.join(D, "fiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for o in bpy.context.scene.objects:
    o.select_set(True)
bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                         apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
print("EXPORT", os.path.getsize(FBX), "octets")

# ------------------------------------------------------------------ relecture
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX, colors_type="SRGB")
lus = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
pire = 0
for nom, q in fiche["objets"].items():
    o = lus[nom]
    V = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    assert len(o.data.polygons) == q["triangles"], nom
    pire = max(pire, np.abs(V.min(0) - q["min"]).max(), np.abs(V.max(0) - q["max"]).max())
    assert o.data.color_attributes, nom + " sans couleurs"
    a = np.array([list(x.color_srgb)[:3] for x in o.data.color_attributes[0].data]).mean(0)
    b = formes.formes.__globals__.setdefault("_F", formes.formes())[nom][2].reshape(-1, 3).mean(0)
    assert np.abs(a - b).max() < .01, (nom, a, b)
for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 0, 1), "Avant": (0, -1, 0)}.items():
    o = lus["Marqueur_" + nom]
    assert np.abs(np.array([o.matrix_world @ v.co for v in o.data.vertices]).mean(0) - p).max() < 1e-3, nom
print("RELU :", len(lus), "objets, boîtes à %.4f près, couleurs justes" % pire)
