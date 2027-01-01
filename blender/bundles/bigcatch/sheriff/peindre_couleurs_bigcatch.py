# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : peint les 4 couleurs dans blender/bundles/bigcatch/couleurs/ : BigCatch_<Couleur>_Couleur.png et _Metal.png (2048). Rugosité et normales : celles de la base.
  python -B peindre_couleurs_bigcatch.py [FireTiger Bobber Bluegill RainbowTrout] [dossier=...]
"""
import os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import palettes_sheriff_bigcatch as Pal, peindre_sheriff_bigcatch as Pe
SORTIE = os.path.join(os.path.dirname(ICI), "couleurs")


def peindre(noms=Pal.COULEURS, dossier=SORTIE):
    os.makedirs(dossier, exist_ok=True)
    E = G = None
    for nom in noms:
        E, G = Pe.peindre(Pal.palette(nom), dossier, "BigCatch_" + nom, E, G, cartes=("Couleur", "Metal"))


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x in Pal.COULEURS]
    peindre(a or Pal.COULEURS, next((x[8:] for x in sys.argv[1:] if x.startswith("dossier=")), SORTIE))
