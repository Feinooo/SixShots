# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau QUICKDRAW : LA PEINTURE. Écrit les 4 cartes 2048 de l'atlas (numpy + OpenImageIO). Pas d'émissif.
Lancer seul : "...\\5.3\\python\\bin\\python.exe" -I -B peindre_quickdraw.py       (ou par build_quickdraw.py)

Pas de cuisson : l'atlas est fait de rectangles, chacun est un PLAN du couteau (un flanc déplié, le dessus, la lame vue de côté...).
La couleur du métal chauffé est calculée dans l'espace (y, z, x) : elle passe d'un pan à l'autre sans couture.
Relief : une hauteur en studs, dont la carte de normales (OpenGL, Y+) est la pente.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_quickdraw as Fo
from formes_quickdraw import doux

RES = 2048
# ------------------------------------------------------------------ ATLAS : nom -> (x, y, densité, a0, a1, b0, b1)
D = 1120
_s = Fo.ABSC[-1] + 0.004
ILES = {
    "flancG": (4, 4, D, -1.056, 0.752, -_s, _s),            # le flanc vu en jeu (x-) : a = y, b = s (peau dépliée)
    "flancD": (4, 370, D, -1.056, 0.752, -_s, _s),
    "dessus": (4, 736, D, -1.056, 0.752, -0.044, 0.044),    # a = y, b = x
    "dessous": (4, 840, D, -1.056, 0.752, -0.044, 0.044),
    "lame": (4, 944, D, -2.316, -0.840, -0.112, 0.112),     # a = y, b = z ; les deux faces de la lame lisent la même
    "poussoir": (1670, 944, 1200, -0.890, -0.640, -0.256, -0.106),
    "tete": (1670, 1140, 1500, -0.040, 0.040, -0.040, 0.040),
    "acier": (1800, 1140, 600, 0, 0.36, 0, 0.18),
    "noir": (4, 1204, 300, 0, 1.60, 0, 0.22),
    "titane": (500, 1204, 600, 0, 0.40, 0, 0.40),           # le bout du manche et le devant du nez (a, b = x + 0,2, z + 0,2)
    "bouche": (760, 1204, 900, -0.10, 0.10, -0.14, 0.14),   # le devant du nez : a = x, b = z
}


def taille(nom):
    x, y, d, a0, a1, b0, b1 = ILES[nom]
    return int(round((a1 - a0) * d)), int(round((b1 - b0) * d))


def uv(nom, a, b):
    x, y, d, a0, a1, b0, b1 = ILES[nom]
    return ((x + (a - a0) * d) / RES, (y + (b - b0) * d) / RES)


def plan(nom):
    x, y, d, a0, a1, b0, b1 = ILES[nom]
    w, h = taille(nom)
    U, V = np.meshgrid((np.arange(w) + 0.5) / d, (np.arange(h) + 0.5) / d)
    return (U + a0).astype(np.float32), (V + b0).astype(np.float32)


# ------------------------------------------------------------------ outils (copiés de peindre_monarch.py)
def rgb(*c):
    return np.array(c, np.float32) / 255


def mel(a, b, t):
    return a + (b - a) * np.clip(t, 0, 1)[..., None]


_G = {}


def bruit(X, Y, g=0):
    if g not in _G:
        _G[g] = np.random.default_rng(900 + g).random((256, 256)).astype(np.float32)
    T = _G[g]
    i, j = np.floor(X).astype(np.int32), np.floor(Y).astype(np.int32)
    u, v = (X - i).astype(np.float32), (Y - j).astype(np.float32)
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    i0, i1, j0, j1 = i & 255, (i + 1) & 255, j & 255, (j + 1) & 255
    return (T[i0, j0] * (1 - u) + T[i1, j0] * u) * (1 - v) + (T[i0, j1] * (1 - u) + T[i1, j1] * u) * v


def fbm(X, Y, n=4, g=0):
    s, a, t = 0, 1.0, 0
    for k in range(n):
        s = s + a * bruit(X * 2 ** k + 7.1 * k, Y * 2 ** k + 3.7 * k, g + k)
        t += a
        a *= 0.5
    return s / t


