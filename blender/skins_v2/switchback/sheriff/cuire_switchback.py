# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff SWITCHBACK : LA CUISSON. Appelé par build_switchback.py : cuire(W, objs) écrit _cache/ombre.npy (0 = au fond d'un creux) et arete.npy (1 = arête vive).
Chaque groupe mobile est cuit seul : il ne garde pas l'ombre d'une pièce devant laquelle il tourne. (Le dépliage : deplier_numpy.py)
"""
import bpy, os, time
import numpy as np
RES = 2048


def _mat(quoi, image):
    m = bpy.data.materials.new("cuisson_" + quoi)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, e = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
    l.new(e.outputs[0], o.inputs[0])
    if quoi == "ombre":
        a = n.new("ShaderNodeAmbientOcclusion")
        a.samples = 16
        a.inputs["Distance"].default_value = 0.011
        l.new(a.outputs["AO"], e.inputs[0])
    else:
        b, g, d = n.new("ShaderNodeBevel"), n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeVectorMath")
        b.samples = 12
        b.inputs["Radius"].default_value = 0.00070
        d.operation = "DOT_PRODUCT"
        l.new(b.outputs[0], d.inputs[0])
        l.new(g.outputs["Normal"], d.inputs[1])
        l.new(d.outputs["Value"], e.inputs[0])
    t = n.new("ShaderNodeTexImage")
    t.image = image
    n.active = t
    return m


def cuire(W, objs):
    t0 = time.time()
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
    S.cycles.samples = 16
    S.cycles.use_denoising = False
    S.render.bake.margin = 0
    S.render.bake.use_clear = False
    L = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    fixes = [n for n in L if n.startswith("Corps_") or n in ("Grue", "Detente")]
    bar = [n for n in L if n.startswith("Barillet")]
    groupes = [(fixes, fixes), (bar, bar), (["Chien"], ["Chien"]), (["Manche_G"], ["Manche_G"]), (["Manche_D"], ["Manche_D"])]
    anciens = {n: o.data.materials[0] for n, o in L.items()}
    for quoi in ("ombre", "arete"):
        im = bpy.data.images.new(quoi, RES, RES, float_buffer=True, alpha=False)
        im.colorspace_settings.name = "Non-Color"
        im.pixels.foreach_set(np.ones(RES * RES * 4, np.float32))
        m = _mat(quoi, im)
        for dessines, visibles in groupes:
            bpy.ops.object.select_all(action="DESELECT")
            for n, o in L.items():
                o.hide_render = n not in visibles
                o.data.materials[0] = m
                if n in dessines:
                    o.select_set(True)
                    bpy.context.view_layer.objects.active = o
            for essai in range(4):                                  # la carte graphique est partagée : si elle refuse, on attend, puis on passe au processeur
                try:
                    bpy.ops.object.bake(type="EMIT")
                    break
                except RuntimeError as x:
                    print("  cuisson refusée (%s), essai %d" % (str(x)[:60].replace("\n", " "), essai + 1))
                    if essai == 3:
                        raise
                    time.sleep(15)
                    if essai == 2:
                        S.cycles.device = "CPU"
        a = np.empty(RES * RES * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(RES, RES, 4)[..., 0]
        if quoi == "arete":
            a = np.clip((1 - a) / 0.10, 0, 1)
        np.save(os.path.join(W.CACHE, quoi + ".npy"), np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))
        print("  cuisson %s : %.0f s" % (quoi, time.time() - t0))
    for n, o in L.items():
        o.data.materials[0] = anciens[n]
        o.hide_render = False
    print("cuisson finie en %.0f s" % (time.time() - t0))
