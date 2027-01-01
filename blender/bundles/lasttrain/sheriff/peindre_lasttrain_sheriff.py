# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff LAST TRAIN (id « LastTrain ») : LA PEINTURE. Écrit les 5 cartes 2048 (numpy + OpenImageIO), en une minute.
Lancer seul : "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B peindre_lasttrain_sheriff.py

Même main que le couteau : on relit _cache/ (cuire_lasttrain_sheriff.py), et pour chaque texel on connaît sa place, sa normale, sa matière, son ombre et ses
arêtes. Les bruits, les dosages et les teintes sont ceux de blender/couteaux/lasttrain/peindre_lasttrain.py, à la même échelle (1 stud = 114,29 mm).
La palette est un dictionnaire (mêmes noms que blender/couteaux/couleurs/LastTrain/palettes.py) : peindre(palette=..., prefixe=...) refait tout dans une autre couleur.
Clés facultatives « x_laiton, x_rouge, x_acier, x_poli, x_bois » : fonctions (C, P, N, z) qui reprennent la couche à la fin ; « motif » : pareil, pour la fonte,
posé sous les rivets, les lettres, la suie et le feu (veines, plumes, gravure, neige).
"""
import os, sys, math, time, importlib.util
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_sheriff as F
from formes_sheriff import doux, STUD
_s = importlib.util.spec_from_file_location("peindre_couteau", os.path.join(F.COUTEAU, "peindre_lasttrain.py"))
Pc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Pc)
rgb, bruit, fbm, Couche, bande = Pc.rgb, Pc.bruit, Pc.fbm, Pc.Couche, Pc.bande
RES = 2048
FONTE, LAITON, ROUGE, ACIER, POLI, BOIS, SUIE, CHARBON, FOYER, PLOMB = range(10)

BASE = dict(                                       # les chiffres du couteau, tels quels
    fonte=rgb(72, 82, 102), fonte_u=rgb(146, 156, 174), fonte_s=rgb(34, 34, 42), fonte_m=0.60, fonte_um=0.82, fonte_cm=0.65, rouille=rgb(92, 54, 36), chaud=rgb(150, 70, 44),
    laiton=rgb(216, 160, 70), laiton_c=rgb(242, 204, 124), laiton_s=rgb(106, 62, 24), laiton_t=rgb(176, 118, 52), fumee=rgb(74, 54, 40), laiton_m=0.90, laiton_um=1.0, laiton_fm=0.8,
    rouge=rgb(142, 22, 12), rouge_u=rgb(184, 60, 38), rouge_s=rgb(52, 10, 10), eclat=rgb(72, 82, 102) * 1.1,
    acier=rgb(186, 192, 201), acier_s=rgb(94, 92, 98), joint=rgb(52, 34, 34), poli=rgb(214, 219, 227), vif=rgb(236, 239, 243), acier_k=0.80, poli_k=0.80, grave=rgb(62, 67, 78), suie=rgb(30, 28, 30),
    bois=rgb(88, 48, 30), bois_c=rgb(136, 82, 50), bois_s=rgb(42, 22, 16), foyer=rgb(204, 70, 16), numero=None, numero_c=None, numero_m=1.0, service=1.0, cerne=rgb(20, 19, 23), balle=rgb(150, 118, 92))


def vol(P, f, n=4, g=0):
    """bruit en volume, P en mm, fréquence en cases par stud (comme sur le couteau)"""
    return Pc.vol(P / STUD, f, n, g)


def usure(P, ao, ar, g, seuil=0.35):
    n = vol(P, 34, 3, g)
    return np.clip(ar * doux(ao, 0.45, 0.75) * (0.55 + 0.9 * doux(n, seuil, seuil + 0.25)), 0, 1)


def rive(C, d, r, h, aa, p, k=1.0):
    """petites têtes de rivet peintes : d = distance au centre (mm)"""
    t = (1 - doux(d, r - aa, r + aa)) * k
    C.pose(0.80 * k * (1 - doux(d, r, r + 0.45)) * (1 - t), p["fonte_s"], p["fonte_m"], 0.66)
    C.pose(0.55 * t * (1 - doux(d, 0.15 * r, 0.9 * r)), p["fonte_u"], min(0.80, p["fonte_um"]), 0.42)
    C.h += h * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)) * k


def foyers(P, N):
    """le reflet du feu (0..1) : barreaux, cadres, et un halo sur la tôle voisine ; et la tôle qui a chauffé"""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    e = np.zeros(len(P), np.float32)
    for u, h, hfeu, hmax, fen, fl, cu in ((y, x, F.X_FEU, F.X_CAB, F.FEN, F.FLECHE, 1), (x, y, F.Y_FEU, F.Y_DOS[1], F.FEN_D, F.FL_D, 0)):
        u0, u1, z0, z1 = fen
        haut = F.haut_fenetre(u, 0, fen, fl)
        d = np.maximum(np.maximum(u0 - u, u - u1), np.maximum(z0 - z, z - haut))      # > 0 dehors
        cote = (h > hfeu - 1.5) & (h < hmax + 2.2) & ((y < 38.0) if cu else (y > 37.5))
        dans = 1 - doux(d, 0.3, 2.0)
        pres = np.exp(-np.clip(h - hfeu - 0.7, 0, 9) / 2.5)
        nl = np.hypot(N[:, 1], N[:, 2]) if cu else np.hypot(N[:, 0], N[:, 2])
        e = np.maximum(e, cote * dans * (0.06 + 0.86 * pres * np.clip(nl, 0, 1) ** 1.3))    # la face des barreaux reste sombre : le feu se lit entre eux
        e = np.maximum(e, cote * (h > hmax - 1.0) * 0.17 * np.exp(-np.clip(d - 2.2, 0, 30) / 2.6))
    sous = (N[:, 2] < -0.3) & (z > 80) & (y > 2)                                       # le dessous du toit
    return np.clip(np.maximum(e, 0.30 * sous * (x > 5)), 0, 1).astype(np.float32)


# ------------------------------------------------------------------ LES MATIÈRES : f(P, N, ao, ar, aa, z, p) ; aa = un demi-texel en mm
def p_fonte(P, N, ao, ar, aa, z_, p):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    C = Couche(len(P), p["fonte"], p["fonte_m"], 0.55)
    g1, g2 = vol(P, 150, 3, 50), vol(P, 26, 4, 60)
    C.c *= (0.86 + 0.20 * g2 + 0.10 * g1)[:, None]
    C.r += 0.10 * (g2 - 0.5)
    C.h = (0.0012 * g1 + 0.0016 * g2) * STUD                                          # grain de moulage
    fm = p["fonte_m"]
    C.pose(0.72 * (1 - doux(ao, 0.15, 0.62)), p["fonte_s"], fm, 0.68)
    C.pose(0.30 * (1 - doux(ao, 0.25, 0.70)) * doux(vol(P, 18, 3, 70), 0.48, 0.62), p["rouille"], fm, 0.72)
    # --- rangées de petits rivets : chaudière, boîte à fumée, carcasse, toit
    ch = np.hypot(x, z - F.ZB)
    a = np.degrees(np.arctan2(z - F.ZB, np.abs(x)))
    sur_ch = z_["pl"]("chaudiere_tour") & (np.abs(ch - F.R_CH) < 0.5)
    da = np.minimum(np.abs(a - np.round(a / 15 - 0.5) * 15 - 7.5), 9) * math.pi / 180 * F.R_CH

    def rivets():
        for yb, l in F.BANDES[1:]:
            for s in (-1, 1):
                rive(C, np.hypot(y - (yb + s * (l / 2 + 2.0)), da), 0.80, 0.42, aa, p, sur_ch * 1.0)
        fum = z_["pl"]("fumee_tour") & (ch > F.R_FUMEE - 0.3)
        db = np.abs(a - np.round(a / 12 - 0.5) * 12 - 6) * math.pi / 180 * F.R_FUMEE
        for yb in (-207.5, -225.5):
            rive(C, np.hypot(y - yb, db), 0.85, 0.45, aa, p, fum * 1.0)
        cad = z_["pl"]("cadre", "cadre_b") & (np.abs(x) > F.X_CADRE - 0.3)
        for z0, y0, y1 in ((20.6, -46, 4), (73.2, -46, 4)):
            dy = np.abs((y - y0) - np.round((y - y0) / 5.0) * 5.0)
            rive(C, np.hypot(np.where((y > y0 - 1) & (y < y1 + 1), dy, 9), z - z0), 0.95, 0.5, aa, p, cad * 1.0)
        ds = z_["pl"]("dos") & (y > F.Y_DOS[1] - 0.3)
        for z0 in (82.2, 21.4):
            dx = np.abs(np.abs(x) - 5.0 - np.round((np.abs(x) - 5.0) / 2.9) * 2.9)
            rive(C, np.hypot(np.where((np.abs(x) > 4) & (np.abs(x) < 15), dx, 9), z - z0), 0.72, 0.4, aa, p, ds * 1.0)
        toit = z_["pl"]("toit_chant") & (N[:, 2] > 0.5)
        for yb in (6.5, 24.0, 42.0):
            dx = np.abs(np.abs(x) - 4.6 - np.round((np.abs(x) - 4.6) / 4.4) * 4.4)
            rive(C, np.hypot(y - yb, dx), 0.95, 0.5, aa, p, toit * (np.abs(x) > 3.6) * (np.abs(x) < 19) * 1.0)

    if not p.get("motif"):
        rivets()
    # --- le service : graisse en bas du châssis, coulures de rouille sous les tôles, suie qui retombe sur la chaudière
    bas = (1 - doux(z, 24, 50)) * (y < -44) * (np.abs(x) < 27)
    sv = p["service"]
    C.pose(0.50 * sv * bas * doux(vol(P, 16, 4, 76), 0.34, 0.62), p["fonte_s"] * 1.15, fm, 0.48)
    tr = doux(bruit((y + 0.7 * np.abs(x)) * 1.1, z * 0.055, 77), 0.60, 0.80) * doux(vol(P, 9, 3, 78), 0.42, 0.62)
    cab = (y > 2) & (np.abs(N[:, 2]) < 0.5) & (z < 83)
    C.pose(0.34 * sv * tr * cab, p["rouille"], min(fm, 0.55), 0.70)
    C.pose(0.30 * sv * tr * sur_ch * (a < 40) * (a > -30), p["rouille"], min(fm, 0.55), 0.70)
    dess = doux(N[:, 2], 0.35, 0.9) * (z > 66)
    C.pose(0.50 * sv * dess * doux(-y, 120, 200) * doux(vol(P, 14, 4, 79), 0.32, 0.60), p["suie"] * 1.25, fm, 0.76)
    C.pose(0.26 * sv * dess * (y > 0) * doux(vol(P, 10, 4, 81), 0.42, 0.62), p["suie"] * 1.4, fm, 0.74)
    # --- usure : le chiffon a poli les arêtes
    u = usure(P, ao, ar, 80)
    C.pose(0.80 * u, p["fonte_u"], p["fonte_um"], 0.40)
    if p.get("motif"):
        p["motif"](C, P, N, dict(z_, u=u, g2=g2, a=a))
        rivets()
    # --- le cerne noir des lettres
    w = np.nonzero(sur_ch & (np.abs(y - F.Y_LETTRE) < 19))[0]
    if len(w):
        s = np.where(x[w] > 0, 1.0, -1.0)
        t = np.radians(a[w])
        U = (s * (y[w] - F.Y_LETTRE) + F.L_LETTRE / 2) / F.H_LETTRE
        V = 0.5 - (t - math.radians(F.A_LETTRE)) * (F.R_CH + 0.6) / F.H_LETTRE
        d = F.d_numero(U, V) * F.H_LETTRE
        q = np.full(len(P), 9.0, np.float32)
        q[w] = d
        C.pose(1 - doux(q, 1.25 - aa, 1.25 + aa), p["cerne"], min(fm, 0.30), 0.60)
        C.h -= 0.35 * (1 - doux(q, 0.9, 1.5))
        C.pose(0.55 * bande(q, 1.30, 1.75, aa), p["fonte_u"], min(0.8, p["fonte_um"]), 0.42)
    # --- suie : autour de la cheminée et de la bouche
    s = np.maximum(0.80 * (1 - doux(np.hypot(x, y - F.Y_CHEM), 9, 21)) * doux(z, 68, 74), 0.70 * (1 - doux(y, -232.0, -229.6)) * (1 - doux(ch, 9, 16)))
    C.pose(s * doux(vol(P, 22, 3, 75), 0.30, 0.55), p["suie"] * 1.3, fm, 0.78)
    C.pose(0.75 * z_["pl"]("cheminee_tour") * (z > 88.5) * doux(vol(P, 22, 3, 75), 0.30, 0.55), p["suie"] * 1.3, fm, 0.78)
    # --- le feu
    C.e = foyers(P, N)
    C.pose(0.55 * np.clip(C.e * 1.3, 0, 1), p["chaud"], p["fonte_cm"], 0.5)
    return C


def p_laiton(P, N, ao, ar, aa, z_, p):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    C = Couche(len(P), p["laiton"], p["laiton_m"], 0.36)
    lt = z_["pl"]("lettre_0", "lettre_1", "lettre_2", "lettre_3")
    g1, g2 = vol(P, 120, 3, 90), vol(P, 14, 4, 95)
    C.c *= (0.90 + 0.12 * g2 + 0.05 * g1)[:, None]
    C.r = 0.345 + 0.07 * g2
    C.h = (0.0002 * g1 + 0.0004 * vol(P, 40, 3, 97)) * STUD
    C.pose(0.80 * (1 - doux(ao, 0.18, 0.66)) * (1 - 0.7 * lt), p["laiton_s"], p["laiton_m"], 0.55)
    C.pose(0.30 * doux(g2, 0.52, 0.70), p["laiton_t"], p["laiton_um"], 0.44)
    C.pose(0.75 * usure(P, ao, ar, 99, 0.25), p["laiton_c"], p["laiton_um"], 0.33)
    if p["numero"] is not None:                                                      # les lettres d'une autre matière que les ferrures
        C.pose(lt * 1.0, p["numero"] * (0.92 + 0.14 * g2)[:, None] * (0.84 + 0.16 * doux(ao, 0.15, 0.60))[:, None], p["numero_m"], 0.40)
    C.pose(0.55 * lt * ar, p["numero_c"] if p["numero_c"] is not None else p["laiton_c"], p["numero_m"], 0.34)
    # filets tournés : cheminée, dôme, bandes de la chaudière
    g = np.zeros(len(P), np.float32)
    f = lambda v, k, w=0.20: 1 - doux(np.abs(v - k), 0.5 * w, 1.5 * w)
    cm = z_["pl"]("cheminee_tour")
    for k in (80.9, 85.2, 86.9):
        g = np.maximum(g, f(z, k) * cm)
    for k in (78.0, 81.6):
        g = np.maximum(g, f(z, k) * z_["pl"]("dome_tour"))
    for yb, l in F.BANDES:
        g = np.maximum(g, f(y, yb, 0.16) * z_["pl"]("chaudiere_tour"))
    # montants et moulures : deux gorges, comme les cadres du couteau
    flx, fly = np.abs(N[:, 0]) > 0.8, np.abs(N[:, 1]) > 0.8
    for s_ in (-0.62, 0.62):
        co = z_["pl"]("corniere", "corniere_chant")
        g = np.maximum(g, f(np.abs(x), F.X_DOS - 0.8 + s_, 0.26) * co * fly)
        g = np.maximum(g, f(y, F.Y_DOS[1] - 1.3 + s_, 0.26) * co * flx)
        g = np.maximum(g, f(y, 8.57 + s_, 0.26) * z_["pl"]("corniere_av") * flx)
        g = np.maximum(g, f(z, 16.9 + s_, 0.26) * z_["pl"]("moulure_b", "moulure_b_chant", "moulure_d", "moulure_d_chant") * (flx | fly))
    C.pose(0.70 * g, p["laiton_s"], p["laiton_m"], 0.5)
    C.h -= 0.25 * g
    # la fumée a bruni le haut de la cheminée
    s = doux(z, 86.5 + 3 * (vol(P, 20, 3, 101) - 0.5), 92) * cm
    C.pose(0.42 * s * doux(vol(P, 24, 4, 103), 0.38, 0.62), p["fumee"], p["laiton_fm"], 0.62)
    C.e = 0.85 * foyers(P, N)
    return C


def p_rouge(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["rouge"], 0.0, 0.52)
    g2 = vol(P, 20, 4, 110)
    C.c *= (0.88 + 0.24 * g2)[:, None]
    C.r += 0.08 * (g2 - 0.5)
    C.h = 0.0004 * STUD * vol(P, 90, 3, 112)
    C.pose(0.85 * (1 - doux(ao, 0.12, 0.72)), p["rouge_s"], 0.0, 0.62)
    u = usure(P, ao, ar, 115, 0.42)
    C.pose(0.65 * u, p["rouge_u"], 0.0, 0.42)
    ec = doux(vol(P, 60, 3, 118), 0.60, 0.66) * doux(u, 0.35, 0.8)
    C.pose(0.85 * ec, p["eclat"], 0.6, 0.5)
    return C


def acier_use(C, P, N, ao, ar, p, g):
    """l'acier a servi : plaques ternies, griffes, creux sombres et gras, arêtes vives ; sinon les grands aplats virent au blanc crayeux au soleil"""
    t = doux(vol(P, 11, 4, g + 60), 0.44, 0.66)
    C.pose(0.42 * t, p["acier_s"] * 1.18, 0.95, 0.50)
    gr = doux(vol(P, 75, 2, g + 70), 0.64, 0.72) * doux(vol(P, 8, 2, g + 75), 0.48, 0.62)
    C.pose(0.45 * gr, p["acier_s"], 0.9, 0.55)
    C.pose(0.85 * (1 - doux(ao, 0.20, 0.72)), p["acier_s"] * 0.92, 0.9, 0.55)
    C.pose(0.72 * usure(P, ao, ar, g, 0.3) ** 1.8, p["vif"] * 0.95, 1.0, 0.33)


