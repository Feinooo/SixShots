# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA (id « Andromeda ») : LA PEINTURE. Écrit les 5 cartes 2048 (numpy + OpenImageIO), en une à deux minutes.
Lancer seul : "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B peindre_andromeda_sheriff.py [Couleur] [dossier]

On relit _cache/ (cuire_andromeda_sheriff.py) : chaque texel connaît sa place, sa normale, sa matière, son ombre et ses arêtes ; tout est peint EN VOLUME.
La palette est un dictionnaire : peindre(palette=..., prefixe=...) refait tout dans une autre couleur. Le ciel : ciel_andromeda.py.
"""
import os, sys, math, time, importlib.util
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_andromeda as F
import ciel_andromeda as Ci
from formes_andromeda import STUD
from ciel_andromeda import rgb, doux, fbm, bruit
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
_s = importlib.util.spec_from_file_location("peindre_couteau", os.path.join(BL, "couteaux", "lasttrain", "peindre_lasttrain.py"))
sys.path.insert(0, os.path.join(BL, "couteaux", "lasttrain"))
Pc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Pc)
Couche, bande = Pc.Couche, Pc.bande
RES = 2048
CIEL, GALAXIE, OR, ACIER, POLI, PLANETE, SUIE, LAITON, PLOMB, MANCHE = range(10)

BASE = dict(Ci.CIEL,
    laque=rgb(30, 33, 58), laque_2=rgb(24, 28, 66), laque_u=rgb(88, 96, 144), laque_s=rgb(12, 13, 26), laque_r=0.50,
    manche=rgb(14, 17, 44), manche_2=rgb(24, 29, 76),
    gold=rgb(212, 162, 74), gold_c=rgb(244, 206, 128), gold_s=rgb(112, 68, 26), gold_t=rgb(184, 128, 56),
    acier=rgb(164, 169, 178), acier_c=rgb(184, 189, 197), acier_s=rgb(84, 86, 98), fil=rgb(224, 227, 232), vif=rgb(232, 235, 240),
    laiton=rgb(206, 158, 74), plomb=rgb(150, 118, 92), suie=rgb(24, 24, 32), mire=rgb(232, 240, 250),
    geante=(rgb(244, 214, 170), rgb(222, 132, 92), rgb(150, 66, 84), rgb(250, 238, 214), rgb(92, 46, 92)), planetes=None)


def vol(P, f, n=4, g=0):
    """bruit en volume, P en mm, fréquence en cases par stud"""
    return Pc.vol(P / STUD, f, n, g)


def usure(P, ao, ar, g, seuil=0.35):
    n = vol(P, 34, 3, g)
    return np.clip(ar * doux(ao, 0.45, 0.75) * (0.62 + 0.7 * doux(n, seuil, seuil + 0.25)), 0, 1)


# ------------------------------------------------------------------ LE CIEL DU CROISSANT
S_NOYAU, A_GAL, B_GAL = 68.0, 38.0, 12.2           # place du noyau le long de la lame ; demi-axes de la galaxie inclinée


def ciel_croissant(s, m, t, p, aa):
    """s : mm le long de la lame ; m : mm depuis le milieu de la fenêtre (+ = vers le fil). La galaxie au plus large, puis ses bras se déroulent en voie lactée jusqu'à la pointe"""
    ds = s - S_NOYAU
    a = math.radians(5.0)
    x, y = ds * math.cos(a) + m * math.sin(a), -ds * math.sin(a) + m * math.cos(a)
    bord = np.clip(1.15 - 0.45 * doux(np.abs(ds), 30, 75), 0, 1)
    c, e = Ci.galaxie(x / A_GAL, -y / B_GAL, B_GAL, p, g=1, tour=2.6, aa=aa, bord=bord, xy=(s, m), ech_et=1.25)
    k = doux(ds, 18, 40) + doux(-ds, 20, 40)                                         # vers la pointe, vers le talon
    i = np.nonzero(k > 0.001)[0]
    if len(i):
        d = ds[i]
        milieu = np.where(d > 0, 1.6 * np.sin(d / 11.0) - 0.4, -2.4 + 1.8 * np.sin(d / 9.0))
        c2, e2 = Ci.ciel_seul(s[i], m[i], 13.0, p, 8, aa[i], 0.9, 1.3, voie=(m[i] - milieu) / np.where(d > 0, 4.2, 4.8), force=1.1, rose=np.where(d > 0, 0.75, 0.40))
        q = k[i][:, None]
        c[i] += (c2 - c[i]) * q
        e[i] += (e2 - e[i]) * q
    # quelques étoiles de première grandeur, à quatre branches : la signature du plat du couteau
    loin = lambda a_, b_: np.hypot(a_ - S_NOYAU, 1.3 * b_) > 11.5
    g_, t_ = Ci.etoiles(s, m, 10.5, 0.42, 0.66, 0.62, 77, aa, 6.5, garde=loin)
    co = np.where((t_ > 0.7)[:, None], p["etoile_2"], p["etoile"])
    c = c + (co - c) * g_[:, None]
    e = np.maximum(e, co * g_[:, None])
    return c.astype(np.float32), e.astype(np.float32)


