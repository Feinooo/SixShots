# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : KRAKEN (« Bathyscaphe Abyssal »)
Instrument de Plongée Laiton & Tentacule.

Silhouette 100 % originale :
  - Canon cylindrique épais de scaphandre en acier vert-de-gris patiné, cerclé de 3 gros
    colliers massifs en bronze rivetés (vis 8 pans tout autour), tuyau de pression inférieur,
    guidon en aileron de harpon (pointe exacte Z = 0.0942) et crochet-ancre sous la bouche.
  - Boîtier manomètre hublot rond monté sur le flanc droit (X = -0.018) : lunette bronze
    rivetée, cadran bioluminescent turquoise (Corps_Hublot_Lueur), aiguille en laiton mobile
    (Corps_Aiguille autour de Marqueur_AxeAiguille) et lentille vitrée bombée (Corps_Hublot_Vitre).
  - Volant-vanne de plongée en laiton à 4 rayons monté sur le flanc gauche (Corps_Valve autour
    de Marqueur_AxeValve), parfaitement visible en vue FPS.
  - Crosse organique courbée sculptée façon bois marin & tentacule enroulé avec ventouses et
    cerclages de laiton rivetés, gros pontet d'airain arrondi, chien crochet marin abattu.
  - Barillet turbine style "porthole" à 6 hublots ronds bioluminescents cerclés de bronze.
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
    """Tube balayé par transport parallèle (aucune torsion même sur courbes verticales/hélicoïdales)."""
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


def _anneau_radial(bm, centre, normale, r_ext, r_int, ep, seg=12):
    """Anneau creux orienté selon un vecteur normal 3D quelconque (hublots de barillet, ventouses)."""
    c_vec = Vector(centre)
    w = Vector(normale).normalized()
    ref = Vector((0, 1, 0)) if abs(w.y) < 0.9 else Vector((1, 0, 0))
    u = w.cross(ref).normalized()
    v = w.cross(u).normalized()
    h = ep * 0.5
    oa, ob, ia, ib = [], [], [], []
    for k in range(seg):
        ang = 2.0 * math.pi * k / seg
        d = u * math.cos(ang) + v * math.sin(ang)
        oa.append(bm.verts.new(c_vec + d * r_ext - w * h))
        ob.append(bm.verts.new(c_vec + d * r_ext + w * h))
        ia.append(bm.verts.new(c_vec + d * r_int - w * h))
        ib.append(bm.verts.new(c_vec + d * r_int + w * h))
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new((oa[k], oa[j], ob[j], ob[k]))
        bm.faces.new((ib[k], ib[j], ia[j], ia[k]))
        bm.faces.new((ob[k], ob[j], ib[j], ib[k]))
        bm.faces.new((ia[k], ia[j], oa[j], oa[k]))
    return oa + ob + ia + ib


def _rivet_radial(bm, centre_axe_y, rayon_surface, angle_rad, r_tete=0.0018, prof=0.0014, seg=8):
    """Vis/rivet 8 pans orienté radialement autour d'un cylindre d'axe Y."""
    y_pos, z_axe = centre_axe_y
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    px = rayon_surface * sa
    pz = z_axe + rayon_surface * ca
    # Cylindre local Z -> aligné avec la normale radiale (sa, 0, ca)
    M = Matrix.Translation((px, y_pos, pz)) @ Matrix.Rotation(angle_rad, 4, "Y")
    res = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=seg,
        radius1=r_tete, radius2=r_tete * 0.86, depth=prof, matrix=M
    )
    return res["verts"]


def _sec_crosse_marine(yc, zc, rx, ry_av, ry_ar, tilt_rad, seg=12):
    """Section organique bombée façon crosse de marine / bois flotté courbé."""
    pts = []
    ct, st = math.cos(tilt_rad), math.sin(tilt_rad)
    for k in range(seg):
        a = 2.0 * math.pi * k / seg
        ca, sa = math.cos(a), math.sin(a)
        # Bombé latéral plus généreux vers le bas-arrière (silhouette organique distincte)
        x = rx * sa * (1.0 + 0.08 * ca)
        ry = ry_ar if ca >= 0.0 else ry_av
        d_local = ry * ca
        y = yc + d_local * ct
        z = zc + d_local * st
        pts.append((x, y, z))
    return pts


