# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : ASTRAL (« Astrolabe Céleste / L'Horlogerie Céleste »).

Silhouette 100 % sur mesure :
  - Long canon sextant fin et flûté (émail bleu nuit + 6 nervures laiton + bouche micrométrique).
  - Double arc ouvert en laiton sous le canon (limbe de sextant gradué + 4 entretoises radiales).
  - Pont supérieur sculpté avec berceau armillaire berçant un astrolabe articulé 3 pièces
    (Corps_Astrolabe_Ext, Corps_Astrolabe_Int, Corps_Astrolabe_Lueur sur Marqueur_AxeAstrolabe).
  - Carcasse horlogère à flasques en laiton biseautés, rosaces d'engrenage et loquet croissant.
  - Pontet ovale ajouré en laiton avec volute d'instrument astronomique.
  - Crosse cuir indigo courbe sculptée (loft multi-sections) + nervures laiton + pommeau
    aiguille de boussole en laiton.
  - Chien aiguille d'horlogerie ajouré (modelé abattu, débattement 24° entièrement libre).
  - Barillet étoilé ajouré (style='star') + 6 cartouches individuelles + grue.
  - Viseur ADS horloger parfaitement dégagé à Z = 0.0942 (rien > Z = 0.0915 entre Y=0.01 et -0.22).
"""
import os
import sys
import math
import bmesh
from mathutils import Vector, Matrix

_DIR_V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _DIR_V2 not in sys.path:
    sys.path.insert(0, _DIR_V2)

import commun_epic_v2 as c

# ------------------------------------------------------------------ COTES PRINCIPALES (mètres)
ZB = 0.0600            # axe du canon
ZC = 0.0465            # axe du barillet
YC = -0.0185           # centre Y du barillet
R_CYL = 0.0215         # rayon barillet
L_CYL = 0.0460         # longueur barillet (y0=-0.0415, y1=+0.0045)
Y_BOUCHE = -0.2350     # bouche du canon
VISEE_Z = 0.0942       # ligne de mire ADS exacte

AXE_ASTRO = Vector((0.0, -0.1050, 0.0812))   # centre de l'astrolabe armillaire (max Z < 0.091)


# ------------------------------------------------------------------ HELPERS SCULPTURAUX LOCAUX
def _xform_verts(verts, mat):
    for v in verts:
        v.co = mat @ v.co


def _bm_tube_plan_yz(bm, pts_yz, rx_list, rz_list, seg=10, fermer=True):
    """Balaye une section elliptique (rx en X, rz dans le plan YZ) le long d'une courbe YZ.
    Zéro vrillage même quand la tangente passe à la verticale !"""
    n = len(pts_yz)
    if n < 2:
        return []
    if isinstance(rx_list, (int, float)):
        rxs = [float(rx_list)] * n
    else:
        rxs = list(rx_list)
    if isinstance(rz_list, (int, float)):
        rzs = [float(rz_list)] * n
    else:
        rzs = list(rz_list)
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
        rx, rz = rxs[i], rzs[i]
        sec = []
        for k in range(seg):
            a = 2.0 * math.pi * k / seg
            ca, sa = math.cos(a), math.sin(a)
            sec.append((rx * ca, py + ny * rz * sa, pz + nz * rz * sa))
        sections.append(sec)
    return c.bm_loft(bm, sections, fermer_debut=fermer, fermer_fin=fermer)


def _bm_arc_rect_yz(bm, pts_yz, demi_x, demi_ep):
    """Balaye un ruban rectangulaire chanfreiné (4 ou 6 points) le long d'une courbe YZ."""
    n = len(pts_yz)
    if n < 2:
        return []
    if isinstance(demi_x, (int, float)):
        dxs = [float(demi_x)] * n
    else:
        dxs = list(demi_x)
    if isinstance(demi_ep, (int, float)):
        deps = [float(demi_ep)] * n
    else:
        deps = list(demi_ep)
    sections = []
    for i, (py, pz) in enumerate(pts_yz):
        if i == 0:
            dy, dz = pts_yz[1][0] - py, pts_yz[1][1] - pz
        elif i == n - 1:
            dy, dz = py - pts_yz[-2][0], pz - pts_yz[-2][1]
        else:
            dy, dz = pts_yz[i + 1][0] - pts_yz[i - 1][0], pts_yz[i + 1][1] - pts_yz[i - 1][1]
        L = math.hypot(dy, dz)
        ny, nz = (-dz / L, dy / L) if L > 1e-8 else (0.0, 1.0)
        dx, de = dxs[i], deps[i]
        # Section hexagonale propre (reflets nets, budget maîtrisé)
        sec = [
            (dx * 0.72, py + ny * de, pz + nz * de),
            (dx, py, pz),
            (dx * 0.72, py - ny * de, pz - nz * de),
            (-dx * 0.72, py - ny * de, pz - nz * de),
            (-dx, py, pz),
            (-dx * 0.72, py + ny * de, pz + nz * de),
        ]
        sections.append(sec)
    return c.bm_loft(bm, sections, fermer_debut=True, fermer_fin=True)


def _bm_anneau_mat(bm, mat, r_ext, r_int, ep, seg=24):
    """Anneau centré en (0,0,0) dans le plan XY (axe Z) puis transformé par mat."""
    verts = c.bm_anneau(bm, (0.0, 0.0, 0.0), r_ext, r_int, ep, axe="Z", seg=seg)
    _xform_verts(verts, mat)
    return verts


