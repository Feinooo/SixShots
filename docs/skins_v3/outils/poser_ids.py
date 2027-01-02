# -*- coding: utf-8 -*-
"""SKINS V3 : remplit les identifiants et les volumes des modules de BLACKTHORN et d'ANDROMEDA dans src/.
   python.exe -I -B docs/skins_v3/outils/poser_ids.py            (dit aussi ce qui reste à 0)
Sur une ligne « rbxassetid://... » dont le commentaire cite un fichier connu (KT_Sortie.wav, KA_Tour.wav...), l'id vient de
docs/skins_v3/identifiants.json ; si la ligne porte « volume = », il vient du tableau de audio/skins_v3/SONS.md."""
import glob, json, os, re
RACINE = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../..")
I = json.load(open(RACINE + "/docs/skins_v3/identifiants.json", encoding="utf-8"))
IDS = {**I.get("sons", {}), **I.get("images", {})}
VOL = {m[0]: m[1] for m in re.findall(r"^\| `(\w+)\.wav` \|.*?\| \*\*([\d.]+)\*\*", open(RACINE + "/audio/skins_v3/SONS.md", encoding="utf-8").read(), re.M)}
for p in sorted(glob.glob(RACINE + "/src/ReplicatedStorage/*Blackthorn*.lua") + glob.glob(RACINE + "/src/ReplicatedStorage/*Andromeda*.lua")):
    s = open(p, encoding="utf-8", newline="").read(); n, v, reste, sortie = 0, 0, [], []
    for l in s.split("\n"):
        if len(re.findall(r'"rbxassetid://\d+"', l)) == 1 and "AUCUNE" not in l and "--" in l:
            noms = [x for x in re.findall(r"[A-Z]{2}_\w+", l.split("--", 1)[1]) if x in IDS]
            if noms:
                l = re.sub(r'"rbxassetid://\d+"', '"rbxassetid://%d"' % int(IDS[noms[0]]), l, count=1); n += 1
                if noms[0] in VOL and "volume = " in l:
                    l = re.sub(r"volume = [\d.]+", "volume = " + VOL[noms[0]], l, count=1); v += 1
            elif '"rbxassetid://0"' in l: reste.append(l.strip()[:110])
        elif '"rbxassetid://0"' in l and "AUCUNE" not in l: reste.append(l.strip()[:110])
        sortie.append(l)
    open(p, "w", encoding="utf-8", newline="").write("\n".join(sortie))
    print(os.path.basename(p), ":", n, "ids,", v, "volumes", "; reste à 0 : " + " | ".join(reste) if reste else "")