# ------------------------------------------------------------------ OR INCRUSTÉ : constellations et filets
def d_segments(U, V, L):
    """distance au plus proche des segments L = [((u0, v0), (u1, v1)), ...]"""
    d = np.full(len(U), 99.0, np.float32)
    for (a0, b0), (a1, b1) in L:
        e, f = a1 - a0, b1 - b0
        t = np.clip(((U - a0) * e + (V - b0) * f) / (e * e + f * f + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(U - a0 - t * e, V - b0 - t * f))
    return d


def incruster(C, k, p, h=0.12):
    """k = part d'or (0..1) : le métal, son creux sombre autour"""
    k = np.clip(k, 0, 1)
    C.pose(k, p["gold"], 1.0, 0.34)
    C.h += h * k


def constellation(C, U, V, ou, pts, liens, p, aa, trait=0.42, ech=1.0):
    """pts : [(u, v, r)], liens : [(i, j)] ; les points sont des clous d'or bombés"""
    i = np.nonzero(ou)[0]
    if not len(i):
        return
    u, v, a = U[i], V[i], aa[i]
    d = d_segments(u, v, [(pts[x][:2], pts[y][:2]) for x, y in liens]) if liens else np.full(len(i), 99.0, np.float32)
    q = np.full(len(i), 99.0, np.float32)
    dome = np.zeros(len(i), np.float32)
    for x, y, r in pts:
        e = np.hypot(u - x, v - y)
        q = np.minimum(q, e - r * ech)
        dome = np.maximum(dome, np.sqrt(np.clip(1 - (e / (r * ech)) ** 2, 0, 1)) * r)
    plein = np.zeros(len(C.m), np.float32)
    fonce = np.zeros(len(C.m), np.float32)
    creux = np.minimum(d - trait, q)
    fonce[i] = 1 - doux(creux, 0.0, 0.75)
    plein[i] = np.maximum(1 - doux(d, trait - a, trait + a), 1 - doux(q, -a, a))
    C.pose(0.75 * fonce, p["laque_s"])
    incruster(C, plein, p)
    b = np.zeros(len(C.m), np.float32)
    b[i] = dome
    C.h += 0.55 * b
    c = np.zeros(len(C.m), np.float32)
    c[i] = (1 - doux(q, -0.55 * max(r for _, _, r in pts) * ech, 0)) * (q < 0)
    C.pose(0.55 * c, p["gold_c"], 1.0, 0.33)


# Cassiopée, sur la platine ; Andromède : deux chaînes qui partent du même astre
W_ = [(-18.2, 9.6, 1.0), (-14.0, 16.6, 1.25), (-2.2, 9.4, 1.1), (2.4, 16.8, 0.95), (6.6, 10.6, 0.8)]
W_L = [(0, 1), (1, 5), (5, 2), (2, 3), (3, 4)]


def p_ciel(P, N, ao, ar, aa, z_, p):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    C = Couche(len(P), p["laque"], 0.0, p["laque_r"])
    pl = z_["pl"]
    g1 = fbm(y / 19 + x / 23, z / 17 - x / 31, 4, 11)
    C.c = p["laque"] + (p["laque_2"] - p["laque"]) * doux(g1, 0.38, 0.66)[:, None]
    C.r += 0.06 * (g1 - 0.5)
    # un voile de Voie lactée, très discret, et quelques étoiles fines : de la laque profonde, pas un fond d'écran
    U, V = y - x, z - 0.9 * x                                              # développé : ni le dos ni le dessus n'étirent les étoiles
    b = np.exp(-((V - 44 - 0.55 * (U - 20) + 16 * (g1 - 0.5)) / 15) ** 2)
    C.pose(0.20 * b * doux(g1, 0.3, 0.7), p["bras_1"])
    e1, t1 = Ci.etoiles(U, V, 2.3, 0.10, 0.17, 0.34, 21, aa)
    e2, t2 = Ci.etoiles(U, V, 6.5, 0.22, 0.36, 0.36, 22, aa)
    e = np.maximum(0.55 * e1, 0.9 * e2) * (ar < 0.5) * doux(ao, 0.35, 0.7)
    C.pose(e, np.where(((t1 + t2) % 1 > 0.6)[:, None], p["etoile_2"], p["etoile"]))
    C.e3 = (C.c * (0.9 * e)[:, None]).astype(np.float32)
    C.pose(0.72 * (1 - doux(ao, 0.15, 0.66)), p["laque_s"], 0.0, 0.6)
    C.pose(0.72 * usure(P, ao, ar, 80, 0.25), p["laque_u"], 0.0, 0.42)
    flanc = N[:, 0] * np.sign(P[:, 0]) > 0.80
    # --- filet d'or le long de la fenêtre du barillet
    d = d_segments(y, z, [((10.0, 23.4), (-43.0, 23.4)), ((-48.6, 24.5), (-48.6, 69.3)), ((-48.6, 69.3), (11.6, 69.3))])
    k = bande(d, 1.75, 2.75, aa) * flanc * pl("cadre") * (z > 20) * 1.0
    incruster(C, k, p)
    # --- la platine : Cassiopée
    pla = pl("platine") & flanc
    ax = (F.AXE_DETENTE[1], F.AXE_DETENTE[2], 2.9)
    constellation(C, y, z, pla, W_ + [ax], W_L, p, aa, 0.40)
    # --- le dos : un filet autour de la fente, et les deux chaînes d'Andromède de part et d'autre
    ar_ = pl("arriere")
    if ar_.any():
        arr = ar_ & (N[:, 1] > 0.10)
        kf = bande(x, 4.5, 5.5, aa) * (z > 33) * (z < 72) * (N[:, 1] > 0.15)
        dz = np.hypot(np.maximum(x - 0, 0), np.maximum(34.0 - z, 0))
        bas = bande(np.where(z < 34, np.hypot(x, z - 34.0 * 1.0), 99), 4.5, 5.5, aa)
        incruster(C, np.maximum(kf, bas) * arr, p)
        # coordonnée développée autour du galet : arc depuis le milieu du dos
        s = np.hypot(x, np.maximum(0, F_dos(z) - y) * 0.9)
        constellation(C, s, z, ar_ & (z < 32) & (N[:, 1] > -0.35), CHAINE, CHAINE_L, p, aa, 0.40)
    # --- la bande et la hausse
    C.pose(bande(z, 0, 0, aa) * 0, p["gold"])
    bd = pl("bande")
    if bd.any():
        zb = np.interp(-y, [-b_[0] for b_ in F.BANDE], [b_[3] for b_ in F.BANDE])
        incruster(C, bande(zb - z, 2.1, 2.9, aa) * bd, p)
    ha = pl("hausse", "hausse_b", "hausse_chant")
    r = np.hypot(P[:, 0], z - 89.0)
    incruster(C, bande(r, 6.0, 7.2, aa) * ha * (z < 88.9), p)
    # --- l'arrière du barillet : une collerette d'or autour de chaque chambre
    ba = pl("bar_ar")
    if ba.any():
        q = np.full(len(P), 99.0, np.float32)
        for i in range(6):
            a = math.radians(60 * i)
            q = np.minimum(q, np.hypot(P[:, 0] - F.R_CERCLE * math.sin(a), z - F.CENTRE[2] - F.R_CERCLE * math.cos(a)))
        incruster(C, np.maximum(bande(q, 5.6, 6.5, aa), doux(np.hypot(P[:, 0], z - F.CENTRE[2]), 20.0, 20.4)) * ba, p)
    # --- les gorges du barillet : un éclat de Voie lactée dans chacune
    go = pl("barillet")
    i = np.nonzero(go)[0]
    if len(i):
        an = np.degrees(np.arctan2(P[i, 0], z[i] - F.CENTRE[2]))
        k_ = np.round((an - 30) / 60)
        da = (an - 30 - 60 * k_) * math.pi / 180 * F.R_BAR
        c, l = Ci.ciel_seul(y[i] + 40 * k_, da, 9.0, p, 3, aa[i], 1.3, 0.9, voie=(da - 0.10 * (y[i] + 20)) / 3.3)
        f = (0.45 + 0.55 * doux(ao[i], 0.15, 0.6))[:, None]
        C.c[i], C.e3[i] = c * f, l * f
        C.r[i] = 0.40
    return C


def F_dos(z):
    D = np.array(F.DOS_)
    return np.interp(z, D[:, 0], D[:, 1]).astype(np.float32)


# la Grande Ourse : le manche longe la fente du chien, la casserole est en bas
CHAINE = [(7.6, 30.0, 1.0), (9.6, 25.2, 1.1), (10.9, 20.2, 1.2), (11.4, 15.0, 0.95), (9.2, 8.6, 1.15), (15.6, 6.8, 1.15), (18.2, 13.6, 1.35)]
CHAINE_L = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]


