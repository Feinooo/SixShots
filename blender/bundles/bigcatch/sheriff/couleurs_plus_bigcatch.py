# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : LES IMAGES DES 4 COULEURS (vue « couleurs » de rendre_sheriff_bigcatch.py, dans un seul Blender), à côté du couteau de la même couleur.
Écrit dans blender/bundles/bigcatch/couleurs/ : rendus/<Nom>_<vue>.png, rendus/paire_<Nom>.png, BigCatch_<Nom>_Icone.png ; puis la planche des cinq :
  python -I -B couleurs_plus_bigcatch.py planche [dossier=...]      (sans Blender)
"""
import os, sys, json
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
COUL = os.path.join(os.path.dirname(ICI), "couleurs")
NOMS = ("base", "FireTiger", "Bobber", "Bluegill", "RainbowTrout")
TITRES = {"base": "BIG CATCH", "FireTiger": "Fire Tiger", "Bobber": "Bobber", "Bluegill": "Bluegill", "RainbowTrout": "Rainbow Trout"}
RANGS = (("taille_soleil", "taille du jeu, soleil"), ("taille_cargo", "taille du jeu, hangar PORT CARGO"), ("taille_gridlock", "taille du jeu, GRIDLOCK"), ("gros_soleil", "gros plan, soleil"), ("gros_cargo", "gros plan, PORT CARGO"),
         ("gros_gridlock", "gros plan, GRIDLOCK"), ("tete", "la tête"), ("paire", "avec le couteau de la même couleur"))


def couleurs():
    import bpy
    import rendre_sheriff_bigcatch as R, rendus_plus_bigcatch as Plus
    d = COUL if os.path.basename(R.SORTIE) == "rendus" else R.SORTIE
    ren = os.path.join(d, "rendus")
    os.makedirs(ren, exist_ok=True)
    R.SORTIE = ren
    couteau = os.path.join(BL, "couteaux")
    demandees = [n for n in (R.opt("noms") or ",".join(NOMS)).split(",")]
    for nom in demandees:
        m = R.matiere_cartes(R.CARTES if nom == "base" else os.path.join(COUL, "BigCatch_" + nom), "Sheriff_" + nom)
        for o in R.OBJ["arme"].values():
            o.data.materials[0] = m
        k = R.matiere_cartes(os.path.join(couteau, "bigcatch", "BigCatch") if nom == "base" else os.path.join(couteau, "couleurs", "BigCatch", "BigCatch_" + nom), "Couteau_" + nom, os.path.join(couteau, "bigcatch", "BigCatch"))
        for o in R.OBJ["couteau"]:
            o.data.materials[0] = k
        R.montrer()
        for v, lum in (("soleil", "soleil"), ("cargo", "cargo"), ("gridlock", "gridlock")):
            R.jeu("%s_taille_%s" % (nom, v), lum, cadre=(500, 240, 1020, 620), ech=1, n=96)
            R.jeu("%s_gros_%s" % (nom, v), lum, cadre=(600, 330, 920, 564), ech=3, n=96)
        R.studio("%s_tete" % nom, "detail", reduc=0.6, n=128)
        R.paire("paire_" + nom, reduc=0.6)
        if nom == "base" and d == COUL:                    # la grande image de la paire, celle de la livraison
            R.SORTIE = os.path.join(ICI, "rendus")
            R.paire("paire")
            R.SORTIE = ren
        if nom != "base":
            Plus.icone(os.path.join(d, "BigCatch_%s_Icone.png" % nom))
        print("  couleur", nom, flush=True)


def planche(d=COUL):
    sys.path[:0] = [os.path.join(BL, "couleurs")]
    from outils_couleurs import texte, rect, poser, ecrire, lire
    W, e, x0 = 520, 8, 12
    pal = {p["id"]: p for p in json.load(open(os.path.join(COUL, "palettes.json"), encoding="utf-8"))}
    f = lambda n, v: os.path.join(d, "rendus", ("paire_" + n if v == "paire" else n + "_" + v) + ".png")
    L = []
    for v, leg in RANGS:
        if all(os.path.exists(f(n, v)) for n in NOMS):
            b = lire(f("base", v))
            L.append((v, leg, int(round(W * b.shape[0] / b.shape[1]))))
    a = np.zeros((64 + sum(h + 30 for _, _, h in L), 2 * x0 + 5 * (W + e), 3), np.float32) + 0.13
    for i, n in enumerate(NOMS):
        x, p = x0 + i * (W + e), pal.get("BigCatch_" + n)
        c = p["pastille"] if p else (108, 138, 76)
        rect(a, x, 18, 24, 24, c)
        texte(a, TITRES[n], x + 36, 20, 20)
        if p:
            for j, kk in enumerate(("principal", "clair", "sombre", "second")):
                rect(a, x + W - 130 + 32 * j, 18, 26, 24, p["effets"][kk])
        y = 60
        for v, leg, h in L:
            texte(a, leg, x, y + 2, 14, (0.75, 0.75, 0.75))
            poser(a, f(n, v), x, y + 24, W, h)
            y += h + 30
    ecrire(a, os.path.join(d, "planche_bigcatch_sheriff.png"))


if __name__ == "__main__" and "planche" in sys.argv:
    planche(next((x[8:] for x in sys.argv if x.startswith("dossier=")), COUL))
