"""
SIX SHOTS — Lot de 10 Sheriffs RARE (Tier 3 Bleu — Cinétiques & Lumineux, 2026-12-15).
Skins : Valkyrie, Tempest, Phantom, Inferno, Chronos, Ronin, Pulse, Eclipse, Zenith, Vortex.

Chaque arme possède :
  - Une silhouette sculptée distincte (carcasse, pontet, canon, compensateur, barillet, chien, crosse, pommeau)
  - 2 volets/ailes latérales cinétiques (Corps_Mobile_G/D + Corps_Mobile_Lueur_G/D) sur charnières AxeMobile_G/D
  - 1 glissière supérieure cinétique (Corps_Glissiere + Corps_Glissiere_Lueur) révélant un noyau lumineux (Corps_Lueur)
  - 6 cartouches individuelles + barillet 6 coups lumineux (Barillet_Lueur) + visée ADS 3-points parfaitement dégagée

Usage headless (GPU OptiX) :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P build_lot_rare_tier3.py
Optionnel : LOT_SKINS="Valkyrie,Tempest" pour ne régénérer qu'un sous-lot.
"""
import os
import sys
import math
import bpy
from mathutils import Vector

sys.path.insert(0, r"C:\Users\User\Documents\SixShots\blender\skins_rare")
import forge_rare_v2 as F
from forge_rare_v2 import (
    ForgeRare, ZB, ZC, YC, R_CYL, CY0, CY1, Y_BOUCHE, TOP, STRAP, FEN_BAS, DEMI, CHANF,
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


def _carcasse_rare(f, profil, mat_corps="Primary", mat_trim="Trim", mat_dark="Dark",
                   pontet_ext=None, pontet_int=None, flanc_trim=None, pont_rails=True, lueur_carcasse=True):
    carc = f.piece("Carcasse", lambda bm: bm_prisme(bm, profil, -DEMI, DEMI),
                   "Corps_Carcasse", [mat_corps, mat_dark], biseau=0.0007, segs=1, angle=32)
    f.couper_carcasse_standard(carc)
    f.couper(carc, lambda bm: (
        bm_boite(bm, (-0.0038, -0.0550, TOP - 0.0014), (0.0038, 0.0030, TOP + 0.005)),
        [bm_prisme(bm, [(0.0095, 0.0215), (0.0300, 0.0245), (0.0410, 0.0390),
                        (0.0360, 0.0455), (0.0095, 0.0430)],
                   *sorted((sx * (DEMI - 0.0010), sx * (DEMI + 0.008)))) for sx in (1, -1)],
    ), idx=1)
    f.couper(carc, _pans_carcasse, idx=0)

    if pont_rails:
        for sx in (1, -1):
            a, b = sorted((sx * 0.0044, sx * 0.0088))
            f.piece("Pont_Trim", lambda bm, a=a, b=b: bm_prisme(
                bm, [(-0.0510, TOP - 0.0005), (-0.0510, TOP + 0.0013),
                     (0.0020, TOP + 0.0013), (0.0045, TOP - 0.0005)], a, b),
                    "Corps_Carcasse", [mat_trim], biseau=0.00025, segs=1, angle=35)

    flanc_pts = flanc_trim or [(0.0085, 0.0565), (0.0295, 0.0585), (0.0425, 0.0525),
                               (0.0410, 0.0490), (0.0285, 0.0548), (0.0085, 0.0530)]
    for sx in (1, -1):
        a, b = sorted((sx * (DEMI - 0.0004), sx * (DEMI + 0.0010)))
        f.piece("Flanc_Trim", lambda bm, a=a, b=b, pts=flanc_pts: bm_prisme(bm, pts, a, b),
                "Corps_Carcasse", [mat_trim], biseau=0.0002, segs=1, angle=35)
        f.piece("Bas_Trim", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.0480, 0.0108), (-0.0480, 0.0146), (0.0075, 0.0146), (0.0075, 0.0108)], a, b),
                "Corps_Carcasse", [mat_trim], biseau=0.0002, segs=1, angle=35)

    if lueur_carcasse:
        # Liseré lumineux sur les flancs arrière de carcasse + rainure du pont supérieur
        f.piece("Pont_Lueur", lambda bm: bm_boite(
            bm, (-0.0016, -0.0500, TOP - 0.0016), (0.0016, -0.0020, TOP - 0.0004)),
                "Corps_Lueur", ["Lueur"], lisse=False)
        for sx in (1, -1):
            a, b = sorted((sx * (DEMI - 0.0010), sx * (DEMI + 0.0002)))
            f.piece("Flanc_Lueur", lambda bm, a=a, b=b: bm_prisme(
                bm, [(0.0135, 0.0305), (0.0325, 0.0345), (0.0365, 0.0385),
                     (0.0320, 0.0372), (0.0135, 0.0335)], a, b),
                    "Corps_Lueur", ["Lueur"], lisse=False)

    p_ext = pontet_ext or [(-0.0475, 0.0120), (-0.0510, -0.0040), (-0.0465, -0.0230), (-0.0360, -0.0290),
                           (-0.0055, -0.0290), (0.0090, -0.0245), (0.0170, -0.0150), (0.0195, -0.0035), (0.0195, 0.0120)]
    p_int = pontet_int or [(-0.0415, 0.0140), (-0.0435, -0.0035), (-0.0395, -0.0185), (-0.0320, -0.0230),
                           (-0.0065, -0.0230), (0.0055, -0.0195), (0.0110, -0.0120), (0.0130, -0.0025), (0.0130, 0.0140)]
    pontet = f.piece("Pontet", lambda bm: bm_prisme(bm, p_ext, -0.0046, 0.0046),
                     "Corps_Carcasse", [mat_corps], biseau=0.0006, segs=1, angle=32)
    f.couper(pontet, lambda bm: bm_prisme(bm, p_int, -0.012, 0.012))

    # Loquet tactique & visserie hex
    f.piece("Loquet", lambda bm: bm_prisme(
        bm, [(0.0085, 0.0445), (0.0240, 0.0440), (0.0272, 0.0480), (0.0240, 0.0522), (0.0085, 0.0515)],
        DEMI - 0.0006, DEMI + 0.0025), "Corps_Carcasse", [mat_trim], biseau=0.0003, segs=1, angle=32)
    f.piece("Vis_Carcasse", lambda bm: [
        bm_vis_hex(bm, sx, DEMI, y, z)
        for sx in (1, -1) for (y, z) in ((0.0390, 0.0545), (-0.0345, 0.0170), (AXE_CHIEN.y, AXE_CHIEN.z))
    ], "Corps_Carcasse", [mat_trim], lisse=False)
    return carc


def _chien_et_detente(f, style="losange", mat_chien="Trim", mat_det="Trim"):
    if style == "crochet":
        pts = [(0.0115, 0.0440), (0.0115, 0.0705), (0.0165, 0.0760), (0.0310, 0.0835),
               (0.0490, 0.0915), (0.0560, 0.0898), (0.0568, 0.0850), (0.0495, 0.0830),
               (0.0390, 0.0770), (0.0325, 0.0680), (0.0295, 0.0560), (0.0290, 0.0430),
               (0.0255, 0.0345), (0.0170, 0.0340), (0.0125, 0.0385)]
        fen = [(0.0310, 0.0790), (0.0405, 0.0820), (0.0355, 0.0735), (0.0255, 0.0715)]
    elif style == "droit":
        pts = [(0.0115, 0.0440), (0.0115, 0.0710), (0.0155, 0.0750), (0.0330, 0.0810),
               (0.0515, 0.0868), (0.0555, 0.0852), (0.0538, 0.0805), (0.0410, 0.0760),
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
                 "Chien", [mat_chien], biseau=0.00035, segs=1, angle=32)
    f.couper(ch, lambda bm: bm_prisme(bm, fen, -0.012, 0.012))

    det = [(-0.0108, 0.0185), (-0.0042, 0.0185), (-0.0042, 0.0070), (-0.0058, -0.0020),
           (-0.0076, -0.0095), (-0.0098, -0.0155), (-0.0122, -0.0172), (-0.0138, -0.0155),
           (-0.0122, -0.0110), (-0.0110, -0.0040), (-0.0112, 0.0060)]
    f.piece("Detente_Corps", lambda bm: bm_prisme(bm, det, -0.0029, 0.0029),
            "Detente", [mat_det], biseau=0.00035, segs=1, angle=32)


