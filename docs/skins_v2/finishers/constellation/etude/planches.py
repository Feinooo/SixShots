# -*- coding: utf-8 -*-
"""
Les planches, à partir des JSON écrits par banc.py : python -I -B planches.py <dossier de travail> [1,2,3,4,5]
La 5 (quatre couleurs) demande un dossier par couleur : COULEUR=RedGiant python banc.py <dossier de travail>/RedGiant court, etc.
"""
import os
import sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import rendu as R

PRES, HAUT = (0, -.01, .44), (0, .24, .64)
C12 = "0.03,0.13,0.23,0.33,0.43,0.5,0.6,0.7,0.8,0.9,1.0,1.1,1.2,1.3,1.4,1.5,1.6,1.7"
P24 = "0.07,0.2,0.3,0.37,0.43,0.5,0.8,1.0,1.17,1.37,1.5,1.63,1.8,2.0,2.1,2.2,2.37,2.6,2.8,3.0,3.17,3.33,3.5,3.6"
C6, P8 = "0.2,0.4,0.6,0.9,1.0,1.3", "0.3,0.5,1.5,2.1,2.7,3.1"
PLANCHES = {
    "1_ecran_du_tueur": (6, 480, [("c_plein_air", "suivi", C12, (0, .07, .62)), ("p_plein_air", "suivi", P24, (0, .17, .80))]),
    "2_a_40_studs": (6, 480, [("c_loin", "loin", "0.2,0.4,0.6,0.9,1.0,1.3", None), ("p_loin", "loin", P8 + ",", (0, .06, 1.25))]),
    "3_de_cote": (6, 480, [("c_cote", "cote", C6, (0, -.06, .5)), ("p_cote", "cote", "0.3,0.43,0.5,1.0,1.5,1.8,2.1,2.37,2.6,2.8,3.0,3.17", (0, .05, .75))]),
    "4_cas_difficiles": (6, 400, [("c_" + n, "pres", C6, k) for n, k in (("glissade", PRES), ("en_l_air", (0, .0, .6)), ("trapu", PRES), ("grand", (0, .05, .55)), ("r6", PRES), ("dos", PRES), ("mur_gauche", PRES), ("plafond_bas", (0, .03, .6)))]
                         + [("c_deux_studs", "suivi", C6, None)]
                         + [("p_" + n, "pres", P8, k) for n, k in (("glissade", HAUT), ("trapu", HAUT), ("grand", HAUT), ("r6", HAUT), ("mur_gauche", (0, .15, .7)), ("mur_fond", (0, .15, .7)), ("couloir", (0, .15, .7)), ("plafond_bas", (0, .03, .6)), ("plafond", (0, .1, .6)), ("adversaire_haut", HAUT), ("adversaire", HAUT))]
                         + [("p_deux_studs", "suivi", P8, None)]),
    "5_couleurs": (5, 480, [x for c in ("RedGiant", "Pulsar", "Stardust", "Wormhole") for x in ((c + "/c_plein_air", "pres", "0.9", PRES), (c + "/p_plein_air", "pres", "0.5,1.0,2.1,2.7", (0, .2, .5)))]
                   + [x for d in ("ombre", "nuit") for x in (("c_plein_air", "pres", "0.9", PRES, d), ("p_plein_air", "pres", "0.5,1.0,2.1,2.7", (0, .2, .5), d))]),
}
if __name__ == "__main__":
    import OpenImageIO as o
    base = sys.argv[1]
    veut = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    for nom, (col, w, L) in PLANCHES.items():
        if veut and nom[0] not in veut:
            continue
        T = [(os.path.join(base, x[0] + ".json"), float(t), x[1], w, x[4] if len(x) > 4 else "clair", x[3]) for x in L for t in x[2].split(",") if t]
        a = R.planche(R.serie(T, 8), col)
        b = o.ImageBuf(o.ImageSpec(a.shape[1], a.shape[0], 3, o.UINT8))
        b.set_pixels(o.ROI(), np.clip(a, 0, 1).astype(np.float32))
        b.specmod().attribute("Compression", "jpeg:86")
        b.write(os.path.join(ICI, nom + ".jpg"))
        print(nom, a.shape[1], "x", a.shape[0], os.path.getsize(os.path.join(ICI, nom + ".jpg")) // 1024, "Ko")
