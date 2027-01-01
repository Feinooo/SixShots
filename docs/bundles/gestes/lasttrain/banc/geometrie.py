# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff LAST TRAIN : le modèle (volumes en couleurs unies), pris dans les scripts du modèle SANS rien y écrire, rangé pour les planches et le contrôle.
   bash blender/bundles/lancer_blender.sh <ce fichier> -- <dossier de travail>   -> <dossier>/geo.blend et geo.npz"""
import sys, os
sys.dont_write_bytecode = True
import bpy, numpy as np
T = sys.argv[sys.argv.index("--") + 1]
ICI = os.path.dirname(os.path.abspath(__file__))
M = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "..", "blender", "bundles", "lasttrain", "sheriff"))
sys.path.insert(0, M)
bpy.ops.wm.read_factory_settings(use_empty=True)
import build_lasttrain_sheriff as B
B.CACHE = T                                          # (son cache à lui reste intact)
B.geometrie(False)
O = B.objets(bpy.context.scene.collection, unies=True)
d = {}
for n in B.PIECES:
    g = B.GEO[n]
    d[n + "|v"], d[n + "|f"] = g["pos"] / 1000, g["faces"]
np.savez_compressed(os.path.join(T, "geo.npz"), **d)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(T, "geo.blend"))
print("GEO", len(B.PIECES), "pieces", sum(len(B.GEO[n]["faces"]) for n in B.PIECES), "triangles")
