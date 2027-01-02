# -*- coding: utf-8 -*-
"""Réunit les aperçus des 4 couleurs (une rangée par couleur : Sandstorm, Redwood, Snowblind, Night Patrol) :  couleurs.py <dossier de travail> <image.jpg>"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import apercu as A
T, SORTIE = sys.argv[1], sys.argv[2]
R = [np.concatenate([A.lire("%s/c_%s/%s.jpg" % (T, c, q))[..., :3] for q in ("planted", "roped_in")], 1) for c in ("Sandstorm", "Redwood", "Snowblind", "NightPatrol")]
A.ecrire(np.concatenate(R, 0), SORTIE, 88)
