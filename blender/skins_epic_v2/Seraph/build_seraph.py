# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : SERAPH (« Reliquaire Séraphique / Porcelaine & Plumes d'Or »).

Silhouette 100 % sur mesure (radicalement distincte d'Astral) :
  - Canon ogival / arche de cathédrale effilé en porcelaine ivoire à quille courbe,
    fenêtres lancettes en émail saphir royal encadrées d'arches ogivales en or champagne,
    couronne de bouche calice gothique.
  - Deux fines plaques-plumes dorées articulées le long des flancs supérieurs du canon
    (Corps_Plume_G / Corps_Plume_D sur Marqueur_AxePlume_G / Marqueur_AxePlume_D) +
    fins filaments or solaire nichés SOUS chaque plume (Corps_Plume_Lueur_G / _D).
  - Arche/diadème doré séraphique fin (Corps_Halo sur Marqueur_AxeHalo) strictement sous
    Z = 0.092 au repos pour laisser la visée ADS à Z = 0.0942 100 % dégagée.
  - Carcasse reliquaire galbée en porcelaine ivoire, écussons saphir royal sertis d'or,
    pontet volute baroque gracieux en or ciselé.
  - Crosse col-de-cygne courbée en porcelaine ivoire avec plaques saphir incrustées,
    panneaux grip perlés et pommeau sceau ailé doré.
  - Chien plume courbée en or ciselé (modelé abattu, pivot 24° totalement dégagé).
  - Barillet cannelé (style='fluted') enrichi de 6 arches ogivales dorées + 6 cartouches + grue.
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
L_CYL = 0.0460         # longueur barillet
Y_BOUCHE = -0.2350     # bouche du canon
VISEE_Z = 0.0942       # ligne de mire ADS exacte

AXE_PLUME_G = Vector((0.0115, -0.1250, 0.0740))
AXE_PLUME_D = Vector((-0.0115, -0.1250, 0.0740))
AXE_HALO = Vector((0.0, -0.0800, 0.0820))


# ------------------------------------------------------------------ HELPERS SCULPTURAUX LOCAUX
def _xform_verts(verts, mat):
    for v in verts:
        v.co = mat @ v.co


def _bm_ruban_yz(bm, pts_yz, rx_list, rz_list, seg=8, fermer=True):
    """Balaye un profil elliptique / octogonal le long d'une courbe YZ sans aucun vrillage."""
    n = len(pts_yz)
    if n < 2:
        return []
    rxs = [float(rx_list)] * n if isinstance(rx_list, (int, float)) else list(rx_list)
    rzs = [float(rz_list)] * n if isinstance(rz_list, (int, float)) else list(rz_list)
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
        rx, rz = rxs[i], rzs[i]
        sec = []
        for k in range(seg):
            a = 2.0 * math.pi * k / seg
            sec.append((rx * math.cos(a), py + ny * rz * math.sin(a), pz + nz * rz * math.sin(a)))
        sections.append(sec)
    return c.bm_loft(bm, sections, fermer_debut=fermer, fermer_fin=fermer)


def _sec_ogive(y, z_centre, rx, z_haut, z_bas):
    """Section en arche ogivale de cathédrale (12 sommets symétriques dans le plan XZ).
    Sommet effilé en pointe gothique douce, flancs galbés, quille inférieure fuselée."""
    zm = z_centre
    zh = z_haut
    zb = z_bas
    # Ordre anti-horaire dans le plan XZ en regardant depuis -Y
    return [
        (0.0,        y, zh),
        (rx * 0.42,  y, zm + (zh - zm) * 0.68),
        (rx * 0.84,  y, zm + (zh - zm) * 0.30),
        (rx * 1.00,  y, zm),
        (rx * 0.90,  y, zm - (zm - zb) * 0.36),
        (rx * 0.56,  y, zm - (zm - zb) * 0.78),
        (0.0,        y, zb),
        (-rx * 0.56, y, zm - (zm - zb) * 0.78),
        (-rx * 0.90, y, zm - (zm - zb) * 0.36),
        (-rx * 1.00, y, zm),
        (-rx * 0.84, y, zm + (zh - zm) * 0.30),
        (-rx * 0.42, y, zm + (zh - zm) * 0.68),
    ]


def _sec_cygne(cy, cz, rx, ry_av, ry_ar, pitch_rad, seg=14):
    """Section galbée pour la crosse col-de-cygne en porcelaine (dos doux, flancs sculptés)."""
    cp, sp = math.cos(pitch_rad), math.sin(pitch_rad)
    pts = []
    for k in range(seg):
        a = 2.0 * math.pi * k / seg
        ca, sa = math.cos(a), math.sin(a)
        ly = sa * (ry_ar if sa >= 0 else ry_av)
        # Légère goutte d'eau : dos légèrement plus fin que l'avant
        taper = 0.88 if sa > 0.35 else 1.0
        lx = rx * ca * taper
        pts.append((lx, cy + ly * cp, cz + ly * sp))
    return pts


def _arche_gothique_x(bm, x_base, ep_x, y_centre, demi_y, z_bas, z_pointe, larg_cadre):
    """Dessine un cadre d'arche ogivale gothique en relief sur un flanc X (x_base vers x_base+ep_x)."""
    sx = 1.0 if ep_x >= 0 else -1.0
    x0 = min(x_base, x_base + ep_x)
    x1 = max(x_base, x_base + ep_x)
    # Montant avant, montant arrière + 2 segments d'ogive en pointe
    h_droit = z_bas + (z_pointe - z_bas) * 0.55
    # Arche bâtie en 4 segments nets pour un relief ciselé propre
    c.bm_boite(bm, (x0, y_centre - demi_y, z_bas), (x1, y_centre - demi_y + larg_cadre, h_droit))
    c.bm_boite(bm, (x0, y_centre + demi_y - larg_cadre, z_bas), (x1, y_centre + demi_y, h_droit))
    c.bm_boite(bm, (x0, y_centre - demi_y, z_bas), (x1, y_centre + demi_y, z_bas + larg_cadre))
    # Ogive avant (de y_centre-demi_y, h_droit vers y_centre, z_pointe)
    c.bm_prisme(bm, [
        (y_centre - demi_y, h_droit),
        (y_centre - demi_y + larg_cadre, h_droit),
        (y_centre, z_pointe - larg_cadre * 1.15),
        (y_centre, z_pointe),
    ], x0, x1)
    # Ogive arrière
    c.bm_prisme(bm, [
        (y_centre, z_pointe),
        (y_centre, z_pointe - larg_cadre * 1.15),
        (y_centre + demi_y - larg_cadre, h_droit),
        (y_centre + demi_y, h_droit),
    ], x0, x1)
    return sx


def _construire_plume_mesh(bm, sx, pivot, lueur_seulement=False):
    """Sculpte une plaque-plume dorée 3 barbes (ou son fin filament lueur niché dessous)
    alignée sur le flanc supérieur du canon (sx = +1 gauche, -1 droite)."""
    px, py, pz = pivot.x, pivot.y, pivot.z

    if lueur_seulement:
        # Fin filament d'or solaire niché SOUS la plume (épouse la courbe, invisible de face en ADS)
        pts_l = [
            (sx * 0.0102, py - 0.044, pz - 0.0052),
            (sx * 0.0108, py - 0.018, pz - 0.0028),
            (sx * 0.0114, py + 0.008, pz + 0.0002),
            (sx * 0.0124, py + 0.032, pz + 0.0036),
            (sx * 0.0134, py + 0.050, pz + 0.0062),
        ]
        c.bm_tube_courbe(bm, pts_l, [0.0007, 0.0010, 0.0011, 0.0010, 0.0006], seg=6, fermer=True)
        return

    # 1) Vane principale de la plume (loft 7 sections effilées en pointe avant et arrière,
    #    galbée le long du canon, strictement Z <= 0.0840)
    # Stations (t, x_in, x_out, y, z_bas, z_haut)
    stations = [
        (0.0, sx * 0.0106, sx * 0.0116, py - 0.060, pz - 0.0068, pz - 0.0046),  # pointe avant effilée
        (0.2, sx * 0.0112, sx * 0.0132, py - 0.036, pz - 0.0062, pz - 0.0004),
        (0.4, sx * 0.0116, sx * 0.0144, py - 0.012, pz - 0.0048, pz + 0.0032),
        (0.55, sx * 0.0118, sx * 0.0150, py + 0.008, pz - 0.0030, pz + 0.0056),
        (0.75, sx * 0.0126, sx * 0.0160, py + 0.030, pz - 0.0004, pz + 0.0076),
        (0.90, sx * 0.0138, sx * 0.0168, py + 0.048, pz + 0.0026, pz + 0.0092),
        (1.0, sx * 0.0152, sx * 0.0164, py + 0.062, pz + 0.0068, pz + 0.0096),  # pointe arrière relevée
    ]
    sections = []
    for _, xi, xo, yv, zb, zh in stations:
        zm = (zb + zh) * 0.5
        xm_out = xo + sx * 0.0006
        # Section losange/plume biseautée à 6 sommets
        sec = [
            (xi,     yv, zh),
            (xo,     yv, zm + (zh - zb) * 0.25),
            (xm_out, yv, zm),
            (xo,     yv, zm - (zh - zb) * 0.25),
            (xi,     yv, zb),
            (xi,     yv, zm),
        ]
        if sx < 0:
            sec = list(reversed(sec))
        sections.append(sec)
    c.bm_loft(bm, sections, fermer_debut=True, fermer_fin=True)

    # 2) Rachis central sculpté (tige centrale de la plume courant d'avant en arrière)
    pts_rachis = [
        (sx * 0.0114, py - 0.056, pz - 0.0056),
        (sx * 0.0136, py - 0.025, pz - 0.0022),
        (sx * 0.0148, py + 0.002, pz + 0.0012),
        (sx * 0.0162, py + 0.032, pz + 0.0044),
        (sx * 0.0166, py + 0.058, pz + 0.0082),
    ]
    c.bm_tube_courbe(bm, pts_rachis, [0.0007, 0.0011, 0.0012, 0.0010, 0.0006], seg=6, fermer=True)

    # 3) Deux barbes secondaires étagées vers l'arrière (signature plume d'ange sculptée !)
    for (dy0, dz0, dy1, dz1, dx_off) in (
        (0.016, -0.0015, 0.044, 0.0028, 0.0014),
        (-0.006, -0.0042, 0.024, -0.0006, 0.0011),
    ):
        pts_b = [
            (sx * (0.0124 + dx_off * 0.4), py + dy0, pz + dz0),
            (sx * (0.0142 + dx_off),       py + (dy0 + dy1) * 0.52, pz + (dz0 + dz1) * 0.52 - 0.0006),
            (sx * (0.0156 + dx_off),       py + dy1, pz + dz1),
        ]
        c.bm_tube_courbe(bm, pts_b, [0.0013, 0.0015, 0.0005], seg=6, fermer=True)

    # 4) Rosette-pivot dorée centrée sur Marqueur_AxePlume_G/D
    c.bm_cyl(bm, 0.0026, px, px + sx * 0.0040, (py, pz), seg=10, axe="X")


# ------------------------------------------------------------------ CONSTRUCTION PRINCIPALE
def construire():
    ct = c.ConstructeurEpic("Seraph")

    # ============================================================== 1) MATÉRIAUX PBR
    ct.mat("Porcelaine", c.mat_ceramique(
        "Seraph_Porcelaine", (236, 230, 218), (216, 206, 192),
        rugo=0.32, echelle=34.0, force_bump=0.04
    ))
    ct.mat("Or", c.mat_metal_brosse(
        "Seraph_Or", (234, 202, 116), (252, 234, 166),
        metal=0.90, rugo=0.33, echelle_grain=205.0, force_bump=0.05
    ))
    ct.mat("Saphir", c.mat_ceramique(
        "Seraph_Saphir", (52, 76, 138), (76, 108, 180),
        rugo=0.28, echelle=46.0, force_bump=0.04
    ))
    ct.mat("AcierChaud", c.mat_metal_brosse(
        "Seraph_AcierChaud", (182, 176, 166), (216, 210, 200),
        metal=0.86, rugo=0.36, echelle_grain=185.0, force_bump=0.05
    ))
    ct.mat("GripIvoire", c.mat_grip(
        "Seraph_GripIvoire", (214, 204, 188), (178, 166, 148),
        rugo=0.58, echelle=145.0, force_bump=0.15
    ))
    ct.mat("Lueur", c.mat_lueur("Seraph_Lueur", (255, 224, 118), force=3.6))

    # ============================================================== 2) CARCASSE RELIQUAIRE (Corps_Carcasse)
    def _carcasse_porcelaine(bm):
        # 2a) Montant avant galbé (raccord vers le canon ogival : Y = -0.064..-0.0435)
        c.bm_prisme(bm, [
            (-0.0435, 0.0725), (-0.0560, 0.0745), (-0.0650, 0.0680),
            (-0.0650, 0.0320), (-0.0560, 0.0175), (-0.0435, 0.0125),
        ], -0.0156, 0.0156)

        # 2b) Pont supérieur cathédrale au-dessus du barillet (Z = 0.0710..0.0815)
        # Profil légèrement bombé en voûte
        sec_p0 = [
            (0.0, 0.0255, 0.0818), (0.0085, 0.0255, 0.0798), (0.0132, 0.0255, 0.0755),
            (0.0128, 0.0255, 0.0710), (-0.0128, 0.0255, 0.0710), (-0.0132, 0.0255, 0.0755),
            (-0.0085, 0.0255, 0.0798),
        ]
        sec_p1 = [(x, -0.0455, z - (0.0006 if z > 0.078 else 0.0)) for (x, _, z) in sec_p0]
        c.bm_loft(bm, [sec_p0, sec_p1], fermer_debut=True, fermer_fin=True)

        # 2c) Rail inférieur sous barillet (passage libre sous-gauche +X vers AxeGrue !)
        c.bm_prisme(bm, [
            (-0.0455, 0.0215), (0.0110, 0.0215), (0.0140, 0.0110), (-0.0455, 0.0110),
        ], -0.0125, 0.0082)

        # 2d) Flancs arrière galbés (fente du chien libre X in [-0.0048, +0.0048])
        profil_ar = [
            (0.0076, 0.0115), (0.0076, 0.0748), (0.0235, 0.0805),
            (0.0355, 0.0735), (0.0435, 0.0560), (0.0475, 0.0410),
            (0.0390, 0.0210), (0.0190, 0.0075),
        ]
        c.bm_prisme(bm, profil_ar, 0.0048, 0.0158)
        c.bm_prisme(bm, profil_ar, -0.0158, -0.0048)

        # 2e) Bouclier de culasse central sous la fente du chien
        c.bm_prisme(bm, [
            (0.0076, 0.0115), (0.0076, 0.0545), (0.0140, 0.0545),
            (0.0150, 0.0340), (0.0320, 0.0245), (0.0365, 0.0155), (0.0170, 0.0085),
        ], -0.0052, 0.0052)

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Porcelaine", _carcasse_porcelaine, "Porcelaine", bevel=0.0009, bevel_seg=1)

    def _carcasse_saphir(bm):
        # Écussons ogivaux en émail saphir royal incrustés sur les flancs de carcasse
        ecusson = [
            (0.0135, 0.0210), (0.0135, 0.0440), (0.0240, 0.0545),
            (0.0345, 0.0440), (0.0325, 0.0240), (0.0230, 0.0175),
        ]
        for sx in (1, -1):
            x0, x1 = (0.0155, 0.0168) if sx > 0 else (-0.0168, -0.0155)
            c.bm_prisme(bm, ecusson, x0, x1)
            # Petite incrustation saphir losange sur le montant avant
            c.bm_prisme(bm, [
                (-0.0485, 0.0420), (-0.0545, 0.0510), (-0.0600, 0.0420), (-0.0545, 0.0330),
            ], x0, x1)

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Saphir", _carcasse_saphir, "Saphir", bevel=0.0003, bevel_seg=1)

    def _carcasse_or(bm):
        # Moulures dorées en filigrane encadrant les écussons saphir + nervure supérieure
        for sx in (1, -1):
            _arche_gothique_x(bm, sx * 0.0156, sx * 0.0018, 0.0240, 0.0112, 0.0185, 0.0568, 0.0020)
            # Filet doré sculpté le long du pont supérieur
            c.bm_boite(bm, (sx * 0.0124, -0.0455, 0.0752), (sx * 0.0142, 0.0235, 0.0782))
            # Galon doré sur l'épaule avant
            c.bm_boite(bm, (sx * 0.0154, -0.0620, 0.0625), (sx * 0.0170, -0.0445, 0.0655))

        # Loquet de barillet en feuille-plume dorée (flanc gauche +X uniquement)
        c.bm_prisme(bm, [
            (0.0085, 0.0535), (0.0180, 0.0510), (0.0255, 0.0555),
            (0.0220, 0.0615), (0.0140, 0.0610), (0.0085, 0.0575),
        ], 0.0160, 0.0192)

        # === HAUSSE ARRIÈRE CATHÉDRALE EN OR (cran large 6.4 mm parfaitement dégagé -> Z = 0.0942) ===
        c.bm_prisme(bm, [
            (0.0080, 0.0802), (0.0265, 0.0802), (0.0255, 0.0862), (0.0105, 0.0862),
        ], -0.0082, 0.0082)
        for sx in (1, -1):
            # Deux flèches gothiques écartées (X = ±0.0032..±0.0078, sommet exact Z = 0.0942)
            c.bm_prisme(bm, [
                (0.0110, 0.0858), (0.0258, 0.0858), (0.0250, VISEE_Z),
                (0.0195, VISEE_Z), (0.0135, 0.0902),
            ], sx * 0.0032, sx * 0.0078)

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Or", _carcasse_or, "Or", bevel=0.00035, bevel_seg=1)

    def _carcasse_pontet_volute(bm):
        # === PONTET VOLUTE BAROQUE GRACIEUX EN OR CISELÉ (lisse, sans biseau superflu) ===
        pts_volute = [
            (-0.0455, 0.0145), (-0.0500, 0.0040), (-0.0485, -0.0095),
            (-0.0410, -0.0205), (-0.0275, -0.0258), (-0.0110, -0.0265),
            (0.0020, -0.0205), (0.0095, -0.0080), (0.0135, 0.0075),
        ]
        _bm_ruban_yz(bm, pts_volute, 0.0042, 0.0024, seg=8, fermer=True)
        pts_curl1 = [
            (-0.0485, -0.0095), (-0.0550, -0.0115), (-0.0575, -0.0175),
            (-0.0535, -0.0225), (-0.0475, -0.0205),
        ]
        _bm_ruban_yz(bm, pts_curl1, 0.0024, 0.0017, seg=6, fermer=True)
        pts_curl2 = [
            (0.0020, -0.0205), (0.0085, -0.0235), (0.0130, -0.0195), (0.0115, -0.0140),
        ]
        _bm_ruban_yz(bm, pts_curl2, 0.0022, 0.0016, seg=6, fermer=True)

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Pontet", _carcasse_pontet_volute, "Or", bevel=0.0, lisse=True)

    def _carcasse_acier(bm):
        # Axes mécaniques et cabochons discrets en acier chaud
        for (py, pz) in ((0.0210, 0.0410), (0.0310, 0.0315), (-0.0545, 0.0255)):
            for sx in (1, -1):
                c.bm_vis(bm, (sx * 0.0168, py, pz), axe="X", rayon=0.0018, prof=0.0014, seg=8)
        c.bm_cyl(bm, 0.0028, 0.0068, 0.0086, (0.0, ZB), seg=10, axe="Y")

    ct.ajouter_partie("Corps_Carcasse", "Carcasse_Acier", _carcasse_acier, "AcierChaud", bevel=0.0, lisse=False)

    # ============================================================== 3) CANON OGIVAL CATHÉDRALE (Corps_Canon)
    def _canon_ogive_porcelaine(bm):
        # Carénage ogival de cathédrale en porcelaine ivoire (loft 6 sections effilées)
        # Section en ogive gothique douce : plus haute et profilée qu'un canon classique,
        # avec une quille inférieure galbée qui remonte gracieusement vers la bouche !
        stations = [
            # (y, rx, z_haut, z_bas)
            (-0.0440, 0.0134, 0.0792, 0.0335),
            (-0.0720, 0.0128, 0.0782, 0.0345),
            (-0.1150, 0.0122, 0.0772, 0.0365),
            (-0.1650, 0.0114, 0.0758, 0.0400),
            (-0.2080, 0.0106, 0.0742, 0.0445),
            (-0.2260, 0.0098, 0.0725, 0.0475),
        ]
        sections = [_sec_ogive(y, ZB, rx, zh, zb) for (y, rx, zh, zb) in stations]
        c.bm_loft(bm, sections, fermer_debut=True, fermer_fin=True)

    ct.ajouter_partie("Corps_Canon", "Canon_Porcelaine", _canon_ogive_porcelaine, "Porcelaine",
                      bevel=0.0004, bevel_seg=1, bevel_angle=48.0)

    def _canon_saphir(bm):
        # 4 panneaux vitraux lancettes en émail saphir royal incrustés sur les deux flancs du canon
        for i, yc in enumerate((-0.078, -0.114, -0.150, -0.186)):
            rx = 0.0125 - i * 0.00055
            z_b = 0.0435 + i * 0.0020
            z_h = 0.0645 - i * 0.0008
            for sx in (1, -1):
                x0 = sx * (rx - 0.0012)
                x1 = sx * (rx + 0.0003)
                c.bm_prisme(bm, [
                    (yc - 0.0105, z_b), (yc + 0.0105, z_b),
                    (yc + 0.0105, z_b + (z_h - z_b) * 0.58),
                    (yc, z_h),
                    (yc - 0.0105, z_b + (z_h - z_b) * 0.58),
                ], x0, x1)

    ct.ajouter_partie("Corps_Canon", "Canon_Saphir", _canon_saphir, "Saphir", bevel=0.0, lisse=False)

    def _canon_or_arches(bm):
        # 4 cadres d'arches ogivales ciselées + fleurons de bouche (facettes franches, zéro pillow-shading)
        for i, yc in enumerate((-0.078, -0.114, -0.150, -0.186)):
            rx = 0.0125 - i * 0.00055
            z_b = 0.0428 + i * 0.0020
            z_h = 0.0660 - i * 0.0008
            for sx in (1, -1):
                _arche_gothique_x(bm, sx * (rx - 0.0004), sx * 0.0013, yc, 0.0120, z_b, z_h, 0.0017)
        # 2 pointes fleuronnées + nervures latérales de la couronne de bouche
        c.bm_prisme(bm, [(-0.2240, 0.0470), (-0.2360, 0.0500), (-0.2290, 0.0525)], -0.0022, 0.0022)
        for sx in (1, -1):
            c.bm_boite(bm, (sx * 0.0096, -0.2335, ZB - 0.0016), (sx * 0.0116, -0.2210, ZB + 0.0016))

    ct.ajouter_partie("Corps_Canon", "Canon_Or_Arches", _canon_or_arches, "Or", bevel=0.0, lisse=False)

    def _canon_or_courbes(bm):
        # Arête dorsale dorée, quille inférieure courbe et couronne calice ogivale (surfaces galbées)
        pts_dors = [
            (-0.0445, 0.0800), (-0.0680, 0.0792), (-0.0800, 0.0772),
            (-0.0950, 0.0784), (-0.1550, 0.0768), (-0.2180, 0.0744),
        ]
        _bm_ruban_yz(bm, pts_dors, 0.0026, 0.0015, seg=6, fermer=True)

        pts_quille = [
            (-0.0450, 0.0332), (-0.0950, 0.0352), (-0.1550, 0.0390),
            (-0.2050, 0.0438), (-0.2280, 0.0478),
        ]
        _bm_ruban_yz(bm, pts_quille, 0.0036, 0.0018, seg=6, fermer=True)

        sec_m0 = _sec_ogive(-0.2200, ZB, 0.0110, 0.0746, 0.0462)
        sec_m1 = _sec_ogive(-0.2285, ZB, 0.0114, 0.0752, 0.0468)
        sec_m2 = _sec_ogive(-0.2325, ZB, 0.0098, 0.0732, 0.0488)
        c.bm_loft(bm, [sec_m0, sec_m1, sec_m2], fermer_debut=True, fermer_fin=True)

    ct.ajouter_partie("Corps_Canon", "Canon_Or_Courbes", _canon_or_courbes, "Or",
                      bevel=0.00025, bevel_seg=1, bevel_angle=48.0)

    def _canon_guidon_or(bm):
        # === GUIDON LANCETTE DORÉ (X=0, sommet EXACT Z = 0.0942, biseauté propre) ===
        c.bm_prisme(bm, [
            (-0.2105, 0.0725), (-0.2265, 0.0725), (-0.2255, 0.0772), (-0.2125, 0.0772),
        ], -0.0034, 0.0034)
        c.bm_prisme(bm, [
            (-0.2140, 0.0768), (-0.2250, 0.0768), (-0.2215, 0.0875),
            (-0.2185, VISEE_Z), (-0.2155, VISEE_Z), (-0.2160, 0.0860),
        ], -0.0010, 0.0010)

    ct.ajouter_partie("Corps_Canon", "Canon_Guidon", _canon_guidon_or, "Or", bevel=0.0003, bevel_seg=1)

    def _canon_acier_ame(bm):
        # Canon interne acier chaud + âme creuse profonde à la bouche (biseauté usiné)
        c.bm_anneau(bm, (0.0, -0.2305, ZB), 0.0082, 0.0052, 0.0105, axe="Y", seg=14)
        c.bm_cyl(bm, 0.0054, -0.2260, -0.2180, (0.0, ZB), seg=10, axe="Y")
        c.bm_anneau(bm, (0.0, -0.1225, ZC), 0.0058, 0.0042, 0.0075, axe="Y", seg=12)

    ct.ajouter_partie("Corps_Canon", "Canon_Acier", _canon_acier_ame, "AcierChaud", bevel=0.00025, bevel_seg=1)

    # ============================================================== 4) CROSSE COL-DE-CYGNE EN PORCELAINE + POMMEAU SCEAU AILÉ
    # Courbe en S gracieuse (col de cygne) enveloppant solidement Marqueur_Prise = (0, 0.028, -0.014)
    cygne_stations = [
        # (cy, cz, rx, ry_av, ry_ar, pitch_deg)
        (0.0320,  0.0220, 0.0148, 0.0155, 0.0185, -18.0),   # col haut cambré
        (0.0365,  0.0050, 0.0158, 0.0160, 0.0195, -21.0),   # étranglement élégant
        (0.0395, -0.0140, 0.0172, 0.0182, 0.0205, -22.0),   # niveau Marqueur_Prise (Y=0.028 dedans !)
        (0.0445, -0.0350, 0.0180, 0.0178, 0.0218, -23.0),   # galbe paume
        (0.0510, -0.0570, 0.0176, 0.0170, 0.0215, -24.0),
        (0.0585, -0.0790, 0.0168, 0.0165, 0.0210, -22.0),
        (0.0650, -0.0970, 0.0174, 0.0175, 0.0222, -17.0),   # évasement col-de-cygne vers l'arrière !
        (0.0695, -0.1105, 0.0182, 0.0185, 0.0235, -12.0),   # talon évasé gracieux
    ]

    def _crosse_porcelaine(bm):
        sections = [
            _sec_cygne(cy, cz, rx, rya, ryr, math.radians(p), seg=14)
            for (cy, cz, rx, rya, ryr, p) in cygne_stations
        ]
        c.bm_loft(bm, sections, fermer_debut=True, fermer_fin=True)

    ct.ajouter_partie("Corps_Crosse", "Crosse_Porcelaine", _crosse_porcelaine, "Porcelaine", bevel=0.0, lisse=True)

    def _crosse_grip_perle(bm):
        # Panneaux grip ivoire texturé discrètement sur la paume (confort + contraste PBR)
        sections = [
            _sec_cygne(cy, cz, rx + 0.0005, rya * 0.72, ryr * 0.72, math.radians(p), seg=12)
            for (cy, cz, rx, rya, ryr, p) in cygne_stations[2:6]
        ]
        c.bm_loft(bm, sections, fermer_debut=True, fermer_fin=True)

    ct.ajouter_partie("Corps_Crosse", "Crosse_Grip", _crosse_grip_perle, "GripIvoire", bevel=0.0, lisse=True)

    def _crosse_saphir(bm):
        # Plaques saphir royal en forme d'amande/lancette incrustées sur les deux flancs
        plaque_pts = [
            (0.0410, -0.0240), (0.0485, -0.0360), (0.0570, -0.0600),
            (0.0605, -0.0830), (0.0535, -0.0860), (0.0445, -0.0620),
            (0.0375, -0.0380),
        ]
        for sx in (1, -1):
            x0, x1 = (0.0170, 0.0188) if sx > 0 else (-0.0188, -0.0170)
            c.bm_prisme(bm, plaque_pts, x0, x1)

    ct.ajouter_partie("Corps_Crosse", "Crosse_Saphir", _crosse_saphir, "Saphir", bevel=0.00035, bevel_seg=1)

    def _crosse_or_et_pommeau(bm):
        # Nervures d'or en filigrane sur le dos et le devant du col-de-cygne
        pts_dos = [(cy + ryr * math.cos(math.radians(p)) * 0.96, cz + ryr * math.sin(math.radians(p)) * 0.96)
                   for (cy, cz, rx, rya, ryr, p) in cygne_stations]
        pts_av = [(cy - rya * math.cos(math.radians(p)) * 0.96, cz - rya * math.sin(math.radians(p)) * 0.96)
                  for (cy, cz, rx, rya, ryr, p) in cygne_stations]
        _bm_ruban_yz(bm, pts_dos, 0.0046, 0.0019, seg=6, fermer=True)
        _bm_ruban_yz(bm, pts_av, 0.0042, 0.0018, seg=6, fermer=True)

        # Cadre doré filigrane autour des plaques saphir
        for sx in (1, -1):
            pts_bord = [
                (sx * 0.0186, 0.0410, -0.0230),
                (sx * 0.0190, 0.0490, -0.0360),
                (sx * 0.0188, 0.0575, -0.0600),
                (sx * 0.0182, 0.0610, -0.0840),
                (sx * 0.0182, 0.0530, -0.0870),
                (sx * 0.0188, 0.0440, -0.0620),
                (sx * 0.0190, 0.0370, -0.0380),
                (sx * 0.0186, 0.0410, -0.0230),
            ]
            c.bm_tube_courbe(bm, pts_bord, 0.0011, seg=6, fermer=True)

        # === POMMEAU SCEAU AILÉ DORÉ (embase & plumes-volutes lisses) ===
        sec_b0 = _sec_cygne(0.0690, -0.1080, 0.0190, 0.0195, 0.0245, math.radians(-12.0), seg=14)
        sec_b1 = _sec_cygne(0.0705, -0.1145, 0.0176, 0.0180, 0.0228, math.radians(-10.0), seg=14)
        sec_b2 = _sec_cygne(0.0715, -0.1185, 0.0125, 0.0130, 0.0165, math.radians(-8.0), seg=14)
        c.bm_loft(bm, [sec_b0, sec_b1, sec_b2], fermer_debut=True, fermer_fin=True)

        for sx in (1, -1):
            for (z_off, y_ext, rad0) in ((0.0, 0.0925, 0.0024), (-0.0042, 0.0885, 0.0019)):
                pts_sp = [
                    (sx * 0.0125, 0.0690, -0.1130 + z_off),
                    (sx * 0.0162, 0.0805, -0.1110 + z_off),
                    (sx * 0.0135, y_ext,  -0.1045 + z_off),
                ]
                c.bm_tube_courbe(bm, pts_sp, [rad0, rad0 * 0.88, 0.0007], seg=6, fermer=True)

    ct.ajouter_partie("Corps_Crosse", "Crosse_Or", _crosse_or_et_pommeau, "Or", bevel=0.0, lisse=True)

    def _crosse_sceau_or(bm):
        # Médaillon sceau ciselé + cabochons latéraux dorés (biseautés propres)
        c.bm_cyl(bm, 0.0082, -0.1220, -0.1175, (0.0, 0.0715), seg=14, axe="Z")
        c.bm_anneau(bm, (0.0, 0.0715, -0.1215), 0.0086, 0.0062, 0.0020, axe="Z", seg=14)
        for sx in (1, -1):
            c.bm_cyl(bm, 0.0036, sx * 0.0184, sx * 0.0198, (0.0490, -0.0550), seg=12, axe="X")

    ct.ajouter_partie("Corps_Crosse", "Crosse_Sceau", _crosse_sceau_or, "Or", bevel=0.00025, bevel_seg=1)

    # ============================================================== 5) CHIEN PLUME COURBÉE (Chien) & DÉTENTE
    def _chien_acier(bm):
        # Corps interne mécanique du chien (modelé ABATTU autour d'AxeChien = (0, 0.021, 0.041))
        c.bm_prisme(bm, [
            (0.0145, 0.0345), (0.0265, 0.0345), (0.0335, 0.0495),
            (0.0280, 0.0640), (0.0195, 0.0645), (0.0110, 0.0565), (0.0125, 0.0450),
        ], -0.0035, 0.0035)

    ct.ajouter_partie("Chien", "Chien_Acier", _chien_acier, "AcierChaud", bevel=0.0004, bevel_seg=1)

    def _chien_plume_or(bm):
        # Crête en plume dorée courbée (lisse)
        pts_p = [(0.0235, 0.0585), (0.0300, 0.0695), (0.0385, 0.0785), (0.0475, 0.0825)]
        _bm_ruban_yz(bm, pts_p, 0.0034, 0.0024, seg=8, fermer=True)

    ct.ajouter_partie("Chien", "Chien_Or", _chien_plume_or, "Or", bevel=0.0, lisse=True)

    def _chien_barbes_or(bm):
        # 3 encoches/barbes de plume ciselées sur le dos du chien (biseautées nettes)
        for (py, pz, dy, dz) in (
            (0.0305, 0.0670, 0.0075, 0.0038),
            (0.0355, 0.0735, 0.0085, 0.0035),
            (0.0405, 0.0785, 0.0082, 0.0028),
        ):
            c.bm_prisme(bm, [
                (py, pz), (py + dy, pz + dz), (py + dy - 0.0022, pz + dz + 0.0024), (py - 0.0020, pz + 0.0024),
            ], -0.0038, 0.0038)

    ct.ajouter_partie("Chien", "Chien_Barbes", _chien_barbes_or, "Or", bevel=0.00025, bevel_seg=1)

    def _detente(bm):
        # Détente lancette dorée (pivot AxeDetente = (0, -0.0075, 0.0115))
        pts_d = [
            (-0.0075, 0.0120), (-0.0068, 0.0040), (-0.0078, -0.0038),
            (-0.0108, -0.0105), (-0.0148, -0.0152),
        ]
        _bm_ruban_yz(bm, pts_d, 0.0025, 0.0022, seg=6, fermer=True)

    ct.ajouter_partie("Detente", "Detente_Or", _detente, "Or", bevel=0.00035, bevel_seg=1)

    # ============================================================== 6) BARILLET À ARCHES OGIVALES + 6 CARTOUCHES + GRUE
    ct.construire_barillet_complet(
        centre=(0.0, YC, ZC),
        r_cyl=R_CYL,
        longueur=L_CYL,
        mat_corps="Porcelaine",
        mat_detail="Or",
        mat_douille="Or",
        mat_ogive="AcierChaud",
        mat_lueur="Lueur",
        style="fluted",
        segments_ext=18,
        y_tige_av=-0.122,
    )

    # 6 arches ogivales dorées ciselées sur le pourtour du barillet (signature cathédrale !)
    def _barillet_arches_or(bm):
        y_av = YC - L_CYL * 0.34
        y_ar = YC + L_CYL * 0.34
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k)
            px = (R_CYL * 1.008) * math.cos(ang)
            pz = ZC + (R_CYL * 1.008) * math.sin(ang)
            M = Matrix.Translation((px, YC, pz)) @ Matrix.Rotation(-ang, 4, "Y")
            # Deux montants d'ogive latéraux + pointe d'ogive orientée vers l'avant
            c.bm_boite(bm, (-0.0007, -0.0125, -0.0042), (0.0010, 0.0125, -0.0030), xform=M)
            c.bm_boite(bm, (-0.0007, -0.0125, 0.0030), (0.0010, 0.0125, 0.0042), xform=M)
            # Pointe ogivale avant (chevron vers -Y)
            M_p1 = M @ Matrix.Translation((0.0, -0.0145, 0.0018)) @ Matrix.Rotation(math.radians(32.0), 4, "X")
            M_p2 = M @ Matrix.Translation((0.0, -0.0145, -0.0018)) @ Matrix.Rotation(math.radians(-32.0), 4, "X")
            c.bm_boite(bm, (-0.0007, -0.0032, -0.0006), (0.0010, 0.0032, 0.0006), xform=M_p1)
            c.bm_boite(bm, (-0.0007, -0.0032, -0.0006), (0.0010, 0.0032, 0.0006), xform=M_p2)

    ct.ajouter_partie("Barillet", "Barillet_Arches_Or", _barillet_arches_or, "Or", bevel=0.0, lisse=False)

    # 6 petits cabochons saphir sur l'arrière des 6 arches du barillet
    def _barillet_saphir(bm):
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k)
            px = (R_CYL * 1.012) * math.cos(ang)
            pz = ZC + (R_CYL * 1.012) * math.sin(ang)
            M = Matrix.Translation((px, YC + 0.0105, pz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0006, -0.0022, -0.0018), (0.0009, 0.0022, 0.0018), xform=M)

    ct.ajouter_partie("Barillet", "Barillet_Saphir", _barillet_saphir, "Saphir", bevel=0.0, lisse=False)

    # ============================================================== 7) PLUMES ARTICULÉES + FILAMENTS + HALO
    # 7a) Corps_Plume_G & Corps_Plume_D (or ciselé facetté : reflets nets de plumes sculptées)
    ct.ajouter_partie(
        "Corps_Plume_G", "Plume_G_Or",
        lambda bm: _construire_plume_mesh(bm, +1.0, AXE_PLUME_G, lueur_seulement=False),
        "Or", bevel=0.0, lisse=False
    )
    ct.ajouter_partie(
        "Corps_Plume_D", "Plume_D_Or",
        lambda bm: _construire_plume_mesh(bm, -1.0, AXE_PLUME_D, lueur_seulement=False),
        "Or", bevel=0.0, lisse=False
    )

    # Petite incrustation saphir sertie près du pivot de chaque plume (cohérence reliquaire)
    for nom_grp, sx, piv in (("Corps_Plume_G", +1.0, AXE_PLUME_G), ("Corps_Plume_D", -1.0, AXE_PLUME_D)):
        ct.ajouter_partie(
            nom_grp, nom_grp + "_Saphir",
            lambda bm, sx=sx, piv=piv: c.bm_gemme(
                bm, (piv.x + sx * 0.0040, piv.y, piv.z), 0.0010, 0.0032, 0.0014, seg=4
            ),
            "Saphir", bevel=0.0, lisse=False
        )

    # 7b) Corps_Plume_Lueur_G & Corps_Plume_Lueur_D (fin filament or solaire niché SOUS chaque plume)
    ct.ajouter_partie(
        "Corps_Plume_Lueur_G", "Plume_Lueur_G",
        lambda bm: _construire_plume_mesh(bm, +1.0, AXE_PLUME_G, lueur_seulement=True),
        "Lueur", bevel=0.0, lisse=True
    )
    ct.ajouter_partie(
        "Corps_Plume_Lueur_D", "Plume_Lueur_D",
        lambda bm: _construire_plume_mesh(bm, -1.0, AXE_PLUME_D, lueur_seulement=True),
        "Lueur", bevel=0.0, lisse=True
    )

    # 7c) Corps_Halo : arche/diadème doré très fin en demi-arc encastré à l'arrière du pont supérieur
    # Centré sur AXE_HALO = (0.0, -0.0800, 0.0820), STRICTEMENT sous Z = 0.092 au repos !
    def _halo_or(bm):
        # Demi-arc elliptique incliné de -26° en arrière (large 25 mm en X, hauteur douce < 0.091)
        M_halo = Matrix.Translation(AXE_HALO) @ Matrix.Rotation(math.radians(-26.0), 4, "X")
        seg = 14
        rx_out, rz_out = 0.0126, 0.0076
        rx_in, rz_in = 0.0106, 0.0058
        ep = 0.0018
        sections = []
        for i in range(seg + 1):
            ang = math.radians(8.0 + 164.0 * i / seg)   # demi-arc ouvert de +X (8°) à -X (172°)
            ca, sa = math.cos(ang), math.sin(ang)
            # Petit pincement élégant au sommet (fleuron doux)
            p_out = Vector((rx_out * ca, 0.0, rz_out * sa))
            p_in = Vector((rx_in * ca, 0.0, rz_in * sa))
            p_mid = (p_out + p_in) * 0.5
            sec_loc = [
                p_out,
                p_mid + Vector((0.0, ep * 0.5, 0.0)),
                p_in,
                p_mid - Vector((0.0, ep * 0.5, 0.0)),
            ]
            sections.append([M_halo @ v for v in sec_loc])
        c.bm_loft(bm, sections, fermer_debut=True, fermer_fin=True)

        # 5 fins rayons solaires rayonnant autour de l'arche (tous strictement sous Z = 0.0912 !)
        for ang_deg, long_r in ((30.0, 0.0036), (56.0, 0.0034), (90.0, 0.0024), (124.0, 0.0034), (150.0, 0.0036)):
            a = math.radians(ang_deg)
            ca, sa = math.cos(a), math.sin(a)
            base = Vector((rx_out * ca, 0.0, rz_out * sa))
            dir_r = Vector((ca, 0.0, sa)).normalized()
            dir_t = Vector((-sa, 0.0, ca)).normalized()
            s0 = [
                M_halo @ (base - dir_t * 0.0008 + Vector((0.0, 0.0006, 0.0))),
                M_halo @ (base + dir_t * 0.0008 + Vector((0.0, 0.0006, 0.0))),
                M_halo @ (base + dir_t * 0.0008 - Vector((0.0, 0.0006, 0.0))),
                M_halo @ (base - dir_t * 0.0008 - Vector((0.0, 0.0006, 0.0))),
            ]
            tip = base + dir_r * long_r
            s1 = [
                M_halo @ (tip - dir_t * 0.0002 + Vector((0.0, 0.0002, 0.0))),
                M_halo @ (tip + dir_t * 0.0002 + Vector((0.0, 0.0002, 0.0))),
                M_halo @ (tip + dir_t * 0.0002 - Vector((0.0, 0.0002, 0.0))),
                M_halo @ (tip - dir_t * 0.0002 - Vector((0.0, 0.0002, 0.0))),
            ]
            c.bm_loft(bm, [s0, s1], fermer_debut=True, fermer_fin=True)

        # Deux embases-pivots latérales ancrant l'arche au pont supérieur
        for sx in (1, -1):
            p_emb = M_halo @ Vector((sx * 0.0114, 0.0, 0.0006))
            c.bm_cyl(bm, 0.0018, p_emb.x - 0.0010, p_emb.x + 0.0010, (p_emb.y, p_emb.z), seg=8, axe="X")

    ct.ajouter_partie("Corps_Halo", "Halo_Or", _halo_or, "Or", bevel=0.0, lisse=False)

    # ============================================================== 8) LUEURS SUBTILES DE VISÉE (Corps_Lueur)
    def _corps_lueur(bm):
        # Micro-perle or solaire sur le guidon + 2 micro-points sur la hausse arrière (ADS ultra propre)
        c.bm_boite(bm, (-0.0007, -0.2162, 0.0920), (0.0007, -0.2148, 0.0934))
        for sx in (1, -1):
            c.bm_boite(bm, (sx * 0.0048, 0.0252, 0.0916), (sx * 0.0062, 0.0262, 0.0930))
            # Très fin filet doré sous l'arête latérale du pont supérieur (0.8 mm)
            x0, x1 = (0.0130, 0.0138) if sx > 0 else (-0.0138, -0.0130)
            c.bm_boite(bm, (x0, -0.0420, 0.0738), (x1, 0.0060, 0.0746))

    ct.ajouter_partie("Corps_Lueur", "Corps_Lueur", _corps_lueur, "Lueur", bevel=0.0, lisse=False)

    # ============================================================== 9) MARQUEURS OBLIGATOIRES + CUSTOM
    ct.poser_marqueurs_base(
        bout=(0.0, Y_BOUCHE, ZB),
        centre=(0.0, YC, ZC),
        visee=(0.0, 0.0285, VISEE_Z),
    )
    ct.marqueur("AxePlume_G", AXE_PLUME_G)
    ct.marqueur("AxePlume_D", AXE_PLUME_D)
    ct.marqueur("AxeHalo", AXE_HALO)

    # ============================================================== 10) PIPELINE & DIAGNOSTIC ADS
    fiche = dict(
        corps=(236, 230, 218),
        mat_corps="SmoothPlastic",
        crosse=(236, 230, 218),
        mat_crosse="SmoothPlastic",
        detail=(234, 202, 116),
        accent=(255, 224, 118),
        lueur_rgb=(255, 224, 118),
        extra={
            "titre": "Reliquaire Séraphique",
            "sousTitre": "Porcelaine & Plumes d'Or",
            "piecesArticulees": [
                "Corps_Plume_G", "Corps_Plume_D",
                "Corps_Plume_Lueur_G", "Corps_Plume_Lueur_D",
                "Corps_Halo",
            ],
            "marqueursCustom": ["AxePlume_G", "AxePlume_D", "AxeHalo"],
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
            if -0.210 <= p.y <= 0.008 and abs(p.x) <= 0.018:
                if p.z > max_z_ads:
                    max_z_ads = p.z
                    pire_piece = f"{nom} @ ({p.x:.4f}, {p.y:.4f}, {p.z:.4f})"
    print(f"[Seraph] Contrôle ADS (Y in [-0.210, 0.008]) : max Z = {max_z_ads:.4f} ({pire_piece})")
    for nm in ("Corps_Halo", "Corps_Plume_G", "Corps_Plume_D", "Corps_Plume_Lueur_G", "Corps_Plume_Lueur_D"):
        zs = [(objs[nm].matrix_world @ v.co).z for v in objs[nm].data.vertices]
        print(f"[Seraph] {nm:24s} Z in [{min(zs):.4f}, {max(zs):.4f}]")
    # Contrôle prise en main crosse & chien armé (-24°)
    c_pts = [objs["Corps_Crosse"].matrix_world @ v.co for v in objs["Corps_Crosse"].data.vertices]
    c_pris = [p for p in c_pts if abs(p.z - (-0.014)) < 0.008]
    print(
        f"[Seraph] Crosse @ Z=-0.014 : X in [{min(p.x for p in c_pris):.4f}, {max(p.x for p in c_pris):.4f}], "
        f"Y in [{min(p.y for p in c_pris):.4f}, {max(p.y for p in c_pris):.4f}], Z_min={min(p.z for p in c_pts):.4f}"
    )
    a_ch = c.REF["AxeChien"]
    M_ck = Matrix.Translation(a_ch) @ Matrix.Rotation(-0.42, 4, "X") @ Matrix.Translation(-a_ch)
    ch_pts = [M_ck @ (objs["Chien"].matrix_world @ v.co) for v in objs["Chien"].data.vertices]
    print(f"[Seraph] Chien armé (-24°) : Y max={max(p.y for p in ch_pts):.4f}, Z max={max(p.z for p in ch_pts):.4f}")


if __name__ == "__main__":
    construire()
