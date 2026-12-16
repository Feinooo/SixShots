# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : TITAN — « Bélier Hydraulique » (Engin de Chantier / Siège Industriel).

Silhouette 100 % sur mesure (le revolver le plus massif et trapu de la collection) :
  - Carénage canon poutre en I carrée ultra-robuste + frein de bouche massif RÉELLEMENT PERFORÉ
    de 2 paires d'évents latéraux traversants + blindage jaune-ambre chantier boulonné.
  - Double vérin hydraulique chromé apparent monté sous les flancs du canon (Corps_Verin_G &
    Corps_Verin_D, coulissant en Y autour du repère AxeVerin = (0, -0.120, 0.044)).
  - Capot blindé supérieur jaune-acier coulissant en Y sur le haut du canon (Corps_Capot_Titan,
    strictement sous Z=0.091, repère AxeCapotTitan = (0, -0.115, 0.084)), dissimulant les fins
    voyants de pression ambre (Corps_Manifold_Lueur).
  - Arceau cage de protection tubulaire ajouré au-dessus des flancs de la carcasse (arches
    latérales dégageant 100 % du tunnel central de visée ADS et restant strictement < Z=0.0928 !).
  - Barillet tambour industriel à 6 bossages boulonnés (style='bolted') + petits témoins ambre
    (Barillet_Lueur).
  - Gros chien carré cranté (Chien, modelé abattu, dégagé pour pivoter de 24°).
  - Pontet surdimensionné anguleux, détente droite striée.
  - Grosse crosse industrielle droite à flasques jaunes boulonnées, caoutchouc vulcanisé rainuré
    et large talon bélier en acier plat.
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


def _sec_crosse_rect(y_av, y_ar, z, rx, chanf=0.0030):
    """Section rectangulaire chanfreinée épaisse pour crosse industrielle droite."""
    return [
        ( rx - chanf, y_av,         z),
        ( rx,         y_av + chanf, z),
        ( rx,         y_ar - chanf, z),
        ( rx - chanf, y_ar,         z),
        (-rx + chanf, y_ar,         z),
        (-rx,         y_ar - chanf, z),
        (-rx,         y_av + chanf, z),
        (-rx + chanf, y_av,         z),
    ]


def _creer_materiaux(b):
    """Palette Bélier Hydraulique : fonte industrielle, jaune chantier, chrome satiné, caoutchouc, ambre."""
    b.mat("Fonte", c.mat_metal_brosse(
        "Tit_Fonte", col_base=(96, 100, 108), col_arete=(148, 154, 164),
        metal=0.86, rugo=0.44, echelle_grain=135.0, force_bump=0.10
    ))
    b.mat("FonteSombre", c.mat_metal_brosse(
        "Tit_FonteSombre", col_base=(72, 75, 82), col_arete=(114, 118, 128),
        metal=0.84, rugo=0.48, echelle_grain=150.0, force_bump=0.11
    ))
    b.mat("Jaune", c.mat_ceramique(
        "Tit_Jaune", col_base=(234, 170, 44), col_veine=(192, 132, 26),
        rugo=0.39, echelle=44.0, force_bump=0.06
    ))
    b.mat("Chrome", c.mat_metal_brosse(
        "Tit_Chrome", col_base=(198, 204, 212), col_arete=(228, 232, 238),
        metal=0.92, rugo=0.33, echelle_grain=220.0, force_bump=0.03
    ))
    b.mat("Caoutchouc", c.mat_grip(
        "Tit_Caoutchouc", col_base=(58, 60, 66), col_creux=(40, 42, 46),
        rugo=0.74, echelle=135.0, force_bump=0.22
    ))
    b.mat("Laiton", c.mat_metal_brosse(
        "Tit_Laiton", col_base=(210, 164, 78), col_arete=(238, 200, 118),
        metal=0.86, rugo=0.36, echelle_grain=160.0, force_bump=0.05
    ))
    b.mat("Ambre", c.mat_lueur("Tit_Ambre", (255, 174, 34), force=3.9))


