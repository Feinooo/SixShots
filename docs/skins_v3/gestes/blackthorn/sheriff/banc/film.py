# -*- coding: utf-8 -*-
"""Les gestes du Sheriff en film, toutes les images du jeu à 60 par seconde (png pour ffmpeg, hors du dépôt).   python -I -B film.py <dossier> <k> <n> [fond=clair]     (programme k sur n)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from rendu import image, A
from scenes import SCENES, jouer
def suite():
    """(nom, options, évènements, durée) : sortie, inspection, attentes, recharge, puis cinq kills d'affilée"""
    for n in ("sortie", "sortie", "inspection", "attente_a", "attente_b", "recharge"): o, ev, d, *_ = SCENES[n]; yield n, o, ev, d + .1
    for k in range(5): yield "kill_%d" % (k + 1), {"serie": k}, [(0, "tir"), (0, "kill")], 1.0
if __name__ == "__main__":
    dos, k, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fond = ([a[5:] for a in sys.argv[4:] if a.startswith("fond=")] or ["clair"])[0]; j = 0
    for nom, o, ev, d in suite():
        for i in jouer(scene=(o, ev, d), pas=1 / 60):
            if i["t"] < 0: continue
            j += 1
            if j % n == k: A.ecrire(os.path.join(dos, "s_%04d.png" % j), image(i, (0, 0, 1920, 1080), 2, fond))
    print("FAIT", k, j, flush=True)
