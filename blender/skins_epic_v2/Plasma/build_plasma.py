# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : PLASMA (« Accélérateur Magnétique » — Prototype Laboratoire Double-Rail).

Silhouette 100 % sur mesure :
  - Canon OUVERT en DOUBLE RAIL (poutre céramique blanche supérieure + poutre inférieure séparées
    par un vrai espace ajouré traversé par 4 bobines électromagnétiques en cuivre brossé !).
  - 4 bobines articulées `Corps_Bobine_1..4` (Y = -0.085, -0.122, -0.159, -0.196, coulisse en cascade).
  - Conduit plasma violet central `Corps_Arc_Lueur` confiné dans l'axe du double-rail entre les bobines.
  - Pod condensateur arrondi ventral sous le devant de la carcasse avec sangles et conduits cuivre.
  - Crosse ergonomique blanche de laboratoire avec insert caoutchouc graphite nervuré.
  - Pontet arrondi futuriste + chien compact usiné bicolore + détente courbée à face cuivre.
  - Barillet tambour ouvert `open_cells` exposant 6 cellules plasma violettes (`Barillet_Lueur`) entre 6 traverses.
"""
import os
import sys
import math
import bmesh
from mathutils import Vector, Matrix

DOSSIER_SCRIPT = os.path.dirname(os.path.abspath(__file__))
RACINE_V2 = os.path.dirname(DOSSIER_SCRIPT)
if RACINE_V2 not in sys.path:
    sys.path.insert(0, RACINE_V2)

import commun_epic_v2 as c


# ------------------------------------------------------------------ OUTILS DE PROFIL LABORATOIRE
def sec_labo(y, z_bot, z_top, rx_mid, rx_top, rx_bot, r_ch=0.0026):
    """Section 10 points arrondie-chanfreinée style prototype laboratoire dans le plan XZ à la cote Y."""
    zc = (z_bot + z_top) * 0.5
    return [
        (rx_top, y, z_top),
        (rx_mid * 0.94, y, z_top - r_ch),
        (rx_mid, y, zc),
        (rx_mid * 0.94, y, z_bot + r_ch),
        (rx_bot, y, z_bot),
        (-rx_bot, y, z_bot),
        (-rx_mid * 0.94, y, z_bot + r_ch),
        (-rx_mid, y, zc),
        (-rx_mid * 0.94, y, z_top - r_ch),
        (-rx_top, y, z_top),
    ]


def sec_ovale_grip(cy, cz, rx, ry_av, ry_ar, seg=12):
    """Section horizontale ergonomique de crosse (axe vertical Z) centrée autour de (0, cy, cz)."""
    pts = []
    for k in range(seg):
        ang = 2.0 * math.pi * k / seg
        ca, sa = math.cos(ang), math.sin(ang)
        x = rx * ca
        # Asymétrie avant/arrière pour un galbe paume réaliste
        y = cy + (ry_ar * sa if sa >= 0 else ry_av * sa)
        pts.append((x, y, cz))
    return pts


def construire_plasma():
    ev = c.ConstructeurEpic("Plasma", dossier=DOSSIER_SCRIPT)

    # -------------------------------------------------------------- PALETTE PBR PLASMA
    ev.mat("Ceramique", c.mat_ceramique(
        "Plasma_Ceramique", col_base=(226, 230, 240), col_veine=(202, 208, 224),
        rugo=0.34, echelle=44.0, force_bump=0.03
    ))
    ev.mat("Indigo", c.mat_metal_brosse(
        "Plasma_Indigo", col_base=(68, 72, 98), col_arete=(108, 114, 150),
        metal=0.84, rugo=0.36, echelle_grain=190.0, force_bump=0.05
    ))
    ev.mat("Cuivre", c.mat_metal_brosse(
        "Plasma_Cuivre", col_base=(214, 136, 74), col_arete=(246, 180, 122),
        metal=0.92, rugo=0.33, echelle_grain=240.0, force_bump=0.06
    ))
    ev.mat("Caoutchouc", c.mat_grip(
        "Plasma_Caoutchouc", col_base=(58, 62, 74), col_creux=(38, 42, 52),
        rugo=0.72, echelle=165.0, force_bump=0.20
    ))
    ev.mat("Douille", c.mat_metal_brosse(
        "Plasma_Douille", col_base=(196, 174, 146), col_arete=(226, 208, 180),
        metal=0.88, rugo=0.34, echelle_grain=180.0, force_bump=0.03
    ))
    ev.mat("Plasma", c.mat_lueur("Plasma_Arc", (196, 74, 255), force=4.8))

    # Cotes clés
    ZB = 0.0600
    CY, CZ = -0.0185, 0.0465
    Y_BOUCHE = -0.2380
    VISEE_Z = 0.0942
    Y_BOBINES = (-0.0850, -0.1220, -0.1590, -0.1960)

    # ============================================================== 1) CARCASSE LABO & POD CONDENSATEUR
    def _carcasse_indigo(bm):
        # 1a) Châssis structural indigo : pont supérieur interne (s'arrête au bouclier Y = +0.0122 pour la fente du chien !)
        c.bm_loft(bm, [
            sec_labo(-0.0720, 0.0706, 0.0785, 0.0146, 0.0120, 0.0132, r_ch=0.0020),
            sec_labo(-0.0185, 0.0706, 0.0792, 0.0156, 0.0128, 0.0140, r_ch=0.0020),
            sec_labo(0.0122, 0.0706, 0.0785, 0.0150, 0.0122, 0.0134, r_ch=0.0020),
        ])

        # 1b) Bouclier arrière & carcasse mécanique (dégage totalement la fente du chien ±0.0053 derrière Y = 0.0122)
        c.bm_boite(bm, (-0.0146, 0.0078, 0.0095), (0.0146, 0.0160, 0.0310))
        c.bm_boite(bm, (-0.0144, 0.0078, 0.0300), (0.0144, 0.0122, 0.0715))
        for sx in (1, -1):
            xa, xb = (0.0053, 0.0146) if sx > 0 else (-0.0146, -0.0053)
            c.bm_prisme(bm, [
                (0.0078, 0.0100), (0.0380, 0.0120), (0.0455, 0.0320), (0.0440, 0.0560),
                (0.0330, 0.0785), (0.0200, 0.0805), (0.0078, 0.0785)
            ], xa, xb)
        # Queue de castor profilée basse (sous Z=0.054 pour dégager totalement le chien armé à -24°)
        c.bm_prisme(bm, [
            (0.0360, 0.0420), (0.0520, 0.0505), (0.0555, 0.0455), (0.0465, 0.0355), (0.0360, 0.0320)
        ], -0.0115, 0.0115)

        # 1c) Poutre inférieure sous le barillet (Z = 0.0095 .. 0.0222)
        c.bm_loft(bm, [
            sec_labo(-0.0560, 0.0105, 0.0222, 0.0132, 0.0114, 0.0102, r_ch=0.0022),
            sec_labo(-0.0185, 0.0095, 0.0222, 0.0142, 0.0124, 0.0112, r_ch=0.0022),
            sec_labo(0.0155, 0.0095, 0.0222, 0.0144, 0.0126, 0.0114, r_ch=0.0022),
        ])

        # 1d) Joug avant de carcasse (devant le barillet Y = -0.0435 .. -0.0720)
        # Partie haute complète (culasse magnétique)
        c.bm_loft(bm, [
            sec_labo(-0.0720, 0.0480, 0.0725, 0.0152, 0.0132, 0.0132, r_ch=0.0024),
            sec_labo(-0.0435, 0.0480, 0.0725, 0.0158, 0.0138, 0.0138, r_ch=0.0024),
        ])
        # Flanc droit (-X) complet devant le barillet
        c.bm_prisme(bm, [
            (-0.0720, 0.0150), (-0.0435, 0.0150), (-0.0435, 0.0505), (-0.0720, 0.0505)
        ], -0.0148, -0.0018)
        # Flanc gauche (+X) : retrait propre devant Y = -0.0535 pour dégager la Grue (+X)
        c.bm_prisme(bm, [
            (-0.0720, 0.0150), (-0.0535, 0.0150), (-0.0535, 0.0505), (-0.0720, 0.0505)
        ], -0.0020, 0.0148)

        # 1g) Cran de mire arrière laboratoire en U (arche au-dessus Z=0.0812, 3.3 mm au-dessus du chien !)
        c.bm_loft(bm, [
            sec_labo(0.0115, 0.0812, 0.0865, 0.0096, 0.0080, 0.0092, r_ch=0.0012),
            sec_labo(0.0285, 0.0812, 0.0865, 0.0088, 0.0074, 0.0084, r_ch=0.0012),
        ])
        for sx in (1, -1):
            xa, xb = (0.0033, 0.0076) if sx > 0 else (-0.0076, -0.0033)
            c.bm_prisme(bm, [
                (0.0140, 0.0860), (0.0285, 0.0860), (0.0285, VISEE_Z),
                (0.0215, VISEE_Z), (0.0140, 0.0898)
            ], xa, xb)

    def _carcasse_indigo_courbe(bm):
        # 1e) Pontet ARRONDI futuriste (tube balayé lisse sans biseau coûteux)
        pts_pontet = [
            (0.0, -0.0465, 0.0125),
            (0.0, -0.0470, -0.0025),
            (0.0, -0.0410, -0.0165),
            (0.0, -0.0275, -0.0245),
            (0.0, -0.0095, -0.0260),
            (0.0, 0.0065, -0.0215),
            (0.0, 0.0150, -0.0085),
            (0.0, 0.0170, 0.0085),
        ]
        c.bm_tube_courbe(bm, pts_pontet, [0.0044, 0.0042, 0.0042, 0.0044, 0.0044, 0.0044, 0.0046, 0.0048], seg=10)
        # 1f) Dôme frontal indigo lisse du pod condensateur ventral (Y = -0.111 .. -0.120)
        c.bm_loft(bm, [
            c.sec_ellipse(-0.1105, 0.0235, 0.0122, 0.0108, seg=14),
            c.sec_ellipse(-0.1165, 0.0255, 0.0096, 0.0084, seg=14),
            c.sec_ellipse(-0.1205, 0.0275, 0.0052, 0.0046, seg=14),
        ])

    ev.ajouter_partie("Corps_Carcasse", "Carcasse_Indigo", _carcasse_indigo, "Indigo", bevel=0.0005, bevel_seg=1)
    ev.ajouter_partie("Corps_Carcasse", "Carcasse_IndigoCourbe", _carcasse_indigo_courbe, "Indigo", bevel=0.0, lisse=True)

    def _carcasse_ceramique(bm):
        # Coque céramique blanche laboratoire enveloppant le haut et les flancs de carcasse
        # 1) Capotage céramique supérieur continu au-dessus du barillet (s'arrête à Y = +0.0122 devant la fente chien)
        c.bm_loft(bm, [
            sec_labo(-0.0715, 0.0755, 0.0846, 0.0136, 0.0096, 0.0128, r_ch=0.0024),
            sec_labo(-0.0185, 0.0755, 0.0848, 0.0146, 0.0102, 0.0138, r_ch=0.0024),
            sec_labo(0.0122, 0.0755, 0.0846, 0.0138, 0.0098, 0.0130, r_ch=0.0024),
        ])
        # Flancs hauts céramiques encadrant la fente du chien derrière Y = +0.0122 (dégage X in [-0.0053, +0.0053])
        for sx in (1, -1):
            xa, xb = (0.0058, 0.0136) if sx > 0 else (-0.0136, -0.0058)
            c.bm_prisme(bm, [
                (0.0115, 0.0755), (0.0280, 0.0755), (0.0270, 0.0842), (0.0115, 0.0846)
            ], xa, xb)
        # 2) Carénages latéraux blancs arrondis de carcasse arrière
        for sx in (1, -1):
            xa, xb = (0.0138, 0.0172) if sx > 0 else (-0.0172, -0.0138)
            c.bm_prisme(bm, [
                (0.0105, 0.0165), (0.0345, 0.0180), (0.0415, 0.0360), (0.0385, 0.0565),
                (0.0275, 0.0685), (0.0105, 0.0665)
            ], xa, xb)
            # Épaulements céramiques avant encadrant le départ du double-rail (dégage la grue côté +X bas)
            z_bas_flanc = 0.0440 if sx > 0 else 0.0240
            c.bm_prisme(bm, [
                (-0.0730, z_bas_flanc), (-0.0545, z_bas_flanc), (-0.0545, 0.0735), (-0.0730, 0.0755)
            ], xa * 0.96, xb * 1.01)

        # Liaison structurale blanche entre le haut du pod condensateur et le bas du rail inférieur
        c.bm_loft(bm, [
            sec_labo(-0.0600, 0.0280, 0.0405, 0.0112, 0.0102, 0.0108, r_ch=0.0020),
            sec_labo(-0.1020, 0.0300, 0.0410, 0.0104, 0.0096, 0.0100, r_ch=0.0020),
        ])
        # Épaulements blancs autour de la hausse arrière (restent sous Z=0.089)
        for sx in (1, -1):
            xa, xb = (0.0076, 0.0104) if sx > 0 else (-0.0104, -0.0076)
            c.bm_prisme(bm, [
                (0.0130, 0.0830), (0.0270, 0.0830), (0.0270, 0.0885), (0.0170, 0.0885)
            ], xa, xb)

    def _carcasse_pod_ceramique(bm):
        # 3) POD CONDENSATEUR ARRONDI VENTRAL lisse en céramique blanche (Y = -0.055 .. -0.112)
        c.bm_loft(bm, [
            c.sec_ellipse(-0.0545, 0.0200, 0.0108, 0.0095, seg=14),
            c.sec_ellipse(-0.0615, 0.0205, 0.0138, 0.0124, seg=14),
            c.sec_ellipse(-0.0840, 0.0215, 0.0144, 0.0130, seg=14),
            c.sec_ellipse(-0.1045, 0.0230, 0.0134, 0.0120, seg=14),
            c.sec_ellipse(-0.1115, 0.0240, 0.0118, 0.0104, seg=14),
        ])

    ev.ajouter_partie("Corps_Carcasse", "Carcasse_Ceramique", _carcasse_ceramique, "Ceramique", bevel=0.0005, bevel_seg=1)
    ev.ajouter_partie("Corps_Carcasse", "Carcasse_PodCeramique", _carcasse_pod_ceramique, "Ceramique", bevel=0.0, lisse=True)

    def _carcasse_cuivre(bm):
        # 1) Deux sangles/colliers en cuivre électromagnétique serrant le pod condensateur ventral !
        for (yp, zp, rx, rz) in ((-0.0700, 0.0208, 0.0150, 0.0135), (-0.0965, 0.0224, 0.0144, 0.0129)):
            c.bm_loft(bm, [
                c.sec_ellipse(yp - 0.0032, zp, rx, rz, seg=14),
                c.sec_ellipse(yp + 0.0032, zp, rx, rz, seg=14),
            ])
        # 2) Deux conduits de puissance courbes en cuivre reliant le pod condensateur au rail inférieur !
        for sx in (1, -1):
            pts_conduit = [
                (sx * 0.0132, -0.0965, 0.0235),
                (sx * 0.0144, -0.1010, 0.0305),
                (sx * 0.0128, -0.1055, 0.0385),
                (sx * 0.0092, -0.1085, 0.0420),
            ]
            c.bm_tube_courbe(bm, pts_conduit, 0.0020, seg=8)
        # 3) Barres bus latérales en cuivre sur le pont supérieur
        for sx in (1, -1):
            xa, xb = (0.0142, 0.0160) if sx > 0 else (-0.0160, -0.0142)
            c.bm_boite(bm, (xa, -0.0560, 0.0736), (xb, 0.0080, 0.0764))
        # 4) Bouton de déverrouillage barillet en cuivre sur le flanc gauche (+X)
        c.bm_cyl(bm, 0.0044, 0.0155, 0.0190, (0.0160, 0.0510), seg=12, axe="X")
        # 5) Vis / contacts de laboratoire en cuivre sur les flancs de carcasse
        for (py, pz, r) in (
            (0.0210, 0.0410, 0.0024),
            (-0.0075, 0.0115, 0.0020),
            (0.0335, 0.0235, 0.0020),
            (-0.0630, 0.0620, 0.0021),
        ):
            for sx in (1, -1):
                c.bm_vis(bm, (sx * 0.0170, py, pz), axe="X", rayon=r, prof=0.0012, seg=8)

    ev.ajouter_partie("Corps_Carcasse", "Carcasse_Cuivre", _carcasse_cuivre, "Cuivre", bevel=0.0, lisse=True)

    def _carcasse_caoutchouc(bm):
        # Patin inférieur caoutchouc graphite nervuré sous le pod condensateur
        c.bm_boite(bm, (-0.0072, -0.1040, 0.0072), (0.0072, -0.0640, 0.0102))

    ev.ajouter_partie("Corps_Carcasse", "Carcasse_Pad", _carcasse_caoutchouc, "Caoutchouc", bevel=0.0004, bevel_seg=1)

    # ============================================================== 2) CANON OUVERT EN DOUBLE RAIL
    def _canon_rails_ceramique(bm):
        # POUTRE SUPÉRIEURE EN CÉRAMIQUE BLANCHE (Y = -0.068 .. -0.238, Z = 0.0748 .. 0.0850, sous ADS !)
        # Laisse un VRAI ESPACE AJOURÉ total entre Z = 0.048 et Z = 0.072 sur toute la longueur !
        c.bm_loft(bm, [
            sec_labo(-0.0680, 0.0752, 0.0850, 0.0128, 0.0092, 0.0112, r_ch=0.0024),
            sec_labo(-0.1450, 0.0752, 0.0848, 0.0114, 0.0080, 0.0100, r_ch=0.0022),
            sec_labo(-0.2220, 0.0752, 0.0845, 0.0098, 0.0068, 0.0086, r_ch=0.0020),
            sec_labo(Y_BOUCHE, 0.0762, 0.0832, 0.0084, 0.0056, 0.0074, r_ch=0.0018),
        ])
        # Ailettes de refroidissement céramique latérales sculptées le long de la poutre supérieure
        for k in range(3):
            yk = -0.1035 - k * 0.0370
            for sx in (1, -1):
                xa, xb = (0.0098, 0.0124) if sx > 0 else (-0.0124, -0.0098)
                c.bm_prisme(bm, [
                    (yk - 0.0080, 0.0765), (yk + 0.0080, 0.0765), (yk + 0.0060, 0.0835), (yk - 0.0060, 0.0835)
                ], xa, xb)

        # POUTRE INFÉRIEURE EN CÉRAMIQUE BLANCHE (Y = -0.068 .. -0.234, Z = 0.0350 .. 0.0450)
        c.bm_loft(bm, [
            sec_labo(-0.0680, 0.0352, 0.0450, 0.0126, 0.0110, 0.0094, r_ch=0.0024),
            sec_labo(-0.1450, 0.0358, 0.0450, 0.0112, 0.0098, 0.0082, r_ch=0.0022),
            sec_labo(-0.2200, 0.0365, 0.0450, 0.0098, 0.0086, 0.0070, r_ch=0.0020),
            sec_labo(-0.2340, 0.0382, 0.0442, 0.0082, 0.0072, 0.0058, r_ch=0.0016),
        ])

        # Basses joues céramiques de protection encadrant le guidon à la bouche (sous Z=0.0882 -> ADS libre)
        for sx in (1, -1):
            xa, xb = (0.0044, 0.0068) if sx > 0 else (-0.0068, -0.0044)
            c.bm_prisme(bm, [
                (-0.2355, 0.0835), (-0.2225, 0.0835), (-0.2255, 0.0880), (-0.2335, 0.0880)
            ], xa, xb)

    ev.ajouter_partie("Corps_Canon", "Canon_RailsCeramique", _canon_rails_ceramique, "Ceramique", bevel=0.0005, bevel_seg=1)

    def _canon_structure_indigo(bm):
        # 2) Glissières internes indigo sous le rail haut & sur le rail bas (canalisent les 4 bobines !)
        c.bm_boite(bm, (-0.0072, -0.2330, 0.0726), (0.0072, -0.0680, 0.0758))
        c.bm_boite(bm, (-0.0072, -0.2300, 0.0442), (0.0072, -0.0680, 0.0474))

        # 4) Deux fines entretoises de bouche reliant les deux rails aux extrémités latérales (laisse l'axe 100 % ouvert !)
        for sx in (1, -1):
            xa, xb = (0.0094, 0.0128) if sx > 0 else (-0.0128, -0.0094)
            c.bm_prisme(bm, [
                (-0.2315, 0.0415), (-0.2240, 0.0415), (-0.2240, 0.0785), (-0.2315, 0.0785)
            ], xa, xb)

        # 5) Guidon fin laboratoire centré en X=0, Y = -0.223 .. -0.235 (devant Y=-0.22), sommet EXACT Z = 0.0942
        c.bm_prisme(bm, [
            (-0.2355, 0.0832), (-0.2230, 0.0832), (-0.2230, VISEE_Z),
            (-0.2270, VISEE_Z), (-0.2355, 0.0880)
        ], -0.00125, 0.00125)

    def _canon_guides_indigo(bm):
        # 1) Culasse / chambre de lancement magnétique juste devant le barillet (lisse, sans biseau)
        c.bm_anneau(bm, (0.0, -0.0580, ZB), 0.0118, 0.0062, 0.0280, axe="Y", seg=16)
        # 3) Deux fines tiges-guides latérales parallèles (X = ±0.0132, Z = 0.0600) traversant les 4 bobines !
        for sx in (1, -1):
            c.bm_cyl(bm, 0.0014, -0.0680, -0.2260, (sx * 0.0132, ZB), seg=8, axe="Y")

    ev.ajouter_partie("Corps_Canon", "Canon_ChassisIndigo", _canon_structure_indigo, "Indigo", bevel=0.0003, bevel_seg=1)
    ev.ajouter_partie("Corps_Canon", "Canon_GuidesIndigo", _canon_guides_indigo, "Indigo", bevel=0.0, lisse=True)

    def _canon_rails_cuivre(bm):
        # Rails conducteurs électromagnétiques en cuivre brossé face à l'arc plasma !
        # Rail conducteur supérieur (Z = 0.0718 .. 0.0732) et inférieur (Z = 0.0468 .. 0.0482)
        c.bm_boite(bm, (-0.0042, -0.2345, 0.0718), (0.0042, -0.0700, 0.0732))
        c.bm_boite(bm, (-0.0042, -0.2315, 0.0468), (0.0042, -0.0700, 0.0482))
        # Collier d'amorçage en cuivre à l'entrée du canal double-rail (Y = -0.0715)
        c.bm_anneau(bm, (0.0, -0.0715, ZB), 0.0114, 0.0066, 0.0038, axe="Y", seg=16)
        # Bague de bouche électromagnétique ouverte (2 demi-arcs cuivre haut/bas à Y = -0.234)
        c.bm_boite(bm, (-0.0068, -0.2375, 0.0725), (0.0068, -0.2320, 0.0758))
        c.bm_boite(bm, (-0.0068, -0.2340, 0.0442), (0.0068, -0.2290, 0.0475))

    ev.ajouter_partie("Corps_Canon", "Canon_ConducteursCuivre", _canon_rails_cuivre, "Cuivre", bevel=0.0, lisse=True)

    # ============================================================== 3) 4 BOBINES ARTICULÉES EN CUIVRE
    # Corps_Bobine_1..4 aux cotes EXACTES Y = -0.085, -0.122, -0.159, -0.196 (coulissent en cascade en Y !)
    for idx, yc in enumerate(Y_BOBINES, start=1):
        nom_bob = f"Corps_Bobine_{idx}"
        # Léger affinage progressif du rayon extérieur vers la bouche pour un profil accélérateur dynamique
        r_ext = 0.0112 - (idx - 1) * 0.00025

        def _bobine_cuivre(bm, yc=yc, r_ext=r_ext):
            # 3 spires épaisses en cuivre électromagnétique brossé + âme de bobinage interne
            for dy in (-0.0044, 0.0, 0.0044):
                c.bm_anneau(bm, (0.0, yc + dy, ZB), r_ext, 0.0066, 0.0034, axe="Y", seg=14)
            c.bm_anneau(bm, (0.0, yc, ZB), r_ext - 0.0014, 0.0065, 0.0132, axe="Y", seg=12)
            # Petites bornes de contact latérales cuivre
            for sx in (1, -1):
                c.bm_boite(bm, (sx * (r_ext - 0.0010), yc - 0.0048, ZB - 0.0022),
                           (sx * (r_ext + 0.0016), yc + 0.0048, ZB + 0.0022))

        def _bobine_flasques(bm, yc=yc, r_ext=r_ext):
            # Flasques avant & arrière en alliage indigo maintenant les spires de cuivre
            for dy in (-0.0076, 0.0076):
                c.bm_anneau(bm, (0.0, yc + dy, ZB), r_ext + 0.0004, 0.0070, 0.0020, axe="Y", seg=14)
            # Patins coulissants supérieur & inférieur engagés sur les rails
            c.bm_boite(bm, (-0.0052, yc - 0.0086, 0.0702), (0.0052, yc + 0.0086, 0.0722))
            c.bm_boite(bm, (-0.0052, yc - 0.0086, 0.0478), (0.0052, yc + 0.0086, 0.0498))
            # Douilles latérales coulissant sur les deux tiges-guides (X = ±0.0132, Z = 0.0600)
            for sx in (1, -1):
                c.bm_cyl(bm, 0.0025, yc - 0.0082, yc + 0.0082, (sx * 0.0132, ZB), seg=8, axe="Y")

        # bevel=0.0 sur les anneaux 18 segments : silhouette ultra nette, reflets cuivre parfaits, budget tris maîtrisé !
        ev.ajouter_partie(nom_bob, f"Bobine{idx}_Cuivre", _bobine_cuivre, "Cuivre", bevel=0.0, lisse=True)
        ev.ajouter_partie(nom_bob, f"Bobine{idx}_Indigo", _bobine_flasques, "Indigo", bevel=0.0, lisse=True)

    # ============================================================== 4) CORPS_ARC_LUEUR (PLASMA VIOLET CONFINÉ)
    def _arc_plasma(bm):
        # Fin conduit plasma violet central traversant exactement l'axe des 4 bobines !
        c.bm_cyl(bm, 0.0026, -0.0680, -0.2310, (0.0, ZB), seg=10, axe="Y")
        # 4 nœuds de focalisation magnétique à l'intérieur de chaque bobine
        for yc in Y_BOBINES:
            c.bm_cyl(bm, 0.0040, yc - 0.0040, yc + 0.0040, (0.0, ZB), seg=10, axe="Y")
        # Fin témoin de charge violet sur les flancs du pod condensateur (discret : 1.2 mm)
        for sx in (1, -1):
            xa, xb = (0.0141, 0.0150) if sx > 0 else (-0.0150, -0.0141)
            c.bm_boite(bm, (xa, -0.0910, 0.0205), (xb, -0.0750, 0.0220))
        # 3 micro-points de mire violets (2 arrière + 1 guidon)
        for sx in (1, -1):
            cx_d = sx * 0.0054
            c.bm_boite(bm, (cx_d - 0.0008, 0.0282, VISEE_Z - 0.0032), (cx_d + 0.0008, 0.0289, VISEE_Z - 0.0014))
        c.bm_boite(bm, (-0.0008, -0.2233, VISEE_Z - 0.0030), (0.0008, -0.2226, VISEE_Z - 0.0010))

    ev.ajouter_partie("Corps_Arc_Lueur", "Arc_Plasma", _arc_plasma, "Plasma", bevel=0.0, lisse=False)

    # ============================================================== 5) CROSSE ERGONOMIQUE BLANCHE DE LABORATOIRE
    def _crosse_ceramique(bm):
        # Coque ergonomique blanche lisse et courbée enveloppant Marqueur_Prise = (0.0, 0.0280, -0.0140)
        # Descend jusqu'à Z = -0.107, galbe paume arrière vers Y = +0.078
        specs = [
            (0.0320, 0.0180, 0.0145, 0.0200, 0.0190),
            (0.0355, -0.0020, 0.0168, 0.0205, 0.0225),
            (0.0390, -0.0200, 0.0182, 0.0200, 0.0245),
            (0.0435, -0.0420, 0.0184, 0.0195, 0.0255),
            (0.0485, -0.0660, 0.0178, 0.0195, 0.0255),
            (0.0535, -0.0880, 0.0176, 0.0205, 0.0250),
            (0.0575, -0.1045, 0.0184, 0.0218, 0.0245),
        ]
        sections = [sec_ovale_grip(cy, cz, rx, rav, rar, seg=12) for (cy, cz, rx, rav, rar) in specs]
        c.bm_loft(bm, sections)

    ev.ajouter_partie("Corps_Crosse", "Crosse_Ceramique", _crosse_ceramique, "Ceramique", bevel=0.0, lisse=True)

    def _crosse_caoutchouc(bm):
        # Insert ergonomique en caoutchouc graphite nervuré (flancs + bande avant + dos de poignée)
        for sx in (1, -1):
            xa, xb = (0.0162, 0.0190) if sx > 0 else (-0.0190, -0.0162)
            c.bm_prisme(bm, [
                (0.0245, -0.0040), (0.0545, 0.0020), (0.0695, -0.0860),
                (0.0415, -0.0920), (0.0335, -0.0500)
            ], xa, xb)
            # 5 vraies nervures horizontales en relief sur l'insert caoutchouc !
            for k in range(5):
                t = k / 4.0
                zk = -0.0180 - t * 0.0600
                yk_av = 0.0275 + t * 0.0145
                yk_ar = 0.0560 + t * 0.0125
                rx0 = sx * 0.0186
                rx1 = sx * 0.0198
                c.bm_prisme(bm, [
                    (yk_av, zk - 0.0024), (yk_ar, zk + 0.0010), (yk_ar, zk + 0.0046), (yk_av, zk + 0.0012)
                ], min(rx0, rx1), max(rx0, rx1))
        # Bande caoutchouc frontale ergonomique à empreintes de doigts
        c.bm_prisme(bm, [
            (0.0145, -0.0020), (0.0215, -0.0020), (0.0395, -0.0980),
            (0.0320, -0.0980), (0.0255, -0.0600), (0.0195, -0.0320)
        ], -0.0115, 0.0115)

    ev.ajouter_partie("Corps_Crosse", "Crosse_Caoutchouc", _crosse_caoutchouc, "Caoutchouc", bevel=0.0004, bevel_seg=1)

    def _crosse_talon(bm):
        # Socle de batterie laboratoire arrondi en alliage indigo (Z = -0.103 .. -0.114)
        c.bm_loft(bm, [
            sec_ovale_grip(0.0575, -0.1030, 0.0186, 0.0222, 0.0250, seg=12),
            sec_ovale_grip(0.0585, -0.1105, 0.0176, 0.0212, 0.0242, seg=12),
            sec_ovale_grip(0.0590, -0.1140, 0.0148, 0.0180, 0.0205, seg=12),
        ])

    ev.ajouter_partie("Corps_Crosse", "Crosse_TalonIndigo", _crosse_talon, "Indigo", bevel=0.0, lisse=True)

    def _crosse_contacts_cuivre(bm):
        # Contacts de recharge cuivre sur le talon + vis de plaquettes
        for sx in (1, -1):
            c.bm_vis(bm, (sx * 0.0192, 0.0400, -0.0120), axe="X", rayon=0.0022, prof=0.0010, seg=8)
            c.bm_vis(bm, (sx * 0.0190, 0.0535, -0.0820), axe="X", rayon=0.0022, prof=0.0010, seg=8)
            c.bm_boite(bm, (sx * 0.0165, 0.0480, -0.1100), (sx * 0.0186, 0.0670, -0.1055))

    ev.ajouter_partie("Corps_Crosse", "Crosse_Cuivre", _crosse_contacts_cuivre, "Cuivre", bevel=0.0, lisse=False)

    # ============================================================== 6) BARILLET TAMBOUR OUVERT + 6 CELLULES PLASMA
    ev.construire_barillet_complet(
        centre=(0.0, CY, CZ),
        r_cyl=0.0215,
        longueur=0.0460,
        mat_corps="Indigo",
        mat_detail="Cuivre",
        mat_douille="Douille",
        mat_ogive="Indigo",
        mat_lueur=None,          # On construit nos 6 gaines plasma à r=0.0047 (zéro z-fighting avec les douilles r=0.0040 !)
        style="open_cells",
        segments_ext=18,
        y_tige_av=-0.066,        # Tige coaxiale courte s'arrêtant net dans la culasse avant la Bobine 1 (Y=-0.085) !
    )

    # Collerettes cuivre d'encapsulation autour de chacune des 6 cellules dans le tambour ouvert
    def _barillet_capsules_cuivre(bm):
        y0 = CY - 0.0230
        y1 = CY + 0.0230
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k)
            px = 0.0135 * math.cos(ang)
            pz = CZ + 0.0135 * math.sin(ang)
            c.bm_cyl(bm, 0.0053, y0 + 0.0070, y0 + 0.0094, (px, pz), seg=10, axe="Y")
            c.bm_cyl(bm, 0.0053, y1 - 0.0094, y1 - 0.0070, (px, pz), seg=10, axe="Y")

    ev.ajouter_partie("Barillet", "Barillet_CapsulesCuivre", _barillet_capsules_cuivre, "Cuivre", bevel=0.0, lisse=True)

    # 6 cellules plasma violettes visibles dans le tambour ouvert (Barillet_Lueur, r=0.0047 > douille r=0.0040)
    def _barillet_cellules_plasma(bm):
        y0 = CY - 0.0230
        y1 = CY + 0.0230
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k)
            px = 0.0135 * math.cos(ang)
            pz = CZ + 0.0135 * math.sin(ang)
            c.bm_cyl(bm, 0.0047, y0 + 0.0092, y1 - 0.0092, (px, pz), seg=10, axe="Y")

    ev.ajouter_partie("Barillet_Lueur", "Barillet_CellulesPlasma", _barillet_cellules_plasma, "Plasma", bevel=0.0, lisse=True)

    # ============================================================== 7) CHIEN COMPACT USINÉ (ABATTU)
    def _chien_corps(bm):
        # Modelé ABATTU autour d'AxeChien = (0.0, 0.0210, 0.0410)
        # Compact usiné : pivote librement de 24° (-0.42 rad) sans heurter la queue de castor ni l'ADS
        c.bm_prisme(bm, [
            (0.0135, 0.0360), (0.0265, 0.0350), (0.0325, 0.0535), (0.0415, 0.0685),
            (0.0395, 0.0745), (0.0295, 0.0772), (0.0195, 0.0745), (0.0130, 0.0595)
        ], -0.0038, 0.0038)

    def _chien_cuivre(bm):
        # Crête d'armement / éperon strié en cuivre brossé
        c.bm_prisme(bm, [
            (0.0295, 0.0742), (0.0428, 0.0690), (0.0418, 0.0748), (0.0310, 0.0780)
        ], -0.0042, 0.0042)

    ev.ajouter_partie("Chien", "Chien_Indigo", _chien_corps, "Indigo", bevel=0.0004, bevel_seg=1)
    ev.ajouter_partie("Chien", "Chien_Cuivre", _chien_cuivre, "Cuivre", bevel=0.0003, bevel_seg=1)

    # ============================================================== 8) DÉTENTE FUTURISTE COURBÉE BICOLORE
    def _detente_corps(bm):
        # Pivot AxeDetente = (0.0, -0.0075, 0.0115)
        c.bm_prisme(bm, [
            (-0.0110, 0.0125), (-0.0040, 0.0125), (-0.0045, 0.0010),
            (-0.0068, -0.0085), (-0.0110, -0.0150), (-0.0152, -0.0158),
            (-0.0126, -0.0092), (-0.0110, 0.0005)
        ], -0.0032, 0.0032)

    def _detente_cuivre(bm):
        # Face de contact doigt en cuivre brossé
        c.bm_prisme(bm, [
            (-0.0114, 0.0010), (-0.0102, 0.0010), (-0.0120, -0.0090),
            (-0.0148, -0.0154), (-0.0160, -0.0156), (-0.0132, -0.0090)
        ], -0.0036, 0.0036)

    ev.ajouter_partie("Detente", "Detente_Indigo", _detente_corps, "Indigo", bevel=0.0004, bevel_seg=1)
    ev.ajouter_partie("Detente", "Detente_Cuivre", _detente_cuivre, "Cuivre", bevel=0.0002, bevel_seg=1)

    # ============================================================== 9) MARQUEURS OBLIGATOIRES & BOBINES
    ev.poser_marqueurs_base(bout=Vector((0.0, Y_BOUCHE, ZB)))
    for idx, yc in enumerate(Y_BOBINES, start=1):
        ev.marqueur(f"AxeBobine_{idx}", (0.0, yc, ZB))

    # ============================================================== 10) PIPELINE + FICHE JSON
    fiche = dict(
        corps=(226, 230, 240),
        mat_corps="SmoothPlastic",
        crosse=(58, 62, 74),
        mat_crosse="SmoothPlastic",
        detail=(214, 136, 74),
        accent=(196, 74, 255),
        lueur_rgb=(196, 74, 255),
        extra={
            "rarete": "EPIC",
            "titre": "Accélérateur Magnétique",
            "lueurs": ["Corps_Arc_Lueur", "Barillet_Lueur"],
            "couleurLueur": [196, 74, 255],
            "piecesArticulees": [
                "Corps_Bobine_1",
                "Corps_Bobine_2",
                "Corps_Bobine_3",
                "Corps_Bobine_4",
            ],
        },
    )
    return ev.executer_pipeline(fiche)


if __name__ == "__main__":
    construire_plasma()
