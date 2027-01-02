# -*- coding: utf-8 -*-
"""ANDROMEDA : un seul passage dans Blender pour tout ce qui en a besoin (la file d'attente est longue).
   bash blender/bundles/lancer_blender.sh <ce fichier> -- [modele] [vues...] [dossier=<sortie>]
   reste : saute les images déjà faites. modele : pièces, FBX, contrôles, fiche.json ; puis les vues de rendre_andromeda.py."""
import os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
import build_andromeda as B
if "modele" in ARGS:
    O = B.monter()
    tri = {n: len(B.GEO[n]["faces"]) for n in B.PIECES}
    print(tri, sum(tri.values()), flush=True)
    B.exporter(O)
    import verifier_andromeda as Ve
    Ve.tout(B, O, tri)
    sys.stdout.flush()
import rendre_andromeda as Re
vues = [k for a in ARGS for k in Re.LOTS.get(a, [a]) if k in Re.VUES]
if "reste" in ARGS:                                # ce qui manque seulement : on reprend après une coupure
    vues = [k for k in vues if not os.path.exists(Re.ICONE if k == "icone" else os.path.join(Re.SORTIE, k + ".png"))]
    print("à faire :", vues, flush=True)
if vues:
    Re.scene()
    for n in vues:
        Re.vue(n, Re.VUES[n])