def p_acier(P, N, ao, ar, aa, z_, p):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    C = Couche(len(P), p["acier"] * p["acier_k"], 1.0, 0.39)
    s = np.zeros(len(P), np.float32)
    pc = z_["piece"]
    for nom, (cy, cz), jb in (("Roue_G_1", F.ROUES[0], 14.1), ("Roue_G_3", F.ROUES[2], F.R_PORT - 1.9)):        # bandage : rayé dans le sens du roulement
        k = pc == nom
        r, an = np.hypot(y - cy, z - cz), np.arctan2(z - cz, y - cy)
        s = np.where(k, 0.6 * bruit(r * 8, an * 1.6, 120) + 0.4 * bruit(x * 6, an * 2.4, 121) - 0.5, s)
        C.pose(0.85 * k * z_["pl"]("roue_jante", "petite_jante") * (1 - doux(r, jb - 0.05, jb + 0.25)), p["joint"], 0.6, 0.6)
    k = pc == "Barillet"                                                             # bandages du barillet : pareil
    an = np.arctan2(z - F.CENTRE[2], x)
    s = np.where(k, 0.6 * bruit(y * 8, an * 2.4, 122) + 0.4 * bruit(y * 3, an * 5, 126) - 0.5, s)
    k = ~np.isin(pc, ("Barillet", "Roue_G_1", "Roue_G_3"))                          # le reste : brossé dans la longueur
    s = np.where(k, 0.6 * bruit(y * 0.16, z * 5 + x * 3, 127) + 0.4 * bruit(y * 0.4, z * 9 + x * 6, 128) - 0.5, s)
    C.c *= (1 + 0.24 * s + 0.12 * (vol(P, 22, 3, 123) - 0.5))[:, None]
    C.r += 0.10 * s
    C.h += 0.0003 * STUD * s
    acier_use(C, P, N, ao, ar, p, 125)
    # barillet : gorges tournées près des bouts, un cadre fraisé sur chaque nervure
    b = (pc == "Barillet") & z_["pl"]("barillet")
    g = np.zeros(len(P), np.float32)
    for k_ in (F.CY[0] - 1.9, F.CY[0] - 4.4, F.CY[1] + 1.9, F.CY[1] + 4.4):
        g = np.maximum(g, 1 - doux(np.abs(y - k_), 0.16, 0.42))
    cn = np.degrees(np.arctan2(x, z - F.CENTRE[2]))
    cn = np.abs(cn - np.round(cn / 60) * 60) * math.pi / 180 * F.R_BAR
    yc = np.abs(y - sum(F.CY) / 2)
    cadre = np.minimum(np.where(yc < 15.2, np.abs(cn - 2.55), 9), np.where(cn < 2.55, np.abs(yc - 15.2), 9))
    g = np.maximum(g, 1 - doux(cadre, 0.15, 0.40)) * b
    C.pose(0.80 * g, p["acier_s"] * 0.95, 0.9, 0.52)
    C.h -= 0.30 * g
    C.e = 0.6 * foyers(P, N)
    return C


