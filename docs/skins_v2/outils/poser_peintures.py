# -*- coding: utf-8 -*-
"""Remplit la table PEINTURES de FinisherAndromeda.lua (trois images par couleur à 10 Robux) avec docs/skins_v2/identifiants.json."""
import json, os, re
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../..")
I = json.load(open(R + "/docs/skins_v2/identifiants.json", encoding="utf-8"))["images"]
p = R + "/src/ReplicatedStorage/FinisherAndromeda.lua"
s = open(p, encoding="utf-8", newline="").read()
F = {"galaxie": "MW_Galaxie", "disque": "EH_Disque", "lentille": "EH_Lentille"}
n = 0
for v in ("RedGiant", "Pulsar", "Stardust", "Wormhole"):
    def ligne(m):
        global n
        t = m.group(0)
        for k, f in F.items():
            t2 = re.sub(k + r' = "rbxassetid://\d+"', '%s = "rbxassetid://%d"' % (k, I[f + "_" + v]), t)
            n += t2 != t
            t = t2
        return t
    s = re.sub(r"\n\t" + v + r" = \{[^}]*\}", ligne, s, count=1)
open(p, "w", encoding="utf-8", newline="").write(s)
print(n, "images posées")