def _construire_carcasse(b):
    """Carcasse fonte massive + arceau cage latéral ajouré + pontet surdimensionné anguleux + mire U."""

    # 1) Pont supérieur bas (Z=0.0728..0.0822) arrêté en Y=+0.0160 pour dégager totalement le chien !
    def _pont_sup(bm):
        # Poutre supérieure massive au-dessus du barillet boulonné (max 0.0703)
        c.bm_prisme(bm, [
            (-0.0450, 0.0728), (-0.0450, 0.0822),
            ( 0.0160, 0.0822), ( 0.0160, 0.0740),
            ( 0.0085, 0.0728),
        ], -0.0155, 0.0155)
        # Rebords latéraux usinés de la poutre (encadrent le barillet, ouverts au centre derrière Y=+0.0160)
        for s in (-1.0, 1.0):
            x0, x1 = (0.0148, 0.0195) if s > 0 else (-0.0195, -0.0148)
            c.bm_prisme(bm, [
                (-0.0450, 0.0732), (-0.0450, 0.0805),
                ( 0.0235, 0.0805), ( 0.0235, 0.0738),
            ], x0, x1)

    b.ajouter_partie("Corps_Carcasse", "Carc_PontSup", _pont_sup, "Fonte", bevel=0.0006, lisse=False)

    # 2) Bouclier arrière massif, joues carrées, canal chien 100 % libre & pont inférieur
    def _corps_principal(bm):
        # Joues gauche & droite épaisses : canal central |X| <= 0.0058, abaissées sous Z=0.066 derrière Y=+0.020
        for s in (-1.0, 1.0):
            x0, x1 = (0.0060, 0.0196) if s > 0 else (-0.0196, -0.0060)
            c.bm_prisme(bm, [
                (0.0080, 0.0205), (0.0080, 0.0740),
                (0.0160, 0.0740), (0.0182, 0.0640),
                (0.0425, 0.0565), (0.0490, 0.0390),
                (0.0490, 0.0210), (0.0385, 0.0080),
                (0.0105, 0.0080),
            ], x0, x1)
        # Cloison frontale du bouclier de recul (Y=0.0080..0.0132)
        c.bm_prisme(bm, [
            (0.0080, 0.0205), (0.0080, 0.0738),
            (0.0132, 0.0738), (0.0132, 0.0205),
        ], -0.0064, 0.0064)
        # Bloc central bas sous l'axe chien (Z <= 0.0320 — 2.5+ mm sous le bas du chien armé à -24° !)
        c.bm_prisme(bm, [
            (0.0080, 0.0080), (0.0080, 0.0320),
            (0.0370, 0.0320), (0.0490, 0.0215),
            (0.0385, 0.0080),
        ], -0.0064, 0.0064)
        # Butée arrière carrée (queue de castor industrielle sous la course du chien, Z <= 0.0355)
        c.bm_prisme(bm, [
            (0.0380, 0.0230), (0.0480, 0.0355),
            (0.0585, 0.0355), (0.0585, 0.0230),
            (0.0470, 0.0165),
        ], -0.0155, 0.0155)
        # Pont inférieur sous le barillet (Z=0.0115..0.0205, passage libre à gauche +X pour la Grue !)
        c.bm_prisme(bm, [
            (-0.0450, 0.0115), (-0.0450, 0.0205),
            ( 0.0120, 0.0205), ( 0.0120, 0.0080),
            (-0.0280, 0.0080),
        ], -0.0175, 0.0016)
        # Raccord arrière gauche derrière la charnière de Grue (Y >= -0.032)
        c.bm_prisme(bm, [
            (-0.0320, 0.0105), (-0.0320, 0.0200),
            ( 0.0120, 0.0200), ( 0.0120, 0.0085),
        ], 0.0012, 0.0165)
        # Massif de culasse avant devant le barillet (Y=-0.060..-0.044)
        c.bm_prisme(bm, [
            (-0.0600, 0.0225), (-0.0600, 0.0805),
            (-0.0440, 0.0805), (-0.0440, 0.0225),
        ], -0.0195, 0.0195)
        # Traverse inférieure avant sous l'articulation de grue (Y=-0.060..-0.053)
        c.bm_prisme(bm, [
            (-0.0600, 0.0125), (-0.0600, 0.0245),
            (-0.0530, 0.0245), (-0.0530, 0.0125),
        ], -0.0165, 0.0145)

    b.ajouter_partie("Corps_Carcasse", "Carc_Corps", _corps_principal, "Fonte", bevel=0.0006, lisse=False)

    # 3) Arceau CAGE DE PROTECTION ajouré au-dessus de la carcasse (arches latérales |X|>=0.0162, Z<=0.0920 !)
    def _arceau_cage(bm):
        for s in (-1.0, 1.0):
            # Tube octogonal robuste formant un vrai arceau de chantier avec vide d'air au-dessus du pont sup
            pts_arceau = [
                (s * 0.0182, -0.0585, 0.0740),
                (s * 0.0192, -0.0500, 0.0865),
                (s * 0.0194, -0.0410, 0.0890),
                (s * 0.0194,  0.0060, 0.0890),
                (s * 0.0190,  0.0155, 0.0865),
                (s * 0.0182,  0.0235, 0.0765),
            ]
            c.bm_tube_courbe(bm, pts_arceau, 0.0029, seg=8, fermer=True)
            # Renfort oblique intermédiaire (gousset de cage reliant l'arceau à la culasse avant)
            pts_gousset = [
                (s * 0.0186, -0.0485, 0.0775),
                (s * 0.0193, -0.0365, 0.0885),
            ]
            c.bm_tube_courbe(bm, pts_gousset, 0.0021, seg=6, fermer=True)
            # Embase d'ancrage boulonnée avant & arrière de l'arceau
            x0, x1 = (0.0150, 0.0218) if s > 0 else (-0.0218, -0.0150)
            c.bm_boite(bm, (x0, -0.0615, 0.0715), (x1, -0.0525, 0.0785))
            c.bm_boite(bm, (x0,  0.0185, 0.0725), (x1,  0.0275, 0.0790))

    b.ajouter_partie("Corps_Carcasse", "Carc_Arceau", _arceau_cage, "FonteSombre", bevel=0.0, lisse=True)

    # 4) Cran de mire arrière carré industriel (Y=0.0110..0.0215, U-notch ouvert sur X=0, au-dessus du chien !)
    def _cran_mire(bm):
        for s in (-1.0, 1.0):
            x0, x1 = (0.0044, 0.0116) if s > 0 else (-0.0116, -0.0044)
            c.bm_prisme(bm, [
                (0.0110, 0.0840), (0.0110, 0.0964),
                (0.0200, 0.0964), (0.0218, 0.0935),
                (0.0218, 0.0845),
            ], x0, x1)
        # Seuil du cran U (Z=0.0850..0.0890 — 5.2 mm sous Z=0.0942 et 2.2 mm au-dessus du chien !)
        c.bm_prisme(bm, [
            (0.0110, 0.0820), (0.0110, 0.0890),
            (0.0185, 0.0890), (0.0185, 0.0850),
            (0.0158, 0.0820),
        ], -0.0048, 0.0048)

    b.ajouter_partie("Corps_Carcasse", "Carc_MireAr", _cran_mire, "Fonte", bevel=0.0003, lisse=False)

    # 5) Pontet surdimensionné anguleux (gants lourds / bélier de chantier)
    def _pontet_titan(bm):
        # Montant avant épais incliné
        c.bm_prisme(bm, [
            (-0.0445,  0.0135), (-0.0360,  0.0135),
            (-0.0335, -0.0185), (-0.0435, -0.0225),
        ], -0.0086, 0.0086)
        # Grosse barre inférieure plate crash-bar avec rebord
        c.bm_prisme(bm, [
            (-0.0435, -0.0225), (-0.0335, -0.0185),
            ( 0.0085, -0.0185), ( 0.0135, -0.0245),
            (-0.0390, -0.0258),
        ], -0.0092, 0.0092)
        # Montant arrière costaud vers le devant de la crosse
        c.bm_prisme(bm, [
            (0.0075, -0.0188), (0.0135, -0.0245),
            (0.0185, -0.0055), (0.0110,  0.0010),
        ], -0.0086, 0.0086)

    b.ajouter_partie("Corps_Carcasse", "Carc_Pontet", _pontet_titan, "FonteSombre", bevel=0.0006, lisse=False)

    # 6) Blindages jaune-ambre chantier boulonnés sur la carcasse, les arceaux et le pontet
    def _blindage_jaune_carc(bm):
        for s in (-1.0, 1.0):
            # Plaque latérale blindée jaune sur la joue de carcasse
            x0, x1 = (0.0194, 0.0228) if s > 0 else (-0.0228, -0.0194)
            c.bm_prisme(bm, [
                (0.0115, 0.0235), (0.0115, 0.0670),
                (0.0295, 0.0670), (0.0405, 0.0550),
                (0.0430, 0.0245), (0.0315, 0.0145),
            ], x0, x1)
            # Protège-coude jaune sur la partie haute de chaque arceau latéral (Z <= 0.0920 !)
            xa0, xa1 = (0.0172, 0.0226) if s > 0 else (-0.0226, -0.0172)
            c.bm_boite(bm, (xa0, -0.0380, 0.0858), (xa1, -0.0140, 0.0919))
            # Repère haute visibilité jaune sur la face arrière des oreilles de mire
            xm0, xm1 = (0.0058, 0.0100) if s > 0 else (-0.0100, -0.0058)
            c.bm_boite(bm, (xm0, 0.0202, 0.0928), (xm1, 0.0222, 0.0954))
        # Pare-choc jaune à l'avant du pontet surdimensionné
        c.bm_prisme(bm, [
            (-0.0472, -0.0040), (-0.0422, -0.0040),
            (-0.0415, -0.0220), (-0.0468, -0.0210),
        ], -0.0096, 0.0096)

    b.ajouter_partie("Corps_Carcasse", "Carc_Jaune", _blindage_jaune_carc, "Jaune", bevel=0.0004, lisse=False)

    # 7) Boulonnerie chromée apparente & gros loquet mécanique de barillet (+X)
    def _boulons_carc(bm):
        for s in (-1.0, 1.0):
            px = s * 0.0228
            for (ry, rz) in (
                (0.0165, 0.0615), (0.0290, 0.0615),
                (0.0165, 0.0275), (0.0365, 0.0275),
                (-0.0565, 0.0750), (0.0225, 0.0758),
            ):
                c.bm_vis(bm, (px, ry, rz), axe="X", rayon=0.0021, prof=0.0018, seg=6)
            # Gros axe chromé du chien
            c.bm_vis(bm, (s * 0.0228, 0.0210, 0.0410), axe="X", rayon=0.0033, prof=0.0020, seg=8)
            # Boulon de pontet
            c.bm_vis(bm, (s * 0.0094, -0.0390, -0.0205), axe="X", rayon=0.0021, prof=0.0016, seg=6)
        # Loquet industriel sur le flanc GAUCHE (+X)
        c.bm_boite(bm, (0.0220, 0.0105, 0.0465), (0.0268, 0.0255, 0.0545))

    b.ajouter_partie("Corps_Carcasse", "Carc_Chrome", _boulons_carc, "Chrome", bevel=0.0, lisse=False)


