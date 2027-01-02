# -*- coding: utf-8 -*-
"""
Images d'étude des deux finishers du BLACKTHORN (script repris de ceux du SWITCHBACK), à partir de ce que le VRAI module a calculé (banc.py -> *.json) et des vrais FBX.
    bash blender/bundles/lancer_blender.sh etude.py -- <sortie> <largeur> <finisher>_<scène>.json:<vue>[:t1,t2,...|tout][:decor] ...
vues : tueur (l'écran du joueur, FOV 80), zoom (le même oeil, cadré), loin (à 40 studs, le centre d'un écran 1080p), cote (un autre joueur).
decor : clair, bleu ou nuit ; « +adv » : un adversaire derrière (scène « adversaire »). Lumières, sol et murs : ceux de ONE WAY TICKET (rendu.py), calés
sur des captures du jeu ; en plus, un ciel qui se reflète dans le métal. Ce n'est pas Roblox.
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
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.normpath(os.path.join(ICI, *[".."] * 4, "bundles", "finishers", "one_way_ticket", "etude")))
import rendu as R
args = sys.argv[sys.argv.index("--") + 1:]
SORTIE, LARG, TRAVAUX = args[0], int(args[1]), args[2:]
A = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))          # jeu (x, y, z) -> Blender (-x, z, y)
Ai = A.inverted()
SC = bpy.context.scene
P = lambda v: A @ Vector(v)


def mat44(cf):
    x, y, z, *r = cf
    return Matrix(((r[0], r[1], r[2], x), (r[3], r[4], r[5], y), (r[6], r[7], r[8], z), (0, 0, 0, 1)))


MAILLES = {}
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for f in (("planted", "Blackthorn_Effets.fbx"), ("roped_in", "SheriffBlackthorn_Effets.fbx")):
    bpy.ops.import_scene.fbx(filepath=os.path.join(ICI, "..", "..", *f))
    bpy.context.view_layer.update()
    for o in list(SC.objects):
        if o.type == "MESH" and not o.name.startswith("Marqueur"):
            me = o.data.copy()
            me.transform(Ai @ o.matrix_world)
            v = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", v)
            v = v.reshape(-1, 3)
            MAILLES[o.name] = (me, v.min(0), v.max(0))
        bpy.data.objects.remove(o, do_unlink=True)


def forme(f, biseau):
    b = bmesh.new()
    f(b)
    bmesh.ops.bevel(b, geom=b.edges[:], offset=biseau, segments=2, affect="EDGES", profile=.5)
    m = bpy.data.meshes.new("f")
    b.to_mesh(m)
    return m


CUBE = forme(lambda b: bmesh.ops.create_cube(b, size=1), 1e-4)
BLOC = forme(lambda b: bmesh.ops.create_cube(b, size=1), .09)
TETE = forme(lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=20, radius1=.5, radius2=.5, depth=1), .03)
DEPOT = os.path.normpath(os.path.join(ICI, *[".."] * 5))
IMAGES = {k: bpy.data.images.load(os.path.join(DEPOT, *c)) for k, c in {"eclat": ("docs", "skins_v2", "finishers", "folded", "SB_Eclat.png"),
          "poussiere": ("docs", "couteaux", "finishers", "lasttrain", "LT_Bouffee.png"), "fibre": ("blender", "pirate", "textures", "PI_Poussiere.png")}.items()}      # (celles déjà en ligne)


def retourner(me):
    m = me.copy()
    m.flip_normals()
    return m


COQUE, COQUE_T = retourner(BLOC), retourner(TETE)


def poser(me, M, m, ombre=False):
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
    me = bpy.data.meshes.new("q")
    me.from_pydata([tuple(c - x - y), tuple(c + x - y), tuple(c + x + y), tuple(c - x + y)], [], [(0, 1, 2, 3)])
    u = me.uv_layers.new(name="UV")
    for l, uv in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))):
        u.data[l].uv = uv
    return poser(me, Matrix(), m)


def mat_ruban(c):
    m = bpy.data.materials.new("ruban")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    v, e, t, x = N.new("ShaderNodeVertexColor"), N.new("ShaderNodeEmission"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
    v.layer_name = "a"
    e.inputs[0].default_value = (*R.lin(c), 1)
    L.new(v.outputs[0], x.inputs[0])
    L.new(t.outputs[0], x.inputs[1])
    L.new(e.outputs[0], x.inputs[2])
    L.new(x.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    return m


def ruban(q, CAM, jour):
    p = np.array([P(v) for v in q["pts"]])
    u = np.linspace(0, 1, len(p))
    l, a = q["l0"] + (q["l1"] - q["l0"]) * u, np.interp(u, [0, .5, 1], [q["a0"], q["am"], q["a1"]])
    c = np.cross(np.gradient(p, axis=0), np.array(CAM) - p)
    c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-9)
    d = np.array(CAM) - p
    p = p + d / np.linalg.norm(d, axis=1, keepdims=True) * (q["z"] + .01)
    v = [tuple(x) for x in np.concatenate([p - c * l[:, None] / 2, p + c * l[:, None] / 2])]
    n = len(p)
    me = bpy.data.meshes.new("r")
    me.from_pydata(v, [], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)])
    k = me.color_attributes.new("a", "FLOAT_COLOR", "POINT")
    k.data.foreach_set("color", [x for g in np.concatenate([a, a]) for x in (g, g, g, 1)])
    return poser(me, Matrix(), mat_ruban([x * jour for x in q["c"]]))


def ciel_reflete():
    """ce que le métal reflète : un ciel clair en haut, l'horizon pâle, le sol gris"""
    N, L = SC.world.node_tree.nodes, SC.world.node_tree.links
    bg = [x for x in N if x.type == "BACKGROUND"][0]
    c, s, r = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeValToRGB")
    m = N.new("ShaderNodeMapRange")
    m.inputs[1].default_value, m.inputs[2].default_value = -1, 1
    L.new(c.outputs["Generated"], s.inputs[0])
    L.new(s.outputs[2], m.inputs[0])
    L.new(m.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0, (.42, .44, .48, 1)
    e[1].position, e[1].color = 1, (.62, .74, .95, 1)
    for x, k in ((.44, (.34, .36, .40, 1)), (.52, (1.0, 1.0, 1.0, 1)), (.66, (.80, .88, 1.0, 1))):
        n = e.new(x)
        n.color = k
    L.new(r.outputs[0], bg.inputs[0])


def scene(chemin, vue, temps, decor, adv):
    d = json.load(open(chemin, encoding="utf-8"))
    for o in list(SC.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    MSOL, MMUR = R.lieu(SC, decor)
    ciel_reflete()
    for b in d["boites"]:
        mi, ma = Vector(b["min"]), Vector(b["max"])
        boite((mi + ma) / 2, ma - mi, MSOL if b["nom"].startswith("sol") else MMUR, "plafond" not in b["nom"])
    if [b["nom"] for b in d["boites"]] == ["sol"]:
        boite(Vector((0, 6, -21)), (120, 12, 2), MMUR)
        boite(Vector((-34, 6, 0)), (2, 12, 120), MMUR)
    cam = bpy.data.cameras.new("c")
    co = bpy.data.objects.new("c", cam)
    SC.collection.objects.link(co)
    SC.camera = co
    cam.sensor_fit = "VERTICAL"
    haut0 = max(min(p["cf"][1] for p in d["images"][0]["pieces"]), 0)
    if haut0 < 1:
        haut0 = 0
    oeil, vise, fov = Vector(d["camera"]), Vector((0, haut0 + 3.2, 0)), 80
    if vue == "loin":
        vise = Vector((0, 4.2, -1))
    elif vue == "cote":
        vise, fov = Vector((0, haut0 + 3.8, 0)), 52
    elif vue == "zoom":
        vise, fov = Vector((0, haut0 + 4.0, 0)), 46
    cam.angle = math.radians(fov)
    co.matrix_world = Matrix.Translation(P(oeil)) @ (P(vise) - P(oeil)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    CAM = P(oeil)
    SC.render.engine = "BLENDER_EEVEE"
    SC.view_settings.view_transform = "Standard"
    SC.eevee.taa_render_samples = 16
    SC.render.use_border = SC.render.use_crop_to_border = False
    SC.render.resolution_percentage = 100
    SC.render.resolution_x, SC.render.resolution_y = LARG, (LARG * 9 // 16) // 2 * 2
    if vue == "loin":
        SC.render.resolution_x, SC.render.resolution_y = 1920, 1080
        SC.render.use_border, SC.render.use_crop_to_border = True, True
        SC.render.border_min_x, SC.render.border_max_x, SC.render.border_min_y, SC.render.border_max_y = 1 / 3, 2 / 3, 1 / 3, 2 / 3
    JOUR = .55 if decor == "nuit" else 1.0
    for im in d["images"]:
        t = im["t"]
        if temps and not any(abs(t - x) < .009 for x in temps):
            continue
        objs = []
        v = im.get("voile")
        for p in im["pieces"]:
            M = A @ mat44(p["cf"])
            nom, al = p["nom"], 1 - p["tr"]
            if nom in MAILLES and not p["corps"]:
                me, mi, ma = MAILLES[nom]
                S = Matrix.Diagonal((*[x / max(y, 1e-3) for x, y in zip(p["taille"], ma - mi)], 1)) @ Matrix.Translation(-Vector((mi + ma) / 2))
                metal = p["mat"] == "Metal"
                objs.append(poser(me, M @ S, R.materiau(p["c"], al, sommet=True, mat=.34 if metal else .5, metal=.85 if metal else 0)))      # (sans ombre, comme dans le jeu)
            else:
                S = Matrix.Diagonal((*p["taille"], 1))
                k = 1 - v["tr"] if v else 0
                c = [a * (1 - k) + b * k for a, b in zip(p["c"], v["c"])] if v else p["c"]
                me = TETE if nom == "Head" else BLOC
                objs.append(poser(me, M @ S @ Ai, R.materiau(c, al, lueur=.25 * k), True))
                if v and v["bord"] < .9 and al > .5:       # le contour blanc (Highlight) : la même pièce, un peu plus grande, vue de l'intérieur
                    S2 = Matrix.Diagonal((*[x + .05 for x in p["taille"]], 1))
                    objs.append(poser(COQUE_T if nom == "Head" else COQUE, M @ S2 @ Ai, R.materiau((.9 * JOUR,) * 3, al * (1 - v["bord"]), True, eclaire=1)))
                    objs[-1].data.materials[0].node_tree.nodes["Emission"].inputs[1].default_value = 1
        for q in im["beams"]:
            if max(q["a0"], q["am"], q["a1"]) > .01:
                objs.append(ruban(q, CAM, JOUR))
        for q in im["particules"]:
            if q["tr"] > .99 or q["s"] < .01:
                continue
            c = P(q["p"])
            z = (CAM - c).normalized()
            x = Vector((0, 0, 1)).cross(z).normalized()
            y = z.cross(x)
            c = c + z * q["z"]
            a = math.radians(q["rot"])
            x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
            h = q["s"] / 2
            objs.append(carre(c, x * h, y * h, R.materiau([v_ * JOUR for v_ in q["c"]], 1 - q["tr"], True, image=IMAGES.get(q["im"], IMAGES["eclat"]), dos=True, eclaire=1.5 if q["im"] == "eclat" else 1)))
        if im["lumiere"] > .01:
            l = bpy.data.lights.new("l", "POINT")
            l.color, l.energy = R.lin((214 / 255, 226 / 255, 232 / 255)), 60 * im["lumiere"]
            lo = bpy.data.objects.new("l", l)
            lo.location = P(im["lumPos"])
            SC.collection.objects.link(lo)
            objs.append(lo)
        if adv:                                  # l'adversaire de la scène « adversaire »
            c = Vector((-7 + 6 * t, 0, -12))
            for (dx, y, lx, h), tt in (((0, 3.0, 2, 1.8), (.78, .26, .22)), ((0, 4.6, 1.2, 1.2), (.9, .72, .57)), ((-.5, 1.05, .95, 2.1), (.23, .24, .3)), ((.5, 1.05, .95, 2.1), (.23, .24, .3)), ((-1.5, 3.0, .9, 1.9), (.9, .72, .57)), ((1.5, 3.0, .9, 1.9), (.9, .72, .57))):
                objs.append(boite(Vector((c.x + dx, y, c.z)), (lx, h, 1), R.materiau(tt)))
        nom = "%s_%s%s_%03d" % (os.path.splitext(os.path.basename(chemin))[0], vue, "" if decor == "clair" else "_" + decor, round(t * 100))
        R.finir(SC, os.path.join(SORTIE, nom + ".png"), ("%.2f s" % t).replace(".", ","), 1920 if vue == "loin" else None)
        for o in objs:
            da = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            (bpy.data.meshes if isinstance(da, bpy.types.Mesh) else bpy.data.lights).remove(da)
        for m in [m for m in bpy.data.materials if m.users == 0]:
            bpy.data.materials.remove(m)


for w in TRAVAUX:
    q = w.replace("C:", "C|").split(":")
    q[0] = q[0].replace("C|", "C:")
    dec = q[3] if len(q) > 3 else "clair"
    scene(q[0], q[1], [float(x) for x in q[2].split(",")] if len(q) > 2 and q[2] != "tout" else None, dec.replace("+adv", "") or "clair", "+adv" in dec)
print("FINI")
