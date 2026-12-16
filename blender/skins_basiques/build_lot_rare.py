"""
SIX SHOTS — Lot de 9 Sheriffs RARE sculptés (complète Sovereign -> 10 Sheriffs RARE au total).
Skins : Glacier, Venom, Solaris, Crimsonite, Sakura, Cobalt, Viper, Nebula, Aegis.

Usage headless (GPU OptiX) :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P build_lot_rare.py
Optionnel : variable d'environnement LOT_SKINS="Glacier,Venom,Solaris" pour ne générer qu'un sous-lot.
"""
import os
import sys
import math
import bpy
from mathutils import Vector

sys.path.insert(0, r"C:\Users\User\Documents\SixShots\blender\skins_basiques")
import forge_rare as F
from forge_rare import (
    Forge, ZB, ZC, YC, R_CYL, CY0, CY1, Y_BOUCHE, TOP, STRAP, FEN_BAS, DEMI, CHANF,
    ZM_BAS, ZM_HAUT, DEMI_M, CT_M, AXE_CHIEN, AXE_DET, VISEE_Z, Z_POINTS,
    bm_prisme, bm_loft, bm_boite, bm_cyl, bm_vis_hex, sec8, octogone, trig,
)


# =================================================================== AIDES GÉOMÉTRIE PARTAGÉES
def _pans_carcasse(bm, top=TOP, chanf=CHANF, demi=DEMI, y1=0.0155, y2=0.0320, z2=0.0680, y3=0.0440, z3=0.0605):
    e = 0.003
    for sx in (1, -1):
        def tri(zt):
            return [(sx * (demi - chanf - e), zt + e), (sx * (demi + e), zt - chanf - e), (sx * (demi + e), zt + e)]
        bm_prisme(bm, tri(top), -0.058, y1 + 0.0005, axe="Y")
        bm_loft(bm, [
            [(x, y1, z) for x, z in tri(top)],
            [(x, y2, z) for x, z in tri(z2)],
            [(x, y3, z) for x, z in tri(z3)],
        ])


def _carcasse_base(f, profil, mat_corps="Primary", mat_trim="Trim", mat_dark="Dark",
                   pontet_ext=None, pontet_int=None, style_hausse="aile",
                   flanc_trim=None, pont_rails=True):
    carc = f.piece("Carcasse", lambda bm: bm_prisme(bm, profil, -DEMI, DEMI),
                   "Corps_Carcasse", [mat_corps, mat_dark], biseau=0.00075, segs=1, angle=32)
    f.couper_carcasse_standard(carc)
    f.couper(carc, lambda bm: (
        bm_boite(bm, (-0.0036, -0.0550, TOP - 0.0012), (0.0036, 0.0030, TOP + 0.005)),
        [bm_prisme(bm, [(0.0090, 0.0205), (0.0290, 0.0235), (0.0405, 0.0385),
                        (0.0355, 0.0450), (0.0090, 0.0425)],
                   *sorted((sx * (DEMI - 0.0009), sx * (DEMI + 0.008)))) for sx in (1, -1)],
    ), idx=1)
    f.couper(carc, _pans_carcasse, idx=0)

    if pont_rails:
        for sx in (1, -1):
            a, b = sorted((sx * 0.0044, sx * 0.0086))
            f.piece("Pont_Trim", lambda bm, a=a, b=b: bm_prisme(
                bm, [(-0.0510, TOP - 0.0005), (-0.0510, TOP + 0.0011),
                     (0.0020, TOP + 0.0011), (0.0045, TOP - 0.0005)], a, b),
                    "Corps_Carcasse", [mat_trim], biseau=0.00025, segs=1, angle=35)

    flanc_pts = flanc_trim or [(0.0085, 0.0565), (0.0295, 0.0585), (0.0420, 0.0525),
                               (0.0405, 0.0492), (0.0285, 0.0548), (0.0085, 0.0532)]
    for sx in (1, -1):
        a, b = sorted((sx * (DEMI - 0.0004), sx * (DEMI + 0.0009)))
        f.piece("Flanc_Trim", lambda bm, a=a, b=b, pts=flanc_pts: bm_prisme(bm, pts, a, b),
                "Corps_Carcasse", [mat_trim], biseau=0.0002, segs=1, angle=35)
        f.piece("Bas_Trim", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.0475, 0.0110), (-0.0475, 0.0144), (0.0070, 0.0144), (0.0070, 0.0110)], a, b),
                "Corps_Carcasse", [mat_trim], biseau=0.0002, segs=1, angle=35)

    p_ext = pontet_ext or [(-0.0475, 0.0120), (-0.0505, -0.0040), (-0.0460, -0.0225), (-0.0365, -0.0285),
                           (-0.0060, -0.0285), (0.0085, -0.0245), (0.0165, -0.0155), (0.0195, -0.0035), (0.0195, 0.0120)]
    p_int = pontet_int or [(-0.0415, 0.0140), (-0.0432, -0.0035), (-0.0392, -0.0185), (-0.0325, -0.0228),
                           (-0.0070, -0.0228), (0.0055, -0.0195), (0.0110, -0.0120), (0.0130, -0.0025), (0.0130, 0.0140)]
    pontet = f.piece("Pontet", lambda bm: bm_prisme(bm, p_ext, -0.0045, 0.0045),
                     "Corps_Carcasse", [mat_corps], biseau=0.00065, segs=1, angle=32)
    f.couper(pontet, lambda bm: bm_prisme(bm, p_int, -0.012, 0.012))

    # Loquet & visserie
    f.piece("Loquet", lambda bm: bm_prisme(
        bm, [(0.0085, 0.0445), (0.0235, 0.0440), (0.0265, 0.0480), (0.0235, 0.0520), (0.0085, 0.0515)],
        DEMI - 0.0006, DEMI + 0.0024), "Corps_Carcasse", [mat_trim], biseau=0.0003, segs=1, angle=32)
    f.piece("Loquet_Stries", lambda bm: [
        bm_boite(bm, (DEMI + 0.0022, y, 0.0456), (DEMI + 0.0030, y + 0.0010, 0.0504))
        for y in (0.0120, 0.0150, 0.0180, 0.0210)
    ], "Corps_Carcasse", [mat_trim], lisse=False)
    f.piece("Vis_Carcasse", lambda bm: [
        bm_vis_hex(bm, sx, DEMI, y, z)
        for sx in (1, -1) for (y, z) in ((0.0390, 0.0545), (-0.0345, 0.0170), (AXE_CHIEN.y, AXE_CHIEN.z))
    ], "Corps_Carcasse", [mat_trim], lisse=False)
    return carc


def _chien_et_detente(f, style="losange", mat_chien="Trim", mat_det="Trim"):
    if style == "crochet":
        pts = [(0.0115, 0.0440), (0.0115, 0.0705), (0.0165, 0.0760), (0.0310, 0.0835),
               (0.0485, 0.0910), (0.0555, 0.0895), (0.0565, 0.0850), (0.0495, 0.0830),
               (0.0390, 0.0770), (0.0325, 0.0680), (0.0295, 0.0560), (0.0290, 0.0430),
               (0.0255, 0.0345), (0.0170, 0.0340), (0.0125, 0.0385)]
        fen = [(0.0310, 0.0790), (0.0405, 0.0820), (0.0355, 0.0735), (0.0255, 0.0715)]
    elif style == "droit":
        pts = [(0.0115, 0.0440), (0.0115, 0.0710), (0.0155, 0.0750), (0.0330, 0.0810),
               (0.0510, 0.0865), (0.0550, 0.0850), (0.0535, 0.0805), (0.0410, 0.0760),
               (0.0330, 0.0685), (0.0295, 0.0565), (0.0290, 0.0430), (0.0255, 0.0345),
               (0.0170, 0.0340), (0.0125, 0.0385)]
        fen = [(0.0250, 0.0745), (0.0375, 0.0785), (0.0360, 0.0740), (0.0245, 0.0700)]
    else:
        pts = [(0.0115, 0.0440), (0.0115, 0.0705), (0.0160, 0.0755), (0.0295, 0.0820),
               (0.0445, 0.0885), (0.0525, 0.0902), (0.0560, 0.0872), (0.0535, 0.0830),
               (0.0425, 0.0778), (0.0340, 0.0700), (0.0300, 0.0580), (0.0290, 0.0430),
               (0.0255, 0.0345), (0.0170, 0.0340), (0.0125, 0.0385)]
        fen = [(0.0295, 0.0785), (0.0375, 0.0790), (0.0305, 0.0715), (0.0225, 0.0710)]
    ch = f.piece("Chien_Corps", lambda bm: bm_prisme(bm, pts, -0.0040, 0.0040),
                 "Chien", [mat_chien], biseau=0.0004, segs=1, angle=32)
    f.couper(ch, lambda bm: bm_prisme(bm, fen, -0.012, 0.012))

    det = [(-0.0108, 0.0185), (-0.0042, 0.0185), (-0.0042, 0.0070), (-0.0058, -0.0020),
           (-0.0076, -0.0095), (-0.0098, -0.0155), (-0.0122, -0.0172), (-0.0138, -0.0155),
           (-0.0122, -0.0110), (-0.0110, -0.0040), (-0.0112, 0.0060)]
    f.piece("Detente_Corps", lambda bm: bm_prisme(bm, det, -0.0029, 0.0029),
            "Detente", [mat_det], biseau=0.0004, segs=1, angle=32)


