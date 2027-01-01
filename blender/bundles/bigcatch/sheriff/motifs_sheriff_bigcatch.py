# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : LES MOTIFS DES 4 COULEURS, redessinés pour la longueur du Sheriff. Mêmes dessins et mêmes teintes que le couteau
(blender/couteaux/couleurs/BigCatch/palettes.py : tigre, bouchon, joues_bleues, arc_en_ciel, nag_poivre), mais mesurés en millimètres.
Repères reçus : S = mm depuis le museau le long du poisson (ouïe vers 45, ligature 1 vers 137-148, ligature 2 vers 275-291, virole vers 331) ; v et b = +1 au ventre, -1 au dos ;
e = mm derrière le bord de l'ouïe ; dm = mm en travers pour une unité de b.
"""
import math
import numpy as np
from peindre_bigcatch import rgb, mel
from formes_bigcatch import doux

LONG = 107.0                                         # le corps du couteau, en mm


def dedans(x, a0, a1, m=0.35):
    return doux(x, a0 - m, a0 + m) * (1 - doux(x, a1 - m, a1 + m))


# FIRE TIGER : de grandes rayures noires, larges au dos, en pointe vers le ventre, penchées vers la queue
RAYURES = ((60, 0.60, 3.3), (76, 0.34, 2.9), (92, 0.62, 3.3), (108, 0.38, 2.8), (123, 0.55, 2.6), (160, 0.50, 3.2), (178, 0.40, 3.4), (196, 0.55, 3.5), (214, 0.34, 3.5), (231, 0.60, 3.9), (247, 0.30, 3.5), (262, 0.56, 3.5),
           (300, 0.36, 2.9), (315, 0.56, 2.7))


def tigre(C, z):
    S, v = z["S"], z["v"]
    n = 1.5 * np.sin(v * 7 + 1.3) + 0.9 * np.sin(v * 17)
    for i, (p, bas, larg) in enumerate(RAYURES):
        c = p + n * (1 if i % 2 else -1) + 4.6 * v
        lg = larg * np.clip((bas - v) / (bas + 0.55), 0, 1) ** 0.60
        C.pose(0.98 * (1 - doux(np.abs(S - c), lg - 0.25, lg + 0.25)) * (v < bas), rgb(18, 28, 20), 0.0, 0.42)


# BOBBER : rouge devant, blanc derrière. L'équateur du bouchon tombe sur la bande du barillet : la bague bleu nuit fait tout le tour de l'arme d'un seul trait
BAGUE, LARGE = -18.3, 3.9                                 # (mm, le long du canon)


def bouchon(C, z):
    S, v = z["P"][:, 1], z["v"]
    relief = 1 - 0.16 * z["zone"] * (1 - doux(z["r"], 0.10, 0.70))
    rouge = mel(np.broadcast_to(rgb(214, 26, 26), C.c.shape), rgb(150, 12, 20), doux(-v, 0.25, 0.95))
    blanc = mel(np.broadcast_to(rgb(226, 224, 216), C.c.shape), rgb(180, 190, 204), doux(-v, 0.30, 0.95))
    k = doux(S, BAGUE - 0.35, BAGUE + 0.35)
    e = mel(rouge, blanc, k) * relief[..., None]
    e = mel(e, mel(np.broadcast_to(rgb(116, 8, 16), C.c.shape), rgb(112, 126, 150), k), 0.90 * z["zone"] * z["filet"])
    C.pose(np.ones_like(S), e, 0.0, 0.36)
    C.pose(dedans(S, BAGUE - LARGE, BAGUE + LARGE), rgb(24, 34, 62), 0.0, 0.38)
    for p in (-LARGE - 4.2, LARGE + 4.2):
        C.pose(dedans(S, BAGUE + p - 1.1, BAGUE + p + 1.1), rgb(244, 242, 234) if p < 0 else rgb(214, 26, 26), 0.0, 0.38)


# BLUEGILL : barres sombres du crapet, poitrail orange, la tache noire de l'ouïe cerclée de bleu clair, joues à vermicules turquoise
BARRES = (66, 86, 106, 126, 162, 184, 206, 228, 250, 302, 320)


def crapet(C, z):
    S, v = z["S"], z["v"]
    for i, p in enumerate(BARRES):
        lg = (5.4 if p < 140 or p > 290 else 6.2) * (1 + 0.20 * np.sin(v * 5 + i))
        C.pose(0.82 * (1 - doux(np.abs(S - p - 2.6 * v), lg * 0.55, lg)) * (1 - doux(v, 0.15, 0.40)), rgb(30, 34, 96), None, None)
    C.pose(doux(v + 0.10 * np.sin(S / LONG * 9), 0.26, 0.52) * (1 - doux(S, 112, 150)), rgb(244, 116, 16), 0.0, 0.38)
    d = np.hypot((z["e"] - 4.6) / 6.2, (z["b"] + 0.30) * z["dm"] / 7.0) + 9 * (z["t"] > 9)
    C.pose(1 - doux(d, 1.10, 1.22), rgb(96, 190, 246), 0.2, 0.38)
    C.pose(1 - doux(d, 0.84, 0.92), rgb(16, 16, 30), 0.0, 0.40)
    t = 1 - doux(np.abs(np.sin(v * 9 + S / LONG * 13)), 0.16, 0.28)
    C.pose(0.9 * t * (z["e"] < -2.0) * doux(v, -0.15, 0.05) * (1 - doux(v, 0.55, 0.70)), rgb(70, 206, 240), 0.2, 0.40)


# RAINBOW TROUT : la large bande rose, et le poivre noir serré au dos
def arc_en_ciel(C, z):
    S, v, b = z["S"], z["v"], z["b"]
    bande = 1 - doux(np.abs(v - 0.14 + 0.04 * np.sin(S / LONG * 8)), 0.26, 0.44)
    sombre = 1 - 0.38 * z["filet"] * z["zone"]
    rose = mel(np.broadcast_to(rgb(240, 74, 136), C.c.shape), rgb(255, 146, 178), z["zone"] * (1 - doux(z["r"], 0.25, 0.85)) * 0.8)
    C.pose(0.94 * bande * doux(S, 14, 26), rose * sombre[..., None])
    for cote, graine in ((1, 77), (-1, 78)):
        rng = np.random.default_rng(graine)
        q = np.nonzero(z["cote"] == cote)[0]
        q = q[np.argsort(S[q])]
        Sq = S[q]
        for _ in range(250):
            ps, pv = rng.uniform(40, 329), -0.93 + 1.34 * rng.random() ** 1.5
            rr = rng.uniform(1.0, 1.75) * (1.15 if pv < -0.3 else 0.9)
            k = q[np.searchsorted(Sq, ps - 2.6):np.searchsorted(Sq, ps + 2.6)]
            d = np.hypot(S[k] - ps, (b[k] - pv) * z["dm"][k])
            t = 1 - doux(d, rr - 0.22, rr + 0.22)
            C.c[k] = mel(C.c[k], rgb(26, 24, 34), t)
            C.m[k] *= 1 - t
            C.r[k] += (0.42 - C.r[k]) * t


def nag_poivre(C, z):
    la, lo = z["la"] * 114.2857, z["lo"] * 114.2857
    rng = np.random.default_rng(5)
    for _ in range(int(np.clip(la * lo / 40, 9, 46))):
        pu, pv = rng.uniform(0.05, 0.95), rng.uniform(0.15, 0.80)
        rr = rng.uniform(0.95, 1.45)
        C.pose(1 - doux(np.hypot((z["u"] - pu) * la, (z["v"] - pv) * lo), rr - 0.2, rr + 0.2), rgb(40, 28, 44), 0.0)


# ce que le Sheriff a en plus du couteau : creux du fil et des vis assortis au métal, coeur des culots, voile de la lame passé sur l'acier gravé
PLUS = {
    "FireTiger": dict(flanc=tigre, fil_creux=rgb(44, 50, 46), culot=rgb(255, 88, 16), bande=rgb(178, 214, 44)),
    "Bobber": dict(flanc=bouchon, fil_creux=rgb(24, 32, 58), culot=rgb(214, 26, 26), bande=rgb(40, 58, 116)),
    "Bluegill": dict(flanc=crapet, fil_creux=rgb(66, 34, 20), culot=rgb(244, 116, 16), bas_f=rgb(168, 62, 12), voile=rgb(206, 240, 322)),
    "RainbowTrout": dict(flanc=arc_en_ciel, nageoire=nag_poivre, fil_creux=rgb(74, 42, 54), culot=rgb(236, 60, 124), voile=rgb(280, 222, 246)),
}
