# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « RECKONING » (MYTHIC) : l'arme du Juge du dernier jour.
Contrats : docs/reckoning/CONTRAT_SHERIFF.md + DIRECTION_ARTISTIQUE.md (+ docs/skins_basiques/CONTRAT_MODELE.md §2-4).

Intention : le revolver EST le Juge.
  - CARCASSE = un CAPUCHON de marbre noir veiné d'or, sculpté (champ de distance), dont les plis se referment autour d'un
    grand OEIL (un par flanc), tourné vers l'arrière-gauche : c'est de là que la caméra du jeu regarde ;
  - CHIEN = le MAILLET de marbre blanc bagué d'or, couché entre les deux pans du capuchon ;
  - CANON = une COLONNE cannelée de marbre blanc, base moulurée, chapiteau d'or à la bouche ; dessous, un GLAIVE d'or pâle à
    gouttière de lumière ;
  - FLÉAU = un collier d'or qui TOURNE sur la colonne ; un plateau de chaque côté : bille de marbre noir (la faute, à gauche),
    bille de marbre blanc (l'innocence, à droite) ;
  - BARILLET de marbre noir bagué d'or, 6 sceaux de cire ; CROSSE = la robe cramoisie, nouée d'un cordon, posée sur le socle du maillet ;
  - HAUSSE = fronton brisé (sa brèche est le cran de mire) ; GUIDON = gnomon de cadran solaire.

Lancer :
  en direct (Blender du user, verrou blender/.verrou_blender pris d'abord) :
      p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\reckoning\\sheriff\\build_reckoning.py"
      exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
  arrière-plan (UV, cuisson 2048, rendus, export) :
      "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
      RK_ETAPES=geo     : géométrie + contrôles
      RK_ETAPES=apercu  : + rendus rapides sans cuisson dans RK_APERCU_DIR (RK_PLANS=jeu,clos,ouvert,ads,...,hero,dos ; RK_ECH)
      RK_ETAPES=tout    : tout (défaut)

Convention : mètres (cotes écrites en mm), X = flanc GAUCHE vu en jeu, -Y = avant, Z = haut.
Paupières : pos = point + R(axe, angle) * (pos0 - point) ; 0 deg = pose modélisée (à demi ouverte) ; angle positif = OUVRE.
"""
import re
import os
import io
import json
import math
import time
import contextlib
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_tri_2d

P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), B)
CS = B["CS"]

ID = "Reckoning"
D = r"C:\Users\User\Documents\SixShots\blender\reckoning\sheriff"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("RK_ETAPES", "tout")
APERCU_DIR = os.environ.get("RK_APERCU_DIR", "") or os.path.join(D, "apercu")
NOM_SCENE = "Reckoning_Sheriff"
BUDGET = (15000, 22000)
B["BUDGET"] = BUDGET
T0 = time.time()


def preparer():
    """Scène « Reckoning_Sheriff » (en direct) ou scène vidée (arrière-plan) + collection du même nom vidée.
    En direct, une collection étrangère liée à cette scène est seulement détachée, jamais vidée."""
    if EN_DIRECT:
        sc = bpy.data.scenes.get(NOM_SCENE) or bpy.data.scenes.new(NOM_SCENE)
        win = bpy.context.window or bpy.context.window_manager.windows[0]
        win.scene = sc
        for c in list(sc.collection.children):
            if c.name != NOM_SCENE:
                sc.collection.children.unlink(c)
    else:
        sc = bpy.context.scene
        for o in list(sc.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    coll = bpy.data.collections.get(NOM_SCENE) or bpy.data.collections.new(NOM_SCENE)
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)
    for o in list(coll.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    sc.unit_settings.scale_length = 1.0
    B["SCENE"], B["COLL"] = sc, coll
    CS["SCENE"], CS["COLL"] = sc, coll
    return sc, coll


SCENE, COLL = preparer()
lin = lambda c: tuple(B["srgb"](c)[:3])          # sRGB 0-255 -> linéaire


def ctx(**kw):
    base = dict(scene=SCENE, view_layer=SCENE.view_layers[0])
    if EN_DIRECT:
        win = bpy.context.window or bpy.context.window_manager.windows[0]
        base.update(window=win, screen=win.screen)
    base.update(kw)
    return bpy.context.temp_override(**base)


def rafraichir(pause=0.0):
    if EN_DIRECT:
        try:
            with ctx():
                bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            if pause:
                time.sleep(pause)
        except Exception:
            pass


P_OUTILS = os.path.join(D, "outils_reckoning.py")
exec(compile(open(P_OUTILS, encoding="utf-8").read(), P_OUTILS, "exec"), globals())
V = lambda x, y, z: Vector((x, y, z)) / 1000.0     # mm -> m

# =================================================================== PALETTE (sRGB 0-255, direction artistique §4)
BLANC, BLANC_OMBRE, BLANC_VEINE = (224, 224, 231), (206, 208, 219), (142, 147, 165)
NOIR, NOIR_ARETE, NOIR_VEINE = (56, 53, 62), (82, 78, 90), (222, 178, 96)
# or FONCÉ et SATURÉ (retour du jeu) : sous le ciel clair de Roblox un or clair ressort crème ; cible (206, 140, 52), lame (222, 158, 66)
OR, OR_CREUX, OR_VIF = (207, 141, 52), (112, 64, 20), (238, 182, 88)
OR_PAUPIERE = (210, 144, 54)
CIRE, CIRE_OMBRE, CIRE_VIVE = (166, 22, 38), (104, 10, 24), (198, 46, 56)
CUIR, CUIR_OMBRE, CUIR_VIF = (140, 19, 35), (78, 9, 22), (176, 40, 52)
LUMIERE, LUMIERE_COEUR = (255, 236, 196), (255, 252, 240)
PUPILLE = (20, 16, 22)
PUITS = (52, 38, 34)
DECAL_VEINES = float(os.environ.get("RK_VEINES", "0.037"))      # tirage du réseau de veines d'or (choisi sur images : pas de croisement en X)


# =================================================================== MATÉRIAUX (un seul Principled BSDF chacun)
def isoligne(g, vec, echelle, largeur, detail=4.0, rugo=0.55, torsion=1.4, decalage=0.0):
    """veine de marbre : courbe de niveau 0,5 d'un bruit tordu. 1 au coeur de la veine, 0 hors d'elle."""
    nz = g.nd("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = echelle
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Roughness"].default_value = rugo
    nz.inputs["Distortion"].default_value = torsion
    if decalage:
        dv = g.nd("ShaderNodeVectorMath")
        dv.operation = "ADD"
        g.l.new(vec, dv.inputs[0])
        dv.inputs[1].default_value = (decalage, decalage * 0.7, -decalage * 1.3)
        vec = dv.outputs[0]
    g.l.new(vec, nz.inputs["Vector"])
    d = g.op("ABSOLUTE", g.op("SUBTRACT", nz.outputs["Fac"], 0.5))
    return g.plage(d, 0.0, largeur, 1.0, 0.0)


def cassures(g, vec, echelle, largeur, tord=0.0045, decalage=0.0, etire=(1.0, 0.55, 1.0)):
    """réseau de veines ANGULEUSES qui se ramifient (arêtes de cellules de Voronoï tordues) : 1 au coeur de la veine."""
    mp = g.nd("ShaderNodeMapping")
    g.l.new(vec, mp.inputs["Vector"])
    mp.inputs["Location"].default_value = (decalage, decalage * 0.7, -decalage * 1.3)
    mp.inputs["Rotation"].default_value = (0.55, 0.25, 0.75)
    mp.inputs["Scale"].default_value = etire
    v = mp.outputs[0]
    for ech, amp in ((38.0, tord), (150.0, tord * 0.30)):
        nz = g.nd("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = ech
        nz.inputs["Detail"].default_value = 3.0
        g.l.new(v, nz.inputs["Vector"])
        dl, ad = g.nd("ShaderNodeVectorMath"), g.nd("ShaderNodeVectorMath")
        dl.operation, ad.operation = "MULTIPLY_ADD", "ADD"
        g.l.new(nz.outputs["Color"], dl.inputs[0])
        dl.inputs[1].default_value = (amp * 2,) * 3
        dl.inputs[2].default_value = (-amp,) * 3
        g.l.new(v, ad.inputs[0])
        g.l.new(dl.outputs[0], ad.inputs[1])
        v = ad.outputs[0]
    d = g.voronoi(v, echelle, "DISTANCE_TO_EDGE").outputs["Distance"]
    return g.op("SUBTRACT", 1.0, g.op("MINIMUM", g.op("DIVIDE", d, largeur), 1.0))


def dos_du_capuchon(g, v, or_, souffle):
    """face que le joueur a sous le nez en visée : pas de réseau (il y dessinait un signe), UNE veine en diagonale qui se sépare en deux."""
    sep = g.nd("ShaderNodeSeparateXYZ")
    g.l.new(v, sep.inputs[0])
    x, y, z = (sep.outputs[i] for i in range(3))
    zone = g.op("MULTIPLY", g.op("MULTIPLY", g.plage(g.op("ABSOLUTE", x), 0.0098, 0.0088, 0.0, 1.0), g.plage(y, 0.030, 0.034, 0.0, 1.0)), g.plage(z, 0.052, 0.048, 0.0, 1.0))
    ond = g.op("MULTIPLY", g.op("SUBTRACT", g.bruit(v, 95.0, 4.0), 0.5), 0.0075)

    def veine(x0, z0, pente, larg):
        e = g.op("ABSOLUTE", g.op("ADD", g.op("SUBTRACT", g.op("SUBTRACT", x, x0), g.op("MULTIPLY", g.op("SUBTRACT", z, z0), pente)), ond))
        return g.op("SUBTRACT", 1.0, g.op("MINIMUM", g.op("DIVIDE", e, larg), 1.0))
    a = veine(-0.0015, 0.036, 0.62, g.plage(souffle, 0.35, 0.65, 0.0007, 0.0016))
    b = g.op("MULTIPLY", veine(-0.0010, 0.0352, -0.28, 0.0008), g.plage(z, 0.0362, 0.0350, 0.0, 1.0))
    seule = g.op("MAXIMUM", a, b)
    return g.op("ADD", g.op("MULTIPLY", or_, g.op("SUBTRACT", 1.0, zone)), g.op("MULTIPLY", seule, zone))


def mat_marbre_noir(nom="RK_MarbreNoir"):
    """marbre noir : nuages gris-violet, réseau gris très fin, grandes veines d'OR métalliques légèrement en creux."""
    g = Graphe(nom)
    v = g.coords()
    nuage = g.bruit(v, 70.0, 4.0)
    fond = g.melange(g.plage(nuage, 0.32, 0.70, 0.0, 0.62), lin(NOIR), lin(NOIR_ARETE))
    fin = g.op("MULTIPLY", cassures(g, v, 70.0, 0.034, 0.0040, 0.77), g.plage(g.bruit(v, 28.0, 1.0), 0.42, 0.60, 0.0, 1.0))
    fond = g.melange(g.op("MULTIPLY", fin, 0.36), fond, lin((122, 114, 128)))
    ar, cr = masque_arete(g, 0.0020, 0.97, 0.78), masque_creux(g, 0.0050)
    fond = g.melange(g.op("MULTIPLY", ar, 0.55), fond, lin((104, 97, 112)))
    fond = g.melange(g.op("MULTIPLY", cr, 0.40), fond, [c * 0.55 for c in lin(NOIR)])
    souffle = g.bruit(v, 24.0, 2.0)
    perte = g.plage(souffle, 0.36, 0.56, 0.0, 1.0)                              # la veine s'amincit, se perd, revient
    grande = g.op("MULTIPLY", cassures(g, v, 24.0, g.plage(souffle, 0.35, 0.68, 0.013, 0.036), 0.0055, DECAL_VEINES), perte)
    petite = g.op("MULTIPLY", cassures(g, v, 62.0, 0.030, 0.0030, 0.63), g.plage(g.bruit(v, 20.0, 1.0), 0.50, 0.60, 0.0, 1.0))
    or_ = g.op("MAXIMUM", grande, g.op("MULTIPLY", petite, 0.75))
    or_ = dos_du_capuchon(g, v, or_, souffle)
    or_ = g.plage(or_, 0.22, 0.55, 0.0, 1.0)
    g.sortie(g.melange(or_, fond, lin(NOIR_VEINE)), or_, g.plage(or_, 0.0, 1.0, g.plage(nuage, 0.3, 0.7, 0.35, 0.41), 0.36))
    g.bosse(g.op("SUBTRACT", 1.0, or_), 0.45, 0.0004)
    return g.m


def mat_marbre_blanc(nom="RK_MarbreBlanc"):
    """marbre blanc froid : nuages, grandes veines gris-bleu fondues + réseau fin."""
    g = Graphe(nom)
    v = g.coords()
    nuage = g.bruit(v, 60.0, 4.0)
    fond = g.melange(g.plage(nuage, 0.35, 0.72, 0.0, 1.0), lin(BLANC), lin(BLANC_OMBRE))
    large = isoligne(g, v, 24.0, 0.060, 5.0, 0.60, 1.8, 0.6)
    trait = isoligne(g, v, 24.0, 0.014, 5.0, 0.60, 1.8, 0.6)
    fin = g.op("MULTIPLY", cassures(g, v, 55.0, 0.040, 0.0035, 0.23), g.plage(g.bruit(v, 30.0, 1.0), 0.42, 0.62, 0.15, 1.0))
    fond = g.melange(g.op("MULTIPLY", large, 0.42), fond, lin((172, 176, 192)))
    fond = g.melange(g.op("MULTIPLY", trait, 0.72), fond, lin(BLANC_VEINE))
    fond = g.melange(g.op("MULTIPLY", fin, 0.38), fond, lin((158, 162, 178)))
    cr = masque_creux(g, 0.0030)
    fond = g.melange(g.op("MULTIPLY", cr, 0.55), fond, lin((132, 134, 152)))
    g.sortie(fond, 0.0, g.plage(nuage, 0.3, 0.7, 0.42, 0.50))
    g.bosse(g.op("SUBTRACT", 1.0, g.op("MULTIPLY", trait, 0.6)), 0.15, 0.0002)
    return g.m


def mat_or(nom="RK_Or", c=OR, creux=OR_CREUX, vif=OR_VIF, rugo=0.37, rel=None):
    """or ancien : creux bruns, arêtes claires ; « rel » = (attribut, traits) pour une gravure le long de la pièce."""
    g = Graphe(nom)
    v = g.coords()
    n = g.bruit(v, 170.0, 3.0)
    patine = g.bruit(v, 45.0, 3.0)
    ar, cr = masque_arete(g, 0.0010), masque_creux(g, 0.0026, 0.96, 0.52)
    col = g.melange(g.plage(patine, 0.35, 0.7, 0.0, 0.35), lin(c), lin([x * 0.86 for x in c]))
    col = g.melange(g.op("MULTIPLY", ar, 0.65), col, lin(vif))
    col = g.melange(g.op("MULTIPLY", cr, 0.92), col, lin(creux))
    if rel:
        t = rel(g)
        col = g.melange(g.op("MULTIPLY", t, 0.80), col, lin(creux))
        g.bosse(g.op("SUBTRACT", g.op("MULTIPLY", n, 0.10), t), 0.55, 0.0004)
    g.sortie(col, 1.0, g.plage(n, 0.3, 0.7, rugo - 0.03, rugo + 0.05))
    return g.m


def gravure_paupiere(g):
    """pli gravé qui suit le bord de la paupière, puis un second plus fin (attributs pv = angle depuis le bord, en degrés / 100)."""
    pv, pu = g.attr("pv"), g.op("ABSOLUTE", g.attr("pu"))
    trait = lambda c, l: g.plage(g.op("ABSOLUTE", g.op("SUBTRACT", pv, c)), l * 0.45, l, 1.0, 0.0)
    bouts = g.plage(pu, 0.80, 0.98, 1.0, 0.0)
    return g.op("MULTIPLY", g.op("MAXIMUM", trait(0.135, 0.030), g.op("MULTIPLY", trait(0.27, 0.020), 0.7)), bouts)


def gravure_lame(g):
    """graduations d'un instrument de mesure : un trait tous les 5 mm, un long sur cinq, et un filet le long du biseau."""
    an, pv = g.attr("an"), g.attr("pv")
    proche = lambda x, l: g.plage(g.op("PINGPONG", x, 0.5), l * 0.5, l, 1.0, 0.0)
    bande = lambda a, b: g.op("MULTIPLY", g.op("GREATER_THAN", pv, a), g.op("LESS_THAN", pv, b))
    court = g.op("MULTIPLY", proche(an, 0.10), bande(0.385, 0.47))
    long_ = g.op("MULTIPLY", proche(g.op("DIVIDE", an, 5.0), 0.022), bande(0.33, 0.47))
    filet = g.plage(g.op("ABSOLUTE", g.op("SUBTRACT", pv, 0.47)), 0.006, 0.014, 1.0, 0.0)
    return g.op("MAXIMUM", g.op("MAXIMUM", court, long_), filet)


def gravure_corde(g):
    return g.plage(triangle(g, g.attr("an"), 1.0), 0.0, 0.42, 1.0, 0.0)


def mat_cire(nom="RK_Cire"):
    g = Graphe(nom)
    n = g.bruit(g.coords(), 260.0, 3.0)
    ar, cr = masque_arete(g, 0.0010), masque_creux(g, 0.0022, 0.97, 0.60)
    col = g.melange(g.plage(n, 0.3, 0.7, 0.0, 0.30), lin(CIRE), lin(CIRE_OMBRE))
    col = g.melange(g.op("MULTIPLY", ar, 0.70), col, lin(CIRE_VIVE))
    col = g.melange(g.op("MULTIPLY", cr, 0.85), col, lin(CIRE_OMBRE))
    g.sortie(col, 0.0, g.plage(n, 0.3, 0.7, 0.33, 0.40))
    g.bosse(n, 0.12, 0.0004)
    return g.m


def mat_cuir(nom="RK_Cuir"):
    g = Graphe(nom)
    v = g.coords()
    grain = g.voronoi(v, 900.0, "DISTANCE_TO_EDGE").outputs["Distance"]
    n = g.bruit(v, 90.0, 3.0)
    ar, cr = masque_arete(g, 0.0024, 0.97, 0.80), masque_creux(g, 0.0040, 0.96, 0.55)
    col = g.melange(g.plage(n, 0.3, 0.7, 0.0, 0.35), lin(CUIR), lin(CUIR_OMBRE))
    col = g.melange(g.op("MULTIPLY", ar, 0.55), col, lin(CUIR_VIF))
    col = g.melange(g.op("MULTIPLY", cr, 0.85), col, lin(CUIR_OMBRE))
    # galon d'or brodé le long du dos : deux filets et une file d'amandes (la paupière close du Juge)
    geo = g.nd("ShaderNodeNewGeometry")
    sp, sn = g.nd("ShaderNodeSeparateXYZ"), g.nd("ShaderNodeSeparateXYZ")
    g.l.new(geo.outputs["Position"], sp.inputs[0])
    g.l.new(geo.outputs["True Normal"], sn.inputs[0])
    x = g.op("ABSOLUTE", sp.outputs[0])
    dos = g.op("MULTIPLY", g.op("GREATER_THAN", sn.outputs[1], 0.35), g.op("GREATER_THAN", sp.outputs[2], -0.0795))
    filet = g.plage(g.op("ABSOLUTE", g.op("SUBTRACT", x, 0.0052)), 0.00034, 0.00050, 1.0, 0.0)
    w = g.op("PINGPONG", g.op("ADD", sp.outputs[2], 1.0), 0.0052)                                  # 0 .. 5,2 mm .. 0 : pas de 10,4 mm
    u = g.op("DIVIDE", g.op("SUBTRACT", w, 0.0026), 0.0026)                                        # -1..1 dans chaque amande
    bord = g.op("MULTIPLY", g.op("SUBTRACT", 1.0, g.op("MULTIPLY", u, u)), 0.0031)
    ec = g.op("SUBTRACT", x, bord)
    amande = g.plage(g.op("ABSOLUTE", ec), 0.00030, 0.00046, 1.0, 0.0)
    grain_ = g.plage(g.op("SQRT", g.op("ADD", g.op("MULTIPLY", x, x), g.op("POWER", g.op("SUBTRACT", w, 0.0026), 2.0))), 0.00075, 0.00095, 1.0, 0.0)
    fil = g.op("MULTIPLY", g.op("MAXIMUM", g.op("MAXIMUM", filet, amande), grain_), dos)
    col = g.melange(fil, col, lin((226, 168, 78)))
    g.sortie(col, fil, g.plage(fil, 0.0, 1.0, g.plage(n, 0.3, 0.7, 0.56, 0.64), 0.42))
    g.bosse(g.op("ADD", g.op("MULTIPLY", g.plage(grain, 0.0, 0.10, 0.0, 1.0), 0.45), g.op("MULTIPLY", fil, 1.2)), 0.35, 0.0003)
    return g.m


def creer_materiaux():
    return {
        "Noir": mat_marbre_noir(),
        "Blanc": mat_marbre_blanc(),
        "Or": mat_or(),
        "OrPaupiere": mat_or("RK_OrPaupiere", OR_PAUPIERE, rugo=0.37, rel=gravure_paupiere),
        "OrCorde": mat_or("RK_OrCorde", rel=gravure_corde),
        "OrLame": mat_or("RK_OrLame", (223, 159, 66), (112, 64, 20), (246, 196, 104), 0.38, rel=gravure_lame),
        "OrFil": mat_or("RK_OrFil", (232, 172, 82), (166, 106, 40), (250, 208, 126), 0.37),
        "Cire": mat_cire(),
        "Cuir": mat_cuir(),
        "Ame": mat_simple("RK_Ame", (46, 42, 48), 0.0, 0.65),
        "Puits": mat_simple("RK_Puits", PUITS, 0.0, 0.55, 0.04),
        "Iris": mat_lueur("RK_Iris", LUMIERE, 1.0),
        "Pupille": mat_simple("RK_Pupille", PUPILLE, 0.0, 0.45),
        "Lame": mat_lueur("RK_LueurLame", LUMIERE, 0.6),
        "Fissure": mat_lueur("RK_LueurFissure", LUMIERE_COEUR, 0.0),
    }


# =================================================================== COTES (mm)
ZB = 60.0                              # axe du canon = chambre du haut
OFF_CH = 13.5                          # rayon du cercle des chambres
ZC = ZB - OFF_CH                       # 46.5 : axe du barillet
CY0, CY1 = -42.5, 5.5                  # face avant / arrière du barillet
R_BAR = 21.2
R_CH = 4.7
R_FEN = 24.2                           # fenêtre du barillet (sceaux compris)
VISEE_Z = 88.8
Z_CRAN, Y_CRAN = 84.2, 10.0
Z_GUIDON, Y_GUIDON = 88.5, -219.0
Y_TIGE1 = -55.0
R_TIGE = 2.1
PRISE = Vector((0.0, 0.028, -0.014))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DETENTE = Vector((0.0, -0.0075, 0.0115))
AXE_GRUE = Vector((0.0090, -0.0455, 0.0140))
BOUT = Vector((0.0, -0.235, ZB / 1000))
CAM_ADS = Vector((0.0, 0.3367, VISEE_Z / 1000))
Y_FLEAU = -77.0                        # le collier du fléau, juste devant la carcasse
# --- maillet (abattu) : tête cylindrique d'axe Y
M_C, M_R = (27.5, 67.0), 7.6           # centre (y, z), rayon
M_Y0, M_Y1 = 14.9, 41.0                # face de frappe, face arrière

# --- OEIL (flanc gauche ; le droit est le miroir)
O_C = Vector((14.3, 23.4, 46.4))       # point de l'axe des coins, au milieu
_az, _el, _ro = math.radians(60.0), math.radians(14.0), math.radians(11.0)
O_N = Vector((math.cos(_el) * math.sin(_az), math.cos(_el) * math.cos(_az), math.sin(_el)))      # vers où il regarde
_h = Vector((math.cos(_az), -math.sin(_az), 0.0))                                                # vers le coin avant
_v = Vector((-O_N.z * math.sin(_az), -O_N.z * math.cos(_az), math.cos(_el)))                     # vers le haut
O_U = (_h * math.cos(_ro) + _v * math.sin(_ro)).normalized()                                     # coin avant plus haut : sévère
O_V = (_v * math.cos(_ro) - _h * math.sin(_ro)).normalized()
O_L, O_R, O_RB = 17.0, 11.0, 4.2       # demi-longueur, rayon au milieu, rayon aux coins
EP_P = 1.3                             # épaisseur d'une paupière
HAUT = dict(bord=24.0, span=68.0, clos=-24.0, ouvert=14.0)     # degrés autour de l'axe des coins
BAS = dict(bord=26.0, span=64.0, clos=-26.0, ouvert=19.0)
CREUX_BORD = 6.0                       # la ligne close descend un peu au milieu (degrés)
O_DV = -0.5                            # centre de l'iris, le long de V


def miroir_v(v, cote):
    return Vector((v.x * cote, v.y, v.z))


def r_oeil(s):
    return O_RB + (O_R - O_RB) * max(0.0, 1.0 - abs(s / O_L) ** 2.2) ** 0.95


def pt_oeil(cote, s, phi_deg, rho):
    """point du fuseau : abscisse s le long des coins, angle phi (0 = vers l'avant de l'oeil, + = haut), distance rho à l'axe."""
    a = math.radians(phi_deg)
    p = O_C + O_U * s + (O_N * math.cos(a) + O_V * math.sin(a)) * rho
    return miroir_v(p, cote) / 1000.0


def pt_plan(cote, s, t, h):
    p = O_C + O_U * s + O_V * t + O_N * h
    return miroir_v(p, cote) / 1000.0


# =================================================================== CONSTRUCTION
MAT.update(creer_materiaux())
if EN_DIRECT:
    B["montrer"](Vector((0.0, -0.08, 0.005)), 0.52)
print("matériaux prêts (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 1) CARCASSE : le capuchon, sculpté par champ de distance
PROFIL_C = [(-67, 70), (-60, 74), (-48, 77.5), (-32, 80), (-12, 81.2), (4, 81.5), (13, 80.5), (21, 75), (29, 68), (36, 61), (42, 53.5), (46.4, 45),
            (49.0, 36), (50.0, 27), (49.4, 15), (47, 4), (40, -2), (28, -4), (14, 0.5), (6, 4.5), (-10, 6), (-26, 6.5), (-38, 7.5),
            (-46, 10.5), (-53, 16.5), (-59, 25), (-64, 35), (-68, 45), (-70, 52)]
TROU_C = [(-44, 17.5), (-48.5, 20.5), (-52.5, 28), (-55.5, 37), (-58.2, 45), (-58.6, 50), (-55, 53.5), (-40, 53.5), (-36, 40), (-36, 19)]
# ourlet du capuchon : une ligne lisse qui part du fronton, longe la gorge du maillet, passe derrière l'oeil et descend au collet
OURLET = [(9.6, 4.0, 79.6), (10.4, 11.0, 78.0), (11.6, 18.0, 73.6), (12.2, 25.0, 68.0), (12.0, 32.0, 61.6), (11.0, 38.6, 54.4), (9.8, 43.6, 46.6), (9.2, 46.6, 38.6), (9.4, 48.2, 32.0), (9.9, 48.8, 27.0)]
PAS_SDF = float(os.environ.get("RK_PAS", "0.45"))
TRI_CARCASSE = int(os.environ.get("RK_TRI_CARCASSE", "3300"))
# coupe carcasse / robe : la ligne du collet
COL_A, COL_B = Vector((12.5, 2.5)), Vector((49.6, 27.0))


def pli(e, premier, periode):
    """étoffe repliée : chaque pli monte sec puis redescend doucement (0..1)."""
    f = np.mod((e - premier) / periode, 1.0)
    return np.where(f < 0.20, rampe_np(f, 0.0, 0.20), (1.0 - np.clip((f - 0.20) / 0.80, 0.0, 1.0)) ** 1.25)


def champ_carcasse():
    lo, hi = (0.0, -76.0, -10.0), (32.0, 56.0, 90.0)
    X, Y, Z = axes_grille(lo, hi, PAS_SDF)
    # corps : profil extrudé, demi-largeur variable, arêtes très arrondies
    prof = dist_poly([tuple(p) for p in spline(PROFIL_C, 5, ferme=True)], Y, Z)
    prof = smax(prof, -dist_poly([tuple(p) for p in spline(TROU_C, 5, ferme=True)], Y, Z), 2.0)
    W = 8.4 + 3.4 * rampe_np(Y, -6.0, 26.0) * rampe_np(Z, 74.0, 52.0) + 0.9 * rampe_np(Z, 24.0, 8.0) * rampe_np(Y, 10.0, -20.0)
    W = np.maximum(W, 8.4 + 3.0 * rampe_np(Y, 7.0, 13.0) * rampe_np(Z, 48.0, 58.0))        # joues du capuchon, de part et d'autre du maillet
    d = smax(prof, X - W, 4.5)
    # bague où naît la colonne
    ca = np.maximum(np.sqrt(X ** 2 + (Z - ZB) ** 2) - 11.4, np.maximum(-68.0 - Y, Y + 60.0))
    d = smin(d, ca, 3.0)
    # capuchon : un ellipsoïde tourné vers l'arrière-gauche, coupé net derrière le barillet
    qx, qy, qz = X - O_C.x, Y - O_C.y, Z - O_C.z
    s = qx * O_U.x + qy * O_U.y + qz * O_U.z
    t = qx * O_V.x + qy * O_V.y + qz * O_V.z
    n = qx * O_N.x + qy * O_N.y + qz * O_N.z
    cap = dist_ellipsoide((s, t - 1.0, n + 3.8), (25.0, 20.0, 14.8))
    cap = smax(cap, 8.4 - Y, 1.0)
    d = smin(d, cap, 8.0)
    # plis : l'arcade au-dessus de l'oeil, puis deux longs plis qui tombent droit derrière lui jusqu'à la robe
    G = [tuple(p) for p in spline(OURLET, 3)]
    m = len(G)
    boudin = dist_tube(X, Y, Z, G, [2.5] * m)
    tt = np.where(t > 0.0, t, 0.22 * t)
    k0 = np.sqrt((s / 20.0) ** 2 + (tt / 13.4) ** 2) + 1e-6
    e = (k0 - 1.0) * 13.4 * np.where(t > 0.0, 1.0, 1.25)
    masque = rampe_np(e, 0.6, 2.6) * rampe_np(Y, 9.0, 15.0) * rampe_np(boudin, 0.0, 2.5) * rampe_np(X, 8.0, 11.0) * rampe_np(Z, 78.0, 70.0) \
        * np.where(t > -3.0, 1.0, rampe_np(s, 8.0, -4.0)) * rampe_np(Z, 4.0, 18.0)
    masque = masque * (1.0 - 0.45 * rampe_np(t, -2.0, 6.0)) * (1.0 - rampe_np(t, 2.0, 7.0) * rampe_np(Y, 21.0, 14.0))
    masque = masque * (1.0 - rampe_np(t, -3.0, -8.0) * float(os.environ.get("RK_PLIS", "1.0")))      # rien sous l'oeil : le pli y finissait en copeau
    d = d - 2.0 * pli(e, 1.6, 6.4) * masque
    # orbite : creux en amande évasé
    H = 10.9 * np.clip(1.0 - (np.abs(s) / 19.5) ** 2, 0.0, 1.0) ** 0.9
    fond = np.sqrt(np.maximum(0.0, (4.0 + 7.0 * np.clip(1.0 - (np.abs(s) / 17.0) ** 2, 0, 1)) ** 2 - np.minimum(np.abs(t), 9.0) ** 2 * 0.8))
    evase = np.abs(t) - H - 1.2 - 0.75 * np.maximum(0.0, n - fond)
    d = smax(d, -np.maximum(evase * 0.8, fond - 1.0 - n), 1.6)
    # ourlet : un boudin lisse, au bord de la gorge
    d = smin(d, boudin, 3.0)
    # gorge du maillet : tout ce que sa tête balaie, ouverte vers le haut et vers l'arrière
    gorge = None
    for k in range(28):                       # armé 24 deg + 30 deg de plus à l'inspection (AnimsReckoning) = 54 deg
        a = math.radians(-54.4 * k / 27)
        c, si = math.cos(a), math.sin(a)
        ry, rz = Y - AXE_CHIEN.y * 1000, Z - AXE_CHIEN.z * 1000
        yy, zz = AXE_CHIEN.y * 1000 + c * ry + si * rz, AXE_CHIEN.z * 1000 - si * ry + c * rz      # repère du maillet abattu
        q = np.maximum(np.sqrt(X ** 2 + (zz - M_C[1]) ** 2) - (M_R + 1.3), 14.2 - yy)
        q = np.maximum(q, yy - 75.0)
        gorge = q if gorge is None else smin(gorge, q, 1.2)
    dessus = np.maximum(np.maximum(X - (M_R + 1.3), 14.2 - Y), M_C[1] - Z)
    gorge = np.minimum(gorge, dessus)
    d = smax(d, -gorge, 2.2)
    # passage du sceau du haut quand le barillet bascule : arc autour de l'axe de la grue
    q = np.maximum(np.sqrt((X - AXE_GRUE.x * 1000) ** 2 + (Z - AXE_GRUE.z * 1000) ** 2) - 57.8, 60.0 - Z)
    d = smax(d, -np.maximum(q, np.maximum(CY0 - 0.4 - Y, Y - CY1 - 1.8)), 0.4)
    # bas : coupe franche sous le collet
    c = (COL_B - COL_A).normalized()
    plan = -((Y - COL_A.x) * -c.y + (Z - COL_A.y) * c.x) - 0.4
    d = np.where(Y > 9.0, smax(d, plan, 0.8), d)
    return d, lo


MANCHE = [(16.8, 40.0), (17.2, 36.6), (21.0, 35.4), (24.8, 36.6), (25.4, 41.0), (26.2, 47.0), (28.2, 54.0), (29.0, 60.5), (23.0, 61.5),
          (21.6, 55.0), (18.4, 47.0)]


def contour_balaye(profil, marge=0.7):
    """volume balayé par le manche du maillet, de abattu à armé puis levé à l'inspection (54 deg), en m."""
    pts = []
    for k in range(13):
        t = -math.radians(54.4) * k / 12
        c, s = math.cos(t), math.sin(t)
        for (y, z) in profil:
            ry, rz = y - AXE_CHIEN.y * 1000, z - AXE_CHIEN.z * 1000
            yy, zz = AXE_CHIEN.y * 1000 + c * ry - s * rz, AXE_CHIEN.z * 1000 + s * ry + c * rz
            for k2 in range(8):
                a = math.pi * k2 / 4
                pts.append(((yy + marge * math.cos(a)) / 1000, (zz + marge * math.sin(a)) / 1000))
    return enveloppe(pts)


def _coupe_1(bm):
    bm_cyl(bm, R_FEN / 1000, (CY0 - 0.9) / 1000, (CY1 + 2.3) / 1000, (0.0, ZC / 1000), seg=40)   # fenêtre du barillet
    bm_boite(bm, (0.0040, -0.0488, 0.0060), (0.05, -0.0428, 0.0400))                               # logement de la grue
    bm_prisme(bm, contour_balaye(MANCHE), -0.0032, 0.0032)                                         # fente du manche
    bm_boite(bm, (-0.0032, -0.0135, -0.0020), (0.0032, 0.0020, 0.0165))                            # fente de la détente


def _coupe_2(bm):
    bm_boite(bm, (-0.0052, -0.0488, 0.0380), (0.05, -0.0428, 0.0530))                              # moyeu de la grue


def _cavite(bm, cote):
    """logement des paupières : fuseau un peu plus large, ouvert vers l'avant de l'oeil."""
    secs = []
    for s in (-O_L - 0.8, -14.5, -10.5, -5.5, 0.0, 5.5, 10.5, 14.5, O_L + 0.8):
        ro = r_oeil(max(-O_L, min(O_L, s))) + 0.95
        ph = [-116 + 232 * k / 10 for k in range(11)]
        secs.append([pt_oeil(cote, s, a, ro if abs(a) > 75 else ro + 3.0 * (1 - (a / 75) ** 2)) for a in ph])
    bm_loft(bm, secs)


def tailler(me, constructeurs):
    """coupes franches (booléens exacts) dans la sculpture DENSE : un maillage propre, donc jamais de copeau."""
    o = bpy.data.objects.new("tmp_taille", me)
    COLL.objects.link(o)
    outils = []
    for f in constructeurs:
        bm = bmesh.new()
        f(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mc = bpy.data.meshes.new("tmp_outil")
        bm.to_mesh(mc)
        bm.free()
        c = bpy.data.objects.new("tmp_outil", mc)
        COLL.objects.link(c)
        outils.append(c)
        m = o.modifiers.new("Coupe", "BOOLEAN")
        m.operation, m.object = "DIFFERENCE", c
        try:
            m.solver = "MANIFOLD"                              # sculpture étanche : rapide et sans copeau
        except TypeError:
            m.solver = "EXACT"
    vl = SCENE.view_layers[0]
    vl.update()
    out = bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph), depsgraph=vl.depsgraph)
    for x in [o] + outils:
        bpy.data.objects.remove(x, do_unlink=True)
    print("taille : %d -> %d faces (%.1f s)" % (len(me.polygons), len(out.polygons), time.time() - T0))
    return out


def dater(me, angle):
    """arêtes vives au-delà de « angle » degrés."""
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(angle))
    bm.to_mesh(me)
    bm.free()


_champ, _lo = champ_carcasse()
_, ME_PLEIN = alleger("Capuchon", mailler_champ("Carcasse", _champ, _lo, PAS_SDF), 3000, lissages=2)
SURF = Surface(ME_PLEIN)                                       # surface où l'on pose les moulures (avant les coupes)
ME_DENSE = tailler(ME_PLEIN, [_coupe_1, _coupe_2, miroir(_cavite)])
ME_LEGER, _ = alleger("Carcasse", ME_DENSE, TRI_CARCASSE, lissages=0, symetrie=False)
dater(ME_DENSE, 48)
carcasse = piece("Carcasse", lambda bm: bm.from_mesh(ME_LEGER), "Corps_Carcasse", "Noir", vif=52)
if not EN_DIRECT and ETAPES == "tout":
    piece("Dense", lambda bm: bm.from_mesh(ME_DENSE), "DENSE", "Noir", vif=48)
print("carcasse (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 2) OEIL : amande d'or, globe, paupières, iris, pupille
PAUPIERES = []                          # -> fiche.json


def _amande(bm, cote):
    """deux arcs d'or moulurés qui se rejoignent aux coins ; l'arcade du haut est plus forte."""
    Lr = 18.7
    N = 14
    for sens, Hm, k in ((1, 10.9, 1.18), (-1, 10.2, 0.95)):
        pts, nor = [], []
        for i in range(N + 1):
            s = Lr * math.sin(math.pi / 2 * (2 * i / N - 1))
            t = sens * Hm * max(0.0, 1.0 - (abs(s) / Lr) ** 2) ** 0.92
            ro = r_oeil(max(-O_L, min(O_L, s))) + 1.95
            h = math.sqrt(max(0.5, ro * ro - t * t))
            pts.append(pt_plan(cote, s, t, h))
            nor.append(miroir_v((O_N * 0.5 + (O_N * h + O_V * t) / ro).normalized(), cote))
        prof = [(-1.9, -0.5), (-1.9, 0.35), (-1.1, 1.4), (0.4, 1.4), (1.1, 0.4), (1.9, -1.8)]      # bord intérieur au ras des paupières, bord extérieur noyé dans le marbre
        prof = [(a * k * (1 if sens * cote > 0 else -1) / 1000, b * k / 1000) for a, b in prof]
        ech = [0.62 + 0.38 * math.sin(math.pi * i / N) ** 0.7 for i in range(N + 1)]
        balayer(bm, pts, nor, prof, ech)


def _amande_nette(bm):
    """le coin arrière de l'amande passe sous l'ourlet : coupé là, sinon il ressort dans la gorge du maillet."""
    for cote in (1.0, -1.0):
        b2 = bmesh.new()
        _amande(b2, cote)
        r = bmesh.ops.bisect_plane(b2, geom=b2.verts[:] + b2.edges[:] + b2.faces[:], plane_co=(0.0097 * cote, 0, 0), plane_no=(-cote, 0, 0), clear_outer=True)
        bmesh.ops.holes_fill(b2, edges=[e for e in b2.edges if e.is_boundary], sides=0)
        me = bpy.data.meshes.new("tmp_amande")
        b2.to_mesh(me)
        b2.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)


piece("Amande", _amande_nette, "Corps_Moulures", "Or", vif=50)


def vers(bm, faces, n):
    """coque ouverte à enroulement régulier : la retourne si elle tourne le dos à n (Roblox ne dessine pas les dos)."""
    s = 0.0
    for f in faces:
        f.normal_update()
        s += f.normal.dot(n) * f.calc_area()
    if s < 0:
        for f in faces:
            f.normal_flip()


def _globe(bm, cote):
    secs = []
    for i in range(9):
        s = (O_L - 0.8) * math.sin(math.pi / 2 * (2 * i / 8 - 1))
        ro = r_oeil(max(-O_L, min(O_L, s))) - 1.9
        secs.append([pt_oeil(cote, s, -80 + 160 * k / 5, ro) for k in range(6)])
    bm_loft(bm, secs)


def _puits(bm, cote):
    n = miroir_v(O_N, cote)
    c = pt_plan(cote, 0.0, O_DV, 0.0)
    bm_rev_axe(bm, [(0.0012, 0.0086), (0.0070, 0.0088), (0.0140, 0.0093)], 20, c, n)


globe = piece("Globe", miroir(_globe), "Corps_Globes", "Blanc", vif=50)
couper(globe, miroir(_puits), mat="Puits")


def _coiffe(bm, cote):
    """bosse de marbre dans la gorge du maillet : elle coiffe la pointe arrière des paupières, qui y affleurait en or."""
    PH = [62 + 236 * k / 7 for k in range(8)]

    def bord(p):                                             # jamais dans la fente du manche (3,2 mm de demi-largeur)
        return (cote * max(0.0030, p[0] * cote), p[1], p[2])
    secs = [[bm.verts.new(bord(pt_oeil(cote, s, a, r_oeil(max(s, -O_L)) * f + j))) for a in PH] for s, f, j in ((-13.4, 1.0, 0.8), (-15.4, 1.0, 0.8), (-17.6, 1.0, 0.7), (-19.3, 0.5, 0.2))]
    faces = [bm.faces.new((A_[k], B_[k], B_[k + 1], A_[k + 1])) for A_, B_ in zip(secs, secs[1:]) for k in range(7)]
    faces.append(bm.faces.new(secs[-1]))
    vers(bm, faces[:21], Vector(pt_oeil(cote, -14.0, 180, 5.0)) - Vector(pt_oeil(cote, -14.0, 0, 5.0)))
    vers(bm, faces[21:], Vector(pt_oeil(cote, -20.0, 0, 0.0)) - Vector(pt_oeil(cote, -10.0, 0, 0.0)))


piece("Coiffe", miroir(_coiffe), "Corps_Globes", "Noir", vif=60, recalc=False)


def paupiere(bm, cote, k, sens):
    """coque : section dans le plan perpendiculaire à l'axe des coins ; elle glisse sur elle-même quand elle tourne."""
    LU, LV = couche(bm, "pu"), couche(bm, "pv")
    rings = []
    N = 12
    for i in range(N + 1):
        s = O_L * math.sin(math.pi / 2 * (2 * i / N - 1))
        ro = r_oeil(s)
        c = CREUX_BORD * (1.0 - (s / O_L) ** 2)
        b = sens * (k["bord"] - 0.25) - c                    # bord : la ligne close est la même courbe pour les deux
        sec = []
        for d, r in ((0.0, ro - 0.42), (3.5, ro), (20.0, ro), (43.0, ro), (k["span"], ro), (k["span"], ro - EP_P),
                     (32.0, ro - EP_P), (0.0, ro - EP_P)):
            v = bm.verts.new(pt_oeil(cote, s, b + sens * d, r))
            v[LU], v[LV] = s / O_L, (d / 100.0 if r > ro - 1.0 else 0.5)
            sec.append(v)
        rings.append(sec)
    m = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for j in range(m):
            bm.faces.new((A_[j], A_[(j + 1) % m], B_[(j + 1) % m], B_[j]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


R_IRIS = 6.4
H_IRIS, FLECHE = 3.8, 2.8               # hauteur du bord au-dessus de l'axe des coins ; bombé (plat au centre, plongeant au bord)
hz_iris = lambda r: H_IRIS + FLECHE * (1 - (abs(r) / R_IRIS) ** 4)


def _iris(bm, cote):
    """disque de lumière bombé dont le bord se découpe en 20 rayons courts et pointus : le puits sombre passe entre eux."""
    n = miroir_v(O_N, cote)
    c = pt_plan(cote, 0.0, O_DV, 0.0)
    u = miroir_v(O_U, cote)
    w = n.cross(u)
    NR = 20

    def pt(r, a, h=0.0):
        return bm.verts.new(c + n * (hz_iris(r) + h) / 1000 + (u * math.cos(a) + w * math.sin(a)) * r / 1000)
    bord, dessous, milieu = [], [], []
    for k in range(NR):
        a0 = 2 * math.pi * (k + 0.5) / NR
        for r, da in ((5.0, -0.5), (R_IRIS, 0.0)):
            a = a0 + da * 2 * math.pi / NR
            bord.append(pt(r, a))
            dessous.append(pt(r, a, -0.8))
        milieu.append(pt(2.7, a0 - math.pi / NR))
    ctr = pt(0.0, 0.0)
    m = len(bord)
    for k in range(NR):
        j, a = (k + 1) % NR, 2 * k
        bm.faces.new((ctr, milieu[k], milieu[j]))
        bm.faces.new((milieu[k], bord[a], bord[(a + 2) % m], milieu[j]))
        bm.faces.new((bord[a], bord[a + 1], bord[(a + 2) % m]))
    for k in range(m):
        bm.faces.new((bord[k], dessous[k], dessous[(k + 1) % m], bord[(k + 1) % m]))
    bm.normal_update()
    vers(bm, list(bm.faces), n)


def _pupille(bm, cote):
    """fente verticale en amande : une lentille symétrique dont le centre affleure au-dessus de l'iris ; le jeu la rétrécit
    autour de ce centre (0,53 à 1,12), elle ne s'enfonce donc jamais dans le disque."""
    N, c = 14, hz_iris(0) + 0.16
    haut, bas = [], []
    for k in range(N):
        a = 2 * math.pi * k / N
        t = 4.0 * math.sin(a)
        s = 1.35 * math.copysign(abs(math.cos(a)) ** 1.3, math.cos(a))
        haut.append(bm.verts.new(pt_plan(cote, s, O_DV + t, c + 0.09)))
        bas.append(bm.verts.new(pt_plan(cote, s, O_DV + t, c - 0.09)))
    h, b = bm.verts.new(pt_plan(cote, 0.0, O_DV, c + 0.50)), bm.verts.new(pt_plan(cote, 0.0, O_DV, c - 0.50))
    for k in range(N):
        j = (k + 1) % N
        bm.faces.new((haut[k], haut[j], h))
        bm.faces.new((haut[j], haut[k], bas[k], bas[j]))
        bm.faces.new((bas[j], bas[k], b))


for cote, lettre in ((1.0, "G"), (-1.0, "D")):
    n_, v_ = miroir_v(O_N, cote), miroir_v(O_V, cote)
    for suf, k, sens in (("H", HAUT, 1.0), ("B", BAS, -1.0)):
        nom = "Paupiere_%s_%s" % (lettre, suf)
        piece(nom, lambda bm, cote=cote, k=k, sens=sens: paupiere(bm, cote, k, sens), nom, "OrPaupiere", vif=50)
        PAUPIERES.append(dict(nom=nom, point=miroir_v(O_C, cote) / 1000.0, axe=(n_.cross(v_) * sens).normalized(), clos_deg=k["clos"],
                              ouvert_deg=k["ouvert"]))
    piece("Iris_" + lettre, lambda bm, cote=cote: _iris(bm, cote), "Iris_" + lettre, "Iris", vif=50, recalc=False)
    piece("Pupille_" + lettre, lambda bm, cote=cote: _pupille(bm, cote), "Pupille_" + lettre, "Pupille", vif=50)
print("oeil (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 3) CANON : la colonne
Y_COL0, Y_COL1 = -84.0, -219.0


def r_col(y):
    """galbe (entasis) de la colonne."""
    t = (y - Y_COL0) / (Y_COL1 - Y_COL0)
    return 8.7 - 1.0 * t + 0.35 * math.sin(math.pi * t)


mmp = lambda prof: [(a / 1000, r / 1000) for a, r in prof]


def tour(bm, prof, seg, centre, mat=0):
    """profil OUVERT [(y, r)] en mm tourné autour d'un axe parallèle à Y : ni fond ni bouchons (ils seraient cachés)."""
    cx, cz = centre
    R = [[bm.verts.new((cx + r / 1000 * math.sin(2 * math.pi * k / seg), y / 1000, cz + r / 1000 * math.cos(2 * math.pi * k / seg))) for k in range(seg)] for y, r in prof]
    for A_, B_ in zip(R, R[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new((A_[k], A_[j], B_[j], B_[k])).material_index = mat
    return R



def _fut(bm):
    """fût à 12 cannelures à arêtes plates, qui meurent en arrondi aux deux bouts."""
    NC, sub = 12, (0.0, 0.13, 0.30, 0.565, 0.83)
    prof = {0.0: 0.0, 0.13: 0.0, 0.30: 1.05, 0.565: 1.75, 0.83: 1.05}
    ys = [Y_COL0, Y_COL0 - 2.0, Y_COL0 - 6.0, -152.0, Y_COL1 + 8.0, Y_COL1 + 4.0, Y_COL1 + 2.0, Y_COL1]
    rings = []
    for y in ys:
        b = min(Y_COL0 - y, y - Y_COL1)
        f = 0.0 if b < 2.0 - 1e-6 else math.sqrt(max(0.0, 1.0 - (1.0 - min(1.0, (b - 1.0) / 6.0)) ** 2))
        ring = []
        for k in range(NC):
            for u in sub:
                a = 2 * math.pi * (k + u - 0.065) / NC
                r = r_col(y) - prof[u] * f
                ring.append(bm.verts.new((r * math.sin(a) / 1000, y / 1000, (ZB + r * math.cos(a)) / 1000)))
        rings.append(ring)
    m = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(m):
            bm.faces.new((A_[k], A_[(k + 1) % m], B_[(k + 1) % m], B_[k]))


piece("Fut", _fut, "Corps_Canon", "Blanc", vif=28)
CB = (0.0, ZB / 1000)


def _base_or(bm):
    """base de la colonne : tore d'or, gorge, puis gorge lisse où tourne le collier du fléau, puis astragale."""
    tour(bm, [(-66.0, 11.0), (-66.0, 12.6), (-67.4, 13.6), (-69.4, 13.4), (-71.2, 10.9), (-73.0, 11.2), (-73.0, 8.8)], 22, CB)
    tour(bm, [(-81.0, 8.8), (-81.0, 10.8), (-82.4, 11.6), (-83.8, 10.4), (-85.6, 8.3)], 22, CB)


piece("Base_Or", _base_or, "Corps_Canon", "Or", vif=40, recalc=True)
piece("Gorge", lambda bm: tour(bm, [(-72.6, 9.0), (-81.4, 9.0)], 20, CB), "Corps_Canon", "Blanc", vif=40)


def _chapiteau(bm):
    """bouche : astragale, corbeille évasée ceinte de huit feuilles lisses, tailloir ROND (jamais une croix ni des oreilles), tore autour de l'âme."""
    tour(bm, [(-215.6, 7.2), (-215.6, 8.6), (-217.0, 9.9), (-218.6, 9.4), (-219.6, 8.0), (-224.0, 8.3), (-228.6, 10.6), (-229.4, 12.3), (-230.2, 13.0), (-231.6, 13.0),
              (-232.4, 12.1), (-232.6, 9.4), (-234.4, 8.9), (-235.0, 7.6), (-235.0, 6.0), (-234.2, 5.1)], 24, CB)
    o = Vector((0.0, 0.0, ZB / 1000))
    for q in range(8):
        b = 2 * math.pi * (q + 0.5) / 8
        e2, s2 = Vector((math.cos(b), 0.0, math.sin(b))), Vector((-math.sin(b), 0.0, math.cos(b)))
        P = lambda y, r, l: bm.verts.new(o + Vector((0, y / 1000, 0)) + e2 * (r / 1000) + s2 * (l / 1000))
        L = [[P(y, r0, -l), P(y, r1, 0.0), P(y, r0, l)] for y, r0, r1, l in
             ((-219.4, 8.0, 8.8, 2.7), (-223.6, 8.7, 9.9, 2.9), (-227.0, 10.8, 12.0, 2.3), (-228.2, 13.0, 13.7, 1.1))]
        for A_, B_ in zip(L, L[1:]):
            for k in range(2):
                bm.faces.new((A_[k], A_[k + 1], B_[k + 1], B_[k]))
        dos = [[bm.verts.new(v.co + Vector((0, -0.00008, 0)) - e2 * 0.00006) for v in r] for r in L]       # revers de la pointe
        for A_, B_ in zip(dos, dos[1:]):
            for k in range(2):
                bm.faces.new((A_[k], A_[k + 1], B_[k + 1], B_[k])).material_index = 7


def orienter(bm, axe_c):
    """normales vers l'extérieur d'un axe parallèle à Y (coques ouvertes)."""
    for f in bm.faces:
        f.normal_update()
        c = f.calc_center_median()
        r = Vector((c.x - axe_c[0], 0.0, c.z - axe_c[1]))
        n = f.normal
        s = -n.y if c.y < -0.2343 else n.dot(r.normalized()) + (0.3 * -n.y if c.y < -0.2300 else 0.6 * n.y if c.y > -0.2166 else 0.0)
        if f.material_index == 7:
            s, f.material_index = -s, 0
        if s < 0:
            f.normal_flip()


piece("Chapiteau", lambda bm: (_chapiteau(bm), orienter(bm, CB)), "Corps_Canon", "Or", vif=38, recalc=False)
# âme : le tube qu'on voit dans la bouche (faces vers l'intérieur) et son fond
piece("Ame", lambda bm: bm_rev_axe(bm, mmp([(0.0, 5.3), (1.2, 4.8), (22.0, 4.8), (22.0, 0.0)]), 14, (0, -0.2344, ZB / 1000), (0, 1, 0)), "Corps_Canon", "Ame", vif=40)


def _guidon(bm):
    """gnomon : l'aiguille d'un cadran solaire, dressée sur son petit socle."""
    prof = [(Y_GUIDON - 3.2, 68.0), (Y_GUIDON - 2.0, 74.0), (Y_GUIDON - 1.5, Z_GUIDON - 0.7), (Y_GUIDON - 0.6, Z_GUIDON), (Y_GUIDON + 0.5, Z_GUIDON - 0.3), (Y_GUIDON + 3.4, 80.6), (Y_GUIDON + 7.4, 74.4),
            (Y_GUIDON + 13.5, 70.6), (Y_GUIDON + 15.0, 68.0)]
    bm_prisme(bm, [(a / 1000, b / 1000) for a, b in prof], -0.0012, 0.0012)
    bm_boite(bm, (-0.0024, (Y_GUIDON - 4.2) / 1000, 0.0666), (0.0024, (Y_GUIDON + 16.0) / 1000, 0.0698))


piece("Guidon", _guidon, "Corps_Canon", "Or", biseau=0.0005, segs=1, angle=30, vif=40)

# ------------------------------------------------------------------ 4) GLAIVE sous le canon + gouttière de lumière
LAME = [  # y, z haut, z bas, demi-épaisseur
    (-70.0, 45.4, 27.0, 2.9), (-80.0, 44.4, 28.0, 2.9), (-88.0, 45.8, 26.4, 2.8), (-100.0, 46.6, 25.2, 2.7), (-122.0, 46.0, 25.6, 2.6), (-148.0, 46.6, 23.8, 2.6),
    (-174.0, 47.8, 21.0, 2.6), (-196.0, 48.2, 19.4, 2.5), (-214.0, 47.0, 20.0, 2.4), (-229.0, 43.8, 23.0, 2.2), (-241.0, 39.6, 27.2, 1.7), (-250.0, 35.8, 31.0, 1.0)]
POINTE_L = (-256.0, 33.2)
GOUT = 1.75                             # demi-hauteur de la gouttière
Y_G0, Y_G1 = -84.0, -232.0


def section_lame(y, zh, zb, e):
    zc = lame_axe(y)
    g = GOUT * (min(1.0, 0.25 + (y - Y_G1) / 16.0) if Y_G1 < y < Y_G0 else 0.0)
    f = 0.95 * min(1.0, (y - Y_G1) / 9.0) if Y_G1 < y < Y_G0 else 0.0
    mh, mb = min(GOUT + 0.9, (zh - zc) * 0.28), min(GOUT + 0.9, (zc - zb) * 0.28)
    g = min(max(0.35, g), mh * 0.8, mb * 0.8)
    dem = [(0.0, zh), (e * 0.80, zc + (zh - zc) * 0.52), (e, zc + mh), (e - f, zc + g), (e - f, zc - g),
           (e, zc - mb), (e * 0.80, zc - (zc - zb) * 0.52), (0.0, zb)]
    pts = dem + [(-x, z) for x, z in reversed(dem[1:-1])]
    return [(x / 1000, y / 1000, z / 1000) for x, z in pts]


def lame_interp(y, i):
    L = LAME
    if y >= L[0][0]:
        return L[0][i]
    for a, b in zip(L, L[1:]):
        if b[0] <= y <= a[0]:
            t = (a[0] - y) / (a[0] - b[0])
            return a[i] + (b[i] - a[i]) * t
    return L[-1][i]


def lame_axe(y):
    """axe de la gouttière : une droite du talon à la pointe."""
    t = (y + 70.0) / (POINTE_L[0] + 70.0)
    return 36.2 + (POINTE_L[1] - 36.2) * t


def _lame(bm):
    dens = lisse_nd(LAME, 2)
    ys = [d for d in dens if not (abs(d[0] - Y_G0) < 1.2 or abs(d[0] - Y_G1) < 1.2 or abs(d[0] - Y_G1 - 9.0) < 1.5)]
    for y in (Y_G0 + 0.01, Y_G0 - 0.9, Y_G1 + 9.0, Y_G1 - 0.01):
        ys.append((y, lame_interp(y, 1), lame_interp(y, 2), lame_interp(y, 3)))
    ys.sort(key=lambda d: -d[0])
    LA, LB = couche(bm, "an"), couche(bm, "pv")
    rings = []
    for d in ys:                                              # biseaux des deux fils : or pâle poli ; le plat : or ancien gradué
        ring = [bm.verts.new(p) for p in section_lame(*d)]
        for v in ring:
            zc = lame_axe(d[0])
            v[LA] = -d[0] / 5.0
            v[LB] = abs(v.co.z * 1000 - zc) / max(0.1, (d[1] - zc) if v.co.z * 1000 > zc else (zc - d[2]))
        rings.append(ring)
    n = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(n):
            f = bm.faces.new((A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]))
            f.material_index = 1 if k in (0, 6, 7, 13) and B_[0].co.y < -0.082 else 0
    bm.faces.new(rings[0])
    p = bm.verts.new((0.0, POINTE_L[0] / 1000, POINTE_L[1] / 1000))
    for k in range(n):
        f = bm.faces.new((rings[-1][k], rings[-1][(k + 1) % n], p))
        f.material_index = 1 if k in (0, 6, 7, 13) else 0


piece("Lame", _lame, "Corps_Lame", ["OrLame", "OrFil"], vif=16)
for i in range(4):
    a, b = Y_G0 - 1.2 + (Y_G1 - Y_G0 + 2.4) * i / 4, Y_G0 - 1.2 + (Y_G1 - Y_G0 + 2.4) * (i + 1) / 4

    def _lueur(bm, a=a, b=b, i=i):
        for s in (1.0, -1.0):
            secs = []
            for y in ((a, b) if i < 3 else (a, Y_G1 + 9.0, b)):
                e, zc = lame_interp(y, 3), lame_axe(y)
                g = GOUT - 0.15
                g *= min(1.0, 0.22 + (y - Y_G1 + 1.2) / 16.0)
                secs.append([(s * x / 1000, y / 1000, z / 1000) for x, z in
                             ((e - 1.15, zc - g), (e - 0.55, zc - g * 0.8), (e - 0.20, zc), (e - 0.55, zc + g * 0.8), (e - 1.15, zc + g))])
            bm_loft(bm, secs)
    piece("Lueur_Lame_%d" % (i + 1), _lueur, "Lueur_Lame_%d" % (i + 1), "Lame", vif=0)


def _chape(bm):
    """gueule d'or qui tient le talon du glaive contre la console de la carcasse."""
    prof = [(-62.0, 5.6, 47.0, 25.0), (-64.0, 6.4, 48.2, 23.6), (-66.0, 6.4, 48.4, 23.2), (-67.0, 5.5, 47.4, 24.4), (-72.2, 5.0, 46.2, 24.6), (-73.4, 5.9, 46.9, 23.6),
            (-76.5, 5.9, 46.9, 23.4), (-77.6, 4.6, 46.0, 24.8)]
    secs = []
    for y, w, zh, zb in prof:
        zc, h = (zh + zb) / 2, (zh - zb) / 2
        secs.append([(w * math.copysign(abs(math.cos(a)) ** 0.6, math.cos(a)) / 1000, y / 1000, (zc + h * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))) / 1000)
                     for a in (2 * math.pi * k / 16 for k in range(16))])
    bm_loft(bm, secs)


piece("Chape", _chape, "Corps_Moulures", "Or", vif=35)
print("canon, glaive (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 5) BALANCE
CROCHET = (38.5, Y_FLEAU - 13.0, 62.6)


def _fleau(bm):
    tour(bm, [(Y_FLEAU + 3.6, 9.4), (Y_FLEAU + 3.6, 11.9), (Y_FLEAU + 2.2, 12.2), (Y_FLEAU + 1.4, 11.4), (Y_FLEAU - 1.4, 11.4), (Y_FLEAU - 2.2, 12.2), (Y_FLEAU - 3.6, 11.9), (Y_FLEAU - 3.6, 9.4)], 22, CB)
    recul = lambda x: Y_FLEAU - 13.0 * max(0.0, min(1.0, (x - 11.0) / 27.5)) ** 1.35       # les bras filent vers l'avant : jamais une croix, même vue du dessus
    for s in (1.0, -1.0):
        bras = [(10.6, 63.0, 2.4, 3.4), (16.0, 67.2, 2.3, 3.0), (23.0, 69.6, 2.1, 2.7), (30.5, 69.6, 1.9, 2.3), (36.0, 67.8, 1.7, 1.9), (39.4, 69.0, 1.4, 1.5),
                (39.6, 72.0, 1.1, 1.1), (37.2, 72.8, 0.9, 0.8)]
        bm_tube_ell(bm, [(s * x / 1000, recul(x) / 1000, z / 1000, a / 1000, b / 1000) for x, z, a, b in lisse_nd(bras, 2)], seg=7, cote=(0, 1, 0), ex=2.6)
        # jambe de force : du bas du collier jusque sous le bras (goutte ajourée)
        jambe = [(9.8, 54.4, 1.8, 2.0), (16.0, 55.8, 1.6, 1.7), (22.0, 60.2, 1.4, 1.5), (27.5, 67.6, 1.3, 1.3)]
        bm_tube_ell(bm, [(s * x / 1000, recul(x) / 1000, z / 1000, a / 1000, b / 1000) for x, z, a, b in lisse_nd(jambe, 2)], seg=6, cote=(0, 1, 0), ex=2.4)
        # crochet
        P = [(38.5, 67.6), (38.5, 65.2), (39.6, 63.6), (38.5, 62.0), (37.2, 63.0)]
        bm_tube(bm, [(s * x / 1000, CROCHET[1] / 1000, z / 1000) for x, z in P], [0.0013, 0.0010, 0.0009, 0.0009, 0.0005], seg=5)


piece("Fleau", _fleau, "Fleau", "Or", vif=40)


def _anneau(bm, c, R, r, axe="Y", seg=10, sec=5):
    rings = []
    for k in range(seg):
        a = 2 * math.pi * k / seg
        ring = []
        for j in range(sec):
            b = 2 * math.pi * j / sec
            q, h = R + r * math.cos(b), r * math.sin(b)
            ring.append(bm.verts.new(((c[0] + q * math.cos(a)) / 1000, (c[1] + h) / 1000, (c[2] + q * math.sin(a)) / 1000) if axe == "Y" else
                                     ((c[0] + h) / 1000, (c[1] + q * math.cos(a)) / 1000, (c[2] + q * math.sin(a)) / 1000)))
        rings.append(ring)
    for k in range(seg):
        A_, B_ = rings[k], rings[(k + 1) % seg]
        for j in range(sec):
            bm.faces.new((A_[j], A_[(j + 1) % sec], B_[(j + 1) % sec], B_[j]))


R_PLAT, Z_PLAT = 12.0, 39.6             # rayon et hauteur du bord des plateaux


def _plateau(bm, s):
    cx, cy, cz = CROCHET[0] * s, CROCHET[1], CROCHET[2]
    # coupelle
    prof = [(0.0, -5.0), (5.5, -4.2), (9.4, -2.0), (R_PLAT + 0.6, 0.2), (R_PLAT + 0.6, 1.1), (R_PLAT - 0.8, 1.2), (8.6, -1.0), (4.6, -2.8), (0.0, -3.3)]
    bm_rev_axe(bm, [(z / 1000, r / 1000) for r, z in prof], 16, (cx / 1000, cy / 1000, Z_PLAT / 1000), (0, 0, 1))
    bm_rev_axe(bm, mmp([(-7.0, 0.0), (-6.2, 1.2), (-4.6, 1.5)]), 8, (cx / 1000, cy / 1000, Z_PLAT / 1000), (0, 0, 1))
    # chaînes stylisées : maillons = renflements le long d'une tige carrée
    for k in range(3):
        a = math.radians(30 + 120 * k)
        p0 = Vector((cx, cy, cz - 3.4))
        p1 = Vector((cx + math.cos(a) * (R_PLAT - 0.2), cy + math.sin(a) * (R_PLAT - 0.2), Z_PLAT + 0.8))
        pts, ray = [], []
        N = 4
        for i in range(N):
            for u, r in ((0.05, 0.55), (0.5, 1.35)):
                pts.append(p0.lerp(p1, (i + u) / N))
                ray.append(r)
        pts.append(p1)
        ray.append(0.5)
        bm_tube(bm, [tuple(p / 1000) for p in pts], [r / 1000 for r in ray], seg=4, haut=(math.cos(a), math.sin(a), 0.3))
    _anneau(bm, (cx, cy, cz - 1.0), 1.8, 0.75, "X", 8, 4)
    bm_rev_axe(bm, mmp([(-4.6, 0.8), (-3.6, 2.0), (-2.6, 0.9)]), 6, (cx / 1000, cy / 1000, cz / 1000), (0, 0, 1))


def _bille(bm, s):
    r = 5.2
    bm_ellipsoide(bm, (CROCHET[0] * s / 1000, CROCHET[1] / 1000, (Z_PLAT - 3.2 + r) / 1000), Vector((r / 1000, 0, 0)), Vector((0, r / 1000, 0)), Vector((0, 0, r / 1000)), su=12, sv=8)


for lettre, s in (("G", 1.0), ("D", -1.0)):
    piece("Coupe_" + lettre, lambda bm, s=s: _plateau(bm, s), "Plateau_" + lettre, "Or", vif=45)
    piece("Bille_" + lettre, lambda bm, s=s: _bille(bm, s), "Plateau_" + lettre, "Noir" if s > 0 else "Blanc", vif=0)
print("balance (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 6) BARILLET, sceaux, cartouches, grue


def pos_ch(a, r=OFF_CH):
    return (math.sin(a) * r / 1000, (ZC + math.cos(a) * r) / 1000)


def _noyau_b(bm):
    """six lobes ; entre eux une cannelure ronde qui part de l'avant et meurt en arrondi sous la bague arrière."""
    sect = (0.0, 10.0, 20.5, 24.0, 30.0, 36.0, 39.5, 50.0)
    ys = [CY1, CY1 - 1.0, -2.4, -4.0, -6.5, -10.0, CY0 + 1.0, CY0]
    rings = []
    for y in ys:
        ring = []
        R = R_BAR - (1.0 if y in (CY1, CY0) else 0.0)
        for q in range(6):
            for d in sect:
                f = max(0.0, 1.0 - ((d - 30.0) / 9.5) ** 2) ** 0.5
                L = min(1.0, max(0.0, (-2.5 - y) / 7.0))
                g = math.sqrt(max(0.0, 1.0 - (1.0 - L) ** 2))
                r = R - 3.1 * f * g if f * g > 0 else R
                t = math.radians(60 * q + d)
                ring.append(bm.verts.new((r * math.sin(t) / 1000, y / 1000, (ZC + r * math.cos(t)) / 1000)))
        rings.append(ring)
    m = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(m):
            bm.faces.new((A_[k], A_[(k + 1) % m], B_[(k + 1) % m], B_[k]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


def chambres(bm):
    for i in range(6):
        bm_cyl(bm, R_CH / 1000, (CY0 - 2) / 1000, (CY1 + 2) / 1000, pos_ch(math.radians(60 * i)), seg=11)


CA = (0.0, ZC / 1000)
noyau = piece("Noyau", _noyau_b, "Barillet", "Noir", vif=32)
couper(noyau, chambres, mat="Ame")


def _bagues_b(bm):
    R = R_BAR
    tour(bm, [(CY1 - 1.0, R - 0.6), (CY1 - 1.0, R + 0.2), (CY1 - 1.9, R + 0.9), (CY1 - 3.8, R + 0.9), (CY1 - 4.7, R - 0.3)], 30, CA)
    tour(bm, [(CY0 + 5.2, R - 3.4), (CY0 + 5.2, R + 0.2), (CY0 + 4.3, R + 0.8), (CY0 + 2.3, R + 0.8), (CY0 + 1.4, R + 0.2), (CY0 + 1.4, R - 3.4)], 30, CA)


piece("Bagues_B", _bagues_b, "Barillet", "Or", vif=40)
etoile_ej = piece("Ejecteur", lambda bm: bm_cyl(bm, 0.0092, (CY1 - 0.5) / 1000, (CY1 + 0.8) / 1000, CA, seg=18), "Barillet", "Or", vif=50)
couper(etoile_ej, lambda bm: [bm_cyl(bm, 0.0054, (CY1 - 2) / 1000, (CY1 + 2) / 1000, pos_ch(math.radians(60 * i)), seg=10) for i in range(6)])
piece("Moyeu", lambda bm: bm_cyl(bm, 0.0030, CY1 / 1000, (CY1 + 1.5) / 1000, CA, seg=8), "Barillet", "Or", vif=50)
piece("Tige", lambda bm: bm_revolution(bm, mmp([(CY0 + 2, 0.1), (CY0 + 2, R_TIGE), (Y_TIGE1 + 3.6, R_TIGE), (Y_TIGE1 + 3.0, 2.8), (Y_TIGE1 + 1.0, 2.8), (Y_TIGE1, 1.6),
                                                (Y_TIGE1, 0.1)]), 10, CA), "Barillet", "Or", vif=50)
Y_SCEAU = -14.5


def _sceau(bm, i):
    """cire coulée et frappée : bord irrégulier et bourrelet, creux du cachet, une amande en relief au milieu."""
    a0 = -math.radians(60 * i)
    N = 16
    rnd = [0.0, 0.5, 0.9, 0.3, -0.4, -0.1, 0.6, 0.2, -0.5, 0.1, 0.8, 0.4, -0.3, 0.0, 0.7, 0.9]

    def pt(r, th, h):
        s, y = r * math.sin(th), Y_SCEAU + r * math.cos(th) * 1.0
        a = a0 + s / R_BAR
        q = R_BAR + h
        return (q * math.sin(a) / 1000, y / 1000, (ZC + q * math.cos(a)) / 1000)
    rings = []
    for r0, h, k in ((7.6, -0.3, 1.0), (7.9, 0.6, 1.0), (6.7, 1.75, 0.4), (5.2, 1.0, 0.0)):
        rings.append([bm.verts.new(pt(r0 + 0.75 * k * rnd[(j + 5 * i) % N], 2 * math.pi * j / N, h)) for j in range(N)])
    for A_, B_ in zip(rings, rings[1:]):
        for j in range(N):
            bm.faces.new((A_[j], A_[(j + 1) % N], B_[(j + 1) % N], B_[j]))
    bm.faces.new(list(reversed(rings[0])))
    # amande en relief (l'oeil du Juge), dans l'axe du canon
    am = []
    for j in range(N):
        th = 2 * math.pi * j / N
        y, x = 3.7 * math.cos(th), 1.9 * math.copysign(abs(math.sin(th)) ** 1.4, math.sin(th))
        am.append(bm.verts.new(pt(math.hypot(x, y), math.atan2(x, y), 1.0)))
    for j in range(N):
        bm.faces.new((rings[-1][j], rings[-1][(j + 1) % N], am[(j + 1) % N], am[j]))
    c = bm.verts.new(pt(0.0, 0.0, 2.0))
    for j in range(N):
        bm.faces.new((am[j], am[(j + 1) % N], c))


for i in range(6):
    nom = "Barillet_Sceau_%d" % (i + 1)
    piece(nom, lambda bm, i=i: _sceau(bm, i), nom, "Cire", vif=60)

for i in range(6):
    c = pos_ch(-math.radians(60 * i))                       # _1 = haut, puis sens horaire vu de derrière
    Y_CUL = (CY1 + 1.3) / 1000
    n_c = "Barillet_Cartouche_%d" % (i + 1)
    piece("Culot", lambda bm, c=c: bm_rev_axe(bm, mmp([(0.0, 2.3), (0.0, 4.4), (-0.4, 5.0), (-1.5, 5.0), (-1.5, 4.2), (-34.0, 4.1)]), 10, (c[0], Y_CUL, c[1]), (0, 1, 0)), n_c, "Or", vif=40)
    piece("Balle", lambda bm, c=c: bm_rev_axe(bm, mmp([(33.8, 3.6), (39.0, 2.9), (42.6, 0.0)]), 8, (c[0], Y_CUL, c[1]), (0, -1, 0)), n_c, "Blanc", vif=50)
    piece("Amorce", lambda bm, c=c: bm_rev_axe(bm, mmp([(-0.3, 2.35), (0.3, 1.6), (0.35, 0.0)]), 8, (c[0], Y_CUL, c[1]), (0, 1, 0)), n_c, "Cire", vif=60)


def _grue(bm):
    ym = -45.6
    bras = [(0, 46.5, 2.0, 3.4), (4.4, 42.6, 2.0, 2.6), (8.6, 34.5, 2.0, 2.4), (10.4, 25.0, 2.0, 2.5), (10.0, 18.0, 2.0, 2.6), (9.0, 14.0, 2.0, 2.4)]
    bm_tube_ell(bm, [(x / 1000, ym / 1000, z / 1000, a / 1000, b / 1000) for x, z, a, b in lisse_nd(bras, 2)], seg=8, cote=(0, 1, 0), ex=2.6)
    bm_cyl(bm, 0.0044, -0.0480, -0.0434, CA, seg=14)
    bm_cyl(bm, 0.0033, -0.0484, -0.0430, (AXE_GRUE.x, AXE_GRUE.z), seg=12)


piece("Grue", _grue, "Grue", "Or", vif=50)
print("barillet (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 7) CHIEN = LE MAILLET (abattu) et DÉTENTE
MC = (0.0, M_C[1] / 1000)


def _tete(bm):
    """tête tournée comme un vrai maillet : deux bouts moulurés, deux gorges, un ventre au milieu."""
    a, L, R = M_Y0, M_Y1 - M_Y0, M_R
    o = (0, a / 1000, MC[1])
    bm_rev_axe(bm, mmp([(0.0, 0.0), (0.0, R - 1.5), (1.0, R - 0.5), (2.6, R - 0.2)]), 18, o, (0, 1, 0))
    bm_rev_axe(bm, mmp([(5.4, R - 0.4), (6.6, R - 1.5), (8.2, R - 0.9), (L / 2, R - 0.35), (L - 8.2, R - 0.9), (L - 6.6, R - 1.5), (L - 5.4, R - 0.4)]), 18, o, (0, 1, 0))
    bm_rev_axe(bm, mmp([(L - 2.6, R - 0.2), (L - 0.9, R - 0.7), (L - 0.1, R - 1.9), (L - 0.1, R - 3.0), (L - 0.7, R - 3.5)]), 18, o, (0, 1, 0))


def _bagues_m(bm):
    a, L, R = M_Y0, M_Y1 - M_Y0, M_R
    for c in (4.0, L - 4.0):
        tour(bm, [(a + c - 1.7, R - 1.6), (a + c - 1.7, R + 0.1), (a + c - 0.9, R + 0.8), (a + c + 0.9, R + 0.8), (a + c + 1.7, R + 0.1), (a + c + 1.7, R - 1.6)], 18, MC)
    # bouton d'or serti au bout : ce que la caméra du jeu voit en face
    bm_rev_axe(bm, mmp([(L - 0.8, R - 3.4), (L + 0.2, R - 3.6), (L + 0.9, R - 4.8), (L + 1.1, 0.0)]), 16, (0, a / 1000, MC[1]), (0, 1, 0))


piece("Tete", _tete, "Chien", "Blanc", vif=40)
piece("Bagues_M", _bagues_m, "Chien", "Or", vif=40)
piece("Manche", lambda bm: bm_prisme(bm, [(p.x / 1000, p.y / 1000) for p in (Vector(q) for q in MANCHE)], -0.0028, 0.0028), "Chien", "Or", biseau=0.0009, segs=1, angle=25, vif=40)

DETENTE = [(-11.8, 13.5), (-3.0, 13.5), (-3.0, 6.5), (-4.4, -0.5), (-6.6, -7.5), (-9.4, -12.5), (-12.8, -15.6), (-15.0, -15.8), (-15.2, -14.2), (-13.0, -11.2), (-11.4, -6.0), (-10.8, 0.0), (-11.0, 7.0)]
piece("Detente", lambda bm: bm_prisme(bm, spline([(a / 1000, b / 1000) for a, b in DETENTE], 2, ferme=True), -0.0026, 0.0026), "Detente", "Or", biseau=0.0009, segs=1, angle=30, pondere=True)

# ------------------------------------------------------------------ 8) CROSSE = LA ROBE + SOCLE
AVANT_CROSSE = [(12.5, 2.5), (15.0, -6.0), (17.8, -17.0), (19.6, -30.0), (21.2, -45.0), (24.0, -61.0), (28.5, -75.0), (33.5, -87.0), (37.5, -95.0), (39.0, -100.0)]
ARRIERE_CROSSE = [(49.6, 27.0), (52.4, 12.0), (56.5, -6.0), (60.8, -26.0), (63.2, -46.0), (64.5, -64.0), (66.0, -78.0), (67.6, -88.0), (69.0, -94.0), (70.0, -99.0)]
LARGEUR_CR = [12.0, 13.0, 13.8, 14.4, 14.6, 14.6, 14.4, 14.0, 13.6, 13.3, 13.2, 13.0, 12.8, 13.2, 14.6, 15.6, 16.0]
T_CORDON = 0.855


def ligne_crosse(n):
    m = lambda L: [Vector((a, b)) for a, b in L]
    av = reechantillonner([Vector((p[0], p[1])) for p in spline([(a, b, 0) for a, b in AVANT_CROSSE], 4)], n)
    ar = reechantillonner([Vector((p[0], p[1])) for p in spline([(a, b, 0) for a, b in ARRIERE_CROSSE], 4)], n)
    return av, ar


def point_crosse(av, ar, k, K, ph, plis=1.0, gonfle=0.0):
    """anneau k, angle ph (0 = dos, 180 = avant) ; plis de robe : crêtes rondes, creux serrés, noués au cordon."""
    s = k / K
    F, Bk = av[k], ar[k]
    mid, demi = (F + Bk) / 2, (Bk - F) / 2
    noeud = math.exp(-((s - T_CORDON) / 0.035) ** 2)
    W = interp(LARGEUR_CR, s) * (1.0 - 0.13 * noeud)
    kk = 1.0 - 0.10 * noeud
    ex = 2.35
    c, sn = math.cos(ph), math.sin(ph)
    u, xx = math.copysign(abs(c) ** (2 / ex), c), math.copysign(abs(sn) ** (2 / ex), sn)
    dy, dx = demi * (u * kk), W * xx
    p = Vector((dx, mid.x + dy.x, mid.y + dy.y))
    nr = Vector((sn / W, c * demi.x / demi.length ** 2, c * demi.y / demi.length ** 2)).normalized()
    if plis:
        ap = abs(ph if ph <= math.pi else 2 * math.pi - ph)                     # 0 dos .. pi avant (symétrique)
        fl = rampe1(ap, 0.18, 0.55) * rampe1(ap, 2.95, 2.35)                      # rien sur la tranche avant (les doigts)
        haut = rampe1(s, 0.02, 0.16)
        f = 4.6 * ap + 1.7 * math.sin(2.4 * s + 0.4) + 0.30 * math.sin(7.0 * s + 2.0 * ap)
        a = (1.7 + 1.1 * rampe1(s, 0.15, 0.80)) * haut * fl
        if s > T_CORDON - 0.05:                                                   # sous le cordon : l'ourlet s'évase en plis serrés
            q = rampe1(s, T_CORDON - 0.05, T_CORDON + 0.03)
            a = a * (1 - q) + q * 1.25
            f = f * (1 - q) + q * 9.0 * ap
        p += nr * (a * (abs(math.cos(f)) ** 0.62 - 0.70))
    return p + nr * gonfle


def rampe1(x, a, b):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def faire_crosse():
    K, N = 150, 220
    av, ar = ligne_crosse(K + 1)
    vs = [tuple(point_crosse(av, ar, k, K, 2 * math.pi * (i + 0.5) / N) / 1000) for k in range(K + 1) for i in range(N)]
    fs = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(K) for i in range(N)]
    fs += [tuple(reversed(range(N))), tuple(K * N + i for i in range(N))]
    me = bpy.data.meshes.new("Crosse")
    me.from_pydata(vs, [], fs)
    return alleger("Crosse", me, int(os.environ.get("RK_TRI_CROSSE", "1150")), lissages=1)


ME_CR_LEGER, ME_CR_DENSE = faire_crosse()
piece("Robe", lambda bm: bm.from_mesh(ME_CR_LEGER), "Corps_Crosse", "Cuir", vif=60)
dense_cr = None
if not EN_DIRECT and ETAPES == "tout":
    dense_cr = piece("Dense_Robe", lambda bm: bm.from_mesh(ME_CR_DENSE), "DENSE_CR", "Cuir", vif=60)


def anneau_crosse(bm, s, rayon, gonfle, seg=24, sec=6, torsade=0):
    K = 100
    av, ar = ligne_crosse(K + 1)
    k = int(round(s * K))
    P = [point_crosse(av, ar, k, K, 2 * math.pi * i / seg, plis=0.0, gonfle=gonfle) / 1000 for i in range(seg)]
    c = sum(P, Vector()) / seg
    nor = [(p - c).normalized() for p in P]
    prof = [(rayon * math.cos(2 * math.pi * j / sec) / 1000, rayon * math.sin(2 * math.pi * j / sec) / 1000) for j in range(sec)]
    balayer(bm, P, nor, prof, ferme=True)


def corde(bm, s, rayon, gonfle):
    """cordon torsadé (la torsade est gravée : attribut an)."""
    AN = couche(bm, "an")
    av0 = len(bm.verts)
    anneau_crosse(bm, s, rayon, gonfle, seg=24, sec=7)
    bm.verts.ensure_lookup_table()
    for i, v in enumerate(list(bm.verts)[av0:]):
        v[AN] = (i // 7) * 1.5 + (i % 7) / 7.0


piece("Cordon", lambda bm: corde(bm, T_CORDON, 2.0, 0.6), "Corps_Moulures", "OrCorde", vif=0)
piece("Collet", lambda bm: anneau_crosse(bm, 0.0, 2.1, 1.3, seg=24, sec=6), "Corps_Moulures", "Or", vif=0)

_av, _ar = Vector((39.0, -100.0)), Vector((70.0, -99.0))
AXE_SOCLE = Vector((0.0, 0.10, -0.995)).normalized()
SOCLE_C = Vector((0.0, 54.2, -97.6))
_S = SOCLE_C / 1000
KY = 1.13                                # le socle est un peu plus long que large


def _disque(bm, prof, seg=20):
    r = bm_rev_axe(bm, mmp(prof), seg, _S, AXE_SOCLE)
    for ring in r:
        for v in ring:
            v.co.y = _S.y + (v.co.y - _S.y) * KY


piece("Socle_Or", lambda bm: _disque(bm, [(0.0, 12.0), (0.0, 16.2), (1.0, 17.0), (2.4, 17.0), (3.4, 16.0)]), "Corps_Socle", "Or", vif=40)
piece("Socle_Blanc", lambda bm: _disque(bm, [(3.2, 15.2), (4.0, 16.3), (8.2, 16.3), (9.0, 15.4)]), "Corps_Socle", "Blanc", vif=40)
piece("Socle_Bas", lambda bm: _disque(bm, [(8.8, 15.2), (9.4, 16.8), (11.2, 16.8), (12.2, 15.8), (12.6, 12.0), (13.4, 11.0), (13.4, 0.0)]), "Corps_Socle", "Or", vif=40)
print("crosse (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 9) MOULURES : corniche, pontet, hausse
CORNICHE = [(-1.7, -0.9), (-1.7, 0.35), (-1.15, 0.9), (-0.2, 1.0), (0.15, 0.45), (0.75, 0.55), (1.2, 0.30), (1.2, -0.9)]


def coller(guide, cote, h=0.0, tours=3):
    """guide (mm, flanc gauche) posé sur la surface de la carcasse : points + normales lissées."""
    pts, nor = [], []
    for p in guide:
        q, n = SURF.pres(Vector(p) / 1000)
        pts.append(miroir_v(q, cote))
        nor.append(miroir_v(n, cote))
    nor = lisser_vecteurs(nor, tours)
    return [p + n * h for p, n in zip(pts, nor)], nor


def _corniche(bm, cote):
    """bord du toit : une moulure d'or court le long du pont, de la colonne au fronton."""
    g = [(9.0, -64.0, 70.0), (9.2, -56.0, 75.0), (9.0, -46.0, 77.6), (8.8, -32.0, 79.8), (8.8, -14.0, 80.6), (9.0, 0.0, 80.8), (9.2, 8.0, 80.4)]
    pts, nor = coller([p for p in spline(g, 2)], cote, 0.0, 4)
    balayer(bm, pts, nor, [(a * cote / 1000, b / 1000) for a, b in CORNICHE])


def _ourlet(bm, cote):
    """liseré du capuchon : il suit le boudin de marbre du fronton jusqu'au collet."""
    G = [Vector(p) for p in spline(OURLET, 2)]
    n = len(G)
    E_, H_ = [], []
    for i, p in enumerate(G):
        T = (G[min(i + 1, n - 1)] - G[max(i - 1, 0)]).normalized()
        e = Vector((0.62, 0.62, 0.48)).lerp(Vector((0.55, 0.83, 0.10)), max(0.0, min(1.0, (i / (n - 1) - 0.42) / 0.40)))
        e = (e - T * e.dot(T)).normalized()
        c = T.cross(e)
        h = 2.35                                             # le marbre remonte par endroits : le liseré reste posé dessus, jamais noyé
        for a in (-1.2, 0.0, 1.2):
            q, _ = SURF.rayon((p + c * a + e * 14.0) / 1000, -e)
            if q is not None:
                h = max(h, min(4.4, (Vector(q) * 1000 - p).dot(e) + 0.25))
        E_.append(e)
        H_.append(h)
    for _ in range(3):
        H_ = [max(H_[i], (H_[max(i - 1, 0)] + 2 * H_[i] + H_[min(i + 1, n - 1)]) / 4) for i in range(n)]
    pts = [miroir_v(p + e * h, cote) / 1000 for p, e, h in zip(G, E_, H_)]
    nor = [miroir_v(e, cote) for e in E_]
    if cote > 0:
        print("ourlet : hauteur au-dessus de son guide", [round(h, 1) for h in H_])
    nor = lisser_vecteurs(nor, 3)
    prof = [(-1.35, -0.7), (-1.1, 0.5), (0.0, 1.05), (1.1, 0.5), (1.35, -0.7)]
    balayer(bm, pts, nor, [(a * cote / 1000, b / 1000) for a, b in prof])


def _filet(bm, cote):
    """filet d'or sur l'arête basse : il dessine la console, du glaive au collet."""
    for g in ([(7.0, -65.0, 38.0), (7.4, -61.5, 29.5), (7.6, -57.5, 22.5), (7.8, -53.0, 17.0)],
              [(8.0, -39.0, 9.4), (8.0, -27.0, 8.0), (8.0, -12.0, 7.6), (8.6, 1.0, 7.0), (9.6, 9.6, 5.0)]):
        pts, nor = coller([p for p in spline(g, 2)], cote, 0.0, 4)
        n = len(pts)
        balayer(bm, pts, nor, [(a * cote / 1000, b / 1000) for a, b in [(-1.0, -0.6), (-0.7, 0.55), (0.7, 0.55), (1.0, -0.6)]],
                [0.35 + 0.65 * math.sin(math.pi * (0.12 + 0.88 * i / (n - 1)) if len(g) == 4 else math.pi * (0.06 + 0.7 * i / (n - 1))) ** 0.6 for i in range(n)])


piece("Filet", miroir(_filet), "Corps_Moulures", "Or", vif=50)
piece("Corniche", miroir(_corniche), "Corps_Moulures", "Or", vif=50)
piece("Ourlet", miroir(_ourlet), "Corps_Moulures", "Or", vif=50)
PONTET = [(-47.0, 11.0), (-50.6, 3.0), (-51.6, -7.0), (-47.0, -18.0), (-30.0, -26.4), (-9.0, -25.6), (5.5, -17.0), (12.5, -5.0), (14.5, 5.0)]


def _pontet(bm):
    P = spline([(y / 1000, z / 1000) for y, z in PONTET], 3)
    n = len(P)
    pts = [Vector((0.0, y, z)) for y, z in P]
    ctr = Vector((0.0, -0.018, -0.004))
    prof = [(-3.5, -1.2), (-3.4, 0.6), (-2.2, 1.2), (0.0, 0.5), (2.2, 1.2), (3.4, 0.6), (3.5, -1.2)]
    ech = [1.02 - 0.10 * math.sin(math.pi * i / (n - 1)) for i in range(n)]
    balayer(bm, pts, [(p - ctr) for p in pts], [(a / 1000, b / 1000) for a, b in prof], ech)
    # volute de console, à l'avant
    S = [(-50.4, 1.0, 3.2, 1.5), (-53.4, -2.6, 3.0, 1.4), (-58.0, -2.4, 2.8, 1.3), (-60.4, 1.6, 2.5, 1.2), (-58.4, 5.4, 2.2, 1.1), (-55.2, 4.6, 1.9, 1.0), (-55.4, 1.8, 1.6, 0.9)]
    bm_tube_ell(bm, [(0.0, y / 1000, z / 1000, a / 1000, b / 1000) for y, z, a, b in lisse_nd(S, 2)], seg=6, cote=(1, 0, 0), ex=2.6)


piece("Pontet", _pontet, "Corps_Moulures", "Or", vif=40)


def _hausse(bm):
    """fronton brisé : deux rampants qui montent vers la brèche ; la brèche EST le cran de mire."""
    y0, y1 = (Y_CRAN - 1.7) / 1000, (Y_CRAN + 1.7) / 1000
    for s in (1.0, -1.0):
        L = lambda prof: [(a / 1000, b / 1000) for a, b in prof] if s > 0 else [(-a / 1000, b / 1000) for a, b in reversed(prof)]
        bm_prisme(bm, L([(2.5, 80.0), (2.5, 88.6), (3.0, 88.7), (10.2, 83.0), (10.2, 79.0)]), y0, y1, axe="Y")                       # tympan
        bm_prisme(bm, L([(2.5, 87.7), (2.5, 89.5), (3.2, 89.6), (11.6, 83.1), (11.6, 81.9), (3.0, 88.3)]), y0 - 0.0010, y1 + 0.0010, axe="Y")   # rampant
    bm_prisme(bm, [(-0.0112, 0.0796), (0.0112, 0.0796), (0.0112, 0.0817), (-0.0112, 0.0817)], y0 - 0.0010, y1 + 0.0010, axe="Y")       # entablement
    bm_boite(bm, (-0.0030, y0, 0.0790), (0.0030, y1, Z_CRAN / 1000))


piece("Hausse", _hausse, "Corps_Moulures", "Or", vif=30)


# plaque de frappe : ce que le maillet vient toucher
piece("Frappe", lambda bm: bm_rev_axe(bm, mmp([(-3.0, 6.8), (0.0, 6.8), (0.5, 6.2), (0.5, 0.0)]), 16, (0.0, 0.0142, MC[1]), (0, 1, 0)), "Corps_Moulures", "Or", vif=40)

# ------------------------------------------------------------------ 10) FISSURES DE LUMIÈRE dans le marbre du capuchon
FISSURES = [  # (points dans le plan de l'oeil : s, t), largeur au milieu
    ([(9.0, 12.5), (6.0, 14.6), (7.0, 17.0), (3.4, 19.4)], 1.1),
    ([(-7.0, -13.0), (-8.6, -16.4), (-6.2, -19.6), (-8.4, -24.0), (-6.6, -28.5)], 1.2),
    ([(5.0, -14.0), (7.2, -17.4), (4.8, -20.6), (6.0, -24.5)], 1.0)]


def _fissure(bm, cote):
    for guide, larg in FISSURES:
        P = []
        for a, b in zip(guide, guide[1:]):
            for k in range(2):
                P.append((a[0] + (b[0] - a[0]) * k / 2, a[1] + (b[1] - a[1]) * k / 2))
        P.append(guide[-1])
        pts, nor = [], []
        for s, t in P:
            q, n = SURF.rayon(pt_plan(1.0, s, t, 45.0), -O_N)
            if q is None:
                continue
            pts.append(miroir_v(q, cote))
            nor.append(miroir_v(n, cote))
        nor = lisser_vecteurs(nor, 1)
        m = len(pts)
        prof = [(-1.2, -0.7), (0.0, 0.42), (1.2, -0.7)]
        balayer(bm, pts, nor, [(a * larg / 2000 * 1.0, h / 1000) for a, h in prof], [max(0.15, math.sin(math.pi * (i + 0.4) / (m - 0.2))) for i in range(m)])


piece("Lueur_Fissure", miroir(_fissure), "Lueur_Fissure", "Fissure", vif=0)
rafraichir()
exec(compile(open(os.path.join(D, "suite_reckoning.py"), encoding="utf-8").read(), os.path.join(D, "suite_reckoning.py"), "exec"), globals())
