# -*- coding: utf-8 -*-
"""
Le modèle LastTrain_Effets.fbx tout seul, monté comme dans le jeu : pour juger la forme et les matières.
    blender.exe -b --factory-startup -P maquette.py -- <dossier de sortie> [largeur] [decor] [vues] [op loco] [op wagon] [op vitre] [op arêtes wagon]
decor : clair, bleu ou nuit ; vues : trois_quarts,flanc,face,joueur,wagons,queue,haut. Deux adversaires attendent 5 et 10 studs derrière le train.
"""
import bpy
import bmesh
import math
import os
import sys
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import rendu as R
a = sys.argv[sys.argv.index("--") + 1:]
SORTIE, LARG = a[0], int(a[1]) if len(a) > 1 else 960
DECOR = a[2] if len(a) > 2 else "clair"
VUES = a[3].split(",") if len(a) > 3 else ["trois_quarts", "flanc", "face", "wagons", "queue"]
OL, OW, OV, OA = (float(a[i]) if len(a) > i else d for i, d in ((4, .9), (5, .22), (6, .22), (7, .45)))
FBX = os.environ.get("LT_FBX") or os.path.join(ICI, "..", "LastTrain_Effets.fbx")
SC = bpy.context.scene
for o in list(SC.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=FBX)
bpy.context.view_layer.update()
M = {}
for o in list(SC.objects):
    me = o.data.copy()
    me.transform(o.matrix_world)
    M[o.name] = me
    bpy.data.objects.remove(o, do_unlink=True)
C = lambda *c: [x / 255 for x in c]
NUIT, ORANGE, BRAISE, AMBRE = C(70, 84, 110), C(200, 90, 20), C(200, 54, 15), C(200, 118, 44)
PLEIN = "Loco_Chaudiere_Laiton" in M


def poser(nom, mat, y=0, retour=False, z=0.0, ech=(1, 1, 1)):
    me = M[nom].copy()
    me.materials.clear()
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    o.matrix_world = Matrix.Translation((0, y + (7 if retour else 0), z)) @ (Matrix.Rotation(math.pi, 4, "Z") if retour else Matrix()) @ Matrix.Diagonal((*ech, 1))
    o.visible_shadow = False
    SC.collection.objects.link(o)


m = lambda c, al=1.0, neon=False: R.materiau(c, al, neon, True)
fer, fer2, trait = m(NUIT, OL), m(NUIT, OW), m(ORANGE, 1, True)
for t in ("Proue", "Chaudiere", "Cabine"):
    poser("Loco_%s_Corps" % t, fer)
    poser("Loco_%s_Traits" % t, trait)
if PLEIN:
    poser("Loco_Chaudiere_Laiton", m(AMBRE, OL))
poser("Loco_Vitre", m(AMBRE, .85 if PLEIN else .35, True))
poser("Loco_Phare", m(AMBRE, 1, True))
for y in (5.35, 7.75):
    poser("Loco_Roue", m(BRAISE, 1, not PLEIN), y, z=.98)
poser("Loco_Bielle", m(AMBRE, 1, True), 6.55, z=.98 - .52)
for i, y in enumerate((9, 16)):
    for retour in (False, True):
        q = "Queue" if i == 1 and retour else "Wagon"
        poser(q + "_Corps", fer2, y, retour)
        poser(q + "_Traits", m(ORANGE, OA, True), y, retour)
        poser("Queue_Lanternes" if q == "Queue" else "Wagon_Vitres", m(BRAISE, 1, True) if q == "Queue" else m(AMBRE, OV, True), y, retour)
poser("Rails", trait, 8, z=-.26, ech=(1, 34, 1))
for i in range(17):
    poser("Traverse", m(AMBRE, .45, True), -8 + i * 2, z=-.26)
sol, mur = R.lieu(SC, DECOR)
for q, mt in (([(-60, -60, -.40), (60, -60, -.40), (60, 60, -.40), (-60, 60, -.40)], sol), ([(-14, -60, -.4), (-14, 60, -.4), (-14, 60, 18), (-14, -60, 18)], mur), ([(-60, 34, -.4), (60, 34, -.4), (60, 34, 14), (-60, 34, 14)], mur)):
    me = bpy.data.meshes.new("d")
    me.from_pydata(q, [], [(0, 1, 2, 3)])
    me.materials.append(mt)
    SC.collection.objects.link(bpy.data.objects.new("d", me))
for x, y in ((-6.7, 11.5), (-11.7, 15.5), (-6.7, 2.5)):              # les adversaires, 5 et 10 studs derrière la voie
    for (dy, z, l, h), c in (((0, 3.0, 2, 1.8), C(196, 70, 60)), ((0, 4.5, 1.2, 1.2), C(234, 184, 146)), ((-.5, 1.0, .95, 2), C(60, 64, 80)), ((.5, 1.0, .95, 2), C(60, 64, 80)), ((-1.5, 3.0, .9, 1.9), C(234, 184, 146)), ((1.5, 3.0, .9, 1.9), C(234, 184, 146))):
        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1)
        me = bpy.data.meshes.new("a")
        b.to_mesh(me)
        me.materials.append(R.materiau(c))
        o = bpy.data.objects.new("a", me)
        o.matrix_world = Matrix.Translation((x, y + dy, z - .4)) @ Matrix.Diagonal((1, l, h, 1))
        SC.collection.objects.link(o)
cam = bpy.data.cameras.new("c")
co = bpy.data.objects.new("c", cam)
SC.collection.objects.link(co)
SC.camera = co
cam.sensor_fit = "VERTICAL"
SC.render.engine = "BLENDER_EEVEE"
SC.view_settings.view_transform = "Standard"
SC.eevee.taa_render_samples = 24
SC.render.resolution_x, SC.render.resolution_y = LARG, LARG * 9 // 16
V = {"trois_quarts": ((8.5, -6.5, 4.6), (0, 3.2, 2.7), 60), "flanc": ((13, 4.5, 4.2), (0, 4.5, 2.7), 50), "face": ((2.2, -10, 3.6), (0, 0, 2.8), 50),
     "joueur": ((7, 7.5, 4.6), (0, 3.6, 3.0), 80), "wagons": ((8, 11.5, 4.6), (0, 13.0, 2.8), 70), "queue": ((8, 26, 4.6), (0, 19.5, 2.8), 60), "haut": ((8, -3, 11), (0, 4, 2.5), 55)}
for n in VUES:
    p, q, fov = V[n]
    cam.angle = math.radians(fov)
    co.matrix_world = Matrix.Translation(p) @ (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    R.finir(SC, os.path.join(SORTIE, "m_%s_%s.png" % (DECOR, n)))
print("FINI")