def p_poli(P, N, ao, ar, aa, z_, p):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    C = Couche(len(P), p["poli"] * p["poli_k"], 1.0, 0.35)
    s = 0.6 * bruit(y * 0.026, x * 3.7 + z * 2.0, 24) + 0.4 * bruit(y * 0.12, x * 6.1 + z * 3.3, 25) - 0.5
    C.c *= (1 + 0.20 * s)[:, None]
    C.r += 0.06 * s
    C.h = 0.0002 * STUD * s
    acier_use(C, P, N, ao, ar, p, 129)
    rl = z_["pl"]("rail")
    j = np.zeros(len(P), np.float32)
    for k in (-50.5, -125.0):                                                        # les joints des rails
        j = np.maximum(j, 1 - doux(np.abs(y - k), 0.35, 0.65))
    C.pose(j * rl, p["grave"], 0.7, 0.55)
    C.h -= 0.45 * j * rl
    # le rail : la bande de roulement, polie par les roues, entre deux bords ternis
    haut = rl * (N[:, 2] > 0.8) * (z > F.RAIL_Z[1] - 0.4)
    C.pose(0.55 * haut * doux(np.abs(x), 1.25, 1.75), p["acier_s"] * 1.10, 0.95, 0.48)
    C.pose(0.50 * haut * (1 - doux(np.abs(x), 0.7, 1.3)), p["poli"] * 0.94, 1.0, 0.33)
    if p.get("rail") is not None:                                                    # un rail d'une autre matière : même dessin, même usure
        v = np.clip(C.c.mean(1) / (p["poli"].mean() * p["poli_k"]), 0.35, 1.20)
        C.c = np.where(rl[:, None], p["rail"] * v[:, None], C.c).astype(np.float32)
    return C


