"""
SIX SHOTS — Lot complet de 10 Sheriffs ÉPIQUES (Tier 4 Violet — Réacteur Cinétique & Noyau Rotatif, 2026-12-15).
Skins : Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova, Frostwyrm.

Chaque arme Épique possède :
  - Une silhouette sculptée complexe distincte (carcasse, pontet, canon multi-étage, bouche percée, barillet, crosse)
  - 2 ailes/boucliers latéraux cinétiques (Corps_Mobile_G/D + Corps_Mobile_Lueur_G/D) sur charnières AxeMobile_G/D
  - 1 glissière fendue / double-rail cinétique (Corps_Glissiere + Corps_Glissiere_Lueur) encadrant le réacteur
  - 1 noyau gyroscopique / cristal rotatif en continu (Corps_Noyau + Corps_Noyau_Lueur) centré sur AxeNoyau
  - 6 ensembles Néon réactifs teintés + 6 cartouches individuelles + visée ADS 3-points parfaitement dégagée.

Usage headless (GPU OptiX) :
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P build_lot_epic_tier4.py
Optionnel : -- Astral Obsidian  (ou env LOT_SKINS="Astral,Obsidian")
"""
import os
import sys
import math
import bpy
from mathutils import Vector

sys.path.insert(0, r"C:\Users\User\Documents\SixShots\blender\skins_rare")
sys.path.insert(0, r"C:\Users\User\Documents\SixShots\blender\skins_epic")

import build_lot_rare_tier3 as LR
import forge_epic_v1 as FE
from forge_epic_v1 import (
    ForgeEpic, AXE_NOYAU_DEFAUT,
    ZB, ZC, YC, R_CYL, CY0, CY1, Y_BOUCHE, TOP, STRAP, FEN_BAS, DEMI, CHANF,
    ZM_BAS, ZM_HAUT, DEMI_M, CT_M, AXE_CHIEN, AXE_DET, VISEE_Z, Z_POINTS,
    bm_prisme, bm_loft, bm_boite, bm_cyl, bm_vis_hex, sec8, octogone, trig,
)


# =================================================================== AIDES TIER 4 PARTAGÉES
def _glissiere_fendue(f, style="rails", mat_base="Primary", mat_trim="Trim", y0=-0.0720, y1=-0.1940):
    """Glissière supérieure cinétique FENDUE autour du noyau rotatif (Y=-0.128, X in [-0.0055, +0.0055]).
    Deux rails latéraux + ponts avant/arrière + lueurs latérales : laisse le noyau 100 % visible et libre !"""
    for sx in (1, -1):
        a, b = sorted((sx * 0.0056, sx * 0.0092))
        f.piece("Glissiere_Rail", lambda bm, a=a, b=b: bm_boite(
            bm, (a, y1 + 0.006, 0.0758), (b, y0, 0.0828)),
                "Corps_Glissiere", [mat_base], lisse=False)
        al, bl = sorted((sx * 0.0064, sx * 0.0086))
        f.piece("Glissiere_Rail_Lueur", lambda bm, a=al, b=bl: bm_boite(
            bm, (a, y1 + 0.012, 0.0822), (b, y0 - 0.004, 0.0836)),
                "Corps_Glissiere_Lueur", ["Lueur"], lisse=False)

    # Ponts d'extrémité avant et arrière (hors zone du noyau -0.144..-0.112)
    f.piece("Glissiere_Pont_AR", lambda bm: bm_boite(
        bm, (-0.0088, -0.1040, 0.0762), (0.0088, y0, 0.0834)),
            "Corps_Glissiere", [mat_trim], lisse=False)
    f.piece("Glissiere_Pont_AV", lambda bm: bm_loft(bm, [
        sec8(-0.1520, 0.0088, 0.0760, 0.0834, 0.0014, 0.0022),
        sec8(y1 + 0.008, 0.0080, 0.0760, 0.0824, 0.0014, 0.0022),
        sec8(y1, 0.0058, 0.0760, 0.0796, 0.0012, 0.0018),
    ]), "Corps_Glissiere", [mat_trim], lisse=False)

    if style == "arches":
        # 2 arceaux fins en bordure de chambre
        for yb in (-0.1060, -0.1500):
            f.piece("Glissiere_Arche", lambda bm, yb=yb: bm_boite(
                bm, (-0.0096, yb - 0.0032, 0.0785), (0.0096, yb + 0.0032, 0.0842)),
                    "Corps_Glissiere", [mat_trim], lisse=False)
    elif style == "cretes":
        # Crêtes latérales inclinées sur les 2 rails
        for sx in (1, -1):
            a, b = sorted((sx * 0.0064, sx * 0.0096))
            for yb in (-0.088, -0.166):
                f.piece("Glissiere_Crete", lambda bm, a=a, b=b, yb=yb: bm_boite(
                    bm, (a, yb - 0.0065, 0.0824), (b, yb + 0.0065, 0.0850)),
                        "Corps_Glissiere", [mat_trim], lisse=False)
    elif style == "lame":
        # Ailerons arrière biseautés de glissière
        for sx in (1, -1):
            a, b = sorted((sx * 0.0074, sx * 0.0102))
            f.piece("Glissiere_Aileron", lambda bm, a=a, b=b: bm_prisme(
                bm, [(-0.074, 0.078), (-0.104, 0.078), (-0.098, 0.0852), (-0.074, 0.0846)], a, b),
                    "Corps_Glissiere", [mat_trim], lisse=False)


def _noyau_chambre_lueur(f, y0=-0.074, y1=-0.192, w_flanc=DEMI_M, z_haut=0.0752):
    """Lit lumineux sous le noyau rotatif + rails néon latéraux révélés quand les ailes s'ouvrent."""
    f.piece("Chambre_Lit_Lueur", lambda bm: bm_boite(
        bm, (-0.0036, -0.1480, z_haut - 0.0014), (0.0036, -0.1080, z_haut + 0.0005)),
            "Corps_Lueur", ["Lueur"], lisse=False)
    for sx in (1, -1):
        a, b = sorted((sx * (w_flanc - 0.0010), sx * (w_flanc + 0.0004)))
        f.piece("Noyau_Flanc_Lueur", lambda bm, a=a, b=b: bm_boite(
            bm, (a, y1 + 0.008, 0.0582), (b, y0 - 0.006, 0.0644)),
                "Corps_Lueur", ["Lueur"], lisse=False)


