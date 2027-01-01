# -*- coding: utf-8 -*-
"""
SIX SHOTS, vitrine des BUNDLES : les 4 images de présentation (WINGBEAT, BIG CATCH, LAST TRAIN, et l'affiche des six armes), 2560 x 1440, sans texte.

Lancer (TOUJOURS par la file d'attente, en tâche de fond) :
  bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh C:/Users/User/Documents/SixShots/blender/bundles/vitrine/rendre_bundles.py -- [images...] [options]
  images   : wingbeat bigcatch lasttrain affiche        (rien = les quatre)
  essai    : 640 x 360, peu d'échantillons, dans _cache (rien n'est remplacé)
  retouche : ne refait que les fonds peints et les couleurs, à partir des rendus bruts gardés dans _cache
  refaire=<bouts de noms séparés par des virgules> : avec retouche, rend quand même ces images brutes-là
  ech=<échantillons>   large=<largeur en px>   dossier=<sortie>
Rien n'est modifié dans les dossiers des armes : les .blend et les cartes livrés sont seulement lus.
Les outils et les mondes viennent de la vitrine des couteaux (blender/couteaux/vitrine), importés.
"""
import sys, os, math, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
TRAVAIL = os.path.join(ICI, "_cache")
if "--" not in sys.argv:
    sys.argv.append("--")
if not any(a.startswith("travail=") for a in sys.argv):
    sys.argv.append("travail=" + TRAVAIL)                              # la vitrine des couteaux lit les mêmes options que nous
import bpy
import numpy as np
from mathutils import Vector, Matrix
import outils_bundles as B
from outils_bundles import O, autour, reflet, poser_s, sheriff
import rendre_vitrine as V
from outils_vitrine import lin, carte, carte_reflet, pas, grille, flou, bruit
from rendre_vitrine import W, H, ECH, ESSAI, RETOUCHE, OPT, ARGS, A, L, plats, cacher

SORTIE = OPT.get("dossier", TRAVAIL if ESSAI else os.path.normpath(os.path.join(B.BUN, "..", "..", "..", "SixShots_fichiers_prives", "captures_bundles", "vitrine")))
REFAIRE = [x for x in OPT.get("refaire", "").split(",") if x]
JOUR, OR_, LUNE, AMBRE, CYAN = (1, 0.96, 0.90), (1, 0.62, 0.22), (0.62, 0.80, 1.0), (1, 0.50, 0.14), (0.45, 0.95, 1.0)
D = dict


def brut(nom, faire=None):
    """rend l'image brute « nom » (ou la relit, en mode retouche)"""
    f = os.path.join(TRAVAIL, "%s_%d.exr" % (nom, W))
    if RETOUCHE and os.path.exists(f) and not any(x in nom for x in REFAIRE):
        return O.lire_exr(f)
    if faire:
        faire()
    return O.tirer(f)


# ================================================================== LES SIX ARMES : matières, pièces, lumières propres
JADE = [v * .5 for v in lin((60, 196, 140))]
AILE = [v * 1.5 for v in lin((244, 92, 2))]
REGLAGES = {"wingbeat": D(poli=0.52, vernis=0.9, acier=0.95, onde=0.03, satur=1.08, brillant=0.15), "bigcatch": D(poli=0.50, vernis=1.0, acier=1.08, onde=0.03, satur=1.16, brillant=0.3),
            "lasttrain": D(poli=0.50, vernis=0.55, acier=0.92, onde=0.02, satur=1.10, brillant=0.4),
            "wingbeat_s": D(poli=0.55, vernis=0.9, acier=0.98, onde=0.015, satur=1.08, brillant=0.15), "bigcatch_s": D(poli=0.55, vernis=1.0, acier=1.08, onde=0.012, satur=1.16, brillant=0.3),
            "lasttrain_s": D(poli=0.55, vernis=0.55, acier=1.0, onde=0.012, satur=1.10, brillant=0.4)}
FEU = 6.0


def prendre_s(k, **pose):
    """le Sheriff, habillé et articulé"""
    lu = {"wingbeat": {"*": [v * 1.15 for v in lin((244, 92, 2))], "Barillet": [v * 0.45 for v in lin((60, 196, 140))]}, "lasttrain": {"Corps_Carcasse": [v * 1.3 for v in lin((235, 96, 24))]}}.get(k)
    au = {"wingbeat": lambda: {"Barillet_Point": V.pbr("Point", lin((235, 184, 78)), 0.9, 0.22)}, "lasttrain": lambda: {"Lueur": O.feu(FEU)}}.get(k, lambda: None)()
    return sheriff(k, O.matiere(k + "_s", **REGLAGES[k + "_s"]), pose, lu, au)


def prendre_c(k, art=None):
    """le couteau, habillé et articulé"""
    lu = {"wingbeat": {"*": AILE, "Corps_JadeA": JADE, "Corps_JadeB": JADE}, "lasttrain": {"Corps_Chassis": [v * 1.3 for v in lin((235, 96, 24))]}}.get(k)
    return O.couteau(k, O.matiere(k, **REGLAGES[k]), art, O.feu(FEU) if k == "lasttrain" else None, lu)


def contours(P, g, d, h, fg=26, fd=24, fh=12):
    """contre-jours : gauche, droite, dessus (couleurs g, d, h)"""
    autour("ContreG", P, (-5.5, 3.5, 1.2), 1.6, 6, g, fg)
    autour("ContreD", P, (5.5, 3.2, 0.8), 1.5, 6, d, fd)
    autour("Dessus", P, (0, 1.8, 5.8), 8, 2.4, h, fh)


def lum_wingbeat_s(P, M, g=OR_, d=(0.75, 1.0, 0.45), h=(1, 0.86, 0.55)):
    s = math.sin
    c = math.cos
    f = lambda a: (c(math.radians(a)), 0, s(math.radians(a)))
    corps = ["Corps_Carcasse", "Corps_Crosse"]
    reflet("SFlanc", P, M, (0.15, 0.0, 0.35), f(4), 6, 5.0, 2.6, JOUR, 1.5, corps, pente=(0.35, 1.0), doux=(0.45, 0.5))
    reflet("SEpaule", P, M, (0.1, 0.0, 0.6), f(50), 5, 6.0, 0.55, JOUR, 2.6, ["Corps_Carcasse", "Chien"], doux=(0.25, 0.5))
    reflet("SCanonH", P, M, (0.1, -1.7, 0.55), f(38), 5, 5.0, 0.9, JOUR, 6.5, ["Corps_Canon", "Grue", "Detente"], doux=(0.3, 0.45))
    reflet("SCanonF", P, M, (0.1, -1.7, 0.50), f(-2), 5, 4.0, 2.2, JOUR, 1.6, ["Corps_Canon"], doux=(0.4, 0.4), pente=(1.0, 0.3))
    reflet("SJade", P, M, (0.2, -0.16, 0.5), f(34), 5, 3.0, 0.8, JOUR, 5.0, ["Barillet"], doux=(0.3, 0.45))
    reflet("SJadeB", P, M, (0.2, -0.16, 0.3), f(-30), 5, 3.0, 1.0, (0.6, 1.0, 0.7), 1.2, ["Barillet"], doux=(0.3, 0.45))
    autour("SOr", P, (1.5, -6, 2.0), 7, 6, JOUR, 3.0, ["Barillet_Point", "Barillet_Cart", "Chien"], diffus=False)
    autour("SCle", P, (-1.5, -6, 3.0), 4, 3, JOUR, 17, reflet=False)
    autour("SCleR", P, (-3.5, -5, 5.0), 3.5, 2, JOUR, 9, sauf=["Voilure", "Corps_Carcasse"], diffus=False)
    autour("ContreG", P, (-5.5, 3.5, 1.2), 1.6, 6, g, 24)
    autour("ContreD", P, (5.5, 3.2, 0.8), 1.5, 6, d, 20)
    autour("Dessus", P, (0, 1.8, 5.8), 8, 2.4, h, 11, sauf=["Voilure", "Corps_Carcasse"])
    autour("DessusAiles", P, (0, 1.8, 5.8), 8, 2.4, h, 5, ["Voilure", "Corps_Carcasse"])


