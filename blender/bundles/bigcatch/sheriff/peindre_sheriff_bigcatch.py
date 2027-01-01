# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH (id « BigCatch ») : LA PEINTURE. Écrit les 4 cartes 2048 (numpy + OpenImageIO), d'après _cache/geo.npz et _cache/ombre.npy
(build_sheriff_bigcatch.py, étapes uv et cuire). Lancer seul :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -B peindre_sheriff_bigcatch.py [couleur] [dossier=...]
On peint EN VOLUME : chaque texel connaît sa place sur le poisson. Les fonctions sont celles du couteau (peindre_bigcatch.py), portées en millimètres
(1 stud = 114,3 mm) : mêmes teintes, mêmes écailles, mêmes points, même oeil, même anneau. Tout passe par une palette (palettes_sheriff_bigcatch.py).
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_sheriff_bigcatch as F
import trame_sheriff_bigcatch as Tr
from formes_sheriff_bigcatch import doux, STUD
import peindre_bigcatch as Kp                         # la peinture du couteau : bruits, acier, mélange, chiffres
from peindre_bigcatch import rgb, mel, bruit, fbm, cellules, rampe, acier, metal_de, brosse, Couche
PI = math.pi
GRAVE = 62                                            # fond des écailles gravées (le couteau : 42 sur une lame large ; ici plus petit, donc moins noir)

# ------------------------------------------------------------------ PLACE SUR LE POISSON, en mm
_TG = np.linspace(0, F.NST, 480)
_TH = np.linspace(0, PI, 73)
_PG = F.peau(_TG[:, None], _TH[None])                 # (480, 73, 3)
_ARC = np.concatenate([np.zeros((480, 1)), np.cumsum(np.linalg.norm(np.diff(_PG, axis=1), axis=-1), 1)], 1)
_ARC = _ARC - _ARC[:, 36:37]                          # distance depuis la ligne du milieu (+ vers le dos)
_LON = np.concatenate([np.zeros((1, 73)), np.cumsum(np.linalg.norm(np.diff(_PG, axis=0), axis=-1), 0)], 0)


def _lit(A, t, th):
    x, y = np.clip(t / F.NST, 0, 1) * 479, np.clip(th / PI, 0, 1) * 72
    i, j = np.minimum(x.astype(int), 478), np.minimum(y.astype(int), 71)
    u, v = x - i, y - j
    return (A[i, j] * (1 - v) + A[i, j + 1] * v) * (1 - u) + (A[i + 1, j] * (1 - v) + A[i + 1, j + 1] * v) * u


S_de_t = lambda t: np.interp(t, _TG, _LON[:, 36])      # longueur le long du milieu du flanc