def _canon_base(f, sections, coupes_extra=None, biseau=0.00035):
    canon = f.piece("Manchon", lambda bm: bm_loft(bm, sections),
                    "Corps_Canon", ["Primary", "Dark"], biseau=biseau, segs=1, angle=32)
    def _cut(bm):
        bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.044, (0.0, ZB), seg=12, axe="Y")
        bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0022, (0.0, ZB), seg=12, axe="Y", r2=0.0045)
        if coupes_extra:
            coupes_extra(bm)
    f.couper(canon, _cut, idx=1)
    return canon


def _collier_std(f, mat="Trim"):
    f.piece("Collier", lambda bm: bm_loft(bm, [
        sec8(-0.0525, DEMI + 0.0006, ZM_BAS - 0.0004, TOP - 0.0004, 0.0036, CHANF),
        sec8(-0.0675, DEMI_M + 0.0014, ZM_BAS, ZM_HAUT + 0.0005, 0.0032, CT_M),
    ]), "Corps_Carcasse", [mat], biseau=0.0003, segs=1, angle=34)


def _bague_bouche_percee(f, y0, y1, w0, w1, zb0, zt0, zb1, zt1, mat="Trim"):
    bague = f.piece("Bague_Bouche", lambda bm: bm_loft(bm, [
        sec8(y0, w0, zb0, zt0, 0.0032, 0.0032),
        sec8(y1, w1, zb1, zt1, 0.0030, 0.0032),
    ]), "Corps_Canon", [mat], lisse=False)
    f.couper(bague, lambda bm: bm_cyl(bm, 0.0048, Y_BOUCHE - 0.004, y0 + 0.008, (0.0, ZB), seg=12, axe="Y"))
    return bague


# =================================================================== 1) ASTRAL (Observatoire Stellaire)
def build_astral():
    f = ForgeEpic("Astral", "Astral")
    f.mat_metal_brosse("Primary", (62, 68, 114), (78, 86, 140), (128, 138, 198), (38, 42, 78), metal=0.84, rug0=0.32, rug1=0.40)
    f.mat_metal_brosse("Trim", (226, 190, 96), (246, 212, 118), (255, 236, 174), (166, 132, 52), metal=0.94, rug0=0.28, rug1=0.36)
    f.mat_metal_brosse("Dark", (56, 58, 82), (70, 72, 100), (104, 108, 146), (38, 40, 58), metal=0.74, rug0=0.42, rug1=0.50)
    f.mat_grip_motif("Grip", (50, 54, 92), (92, 98, 148), (32, 34, 62), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((74, 232, 255))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0258, 0.0765), (0.0448, 0.0625),
              (0.0520, 0.0510), (0.0520, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0542, 0.0155), (-0.0550, 0.0405)]
    p_ext = [(-0.0470, 0.0120), (-0.0565, -0.0085), (-0.0460, -0.0265), (-0.0310, -0.0292),
             (-0.0040, -0.0282), (0.0112, -0.0210), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0472, -0.0075), (-0.0394, -0.0202), (-0.0294, -0.0230),
             (-0.0055, -0.0222), (0.0074, -0.0165), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1280, DEMI_M + 0.0005, 0.0425, 0.0754, 0.0036, 0.0034),
        sec8(-0.2080, DEMI_M + 0.0003, 0.0452, 0.0762, 0.0036, 0.0034),
        sec8(Y_BOUCHE, 0.0076, 0.0518, 0.0728, 0.0032, 0.0034),
    ])
    _bague_bouche_percee(f, -0.2140, -0.2280, 0.0102, 0.0094, 0.0472, 0.0756, 0.0496, 0.0744)
    _noyau_chambre_lueur(f)

    # Ailes astrolabe courbes + arc or stellaire + faisceau cyan
    pts = [(-0.0700, 0.0732), (-0.1940, 0.0720), (-0.2040, 0.0630),
           (-0.1740, 0.0525), (-0.1320, 0.0568), (-0.0920, 0.0532), (-0.0690, 0.0635)]
    trm = [(-0.0740, 0.0642), (-0.0940, 0.0550), (-0.1320, 0.0588), (-0.1720, 0.0546),
           (-0.1990, 0.0632), (-0.1950, 0.0662), (-0.1720, 0.0582), (-0.1320, 0.0622),
           (-0.0940, 0.0586), (-0.0760, 0.0672)]
    lue = [(-0.0820, 0.0694), (-0.1320, 0.0648), (-0.1860, 0.0684),
           (-0.1860, 0.0712), (-0.1320, 0.0678), (-0.0820, 0.0718)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0144, pts_trim=trm, x_trim_out=0.0156,
                          pts_lueur=lue, x_lueur_in=0.0140, x_lueur_out=0.0153, biseau=0.00025)

    _glissiere_fendue(f, style="arches", mat_base="Primary", mat_trim="Trim")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="anneau", mat_cadre="Trim")

    f.construire_barillet(style="ouvert", lueur_style="diamant")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="pointu", z_top_av=0.0762)
    LR._chien_et_detente(f, style="crochet")
    LR._crosse_rare(f, style_ecusson="losange", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0730), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (62, 68, 114), "crosse": (50, 54, 92), "detail": (226, 190, 96), "lueur": (74, 232, 255)})


