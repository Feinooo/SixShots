# -*- coding: utf-8 -*-
"""Planche de contrôle des textures (sur fond sombre, moyen et clair, teintées en grenat) -> ../effets/rendus/textures.png
python -I planche.py"""
import sys
sys.dont_write_bytecode = True
import importlib.util
import os
import zlib
import struct
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location("bt", os.path.join(ICI, "build_textures.py"))
bt = importlib.util.module_from_spec(sp)
sp.loader.exec_module(bt)


def lire(nom):
    d = open(os.path.join(ICI, nom), "rb").read()
    w, h = struct.unpack(">II", d[16:24])
    i, z = 8, b""
    while i < len(d):
        n, t = struct.unpack(">I", d[i:i + 4])[0], d[i + 4:i + 8]
        if t == b"IDAT":
            z += d[i + 8:i + 8 + n]
        i += 12 + n
    a = np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1 + w * 4)[:, 1:]    # nos PNG n'ont pas de filtre
    return a.reshape(h, w, 4) / 255.0


N = ["MQ_Eclair", "MQ_Onde", "MQ_Perle", "MQ_Lueur", "MQ_Brume", "MQ_Frisson"]
FONDS = [((.05, .045, .075), (1, 1, 1)), ((.34, .36, .44), (1, .20, .27)), ((.74, .78, .85), (.62, .05, .12))]
sil = lire("MQ_Silhouette.png")
H, G = 256, 12
W = 512 + 6 * (H + G) + 2 * G
out = np.zeros((3 * (H + G) + G, W, 4))
out[..., :3], out[..., 3] = .12, 1


def colle(im, x, y, fond, teinte):
    h, w = im.shape[:2]
    a = im[..., 3:]
    out[y:y + h, x:x + w, :3] = np.array(fond) * (1 - a) + im[..., :3] * np.array(teinte) * a


for r, (f, t) in enumerate(FONDS):
    y = G + r * (H + G)
    s = sil if r != 9 else sil
    demi = sil.reshape(256, 2, 256, 2, 4)
    a = demi[..., 3].mean((1, 3))
    s = np.dstack([np.ones_like(a)] * 3 + [a])
    for q in range(2):                                             # la planche entière, puis à 20 pixels
        if q == 0:
            colle(s, G, y, f, t)
        else:
            out[y:y + H, G + H:G + 512, :3] = f
            al = np.random.default_rng(4)
            for k in range(20):
                c = sil[(k // 2 % 2) * 256:(k // 2 % 2) * 256 + 256, (k % 2) * 256:(k % 2) * 256 + 256, 3]
                n = (10, 8, 5)[k % 3]                              # 25, 32, 51 pixels
                m = c[:256 // n * n, :256 // n * n].reshape(256 // n, n, 256 // n, n).mean((1, 3))
                w = m.shape[0]
                px, py = G + H + 6 + (k % 5) * 49, y + 6 + (k // 5) * 62
                colle(np.dstack([np.ones_like(m)] * 3 + [m]), px, py, f, t)
    for i, n in enumerate(N):
        colle(lire(n + ".png"), 512 + 2 * G + i * (H + G), y, f, t if n != "MQ_Brume" else (1, 1, 1))
bt.ICI = os.path.join(ICI, "..", "effets", "rendus")
bt.png("textures.png", out)
