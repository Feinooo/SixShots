# -*- coding: utf-8 -*-
"""ANDROMEDA Sheriff : masque GRIS de lueur des 4 couleurs, même formule que la base (peindre_andromeda_sheriff.py) :
   gris = max(Emissif) / max(Couleur), car Roblox affiche carte de couleur x masque.  python.exe -I -B masques_gris.py"""
import os
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
def lire(f):
    return oiio.ImageBuf(f).get_pixels(oiio.FLOAT)[..., :3]
def gris(b):
    return np.clip(lire(b + "_Emissif.png").max(-1) / np.maximum(lire(b + "_Couleur.png").max(-1), 0.05), 0, 1)
ref = lire(os.path.join(ICI, "..", "Andromeda_Emissif_Gris.png")).max(-1)
g = gris(os.path.join(ICI, "..", "Andromeda"))
print("base : ecart moyen avec la carte livree", round(float(np.abs(g - ref).mean()) * 255, 2), "sur 255 ; moyenne allumee", round(float(ref[ref > 0.02].mean()) * 255, 1))
for c in ("RedGiant", "Pulsar", "Stardust", "Wormhole"):
    b = os.path.join(ICI, "Andromeda_" + c)
    g = gris(b)
    o = oiio.ImageOutput.create(b + "_Emissif_Gris.png")
    o.open(b + "_Emissif_Gris.png", oiio.ImageSpec(g.shape[1], g.shape[0], 1, oiio.UINT8))
    o.write_image(g[..., None].astype(np.float32))
    o.close()
    print(c, g.shape, "moyenne allumee", round(float(g[g > 0.02].mean()) * 255, 1))
