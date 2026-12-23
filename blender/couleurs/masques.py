# -*- coding: utf-8 -*-
"""
OMBRAGE ET ARÊTES : cuit, dans l'atlas du skin, l'occlusion (creux) et les arêtes vives du vrai modèle.
  blender -b --factory-startup -P masques.py -- <Base>...     -> _cache/<Base>_ao.npz  (ao, arete : 0..1, 1024, ligne 0 = haut)
"""
import sys, os
sys.dont_write_bytecode = True
import bpy
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from sources import SOURCES, uni_de
RES = 1024


def main(base):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=SOURCES[base]["fbx"])
    k = 10.0 if base in ("WaterGun", "HollyquillCouteau") else 1.0
    objs = []
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.name.startswith("Marqueur") or uni_de(base, o.name):
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.data.uv_layers:
            objs.append(o)
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    diag = (max(p.y for p in pts) - min(p.y for p in pts))
    k = diag / 0.33
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    cp = bpy.context.preferences.addons["cycles"].preferences
    try:
        cp.compute_device_type = "OPTIX"; cp.get_devices()
        for d in cp.devices:
            d.use = d.type == "OPTIX"
        s.cycles.device = "GPU"
    except Exception as e:
        print("CPU", e)
    s.cycles.samples = 48
    s.cycles.use_denoising = False
    w = bpy.data.worlds.new("W"); s.world = w
    img = bpy.data.images.new("bake", RES, RES, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    m = bpy.data.materials.new("bake"); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial"); em = n.new("ShaderNodeEmission")
    ao = n.new("ShaderNodeAmbientOcclusion"); ao.samples = 1; ao.inputs["Distance"].default_value = 0.018 * k
    ar = n.new("ShaderNodeAmbientOcclusion"); ar.samples = 1; ar.inside = True; ar.only_local = True; ar.inputs["Distance"].default_value = 0.0022 * k
    cb = n.new("ShaderNodeCombineColor")
    l.new(ao.outputs["AO"], cb.inputs[0]); l.new(ar.outputs["AO"], cb.inputs[1])
    l.new(cb.outputs[0], em.inputs[0]); l.new(em.outputs[0], out.inputs[0])
    t = n.new("ShaderNodeTexImage"); t.image = img; n.active = t
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(m); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.bake(type="EMIT", margin=6, use_clear=True)
    a = np.array(img.pixels[:], np.float32).reshape(RES, RES, 4)[::-1]
    np.savez_compressed(os.path.join(ICI, "_cache", base + "_ao.npz"), ao=(np.clip(a[:, :, 0], 0, 1) * 255).astype(np.uint8),
                        arete=(np.clip(a[:, :, 1], 0, 1) * 255).astype(np.uint8))
    print("MASQUES", base, "k=%.2f" % k, "ao moy %.2f" % a[:, :, 0][a[:, :, 3] > 0.5].mean(), "dedans moy %.2f" % a[:, :, 1][a[:, :, 3] > 0.5].mean())


for b in sys.argv[sys.argv.index("--") + 1:]:
    main(b)
