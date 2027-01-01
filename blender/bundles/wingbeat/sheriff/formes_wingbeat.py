# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff WINGBEAT : LES FORMES. numpy seul, aucun fichier écrit. Tout en MILLIMÈTRES.
Seule source des contours et des dessins (ailes, dos, crosse, lame) : le modèle (build_wingbeat.py) et la peinture (peindre_wingbeat.py)
lisent les mêmes fonctions, donc une nervure peinte tombe exactement sur la nervure en relief.
Les contours viennent du couteau : blender/couteaux/monarch/formes_monarch.py (AILE, NERVURES, APEX, FENETRES).
Repère : X = flanc gauche vu en jeu, -Y = avant, Z = haut.
"""
import os, sys, math
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
COUTEAU = os.path.normpath(os.path.join(ICI, "..", "..", "..", "couteaux", "monarch"))
if COUTEAU not in sys.path:
    sys.path.append(COUTEAU)
import formes_monarch as K
from formes_monarch import courbe, bezier, longueur, le_long, simplifier, decaler_contour, dist_ligne, dedans, doux, mini_doux, contours
V = np.array

# ------------------------------------------------------------------ COTES GÉNÉRALES
ZB = 60.0                                  # axe du canon
ZC = 46.5                                  # axe du barillet
CY0, CY1 = -42.5, 5.5                      # faces avant / arrière du barillet
OFF_CH, R_CH = 13.5, 4.5
A_BAR, R_BAR = 20.75, 21.6                  # apothème (facette, sur la chambre) et coin arrondi
R_FEN = 22.7                               # fenêtre de la carcasse
VISEE = 90.0                               # dans la tolérance du contrat (94,2 ± 6), comme le Mosquito (89,0) et le Pirate (89,4) : guidon plus court
Y_GUIDON, Y_CRAN, Z_CRAN = -226.0, 10.0, 84.6
BOUT_Y = -236.0
PRISE = V([0, 28.0, -14.0])
AXE_CHIEN, AXE_DETENTE, AXE_GRUE = V([0, 21.0, 41.0]), V([0, -7.5, 11.5]), V([9.0, -45.5, 14.0])

# ------------------------------------------------------------------ AILES : repère (a = Y de l'arme, b = mm depuis la charnière)
X_CH, Z_CH = 10.5, 73.0                    # charnière
R_CH_CH = 2.9                              # rayon des charnons
EY, EW, A0, B0 = 96.0, 122.0, -205.0, 0.05  # couteau -> mm
CAMBRE, CAMBRE_B = 32.5, (1.0, 46.0)       # degrés gagnés entre la charnière et le bord, et où
PENCHE = {"av": 0.06, "ar": 0.015}          # chaque aile penche vers le joueur : son bord avant est plus dehors que son bord arrière
EP, CH, PROF, PENTE = 3.0, 0.90, 0.95, 0.65
COUCHE = {"av": 4.3, "ar": -0.1}           # milieu de chaque aile, le long de la normale : l'arrière passe 4 mm sous l'avant
BI = 2.2                                   # bord côté charnière
L_EXT, L_SEP, L_CHARN = 7.4, 3.2, 7.4      # bords noirs
K_NERV = 1.18


def kn(y, w):
    """point du couteau (y, w) -> (a, b) en mm"""
    return V([A0 + (np.asarray(y, float) + 1.066) * EY, (np.asarray(w, float) + B0) * EW]).T


_ext = kn(K._ext[:, 0], K._ext[:, 1])
_creux = int(np.argmin(np.hypot(*(K._ext - V([-0.200, 0.288])).T)))
EXT_AV, EXT_AR = _ext[:_creux + 1], _ext[_creux:]
NOTCH = _ext[_creux]
SEP = bezier(NOTCH + V([1.0, 1.5]), kn(-0.285, 0.115), V([-146.0, BI]), 40)     # la séparation des deux ailes


def _couper(P, d):
    """enlève d mm au bout de la ligne P"""
    L = longueur(P)
    k = L < L[-1] - d
    return np.concatenate([P[k], le_long(P, V([L[-1] - d]))])


def _contours():
    # aile avant : le grand lobe, un coin arrondi au creux, la séparation, la charnière
    sep = SEP + V([2.0, 0])
    a = _couper(EXT_AV, 5.0)
    b = _couper(sep[::-1], 5.0)[::-1]
    coin = courbe([a[-3], a[-1], NOTCH + V([1.1, -0.9]), b[0], b[2]], 8)[8:-8]
    bas = _couper(b, 2.5)
    c0 = courbe([bas[-1], V([bas[-1][0] - 1.9, BI + 0.5]), V([bas[-1][0] - 4.4, BI])], 5)[1:]
    avant = courbe([V([-198.0, BI]), V([-202.6, 4.2]), EXT_AV[0]], 8)
    av = np.concatenate([a[:-1], coin, bas[1:], c0, avant[:-1]])
    # aile arrière : elle commence 9 mm sous l'avant
    ca = le_long(SEP[::-1], V([0.0, 5.0, 9.0, 14.0, 20.0, 27.0]))
    cache = courbe([V([ca[0][0] + 6.6, BI]), V([ca[0][0] + 5.6, BI + 2.4]), ca[1] + V([4.2, 2.4]), ca[2] + V([-1.5, 3.4]), ca[3] + V([-6.5, 3.2]), ca[4] + V([-7.5, 3.0]), ca[5] + V([-5.0, 3.0]),
                    NOTCH + V([-3.5, -2.2]), NOTCH + V([1.5, 0.35]), EXT_AR[7]], 6)
    fin = courbe([EXT_AR[-1], V([-57.6, BI + 0.3]), V([-61.0, BI])], 5)[1:]
    ar = np.concatenate([cache, EXT_AR[8:-1], EXT_AR[-1:], fin])
    return simplifier(av, 0.07), simplifier(ar, 0.07)


AV, AR = _contours()
CONTOUR = {"av": AV, "ar": AR}
PIV = kn(*K.PA)                                                    # la grande vis du couteau
VIS_AR = V([-65.5, 9.6])                                           # la vis du fond, près de la carcasse
R_VIS, R_VIS_AR = 4.0, 3.5                                         # Ø 8 ; Ø 7
_N = [(kn(*V(p).T), l0 * 93 * K_NERV, l1 * 93 * K_NERV) for p, l0, l1 in K.NERVURES]
NERV_AV = [_N[0], _N[1]]
NERV_AR = [_N[3], _N[4], _N[5]]
APEX = kn(K.APEX[:, 0], K.APEX[:, 1])
FENETRES = [(*kn(y, w), a * 93, b * 93 * 1.08, ang) for y, w, a, b, ang in K.FENETRES]


def decaler_sur(P, d):
    """décale un contour sans qu'il se recoupe : là où un angle est trop serré, on décale moins. -> (contour, direction du dehors)"""
    P = np.asarray(P, float)
    _, m = decaler_contour(P, 1.0)
    n = len(P)
    pas = decaler_contour(P, d)[0] - P
    t = np.ones(n)
    for _ in range(14):
        Q = P + pas * t[:, None]
        mal = np.zeros(n, bool)
        A, B = Q, np.roll(Q, -1, 0)
        e = B - A
        for i in range(n):
            a, r = A[i], e[i]
            w = A - a
            den = r[0] * e[:, 1] - r[1] * e[:, 0]
            den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            u, v = (w[:, 0] * e[:, 1] - w[:, 1] * e[:, 0]) / den, (w[:, 0] * r[1] - w[:, 1] * r[0]) / den
            k = (u > -1e-6) & (u < 1 + 1e-6) & (v > -1e-6) & (v < 1 + 1e-6)
            k[[i, (i + 1) % n, (i - 1) % n]] = False
            # une arête retournée (elle a changé de sens) est aussi un pli
            if k.any() or r @ (P[(i + 1) % n] - P[i]) <= 0:
                for j in np.nonzero(k)[0].tolist() + [i]:
                    mal[[j, (j + 1) % n]] = True
        if not mal.any():
            return Q, m
        t[mal | np.roll(mal, 1) | np.roll(mal, -1)] *= 0.72
    return P + pas * t[:, None], m


