# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : KITSUNE (« Renard de Porcelaine »)
Relique de Sanctuaire Laquée & Talisman Suspendu.

Silhouette 100 % originale :
  - Canon octogonal effilé en porcelaine blanche avec bande supérieure torii ajourée vermillon,
    bagues d'or sanctuaire et bélière dorée sous le canon.
  - Deux plaques-joues mobiles en masque de renard Kitsune (Corps_Joue_G / Corps_Joue_D).
  - Talisman ofuda papier/bois laqué & pompon doré suspendu en pendule (Corps_Ofuda).
  - Garde-front sculpté en oreilles de renard (porcelaine / vermillon / or) encadrant
    la mire arrière sans jamais obstruer la ligne ADS (Z = 0.0942).
  - Crosse galbée style poignée tsuka (bois laqué prune, tressage soie losange, menuki or,
    pommeau anneau d'or sanctuaire).
  - Pontet croissant calligraphique en or, chien griffe de renard abattu, barillet lanterne
    laquée vermillon & or.
"""
import os
import sys
import math
import bmesh
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import commun_epic_v2 as c


# ------------------------------------------------------------------ HELPERS SCULPTURAUX LOCAUX
def _tube_lisse(bm, points, rayons, seg=10, fermer=True):
    """Tube balayé par transport parallèle (zéro torsion même dans les courbes verticales)."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    if n < 2:
        return []
    rads = [float(rayons)] * n if isinstance(rayons, (int, float)) else list(rayons)
    tangs = []
    for i in range(n):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        tangs.append(t)

    ref = Vector((1, 0, 0)) if abs(tangs[0].z) > 0.9 else Vector((0, 0, 1))
    u = tangs[0].cross(ref).normalized()
    v = tangs[0].cross(u).normalized()

    sections = []
    for i, p in enumerate(pts):
        if i > 0:
            rot_q = tangs[i - 1].rotation_difference(tangs[i])
            u = (rot_q @ u).normalized()
            v = tangs[i].cross(u).normalized()
            u = v.cross(tangs[i]).normalized()
        r = rads[i]
        sec = [
            p + (u * math.cos(2.0 * math.pi * k / seg) + v * math.sin(2.0 * math.pi * k / seg)) * r
            for k in range(seg)
        ]
        sections.append(sec)
    return c.bm_loft(bm, sections, fermer_debut=fermer, fermer_fin=fermer)


def _ruban_ovale(bm, points, rx_list, rz_list, seg=10, fermer=True):
    """Tube à section elliptique (rx = largeur locale X, rz = hauteur locale perp) sans torsion."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    if n < 2:
        return []
    rxs = [float(rx_list)] * n if isinstance(rx_list, (int, float)) else list(rx_list)
    rzs = [float(rz_list)] * n if isinstance(rz_list, (int, float)) else list(rz_list)
    sections = []
    for i, p in enumerate(pts):
        if i == 0:
            t = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            t = (pts[-1] - pts[-2]).normalized()
        else:
            t = (pts[i + 1] - pts[i - 1]).normalized()
        u = Vector((1, 0, 0))
        v = t.cross(u).normalized()
        u = v.cross(t).normalized()
        rx, rz = rxs[i], rzs[i]
        sec = [
            p + u * (rx * math.cos(2.0 * math.pi * k / seg)) + v * (rz * math.sin(2.0 * math.pi * k / seg))
            for k in range(seg)
        ]
        sections.append(sec)
    return c.bm_loft(bm, sections, fermer_debut=fermer, fermer_fin=fermer)


def _sec_crosse_tsuka(yc, zc, rx, ry_av, ry_ar, tilt_rad, seg=12):
    """Section ovale ergonomique en goutte douce (avant plus arrondi, arrière légèrement pincé)."""
    pts = []
    ct, st = math.cos(tilt_rad), math.sin(tilt_rad)
    for k in range(seg):
        a = 2.0 * math.pi * k / seg
        ca, sa = math.cos(a), math.sin(a)
        x = rx * sa * (1.0 - 0.10 * ca)
        ry = ry_ar if ca >= 0.0 else ry_av
        d_local = ry * ca
        # Repère incliné dans le plan YZ
        y = yc + d_local * ct
        z = zc + d_local * st
        pts.append((x, y, z))
    return pts


def _sec_oreille(cx, cy, cz, ep_x, prof_y, orient_x=1.0, incl=0.22):
    """Section galbée en feuille d'oreille de renard (6 points, face interne légèrement concave)."""
    # orient_x = +1 pour oreille gauche (+X), -1 pour oreille droite (-X)
    s = orient_x
    ci, si = math.cos(incl * s), math.sin(incl * s)

    def _rot(dx, dy):
        return (cx + dx * ci - dy * si, cy + dx * si + dy * ci, cz)

    return [
        _rot(0.0, -prof_y),                  # arête avant affûtée
        _rot(s * ep_x * 0.95, -prof_y * 0.25),  # bombé externe avant
        _rot(s * ep_x * 1.05, prof_y * 0.35),   # bombé externe arrière
        _rot(s * ep_x * 0.20, prof_y),          # arête arrière
        _rot(-s * ep_x * 0.15, prof_y * 0.25),  # creux interne arrière
        _rot(-s * ep_x * 0.22, -prof_y * 0.35), # creux interne avant
    ]


# ------------------------------------------------------------------ CONSTRUCTION KITSUNE
def construire():
    k = c.ConstructeurEpic("Kitsune")

    # 1) Palette PBR Sanctuaire Kitsune (métal sombre >= 65/255, rugo métal >= 0.32)
    k.mat("Porcelaine", c.mat_ceramique(
        "Kitsune_Porcelaine", (238, 232, 224), (218, 209, 198), rugo=0.30, echelle=34.0, force_bump=0.03
    ))
    k.mat("Vermillon", c.mat_ceramique(
        "Kitsune_Vermillon", (198, 46, 56), (158, 30, 40), rugo=0.32, echelle=44.0, force_bump=0.04
    ))
    k.mat("Or", c.mat_metal_brosse(
        "Kitsune_Or", (226, 184, 92), (248, 226, 160), metal=0.90, rugo=0.34, echelle_grain=200.0, force_bump=0.05
    ))
    k.mat("Prune", c.mat_bois_laque(
        "Kitsune_Prune", (88, 44, 56), (58, 28, 38), rugo=0.44, echelle=34.0, force_bump=0.08
    ))
    k.mat("Soie", c.mat_grip(
        "Kitsune_Soie", (96, 42, 54), (62, 26, 36), rugo=0.66, echelle=175.0, force_bump=0.16
    ))
    k.mat("Papier", c.mat_ceramique(
        "Kitsune_Papier", (242, 233, 212), (222, 206, 180), rugo=0.58, echelle=68.0, force_bump=0.09
    ))
    k.mat("BronzeSombre", c.mat_metal_brosse(
        "Kitsune_BronzeSombre", (90, 74, 80), (132, 110, 118), metal=0.86, rugo=0.38, echelle_grain=190.0, force_bump=0.05
    ))
    k.mat("Lueur", c.mat_lueur("Kitsune_Lueur", (255, 76, 148), force=3.8))

    # ------------------------------------------------------------------ 2) CORPS_CANON
    # Canon octogonal effilé façon porcelaine de sanctuaire (axe bouche Z = 0.0600, Y = -0.0445..-0.236)
    def _canon_porcelaine(bm):
        secs = [
            c.sec_octogone(-0.0445, 0.0600, 0.0136, 0.0166, 0.30),
            c.sec_octogone(-0.0720, 0.0600, 0.0130, 0.0158, 0.30),
            c.sec_octogone(-0.1480, 0.0600, 0.0113, 0.0140, 0.30),
            c.sec_octogone(-0.2160, 0.0600, 0.0102, 0.0128, 0.30),
            c.sec_octogone(-0.2250, 0.0600, 0.0110, 0.0136, 0.30),
            c.sec_octogone(-0.2360, 0.0600, 0.0108, 0.0133, 0.32),
        ]
        c.bm_loft(bm, secs, fermer_debut=True, fermer_fin=True)

        # Sous-canon / carénage effilé abritant la tige d'éjection (ouvert côté +X au niveau de la tige)
        # Flanc droit (-X) et quille basse en porcelaine
        pts_quille = [
            (-0.0445, 0.0445), (-0.0445, 0.0360), (-0.1180, 0.0375),
            (-0.1580, 0.0410), (-0.1780, 0.0485), (-0.1250, 0.0490), (-0.0445, 0.0480),
        ]
        c.bm_prisme(bm, pts_quille, -0.0082, -0.0034)
        # Quille ventrale centrale sous la tige (Z <= 0.0428, libère la tige à Z=0.0465)
        pts_ventre = [
            (-0.0445, 0.0426), (-0.0445, 0.0362), (-0.1180, 0.0375),
            (-0.1560, 0.0405), (-0.1720, 0.0475), (-0.1220, 0.0432),
        ]
        c.bm_prisme(bm, pts_ventre, -0.0068, 0.0068)
        # Nez de sous-canon symétrique en avant de la tige d'éjection (Y < -0.122)
        secs_nez = [
            c.sec_octogone(-0.1230, 0.0442, 0.0072, 0.0062, 0.32),
            c.sec_octogone(-0.1550, 0.0448, 0.0066, 0.0054, 0.32),
            c.sec_octogone(-0.1780, 0.0490, 0.0048, 0.0036, 0.34),
        ]
        c.bm_loft(bm, secs_nez, fermer_debut=True, fermer_fin=True)

    def _canon_vermillon(bm):
        # Bande supérieure ventilée façon linteau torii (sommet Z <= 0.0830, bien sous 0.0928 !)
        pts_bande = [
            (-0.0460, 0.0825), (-0.2190, 0.0798), (-0.2220, 0.0772),
            (-0.2180, 0.0762), (-0.0460, 0.0785),
        ]
        c.bm_prisme(bm, pts_bande, -0.0046, 0.0046)
        # 5 piliers torii inclinés reliant la bande au canon (4 ajours élégants)
        for i, y_p in enumerate((-0.056, -0.094, -0.132, -0.170, -0.208)):
            z_top = 0.0790 - i * 0.00055
            pts_p = [
                (y_p + 0.0055, 0.0710), (y_p - 0.0045, 0.0710),
                (y_p - 0.0065, z_top), (y_p + 0.0035, z_top),
            ]
            c.bm_prisme(bm, pts_p, -0.0036, 0.0036)
        # Liseré vermillon sous la quille
        pts_l = [
            (-0.050, 0.0368), (-0.118, 0.0380), (-0.154, 0.0410),
            (-0.152, 0.0390), (-0.118, 0.0358), (-0.050, 0.0348),
        ]
        c.bm_prisme(bm, pts_l, -0.0038, 0.0038)
        # Micro-pointe vermillon sur la lame du guidon
        c.bm_boite(bm, (-0.0010, -0.2310, 0.0912), (0.0010, -0.2268, 0.0940))

    def _canon_or_sculpt(bm):
        # Filets latéraux dorés longeant la bande supérieure
        for s in (-1.0, 1.0):
            pts_f = [
                (-0.047, 0.0828), (-0.219, 0.0802),
                (-0.219, 0.0790), (-0.047, 0.0815),
            ]
            c.bm_prisme(bm, pts_f, s * 0.0044, s * 0.0054)

        # Guidon fin centré (en avant de Y = -0.22 ! Sommet exact Z = 0.0942)
        pts_socle = [
            (-0.2205, 0.0740), (-0.2355, 0.0740), (-0.2345, 0.0825), (-0.2215, 0.0835),
        ]
        c.bm_prisme(bm, pts_socle, -0.0038, 0.0038)
        pts_guidon = [
            (-0.2218, 0.0820), (-0.2338, 0.0820),
            (-0.2315, 0.0942), (-0.2265, 0.0942), (-0.2230, 0.0868),
        ]
        c.bm_prisme(bm, pts_guidon, -0.0012, 0.0012)

    def _canon_or_anneaux(bm):
        # 3 bagues octogonales ciselées en or sanctuaire (Kintsugi)
        bagues = [
            (-0.0520, -0.0595, 0.0144, 0.0174),
            (-0.1450, -0.1520, 0.0124, 0.0151),
            (-0.2190, -0.2265, 0.0119, 0.0146),
        ]
        for ya, yb, rx, rz in bagues:
            c.bm_loft(bm, [
                c.sec_octogone(ya, 0.0600, rx * 0.96, rz * 0.96, 0.30),
                c.sec_octogone(ya - 0.0012, 0.0600, rx, rz, 0.30),
                c.sec_octogone(yb + 0.0012, 0.0600, rx, rz, 0.30),
                c.sec_octogone(yb, 0.0600, rx * 0.96, rz * 0.96, 0.30),
            ], fermer_debut=True, fermer_fin=True)

        # Couronne dorée en bout de canon
        c.bm_anneau(bm, (0.0, -0.2355, 0.0600), 0.0104, 0.0062, 0.0024, axe="Y", seg=16)

        # Bélière porte-talisman en or sous le canon à Marqueur_AxeOfuda = (0.0, -0.155, 0.036)
        c.bm_cyl(bm, 0.0048, 0.0385, 0.0445, (0.0, -0.155), seg=10, axe="Z")
        c.bm_anneau(bm, (0.0, -0.155, 0.0368), 0.0044, 0.0022, 0.0024, axe="Y", seg=14)

        # Petits rivets d'or le long de la culasse de canon
        for s in (-1.0, 1.0):
            c.bm_vis(bm, (s * 0.0138, -0.0555, 0.0600), axe="X", rayon=0.0016, prof=0.0012, seg=8)
            c.bm_vis(bm, (s * 0.0118, -0.1485, 0.0600), axe="X", rayon=0.0014, prof=0.0012, seg=8)

    def _canon_ame(bm):
        # Âme sombre en retrait à la bouche (vrai canon creux)
        c.bm_anneau(bm, (0.0, -0.2335, 0.0600), 0.0064, 0.0048, 0.0060, axe="Y", seg=14)
        c.bm_cyl(bm, 0.0050, -0.2305, -0.2200, (0.0, 0.0600), seg=12, axe="Y")

    k.ajouter_partie("Corps_Canon", "Canon_Porcelaine", _canon_porcelaine, "Porcelaine", bevel=0.0005, bevel_seg=1)
    k.ajouter_partie("Corps_Canon", "Canon_Vermillon", _canon_vermillon, "Vermillon", bevel=0.0004, bevel_seg=1)
    k.ajouter_partie("Corps_Canon", "Canon_Or_Sculpt", _canon_or_sculpt, "Or", bevel=0.0003, bevel_seg=1)
    k.ajouter_partie("Corps_Canon", "Canon_Or_Anneaux", _canon_or_anneaux, "Or", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Canon", "Canon_Ame", _canon_ame, "BronzeSombre", bevel=0.0, lisse=True)

    # ------------------------------------------------------------------ 3) CORPS_CARCASSE
    # Carcasse porcelaine sculptée + garde-front oreilles de renard + cran U dégagé + pontet croissant
    def _carcasse_porcelaine(bm):
        # Pont supérieur (top strap) au-dessus du barillet (Z = 0.0725..0.0835, Y = -0.045..+0.024)
        # Deux flancs encadrant un canal central bas (Z = 0.0805) pour une visée cristalline
        for s in (-1.0, 1.0):
            pts_ts = [
                (-0.0450, 0.0725), (0.0235, 0.0725),
                (0.0255, 0.0832), (0.0100, 0.0838), (-0.0450, 0.0828),
            ]
            c.bm_prisme(bm, pts_ts, s * 0.0036, s * 0.0112)
        # Fond du canal supérieur
        c.bm_boite(bm, (-0.0040, -0.0450, 0.0725), (0.0040, 0.0110, 0.0805))

        # Pont avant de carcasse (jonction canon / fenêtre barillet, Y = -0.0445..-0.056)
        pts_av = [
            (-0.0445, 0.0210), (-0.0540, 0.0360), (-0.0540, 0.0740), (-0.0445, 0.0740),
        ]
        c.bm_prisme(bm, pts_av, -0.0126, 0.0126)

        # Bouclier arrière & corps de carcasse (Y = +0.0075..+0.042)
        # Partie basse pleine sous le canal du chien (Z = 0.012..0.042)
        pts_bas_ar = [
            (0.0075, 0.0120), (0.0320, 0.0120), (0.0440, 0.0360),
            (0.0470, 0.0455), (0.0360, 0.0495), (0.0260, 0.0460),
            (0.0075, 0.0460),
        ]
        c.bm_prisme(bm, pts_bas_ar, -0.0135, 0.0135)

        # Joues supérieures arrière gauche/droite (laissent un canal central libre |X|<0.0048 pour le chien!)
        for s in (-1.0, 1.0):
            pts_joue_ar = [
                (0.0075, 0.0430), (0.0285, 0.0430), (0.0330, 0.0540),
                (0.0265, 0.0785), (0.0075, 0.0785),
            ]
            c.bm_prisme(bm, pts_joue_ar, s * 0.0048, s * 0.0142)

        # Cloison avant du canal du chien (bouclier mince derrière le barillet à Y = 0.0075..0.0115)
        c.bm_boite(bm, (-0.0052, 0.0075, 0.0420), (0.0052, 0.0115, 0.0740))

        # Plancher sous-barillet (Z = 0.011..0.0215, côté +X échancré pour la grue et le basculement!)
        pts_plancher = [
            (-0.0450, 0.0115), (0.0100, 0.0115), (0.0100, 0.0215), (-0.0450, 0.0215),
        ]
        c.bm_prisme(bm, pts_plancher, -0.0118, 0.0045)
        # Petit logement de pivot de grue à l'avant (+X)
        c.bm_cyl(bm, 0.0058, -0.0540, -0.0440, (0.0065, 0.0205), seg=12, axe="Y")

        # Épaulement droit discret sous le barillet (X = -0.012..-0.015, n'entrave pas l'ouverture +X)
        pts_berceau_d = [
            (-0.0450, 0.0155), (0.0080, 0.0155), (0.0080, 0.0255), (-0.0450, 0.0255),
        ]
        c.bm_prisme(bm, pts_berceau_d, -0.0142, -0.0108)

        # ---- GARDE-FRONT SCULPTÉ EN OREILLES DE RENARD (Signature Kitsune !) ----
        # Positionné en X = ±0.017, pointant vers l'arrière et le haut, encadrant la mire SANS
        # jamais obstruer le centre ADS ni dépasser Z=0.0928 avant Y = +0.014 !
        for s in (-1.0, 1.0):
            secs_or = [
                _sec_oreille(s * 0.0146, 0.0120, 0.0735, 0.0036, 0.0105, s, 0.16),
                _sec_oreille(s * 0.0160, 0.0155, 0.0815, 0.0035, 0.0098, s, 0.19),
                _sec_oreille(s * 0.0175, 0.0205, 0.0895, 0.0031, 0.0082, s, 0.22),
                _sec_oreille(s * 0.0192, 0.0265, 0.0975, 0.0024, 0.0058, s, 0.25),
                _sec_oreille(s * 0.0210, 0.0325, 0.1045, 0.0014, 0.0028, s, 0.27),
                _sec_oreille(s * 0.0218, 0.0358, 0.1072, 0.0005, 0.0009, s, 0.28),
            ]
            c.bm_loft(bm, secs_or, fermer_debut=True, fermer_fin=True)

        # Embase + fond du cran de mire arrière en U dégagé (Y = +0.013..+0.024, au-dessus du chien!)
        c.bm_boite(bm, (-0.0042, 0.0135, 0.0842), (0.0042, 0.0235, 0.0885))
        for s in (-1.0, 1.0):
            c.bm_boite(bm, (s * 0.0038, 0.0135, 0.0825), (s * 0.0080, 0.0235, 0.0948))

    def _carcasse_vermillon(bm):
        # Creux laqué vermillon à l'intérieur des deux oreilles de renard (très lisible en FPS & 3/4)
        for s in (-1.0, 1.0):
            secs_in = [
                _sec_oreille(s * 0.0152, 0.0152, 0.0815, 0.0014, 0.0062, s, 0.19),
                _sec_oreille(s * 0.0167, 0.0202, 0.0892, 0.0012, 0.0050, s, 0.22),
                _sec_oreille(s * 0.0185, 0.0260, 0.0968, 0.0009, 0.0032, s, 0.25),
                _sec_oreille(s * 0.0198, 0.0305, 0.1018, 0.0005, 0.0012, s, 0.27),
            ]
            # Décale légèrement vers l'intérieur (-s * 0.0008) pour apparaître dans le creux interne
            secs_in = [[(p[0] - s * 0.0010, p[1] - 0.0006, p[2]) for p in sec] for sec in secs_in]
            c.bm_loft(bm, secs_in, fermer_debut=True, fermer_fin=True)

        # Plaques latérales laquées vermillon en motif flamme-sanctuaire sur les flancs arrière
        for s in (-1.0, 1.0):
            pts_fl = [
                (0.0105, 0.0260), (0.0295, 0.0280), (0.0320, 0.0420),
                (0.0240, 0.0560), (0.0110, 0.0520),
            ]
            c.bm_prisme(bm, pts_fl, s * 0.0136, s * 0.0152)

        # Petits panneaux vermillon sur le pont avant (encadrant les yeux lumineux)
        for s in (-1.0, 1.0):
            pts_av_v = [
                (-0.0460, 0.0560), (-0.0640, 0.0590), (-0.0620, 0.0720), (-0.0460, 0.0735),
            ]
            c.bm_prisme(bm, pts_av_v, s * 0.0124, s * 0.0140)

    def _carcasse_or_sculpt(bm):
        # Garniture dorée du cran de mire arrière (piliers gauche/droite, centre totalement ouvert!)
        for s in (-1.0, 1.0):
            c.bm_boite(bm, (s * 0.0036, 0.0130, 0.0932), (s * 0.0084, 0.0240, 0.0952))
            c.bm_boite(bm, (s * 0.0036, 0.0130, 0.0822), (s * 0.0044, 0.0238, 0.0950))

        # Loquet de déverrouillage du barillet (flanc gauche +X)
        pts_loq = [
            (0.0130, 0.0410), (0.0255, 0.0425), (0.0270, 0.0495), (0.0140, 0.0485),
        ]
        c.bm_prisme(bm, pts_loq, 0.0140, 0.0172)

    def _carcasse_or_details(bm):
        # Pontet croissant gracieux en or sanctuaire (dégagé autour de la détente)
        pts_pontet = [
            (0.0, 0.0145, -0.0245),
            (0.0, 0.0055, -0.0295),
            (0.0, -0.0080, -0.0325),
            (0.0, -0.0235, -0.0315),
            (0.0, -0.0345, -0.0235),
            (0.0, -0.0398, -0.0090),
            (0.0, -0.0405, 0.0060),
            (0.0, -0.0385, 0.0145),
        ]
        _ruban_ovale(bm, pts_pontet,
                     [0.0044, 0.0036, 0.0030, 0.0028, 0.0030, 0.0034, 0.0038, 0.0046],
                     [0.0026, 0.0022, 0.0020, 0.0020, 0.0021, 0.0023, 0.0026, 0.0030],
                     seg=8, fermer=True)
        # Fleuron calligraphique sous le croissant du pontet
        c.bm_gemme(bm, (0.0, -0.0155, -0.0352), 0.0026, 0.0065, 0.0024, seg=6)

        # Arête dorsale dorée le long de chaque oreille de renard
        for s in (-1.0, 1.0):
            pts_ar = [
                (s * 0.0160, 0.0105, 0.0745),
                (s * 0.0176, 0.0155, 0.0825),
                (s * 0.0192, 0.0215, 0.0908),
                (s * 0.0209, 0.0280, 0.0992),
                (s * 0.0222, 0.0352, 0.1066),
            ]
            _tube_lisse(bm, pts_ar, [0.0014, 0.0013, 0.0012, 0.0010, 0.0006], seg=6, fermer=True)

        # Filet d'or sur la queue de castor (beavertail)
        pts_bv = [
            (0.0, 0.0280, 0.0480),
            (0.0, 0.0385, 0.0490),
            (0.0, 0.0472, 0.0452),
            (0.0, 0.0455, 0.0375),
        ]
        _ruban_ovale(bm, pts_bv, [0.0095, 0.0090, 0.0082, 0.0078], [0.0018, 0.0017, 0.0015, 0.0016], seg=8)

        # Vis dorées 8 pans sur les flancs de carcasse (axes mécaniques visibles)
        for s in (-1.0, 1.0):
            c.bm_vis(bm, (s * 0.0148, 0.0210, 0.0410), axe="X", rayon=0.0022, prof=0.0016, seg=8)
            c.bm_vis(bm, (s * 0.0146, 0.0155, 0.0245), axe="X", rayon=0.0019, prof=0.0014, seg=8)
            c.bm_vis(bm, (s * 0.0136, -0.0480, 0.0360), axe="X", rayon=0.0018, prof=0.0014, seg=8)

    k.ajouter_partie("Corps_Carcasse", "Carcasse_Porcelaine", _carcasse_porcelaine, "Porcelaine", bevel=0.0005, bevel_seg=1)
    k.ajouter_partie("Corps_Carcasse", "Carcasse_Vermillon", _carcasse_vermillon, "Vermillon", bevel=0.0003, bevel_seg=1)
    k.ajouter_partie("Corps_Carcasse", "Carcasse_Or_Sculpt", _carcasse_or_sculpt, "Or", bevel=0.0003, bevel_seg=1)
    k.ajouter_partie("Corps_Carcasse", "Carcasse_Or_Details", _carcasse_or_details, "Or", bevel=0.0, lisse=True)

    # ------------------------------------------------------------------ 4) CORPS_CROSSE (TSUKA + ANNEAU D'OR)
    # Enveloppe proprement Marqueur_Prise = (0.0, 0.0280, -0.0140) -> Z = -0.105, Y = 0.072
    def _crosse_prune(bm):
        # 9 sections ergonomiques galbées façon tsuka japonais
        profil = [
            # (yc,    zc,     rx,     ry_av,  ry_ar,  tilt_deg)
            (0.0205,  0.0175, 0.0130, 0.0145, 0.0160, 18.0),
            (0.0235,  0.0030, 0.0138, 0.0155, 0.0172, 20.0),
            (0.0280, -0.0140, 0.0146, 0.0168, 0.0185, 22.0),  # Exactement autour de Marqueur_Prise !
            (0.0345, -0.0315, 0.0144, 0.0165, 0.0182, 23.0),
            (0.0420, -0.0495, 0.0139, 0.0160, 0.0176, 24.0),
            (0.0500, -0.0675, 0.0135, 0.0156, 0.0172, 24.0),
            (0.0585, -0.0835, 0.0132, 0.0155, 0.0172, 25.0),
            (0.0655, -0.0975, 0.0136, 0.0162, 0.0178, 25.0),
            (0.0682, -0.1025, 0.0124, 0.0145, 0.0160, 25.0),
        ]
        secs = [_sec_crosse_tsuka(yc, zc, rx, rya, ryr, math.radians(td), seg=12)
                for (yc, zc, rx, rya, ryr, td) in profil]
        c.bm_loft(bm, secs, fermer_debut=True, fermer_fin=True)

    def _crosse_soie(bm):
        # Tressage tsuka-ito : 5 bandes losanges croisées enveloppant le bois laqué prune
        p0 = Vector((0.0, 0.0235, 0.0010))
        p1 = Vector((0.0, 0.0635, -0.0920))
        axe = (p1 - p0).normalized()
        perp_yz = Vector((0.0, -axe.z, axe.y)).normalized()

        for i in range(5):
            t_mid = (i + 0.5) / 5.0
            c_mid = p0.lerp(p1, t_mid)
            rx = 0.0153 - 0.0010 * abs(t_mid - 0.35)
            ry = 0.0179 - 0.0008 * abs(t_mid - 0.35)
            for signe_diag in (-1.0, 1.0):
                pts_r = []
                for step in range(11):
                    a = 2.0 * math.pi * step / 10.0
                    decal_axe = signe_diag * 0.0074 * math.cos(a)
                    px = rx * math.sin(a)
                    p_yz = c_mid + perp_yz * (ry * math.cos(a)) + axe * decal_axe
                    pts_r.append((px, p_yz.y, p_yz.z))
                _tube_lisse(bm, pts_r, 0.0018, seg=5, fermer=True)

    def _crosse_or(bm):
        # Virole supérieure (fuchi) en or au sommet de la crosse
        s_top1 = _sec_crosse_tsuka(0.0212, 0.0145, 0.0146, 0.0160, 0.0176, math.radians(19.0), seg=12)
        s_top2 = _sec_crosse_tsuka(0.0228, 0.0080, 0.0150, 0.0164, 0.0180, math.radians(20.0), seg=12)
        c.bm_loft(bm, [s_top1, s_top2], fermer_debut=True, fermer_fin=True)

        # Calotte inférieure (kashira) en or + bélière + POMMEAU ANNEAU D'OR SANCTUAIRE
        s_bot1 = _sec_crosse_tsuka(0.0645, -0.0955, 0.0148, 0.0174, 0.0190, math.radians(25.0), seg=12)
        s_bot2 = _sec_crosse_tsuka(0.0685, -0.1030, 0.0136, 0.0160, 0.0172, math.radians(25.0), seg=12)
        s_bot3 = _sec_crosse_tsuka(0.0702, -0.1060, 0.0085, 0.0095, 0.0102, math.radians(25.0), seg=12)
        c.bm_loft(bm, [s_bot1, s_bot2, s_bot3], fermer_debut=True, fermer_fin=True)

        # Anneau d'or suspendu au pommeau (très distinctif en profil et vitrine, Z min ~ -0.1215)
        c.bm_cyl(bm, 0.0038, -0.1080, -0.1030, (0.0, 0.0705), seg=10, axe="Z")
        c.bm_anneau(bm, (0.0, 0.0720, -0.1132), 0.0084, 0.0050, 0.0030, axe="X", seg=16)

        # 2 médaillons menuki (petits joyaux renard dorés) sur les flancs de la crosse
        for s in (-1.0, 1.0):
            c.bm_gemme(bm, (s * 0.0150, 0.0435, -0.0505), 0.0018, 0.0055, 0.0075, seg=6)
            c.bm_vis(bm, (s * 0.0142, 0.0655, -0.0980), axe="X", rayon=0.0016, prof=0.0014, seg=8)

    def _crosse_vermillon(bm):
        # Liséré vermillon sous le fuchi et au-dessus du kashira
        s1 = _sec_crosse_tsuka(0.0230, 0.0075, 0.0153, 0.0168, 0.0184, math.radians(20.0), seg=12)
        s2 = _sec_crosse_tsuka(0.0242, 0.0040, 0.0151, 0.0166, 0.0182, math.radians(20.0), seg=12)
        c.bm_loft(bm, [s1, s2], fermer_debut=True, fermer_fin=True)

        sb1 = _sec_crosse_tsuka(0.0630, -0.0922, 0.0151, 0.0176, 0.0192, math.radians(25.0), seg=12)
        sb2 = _sec_crosse_tsuka(0.0645, -0.0955, 0.0151, 0.0176, 0.0192, math.radians(25.0), seg=12)
        c.bm_loft(bm, [sb1, sb2], fermer_debut=True, fermer_fin=True)

    k.ajouter_partie("Corps_Crosse", "Crosse_Prune", _crosse_prune, "Prune", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Crosse", "Crosse_Soie", _crosse_soie, "Soie", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Crosse", "Crosse_Or", _crosse_or, "Or", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Crosse", "Crosse_Vermillon", _crosse_vermillon, "Vermillon", bevel=0.0, lisse=True)

    # ------------------------------------------------------------------ 5) BARILLET LANTERNE + 6 CARTOUCHES + GRUE
    k.construire_barillet_complet(
        centre=(0.0, -0.0185, 0.0465),
        r_cyl=0.0215,
        longueur=0.0456,
        mat_corps="Vermillon",
        mat_detail="Or",
        mat_douille="Or",
        mat_ogive="BronzeSombre",
        mat_lueur="Lueur",
        style="fluted",
        segments_ext=18,
        y_tige_av=-0.118,
    )

    # Touche porcelaine lanterne sur les côtes du barillet (ajoute le contraste blanc-vermillon-or!)
    def _barillet_porcelaine_lanterne(bm):
        cx, cy, cz = 0.0, -0.0185, 0.0465
        for k_idx in range(6):
            ang = math.radians(90.0 - 60.0 * k_idx + 30.0)
            px = cx + 0.0212 * math.cos(ang)
            pz = cz + 0.0212 * math.sin(ang)
            M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0014, -0.0135, -0.0014), (0.0016, 0.0135, 0.0014), xform=M)

    k.ajouter_partie("Barillet", "Barillet_Lanterne_Porcelaine", _barillet_porcelaine_lanterne,
                     "Porcelaine", bevel=0.0, lisse=False)

    # ------------------------------------------------------------------ 6) CHIEN (ABATTU) & DETENTE
    # Chien pivot : Marqueur_AxeChien = (0.0, 0.0210, 0.0410), dégagé pour pivoter -24° vers l'arrière
    def _chien_corps(bm):
        pts = [
            (0.0145, 0.0360), (0.0265, 0.0365), (0.0285, 0.0525),
            (0.0315, 0.0680), (0.0405, 0.0775), (0.0380, 0.0815),
            (0.0255, 0.0750), (0.0175, 0.0655), (0.0085, 0.0600),
            (0.0095, 0.0550), (0.0140, 0.0475),
        ]
        c.bm_prisme(bm, pts, -0.0034, 0.0034)
        c.bm_cyl(bm, 0.0044, -0.0040, 0.0040, (0.0210, 0.0410), seg=10, axe="X")

    def _chien_or(bm):
        # Crête de pouce dorée recourbée en griffe de renard
        pts_sp = [
            (0.0280, 0.0745), (0.0385, 0.0815), (0.0415, 0.0778), (0.0330, 0.0705),
        ]
        c.bm_prisme(bm, pts_sp, -0.0040, 0.0040)
        # Nez percuteur
        c.bm_cyl(bm, 0.0016, 0.0052, 0.0105, (0.0, 0.0580), seg=8, axe="Y")

    k.ajouter_partie("Chien", "Chien_Corps", _chien_corps, "BronzeSombre", bevel=0.0003, bevel_seg=1)
    k.ajouter_partie("Chien", "Chien_Or", _chien_or, "Or", bevel=0.0002, bevel_seg=1)

    # Détente pivot : Marqueur_AxeDetente = (0.0, -0.0075, 0.0115)
    def _detente(bm):
        pts = [
            (-0.0110, 0.0135), (-0.0040, 0.0135), (-0.0045, 0.0030),
            (-0.0095, -0.0085), (-0.0165, -0.0185), (-0.0195, -0.0170),
            (-0.0135, -0.0065), (-0.0105, 0.0045),
        ]
        c.bm_prisme(bm, pts, -0.0024, 0.0024)
        c.bm_cyl(bm, 0.0032, -0.0030, 0.0030, (-0.0075, 0.0115), seg=10, axe="X")

    k.ajouter_partie("Detente", "Detente_Or", _detente, "Or", bevel=0.0003, bevel_seg=1)

    # ------------------------------------------------------------------ 7) PIÈCES ARTICULÉES DÉDIÉES KITSUNE
    # 7a) Corps_Ofuda : Talisman papier/bois laqué & pompon doré suspendu à (0.0, -0.155, 0.036)
    def _ofuda_papier(bm):
        # Plaquette ofuda rectangulaire avec échancrures cérémonielles en haut
        pts_pap = [
            (-0.1618, -0.0205), (-0.1482, -0.0205),
            (-0.1482,  0.0235), (-0.1502,  0.0265), (-0.1488,  0.0290),
            (-0.1612,  0.0290), (-0.1598,  0.0265), (-0.1618,  0.0235),
        ]
        c.bm_prisme(bm, pts_pap, -0.0010, 0.0010)

    def _ofuda_vermillon(bm):
        # Barrette haute & basse en bois laqué vermillon
        c.bm_boite(bm, (-0.0020, -0.1632, 0.0282), (0.0020, -0.1468, 0.0314))
        c.bm_boite(bm, (-0.0018, -0.1628, -0.0222), (0.0018, -0.1472, -0.0195))
        # Cadre & calligraphie sceau sacré en relief sur les 2 faces (+X et -X)
        for s in (-1.0, 1.0):
            x0, x1 = s * 0.0010, s * 0.0015
            # Bordures latérales
            c.bm_boite(bm, (x0, -0.1605, -0.0175), (x1, -0.1593, 0.0255))
            c.bm_boite(bm, (x0, -0.1507, -0.0175), (x1, -0.1495, 0.0255))
            # Sceau losange central + 3 traits rituels
            c.bm_gemme(bm, (s * 0.0011, -0.1550, 0.0125), 0.0005, 0.0036, 0.0055, seg=4)
            c.bm_boite(bm, (x0, -0.1580, 0.0015), (x1, -0.1520, 0.0032))
            c.bm_boite(bm, (x0, -0.1585, -0.0045), (x1, -0.1515, -0.0028))
            c.bm_boite(bm, (x0, -0.1560, -0.0145), (x1, -0.1540, 0.0045))
        # Cordon & haut du pompon vermillon
        c.bm_cyl(bm, 0.0011, -0.0265, -0.0218, (0.0, -0.1550), seg=8, axe="Z")
        c.bm_cyl(bm, 0.0030, -0.0375, -0.0290, (0.0, -0.1550), seg=10, axe="Z", r2=0.0016)

    def _ofuda_or(bm):
        # Anneau d'accroche engagé sur l'axe Marqueur_AxeOfuda = (0.0, -0.155, 0.036)
        c.bm_anneau(bm, (0.0, -0.1550, 0.0352), 0.0040, 0.0023, 0.0018, axe="X", seg=14)
        # Embouts dorés de la barrette supérieure
        c.bm_cyl(bm, 0.0022, -0.1645, -0.1628, (0.0, 0.0298), seg=8, axe="Y")
        c.bm_cyl(bm, 0.0022, -0.1472, -0.1455, (0.0, 0.0298), seg=8, axe="Y")
        # Perle / clochette dorée en tête du pompon
        c.bm_cyl(bm, 0.0024, -0.0295, -0.0262, (0.0, -0.1550), seg=10, axe="Z", r2=0.0020)
        c.bm_anneau(bm, (0.0, -0.1550, -0.0290), 0.0027, 0.0016, 0.0012, axe="Z", seg=10)

    k.ajouter_partie("Corps_Ofuda", "Ofuda_Papier", _ofuda_papier, "Papier", bevel=0.0002, bevel_seg=1)
    k.ajouter_partie("Corps_Ofuda", "Ofuda_Vermillon", _ofuda_vermillon, "Vermillon", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Ofuda", "Ofuda_Or", _ofuda_or, "Or", bevel=0.0, lisse=True)

    # 7b) Corps_Joue_G & Corps_Joue_D : plaques sculptées en masque de renard sur les flancs du canon
    # Pivots exacts : Marqueur_AxeJoue_G = (0.013, -0.115, 0.062) / Marqueur_AxeJoue_D = (-0.013, -0.115, 0.062)
    def _construire_joue(nom_groupe, signe):
        s = signe

        def _joue_porcelaine(bm):
            # Plaque galbée multi-sections en profil de museau/joue de renard (Y = -0.068..-0.168)
            def _sec_j(y, z_bot, z_top, x_in, x_out):
                zm = (z_bot + z_top) * 0.5
                return [
                    (s * x_in,  y, z_bot),
                    (s * (x_out - 0.0008), y, z_bot + 0.0018),
                    (s * x_out, y, zm),
                    (s * (x_out - 0.0006), y, z_top - 0.0016),
                    (s * x_in,  y, z_top),
                    (s * (x_in - 0.0004), y, zm),
                ]
            secs = [
                _sec_j(-0.0690, 0.0565, 0.0725, 0.0132, 0.0156),
                _sec_j(-0.0880, 0.0510, 0.0738, 0.0128, 0.0168),
                _sec_j(-0.1150, 0.0492, 0.0726, 0.0124, 0.0170),
                _sec_j(-0.1440, 0.0520, 0.0695, 0.0118, 0.0158),
                _sec_j(-0.1665, 0.0575, 0.0640, 0.0110, 0.0132),
            ]
            c.bm_loft(bm, secs, fermer_debut=True, fermer_fin=True)

        def _joue_vermillon(bm):
            # 2 motifs kumadori (moustaches/flammes vermillon) gravés en relief sur le masque
            pts_k1 = [
                (-0.0760, 0.0655), (-0.1120, 0.0645), (-0.1480, 0.0610),
                (-0.1420, 0.0585), (-0.1100, 0.0612), (-0.0790, 0.0622),
            ]
            c.bm_prisme(bm, pts_k1, s * 0.0156, s * 0.0175)
            pts_k2 = [
                (-0.0840, 0.0568), (-0.1180, 0.0550), (-0.1380, 0.0545),
                (-0.1320, 0.0522), (-0.1140, 0.0526), (-0.0880, 0.0542),
            ]
            c.bm_prisme(bm, pts_k2, s * 0.0152, s * 0.0172)

        def _joue_or(bm):
            # Sourcil doré le long de l'arête supérieure + cabochon d'axe de pivot à (-0.115, 0.062)
            pts_arc = [
                (s * 0.0154, -0.0710, 0.0725),
                (s * 0.0164, -0.0950, 0.0736),
                (s * 0.0160, -0.1220, 0.0718),
                (s * 0.0145, -0.1480, 0.0682),
                (s * 0.0128, -0.1650, 0.0636),
            ]
            _tube_lisse(bm, pts_arc, [0.0010, 0.0012, 0.0012, 0.0010, 0.0007], seg=6, fermer=True)
            c.bm_vis(bm, (s * 0.0168, -0.1150, 0.0620), axe="X", rayon=0.0022, prof=0.0016, seg=8)

        k.ajouter_partie(nom_groupe, f"{nom_groupe}_Porcelaine", _joue_porcelaine, "Porcelaine", bevel=0.0004, bevel_seg=1)
        k.ajouter_partie(nom_groupe, f"{nom_groupe}_Vermillon", _joue_vermillon, "Vermillon", bevel=0.0, lisse=False)
        k.ajouter_partie(nom_groupe, f"{nom_groupe}_Or", _joue_or, "Or", bevel=0.0, lisse=True)

    _construire_joue("Corps_Joue_G", +1.0)
    _construire_joue("Corps_Joue_D", -1.0)

    # 7c) Corps_Oeil_Lueur : fines fentes d'yeux de renard rose spirituel + fins sceaux sous les joues
    def _oeil_lueur(bm):
        for s in (-1.0, 1.0):
            # Œil de renard en amande féline effilée (sur les flancs avant de la carcasse/culasse)
            pts_oeil = [
                (-0.0485, 0.0692), (-0.0550, 0.0668), (-0.0645, 0.0646),
                (-0.0565, 0.0640), (-0.0495, 0.0666),
            ]
            c.bm_prisme(bm, pts_oeil, s * 0.0136, s * 0.0149)

            # Fin sillon spirituel dissimulé sous chaque plaque-joue (brille quand les joues s'ouvrent !)
            pts_sillon = [
                (-0.0880, 0.0612), (-0.1440, 0.0604),
                (-0.1440, 0.0590), (-0.0880, 0.0596),
            ]
            c.bm_prisme(bm, pts_sillon, s * 0.0114, s * 0.0124)

            # Minuscule point lumineux sur chaque pilier du cran de mire arrière (aide ADS raffinée)
            c.bm_boite(bm, (s * 0.0046, 0.0228, 0.0916), (s * 0.0062, 0.0241, 0.0930))

    k.ajouter_partie("Corps_Oeil_Lueur", "Oeil_Lueur", _oeil_lueur, "Lueur", bevel=0.0, lisse=False)

    # ------------------------------------------------------------------ 8) MARQUEURS OBLIGATOIRES + CUSTOM
    k.poser_marqueurs_base()
    k.marqueur("AxeOfuda", (0.0, -0.1550, 0.0360))
    k.marqueur("AxeJoue_G", (0.0130, -0.1150, 0.0620))
    k.marqueur("AxeJoue_D", (-0.0130, -0.1150, 0.0620))

    # ------------------------------------------------------------------ 9) PIPELINE (geo ou full)
    fiche = dict(
        corps=(238, 232, 224),
        mat_corps="SmoothPlastic",
        crosse=(80, 40, 50),
        mat_crosse="Wood",
        detail=(198, 46, 56),
        accent=(226, 184, 92),
        lueur_rgb=(255, 76, 148),
        vitre_rgb=None,
        extra={
            "rarete": "EPIC",
            "lueurs": ["Corps_Oeil_Lueur", "Barillet_Lueur"],
            "couleurLueur": [255, 76, 148],
            "piecesArticulees": ["Corps_Ofuda", "Corps_Joue_G", "Corps_Joue_D"],
        },
    )
    k.executer_pipeline(fiche)


if __name__ == "__main__":
    construire()
