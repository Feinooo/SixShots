# -*- coding: utf-8 -*-
"""
SIX SHOTS, les 4 couleurs à 10 Robux du QUICKDRAW : LA PEINTURE (numpy + OpenImageIO, sans Blender).
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B peindre.py [Outlaw GoldRush Copperhead DesertRose]
Écrit K_Quickdraw_<Nom>_Couleur.png, _Metal.png et _Rugosite.png (2048, comme la base). La carte normale reste celle de la base : le
rinceau, l'étoile, le champ poinçonné, la gorge et le poussoir gardent leur relief, seules les MATIÈRES changent.
Même atlas et mêmes formes que peindre_quickdraw.py (importé, jamais modifié).
"""
import math, os, sys, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
BASE = os.path.join(RACINE, "blender", "couteaux", "quickdraw")
sys.path[:0] = [BASE]
import numpy as np
import peindre_quickdraw as P
import formes_quickdraw as Fo
from formes_quickdraw import doux

RES, rgb, mel, bruit, fbm, brosse, Couche, plan = P.RES, P.rgb, P.mel, P.bruit, P.fbm, P.brosse, P.Couche, P.plan
AA = 0.8 / P.D
TAU = 2 * math.pi


def uni_c(c, forme):
    return np.broadcast_to(c, forme + (3,)).copy()


def grain(C, Y, S, fort, g, ech=(700, 700)):
    n = bruit(Y * ech[0], S * ech[1], g) - 0.5
    C.c *= (1 + 2 * fort * n)[..., None]


# ------------------------------------------------------------------ LE DESSIN GRAVÉ (les mêmes traits que la base, rangés par famille)
def _dist(Y, S, liste):
    g = np.full(Y.shape, 9.0, np.float32)
    for Pl, w in liste:
        y0, y1, s0, s1 = Pl[:, 0].min() - 0.05, Pl[:, 0].max() + 0.05, Pl[:, 1].min() - 0.05, Pl[:, 1].max() + 0.05
        i = np.nonzero((Y[0] > y0) & (Y[0] < y1))[0]
        j = np.nonzero((S[:, 0] > s0) & (S[:, 0] < s1))[0]
        if not len(i) or not len(j):
            continue
        q = (slice(j[0], j[-1] + 1), slice(i[0], i[-1] + 1))
        g[q] = np.minimum(g[q], Fo.dist_ligne(Y[q], S[q], Pl, w))
    return g


def dessin(Y, S):
    """distances (négatives dedans) : tige et volutes, feuilles, boules au bout des volutes, étoile"""
    L = Fo.gravures()
    tiges = [x for x in L if len(x[0]) > 40]
    boules = [x for x in L if len(x[0]) == 2]
    feuilles = [x for x in L if 2 < len(x[0]) <= 40]
    et = Fo.etoile()
    dedans = np.zeros(Y.shape, bool)
    for (a, b), (c_, d) in zip(et, np.roll(et, -1, 0)):
        if b != d:
            dedans ^= ((b > S) != (d > S)) & (Y < (c_ - a) * (S - b) / (d - b) + a)
    de = Fo.dist_ligne(Y, S, np.concatenate([et, et[:1]]))
    return dict(tiges=_dist(Y, S, tiges), feuilles=_dist(Y, S, feuilles), boules=_dist(Y, S, boules), etoile=np.where(dedans, -de, de))


def dedans_(g):
    return 1 - doux(g, -AA, AA)


# ------------------------------------------------------------------ MOTIFS
def noyer(Y, S, g=0):
    """bois de noyer huilé : veines longues, quelques flammes en travers"""
    warp = fbm(Y * 3.2 + g, S * 14, 4, 11) - 0.5
    lente = fbm(Y * 2.1 + 5 * g, S * 9, 3, 13)
    v = S * 30 + 3.4 * warp + 1.2 * fbm(Y * 1.4, S * 6, 3, 12)
    ligne = (0.5 + 0.5 * np.sin(TAU * v)) ** 5
    c = mel(uni_c(rgb(80, 32, 8), Y.shape), rgb(160, 74, 18), doux(lente, 0.42, 0.68))
    c = mel(c, rgb(30, 11, 3), 0.90 * ligne)
    flamme = np.sin(Y * 150 + 10 * fbm(Y * 4, S * 11, 3, 14) + S * 26)
    c *= (1 + 0.11 * flamme * doux(fbm(Y * 6, S * 8, 3, 15), 0.38, 0.62))[..., None]
    pores = bruit(Y * 260, S * 900, 16)
    c *= (1 - 0.20 * doux(pores, 0.74, 0.92))[..., None]
    return c