def _construire_canon(b):
    """Poutre carrée ultra-robuste + frein de bouche perforé à évents latéraux + manifold + guidon."""

    # 1) Poutre carrée en I du canon + berceau bas + frein de bouche PERFORÉ traversant !
    def _poutre_et_frein(bm):
        # Âme centrale carrée du canon (Y=-0.044..-0.200, Z=0.048..0.076, |X|=0.0132)
        c.bm_boite(bm, (-0.0132, -0.2000, 0.0475), (0.0132, -0.0440, 0.0760))
        # Ailes de poutre en I supérieure & inférieure (élargissent la silhouette carrée !)
        c.bm_boite(bm, (-0.0162, -0.2000, 0.0685), (0.0162, -0.0440, 0.0762))
        c.bm_boite(bm, (-0.0156, -0.1990, 0.0480), (0.0156, -0.0440, 0.0545))
        # 3 raidisseurs verticaux dans l'âme de la poutre en I
        for yr in (-0.088, -0.128, -0.168):
            c.bm_boite(bm, (-0.0160, yr - 0.0045, 0.0535), (0.0160, yr + 0.0045, 0.0695))

        # Berceau hydraulique central sous la poutre (Y=-0.050..-0.198, Z=0.029..0.049, |X|=0.0128)
        # -> Encadre la tige d'éjection et laisse le couloir latéral libre aux vérins G/D en |X|=0.0195 !
        c.bm_prisme(bm, [
            (-0.1980, 0.0320), (-0.1980, 0.0490),
            (-0.0500, 0.0490), (-0.0500, 0.0280),
            (-0.1680, 0.0280),
        ], -0.0128, 0.0128)
        # Étriers-guides fixes des vérins à l'arrière (-0.055) et au milieu (-0.118) — sans Z-fighting !
        c.bm_boite(bm, (-0.0258, -0.0595, 0.0365), (0.0258, -0.0505, 0.0515))
        c.bm_boite(bm, (-0.0262, -0.1225, 0.0365), (0.0262, -0.1135, 0.0515))

        # Rails-guides supérieurs du capot coulissant (Y=-0.062..-0.190, Z=0.075..0.081)
        c.bm_boite(bm, (-0.0138, -0.1900, 0.0755), (0.0138, -0.0620, 0.0808))

        # --- FREIN DE BOUCHE MASSIF PERFORÉ À ÉVENTS LATÉRAUX TRAVERSANTS (Y=-0.198..-0.236) ---
        # Construit en 5 blocs structuraux laissant 2 PAIRES D'ÉVENTS LATÉRAUX VRAIMENT PERCÉS !
        # A) Plafond massif du frein de bouche (Z=0.0735..0.0852, |X|=0.0192)
        c.bm_prisme(bm, [
            (-0.2355, 0.0735), (-0.2325, 0.0852),
            (-0.1980, 0.0852), (-0.1980, 0.0735),
        ], -0.0192, 0.0192)
        # B) Plancher / sabot bélier du frein de bouche (Z=0.0345..0.0480, |X|=0.0192)
        c.bm_prisme(bm, [
            (-0.2355, 0.0390), (-0.2355, 0.0480),
            (-0.1980, 0.0480), (-0.1980, 0.0345),
            (-0.2300, 0.0345),
        ], -0.0192, 0.0192)
        # C) Cloison arrière du frein de bouche (Y=-0.198..-0.2045)
        c.bm_boite(bm, (-0.0192, -0.2045, 0.0470), (0.0192, -0.1980, 0.0745))
        # D) Cloison déflectrice médiane entre évent 1 et évent 2 (Y=-0.2145..-0.2200)
        c.bm_boite(bm, (-0.0192, -0.2200, 0.0470), (0.0192, -0.2145, 0.0745))
        # E) Face frontale d'impact perforée par la bouche (Y=-0.2300..-0.2360) -> 4 murs autour du trou !
        c.bm_boite(bm, (-0.0192, -0.2360, 0.0685), (0.0192, -0.2300, 0.0750))
        c.bm_boite(bm, (-0.0192, -0.2360, 0.0465), (0.0192, -0.2300, 0.0515))
        c.bm_boite(bm, (-0.0192, -0.2360, 0.0510), (-0.0085, -0.2300, 0.0690))
        c.bm_boite(bm, ( 0.0085, -0.2360, 0.0510), ( 0.0192, -0.2300, 0.0690))
        # Anneau de bouche creusé centré en Z=0.0600 (r_int=0.0058)
        c.bm_anneau(bm, (0.0, -0.2328, 0.0600), 0.0102, 0.0058, 0.0072, axe="Y", seg=14)
        # Fond de chambre interne du canon (en Y=-0.198..-0.204)
        c.bm_cyl(bm, 0.0062, -0.2040, -0.1950, (0.0, 0.0600), seg=12, axe="Y")

        # Embase basse du guidon (hors zone Y > -0.22)
        c.bm_boite(bm, (-0.0052, -0.2340, 0.0842), (0.0052, -0.2215, 0.0875))
        # Guidon fin centré en X=0 (sommet exact Z=0.0946 !)
        c.bm_prisme(bm, [
            (-0.2335, 0.0865), (-0.2315, 0.0946),
            (-0.2260, 0.0946), (-0.2225, 0.0865),
        ], -0.0014, 0.0014)

    b.ajouter_partie("Corps_Canon", "Can_Poutre", _poutre_et_frein, "Fonte", bevel=0.0005, lisse=False)

    # 2) Blindage jaune-ambre chantier sur le frein de bouche, les flancs du canon et la mire avant
    def _blindage_jaune_canon(bm):
        for s in (-1.0, 1.0):
            # Joue blindée jaune sous l'aile supérieure de la poutre (Y=-0.056..-0.194)
            x0, x1 = (0.0138, 0.0176) if s > 0 else (-0.0176, -0.0138)
            c.bm_boite(bm, (x0, -0.1940, 0.0555), (x1, -0.1720, 0.0675))
            c.bm_boite(bm, (x0, -0.0820, 0.0555), (x1, -0.0560, 0.0675))
            # Bandeaux jaunes haute-visibilité sur le haut et le bas du frein de bouche (sans boucher les évents !)
            xf0, xf1 = (0.0182, 0.0214) if s > 0 else (-0.0214, -0.0182)
            c.bm_boite(bm, (xf0, -0.2335, 0.0748), (xf1, -0.2005, 0.0835))
            c.bm_boite(bm, (xf0, -0.2315, 0.0365), (xf1, -0.2005, 0.0462))
        # Face arrière haute-visibilité jaune sur le guidon (face au tireur en ADS !)
        c.bm_boite(bm, (-0.0012, -0.2268, 0.0908), (0.0012, -0.2254, 0.0944))
        # Sabot inférieur jaune sous la poutre
        c.bm_boite(bm, (-0.0136, -0.1750, 0.0268), (0.0136, -0.1350, 0.0315))

    b.ajouter_partie("Corps_Canon", "Can_Jaune", _blindage_jaune_canon, "Jaune", bevel=0.0004, lisse=False)

    # 3) Collecteur hydraulique (manifold) en laiton sous le capot + boulons chromés sur le frein de bouche
    def _manifold_et_boulons(bm):
        # Twin tuyaux de pression laiton sur le dessus du canon (révélés quand Corps_Capot_Titan coulisse !)
        for s in (-1.0, 1.0):
            c.bm_cyl(bm, 0.0022, -0.1760, -0.0720, (s * 0.0052, 0.0812), seg=8, axe="Y")
            for ym in (-0.082, -0.115, -0.148, -0.172):
                c.bm_cyl(bm, 0.0031, ym - 0.0028, ym + 0.0028, (s * 0.0052, 0.0812), seg=6, axe="Y")

    b.ajouter_partie("Corps_Canon", "Can_Manifold", _manifold_et_boulons, "Laiton", bevel=0.0, lisse=False)

    def _boulons_canon(bm):
        for s in (-1.0, 1.0):
            for (ry, rz) in (
                (-0.2015, 0.0790), (-0.2172, 0.0790), (-0.2310, 0.0790),
                (-0.2015, 0.0415), (-0.2172, 0.0415), (-0.2295, 0.0415),
                (-0.0680, 0.0615), (-0.1830, 0.0615),
            ):
                c.bm_vis(bm, (s * 0.0214 if ry < -0.195 else s * 0.0176, ry, rz),
                         axe="X", rayon=0.0019, prof=0.0016, seg=6)

    b.ajouter_partie("Corps_Canon", "Can_Boulons", _boulons_canon, "Chrome", bevel=0.0, lisse=False)


