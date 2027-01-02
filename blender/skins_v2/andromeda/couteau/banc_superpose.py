# -*- coding: utf-8 -*-
"""ANDROMEDA : la capture du user et notre vue, à la même échelle d'écran (1920 x 1080), puis l'une sur l'autre.
   python.exe -I -B banc_superpose.py <notre vue ecran 1920x1080.png> <sortie.png>     la sortie va dans le dossier PRIVÉ, jamais dans le dépôt."""
import os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import banc_tenue as Ba
c, v = Ba.capture(), Ba.lire(sys.argv[1])
assert "fichiers_prives" in sys.argv[2], "la capture ne sort pas du dossier privé"
z = (slice(560, 960), slice(900, 1560))
a, b = c[z], v[z]
m = 0.5 * a + 0.5 * b
for im in (a, b, m):                                                              # une grille tous les 100 px d'écran
    for x in range(0, 660, 100):
        im[:, x:x + 1] = im[:, x:x + 1] * 0.6 + 0.4
    for y in range(40, 400, 100):
        im[y:y + 1] = im[y:y + 1] * 0.6 + 0.4
Ba.ecrire(np.concatenate([np.concatenate([a, np.ones((400, 8, 3)), b], 1), np.ones((8, 1328, 3)), np.concatenate([m, np.ones((400, 8, 3)), np.zeros((400, 660, 3)) + 0.2], 1)], 0), sys.argv[2])
