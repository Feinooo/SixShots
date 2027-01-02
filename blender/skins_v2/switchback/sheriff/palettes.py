# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff SWITCHBACK : LES PALETTES (sRGB 0..255 -> 0..1). La base vient de la photo (docs/skins_v2/DIRECTION_ARTISTIQUE.md §1) ; les 4 couleurs reprennent celles du couteau."""
import numpy as np


def rgb(r, g, b):
    return np.array([r, g, b], np.float32) / 255


def palette(nom="Base"):
    p = dict(
        ti=rgb(90, 102, 106), ti_a=rgb(138, 152, 156), ti_a2=rgb(156, 169, 173), ti_c=rgb(52, 61, 67), ti_m=0.55, ti_r=0.48, ti_af=0.85, ti_am=0.66,
        rain=rgb(38, 46, 52), rain_m=0.45, filet=rgb(118, 131, 136), trou=rgb(38, 45, 50),
        acier=rgb(152, 157, 161), ac_m=0.90, poli=rgb(204, 208, 211), bar=rgb(162, 167, 171),
        plat_f=rgb(156, 160, 164), plat_d=rgb(200, 204, 207), bis_f=rgb(94, 96, 100), bis_c=rgb(150, 153, 157), bis_m=0.60, fil=rgb(222, 224, 226), contre=rgb(214, 217, 220),
        vis=rgb(168, 174, 178), vis_c=rgb(206, 211, 214), vis_m=0.90, creux=rgb(40, 44, 48), goujon=rgb(84, 96, 100), goujon_m=0.55,
        laiton=rgb(198, 164, 104), laiton_c=rgb(232, 206, 154), etui=rgb(208, 176, 114), amorce=rgb(186, 190, 192), plomb=rgb(150, 104, 74),
        cann=rgb(64, 73, 79), mire=rgb(46, 52, 56), bois=None, bois_c=None)
    if nom != "Base":
        import couleurs_switchback as Co
        p.update(Co.PALETTES[nom](p))
    return p