def p_galaxie(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["fond"], 0.0, 0.38)
    C.e3 = np.zeros((len(P), 3), np.float32)
    pc = z_["piece"]
    i = np.nonzero(pc == "Galaxie_G")[0]
    if len(i):
        c0 = np.array(z_["med_c"])
        n = F.N_MED
        v = np.array([0, 0, 1.0]) - n * n[2]
        v /= np.linalg.norm(v)
        u = np.cross(v, n)
        q = P[i] - c0
        R = 0.94 * F.R_MED
        C.c[i], C.e3[i] = Ci.galaxie((q @ u) / R, (q @ v) / R, R, p, 0, aa=aa[i])
        C.r[i] = 0.36
    i = np.nonzero(pc == "Corps_Croissant")[0]
    if len(i):
        t, m, w, s = F.coord_croissant(P[i, 1], P[i, 2])
        c, k, _ = F.fenetre(t, w)
        C.c[i], C.e3[i] = ciel_croissant(s, m - c, t, p, aa[i])
        o = (0.55 + 0.45 * doux(ao[i], 0.2, 0.7))[:, None]
        C.c[i] *= o
        C.e3[i] *= o
    return C


def p_manche(P, N, ao, ar, aa, z_, p):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    A = np.array([c[:2] for c in F.CROSSE])
    d = np.diff(A, axis=0)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))])
    i = np.clip(np.searchsorted(-A[:, 1], -z) - 1, 0, len(d) - 1)
    e = d / np.linalg.norm(d, axis=1, keepdims=True)
    q = np.stack([y, z], 1) - A[i]
    t = (L[i] + np.sum(q * e[i], 1)).astype(np.float32)                    # le long du manche
    w = (q[:, 0] * -e[i][:, 1] + q[:, 1] * e[i][:, 0]).astype(np.float32)  # en travers : + = vers le dos
    lx = (np.interp(L[i] + np.sum(q * e[i], 1), L, [c[4] for c in F.CROSSE]) - x).clip(0, None).astype(np.float32)
    dev = np.sign(w) * (np.abs(w) + lx)                                    # développé : le flanc, puis le tour par le dos ou par le devant
    C = Couche(len(P), p["manche"], 0.0, 0.50)
    g1, g2 = vol(P, 60, 3, 50), vol(P, 5, 4, 60)
    C.c *= (0.94 + 0.20 * g1)[:, None]
    C.pose(0.60 * doux(g2, 0.44, 0.70), p["brume"])                                   # une brume de ciel, à peine
    C.r += 0.05 * (g1 - 0.5)
    # les orbites gravées, centrées sur l'anneau d'or : le même dessin que sur le manche du couteau
    r = np.hypot(y - F.ANNEAU_C[0], z - F.ANNEAU_C[1])
    f = (r - 25.0) / 4.1
    k = np.round(f)
    l = np.abs(f - k) * 4.1
    fort = np.where(k % 2 == 0, 1.0, 0.55) * doux(np.abs(N[:, 0]), 0.20, 0.45)
    C.pose(0.95 * (1 - doux(l, 0.16, 0.16 + 0.22 + aa)) * fort, p["grave_2"], 0.25, 0.42)
    C.h -= 0.16 * (1 - doux(l, 0.10, 0.45)) * fort
    e1, _ = Ci.etoiles(t, dev, 3.4, 0.12, 0.22, 0.34, 31, aa)                        # des étoiles rares, petites
    C.pose(0.85 * e1, p["etoile"])
    C.e3 = (C.c * (0.9 * e1)[:, None]).astype(np.float32)
    o = 1 - doux(ao, 0.15, 0.66)
    C.pose(0.6 * o, p["laque_s"], 0.0, 0.6)
    C.pose(0.55 * usure(P, ao, ar, 81, 0.3), p["laque_u"], 0.0, 0.44)
    C.e3 *= (1 - 0.8 * o)[:, None]
    fl = N[:, 0] * np.sign(P[:, 0]) > 0.45
    constellation(C, t, w, fl, ANDRO, ANDRO_L, p, aa, 0.48)
    return C


