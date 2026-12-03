# Lit l'animation du zip (arms@knife.fbx) et sort, pour chaque coup, les positions clés du jeu :
# Utilisation : blender --background --factory-startup --python blender/extraire_coups.py -- <arms@knife.fbx> <sortie.lua>
# { t, x, y, z, tangage, lacet, roulis } relatives au repos, en espace caméra Roblox (X droite, Y haut, Z arrière).
import bpy, sys, math
from mathutils import Matrix, Vector
args = sys.argv[sys.argv.index("--") + 1:]
fbx, sortie = args[0], args[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
sc = bpy.context.scene
CAM = Vector((0, 0.05, 0.167))           # caméra « tête » choisie (même prise au repos que le jeu)
B = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))   # monde FBX -> caméra Roblox
kn = bpy.data.objects["knife"]; lg = bpy.data.objects["L_wrist_Goal"]
def cam(o):
    m = o.matrix_world
    return B @ (m.translation - CAM), B @ m.to_3x3().normalized()
def euler_xyz(M):   # M = Rx(a) Ry(b) Rz(c)
    b = math.asin(max(-1, min(1, M[0][2])))
    a = math.atan2(-M[1][2], M[2][2])
    c = math.atan2(-M[0][1], M[0][0])
    return a, b, c
def deroule(v, prec):
    return v + 2 * math.pi * round((prec - v) / (2 * math.pi)) if prec is not None else v
sc.frame_set(40)
p0, r0 = cam(kn); q0, s0 = cam(lg)
K = 2.35 / -p0.z
print("K", K, "repos couteau", tuple(round(v * K, 3) for v in p0), "repos gauche", tuple(round(v * K, 3) for v in q0))
SEGMENTS = [("coupA", 40, 61), ("coupB", 61, 82), ("coupC", 82, 103), ("coupD", 103, 124)]
lignes = []
for nom, f0, f1 in SEGMENTS:
    n = f1 - f0
    lignes.append("\t%s = { -- %s (zip knife-animated, images %d à %d, 30 i/s)" % (nom, nom, f0, f1))
    lignes.append("\t\tduree = %.2f," % (n / 30))
    for piste, obj, P0, R0 in (("droite", kn, p0, r0), ("gauche", lg, q0, s0)):
        lignes.append("\t\t%s = {" % piste)
        prec = [None, None, None]
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            p, r = cam(obj)
            d = (p - P0) * K
            a, b, c = euler_xyz(r @ R0.transposed())
            a, b, c = deroule(a, prec[0]), deroule(b, prec[1]), deroule(c, prec[2])
            prec = [a, b, c]
            t = (f - f0) / n
            if f in (f0, f1):
                d = Vector((0, 0, 0)); a = b = c = 0.0
            lignes.append("\t\t\t{ %.3f, %.3f, %.3f, %.3f, %.3f, %.3f, %.3f }," % (t, d.x, d.y, d.z, a, b, c))
        lignes.append("\t\t},")
    lignes.append("\t},")
open(sortie, "w", encoding="utf-8").write("\n".join(lignes) + "\n")
print("FINI", len(lignes))