def lum_wingbeat_c(P, M, g=OR_, d=(0.75, 1.0, 0.45), h=(1, 0.86, 0.55), axe=(1, 0, 0)):
    La, MA, MB = plats(P, "Teinte_Lame", dit=False), plats(P, "Corps_MancheA", dit=False), plats(P, "Corps_MancheB", dit=False)
    lame = lambda *a, **k: O.lier(carte_reflet(*a, axe=axe, diffus=False, **k), P, ["Teinte_Lame", "Corps_Talon"])
    lame("Lame0", La[0], 5, 3.0, 4.0, JOUR, 3.6, dec=(-0.6, 0), doux=(0.5, 0.3), rot=16)
    lame("Lame1", La[1], 5, 2.6, 1.8, JOUR, 4.2, dec=(0.6, 0), doux=(0.5, 0.4))
    if len(La) > 2:
        lame("Lame2", La[2], 5, 2.6, 1.6, JOUR, 3.2, dec=(-0.4, 0), doux=(0.5, 0.4))
    O.lier(carte_reflet("Ailes", MA[0], 6, 0.5, 5, JOUR, 3.0, dec=(0.4, 0), doux=(0.25, 0.3), rot=-30, diffus=False), P, ["Corps_MancheA"])
    O.lier(carte_reflet("AilesB", MB[0], 6, 0.5, 5, JOUR, 3.0, dec=(-0.2, 0), doux=(0.25, 0.3), rot=-30, diffus=False), P, ["Corps_MancheB"])
    autour("Pivots", P, (1.5, -6, -1.0), 9, 7, JOUR, 4.0, ["Corps_Pivot", "Corps_Vis"], diffus=False)
    autour("CCle", P, (-1.5, -6, 2.5), 4, 3, JOUR, 16, reflet=False)
    autour("CCleR", P, (-3.0, -6, 5), 4, 3, JOUR, 9, diffus=False)
    contours(P, g, d, h, 24, 20, 9)