class Couche:
    def __init__(s, forme):
        s.c = np.zeros(forme + (3,), np.float32)
        s.m, s.r, s.h = (np.zeros(forme, np.float32) for _ in range(3))

    def pose(s, t, c=None, m=None, r=None):
        t = np.clip(t, 0, 1)
        if c is not None:
            s.c = mel(s.c, c, t)
        if m is not None:
            s.m = s.m + (m - s.m) * t
        if r is not None:
            s.r = s.r + (r - s.r) * t
        return s


# ------------------------------------------------------------------ PALETTE (DA §3.3, ajustée sur image)
# la chaleur, de la bouche (la plus chaude) vers le poing : (distance à la bouche, couleur)
CHALEUR = [(-0.05, (214, 172, 96)), (0.080, (206, 156, 72)), (0.118, (172, 108, 62)), (0.150, (138, 68, 70)), (0.190, (120, 50, 112)), (0.270, (100, 52, 150)),
           (0.350, (66, 58, 164)), (0.440, (42, 68, 168)), (0.660, (44, 86, 174)), (0.800, (68, 114, 176)), (0.930, (118, 140, 164)), (1.060, (156, 155, 154)),
           (1.42, (158, 154, 148)), (1.60, (174, 158, 126)), (1.74, (192, 156, 90)), (1.80, (182, 136, 76))]
TITANE, NU = rgb(150, 148, 146), rgb(184, 185, 190)      # titane brut ; titane mis à nu (gravure, usure)
PLAT, PLAT_F, GORGE_, POLI = rgb(150, 156, 166), rgb(136, 143, 154), rgb(92, 99, 112), rgb(220, 224, 231)
ACIER = rgb(150, 156, 168)              # l'acier du poussoir : plus sombre que la DA (188), il devenait une tache blanche au soleil
NOIR = rgb(30, 29, 32)
METAL_T = 0.88                                   # le titane coloré : un peu de couleur mate reste visible à l'ombre


def chaleur(y, z, x, g=0):
    """le métal chauffé : couleur en un point (y, z, x) du couteau"""
    u, v = y * 5.2 + 40, z * 5.2 + x * 6.0 + 40 + g * 9
    # les bords ondulent et s'étirent en langues, comme sur du métal vraiment passé à la flamme
    o = (fbm(u, v, 3, 1) - 0.5) * 0.170 + (fbm(u * 0.9, v * 5.0, 3, 6) - 0.5) * 0.090
    m = y - Fo.Y_BOUCHE + o + 0.10 * np.abs(z)
    P = np.array([p for p, _ in CHALEUR], np.float32)
    K = np.array([c for _, c in CHALEUR], np.float32) / 255
    return np.stack([np.interp(m, P, K[:, i]) for i in range(3)], -1).astype(np.float32), m


def brosse(A, B, graine, long=2.2, fin=330):
    s = 0.55 * bruit(A * long, B * fin, graine) + 0.30 * bruit(A * long * 3, B * fin * 0.45, graine + 1) + 0.15 * bruit(A * 1.1, B * 60, graine + 2)
    return s - 0.5


