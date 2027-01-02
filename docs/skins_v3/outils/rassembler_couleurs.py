# -*- coding: utf-8 -*-
"""Réunit les couleurs à 10 Robux des SKINS V3 (BLACKTHORN, et ANDROMEDA refait) dans docs/skins_v3/couleurs/palettes.json (lu par
blender/couleurs/vers_luau.py) et textures.json (les ids, pris dans docs/skins_v3/identifiants.json).
   python.exe -I -B docs/skins_v3/outils/rassembler_couleurs.py [--luau]     (--luau : écrit aussi _cache/couleurs_appel.lua, l'appel de couleurs.lua)
Un couteau prend « K_ » (id, base, et le nom de ses fichiers). Lumière de vitrine des Sheriffs : min(1 ; 0,24 / Y85), comme en v2."""
import json, os, sys, glob
import numpy as np, OpenImageIO as oiio
R = os.path.abspath(os.path.dirname(os.path.abspath(__file__)) + "/../../..")
S = R + "/blender/skins_v3/"
D = R + "/docs/skins_v3/couleurs/"
SOURCES = [("K_", "blackthorn/couteau/couleurs"), ("", "blackthorn/sheriff/couleurs"), ("K_", "andromeda/couteau/couleurs"), ("", "andromeda/sheriff/couleurs")]
IDS = json.load(open(R + "/docs/skins_v3/identifiants.json", encoding="utf-8")).get("images", {})
ROLES_AN = ("ciel", "bras", "nebuleuse", "noyau", "oro", "or_clair", "lave", "terre", "braise", "voile_nuit", "bras_fonce", "neb_foncee", "noyau_dore")
# les teintes des effets d'ANDROMEDA (gestes et finishers) n'ont pas changé : elles viennent de la v2
V2 = {e["id"]: e.get("lumieres", {}) for e in json.load(open(R + "/docs/skins_v2/couleurs/palettes.json", encoding="utf-8"))}

# celles de BLACKTHORN : docs/skins_v3/finishers/planted/couleurs.json (finishers PLANTED et ROPED IN ; les deux armes ont les mêmes rôles :
# CouleursSkins, ANCRES) ; les étincelles et la braise du biseau restent orange partout, c'est du feu
ROLES_BT = {"noirci": "plat", "biseau": "acier", "noir": "monture", "micarta": "manche"}
LUMIERES = {}
for bloc in json.load(open(R + "/docs/skins_v3/finishers/planted/couleurs.json", encoding="utf-8")).values():
    if isinstance(bloc, dict):
        for role, v in bloc.items():
            for nom, teinte in v.items():
                if nom != "base": LUMIERES.setdefault(nom, {})[ROLES_BT.get(role, role)] = teinte


def y85(p):
    a = oiio.ImageBuf(p).get_pixels(oiio.FLOAT)[..., :3].reshape(-1, 3)[::7]
    l = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722])
    return float(np.percentile(l, 85))


liste, vitrine, manque, textures, appel = [], [], [], {}, []
for pre, d in SOURCES:
    f = S + d + "/palettes.json"
    if not os.path.exists(f):
        manque.append(d + "/palettes.json"); continue
    for e in json.load(open(f, encoding="utf-8")):
        base, nom = e["base"].removeprefix("K_"), e["id"].split("_")[-1]
        e = {**e, "id": "%s%s_%s" % (pre, base, nom), "base": pre + base}
        e["lumieres"] = {**V2.get(e["id"], {}), **e.get("lumieres", {})}
        if base == "Blackthorn": e["lumieres"].update(LUMIERES[nom])
        if not e["lumieres"]: e.pop("lumieres")
        c = {}
        for carte, fin in (("couleur", "Couleur"), ("metal", "Metal"), ("rugosite", "Rugosite"), ("emissif", "Emissif")):
            p = S + d + "/" + e["id"] + "_" + fin + ".png"
            if carte == "emissif" and os.path.exists(p.replace(".png", "_Gris.png")): p = p.replace(".png", "_Gris.png")
            if carte == "emissif" and pre: continue  # (le masque gris est le même pour toutes les couleurs d'un couteau : celui de la base suffit)
            if os.path.exists(p): c[carte] = os.path.relpath(p, R).replace("\\", "/")
        if "couleur" not in c: manque.append(e["id"] + "_Couleur"); continue
        ids = {}
        for k, v in c.items():
            n = os.path.splitext(os.path.basename(v))[0]
            if IDS.get(n): ids[k] = textures[n] = IDS[n]
            else: manque.append("id de " + n)
        e["textures"] = {k: v for k, v in c.items() if k != "emissif"}
        e.setdefault("unis", {})
        if pre: e["couteau"] = {**(e.get("couteau") or {"unis": {}}), "textures": dict(e["textures"])}
        e["cartes"] = c
        i = S + d + "/" + e["id"] + "_Icone.png"
        if os.path.exists(i): e["icone"] = os.path.relpath(i, R).replace("\\", "/")
        else: manque.append(e["id"] + "_Icone"); e.pop("icone", None)
        if not pre: vitrine.append("%s = %.2f" % (e["id"], min(1, .24 / y85(R + "/" + c["couleur"]))))
        liste.append(e)
        if ids.get("couleur"): appel.append('{ "%s", { %s } }' % (e["id"], ", ".join("%s = %d" % kv for kv in ids.items())))
json.dump(liste, open(D + "palettes.json", "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
json.dump(textures, open(D + "textures.json", "w", encoding="utf-8", newline="\n"), indent=1, sort_keys=True)
if "--luau" in sys.argv:
    os.makedirs(D + "_cache", exist_ok=True)
    open(D + "_cache/couleurs_appel.lua", "w", encoding="utf-8", newline="\n").write("return game:GetService('HttpService'):JSONEncode(_G.POSER_V2({\n\t" + ",\n\t".join(appel) + ",\n}))\n")
print(len(liste), "couleurs,", len(textures), "textures en ligne"); print("VITRINE :", ", ".join(vitrine)); print("MANQUE :", manque)
