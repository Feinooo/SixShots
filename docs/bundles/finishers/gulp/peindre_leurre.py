# -*- coding: utf-8 -*-
"""
SIX SHOTS, finisher GULP : LA PEINTURE du leurre géant (une seule image de 1024, sans cuisson) et de ses 4 couleurs à 10 Robux.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I -B peindre_leurre.py [base FireTiger Bobber Bluegill RainbowTrout | tout]
Écrit SB_Leurre.png (la base) et couleurs/SB_Leurre_<Nom>.png.
Mêmes pinceaux que le couteau : bruit, écailles au pochoir, points, rayures viennent de blender/couteaux/couleurs/BigCatch/peindre.py, les teintes de palettes.py.
Ce qui change : la tête est plus longue (30 % du corps), la bouche suit une courbe qui sourit, et comme il n'y a pas de carte de normales, le relief des
écailles, de l'ouïe et des lèvres est peint dans la couleur, éclairé d'en haut.
"""
import math
import os
import sys
sys.dont_write_bytecode = True
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
COUL = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "blender", "couteaux", "couleurs"))
sys.path[:0] = [ICI, os.path.join(COUL, "BigCatch"), COUL]
import peindre as K                                # (les pinceaux du couteau)
import palettes as Pal
import formes_leurre as Fo
from formes_leurre import doux
from peindre import rgb, mel, bruit, fbm, cellules, Couche

RES = 1024
F = Fo.L / 0.94                                    # 1 stud du couteau = F studs du géant
# ------------------------------------------------------------------ ATLAS : nom -> (x, y, largeur, hauteur) en pixels ; ligne 0 = bas
ILES = {
    "flanc": (4, 4, 936, 580),                     # a = du museau (0) à la queue (1), b = du ventre (0) au dos (1). Les deux flancs la partagent
    "laiton": (948, 4, 72, 580),                   # b = autour de la ligature, a = en travers
    "queue": (4, 592, 420, 250),                   # a = u, b = v
    "pectorale": (4, 850, 330, 168),
    "dorsale": (342, 850, 300, 120),
    "bouche": (432, 592, 236, 250),                # a = des lèvres (0) à la gorge (1), b = en travers (0,5 = le milieu)
    "oeil": (676, 592, 250, 250),                  # le pôle de la bille au milieu ; rayon 1 = 100 degrés
    "rotule": (934, 592, 86, 250),                 # le bois nu des articulations
    "vis": (650, 850, 120, 120),                   # la tête de l'axe de la mâchoire
}


def uv(nom, a, b):
    x, y, w, h = ILES[nom]
    return (x + 0.5 + np.clip(a, 0, 1) * (w - 1)) / RES, (y + 0.5 + np.clip(b, 0, 1) * (h - 1)) / RES


def plan(nom):
    x, y, w, h = ILES[nom]
    return np.meshgrid(np.arange(w) / (w - 1), np.arange(h) / (h - 1))


def relief(C, dx, dy, force, haut=0.85):
    """hauteur -> lumière peinte : d'en haut (b croissant), un peu de l'avant. dx, dy : taille d'un texel dans l'unité de la hauteur"""
    gy, gx = np.gradient(C.h.astype(np.float64), dy, dx)
    n = 1 / np.sqrt(1 + (force * gx) ** 2 + (force * gy) ** 2)
    l = np.clip((-force * gy * haut + force * gx * 0.25 + 1) * n, 0.35, 1.9)
    C.c = C.c * (0.45 + 0.55 * l)[..., None]


# points rouges : (s, b, rayon en studs du couteau) ; les mêmes que le flanc « A », sur la partie à écailles
POINTS = [(0.500, 0.16, 0.0225), (0.580, -0.06, 0.0250), (0.655, 0.30, 0.0215), (0.740, 0.02, 0.0225), (0.825, 0.24, 0.0170), (0.560, -0.46, 0.0185), (0.690, -0.42, 0.0170), (0.475, 0.50, 0.0165)]


