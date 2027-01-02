# -*- coding: utf-8 -*-
"""
ANDROMEDA v3 : LES ICÔNES ET LES VUES DES COULEURS. bash blender/bundles/lancer_blender.sh <ce fichier> -- icones [seules] [<Nom>...]
  couleurs/K_Andromeda_<Nom>_Icone.png, et (sauf « seules ») les vues de jeu des couleurs dans _cache/vues/. Puis, sans Blender : planche_couleurs.py.
"""
import bpy, os, sys
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import rendre_andromeda as Re, palettes_andromeda as Pa
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NOMS = [a for a in ARGS if a in Pa.COULEURS] or list(Pa.COULEURS)
VUES_C = ("taille_soleil", "taille_ombre", "lame_ombre", "lame_soleil")
CV = os.path.join(ICI, "_cache", "vues")


def habiller(nom):
    """les cartes d'une couleur sur le couteau déjà monté"""
    m = bpy.data.materials["Andromeda_PBR"]
    for t in [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]:
        suf = os.path.splitext(os.path.basename(t.image.filepath))[0].split("_")[-1]
        f = os.path.join(ICI, "couleurs", "K_Andromeda_%s_%s.png" % (nom, suf)) if nom else ""
        if not os.path.exists(f):
            f = os.path.join(ICI, "Andromeda_%s.png" % suf)
        cs = t.image.colorspace_settings.name
        t.image = bpy.data.images.load(f, check_existing=True)
        t.image.colorspace_settings.name = cs


if "icones" in ARGS:
    Re.scene()
    for n in NOMS:
        habiller(n)
        Re.ICONE, Re.SORTIE = os.path.join(ICI, "couleurs", "K_Andromeda_%s_Icone.png" % n), os.path.join(CV, n)
        for v in ("icone",) + (() if "seules" in ARGS else VUES_C):
            Re.vue(v, Re.VUES[v])