def p_bois(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["bois"], 0.0, 0.56)
    # le fil du bois suit la courbe de la crosse : t = le long, k = en travers
    A = z_["crosse"]
    d = np.diff(A, axis=0)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))])
    i = np.clip(np.searchsorted(-A[:, 1], -P[:, 2]) - 1, 0, len(d) - 1)
    e = d / np.linalg.norm(d, axis=1, keepdims=True)
    q = P[:, 1:] - A[i]
    t = (L[i] + np.sum(q * e[i], 1)) / STUD
    w = (q[:, 0] * -e[i][:, 1] + q[:, 1] * e[i][:, 0]) / STUD
    k = w + 0.6 * np.abs(P[:, 0]) / STUD + 0.03 * fbm(t * 3, w * 6, 3, 130)
    v = 0.55 * bruit(t * 2.0, k * 85, 131) + 0.45 * bruit(t * 5.0, k * 210, 132)
    C.c = p["bois"] + (p["bois_c"] - p["bois"]) * doux(v, 0.35, 0.72)[:, None]
    C.pose(0.75 * doux(1 - v, 0.55, 0.80), p["bois_s"])
    C.r = (0.60 - 0.08 * v).astype(np.float32)
    C.h = (0.0016 * STUD * v).astype(np.float32)
    C.pose(0.6 * (1 - doux(ao, 0.2, 0.7)), p["bois_s"], 0.0, 0.7)
    C.pose(0.35 * usure(P, ao, ar, 135), p["bois_c"] * 1.15, 0.0, 0.48)
    return C