def flanc(nom, cote):
    Y, S = plan(nom)
    aa = 0.8 / D
    x, z = Fo.deplier(S)
    C = Couche(Y.shape)
    c, m = chaleur(Y, z, cote * x, 0 if cote < 0 else 1)
    s = brosse(S, Y, 20, 3.0, 260)                                                    # brossé en travers, comme un canon poli à la toile
    C.c = c * (1 + 0.07 * s)[..., None]
    C.m[:] = METAL_T
    C.r = 0.385 + 0.05 * s
    C.h = 0.00016 * s
    # --- gravures : le burin traverse la couleur, le titane nu brille ; un trait d'ombre le cerne
    g = np.full(Y.shape, 9.0, np.float32)
    for P, w in Fo.gravures():
        y0, y1, s0, s1 = P[:, 0].min() - 0.05, P[:, 0].max() + 0.05, P[:, 1].min() - 0.05, P[:, 1].max() + 0.05
        i = np.nonzero((Y[0] > y0) & (Y[0] < y1))[0]
        j = np.nonzero((S[:, 0] > s0) & (S[:, 0] < s1))[0]
        q = (slice(j[0], j[-1] + 1), slice(i[0], i[-1] + 1))
        g[q] = np.minimum(g[q], Fo.dist_ligne(Y[q], S[q], P, w))
    et = Fo.etoile()
    dedans = np.zeros(Y.shape, bool)
    for (a, b), (c_, d) in zip(et, np.roll(et, -1, 0)):
        if b != d:
            dedans ^= ((b > S) != (d > S)) & (Y < (c_ - a) * (S - b) / (d - b) + a)
    de = Fo.dist_ligne(Y, S, np.concatenate([et, et[:1]]))
    g = np.minimum(g, np.where(dedans, -de, de))
    plat = 1 - doux(np.abs(S), Fo.S_PLAT - 0.007, Fo.S_PLAT - 0.003)
    t = (1 - doux(g, -aa, aa)) * plat
    ombre = np.exp(-(np.maximum(g, 0) / 0.0050) ** 2) * (1 - t) * plat
    C.c *= (1 - 0.50 * ombre)[..., None]
    C.pose(t, NU, 1.0, 0.35)
    fond = np.clip(-g, 0, 0.012)
    C.h += t * (-0.0030 - 0.16 * fond) + 0.0010 * np.exp(-((g - 0.0025) / 0.0022) ** 2) * plat * (1 - t)
    # --- champ matté au poinçon entre les volutes : on ne le voit que de près
    p = 0.0100
    k = np.floor(Y / p)
    q = np.hypot((Y / p - k - 0.5), ((S / p + 0.5 * (k % 2)) % 1 - 0.5))
    champ = doux(g, 0.0060, 0.0100) * plat * doux(Y, -0.955, -0.945) * (1 - doux(Y, 0.60, 0.63))
    C.h -= 0.00080 * champ * (1 - doux(q, 0.18, 0.40))
    C.c *= (1 - 0.13 * champ * (1 - doux(q, 0.22, 0.42)))[..., None]
    # --- filets : deux traits fins le long du plat, un double anneau derrière le nez
    for y0, l in ((-0.9395, 0.0032), (0.6420, 0.0030)):
        t = np.exp(-((Y - y0) / l) ** 4)
        C.pose(0.85 * t, rgb(70, 58, 60), 0.85, 0.5)
        C.h -= 0.0022 * t
    # --- usure : la couleur est partie sur les arêtes
    us = 0.55 + 0.45 * doux(fbm(Y * 9, S * 9, 3, 30), 0.36, 0.62)
    for a in (Fo.S_PLAT, Fo.S_PAN):
        C.pose(us * np.exp(-((np.abs(S) - a) / 0.0046) ** 2), rgb(212, 212, 214), 1.0, 0.34)
    for (y0, l) in ((Fo.Y_NEZ + 0.007, 0.0040), (Fo.Y_BOUCHE + 0.006, 0.0050), (0.664, 0.0050)):
        C.pose(0.8 * us * np.exp(-((Y - y0) / l) ** 2), rgb(222, 208, 180) if y0 < 0 else rgb(212, 212, 214), 1.0, 0.34)
    # --- lunule sombre autour des vis
    for (y0, s0, r) in Fo.VIS:
        q = np.hypot(Y - y0, S - s0)
        C.c *= (1 - 0.55 * np.exp(-((q - r - 0.003) / 0.0045) ** 2))[..., None]
    # --- la bouche : un peu de suie de chauffe à l'entrée
    C.c *= (1 - 0.18 * (1 - doux(Y, -1.040, -1.005)))[..., None]
    return C


def tranche(nom, cote):
    """dessus (cote -1) et dessous (+1)"""
    Y, X = plan(nom)
    C = Couche(Y.shape)
    c, m = chaleur(Y, np.full_like(Y, cote * Fo.H), X, 0)
    s = brosse(X, Y, 24, 3.0, 260)
    C.c = c * (1 + 0.07 * s)[..., None]
    C.m[:] = METAL_T
    C.r = 0.385 + 0.05 * s
    C.h = 0.00016 * s
    us = 0.55 + 0.45 * doux(fbm(Y * 9, X * 9, 3, 33), 0.36, 0.62)
    C.pose(us * np.exp(-((np.abs(X) - (Fo.E - Fo.C)) / 0.0046) ** 2), rgb(212, 212, 214), 1.0, 0.34)
    if cote < 0:
        # la trace du pouce : le bleu est parti autour de la rainure du poussoir
        y0, y1, l, _ = Fo.RAIN
        q = np.maximum(np.maximum(y0 - Y, Y - y1), np.abs(X) - l)
        C.pose(0.60 * (1 - doux(q, 0.002, 0.020)) * us, NU, 1.0, 0.34)
    else:
        # dessous : cinq crans gravés pour l'index, devant le poing
        for k in range(5):
            y0 = -0.800 + k * 0.062
            t = np.exp(-((Y - y0) / 0.0085) ** 4)
            C.pose(0.8 * t, rgb(92, 88, 96), 0.9, 0.5)
            C.h -= 0.004 * t
    return C