def lum_bigcatch_s(P, M, g=CYAN, d=(1, 0.62, 0.30), h=(0.7, 1.0, 0.95)):
    f = lambda a: (math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
    peint = ["Corps_Poisson", "Machoire", "Corps_Carcasse", "Corps_Crosse", "Nageoire", "Oeil"]
    reflet("SDos", P, M, (0.1, -1.0, 0.6), f(48), 5, 7.0, 0.8, JOUR, 7.0, peint, doux=(0.2, 0.5))
    reflet("SVentre", P, M, (0.1, -1.0, 0.3), f(-32), 5, 6.0, 1.2, CYAN, 1.6, peint, doux=(0.3, 0.5))
    reflet("SAcierH", P, M, (0.1, -1.0, 0.5), f(36), 5, 7.0, 1.0, JOUR, 6.0, ["Corps_Canon", "Barillet", "Chien", "Grue", "Detente"], doux=(0.25, 0.5))
    reflet("SAcierF", P, M, (0.1, -0.5, 0.45), f(0), 5, 6.0, 2.0, JOUR, 1.7, ["Corps_Canon", "Barillet", "Grue", "Corps_Carcasse"], doux=(0.3, 0.45), pente=(1.0, 0.45))
    autour("SOr", P, (2.5, -6, 2.5), 5, 5, JOUR, 3.5, ["Corps_Carcasse", "Corps_Crosse"], diffus=False)
    autour("SCle", P, (-2.0, -6, 3.5), 4, 3, JOUR, 25, reflet=False)
    autour("SBouche", P, (-5.0, -5, 1.5), 2.5, 2.5, JOUR, 6, ["Corps_Canon", "Machoire", "Corps_Poisson", "Oeil"], diffus=False)
    contours(P, g, d, h, 26, 26, 16)
    autour("Dessous", P, (-1.0, 3.0, -5), 8, 2.0, CYAN, 20)


def lum_bigcatch_c(P, M, g=CYAN, d=(1, 0.62, 0.30), h=(0.7, 1.0, 0.95), axe=(1, 0, 0)):
    La = plats(P, "Teinte_Lame", dit=False)
    for i, (l_, h_, c, fo, de, ro) in enumerate(((3.4, 2.4, JOUR, 2.9, -0.5, 20), (2.6, 1.8, JOUR, 2.4, 0.7, -15), (2.6, 1.6, CYAN, 3.6, 0, 0))):
        if i < len(La):
            O.lier(carte_reflet("Lame%d" % i, La[i], 5, l_, h_, c, fo, dec=(de, 0), axe=axe, doux=(0.5, 0.4), rot=ro, diffus=False), P, ["Teinte_Lame"])
    autour("CCle", P, (-2.0, -6, 3.5), 4, 3, JOUR, 24, reflet=False)
    autour("CCleR", P, (-2.5, -5, 5.5), 3.0, 1.4, JOUR, 13, diffus=False)
    autour("AnneauR", P, (3.5, -5, 3.5), 1.4, 4, JOUR, 20, sauf=["Teinte_Lame"], diffus=False)
    autour("Anneau", P, (1.5, -7, -1.0), 10, 8, JOUR, 2.2, ["Corps_Anneau", "Corps_Virole", "Corps_Bavette"], diffus=False)
    contours(P, g, d, h, 26, 26, 15)
    autour("Dessous", P, (-1.0, 3.0, -5), 8, 2.0, CYAN, 22)


def lum_lasttrain_s(P, M, g=LUNE, d=AMBRE, h=LUNE):
    f = lambda a: (math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
    blanc = (1, 0.97, 0.92)
    reflet("SChaudH", P, M, (0.1, -1.1, 0.55), f(40), 5, 7.0, 0.8, (0.85, 0.92, 1.0), 6.5, sauf=["Corps_Crosse", "Lueur"], doux=(0.2, 0.5))
    reflet("SFlanc", P, M, (0.15, -0.9, 0.5), f(2), 6, 7.0, 2.4, blanc, 2.8, sauf=["Lueur"], doux=(0.35, 0.5), pente=(1.0, 0.55))
    reflet("SBas", P, M, (0.1, -1.1, 0.3), f(-40), 5, 6.0, 1.0, AMBRE, 2.2, sauf=["Lueur"], doux=(0.3, 0.5))
    reflet("SFace", P, M, (0.0, -2.05, 0.5), (0.15, -1, 0.1), 5, 3.5, 3.0, blanc, 2.4, ["Corps_Canon", "Corps_Cheminee"], doux=(0.45, 0.45))
    reflet("SRail", P, M, (0.0, -1.0, 0.7), (0.25, 0, 1), 5, 6.0, 1.2, LUNE, 5.0, ["Corps_Carcasse", "Corps_Canon"], doux=(0.3, 0.4))
    reflet("SBarillet", P, M, (0.2, -0.16, 0.5), f(28), 5, 3.0, 0.9, blanc, 5.0, ["Barillet"], doux=(0.3, 0.5))
    autour("SBarilletD", P, (0.5, -6, 1.0), 4, 3, blanc, 26, ["Barillet"], reflet=False)
    autour("SCle", P, (-1.5, -6, 3.0), 4, 3, blanc, 17, reflet=False)
    autour("SCheminee", P, (-4.0, -5, 3.0), 2.0, 3, blanc, 9, ["Corps_Cheminee", "Corps_Canon", "Chien", "Bielle", "Coulisse"], diffus=False)
    contours(P, g, d, h, 26, 32, 13)


def lum_lasttrain_c(P, M, g=LUNE, d=AMBRE, h=LUNE, axe=(1, 0, 0)):
    La = plats(P, "Teinte_Lame", dit=False)
    blanc = (1, 0.97, 0.92)
    lame = lambda *a, **k: O.lier(carte_reflet(*a, axe=axe, diffus=False, **k), P, ["Teinte_Lame"])
    lame("Lame0", La[0], 5, 3.6, 3.0, (0.80, 0.90, 1.0), 2.4, dec=(-0.7, 0), doux=(0.5, 0.4), rot=20)
    lame("Fil", La[1], 4, 4.4, 2.4, (0.85, 0.93, 1.0), 2.1, dec=(0.5, 0), doux=(0.5, 0.3), pente=(0.5, 1.1))
    if len(La) > 2:
        lame("RailC", La[2], 5, 4.0, 1.4, LUNE, 5, doux=(0.35, 0.4))
    autour("CCle", P, (-1.0, -6, 2.5), 4, 3, blanc, 15, reflet=False)
    autour("CCleR", P, (-3.5, -5, 4.5), 3.0, 1.6, blanc, 11, diffus=False)
    contours(P, g, d, h, 24, 32, 12)


# ================================================================== LES MONDES
def fond_foret(cam, nom, clairiere=(-0.02, 0.10), graine=5):
    """le sous-bois d'hier : toile de lumière, vrai feuillage, tout flou ; les armes sont cachées"""
    w2, h2 = 1280, 720
    X, Y = grille(w2, h2)
    r = np.hypot((X - clairiere[0]) / 0.42, (Y - clairiere[1]) / 0.30)
    toile = L(4, 20, 14) + L(255, 226, 160) * 1.5 * np.exp(-(r * 3.6) ** 2)[..., None] + L(255, 178, 58) * 0.42 * np.exp(-(r * 1.8) ** 2)[..., None] + (L(30, 112, 70) * 0.7) * np.exp(-(r * 0.8) ** 2)[..., None]
    toile = toile * (0.75 + 0.5 * bruit(w2, h2, 9, 3)[..., None])

    def faire():
        cacher(O.S.collection.objects)
        O.S.render.film_transparent = False
        V.fond_image("Toile", toile.astype(np.float32), 40)
        rng = np.random.default_rng(graine)
        f = cam.data.lens / 36
        ms = [V.lumiere_pure("Eclat%d" % i, c, k) for i, (c, k) in enumerate((((1, 0.74, 0.28), 13), ((0.62, 1, 0.35), 5), ((1, 0.52, 0.14), 10)))]
        for i in range(17):
            u, v = rng.normal(clairiere[0], 0.32), rng.normal(0.07, 0.15)
            d = rng.uniform(16, 34)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=rng.uniform(0.03, 0.075) * d / 24, location=(cam.location.x + u * d / f, cam.location.y + d, cam.location.z + v * d / f))
            o = bpy.context.object
            o.data.materials.append(ms[rng.integers(3)])
            o.visible_diffuse = o.visible_glossy = False
        V.foret(cam)
        s = bpy.data.lights.new("Soleil", "SUN")
        s.energy, s.angle, s.color = 5.0, 0.05, (1, 0.84, 0.50)
        so = bpy.data.objects.new("Soleil", s)
        O.S.collection.objects.link(so)
        so.rotation_euler = (math.radians(-62), math.radians(12), 0)
        q = cam.data.dof
        q.use_dof, q.focus_distance, q.aperture_fstop, q.aperture_blades = True, 6.0, 0.24 * cam.data.lens / 58, 0
        O.S.cycles.samples = max(ECH, 128)
    return brut(nom, faire)[..., :3]


def rayons(centre, sens, larg, portee, net=(0.44, 0.66), graine=14, n=900, debut=(0.02, 0.12)):
    """rayons de soleil qui partent d'un point : sens = direction (radians, 0 = la droite), larg = ouverture ; rend une carte 0..1"""
    X, Y = grille(W, H)
    ang = np.arctan2(Y - centre[1], X - centre[0])
    s = flou(np.random.default_rng(graine).random((1, n)).astype(np.float32), 5.0, 0.01)[0]
    s[-60:] = s[-60:] + (s[0] - s[-1]) * np.linspace(0, 1, 60)
    k = np.interp(ang.ravel(), np.linspace(-math.pi, math.pi, n), s).reshape(H, W)
    d = np.hypot(X - centre[0], Y - centre[1])
    e = np.abs((ang - sens + math.pi) % (2 * math.pi) - math.pi)
    return flou((pas(k, *net) * pas(d, *debut) * np.exp(-d / portee) * np.exp(-(e / larg) ** 2)).astype(np.float32), W * 0.003)[..., None]


def papillons(cam, S, liste):
    """de vrais monarques, faits avec les ailes de l'arme : liste de (x, y en fraction de largeur, distance, envergure, ouverture des ailes, cap, roulis, tangage)"""
    ailes = {o.name.split(".")[0]: o for o in S if o.name.startswith("Voilure")}
    K = B.K
    corps = V.pbr("CorpsPapillon", (0.006, 0.005, 0.007), 0, 0.5)
    f = cam.data.lens / 36
    R = []
    c0 = Vector((0, -0.131 * K, 0.073 * K))
    for x, y, d, t, a, cap, rl, tg in liste:
        p = Vector((cam.location.x + x * d / f, cam.location.y + d, cam.location.z + y * d / f))
        e = t * d / f / 1.9                                            # envergure voulue, en fraction de largeur
        rot = lambda g, ax: Matrix.Rotation(math.radians(g), 4, ax)
        M = Matrix.Translation(p) @ rot(-rl, "Y") @ rot(tg, "X") @ rot(cap, "Z") @ Matrix.Scale(e, 4)
        for n, o in ailes.items():
            s = 1 if "_G_" in n else -1
            q = o.copy()
            O.S.collection.objects.link(q)
            h = Vector((s * 0.0105 * K, -0.131 * K, 0.073 * K))
            av = n.endswith("1")
            etire = Matrix.Translation((s * 0.05, -0.10 if av else 0.06, 0)) @ Matrix.Rotation(math.radians(-s * (a - 90)), 4, "Y") @ Matrix.Rotation(math.radians(s * (38 if av else -24)), 4, "Z") \
                @ Matrix.Rotation(math.radians(-s * 90), 4, "Y") @ Matrix.Diagonal((1, 1.12 if av else 0.95, 1.55 if av else 1.45, 1)) @ Matrix.Translation(-h)
            q.matrix_world = M @ etire
            R.append(q)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1)
        q = bpy.context.object
        q.data.materials.append(corps)
        q.matrix_world = M @ Matrix.Translation((0, 0.02, 0)) @ Matrix.Diagonal((0.07, 0.50, 0.07, 1))
        R.append(q)
    return R


