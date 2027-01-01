# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff LAST TRAIN : les lumières de chaque couleur. Chiffres du couteau (blender/couteaux/couleurs/LastTrain/palettes.py : TEINTES et feu()), recopiés ici pour Blender.
teinte = EmissiveTint de Corps_Carcasse ; feu = couleur du Neon des trois foyers à 0, 1, 2, 3, 4, 5 kills ; reflet = EmissiveStrength, la même pour toutes."""
REFLET = (0.0, 0.10, 0.20, 0.32, 0.42, 0.55)
TEINTES = {"base": (235, 96, 24), "GoldenSpike": (255, 168, 40), "Snowplow": (40, 150, 255), "Turquoise": (90, 255, 90), "NightOwl": (255, 50, 170)}
FEU = {
    "base": ((70, 16, 6), (124, 30, 10), (168, 46, 12), (204, 70, 16), (224, 98, 22), (235, 128, 34)),
    "GoldenSpike": ((72, 40, 6), (125, 72, 13), (172, 110, 17), (204, 130, 16), (228, 143, 4), (235, 178, 44)),
    "Snowplow": ((8, 32, 74), (20, 60, 129), (20, 101, 171), (20, 120, 204), (2, 134, 228), (70, 180, 235)),
    "Turquoise": ((8, 50, 16), (18, 89, 33), (29, 141, 42), (34, 168, 48), (38, 187, 45), (112, 226, 70)),
    "NightOwl": ((70, 10, 52), (122, 22, 92), (172, 31, 114), (204, 36, 136), (227, 35, 154), (235, 86, 182)),
}


def couleur(prefixe):
    """« LastTrain » -> « base » ; « LastTrain_Snowplow » -> « Snowplow »"""
    return prefixe.split("_", 1)[1] if "_" in prefixe else "base"


def serie(nom):
    return {i: (FEU[nom][i], REFLET[i]) for i in range(6)}
