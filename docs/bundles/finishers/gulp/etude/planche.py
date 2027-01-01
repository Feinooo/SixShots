# -*- coding: utf-8 -*-
"""
Assemble des images d'étude en une planche.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I planche.py <sortie.jpg> <colonnes> <image[@x0,y0,x1,y1]> ...
(le cadre est donné en parts de l'image)
"""
import sys
import numpy as np
import OpenImageIO as oiio

sortie, n, l = sys.argv[1], int(sys.argv[2]), []
for f in sys.argv[3:]:
    f, _, c = f.partition("@")
    a = oiio.ImageBuf(f).get_pixels(oiio.FLOAT)[..., :3]
    if c:
        h, w = a.shape[:2]
        x0, y0, x1, y1 = (float(v) for v in c.split(","))
        b = a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)].copy()
        k = max(2, h // 130) * 7                     # (l'heure, en haut à gauche, reste)
        b[:k, :k * 3] = a[:k, :k * 3]
        a = b
    l.append(a)
h, w = min(a.shape[0] for a in l), min(a.shape[1] for a in l)
l = [np.pad(a[:h, :w], ((0, 6), (0, 6), (0, 0)), constant_values=1) for a in l]
while len(l) % n:
    l.append(np.ones_like(l[0]))
M = np.ascontiguousarray(np.concatenate([np.concatenate(l[i:i + n], 1) for i in range(0, len(l), n)], 0).astype(np.float32))
s = oiio.ImageSpec(M.shape[1], M.shape[0], 3, oiio.UINT8)
s.attribute("Compression", "jpeg:90")
b = oiio.ImageBuf(s)
b.set_pixels(oiio.ROI(), M)
if not b.write(sortie):
    raise RuntimeError(b.geterror())
print(sortie, M.shape[1], "x", M.shape[0])