def _construire_verins_hydrauliques(b):
    """Double vérin hydraulique chromé apparent : Corps_Verin_G (+X) & Corps_Verin_D (-X), repère AxeVerin."""
    b.marqueur("AxeVerin", (0.0, -0.120, 0.044))

    for nom, signe in (("Corps_Verin_G", 1.0), ("Corps_Verin_D", -1.0)):
        xc = signe * 0.0196
        zc = 0.0440

        # Cylindre hydraulique principal (jaune chantier peint + corps fonte arrière)
        def _cyl_jaune(bm, xc=xc, zc=zc):
            c.bm_cyl(bm, 0.0058, -0.1260, -0.0650, (xc, zc), seg=10, axe="Y")

        def _corps_fonte(bm, xc=xc, zc=zc):
            # Culasse arrière de vérin (Y=-0.066..-0.056)
            c.bm_cyl(bm, 0.0065, -0.0665, -0.0565, (xc, zc), seg=10, axe="Y")
            # Chape avant (clevis) de fixation du vérin au bélier (Y=-0.184..-0.195)
            c.bm_boite(bm, (xc - 0.0056, -0.1950, zc - 0.0054), (xc + 0.0056, -0.1835, zc + 0.0054))

        def _tige_chrome(bm, xc=xc, zc=zc, s=signe):
            # Bague presse-étoupe chromée usinée (Y=-0.133..-0.124)
            c.bm_cyl(bm, 0.0066, -0.1335, -0.1245, (xc, zc), seg=10, axe="Y")
            # Tige de vérin chromée satinée brillante (Y=-0.185..-0.132) — signature visuelle Titan !
            c.bm_cyl(bm, 0.0038, -0.1855, -0.1320, (xc, zc), seg=12, axe="Y")
            # Axe transversal de chape chromé
            c.bm_vis(bm, (xc + s * 0.0058, -0.1895, zc), axe="X", rayon=0.0024, prof=0.0020, seg=6)
            c.bm_vis(bm, (xc + s * 0.0065, -0.0615, zc), axe="X", rayon=0.0022, prof=0.0018, seg=6)

        def _raccord_laiton(bm, xc=xc, zc=zc, s=signe):
            # Raccord hydraulique banjo en laiton sur le corps du vérin
            c.bm_cyl(bm, 0.0024, zc + 0.0040, zc + 0.0082, (xc, -0.0740), seg=6, axe="Z")
            c.bm_cyl(bm, 0.0020, -0.1180, -0.0740, (xc + s * 0.0052, zc - 0.0035), seg=6, axe="Y")

        b.ajouter_partie(nom, f"{nom}_Cyl", _cyl_jaune, "Jaune", bevel=0.0, lisse=True)
        b.ajouter_partie(nom, f"{nom}_Fonte", _corps_fonte, "FonteSombre", bevel=0.0003, lisse=False)
        b.ajouter_partie(nom, f"{nom}_Chrome", _tige_chrome, "Chrome", bevel=0.0, lisse=True)
        b.ajouter_partie(nom, f"{nom}_Laiton", _raccord_laiton, "Laiton", bevel=0.0, lisse=False)


