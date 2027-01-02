# -*- coding: utf-8 -*-
"""Une image sur trois fonds du jeu (ciel cyan, sol clair, hangar) : python.exe -I -B fonds.py <sortie.jpg> <taille> image.png ..."""
import sys
import numpy as np
import OpenImageIO as oiio
n = int(sys.argv[2])
R = []
for f in sys.argv[3:]:
    b = oiio.ImageBufAlgo.resize(oiio.ImageBuf(f), roi=oiio.ROI(0, n, 0, n, 0, 1, 0, 4))
    a = np.clip(b.get_pixels(oiio.FLOAT), 0, 1)
    lin = lambda c: np.asarray(c, float) ** 2.2
    L = []
    for fond in ((.05, .87, .91), (.78, .84, .96), (.10, .12, .20)):
        L.append((lin(fond) * (1 - a[..., 3:]) + lin(a[..., :3]) * a[..., 3:]) ** (1 / 2.2))
    R.append(np.concatenate(L, 1))
M = np.ascontiguousarray(np.concatenate(R, 0).astype(np.float32))
s = oiio.ImageSpec(M.shape[1], M.shape[0], 3, oiio.UINT8)
s.attribute("Compression", "jpeg:92")
b = oiio.ImageBuf(s)
b.set_pixels(oiio.ROI(), M)
b.write(sys.argv[1])