def ecailles(Y, S, py=0.078, ps=0.064):
    """écailles imbriquées, le bord arrondi tourné vers le talon -> (d au centre 0..1, variation, dy dans l'écaille)"""
    best = np.full(Y.shape, 1e9, np.float32)
    dd, var, dy = np.ones(Y.shape, np.float32), np.zeros(Y.shape, np.float32), np.zeros(Y.shape, np.float32)
    k0, j0 = np.floor(Y / py).astype(np.int32), np.floor(S / ps).astype(np.int32)
    for dk in (-1, 0, 1):
        k = k0 + dk
        cy = (k + 0.5) * py
        off = 0.5 * (k & 1)
        for dj in (-1, 0, 1, 2):
            j = j0 + dj - (k & 1)
            cs = (j + 0.5 + off) * ps
            a, b = (Y - cy) / (py * 1.02), (S - cs) / (ps * 0.64)
            d = np.sqrt(a * a + b * b)
            cle = np.where(d < 1, k * 10.0 + d, 1e9)          # l'écaille côté bouche recouvre la suivante
            m = cle < best
            best = np.where(m, cle, best)
            dd = np.where(m, d, dd)
            var = np.where(m, ((k * 73 + j * 151) % 97) / 97.0, var)
            dy = np.where(m, a, dy)
    return dd, var.astype(np.float32), dy.astype(np.float32)


def rides(Y, S, pas=0.030):
    """les rides que le vent laisse dans le sable"""
    v = (S + 0.010 * np.sin(Y * 17 + 1.3) + 0.022 * (fbm(Y * 4, S * 9, 3, 21) - 0.5)) / pas
    return (0.5 + 0.5 * np.sin(TAU * v)) ** 3


def rosette(Y, S, y0, s0, r, n=7, tour=0.0):
    """une rose des sables : deux couronnes de pétales -> (masque, trait de séparation, rayon relatif)"""
    q, a = np.hypot(Y - y0, S - s0), np.arctan2(S - s0, Y - y0) + tour
    bord = r * (0.80 + 0.20 * np.abs(np.cos(n * a / 2)) ** 0.5)
    m = 1 - doux(q - bord, -AA, AA)
    trait = np.exp(-((q - bord) / 0.0030) ** 2)
    bord2 = r * 0.70 * (0.80 + 0.20 * np.abs(np.cos(n * a / 2 + math.pi / 2)) ** 0.5)
    trait = np.maximum(trait, m * np.exp(-((q - bord2) / 0.0024) ** 2))
    return m, trait, q / r


# ------------------------------------------------------------------ LES PALETTES
# fond(Y, S, g) -> (couleur, métal, rugosité) de la matière du manche (Y le long, S en travers)
def fond_outlaw(Y, S, g=0):
    c = uni_c(rgb(22, 20, 23), Y.shape)
    n = fbm(Y * 22 + g, S * 22, 4, 40) - 0.5
    c *= (1 + 0.14 * n)[..., None]
    grainc = bruit(Y * 520, S * 520, 41) - 0.5
    c *= (1 + 0.16 * grainc)[..., None]
    return c, np.zeros(Y.shape, np.float32), np.full(Y.shape, 0.74, np.float32) + 0.05 * n


def fond_goldrush(Y, S, g=0):
    return noyer(Y, S, g), np.zeros(Y.shape, np.float32), np.full(Y.shape, 0.64, np.float32) + 0.05 * (bruit(Y * 30, S * 30, 42) - 0.5)


def cuivre(Y, S, g=0):
    s = brosse(S, Y, 20 + g, 3.0, 260)
    n = fbm(Y * 8 + g, S * 14, 4, 44)
    c = mel(uni_c(rgb(190, 108, 66), Y.shape), rgb(224, 140, 86), doux(n, 0.42, 0.68))
    c = mel(c, rgb(150, 82, 52), doux(1 - n, 0.50, 0.70))
    return c * (1 + 0.08 * s)[..., None]


def fond_copperhead(Y, S, g=0):
    c = cuivre(Y, S, g)
    d, var, dy = ecailles(Y, S)
    # le creux entre les écailles : brun profond ; le dos de chacune : un reflet
    c = mel(c, rgb(186, 106, 62), 0.82)                      # calme le nuagé : ce sont les écailles qui doivent se lire
    c *= (1 + 0.08 * (var - 0.5))[..., None]
    c *= (1 + 0.16 * np.clip(dy, -1, 1))[..., None]
    c = mel(c, rgb(92, 40, 26), 0.80 * doux(d, 0.74, 0.94))
    c = mel(c, rgb(240, 172, 116), 0.40 * np.exp(-((d - 0.64) / 0.08) ** 2) * doux(dy, -0.1, 0.6))
    # les selles en sablier du serpent tête-cuivrée : plus larges sur les bords, pincées au milieu
    a = np.clip(np.abs(S) / Fo.S_PAN, 0, 1)
    demi = 0.018 + 0.046 * a ** 1.6
    selle = np.zeros(Y.shape, np.float32)
    for y0 in (-0.915, -0.595, -0.275, 0.045, 0.365):
        o = 0.010 * (fbm(Y * 14, S * 30, 3, 45) - 0.5) * 2
        selle = np.maximum(selle, 1 - doux(np.abs(Y - y0 + o), demi - 0.004, demi + 0.004))
    c = mel(c, c * np.array((0.54, 0.46, 0.47), np.float32), selle * 0.92)
    m = np.full(Y.shape, 0.86, np.float32)
    r = 0.52 + 0.08 * doux(d, 0.70, 0.94)
    return c, m, r


