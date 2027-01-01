# -*- coding: utf-8 -*-
"""Les objets seuls, de près : lancer_blender.sh objets.py -- <sortie.png>   (chrysalide fermée, chrysalide fendue, ailes de face et de dos)"""
import bpy, math, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import rendu as R
from mathutils import Matrix, Vector
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(ICI, "..", "SheriffWingbeat_Effets.fbx"))
bpy.context.view_layer.update()
M = {}
for o in list(SC.objects):
    if not o.name.startswith("Marqueur"):
        me = o.data.copy()
        me.transform(o.matrix_world)
        M[o.name] = me
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
C = lambda *c: [x / 255 for x in c]
JADE, OR, ORANGE, BLANC, LUEUR = C(42, 166, 124), C(216, 166, 72), C(235, 118, 20), C(255, 255, 255), C(150, 62, 8)


def poser(nom, mat, c, neon=False, tr=0.0):
    me = M[nom].copy()
    me.materials.clear()
    me.materials.append(R.materiau(c, 1 - tr, neon, True))
    o = bpy.data.objects.new(nom, me)
    o.matrix_world = mat
    SC.collection.objects.link(o)


def teinte(nom):
    return JADE if nom.startswith("Coque") else OR if nom[:2] == "Or" or nom in ("Attache", "Antennes") else ORANGE if nom.startswith("Vitrail") else BLANC


sol, mur = R.lieu(SC, "clair")
b = bpy.data.meshes.new("s")
b.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)])
b.materials.append(sol)
SC.collection.objects.link(bpy.data.objects.new("s", b))
for x, lum, ouv in ((-8.6, False, 0), (-4.6, True, 0), (.4, True, 1)):
    for k in range(3):
        a = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(k * 2 * math.pi / 3, 4, "Z")
        ba = a @ Matrix.Translation((0, -.9 * ouv, 0)) @ Matrix.Rotation(.35 * ouv, 4, "X")
        ha = a @ Matrix.Translation((0, -1.0 * ouv, 1.2 * ouv)) @ Matrix.Rotation(.5 * ouv, 4, "X")
        for n in ("Coque_Bas", "Or_Bas"):
            poser(n, ba, teinte(n))
        poser("Vitrail_Bas", ba, LUEUR if lum else C(20, 92, 70), lum)
        for n in ("Coque_Haut", "Or_Haut"):
            poser(n, ha, teinte(n))
for x, lacet, tr in ((7.5, 0, 0), (15.5, math.pi, 0), (21.5, 1.0, .3)):
    for n in M:
        if "_Av_" in n or "_Ar_" in n:
            s = -1 if n.endswith("_D") else 1
            poser(n, Matrix.Translation((x, 0, 3.6)) @ Matrix.Rotation(lacet, 4, "Z") @ Matrix.Translation((s * .24, 0, 0)) @ Matrix.Rotation(s * .1, 4, "Z"), teinte(n), False, tr if "Vitrail" in n else 0)
    poser("Attache", Matrix.Translation((x, .0, 3.6)) @ Matrix.Rotation(lacet, 4, "Z"), OR)
    poser("Antennes", Matrix.Translation((x, .0, 6.4)) @ Matrix.Rotation(lacet, 4, "Z"), OR)
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
SC.collection.objects.link(co)
SC.camera = co
cam.lens = 50
co.location = (6.5, -42, 7)
co.rotation_euler = (Vector((6.5, 0, 3.4)) - co.location).to_track_quat("-Z", "Y").to_euler()
SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"
SC.eevee.taa_render_samples = 32
SC.render.resolution_x, SC.render.resolution_y = 2400, 720
cam.sensor_width = 42
R.finir(SC, sys.argv[sys.argv.index("--") + 1])
