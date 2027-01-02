# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA v3 (id « Andromeda ») : LA PEINTURE. Écrit les 6 cartes 2048 (numpy + OpenImageIO).
Lancer seul : "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B peindre_andromeda_sheriff.py [Couleur] [dossier] [--demi]

On relit _cache/ (sans_blender/cuire_np.py) : chaque texel connaît sa place, sa normale, sa matière, son ombre et ses arêtes ; tout est peint EN VOLUME.
LA GALAXIE EST CELLE DU KARAMBIT : la même fonction (../couteau/ciel_andromeda.py, ciel(U, V, palette)), lue dans le plan de sa lame.
  griffe : le même point de la lame ; anneau : le même point de l'anneau ; canon : la lame redressée, le noyau devant la garde, le grand bras jusqu'à la bouche ;
  barillet : le bras jumeau, enroulé (un seul cœur par lame).
"""
import os, sys, math, time, importlib.util
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_andromeda as F
import palettes as Pa
Kn, STUD = F.Kn, F.STUD
Ci = F.du_couteau("ciel_andromeda")
Pk = F.du_couteau("peindre_andromeda")               # la peinture du couteau : la griffe et l'anneau passent par SES fonctions, pas par une copie
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
_s = importlib.util.spec_from_file_location("peindre_lasttrain", os.path.join(BL, "couteaux", "lasttrain", "peindre_lasttrain.py"))
sys.path.insert(0, os.path.join(BL, "couteaux", "lasttrain"))
Pc = importlib.util.module_from_spec(_s)
_s.loader.exec_module(Pc)
Couche, bande, bruit = Pc.Couche, Pc.bande, Pc.bruit
RES = 2048
NOIR, GALAXIE, ARGENT, ACIER, FIL, ROUGE, SUIE, LAITON, PLOMB, LISSE = range(10)
rgb = lambda *c: np.array(c, np.float32) / 255
BASE = dict(laiton=rgb(206, 158, 74), laiton_s=rgb(112, 68, 26), plomb=rgb(150, 118, 92), suie=rgb(22, 22, 25), mire=rgb(232, 235, 235))
SEMIS_MANCHE = 1000 * F.S_MANCHE / Kn.ECHELLE        # mm du Sheriff pour un stud du manche : le quadrillé garde la même taille sur toute l'arme


def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return (t * t * (3 - 2 * t)).astype(np.float32)


def vol(P, f, n=4, g=0):
    """bruit en volume, P en mm, fréquence en cases par stud"""
    return Pc.vol(P / STUD, f, n, g)


def usure(P, ao, ar, g, seuil=0.35):
    n = vol(P, 34, 3, g)
    return np.clip(ar * doux(ao, 0.45, 0.75) * (0.62 + 0.7 * doux(n, seuil, seuil + 0.25)), 0, 1)


# ------------------------------------------------------------------ LE CIEL
def _prolonger():
    """le bras jumeau continue au-dessus du barillet, avec ses étoiles : sur le couteau, cette partie est cachée dans le manche"""
    b = Ci.BRAS[1]
    pl = [Ci._place(s, t) for s, t in ((-0.06, 0.56), (-0.14, 0.50), (-0.22, 0.42), (-0.30, 0.46), (-0.38, 0.55))]
    l0 = Kn.longueur(b["P"])[-1]
    Q = Ci._serre(pl)
    l1 = l0 + Kn.longueur(Q)[-1]
    k = l0 / l1
    b["P"] = np.vstack([b["P"], Q[1:]])
    b["w"] = [(a * k, w) for a, w in b["w"]] + [(1.0, 0.060)]
    b["f"] = [(a * k, f) for a, f in b["f"][:-1]] + [(k, 0.85), (1.0, 0.80)]
    Ci.NEB_A = Ci.NEB_A + [(*Ci._place(-0.13, 0.78), 0.10, 0.9), (*Ci._place(-0.27, 0.20), 0.10, 0.9)]
    L = list(Ci.semis())
    rng = np.random.default_rng(77)
    n = 620
    s, t = rng.uniform(-0.40, -0.03, n), rng.uniform(-0.1, 1.1, n)
    P = Kn.lame_point(s, t * Kn.lame_bords(s)[3])
    for p in P:
        x = rng.random()
        L.append((*p, rng.uniform(0.0066, 0.0088), 1, 1.0, rng.random() < 0.35) if x < 0.085 else (*p, rng.uniform(0.0024, 0.0042), 0, rng.uniform(0.40, 0.95), rng.random() < 0.3))
    for s_, t_, k_ in ((-0.09, 0.30, 0.0120), (-0.17, 0.72, 0.0110), (-0.25, 0.34, 0.0125), (-0.33, 0.66, 0.0110)):
        L.append((*Ci._place(s_, t_), k_, 2, 1.0, s_ < -0.2))
    Ci._SEMIS["L"] = L


_prolonger()
K_CANON, Y_NOYAU = 92.0, -84.0                      # mm par stud ; la place du noyau, devant la garde
MILIEU = [(-236, 9.5), (-200, 12.5), (-150, 15.0), (-100, 15.5), (-84, 15.5), (-62, 12.5), (-45, 9.5), (14, 9.0)]      # le milieu de ce qu'on voit du flanc, en mm développés depuis le dessus
K_BAR, Y_BAR = 112.0, -22.0                         # barillet : mm par stud, son milieu


def developpe(P):
    """mm développés depuis l'arête du dessus du canon, en descendant le flanc"""
    import build_sections as Bs
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    k = np.round(y).astype(int)
    m = np.zeros(len(P), np.float32)
    for v in np.unique(k):
        i = np.nonzero(k == v)[0]
        C = np.array([(0.0, F.dessus(float(v)))] + Bs.section(float(v), v > -54.5))
        d = np.diff(C, axis=0)
        L = np.hypot(*d.T)
        l = np.concatenate([[0], np.cumsum(L)])
        q = np.stack([x[i], z[i]], 1)[:, None] - C[None, :-1]
        t = np.clip((q * d).sum(-1) / np.maximum(L ** 2, 1e-9), 0, 1)
        r = ((q - t[..., None] * d) ** 2).sum(-1)
        j = r.argmin(1)
        m[i] = l[j] + t[np.arange(len(i)), j] * L[j]
    return m


