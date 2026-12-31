# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau BIG CATCH (identifiants « BigCatch ») : LES FORMES. numpy seul, aucun fichier écrit.
Seule source des contours : le modèle (build_bigcatch.py) et la peinture (peindre_bigcatch.py) lisent les mêmes fonctions.

Repère du modèle : -y = la pointe, prise en y = 0 ; z+ = bas de l'écran ; x- = vers l'oeil. 1 unité = 1 stud.
Le poisson a la tête en haut (il mord l'anneau), la queue en bas (elle serre le talon de la lame), le ventre à gauche de l'écran.
Le corps est un fuseau : s = 0 (bout du museau) à 1 (sous la virole) le long d'un axe courbe ; en travers, un angle de 0 (ventre) à pi (dos).
"""
import math
import numpy as np

C_ANNEAU = (-0.30, -0.86)                         # l'axe du tour (y, z)
R_EXT, R_INT, X_ANNEAU = 0.235, 0.140, 0.065
BOUT = (-2.30, -0.015778)                         # Marqueur_Bout du Classic : repère seulement, pas de matière ici
POINTE = (-2.10, 0.060)                           # la pointe visible
X_LAME = 0.029


# ------------------------------------------------------------------ outils (les mêmes que formes_monarch.py)
def courbe(pts, n=8):
    """Catmull-Rom centripète : passe par tous les points (même calcul que docs/couteaux/silhouettes.py)."""
    P = [np.array(p, float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1], P[i], P[i+1], P[i+2]
        t = [0.0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            t.append(t[-1] + max(1e-6, np.linalg.norm(b - a)) ** 0.5)
        for k in range(n):
            u = t[1] + (t[2] - t[1]) * k / n
            A1 = (t[1]-u)/(t[1]-t[0])*p0 + (u-t[0])/(t[1]-t[0])*p1
            A2 = (t[2]-u)/(t[2]-t[1])*p1 + (u-t[1])/(t[2]-t[1])*p2
            A3 = (t[3]-u)/(t[3]-t[2])*p2 + (u-t[2])/(t[3]-t[2])*p3
            B1 = (t[2]-u)/(t[2]-t[0])*A1 + (u-t[0])/(t[2]-t[0])*A2
            B2 = (t[3]-u)/(t[3]-t[1])*A2 + (u-t[1])/(t[3]-t[1])*A3
            out.append((t[2]-u)/(t[2]-t[1])*B1 + (u-t[1])/(t[2]-t[1])*B2)
    out.append(P[-2])
    return np.array(out)


def longueur(P):
    return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])


def le_long(P, u):
    """points de la ligne brisée P aux abscisses curvilignes u (0..1)"""
    L = longueur(P)
    return np.stack([np.interp(np.asarray(u) * L[-1], L, P[:, k]) for k in range(P.shape[1])], -1)


def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-12), 0, 1)
    return t * t * (3 - 2 * t)


def table(pts):
    """fonction lisse de s passant par [(s, valeur)...]"""
    P = courbe(pts, 24)
    return lambda s: np.interp(s, P[:, 0], P[:, 1])


# ------------------------------------------------------------------ LE POISSON
AXE = courbe([(-0.318, -0.735), (-0.350, -0.640), (-0.402, -0.520), (-0.466, -0.380), (-0.536, -0.230), (-0.604, -0.080), (-0.652, 0.035), (-0.684, 0.130)], 40)
L_CORPS = float(longueur(AXE)[-1])
_S = np.linspace(0, 1, 401)
_A = le_long(AXE, _S)
_T = np.gradient(_A, axis=0)
_T /= np.linalg.norm(_T, axis=1, keepdims=True)
for _k in range(2):                                # tangente lissée : les sections tournent sans à-coup
    _T[:, _k] = np.convolve(np.pad(_T[:, _k], 20, "edge"), np.ones(41) / 41, "valid")

L_VENTRE = table([(0, 0.138), (0.10, 0.150), (0.22, 0.166), (0.36, 0.176), (0.50, 0.170), (0.64, 0.148), (0.78, 0.116), (0.90, 0.094), (1.0, 0.090)])
L_DOS = table([(0, 0.150), (0.10, 0.160), (0.22, 0.162), (0.36, 0.158), (0.50, 0.150), (0.64, 0.132), (0.78, 0.108), (0.90, 0.092), (1.0, 0.090)])
EPAIS = table([(0, 0.089), (0.10, 0.093), (0.22, 0.103), (0.36, 0.106), (0.50, 0.103), (0.64, 0.096), (0.78, 0.086), (0.90, 0.077), (1.0, 0.072)])
S_BOUCHE = 0.105                                   # le coin de la bouche
EXPO = 0.88                                        # section un peu plus carrée qu'une ellipse


def axe(s):
    s = np.asarray(s, float)
    p = np.stack([np.interp(s, _S, _A[:, k]) for k in (0, 1)], -1)
    t = np.stack([np.interp(s, _S, _T[:, k]) for k in (0, 1)], -1)
    return p, t / np.linalg.norm(t, axis=-1, keepdims=True)


# abscisse le long de la peau, du ventre (0) au dos (1), pour une section moyenne : c'est la hauteur dans l'atlas
_TH = np.linspace(0, math.pi, 2001)
_b = np.sign(np.cos(_TH)) * np.abs(np.cos(_TH)) ** EXPO
_x = np.abs(np.sin(_TH)) ** EXPO
_Q = longueur(np.stack([_b * 0.160, _x * 0.100], 1))
H_PEAU = float(_Q[-1])                             # demi-tour de peau, en studs
_Q = _Q / _Q[-1]


def q_de(th):
    return np.interp(th, _TH, _Q)


def th_de(q):
    return np.interp(q, _Q, _TH)


def ouverture(s):
    """(bord intérieur mâchoire du bas, bord intérieur mâchoire du haut), en studs depuis l'axe"""
    o = np.clip(1 - np.asarray(s, float) / S_BOUCHE, 0, 1) ** 0.80
    return 0.074 * o, -0.084 * o


def peau(s, th, moitie=0):
    """point de la peau (y, z, x>=0). moitie : +1 ventre (mâchoire du bas), -1 dos, 0 = selon l'angle."""
    s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float))
    p, t = axe(s)
    e = np.stack([-t[..., 1], t[..., 0]], -1)      # vers le ventre (gauche de l'écran)
    c = np.cos(th)
    b = np.sign(c) * np.abs(c) ** EXPO
    x = np.abs(np.sin(th)) ** EXPO * EPAIS(s)
    ve = (c >= 0) if moitie == 0 else np.full(c.shape, moitie > 0)
    mb, md = ouverture(s)
    wb, wd = L_VENTRE(s), L_DOS(s)
    B = np.where(ve, mb + (wb - mb) * np.maximum(b, 0), md - (wd + md) * np.maximum(-b, 0))
    # les lèvres : arêtes adoucies quand la bouche est ouverte
    ouv = np.clip(1 - s / S_BOUCHE, 0, 1)
    bord = np.where(ve, B - mb, md - B)
    x = x * (1 - 0.08 * np.minimum(ouv * 4, 1) * np.exp(-(bord / 0.012) ** 2))
    # le museau s'arrondit
    k = np.clip(s / 0.052, 0, 1)
    r = np.sqrt(np.clip(1 - (1 - k) ** 2, 0, 1))
    m = np.where(ve, (mb + wb) / 2, (md - wd) / 2)
    B = m + (B - m) * (0.30 + 0.70 * r)
    x = x * (0.92 + 0.08 * r)                      # jamais plus mince que l'anneau : il reste dans la bouche
    # la mâchoire du bas est un peu en retrait, celle du haut avance
    d = np.where(ve, 0.030, -0.012) * ouv
    P = p + e * B[..., None] + t * d[..., None]
    return np.concatenate([P, x[..., None]], -1)