# Andromède, le long du manche : (le long, en travers, rayon)
ANDRO = [(22.0, -2.5, 1.9), (36.0, -1.0, 1.15), (48.5, -4.0, 1.7), (68.0, -3.4, 1.8), (33.0, 5.6, 1.0), (44.0, 7.4, 1.15), (56.5, 6.0, 1.0), (79.0, -0.5, 1.0), (50.0, 2.0, 0.85)]
ANDRO_L = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (2, 8), (8, 6), (3, 7)]


def p_or(P, N, ao, ar, aa, z_, p):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    C = Couche(len(P), p["gold"], 1.0, 0.34)
    pl = z_["pl"]
    g1, g2 = vol(P, 120, 3, 90), vol(P, 14, 4, 95)
    C.c *= (0.91 + 0.12 * g2 + 0.05 * g1)[:, None]
    C.r = 0.335 + 0.06 * g2
    C.h = (0.00015 * g1 + 0.0003 * vol(P, 40, 3, 97)) * STUD
    C.pose(0.82 * (1 - doux(ao, 0.18, 0.66)), p["gold_s"], 1.0, 0.52)
    C.pose(0.26 * doux(g2, 0.52, 0.70), p["gold_t"], 1.0, 0.42)
    C.pose(0.80 * usure(P, ao, ar, 99, 0.2), p["gold_c"], 1.0, 0.33)
    # --- graduations : ces anneaux sont des instruments d'astronome
    def grad(c, n, r, r0, r1, pas, long_):
        n = np.array(n, float)
        v = np.array([0, 0, 1.0]) - n * n[2]
        v /= np.linalg.norm(v)
        u = np.cross(v, n)
        q = P - np.array(c)
        a = np.degrees(np.arctan2(q @ v, q @ u))
        rr = np.hypot(q @ u, q @ v)
        k = np.round(a / pas)
        da = np.abs(a - k * pas) * math.pi / 180 * r
        gros = (k.astype(int) % long_ == 0)
        re = np.where(gros, r0, r0 + 0.45 * (r1 - r0))
        return (1 - doux(da, np.where(gros, 0.26, 0.16), np.where(gros, 0.26, 0.16) + 2 * aa)) * (rr > re) * (rr < r1)
    g = np.zeros(len(P), np.float32)
    sm = pl("serti_m_face")
    if sm.any():
        g = np.maximum(g, grad(z_["med_c"], F.N_MED, 12.7, 11.9, 13.3, 10, 3) * sm)
    a2 = pl("anneau_2_face")
    if a2.any():
        g = np.maximum(g, grad(F.GYRO, F.N_2, 16.1, 15.1, 16.95, 7.5, 4) * a2)
    a1 = pl("anneau_1_face")
    if a1.any():                                                                     # l'anneau de la planète : des sillons, comme ceux de Saturne
        r = np.linalg.norm(P - np.array(F.GYRO), axis=1)
        b = fbm(r * 2.1, r * 0 + 3.3, 3, 140)
        C.pose(a1 * 0.75 * doux(b, 0.45, 0.62), p["gold_c"], 1.0, 0.34)
        C.pose(a1 * 0.85 * np.maximum(bande(r, 12.35, 12.80, aa), 0.7 * bande(r, 11.30, 11.52, aa)), p["gold_s"], 0.9, 0.5)
    ak = pl("anneau_k_face")
    if ak.any():
        cy, cz = F.ANNEAU_C
        r = np.hypot(y - cy, z - cz)
        g = np.maximum(g, np.maximum(bande(r, 12.6, 13.1, aa), bande(r, 15.2, 15.6, aa)) * ak * 0.9)
        g = np.maximum(g, grad((0, cy, cz), (1, 0, 0), 14.2, 13.3, 15.0, 15, 3) * ak)
    for nom, ys in (("tube_tour", (-56.9, -147.1, -148.5, -224.6, -226.6)),):
        t = pl(nom)
        for k in ys:
            g = np.maximum(g, (1 - doux(np.abs(y - k), 0.16, 0.40)) * t)
    C.pose(0.78 * g, p["gold_s"], 0.95, 0.5)
    C.h -= 0.22 * g
    vi = pl("vis_29_face", "vis_20_face")                                            # la fente des vis
    if vi.any():
        for c, r in ((F.AXE_DETENTE[1:], 2.9), ((-50.8, 60.5), 2.0), ((-50.8, 30.0), 2.0)):
            u, v = y - c[0], z - c[1]
            k = (1 - doux(np.abs(0.8 * u + 0.6 * v), 0.30, 0.30 + 2 * aa)) * (np.hypot(u, v) < 0.80 * r) * vi
            C.pose(0.9 * k, p["gold_s"] * 0.6, 0.8, 0.6)
            C.h -= 0.5 * k
    C.e3 = np.zeros((len(P), 3), np.float32)
    return C