def patine(Y, S, g=0):
    """le vert-de-gris : turquoise poudreux, piqué"""
    n = fbm(Y * 24 + g, S * 24, 4, 46)
    c = mel(uni_c(rgb(72, 184, 164), Y.shape), rgb(130, 216, 192), doux(n, 0.47, 0.70))
    c = mel(c, rgb(44, 134, 124), doux(1 - n, 0.55, 0.74))
    c *= (1 + 0.20 * (bruit(Y * 450, S * 450, 47) - 0.5))[..., None]
    return c


def fond_desert(Y, S, g=0):
    c = uni_c(rgb(218, 186, 140), Y.shape)
    c = mel(c, rgb(236, 212, 168), doux(fbm(Y * 7 + g, S * 12, 4, 48), 0.42, 0.66))
    c = mel(c, rgb(166, 118, 84), 0.65 * rides(Y, S))
    c *= (1 + 0.16 * (bruit(Y * 600, S * 600, 49) - 0.5))[..., None]
    return c, np.zeros(Y.shape, np.float32), np.full(Y.shape, 0.66, np.float32)


PALETTES = {
    "Outlaw": dict(
        fond=fond_outlaw,
        # métaux : (couleur, métal, rugosité)
        filet=(rgb(190, 194, 203), 1.0, 0.36), grave=(rgb(188, 192, 202), 1.0, 0.36), feuille=(rgb(150, 20, 26), 0.0, 0.46),
        boule=(rgb(170, 28, 32), 0.0, 0.40), etoile=(rgb(146, 18, 24), 0.0, 0.42), etoile_bord=(rgb(206, 210, 218), 1.0, 0.34),
        ombre=(rgb(8, 7, 9), 0.75, 0.0050), champ=0.30,
        pan=None, nez=(rgb(112, 6, 12), 0.0, 0.76), talon=(rgb(112, 6, 12), 0.0, 0.76), arete=(rgb(196, 199, 207), 1.0, 0.34),
        vis=(rgb(150, 154, 164), rgb(214, 218, 226), 1.0), poussoir=(rgb(112, 114, 124), rgb(222, 226, 234), 1.0, 0.40),
        # lame : plat haut, plat bas, gorge, lèvres, biseau, fil, bord intérieur du biseau
        plat=(rgb(94, 93, 101), rgb(88, 86, 93)), gorge=(rgb(26, 23, 26), 0.0, 0.62), levres=rgb(196, 202, 214), poli=rgb(226, 230, 238),
        fil=rgb(240, 243, 249), bord=rgb(176, 182, 194), rug_lame=0.45,
    ),
    "GoldRush": dict(
        fond=fond_goldrush,
        filet=(rgb(230, 184, 90), 1.0, 0.34), grave=(rgb(236, 188, 88), 1.0, 0.34), feuille=(rgb(236, 188, 88), 1.0, 0.34),
        boule=(rgb(250, 214, 128), 1.0, 0.33), etoile=(rgb(240, 192, 88), 1.0, 0.34), etoile_bord=(rgb(255, 228, 156), 1.0, 0.33),
        ombre=(rgb(20, 10, 5), 0.85, 0.0058), champ=0.0,
        liseres=0.0068, pan=None, nez=(rgb(222, 172, 80), 1.0, 0.36), talon=(rgb(214, 164, 76), 1.0, 0.36), arete=(rgb(252, 220, 140), 1.0, 0.33),
        vis=(rgb(220, 170, 78), rgb(252, 218, 132), 1.0), poussoir=(rgb(208, 158, 70), rgb(254, 226, 148), 1.0, 0.37),
        plat=(rgb(160, 156, 148), rgb(138, 133, 126)), gorge=(rgb(104, 80, 50), 1.0, 0.42), levres=rgb(240, 206, 132), poli=rgb(232, 228, 218),
        fil=rgb(246, 240, 224), bord=rgb(150, 118, 70),
    ),
    "Copperhead": dict(
        fond=fond_copperhead,
        filet=(rgb(86, 188, 166), 0.0, 0.62), grave="patine", feuille="patine",
        boule=(rgb(248, 196, 132), 1.0, 0.33), etoile="patine", etoile_bord=(rgb(250, 190, 136), 1.0, 0.34),
        ombre=(rgb(40, 16, 12), 0.90, 0.0068), champ=0.0,
        pan=None, nez=(rgb(206, 122, 74), 1.0, 0.38), talon=(rgb(206, 122, 74), 1.0, 0.38), arete=(rgb(250, 182, 128), 1.0, 0.34),
        vis=(rgb(206, 122, 76), rgb(250, 188, 138), 1.0), poussoir=(rgb(196, 112, 70), rgb(252, 196, 148), 1.0, 0.38),
        plat=(rgb(158, 158, 160), rgb(140, 139, 142)), gorge=(rgb(30, 92, 86), 0.0, 0.55), levres=rgb(232, 162, 112), poli=rgb(220, 224, 230),
        fil=rgb(236, 239, 243), bord=rgb(112, 106, 108),
    ),
    "DesertRose": dict(
        fond=fond_desert,
        filet=(rgb(232, 172, 148), 1.0, 0.36), grave=(rgb(238, 176, 152), 1.0, 0.34), feuille=(rgb(214, 108, 128), 0.0, 0.52),
        boule=(rgb(252, 214, 196), 1.0, 0.33), etoile=(rgb(222, 112, 132), 0.0, 0.50), etoile_bord=(rgb(248, 196, 170), 1.0, 0.33),
        ombre=(rgb(76, 26, 38), 0.95, 0.0072), champ=0.0,
        pan=None, nez=(rgb(118, 48, 50), 0.0, 0.68), talon=(rgb(118, 48, 50), 0.0, 0.68), arete=(rgb(252, 212, 192), 1.0, 0.33),
        vis=(rgb(226, 160, 138), rgb(252, 208, 188), 1.0), poussoir=(rgb(214, 146, 126), rgb(254, 220, 204), 1.0, 0.37),
        plat=(rgb(170, 173, 181), rgb(150, 152, 161)), gorge=(rgb(206, 136, 116), 1.0, 0.40), levres=rgb(240, 196, 176), poli=rgb(228, 231, 238),
        fil=rgb(242, 244, 248), bord=rgb(132, 122, 130),
    ),
}


