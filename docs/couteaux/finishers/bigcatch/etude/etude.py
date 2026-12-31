# -*- coding: utf-8 -*-
"""
Images d'étude du finisher REELED IN, à partir de ce que le VRAI module a calculé (banc.py -> *.json).
    blender.exe -b --factory-startup -P etude.py -- <scene.json> <dossier de sortie> <vue> [t1,t2,...] [largeur] [clair]
vues : pres (l'écran du tueur, FOV 80), haut (le tueur lève les yeux), loin (à 40 studs, FOV 80, une bande de l'écran), cote (de côté, 13 studs),
gros (la boucle). clair : sol et murs presque blancs en plein soleil, le pire cas du jeu (GRIDLOCK).
Le rendu est celui de Blender : couleurs approchées, pas Roblox.
"""
import bpy
import json
import math
import os
import sys
import numpy as np
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "..", "blender", "dawnlotus", "textures"))
args = sys.argv[sys.argv.index("--") + 1:]
SCENE, SORTIE, VUE = args[0], args[1], args[2]
TEMPS = [float(x) for x in args[3].split(",")] if len(args) > 3 and args[3] != "tout" else None
LARG = int(args[4]) if len(args) > 4 else 960
CLAIR = "clair" in args
d = json.load(open(SCENE, encoding="utf-8"))
A = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
Ai = A.inverted()
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def lin(c):
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c]


def P(v):
    return A @ Vector(v)


def mat44(cf):
    x, y, z, *r = cf
    return Matrix(((r[0], r[1], r[2], x), (r[3], r[4], r[5], y), (r[6], r[7], r[8], z), (0, 0, 0, 1)))


def cube():
    import bmesh
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1)
    me = bpy.data.meshes.new("cube")
    b.to_mesh(me)
    return me


CUBE = cube()


def materiau(c, alpha=1.0, neon=False, sommet=False, image=None, lueur=0.0):
    """sommet : l'opacité est peinte dans les sommets (attribut « op »)."""
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes, t.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    col = lin(c)
    src = None
    a = None
    if sommet:
        v = N.new("ShaderNodeAttribute")
        v.attribute_name = "op"
        a = v.outputs["Fac"]
    if image:
        im = N.new("ShaderNodeTexImage")
        im.image = image
        im.interpolation = "Linear"
        x = N.new("ShaderNodeVectorMath")
        x.operation = "MULTIPLY"
        L.new(im.outputs[0], x.inputs[0])
        x.inputs[1].default_value = col
        src = x.outputs[0]
        y = N.new("ShaderNodeMath")
        y.operation = "MULTIPLY"
        L.new(im.outputs[1], y.inputs[0])
        y.inputs[1].default_value = alpha
        a = y.outputs[0]
    if neon:
        e = N.new("ShaderNodeEmission")
        e.inputs[1].default_value = 1.0
        if src:
            L.new(src, e.inputs[0])
        else:
            e.inputs[0].default_value = (*col, 1)
        sh = e.outputs[0]
    else:
        if src:
            L.new(src, b.inputs["Base Color"])
        else:
            b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = .6
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = lueur
        sh = b.outputs[0]
    if alpha < .999 or a:
        tr = N.new("ShaderNodeBsdfTransparent")
        mx = N.new("ShaderNodeMixShader")
        if a:
            L.new(a, mx.inputs[0])
        else:
            mx.inputs[0].default_value = alpha
        L.new(tr.outputs[0], mx.inputs[1])
        L.new(sh, mx.inputs[2])
        L.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = "BLENDED"
        m.use_transparency_overlap = True
    else:
        L.new(sh, out.inputs[0])
    return m


IMG = {"onde": bpy.data.images.load(os.path.join(TEX, "DL_Onde.png")), "lueur": bpy.data.images.load(os.path.join(TEX, "DL_Lueur.png"))}

# ---- le décor
fixe = []


def poser(me, M, m, ombre=True):
    me2 = me.copy()
    me2.materials.clear()
    me2.materials.append(m)
    o = bpy.data.objects.new("o", me2)
    o.matrix_world = M
    o.visible_shadow = ombre
    SC.collection.objects.link(o)
    return o


