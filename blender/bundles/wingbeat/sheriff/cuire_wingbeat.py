# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff WINGBEAT : DÉPLIAGE et CUISSON (méthode du LAST TRAIN). Appelé par build_wingbeat.py.
  deplier(W, objs) : les panneaux ont leur dépliage à plat (fait avec la géométrie) ; le reste est déplié tout seul ; puis chaque îlot est mis à sa densité et rangé.
  cuire(W, objs)   : écrit _cache/geo.npz (uv, positions, normales, repères locaux, zone, pièce, densité), ombre.npy, arete.npy.
"""
import bpy, os, math, time
import numpy as np
from mathutils import Vector
RES = 2048
MARGE = 5                                                          # px entre deux dessins


def densite(piece, zone, ile):
    """px par mm (avant mise à l'échelle générale)"""
    g = piece.endswith("_G_1") or piece.endswith("_G_2")
    if zone == "cache":
        return 0.7
    if ile and ile.endswith("_face"):
        if ile.startswith("dos"):
            return 11.0
        if ile.startswith("crosse"):
            return 8.0 if ile.startswith("crosseG") else 7.0
        return 9.6 if g else 8.4
    if ile and ile.endswith("_dos"):
        return 6.4
    if ile == "barillet":
        return 7.6
    return {"laque": 9.0 if piece == "Chien" else 6.6, "or": 7.0, "acier": 3.6, "lame": 9.0, "chrysalide": 5.0, "vis": 11.0, "ame": 1.4, "jade_crosse": 5.0, "laiton": 4.2, "detente": 6.0, "abdomen": 5.0,
            "rail": 8.0}.get(zone, 5.0)


def _mode_edition(objs, actif):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = actif
    bpy.ops.object.mode_set(mode="EDIT")


def deplier(W, objs):
    t0 = time.time()
    L = [o for n, o in objs.items() if not n.startswith("Marqueur") and not n.startswith("Barillet_Point")]
    for o in L:
        me = o.data
        n = len(me.polygons)
        il, z = np.zeros(n, np.int32), np.zeros(n, np.int32)
        me.attributes["ile"].data.foreach_get("value", il)
        if (il < 0).any():
            me.polygons.foreach_set("select", il < 0)
            me.edges.foreach_set("select", np.zeros(len(me.edges), bool))
            me.vertices.foreach_set("select", np.zeros(len(me.vertices), bool))
            bpy.context.tool_settings.mesh_select_mode = (False, False, True)
            _mode_edition([o], o)
            bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode="OBJECT")
    # mise à la densité, îlot par îlot
    for o in L:
        me = o.data
        n, nl = len(me.polygons), len(me.loops)
        uv, vi = np.zeros(nl * 2, np.float32), np.zeros(nl, np.int32)
        me.uv_layers[0].data.foreach_get("uv", uv)
        me.loops.foreach_get("vertex_index", vi)
        uv = uv.reshape(-1, 2).astype(np.float64)
        il, z = np.zeros(n, np.int32), np.zeros(n, np.int32)
        me.attributes["ile"].data.foreach_get("value", il)
        me.attributes["zone"].data.foreach_get("value", z)
        co = np.array([v.co for v in me.vertices]) * 1000
        pere = list(range(n))

        def racine(i):
            while pere[i] != i:
                pere[i] = pere[pere[i]]
                i = pere[i]
            return i
        vu = {}
        for p in me.polygons:
            for li in p.loop_indices:
                k = (vi[li], round(uv[li, 0], 4), round(uv[li, 1], 4), il[p.index])
                if k in vu:
                    a, b = racine(vu[k]), racine(p.index)
                    pere[a] = b
                else:
                    vu[k] = p.index
        groupes = {}
        for i in range(n):
            groupes.setdefault(racine(i), []).append(i)
        noms = o["iles"].split("|")
        for g in groupes.values():
            a3 = a2 = 0.0
            li = []
            dz = {}
            for i in g:
                q = list(me.polygons[i].loop_indices)
                li += q
                P, U = co[vi[q]], uv[q]
                for k in range(1, len(q) - 1):
                    s3 = 0.5 * np.linalg.norm(np.cross(P[k] - P[0], P[k + 1] - P[0]))
                    e, f = U[k] - U[0], U[k + 1] - U[0]
                    a3 += s3
                    a2 += 0.5 * abs(e[0] * f[1] - e[1] * f[0])
                    dz[z[i]] = dz.get(z[i], 0) + s3
            zn = W.O.ZONES[max(dz, key=dz.get)]
            nm = noms[il[g[0]]] if il[g[0]] >= 0 else None
            k = densite(o.name, zn, nm) / RES
            if nm is None:
                k *= math.sqrt(a3 / max(a2, 1e-9))
            li = np.unique(li)
            uv[li] = (uv[li] - uv[li].mean(0)) * k
        me.uv_layers[0].data.foreach_set("uv", uv.astype(np.float32).ravel())
    for o in L:
        o.data.polygons.foreach_set("select", np.ones(len(o.data.polygons), bool))
    _mode_edition(L, L[0])
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=MARGE / RES, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT")
    print("déplié et rangé en %.0f s" % (time.time() - t0))


