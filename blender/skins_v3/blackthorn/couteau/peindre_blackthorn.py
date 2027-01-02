# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau BLACKTHORN : LA PEINTURE. Écrit les cartes 2048 (numpy + OpenImageIO), moins d'une minute.
  python.exe -I -B peindre_blackthorn.py            la base : Blackthorn_Couleur / _Metal / _Rugosite / _Normale / _Emissif / _Emissif_Gris.png
  python.exe -I -B peindre_blackthorn.py couleurs [noms]   les couleurs : couleurs/K_Blackthorn_<Nom>_Couleur.png (et _Metal quand il change)
Les matières sont dans matieres_blackthorn.py (communes avec le Sheriff), les formes dans formes_blackthorn.py : ici, on dit seulement où va quoi.

On relit _cache/ (cuire_blackthorn.py) : pour chaque texel, sa place exacte sur le couteau, sa normale, sa matière, son ombre et ses arêtes.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_blackthorn as F
import matieres_blackthorn as Mt
from matieres_blackthorn import BASE, Couche, rgb, doux, bande, bruit, fbm, vol
RES = 2048
LAME, NOIR, MICARTA, SOIE, BOULON = range(5)
GARDE, MANCHE, BOULONS, POMMEAU = 1, 2, 3, 4         # numéros de pièce (ordre de build_blackthorn.PIECES)


# ------------------------------------------------------------------ rasterisation de l'atlas
def rasteriser(D):
    P, N = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES, 3), np.float32)
    M, Q, K = np.full((RES, RES), -1, np.int8), np.zeros((RES, RES), np.int8), np.zeros((RES, RES), np.float32)
    B = np.full((RES, RES), -9.0, np.float32)
    for uv, p, n, m, q, d in zip(D["uv"] * RES, D["pos"], D["nor"], D["mat"], D["piece"], D["dens"]):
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
        M[z][k], Q[z][k], K[z][k] = m, q, d
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9
    return P, N, M, Q, K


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
    """le vide prend la couleur moyenne des dessins voisins : aux petites tailles, aucun bord ne tire vers le noir"""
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


# ------------------------------------------------------------------ LA LAME
def _brosse(y):
    """la ligne que suit le brossé du plat : le milieu entre l'arête du biseau et le dos, sans les angles"""
    t = np.linspace(-2.6, -0.5, 421)
    b = F.arete_biseau(np.clip(t, -2.3, -0.95))
    d = np.where(t < -1.69, F.arete_contre(np.clip(t, -2.15, -1.70)), -0.10)
    m = 0.5 * (b + d)
    g = np.exp(-(np.arange(-60, 61) / 26.0) ** 2)
    return np.interp(y, t, np.convolve(np.pad(m, 60, mode="edge"), g / g.sum(), "valid")).astype(np.float32)


_pl = np.array(F.PLONGEE)
_C = F.contour_lame()
L_FIL = 0.0155                                       # largeur du fil poli