def champ_aile(A, B, quoi):
    """F > 0 : panneau d'ambre (distance au noir, mm) ; d = distance au contour (+ dedans)."""
    C = CONTOUR[quoi]
    d = dist_ligne(A, B, np.concatenate([C, C[:1]]))
    d = np.where(dedans(A, B, C), d, -d)
    if quoi == "av":
        de = np.minimum(dist_ligne(A, B, EXT_AV), 99)
        F = np.minimum(np.where(d > 0, de, -de) - L_EXT, B - L_CHARN)
        F = mini_doux(F, np.where(d > 0, dist_ligne(A, B, SEP + V([2.0, 0])), -1) - L_SEP, 1.6)
        F = mini_doux(F, np.hypot(A - PIV[0], B - PIV[1]) - 7.8, 1.9)
        F = np.where(A < PIV[0] + 3, np.minimum(F, -2), F)
        N = NERV_AV
    else:
        de = dist_ligne(A, B, EXT_AR)
        F = np.minimum(np.where(d > 0, de, -de) - L_EXT, B - L_CHARN)
        F = mini_doux(F, dist_cote(A, B, SEP + V([2.0, 0])) - 2.2, 1.6)
        N = NERV_AR
    for P, l0, l1 in N:
        Q = bezier(*P)
        F = mini_doux(F, dist_ligne(A, B, Q, np.linspace(l0, l1, len(Q)) / 2), 1.6)
    if quoi == "ar":
        j = np.interp(B, APEX[::-1, 1], APEX[::-1, 0])
        F = mini_doux(F, (j - A) * 0.9, 1.6)
        for ca, cb, a, b, ang in FENETRES[:2]:
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            u, v = (A - ca) * c + (B - cb) * s, -(A - ca) * s + (B - cb) * c
            F = np.maximum(F, (1 - np.hypot(u / a, v / b)) * b * 0.95)
        F = mini_doux(F, np.hypot(A - VIS_AR[0], B - VIS_AR[1]) - 6.3, 1.2)
    return F.astype(np.float32), d.astype(np.float32)