def ecailles(X, Y):
    """les écailles du couteau (peindre_bigcatch.ecailles) : X = le long, en pas ; Y = en travers, en rangs"""
    k0 = np.floor(X).astype(int)
    r, par, pl, ident = np.full(X.shape, 9.0), np.zeros(X.shape), np.zeros(X.shape), np.zeros(X.shape, int)
    for dk in (-1, 0, 1):
        k = k0 + dk
        y = Y + 0.5 * (k % 2)
        j = np.floor(y)
        dx, dy = (X - k) / 1.18, (y - j - 0.5) / 0.60
        d = np.hypot(dx, dy)
        z = (r > 1) & (d <= 1) & (dx > -0.6)
        r = np.where(z, d, r)
        par = np.where(z, (j + k // 2) % 2, par)
        pl = np.where(z, X - k, pl)
        ident = np.where(z, (k * 31 + j.astype(int) * 7), ident)
    return r.astype(np.float32), par.astype(np.float32), pl.astype(np.float32), ident


PAS, RANG = 0.066 * STUD, 0.4235 * STUD / 6.6         # 7,5 x 7,3 mm : les écailles du couteau
# points rouges : (station t, b, rayon mm) ; b = +1 ventre, -1 dos. D'abord ceux que le joueur voit : le haut du flanc et la hanche derrière le barillet
POINTS = {1: [(5.05, -0.12, 3.5), (5.95, 0.34, 3.1), (6.55, -0.36, 3.7), (7.55, 0.16, 3.4), (8.45, -0.28, 3.0), (20.15, -0.20, 3.5), (22.1, 0.06, 3.9), (24.5, 0.24, 3.2), (28.3, -0.10, 3.2), (29.35, 0.36, 2.6), (16.2, 0.80, 2.8)],
          -1: [(5.15, 0.16, 3.4), (5.85, -0.34, 3.2), (6.75, 0.10, 3.8), (7.50, -0.30, 3.1), (8.35, 0.12, 3.0), (20.45, 0.10, 3.6), (21.85, -0.40, 3.4), (23.2, 0.20, 3.7), (28.1, 0.20, 3.1), (29.3, -0.26, 2.7), (15.4, 0.78, 2.8)]}
T_QUEUE = 31.34                                       # sous la virole commence la queue


def peau(X, pal):
    t, b = X["Q"][:, 0], np.clip(X["Q"][:, 1], -1, 1)
    P, cote = X["P"], np.where(X["P"][:, 0] >= 0, 1, -1)
    ex = F.dv(t)[3]
    th = F.th_de(b, ex)
    S, A = S_de_t(t), _lit(_ARC, t, th)               # mm le long ; mm en travers depuis le milieu du flanc (+ vers le dos)
    nom = X["nom"]
    C = Couche(t.shape, pal["ventre"], 0.0, pal["vernis"])
    sx, ax = S / STUD, A / STUD
    n1, n2 = fbm(sx * 7, ax * 7 + cote * 3.1, 4, 1), fbm(sx * 26, ax * 26 + cote * 5.3, 3, 6)
    v = b + 0.10 * (n1 - 0.5) + 0.05 * (n2 - 0.5)      # le bord d'un passage d'aérographe n'est jamais droit
    # --- dégradé d'aérographe : crème, argent verdi, vert, vert profond
    C.pose(1 - doux(v, 0.44, 0.74), pal["argent"])
    C.pose(1 - doux(v, -0.20, 0.22), pal["flanc_h"])
    C.pose(1 - doux(v, -0.84, -0.54), pal["dos"])
    C.pose(1 - doux(v, -1.00, -0.86), pal["nuit"])
    gor = pal["gorge_f"]
    C.pose(gor * 0.75 * doux(v, 0.42, 0.80) * np.exp(-((t - 4.9) / 0.9) ** 2), pal["gorge"])
    bas = gor * doux(t, 11.5, 14.0) * (1 - doux(t, 27.0, 30.0))      # la rousseur au bas de la carcasse
    C.pose(0.86 * bas * doux(v, 0.36, 0.72), pal["gorge"])
    C.pose(0.50 * bas * doux(v, 0.78, 1.0), pal.get("bas_f", pal["nag_ray"]))
    # --- vermicules du dos
    # (mesurés depuis la ligne du dos, d'un côté à l'autre : le dessin la traverse sans se refléter en miroir, le joueur a cette ligne sous les yeux)
    dx = cote * (np.interp(t, _TG, _ARC[:, -1]) - A) / STUD
    w = np.abs(fbm(sx * 17 + 3 * fbm(sx * 7, dx * 7 + 11, 4, 900), dx * 17 + 11, 2, 911) - 0.5)
    C.pose(pal["verm_f"] * (1 - doux(w, 0.022, 0.050)) * (1 - doux(v, -0.64, -0.46)) * doux(t, 1.5, 2.5), pal["verm"])
    # --- écailles au pochoir
    # (rangs comptés depuis la ligne du dos : ils s'y referment sur une rangée entière)
    dd = np.interp(t, _TG, _ARC[:, -1]) - A
    r, par, pl, ide = ecailles(S / PAS, dd / RANG + 40)
    dG = np.interp(t, _TG, np.gradient(_LON[:, 36], _TG))
    e = (t - F.T_OUIE - F.arc_ouie(b)) * dG            # mm derrière le bord de l'ouïe
    haut = doux(t, 17.2, 18.8)                        # au dos de la carcasse, face au joueur, les écailles passent par-dessus : vertes, sans argent
    zone = doux(e, 2.2, 6.5) * np.maximum(doux(v, -0.88, -0.66), haut) * (1 - doux(v, 0.62, 0.84)) * (1 - doux(t, 30.6, 31.3))
    alea = (np.sin(ide * 12.9898) * 43758.5453) % 1.0
    arg = mel(np.broadcast_to(pal["ec_a"][0], C.c.shape), pal["ec_a"][1], doux(r, 0.30, 0.75))
    ver = mel(np.broadcast_to(pal["ec_b"][0], C.c.shape), pal["ec_b"][1], doux(r, 0.30, 0.78))
    base = C.c.copy()
    c = mel(arg, ver, np.maximum(par, haut * (1 - doux(v, -0.86, -0.60)))) * (0.93 + 0.14 * alea + 0.16 * (par - 0.5) * haut * (1 - doux(v, -0.86, -0.60)))[:, None]
    c = mel(c, base, np.full(t.shape, 0.12))
    c = mel(c, c * pal["ec_haut"], 1 - doux(v, -0.85, -0.38))
    filet = doux(r, 0.84, 0.93)
    c = mel(c, pal["ec_filet"], pal["filet_f"] * filet)
    C.c = mel(C.c, c, zone)
    C.m = C.m + zone * (1 - filet) * np.where(par > 0.5, pal["ec_m"][0], pal["ec_m"][1])
    C.r = C.r + zone * (0.38 - C.r)
    pente = np.where(par > 0.5, 1.0, -1.0) * 0.20
    C.h += zone * (pente * (pl - 0.5) * PAS * (1 - doux(r, 0.80, 1.0)) + 0.18 * (1 - doux(r, 0.80, 0.98)))
    z = dict(dm=0.5 * np.interp(t, _TG, _ARC[:, -1] - _ARC[:, 0]), t=t, b=b, v=v, S=S, A=A, zone=zone, r=r, filet=filet, par=par, e=e, P=P, cote=cote, nom=nom)
    if pal["flanc"]:
        pal["flanc"](C, z)
    # --- tête : joue, croissant orange, creux noir de l'ouïe
    tete = (1 - doux(e, -0.3, 0.3)) * (nom["Corps_Poisson"] | nom["Machoire"])
    joue = tete * doux(v, -0.46, -0.14) * (1 - doux(v, 0.50, 0.80))
    C.pose(0.55 * joue, pal["joue"], pal["joue_m"], 0.40)
    C.pose(0.88 * tete * np.exp(-((e + 3.6) / 2.3) ** 2) * doux(v, -0.60, -0.28) * (1 - doux(v, 0.80, 0.98)), pal["croissant"], 0.0)
    creux = np.exp(-(np.maximum(e, 0) / 1.9) ** 2) * (e > -0.35) * (1 - doux(v, 0.90, 1.0)) * doux(v, -0.90, -0.70) * (t < 6)
    C.pose(0.92 * creux, pal["encre"], 0.0)
    pli = np.exp(-((e + 10.0) / 0.65) ** 2) * doux(v, -0.10, 0.06) * (1 - doux(v, 0.66, 0.84)) * tete
    C.pose(0.65 * pli, pal["pli"], 0.0)
    C.h -= 0.28 * pli
    # --- le trait noir qui suit les lèvres, et le coin de la bouche
    y, zz = P[:, 1], P[:, 2]
    q = np.clip((y + 172.5) / -25.0, 0, 1)
    dl = np.where(y < -174, np.minimum(np.abs(zz - F.z_haut(y)), np.abs(zz - F.z_bas(y))), np.hypot(y + 174, zz - 57.6))
    rl = 1.35 + 1.05 * q ** 0.8
    C.pose((1 - doux(dl, rl + 0.75, rl + 1.45)) * (y < -168.5) * (nom["Corps_Poisson"] | nom["Machoire"]), pal["encre"], 0.0)
    dn = np.hypot(y + 193.0, (zz - 70.6) * 1.15) + 9 * (nom["Corps_Poisson"] == 0)
    C.pose(1 - doux(dn, 0.95, 1.35), pal["encre"], 0.0)
    C.h -= 0.35 * (1 - doux(dn, 0.5, 1.5))
    # --- autour de l'oeil : filet noir, halo clair
    for s in (1, -1):
        c0 = F.oeil(s)[4]
        do = np.linalg.norm(P - np.array(c0, np.float32), axis=1) + 99 * (cote != s)
        C.pose(0.80 * np.exp(-((do - 9.3) / 1.25) ** 2), pal["cerne"], 0.0)
        C.pose(1 - doux(do, 7.9, 8.6), pal["encre"], 0.0)
    # --- le sourcil : un trait sombre, penché vers le museau : l'air têtu
    q = np.clip((y + 186.6) / 14.5, 0, 1)
    d = np.hypot(y + 186.6 - 14.5 * q, zz - (71.6 + 5.6 * q - 1.6 * q * (1 - q)))
    e_ = np.sin(PI * (0.10 + 0.84 * q))
    C.pose(0.88 * (1 - doux(d, 0.15 + 0.60 * e_, 0.55 + 1.10 * e_)) * nom["Corps_Poisson"] * (y < -168), pal["nuit"], 0.0)
    # --- points rouges cerclés de crème, au pinceau
    if pal["pt"] is not None:
        for s in (1, -1):
            for i, (pt, pb, pr) in enumerate(POINTS[s]):
                pr = pr * pal["pt_taille"]
                p, n = F.sur_peau(pt, pb, s)
                z_ = np.abs(P - p.astype(np.float32)).max(1) < pr * 2.2
                k = np.nonzero(z_)[0]
                if not len(k):
                    continue
                a = np.array((0, 1.0, 0)) - n * n[1]
                a /= np.linalg.norm(a)
                h = np.cross(n, a)
                d3 = P[k] - p
                ds, dh = d3 @ a, d3 @ h
                d = np.hypot(ds, dh)
                an = np.arctan2(dh, ds)
                rr = pr * (1 + 0.030 * np.sin(2 * an + i * 1.7) + 0.022 * np.sin(5 * an + i))
                D = Couche(k.shape)
                D.c, D.m, D.r, D.h = C.c[k], C.m[k], C.r[k], C.h[k]
                hal = 1 - doux(d, rr * 1.30 - 0.12, rr * 1.30 + 0.20)
                if pal["pt_halo"] is not None:
                    D.pose(1 - doux(d, rr * 1.44 - 0.1, rr * 1.44 + 0.35), pal["ec_filet"], 0.0)      # un filet sombre détache le rond crème des écailles claires
                    D.pose(hal, pal["pt_halo"], 0.0, pal["vernis"])
                D.h += (0.12 - D.h * 0.9) * hal
                t_ = 1 - doux(d, rr - 0.12, rr + 0.12)
                coup = bruit((ds * 60 + dh * 40) / STUD, (dh * 40 - ds * 60) * 2.2 / STUD, 20 + i)
                D.pose(t_, pal["pt"], pal["pt_m"], pal["vernis"])
                D.pose(0.55 * t_ * (1 - doux(np.hypot(ds + 0.30 * rr, dh - 0.25 * rr), 0.15 * rr, 0.75 * rr)), pal["pt_c"])
                D.h += t_ * (0.26 * np.sqrt(np.clip(1 - (d / (rr * 1.05)) ** 2, 0, 1)) + 0.10 + 0.05 * coup)
                C.c[k], C.m[k], C.r[k], C.h[k] = D.c, D.m, D.r, D.h
    # --- l'épaisseur du vernis : un filet de lumière doux le long du flanc
    lum = np.exp(-((b - 0.56 + 0.06 * np.sin(S / 11)) / 0.050) ** 2) * doux(t, 4.6, 5.4) * (1 - doux(t, 8.6, 9.8)) * doux(fbm(sx * 5, ax * 3, 2, 41), 0.34, 0.50)
    C.pose(0.34 * lum, pal["lum"])
    # --- craquelures d'âge sous le ventre
    f = cellules(sx * 34, ax * 34, 920)
    k = (1 - doux(f, 0.02, 0.07)) * np.exp(-((t - 8.2) / 1.1) ** 2) * doux(v, 0.50, 0.80)
    C.pose(0.40 * k, pal["craque"])
    C.h -= 0.07 * k
    # --- la queue : la nageoire orange du couteau
    q = np.nonzero(nom["Corps_Crosse"] & (t > T_QUEUE - 0.3))[0]
    if len(q):
        lg = _lit(_LON, np.full(len(q), float(F.NST)), th[q])
        reste = lg - _lit(_LON, t[q], th[q])
        tot = lg - _lit(_LON, np.full(len(q), T_QUEUE), th[q])
        u = A[q] / np.interp(t[q], _TG, _ARC[:, -1] - _ARC[:, 0]) + np.interp(t[q], _TG, -_ARC[:, 0] / (_ARC[:, -1] - _ARC[:, 0]))
        D = nageoire(u, np.clip(1 - reste / tot, 0, 1), np.maximum(reste, 0), 50.0, tot, pal, 11, 3, cote=0.55)
        C.c[q], C.m[q], C.r[q], C.h[q] = D.c, D.m, D.r, D.h
    # --- carcasse : un filet d'acier poli puis un trait noir bordent la fenêtre et les fentes : c'est une arme, pas un jouet
    fen = nom["Corps_Carcasse"]
    C.pose((1 - doux(X["bord"], 2.1, 2.5)) * fen, pal["encre"], 0.0, 0.42)
    g = acier(np.full(t.shape, 176.0) * (1 + 0.10 * brosse(sx, ax, 21)))
    k = (1 - doux(X["bord"], 1.15, 1.40)) * fen
    C.pose(k, g, 1.0, 0.36)
    C.h *= 1 - doux(k, 0, 1)
    C.h -= 0.10 * np.exp(-((X["bord"] - 1.75) / 0.45) ** 2) * fen
    # --- usure : la peinture partie jusqu'au laiton, au bout du museau et sur le dos de la crosse
    us = fbm(sx * 24, np.where(t > 24, dx, ax) * 30 + 5, 4, 930)          # au dos de la crosse : d'un bord à l'autre, sans miroir
    ar = (1 - doux(t, 0.10, 0.75)) * doux(us, 0.46, 0.60) * (nom["Corps_Poisson"] | nom["Machoire"])
    ar = np.maximum(ar, (1 - doux(X["bord"], 2.0, 3.6)) * doux(us, 0.66, 0.78) * fen * (X["bord"] > 2.3) * (t < 16))
    ar = np.maximum(ar, doux(-b, 0.955, 0.995) * doux(us, 0.50, 0.64) * (t > 26.5) * (t < 30.5))
    C.pose(doux(ar, 0.05, 0.35) - doux(ar, 0.45, 0.65), pal["sous"], 0.0)
    C.pose(doux(ar, 0.45, 0.65), pal["use"], 1.0, 0.42)
    C.h -= 0.12 * doux(ar, 0.25, 0.5)
    return C


def nageoire(u, v, dbord, la, lo, pal, rayons, graine, cote=0.45, crm=None):
    """la nageoire du couteau : racine verte, orange, côtes, trait noir, bord crème. dbord = mm jusqu'au bord peint"""
    u, v = np.clip(u, 0, 1), np.clip(v, 0, 1)
    C = Couche(u.shape, pal["nag"], 0.0, 0.42)
    n = fbm(u * 6, v * 6, 4, graine)
    C.pose(0.85 * (1 - doux(v, 0.05, 0.50)), pal["nag_b1"])
    C.pose(0.7 * (1 - doux(v, 0.0, 0.22)), pal["nag_b2"])
    ph = u * rayons + 0.06 * np.sin(v * 9 + u * 20)
    c = np.abs(ph - np.floor(ph) - 0.5) * 2            # 0 au milieu de la côte, 1 au creux
    ray = doux(c, 0.52, 0.92) * doux(v, 0.06, 0.26)
    C.pose(0.70 * ray, pal["nag_ray"])
    C.pose(0.30 * (1 - doux(c, 0.0, 0.4)) * doux(v, 0.30, 0.55), pal["nag_c"])
    cote_ = cote * (1 - c ** 2) * doux(v, 0.06, 0.3)
    lm = float(np.mean(lo))
    lc, ln = (crm or min(2.7, 0.15 * lm + 0.5)), min(1.8, 0.10 * lm + 0.5)
    d = dbord + 0.35 * (n - 0.5)
    C.h += cote_ * doux(d, lc + ln - 0.2, lc + ln + 1.5)
    if pal["nageoire"]:
        pal["nageoire"](C, dict(u=u, v=v, la=la / STUD, lo=lm / STUD))
    C.pose(1 - doux(d, lc + ln - 0.22, lc + ln + 0.22), pal["nag_trait"], 0.0)
    C.pose(1 - doux(d, lc - 0.18, lc + 0.18), pal["nag_bord"], 0.0)
    C.c *= (0.94 + 0.12 * n)[:, None]
    return C


def eventail(rayons, graine, la, lo, attaque=0.8, **kw):
    def f(X, pal):
        u, v = X["Q"][:, 0], X["Q"][:, 1]
        d = np.minimum((1 - v) * lo + 1.3 * doux(u, 0.50, 0.95), np.maximum(u, 0) * la * attaque + 1.1) if attaque > 0 else (1 - v) * lo
        return nageoire(u, v, d, la, lo, pal, rayons, graine, **kw)
    return f


def levre(X, pal):
    Q = X["Q"]
    C = Couche(Q[:, 0].shape, pal["levre"], 0.0, pal["vernis"])
    n = fbm(Q[:, 0] / 7, Q[:, 1] * 9, 3, 61)
    C.c *= (0.90 + 0.20 * n)[:, None]
    C.pose(0.42 * doux(X["N"][:, 2], 0.25, 0.95) * doux(n, 0.30, 0.60), pal["pt_c"])
    C.c *= (0.80 + 0.20 * doux(X["N"][:, 2], -0.9, 0.2))[:, None]
    C.h += 0.05 * n
    return C


def bouche(X, pal):
    n = fbm(X["P"][:, 1] / 4, X["P"][:, 0] / 4 + 9, 3, 90)
    C = Couche(n.shape, pal["bouche"], 0.0, 0.5)
    C.pose(0.85 * (1 - doux(X["P"][:, 1], -199.5, -193.0)), pal["ventre"])            # le bord de la gueule est crème, le fond rouge, puis noir
    C.pose(0.90 * doux(X["P"][:, 1], -184.0, -175.5), pal["encre"])
    C.c *= (0.85 + 0.3 * n)[:, None]
    return C


def oeil(X, pal):
    A, B = X["Q"][:, 0], X["Q"][:, 1]
    q, an = np.hypot(A, B), np.arctan2(B, A)
    aa = 0.014
    C = Couche(A.shape, pal["encre"], 0.0, 0.34)
    fib = 0.6 * bruit(an * 14 + 50, q * 3, 80) + 0.4 * bruit(an * 34 + 90, q * 5, 81)
    I = pal["iris"]
    iris = mel(np.broadcast_to(I[0], C.c.shape), I[1], doux(q + 0.25 * (fib - 0.5), 0.55, 0.92))
    iris = mel(iris, I[2], 0.6 * doux(fib, 0.60, 0.85) * (1 - doux(q, 0.75, 0.9)))
    C.pose(1 - doux(q, 0.90 - aa, 0.90 + aa), iris, 0.15, 0.34)
    pr = 0.50 + 0.13 * np.exp(-((np.abs(np.angle(np.exp(1j * (an - PI))))) / 0.42) ** 2)
    C.pose(1 - doux(q, pr + 0.035, pr + 0.075), I[3], 0.0)
    C.pose(1 - doux(q, pr - aa, pr + aa), rgb(10, 10, 12), 0.0, 0.34)
    for (a, b, r, f) in ((-0.26, 0.28, 0.165, 1.0), (0.24, -0.22, 0.075, 0.7)):
        C.pose(f * (1 - doux(np.hypot(A - a, B - b), r - 0.02, r + 0.02)), rgb(244, 246, 244), 0.0)
    return C


# ------------------------------------------------------------------ MÉTAUX
def _fini(C, X, g, r=0.39, arete=216, fond=True):
    """un acier : gris peint, arête claire, ombre dans les creux ; jamais noir pur"""
    a = np.exp(-(X["arete"] / 0.55) ** 2)
    g = g + (arete - g) * 0.85 * a
    g = g * (1 - 0.28 * np.exp(-(X["creux"] / 0.8) ** 2))
    C.c = acier(np.maximum(g, 60))
    C.r = np.where(a > 0.5, np.minimum(r, 0.35), r) if np.ndim(r) else r + (0.33 - r) * a
    C.m = metal_de(C.c)
    return C


def acier_grave(X, pal):
    """le canon et le barillet : les écailles de la lame, gravées"""
    P, bar = X["P"], X["nom"]["Barillet"]
    y, an = X["Q"][:, 0], X["Q"][:, 1]
    an = np.mod(an, 2 * PI)
    rangs = np.where(bar, 16, 6)
    pas = np.where(bar, 8.2, 9.6)
    dec = np.where(bar, -36.2, -226.0)
    r, par, pl, ide = ecailles((y - dec) / pas, an / (2 * PI) * rangs + 40)
    C = Couche(y.shape, 0, 1.0, 0.42)
    s = brosse(an * 0.7, y / STUD, 20)
    # reflets peints : sur le canon, une bande claire en haut à gauche ; sur le barillet, six bandes, une par chambre (le dessin se referme à chaque cran)
    gc = rampe(an / PI, [(0, 142), (0.12, 158), (0.24, 186), (0.34, 152), (0.52, 122), (0.80, 106), (1.0, 100), (1.25, 104), (1.55, 120), (1.80, 130), (2.0, 142)])
    gb = 138 + 22 * np.cos(6 * (an - 0.26)) + 8 * np.cos(12 * an)
    g = np.where(bar, gb, gc)
    bord = np.where(bar, 0, doux(y, -222, -227))
    ec = 1 - bord
    g = g * (1 + ec * rampe(r, [(0, -0.15), (0.35, -0.06), (0.66, 0.30), (0.78, 0.24), (1, 0)])) * (1 + 0.16 * s)
    sil = doux(r, 0.76, 0.86) * ec
    g = g + (GRAVE - g) * 0.92 * sil
    C = _fini(C, X, g, 0.42 + 0.07 * s)
    if pal["grave"] is not None:
        C.pose(0.92 * sil, pal["grave"])
    C.r += (0.50 - C.r) * 0.9 * sil
    if pal.get("voile") is not None:                     # le voile de couleur de la lame : plein près de la gueule et sur le barillet, il s'éteint vers la bouche du canon
        C.c = mel(C.c, C.c * pal["voile"], np.where(bar, 0.85, 1 - 0.85 * doux(-y, 203, 222)))
    C.h = 0.04 * s - 0.42 * sil + ec * (1 - doux(r, 0.70, 0.90)) * np.where(par > 0.5, 1, -1) * 0.07 * (pl - 0.5) * pas
    return C


def acier_poli(X, pal):
    """bande de visée, hausse, chien, détente, grue, joues du barillet, couronne : poli, avec ses reflets peints d'après l'orientation de la face"""
    P, N, nom = X["P"], X["N"], X["nom"]
    y, z = P[:, 1], P[:, 2]
    s = brosse(y / STUD * 1.2, (P[:, 0] * 1.3 + z) / STUD, 24)
    g = rampe(N[:, 2], [(-1, 108), (-0.35, 122), (-0.05, 138), (0.25, 154), (0.60, 180), (0.85, 190), (1, 176)])
    g = g + 16 * np.sin(y / 9.0 + z / 13.0) * (1 - np.abs(N[:, 2]))
    an = np.arctan2(P[:, 0], z - F.ZC)
    gb = np.where(np.abs(N[:, 1]) > 0.7, 150 + 14 * np.cos(6 * an), 172 + 20 * np.cos(6 * (an - 0.26)))
    g = np.where(nom["Barillet"], gb, g)
    ac = np.arctan2(P[:, 0], z - F.ZB)
    g = np.where(nom["Corps_Canon"], 166 + 40 * np.cos(ac - 0.75) + 12 * np.cos(3 * ac), g)
    g = np.where(nom["Corps_Carcasse"] & (N[:, 1] > 0.55), 122, g)                      # la face de la hausse tournée vers l'oeil reste sombre : le guidon s'y détache
    g = np.where(nom["Chien"] | nom["Detente"], g * 1.06, g)
    C = Couche(y.shape, 0, 1.0, 0.38)
    C = _fini(C, X, g * (1 + 0.12 * s), 0.38 + 0.05 * s)
    C.h = 0.02 * s
    # une rainure court de chaque côté de la bande de visée
    k = (nom["Corps_Poisson"] | (nom["Corps_Carcasse"] & (y < -20))) & (np.abs(N[:, 0]) > 0.8)
    rai = np.exp(-((z - 82.6) / 0.5) ** 2) * k
    C.pose(0.8 * rai, acier(np.full(y.shape, 72.0)), 1.0, 0.46)
    C.m = np.minimum(C.m, metal_de(C.c))
    C.c = C.c * pal["bavette_t"]
    return C


def acier_sombre(X, pal):
    C = Couche(X["ao"].shape, 0, 0.9, 0.5)
    s = brosse(X["P"][:, 1] / STUD, X["P"][:, 2] / STUD, 27)
    g = 104 * (1 + 0.15 * s) + 60 * np.exp(-(X["bord"] / 0.7) ** 2)
    C.c = acier(g)
    C.m = np.full(g.shape, 0.82, np.float32)
    return C


def crete(X, pal):
    """la petite caudale d'acier du chien : rayons gravés, bord poli"""
    u, v = np.clip(X["Q"][:, 0], 0, 1), np.clip(X["Q"][:, 1], 0, 1)
    C = Couche(u.shape, 0, 1.0, 0.38)
    c = np.abs((u * 6) % 1 - 0.5) * 2
    g = 128 + 56 * v + 26 * (1 - doux(c, 0, 0.6))
    ray = doux(c, 0.62, 0.90) * doux(v, 0.12, 0.30) * (1 - doux(v, 0.80, 0.88))
    g = g + (66 - g) * 0.92 * ray
    g = g + (214 - g) * doux(v, 0.86, 0.93)
    C = _fini(C, X, g, 0.37)
    C.h = 0.38 * (1 - c ** 2) * doux(v, 0.1, 0.3) * (1 - doux(v, 0.80, 0.90))
    return C


def _or(X, pal, n=None):
    P, N = X["P"], X["N"]
    n = fbm(P[:, 1] / 9, (P[:, 2] + P[:, 0]) / 9 + 30, 4, 55) if n is None else n
    C = Couche(n.shape, pal["laiton"], 1.0, 0.36)
    C.c = C.c * (0.94 + 0.12 * n)[:, None]
    C.pose(0.55 * (1 - doux(N[:, 2], -0.95, 0.15)), pal["laiton_f"])
    C.pose(0.75 * np.exp(-(X["arete"] / 0.5) ** 2), pal["laiton_v"], 1.0, 0.34)
    C.pose(0.8 * np.exp(-(X["creux"] / 0.6) ** 2), pal["laiton_f"], 0.9, 0.46)
    return C


def dore(X, pal):
    C = _or(X, pal)
    if pal.get("bande") is not None:                     # la bande du milieu du barillet peut avoir sa couleur à elle (le reste garde le métal du couteau)
        b = pal["bande"]
        k = X["nom"]["Barillet"] & (X["P"][:, 1] < -5)
        C.c[k] = _or(X, dict(pal, laiton=b, laiton_f=b * 0.66, laiton_v=np.minimum(b * 1.35, 1))).c[k]
    return C


def fil(X, pal):
    """ligature : des tours de fil d'or serrés, un peu de biais"""
    a, b = X["Q"][:, 0], X["Q"][:, 1]
    C = _or(X, pal)
    ph = a / 2.25 + 0.05 * np.sin(b / 6.0)
    c = np.abs(ph - np.floor(ph) - 0.5) * 2
    haut = np.sqrt(np.clip(1 - (c * 0.97) ** 2, 0, 1))
    C.pose(0.85 * (1 - doux(c, 0.15, 0.55)), pal["laiton_c"], 1.0, 0.35)
    C.pose(doux(c, 0.68, 0.94), pal["laiton_f"], 0.85, 0.48)
    C.pose(0.7 * doux(c, 0.86, 0.98), pal.get("fil_creux", rgb(70, 48, 22)), 0.7, 0.5)
    C.h += 0.95 * haut
    return C


def anneau(X, pal):
    """l'anneau du couteau : acier poli, bague intérieure de laiton, un sillon entre les deux"""
    a, k = X["Q"][:, 0], X["Q"][:, 1]
    C = Couche(a.shape, 0, 1.0, 0.36)
    s = brosse(a * 0.19, k * 0.06, 50, 3.0, 260)
    cs = np.cos(k)
    ec = np.sign(cs) * np.abs(cs) ** 0.62             # +1 dehors, -1 dans le trou
    da = (a - PI / 2 + PI) % (2 * PI) - PI            # 0 contre la carcasse, ±180 en bas, négatif = vers la bouche du canon... positif vers l'avant
    g = rampe(da, [(-PI, 184), (-2.55, 160), (-1.95, 130), (-1.35, 102), (-0.6, 92), (0.45, 92), (0.95, 100), (1.12, 146), (1.30, 148), (1.48, 104), (1.90, 116), (2.12, 200), (2.62, 216), (PI, 184)])
    haut = doux(np.abs(da), 1.55, 2.3)
    g = g * rampe(ec, [(-1, 0.72), (-0.45, 0.72), (-0.10, 0.92), (0.16, 1.06), (0.50, 1.0), (0.72, 0.74), (1, 0.80)])
    g = g + (226 - g) * (0.30 + 0.50 * haut) * np.exp(-((ec - 0.26) / 0.085) ** 2)
    C.c = acier(g * (1 + 0.10 * s)) * pal["anneau_t"]
    C.r = 0.36 + 0.05 * s
    C.m = metal_de(C.c)
    prof = (ec + 1) * (F.AN_EXT - F.AN_INT) / 2
    lai = 1 - doux(prof, 2.25, 2.42)
    sil = np.exp(-((prof - 2.65) / 0.24) ** 2)
    n = fbm(a * 2.3, k * 0.7, 4, 55)
    C.pose(lai, pal["bague"] * (0.96 + 0.10 * (n - 0.5))[:, None], 1.0, 0.36)
    C.pose(0.95 * sil, rgb(60, 54, 48), 0.6, 0.55)
    C.h -= 0.32 * sil
    return C


L_VIR = float(np.linalg.norm(F.peau(31.34, 1.6) - F.peau(30.72, 1.6)))


def virole(X, pal):
    a, b = X["Q"][:, 0], X["Q"][:, 1]
    d = (a / L_VIR - 0.5) * 2.5                        # +-0,4 = le bord de la gorge, comme sur le couteau
    C = _or(X, pal)
    g = 1 - doux(np.abs(d), 0.40, 0.46)
    C.pose(g, pal["laiton_f"], 0.85, 0.46)
    ph = b / 2.36 + d * 0.5
    c = np.abs(ph - np.floor(ph) - 0.5) * 2
    C.pose(g * (1 - doux(c, 0.35, 0.60)), pal["laiton_c"], 1.0, 0.36)
    C.h += 0.34 * g * (1 - doux(c, 0.3, 0.7))
    C.pose(np.exp(-((np.abs(d) - 0.47) / 0.05) ** 2), pal.get("fil_creux", rgb(70, 48, 22)), 0.7, 0.5)
    return C


def vis(X, pal):
    A, B = X["Q"][:, 0], X["Q"][:, 1]
    q = np.hypot(A, B)
    C = _or(X, pal)
    f = (1 - doux(np.abs(A), 0.55, 0.80)) * (1 - doux(q, 2.9, 3.3))
    C.pose(f, pal.get("fil_creux", rgb(60, 40, 20)), 0.6, 0.55)
    C.h -= 0.6 * f
    C.pose(0.5 * np.exp(-((q - 2.75) / 0.4) ** 2) * (1 - f), pal["laiton_v"], 1.0, 0.35)
    return C


def culot(X, pal):
    """le culot : laiton, et au centre un point rouge cerclé de crème, le même que sur le flanc"""
    P = X["P"]
    d = np.full(P.shape[0], 99.0)
    for i in range(6):
        a = math.radians(60 * i)
        d = np.minimum(d, np.hypot(P[:, 0] + math.sin(a) * F.OFF_CH, P[:, 2] - F.ZC - math.cos(a) * F.OFF_CH))
    C = _or(X, pal)
    f = P[:, 1] > F.CY1 + 0.9
    C.pose((1 - doux(d, 3.35, 3.65)) * f, pal["encre"], 0.0, 0.42)
    C.pose((1 - doux(d, 2.95, 3.15)) * f, pal["nag_bord"] if pal["pt_halo"] is None else pal["pt_halo"], 0.0, 0.40)
    C.pose((1 - doux(d, 2.15, 2.35)) * f, pal.get("culot", pal["pt"]), 0.0, 0.40)
    C.h += 0.18 * (1 - doux(d, 1.9, 2.4)) * f
    return C


def balle(X, pal):
    C = _or(X, pal)
    C.c = C.c * rgb(236, 190, 176)
    return C


def cache(X, pal):
    return Couche(X["ao"].shape, pal["dos"], 0.0, 0.55)


PEINTRES = {"PEAU": peau, "LEVRE": levre, "BOUCHE": bouche, "OEIL": oeil, "ACIER_G": acier_grave, "ACIER_P": acier_poli, "ACIER_S": acier_sombre, "OR": dore, "FIL": fil, "ANNEAU": anneau,
            "VIROLE": virole, "VIS": vis, "CULOT": culot, "BALLE": balle, "CACHE": cache, "CRETE": crete,
            "NAG_P": eventail(8, 4, 36.0, 31.0), "NAG_V": eventail(3, 5, 20.0, 9.5, attaque=0, crm=2.6, cote=0.3), "NAG_D": eventail(9, 7, 38.0, 9.4, attaque=0, crm=1.9, cote=0.5)}


def peindre(pal, dossier=ICI, prefixe="BigCatch", E=None, G=None, cartes=("Couleur", "Metal", "Rugosite", "Normale")):
    t0 = time.time()
    if E is None:
        G = Tr.charger(os.path.join(ICI, "_cache"))
        E = Tr.tramer(G)
        print("   trame %.1f s, atlas couvert à %.0f %%" % (time.time() - t0, 100 * E["couvre"]), flush=True)
    n = len(E["idx"])
    K, M, R, H = np.zeros((n, 3), np.float32), np.zeros(n, np.float32), np.full(n, 0.45, np.float32), np.zeros(n, np.float32)
    for i, nom in enumerate(G["matieres"]):
        z = np.nonzero(E["mat"] == i)[0]
        if not len(z):
            continue
        X = {k: E[k][z] for k in ("P", "N", "Q", "ao", "arete", "creux", "bord")}
        pc = E["piece"][z]
        X["nom"] = {p: pc == j for j, p in enumerate(G["pieces"])}
        C = PEINTRES[nom](X, pal)
        K[z], M[z], R[z], H[z] = C.c, C.m, C.r, C.h
    # --- l'ombre dans les creux : peinte, chaude sur le bois, bleue sur l'acier
    o = np.clip((E["ao"] - 0.12) / 0.80, 0, 1)
    o = 1 - (1 - o) ** 1.25
    om = 0.42 + 0.58 * o
    oe = E["mat"] == G["matieres"].index("OEIL")
    om = np.where(oe, 0.75 + 0.25 * o, om)
    K *= om[:, None] ** np.where(M[:, None] > 0.5, np.array((1.06, 1.0, 0.92)), np.array((0.94, 1.0, 1.05)))
    R = np.clip(R + 0.08 * (1 - o), 0.33, 1)
    # --- métal : plus sombre que 86, Roblox le rend noir pur. Dans les ombres, le métal baisse ; là où il reste plein, la couleur remonte
    k = K.max(1)
    M = np.minimum(M, 0.80 + 0.20 * doux(k, 86 / 255, 104 / 255))
    s = (M > 0.80) & (k < 86 / 255) & (k > 0)
    K[s] *= (86 / 255 / np.maximum(k[s], 1e-3))[:, None] ** 0.8
    pris = np.zeros(Tr.RES ** 2, bool)
    pris[E["idx"]] = True

    def carte(a):
        b = np.zeros((Tr.RES ** 2,) + a.shape[1:], np.float32)
        b[E["idx"]] = a
        return Tr.combler(b, pris, 5)
    for nom, a in (("Couleur", K), ("Metal", M), ("Rugosite", R)):
        if nom in cartes:
            Tr.ecrire(carte(a), os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
    if "Normale" in cartes:
        Tr.ecrire(carte(Tr.normales(E, H)), os.path.join(dossier, prefixe + "_Normale.png"))
    print("PEINT en %.1f s" % (time.time() - t0), flush=True)
    return E, G


if __name__ == "__main__":
    import palettes_sheriff_bigcatch as Pal
    a = [x for x in sys.argv[1:] if "=" not in x]
    d = next((x[8:] for x in sys.argv[1:] if x.startswith("dossier=")), ICI)
    peindre(Pal.palette(a[0] if a else None), d, a[0] if a else "BigCatch")
