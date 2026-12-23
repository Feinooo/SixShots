# -*- coding: utf-8 -*-
"""Planche de contrôle des textures (fond sombre, moyen, clair ; teintées comme dans le jeu), plus la pièce à 20 et 32 pixels.
python -I planche.py [dossier de sortie]   -> ../effets/rendus/textures.png"""
import os
import sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
import build_textures as bt

lire = lambda n: bt.lire(os.path.join(ICI, n + ".png"))
OR, TURQ, BRUN = (1, .69, .24), (.22, .88, .78), (.52, .38, .28)
N = [("PI_Eclair", (1, .82, .50)), ("PI_Fumee", BRUN), ("PI_Poussiere", OR), ("PI_Onde", OR), ("PI_Lueur", OR), ("PI_Flamme", TURQ), ("PI_Spectre", (.72, .60, .42))]
FONDS = [(.05, .045, .055), (.34, .36, .42), (.74, .78, .85)]
H, G = 256, 12
W = 2 * (H + G) + len(N) * (H + G) + G
out = np.zeros((3 * (H + G) + G, W, 4))
out[..., :3], out[..., 3] = .12, 1


def reduit(im, k):
    n = im.shape[0] // k
    a = im[:n * k, :n * k, 3].reshape(n, k, n, k).mean((1, 3))
    c = (im[:n * k, :n * k, 0] * im[:n * k, :n * k, 3]).reshape(n, k, n, k).mean((1, 3)) / np.maximum(a, 1e-4)
    return np.dstack([c, c, c, a])


def colle(im, x, y, fond, teinte):
    h, w = im.shape[:2]
    a = im[..., 3:]
    out[y:y + h, x:x + w, :3] = np.array(fond) * (1 - a) + im[..., :3] * np.array(teinte) * a


P = lire("PI_Piece")
for r, f in enumerate(FONDS):
    y = G + r * (H + G)
    colle(reduit(P, 4), G, y, f, OR if r else (1, 1, 1))
    out[y:y + H, 2 * G + H:2 * G + 2 * H, :3] = f
    for i in range(32):                                            # la pièce à 32 puis à 20 pixels
        k = 8 if i < 16 else 12
        c = reduit(P[(i % 16) // 4 * 256:(i % 16) // 4 * 256 + 256, i % 4 * 256:i % 4 * 256 + 256], k)
        colle(c, 2 * G + H + 6 + (i % 8) * 31, y + 8 + (i // 8) * 40, f, OR)
    ta = [P[0:256, 0:256], P[0:256, 512:768]]
    for q, im in enumerate(ta):
        colle(reduit(im, 3), 2 * G + H + 40 + q * 95, y + 168, f, OR)
    for i, (n, t) in enumerate(N):
        im = lire(n)
        colle(im if im.shape[0] == 256 else reduit(im, 2), G + (i + 2) * (H + G), y, f, t if r else (1, 1, 1) if n != "PI_Fumee" else t)
bt.png("textures.png", out, sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "..", "effets", "rendus"))