def _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="losange", style_pommeau="octo"):
    crosse_pts = [
        (0.0100, 0.0102), (0.0155, -0.0085), (0.0215, -0.0215), (0.0205, -0.0320),
        (0.0265, -0.0465), (0.0285, -0.0545), (0.0275, -0.0655), (0.0325, -0.0790),
        (0.0345, -0.0915), (0.0340, -0.1045), (0.0395, -0.1145),
        (0.0705, -0.1145), (0.0825, -0.1055), (0.0795, -0.0900), (0.0705, -0.0460),
        (0.0600, -0.0040), (0.0525, 0.0220), (0.0465, 0.0365), (0.0395, 0.0375), (0.0295, 0.0195),
    ]
    pan_pts = [
        (0.0235, -0.0105), (0.0390, -0.0990), (0.0435, -0.1060), (0.0685, -0.1060),
        (0.0750, -0.0965), (0.0665, -0.0480), (0.0565, -0.0070), (0.0500, 0.0165),
        (0.0450, 0.0290), (0.0395, 0.0300), (0.0315, 0.0160), (0.0245, 0.0045),
    ]
    f.piece("Crosse_Spine", lambda bm: bm_prisme(bm, crosse_pts, -0.0145, 0.0145),
            "Corps_Crosse", [mat_spine], biseau=0.0020, segs=1, angle=28)

    for sx in (1, -1):
        a, b = sorted((sx * 0.0132, sx * 0.0180))
        f.piece("Plaquette", lambda bm, a=a, b=b: bm_prisme(bm, pan_pts, a, b),
                "Corps_Crosse", [mat_panel], biseau=0.0013, segs=1, angle=30)
        am, bm_x = sorted((sx * 0.0174, sx * 0.0189))
        if style_ecusson == "chevron":
            epts = [(0.0430, -0.0460), (0.0545, -0.0560), (0.0620, -0.0560), (0.0505, -0.0460),
                    (0.0565, -0.0355), (0.0490, -0.0355)]
        elif style_ecusson == "bouclier":
            epts = [(0.0445, -0.0420), (0.0565, -0.0420), (0.0585, -0.0550), (0.0520, -0.0680), (0.0435, -0.0550)]
        elif style_ecusson == "bande":
            epts = [(0.0375, -0.0520), (0.0605, -0.0415), (0.0618, -0.0485), (0.0388, -0.0590)]
        else:  # losange
            epts = [(0.0495, -0.0450), (0.0560, -0.0555), (0.0510, -0.0665), (0.0445, -0.0560)]
        f.piece("Medaillon", lambda bm, a=am, b=bm_x, pts=epts: bm_prisme(bm, pts, a, b),
                "Corps_Crosse", [mat_ecusson], biseau=0.00025, segs=1, angle=35)
        f.piece("Vis_Crosse", lambda bm, sx=sx: [
            bm_vis_hex(bm, sx, 0.0180, y, z, r=0.0015, h=0.0005)
            for (y, z) in ((0.0415, 0.0135), (0.0575, -0.0910))
        ], "Corps_Crosse", [mat_ecusson], lisse=False)

    # Pommeau + gemme lumineuse
    if style_pommeau == "biseau":
        f.piece("Pommeau", lambda bm: bm_loft(bm, [
            [(0.0160, 0.0380, -0.1100), (0.0160, 0.0740, -0.1100), (0.0090, 0.0830, -0.1100),
             (-0.0090, 0.0830, -0.1100), (-0.0160, 0.0740, -0.1100), (-0.0160, 0.0380, -0.1100)],
            [(0.0180, 0.0360, -0.1190), (0.0180, 0.0770, -0.1190), (0.0095, 0.0885, -0.1190),
             (-0.0095, 0.0885, -0.1190), (-0.0180, 0.0770, -0.1190), (-0.0180, 0.0360, -0.1190)],
            [(0.0110, 0.0440, -0.1235), (0.0110, 0.0720, -0.1235), (0.0055, 0.0810, -0.1235),
             (-0.0055, 0.0810, -0.1235), (-0.0110, 0.0720, -0.1235), (-0.0110, 0.0440, -0.1235)],
        ]), "Corps_Crosse", [mat_spine], biseau=0.00045, segs=1, angle=32)
    else:
        f.piece("Pommeau", lambda bm: bm_loft(bm, [
            [(0.0160, 0.0385, -0.1100), (0.0160, 0.0720, -0.1100), (0.0100, 0.0820, -0.1100),
             (-0.0100, 0.0820, -0.1100), (-0.0160, 0.0720, -0.1100), (-0.0160, 0.0385, -0.1100),
             (-0.0100, 0.0345, -0.1100), (0.0100, 0.0345, -0.1100)],
            [(0.0180, 0.0370, -0.1175), (0.0180, 0.0735, -0.1175), (0.0110, 0.0845, -0.1175),
             (-0.0110, 0.0845, -0.1175), (-0.0180, 0.0735, -0.1175), (-0.0180, 0.0370, -0.1175),
             (-0.0110, 0.0330, -0.1175), (0.0110, 0.0330, -0.1175)],
            [(0.0125, 0.0420, -0.1215), (0.0125, 0.0685, -0.1215), (0.0075, 0.0770, -0.1215),
             (-0.0075, 0.0770, -0.1215), (-0.0125, 0.0685, -0.1215), (-0.0125, 0.0420, -0.1215),
             (-0.0075, 0.0390, -0.1215), (0.0075, 0.0390, -0.1215)],
        ]), "Corps_Crosse", [mat_spine], biseau=0.00045, segs=1, angle=32)

    f.piece("Pommeau_Lueur", lambda bm: bm_loft(bm, [
        [(0.0055, 0.0500, -0.1205), (0.0055, 0.0650, -0.1205), (0.0000, 0.0700, -0.1205),
         (-0.0055, 0.0650, -0.1205), (-0.0055, 0.0500, -0.1205), (0.0000, 0.0450, -0.1205)],
        [(0.0028, 0.0535, -0.1248), (0.0028, 0.0615, -0.1248), (0.0000, 0.0645, -0.1248),
         (-0.0028, 0.0615, -0.1248), (-0.0028, 0.0535, -0.1248), (0.0000, 0.0505, -0.1248)],
    ]), "Corps_Lueur", ["Lueur"], lisse=False)


