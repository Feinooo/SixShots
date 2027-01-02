# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN : LA PEINTURE. Python seul, moins d'une minute :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B peindre_blackthorn.py [couleur] [dossier]
Les matières et la palette sont CELLES DU COUTEAU (../couteau/matieres_blackthorn.py, ../couteau/palettes_blackthorn.py, lues telles quelles) : même acier noirci, même biseau, même micarta, mêmes boulons, même marque.
Ici on dit seulement où va quoi. On lit _cache/ (deplier_numpy.py, ombre_numpy.py) et on peint EN VOLUME : chaque texel connaît sa place sur l'arme (mm), sa normale, son genre (loc[0]), son ombre, son arête.
Genres : 0 face, 1 chanfrein, 2 chant ; boulons 10 à 14 ; lames 20 plat, 21 fil, 22 biseau, 23 contre-tranchant, 24 épaule, 25 bande à dents, 26 gorge, 27 plongée, 28 dans la fente, 29 chant ; barillet 30 fût, 31 chanfreins, 32 faces, 34 cannelure, 35 chambre ; 40 cartouche.
"""
import os, sys, time, math
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_blackthorn as F
import palettes as Pa
from palettes import Mt, Fc, rgb, LAITON, LAITON_C, AMORCE, PLOMB
Couche, doux, bande, bruit, fbm, vol = Mt.Couche, Mt.doux, Mt.bande, Mt.bruit, Mt.fbm, Mt.vol
RES = 2048
V = np.array
S = 1 / 165.0                                                       # un millimètre du revolver, en studs du couteau : la hauteur du canon vaut la largeur de la lame, donc même grain à l'oeil


def aa_(T):
    return 0.7 / np.maximum(T["dens"], 2)


def trait(q, l, aa):
    """1 sur une ligne de demi-largeur l, q = distance au milieu"""
    return 1 - doux(np.abs(q), l - aa, l + aa)


def genre(T):
    return np.rint(T["loc"][:, 0]).astype(int)


def pres(d, l):
    """1 contre une ligne, fondu sur l (mm)"""
    return np.exp(-np.maximum(d, 0) / l)


# ------------------------------------------------------------------ LES LAMES (canon, baïonnette)
def lame(T, p, piece):
    """la lame du couteau : plat noirci brossé long, arête d'éclat, grand biseau clair, fil poli, contre-tranchant, bande à dents meulée, gorge en V"""
    P, ao, ar = T["pos"], T["ao"], T["ar"]
    Y, Z, g, aa = P[:, 1], P[:, 2], genre(T), aa_(T)
    bai = piece == "Baionnette"
    if bai:
        u, v = F.bai_uv(Y, Z)
        k = 1.5 * S                                                 # elle est petite : son grain aussi
        a, E, cz = F.b_bis(u), F.b_fil(u), F.b_ctr(u)
        l, h, haut = u * k, v, F.b_dos(u)
        pointe, talon = doux(u, 60, 100), u > 19.6
        milieu, larg, e1 = 0.5 * (a + haut), 0.6, 0.16
    else:
        k = S
        a, E, cz = F.z_bis(Y), F.z_fil(Y), F.EPAULE(Y)
        l, h, haut = Y * k, Z, F.ze_dos(Y)
        pointe, talon = doux(-Y, 165, 226), Y < F.Y_TALON + 0.5
        milieu, larg, e1 = 0.5 * (a + cz), 1.0, 0.26
    plat = (g == 20) | (g == 24) | (g == 26) | (g == 0)
    usure = 0.62 * pres(np.abs(h - a), 0.9 * larg) * talon + 0.46 * pres(np.abs(h - cz), 1.25 * larg) + 0.26 * pointe
    C = Mt.acier_noirci(l, (h - milieu) * k, ao, ar, p, np.clip(usure + 0.25 * ar, 0, 1))
    if p["lame"] == "trempe":
        d = np.clip(np.abs(h - a) / (24.7 if not bai else 10.0), 0, 1)      # la chaleur vient du biseau : violet contre l'arête, bleu, puis l'acier noir (recette du couteau)
        Mt.trempe(C, 0.15 + 0.85 * d, l, h * k, (0.92 * (1 - 0.72 * doux(d, 0.35, 0.85)) * (1.0 if bai else 1 - 0.70 * doux(Y, -84, -66)))[:, None], p.get("teintes", Mt.TREMPE))
    C.pose(0.42 * pres(np.abs(h - a), 3.3 * larg) * talon * plat, rgb(p["plat_clair"]))      # le halo clair le long du biseau
    if not bai:                                                     # deux reflets doux traversent le plat : jamais un trou noir
        q = Y + 0.7 * (Z - 64)
        C.c *= (1 + 0.20 * (np.exp(-((q + 108) / 25.0) ** 2) + 0.75 * np.exp(-((q + 190) / 15.0) ** 2)))[:, None]
    C.pose(0.50 * pointe * plat, rgb(p["plat_clair"]))
    C.pose(0.34 * (g == 24), rgb(p["plat_clair"]))
    C.pose(0.60 * trait(h - cz - (0.3 if not bai else 0.0), e1, aa) * (plat | (g == 23)), rgb(p["eclat"]), None, 0.37)      # l'arête de l'épaule
    # la bande à dents, meulée en travers
    d = ((g == 25) | (bai & (g == 20) & (v > 3.1) & (u > 21.6) & (u < 63.4)) if bai else (g == 25)).astype(np.float32)
    crete, pied = (doux(v, 4.4, 5.6), 1 - doux(v, 3.1, 3.6)) if bai else (doux(Z, 81.6, 83.8), 1 - doux(Z, 77.6, 78.6))
    sm = bruit(l * 210, h * k * 24, 25) - 0.5
    C.pose(0.92 * d, rgb(p["dent"]) * (1 + 0.22 * sm)[:, None], p["metal_biseau"], 0.40)
    C.h = C.h * (1 - d) + 0.00022 * sm * d
    C.pose(0.75 * d * crete, rgb(p["dent_pic"]), None, 0.37)
    C.pose(0.60 * d * pied, rgb(p["plat_sombre"]))
    if not bai:                                                     # la gorge : le mur du haut dans l'ombre, celui du bas dans la lumière
        d, gz = (g == 26).astype(np.float32), (Z - F.GORGE[0][1]) / F.GORGE[2]
        C.pose(d * doux(gz, 0.05, 0.35), rgb(p["gorge_sombre"]), None, 0.50)
        C.pose(0.62 * d * (1 - doux(gz, -0.60, -0.15)), rgb(p["gorge_clair"]), 0.40, 0.37)
    # le grand biseau, puis le fil
    f = np.clip((h - a) / np.where(np.abs(E - a) < 1e-3, 1e-3, E - a), 0, 1).astype(np.float32)
    bis = ((g == 22) | (g == 21)).astype(np.float32)
    B = Mt.biseau_clair(l, f, ao, p)
    if p["lame"] == "trempe":
        Mt.trempe(B, 0.30 * (1 - f), l, h * k, 0.16 + 0.44 * (1 - doux(f, 0.0, 0.55))[:, None], p.get("teintes", Mt.TREMPE))
    C.melange(B, bis)
    C.pose(0.72 * trait(np.abs(h - a) - e1 * 0.6, e1, aa) * plat * talon, rgb(p["eclat"]), None, 0.37)      # l'arête haute : un trait de lumière
    sc = 0.6 * bruit(l * 5, (h - 0.5 * (cz + haut)) * k * 560, 27) + 0.4 * bruit(l * 2.2, (h - 0.5 * (cz + haut)) * k * 190, 29) - 0.5
    d = (g == 23).astype(np.float32)
    C.pose(d, rgb(p["contre"]) * ((0.80 + 0.12 * doux(h, cz, haut)) * (1 + 0.26 * sc))[:, None], 0.50, 0.36)
    C.h = C.h * (1 - d) + 0.00018 * sc * d
    C.pose((g == 27) * 1.0, rgb(p["plongee"]), p["metal_biseau"], 0.38)
    st = bruit(P[:, 0] * S * 900, (Y + Z) * S * 3, 28) - 0.5
    C.pose((g == 29) * 1.0, rgb(p["tranche"]) * (1 + 0.16 * st)[:, None], p["metal_plat"], 0.44)
    fil = (g == 21) | ((g == 29) & (np.abs(h - E) < 0.6) & talon)
    C.pose(fil * 1.0, rgb(p["fil"]), 0.34, 0.33)
    C.h *= 1 - fil
    C.pose((g == 28) * 1.0, rgb(p["noir_creux"]) * 1.25, 0.3, 0.60)
    C.pose(0.65 * doux(ar, 0.35, 0.9) * doux(ao, 0.45, 0.8) * ((g == 25) | (g == 29)) * ~fil, rgb(p["dent_pic"]), None, 0.38)
    if not bai:
        r = Mt.rayures(l, h * k, (-230 * S, -52 * S, 40 * S, 80 * S), 77, 26, 0.10, 0.00060) * plat
        C.pose(0.34 * r, rgb(p["eclat"]), None, 0.42)
    bouts = doux(u, 20, 27) * (1 - doux(u, 97, 104)) if bai else doux(Y, -227.5, -217) * (1 - doux(Y, -84, F.Y_TALON - 0.5))
    T["braise"] = (np.where(fil, 1.0, f), np.maximum(bis, fil) * bouts)
    return C


