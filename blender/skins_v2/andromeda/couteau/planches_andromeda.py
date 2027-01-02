# -*- coding: utf-8 -*-
"""
ANDROMEDA : LES PLANCHES. bash blender/bundles/lancer_blender.sh <ce fichier> -- couleurs | finale | icones   [<Nom>...]
  icones    (ajouter « seules » pour ne faire que les icônes) couleurs/K_Andromeda_<Nom>_Icone.png (et les vues de jeu des couleurs dans _cache/vues/)
  couleurs  couleurs/PLANCHE_COULEURS.png : les cinq, à la taille du jeu (soleil, ombre), agrandies, et l'icône
  finale    rendus/PLANCHE.png : le couteau d'origine, depuis les images de rendus/
"""
import bpy, os, sys
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import rendre_andromeda as Re, palettes_andromeda as Pa
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NOMS = [a for a in ARGS if a in Pa.COULEURS] or list(Pa.COULEURS)
TITRES = {None: "ANDROMEDA", "RedGiant": "RED GIANT", "Pulsar": "PULSAR", "Stardust": "STARDUST", "Wormhole": "WORMHOLE"}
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


def gris(a):
    """une icône transparente posée sur un fond gris"""
    f = np.array((70, 75, 86), np.float32) / 255
    return f * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]


def poser(P, im, x, y, w=None):
    im = Re.reduire(im, w) if w and w != im.shape[1] else im[..., :3]
    P[y:y + im.shape[0], x:x + im.shape[1]] = im
    return im.shape[0]


if "icones" in ARGS:
    Re.scene()
    for n in NOMS:
        habiller(n)
        Re.ICONE, Re.SORTIE = os.path.join(ICI, "couleurs", "K_Andromeda_%s_Icone.png" % n), os.path.join(CV, n)
        for v in ("icone",) + (() if "seules" in ARGS else VUES_C):
            Re.vue(v, Re.VUES[v])
if "couleurs" in ARGS:
    L, M, H = 420, 24, 1330
    P = np.zeros((H, M + 5 * (L + M), 3), np.float32) + np.array((28, 30, 38), np.float32) / 255
    T = []
    for i, n in enumerate([None] + list(Pa.COULEURS)):
        x, y = M + i * (L + M), 76
        T.append((x, 52, 34, TITRES[n], True))
        d = os.path.join(CV, n) if n else os.path.join(ICI, "rendus")
        ic = os.path.join(ICI, "couleurs", "K_Andromeda_%s_Icone.png" % n) if n else os.path.join(ICI, "Andromeda_Icone.png")
        y += poser(P, gris(Re.lire(ic)), x, y, L) + 12
        for v in ("taille_soleil", "taille_ombre"):
            a = Re.lire(os.path.join(d, v + ".png"))
            y += poser(P, a[60:360, 80:500], x, y) + 12                      # un pixel = un pixel d'écran
        for j, v in enumerate(("ombre", "soleil")):
            a = Re.lire(os.path.join(d, ("lame_" if n else "gros_") + v + ".png"))
            poser(P, a if n else a[30:720, 1020:1530], x + j * (int(L * 0.50) + 6), y, int(L * 0.50) - 6)
    a = Re.ecrire_textes(P.shape[1], H, T)[..., None]
    Re.ecrire(P * (1 - a) + 0.93 * a, os.path.join(ICI, "couleurs", "PLANCHE_COULEURS.png"))
if "finale" in ARGS:
    W, H, M = 1960, 1830, 20
    P = np.zeros((H, W, 3), np.float32) + np.array((28, 30, 38), np.float32) / 255
    T = [(M, 50, 34, "ANDROMEDA : le couteau, à la taille du jeu (1 pixel = 1 pixel d'écran)", True)]
    R = lambda n: Re.lire(os.path.join(ICI, "rendus", n + ".png"))
    for i, (v, t) in enumerate((("classic_soleil", "Classic, soleil"), ("taille_soleil", "Andromeda, soleil"), ("taille_ombre", "Andromeda, ombre"), ("taille_gridlock", "Andromeda, GRIDLOCK"))):
        x = M + i * 485
        poser(P, R(v)[60:360, 30:495], x, 76)
        T.append((x, 402, 22, t, False))
    y = 430
    poser(P, R("hero"), M, y, 950)
    poser(P, R("gros_soleil"), M + 970, y, 950)
    y += 660
    T += [(M, y, 22, "de près", False), (M + 970, y, 22, "la vue du jeu, 3 fois plus fine", False)]
    y += 20
    for i, v in enumerate(("detail_galaxie", "detail_anneau")):
        poser(P, R(v), M + i * 640, y, 620)
    poser(P, R("detail_manche"), M + 1280, y, 640)
    poser(P, R("profil_verso"), M + 1280, y + 310, 310)
    poser(P, gris(Re.lire(os.path.join(ICI, "Andromeda_Icone.png"))), M + 1610, y + 310, 206)
    T += [(M, y + 545, 22, "la galaxie", False), (M + 640, y + 545, 22, "l'anneau, l'orbite et la planète", False), (M + 1280, y + 545, 22, "le manche, l'autre face, l'icône", False)]
    a = Re.ecrire_textes(W, H, T)[..., None]
    P = (P * (1 - a) + 0.93 * a)[:y + 570]
    Re.ecrire(P, os.path.join(ICI, "rendus", "PLANCHE.png"))
