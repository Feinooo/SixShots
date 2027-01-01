# -*- coding: utf-8 -*-
"""
Le leurre tout seul, monté comme dans le jeu, pour juger la forme et la peinture.
    bash .../lancer_blender.sh maquette.py -- <dossier de sortie> [largeur] [vues] [machoire en degres] [image]
vues : flanc,trois_quarts,face,dos,dessous,plie   (plie : la pose du saut, gueule ouverte)
"""
import bpy
import math
import os
import sys
import numpy as np
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(ICI)
sys.path[:0] = [ICI, MON]
import json
import rendu as R
a = sys.argv[sys.argv.index("--") + 1:]
SORTIE, LARG = a[0], int(a[1]) if len(a) > 1 else 900
VUES = a[2].split(",") if len(a) > 2 else ["flanc", "trois_quarts", "face", "dos"]
GUEULE = float(a[3]) if len(a) > 3 else 0
IMAGE = a[4] if len(a) > 4 else os.path.join(MON, "SB_Leurre.png")
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(MON, "SheriffBigCatch_Effets.fbx"))
bpy.context.view_layer.update()
im = bpy.data.images.load(IMAGE)
m = bpy.data.materials.new("bois")
m.use_nodes = True
N, L = m.node_tree.nodes, m.node_tree.links
b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
t = N.new("ShaderNodeTexImage")
t.image = im
L.new(t.outputs[0], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = .42
m.use_backface_culling = True
P = {k: Vector(v) for k, v in json.load(open(os.path.join(MON, "fiche.json"), encoding="utf-8"))["pivots"].items()}
O = {}
for o in list(SC.objects):
    if o.name.startswith("Marqueur") or o.name == "Ombre" or "Bosse" in o.name and "bosse" not in VUES:
        bpy.data.objects.remove(o, do_unlink=True)
        continue
    o.data.materials.clear()
    o.data.materials.append(m)
    O[o.name] = (o, o.matrix_world.copy())


def autour(p, r):
    return Matrix.Translation(p) @ r @ Matrix.Translation(-p)


def monter(g, tete=0, j1=0, j2=0, q=0):
    """angles en degrés, axe x ; positif = le nez monte / la partie de derrière descend"""
    X = lambda d: Matrix.Rotation(math.radians(d), 4, "X")
    T = autour(P["Cou"], X(-tete))
    A = autour(P["Joint"], X(j1))
    Q = A @ autour(P["Queue"], X(j2))
    pl = {"Leurre_Tete": T, "Leurre_Oeil_G": T, "Leurre_Oeil_D": T, "Leurre_Machoire": T @ autour(P["Machoire"], X(g)), "Leurre_Arriere": A, "Leurre_Queue": Q}
    for n, (o, w) in O.items():
        o.matrix_world = pl.get(n, Matrix()) @ w


R.lieu(SC, "clair")
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
SC.collection.objects.link(co)
SC.camera = co
cam.sensor_fit = "VERTICAL"
SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"
SC.eevee.taa_render_samples = 32
SC.render.resolution_x, SC.render.resolution_y = LARG, LARG * 10 // 16
V = {"flanc": ((-16, 4.5, 1.2), 30), "trois_quarts": ((-9, -8, 4.5), 38), "face": ((-2.2, -11, 1.5), 32), "dos": ((-7, 15, 7), 34), "dessous": ((-8, -6, -7), 38), "plie": ((-14, 2.2, -1.0), 40),
     "tete": ((-7, -2.5, 1.8), 36), "gueule": ((-4.5, -8.5, 1.0), 36), "bosse": ((-12, -1, 4), 34)}
for v in VUES:
    monter(*( (64, 20, 20, 24) if v in ("plie", "gueule") else (GUEULE,)))
    p, f = V[v]
    co.location = p
    vise = Vector((0, 1.6, 0)) if v in ("tete", "gueule") else Vector((0, 4.4, -.2))
    co.rotation_euler = (vise - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    cam.angle = math.radians(f)
    R.finir(SC, os.path.join(SORTIE, "maquette_%s.png" % v))
print("FINI")