# =================================================================== 1) GLACIER (Cristal / Givre)
def build_glacier():
    f = Forge("Glacier", "Glacier")
    f.mat_metal_brosse("Primary", (184, 206, 226), (206, 226, 244), (242, 250, 255), (126, 152, 180), metal=0.82, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Trim", (82, 134, 184), (102, 158, 210), (168, 216, 252), (52, 88, 128), metal=0.80, rug0=0.34, rug1=0.42)
    f.mat_metal_brosse("Dark", (74, 88, 108), (88, 104, 126), (132, 150, 174), (48, 58, 74), metal=0.68, rug0=0.44, rug1=0.52)
    f.mat_grip_motif("Grip", (64, 86, 114), (108, 138, 172), (40, 56, 78), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((72, 226, 255))

    profil = [(-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0250, 0.0760), (0.0440, 0.0620),
              (0.0515, 0.0510), (0.0515, 0.0390), (0.0470, 0.0260), (0.0380, 0.0160), (0.0205, 0.0060),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400)]
    # Pontet pic de glace pointu vers l'avant
    p_ext = [(-0.0470, 0.0120), (-0.0555, -0.0090), (-0.0465, -0.0265), (-0.0320, -0.0290),
             (-0.0040, -0.0275), (0.0110, -0.0210), (0.0190, -0.0060), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0465, -0.0080), (-0.0395, -0.0205), (-0.0300, -0.0228),
             (-0.0055, -0.0220), (0.0075, -0.0165), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_base(f, profil, pontet_ext=p_ext, pontet_int=p_int, style_hausse="pointu")

    # Collier bleu glacier en pointe
    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0004, ZM_BAS - 0.0005, TOP - 0.0004, 0.0038, CHANF),
        sec8(-0.0665, DEMI_M + 0.0012, ZM_BAS, ZM_HAUT + 0.0012, 0.0032, CT_M + 0.0005),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.0004, segs=1, angle=32)

    # Canon diamant facetté + proue cristalline plongeante + ailerons latéraux de givre
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0650, DEMI_M, ZM_BAS, ZM_HAUT, 0.0035, 0.0042),
        sec8(-0.0980, DEMI_M + 0.0006, ZM_BAS, ZM_HAUT - 0.0006, 0.0035, 0.0042),
        sec8(-0.1250, DEMI_M + 0.0010, 0.0415, ZM_HAUT - 0.0012, 0.0042, 0.0044),
        sec8(-0.2050, DEMI_M + 0.0008, 0.0445, ZM_HAUT - 0.0024, 0.0042, 0.0042),
        sec8(Y_BOUCHE, 0.0072, 0.0520, 0.0725, 0.0034, 0.0042),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00045, segs=1, angle=30)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.042, (0.0, ZB), seg=14, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0020, (0.0, ZB), seg=14, axe="Y", r2=0.0045),
        # 2 dégagements latéraux en losange allongé
        [bm_prisme(bm, [(-0.0800, 0.0620), (-0.1050, 0.0560), (-0.1850, 0.0560), (-0.2050, 0.0620),
                        (-0.1850, 0.0680), (-0.1050, 0.0680)],
                   *sorted((sx * (DEMI_M - 0.0014), sx * 0.025))) for sx in (1, -1)],
    ), idx=1)

    # Ailerons cristallins bleu glacier ancrés dans les flancs et le dessus
    for sx in (1, -1):
        a, b = sorted((sx * 0.0052, sx * (DEMI_M + 0.0020)))
        f.piece("Aileron_Glace", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.0740, 0.0690), (-0.1650, 0.0695), (-0.1850, 0.0735), (-0.0880, 0.0755)], a, b),
                "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
        al, bl = sorted((sx * (DEMI_M - 0.0014), sx * (DEMI_M - 0.0002)))
        f.piece("Canon_Lueur", lambda bm, a=al, b=bl: bm_prisme(
            bm, [(-0.0920, 0.0620), (-0.1100, 0.0592), (-0.1800, 0.0592), (-0.1940, 0.0620),
                 (-0.1800, 0.0648), (-0.1100, 0.0648)], a, b),
                "Corps_Lueur", ["Lueur"], lisse=False)

    # Crête supérieure cristalline découpée en 3 éclats
    for y0 in (-0.082, -0.125, -0.168):
        f.piece("Eclat_Haut", lambda bm, y0=y0: bm_prisme(
            bm, [(y0, ZM_HAUT - 0.0015), (y0 - 0.032, ZM_HAUT - 0.0022),
                 (y0 - 0.026, ZM_HAUT + 0.0028), (y0 - 0.004, ZM_HAUT + 0.0018)], -0.0038, 0.0038),
                "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)

    f.ajouter_mire_ads(mat_hausse="Trim", mat_guidon_base="Trim", mat_guidon="Primary", style_hausse="pointu", z_top_av=0.0725)
    f.construire_barillet(style="hex", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark", lueur_style="diamant")
    f.ajouter_grue_et_cartouches(mat_grue="Primary", mat_axe="Trim", mat_tige="Trim")
    _chien_et_detente(f, style="droit", mat_chien="Trim", mat_det="Trim")
    _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Primary", style_ecusson="chevron", style_pommeau="biseau")
    objs = f.figer_et_marquer()
    return f.livrer(objs, {"corps": (184, 206, 226), "crosse": (64, 86, 114), "detail": (82, 134, 184), "lueur": (72, 226, 255)})


# =================================================================== 2) VENOM (Bio-tactique / Acide)
def build_venom():
    f = Forge("Venom", "Venom")
    f.mat_metal_brosse("Primary", (76, 92, 80), (92, 110, 96), (138, 162, 144), (50, 62, 54), metal=0.72, rug0=0.38, rug1=0.48)
    f.mat_metal_brosse("Trim", (102, 108, 104), (124, 130, 126), (168, 178, 170), (66, 72, 68), metal=0.84, rug0=0.34, rug1=0.42)
    f.mat_metal_brosse("Dark", (62, 68, 64), (76, 82, 78), (110, 118, 112), (42, 46, 44), metal=0.60, rug0=0.48, rug1=0.58)
    f.mat_grip_motif("Grip", (58, 66, 60), (96, 112, 98), (38, 44, 40), motif="hexa")
    f.mats_cartouches()
    f.mat_lueur((96, 255, 64))

    profil = [(-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0220, 0.0790), (0.0340, 0.0680),
              (0.0460, 0.0580), (0.0515, 0.0480), (0.0515, 0.0360), (0.0460, 0.0240), (0.0370, 0.0160),
              (0.0205, 0.0060), (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400)]
    p_ext = [(-0.0480, 0.0120), (-0.0520, -0.0120), (-0.0445, -0.0280), (-0.0080, -0.0290),
             (0.0095, -0.0240), (0.0185, -0.0110), (0.0195, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0445, -0.0105), (-0.0385, -0.0225), (-0.0085, -0.0230),
             (0.0060, -0.0190), (0.0125, -0.0090), (0.0130, 0.0140)]
    _carcasse_base(f, profil, pontet_ext=p_ext, pontet_int=p_int, style_hausse="carre")

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0005, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0660, DEMI_M + 0.0014, ZM_BAS, ZM_HAUT + 0.0010, 0.0030, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon massif à branchies de requin (4 fentes inclinées laissant voir un cœur lumineux vert acide!) + crocs inférieurs
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0650, DEMI_M + 0.0005, ZM_BAS, ZM_HAUT, 0.0028, CT_M),
        sec8(-0.0980, DEMI_M + 0.0008, ZM_BAS, ZM_HAUT - 0.0005, 0.0028, CT_M),
        sec8(-0.1120, DEMI_M + 0.0010, 0.0420, ZM_HAUT - 0.0010, 0.0032, CT_M),
        sec8(-0.2050, DEMI_M + 0.0010, 0.0420, ZM_HAUT - 0.0024, 0.0032, CT_M),
        sec8(-0.2140, DEMI_M + 0.0016, 0.0460, ZM_HAUT - 0.0016, 0.0030, CT_M),
        sec8(Y_BOUCHE, 0.0080, 0.0495, 0.0725, 0.0030, 0.0035),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00045, segs=1, angle=30)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0046, Y_BOUCHE - 0.004, Y_BOUCHE + 0.044, (0.0, ZB), seg=14, axe="Y"),
        bm_cyl(bm, 0.0064, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=14, axe="Y", r2=0.0046),
        # 4 ouïes branchiales inclinées de chaque côté
        [bm_prisme(bm, [(y0, 0.0535), (y0 - 0.0110, 0.0535), (y0 - 0.0175, 0.0695), (y0 - 0.0065, 0.0695)],
                   -0.020, 0.020) for y0 in (-0.094, -0.120, -0.146, -0.172)],
        # 2 dents agressives sous la quille
        bm_prisme(bm, [(-0.135, 0.036), (-0.148, 0.036), (-0.144, 0.0465), (-0.138, 0.0465)], -0.02, 0.02),
        bm_prisme(bm, [(-0.172, 0.036), (-0.185, 0.036), (-0.181, 0.0465), (-0.175, 0.0465)], -0.02, 0.02),
    ), idx=1)

    # Plaques acide lumineuses latérales visibles à travers les 4 ouïes branchiales (sans obstruer l'âme)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0054, sx * (DEMI_M - 0.0010)))
        f.piece("Canon_Lueur", lambda bm, a=a, b=b: bm_boite(
            bm, (a, -0.1905, 0.0555), (b, -0.095, 0.0675)),
                "Corps_Lueur", ["Lueur"], lisse=False)

    # Crête dorsale crantée en titane sombre
    for i in range(5):
        y0 = -0.078 - i * 0.023
        f.piece("Dent_Dos", lambda bm, y0=y0: bm_prisme(
            bm, [(y0, ZM_HAUT - 0.0015), (y0 - 0.014, ZM_HAUT - 0.0020),
                 (y0 - 0.018, ZM_HAUT + 0.0025), (y0 - 0.005, ZM_HAUT + 0.0022)], -0.0046, 0.0046),
                "Corps_Canon", ["Trim"], biseau=0.0002, segs=1, angle=35)

    f.ajouter_mire_ads(mat_hausse="Primary", mat_guidon_base="Trim", mat_guidon="Primary", style_hausse="carre", z_top_av=0.0735)
    f.construire_barillet(style="ouvert", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark", lueur_style="double")
    f.ajouter_grue_et_cartouches(mat_grue="Primary", mat_axe="Trim", mat_tige="Trim")
    _chien_et_detente(f, style="crochet", mat_chien="Trim", mat_det="Trim")
    _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="bande", style_pommeau="biseau")
    objs = f.figer_et_marquer()
    return f.livrer(objs, {"corps": (76, 92, 80), "crosse": (58, 66, 60), "detail": (102, 108, 104), "lueur": (96, 255, 64)})