def acier_use(C, P, ao, ar, p, g, f=1.0):
    t = doux(vol(P, 11, 4, g + 60), 0.46, 0.68)
    C.pose(0.26 * t * f, p["acier_s"] * 1.25, 1.0, 0.48)
    gr = doux(vol(P, 75, 2, g + 70), 0.66, 0.74) * doux(vol(P, 8, 2, g + 75), 0.50, 0.64)
    C.pose(0.10 * gr * f, p["acier_s"], 1.0, 0.50)
    C.pose(0.84 * (1 - doux(ao, 0.20, 0.72)), p["acier_s"] * 0.92, 0.95, 0.54)
    C.pose(0.75 * usure(P, ao, ar, g, 0.25) ** 1.6, p["vif"], 1.0, 0.33)


def p_acier(P, N, ao, ar, aa, z_, p):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    C = Couche(len(P), p["acier"], 1.0, 0.39)
    pl, pc = z_["pl"], z_["piece"]
    s = 0.55 * bruit(y * 0.10, z * 6 + x * 3.7, 127) + 0.45 * bruit(y * 0.28, z * 11 + x * 7, 128) - 0.5      # brossé dans la longueur
    k = pc == "Barillet"
    an = np.arctan2(z - F.CENTRE[2], x)
    s = np.where(k, 0.6 * bruit(y * 8, an * 2.4, 122) + 0.4 * bruit(y * 3, an * 5, 126) - 0.5, s)
    lame = pl("croissant")
    i = np.nonzero(lame)[0]
    if len(i):
        t, n, w, l = F.coord_croissant(y[i], z[i])
        s[i] = 0.40 * bruit(l * 0.05, n * 9, 131) + 0.60 * bruit(l * 0.16, n * 22, 132) - 0.5                 # brossé le long de la courbe
        v = n / w
        b = doux(v, 0.64, 0.97)
        C.c[i] = p["acier"] * 0.97 + (p["fil"] - p["acier"] * 0.97) * (0.85 * b)[:, None]                         # le biseau s'éclaircit jusqu'au fil
        m = np.zeros(len(P), np.float32)
        m[i] = (1 - doux(w - n, 1.9, 1.9 + 2 * aa[i])) * 0.0 + bande(w - n, 1.8, 2.3, aa[i])
        vf = np.zeros(len(P), np.float32)
        vf[i] = 1 - doux(w - n, 1.7 - aa[i], 1.7 + aa[i])
        C.pose(0.90 * vf, p["vif"], 1.0, 0.33)                                                                 # le fil, poli, clair sous tous les ciels
        C.pose(0.55 * m, p["acier_s"] * 1.1, 1.0, 0.46)                                                       # le trait net avant le fil
    C.c *= (1 + np.where(lame, 0.13, 0.22) * s + 0.08 * (vol(P, 22, 3, 123) - 0.5))[:, None]
    C.r += 0.09 * s
    C.h += 0.0003 * STUD * s
    acier_use(C, P, ao, ar, p, 125, np.where(lame, 0.45, 1.0))
    # gorges tournées du canon et du barillet
    g = np.zeros(len(P), np.float32)
    tu = pl("tube_tour")
    for q in (-63.6, -64.8, -142.6, -144.0, -151.6, -153.0, -219.0, -220.4):
        g = np.maximum(g, (1 - doux(np.abs(y - q), 0.14, 0.36)) * tu)
    ba = pl("barillet")
    for q in (F.CY[0] - 7.2, F.CY[1] + 2.4):
        g = np.maximum(g, (1 - doux(np.abs(y - q), 0.16, 0.42)) * ba)
    C.pose(0.80 * g, p["acier_s"] * 0.95, 0.95, 0.52)
    C.h -= 0.28 * g
    # le dos du guidon : une lame sombre, un grain de feu au sommet. Sombre, il se lit sur un ciel clair ; le grain, sur une map sombre (l'acier nu se perdait dans le ciel)
    gu = (pl("guidon_chant") & (N[:, 1] > 0.20) & (z > 76)).astype(np.float32)
    C.pose(gu * doux(z, 76, 78), p["laque_s"] * 0.8, 0.0, 0.62)
    gr = gu * doux(z, 87.0, 87.4)
    C.pose(gr, p["mire"], 0.0, 0.5)
    C.e3 = (p["mire"] * 0.75 * gr[:, None]).astype(np.float32)
    # les phases de la lune, incrustées d'or dans la soie d'acier qui monte derrière la crosse et la carcasse
    so = (N[:, 1] > 0.35) & (np.abs(x) < 3.4) & (((pc == "Corps_Crosse") & (z < -4)) | (pl("arriere") & (z < 31)))
    i = np.nonzero(so)[0]
    if len(i):
        A_ = np.array([c[:2] for c in F.CROSSE])
        t = np.where(z[i] < 0, -np.interp(-z[i], -A_[:, 1], np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A_, axis=0), axis=1))])), z[i])
        k_ = np.clip(np.round((t - 4.0) / 8.6), -9, 2)
        v, u = t - 4.0 - 8.6 * k_, x[i]
        ph = np.clip(5 - k_, 1, 12)                                                                # 1 : premier croissant, 6 : pleine, 12 : nouvelle
        r = np.hypot(u, v)
        c_ = np.cos(ph / 6 * math.pi)                                                     # le bord de l'ombre : une demi-ellipse
        lim = c_ * np.sqrt(np.clip(1.62 ** 2 - v ** 2, 0, None))
        clair = np.where(ph <= 6, doux(u - lim, -0.10, 0.10), doux(-u - lim, -0.10, 0.10))
        g_ = np.zeros(len(P), np.float32)
        g_[i] = np.maximum(bande(r, 1.72, 2.02, aa[i]), (1 - doux(r, 1.70 - aa[i], 1.70 + aa[i])) * clair)
        f_ = np.zeros(len(P), np.float32)
        f_[i] = 1 - doux(r, 1.95, 2.35)
        C.pose(0.75 * f_, p["acier_s"] * 0.8, 0.9, 0.55)
        incruster(C, g_, p)
    # filet d'or dans la corne du chien
    co = pl("corne")
    if co.any():
        K = F.courbe([c[:2] for c in F.CHIEN], 8)
        d = d_segments(y, z, list(zip(K[:-1], K[1:])))
        large = 0.55 * (1 - doux(y, 45.5, 53.0))                                       # il s'affine et meurt vers la pointe
        incruster(C, (1 - doux(d, large - aa, large + aa)) * co * (large > 0.05) * (np.abs(N[:, 0]) > 0.35) * (z > 62), p)
    return C


