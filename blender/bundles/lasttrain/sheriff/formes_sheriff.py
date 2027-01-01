# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff LAST TRAIN (id « LastTrain ») : LES COTES. numpy seul. Le modèle (build_lasttrain_sheriff.py) et la peinture
(peindre_lasttrain_sheriff.py) lisent les mêmes nombres. Millimètres ; +X = flanc GAUCHE (côté joueur), -Y = avant, +Z = haut.
Les lettres, la cheminée, le foyer et les roues viennent du couteau : blender/couteaux/lasttrain/formes_lasttrain.py (1 stud = 114,2857 mm).
"""
import os, sys, math, importlib.util
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
COUTEAU = os.path.normpath(os.path.join(ICI, "..", "..", "..", "couteaux", "lasttrain"))
_s = importlib.util.spec_from_file_location("formes_couteau", os.path.join(COUTEAU, "formes_lasttrain.py"))
Fc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Fc)
STUD = 1000 / 8.75                                 # mm par stud
doux, arc, poly = Fc.doux, Fc.arc, Fc.poly

# ------------------------------------------------------------------ REPÈRES DU JEU (mm)
PRISE, HAUT, BOUT = (0, 28, -14), (0, 28, 106), (0, -236, 60)
CENTRE, VISEE = (0, -18.5, 46.5), (0, 28.5, 94.2)
AXE_CHIEN, AXE_DETENTE, AXE_GRUE = (0, 21, 41), (0, -7.5, 11.5), (9.0, -45.7, 14.0)
COURSE_CHIEN, COURSE_DETENTE = 24.0, 26.0

# ------------------------------------------------------------------ CHAUDIÈRE
ZB, R_CH = 60.0, 15.0                              # axe du canon, rayon de la chaudière
Y_CH = (-50.0, -204.0)
R_BANDE = 16.5
BANDES = [(-54.5, 5.0), (-86.0, 4.0), (-128.0, 4.0), (-166.0, 4.0)]          # centre, largeur
R_FUMEE, Y_FUMEE = 17.5, (-202.0, -229.0)
Y_BOUCHE, R_AME = -236.5, 5.0
# « N° 5 » : lettres du couteau, 14 mm de haut, entre la 2e et la 3e bande
H_LETTRE = 14.0
L_LETTRE = 2.12 * H_LETTRE
A_LETTRE = 12.0                                    # milieu des lettres : degrés au-dessus de l'horizontale
Y_LETTRE = -107.0
RELIEF = 1.25

# ------------------------------------------------------------------ RAIL, DÔME, CHEMINÉE
RAIL_Y = (8.0, -203.0)
RAIL_Z = (74.3, 81.2)
Y_DOME = -142.0
Y_CHEM = -210.0
CHEM = [(66.0, 0), (66.0, 9.6), (77.2, 10.0), (78.6, 7.6), (79.8, 6.3), (82.0, 6.0), (82.3, 7.4), (83.6, 7.4), (83.9, 6.5),
        (87.4, 11.0), (88.8, 11.0), (89.1, 10.0), (90.4, 8.5), (90.5, 9.3), (91.5, 9.0), (91.5, 7.5), (85.0, 6.8), (85.0, 0)]
Z_CHEM = 91.5                                      # sommet de la couronne : le guidon la dépasse de 2,7
Z_GUIDON = 94.2

# ------------------------------------------------------------------ ROUES ET BIELLES (tout le mécanisme)
Z_ROUE = 34.5
ROUES = [(-89.0, Z_ROUE), (-127.0, Z_ROUE), (-163.0, 27.0)]
R_ROUE, R_BOUDIN = 16.3, 17.0
R_PORT, R_PORT_B = 8.8, 9.5
X_ROUE = (15.0, 20.0)
R_MANETON = 9.0
A0_G, A0_D = -38.0, 52.0                           # angle du maneton au repos, de +Y (vers la main) vers +Z ; les flancs sont décalés de 90°
L_BIELLE_AV = 34.0                                 # bielle motrice : maneton -> crosse de piston
X_ACC, X_MOT = (21.0, 23.1), (23.7, 25.6)          # bielle d'accouplement ; bielle motrice
R_TOUR, R_ALES = 1.75, 2.05                        # tourillon, alésage
R_ESSIEU, R_PALIER = 2.5, 2.9
X_LONGERON = 12.5
X_CYL = 22.0                                       # axe du cylindre à vapeur (|x|), à la hauteur des roues
Y_CYL = (-175.5, -200.0)
R_TIGE, R_BOURRAGE = 1.6, 2.0
L_TIGE = 25.0                                      # de l'axe de la crosse au bout de la tige


def y_coulisse(a_deg):
    """position en Y de l'axe de la coulisse quand le maneton est à l'angle a (degrés)"""
    a = math.radians(a_deg)
    return ROUES[1][0] + R_MANETON * math.cos(a) - math.sqrt(L_BIELLE_AV ** 2 - (R_MANETON * math.sin(a)) ** 2)


def a_bielle(a_deg):
    """inclinaison de la bielle motrice (degrés autour de +X) : 0 = couchée vers l'avant"""
    return math.degrees(math.asin(R_MANETON * math.sin(math.radians(a_deg)) / L_BIELLE_AV))


