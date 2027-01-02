# -*- coding: utf-8 -*-
"""
ANDROMEDA v3 : LE CIEL. Une seule fonction du plan (u, v) du couteau : la lame et l'anneau la lisent au même endroit. numpy seul.
  ciel(U, V, pal) -> couleur (n, 3) et lueur (n, 3), 0..1
La structure est dessinée, pas tirée au sort : un noyau au plus large de la lame ; un GRAND BRAS qui en sort, passe du côté du dos et suit la courbe de la lame jusqu'à la pointe ;
son jumeau qui part vers la garde ; deux bras pâles entre les deux ; un arc qui fait le tour de l'anneau. Chaque point connaît sa place le long du bras (l) et en travers (d) :
les filaments et les bandes de poussière suivent donc le bras.
  python.exe -I -B ciel_andromeda.py <sortie.png> [Couleur...]      le ciel à plat, pour régler sans Blender
"""
import os, sys, math
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import numpy as np
import formes_andromeda as Fo, palettes_andromeda as Pa
from formes_andromeda import doux
rgb = lambda c: np.array(c, np.float32) / 255
_G = {}


def bruit(X, Y, g=0):
    if g not in _G:
        _G[g] = np.random.default_rng(700 + g).random((256, 256)).astype(np.float32)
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


def crete(X, Y, n=4, g=0):
    """bruit en filaments : clair sur des lignes fines"""
    s, a, t = 0, 1.0, 0
    for k in range(n):
        s = s + a * (1 - np.abs(2 * bruit(X * 2 ** k + 5.3 * k, Y * 2 ** k + 9.1 * k, g + k) - 1)) ** 2
        t += a
        a *= 0.5
    return s / t


# ------------------------------------------------------------------ LES BRAS
R0 = 0.300                                          # le rayon du disque (studs)
C0 = np.asarray(Fo.NOYAU, float)
_m = lambda s: Fo.lame_point(np.array([s]), 0.5 * Fo.lame_bords(np.array([s]))[3])[0]
PHI = math.atan2(*(_m(Fo.S_NOYAU + 0.02) - _m(Fo.S_NOYAU - 0.02))[::-1])         # la direction de la lame au noyau
TAN = math.tan(math.radians(21.0))                  # l'ouverture des bras


def _place(s, t):
    """un point de la lame : s le long, t en travers (0 au fil, 1 au dos)"""
    w = Fo.lame_bords(np.array([s]))[3]
    return Fo.lame_point(np.array([s]), t * w)[0]


def _spirale(fin, r0, r1, n=34):
    """spirale logarithmique, sens inverse des aiguilles d'une montre ; elle arrive à l'angle « fin » quand r = r1"""
    r = np.exp(np.linspace(math.log(r0), math.log(r1), n)) * R0
    a = fin + np.log(r / (r1 * R0)) / TAN
    return [C0 + k * np.array([math.cos(b), math.sin(b)]) for k, b in zip(r, a)]


def _arc(r, a0, a1, n=40):
    return [np.array([r * math.cos(math.radians(a)), r * math.sin(math.radians(a))]) for a in np.linspace(a0, a1, n)]


def _serre(P, pas=0.012):
    P = Fo.courbe(P, 8)
    l = Fo.longueur(P)
    t = np.linspace(0, l[-1], int(l[-1] / pas) + 2)
    return np.stack([np.interp(t, l, P[:, k]) for k in (0, 1)], 1)