def flanc(P):
    s, q = plan("flanc")
    th = Fo.th_de(q)
    y = s * Fo.L
    S, B = s * 0.94, q * Fo.H_PEAU / F             # en studs du couteau : les pinceaux sont réglés pour lui
    b = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** Fo.EXPO
    lv, ld = Fo.VENTRE(y) / F, Fo.DOS(y) / F
    larg = np.where(b > 0, lv, ld)
    C = Couche(s.shape, P["ventre"], 0.0, 0.4)
    g = 1
    n1, n2 = fbm(S * 7, B * 7, 4, g), fbm(S * 26, B * 26, 3, g + 5)
    v = b + 0.10 * (n1 - 0.5) + 0.05 * (n2 - 0.5)
    # --- le dégradé d'aérographe
    C.pose(1 - doux(v, 0.44, 0.74), P["argent"])
    C.pose(1 - doux(v, -0.20, 0.22), P["flanc_h"])
    C.pose(1 - doux(v, -0.62, -0.28), P["dos"])
    C.pose(1 - doux(v, -0.95, -0.66), P["nuit"])
    C.pose(P["gorge_f"] * 0.75 * doux(v, 0.42, 0.80) * np.exp(-((s - 0.44) / 0.075) ** 2), P["gorge"])
    C.pose(P["gorge_f"] * 0.55 * doux(v, 0.55, 0.90) * np.exp(-((s - 0.80) / 0.09) ** 2), P["gorge"])
    w = np.abs(fbm(S * 17 + 3 * fbm(S * 7, B * 7, 4, 900), B * 17, 2, 911) - 0.5)
    C.pose(P["verm_f"] * (1 - doux(w, 0.022, 0.050)) * (1 - doux(v, -0.42, -0.24)) * doux(s, 0.05, 0.12), P["verm"])
    # --- écailles
    r, par, pl, ide = K.ecailles(S, q, 0.066, 6.6)
    ouie = Fo.ouie(q) / Fo.L
    zone = doux(s, ouie + 0.012, ouie + 0.045) * doux(v, -0.74, -0.50) * (1 - doux(v, 0.62, 0.84)) * (1 - doux(s, 0.93, 0.97))
    alea = (np.sin(ide * 12.9898) * 43758.5453) % 1.0
    arg = mel(np.broadcast_to(P["ec_a"][0], C.c.shape), P["ec_a"][1], doux(r, 0.30, 0.75))
    ver = mel(np.broadcast_to(P["ec_b"][0], C.c.shape), P["ec_b"][1], doux(r, 0.30, 0.78))
    base = C.c.copy()
    c = mel(arg, ver, par) * (0.93 + 0.14 * alea)[..., None]
    c = mel(c, base, np.full(s.shape, 0.12))
    c = mel(c, c * P["ec_haut"], 1 - doux(v, -0.55, -0.05))
    filet = doux(r, 0.82, 0.92)
    c = mel(c, P["ec_filet"], P["filet_f"] * filet)
    C.c = mel(C.c, c, zone)
    C.h += zone * (np.where(par > 0.5, 1.0, -1.0) * 0.20 * (pl - 0.5) * 0.066 * (1 - doux(r, 0.80, 1.0)) + 0.0040 * (1 - doux(r, 0.62, 0.98)))
    if P["flanc"]:
        P["flanc"](C, dict(s=s, b=b, v=v, q=q, larg=larg, zone=zone, filet=filet, r=r, par=par, ouie=ouie, nom="corpsA", graine=g, S=S, B=B, L=0.94))
    # --- joue, croissant orange, ombre sous l'ouïe
    tete = 1 - doux(s, ouie - 0.003, ouie + 0.003)
    joue = tete * doux(v, -0.42, -0.10) * (1 - doux(v, 0.50, 0.80))
    C.pose(0.62 * joue, P["joue"])
    C.pose(0.88 * tete * np.exp(-((s - ouie + 0.030) / 0.018) ** 2) * doux(v, -0.55, -0.25) * (1 - doux(v, 0.80, 0.98)), P["croissant"])
    e = (s - ouie) * 0.94
    C.pose(0.92 * np.exp(-(np.maximum(e, 0) / 0.013) ** 2) * (e > -0.002) * (1 - doux(v, 0.94, 1.0)) * doux(v, -0.92, -0.72), P["encre"])
    C.h += 0.008 * doux(-e, -0.005, 0.006) * doux(v, -0.95, -0.6)
    e2 = (s - ouie + 0.088) * 0.94
    pli = np.exp(-(e2 / 0.0042) ** 2) * doux(v, 0.02, 0.16) * (1 - doux(v, 0.66, 0.84))
    C.pose(0.6 * pli, P["pli"])
    C.h -= 0.0026 * pli
    # --- LES LÈVRES : deux gros bourrelets rouges, un trait noir dehors, un trait noir au coin de la bouche
    X = Fo.peau(y, th, False)
    dz = np.abs(X[..., 2] - Fo.BOUCHE(y))
    bout = np.hypot(np.maximum(0.10 - y, 0), 0)    # (le bout du museau est tout rouge)
    yc = Fo.CHARNIERE[0]
    ouv = 1 - doux(y, yc - 0.16, yc + 0.02)
    ep = Fo.LEVRE * (0.80 + 0.28 * (1 - doux(y, 0.1, 1.0))) * (0.55 + 0.45 * ouv) + 2 * bout
    lev = (1 - doux(dz, ep - 0.012, ep + 0.012)) * (1 - doux(y, yc - 0.06, yc + 0.02))
    C.pose((1 - doux(dz, ep + 0.035, ep + 0.055)) * (1 - doux(y, yc + 0.02, yc + 0.08)), P["encre"])
    C.pose(lev, P["levre"])
    C.pose(0.75 * lev * np.exp(-((dz / ep - 0.58) / 0.16) ** 2) * (0.35 + 0.65 * (X[..., 2] > Fo.BOUCHE(y))), np.minimum(P["pt_c"] * 1.06, 1) if P["pt"] is not None else mel(P["levre"], rgb(255, 255, 255), np.float32(0.35)))
    C.pose(0.55 * lev * (1 - doux(dz, 0.0, 0.07)), P["levre"] * 0.30)
    C.h += lev * 0.030 * np.sqrt(np.clip(1 - (dz / ep - 0.5) ** 2 * 4, 0, 1)) * 0.35
    trait = (1 - doux(dz, 0.028, 0.050)) * doux(y, yc - 0.14, yc - 0.02) * (1 - doux(y, yc + 0.10, yc + 0.24))
    C.pose(trait, P["encre"])
    # --- narine
    dn = np.hypot(y - 0.72, X[..., 2] - 0.72)
    C.pose((1 - doux(dn, 0.060, 0.082)), P["encre"])
    # --- autour de l'oeil : cerne clair, orbite noire
    do = np.hypot(y - Fo.OEIL[0], (X[..., 2] - Fo.OEIL[1]) * 1.06)
    C.pose(0.85 * np.exp(-((do - 0.80) / 0.085) ** 2) * (1 - 0.6 * lev), P["cerne"])
    C.pose((1 - doux(do, 0.66, 0.70)) * (1 - 0.0 * lev), P["encre"])
    # --- points rouges cerclés de crème, au pinceau
    aa = 0.0010
    for i, (ps, pb, pr) in enumerate(POINTS):
        pr = pr * P["pt_taille"]
        ds, dl = (s - ps) * 0.94, (b - pb) * larg
        d = np.hypot(ds, dl)
        if P["pt"] is None:
            break
        an = np.arctan2(dl, ds)
        rr = pr * (1 + 0.030 * np.sin(2 * an + i * 1.7) + 0.022 * np.sin(5 * an + i))
        z = d < pr * 1.8
        hal = (1 - doux(d, rr * 1.30 - aa, rr * 1.30 + aa)) * z
        if P["pt_halo"] is not None:
            C.pose(hal, P["pt_halo"])
        C.h += (0.0012 - C.h * 0.9) * hal
        t = (1 - doux(d, rr - aa, rr + aa)) * z
        coup = bruit(ds * 60 + dl * 40, (dl * 40 - ds * 60) * 2.2, g + 20 + i)
        C.pose(t, P["pt"])
        C.pose(0.60 * t * (1 - doux(np.hypot(ds + 0.25 * rr, dl + 0.30 * rr), 0.15 * rr, 0.75 * rr)), P["pt_c"])
        C.h += t * (0.0026 * np.sqrt(np.clip(1 - (d / (rr * 1.05)) ** 2, 0, 1)) + 0.0010 + 0.0004 * coup)
    # --- craquelures d'âge au ventre ; usure jusqu'au laiton sur l'arête du dos
    f = cellules(S * 30, B * 30, 920)
    k = (1 - doux(f, 0.02, 0.07)) * np.exp(-((s - 0.62) / 0.13) ** 2) * doux(v, 0.56, 0.84)
    C.pose(0.40 * k, P["craque"])
    us = fbm(S * 24, B * 30, 4, 930)
    ar = doux(q, 0.955, 0.992) * doux(us, 0.50, 0.64) * doux(s, 0.10, 0.20)
    C.pose(doux(ar, 0.05, 0.35) - doux(ar, 0.45, 0.65), P["sous"])
    C.pose(doux(ar, 0.45, 0.65), P["use"])
    # --- le relief, puis l'épaisseur du vernis : un long trait de lumière en haut du flanc, comme sur un bois laqué
    relief(C, 0.94 / s.shape[1], Fo.H_PEAU / F / s.shape[0], 1.5)
    lum = np.exp(-((b + 0.40 + 0.05 * np.sin(s * 9)) / 0.055) ** 2) * doux(s, 0.44, 0.52) * (1 - doux(s, 0.84, 0.95)) * doux(fbm(S * 5, B * 3, 2, g + 40), 0.30, 0.50)
    C.pose(0.30 * lum, P["lum"])
    # --- l'ombre sous chaque ligature (la pièce de derrière passe dessous)
    for yy in (Fo.Y_JOINT, Fo.Y_QUEUE):
        C.c *= (1 - 0.45 * np.exp(-((y - yy) / 0.20) ** 2))[..., None]
    return C.c