def _crosse_rare(f, mat_spine="Trim", mat_panel="Grip", mat_ecusson="Trim", style_ecusson="losange", style_pommeau="biseau"):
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
            "Corps_Crosse", [mat_spine], biseau=0.0018, segs=1, angle=28)

    for sx in (1, -1):
        a, b = sorted((sx * 0.0132, sx * 0.0180))
        f.piece("Plaquette", lambda bm, a=a, b=b: bm_prisme(bm, pan_pts, a, b),
                "Corps_Crosse", [mat_panel], biseau=0.0012, segs=1, angle=30)
        am, bm_x = sorted((sx * 0.0174, sx * 0.0190))
        if style_ecusson == "chevron":
            epts = [(0.0430, -0.0460), (0.0545, -0.0560), (0.0620, -0.0560), (0.0505, -0.0460),
                    (0.0565, -0.0355), (0.0490, -0.0355)]
        elif style_ecusson == "bouclier":
            epts = [(0.0445, -0.0420), (0.0565, -0.0420), (0.0585, -0.0550), (0.0520, -0.0680), (0.0435, -0.0550)]
        elif style_ecusson == "bande":
            epts = [(0.0375, -0.0520), (0.0605, -0.0415), (0.0618, -0.0485), (0.0388, -0.0590)]
        else:
            epts = [(0.0495, -0.0450), (0.0560, -0.0555), (0.0510, -0.0665), (0.0445, -0.0560)]
        f.piece("Medaillon", lambda bm, a=am, b=bm_x, pts=epts: bm_prisme(bm, pts, a, b),
                "Corps_Crosse", [mat_ecusson], biseau=0.00025, segs=1, angle=35)
        # Fente lumineuse sur la plaquette
        al, bl = sorted((sx * 0.0178, sx * 0.0186))
        f.piece("Crosse_Lueur", lambda bm, a=al, b=bl: bm_prisme(
            bm, [(0.0465, -0.0720), (0.0545, -0.0720), (0.0530, -0.0880), (0.0450, -0.0880)], a, b),
                "Corps_Lueur", ["Lueur"], lisse=False)
        f.piece("Vis_Crosse", lambda bm, sx=sx: [
            bm_vis_hex(bm, sx, 0.0180, y, z, r=0.0015, h=0.0005)
            for (y, z) in ((0.0415, 0.0135), (0.0575, -0.0910))
        ], "Corps_Crosse", [mat_ecusson], lisse=False)

    # Pommeau sculpté + gemme lumineuse
    if style_pommeau == "biseau":
        f.piece("Pommeau", lambda bm: bm_loft(bm, [
            [(0.0160, 0.0380, -0.1100), (0.0160, 0.0740, -0.1100), (0.0090, 0.0830, -0.1100),
             (-0.0090, 0.0830, -0.1100), (-0.0160, 0.0740, -0.1100), (-0.0160, 0.0380, -0.1100)],
            [(0.0182, 0.0358, -0.1190), (0.0182, 0.0775, -0.1190), (0.0095, 0.0890, -0.1190),
             (-0.0095, 0.0890, -0.1190), (-0.0182, 0.0775, -0.1190), (-0.0182, 0.0358, -0.1190)],
            [(0.0110, 0.0440, -0.1238), (0.0110, 0.0720, -0.1238), (0.0055, 0.0812, -0.1238),
             (-0.0055, 0.0812, -0.1238), (-0.0110, 0.0720, -0.1238), (-0.0110, 0.0440, -0.1238)],
        ]), "Corps_Crosse", [mat_spine], biseau=0.0004, segs=1, angle=32)
    else:
        f.piece("Pommeau", lambda bm: bm_loft(bm, [
            [(0.0160, 0.0385, -0.1100), (0.0160, 0.0720, -0.1100), (0.0100, 0.0820, -0.1100),
             (-0.0100, 0.0820, -0.1100), (-0.0160, 0.0720, -0.1100), (-0.0160, 0.0385, -0.1100),
             (-0.0100, 0.0345, -0.1100), (0.0100, 0.0345, -0.1100)],
            [(0.0182, 0.0370, -0.1178), (0.0182, 0.0738, -0.1178), (0.0110, 0.0850, -0.1178),
             (-0.0110, 0.0850, -0.1178), (-0.0182, 0.0738, -0.1178), (-0.0182, 0.0370, -0.1178),
             (-0.0110, 0.0330, -0.1178), (0.0110, 0.0330, -0.1178)],
            [(0.0125, 0.0420, -0.1220), (0.0125, 0.0685, -0.1220), (0.0075, 0.0772, -0.1220),
             (-0.0075, 0.0772, -0.1220), (-0.0125, 0.0685, -0.1220), (-0.0125, 0.0420, -0.1220),
             (-0.0075, 0.0390, -0.1220), (0.0075, 0.0390, -0.1220)],
        ]), "Corps_Crosse", [mat_spine], biseau=0.0004, segs=1, angle=32)

    f.piece("Pommeau_Lueur", lambda bm: bm_loft(bm, [
        [(0.0056, 0.0500, -0.1205), (0.0056, 0.0650, -0.1205), (0.0000, 0.0702, -0.1205),
         (-0.0056, 0.0650, -0.1205), (-0.0056, 0.0500, -0.1205), (0.0000, 0.0448, -0.1205)],
        [(0.0028, 0.0535, -0.1252), (0.0028, 0.0615, -0.1252), (0.0000, 0.0648, -0.1252),
         (-0.0028, 0.0615, -0.1252), (-0.0028, 0.0535, -0.1252), (0.0000, 0.0502, -0.1252)],
    ]), "Corps_Lueur", ["Lueur"], lisse=False)


def _noyau_canon_lumineux(f, y0=-0.072, y1=-0.194, w_flanc=0.0091, z_haut=0.0752):
    """Noyaux Néon internes (supérieur + latéraux) révélés quand la glissière recule et les ailes s'ouvrent !"""
    f.piece("Noyau_Haut_Lueur", lambda bm: bm_boite(
        bm, (-0.0024, y1, z_haut - 0.0014), (0.0024, y0, z_haut + 0.0012)),
            "Corps_Lueur", ["Lueur"], lisse=False)
    for sx in (1, -1):
        a, b = sorted((sx * (w_flanc - 0.0010), sx * (w_flanc + 0.0004)))
        f.piece("Noyau_Flanc_Lueur", lambda bm, a=a, b=b: bm_boite(
            bm, (a, y1 + 0.008, 0.0588), (b, y0 - 0.006, 0.0642)),
                "Corps_Lueur", ["Lueur"], lisse=False)


def _aile_mobile_paire(f, pts_corps, x_in, x_out, pts_trim=None, x_trim_out=None,
                       pts_lueur=None, x_lueur_in=None, x_lueur_out=None,
                       mat_corps="Primary", mat_trim="Trim", biseau=0.00035):
    """Construit la paire symétrique Corps_Mobile_G (+X) et Corps_Mobile_D (-X) + lueurs mobiles attachées."""
    for sx, suf in ((1, "G"), (-1, "D")):
        a, b = sorted((sx * x_in, sx * x_out))
        f.piece(f"Mobile_Corps_{suf}", lambda bm, a=a, b=b: bm_prisme(bm, pts_corps, a, b),
                f"Corps_Mobile_{suf}", [mat_corps], biseau=biseau, segs=1, angle=32)
        if pts_trim is not None:
            xt = x_trim_out if x_trim_out is not None else (x_out + 0.0011)
            at, bt = sorted((sx * (x_out - 0.0006), sx * xt))
            f.piece(f"Mobile_Trim_{suf}", lambda bm, a=at, b=bt: bm_prisme(bm, pts_trim, a, b),
                    f"Corps_Mobile_{suf}", [mat_trim], biseau=0.00025, segs=1, angle=35)
        if pts_lueur is not None:
            li = x_lueur_in if x_lueur_in is not None else (x_out - 0.0005)
            lo = x_lueur_out if x_lueur_out is not None else (x_out + 0.0008)
            al, bl = sorted((sx * li, sx * lo))
            f.piece(f"Mobile_Lueur_{suf}", lambda bm, a=al, b=bl: bm_prisme(bm, pts_lueur, a, b),
                    f"Corps_Mobile_Lueur_{suf}", ["Lueur"], lisse=False)