def _bm_engrenage_x(bm, x_centre, y, z, r_base, r_dent, ep, dents=8):
    """Petite roue dentée d'horlogerie plaquée sur un flanc X."""
    pts = []
    for k in range(dents):
        a0 = 2.0 * math.pi * k / dents
        da = 2.0 * math.pi / dents
        for frac, rad in ((0.0, r_base), (0.20, r_base), (0.30, r_dent), (0.62, r_dent), (0.72, r_base)):
            ang = a0 + da * frac
            pts.append((y + rad * math.cos(ang), z + rad * math.sin(ang)))
    return c.bm_prisme(bm, pts, x_centre - ep * 0.5, x_centre + ep * 0.5)


def _sec_crosse_ovale(cy, cz, rx, ry_av, ry_ar, pitch_rad, seg=12):
    """Section transversale sculptée de crosse (ovale ergonomique orienté selon l'axe local)."""
    cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
    # Vecteur normal au dos/devant dans le plan YZ
    pts = []
    for k in range(seg):
        a = 2.0 * math.pi * k / seg
        ca, sa = math.cos(a), math.sin(a)
        # Avant (sa < 0 -> vers -Y) légèrement plus affiné, arrière (sa > 0) arrondi
        ly = sa * (ry_ar if sa >= 0 else ry_av)
        # Légère facette ergonomique sur les flancs
        lx = rx * (ca * (0.94 + 0.06 * abs(ca)))
        py = cy + ly * cp
        pz = cz + ly * sp
        pts.append((lx, py, pz))
    return pts


def _courbe_bezier_quad(p0, p1, p2, n):
    pts = []
    for i in range(n):
        t = i / (n - 1)
        u = 1.0 - t
        y = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        z = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        pts.append((y, z))
    return pts


