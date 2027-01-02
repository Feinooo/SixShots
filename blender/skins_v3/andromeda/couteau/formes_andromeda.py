# -*- coding: utf-8 -*-
"""
SIX SHOTS, ANDROMEDA v3 (MYTHIC ; « Andromeda » / « K_Andromeda ») : LES FORMES du karambit, relevées au pixel sur la référence du user. numpy seul.
Seule source des contours : le modèle, la peinture et les contrôles lisent ces fonctions. LE SHERIFF AUSSI (griffe, anneau, quadrillé, stries, vis).

CE QU'ON REPREND POUR LE SHERIFF (tout est en studs, dans le plan (u, v) du couteau ; changer d'échelle = multiplier) :
  contour_griffe()   la lame visible, fermée : du talon au tranchant, à la pointe, au dos        lame_rangs(s), lame_point(s, r), DOS, FIL : la même, par sections
  contour_anneau()   (dehors, trou) : l'anneau plat, l'ergot pointu, le méplat                    contour_manche() : tout le manche, languette comprise
  quadrille(a, b)    relief 0..1 des losanges, a et b en studs (a = en long)                       stries(d) : relief 0..1 du panneau strié ; torx(x, y) : l'empreinte en étoile
  PANNEAU, PLATINE, BARRE, VIS, POINT, CRANS, DOIGTS : les contours et les places du manche

DEUX REPÈRES
  modèle : celui de blender/Knife.fbx (-y = pointe du Classic, prise en y = 0 ; z+ = bas de l'écran ; x- = vers l'oeil ; 1 unité = 1 stud).
  couteau (u, v, w) : origine = centre du trou de l'anneau ; u = le long du manche, de l'anneau vers la lame ; v = le côté où la lame se courbe (haut de
           l'écran) ; w = la normale du plat, vers l'oeil. Le tranchant est du côté CREUX (v+). La référence montre le flanc w- : le nôtre est son miroir.
LA TENUE : prise inversée, dans la géométrie. L'anneau sort à gauche du poing, la lame à droite, elle remonte en griffe.
"""
import math
import numpy as np
import releve_andromeda as Rl

Z = np.array