def p_lame(P, N, ao, ar, aa, Q, V):
    y, z = P[:, 1], P[:, 2]
    plan = P[:, 1:3]
    face = np.abs(N[:, 0])
    dessus = face > 0.28
    a = F.arete_biseau(y).astype(np.float32)
    E = F.fil(np.minimum(y, F.FIL[-1][0])).astype(np.float32)
    haut = F.haut_clip(y).astype(np.float32)
    yp = np.interp(z, _pl[:, 1], _pl[:, 0]).astype(np.float32)
    bis = doux(z - a, -aa, aa) * doux(yp - y, -aa, aa)
    cz = np.where(y < F.JOINT[0], a, F.arete_contre(np.minimum(y, F.DOS_PIC[-1][0]))).astype(np.float32)
    con = doux(cz - z, -aa, aa) * (1 - bis) * (y < F.DOS_PIC[-1][0] + 0.002)
    meule = F.dedans(plan, np.concatenate([np.array(F.MEULE), np.array([(-0.91, -0.2), (-1.595, -0.2)])])) * 1.0
    d_bord = F.distance(plan, _C[0])                 # distance au contour (usure)
    d_dos = np.where((y > -1.69) & (z < 0), d_bord, 9)
    # --- le plat noirci : l'usure vient des arêtes, du dos, de la pointe
    pres = lambda d, l: np.exp(-np.maximum(d, 0) / l)
    u = 0.62 * pres(np.abs(z - a), 0.0055) + 0.46 * pres(np.abs(z - cz) + 9 * (y > -1.69), 0.0075) + 0.50 * pres(d_dos, 0.0070) + 0.34 * pres(d_bord, 0.006) + 0.26 * doux(-y, 1.70, 2.15)
    C = Mt.acier_noirci(y, z - (_brosse(np.minimum(y, -1.40)) - _brosse(np.float32(-1.40))), ao, ar, V, np.clip(u, 0, 1))
    if V["lame"] == "trempe":
        d = np.clip((a - z) / 0.15, 0, 1)            # la chaleur vient du biseau : violet contre l'arête, bleu, puis l'acier noir
        k = 0.15 + 0.85 * d
        Mt.trempe(C, k, y, z, (0.92 * (1 - 0.72 * doux(d, 0.35, 0.85)) * (1 - 0.70 * doux(y, -1.02, -0.90)))[:, None], teintes=V.get("teintes", Mt.TREMPE))
    # un reflet doux qui traverse le plat : la lame ne devient jamais un trou noir
    C.pose(0.42 * np.exp(-np.maximum(a - z, 0) / 0.020) * (1 - doux(y, -1.10, -0.96)) * (1 - bis), rgb(V["plat_clair"]))      # le halo clair le long du biseau (photo)
    refl = np.exp(-((y + 1.20 + 0.7 * z) / 0.16) ** 2) + 0.75 * np.exp(-((y + 1.86 + 0.7 * z) / 0.10) ** 2)
    C.c *= (1 + 0.20 * refl)[:, None]
    C.pose(0.55 * doux(-y, 1.60, 2.00) * (1 - bis), rgb(V["plat_clair"]))               # la pointe, plus passée (photo : 76 contre 60 au talon)
    # --- la facette meulée des dents
    sm = bruit(y * 210, (z + 0.07) * 24, 25) - 0.5
    C.pose(meule * 0.92, rgb(V["dent"]) * (1 + 0.22 * sm)[:, None], V["metal_biseau"], 0.40)
    C.h = C.h * (1 - meule) + 0.00022 * sm * meule
    C.pose(0.75 * meule * doux(-z, 0.103, 0.117), rgb(V["dent_pic"]), None, 0.37)
    C.pose(0.55 * meule * (1 - doux(z + 0.0715, -0.006, 0.0)) * (1 - doux(-z, 0.074, 0.082)), rgb(V["plat_sombre"]), None, None)
    # --- la gorge : un V, un flanc clair, un flanc sombre
    g = z - F.gorge(y)
    l = F.L_GORGE * np.clip((y - F.GORGE[0][0]) / 0.030, 0, 1)
    dans = (y > F.GORGE[0][0]) * 1.0
    C.pose(dans * bande(g, -1.1 * l, -0.35 * l, aa), rgb(V["gorge_sombre"]), None, 0.50)
    C.pose(dans * bande(g, -0.35 * l, 1.25 * l, aa), rgb(V["gorge_clair"]), 0.40, 0.36)
    # --- le grand biseau
    f = np.clip((z - a) / np.maximum(E - a, 1e-3), 0, 1)
    B = Mt.biseau_clair(y, f, ao, V)
    if V["lame"] == "trempe":
        Mt.trempe(B, 0.30 * (1 - f), y, z, 0.16 + 0.44 * (1 - doux(f, 0.0, 0.55))[:, None], V.get("teintes", Mt.TREMPE))
    C.melange(B, bis)
    C.pose(0.65 * (1 - bis) * (1 - con) * (1 - doux(np.abs(z - a + 0.0016), 0.0008, 0.0030)) * (y < F.BISEAU[-1][0]) * (y > F.JOINT[0]), rgb(V["eclat"]), None, 0.37)      # l'arête haute : un trait de lumière
    # --- le contre-tranchant, poli
    sc = bruit(y * 60, (z - haut) * 130, 27) - 0.5
    C.pose(con, rgb(V["contre"]) * (1 + 0.10 * sc)[:, None], 0.50, 0.345)
    C.h = C.h * (1 - con) + 0.00018 * sc * con
    C.pose(0.60 * (1 - con) * (1 - bis) * (1 - doux(np.abs(z - cz - 0.0014), 0.0008, 0.0028)) * (y < F.DOS_PIC[-1][0]) * (y > F.JOINT[0]), rgb(V["eclat"]), None, 0.37)
    # --- la plongée, au talon
    p2 = np.array(F.PLONGEE2)
    y2 = np.interp(z, p2[:, 1], p2[:, 0])
    C.pose(bande(y, yp, y2, aa) * (z > _pl[0, 1]) * (z < 0.137), rgb(V["plongee"]), V["metal_biseau"], 0.38)
    # --- notre marque
    en = lambda d: F.marque_encre((y - F.MARQUE[0]) / F.R_MARQUE, (z + d - F.MARQUE[1]) / F.R_MARQUE, aa / F.R_MARQUE) * (1 - bis) * dessus
    Mt.graver(C, en(0), V, pente=en(0.0016) - en(-0.0016))      # z- = le dos : dans le dessin comme à l'écran, le jour vient du tranchant
    # --- le fil poli, les chanfreins, les tranches
    pente = np.gradient(F.fil(np.linspace(-2.3, -0.93, 400)), np.linspace(-2.3, -0.93, 400))
    loin = (E - z) / np.hypot(1, np.interp(y, np.linspace(-2.3, -0.93, 400), pente))
    lf = np.minimum(L_FIL, 0.19 * np.maximum(E - haut, 0.004))
    fil = bis * dessus * (1 - doux(loin, lf - aa, lf + aa))
    C.pose(fil, rgb(V["fil"]), 0.34, 0.33)
    cote = np.hypot(N[:, 1], N[:, 2])
    chf = dessus * doux(cote, 0.55, 0.66) * (1 - bis) * (1 - bande(y, yp, y2, aa)) * (1 - dans * (np.abs(g) < F.L_GORGE + aa))
    C.pose(0.60 * chf * (0.5 + 0.9 * fbm(y * 30, z * 30, 3, 29)), rgb(V["dent_pic"]) * 0.92, None, 0.40)
    st = bruit(P[:, 0] * 900, (y + z) * 3, 28) - 0.5
    C.pose(~dessus * 1.0, rgb(V["tranche"]) * (1 + 0.16 * st)[:, None], V["metal_plat"], 0.44)
    C.pose(~dessus * (z > 0) * (y < F.FIL[-1][0] + 0.002), rgb(V["fil"]), 0.6, 0.33)
    C.h *= 1 - np.clip(fil, 0, 1)
    # quelques rayures de travail
    r = Mt.rayures(y, z, (-2.2, -0.8, -0.10, 0.15), 77, 26, 0.10, 0.00045) * dessus
    C.pose(0.34 * r, rgb(V["eclat"]), None, 0.42)
    _R["biseau_f"], _R["biseau_m"] = f, bis * dessus
    return C


