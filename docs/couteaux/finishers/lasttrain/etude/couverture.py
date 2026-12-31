# -*- coding: utf-8 -*-
"""
Équité : combien de temps la locomotive (la seule partie pleine du train) cache-t-elle un point de l'écran ? Calcul sur le vrai FBX : on tire
un rayon de l'oeil du tueur vers des points placés 5 et 10 studs derrière la voie, 1 000 fois par seconde, pendant que le train passe.
    blender.exe -b --factory-startup -P couverture.py -- [v ALL ABOARD] [v/k END OF THE LINE]
Rend, pour chaque cas : la durée la plus longue sur tous les points, la durée pour les points à hauteur de tête et de torse, et la durée
pendant laquelle un adversaire entier (2 x 5 studs) est caché à plus de 70 %.
"""
import bpy
import math
import os
import sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ICI = os.path.dirname(os.path.abspath(__file__))
FBX = os.environ.get("LT_FBX") or os.path.join(ICI, "..", "LastTrain_Effets.fbx")
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
V_AA = float(a[0]) if a else 45
VK = float(a[1]) if len(a) > 1 else (9 + 21) / .45
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
bpy.ops.import_scene.fbx(filepath=FBX)
bpy.context.view_layer.update()
S, F = [], []
for o in bpy.data.objects:
    if o.type != "MESH" or not (o.name.startswith("Loco_") and ("Corps" in o.name or "Laiton" in o.name or "Roue" in o.name)):
        continue
    for dy, dz in (((5.35, .98), (7.75, .98)) if "Roue" in o.name else ((0, 0),)):
        n = len(S)
        S += [o.matrix_world @ v.co + Vector((0, dy, dz)) for v in o.data.vertices]
        F += [[n + i for i in p.vertices] for p in o.data.polygons]
T = BVHTree.FromPolygons(S, F)


def cas(nom, k, v, oeil_y, oeil_d, dist, pas=.001, rail=.0):
    """la voie est à oeil_d studs devant l'oeil ; tout en studs du jeu ; s : le long de la voie"""
    H = np.arange(.5, 5.3, .5)
    X = np.arange(-9, 9.01, 1.0)
    res = {}
    for d in dist:
        m = np.zeros((len(X), len(H)))
        masque = None
        N = int(np.ceil((9 * k + 40) / v / pas))
        vu = np.zeros((N, len(X), len(H)), bool)
        for i, x in enumerate(X):
            P = [Vector((d, x, h)) for h in H]     # (repère : +x vers le fond, y le long de la voie, z en haut)
            for t in range(N):
                tete = -20 + v * pas * t           # place de la pointe
                # dans le repère du modèle : y = (tete - s) / k, x = (profondeur) / k, z = (h - rail) / k
                o = Vector((-oeil_d / k, tete / k, (oeil_y - rail) / k))
                for j, p in enumerate(P):
                    q = Vector((p.x / k, (tete - p.y) / k, (p.z - rail) / k))
                    dr = q - o
                    if T.ray_cast(o, dr.normalized(), dr.length)[0] is not None:
                        vu[t, i, j] = True
        dur = vu.sum(0) * pas
        # un adversaire : 2 studs de large (les colonnes x et x+1, x+2), du sol à 5
        cor = [((vu[:, i:i + 3].reshape(N, -1).mean(1) > .7).sum() * pas) for i in range(len(X) - 2)]
        res[d] = (dur.max(), dur[:, H >= 2].max(), dur[(np.abs(X) < 4.5)][:, H >= 2].max(), max(cor))
        print("%-46s à %2d studs derrière : le pire point %.3f s ; torse et tête %.3f s (au centre %.3f) ; adversaire caché à plus de 70 %% : %.3f s" % (nom, d, *res[d]))


cas("END OF THE LINE, tueur à 5,5 studs", .759, VK * .759, 4.6, 7.0, (5, 10))
cas("END OF THE LINE, tueur à 8 studs et plus", .958, VK * .958, 4.6, 9.5, (5, 10))
cas("ALL ABOARD, tueur à 5,5 studs", .6875, V_AA, 4.6, 7.0, (5, 10))
cas("ALL ABOARD, tueur à 8 studs et plus", .75, V_AA, 4.6, 9.5, (5, 10))
print("FINI")