def matiere(C, t, q, Y, S, g=0):
    """pose la matière q = (couleur, métal, rugosité) ou « patine » sur le masque t"""
    if q is None:
        return
    if isinstance(q, str):
        C.pose(t, patine(Y, S, g), 0.0, 0.70)
        return
    c, m, r = q
    s = brosse(S, Y, 31, 3.0, 260)
    C.pose(t, uni_c(c, Y.shape) * (1 + (0.07 if m > 0.5 else 0.05) * s)[..., None], m, r)


# ------------------------------------------------------------------ LES FLANCS
def flanc(nom, cote, p, cle):
    Y, S = plan(nom)
    g = 0 if cote < 0 else 1
    C = Couche(Y.shape)
    c, m, r = p["fond"](Y, S, g)
    C.c, C.m, C.r = c, m, r
    plat = 1 - doux(np.abs(S), Fo.S_PLAT - 0.007, Fo.S_PLAT - 0.003)
    pan = doux(np.abs(S), Fo.S_PLAT - 0.001, Fo.S_PLAT + 0.002) * (1 - doux(np.abs(S), Fo.S_PAN + 0.001, Fo.S_PAN + 0.004))
    nez = 1 - doux(Y, -0.956, -0.952)
    talon = doux(Y, 0.648, 0.652)
    d = dessin(Y, S)
    tout = np.minimum(np.minimum(d["tiges"], d["feuilles"]), np.minimum(d["boules"], d["etoile"]))

    # --- les pans coupés (le cadre)
    matiere(C, pan, p["pan"], Y, S, g)

    # --- ce que chaque couleur ajoute sous la gravure
    if cle == "Outlaw":
        # un filet rouge sur chaque pan coupé
        milieu = (Fo.S_PLAT + Fo.S_PAN) / 2
        C.pose(1 - doux(np.abs(np.abs(S) - milieu), 0.0115, 0.0135), uni_c(rgb(134, 16, 22), Y.shape), 0.0, 0.48)
    if cle == "Copperhead":
        # le vert-de-gris s'est logé sur les pans et le long des arêtes, en plaques
        n = fbm(Y * 13 + g * 3, S * 20, 4, 55)
        v = doux(n + 0.22 * doux(S, 0.095, 0.115), 0.84, 0.92)      # quelques plaques seulement, surtout en bas
        C.pose(v, patine(Y, S, g), 0.0, 0.70)
        C.pose(np.exp(-((Y + 0.975) / 0.0085) ** 4), patine(Y, S, g), 0.0, 0.70)   # la gorge du nez
    if cle == "DesertRose":
        # un coucher de soleil : ciel rose (profond en haut, poudré sur la crête) ; la tige d'or rose est la crête de la dune claire ;
        # tout en bas, la dune proche dans l'ombre
        crete = -Fo.AMP * np.cos((Y - Fo.Y_V0) / Fo.PAS * math.pi)
        corps_ = doux(Y, -0.952, -0.948) * (1 - doux(Y, 0.646, 0.650))
        ciel = (1 - doux(S - crete, -AA, AA)) * (1 - doux(-S, Fo.S_PAN - 0.002, Fo.S_PAN + 0.002)) * corps_
        rose = mel(uni_c(rgb(134, 30, 72), Y.shape), rgb(204, 86, 114), doux(S, -0.115, -0.045))
        rose = mel(rose, rgb(244, 170, 160), doux(S - crete, -0.040, -0.004))
        rose *= (1 + 0.12 * (bruit(Y * 520, S * 520, 61) - 0.5))[..., None]
        C.pose(ciel, rose, 0.0, 0.66)
        basse = 0.088 + 0.028 * np.sin((Y - Fo.Y_V0) / Fo.PAS * 0.5 * math.pi + 0.9) + 0.006 * np.sin(Y * 47)
        ombre_ = doux(S - basse, -AA, AA) * corps_
        mesa = mel(uni_c(rgb(116, 46, 42), Y.shape), rgb(154, 72, 54), rides(Y, S, 0.022))
        C.pose(ombre_, mesa, 0.0, 0.70)
        C.pose(np.exp(-((S - basse) / 0.0032) ** 2) * corps_, rgb(250, 226, 188), 0.0, 0.6)
    # --- le champ poinçonné entre les volutes
    if p["champ"] > 0:
        pas = 0.0100
        k = np.floor(Y / pas)
        q = np.hypot((Y / pas - k - 0.5), ((S / pas + 0.5 * (k % 2)) % 1 - 0.5))
        champ = doux(tout, 0.0060, 0.0100) * plat * doux(Y, -0.945, -0.935) * (1 - doux(Y, 0.60, 0.63))
        C.c *= (1 - p["champ"] * champ * (1 - doux(q, 0.22, 0.42)))[..., None]

    # --- la gravure : un trait d'ombre la cerne, puis chaque famille prend sa matière
    oc, of, ol = p["ombre"]
    ombre = np.exp(-(np.maximum(tout, 0) / ol) ** 2) * plat
    C.pose(of * ombre, uni_c(oc, Y.shape))
    for fam, q in (("tiges", p["grave"]), ("feuilles", p["feuille"]), ("boules", p["boule"])):
        matiere(C, dedans_(d[fam]) * plat, q, Y, S, g)
    matiere(C, dedans_(d["etoile"]) * plat, p["etoile"], Y, S, g)
    matiere(C, np.exp(-((d["etoile"] + 0.0030) / 0.0030) ** 2) * plat, p["etoile_bord"], Y, S, g)
    if cle == "GoldRush":
        # le laiton poli : un reflet sur le dos de chaque trait
        coeur = dedans_(np.minimum(d["tiges"], d["feuilles"]) + 0.0032) * plat
        C.pose(0.75 * coeur, rgb(254, 222, 140), 1.0, 0.32)
    if cle == "DesertRose":
        # la rose des sables, autour de la première et de la dernière vis
        for (y0, s0, _) in Fo.VIS:
            m_, trait, q = rosette(Y, S, y0, s0, 0.052)
            C.pose(m_, mel(uni_c(rgb(250, 196, 190), Y.shape), rgb(214, 100, 122), doux(q, 0.45, 0.95)), 0.0, 0.55)
            C.pose(trait * 0.95, rgb(112, 44, 58), 0.0, 0.6)

    # --- filets en travers : un derrière le nez, un devant le talon
    for y0, l in ((-0.9395, 0.0044), (0.6420, 0.0040)):
        t = np.exp(-((Y - y0) / l) ** 4)
        matiere(C, t, p["filet"], Y, S, g)
    # --- le nez et le talon
    matiere(C, nez, p["nez"], Y, S, g)
    matiere(C, talon, p["talon"], Y, S, g)
    # --- l'usure : la couleur est partie sur les arêtes
    us = 0.55 + 0.45 * doux(fbm(Y * 9, S * 9, 3, 30), 0.36, 0.62)
    ac, am, ar = p["arete"]
    for a in (Fo.S_PLAT, Fo.S_PAN):
        C.pose(us * np.exp(-((np.abs(S) - a) / p.get("liseres", 0.0046)) ** 2), ac, am, ar)
    for (y0, l) in ((Fo.Y_NEZ + 0.007, 0.0040), (Fo.Y_BOUCHE + 0.006, 0.0050), (0.664, 0.0050), (-0.954, 0.0036)):
        C.pose(0.8 * us * np.exp(-((Y - y0) / l) ** 2), ac, am, ar)
    # --- lunule sombre autour des vis
    for (y0, s0, rv) in Fo.VIS:
        q = np.hypot(Y - y0, S - s0)
        C.c *= (1 - 0.55 * np.exp(-((q - rv - 0.003) / 0.0045) ** 2))[..., None]
    C.c *= (1 - 0.16 * (1 - doux(Y, -1.040, -1.005)))[..., None]
    return C


