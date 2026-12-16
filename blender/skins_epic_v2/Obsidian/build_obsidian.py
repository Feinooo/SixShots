# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : OBSIDIAN — « Forge Basaltique » (Volcan & Enclume).

Silhouette 100 % sur mesure :
  - Canon polygonal massif en dalles de basalte taillées à facettes + crête dorsale volcanique
    creusée d'un couloir de visée (strictement < Z=0.0928 sur tout le canon !).
  - Lourde sous-garde basaltique crantée en dents de forge + colliers de bronze martelé.
  - 3 paires d'évents / persiennes thermiques obliques (Corps_Event_1..3) articulées le long
    du canon autour de AxeEvent_1..3, dissimulant de fines fentes de braise (Corps_Foyer_Lueur).
  - Barillet hexagonal massif facetté (style='hex') cerclé de bronze avec fines fissures de magma
    incrustées dans les facettes (Barillet_Lueur).
  - Gros chien marteau de forgeron (Chien, modelé abattu, dégagé pour pivoter de 24°).
  - Pontet carré massif en basalte-fer forgé, détente anguleuse en bronze martelé.
  - Crosse trapézoïdale anguleuse bandée charbon terminée par un pommeau enclume en bronze forgé.
"""
import os
import sys
import math
import bmesh
from mathutils import Vector, Matrix

RACINE_V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RACINE_V2 not in sys.path:
    sys.path.insert(0, RACINE_V2)

import commun_epic_v2 as c


def _sec_dalle_basalte(y, cz, rx_haut, rx_mil, rx_bas, z_haut, z_ep_h, z_ep_b, z_bas):
    """Section polygonale 8 pans asymétrique façon dalle de basalte taillée."""
    return [
        ( rx_haut, y, z_haut),
        ( rx_mil,  y, z_ep_h),
        ( rx_mil,  y, z_ep_b),
        ( rx_bas,  y, z_bas),
        (-rx_bas,  y, z_bas),
        (-rx_mil,  y, z_ep_b),
        (-rx_mil,  y, z_ep_h),
        (-rx_haut, y, z_haut),
    ]


def _sec_crosse_trapeze(y_av, y_ar, z, rx_av, rx_ar, chanf=0.0032):
    """Section octogonale trapézoïdale dans le plan XY (pour loft de crosse verticale)."""
    return [
        ( rx_av - chanf, y_av,         z),
        ( rx_av,         y_av + chanf, z),
        ( rx_ar,         y_ar - chanf, z),
        ( rx_ar - chanf, y_ar,         z),
        (-rx_ar + chanf, y_ar,         z),
        (-rx_ar,         y_ar - chanf, z),
        (-rx_av,         y_av + chanf, z),
        (-rx_av + chanf, y_av,         z),
    ]


def _creer_materiaux(b):
    """Palette Forge Basaltique : basalte-acier volcanique, fer sombre, bronze martelé, grip charbon, lave."""
    b.mat("Basalte", c.mat_pierre_basalte(
        "Obs_Basalte", col_base=(72, 68, 78), col_arete=(124, 114, 126),
        metal=0.34, rugo=0.56, echelle=54.0, force_bump=0.22
    ))
    b.mat("Forge", c.mat_metal_brosse(
        "Obs_Forge", col_base=(70, 66, 75), col_arete=(120, 114, 126),
        metal=0.84, rugo=0.44, echelle_grain=150.0, force_bump=0.10
    ))
    b.mat("Bronze", c.mat_metal_brosse(
        "Obs_Bronze", col_base=(186, 110, 68), col_arete=(226, 158, 108),
        metal=0.88, rugo=0.37, echelle_grain=135.0, force_bump=0.11
    ))
    b.mat("Grip", c.mat_grip(
        "Obs_Grip", col_base=(54, 50, 56), col_creux=(36, 33, 38),
        rugo=0.72, echelle=125.0, force_bump=0.22
    ))
    b.mat("Laiton", c.mat_metal_brosse(
        "Obs_Laiton", col_base=(208, 166, 92), col_arete=(238, 204, 132),
        metal=0.86, rugo=0.35, echelle_grain=160.0, force_bump=0.05
    ))
    b.mat("Lave", c.mat_lueur("Obs_Lave", (255, 96, 26), force=4.2))


def _construire_carcasse(b):
    """Carcasse monolithique en basalte taillé, cran de mire arrière en U, pontet carré massif."""

    # 1) Pont supérieur (top strap) facetté — s'arrête en Y=+0.0160 pour dégager totalement le chien !
    def _pont_sup(bm):
        # Flancs du pont supérieur en 2 rails basaltiques biseautés laissant un sillon central
        for s in (-1.0, 1.0):
            pts = [
                (-0.0445, 0.0715), (-0.0445, 0.0858),
                (-0.0180, 0.0865), ( 0.0158, 0.0858),
                ( 0.0158, 0.0735), ( 0.0085, 0.0715),
            ]
            x0, x1 = (0.0038, 0.0132) if s > 0 else (-0.0132, -0.0038)
            c.bm_prisme(bm, pts, x0, x1)
        # Fond central du pont supérieur (sous le sillon de visée, jusqu'au bouclier Y=+0.0158)
        c.bm_prisme(bm, [
            (-0.0445, 0.0715), (-0.0445, 0.0820),
            ( 0.0158, 0.0822), ( 0.0158, 0.0735),
            ( 0.0085, 0.0715),
        ], -0.0042, 0.0042)
        # Chanfreins d'épaule latéraux sur la fenêtre de barillet (flancs ouverts derrière Y=+0.0158)
        for s in (-1.0, 1.0):
            x0, x1 = (0.0126, 0.0168) if s > 0 else (-0.0168, -0.0126)
            c.bm_prisme(bm, [
                (-0.0445, 0.0725), (-0.0445, 0.0815),
                (-0.0300, 0.0825), ( 0.0158, 0.0815),
                ( 0.0158, 0.0720), ( 0.0085, 0.0720),
            ], x0, x1)

    b.ajouter_partie("Corps_Carcasse", "Carc_PontSup", _pont_sup, "Basalte", bevel=0.0007, lisse=False)

    # 2) Bouclier arrière (recoil shield), joues latérales & couloir du chien (100 % libre pour 24° !)
    def _bouclier_et_joues(bm):
        # Joues gauche & droite : canal central |X| <= 0.0056, puis abaissées sous Z=0.066 derrière Y=+0.020
        # pour dégager complètement la grosse tête du chien marteau !
        for s in (-1.0, 1.0):
            x0, x1 = (0.0058, 0.0180) if s > 0 else (-0.0180, -0.0058)
            c.bm_prisme(bm, [
                (0.0078, 0.0215), (0.0078, 0.0730),
                (0.0160, 0.0730), (0.0182, 0.0640),
                (0.0395, 0.0565), (0.0480, 0.0390),
                (0.0465, 0.0220), (0.0340, 0.0095),
                (0.0110, 0.0095),
            ], x0, x1)
            # Biseau extérieur en dalle basaltique
            x2, x3 = (0.0176, 0.0212) if s > 0 else (-0.0212, -0.0176)
            c.bm_prisme(bm, [
                (0.0086, 0.0285), (0.0086, 0.0650),
                (0.0210, 0.0650), (0.0370, 0.0525),
                (0.0415, 0.0310), (0.0270, 0.0165),
                (0.0110, 0.0165),
            ], x2, x3)
        # Cloison frontale du bouclier de recul (Y=0.0078..0.0132) — protège les amorces
        c.bm_prisme(bm, [
            (0.0078, 0.0215), (0.0078, 0.0725),
            (0.0132, 0.0725), (0.0132, 0.0215),
        ], -0.0062, 0.0062)
        # Corps bas sous le canal du chien (Z <= 0.0320 — 2.5+ mm sous le bas du chien armé à -24° !)
        c.bm_prisme(bm, [
            (0.0080, 0.0095), (0.0080, 0.0320),
            (0.0360, 0.0320), (0.0470, 0.0230),
            (0.0350, 0.0095),
        ], -0.0062, 0.0062)
        # Soie arrière (beavertail) sous la course du chien (Z <= 0.0355 en Y=0.046..0.058)
        c.bm_prisme(bm, [
            (0.0360, 0.0245), (0.0460, 0.0355),
            (0.0585, 0.0340), (0.0550, 0.0235),
            (0.0420, 0.0180),
        ], -0.0128, 0.0128)

    b.ajouter_partie("Corps_Carcasse", "Carc_Bouclier", _bouclier_et_joues, "Basalte", bevel=0.0007, lisse=False)

    # 3) Pont inférieur sous le barillet & culasse avant (passage libre à gauche +X pour la grue !)
    def _pont_inf(bm):
        # Pont inférieur principal décalé vers -X près de la charnière avant (Grue en X=+0.0065, Z=0.0205)
        c.bm_prisme(bm, [
            (-0.0445, 0.0125), (-0.0445, 0.0222),
            ( 0.0120, 0.0222), ( 0.0120, 0.0095),
            (-0.0220, 0.0095), (-0.0390, 0.0110),
        ], -0.0142, 0.0018)
        # Épaulement droit complet sous le barillet
        c.bm_prisme(bm, [
            (-0.0445, 0.0145), (-0.0445, 0.0222),
            ( 0.0085, 0.0222), ( 0.0085, 0.0125),
        ], -0.0172, -0.0135)
        # Raccord arrière-gauche (derrière la grue, Y > -0.036)
        c.bm_prisme(bm, [
            (-0.0330, 0.0120), (-0.0330, 0.0215),
            ( 0.0120, 0.0215), ( 0.0120, 0.0105),
        ], 0.0012, 0.0140)
        # Massif de culasse avant devant le barillet (Y=-0.058..-0.0435)
        c.bm_prisme(bm, [
            (-0.0580, 0.0235), (-0.0580, 0.0785),
            (-0.0435, 0.0785), (-0.0435, 0.0235),
        ], -0.0178, 0.0178)
        # Bosse de butée avant sous le verrou de grue (devant Y=-0.052)
        c.bm_prisme(bm, [
            (-0.0595, 0.0140), (-0.0595, 0.0250),
            (-0.0525, 0.0250), (-0.0525, 0.0140),
        ], -0.0140, 0.0125)

    b.ajouter_partie("Corps_Carcasse", "Carc_PontInf", _pont_inf, "Forge", bevel=0.0006, lisse=False)

    # 4) Cran de mire arrière en U parfaitement dégagé (Y=0.0110..0.0215, ponté au-dessus de Z=0.0850 !)
    def _cran_mire(bm):
        for s in (-1.0, 1.0):
            x0, x1 = (0.0044, 0.0115) if s > 0 else (-0.0115, -0.0044)
            c.bm_prisme(bm, [
                (0.0110, 0.0845), (0.0110, 0.0958),
                (0.0195, 0.0964), (0.0218, 0.0928),
                (0.0218, 0.0850),
            ], x0, x1)
        # Seuil de l'encoche en U (Z=0.0850..0.0890 — 5.2 mm sous Z=0.0942 et 2.2 mm au-dessus du chien !)
        c.bm_prisme(bm, [
            (0.0110, 0.0825), (0.0110, 0.0890),
            (0.0185, 0.0890), (0.0185, 0.0850),
            (0.0155, 0.0825),
        ], -0.0048, 0.0048)

    b.ajouter_partie("Corps_Carcasse", "Carc_MireAr", _cran_mire, "Basalte", bevel=0.0004, lisse=False)

    # 5) Pontet carré massif forgé (segments convexes propres)
    def _pontet_carre(bm):
        # Montant avant épais anguleux
        c.bm_prisme(bm, [
            (-0.0390, 0.0135), (-0.0315, 0.0135),
            (-0.0290, -0.0160), (-0.0375, -0.0195),
        ], -0.0076, 0.0076)
        # Barre inférieure plate d'enclume
        c.bm_prisme(bm, [
            (-0.0375, -0.0195), (-0.0290, -0.0150),
            ( 0.0075, -0.0150), ( 0.0130, -0.0205),
            (-0.0335, -0.0225),
        ], -0.0080, 0.0080)
        # Montant arrière rejoignant le devant de la crosse
        c.bm_prisme(bm, [
            (0.0065, -0.0155), (0.0130, -0.0205),
            (0.0185, -0.0045), (0.0115,  0.0020),
        ], -0.0076, 0.0076)
        # Dalle de renfort avant-bas du pontet (silhouette carrée agressive)
        c.bm_prisme(bm, [
            (-0.0415, -0.0135), (-0.0355, -0.0095),
            (-0.0335, -0.0225), (-0.0405, -0.0215),
        ], -0.0092, 0.0092)

    b.ajouter_partie("Corps_Carcasse", "Carc_Pontet", _pontet_carre, "Forge", bevel=0.0006, lisse=False)

    # 6) Plaques latérales, loquet de barillet, repères mire & rivets en bronze forgé
    def _garnitures_bronze(bm):
        for s in (-1.0, 1.0):
            # Plaquette de forge en losange sur chaque joue de carcasse
            x0, x1 = (0.0205, 0.0226) if s > 0 else (-0.0226, -0.0205)
            c.bm_prisme(bm, [
                (0.0130, 0.0365), (0.0230, 0.0565),
                (0.0355, 0.0480), (0.0275, 0.0255),
            ], x0, x1)
            # Repère bronze sur le coin arrière de chaque oreille de mire (lisibilité ADS)
            xr0, xr1 = (0.0056, 0.0098) if s > 0 else (-0.0098, -0.0056)
            c.bm_boite(bm, (xr0, 0.0202, 0.0928), (xr1, 0.0222, 0.0954))
            # Rivets 6 pans de forge sur la joue & le pontet
            px = s * 0.0224
            for (ry, rz) in ((0.0170, 0.0405), (0.0245, 0.0510), (0.0315, 0.0445), (0.0255, 0.0295)):
                c.bm_vis(bm, (px, ry, rz), axe="X", rayon=0.0019, prof=0.0016, seg=6)
            # Vis d'axe du chien apparente (bronze forgé)
            c.bm_vis(bm, (s * 0.0214, 0.0210, 0.0410), axe="X", rayon=0.0030, prof=0.0018, seg=6)
            # Rivet avant du pontet carré
            c.bm_vis(bm, (s * 0.0092, -0.0365, -0.0175), axe="X", rayon=0.0020, prof=0.0016, seg=6)
        # Loquet de déverrouillage du barillet sur le flanc GAUCHE (+X)
        c.bm_prisme(bm, [
            (0.0115, 0.0535), (0.0225, 0.0555),
            (0.0260, 0.0495), (0.0130, 0.0475),
        ], 0.0210, 0.0252)

    b.ajouter_partie("Corps_Carcasse", "Carc_Bronze", _garnitures_bronze, "Bronze", bevel=0.0, lisse=False)


def _construire_canon(b):
    """Canon polygonal massif en dalles de basalte + sous-garde crantée + crête volcanique + guidon."""

    # 1) Tube interne acier-forge + bouche creusée réelle (Z=0.0600, Y=-0.0435..-0.2355)
    def _tube_interne(bm):
        # Fût interne sombre sous les dalles et les évents thermiques
        c.bm_cyl(bm, 0.0118, -0.2260, -0.0435, (0.0, 0.0600), seg=12, axe="Y")
        # Bouche de canon réelle creusée (anneau épais + fond de canon sombre)
        c.bm_anneau(bm, (0.0, -0.2315, 0.0600), 0.0102, 0.0056, 0.0095, axe="Y", seg=14)
        c.bm_cyl(bm, 0.0058, -0.2268, -0.2210, (0.0, 0.0600), seg=12, axe="Y")
        # Parois internes de la chambre de chauffe (creux sombre derrière les évents thermiques)
        c.bm_boite(bm, (-0.0102, -0.1940, 0.0545), (0.0102, -0.0740, 0.0745))

    b.ajouter_partie("Corps_Canon", "Can_Tube", _tube_interne, "Forge", bevel=0.0004, lisse=True)

    # 2) Enveloppe polygonale en dalles de basalte taillées à facettes
    def _dalles_basalte(bm):
        # Segment arrière massif (culasse de canon Y=-0.0435..-0.078)
        s_ar = [
            _sec_dalle_basalte(-0.0435, 0.060, 0.0118, 0.0185, 0.0138, 0.0858, 0.0750, 0.0465, 0.0360),
            _sec_dalle_basalte(-0.0580, 0.060, 0.0114, 0.0192, 0.0145, 0.0865, 0.0755, 0.0455, 0.0355),
            _sec_dalle_basalte(-0.0780, 0.060, 0.0106, 0.0172, 0.0135, 0.0855, 0.0745, 0.0470, 0.0375),
        ]
        c.bm_loft(bm, s_ar)

        # Zone centrale creusée sur les flancs (Y=-0.078..-0.192) pour loger les 3 persiennes thermiques !
        # -> Poutre supérieure + poutre inférieure basaltiques + 2 ponts obliques entre évents
        s_bas_centre = [
            _sec_dalle_basalte(-0.0780, 0.052, 0.0108, 0.0155, 0.0132, 0.0575, 0.0535, 0.0455, 0.0375),
            _sec_dalle_basalte(-0.1350, 0.052, 0.0104, 0.0150, 0.0128, 0.0570, 0.0530, 0.0455, 0.0380),
            _sec_dalle_basalte(-0.1920, 0.052, 0.0100, 0.0146, 0.0122, 0.0568, 0.0530, 0.0460, 0.0385),
        ]
        c.bm_loft(bm, s_bas_centre)

        # Massif de bouche polygonal facetté en basalte (Y=-0.192..-0.2355)
        s_bouche = [
            _sec_dalle_basalte(-0.1920, 0.060, 0.0104, 0.0168, 0.0132, 0.0848, 0.0745, 0.0470, 0.0385),
            _sec_dalle_basalte(-0.2140, 0.060, 0.0108, 0.0176, 0.0138, 0.0858, 0.0755, 0.0465, 0.0380),
            _sec_dalle_basalte(-0.2310, 0.060, 0.0098, 0.0158, 0.0122, 0.0840, 0.0735, 0.0480, 0.0405),
            _sec_dalle_basalte(-0.2355, 0.060, 0.0085, 0.0132, 0.0104, 0.0805, 0.0710, 0.0505, 0.0435),
        ]
        c.bm_loft(bm, s_bouche)

        # Crête dorsale volcanique (2 rails crénelés encadrant le couloir de mire central — Z <= 0.0885 !)
        for s in (-1.0, 1.0):
            x0, x1 = (0.0038, 0.0108) if s > 0 else (-0.0108, -0.0038)
            c.bm_prisme(bm, [
                (-0.2220, 0.0785), (-0.2220, 0.0860),
                (-0.1920, 0.0878), (-0.1740, 0.0855),
                (-0.1550, 0.0880), (-0.1350, 0.0855),
                (-0.1150, 0.0882), (-0.0950, 0.0855),
                (-0.0740, 0.0882), (-0.0445, 0.0865),
                (-0.0445, 0.0775),
            ], x0, x1)
        # Fond plat du couloir de mire dorsal (Z=0.0825)
        c.bm_prisme(bm, [
            (-0.2260, 0.0755), (-0.2260, 0.0820),
            (-0.0445, 0.0822), (-0.0445, 0.0755),
        ], -0.0042, 0.0042)

        # Cloisons basaltiques obliques entre les 3 évents thermiques (jeu franc avec les volets mobiles)
        for y_sep in (-0.115, -0.155):
            for s in (-1.0, 1.0):
                x0, x1 = (0.0095, 0.0152) if s > 0 else (-0.0152, -0.0095)
                c.bm_prisme(bm, [
                    (y_sep - 0.0028, 0.0555), (y_sep + 0.0005, 0.0775),
                    (y_sep + 0.0038, 0.0775), (y_sep + 0.0005, 0.0555),
                ], x0, x1)

    b.ajouter_partie("Corps_Canon", "Can_Basalte", _dalles_basalte, "Basalte", bevel=0.0007, lisse=False)

    # 3) Lourde sous-garde basaltique crantée (enveloppe la tige d'éjection + 4 dents volcaniques !)
    def _sous_garde_crantee(bm):
        # Fût principal de la sous-garde sous le canon (Y=-0.052..-0.226, Z=0.028..0.044)
        s_sg = [
            _sec_dalle_basalte(-0.0520, 0.036, 0.0132, 0.0152, 0.0110, 0.0445, 0.0405, 0.0315, 0.0255),
            _sec_dalle_basalte(-0.1220, 0.036, 0.0126, 0.0146, 0.0102, 0.0445, 0.0405, 0.0320, 0.0265),
            _sec_dalle_basalte(-0.1950, 0.037, 0.0118, 0.0138, 0.0094, 0.0448, 0.0410, 0.0330, 0.0285),
            _sec_dalle_basalte(-0.2270, 0.039, 0.0105, 0.0122, 0.0082, 0.0455, 0.0425, 0.0360, 0.0325),
        ]
        c.bm_loft(bm, s_sg)
        # 4 grosses dents basaltiques crantées le long du bord inférieur
        dents = [
            (-0.072, -0.098, 0.0205, 0.0235),
            (-0.106, -0.132, 0.0215, 0.0245),
            (-0.140, -0.166, 0.0225, 0.0255),
            (-0.174, -0.200, 0.0240, 0.0270),
        ]
        for ya, yb, zb_av, zb_ar in dents:
            c.bm_prisme(bm, [
                (yb, 0.0310), (ya, 0.0305),
                (ya - 0.0035, zb_ar), (yb + 0.0050, zb_av),
                (yb, zb_av + 0.0040),
            ], -0.0102, 0.0102)

    b.ajouter_partie("Corps_Canon", "Can_SousGarde", _sous_garde_crantee, "Basalte", bevel=0.0006, lisse=False)

    # 4) Colliers de bronze martelé, mors de bouche & guidon ADS fin centré en X=0
    def _bronze_et_guidon(bm):
        # 2 colliers de bronze forgé cerclant la jonction canon / sous-garde
        for yb, ep in ((-0.0680, 0.0100), (-0.2040, 0.0115)):
            for s in (-1.0, 1.0):
                x0, x1 = (0.0136, 0.0188) if s > 0 else (-0.0188, -0.0136)
                c.bm_prisme(bm, [
                    (yb - ep * 0.5, 0.0330), (yb - ep * 0.5, 0.0765),
                    (yb + ep * 0.5, 0.0765), (yb + ep * 0.5, 0.0330),
                ], x0, x1)
                c.bm_vis(bm, (s * 0.0188, yb, 0.0660), axe="X", rayon=0.0019, prof=0.0016, seg=6)
                c.bm_vis(bm, (s * 0.0188, yb, 0.0440), axe="X", rayon=0.0019, prof=0.0016, seg=6)
            # Pontet bas de collier sous la sous-garde
            c.bm_boite(bm, (-0.0138, yb - ep * 0.45, 0.0260), (0.0138, yb + ep * 0.45, 0.0315))
        # Crocs/équerres de bouche en bronze forgé
        for s in (-1.0, 1.0):
            x0, x1 = (0.0102, 0.0154) if s > 0 else (-0.0154, -0.0102)
            c.bm_prisme(bm, [
                (-0.2368, 0.0455), (-0.2330, 0.0560),
                (-0.2230, 0.0560), (-0.2230, 0.0420),
                (-0.2335, 0.0405),
            ], x0, x1)
        # Guidon fin en bronze/fer centré en X=0 (Y=-0.2225..-0.2335, sommet exact Z=0.0946 !)
        c.bm_prisme(bm, [
            (-0.2335, 0.0825), (-0.2305, 0.0946),
            (-0.2265, 0.0946), (-0.2225, 0.0835),
        ], -0.0013, 0.0013)

    b.ajouter_partie("Corps_Canon", "Can_Bronze", _bronze_et_guidon, "Bronze", bevel=0.0003, lisse=False)

    # Embase basaltique basse du guidon (hors zone Y>-0.22)
    def _embase_guidon(bm):
        c.bm_prisme(bm, [
            (-0.2340, 0.0815), (-0.2320, 0.0870),
            (-0.2220, 0.0870), (-0.2215, 0.0815),
        ], -0.0042, 0.0042)

    b.ajouter_partie("Corps_Canon", "Can_EmbaseGuidon", _embase_guidon, "Basalte", bevel=0.0004, lisse=False)


def _construire_events_et_foyer(b):
    """3 rangées de persiennes thermiques articulées (Corps_Event_1..3) + fines fentes de braise (Corps_Foyer_Lueur)."""
    events_y = (-0.095, -0.135, -0.175)

    for idx, yc in enumerate(events_y, start=1):
        nom = f"Corps_Event_{idx}"
        # Marqueur exact demandé par le contrat
        b.marqueur(f"AxeEvent_{idx}", (0.0, yc, 0.068))

        # Volet basaltique oblique gauche + droite combinés par rangée Y
        # Jeu franc (~3 mm) vis-à-vis des cloisons et strictement |X| >= 0.0116, Z <= 0.0785 !
        def _volet_basalte(bm, yc=yc):
            for s in (-1.0, 1.0):
                # Dalle oblique profilée en persienne (biseautée vers l'avant et l'extérieur)
                x_in = s * 0.0116
                x_out = s * 0.0196
                x0, x1 = min(x_in, x_out), max(x_in, x_out)
                c.bm_prisme(bm, [
                    (yc - 0.0135, 0.0565), (yc - 0.0100, 0.0755),
                    (yc + 0.0115, 0.0780), (yc + 0.0132, 0.0735),
                    (yc + 0.0085, 0.0560),
                ], x0, x1)
                # Arête externe biseautée façon écaille volcanique
                x_e0, x_e1 = (0.0190, 0.0216) if s > 0 else (-0.0216, -0.0190)
                c.bm_prisme(bm, [
                    (yc - 0.0095, 0.0600), (yc - 0.0065, 0.0725),
                    (yc + 0.0092, 0.0742), (yc + 0.0065, 0.0595),
                ], x_e0, x_e1)

        def _volet_bronze(bm, yc=yc):
            for s in (-1.0, 1.0):
                # Charnière / étrier bronze forgé au niveau de Z=0.068 + lèvre supérieure
                x0, x1 = (0.0108, 0.0205) if s > 0 else (-0.0205, -0.0108)
                c.bm_boite(bm, (x0, yc - 0.0040, 0.0660), (x1, yc + 0.0040, 0.0702))
                c.bm_vis(bm, (s * 0.0212, yc, 0.0680), axe="X", rayon=0.0018, prof=0.0016, seg=6)
                # Liseré bronze sur le bord arrière de la persienne
                x2, x3 = (0.0116, 0.0202) if s > 0 else (-0.0202, -0.0116)
                c.bm_prisme(bm, [
                    (yc + 0.0090, 0.0568), (yc + 0.0125, 0.0742),
                    (yc + 0.0145, 0.0732), (yc + 0.0110, 0.0562),
                ], x2, x3)

        b.ajouter_partie(nom, f"Event_{idx}_Basalte", _volet_basalte, "Basalte", bevel=0.0005, lisse=False)
        b.ajouter_partie(nom, f"Event_{idx}_Bronze", _volet_bronze, "Bronze", bevel=0.0, lisse=False)

    # Fines fentes de braise cachées sous les 3 évents thermiques (Corps_Foyer_Lueur)
    def _foyer_lueur(bm):
        for yc in events_y:
            for s in (-1.0, 1.0):
                # Fine fente oblique rougeoyante nichée à |X|=0.0102..0.0120 sous chaque volet
                x0, x1 = (0.0101, 0.0121) if s > 0 else (-0.0121, -0.0101)
                c.bm_prisme(bm, [
                    (yc - 0.0100, 0.0600), (yc - 0.0070, 0.0725),
                    (yc + 0.0085, 0.0740), (yc + 0.0055, 0.0615),
                ], x0, x1)
                # Très fin filet de braise visible dans l'interstice bas sous le volet (1.5 mm)
                xb0, xb1 = (0.0104, 0.0132) if s > 0 else (-0.0132, -0.0104)
                c.bm_boite(bm, (xb0, yc - 0.0075, 0.0575), (xb1, yc + 0.0065, 0.0596))

    b.ajouter_partie("Corps_Foyer_Lueur", "Foyer_Lueur", _foyer_lueur, "Lave", bevel=0.0, lisse=False)


def _construire_barillet(b):
    """Barillet hexagonal massif facetté (style='hex') + frettes bronze + fines fissures de magma (Barillet_Lueur)."""
    centre = (0.0, -0.0185, 0.0465)
    cx, cy, cz = centre
    r_cyl = 0.0214
    longueur = 0.0460
    y0 = cy - longueur * 0.5
    y1 = cy + longueur * 0.5

    b.construire_barillet_complet(
        centre=centre,
        r_cyl=r_cyl,
        longueur=longueur,
        mat_corps="Basalte",
        mat_detail="Bronze",
        mat_douille="Laiton",
        mat_ogive="Bronze",
        mat_lueur=None,   # Fissures magma sur mesure sur les 6 facettes hexagonales !
        style="hex",
        segments_ext=18,
        y_tige_av=-0.116,
    )

    # 6 agrafes de bronze forgé sur les arêtes de l'hexagone (vertices à 30° + 60°*k)
    def _agrafes_barillet(bm):
        r_vert = r_cyl * 1.035
        for k in range(6):
            ang = math.radians(30.0 + 60.0 * k)
            px = cx + r_vert * math.cos(ang)
            pz = cz + r_vert * math.sin(ang)
            M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0011, -0.0130, -0.0020), (0.0012, 0.0130, 0.0020), xform=M)

    b.ajouter_partie("Barillet", "Barillet_Agrafes", _agrafes_barillet, "Bronze", bevel=0.0003, lisse=False)

    # Fines fissures de magma incrustées sur les 6 faces planes de l'hexagone (faces à 60°*k, apothème = r_cyl*1.04*cos30°)
    def _fissures_magma(bm):
        r_flat = r_cyl * 1.04 * math.cos(math.radians(30.0)) + 0.00035
        for k in range(6):
            ang = math.radians(60.0 * k)
            nx, nz = math.cos(ang), math.sin(ang)
            # Vecteur tangent dans le plan XZ sur la facette plane
            tx, tz = -nz, nx
            # Fissure fine en zigzag léger le long de Y (2 segments minces ~1.1 mm de large)
            p_base = Vector((cx + nx * r_flat, cy, cz + nz * r_flat))
            M = Matrix.Translation(p_base) @ Matrix.Rotation(-ang, 4, "Y")
            # Segment 1 (avant -> milieu, incliné)
            M1 = M @ Matrix.Translation((0.0, -0.0065, -0.0008)) @ Matrix.Rotation(math.radians(14), 4, "X")
            c.bm_boite(bm, (-0.0005, -0.0092, -0.00075), (0.00055, 0.0082, 0.00075), xform=M1)
            # Segment 2 (milieu -> arrière, contre-incliné)
            M2 = M @ Matrix.Translation((0.0, 0.0072, 0.0009)) @ Matrix.Rotation(math.radians(-16), 4, "X")
            c.bm_boite(bm, (-0.0005, -0.0078, -0.00075), (0.00055, 0.0088, 0.00075), xform=M2)

    b.ajouter_partie("Barillet_Lueur", "Barillet_Fissures", _fissures_magma, "Lave", bevel=0.0, lisse=False)


def _construire_chien_et_detente(b):
    """Gros chien marteau de forgeron (modelé abattu) + détente anguleuse forgée."""

    # Chien : pivot en (0.0, 0.0210, 0.0410), bras interne dans la fente (|X|<=0.0044),
    # grosse tête de marteau de forgeron dégagée derrière Y=+0.0195 (0 collision avec pont sup & mire !)
    def _chien_corps(bm):
        # Bras de pivot interne dans la fente de carcasse (Y >= 0.0155 sous Z=0.068)
        c.bm_prisme(bm, [
            (0.0165, 0.0365), (0.0175, 0.0680),
            (0.0305, 0.0705), (0.0325, 0.0505),
            (0.0265, 0.0365),
        ], -0.0044, 0.0044)
        # Grosse tête de marteau de forgeron dégagée derrière le pont supérieur (Y=0.0195..0.0385, Z<=0.0828)
        c.bm_prisme(bm, [
            (0.0195, 0.0675), (0.0195, 0.0818),
            (0.0365, 0.0828), (0.0385, 0.0735),
            (0.0315, 0.0665),
        ], -0.0074, 0.0074)
        # Panne arrière (crête de pouce biseautée façon marteau de forgeron)
        c.bm_prisme(bm, [
            (0.0345, 0.0735), (0.0355, 0.0822),
            (0.0505, 0.0798), (0.0515, 0.0762),
            (0.0380, 0.0722),
        ], -0.0062, 0.0062)
        # Nez percuteur bas frappant le bouclier de recul en Z=0.060 (sous le pont sup Z=0.0715)
        c.bm_boite(bm, (-0.0032, 0.0135, 0.0575), (0.0032, 0.0190, 0.0645))

    def _chien_bronze(bm):
        # Fret / bague en bronze martelé serrant le marteau + stries de panne
        c.bm_boite(bm, (-0.0080, 0.0245, 0.0695), (0.0080, 0.0315, 0.0824))
        for k in range(3):
            ys = 0.0395 + k * 0.0034
            c.bm_boite(bm, (-0.0066, ys, 0.0806), (0.0066, ys + 0.0016, 0.0824))

    b.ajouter_partie("Chien", "Chien_Marteau", _chien_corps, "Basalte", bevel=0.0005, lisse=False)
    b.ajouter_partie("Chien", "Chien_Fret", _chien_bronze, "Bronze", bevel=0.0002, lisse=False)

    # Détente : pivot en (0.0, -0.0075, 0.0115), lame forgée courbe dans le pontet carré
    def _detente(bm):
        c.bm_prisme(bm, [
            (-0.0115,  0.0140), (-0.0040,  0.0140),
            (-0.0020,  0.0005), (-0.0055, -0.0105),
            (-0.0115, -0.0125), (-0.0125, -0.0085),
            (-0.0082, -0.0010),
        ], -0.0034, 0.0034)
        # Patin strié de détente
        c.bm_boite(bm, (-0.0040, -0.0118, -0.0112), (0.0040, -0.0078, -0.0025))

    b.ajouter_partie("Detente", "Detente_Lame", _detente, "Bronze", bevel=0.0004, lisse=False)


def _construire_crosse(b):
    """Crosse trapézoïdale anguleuse bandée enveloppant Prise=(0, 0.028, -0.014) + pommeau enclume en bronze forgé."""

    # 1) Âme structurale en fer-basalte (armature avant/arrière + embase tang)
    def _armature_crosse(bm):
        sections = [
            _sec_crosse_trapeze(0.0125, 0.0470,  0.0220, 0.0138, 0.0148, 0.0030),
            _sec_crosse_trapeze(0.0100, 0.0495,  0.0040, 0.0140, 0.0155, 0.0032),
            _sec_crosse_trapeze(0.0095, 0.0525, -0.0140, 0.0142, 0.0160, 0.0034),  # Prise exacte (0, 0.028, -0.014)
            _sec_crosse_trapeze(0.0170, 0.0620, -0.0420, 0.0148, 0.0170, 0.0036),
            _sec_crosse_trapeze(0.0265, 0.0725, -0.0720, 0.0156, 0.0182, 0.0038),
            _sec_crosse_trapeze(0.0340, 0.0805, -0.0955, 0.0165, 0.0192, 0.0040),
        ]
        c.bm_loft(bm, sections)

    b.ajouter_partie("Corps_Crosse", "Crosse_Ame", _armature_crosse, "Forge", bevel=0.0006, lisse=False)

    # 2) Bandages charbon anguleux enroulés en oblique autour de la crosse (6 spires trapézoïdales)
    def _bandages_charbon(bm):
        spires = [
            (0.0110, 0.0485,  0.0080, -0.0055, 0.0156, 0.0172),
            (0.0092, 0.0518, -0.0040, -0.0185, 0.0159, 0.0176),
            (0.0128, 0.0568, -0.0170, -0.0325, 0.0162, 0.0180),
            (0.0180, 0.0630, -0.0310, -0.0475, 0.0166, 0.0186),
            (0.0235, 0.0692, -0.0460, -0.0635, 0.0171, 0.0192),
            (0.0290, 0.0752, -0.0620, -0.0795, 0.0177, 0.0198),
            (0.0332, 0.0798, -0.0780, -0.0935, 0.0182, 0.0204),
        ]
        for idx, (yav, yar, z_h, z_b, rx_av, rx_ar) in enumerate(spires):
            # Léger décalage diagonal (inclinaison alternée subtile pour effet bandage croisé)
            tilt = 0.0028 if (idx % 2 == 0) else -0.0020
            s_haut = _sec_crosse_trapeze(yav + 0.0012, yar - 0.0010, z_h + tilt, rx_av, rx_ar, 0.0036)
            s_mil = _sec_crosse_trapeze(yav - 0.0006, yar + 0.0008, (z_h + z_b) * 0.5, rx_av + 0.0013, rx_ar + 0.0013, 0.0038)
            s_bas = _sec_crosse_trapeze(yav + 0.0022, yar + 0.0020, z_b - tilt * 0.5, rx_av, rx_ar, 0.0036)
            c.bm_loft(bm, [s_haut, s_mil, s_bas])

    b.ajouter_partie("Corps_Crosse", "Crosse_Bandages", _bandages_charbon, "Grip", bevel=0.0005, lisse=False)

    # 3) Plaques de flanc basaltiques en coin sur le haut de crosse + garde-main avant
    def _plaques_basalte(bm):
        for s in (-1.0, 1.0):
            x0, x1 = (0.0155, 0.0186) if s > 0 else (-0.0186, -0.0155)
            c.bm_prisme(bm, [
                (0.0160,  0.0175), (0.0430,  0.0195),
                (0.0480, -0.0050), (0.0210, -0.0030),
            ], x0, x1)

    b.ajouter_partie("Corps_Crosse", "Crosse_Plaques", _plaques_basalte, "Basalte", bevel=0.0005, lisse=False)

    # 4) Pommeau ENCLUME en bronze forgé (Z=-0.094..-0.117, bigorne avant + talon arrière !)
    def _pommeau_enclume(bm):
        # Pied évasé d'enclume relié à la crosse (Z=-0.093..-0.103)
        s_pied = [
            _sec_crosse_trapeze(0.0320, 0.0820, -0.0930, 0.0185, 0.0205, 0.0040),
            _sec_crosse_trapeze(0.0365, 0.0775, -0.1005, 0.0145, 0.0162, 0.0034),
            _sec_crosse_trapeze(0.0340, 0.0815, -0.1045, 0.0178, 0.0195, 0.0036),
        ]
        c.bm_loft(bm, s_pied)
        # Table massive d'enclume (Z=-0.104..-0.116)
        c.bm_prisme(bm, [
            (0.0310, -0.1040), (0.0835, -0.1040),
            (0.0885, -0.1145), (0.0850, -0.1170),
            (0.0325, -0.1170), (0.0275, -0.1135),
        ], -0.0205, 0.0205)
        # Bigorne (corne conique facettée d'enclume pointant vers l'avant-bas en Y=0.0165)
        s_corne = [
            [( 0.0165, 0.0320, -0.1050), ( 0.0180, 0.0320, -0.1110), ( 0.0135, 0.0320, -0.1160),
             (-0.0135, 0.0320, -0.1160), (-0.0180, 0.0320, -0.1110), (-0.0165, 0.0320, -0.1050)],
            [( 0.0105, 0.0235, -0.1068), ( 0.0120, 0.0235, -0.1115), ( 0.0085, 0.0235, -0.1152),
             (-0.0085, 0.0235, -0.1152), (-0.0120, 0.0235, -0.1115), (-0.0105, 0.0235, -0.1068)],
            [( 0.0042, 0.0155, -0.1092), ( 0.0050, 0.0155, -0.1120), ( 0.0035, 0.0155, -0.1140),
             (-0.0035, 0.0155, -0.1140), (-0.0050, 0.0155, -0.1120), (-0.0042, 0.0155, -0.1092)],
        ]
        c.bm_loft(bm, s_corne)
        # Talon carré d'enclume saillant vers l'arrière (Y=0.083..0.094)
        c.bm_prisme(bm, [
            (0.0825, -0.1045), (0.0935, -0.1070),
            (0.0935, -0.1148), (0.0845, -0.1162),
        ], -0.0155, 0.0155)
        # Rivets de bronze sur le collet & les plaques supérieures
        for s in (-1.0, 1.0):
            c.bm_vis(bm, (s * 0.0188, 0.0315, 0.0070), axe="X", rayon=0.0022, prof=0.0018, seg=6)
            c.bm_vis(bm, (s * 0.0205, 0.0580, -0.1105), axe="X", rayon=0.0024, prof=0.0018, seg=6)

    b.ajouter_partie("Corps_Crosse", "Crosse_Enclume", _pommeau_enclume, "Bronze", bevel=0.0005, lisse=False)


def construire():
    b = c.ConstructeurEpic("Obsidian")
    _creer_materiaux(b)

    _construire_carcasse(b)
    _construire_canon(b)
    _construire_events_et_foyer(b)
    _construire_barillet(b)
    _construire_chien_et_detente(b)
    _construire_crosse(b)

    # 8 marqueurs obligatoires exacts (AxeEvent_1..3 déjà posés dans _construire_events_et_foyer)
    b.poser_marqueurs_base(
        bout=(0.0, -0.2350, 0.0600),
        centre=(0.0, -0.0185, 0.0465),
        visee=(0.0, 0.0285, 0.0942),
        axe_chien=(0.0, 0.0210, 0.0410),
        axe_det=(0.0, -0.0075, 0.0115),
        axe_grue=(0.0065, -0.0185, 0.0205),
    )

    fiche_kwargs = dict(
        corps=(72, 68, 78),
        mat_corps="Slate",
        crosse=(54, 50, 56),
        mat_crosse="Fabric",
        detail=(186, 110, 68),
        accent=(255, 96, 26),
        lueur_rgb=(255, 96, 26),
        extra={
            "titre": "Forge Basaltique",
            "piecesArticulees": ["Corps_Event_1", "Corps_Event_2", "Corps_Event_3"],
        },
    )
    return b.executer_pipeline(fiche_kwargs)


if __name__ == "__main__":
    construire()
