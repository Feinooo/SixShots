# -*- coding: utf-8 -*-
"""Les 12 couleurs des Sheriffs des bundles : blender/bundles/<skin>/couleurs/palettes.json -> docs/bundles/couleurs/palettes_bundles.json
   "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I rassembler_couleurs.py
Ensuite : textures.json et produits.json à côté (les numéros Roblox), puis blender/couleurs/vers_luau.py. Vérifie que chaque couleur a la
pastille et les effets de celle du couteau (les deux moitiés d'un bundle vont ensemble), et donne la valeur X.VITRINE de chacune."""
import json, os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
COUTEAUX = {e["id"]: e for e in json.load(open(RACINE + "/docs/couteaux/couleurs/palettes_couteaux.json", encoding="utf-8"))}
SORTIE = []
for dossier in ("wingbeat", "bigcatch", "lasttrain"):
    f = ICI + "/%s/couleurs/palettes.json" % dossier
    if not os.path.exists(f):
        print("pas encore :", f)
        continue
    for e in json.load(open(f, encoding="utf-8")):
        k = COUTEAUX[e["id"].replace("Wingbeat", "Monarch")]
        for champ in ("pastille", "effets"):
            if e[champ] != k[champ]:
                print("!!", e["id"], champ, "différent du couteau", e[champ], k[champ])
        if e.get("lumieres", {}).get("eteint"):  # le foyer du LAST TRAIN : trois pièces sans texture, éteintes à la teinte de la couleur
            e.setdefault("unis", {})["Lueur_Foyer_"] = {"couleur": e["lumieres"]["eteint"]}
        for c in e["textures"].values():
            if not os.path.exists(os.path.join(RACINE, c)):
                print("!! absent :", c)
        SORTIE.append(e)
os.makedirs(RACINE + "/docs/bundles/couleurs", exist_ok=True)
json.dump(SORTIE, open(RACINE + "/docs/bundles/couleurs/palettes_bundles.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print(len(SORTIE), "couleurs")
