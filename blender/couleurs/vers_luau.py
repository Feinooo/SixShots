# -*- coding: utf-8 -*-
"""docs/couleurs/palettes.json + docs/couleurs/produits.json -> src/ReplicatedStorage/PalettesCouleurs.lua
   python.exe -I vers_luau.py
(produits.json : { "Kitsune_Matcha": id Roblox du produit à 10 Robux, ... }, rempli à la création des produits)"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
L = json.load(open(RACINE + "/docs/couleurs/palettes.json", encoding="utf-8"))
f = RACINE + "/docs/couleurs/produits.json"
TEX = json.load(open(RACINE + "/docs/couleurs/textures.json", encoding="utf-8"))
PROD = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
# pastille des skins de base (inventaire, boutique) : la couleur qu'on retient de l'arme
BASES = {"Astral": (54, 70, 128), "Obsidian": (110, 96, 108), "Seraph": (236, 230, 218), "Specter": (78, 88, 96), "Plasma": (226, 230, 240),
         "Kitsune": (198, 46, 56), "Kraken": (70, 116, 122), "Titan": (234, 170, 44), "Nova": (112, 76, 168), "Frostwyrm": (110, 150, 200),
         "Gaia": (235, 232, 224), "WaterGun": (24, 132, 230), "Requiem": (74, 70, 92), "Dawnlotus": (120, 50, 96), "Reckoning": (56, 53, 62),
         "Wyrmfire": (128, 70, 50), "Hollyquill": (176, 22, 38), "Mosquito": (186, 26, 52), "Pirate": (150, 104, 48)}


def c(v):
    return "c(%d, %d, %d)" % tuple(int(round(x)) for x in v[:3])


def piece(nom, d):
    t = "{ %s, %s" % (json.dumps(nom), c(d["couleur"]))
    if d.get("transparence") is not None or d.get("materiau"):
        t += ", " + (("%g" % d["transparence"]) if d.get("transparence") is not None else "nil")
    if d.get("materiau"):
        t += ", " + json.dumps(d["materiau"])
    return t + " }"


o = ["-- SIX SHOTS : LES COULEURS DE SKINS À 10 ROBUX (2026-12-23). ModuleScript « PalettesCouleurs » dans ReplicatedStorage.",
     "-- FICHIER FABRIQUÉ, ne pas l'écrire à la main : blender/couleurs/vers_luau.py, depuis docs/couleurs/palettes.json (les",
     "-- teintes, choisies à la main une par une) et docs/couleurs/produits.json (les ID Roblox) et textures.json. Lu par CouleursSkins et LobbyCommun.",
     "-- tex, metal, rugosite, lame, lameMetal = ID des textures (rangées en SurfaceAppearance dans ReplicatedStorage.SkinsSA.<id>)",
     "-- unis = pièces sans texture : { nom exact, préfixe « Iris_ » ou fin « *_Lueur », couleur, transparence, matière }",
     "local c = Color3.fromRGB", "local M = {}", "-- pastille des skins de base", "M.BASES = {"]
bases = []
for e in L:
    if e["base"] not in bases:
        bases.append(e["base"])
for b in bases:
    o.append("\t%s = %s," % (b, c(BASES[b])))
o += ["}", "M.LISTE = {"]
for e in L:
    f = e["effets"]
    o.append("\t{ id = %s, base = %s, nom = %s, court = %s, produit = %d, pastille = %s," % (json.dumps(e["id"]), json.dumps(e["base"]),
             json.dumps(e["nom"]), json.dumps(e["court"]), PROD.get(e["id"], 0), c(e["pastille"])))
    o.append("\t\tcorps = %s, crosse = %s, detail = %s, accent = %s," % tuple(c(e[k]) for k in ("corps", "crosse", "detail", "accent")))
    o.append("\t\tprincipal = %s, clair = %s, sombre = %s, second = %s," % tuple(c(f[k]) for k in ("principal", "clair", "sombre", "second")))
    def tex(chemin):
        return TEX.get(os.path.splitext(os.path.basename(chemin))[0], 0)
    t = "\t\ttex = %d" % tex(e["textures"]["couleur"])
    for k in ("metal", "rugosite"):
        if e["textures"].get(k):
            t += ", %s = %d" % (k, tex(e["textures"][k]))
    if e.get("couteau"):
        t += ", lame = %d" % tex(e["couteau"]["textures"]["couleur"])
        if e["couteau"]["textures"].get("metal"):
            t += ", lameMetal = %d" % tex(e["couteau"]["textures"]["metal"])
    o.append(t + ",")
    l = "\t\tunis = { " + ", ".join(piece(k, d) for k, d in e["unis"].items()) + " }"
    if e.get("couteau") and e["couteau"].get("unis"):
        l += ", couteau = { " + ", ".join(piece(k, d) for k, d in e["couteau"]["unis"].items()) + " }"
    if e.get("sommets"):
        l += ",\n\t\teau = { " + ", ".join("{ %g, %s }" % (t, c(v)) for t, v in e["sommets"]["rampe"]) + " }"
    if e.get("lumieres"):
        # (Pirate : une seconde lumière, « maudit », à plat dans maudit_eteint, maudit_allume, maudit_plein_feu ; « tresor » = les clés simples)
        e["lumieres"] = {**{k: v for k, v in e["lumieres"].items() if not isinstance(v, dict)}, **{"maudit_" + k: v for k, v in e["lumieres"].get("maudit", {}).items()}}
        l += ",\n\t\tlumieres = { " + ", ".join("%s = %s" % (k, c(v)) for k, v in e["lumieres"].items()) + " }"
    o.append(l + " },")
o += ["}", "return M", ""]
s = RACINE + "/src/ReplicatedStorage/PalettesCouleurs.lua"
open(s, "w", encoding="utf-8", newline="\n").write("\n".join(o))
print(s, len(L), "couleurs", os.path.getsize(s), "octets ; sans produit :", sum(1 for e in L if not PROD.get(e["id"])))
