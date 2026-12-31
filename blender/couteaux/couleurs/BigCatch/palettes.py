# -*- coding: utf-8 -*-
"""BIG CATCH (BigCatch) : la palette d'origine et les 4 couleurs, lues par peindre.py. Teintes en RVB 0..255 (rgb).
Repères du flanc : s = 0 au museau, 1 à la queue ; v = +1 au ventre, -1 au dos."""
import math
import numpy as np
from commun_couleurs import rgb, doux


def mel(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


LAITON, ENCRE, ORANGE = rgb(210, 162, 82), rgb(16, 20, 18), rgb(222, 92, 24)
BASE = dict(
    ventre=rgb(232, 218, 184), argent=rgb(184, 196, 170), flanc_h=rgb(66, 118, 58), dos=rgb(34, 66, 38), nuit=rgb(16, 34, 22), vernis=0.36,
    gorge=ORANGE, gorge_f=1.0, verm=rgb(126, 146, 66), verm_f=0.85,
    # écailles : deux familles (creux, bord), assombries en haut, filet entre elles, métal de chaque famille
    ec_a=(rgb(146, 168, 138), rgb(203, 214, 184)), ec_b=(rgb(46, 98, 48), rgb(106, 172, 78)), ec_haut=rgb(120, 156, 118), ec_filet=rgb(24, 46, 30), filet_f=0.90,
    ec_m=(0.42, 0.50), flanc=None,
    joue=rgb(178, 176, 92), joue_m=0.25, croissant=ORANGE, encre=ENCRE, pli=rgb(60, 70, 40), levre=rgb(196, 38, 26), cerne=rgb(226, 206, 130),
    pt=rgb(196, 38, 26), pt_c=rgb(236, 92, 60), pt_halo=rgb(238, 226, 190), pt_m=0.0, pt_taille=1.0, lum=rgb(255, 252, 238), craque=rgb(120, 96, 66),
    sous=rgb(214, 204, 176), use=LAITON,
    nag=ORANGE, nag_b1=rgb(66, 118, 58), nag_b2=rgb(34, 66, 38), nag_ray=rgb(84, 24, 12), nag_c=rgb(240, 140, 60), nag_trait=ENCRE, nag_bord=rgb(238, 226, 192), nageoire=None,
    lame=None, grave=None, anneau_t=rgb(255, 255, 255), bavette_t=rgb(255, 255, 255), 
    bague=LAITON, laiton=LAITON, laiton_f=rgb(126, 88, 38), laiton_c=rgb(224, 178, 96), laiton_v=rgb(236, 196, 116),
    iris=(rgb(244, 196, 66), rgb(206, 116, 22), rgb(255, 224, 120), rgb(120, 60, 14)), paupiere=rgb(198, 150, 60), bouche=rgb(150, 40, 32),
    metal_a_elle=False)


def b_(x, a0, a1, m=0.004):
    return doux(x, a0 - m, a0 + m) * (1 - doux(x, a1 - m, a1 + m))


# ------------------------------------------------------------------ FIRE TIGER : la peinture fluo des leurres, rayée de noir
def tigre(C, z):
    s, v = z["s"], z["v"]
    n = 0.012 * np.sin(v * 7 + 1.3) + 0.007 * np.sin(v * 17)
    # (peu de rayures, larges, qui descendent jusqu'au ventre : fines, elles se perdaient dans les écailles)
    for i, (p, bas, larg) in enumerate(((0.415, 0.62, 0.024), (0.515, 0.36, 0.021), (0.615, 0.66, 0.025), (0.715, 0.40, 0.021), (0.812, 0.60, 0.022))):
        c = p + n * (1 if i % 2 else -1) + 0.035 * v                                # penchées vers la queue
        lg = larg * np.clip((bas - v) / (bas + 0.55), 0, 1) ** 0.60                   # larges au dos, en pointe vers le ventre
        t = (1 - doux(np.abs(s - c), lg * 0.88, lg * 1.0 + 0.0020)) * (v < bas)
        C.pose(0.98 * t, rgb(18, 28, 20), 0.0, 0.42)


def lame_tigre(c, t, k, B, A):
    """rayures de tigre brunies à l'acide, sur la moitié de lame sans écailles"""
    c = c * 1.14                                                                     # le plat un peu plus clair : les rayures passent avant les reflets
    for i, (p, lg) in enumerate(((0.462, 0.013), (0.528, 0.016), (0.594, 0.018), (0.660, 0.017), (0.726, 0.015), (0.788, 0.012))):
        x = (k - B["ch"]) / np.maximum(B["bi"] - B["ch"], 1e-3)                      # 0 au dos, 1 au biseau
        cen = p + 0.030 * x + 0.006 * np.sin(x * 9 + i)
        w = lg * np.clip(1.0 - x * (0.98 if i % 2 else 1.25), 0, 1) ** 0.6
        c = mel(c, rgb(78, 93, 74), 0.94 * (1 - doux(np.abs(t - cen), w * 0.80, w + 0.003)) * (w > 0.001))
    return c


# ------------------------------------------------------------------ BOBBER : rouge et blanc, comme le bouchon qui flotte
def bouchon(C, z):
    s, v, L = z["s"], z["v"], z["L"]
    c = 0.560
    relief = 1 - 0.16 * z["zone"] * (1 - doux(z["r"], 0.10, 0.70))                       # chaque écaille : creux plus sombre, bord clair
    rouge = mel(np.broadcast_to(rgb(214, 26, 26), C.c.shape), rgb(150, 12, 20), doux(-v, 0.25, 0.95))
    blanc = mel(np.broadcast_to(rgb(226, 224, 216), C.c.shape), rgb(180, 190, 204), doux(-v, 0.30, 0.95))
    e = mel(rouge, blanc, doux(s, c - 0.003, c + 0.003)) * relief[..., None]
    f = z["zone"] * z["filet"]
    e = mel(e, mel(np.broadcast_to(rgb(116, 8, 16), C.c.shape), rgb(112, 126, 150), doux(s, c - 0.003, c + 0.003)), 0.80 * f)
    C.pose(np.ones_like(s), e, 0.0, 0.36)
    C.pose(b_(s, c - 0.016, c + 0.016), rgb(24, 34, 62), 0.0, 0.38)                    # la bague bleu nuit entre les deux moitiés
    for p in (c - 0.042, c + 0.042):
        C.pose(b_(s, p - 0.0055, p + 0.0055), rgb(244, 242, 234) if p < c else rgb(214, 26, 26), 0.0, 0.38)


# ------------------------------------------------------------------ BLUEGILL : le crapet bleu
def crapet(C, z):
    s, v = z["s"], z["v"]
    for i, p in enumerate((0.440, 0.560, 0.680, 0.800)):                            # barres verticales du crapet, plus sombres, un peu fondues
        lg = 0.030 * (1 + 0.20 * np.sin(v * 5 + i))
        C.pose(0.82 * (1 - doux(np.abs(s - p - 0.02 * v), lg * 0.55, lg)) * (1 - doux(v, 0.15, 0.40)), rgb(30, 34, 96), None, None)
    # poitrail orange, de la gorge jusqu'au milieu du ventre
    C.pose(doux(v + 0.10 * np.sin(s * 14), 0.26, 0.52) * (1 - doux(s, 0.60, 0.82)), rgb(244, 116, 16), 0.0, 0.38)
    # la tache noire de l'ouïe, bordée de bleu clair : c'est elle qui donne son nom au poisson
    e = np.hypot((s - z["ouie"] - 0.012) / 0.050, (v + 0.30) / 0.26)
    C.pose(1 - doux(e, 1.10, 1.22), rgb(96, 190, 246), 0.2, 0.38)
    C.pose(1 - doux(e, 0.84, 0.92), rgb(16, 16, 30), 0.0, 0.40)


def joues_bleues(C, z):
    crapet(C, z)
    t = np.abs(np.sin(z["v"] * 9 + z["s"] * 16)) < 0.22                             # vermicules turquoise de la joue
    C.pose(0.9 * t * (z["s"] < z["ouie"] - 0.02) * doux(z["v"], -0.15, 0.05) * (1 - doux(z["v"], 0.55, 0.70)), rgb(70, 206, 240), 0.2, 0.40)


# ------------------------------------------------------------------ RAINBOW TROUT : écailles de métal argent, bande rose, poivre noir
def arc_en_ciel(C, z):
    s, v = z["s"], z["v"]
    bande = 1 - doux(np.abs(v - 0.14 + 0.04 * np.sin(s * 8)), 0.26, 0.44)
    sombre = 1 - 0.38 * z["filet"] * z["zone"]
    rose = mel(np.broadcast_to(rgb(240, 74, 136), C.c.shape), rgb(255, 146, 178), z["zone"] * (1 - doux(z["r"], 0.25, 0.85)) * 0.8)
    C.pose(0.94 * bande * doux(s, 0.10, 0.20), rose * sombre[..., None])
    # poivre : de petits points noirs, serrés au dos, rares sous la bande
    rng = np.random.default_rng(77)
    for _ in range(120):
        ps, pv = rng.uniform(0.33, 0.97), -0.98 + 1.36 * rng.random() ** 1.5
        rr = rng.uniform(0.0062, 0.0108) * (1.15 if pv < -0.3 else 0.9)
        d = np.hypot((s - ps) * z["L"], (z["b"] - pv) * z["larg"])
        C.pose(1 - doux(d, rr - 0.001, rr + 0.001), rgb(26, 24, 34), 0.0, 0.42)


def nag_poivre(C, z):
    rng = np.random.default_rng(5)
    for _ in range(26):
        pu, pv = rng.uniform(0.05, 0.95), rng.uniform(0.15, 0.80)
        d = np.hypot((z["u"] - pu) * z["la"], (z["v"] - pv) * z["lo"])
        C.pose(1 - doux(d, 0.0065, 0.0085), rgb(40, 28, 44), 0.0)


def lame_rose(c, t, k, B, A):
    return mel(c, c * rgb(280, 222, 246), 1 - doux(t, 0.10, 0.62))              # un voile rose qui part de la queue et s'éteint


def lame_nuit(c, t, k, B, A):
    return mel(c, c * rgb(206, 240, 322), 1 - doux(t, 0.12, 0.60))                     # (multiplié : les reflets peints restent)


COULEURS = {
    "FireTiger": dict(BASE,
        anneau_t=rgb(214, 232, 220), bavette_t=rgb(222, 236, 226),
        ventre=rgb(255, 128, 20), argent=rgb(232, 224, 40), flanc_h=rgb(150, 214, 34), dos=rgb(34, 112, 40), nuit=rgb(18, 66, 32), gorge=rgb(255, 78, 16), gorge_f=1.2,
        verm=rgb(120, 190, 40), verm_f=0.7,
        ec_a=(rgb(206, 226, 34), rgb(246, 250, 92)), ec_b=(rgb(150, 206, 22), rgb(210, 244, 50)), ec_haut=rgb(130, 190, 110), ec_filet=rgb(112, 166, 26), filet_f=0.75, flanc=tigre,
        joue=rgb(250, 226, 40), joue_m=0.1, croissant=rgb(255, 88, 16), pli=rgb(120, 110, 20), levre=rgb(255, 88, 16), cerne=rgb(255, 240, 120), pt=None,
        sous=rgb(240, 236, 190), nag=rgb(255, 104, 16), nag_b1=rgb(200, 220, 36), nag_b2=rgb(60, 140, 40), nag_ray=rgb(120, 34, 8), nag_c=rgb(255, 170, 60), nag_bord=rgb(230, 246, 70), nag_trait=rgb(20, 30, 20),
        lame=lame_tigre, grave=rgb(40, 62, 40),
        bague=rgb(186, 224, 44), laiton=rgb(104, 110, 112), laiton_f=rgb(88, 92, 92), laiton_c=rgb(196, 230, 60), laiton_v=rgb(196, 230, 60),
        iris=(rgb(255, 236, 90), rgb(240, 60, 20), rgb(255, 250, 170), rgb(130, 20, 10)), paupiere=rgb(206, 226, 34), bouche=rgb(190, 50, 20)),
    "Bobber": dict(BASE,
        ventre=rgb(244, 242, 234), argent=rgb(244, 242, 234), flanc_h=rgb(214, 26, 26), dos=rgb(150, 12, 20), nuit=rgb(120, 10, 18), gorge_f=0.0, verm_f=0.0, flanc=bouchon,
        joue=rgb(226, 40, 34), joue_m=0.0, croissant=rgb(244, 242, 234), pli=rgb(110, 8, 16), levre=rgb(244, 242, 234), cerne=rgb(255, 246, 214), pt=None, encre=rgb(24, 26, 40),
        craque=rgb(170, 160, 150), sous=rgb(244, 240, 228), use=rgb(206, 210, 218),
        nag=rgb(214, 26, 26), nag_b1=rgb(214, 26, 26), nag_b2=rgb(160, 14, 20), nag_ray=rgb(126, 8, 16), nag_c=rgb(244, 84, 70), nag_trait=rgb(24, 34, 62), nag_bord=rgb(246, 244, 238),
        grave=rgb(30, 40, 92), 
        bague=rgb(206, 34, 34), laiton=rgb(200, 205, 212), laiton_f=rgb(34, 46, 84), laiton_c=rgb(214, 218, 224), laiton_v=rgb(226, 230, 235),
        iris=(rgb(130, 214, 255), rgb(20, 104, 206), rgb(206, 242, 255), rgb(10, 40, 96)), paupiere=rgb(206, 210, 218), bouche=rgb(120, 10, 18), metal_a_elle=True, ec_m=(0.0, 0.0)),
    "Bluegill": dict(BASE,
        anneau_t=rgb(206, 226, 276), bavette_t=rgb(214, 232, 272),
        ventre=rgb(250, 150, 40), argent=rgb(150, 176, 214), flanc_h=rgb(92, 124, 212), dos=rgb(52, 66, 156), nuit=rgb(36, 44, 112), gorge=rgb(244, 116, 16), gorge_f=1.2,
        verm=rgb(92, 116, 200), verm_f=0.7,
        ec_a=(rgb(112, 166, 226), rgb(184, 222, 252)), ec_b=(rgb(76, 104, 206), rgb(138, 160, 246)), ec_haut=rgb(186, 196, 232), ec_filet=rgb(24, 28, 72), flanc=joues_bleues,
        joue=rgb(66, 120, 206), joue_m=0.25, croissant=rgb(70, 206, 240), encre=rgb(16, 16, 30), pli=rgb(24, 40, 96), levre=rgb(244, 116, 16), cerne=rgb(120, 206, 246), pt=None,
        craque=rgb(170, 90, 30), sous=rgb(200, 214, 236), use=rgb(206, 132, 84),
        nag=rgb(64, 96, 196), nag_b1=rgb(82, 110, 200), nag_b2=rgb(52, 66, 156), nag_ray=rgb(24, 26, 72), nag_c=rgb(110, 138, 226), nag_trait=rgb(16, 16, 30), nag_bord=rgb(250, 134, 24),
        lame=lame_nuit, grave=rgb(30, 38, 96), 
        bague=rgb(226, 130, 60), laiton=rgb(214, 126, 66), laiton_f=rgb(120, 62, 34), laiton_c=rgb(240, 160, 96), laiton_v=rgb(244, 176, 120),
        iris=(rgb(255, 150, 60), rgb(206, 44, 24), rgb(255, 206, 140), rgb(96, 14, 14)), paupiere=rgb(96, 190, 246), bouche=rgb(170, 70, 30)),
    "RainbowTrout": dict(BASE,
        anneau_t=rgb(262, 248, 258),
        ventre=rgb(214, 216, 226), argent=rgb(190, 200, 216), flanc_h=rgb(120, 160, 164), dos=rgb(62, 108, 112), nuit=rgb(40, 72, 82), gorge=rgb(255, 150, 176), gorge_f=0.8,
        verm=rgb(140, 190, 184), verm_f=0.5,
        ec_a=(rgb(176, 188, 206), rgb(236, 242, 250)), ec_b=(rgb(150, 176, 196), rgb(214, 234, 240)), ec_haut=rgb(150, 190, 192), ec_filet=rgb(92, 96, 120), filet_f=0.75, ec_m=(0.88, 0.88), flanc=arc_en_ciel,
        joue=rgb(250, 132, 170), joue_m=0.6, croissant=rgb(236, 60, 124), encre=rgb(26, 24, 34), pli=rgb(150, 60, 96), levre=rgb(236, 60, 124), cerne=rgb(250, 240, 246),
        pt=rgb(30, 26, 38), pt_c=rgb(70, 60, 84), pt_halo=None, pt_taille=0.62, craque=rgb(176, 160, 176), sous=rgb(236, 236, 242), use=rgb(206, 212, 222), lum=rgb(255, 250, 252),
        nag=rgb(250, 120, 162), nag_b1=rgb(176, 170, 190), nag_b2=rgb(86, 122, 128), nag_ray=rgb(170, 44, 96), nag_c=rgb(255, 184, 206), nag_trait=rgb(60, 30, 54), nag_bord=rgb(250, 246, 250), nageoire=nag_poivre,
        lame=lame_rose, grave=rgb(96, 48, 112), 
        bague=rgb(236, 130, 164), laiton=rgb(214, 176, 184), laiton_f=rgb(132, 78, 96), laiton_c=rgb(240, 206, 214), laiton_v=rgb(246, 222, 228),
        iris=(rgb(236, 226, 180), rgb(176, 150, 90), rgb(255, 252, 226), rgb(80, 60, 40)), paupiere=rgb(206, 212, 222), bouche=rgb(170, 60, 96), metal_a_elle=True),
}


def lueur(nom, R, pose):
    pass                                                                             # pas de carte émissive sur ce couteau


def vues(R):
    r, G = R.REPOS, (760, 440, 1620, 1080)
    return {"taille_soleil": ("jeu", r, "soleil", R.T, 1), "taille_cargo": ("jeu", r, "cargo", R.T, 1), "taille_gridlock": ("jeu", r, "gridlock", R.T, 1),
            "gros_soleil": ("jeu", r, "soleil", R.G, 2), "gros_ombre": ("jeu", r, "ombre", R.G, 2), "tour": ("jeu", R.TOUR(150), "soleil", G, 1), "hero": ("hero", r, "studio", None, 1), "icone": ("icone", r, "vitrine", None, 1)}
