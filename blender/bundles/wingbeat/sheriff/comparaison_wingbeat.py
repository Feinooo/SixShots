# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff WINGBEAT : rendus/comparaison.png. Le Wingbeat et ses voisins (Mosquito, Seraph, Kitsune Lantern, Obsidian, Dawnlotus), MÊME caméra, MÊME lumière,
même grandeur dans la main. Ligne 1 : vue du jeu. Ligne 2 : profil. Ligne 3 : silhouette noire. Ne lit que les .fbx et les cartes livrés.
Repris de blender/pirate/sheriff/comparaison_pirate.py. Lancer par lancer_blender.sh.
"""
import os, sys, math, json
sys.dont_write_bytecode = True
import bpy
import numpy as np
from mathutils import Vector, Matrix
R = "C:/Users/User/Documents/SixShots/blender/"
D = R + "bundles/wingbeat/sheriff/"
TMP = bpy.app.tempdir
L, H = 480, 400
T4 = lambda d, p, n=("Couleur", "Metal", "Rugosite", "Normale"): [R + d + "/" + p + "_" + x + ".png" for x in n]
SKINS = [
    ("Wingbeat", "bundles/wingbeat/sheriff/Sheriff_Wingbeat.fbx", T4("bundles/wingbeat/sheriff", "Wingbeat"), [("Barillet_Point", (235, 184, 78))]),
    ("Mosquito", "moustique/sheriff/Sheriff_Mosquito.fbx", T4("moustique/sheriff", "Mosquito"), [("Lueur_", (255, 34, 58)), ("Barillet_Serum", (255, 34, 58)), ("Facette_", (150, 16, 34)), ("Membrane_", (128, 96, 140)), ("Nervure_", (150, 74, 84))]),
    ("Seraph", "skins_epic_v2/Seraph/Sheriff_Seraph.fbx", T4("skins_epic_v2/Seraph", "Seraph"), [("*Lueur", (255, 226, 150))]),
    ("Kitsune", "skins_epic_v2/Kitsune/Sheriff_Kitsune.fbx", T4("skins_epic_v2/Kitsune", "Kitsune"), [("*Lueur", (255, 150, 50))]),
    ("Obsidian", "skins_epic_v2/Obsidian/Sheriff_Obsidian.fbx", T4("skins_epic_v2/Obsidian", "Obsidian"), [("*Lueur", (255, 110, 30))]),
    ("Dawnlotus", "dawnlotus/sheriff/Sheriff_Dawnlotus.fbx", T4("dawnlotus/sheriff", "Dawnlotus"), [("Lueur_", (255, 190, 220))]),
]
lin = lambda c: tuple(((v / 255) / 12.92 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c)


def mat(nom, construire):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o = n.new("ShaderNodeOutputMaterial")
    l.new(construire(n, l), o.inputs[0])
    return m


def atlas(f):
    def c(n, l):
        b = n.new("ShaderNodeBsdfPrincipled")
        for k, (x, e) in enumerate(zip(f, ("Base Color", "Metallic", "Roughness", None))):
            t = n.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(x, check_existing=False)
            t.image.colorspace_settings.name = "Non-Color" if k else "sRGB"
            if e:
                l.new(t.outputs[0], b.inputs[e])
            else:
                nm = n.new("ShaderNodeNormalMap")
                l.new(t.outputs[0], nm.inputs["Color"])
                l.new(nm.outputs[0], b.inputs["Normal"])
        return b.outputs[0]
    return mat("Atlas", c)


def emission(coul, f=1.0):
    def c(n, l):
        e = n.new("ShaderNodeEmission")
        e.inputs[0].default_value, e.inputs[1].default_value = (*lin(coul), 1), f
        return e.outputs[0]
    return mat("Uni", c)


def scene():
    s = bpy.context.scene
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            s.render.engine = e
            break
        except TypeError:
            continue
    s.eevee.taa_render_samples = 48
    s.render.film_transparent = True
    s.render.image_settings.file_format, s.render.image_settings.color_mode = "PNG", "RGBA"
    s.view_settings.view_transform, s.view_settings.look = "Standard", "None"
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = L, H, 100
    w = bpy.data.worlds.new("Ciel")
    s.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    o, bg, tc, sp, r, mr = (n.new("ShaderNode" + x) for x in ("OutputWorld", "Background", "TexCoord", "SeparateXYZ", "ValToRGB", "MapRange"))
    l.new(bg.outputs[0], o.inputs[0]); l.new(tc.outputs["Generated"], sp.inputs[0]); l.new(sp.outputs[2], mr.inputs[0])
    mr.inputs[1].default_value = -1
    l.new(mr.outputs[0], r.inputs[0]); l.new(r.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = 0.95
    el = r.color_ramp.elements
    el[0].position, el[0].color = 0.30, (0.13, 0.125, 0.12, 1)
    el[1].position, el[1].color = 1.0, (0.36, 0.50, 0.78, 1)
    for p, c in ((0.485, (0.24, 0.235, 0.23, 1)), (0.51, (0.86, 0.90, 0.96, 1)), (0.68, (0.55, 0.68, 0.90, 1))):
        el.new(p).color = c
    for f, rot, ang, coul in ((2.6, (42, 0, 60), 0.10, (1, 0.96, 0.90)), (0.55, (70, 0, -70), 0.5, (0.85, 0.92, 1))):
        d = bpy.data.lights.new("S", "SUN")
        d.energy, d.angle, d.color = f, ang, coul
        q = bpy.data.objects.new("S", d)
        s.collection.objects.link(q)
        q.rotation_euler = [math.radians(a) for a in rot]
    return s


for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
s = scene()
centre = lambda o: sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
noir = emission((0, 0, 0))
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
s.collection.objects.link(cam)
s.camera = cam
cam.data.clip_start, cam.data.clip_end, cam.data.sensor_fit = 0.0005, 1000, "HORIZONTAL"
CADRE = None
for nom, fbx, cartes, unis in SKINS:
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=R + fbx)
    objs = [o for o in bpy.data.objects if o not in avant]
    rep = {o.name.split("_")[1].split(".")[0]: centre(o) for o in objs if o.name.startswith("Marqueur_")}
    rep2 = {o.name[9:].split(".")[0]: centre(o) for o in objs if o.name.startswith("Marqueur_")}
    vis = [o for o in objs if o.type == "MESH" and not o.name.startswith("Marqueur")]
    for o in objs:
        o.hide_render = o not in vis
    if nom == "Wingbeat":                                         # ailes au repos (26 degrés) ; le FBX les porte plaquées
        for o in vis:
            if o.name.startswith("Voilure_"):
                g = o.name[8] == "G"
                p = rep2["AxeVoilure_" + o.name[8]]
                u = (rep["Bout"] - rep["Prise"]); h = (rep["Haut"] - rep["Prise"]).normalized(); u = (u - h * u.dot(h)).normalized()     # vers l'avant
                o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(26 if g else -26), 4, u) @ Matrix.Translation(-p) @ o.matrix_world
        bpy.context.view_layer.update()
    A = atlas(cartes)
    for o in vis:
        b = o.name.split(".")[0]
        c = next((c for m, c in unis if (b.endswith(m[1:]) if m[0] == "*" else b.startswith(m))), None)
        o.data.materials.clear()
        o.data.materials.append(emission(c) if c else A)
        for p in o.data.polygons:
            p.material_index = 0
    prise, bout, haut = rep["Prise"], rep["Bout"], (rep["Haut"] - rep["Prise"]).normalized()
    av = bout - prise
    av = av - haut * av.dot(haut)
    k = 2.3 / av.length
    av.normalize()
    dr = av.cross(haut)
    B = Matrix(((dr.x / k, haut.x / k, -av.x / k, prise.x), (dr.y / k, haut.y / k, -av.y / k, prise.y), (dr.z / k, haut.z / k, -av.z / k, prise.z), (0, 0, 0, 1)))
    hanche = Matrix.Translation((1.05, -1.25, -2.6)) @ Matrix.Rotation(0.12, 4, "X") @ Matrix.Rotation(0.24, 4, "Y") @ Matrix.Rotation(0.16, 4, "Z")
    loc, rot, _ = (B @ hanche.inverted()).decompose()
    M_jeu = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
    if CADRE is None:                                             # cadre réglé sur le Pirate, gardé pour tous
        inv = M_jeu.inverted()
        P = [inv @ (o.matrix_world @ v.co) for o in vis for v in o.data.vertices]
        xs, ys = [p.x / -p.z for p in P], [p.y / -p.z for p in P]
        larg = max(max(xs) - min(xs), (max(ys) - min(ys)) * L / H) * 1.22
        CADRE = (larg, (min(xs) + max(xs)) / 2 / larg, (min(ys) + max(ys)) / 2 / larg)
    cam.data.type = "PERSP"
    cam.matrix_world = M_jeu
    cam.data.angle_x, cam.data.shift_x, cam.data.shift_y = 2 * math.atan(CADRE[0] / 2), CADRE[1], CADRE[2]
    s.render.filepath = os.path.join(TMP, "cmp_%s_jeu.png" % nom)
    bpy.ops.render.render(write_still=True)
    mats = [o.data.materials[0] for o in vis]
    for o in vis:
        o.data.materials[0] = noir
    s.render.filepath = os.path.join(TMP, "cmp_%s_noir.png" % nom)
    bpy.ops.render.render(write_still=True)
    for o, m in zip(vis, mats):
        o.data.materials[0] = m
    d = (-dr + haut * 0.10).normalized()
    c = prise + av * (0.95 / k) + haut * (0.0 / k)
    cam.data.type, cam.data.ortho_scale = "ORTHO", 3.9 / k
    cam.data.shift_x = cam.data.shift_y = 0
    z = d
    x = haut.cross(z).normalized()
    y = z.cross(x)
    cam.matrix_world = Matrix(((x.x, y.x, z.x, 0), (x.y, y.y, z.y, 0), (x.z, y.z, z.z, 0), (0, 0, 0, 1)))
    cam.location = c + d * (5 / k)
    s.render.filepath = os.path.join(TMP, "cmp_%s_profil.png" % nom)
    bpy.ops.render.render(write_still=True)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    print("COMPARE", nom)

# montage
a = np.zeros((3 * (H + 4), len(SKINS) * (L + 4), 3), np.float32) + 0.12
for i, (nom, *_r) in enumerate(SKINS):
    for j, v in enumerate(("jeu", "profil", "noir")):
        im = bpy.data.images.load(os.path.join(TMP, "cmp_%s_%s.png" % (nom, v)))
        im.colorspace_settings.name = "Non-Color"
        p = np.empty(L * H * 4, np.float32)
        im.pixels.foreach_get(p)
        p = p.reshape(H, L, 4)[::-1]
        fond = (0.80, 0.80, 0.80) if v == "noir" else (0.47, 0.48, 0.50) if v == "jeu" else (0.30, 0.31, 0.33)
        a[j * (H + 4):j * (H + 4) + H, i * (L + 4):i * (L + 4) + L] = np.clip(p[..., :3] * p[..., 3:] + np.array(fond, np.float32) * (1 - p[..., 3:]), 0, 1)
h, w = a.shape[:2]
im = bpy.data.images.new("comparaison", w, h, alpha=False)
im.colorspace_settings.name = "Non-Color"
im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1), np.float32)], 2).ravel())
im.filepath_raw, im.file_format = D + "rendus/comparaison.png", "PNG"
im.save()
print("comparaison :", " | ".join(x[0] for x in SKINS))