# ------------------------------------------------------------------ CARCASSE ET CABINE
X_CADRE = 12.0
CY = (5.5, -42.5)                                  # barillet : face arrière, face avant
R_BAR, R_CERCLE, R_CHAMBRE = 21.4, 13.5, 4.75
CAB_Y, CAB_Z = (7.5, 38.7), (16.0, 86.0)           # joue de la cabine
X_JOUE, X_CAB = 3.5, 17.0                          # paroi du passage du chien ; flanc
Y_DOS = (37.3, 43.5)                               # plaque du dos
X_DOS = 17.6
Z_FENTE = 34.0                                     # bas du passage du chien
FEN = (12.5, 34.5, 42.0, 69.0)                     # foyer des flancs : y0, y1, z bas, z clé
FLECHE = 6.6
X_FOND, X_FEU = 14.2, 15.6
FEN_D = (5.9, 14.3, 25.0, 72.5)                    # foyers du dos : |x|0, |x|1, z bas, z clé
Y_FOND, Y_FEU = 40.6, 41.9
BARREAUX = [FEN[0] + (FEN[1] - FEN[0]) * (i + 0.5) / 5 for i in range(5)]
BARREAUX_D = [FEN_D[0] + (FEN_D[1] - FEN_D[0]) * (i + 1) / 3 for i in range(2)]
TOIT_Y, TOIT_X, TOIT_Z, TOIT_R = (2.5, 49.0), (2.9, 19.8), 91.4, 34.0
Z_CRAN = 87.6


def contour_fenetre(m=0.0, n=7, F=None, fl=FLECHE):
    """porte du foyer du couteau : bas droit, haut en arc surbaissé ; m = agrandie de m"""
    y0, y1, z0, z1 = F or FEN
    y0, y1, z0, z1 = y0 - m, y1 + m, z0 - m, z1 + m
    c, l = (y0 + y1) / 2, (y1 - y0) / 2
    fl = min(fl, l)
    r = (l * l + fl * fl) / (2 * fl)
    a = math.degrees(math.asin(min(1.0, l / r)))
    return [(y1, z0)] + arc(c, z1 - r, r, 90 - a, 90 + a, n) + [(y0, z0)]


def haut_fenetre(y, m=0.0, F=None, fl=FLECHE):
    y0, y1, z0, z1 = F or FEN
    y0, y1, z1 = y0 - m, y1 + m, z1 + m
    c, l = (y0 + y1) / 2, (y1 - y0) / 2
    fl = min(fl, l)
    r = (l * l + fl * fl) / (2 * fl)
    return z1 - r + np.sqrt(np.maximum(r * r - (np.asarray(y, float) - c) ** 2, 0))


FL_D = 3.6                                         # flèche des arches du dos


def toit(x):
    return TOIT_Z - np.asarray(x, float) ** 2 / (2 * TOIT_R)


# ------------------------------------------------------------------ LES LETTRES (celles du couteau)
def lettres(pas=3.4):
    """polygones (u vers la droite, v vers le bas, hauteur 1) -> même dessin que Fc.d_numero, arcs allégés"""
    R = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    N = [[(0.00, 0.00), (0.31, 0.00), (0.69, 0.605), (0.69, 0.13), (0.62, 0.13), (0.62, 0.00), (0.92, 0.00), (0.92, 0.13), (0.85, 0.13), (0.85, 1.00), (0.76, 1.00), (0.23, 0.285),
          (0.23, 0.87), (0.30, 0.87), (0.30, 1.00), (0.00, 1.00), (0.00, 0.87), (0.07, 0.87), (0.07, 0.13), (0.00, 0.13)]]
    o = [[(1.14 + 0.177 * math.cos(t), 0.20 + 1.08 * 0.177 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12)[:-1]],
         [(1.14 + 0.073 * math.cos(t), 0.20 + 1.08 * 0.073 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 8)[:-1]]]
    barre = [R(1.00, 0.46, 1.28, 0.55)]
    # le 5 : barre du haut, hampe, panse ouverte
    ext, dede = arc(0.315, 0.665, 0.335, 142, -101, 11), arc(0.300, 0.665, 0.170, -121, 132, 8)
    cinq = [[(1.50 + u, v) for u, v in [(0.25, 0.17), (0.60, 0.17), (0.60, 0.00), (0.10, 0.00), (0.10, 0.52)] + dede + [(0.18, 0.76), (0.02, 0.76)] + ext]]
    return [N, o, barre, cinq]


def d_numero(U, V):
    return Fc.d_numero(U, V)
