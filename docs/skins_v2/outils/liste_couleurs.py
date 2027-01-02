# -*- coding: utf-8 -*-
"""Écrit l'appel _G.POSER_V2({...}) (couleurs.lua) depuis docs/skins_v2/couleurs/{palettes,textures}.json."""
import json, os
D = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../couleurs") + "/"
T = json.load(open(D + "textures.json", encoding="utf-8"))
l = []
for e in json.load(open(D + "palettes.json", encoding="utf-8")):
    t = {k: T.get(os.path.splitext(os.path.basename(v))[0]) for k, v in e["cartes"].items()}
    if t.get("couleur"):
        l.append('{ "%s", { %s } }' % (e["id"], ", ".join("%s = %d" % (k, v) for k, v in t.items() if v)))
print("return _G.POSER_V2({\n\t" + ",\n\t".join(l) + ",\n})")