def point_lame(s, d):
    """place le long de la lame (part), écart au milieu (studs, + vers le dos) -> (u, v)"""
    w = Kn.lame_bords(s)[3]
    return Kn.lame_point(s, 0.5 * w + d)


def ciel_de(P, piece, pal, aa):
    """(couleur, lueur) de la laque, à sa place dans le plan du karambit"""
    x, y, z = P.T
    if piece == "Barillet":
        a = np.degrees(np.arctan2(x, z - F.CENTRE[2]))
        da = (a + 148) % 360                                                         # le raccord passe au fond d'une cannelure, en bas
        f = lambda q: np.stack(point_lame(-0.44 + np.radians(q) * F.R_BAR / (K_BAR * Kn.L_LAME), (Y_BAR - y) / K_BAR).T)      # le grand bras jumeau, sans noyau : il n'y a qu'un cœur par lame
        c, e = Ci.ciel(*f(da), pal)
        k = np.nonzero(da > 346)[0]
        if len(k):
            c2, e2 = Ci.ciel(*f(da - 360)[:, k], pal)
            t = doux(da[k], 346, 360)[:, None]
            c[k] += (c2 - c[k]) * t
            e[k] += (e2 - e[k]) * t
        return c, e
    else:
        m = developpe(P)
        s = Kn.S_NOYAU + (Y_NOYAU - y) / (K_CANON * Kn.L_LAME)
        d = (np.interp(y, *np.array(MILIEU).T) - m) / K_CANON
        k = doux(m, 0.0, 34.0) * (x < 0)                                             # le flanc droit n'est pas le miroir du gauche : son ciel glisse peu à peu
        uv = point_lame(s + 0.045 * k, d + 0.06 * k)
    return Ci.ciel(uv[:, 0], uv[:, 1], pal)


def place_lame(U, V):
    """(s, q) : la place d'un point sur la lame du couteau, le long (part) et depuis le fil (studs) ; l'inverse de lame_point"""
    s = Ci.proche(U, V)[0].astype(float)
    def ecart(s):
        f, _, e, _ = Kn.lame_bords(s)
        return (U - f[:, 0]) * e[:, 1] - (V - f[:, 1]) * e[:, 0]
    for _ in range(3):
        a, b = ecart(s), ecart(s + 1e-3)
        d = b - a
        s = s - np.clip(a * 1e-3 / np.where(np.abs(d) < 1e-9, 1e-9, d), -0.01, 0.01)
    s = np.clip(s, -0.06, 1)
    f, _, e, _ = Kn.lame_bords(s)
    return s, (U - f[:, 0]) * e[:, 0] + (V - f[:, 1]) * e[:, 1]


