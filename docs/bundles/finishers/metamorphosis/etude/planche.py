# -*- coding: utf-8 -*-
"""Assemble des images en planche : python.exe -I planche.py <sortie.jpg> <colonnes> <largeur d'une case> image1.png image2.png ..."""
import sys
import numpy as np
import OpenImageIO as oiio
sortie, col, larg, noms = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
cases = []
for n in noms:
    b = oiio.ImageBuf(n)
    s = b.spec()
    r = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, larg, 0, round(larg * s.height / s.width), 0, 1, 0, s.nchannels)) if s.width != larg else b
    cases.append(r.get_pixels(oiio.FLOAT)[..., :3])
h = max(c.shape[0] for c in cases)
lig = -(-len(cases) // col)
im = np.ones((lig * (h + 4) - 4, col * (larg + 4) - 4, 3), np.float32)
for i, c in enumerate(cases):
    y, x = i // col * (h + 4), i % col * (larg + 4)
    im[y:y + c.shape[0], x:x + larg] = c
o = oiio.ImageOutput.create(sortie)
sp = oiio.ImageSpec(im.shape[1], im.shape[0], 3, oiio.UINT8)
sp.attribute("CompressionQuality", 88)
o.open(sortie, sp)
o.write_image(im)
o.close()
print(sortie, im.shape)