# =================================================================== 1) VALKYRIE (Cyber-Angélique)
def build_valkyrie():
    f = ForgeRare("Valkyrie", "Valkyrie")
    f.mat_ceramique("Primary", (214, 218, 228), (242, 246, 252), (168, 174, 188), rug0=0.36, rug1=0.44, metal=0.18)
    f.mat_metal_brosse("Trim", (214, 184, 118), (234, 206, 144), (252, 234, 188), (154, 126, 72), metal=0.90, rug0=0.31, rug1=0.39)
    f.mat_metal_brosse("Dark", (88, 96, 112), (104, 114, 132), (144, 156, 176), (62, 68, 82), metal=0.76, rug0=0.40, rug1=0.48)
    f.mat_grip_motif("Grip", (74, 82, 98), (118, 130, 152), (48, 54, 68), motif="hexa")
    f.mats_cartouches()
    f.mat_lueur((64, 214, 255))

    profil = [(-0.0545, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0765), (0.0445, 0.0625),
              (0.0520, 0.0510), (0.0520, 0.0390), (0.0475, 0.0255), (0.0385, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0540, 0.0155), (-0.0545, 0.0405)]
    # Pontet ailé effilé
    p_ext = [(-0.0470, 0.0120), (-0.0565, -0.0070), (-0.0475, -0.0255), (-0.0320, -0.0288),
             (-0.0040, -0.0278), (0.0110, -0.0215), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0470, -0.0065), (-0.0400, -0.0200), (-0.0300, -0.0228),
             (-0.0055, -0.0220), (0.0075, -0.0165), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    # Collier doré fuselé
    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0004, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0675, DEMI_M + 0.0010, ZM_BAS, ZM_HAUT + 0.0004, 0.0032, CT_M + 0.0004),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon central aérodynamique + bouche profilée
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0032, 0.0034),
        sec8(-0.1050, DEMI_M, ZM_BAS, 0.0752, 0.0032, 0.0034),
        sec8(-0.1300, DEMI_M + 0.0004, 0.0430, 0.0752, 0.0038, 0.0034),
        sec8(-0.2040, DEMI_M + 0.0004, 0.0455, 0.0762, 0.0038, 0.0032),
        sec8(-0.2240, 0.0094, 0.0475, 0.0765, 0.0034, 0.0034),
        sec8(Y_BOUCHE, 0.0076, 0.0520, 0.0725, 0.0032, 0.0034),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.0004, segs=1, angle=32)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.042, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
    ), idx=1)

    # Couronne de bouche dorée (percée dans l'axe du canon)
    bouche_or = f.piece("Bouche_Or", lambda bm: bm_loft(bm, [
        sec8(-0.2140, 0.0102, 0.0468, 0.0758, 0.0035, 0.0035),
        sec8(-0.2285, 0.0096, 0.0492, 0.0748, 0.0035, 0.0035),
    ]), "Corps_Canon", ["Trim"], biseau=0.0003, segs=1, angle=34)
    f.couper(bouche_or, lambda bm: bm_cyl(bm, 0.0048, Y_BOUCHE - 0.004, -0.205, (0.0, ZB), seg=12, axe="Y"))
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M, z_haut=0.0754)

    # AILES CINÉTIQUES VALKYRIE : doubles plumes effilées vers l'arrière-haut + liseré d'or + veine cyan
    aile_pts = [
        (-0.0700, 0.0725), (-0.1920, 0.0705), (-0.1980, 0.0620), (-0.1720, 0.0535),
        (-0.1450, 0.0575), (-0.1280, 0.0530), (-0.0980, 0.0565), (-0.0740, 0.0630),
    ]
    aile_trim = [
        (-0.0760, 0.0722), (-0.1880, 0.0702), (-0.1940, 0.0668), (-0.0780, 0.0688),
    ]
    aile_lueur = [
        (-0.0840, 0.0650), (-0.1840, 0.0635), (-0.1750, 0.0598), (-0.0880, 0.0616),
    ]
    _aile_mobile_paire(f, aile_pts, 0.0096, 0.0138, pts_trim=aile_trim, x_trim_out=0.0150,
                       pts_lueur=aile_lueur, x_lueur_in=0.0134, x_lueur_out=0.0148,
                       mat_corps="Primary", mat_trim="Trim")

    # GLISSIÈRE SUPÉRIEURE CINÉTIQUE : crête-plume dorée + chevron lumineux cyan
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0078, 0.0760, 0.0826, 0.0014, 0.0026),
        sec8(-0.1200, 0.0080, 0.0760, 0.0830, 0.0014, 0.0028),
        sec8(-0.1820, 0.0074, 0.0760, 0.0820, 0.0014, 0.0026),
        sec8(-0.1950, 0.0056, 0.0760, 0.0796, 0.0012, 0.0020),
    ]), "Corps_Glissiere", ["Primary"], biseau=0.0003, segs=1, angle=32)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0044, sx * 0.0084))
        f.piece("Glissiere_Or", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.0780, 0.0798), (-0.1860, 0.0790), (-0.1800, 0.0822), (-0.0820, 0.0828)], a, b),
                "Corps_Glissiere", ["Trim"], biseau=0.0002, segs=1, angle=35)
    f.piece("Glissiere_Lueur", lambda bm: bm_boite(
        bm, (-0.0018, -0.1860, 0.0818), (0.0018, -0.0840, 0.0833)),
            "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="ouvert", lueur_style="diamant")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="aile", z_top_av=0.0765)
    _chien_et_detente(f, style="losange")
    _crosse_rare(f, style_ecusson="chevron", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0108, -0.1300, 0.0725))
    return f.livrer(objs, {"corps": (214, 218, 228), "crosse": (74, 82, 98), "detail": (214, 184, 118), "lueur": (64, 214, 255)})


