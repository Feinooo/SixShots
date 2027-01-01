# -*- coding: utf-8 -*-
"""
Images d'étude du finisher GULP, à partir de ce que le VRAI module a calculé (banc.py -> gulp_*.json), avec le VRAI FBX et les VRAIES images.
    bash .../lancer_blender.sh etude.py -- <scene.json> <dossier de sortie> <vue> [t1,t2,...|tout|ips:30] [largeur] [decor] [options]
vues : pres (l'écran du tueur, FOV 80), zoom (le même, resserré), loin (le centre de l'écran du tueur, pour la scène à 40 studs), cote (un autre joueur, de côté), libre:x,y,z
decor : clair, bleu ou nuit. options (séparées par des virgules) : adversaires (deux joueurs 5 et 10 studs derrière), arme (la place du Sheriff à l'écran).
Le rendu est celui de Blender, calé sur les captures du jeu (rendu.py) : ce n'est pas Roblox.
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
sys.path.insert(0, ICI)
import rendu as R
args = sys.argv[sys.argv.index("--") + 1:]
SCENE, SORTIE, VUE = args[0], args[1], args[2]
TEMPS = args[3] if len(args) > 3 else "tout"
LARG = int(args[4]) if len(args) > 4 else 960
DECOR = args[5] if len(args) > 5 else "clair"
OPTIONS = args[6].split(",") if len(args) > 6 else []
d = json.load(open(SCENE, encoding="utf-8"))
if TEMPS.startswith("ips:"):
    TEMPS = [i / float(TEMPS[4:]) for i in range(int(2.0 * float(TEMPS[4:])) + 1)]
elif TEMPS != "tout":
    TEMPS = [float(x) for x in TEMPS.split(",")]
else:
    TEMPS = [i["t"] for i in d["images"]]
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


# ---- le leurre : chaque maille dans le repère du jeu, centrée, ramenée à une boîte de 1
bpy.ops.import_scene.fbx(filepath=os.path.join(MON, "SheriffBigCatch_Effets.fbx"))
bpy.context.view_layer.update()
MAILLES = {}
for o in list(SC.objects):
    if o.type == "MESH" and not o.name.startswith("Marqueur"):
        me = o.data.copy()
        me.transform(o.matrix_world)
        me.transform(Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        mi, ma = v.min(0), v.max(0)
        me.transform(Matrix.Diagonal((*(1 / np.maximum(ma - mi, 1e-3)), 1)) @ Matrix.Translation(-Vector((mi + ma) / 2)))
        MAILLES[o.name] = me
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
b = bmesh.new()
bmesh.ops.create_cube(b, size=1)
CUBE = bpy.data.meshes.new("cube")
b.to_mesh(CUBE)
IMGS = {k: bpy.data.images.load(os.path.join(MON, "SB_%s.png" % n)) for k, n in (("eau", "Eau"), ("cercle", "Cercle"), ("goutte", "Goutte"), ("bulle", "Bulle"), ("clac", "Clac"))}
PEINTURE = bpy.data.images.load(os.environ.get("SB_PEINTURE") or os.path.join(MON, "SB_Leurre.png"))


def bois(alpha):
    m = R.materiau((1, 1, 1), 1.0, image=None)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    t = N.new("ShaderNodeTexImage")
    t.image = PEINTURE
    L.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .5
    m.use_backface_culling = True
    if alpha < .999:
        out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
        tr, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        L.new(tr.outputs[0], mx.inputs[1])
        L.new(b.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = "BLENDED"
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


def carre(c, x, y, m):
    """un carré texturé de centre c, demi-côtés x et y (vecteurs)"""
    me = bpy.data.meshes.new("q")
    me.from_pydata([tuple(c - x - y), tuple(c + x - y), tuple(c + x + y), tuple(c - x + y)], [], [(0, 1, 2, 3)])
    u = me.uv_layers.new(name="UV")
    for l, uv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
        u.data[l].uv = uv
    return poser(me, Matrix(), m, False)


# ---- le décor
MSOL, MMUR = R.lieu(SC, DECOR)
nus = [b["nom"] for b in d["boites"]] == ["sol"]
for b in d["boites"]:
    mi, ma = Vector(b["min"]), Vector(b["max"])
    m = MSOL if b["nom"] in ("sol", "plancher") else MMUR
    if VUE.startswith("libre") and any(x in b["nom"] for x in ("gauche", "droite", "plafond", "écran", "face")):
        m = R.materiau(R.DECORS[DECOR][1], .22)
    boite((mi + ma) / 2, ma - mi, m, "plafond" not in b["nom"])
if nus:                                              # (en plein air : un mur au loin, comme sur les captures)
    boite(Vector((0, 6, -24)), (120, 12, 2), MMUR)
    boite(Vector((-38, 6, 0)), (2, 12, 120), MMUR)
if "adversaires" in OPTIONS:
    peau, bas = [x / 255 for x in (234, 184, 146)], [x / 255 for x in (58, 62, 78)]
    for s, recul, haut in ((-3.0, 5, (.78, .26, .22)), (4.6, 10, (.24, .36, .76))):
        for (dx, y, l, h), t in (((0, 3.0, 2, 1.8), haut), ((0, 4.6, 1.2, 1.2), peau), ((-.5, 1.05, .95, 2.1), bas), ((.5, 1.05, .95, 2.1), bas), ((-1.5, 3.0, .9, 1.9), peau), ((1.5, 3.0, .9, 1.9), peau)):
            boite(Vector((s + dx, y, -recul)), (l, h, 1), R.materiau(t))
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
SC.collection.objects.link(co)
SC.camera = co
cam.sensor_fit = "VERTICAL"
pv = Vector(d["victime"])
if VUE in ("pres", "zoom", "loin"):
    oeil, vise, fov = Vector(d["tueur"]) + Vector((0, 1.6, 0)), pv + Vector((0, 3.1, 0)), 80
elif VUE == "cote":
    oeil, vise, fov = Vector(d["camera"]), pv + Vector((-2.2, 2.6, 0)), 62
else:
    oeil, vise, fov = Vector([float(x) for x in VUE[6:].split(",")]), pv + Vector((-2.2, 2.6, 0)), 62
cam.angle = math.radians(fov)
co.matrix_world = Matrix.Translation(P(oeil)) @ (P(vise) - P(oeil)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
CAM = P(oeil)
SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"
SC.eevee.taa_render_samples = 24
SC.render.resolution_x, SC.render.resolution_y = LARG, LARG * 9 // 16
k = {"zoom": 2.1, "loin": 3.0}.get(VUE)
SC.render.use_border = SC.render.use_crop_to_border = False
if k:                                                # le centre de l'écran, LARG pixels de large
    SC.render.resolution_x, SC.render.resolution_y = int(LARG * k), int(LARG * k * 9 / 16)
    SC.render.use_border, SC.render.use_crop_to_border = True, True
    SC.render.border_min_x, SC.render.border_max_x = .5 - .5 / k, .5 + .5 / k
    SC.render.border_min_y, SC.render.border_max_y = .5 - .5 / k - (.03 if VUE == "zoom" else 0), .5 + .5 / k - (.03 if VUE == "zoom" else 0)
if "arme" in OPTIONS:                                # la place du Sheriff et du bras, en bas à droite de l'écran du tueur
    h = math.tan(math.radians(fov / 2))
    pts = [(.545, .535), (.60, .50), (.66, .55), (.74, .70), (.86, .86), (.95, 1.01), (.62, 1.01), (.60, .78), (.565, .66)]
    me = bpy.data.meshes.new("arme")
    me.from_pydata([((x - .5) * 2 * h * 16 / 9 * .5, (.5 - y) * 2 * h * .5, -.5) for x, y in pts], [], [tuple(range(len(pts)))])
    o = bpy.data.objects.new("arme", me)
    me.materials.append(R.materiau((.30, .32, .38), 1, dos=True))
    o.matrix_world = co.matrix_world
    o.visible_shadow = False
    SC.collection.objects.link(o)

temps = [i["t"] for i in d["images"]]
for voulu in TEMPS:
    im = d["images"][min(range(len(temps)), key=lambda i: abs(temps[i] - voulu))]
    t = im["t"]
    objs = []
    for p in im["pieces"]:
        M = A @ mat44(p["cf"])
        if p["nom"] in MAILLES:
            m = R.materiau(p["c"], 1 - p["tr"], dos=True) if p["nom"] == "Ombre" else bois(1 - p["tr"])
            objs.append(poser(MAILLES[p["nom"]], M @ Matrix.Diagonal((*p["taille"], 1)), m, False))
        else:
            objs.append(poser(CUBE, M @ Matrix.Diagonal((*[x * .985 for x in p["taille"]], 1)) @ Ai, R.materiau(p["c"], 1 - p["tr"]), False))
            if p["nom"] == "Head":                # un visage simple, pour lire où elle regarde
                f = p["taille"][0] / 1.2
                for x, y, sx, sy in ((-.2, .1, .1, .2), (.2, .1, .1, .2), (0, -.24, .34, .07)):
                    objs.append(poser(CUBE, M @ Matrix.Translation((x * f, y * f, -.60 * f)) @ Matrix.Diagonal((sx * f, sy * f, .02, 1)) @ Ai, R.materiau((.10, .09, .09)), False))
    for n, q in enumerate(im["images"]):          # les images à plat (face du dessus)
        M = A @ mat44(q["cf"])
        c, x, y = M @ Vector((0, q["taille"][1] / 2 + .01 * n, 0)), M.to_3x3() @ Vector((q["taille"][0] / 2, 0, 0)), M.to_3x3() @ Vector((0, 0, -q["taille"][2] / 2))
        objs.append(carre(c, x, y, R.materiau(q["c"], 1 - q["tr"], True, image=IMGS[q["im"]], dos=True, eclaire=.95)))
    for q in im["particules"]:
        if q["tr"] > .99 or q["s"] < .01:
            continue
        c = P(q["p"])
        z = (CAM - c).normalized()
        x = Vector((0, 0, 1)).cross(z).normalized()
        y = z.cross(x)
        v = P(q["v"])
        if q["file"] and v.length > .1:           # (orientée par sa vitesse : la pointe de la goutte derrière elle)
            v = v - z * v.dot(z)
            if v.length > .05:
                y = -v.normalized()
                x = y.cross(z).normalized()
        elif q["rot"]:
            a = math.radians(q["rot"])
            x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        c = c + z * q["z"]
        h = q["s"] / 2
        objs.append(carre(c, x * h, y * h, R.materiau(q["c"], 1 - q["tr"], True, image=IMGS[q["im"]], dos=True)))
    nom = "%s_%s%s_%03d" % (os.path.splitext(os.path.basename(SCENE))[0], VUE.split(":")[0], "" if DECOR == "clair" else "_" + DECOR, round(t * 100))
    R.finir(SC, os.path.join(SORTIE, nom + ".png"), ("%.2f s" % t).replace(".", ","), int(LARG * k) if k else None)
    for o in objs:
        da = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(da)
    for m in [m for m in bpy.data.materials if m.users == 0]:
        bpy.data.materials.remove(m)
print("FINI")
