# Lit l'animation du zip (arms@knife.fbx) et sort, pour chaque coup, les positions clés du jeu :
# { t, x, y, z, tangage, lacet, roulis } relatives au repos, en espace caméra Roblox (X droite, Y haut, Z arrière).
# Utilisation : blender --background --factory-startup --python blender/extraire_coups.py -- <arms@knife.fbx> <sortie.lua> [sousD] [sousG] [ralenti]
# sousD / sousG = nombre de positions lues par image de l'animation pour la main droite (couteau) et la main gauche
# (par défaut 1 et 1 : les vraies images du zip, qui sont reliées en ligne droite entre elles) ; ralenti = 2
import bpy, sys, math
from mathutils import Matrix, Vector
args = sys.argv[sys.argv.index("--") + 1:]
fbx, sortie = args[0], args[1]
SOUS = {"droite": int(args[2]) if len(args) > 2 else 1, "gauche": int(args[3]) if len(args) > 3 else 1}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
sc = bpy.context.scene
CAM = Vector((0, 0.05, 0.167))           # caméra « tête » choisie (même prise au repos que le jeu)
B = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))   # monde FBX -> caméra Roblox
kn = bpy.data.objects["knife"]; lg = bpy.data.objects["L_wrist_Goal"]
def regler(t):   # t en images (fractionnaire)
    f = math.floor(t)
    sc.frame_set(f, subframe=t - f)
def cam(o):
    m = o.matrix_world
    return B @ (m.translation - CAM), B @ m.to_3x3().normalized()
def euler_xyz(M):   # M = Rx(a) Ry(b) Rz(c), comme CFrame.Angles
    b = math.asin(max(-1, min(1, M[0][2])))
    a = math.atan2(-M[1][2], M[2][2])
    c = math.atan2(-M[0][1], M[0][0])
    return a, b, c
def deroule(v, prec):
    return v + 2 * math.pi * round((prec - v) / (2 * math.pi)) if prec is not None else v
regler(40)
p0, r0 = cam(kn); q0, s0 = cam(lg)
K = 2.35 / -p0.z
print("K", K)
# (nom, 1re image, dernière image, début du coup, fin du coup, fin de la pose tenue) en images depuis le début.
# Le coup (la lame qui fend l air, 4-5 images dans le zip) est joué 2 fois plus lentement pour qu on le voie
# mieux ; la pose tenue après est raccourcie d autant : la durée totale ne change pas.
SEGMENTS = [("coupA", 40, 61, 2, 6, 16), ("coupB", 61, 82, 1, 5, 13), ("coupC", 82, 103, 0, 5, 15), ("coupD", 103, 124, 1, 6, 16)]
RALENTI = float(args[4]) if len(args) > 4 else 2.0
def temps(r, n, s0, s1, h1):   # image r (depuis le début) -> moment 0..1 du geste, avec le coup ralenti
    allonge = (s1 - s0) * (RALENTI - 1)
    if r <= s0: x = r
    elif r <= s1: x = s0 + (r - s0) * RALENTI
    elif r <= h1: x = s1 + allonge + (r - s1) * ((h1 - s1) - allonge) / (h1 - s1)
    else: x = r
    return x / n
lignes = []
for nom, f0, f1, c0, c1, h1 in SEGMENTS:
    n = f1 - f0
    lignes.append("\t%s = { -- %s (zip knife-animated, images %d à %d, 30 i/s)" % (nom, nom, f0, f1))
    lignes.append("\t\tduree = %.2f," % (n / 30))
    for piste, obj, P0, R0 in (("droite", kn, p0, r0), ("gauche", lg, q0, s0)):
        sous = SOUS[piste]
        lignes.append("\t\t%s = { -- %d clés (%d par image)" % (piste, n * sous + 1, sous))
        prec = [None, None, None]
        for k in range(n * sous + 1):
            regler(f0 + k / sous)
            p, r = cam(obj)
            d = (p - P0) * K
            a, b, c = euler_xyz(r @ R0.transposed())
            a, b, c = deroule(a, prec[0]), deroule(b, prec[1]), deroule(c, prec[2])
            prec = [a, b, c]
            if k in (0, n * sous):
                d = Vector((0, 0, 0)); a = b = c = 0.0
            lignes.append("\t\t\t{%.4f,%.3f,%.3f,%.3f,%.3f,%.3f,%.3f}," % (temps(k / sous, n, c0, c1, h1), d.x, d.y, d.z, a, b, c))
        lignes.append("\t\t},")
    lignes.append("\t},")
open(sortie, "w", encoding="utf-8").write("\n".join(lignes) + "\n")
print("FINI", len(lignes))
