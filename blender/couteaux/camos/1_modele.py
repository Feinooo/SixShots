# -*- coding: utf-8 -*-
"""
SIX SHOTS, camouflages du Classic : étape 1, le MODÈLE.
Knife.fbx (le couteau de départ) -> Knife_Camo.fbx : mêmes pièces, mêmes noms, mêmes sommets, mêmes repères ; seules les UV changent
(un seul atlas pour tout le couteau, sans recouvrement). Puis :
  - vérification au bit près sur le FBX brut (points, faces, transformations) et après ré-import (positions monde, normales) ;
  - cartes de travail dans _cache/ : pour chaque texel de l'atlas, sa position 3D, sa normale, sa pièce, l'ombre des creux et les arêtes.
Lancer :  blender -b --factory-startup -P 1_modele.py
"""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.normpath(os.path.join(ICI, "..", "..", "Knife.fbx"))
FBX = os.path.join(ICI, "Knife_Camo.fbx")
CACHE = os.path.join(ICI, "_cache"); os.makedirs(CACHE, exist_ok=True)
RES = 2048
MARGE = 10 / 2048                     # vide entre deux îlots (10 px en 2048, 5 en 1024)
LAME = ("Teinte_Lame", "Poli_Biseau", "Poli_ContreTranchant", "Clair_Fil")
K = 2.3 / (2755 - 860)
CZ = {"Bordeaux_Bride": (1440 - 1418) * K}
CZ_ANNEAU = (1186 - 1418) * K


def base(n):
    return n.split(".")[0]


def habillee(n):
    return not n.startswith(("Marqueur", "Reflet"))


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC)
bpy.context.view_layer.update()
OBJ = sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name)

# L'import tourne chaque pièce de 90° autour de X (axes du FBX) : on remet les axes d'origine pour que l'export redonne le même fichier.
R90 = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))     # exact (que des 0 et des 1)
for o in OBJ:
    m = o.matrix_world.copy()
    nrm = [R90.to_3x3() @ Vector(c.vector) for c in o.data.corner_normals]     # les normales (lissage) tournent avec
    o.data.transform(R90)
    o.data.normals_split_custom_set(nrm)
    o.matrix_world = m @ R90.inverted()
bpy.context.view_layer.update()

# ------------------------------------------------------------------ les ÎLOTS : (clé) -> liste de (objet, loop, u, v) en studs, densité
ILOTS = {}


def ajoute(cle, dens, o, loops, uvs):
    i = ILOTS.setdefault(cle, dict(dens=dens, items=[]))
    i["items"].append((o.name, loops, uvs))


def geo(o):
    me = o.data; M = o.matrix_world; R = M.to_3x3()
    P = np.array([M @ v.co for v in me.vertices], np.float64)
    F = []
    for p in me.polygons:
        F.append((list(p.loop_indices), list(p.vertices), np.array(R @ p.normal), p.index))
    return P, F


def angle(x, z):
    return math.atan2(z, x)


def deplier_murs(o, murs, P):
    """tranche de la lame (dos, crans, trou, gouttière) : bandes déroulées, u = longueur le long du contour, v = épaisseur (x)"""
    pts, seg = {}, []
    cle = lambda q: (round(q[1], 5), round(q[2], 5))
    for f in murs:
        yz = [cle(P[v]) for v in f[1]]
        a = max(((p, q) for p in yz for q in yz), key=lambda t: math.dist(*t))
        seg.append((f, a[0], a[1]))
    vois = {}
    for k, (f, a, b) in enumerate(seg):
        vois.setdefault(a, []).append(k); vois.setdefault(b, []).append(k)
    fait = set(); n = 0
    while len(fait) < len(seg):
        libres = [k for k in range(len(seg)) if k not in fait]
        k0 = next((k for k in libres if min(len([j for j in vois[p] if j not in fait]) for p in seg[k][1:]) == 1), libres[0])
        f, a, b = seg[k0]
        if len([j for j in vois[b] if j not in fait]) == 1 and len([j for j in vois[a] if j not in fait]) > 1:
            a, b = b, a
        s, cour, k = 0.0, a, k0
        while k is not None:
            f, p, q = seg[k]
            nxt = q if p == cour else p
            fait.add(k)
            # les autres triangles posés sur le même segment
            meme = [k] + [j for j in vois[cour] if j not in fait and set(seg[j][1:]) == {cour, nxt}]
            fait.update(meme)
            L = math.dist(cour, nxt)
            for j in meme:
                g = seg[j][0]
                uv = [(s + math.dist(cle(P[v]), cour), P[v][0]) for v in g[1]]
                ajoute(("mur", o.name, n), 0.55, o, g[0], uv)
            s += L; cour = nxt
            suite = [j for j in vois[cour] if j not in fait]
            k = suite[0] if suite else None
        n += 1


