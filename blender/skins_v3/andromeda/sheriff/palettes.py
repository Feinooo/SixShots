# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff ANDROMEDA v3 : LES COULEURS. Tout vient du couteau (../couteau/palettes_andromeda.py fait foi) : on lit, on ne recopie pas."""
import numpy as np
import formes_andromeda as F
NOMS = ("RedGiant", "Pulsar", "Stardust", "Wormhole")


def brute(nom):
    """la palette du couteau telle quelle (RVB 0..255) : c'est elle que le ciel demande"""
    return F.du_couteau("palettes_andromeda").palette(None if nom in (None, "base") else nom)


def palette(nom):
    return {k: np.array(v, np.float32) / 255 for k, v in brute(nom).items() if isinstance(v, tuple)}
