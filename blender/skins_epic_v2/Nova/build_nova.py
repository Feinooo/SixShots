# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : NOVA — « Prisme Solaire »
Rétro-Futuriste Aérospatial & Anneaux Orbitaux.

Silhouette 100 % originale :
  - Carcasse et canon en goutte d'eau aérospatiale ultra-fluide (lofts courbes continus, zéro angle boîte)
  - Canon profilé fendu s'ouvrant à l'avant en couronne magnétique ajourée à 4 pétales
  - Double anneau prismatique orbital contrarotatif (Corps_Orbite_1 / Corps_Orbite_2) autour d'AxeOrbite
  - Crosse courbe monolithique organique façon navette spatiale avec épine dorsale platine et grip velours indigo
  - Pontet en larme fluide, chien profilé platine abattu, détente courbe platine
  - Barillet orbital lisse ('stealth') à bagues platine et fines bagues lumineuses supernova
  - Ligne de mire ADS Z=0.0942 parfaitement dégagée (tout sous Z=0.088 entre Y=+0.01 et Y=-0.215)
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


# ------------------------------------------------------------------ AIDES SCULPTURALES AÉROSPATIALES
def sec_goutte(y, cz, rx, rz_haut, rz_bas, pince_haut=0.72, pince_bas=0.86, seg=18):
    """Section transversale fluide en goutte d'eau aérospatiale (plan XZ à y donné)."""
    pts = []
    for k in range(seg):
        a = 2.0 * math.pi * k / seg
        ca, sa = math.cos(a), math.sin(a)
        if sa >= 0.0:
            # Dôme supérieur profilé en goutte
            sx = rx * (1.0 - (1.0 - pince_haut) * (sa ** 1.7))
            z = cz + rz_haut * sa
        else:
            # Ventre inférieur fluide
            sx = rx * (1.0 - (1.0 - pince_bas) * ((-sa) ** 1.6))
            z = cz + rz_bas * sa
        pts.append((sx * ca, y, z))
    return pts


def sec_arche(y, z_bas, z_haut, rx_bas, rx_haut, creux_top=0.0, seg=14):
    """Section d'arche dorsale lisse avec léger sillon optique optionnel au sommet."""
    pts = []
    # Arc supérieur de +X vers -X
    n_top = seg // 2
    for i in range(n_top + 1):
        t = i / n_top  # 0 (+X) -> 1 (-X)
        ang = math.pi * t
        ca = math.cos(ang)
        sa = math.sin(ang)
        x = (rx_haut + (rx_bas - rx_haut) * (1.0 - sa) * 0.5) * ca
        dip = creux_top * (sa ** 3.0)
        z = z_bas + (z_haut - z_bas) * (0.35 + 0.65 * sa) - dip
        pts.append((x, y, z))
    # Retour inférieur lisse de -X vers +X
    n_bot = seg - n_top
    for i in range(1, n_bot):
        t = i / n_bot
        x = -rx_bas * (1.0 - 2.0 * t)
        z = z_bas + 0.0006 * math.sin(math.pi * t)
        pts.append((x, y, z))
    return pts


def bm_balayage_yz(bm, pts_yz, profils_fn, fermer=True):
    """Balaye un profil 2D (x_local, n_local) sans torsion le long d'une courbe dans le plan YZ.
    Garantit 0 vrille même sur les boucles verticales (pontet en larme, épine dorsale, pétales).
    """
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
            dy, dz = pts_yz[i + 1][0] - pts_yz[i - 1][0], pts_yz[i + 1][1] - pts_yz[i - 1][1]
        L = math.hypot(dy, dz)
        if L < 1e-8:
            ny, nz = 0.0, 1.0
        else:
            ny, nz = -dz / L, dy / L
        t = i / max(1, n - 1)
        sec = []
        for lx, ln in profils_fn(t, i):
            sec.append((lx, py + ny * ln, pz + nz * ln))
        sections.append(sec)
    return c.bm_loft(bm, sections, fermer_debut=fermer, fermer_fin=fermer)


def ovale_2d(rx, rn, seg=10):
    return [(rx * math.cos(2 * math.pi * k / seg), rn * math.sin(2 * math.pi * k / seg)) for k in range(seg)]


def bm_anneau_orbital(bm, centre, r_int, r_ext_fn, ep_ext, ep_int, seg=36, rot=0.0):
    """Anneau orbital profilé biseauté à rayon externe modulé (prisme tri-lobé aérospatial)."""
    cx, cy, cz = centre
    # 6 anneaux de section : intérieur-av, ext-chanf-av, ext-milieu-av/ar, ext-chanf-ar, intérieur-ar
    he = ep_ext * 0.5
    hi = ep_int * 0.5
    boucles = []
    for k in range(seg):
        ang = rot + 2.0 * math.pi * k / seg
        ca, sa = math.cos(ang), math.sin(ang)
        re = r_ext_fn(ang)
        rm = r_int + (re - r_int) * 0.72
        prof = [
            (r_int, -hi),
            (rm, -he),
            (re, -he * 0.42),
            (re, he * 0.42),
            (rm, he),
            (r_int, hi),
        ]
        boucles.append([(cx + r * ca, cy + dy, cz + r * sa) for (r, dy) in prof])
    # Crée les sommets et relie en tore fermé
    rings = [[bm.verts.new(Vector(p)) for p in b] for b in boucles]
    m = len(rings[0])
    for k in range(seg):
        kn = (k + 1) % seg
        a, b = rings[k], rings[kn]
        for i in range(m):
            j = (i + 1) % m
            try:
                bm.faces.new((a[i], b[i], b[j], a[j]))
            except ValueError:
                pass
    return [v for r in rings for v in r]