def comme_le_couteau(C, i, P, ao, ar, aa, pl, pal, piece):
    """la griffe et l'anneau : la peinture du couteau, au même point"""
    if piece == "Griffe":
        ao = np.maximum(ao, 0.66)                                                    # elle s'ouvre : l'ombre des joues ne doit pas rester peinte sur son talon
    K = 1000 * (F.S_LAME if piece == "Griffe" else F.S_MANCHE) / Kn.ECHELLE           # mm d'ici pour un stud du couteau
    uv = (F.coord_griffe if piece == "Griffe" else F.uv_manche)(P[i, 1], P[i, 2])
    Q = np.stack([P[i, 0] / K, uv[:, 0], uv[:, 1]], 1).astype(np.float32)
    zones = (("griffe", "lame"), ("griffe_f", "lame_fil"), ("griffe_d", "lame_dos")) if piece == "Griffe" else (("anneau", "anneau"), ("anneau_chant", "anneau_chant"), ("anneau_trou1", "anneau_trou"))
    for nom, sien in zones:
        j = np.nonzero(pl(nom)[i])[0]
        if not len(j):
            continue
        loc = np.zeros((len(j), 2), np.float32)
        if piece == "Griffe":
            s, q = place_lame(Q[j, 1].astype(float), Q[j, 2].astype(float))
            loc = np.stack([s * Kn.L_LAME, q], 1).astype(np.float32)
        S = (Pk.p_lame if piece == "Griffe" else Pk.p_anneau)(Q[j], ao[i[j]], ar[i[j]], aa[i[j]] / K, pal, loc, sien)
        k = i[j]
        C.c[k], C.m[k], C.r[k], C.h[k], C.e3[k] = S.c, S.m, S.r, S.h * K, S.e


ACIER_M = Pk.ACIER_M                                 # le fil n'est pas 100 % métal : il reste clair quand il ne reflète que du sombre


def p_galaxie(P, N, ao, ar, aa, z_, p):
    C = Couche(len(P), p["ciel0"], 0.25, 0.36)
    C.e3 = np.zeros((len(P), 3), np.float32)
    pc, pl = z_["piece"], z_["pl"]
    D = Couche(len(P), p["ciel0"], 0.25, 0.36)
    D.e3 = np.zeros((len(P), 3), np.float32)
    sien = np.isin(pc, ("Griffe", "Corps_Anneau"))
    for n in np.unique(pc):
        i = np.nonzero(pc == n)[0]
        if n in ("Griffe", "Corps_Anneau"):
            comme_le_couteau(D, i, P, ao, ar, aa, pl, z_["pal"], str(n))
            continue
        C.c[i], C.e3[i] = ciel_de(P[i], str(n), z_["pal"], aa[i])
    g = vol(P, 90, 3, 12)
    C.r += 0.05 * (g - 0.5)
    # le fond des creux se perd dans la nuit ; les arêtes de la lame s'éclaircissent d'un souffle, comme une laque qui s'amincit
    C.c *= (0.45 + 0.55 * doux(ao, 0.05, 0.75))[:, None]
    C.e3 *= (0.35 + 0.65 * doux(ao, 0.05, 0.60))[:, None]
    C.pose(0.16 * np.clip(ar, 0, 1), p["bras1"])
    u = np.clip(ar * 1.2, 0, 1) * doux(vol(P, 26, 3, 44), 0.50, 0.66)                # usée jusqu'à l'acier, par endroits, sur les arêtes (comme l'anneau du couteau)
    C.pose(0.70 * u, p["acier_f"], 0.85, 0.36)
    C.e3 *= (1 - 0.7 * u)[:, None]
    i = np.nonzero(pl("lame") & (P[:, 1] < -50))[0]
    if len(i):                                                                       # l'ombre à la limite de la laque et du biseau d'acier, comme au fil du couteau
        zb = np.interp(-P[i, 1], [-q[0] for q in F.DESSOUS_], [q[1] for q in F.DESSOUS_]) + 5.6
        k = np.zeros(len(P), np.float32)
        k[i] = 0.85 * np.exp(-((P[i, 2] - zb - 0.15) / 0.30) ** 2)
        C.pose(k, p["ciel0"] * 0.55, 0.3, 0.42)
        C.e3 *= (1 - k)[:, None]
    ba = pc == "Barillet"
    if ba.any():                                                                     # le liseré d'acier au bord des cannelures
        y, an = P[:, 1], np.degrees(np.arctan2(P[:, 0], P[:, 2] - F.CENTRE[2]))
        d = np.abs(np.abs((an + 360) % 60 - 30) - 17.0) * math.pi / 180 * F.R_BAR        # distance au bord long
        r = np.hypot(P[:, 0], P[:, 2] - F.CENTRE[2])
        bord = np.where(y < F.CY[0] - 12.4, d, 99)
        dans = np.abs((an + 360) % 60 - 30) < 17.0
        bout = np.where(dans, np.abs(y - (F.CY[0] - 11.6)), 99)
        k = (1 - doux(np.minimum(bord, bout), 0.42 - aa, 0.42 + aa)) * ba * (r > F.R_BAR - 1.3)
        C.pose(k, p["acier_f"], ACIER_M, 0.36)
        C.e3 *= (1 - k)[:, None]
    for a, b in ((C.c, D.c), (C.m, D.m), (C.r, D.r), (C.h, D.h), (C.e3, D.e3)):
        a[sien] = b[sien]
    return C