def feuillage(cam, nb, graine, bord, d0=9, d1=22, t0=0.55, t1=1.05):
    """de vraies feuilles, derrière les armes : bord(x, y) = la chance d'en trouver une à cet endroit de l'image"""
    rng = np.random.default_rng(graine)
    F = [V.feuille("Feuille%d" % i, 1, w, p, q) for i, (w, p, q) in enumerate(((0.42, 0.2, 0.25), (0.34, 0.35, 0.1), (0.5, 0.12, 0.4)))]
    M = [V.matiere_feuille("Vert%d" % i, q, t) for i, (q, t) in enumerate((((0.022, 0.10, 0.020), 0.65), ((0.06, 0.17, 0.016), 0.75), ((0.008, 0.040, 0.022), 0.45)))]
    f, R = cam.data.lens / 36, []
    while len(R) < nb:
        u, v = rng.uniform(-0.60, 0.60), rng.uniform(-0.36, 0.36)
        k = bord(u, v)
        if k < 0.30 or rng.random() > k:                               # une feuille seule au milieu du ciel a l'air collée
            continue
        d = rng.uniform(d0, d1)
        o = bpy.data.objects.new("F", F[rng.integers(3)].copy())
        O.S.collection.objects.link(o)
        o.location = cam.location + Vector((u * d / f, d, v * d / f))
        o.rotation_euler = (rng.uniform(-0.9, 0.9), rng.uniform(-0.7, 0.7), rng.uniform(0, 6.3))
        o.scale = (rng.uniform(t0, t1) * d / 14 * 70 / cam.data.lens,) * 3
        o.data.materials.append(M[rng.choice([0, 1, 2], p=[0.46, 0.32, 0.22])])
        R.append(o)
    return R


def soleil(energie, coul, rx, ry, angle=0.05):
    s = bpy.data.lights.new("Soleil", "SUN")
    s.energy, s.angle, s.color = energie, angle, coul
    o = bpy.data.objects.new("Soleil", s)
    O.S.collection.objects.link(o)
    o.rotation_euler = (math.radians(rx), math.radians(ry), 0)
    return o


def nettete(cam, f_, fstop):
    q = cam.data.dof
    q.use_dof, q.focus_distance, q.aperture_fstop, q.aperture_blades = True, f_, fstop, 0


def wingbeat():
    O.scene(W, H, ECH)
    O.degrade_monde((0.010, 0.022, 0.014), (0.03, 0.045, 0.028), (0.12, 0.14, 0.08))
    S, C = prendre_s("wingbeat", ailes=82), prendre_c("wingbeat", D(Lame=15, MancheB=15))
    Ms = poser_s(S, yaw=29, tilt=33, roulis=-12, pos=(0.20, -1.1, 0.20))
    Mc = O.poser(C, yaw=14, tilt=12, roulis=-13, centre=(0, -0.9, 0), pos=(-0.68, 0.6, -0.62))
    cam = O.cadrer(S + C, 58, 0.88, 0.89, (0.005, 0.0))
    lum_wingbeat_s(S, Ms)
    lum_wingbeat_c(C, Mc)
    a = brut("wingbeat")
    bo = B.bouche(S)

    def vol():                                                         # les monarques du fond, et un tout près, flou
        cacher(O.S.collection.objects)
        for o in papillons(cam, S, [(-0.345, 0.170, 10, 0.105, 104, 30, 24, 66), (-0.440, 0.070, 14, 0.062, 122, -52, -14, 70), (0.395, -0.075, 11, 0.085, 84, -36, -20, 72), (0.455, 0.045, 16, 0.046, 116, 40, 10, 66),
                                    (0.285, -0.225, 13, 0.060, 98, 66, 22, 62), (-0.250, -0.020, 17, 0.040, 124, 12, -16, 74), (-0.150, -0.245, 15, 0.046, 80, -20, 26, 70)]):
            o.hide_render = False
        soleil(7.0, (1, 0.84, 0.55), -62, 12)
        soleil(2.2, (1, 0.92, 0.75), 50, -25)
        nettete(cam, 7.5, 1.1)
    p = brut("wingbeat_vol", vol)

    def bois():                                                        # un feuillage plus proche, à peine flou, qui encadre la clairière
        cacher(O.S.collection.objects)
        feuillage(cam, 330, 33, lambda u, v: max(pas(-u, 0.38, 0.56) * pas(-v, -0.24, -0.02), pas(v, 0.17, 0.31) * pas(np.abs(u), 0.20, 0.46), pas(-v, 0.17, 0.31) * pas(np.abs(u + 0.02), 0.20, 0.44), pas(u, 0.43, 0.57)), 11, 22, 0.5, 0.9)
        soleil(6.5, (1, 0.84, 0.50), -62, 0)
        soleil(0.8, (0.7, 0.9, 1.0), 40, -30)
        nettete(cam, 32, 0.40)
        O.S.cycles.samples = max(ECH, 96)
    fe = brut("wingbeat_bois", bois)
    b = fond_foret(cam, "wingbeat_fond")
    b = flou(b, W * 0.0016)
    y = b.mean(2, keepdims=True)
    b = b * (0.55 + 0.45 * pas(y, 0.0, 0.32)) + L(4, 28, 24) * 0.5     # ombres vert-bleu, clairs dorés
    X, Y = grille(W, H)
    b = b * (1 - 0.25 * pas(y, 0.15, 0.6)) + L(255, 214, 118) * (0.62 * np.exp(-(np.hypot((X + 0.01) / 0.12, (Y - 0.040) / 0.085)) ** 2) + 0.10 * np.exp(-(np.hypot((X + 0.01) / 0.28, (Y - 0.03) / 0.20)) ** 2))[..., None]
    b = O.melange(b, np.dstack([fe[..., :3] * 0.70, fe[..., 3:]]))
    b = b + rayons((0.0, 0.05), -math.pi / 2, 9, 0.20, (0.44, 0.64)) * L(255, 210, 110) * 0.42
    b = b + rayons((-0.34, 0.42), -0.95, 0.42, 0.55, (0.46, 0.72), 3, 500, (0.05, 0.3)) * L(255, 206, 100) * 0.50
    b *= (1 - 0.62 * pas(np.hypot(X / 0.56, Y / 0.36), 0.60, 1.40))[..., None]
    b = O.melange(b, p)
    im = O.melange(b, a)
    rng = np.random.default_rng(8)
    pts = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.28, 0.28), rng.uniform(0.0008, 0.0026), (1, 0.75, 0.3), rng.uniform(0.15, 0.9)) for _ in range(110)]
    im = im + O.disques(W, H, pts, 0.8, 0) * 0.8 * (1 - a[..., 3:])
    im = B.halo(im, 0.9, 0.16, a, [bo])
    return O.ton(im, 1.0, 0.6, 0.22, 1.06)


