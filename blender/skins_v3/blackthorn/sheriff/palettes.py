# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN : LES PALETTES. Elles viennent du couteau, qui fait foi : ../couteau/matieres_blackthorn.py (BASE) et ../couteau/palettes_blackthorn.py (COULEURS[nom]["peinture"]).
Ici : la lecture de ces deux fichiers, et les teintes que le couteau n'a pas (le laiton des cartouches et du grain de visée).
"""
import os, sys, importlib.util
import numpy as np
COUTEAU = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "couteau"))
LAITON, LAITON_C, AMORCE, PLOMB = (176, 138, 76), (214, 182, 118), (150, 146, 138), (126, 92, 70)


def rgb(c):
    return np.array(c, np.float32) / 255


def lire(fichier, nom):
    """un module du couteau, sous un autre nom (les deux dossiers ont un formes_blackthorn.py), sans rien écrire chez lui"""
    s = importlib.util.spec_from_file_location(nom, os.path.join(COUTEAU, fichier))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


Mt = lire("matieres_blackthorn.py", "matieres_couteau")
_f = sys.modules.pop("formes_blackthorn", None)
Fc = lire("formes_blackthorn.py", "formes_couteau")
if _f is not None:
    sys.modules["formes_blackthorn"] = _f


def palette(nom="Base"):
    p = dict(Mt.BASE)
    if nom != "Base":
        import couleurs_blackthorn as Co
        p.update(Co.peinture(nom))
    return p