# ------------------------------------------------------------------ LE POLYMÈRE NOIR
def quadriller(C, a, b, ou, p, taille=1.15, f=1.0):
    """le même losange que le manche du couteau ; a, b en studs du manche"""
    q = Kn.quadrille(a, b, taille).astype(np.float32)
    ou = np.asarray(ou, np.float32) * f
    C.pose(0.62 * (1 - q) * ou, p["manche_s"], 0.0, 0.66)
    C.pose(0.42 * doux(q, 0.55, 1.0) * ou, p["manche_a"], 0.0, 0.50)
    C.h += 0.27 * q * ou


def strier(C, d, ou, p, h=0.16):
    """les stries plates du panneau triangulaire ; d en mm"""
    s = Kn.stries(d / SEMIS_MANCHE).astype(np.float32)
    ou = np.asarray(ou, np.float32)
    C.pose(0.85 * (1 - s) * ou, p["manche_s"])
    C.h -= h * (1 - s) * ou


def d_contour(y, z, C):
    """distance signée (négative dedans), en mm"""
    return Kn.distance(np.stack([y, z], -1), C).astype(np.float32)


def poussiere(C, a, b, ou, p, part=1.0):
    """à peine quelques étoiles, dans la platine"""
    rng = np.random.default_rng(5)
    i = np.nonzero(ou)[0]
    if not len(i):
        return
    lo, hi = np.array([a[i].min(), b[i].min()]), np.array([a[i].max(), b[i].max()])
    n = int(part * 0.055 * np.prod(hi - lo))
    for q in range(n):
        u, v = lo + (hi - lo) * rng.random(2)
        r = 0.20 + 0.22 * rng.random() ** 3
        k = np.exp(-(np.hypot(a[i] - u, b[i] - v) / r) ** 4) * rng.uniform(0.35, 1.0)
        co = (p["bras1"] if rng.random() < 0.6 else p["neb1"]) * 0.85
        C.c[i] += (co - C.c[i]) * k[:, None]
        C.e3[i] = np.maximum(C.e3[i], 0.45 * k[:, None])


def polymere(P, ao, ar, p, g=0):
    C = Couche(len(P), p["manche"], 0.0, 0.58)
    C.e3 = np.zeros((len(P), 3), np.float32)
    n1, n2 = vol(P, 130, 2, 30 + g), vol(P, 9, 4, 36 + g)
    C.c *= (0.90 + 0.14 * n1 + 0.10 * (n2 - 0.5))[:, None]
    C.r += 0.06 * (n2 - 0.5)
    C.h += 0.020 * (n1 - 0.5)                                                       # le grain du moulage
    return C


def finir_polymere(C, P, ao, ar, p):
    C.pose(0.80 * (1 - doux(ao, 0.15, 0.64)), p["manche_s"], 0.0, 0.76)
    C.pose(0.70 * usure(P, ao, ar, 80, 0.22), p["manche_a"] * 1.10, 0.0, 0.55)
    return C


