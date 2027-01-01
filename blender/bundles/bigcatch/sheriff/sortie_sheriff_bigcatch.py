# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : LA SORTIE (appelée par build_sheriff_bigcatch.py).
  uv     chaque surface est déjà dépliée en mm ; on donne à chaque îlot sa densité, on le remet à l'endroit, on range l'atlas
  cuire  _cache/geo.npz (les triangles, pour la peinture) et _cache/ombre.npy (occlusion ambiante, Cycles) ; les arêtes se calculent dans la peinture
  fbx    Sheriff_BigCatch.fbx + BigCatch_Sheriff.blend
"""
import bpy, bmesh, os, math, json, time
import numpy as np
from mathutils import Vector, Matrix
import outils_sheriff_bigcatch as K
RES, RES_AO = 2048, 1024
# densité relative des matières (px par mm) ; 1 = le flanc gauche du poisson
DENS = {"PEAU": 1.0, "LEVRE": 0.85, "BOUCHE": 0.35, "OEIL": 1.7, "ACIER_G": 0.9, "ACIER_P": 0.8, "ACIER_S": 0.34, "OR": 0.85, "FIL": 0.95, "ANNEAU": 0.9, "VIROLE": 1.1, "VIS": 1.3,
        "CULOT": 1.25, "BALLE": 0.3, "NAG_Q": 1.0, "NAG_P": 1.05, "NAG_V": 1.3, "NAG_D": 1.1, "CACHE": 0.12, "CRETE": 1.25}
DROITE = {"Corps_Poisson": 0.74, "Machoire": 0.74, "Corps_Crosse": 0.72, "Corps_Carcasse": 0.90}
SOEURS = ["Barillet_Cartouche_%d" % i for i in range(2, 7)]


def _ilots(bm, uv):
    """îlots de dépliage : faces voisines dont les coins partagent les mêmes UV"""
    vus, L = set(), []
    for f in bm.faces:
        if f.index in vus:
            continue
        pile, ilot = [f], []
        vus.add(f.index)
        while pile:
            g = pile.pop()
            ilot.append(g)
            for l in g.loops:
                for m in l.edge.link_loops:
                    if m.face.index in vus:
                        continue
                    a = (m.link_loop_next[uv].uv, m[uv].uv) if m.vert != l.vert else (m[uv].uv, m.link_loop_next[uv].uv)
                    if (a[0] - l[uv].uv).length < 1e-4 and (a[1] - l.link_loop_next[uv].uv).length < 1e-4:
                        vus.add(m.face.index)
                        pile.append(m.face)
        L.append(ilot)
    return L


def uv(B):
    t0 = time.time()
    objs = [bpy.data.objects[n] for n in B.PIECES]
    n_il = 0
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.faces.index_update()
        u = bm.loops.layers.uv["UVMap"]
        for il in _ilots(bm, u):
            A3 = sum(f.calc_area() for f in il) * 1e6
            s2, AU = 0.0, 0.0
            for f in il:
                a, b, c = (l[u].uv for l in f.loops)
                x = (b - a).cross(c - a) / 2
                s2 += x
                AU += abs(x)
            x = sum(f.calc_center_median().x * f.calc_area() for f in il) / max(1e-12, sum(f.calc_area() for f in il))
            mat = {}
            for f in il:
                mat[f.material_index] = mat.get(f.material_index, 0) + f.calc_area()
            d = DENS[K.MATIERES[max(mat, key=mat.get)]] * (DROITE.get(o.name, 1.0) if x < -0.0005 else 1.0)
            k = d * math.sqrt(max(A3, 1e-4) / max(AU, 1e-4))
            if A3 < 0.05:
                k *= 0.3
            sg = -1.0 if s2 < 0 else 1.0
            for f in il:
                for l in f.loops:
                    l[u].uv = (l[u].uv.x * k * sg, l[u].uv.y * k)
            n_il += 1
        bm.to_mesh(o.data)
        bm.free()
    # un seul culot pour les six : même dessin, même place dans l'atlas
    une = bpy.data.objects["Barillet_Cartouche_1"].data
    P0 = np.array([v.co[:] for v in une.vertices])
    for n in SOEURS:
        me = bpy.data.objects[n].data
        P = np.array([v.co[:] for v in me.vertices])
        assert len(P) == len(P0) and np.abs((P - P.mean(0)) - (P0 - P0.mean(0))).max() < 1e-5 and [tuple(p.vertices) for p in me.polygons] == [tuple(p.vertices) for p in une.polygons], n
    L = [o for o in objs if o.name not in SOEURS]
    for o in bpy.data.objects:
        o.select_set(False)
    for o in L:
        o.data.uv_layers.active = o.data.uv_layers["UVMap"]
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="AXIS_ALIGNED", scale=True, merge_overlap=False, margin_method="FRACTION", margin=0.0021, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    a = np.empty(len(une.loops) * 2, np.float32)
    une.uv_layers["UVMap"].data.foreach_get("uv", a)
    for n in SOEURS:
        bpy.data.objects[n].data.uv_layers["UVMap"].data.foreach_set("uv", a)
    lo, hi, aire, a3 = 9, -9, 0, 0
    dens = {}
    for o in L:
        me = o.data
        q = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers["UVMap"].data.foreach_get("uv", q)
        q = q.reshape(-1, 3, 2)
        lo, hi = min(lo, q.min()), max(hi, q.max())
        e1, e2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
        x = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
        aire += x.sum()
        r = np.empty(len(me.polygons), np.float32)
        me.polygons.foreach_get("area", r)
        m = np.empty(len(me.polygons), np.int32)
        me.polygons.foreach_get("material_index", m)
        for i in set(m.tolist()):
            z = m == i
            d = dens.setdefault(K.MATIERES[i], [0, 0])
            d[0] += x[z].sum(); d[1] += r[z].sum() * 1e6
    print("   %d îlots, atlas occupé à %.0f %%, UV dans [%.4f, %.4f]" % (n_il, aire * 100, lo, hi))
    print("   px/mm : " + ", ".join("%s %.1f" % (n, math.sqrt(a / b) * RES) for n, (a, b) in sorted(dens.items()) if b > 1))
    assert lo >= 0 and hi <= 1
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B.CACHE, "uv.blend"), compress=True)
    print("   dépliage %.1f s" % (time.time() - t0))


def cuire(B):
    if not bpy.data.filepath.endswith("uv.blend"):
        bpy.ops.wm.open_mainfile(filepath=os.path.join(B.CACHE, "uv.blend"))
    t0 = time.time()
    T = {k: [] for k in ("P", "N", "UV", "Q", "mat", "piece", "V")}
    base = 0
    for i, n in enumerate(B.PIECES):
        me = bpy.data.objects[n].data
        nt = len(me.polygons)
        assert len(me.loops) == nt * 3, n
        v = np.empty(nt * 3, np.int32); me.loops.foreach_get("vertex_index", v)
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
        nr = np.empty(nt * 9, np.float32); me.corner_normals.foreach_get("vector", nr)
        a, q = np.empty(nt * 6, np.float32), np.empty(nt * 6, np.float32)
        me.uv_layers["UVMap"].data.foreach_get("uv", a); me.uv_layers["Par"].data.foreach_get("uv", q)
        m = np.empty(nt, np.int32); me.polygons.foreach_get("material_index", m)
        T["P"].append(co.reshape(-1, 3)[v].reshape(nt, 3, 3) * 1000); T["N"].append(nr.reshape(nt, 3, 3)); T["UV"].append(a.reshape(nt, 3, 2)); T["Q"].append(q.reshape(nt, 3, 2))
        T["mat"].append(m); T["piece"].append(np.full(nt, i, np.int32)); T["V"].append(v.reshape(nt, 3) + base)
        base += len(me.vertices)
    np.savez_compressed(os.path.join(B.CACHE, "geo.npz"), matieres=np.array(K.MATIERES), pieces=np.array(B.PIECES), **{k: np.concatenate(v) for k, v in T.items()})
    # occlusion : les pièces fixes ensemble ; chaque pièce mobile seule (écartée), pour que son ombre reste juste quand elle bouge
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
    S.cycles.samples = 96
    if not S.world:
        S.world = bpy.data.worlds.new("Monde")
    S.world.light_settings.distance = 0.022
    im = bpy.data.images.new("Ombre", RES_AO, RES_AO, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    m = bpy.data.materials.new("Cuisson")
    m.use_nodes = True
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = im
    m.node_tree.nodes.active = t
    sel = []
    for o in bpy.data.objects:
        o.select_set(False)
        o.hide_render = o.name not in B.PIECES or o.name in SOEURS
    for i, n in enumerate(B.PIECES):
        if n in SOEURS:
            continue
        o = bpy.data.objects[n]
        o.data.materials.clear()
        o.data.materials.append(m)
        o.data.uv_layers.active = o.data.uv_layers["UVMap"]
        o.data.uv_layers["UVMap"].active_render = True
        if n not in B.FIXES:
            o.location.x += 1.0 + 0.5 * i
        o.select_set(True)
        sel.append(o)
    bpy.context.view_layer.objects.active = sel[0]
    S.render.bake.margin = 6
    bpy.ops.object.bake(type="AO", margin=6, use_clear=True)
    a = np.empty(RES_AO * RES_AO * 4, np.float32)
    im.pixels.foreach_get(a)
    np.save(os.path.join(B.CACHE, "ombre.npy"), a.reshape(RES_AO, RES_AO, 4)[..., 0].astype(np.float16))
    print("   cuisson %.1f s, ombre moyenne %.2f" % (time.time() - t0, a[::4].mean()))


def fbx(B):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(B.CACHE, "uv.blend"))
    atl = B.matiere_atlas()
    L = []
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        if o.name in B.PIECES:
            o.data.uv_layers.remove(o.data.uv_layers["Par"])
            o.data.uv_layers[0].name = "UVMap"
            for p in o.data.polygons:
                p.material_index = 0
            o.data.materials.clear()
            o.data.materials.append(atl)
        o.hide_render = False
        L.append(o)
    vl = bpy.context.view_layer
    for o in vl.objects:
        o.select_set(o in L)
    vl.objects.active = L[0]
    bpy.ops.export_scene.fbx(filepath=B.FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    for o in L:
        o.hide_render = o.name.startswith("Marqueur")
    for _ in range(3):
        bpy.ops.outliner.orphans_purge(do_recursive=True)
    for im in bpy.data.images:
        if im.filepath:
            im.filepath = bpy.path.relpath(im.filepath, start=B.ICI)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B.ICI, "BigCatch_Sheriff.blend"), compress=True, relative_remap=False)
    print("   EXPORT %s : %d octets, %d objets" % (B.FBX, os.path.getsize(B.FBX), len(L)))