def flanc(y, z):
    """(s, b) : la place sur le corps d'un point vu de côté ; b = +1 ventre, -1 dos"""
    P = np.array([y, z], float)
    s = np.linspace(0, 1, 801)
    p, t = axe(s)
    i = int(np.argmin(np.abs(np.sum((P - p) * t, 1)) + 10 * (np.hypot(*(P - p).T) > 0.3)))
    e = np.array([-t[i][1], t[i][0]])
    b = float((P - p[i]) @ e)
    return float(s[i]), b / float(L_VENTRE(s[i]) if b > 0 else L_DOS(s[i]))


def angle_de(b):
    return math.acos(np.sign(b) * min(abs(b), 0.999) ** (1 / EXPO))


def x_flanc(y, z):
    s, b = flanc(y, z)
    return float(peau(s, angle_de(b))[2])


OEIL = (-0.368, -0.556)                            # (DA : -0,33 ; -0,58) un peu vers le ventre, pour que le poing ne le touche jamais
R_OEIL = 0.062                                     # (DA : diamètre 0,085) grossi : 20 px à l'écran au lieu de 13


# ------------------------------------------------------------------ L'ANNEAU : une bague, et sa tige qui entre dans la bouche
A_TIGE = math.atan2(0.978, -0.208)                 # direction (y, z) de la tige : dans l'axe du corps