def _construire_capot_et_manifold_lueur(b):
    """Capot blindé supérieur jaune-acier coulissant en Y (sous Z=0.091!) + voyants de pression ambre."""
    b.marqueur("AxeCapotTitan", (0.0, -0.115, 0.084))

    # Corps_Capot_Titan : capot blindé en U renversé, Z_max = 0.0890 (strictement < 0.091 et < 0.0928 !)
    # Couloir central abaissé à Z=0.0852 pour une visée ADS cristalline !
    def _capot_jaune(bm):
        # Deux flancs blindés jaunes biseautés formant un capot industriel massif
        for s in (-1.0, 1.0):
            x0, x1 = (0.0062, 0.0176) if s > 0 else (-0.0176, -0.0062)
            c.bm_prisme(bm, [
                (-0.1840, 0.0755), (-0.1780, 0.0888),
                (-0.0720, 0.0888), (-0.0660, 0.0755),
            ], x0, x1)
            # Flasque latéral descendant jusqu'à Z=0.0748 (laisse affleurer le fin témoin ambre dessous !)
            xf0, xf1 = (0.0148, 0.0184) if s > 0 else (-0.0184, -0.0148)
            c.bm_prisme(bm, [
                (-0.1810, 0.0748), (-0.1770, 0.0845),
                (-0.0730, 0.0845), (-0.0690, 0.0748),
            ], xf0, xf1)
        # Tablier central abaissé reliant les 2 flancs du capot (Z=0.0830..0.0858)
        c.bm_boite(bm, (-0.0066, -0.1790, 0.0828), (0.0066, -0.0710, 0.0858))

    def _capot_fonte(bm):
        # 3 arceaux-nervures de renfort en fonte sombre bridant le capot + mâchoire avant/arrière
        for yn in (-0.082, -0.125, -0.168):
            for s in (-1.0, 1.0):
                x0, x1 = (0.0065, 0.0188) if s > 0 else (-0.0188, -0.0065)
                c.bm_boite(bm, (x0, yn - 0.0042, 0.0725), (x1, yn + 0.0042, 0.0896))
            c.bm_boite(bm, (-0.0070, yn - 0.0042, 0.0830), (0.0070, yn + 0.0042, 0.0865))
        # Poignées crantées latérales de préhension du capot (pour inspection / recul)
        for s in (-1.0, 1.0):
            x0, x1 = (0.0178, 0.0205) if s > 0 else (-0.0205, -0.0178)
            c.bm_boite(bm, (x0, -0.1450, 0.0755), (x1, -0.1050, 0.0825))

    def _capot_chrome(bm):
        for s in (-1.0, 1.0):
            for yn in (-0.082, -0.125, -0.168):
                c.bm_vis(bm, (s * 0.0190, yn, 0.0790), axe="X", rayon=0.0018, prof=0.0016, seg=6)

    b.ajouter_partie("Corps_Capot_Titan", "Capot_Jaune", _capot_jaune, "Jaune", bevel=0.0005, lisse=False)
    b.ajouter_partie("Corps_Capot_Titan", "Capot_Fonte", _capot_fonte, "FonteSombre", bevel=0.0, lisse=False)
    b.ajouter_partie("Corps_Capot_Titan", "Capot_Boulons", _capot_chrome, "Chrome", bevel=0.0, lisse=False)

    # Corps_Manifold_Lueur : fins voyants de pression ambre sous le capot blindé (discrets & industriels !)
    def _manifold_lueur(bm):
        for s in (-1.0, 1.0):
            # 4 petits segments voyants LED de pression alignés sous le capot (Z=0.0802..0.0824)
            x0, x1 = (0.0082, 0.0114) if s > 0 else (-0.0114, -0.0082)
            for y_seg in (-0.092, -0.112, -0.132, -0.152):
                c.bm_boite(bm, (x0, y_seg - 0.0062, 0.0802), (x1, y_seg + 0.0062, 0.0824))
            # Fine fente témoin latérale affleurant juste sous la glissière du capot (Z=0.0725..0.0745)
            xl0, xl1 = (0.0132, 0.0150) if s > 0 else (-0.0150, -0.0132)
            c.bm_boite(bm, (xl0, -0.1580, 0.0726), (xl1, -0.0920, 0.0746))

    b.ajouter_partie("Corps_Manifold_Lueur", "Manifold_Lueur", _manifold_lueur, "Ambre", bevel=0.0, lisse=False)