# =================================================================== 2) TEMPEST (Bobines Tesla Orage)
def build_tempest():
    f = ForgeRare("Tempest", "Tempest")
    f.mat_metal_brosse("Primary", (116, 134, 158), (138, 158, 184), (186, 206, 228), (78, 92, 112), metal=0.84, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Trim", (198, 128, 76), (220, 150, 96), (246, 192, 140), (136, 82, 46), metal=0.90, rug0=0.32, rug1=0.40)
    f.mat_metal_brosse("Dark", (78, 86, 102), (94, 104, 122), (134, 146, 166), (54, 60, 74), metal=0.76, rug0=0.42, rug1=0.50)
    f.mat_grip_motif("Grip", (64, 76, 98), (104, 122, 150), (42, 52, 70), motif="stries")
    f.mats_cartouches()
    f.mat_lueur((56, 156, 255))

    profil = [(-0.0550, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0755), (0.0445, 0.0615),
              (0.0515, 0.0505), (0.0515, 0.0390), (0.0470, 0.0260), (0.0380, 0.0160), (0.0205, 0.0060),
              (0.0080, 0.0102), (-0.0490, 0.0102), (-0.0545, 0.0155), (-0.0550, 0.0400)]
    p_ext = [(-0.0480, 0.0120), (-0.0550, -0.0055), (-0.0495, -0.0240), (-0.0345, -0.0295),
             (-0.0050, -0.0290), (0.0100, -0.0220), (0.0190, -0.0060), (0.0190, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0460, -0.0050), (-0.0415, -0.0190), (-0.0315, -0.0232),
             (-0.0065, -0.0228), (0.0065, -0.0170), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0004, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0670, DEMI_M + 0.0014, ZM_BAS, ZM_HAUT + 0.0006, 0.0032, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon accélérateur magnétique + 4 anneaux de bobine cuivre
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0660, DEMI_M, ZM_BAS, 0.0750, 0.0030, 0.0032),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0750, 0.0030, 0.0032),
        sec8(-0.1250, DEMI_M + 0.0005, 0.0445, 0.0752, 0.0036, 0.0032),
        sec8(-0.2050, DEMI_M + 0.0005, 0.0465, 0.0760, 0.0036, 0.0032),
        sec8(Y_BOUCHE, 0.0080, 0.0510, 0.0732, 0.0030, 0.0032),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.0004, segs=1, angle=32)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.044, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
    ), idx=1)

    # 3 anneaux cuivre d'induction + deux électrodes de bouche
    for y_ring in (-0.094, -0.136, -0.178):
        f.piece("Bobine", lambda bm, y0=y_ring: bm_loft(bm, [
            sec8(y0 + 0.005, DEMI_M + 0.0014, ZM_BAS + 0.001, 0.0748, 0.0032, 0.0030),
            sec8(y0 - 0.005, DEMI_M + 0.0014, ZM_BAS + 0.001, 0.0748, 0.0032, 0.0030),
        ]), "Corps_Canon", ["Trim"], lisse=False)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0056, sx * 0.0098))
        f.piece("Electrode_Bouche", lambda bm, a=a, b=b: bm_prisme(
            bm, [(-0.2100, 0.0525), (-0.2375, 0.0555), (-0.2375, 0.0650), (-0.2100, 0.0680)], a, b),
                "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M, z_haut=0.0752)

    # CARÉNAGES DE CONDENSATEUR CINÉTIQUES (Corps_Mobile_G/D) avec 3 ailettes cuivre + double arc bleu
    volet_pts = [
        (-0.0700, 0.0720), (-0.1940, 0.0720), (-0.1980, 0.0650),
        (-0.1920, 0.0540), (-0.1150, 0.0535), (-0.0720, 0.0565),
    ]
    volet_trim = [
        (-0.0880, 0.0710), (-0.1040, 0.0710), (-0.1040, 0.0550), (-0.0880, 0.0550),
    ]
    volet_lueur = [
        (-0.0820, 0.0662), (-0.1860, 0.0662), (-0.1860, 0.0616), (-0.0820, 0.0616),
    ]
    _aile_mobile_paire(f, volet_pts, 0.0102, 0.0144, pts_trim=volet_trim, x_trim_out=0.0158,
                       pts_lueur=volet_lueur, x_lueur_in=0.0140, x_lueur_out=0.0154,
                       mat_corps="Primary", mat_trim="Trim")
    # 2 ailettes cuivre additionnelles sur chaque condensateur mobile
    for sx, suf in ((1, "G"), (-1, "D")):
        a, b = sorted((sx * 0.0138, sx * 0.0158))
        for yb in (-0.1300, -0.1720):
            f.piece(f"Mobile_Bobine_{suf}", lambda bm, a=a, b=b, yb=yb: bm_prisme(
                bm, [(yb + 0.007, 0.0710), (yb - 0.007, 0.0710), (yb - 0.007, 0.0545), (yb + 0.007, 0.0545)], a, b),
                    f"Corps_Mobile_{suf}", ["Trim"], lisse=False)

    # GLISSIÈRE SUPÉRIEURE CINÉTIQUE : pont électrique double-rail + barrettes cuivre
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0082, 0.0758, 0.0828, 0.0014, 0.0024),
        sec8(-0.1900, 0.0080, 0.0758, 0.0824, 0.0014, 0.0024),
        sec8(-0.1960, 0.0066, 0.0758, 0.0804, 0.0012, 0.0020),
    ]), "Corps_Glissiere", ["Primary"], biseau=0.0003, segs=1, angle=32)
    for y_bar in (-0.095, -0.135, -0.175):
        f.piece("Glissiere_Pont", lambda bm, yb=y_bar: bm_boite(
            bm, (-0.0086, yb - 0.0055, 0.0790), (0.0086, yb + 0.0055, 0.0835)),
                "Corps_Glissiere", ["Trim"], lisse=False)
    f.piece("Glissiere_Lueur", lambda bm: bm_boite(
        bm, (-0.0020, -0.1880, 0.0818), (0.0020, -0.0800, 0.0832)),
            "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="hex", lueur_style="double")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="carre", z_top_av=0.0762)
    _chien_et_detente(f, style="droit")
    _crosse_rare(f, style_ecusson="bande", style_pommeau="octo")

    objs = f.figer_et_marquer(axe_mobile=(0.0112, -0.1300, 0.0720))
    return f.livrer(objs, {"corps": (116, 134, 158), "crosse": (64, 76, 98), "detail": (198, 128, 76), "lueur": (56, 156, 255)})


# =================================================================== 3) PHANTOM (Furtif Aérofreins Facettés)
def build_phantom():
    f = ForgeRare("Phantom", "Phantom")
    f.mat_metal_brosse("Primary", (104, 108, 122), (124, 128, 144), (168, 174, 196), (72, 74, 86), metal=0.80, rug0=0.35, rug1=0.44)
    f.mat_metal_brosse("Trim", (108, 98, 178), (130, 118, 202), (186, 172, 242), (68, 62, 122), metal=0.82, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Dark", (78, 82, 92), (92, 96, 108), (128, 134, 150), (54, 58, 68), metal=0.72, rug0=0.43, rug1=0.51)
    f.mat_grip_motif("Grip", (72, 74, 88), (112, 116, 136), (48, 50, 62), motif="carbone")
    f.mats_cartouches()
    f.mat_lueur((148, 82, 255))

    profil = [(-0.0550, TOP - 0.0014), (-0.0505, TOP), (0.0155, TOP), (0.0250, 0.0760), (0.0440, 0.0620),
              (0.0518, 0.0510), (0.0518, 0.0390), (0.0470, 0.0260), (0.0380, 0.0160), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0545, 0.0155), (-0.0550, 0.0405)]
    # Pontet dague furtif
    p_ext = [(-0.0470, 0.0120), (-0.0585, -0.0100), (-0.0450, -0.0265), (-0.0295, -0.0285),
             (-0.0035, -0.0272), (0.0110, -0.0205), (0.0190, -0.0050), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0485, -0.0085), (-0.0390, -0.0205), (-0.0285, -0.0225),
             (-0.0055, -0.0218), (0.0075, -0.0160), (0.0130, -0.0040), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0004, ZM_BAS - 0.0004, TOP - 0.0004, 0.0040, CHANF),
        sec8(-0.0680, DEMI_M + 0.0010, ZM_BAS, ZM_HAUT, 0.0034, CT_M + 0.0006),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon furtif diamant anguleux + proue biseautée
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0670, DEMI_M, ZM_BAS, 0.0752, 0.0036, 0.0040),
        sec8(-0.1050, DEMI_M, ZM_BAS, 0.0752, 0.0036, 0.0040),
        sec8(-0.1280, DEMI_M + 0.0008, 0.0420, 0.0756, 0.0044, 0.0042),
        sec8(-0.2080, DEMI_M + 0.0006, 0.0450, 0.0762, 0.0044, 0.0042),
        sec8(Y_BOUCHE, 0.0072, 0.0518, 0.0725, 0.0034, 0.0040),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00035, segs=1, angle=30)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.042, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
    ), idx=1)
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M, z_haut=0.0754)

    # AÉROFREINS FURTIFS CINÉTIQUES : flèches inversées vers l'avant + tranche violette lumineuse
    frein_pts = [
        (-0.0720, 0.0730), (-0.1940, 0.0715), (-0.2040, 0.0620),
        (-0.1680, 0.0525), (-0.1050, 0.0560), (-0.0680, 0.0665),
    ]
    frein_trim = [
        (-0.0800, 0.0680), (-0.1900, 0.0665), (-0.1800, 0.0625), (-0.0860, 0.0642),
    ]
    frein_lueur = [
        (-0.0920, 0.0612), (-0.1860, 0.0595), (-0.1740, 0.0566), (-0.0960, 0.0584),
    ]
    _aile_mobile_paire(f, frein_pts, 0.0098, 0.0140, pts_trim=frein_trim, x_trim_out=0.0150,
                       pts_lueur=frein_lueur, x_lueur_in=0.0136, x_lueur_out=0.0148,
                       mat_corps="Primary", mat_trim="Trim")

    # GLISSIÈRE FURTIVE FLOTTANTE : carénage facetté incliné + fentes violettes
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0080, 0.0762, 0.0828, 0.0016, 0.0034),
        sec8(-0.1300, 0.0084, 0.0762, 0.0826, 0.0016, 0.0036),
        sec8(-0.1860, 0.0072, 0.0762, 0.0816, 0.0014, 0.0032),
        sec8(-0.1960, 0.0052, 0.0762, 0.0792, 0.0012, 0.0022),
    ]), "Corps_Glissiere", ["Primary"], biseau=0.0003, segs=1, angle=30)
    f.piece("Glissiere_Trim", lambda bm: bm_boite(
        bm, (-0.0046, -0.1840, 0.0804), (0.0046, -0.0820, 0.0830)),
            "Corps_Glissiere", ["Trim"], biseau=0.0002, segs=1, angle=35)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0022, sx * 0.0038))
        f.piece("Glissiere_Lueur", lambda bm, a=a, b=b: bm_boite(
            bm, (a, -0.1820, 0.0820), (b, -0.0840, 0.0834)),
                "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="standard", lueur_style="diamant")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="pointu", z_top_av=0.0762)
    _chien_et_detente(f, style="crochet")
    _crosse_rare(f, style_ecusson="losange", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0108, -0.1320, 0.0730))
    return f.livrer(objs, {"corps": (104, 108, 122), "crosse": (72, 74, 88), "detail": (108, 98, 178), "lueur": (148, 82, 255)})