def norme(v):
    v = Z(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# ------------------------------------------------------------------ L'ÉCHELLE ET LA TENUE (réglées dans la vue du jeu : banc_tenue.py)
ECHELLE = 1.64                                      # studs pour 1000 pixels de la référence
TILT = 18.0                                         # (degrés) le manche s'éloigne de l'oeil vers la droite
PENTE = 10.0                                        # (degrés) il descend vers la droite de l'écran
CENTRE = Z([-0.585, -0.390, -0.290])                # centre de l'anneau, repère du modèle


def base(tilt, pente):
    t, p = math.radians(tilt), math.radians(pente)
    u = Z([math.sin(t), math.cos(t) * math.cos(p), math.cos(t) * math.sin(p)])
    w = norme(Z([-1.0, 0, 0]) - u * (Z([-1.0, 0, 0]) @ u))             # le plat, aussi face à l'oeil que possible
    v = np.cross(w, u)
    if v[2] > 0:
        v = -v
    return np.stack([u, v, w])


BASE = base(TILT, PENTE)                            # lignes : u, v, w dans le modèle


def vers_modele(p):
    return CENTRE + np.asarray(p, float) @ BASE


def dir_modele(d):
    return np.asarray(d, float) @ BASE


def vers_couteau(p):
    return (np.asarray(p, float) - CENTRE) @ BASE.T


# ------------------------------------------------------------------ outils
def longueur(P):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def doux(x, a, b):
    t = np.clip((np.asarray(x) - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def courbe(pts, n=8):
    """Catmull-Rom centripète : passe par tous les points"""
    P = [Z(p, float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t = [0.0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            t.append(t[-1] + max(1e-6, np.linalg.norm(b - a)) ** 0.5)
        for k in range(n):
            u = t[1] + (t[2] - t[1]) * k / n
            A1 = (t[1] - u) / (t[1] - t[0]) * p0 + (u - t[0]) / (t[1] - t[0]) * p1
            A2 = (t[2] - u) / (t[2] - t[1]) * p1 + (u - t[1]) / (t[2] - t[1]) * p2
            A3 = (t[3] - u) / (t[3] - t[2]) * p2 + (u - t[2]) / (t[3] - t[2]) * p3
            B1 = (t[2] - u) / (t[2] - t[0]) * A1 + (u - t[0]) / (t[2] - t[0]) * A2
            B2 = (t[3] - u) / (t[3] - t[1]) * A2 + (u - t[1]) / (t[3] - t[1]) * A3
            out.append((t[2] - u) / (t[2] - t[1]) * B1 + (u - t[1]) / (t[2] - t[1]) * B2)
    out.append(P[-2])
    return Z(out)


def table(pts):
    """fonction lisse passant par des points (x, y), x croissant"""
    x, y = Z(pts, float).T
    h, d = np.diff(x), np.diff(y) / np.diff(x)
    m = np.concatenate([[d[0]], (d[:-1] * h[1:] + d[1:] * h[:-1]) / (h[1:] + h[:-1]), [d[-1]]])

    def f(q):
        q = np.asarray(q, float)
        i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1)
        t = np.clip((q - x[i]) / h[i], 0, 1)
        return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]
    return f


def distance(P, C, ferme=True):
    """distance signée de chaque point au contour (négative dedans si fermé)"""
    P = np.asarray(P, float)
    forme = P.shape[:-1]
    P = P.reshape(-1, 2)
    C = Z(C, float)
    a, b = (C, np.roll(C, -1, 0)) if ferme else (C[:-1], C[1:])
    d = b - a
    dd = np.maximum((d * d).sum(1), 1e-15)
    out = np.empty(len(P))
    for k in range(0, len(P), 4000):
        q = P[k:k + 4000, None] - a
        t = np.clip((q * d).sum(-1) / dd, 0, 1)
        r = np.sqrt(((q - t[..., None] * d) ** 2).sum(-1).min(1))
        if ferme:
            y = P[k:k + 4000, 1][:, None]
            c = (a[:, 1] <= y) != (b[:, 1] <= y)
            with np.errstate(divide="ignore", invalid="ignore"):
                x = a[:, 0] + (y - a[:, 1]) / (b[:, 1] - a[:, 1]) * d[:, 0]
            r = np.where((c & (P[k:k + 4000, 0][:, None] < x)).sum(1) % 2 == 1, -r, r)
        out[k:k + 4000] = r
    return out.reshape(forme)


_e = lambda L: Z(L, float) * ECHELLE
# ------------------------------------------------------------------ LA LAME : deux bords relevés, réunis station par station (s = 0 à la garde, 1 à la pointe)
X_LAME = 0.045                                      # demi-épaisseur au plus fort
_D = courbe(_e(Rl.DOS), 10)
_F = courbe(_e(Rl.RICASSO[::-1] + Rl.FIL[::-1][1:]), 10)
_ld, _lf = longueur(_D), longueur(_F)
L_DOS, L_FIL = float(_ld[-1]), float(_lf[-1])
L_LAME = (L_DOS + L_FIL) / 2
S_NOTCH = float(_lf[np.argmin(np.hypot(*(_F - _e(Rl.RICASSO[0])).T))] / L_FIL)          # le petit cran où le tranchant commence
LARGE_ACIER = 0.034                                 # le fil d'acier (8 à 10 % de la hauteur de la lame)


def _sur(C, l, s):
    """le point à l'abscisse relative s ; avant 0, on prolonge tout droit (la soie, cachée dans le manche)"""
    s = np.asarray(s, float)
    p = np.stack([np.interp(s * l[-1], l, C[:, k]) for k in (0, 1)], -1)
    t = norme(C[3] - C[0])
    return p + np.minimum(s, 0)[..., None] * L_LAME * t


def lame_bords(s):
    """(bord du tranchant, bord du dos, unité tranchant -> dos, largeur)"""
    f, d = _sur(_F, _lf, s), _sur(_D, _ld, s)
    w = np.linalg.norm(d - f, axis=-1)
    return f, d, (d - f) / np.maximum(w, 1e-9)[..., None], w


# la ligne de meulage (part de la largeur, depuis le fil) : elle part du cran et monte vers le dos ; dessous, la gorge creuse
MEULE = table([(0, 0.10), (0.05, 0.16), (0.12, 0.34), (0.22, 0.54), (0.35, 0.66), (0.50, 0.71), (0.70, 0.72), (0.90, 0.72), (1.0, 0.72)])


def lame_rangs(s):
    """les rangs en travers, du fil (q = 0) au dos (q = largeur) : distances q, demi-épaisseurs x. Rang 1 = le bord de l'acier, rang 5 = la ligne de meulage, rang 7 = le chanfrein du dos."""
    s = np.asarray(s, float)
    w = lame_bords(s)[3]
    X = X_LAME * np.clip(w / 0.30, 0, 1) ** 0.72
    k = doux(s, S_NOTCH + 0.001, S_NOTCH + 0.012) ** 0.6                            # 0 avant le cran (bord peint), 1 après (acier)
    kc = doux(s, S_NOTCH - 0.045, S_NOTCH + 0.120)                                  # le meulage creux s'installe en douceur : pas de marche en travers de la lame
    a = np.minimum(0.011 + (LARGE_ACIER - 0.011) * k, 0.40 * w)
    c = np.minimum(0.022, 0.16 * w)
    g = np.maximum(MEULE(s) * w, a + 0.10 * (w - a - c))
    g = np.minimum(g, w - c - 0.04 * w)
    xa = X * (0.86 - 0.36 * kc)
    f = lambda t: a + (g - a) * t
    h = lambda t: xa + (X - xa) * (t ** (1 + 0.9 * kc))                              # meulage creux
    q = [0 * w, a, f(0.30), f(0.62), f(0.86), g, 0.5 * (g + w - c), w - c, w]
    x = [np.maximum(0.55 * X * (1 - k), np.minimum(0.0022, 0.4 * X)), xa, h(0.30), h(0.62), h(0.86), X, X * 0.985, X * 0.94, X * 0.52]
    return np.stack(q, -1), np.stack(x, -1)


def lame_point(s, q):
    f, _, e, _ = lame_bords(s)
    return f + e * np.asarray(q, float)[..., None]


S_NOYAU = 0.245                                     # le coeur de la galaxie : au plus large de la lame
NOYAU = lame_point(S_NOYAU, 0.50 * lame_bords(S_NOYAU)[3])


def contour_griffe():
    """la lame visible, fermée : du talon au tranchant, à la pointe, au dos"""
    return np.vstack([_F, _D[::-1][1:]])


# ------------------------------------------------------------------ L'ANNEAU : plat, ergot pointu, méplat ; il rentre dans le manche
X_ANNEAU = 0.046
TROU = _e(Rl.A_TROU)
_cache = np.vstack([_e(Rl.A_COTE)[-1:], _e(Rl.M_ANNEAU)[::-1][2:-3] * 1.12])
ANNEAU = np.vstack([_e(Rl.A_ROND), _e(Rl.A_ERGOT)[1:-1], _e(Rl.A_PLAT), _e(Rl.A_COTE)[1:], _cache[1:]])
R_TROU = float(np.hypot(*TROU.T).mean())
R_EXT = float(np.hypot(*_e(Rl.A_ROND).T).mean())


def contour_anneau():
    return ANNEAU, TROU


# ------------------------------------------------------------------ LE MANCHE
H_MANCHE, H_BORD, H_DOS = 0.128, 0.088, 0.056       # demi-épaisseurs : le plat ; le bord du côté des doigts ; le bord du dos (il s'arrondit)
SECTIONS = {"garde": _e(Rl.M_COIN + Rl.M_GARDE[1:]), "bec": _e(Rl.M_BEC), "creux": _e(Rl.M_CREUX), "anneau": _e(Rl.M_ANNEAU), "dos": _e(Rl.M_DOS[:-1])}
MANCHE = np.vstack(list(SECTIONS.values()))
PANNEAU, PLATINE, BARRE, BANDE = _e(Rl.P_STRIE), _e(Rl.P_PLATINE), _e(Rl.P_BARRE), _e(Rl.P_BANDE)
VIS, POINT = _e(Rl.P_VIS), _e(Rl.P_POINT)[0]
R_VIS, R_POINT = 0.0200 * ECHELLE, 0.0108 * ECHELLE
DOIGTS = [(_e(Rl.P_DOIGTS[i]), float(np.hypot(*(_e(Rl.P_DOIGTS[i]) - _e(Rl.P_DOIGTS[i + 1]))))) for i in (0, 2, 4)]
CRANS = [(_e(Rl.P_CRANS[i]), _e(Rl.P_CRANS[i + 1])) for i in range(0, 10, 2)]
R_CRAN = 0.0135 * ECHELLE


def contour_manche():
    return MANCHE


def capsule(a, b, r, n=6):
    """le contour d'une fente arrondie au bout b, ouverte du côté a"""
    t = norme(b - a)
    n_ = Z([-t[1], t[0]])
    c = [b + r * (t * math.sin(k) - n_ * math.cos(k)) for k in np.linspace(0, math.pi, n + 1)]
    return Z([a - n_ * r] + c + [a + n_ * r])


def dos_de(uv):
    """0 du côté des doigts, 1 du côté du dos (la ligne qui partage le manche)"""
    u = np.asarray(uv)[..., 0] / ECHELLE
    m = np.interp(u, [-0.1, 0.2, 0.6, 0.85, 1.0, 1.15, 1.25], [-0.20, -0.20, -0.18, -0.15, -0.12, -0.16, -0.20])
    return doux(m - np.asarray(uv)[..., 1] / ECHELLE, 0.0, 0.05)


def relief_manche(uv, bord=None):
    """demi-épaisseur |x| du manche au point (u, v) : plat, bords arrondis, creux des doigts, languette, panneau, platine, crans"""
    uv = np.asarray(uv, float)
    d = -distance(uv, MANCHE) if bord is None else bord
    k = dos_de(uv)
    l = largeur_bord(uv)
    he = H_BORD + (H_DOS - H_BORD) * k
    H = np.full(d.shape, H_MANCHE)
    lan = 1 - doux(np.linalg.norm(uv - POINT, axis=-1), 0.046 * ECHELLE, 0.100 * ECHELLE)          # la languette : plus mince, couchée sur la lame
    H = H - 0.040 * lan
    for c, r in DOIGTS:
        q = np.linalg.norm(uv - c, axis=-1) / r
        H = H - 0.040 * np.clip(1 - q * q, 0, 1)
    he = np.minimum(he, H - 0.012)
    t = np.clip(d / l, 0, 1)
    h = he + (H - he) * np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))
    pas = lambda C, p: p * np.clip(-distance(uv, C) / 0.0045, 0, 1)
    h = h - pas(PANNEAU, 0.0085) - pas(PLATINE, 0.0140) - pas(BARRE, 0.0055)
    for a, b in CRANS:
        h = np.minimum(h, np.where(distance(uv, capsule(a, b, R_CRAN)) < -0.0039, H_DOS + 0.004, h))
    return h


def largeur_bord(uv):
    """largeur de l'arrondi du bord"""
    return 0.020 + 0.034 * dos_de(uv)


# ------------------------------------------------------------------ LES MATIÈRES DU MANCHE (relief 0..1, la même chose sur le Sheriff)
LOSANGE = (0.0305, 0.0205)                          # un losange du quadrillé : longueur, largeur (studs)


def quadrille(a, b, taille=1.0):
    """losanges en relief : 1 au sommet, 0 dans les sillons. a = le long du manche, b = en travers"""
    L, l = LOSANGE[0] * taille, LOSANGE[1] * taille
    p, q = np.asarray(a) / L + np.asarray(b) / l, np.asarray(a) / L - np.asarray(b) / l
    f = lambda t: 1 - np.abs(2 * (t - np.floor(t)) - 1)                             # 0 sur le sillon, 1 au milieu
    return np.clip(np.minimum(f(p), f(q)) * 1.7 - 0.25, 0, 1)


PAS_STRIE = 0.0165 * ECHELLE


def stries(d):
    """les stries du panneau triangulaire : de larges côtes plates séparées par un trait fin. d = distance en travers des stries (studs)"""
    t = np.asarray(d) / PAS_STRIE
    t = np.abs(t - np.round(t)) * PAS_STRIE                                         # distance au trait
    return doux(t, 0.0010, 0.0040)


def torx(x, y):
    """l'empreinte en étoile à six branches d'une vis ; x, y en rayons de tête : 1 dans le creux"""
    r, a = np.hypot(x, y), np.arctan2(y, x)
    return 1 - doux(r, 0.37 + 0.085 * np.cos(6 * a), 0.45 + 0.085 * np.cos(6 * a))