def _construire_barillet(b):
    """Barillet tambour industriel à 6 bossages boulonnés (style='bolted') + témoins ambre discrets."""
    centre = (0.0, -0.0185, 0.0465)
    cx, cy, cz = centre
    r_cyl = 0.0212
    longueur = 0.0460

    b.construire_barillet_complet(
        centre=centre,
        r_cyl=r_cyl,
        longueur=longueur,
        mat_corps="Fonte",
        mat_detail="Chrome",
        mat_douille="Laiton",
        mat_ogive="FonteSombre",
        mat_lueur=None,   # Témoins ambre industriels sur mesure !
        style="bolted",
        segments_ext=18,
        y_tige_av=-0.108,
    )

    # 6 plaques-repères jaune chantier + têtes de boulons sur les bossages du tambour
    def _barillet_jaune(bm):
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k + 30.0)
            px = cx + (r_cyl * 1.02) * math.cos(ang)
            pz = cz + (r_cyl * 1.02) * math.sin(ang)
            M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0010, -0.0125, -0.0022), (0.0012, 0.0125, 0.0022), xform=M)

    b.ajouter_partie("Barillet", "Barillet_BandesJaunes", _barillet_jaune, "Jaune", bevel=0.0, lisse=False)

    # Barillet_Lueur : petits témoins de pression ambre discrets sur les 6 bossages boulonnés
    def _barillet_lueur(bm):
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k)
            px = cx + (r_cyl * 1.03 + 0.0019) * math.cos(ang)
            pz = cz + (r_cyl * 1.03 + 0.0019) * math.sin(ang)
            M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0005, -0.0055, -0.0010), (0.0006, 0.0055, 0.0010), xform=M)

    b.ajouter_partie("Barillet_Lueur", "Barillet_Temoins", _barillet_lueur, "Ambre", bevel=0.0, lisse=False)