def banc(liste, net):
    """des poissons au loin, en ombre : (x, y, longueur, sens, inclinaison) ; rend une carte 0..1"""
    X, Y = grille(W, H)
    m = np.zeros((H, W), np.float32)
    for x, y, l, s, a in liste:
        u, v = (X - x) * s, Y - y
        u, v = (u * math.cos(a) + v * math.sin(a)) / l, (-u * math.sin(a) + v * math.cos(a)) / l
        t = np.clip(u + 0.5, 0, 1)
        corps = 0.17 * np.maximum(np.sin(math.pi * t ** 0.62), 0) ** 0.9 - np.abs(v)
        queue = np.where((u < -0.34) & (u > -0.66), 0.03 + (-0.34 - u) * 0.62, -1) - np.abs(v)
        queue = np.where(-0.60 + np.abs(v) * -0.25 > u, -1, queue)
        m = np.maximum(m, np.clip(np.maximum(corps, queue) * l * W * 0.6 + 0.5, 0, 1))
    return flou(m, W * net)[..., None]


def bigcatch():
    O.scene(W, H, ECH)
    O.degrade_monde((0.004, 0.025, 0.035), (0.015, 0.10, 0.12), (0.18, 0.50, 0.48))
    S, C = prendre_s("bigcatch", machoire=14, nageoires=34), prendre_c("bigcatch")
    pose = OPT.get("pose", "saut")
    if pose == "saut":                                                 # le Sheriff monte vers le jour, le couteau tourne autour
        Ms = poser_s(S, yaw=32, tilt=12, roulis=-9, pos=(0.22, -1.2, 0.18))
        Mc = O.poser(C, yaw=17, tilt=9, roulis=-58, centre=(0, -1.1, -0.2), pos=(-0.66, 0.5, -0.30))
    else:                                                              # les deux poissons plongent ensemble
        Ms = poser_s(S, yaw=32, tilt=12, roulis=13, pos=(0.15, -1.0, -0.05))
        Mc = O.poser(C, yaw=190, tilt=9, roulis=196, centre=(0, -1.1, -0.2), pos=(-0.55, 0.6, 0.62))
    cam = O.cadrer(S + C, 58, 0.88, 0.89)
    lum_bigcatch_s(S, Ms)
    lum_bigcatch_c(C, Mc)
    B.caustiques((-2.5, -4, 11), S + C, (0.85, 1.0, 0.92), 2600)
    a = brut("bigcatch" + ("" if pose == "saut" else "_" + pose))
    bo = B.bouche(S)
    b = V.lac(W, H)
    X, Y = grille(W, H)
    b *= (1 - 0.6 * pas(np.hypot(X / 0.56, (Y - 0.05) / 0.36), 0.6, 1.4))[..., None]
    b = b + rayons((-0.10, 0.52), -math.pi / 2 + 0.10, 0.62, 0.55, (0.47, 0.70), 31, 800, (0.22, 0.40)) * L(150, 250, 226) * 0.55
    rng = np.random.default_rng(15)
    for cx, cy, n, l, net, k in ((0.34, 0.035, 11, 0.030, 0.0016, 0.42), (-0.36, -0.10, 9, 0.022, 0.0022, 0.30), (0.02, -0.02, 8, 0.016, 0.0024, 0.22)):
        f_ = [(cx + rng.normal(0, 0.055), cy + rng.normal(0, 0.030), l * rng.uniform(0.7, 1.25), -1, rng.normal(-0.12, 0.10)) for _ in range(n)]
        m = banc(f_, net) * k
        b = b * (1 - m) + L(2, 44, 58) * 0.8 * m
    rng = np.random.default_rng(6)
    loin = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.28, 0.28), rng.uniform(0.003, 0.010), 0.35, rng.uniform(0.15, 0.45)) for _ in range(60)]
    add, om = V.bulles(W, H, loin)
    b = b * (1 - om[..., None]) + add
    gx, gy = B.ecran(Ms @ (Vector((0.0, -0.205, 0.062)) * B.K))        # la gueule
    pres = []
    for _ in range(26):                                                # les bulles sortent de la gueule et montent
        q = rng.random() ** 0.8
        pres.append((gx - 0.045 - 0.07 * q + rng.normal(0, 0.016 + 0.02 * q), gy + 0.02 + 0.17 * q + rng.normal(0, 0.012), 0.0022 + 0.011 * rng.random() ** 2.2, 0.10, rng.uniform(0.7, 1.2)))
    for cx, cy, n in ((0.40, -0.16, 13), (-0.10, -0.16, 7)):
        for _ in range(n):
            q = rng.random()
            pres.append((cx + rng.normal(0, 0.035) + 0.02 * q, cy + q * 0.24 - 0.06, 0.0025 + 0.013 * rng.random() ** 2.5, 0.10, rng.uniform(0.7, 1.2)))
    for _ in range(90):                                                # un tourbillon : les deux poissons tournent l'un autour de l'autre
        t = rng.choice([0.35, 3.4]) + abs(rng.normal(0, 0.55))
        pres.append((-0.015 + 0.36 * math.cos(t) + rng.normal(0, 0.014), -0.01 + 0.215 * math.sin(t) + rng.normal(0, 0.012), 0.0014 + 0.005 * rng.random() ** 2.5, 0.14, rng.uniform(0.4, 1.0)))
    add, om = V.bulles(W, H, pres)
    im = O.melange(b * (1 - om[..., None]) + add, a)
    im = B.halo(im, 0.95, 0.14, a, [bo])
    return O.ton(im, 1.0, 0.6, 0.22, 1.04)


ROUES = D(RoueA=-14, RoueB=-14, Bielle=14)


def rail_de(C):
    """hauteur du rail sous les roues du couteau et demi-écartement, dans le repère du modèle"""
    r = next(o for o in C if o.name.startswith("Corps_Roue"))
    v = np.empty(len(r.data.vertices) * 3, np.float32)
    r.data.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    z = float(v[:, 2].max())
    return z, float(np.abs(v[v[:, 2] > z - 0.01][:, 0]).mean())


def ballast(Vo, M, zr, nb=5200):
    """les pierres qui manquent entre la voie et nous (les mêmes formes que V.voie)"""
    formes = list({o.data.name: o.data for o in Vo if o.name.split(".")[0] == "P"}.values())
    rng = np.random.default_rng(12)
    R = []
    for _ in range(nb):
        o = bpy.data.objects.new("P", formes[rng.integers(len(formes))])
        O.S.collection.objects.link(o)
        t = rng.uniform(0.026, 0.050)
        o.scale = (t * rng.uniform(0.8, 1.3), t * rng.uniform(0.8, 1.3), t * rng.uniform(0.6, 0.9))
        o.rotation_euler = rng.uniform(0, 6.3, 3)
        o.location = (rng.uniform(-4.2, -1.5), rng.uniform(-3.5, 6.0), zr + 0.222 - rng.uniform(0, 0.03))
        R.append(o)
    bpy.context.view_layer.update()
    for o in R:
        o.matrix_world = M @ o.matrix_basis
    return R


def panache(b, depart, axe, larg, graine, dens, ech=7, chaud=0.085, force=1.15, clair=(168, 192, 232), ombre=(40, 58, 104)):
    """de la vapeur posée sur le fond b : lueur du foyer au départ, lune ensuite"""
    X, Y = grille(W, H)
    px, py = depart
    v, re = V.vapeur(W, H, [(px + x, py + y) for x, y in axe], larg, graine, ech, dens)
    c = np.exp(-(np.hypot((X - px - 0.01) * 0.9, Y - py) / chaud) ** 1.3)[..., None]
    v, re = v[..., None], re[..., None]
    cv = L(*clair) * re * 0.95 + L(*ombre) * 0.5
    cv = cv * (1 - 0.85 * c) + L(255, 158, 84) * (0.18 + 0.85 * re) * force * c
    v = np.clip(v, 0, 1) * (1 - 0.30 * np.clip(v, 0, 1) * (1 - re))                # on voit un peu au travers : pas une tache peinte
    return b * (1 - v * 0.92) + cv * v * 0.92