# ------------------------------------------------------------------ CONSTRUCTION KRAKEN
def construire():
    k = c.ConstructeurEpic("Kraken")

    # 1) Palette PBR Bathyscaphe Abyssal (métal sombre >= 65/255, rugo métal >= 0.32)
    k.mat("Verdigris", c.mat_verdigris(
        "Kraken_Verdigris", (70, 116, 122), (104, 166, 152), rugo=0.44
    ))
    k.mat("Bronze", c.mat_metal_brosse(
        "Kraken_Bronze", (202, 152, 84), (234, 194, 128), metal=0.90, rugo=0.35, echelle_grain=175.0, force_bump=0.07
    ))
    k.mat("BronzeSombre", c.mat_metal_brosse(
        "Kraken_BronzeSombre", (100, 88, 74), (144, 128, 104), metal=0.86, rugo=0.42, echelle_grain=210.0, force_bump=0.08
    ))
    k.mat("Teck", c.mat_bois_laque(
        "Kraken_Teck", (62, 82, 86), (44, 58, 62), rugo=0.48, echelle=28.0, force_bump=0.11
    ))
    k.mat("Tentacule", c.mat_grip(
        "Kraken_Tentacule", (54, 72, 76), (34, 48, 52), rugo=0.66, echelle=120.0, force_bump=0.20
    ))
    k.mat("Vitre", c.mat_vitre("Kraken_Vitre", (140, 236, 232), transp=0.62))
    k.mat("Lueur", c.mat_lueur("Kraken_Lueur", (28, 238, 224), force=3.5))

    # ------------------------------------------------------------------ 2) CORPS_CANON
    # Canon cylindrique épais de scaphandre + 3 gros colliers de bronze rivetés + harpon + crochet-ancre
    def _canon_verdigris_tubes(bm):
        # Fût cylindrique lourd de bathyscaphe (axe Z = 0.0600, Y = -0.0420..-0.236)
        c.bm_cyl(bm, 0.0170, -0.0660, -0.0420, (0.0, 0.0600), seg=20, axe="Y")
        c.bm_cyl(bm, 0.0156, -0.0700, -0.0660, (0.0, 0.0600), seg=20, axe="Y", r2=0.0170)
        c.bm_cyl(bm, 0.0156, -0.2220, -0.0700, (0.0, 0.0600), seg=20, axe="Y")
        # Bouche de scaphandre évasée
        c.bm_cyl(bm, 0.0168, -0.2345, -0.2220, (0.0, 0.0600), seg=20, axe="Y", r2=0.0156)
        # Extension avant symétrique (Y < -0.125)
        c.bm_cyl(bm, 0.0082, -0.2060, -0.1250, (0.0, 0.0430), seg=12, axe="Y")

    def _canon_verdigris_quille(bm):
        # Carénage inférieur massif vert-de-gris sous le canon (libère la tige d'éjection côté +X à Z=0.0465)
        pts_sous = [
            (-0.0420, 0.0428), (-0.0420, 0.0345), (-0.1250, 0.0355),
            (-0.2060, 0.0370), (-0.2140, 0.0455), (-0.1250, 0.0432),
        ]
        c.bm_prisme(bm, pts_sous, -0.0085, 0.0085)
        # Flanc droit (-X) du logement de tige d'éjection
        pts_flanc_d = [
            (-0.0420, 0.0495), (-0.0420, 0.0375), (-0.1250, 0.0385), (-0.1250, 0.0505),
        ]
        c.bm_prisme(bm, pts_flanc_d, -0.0096, -0.0042)

    def _canon_bronze_sculpt(bm):
        # Rail supérieur bas de plongée reliant les 3 colliers (sommet Z <= 0.0815, largement sous 0.0928!)
        c.bm_boite(bm, (-0.0052, -0.2190, 0.0750), (0.0052, -0.0520, 0.0788))

        # CROCHET-ANCRE MARIN SOUS LA BOUCHE (Y = -0.194..-0.233, Z = 0.021..0.044)
        pts_ancre = [
            (-0.1960, 0.0435), (-0.2200, 0.0455), (-0.2285, 0.0375),
            (-0.2315, 0.0280), (-0.2235, 0.0225), (-0.2115, 0.0238),
            (-0.2035, 0.0295), (-0.2095, 0.0320), (-0.2175, 0.0295),
            (-0.2195, 0.0350), (-0.2100, 0.0390), (-0.1960, 0.0365),
        ]
        c.bm_prisme(bm, pts_ancre, -0.0034, 0.0034)

        # GUIDON EN AILERON DE HARPON (strictement en avant de Y = -0.22, pointe exacte Z = 0.0942!)
        pts_base_g = [
            (-0.2205, 0.0745), (-0.2355, 0.0745), (-0.2345, 0.0818), (-0.2215, 0.0822),
        ]
        c.bm_prisme(bm, pts_base_g, -0.0044, 0.0044)
        pts_harpon = [
            (-0.2225, 0.0812), (-0.2342, 0.0812),
            (-0.2312, 0.0942), (-0.2280, 0.0942),
            (-0.2212, 0.0882), (-0.2248, 0.0865),
        ]
        c.bm_prisme(bm, pts_harpon, -0.0013, 0.0013)

    def _canon_bronze_colliers(bm):
        # 3 GROS COLLIERS DE BRONZE SCAPHANDRE RIVETÉS (Y = -0.086, -0.144, -0.200)
        for yc in (-0.0860, -0.1440, -0.2000):
            c.bm_anneau(bm, (0.0, yc, 0.0600), 0.0192, 0.0148, 0.0138, axe="Y", seg=18)
            c.bm_anneau(bm, (0.0, yc - 0.0080, 0.0600), 0.0176, 0.0148, 0.0026, axe="Y", seg=18)
            c.bm_anneau(bm, (0.0, yc + 0.0080, 0.0600), 0.0176, 0.0148, 0.0026, axe="Y", seg=18)
            c.bm_boite(bm, (-0.0102, yc - 0.0062, 0.0340), (0.0102, yc + 0.0062, 0.0430))
            # 6 gros rivets/boulons 8 pans tout autour du collier (dégage le sommet 0° pour la visée)
            for deg in (-145.0, -95.0, -45.0, 45.0, 95.0, 145.0):
                _rivet_radial(bm, (yc, 0.0600), 0.0195, math.radians(deg), r_tete=0.0020, prof=0.0018, seg=8)

        # Couronne de bouche massive en bronze + tubes latéraux du rail + rivets
        c.bm_anneau(bm, (0.0, -0.2345, 0.0600), 0.0176, 0.0072, 0.0046, axe="Y", seg=18)
        for s in (-1.0, 1.0):
            c.bm_cyl(bm, 0.0022, -0.2190, -0.0520, (s * 0.0046, 0.0785), seg=8, axe="Y")
            c.bm_vis(bm, (s * 0.0040, -0.2140, 0.0405), axe="X", rayon=0.0018, prof=0.0014, seg=8)
            c.bm_vis(bm, (s * 0.0046, -0.2280, 0.0785), axe="X", rayon=0.0014, prof=0.0010, seg=8)

    def _canon_bronze_sombre(bm):
        # Tuyau de pression sous le canon + raccords bagués
        c.bm_cyl(bm, 0.0038, -0.2050, -0.0460, (0.0, 0.0345), seg=10, axe="Y")
        for yc in (-0.068, -0.115, -0.172):
            c.bm_cyl(bm, 0.0050, yc - 0.0035, yc + 0.0035, (0.0, 0.0345), seg=10, axe="Y")
        # Âme sombre en retrait (vrai canon percé)
        c.bm_anneau(bm, (0.0, -0.2335, 0.0600), 0.0074, 0.0054, 0.0065, axe="Y", seg=14)
        c.bm_cyl(bm, 0.0056, -0.2305, -0.2180, (0.0, 0.0600), seg=12, axe="Y")

    k.ajouter_partie("Corps_Canon", "Canon_Verdigris_Tubes", _canon_verdigris_tubes, "Verdigris", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Canon", "Canon_Verdigris_Quille", _canon_verdigris_quille, "Verdigris", bevel=0.0004, bevel_seg=1)
    k.ajouter_partie("Corps_Canon", "Canon_Bronze_Sculpt", _canon_bronze_sculpt, "Bronze", bevel=0.0003, bevel_seg=1)
    k.ajouter_partie("Corps_Canon", "Canon_Bronze_Colliers", _canon_bronze_colliers, "Bronze", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Canon", "Canon_BronzeSombre", _canon_bronze_sombre, "BronzeSombre", bevel=0.0, lisse=True)

    # ------------------------------------------------------------------ 3) CORPS_CARCASSE
    # Carcasse bathyscaphe + boîtier manomètre flanc droit + embase valve flanc gauche + pontet d'airain
    def _carcasse_verdigris(bm):
        # Pont supérieur épais et arrondi au-dessus du barillet (Z = 0.0725..0.0842)
        for s in (-1.0, 1.0):
            pts_ts = [
                (-0.0445, 0.0725), (0.0245, 0.0725),
                (0.0265, 0.0842), (0.0080, 0.0845), (-0.0445, 0.0835),
            ]
            c.bm_prisme(bm, pts_ts, s * 0.0038, s * 0.0124)
        # Fond du canal supérieur de visée (Z = 0.0805)
        c.bm_boite(bm, (-0.0042, -0.0445, 0.0725), (0.0042, 0.0120, 0.0805))

        # Pont avant massif de carcasse (Y = -0.0420..-0.066, porte le manomètre à -X et la valve à +X)
        pts_av = [
            (-0.0420, 0.0205), (-0.0650, 0.0365), (-0.0650, 0.0755), (-0.0420, 0.0755),
        ]
        c.bm_prisme(bm, pts_av, -0.0140, 0.0140)

        # Corps arrière & bouclier de culasse (Y = +0.0055..+0.045)
        # Base pleine sous le canal du chien (Z = 0.012..0.043)
        pts_ar_bas = [
            (0.0055, 0.0120), (0.0345, 0.0120), (0.0465, 0.0355),
            (0.0485, 0.0450), (0.0385, 0.0495), (0.0270, 0.0465),
            (0.0055, 0.0465),
        ]
        c.bm_prisme(bm, pts_ar_bas, -0.0145, 0.0145)

        # Joues supérieures arrière gauche/droite (laissent un canal central |X|<0.0050 libre pour le chien!)
        for s in (-1.0, 1.0):
            pts_ar_h = [
                (0.0055, 0.0430), (0.0295, 0.0430), (0.0355, 0.0555),
                (0.0275, 0.0805), (0.0055, 0.0805),
            ]
            c.bm_prisme(bm, pts_ar_h, s * 0.0050, s * 0.0152)

        # Cloison arrière fine devant le canal du chien (Y = 0.0055..0.0105)
        c.bm_boite(bm, (-0.0054, 0.0055, 0.0420), (0.0054, 0.0105, 0.0745))

        # Plancher sous-barillet compact (dégagé côté +X pour le basculement du barillet et la grue!)
        pts_pl = [
            (-0.0425, 0.0115), (0.0085, 0.0115), (0.0085, 0.0215), (-0.0425, 0.0215),
        ]
        c.bm_prisme(bm, pts_pl, -0.0128, 0.0045)
        # Berceau latéral droit (-X) sous le barillet (n'entrave pas l'ouverture +X)
        c.bm_boite(bm, (-0.0155, -0.0425, 0.0160), (-0.0115, 0.0065, 0.0260))

        # Col d'ancrage du manomètre vers la culasse avant (strictement en avant de Y = -0.0420)
        c.bm_boite(bm, (-0.0176, -0.0560, 0.0525), (-0.0125, -0.0420, 0.0675))

    def _carcasse_verdigris_cyl(bm):
        # Boîtier cylindrique du manomètre flanc droit (r = 0.0084 -> Y_max = -0.0396, zéro collision barillet!)
        c.bm_cyl(bm, 0.0084, -0.0180, -0.0171, (-0.0480, 0.0600), seg=16, axe="X")
        c.bm_cyl(bm, 0.0060, -0.0540, -0.0415, (0.0065, 0.0205), seg=10, axe="Y")

    def _carcasse_bronze_sculpt(bm):
        # Brides de serrage du pontet
        c.bm_boite(bm, (-0.0062, -0.0432, 0.0080), (0.0062, -0.0345, 0.0145))
        c.bm_boite(bm, (-0.0062,  0.0085, -0.0295), (0.0062, 0.0175, -0.0215))

        # CRAN DE MIRE ARRIÈRE MARIN EN U DÉGAGÉ (Y = +0.013..+0.024, fond à Z = 0.0885, au-dessus du chien!)
        c.bm_boite(bm, (-0.0042, 0.0130, 0.0842), (0.0042, 0.0240, 0.0885))
        for s in (-1.0, 1.0):
            pts_cr = [
                (0.0128, 0.0830), (0.0242, 0.0830),
                (0.0242, 0.0950), (0.0155, 0.0950), (0.0128, 0.0905),
            ]
            c.bm_prisme(bm, pts_cr, s * 0.0038, s * 0.0086)

        # Plaques latérales d'épaule en bronze sur les deux flancs arrière
        for s in (-1.0, 1.0):
            pts_plq = [
                (0.0110, 0.0240), (0.0305, 0.0260), (0.0340, 0.0430),
                (0.0265, 0.0620), (0.0115, 0.0580),
            ]
            c.bm_prisme(bm, pts_plq, s * 0.0146, s * 0.0160)

    def _carcasse_bronze_details(bm):
        # ---- BOÎTIER MANOMÈTRE HUBLOT ROND FLANC DROIT (-0.0185, -0.048, 0.060) ----
        # Diamètre 18.2 mm (r_ext=0.0091 -> Y_max=-0.0389 à X=-0.0176..-0.0218, 0 intrusion barillet!)
        c.bm_anneau(bm, (-0.0196, -0.0480, 0.0600), 0.0091, 0.0067, 0.0042, axe="X", seg=16)
        c.bm_anneau(bm, (-0.0215, -0.0480, 0.0600), 0.0085, 0.0068, 0.0012, axe="X", seg=16)
        for idx in range(6):
            ang = math.radians(30.0 + 60.0 * idx)
            ry = -0.0480 + 0.0079 * math.cos(ang)
            rz = 0.0600 + 0.0079 * math.sin(ang)
            c.bm_vis(bm, (-0.0217, ry, rz), axe="X", rayon=0.0011, prof=0.0011, seg=8)

        # Petit tuyau capillaire courbe en bronze sous le manomètre (flanc droit)
        pts_cap = [
            (-0.0168, -0.0505, 0.0512),
            (-0.0165, -0.0545, 0.0435),
            (-0.0130, -0.0595, 0.0390),
            (-0.0090, -0.0620, 0.0385),
        ]
        _tube_lisse(bm, pts_cap, 0.0017, seg=6, fermer=True)

        # ---- EMBASE DE LA VALVE FLANC GAUCHE (0.0185, -0.055, 0.056) ----
        c.bm_cyl(bm, 0.0066, 0.0125, 0.0162, (-0.0550, 0.0560), seg=14, axe="X")
        c.bm_cyl(bm, 0.0048, 0.0158, 0.0175, (-0.0550, 0.0560), seg=6, axe="X")
        pts_vpipe = [
            (0.0148, -0.0550, 0.0500),
            (0.0148, -0.0585, 0.0415),
            (0.0105, -0.0625, 0.0380),
            (0.0075, -0.0645, 0.0375),
        ]
        _tube_lisse(bm, pts_vpipe, 0.0020, seg=6, fermer=True)

        # ---- GROS PONTET D'AIRAIN ARRONDI ----
        pts_pontet = [
            (0.0,  0.0145, -0.0260),
            (0.0,  0.0045, -0.0325),
            (0.0, -0.0110, -0.0355),
            (0.0, -0.0270, -0.0335),
            (0.0, -0.0375, -0.0235),
            (0.0, -0.0415, -0.0080),
            (0.0, -0.0415,  0.0070),
            (0.0, -0.0390,  0.0148),
        ]
        _tube_lisse(bm, pts_pontet,
                    [0.0045, 0.0040, 0.0038, 0.0038, 0.0039, 0.0040, 0.0042, 0.0048],
                    seg=8, fermer=True)

        # Loquet de déverrouillage barillet (flanc gauche +X)
        c.bm_cyl(bm, 0.0042, 0.0145, 0.0182, (0.0195, 0.0455), seg=10, axe="X")
        c.bm_boite(bm, (0.0148, 0.0130, 0.0432), (0.0176, 0.0225, 0.0478))

        # Rivets de coque et de mire
        for s in (-1.0, 1.0):
            c.bm_vis(bm, (s * 0.0090, 0.0185, 0.0880), axe="X", rayon=0.0014, prof=0.0012, seg=8)
            c.bm_vis(bm, (s * 0.0162, 0.0210, 0.0410), axe="X", rayon=0.0022, prof=0.0016, seg=8)
            c.bm_vis(bm, (s * 0.0160, 0.0150, 0.0290), axe="X", rayon=0.0018, prof=0.0014, seg=8)
            c.bm_vis(bm, (s * 0.0158, 0.0265, 0.0555), axe="X", rayon=0.0018, prof=0.0014, seg=8)
            c.bm_vis(bm, (s * 0.0128, -0.0340, 0.0785), axe="X", rayon=0.0016, prof=0.0012, seg=8)
            c.bm_vis(bm, (s * 0.0128, -0.0020, 0.0785), axe="X", rayon=0.0016, prof=0.0012, seg=8)

    def _carcasse_graduations(bm):
        # 8 micro-graduations en bronze sombre sur le pourtour du cadran du manomètre (X = -0.0179..-0.0182)
        for idx in range(8):
            ang = math.radians(-135.0 + 38.5 * idx)
            p_in = Vector((-0.0180, -0.0480 + 0.0050 * math.cos(ang), 0.0600 + 0.0050 * math.sin(ang)))
            p_out = Vector((-0.0180, -0.0480 + 0.0066 * math.cos(ang), 0.0600 + 0.0066 * math.sin(ang)))
            mid = (p_in + p_out) * 0.5
            M = Matrix.Translation(mid) @ Matrix.Rotation(-ang, 4, "X")
            c.bm_boite(bm, (-0.0002, -0.0008, -0.0003), (0.0002, 0.0008, 0.0003), xform=M)

    k.ajouter_partie("Corps_Carcasse", "Carcasse_Verdigris", _carcasse_verdigris, "Verdigris", bevel=0.0004, bevel_seg=1)
    k.ajouter_partie("Corps_Carcasse", "Carcasse_Verdigris_Cyl", _carcasse_verdigris_cyl, "Verdigris", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Carcasse", "Carcasse_Bronze_Sculpt", _carcasse_bronze_sculpt, "Bronze", bevel=0.0003, bevel_seg=1)
    k.ajouter_partie("Corps_Carcasse", "Carcasse_Bronze_Details", _carcasse_bronze_details, "Bronze", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Carcasse", "Carcasse_Graduations", _carcasse_graduations, "BronzeSombre", bevel=0.0, lisse=False)

    # ------------------------------------------------------------------ 4) CORPS_CROSSE
    # Crosse organique courbée sculptée façon bois marin & anneaux de tentacule avec rivets de laiton
    def _crosse_teck(bm):
        # 9 sections organiques courbées en crosse de marine enveloppant Marqueur_Prise = (0, 0.028, -0.014)
        profil = [
            # (yc,    zc,     rx,     ry_av,  ry_ar,  tilt_deg)
            (0.0205,  0.0175, 0.0138, 0.0150, 0.0170, 18.0),
            (0.0235,  0.0025, 0.0148, 0.0160, 0.0182, 21.0),
            (0.0280, -0.0140, 0.0156, 0.0172, 0.0195, 23.0),  # Exactement autour de Marqueur_Prise !
            (0.0345, -0.0315, 0.0154, 0.0170, 0.0192, 26.0),
            (0.0430, -0.0495, 0.0150, 0.0166, 0.0188, 29.0),
            (0.0510, -0.0665, 0.0148, 0.0165, 0.0184, 31.0),
            (0.0600, -0.0825, 0.0152, 0.0170, 0.0188, 36.0),
            (0.0685, -0.0965, 0.0158, 0.0178, 0.0192, 42.0),  # Pommeau marin bulbeux courbé !
            (0.0745, -0.1045, 0.0124, 0.0140, 0.0148, 46.0),
        ]
        secs = [_sec_crosse_marine(yc, zc, rx, rya, ryr, math.radians(td), seg=12)
                for (yc, zc, rx, rya, ryr, td) in profil]
        c.bm_loft(bm, secs, fermer_debut=True, fermer_fin=True)

    def _crosse_tentacule(bm):
        # 2 longs rubans organiques de tentacule enroulés en hélice autour de la crosse + ventouses !
        spine = [
            Vector((0.0, 0.0235,  0.0020)),
            Vector((0.0, 0.0285, -0.0150)),
            Vector((0.0, 0.0355, -0.0335)),
            Vector((0.0, 0.0440, -0.0520)),
            Vector((0.0, 0.0535, -0.0700)),
            Vector((0.0, 0.0635, -0.0870)),
            Vector((0.0, 0.0720, -0.1000)),
        ]

        def _echantillon_spine(t):
            u = max(0.0, min(1.0, t)) * (len(spine) - 1)
            i = min(len(spine) - 2, int(u))
            f = u - i
            p = spine[i].lerp(spine[i + 1], f)
            tang = (spine[i + 1] - spine[i]).normalized()
            perp = Vector((0.0, -tang.z, tang.y)).normalized()
            return p, tang, perp

        for phase in (0.0, math.pi):
            pts_t = []
            rads_t = []
            steps = 18
            for j in range(steps):
                t = j / float(steps - 1)
                p, _, perp = _echantillon_spine(t)
                ang = phase + t * 2.35 * math.pi
                rx = 0.0158 + 0.0008 * math.sin(t * math.pi)
                ry = 0.0188 + 0.0008 * math.sin(t * math.pi)
                pt = p + Vector((rx * math.sin(ang), 0.0, 0.0)) + perp * (ry * math.cos(ang))
                pts_t.append(pt)
                rads_t.append(0.0034 * (1.0 - 0.35 * t) + 0.0005 * math.sin(t * 4.0 * math.pi))
            _tube_lisse(bm, pts_t, rads_t, seg=7, fermer=True)

            # Ventouses sculptées (petits anneaux cupulés) posées le long des flancs visibles du tentacule
            for j in range(2, steps - 2, 3):
                t = j / float(steps - 1)
                p, _, perp = _echantillon_spine(t)
                ang = phase + t * 2.35 * math.pi
                if abs(math.sin(ang)) < 0.45:
                    continue
                norm = (Vector((math.sin(ang), 0.0, 0.0)) + perp * math.cos(ang)).normalized()
                pt_v = pts_t[j] + norm * (rads_t[j] * 0.78)
                rv = 0.0024 * (1.0 - 0.28 * t)
                _anneau_radial(bm, pt_v, norm, rv, rv * 0.48, 0.0014, seg=8)

    def _crosse_bronze(bm):
        # 3 cerclages de bronze rivetés sanglant le bois marin & le tentacule
        bandes = [
            (0.0218,  0.0125, 0.0158, 0.0172, 0.0192, 19.0),
            (0.0430, -0.0500, 0.0168, 0.0184, 0.0204, 29.0),
            (0.0675, -0.0950, 0.0172, 0.0192, 0.0208, 41.0),
        ]
        for yc, zc, rx, rya, ryr, td in bandes:
            rad = math.radians(td)
            dy, dz = 0.0024 * math.sin(rad), -0.0024 * math.cos(rad)
            s1 = _sec_crosse_marine(yc - dy, zc - dz, rx, rya, ryr, rad, seg=12)
            s2 = _sec_crosse_marine(yc + dy, zc + dz, rx, rya, ryr, rad, seg=12)
            c.bm_loft(bm, [s1, s2], fermer_debut=True, fermer_fin=True)
            for s in (-1.0, 1.0):
                c.bm_vis(bm, (s * (rx + 0.0004), yc, zc), axe="X", rayon=0.0017, prof=0.0014, seg=8)

        # Calotte de pommeau de plongée en bronze + gros anneau d'amarrage marin (Z min ~ -0.120, Y max ~ 0.087)
        s_p1 = _sec_crosse_marine(0.0720, -0.1010, 0.0150, 0.0170, 0.0182, math.radians(44.0), seg=12)
        s_p2 = _sec_crosse_marine(0.0772, -0.1072, 0.0106, 0.0118, 0.0126, math.radians(46.0), seg=12)
        c.bm_loft(bm, [s_p1, s_p2], fermer_debut=True, fermer_fin=True)
        # Manille / anneau d'amarrage massif au bas du pommeau
        c.bm_anneau(bm, (0.0, 0.0795, -0.1128), 0.0076, 0.0042, 0.0034, axe="X", seg=14)

    k.ajouter_partie("Corps_Crosse", "Crosse_Teck", _crosse_teck, "Teck", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Crosse", "Crosse_Tentacule", _crosse_tentacule, "Tentacule", bevel=0.0, lisse=True)
    k.ajouter_partie("Corps_Crosse", "Crosse_Bronze", _crosse_bronze, "Bronze", bevel=0.0, lisse=True)

    # ------------------------------------------------------------------ 5) BARILLET PORTHOLE + CARTOUCHES + GRUE
    k.construire_barillet_complet(
        centre=(0.0, -0.0185, 0.0465),
        r_cyl=0.0215,
        longueur=0.0410,
        mat_corps="Verdigris",
        mat_detail="Bronze",
        mat_douille="Bronze",
        mat_ogive="BronzeSombre",
        mat_lueur="Lueur",
        style="porthole",
        segments_ext=18,
        y_tige_av=-0.122,
    )

    # Ajoute 6 vraies lunettes circulaires en bronze autour des 6 hublots du barillet
    def _barillet_hublots_bronze(bm):
        cx, cy, cz = 0.0, -0.0185, 0.0465
        for idx in range(6):
            ang = math.radians(90.0 - 60.0 * idx)
            nx, nz = math.cos(ang), math.sin(ang)
            hx = cx + 0.0222 * nx
            hz = cz + 0.0222 * nz
            _anneau_radial(bm, (hx, cy, hz), (nx, 0.0, nz), 0.0052, 0.0031, 0.0020, seg=10)

    k.ajouter_partie("Barillet", "Barillet_Hublots_Bronze", _barillet_hublots_bronze,
                     "Bronze", bevel=0.0, lisse=True)

    # ------------------------------------------------------------------ 6) CHIEN CROCHET MARIN & DETENTE
    # Chien modelé ABATTU autour de Marqueur_AxeChien = (0.0, 0.0210, 0.0410)
    def _chien_corps(bm):
        # Corps robuste du chien en bronze sombre + profil de grappin marin recourbé
        pts = [
            (0.0145, 0.0360), (0.0270, 0.0365), (0.0295, 0.0525),
            (0.0320, 0.0685), (0.0410, 0.0770), (0.0375, 0.0812),
            (0.0265, 0.0785), (0.0185, 0.0675), (0.0085, 0.0600),
            (0.0095, 0.0545), (0.0140, 0.0470),
        ]
        c.bm_prisme(bm, pts, -0.0036, 0.0036)
        c.bm_cyl(bm, 0.0046, -0.0042, 0.0042, (0.0210, 0.0410), seg=10, axe="X")

    def _chien_crochet_bronze(bm):
        # Crochet-anneau marin au sommet du chien (très lisible en FPS & profil, reste sous Z = 0.0825!)
        c.bm_anneau(bm, (0.0, 0.0365, 0.0770), 0.0052, 0.0024, 0.0052, axe="X", seg=12)
        c.bm_cyl(bm, 0.0018, 0.0050, 0.0105, (0.0, 0.0580), seg=8, axe="Y")

    k.ajouter_partie("Chien", "Chien_Corps", _chien_corps, "BronzeSombre", bevel=0.0003, bevel_seg=1)
    k.ajouter_partie("Chien", "Chien_Crochet", _chien_crochet_bronze, "Bronze", bevel=0.0, lisse=True)

    # Détente pivot : Marqueur_AxeDetente = (0.0, -0.0075, 0.0115)
    def _detente(bm):
        pts = [
            (-0.0115, 0.0135), (-0.0038, 0.0135), (-0.0048, 0.0020),
            (-0.0100, -0.0095), (-0.0170, -0.0195), (-0.0210, -0.0175),
            (-0.0145, -0.0065), (-0.0110, 0.0045),
        ]
        c.bm_prisme(bm, pts, -0.0028, 0.0028)
        c.bm_cyl(bm, 0.0034, -0.0032, 0.0032, (-0.0075, 0.0115), seg=10, axe="X")

    k.ajouter_partie("Detente", "Detente_Bronze", _detente, "Bronze", bevel=0.0003, bevel_seg=1)

    # ------------------------------------------------------------------ 7) PIÈCES ARTICULÉES & HUBLOT KRAKEN
    # 7a) Corps_Aiguille : petite aiguille de manomètre en laiton pivotant autour de (-0.0185, -0.048, 0.060) (axe X!)
    def _aiguille(bm):
        ax, ay, az = -0.0185, -0.0480, 0.0600
        # Moyeu de pivotement central
        c.bm_cyl(bm, 0.0014, ax - 0.0008, ax + 0.0005, (ay, az), seg=10, axe="X")
        # Aiguille effilée orientée vers le haut-avant (~42° dans le plan YZ) + contrepoids
        ang = math.radians(138.0)  # cos < 0 (-Y avant), sin > 0 (+Z haut)
        ca, sa = math.cos(ang), math.sin(ang)
        def _pt(du, dv):
            return (ay + du * ca - dv * sa, az + du * sa + dv * ca)

        pts_aig = [
            _pt(-0.0022, -0.0007),
            _pt( 0.0007, -0.0009),
            _pt( 0.0060,  0.0000),
            _pt( 0.0007,  0.0009),
            _pt(-0.0022,  0.0007),
        ]
        c.bm_prisme(bm, pts_aig, ax - 0.0006, ax + 0.0001)

    k.ajouter_partie("Corps_Aiguille", "Aiguille_Laiton", _aiguille, "Bronze", bevel=0.0001, bevel_seg=1)

    # 7b) Corps_Valve : volant-vanne en laiton à 4 rayons monté sur le flanc gauche autour de (0.0185, -0.055, 0.056)
    def _valve(bm):
        vx, vy, vz = 0.0185, -0.0550, 0.0560
        # Tige d'axe + écrou chapeau central
        c.bm_cyl(bm, 0.0026, vx - 0.0012, vx + 0.0038, (vy, vz), seg=10, axe="X")
        c.bm_cyl(bm, 0.0019, vx + 0.0034, vx + 0.0046, (vy, vz), seg=6, axe="X")
        # Jante ronde usinée en laiton (axe X, déportée en X = +0.0205 pour une silhouette franche)
        c.bm_anneau(bm, (vx + 0.0020, vy, vz), 0.0102, 0.0078, 0.0026, axe="X", seg=16)
        # 4 rayons à 0°, 90°, 180°, 270° + 4 bosses de préhension sur la jante à 45°
        for idx in range(4):
            ang = math.radians(90.0 * idx)
            ca, sa = math.cos(ang), math.sin(ang)
            p_deb = (vx + 0.0018, vy + 0.0020 * ca, vz + 0.0020 * sa)
            p_fin = (vx + 0.0020, vy + 0.0084 * ca, vz + 0.0084 * sa)
            _tube_lisse(bm, [p_deb, p_fin], [0.0013, 0.0011], seg=6, fermer=True)

            ang_b = math.radians(45.0 + 90.0 * idx)
            cb, sb = math.cos(ang_b), math.sin(ang_b)
            c.bm_cyl(bm, 0.0017, vx + 0.0005, vx + 0.0036, (vy + 0.0094 * cb, vz + 0.0094 * sb), seg=8, axe="X")

    k.ajouter_partie("Corps_Valve", "Valve_Laiton", _valve, "Bronze", bevel=0.0, lisse=True)

    # 7c) Corps_Hublot_Vitre : lentille vitrée bombée du manomètre (finit par _Vitre, JAMAIS Verre!)
    def _hublot_vitre(bm):
        ay, az = -0.0480, 0.0600
        # Lentille légèrement bombée vers l'extérieur (-X = -0.0197..-0.0210)
        s0 = [(-0.0197, ay + 0.0069 * math.cos(2 * math.pi * i / 16), az + 0.0069 * math.sin(2 * math.pi * i / 16)) for i in range(16)]
        s1 = [(-0.0204, ay + 0.0067 * math.cos(2 * math.pi * i / 16), az + 0.0067 * math.sin(2 * math.pi * i / 16)) for i in range(16)]
        s2 = [(-0.0210, ay + 0.0040 * math.cos(2 * math.pi * i / 16), az + 0.0040 * math.sin(2 * math.pi * i / 16)) for i in range(16)]
        c.bm_loft(bm, [s0, s1, s2], fermer_debut=True, fermer_fin=True)

    k.ajouter_partie("Corps_Hublot_Vitre", "Hublot_Vitre", _hublot_vitre, "Vitre", bevel=0.0, lisse=True)

    # 7d) Corps_Hublot_Lueur : fond gradué turquoise bioluminescent du manomètre
    def _hublot_lueur(bm):
        c.bm_cyl(bm, 0.0068, -0.0178, -0.0172, (-0.0480, 0.0600), seg=16, axe="X")

    k.ajouter_partie("Corps_Hublot_Lueur", "Hublot_Lueur", _hublot_lueur, "Lueur", bevel=0.0, lisse=False)

    # ------------------------------------------------------------------ 8) MARQUEURS OBLIGATOIRES + CUSTOM
    k.poser_marqueurs_base()
    k.marqueur("AxeAiguille", (-0.0185, -0.0480, 0.0600))
    k.marqueur("AxeValve", (0.0185, -0.0550, 0.0560))

    # ------------------------------------------------------------------ 9) PIPELINE (geo ou full)
    fiche = dict(
        corps=(70, 116, 122),
        mat_corps="Metal",
        crosse=(52, 68, 72),
        mat_crosse="Wood",
        detail=(202, 152, 84),
        accent=(28, 238, 224),
        lueur_rgb=(28, 238, 224),
        vitre_rgb=(140, 236, 232),
        extra={
            "rarete": "EPIC",
            "lueurs": ["Corps_Hublot_Lueur", "Barillet_Lueur"],
            "vitres": ["Corps_Hublot_Vitre"],
            "couleurLueur": [28, 238, 224],
            "piecesArticulees": ["Corps_Aiguille", "Corps_Valve"],
        },
    )
    k.executer_pipeline(fiche)


if __name__ == "__main__":
    construire()
