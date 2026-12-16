# -*- coding: utf-8 -*-
"""
SIX SHOTS — Skin Épique v2 : SPECTER (« Ombre Tactique » — Revolver Furtif à Silencieux Intégral).

Silhouette 100 % sur mesure :
  - Manchon silencieux avant carré-biseauté façon bombardier B-2 (`Corps_Silencieux`, coulisse Y).
  - Canon interne de précision en acier brossé froid percé d'évents (révélé lors du recul/inspect).
  - Carcasse ajourée squelette aux arêtes furtives nettes + chien bas caréné discret.
  - Capot optique supérieur furtif (`Corps_Capot`, pivote autour d'AxeCapot) révélant la barre tritium (`Corps_Coeur_Lueur`).
  - Crosse droite compétition en carbone tissé à panneaux ajourés perforés et talon anguleux.
  - Pontet tactique droit à repose-index avant cranté + détente plate compétition.
  - Barillet furtif lisse à double biseau (`stealth`) + 6 micro-points tritium (`Barillet_Lueur`).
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


# ------------------------------------------------------------------ OUTILS DE SECTION FURTIVE
def sec_furtive(y, z_bot, z_top, x_mid, x_top, x_bot, z_hi, z_lo):
    """Section octogonale furtive type B-2 (pans nets biseautés) dans le plan XZ à la cote Y."""
    return [
        (x_top, y, z_top),
        (x_mid, y, z_hi),
        (x_mid, y, z_lo),
        (x_bot, y, z_bot),
        (-x_bot, y, z_bot),
        (-x_mid, y, z_lo),
        (-x_mid, y, z_hi),
        (-x_top, y, z_top),
    ]


def sec_rect_chanf(y, z0, z1, hx, ch=0.0018):
    """Rectangle chanfreiné dans le plan XZ à la cote Y."""
    return [
        (hx - ch, y, z1),
        (hx, y, z1 - ch),
        (hx, y, z0 + ch),
        (hx - ch, y, z0),
        (-hx + ch, y, z0),
        (-hx, y, z0 + ch),
        (-hx, y, z1 - ch),
        (-hx + ch, y, z1),
    ]


def bm_tube_rect_creux(bm, y0, y1, ext_xz, int_xz):
    """Manchon polygonal creux (4..N faces) entre y0 et y1 sans booléen : parfait pour bouche réelle."""
    n = len(ext_xz)
    ea = [bm.verts.new((x, y0, z)) for (x, z) in ext_xz]
    eb = [bm.verts.new((x, y1, z)) for (x, z) in ext_xz]
    ia = [bm.verts.new((x, y0, z)) for (x, z) in int_xz]
    ib = [bm.verts.new((x, y1, z)) for (x, z) in int_xz]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ea[i], ea[j], eb[j], eb[i]))
        bm.faces.new((ib[i], ib[j], ia[j], ia[i]))
        bm.faces.new((eb[i], eb[j], ib[j], ib[i]))
        bm.faces.new((ia[i], ia[j], ea[j], ea[i]))


def construire_specter():
    ev = c.ConstructeurEpic("Specter", dossier=DOSSIER_SCRIPT)

    # -------------------------------------------------------------- PALETTE PBR SPECTER
    # Respecte strictement les règles Roblox : métal sombre >= 65/255, rugosité grandes surfaces >= 0.32
    ev.mat("Titane", c.mat_metal_brosse(
        "Specter_Titane", col_base=(78, 88, 96), col_arete=(122, 134, 144),
        metal=0.84, rugo=0.38, echelle_grain=210.0, force_bump=0.05
    ))
    ev.mat("Carbone", c.mat_carbone(
        "Specter_Carbone", col_clair=(66, 72, 80), col_sombre=(46, 50, 58),
        rugo=0.46, echelle=220.0
    ))
    ev.mat("AcierFroid", c.mat_metal_brosse(
        "Specter_AcierFroid", col_base=(174, 184, 192), col_arete=(214, 224, 232),
        metal=0.90, rugo=0.34, echelle_grain=250.0, force_bump=0.05
    ))
    ev.mat("Douille", c.mat_metal_brosse(
        "Specter_Douille", col_base=(196, 174, 114), col_arete=(228, 206, 144),
        metal=0.88, rugo=0.34, echelle_grain=180.0, force_bump=0.03
    ))
    ev.mat("Tritium", c.mat_lueur("Specter_Tritium", (48, 255, 202), force=4.2))

    # Cotes clés
    ZB = 0.0600
    CY, CZ = -0.0185, 0.0465
    Y_BOUCHE = -0.2400
    VISEE_Z = 0.0942

    # ============================================================== 1) CARCASSE AJOURÉE SQUELETTE
    def _carcasse_structure(bm):
        # 1a) Pont supérieur furtif au-dessus du barillet (Z = 0.0706 .. 0.0832, s'arrête au bouclier Y = +0.0124
        #     pour ouvrir une vraie fente de chien libre derrière Y = +0.0124 et dégage le pivot Capot à Y = -0.0585 !)
        s_av = sec_furtive(-0.0585, 0.0706, 0.0828, 0.0148, 0.0102, 0.0132, 0.0778, 0.0725)
        s_mi = sec_furtive(-0.0185, 0.0706, 0.0832, 0.0158, 0.0108, 0.0142, 0.0782, 0.0725)
        s_ar = sec_furtive(0.0124, 0.0706, 0.0828, 0.0152, 0.0104, 0.0136, 0.0778, 0.0725)
        c.bm_loft(bm, [s_av, s_mi, s_ar])

        # 1b) Bouclier arrière central (devant Y = 0.0124 au-dessus de Z = 0.030 pour dégager totalement le chien !)
        c.bm_boite(bm, (-0.0150, 0.0078, 0.0098), (0.0150, 0.0155, 0.0315))
        c.bm_boite(bm, (-0.0148, 0.0078, 0.0305), (0.0148, 0.0122, 0.0715))

        # 1c) Flancs arrière AJOURÉS SQUELETTE (cadre périmétrique + entretoise oblique + fente chien ±0.0054)
        for sx in (1, -1):
            xa, xb = (0.0054, 0.0156) if sx > 0 else (-0.0156, -0.0054)
            # Pilier avant du bouclier
            c.bm_prisme(bm, [
                (0.0078, 0.0100), (0.0185, 0.0100), (0.0185, 0.0722), (0.0078, 0.0722)
            ], xa, xb)
            # Carénage discret flanquant le chien bas (prolonge le pont de chaque côté de la fente ±0.0054)
            c.bm_prisme(bm, [
                (0.0115, 0.0620), (0.0125, 0.0828), (0.0285, 0.0828), (0.0365, 0.0785),
                (0.0420, 0.0660), (0.0435, 0.0560), (0.0350, 0.0545), (0.0170, 0.0565)
            ], xa, xb * 0.88)
            # Poutre arrière de carcasse (bord arrière de la fenêtre squelette)
            c.bm_prisme(bm, [
                (0.0345, 0.0140), (0.0445, 0.0220), (0.0450, 0.0565), (0.0365, 0.0565)
            ], xa, xb * 0.94)
            # Lisse inférieure (bord bas de la fenêtre squelette)
            c.bm_prisme(bm, [
                (0.0150, 0.0098), (0.0375, 0.0125), (0.0375, 0.0228), (0.0150, 0.0225)
            ], xa, xb)
            # Entretoise oblique furtive traversant la fenêtre squelette (style treillis)
            c.bm_prisme(bm, [
                (0.0175, 0.0220), (0.0225, 0.0220), (0.0375, 0.0555), (0.0325, 0.0555)
            ], xa * 1.15, xb * 0.92)

        # 1d) Queue de castor furtive (biseautée vers la crosse, sous Z=0.056 pour laisser le chien pivoter de 24°)
        c.bm_prisme(bm, [
            (0.0350, 0.0460), (0.0510, 0.0510), (0.0545, 0.0465), (0.0455, 0.0370), (0.0350, 0.0350)
        ], -0.0118, 0.0118)

        # 1e) Poutre inférieure sous-barillet (Z = 0.0095 .. 0.0222, Y = -0.057 .. +0.015)
        c.bm_loft(bm, [
            sec_rect_chanf(-0.0570, 0.0110, 0.0222, 0.0128, ch=0.0022),
            sec_rect_chanf(-0.0185, 0.0095, 0.0222, 0.0138, ch=0.0024),
            sec_rect_chanf(0.0150, 0.0095, 0.0222, 0.0145, ch=0.0024),
        ])

        # 1f) Colonne avant de carcasse (devant le barillet Y = -0.0435 .. -0.060)
        # Partie haute complète (au-dessus de la grue)
        c.bm_loft(bm, [
            sec_furtive(-0.0600, 0.0495, 0.0725, 0.0155, 0.0140, 0.0140, 0.0680, 0.0530),
            sec_furtive(-0.0435, 0.0495, 0.0725, 0.0158, 0.0142, 0.0142, 0.0680, 0.0530),
        ])
        # Flanc droit (-X) complet devant le barillet
        c.bm_prisme(bm, [
            (-0.0600, 0.0180), (-0.0435, 0.0180), (-0.0435, 0.0515), (-0.0600, 0.0515)
        ], -0.0150, -0.0018)
        # Flanc gauche (+X) : retrait propre devant Y=-0.0535 pour dégager totalement la Grue (+X)
        c.bm_prisme(bm, [
            (-0.0600, 0.0180), (-0.0535, 0.0180), (-0.0535, 0.0515), (-0.0600, 0.0515)
        ], -0.0020, 0.0150)

        # 1g) Pontet tactique DROIT avec repose-index avant cranté
        # Barre horizontale inférieure
        c.bm_prisme(bm, [
            (-0.0435, -0.0260), (0.0100, -0.0260), (0.0125, -0.0205), (-0.0390, -0.0205)
        ], -0.0056, 0.0056)
        # Montant avant droit avec léger crochet repose-index
        c.bm_prisme(bm, [
            (-0.0465, 0.0080), (-0.0405, 0.0115), (-0.0380, -0.0210), (-0.0435, -0.0260),
            (-0.0472, -0.0200), (-0.0445, -0.0060)
        ], -0.0058, 0.0058)
        # 3 micro-crans sur la face avant du pontet (repose-index)
        for k in range(3):
            zk = -0.0175 + k * 0.0065
            c.bm_boite(bm, (-0.0052, -0.0478, zk), (0.0052, -0.0448, zk + 0.0024))
        # Montant arrière oblique reliant le bas du pontet au devant de la crosse
        c.bm_prisme(bm, [
            (0.0070, -0.0225), (0.0130, -0.0220), (0.0185, 0.0085), (0.0125, 0.0110)
        ], -0.0056, 0.0056)

        # 1h) Arche furtive de la hausse arrière (passe à Z = 0.0802 .. 0.0858, 3.4 mm au-dessus du chien !)
        c.bm_loft(bm, [
            sec_rect_chanf(0.0115, 0.0802, 0.0858, 0.0100, ch=0.0014),
            sec_rect_chanf(0.0285, 0.0802, 0.0858, 0.0092, ch=0.0014),
        ])

    ev.ajouter_partie("Corps_Carcasse", "Carcasse_Titane", _carcasse_structure, "Titane", bevel=0.0006, bevel_seg=1)

    def _carcasse_carbone(bm):
        # Plaques internes carbone en retrait dans la fenêtre squelette (profondeur mécanique 3D)
        for sx in (1, -1):
            xa, xb = (0.0052, 0.0086) if sx > 0 else (-0.0086, -0.0052)
            c.bm_prisme(bm, [
                (0.0175, 0.0210), (0.0365, 0.0210), (0.0365, 0.0560), (0.0175, 0.0560)
            ], xa, xb)
        # Bande supérieure carbone incrustée sur le pont au-dessus du barillet
        c.bm_boite(bm, (-0.0062, -0.0540, 0.0824), (0.0062, 0.0090, 0.0840))

    ev.ajouter_partie("Corps_Carcasse", "Carcasse_Carbone", _carcasse_carbone, "Carbone", bevel=0.0003, bevel_seg=1)

    def _carcasse_acier(bm):
        # Cran de mire arrière en U parfaitement dégagé (sommet EXACT Z = 0.0942, fente ±0.0033)
        for sx in (1, -1):
            xa, xb = (0.0033, 0.0076) if sx > 0 else (-0.0076, -0.0033)
            c.bm_prisme(bm, [
                (0.0145, 0.0854), (0.0285, 0.0854), (0.0285, VISEE_Z),
                (0.0205, VISEE_Z), (0.0145, 0.0892)
            ], xa, xb)
        # Loquet de déverrouillage barillet furtif cranté sur flanc gauche (+X)
        c.bm_prisme(bm, [
            (0.0085, 0.0468), (0.0220, 0.0468), (0.0245, 0.0512), (0.0220, 0.0556), (0.0085, 0.0556)
        ], 0.0148, 0.0182)
        for k in range(3):
            yk = 0.0110 + k * 0.0036
            c.bm_boite(bm, (0.0176, yk, 0.0478), (0.0188, yk + 0.0014, 0.0546))

    def _carcasse_vis(bm):
        # Axes / vis Torx mécaniques sur les flancs (zéro biseau coûteux)
        for (py, pz, r) in (
            (0.0210, 0.0410, 0.0024),   # axe chien
            (-0.0075, 0.0115, 0.0020),  # axe détente
            (0.0360, 0.0205, 0.0020),   # vis arrière
            (-0.0565, 0.0260, 0.0020),  # vis avant
            (-0.0565, 0.0620, 0.0019),  # vis pont avant
        ):
            for sx in (1, -1):
                c.bm_vis(bm, (sx * 0.0154, py, pz), axe="X", rayon=r, prof=0.0012, seg=8)

    ev.ajouter_partie("Corps_Carcasse", "Carcasse_Acier", _carcasse_acier, "AcierFroid", bevel=0.0003, bevel_seg=1)
    ev.ajouter_partie("Corps_Carcasse", "Carcasse_Vis", _carcasse_vis, "AcierFroid", bevel=0.0, lisse=False)

    # ============================================================== 2) CANON INTERNE & PONT AVANT
    def _canon_bridge(bm):
        # Pont avant furtif (Y = -0.058 .. -0.122), forme le berceau creusé pour Corps_Capot !
        # Flancs latéraux (montent jusqu'à Z = 0.0835 sur les bords, laissent un berceau central Z = 0.0792)
        c.bm_loft(bm, [
            sec_furtive(-0.0580, 0.0475, 0.0792, 0.0156, 0.0132, 0.0132, 0.0745, 0.0515),
            sec_furtive(-0.1220, 0.0475, 0.0792, 0.0148, 0.0124, 0.0124, 0.0740, 0.0515),
        ])
        # Joues latérales hautes encadrant Corps_Capot (X = ±0.0102 .. ±0.0142, Z = 0.0785 .. 0.0842)
        for sx in (1, -1):
            xa, xb = (0.0102, 0.0142) if sx > 0 else (-0.0142, -0.0102)
            c.bm_prisme(bm, [
                (-0.1210, 0.0782), (-0.0580, 0.0782), (-0.0580, 0.0835), (-0.1190, 0.0835)
            ], xa, xb)
        # Sous-garde furtive protégeant la tige d'éjection (Y = -0.058 .. -0.114), dégagée côté +X en bas
        c.bm_loft(bm, [
            sec_furtive(-0.0580, 0.0320, 0.0505, 0.0130, 0.0124, 0.0095, 0.0475, 0.0365),
            sec_furtive(-0.1120, 0.0345, 0.0505, 0.0122, 0.0118, 0.0088, 0.0475, 0.0385),
            sec_furtive(-0.1180, 0.0390, 0.0505, 0.0112, 0.0108, 0.0082, 0.0475, 0.0415),
        ])
        # Rail tactique compact inférieur (3 créneaux Picatinny propres)
        c.bm_loft(bm, [
            sec_rect_chanf(-0.0640, 0.0278, 0.0332, 0.0086, ch=0.0014),
            sec_rect_chanf(-0.1090, 0.0298, 0.0352, 0.0082, ch=0.0014),
        ])
        for k in range(3):
            yk = -0.0700 - k * 0.0135
            c.bm_boite(bm, (-0.0092, yk - 0.0055, 0.0274 + k * 0.0006), (0.0092, yk, 0.0308 + k * 0.0006))

    ev.ajouter_partie("Corps_Canon", "Canon_Bridge", _canon_bridge, "Titane", bevel=0.0006, bevel_seg=1)

    def _canon_interne(bm):
        # Canon match interne en acier froid (traverse le silencieux jusqu'à Y = -0.232 : visible quand le silencieux coulisse !)
        c.bm_cyl(bm, 0.0086, -0.0435, -0.2280, (0.0, ZB), seg=16, axe="Y")
        # Collier guide usiné où s'emboîte le manchon silencieux (Y = -0.114 .. -0.124)
        c.bm_cyl(bm, 0.0108, -0.1145, -0.1235, (0.0, ZB), seg=16, axe="Y")
        # 5 anneaux / rainures de refroidissement usinés sur le canon interne
        for k in range(5):
            yk = -0.134 - k * 0.0185
            c.bm_anneau(bm, (0.0, yk, ZB), 0.0098, 0.0082, 0.0055, axe="Y", seg=16)
        # Couronne interne de bouche (anneau creux)
        c.bm_anneau(bm, (0.0, -0.2300, ZB), 0.0084, 0.0052, 0.0045, axe="Y", seg=16)
        # Berceau interne acier sous le capot
        c.bm_boite(bm, (-0.0068, -0.1190, 0.0785), (0.0068, -0.0620, 0.0798))

    ev.ajouter_partie("Corps_Canon", "Canon_Interne", _canon_interne, "AcierFroid", bevel=0.0, lisse=True)

    # ============================================================== 3) CORPS_SILENCIEUX (ARTICULÉ — COULISSE EN Y)
    def _silencieux_titane(bm):
        # Manchon silencieux carré furtif B-2 (Y = -0.116 .. -0.229 corps principal + bouche creuse jusqu'à -0.240)
        # Profil trapézoïdal-biseauté ultra net (haut Z=0.0836, bas Z=0.0365, largeur ±0.0168)
        s0 = sec_furtive(-0.1160, 0.0385, 0.0830, 0.0158, 0.0108, 0.0114, 0.0755, 0.0455)
        s1 = sec_furtive(-0.1230, 0.0365, 0.0836, 0.0168, 0.0112, 0.0124, 0.0758, 0.0445)
        s2 = sec_furtive(-0.2280, 0.0365, 0.0836, 0.0168, 0.0112, 0.0124, 0.0758, 0.0445)
        c.bm_loft(bm, [s0, s1, s2])

        # Face avant creuse (Y = -0.228 .. -0.240) : vraie cavité de bouche furtive sans booléen !
        ext_xz = [
            (0.0104, 0.0828), (0.0158, 0.0752), (0.0158, 0.0452), (0.0114, 0.0375),
            (-0.0114, 0.0375), (-0.0158, 0.0452), (-0.0158, 0.0752), (-0.0104, 0.0828),
        ]
        r_in = 0.0082
        int_xz = [
            (r_in * math.cos(math.radians(67.5 - 45.0 * k)), ZB + r_in * math.sin(math.radians(67.5 - 45.0 * k)))
            for k in range(8)
        ]
        bm_tube_rect_creux(bm, -0.2280, Y_BOUCHE, ext_xz, int_xz)

        # Déflecteur inférieur furtif en biseau sous le nez du silencieux
        c.bm_loft(bm, [
            sec_rect_chanf(-0.1280, 0.0342, 0.0375, 0.0106, ch=0.0014),
            sec_rect_chanf(-0.2260, 0.0342, 0.0375, 0.0102, ch=0.0014),
            sec_rect_chanf(-0.2360, 0.0365, 0.0382, 0.0086, ch=0.0012),
        ])

        # Basses joues furtives de protection de chaque côté du guidon (restent sous Z=0.0875 -> ADS libre)
        for sx in (1, -1):
            xa, xb = (0.0048, 0.0074) if sx > 0 else (-0.0074, -0.0048)
            c.bm_prisme(bm, [
                (-0.2355, 0.0830), (-0.2225, 0.0830), (-0.2255, 0.0872), (-0.2340, 0.0872)
            ], xa, xb)

    ev.ajouter_partie("Corps_Silencieux", "Silencieux_Titane", _silencieux_titane, "Titane", bevel=0.0006, bevel_seg=1)

    def _silencieux_carbone(bm):
        # Panneaux acoustiques en carbone tissé plaqués sur les flancs et le dessus du silencieux
        for sx in (1, -1):
            xa, xb = (0.0162, 0.0174) if sx > 0 else (-0.0174, -0.0162)
            c.bm_prisme(bm, [
                (-0.2200, 0.0475), (-0.1300, 0.0475), (-0.1300, 0.0725), (-0.2200, 0.0725)
            ], xa, xb)
        # Bande supérieure carbone mate anti-reflet (sous Z=0.0844, largement sous ADS)
        c.bm_boite(bm, (-0.0078, -0.2190, 0.0832), (0.0078, -0.1280, 0.0844))

    ev.ajouter_partie("Corps_Silencieux", "Silencieux_Carbone", _silencieux_carbone, "Carbone", bevel=0.0003, bevel_seg=1)

    def _silencieux_acier(bm):
        # 5 micro-ailettes / rainures d'usinage obliques sur les pans biseautés supérieurs du silencieux
        for k in range(5):
            yk = -0.1360 - k * 0.0175
            for sx in (1, -1):
                M = (
                    Matrix.Translation((sx * 0.0141, yk, 0.0796))
                    @ Matrix.Rotation(sx * math.radians(36.0), 4, "Y")
                )
                c.bm_boite(bm, (-0.0014, -0.0042, -0.0010), (0.0014, 0.0042, 0.0010), xform=M)
        # Guidon fin furtif centré en X=0, Y = -0.223 .. -0.235 (strictement devant Y=-0.22), sommet EXACT Z = 0.0942
        c.bm_prisme(bm, [
            (-0.2355, 0.0830), (-0.2230, 0.0830), (-0.2230, VISEE_Z),
            (-0.2268, VISEE_Z), (-0.2355, 0.0875)
        ], -0.00125, 0.00125)

    def _silencieux_anneaux(bm):
        # Bague de bouche usinée interne en acier froid + petits rivets latéraux (zéro biseau coûteux)
        c.bm_anneau(bm, (0.0, Y_BOUCHE + 0.0018, ZB), 0.0083, 0.0056, 0.0040, axe="Y", seg=16)
        for py in (-0.1260, -0.2230):
            for sx in (1, -1):
                c.bm_vis(bm, (sx * 0.0168, py, 0.0600), axe="X", rayon=0.0017, prof=0.0010, seg=8)

    ev.ajouter_partie("Corps_Silencieux", "Silencieux_Acier", _silencieux_acier, "AcierFroid", bevel=0.0002, bevel_seg=1)
    ev.ajouter_partie("Corps_Silencieux", "Silencieux_Anneaux", _silencieux_anneaux, "AcierFroid", bevel=0.0, lisse=True)

    # ============================================================== 4) CORPS_CAPOT (ARTICULÉ — PIVOTE AUTOUR AXECAPOT)
    def _capot_titane(bm):
        # Petit capot optique supérieur furtif entre Y = -0.0620 et Y = -0.1225, sous Z = 0.0882 (< 0.091)
        # Biseau arrière dégagé à Y = -0.0620 pour pivoter librement autour de Marqueur_AxeCapot (0, -0.060, 0.086) !
        s0 = sec_furtive(-0.0620, 0.0836, 0.0878, 0.0092, 0.0066, 0.0086, 0.0862, 0.0842)
        s1 = sec_furtive(-0.0685, 0.0820, 0.0882, 0.0096, 0.0068, 0.0092, 0.0856, 0.0826)
        s2 = sec_furtive(-0.1140, 0.0820, 0.0880, 0.0096, 0.0068, 0.0092, 0.0855, 0.0826)
        s3 = sec_furtive(-0.1225, 0.0820, 0.0852, 0.0088, 0.0058, 0.0084, 0.0838, 0.0824)
        c.bm_loft(bm, [s0, s1, s2, s3])

    ev.ajouter_partie("Corps_Capot", "Capot_Titane", _capot_titane, "Titane", bevel=0.0004, bevel_seg=1)

    def _capot_details(bm):
        # Incrustation carbone sur le dessus du capot
        c.bm_boite(bm, (-0.0050, -0.1130, 0.0876), (0.0050, -0.0685, 0.0886))

    ev.ajouter_partie("Corps_Capot", "Capot_Carbone", _capot_details, "Carbone", bevel=0.0002, bevel_seg=1)

    def _capot_charniere(bm):
        # Charnière de pivot centrée exactement sur Marqueur_AxeCapot (0.0, -0.060, 0.086) + micro-stries de préhension
        c.bm_cyl(bm, 0.0014, -0.0088, 0.0088, (-0.0600, 0.0860), seg=10, axe="X")
        for k in range(3):
            yk = -0.1040 - k * 0.0045
            for sx in (1, -1):
                c.bm_boite(bm, (sx * 0.0091, yk - 0.0014, 0.0832), (sx * 0.0101, yk, 0.0858))

    ev.ajouter_partie("Corps_Capot", "Capot_Acier", _capot_charniere, "AcierFroid", bevel=0.0, lisse=True)

    # ============================================================== 5) CORPS_COEUR_LUEUR (TRITIUM MENTHE ULTRA FIN)
    def _coeur_tritium(bm):
        # Fin noyau tritium segmenté (3 tubes fins dans le berceau sous Corps_Capot : révélés à l'ouverture !)
        for k in range(3):
            y0 = -0.0675 - k * 0.0165
            y1 = y0 - 0.0125
            c.bm_cyl(bm, 0.0021, y0, y1, (0.0, 0.0806), seg=10, axe="Y")
        # 2 micro-filets latéraux rasoirs sous le capot (subtil éclat menthe même fermé)
        for sx in (1, -1):
            xa, xb = (0.0094, 0.0103) if sx > 0 else (-0.0103, -0.0094)
            c.bm_boite(bm, (xa, -0.1140, 0.0808), (xb, -0.0680, 0.0818))
            # Très fine fente furtive sur le flanc haut de carcasse (1.0 mm)
            fxa, fxb = (0.0151, 0.0160) if sx > 0 else (-0.0160, -0.0151)
            c.bm_boite(bm, (fxa, -0.0520, 0.0748), (fxb, 0.0040, 0.0758))
        # Points de mire tritium (2 micro-points hausse + 1 micro-point guidon)
        for sx in (1, -1):
            cx_d = sx * 0.0054
            c.bm_boite(bm, (cx_d - 0.0008, 0.0282, VISEE_Z - 0.0032), (cx_d + 0.0008, 0.0289, VISEE_Z - 0.0014))
        c.bm_boite(bm, (-0.0008, -0.2233, VISEE_Z - 0.0030), (0.0008, -0.2226, VISEE_Z - 0.0010))

    ev.ajouter_partie("Corps_Coeur_Lueur", "Coeur_Tritium", _coeur_tritium, "Tritium", bevel=0.0, lisse=False)

    # ============================================================== 6) CROSSE DROITE COMPÉTITION EN CARBONE PERFORÉ
    def _crosse_structure(bm):
        # Armature interne titane droite & anguleuse enveloppant proprement Marqueur_Prise = (0.0, 0.028, -0.014)
        # Angle plus droit (compétition tactique) descendant à Z = -0.115, talon arrière anguleux à Y = +0.076
        c.bm_prisme(bm, [
            (0.0110, 0.0120), (0.0135, -0.0150), (0.0185, -0.0480), (0.0245, -0.0820),
            (0.0295, -0.1060), (0.0410, -0.1150), (0.0680, -0.1135), (0.0765, -0.1010),
            (0.0685, -0.0640), (0.0595, -0.0220), (0.0520, 0.0180), (0.0445, 0.0400),
            (0.0320, 0.0160)
        ], -0.0126, 0.0126)
        # Talon anguleux tactique biseauté (pommeau compétition)
        c.bm_prisme(bm, [
            (0.0270, -0.1040), (0.0405, -0.1175), (0.0695, -0.1160), (0.0790, -0.1010),
            (0.0755, -0.0955), (0.0670, -0.1080), (0.0415, -0.1095), (0.0305, -0.1010)
        ], -0.0155, 0.0155)
        # Stries antidérapantes avant sur le devant droit de la poignée
        for k in range(6):
            t = k / 5.0
            yk = 0.0145 + t * 0.0120
            zk = -0.0200 - t * 0.0720
            c.bm_boite(bm, (-0.0112, yk - 0.0018, zk - 0.0022), (0.0112, yk + 0.0012, zk + 0.0022))

    ev.ajouter_partie("Corps_Crosse", "Crosse_Armature", _crosse_structure, "Titane", bevel=0.0007, bevel_seg=1)

    def _crosse_carbone(bm):
        # Plaquettes latérales en carbone tissé avec 3 AJOURAGES PERFORÉS diagonaux (construits sans booléen !)
        # Chaque plaquette est divisée en 4 bandes parallèles obliques + 2 montants d'encadrement avant/arrière
        for sx in (1, -1):
            xa, xb = (0.0118, 0.0176) if sx > 0 else (-0.0176, -0.0118)
            # Montant avant de la plaquette
            c.bm_prisme(bm, [
                (0.0165, 0.0020), (0.0255, 0.0020), (0.0395, -0.0980), (0.0315, -0.1000)
            ], xa, xb)
            # Montant arrière de la plaquette
            c.bm_prisme(bm, [
                (0.0435, 0.0220), (0.0505, 0.0180), (0.0715, -0.0950), (0.0625, -0.0970)
            ], xa, xb)
            # 4 traverses obliques carbone laissant 3 vraies fentes perforées laissant voir l'armature titane/acier !
            bandes = [
                ((0.0235, 0.0040), (0.0455, 0.0160), (0.0485, 0.0020), (0.0255, -0.0100)),
                ((0.0270, -0.0200), (0.0510, -0.0080), (0.0535, -0.0225), (0.0290, -0.0345)),
                ((0.0305, -0.0450), (0.0560, -0.0330), (0.0588, -0.0475), (0.0328, -0.0595)),
                ((0.0345, -0.0700), (0.0615, -0.0580), (0.0655, -0.0940), (0.0385, -0.0985)),
            ]
            for pts in bandes:
                c.bm_prisme(bm, list(pts), xa, xb)

    ev.ajouter_partie("Corps_Crosse", "Crosse_Carbone", _crosse_carbone, "Carbone", bevel=0.0008, bevel_seg=1)

    def _crosse_vis(bm):
        # Vis de plaquettes + anneau dragonne intégré dans le talon
        for (py, pz) in ((0.0370, -0.0040), (0.0510, -0.0800)):
            for sx in (1, -1):
                c.bm_vis(bm, (sx * 0.0176, py, pz), axe="X", rayon=0.0026, prof=0.0012, seg=8)
        # Insert métallique brillant au fond des fentes perforées (contraste mécanique)
        for sx in (1, -1):
            xa, xb = (0.0114, 0.0130) if sx > 0 else (-0.0130, -0.0114)
            c.bm_prisme(bm, [
                (0.0260, -0.0080), (0.0490, -0.0080), (0.0610, -0.0660), (0.0350, -0.0660)
            ], xa, xb)
        # Axe transversal de dragonne dans le talon
        c.bm_cyl(bm, 0.0024, -0.0160, 0.0160, (0.0640, -0.1090), seg=10, axe="X")

    ev.ajouter_partie("Corps_Crosse", "Crosse_Acier", _crosse_vis, "AcierFroid", bevel=0.0, lisse=True)

    # ============================================================== 7) BARILLET FURTIF + 6 CARTOUCHES + GRUE
    ev.construire_barillet_complet(
        centre=(0.0, CY, CZ),
        r_cyl=0.0215,
        longueur=0.0460,
        mat_corps="Titane",
        mat_detail="AcierFroid",
        mat_douille="Douille",
        mat_ogive="AcierFroid",
        mat_lueur=None,          # On sculpte nos 6 micro-points tritium discrets sur mesure ci-dessous !
        style="stealth",
        segments_ext=24,
        y_tige_av=-0.100,        # Rentre proprement sous le pont avant, sans gêner le silencieux !
    )

    # 6 micro-encoches usinées autour des points tritium sur le barillet furtif
    def _barillet_index(bm):
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k)
            hx = (0.0209) * math.cos(ang)
            hz = CZ + (0.0209) * math.sin(ang)
            M = Matrix.Translation((hx, CY, hz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0006, -0.0038, -0.0020), (0.0007, 0.0038, 0.0020), xform=M)

    ev.ajouter_partie("Barillet", "Barillet_Index", _barillet_index, "AcierFroid", bevel=0.0, lisse=False)

    # 6 micro-points tritium discrets sur le barillet (Barillet_Lueur)
    def _barillet_tritium(bm):
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k)
            hx = (0.0213) * math.cos(ang)
            hz = CZ + (0.0213) * math.sin(ang)
            M = Matrix.Translation((hx, CY, hz)) @ Matrix.Rotation(-ang, 4, "Y")
            c.bm_boite(bm, (-0.0004, -0.0022, -0.0010), (0.0006, 0.0022, 0.0010), xform=M)

    ev.ajouter_partie("Barillet_Lueur", "Barillet_MicroTritium", _barillet_tritium, "Tritium", bevel=0.0, lisse=False)

    # ============================================================== 8) CHIEN BAS CARÉNÉ DISCRET (ABATTU)
    def _chien(bm):
        # Modelé ABATTU autour d'AxeChien = (0.0, 0.021, 0.041).
        # Profil bas tactique caréné : pivote de 24° (-0.42 rad) sans toucher la carcasse ni obstruer l'ADS !
        c.bm_prisme(bm, [
            (0.0138, 0.0365), (0.0265, 0.0355), (0.0315, 0.0525), (0.0395, 0.0680),
            (0.0380, 0.0725), (0.0285, 0.0762), (0.0190, 0.0738), (0.0132, 0.0605)
        ], -0.0038, 0.0038)
        # 3 micro-stries sur la rampe de pouce basse
        for k in range(3):
            t = k / 2.0
            yk = 0.0285 + t * 0.0082
            zk = 0.0758 - t * 0.0038
            c.bm_boite(bm, (-0.0040, yk - 0.0010, zk - 0.0008), (0.0040, yk + 0.0010, zk + 0.0010))

    ev.ajouter_partie("Chien", "Chien_Furtif", _chien, "AcierFroid", bevel=0.0004, bevel_seg=1)

    # ============================================================== 9) DÉTENTE PLATE COMPÉTITION
    def _detente(bm):
        # Pivot AxeDetente = (0.0, -0.0075, 0.0115) — lame droite de compétition tactique !
        c.bm_prisme(bm, [
            (-0.0108, 0.0125), (-0.0042, 0.0125), (-0.0052, -0.0020),
            (-0.0082, -0.0155), (-0.0128, -0.0155), (-0.0116, -0.0015)
        ], -0.0032, 0.0032)
        # Sabot tactile plat avant
        c.bm_boite(bm, (-0.0036, -0.0132, -0.0148), (0.0036, -0.0112, -0.0015))

    ev.ajouter_partie("Detente", "Detente_Match", _detente, "AcierFroid", bevel=0.0004, bevel_seg=1)

    # ============================================================== 10) MARQUEURS OBLIGATOIRES & ARTICULÉS
    ev.poser_marqueurs_base(bout=Vector((0.0, Y_BOUCHE, ZB)))
    ev.marqueur("AxeSilencieux", (0.0, -0.1750, 0.0600))
    ev.marqueur("AxeCapot", (0.0, -0.0600, 0.0860))

    # ============================================================== 11) PIPELINE + FICHE JSON
    fiche = dict(
        corps=(78, 88, 96),
        mat_corps="Metal",
        crosse=(54, 58, 66),
        mat_crosse="SmoothPlastic",
        detail=(174, 184, 192),
        accent=(48, 255, 202),
        lueur_rgb=(48, 255, 202),
        extra={
            "rarete": "EPIC",
            "titre": "Ombre Tactique",
            "lueurs": ["Corps_Coeur_Lueur", "Barillet_Lueur"],
            "couleurLueur": [48, 255, 202],
            "piecesArticulees": ["Corps_Silencieux", "Corps_Capot"],
        },
    )
    return ev.executer_pipeline(fiche)


if __name__ == "__main__":
    construire_specter()