def faces(W, o):
    """triangles de l'atlas"""
    me = o.data
    me.calc_loop_triangles()
    nt, nl = len(me.loop_triangles), len(me.loops)
    t = np.zeros(nt * 3, np.int32)
    me.loop_triangles.foreach_get("loops", t)
    t = t.reshape(-1, 3)
    pi = np.zeros(nt, np.int32)
    me.loop_triangles.foreach_get("polygon_index", pi)
    vi = np.zeros(nl, np.int32)
    me.loops.foreach_get("vertex_index", vi)
    uv = np.zeros(nl * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    loc = np.zeros(nl * 3, np.float32)
    me.attributes["loc"].data.foreach_get("vector", loc)
    loc = loc.reshape(-1, 3)
    nor = np.array([c.vector for c in me.corner_normals], np.float32)
    z = np.zeros(len(me.polygons), np.int32)
    me.attributes["zone"].data.foreach_get("value", z)
    co = np.array([v.co for v in me.vertices], np.float32) * 1000
    P, U = co[vi[t]], uv[t]
    a3 = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
    e, f = (U[:, 1] - U[:, 0]) * RES, (U[:, 2] - U[:, 0]) * RES
    a2 = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0])
    return dict(uv=U, pos=P, nor=nor[t], loc=loc[t], zone=z[pi], dens=np.sqrt(a2 / np.maximum(a3, 1e-9)))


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
    S.cycles.samples = 24
    S.cycles.use_denoising = False
    S.render.bake.margin = 0
    S.render.bake.use_clear = False
    L = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    fixes = [n for n in L if n.startswith("Corps_") or n in ("Grue", "Detente")]
    bar = [n for n in L if n.startswith("Barillet")]
    ail = [n for n in L if n.startswith("Voilure")]
    groupes = [(fixes, fixes), (bar, bar), (["Chien"], ["Chien"]), (ail, ail)]
    rem = W.ailes(objs, 60)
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
                if n in dessines and not n.startswith("Barillet_Point"):
                    o.select_set(True)
                    bpy.context.view_layer.objects.active = o
            bpy.ops.object.bake(type="EMIT")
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
    rem()
    D, noms = {}, [n for n in L if not n.startswith("Barillet_Point")]
    for i, n in enumerate(noms):
        g = faces(W, L[n])
        g["piece"] = np.full(len(g["zone"]), i)
        for k, v in g.items():
            D.setdefault(k, []).append(v)
    np.savez_compressed(os.path.join(W.CACHE, "geo.npz"), pieces=np.array(noms), zones=np.array(W.O.ZONES), **{k: np.concatenate(v) for k, v in D.items()})
    print("cuisson finie en %.0f s" % (time.time() - t0))