# =================================================================== 4) INFERNO (Fournaise Volets Thermiques)
def build_inferno():
    f = ForgeRare("Inferno", "Inferno")
    f.mat_metal_brosse("Primary", (96, 92, 94), (114, 108, 110), (156, 148, 146), (68, 64, 66), metal=0.80, rug0=0.36, rug1=0.45)
    f.mat_metal_brosse("Trim", (190, 120, 72), (212, 142, 92), (244, 186, 134), (130, 76, 42), metal=0.88, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Dark", (80, 74, 74), (94, 88, 88), (132, 122, 120), (56, 52, 52), metal=0.72, rug0=0.44, rug1=0.52)
    f.mat_grip_motif("Grip", (76, 68, 66), (118, 106, 102), (50, 44, 42), motif="stries")
    f.mats_cartouches()
    f.mat_lueur((255, 118, 28))

    profil = [(-0.0555, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0760), (0.0445, 0.0620),
              (0.0525, 0.0510), (0.0525, 0.0390), (0.0475, 0.0255), (0.0385, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0490, 0.0102), (-0.0550, 0.0155), (-0.0555, 0.0405)]
    # Pontet lourd blindé
    p_ext = [(-0.0485, 0.0120), (-0.0545, -0.0030), (-0.0515, -0.0250), (-0.0370, -0.0300),
             (-0.0040, -0.0300), (0.0110, -0.0235), (0.0195, -0.0065), (0.0195, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0450, -0.0030), (-0.0425, -0.0190), (-0.0325, -0.0232),
             (-0.0060, -0.0232), (0.0065, -0.0175), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0008, ZM_BAS - 0.0004, TOP - 0.0004, 0.0034, CHANF),
        sec8(-0.0675, DEMI_M + 0.0016, ZM_BAS, ZM_HAUT + 0.0008, 0.0030, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon lourd fournaise + gros frein de bouche à 2 évents
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0665, DEMI_M + 0.0004, ZM_BAS, 0.0752, 0.0030, 0.0030),
        sec8(-0.1060, DEMI_M + 0.0004, ZM_BAS, 0.0752, 0.0030, 0.0030),
        sec8(-0.1200, DEMI_M + 0.0010, 0.0405, 0.0755, 0.0034, 0.0030),
        sec8(-0.2120, DEMI_M + 0.0010, 0.0420, 0.0762, 0.0034, 0.0030),
        sec8(-0.2310, 0.0102, 0.0450, 0.0752, 0.0032, 0.0032),
        sec8(Y_BOUCHE, 0.0086, 0.0495, 0.0730, 0.0030, 0.0032),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.0004, segs=1, angle=32)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.045, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0064, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
        # Évents latéraux sur le frein de bouche
        bm_boite(bm, (-0.018, -0.2265, 0.0565), (0.018, -0.2175, 0.0640)),
    ), idx=1)
    # Blindage bronze inférieur sous la bouche
    f.piece("Sabot_Bouche", lambda bm: bm_boite(
        bm, (-0.0094, -0.2280, 0.0410), (0.0094, -0.1960, 0.0490)),
            "Corps_Canon", ["Trim"], biseau=0.0003, segs=1, angle=35)
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M + 0.0005, z_haut=0.0754)

    # PORTES THERMIQUES HYDRAULIQUES CINÉTIQUES (Corps_Mobile_G/D)
    porte_pts = [
        (-0.0700, 0.0720), (-0.1900, 0.0720), (-0.1940, 0.0670),
        (-0.1900, 0.0535), (-0.1120, 0.0535), (-0.0720, 0.0555),
    ]
    porte_trim = [
        (-0.0780, 0.0715), (-0.1840, 0.0715), (-0.1840, 0.0675), (-0.0780, 0.0675),
    ]
    porte_lueur = [
        (-0.0840, 0.0628), (-0.1820, 0.0628), (-0.1820, 0.0575), (-0.0840, 0.0575),
    ]
    _aile_mobile_paire(f, porte_pts, 0.0104, 0.0150, pts_trim=porte_trim, x_trim_out=0.0164,
                       pts_lueur=porte_lueur, x_lueur_in=0.0146, x_lueur_out=0.0160,
                       mat_corps="Primary", mat_trim="Trim")

    # GLISSIÈRE FOURNAISE CINÉTIQUE : 3 côtes blindées bronze + fente magma
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0086, 0.0760, 0.0832, 0.0014, 0.0022),
        sec8(-0.1920, 0.0086, 0.0760, 0.0830, 0.0014, 0.0022),
        sec8(-0.1970, 0.0072, 0.0760, 0.0808, 0.0012, 0.0020),
    ]), "Corps_Glissiere", ["Primary"], biseau=0.0003, segs=1, angle=32)
    for yb in (-0.092, -0.132, -0.172):
        f.piece("Glissiere_Cote", lambda bm, yb=yb: bm_boite(
            bm, (-0.0092, yb - 0.0080, 0.0785), (0.0092, yb + 0.0080, 0.0836)),
                "Corps_Glissiere", ["Trim"], biseau=0.00025, segs=1, angle=35)
    f.piece("Glissiere_Lueur", lambda bm: bm_boite(
        bm, (-0.0024, -0.1880, 0.0820), (0.0024, -0.0800, 0.0836)),
            "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="standard", lueur_style="double")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="carre", z_top_av=0.0762)
    _chien_et_detente(f, style="droit")
    _crosse_rare(f, style_ecusson="bouclier", style_pommeau="octo")

    objs = f.figer_et_marquer(axe_mobile=(0.0114, -0.1280, 0.0720))
    return f.livrer(objs, {"corps": (96, 92, 94), "crosse": (76, 68, 66), "detail": (190, 120, 72), "lueur": (255, 118, 28)})


# =================================================================== 5) CHRONOS (Astrolabe Horloger)
def build_chronos():
    f = ForgeRare("Chronos", "Chronos")
    f.mat_metal_brosse("Primary", (84, 118, 128), (104, 142, 152), (158, 198, 208), (56, 82, 92), metal=0.84, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Trim", (216, 178, 92), (236, 200, 116), (254, 232, 168), (156, 122, 54), metal=0.92, rug0=0.30, rug1=0.38)
    f.mat_metal_brosse("Dark", (72, 86, 94), (86, 102, 112), (126, 144, 156), (48, 58, 66), metal=0.76, rug0=0.41, rug1=0.49)
    f.mat_grip_motif("Grip", (196, 190, 176), (230, 224, 210), (144, 138, 124), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((46, 244, 208))

    profil = [(-0.0545, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0250, 0.0762), (0.0445, 0.0622),
              (0.0518, 0.0510), (0.0518, 0.0390), (0.0470, 0.0260), (0.0380, 0.0160), (0.0205, 0.0060),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0540, 0.0155), (-0.0545, 0.0400)]
    p_ext = [(-0.0475, 0.0120), (-0.0515, -0.0055), (-0.0465, -0.0235), (-0.0355, -0.0290),
             (-0.0055, -0.0290), (0.0095, -0.0240), (0.0175, -0.0145), (0.0195, -0.0030), (0.0195, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0440, -0.0050), (-0.0398, -0.0188), (-0.0320, -0.0230),
             (-0.0065, -0.0230), (0.0060, -0.0190), (0.0115, -0.0115), (0.0130, -0.0025), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0004, TOP - 0.0004, 0.0038, CHANF),
        sec8(-0.0675, DEMI_M + 0.0012, ZM_BAS, ZM_HAUT + 0.0005, 0.0032, CT_M + 0.0004),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon astrolabe octogonal + 2 bagues graduées dorées
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0036),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0036),
        sec8(-0.1300, DEMI_M + 0.0004, 0.0440, 0.0754, 0.0038, 0.0036),
        sec8(-0.2050, DEMI_M, 0.0470, 0.0760, 0.0036, 0.0034),
        sec8(Y_BOUCHE, 0.0076, 0.0520, 0.0728, 0.0032, 0.0034),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.0004, segs=1, angle=32)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.042, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
    ), idx=1)
    for y_ring in (-0.118, -0.214):
        bg = f.piece("Bague_Or", lambda bm, yr=y_ring: bm_loft(bm, [
            sec8(yr + 0.005, DEMI_M + 0.0014, 0.0495 if yr < -0.15 else ZM_BAS, 0.0752, 0.0034, 0.0034),
            sec8(yr - 0.005, DEMI_M + 0.0014, 0.0495 if yr < -0.15 else ZM_BAS, 0.0752, 0.0034, 0.0034),
        ]), "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
        if y_ring < -0.18:
            f.couper(bg, lambda bm: bm_cyl(bm, 0.0048, Y_BOUCHE - 0.004, -0.200, (0.0, ZB), seg=12, axe="Y"))
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M, z_haut=0.0754)

    # ARCS COMPAS ASTROLABE CINÉTIQUES (Corps_Mobile_G/D)
    arc_pts = [
        (-0.0700, 0.0728), (-0.1920, 0.0728), (-0.1960, 0.0650), (-0.1750, 0.0565),
        (-0.1320, 0.0535), (-0.0920, 0.0565), (-0.0700, 0.0640),
    ]
    arc_trim = [
        (-0.0740, 0.0720), (-0.1880, 0.0720), (-0.1880, 0.0685), (-0.1320, 0.0665), (-0.0740, 0.0685),
    ]
    arc_lueur = [
        (-0.0880, 0.0628), (-0.1320, 0.0582), (-0.1760, 0.0628),
        (-0.1760, 0.0656), (-0.1320, 0.0616), (-0.0880, 0.0656),
    ]
    _aile_mobile_paire(f, arc_pts, 0.0098, 0.0140, pts_trim=arc_trim, x_trim_out=0.0154,
                       pts_lueur=arc_lueur, x_lueur_in=0.0136, x_lueur_out=0.0150,
                       mat_corps="Primary", mat_trim="Trim")

    # GLISSIÈRE CHRONOMÈTRE CINÉTIQUE : pont doré étagé + jauge temporelle menthe
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0078, 0.0760, 0.0828, 0.0014, 0.0024),
        sec8(-0.1880, 0.0078, 0.0760, 0.0824, 0.0014, 0.0024),
        sec8(-0.1950, 0.0062, 0.0760, 0.0802, 0.0012, 0.0020),
    ]), "Corps_Glissiere", ["Primary"], biseau=0.0003, segs=1, angle=32)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0046, sx * 0.0082))
        f.piece("Glissiere_Or", lambda bm, a=a, b=b: bm_boite(
            bm, (a, -0.1880, 0.0792), (b, -0.0780, 0.0832)),
                "Corps_Glissiere", ["Trim"], biseau=0.0002, segs=1, angle=35)
    f.piece("Glissiere_Lueur", lambda bm: [
        bm_boite(bm, (-0.0022, y0 - 0.0110, 0.0820), (0.0022, y0 + 0.0110, 0.0834))
        for y0 in (-0.096, -0.134, -0.172)
    ], "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="standard", lueur_style="diamant")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="aile", z_top_av=0.0762)
    _chien_et_detente(f, style="losange")
    _crosse_rare(f, style_ecusson="losange", style_pommeau="octo")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0728))
    return f.livrer(objs, {"corps": (84, 118, 128), "crosse": (196, 190, 176), "detail": (216, 178, 92), "lueur": (46, 244, 208)})


