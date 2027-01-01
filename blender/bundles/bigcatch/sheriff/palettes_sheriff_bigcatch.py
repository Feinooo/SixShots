# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : LES PALETTES. La base et les 4 couleurs sont CELLES DU COUTEAU (blender/couteaux/couleurs/BigCatch/palettes.py), lues telles quelles :
mêmes clés, mêmes chiffres. Ce qui est propre au Sheriff (un motif dessiné pour sa longueur à lui) est dans motifs_sheriff_bigcatch.PLUS[nom].
"""
import os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
COULEURS_COUTEAU = os.path.normpath(os.path.join(ICI, "..", "..", "..", "couteaux", "couleurs"))
for d in (os.path.join(COULEURS_COUTEAU, "BigCatch"), COULEURS_COUTEAU):
    if d not in sys.path:
        sys.path.append(d)
import palettes as _P
BASE = dict(_P.BASE)
COULEURS = ("FireTiger", "Bobber", "Bluegill", "RainbowTrout")


def palette(nom=None):
    if nom in (None, "", "base", "BigCatch"):
        return dict(BASE)
    import motifs_sheriff_bigcatch as Mo
    return dict(_P.COULEURS[nom], **Mo.PLUS[nom])
