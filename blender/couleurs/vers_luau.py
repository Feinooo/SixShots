# -*- coding: utf-8 -*-
"""docs/couleurs/palettes.json + docs/couleurs/produits.json -> src/ReplicatedStorage/PalettesCouleurs.lua
   python.exe -I vers_luau.py
(produits.json : { "Kitsune_Matcha": id Roblox du produit à 10 Robux, ... }, rempli à la création des produits)
(2026-12-31) + les couleurs des couteaux : docs/couteaux/couleurs/palettes_couteaux.json, avec ses produits.json et textures.json à côté. Leurs
identifiants prennent « K_ » (LastTrain_Snowplow -> K_LastTrain_Snowplow, base K_LastTrain) ; une couleur sans texture envoyée n'est pas écrite.
(2027-01-01) + les couleurs des Sheriffs des bundles : docs/bundles/couleurs/ (palettes_bundles.json, produits.json, textures.json), même règle, sans « K_ »."""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(os.path.dirname(ICI))
L = json.load(open(RACINE + "/docs/couleurs/palettes.json", encoding="utf-8"))
f = RACINE + "/docs/couleurs/produits.json"
TEX = json.load(open(RACINE + "/docs/couleurs/textures.json", encoding="utf-8"))
PROD = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
KD = RACINE + "/docs/couteaux/couleurs/"
if os.path.exists(KD + "textures.json"):
    kt, kp = json.load(open(KD + "textures.json", encoding="utf-8")), json.load(open(KD + "produits.json", encoding="utf-8"))
    TEX.update(kt)
    for e in json.load(open(KD + "palettes_couteaux.json", encoding="utf-8")):
        if e["id"] + "_Couleur" in kt:
            if e["id"] in kp:
                PROD["K_" + e["id"]] = kp[e["id"]]
            if e.get("lumieres", {}).get("eteint"): # (le foyer du LAST TRAIN n'a pas de texture : éteint à la teinte de la couleur, aperçu et cartes compris)
                e["couteau"]["unis"]["Corps_Foyer"] = {"couleur": e["lumieres"]["eteint"]}
            L.append({**e, "id": "K_" + e["id"], "base": "K_" + e["base"]})
BD = RACINE + "/docs/bundles/couleurs/"
if os.path.exists(BD + "textures.json"):
    bt, bp = json.load(open(BD + "textures.json", encoding="utf-8")), json.load(open(BD + "produits.json", encoding="utf-8"))
    TEX.update({"B_" + k: v for k, v in bt.items()})
    for e in json.load(open(BD + "palettes_bundles.json", encoding="utf-8")):
        if e["id"] + "_Couleur" in bt:
            if e["id"] in bp:
                PROD[e["id"]] = bp[e["id"]]
            # (LastTrain_GoldenSpike : le couteau et le Sheriff ont le même nom de fichier ; « B_ » garde les deux)
            e["textures"] = {k: "B_" + os.path.basename(v) for k, v in e["textures"].items()}
            L.append(e)
# (2027-01-02, SKINS V2) SWITCHBACK, ANDROMEDA et QUICKDRAW : docs/skins_v2/couleurs/, déjà réunies par docs/skins_v2/outils/rassembler_couleurs.py
# (identifiants définitifs, « K_ » compris) ; une couleur sans texture envoyée n'est pas écrite
VD = RACINE + "/docs/skins_v2/couleurs/"
if os.path.exists(VD + "textures.json"):
    vt, vp = json.load(open(VD + "textures.json", encoding="utf-8")), json.load(open(VD + "produits.json", encoding="utf-8"))
    TEX.update(vt)
    for e in json.load(open(VD + "palettes.json", encoding="utf-8")):
        if e["id"] + "_Couleur" in vt:
            if e["id"] in vp:
                PROD[e["id"]] = vp[e["id"]]
            L.append(e)
# pastille des skins de base (inventaire, boutique) : la couleur qu'on retient de l'arme
BASES = {"Astral": (54, 70, 128), "Obsidian": (110, 96, 108), "Seraph": (236, 230, 218), "Specter": (78, 88, 96), "Plasma": (226, 230, 240),
         "Kitsune": (198, 46, 56), "Kraken": (70, 116, 122), "Titan": (234, 170, 44), "Nova": (112, 76, 168), "Frostwyrm": (110, 150, 200),
         "Gaia": (235, 232, 224), "WaterGun": (24, 132, 230), "Requiem": (74, 70, 92), "Dawnlotus": (120, 50, 96), "Reckoning": (56, 53, 62),
         "Wyrmfire": (128, 70, 50), "Hollyquill": (176, 22, 38), "Mosquito": (186, 26, 52), "Pirate": (150, 104, 48),
         "K_LastTrain": (36, 46, 78), "LastTrain": (36, 46, 78), "K_Switchback": (150, 168, 172), "Switchback": (150, 168, 172),
         "K_Andromeda": (72, 70, 190), "Andromeda": (72, 70, 190), "K_Quickdraw": (82, 68, 164)}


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
    em = e.get("emissif") or e.get("couteau", {}).get("emissif")
    if em: # (lueurs d'un couteau : teinte et force de sa carte émissive, pièce par pièce ; force absente = celle du couteau de base)
        def lueur(d):
            return "{ %s%s }" % (c(d["teinte"]), (", %g" % d["force"]) if d.get("force") is not None else "")
        l += ",\n\t\temissif = { defaut = %s" % lueur(em["defaut"]) if em.get("defaut") else ",\n\t\temissif = { "
        l += "".join((", " if em.get("defaut") or i else "") + "%s = %s" % (k, lueur(d)) for i, (k, d) in enumerate(em.get("pieces", {}).items())) + " }"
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
