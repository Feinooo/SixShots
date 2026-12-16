# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : FROSTWYRM — « Croc Boréal »
Acier Glaciaire Nordique & Crocs de Givre.

Silhouette 100 % originale (à l'opposé géométrique complet de Nova) :
  - Canon long anguleux à nervures de glace taillée en lame givrée vers l'avant
  - Deux crocs-ailerons latéraux effilés (Corps_Croc_G / Corps_Croc_D) pivotant autour d'AxeCroc_G/D
  - Fine crête dorsale givrée facettée (Corps_Crete, Z <= 0.089 < 0.091) coulissant sur AxeCrete
  - Chien couronné à crête draconique 3 pointes (modelé abattu, libre à -24°)
  - Pontet anguleux en croc inversé & détente en griffe givrée
  - Crosse os-givre anguleuse bandée de cuir arctique terminée par un pommeau pointe de cristal glaciaire
  - Barillet 12 facettes 'glacial' + fines veines cryo affleurantes dans les facettes
  - Ligne de mire ADS Z=0.0942 parfaitement dégagée (tout sous Z=0.089 entre Y=+0.01 et Y=-0.218)
"""
import os
import sys
import math
import bmesh
from mathutils import Vector, Matrix

DIR_V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if DIR_V2 not in sys.path:
    sys.path.insert(0, DIR_V2)

import commun_epic_v2 as c


# ------------------------------------------------------------------ AIDES SCULPTURALES GLACIALES (FACETTÉES)
def sec_glace_oct(y, cz, rx, rz_haut, rz_bas, biseau_h=0.34, biseau_b=0.40):
    """Section octogonale asymétrique à facettes nettes taillées comme une lame de glace."""
    xh = rx * (1.0 - biseau_h)
    xb = rx * (1.0 - biseau_b)
    zh = rz_haut * (1.0 - biseau_h)
    zb = rz_bas * (1.0 - biseau_b)
    return [
        (xh,  y, cz + rz_haut),
        (rx,  y, cz + zh),
        (rx,  y, cz - zb),
        (xb,  y, cz - rz_bas),
        (-xb, y, cz - rz_bas),
        (-rx, y, cz - zb),
        (-rx, y, cz + zh),
        (-xh, y, cz + rz_haut),
    ]


def sec_losange_glace(y, cz, rx, rz_h, rz_b, plat_h=0.22, plat_b=0.18):
    """Section en losange chanfreiné (tranchant glaciaire prononcé)."""
    return [
        (rx * plat_h,  y, cz + rz_h),
        (rx,           y, cz + rz_h * 0.12),
        (rx * plat_b,  y, cz - rz_b),
        (-rx * plat_b, y, cz - rz_b),
        (-rx,          y, cz + rz_h * 0.12),
        (-rx * plat_h, y, cz + rz_h),
    ]


def bm_balayage_anguleux_yz(bm, pts_yz, profils_fn, fermer=True):
    """Balaye un profil polygonal facetté sans torsion le long d'une polyligne YZ (pontet croc, lames)."""
    n = len(pts_yz)
    if n < 2:
        return []
    sections = []
    for i, (py, pz) in enumerate(pts_yz):
        if i == 0:
            dy, dz = pts_yz[1][0] - py, pts_yz[1][1] - pz
        elif i == n - 1:
            dy, dz = py - pts_yz[-2][0], pz - pts_yz[-2][1]
        else:
            dy1, dz1 = py - pts_yz[i - 1][0], pz - pts_yz[i - 1][1]
            dy2, dz2 = pts_yz[i + 1][0] - py, pts_yz[i + 1][1] - pz
            L1, L2 = max(1e-8, math.hypot(dy1, dz1)), max(1e-8, math.hypot(dy2, dz2))
            dy, dz = dy1 / L1 + dy2 / L2, dz1 / L1 + dz2 / L2
        L = max(1e-8, math.hypot(dy, dz))
        ny, nz = -dz / L, dy / L
        t = i / max(1, n - 1)
        sections.append([(lx, py + ny * ln, pz + nz * ln) for (lx, ln) in profils_fn(t, i)])
    return c.bm_loft(bm, sections, fermer_debut=fermer, fermer_fin=fermer)


def hex_lame(rx, rn):
    """Section hexagonale tranchante (arête vive sur le bord extérieur)."""
    return [
        (rx * 0.45, rn),
        (rx, 0.0),
        (rx * 0.45, -rn),
        (-rx * 0.45, -rn),
        (-rx, 0.0),
        (-rx * 0.45, rn),
    ]


# ------------------------------------------------------------------ CONSTRUCTION COMPLÈTE : FROSTWYRM
def construire_frostwyrm():
    k = c.ConstructeurEpic("Frostwyrm")

    # 1) Palette PBR Glaciaire Nordique (métaux >= 66/255, rugosité >= 0.34, cuir non-métal)
    k.mat("AcierGivre", c.mat_metal_brosse(
        "Frost_AcierGivre", (172, 202, 230), (226, 242, 255),
        metal=0.88, rugo=0.36, echelle_grain=195.0, force_bump=0.07
    ))
    k.mat("FerFjord", c.mat_metal_brosse(
        "Frost_FerFjord", (66, 92, 132), (108, 140, 186),
        metal=0.82, rugo=0.42, echelle_grain=155.0, force_bump=0.09
    ))
    k.mat("IvoireGivre", c.mat_ceramique(
        "Frost_IvoireGivre", (194, 208, 222), (154, 174, 196),
        rugo=0.40, echelle=44.0, force_bump=0.06
    ))
    k.mat("CuirArctique", c.mat_grip(
        "Frost_CuirArctique", (48, 62, 86), (28, 40, 60),
        rugo=0.72, echelle=135.0, force_bump=0.20
    ))
    k.mat("ArgentRune", c.mat_metal_brosse(
        "Frost_ArgentRune", (206, 224, 242), (242, 250, 255),
        metal=0.90, rugo=0.34, echelle_grain=235.0, force_bump=0.05
    ))
    k.mat("GivreCryo", c.mat_lueur("Frost_GivreCryo", (92, 208, 255), force=3.4))

    # ==================================================================
    # 2) CORPS_CARCASSE — Armure fjord facettée + pontet croc inversé + viseur V
    # ==================================================================
    def _carcasse_fjord(bm):
        # A) Boîtier arrière anguleux derrière le barillet (Y=+0.0068 -> +0.056)
        secs_ar = [
            sec_glace_oct(0.0068, 0.024, 0.0156, 0.019, 0.018, 0.28, 0.34),
            sec_glace_oct(0.0175, 0.025, 0.0166, 0.020, 0.019, 0.28, 0.34),
            sec_glace_oct(0.0300, 0.024, 0.0150, 0.016, 0.018, 0.30, 0.36),
            sec_glace_oct(0.0410, 0.024, 0.0124, 0.011, 0.014, 0.34, 0.38),
            sec_glace_oct(0.0525, 0.029, 0.0072, 0.0055, 0.007, 0.42, 0.42),
            sec_glace_oct(0.0575, 0.031, 0.0022, 0.0022, 0.0025, 0.45, 0.45),  # Éperon arrière nordique
        ]
        c.bm_loft(bm, secs_ar)

        # B) Joues anguleuses encadrant la fente centrale du chien (|X| >= 0.0048)
        for signe in (1.0, -1.0):
            j_specs = [
                # (y, zb, zt, xi, xm, xo)
                (0.0068, 0.022, 0.0785, 0.0048, 0.0152, 0.0182),
                (0.0145, 0.024, 0.0805, 0.0048, 0.0158, 0.0186),
                (0.0245, 0.025, 0.0790, 0.0048, 0.0144, 0.0166),
                (0.0345, 0.025, 0.0560, 0.0048, 0.0122, 0.0140),
                (0.0440, 0.026, 0.0385, 0.0048, 0.0092, 0.0108),
            ]
            j_secs = []
            for (y, zb, zt, xi, xm, xo) in j_specs:
                zm = 0.5 * (zb + zt)
                pts = [
                    (signe * xi, y, zb),
                    (signe * xm, y, zb),
                    (signe * xo, y, zm - 0.005),
                    (signe * xo, y, zm + 0.008),
                    (signe * xm, y, zt),
                    (signe * xi, y, zt),
                ]
                if signe < 0:
                    pts = list(reversed(pts))
                j_secs.append(pts)
            c.bm_loft(bm, j_secs)

        # C) Pont supérieur anguleux au-dessus du barillet (Z_bas = 0.0725, sillon central Z = 0.079)
        secs_top = [
            sec_glace_oct(0.0155, 0.0768, 0.0140, 0.0042, 0.0043, 0.28, 0.24),
            sec_glace_oct(0.0000, 0.0766, 0.0126, 0.0040, 0.0041, 0.28, 0.24),
            sec_glace_oct(-0.0220, 0.0764, 0.0118, 0.0038, 0.0039, 0.28, 0.24),
            sec_glace_oct(-0.0455, 0.0764, 0.0128, 0.0040, 0.0040, 0.28, 0.24),
        ]
        c.bm_loft(bm, secs_top)

        # D) Châssis inférieur anguleux sous le barillet (dégagé à +X pour le basculement)
        secs_inf = [
            sec_glace_oct(0.0130, 0.0135, 0.0120, 0.0076, 0.0072, 0.30, 0.38),
            sec_glace_oct(-0.0060, 0.0135, 0.0104, 0.0074, 0.0070, 0.30, 0.38),
            sec_glace_oct(-0.0280, 0.0142, 0.0102, 0.0072, 0.0068, 0.30, 0.38),
            sec_glace_oct(-0.0440, 0.0165, 0.0112, 0.0080, 0.0072, 0.30, 0.38),
            sec_glace_oct(-0.0560, 0.0270, 0.0122, 0.0110, 0.0090, 0.32, 0.38),
        ]
        c.bm_loft(bm, secs_inf)

        # E) Épaule avant massive facettée devant le barillet (Y=-0.0438 -> -0.057)
        secs_av = [
            sec_glace_oct(-0.0438, 0.0560, 0.0142, 0.0245, 0.0320, 0.30, 0.36),
            sec_glace_oct(-0.0520, 0.0565, 0.0146, 0.0245, 0.0285, 0.32, 0.36),
            sec_glace_oct(-0.0585, 0.0570, 0.0140, 0.0238, 0.0265, 0.34, 0.38),
        ]
        c.bm_loft(bm, secs_av)

        # F) Bouclier recul sombre + siège de grue (strictement devant le barillet Y=-0.0415)
        c.bm_cyl(bm, 0.0165, 0.0055, 0.0095, (0.0, 0.0465), seg=12, axe="Y")
        gx, gz = c.REF["AxeGrue"].x, c.REF["AxeGrue"].z
        c.bm_cyl(bm, 0.0052, -0.0535, -0.0432, (gx, gz), seg=10, axe="Y")

        # G) Pontet anguleux en croc inversé (arêtes nettes agressives)
        pts_pontet = [
            (-0.0365,  0.0145),
            (-0.0375, -0.0010),
            (-0.0405, -0.0125),  # Pointe avant en croc agressif !
            (-0.0295, -0.0170),
            (-0.0125, -0.0235),  # Angle inférieur tranchant
            (0.0040,  -0.0195),
            (0.0135,  -0.0110),
            (0.0205,   0.0020),
        ]
        bm_balayage_anguleux_yz(bm, pts_pontet, lambda t, i: hex_lame(0.0044, 0.0028), fermer=True)

    k.ajouter_partie("Corps_Carcasse", "Carcasse_Fjord", _carcasse_fjord, "FerFjord", bevel=0.0004, bevel_seg=1, lisse=False)

    def _carcasse_givre(bm):
        # A) Plaques d'armure glaciaire biseautées sur les flancs de carcasse
        for s in (1.0, -1.0):
            pts_pl = [
                (0.0090, 0.072), (0.0260, 0.071), (0.0365, 0.046),
                (0.0445, 0.031), (0.0340, 0.018), (0.0100, 0.021),
            ]
            xa, xb = (0.0162, 0.0194) if s > 0 else (-0.0194, -0.0162)
            c.bm_prisme(bm, pts_pl, xa, xb)

        # B) Rails supérieurs givrés bordant le pont supérieur (Z <= 0.0835, centre dégagé !)
        for s in (1.0, -1.0):
            r_secs = []
            for y in (0.0145, -0.0120, -0.0455):
                pts = [
                    (s * 0.0052, y, 0.0795),
                    (s * 0.0108, y, 0.0792),
                    (s * 0.0114, y, 0.0820),
                    (s * 0.0076, y, 0.0836),
                    (s * 0.0052, y, 0.0818),
                ]
                if s < 0:
                    pts = list(reversed(pts))
                r_secs.append(pts)
            c.bm_loft(bm, r_secs)

        # C) Lame-croc givrée sous la pointe avant du pontet
        pts_croc_p = [
            (-0.0390, -0.0100), (-0.0448, -0.0168), (-0.0310, -0.0198),
            (-0.0130, -0.0258), (0.0030, -0.0215), (-0.0135, -0.0210), (-0.0310, -0.0155),
        ]
        c.bm_prisme(bm, pts_croc_p, -0.0028, 0.0028)

        # D) Viseur arrière en V givré (2 lames facettées inclinées, cran V dégagé |X| < 0.0040, Z_max = 0.0965)
        for s in (1.0, -1.0):
            v_specs = [
                (0.0125, 0.0810, 0.0885, 0.0044, 0.0092),
                (0.0185, 0.0810, 0.0965, 0.0041, 0.0118),
                (0.0255, 0.0805, 0.0955, 0.0041, 0.0112),
                (0.0305, 0.0790, 0.0890, 0.0046, 0.0085),
            ]
            v_secs = []
            for (y, zb, zt, xi, xo) in v_specs:
                pts = [
                    (s * xi, y, zb),
                    (s * (xi + 0.0014), y, zt),
                    (s * (xo - 0.0018), y, zt - 0.0016),
                    (s * xo, y, zb + 0.0045),
                    (s * (xo - 0.0020), y, zb),
                ]
                if s < 0:
                    pts = list(reversed(pts))
                v_secs.append(pts)
            c.bm_loft(bm, v_secs)

        # E) Loquet de barillet losange taillé sur le flanc gauche (+X)
        pts_loq = [(0.016, 0.051), (0.022, 0.0565), (0.030, 0.051), (0.022, 0.0465)]
        c.bm_prisme(bm, pts_loq, 0.0170, 0.0212)

    k.ajouter_partie("Corps_Carcasse", "Carcasse_Givre", _carcasse_givre, "AcierGivre", bevel=0.0003, bevel_seg=1, lisse=False)

    def _carcasse_runes(bm):
        # Boulons hexagonaux nordiques en argent runique
        for s in (1.0, -1.0):
            c.bm_vis(bm, (s * 0.0195, 0.0210, 0.0410), axe="X", rayon=0.0024, prof=0.0014, seg=6)
            c.bm_vis(bm, (s * 0.0194, 0.0155, 0.0620), axe="X", rayon=0.0020, prof=0.0012, seg=6)
            c.bm_vis(bm, (s * 0.0150, -0.0075, 0.0115), axe="X", rayon=0.0019, prof=0.0012, seg=6)

    k.ajouter_partie("Corps_Carcasse", "Carcasse_Runes", _carcasse_runes, "ArgentRune", bevel=0.0, lisse=False)

    # ==================================================================
    # 3) CORPS_CANON — Canon long anguleux à nervures de glace taillée
    # ==================================================================
    def _canon_fjord(bm):
        cz = 0.0600
        # A) Corps principal octogonal long effilé vers l'avant (Y=-0.044 -> -0.235)
        secs_c = [
            sec_glace_oct(-0.0445, cz, 0.0136, 0.0185, 0.0165, 0.34, 0.34),
            sec_glace_oct(-0.0880, cz, 0.0128, 0.0182, 0.0155, 0.36, 0.36),
            sec_glace_oct(-0.1350, cz, 0.0114, 0.0176, 0.0142, 0.38, 0.38),
            sec_glace_oct(-0.1860, cz, 0.0104, 0.0162, 0.0125, 0.40, 0.40),
            sec_glace_oct(-0.2260, cz, 0.0094, 0.0142, 0.0108, 0.42, 0.42),
            sec_glace_oct(-0.2355, cz, 0.0082, 0.0116, 0.0092, 0.44, 0.44),
        ]
        c.bm_loft(bm, secs_c)

        # B) Bouche creuse véritable (anneau octogonal + tube interne)
        c.bm_anneau(bm, (0.0, -0.2325, cz), 0.0080, 0.0047, 0.0090, axe="Y", seg=12)

        # C) Sous-garde / quille anguleuse nordique (enveloppe tige d'éjection + 3 crans de proue)
        secs_sg = [
            sec_losange_glace(-0.0450, 0.0400, 0.0118, 0.0120, 0.0135, 0.50, 0.20),
            sec_losange_glace(-0.0920, 0.0410, 0.0108, 0.0115, 0.0125, 0.48, 0.18),
            sec_losange_glace(-0.1320, 0.0422, 0.0098, 0.0110, 0.0112, 0.46, 0.18),
            sec_losange_glace(-0.1750, 0.0445, 0.0086, 0.0102, 0.0095, 0.44, 0.16),
            sec_losange_glace(-0.2140, 0.0478, 0.0072, 0.0092, 0.0072, 0.42, 0.14),
            sec_losange_glace(-0.2300, 0.0505, 0.0038, 0.0068, 0.0032, 0.38, 0.10),
        ]
        c.bm_loft(bm, secs_sg)

        # D) Rail glissière dorsal en queue d'aronde (Y=-0.046..-0.212, guide Corps_Crete sous Z=0.079)
        c.bm_boite(bm, (-0.0042, -0.212, 0.0750), (0.0042, -0.046, 0.0792))

    k.ajouter_partie("Corps_Canon", "Canon_Fjord", _canon_fjord, "FerFjord", bevel=0.00035, bevel_seg=1, lisse=False)

    def _canon_nervures(bm):
        # A) Twin nervures supérieures de glace taillée en lame vers la bouche (Z <= 0.0795)
        for s in (1.0, -1.0):
            n_specs = [
                # (y, x_in, x_out, z_bas, z_haut)
                (-0.0460, 0.0055, 0.0148, 0.0685, 0.0792),
                (-0.0950, 0.0052, 0.0142, 0.0680, 0.0788),
                (-0.1450, 0.0048, 0.0132, 0.0672, 0.0780),
                (-0.1950, 0.0044, 0.0124, 0.0662, 0.0766),
                (-0.2280, 0.0042, 0.0108, 0.0645, 0.0738),
                (-0.2405, 0.0048, 0.0076, 0.0638, 0.0682),  # Pointe lame givrée dépassant la bouche !
            ]
            n_secs = []
            for (y, xi, xo, zb, zh) in n_specs:
                zm = 0.5 * (zb + zh)
                pts = [
                    (s * xi, y, zb),
                    (s * (xo - 0.0014), y, zb + 0.0015),
                    (s * xo, y, zm + 0.0012),
                    (s * (xo - 0.0024), y, zh),
                    (s * xi, y, zh - 0.0012),
                ]
                if s < 0:
                    pts = list(reversed(pts))
                n_secs.append(pts)
            c.bm_loft(bm, n_secs)

        # B) Nervure-quille glaciaire dentelée sous le canon (3 dents de glacier tournées vers l'avant)
        pts_quille = [
            (-0.048, 0.0315),
            (-0.088, 0.0285), (-0.095, 0.0325),
            (-0.128, 0.0298), (-0.136, 0.0345),
            (-0.172, 0.0332), (-0.180, 0.0382),
            (-0.220, 0.0398), (-0.237, 0.0472),  # Proue tranchante avant
            (-0.224, 0.0525), (-0.048, 0.0425),
        ]
        c.bm_prisme(bm, pts_quille, -0.0026, 0.0026)

        # C) Bossages facettés d'articulation des crocs (ancrent visuellement AxeCroc_G/D)
        for s in (1.0, -1.0):
            c.bm_cyl(bm, 0.0056, s * 0.0085, s * 0.0130, (-0.1350, 0.0640), seg=6, axe="X", r2=0.0044)

    k.ajouter_partie("Corps_Canon", "Canon_Nervures", _canon_nervures, "AcierGivre", bevel=0.00025, bevel_seg=1, lisse=False)

    def _canon_guidon(bm):
        # Socle prismatique avant + guidon lame-croc centré X=0, apex EXACT à Z = 0.0942 !
        c.bm_prisme(bm, [(-0.218, 0.0725), (-0.224, 0.0785), (-0.234, 0.0765), (-0.236, 0.0715)], -0.0034, 0.0034)
        pts_g = [
            (-0.2205, 0.0770),
            (-0.2265, 0.0908),
            (-0.2288, 0.0942),
            (-0.2312, 0.0942),
            (-0.2352, 0.0865),  # Arête avant inclinée en croc
            (-0.2335, 0.0755),
        ]
        c.bm_prisme(bm, pts_g, -0.0013, 0.0013)

    k.ajouter_partie("Corps_Canon", "Canon_Guidon", _canon_guidon, "ArgentRune", bevel=0.0002, bevel_seg=1, lisse=False)

    # ==================================================================
    # 4) CORPS_CROSSE — Crosse os-givre anguleuse + cuir arctique + pommeau griffu
    # ==================================================================
    # Profil anguleux enveloppant solidement Marqueur_Prise = (0.0, 0.0280, -0.0140)
    # (y_centre, z, rx, ry_avant, ry_arriere)
    CROSSE_FR = [
        (0.0305,  0.0170, 0.0124, 0.0148, 0.0178),
        (0.0285,  0.0020, 0.0138, 0.0160, 0.0185),
        (0.0290, -0.0140, 0.0154, 0.0175, 0.0202),  # Marqueur_Prise exactement au cœur !
        (0.0335, -0.0340, 0.0158, 0.0180, 0.0212),
        (0.0395, -0.0560, 0.0152, 0.0182, 0.0216),
        (0.0465, -0.0780, 0.0148, 0.0186, 0.0222),
        (0.0540, -0.0975, 0.0156, 0.0205, 0.0242),  # Épaulement anguleux nordique
        (0.0590, -0.1095, 0.0138, 0.0185, 0.0218),
    ]

    def _sec_crosse_oct(yc, z, rx, rya, ryr, ch=0.32):
        """Section octogonale anguleuse horizontale (plan XY à hauteur z)."""
        cx = rx * (1.0 - ch)
        cya = rya * (1.0 - ch)
        cyr = ryr * (1.0 - ch)
        return [
            (cx,  yc + ryr, z),
            (rx,  yc + cyr, z),
            (rx,  yc - cya, z),
            (cx,  yc - rya, z),
            (-cx, yc - rya, z),
            (-rx, yc - cya, z),
            (-rx, yc + cyr, z),
            (-cx, yc + ryr, z),
        ]

    def _crosse_fjord(bm):
        secs = [_sec_crosse_oct(yc, z, rx, rya, ryr, ch=0.34) for (yc, z, rx, rya, ryr) in CROSSE_FR]
        c.bm_loft(bm, secs)

    k.ajouter_partie("Corps_Crosse", "Crosse_Fjord", _crosse_fjord, "FerFjord", bevel=0.0004, bevel_seg=1, lisse=False)

    def _crosse_ivoire(bm):
        # Plaques latérales sculptées en os-bouleau givré facetté sur les 2 flancs de la crosse
        for s in (1.0, -1.0):
            secs_iv = []
            for (yc, z, rx, rya, ryr) in CROSSE_FR[1:7]:
                # Plaque biseautée épousant les facettes latérales (X vers l'extérieur)
                xi = rx - 0.0018
                xo = rx + 0.0014
                ya = yc - rya * 0.72
                yr = yc + ryr * 0.72
                ym = 0.5 * (ya + yr)
                pts = [
                    (s * xi, ya, z),
                    (s * xo, ya + 0.0038, z),
                    (s * (xo + 0.0005), ym, z),
                    (s * xo, yr - 0.0038, z),
                    (s * xi, yr, z),
                ]
                if s < 0:
                    pts = list(reversed(pts))
                secs_iv.append(pts)
            c.bm_loft(bm, secs_iv)

    k.ajouter_partie("Corps_Crosse", "Crosse_Ivoire", _crosse_ivoire, "IvoireGivre", bevel=0.00035, bevel_seg=1, lisse=False)

    def _crosse_cuir(bm):
        # 4 lanières de cuir arctique enroulées en biais autour de la zone de prise (Z=-0.008 -> -0.074)
        bandes = [
            (0.0292, -0.0110, 0.0156, 0.0178, 0.0205,  0.0022),
            (0.0328, -0.0295, 0.0160, 0.0184, 0.0214, -0.0020),
            (0.0378, -0.0490, 0.0156, 0.0185, 0.0218,  0.0022),
            (0.0438, -0.0685, 0.0152, 0.0188, 0.0222, -0.0020),
        ]
        for (yc, zc, rx, rya, ryr, pente) in bandes:
            # Ruban biseauté en légère oblique (pente sur Y)
            h = 0.0058
            s_haut = [
                (x, y, z + pente * (y - yc) / max(0.01, ryr))
                for (x, y, z) in _sec_crosse_oct(yc - 0.0012, zc + h, rx + 0.0015, rya + 0.0014, ryr + 0.0014, ch=0.30)
            ]
            s_mid = [
                (x, y, z + pente * (y - yc) / max(0.01, ryr))
                for (x, y, z) in _sec_crosse_oct(yc, zc, rx + 0.0021, rya + 0.0018, ryr + 0.0018, ch=0.30)
            ]
            s_bas = [
                (x, y, z + pente * (y - yc) / max(0.01, ryr))
                for (x, y, z) in _sec_crosse_oct(yc + 0.0012, zc - h, rx + 0.0015, rya + 0.0014, ryr + 0.0014, ch=0.30)
            ]
            c.bm_loft(bm, [s_haut, s_mid, s_bas])

    k.ajouter_partie("Corps_Crosse", "Crosse_Cuir", _crosse_cuir, "CuirArctique", bevel=0.0003, bevel_seg=1, lisse=True)

    def _crosse_pommeau(bm):
        # Collerette de pommeau nordique en acier givré + 4 griffes sertissant la pointe de cristal
        yc, z, rx, rya, ryr = CROSSE_FR[-1]
        secs_p = [
            _sec_crosse_oct(yc - 0.0025, z + 0.0105, rx + 0.0026, rya + 0.0024, ryr + 0.0028, ch=0.32),
            _sec_crosse_oct(yc + 0.0005, z + 0.0020, rx + 0.0034, rya + 0.0030, ryr + 0.0036, ch=0.32),
            _sec_crosse_oct(yc + 0.0028, z - 0.0048, rx * 0.78,   rya * 0.78,   ryr * 0.80,   ch=0.34),
        ]
        c.bm_loft(bm, secs_p)

        # 4 griffes glaciaires acérées pointant vers le bas autour de la pointe de cristal
        for ang_deg in (38.0, 142.0, -38.0, -142.0):
            a = math.radians(ang_deg)
            ux, uy = math.cos(a), math.sin(a)
            tx, ty = -uy, ux
            g_secs = []
            specs_g = [
                (z + 0.0010, 0.0135, 0.0034, 0.0028),
                (z - 0.0075, 0.0112, 0.0026, 0.0022),
                (z - 0.0145, 0.0068, 0.0010, 0.0010),
            ]
            for (zg, r_pos, wt, wr) in specs_g:
                cx_g = ux * r_pos
                cy_g = (yc + 0.0025) + uy * r_pos * 1.15
                g_secs.append([
                    (cx_g + ux * wr, cy_g + uy * wr, zg),
                    (cx_g + tx * wt, cy_g + ty * wt, zg),
                    (cx_g - ux * wr, cy_g - uy * wr, zg),
                    (cx_g - tx * wt, cy_g - ty * wt, zg),
                ])
            c.bm_loft(bm, g_secs)

    k.ajouter_partie("Corps_Crosse", "Crosse_Pommeau", _crosse_pommeau, "AcierGivre", bevel=0.00025, bevel_seg=1, lisse=False)

    # ==================================================================
    # 5) CHIEN COURONNÉ CRÊTE DRACONIQUE (modelé ABATTU, libre à -24°)
    # ==================================================================
    def _chien_givre(bm):
        # Crête draconique à 3 pointes glaciaires autour d'AxeChien = (0.0, 0.0210, 0.0410)
        pts_ch = [
            (0.0145, 0.0365),
            (0.0092, 0.0525),
            (0.0086, 0.0612),  # Nez percuteur abattu
            (0.0140, 0.0680),
            (0.0185, 0.0755),  # 1re corne avant
            (0.0222, 0.0715),
            (0.0285, 0.0815),  # 2e pointe centrale
            (0.0320, 0.0772),
            (0.0420, 0.0835),  # 3e pointe arrière draconique (Z <= 0.084 -> zéro gêne ADS !)
            (0.0385, 0.0740),
            (0.0310, 0.0645),
            (0.0292, 0.0495),
            (0.0265, 0.0375),
        ]
        c.bm_prisme(bm, pts_ch, -0.0036, 0.0036)
        ax = c.REF["AxeChien"]
        c.bm_cyl(bm, 0.0052, -0.0040, 0.0040, (ax.y, ax.z), seg=8, axe="X")

    k.ajouter_partie("Chien", "Chien_Givre", _chien_givre, "AcierGivre", bevel=0.0003, bevel_seg=1, lisse=False)

    def _chien_fjord(bm):
        # Nervure fjord facettée renforçant les flancs du chien
        pts_nerv = [
            (0.0155, 0.0510), (0.0245, 0.0665), (0.0345, 0.0755),
            (0.0315, 0.0700), (0.0235, 0.0575),
        ]
        c.bm_prisme(bm, pts_nerv, -0.0041, 0.0041)

    k.ajouter_partie("Chien", "Chien_Fjord", _chien_fjord, "FerFjord", bevel=0.0002, bevel_seg=1, lisse=False)

    # ==================================================================
    # 6) DÉTENTE EN GRIFFE GIVRÉE (autour d'AxeDetente)
    # ==================================================================
    def _detente(bm):
        pts_d = [
            (-0.0075,  0.0135),
            (-0.0082,  0.0050),
            (-0.0110, -0.0025),
            (-0.0168, -0.0115),  # Griffe anguleuse vers l'avant
            (-0.0138, -0.0142),
            (-0.0085, -0.0068),
            (-0.0048,  0.0020),
            (-0.0036,  0.0135),
        ]
        c.bm_prisme(bm, pts_d, -0.0024, 0.0024)
        ad = c.REF["AxeDetente"]
        c.bm_cyl(bm, 0.0034, -0.0032, 0.0032, (ad.y, ad.z), seg=8, axe="X")

    k.ajouter_partie("Detente", "Detente_Givre", _detente, "AcierGivre", bevel=0.00025, bevel_seg=1, lisse=False)

    # ==================================================================
    # 7) BARILLET 'GLACIAL' (12 facettes + 6 crêtes) + CARTOUCHES + GRUE + LUEUR
    # ==================================================================
    centre_bar = c.REF["Centre"]
    k.construire_barillet_complet(
        centre=(centre_bar.x, centre_bar.y, centre_bar.z),
        r_cyl=0.0215,
        longueur=0.0460,
        mat_corps="FerFjord",
        mat_detail="AcierGivre",
        mat_douille="ArgentRune",
        mat_ogive="AcierGivre",
        mat_lueur=None,    # Veines cryo affleurantes taillées sur mesure ci-dessous !
        style="glacial",
        segments_ext=12,
        y_tige_av=-0.125,
    )

    # 6 fines arêtes biseautées en acier givré sur les 6 crêtes du barillet 'glacial'
    def _barillet_cretes_givre(bm):
        cx, cy, cz = centre_bar.x, centre_bar.y, centre_bar.z
        for idx in range(6):
            ang = math.radians(90.0 - 60.0 * idx + 30.0)
            px = cx + 0.0212 * math.cos(ang)
            pz = cz + 0.0212 * math.sin(ang)
            M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0008, -0.0145, -0.0009), (0.0014, 0.0145, 0.0009), xform=M)

    k.ajouter_partie("Barillet", "Barillet_Cretes_Givre", _barillet_cretes_givre, "AcierGivre", bevel=0.0002, bevel_seg=1, lisse=False)

    # Barillet_Lueur : 6 fines lignes cryo taillées en losange, parfaitement affleurantes dans les facettes
    def _barillet_lueur_cryo(bm):
        cx, cy, cz = centre_bar.x, centre_bar.y, centre_bar.z
        # Distance facette plane (seg=12, r=0.95*0.0215, cos 15°) = 0.01973 -> centré à 0.0200 (zéro flottement !)
        for idx in range(6):
            ang = math.radians(90.0 - 60.0 * idx)
            ca, sa = math.cos(ang), math.sin(ang)
            u_rad = Vector((ca, 0.0, sa))
            u_tan = Vector((-sa, 0.0, ca))
            # Fine veine effilée aux extrémités le long de la facette
            pts_v = [
                (-0.0155, 0.0196, 0.0004),
                (-0.0105, 0.0203, 0.0009),
                ( 0.0105, 0.0203, 0.0009),
                ( 0.0155, 0.0196, 0.0004),
            ]
            v_secs = []
            for (dy, r_out, w) in pts_v:
                c_pt = Vector((cx, cy + dy, cz))
                sec = [
                    c_pt + u_rad * 0.0193 - u_tan * w,
                    c_pt + u_rad * r_out,
                    c_pt + u_rad * 0.0193 + u_tan * w,
                    c_pt + u_rad * 0.0189,
                ]
                v_secs.append([(p.x, p.y, p.z) for p in sec])
            c.bm_loft(bm, v_secs)

    k.ajouter_partie("Barillet_Lueur", "Barillet_Lueur_Cryo", _barillet_lueur_cryo, "GivreCryo", bevel=0.0, lisse=False)

    # ==================================================================
    # 8) PIÈCES ARTICULÉES DÉDIÉES : CORPS_CROC_G/D, CORPS_CRETE, CORPS_GIVRE_LUEUR
    # ==================================================================
    axe_croc_g = Vector(( 0.0110, -0.1350, 0.0640))
    axe_croc_d = Vector((-0.0110, -0.1350, 0.0640))
    axe_crete  = Vector(( 0.0000, -0.1150, 0.0830))
    k.marqueur("AxeCroc_G", axe_croc_g)
    k.marqueur("AxeCroc_D", axe_croc_d)
    k.marqueur("AxeCrete",  axe_crete)

    def _construire_croc(nom_groupe, signe):
        """Construit un croc-aileron glaciaire effilé sur le flanc avant du canon (sous Z=0.077 << 0.0942)."""
        def _croc_lame(bm):
            # Lame-croc principale facettée pivotant autour de (signe*0.011, -0.135, 0.064)
            # S'étend de Y=-0.123 jusqu'à une pointe acérée à Y=-0.214, Z_max = 0.0755 !
            specs = [
                # (y, x_in, x_mid, x_out, z_bas, z_mid, z_haut)
                (-0.1235, 0.0108, 0.0132, 0.0148, 0.0580, 0.0640, 0.0695),
                (-0.1350, 0.0104, 0.0155, 0.0184, 0.0545, 0.0640, 0.0735),
                (-0.1560, 0.0110, 0.0176, 0.0216, 0.0510, 0.0635, 0.0755),
                (-0.1780, 0.0118, 0.0182, 0.0222, 0.0535, 0.0628, 0.0730),
                (-0.1990, 0.0135, 0.0178, 0.0208, 0.0575, 0.0622, 0.0685),
                (-0.2150, 0.0172, 0.0186, 0.0196, 0.0612, 0.0620, 0.0630),  # Pointe rasoir du croc !
            ]
            secs = []
            for (y, xi, xm, xo, zb, zm, zh) in specs:
                pts = [
                    (signe * xi, y, zb),
                    (signe * xm, y, zb - 0.0010),
                    (signe * xo, y, zm),
                    (signe * xm, y, zh),
                    (signe * xi, y, zh - 0.0018),
                ]
                if signe < 0:
                    pts = list(reversed(pts))
                secs.append(pts)
            c.bm_loft(bm, secs)

            # Barbillon glaciaire inférieur effilé (double croc draconique, Z >= 0.045)
            b_specs = [
                (-0.1400, 0.0115, 0.0155, 0.0565, 0.0515),
                (-0.1580, 0.0128, 0.0188, 0.0545, 0.0470),
                (-0.1760, 0.0155, 0.0185, 0.0515, 0.0468),
                (-0.1865, 0.0174, 0.0182, 0.0488, 0.0480),
            ]
            b_secs = []
            for (y, xi, xo, zh, zb) in b_specs:
                xm = 0.5 * (xi + xo)
                zm = 0.5 * (zh + zb)
                pts = [
                    (signe * xi, y, zb),
                    (signe * xo, y, zm),
                    (signe * xm, y, zh),
                    (signe * xi, y, zh),
                ]
                if signe < 0:
                    pts = list(reversed(pts))
                b_secs.append(pts)
            c.bm_loft(bm, b_secs)

        def _croc_socle(bm):
            # Charnière fjord facettée encerclant exactement l'axe du croc
            c.bm_cyl(bm, 0.0046, signe * 0.0102, signe * 0.0156, (-0.1350, 0.0640), seg=6, axe="X", r2=0.0038)
            # Nervure interne sombre le long du croc
            xa, xb = (0.0104, 0.0128) if signe > 0 else (-0.0128, -0.0104)
            c.bm_prisme(bm, [(-0.132, 0.059), (-0.176, 0.058), (-0.188, 0.063), (-0.136, 0.068)], xa, xb)

        k.ajouter_partie(nom_groupe, nom_groupe + "_Lame",  _croc_lame,  "AcierGivre", bevel=0.00025, bevel_seg=1, lisse=False)
        k.ajouter_partie(nom_groupe, nom_groupe + "_Socle", _croc_socle, "FerFjord",   bevel=0.0002,  bevel_seg=1, lisse=False)

    _construire_croc("Corps_Croc_G",  1.0)
    _construire_croc("Corps_Croc_D", -1.0)

    # Corps_Crete : fine crête dorsale givrée facettée coulissant vers l'arrière (STRICTEMENT sous Z = 0.091 !)
    def _crete_givre(bm):
        # 4 écailles-dents dorsales draconiques effilées vers l'arrière (Z_max = 0.0888 < 0.091 << 0.0942!)
        ec_specs = [
            # (y_av, y_pic, y_ar, z_base, z_pic)
            (-0.186, -0.168, -0.160, 0.0795, 0.0868),
            (-0.162, -0.142, -0.134, 0.0798, 0.0882),
            (-0.136, -0.114, -0.105, 0.0800, 0.0888),  # Pic central au-dessus d'AxeCrete
            (-0.108, -0.085, -0.076, 0.0800, 0.0882),
        ]
        for (ya, yp, yr, zb, zp) in ec_specs:
            # Prisme losange biseauté en 3 sections (avant fin -> crête -> arrière)
            secs_e = [
                [
                    ( 0.0008, ya, zb),
                    ( 0.0018, ya, zb + 0.0010),
                    ( 0.0000, ya, zb + 0.0022),
                    (-0.0018, ya, zb + 0.0010),
                    (-0.0008, ya, zb),
                ],
                [
                    ( 0.0026, yp, zb),
                    ( 0.0034, yp, zb + 0.0032),
                    ( 0.0000, yp, zp),
                    (-0.0034, yp, zb + 0.0032),
                    (-0.0026, yp, zb),
                ],
                [
                    ( 0.0016, yr, zb),
                    ( 0.0022, yr, zb + 0.0020),
                    ( 0.0000, yr, zb + 0.0046),
                    (-0.0022, yr, zb + 0.0020),
                    (-0.0016, yr, zb),
                ],
            ]
            c.bm_loft(bm, secs_e)

    def _crete_rail(bm):
        # Semelle glissière sombre reliant les 4 écailles (Y=-0.188..-0.075, Z=0.0785..0.0812)
        secs_r = [
            sec_losange_glace(-0.188, 0.0796, 0.0038, 0.0018, 0.0012, 0.55, 0.70),
            sec_losange_glace(-0.130, 0.0798, 0.0044, 0.0020, 0.0013, 0.55, 0.70),
            sec_losange_glace(-0.075, 0.0798, 0.0040, 0.0018, 0.0013, 0.55, 0.70),
        ]
        c.bm_loft(bm, secs_r)

    k.ajouter_partie("Corps_Crete", "Crete_Givre", _crete_givre, "AcierGivre", bevel=0.0002, bevel_seg=1, lisse=False)
    k.ajouter_partie("Corps_Crete", "Crete_Rail",  _crete_rail,  "FerFjord",   bevel=0.0002, bevel_seg=1, lisse=False)

    # Corps_Givre_Lueur : fines veines cryo sous les crocs & la crête + pointe cristal au pommeau + point ADS
    def _givre_lueur(bm):
        # 1) Deux fines veines cryo encastrées sous les crocs sur les flancs du canon (révélées à l'ouverture !)
        for s in (1.0, -1.0):
            v_secs = []
            for (y, rx, rz) in [(-0.132, 0.0007, 0.0008), (-0.158, 0.0012, 0.0016), (-0.188, 0.0010, 0.0013), (-0.204, 0.0005, 0.0006)]:
                xc = s * 0.0110
                zc = 0.0608
                pts = [
                    (xc - s * 0.0006, y, zc - rz),
                    (xc + s * rx,     y, zc),
                    (xc - s * 0.0006, y, zc + rz),
                    (xc - s * 0.0012, y, zc),
                ]
                if s < 0:
                    pts = list(reversed(pts))
                v_secs.append(pts)
            c.bm_loft(bm, v_secs)

        # 2) Fine veine cryo dorsale dissimulée dans le rail sous Corps_Crete (Z=0.0785..0.0802)
        d_secs = [
            sec_losange_glace(-0.078, 0.0793, 0.0018, 0.0009, 0.0006, 0.25, 0.50),
            sec_losange_glace(-0.130, 0.0793, 0.0022, 0.0011, 0.0007, 0.25, 0.50),
            sec_losange_glace(-0.182, 0.0792, 0.0016, 0.0008, 0.0006, 0.25, 0.50),
        ]
        c.bm_loft(bm, d_secs)

        # 3) Pointe de cristal glaciaire taillée au pommeau de la crosse (Z = -0.109 -> -0.130)
        yc_p = 0.0620
        z_top = -0.1090
        z_mid = -0.1165
        z_tip = -0.1295
        v_top = bm.verts.new(Vector((0.0, yc_p - 0.001, z_top)))
        v_tip = bm.verts.new(Vector((0.0, yc_p + 0.0045, z_tip)))
        ring = []
        for idx in range(6):
            ang = math.radians(30.0 + 60.0 * idx)
            ring.append(bm.verts.new(Vector((
                0.0078 * math.cos(ang),
                yc_p + 0.0098 * math.sin(ang),
                z_mid + 0.0012 * math.sin(ang),
            ))))
        for idx in range(6):
            jn = (idx + 1) % 6
            bm.faces.new((v_top, ring[idx], ring[jn]))
            bm.faces.new((v_tip, ring[jn], ring[idx]))

    k.ajouter_partie("Corps_Givre_Lueur", "Givre_Lueur_Veines", _givre_lueur, "GivreCryo", bevel=0.0, lisse=False)

    # ==================================================================
    # 9) REPÈRES OBLIGATOIRES & EXÉCUTION DU PIPELINE
    # ==================================================================
    k.poser_marqueurs_base(
        bout=Vector((0.0, -0.2350, 0.0600)),
        centre=c.REF["Centre"],
        visee=c.REF["Visee"],
        axe_chien=c.REF["AxeChien"],
        axe_det=c.REF["AxeDetente"],
        axe_grue=c.REF["AxeGrue"],
    )

    fiche = dict(
        corps=(172, 202, 230),
        mat_corps="Metal",
        crosse=(194, 208, 222),
        mat_crosse="Slate",
        detail=(66, 92, 132),
        accent=(92, 208, 255),
        lueur_rgb=(92, 208, 255),
        extra={
            "titre": "Croc Boréal",
            "silhouette": "Lame givrée anguleuse + crocs latéraux pivotants + crête dorsale coulissante + pommeau cristal",
            "piecesArticulees": ["Corps_Croc_G", "Corps_Croc_D", "Corps_Crete", "Corps_Givre_Lueur", "Barillet_Lueur"],
        },
    )
    return k.executer_pipeline(fiche)


if __name__ == "__main__":
    construire_frostwyrm()
