# -*- coding: utf-8 -*-
"""
Le modèle LastTrain_Effets.fbx tout seul, monté comme dans le jeu (locomotive, un wagon, le dernier wagon, rails, traverses, un rond) : pour juger la silhouette.
    blender.exe -b --factory-startup -P maquette.py -- <dossier de sortie> [largeur]
"""
import bpy
import math
import os
import sys
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
a = sys.argv[sys.argv.index("--") + 1:]
SORTIE, LARG = a[0], int(a[1]) if len(a) > 1 else 960
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(ICI, "..", "LastTrain_Effets.fbx"))
bpy.context.view_layer.update()
M = {}
for o in list(SC.objects):
    me = o.data.copy()
    me.transform(o.matrix_world)
    M[o.name] = me
    bpy.data.objects.remove(o, do_unlink=True)


def lin(c):
    return [(x / 255 / 12.92 if x / 255 <= .04045 else ((x / 255 + .055) / 1.055) ** 2.4) for x in c]


def mat(c, alpha, neon):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    v = N.new("ShaderNodeVertexColor")
    v.layer_name = "Couleur"
    x = N.new("ShaderNodeVectorMath")
    x.operation = "MULTIPLY"
    L.new(v.outputs[0], x.inputs[0])
    x.inputs[1].default_value = lin(c)
    if neon:
        e = N.new("ShaderNodeEmission")
        L.new(x.outputs[0], e.inputs[0])
        s = e.outputs[0]
    else:
        L.new(x.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = .6
        s = b.outputs[0]
    if alpha < 1:
        t, mx = N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader")
        g = N.new("ShaderNodeNewGeometry")           # faces arrière invisibles, comme dans Roblox
        k = N.new("ShaderNodeMath")
        k.operation = "MULTIPLY_ADD"
        L.new(g.outputs["Backfacing"], k.inputs[0])
        k.inputs[1].default_value, k.inputs[2].default_value = -alpha, alpha
        L.new(k.outputs[0], mx.inputs[0])
        L.new(t.outputs[0], mx.inputs[1])
        L.new(s, mx.inputs[2])
        L.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = "BLENDED"
        m.use_transparency_overlap = True
    else:
        L.new(s, out.inputs[0])
    return m


BLEU, ORANGE, AMBRE, ROUGE, VAPEUR = (70, 84, 110), (235, 140, 50), (235, 176, 90), (235, 70, 28), (206, 212, 222)
REGLES = [("Corps", BLEU, .40, False), ("Traits", ORANGE, 1, True), ("Roue", (235, 104, 34), 1, True), ("Bielle", AMBRE, 1, True), ("Phare", AMBRE, 1, True), ("Vitre", AMBRE, .35, True),
          ("Lanternes", ROUGE, 1, True), ("Rails", ORANGE, 1, True), ("Traverse", AMBRE, .40, True), ("Rond", VAPEUR, .45, False)]
MATS = {r[0]: mat(*r[1:]) for r in REGLES}


def pose(nom, T):
    me = M[nom].copy()
    me.materials.clear()
    me.materials.append(next(MATS[r[0]] for r in REGLES if r[0] in nom))
    o = bpy.data.objects.new(nom, me)
    o.matrix_world = T
    SC.collection.objects.link(o)


Id = Matrix()
for n in M:
    if n.startswith("Loco_") and "Roue" not in n and "Bielle" not in n:
        pose(n, Id)
A = math.radians(40)
for y in (5.35, 7.75):
    pose("Loco_Roue", Matrix.Translation((0, y, .98)) @ Matrix.Rotation(A, 4, "X"))
pose("Loco_Bielle", Matrix.Translation((0, 6.55 + .52 * math.cos(A), .98 + .52 * math.sin(A))))


def demi(n, y, retour):
    for q in M:
        if q.startswith(n):
            pose(q, Matrix.Translation((0, y + (7 if retour else 0), 0)) @ (Matrix.Rotation(math.pi, 4, "Z") if retour else Id))


demi("Wagon", 9, False)
demi("Wagon", 9, True)
demi("Wagon", 16, False)
demi("Queue", 16, True)
pose("Rails", Matrix.Translation((0, 11, -.15)) @ Matrix.Diagonal((1, 28, 1, 1)))
for i in range(10):
    pose("Traverse", Matrix.Translation((0, -1.5 + 2.8 * i, -.15)))
pose("Rond", Matrix.Translation((0, 24.5, 3.2)) @ Matrix.Diagonal((2.6, 2.2, 3.1, 1)))

w = bpy.data.worlds.new("W")
w.use_nodes = True
fond = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
SC.world = w
s = bpy.data.lights.new("s", "SUN")
s.energy = 3
so = bpy.data.objects.new("s", s)
so.rotation_euler = (math.radians(42), math.radians(-14), math.radians(-28))
SC.collection.objects.link(so)
sol = bpy.data.meshes.new("sol")
sol.from_pydata([(-60, -60, -.27), (60, -60, -.27), (60, 60, -.27), (-60, 60, -.27)], [], [(0, 1, 2, 3)])
ms = bpy.data.materials.new("sol")
ms.use_nodes = True
bs = next(n for n in ms.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
sol.materials.append(ms)
SC.collection.objects.link(bpy.data.objects.new("sol", sol))
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
SC.collection.objects.link(co)
SC.camera = co
SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"
SC.eevee.taa_render_samples = 16
SC.render.image_settings.file_format = "PNG"
for nom, oeil, vise, fov, jour in (("profil", (-26, 11, 4), (0, 11, 2.6), 52, 1), ("avant", (-7, -7, 4.2), (0, 3.2, 2.7), 52, 1), ("arriere", (-7, 31, 4.4), (0, 21, 2.8), 52, 1), ("nuit", (-13, 4, 3.4), (0, 7, 2.8), 62, 0)):
    fond.inputs[0].default_value = (.36, .52, .74, 1) if jour else (.012, .015, .03, 1)
    s.energy = 3 if jour else .05
    bs.inputs["Base Color"].default_value = (.62, .60, .56, 1) if jour else (.10, .11, .14, 1)
    cam.sensor_fit = "HORIZONTAL"
    cam.angle = math.radians(fov)
    co.matrix_world = Matrix.Translation(oeil) @ (Vector(vise) - Vector(oeil)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    SC.render.resolution_x, SC.render.resolution_y = LARG, LARG * (5 if nom == "profil" else 9) // 16
    SC.render.filepath = os.path.join(SORTIE, "maquette_" + nom + ".png")
    bpy.ops.render.render(write_still=True)
print("FINI")