for b in d["boites"]:
    mi, ma = Vector(b["min"]), Vector(b["max"])
    if b["nom"] == "sol":
        m = bpy.data.materials.new("sol")
        m.use_nodes = True
        N, L = m.node_tree.nodes, m.node_tree.links
        bs = next(x for x in N if x.type == "BSDF_PRINCIPLED")
        ch = N.new("ShaderNodeTexChecker")
        ch.inputs["Scale"].default_value = 1 / 4
        ch.inputs[1].default_value, ch.inputs[2].default_value = ((.72, .71, .69, 1), (.80, .79, .77, 1)) if CLAIR else ((.30, .29, .27, 1), (.36, .35, .33, 1))
        co = N.new("ShaderNodeNewGeometry")
        L.new(co.outputs["Position"], ch.inputs[0])
        L.new(ch.outputs[0], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = .9
    elif VUE == "cote" and ("gauche" in b["nom"] or "droite" in b["nom"]):
        m = materiau((.55, .60, .66), .18)
    else:
        m = materiau((.93, .92, .90) if CLAIR else (.56, .60, .66), .35 if VUE == "cote" and "plafond" in b["nom"] else 1)
    fixe.append(poser(CUBE, A @ Matrix.Translation((mi + ma) / 2) @ Matrix.Diagonal((*(ma - mi), 1)) @ Ai, m, "plafond" not in b["nom"]))
w = bpy.data.worlds.new("W")
w.use_nodes = True
bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.36, .52, .74, 1), 1.0
SC.world = w
s = bpy.data.lights.new("soleil", "SUN")
s.energy, s.angle = 3.0, .02
so = bpy.data.objects.new("soleil", s)
so.rotation_euler = (math.radians(42), math.radians(-14), math.radians(-28))
SC.collection.objects.link(so)
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
SC.collection.objects.link(co)
SC.camera = co
cam.sensor_fit = "VERTICAL"
haut0 = min(p["cf"][1] for p in d["images"][0]["pieces"])
H0 = max(haut0, 0)
tueur = Vector(d["tueur"]) + Vector((0, 1.6, 0))
if VUE == "pres":
    oeil, vise, fov = tueur, Vector((0, H0 + 3.6, 0)), 80
elif VUE == "haut":
    oeil, vise, fov = tueur, Vector((0, H0 + 9.5, 0)), 80
elif VUE == "loin":
    oeil, vise, fov = Vector((9, 5.0, 39)), Vector((0, 17, 0)), 80
elif VUE == "cote":
    oeil, vise, fov = Vector((13, 5, .5)), Vector((0, H0 + 4.6, -.5)), 60
else:
    oeil, vise, fov = tueur + Vector((.9, .3, 0)), Vector((0, H0 + 3.3, 0)), 50
