# -*- coding: utf-8 -*-
"""planche_couleurs.png : les 4 couleurs côte à côte avec leur couteau, et la vue du jeu (26 et 66 degrés). De gauche à droite : Morpho, Luna Moth, Glasswing, Peacock.
Python seul, lit rendus/ (pas de noms écrits : l'OpenImageIO de Blender n'a pas FreeType)."""
import os, numpy as np, OpenImageIO as oi
K = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")


def lire(f, l=None):
    b = oi.ImageBuf(K + "/rendus/" + f + ".png")
    if l:
        s = b.spec()
        b = oi.ImageBufAlgo.resize(b, roi=oi.ROI(0, l, 0, round(s.height * l / s.width), 0, 1, 0, s.nchannels))
    return b.get_pixels(oi.FLOAT)[..., :3]


C = []
for c in ("Morpho", "LunaMoth", "Glasswing", "Peacock"):
    col = np.concatenate([lire("paire_" + c), np.concatenate([lire("jeu_%s_%d" % (c, a), 450) for a in (26, 66)], 1)], 0)
    C.append(np.pad(col, ((0, 0), (0, 8 if c != "Peacock" else 0), (0, 0)), constant_values=0.10))
a = np.ascontiguousarray(np.concatenate(C, 1)).astype(np.float32)
s = oi.ImageBuf(oi.ImageSpec(a.shape[1], a.shape[0], 3, oi.UINT8))
s.set_pixels(oi.ROI(), a)
s.write(K + "/planche_couleurs.png")
print(a.shape)