# =================================================================== 2) OBSIDIAN (Forge Volcanique Runique)
def build_obsidian():
    f = ForgeEpic("Obsidian", "Obsidian")
    f.mat_metal_brosse("Primary", (62, 60, 68), (76, 74, 84), (118, 114, 128), (40, 38, 46), metal=0.78, rug0=0.38, rug1=0.46)
    f.mat_metal_brosse("Trim", (174, 96, 62), (198, 114, 76), (236, 152, 108), (114, 58, 36), metal=0.88, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Dark", (54, 52, 58), (66, 64, 72), (96, 94, 104), (36, 34, 40), metal=0.72, rug0=0.45, rug1=0.53)
    f.mat_grip_motif("Grip", (54, 50, 56), (96, 88, 94), (34, 30, 36), motif="hexa")
    f.mats_cartouches()
    f.mat_lueur((255, 86, 24))

    profil = [(-0.0555, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0762), (0.0445, 0.0620),
              (0.0522, 0.0510), (0.0522, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0490, 0.0102), (-0.0548, 0.0155), (-0.0555, 0.0405)]
    p_ext = [(-0.0475, 0.0120), (-0.0545, -0.0030), (-0.0520, -0.0235), (-0.0365, -0.0292),
             (-0.0050, -0.0290), (0.0105, -0.0230), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0465, -0.0025), (-0.0442, -0.0185), (-0.0335, -0.0230),
             (-0.0065, -0.0228), (0.0068, -0.0178), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0030, 0.0030),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0030, 0.0030),
        sec8(-0.1240, DEMI_M + 0.0010, 0.0405, 0.0756, 0.0032, 0.0030),
        sec8(-0.2140, DEMI_M + 0.0008, 0.0428, 0.0762, 0.0032, 0.0030),
        sec8(Y_BOUCHE, 0.0082, 0.0495, 0.0730, 0.0028, 0.0030),
    ], coupes_extra=lambda bm: (
        bm_boite(bm, (-0.016, -0.2230, 0.0565), (0.016, -0.2145, 0.0638)),
        bm_boite(bm, (-0.016, -0.2095, 0.0565), (0.016, -0.2015, 0.0638)),
    ))
    # Quille basaltique cuivrée
    f.piece("Quille_Basalte", lambda bm: bm_loft(bm, [
        sec8(-0.1260, 0.0084, 0.0368, 0.0432, 0.0024, 0.0018),
        sec8(-0.2080, 0.0078, 0.0388, 0.0448, 0.0024, 0.0018),
        sec8(-0.2260, 0.0052, 0.0445, 0.0485, 0.0018, 0.0014),
    ]), "Corps_Canon", ["Trim"], lisse=False)
    _noyau_chambre_lueur(f)

    # Ailes volcaniques acérées en dent de scie + veine magma
    pts = [(-0.0700, 0.0730), (-0.1940, 0.0725), (-0.2060, 0.0620),
           (-0.1800, 0.0518), (-0.1450, 0.0558), (-0.1180, 0.0515), (-0.0700, 0.0605)]
    trm = [(-0.0760, 0.0612), (-0.1180, 0.0532), (-0.1450, 0.0574), (-0.1800, 0.0534),
           (-0.2010, 0.0622), (-0.1950, 0.0652), (-0.1780, 0.0568), (-0.1450, 0.0605),
           (-0.1180, 0.0568), (-0.0780, 0.0642)]
    lue = [(-0.0820, 0.0682), (-0.1860, 0.0662), (-0.1920, 0.0630), (-0.0820, 0.0646)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0146, pts_trim=trm, x_trim_out=0.0158,
                          pts_lueur=lue, x_lueur_in=0.0142, x_lueur_out=0.0155, biseau=0.0)

    _glissiere_fendue(f, style="cretes", mat_base="Primary", mat_trim="Trim")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="prisme", mat_cadre="Trim")

    f.construire_barillet(style="ouvert", lueur_style="double")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="carre", z_top_av=0.0762)
    LR._chien_et_detente(f, style="droit")
    LR._crosse_rare(f, style_ecusson="chevron", style_pommeau="octogone")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0728), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (62, 60, 68), "crosse": (54, 50, 56), "detail": (174, 96, 62), "lueur": (255, 86, 24)})


# =================================================================== 3) SERAPH (Ailes Angéliques Prestige)
def build_seraph():
    f = ForgeEpic("Seraph", "Seraph")
    f.mat_ceramique("Primary", (228, 224, 214), (250, 246, 238), (182, 176, 162), rug0=0.34, rug1=0.42, metal=0.14)
    f.mat_metal_brosse("Trim", (234, 206, 134), (252, 226, 158), (255, 244, 204), (176, 146, 78), metal=0.94, rug0=0.27, rug1=0.35)
    f.mat_metal_brosse("Dark", (84, 90, 108), (100, 106, 126), (144, 152, 178), (56, 60, 74), metal=0.76, rug0=0.40, rug1=0.48)
    f.mat_grip_motif("Grip", (54, 68, 108), (94, 114, 168), (34, 44, 74), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((255, 224, 96))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0258, 0.0768), (0.0450, 0.0628),
              (0.0520, 0.0510), (0.0520, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0542, 0.0155), (-0.0550, 0.0405)]
    p_ext = [(-0.0470, 0.0120), (-0.0555, -0.0075), (-0.0450, -0.0260), (-0.0300, -0.0292),
             (-0.0040, -0.0282), (0.0110, -0.0210), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0468, -0.0068), (-0.0388, -0.0200), (-0.0288, -0.0228),
             (-0.0055, -0.0222), (0.0072, -0.0165), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0036, 0.0036),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0036, 0.0036),
        sec8(-0.1280, DEMI_M + 0.0006, 0.0422, 0.0754, 0.0038, 0.0036),
        sec8(-0.2080, DEMI_M + 0.0004, 0.0455, 0.0762, 0.0038, 0.0034),
        sec8(Y_BOUCHE, 0.0076, 0.0520, 0.0728, 0.0032, 0.0034),
    ])
    _bague_bouche_percee(f, -0.2180, Y_BOUCHE + 0.0010, 0.0100, 0.0086, 0.0472, 0.0754, 0.0504, 0.0736)
    _noyau_chambre_lueur(f)

    # Ailes empennage angélique (double plume sculptée) + bordure or blanc + rayon or céleste
    pts = [(-0.0680, 0.0732), (-0.1980, 0.0722), (-0.2060, 0.0640),
           (-0.1840, 0.0540), (-0.1480, 0.0575), (-0.1300, 0.0525), (-0.0880, 0.0555), (-0.0680, 0.0640)]
    trm = [(-0.0720, 0.0648), (-0.0900, 0.0572), (-0.1300, 0.0545), (-0.1480, 0.0592),
           (-0.1820, 0.0558), (-0.2010, 0.0642), (-0.1960, 0.0672), (-0.1800, 0.0594),
           (-0.1480, 0.0626), (-0.1300, 0.0582), (-0.0920, 0.0608), (-0.0750, 0.0675)]
    lue = [(-0.0820, 0.0696), (-0.1900, 0.0684), (-0.1900, 0.0652), (-0.0820, 0.0664)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0144, pts_trim=trm, x_trim_out=0.0156,
                          pts_lueur=lue, x_lueur_in=0.0140, x_lueur_out=0.0153, biseau=0.0002)

    _glissiere_fendue(f, style="lame", mat_base="Primary", mat_trim="Trim")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="prisme", mat_cadre="Trim")

    f.construire_barillet(style="ouvert", lueur_style="diamant")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="aile", z_top_av=0.0762)
    LR._chien_et_detente(f, style="losange")
    LR._crosse_rare(f, style_ecusson="bouclier", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0730), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (228, 224, 214), "crosse": (54, 68, 108), "detail": (234, 206, 134), "lueur": (255, 224, 96), "matCorps": "SmoothPlastic"})