# ------------------------------------------------------------------ GARDE, POMMEAU, MANCHE, BOULONS
def p_noir(P, N, ao, ar, aa, Q, V):
    y, z = P[:, 1], P[:, 2]
    plan = P[:, 1:3]
    g = Q == GARDE
    frotte = np.zeros(len(y), np.float32)
    frotte[g] = 0.80 * np.exp(-F.distance(plan[g], F.GARDE) / 0.014) * (np.abs(N[g, 0]) > 0.3) + 0.35 * doux(np.abs(z[g] - 0.04), 0.14, 0.24)
    p = Q == POMMEAU
    bord = F.distance(plan[p], F.POMMEAU)
    frotte[p] = 0.42 * bande(bord, 0.006, 0.026, 0.008) * (np.abs(N[p, 0]) > 0.25) + 0.40 * doux(z[p], 0.15, 0.20)
    C = Mt.noir_mat(P, ao, ar, V, frotte)
    # le pommeau : la gorge parallèle au talon, et le filetage du téton
    fond = np.interp(z, [-0.09, 0.0, 0.05, 0.14, 0.2], [0.452, 0.465, 0.470, 0.477, 0.470])
    d = fond - y - 0.062
    s = p & (y < 0.47) & (np.abs(N[:, 0]) > 0.5)
    C.pose(s * (1 - doux(np.abs(d), 0.0020, 0.0042)), rgb(V["noir_creux"]), None, 0.60)
    C.pose(0.60 * s * (1 - doux(np.abs(d - 0.0060), 0.0012, 0.0036)), rgb(V["noir_arete"]), None, 0.42)
    C.h -= 0.0012 * s * (1 - doux(np.abs(d), 0.0015, 0.0045))
    r = np.hypot(P[:, 0], z - F.TETON["z"])
    t = p & (y > F.TETON["ecrou"][0] + 0.0005) & (r < F.TETON["filet"][1] + 0.002) & (np.abs(N[:, 1]) < 0.9)
    k = 0.5 + 0.5 * np.sin(2 * np.pi * (y / 0.0062))
    C.pose(t * k * 0.9, rgb(V["noir_arete"]), 0.6, 0.40)
    C.h += t * 0.0012 * k
    return C


_nz = F.fonction([(z, y) for y, z in F.NEZ])