# =================================================================== 3) SOLARIS (Pont ventilé solaire / Bronze & Or)
def build_solaris():
    f = Forge("Solaris", "Solaris")
    f.mat_metal_brosse("Primary", (174, 106, 68), (196, 126, 84), (236, 174, 124), (110, 64, 40), metal=0.86, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Trim", (234, 188, 76), (248, 210, 106), (255, 236, 166), (146, 108, 40), metal=0.94, rug0=0.31, rug1=0.38)
    f.mat_metal_brosse("Dark", (88, 66, 56), (104, 78, 66), (146, 118, 102), (56, 42, 36), metal=0.70, rug0=0.44, rug1=0.52)
    f.mat_grip_motif("Grip", (214, 198, 172), (242, 230, 208), (154, 136, 112), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((255, 178, 42))

    profil = [(-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0210, 0.0785), (0.0320, 0.0680),
              (0.0445, 0.0600), (0.0505, 0.0510), (0.0515, 0.0400), (0.0485, 0.0290), (0.0390, 0.0165),
              (0.0210, 0.0060), (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400)]
    p_ext = [(-0.0460, 0.0120), (-0.0475, -0.0080), (-0.0405, -0.0235), (-0.0250, -0.0285),
             (-0.0040, -0.0275), (0.0100, -0.0210), (0.0175, -0.0090), (0.0190, 0.0120)]
    p_int = [(-0.0400, 0.0140), (-0.0410, -0.0070), (-0.0355, -0.0185), (-0.0240, -0.0228),
             (-0.0055, -0.0220), (0.0065, -0.0165), (0.0120, -0.0070), (0.0125, 0.0140)]
    _carcasse_base(f, profil, pontet_ext=p_ext, pontet_int=p_int, style_hausse="aile")

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0004, ZM_BAS - 0.0005, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0650, 0.0094, ZM_BAS, 0.0725, 0.0030, 0.0030),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.0004, segs=1, angle=32)

    # Canon octogonal fin en bronze + PONT VENTILÉ HAUT SURÉLEVÉ en Or Solaire (5 baies ouvertes!) + compensateur percé
    tube = f.piece("Tube_Canon", lambda bm: bm_loft(bm, [
        octogone(0.0088, -0.0640, ZB),
        octogone(0.0086, -0.2120, ZB),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00035, segs=1, angle=40)
    f.couper(tube, lambda bm: bm_cyl(bm, 0.0045, -0.2150, -0.1880, (0.0, ZB), seg=14, axe="Y"), idx=1)

    # Pont ventilé supérieur surélevé en Or Solaire (barre supérieure + 6 piliers -> 5 arches ouvertes!)
    f.piece("Pont_Ventile_Haut", lambda bm: bm_prisme(
        bm, [(-0.0620, 0.0762), (-0.2180, 0.0752), (-0.2240, 0.0792), (-0.0620, 0.0808)], -0.0052, 0.0052),
            "Corps_Canon", ["Trim"], biseau=0.0003, segs=1, angle=32)
    for y_pil in (-0.074, -0.101, -0.128, -0.155, -0.182, -0.209):
        f.piece("Pilier_Pont", lambda bm, yp=y_pil: bm_boite(
            bm, (-0.0042, yp - 0.0042, 0.0672), (0.0042, yp + 0.0042, 0.0768)),
                "Corps_Canon", ["Trim"], biseau=0.0002, segs=1, angle=35)

    # Couronne compensatrice dorée percée au bout + aileron inférieur solaire
    comp = f.piece("Comp_Or", lambda bm: bm_loft(bm, [
        octogone(0.0100, -0.2100, ZB),
        octogone(0.0102, -0.2280, ZB),
        octogone(0.0090, Y_BOUCHE, ZB),
    ]), "Corps_Canon", ["Trim", "Dark"], biseau=0.00035, segs=1, angle=40)
    f.couper(comp, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, -0.2060, (0.0, ZB), seg=14, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=14, axe="Y", r2=0.0045),
    ), idx=1)
    f.piece("Quille_Or", lambda bm: bm_prisme(
        bm, [(-0.1050, 0.0525), (-0.1180, 0.0445), (-0.1980, 0.0455), (-0.2120, 0.0525)], -0.0048, 0.0048),
            "Corps_Canon", ["Trim"], biseau=0.0003, segs=1, angle=35)

    # Lueur solaire ambre glissée sous le pont ventilé (brille à travers les 5 arches!) + flancs du canon
    f.piece("Pont_Lueur", lambda bm: bm_boite(bm, (-0.0022, -0.204, 0.0695), (0.0022, -0.078, 0.0734)),
            "Corps_Lueur", ["Lueur"], lisse=False)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0072, sx * 0.0095))
        f.piece("Flanc_Lueur", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.082, 0.0585), (-0.196, 0.0585), (-0.192, 0.0615), (-0.086, 0.0615)], a, b),
                "Corps_Lueur", ["Lueur"], lisse=False)

    f.ajouter_mire_ads(mat_hausse="Primary", mat_guidon_base="Trim", mat_guidon="Primary", style_hausse="aile", z_top_av=0.0760)
    f.construire_barillet(style="standard", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark", lueur_style="barre")
    f.ajouter_grue_et_cartouches(mat_grue="Primary", mat_axe="Trim", mat_tige="Trim")
    _chien_et_detente(f, style="losange", mat_chien="Trim", mat_det="Trim")
    _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="losange", style_pommeau="octo")
    objs = f.figer_et_marquer()
    return f.livrer(objs, {"corps": (174, 106, 68), "crosse": (214, 198, 172), "detail": (234, 188, 76), "lueur": (255, 178, 42)})


