# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- 3 icônes du menu « inviter des amis » (512 x 512, fond transparent), 2026-12-23.
Les symboles 3D viennent de stand_amis.py ; caméra, lumière, shader toon, contour ENCRE 12 px et ombre viennent de
icones_v2/icones_menu.py (chargé, jamais modifié) : même main que les icônes du menu.
  blender.exe -b --factory-startup -P icones_stand.py -- <dossier_sortie>
"""
import bpy
import importlib.util
import os
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = os.path.abspath(ARGS[0]) if ARGS else ICI


def charger(nom, chemin):
    sp = importlib.util.spec_from_file_location(nom, chemin)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


sys.argv = ["blender", "--", SORTIE]                       # icones_menu.py lit son dossier de sortie ici
menu = charger("icones_menu", os.path.normpath(os.path.join(ICI, "..", "icones_v2", "icones_menu.py")))
ic = menu.ic
ic.TRAVAIL = tempfile.mkdtemp(prefix="sixshot_icones_stand_")
stand = charger("stand_amis_formes", os.path.join(ICI, "stand_amis.py"))
stand.FIN = 2

menu.ECHELLE.update(icone_amis=1.10, icone_pouce=1.0, icone_etoile=1.02)
# lacet ajouté : le bonhomme et le pouce restent lisibles de trois quarts
LACET = {"icone_amis": 32, "icone_pouce": 22, "icone_etoile": 26}


def matieres():
    m = ic.mat
    return {
        "Bleu": lambda: m("Bleu", (52, 132, 255), ombre=(24, 74, 196), clair=(108, 174, 255), eclat=(226, 242, 255)),
        "Cyan": lambda: m("Cyan", (98, 206, 255), ombre=(38, 140, 212), clair=(164, 230, 255), eclat=(240, 252, 255)),
        "Plus": lambda: m("Plus", (72, 214, 106), ombre=(30, 152, 76), clair=(146, 240, 160), eclat=(236, 255, 240), seuils={"O0": 0.52, "O1": 0.57}),
        "Vert": lambda: m("Vert", (72, 210, 108), ombre=(28, 146, 76), clair=(140, 238, 160), eclat=(236, 255, 240), seuils={"O0": 0.60, "O1": 0.65}),
        "Manchette": lambda: m("Manchette", (46, 126, 236), ombre=(24, 70, 170), clair=(104, 170, 255), eclat=(226, 242, 255)),
        "Etoile": lambda: m("Etoile", ic.OR, ombre=ic.OR_OMBRE, clair=ic.OR_CLAIR, eclat=ic.OR_ECLAT, degrade=0.06, seuils={"O0": 0.56, "O1": 0.61}),
    }


def icone(nom, piece):
    ic.scene_neuve()
    ic._cache_piece.clear()
    mats, faites = matieres(), {}
    with menu.Groupe(nom) as g:
        for i, (p, bm, zone) in enumerate(stand.symboles()):
            if p != piece:
                bm.free()
                continue
            if zone not in faites:
                faites[zone] = mats[zone]()
            ic.objet("%s_%d" % (zone, i), bm, faites[zone], angle=62)
    menu.orienter(g.piv)
    g.piv.rotation_euler.z += menu.R(LACET[nom])
    menu.terminer(nom, menu.camera_menu((0, 0, 0)))


ic.regler_rendu()
for nom, piece in (("icone_amis", "Symbole_Amis"), ("icone_pouce", "Symbole_Pouce"), ("icone_etoile", "Symbole_Etoile")):
    icone(nom, piece)
    print("ICONE", nom, "OK")
