# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff ANDROMEDA v3 : couleurs/palettes.json. Noms, idées, teintes et effets sont LUS dans le palettes.json du karambit (il fait foi) ; seules la matière et les cartes changent. python -I -B ecrire_palettes.py"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = "blender/skins_v3/andromeda/sheriff/couleurs/"
L = json.load(open(os.path.join(ICI, "..", "..", "couteau", "couleurs", "palettes.json"), encoding="utf-8"))
MATIERE = {"RedGiant": "Laque brun-rouge étoilée sur le canon, le barillet et la griffe ; fil d'acier ; carcasse noire, vis de cuivre rosé", "Pulsar": "Laque noire bleutée étoilée sur le canon, le barillet et la griffe ; fil d'acier ; carcasse noire, vis d'argent",
           "Stardust": "Laque lavande étoilée sur le canon, le barillet et la griffe ; fil d'acier ; carcasse noire violacée, vis d'étain rosé", "Wormhole": "Laque vert nuit étoilée sur le canon, le barillet et la griffe ; fil d'acier ; carcasse noire, vis d'acier verdi"}
S = []
for c in L:
    n = c["id"].split("_", 1)[1]
    d = {k: c[k] for k in ("id", "base", "nom", "court", "idee", "matiere", "lueur", "pastille", "corps", "crosse", "detail", "accent", "effets")}
    d["idee"] = d["idee"].replace("du fil de la lame", "de la bouche du canon")
    d["matiere"] = MATIERE[n]
    d["textures"] = {k: RACINE + "Andromeda_%s_%s.png" % (n, s) for k, s in (("couleur", "Couleur"), ("emissif", "Emissif"))}
    d["unis"] = {}
    d["emissif"] = {"defaut": {"teinte": [255, 255, 255], "force": 1}}                # la carte est déjà en couleurs sur fond noir
    d["icone"] = RACINE + "Andromeda_%s_Icone.png" % n
    S.append(d)
json.dump(S, open(os.path.join(ICI, "palettes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(S), "couleurs :", ", ".join(d["id"] for d in S))