# ------------------------------------------------------------------ LE NOIR MAT (carcasse, garde, bande, pontet, pommeau, guidon, hausse, grue)
def garde(T, p, piece):
    P, N = T["pos"], T["nor"]
    X, Y, Z = P.T
    g, aa = genre(T), aa_(T)
    frotte = np.zeros(len(P), np.float32)
    if piece == "Corps_Carcasse":
        plaque_ = (Y < -48.0) & (Y > -58.5) & (Z > -2)
        frotte += 0.34 * plaque_ * doux(np.abs(X), 11.5, 15.0)      # la garde : ses bords frottent partout
        frotte += 0.36 * (Z < 0) * doux(-Z, 14, 27) * (np.abs(X) < 4.9)      # le dessous du pontet
        frotte += 0.50 * (Y < -66) * (Z < 0) * doux(-Y, 66, 76)     # le bout du quillon
        frotte += 0.30 * doux(np.abs(X), 14.0, 19.0) * (Y > 7)      # le bouclier, derrière le barillet
    if piece == "Corps_Crosse":
        frotte += 0.34 * doux(-Z, 108, 120) + 0.30 * (Y < 33) * doux(-Y, -33, -27)      # le pommeau : le bec et le dessous
    # l'usure des arrondis : le milieu de la rondeur, par plages (là où ça frotte), jamais un trait continu
    nf = np.where(((Y < F.GARDE_Y[1] + 0.1) & (Y > F.GARDE_Y[0] - 0.1) & (piece == "Corps_Carcasse") & (np.abs(X) > 4.8)) | (piece == "Grue"), np.abs(N[:, 1]), np.abs(N[:, 0]))
    rond = (g == 1) * (1 - doux(np.abs(nf - 0.66), 0.10, 0.42))
    plage = doux(vol(P * S, 7.5, 3, 131), 0.36, 0.66)
    frotte += rond * (0.30 + 0.38 * plage)
    C = Mt.noir_mat(P * S, T["ao"], T["ar"] * (0.58 + 0.38 * plage), p, np.clip(frotte, 0, 1))
    if piece in ("Corps_Carcasse", "Grue"):                         # le joueur a cette masse noire sous les yeux, de dos et souvent à l'ombre : un peu plus claire que la garde du couteau, moins de métal, sinon c'est un trou noir
        C.c *= (1.20 + 0.16 * doux(N[:, 1], 0.3, 0.9))[:, None]
        C.m *= 0.75
    if piece == "Corps_Carcasse":                                   # notre marque : un barillet de face, gravé des deux côtés
        c, r = F.MARQUE
        plan = np.abs(N[:, 0]) > 0.8
        en = lambda d: Fc.marque_encre((Y - c[0]) / r, (Z + d - c[1]) / r, aa / r) * plan * (np.abs(X) > 8)
        q = p if sum(p["marque"]) > 2 * sum(p["noir"]) else {**p, "marque": p["noir_arete"]}      # lames claires : leur marque est sombre, la carcasse reste noire
        Mt.graver(C, en(0), q, pente=en(0.26) - en(-0.26))
    if piece == "Corps_Canon":                                      # le guidon : dos mat vers l'oeil, sa pente quadrillée au burin
        k = doux(N[:, 1], 0.30, 0.55) * (Z > 72)
        C.pose(0.55 * k, rgb(p["noir_creux"]) * 1.3, 0.2, 0.66)
        t = trait(((Z / 1.5) % 1.0) - 0.5, 0.16, aa / 1.5) * k
        C.pose(0.8 * t, rgb(p["noir_creux"]), 0.2, 0.66)
        C.h -= 0.0012 * t
    return C


