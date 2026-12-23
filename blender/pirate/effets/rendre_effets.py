# -*- coding: utf-8 -*-
"""Rendus de contrôle CURSED TREASURE : toujours depuis le FBX livré (ce que Roblox recevra).
blender -b --factory-startup -P rendre_effets.py -- [noms séparés par des virgules | tout] [échantillons] [sous-dossier ou chemin absolu] [échelle en %] [neutre]"""
import bpy
import json
import math
import os
import random
import sys
from mathutils import Vector, Matrix

D = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.normpath(os.path.join(D, "..", "textures"))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUOI = args[0].split(",") if args else ["tout"]
ECH = int(args[1]) if len(args) > 1 else 64
REN = os.path.normpath(os.path.join(D, "rendus", args[2] if len(args) > 2 else ""))
PCT = int(args[3]) if len(args) > 3 else 100
NEUTRE = len(args) > 4 and args[4] == "neutre"
os.makedirs(REN, exist_ok=True)
ID, Tr = Matrix.Identity(4), Matrix.Translation
R = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax)
E = lambda k: Matrix.Scale(k, 4)
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(D, "Pirate_Effets_neutres.fbx" if NEUTRE else "Pirate_Effets.fbx"))
bpy.context.view_layer.update()
OBJ = {}
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    o.data.transform(o.matrix_world)
    o.parent = None
    o.matrix_world = ID
    o.hide_render = True
    OBJ[o.name] = o
MARQ = {n: sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices) for n, o in OBJ.items() if n.startswith("Marqueur_")}
ATTR = next(o for n, o in OBJ.items() if not n.startswith("Marqueur")).data.color_attributes[0].name


def srgb(c):
    return tuple((v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in c) + (1.0,)


def noeud(m, typ):
    return next(n for n in m.node_tree.nodes if n.type == typ)


def materiau(nom, c=None, rugo=.45, alpha=1.0, lueur=0.0, metal=0.0, teinte=None):
    """Couleur de sommet (c = None) ou unie ; alpha < 1 = pièce translucide du jeu ; lueur = part de lumière propre."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b, L = noeud(m, "BSDF_PRINCIPLED"), m.node_tree.links
    b.inputs["Roughness"].default_value = rugo
    b.inputs["Metallic"].default_value = metal
    if c is None:
        a = m.node_tree.nodes.new("ShaderNodeVertexColor")
        a.layer_name = ATTR
        s = a.outputs["Color"]
        if teinte:
            x = m.node_tree.nodes.new("ShaderNodeVectorMath")
            x.operation = "MULTIPLY"
            x.inputs[1].default_value = srgb(teinte)[:3]
            L.new(s, x.inputs[0])
            s = x.outputs[0]
        L.new(s, b.inputs["Base Color"])
        L.new(s, b.inputs["Emission Color"])
    else:
        b.inputs["Base Color"].default_value = srgb(c)
        b.inputs["Emission Color"].default_value = srgb(c)
    b.inputs["Emission Strength"].default_value = lueur
    b.inputs["Alpha"].default_value = alpha
    return m


def neon(nom, c, force=1.0, sommet=False, alpha=1.0):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    T = m.node_tree
    T.nodes.clear()
    e, s = T.nodes.new("ShaderNodeEmission"), T.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value, e.inputs[1].default_value = srgb(c), force
    if sommet:
        a, x = T.nodes.new("ShaderNodeVertexColor"), T.nodes.new("ShaderNodeVectorMath")
        a.layer_name, x.operation = ATTR, "MULTIPLY"
        x.inputs[1].default_value = srgb(c)[:3]
        T.links.new(a.outputs["Color"], x.inputs[0])
        T.links.new(x.outputs[0], e.inputs[0])
    sortie = e.outputs[0]
    if alpha < 1:
        t, mx = T.nodes.new("ShaderNodeBsdfTransparent"), T.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        T.links.new(t.outputs[0], mx.inputs[1])
        T.links.new(sortie, mx.inputs[2])
        sortie = mx.outputs[0]
    T.links.new(sortie, s.inputs[0])
    return m


OR_, TURQ = (255, 176, 52), (38, 214, 190)
M_OBJ = materiau("R_Objet", rugo=.42)
M_NOIR = neon("R_Ombre", (10, 8, 8), 1.0)
M_LCOF = neon("R_LueurCoffre", (255, 190, 74), 1.5)
M_LSER = neon("R_LueurSerrure", (60, 232, 206), 1.5)
M_YEUX = neon("R_Yeux", (96, 246, 222), 2.0)
M_FIS = neon("R_Fissures", (60, 236, 208), 1.9, True)
M_MAN = materiau("R_Mannequin", (74, 104, 150), .6)
TEMP = []


def mat_de(n):
    return M_LCOF if n == "Lueur_Coffre" else M_LSER if n == "Lueur_Serrure" else M_YEUX if n == "Lueur_Orbites" else M_FIS if n == "Fissures_Corps" else M_OBJ


def sans_dos(o, dehors):
    """Rubans à deux faces confondues : Roblox n'en montre qu'une (faces arrière éliminées), le rendu ne garde donc que celle du dehors."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    pl = [f for f in bm.faces if f.normal.dot(dehors(f.calc_center_median())) < -.5 * dehors(f.calc_center_median()).length]
    bmesh.ops.delete(bm, geom=pl, context="FACES_ONLY")
    bm.to_mesh(o.data)
    bm.free()


sans_dos(OBJ["Rose_Vents"], lambda c: Vector((0, 0, 1)))
sans_dos(OBJ["Fissures_Corps"], lambda c: Vector((c.x, c.y, 0)))
for n, o in OBJ.items():
    o.data.materials.clear()
    o.data.materials.append(mat_de(n))


def nettoyer():
    for o in TEMP:
        bpy.data.objects.remove(o, do_unlink=True)
    TEMP.clear()


CLAIR = dict(ciel=(.60, .68, .82), force=.8, soleil=3.0, sol=(188, 186, 184))
SOMBRE = dict(ciel=(.10, .11, .19), force=.9, soleil=1.5, sol=(70, 68, 82), chaud=(.80, .86, 1.0))
STUDIO = dict(ciel=(.34, .36, .42), force=.75, soleil=3.2, sol=(92, 92, 100), chaud=(1, .95, .88))


def scene(ciel=(.60, .68, .82), force=.8, soleil=3.0, angle=(50, -10, 32), sol=(188, 186, 184), taille=300, z=0.0, chaud=(1, .95, .88)):
    nettoyer()
    w = bpy.data.worlds.new("R_Monde")
    w.use_nodes = True
    f = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    f.inputs[0].default_value, f.inputs[1].default_value = (*ciel, 1), force
    SC.world = w
    d = bpy.data.lights.new("R_Soleil", "SUN")
    d.energy, d.angle, d.color = soleil, math.radians(3), chaud
    s = bpy.data.objects.new("R_Soleil", d)
    SC.collection.objects.link(s)
    s.rotation_euler = [math.radians(a) for a in angle]
    TEMP.append(s)
    if sol:
        maille_("R_Sol", [(-taille, -taille, z), (taille, -taille, z), (taille, taille, z), (-taille, taille, z)], [(0, 1, 2, 3)], materiau("R_Sol", sol, .8))


def maille_(nom, v, f, mat, M=ID):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(x) for x in v], [], f)
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    SC.collection.objects.link(o)
    o.matrix_world = M
    TEMP.append(o)
    return o


