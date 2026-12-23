# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- icône du menu QUESTS (512 x 512, fond transparent), 2026-12-23.
Une planchette de shérif : bois, feuille crème, pince dorée, deux lignes cochées en vert et une étoile à gagner en bas.
Caméra, lumière, shader toon, contour ENCRE 12 px et ombre viennent de icones_v2/icones_menu.py (chargé, jamais modifié).
  blender.exe -b --factory-startup -P icone_quetes.py -- <dossier_sortie>
"""
import importlib.util
import os
import sys
import tempfile

ICI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = os.path.abspath(ARGS[0]) if ARGS else ICI
sys.argv = ["blender", "--", SORTIE]                       # icones_menu.py lit son dossier de sortie ici
_sp = importlib.util.spec_from_file_location("icones_menu", os.path.normpath(os.path.join(ICI, "..", "icones_v2", "icones_menu.py")))
menu = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(menu)
ic, mat, prisme, boite, cylindre = menu.ic, menu.mat, menu.prisme, menu.boite, menu.cylindre
ic.TRAVAIL = tempfile.mkdtemp(prefix="sixshot_icone_quetes_")
menu.ECHELLE["menu_quetes"] = 1.04


def rect(l, h, cx=0.0, cy=0.0, r=0.16, n=6):
    """Rectangle aux coins arrondis (points dans l'ordre trigonométrique)."""
    import math
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + sx * (l / 2 - r) + r * math.cos(a), cy + sy * (h / 2 - r) + r * math.sin(a)))
    return pts


def coche(cx, cy, s):
    pts = [(-0.50, 0.02), (-0.30, 0.22), (-0.10, 0.02), (0.36, 0.48), (0.56, 0.28), (-0.10, -0.38)]
    return ic.ccw([(cx + s * x, cy + s * y) for x, y in pts])


def icone(nom):
    ic.scene_neuve()
    m_bois = mat("Bois", (196, 118, 58), ombre=(116, 58, 26), clair=(228, 160, 96), eclat=(255, 226, 184), degrade=0.10)
    m_papier = mat("Papier", (255, 246, 222), ombre=(222, 196, 150), clair=(255, 252, 240), eclat=(255, 255, 255), degrade=0.05)
    m_or = mat("Or", ic.OR, ombre=ic.OR_OMBRE, clair=ic.OR_CLAIR, eclat=ic.OR_ECLAT)
    m_vert = mat("Vert", (72, 204, 100), ombre=(26, 134, 66), clair=(140, 238, 160), eclat=(236, 255, 240))
    m_ligne = mat("Ligne", (150, 138, 128), ombre=(112, 98, 92), degrade=0.0)
    m_trou = mat("Trou", (52, 34, 40), ombre=(34, 22, 30), degrade=0.0)
    with menu.Groupe("Planchette") as g:
        prisme("Bois", rect(2.30, 3.00, r=0.24), 0.0, 0.26, m_bois, biseau=0.07)
        prisme("Papier", rect(1.92, 2.48, cy=-0.12, r=0.08), 0.26, 0.33, m_papier, biseau=0.015)
        prisme("Pince", rect(1.12, 0.50, cy=1.34, r=0.14), 0.26, 0.56, m_or, biseau=0.07)
        cylindre("Anneau", 0.30, 0.24, m_or, n=48, biseau=0.05, loc=(0, 1.62, 0.36))
        cylindre("Trou", 0.13, 0.27, m_trou, n=32, biseau=0.0, loc=(0, 1.62, 0.36))
        for i, y in enumerate((0.60, -0.10)):
            prisme("Coche%d" % i, coche(-0.52, y - 0.03, 0.56), 0.33, 0.50, m_vert, biseau=0.03)
            prisme("Ligne%d" % i, rect(0.86, 0.17, cx=0.38, cy=y, r=0.08), 0.33, 0.39, m_ligne, biseau=0.0)
        ic.etoile_facettes("Etoile", 5, 0.52, 0.24, 0.33, 0.46, 0.17, m_or)
        for o in list(ic.bpy.data.objects):
            if o.name.startswith("Etoile"):
                o.location.y += -0.88
    menu.debout(g.piv)
    menu.terminer(nom, menu.camera_menu((0, 0, 0)), dessus=[lambda c: ic.etincelle(c, 418, 96, 22)])


ic.regler_rendu()
icone("menu_quetes")
print("ICONE menu_quetes OK")