def _construire_chien_et_detente(b):
    """Gros chien carré cranté (modelé abattu) + détente industrielle droite striée."""

    # Chien : pivot (0.0, 0.0210, 0.0410), bras dans canal |X|<=0.0046,
    # grosse tête carrée crantée dégagée derrière Y=+0.0195 (0 collision avec pont sup & mire !)
    def _chien_corps(bm):
        # Bras de pivot interne dans la fente de carcasse (Y >= 0.0165 sous Z=0.068)
        c.bm_prisme(bm, [
            (0.0165, 0.0365), (0.0175, 0.0680),
            (0.0310, 0.0705), (0.0330, 0.0500),
            (0.0270, 0.0365),
        ], -0.0046, 0.0046)
        # Gros bloc carré de percuteur industriel dégagé derrière le pont sup (Y=0.0195..0.0385, Z<=0.0826)
        c.bm_prisme(bm, [
            (0.0195, 0.0675), (0.0195, 0.0822),
            (0.0375, 0.0822), (0.0385, 0.0700),
            (0.0315, 0.0665),
        ], -0.0072, 0.0072)
        # Crête carrée crantée pour le pouce (Y=0.0365..0.0495, Z=0.0735..0.0820)
        c.bm_prisme(bm, [
            (0.0365, 0.0735), (0.0365, 0.0818),
            (0.0495, 0.0802), (0.0495, 0.0748),
        ], -0.0068, 0.0068)
        # Nez percuteur bas frappant le bouclier de recul en Z=0.060 (sous le pont sup Z=0.0728)
        c.bm_boite(bm, (-0.0034, 0.0135, 0.0575), (0.0034, 0.0190, 0.0645))

    def _chien_crans(bm):
        # 4 crans usinés chromés sur la crête carrée du chien
        for k in range(4):
            yk = 0.0375 + k * 0.0030
            c.bm_boite(bm, (-0.0072, yk, 0.0804), (0.0072, yk + 0.0016, 0.0826))
        # Flancs renforcés sur les joues du chien
        for s in (-1.0, 1.0):
            x0, x1 = (0.0070, 0.0080) if s > 0 else (-0.0080, -0.0070)
            c.bm_boite(bm, (x0, 0.0220, 0.0720), (x1, 0.0355, 0.0785))

    b.ajouter_partie("Chien", "Chien_Bloc", _chien_corps, "Fonte", bevel=0.0004, lisse=False)
    b.ajouter_partie("Chien", "Chien_Crans", _chien_crans, "Chrome", bevel=0.0, lisse=False)

    # Détente industrielle droite à patin large (pivot (0.0, -0.0075, 0.0115))
    def _detente(bm):
        c.bm_prisme(bm, [
            (-0.0115,  0.0140), (-0.0040,  0.0140),
            (-0.0030, -0.0010), (-0.0065, -0.0135),
            (-0.0125, -0.0135), (-0.0115, -0.0015),
        ], -0.0040, 0.0040)

    def _detente_stries(bm):
        for k in range(3):
            zk = -0.0115 + k * 0.0034
            c.bm_boite(bm, (-0.0044, -0.0134, zk), (0.0044, -0.0112, zk + 0.0015))

    b.ajouter_partie("Detente", "Detente_Industrielle", _detente, "Chrome", bevel=0.0003, lisse=False)
    b.ajouter_partie("Detente", "Detente_Stries", _detente_stries, "FonteSombre", bevel=0.0, lisse=False)