_rm = 0.5 * (Fo.R_TROU + Fo.R_EXT)
BRAS = [                                            # (ligne, largeur selon l'avancée 0..1, force selon l'avancée)
    dict(P=_serre(_spirale(PHI - math.pi / 2, 0.10, 0.74) + [_place(0.400, 0.72), _place(0.470, 0.62), _place(0.560, 0.52), _place(0.660, 0.48), _place(0.760, 0.50), _place(0.860, 0.52), _place(0.930, 0.52), _place(1.0, 0.5)]),
         w=[(0, 0.020), (0.15, 0.036), (0.30, 0.060), (0.45, 0.088), (0.62, 0.090), (0.78, 0.062), (0.90, 0.034), (1.0, 0.012)], f=[(0, 0.7), (0.15, 1.0), (0.45, 1.0), (0.70, 0.88), (0.90, 0.75), (1.0, 0.55)], g=10),
    dict(P=_serre(_spirale(PHI + math.pi / 2, 0.10, 0.76) + [_place(0.105, 0.28), _place(0.030, 0.42), _place(-0.06, 0.56)]),
         w=[(0, 0.020), (0.25, 0.038), (0.55, 0.062), (0.80, 0.078), (1.0, 0.070)], f=[(0, 0.7), (0.25, 1.0), (0.65, 0.95), (1.0, 0.45)], g=20),
    dict(P=_serre(_spirale(PHI + math.radians(40), 0.30, 1.05)), w=[(0, 0.016), (0.5, 0.030), (1.0, 0.040)], f=[(0, 0.0), (0.25, 0.55), (0.7, 0.50), (1.0, 0.0)], g=30),
    dict(P=_serre(_spirale(PHI + math.radians(228), 0.30, 1.05)), w=[(0, 0.016), (0.5, 0.030), (1.0, 0.040)], f=[(0, 0.0), (0.25, 0.55), (0.7, 0.50), (1.0, 0.0)], g=40),
    dict(P=_serre(_arc(_rm + 0.004, 30, 300)), w=[(0, 0.030), (0.5, 0.036), (1.0, 0.030)], f=[(0, 0.55), (0.2, 0.95), (0.6, 0.90), (1.0, 0.25)], g=50),
]


def suivre(U, V, P):
    """(l, d, avancée) : place le long de la ligne, distance signée (+ = à droite de la marche, le dehors d'une spirale qui tourne à gauche), avancée 0..1"""
    a, b = P[:-1], P[1:]
    t = b - a
    L = np.hypot(*t.T)
    c = np.concatenate([[0], np.cumsum(L)])
    l, d = np.empty(len(U), np.float32), np.empty(len(U), np.float32)
    for k in range(0, len(U), 20000):
        x, y = U[k:k + 20000, None] - a[None, :, 0], V[k:k + 20000, None] - a[None, :, 1]
        s = np.clip((x * t[:, 0] + y * t[:, 1]) / L ** 2, 0, 1)
        r = (x - s * t[:, 0]) ** 2 + (y - s * t[:, 1]) ** 2
        i = r.argmin(1)
        j = np.arange(len(i))
        l[k:k + 20000] = c[i] + s[j, i] * L[i]
        d[k:k + 20000] = np.sqrt(r[j, i]) * np.where(x[j, i] * t[i, 1] - y[j, i] * t[i, 0] > 0, 1, -1)
    return l, d, l / c[-1]


interp = lambda x, T: np.interp(x, [a for a, _ in T], [b for _, b in T]).astype(np.float32)


def rampe(x, pts):
    return np.stack([np.interp(x, [a for a, _ in pts], [b[j] for _, b in pts]) for j in range(3)], 1).astype(np.float32)


# les nébuleuses : (s ou anneau, place en travers, longueur, largeur, force), dans la lame ; puis dans l'anneau (u, v, rayon, force)
NEB = [(0.110, 0.80, 0.085, 0.16, 0.9), (0.440, 0.20, 0.090, 0.15, 1.0), (0.560, 0.84, 0.075, 0.13, 0.85), (0.690, 0.24, 0.065, 0.16, 0.95), (0.840, 0.60, 0.050, 0.24, 0.7)]
_an = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))      # sur l'anneau : rayon, angle (0 = vers la lame, 90 = vers les doigts)
NEB_A = [(*_an(0.262, 172), 0.070, 1.0), (*_an(0.290, 238), 0.080, 0.95), (*_an(0.290, 62), 0.070, 0.85), (*_an(0.300, 318), 0.060, 0.7), (*_an(0.375, 180), 0.050, 0.8)]
GRANDES = [(0.060, 0.70, 0.0115), (0.085, 0.16, 0.0105), (0.165, 0.90, 0.0125), (0.300, 0.12, 0.0135), (0.385, 0.40, 0.0120), (0.430, 0.90, 0.0115), (0.505, 0.24, 0.0140), (0.575, 0.66, 0.0115), (0.625, 0.20, 0.0105),
           (0.665, 0.80, 0.0125), (0.745, 0.34, 0.0110), (0.815, 0.70, 0.0100), (0.885, 0.42, 0.0085)]