def hausse(T, p, piece):
    C = Mt.noir_mat(T["pos"] * S, T["ao"], T["ar"], p)
    k = doux(T["nor"][:, 1], 0.70, 0.92)                            # la face que voit le tireur : mate et sombre, le guidon ressort
    C.pose(0.75 * k, rgb(p["noir_creux"]) * 1.35, 0.15, 0.68)
    return C


# ------------------------------------------------------------------ LA CROSSE
_d = F.AXE_CR[-1] - F.AXE_CR[4]
_d = _d / np.hypot(*_d)


def micarta(T, p, piece):
    P, N = T["pos"], T["nor"]
    Y, Z = P[:, 1], P[:, 2]
    x = np.abs(P[:, 0])
    a = F.dist_ligne(Y, Z, F.DEV_CR)
    b = F.dist_ligne(Y, Z, F.DOS_CR)
    h = F.dist_ligne(Y, Z, F.HAUT_CR)
    l = Y * _d[0] + Z * _d[1]
    t = Y * -_d[1] + Z * _d[0] + np.sign(a - b) * 0.8 * np.maximum(11.5 - x, 0)      # la toile se déroule sur l'arrondi
    frotte = 0.50 * pres(h - 0.6, 1.6) + 0.30 * pres(np.abs(a - 2.0), 1.6) + 0.22 * pres(np.abs(b - 2.0), 1.5)
    C = Mt.micarta(l * S, t * S, x * S, T["ao"], np.maximum(T["ar"] * 0.6, frotte * doux(x, 6.0, 8.5)), p)
    # sur les chants ronds (ce que le joueur a sous les yeux), la toile est poncée : elle se devine, sans écailles
    k = 1 - doux(np.abs(N[:, 0]), 0.45, 0.88)
    if p["manche"] == "toile":
        C.pose(0.62 * k, rgb(p["micarta"]) * (0.94 + 0.16 * (fbm(l * S * 5, t * S * 9, 3, 57) - 0.5))[:, None] * 0.98)
        C.h *= 0.75 - 0.55 * k
    # le creux du doigt, fraisé comme sur le manche du couteau : bord du haut dans l'ombre, bord du bas qui accroche la lumière
    c0 = F.CREUX
    def creux(l_, w):
        return 1 - doux((np.hypot((l_ - c0[0] @ _d) / c0[1], (Y * -_d[1] + Z * _d[0] - (c0[0][0] * -_d[1] + c0[0][1] * _d[0])) / c0[2]) - 1) * c0[2], -w, w)
    c1 = creux(l, 0.35)
    C.h -= 0.0045 * (c1 - creux(l, 1.1))
    C.pose(np.clip(0.95 * (creux(l + 1.3, 0.6) - creux(l, 0.4)), 0, 1) * c1 + 0.14 * c1, rgb(p["micarta_creux"]), None, 0.80)
    C.pose(0.70 * np.clip(creux(l + 1.0, 0.5) * 0 + creux(l - 0.9, 0.4) - c1, 0, 1), rgb(p["micarta_arete"]))
    C.pose(0.55 * np.clip(c1 - creux(l - 1.5, 0.6), 0, 1) * (l < c0[0] @ _d), rgb(p["micarta_creux"]) * 0.85)
    C.c *= 1.05                                                     # sa densité d'atlas est plus faible que celle du couteau : on rattrape sa clarté moyenne
    for c in F.BOULONS:                                             # l'ombre des boulons dans la toile
        r = np.hypot(Y - c[0], Z - c[1])
        C.pose(0.60 * (1 - doux(r, F.R_BOULON, F.R_BOULON + 2.0)), rgb(p["micarta_creux"]) * 0.7, None, 0.82)
    C.pose(0.50 * (1 - doux(Z + 89.6, 0.0, 4.0)), rgb(p["micarta_creux"]) * 0.7)
    return C