cam.angle = math.radians(fov)
co.matrix_world = Matrix.Translation(P(oeil)) @ (P(vise) - P(oeil)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
CAM = P(oeil)
SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"
SC.eevee.taa_render_samples = 24
SC.render.resolution_x, SC.render.resolution_y = LARG, LARG * 9 // 16
if VUE == "loin":                                 # l'image d'un écran 1080p, dont on garde une bande au milieu
    SC.render.resolution_x, SC.render.resolution_y = 1920, 1080
    SC.render.use_border, SC.render.use_crop_to_border = True, True
    SC.render.border_min_x, SC.render.border_max_x, SC.render.border_min_y, SC.render.border_max_y = .43, .57, 0, 1
SC.render.use_stamp = True
for k in ("date", "time", "render_time", "frame", "scene", "camera", "filename", "memory", "hostname", "frame_range", "lens", "marker", "sequencer_strip"):
    if hasattr(SC.render, "use_stamp_" + k):
        setattr(SC.render, "use_stamp_" + k, False)
SC.render.use_stamp_note, SC.render.stamp_font_size = True, LARG // 36 if VUE != "loin" else 26
SC.render.stamp_background = (0, 0, 0, .55)
SC.render.image_settings.file_format = "PNG"


def ruban(pts, larg, tr, c, z):
    """bande tournée vers la caméra (comme un Beam FaceCamera), largeur et transparence point par point."""
    v, f, op = [], [], []
    n = len(pts)
    for i, p in enumerate(pts):
        t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        k = t.cross(CAM - p)
        k = k.normalized() if k.length > 1e-6 else Vector((0, 0, 1))
        p = p + (CAM - p).normalized() * z
        v += [p - k * larg[i] / 2, p + k * larg[i] / 2]
        op += [1 - tr[i]] * 2
        if i:
            f.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    me = bpy.data.meshes.new("r")
    me.from_pydata([tuple(x) for x in v], [], f)
    me.attributes.new("op", "FLOAT", "POINT").data.foreach_set("value", op)
    return poser(me, Matrix(), materiau(c, 1, True, True), False)


for im in d["images"]:
    t = im["t"]
    if TEMPS and not any(abs(t - x) < .009 for x in TEMPS):
        continue
    objs = []
    voile = im.get("voile")
    kv = 1 - voile["tr"] if voile else 0
    for p in im["pieces"]:
        M = A @ mat44(p["cf"])
        if True:
            c = [a + (b - a) * kv for a, b in zip(p["c"], voile["c"])] if voile else p["c"]
            objs.append(poser(CUBE, M @ Matrix.Diagonal((*[x * .985 for x in p["taille"]], 1)) @ Ai, materiau(c, 1 - p["tr"], False, lueur=kv * .55), False))
            if p["nom"] == "Head":                # un visage simple, pour lire où elle regarde
                for x, y, sx, sy in ((-.2, .1, .1, .2), (.2, .1, .1, .2), (0, -.24, .34, .07)):
                    objs.append(poser(CUBE, M @ Matrix.Translation((x, y, -.60)) @ Matrix.Diagonal((sx, sy, .02, 1)) @ Ai, materiau((.10, .09, .09), 1 - p["tr"]), False))
    for b in im["beams"]:
        objs.append(ruban([P(x) for x in b["pts"]], b["l"], b["tr"], b["c"], b["z"]))
    for q in im["particules"]:
        if q["tr"] > .99 or q["s"] < .01:
            continue
        c, vit = P(q["p"]), P(q["v"])
        z = (CAM - c).normalized()
        if q["sens"] == "VelocityPerpendicular":  # à plat, perpendiculaire à sa vitesse
            y, x, z = Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((0, 0, 0))
        elif q["sens"] == "VelocityParallel" and vit.length > .05:
            y = vit.normalized()
            x = y.cross(z).normalized()
        else:
            x = Vector((0, 0, 1)).cross(z).normalized()
            y = z.cross(x)
        c = c + z * q["z"]
        h = q["s"] / 2
        k = 2 ** q["squash"] if q["squash"] else 1  # (étirée le long de sa chute)
        x, y = x * h / k ** .5, y * h * k ** .5
        me = bpy.data.meshes.new("q")
        me.from_pydata([tuple(c - x - y), tuple(c + x - y), tuple(c + x + y), tuple(c - x + y)], [], [(0, 1, 2, 3)])
        u = me.uv_layers.new(name="UV")
        for l, ab in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
            u.data[l].uv = ab
        objs.append(poser(me, Matrix(), materiau(q["c"], 1 - q["tr"], True, image=IMG[q["genre"]]), False))
    SC.render.stamp_note_text = ("%.2f s" % t).replace(".", ",")
    nom = "%s_%s%s_%04d" % (os.path.splitext(os.path.basename(SCENE))[0], VUE, "_clair" if CLAIR else "", round(t * 1000))
    SC.render.filepath = os.path.join(SORTIE, nom + ".png")
    bpy.ops.render.render(write_still=True)
    for o in objs:
        da = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(da)
    for m in [m for m in bpy.data.materials if m.users == 0]:
        bpy.data.materials.remove(m)
print("FINI")