# ------------------------------------------------------------------ CONSTRUCTION COMPLÈTE : NOVA
def construire_nova():
    k = c.ConstructeurEpic("Nova")

    # 1) Palette PBR contrastée (métaux >= 68/255, rugosité >= 0.34, velours non-métal)
    k.mat("VioletAero", c.mat_metal_brosse(
        "Nova_VioletAero", (112, 76, 168), (158, 120, 218),
        metal=0.86, rugo=0.36, echelle_grain=210.0, force_bump=0.05
    ))
    k.mat("Platine", c.mat_metal_brosse(
        "Nova_Platine", (216, 222, 234), (244, 248, 255),
        metal=0.90, rugo=0.34, echelle_grain=240.0, force_bump=0.04
    ))
    k.mat("IndigoSombre", c.mat_metal_brosse(
        "Nova_IndigoSombre", (76, 68, 112), (116, 106, 162),
        metal=0.80, rugo=0.40, echelle_grain=170.0, force_bump=0.06
    ))
    k.mat("VeloursIndigo", c.mat_grip(
        "Nova_VeloursIndigo", (58, 48, 96), (38, 30, 68),
        rugo=0.72, echelle=165.0, force_bump=0.15
    ))
    k.mat("LaitonSolaire", c.mat_metal_brosse(
        "Nova_LaitonSolaire", (226, 188, 118), (248, 222, 166),
        metal=0.90, rugo=0.36, echelle_grain=220.0, force_bump=0.04
    ))
    k.mat("Supernova", c.mat_lueur("Nova_Supernova", (255, 76, 224), force=3.8))

    # ==================================================================
    # 2) CORPS_CARCASSE — Fuselage goutte d'eau + pontet larme + viseur U
    # ==================================================================
    def _carcasse_corps(bm):
        # A) Ventre/boîtier arrière fluide derrière le barillet (Y=+0.0068 -> +0.048, Z sous le chien)
        secs_ar = [
            sec_goutte(0.0068, 0.025, 0.0155, 0.019, 0.018, 0.78, 0.72, seg=12),
            sec_goutte(0.0165, 0.026, 0.0168, 0.021, 0.019, 0.80, 0.74, seg=12),
            sec_goutte(0.0290, 0.024, 0.0154, 0.017, 0.019, 0.76, 0.72, seg=12),
            sec_goutte(0.0420, 0.022, 0.0128, 0.011, 0.015, 0.72, 0.70, seg=12),
            sec_goutte(0.0550, 0.026, 0.0058, 0.0048, 0.0052, 0.65, 0.65, seg=12),
        ]
        c.bm_loft(bm, secs_ar)

        # B) Joues aérodynamiques encadrant le bouclier arrière et la fente du chien (|X| >= 0.0048)
        for signe in (1.0, -1.0):
            # Profil latéral fluide en goutte qui remonte jusqu'au pont supérieur (Z=0.081)
            # et s'effile en arrière sans jamais gêner le chien armé (-24°)
            j_secs = []
            specs = [
                # (y, z_bot, z_top, x_in, x_out)
                (0.0068, 0.022, 0.079, 0.0048, 0.0188),
                (0.0145, 0.024, 0.0825, 0.0048, 0.0190),
                (0.0245, 0.026, 0.080, 0.0048, 0.0166),
                (0.0355, 0.026, 0.056, 0.0048, 0.0130),
                (0.0445, 0.025, 0.039, 0.0048, 0.0100),
            ]
            for (y, zb, zt, xi, xo) in specs:
                zm = 0.5 * (zb + zt)
                rz = 0.5 * (zt - zb)
                xm = 0.5 * (xi + xo)
                rx = 0.5 * (xo - xi)
                sec = []
                for idx in range(8):
                    a = 2.0 * math.pi * idx / 8
                    ca, sa = math.cos(a), math.sin(a)
                    # Face interne plate (contre fente chien), face externe bombée aérodynamique
                    if ca * signe < 0:
                        px = signe * (xi + 0.0005 * (1.0 - abs(sa)))
                    else:
                        px = signe * (xm + rx * (0.25 + 0.75 * abs(ca)))
                    pz = zm + rz * sa
                    sec.append((px, y, pz))
                if signe < 0:
                    sec = list(reversed(sec))
                j_secs.append(sec)
            c.bm_loft(bm, j_secs)

        # C) Arche supérieure (top strap) ultra-fluide au-dessus du barillet (Z_bas >= 0.0725)
        secs_top = [
            sec_arche(0.0160, 0.0735, 0.0846, 0.0145, 0.0115, creux_top=0.0014, seg=12),
            sec_arche(-0.0020, 0.0728, 0.0840, 0.0128, 0.0102, creux_top=0.0014, seg=12),
            sec_arche(-0.0260, 0.0726, 0.0835, 0.0122, 0.0098, creux_top=0.0014, seg=12),
            sec_arche(-0.0475, 0.0720, 0.0836, 0.0135, 0.0104, creux_top=0.0012, seg=12),
        ]
        c.bm_loft(bm, secs_top)

        # D) Berceau inférieur sous le barillet (dégage le basculement vers +X autour d'AxeGrue)
        secs_inf = [
            sec_goutte(0.0120, 0.0135, 0.0120, 0.0080, 0.0072, 0.82, 0.70, seg=10),
            sec_goutte(-0.0150, 0.0138, 0.0104, 0.0075, 0.0067, 0.80, 0.70, seg=10),
            sec_goutte(-0.0438, 0.0168, 0.0112, 0.0082, 0.0072, 0.82, 0.72, seg=10),
            sec_goutte(-0.0550, 0.0260, 0.0120, 0.0115, 0.0090, 0.82, 0.74, seg=10),
        ]
        c.bm_loft(bm, secs_inf)

        # E) Épaule avant de carcasse (jonction fluide vers le canon, devant Y=-0.0438)
        secs_av = [
            sec_goutte(-0.0438, 0.0565, 0.0142, 0.0265, 0.0340, 0.72, 0.68, seg=12),
            sec_goutte(-0.0510, 0.0572, 0.0148, 0.0268, 0.0305, 0.70, 0.70, seg=12),
            sec_goutte(-0.0580, 0.0578, 0.0146, 0.0262, 0.0270, 0.68, 0.74, seg=12),
        ]
        c.bm_loft(bm, secs_av)

        # F) Pontet en larme fluide (balayage YZ sans torsion)
        pts_pontet = [
            (-0.0370, 0.0135),
            (-0.0372, 0.0020),
            (-0.0330, -0.0095),
            (-0.0235, -0.0185),
            (-0.0115, -0.0220),
            (0.0010, -0.0195),
            (0.0115, -0.0125),
            (0.0205, 0.0025),
        ]
        bm_balayage_yz(
            bm, pts_pontet,
            lambda t, i: ovale_2d(0.0046 - 0.0010 * math.sin(math.pi * t), 0.0026 + 0.0006 * math.sin(math.pi * t), seg=8),
            fermer=True
        )

    k.ajouter_partie("Corps_Carcasse", "Carcasse_Coque", _carcasse_corps, "VioletAero", bevel=0.0005, bevel_seg=1, bevel_angle=48.0)

    def _carcasse_platine(bm):
        # A) Épine dorsale platine sur l'arche supérieure (sillon central dégagé Z <= 0.0856)
        for signe in (1.0, -1.0):
            pts = [
                (0.014, 0.0846), (0.000, 0.0842), (-0.0185, 0.0836),
                (-0.038, 0.0835), (-0.048, 0.0838),
            ]
            secs = []
            for (y, z) in pts:
                xc = signe * 0.0052
                secs.append([
                    (xc - signe * 0.0016, y, z - 0.0010),
                    (xc + signe * 0.0020, y, z - 0.0008),
                    (xc + signe * 0.0016, y, z + 0.0016),
                    (xc - signe * 0.0012, y, z + 0.0012),
                ][::int(signe)])
            c.bm_loft(bm, secs)

        # B) Oreilles de visée arrière en goutte (cran U parfaitement dégagé |X| < 0.0040, Z_max = 0.0962)
        for signe in (1.0, -1.0):
            v_secs = []
            # 4 sections d'avant vers l'arrière pour un profil aérodynamique effilé
            v_specs = [
                (0.0110, 0.0835, 0.0890, 0.0042, 0.0085),
                (0.0175, 0.0835, 0.0956, 0.0041, 0.0106),
                (0.0240, 0.0830, 0.0962, 0.0041, 0.0102),
                (0.0295, 0.0815, 0.0915, 0.0044, 0.0082),
            ]
            for (y, zb, zt, xi, xo) in v_specs:
                zm = 0.5 * (zb + zt)
                rz = 0.5 * (zt - zb)
                pts = [
                    (signe * xi, y, zb),
                    (signe * (xi + 0.0008), y, zt),
                    (signe * (xo - 0.0012), y, zt - 0.0012),
                    (signe * xo, y, zm),
                    (signe * (xo - 0.0014), y, zb),
                ]
                if signe < 0:
                    pts = list(reversed(pts))
                v_secs.append(pts)
            c.bm_loft(bm, v_secs)

        # C) Rubans aérodynamiques platine sur les flancs de carcasse (swoosh fluide)
        for signe in (1.0, -1.0):
            r_pts = [
                (0.0085, 0.064), (0.0170, 0.056), (0.0260, 0.044),
                (0.0350, 0.032), (0.0460, 0.027), (0.0535, 0.028),
            ]
            r_secs = []
            for idx, (y, z) in enumerate(r_pts):
                t = idx / (len(r_pts) - 1)
                x_base = signe * (0.0178 - 0.0095 * t)
                h = 0.0024 * (1.0 - 0.35 * t)
                ep = 0.0016
                pts = [
                    (x_base - signe * 0.0012, y, z - h),
                    (x_base + signe * ep, y, z - h * 0.5),
                    (x_base + signe * ep, y, z + h * 0.5),
                    (x_base - signe * 0.0012, y, z + h),
                ]
                if signe < 0:
                    pts = list(reversed(pts))
                r_secs.append(pts)
            c.bm_loft(bm, r_secs)

        # D) Lèvre inférieure platine du pontet en larme
        pts_trim = [
            (-0.0355, -0.0085), (-0.0265, -0.0188),
            (-0.0135, -0.0232), (-0.0005, -0.0216), (0.0095, -0.0155),
        ]
        bm_balayage_yz(bm, pts_trim, lambda t, i: ovale_2d(0.0028, 0.0015, seg=8), fermer=True)

        # E) Loquet de barillet elliptique profilé sur le flanc gauche (+X)
        c.bm_cyl(bm, 0.0046, 0.0155, 0.0195, (0.0205, 0.0510), seg=12, axe="X", r2=0.0036)

    k.ajouter_partie("Corps_Carcasse", "Carcasse_Platine", _carcasse_platine, "Platine", bevel=0.0003, bevel_seg=1)

    def _carcasse_meca(bm):
        # Bouclier recul sombre derrière le barillet (ferme proprement la cavité de percussion)
        c.bm_cyl(bm, 0.0165, 0.0055, 0.0095, (0.0, 0.0465), seg=16, axe="Y")
        # Logement de grue devant la fenêtre du barillet (strictement devant Y=-0.0415)
        gx, gz = c.REF["AxeGrue"].x, c.REF["AxeGrue"].z
        c.bm_cyl(bm, 0.0052, -0.0535, -0.0432, (gx, gz), seg=12, axe="Y")

    k.ajouter_partie("Corps_Carcasse", "Carcasse_Meca", _carcasse_meca, "IndigoSombre", bevel=0.0003, bevel_seg=1)

    def _carcasse_vis(bm):
        # Micro-axes et vis aérospatiales en laiton solaire
        for s in (1.0, -1.0):
            c.bm_vis(bm, (s * 0.0162, 0.0210, 0.0410), axe="X", rayon=0.0022, prof=0.0014, seg=8)
            c.bm_vis(bm, (s * 0.0148, 0.0110, 0.0245), axe="X", rayon=0.0018, prof=0.0012, seg=8)
            c.bm_vis(bm, (s * 0.0130, -0.0075, 0.0115), axe="X", rayon=0.0018, prof=0.0012, seg=8)

    k.ajouter_partie("Corps_Carcasse", "Carcasse_Vis", _carcasse_vis, "LaitonSolaire", bevel=0.0, lisse=False)

    # ==================================================================
    # 3) CORPS_CANON — Goutte fluide + gorge orbitale + couronne magnétique fendue
    # ==================================================================
    def _canon_coque(bm):
        # A) Carénage arrière en goutte d'eau (Y=-0.044 -> -0.118) enveloppant canon + sous-garde
        secs_ar = [
            sec_goutte(-0.0445, 0.0575, 0.0148, 0.0258, 0.0275, 0.68, 0.72, seg=14),
            sec_goutte(-0.0680, 0.0582, 0.0150, 0.0252, 0.0260, 0.66, 0.74, seg=14),
            sec_goutte(-0.0950, 0.0592, 0.0132, 0.0215, 0.0208, 0.67, 0.74, seg=14),
            sec_goutte(-0.1185, 0.0600, 0.0092, 0.0118, 0.0112, 0.74, 0.76, seg=14),
        ]
        c.bm_loft(bm, secs_ar)

        # B) 4 Pétales courbes de la couronne magnétique ajourée (Y=-0.172 -> -0.236)
        # Disposés à ±38° et ±142° autour de l'axe (0, y, 0.060) : fentes horizontale & verticale ouvertes !
        cz = 0.0600
        for ang_deg in (38.0, 142.0, -38.0, -142.0):
            ang = math.radians(ang_deg)
            u_rad = Vector((math.cos(ang), 0.0, math.sin(ang)))
            u_tan = Vector((-math.sin(ang), 0.0, math.cos(ang)))
            # Profil courbe en goutte qui s'ouvre puis se referme vers la bouche
            p_specs = [
                # (y, r_in, r_out, demi_larg)
                (-0.1710, 0.0074, 0.0108, 0.0038),
                (-0.1880, 0.0088, 0.0152, 0.0054),
                (-0.2120, 0.0090, 0.0154, 0.0052),
                (-0.2310, 0.0078, 0.0118, 0.0034),
                (-0.2368, 0.0075, 0.0088, 0.0014),
            ]
            p_secs = []
            for (y, ri, ro, w) in p_specs:
                rm = 0.5 * (ri + ro)
                c_pt = Vector((0.0, y, cz))
                pts = [
                    c_pt + u_rad * ri - u_tan * (w * 0.72),
                    c_pt + u_rad * rm - u_tan * w,
                    c_pt + u_rad * ro - u_tan * (w * 0.52),
                    c_pt + u_rad * (ro + 0.0008),
                    c_pt + u_rad * ro + u_tan * (w * 0.52),
                    c_pt + u_rad * rm + u_tan * w,
                    c_pt + u_rad * ri + u_tan * (w * 0.72),
                ]
                p_secs.append([(p.x, p.y, p.z) for p in pts])
            c.bm_loft(bm, p_secs)

    k.ajouter_partie("Corps_Canon", "Canon_Coque", _canon_coque, "VioletAero", bevel=0.0004, bevel_seg=1, bevel_angle=48.0)

    def _canon_ame(bm):
        # Âme cylindrique centrale traversant la gorge orbitale (rayon <= 0.0086 -> grand jour dans les anneaux !)
        cz = 0.0600
        c.bm_cyl(bm, 0.0084, -0.174, -0.044, (0.0, cz), seg=16, axe="Y", r2=0.0074)
        # Tube de bouche aminci s'avançant au cœur de la couronne magnétique
        c.bm_cyl(bm, 0.0076, -0.222, -0.172, (0.0, cz), seg=16, axe="Y", r2=0.0072)
        # Bouche réelle creusée (anneau de sortie + fond sombre)
        c.bm_anneau(bm, (0.0, -0.2275, cz), 0.0075, 0.0046, 0.0110, axe="Y", seg=16)
        # Colliers d'ancrage sombre de part et d'autre de la zone orbitale
        c.bm_anneau(bm, (0.0, -0.1185, cz), 0.0102, 0.0072, 0.0045, axe="Y", seg=16)
        c.bm_anneau(bm, (0.0, -0.1715, cz), 0.0106, 0.0072, 0.0050, axe="Y", seg=16)
        # Petites nervures longitudinales de maintien dans la gorge orbitale (R <= 0.0112)
        for z_off in (0.0094, -0.0094):
            c.bm_boite(bm, (-0.0020, -0.172, cz + z_off - 0.0014), (0.0020, -0.118, cz + z_off + 0.0014))

    k.ajouter_partie("Corps_Canon", "Canon_Ame", _canon_ame, "IndigoSombre", bevel=0.0, lisse=True)

    def _canon_platine(bm):
        cz = 0.0600
        # A) Épine dorsale aérospatiale platine sur le carénage arrière (reste sous Z=0.0858)
        secs_dos = [
            sec_arche(-0.046, 0.0815, 0.0856, 0.0062, 0.0048, creux_top=0.0010, seg=8),
            sec_arche(-0.082, 0.0792, 0.0836, 0.0052, 0.0040, creux_top=0.0008, seg=8),
            sec_arche(-0.116, 0.0705, 0.0742, 0.0032, 0.0024, creux_top=0.0004, seg=8),
        ]
        c.bm_loft(bm, secs_dos)

        # B) Quille ventrale platine fluide sous le carénage arrière (dégage la tige d'éjection)
        pts_quille = [
            (-0.048, 0.0310), (-0.074, 0.0316), (-0.102, 0.0385), (-0.118, 0.0490),
        ]
        bm_balayage_yz(bm, pts_quille, lambda t, i: ovale_2d(0.0038 * (1.0 - 0.35 * t), 0.0022, seg=6), fermer=True)

        # C) Bagues platine sculptées bordant la gorge orbitale
        c.bm_anneau(bm, (0.0, -0.1160, cz), 0.0112, 0.0082, 0.0030, axe="Y", seg=16)
        c.bm_anneau(bm, (0.0, -0.1740, cz), 0.0118, 0.0082, 0.0034, axe="Y", seg=16)

        # D) Liserés platine courbes épousant le dos des 4 pétales de la couronne magnétique
        for ang_deg in (38.0, 142.0, -38.0, -142.0):
            ang = math.radians(ang_deg)
            u_rad = Vector((math.cos(ang), 0.0, math.sin(ang)))
            u_tan = Vector((-math.sin(ang), 0.0, math.cos(ang)))
            pts_l = [
                (-0.175, 0.0116, 0.0014),
                (-0.198, 0.0160, 0.0018),
                (-0.218, 0.0152, 0.0015),
                (-0.232, 0.0118, 0.0011),
            ]
            l_secs = []
            for (y, r, w) in pts_l:
                c_pt = Vector((0.0, y, cz))
                sec = [
                    c_pt + u_rad * (r - 0.0012) - u_tan * w,
                    c_pt + u_rad * (r + 0.0010) - u_tan * (w * 0.55),
                    c_pt + u_rad * (r + 0.0010) + u_tan * (w * 0.55),
                    c_pt + u_rad * (r - 0.0012) + u_tan * w,
                ]
                l_secs.append([(p.x, p.y, p.z) for p in sec])
            c.bm_loft(bm, l_secs)

        # E) Pontet dorsal minimaliste à la bouche (Y=-0.216..-0.233) portant le guidon fin
        secs_pont_av = [
            sec_arche(-0.215, 0.0720, 0.0772, 0.0072, 0.0046, creux_top=0.0, seg=8),
            sec_arche(-0.224, 0.0715, 0.0775, 0.0068, 0.0042, creux_top=0.0, seg=8),
            sec_arche(-0.233, 0.0695, 0.0750, 0.0052, 0.0032, creux_top=0.0, seg=8),
        ]
        c.bm_loft(bm, secs_pont_av)

        # F) Guidon aérospatial fin centré X=0, sommet EXACT à Z = 0.0942 !
        g_pts_yz = [
            (-0.2175, 0.0765),
            (-0.2240, 0.0915),
            (-0.2268, 0.0942),
            (-0.2295, 0.0942),
            (-0.2315, 0.0880),
            (-0.2325, 0.0745),
        ]
        c.bm_prisme(bm, g_pts_yz, -0.0013, 0.0013)

    k.ajouter_partie("Corps_Canon", "Canon_Platine", _canon_platine, "Platine", bevel=0.00025, bevel_seg=1, bevel_angle=48.0)

    def _canon_mire_accent(bm):
        # Micro-perle laiton solaire encastrée sur le guidon statique (contraste ADS net)
        c.bm_gemme(bm, (0.0, -0.2268, 0.0931), 0.0008, 0.0011, 0.0008, seg=6)

    k.ajouter_partie("Corps_Canon", "Canon_Mire_Accent", _canon_mire_accent, "LaitonSolaire", bevel=0.0, lisse=True)

    # ==================================================================
    # 4) CORPS_CROSSE — Monolithe courbe organique + velours + épine platine
    # ==================================================================
    # Courbe maîtresse de la crosse enveloppant Marqueur_Prise = (0.0, 0.0280, -0.0140)
    # Chaque tuple : (y_centre, z, rx, ry_avant, ry_arriere)
    CROSSE_SECS = [
        (0.0300,  0.0170, 0.0124, 0.0145, 0.0175),
        (0.0285,  0.0040, 0.0138, 0.0160, 0.0185),
        (0.0285, -0.0140, 0.0154, 0.0175, 0.0205),  # Exactement autour de Marqueur_Prise !
        (0.0315, -0.0320, 0.0162, 0.0182, 0.0218),  # Galbe ergonomique de paume
        (0.0365, -0.0520, 0.0158, 0.0182, 0.0222),
        (0.0425, -0.0720, 0.0152, 0.0185, 0.0226),
        (0.0490, -0.0910, 0.0148, 0.0195, 0.0238),
        (0.0550, -0.1055, 0.0142, 0.0205, 0.0252),  # Évasement fluide façon navette
        (0.0585, -0.1135, 0.0112, 0.0170, 0.0215),
        (0.0605, -0.1168, 0.0060, 0.0105, 0.0135),  # Pommeau monolithique arrondi
    ]

    def _sec_crosse(yc, z, rx, ry_av, ry_ar, seg=18):
        pts = []
        for idx in range(seg):
            a = 2.0 * math.pi * idx / seg
            ca, sa = math.cos(a), math.sin(a)
            # ca = composante X, sa = composante Y (+ = arrière, - = avant)
            ry = ry_ar if sa >= 0.0 else ry_av
            # Légère forme goutte ergonomique (dos plus doux, avant profilé pour les doigts)
            pince = 1.0 - 0.14 * (abs(sa) ** 2.0)
            pts.append((rx * pince * ca, yc + ry * sa, z))
        return pts

    def _crosse_monolithe(bm):
        secs = [_sec_crosse(yc, z, rx, rya, ryr, seg=14) for (yc, z, rx, rya, ryr) in CROSSE_SECS]
        c.bm_loft(bm, secs)

    k.ajouter_partie("Corps_Crosse", "Crosse_Monolithe", _crosse_monolithe, "VioletAero", bevel=0.0, lisse=True)

    def _crosse_velours(bm):
        # Panneaux ergonomiques velours indigo enveloppant les flancs et l'avant de la crosse (Z=-0.004 -> -0.096)
        secs_v = []
        for (yc, z, rx, rya, ryr) in CROSSE_SECS[1:8]:
            pts = []
            seg = 12
            for idx in range(seg):
                a = 2.0 * math.pi * idx / seg
                ca, sa = math.cos(a), math.sin(a)
                # S'efface légèrement à l'arrière pour laisser l'épine dorsale platine régner
                rx_e = rx + (0.0009 if sa < 0.55 else -0.0018)
                ry_e = (ryr - 0.0016) if sa >= 0.0 else (rya + 0.0008)
                pince = 1.0 - 0.12 * (abs(sa) ** 2.0)
                pts.append((rx_e * pince * ca, yc + ry_e * sa, z))
            secs_v.append(pts)
        c.bm_loft(bm, secs_v)

    k.ajouter_partie("Corps_Crosse", "Crosse_Velours", _crosse_velours, "VeloursIndigo", bevel=0.0004, bevel_seg=1, bevel_angle=48.0)

    def _crosse_epine_platine(bm):
        # Épine dorsale platine continue du bec arrière jusqu'au pommeau monolithique
        pts_epine = [
            (0.0505,  0.0255),
            (0.0475,  0.0120),
            (0.0492, -0.0140),
            (0.0545, -0.0360),
            (0.0620, -0.0620),
            (0.0715, -0.0880),
            (0.0808, -0.1060),
            (0.0790, -0.1145),
            (0.0640, -0.1180),
            (0.0450, -0.1135),
        ]
        bm_balayage_yz(
            bm, pts_epine,
            lambda t, i: ovale_2d(0.0046 + 0.0022 * math.sin(math.pi * t), 0.0026 + 0.0008 * math.sin(math.pi * t), seg=8),
            fermer=True
        )
        # Bague platine ceinturant le pied du pommeau
        yc, z, rx, rya, ryr = CROSSE_SECS[7]
        secs_b = [
            _sec_crosse(yc, z + 0.0032, rx + 0.0008, rya + 0.0007, ryr + 0.0007, seg=14),
            _sec_crosse(yc + 0.0012, z - 0.0022, rx + 0.0006, rya + 0.0006, ryr + 0.0006, seg=14),
        ]
        c.bm_loft(bm, secs_b)

    k.ajouter_partie("Corps_Crosse", "Crosse_Epine_Platine", _crosse_epine_platine, "Platine", bevel=0.0, lisse=True)

    def _crosse_details(bm):
        # Médaillons laiton solaire affleurant les flancs bas de la crosse
        for s in (1.0, -1.0):
            c.bm_vis(bm, (s * 0.0156, 0.0445, -0.0740), axe="X", rayon=0.0032, prof=0.0012, seg=12)

    k.ajouter_partie("Corps_Crosse", "Crosse_Details", _crosse_details, "LaitonSolaire", bevel=0.0, lisse=True)

    # ==================================================================
    # 5) CHIEN (modelé ABATTU, profilé platine, libre à -24° sans collision)
    # ==================================================================
    def _chien_platine(bm):
        # Profil fluide en goutte d'eau autour d'AxeChien = (0.0, 0.0210, 0.0410)
        pts_chien = [
            (0.0145, 0.0360),
            (0.0092, 0.0525),
            (0.0088, 0.0615),  # Nez percuteur abattu
            (0.0155, 0.0685),
            (0.0245, 0.0755),
            (0.0345, 0.0805),  # Crête fluide
            (0.0415, 0.0812),  # Bout d'éperon aérodynamique (sous Z=0.083 -> zéro gêne ADS)
            (0.0390, 0.0748),
            (0.0315, 0.0665),
            (0.0290, 0.0510),
            (0.0265, 0.0375),
        ]
        c.bm_prisme(bm, pts_chien, -0.0036, 0.0036)
        # Moyeu cylindrique sur AxeChien
        ax = c.REF["AxeChien"]
        c.bm_cyl(bm, 0.0052, -0.0040, 0.0040, (ax.y, ax.z), seg=12, axe="X")

    k.ajouter_partie("Chien", "Chien_Platine", _chien_platine, "Platine", bevel=0.0005, bevel_seg=1)

    def _chien_violet(bm):
        # Incrustation latérale violette sur l'éperon du chien
        pts_in = [
            (0.0165, 0.0545), (0.0240, 0.0680), (0.0345, 0.0760),
            (0.0325, 0.0715), (0.0235, 0.0600),
        ]
        c.bm_prisme(bm, pts_in, -0.0041, 0.0041)

    k.ajouter_partie("Chien", "Chien_Accent", _chien_violet, "VioletAero", bevel=0.0002, bevel_seg=1)

    # ==================================================================
    # 6) DÉTENTE (croissant courbe platine autour d'AxeDetente)
    # ==================================================================
    def _detente(bm):
        pts_det = [
            (-0.0075,  0.0135),
            (-0.0080,  0.0065),
            (-0.0098, -0.0005),
            (-0.0128, -0.0072),
            (-0.0165, -0.0128),
            (-0.0145, -0.0145),
            (-0.0092, -0.0090),
            (-0.0052, -0.0012),
            (-0.0035,  0.0075),
            (-0.0050,  0.0135),
        ]
        c.bm_prisme(bm, pts_det, -0.0024, 0.0024)
        ad = c.REF["AxeDetente"]
        c.bm_cyl(bm, 0.0034, -0.0032, 0.0032, (ad.y, ad.z), seg=10, axe="X")

    k.ajouter_partie("Detente", "Detente_Platine", _detente, "Platine", bevel=0.00035, bevel_seg=1)

    # ==================================================================
    # 7) BARILLET ORBITAL LISSE ('stealth') + 6 CARTOUCHES + GRUE + LUEUR
    # ==================================================================
    centre_bar = c.REF["Centre"]
    k.construire_barillet_complet(
        centre=(centre_bar.x, centre_bar.y, centre_bar.z),
        r_cyl=0.0215,
        longueur=0.0460,
        mat_corps="VioletAero",
        mat_detail="Platine",
        mat_douille="LaitonSolaire",
        mat_ogive="Platine",
        mat_lueur=None,      # Bagues orbitales lumineuses dédiées ci-dessous !
        style="stealth",
        segments_ext=24,
        y_tige_av=-0.110,    # S'arrête proprement avant la gorge orbitale (Y=-0.118)
    )

    # Bague équatoriale platine fine usinée sur le barillet lisse
    def _barillet_bague_orbite(bm):
        cx, cy, cz = centre_bar.x, centre_bar.y, centre_bar.z
        c.bm_anneau(bm, (cx, cy, cz), 0.0214, 0.0205, 0.0024, axe="Y", seg=20)

    k.ajouter_partie("Barillet", "Barillet_Bague_Orbite", _barillet_bague_orbite, "Platine", bevel=0.0, lisse=True)

    # Barillet_Lueur : 2 fines bagues orbitales lumineuses + 6 micro-index de chambre
    def _barillet_lueur_nova(bm):
        cx, cy, cz = centre_bar.x, centre_bar.y, centre_bar.z
        # Deux fines bagues orbitales magenta-rose affleurant les épaulements du barillet lisse
        c.bm_anneau(bm, (cx, cy - 0.0148, cz), 0.0212, 0.0205, 0.0012, axe="Y", seg=18)
        c.bm_anneau(bm, (cx, cy + 0.0148, cz), 0.0212, 0.0205, 0.0012, axe="Y", seg=18)
        # 6 micro-points prismatiques à l'équateur entre les chambres
        for idx in range(6):
            ang = math.radians(90.0 - 60.0 * idx)
            hx = cx + 0.0213 * math.cos(ang)
            hz = cz + 0.0213 * math.sin(ang)
            M = Matrix.Translation((hx, cy, hz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0005, -0.0016, -0.0008), (0.0005, 0.0016, 0.0008), xform=M)

    k.ajouter_partie("Barillet_Lueur", "Barillet_Lueur_Anneaux", _barillet_lueur_nova, "Supernova", bevel=0.0, lisse=True)

    # ==================================================================
    # 8) PIÈCES ARTICULÉES DÉDIÉES : CORPS_ORBITE_1, CORPS_ORBITE_2, CORPS_ORBITE_LUEUR
    # ==================================================================
    axe_orbite = Vector((0.0, -0.1450, 0.0600))
    k.marqueur("AxeOrbite", axe_orbite)

    # Corps_Orbite_1 : Anneau prismatique avant (tri-lobé, R_max = 0.0242 <= 0.025 -> Z_max = 0.0842 << 0.0942!)
    def _orbite_1_platine(bm):
        c1 = (axe_orbite.x, axe_orbite.y - 0.0085, axe_orbite.z)
        bm_anneau_orbital(
            bm, c1, r_int=0.0170,
            r_ext_fn=lambda a: 0.0216 + 0.0024 * math.cos(3.0 * a),
            ep_ext=0.0066, ep_int=0.0046, seg=24, rot=math.radians(30.0)
        )

    def _orbite_1_violet(bm):
        c1 = (axe_orbite.x, axe_orbite.y - 0.0085, axe_orbite.z)
        # 3 facettes prismatiques violettes enchâssées sur les crêtes externes (R_max <= 0.0244)
        for idx in range(3):
            ang = math.radians(30.0 + 120.0 * idx)
            ca, sa = math.cos(ang), math.sin(ang)
            px = c1[0] + 0.0220 * ca
            pz = c1[2] + 0.0220 * sa
            M = Matrix.Translation((px, c1[1], pz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0014, -0.0038, -0.0048), (0.0016, 0.0038, 0.0048), xform=M)

    k.ajouter_partie("Corps_Orbite_1", "Orbite1_Platine", _orbite_1_platine, "Platine", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Orbite_1", "Orbite1_Violet", _orbite_1_violet, "VioletAero", bevel=0.0003, bevel_seg=1)

    # Corps_Orbite_2 : Anneau prismatique arrière contrarotatif (déphasé de 60°, R_max = 0.0238 <= 0.025)
    def _orbite_2_violet(bm):
        c2 = (axe_orbite.x, axe_orbite.y + 0.0085, axe_orbite.z)
        bm_anneau_orbital(
            bm, c2, r_int=0.0166,
            r_ext_fn=lambda a: 0.0212 + 0.0023 * math.cos(3.0 * (a - math.radians(60.0))),
            ep_ext=0.0062, ep_int=0.0044, seg=24, rot=0.0
        )

    def _orbite_2_platine(bm):
        c2 = (axe_orbite.x, axe_orbite.y + 0.0085, axe_orbite.z)
        # 3 arcs-prisme platine sertis sur les 3 lobes de l'anneau 2 (R <= 0.0242)
        for idx in range(3):
            ang = math.radians(60.0 + 120.0 * idx)
            ca, sa = math.cos(ang), math.sin(ang)
            px = c2[0] + 0.0222 * ca
            pz = c2[2] + 0.0222 * sa
            M = Matrix.Translation((px, c2[1], pz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0013, -0.0035, -0.0048), (0.0017, 0.0035, 0.0048), xform=M)

    k.ajouter_partie("Corps_Orbite_2", "Orbite2_Violet", _orbite_2_violet, "VioletAero", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Orbite_2", "Orbite2_Platine", _orbite_2_platine, "Platine", bevel=0.0003, bevel_seg=1)

    # Corps_Orbite_Lueur : fin anneau équatorial + cœur lumineux coaxial dans la couronne (100% centré sur AxeOrbite)
    def _orbite_lueur(bm):
        # Fin anneau supernova suspendu entre les deux anneaux orbitaux (R <= 0.0182, Z_max = 0.0782)
        c.bm_anneau(bm, (axe_orbite.x, axe_orbite.y, axe_orbite.z), 0.0182, 0.0170, 0.0015, axe="Y", seg=20)
        # 3 micro-nœuds prismatiques coaxiaux sur l'anneau équatorial (subliment la rotation)
        for idx in range(3):
            ang = math.radians(90.0 + 120.0 * idx)
            nx = axe_orbite.x + 0.0176 * math.cos(ang)
            nz = axe_orbite.z + 0.0176 * math.sin(ang)
            c.bm_gemme(bm, (nx, axe_orbite.y, nz), 0.0013, 0.0022, 0.0013, seg=6)
        # Fin anneau-cœur lumineux au sein de la couronne magnétique avant (coaxial Y, R = 0.0086)
        c.bm_anneau(bm, (0.0, -0.2040, 0.0600), 0.0088, 0.0079, 0.0024, axe="Y", seg=16)
        # 2 fins filaments coaxiaux au creux des fentes latérales de la couronne (R = 0.0085)
        for s in (1.0, -1.0):
            c.bm_cyl(bm, 0.0008, -0.222, -0.182, (s * 0.0085, 0.0600), seg=8, axe="Y")

    k.ajouter_partie("Corps_Orbite_Lueur", "Orbite_Lueur_Coeur", _orbite_lueur, "Supernova", bevel=0.0, lisse=True)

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
        corps=(112, 76, 168),
        mat_corps="Metal",
        crosse=(58, 48, 96),
        mat_crosse="Fabric",
        detail=(216, 222, 234),
        accent=(255, 76, 224),
        lueur_rgb=(255, 76, 224),
        extra={
            "titre": "Prisme Solaire",
            "silhouette": "Goutte aérospatiale + couronne magnétique fendue + double anneau orbital",
            "piecesArticulees": ["Corps_Orbite_1", "Corps_Orbite_2", "Corps_Orbite_Lueur", "Barillet_Lueur"],
        },
    )
    return k.executer_pipeline(fiche)


if __name__ == "__main__":
    construire_nova()