def p_suie(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["suie"], 0.0, 0.80)
    C.c *= (0.7 + 0.6 * vol(P, 40, 3, 140))[:, None]
    return C


def p_charbon(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), rgb(38, 34, 36), 0.0, 0.66)
    q = vol(P, 40, 3, 140)
    C.c *= (0.6 + 0.9 * doux(q, 0.40, 0.65))[:, None]
    C.h = 0.006 * STUD * q
    C.e = np.clip(0.75 * np.clip(N[:, 2], 0, 1) + 0.30 * doux(q, 0.5, 0.65), 0, 1).astype(np.float32)
    return C


def p_plomb(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["balle"], 0.8, 0.45)
    C.pose(0.6 * ar, p["laiton_c"], 0.9, 0.4)
    return C


MATIERES = ((FONTE, p_fonte, "x_fonte"), (LAITON, p_laiton, "x_laiton"), (ROUGE, p_rouge, "x_rouge"), (ACIER, p_acier, "x_acier"), (POLI, p_poli, "x_poli"), (BOIS, p_bois, "x_bois"), (SUIE, p_suie, None),
            (CHARBON, p_charbon, None), (PLOMB, p_plomb, None))


def rasteriser(D):
    """pour chaque texel : position (mm), normale, matière, pièce, densité (px par mm), planche ; même règle de bord que le couteau"""
    P, N = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES, 3), np.float32)
    M, Q, T, K = np.full((RES, RES), -1, np.int8), np.zeros((RES, RES), np.int8), np.zeros((RES, RES), np.int16), np.zeros((RES, RES), np.float32)
    B = np.full((RES, RES), -9.0, np.float32)
    for uv, p, n, m, q, d, t in zip(D["uv"] * RES, D["pos"], D["nor"], D["mat"], D["piece"], D["dens"], D["pl"]):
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
        P[z][k], N[z][k] = s @ p, s @ n
        M[z][k], Q[z][k], K[z][k], T[z][k] = m, q, d, t
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    return P, N, M, Q, K, T