# =================================================================== 4) SPECTER (Furtif Spectral Stealth)
def build_specter():
    f = ForgeEpic("Specter", "Specter")
    f.mat_metal_brosse("Primary", (72, 82, 86), (88, 100, 106), (132, 148, 156), (46, 54, 58), metal=0.84, rug0=0.34, rug1=0.42)
    f.mat_metal_brosse("Trim", (156, 170, 174), (178, 194, 198), (222, 236, 240), (108, 120, 126), metal=0.90, rug0=0.30, rug1=0.38)
    f.mat_metal_brosse("Dark", (56, 62, 66), (68, 76, 80), (100, 112, 118), (38, 42, 46), metal=0.74, rug0=0.44, rug1=0.52)
    f.mat_grip_motif("Grip", (54, 60, 64), (94, 104, 110), (34, 38, 42), motif="carbone")
    f.mats_cartouches()
    f.mat_lueur((44, 255, 198))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0760), (0.0445, 0.0620),
              (0.0520, 0.0510), (0.0520, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0490, 0.0102), (-0.0545, 0.0155), (-0.0550, 0.0405)]
    p_ext = [(-0.0475, 0.0120), (-0.0565, -0.0090), (-0.0450, -0.0265), (-0.0305, -0.0290),
             (-0.0040, -0.0285), (0.0110, -0.0215), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0472, -0.0082), (-0.0388, -0.0205), (-0.0292, -0.0228),
             (-0.0055, -0.0225), (0.0072, -0.0168), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    # Canon furtif facetté stealth (lignes cassées en diamant)
    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0038, 0.0038),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0038, 0.0038),
        sec8(-0.1280, DEMI_M + 0.0008, 0.0418, 0.0756, 0.0042, 0.0038),
        sec8(-0.2120, DEMI_M + 0.0005, 0.0445, 0.0762, 0.0040, 0.0036),
        sec8(Y_BOUCHE, 0.0074, 0.0512, 0.0728, 0.0034, 0.0034),
    ], coupes_extra=lambda bm: bm_boite(bm, (-0.016, -0.2235, 0.0570), (0.016, -0.2145, 0.0635)))
    _noyau_chambre_lueur(f)

    # Ailes lames furtives inversées stealth + fente émeraude spectrale
    pts = [(-0.0720, 0.0728), (-0.1980, 0.0718), (-0.2050, 0.0628),
           (-0.1780, 0.0528), (-0.0920, 0.0550), (-0.0680, 0.0650)]
    trm = [(-0.0780, 0.0600), (-0.1840, 0.0562), (-0.1820, 0.0536), (-0.0800, 0.0574)]
    lue = [(-0.0840, 0.0686), (-0.1900, 0.0656), (-0.1880, 0.0624), (-0.0820, 0.0654)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0144, pts_trim=trm, x_trim_out=0.0156,
                          pts_lueur=lue, x_lueur_in=0.0140, x_lueur_out=0.0153, biseau=0.00025)

    _glissiere_fendue(f, style="lame", mat_base="Primary", mat_trim="Trim")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="talisman", mat_cadre="Trim")

    f.construire_barillet(style="standard", lueur_style="barre")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="pointu", z_top_av=0.0762)
    LR._chien_et_detente(f, style="droit")
    LR._crosse_rare(f, style_ecusson="bande", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0728), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (72, 82, 86), "crosse": (54, 60, 64), "detail": (156, 170, 174), "lueur": (44, 255, 198)})