def p_noir(P, N, ao, ar, aa, z_, p):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    nx = np.abs(N[:, 0])
    pl = z_["pl"]
    K = SEMIS_MANCHE
    C = polymere(P, ao, ar, p)
    # --- la crosse : le manche du karambit, trait pour trait
    cr = pl("crosse", "crosse_chant")
    i = np.nonzero(cr)[0]
    if len(i):
        uv = F.uv_manche(y[i], z[i])
        k = Kn.dos_de(uv)
        sg = np.where(k > 0.5, -1.0, 1.0)
        b = uv[:, 1] + sg * (F.X_MANCHE - x[i]) / K                                   # développé : le flanc, puis le chant
        a = uv[:, 0]
        ch = nx[i] < 0.30                                                          # le chant : le long du contour, et en travers
        nu, nv = np.abs(F.dir_manche(N[i, 1], N[i, 2])).T
        a, b = np.where(ch & (nu > nv), uv[:, 1], a), np.where(ch, x[i] / K, b)
        d_ = np.stack([np.linalg.norm(uv - c, axis=1) / r for c, r in Kn.DOIGTS], 1)
        doigt = doux(-(d_.min(1)), -1.02, -0.97)
        pla, bar = Kn.distance(uv, Kn.PLATINE) * K, Kn.distance(uv, Kn.BARRE) * K      # mm
        flanc = nx[i] > 0.55
        pla, bar = np.where(flanc, pla, 9), np.where(flanc, bar, 9)
        hors = doux(pla, 0.25, 0.60)
        S = Couche(len(i), p["manche"], 0.0, 0.66)
        S.c, S.r, S.h = C.c[i], C.r[i], C.h[i]
        S.e3 = C.e3[i]
        quadriller(S, a, b, hors * (1 - doigt) * (1 - ch * (k > 0.5)), p, 1.15)          # le chant du dos reste lisse, comme sur le couteau
        quadriller(S, a * 0.9 + b * 0.45, b * 0.9 - a * 0.45, hors * doigt, p, 1.60, 1.15)            # les creux des doigts : la peau plus grosse
        t_ = (1 - doux(np.abs(d_.min(1) - 1.0) * 22, 0.28, 0.60)) * hors * flanc                     # leur bord, un trait net
        S.pose(0.85 * t_, p["manche_s"])
        S.h -= 0.25 * t_
        # la platine, en creux ; la barre qui porte les deux vis, plus creuse encore
        m = 1 - doux(pla, -0.10, 0.25)
        S.pose(m, p["manche"] * 1.02, 0.0, 0.56)
        S.h -= 0.45 * m
        g_ = 1 - doux(np.abs(pla - 0.1), 0.18, 0.42)
        S.pose(0.90 * g_, p["manche_s"])
        S.pose(0.40 * bande(pla, 0.45, 0.85, aa[i]), p["manche_a"])
        m = 1 - doux(bar, -0.10, 0.20)
        S.pose(m, p["manche"] * 0.80, 0.15, 0.42)
        S.h -= 0.30 * m
        S.pose(0.75 * bande(bar, 0.10, 0.45, aa[i]), p["manche_a"] * 0.9)
        poussiere(S, y[i], z[i], (pla < -0.8), p, 1.5)
        C.c[i], C.r[i], C.h[i], C.e3[i] = S.c, S.r, S.h, S.e3
    # --- le dos : quadrillé, avec ses stries pour le pouce de part et d'autre du chien
    ar_ = pl("arriere")
    i = np.nonzero(ar_)[0]
    if len(i):
        b = (y[i] + (14.0 - x[i])) / K
        st = doux(N[i, 1], 0.42, 0.62) * doux(z[i], 36.5, 37.3) * (1 - doux(z[i], 63.2, 64.0))
        bas = 1 - doux(z[i], 20.6, 21.4)                                             # un bord lisse, en bas
        r = np.hypot(y[i] - F.AXE_CHIEN[1], z[i] - F.AXE_CHIEN[2])
        vi = np.where(nx[i] > 0.7, doux(r, 4.6, 5.0), 1.0)
        S = Couche(len(i), 0, 0, 0)
        S.c, S.r, S.h = C.c[i], C.r[i], C.h[i]
        quadriller(S, z[i] / K, b, (1 - st) * (1 - bas) * vi, p, 1.15)
        q = np.abs((z[i] / 2.2) % 1 - 0.5) * 2.2                                     # distance au milieu du creux
        s = doux(q, 0.25, 0.62)
        S.pose(0.90 * (1 - s) * st, p["manche_s"])
        S.pose(0.65 * s * st * doux(z[i] / 2.2 % 1, 0.0, 1.0), p["manche_a"])
        S.h -= 0.55 * (1 - s) * st
        C.c[i], C.r[i], C.h[i] = S.c, S.r, S.h
    # --- les plaques : joues, cadre ; le quadrillé s'arrête au bord, le chanfrein reste lisse
    plat = nx > 0.985
    i = np.nonzero(pl("garde") & plat & (x > 9.0))[0]
    if len(i):
        d = d_contour(y[i], z[i], np.array(z_["garde"]))
        t = d_contour(y[i], z[i], np.array(F.TRIANGLE))
        rl = np.hypot(y[i] - F.AXE_GRIFFE[1], z[i] - F.AXE_GRIFFE[2])
        ou = doux(-d, 1.6, 2.1) * doux(t, 0.9, 1.3) * doux(rl, F.R_LANGUETTE - 1.5, F.R_LANGUETTE - 1.0)
        S = Couche(len(i), 0, 0, 0)
        S.c, S.r, S.h = C.c[i], C.r[i], C.h[i]
        a = math.radians(22.5)
        quadriller(S, (y[i] * math.cos(a) + z[i] * math.sin(a)) / K, (z[i] * math.cos(a) - y[i] * math.sin(a)) / K, ou, p, 1.15)
        C.c[i], C.r[i], C.h[i] = S.c, S.r, S.h
    k = pl("cadre") & plat & (x > 9.0)
    pt = (y > -47.0) & (z > 9.2) & (z < 21.6) & ((y < -24.5) | (y > 11.5))             # autour de la platine
    mo = (y < -50.2) & (y > -53.2) & (z > 4) & (z < 71)                              # le montant reste lisse
    quadriller(C, y / K, z / K, k & pt & ~mo, p, 1.15)
    ha = pl("hausse")
    if ha.any():                                                                    # côté tireur : deux points rouges, pour viser vite
        q = np.hypot(x - 8.0, z - 83.6)
        C.pose((1 - doux(q, 1.05 - aa, 1.05 + aa)) * ha * (N[:, 1] > 0.5), p["point"], 0.0, 0.45)
        C.e3 = np.maximum(C.e3, 0.8 * ((1 - doux(q, 1.05 - aa, 1.05 + aa)) * ha * (N[:, 1] > 0.5))[:, None])
    return finir_polymere(C, P, ao, ar, p)