def p_poli(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["fil"], 1.0, 0.33)
    s = 0.6 * bruit(P[:, 1] * 0.05, P[:, 2] * 9 + P[:, 0] * 5, 24) - 0.3
    C.c *= (1 + 0.08 * s)[:, None]
    C.e3 = np.zeros((len(P), 3), np.float32)
    return C


# ------------------------------------------------------------------ LES PLANÈTES
def bruit3(Q, f, n, g):
    return (fbm(Q[:, 0] * f + 0.7 * Q[:, 2] * f + 11, Q[:, 1] * f - 0.6 * Q[:, 2] * f + 5, n, g) + fbm(Q[:, 2] * f + 0.5 * Q[:, 0] * f + 3, Q[:, 1] * f + 0.4 * Q[:, 0] * f + 17, n, g + 7)) / 2


def monde(k, Q, p):
    """Q : points de la sphère unité (repère de la planète, pôle = Q[1]). -> couleur, hauteur"""
    lat = Q[:, 1]
    n1, n2 = bruit3(Q, 1.9, 5, 200 + 20 * k), bruit3(Q, 5.0, 4, 210 + 20 * k)
    mix = lambda A, B, t: A + (B - A) * np.clip(t, 0, 1)[:, None]
    un = lambda c: np.tile(np.asarray(c, np.float32), (len(Q), 1))
    if p.get("planetes"):
        pal = p["planetes"][k]
    else:
        pal = MONDES[k]
    a, b, c, d = pal[1]
    h = np.zeros(len(Q), np.float32)
    if pal[0] == "oceans":
        C = mix(un(a), a * 1.35, doux(n2, 0.4, 0.7))
        t = doux(n1, 0.505, 0.525)
        C = mix(C, mix(un(b), c, doux(n2, 0.42, 0.62)), t)
        h += 0.12 * t
        nu = doux(bruit3(Q * (1, 2.2, 1), 2.6, 5, 290 + k), 0.50, 0.62)
        C = mix(C, d, 0.95 * np.maximum(nu, doux(np.abs(lat), 0.86, 0.92)))
    elif pal[0] == "bandes":
        y = lat + 0.10 * (n1 - 0.5) + 0.05 * (n2 - 0.5)
        f = 0.5 + 0.5 * np.sin(y * 13.5 + 0.6)
        C = mix(un(a), b, doux(f, 0.30, 0.75))
        C = mix(C, c, doux(np.sin(y * 21 + 2.1), 0.45, 0.85) * 0.85)
        C = mix(C, d, doux(np.sin(y * 9.0 + 4.0), 0.72, 0.95) * 0.9)
        e = np.hypot((Q[:, 0] - 0.34) / 0.30, (lat + 0.30) / 0.17)
        C = mix(C, c * 0.9, (1 - doux(e, 0.75, 1.0)) * (Q[:, 2] > 0))
        C = mix(C, a, bande(e, 1.0, 1.28, 0.1) * 0.8 * (Q[:, 2] > 0))
    elif pal[0] == "roche":
        C = mix(un(a), b, doux(n1, 0.40, 0.62))
        C = mix(C, c, 0.85 * doux(n2, 0.56, 0.68))
        C = mix(C, d, doux(np.abs(lat), 0.80, 0.87))
        h += 0.20 * n1
    elif pal[0] == "glace":
        C = mix(un(a), b, doux(n1, 0.42, 0.62))
        f = np.abs(bruit3(Q, 2.4, 4, 280 + k) - 0.5)
        f = np.minimum(f, np.abs(bruit3(Q, 3.3, 3, 285 + k) - 0.5))
        k_ = 1 - doux(f, 0.008, 0.028)
        C = mix(C, c, 0.9 * k_)
        h -= 0.10 * k_
        C = mix(C, d, doux(np.abs(lat), 0.72, 0.86))
    else:                                                                            # volutes
        y = lat * 2.2 + 1.5 * (bruit3(Q * (1, 2.6, 1), 1.6, 5, 270 + k) - 0.5)
        C = mix(un(a), b, 0.5 + 0.5 * np.sin(y * 7))
        C = mix(C, c, doux(np.sin(y * 11 + 2), 0.55, 0.9) * 0.8)
        C = mix(C, d, doux(n2, 0.60, 0.72) * 0.7)
    return C.astype(np.float32), h


