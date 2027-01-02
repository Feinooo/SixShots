# -*- coding: utf-8 -*-
"""ANDROMEDA : couleurs/palettes.json, au format de docs/couteaux/couleurs/palettes_couteaux.json (lu par blender/couleurs/vers_luau.py).
   python.exe -I -B assembler.py
Les teintes viennent de palettes_andromeda.py ; les textes et les teintes d'effets sont écrits ici. Chaque couleur a sa carte de couleur et son masque émissif."""
import json, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
import palettes_andromeda as Pa
D = "blender/skins_v2/andromeda/couteau/couleurs/"
F = {
    "RedGiant": dict(court="Red Giant", idee="L'étoile rouge en fin de vie : une galaxie de braise dans un ciel brun-rouge, anneaux d'or rose.",
                     matiere="Laque brun-rouge, filets et anneaux d'or rose ; tranchant d'acier", lueur="Braise et orange ; noyau crème",
                     pastille=(232, 104, 40), accent=(255, 150, 70), effets=dict(principal=(232, 104, 40), clair=(255, 214, 150), sombre=(96, 22, 16), second=(214, 60, 64))),
    "Pulsar": dict(court="Pulsar", idee="L'étoile qui bat dans le noir : bras cyan glacé et blancs sur un ciel presque noir, anneaux d'argent.",
                   matiere="Laque noire bleutée, filets et anneaux d'argent ; tranchant d'acier", lueur="Cyan glacé et blanc",
                   pastille=(70, 196, 226), accent=(150, 232, 255), effets=dict(principal=(70, 196, 226), clair=(222, 246, 252), sombre=(10, 44, 70), second=(84, 130, 226))),
    "Stardust": dict(court="Stardust", idee="La poussière d'étoiles : bras rose poudré et crème dans un ciel de lavande, anneaux d'or pâle.",
                     matiere="Laque lavande, filets et anneaux d'or pâle ; tranchant d'acier", lueur="Rose poudré et crème",
                     pastille=(226, 146, 190), accent=(255, 190, 214), effets=dict(principal=(226, 146, 190), clair=(252, 226, 214), sombre=(78, 50, 116), second=(166, 128, 214))),
    "Wormhole": dict(court="Wormhole", idee="Le trou de ver : bras turquoise et nébuleuses violettes dans un ciel vert nuit, anneaux de bronze.",
                     matiere="Laque vert nuit, filets et anneaux de bronze ; tranchant d'acier", lueur="Turquoise et violet",
                     pastille=(56, 200, 166), accent=(130, 246, 206), effets=dict(principal=(56, 200, 166), clair=(206, 246, 222), sombre=(10, 62, 56), second=(156, 92, 222))),
}
L = []
for k, f in F.items():
    p = Pa.palette(k)
    t = {"couleur": D + "K_Andromeda_%s_Couleur.png" % k, "emissif": D + "K_Andromeda_%s_Emissif.png" % k}
    for v in t.values():
        assert os.path.exists(os.path.join(ICI, os.path.basename(v))), v
    L.append({"id": "Andromeda_" + k, "base": "Andromeda", "nom": "Andromeda " + f["court"], "court": f["court"], "idee": f["idee"], "matiere": f["matiere"], "lueur": f["lueur"],
              "pastille": list(f["pastille"]), "corps": list(p["ciel1"]), "crosse": list(p["manche"]), "detail": list(p["oro"]), "accent": list(f["accent"]),
              "effets": {a: list(b) for a, b in f["effets"].items()}, "textures": t, "unis": {},
              "couteau": {"textures": t, "unis": {}, "emissif": {"defaut": {"teinte": [255, 255, 255], "force": 1}}}})
with open(os.path.join(ICI, "palettes.json"), "w", encoding="utf-8", newline="\n") as h:
    h.write("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in L) + "\n]\n")
print(len(L), "couleurs")
