# -*- coding: utf-8 -*-
"""LA PLANCHE des cinq (base + 4), depuis les rendus de rendre.py : vue de jeu au soleil, à l'ombre, sous GRIDLOCK, gros plan, vitrine, icône.
"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B planche.py <dossier des rendus> [sortie.png]"""
import os, sys
sys.dont_write_bytecode = True
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
sys.path[:0] = [ICI, os.path.join(RACINE, "blender", "couleurs")]
from outils_couleurs import texte, rect, ecrire                    # lecture seule (la police cuite et les cases)
from palettes import FICHES, PASTILLE0

REN = sys.argv[1]
SORTIE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ICI, "planche.png")
COLS = [("base", "base (titane chauffé)", PASTILLE0)] + [(f["cle"], f["court"], f["pastille"]) for f in FICHES]
RANGS = [("taille_soleil", "en jeu, taille réelle, au soleil"), ("taille_ombre", "en jeu, à l'ombre"), ("taille_gridlock", "en jeu, sous le ciel de GRIDLOCK"),
         ("gros_soleil", "la même vue, 3 fois plus près"), ("hero", "en vitrine"), ("icone", "icône (1024, fond transparent)")]
W, E = 520, 8


def image(n, v):
    if v == "icone":
        f = os.path.join(ICI, "K_Quickdraw_%s_Icone.png" % n) if n != "base" else os.path.join(RACINE, "blender", "couteaux", "quickdraw", "Quickdraw_Icone.png")
    else:
        f = os.path.join(REN, n, v + ".png")
    if not os.path.exists(f):
        return None
    b = oiio.ImageBuf(f)
    s = b.spec()
    if v == "hero":                                                  # on serre sur le couteau
        b = oiio.ImageBufAlgo.cut(b, oiio.ROI(int(s.width * 0.17), int(s.width * 0.85), int(s.height * 0.14), int(s.height * 0.82)))
        s = b.spec()
    h = int(round(W * s.height / s.width)) if v != "icone" else W * 3 // 4
    w = W if v != "icone" else h
    if s.width != w or s.height != h:
        b = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, w, 0, h, 0, 1, 0, s.nchannels), filtername="lanczos3")
    p = b.get_pixels(oiio.FLOAT)
    if p.shape[2] == 4:
        fond = np.array((70, 76, 90), np.float32) / 255
        p = p[..., :3] * p[..., 3:] + fond * (1 - p[..., 3:])
    return np.clip(p[..., :3], 0, 1)


hauteurs = [(v, leg, next((im.shape[0] for im in [image(n, v) for n, _, _ in COLS] if im is not None), 0)) for v, leg in RANGS]
hauteurs = [h for h in hauteurs if h[2]]
a = np.zeros((64 + sum(h + 28 for _, _, h in hauteurs), 24 + len(COLS) * (W + E), 3), np.float32) + 0.12
for i, (n, nom, pastille) in enumerate(COLS):
    x = 12 + i * (W + E)
    rect(a, x, 18, 26, 26, pastille)
    texte(a, nom, x + 36, 16, 20)
y = 60
for v, leg, h in hauteurs:
    texte(a, leg, 12, y + 1, 14, (0.75, 0.78, 0.84))
    for i, (n, _, _) in enumerate(COLS):
        im = image(n, v)
        if im is not None:
            x = 12 + i * (W + E) + (W - im.shape[1]) // 2
            a[y + 20:y + 20 + im.shape[0], x:x + im.shape[1]] = im
    y += h + 28
ecrire(a, SORTIE)
print(SORTIE, a.shape)
