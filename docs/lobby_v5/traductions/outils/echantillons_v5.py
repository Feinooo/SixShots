# -*- coding: utf-8 -*-
"""Textes AFFICHES (tels que le code les assemble) du lobby v5 : le dictionnaire couvre-t-il chacun ?
Usage : python -I echantillons_v5.py [--liv]   (--liv : contre livraison/<langue>.lua ; sinon src/.../<langue>.lua)
Chaque ligne de E = un texte reel, avec des valeurs d'exemple. Afficher seulement les non couverts."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lualib import *
from balayage import *
LIV = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "livraison"))

E = []
def ajouter(source, *textes):
    for t in textes: E.append((source, t))

# --- Boutique / BoutiquePages / Boutique3D / Etat / Inventaire / Vitrine (voir echantillons_donnees.py)
from echantillons_donnees import SAMPLES
for source, textes in SAMPLES:
    ajouter(source, *textes)

if __name__ == "__main__":
    liv = "--liv" in sys.argv
    langs = LANGS if "--all" in sys.argv else ["fr"]
    total = 0
    for c in langs:
        ent = entrees_dico(lire(os.path.join(LIV, c + ".lua"))) if liv else dico(c)
        d = compiler(ent)
        manque = [(s, t) for s, t in E if not couvert(d, t)]
        print("[%s] non couverts : %d / %d" % (c, len(manque), len(E)))
        for s, t in manque: print("   %-22s %r" % (s, t))
        total += len(manque)
    sys.exit(1 if total else 0)
