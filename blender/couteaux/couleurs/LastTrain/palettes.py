# -*- coding: utf-8 -*-
"""LAST TRAIN (LastTrain) : la palette d'origine et les 4 couleurs, lues par peindre.py. Teintes en RVB 0..255 (rgb).
fonte = le châssis ; laiton = cheminée, cadres, rivets, bielle ; rouge = roues et pommeau ; *_u = arêtes polies, *_s = creux, *_m = métal."""
import math
import numpy as np
from commun_couleurs import rgb, doux

LAITON, LAITON_C = rgb(216, 160, 70), rgb(242, 204, 124)
BASE = dict(
    plat_d=rgb(138, 145, 158), plat_f=rgb(158, 165, 177), trempe=rgb(180, 186, 195), ame=rgb(92, 98, 111), poli=rgb(214, 219, 227), rail=rgb(214, 219, 227),
    vif=rgb(236, 239, 243), grave=rgb(62, 67, 78), numero=LAITON, numero_c=LAITON_C, numero_m=1.0, chaleur=rgb(88, 84, 88), lame=None,
    fonte=rgb(72, 82, 102), fonte_u=rgb(146, 156, 174), fonte_s=rgb(34, 34, 42), fonte_m=0.60, fonte_um=0.82, fonte_cm=0.65, rouille=rgb(92, 54, 36), chaud=rgb(150, 70, 44), chassis=None,
    laiton=LAITON, laiton_c=LAITON_C, laiton_s=rgb(106, 62, 24), laiton_t=rgb(176, 118, 52), fumee=rgb(74, 54, 40), laiton_m=0.90, laiton_um=1.0, laiton_fm=0.8, cuivres=None,
    rouge=rgb(142, 22, 12), rouge_u=rgb(184, 60, 38), rouge_s=rgb(52, 10, 10), eclat=rgb(72, 82, 102) * 1.1, roues=None,
    acier=rgb(186, 192, 201), acier_s=rgb(94, 92, 98), joint=rgb(52, 34, 34), suie=rgb(30, 28, 30),
    bois=rgb(88, 48, 30), bois_c=rgb(136, 82, 50), bois_s=rgb(42, 22, 16), foyer=rgb(204, 70, 16), metal_a_elle=False)


def flanc(N, a=0.70, b=0.90):
    """1 sur les faces tournées vers l'oeil (les côtés du châssis)"""
    return doux(np.abs(N[:, 0]), a, b)


def moyeu(P):
    """le chapeau du moyeu des roues (la bielle passe devant, plus près de l'oeil)"""
    return ((np.hypot(P[:, 1] + 0.625, P[:, 2] - 0.330) < 0.032) & (P[:, 0] > -0.157) & (P[:, 0] < -0.140)) * 1.0


def barreaux(P):
    """1 sur les barreaux du foyer (ils sont en retrait du bloc) : unis et d'une autre matière, le feu se lit entre eux"""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    return ((x > 0.084) & (x < 0.1172) & (y > -0.765) & (y < -0.495) & (z > -0.150) & (z < 0.10)) * 1.0


# ------------------------------------------------------------------ GOLDEN SPIKE : locomotive d'or gravée, ferrures noires
def or_grave(C, P, N, z):
    """résille gravée sur les flancs d'or (des losanges et leur point), usée par endroits"""
    y, h = P[:, 1], P[:, 2]
    pas = 0.052
    a, b = (y + h * 1.25) / pas, (y - h * 1.25) / pas
    d = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b))) * pas * 0.78
    pt = np.hypot(a - np.floor(a) - 0.5, b - np.floor(b) - 0.5) * pas
    k = (1 - barreaux(P)) * flanc(N) * (0.45 + 0.55 * doux(z["vol"](P, 20, 3, 301), 0.36, 0.56)) * doux(z["ao"], 0.35, 0.65)
    C.pose(0.85 * k * (1 - doux(d, 0.0012, 0.0030)), rgb(112, 68, 16), 0.6, 0.55)
    C.pose(0.90 * k * (1 - doux(pt, 0.0034, 0.0056)), rgb(255, 226, 140), 0.9, 0.38)
    C.pose(barreaux(P), rgb(104, 104, 114) * (0.80 + 0.45 * z["ar"])[:, None], 0.8, 0.44)            # barreaux d'acier bruni, comme la cheminée