def lueur(im, x, y, force, r1=0.045, r2=0.11):
    """l'éblouissement d'un foyer, devant tout"""
    X, Y = grille(W, H)
    d = np.hypot(X - x, Y - y)
    return im + L(255, 104, 24) * (force * np.exp(-(d / r1) ** 2) + 0.23 * force * np.exp(-(d / r2) ** 2))[..., None]


def lasttrain():
    O.scene(W, H, ECH)
    O.degrade_monde((0.012, 0.012, 0.02), (0.025, 0.045, 0.09), (0.05, 0.085, 0.17))
    S, C = prendre_s("lasttrain", roues=40), prendre_c("lasttrain", ROUES)
    Ms = poser_s(S, yaw=38, tilt=8, roulis=-5, pos=(0.20, -1.7, 0.16))
    Mc = O.poser(C, yaw=30, tilt=6, roulis=0, centre=(0, -0.7, 0), pos=(-0.86, 1.3, -0.50))
    cam = O.cadrer(S + C, 46, 0.86, 0.86, (0, 0.005))
    lum_lasttrain_s(S, Ms)
    lum_lasttrain_c(C, Mc)
    zr, xr = rail_de(C)
    Vo = V.voie(Mc, zr, xr)
    Vo = Vo + ballast(Vo, Mc, zr)
    for o in Vo:                                                       # la voie éclaire les armes, mais ne cache pas les cartes à l'acier
        o.visible_camera = o.visible_glossy = False
    foyer_s = B.boite([o for o in S if o.name.startswith("Lueur_Foyer_G")])[0]
    foyer_c = Mc @ Vector((-0.1, -0.63, -0.03))
    a = brut("lasttrain")
    bo = B.bouche(S)

    def fond():
        for o in Vo:
            o.visible_camera = o.visible_glossy = True
        for o in S + C:
            o.visible_camera = False
        gr = B.groupe("Voie", Vo)
        for c in (carte("LuneVoie", (-9, 6, 7), (0, 2, -1), 6, 5, LUNE, 30), carte("LuneVoie2", (-2, -5, 7), (0, 2, -1), 5, 3, LUNE, 16)):
            c.light_linking.receiver_collection = gr
        B.lampe("LFoyer", Mc @ Vector((0.3, -0.75, 0.38)), (1, 0.42, 0.10), 9, 0.10)
        B.lampe("LFoyer2", Mc @ Vector((0, -0.2, 0.5)), (1, 0.42, 0.10), 5, 0.2)
        B.lampe("LFoyerS", foyer_s + Vector((0.1, -0.5, -0.5)), (1, 0.42, 0.10), 22, 0.2)
        c = cam.data.dof
        nettete(cam, -(cam.matrix_world.inverted() @ (Mc @ Vector((-0.2, -0.8, zr)))).z, 0.45)
    g = brut("lasttrain_voie", fond)
    X, Y = grille(W, H)
    hor = math.tan(math.radians(6)) * cam.data.lens / 36
    b = V.nuit(W, H, hor)
    lampes = O.disques(W, H, [(x, hor + dy, r, (1, 0.46, 0.10), f) for x, dy, r, f in ((0.395, 0.004, 0.0035, 2.0), (0.418, 0.010, 0.0050, 3.0), (0.436, 0.003, 0.0030, 1.6), (0.458, 0.007, 0.0042, 2.4), (0.480, 0.012, 0.0055, 3.0))] + [(-0.405, hor + 0.006, 0.0036, (1, 0.07, 0.03), 2.6)], 0.5)
    b += lampes + 2.2 * flou(lampes, W * 0.008) + 5 * flou(lampes, W * 0.03)
    b = O.melange(b, g)
    brume = np.exp(-((Y - hor + 0.02) / 0.045) ** 2) * (0.4 + 0.8 * bruit(W, H, 4, 9, 5, 0.55, (2.5, 0.6)))
    c = pas(X, 0.05, 0.5)[..., None]
    b = b * (1 - 0.55 * brume[..., None]) + brume[..., None] * (0.42 * L(66, 104, 164) * (1 - c) + 0.30 * L(255, 124, 36) * c)
    # les deux panaches filent vers la droite, derrière le Sheriff : sa silhouette se découpe dessus
    pc, ps = B.ecran(Mc @ Vector((0, -0.62, -0.47))), B.ecran(Ms @ (Vector((0, -0.21, 0.0915)) * B.K))
    b = panache(b, pc, [(0, -0.004), (0.018, 0.033), (0.10, 0.060), (0.34, 0.075), (0.90, 0.09)], [0.011, 0.026, 0.050, 0.075, 0.12], int(OPT.get("vapc", 40)), 1.1, chaud=0.045, force=0.9)
    b = panache(b, ps, [(0, -0.006), (0.020, 0.018), (0.12, 0.022), (0.42, 0.000), (1.10, -0.01)], [0.014, 0.034, 0.062, 0.095, 0.15], int(OPT.get("vap", 77)), 1.2, chaud=0.045, force=0.9)
    fs, fc = B.ecran(foyer_s), B.ecran(foyer_c)
    for (fx, fy), r, k in ((fs, 0.20, 0.20), (fc, 0.12, 0.13)):        # les foyers éclairent l'air autour d'eux
        q = np.exp(-(np.hypot(X - fx, Y - fy) / r) ** 2)[..., None]
        b = b * (1 - 0.45 * q) + L(255, 118, 26) * k * q
    b *= (1 - 0.62 * pas(np.hypot(X / 0.56, (Y - 0.02) / 0.36), 0.6, 1.4))[..., None]
    im = O.melange(b, a)
    im = lueur(im, *fs, 0.20, 0.050, 0.13)
    im = lueur(im, *fc, 0.14, 0.032, 0.08)
    rng = np.random.default_rng(9)
    pts, libre = [], (1 - a[..., 3:])
    for (px, py), n in ((ps, 70), (pc, 40)):                           # escarbilles
        for _ in range(n):
            t = rng.random() ** 0.8
            pts.append((px + 0.01 + t * 0.46 + rng.normal(0, 0.02), py + 0.02 + 0.06 * t ** 0.7 + rng.normal(0, 0.012 + 0.05 * t), rng.uniform(0.0007, 0.0022) * (1.1 - 0.5 * t), (1, 0.42, 0.08), rng.uniform(0.8, 3.0) * (1.1 - 0.7 * t)))
    im = im + O.disques(W, H, pts, 0.7, 0) * libre
    im = B.halo(im, 0.95, 0.20, a, [bo])
    return O.ton(im, 1.0, 0.6, 0.22, 1.05)


