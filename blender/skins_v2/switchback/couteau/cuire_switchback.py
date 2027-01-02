# -*- coding: utf-8 -*-
"""SWITCHBACK : LA CUISSON (étape « cuire » de build_switchback.py). Écrit _cache/ pour la peinture :
  geo.npz (faces dessinées : uv, positions, normales, matière, pièce, densité) ; ombre.npy (0 = au fond d'un creux) ; arete.npy (1 = arête vive).
Chaque groupe mobile est cuit seul : il ne garde pas l'ombre d'une pièce devant laquelle il tourne. 24 échantillons, moins d'une minute."""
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
        a.inputs["Distance"].default_value = 0.07
        l.new(a.outputs["AO"], e.inputs[0])
    else:
        b, g, d = n.new("ShaderNodeBevel"), n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeVectorMath")
        b.samples = 12
        b.inputs["Radius"].default_value = 0.0055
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
    for g in G.values():
        g["garde"] = np.array([not c and not p.startswith("cache") for c, p in zip(g["copie"], g["pl"])])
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
    for n in B.PIECES:
        for quoi, k in (("dessin", G[n]["garde"]), ("reste", ~G[n]["garde"])):
            if k.any():
                o = bpy.data.objects.new(n + "_" + quoi, B.maillage(n + "_" + quoi, G[n], [vide], k))
                S.collection.objects.link(o)
                o.hide_render = True
                uni[(n, quoi)] = o
    for quoi in ("ombre", "arete"):
        im = bpy.data.images.new(quoi, RES, RES, float_buffer=True, alpha=False)
        im.colorspace_settings.name = "Non-Color"
        im.pixels.foreach_set(np.ones(RES * RES * 4, np.float32))
        m = materiau(quoi, im)
        for noms in B.GROUPES.values():
            for (n, q), o in uni.items():
                o.hide_render = n not in noms
                o.select_set(False)
            for n in noms:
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
        print("  cuisson %s : %.0f s" % (quoi, time.time() - t0), flush=True)
    D = {k: [] for k in ("uv", "pos", "nor", "mat", "piece", "dens")}
    for i, n in enumerate(B.PIECES):
        g = G[n]
        k = np.nonzero(g["garde"])[0]
        f = np.array(g["faces"])[k]
        D["uv"].append(np.array(g["U"]).reshape(-1, 3, 2)[k]); D["pos"].append(np.array(g["pos"])[f]); D["nor"].append(np.array(g["N"]).reshape(-1, 3, 3)[k])
        D["mat"].append(np.array(g["mat"])[k]); D["piece"].append(np.full(len(k), i)); D["dens"].append(np.array([B.PLACE[g["pl"][j]][2] for j in k]))
    np.savez_compressed(os.path.join(B.CACHE, "geo.npz"), pieces=np.array(B.PIECES), **{k: np.concatenate(v) for k, v in D.items()})