def p_micarta(P, N, ao, ar, aa, Q, V):
    y, z = P[:, 1], P[:, 2]
    a, b = F.micarta_bords(y)
    m = 0.5 * (a + b)
    t = z + np.sign(z - m) * 0.8 * np.maximum(0.072 - np.abs(P[:, 0]), 0)      # la toile se déroule sur l'arrondi
    nez = y - _nz(z)
    frotte = 0.75 * np.exp(-np.maximum(nez - 0.004, 0) / 0.013) + 0.34 * np.exp(-np.abs(z - a) / 0.010) + 0.20 * np.exp(-np.abs(b - z) / 0.008)
    C = Mt.micarta(y, t, np.abs(P[:, 0]), ao, np.maximum(ar, frotte), V)
    w = np.clip((z - a) / np.maximum(b - a, 1e-3), 0, 1)          # le galbe de la photo : clair au dos, plus sombre vers les doigts, clair au nez
    C.c *= (1 + 0.13 * (1 - doux(w, 0.05, 0.42)) - 0.15 * doux(w, 0.45, 0.80) * doux(nez, 0.05, 0.12) + 0.10 * (1 - doux(nez, 0.02, 0.11)))[:, None]
    # le creux de l'index : bord franc (relief), ombre sous le bord haut, arête claire devant
    c1, c2 = F.creux_index(y, z, 1.0), F.creux_index(y, z, 2.2)
    C.h += -F.PROF_INDEX * (c1 - c2)
    e = 0.004
    gy, gz = (F.creux_index(y + e, z) - F.creux_index(y - e, z)) / (2 * e), (F.creux_index(y, z + e) - F.creux_index(y, z - e)) / (2 * e)
    C.pose(0.80 * np.clip(gz / 60, 0, 1) + 0.30 * c1, rgb(V["micarta_creux"]), None, 0.80)
    C.pose(0.32 * np.clip((F.creux_index(y + 0.010, z) - F.creux_index(y, z)) * 1.6, 0, 1) * (gy > 0), rgb(V["micarta_arete"]), None, None)
    # l'ombre des boulons dans la toile, et du pommeau, de la garde
    for c in F.BOULONS:
        r = np.hypot(y - c[0], z - c[1])
        C.pose(0.60 * (1 - doux(r, F.R_BOULON, F.R_BOULON + 0.014)), rgb(V["micarta_creux"]) * 0.7, None, 0.82)
    C.pose(0.55 * (1 - doux(0.2975 - y, 0.0, 0.030)), rgb(V["micarta_creux"]) * 0.7, None, None)
    return C


def p_soie(P, N, ao, ar, aa, Q, V):
    C = Couche(len(P), rgb(V["soie"]), 0.55, 0.43)
    s = bruit(P[:, 1] * 4, P[:, 0] * 500 + P[:, 2] * 90, 81) - 0.5
    C.c *= (1 + 0.20 * s)[:, None]
    C.r += 0.06 * s
    C.pose(0.8 * doux(ar + 0.4 * (vol(P, 50, 2, 83) - 0.5), 0.25, 0.75), rgb(V["soie_arete"]), None, 0.38)
    C.pose(0.5 * (1 - doux(ao, 0.1, 0.6)), rgb(V["noir_creux"]), None, 0.55)
    return C


def p_boulon(P, N, ao, ar, aa, Q, V):
    y, z = P[:, 1], P[:, 2]
    i = np.hypot(y - F.BOULONS[0][0], z - F.BOULONS[0][1]) < np.hypot(y - F.BOULONS[1][0], z - F.BOULONS[1][1])
    c = np.where(i[:, None], np.array(F.BOULONS[0]), np.array(F.BOULONS[1]))
    an = np.radians(np.where(i, 25.0, -38.0))
    u, v = (y - c[:, 0]) / F.R_BOULON, (z - c[:, 1]) / F.R_BOULON
    return Mt.boulon(u * np.cos(an) + v * np.sin(an), -u * np.sin(an) + v * np.cos(an), np.abs(N[:, 0]), ao, V)


# ------------------------------------------------------------------ PROGRAMME
def normale(h, K):
    gy, gx = np.gradient(h.astype(np.float32))
    n = np.stack([-gx * K, -gy * K, np.ones_like(gx)], -1)
    n[..., :2] = np.clip(n[..., :2], -1.0, 1.0)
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


