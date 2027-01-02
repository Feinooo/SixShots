# -*- coding: utf-8 -*-
"""Remplit les identifiants à 0 des modules des SKINS V2 dans src/ : sur une ligne « rbxassetid://0 » dont le commentaire (ou, à défaut, la
ligne) cite un fichier connu (KS_Sortie.wav, SB_Eclat.png...), l'id vient de docs/skins_v2/identifiants.json.
   python.exe -I -B docs/skins_v2/outils/poser_ids.py            (dit aussi ce qui reste à 0)"""
import glob, json, os, re
ICI = os.path.dirname(os.path.abspath(__file__)); RACINE = os.path.abspath(ICI + "/../../..")
I = json.load(open(ICI + "/../identifiants.json", encoding="utf-8"))
IDS = {**I.get("sons", {}), **I.get("images", {})}
for p in sorted(glob.glob(RACINE + "/src/ReplicatedStorage/*Switchback.lua") + glob.glob(RACINE + "/src/ReplicatedStorage/*Andromeda*.lua")):
    s = open(p, encoding="utf-8", newline="").read(); n, reste, sortie = 0, [], []
    for l in s.split("\n"):
        if l.count('"rbxassetid://0"') == 1 and "AUCUNE" not in l:
            noms = [x for x in re.findall(r"[A-Z]{2}_\w+", l.split("--", 1)[-1]) if x in IDS]
            if len(set(noms[:1])) == 1:
                l = l.replace('"rbxassetid://0"', '"rbxassetid://%d"' % int(IDS[noms[0]])); n += 1
            else:
                reste.append(l.strip()[:110])
        sortie.append(l)
    open(p, "w", encoding="utf-8", newline="").write("\n".join(sortie))
    print(os.path.basename(p), ":", n, "posés", "; reste à 0 : " + " | ".join(reste) if reste else "")