GRANDES_A = [(*_an(0.286, 207), 0.0110), (*_an(0.288, 103), 0.0120), (*_an(0.288, 40), 0.0110), (*_an(0.290, 274), 0.0120), (*_an(0.286, 344), 0.0105), (*_an(0.352, 178), 0.0085)]


def proche(U, V):
    """(s, t) : place le long et en travers de la lame, pour n'importe quel point du plan"""
    S = np.linspace(-0.06, 1, 420)
    f, d, _, _ = Fo.lame_bords(S)
    m = 0.5 * (f + d)
    s = np.empty(len(U), np.float32)
    for k in range(0, len(U), 20000):
        s[k:k + 20000] = S[((U[k:k + 20000, None] - m[None, :, 0]) ** 2 + (V[k:k + 20000, None] - m[None, :, 1]) ** 2).argmin(1)]
    f, d, e, w = Fo.lame_bords(s)
    return s, (((U - f[:, 0]) * e[:, 0] + (V - f[:, 1]) * e[:, 1]) / np.maximum(w, 0.02)).astype(np.float32)


_SEMIS = {}


def semis():
    """les étoiles : (u, v, taille, sorte, éclat, chaude). Tirées une fois pour toutes ; plus serrées le long des bras."""
    if _SEMIS:
        return _SEMIS["L"]
    rng = np.random.default_rng(31)
    L = []
    s, t = rng.uniform(-0.03, 0.985, 5200), rng.uniform(0.0, 1.0, 5200)
    w = Fo.lame_bords(s)[3]
    k = rng.random(5200) < w / 0.66                                               # autant d'étoiles par surface partout
    P = Fo.lame_point(s, t * w)[k]
    a = rng.uniform(0, 2 * math.pi, 700)
    r = np.sqrt(rng.uniform(Fo.R_TROU ** 2, 0.45 ** 2, 700))
    P = np.concatenate([P, np.stack([r * np.cos(a), r * np.sin(a)], 1)])
    pres = np.zeros(len(P))
    for b in BRAS:
        l, d, av = suivre(P[:, 0], P[:, 1], b["P"])
        pres = np.maximum(pres, np.exp(-(d / (1.3 * interp(av, b["w"]))) ** 2) * interp(av, b["f"]))
    P = P[rng.random(len(P)) < 0.17 + 0.42 * pres]
    for i, p in enumerate(P):
        x = rng.random()
        L.append((*p, rng.uniform(0.0066, 0.0088), 1, 1.0, rng.random() < 0.35) if x < 0.085 else (*p, rng.uniform(0.0024, 0.0042), 0, rng.uniform(0.40, 0.95), rng.random() < 0.3))
    G = [(*_place(s, t), k, 2, 1.0, i % 4 == 1) for i, (s, t, k) in enumerate(GRANDES)] + [(*g, 2, 1.0, i % 3 == 1) for i, g in enumerate(GRANDES_A)]
    q = np.array([g[:2] for g in G])
    L = [l for l in L if np.hypot(*(q - l[:2]).T).min() > 0.022]                  # aucune petite collée à une grande
    _SEMIS["L"] = L + G
    return _SEMIS["L"]


