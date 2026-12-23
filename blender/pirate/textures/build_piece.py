# -*- coding: utf-8 -*-
"""PI_Piece.png : planche 4 x 4 (1024 px) d'un doublon qui fait un tour complet, 16 images régulières de 22,5 degrés, bouclable, dans l'ordre
de lecture de Roblox (de gauche à droite, puis de haut en bas ; image 1 = le crâne de face, image 9 = la rose des vents). Gris neutre.
C'est NOTRE Doublon (effets/Pirate_Effets_neutres.fbx) photographié dans Blender.
blender -b --factory-startup -P build_piece.py -- [dossier temporaire]"""
import bpy
import math
import os
import sys
import numpy as np
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.dont_write_bytecode = True
import build_textures as bt

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TMP = args[0] if args else bpy.app.tempdir
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(ICI, "..", "effets", "Pirate_Effets_neutres.fbx"))
bpy.context.view_layer.update()
D = bpy.data.objects["Doublon"]
D.data.transform(D.matrix_world)
D.parent = None
for o in list(SC.objects):
    if o != D:
        o.hide_render = True
m = bpy.data.materials.new("P")
m.use_nodes = True
b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
a = m.node_tree.nodes.new("ShaderNodeVertexColor")
a.layer_name = D.data.color_attributes[0].name
g = m.node_tree.nodes.new("ShaderNodeGamma")                      # le contraste du relief, remonté : la teinte du jeu assombrit
g.inputs[1].default_value = 1.15
x = m.node_tree.nodes.new("ShaderNodeVectorMath")
x.operation = "SCALE"
x.inputs[3].default_value = 2.5
L = m.node_tree.links
L.new(a.outputs["Color"], g.inputs[0])
L.new(g.outputs[0], x.inputs[0])
L.new(x.outputs[0], b.inputs["Base Color"])
b.inputs["Metallic"].default_value = .55
b.inputs["Roughness"].default_value = .34
D.data.materials.clear()
D.data.materials.append(m)
w = bpy.data.worlds.new("W")
w.use_nodes = True
f = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
f.inputs[0].default_value, f.inputs[1].default_value = (1, 1, 1, 1), .55
SC.world = w


def lampe(pos, taille, e):
    d = bpy.data.lights.new("L", "AREA")
    d.size, d.energy = taille, e
    o = bpy.data.objects.new("L", d)
    SC.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()


lampe((-1.6, -2.4, 2.4), 1.4, 95)
lampe((2.6, -1.6, .3), .8, 40)
lampe((0, -1.2, -3), 1.5, 14)
c = bpy.data.cameras.new("C")
c.type, c.ortho_scale = "ORTHO", 1.17
o = bpy.data.objects.new("C", c)
SC.collection.objects.link(o)
o.location, o.rotation_euler = (0, -5, 0), (math.radians(90), 0, 0)
SC.camera = o
SC.render.engine = "CYCLES"
SC.cycles.samples, SC.cycles.use_denoising = 48, True
SC.cycles.device = "CPU"
SC.render.film_transparent = True
SC.view_settings.view_transform = "Standard"
SC.render.resolution_x = SC.render.resolution_y = 256
SC.render.image_settings.file_format, SC.render.image_settings.color_mode = "PNG", "RGBA"
out = np.zeros((1024, 1024, 4))
INC = Matrix.Rotation(math.radians(13), 4, "X") @ Matrix.Rotation(math.radians(8), 4, "Y")       # axe un peu penché : la tranche garde du volume
for i in range(16):
    D.matrix_world = INC @ Matrix.Rotation(math.radians(22.5 * i), 4, "Z")
    p = SC.render.filepath = os.path.join(TMP, "piece_%02d.png" % i)
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p, check_existing=False)
    t = np.empty(256 * 256 * 4, np.float32)
    im.pixels.foreach_get(t)                                       # octets sRGB / 255, première ligne en bas
    t = t.reshape(256, 256, 4)[::-1]
    y = t[..., :3] @ np.array([.2126, .7152, .0722])
    y = np.clip((y - .02) * 1.05, 0, 1)
    r, k = divmod(i, 4)
    out[r * 256:r * 256 + 256, k * 256:k * 256 + 256] = np.dstack([y, y, y, t[..., 3]])
    bpy.data.images.remove(im)
    os.remove(p)
v = out[..., 3] > 0
out[..., :3][~v] = .5
bt.png("PI_Piece.png", out)
print("gris moyen %.2f, maxi %.2f" % (out[..., 0][v].mean(), out[..., 0][v].max()))