MONDES = [("oceans", (rgb(30, 92, 196), rgb(70, 140, 82), rgb(176, 150, 98), rgb(238, 244, 250))), ("bandes", (rgb(240, 212, 168), rgb(214, 142, 90), rgb(150, 76, 56), rgb(250, 238, 216))),
          ("roche", (rgb(196, 78, 44), rgb(226, 124, 72), rgb(112, 40, 34), rgb(244, 236, 230))), ("glace", (rgb(196, 230, 240), rgb(134, 196, 226), rgb(44, 110, 176), rgb(246, 250, 252))),
          ("volutes", (rgb(238, 192, 92), rgb(206, 140, 52), rgb(252, 226, 150), rgb(150, 88, 36))), ("bandes", (rgb(164, 112, 214), rgb(112, 62, 168), rgb(228, 132, 190), rgb(206, 176, 240)))]


def p_planete(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), rgb(200, 200, 200), 0.0, 0.52)
    C.e3 = np.zeros((len(P), 3), np.float32)
    pc = z_["piece"]
    for k in range(6):
        i = np.nonzero(pc == "Barillet_Planete_%d" % (k + 1))[0]
        if not len(i):
            continue
        a = math.radians(60 * k)
        q = P[i] - np.array([F.R_CERCLE * math.sin(a), F.CY[0] + 0.3, F.CENTRE[2] + F.R_CERCLE * math.cos(a)])
        Q = np.stack([q[:, 0] / F.R_CALOTTE, q[:, 2] / F.R_CALOTTE, np.clip(q[:, 1] / (F.Y_CALOTTE - F.CY[0] - 0.3), 0, 1)], 1)
        Q /= np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-6)
        r = np.hypot(Q[:, 0], Q[:, 1])
        inc = 0.35 + 0.2 * k                                                        # chaque planète a son inclinaison
        R = np.stack([Q[:, 0] * math.cos(inc) + Q[:, 1] * math.sin(inc), -Q[:, 0] * math.sin(inc) + Q[:, 1] * math.cos(inc), Q[:, 2]], 1)
        c, h = monde(k, R, p)
        lum = 1.06 - 0.52 * doux(r, 0.62, 1.0)
        C.c[i] = c * lum[:, None]
        at = bande(r, 0.90, 0.985, 0.03) * doux(Q[:, 1] - 0.5 * Q[:, 0], -0.2, 0.7)
        C.c[i] += (np.clip(c.max(0) * 1.0, 0, 1) - C.c[i]) * (0.55 * at)[:, None]
        C.h[i] = h
        C.e3[i] = C.c[i] * 0.35
        so = q[:, 1] < 0.75                                                         # le pied de la calotte : une bague d'or
        C.c[i[so]], C.m[i[so]], C.r[i[so]] = p["gold"], 1.0, 0.36
        C.e3[i[so]] = 0
    i = np.nonzero(pc == "Planete")[0]
    if len(i):
        n = F.N_1
        v = np.array([1.0, 0, 0]) - n * n[0]
        v /= np.linalg.norm(v)
        u = np.cross(v, n)
        q = (P[i] - np.array(F.GYRO)) / F.R_PLANETE
        Q = np.stack([q @ u, q @ n, q @ v], 1).astype(np.float32)
        a, b, c, d, f = p["geante"]
        n1, n2 = bruit3(Q * (1, 2.4, 1), 2.0, 5, 300), bruit3(Q * (1, 3.0, 1), 5.5, 4, 310)
        y = Q[:, 1] + 0.11 * (n1 - 0.5) + 0.07 * (n2 - 0.5)
        mix = lambda A, B, t: A + (B - A) * np.clip(t, 0, 1)[:, None]
        col = mix(np.tile(a, (len(i), 1)), b, doux(np.sin(y * 11.5 + 0.4), -0.15, 0.55))
        col = mix(col, c, 0.80 * doux(np.sin(y * 7.6 + 2.4), 0.45, 0.95))
        clair = a + (d - a) * 0.55                                                  # les nuages hauts : des voiles filés, jamais des rayures blanches
        fi = bruit3(Q * (1, 7.0, 1), 2.6, 5, 320)
        col = mix(col, clair, 0.85 * doux(np.sin(y * 16 + 1.0), 0.35, 1.0) * doux(fi, 0.36, 0.60))
        col = mix(col, d, 0.75 * doux(np.sin(y * 16 + 1.0), 0.60, 1.0) * doux(fi, 0.52, 0.66))
        col = mix(col, b * 0.8, 0.45 * doux(bruit3(Q * (1, 9.0, 1), 3.1, 4, 330), 0.52, 0.66))
        col = mix(col, f, 0.85 * doux(np.abs(Q[:, 1]), 0.80, 0.97))
        for a_, la_, g_ in ((0.9, -0.26, 1.0), (4.04, 0.34, 0.8)):                  # deux taches aux antipodes, à deux hauteurs : jamais deux côte à côte (on y voyait un visage)
            x_ = Q[:, 0] * math.cos(a_) + Q[:, 2] * math.sin(a_)
            dv = -Q[:, 0] * math.sin(a_) + Q[:, 2] * math.cos(a_)
            e = np.hypot(x_ / (0.30 * g_), (Q[:, 1] - la_) / (0.15 * g_)) + 0.35 * (n2 - 0.5)
            col = mix(col, clair, bande(e, 0.95, 1.30, 0.12) * (dv > 0))
            col = mix(col, p["tache"], (1 - doux(e, 0.75, 0.95)) * (dv > 0))
        C.c[i] = col * (0.94 + 0.12 * n2)[:, None]
        C.e3[i] = C.c[i] * 0.30
        C.r[i] = 0.55
    return C


