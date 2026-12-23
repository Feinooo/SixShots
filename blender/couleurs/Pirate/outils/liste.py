# -*- coding: utf-8 -*-
"""python.exe -I liste.py <sortie.json> <Base>... : la liste des rendus à faire (lue par rendre.py)"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from planche import *
L = []
for b in sys.argv[2:]:
    for bb in [b] + (["HollyquillCouteau"] if b == "Hollyquill" else []):
        suf = "_Couteau" if bb == "HollyquillCouteau" else ""
        if not os.path.exists(REN + bb + "_jeu.png"):
            L.append(dict(base=bb, sortie=REN + bb))
        for f in fiches(bb):
            L.append(dict(base=bb, sortie=REN + f["id"] + suf, cartes={k: os.path.join("C:/Users/User/Documents/SixShots", v) for k, v in f["textures"].items()},
                          unis=f["unis"], sommets=f.get("sommets"), lumieres=f.get("lumieres")))
json.dump(L, open(os.path.join(ICI, sys.argv[1]), "w"))
