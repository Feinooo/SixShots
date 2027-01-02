# -*- coding: utf-8 -*-
"""
Assemble les images de etude.py en planches :  python.exe -I -B montage.py <dossier des PNG> <folded | fanned_out>
1_ecran_du_tueur.jpg (une rangée à la vraie taille de l'écran, puis cadrée, puis de nuit), 2_a_40_studs.jpg, 3_de_cote.jpg. La 4 vient de planches.py (voir tout.sh).
"""
import glob
import os
import sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, ICI)
import apercu as A

D, QUI = sys.argv[1], sys.argv[2]
S = os.path.join(ICI, "..", "..", QUI, "etude")


def lot(motif):
    return [A.lire(f)[..., :3] for f in sorted(glob.glob(os.path.join(D, QUI + "_" + motif + "_[0-9]*.png")))]


def moitie(a):
    h, w = a.shape[0] // 2 * 2, a.shape[1] // 2 * 2
    return a[:h, :w].reshape(h // 2, 2, w // 2, 2, 3).mean((1, 3))


for nom, L, col in (("1_ecran_du_tueur", lot("plein_air_tueur") + lot("plein_air_zoom") + lot("plein_air_zoom_nuit"), 4), ("2_a_40_studs", lot("vu_de_loin_loin"), 3), ("3_de_cote", lot("vu_de_cote_cote"), 3)):
    if L:
        if nom.startswith("1"):
            L = [moitie(a) if a.shape[1] > 900 else a for a in L]
        A.ecrire(A.planche(L, col), os.path.join(S, nom + ".jpg"), 88)
        print(nom, len(L))