def anneau_ext(a):
    """rayon extérieur selon l'angle : la bague grossit vers le poisson, comme un vrai anneau de karambit"""
    d = np.angle(np.exp(1j * (np.asarray(a, float) - A_TIGE)))
    return R_EXT + 0.070 * np.exp(-(d / 0.26) ** 2)


# ------------------------------------------------------------------ LA LAME (un seul maillage fermé)
DEHORS = courbe([(-0.590, 0.110), (-0.612, 0.262), (-0.715, 0.415), (-0.92, 0.535), (-1.18, 0.580), (-1.45, 0.545), (-1.72, 0.430), (-1.94, 0.265), POINTE], 40)
DEDANS = courbe([(-0.735, 0.050), (-0.845, 0.118), (-0.99, 0.190), (-1.17, 0.255), (-1.36, 0.285), (-1.55, 0.280), (-1.725, 0.240), (-1.82, 0.205), (-1.95, 0.150), POINTE], 40)
L_BISEAU = 0.074                                   # biseau poli, côté fil
H_ARD = 0.082                                      # l'ardillon
_ti = np.linspace(0, 1, 4001)
_t_y = lambda y: float(np.interp(-y, -le_long(DEDANS, _ti)[:, 0], _ti))
T_ARD = (_t_y(-1.728), _t_y(-1.752), _t_y(-1.868))  # pied côté talon, sommet, pied côté pointe


def ardillon(t):
    """de combien l'ardillon dépasse du fil : net côté talon, en pente douce vers la pointe"""
    t = np.asarray(t, float)
    a, b, c = T_ARD
    return H_ARD * np.where(t <= b, np.clip((t - a) / (b - a), 0, 1), np.clip((c - t) / (c - b), 0, 1) ** 1.5)


def lame_ligne(t):
    """(dos O, fil sans ardillon I, vecteur unité O->I, largeur)"""
    O, I = le_long(DEHORS, t), le_long(DEDANS, t)
    d = I - O
    w = np.linalg.norm(d, axis=-1)
    return O, I, d / np.maximum(w, 1e-9)[..., None], w


def lame_bandes(t):
    """distances depuis le dos, le long de la ligne O->I : chanfrein du dos, arête, départ du biseau, fil (ardillon compris) ; et demi-épaisseurs"""
    t = np.asarray(t, float)
    w = lame_ligne(t)[3]
    fin = doux(t, 0.52, 0.92)                      # le contre-tranchant s'élargit vers la pointe
    ch = np.minimum(0.022 + 0.024 * fin, 0.26 * w)
    bi = w - np.minimum(L_BISEAU, 0.40 * w)
    ar = ch + (bi - ch) * 0.40
    k = np.clip(w / 0.13, 0, 1) ** 0.8             # tout s'amincit à la pointe
    e_ar = X_LAME * k
    return dict(ch=ch, ar=ar, bi=bi, fil=w + ardillon(t), w=w, e_dos=e_ar * (0.48 - 0.36 * fin), e_ch=e_ar * 0.76, e_ar=e_ar, e_bi=e_ar * 0.70,
                e_fil=np.minimum(0.0022, e_ar * 0.5))


# ------------------------------------------------------------------ QUEUE ET NAGEOIRES : des éventails fermés
# u de 0 à 1 le long de l'attache et du bord libre ; v = 0 à l'attache, 1 au bord ; depart = direction des rayons à l'attache
class Eventail:
    def __init__(s, base, bord, depart, ep, nu, nv, pointes=()):
        s.base, s.bord = courbe(base, 24), courbe(bord, 24)
        s.dep, s.ep_, s.nu, s.nv = np.array(depart, float), ep, nu, nv
        L = longueur(s.bord) / longueur(s.bord)[-1]
        s.U = np.linspace(0, 1, nu + 1)
        for k in pointes:                          # une colonne de points passe exactement par chaque pointe du bord
            s.U[np.argmin(np.abs(s.U - L[k * 24]))] = L[k * 24]
        s.V = np.linspace(0, 1, nv + 1)

    def pt(s, u, v):
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        a, b = le_long(s.base, u), le_long(s.bord, u)
        c = a + s.dep * np.linalg.norm(b - a, axis=-1, keepdims=True)
        w = v[..., None]
        return (1 - w) ** 2 * a + 2 * w * (1 - w) * c + w ** 2 * b

    def ep(s, u, v):
        """demi-épaisseur"""
        return s.ep_(*np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)))

    def taille(s):
        """(largeur vers le bord, longueur des rayons) en studs"""
        L = np.mean([longueur(s.pt(np.full(20, k), np.linspace(0, 1, 20)))[-1] for k in np.linspace(0, 1, 9)])
        return float(longueur(s.pt(np.linspace(0, 1, 60), np.full(60, 0.75)))[-1]), float(L)