# =================================================================== 4) CRIMSONITE (Cyber-duelliste Carbone & Cramoisi)
def build_crimsonite():
    f = Forge("Crimsonite", "Crimsonite")
    f.mat_metal_brosse("Primary", (84, 82, 92), (102, 100, 112), (148, 146, 160), (54, 52, 62), metal=0.78, rug0=0.36, rug1=0.45)
    f.mat_metal_brosse("Trim", (174, 46, 60), (202, 58, 74), (242, 118, 132), (106, 26, 36), metal=0.82, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Dark", (64, 62, 70), (78, 76, 86), (112, 110, 124), (42, 40, 46), metal=0.66, rug0=0.46, rug1=0.54)
    f.mat_grip_motif("Grip", (58, 56, 66), (98, 96, 110), (38, 36, 44), motif="carbone")
    f.mats_cartouches()
    f.mat_lueur((255, 48, 76))

    profil = [(-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0230, 0.0780), (0.0360, 0.0660),
              (0.0470, 0.0580), (0.0515, 0.0460), (0.0515, 0.0340), (0.0430, 0.0200), (0.0210, 0.0060),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400)]
    p_ext = [(-0.0490, 0.0120), (-0.0490, -0.0210), (-0.0430, -0.0285), (-0.0050, -0.0285),
             (0.0090, -0.0230), (0.0195, -0.0080), (0.0195, 0.0120)]
    p_int = [(-0.0420, 0.0140), (-0.0420, -0.0175), (-0.0375, -0.0225), (-0.0065, -0.0225),
             (0.0060, -0.0180), (0.0130, -0.0060), (0.0130, 0.0140)]
    _carcasse_base(f, profil, pontet_ext=p_ext, pontet_int=p_int, style_hausse="carre")

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0005, TOP - 0.0004, 0.0034, CHANF),
        sec8(-0.0660, DEMI_M + 0.0012, ZM_BAS, ZM_HAUT + 0.0012, 0.0028, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon blindé lourd + double ailerons stabilisateurs supérieurs cramoisis + lame inférieure biseautée
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0650, DEMI_M + 0.0004, ZM_BAS, ZM_HAUT, 0.0024, 0.0026),
        sec8(-0.0960, DEMI_M + 0.0006, ZM_BAS, ZM_HAUT - 0.0004, 0.0024, 0.0026),
        sec8(-0.1060, DEMI_M + 0.0006, 0.0405, ZM_HAUT - 0.0006, 0.0038, 0.0026),
        sec8(-0.2220, DEMI_M + 0.0006, 0.0435, ZM_HAUT - 0.0022, 0.0038, 0.0026),
        sec8(Y_BOUCHE, 0.0078, 0.0500, 0.0728, 0.0032, 0.0034),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00045, segs=1, angle=30)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0046, Y_BOUCHE - 0.004, Y_BOUCHE + 0.044, (0.0, ZB), seg=14, axe="Y"),
        bm_cyl(bm, 0.0064, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0020, (0.0, ZB), seg=14, axe="Y", r2=0.0046),
        # Double rainure latérale très fine
        [bm_prisme(bm, [(-0.078, 0.0620), (-0.205, 0.0620), (-0.200, 0.0662), (-0.083, 0.0662)],
                   *sorted((sx * (DEMI_M - 0.0014), sx * 0.025))) for sx in (1, -1)],
        [bm_prisme(bm, [(-0.114, 0.0495), (-0.205, 0.0505), (-0.200, 0.0545), (-0.118, 0.0535)],
                   *sorted((sx * (DEMI_M - 0.0014), sx * 0.025))) for sx in (1, -1)],
    ), idx=1)

    # Double ailerons supérieurs cramoisis + lame inférieure rouge
    for sx in (1, -1):
        a, b = sorted((sx * 0.0052, sx * 0.0086))
        f.piece("Aileron_Haut", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.068, ZM_HAUT - 0.0008), (-0.068, ZM_HAUT + 0.0038),
                 (-0.194, ZM_HAUT + 0.0018), (-0.202, ZM_HAUT - 0.0024)], a, b),
                "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
        al, bl = sorted((sx * (DEMI_M - 0.0012), sx * (DEMI_M - 0.0001)))
        f.piece("Lueur_Haut", lambda bm, a=al, b=bl: bm_prisme(
            bm, [(-0.086, 0.0628), (-0.196, 0.0628), (-0.193, 0.0652), (-0.089, 0.0652)], a, b),
                "Corps_Lueur", ["Lueur"], lisse=False)
        f.piece("Lueur_Bas", lambda bm, a=al, b=bl: bm_prisme(
            bm, [(-0.122, 0.0505), (-0.196, 0.0513), (-0.193, 0.0535), (-0.125, 0.0527)], a, b),
                "Corps_Lueur", ["Lueur"], lisse=False)

    f.piece("Lame_Bas", lambda bm: bm_prisme(
        bm, [(-0.108, 0.0412), (-0.114, 0.0372), (-0.214, 0.0398), (-0.224, 0.0445)], -0.0044, 0.0044),
            "Corps_Canon", ["Trim"], biseau=0.0003, segs=1, angle=35)

    f.ajouter_mire_ads(mat_hausse="Primary", mat_guidon_base="Trim", mat_guidon="Primary", style_hausse="carre", z_top_av=0.0735)
    f.construire_barillet(style="ouvert", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark", lueur_style="barre")
    f.ajouter_grue_et_cartouches(mat_grue="Primary", mat_axe="Trim", mat_tige="Trim")
    _chien_et_detente(f, style="droit", mat_chien="Trim", mat_det="Trim")
    _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="chevron", style_pommeau="biseau")
    objs = f.figer_et_marquer()
    return f.livrer(objs, {"corps": (84, 82, 92), "crosse": (58, 56, 66), "detail": (174, 46, 60), "lueur": (255, 48, 76)})


# =================================================================== 5) SAKURA (Katana / Céramique rose & Or rose)
def build_sakura():
    f = Forge("Sakura", "Sakura")
    f.mat_ceramique("Primary", (226, 194, 208), (248, 232, 240), (176, 138, 156), rug0=0.38, rug1=0.46, motif="veine")
    f.mat_metal_brosse("Trim", (218, 154, 148), (238, 178, 172), (252, 214, 208), (144, 90, 86), metal=0.90, rug0=0.32, rug1=0.39)
    f.mat_metal_brosse("Dark", (92, 62, 78), (112, 76, 94), (156, 118, 136), (56, 36, 48), metal=0.65, rug0=0.44, rug1=0.52)
    f.mat_grip_motif("Grip", (76, 44, 62), (118, 76, 100), (48, 26, 40), motif="bois")
    f.mats_cartouches()
    f.mat_lueur((255, 112, 196))

    profil = [(-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0210, 0.0790), (0.0320, 0.0685),
              (0.0440, 0.0610), (0.0505, 0.0525), (0.0515, 0.0410), (0.0490, 0.0300), (0.0390, 0.0165),
              (0.0210, 0.0060), (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400)]
    # Pontet courbe élégant feuille de saule
    p_ext = [(-0.0455, 0.0120), (-0.0465, -0.0080), (-0.0385, -0.0230), (-0.0220, -0.0280),
             (-0.0020, -0.0265), (0.0110, -0.0195), (0.0180, -0.0070), (0.0190, 0.0120)]
    p_int = [(-0.0395, 0.0140), (-0.0405, -0.0070), (-0.0335, -0.0185), (-0.0215, -0.0225),
             (-0.0035, -0.0215), (0.0070, -0.0155), (0.0125, -0.0055), (0.0125, 0.0140)]
    _carcasse_base(f, profil, pontet_ext=p_ext, pontet_int=p_int, style_hausse="aile")

    # Garde « Tsuba » évasée en or rose à la jonction carcasse/canon (ZM_BAS garanti libre pour la tige!)
    f.piece("Tsuba_OrRose", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0008, ZM_BAS, TOP - 0.0002, 0.0036, CHANF),
        sec8(-0.0585, DEMI + 0.0026, ZM_BAS, TOP + 0.0022, 0.0040, 0.0044),
        sec8(-0.0645, 0.0102, ZM_BAS, 0.0755, 0.0032, 0.0036),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.0004, segs=1, angle=32)

    # Canon octogonal effilé façon katana + bague de bouche fleur évasée percée en or rose
    canon = f.piece("Canon_Octo", lambda bm: bm_loft(bm, [
        octogone(0.0088, -0.0635, ZB),
        octogone(0.0086, -0.2140, ZB),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00035, segs=1, angle=40)
    f.couper(canon, lambda bm: bm_cyl(bm, 0.0045, -0.2170, -0.1880, (0.0, ZB), seg=14, axe="Y"), idx=1)

    # Couronne de bouche or rose percée + crête dos katana fine + rails latéraux encadrant un ruban rose lumineux
    bouche = f.piece("Bouche_OrRose", lambda bm: bm_loft(bm, [
        octogone(0.0102, -0.2120, ZB),
        octogone(0.0110, -0.2260, ZB),
        octogone(0.0096, Y_BOUCHE, ZB),
    ]), "Corps_Canon", ["Trim", "Dark"], biseau=0.00035, segs=1, angle=40)
    f.couper(bouche, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, -0.2080, (0.0, ZB), seg=14, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=14, axe="Y", r2=0.0045),
    ), idx=1)
    f.piece("Crete_Katana", lambda bm: bm_prisme(
        bm, [(-0.064, 0.0680), (-0.064, 0.0755), (-0.212, 0.0740), (-0.212, 0.0675)], -0.0028, 0.0028),
            "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0072, sx * 0.0098))
        f.piece("Ruban_Haut", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.072, 0.0626), (-0.206, 0.0624), (-0.208, 0.0646), (-0.070, 0.0650)], a, b),
                "Corps_Canon", ["Trim"], biseau=0.0002, segs=1, angle=35)
        f.piece("Ruban_Bas", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.072, 0.0550), (-0.206, 0.0554), (-0.208, 0.0574), (-0.070, 0.0572)], a, b),
                "Corps_Canon", ["Trim"], biseau=0.0002, segs=1, angle=35)
        al, bl = sorted((sx * 0.0074, sx * 0.0095))
        f.piece("Canon_Lueur", lambda bm, a=al, b=bl: bm_prisme(
            bm, [(-0.078, 0.0582), (-0.200, 0.0584), (-0.197, 0.0616), (-0.081, 0.0616)], a, b),
                "Corps_Lueur", ["Lueur"], lisse=False)

    f.ajouter_mire_ads(mat_hausse="Primary", mat_guidon_base="Trim", mat_guidon="Primary", style_hausse="aile", z_top_av=0.0700)
    f.construire_barillet(style="standard", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark", lueur_style="diamant")
    f.ajouter_grue_et_cartouches(mat_grue="Primary", mat_axe="Trim", mat_tige="Trim")
    _chien_et_detente(f, style="crochet", mat_chien="Trim", mat_det="Trim")
    _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="losange", style_pommeau="octo")
    objs = f.figer_et_marquer()
    return f.livrer(objs, {"corps": (226, 194, 208), "crosse": (76, 44, 62), "detail": (218, 154, 148), "lueur": (255, 112, 196)})