def soie(T, p, piece):
    P = T["pos"] * S
    C = Couche(len(P), rgb(p["soie"]), 0.55, 0.43)
    s = bruit(P[:, 1] * 4, P[:, 0] * 500 + P[:, 2] * 90, 81) - 0.5
    C.c *= (1 + 0.20 * s)[:, None]
    C.r += 0.06 * s
    C.pose(0.8 * doux(T["ar"] + 0.4 * (vol(P, 50, 2, 83) - 0.5), 0.25, 0.75), rgb(p["soie_arete"]), None, 0.38)
    C.pose(0.5 * (1 - doux(T["ao"], 0.1, 0.6)), rgb(p["noir_creux"]), None, 0.55)
    return C


_BO = [(F.BOULONS[0], F.R_BOULON, 0.9), (F.BOULONS[1], F.R_BOULON, 2.3), (F.VIS_C[0][0], F.VIS_C[0][1], 0.35), (F.VIS_C[1][0], F.VIS_C[1][1], 1.9), (F.PIV, F.R_BOULON_B, 0.5)]


def boulon(T, p, piece):
    P, g = T["pos"], genre(T)
    D = np.stack([np.hypot(P[:, 1] - c[0], P[:, 2] - c[1]) for c, _, _ in _BO], 1)
    i = D.argmin(1)
    c, r, an = (np.array([b[q] for b in _BO])[i] for q in range(3))
    u, v = (P[:, 1] - c[:, 0]) / r, (P[:, 2] - c[:, 1]) / r
    face = np.where(g == 12, 0.0, 1.0)
    C = Mt.boulon(u * np.cos(an) + v * np.sin(an), -u * np.sin(an) + v * np.cos(an), face, T["ao"], p)
    C.pose(((g == 13) | (g == 14)) * 1.0, rgb(p["boulon_creux"]), 0.4, 0.60)
    return C