# =================================================================== 5) PLASMA (Accélérateur Cyber-Plasma)
def build_plasma():
    f = ForgeEpic("Plasma", "Plasma")
    f.mat_ceramique("Primary", (214, 218, 230), (242, 246, 255), (168, 174, 192), rug0=0.35, rug1=0.43, metal=0.14)
    f.mat_metal_brosse("Trim", (82, 86, 108), (100, 106, 132), (148, 156, 188), (54, 58, 76), metal=0.84, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Dark", (68, 72, 86), (82, 86, 104), (118, 124, 148), (46, 48, 60), metal=0.74, rug0=0.42, rug1=0.50)
    f.mat_grip_motif("Grip", (64, 66, 84), (104, 108, 136), (42, 44, 58), motif="hexa")
    f.mats_cartouches()
    f.mat_lueur((192, 68, 255))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0760), (0.0445, 0.0620),
              (0.0520, 0.0510), (0.0520, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0490, 0.0102), (-0.0545, 0.0155), (-0.0550, 0.0405)]
    p_ext = [(-0.0480, 0.0120), (-0.0550, -0.0050), (-0.0490, -0.0245), (-0.0345, -0.0290),
             (-0.0045, -0.0285), (0.0105, -0.0220), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0465, -0.0045), (-0.0415, -0.0195), (-0.0315, -0.0230),
             (-0.0060, -0.0225), (0.0065, -0.0172), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    # Canon accélérateur magnétique + rails inférieurs graphite
    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0032, 0.0032),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0032, 0.0032),
        sec8(-0.1240, DEMI_M + 0.0008, 0.0415, 0.0756, 0.0034, 0.0032),
        sec8(-0.2140, DEMI_M + 0.0006, 0.0435, 0.0762, 0.0034, 0.0032),
        sec8(Y_BOUCHE, 0.0080, 0.0505, 0.0728, 0.0030, 0.0032),
    ], coupes_extra=lambda bm: (
        bm_boite(bm, (-0.016, -0.2245, 0.0570), (0.016, -0.2155, 0.0635)),
    ))
    f.piece("Rail_Plasma_Bas", lambda bm: bm_boite(
        bm, (-0.0082, -0.2220, 0.0398), (0.0082, -0.1260, 0.0455)),
            "Corps_Canon", ["Trim"], lisse=False)
    for sx in (1, -1):
        a, b = sorted((sx * 0.0084, sx * 0.0110))
        for yb in (-0.204, -0.214):
            f.piece("Bobine_Avant", lambda bm, a=a, b=b, yb=yb: bm_boite(
                bm, (a, yb - 0.0025, 0.0505), (b, yb + 0.0025, 0.0695)),
                    "Corps_Canon", ["Trim"], lisse=False)
    _noyau_chambre_lueur(f)

    # Ailes accélératrices blanches + nervures graphite + double barre plasma violet
    pts = [(-0.0700, 0.0726), (-0.1940, 0.0726), (-0.1980, 0.0635),
           (-0.1840, 0.0532), (-0.1100, 0.0532), (-0.0720, 0.0585)]
    trm = [(-0.0780, 0.0592), (-0.1840, 0.0562), (-0.1820, 0.0538), (-0.0800, 0.0568)]
    lue = [(-0.0800, 0.0680), (-0.1880, 0.0666), (-0.1880, 0.0628), (-0.0800, 0.0642)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0146, pts_trim=trm, x_trim_out=0.0158,
                          pts_lueur=lue, x_lueur_in=0.0142, x_lueur_out=0.0155, biseau=0.00025)

    _glissiere_fendue(f, style="arches", mat_base="Trim", mat_trim="Primary")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="bobine", mat_cadre="Trim")

    f.construire_barillet(style="hex", lueur_style="double")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="carre", z_top_av=0.0762)
    LR._chien_et_detente(f, style="droit")
    LR._crosse_rare(f, style_ecusson="bande", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0726), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (214, 218, 230), "crosse": (64, 66, 84), "detail": (82, 86, 108), "lueur": (192, 68, 255), "matCorps": "SmoothPlastic"})


# =================================================================== 6) KITSUNE (Masque Impérial Néon)
def build_kitsune():
    f = ForgeEpic("Kitsune", "Kitsune")
    f.mat_ceramique("Primary", (236, 232, 228), (254, 250, 246), (190, 184, 180), rug0=0.33, rug1=0.41, metal=0.10)
    f.mat_ceramique("Trim", (204, 48, 66), (232, 64, 82), (144, 26, 40), rug0=0.32, rug1=0.40, metal=0.18)
    f.mat_metal_brosse("Dark", (76, 68, 72), (90, 82, 88), (132, 122, 130), (50, 44, 48), metal=0.78, rug0=0.40, rug1=0.48)
    f.mat_grip_motif("Grip", (72, 46, 54), (118, 76, 88), (46, 28, 34), motif="stries")
    f.mats_cartouches()
    f.mat_lueur((255, 58, 126))

    profil = [(-0.0545, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0258, 0.0768), (0.0448, 0.0625),
              (0.0518, 0.0510), (0.0518, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0540, 0.0155), (-0.0545, 0.0405)]
    p_ext = [(-0.0470, 0.0120), (-0.0560, -0.0080), (-0.0455, -0.0260), (-0.0310, -0.0290),
             (-0.0040, -0.0280), (0.0110, -0.0210), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0468, -0.0072), (-0.0390, -0.0200), (-0.0294, -0.0228),
             (-0.0055, -0.0220), (0.0072, -0.0165), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0036, 0.0036),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0036, 0.0036),
        sec8(-0.1280, DEMI_M + 0.0005, 0.0428, 0.0754, 0.0038, 0.0036),
        sec8(-0.2060, DEMI_M + 0.0003, 0.0458, 0.0762, 0.0036, 0.0034),
        sec8(Y_BOUCHE, 0.0074, 0.0522, 0.0728, 0.0032, 0.0034),
    ])
    _bague_bouche_percee(f, -0.2120, -0.2260, 0.0100, 0.0092, 0.0475, 0.0756, 0.0498, 0.0746)
    _noyau_chambre_lueur(f)

    # Ailes en éventail impérial courbé (porcelaine + laque vermillon + lueur rose-rouge)
    pts = [(-0.0700, 0.0730), (-0.1940, 0.0715), (-0.2040, 0.0622),
           (-0.1720, 0.0532), (-0.1320, 0.0575), (-0.0920, 0.0536), (-0.0680, 0.0642)]
    trm = [(-0.0750, 0.0650), (-0.0950, 0.0560), (-0.1320, 0.0596), (-0.1700, 0.0554),
           (-0.1980, 0.0630), (-0.1940, 0.0660), (-0.1700, 0.0592), (-0.1320, 0.0630),
           (-0.0950, 0.0596), (-0.0770, 0.0678)]
    lue = [(-0.0840, 0.0694), (-0.1320, 0.0654), (-0.1840, 0.0684),
           (-0.1840, 0.0712), (-0.1320, 0.0682), (-0.0840, 0.0718)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0144, pts_trim=trm, x_trim_out=0.0156,
                          pts_lueur=lue, x_lueur_in=0.0140, x_lueur_out=0.0152, biseau=0.0002)

    _glissiere_fendue(f, style="lame", mat_base="Primary", mat_trim="Trim")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="talisman", mat_cadre="Trim")

    f.construire_barillet(style="ouvert", lueur_style="diamant")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="aile", z_top_av=0.0762)
    LR._chien_et_detente(f, style="crochet")
    LR._crosse_rare(f, style_ecusson="losange", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0728), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (236, 232, 228), "crosse": (72, 46, 54), "detail": (204, 48, 66), "lueur": (255, 58, 126), "matCorps": "SmoothPlastic"})


