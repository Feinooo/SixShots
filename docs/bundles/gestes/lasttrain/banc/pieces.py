# -*- coding: utf-8 -*-
"""pieces.json : le centre de chaque pièce (mètres, Blender), d'après geo.npz (geometrie.py).  python -I pieces.py <dossier de geo.npz>"""
import json, os, sys
import numpy as np
d = np.load(os.path.join(sys.argv[1], "geo.npz")); o = {}
for k in d.files:
    if k.endswith("|v"): v = d[k]; o[k[:-2]] = [round(float(x), 6) for x in (v.min(0) + v.max(0)) / 2]
json.dump(o, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces.json"), "w"), indent=0); print(len(o), "pièces", o["Barillet_Cartouche_1"], o["Roue_G_1"])
