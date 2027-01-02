# -*- coding: utf-8 -*-
"""
Fabrique les deux modèles d'effets du bundle SWITCHBACK à partir de forme.py (les contours relevés sur la photo redressée du vrai couteau) :
    folded/Switchback_Effets.fbx             -> ReplicatedStorage.SwitchbackEffets
    fanned_out/SheriffSwitchback_Effets.fbx  -> ReplicatedStorage.SheriffSwitchbackEffets
    bash blender/bundles/lancer_blender.sh docs/skins_v2/finishers/folded/objets.py
Repère : jeu (x, y, z) -> Blender (-x, z, y), 1 = 1 stud. Couleurs dans les sommets (gris, sRGB) : Roblox les multiplie par Color. Aucune texture.
Les normales sont posées une à une (chanfreins nets, arrondis lisses). Trois petits marqueurs donnent le repère : ne pas les supprimer.
"""
import bpy
import os
import sys
import numpy as np
sys.dont_write_bytecode = True
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import mailles

R = np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float)


def objet(nom, V, G, N, mat):
    V, N = V @ R.T, N @ R.T
    cle, v, ind = {}, [], []
    for p in V.reshape(-1, 3):
        k = tuple(np.round(p, 4))
        if k not in cle:
            cle[k] = len(v)
            v.append(tuple(float(x) for x in p))
        ind.append(cle[k])
    F, garde = [], []
    for i in range(len(V)):
        t = tuple(ind[3 * i:3 * i + 3])
        if len(set(t)) == 3:
            F.append(t)
            garde.append(i)
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], F)
    assert len(me.polygons) == len(F), nom
    a = me.color_attributes.new("Couleur", "BYTE_COLOR", "CORNER")
    a.data.foreach_set("color_srgb", [x for i in garde for g in G[i] for x in (float(min(g, 1)),) * 3 + (1.0,)])
    for p in me.polygons:
        p.use_smooth = True
    n = N[garde].reshape(-1, 3)
    me.normals_split_custom_set([tuple(float(x) for x in q / max(np.linalg.norm(q), 1e-9)) for q in n])
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    return len(F), len(V) - len(F)


def main():
    for qui, fbx in (("folded", "Switchback_Effets.fbx"), ("fanned_out", "SheriffSwitchback_Effets.fbx")):
        for o in list(bpy.context.scene.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        mat = bpy.data.materials.get("SB_Blanc") or bpy.data.materials.new("SB_Blanc")
        total = 0
        for nom, (V, G, N) in mailles.charger(qui).items():
            n, nuls = objet(nom, V, G, N, mat)
            total += n
            print("  %-14s %5d triangles%s" % (nom, n, "  (%d triangles nuls retirés)" % nuls if nuls else ""))
        for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 0, 1), "Avant": (0, -1, 0)}.items():
            c = .005
            s = [(x, y, z) for x in (-c, c) for y in (-c, c) for z in (-c, c)]
            f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
            me = bpy.data.meshes.new("Marqueur_" + nom)
            me.from_pydata([tuple(a + b for a, b in zip(p, q)) for q in s], [], f)
            me.materials.append(mat)
            o = bpy.data.objects.new("Marqueur_" + nom, me)
            bpy.context.scene.collection.objects.link(o)
        for o in bpy.context.scene.objects:
            o.select_set(True)
        p = os.path.join(D, "..", qui, fbx)
        bpy.ops.export_scene.fbx(filepath=p, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                                 apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
        print("EXPORT", fbx, total, "triangles,", os.path.getsize(p), "octets")


main()