# =================================================================== 7) KRAKEN (Abysses Biopunk)
def build_kraken():
    f = ForgeEpic("Kraken", "Kraken")
    f.mat_metal_brosse("Primary", (62, 98, 106), (78, 120, 130), (124, 174, 186), (38, 64, 70), metal=0.84, rug0=0.34, rug1=0.42)
    f.mat_metal_brosse("Trim", (184, 140, 86), (206, 160, 104), (242, 202, 146), (124, 90, 48), metal=0.90, rug0=0.32, rug1=0.40)
    f.mat_metal_brosse("Dark", (52, 68, 72), (64, 84, 88), (96, 122, 128), (34, 46, 48), metal=0.74, rug0=0.44, rug1=0.52)
    f.mat_grip_motif("Grip", (48, 66, 70), (86, 114, 120), (30, 44, 46), motif="hexa")
    f.mats_cartouches()
    f.mat_lueur((24, 240, 224))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0255, 0.0762), (0.0445, 0.0622),
              (0.0518, 0.0510), (0.0518, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0542, 0.0155), (-0.0550, 0.0405)]
    p_ext = [(-0.0470, 0.0120), (-0.0570, -0.0100), (-0.0448, -0.0265), (-0.0305, -0.0290),
             (-0.0040, -0.0285), (0.0110, -0.0215), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0475, -0.0092), (-0.0388, -0.0205), (-0.0292, -0.0228),
             (-0.0055, -0.0225), (0.0072, -0.0168), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1280, DEMI_M + 0.0007, 0.0418, 0.0754, 0.0036, 0.0034),
        sec8(-0.2080, DEMI_M + 0.0005, 0.0445, 0.0762, 0.0036, 0.0034),
        sec8(Y_BOUCHE, 0.0078, 0.0512, 0.0728, 0.0032, 0.0034),
    ], coupes_extra=lambda bm: bm_boite(bm, (-0.016, -0.2230, 0.0568), (0.016, -0.2145, 0.0635)))
    f.piece("Quille_Abysse", lambda bm: bm_loft(bm, [
        sec8(-0.1260, 0.0080, 0.0375, 0.0438, 0.0024, 0.0018),
        sec8(-0.2020, 0.0074, 0.0402, 0.0458, 0.0024, 0.0018),
        sec8(-0.2240, 0.0050, 0.0452, 0.0492, 0.0018, 0.0014),
    ]), "Corps_Canon", ["Trim"], lisse=False)
    _noyau_chambre_lueur(f)

    # Ailes nageoires crantées + nerfs bronze patiné + lueur turquoise abyssal
    pts = [(-0.0700, 0.0728), (-0.1940, 0.0718), (-0.2020, 0.0622),
           (-0.1760, 0.0522), (-0.1380, 0.0560), (-0.1040, 0.0525), (-0.0690, 0.0625)]
    trm = [(-0.0780, 0.0665), (-0.1180, 0.0565), (-0.1260, 0.0565), (-0.0860, 0.0665)]
    lue = [(-0.0840, 0.0690), (-0.1880, 0.0658), (-0.1860, 0.0626), (-0.0820, 0.0658)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0144, pts_trim=trm, x_trim_out=0.0156,
                          pts_lueur=lue, x_lueur_in=0.0140, x_lueur_out=0.0153, biseau=0.0002)

    _glissiere_fendue(f, style="cretes", mat_base="Primary", mat_trim="Trim")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="bobine", mat_cadre="Trim")

    f.construire_barillet(style="ouvert", lueur_style="double")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="carre", z_top_av=0.0762)
    LR._chien_et_detente(f, style="crochet")
    LR._crosse_rare(f, style_ecusson="bouclier", style_pommeau="octogone")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0726), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (62, 98, 106), "crosse": (48, 66, 70), "detail": (184, 140, 86), "lueur": (24, 240, 224)})