def _construire_crosse(b):
    """Grosse crosse industrielle droite (enveloppant Prise=(0, 0.028, -0.014)) + flasques boulonnées + talon d'acier plat."""

    # 1) Armature centrale fonte (profil plus droit et plus épais que tous les autres skins !)
    def _chassis_crosse(bm):
        sections = [
            _sec_crosse_rect(0.0120, 0.0490,  0.0210, 0.0168, 0.0032),
            _sec_crosse_rect(0.0095, 0.0510,  0.0040, 0.0170, 0.0032),
            _sec_crosse_rect(0.0090, 0.0525, -0.0140, 0.0172, 0.0032),  # Prise exacte (0, 0.028, -0.014)
            _sec_crosse_rect(0.0130, 0.0585, -0.0420, 0.0175, 0.0034),
            _sec_crosse_rect(0.0185, 0.0655, -0.0720, 0.0178, 0.0034),
            _sec_crosse_rect(0.0230, 0.0715, -0.0980, 0.0182, 0.0036),
        ]
        c.bm_loft(bm, sections)

    b.ajouter_partie("Corps_Crosse", "Crosse_Chassis", _chassis_crosse, "FonteSombre", bevel=0.0006, lisse=False)

    # 2) Plaquettes en caoutchouc vulcanisé rainuré + nervures de doigts frontales
    def _grip_caoutchouc(bm):
        # Panneaux latéraux épais en caoutchouc sombre vulcanisé
        for s in (-1.0, 1.0):
            x0, x1 = (0.0162, 0.0200) if s > 0 else (-0.0200, -0.0162)
            c.bm_prisme(bm, [
                (0.0140, -0.0040), (0.0465, -0.0040),
                (0.0655, -0.0910), (0.0265, -0.0910),
            ], x0, x1)
            # 5 barrettes horizontales antidérapantes type pneu d'engin de chantier
            for k in range(5):
                t = k / 4.0
                zk = -0.0160 - t * 0.0620
                ya = 0.0155 + t * 0.0110
                yb = 0.0465 + t * 0.0160
                xb0, xb1 = (0.0195, 0.0216) if s > 0 else (-0.0216, -0.0195)
                c.bm_prisme(bm, [
                    (ya, zk + 0.0038), (yb, zk + 0.0038),
                    (yb + 0.0010, zk - 0.0038), (ya + 0.0010, zk - 0.0038),
                ], xb0, xb1)
        # Bande avant-main caoutchouc à empreintes de doigts (frontstrap)
        for k in range(3):
            t = k / 2.0
            zk = -0.0240 - t * 0.0460
            ya = 0.0085 + t * 0.0105
            c.bm_boite(bm, (-0.0135, ya - 0.0022, zk - 0.0055), (0.0135, ya + 0.0040, zk + 0.0055))
        # Dos de poignée caoutchouc amortisseur (backstrap)
        c.bm_prisme(bm, [
            (0.0480,  0.0040), (0.0535,  0.0020),
            (0.0720, -0.0880), (0.0660, -0.0880),
        ], -0.0132, 0.0132)

    b.ajouter_partie("Corps_Crosse", "Crosse_Caoutchouc", _grip_caoutchouc, "Caoutchouc", bevel=0.0005, lisse=False)

    # 3) Flasques blindées jaunes boulonnées encadrant le haut et le bas de la crosse
    def _flasques_jaunes(bm):
        for s in (-1.0, 1.0):
            x0, x1 = (0.0168, 0.0212) if s > 0 else (-0.0212, -0.0168)
            # Flasque supérieure jaune
            c.bm_prisme(bm, [
                (0.0135,  0.0135), (0.0475,  0.0135),
                (0.0510, -0.0075), (0.0135, -0.0075),
            ], x0, x1)
            # Flasque inférieure jaune juste au-dessus du talon d'acier
            c.bm_prisme(bm, [
                (0.0215, -0.0825), (0.0675, -0.0825),
                (0.0715, -0.0985), (0.0230, -0.0985),
            ], x0, x1)

    b.ajouter_partie("Corps_Crosse", "Crosse_Flasques", _flasques_jaunes, "Jaune", bevel=0.0004, lisse=False)

    # 4) Large TALON D'ACIER PLAT industriel (Z=-0.097..-0.114) + boulons chromés + étrier dragonne
    def _talon_acier(bm):
        # Grosse semelle / talon bélier en acier fonte massif parfaitement plat dessous
        c.bm_prisme(bm, [
            (0.0205, -0.0975), (0.0745, -0.0975),
            (0.0785, -0.1045), (0.0765, -0.1135),
            (0.0205, -0.1135), (0.0175, -0.1055),
        ], -0.0212, 0.0212)
        # Rebord périmétrique chanfreiné sur la semelle
        c.bm_boite(bm, (-0.0226, 0.0215, -0.1095), (0.0226, 0.0745, -0.1025))

    def _boulons_crosse(bm):
        for s in (-1.0, 1.0):
            for (ry, rz) in (
                (0.0205,  0.0040), (0.0410,  0.0040),
                (0.0300, -0.0905), (0.0600, -0.0905),
                (0.0475, -0.1060),
            ):
                c.bm_vis(bm, (s * (0.0226 if rz < -0.100 else 0.0214), ry, rz),
                         axe="X", rayon=0.0022, prof=0.0018, seg=6)
        # Étrier de dragonne / anneau d'arrimage chromé à l'arrière du talon plat
        c.bm_tube_courbe(bm, [
            (-0.0095, 0.0755, -0.1070),
            (-0.0095, 0.0840, -0.1070),
            ( 0.0095, 0.0840, -0.1070),
            ( 0.0095, 0.0755, -0.1070),
        ], 0.0021, seg=6, fermer=True)

    b.ajouter_partie("Corps_Crosse", "Crosse_Talon", _talon_acier, "Fonte", bevel=0.0005, lisse=False)
    b.ajouter_partie("Corps_Crosse", "Crosse_Chrome", _boulons_crosse, "Chrome", bevel=0.0, lisse=False)


def construire():
    b = c.ConstructeurEpic("Titan")
    _creer_materiaux(b)

    _construire_carcasse(b)
    _construire_canon(b)
    _construire_verins_hydrauliques(b)
    _construire_capot_et_manifold_lueur(b)
    _construire_barillet(b)
    _construire_chien_et_detente(b)
    _construire_crosse(b)

    # 8 marqueurs obligatoires exacts (AxeVerin & AxeCapotTitan déjà posés)
    b.poser_marqueurs_base(
        bout=(0.0, -0.2350, 0.0600),
        centre=(0.0, -0.0185, 0.0465),
        visee=(0.0, 0.0285, 0.0942),
        axe_chien=(0.0, 0.0210, 0.0410),
        axe_det=(0.0, -0.0075, 0.0115),
        axe_grue=(0.0065, -0.0185, 0.0205),
    )

    fiche_kwargs = dict(
        corps=(96, 100, 108),
        mat_corps="Metal",
        crosse=(58, 60, 66),
        mat_crosse="SmoothPlastic",
        detail=(234, 170, 44),
        accent=(255, 174, 34),
        lueur_rgb=(255, 174, 34),
        extra={
            "titre": "Bélier Hydraulique",
            "piecesArticulees": ["Corps_Verin_G", "Corps_Verin_D", "Corps_Capot_Titan"],
        },
    )
    return b.executer_pipeline(fiche_kwargs)


if __name__ == "__main__":
    construire()