def p_suie(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["suie"], 0.0, 0.80)
    C.e3 = np.zeros((len(P), 3), np.float32)
    return C


def p_laiton(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["laiton"], 1.0, 0.38)
    C.c *= (0.86 + 0.2 * vol(P, 30, 3, 150))[:, None]
    C.pose(0.7 * (1 - doux(ao, 0.2, 0.7)), p["gold_s"], 1.0, 0.5)
    C.e3 = np.zeros((len(P), 3), np.float32)
    return C


def p_plomb(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["plomb"], 0.8, 0.45)
    C.e3 = np.zeros((len(P), 3), np.float32)
    return C


MATIERES = ((CIEL, p_ciel), (GALAXIE, p_galaxie), (OR, p_or), (ACIER, p_acier), (POLI, p_poli), (PLANETE, p_planete), (SUIE, p_suie), (LAITON, p_laiton), (PLOMB, p_plomb), (MANCHE, p_manche))


def rasteriser(D):
    """pour chaque texel : position (mm), normale, matière, pièce, densité (px par mm), planche ; le triangle le plus « dedans » gagne"""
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


def peindre(palette=None, prefixe="Andromeda", dossier=ICI, cartes=("Couleur", "Metal", "Rugosite", "Normale", "Emissif", "Emissif_Gris"), pas=1):
    """pas=2 : demi-finesse (1024), quatre fois plus vite, pour juger"""
    t0 = time.time()
    RES = 2048 // pas
    import palettes as Pa
    p = dict(BASE)
    p.update(palette or Pa.palette(None))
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
    if pas > 1:
        P, N, M, Q, K, T, plein, ao, ar = (a[::pas, ::pas].copy() for a in (P, N, M, Q, K, T, plein, ao, ar))
        K /= pas
    for a in (ao, ar):
        a[...] = sum(np.roll(a, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
    c, m, r, h, e = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32), np.zeros((RES, RES), np.float32), np.zeros((RES, RES, 3), np.float32)
    noms, planches = D["pieces"], {str(n): i for i, n in enumerate(D["planches"])}
    med = D["med_c"]
    for k, fm in MATIERES:
        i = np.nonzero(M == k)
        if not len(i[0]):
            continue
        Ti = T[i]
        z = dict(piece=noms[Q[i]], pl=lambda *n: np.isin(Ti, [planches[x] for x in n if x in planches]), med_c=med)
        C = fm(P[i], N[i], ao[i], ar[i], (0.5 / np.maximum(K[i], 0.5)).astype(np.float32), z, p)
        c[i], m[i], r[i], h[i], e[i] = C.c, C.m, C.r, C.h, C.e3
        print("  matière %d : %d texels, %.1f s" % (k, len(i[0]), time.time() - t0), flush=True)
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
    c = np.minimum(c, 246 / 255)
    n = Pc.normale(h, K)
    n[M < 0] = (0.5, 0.5, 1.0)
    bord = plein & ~(np.roll(plein, 1, 0) & np.roll(plein, -1, 0) & np.roll(plein, 1, 1) & np.roll(plein, -1, 1))
    n[bord] = (0.5, 0.5, 1.0)
    gris = np.clip(e.max(-1) / np.maximum(c.max(-1), 0.05), 0, 1)                     # masque gris : lumière = carte de couleur x masque
    for nom, a in (("Couleur", c), ("Metal", m), ("Rugosite", r), ("Normale", n), ("Emissif", e), ("Emissif_Gris", gris)):
        if nom in cartes:
            Pc.ecrire(a, os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
    print("PEINT en %.1f s" % (time.time() - t0), flush=True)
    return dict(c=c, m=m, r=r, e=e, M=M, Q=Q, T=T, noms=noms, planches=planches)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("-")]
    if "--demi" in sys.argv:                                      # essai : cartes 1024 dans le dossier donné
        import palettes as Pa
        peindre(Pa.palette(a[1] if len(a) > 1 else None), "Andromeda", a[0], pas=2)
        sys.exit()
    if a:
        import palettes as Pa
        peindre(Pa.palette(a[0]), "Andromeda_" + a[0], a[1] if len(a) > 1 else os.path.join(ICI, "couleurs"), ("Couleur", "Emissif"))                  # métal, rugosité, normale : ceux de la base (vérifié : identiques)
    else:
        peindre()