for o in OBJ:
    if not habillee(o.name):
        continue
    P, F = geo(o); b = base(o.name)
    if b in LAME:
        murs = []
        for f in F:
            if abs(f[2][0]) < 0.35:
                murs.append(f); continue
            s = 1 if f[2][0] > 0 else -1
            # vue de face : le haut de l'écran = -Z ; u part vers la droite de l'écran des deux côtés (rien n'est en miroir)
            ajoute(("lame", s), 1.0, o, f[0], [(-s * P[v][1], -P[v][2]) for v in f[1]])
        deplier_murs(o, murs, P)
    elif b in ("Noir_Ame", "Noir_Virole", "Noir_Arriere", "Noir_Strie_Pommeau", "Bordeaux_Capot", "Bordeaux_Bride"):
        cz = CZ.get(b, 0.0); r = np.hypot(P[:, 0], P[:, 2] - cz); rm = r.max(); ym = (P[:, 1].min() + P[:, 1].max()) / 2
        dl = {"Noir_Ame": 0.40}.get(b, 1.0)
        dc = {"Noir_Ame": (0.1, 0.1), "Noir_Virole": (1.0, 0.5), "Noir_Arriere": (0.5, 0.12), "Noir_Strie_Pommeau": (0.6, 0.4),
              "Bordeaux_Capot": (0.35, 0.6), "Bordeaux_Bride": (0.4, 1.0)}[b]
        for f in F:
            n = f[2]
            if abs(n[1]) > 0.97:
                av = n[1] < 0
                ajoute(("bout", o.name, av), dc[0 if av else 1], o, f[0], [(P[v][0], P[v][2]) for v in f[1]])
                continue
            c = P[f[1]].mean(0); t0 = angle(-c[0], c[2] - cz)                # couture côté +X (la face cachée en jeu)
            uv = []
            for v in f[1]:
                t = angle(-P[v][0], P[v][2] - cz)
                t += 2 * math.pi * round((t0 - t) / (2 * math.pi))
                uv.append((rm * t, P[v][1] + math.copysign(rm - r[v], P[v][1] - ym)))
            ajoute(("cote", o.name), dl, o, f[0], uv)
    elif b == "Noir_Strie_Bloc":
        r = np.hypot(P[:, 0], P[:, 2]); rm = r.max(); c = P.mean(0); tc = angle(c[0], c[2]); yc = (P[:, 1].min() + P[:, 1].max()) / 2
        for f in F:
            n = f[2]; q = P[f[1]].mean(0); tf = angle(q[0], q[2]); er = np.array((math.cos(tf), 0, math.sin(tf))); et = np.array((-math.sin(tf), 0, math.cos(tf)))
            nr, nt, na = n @ er, n @ et, n[1]
            interieur = nr < -0.6
            uv = []
            for v in f[1]:
                t = angle(P[v][0], P[v][2]) - tc
                t -= 2 * math.pi * round(t / (2 * math.pi))
                u, w, e = rm * t, P[v][1] - yc, (0.0 if interieur else rm - r[v])
                if abs(nt) >= abs(na):
                    u += math.copysign(e, u)
                else:
                    w += math.copysign(e, w)
                uv.append((u, w))
            ajoute(("bloc_dedans" if interieur else "bloc", o.name), 0.08 if interieur else 0.72, o, f[0], uv)
    elif b == "Bordeaux_Anneau":
        r = np.hypot(P[:, 0], P[:, 2] - CZ_ANNEAU); r0, r1 = r.min(), r.max(); y0, y1 = P[:, 1].min(), P[:, 1].max()
        hr, hy, rm, ym = (r1 - r0) / 2, (y1 - y0) / 2, (r1 + r0) / 2, (y1 + y0) / 2
        per = 4 * (hr + hy)

        def tour(dr, dy):
            """abscisse le long de la section rectangulaire de l'anneau"""
            m = max(abs(dr) / hr, abs(dy) / hy, 1e-9); a, d = dr / m, dy / m
            if abs(a) / hr >= abs(d) / hy:
                return (d + hy) if a > 0 else (2 * hy + 2 * hr + hy - d)
            return (2 * hy + hr - a) if d > 0 else (4 * hy + 2 * hr + a + hr)
        for f in F:
            q = P[f[1]].mean(0); t0 = angle(-q[0], q[2] - CZ_ANNEAU); s0 = tour(np.hypot(q[0], q[2] - CZ_ANNEAU) - rm, q[1] - ym); uv = []
            for v in f[1]:
                t = angle(-P[v][0], P[v][2] - CZ_ANNEAU); t += 2 * math.pi * round((t0 - t) / (2 * math.pi))
                s = tour(r[v] - rm, P[v][1] - ym); s += per * round((s0 - s) / per)
                uv.append((r1 * t, s))
            ajoute(("anneau",), 0.9, o, f[0], uv)
    elif b == "Acier_Vis":
        c = (P.min(0) + P.max(0)) / 2; dehors = 1 if c[0] > 0 else -1
        for f in F:
            n = f[2]
            if abs(n[0]) > 0.9:
                ajoute(("vis", o.name, n[0] > 0), 1.0 if n[0] * dehors > 0 else 0.2, o, f[0], [(P[v][1], P[v][2]) for v in f[1]])
            else:
                q = P[f[1]].mean(0); t0 = angle(q[1] - c[1], q[2] - c[2]); uv = []
                for v in f[1]:
                    t = angle(P[v][1] - c[1], P[v][2] - c[2]); t += 2 * math.pi * round((t0 - t) / (2 * math.pi)); uv.append((0.0122 * t, P[v][0]))
                ajoute(("vis_cote", o.name), 0.7, o, f[0], uv)
    else:                                     # boîtes : garde, ergot, plaquettes
        for f in F:
            ax = int(np.argmax(np.abs(f[2]))); s = f[2][ax] > 0; a, d = [(1, 2), (0, 2), (0, 1)][ax]
            ajoute(("boite", o.name, ax, s), 1.0, o, f[0], [(P[v][a], P[v][d]) for v in f[1]])