def p_lisse(P, N, ao, ar, aa, z_, p):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    pl = z_["pl"]
    C = polymere(P, ao, ar, p, 5)
    C.r -= 0.07
    plat = np.abs(N[:, 0]) > 0.985
    t = pl("triangle") & plat
    if t.any():                                                                     # le panneau strié, parallèle à son bord avant
        A, B = np.array(F.TRIANGLE[1]), np.array(F.TRIANGLE[2])
        e = (B - A) / np.linalg.norm(B - A)
        d = (y - A[0]) * -e[1] + (z - A[1]) * e[0]
        k = doux(-d_contour(y, z, np.array(F.TRIANGLE)), 1.5, 1.9)
        strier(C, d, t * k, p)
    pf = pl("platine") & plat
    if pf.any():
        D = np.array([(-20.0, 7.6), (8.0, 7.6), (11.0, 20.4), (-23.0, 20.4)])
        d = d_contour(y, z, D)
        g = bande(-d, 1.5, 1.95, aa) * pf
        C.pose(0.9 * g, p["manche_s"])
        C.h -= 0.22 * g
        poussiere(C, y, z, pf & (d < -2.4) & (np.hypot(y - F.AXE_DETENTE[1], z - 13.8) > 3.4), p, 1.6)
    gu = pl("guidon_chant") & (N[:, 1] > 0.10) & (z > 75)                           # le dos du guidon : sombre, et une étoile au sommet
    gr = gu * doux(z, 86.9, 87.3)
    C = finir_polymere(C, P, ao, ar, p)
    C.pose(gr, p["mire"], 0.0, 0.5)
    C.e3 = np.maximum(C.e3, 0.9 * gr[:, None])
    return C


# ------------------------------------------------------------------ LES MÉTAUX
def acier_use(C, P, ao, ar, p, g, f=1.0):
    t = doux(vol(P, 11, 4, g + 60), 0.46, 0.68)
    C.pose(0.24 * t * f, p["acier_s"] * 1.25, 1.0, 0.48)
    C.pose(0.84 * (1 - doux(ao, 0.20, 0.72)), p["acier_s"] * 0.95, 0.95, 0.54)
    C.pose(0.80 * usure(P, ao, ar, g, 0.25) ** 1.4, p["fil"], 1.0, 0.33)


