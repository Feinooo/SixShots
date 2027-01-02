# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff ANDROMEDA : couleurs/palettes.json. Noms, idées, teintes et effets sont LUS dans le palettes.json du couteau (il fait foi) ; seules les cartes changent. python -I -B ecrire_palettes.py"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = "blender/skins_v2/andromeda/sheriff/couleurs/"
L = json.load(open(os.path.join(ICI, "..", "..", "couteau", "couleurs", "palettes.json"), encoding="utf-8"))
MATIERE = {"RedGiant": "Laque brun-rouge étoilée, or rose, acier brossé ; six mondes de braise au culot du barillet", "Pulsar": "Laque noire bleutée étoilée, argent, acier brossé ; six mondes de glace et de roche au culot du barillet",
           "Stardust": "Laque lavande étoilée, or pâle, acier brossé ; six mondes poudrés au culot du barillet", "Wormhole": "Laque vert nuit étoilée, bronze, acier brossé ; six mondes turquoise et violets au culot du barillet"}
S = []
for c in L:
    n = c["id"].split("_", 1)[1]
    d = {k: c[k] for k in ("id", "base", "nom", "court", "idee", "matiere", "lueur", "pastille", "corps", "crosse", "detail", "accent", "effets")}
    d["matiere"] = MATIERE[n]
    d["textures"] = {k: RACINE + "Andromeda_%s_%s.png" % (n, s) for k, s in (("couleur", "Couleur"), ("emissif", "Emissif"))}
    d["unis"] = {}
    d["emissif"] = {"defaut": {"teinte": [255, 255, 255], "force": 1}}                # la carte est déjà en couleurs sur fond noir
    d["icone"] = RACINE + "Andromeda_%s_Icone.png" % n
    S.append(d)
json.dump(S, open(os.path.join(ICI, "palettes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(S), "couleurs")
