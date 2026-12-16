# -*- coding: utf-8 -*-
"""Extrait les new_string des patchs docs/lobby_v5/**/patchs/*.json dans un dossier temporaire (un .lua par patch) pour les balayer."""
import json, glob, os, sys
sortie = sys.argv[1]
os.makedirs(sortie, exist_ok=True)
for f in glob.glob(r"C:\Users\User\Documents\SixShots\docs\lobby_v5\**\patchs\*.json", recursive=True):
    try: d = json.load(open(f, encoding="utf-8"))
    except Exception as e: print("illisible", f, e); continue
    if not isinstance(d, list): continue
    txt = "\n".join(x.get("new_string", "") for x in d if isinstance(x, dict))
    nom = f.split("lobby_v5\\")[1].replace("\\", "_").replace(".json", ".lua")
    open(os.path.join(sortie, nom), "w", encoding="utf-8").write(txt)
