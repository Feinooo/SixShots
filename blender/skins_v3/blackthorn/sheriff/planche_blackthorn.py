# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff BLACKTHORN : la planche des cinq couleurs (couleurs/planche.png), depuis couleurs/rendus/ (rendre_blackthorn.py couleurs). python.exe -I -B planche_blackthorn.py
Ligne 1 : Sheriff et couteau, même lumière. Ligne 2 : la vue du jeu agrandie trois fois. Ordre : base, Sandstorm, Redwood, Snowblind, NightPatrol."""
import os
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
V = os.path.join(ICI, "couleurs", "rendus")
NOMS = ["Base", "Sandstorm", "Redwood", "Snowblind", "NightPatrol"]


def lire(f, l):
    b = oiio.ImageBuf(f)
    h = int(round(b.spec().height * l / b.spec().width))
    return oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, l, 0, h)).get_pixels(oiio.FLOAT)[..., :3]


def main(l=560):
    R = []
    for p in ("paire_%s.png", "jeu_%s_x3.png"):
        L = [lire(os.path.join(V, p % n), l) for n in NOMS]
        h = min(a.shape[0] for a in L)
        R.append(np.concatenate([np.pad(a[:h], ((0, 6), (0, 6), (0, 0)), constant_values=0.10) for a in L], 1))
    a = np.ascontiguousarray(np.clip(np.concatenate(R, 0), 0, 1).astype(np.float32))
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    b.write(os.path.join(ICI, "couleurs", "planche.png"))
    print("couleurs/planche.png", a.shape)


if __name__ == "__main__":
    main()