def nageoire(P, nom, graine, rayons, la, lo):
    """la, lo : largeur du bord, longueur des rayons, en studs du géant"""
    u, v = plan(nom)
    C = Couche(u.shape, P["nag"])
    n = fbm(u * 6, v * 6, 4, graine)
    C.pose(0.80 * (1 - doux(v, 0.05, 0.50)), P["nag_b1"])
    C.pose(0.7 * (1 - doux(v, 0.0, 0.22)), P["nag_b2"])
    ph = u * rayons + 0.06 * np.sin(v * 9 + u * 20)
    c = np.abs(ph - np.floor(ph) - 0.5) * 2
    C.pose(0.75 * doux(c, 0.52, 0.92) * doux(v, 0.10, 0.30), P["nag_ray"])
    C.pose(0.40 * (1 - doux(c, 0.0, 0.45)) * doux(v, 0.35, 0.6), P["nag_c"])
    if P["nageoire"]:
        P["nageoire"](C, dict(u=u, v=v, la=la / F, lo=lo / F, nom=nom, graine=graine))
    C.h += 0.020 * (1 - c ** 2) * doux(v, 0.06, 0.3)
    d = (1 - v) * lo
    if nom != "queue":
        d = np.minimum(d, u * la * 0.8 + 0.07)
    else:
        d = np.minimum(d, np.minimum(u, 1 - u) * la * 0.55 + 0.035 + 0.5 * (1 - doux(v, 0.15, 0.45)))
    d = d + 0.02 * (n - 0.5)
    C.h *= doux(d, 0.30, 0.42)
    C.pose(1 - doux(d, 0.285, 0.305), P["nag_trait"])
    C.pose(1 - doux(d, 0.165, 0.185), P["nag_bord"])
    relief(C, la / u.shape[1], lo / u.shape[0], 1.2, 0.3)
    C.c *= (0.94 + 0.12 * n)[..., None]
    return C.c


