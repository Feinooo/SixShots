# -*- coding: utf-8 -*-
"""WINGBEAT (Monarch) : la palette d'origine et les 4 couleurs, lues par peindre.py. Teintes en RVB 0..255 (rgb)."""
import math
import numpy as np
from commun_couleurs import rgb, doux


def mel(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


BASE = dict(
    # le cadre (laque) ; use = liseré clair des arêtes ; m = métal
    cadre=rgb(13, 12, 14), cadre_m=0.0, cadre_var=0.12, cadre_use=rgb(92, 86, 88), nerv_use=rgb(86, 70, 62), use_f=0.55,
    ecaille=rgb(255, 236, 226), ecaille_f=0.018,
    # les panneaux : bord, coeur, ombre au pied de la paroi, fibres ; pan_m = métal ; panneau(z) = matière libre ; motif(C, ...) = dessin par-dessus
    bord=rgb(222, 82, 2), coeur=rgb(235, 138, 14), pied=rgb(150, 44, 2), fibre=rgb(188, 66, 8), fibre_f=0.40, pan_m=0.0, panneau=None, motif=None,
    points=[rgb(236, 232, 222)], points_b=rgb(176, 168, 158),
    # vis, anneau du talon, filet du pivot
    **{"or": rgb(216, 166, 72)}, or_c=rgb(236, 196, 112), or_j=rgb(235, 184, 78),
    # l'intérieur des manches
    jade=rgb(42, 166, 124), jade_c=rgb(118, 218, 176), jade_f=rgb(18, 104, 80), ocelle_j=None,
    # la lame : plat (vers le dos, vers le fil), gravure, bord de gravure, biseau, trait du fil, talon ; plat(c, Y, Z, lf, ld) = matière libre
    plat_d=rgb(130, 137, 148), plat_f=rgb(150, 157, 168), grave=rgb(60, 65, 76), grave_bord=rgb(200, 206, 215), poli=rgb(214, 219, 227),
    fil=rgb(232, 236, 241), talon=rgb(150, 157, 168), filet=rgb(60, 56, 58), acier=rgb(188, 194, 204), plat=None,
    metal_a_elle=False)


def anneau(q, r0, r1, aa=0.0012):
    """1 entre les rayons r0 et r1"""
    return doux(q, r0 - aa, r0 + aa) * (1 - doux(q, r1 - aa, r1 + aa))


# ------------------------------------------------------------------ MORPHO : bleu de métal, revers brun à ocelles, lame bleuie
def pan_morpho(z):
    """le bleu du morpho n'est pas un pigment : il vire. Bandes turquoise, bleu électrique et violet qui suivent la courbe de l'aile."""
    r = np.where(z["lob"] > 0.5, z["ray"] / 0.42, z["ray"] / 0.52)
    on = r * 1.45 + 0.10 * np.sin(z["ang"] * 5.0 + 1.0) + 0.10 * (z["fib"] - 0.5)       # la bande brillante du morpho, en travers de l'aile
    c = mel(np.broadcast_to(rgb(16, 74, 236), z["c"].shape), rgb(28, 190, 255), doux(on, 0.38, 0.62) * (1 - doux(on, 0.86, 1.06)))
    c = mel(c, rgb(150, 244, 255), 0.70 * doux(on, 0.56, 0.68) * (1 - doux(on, 0.74, 0.86)) * doux(z["fib"], 0.30, 0.62))
    c = mel(c, rgb(70, 50, 206), 0.80 * doux(on, 1.22, 1.62))
    c = mel(c, rgb(70, 50, 206), 0.60 * (1 - doux(on, 0.12, 0.30)))
    return mel(c, rgb(10, 24, 124), 0.80 * (1 - doux(z["f"], 0.000, 0.014)))            # le bleu s'éteint contre le cadre


def plat_bleui(c, Y, Z, lf, ld):
    """acier bleui à la chaleur : la flamme est au talon ; violet, bleu, paille, puis l'acier nu jusqu'à la pointe"""
    t = np.clip((-Y - 1.13) / 1.15, 0, 1) + 0.10 * np.clip((Z - lf) / np.maximum(ld - lf, 1e-3), 0, 1)
    k = c / np.maximum(c.mean(-1, keepdims=True), 1e-3)
    a = mel(np.broadcast_to(rgb(100, 82, 160), c.shape), rgb(62, 104, 186), doux(t, 0.02, 0.20))
    a = mel(a, rgb(104, 150, 204), doux(t, 0.30, 0.50))
    a = mel(a, rgb(184, 164, 130), doux(t, 0.52, 0.66))
    return mel(a, c, doux(t, 0.66, 0.84)) * (0.6 + 0.4 * k)


# ------------------------------------------------------------------ LUNA MOTH : vert d'eau poudré, cadre prune, une lune dans chaque lobe
def pan_luna(z):
    r = np.where(z["lob"] > 0.5, z["ray"] / 0.42, z["ray"] / 0.52)
    c = mel(np.broadcast_to(rgb(196, 238, 142), z["c"].shape), rgb(98, 206, 150), doux(r, 0.22, 0.92))
    c = mel(c, rgb(48, 146, 108), 0.85 * (1 - doux(z["f"], 0.000, 0.018)))
    return mel(c, rgb(226, 250, 188), 0.45 * doux(z["fib"], 0.58, 0.82) * z["coeur"])


def lunes(C, Y, W, F, d, de, nom, graine):
    aa = 0.0012
    for (y, w, R) in ((-0.560, 0.232, 0.066), (0.030, 0.205, 0.060)):
        q = np.hypot(Y - y, W - w)
        z = q < R * 1.5
        C.pose(anneau(q, 0, R * 1.24) * z, rgb(92, 30, 78), 0.0, 0.46)
        C.pose(anneau(q, 0, R) * z, rgb(255, 206, 66), 0.0, 0.44)
        # le croissant : un disque prune décalé mord la lune
        q2 = np.hypot(Y - y - 0.34 * R, W - w - 0.24 * R)
        C.pose(anneau(q, 0, R * 1.02) * anneau(q2, 0, R * 0.76) * z, rgb(92, 30, 78), 0.0, 0.46)


# ------------------------------------------------------------------ GLASSWING : verre et cuivre rose
def pan_verre(z):
    """verre peint : on croit voir au travers (la nervure de l'autre flasque, décalée), tranche foncée, grands reflets en biais"""
    import formes_monarch as Fo
    F2, _, _ = Fo.champs(z["Y"] - 0.030, z["W"] + 0.026, z["nom"][-1])
    t = z["Y"] * 0.80 + z["W"] * 1.35
    c = mel(np.broadcast_to(rgb(138, 206, 226), z["c"].shape), rgb(164, 176, 236), 0.45 * (0.5 + 0.5 * np.sin(t * 22 + 1.0)))
    c = mel(c, rgb(150, 232, 214), 0.45 * (0.5 + 0.5 * np.sin(t * 22 + 3.2)))             # un soupçon d'irisation
    c = mel(c, rgb(92, 140, 164), 0.50 * (1 - doux(np.abs(F2), 0.001, 0.006)) + 0.22 * (1 - doux(F2, -0.004, 0.002)))
    u = t / 0.250
    u = u - np.floor(u)
    refl = np.maximum(anneau(u, 0.16, 0.36, 0.015), anneau(u, 0.45, 0.51, 0.012))
    c = mel(c, rgb(246, 252, 254), 0.92 * refl * doux(z["f"], 0.003, 0.008))
    c = mel(c, rgb(28, 92, 116), 0.85 * (1 - doux(z["f"], 0.000, 0.0085)))
    return mel(c, rgb(206, 236, 242), 0.65 * anneau(z["f"], 0.0085, 0.0125, 0.0015))        # l'arête du verre, polie


# ------------------------------------------------------------------ PEACOCK : velours brique et quatre grands yeux
def pan_paon(z):
    c = mel(np.broadcast_to(rgb(118, 12, 20), z["c"].shape), rgb(196, 30, 24), z["coeur"] * (0.80 + 0.5 * (z["fib"] - 0.5)))
    return mel(c, rgb(232, 78, 44), 0.40 * doux(z["fib"], 0.62, 0.86) * z["coeur"])


def yeux(C, Y, W, F, d, de, nom, graine):
    for (y, w, R) in ((-0.560, 0.226, 0.096), (0.050, 0.205, 0.098)):
        dy, dw = Y - y, W - w
        q = np.hypot(dy, dw)
        z = q < R * 1.3
        an = np.arctan2(dw, dy)
        C.pose(anneau(q, 0, R * 1.10) * z, rgb(22, 14, 26), 0.0, 0.46)
        C.pose(anneau(q, 0, R) * z, rgb(250, 210, 112), 0.0, 0.44)
        C.pose(anneau(q, 0, R * 0.80) * z, rgb(20, 14, 34), 0.0, 0.46)
        # le bleu : un disque de rayons brillants, violet vers le bord
        ray = 0.5 + 0.5 * np.sin(an * 15 + 2.0 * np.sin(an * 3))
        c = mel(np.broadcast_to(rgb(74, 190, 255), C.c.shape), rgb(38, 72, 232), doux(q / R, 0.24, 0.58))
        c = mel(c, rgb(150, 116, 250), 0.55 * ray * doux(q / R, 0.40, 0.66))
        C.pose(anneau(q, 0, R * 0.68) * z, c, 0.0, 0.42)
        # le coeur sombre est décalé, bordé de points clairs, comme sur le vrai paon-du-jour (un rond centré avec un reflet = un oeil humain)
        C.pose(anneau(np.hypot(dy - 0.16 * R, dw + 0.10 * R), 0, R * 0.30) * z, rgb(40, 14, 44), 0.0, 0.42)
        for k in range(4):
            u = math.radians(118 + 30 * k)
            C.pose(anneau(np.hypot(dy - 0.50 * R * math.cos(u), dw - 0.50 * R * math.sin(u)), 0, R * (0.115 - 0.012 * k)) * z, rgb(214, 238, 255), 0.0, 0.42)


COULEURS = {
    "Morpho": dict(BASE,
        cadre=rgb(20, 18, 30), cadre_use=rgb(96, 98, 128), nerv_use=rgb(70, 84, 130), ecaille=rgb(226, 232, 255),
        bord=rgb(10, 34, 150), coeur=rgb(18, 116, 255), pied=rgb(6, 18, 96), fibre=rgb(20, 60, 214), fibre_f=0.30, pan_m=0.55, panneau=pan_morpho,
        points=[rgb(240, 246, 255)], points_b=rgb(150, 176, 214),
        **{"or": rgb(196, 204, 216)}, or_c=rgb(230, 235, 242), or_j=rgb(238, 200, 120),
        jade=rgb(134, 86, 50), jade_c=rgb(186, 134, 84), jade_f=rgb(78, 46, 28), ocelle_j=(rgb(26, 18, 20), rgb(150, 210, 255)),
        plat=plat_bleui, grave=rgb(204, 214, 230), grave_bord=rgb(44, 52, 88), talon=rgb(150, 157, 168),
        filet=rgb(44, 48, 74), metal_a_elle=True),
    "LunaMoth": dict(BASE,
        cadre=rgb(104, 34, 86), cadre_use=rgb(188, 116, 164), nerv_use=rgb(164, 88, 134), use_f=0.70, ecaille=rgb(255, 210, 240), ecaille_f=0.035,
        bord=rgb(96, 186, 140), coeur=rgb(206, 244, 196), pied=rgb(52, 122, 96), fibre=rgb(116, 204, 150), fibre_f=0.30, panneau=pan_luna, motif=lunes,
        points=[rgb(255, 226, 120)], points_b=rgb(210, 164, 90),
        jade=rgb(134, 96, 190), jade_c=rgb(188, 156, 232), jade_f=rgb(84, 52, 138), or_j=rgb(255, 214, 96),
        plat_d=rgb(140, 146, 154), plat_f=rgb(160, 167, 174), grave=rgb(214, 178, 84), grave_bord=rgb(92, 84, 70), filet=rgb(92, 40, 78)),
    "Glasswing": dict(BASE,
        cadre=rgb(196, 124, 106), cadre_m=0.92, cadre_var=0.14, cadre_use=rgb(255, 214, 202), nerv_use=rgb(252, 202, 184), use_f=0.90,
        ecaille=rgb(255, 214, 200), ecaille_f=0.010,
        bord=rgb(150, 190, 200), coeur=rgb(206, 230, 234), pied=rgb(64, 110, 122), fibre=rgb(196, 220, 226), fibre_f=0.10, panneau=pan_verre,
        points=[rgb(252, 248, 242)], points_b=rgb(150, 96, 92),
        **{"or": rgb(138, 148, 164)}, or_c=rgb(204, 212, 224), or_j=rgb(236, 226, 214),
        jade=rgb(206, 84, 98), jade_c=rgb(240, 146, 150), jade_f=rgb(140, 42, 62),
        grave=rgb(40, 104, 140), grave_bord=rgb(30, 50, 66), filet=rgb(40, 66, 84), metal_a_elle=True),
    "Peacock": dict(BASE,
        cadre=rgb(58, 40, 38), cadre_use=rgb(150, 116, 96), nerv_use=rgb(140, 92, 72), use_f=0.65, ecaille=rgb(255, 214, 184), ecaille_f=0.030,
        bord=rgb(118, 12, 20), coeur=rgb(196, 30, 24), pied=rgb(70, 6, 14), fibre=rgb(140, 14, 20), fibre_f=0.35, panneau=pan_paon, motif=yeux,
        points=[rgb(120, 190, 250), rgb(246, 226, 170)], points_b=rgb(90, 100, 150),
        jade=rgb(40, 78, 148), jade_c=rgb(92, 142, 214), jade_f=rgb(22, 40, 92), or_j=rgb(250, 206, 110),
        plat_d=rgb(112, 108, 112), plat_f=rgb(134, 130, 134), grave=rgb(226, 172, 76), grave_bord=rgb(66, 54, 48), talon=rgb(134, 130, 134),
        filet=rgb(52, 38, 34)),
}

# ------------------------------------------------------------------ LUEURS (EmissiveTint, EmissiveStrength ; masque = Monarch_Emissif.png)
# Roblox : (masque x force x teinte + lumière) x carte de couleur. La teinte n'est donc PAS la couleur vue : une teinte claire garde celle du panneau.
LUEURS = {
    "base": dict(ailes=((235, 118, 20), 0.50), jade=((60, 196, 140), 0.45)),
    "Morpho": dict(ailes=((120, 180, 255), 0.90), jade=((235, 170, 110), 0.45)),
    "LunaMoth": dict(ailes=((200, 255, 170), 0.50), jade=((190, 140, 255), 0.50)),
    "Glasswing": dict(ailes=((190, 240, 255), 0.55), jade=((255, 150, 160), 0.45)),
    "Peacock": dict(ailes=((255, 150, 130), 0.75), jade=((110, 170, 255), 0.55)),
}


def lueur(nom, R, pose):
    for o in R.OBJ["monarch"]:
        c, f = LUEURS[nom]["jade" if "Jade" in o.name else "ailes"]
        o["teinte_lueur"] = [v * f for v in R.lin(c)]


def vues(R):
    r, m, G = R.REPOS, R.MONARQUE, (560, 520, 1420, 1080)
    return {"taille_soleil": ("jeu", r, "soleil", R.T, 1), "taille_ombre": ("jeu", r, "ombre", R.T, 1), "taille_gridlock": ("jeu", r, "gridlock", R.T, 1),
            "taille_cargo": ("jeu", r, "cargo", R.T, 1), "gros_soleil": ("jeu", r, "soleil", R.G, 2), "gros_ombre": ("jeu", r, "ombre", R.G, 2),
            "monarque": ("jeu", m, "soleil", G, 1), "roulis": ("jeu", dict(Ro=88, Av=0.85, my=-0.1), "soleil", G, 1), "hero": ("hero", r, "studio", None, 1), "icone": ("icone", r, "vitrine", None, 1)}


def emissif(nom):
    """pour le json : une teinte et une force pour toutes les pièces, et celles qui en ont d'autres (comme fiche.json « emissif »)"""
    f = lambda k: dict(teinte=list(LUEURS[nom][k][0]), force=LUEURS[nom][k][1])
    return dict(defaut=f("ailes"), pieces={"Corps_JadeA": f("jade"), "Corps_JadeB": f("jade")})