def peindre(palette=None, prefixe="LastTrain", dossier=ICI, cartes=("Couleur", "Metal", "Rugosite", "Normale", "Emissif")):
    t0 = time.time()
    p = dict(BASE)
    p.update(palette or {})
    ch = lambda n: os.path.join(ICI, "_cache", n)
    D = {k: v for k, v in np.load(ch("geo.npz")).items()}
    f = ch("raster.npz")
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(ch("geo.npz")):
        r = np.load(f)
        P, N, M, Q, K, T = (r[k] for k in "PNMQKT")
    else:
        P, N, M, Q, K, T = rasteriser(D)
        np.savez(f, P=P, N=N, M=M, Q=Q, K=K, T=T)
    plein = M >= 0
    ao, ar = np.load(ch("ombre.npy")).astype(np.float32) / 255, np.load(ch("arete.npy")).astype(np.float32) / 255
    print("  rasterisé en %.1f s, atlas rempli à %.0f %%" % (time.time() - t0, 100 * plein.mean()), flush=True)
    for a in (ao, ar):
        a[...] = sum(np.roll(a, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
    c, m, r, h, e = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32), np.zeros((RES, RES), np.float32), np.zeros((RES, RES), np.float32)
    noms, planches = D["pieces"], {str(n): i for i, n in enumerate(D["planches"])}
    crosse = np.array(CROSSE_AXE)
    for k, fm, crochet in MATIERES:
        i = np.nonzero(M == k)
        if not len(i[0]):
            continue
        Ti = T[i]
        z = dict(piece=noms[Q[i]], pl=lambda *n: np.isin(Ti, [planches[x] for x in n if x in planches]), ao=ao[i], ar=ar[i], vol=vol, crosse=crosse)
        C = fm(P[i], N[i], ao[i], ar[i], 0.5 / np.maximum(K[i], 0.5), z, p)
        if crochet and p.get(crochet):
            p[crochet](C, P[i], N[i], z)
        c[i], m[i], r[i], h[i], e[i] = C.c, C.m, C.r, C.h, C.e
        print("  matière %d : %d texels, %.1f s" % (k, len(i[0]), time.time() - t0), flush=True)
    i = np.nonzero(M == FOYER)
    c[i], m[i], r[i] = p["foyer"], 0.0, 0.7
    large = plein.copy()
    Pc.etaler([c, m, r, h, e, K], large, 5)
    for _ in range(5):
        large |= np.roll(large, 1, 0) | np.roll(large, -1, 0) | np.roll(large, 1, 1) | np.roll(large, -1, 1)
    for a in (c, m, r):
        Pc.combler(a, large)
    r = np.clip(r, 0.32, 1)
    k = c.max(-1)
    z = (m > 0.86) & (k < 86 / 255)                                                  # un vrai métal n'est jamais plus sombre que 85
    c[z] *= (86 / 255 / np.maximum(k[z], 1e-3))[:, None]
    n = Pc.normale(h, K)
    n[M < 0] = (0.5, 0.5, 1.0)
    bord = plein & ~(np.roll(plein, 1, 0) & np.roll(plein, -1, 0) & np.roll(plein, 1, 1) & np.roll(plein, -1, 1))
    n[bord] = (0.5, 0.5, 1.0)
    E = np.clip(e, 0, 1)                                                             # un masque gris, comme le couteau : la teinte est celle de EmissiveTint
    for nom, a in (("Couleur", c), ("Metal", m), ("Rugosite", r), ("Normale", n), ("Emissif", E)):
        if nom in cartes:
            Pc.ecrire(a, os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
    print("PEINT en %.1f s" % (time.time() - t0), flush=True)


CROSSE_AXE = [(y, z) for y, z in ((29.6, 7.0), (30.6, -3.0), (32.6, -14.0), (36.6, -30.0), (42.2, -48.0), (48.4, -66.0), (54.6, -83.0), (57.6, -91.0))]

if __name__ == "__main__":
    peindre()