# =================================================================== 6) RONIN (Cyber-Samouraï Néo-Tokyo)
def build_ronin():
    f = ForgeRare("Ronin", "Ronin")
    f.mat_ceramique("Primary", (186, 56, 66), (222, 92, 102), (128, 34, 42), rug0=0.37, rug1=0.45, metal=0.16)
    f.mat_metal_brosse("Trim", (192, 198, 208), (216, 222, 232), (246, 248, 252), (132, 138, 150), metal=0.90, rug0=0.30, rug1=0.38)
    f.mat_metal_brosse("Dark", (82, 82, 88), (96, 96, 104), (136, 138, 148), (56, 56, 62), metal=0.74, rug0=0.42, rug1=0.50)
    f.mat_grip_motif("Grip", (74, 70, 76), (114, 108, 118), (48, 44, 50), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((255, 62, 94))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0765), (0.0445, 0.0625),
              (0.0520, 0.0510), (0.0520, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0545, 0.0155), (-0.0550, 0.0405)]
    # Pontet tsuba effilé vers l'avant
    p_ext = [(-0.0475, 0.0120), (-0.0575, -0.0080), (-0.0480, -0.0260), (-0.0330, -0.0290),
             (-0.0040, -0.0280), (0.0105, -0.0215), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0475, -0.0070), (-0.0405, -0.0200), (-0.0300, -0.0228),
             (-0.0055, -0.0220), (0.0070, -0.0165), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0004, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0675, DEMI_M + 0.0012, ZM_BAS, ZM_HAUT + 0.0005, 0.0032, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon lame-katana avec tranchant inférieur argent forgé
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1280, DEMI_M + 0.0006, 0.0415, 0.0754, 0.0042, 0.0034),
        sec8(-0.2080, DEMI_M + 0.0004, 0.0450, 0.0762, 0.0042, 0.0034),
        sec8(Y_BOUCHE, 0.0074, 0.0520, 0.0728, 0.0032, 0.0034),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.0004, segs=1, angle=32)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.042, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
    ), idx=1)
    # Quille katana argentée sous le canon (avant Y=-0.115 pour 100% clearance grue)
    f.piece("Lame_Dessous", lambda bm: bm_prisme(
        bm, [(-0.1160, 0.0480), (-0.1320, 0.0390), (-0.2140, 0.0425), (-0.2330, 0.0505), (-0.2100, 0.0495)],
        -0.0026, 0.0026), "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M, z_haut=0.0754)

    # ÉPAULIÈRES KABUTO CINÉTIQUES (Corps_Mobile_G/D) : 2 plaques crantées + tranchant argent + entaille néon corail
    kabuto_pts = [
        (-0.0700, 0.0725), (-0.1920, 0.0715), (-0.1980, 0.0645),
        (-0.1650, 0.0535), (-0.1400, 0.0580), (-0.1220, 0.0535), (-0.0740, 0.0585),
    ]
    kabuto_trim = [
        (-0.0760, 0.0600), (-0.1220, 0.0550), (-0.1400, 0.0595), (-0.1650, 0.0550),
        (-0.1940, 0.0648), (-0.1900, 0.0672), (-0.1640, 0.0584), (-0.1400, 0.0622),
        (-0.1220, 0.0584), (-0.0760, 0.0628),
    ]
    kabuto_lueur = [
        (-0.0840, 0.0684), (-0.1840, 0.0674), (-0.1780, 0.0646), (-0.0880, 0.0656),
    ]
    _aile_mobile_paire(f, kabuto_pts, 0.0098, 0.0142, pts_trim=kabuto_trim, x_trim_out=0.0154,
                       pts_lueur=kabuto_lueur, x_lueur_in=0.0138, x_lueur_out=0.0150,
                       mat_corps="Primary", mat_trim="Trim")

    # GLISSIÈRE ÉCHINE-KATANA CINÉTIQUE : dos biseauté argent + gorge corail
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0080, 0.0760, 0.0830, 0.0014, 0.0028),
        sec8(-0.1860, 0.0076, 0.0760, 0.0824, 0.0014, 0.0028),
        sec8(-0.1960, 0.0054, 0.0760, 0.0794, 0.0012, 0.0020),
    ]), "Corps_Glissiere", ["Trim"], biseau=0.0003, segs=1, angle=32)
    f.piece("Glissiere_Cretes", lambda bm: bm_boite(
        bm, (-0.0056, -0.1820, 0.0790), (0.0056, -0.0800, 0.0824)),
            "Corps_Glissiere", ["Primary"], biseau=0.0002, segs=1, angle=35)
    f.piece("Glissiere_Lueur", lambda bm: bm_boite(
        bm, (-0.0018, -0.1860, 0.0820), (0.0018, -0.0820, 0.0835)),
            "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="ouvert", lueur_style="barre")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="pointu", z_top_av=0.0762)
    _chien_et_detente(f, style="crochet")
    _crosse_rare(f, style_ecusson="chevron", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0725))
    return f.livrer(objs, {"corps": (186, 56, 66), "crosse": (74, 70, 76), "detail": (192, 198, 208), "lueur": (255, 62, 94)})


# =================================================================== 7) PULSE (Hyper-Sport Aéro Active)
def build_pulse():
    f = ForgeRare("Pulse", "Pulse")
    f.mat_ceramique("Primary", (220, 224, 232), (246, 250, 255), (172, 178, 190), rug0=0.36, rug1=0.44, metal=0.14)
    f.mat_metal_brosse("Trim", (92, 98, 110), (112, 118, 132), (160, 168, 184), (62, 66, 76), metal=0.82, rug0=0.34, rug1=0.42)
    f.mat_metal_brosse("Dark", (76, 80, 88), (90, 94, 104), (128, 134, 146), (52, 56, 64), metal=0.72, rug0=0.43, rug1=0.51)
    f.mat_grip_motif("Grip", (74, 80, 90), (116, 124, 138), (48, 52, 62), motif="hexa")
    f.mats_cartouches()
    f.mat_lueur((142, 255, 44))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0760), (0.0445, 0.0620),
              (0.0520, 0.0510), (0.0520, 0.0390), (0.0470, 0.0260), (0.0380, 0.0160), (0.0205, 0.0060),
              (0.0080, 0.0102), (-0.0490, 0.0102), (-0.0545, 0.0155), (-0.0550, 0.0400)]
    p_ext = [(-0.0480, 0.0120), (-0.0555, -0.0060), (-0.0485, -0.0245), (-0.0340, -0.0290),
             (-0.0045, -0.0285), (0.0100, -0.0220), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0465, -0.0055), (-0.0410, -0.0195), (-0.0310, -0.0230),
             (-0.0060, -0.0225), (0.0065, -0.0170), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0004, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0675, DEMI_M + 0.0012, ZM_BAS, ZM_HAUT + 0.0005, 0.0032, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon hyper-sport caréné avec diffuseur graphite + frein compétition
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0032, 0.0034),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0032, 0.0034),
        sec8(-0.1250, DEMI_M + 0.0008, 0.0415, 0.0754, 0.0036, 0.0034),
        sec8(-0.2080, DEMI_M + 0.0008, 0.0435, 0.0762, 0.0036, 0.0034),
        sec8(-0.2280, 0.0096, 0.0465, 0.0752, 0.0034, 0.0034),
        sec8(Y_BOUCHE, 0.0080, 0.0510, 0.0728, 0.0032, 0.0034),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.0004, segs=1, angle=32)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.044, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
        bm_boite(bm, (-0.016, -0.2245, 0.0570), (0.016, -0.2155, 0.0635)),
    ), idx=1)
    f.piece("Diffuseur_Bas", lambda bm: bm_boite(
        bm, (-0.0084, -0.2220, 0.0410), (0.0084, -0.1280, 0.0465)),
            "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M, z_haut=0.0754)

    # ÉCOPES AÉRO ACTIVES SUPERCAR (Corps_Mobile_G/D) : blanc alpin + persiennes graphite + bande Volt-Lime
    aero_pts = [
        (-0.0700, 0.0725), (-0.1940, 0.0725), (-0.1980, 0.0640),
        (-0.1860, 0.0535), (-0.1140, 0.0535), (-0.0720, 0.0580),
    ]
    aero_trim = [
        (-0.0760, 0.0600), (-0.1860, 0.0565), (-0.1840, 0.0540), (-0.0780, 0.0575),
    ]
    aero_lueur = [
        (-0.0800, 0.0672), (-0.1880, 0.0652), (-0.1880, 0.0616), (-0.0800, 0.0636),
    ]
    _aile_mobile_paire(f, aero_pts, 0.0100, 0.0146, pts_trim=aero_trim, x_trim_out=0.0158,
                       pts_lueur=aero_lueur, x_lueur_in=0.0142, x_lueur_out=0.0156,
                       mat_corps="Primary", mat_trim="Trim")

    # GLISSIÈRE DRS ACTIVE CINÉTIQUE : aileron divisé graphite + barre télémétrie Volt-Lime
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0082, 0.0760, 0.0828, 0.0014, 0.0024),
        sec8(-0.1880, 0.0080, 0.0760, 0.0824, 0.0014, 0.0024),
        sec8(-0.1950, 0.0064, 0.0760, 0.0802, 0.0012, 0.0020),
    ]), "Corps_Glissiere", ["Trim"], biseau=0.0003, segs=1, angle=32)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0036, sx * 0.0080))
        f.piece("Glissiere_Coque", lambda bm, a=a, b=b: bm_boite(
            bm, (a, -0.1860, 0.0792), (b, -0.0780, 0.0830)),
                "Corps_Glissiere", ["Primary"], biseau=0.0002, segs=1, angle=35)
    f.piece("Glissiere_Lueur", lambda bm: bm_boite(
        bm, (-0.0020, -0.1860, 0.0818), (0.0020, -0.0800, 0.0833)),
            "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="hex", lueur_style="double")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="carre", z_top_av=0.0762)
    _chien_et_detente(f, style="droit")
    _crosse_rare(f, style_ecusson="bande", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0112, -0.1300, 0.0725))
    return f.livrer(objs, {"corps": (220, 224, 232), "crosse": (74, 80, 90), "detail": (92, 98, 110), "lueur": (142, 255, 44)})


