# -*- coding: utf-8 -*-
"""Planches : python.exe -I planche.py <Base>...  -> <Base>/planche.png ;  python.exe -I planche.py bases|generale -> planche générale
(les rendus viennent de rendre.py : _cache/rendus/<id>_jeu.png et _profil.png)"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_couleurs import *
REN = os.path.join(CACHE, "rendus") + "/"
LUEUR = {b: next((c for _, c, t in UNIS[b] if t == "neon"), None) for b in UNIS}
PAST0 = {"Astral": (54, 70, 128), "Obsidian": (110, 96, 108), "Seraph": (236, 230, 218), "Specter": (78, 88, 96), "Plasma": (226, 230, 240),
         "Kitsune": (198, 46, 56), "Kraken": (70, 116, 122), "Titan": (234, 170, 44), "Nova": (112, 76, 168), "Frostwyrm": (110, 150, 200),
         "Gaia": (235, 232, 224), "WaterGun": (24, 132, 230), "Requiem": (74, 70, 92), "Dawnlotus": (120, 50, 96), "Reckoning": (56, 53, 62),
         "Wyrmfire": (128, 70, 50), "Hollyquill": (176, 22, 38), "Mosquito": (40, 34, 48), "Pirate": (58, 54, 56)}


def fiches(base):
    f = os.path.join(ICI, "Hollyquill" if base == "HollyquillCouteau" else base, "fiche_%s.json" % base) if base != "Pirate" else "C:/Users/User/Documents/SixShots/blender/couleurs/Pirate/palettes_pirate.json"
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []


def planche(base):
    F = fiches(base); K = fiches("HollyquillCouteau") if base == "Hollyquill" else []
    W, H = 448, 336; vues = ["jeu", "profil"] + (["dos"] if base == "Pirate" else [])
    n = 1 + len(F); lignes = len(vues) + (1 if K else 0)
    a = np.zeros((56 + lignes * (H + 4) + 60, n * (W + 4), 3), np.float32) + 0.16
    for i in range(n):
        f = F[i - 1] if i else None; x = i * (W + 4)
        nom = f["nom"] if f else base + " (base)"
        past = f["pastille"] if f else PAST0[base]; ide = f["id"] if f else base
        rect(a, x + 10, 14, 24, 24, past)
        lu = [tuple(d["couleur"]) for d in f["unis"].values()] if f else [LUEUR[base]]
        for j, c in enumerate(dict.fromkeys(lu)):
            rect(a, x + 42 + j * 16, 20, 12, 12, c)
        texte(a, nom, x + 52 + 16 * len(dict.fromkeys(lu)), 12, 20)
        for j, v in enumerate(vues):
            poser(a, REN + ide + "_" + v + ".png", x, 56 + j * (H + 4), W, H)
        if K:
            poser(a, REN + (K[i - 1]["id"] + "_Couteau" if i else "HollyquillCouteau") + "_profil.png", x, 56 + 2 * (H + 4), W, H)
        # taille réelle en jeu (petite) sur fond clair et fond sombre
        y = 56 + lignes * (H + 4)
        poser(a, REN + ide + "_jeu.png", x + 6, y, 80, 60, (0.80, 0.84, 0.90)); poser(a, REN + ide + "_jeu.png", x + 90, y, 80, 60, (0.10, 0.10, 0.13))
        if f:
            for j, k in enumerate(("principal", "clair", "sombre", "second")):
                rect(a, x + 190 + j * 30, y + 16, 26, 26, f["effets"][k])
    s = "C:/Users/User/Documents/SixShots/blender/couleurs/Pirate/planche.png"; ecrire(a, s); print(s, a.shape)


def generale(bases_seules=False):
    W, H = (300, 225) if not bases_seules else (330, 248)
    if bases_seules:
        a = np.zeros((6 * (H + 24), 6 * (W + 2), 3), np.float32) + 0.16
        for i, b in enumerate(ORDRE):
            x, y = (i % 3) * 2 * (W + 2), (i // 3) * (H + 24)
            poser(a, REN + b + "_jeu.png", x, y + 24, W, H); poser(a, REN + b + "_profil.png", x + W, y + 24, W, H)
            rect(a, x + 6, y + 3, 18, 18, PAST0[b]); rect(a, x + 28, y + 6, 12, 12, LUEUR[b]); texte(a, b, x + 46, y + 1, 14)
        ecrire(a, os.path.join(ICI, "planche_bases.png")); return
    a = np.zeros((len(ORDRE) * (H + 22), 5 * (W * 2 + 6), 3), np.float32) + 0.16
    for l, b in enumerate(ORDRE):
        F = [None] + fiches(b)
        for i, f in enumerate(F):
            x, y = i * (W * 2 + 6), l * (H + 22); ide = f["id"] if f else b
            for j, v in enumerate(("jeu", "profil")):
                if os.path.exists(REN + ide + "_" + v + ".png"):
                    poser(a, REN + ide + "_" + v + ".png", x + j * W, y + 22, W, H)
            rect(a, x + 6, y + 2, 18, 18, f["pastille"] if f else PAST0[b])
            c = next(iter(f["unis"].values()))["couleur"] if f else LUEUR[b]
            rect(a, x + 28, y + 5, 12, 12, c); texte(a, f["nom"] if f else b + " (base)", x + 46, y, 14)
    ecrire(a, os.path.join(ICI, "planche_generale.png")); print("planche générale", a.shape)


if __name__ == "__main__":
    for x in sys.argv[1:]:
        generale(True) if x == "bases" else generale() if x == "generale" else planche(x)