def dist_cote(A, B, P):
    """distance à la ligne P, positive du côté arrière (a croissant)"""
    a = np.interp(B, P[::-1, 1], P[::-1, 0])
    return dist_ligne(A, B, P) * np.sign(A - a)


def points_aile(quoi):
    """(a, b, rayon) des gros points blancs, au milieu du bord noir"""
    E = EXT_AV if quoi == "av" else EXT_AR
    P, _ = decaler_contour(np.concatenate([E, [V([-130.0, -60.0])]]), -3.85)
    P = P[:len(E)]
    L = longueur(P)
    if quoi == "av":
        s0, s1, n = L[np.argmin(np.abs(P[:, 0] + 184))], L[-1] - 4.6, 7
    else:
        s0, s1, n = 5.0, L[np.argmin(np.hypot(P[:, 0] + 62.6, P[:, 1] - 19))], 7
    out = []
    for k, s in enumerate(np.linspace(s0, s1, n)):
        t = k / (n - 1)
        r = 1.95 + 0.50 * math.sin(math.pi * min(1, t * 1.15 + 0.12))
        out.append((*map(float, le_long(P, V([s]))[0]), r))
    return out


def points_or(quoi, rangee=0):
    """points d'or du jade : une grande rangée près du bord, une petite derrière (comme dans les manches du couteau)"""
    E = EXT_AV if quoi == "av" else EXT_AR
    dd, esp, r = ((6.2, 9.4, 1.80), (11.0, 9.4, 1.0))[rangee]
    P, _ = decaler_contour(np.concatenate([E, [V([-130.0, -60.0])]]), -dd)
    P = P[3:len(E) - 3]
    P = P[(P[:, 0] > -190) & (P[:, 0] < -63) & (P[:, 1] > 10)]
    L = longueur(P)
    return [(float(a), float(b), r) for a, b in le_long(P, np.arange(2.0 + (esp / 2 if rangee else 0), L[-1], esp))]


# profil cambré : une abscisse curviligne b -> (radial, normal, angle)
_b = np.linspace(0, 64, 641)
_phi = np.radians(CAMBRE) * np.clip((_b - CAMBRE_B[0]) / (CAMBRE_B[1] - CAMBRE_B[0]), 0, 1)
_X = np.concatenate([[0], np.cumsum(np.cos(_phi[:-1]) * np.diff(_b))])
_Nn = np.concatenate([[0], np.cumsum(np.sin(_phi[:-1]) * np.diff(_b))])