def ep_queue(u, v):
    """à l'attache, la même section que le corps ; puis une lentille : pleine au milieu (elle couvre la lame), fine aux lobes"""
    b = np.abs(2 * u - 1)
    corps = 0.0830 * (1 - np.minimum(b * 0.985, 0.999) ** (2 / EXPO)) ** (EXPO / 2)
    lent = 0.0140 + 0.0270 * np.clip(1 - np.maximum(b - 0.25, 0) ** 2 / 0.5625, 0, 1) ** 0.8
    k = doux(v, 0.10, 0.85)
    return np.maximum(corps * (1 - k) + lent * k, 0.0140)


ep_nageoire = lambda u, v: 0.034 + (0.0115 - 0.034) * v ** 0.75
_p, _t = (a[0] for a in axe(np.array([0.915])))    # d'où part la queue : cachée sous la virole
_e = np.array([-_t[1], _t[0]])
_q = lambda b, d: tuple(_p + _e * b + _t * d)      # b vers le ventre (gauche), d vers la lame
QUEUE = Eventail([_q(0.095, 0.0), _q(0.0, 0.004), _q(-0.095, 0.0)],
                 [_q(0.240, 0.196), _q(0.150, 0.210), _q(0.066, 0.192), _q(-0.010, 0.182), _q(-0.085, 0.214), _q(-0.155, 0.270), _q(-0.228, 0.316)],
                 _t * 0.42, ep_queue, 28, 9)
VENTRALE = Eventail([(-0.596, -0.372), (-0.636, -0.290), (-0.662, -0.205), (-0.676, -0.120)],          # l'attache est 0,03 dans le corps
                    [(-0.700, -0.360), (-0.786, -0.268), (-0.838, -0.156), (-0.856, -0.034), (-0.808, -0.064), (-0.758, -0.072), (-0.714, -0.084)],
                    np.array((-0.35, 0.20)), ep_nageoire, 18, 7, (3,))
DORSALE = Eventail([(-0.332, -0.468), (-0.377, -0.360), (-0.428, -0.250), (-0.484, -0.140)],
                   [(-0.240, -0.462), (-0.240, -0.350), (-0.284, -0.226), (-0.352, -0.100), (-0.388, -0.116), (-0.436, -0.120)],
                   np.array((0.40, 0.10)), ep_nageoire, 18, 7, (3,))


# ------------------------------------------------------------------ LA BAVETTE (plaque de plongée du leurre, en acier) : v le long, u en travers
# (retouche vue en jeu) un tiers plus courte, couchée contre l'anneau, qu'elle épouse ; ses bords l'enveloppent et son bout rond y plonge de 0,026.
# Posée à fleur, elle laissait une fente de moins d'un pixel (points noirs du contour en jeu) ; couchée en rasant, elle le coupait en dents de scie.
_polaire = lambda r, a: (C_ANNEAU[0] + r * math.cos(math.radians(a)), C_ANNEAU[1] + r * math.sin(math.radians(a)))
BAV_AXE = courbe([(-0.448, -0.640), _polaire(0.2590, 137), _polaire(0.2505, 150), _polaire(0.2420, 161), _polaire(0.2120, 173)], 24)


def ep_bavette(v):
    """demi-épaisseur : elle s'affine vers le bout"""
    return 0.0115 - 0.0070 * doux(v, 0.30, 1.0)


def bavette(u, v):
    """milieu de l'épaisseur (x, y, z), u de -1 à 1, v de 0 (dans la mâchoire) à 1 (bout) ; une cuillère : les bords se relèvent vers l'anneau"""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    p = le_long(BAV_AXE, v)
    n = np.array(C_ANNEAU) - p                      # vers le centre de l'anneau
    n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    lar = 0.052 + 0.040 * doux(v, 0.15, 0.62)
    lar = lar * (0.24 + 0.76 * np.sqrt(np.clip(1 - np.clip((v - 0.62) / 0.38, 0, 1) ** 2.3, 0, 1)))
    creux = 0.030 * u ** 2 * (lar / 0.092) * (1 - doux(v, 0.70, 1.0))
    q = p + n * creux[..., None]
    return np.stack([u * lar, q[..., 0], q[..., 1]], -1)


S_FIN = 0.945                                      # le corps s'arrête là, noyé dans la queue
VIROLE = (0.905, 0.026)                            # le cerclage de la queue : place sur l'axe, demi-longueur