# =================================================================== 8) TITAN (Exosquelette Industriel Lourd)
def build_titan():
    f = ForgeEpic("Titan", "Titan")
    f.mat_metal_brosse("Primary", (84, 86, 92), (102, 104, 112), (148, 152, 162), (56, 58, 64), metal=0.82, rug0=0.36, rug1=0.44)
    f.mat_ceramique("Trim", (224, 164, 46), (244, 186, 66), (170, 118, 26), rug0=0.34, rug1=0.42, metal=0.22)
    f.mat_metal_brosse("Dark", (62, 64, 68), (74, 76, 82), (106, 110, 118), (42, 44, 48), metal=0.74, rug0=0.44, rug1=0.52)
    f.mat_grip_motif("Grip", (58, 60, 66), (98, 102, 110), (38, 40, 44), motif="stries")
    f.mats_cartouches()
    f.mat_lueur((255, 174, 28))

    profil = [(-0.0555, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0258, 0.0762), (0.0445, 0.0620),
              (0.0522, 0.0510), (0.0522, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0490, 0.0102), (-0.0548, 0.0155), (-0.0555, 0.0405)]
    p_ext = [(-0.0475, 0.0120), (-0.0542, -0.0020), (-0.0525, -0.0230), (-0.0380, -0.0292),
             (-0.0050, -0.0290), (0.0105, -0.0235), (0.0190, -0.0060), (0.0190, 0.0120)]
    p_int = [(-0.0415, 0.0140), (-0.0462, -0.0015), (-0.0448, -0.0180), (-0.0345, -0.0230),
             (-0.0065, -0.0230), (0.0068, -0.0180), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    # Canon blindé massif + double évent frein de bouche + bloc inférieur tungstène-jaune
    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0028, 0.0028),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0028, 0.0028),
        sec8(-0.1220, DEMI_M + 0.0011, 0.0402, 0.0756, 0.0030, 0.0028),
        sec8(-0.2140, DEMI_M + 0.0009, 0.0420, 0.0762, 0.0030, 0.0028),
        sec8(Y_BOUCHE, 0.0086, 0.0492, 0.0732, 0.0026, 0.0028),
    ], coupes_extra=lambda bm: (
        bm_boite(bm, (-0.016, -0.2235, 0.0565), (0.016, -0.2145, 0.0638)),
        bm_boite(bm, (-0.016, -0.2095, 0.0565), (0.016, -0.2015, 0.0638)),
    ))
    f.piece("Bloc_Titan_Bas", lambda bm: bm_loft(bm, [
        sec8(-0.1240, 0.0088, 0.0364, 0.0428, 0.0024, 0.0016),
        sec8(-0.2120, 0.0084, 0.0384, 0.0445, 0.0024, 0.0016),
        sec8(-0.2250, 0.0064, 0.0432, 0.0480, 0.0018, 0.0014),
    ]), "Corps_Canon", ["Trim"], lisse=False)
    _noyau_chambre_lueur(f)

    # Ailes boucliers lourds blindés + bande de sécurité jaune + réacteur ambre
    pts = [(-0.0700, 0.0730), (-0.1940, 0.0730), (-0.1990, 0.0628),
           (-0.1860, 0.0522), (-0.1120, 0.0522), (-0.0700, 0.0585)]
    trm = [(-0.0760, 0.0598), (-0.1140, 0.0540), (-0.1840, 0.0540), (-0.1940, 0.0620),
           (-0.1890, 0.0648), (-0.1800, 0.0574), (-0.1140, 0.0574), (-0.0780, 0.0628)]
    lue = [(-0.0800, 0.0686), (-0.1860, 0.0672), (-0.1860, 0.0634), (-0.0800, 0.0648)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0148, pts_trim=trm, x_trim_out=0.0160,
                          pts_lueur=lue, x_lueur_in=0.0144, x_lueur_out=0.0156, biseau=0.0)

    _glissiere_fendue(f, style="arches", mat_base="Primary", mat_trim="Trim")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="bobine", mat_cadre="Trim")

    f.construire_barillet(style="hex", lueur_style="barre")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="carre", z_top_av=0.0762)
    LR._chien_et_detente(f, style="droit")
    LR._crosse_rare(f, style_ecusson="chevron", style_pommeau="octogone")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0728), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (84, 86, 92), "crosse": (58, 60, 66), "detail": (224, 164, 46), "lueur": (255, 174, 28)})


# =================================================================== 9) NOVA (Supernova Chromatique)
def build_nova():
    f = ForgeEpic("Nova", "Nova")
    f.mat_metal_brosse("Primary", (102, 70, 148), (126, 88, 178), (182, 138, 232), (64, 42, 98), metal=0.86, rug0=0.31, rug1=0.39)
    f.mat_metal_brosse("Trim", (206, 212, 224), (228, 234, 246), (252, 254, 255), (146, 152, 166), metal=0.93, rug0=0.28, rug1=0.36)
    f.mat_metal_brosse("Dark", (68, 56, 92), (82, 68, 112), (120, 102, 158), (44, 36, 62), metal=0.76, rug0=0.42, rug1=0.50)
    f.mat_grip_motif("Grip", (58, 48, 86), (98, 84, 140), (36, 30, 56), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((255, 72, 232))

    profil = [(-0.0545, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0258, 0.0765), (0.0448, 0.0625),
              (0.0518, 0.0510), (0.0518, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0540, 0.0155), (-0.0545, 0.0405)]
    p_ext = [(-0.0470, 0.0120), (-0.0560, -0.0085), (-0.0455, -0.0260), (-0.0310, -0.0290),
             (-0.0040, -0.0282), (0.0110, -0.0210), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0468, -0.0075), (-0.0390, -0.0200), (-0.0294, -0.0228),
             (-0.0055, -0.0220), (0.0072, -0.0165), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1280, DEMI_M + 0.0006, 0.0422, 0.0754, 0.0036, 0.0034),
        sec8(-0.2080, DEMI_M + 0.0004, 0.0452, 0.0762, 0.0036, 0.0034),
        sec8(Y_BOUCHE, 0.0076, 0.0518, 0.0728, 0.0032, 0.0034),
    ])
    _bague_bouche_percee(f, -0.2140, -0.2280, 0.0100, 0.0092, 0.0472, 0.0754, 0.0496, 0.0744)
    _noyau_chambre_lueur(f)

    # Ailes rayons fendus + arête platine + éclair magenta nova
    pts = [(-0.0700, 0.0730), (-0.1940, 0.0722), (-0.2050, 0.0635),
           (-0.1800, 0.0532), (-0.1160, 0.0532), (-0.0700, 0.0605)]
    trm = [(-0.0750, 0.0618), (-0.1180, 0.0550), (-0.1780, 0.0550), (-0.1990, 0.0635),
           (-0.1940, 0.0664), (-0.1760, 0.0584), (-0.1180, 0.0584), (-0.0770, 0.0648)]
    lue = [(-0.0820, 0.0692), (-0.1880, 0.0672), (-0.1920, 0.0638), (-0.0820, 0.0656)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0144, pts_trim=trm, x_trim_out=0.0156,
                          pts_lueur=lue, x_lueur_in=0.0140, x_lueur_out=0.0153, biseau=0.00025)

    _glissiere_fendue(f, style="lame", mat_base="Primary", mat_trim="Trim")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="anneau", mat_cadre="Trim")

    f.construire_barillet(style="ouvert", lueur_style="diamant")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="pointu", z_top_av=0.0762)
    LR._chien_et_detente(f, style="losange")
    LR._crosse_rare(f, style_ecusson="chevron", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0728), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (102, 70, 148), "crosse": (58, 48, 86), "detail": (206, 212, 224), "lueur": (255, 72, 232)})


