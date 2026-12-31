# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau LAST TRAIN : LA CUISSON. Appelée par build_lasttrain.py (étape « textures »). Écrit _cache/ pour la peinture :
  geo.npz    les faces dessinées de l'atlas (uv, positions, normales, matière, pièce, densité)
  ombre.npy  occlusion (0 = au fond d'un creux, 1 = dégagé), cuite par Cycles
  arete.npy  0 sur un plat, 1 sur une arête vive (saillante ou rentrante ; l'ombre fait le tri)
Les pièces mobiles sont cuites seules : une roue ne garde pas l'ombre d'une pièce devant laquelle elle tourne.
"""
import bpy, os, time
import numpy as np
RES = 2048


def materiau(quoi, image):
    m = bpy.data.materials.new("cuisson_" + quoi)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, e = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
    l.new(e.outputs[0], o.inputs[0])
    if quoi == "ombre":
        a = n.new("ShaderNodeAmbientOcclusion")
        a.samples = 16
        a.inputs["Distance"].default_value = 0.11
        l.new(a.outputs["AO"], e.inputs[0])
    else:
        b, g, d = n.new("ShaderNodeBevel"), n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeVectorMath")
        b.samples = 12
        b.inputs["Radius"].default_value = 0.0075
        d.operation = "DOT_PRODUCT"
        l.new(b.outputs[0], d.inputs[0])
        l.new(g.outputs["True Normal"], d.inputs[1])
        l.new(d.outputs["Value"], e.inputs[0])
    t = n.new("ShaderNodeTexImage")
    t.image = image
    n.active = t
    return m


def cuire(B, objs):
    t0 = time.time()
    os.makedirs(B.CACHE, exist_ok=True)
    G = B.GEO
    S = bpy.context.scene
    S.render.engine = "CYCLES"
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = "OPTIX"
        cp.get_devices()
        for d in cp.devices:
            d.use = d.type != "CPU"
        S.cycles.device = "GPU"
    except Exception as e:
        print("GPU :", e)
    S.cycles.samples = 24
    S.cycles.use_denoising = False
    S.render.bake.margin = 0
    S.render.bake.use_clear = False
    for o in objs.values():
        o.select_set(False)
        o.hide_render = True
    vide = bpy.data.materials.new("vide")
    uni = {}
    for n in B.PIECES:                              # chaque pièce en deux : ce qu'on dessine, et le reste (qui fait seulement de l'ombre)
        for quoi, k in (("dessin", ~G[n]["copie"]), ("reste", G[n]["copie"])):
            if k.any():
                o = bpy.data.objects.new(n + "_" + quoi, B.maillage(n + "_" + quoi, G[n], vide, k))
                S.collection.objects.link(o)
                o.hide_render = True
                uni[(n, quoi)] = o
    groupes = [(B.FIXES, B.FIXES + ["Corps_RoueA", "Corps_RoueB"]), (["Corps_RoueA"], ["Corps_RoueA"]), (["Corps_Bielle"], ["Corps_Bielle"])]
    for quoi in ("ombre", "arete"):
        im = bpy.data.images.new(quoi, RES, RES, float_buffer=True, alpha=False)
        im.colorspace_settings.name = "Non-Color"
        im.pixels.foreach_set(np.ones(RES * RES * 4, np.float32))
        m = materiau(quoi, im)
        for dessines, visibles in groupes:
            for (n, q), o in uni.items():
                o.hide_render = n not in visibles
                o.select_set(False)
            for n in dessines:
                o = uni[(n, "dessin")]
                o.data.materials[0] = m
                o.select_set(True)
                bpy.context.view_layer.objects.active = o
            bpy.ops.object.bake(type="EMIT")
        a = np.empty(RES * RES * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(RES, RES, 4)[..., 0]
        if quoi == "arete":
            a = np.clip((1 - a) / 0.10, 0, 1)
        np.save(os.path.join(B.CACHE, quoi + ".npy"), np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))
        print("  cuisson %s : %.0f s" % (quoi, time.time() - t0))
    D = {k: [] for k in ("uv", "pos", "nor", "mat", "piece", "dens")}
    for i, n in enumerate(B.PIECES):
        g = G[n]
        k = ~g["copie"]
        D["uv"].append(g["uv"][k]); D["pos"].append(g["pos"][g["faces"][k]]); D["nor"].append(g["nor"][k]); D["mat"].append(g["mat"][k])
        D["piece"].append(np.full(k.sum(), i)); D["dens"].append(np.array([B.PLACE[p][2] for p, c in zip(g["pl"], g["copie"]) if not c]))
    np.savez_compressed(os.path.join(B.CACHE, "geo.npz"), pieces=np.array(B.PIECES), **{k: np.concatenate(v) for k, v in D.items()})