# =================================================================== 6) COBALT (Railgun bi-poutre bleu électrique)
def build_cobalt():
    f = Forge("Cobalt", "Cobalt")
    f.mat_metal_brosse("Primary", (74, 114, 192), (94, 138, 222), (156, 194, 250), (46, 72, 130), metal=0.82, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Trim", (186, 196, 212), (208, 218, 232), (242, 248, 255), (124, 134, 150), metal=0.90, rug0=0.31, rug1=0.38)
    f.mat_metal_brosse("Dark", (62, 72, 96), (76, 88, 114), (114, 128, 158), (40, 48, 66), metal=0.68, rug0=0.45, rug1=0.53)
    f.mat_grip_motif("Grip", (54, 66, 94), (94, 112, 150), (36, 44, 66), motif="stries")
    f.mats_cartouches()
    f.mat_lueur((48, 178, 255))

    profil = [(-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0220, 0.0790), (0.0320, 0.0680),
              (0.0440, 0.0605), (0.0505, 0.0525), (0.0515, 0.0410), (0.0490, 0.0300), (0.0390, 0.0165),
              (0.0210, 0.0060), (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400)]
    p_ext = [(-0.0490, 0.0120), (-0.0490, -0.0240), (-0.0445, -0.0285), (-0.0040, -0.0285),
             (0.0105, -0.0225), (0.0195, -0.0080), (0.0195, 0.0120)]
    p_int = [(-0.0420, 0.0140), (-0.0420, -0.0200), (-0.0385, -0.0228), (-0.0060, -0.0228),
             (0.0070, -0.0175), (0.0130, -0.0060), (0.0130, 0.0140)]
    _carcasse_base(f, profil, pontet_ext=p_ext, pontet_int=p_int, style_hausse="carre")

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0005, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0680, DEMI_M + 0.0014, ZM_BAS, ZM_HAUT + 0.0012, 0.0028, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # CANON RAILGUN BI-POUTRE : rail supérieur chrome + rail inférieur cobalt séparés par un noyau lumineux bleu !
    rail_h = f.piece("Rail_Haut", lambda bm: bm_loft(bm, [
        sec8(-0.0660, 0.0084, 0.0648, ZM_HAUT + 0.0004, 0.0018, 0.0026),
        sec8(-0.2280, 0.0082, 0.0648, ZM_HAUT - 0.0014, 0.0018, 0.0026),
        sec8(Y_BOUCHE, 0.0068, 0.0652, 0.0745, 0.0016, 0.0024),
    ]), "Corps_Canon", ["Trim"], biseau=0.00035, segs=1, angle=32)
    rail_b = f.piece("Rail_Bas", lambda bm: bm_loft(bm, [
        sec8(-0.0660, 0.0082, ZM_BAS, 0.0566, 0.0018, 0.0016),
        sec8(-0.0980, 0.0082, ZM_BAS, 0.0566, 0.0018, 0.0016),
        sec8(-0.1120, 0.0088, 0.0445, 0.0566, 0.0028, 0.0016),
        sec8(-0.2260, 0.0086, 0.0460, 0.0566, 0.0028, 0.0016),
        sec8(Y_BOUCHE, 0.0070, 0.0500, 0.0564, 0.0022, 0.0014),
    ]), "Corps_Canon", ["Primary"], biseau=0.00035, segs=1, angle=32)

    # Tube central sombre percé + 3 étriers magnétiques chromés reliant les 2 poutres
    ame = f.piece("Ame_Rail", lambda bm: bm_cyl(bm, 0.0058, Y_BOUCHE, -0.0640, (0.0, ZB), seg=12, axe="Y"),
                  "Corps_Canon", ["Dark"], biseau=0.0, lisse=True)
    f.couper(ame, lambda bm: bm_cyl(bm, 0.0044, Y_BOUCHE - 0.004, Y_BOUCHE + 0.044, (0.0, ZB), seg=12, axe="Y"))
    for yc in (-0.105, -0.152, -0.199):
        et = f.piece("Etrier_Rail", lambda bm, yc=yc: bm_loft(bm, [
            sec8(yc + 0.0065, 0.0098, 0.0495, ZM_HAUT - 0.0004, 0.0026, 0.0028),
            sec8(yc - 0.0065, 0.0098, 0.0495, ZM_HAUT - 0.0004, 0.0026, 0.0028),
        ]), "Corps_Canon", ["Trim", "Dark"], biseau=0.0003, segs=1, angle=32)
        if yc < -0.180:
            f.couper(et, lambda bm, yc=yc: bm_cyl(bm, 0.0046, yc - 0.010, yc + 0.010, (0.0, ZB), seg=12, axe="Y"), idx=1)

    # Faisceau accélérateur bleu électrique entre les 2 poutres !
    for sx in (1, -1):
        a, b = sorted((sx * 0.0052, sx * 0.0076))
        f.piece("Canon_Lueur", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.072, 0.0574), (-0.228, 0.0574), (-0.228, 0.0640), (-0.072, 0.0640)], a, b),
                "Corps_Lueur", ["Lueur"], lisse=False)

    f.ajouter_mire_ads(mat_hausse="Primary", mat_guidon_base="Trim", mat_guidon="Primary", style_hausse="carre", z_top_av=0.0755)
    f.construire_barillet(style="ouvert", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark", lueur_style="double")
    f.ajouter_grue_et_cartouches(mat_grue="Primary", mat_axe="Trim", mat_tige="Trim")
    _chien_et_detente(f, style="droit", mat_chien="Trim", mat_det="Trim")
    _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="bande", style_pommeau="biseau")
    objs = f.figer_et_marquer()
    return f.livrer(objs, {"corps": (74, 114, 192), "crosse": (54, 66, 94), "detail": (186, 196, 212), "lueur": (48, 178, 255)})


