# -*- coding: utf-8 -*-
"""Prépare les lettres des planches (OpenImageIO n'a pas de texte ici) :  blender -b --factory-startup -P polices.py  -> _cache/police_*.npz"""
import bpy, os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); EM, SS = 120, 4
LETTRES = "".join(chr(c) for c in range(33, 127)) + "éèêàùçôîïâûÉÈÊÀÂÇÔÎÛ·’×°"
for nom, f in (("gras", "C:/Windows/Fonts/segoeuib.ttf"), ("noir", "C:/Windows/Fonts/seguibl.ttf"), ("texte", "C:/Windows/Fonts/seguisb.ttf")):
    cu = bpy.data.curves.new("T", "FONT"); cu.font = bpy.data.fonts.load(f); cu.size = 1; cu.resolution_u = 6; o = bpy.data.objects.new("T", cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get()

    def tris(t):
        cu.body = t; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); m.calc_loop_triangles()
        V = np.array([v.co[:2] for v in m.vertices]).reshape(-1, 2); T = np.array([t.vertices[:] for t in m.loop_triangles]).reshape(-1, 3); e.to_mesh_clear(); return V, T
    larg = lambda t: np.ptp(tris(t)[0][:, 0]); hh = larg("HH"); D = {}
    for c in LETTRES:
        V, T = tris(c); av = larg("H" + c + "H") - hh
        if not len(V):
            continue
        W, H = int((V[:, 0].max() + 0.2) * EM) + 4, int(1.5 * EM); a = np.zeros((H * SS, W * SS), bool); P = (V + (0.15, 0.38)) * EM * SS          # ligne de base à 0,4 em du bas
        for t in T:
            q = P[t]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int), (W * SS - 1, H * SS - 1)); X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            s = [(q[(i + 1) % 3, 0] - q[i, 0]) * (Y - q[i, 1]) - (q[(i + 1) % 3, 1] - q[i, 1]) * (X - q[i, 0]) for i in range(3)]
            m = ((s[0] >= 0) & (s[1] >= 0) & (s[2] >= 0)) | ((s[0] <= 0) & (s[1] <= 0) & (s[2] <= 0)); z = a[y0:y1 + 1, x0:x1 + 1]; z |= m[:z.shape[0], :z.shape[1]]
        D["g%d" % ord(c)] = a.reshape(H, SS, W, SS).mean((1, 3))[::-1].astype(np.float32); D["a%d" % ord(c)] = np.float32(av)
    D["a32"] = np.float32(larg("H H") - hh); np.savez_compressed(os.path.join(ICI, "_cache", "police_%s.npz" % nom), **D); print("police", nom, len(D))