# --- sens des îlots : u x v = normale vers l'extérieur (aucun îlot en miroir, la carte de normales est la même partout)
for cle, i in ILOTS.items():
    aire = 0.0
    for nom, loops, uv in i["items"]:
        o = bpy.data.objects[nom]; me = o.data
        for k in range(1, len(uv) - 1):
            (x0, y0), (x1, y1), (x2, y2) = uv[0], uv[k], uv[k + 1]
            aire += (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
    if aire < 0:
        i["items"] = [(n, l, [(-u, v) for (u, v) in uv]) for (n, l, uv) in i["items"]]
    A = np.array([p for (_, _, uv) in i["items"] for p in uv]); i["mn"], i["mx"] = A.min(0), A.max(0)

# ------------------------------------------------------------------ RANGEMENT : rectangles posés au plus bas (ligne d'horizon)
def ranger(S):
    """S = taille de l'atlas en studs ; renvoie {clé: (x, y, tourné)} en 0..1 ou None si ça ne rentre pas"""
    R = []
    for cle, i in ILOTS.items():
        w, h = (i["mx"] - i["mn"]) * i["dens"] / S + MARGE
        R.append((cle, w, h))
    R.sort(key=lambda t: (-max(t[1], t[2]), -min(t[1], t[2])))
    H = [(0.0, 0.0, 1.0)]                     # (x, y, largeur)
    pose = {}
    for cle, w, h in R:
        best = None
        for tourne, (a, b) in ((False, (w, h)), (True, (h, w))):
            for k in range(len(H)):
                x = H[k][0]
                if x + a > 1 + 1e-9:
                    break
                y, larg, j = 0.0, 0.0, k
                while larg < a - 1e-9 and j < len(H):
                    y = max(y, H[j][1]); larg += H[j][2]; j += 1
                if y + b <= 1 + 1e-9:
                    perdu = sum(max(0.0, y - s[1]) * min(s[2], max(0.0, x + a - s[0])) for s in H[k:j])
                    note = (y + b + 2.0 * perdu, x)
                    if best is None or note < best[0]:
                        best = (note, x, y, a, b, tourne)
        if best is None:
            return None
        _, x, y, a, b, tourne = best
        pose[cle] = (x + MARGE / 2, y + MARGE / 2, tourne)
        N = []
        for (sx, sy, sw) in H:
            e = sx + sw
            if e <= x + 1e-12 or sx >= x + a - 1e-12:
                N.append((sx, sy, sw)); continue
            if sx < x:
                N.append((sx, sy, x - sx))
            if e > x + a:
                N.append((x + a, sy, e - x - a))
        N.append((x, y + b, a)); N.sort()
        H = [N[0]]
        for s in N[1:]:
            if abs(s[1] - H[-1][1]) < 1e-9:
                H[-1] = (H[-1][0], H[-1][1], H[-1][2] + s[2])
            else:
                H.append(s)
    return pose


lo, hi = 1.2, 4.0
for _ in range(26):
    mi = (lo + hi) / 2
    if ranger(mi):
        hi = mi
    else:
        lo = mi
S = hi; POSE = ranger(S)
remplissage = sum(np.prod((i["mx"] - i["mn"]) * i["dens"] / S) for i in ILOTS.values())
print("ATLAS : %d îlots, 1 atlas = %.3f studs, %.0f px par stud en 2048 (%.0f en 1024), remplissage %.0f %%" % (len(ILOTS), S, 2048 / S, 1024 / S, 100 * remplissage))

for o in OBJ:
    if habillee(o.name):
        me = o.data
        while me.uv_layers:
            me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name="UVMap")