def _couche(quoi, a, b):
    """milieu de l'aile le long de la normale : 0 dans le charnon, puis chacune sa couche ; chaque aile penche vers le joueur"""
    return COUCHE[quoi] * doux(b, 1.8, 7.0) + PENCHE[quoi] * (-131.0 - a) * doux(b, 5.0, 20.0)


def carte_aile(quoi, cote, theta=0.0):
    """(a, b, h) -> points (n, 3) ; h = hauteur depuis le milieu de l'aile, + = dehors (orange). cote = +1 flanc gauche, -1 droit."""
    th = math.radians(theta)

    def f(a, b, h):
        a, b, h = np.broadcast_arrays(*(np.asarray(x, float) for x in (a, b, h)))
        H = h + _couche(quoi, a, b)
        X, N, ph = np.interp(b, _b, _X), np.interp(b, _b, _Nn), np.interp(b, _b, _phi)
        rad, nor = X - np.sin(ph) * H, N + np.cos(ph) * H
        x = math.sin(th) * rad + math.cos(th) * nor
        z = -math.cos(th) * rad + math.sin(th) * nor
        return np.stack([cote * (X_CH + x), a, Z_CH + z], -1)
    return f


# ------------------------------------------------------------------ DOS DE LA CARCASSE (v = mm le long du dos, w = mm en travers)
DOS = [(13.5, 83.0), (19.0, 79.4), (26.0, 72.6), (33.2, 63.8), (39.4, 53.8), (43.6, 43.8), (46.0, 33.8), (47.4, 24.4), (48.4, 16.0)]
_dos = courbe(DOS, 10)
_ldos = longueur(_dos)
LV = float(_ldos[-1])
_wv = courbe([(-4, 8.2), (0, 8.8), (10, 11.0), (20, 13.8), (30, 16.0), (40, 16.9), (50, 16.2), (60, 14.4), (70, 12.9), (80, 12.4)], 8)
PROF_COIN, EX_COIN = 11.0, 2.25
X_FENTE = 4.7


def l_dos(v):
    return np.interp(v, _wv[:, 0], _wv[:, 1])


_q = np.linspace(0, math.pi / 2, 120)
_UX, _US = np.sin(_q) ** (2 / EX_COIN), 1 - np.cos(_q) ** (2 / EX_COIN)


def carte_dos(v, w, h):
    """(v, w, h) -> points ; la peau de la carcasse côté joueur ; au-delà du coin on continue sur le flanc."""
    v, w, h = np.broadcast_arrays(*(np.asarray(x, float) for x in (v, w, h)))
    vv = np.clip(v, 0, LV)
    p = np.stack([np.interp(vv, _ldos, _dos[:, 0]), np.interp(vv, _ldos, _dos[:, 1])], -1)
    e = 0.8
    a, b = np.clip(vv - e, 0, LV), np.clip(vv + e, 0, LV)
    t = np.stack([np.interp(b, _ldos, _dos[:, k]) - np.interp(a, _ldos, _dos[:, k]) for k in (0, 1)], -1)
    t /= np.linalg.norm(t, axis=-1, keepdims=True)
    n = np.stack([-t[..., 1], t[..., 0]], -1)
    W = l_dos(v)
    x = W[..., None] * _UX
    s = PROF_COIN * _US
    sh = W.shape
    L = np.concatenate([np.zeros(sh + (1,)), np.cumsum(np.hypot(np.diff(x, axis=-1), np.diff(s)), -1)], -1)
    q = np.abs(w)
    X, S = np.empty(sh), np.empty(sh)
    nx, ns = np.empty(sh), np.empty(sh)
    for i in np.ndindex(sh):
        X[i] = np.interp(q[i], L[i], x[i])
        S[i] = np.interp(q[i], L[i], s) + max(0.0, q[i] - L[i][-1])
        aa = X[i] / W[i]
        bb = max(0.0, 1 - min(1.0, S[i] / PROF_COIN))
        gx, gs = aa ** (EX_COIN - 1) / W[i], bb ** (EX_COIN - 1) / PROF_COIN
        g = math.hypot(gx, gs)
        nx[i], ns[i] = gx / g, gs / g
    X, S = X + nx * h, S - ns * h
    return np.stack([np.sign(w + 1e-12) * X, p[..., 0] - n[..., 0] * S, p[..., 1] - n[..., 1] * S], -1)