# =================================================================== 10) FROSTWYRM (Givre Draconique)
def build_frostwyrm():
    f = ForgeEpic("Frostwyrm", "Frostwyrm")
    f.mat_metal_brosse("Primary", (166, 194, 218), (192, 220, 242), (236, 248, 255), (112, 138, 166), metal=0.86, rug0=0.30, rug1=0.38)
    f.mat_metal_brosse("Trim", (64, 98, 152), (82, 122, 184), (132, 174, 232), (40, 64, 108), metal=0.84, rug0=0.33, rug1=0.41)
    f.mat_metal_brosse("Dark", (56, 70, 92), (70, 86, 112), (104, 126, 160), (36, 46, 64), metal=0.76, rug0=0.42, rug1=0.50)
    f.mat_grip_motif("Grip", (50, 68, 96), (92, 120, 162), (32, 44, 66), motif="losange")
    f.mats_cartouches()
    f.mat_lueur((96, 198, 255))

    profil = [(-0.0550, TOP - 0.0010), (-0.0510, TOP), (0.0155, TOP), (0.0258, 0.0766), (0.0448, 0.0624),
              (0.0520, 0.0510), (0.0520, 0.0390), (0.0470, 0.0255), (0.0380, 0.0155), (0.0205, 0.0058),
              (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0542, 0.0155), (-0.0550, 0.0405)]
    p_ext = [(-0.0470, 0.0120), (-0.0570, -0.0095), (-0.0450, -0.0268), (-0.0300, -0.0292),
             (-0.0040, -0.0282), (0.0110, -0.0210), (0.0190, -0.0055), (0.0190, 0.0120)]
    p_int = [(-0.0410, 0.0140), (-0.0474, -0.0086), (-0.0388, -0.0205), (-0.0290, -0.0230),
             (-0.0055, -0.0222), (0.0072, -0.0165), (0.0130, -0.0045), (0.0130, 0.0140)]
    LR._carcasse_rare(f, profil, pontet_ext=p_ext, pontet_int=p_int)
    _collier_std(f)

    # Canon draconique givré + crocs inférieurs bleu polaire
    _canon_base(f, [
        sec8(-0.0665, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1060, DEMI_M, ZM_BAS, 0.0752, 0.0034, 0.0034),
        sec8(-0.1260, DEMI_M + 0.0008, 0.0415, 0.0755, 0.0036, 0.0034),
        sec8(-0.2100, DEMI_M + 0.0005, 0.0442, 0.0762, 0.0036, 0.0034),
        sec8(Y_BOUCHE, 0.0078, 0.0510, 0.0728, 0.0032, 0.0034),
    ], coupes_extra=lambda bm: bm_boite(bm, (-0.016, -0.2235, 0.0568), (0.016, -0.2145, 0.0635)))
    f.piece("Croc_Givre_Bas", lambda bm: bm_loft(bm, [
        sec8(-0.1280, 0.0078, 0.0368, 0.0435, 0.0024, 0.0018),
        sec8(-0.1980, 0.0070, 0.0398, 0.0455, 0.0022, 0.0016),
        sec8(-0.2240, 0.0046, 0.0455, 0.0492, 0.0016, 0.0012),
    ]), "Corps_Canon", ["Trim"], lisse=False)
    _noyau_chambre_lueur(f)

    # Ailes crocs draconiques de glace + crête bleu polaire + nerf cryo-glace
    pts = [(-0.0700, 0.0730), (-0.1960, 0.0722), (-0.2070, 0.0620),
           (-0.1800, 0.0518), (-0.1460, 0.0565), (-0.1140, 0.0522), (-0.0690, 0.0622)]
    trm = [(-0.0750, 0.0628), (-0.1140, 0.0540), (-0.1460, 0.0582), (-0.1780, 0.0538),
           (-0.2020, 0.0624), (-0.1960, 0.0654), (-0.1760, 0.0574), (-0.1460, 0.0616),
           (-0.1140, 0.0576), (-0.0770, 0.0658)]
    lue = [(-0.0820, 0.0688), (-0.1880, 0.0668), (-0.1930, 0.0634), (-0.0820, 0.0652)]
    LR._aile_mobile_paire(f, pts, 0.0098, 0.0144, pts_trim=trm, x_trim_out=0.0156,
                          pts_lueur=lue, x_lueur_in=0.0140, x_lueur_out=0.0153, biseau=0.0002)

    _glissiere_fendue(f, style="cretes", mat_base="Primary", mat_trim="Trim")
    f.ajouter_noyau_rotatif(AXE_NOYAU_DEFAUT, style="prisme", mat_cadre="Trim")

    f.construire_barillet(style="ouvert", lueur_style="double")
    f.ajouter_grue_et_cartouches()
    f.ajouter_mire_ads(style_hausse="aile", z_top_av=0.0762)
    LR._chien_et_detente(f, style="crochet")
    LR._crosse_rare(f, style_ecusson="bouclier", style_pommeau="biseau")

    objs = f.figer_et_marquer(axe_mobile=(0.0110, -0.1300, 0.0728), axe_noyau=AXE_NOYAU_DEFAUT)
    return f.livrer(objs, {"corps": (166, 194, 218), "crosse": (50, 68, 96), "detail": (64, 98, 152), "lueur": (96, 198, 255)})


# =================================================================== EXÉCUTION
BUILDERS = {
    "Astral": build_astral,
    "Obsidian": build_obsidian,
    "Seraph": build_seraph,
    "Specter": build_specter,
    "Plasma": build_plasma,
    "Kitsune": build_kitsune,
    "Kraken": build_kraken,
    "Titan": build_titan,
    "Nova": build_nova,
    "Frostwyrm": build_frostwyrm,
}

if __name__ == "__main__":
    extra = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sel = ",".join(extra) if extra else os.environ.get("LOT_SKINS", "").strip()
    noms = [s.strip() for s in sel.split(",") if s.strip()] if sel else list(BUILDERS.keys())
    echecs = []
    for nom in noms:
        print(f"\n==================== BUILD TIER 4 EPIC : {nom} ====================")
        try:
            err = BUILDERS[nom]()
            if err:
                echecs.append((nom, err))
        except Exception as exc:
            import traceback
            traceback.print_exc()
            echecs.append((nom, [str(exc)]))
    print("\n==================== RÉSUMÉ LOT EPIC TIER 4 ====================")
    print(f"Traités : {len(noms)} | Échecs : {len(echecs)}")
    for nom, err in echecs:
        print(f"  ÉCHEC {nom} : {err}")
    if echecs:
        sys.exit(1)