# ================================================================== L'AFFICHE : un seul lieu, la gare au bord du lac, à l'orée du bois, au crépuscule
def monde_affiche():
    """ciel du soir, montagnes, lampes de gare et leur reflet, puis la ligne d'eau et le dessous du lac. Une seule source : la lueur ambrée du milieu"""
    X, Y = grille(W, H)
    hor, eau = -0.030, -0.165
    t = np.clip((Y - hor) / 0.32, 0, 1)
    im = np.zeros((H, W, 3), np.float32)
    arrets = [(0.0, L(238, 138, 74) * 0.62), (0.16, L(176, 84, 92) * 0.60), (0.40, L(70, 54, 116) * 0.62), (0.75, L(22, 34, 84) * 0.65), (1.0, L(8, 16, 46) * 0.7)]
    for k in range(3):
        im[..., k] = np.interp(t, [a for a, _ in arrets], [c[k] for _, c in arrets])
    g, d = pas(-X, 0.06, 0.52)[..., None], pas(X, 0.06, 0.52)[..., None]        # à gauche la lumière du bois, à droite celle de l'eau
    lu = im.mean(2, keepdims=True)
    im = im * (1 - 0.70 * g) + (lu * L(178, 214, 92) * 2.0 + L(6, 34, 20) * 0.5) * 0.70 * g
    im = im * (1 - 0.85 * d) + (lu * L(74, 208, 206) * 2.6 + L(4, 50, 66) * 0.7) * 0.85 * d
    im += L(255, 176, 84) * 0.95 * np.exp(-(np.hypot(X / 0.20, (Y - hor - 0.035) / 0.115)) ** 2)[..., None] + L(255, 130, 54) * 0.30 * np.exp(-(np.hypot(X / 0.42, (Y - hor - 0.03) / 0.20)) ** 2)[..., None]
    rng = np.random.default_rng(1)
    et = [(rng.uniform(-0.5, 0.5), rng.uniform(0.08, 0.29), rng.uniform(0.0004, 0.0008), (0.85, 0.92, 1), rng.uniform(0.15, 1.0) ** 2 * 1.1) for _ in range(150)]
    im += O.disques(W, H, et, 0.9, 0)
    for base, amp, c, gr, e in ((hor + 0.034, 0.075, L(96, 60, 92) * 0.55, 3, 5), (hor + 0.010, 0.048, L(38, 32, 66) * 0.55, 8, 8)):
        n = bruit(W, H, e, gr, 5, 0.5)[H // 2]
        m = np.clip((np.maximum(base + (n - 0.5) * 2 * amp, hor)[None] - Y) * W * 0.4 + 0.5, 0, 1)[..., None]
        c = c * (1 - 0.5 * g) * (1 - 0.3 * d) + L(8, 44, 26) * 0.35 * g + L(6, 60, 72) * 0.4 * d
        im = im * (1 - m) + (c + L(255, 140, 70) * 0.30 * np.exp(-((Y - hor) / 0.035) ** 2)[..., None] * np.exp(-(X / 0.3) ** 2)[..., None]) * m
    im = flou(im, W * 0.0022)
    im += rayons((0.0, hor + 0.02), math.pi / 2, 1.7, 0.30, (0.44, 0.68), 44, 900, (0.03, 0.14)) * L(255, 190, 110) * 0.22
    la = O.disques(W, H, [(x, hor + dy, r, (1, 0.50, 0.12), f) for x, dy, r, f in ((-0.235, 0.006, 0.0035, 2.0), (-0.205, 0.010, 0.0046, 2.6), (0.190, 0.005, 0.0034, 1.8), (0.232, 0.009, 0.0048, 2.8), (0.262, 0.004, 0.0032, 1.6), (0.320, 0.008, 0.0040, 2.2))], 0.5)
    im += la + 2.0 * flou(la, W * 0.008) + 4 * flou(la, W * 0.028)
    # la surface du lac : le ciel à l'envers, étiré et froissé par les vagues, en perspective
    p = 1 / np.maximum(hor - Y + 0.012, 0.012)
    u, v = X * p * 1.1, p * 1.5
    n = O.bruit_uv(u * 1.2, v * 3.2, 51, 4) - 0.5
    pro = np.clip(hor - Y, 0, 1)
    j = np.clip(((0.5 * H / W - (hor + pro * 0.95 + n * (0.030 + 0.40 * pro))) * W).astype(int), 0, H - 1)
    i = np.clip(((X + 0.5 + n * 0.05) * W).astype(int), 0, W - 1)
    re = flou(im, W * 0.0015, W * 0.006)[j, i] * 0.80 + L(10, 52, 66) * 0.12
    re += L(255, 190, 120) * 0.35 * (pas(n, 0.10, 0.26) * np.exp(-(X / 0.26) ** 2) * pas(pro, 0.0, 0.05))[..., None]
    m = np.clip((hor - Y) * W * 0.5 + 0.5, 0, 1)[..., None]
    im = im * (1 - m) + re * m
    # la ligne d'eau, puis le dessous : bleu-vert, rayons qui descendent
    vague = eau + 0.010 * np.sin(X * 11 + 0.6) + 0.005 * np.sin(X * 27 + 2) + (bruit(W, H, 6, 21, 3, 0.5)[H // 3][None] - 0.5) * 0.016
    q = vague - Y
    ds = L(14, 128, 138) * 0.80 * np.exp(-np.maximum(q, 0) / 0.055)[..., None] + L(3, 52, 70) * 0.75
    ds = ds * (1 - 0.45 * g) + L(6, 84, 60) * 0.35 * g
    ds += rayons((0.02, 0.20), -math.pi / 2, 1.0, 0.9, (0.46, 0.74), 12, 700, (0.05, 0.2)) * L(160, 250, 226) * 0.26
    ds += L(255, 176, 92) * 0.20 * (np.exp(-np.maximum(q, 0) / 0.03) * np.exp(-(X / 0.20) ** 2))[..., None]
    m = np.clip(q * W * 0.5 + 0.5, 0, 1)[..., None]
    im = im * (1 - m) + ds * m
    li = np.exp(-(np.abs(q) / 0.0016) ** 2) * 0.9 + np.exp(-(np.abs(q - 0.002) / 0.007) ** 2) * 0.28
    return im + li[..., None] * (L(200, 250, 236) * 0.55 * (1 - np.exp(-(X / 0.25) ** 2)[..., None] * 0.6) + L(255, 200, 130) * 0.5 * np.exp(-(X / 0.25) ** 2)[..., None]), vague


def feuillage_affiche():
    """l'orée du bois : des feuilles autour de l'image, surtout à gauche, floues, prises à contre-jour par la lueur ; et quelques monarques"""
    O.scene(W, H, max(ECH, 64))
    O.degrade_monde((0.02, 0.04, 0.03), (0.06, 0.07, 0.05), (0.12, 0.14, 0.14), 1.0)
    c = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", c)
    O.S.collection.objects.link(cam)
    cam.rotation_euler, c.lens, c.sensor_width = (math.pi / 2, 0, 0), 70, 36
    O.S.camera = cam
    feuillage(cam, 210, 21, lambda u, v: max(pas(-u, 0.43, 0.56) * pas(v, -0.22, 0.0), pas(v, 0.22, 0.31) * pas(-u, 0.05, 0.40), 0.5 * pas(v, 0.25, 0.33) * pas(u, 0.25, 0.48)))
    S = prendre_s("wingbeat", ailes=0)
    cacher(S)
    soleil(6.5, (1, 0.72, 0.42), -66, 0)
    soleil(1.2, (0.7, 0.9, 1.0), 40, -30)
    nettete(cam, 30, 0.42)
    a = brut("affiche_feuilles")

    def vol():                                                         # quelques monarques, entre le bois et le lac, jamais sur une arme
        cacher(O.S.collection.objects)
        for o in papillons(cam, S, [(-0.462, 0.088, 9, 0.056, 104, 30, 24, 66), (-0.030, 0.222, 12, 0.046, 120, -52, -14, 70), (-0.232, -0.030, 11, 0.050, 84, -36, 20, 72), (0.108, 0.200, 15, 0.030, 116, 40, 10, 66)]):
            o.hide_render = False
        soleil(6.5, (1, 0.72, 0.42), -66, 0)
        soleil(2.5, (1, 0.9, 0.8), 40, -30)
        nettete(cam, 10, 2.0)
    return a, brut("affiche_vol", vol)


# nom : (pose des pièces, yaw, tilt, roulis, centre, x, y (fraction de largeur), longueur, contre-jours gauche / droite / dessus), du fond vers l'avant
SIX = {
    "wingbeat_s": (D(ailes=82), 27, 32, -12, None, -0.313, 0.146, 0.315, ((0.80, 1.0, 0.45), (1, 0.60, 0.24), (1, 0.86, 0.55))),
    "bigcatch_s": (D(machoire=14, nageoires=34), 30, 12, -8, None, 0.337, 0.134, 0.290, ((1, 0.60, 0.24), CYAN, (0.7, 1.0, 0.95))),
    "wingbeat_c": (D(Lame=15, MancheB=15), 14, 12, 47, (0, -0.9, 0), -0.383, -0.115, 0.195, ((0.80, 1.0, 0.45), (1, 0.60, 0.24), (1, 0.86, 0.55))),
    "bigcatch_c": (None, 17, 9, -78, (0, -1.1, -0.2), 0.386, -0.150, 0.198, ((1, 0.60, 0.24), CYAN, (0.7, 1.0, 0.95))),
    "lasttrain_c": (ROUES, 26, 7, 2, (0, -0.7, 0), -0.098, -0.200, 0.340, (LUNE, AMBRE, LUNE)),
    "lasttrain_s": (D(roues=40), 38, 8, -4, None, 0.070, -0.055, 0.425, (LUNE, AMBRE, LUNE)),
}
LUM = {"wingbeat_s": lum_wingbeat_s, "wingbeat_c": lum_wingbeat_c, "bigcatch_s": lum_bigcatch_s, "bigcatch_c": lum_bigcatch_c, "lasttrain_s": lum_lasttrain_s, "lasttrain_c": lum_lasttrain_c}


def une_arme(cle):
    """une des six, seule dans son studio ; rend (image, points utiles à l'écran)"""
    k, q = cle[:-2], cle[-1]
    pose, yaw, tilt, rl, centre, x, y, long_, (g, d, h) = SIX[cle]
    O.scene(W, H, ECH)
    O.degrade_monde((0.012, 0.030, 0.034), (0.045, 0.045, 0.05), (0.10, 0.11, 0.15))
    if q == "s":
        P = prendre_s(k, **pose)
        M = poser_s(P, yaw=yaw, tilt=tilt, roulis=rl)
    else:
        P = prendre_c(k, pose)
        M = O.poser(P, yaw=yaw, tilt=tilt, roulis=rl, centre=centre)
    O.cadrer(P, 75, long_, 9, (x, y * W / H))
    LUM[cle](P, M, g, d, h)
    pts = {}
    if cle == "lasttrain_s":
        pts = {"cheminee": B.ecran(M @ (Vector((0, -0.21, 0.0915)) * B.K)), "foyer": B.ecran(B.boite([o for o in P if o.name.startswith("Lueur_Foyer_G")])[0])}
    if cle == "lasttrain_c":
        pts = {"cheminee": B.ecran(M @ Vector((0, -0.62, -0.47))), "foyer": B.ecran(M @ Vector((-0.1, -0.63, -0.03)))}
    if q == "s":
        pts["bouche"] = B.bouche(P)
    return brut("affiche_" + cle), pts


def affiche():
    X, Y = grille(W, H)
    T = {k: une_arme(k) for k in SIX}
    fe, vo = feuillage_affiche()
    b, vague = monde_affiche()
    ps, pc = T["lasttrain_s"][1], T["lasttrain_c"][1]
    b = panache(b, ps["cheminee"], [(0, -0.004), (0.030, 0.030), (0.110, 0.070), (0.200, 0.130), (0.380, 0.300)], [0.013, 0.030, 0.055, 0.075, 0.12], int(OPT.get("vap", 77)), 1.6, chaud=0.055, force=0.90, clair=(232, 192, 172), ombre=(196, 126, 108))
    b = O.melange(b, np.dstack([fe[..., :3] * 0.8, fe[..., 3:]]))
    b = O.melange(b, vo)
    rng = np.random.default_rng(6)
    bu = []
    for _ in range(95):                                                # des bulles, sous la ligne d'eau seulement
        x, r = rng.uniform(-0.5, 0.5), 0.0022 + 0.009 * rng.random() ** 2.4
        y = -0.285 + rng.random() * 0.115
        if y < np.interp(x, X[0], vague[0]) - r * 1.6:
            bu.append((x, y, r, 0.12, rng.uniform(0.5, 1.1)))
    add, om = V.bulles(W, H, bu)
    b = b * (1 - om[..., None]) + add
    b *= (1 - 0.58 * pas(np.hypot(X / 0.56, Y / 0.36), 0.6, 1.42))[..., None]
    im = b
    for k, (a, _) in T.items():                                        # chaque arme jette une ombre douce sur ce qui est derrière elle
        o = flou(a[..., 3], W * 0.011)
        q = int(W * 0.006)
        o = np.pad(o, ((q, 0), (q, 0)), mode="edge")[:H, :W]
        im = im * (1 - 0.50 * o)[..., None]
        im = O.melange(im, a)
    im = lueur(im, *ps["foyer"], 0.18, 0.042, 0.11)
    im = lueur(im, *pc["foyer"], 0.13, 0.028, 0.07)
    libre = 1
    for a, _ in T.values():
        libre = libre * (1 - a[..., 3:])
    rng = np.random.default_rng(9)
    pts = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.15, 0.28), rng.uniform(0.0007, 0.0021), (1, 0.70, 0.32), rng.uniform(0.15, 0.9)) for _ in range(110)]
    px, py = ps["cheminee"]
    for _ in range(60):
        t = rng.random() ** 0.8
        pts.append((px + 0.01 + 0.15 * t ** 1.4 + rng.normal(0, 0.010 + 0.03 * t), py + 0.02 + 0.24 * t + rng.normal(0, 0.01), rng.uniform(0.0007, 0.0021), (1, 0.42, 0.08), rng.uniform(0.9, 3.0) * (1.1 - 0.6 * t)))
    im = im + O.disques(W, H, pts, 0.75, 0) * 0.85 * libre
    brute = sum(a[..., :3] * a[..., 3:] for a, _ in T.values())
    im = B.halo(im, 0.95, 0.17, brute, [p["bouche"] for _, p in T.values() if "bouche" in p])
    return O.ton(im, 1.0, 0.6, 0.22, 1.05)


IMAGES = {"wingbeat": ("bundle_wingbeat", wingbeat), "bigcatch": ("bundle_bigcatch", bigcatch), "lasttrain": ("bundle_lasttrain", lasttrain), "affiche": ("les_3_bundles", affiche)}
if __name__ == "__main__":
    for k in [a for a in ARGS if a in IMAGES] or list(IMAGES):
        t = time.time()
        print("==", k, flush=True)
        nom, f = IMAGES[k]
        O.ecrire_png(f(), os.path.join(SORTIE, nom + ("_essai" if ESSAI else "") + ".png"))
        print("== %s : %.0f s" % (k, time.time() - t), flush=True)