def dos_dore(C, P, z):
    """l'or a coulé le long de la ligne de trempe et du fil : la lame reste en acier, ses bords sont dorés"""
    y, h = P[:, 1], P[:, 2]
    C.pose(0.95 * np.exp(-((h - z["zt"]) / 0.0060) ** 2) * (1 - z["bis"]), rgb(232, 178, 78), 1.0, 0.36)
    C.pose(z["bis"] * doux(h, z["F"] - 0.017, z["F"] - 0.011), rgb(240, 194, 98), 1.0, 0.34)


# ------------------------------------------------------------------ SNOWPLOW : émail blanc, orange de sécurité, neige
def neige(C, P, N, z, haut, prof=0.030):
    """une couche de neige posée sur un bord : elle descend en festons sous la ligne z = haut (z- est le haut de l'écran)"""
    y, h = P[:, 1], P[:, 2]
    f = haut + prof * (0.55 + 0.45 * np.sin(y * 74 + 1.7 * np.sin(y * 31 + P[:, 0] * 20)))
    t = 1 - doux(h, f - 0.003, f + 0.003)
    C.pose(0.75 * (1 - doux(h, f + 0.002, f + 0.016)), rgb(120, 160, 206), 0.0, 0.6)                 # son ombre bleue
    C.pose(t, rgb(250, 253, 255), 0.0, 0.62)
    C.pose(0.55 * t * doux(h, f - 0.013, f - 0.001), rgb(186, 212, 238), 0.0, 0.6)


def chassis_neige(C, P, N, z):
    # bandes de sécurité orange et bleu nuit, en biais, sur le longeron (le bas du châssis)
    y, h = P[:, 1], P[:, 2]
    b = doux(h, 0.196, 0.200) * flanc(N)
    a = ((y + h) / 0.115) % 1.0
    C.pose(b, rgb(28, 50, 96), 0.0, 0.46)
    C.pose(b * doux(a, 0.04, 0.08) * (1 - doux(a, 0.50, 0.54)), rgb(250, 128, 20), 0.0, 0.46)
    C.pose(0.55 * flanc(N) * (1 - doux(z["ao"], 0.35, 0.80)) * (1 - b), rgb(150, 184, 220), 0.0, 0.55)              # givre bleuté dans les creux
    C.pose(barreaux(P), rgb(58, 84, 128) * (0.80 + 0.45 * z["ar"])[:, None], 0.0, 0.46)              # barreaux bleu nuit : le feu bleu glace ressort


def cheminee_neige(C, P, N, z):
    c = P[:, 1] < -0.47
    k = C.c.copy(), C.m.copy(), C.r.copy()
    neige(C, P, N, z, -0.452, 0.034)                                                                   # un bonnet de neige sur la cheminée
    d = (P[:, 2] < -0.20) & c                                                                          # (la cheminée seulement, pas les cadres)
    C.c = np.where(d[:, None], C.c, k[0]); C.m = np.where(d, C.m, k[1]); C.r = np.where(d, C.r, k[2])