def p_acier(P, N, ao, ar, aa, z_, p):
    x, y, z = P.T
    C = Couche(len(P), p["acier_d"], 1.0, 0.39)
    C.e3 = np.zeros((len(P), 3), np.float32)
    pl, pc = z_["pl"], z_["piece"]
    s = 0.55 * bruit(y * 0.10, z * 6 + x * 3.7, 127) + 0.45 * bruit(y * 0.28, z * 11 + x * 7, 128) - 0.5      # brossé dans la longueur
    an = np.arctan2(z - F.CENTRE[2], x)
    s = np.where(pc == "Barillet", 0.6 * bruit(y * 8, an * 2.4, 122) + 0.4 * bruit(y * 3, an * 5, 126) - 0.5, s)
    C.c *= (1.02 + 0.24 * s + 0.08 * (vol(P, 22, 3, 123) - 0.5))[:, None]
    C.r += 0.09 * s
    C.h += 0.03 * s
    acier_use(C, P, ao, ar, p, 125)
    g = np.zeros(len(P), np.float32)
    ba = pl("barillet")
    if ba.any():                                                                    # les crans d'arrêt, dans la bague arrière
        a = np.degrees(np.arctan2(x, z - F.CENTRE[2]))
        d = np.abs((a + 360) % 60 - 30) * math.pi / 180 * F.R_BAR
        k = (1 - doux(np.maximum(d / 2.3, np.abs(y - (F.CY[0] - 7.6)) / 1.7), 0.90, 1.05)) * ba
        C.pose(0.92 * k, p["acier_s"] * 0.95, 0.9, 0.5)
        C.h -= 0.45 * k
    tu = pl("tube_tour")
    for q in (-229.4, -230.3):
        g = np.maximum(g, (1 - doux(np.abs(y - q), 0.14, 0.36)) * tu)
    co = pl("corne")
    if co.any():                                                                    # la crête du chien, striée pour le pouce
        K = F.courbe([c[:2] for c in F.CHIEN], 8)
        L = F.longueur(K)
        i = np.nonzero(co)[0]
        q = np.stack([y[i], z[i]], 1)[:, None] - K[None]
        l = L[(q ** 2).sum(-1).argmin(1)]
        u = doux(N[i, 2], 0.35, 0.60) * (l > L[-1] * 0.60) * (l < L[-1] * 0.95)
        w = np.abs(((y[i] + 0.30 * z[i]) / 1.55) % 1 - 0.5) * 1.55
        g[i] = np.maximum(g[i], (1 - doux(w, 0.20, 0.48)) * u)
    C.pose(0.85 * g, p["acier_s"] * 0.95, 0.95, 0.52)
    C.h -= 0.32 * g
    return C


def p_fil(P, N, ao, ar, aa, z_, p):
    """le fil : poli, clair sous tous les ciels. Griffe : celui du couteau ; canon : le biseau du dessous et la coupe avant"""
    C = Couche(len(P), p["acier_f"], ACIER_M, 0.37)
    C.e3 = np.zeros((len(P), 3), np.float32)
    x, y, z = P.T
    s = 0.6 * bruit(y * 0.05, z * 9 + x * 5, 24) - 0.3
    C.c *= (1 + 0.12 * s)[:, None]
    C.pose(0.5 * (1 - doux(ao, 0.15, 0.6)), p["acier_s"], ACIER_M, 0.45)
    C.pose(0.7 * usure(P, ao, ar, 99, 0.2), p["fil"], ACIER_M, 0.35)
    i = np.nonzero(z_["piece"] == "Griffe")[0]
    if len(i):
        comme_le_couteau(C, i, P, ao, ar, aa, z_["pl"], z_["pal"], "Griffe")
    return C


def p_argent(P, N, ao, ar, aa, z_, p):
    x, y, z = P.T
    C = Couche(len(P), p["vis"], 1.0, 0.36)
    C.e3 = np.zeros((len(P), 3), np.float32)
    pl = z_["pl"]
    C.c *= (0.95 + 0.10 * vol(P, 60, 3, 90))[:, None]
    for nom, (cy, cz), r in (("vis_face", (F.AXE_DETENTE[1], 13.8), 2.7), ("vis_c_face", F.AXE_CHIEN[1:], 3.4), ("vis_m_face", tuple(F.VIS_M[0]), 2.6)):
        k = pl(nom)
        if not k.any():
            continue
        u, v = (y - cy) / r, (z - cz) / r
        q = np.hypot(u, v)
        t = Kn.torx((u * 0.94 - v * 0.34) * 0.86, (u * 0.34 + v * 0.94) * 0.86).astype(np.float32) * k * (np.abs(N[:, 0]) > 0.5)
        C.pose(0.95 * t, p["vis_s"] * 0.75, 0.7, 0.55)
        C.h -= 0.5 * t
        C.pose(0.55 * k * bande(q, 0.80, 0.90, aa / r), p["vis_s"], 1.0, 0.45)
    ca = pl("cartouche_face", "cartouche_tour")
    if ca.any():                                                                    # le culot : un trait tourné autour de l'amorce
        r = np.hypot(x - 0, z - (F.CENTRE[2] + F.R_CERCLE))
        C.pose(0.60 * ca * bande(r, 3.9, 4.25, aa) * (N[:, 1] > 0.5), p["vis_s"], 1.0, 0.46)
    C.pose(0.85 * (1 - doux(ao, 0.18, 0.68)), p["vis_s"], 1.0, 0.50)
    C.pose(0.60 * usure(P, ao, ar, 99, 0.2), p["fil"], 1.0, 0.33)
    return C


