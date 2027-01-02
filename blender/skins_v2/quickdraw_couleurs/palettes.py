# -*- coding: utf-8 -*-
"""Les fiches des 4 couleurs du QUICKDRAW -> palettes.json (même format que docs/couteaux/couleurs/palettes_couteaux.json) + contrôles.
"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B palettes.py     (après peindre.py)"""
import itertools, json, math, os, re, sys
sys.dont_write_bytecode = True
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
REL = "blender/skins_v2/quickdraw_couleurs/"
PASTILLE0 = (82, 68, 164)                                         # le QUICKDRAW de base : le violet bleu du titane chauffé
FICHES = [
    dict(cle="Outlaw", court="Outlaw", idee="Le hors-la-loi : manche noir mat, col et liserés rouge sombre, rinceau d'argent et lame d'acier noirci au fil clair.",
         matiere="Peinture noire mate, pans et nez rouge sombre, rinceau et arêtes d'acier ; lame d'acier sombre à gorge noire, biseaux polis", lueur="Aucune",
         pastille=(140, 22, 28), corps=(34, 31, 34), crosse=(134, 16, 22), detail=(190, 194, 203), accent=(176, 34, 38),
         effets=dict(principal=(176, 34, 38), clair=(226, 230, 238), sombre=(70, 12, 16), second=(150, 156, 168))),
    dict(cle="GoldRush", court="Gold Rush", idee="La ruée vers l'or : un manche de noyer marqueté de laiton, et l'or qui remonte sur l'acier de la lame.",
         matiere="Noyer huilé à veines, fil de laiton incrusté et viroles de laiton ; lame d'acier chauffée au reflet doré, pointe restée grise", lueur="Aucune",
         pastille=(218, 166, 60), corps=(82, 42, 20), crosse=(222, 172, 80), detail=(236, 188, 88), accent=(255, 192, 72),
         effets=dict(principal=(226, 168, 58), clair=(250, 222, 150), sombre=(82, 46, 22), second=(190, 124, 58))),
    dict(cle="Copperhead", court="Copperhead", idee="Le serpent tête-cuivrée : écailles de cuivre, selles en sablier et vert-de-gris turquoise dans les gravures.",
         matiere="Cuivre à écailles imbriquées, rinceau rempli de vert-de-gris ; lame d'acier à écailles gravées au talon, gorge oxydée", lueur="Aucune",
         pastille=(192, 106, 60), corps=(184, 104, 62), crosse=(72, 184, 164), detail=(232, 162, 112), accent=(86, 214, 190),
         effets=dict(principal=(204, 116, 68), clair=(240, 180, 132), sombre=(92, 44, 30), second=(64, 176, 156))),
    dict(cle="DesertRose", court="Desert Rose", idee="La rose des sables : au coucher du soleil, un ciel rose poudré au-dessus des dunes claires, serti d'or rose.",
         matiere="Céramique sable ridée par le vent, ciel rose poudré, or rose et une rose autour de la vis ; lame d'acier clair à talon rosé", lueur="Aucune",
         pastille=(230, 134, 156), corps=(220, 190, 146), crosse=(208, 112, 130), detail=(238, 176, 152), accent=(255, 150, 168),
         effets=dict(principal=(224, 128, 142), clair=(248, 218, 190), sombre=(112, 54, 62), second=(218, 168, 128))),
]


def lab(c):
    c = np.asarray(c, np.float64)
    c = np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)
    m1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
    m2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
    return np.cbrt(c @ m1.T) @ m2.T


def lire(f):
    return oiio.ImageBuf(f).get_pixels(oiio.FLOAT)[:, :, :3]


def entree(f):
    i = "Quickdraw_" + f["cle"]
    tex = {k: REL + "K_%s_%s.png" % (i, n) for k, n in (("couleur", "Couleur"), ("metal", "Metal"), ("rugosite", "Rugosite"))}
    e = dict(id=i, base="Quickdraw", nom="Quickdraw " + f["court"], court=f["court"], idee=f["idee"], matiere=f["matiere"], lueur=f["lueur"])
    for k in ("pastille", "corps", "crosse", "detail", "accent"):
        e[k] = list(f[k])
    e["effets"] = {k: list(v) for k, v in f["effets"].items()}
    e["textures"], e["unis"] = tex, {}
    e["couteau"] = dict(textures=dict(tex), unis={})
    return e


def controler(T):
    alertes = []
    prises = {p["court"].lower() for p in json.load(open(os.path.join(RACINE, "docs", "couleurs", "palettes.json"), encoding="utf-8"))}
    prises |= {p["court"].lower() for p in json.load(open(os.path.join(RACINE, "docs", "couteaux", "couleurs", "palettes_couteaux.json"), encoding="utf-8"))}
    lobby = open(os.path.join(RACINE, "src", "ReplicatedStorage", "LobbyCommun.lua"), encoding="utf-8").read()
    prises |= {n.lower() for n in re.findall(r'nom = "([^"]+)"', lobby)}
    for e in T:
        c = e["court"]
        if c.lower() in prises or len(c.replace(" ", "")) > 14 or len(c.split()) > 2 or not c.isascii():
            alertes.append("nom déjà pris ou trop long : " + c)
        for k, rel in e["couteau"]["textures"].items():
            s = oiio.ImageBuf(os.path.join(RACINE, rel)).spec()
            if (s.width, s.height, s.nchannels) != (2048, 2048, 3):
                alertes.append("%s : %d x %d x %d" % (rel, s.width, s.height, s.nchannels))
        K = lire(os.path.join(RACINE, e["couteau"]["textures"]["couleur"]))
        M = lire(os.path.join(RACINE, e["couteau"]["textures"]["metal"]))[..., 0]
        noir = float(((M > 0.5) & (K.max(-1) < 86 / 255)).mean())
        if noir > 0.002:
            alertes.append("%s : métal sombre sur %.2f %% de la carte" % (e["court"], 100 * noir))
    for (n1, a), (n2, b) in itertools.combinations([("base", PASTILLE0)] + [(e["court"], e["pastille"]) for e in T], 2):
        d = float(np.linalg.norm(lab(np.array(a) / 255) - lab(np.array(b) / 255)))
        if d < 0.13:
            alertes.append("pastilles proches %s / %s : %.3f" % (n1, n2, d))
    return alertes


if __name__ == "__main__":
    T = [entree(f) for f in FICHES]
    with open(os.path.join(ICI, "palettes.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write("[\n" + ",\n".join(json.dumps(e, ensure_ascii=False) for e in T) + "\n]\n")
    ref = json.load(open(os.path.join(RACINE, "docs", "couteaux", "couleurs", "palettes_couteaux.json"), encoding="utf-8"))[0]
    ref = {k: v for k, v in ref.items() if k != "lumieres"}          # (clé propre au foyer du LAST TRAIN)
    for e in T:
        manque = [k for k in ref if k not in e]
        assert not manque, manque
    for a in controler(T) or ["aucune alerte"]:
        print(a)
    print(len(T), "couleurs ->", os.path.join(ICI, "palettes.json"))