def lame_givre(C, P, z):
    """fleurs de givre sur le plat : des flocons à six branches, serrés près de la garde, plus rares vers la pointe ; dos et biseau restent polis"""
    y, h = P[:, 1], P[:, 2]
    g = np.random.default_rng(41)
    t = np.zeros(len(y), np.float32)
    mis = []
    for i in range(900):
        cy, cz = -0.86 - 1.02 * g.random() ** 1.35, g.uniform(-0.16, 0.26)
        R, a0 = (0.098, 0.066, 0.042)[min(2, i // 300)] * g.uniform(0.88, 1.10) * (1.08 - 0.25 * (-0.86 - cy)), g.random() * 6.28
        if any(math.hypot(cy - u, cz - v) < 0.98 * (R + q) for u, v, q in mis):          # les grands d'abord, jamais l'un sur l'autre
            continue
        if g.random() > 1.15 - 0.75 * (-0.86 - cy):                                       # plus rares vers la pointe
            continue
        mis.append((cy, cz, R))
        w = np.nonzero((np.abs(y - cy) < R) & (np.abs(h - cz) < R))[0]
        dy, dz = y[w] - cy, h[w] - cz
        r, a = np.hypot(dy, dz), (np.arctan2(dz, dy) + a0) % (math.pi / 3) - math.pi / 6
        u, v = r * np.cos(a), np.abs(r * np.sin(a))                                                    # le long d'une branche, et à côté
        b = 1 - doux(v, 0.0016, 0.0038)
        q = np.abs(((u - v * 0.9) / 0.017) % 1.0 - 0.5) * 0.017                                        # les barbes, à 45 degrés
        b = np.maximum(b, (1 - doux(q, 0.0010, 0.0026)) * (v < 0.42 * (R - u)) * (v < 0.30 * u + 0.004))
        t[w] = np.maximum(t[w], b * (1 - doux(r, 0.75 * R, R)))
    k = (1 - z["bis"]) * (1 - z["tete"]) * doux(z["dn"], 0.012, 0.020)
    C.pose(0.42 * k * doux(y, -1.75, -0.95), rgb(200, 220, 238), 0.95, 0.50)      # (métal gardé haut : le garde-fou des creux noirs vaut au-dessus de 0,86)
    C.pose(0.90 * k * t, rgb(246, 251, 255), 0.45, 0.50)


# ------------------------------------------------------------------ TURQUOISE : pierre veinée sertie d'argent
def pierre(C, P, N, z):
    v = z["vol"]
    n = v(P, 9, 4, 321)
    c = rgb(18, 142, 146) + (rgb(92, 214, 196) - rgb(18, 142, 146)) * doux(n, 0.34, 0.64)[:, None]
    C.pose((1 - 0.65 * z["u"]) * doux(z["ao"], 0.10, 0.45), c, 0.0, 0.42)
    # la matrice : un réseau de veines brunes, fines, avec quelques éclats de cuivre
    a = np.abs(v(P, 13, 3, 331) - 0.5) + 0.35 * np.abs(v(P, 34, 2, 341) - 0.5)
    b = np.abs(v(P, 21, 3, 351) - 0.5)
    k = np.maximum(1 - doux(a, 0.016, 0.036), 0.80 * (1 - doux(b, 0.005, 0.014)))
    C.pose(0.92 * k, rgb(62, 40, 32), 0.0, 0.55)
    C.pose(0.75 * k * doux(v(P, 60, 2, 361), 0.60, 0.70), rgb(206, 142, 72), 0.0, 0.45)
    C.pose(barreaux(P), rgb(196, 201, 211) * (0.72 + 0.45 * z["ar"])[:, None], 0.9, 0.40)            # barreaux d'argent


# ------------------------------------------------------------------ NIGHT OWL : émail violet à plumes, roues en yeux de hibou
def plumes(C, P, N, z):
    y, h = P[:, 1], P[:, 2]
    px, py = 0.074, 0.056
    k0 = np.floor(h / py)
    d, pl = np.full(len(y), 9.0), np.zeros(len(y))
    for i in (1, 0, -1):                                                              # rangées de plumes, bout rond vers le bas de l'écran ; celle du haut
        k = k0 - i                                                                    # couvre celle du dessous
        x = y / px + 0.5 * (k % 2)
        dx = (x - np.floor(x) - 0.5) / 0.52
        dy = (h / py - k - 0.55) / 1.05
        q = np.where(dy < 0, np.abs(dx), np.hypot(dx, dy))
        m = (d > 1) & (q <= 1) & (dy > -0.60)
        d, pl = np.where(m, q, d), np.where(m, np.abs(dx) + 9.0 * (dy > 0.62), pl)
    f = (1 - barreaux(P)) * flanc(N, 0.55, 0.80) * doux(z["ao"], 0.20, 0.55)
    C.pose(0.80 * f * (1 - doux(d, 0.30, 0.90)), rgb(70, 42, 138), 0.6, 0.55)
    C.pose(0.95 * f * doux(d, 0.72, 0.84) * (1 - doux(d, 0.95, 1.0)), rgb(186, 162, 246), 0.6, 0.44)
    C.pose(0.70 * f * (1 - doux(pl, 0.05, 0.11)), rgb(150, 122, 224), 0.6, 0.46)       # le rachis de la plume
    C.pose(barreaux(P), rgb(188, 192, 210) * (0.72 + 0.45 * z["ar"])[:, None], 0.9, 0.40)            # barreaux d'argent


def iris(C, P, N, z):
    r = np.hypot(P[:, 1] + 0.625, P[:, 2] - 0.330)
    an = np.arctan2(P[:, 2] - 0.330, P[:, 1] + 0.625)
    k = (P[:, 1] < 0) * 1.0                                                           # les roues, pas le pommeau
    C.pose(0.85 * k * doux(r, 0.085, 0.135), rgb(240, 116, 12) * np.ones((len(r), 1), np.float32), 0.0, 0.46)
    C.pose(0.35 * k * doux(z["bruit"](an * 9 + 40, r * 6, 371), 0.55, 0.75), rgb(255, 236, 130), 0.0, 0.46)
    C.pose(k * (1 - doux(r, 0.056, 0.062)), rgb(34, 22, 58), 0.0, 0.44)                # la pupille


def argent_nuit(C, P, N, z):
    C.pose(moyeu(P), rgb(104, 92, 140), 0.9, 0.40)


COULEURS = {
    "GoldenSpike": dict(BASE,
        rail=rgb(228, 176, 84), numero=rgb(226, 168, 66), chaleur=rgb(110, 92, 74), lame=dos_dore,
        fonte=rgb(222, 162, 58), fonte_u=rgb(255, 222, 138), fonte_s=rgb(112, 66, 18), rouille=rgb(150, 92, 30), chaud=rgb(196, 112, 40), chassis=or_grave,
        laiton=rgb(96, 98, 110), laiton_c=rgb(176, 180, 192), laiton_s=rgb(88, 86, 92), laiton_t=rgb(110, 112, 124), fumee=rgb(88, 84, 86),
        rouge=rgb(236, 222, 190), rouge_u=rgb(252, 246, 228), rouge_s=rgb(128, 98, 62), eclat=rgb(196, 160, 104), acier=rgb(120, 122, 134), acier_s=rgb(88, 86, 92), joint=rgb(60, 48, 36),
        bois=rgb(124, 70, 34), bois_c=rgb(178, 112, 60), bois_s=rgb(60, 32, 18), foyer=rgb(206, 132, 20)),
    "Snowplow": dict(BASE,
        plat_d=rgb(146, 156, 170), plat_f=rgb(164, 174, 188), numero=rgb(250, 128, 20), numero_c=rgb(255, 176, 90), numero_m=0.1, chaleur=rgb(150, 164, 180), lame=lame_givre,
        fonte=rgb(226, 234, 242), fonte_u=rgb(252, 254, 255), fonte_s=rgb(120, 146, 178), fonte_m=0.08, fonte_um=0.10, fonte_cm=0.10, rouille=rgb(176, 200, 224), chaud=rgb(120, 176, 220), chassis=chassis_neige,
        laiton=rgb(244, 108, 14), laiton_c=rgb(255, 164, 78), laiton_s=rgb(140, 48, 8), laiton_t=rgb(226, 92, 12), fumee=rgb(120, 62, 34), laiton_m=0.05, laiton_um=0.05, laiton_fm=0.05, cuivres=cheminee_neige,
        rouge=rgb(34, 84, 168), rouge_u=rgb(104, 158, 226), rouge_s=rgb(14, 34, 80), eclat=rgb(214, 226, 238), joint=rgb(24, 34, 58),
        bois=rgb(44, 74, 120), bois_c=rgb(82, 122, 176), bois_s=rgb(22, 36, 66), foyer=rgb(30, 130, 214), metal_a_elle=True),
    "Turquoise": dict(BASE,
        numero=rgb(40, 184, 174), numero_c=rgb(130, 232, 214), numero_m=0.1, chaleur=rgb(110, 120, 124),
        fonte=rgb(40, 172, 168), fonte_u=rgb(150, 236, 220), fonte_s=rgb(14, 62, 66), fonte_m=0.0, fonte_um=0.0, fonte_cm=0.0, rouille=rgb(92, 58, 40), chaud=rgb(30, 120, 116), chassis=pierre,
        laiton=rgb(206, 211, 220), laiton_c=rgb(240, 243, 247), laiton_s=rgb(92, 92, 100), laiton_t=rgb(168, 174, 184), fumee=rgb(100, 98, 102),
        rouge=rgb(236, 96, 72), rouge_u=rgb(255, 160, 134), rouge_s=rgb(110, 26, 22), eclat=rgb(255, 190, 166), joint=rgb(50, 40, 42),
        bois=rgb(70, 40, 30), bois_c=rgb(116, 72, 52), bois_s=rgb(34, 20, 16), foyer=rgb(36, 172, 52), metal_a_elle=True),
    "NightOwl": dict(BASE,
        plat_d=rgb(134, 136, 156), plat_f=rgb(155, 157, 177), trempe=rgb(186, 188, 202), ame=rgb(98, 90, 136), numero=rgb(250, 190, 40), numero_c=rgb(255, 230, 130), chaleur=rgb(88, 78, 110),
        fonte=rgb(98, 66, 178), fonte_u=rgb(190, 168, 246), fonte_s=rgb(38, 24, 78), rouille=rgb(120, 60, 150), chaud=rgb(180, 60, 150), chassis=plumes,
        laiton=rgb(198, 202, 218), laiton_c=rgb(238, 240, 248), laiton_s=rgb(92, 86, 118), laiton_t=rgb(158, 160, 186), fumee=rgb(94, 88, 110), cuivres=argent_nuit,
        rouge=rgb(255, 204, 36), rouge_u=rgb(255, 240, 150), rouge_s=rgb(130, 62, 10), eclat=rgb(255, 224, 120), roues=iris, acier_s=rgb(92, 88, 112), joint=rgb(44, 30, 60),
        bois=rgb(66, 44, 84), bois_c=rgb(112, 80, 138), bois_s=rgb(32, 20, 46), foyer=rgb(206, 40, 140)),
}


# ------------------------------------------------------------------ LUEURS
# reflet du feu sur les barreaux et le charbon (EmissiveTint de Corps_Chassis ; sa force suit la série, dans AnimsLastTrain)
TEINTES = {"base": (235, 96, 24), "GoldenSpike": (255, 168, 40), "Snowplow": (40, 150, 255), "Turquoise": (90, 255, 90), "NightOwl": (255, 50, 170)}
FEU = [(70, 16, 6), (124, 30, 10), (168, 46, 12), (204, 70, 16), (224, 98, 22), (235, 128, 34)]
REFLET = [0.0, 0.10, 0.20, 0.32, 0.42, 0.55]


def feu(nom):
    """les 6 couleurs du foyer telles que CouleursSkins les donnera en jeu (X.teinte, avec les repères d'ancres.py)"""
    if nom == "base":
        return FEU
    import teintes as Te
    from ancres import ANCRES
    from fiches import FICHES
    f = next(f for f in FICHES if f["base"] == "LastTrain" and f["cle"] == nom)
    return [Te.teinte(f, ANCRES["LastTrain"], c, False)[0] for c in FEU]


def lueur(nom, R, pose):
    s = pose.get("serie", 0)
    next(n for n in R.FEU.node_tree.nodes if n.type == "EMISSION").inputs[0].default_value = (*R.lin(feu(nom)[s]), 1)
    for o in R.OBJ["train"]:
        o["teinte_lueur"] = [v * REFLET[s] for v in R.lin(TEINTES[nom])] if o.name == "Corps_Chassis" else [0.0, 0.0, 0.0]


def emissif(nom):
    """pour le json : la teinte seulement ; la force est pilotée par la série"""
    return dict(pieces={"Corps_Chassis": dict(teinte=list(TEINTES[nom]))})


def vues(R):
    r, F = R.REPOS, (985, 695, 1155, 915)
    return {"taille_soleil": ("jeu", r, "soleil", R.T, 1), "taille_cargo": ("jeu", r, "cargo", R.T, 1), "taille_gridlock": ("jeu", dict(serie=5, R=70), "gridlock", R.T, 1),
            "gros_soleil": ("jeu", dict(serie=3), "soleil", R.G, 2), "gros_ombre": ("jeu", dict(serie=5), "ombre", R.G, 2),
            "foyer_0": ("jeu", r, "ombre", F, 3), "foyer_3": ("jeu", dict(serie=3), "ombre", F, 3), "foyer_5": ("jeu", dict(serie=5), "ombre", F, 3),
            "verso": ("jeu", R.ROUL(180, serie=3), "soleil", R.GR, 1), "hero": ("hero", dict(serie=4), "studio", None, 1), "icone": ("icone", dict(serie=5), "vitrine", None, 1)}