# =================================================================== 7) VIPER (Furtif F-117 / Titane & Bronze champagne & Émeraude)
def build_viper():
    f = Forge("Viper", "Viper")
    f.mat_metal_brosse("Primary", (76, 80, 90), (92, 98, 110), (138, 146, 162), (50, 54, 62), metal=0.68, rug0=0.42, rug1=0.52)
    f.mat_metal_brosse("Trim", (188, 156, 98), (210, 178, 118), (242, 216, 158), (118, 94, 54), metal=0.88, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Dark", (60, 64, 70), (74, 78, 86), (108, 114, 124), (40, 42, 48), metal=0.60, rug0=0.48, rug1=0.58)
    f.mat_grip_motif("Grip", (58, 66, 62), (96, 108, 102), (38, 44, 40), motif="hexa")
    f.mats_cartouches()
    f.mat_lueur((36, 245, 182))

    profil = [(-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0260, 0.0755), (0.0460, 0.0600),
              (0.0515, 0.0480), (0.0515, 0.0360), (0.0420, 0.0200), (0.0210, 0.0060),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400)]
    p_ext = [(-0.0465, 0.0120), (-0.0565, -0.0160), (-0.0480, -0.0280), (-0.0060, -0.0280),
             (0.0100, -0.0215), (0.0195, -0.0060), (0.0195, 0.0120)]
    p_int = [(-0.0405, 0.0140), (-0.0475, -0.0145), (-0.0410, -0.0222), (-0.0075, -0.0222),
             (0.0065, -0.0170), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_base(f, profil, pontet_ext=p_ext, pontet_int=p_int, style_hausse="pointu")

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0004, ZM_BAS - 0.0005, TOP - 0.0004, 0.0038, CHANF),
        sec8(-0.0680, DEMI_M + 0.0018, ZM_BAS, ZM_HAUT + 0.0006, 0.0042, 0.0048),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.0003, segs=1, angle=35)

    # Canon prisme furtif F-117 : large arête centrale en diamant + bouche coupée en biais vers l'avant !
    def sec_furtif(y, w, zb, zt):
        zm = (zb + zt) * 0.50
        return [Vector(p) for p in (
            (w, y, zm), (w * 0.48, y, zt), (-w * 0.48, y, zt), (-w, y, zm),
            (-w * 0.56, y, zb), (w * 0.56, y, zb),
        )]

    canon = f.piece("Prisme_Furtif", lambda bm: bm_loft(bm, [
        sec_furtif(-0.0660, 0.0112, ZM_BAS, ZM_HAUT),
        sec_furtif(-0.1000, 0.0114, ZM_BAS, ZM_HAUT - 0.0008),
        sec_furtif(-0.1180, 0.0116, 0.0440, ZM_HAUT - 0.0014),
        sec_furtif(-0.2180, 0.0108, 0.0465, ZM_HAUT - 0.0030),
        sec_furtif(Y_BOUCHE, 0.0086, 0.0510, 0.0720),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00035, segs=1, angle=35)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.044, (0.0, ZB), seg=14, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0020, (0.0, ZB), seg=14, axe="Y", r2=0.0045),
        # 3 évents triangulaires sur le dos
        [bm_prisme(bm, [(y0, 0.0705), (y0 - 0.012, 0.0705), (y0 - 0.017, 0.084), (y0 - 0.005, 0.084)],
                   -0.0036, 0.0036) for y0 in (-0.108, -0.138, -0.168)],
    ), idx=1)

    # Plaques furtives bronze champagne encastrées + chevrons lumineux émeraude
    for sx in (1, -1):
        a, b = sorted((sx * 0.0068, sx * 0.0118))
        f.piece("Plaque_Furtive", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.076, 0.0615), (-0.114, 0.0580), (-0.198, 0.0585), (-0.208, 0.0615),
                 (-0.192, 0.0648), (-0.112, 0.0650)], a, b),
                "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
        al, bl = sorted((sx * 0.0096, sx * 0.0122))
        f.piece("Canon_Lueur", lambda bm, a=al, b=bl: bm_prisme(
            bm, [(-0.095, 0.0602), (-0.195, 0.0602), (-0.190, 0.0628), (-0.100, 0.0628)], a, b),
                "Corps_Lueur", ["Lueur"], lisse=False)

    f.ajouter_mire_ads(mat_hausse="Primary", mat_guidon_base="Trim", mat_guidon="Primary", style_hausse="pointu", z_top_av=0.0725)
    f.construire_barillet(style="hex", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark", lueur_style="diamant")
    f.ajouter_grue_et_cartouches(mat_grue="Primary", mat_axe="Trim", mat_tige="Trim")
    _chien_et_detente(f, style="crochet", mat_chien="Trim", mat_det="Trim")
    _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="bande", style_pommeau="biseau")
    objs = f.figer_et_marquer()
    return f.livrer(objs, {"corps": (76, 80, 90), "crosse": (58, 66, 62), "detail": (188, 156, 98), "lueur": (36, 245, 182)})