# ------------------------------------------------------------------ DESSUS ET DESSOUS
def tranche(nom, cote, p, cle):
    Y, X = plan(nom)
    C = Couche(Y.shape)
    S = X + cote * 0.13                                     # la matière continue depuis le flanc
    c, m, r = p["fond"](Y, S, 2)
    C.c, C.m, C.r = c, m, r
    if cle == "GoldRush":                                   # une platine de laiton court sur le dos et sous le ventre
        matiere(C, 1 - doux(np.abs(X), 0.020, 0.022), (rgb(214, 164, 76), 1.0, 0.38), Y, X)
    if cle == "Copperhead":
        n = fbm(Y * 13 + 9, X * 24, 4, 56)
        C.pose(doux(n, 0.76, 0.86), patine(Y, X, 3), 0.0, 0.70)
    if cle == "DesertRose":                                 # un filet rose au milieu du dos et du ventre
        matiere(C, 1 - doux(np.abs(X), 0.016, 0.018), (rgb(206, 108, 126), 0.0, 0.58), Y, X)
    if cle == "Outlaw":
        for y0 in (-0.462,):
            q = np.abs(Y - y0)
            C.pose((1 - doux(q, 0.020, 0.022)), uni_c(rgb(134, 16, 22), Y.shape), 0.0, 0.48)
            C.pose(np.exp(-((q - 0.025) / 0.0032) ** 2), rgb(190, 194, 203), 1.0, 0.35)
    matiere(C, 1 - doux(Y, -0.956, -0.952), p["nez"], Y, X)
    matiere(C, doux(Y, 0.648, 0.652), p["talon"], Y, X)
    us = 0.55 + 0.45 * doux(fbm(Y * 9, X * 9, 3, 33), 0.36, 0.62)
    ac, am, ar = p["arete"]
    C.pose(us * np.exp(-((np.abs(X) - (Fo.E - Fo.C)) / 0.0046) ** 2), ac, am, ar)
    if cote < 0:
        # la trace du pouce autour de la rainure du poussoir : métal nu
        y0, y1, l, _ = Fo.RAIN
        q = np.maximum(np.maximum(y0 - Y, Y - y1), np.abs(X) - l)
        nu = {"Outlaw": rgb(160, 163, 172), "GoldRush": rgb(250, 214, 130), "Copperhead": rgb(244, 178, 124), "DesertRose": rgb(248, 200, 178)}[cle]
        C.pose(0.70 * (1 - doux(q, 0.002, 0.020)) * us, nu, 1.0, 0.34)
    else:
        cran = {"Outlaw": (rgb(132, 24, 30), 0.0, 0.48), "GoldRush": (rgb(112, 74, 32), 1.0, 0.5), "Copperhead": (rgb(60, 150, 134), 0.0, 0.65),
                "DesertRose": (rgb(132, 60, 74), 0.0, 0.6)}[cle]
        for k in range(5):
            t = np.exp(-((Y - (-0.800 + k * 0.062)) / 0.0085) ** 4)
            matiere(C, 0.9 * t, cran, Y, X)
    return C