def oeil(P):
    a, b = plan("oeil")
    A, B = (a * 2 - 1) * 100, (b * 2 - 1) * 100    # en degrés depuis le pôle
    q, an = np.hypot(A, B), np.arctan2(B, A)
    C = Couche(a.shape, mel(P["ventre"], rgb(255, 255, 255), np.float32(0.35)))
    fib = 0.6 * bruit(an * 14 + 50, q / 20, 80) + 0.4 * bruit(an * 34 + 90, q / 12, 81)
    iris = mel(np.broadcast_to(P["iris"][0], C.c.shape), P["iris"][1], doux(q / 52 + 0.25 * (fib - 0.5), 0.60, 0.98))
    iris = mel(iris, P["iris"][2], 0.6 * doux(fib, 0.60, 0.85) * (1 - doux(q / 52, 0.75, 0.9)))
    C.pose(1 - doux(q, 58.0, 59.6), P["encre"])
    C.pose(1 - doux(q, 51.0, 52.6), iris)
    C.pose(1 - doux(q, 31.0, 35.0), P["iris"][3])
    C.pose(1 - doux(q, 29.0, 30.6), rgb(10, 10, 12))
    for x, y, r, f in ((-13.5, 14.5, 9.0, 1.0), (12, -12, 4.2, 0.7)):        # (b croissant = vers le dos : le reflet est en haut, devant)
        C.pose(f * (1 - doux(np.hypot(A - x, B - y), r - 1.0, r + 1.0)), rgb(248, 250, 248))
    return C.c