DENS = {}                                      # studs par texel (2048) de chaque face
for cle, i in ILOTS.items():
    x, y, tourne = POSE[cle]; k = i["dens"] / S
    for nom, loops, uv in i["items"]:
        L = bpy.data.objects[nom].data.uv_layers["UVMap"].data
        for l, (u, v) in zip(loops, uv):
            a, b = (u - i["mn"][0]) * k, (v - i["mn"][1]) * k
            if tourne:                          # quart de tour (sans miroir) : (a, b) -> (-b, a)
                a, b = (i["mx"][1] - i["mn"][1]) * k - b, a
            L[l].uv = (x + a, y + b)
        DENS.setdefault(nom, {})[loops[0]] = 1 / (k * RES)

# ------------------------------------------------------------------ EXPORT (mêmes réglages que couteau.py ; pas d'image embarquée)
for o in OBJ:
    o.select_set(True)
bpy.context.view_layer.objects.active = OBJ[0]
bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True, mesh_smooth_type="FACE",
                         apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                         bake_space_transform=True, path_mode="STRIP")

# ------------------------------------------------------------------ CARTES DE TRAVAIL : un point 3D par texel
NOMS = [o.name for o in OBJ if habillee(o.name)]
pos = np.zeros((RES, RES, 3), np.float32); nor = np.zeros((RES, RES, 3), np.float32); pie = np.full((RES, RES), -1, np.int16)
ech = np.zeros((RES, RES), np.float32); rec = np.zeros((RES, RES), np.uint8)
for ip, nom in enumerate(NOMS):
    o = bpy.data.objects[nom]; me = o.data; M = o.matrix_world; R = M.to_3x3()
    P = np.array([M @ v.co for v in me.vertices]); uvl = me.uv_layers["UVMap"].data
    me.calc_loop_triangles(); cn = np.array([R @ Vector(c.vector) for c in me.corner_normals])
    for t in me.loop_triangles:
        q = np.array([uvl[l].uv for l in t.loops]) * RES - 0.5
        x0, y0 = np.maximum(np.floor(q.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int), RES - 1)
        d = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(d) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        b1 = ((X - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (Y - q[0, 1])) / d
        b2 = ((q[1, 0] - q[0, 0]) * (Y - q[0, 1]) - (X - q[0, 0]) * (q[1, 1] - q[0, 1])) / d
        b0 = 1 - b1 - b2; m = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6)
        if not m.any():
            continue
        B = np.stack([b0[m], b1[m], b2[m]], 1); yy, xx = Y[m], X[m]
        pos[yy, xx] = B @ P[list(t.vertices)]; nor[yy, xx] = B @ cn[list(t.loops)]
        rec[yy, xx] += ((B > 0.02).all(1)).astype(np.uint8)      # recouvrement : un texel ne doit appartenir qu'à une face
        pie[yy, xx] = ip; ech[yy, xx] = DENS[nom][me.polygons[t.polygon_index].loop_indices[0]]
