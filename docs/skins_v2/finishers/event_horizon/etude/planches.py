# -*- coding: utf-8 -*-
"""
Les planches livrées, à partir des scènes de banc.py.
    python.exe -I -B planches.py <dossier des scènes> [1 2 3 4 5 6]
"""
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from apercu import planche  # noqa: E402

if __name__ == "__main__":
    W = sys.argv[1]
    QUOI = sys.argv[2:] or list("123456")
    s = lambda f, L, l=640, decor="clair", M=None, **o: [(os.path.join(W, f + ".json"), t, l, decor, M, o) for t in L]
    EH, MW = (.1, .2, .3, .37, .43, .5, .6, .7, .8, 1.0, 1.1, 1.4), (.3, .6, .9, 1.1, 1.2, 1.4, 1.8, 2.3, 2.63, 3.0, 3.1, 3.3)
    sortie = lambda n: os.path.join(ICI, n + ".jpg")
    if "1" in QUOI:
        planche(s("eh_plein_air", EH) + s("mw_plein_air", MW), sortie("1_ecran_du_tueur"), 4)
    if "2" in QUOI:
        planche(s("eh_loin", (.2, .4, .7, 1.1)) + s("mw_loin", (.6, 1.1, 1.3, 1.6, 2.1, 2.63, 3.05, 3.25)), sortie("2_a_40_studs"), 4)
    if "3" in QUOI:
        planche(s("eh_cote", (.2, .37, .5, .7, .8, 1.05), 1040, M=(.25, .04, .87, .74)) + s("mw_cote", (.6, 1.0, 1.3, 2.0, 2.63, 3.1), 1040, M=(.25, .04, .87, .74)), sortie("3_de_cote"), 3)
    if "4" in QUOI:
        L = []
        for n in ("mur_gauche", "mur_fond", "couloir", "plafond", "glissade", "en_l_air", "quatre"):
            L += s("eh_" + n, (.37, 1.1), 480) + s("mw_" + n, (.7, 2.2, 3.1), 480)
        planche(L, sortie("4_cas_difficiles"), 5)
    if "5" in QUOI:
        L = []
        for d in ("ombre", "nuit"):
            L += s("eh_plein_air", (.37, .7, 1.05), 480, d) + s("mw_plein_air", (.9, 1.3, 2.2), 480, d)
        planche(L, sortie("5_ombre_et_nuit"), 6)
    if "6" in QUOI:
        L = []
        for v in ("RedGiant", "Pulsar", "Stardust", "Wormhole"):
            L += s("eh_plein_air", (.3, .7), 560, variante=v) + s("mw_plein_air", (.9, 2.3), 560, variante=v)
        planche(L, sortie("6_couleurs"), 4)