def bouche(P):
    """laque rouge, plus sombre vers la gorge ; une gouttière crème au milieu ; lisse : du bois, pas de la chair"""
    a, b = plan("bouche")
    x = np.abs(b * 2 - 1)
    n = fbm(a * 8, b * 8, 3, 90)
    C = Couche(a.shape, mel(P["bouche"], P["levre"], np.float32(0.35)))
    C.pose(0.55 * doux(x, 0.55, 0.95), P["levre"])
    C.pose(0.80 * (1 - doux(x, 0.16, 0.30)) * doux(a, 0.08, 0.20) * (1 - doux(a, 0.55, 0.80)), P["ventre"])
    C.pose(1 - doux(a, 0.03, 0.07), P["levre"])
    C.c *= (0.94 + 0.12 * n)[..., None]
    C.pose(0.94 * doux(a, 0.62, 1.0), P["bouche"] * 0.16)
    return C.c


def laiton(P):
    """la ligature : neuf tours de fil d'or serrés"""
    a, b = plan("laiton")
    ph = a * 9
    c = np.abs(ph - np.floor(ph) - 0.5) * 2
    s = bruit(b * 60, a * 9, 60)
    C = Couche(a.shape, P["laiton"])
    C.pose(doux(c, 0.55, 0.95), P["laiton_f"])
    C.pose(0.55 * np.exp(-((ph - np.floor(ph) - 0.66) / 0.10) ** 2), P["laiton_v"])
    C.c *= (0.90 + 0.20 * s)[..., None]
    return C.c


def rotule(P):
    a, b = plan("rotule")
    n = fbm(a * 3, b * 9, 4, 33)
    C = Couche(a.shape, mel(P["nuit"], P["dos"], n))
    return C.c * 0.85


def vis(P):
    a, b = plan("vis")
    A, B = a * 2 - 1, b * 2 - 1
    q = np.hypot(A, B)
    C = Couche(a.shape, P["laiton"])
    C.pose(np.exp(-((q - 0.72) / 0.07) ** 2), P["laiton_v"])
    C.pose(doux(q, 0.84, 0.96), P["laiton_f"])
    t = np.abs(A * 0.82 + B * 0.57)
    C.pose((1 - doux(t, 0.10, 0.15)) * (1 - doux(q, 0.60, 0.66)), P["laiton_f"] * 0.55)
    return C.c


def peindre(nom):
    P = Pal.BASE if nom == "base" else Pal.COULEURS[nom]
    K.P = P
    T = np.zeros((RES, RES, 3), np.float32)
    T[:] = P["dos"]
    for ile, c in (("flanc", flanc(P)), ("queue", nageoire(P, "queue", 3, 11, 4.4, 1.75)), ("pectorale", nageoire(P, "pectorale", 4, 7, 2.3, 1.55)), ("dorsale", nageoire(P, "dorsale", 5, 8, 2.1, 0.90)),
                   ("oeil", oeil(P)), ("bouche", bouche(P)), ("laiton", laiton(P)), ("rotule", rotule(P)), ("vis", vis(P))):
        x, y, w, h = ILES[ile]
        assert x + w + 3 <= RES and y + h + 3 <= RES, ile
        m = 3                                      # (trois pixels de marge)
        T[y - m:y + h + m, x - m:x + w + m] = np.pad(c, ((m, m), (m, m), (0, 0)), "edge")
    import OpenImageIO as oiio
    f = os.path.join(ICI, "SB_Leurre.png") if nom == "base" else os.path.join(ICI, "couleurs", "SB_Leurre_%s.png" % nom)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    a = np.ascontiguousarray(np.clip(T, 0, 1)[::-1].astype(np.float32))
    b = oiio.ImageBuf(oiio.ImageSpec(RES, RES, 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    if not b.write(f):
        raise RuntimeError(b.geterror())
    print("PEINT", f, flush=True)


if __name__ == "__main__":
    l = sys.argv[1:] or ["base"]
    for n in (["base"] + list(Pal.COULEURS) if l == ["tout"] else l):
        peindre(n)