nor /= np.linalg.norm(nor, axis=2, keepdims=True) + 1e-9
print("texels couverts : %.0f %% ; texels sur deux faces à la fois : %d" % (100 * (pie >= 0).mean(), int((rec > 1).sum())))

# --- ombre des creux et arêtes (Cycles)
s = bpy.context.scene; s.render.engine = "CYCLES"
try:
    cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = "OPTIX"; cp.get_devices()
    for d in cp.devices:
        d.use = d.type != "CPU"
    s.cycles.device = "GPU"
except Exception as e:
    print("GPU :", e)
m = bpy.data.materials.new("Travail"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
out = n.new("ShaderNodeOutputMaterial"); em = n.new("ShaderNodeEmission"); l.new(em.outputs[0], out.inputs[0])
ao = n.new("ShaderNodeAmbientOcclusion"); ao.samples = 16; ao.inputs["Distance"].default_value = 0.07
bv = n.new("ShaderNodeBevel"); bv.samples = 16; bv.inputs["Radius"].default_value = 0.012
g = n.new("ShaderNodeNewGeometry"); dt = n.new("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"
l.new(bv.outputs[0], dt.inputs[0]); l.new(g.outputs["Normal"], dt.inputs[1])
cx = n.new("ShaderNodeAmbientOcclusion"); cx.samples = 16; cx.inside = True; cx.inputs["Distance"].default_value = 0.025   # AO par l'intérieur = arêtes vives
im = bpy.data.images.new("Travail", RES, RES, alpha=False, float_buffer=True); im.colorspace_settings.name = "Non-Color"
t = n.new("ShaderNodeTexImage"); t.image = im; n.active = t
sel = []
for o in OBJ:
    o.select_set(habillee(o.name)); o.hide_render = not habillee(o.name)
    if habillee(o.name):
        o.data.materials.clear(); o.data.materials.append(m); sel.append(o)
bpy.context.view_layer.objects.active = sel[0]
bpy.ops.object.join()                                     # (après l'export) une seule pièce : la cuisson va 40 fois plus vite
s.cycles.samples = 48; cartes = {}
for nom, prise in (("ao", ao.outputs["AO"]), ("arete", cx.outputs["AO"]), ("biseau", dt.outputs["Value"])):
    l.new(prise, em.inputs["Color"])
    bpy.ops.object.bake(type="EMIT", margin=0, use_clear=True)
    a = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(a); cartes[nom] = a.reshape(RES, RES, 4)[..., 0].copy()
np.savez(os.path.join(CACHE, "texels_%d.npz" % RES), pos=pos, nor=nor, piece=pie, ech=ech, noms=np.array(NOMS), **cartes)
json.dump(dict(atlas_studs=S, px_par_stud_2048=2048 / S, ilots=len(ILOTS), remplissage=float(remplissage), texels_doubles=int((rec > 1).sum())),
          open(os.path.join(CACHE, "atlas.json"), "w"), indent=1)

# ------------------------------------------------------------------ VÉRIFICATION
from io_scene_fbx import parse_fbx


def brut(f):
    """le FBX lu tel quel : {nom d'objet: (points, faces, transformations)}"""
    racine, _ = parse_fbx.parse(f); g, mo, lien = {}, {}, []
    for e in racine.elems:
        if e.id == b"Objects":
            for x in e.elems:
                if x.id == b"Geometry":
                    d = {y.id: y.props[0] for y in x.elems if y.id in (b"Vertices", b"PolygonVertexIndex")}
                    g[x.props[0]] = (np.array(d[b"Vertices"]), np.array(d[b"PolygonVertexIndex"]))
                elif x.id == b"Model":
                    p = {}
                    for y in x.elems:
                        if y.id == b"Properties70":
                            for z in y.elems:
                                if z.props[0] in (b"Lcl Translation", b"Lcl Rotation", b"Lcl Scaling"):
                                    p[z.props[0].decode()] = tuple(z.props[4:7])
                    mo[x.props[0]] = (x.props[1].split(b"\x00")[0].decode(), p)
        elif e.id == b"Connections":
            lien += [c.props[1:3] for c in e.elems if c.props[0] == b"OO"]
    return {mo[b][0]: (*g[a], mo[b][1]) for a, b in lien if a in g and b in mo}


def monde(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); bpy.context.view_layer.update(); r = {}
    for o in bpy.data.objects:
        if o.type == "MESH":
            R = o.matrix_world.to_3x3()
            r[o.name] = (np.array([o.matrix_world @ v.co for v in o.data.vertices]), [tuple(p.vertices) for p in o.data.polygons],
                         np.array([R @ Vector(c.vector) for c in o.data.corner_normals]), [u.name for u in o.data.uv_layers], sum(len(p.vertices) - 2 for p in o.data.polygons))
    return r


T = ["VÉRIFICATION : Knife_Camo.fbx contre Knife.fbx", ""]
A, B = brut(SRC), brut(FBX); ok = True
c = sorted(A) == sorted(B); ok &= c
T.append("Noms des pièces et des repères identiques : %s (%d objets)" % ("OUI" if c else "NON", len(A)))
c = all(np.array_equal(A[k][1], B[k][1]) for k in A if k in B); ok &= c
T.append("Faces (ordre et sommets) identiques dans le fichier brut : %s" % ("OUI" if c else "NON"))
e = max(np.abs(A[k][0] - B[k][0]).max() if A[k][0].shape == B[k][0].shape else 9e9 for k in A if k in B); ok &= e < 1e-5
T.append("Écart le plus grand sur un point du fichier brut : %.2e (unités du fichier)" % e)
e = max(max(abs(x - y) for p in ("Lcl Translation", "Lcl Rotation", "Lcl Scaling") for x, y in zip(A[k][2].get(p, (0, 0, 0)), B[k][2].get(p, (0, 0, 0)))) for k in A if k in B); ok &= e < 1e-3
T.append("Écart le plus grand sur une position, une rotation ou une échelle de pièce : %.2e" % e)
A, B = monde(SRC), monde(FBX)
e = max(np.abs(A[k][0] - B[k][0]).max() for k in A); ok &= e < 1e-5
T.append("Après ré-import, écart le plus grand entre deux sommets : %.2e stud (soit %.5f mm si 1 stud = 1 m)" % (e, e * 1000))
c = all(A[k][1] == B[k][1] for k in A); ok &= c
T.append("Après ré-import, faces identiques : %s" % ("OUI" if c else "NON"))
e = max(np.abs(A[k][2] - B[k][2]).max() for k in A); ok &= e < 2e-3
T.append("Après ré-import, écart le plus grand entre deux normales : %.2e" % e)
for r in ("Marqueur_Prise", "Marqueur_Haut", "Marqueur_Bout"):
    T.append("%-15s centre Knife %s   centre Knife_Camo %s" % (r, np.round(A[r][0].mean(0), 5).tolist(), np.round(B[r][0].mean(0), 5).tolist()))
sans = [k for k in B if habillee(k) and B[k][3] != ["UVMap"]]; ok &= not sans
T.append("Toutes les pièces visibles ont des UV : %s" % ("OUI" if not sans else sans))
T.append("Triangles (repères et reflets compris) : %d, comme Knife.fbx : %d" % (sum(v[4] for v in B.values()), sum(v[4] for v in A.values())))
J = json.load(open(os.path.join(CACHE, "atlas.json")))
T.append("Atlas : %d îlots, aucun en miroir, %.0f px par stud en 2048 ; texels partagés par deux faces : %d" % (J["ilots"], J["px_par_stud_2048"], J["texels_doubles"]))
T.append(""); T.append("RÉSULTAT : " + ("0 erreur, la forme est identique, seules les UV changent." if ok else "ERREUR, voir plus haut."))
open(os.path.join(ICI, "verification.txt"), "w", encoding="utf-8").write("\n".join(T) + "\n")
print("\n".join(T))