# ------------------------------------------------------------------ PIÈCES TOURNÉES
def tourne(T, p, axe, usure=None, rayon=None):
    """acier noirci tourné : le brossé fait le tour de l'axe Y"""
    P, N = T["pos"], T["nor"]
    X, Z = P[:, 0], P[:, 2] - axe
    r, an = np.hypot(X, Z), np.arctan2(X, Z)
    face = np.abs(N[:, 1]) > 0.75
    t = np.where(face, r, P[:, 1])
    C = Mt.acier_noirci(an * (rayon or 12.0) * S * 0.6, t * S, T["ao"], T["ar"], p, usure)
    return C, an, r


def tube(T, p, piece):
    Y = T["pos"][:, 1]
    aa = aa_(T)
    C, an, r = tourne(T, p, F.ZB, np.clip(0.55 * T["ar"] + 0.34 * pres(Y - F.BOUT_Y, 5.0), 0, 1))
    C.pose(0.30 * (r > F.R_AME + 1), rgb(p["plat_clair"]))
    dehors = r > F.R_AME + 0.3
    C.pose(0.85 * (Y < F.BOUT_Y + 1.35) * dehors, rgb(p["contre"]), 0.60, 0.35)      # la couronne fraisée, acier nu
    C.pose(((r < F.R_AME + 0.25) & (Y > F.BOUT_Y + 2.1)) * 1.0, rgb(p["noir_creux"]), 0.3, 0.62)
    return C


def barillet(T, p, piece):
    P = T["pos"]
    X, Y, Z = P.T
    g, aa = genre(T), aa_(T)
    an = np.arctan2(X, Z - F.ZC)
    phi = an % (math.pi / 3) - math.pi / 6      # angle depuis le milieu de la cannelure la plus proche
    bord = F.bord_cannelure(np.minimum(Y, F.Y_BOUT_CAN - 0.02))
    d = np.where(Y < F.Y_CAN, (np.abs(phi) - bord) * F.R_BAR, np.hypot(phi * F.R_BAR, Y - F.Y_CAN) - math.sqrt(F.RHO ** 2 - (F.RHO - F.PROF) ** 2))      # distance au bord de la cannelure (mm)
    fut, can = (g == 30).astype(np.float32), (g == 34).astype(np.float32)
    usure = np.clip(0.62 * pres(np.abs(d), 0.9) * (fut + can) + 0.34 * pres(np.abs(Y - F.CY1 + 1.0), 1.2) * fut + 0.5 * T["ar"], 0, 1)
    C, _, r = tourne(T, p, F.ZC, usure, F.R_BAR)
    C.c *= (1 + 0.07 * np.sin(an * 3 + 0.8))[:, None]               # une face un peu plus passée que l'autre : la rotation se voit
    C.pose(0.20 * fut, rgb(p["plat_clair"]))
    C.pose(0.80 * trait(d - 0.1, 0.24, aa) * (fut + can), rgb(p["eclat"]), None, 0.37)
    C.pose(0.45 * can * (1 - doux(np.abs(d), 0.4, 2.6)) + 0.30 * can, rgb(p["plat_sombre"]))
    # les crans d'arrêt, entre deux cannelures, et le filet du tour
    q = ((an + math.pi / 6) % (math.pi / 3) - math.pi / 6) * F.R_BAR
    cran = np.hypot(np.maximum(np.abs(q) - 0.9, 0), np.maximum(np.abs(Y + 2.2) - 1.5, 0)) - 0.55
    C.pose((1 - doux(cran, -aa, aa)) * fut, rgb(p["noir_creux"]), 0.3, 0.56)
    C.pose(0.65 * trait(cran - 0.35, 0.16, aa) * fut, rgb(p["eclat"]), None, 0.38)
    C.h -= 0.0020 * (1 - doux(cran, -0.25, 0.1)) * fut
    for y0 in (-39.4, 3.2):
        C.pose(0.85 * trait(Y - y0, 0.28, aa) * fut, rgb(p["noir_creux"]), 0.3, 0.55)
        C.pose(0.45 * trait(np.abs(Y - y0) - 0.5, 0.14, aa) * fut, rgb(p["eclat"]))
        C.h -= 0.0010 * trait(Y - y0, 0.28, aa) * fut
    C.pose(0.80 * (g == 31), rgb(p["dent_pic"]) * 0.92, 0.60, 0.36)
    face = (g == 32).astype(np.float32)
    for i in range(6):
        a = math.radians(60 * i)
        e = np.hypot(X - F.OFF_CH * math.sin(a), Z - F.ZC - F.OFF_CH * math.cos(a))
        C.pose(0.8 * trait(e - F.R_CH - 0.5, 0.30, aa) * face, rgb(p["eclat"]), None, 0.37)
    C.pose(0.55 * (1 - doux(T["ao"], 0.15, 0.6)) * (g < 33), rgb(p["noir_creux"]))
    return C