def relire():
    if not _R:
        ch = lambda n: os.path.join(ICI, "_cache", n)
        P, N, M, Q, K = rasteriser(np.load(ch("geo.npz")))
        ao, ar = np.load(ch("ombre.npy")).astype(np.float32) / 255, np.load(ch("arete.npy")).astype(np.float32) / 255
        for a in (ao, ar):                                                           # on efface le grain de la cuisson
            a[...] = sum(np.roll(a, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
        _R.update(P=P, N=N, M=M, Q=Q, K=K, ao=ao, ar=ar)
    return [_R[k] for k in ("P", "N", "M", "Q", "K", "ao", "ar")]


BRAISE = ((150, 14, 4), (226, 52, 10), (255, 122, 34), (255, 176, 84))      # de l'arête haute au fil : du rouge sombre à l'orange clair


def emissif(i, f, m, dossier, prefixe):
    """le biseau seul : plus chaud vers le fil, avec des nuances de forge. Éteint au repos : c'est EmissiveStrength qui l'allume."""
    P = _R["P"][i]
    k = np.clip(f + 0.34 * (fbm(P[:, 1] * 8, P[:, 2] * 12, 3, 91) - 0.5), 0, 1)
    x = np.linspace(0, 1, len(BRAISE))
    c = np.stack([np.interp(k, x, [q[j] / 255 for q in BRAISE]) for j in range(3)], 1)
    bouts = doux(P[:, 1], -2.31, -2.22) * (1 - doux(P[:, 1], -1.02, -0.925))      # il s'éteint au talon et tout au bout
    g = m * bouts * (0.16 + 0.84 * doux(k, 0.02, 0.85))
    E, G = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32)
    E[i], G[i] = c * g[:, None], g
    for _ in range(4):                               # un petit débord, pour les tailles réduites
        for a in (E, G):
            v = np.maximum.reduce([np.roll(a, d, (0, 1)) for d in ((0, 1), (0, -1), (1, 0), (-1, 0))])
            vide = _R["M"] < 0
            a[vide] = np.maximum(a, v)[vide]
    ecrire(E, os.path.join(dossier, prefixe + "_Emissif.png"))
    ecrire(G, os.path.join(dossier, prefixe + "_Emissif_Gris.png"), 1)


def peindre(V=BASE, dossier=ICI, prefixe="Blackthorn", cartes=("Couleur", "Metal", "Rugosite", "Normale", "Emissif")):
    t0 = time.time()
    P, N, M, Q, K, ao, ar = relire()
    plein = M >= 0
    c, m, r, h = np.zeros((RES, RES, 3), np.float32), np.zeros((RES, RES), np.float32), np.full((RES, RES), 0.5, np.float32), np.zeros((RES, RES), np.float32)
    for k, f in ((LAME, p_lame), (NOIR, p_noir), (MICARTA, p_micarta), (SOIE, p_soie), (BOULON, p_boulon)):
        i = np.nonzero(M == k)
        C = f(P[i], N[i], ao[i], ar[i], 0.8 / float(np.median(K[i])), Q[i], V)
        c[i], m[i], r[i], h[i] = C.c, C.m, C.r, C.h
        if k == LAME and "Emissif" in cartes:
            emissif(i, _R["biseau_f"], _R["biseau_m"], dossier, prefixe)
    K = K.copy()
    large = plein.copy()
    etaler([c, m, r, h, K], large, 6)
    for a in (c, m, r):
        combler(a, large)
    r = np.clip(r, 0.32, 1)                          # piège de Roblox : jamais sous 0,32
    for nom, a in (("Couleur", c), ("Metal", m), ("Rugosite", r)):
        if nom in cartes:
            ecrire(a, os.path.join(dossier, "%s_%s.png" % (prefixe, nom)))
    if "Normale" in cartes:
        n = normale(h, K)
        bord = plein & ~(np.roll(plein, 1, 0) & np.roll(plein, -1, 0) & np.roll(plein, 1, 1) & np.roll(plein, -1, 1))
        n[bord | ~plein] = (0.5, 0.5, 1.0)
        ecrire(n, os.path.join(dossier, "%s_Normale.png" % prefixe))
    print("PEINT %s en %.1f s (atlas rempli à %.0f %%)" % (prefixe, time.time() - t0, 100 * plein.mean()), flush=True)
    return c, m, r


if __name__ == "__main__":
    if "couleurs" in sys.argv:
        import palettes_blackthorn as Pal
        noms = sys.argv[sys.argv.index("couleurs") + 1:] or list(Pal.COULEURS)
        for n in noms:
            V = {**BASE, **Pal.COULEURS[n]["peinture"]}
            peindre(V, os.path.join(ICI, "couleurs"), "K_Blackthorn_" + n, ("Couleur", "Metal") if Pal.COULEURS[n].get("metal") else ("Couleur",))
    else:
        peindre()
