# -*- coding: utf-8 -*-
"""
Les planches (numpy + OpenImageIO, sans Blender) : python -I -B planche.py <Monarch|BigCatch|LastTrain> | generale | tour <Couteau> <sortie.png>
Lit _cache/rendus/ (rendre.py) et docs/couteaux/couleurs/palettes_couteaux.json. Écrit planches/planche_<couteau>.png et planches/planche_generale.png
"""
import json, os, sys
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.path.join(os.path.dirname(os.path.dirname(ICI)), "couleurs")]
from outils_couleurs import texte, rect, poser, ecrire, lire          # lecture seule : la police et les cases de la mission précédente
import commun_couleurs as Co
JSON = os.path.join(Co.RACINE, "docs", "couteaux", "couleurs", "palettes_couteaux.json")
REN = os.path.join(ICI, "_cache", "rendus")
AFFICHE = {"Monarch": "WINGBEAT", "BigCatch": "BIG CATCH", "LastTrain": "LAST TRAIN"}
PASTILLE0 = {"Monarch": (226, 100, 12), "BigCatch": (108, 138, 76), "LastTrain": (72, 82, 102)}
# (vue, légende)
RANGS = {
    "Monarch": [("taille_soleil", "taille du jeu, soleil"), ("taille_cargo", "taille du jeu, hangar PORT CARGO"), ("taille_gridlock", "taille du jeu, GRIDLOCK"),
                ("gros_soleil", "gros plan, soleil"), ("gros_ombre", "gros plan, ombre"), ("monarque", "ailes ouvertes"), ("roulis", "l'intérieur des ailes"), ("hero", "entier")],
    "BigCatch": [("taille_soleil", "taille du jeu, soleil"), ("taille_cargo", "taille du jeu, hangar PORT CARGO"), ("taille_gridlock", "taille du jeu, GRIDLOCK"),
                 ("gros_soleil", "gros plan, soleil"), ("gros_ombre", "gros plan, ombre"), ("tour", "en rotation"), ("hero", "entier")],
    "LastTrain": [("taille_soleil", "taille du jeu, soleil, 0 kill"), ("taille_cargo", "taille du jeu, PORT CARGO, 0 kill"), ("taille_gridlock", "taille du jeu, GRIDLOCK, 5 kills"),
                  ("gros_soleil", "gros plan, soleil, 3 kills"), ("gros_ombre", "gros plan, ombre, 5 kills"), ("foyer_0", "foyer : 0 kill"), ("foyer_3", "foyer : 3 kills"),
                  ("foyer_5", "foyer : 5 kills"), ("hero", "entier")],
}


def entrees():
    return json.load(open(JSON, encoding="utf-8")) if os.path.exists(JSON) else []


def ident(c, n):
    return c if n == "base" else c + "_" + n


def case(a, f, x, y, w):
    b = lire(f)
    h = int(round(w * b.shape[0] / b.shape[1]))
    if b.shape[1] == w:
        a[y:y + h, x:x + w] = b
    else:
        poser(a, f, x, y, w, h)
    return h


def planche(c, noms, sortie, vues=None):
    W, e = 520, 8
    P = {p["id"]: p for p in entrees()}
    x0, haut = 12, []
    for v, leg in RANGS[c]:
        f = os.path.join(REN, ident(c, noms[-1]), v + ".png")
        if (vues and v not in vues) or not os.path.exists(f):
            continue
        b = lire(f)
        haut.append((v, leg, int(round(W * b.shape[0] / b.shape[1]))))
    a = np.zeros((64 + sum(h + 30 for _, _, h in haut), x0 * 2 + len(noms) * (W + e), 3), np.float32) + 0.13
    for i, n in enumerate(noms):
        x = x0 + i * (W + e)
        p = P.get(ident(c, n))
        rect(a, x, 18, 24, 24, p["pastille"] if p else PASTILLE0[c] if n == "base" else (90, 90, 90))
        texte(a, (p["nom"] if p else AFFICHE[c] + " (base)" if n == "base" else n), x + 36, 14, 20)
        if p:
            for j, k in enumerate(("principal", "clair", "sombre", "second")):
                rect(a, x + W - 120 + j * 28, 20, 24, 20, p["effets"][k])
        y = 60
        for v, leg, h in haut:
            texte(a, leg, x, y + 1, 14, (0.72, 0.74, 0.80))
            f = os.path.join(REN, ident(c, n), v + ".png")
            if os.path.exists(f):
                case(a, f, x, y + 22, W)
            y += h + 30
    ecrire(a, sortie)
    print(sortie, a.shape)


def generale():
    P = entrees()
    W, H = 390, 225
    a = np.zeros((3 * (2 * H + 40) + 190, 5 * (W + 6) + 18, 3), np.float32) + 0.13
    for l, c in enumerate(("Monarch", "BigCatch", "LastTrain")):
        for i, p in enumerate([None] + [p for p in P if p["base"] == c]):
            x, y = 12 + i * (W + 6), 8 + l * (2 * H + 40)
            d = os.path.join(REN, p["id"] if p else c)
            rect(a, x, y + 4, 20, 20, p["pastille"] if p else PASTILLE0[c])
            texte(a, p["nom"] if p else AFFICHE[c] + " (base)", x + 28, y + 2, 20)
            for j, v in enumerate(("taille_soleil", "taille_cargo")):
                b = lire(os.path.join(d, v + ".png"))
                poser(a, os.path.join(d, v + ".png"), x, y + 30 + j * (H + 2), min(W, int(H * b.shape[1] / b.shape[0])), H)
    y = 3 * (2 * H + 40) + 16
    texte(a, "Pastilles de 24 px, sur fond clair et sur fond sombre (base, puis les 4 couleurs)", 12, y, 14)
    for k, fond in enumerate(((214, 222, 234), (26, 26, 32))):
        rect(a, 12, y + 26 + k * 62, 1000, 56, fond)
        x = 30
        for c in ("Monarch", "BigCatch", "LastTrain"):
            for q in [PASTILLE0[c]] + [p["pastille"] for p in P if p["base"] == c]:
                rect(a, x, y + 42 + k * 62, 24, 24, q)
                x += 44
            x += 60
    s = os.path.join(ICI, "planches", "planche_generale.png")
    ecrire(a, s)
    print(s, a.shape)


if __name__ == "__main__":
    A = sys.argv[1:]
    if A[0] == "generale":
        generale()
    else:
        t = A[0] == "tour"
        c = A[1] if t else A[0]
        sys.path.insert(0, os.path.join(ICI, c))
        import palettes as Pa
        planche(c, ["base"] + list(Pa.COULEURS), A[2] if t else os.path.join(ICI, "planches", "planche_%s.png" % c.lower()), A[3].split(",") if len(A) > 3 else None)