def lame():
    Y, Z = plan("lame")
    aa = 0.8 / D
    C = Couche(Y.shape)
    y = np.clip(Y, -2.2995, -0.85)
    w = Z - Fo.milieu(y)
    h, l = Fo.demi_haut(y), Fo.biseau(y)
    a = np.abs(w)
    s = brosse(Y, Z, 40)
    voile = 0.5 + 0.5 * np.sin(Y * 7.0 + Z * 5.0 + 0.4)
    # plat satiné, sous 183 (vu en jeu : plus clair, il devient blanc sur GRIDLOCK)
    C.c = mel(np.broadcast_to(PLAT, C.c.shape), PLAT_F, doux(w, -0.05, 0.05))
    C.c *= (1 + 0.11 * s + 0.05 * (voile - 0.5))[..., None]
    C.m[:] = 1.0
    C.r = 0.395 + 0.07 * s + 0.03 * (1 - voile)
    C.h = 0.00030 * s
    # gorge : le creux, ses lèvres polies
    g, p = Fo.gorge(y)
    e = np.where(p > 1e-4, a - g, 9.0)
    t = 1 - doux(e, -0.004, 0.001)
    C.pose(t * 0.92, GORGE_ * (1 + 0.10 * s)[..., None], 1.0, 0.44)
    C.pose(0.85 * np.exp(-((e - 0.0016) / 0.0026) ** 2), rgb(206, 211, 220), 1.0, 0.34)
    # biseaux polis, d'un trait net
    b = doux(a, h - l - aa, h - l + aa) * (l > 0.0015)
    s2 = brosse(Z * 0.6 + Y * 0.8, Y, 51, 6, 210)
    C.pose(b, POLI * (1 + 0.04 * s2)[..., None], 1.0, 0.33)
    C.pose(0.55 * np.exp(-((a - (h - l)) / 0.0022) ** 2) * (l > 0.004), rgb(120, 127, 140), 1.0, 0.42)
    C.pose(b * (1 - doux(h - a, 0.003, 0.007)), rgb(233, 237, 242), 1.0, 0.33)
    # ricasso : un filet, et le bleu de chauffe léger qui remonte de la bouche
    t = np.exp(-((Y + 1.078) / 0.0030) ** 4)
    C.pose(0.8 * t, rgb(86, 90, 102), 0.9, 0.5)
    C.h -= 0.0016 * t
    C.pose(0.55 * doux(Y, -1.074, -1.050), rgb(196, 160, 92), 1.0, 0.38)
    C.r = np.maximum(C.r, 0.325)
    return C


def poussoir():
    Y, Z = plan("poussoir")
    C = Couche(Y.shape)
    s = brosse(Y * 0.7 + Z * 0.7, Z - Y, 60, 3, 240)
    C.c[:] = ACIER
    C.c *= (1 + 0.09 * s)[..., None]
    C.m[:] = 1.0
    C.r = 0.375 + 0.05 * s
    C.h = 0.0002 * s
    c = np.array(Fo.poussoir())
    d = Fo.dist_ligne(Y, Z, np.concatenate([c, c[:1]]))
    C.pose(0.75 * np.exp(-(d / 0.0040) ** 2), rgb(214, 219, 227), 1.0, 0.33)
    C.c *= (1 - 0.45 * doux(Z, -0.140, -0.130))[..., None]
    return C


def tete():
    A, B = plan("tete")
    q, an = np.hypot(A, B), np.arctan2(B, A)
    C = Couche(A.shape)
    s = 0.6 * bruit(q * 900, an * 1.2, 70) + 0.4 * bruit(q * 420, an * 2.5, 71) - 0.5
    C.c[:] = rgb(186, 191, 200)
    C.c = C.c * (1 + 0.07 * s)[..., None]
    C.c = mel(C.c, rgb(222, 226, 232), 0.6 * np.exp(-((q - 0.0205) / 0.0020) ** 2))
    C.m[:] = 1
    C.r = 0.36 + 0.05 * s
    return C


