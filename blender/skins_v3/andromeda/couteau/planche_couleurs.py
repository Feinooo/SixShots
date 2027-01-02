# -*- coding: utf-8 -*-
"""ANDROMEDA v3 : couleurs/PLANCHE_COULEURS.png, sans Blender (images de rendus/, _cache/vues/ et icônes déjà faites).
   De gauche à droite : origine, Red Giant, Pulsar, Stardust, Wormhole. De haut en bas : icône, taille du jeu au soleil puis à l'ombre (1 pixel = 1 pixel d'écran), la lame agrandie."""
import os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
import OpenImageIO as oiio
L, M = 500, 16


def lire(f):
    return oiio.ImageBuf(f).get_pixels(oiio.FLOAT)


def reduire(a, w):
    h = int(round(a.shape[0] * w / a.shape[1]))
    b = oiio.ImageBuf(np.ascontiguousarray(a[..., :3].astype(np.float32)))
    return oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, w, 0, h, 0, 1, 0, 3)).get_pixels(oiio.FLOAT)


C = []
for n in (None, "RedGiant", "Pulsar", "Stardust", "Wormhole"):
    d = os.path.join(ICI, "_cache", "vues", n) if n else os.path.join(ICI, "rendus")
    i = lire(os.path.join(ICI, "couleurs", "K_Andromeda_%s_Icone.png" % n) if n else os.path.join(ICI, "Andromeda_Icone.png"))
    col = [reduire(i[..., :3] * i[..., 3:] + np.array((70, 75, 86), np.float32) / 255 * (1 - i[..., 3:]), L)]
    col += [lire(os.path.join(d, v + ".png"))[40:350, 60:60 + L, :3] for v in ("taille_soleil", "taille_ombre")]
    if n:
        la = [lire(os.path.join(d, "lame_%s.png" % v))[..., :3] for v in ("soleil", "ombre")]
    else:                                            # la même fenêtre de l'écran, prise dans les vues « gros »
        la = [lire(os.path.join(d, "gros_%s.png" % v))[30:900, 900:1530, :3] for v in ("soleil", "ombre")]
    col.append(np.concatenate([reduire(x, L // 2) for x in la], 1))
    C.append(col)
H = [min(c[k].shape[0] for c in C) for k in range(4)]
P = np.zeros((sum(H) + 5 * M, 5 * L + 6 * M, 3), np.float32) + np.array((28, 30, 38), np.float32) / 255
for a, c in enumerate(C):
    y = M
    for k in range(4):
        P[y:y + H[k], M + a * (L + M):M + a * (L + M) + L] = c[k][:H[k]]
        y += H[k] + M
b = oiio.ImageBuf(np.ascontiguousarray(P))
b.write(os.path.join(ICI, "couleurs", "PLANCHE_COULEURS.png"), oiio.UINT8)
print("PLANCHE_COULEURS.png", P.shape)