def pose(nom, M=ID, mat=None):
    o = bpy.data.objects.new(nom + "_c", OBJ[nom].data)
    SC.collection.objects.link(o)
    o.matrix_world = M
    if mat:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = mat
    TEMP.append(o)
    return o


def autour(p, r):
    return Tr(Vector(p)) @ r @ Tr(-Vector(p))


def camera(pos, vise, fov=30, ortho=None):
    c = bpy.data.cameras.new("R_Cam")
    c.sensor_fit = "VERTICAL"
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho
    else:
        c.angle_y = math.radians(fov)
    c.clip_start, c.clip_end = .01, 2000
    o = bpy.data.objects.new("R_Cam", c)
    SC.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    TEMP.append(o)
    SC.camera = o


def rendre(nom, res=(1200, 900), ech=None):
    SC.render.engine = "CYCLES"
    SC.cycles.samples = ech or ECH
    SC.cycles.use_denoising = True
    SC.cycles.max_bounces = 4
    SC.cycles.transparent_max_bounces = 24
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = "OPTIX"
        cp.get_devices()
        for d in cp.devices:
            d.use = d.type != "CPU"
        SC.cycles.device = "GPU"
    except Exception as e:
        print("GPU indisponible", e)
    SC.view_settings.view_transform = "Standard"
    SC.render.resolution_x, SC.render.resolution_y, SC.render.resolution_percentage = *res, PCT
    SC.render.image_settings.file_format = "PNG"
    SC.render.filepath = os.path.join(REN, nom + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDU", nom)


def r_doublon():
    """Les deux faces, de trois quarts et de face, puis la pièce simple, puis à 20 pixels."""
    scene(**STUDIO, z=-.62)
    pose("Doublon", Tr((-.72, 0, 0)) @ R(-16, "Z"))
    pose("Doublon", Tr((.52, 0, 0)) @ R(180 + 16, "Z"))
    pose("Doublon", Tr((1.55, -.1, 0)) @ R(-58, "Z"))
    for i, a in enumerate((0, 180, 60)):
        pose("Doublon_Simple", Tr((2.35, 0, .42 - .42 * i)) @ R(a, "Z") @ E(.34))
    camera((.55, -5.2, .75), (.68, 0, -.04), 19)
    rendre("doublon", (1500, 640))


def r_rose():
    scene(**STUDIO)
    pose("Rose_Vents", Tr((0, 0, .01)))
    pose("Rose_Fleche", Tr((0, 0, .01)) @ R(-28, "Z"))
    pose("Fissures_Corps", Tr((1.35, .15, .52)))
    maille_("cyl", [(1.35 + .492 * math.cos(2 * PI_ * i / 48), .15 + .492 * math.sin(2 * PI_ * i / 48), z) for z in (.02, 1.02) for i in range(48)], [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)] + [tuple(range(48, 96))], materiau("R_or", (150, 106, 44), .4, metal=.6))
    camera((.62, -2.7, 1.75), (.62, .02, .22), 30)
    rendre("rose", (1500, 900))


PI_ = math.pi
exec(compile(open(os.path.join(D, "scenes.py"), encoding="utf-8").read(), "scenes.py", "exec")) if os.path.exists(os.path.join(D, "scenes.py")) else None
TOUS = [n[2:] for n in list(globals()) if n.startswith("r_")]
for n in (TOUS if QUOI == ["tout"] else QUOI):
    globals()["r_" + n]()