# ------------------------------------------------------------------ CONSTRUCTION PRINCIPALE
def construire():
    ct = c.ConstructeurEpic("Astral")

    # ============================================================== 1) MATÉRIAUX PBR
    ct.mat("Email", c.mat_ceramique(
        "Astral_Email", (54, 70, 128), (74, 96, 166),
        rugo=0.33, echelle=42.0, force_bump=0.04
    ))
    ct.mat("Laiton", c.mat_metal_brosse(
        "Astral_Laiton", (228, 190, 102), (248, 224, 148),
        metal=0.90, rugo=0.34, echelle_grain=190.0, force_bump=0.05
    ))
    ct.mat("Cuir", c.mat_grip(
        "Astral_Cuir", (44, 52, 86), (26, 32, 58),
        rugo=0.68, echelle=135.0, force_bump=0.18
    ))
    ct.mat("Acier", c.mat_metal_brosse(
        "Astral_Acier", (170, 182, 200), (208, 218, 234),
        metal=0.88, rugo=0.35, echelle_grain=210.0, force_bump=0.05
    ))
    ct.mat("Bleui", c.mat_metal_brosse(
        "Astral_Bleui", (74, 92, 142), (112, 134, 188),
        metal=0.82, rugo=0.36, echelle_grain=175.0, force_bump=0.06
    ))
    ct.mat("Lueur", c.mat_lueur("Astral_Lueur", (110, 232, 255), force=3.8))

    # ============================================================== 2) CARCASSE HORLOGÈRE (Corps_Carcasse)
    # Architecture sans booléen : bloc avant, pont supérieur, joue gauche/droite (fente chien libre),
    # rail inférieur (passage libre sous-gauche pour basculement du barillet !), flasques laiton,
    # rosaces engrenage, loquet croissant, hausse U dégagée et pontet ovale ajouré.

    def _carcasse_email(bm):
        # 2a) Montant avant de carcasse (devant le barillet : Y = -0.062..-0.0435)
        c.bm_prisme(bm, [
            (-0.0435, 0.0725), (-0.0560, 0.0735), (-0.0640, 0.0660),
            (-0.0640, 0.0300), (-0.0550, 0.0145), (-0.0435, 0.0120),
        ], -0.0155, 0.0155)

        # 2b) Pont supérieur au-dessus du barillet (Z = 0.0708..0.0805, Y = -0.045..+0.025)
        c.bm_prisme(bm, [
            (-0.0460, 0.0708), (0.0220, 0.0708), (0.0290, 0.0775),
            (0.0260, 0.0812), (-0.0460, 0.0805),
        ], -0.0125, 0.0125)

        # 2c) Rail inférieur sous le barillet (tassé sous Z=0.0215, côté +X dégagé vers AxeGrue)
        c.bm_prisme(bm, [
            (-0.0460, 0.0215), (0.0110, 0.0215), (0.0140, 0.0110),
            (-0.0460, 0.0105),
        ], -0.0125, 0.0085)

        # 2d) Flancs arrière gauche & droite (séparés par la fente du chien X in [-0.0048, +0.0048] !)
        profil_ar = [
            (0.0075, 0.0115), (0.0075, 0.0745), (0.0240, 0.0795),
            (0.0345, 0.0735), (0.0420, 0.0560), (0.0450, 0.0390),
            (0.0360, 0.0200), (0.0180, 0.0075),
        ]
        c.bm_prisme(bm, profil_ar, 0.0048, 0.0155)
        c.bm_prisme(bm, profil_ar, -0.0155, -0.0048)

        # 2e) Bouclier de culasse central (ferme l'arrière du barillet sous la fente du chien)
        c.bm_prisme(bm, [
            (0.0075, 0.0115), (0.0075, 0.0545), (0.0135, 0.0545),
            (0.0145, 0.0340), (0.0300, 0.0240), (0.0340, 0.0150), (0.0160, 0.0085),
        ], -0.0052, 0.0052)

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Email", _carcasse_email, "Email", bevel=0.0008, bevel_seg=1)

    def _carcasse_laiton(bm):
        # Flasques horlogères latérales biseautées (style chronomètre de marine)
        flasque = [
            (0.0085, 0.0185), (0.0085, 0.0670), (0.0225, 0.0715),
            (0.0320, 0.0610), (0.0375, 0.0420), (0.0280, 0.0220), (0.0165, 0.0145),
        ]
        for sx in (1, -1):
            x0, x1 = (0.0150, 0.0170) if sx > 0 else (-0.0170, -0.0150)
            c.bm_prisme(bm, flasque, x0, x1)
            # Filet supérieur en laiton sur les flancs du pont
            c.bm_boite(bm, (sx * 0.0118, -0.0470, 0.0762), (sx * 0.0136, 0.0210, 0.0792))
            # Joue avant laiton (collerette de raccord canon)
            c.bm_prisme(bm, [
                (-0.0450, 0.0690), (-0.0565, 0.0700), (-0.0615, 0.0620),
                (-0.0615, 0.0340), (-0.0540, 0.0220), (-0.0450, 0.0200),
            ], sx * 0.0150, sx * 0.0168)

        # Loquet de déverrouillage barillet en croissant de lune (flanc gauche +X uniquement)
        c.bm_prisme(bm, [
            (0.0080, 0.0510), (0.0185, 0.0495), (0.0240, 0.0540), (0.0235, 0.0600),
            (0.0170, 0.0625), (0.0135, 0.0585), (0.0165, 0.0545), (0.0080, 0.0545),
        ], 0.0164, 0.0196)

        # Hausse arrière horlogère en laiton (cran U large 6 mm parfaitement dégagé -> Z = 0.0942)
        c.bm_prisme(bm, [
            (0.0070, 0.0798), (0.0265, 0.0798), (0.0255, 0.0856), (0.0095, 0.0856),
        ], -0.0080, 0.0080)
        for sx in (1, -1):
            # Montants gauche/droite en ailettes vernier (X = ±0.0031..±0.0076, sommet exact Z = 0.0942)
            c.bm_prisme(bm, [
                (0.0105, 0.0852), (0.0258, 0.0852), (0.0252, VISEE_Z),
                (0.0180, VISEE_Z), (0.0125, 0.0908),
            ], sx * 0.0031, sx * 0.0076)

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Laiton", _carcasse_laiton, "Laiton", bevel=0.00045, bevel_seg=1)

    def _carcasse_laiton_courbe(bm):
        # Pontet ovale ajouré en laiton (balayage lisse sans vrillage)
        pts_pontet = [
            (-0.0455, 0.0135), (-0.0485, 0.0020), (-0.0450, -0.0125),
            (-0.0355, -0.0225), (-0.0215, -0.0268), (-0.0065, -0.0252),
            (0.0055, -0.0175), (0.0120, -0.0055), (0.0135, 0.0085),
        ]
        _bm_arc_rect_yz(bm, pts_pontet, 0.0044, 0.0024)
        # Petite volute astronomique sous l'avant du pontet
        pts_vol = [
            (-0.0450, -0.0125), (-0.0505, -0.0175), (-0.0495, -0.0235),
            (-0.0430, -0.0250), (-0.0385, -0.0215),
        ]
        _bm_tube_plan_yz(bm, pts_vol, 0.0020, 0.0016, seg=6, fermer=True)

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Laiton_Courbe", _carcasse_laiton_courbe, "Laiton", bevel=0.0, lisse=True)

    def _carcasse_laiton_horlogerie(bm):
        # Bagues & roues dentées d'horlogerie nettes (facettes franches, zéro pillow-shading)
        for sx in (1, -1):
            c.bm_anneau(bm, (sx * 0.0166, 0.0220, 0.0360), 0.0082, 0.0064, 0.0014, axe="X", seg=16)
            _bm_engrenage_x(bm, sx * 0.0172, 0.0220, 0.0360, 0.0046, 0.0060, 0.0014, dents=8)

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Laiton_Horl", _carcasse_laiton_horlogerie, "Laiton", bevel=0.0, lisse=False)

    def _carcasse_vis(bm):
        # Vis horlogères argentées 8 pans nettes & axes mécaniques
        for (py, pz, rad) in (
            (0.0220, 0.0360, 0.0022),  # pivot central engrenage
            (0.0315, 0.0480, 0.0018),  # axe haut
            (0.0155, 0.0225, 0.0018),  # vis détente
            (-0.0525, 0.0275, 0.0020), # vis avant carcasse
            (0.0210, 0.0410, 0.0020),  # axe chien apparent
        ):
            for sx in (1, -1):
                c.bm_vis(bm, (sx * 0.0174, py, pz), axe="X", rayon=rad, prof=0.0014, seg=8)
        # Bague de percuteur sur le bouclier
        c.bm_cyl(bm, 0.0028, 0.0068, 0.0086, (0.0, ZB), seg=10, axe="Y")

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Vis", _carcasse_vis, "Acier", bevel=0.0, lisse=False)

    # ============================================================== 3) CANON SEXTANT + DOUBLE ARC (Corps_Canon)
    def _canon_tube_email(bm):
        # Canon principal fin et légèrement fuselé en émail bleu nuit (Y = -0.056..-0.214)
        sections = []
        y_steps = [(-0.056, 0.0116), (-0.110, 0.0108), (-0.165, 0.0101), (-0.214, 0.0095)]
        for yv, rad in y_steps:
            sections.append(c.sec_ellipse(yv, ZB, rad, rad, seg=14))
        c.bm_loft(bm, sections, fermer_debut=True, fermer_fin=True)

    ct.ajouter_partie("Corps_Canon", "Canon_Tube_Email", _canon_tube_email, "Email", bevel=0.0003, bevel_seg=1, bevel_angle=45.0)

    def _canon_pont_email(bm):
        # Pont supérieur sculpté en émail (biseauté propre autour du berceau armillaire)
        c.bm_prisme(bm, [
            (-0.0440, 0.0685), (-0.0860, 0.0685), (-0.0910, 0.0722),
            (-0.0850, 0.0785), (-0.0440, 0.0802),
        ], -0.0054, 0.0054)
        c.bm_prisme(bm, [
            (-0.1190, 0.0680), (-0.2140, 0.0672), (-0.2140, 0.0748),
            (-0.1250, 0.0772), (-0.1190, 0.0720),
        ], -0.0044, 0.0044)

    ct.ajouter_partie("Corps_Canon", "Canon_Pont_Email", _canon_pont_email, "Email", bevel=0.00045, bevel_seg=1)

    def _canon_acier_bleui(bm):
        # Culasse de canon, bouche creuse profonde et douille de guidage tige d'éjection
        c.bm_cyl(bm, 0.0130, -0.0580, -0.0435, (0.0, ZB), seg=14, axe="Y")
        c.bm_anneau(bm, (0.0, -0.2285, ZB), 0.0086, 0.0052, 0.0140, axe="Y", seg=14)
        c.bm_cyl(bm, 0.0054, -0.2230, -0.2140, (0.0, ZB), seg=10, axe="Y")
        c.bm_anneau(bm, (0.0, -0.1260, ZC), 0.0064, 0.0044, 0.0105, axe="Y", seg=12)
        c.bm_boite(bm, (-0.0032, -0.1305, 0.0500), (0.0032, -0.1215, 0.0545))

    ct.ajouter_partie("Corps_Canon", "Canon_Bleui", _canon_acier_bleui, "Bleui", bevel=0.0003, bevel_seg=1)

    def _canon_laiton_arcs(bm):
        # === DOUBLE ARC OUVERT EN LAITON SOUS LE CANON + BERCEAU ARMILLAIRE (courbes lisses) ===
        pts_arc_haut = _courbe_bezier_quad((-0.0540, 0.0365), (-0.1350, 0.0305), (-0.2175, 0.0495), 9)
        _bm_arc_rect_yz(bm, pts_arc_haut, 0.0038, 0.0020)

        pts_arc_bas = _courbe_bezier_quad((-0.0530, 0.0205), (-0.1280, 0.0175), (-0.2150, 0.0445), 10)
        _bm_arc_rect_yz(bm, pts_arc_bas, 0.0046, 0.0024)

        # 4 entretoises radiales fines entre les deux arcs
        for t in (0.18, 0.42, 0.66, 0.86):
            u = 1.0 - t
            yh = u * u * (-0.0540) + 2 * u * t * (-0.1350) + t * t * (-0.2175)
            zh = u * u * (0.0365) + 2 * u * t * (0.0305) + t * t * (0.0495)
            yb = u * u * (-0.0530) + 2 * u * t * (-0.1280) + t * t * (-0.2150)
            zb = u * u * (0.0205) + 2 * u * t * (0.0175) + t * t * (0.0445)
            _bm_tube_plan_yz(bm, [(yb, zb), (yh, zh)], 0.0022, 0.0018, seg=6, fermer=True)
            if t > 0.55:
                _bm_tube_plan_yz(bm, [(yh, zh), (yh, ZB - 0.0085)], 0.0020, 0.0016, seg=6, fermer=True)

        # Berceau armillaire courbe épousant le bas de l'astrolabe
        pts_berc = []
        for i in range(9):
            ang = math.radians(-168.0 + 156.0 * i / 8.0)
            py = AXE_ASTRO.y + 0.0132 * math.cos(ang)
            pz = AXE_ASTRO.z + 0.0110 * math.sin(ang)
            pts_berc.append((py, pz))
        _bm_arc_rect_yz(bm, pts_berc, 0.0056, 0.0018)

    ct.ajouter_partie("Corps_Canon", "Canon_Laiton_Arcs", _canon_laiton_arcs, "Laiton", bevel=0.0, lisse=True)

    def _canon_laiton_usine(bm):
        # 6 nervures longitudinales flûtées, bagues micrométriques, vernier, fourches (arêtes nettes)
        for ang_deg in (-150, -110, -40, 40, 110, 150):
            a = math.radians(ang_deg)
            ca, sa = math.cos(a), math.sin(a)
            pts_rib = [
                (ca * 0.0114, -0.060, ZB + sa * 0.0114),
                (ca * 0.0094, -0.213, ZB + sa * 0.0094),
            ]
            dir_r = Vector((ca, 0.0, sa))
            dir_t = Vector((-sa, 0.0, ca))
            s0, s1 = [], []
            for p_base, w, h in ((Vector(pts_rib[0]), 0.0012, 0.0012), (Vector(pts_rib[1]), 0.0009, 0.0009)):
                ring = [
                    p_base - dir_t * w - dir_r * 0.0004,
                    p_base + dir_t * w - dir_r * 0.0004,
                    p_base + dir_t * (w * 0.55) + dir_r * h,
                    p_base - dir_t * (w * 0.55) + dir_r * h,
                ]
                if not s0:
                    s0 = ring
                else:
                    s1 = ring
            c.bm_loft(bm, [s0, s1], fermer_debut=True, fermer_fin=True)

        # Bagues micrométriques en laiton (culasse, milieu, bouche)
        c.bm_anneau(bm, (0.0, -0.0595, ZB), 0.0136, 0.0108, 0.0046, axe="Y", seg=16)
        c.bm_anneau(bm, (0.0, -0.1450, ZB), 0.0116, 0.0096, 0.0034, axe="Y", seg=16)
        c.bm_anneau(bm, (0.0, -0.2175, ZB), 0.0114, 0.0082, 0.0075, axe="Y", seg=16)

        # 4 ailettes cardinales fines sur la couronne de bouche (zéro obstacle ADS !)
        for ang_deg in (45, 135, 225, 315):
            a = math.radians(ang_deg)
            px = 0.0114 * math.cos(a)
            pz = ZB + 0.0114 * math.sin(a)
            M = Matrix.Translation((px, -0.2220, pz)) @ Matrix.Rotation(-a, 4, "Y")
            c.bm_boite(bm, (-0.0010, -0.0055, -0.0014), (0.0016, 0.0045, 0.0014), xform=M)

        # Graduations vernier sur le flanc du limbe inférieur
        for k in range(7):
            t = 0.14 + k * 0.115
            u = 1.0 - t
            yb = u * u * (-0.0530) + 2 * u * t * (-0.1280) + t * t * (-0.2150)
            zb = u * u * (0.0205) + 2 * u * t * (0.0175) + t * t * (0.0445)
            c.bm_boite(bm, (-0.0052, yb - 0.0008, zb - 0.0016), (0.0052, yb + 0.0008, zb + 0.0016))

        # Deux fourches méridiennes latérales (pivots gauche/droite de l'astrolabe)
        for sx in (1, -1):
            c.bm_prisme(bm, [
                (AXE_ASTRO.y - 0.0032, 0.0702), (AXE_ASTRO.y + 0.0032, 0.0702),
                (AXE_ASTRO.y + 0.0024, AXE_ASTRO.z + 0.0024), (AXE_ASTRO.y - 0.0024, AXE_ASTRO.z + 0.0024),
            ], sx * 0.0102, sx * 0.0124)
            c.bm_cyl(bm, 0.0020, sx * 0.0096, sx * 0.0134, (AXE_ASTRO.y, AXE_ASTRO.z), seg=8, axe="X")

        # Crête supérieure laiton avant et arrière du berceau (strictement sous Z = 0.0815)
        c.bm_boite(bm, (-0.0026, -0.0880, 0.0778), (0.0026, -0.0445, 0.0812))
        c.bm_boite(bm, (-0.0022, -0.2140, 0.0742), (0.0022, -0.1210, 0.0778))

    ct.ajouter_partie("Corps_Canon", "Canon_Laiton_Usine", _canon_laiton_usine, "Laiton", bevel=0.0, lisse=False)

    def _canon_guidon_laiton(bm):
        # === GUIDON AIGUILLE HORLOGÈRE (X=0, sommet EXACT Z = 0.0942, biseauté propre) ===
        c.bm_prisme(bm, [
            (-0.2115, 0.0705), (-0.2265, 0.0705), (-0.2255, 0.0762), (-0.2130, 0.0762),
        ], -0.0036, 0.0036)
        c.bm_prisme(bm, [
            (-0.2145, 0.0758), (-0.2250, 0.0758), (-0.2215, 0.0865),
            (-0.2185, VISEE_Z), (-0.2155, VISEE_Z), (-0.2165, 0.0855),
        ], -0.0010, 0.0010)

    ct.ajouter_partie("Corps_Canon", "Canon_Guidon", _canon_guidon_laiton, "Laiton", bevel=0.0003, bevel_seg=1)

    def _canon_vis(bm):
        # Rivets argentés 8 pans nets sur les jonctions du sextant & pivots de l'astrolabe
        for t in (0.18, 0.42, 0.66, 0.86):
            u = 1.0 - t
            yb = u * u * (-0.0530) + 2 * u * t * (-0.1280) + t * t * (-0.2150)
            zb = u * u * (0.0205) + 2 * u * t * (0.0175) + t * t * (0.0445)
            for sx in (1, -1):
                c.bm_vis(bm, (sx * 0.0049, yb, zb), axe="X", rayon=0.0014, prof=0.0010, seg=8)
        for sx in (1, -1):
            c.bm_vis(bm, (sx * 0.0135, AXE_ASTRO.y, AXE_ASTRO.z), axe="X", rayon=0.0014, prof=0.0010, seg=8)

    ct.ajouter_partie("Corps_Canon", "Canon_Vis", _canon_vis, "Acier", bevel=0.0, lisse=False)

    # ============================================================== 4) CROSSE CUIR INDIGO COURBE + POMMEAU BOUSSOLE
    # Enveloppe proprement Marqueur_Prise = (0.0, 0.028, -0.014) -> Z = -0.108, pommeau -> Z = -0.123
    crosse_stations = [
        # (cy, cz, rx, ry_av, ry_ar, pitch_deg)
        (0.0295,  0.0185, 0.0150, 0.0165, 0.0175, -14.0),
        (0.0335,  0.0030, 0.0162, 0.0165, 0.0195, -17.0),
        (0.0375, -0.0140, 0.0174, 0.0172, 0.0210, -19.0),  # niveau Marqueur_Prise (Y=0.028 dans [0.021, 0.057])
        (0.0430, -0.0330, 0.0182, 0.0175, 0.0220, -21.0),  # galbe paume
        (0.0490, -0.0530, 0.0180, 0.0172, 0.0215, -22.0),
        (0.0550, -0.0730, 0.0170, 0.0168, 0.0205, -20.0),
        (0.0600, -0.0910, 0.0162, 0.0165, 0.0198, -16.0),
        (0.0635, -0.1060, 0.0158, 0.0168, 0.0195, -12.0),
    ]

    def _crosse_cuir(bm):
        sections = [
            _sec_crosse_ovale(cy, cz, rx, rya, ryr, math.radians(p), seg=14)
            for (cy, cz, rx, rya, ryr, p) in crosse_stations
        ]
        c.bm_loft(bm, sections, fermer_debut=True, fermer_fin=True)

    ct.ajouter_partie("Corps_Crosse", "Crosse_Cuir", _crosse_cuir, "Cuir", bevel=0.0, lisse=True)

    def _crosse_laiton_courbe(bm):
        # Nervure dorsale courbe (back-strap), frontale (front-strap), 3 cerclages & embase pommeau (lisses)
        pts_dos = [(cy + ryr * math.cos(math.radians(p)) * 0.96, cz + ryr * math.sin(math.radians(p)) * 0.96)
                   for (cy, cz, rx, rya, ryr, p) in crosse_stations]
        pts_av = [(cy - rya * math.cos(math.radians(p)) * 0.96, cz - rya * math.sin(math.radians(p)) * 0.96)
                  for (cy, cz, rx, rya, ryr, p) in crosse_stations]
        _bm_arc_rect_yz(bm, pts_dos, 0.0052, 0.0020)
        _bm_arc_rect_yz(bm, pts_av, 0.0046, 0.0018)

        # 3 cerclages méridiens fins en laiton autour du cuir
        for idx in (2, 4, 6):
            cy, cz, rx, rya, ryr, p = crosse_stations[idx]
            pr = math.radians(p)
            sec_h = _sec_crosse_ovale(cy - 0.0005, cz + 0.0018, rx + 0.0007, rya + 0.0006, ryr + 0.0006, pr, seg=14)
            sec_b = _sec_crosse_ovale(cy + 0.0005, cz - 0.0018, rx + 0.0007, rya + 0.0006, ryr + 0.0006, pr, seg=14)
            c.bm_loft(bm, [sec_h, sec_b], fermer_debut=True, fermer_fin=True)

        # Collerette de base épousant le talon de la crosse
        sec_p0 = _sec_crosse_ovale(0.0630, -0.1045, 0.0168, 0.0178, 0.0208, math.radians(-12.0), seg=14)
        sec_p1 = _sec_crosse_ovale(0.0645, -0.1110, 0.0156, 0.0165, 0.0192, math.radians(-10.0), seg=14)
        sec_p2 = _sec_crosse_ovale(0.0655, -0.1145, 0.0110, 0.0118, 0.0145, math.radians(-8.0), seg=14)
        c.bm_loft(bm, [sec_p0, sec_p1, sec_p2], fermer_debut=True, fermer_fin=True)

    ct.ajouter_partie("Corps_Crosse", "Crosse_Laiton_Courbe", _crosse_laiton_courbe, "Laiton", bevel=0.0, lisse=True)

    def _crosse_pommeau_boussole(bm):
        # Médaillons boussole gravés + pommeau aiguille de boussole ciselé (arêtes nettes biseautées)
        for sx in (1, -1):
            c.bm_cyl(bm, 0.0062, sx * 0.0172, sx * 0.0190, (0.0490, -0.0530), seg=14, axe="X")
            for ang in (0, 90):
                M = (Matrix.Translation((sx * 0.0192, 0.0490, -0.0530))
                     @ Matrix.Rotation(math.radians(ang), 4, "X"))
                c.bm_boite(bm, (-0.0006, -0.0048, -0.0008), (0.0006, 0.0048, 0.0008), xform=M)
        # Anneau de boussole vertical sous le pommeau + aiguille facettée pointant vers le bas-arrière
        c.bm_anneau(bm, (0.0, 0.0665, -0.1168), 0.0058, 0.0034, 0.0032, axe="X", seg=14)
        c.bm_prisme(bm, [
            (0.0605, -0.1135), (0.0725, -0.1135), (0.0770, -0.1190),
            (0.0685, -0.1238), (0.0580, -0.1185),
        ], -0.0030, 0.0030)

    ct.ajouter_partie("Corps_Crosse", "Crosse_Pommeau", _crosse_pommeau_boussole, "Laiton", bevel=0.00025, bevel_seg=1)

    def _crosse_acier(bm):
        # Pivot argenté central 8 pans de chaque médaillon + axe d'aiguille du pommeau
        for sx in (1, -1):
            c.bm_vis(bm, (sx * 0.0194, 0.0490, -0.0530), axe="X", rayon=0.0018, prof=0.0012, seg=8)
            c.bm_vis(bm, (sx * 0.0032, 0.0665, -0.1168), axe="X", rayon=0.0018, prof=0.0010, seg=8)

    ct.ajouter_partie("Corps_Crosse", "Crosse_Acier", _crosse_acier, "Acier", bevel=0.0, lisse=False)

    # ============================================================== 5) CHIEN AIGUILLE D'HORLOGERIE (Chien) & DÉTENTE
    def _chien_acier(bm):
        # Corps mécanique du chien (modelé ABATTU autour d'AxeChien = (0, 0.021, 0.041))
        c.bm_prisme(bm, [
            (0.0145, 0.0345), (0.0265, 0.0345), (0.0330, 0.0500),
            (0.0285, 0.0645), (0.0195, 0.0650), (0.0110, 0.0570), (0.0125, 0.0450),
        ], -0.0036, 0.0036)

    ct.ajouter_partie("Chien", "Chien_Acier", _chien_acier, "Acier", bevel=0.0004, bevel_seg=1)

    def _chien_laiton(bm):
        # Crête fine en aiguille d'horlogerie avec anneau-oeil ajouré et pointe croissant
        pts_tige = [(0.0245, 0.0595), (0.0305, 0.0675), (0.0385, 0.0760), (0.0470, 0.0820)]
        _bm_arc_rect_yz(bm, pts_tige, 0.0026, 0.0020)
        # Anneau horloger caractéristique des aiguilles Breguet près du poucier
        c.bm_anneau(bm, (0.0, 0.0355, 0.0725), 0.0046, 0.0026, 0.0044, axe="X", seg=14)
        # Pointe poucier en losange effilé
        c.bm_prisme(bm, [
            (0.0410, 0.0765), (0.0495, 0.0805), (0.0485, 0.0835), (0.0390, 0.0805),
        ], -0.0032, 0.0032)

    ct.ajouter_partie("Chien", "Chien_Laiton", _chien_laiton, "Laiton", bevel=0.00025, bevel_seg=1)

    def _detente(bm):
        # Détente fine courbée en laiton (pivot AxeDetente = (0, -0.0075, 0.0115))
        pts_d = [
            (-0.0075, 0.0120), (-0.0072, 0.0040), (-0.0082, -0.0035),
            (-0.0112, -0.0102), (-0.0155, -0.0148),
        ]
        _bm_arc_rect_yz(bm, pts_d, 0.0024, 0.0022)

    ct.ajouter_partie("Detente", "Detente_Laiton", _detente, "Laiton", bevel=0.00035, bevel_seg=1)

    # ============================================================== 6) BARILLET ÉTOILÉ + 6 CARTOUCHES + GRUE
    ct.construire_barillet_complet(
        centre=(0.0, YC, ZC),
        r_cyl=R_CYL,
        longueur=L_CYL,
        mat_corps="Bleui",
        mat_detail="Laiton",
        mat_douille="Laiton",
        mat_ogive="Acier",
        mat_lueur="Lueur",
        style="star",
        segments_ext=18,
        y_tige_av=-0.126,
    )

    # 6 petits rivets étoilés laiton sur les ponts du barillet (détail luxe horloger)
    def _barillet_clous(bm):
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k + 30.0)
            px = (R_CYL * 1.005) * math.cos(ang)
            pz = ZC + (R_CYL * 1.005) * math.sin(ang)
            M = Matrix.Translation((px, YC, pz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0008, -0.0022, -0.0012), (0.0012, 0.0022, 0.0012), xform=M)

    ct.ajouter_partie("Barillet", "Barillet_Clous", _barillet_clous, "Laiton", bevel=0.0, lisse=False)

    # ============================================================== 7) ASTROLABE ARMILLAIRE ARTICULÉ (3 PIÈCES)
    # Centré EXACTEMENT sur AXE_ASTRO = (0.0, -0.1050, 0.0812) -> rayon max 0.0094 -> Z max <= 0.0908 < 0.092 !
    def _astrolabe_ext(bm):
        M_ext = (
            Matrix.Translation(AXE_ASTRO)
            @ Matrix.Rotation(math.radians(24.0), 4, "X")
            @ Matrix.Rotation(math.radians(16.0), 4, "Y")
        )
        # Anneau équatorial principal en laiton
        _bm_anneau_mat(bm, M_ext, r_ext=0.0094, r_int=0.0076, ep=0.0022, seg=20)
        # Fin cerclage méridien secondaire incliné à 75° solidaire de l'anneau extérieur
        M_ext2 = M_ext @ Matrix.Rotation(math.radians(78.0), 4, "X")
        _bm_anneau_mat(bm, M_ext2, r_ext=0.0090, r_int=0.0079, ep=0.0013, seg=18)
        # 4 index cardinaux pointant vers l'intérieur
        for k in range(4):
            a = k * math.pi * 0.5
            M_p = M_ext @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0.0072, 0.0, 0.0))
            c.bm_boite(bm, (-0.0012, -0.0006, -0.0007), (0.0008, 0.0006, 0.0007), xform=M_p)

    ct.ajouter_partie("Corps_Astrolabe_Ext", "Astrolabe_Ext", _astrolabe_ext, "Laiton", bevel=0.00018, bevel_seg=1)

    def _astrolabe_int(bm):
        M_int = (
            Matrix.Translation(AXE_ASTRO)
            @ Matrix.Rotation(math.radians(-34.0), 4, "X")
            @ Matrix.Rotation(math.radians(-26.0), 4, "Y")
        )
        # Anneau écliptique intérieur
        _bm_anneau_mat(bm, M_int, r_ext=0.0067, r_int=0.0052, ep=0.0018, seg=18)
        # Deux fines broches diamétrales maintenant l'étoile centrale
        for sx in (1, -1):
            M_pin = M_int @ Matrix.Translation((sx * 0.0038, 0.0, 0.0))
            c.bm_boite(bm, (-0.0016, -0.0005, -0.0005), (0.0016, 0.0005, 0.0005), xform=M_pin)

    ct.ajouter_partie("Corps_Astrolabe_Int", "Astrolabe_Int_Laiton", _astrolabe_int, "Laiton", bevel=0.00016, bevel_seg=1)

    def _astrolabe_int_acier(bm):
        M_int = (
            Matrix.Translation(AXE_ASTRO)
            @ Matrix.Rotation(math.radians(-34.0), 4, "X")
            @ Matrix.Rotation(math.radians(-26.0), 4, "Y")
            @ Matrix.Rotation(math.radians(90.0), 4, "Y")
        )
        _bm_anneau_mat(bm, M_int, r_ext=0.0056, r_int=0.0046, ep=0.0011, seg=16)

    ct.ajouter_partie("Corps_Astrolabe_Int", "Astrolabe_Int_Acier", _astrolabe_int_acier, "Acier", bevel=0.0, lisse=False)

    def _astrolabe_lueur(bm):
        # Petite étoile / cristal cyan bipyramidal au centre EXACT d'AXE_ASTRO
        c.bm_gemme(bm, AXE_ASTRO, rx=0.0023, ry=0.0025, rz=0.0023, seg=6)
        # 2 fines branches étoilées perpendiculaires (éclat d'étoile miniature)
        M_e = Matrix.Translation(AXE_ASTRO) @ Matrix.Rotation(math.radians(45.0), 4, "Y")
        c.bm_boite(bm, (-0.0031, -0.0004, -0.0004), (0.0031, 0.0004, 0.0004), xform=M_e)
        c.bm_boite(bm, (-0.0004, -0.0004, -0.0031), (0.0004, 0.0004, 0.0031), xform=M_e)

    ct.ajouter_partie("Corps_Astrolabe_Lueur", "Astrolabe_Etoile", _astrolabe_lueur, "Lueur", bevel=0.0, lisse=False)

    # ============================================================== 8) FINS FILETS STELLAIRES (Corps_Lueur)
    def _corps_lueur(bm):
        # Très fins filets cyan encastrés sur les flancs du pont supérieur (subtils, 1.0 mm)
        for sx in (1, -1):
            x0, x1 = (0.0124, 0.0134) if sx > 0 else (-0.0134, -0.0124)
            c.bm_boite(bm, (x0, -0.0430, 0.0744), (x1, 0.0060, 0.0754))
            # 3 micro-points stellaires le long des flancs du canon sextant
            for py in (-0.076, -0.132, -0.188):
                rad = 0.0110 if py > -0.10 else (0.0103 if py > -0.16 else 0.0096)
                c.bm_gemme(bm, (sx * (rad + 0.0004), py, ZB), 0.0007, 0.0020, 0.0009, seg=4)
            # 2 micro-points lumineux sur la face arrière des montants de hausse (aide ADS)
            c.bm_boite(bm, (sx * 0.0046, 0.0252, 0.0916), (sx * 0.0060, 0.0262, 0.0930))
        # Micro-point cyan sur le guidon (face vers le tireur, sous le sommet 0.0942)
        c.bm_boite(bm, (-0.0007, -0.2162, 0.0920), (0.0007, -0.2148, 0.0934))

    ct.ajouter_partie("Corps_Lueur", "Corps_Lueur", _corps_lueur, "Lueur", bevel=0.0, lisse=False)

    # ============================================================== 9) MARQUEURS OBLIGATOIRES + CUSTOM
    ct.poser_marqueurs_base(
        bout=(0.0, Y_BOUCHE, ZB),
        centre=(0.0, YC, ZC),
        visee=(0.0, 0.0285, VISEE_Z),
    )
    ct.marqueur("AxeAstrolabe", AXE_ASTRO)

    # ============================================================== 10) PIPELINE & DIAGNOSTIC ADS
    fiche = dict(
        corps=(54, 70, 128),
        mat_corps="SmoothPlastic",
        crosse=(44, 52, 86),
        mat_crosse="Fabric",
        detail=(228, 190, 102),
        accent=(110, 232, 255),
        lueur_rgb=(110, 232, 255),
        extra={
            "titre": "Astrolabe Céleste",
            "sousTitre": "L'Horlogerie Céleste",
            "piecesArticulees": ["Corps_Astrolabe_Ext", "Corps_Astrolabe_Int", "Corps_Astrolabe_Lueur"],
            "marqueursCustom": ["AxeAstrolabe"],
        },
    )
    objs = ct.executer_pipeline(fiche)

    # Contrôle mathématique automatique de la ligne de visée ADS (Z <= 0.0928 entre Y=0.01 et -0.21)
    max_z_ads = -1.0
    pire_piece = ""
    for nom, o in objs.items():
        if nom.startswith("Marqueur") or o.type != "MESH":
            continue
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            if -0.210 <= p.y <= 0.008 and abs(p.x) <= 0.016:
                if p.z > max_z_ads:
                    max_z_ads = p.z
                    pire_piece = f"{nom} @ ({p.x:.4f}, {p.y:.4f}, {p.z:.4f})"
    print(f"[Astral] Contrôle ADS (Y in [-0.210, 0.008]) : max Z = {max_z_ads:.4f} ({pire_piece})")
    for nm in ("Corps_Astrolabe_Ext", "Corps_Astrolabe_Int", "Corps_Astrolabe_Lueur"):
        zs = [(objs[nm].matrix_world @ v.co).z for v in objs[nm].data.vertices]
        print(f"[Astral] {nm:24s} Z in [{min(zs):.4f}, {max(zs):.4f}]")
    # Contrôle prise en main crosse & chien armé (-24°)
    c_pts = [objs["Corps_Crosse"].matrix_world @ v.co for v in objs["Corps_Crosse"].data.vertices]
    c_pris = [p for p in c_pts if abs(p.z - (-0.014)) < 0.008]
    print(
        f"[Astral] Crosse @ Z=-0.014 : X in [{min(p.x for p in c_pris):.4f}, {max(p.x for p in c_pris):.4f}], "
        f"Y in [{min(p.y for p in c_pris):.4f}, {max(p.y for p in c_pris):.4f}], Z_min={min(p.z for p in c_pts):.4f}"
    )
    a_ch = c.REF["AxeChien"]
    M_ck = Matrix.Translation(a_ch) @ Matrix.Rotation(-0.42, 4, "X") @ Matrix.Translation(-a_ch)
    ch_pts = [M_ck @ (objs["Chien"].matrix_world @ v.co) for v in objs["Chien"].data.vertices]
    print(f"[Astral] Chien armé (-24°) : Y max={max(p.y for p in ch_pts):.4f}, Z max={max(p.z for p in ch_pts):.4f}")


if __name__ == "__main__":
    construire()
