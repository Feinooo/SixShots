# -*- coding: utf-8 -*-
"""
Toutes les planches et le film en un seul lancement de Blender (on n'attend son tour qu'une fois).
    1. python -B -I banc.py <dossier> court          (les scènes *.json)
    2. bash blender/bundles/lancer_blender.sh tout.py -- <dossier> [1,2,3,4,5,film]
Les images vont dans <dossier>/images, les planches et le film dans etude/.
"""
import glob
import os
import runpy
import shutil
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(ICI)
a = sys.argv[sys.argv.index("--") + 1:]
TRAVAIL, QUOI = a[0], a[1].split(",") if len(a) > 1 else ["1", "2", "3", "4", "5", "film"]
IMAGES = os.path.join(TRAVAIL, "images")


def lancer(script, *arguments):
    sys.argv = ["blender", "--"] + [str(x) for x in arguments]
    runpy.run_path(os.path.join(ICI, script), run_name="__main__")


def rendre(nom, largeur, *travaux):
    """-> les images, dans l'ordre des travaux puis du temps"""
    res = []
    for i, w in enumerate(travaux):
        d = os.path.join(IMAGES, "%s_%02d" % (nom, i))
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        lancer("etude.py", d, largeur, os.path.join(TRAVAIL, w))
        res += sorted(glob.glob(os.path.join(d, "*.png")))
    return res


def planche(nom, colonnes, images):
    lancer("montage.py", "planche", os.path.join(ICI, nom), colonnes, *images)


if "1" in QUOI:      # l'écran du tueur, à 14 studs : tel quel, puis cadré sur le billet
    planche("1_ecran_du_tueur.jpg", 3, rendre("1", 800, "plein_air.json:pres:0.2,0.3333,0.5,0.6333,1,1.1,1.2667,1.5667,1.6333,1.7333,1.8333,1.9667"))
    planche("1b_le_billet.jpg", 3, rendre("1b", 800, "plein_air.json:zoom:0.5,0.6333,1,1.1,1.2667,1.3333,1.5333,1.6,1.8333") + rendre("1c", 800, "plein_air.json:gravure:1", "plein_air.json:coin:1.1667,1.4667"))
if "2" in QUOI:
    planche("2_a_40_studs.jpg", 3, rendre("2", 640, "vu_de_loin.json:loin:0.3333,0.5,0.7,1,1.1667,1.2667,1.5667,1.7,1.9"))
if "3" in QUOI:
    planche("3_de_cote.jpg", 3, rendre("3", 800, "vu_de_cote.json:cote:0.3333,0.5,0.6,0.7,1.1667,1.2667,1.5667,1.7,1.9"))
if "4" in QUOI:      # une rangée par cas
    planche("4_cas_difficiles.jpg", 4, rendre("4", 640, *["%s.json:pres:0.5,1,1.2,1.6667" % s for s in ("mur_fond", "mur_droite", "couloir", "plafond", "en_l_air", "pres", "deux_studs")],
                                              "adversaire.json:zoom:0.5,0.7,1,1.2:clair+adv"))
if "5" in QUOI:      # de nuit, puis les quatre couleurs (l'image du billet ; l'encre de la gravure reste celle de base ici)
    im = rendre("5", 800, "plein_air.json:zoom:0.7,1.2667:nuit")
    for c in ("GoldenSpike", "Snowplow", "Turquoise", "NightOwl"):
        os.environ["OW_BILLET"] = os.path.join(MON, "OW_Billet_%s.png" % c)
        im += rendre("5" + c, 800, "plein_air.json:zoom:0.5")
    os.environ.pop("OW_BILLET")
    planche("5_nuit_et_couleurs.jpg", 3, im)
if "film" in QUOI:   # l'oeil du tueur, cadré sur le billet : à vitesse réelle, deux fois, puis trois fois plus lent (15 images par seconde)
    L = rendre("film", 800, "plein_air.json:zoom:" + ",".join("%.4f" % (i / 15) for i in range(35)))
    lancer("montage.py", "film", os.path.join(ICI, "film_one_way_ticket.mp4"), 15, *(L + L + [p for p in L for _ in range(3)]))
print("TOUT EST FAIT")