# la plaque du dos : un demi-monarque de chaque côté du chien (w > 0 ; l'autre est son miroir)
DOS_EXT = courbe([(10.2, 7.6), (9.2, 9.2), (11.0, 12.2), (17.0, 16.4), (25.0, 20.2), (33.0, 22.0), (39.6, 21.2), (43.4, 18.6)], 8)
DOS_EXT2 = courbe([(43.4, 18.6), (47.0, 19.2), (52.6, 19.6), (58.6, 17.6), (63.6, 13.2), (66.4, 7.6), (66.8, 3.2)], 8)
DOS_INT = courbe([(66.8, 3.2), (65.6, 1.9), (60.0, 1.6), (51.5, 1.7), (47.4, 3.4), (44.6, 6.0), (41.0, 6.9), (26.0, 6.9), (14.0, 7.0), (11.2, 7.0), (10.2, 7.6)], 6)
PLAQUE = simplifier(np.concatenate([DOS_EXT, DOS_EXT2[1:], DOS_INT[1:-1]]), 0.11)
_BD = (45.6, 8.6)                                                  # d'où partent les nervures
NERV_DOS = [((_BD, (32.0, 11.0), (17.5, 17.6)), 0.9, 0.7), ((_BD, (43.6, 13.0), (42.6, 20.5)), 1.0, 2.0), ((_BD, (55.0, 9.4), (64.0, 13.5)), 0.9, 0.7), ((_BD, (45.2, 7.2), (44.4, 5.4)), 1.6, 1.8)]


def champ_dos(Vv, W):
    W = np.abs(W)
    d = dist_ligne(Vv, W, np.concatenate([PLAQUE, PLAQUE[:1]]))
    d = np.where(dedans(Vv, W, PLAQUE), d, -d)
    ext = np.minimum(dist_ligne(Vv, W, DOS_EXT), dist_ligne(Vv, W, DOS_EXT2))
    F = np.minimum(np.where(d > 0, ext, -ext) - 3.75, np.where(d > 0, d, -1) - 1.0)
    for P, l0, l1 in NERV_DOS:
        Q = bezier(*P)
        F = mini_doux(F, dist_ligne(Vv, W, Q, np.linspace(l0, l1, len(Q)) / 2), 0.9)
    return F.astype(np.float32), d.astype(np.float32)


def points_dos():
    out = []
    for E, n, s0, s1 in ((DOS_EXT, 5, 7.0, 3.6), (DOS_EXT2, 4, 4.2, 6.5)):
        P, _ = decaler_contour(np.concatenate([E, [V([45.0, 2.0])]]), -2.35)
        P = P[:len(E)]
        L = longueur(P)
        for k, s in enumerate(np.linspace(s0, L[-1] - s1, n)):
            out.append((*map(float, le_long(P, V([s]))[0]), 1.35 + 0.25 * math.sin(math.pi * (k + 0.6) / n)))
    return out


# ------------------------------------------------------------------ CROSSE : une aile repliée (a = Y, b = Z)
CR_AV = courbe([(14.0, 0.5), (16.0, -7.0), (17.6, -16.5), (19.6, -26.0), (22.8, -33.6), (27.0, -38.6), (27.6, -45.5), (27.4, -55.0), (30.0, -68.0), (35.0, -81.0), (42.0, -92.5), (50.0, -101.5)], 8)
CR_AR = courbe([(48.6, 16.6), (50.4, 6.0), (52.0, -7.0), (54.8, -21.0), (59.4, -36.0), (65.8, -51.0), (73.0, -65.0), (79.6, -78.5), (83.0, -91.0)], 8)
CR_BAS = courbe([(50.0, -101.5), (56.5, -107.4), (64.5, -110.8), (72.6, -110.0), (79.4, -104.0), (83.0, -91.0)], 8)
CROSSE = simplifier(np.concatenate([CR_AV, CR_BAS[1:], CR_AR[::-1][1:]]), 0.13)
X_TR, X_BORD, BOMBE = 4.2, 7.4, 5.6                                # tranche de jade, bord de la plaquette, bombé


