# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN : LES PIÈCES. `construire()` -> {nom : Maille}. Cotes en mm, contours dans formes_blackthorn.py.
La baïonnette est construite à 0 degré (couchée sous le canon, pointe vers la garde) : c'est la pose du FBX, de la fiche et du repos en jeu.
"""
import math, time
import numpy as np
import bpy, bmesh
import formes_blackthorn as F
import outils_blackthorn as O
from outils_blackthorn import Maille, plaque, galet, coussin, boulon, anneau, lentille, FLANC, Repere, unit
V = np.array
CA = (0.0, F.ZC)
cer = F.cercle
TRAVERS = Repere((1, 0, 0), (0, 0, 1), (0, 1, 0))                   # plan (X, Z), épaisseur selon Y


def BM(f):
    bm = bmesh.new()
    f(bm)
    return bm


# =================================================================== LA BAÏONNETTE
def baionnette():
    M = Maille("Baionnette")
    s = lambda P, t=0.05: F.simplifier(F.bai(P), t, False)
    u = np.linspace(20.0, 101.0, 30)
    fil = np.stack([u, F.b_fil(u) + np.minimum(0.9, 0.3 * (F.b_bis(u) - F.b_fil(u)))], 1)
    u = np.linspace(65.5, 99.0, 14)
    ctr = np.stack([u, F.b_ctr(u)], 1)
    lentille(M, F.contour_bai(), [s(F.B_BIS), s(fil), s(ctr), F.bai(V([(20.6, -7.4), (20.6, -2.3)])), F.bai(V([(19.2, -5.6), (19.2, -2.3)]))], F.e_bai, F.region_bai)
    return M


# =================================================================== CANON : LA LAME, le tube, le guidon, la chape
def canon():
    M = Maille("Corps_Canon")
    s = lambda P, t=0.05: F.simplifier(P, t, False)
    ligne = lambda f, a, b, n=40: np.stack([np.linspace(a, b, n), f(np.linspace(a, b, n))], 1)
    zfil = lambda y: F.z_fil(y) + np.minimum(F.L_FIL, 0.3 * (F.z_bis(y) - F.z_fil(y)))
    yt = F.Y_TALON
    a, b, l, _ = F.GORGE
    pil = np.concatenate([[a + l * V([math.cos(t), math.sin(t)]) for t in np.linspace(-math.pi / 2, math.pi / 2, 5)], [b - l * V([math.cos(t), math.sin(t)]) for t in np.linspace(-math.pi / 2, math.pi / 2, 5)]])
    lignes = [s(F.BISEAU), s(ligne(zfil, -225.5, yt)), s(ligne(F.EPAULE, -229.5, F.Y_AR)), s(ligne(F.PIED, -185.0, F.Y_AR)),
              np.concatenate([pil, pil[:1]]), V([b + (l * 0.3, 0), a - (l * 0.3, 0)]), V([b + (0, l * 0.62), a + (0, l * 0.62)]), V([b - (0, l * 0.62), a - (0, l * 0.62)]),
              V([(yt - 1.4, 42.45), (yt - 1.4, 57.2)]), V([(yt + 0.9, 45.0), (yt + 0.9, 57.3)]), V([(yt, 57.3), (F.Y_AR, 57.3)]), V([(-65.0, 39.6), (F.Y_AR, 39.6)]), F.COUPE]
    plus = [(y, z) for y in np.arange(-226.0, -176.0, 5.5) for z in (54.0, 57.5, 61.0, 64.0) if F.dist_ligne(V([y]), V([z]), F.SORTIE[:, [0, 0]] * 0 + np.stack([F.SORTIE[:, 0], np.where(z > F.ZB, F.ZB + F.SORTIE[:, 1], F.ZB - F.SORTIE[:, 2])], 1))[0] > 1.6 and not (np.interp(y, F.SORTIE[:, 0], F.SORTIE[:, 1 if z > F.ZB else 2], right=-1) > abs(z - F.ZB)) and z > F.z_bis(y) + 1.5 and z < F.EPAULE(y) - 1.2] + [(y, 62.5) for y in np.arange(-170.0, -52.0, 20.0)]
    dessous = lambda p, q: max(p[1], q[1]) < 46.0 and F.FENTE_Y[0] - 1e-3 <= min(p[0], q[0]) and max(p[0], q[0]) <= F.FENTE_Y[1] + 1e-3
    lentille(M, F.contour_lame(), lignes, F.e_lame, F.region_lame, plus=plus, fente=(dessous, F.X_FENTE, F.Z_FENTE))
    # LE VRAI CANON : un tube d'acier qui sort de la lame ; couronne fraisée, gorge, vrai trou ; derrière, son talon devant le barillet
    R, r, B = F.R_TUBE, F.R_AME, F.BOUT_Y
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(-186.0, R), (-231.0, R), (-231.5, R - 0.7), (-232.5, R - 0.7), (-233.0, R), (B + 1.3, R), (B, R - 1.3), (B, r + 1.9), (B + 1.9, r), (F.Y_FOND, r), (F.Y_FOND, 0.0001), (-186.0, 0.0001)], 24, (0, F.ZB))), "tube", vif=28)
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(-42.9, 5.0), (-42.9, 7.2), (-60.0, 7.2), (-60.0, 5.0)], 16, (0, F.ZB))), "tube", vif=28)
    # le guidon : la plus grosse dent du dos, son grain de laiton
    galet(M, FLANC[1], F.simplifier(F.GUIDON, 0.05), -F.E_GUIDON, F.E_GUIDON, 0.6, 1, "garde")
    c, d = F.GRAIN
    M.solide(BM(lambda bm: O.bm_rev_axe(bm, [(-1.8, 1.7), (0.8, 1.7), (1.3, 1.15)], 12, (0, *c), unit(V([0, *d])))), "laiton", vif=40)
    # la chape de la baïonnette : deux oreilles et leur boulon
    for k in (1, -1):
        plaque(M, FLANC[k], F.CHAPE, *F.X_CHAPE, ch=1.0, zone="garde", zone_dos="garde")
        boulon(M, FLANC[k], F.PIV, F.X_CHAPE[1] - 1.0, F.X_CHAPE[1] + 1.5, F.R_BOULON_B, n=16, tourne=0.5)
    return M


# =================================================================== CARCASSE : flancs forgés, garde, bande, hausse, pontet à quillon
def carcasse():
    M = Maille("Corps_Carcasse")
    C = FLANC[1]
    bo = []                                                         # le bouclier : des points qui suivent sa rondeur
    for y in (11.2, 14.0, 16.6, 19.0):
        R = 19.4 - 9.5 * max(0.0, (y - 11.0) / 11.0) ** 1.6
        h = math.sqrt(max(0.0, R * R - 11.2 ** 2)) + 0.9
        bo += [(y + 0.5 * (1 - q * q), F.ZC + h * q) for q in (-1.0, -0.78, -0.45, 0.0, 0.45, 0.78, 1.0)]
    fl = F.FLANC_C                                                  # et le bord d'avant suit la même rondeur, derrière les culots
    i = int(np.argmax(np.diff(fl[:, 1])))
    fl = np.insert(fl, i + 1, [(fl[i, 0], F.ZC + 16.7 * q) for q in (-1.0, -0.78, -0.45, 0.0, 0.45, 0.78, 1.0)], 0)
    for k in (1, -1):
        coussin(M, FLANC[k], fl, F.X_INT, F.e_flanc, (F.R_BORD, F.R_BORD), 2, "garde", pas=8.0, plus=bo)
    plaque(M, C, F.AME_BAS, -F.X_AME, F.X_AME, zone="garde", zone_dos="garde", ch=0.5, ch0=0.5)
    galet(M, TRAVERS, F.GARDE, *F.GARDE_Y, 2.0, 2)
    galet(M, C, F.BANDE, -F.X_BANDE, F.X_BANDE, 2.6, 2)
    galet(M, C, F.PONTET, -4.7, 4.7, 2.0, 2)
    for k, (c, r) in [(k, q) for k in (1, -1) for q in F.VIS_C]:
        x = float(F.e_flanc(V([c[0]]), V([c[1]]))[0])
        boulon(M, FLANC[k], c, x - 1.5, x + 0.75, r, n=12, tourne=0.35 if c[0] > 0 else 1.9)
    for k in (1, -1):                                               # hausse : une dent de chaque côté du cran
        plaque(M, FLANC[k], F.AILERON, *F.X_HAUSSE, ch=0.7, ch0=0.6, zone="hausse", zone_dos="hausse")
    plaque(M, C, F.arrondir([(3.0, 81.0, 0.3), (3.0, 84.4, 0.6), (12.4, 84.8, 0.6), (12.4, 81.0, 0.3)], 3), -5.2, 5.2, ch=0.4, ch0=0.4, zone="hausse", zone_dos="hausse")
    return M


# =================================================================== CROSSE : deux plaquettes de micarta, la soie d'acier, deux boulons, le pommeau
def crosse():
    M = Maille("Corps_Crosse")
    C = FLANC[1]
    P = F.simplifier(F.PLAQ, 0.10)
    for k in (1, -1):
        coussin(M, FLANC[k], P, F.X_PL0, F.e_plaq, F.BORD_PL, 4, "micarta", pas=9.0)
        for c in F.BOULONS:
            x = float(F.e_plaq(V([c[0]]), V([c[1]]))[0])
            boulon(M, FLANC[k], c, x - 2.0, x + 1.25, F.R_BOULON, tourne=0.9 if c is F.BOULONS[0] else 2.3)
    plaque(M, C, F.SOIE, -F.X_SOIE, F.X_SOIE, zone="soie", zone_dos="soie", ch=0.4, ch0=0.4)
    galet(M, C, F.POMMEAU, -F.X_POM, F.X_POM, 3.0, 2)
    o, d, r, l = F.TETON
    prof = [(0.0, r + 0.2)] + [(q, r * h) for q0 in np.arange(1.2, l - 1.5, 1.5) for q, h in ((q0, 1.0), (q0 + 0.75, 0.80))] + [(l - 0.7, r), (l, r * 0.72)]
    M.solide(BM(lambda bm: O.bm_rev_axe(bm, prof, 12, (0, *o), (0, *d))), "garde", vif=60)
    return M


# =================================================================== BARILLET, cartouches, grue
def barillet():
    M = Maille("Barillet")
    R0, pi = F.R_BAR, math.pi
    M.nouvelle()
    y0, y1 = F.CY0 + 1.3, F.CY1 - 1.0                                # entre les deux chanfreins
    S6 = pi / 6                                                     # un secteur : 30 degrés de part et d'autre d'une cannelure
    be = float(F.bord_cannelure(y0))
    ang = np.concatenate([np.linspace(-S6, -be, 3), np.linspace(-be, be, 7)[1:], np.linspace(be, S6, 3)[1:]])
    k_ = R0                                                         # u = angle * R0 (mm)
    ys = np.concatenate([[y0, F.Y_CAN], F.Y_CAN + (F.Y_BOUT_CAN - F.Y_CAN) * np.sin(np.linspace(0, pi / 2, 6))[1:]])
    bo = V([(float(F.bord_cannelure(y)) * k_, y) for y in ys])      # le bord droit de la cannelure, de l'avant au bout
    bord = np.concatenate([bo, (bo * V([-1, 1]))[::-1][1:]])
    rect = [(a * k_, y0) for a in ang] + [(a * k_, y1) for a in np.linspace(S6, -S6, 5)]
    dans = [np.stack([bo[:, 0] * q, F.Y_CAN + np.minimum(bo[:, 1] - F.Y_CAN, 1e9) * 1.0], 1)[:3] for q in (0.66, 0.33, -0.33, -0.66)]
    plus = [(0.0, y) for y in (F.Y_CAN, F.Y_CAN + 2.0, F.Y_CAN + 3.6)] + [(q * k_ * be * 0.5, F.Y_CAN + 2.0) for q in (-1, 1)] + [(a * k_, y) for a in (-S6 * 0.86, S6 * 0.86) for y in (-30.0, -18.0, -6.0)] + [(a * k_, -1.0) for a in (-0.25, 0.0, 0.25)]
    Q, T = O.remplir([rect], plus, [bord] + [V([(a * k_, y0), (a * k_, F.Y_CAN)]) for a in np.linspace(-be, be, 7)[1:-1]])
    phi, yy = Q[:, 0] / k_, Q[:, 1]
    r = F.r_bar(phi, yy)
    c = Q[T].mean(1)
    creux = F.dedans(c[:, 0], c[:, 1], np.concatenate([bord, [(-be * k_, y0 - 0.0)]]))
    h = 1e-3
    drp, dry = (F.r_bar(phi + h, yy) - F.r_bar(phi - h, yy)) / (2 * h), (F.r_bar(phi, yy + 0.02) - F.r_bar(phi, yy - 0.02)) / 0.04
    ce = F.R_BAR + F.RHO - F.PROF

    def n_creux(i):
        """normale de la fraise (cylindre, puis boule)"""
        p = V([r[i] * math.sin(phi[i]), max(0.0, yy[i] - F.Y_CAN), r[i] * math.cos(phi[i])])
        return unit(V([0, 0, ce]) - p)
    for s in range(6):
        t0 = pi / 6 + s * pi / 3
        ct, st = math.cos(t0), math.sin(t0)
        tour = lambda v: V([v[0] * ct + v[2] * st, v[1], -v[0] * st + v[2] * ct])
        for t, cr in zip(T, creux):
            co = []
            for i in t:
                p = V([r[i] * math.sin(phi[i]), yy[i], r[i] * math.cos(phi[i])])
                n = n_creux(i) if cr else V([math.sin(phi[i]), 0, math.cos(phi[i])])
                co.append((tour(p) + V([0, 0, F.ZC]), tour(n), (34 if cr else 30, 0, 0), None))
            M.face(co, "cannelure" if cr else "barillet")
    # chanfreins avant et arrière (ils suivent les cannelures), puis les faces percées
    def tourne(a, rr, y):
        return V([rr * math.sin(a), y, F.ZC + rr * math.cos(a)])
    bor = []
    for ya, yb, sg, liste, rf in ((y1, F.CY1, 1, np.linspace(-S6, S6, 5), lambda a: R0), (y0, F.CY0, -1, ang, lambda a: float(F.r_bar(a, y0)))):
        A, B_ = [], []
        for s in range(6):
            t0 = pi / 6 + s * pi / 3
            for a in liste[:-1]:
                n = unit(V([math.sin(a + t0), sg, math.cos(a + t0)]))
                A.append((tourne(a + t0, rf(a), ya), n, (31, 0, 0), None))
                B_.append((tourne(a + t0, rf(a) - abs(yb - ya), yb), n, (31, 0, 0), None))
        M.bande(A, B_, "barillet")
        bor.append(([x[0] for x in B_], yb, sg))
    cc = lambda i, q, m=14: [(F.OFF_CH * math.sin(pi / 3 * i) + q * math.sin(2 * pi * j / m), F.ZC + F.OFF_CH * math.cos(pi / 3 * i) + q * math.cos(2 * pi * j / m)) for j in range(m)]
    for B_, y, sg in bor:
        M.pleine([[(p, (0, sg, 0), (32, 0, 0), None) for p in B_]] + [[((x, y, z), (0, sg, 0), (32, 0, 0), None) for x, z in cc(i, F.R_CH)] for i in range(6)], "barillet")
    for i in range(6):
        c = V([F.OFF_CH * math.sin(pi / 3 * i), F.ZC + F.OFF_CH * math.cos(pi / 3 * i)])
        b = [[((x, y, z), (c[0] - x, 0, c[1] - z), (35, 0, 0), None) for x, z in cc(i, F.R_CH)] for y in (F.CY1, F.CY0)]
        M.bande(b[0], b[1], "ame")
    # étoile d'extraction, tige courte
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(F.CY1 - 0.5, 0.0001), (F.CY1 - 0.5, 7.9), (F.CY1 + 0.5, 7.9), (F.CY1 + 0.9, 7.4), (F.CY1 + 0.9, 3.0), (F.CY1 + 1.8, 2.6), (F.CY1 + 1.8, 0.0001)], 16, CA)), "acier", vif=45)
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(F.CY0 + 2, 0.0001), (F.CY0 + 2, 2.1), (-48.5, 2.1), (-48.5, 0.0001)], 10, CA)), "acier", vif=45)
    return M


def cartouches():
    out = []
    for i in range(6):
        t = -math.radians(60 * i)
        c = (F.OFF_CH * math.sin(t), F.ZC + F.OFF_CH * math.cos(t))
        M = Maille("Barillet_Cartouche_%d" % (i + 1))
        M.solide(BM(lambda bm: O.bm_rev_axe(bm, [(-1.7, 0.0), (-1.7, 5.0), (-1.35, 5.35), (-0.25, 5.35), (-0.25, 4.4), (34.0, 4.3), (39.0, 3.1), (43.0, 0.0)], 12, (c[0], F.CY1, c[1]), (0, -1, 0))), "etui",
                 vif=40, loc=lambda p, c=c: (40, math.hypot(p[0] - c[0], p[2] - c[1]), p[1]))
        out.append(M)
    return out


def grue():
    M = Maille("Grue")
    plaque(M, TRAVERS, F.GRUE, -48.55, -43.9, ch=0.7, ch0=0.7, zone="garde", zone_dos="garde")
    M.solide(BM(lambda bm: O.bm_revolution(bm, [(-45.0, 0.0001), (-45.0, 4.6), (-43.2, 4.6), (-42.9, 4.3), (-42.9, 0.0001)], 14, CA)), "acier", vif=28)
    return M


# =================================================================== CHIEN, DÉTENTE
def chien():
    M = Maille("Chien")
    plaque(M, FLANC[1], F.simplifier(F.arrondir(F.CHIEN, 5), 0.08), -2.9, 2.9, ch=0.75, ch0=0.75, zone="chien", zone_dos="chien")
    plaque(M, FLANC[1], F.arrondir(F.CRETE, 4), -5.4, 5.4, ch=0.7, ch0=0.7, zone="chien", zone_dos="chien")      # la crête où se pose le pouce, striée
    return M


def detente():
    M = Maille("Detente")
    plaque(M, FLANC[1], F.simplifier(F.courbe(F.DETENTE + F.DETENTE[:1], 4)[:-1], 0.05), -2.7, 2.7, ch=0.8, ch0=0.8, zone="detente", zone_dos="detente")
    return M


def construire():
    import traceback
    t0 = time.time()
    L, rates = [], []
    for nom, f in (("carcasse", carcasse), ("canon", canon), ("crosse", crosse), ("barillet", barillet), ("cartouches", cartouches), ("grue", grue), ("chien", chien), ("detente", detente), ("baionnette", baionnette)):
        try:
            m = f()
            L += m if isinstance(m, list) else [m]
        except Exception:
            rates.append(nom)
            print("PIÈCE RATÉE :", nom)
            traceback.print_exc()
    print("pièces construites : %d, %d triangles, %.0f s%s" % (len(L), sum(m.triangles() for m in L), time.time() - t0, " ; RATÉES : " + ", ".join(rates) if rates else ""))
    return {m.nom: m for m in L}
