# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff WINGBEAT : LA PALETTE. Mêmes clés et mêmes chiffres que le couteau (blender/couteaux/couleurs/Monarch/palettes.py, BASE).
Une couleur = un dictionnaire qui ne redonne que ce qui change. Teintes en RVB 0..255 (rgb)."""
import numpy as np


def rgb(*c):
    return np.array(c, np.float32) / 255


BASE = dict(
    # laque du cadre, de la carcasse, du pontet ; use = liseré clair des arêtes ; m = métal
    cadre=rgb(13, 12, 14), cadre_m=0.0, cadre_var=0.12, cadre_use=rgb(92, 86, 88), nerv_use=rgb(86, 70, 62), use_f=0.55,
    # laque du CORPS (carcasse, charnons, chien) : plus claire que le cadre des ailes, sinon elle devient un trou noir dans Roblox (retour du jeu, 2027-01-01)
    laque=rgb(34, 32, 38), laque_m=0.0, laque_use=rgb(112, 106, 116), laque_f=0.80,
    ecaille=rgb(255, 236, 226), ecaille_f=0.018,
    # panneaux : bord, coeur, ombre au pied de la paroi, fibres ; panneau(z) = matière libre ; motif(C, z) = dessin par-dessus
    bord=rgb(222, 82, 2), coeur=rgb(235, 138, 14), pied=rgb(150, 44, 2), fibre=rgb(188, 66, 8), fibre_f=0.40, pan_m=0.0, pan_r=0.60, panneau=None, motif=None,
    points=[rgb(236, 232, 222)], points_b=rgb(176, 168, 158),
    **{"or": rgb(216, 166, 72)}, or_c=rgb(236, 196, 112), or_f=rgb(150, 100, 34), or_j=rgb(235, 184, 78),
    jade=rgb(42, 166, 124), jade_c=rgb(118, 218, 176), jade_f=rgb(18, 104, 80), ocelle_j=None,
    # canon-lame : plat (creux, clair), gravure, bord de gravure, biseau, trait du fil
    plat_d=rgb(130, 137, 148), plat_f=rgb(150, 157, 168), grave=rgb(60, 65, 76), grave_bord=rgb(200, 206, 215), poli=rgb(214, 219, 227),
    fil=rgb(232, 236, 241), filet=rgb(60, 56, 58), acier=rgb(140, 147, 158), plat=None,
    laiton=rgb(206, 158, 74), amorce=rgb(196, 170, 120), plomb=rgb(168, 104, 66),
    # barillet : le jade, sauf si une couleur en décide autrement ; mire = goutte du guidon (None = le coeur des panneaux)
    bar=None, bar_c=None, bar_f=None, mire=None,
    # la carte émissive est un MASQUE GRIS : la teinte vient du jeu (EmissiveTint). Ailes, dos, crosse : une teinte par pièce, donc le jade des ailes et de la crosse n'éclaire pas ; le barillet a la sienne
    lueur_bar=0.40)

# EmissiveTint par pièce, comme dans le jeu : défaut, et le barillet
LUEURS = {"Base": ((235, 118, 20), (60, 196, 140))}

COULEURS = {"Base": {}}


def palette(nom="Base"):
    return dict(BASE, **COULEURS[nom])
