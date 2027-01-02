# -*- coding: utf-8 -*-
"""ANDROMEDA : Roblox veut un masque GRIS pour la lueur. *_Emissif.png (RVB) -> *_Emissif_Gris.png (1 canal, maximum de R, V, B).
   python.exe -I -B masques_gris.py      (à relancer après chaque peindre_andromeda.py)"""
import os
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
B = [os.path.join(ICI, "Andromeda")] + [os.path.join(ICI, "couleurs", "K_Andromeda_" + n) for n in ("RedGiant", "Pulsar", "Stardust", "Wormhole")]
for b in [b for b in B if os.path.exists(b + "_Emissif.png")]:
    a = oiio.ImageBuf(b + "_Emissif.png").get_pixels(oiio.UINT8)[..., :3]
    g = a.max(-1)
    o = oiio.ImageOutput.create(b + "_Emissif_Gris.png")
    o.open(b + "_Emissif_Gris.png", oiio.ImageSpec(g.shape[1], g.shape[0], 1, oiio.UINT8))
    o.write_image(np.ascontiguousarray(g[..., None]))
    o.close()
    r = oiio.ImageBuf(b + "_Emissif_Gris.png")
    assert r.spec().nchannels == 1 and np.array_equal(r.get_pixels(oiio.UINT8)[..., 0], g)
    print(os.path.basename(b), g.shape, "max", g.max(), "allumé %.1f %%" % (100 * (g > 8).mean()))