# ------------------------------------------------------------------ LA LAME (toujours de l'acier)
def lame(p, cle):
    Y, Z = plan("lame")
    C = Couche(Y.shape)
    y = np.clip(Y, -2.2995, -0.85)
    w = Z - Fo.milieu(y)
    h, l = Fo.demi_haut(y), Fo.biseau(y)
    a = np.abs(w)
    s = brosse(Y, Z, 40)
    voile = 0.5 + 0.5 * np.sin(Y * 7.0 + Z * 5.0 + 0.4)
    C.c = mel(uni_c(p["plat"][0], Y.shape), p["plat"][1], doux(w, -0.05, 0.05))
    if cle == "GoldRush":
        # le reflet doré : de l'or chaud monte du talon, puis deux bandes en biais, l'acier reste gris entre elles
        q = Y - 1.3 * w + 0.05 * (fbm(Y * 6, Z * 14, 3, 70) - 0.5)       # la limite de la chauffe file en biais
        C.c = mel(C.c, rgb(192, 164, 118), 0.65 * doux(q, -2.05, -1.55))
        C.c = mel(C.c, rgb(214, 162, 74), doux(q, -1.62, -1.16))
        C.c = mel(C.c, rgb(176, 112, 52), 0.80 * doux(q, -1.22, -1.06))
        C.c = mel(C.c, rgb(236, 212, 158), 0.55 * np.exp(-((w + 0.040) / 0.010) ** 2) * doux(Y, -2.05, -1.75))
    if cle == "Copperhead":
        # des écailles gravées au talon de la lame, qui s'effacent vers la pointe
        d, var, dy = ecailles(Y, Z, 0.062, 0.046)
        f = doux(Y, -1.62, -1.20)
        C.c *= (1 - 0.24 * f * doux(d, 0.76, 0.95))[..., None]
        C.c *= (1 + 0.07 * f * np.clip(dy, -1, 1))[..., None]
        C.c = mel(C.c, rgb(196, 128, 90), 0.55 * doux(Y, -1.30, -1.08))       # la chaleur du cuivre au talon
    if cle == "DesertRose":
        C.c = mel(C.c, rgb(214, 172, 164), 0.30 * doux(Y, -1.24, -1.08))
    if cle == "Outlaw":
        C.c *= (1 + 0.10 * (fbm(Y * 5, Z * 16, 4, 71) - 0.5))[..., None]
    C.c *= (1 + 0.11 * s + 0.05 * (voile - 0.5))[..., None]
    C.m[:] = 1.0
    C.r = p.get("rug_lame", 0.395) + 0.07 * s + 0.03 * (1 - voile)
    # la gorge et ses lèvres
    g, pr = Fo.gorge(y)
    e = np.where(pr > 1e-4, a - g, 9.0)
    t = 1 - doux(e, -0.004, 0.001)
    gc, gm, gr = p["gorge"]
    if cle == "Copperhead":
        n = fbm(Y * 30, Z * 60, 3, 72)
        gcol = mel(uni_c(gc, Y.shape), rgb(52, 124, 112), doux(n, 0.52, 0.72))
        C.pose(t * 0.96, gcol, gm, gr)
    else:
        C.pose(t * 0.94, uni_c(gc, Y.shape) * (1 + 0.10 * s)[..., None], gm, gr)
    C.pose(0.9 * np.exp(-((e - 0.0018) / 0.0028) ** 2), p["levres"], 1.0, 0.34)
    # biseaux polis, d'un trait net
    b = doux(a, h - l - AA, h - l + AA) * (l > 0.0015)
    s2 = brosse(Z * 0.6 + Y * 0.8, Y, 51, 6, 210)
    C.pose(b, uni_c(p["poli"], Y.shape) * (1 + 0.04 * s2)[..., None], 1.0, 0.33)
    C.pose(0.70 * np.exp(-((a - (h - l)) / 0.0024) ** 2) * (l > 0.004), p["bord"], 1.0, 0.42)
    C.pose(b * (1 - doux(h - a, 0.003, 0.007)), p["fil"], 1.0, 0.33)
    # le ricasso : un filet, et une bague de la matière du manche
    t = np.exp(-((Y + 1.078) / 0.0034) ** 4)
    C.pose(0.9 * t, p["bord"] * 0.95, 1.0, 0.5)
    bague = {"Outlaw": rgb(176, 180, 190), "GoldRush": rgb(226, 178, 86), "Copperhead": rgb(206, 124, 78), "DesertRose": rgb(232, 170, 146)}[cle]
    C.pose(0.90 * doux(Y, -1.074, -1.052), bague, 1.0, 0.36)
    C.r = np.maximum(C.r, 0.325)
    return C