def petit_acier(T, p, piece):
    """chien, détente, étoile : acier noirci, les arêtes usées claires"""
    P = T["pos"]
    g, aa = genre(T), aa_(T)
    C = Mt.acier_noirci(P[:, 2] * S, (P[:, 1] + 0.7 * P[:, 0]) * S, T["ao"], T["ar"], p, np.clip(0.75 * T["ar"] + 0.16, 0, 1))
    C.pose(np.full(len(P), 0.28), rgb(p["plat_clair"]))
    C.pose(0.60 * (g == 1), rgb(p["eclat"]), None, 0.38)
    if piece == "Chien":                                            # la crête striée, usée par le pouce
        N = T["nor"]
        u = P[:, 1] * 0.94 + P[:, 2] * 0.34
        k = doux(N[:, 2], 0.25, 0.5) * (P[:, 1] > 34.0) * (P[:, 2] > 73.5) * (np.abs(P[:, 0]) < 5.2)
        t = trait((u / 1.25) % 1.0 - 0.5, 0.20, aa / 1.25) * k
        C.pose(0.55 * k, rgb(p["eclat"]), None, 0.38)
        C.pose(t, rgb(p["noir_creux"]), 0.3, 0.58)
        C.h -= 0.0020 * t
    if piece == "Detente":                                          # la face du doigt, polie par l'usage
        C.pose(0.55 * doux(-T["nor"][:, 1], 0.4, 0.8), rgb(p["eclat"]), 0.6, 0.35)
    return C


def etui(T, p, piece):
    """laiton vieilli : gorge du culot, amorce"""
    _, r, y = T["loc"].T
    P = T["pos"]
    l, lc = rgb(p.get("laiton", LAITON)), rgb(p.get("laiton_clair", LAITON_C))
    C = Couche(len(r), l, 0.85, 0.40)
    n = vol(P * S, 40, 3, 71) - 0.5
    C.c *= (1 + 0.34 * n)[:, None]
    C.r += 0.10 * n
    cul = doux(T["nor"][:, 1], 0.7, 0.9)
    C.pose(0.30 * cul, lc)
    C.pose(cul * trait(r - 2.3, 0.26, 0.1), l * 0.42, 0.7, 0.5)
    C.pose(cul * (1 - doux(r, 1.7, 2.0)), rgb(AMORCE), 0.85, 0.37)
    C.pose(cul * trait(r - 4.1, 0.22, 0.1) * 0.7, l * 0.52, 0.75, 0.5)
    C.pose(doux(-y, -F.CY1 + 34.2, -F.CY1 + 34.6), rgb(PLOMB), 0.85, 0.42)
    C.pose(0.6 * doux(T["ar"], 0.4, 0.95) * doux(T["ao"], 0.6, 0.9), lc)
    return C


def laiton(T, p, piece):
    C = Couche(len(T["pos"]), rgb(p.get("laiton", LAITON)), 0.6, 0.42)
    C.pose(0.6 * doux(T["nor"][:, 1], 0.4, 0.8), rgb(p.get("laiton_clair", LAITON_C)))
    return C