def uni(nom, m, r, e=0.0):
    def f(P, N, ao, ar, aa, z_, p):
        C = Couche(len(P), p[nom], m, r)
        C.c *= (0.90 + 0.18 * vol(P, 30, 3, 150))[:, None]
        C.pose(0.6 * (1 - doux(ao, 0.2, 0.7)), p[nom] * 0.35, m, 0.5)
        C.e3 = np.full((len(P), 3), e, np.float32)
        return C
    return f


MATIERES = ((NOIR, p_noir), (GALAXIE, p_galaxie), (ARGENT, p_argent), (ACIER, p_acier), (FIL, p_fil), (ROUGE, uni("point", 0.0, 0.40, 0.5)), (SUIE, uni("suie", 0.0, 0.80)), (LAITON, uni("laiton", 1.0, 0.38)), (PLOMB, uni("plomb", 0.8, 0.45)), (LISSE, p_lisse))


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


def un_canal(f):
    """Roblox veut un masque gris à UN canal"""
    import OpenImageIO as oiio
    g = np.ascontiguousarray(oiio.ImageBuf(f).get_pixels(oiio.UINT8)[..., :1])
    o = oiio.ImageOutput.create(f)
    o.open(f, oiio.ImageSpec(g.shape[1], g.shape[0], 1, oiio.UINT8))
    o.write_image(g)
    o.close()


def peindre(couleur=None, prefixe="Andromeda", dossier=ICI, cartes=("Couleur", "Metal", "Rugosite", "Normale", "Emissif", "Emissif_Gris"), pas=1):
    """pas=2 : demi-finesse (1024), quatre fois plus vite, pour juger"""
    t0 = time.time()
    RES = 2048 // pas
    p = dict(BASE)
    p.update(Pa.palette(couleur))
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
    for k, fm in MATIERES:
        i = np.nonzero(M == k)
        if not len(i[0]):
            continue
        Ti = T[i]
        z = dict(piece=noms[Q[i]], pl=lambda *n: np.isin(Ti, [planches[x] for x in n if x in planches]), pal=Pa.brute(couleur), garde=D["garde"])
        C = fm(P[i], N[i], ao[i], ar[i], (0.5 / np.maximum(K[i], 0.5)).astype(np.float32), z, p)
        c[i], m[i], r[i], h[i], e[i] = C.c, C.m, C.r, C.h, C.e3
        print("  matière %d : %d texels, %.1f s" % (k, len(i[0]), time.time() - t0), flush=True)
    large = plein.copy()
    Pc.etaler([c, m, r, h, e, K], large, 5)
    for _ in range(5):
        large |= np.roll(large, 1, 0) | np.roll(large, -1, 0) | np.roll(large, 1, 1) | np.roll(large, -1, 1)
    for a in (c, m, r):
        Pc.combler(a, large)
    r = np.clip(r, 0.33, 1)
    k = c.max(-1)
    z = (m > 0.86) & (k < 86 / 255)                                                  # un vrai métal n'est jamais plus sombre que 85
    c[z] *= (86 / 255 / np.maximum(k[z], 1e-3))[:, None]
    c = np.minimum(c, 235 / 255)
    n = Pc.normale(h, K)
    n[M < 0] = (0.5, 0.5, 1.0)
    bord = plein & ~(np.roll(plein, 1, 0) & np.roll(plein, -1, 0) & np.roll(plein, 1, 1) & np.roll(plein, -1, 1))
    n[bord] = (0.5, 0.5, 1.0)
    gris = np.clip(e.max(-1), 0, 1)                                                  # comme le couteau : le maximum de R, V, B ; Roblox multiplie par la carte de couleur
    for nom, a in (("Couleur", c), ("Metal", m), ("Rugosite", r), ("Normale", n), ("Emissif", e), ("Emissif_Gris", gris)):
        if nom in cartes:
            Pc.ecrire(a, os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
            if nom == "Emissif_Gris":
                un_canal(os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
    print("PEINT en %.1f s" % (time.time() - t0), flush=True)
    return dict(c=c, m=m, r=r, e=e, M=M, Q=Q, T=T, noms=noms, planches=planches)


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("-")]
    nom = a[0] if a and a[0] in Pa.NOMS else None
    dos = a[-1] if a and a[-1] not in Pa.NOMS else os.path.join(ICI, "couleurs") if nom else ICI
    peindre(nom, "Andromeda_" + nom if nom else "Andromeda", dos, cartes=("Couleur", "Emissif", "Emissif_Gris") if nom else ("Couleur", "Metal", "Rugosite", "Normale", "Emissif", "Emissif_Gris"),      # une couleur garde le métal, la rugosité et le relief de la base
            pas=2 if "--demi" in sys.argv else 1)