# =================================================================== 8) NEBULA (Canon astro à 3 anneaux orbitaux)
def build_nebula():
    f = Forge("Nebula", "Nebula")
    f.mat_metal_brosse("Primary", (98, 76, 152), (120, 94, 184), (176, 152, 232), (62, 46, 102), metal=0.80, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Trim", (184, 178, 214), (206, 200, 236), (242, 238, 255), (120, 114, 148), metal=0.88, rug0=0.31, rug1=0.39)
    f.mat_metal_brosse("Dark", (62, 56, 90), (76, 68, 110), (114, 106, 154), (40, 36, 60), metal=0.68, rug0=0.44, rug1=0.52)
    f.mat_grip_motif("Grip", (54, 48, 92), (94, 86, 144), (36, 32, 64), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((226, 78, 255))

    profil = [(-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0215, 0.0790), (0.0320, 0.0680),
              (0.0440, 0.0605), (0.0505, 0.0525), (0.0515, 0.0410), (0.0490, 0.0300), (0.0390, 0.0165),
              (0.0210, 0.0060), (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400)]
    p_ext = [(-0.0465, 0.0120), (-0.0485, -0.0100), (-0.0410, -0.0255), (-0.0220, -0.0285),
             (-0.0030, -0.0270), (0.0110, -0.0205), (0.0185, -0.0075), (0.0195, 0.0120)]
    p_int = [(-0.0405, 0.0140), (-0.0415, -0.0090), (-0.0355, -0.0200), (-0.0210, -0.0228),
             (-0.0045, -0.0218), (0.0070, -0.0160), (0.0125, -0.0060), (0.0130, 0.0140)]
    _carcasse_base(f, profil, pontet_ext=p_ext, pontet_int=p_int, style_hausse="pointu")

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0004, ZM_BAS - 0.0005, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0650, 0.0096, ZM_BAS, 0.0725, 0.0032, 0.0034),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon cosmique effilé cerclé de 3 ANNEAUX ORBITAUX en argent-lavande + colliers lumineux magenta !
    tube = f.piece("Canon_Astro", lambda bm: bm_loft(bm, [
        octogone(0.0088, -0.0640, ZB),
        octogone(0.0086, -0.2160, ZB),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00035, segs=1, angle=40)
    f.couper(tube, lambda bm: bm_cyl(bm, 0.0045, -0.2190, -0.1880, (0.0, ZB), seg=14, axe="Y"), idx=1)

    # 3 grands anneaux orbitaux octogonaux (hors zone tige d'éjection!) + 2 anneaux lumineux magenta + crête supérieure
    for yr in (-0.104, -0.146, -0.188):
        f.piece("Anneau_Orbital", lambda bm, yr=yr: bm_loft(bm, [
            octogone(0.0106, yr + 0.0065, ZB),
            octogone(0.0120, yr + 0.0025, ZB),
            octogone(0.0120, yr - 0.0025, ZB),
            octogone(0.0106, yr - 0.0065, ZB),
        ]), "Corps_Canon", ["Trim"], biseau=0.0003, segs=1, angle=40)

    for yl in (-0.125, -0.167):
        f.piece("Anneau_Lueur", lambda bm, yl=yl: bm_loft(bm, [
            octogone(0.0098, yl + 0.0042, ZB),
            octogone(0.0098, yl - 0.0042, ZB),
        ]), "Corps_Lueur", ["Lueur"], lisse=False)

    # Crête astro supérieure + tuyère de bouche percée
    f.piece("Crete_Astro", lambda bm: bm_prisme(
        bm, [(-0.064, 0.0680), (-0.064, 0.0768), (-0.214, 0.0752), (-0.214, 0.0680)], -0.0034, 0.0034),
            "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
    tuyere = f.piece("Tuyere_Or", lambda bm: bm_loft(bm, [
        octogone(0.0106, -0.2140, ZB),
        octogone(0.0112, -0.2270, ZB),
        octogone(0.0094, Y_BOUCHE, ZB),
    ]), "Corps_Canon", ["Trim", "Dark"], biseau=0.0003, segs=1, angle=40)
    f.couper(tuyere, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, -0.2100, (0.0, ZB), seg=14, axe="Y"),
        bm_cyl(bm, 0.0066, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0024, (0.0, ZB), seg=14, axe="Y", r2=0.0045),
    ), idx=1)

    f.ajouter_mire_ads(mat_hausse="Primary", mat_guidon_base="Trim", mat_guidon="Primary", style_hausse="pointu", z_top_av=0.0710)
    f.construire_barillet(style="standard", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark", lueur_style="barre")
    f.ajouter_grue_et_cartouches(mat_grue="Primary", mat_axe="Trim", mat_tige="Trim")
    _chien_et_detente(f, style="losange", mat_chien="Trim", mat_det="Trim")
    _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="losange", style_pommeau="octo")
    objs = f.figer_et_marquer()
    return f.livrer(objs, {"corps": (98, 76, 152), "crosse": (54, 48, 92), "detail": (184, 178, 214), "lueur": (226, 78, 255)})


# =================================================================== 9) AEGIS (Paladin Platine, Or antique & Émeraude)
def build_aegis():
    f = Forge("Aegis", "Aegis")
    f.mat_metal_brosse("Primary", (176, 184, 198), (198, 206, 220), (238, 244, 252), (118, 126, 140), metal=0.86, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Trim", (220, 176, 84), (238, 198, 108), (252, 228, 156), (138, 104, 46), metal=0.94, rug0=0.31, rug1=0.39)
    f.mat_metal_brosse("Dark", (72, 80, 92), (86, 96, 110), (126, 138, 154), (48, 54, 64), metal=0.70, rug0=0.44, rug1=0.52)
    f.mat_grip_motif("Grip", (46, 92, 86), (82, 138, 130), (28, 58, 54), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((64, 248, 212))

    profil = [(-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0220, 0.0795), (0.0330, 0.0685),
              (0.0450, 0.0605), (0.0510, 0.0520), (0.0515, 0.0405), (0.0485, 0.0290), (0.0390, 0.0165),
              (0.0210, 0.0060), (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400)]
    # Large pontet forteresse chanfreiné
    p_ext = [(-0.0495, 0.0120), (-0.0505, -0.0200), (-0.0420, -0.0290), (-0.0050, -0.0290),
             (0.0110, -0.0230), (0.0195, -0.0080), (0.0195, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0420, -0.0170), (-0.0360, -0.0225), (-0.0065, -0.0225),
             (0.0070, -0.0175), (0.0130, -0.0060), (0.0130, 0.0140)]
    _carcasse_base(f, profil, pontet_ext=p_ext, pontet_int=p_int, style_hausse="aile")

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0006, ZM_BAS - 0.0005, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0670, DEMI_M + 0.0018, ZM_BAS, ZM_HAUT + 0.0014, 0.0032, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.0004, segs=1, angle=32)

    # Manchon armure de paladin massif à créneaux dorés + quille-bouclier lourde + bouche crénelée !
    canon = f.piece("Manchon_Armure", lambda bm: bm_loft(bm, [
        sec8(-0.0660, DEMI_M + 0.0006, ZM_BAS, ZM_HAUT, 0.0030, CT_M),
        sec8(-0.0970, DEMI_M + 0.0008, ZM_BAS, ZM_HAUT - 0.0004, 0.0030, CT_M),
        sec8(-0.1080, DEMI_M + 0.0012, 0.0405, ZM_HAUT - 0.0008, 0.0034, CT_M),
        sec8(-0.2050, DEMI_M + 0.0012, 0.0415, ZM_HAUT - 0.0020, 0.0034, CT_M),
        sec8(-0.2120, DEMI_M + 0.0004, 0.0465, ZM_HAUT - 0.0024, 0.0030, CT_M),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00045, segs=1, angle=30)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, -0.2150, -0.1880, (0.0, ZB), seg=14, axe="Y"),
        [bm_prisme(bm, [(-0.080, 0.0565), (-0.194, 0.0565), (-0.188, 0.0675), (-0.086, 0.0675)],
                   *sorted((sx * (DEMI_M - 0.0010), sx * 0.025))) for sx in (1, -1)],
    ), idx=1)

    # Couronne de bouche forteresse dorée + 4 créneaux d'armure sur le dessus
    cour = f.piece("Couronne_Aegis", lambda bm: bm_loft(bm, [
        sec8(-0.2090, DEMI_M + 0.0016, 0.0450, ZM_HAUT - 0.0016, 0.0034, CT_M),
        sec8(-0.2285, DEMI_M + 0.0016, 0.0470, ZM_HAUT - 0.0022, 0.0034, CT_M),
        sec8(Y_BOUCHE, 0.0076, 0.0510, 0.0725, 0.0032, 0.0038),
    ]), "Corps_Canon", ["Trim", "Dark"], biseau=0.0004, segs=1, angle=32)
    f.couper(cour, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, -0.2060, (0.0, ZB), seg=14, axe="Y"),
        bm_cyl(bm, 0.0064, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=14, axe="Y", r2=0.0045),
        bm_prisme(bm, [(-0.214, 0.0565), (-0.225, 0.0565), (-0.225, 0.0645), (-0.214, 0.0645)], -0.025, 0.025),
    ), idx=1)

    for i in range(4):
        y0 = -0.082 - i * 0.030
        f.piece("Creneau_Or", lambda bm, y0=y0: bm_boite(
            bm, (-0.0056, y0 - 0.017, ZM_HAUT - 0.0022), (0.0056, y0, ZM_HAUT + 0.0024)),
                "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)

    # Bandes dorées verticales d'armure + rune lumineuse turquoise sur les flancs
    for sx in (1, -1):
        al, bl = sorted((sx * (DEMI_M - 0.0012), sx * (DEMI_M + 0.0002)))
        f.piece("Canon_Lueur", lambda bm, a=al, b=bl: bm_prisme(
            bm, [(-0.088, 0.0598), (-0.186, 0.0598), (-0.182, 0.0642), (-0.092, 0.0642)], a, b),
                "Corps_Lueur", ["Lueur"], lisse=False)
        ao, bo = sorted((sx * (DEMI_M + 0.0006), sx * (DEMI_M + 0.0018)))
        for yb in (-0.118, -0.156):
            f.piece("Bande_Armure", lambda bm, a=ao, b=bo, yb=yb: bm_boite(
                bm, (a, yb - 0.0055, 0.0440), (b, yb + 0.0055, 0.0715)),
                    "Corps_Canon", ["Trim"], biseau=0.0002, segs=1, angle=35)

    f.ajouter_mire_ads(mat_hausse="Primary", mat_guidon_base="Trim", mat_guidon="Primary", style_hausse="aile", z_top_av=0.0735)
    f.construire_barillet(style="standard", mat_corps="Primary", mat_collier="Trim", mat_fond="Dark", lueur_style="barre")
    f.ajouter_grue_et_cartouches(mat_grue="Primary", mat_axe="Trim", mat_tige="Trim")
    _chien_et_detente(f, style="losange", mat_chien="Trim", mat_det="Trim")
    _crosse(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="bouclier", style_pommeau="octo")
    objs = f.figer_et_marquer()
    return f.livrer(objs, {"corps": (176, 184, 198), "crosse": (46, 92, 86), "detail": (220, 176, 84), "lueur": (64, 248, 212)})


BUILDERS = {
    "Glacier": build_glacier,
    "Venom": build_venom,
    "Solaris": build_solaris,
    "Crimsonite": build_crimsonite,
    "Sakura": build_sakura,
    "Cobalt": build_cobalt,
    "Viper": build_viper,
    "Nebula": build_nebula,
    "Aegis": build_aegis,
}


def main():
    filtre = os.environ.get("LOT_SKINS", "").strip()
    noms = [x.strip() for x in filtre.split(",") if x.strip()] if filtre else list(BUILDERS.keys())
    erreurs = {}
    for nom in noms:
        print("=" * 68, flush=True)
        print("GENERATION :", nom, flush=True)
        print("=" * 68, flush=True)
        if bpy.app.background:
            # Repart proprement sur une scène vierge entre deux skins
            for o in list(bpy.data.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            for me in list(bpy.data.meshes):
                if me.users == 0:
                    bpy.data.meshes.remove(me)
            for m in list(bpy.data.materials):
                if m.users == 0:
                    bpy.data.materials.remove(m)
            for im in list(bpy.data.images):
                if im.users == 0:
                    bpy.data.images.remove(im)
        try:
            BUILDERS[nom]()
        except Exception as e:
            print(f"ECHEC [{nom}] : {e}", flush=True)
            erreurs[nom] = str(e)
    print("=" * 68, flush=True)
    print(f"BILAN LOT : {len(noms) - len(erreurs)}/{len(noms)} reussis", flush=True)
    if erreurs:
        for k, v in erreurs.items():
            print(f"  - {k}: {v}", flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
