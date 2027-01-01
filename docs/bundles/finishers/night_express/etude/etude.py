# -*- coding: utf-8 -*-
"""
Images d'étude de NIGHT EXPRESS, à partir de ce que le VRAI module a calculé (banc.py -> *.json).
    blender.exe -b --factory-startup -P etude.py -- <scene.json> <dossier de sortie> <vue> [t1,t2,...|tout|/pas] [largeur] [decor]
vues : pres (l'écran du tueur, FOV 80, il ne bouge pas), leve (le même, qui lève la tête vers le train quand il s'en va), loin (un écran à 40 studs,
FOV 80, son centre), cote (un autre joueur, de côté). decor : clair, bleu ou nuit.
Le rendu est celui de Blender, calé sur les captures du jeu (rendu.py, le même que pour le couteau) : ce n'est pas Roblox.
"""
import bpy
import bmesh
import json
import math
import os
import sys
import numpy as np
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(ICI)
TRAIN = os.path.normpath(os.path.join(MON, "..", "..", "..", "couteaux", "finishers", "lasttrain"))
sys.path.insert(0, ICI)
import rendu as R
args = sys.argv[sys.argv.index("--") + 1:]
SCENE, SORTIE, VUE = args[0], args[1], args[2]
QUAND = args[3] if len(args) > 3 else "tout"
LARG = int(args[4]) if len(args) > 4 else 960
DECOR = args[5] if len(args) > 5 else "clair"
NUIT = DECOR == "nuit"
d = json.load(open(SCENE, encoding="utf-8"))
A = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
Ai = A.inverted()
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)


def P(v):
    return A @ Vector(v)


def mat44(cf):
    x, y, z, *r = cf
    return Matrix(((r[0], r[1], r[2], x), (r[3], r[4], r[5], y), (r[6], r[7], r[8], z), (0, 0, 0, 1)))