def ciel(U, V, pal, etoiles=True):
    p = {a: rgb(b) for a, b in pal.items() if isinstance(b, tuple)}
    U, V = np.asarray(U, np.float32), np.asarray(V, np.float32)
    n = len(U)
    s, t = proche(U, V)
    lame = (U > 1.2)
    n2 = fbm(U * 24 + 40, V * 24 + 40, 4, 60)
    n3 = fbm(U * 9 + 9 + 0.9 * n2, V * 9 + 9 - 0.9 * n2, 4, 70)
    n4 = fbm(U * 4.2 + 3 + 0.5 * n3, V * 4.2 + 17 + 0.5 * n3, 3, 80)
    fil = crete(U * 15 + 1.6 * n3, V * 15 - 1.6 * n3, 4, 90)
    r = np.hypot(U - C0[0], V - C0[1]) / R0
    # --- les bras
    lum, sombre, coul = np.zeros(n, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32)
    foyers = np.zeros(n, np.float32)
    rng = np.random.default_rng(12)
    for b in BRAS:
        l, d, av = suivre(U, V, b["P"])
        W, F, g = interp(av, b["w"]), interp(av, b["f"]), b["g"]
        d = d + W * (0.50 * (n3 - 0.5) + 0.40 * (n2 - 0.5))
        x = d / W
        a1 = fbm(l * 9 + 3, d * 50 + 9, 4, g)                                     # des traînées couchées le long du bras
        a2 = crete(l * 8 + 5, d * 30 + 2, 3, g + 5)
        corps = np.exp(-np.abs(x / 1.08) ** 2.0) * (0.22 + 0.72 * doux(a1, 0.30, 0.74)) + 0.42 * np.exp(-(x / 0.60) ** 2) * doux(a2, 0.42, 0.85)
        halo = 0.40 * np.exp(-(x / 2.1) ** 2)
        lum = np.maximum(lum, F * corps) + 0.55 * F * halo
        bande = np.exp(-((x + 0.72 + 0.5 * (a1 - 0.5)) / 0.26) ** 2) * doux(n2, 0.30, 0.50)            # la poussière : au bord intérieur du bras
        fente = np.exp(-((x - 0.20 * np.sin(l * 17) - 0.1) / 0.13) ** 2) * doux(n3, 0.47, 0.62) * doux(W, 0.045, 0.075)
        sombre = np.maximum(sombre, F * np.maximum(0.95 * bande, 0.80 * fente) * (np.abs(x) < 2.2))
        Lt = float(len(b["P"]) * 0.012)
        for k in range(int(Lt / 0.055)):                                          # des foyers roses, enfilés sur le bras
            l0, d0, q = rng.uniform(0.10, 0.98) * Lt, rng.uniform(-0.45, 0.65), rng.uniform(0.008, 0.019)
            foyers = np.maximum(foyers, interp(av, b["f"]) * rng.uniform(0.55, 1.0) * np.exp(-((l - l0) ** 2 + ((d - d0 * W)) ** 2) / q ** 2))
    disque = 0.40 * np.exp(-r / 0.50)
    lum = lum + disque * (0.6 + 0.8 * n3)
    lum *= 1 - 0.90 * sombre
    # --- le fond : une nuit bleue, des brumes violettes
    brume = np.clip(0.95 * doux(n4, 0.40, 0.66) * (0.55 + 0.9 * fil), 0, 1)
    c = p["ciel0"] + (p["ciel1"] - p["ciel0"]) * doux(0.55 * n3 + 0.45 * n4, 0.28, 0.68)[:, None]
    c += (p["voile"] - c) * (0.74 * brume)[:, None]
    # --- les nébuleuses : roses, en filaments
    nu = np.zeros(n, np.float32)
    for (s0, t0, ls, lt, f) in NEB:
        nu = np.maximum(nu, lame * f * np.exp(-((s - s0) / ls) ** 2 - ((t - t0) / lt) ** 2))
    for (a, b, q, f) in NEB_A:
        nu = np.maximum(nu, f * np.exp(-((U - a) ** 2 + (V - b) ** 2) / q ** 2))
    nu = nu * (0.25 + 1.05 * doux(0.45 * fil + 0.55 * n2, 0.34, 0.64))
    c += (p["neb0"] - c) * (0.95 * np.clip(nu, 0, 1))[:, None]
    c += (p["neb1"] - c) * (0.85 * doux(nu, 0.55, 1.05) * doux(fil, 0.42, 0.72))[:, None]
    # --- la lumière des bras par-dessus
    q = np.clip(lum, 0, 1.25)
    b_ = rampe(q, [(0, 0.55 * p["voile"] + 0.45 * p["bras0"]), (0.20, 0.35 * p["voile"] + 0.65 * p["bras0"]), (0.42, p["bras0"]), (0.82, p["bras1"]), (1.20, p["bras2"])])
    c += (b_ - c) * doux(q, 0.06, 0.52)[:, None]
    c += (p["poussiere"] - c) * (0.80 * sombre * doux(lum + 0.35 * brume + 0.4, 0.2, 0.6))[:, None]
    c += (p["neb1"] - c) * (0.92 * foyers * (1 - 0.6 * sombre))[:, None]
    # --- le coeur
    chaud = np.exp(-(r / 0.36) ** 2)
    c += (p["noyau1"] * (0.55 + 0.45 * np.clip(lum + 0.3, 0, 1))[:, None] - c) * (0.80 * chaud * (1 - 0.75 * sombre))[:, None]
    coeur = np.exp(-(r / 0.185) ** 2.2)
    c += (p["noyau"] - c) * np.clip(1.12 * coeur, 0, 1)[:, None]
    l = np.clip(np.clip(lum - 0.12, 0, 1.1) ** 1.2 + 0.55 * nu + 0.80 * foyers + coeur + 0.35 * chaud + 0.05, 0, 1)
    e = (0.55 + 0.45 * c / (c.max(1, keepdims=True) + 1e-6)) * l[:, None]
    # --- les étoiles
    o = np.argsort(U)
    Us = U[o]
    for (a, b, k, sorte, f, chaude) in (semis() if etoiles else ()):
        ray = k * (2.2 if sorte < 2 else 4.8)
        i0, i1 = np.searchsorted(Us, (a - ray, a + ray))
        z = o[i0:i1]
        z = z[np.abs(V[z] - b) < ray]
        if not len(z):
            continue
        dx, dy = U[z] - a, V[z] - b
        d = np.hypot(dx, dy)
        I = np.exp(-(d / (k * (0.72 if sorte == 2 else 0.80))) ** 4)
        if sorte == 2:
            bord = np.clip(1 - d / ray, 0, 1)
            fin = 0.15 * k + 0.24 * k * bord
            I = np.maximum(I, np.maximum(np.exp(-(dx / fin) ** 2), np.exp(-(dy / fin) ** 2)) * bord ** 0.8)
            I = np.maximum(I, 0.30 * np.exp(-(d / (1.9 * k)) ** 2))
        q = np.clip(I * f, 0, 1)[:, None]
        c[z] += ((p["etoile_c"] if chaude else p["etoile"]) - c[z]) * q
        e[z] += (np.ones(3, np.float32) * (0.95 if sorte else 0.7) - e[z]) * q
    return np.clip(c, 0, 235 / 255), np.clip(e, 0, 1)


if __name__ == "__main__":
    import time
    from outils import ecrire
    k, I = 330, []
    u, v = np.arange(-0.44, 3.14, 1 / k), np.arange(-0.60, 1.68, 1 / k)
    X, Y = np.meshgrid(u, v)
    G = np.stack([X, Y], -1)
    L = Fo.distance(G, Fo.contour_griffe()) < 0
    A = (Fo.distance(G, Fo.ANNEAU) < 0) & (Fo.distance(G, Fo.TROU) > 0)
    M = Fo.distance(G, Fo.MANCHE) < 0
    for nom in (sys.argv[2:] or [None]):
        t0 = time.time()
        im = np.ones(X.shape + (3,), np.float32) * 0.42
        m = L | A
        c, e = ciel(X[m], Y[m], Pa.palette(nom))
        im[m] = np.clip(c * 0.9 + 0.35 * e * c, 0, 1)
        im[M] = 0.13
        I.append(im[::-1])
        print(nom, "%.1f s" % (time.time() - t0))
    ecrire(np.concatenate(I, 1), sys.argv[1])