# =================================================================== 8) ECLIPSE (Croissant Céleste Couronne)
def build_eclipse():
    f = ForgeRare("Eclipse", "Eclipse")
    f.mat_metal_brosse("Primary", (84, 82, 108), (104, 102, 132), (156, 152, 192), (58, 56, 78), metal=0.84, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Trim", (216, 154, 140), (238, 178, 164), (254, 214, 204), (154, 98, 86), metal=0.92, rug0=0.30, rug1=0.38)
    f.mat_metal_brosse("Dark", (74, 72, 90), (88, 86, 108), (126, 124, 152), (50, 48, 64), metal=0.74, rug0=0.42, rug1=0.50)
    f.mat_grip_motif("Grip", (68, 66, 94), (108, 106, 144), (44, 42, 66), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((255, 92, 214))

    profil = [(-0.0545, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0765), (0.0445, 0.0625),
              (0.0518, 0.0510), (0.0518, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0540, 0.0155), (-0.0545, 0.0405)]
    # Pontet croissant céleste
    p_ext = [(-0.0470, 0.0120), (-0.0560, -0.0085), (-0.0455, -0.0260), (-0.0315, -0.0290),
             (-0.0040, -0.0280), (0.0110, -0.0210), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0468, -0.0075), (-0.0392, -0.0200), (-0.0298, -0.0228),
             (-0.0055, -0.0220), (0.0072, -0.0165), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0004, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0675, DEMI_M + 0.0012, ZM_BAS, ZM_HAUT + 0.0005, 0.0032, CT_M + 0.0004),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon céleste élancé + bague couronne or-rose
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0036),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0036),
        sec8(-0.1280, DEMI_M + 0.0005, 0.0430, 0.0754, 0.0038, 0.0036),
        sec8(-0.2050, DEMI_M + 0.0003, 0.0460, 0.0762, 0.0036, 0.0034),
        sec8(Y_BOUCHE, 0.0074, 0.0520, 0.0728, 0.0032, 0.0034),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.0004, segs=1, angle=32)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.042, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
    ), idx=1)
    # Couronne or-rose de bouche (percée dans l'axe du canon)
    cour = f.piece("Couronne_Bouche", lambda bm: bm_loft(bm, [
        sec8(-0.2110, 0.0100, 0.0475, 0.0758, 0.0036, 0.0036),
        sec8(-0.2260, 0.0094, 0.0498, 0.0748, 0.0036, 0.0036),
    ]), "Corps_Canon", ["Trim"], biseau=0.0003, segs=1, angle=34)
    f.couper(cour, lambda bm: bm_cyl(bm, 0.0048, Y_BOUCHE - 0.004, -0.200, (0.0, ZB), seg=12, axe="Y"))
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M, z_haut=0.0754)

    # CROISSANTS CÉLESTES CINÉTIQUES (Corps_Mobile_G/D) : courbe lunaire + cornes or-rose + halo magenta
    crois_pts = [
        (-0.0700, 0.0728), (-0.1940, 0.0715), (-0.2020, 0.0630),
        (-0.1720, 0.0535), (-0.1320, 0.0575), (-0.0940, 0.0540), (-0.0700, 0.0635),
    ]
    crois_trim = [
        (-0.0740, 0.0645), (-0.0960, 0.0558), (-0.1320, 0.0594), (-0.1700, 0.0555),
        (-0.1980, 0.0635), (-0.1940, 0.0665), (-0.1700, 0.0592), (-0.1320, 0.0628),
        (-0.0960, 0.0594), (-0.0760, 0.0672),
    ]
    crois_lueur = [
        (-0.0840, 0.0695), (-0.1320, 0.0652), (-0.1840, 0.0685),
        (-0.1840, 0.0712), (-0.1320, 0.0680), (-0.0840, 0.0718),
    ]
    _aile_mobile_paire(f, crois_pts, 0.0098, 0.0142, pts_trim=crois_trim, x_trim_out=0.0154,
                       pts_lueur=crois_lueur, x_lueur_in=0.0138, x_lueur_out=0.0150,
                       mat_corps="Primary", mat_trim="Trim")

    # GLISSIÈRE COURONNE CÉLESTE CINÉTIQUE : arches or-rose + bande couronne magenta
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0078, 0.0760, 0.0828, 0.0014, 0.0028),
        sec8(-0.1860, 0.0074, 0.0760, 0.0822, 0.0014, 0.0028),
        sec8(-0.1960, 0.0054, 0.0760, 0.0794, 0.0012, 0.0020),
    ]), "Corps_Glissiere", ["Primary"], biseau=0.0003, segs=1, angle=32)
    for yb in (-0.098, -0.138, -0.176):
        f.piece("Glissiere_Arche", lambda bm, yb=yb: bm_boite(
            bm, (-0.0082, yb - 0.0050, 0.0792), (0.0082, yb + 0.0050, 0.0835)),
                "Corps_Glissiere", ["Trim"], biseau=0.00025, segs=1, angle=35)
    f.piece("Glissiere_Lueur", lambda bm: bm_boite(
        bm, (-0.0020, -0.1860, 0.0820), (0.0020, -0.0800, 0.0835)),
            "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="ouvert", lueur_style="diamant")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="pointu", z_top_av=0.0762)
    _chien_et_detente(f, style="crochet")
    _crosse_rare(f, style_ecusson="bouclier", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0728))
    return f.livrer(objs, {"corps": (84, 82, 108), "crosse": (68, 66, 94), "detail": (216, 154, 140), "lueur": (255, 92, 214)})


# =================================================================== 9) ZENITH (Compétition Prestige Carbone & Or)
def build_zenith():
    f = ForgeRare("Zenith", "Zenith")
    f.mat_metal_brosse("Primary", (76, 80, 92), (94, 98, 114), (148, 156, 174), (50, 54, 64), metal=0.80, rug0=0.35, rug1=0.43)
    f.mat_metal_brosse("Trim", (228, 186, 88), (248, 208, 108), (255, 234, 162), (168, 126, 46), metal=0.94, rug0=0.28, rug1=0.36)
    f.mat_metal_brosse("Dark", (68, 70, 78), (82, 84, 94), (118, 122, 136), (46, 48, 56), metal=0.72, rug0=0.43, rug1=0.51)
    f.mat_grip_motif("Grip", (66, 68, 78), (116, 118, 134), (44, 46, 54), motif="hexa")
    f.mats_cartouches()
    f.mat_lueur((255, 204, 46))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0260, 0.0765), (0.0448, 0.0620),
              (0.0522, 0.0510), (0.0522, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0490, 0.0102), (-0.0545, 0.0155), (-0.0550, 0.0405)]
    # Pontet compétition angulaire à nez plat
    p_ext = [(-0.0475, 0.0120), (-0.0540, -0.0020), (-0.0525, -0.0225), (-0.0385, -0.0290),
             (-0.0050, -0.0290), (0.0105, -0.0235), (0.0190, -0.0060), (0.0190, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0462, -0.0015), (-0.0448, -0.0180), (-0.0350, -0.0230),
             (-0.0065, -0.0230), (0.0068, -0.0180), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0006, ZM_BAS - 0.0004, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0675, DEMI_M + 0.0014, ZM_BAS, ZM_HAUT + 0.0006, 0.0032, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon lourd de compétition double-étage + évents latéraux + poids inférieur or + bouche dorée percée
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0032, 0.0032),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0032, 0.0032),
        sec8(-0.1240, DEMI_M + 0.0009, 0.0410, 0.0756, 0.0034, 0.0032),
        sec8(-0.2120, DEMI_M + 0.0006, 0.0432, 0.0762, 0.0034, 0.0032),
        sec8(-0.2280, 0.0094, 0.0465, 0.0750, 0.0032, 0.0032),
        sec8(Y_BOUCHE, 0.0078, 0.0505, 0.0728, 0.0030, 0.0032),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00035, segs=1, angle=32)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.044, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
        bm_boite(bm, (-0.016, -0.2205, 0.0575), (0.016, -0.2135, 0.0635)),
        bm_boite(bm, (-0.016, -0.2085, 0.0575), (0.016, -0.2015, 0.0635)),
    ), idx=1)
    # Stabilisateur inférieur Or Solaire
    f.piece("Poids_Bas", lambda bm: bm_loft(bm, [
        sec8(-0.1260, 0.0086, 0.0372, 0.0435, 0.0026, 0.0018),
        sec8(-0.2100, 0.0082, 0.0392, 0.0450, 0.0026, 0.0018),
        sec8(-0.2240, 0.0062, 0.0438, 0.0480, 0.0020, 0.0014),
    ]), "Corps_Canon", ["Trim"], lisse=False)
    # Bague de bouche dorée (percée dans l'axe du canon)
    bague = f.piece("Bague_Bouche", lambda bm: bm_loft(bm, [
        sec8(-0.2240, 0.0098, 0.0468, 0.0752, 0.0032, 0.0032),
        sec8(Y_BOUCHE + 0.0010, 0.0086, 0.0498, 0.0734, 0.0030, 0.0032),
    ]), "Corps_Canon", ["Trim"], lisse=False)
    f.couper(bague, lambda bm: bm_cyl(bm, 0.0048, Y_BOUCHE - 0.004, -0.218, (0.0, ZB), seg=12, axe="Y"))
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M, z_haut=0.0754)

    # AILERONS PRISMATIQUES EN FLÈCHE « ZENITH » (Corps_Mobile_G/D) : carbone + chevron or + lueur ambre
    zen_pts = [
        (-0.0700, 0.0730), (-0.1880, 0.0730), (-0.2000, 0.0645),
        (-0.1820, 0.0532), (-0.1180, 0.0532), (-0.0700, 0.0600),
    ]
    zen_trim = [
        (-0.0740, 0.0615), (-0.1190, 0.0548), (-0.1810, 0.0548), (-0.1950, 0.0635),
        (-0.1900, 0.0662), (-0.1780, 0.0580), (-0.1200, 0.0580), (-0.0760, 0.0645),
    ]
    zen_lueur = [
        (-0.0800, 0.0686), (-0.1840, 0.0672), (-0.1890, 0.0640),
        (-0.1840, 0.0624), (-0.0800, 0.0646),
    ]
    _aile_mobile_paire(f, zen_pts, 0.0098, 0.0144, pts_trim=zen_trim, x_trim_out=0.0156,
                       pts_lueur=zen_lueur, x_lueur_in=0.0140, x_lueur_out=0.0153,
                       mat_corps="Primary", mat_trim="Trim")

    # GLISSIÈRE COMPÉTITION CINÉTIQUE : capot carbone + 3 crans dorés + barre ambre centrale
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0080, 0.0760, 0.0830, 0.0014, 0.0026),
        sec8(-0.1860, 0.0078, 0.0760, 0.0826, 0.0014, 0.0026),
        sec8(-0.1960, 0.0058, 0.0760, 0.0796, 0.0012, 0.0020),
    ]), "Corps_Glissiere", ["Primary"], lisse=False)
    for yb in (-0.094, -0.132, -0.170):
        f.piece("Glissiere_Cran", lambda bm, yb=yb: bm_boite(
            bm, (-0.0084, yb - 0.0048, 0.0794), (0.0084, yb + 0.0048, 0.0838)),
                "Corps_Glissiere", ["Trim"], lisse=False)
    f.piece("Glissiere_Lueur", lambda bm: bm_boite(
        bm, (-0.0021, -0.1860, 0.0820), (0.0021, -0.0790, 0.0836)),
            "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="hex", lueur_style="diamant")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="pointu", z_top_av=0.0762)
    _chien_et_detente(f, style="losange")
    _crosse_rare(f, style_ecusson="chevron", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0728))
    return f.livrer(objs, {"corps": (76, 80, 92), "crosse": (66, 68, 78), "detail": (228, 186, 88), "lueur": (255, 204, 46)})


