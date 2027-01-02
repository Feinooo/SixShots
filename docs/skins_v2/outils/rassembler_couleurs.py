# -*- coding: utf-8 -*-
"""Réunit les couleurs à 10 Robux des SKINS V2 dans docs/skins_v2/couleurs/palettes.json (lu par blender/couleurs/vers_luau.py).
   python.exe -I -B docs/skins_v2/outils/rassembler_couleurs.py
Un couteau prend « K_ » (id et base). Ajoute les teintes des effets (LUMIERES), vérifie les fichiers, et calcule la lumière de vitrine des
Sheriffs : min(1 ; 0,24 / Y85), Y85 = clarté linéaire que 85 % des points de la carte de couleur ne dépassent pas."""
import json, os
import numpy as np, OpenImageIO as oiio
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../..")
S = R + "/blender/skins_v2/"
SOURCES = [("K_", "switchback/couteau/couleurs"), ("", "switchback/sheriff/couleurs"), ("K_", "andromeda/couteau/couleurs"),
           ("", "andromeda/sheriff/couleurs"), ("K_", "quickdraw_couleurs")]
# teintes des effets (gestes et finishers), choisies par les ateliers des finishers : NOTES.md de folded, constellation, event_horizon
ROLES_AN = ("ciel", "bras", "nebuleuse", "noyau", "oro", "or_clair", "lave", "terre", "braise", "voile_nuit", "bras_fonce", "neb_foncee", "noyau_dore")
LUMIERES = {
    "Andromeda": {
        "RedGiant": [(70, 20, 20), (232, 118, 40), (235, 84, 72), (255, 236, 190), (214, 138, 108), (246, 190, 160), (210, 52, 16), (150, 62, 52),
                     (150, 42, 24), (44, 28, 40), (176, 46, 18), (190, 26, 52), (214, 140, 70)],
        "Pulsar": [(10, 24, 42), (70, 196, 226), (110, 214, 235), (236, 246, 250), (178, 186, 198), (226, 231, 235), (24, 120, 190), (206, 226, 234),
                   (30, 92, 124), (10, 24, 42), (30, 84, 150), (60, 140, 200), (120, 190, 214)],
        "Stardust": [(84, 60, 128), (232, 152, 186), (235, 176, 168), (255, 240, 214), (222, 190, 132), (246, 226, 180), (214, 88, 130), (150, 128, 206),
                     (176, 84, 120), (84, 60, 128), (150, 84, 160), (206, 84, 140), (214, 164, 120)],
        "Wormhole": [(12, 54, 48), (64, 214, 178), (178, 112, 232), (236, 246, 214), (176, 122, 74), (222, 172, 118), (132, 60, 210), (150, 98, 226),
                     (84, 42, 150), (12, 54, 48), (16, 128, 112), (130, 60, 200), (150, 200, 120)],
    },
    "Switchback": {
        "Rosewood": [(150, 68, 50), (46, 22, 18), (206, 172, 108), (206, 172, 108), (230, 222, 212), (236, 226, 214)],
        "Ivory": [(250, 242, 222), (74, 92, 116), (222, 184, 104), (222, 184, 104), (226, 228, 232), (236, 232, 220)],
        "Blackout": [(52, 55, 62), (20, 21, 25), (92, 96, 104), (120, 26, 30), (104, 108, 116), (200, 206, 216)],
        "Emerald": [(28, 126, 96), (10, 44, 36), (196, 200, 204), (204, 170, 104), (222, 228, 230), (212, 234, 226)],
    },
}
ROLES = {"Andromeda": ROLES_AN, "Switchback": ("manche", "rainure", "vis", "laiton", "lame", "arc")}


def y85(p):
    b = oiio.ImageBuf(p)
    a = b.get_pixels(oiio.FLOAT)[..., :3].reshape(-1, 3)[::7]
    l = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722])
    return float(np.percentile(l, 85))


liste, vitrine, envois, manque = [], [], [], []
for pre, d in SOURCES:
    f = S + d + "/palettes.json"
    if not os.path.exists(f):
        manque.append(f); continue
    for e in json.load(open(f, encoding="utf-8")):
        base, nom = e["base"].removeprefix("K_"), e["id"].split("_")[-1]
        e = {**e, "id": "%s%s_%s" % (pre, base, nom), "base": pre + base}
        if base in LUMIERES:
            e["lumieres"] = {**e.get("lumieres", {}), **{k: list(v) for k, v in zip(ROLES[base], LUMIERES[base][nom])}}
        if pre:
            e["couteau"] = e.get("couteau") or {"textures": e["textures"], "unis": e.get("unis", {})}
        # les cartes de cette couleur, par leur nom de fichier (le masque de lueur gris quand la carte émissive est en couleurs)
        c = {}
        for carte, fin in (("couleur", "Couleur"), ("metal", "Metal"), ("rugosite", "Rugosite"), ("emissif", "Emissif")):
            p = S + d + "/" + e["id"] + "_" + fin + ".png"
            if carte == "emissif" and os.path.exists(p.replace(".png", "_Gris.png")):
                p = p.replace(".png", "_Gris.png")
            if os.path.exists(p):
                c[carte] = os.path.relpath(p, R).replace("\\", "/")
                envois.append(c[carte])
        if "couleur" not in c: manque.append(e["id"] + "_Couleur")
        e["textures"] = {k: v for k, v in c.items() if k != "emissif"}
        if pre: e["couteau"]["textures"] = dict(e["textures"])
        e["cartes"] = c
        i = S + d + "/" + e["id"] + "_Icone.png"
        if os.path.exists(i): e["icone"] = os.path.relpath(i, R).replace("\\", "/")
        else: manque.append(e["id"] + "_Icone"); e.pop("icone", None)
        if not pre and "couleur" in c: vitrine.append("%s = %.2f" % (e["id"], min(1, .24 / y85(R + "/" + c["couleur"]))))
        liste.append(e)
json.dump(liste, open(R + "/docs/skins_v2/couleurs/palettes.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print(len(liste), "couleurs ;", len(envois), "textures à envoyer"); print("VITRINE :", ", ".join(vitrine)); print("MANQUE :", manque)
