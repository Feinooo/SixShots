# -*- coding: utf-8 -*-
"""chocs.json : la place de chaque pièce SUR l'arme, prise dans les scènes jouées par le vrai module.   python -I poses_chocs.py <dossier>"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
from scenes import jouer, SCENES
M4 = lambda q: np.vstack([np.array(q).reshape(3, 4), [0, 0, 0, 1]])
TR = ["%s_%s" % (a, c) for c in "GD" for a in ("Roue", "Bielle", "BielleAv", "Coulisse")]; TR = [x + "_%d" % i for x in TR if x.startswith("Roue") for i in (1, 2, 3)] + [x for x in TR if not x.startswith("Roue")]
BAR = ["Barillet", "Grue"]; CAR = ["Barillet_Cartouche_%d" % i for i in range(1, 7)]
def rel(im):
    Wi = np.linalg.inv(M4(im["pieces"]["Corps_Carcasse"])); return {n: [round(float(x), 6) for x in (Wi @ M4(q))[:3].ravel()] for n, q in im["pieces"].items() if n[0] != "+" and not (n in CAR and im["cart"][CAR.index(n)] > .5)}
cas = []
def scene(nom, quoi, mob, pas=1 / 120, garde=lambda i: True, sc=None):
    im = [i for i in jouer(scene=sc or SCENES[nom], pas=pas) if garde(i)]; cas.append((quoi, mob, [(round(i["t"], 3), rel(i)) for i in im]))
im = jouer(scene=({"serie": 4}, [(0, "kill")], 2.6), pas=1 / 400); vus = {}
for i in im: vus.setdefault(round(i["roues"] % 360), i)
cas.append(("train de roues, un tour complet, tous les degrés (kill 5)", TR, [(a, rel(i)) for a, i in sorted(vus.items())]))
scene("inspection", "inspection : roues, bielles, levier", TR + ["Chien"], 1 / 60)
scene("recharge", "recharge : barillet, grue, cartouches, levier, roues", TR + BAR + CAR + ["Chien"], 1 / 120)
scene("sortie", "sortie : roues, levier", TR + ["Chien"], 1 / 120)
scene("tir_hanche", "tir : roues, chien, détente, barillet", TR + ["Chien", "Detente", "Barillet"], 1 / 240)
json.dump(dict(repos=rel(jouer("repos_0")[0]), cas=cas), open(os.path.join(sys.argv[1], "chocs.json"), "w")); print([(c[0], len(c[2])) for c in cas])