# ---- les vrais FBX, chaque maille dans le repère du jeu, centrée, ramenée à une boîte de 1
MAILLES = {}
for f in (os.path.join(TRAIN, "LastTrain_Effets.fbx"), os.path.join(MON, "SheriffLastTrainNuit_Effets.fbx")):
    bpy.ops.import_scene.fbx(filepath=f)
    bpy.context.view_layer.update()
    for o in list(SC.objects):
        if o.type == "MESH" and not o.name.startswith("Marqueur"):
            me = o.data.copy()
            me.transform(o.matrix_world)
            me.transform(Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
            v = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            mi, ma = v.min(0), v.max(0)
            me.transform(Matrix.Diagonal((*(1 / np.maximum(ma - mi, 1e-4)), 1)) @ Matrix.Translation(-Vector((mi + ma) / 2)))
            MAILLES[o.name] = me
    for o in list(SC.objects):
        bpy.data.objects.remove(o, do_unlink=True)
b = bmesh.new()
bmesh.ops.create_cube(b, size=1)
CUBE = bpy.data.meshes.new("cube")
b.to_mesh(CUBE)
IMGS = {k: bpy.data.images.load(os.path.join(x, n)) for k, x, n in (
    ("bouffee", TRAIN, "LT_Bouffee.png"), ("rond", TRAIN, "LT_Rond.png"), ("nuit", MON, "NE_Nuit.png"), ("semis", MON, "NE_Semis.png"),
    ("etoile", MON, "NE_Etoile.png"), ("faisceau", MON, "NE_Faisceau.png"))}


def image(c, op, im, em=0.0, brillance=1.0, jour=1.0, degrade=None):
    """une image comme les dessine Roblox : couleur x image, posée (em = 0) ou ajoutée (em = 1) ; degrade : opacité le long de U"""
    m = bpy.data.materials.new("i")
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes, t.links
    N.clear()
    out, add, e, tr = N.new("ShaderNodeOutputMaterial"), N.new("ShaderNodeAddShader"), N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent")
    a = N.new("ShaderNodeMath")
    a.operation = "MULTIPLY"
    a.inputs[1].default_value = op
    col = N.new("ShaderNodeVectorMath")
    col.operation = "MULTIPLY"
    col.inputs[1].default_value = [x * brillance * jour for x in R.lin(c)]
    if im:
        x = N.new("ShaderNodeTexImage")
        x.image, x.extension = im, "CLIP"
        L.new(x.outputs[1], a.inputs[0])
        L.new(x.outputs[0], col.inputs[0])
    else:
        a.inputs[0].default_value = 1
        col.inputs[0].default_value = (1, 1, 1)
    L.new(col.outputs[0], e.inputs[0])
    L.new(a.outputs[0], e.inputs[1])
    k = N.new("ShaderNodeMath")                    # ce qui reste du fond : 1 - a (1 - em)
    k.operation = "MULTIPLY_ADD"
    L.new(a.outputs[0], k.inputs[0])
    k.inputs[1].default_value, k.inputs[2].default_value = em - 1, 1
    L.new(k.outputs[0], tr.inputs[0])
    L.new(e.outputs[0], add.inputs[0])
    L.new(tr.outputs[0], add.inputs[1])
    L.new(add.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    m.use_transparency_overlap = True
    return m


def poser(me, M, m, ombre=True):
    me2 = me.copy()
    me2.materials.clear()
    me2.materials.append(m)
    o = bpy.data.objects.new("o", me2)
    o.matrix_world = M
    o.visible_shadow = ombre
    SC.collection.objects.link(o)
    return o


def boite(c, taille, m, ombre=True):
    return poser(CUBE, A @ Matrix.Translation(c) @ Matrix.Diagonal((*taille, 1)) @ Ai, m, ombre)


def quad(a, b_, c, e, m, ordre=0):
    me = bpy.data.meshes.new("q")
    g = (a + b_ + c + e) / 4
    me.from_pydata([tuple(x - g) for x in (a, b_, c, e)], [], [(0, 1, 2, 3)])
    u = me.uv_layers.new(name="UV")
    for l, uv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
        u.data[l].uv = uv
    return poser(me, Matrix.Translation(g), m, False)


def carre(c, x, y, m):
    return quad(c - x - y, c + x - y, c + x + y, c - x + y, m)


# ---- le décor
MSOL, MMUR = R.lieu(SC, DECOR)
nus = [b["nom"] for b in d["boites"]] == ["sol"]
for b in d["boites"]:
    mi, ma = Vector(b["min"]), Vector(b["max"])
    m = MSOL if b["nom"] in ("sol", "toit", "sol du bas") else MMUR
    if b["nom"] == "invisible" or VUE == "cote" and any(x in b["nom"] for x in ("gauche", "droite", "plafond")):
        m = R.materiau(R.DECORS[DECOR][1], .18)
    boite((mi + ma) / 2, ma - mi, m, "plafond" not in b["nom"])
if nus:                                              # (en plein air : deux murs bas au loin, le ciel au-dessus)
    boite(Vector((0, 6, -34)), (160, 12, 2), MMUR)
    boite(Vector((-44, 6, 0)), (2, 12, 160), MMUR)
cam = bpy.data.cameras.new("c")
cam.clip_end = 600
co = bpy.data.objects.new("c", cam)
SC.collection.objects.link(co)
SC.camera = co
cam.sensor_fit = "VERTICAL"
pied = d["pivot"][1]
oeil = Vector(d["camera"])
if VUE in ("pres", "leve"):
    vise, fov = Vector((0, pied + 3.4, 0)), 80
elif VUE == "loin":
    vise, fov = Vector((0, 5.5, -3)), 80
else:
    vise, fov = Vector((-2, pied + 6.5, -4)), 70
cam.angle = math.radians(fov)
SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"
SC.eevee.taa_render_samples = 16
SC.render.resolution_x, SC.render.resolution_y = LARG, LARG * 9 // 16
if VUE == "loin":                                 # l'image d'un écran 1080p, dont on garde le centre (800 x 450)
    SC.render.resolution_x, SC.render.resolution_y = 1920, 1080
    SC.render.use_border, SC.render.use_crop_to_border = True, True
    SC.render.border_min_x, SC.render.border_max_x, SC.render.border_min_y, SC.render.border_max_y = .292, .708, .36, .776
JOUR = .45 if NUIT else 1.0
CAM = P(oeil)
regard = None


def viser(t, im):
    """la caméra : fixe, ou qui suit le train des yeux à partir de 1,7 s (le joueur lève la tête)"""
    global regard
    v = P(vise) - CAM
    if VUE == "leve" and t > 1.7:
        q = [x for x in im["pieces"] if x["nom"].startswith("Queue_Corps")]
        w = (P(q[0]["cf"][:3]) if q and t < 3.05 else P(d["etoile"])) - CAM
        u = min(1, (t - 1.7) / .5)
        v = v.normalized().lerp(w.normalized(), .75 * u * u * (3 - 2 * u))
    v = v.normalized()
    regard = v if regard is None else regard.lerp(v, .35 if QUAND == "tout" or QUAND.startswith("/") else 1).normalized()
    co.matrix_world = Matrix.Translation(CAM) @ regard.to_track_quat("-Z", "Y").to_matrix().to_4x4()


if QUAND == "tout":
    IMAGES = d["images"]
elif QUAND.startswith("/"):
    IMAGES = d["images"][::int(QUAND[1:])]
else:
    T = [float(x) for x in QUAND.split(",")]
    IMAGES = [min(d["images"], key=lambda im: abs(im["t"] - x)) for x in T]
for im in IMAGES:
    t = im["t"]
    viser(t, im)
    objs = []
    voile = im.get("voile")
    kv = 1 - voile["tr"] if voile else 0
    for p in im["pieces"]:
        M = A @ mat44(p["cf"])
        if p["nom"] in MAILLES:
            objs.append(poser(MAILLES[p["nom"]], M @ Matrix.Diagonal((*p["taille"], 1)), R.materiau(p["c"], 1 - p["tr"], p["neon"], True), False))
        else:
            c = [a + (b - a) * kv for a, b in zip(p["c"], voile["c"])] if voile else p["c"]
            objs.append(poser(CUBE, M @ Matrix.Diagonal((*[x * .985 for x in p["taille"]], 1)) @ Ai, R.materiau(c, 1 - p["tr"], False, lueur=kv * .45), False))
            if p["nom"] == "Head":                # un visage simple, pour lire où elle regarde
                s = p["taille"][1] / 1.2
                for x, y, sx, sy in ((-.2, .1, .1, .2), (.2, .1, .1, .2), (0, -.24, .34, .07)):
                    objs.append(poser(CUBE, M @ Matrix.Translation((x * s, y * s, -.60 * s)) @ Matrix.Diagonal((sx * s, sy * s, .02, 1)) @ Ai, R.materiau((.10, .09, .09), 1 - p["tr"]), False))
    for q in im.get("images", []):                # les images collées sur une plaque
        M = A @ mat44(q["cf"])
        X, Y, Z = q["taille"]
        e = .012 * q["z"]
        if q["face"] == "Top":
            c, x, y = Vector((0, Y / 2 + e, 0)), Vector((X / 2, 0, 0)), Vector((0, 0, -Z / 2))
        elif q["face"] == "Back":
            c, x, y = Vector((0, 0, Z / 2 + e)), Vector((X / 2, 0, 0)), Vector((0, Y / 2, 0))
        else:
            c, x, y = Vector((0, 0, -Z / 2 - e)), Vector((-X / 2, 0, 0)), Vector((0, Y / 2, 0))
        c, M3 = M @ c, M.to_3x3()
        n = (M3 @ x).cross(M3 @ y)
        if n.dot(CAM - c) > 0:                    # (une image ne se voit que de son côté)
            if q["im"] in ("nuit", "semis") and q["face"] == "Front" and q["taille"][0] > 12:
                c = c + (CAM - c).normalized() * (.05 if q["im"] == "semis" else 0)
            objs.append(carre(c, M3 @ x, M3 @ y, image(q["c"], 1 - q["tr"], IMGS[q["im"]], jour=JOUR if q["im"] == "rond" else .95)))
    for q in im["particules"]:
        if q["tr"] > .99 or q["s"] < .01:
            continue
        c = P(q["p"])
        z = (CAM - c).normalized()
        x = (Vector((0, 0, 1)).cross(z)).normalized()
        y = z.cross(x)
        c = c + z * q["z"]
        a = math.radians(q["rot"])
        x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        h = q["s"] / 2
        objs.append(carre(c, x * h, y * h, image(q["c"], 1 - q["tr"], IMGS[q["im"]], q["em"], q["br"], JOUR if q["im"] == "bouffee" else 1)))
    if im.get("faisceau"):
        q = im["faisceau"]
        a, b_ = P(q["a"]), P(q["b"])
        x = (b_ - a).cross(CAM - a).normalized()
        n = 10                                    # (un trapèze découpé en bandes : l'image ne se plie pas)
        m = image(q["c"], 1 - q["tr"], IMGS["faisceau"], q["em"])
        me = bpy.data.meshes.new("f")
        pts, faces = [], []
        for i in range(n + 1):
            c, l = a.lerp(b_, i / n), (q["la"] + (q["lb"] - q["la"]) * i / n) / 2
            pts += [tuple(c - x * l), tuple(c + x * l)]
        for i in range(n):
            faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        me.from_pydata(pts, [], faces)
        u = me.uv_layers.new(name="UV")
        for i in range(n):
            for l, uv in zip(range(4), ((i / n, 0), (i / n, 1), ((i + 1) / n, 1), ((i + 1) / n, 0))):
                u.data[4 * i + l].uv = uv
        objs.append(poser(me, Matrix(), m, False))
    for h in im["traines"]:
        for p, q in zip(h, h[1:]):
            a, b_ = (P(p["a"]) + P(p["b"])) / 2, (P(q["a"]) + P(q["b"])) / 2
            l = (P(p["a"]) - P(p["b"])).length / 2
            if (a - b_).length < 1e-3:
                continue
            x = (b_ - a).cross(CAM - a).normalized() * l
            objs.append(quad(a - x, a + x, b_ + x, b_ - x, image(q["c"], 1 - (p["tr"] + q["tr"]) / 2, None, .4)))
    if im["lumiere"] > .01:
        l = bpy.data.lights.new("l", "POINT")
        l.color, l.energy = R.lin((200 / 255, 118 / 255, 44 / 255)), 90 * im["lumiere"]
        lo = bpy.data.objects.new("l", l)
        lo.location = P(im["lumPos"])
        SC.collection.objects.link(lo)
        objs.append(lo)
    nom = "%s_%s%s_%03d" % (os.path.splitext(os.path.basename(SCENE))[0], VUE, "" if DECOR == "clair" else "_" + DECOR, round(t * 100))
    R.finir(SC, os.path.join(SORTIE, nom + ".png"), ("%.2f s" % t).replace(".", ","), 1920 if VUE == "loin" else None)
    for o in objs:
        da = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if isinstance(da, bpy.types.Mesh):
            bpy.data.meshes.remove(da)
        else:
            bpy.data.lights.remove(da)
    for m in [m for m in bpy.data.materials if m.users == 0]:
        bpy.data.materials.remove(m)
print("FINI")