def poussoir(p, cle):
    Y, Z = plan("poussoir")
    C = Couche(Y.shape)
    s = brosse(Y * 0.7 + Z * 0.7, Z - Y, 60, 3, 240)
    c, bord, m, r = p["poussoir"]
    C.c[:] = c
    C.c *= (1 + 0.09 * s)[..., None]
    C.m[:] = m
    C.r = r + 0.05 * s
    co = np.array(Fo.poussoir())
    d = Fo.dist_ligne(Y, Z, np.concatenate([co, co[:1]]))
    C.pose(0.85 * np.exp(-(d / 0.0046) ** 2), bord, 1.0, 0.33)
    C.c *= (1 - 0.40 * doux(Z, -0.140, -0.130))[..., None]
    if cle == "Outlaw":                                     # le point rouge du cran
        q = np.hypot(Y + 0.725, Z + 0.182)
        C.pose(1 - doux(q, 0.012, 0.014), uni_c(rgb(150, 30, 34), Y.shape), 0.0, 0.42)
    return C


def tete(p, cle):
    A, B = plan("tete")
    q, an = np.hypot(A, B), np.arctan2(B, A)
    C = Couche(A.shape)
    s = 0.6 * bruit(q * 900, an * 1.2, 70) + 0.4 * bruit(q * 420, an * 2.5, 71) - 0.5
    c, anneau, m = p["vis"]
    C.c[:] = c
    C.c = C.c * (1 + 0.07 * s)[..., None]
    C.c = mel(C.c, anneau, 0.75 * np.exp(-((q - 0.0205) / 0.0022) ** 2))
    if cle == "Copperhead":
        C.c = mel(C.c, rgb(70, 166, 148), np.exp(-((q - 0.012) / 0.0030) ** 2))
    if cle == "Outlaw":
        C.c = mel(C.c, rgb(130, 24, 28), 1 - doux(q, 0.007, 0.009))
    C.m[:] = m
    C.r = 0.36 + 0.05 * s
    return C