def x_crosse(a, b):
    """demi-épaisseur de la crosse en (Y, Z) : bombée entre les deux bords, qui retombe au talon"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    f, r, t = dist_ligne(a, b, CR_AV), dist_ligne(a, b, CR_AR), dist_ligne(a, b, CR_BAS)
    u = (f - r) / (f + r + 1e-6)
    k = 1 - (1 - np.clip(t / 17.0, 0, 1)) ** 2.3
    return X_BORD + BOMBE * (1 - np.abs(u) ** 2.3) * k


def carte_crosse(cote):
    def f(a, b, h):
        a, b, h = np.broadcast_arrays(*(np.asarray(x, float) for x in (a, b, h)))
        return np.stack([cote * (x_crosse(a, b) + h), a, b], -1)
    return f


_BC = (38.0, -3.0)
NERV_CR = [((_BC, (33.0, -22.0), (21.0, -32.0)), 3.0, 2.8), ((_BC, (41.0, -38.0), (24.0, -52.0)), 3.6, 5.2), ((_BC, (48.0, -48.0), (38.0, -92.0)), 3.2, 2.8), ((_BC, (52.0, -44.0), (60.0, -112.0)), 3.2, 3.0),
           ((_BC, (52.0, -34.0), (80.0, -84.0)), 3.0, 2.8)]
VIS_CR = ((34.5, -5.2, 3.9), (61.5, -93.0, 3.9))


def champ_crosse(A, B):
    d = dist_ligne(A, B, np.concatenate([CROSSE, CROSSE[:1]]))
    d = np.where(dedans(A, B, CROSSE), d, -d)
    f, r, t = dist_ligne(A, B, CR_AV), dist_ligne(A, B, CR_AR), dist_ligne(A, B, CR_BAS)
    F = np.minimum(np.minimum(f - 3.6, r - 6.8), t - 6.8)
    F = np.where(d > 0, F, -1.0)
    for P, l0, l1 in NERV_CR:
        Q = bezier(*P)
        F = mini_doux(F, dist_ligne(A, B, Q, np.linspace(l0, l1, len(Q)) / 2), 1.6)
    F = mini_doux(F, -6.5 - B + 0.30 * (A - 30), 1.6)               # laque pleine en haut, sous le collier
    for a, b, rr in VIS_CR:
        F = mini_doux(F, np.hypot(A - a, B - b) - rr - 2.6, 1.6)
    return F.astype(np.float32), d.astype(np.float32)


def points_crosse():
    E = np.concatenate([CR_AR, CR_BAS[::-1][1:]])
    P, _ = decaler_contour(np.concatenate([E, [V([35.0, -40.0])]]), 3.6)
    Q, _ = decaler_contour(np.concatenate([E, [V([35.0, -40.0])]]), -3.6)
    P = P if dedans(P[30:31, 0], P[30:31, 1], CROSSE)[0] else Q
    P = P[:len(E)]
    L = longueur(P)
    return [(*map(float, le_long(P, V([s]))[0]), 2.0 + 0.25 * math.sin(math.pi * k / 14)) for k, s in enumerate(np.linspace(16.0, L[-1] - 5.0, 15))]


# ------------------------------------------------------------------ CANON-LAME
Y_COL = -190.0                                                     # le collier d'or
_haut = courbe([(-240, 68.0), (-234.0, 69.6), (-226.0, 72.2), (-216.0, 75.6), (-207.0, 76.0), (-198.0, 74.0), (-190.0, 71.0), (-184.0, 70.0)], 8)
_bas = courbe([(-240, 52.0), (-234.0, 50.4), (-226.0, 47.2), (-216.0, 44.9), (-207.0, 44.6), (-198.0, 46.6), (-190.0, 49.0), (-184.0, 50.0)], 8)
EP_LAME = 7.0


def l_haut(y):
    return np.interp(y, _haut[:, 0], _haut[:, 1])


def l_bas(y):
    return np.interp(y, _bas[:, 0], _bas[:, 1])


def biseau(y):
    """largeur des chants en biseau : nulle au collier, pleine au ventre"""
    t = np.clip((-np.asarray(y, float) - 191.5) / 9.0, 0, 1)
    return 1.8 + 3.0 * np.sqrt(1 - (1 - t) ** 2)


def nervures_lame():
    """gravure du couteau : 4 paires de nervures courbes, couchées vers la bouche [(points (y, z), demi-largeur0, demi-largeur1)]"""
    out = []
    for k, y0 in enumerate((-194.6, -203.0, -211.6, -220.2)):
        for s in (1, -1):
            y1 = y0 - 14.5 + 0.9 * k
            z1 = float(l_haut(y1) - biseau(y1) - 0.5) if s > 0 else float(l_bas(y1) + biseau(y1) + 0.5)
            zm = ZB + 0.80 * (z1 - ZB)
            out.append((bezier((y0, ZB), (y0 - 4.6, zm), (y1, z1), 16), 0.62, 0.34))
    return out


ARETE_LAME = (V([[-192.5, ZB], [-229.0, ZB]]), 0.72, 0.42)
# le dessus du canon : la même gravure, vue de dessus (y, x), jusqu'à la carcasse
X_RAIL, Z_RAIL, Z_FAITE = 7.2, 71.4, 74.2


def nervures_rail():
    out = []
    for k, y0 in enumerate(np.arange(-66.0, -176.0, -13.5)):
        for s in (1, -1):
            out.append((bezier((y0, 0.0), (y0 - 7.5, s * 4.6), (y0 - 19.0, s * 6.4), 14), 0.62, 0.34))
    return out


ARETE_RAIL = (V([[-60.0, 0.0], [-185.5, 0.0]]), 0.66, 0.5)


def dist_traits(Y, Z, traits):
    g = np.full(np.shape(Y), 9.0, np.float32)
    for P, r0, r1 in traits:
        g = np.minimum(g, dist_ligne(Y, Z, P, np.linspace(r0, r1, len(P))))
    return g


def cellules(champ, a0, a1, b0, b1, pas=0.25, tol=0.13, aire=6.0):
    """contours des panneaux d'ambre (haut de la paroi), lissés et simplifiés"""
    a, b = np.arange(a0, a1, pas), np.arange(b0, b1, pas)
    A, B = np.meshgrid(a, b)
    F = champ(A, B)[0]
    out = []
    for c in contours(F, a[0], b[0], pas):
        ar = 0.5 * np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1])
        if abs(ar) > aire:
            for _ in range(4):
                c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
            c = simplifier(c, tol)
            out.append(c if ar > 0 else c[::-1])
    return out


