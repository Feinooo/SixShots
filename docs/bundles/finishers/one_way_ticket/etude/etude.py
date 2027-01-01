# -*- coding: utf-8 -*-
"""
Images d'étude de ONE WAY TICKET, à partir de ce que le VRAI module a calculé (banc.py -> *.json) et du vrai FBX.
    bash blender/bundles/lancer_blender.sh etude.py -- <sortie> <largeur> <scene.json>:<vue>[:t1,t2,...|tout][:decor] ...
vues : pres (l'écran du tueur, FOV 80), zoom (le même oeil, cadré sur le billet), gravure et coin (de près), loin (à 40 studs, le centre d'un écran 1080p), cote (un autre
joueur, à 17 studs). decor : clair, bleu ou nuit ; « +adv » : un adversaire derrière (scène « adversaire »).
OW_BILLET=<png> : une autre image (les couleurs). Le rendu est celui de Blender, calé sur les captures du jeu (rendu.py) : ce n'est pas Roblox.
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
SORTIE, LARG, TRAVAUX = args[0], int(args[1]), args[2:]
A = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
Ai = A.inverted()
SC = bpy.context.scene


def P(v):
    return A @ Vector(v)


def mat44(cf):
    x, y, z, *r = cf
    return Matrix(((r[0], r[1], r[2], x), (r[3], r[4], r[5], y), (r[6], r[7], r[8], z), (0, 0, 0, 1)))


for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(MON, "SheriffLastTrain_Effets.fbx"))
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


def forme(f, biseau):
    b = bmesh.new()
    f(b)
    bmesh.ops.bevel(b, geom=b.edges[:], offset=biseau, segments=2, affect="EDGES", profile=.5)
    m = bpy.data.meshes.new("f")
    b.to_mesh(m)
    for p in m.polygons:
        p.use_smooth = False
    return m


CUBE = forme(lambda b: bmesh.ops.create_cube(b, size=1), 1e-4)
BLOC = forme(lambda b: bmesh.ops.create_cube(b, size=1), .09)
TETE = forme(lambda b: bmesh.ops.create_cone(b, cap_ends=True, segments=20, radius1=.5, radius2=.5, depth=1), .03)
IMGS = {k: bpy.data.images.load(p) for k, p in (("bouffee", os.path.join(MON, "..", "..", "..", "couteaux", "finishers", "lasttrain", "LT_Bouffee.png")), ("souffle", os.path.join(MON, "OW_Souffle.png")),
                                                 ("visage", os.path.join(MON, "OW_Visage.png")), ("billet", os.environ.get("OW_BILLET") or os.path.join(MON, "OW_Billet.png")))}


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


def scene(chemin, vue, temps, decor, adv):
    d = json.load(open(chemin, encoding="utf-8"))
    for o in list(SC.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    MSOL, MMUR = R.lieu(SC, decor)
    for b in d["boites"]:
        mi, ma = Vector(b["min"]), Vector(b["max"])
        m = MSOL if b["nom"] == "sol" else MMUR
        if vue == "cote" and "sol" != b["nom"] and "fond" not in b["nom"]:
            m = R.materiau(R.DECORS[decor][1], .22)
        boite((mi + ma) / 2, ma - mi, m, "plafond" not in b["nom"])
    if [b["nom"] for b in d["boites"]] == ["sol"]:
        boite(Vector((0, 6, -21)), (120, 12, 2), MMUR)
        boite(Vector((-34, 6, 0)), (2, 12, 120), MMUR)
    cam = bpy.data.cameras.new("c")
    co = bpy.data.objects.new("c", cam)
    SC.collection.objects.link(co)
    SC.camera = co
    cam.sensor_fit = "VERTICAL"
    haut0 = max(min(p["cf"][1] for p in d["images"][0]["pieces"]), 0)
    if vue == "loin":
        oeil, vise, fov = Vector((9, 6.5, 39)), Vector((0, 4.2, -3)), 80
    elif vue == "cote":
        oeil, vise, fov = Vector((14, 6, 9)), Vector((.5, haut0 + 4.0, -1.5)), 58
    else:
        oeil, vise, fov = Vector(d["tueur"]) + Vector((0, 1.6, 0)), Vector((0, haut0 + 3.4, 0)), 80
        if vue == "zoom":
            vise, fov = Vector((.6, haut0 + 4.9, -1.3)), 46
        elif vue == "gravure":
            vise, fov = Vector((0, haut0 + 4.6, -1.3)), 18
        elif vue == "coin":
            vise, fov = Vector((2.4, haut0 + 8.6, -1.3)), 16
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
    JOUR = .45 if decor == "nuit" else 1.0
    for im in d["images"]:
        t = im["t"]
        if temps and not any(abs(t - x) < .009 for x in temps):
            continue
        objs = []
        for p in im["pieces"]:
            M = A @ mat44(p["cf"])
            nom, al = p["nom"], 1 - p["tr"]
            if nom in MAILLES and not p["corps"]:
                metal = nom.startswith("Pince") or nom == "Fente"
                if p["tex"]:
                    m = R.materiau(p["c"], al, image=IMGS["billet"], opaque=True, mat=.9)
                else:
                    m = R.materiau(p["c"], al, sommet=True, mat=.38 if metal else .9, metal=.25 if metal else 0)
                objs.append(poser(MAILLES[nom], M @ Matrix.Diagonal((*[max(x, 1e-3) for x in p["taille"]], 1)), m, al > .9 and not nom.startswith(("Hach", "Tamp"))))
            else:
                S = Matrix.Diagonal((*p["taille"], 1))
                me = TETE if nom == "Head" else BLOC
                objs.append(poser(me, M @ S @ Ai, R.materiau(p["c"], al), True))
                if im.get("contour", 1) < .9:      # le contour (Highlight) : la même pièce, un peu plus grande, à l'encre, juste derrière
                    e = .045
                    n = min(range(3), key=lambda i: p["taille"][i])
                    S2 = Matrix.Diagonal((*[x + (e if i != n else -x * .9) for i, x in enumerate(p["taille"])], 1))
                    objs.append(poser(me, M @ S2 @ Ai, R.materiau((66 / 255, 38 / 255, 26 / 255), 1 - im["contour"])))
                if nom == "Head" and not im["visage"]:
                    for x, y, sx, sy in ((-.2, .1, .1, .2), (.2, .1, .1, .2), (0, -.24, .34, .07)):
                        objs.append(poser(CUBE, M @ S @ Matrix.Translation((x / 1.2, y / 1.2, -.50)) @ Matrix.Diagonal((sx / 1.2, sy / 1.2, .03, 1)) @ Ai, R.materiau((.10, .09, .09), al)))
        for q in im["images"]:
            M = A @ mat44(q["cf"])
            c, x, y = M @ Vector((0, 0, -q["taille"][2] / 2)), M.to_3x3() @ Vector((-q["taille"][0] / 2, 0, 0)), M.to_3x3() @ Vector((0, q["taille"][1] / 2, 0))
            objs.append(carre(c, x, y, R.materiau(q["c"], 1 - q["tr"], image=IMGS[q["im"]])))
        for q in im["particules"]:
            if q["tr"] > .99 or q["s"] < .01:
                continue
            c = P(q["p"])
            z = (CAM - c).normalized()
            x = Vector((0, 0, 1)).cross(z).normalized()
            y = z.cross(x)
            c = c + z * q["z"]
            if q["im"] == "souffle":             # (le haut de l'image suit la vitesse)
                v = (A.to_3x3() @ Vector(q["v"])).normalized()
                y = (v - z * v.dot(z)).normalized()
                x = y.cross(z)
            else:
                a = math.radians(q["rot"])
                x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
            h = q["s"] / 2
            objs.append(carre(c, x * h, y * h, R.materiau([v * JOUR for v in q["c"]], 1 - q["tr"], True, image=IMGS[q["im"]], dos=True)))
        if im["lumiere"] > .01:
            l = bpy.data.lights.new("l", "POINT")
            l.color, l.energy = R.lin((200 / 255, 118 / 255, 44 / 255)), 60 * im["lumiere"]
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