def sombre(T, p, piece):
    return Couche(len(T["pos"]), rgb(p["noir_creux"]), 0.3, 0.62)


ZONES = dict(lame=lame, garde=garde, hausse=hausse, micarta=micarta, soie=soie, boulon=boulon, tube=tube, barillet=barillet, cannelure=barillet, chien=petit_acier, detente=petit_acier, acier=petit_acier,
             etui=etui, laiton=laiton, ame=sombre, cache=sombre)
BRAISE = ((150, 14, 4), (226, 52, 10), (255, 122, 34), (255, 176, 84))      # le biseau au rouge, comme le couteau : de l'arête haute au fil


# ------------------------------------------------------------------ atlas
def rasteriser(D):
    """pour chaque texel : position, normale, repère local, zone, pièce, densité"""
    P = {k: np.zeros((RES, RES, 3), np.float32) for k in ("pos", "nor", "loc")}
    M, Q, K = np.full((RES, RES), -1, np.int8), np.zeros((RES, RES), np.int8), np.zeros((RES, RES), np.float32)
    B = np.full((RES, RES), -9.0, np.float32)
    for uv, p, n, l, m, q, d in zip(D["uv"] * RES, D["pos"], D["nor"], D["loc"], D["zone"], D["piece"], D["dens"]):
        x0, y0 = np.maximum(np.floor(uv.min(0) - 1).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(uv.max(0) + 1).astype(int) + 1, RES)
        a, b, c = uv
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-6:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
        w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
        u = 1 - v - w
        L = max(np.hypot(*(b - a)), np.hypot(*(c - a)), np.hypot(*(c - b)))
        h = np.minimum(np.minimum(u, v), w) * abs(det) / L
        z = (slice(y0, y1), slice(x0, x1))
        k = (h > -0.75) & (h > B[z])
        if not k.any():
            continue
        B[z][k] = h[k]
        s = np.stack([u, v, w], -1)[k]
        P["pos"][z][k], P["nor"][z][k], P["loc"][z][k] = s @ p, s @ n, s @ l
        M[z][k], Q[z][k], K[z][k] = m, q, d
    P["nor"] /= np.linalg.norm(P["nor"], axis=-1, keepdims=True) + 1e-9
    return P, M, Q, K


def etaler(cartes, plein, n):
    plein = plein.copy()
    for _ in range(n):
        g = np.zeros(plein.shape, np.float32)
        S = [np.zeros_like(c) for c in cartes]
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = np.roll(plein, d, (0, 1))
            g += q
            for s, c in zip(S, cartes):
                s += np.roll(c, d, (0, 1)) * (q[..., None] if c.ndim == 3 else q)
        k = ~plein & (g > 0)
        for s, c in zip(S, cartes):
            c[k] = s[k] / (g[k][:, None] if c.ndim == 3 else g[k])
        plein |= k
    return cartes


def combler(c, plein):
    """tout le vide de l'atlas prend la couleur moyenne des dessins voisins"""
    if c.shape[0] <= 2:
        return
    w = plein.astype(np.float32)
    v = c * (w[..., None] if c.ndim == 3 else w)
    q = lambda a: a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]
    wp, vp = q(w), q(v)
    p = vp / np.maximum(wp, 1e-6)[..., None] if c.ndim == 3 else vp / np.maximum(wp, 1e-6)
    combler(p, wp > 0)
    g = np.repeat(np.repeat(p, 2, 0), 2, 1)
    c[~plein] = g[~plein]


def normale(h, K):
    gy, gx = np.gradient(h.astype(np.float32))
    n = np.stack([-gx * K, -gy * K, np.ones_like(gx)], -1)
    n[..., :2] = np.clip(n[..., :2], -1.4, 1.4)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def ecrire(a, f, canaux=3):
    import OpenImageIO as oiio
    a = np.clip(a, 0, 1).astype(np.float32)
    if a.ndim == 2:
        a = np.repeat(a[..., None], canaux, 2)
    a = np.ascontiguousarray(a[::-1])
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], canaux, oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    if not b.write(f):
        raise RuntimeError(b.geterror())


_R = {}