# ------------------------------------------------------------------ BARILLET-CHRYSALIDE
Y_ANNEAU = (-12.6, -7.0)                                           # l'anneau d'or, au tiers arrière
Y_POINT, R_POINT = -25.5, 3.1


def r_barillet(t, y=None):
    """rayon à l'angle t (radians, 0 = chambre du haut) : six facettes douces"""
    d = (np.asarray(t) + math.pi / 6) % (math.pi / 3) - math.pi / 6
    a, b = A_BAR / np.cos(d), R_BAR
    h = np.clip(0.5 + 0.5 * (b - a) / 1.5, 0, 1)
    r = b + (a - b) * h - 1.5 * h * (1 - h)
    if y is not None:
        y = np.asarray(y, float)
        av = np.clip((-37.2 - y) / 5.3, 0, 1)
        r = r - 1.7 * (1 - np.sqrt(1 - 0.92 * av ** 2)) - 0.45 * doux(-y, 16, 40) - 1.1 * np.clip((y - 3.9) / 1.6, 0, 1) ** 1.6
    return r


if __name__ == "__main__":
    for q in ("av", "ar"):
        c = cellules(lambda A, B: champ_aile(A, B, q), -206, -56, 0, 62)
        print(q, "contour", len(CONTOUR[q]), CONTOUR[q].min(0).round(1), CONTOUR[q].max(0).round(1), "cellules", [len(x) for x in c], "points", len(points_aile(q)))
    print("dos", LV, [len(x) for x in cellules(champ_dos, 5, 70, 0, 26)], len(points_dos()))
    print("crosse", [len(x) for x in cellules(champ_crosse, 10, 86, -113, 20)], len(points_crosse()))