# =================================================================== 10) VORTEX (Réacteur Turbine Platine & Émeraude)
def build_vortex():
    f = ForgeRare("Vortex", "Vortex")
    f.mat_metal_brosse("Primary", (126, 144, 146), (148, 168, 170), (196, 214, 216), (82, 98, 102), metal=0.86, rug0=0.32, rug1=0.40)
    f.mat_metal_brosse("Trim", (66, 94, 92), (84, 118, 114), (126, 168, 162), (44, 66, 66), metal=0.82, rug0=0.36, rug1=0.44)
    f.mat_metal_brosse("Dark", (68, 76, 78), (82, 90, 94), (118, 128, 134), (46, 52, 56), metal=0.74, rug0=0.42, rug1=0.50)
    f.mat_grip_motif("Grip", (62, 74, 74), (104, 122, 120), (42, 50, 52), motif="stries")
    f.mats_cartouches()
    f.mat_lueur((34, 248, 138))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0762), (0.0445, 0.0622),
              (0.0518, 0.0510), (0.0518, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0542, 0.0155), (-0.0550, 0.0405)]
    # Pontet turbine profilé incliné vers l'avant
    p_ext = [(-0.0470, 0.0120), (-0.0570, -0.0105), (-0.0445, -0.0265), (-0.0305, -0.0290),
             (-0.0040, -0.0285), (0.0110, -0.0215), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0475, -0.0095), (-0.0388, -0.0205), (-0.0292, -0.0228),
             (-0.0055, -0.0225), (0.0072, -0.0168), (0.0130, -0.0045), (0.0130, 0.0140)]
    _carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)

    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0004, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0675, DEMI_M + 0.0012, ZM_BAS, ZM_HAUT + 0.0005, 0.0032, CT_M),
    ]), "Corps_Carcasse", ["Trim"], biseau=0.00035, segs=1, angle=32)

    # Canon réacteur fuselé + fentes de frein de bouche + quille turbine + ailettes refroidissement avant
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1280, DEMI_M + 0.0006, 0.0422, 0.0754, 0.0036, 0.0034),
        sec8(-0.2060, DEMI_M + 0.0004, 0.0450, 0.0762, 0.0036, 0.0034),
        sec8(-0.2260, 0.0090, 0.0480, 0.0748, 0.0034, 0.0034),
        sec8(Y_BOUCHE, 0.0076, 0.0518, 0.0728, 0.0032, 0.0034),
    ]), "Corps_Canon", ["Primary", "Dark"], biseau=0.00035, segs=1, angle=32)
    f.couper(canon, lambda bm: (
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.044, (0.0, ZB), seg=12, axe="Y"),
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045),
        bm_boite(bm, (-0.016, -0.2235, 0.0568), (0.016, -0.2145, 0.0638)),
    ), idx=1)
    # Quille de stabilisation inférieure + ailettes turbine latérales avant
    f.piece("Quille_Bas", lambda bm: bm_loft(bm, [
        sec8(-0.1260, 0.0078, 0.0378, 0.0442, 0.0024, 0.0018),
        sec8(-0.1980, 0.0072, 0.0405, 0.0462, 0.0024, 0.0018),
        sec8(-0.2220, 0.0048, 0.0458, 0.0495, 0.0018, 0.0014),
    ]), "Corps_Canon", ["Trim"], biseau=0.00025, segs=1, angle=35)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0082, sx * 0.0108))
        for yk in (-0.204, -0.214):
            f.piece("Turbine_Ailette", lambda bm, a=a, b=b, yk=yk: bm_boite(
                bm, (a, yk - 0.0024, 0.0510), (b, yk + 0.0024, 0.0695)),
                    "Corps_Canon", ["Trim"], lisse=False)
    _noyau_canon_lumineux(f, y0=-0.074, y1=-0.194, w_flanc=DEMI_M, z_haut=0.0754)

    # DÉFLECTEURS TURBINE CINÉTIQUES « VORTEX » (Corps_Mobile_G/D) : aile inversée platine + persiennes sarcelle + lame émeraude
    vor_pts = [
        (-0.0720, 0.0725), (-0.1960, 0.0715), (-0.1980, 0.0620),
        (-0.1740, 0.0525), (-0.0980, 0.0545), (-0.0680, 0.0645),
    ]
    vor_trim = [
        (-0.0800, 0.0668), (-0.1220, 0.0568), (-0.1300, 0.0568), (-0.0880, 0.0668),
    ]
    vor_lueur = [
        (-0.0840, 0.0694), (-0.1880, 0.0660), (-0.1860, 0.0626), (-0.0820, 0.0660),
    ]
    _aile_mobile_paire(f, vor_pts, 0.0098, 0.0144, pts_trim=vor_trim, x_trim_out=0.0156,
                       pts_lueur=vor_lueur, x_lueur_in=0.0140, x_lueur_out=0.0154,
                       mat_corps="Primary", mat_trim="Trim")

    # GLISSIÈRE RÉACTEUR CINÉTIQUE : carénage sarcelle + 2 écopes latérales platine + cœur émeraude
    f.piece("Glissiere_Corps", lambda bm: bm_loft(bm, [
        sec8(-0.0740, 0.0080, 0.0760, 0.0828, 0.0014, 0.0024),
        sec8(-0.1860, 0.0078, 0.0760, 0.0822, 0.0014, 0.0024),
        sec8(-0.1960, 0.0056, 0.0760, 0.0796, 0.0012, 0.0018),
    ]), "Corps_Glissiere", ["Trim"], biseau=0.00025, segs=1, angle=34)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0038, sx * 0.0080))
        f.piece("Glissiere_Ecope", lambda bm, a=a, b=b: bm_boite(
            bm, (a, -0.1840, 0.0790), (b, -0.0780, 0.0830)),
                "Corps_Glissiere", ["Primary"], lisse=False)
    f.piece("Glissiere_Lueur", lambda bm: bm_boite(
        bm, (-0.0022, -0.1860, 0.0818), (0.0022, -0.0790, 0.0834)),
            "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    f.construire_barillet(style="ouvert", lueur_style="double")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="carre", z_top_av=0.0762)
    _chien_et_detente(f, style="crochet")
    _crosse_rare(f, style_ecusson="bouclier", style_pommeau="octogone")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0725))
    return f.livrer(objs, {"corps": (126, 144, 146), "crosse": (62, 74, 74), "detail": (66, 94, 92), "lueur": (34, 248, 138)})


# =================================================================== EXÉCUTION
BUILDERS = {
    "Valkyrie": build_valkyrie,
    "Tempest": build_tempest,
    "Phantom": build_phantom,
    "Inferno": build_inferno,
    "Chronos": build_chronos,
    "Ronin": build_ronin,
    "Pulse": build_pulse,
    "Eclipse": build_eclipse,
    "Zenith": build_zenith,
    "Vortex": build_vortex,
}

if __name__ == "__main__":
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sel = ",".join(extra) if extra else os.environ.get("LOT_SKINS", "").strip()
    noms = [s.strip() for s in sel.split(",") if s.strip()] if sel else list(BUILDERS.keys())
    echecs = []
    for nom in noms:
        print(f"\n==================== BUILD TIER 3 RARE : {nom} ====================")
        try:
            err = BUILDERS[nom]()
            if err:
                echecs.append((nom, err))
        except Exception as exc:
            import traceback
            traceback.print_exc()
            echecs.append((nom, [str(exc)]))
    print("\n==================== RÉSUMÉ LOT RARE TIER 3 ====================")
    print(f"Traités : {len(noms)} | Échecs : {len(echecs)}")
    for nom, err in echecs:
        print(f"  ÉCHEC {nom} : {err}")
    if echecs:
        sys.exit(1)