def peindre(p=None, dossier=ICI, prefixe="Blackthorn", cartes=("Couleur", "Metal", "Rugosite", "Normale", "Emissif")):
    """p = palette (palettes.palette(nom), celle du couteau) ; rend les cartes écrites"""
    t0 = time.time()
    p = p or Pa.palette()
    ch = lambda n: os.path.join(ICI, "_cache", n)
    if not _R:
        D = np.load(ch("geo.npz"))
        G, M, Q, K = rasteriser(D)
        plein = M >= 0
        # pas encore cuit : on peint quand même (essai), sans ombre ni arête
        ao, ar = (np.load(ch(n)).astype(np.float32) / 255 if os.path.exists(ch(n)) else np.full((RES, RES), v, np.float32) for n, v in (("ombre.npy", 1.0), ("arete.npy", 0.0)))
        # le bord que Cycles n'a pas cuit reprend la valeur d'à côté
        vus = plein.copy()
        for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            vus &= np.roll(plein, d, (0, 1))
        etaler([ao, ar], vus, 3)
        _R.update(G=G, M=M, Q=Q, K=K, plein=plein, ao=ao, ar=ar, zones=[str(z) for z in D["zones"]], pieces=[str(z) for z in D["pieces"]])
        print("  rasterisé en %.1f s, atlas rempli à %.0f %%" % (time.time() - t0, 100 * plein.mean()), flush=True)
    G, M, Q, K, plein, ao, ar = (_R[k] for k in ("G", "M", "Q", "K", "plein", "ao", "ar"))
    C_, M_, R_, H_ = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32), np.zeros((RES, RES), np.float32)
    E_, G_ = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32)
    for i, zn in enumerate(_R["zones"]):
        for j, pn in enumerate(_R["pieces"]):
            k = (M == i) & (Q == j)
            if not k.any():
                continue
            T = {q: G[q][k] for q in G}
            T.update(dens=K[k], ao=ao[k], ar=ar[k])
            C = ZONES[zn](T, p, pn)
            # l'ombre des creux, à peine : Roblox n'en calcule pas
            o = 0.76 + 0.24 * doux(T["ao"], 0.15, 0.85)
            C.c *= o[:, None]
            C_[k], M_[k], R_[k], H_[k] = C.c, C.m, C.r, C.h / S
            if "braise" in T and "Emissif" in cartes:             # le biseau seul, plus chaud vers le fil, avec des nuances de forge
                f, m = T["braise"]
                q = np.clip(f + 0.34 * (fbm(T["pos"][:, 1] * S * 8, T["pos"][:, 2] * S * 12, 3, 91) - 0.5), 0, 1)
                e = m * (0.16 + 0.84 * doux(q, 0.02, 0.85))
                E_[k] = np.stack([np.interp(q, np.linspace(0, 1, len(BRAISE)), [b[c] / 255 for b in BRAISE]) for c in range(3)], 1) * e[:, None]
                G_[k] = e
    etaler([C_, M_, R_, H_], plein, 4)
    gros = plein.copy()
    for _ in range(4):
        gros |= np.roll(gros, 1, 0) | np.roll(gros, -1, 0) | np.roll(gros, 1, 1) | np.roll(gros, -1, 1)
    for c in (C_, M_, R_):
        combler(c, gros)
    N_ = normale(H_, K)
    N_[~plein] = (0.5, 0.5, 1.0)
    R_ = np.clip(R_, 0.32, 1)
    s = M_ > 0.86                                                  # un métal plus sombre que 85 devient un trou noir dans Roblox
    m = C_.max(-1)
    i = s & (m < 88 / 255)
    C_[i] *= (88 / 255 / np.maximum(m[i], 1e-3))[:, None]
    os.makedirs(dossier, exist_ok=True)
    for nom, a in (("Couleur", C_), ("Metal", M_), ("Rugosite", R_), ("Normale", N_)):
        if nom in cartes:
            ecrire(a, os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
    if "Emissif" in cartes:
        for _ in range(4):                                          # un petit débord, pour les tailles réduites
            for a in (E_, G_):
                v = np.maximum.reduce([np.roll(a, d, (0, 1)) for d in ((0, 1), (0, -1), (1, 0), (-1, 0))])
                a[~plein] = np.maximum(a, v)[~plein]
        ecrire(E_, os.path.join(dossier, prefixe + "_Emissif.png"))
        ecrire(G_, os.path.join(dossier, prefixe + "_Emissif_Gris.png"), 1)
    print("PEINT en %.1f s" % (time.time() - t0), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    peindre(Pa.palette(a[0] if a else "Base"), a[1] if len(a) > 1 else ICI)