def acier(p, cle):
    c, _, m, r = p["poussoir"]
    return P.uni("acier", c, m, r)


def bout(p, cle):
    A, B = plan("titane")
    C = Couche(A.shape)
    c, m, r = p["fond"](A, B, 3)
    C.c, C.m, C.r = c, m, r
    matiere(C, np.ones(A.shape, np.float32), p["talon"], A, B)
    return C


def bouche(p, cle):
    A, B = plan("bouche")
    C = Couche(A.shape)
    c, m, r = p["fond"](A, B, 4)
    C.c, C.m, C.r = c, m, r
    matiere(C, np.ones(A.shape, np.float32), p["nez"], A, B)
    C.c *= 0.94
    q = np.maximum(np.abs(A) - Fo.CAV_X, np.abs(B) - Fo.CAV_Z)
    ac, am, ar = p["arete"]
    C.pose(0.8 * np.exp(-((q - 0.008) / 0.004) ** 2), ac, am, ar)
    C.pose(1 - doux(q, 0.001, 0.005), rgb(60, 52, 48), 0.7, 0.5)
    return C


def noir(p, cle):
    return P.uni("noir", rgb(30, 29, 32), 0.0, 0.75)


def peindre(cle, dossier=ICI):
    t0 = time.time()
    p = PALETTES[cle]
    couches = {"flancG": lambda: flanc("flancG", -1, p, cle), "flancD": lambda: flanc("flancD", 1, p, cle),
               "dessus": lambda: tranche("dessus", -1, p, cle), "dessous": lambda: tranche("dessous", 1, p, cle),
               "lame": lambda: lame(p, cle), "poussoir": lambda: poussoir(p, cle), "tete": lambda: tete(p, cle), "acier": lambda: acier(p, cle),
               "noir": lambda: noir(p, cle), "titane": lambda: bout(p, cle), "bouche": lambda: bouche(p, cle)}
    K, M, R = np.zeros((RES, RES, 3), np.float32), np.ones((RES, RES), np.float32), np.full((RES, RES), 0.45, np.float32)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex:
        faites = {n: ex.submit(f) for n, f in couches.items()}
        faites = {n: f.result() for n, f in faites.items()}
    # le fond de l'atlas (jamais vu) : la teinte moyenne du manche, pour que les petites versions de la carte ne bavent pas
    K[:] = faites["flancG"].c.reshape(-1, 3).mean(0)
    M[:] = float(faites["flancG"].m.mean() > 0.5)
    for nom, C in faites.items():
        x, y = P.ILES[nom][:2]
        w, h = P.taille(nom)
        z = (slice(y, y + h), slice(x, x + w))
        K[z], M[z], R[z] = np.clip(C.c, 0, 1), np.clip(C.m, 0, 1), np.clip(C.r, 0.32, 1)
        for a in (K, M, R):                                  # 4 px de marge autour de chaque île
            for d in range(1, 4):
                if y - d >= 0: a[y - d, x:x + w] = a[y, x:x + w]
                if y + h - 1 + d < RES: a[y + h - 1 + d, x:x + w] = a[y + h - 1, x:x + w]
    # métal : jamais plus sombre que 88 sur son canal le plus fort (noir pur dans Roblox)
    k = K.max(-1)
    s = (M > 0.5) & (k < 88 / 255)
    K[s] *= (88 / 255 / np.maximum(k[s], 1e-3))[:, None]
    for suf, a in (("Couleur", K), ("Metal", M), ("Rugosite", R)):
        P.ecrire(a, os.path.join(dossier, "K_Quickdraw_%s_%s.png" % (cle, suf)))
    print("PEINT %-11s en %.1f s ; métal remonté sur %.2f %%" % (cle, time.time() - t0, 100 * s.mean()), flush=True)


if __name__ == "__main__":
    for cle in (sys.argv[1:] or list(PALETTES)):
        peindre(cle)