def uni(nom, c, m, r, var=0.06, g=80):
    A, B = plan(nom)
    C = Couche(A.shape)
    n = fbm(A * 12, B * 12, 4, g) - 0.5
    C.c[:] = c
    C.c = C.c * (1 + 2 * var * n)[..., None]
    C.m[:] = m
    C.r = r + 0.06 * n
    return C


def bout():
    """le talon du manche : la même chauffe douce que les flancs à cet endroit"""
    A, B = plan("titane")
    C = Couche(A.shape)
    c, _ = chaleur(np.full_like(A, 0.70), B - 0.2, A - 0.2, 0)
    s = brosse(A, B, 84)
    C.c = c * (1 + 0.07 * s)[..., None]
    C.m[:] = 1
    C.r = 0.385 + 0.05 * s
    return C


def bouche():
    A, B = plan("bouche")
    C = Couche(A.shape)
    c, _ = chaleur(np.full_like(A, -1.04), B, A, 0)
    C.c = c * 0.92
    C.m[:] = 1
    C.r[:] = 0.38
    q = np.maximum(np.abs(A) - Fo.CAV_X, np.abs(B) - Fo.CAV_Z)
    C.pose(1 - doux(q, 0.001, 0.005), rgb(60, 52, 48), 0.7, 0.5)
    return C


def normale(h, d, force=1.0):
    gy, gx = np.gradient(h.astype(np.float64) * d * force)
    n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return (n * 0.5 + 0.5).astype(np.float32)


def ecrire(a, f):
    import OpenImageIO as oiio
    a = np.clip(a, 0, 1).astype(np.float32)
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, 2)
    a = np.ascontiguousarray(a[::-1])
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    if not b.write(f):
        raise RuntimeError(b.geterror())


def peindre(dossier=ICI):
    t0 = time.time()
    couches = {"flancG": lambda: flanc("flancG", -1), "flancD": lambda: flanc("flancD", 1), "dessus": lambda: tranche("dessus", -1), "dessous": lambda: tranche("dessous", 1),
               "lame": lame, "poussoir": poussoir, "tete": tete, "acier": lambda: uni("acier", ACIER, 1.0, 0.38), "noir": lambda: uni("noir", NOIR, 0.0, 0.75),
               "titane": bout, "bouche": bouche}
    K, M, R, N = np.zeros((RES, RES, 3), np.float32), np.ones((RES, RES), np.float32), np.full((RES, RES), 0.45, np.float32), np.zeros((RES, RES, 3), np.float32)
    K[:] = TITANE
    N[:] = (0.5, 0.5, 1.0)
    pris = np.zeros((RES, RES), bool)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        faites = {n: ex.submit(f) for n, f in couches.items()}
        faites = {n: f.result() for n, f in faites.items()}
    for nom, C in faites.items():
        x, y = ILES[nom][:2]
        w, h = taille(nom)
        assert x + w <= RES and y + h <= RES, (nom, x + w, y + h)
        z = (slice(y, y + h), slice(x, x + w))
        assert not pris[z].any(), "l'île %s en recouvre une autre" % nom
        pris[z] = True
        K[z], M[z], R[z] = np.clip(C.c, 0, 1), np.clip(C.m, 0, 1), np.clip(C.r, 0.32, 1)
        N[z] = normale(C.h, ILES[nom][2])
        # 4 px de marge autour de chaque île : jamais la couleur du voisin sur un bord
        for a in (K, M, R, N):
            for d in range(1, 4):
                if y - d >= 0: a[y - d, x:x + w] = a[y, x:x + w]
                if y + h - 1 + d < RES: a[y + h - 1 + d, x:x + w] = a[y + h - 1, x:x + w]
    s = M > 0.86                                                                      # métal : jamais plus sombre que 86
    k = K.max(-1)
    K[s & (k < 86 / 255)] *= (86 / 255 / np.maximum(k[s & (k < 86 / 255)], 1e-3))[:, None]
    for nom, a in (("Couleur", K), ("Metal", M), ("Rugosite", R), ("Normale", N)):
        ecrire(a, os.path.join(dossier, "Quickdraw_%s.png" % nom))
    print("PEINT en %.1f s, atlas rempli à %.0f %%" % (time.time() - t0, 100 * pris.mean()), flush=True)


if __name__ == "__main__":
    peindre()
