# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH (id « BigCatch », EPIC) : LE MODÈLE. Un leurre de pêche verni qui a mordu un canon d'acier.
Contrats : docs/bundles/CONTRAT_SHERIFFS.md + DIRECTION_ARTISTIQUE.md §2.

Lancer (arrière-plan, toujours par le lanceur) :
  bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh C:/.../build_sheriff_bigcatch.py -- [étapes]
  étapes : geo (formes, contrôles, fiche.json, _cache/geo.blend), uv (dépliage), cuire (ombre et arêtes pour la peinture), fbx (export + .blend) ; « tout » = les quatre.
  La peinture (peindre_sheriff_bigcatch.py) se lance à part, en Python seul ; les images par rendre_sheriff_bigcatch.py.
En direct, dans le Blender du user (par le pilote) : monter_en_direct(collection, pause), tout en bas.
"""
import os, sys, math, json, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_sheriff_bigcatch as F
from formes_sheriff_bigcatch import doux, dv, peau, th_de, b_de, ZB, ZC, CY0, CY1
ID = "BigCatch"
CACHE = os.path.join(ICI, "_cache")
FBX = os.path.join(ICI, "Sheriff_BigCatch.fbx")
CARTES = ("Couleur", "Metal", "Rugosite", "Normale")
T0 = time.time()
PI = math.pi
COTES = ((1.0, "G"), (-1.0, "D"))
NB, NH = 7, 8                                        # segments d'un demi-tour de peau : du ventre à la gueule, de la gueule au dos


# =================================================================== LA PEAU
def angles(t, th_c=None):
    """les angles d'un demi-tour, avec toujours un point sur la ligne des lèvres (elle s'efface vers l'arrière)"""
    u = PI * NB / (NB + NH)
    c = u if th_c is None else th_c + (u - th_c) * float(doux(t, 3.0, 6.0))
    return np.concatenate([np.linspace(0, c, NB + 1), np.linspace(c, PI, NH + 1)[1:]])


def nappe(ts, th_c=None, deforme=None, dehors=0.0):
    """points, coordonnées (t, b) et dépliage d'un flanc gauche ; V = mm depuis le dos"""
    P, Q = [], []
    for t in ts:
        th = angles(t, th_c)
        ex = float(dv(t)[3])
        b = b_de(th, ex)
        tt = t + (deforme(t, b) if deforme else 0.0)
        r = F.relief(tt, b) if deforme else 0.0
        P.append(peau(tt, th, r + dehors))
        Q.append(np.stack(np.broadcast_arrays(tt, b), -1))
    P, Q = np.array(P), np.array(Q)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1)[:, 3:-2].mean(1))])
    V = np.cumsum(np.concatenate([np.zeros((len(P), 1)), np.linalg.norm(np.diff(P[:, ::-1], axis=1), axis=-1)], 1), 1)[:, ::-1]
    return P, Q, np.stack([np.broadcast_to(L[:, None], V.shape), V], -1)


MIR = np.array((-1.0, 1, 1))


def deux_flancs(k, P, mat, Q, UV, **kw):
    k.grille(P, mat, Q, UV, **kw)
    k.grille(P * MIR, mat, Q, UV * (1, -1) + (0, -400))


def bouchon(k, P, mat="CACHE"):
    """ferme un bout : P = demi-tour gauche"""
    k.face(np.concatenate([P, (P * MIR)[::-1][1:-1]]), mat)


def _ecart(t, b):                                     # les sections se courbent autour de l'ouïe
    h = doux(t, 3.02, 3.55) * (1 - doux(t, 4.9, 6.0))
    return F.arc_ouie(b) * h


def th_levre(y, bas=False):
    t = float(F.t_de_y(y))
    z = float((F.z_bas if bas else F.z_haut)(y))
    return float(th_de(F.b_de_z(t, z), float(dv(t)[3])))


Y_GUEULE = (-199.6, -197.2, -193.6, -188.5, -182.5, -177.5, -174.15)
TC = float(F.t_de_y(-174.0))


def _peau_corps(k):
    th_c = th_levre(-174.0)
    TG = F.T_OUIE
    ts = [TC, 3.22, 3.5, TG - 0.42, TG - 0.20, TG - 0.03, TG + 0.012, TG + 0.16, 4.75, 5.3, 6.0, 6.7, 7.4, 8.1, 8.8, 9.4, 10.0, 10.5, 11.0, 11.6]
    P, Q, UV = nappe(ts, th_c, _ecart)
    dec = float(np.linalg.norm(P[0, 10] - peau(0.0, 2.2)))
    UV = UV + (dec, 0)
    deux_flancs(k, P, "PEAU", Q, UV)
    bouchon(k, P[-1])
    # la mâchoire du haut : la peau au-dessus de la ligne des lèvres, et le palais qui serre le canon
    H, QH, I = [], [], []
    for y in Y_GUEULE:
        t, tl = float(F.t_de_y(y)), th_levre(y)
        th = np.linspace(tl, PI, NH + 1)
        b = b_de(th, float(dv(t)[3]))
        H.append(rentre(peau(t, th, F.relief(t, b)), 1))
        QH.append(np.stack(np.broadcast_arrays(t, b), -1))
        ri, z = 7.6, float(F.z_haut(y))
        ph = np.linspace(PI / 2, math.asin(np.clip((z - ZB) / ri, -0.9, 0.9)), NB)
        I.append(np.concatenate([rentre(np.stack([ri * np.cos(ph), np.full(NB, y), ZB + ri * np.sin(ph)], 1), 1), H[-1][:1]]))
    H.append(P[0, NB:]); QH.append(Q[0, NB:]); I.append(P[0, :NB + 1])
    H, QH, I = np.array(H), np.array(QH), np.array(I)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=-1)[:, 2:-1].mean(1))])
    L = L - L[-1] + dec
    V = np.cumsum(np.concatenate([np.zeros((len(H), 1)), np.linalg.norm(np.diff(H[:, ::-1], axis=1), axis=-1)], 1), 1)[:, ::-1]
    deux_flancs(k, H, "PEAU", QH, np.stack([np.broadcast_to(L[:, None], V.shape), V], -1))
    for s in (1, -1):
        k.grille(I * (s, 1, 1), "BOUCHE", dec=(0, 700 * s))
        k.face(np.concatenate([H[0], I[0][:NB]]) * (s, 1, 1), "LEVRE")


# (y au coin, y où la lèvre quitte la joue, côté, rayon au coin, rayon au bout, y du bout, angle de départ autour du canon, rayon de l'arc)
LEVRES = {1: (-172.5, -198.0, 1.25, 2.3, -201.8, 24, 9.8), -1: (-173.5, -195.0, 1.2, 2.25, -198.8, 36, 9.8)}
_CHEMINS = {}


def chemin_levre(cote):
    """le boudin rouge : du coin gauche, le long de la bouche, autour du canon, jusqu'au coin droit ; (x, y, z, rayon)"""
    if cote in _CHEMINS:
        return _CHEMINS[cote]
    y0, y1, r_coin, r_bout, y_arc, ph_bout, R = LEVRES[cote]
    zl = F.z_haut if cote > 0 else F.z_bas
    L = []
    for y in np.linspace(y0, y1, 6):
        t = float(F.t_de_y(y))
        x = float(peau(t, th_levre(y, cote < 0))[0])
        q = (y - y0) / (y1 - y0)
        L.append((x - 0.5 - 0.5 * q, y, float(zl(y)) + cote * (0.2 + 0.4 * q), r_coin + (r_bout - r_coin) * q ** 0.8))
    for q in np.linspace(0, 1, 6)[1:]:
        ph = math.radians(ph_bout + (90 - ph_bout) * q)
        L.append((R * math.cos(ph), y1 + (y_arc - y1) * math.sin(q * PI / 2), ZB + cote * R * math.sin(ph), r_bout))
    L = np.array(L)
    L = np.concatenate([L, (L * (-1, 1, 1, 1))[::-1][1:]])
    for _ in range(3):                                  # le coude entre la joue et le bout du museau s'arrondit (sinon le boudin se replie sur lui-même)
        L = np.concatenate([L[:1], np.stack([L[:-1] * 0.75 + L[1:] * 0.25, L[:-1] * 0.25 + L[1:] * 0.75], 1).reshape(-1, 4), L[-1:]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L[:, :3], axis=0), axis=1))])
    _CHEMINS[cote] = np.stack([np.interp(np.linspace(0, s[-1], 23), s, L[:, i]) for i in range(4)], 1)
    return _CHEMINS[cote]


def _levre(k, cote):
    L = chemin_levre(cote)
    K.tube(k, L[:, :3], L[:, 3], 8, "LEVRE", haut=(0, 0, cote))


def rentre(P, cote):
    """le bois s'arrête DANS la lèvre : près du bout, la coque se resserre pour suivre le boudin"""
    L = chemin_levre(cote)
    L = L[L[:, 0] > 0]
    o = np.argsort(L[:, 1])
    lim = float(np.interp(P[0, 1], L[o, 1], L[o, 0])) + 0.3
    m = np.abs(P[:, 0]).max()
    return P * (min(1.0, lim / max(m, 1e-6)) if P[0, 1] < -190 else 1.0, 1, 1)


def _cercle_oeil(k, cote):
    c, n, a, h, q = F.oeil(cote)
    an = np.linspace(0, 2 * PI, 19)
    kk = np.linspace(0, 2 * PI, 7)
    G = np.array([[q + (a * math.cos(x) + h * math.sin(x)) * (6.05 + 1.25 * math.cos(y)) + n * 1.15 * math.sin(y) for y in kk] for x in an])
    k.grille(G, "OR", uv=np.array([[(x * 6, y * 1.2) for y in kk] for x in an]))


def _vis(k, p, n, r, h=1.5, seg=10, haut=(0, 1.0, 0)):
    """la vis du couteau : tête ronde fendue, en or ; Par = place sur la tête (mm)"""
    p, n = np.asarray(p, float), np.asarray(n, float)
    a = np.array(haut, float) - n * (np.array(haut, float) @ n)
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    an = np.linspace(0, 2 * PI, seg + 1)
    R = ((r, -1.2), (r, h * 0.35), (r * 0.86, h * 0.80), (r * 0.45, h), (0, h))
    G = np.array([[p + (a * math.cos(x) + b * math.sin(x)) * q + n * z for x in an] for q, z in R])
    d = np.array([[(s * math.cos(x), s * math.sin(x)) for x in an] for s in (r + 2.0, r, r * 0.86, r * 0.45, 0)])
    k.grille(G, "VIS", par=d * (3.6 / r), uv=d)
    k.face(G[0][:-1], "CACHE")


def _bande(k, ys, z_haut, z_bas, lb, lh, mat="ACIER_P"):
    """bande de visée : une section trapèze à arêtes abattues, le long de y"""
    S = [np.array([(lb / 2, zb), (lb / 2, zh - 1.1), (lh / 2, zh), (0, zh), (-lh / 2, zh), (-lb / 2, zh - 1.1), (-lb / 2, zb)]) * (1 if y < -54 else 0.84, 1) for y, zh, zb in zip(ys, z_haut, z_bas)]
    G = np.array([[(x, y, z) for x, z in s] for y, s in zip(ys, S)])
    k.grille(G, mat, par=np.stack([G[..., 1], G[..., 0]], -1))
    for i in (0, -1):
        k.face(G[i], mat)
    k.grille(np.stack([G[:, 0], G[:, -1]], 1), "CACHE")


Z_BANDE = 84.6
dos_z = lambda y: float(np.interp(y, F._D[F._u < 19, 0], F._D[F._u < 19, 1]))


def _bande_corps(k):
    ys = (-195.5, -189.0, -183.0, -150.0, -115.0, -80.0, -54.3, -53.9, -50.5)       # le bout plonge dans la bande de la carcasse : jamais deux aciers au même niveau
    _bande(k, ys, [dos_z(-195.5) + 0.2, 80.4, 84.0] + [Z_BANDE] * 4 + [Z_BANDE - 1.0] * 2, [dos_z(y) - 2.2 for y in ys], 7.6, 5.8)


def ruban(k, t0, t1, prof, mat, seg=14, par="mm"):
    """un manchon qui épouse la peau : prof = [(0..1 le long, gonflement mm)]"""
    for s in (1, -1):
        G, Q = [], []
        for q, h in prof:
            t = t0 + (t1 - t0) * q
            th = np.linspace(0, PI, seg + 1)
            G.append(peau(t, th, h) * (s, 1, 1))
        G = np.array(G)
        L = np.array([q for q, _ in prof]) * float(np.linalg.norm(peau(t1, 1.6) - peau(t0, 1.6)))
        A = np.cumsum(np.concatenate([[0], np.linalg.norm(np.diff(G[len(G) // 2], axis=0), axis=1)]))
        Q = np.stack(np.broadcast_arrays(L[:, None], A[None] * s), -1)
        k.grille(G, mat, par=Q, uv=Q)
    # bouts : enfoncés dans la peau
    for q, h in (prof[0], prof[-1]):
        bouchon(k, peau(t0 + (t1 - t0) * q, np.linspace(0, PI, seg + 1), h))


PROF_FIL = ((0, -0.8), (0.0, 0.75), (0.06, 1.15), (0.5, 1.2), (0.94, 1.15), (1.0, 0.75), (1.0, -0.8))


# =================================================================== LA MÂCHOIRE (fermée)
def _machoire(k):
    R_ART = 50.0 - float(dv(F.t_de_y(-172.0))[1][1]) - 0.5            # derrière le coin, son dos est un arc autour du pivot
    ys = (-196.8, -194.4, -190.6, -185.0, -179.5, -175.0, -172.0, -169.5, -167.2, -166.0)
    E, QE, I = [], [], []
    na, ni = 6, 6
    for y in ys:
        t = float(F.t_de_y(y))
        d, v, w, ex = dv(t)
        if y <= -174:
            zl = float(F.z_bas(y))
            th = np.linspace(0, float(th_de(F.b_de_z(t, zl), float(ex))), na + 1)
            p = rentre(peau(t, th, -0.45), -1)
        else:
            zl = 56.6
            zv = 50 - math.sqrt(max(R_ART ** 2 - (y + 172.0) ** 2, 0.3))
            th = np.linspace(0, PI / 2.15, na + 1)
            q = (1 - np.cos(th)) / (1 - math.cos(th[-1]))
            p = np.stack([(w - 0.6) * np.sin(th) ** 0.8, np.full(na + 1, y), zv + (zl - zv) * q], 1)
        E.append(p)
        QE.append(np.stack([np.full(na + 1, t), b_de(th, float(ex))], -1))
        ri = 7.9
        ph = np.linspace(math.asin(np.clip((zl - ZB) / ri, -0.95, 0.9)), -PI / 2, ni)
        I.append(np.concatenate([p[-1:], rentre(np.stack([ri * np.cos(ph), np.full(ni, y), ZB + ri * np.sin(ph)], 1), -1)]))
    E, QE, I = np.array(E), np.array(QE), np.array(I)
    for s in (1, -1):
        k.grille(E * (s, 1, 1), "PEAU", par=QE, dec=(0, 300 * s))
        k.grille(I * (s, 1, 1), "BOUCHE", dec=(300, 300 * s))
        k.face(np.concatenate([E[0], I[0][1:]]) * (s, 1, 1), "LEVRE")
        k.face(np.concatenate([E[-1], I[-1][1:]]) * (s, 1, 1), "CACHE")


def _oeil(k, cote):
    """une bille ; Par = place vue de face, en rayons de l'iris (vers l'arrière, vers le haut)"""
    c, n, a, h, _ = F.oeil(cote)
    R, seg = F.R_BILLE, 18
    an = np.linspace(0, 2 * PI, seg + 1)
    G, Q = [], []
    for p in np.radians((0, 14, 28, 42, 56, 68, 80, 100)):
        G.append([c + (n * math.cos(p) + (a * math.cos(x) + h * math.sin(x)) * math.sin(p)) * R for x in an])
        Q.append([(p * R / F.R_VU * 0.93 * math.cos(x), p * R / F.R_VU * 0.93 * math.sin(x)) for x in an])
    Q = np.array(Q)
    k.grille(G, "OEIL", par=Q, uv=Q * F.R_VU)
    k.face(np.array(G[-1])[:-1], "CACHE")


# =================================================================== ÉVENTAILS (nageoires, guidon, crête du chien)
def eventail(k, S, N, ep, nu, nv, mat, U=None, V=None, taille=(30, 20), bord_plat=False):
    """S(u, v) -> (..., 3) ; N = normale (vecteur, ou fonction) ; ep = demi-épaisseur ; un solide fermé à chants ronds ; Par = (u, v)"""
    U = np.linspace(0, 1, nu + 1) if U is None else U
    V = np.linspace(0, 1, nv + 1) if V is None else V
    UU, VV = np.meshgrid(U, V)
    P = S(UU, VV)
    n = N(UU, VV) if callable(N) else np.broadcast_to(np.asarray(N, float), P.shape)
    e = ep(UU, VV)[..., None]
    du = np.gradient(P, axis=1)
    du /= np.linalg.norm(du, axis=-1, keepdims=True) + 1e-9
    dv_ = np.gradient(P, axis=0)
    dv_ /= np.linalg.norm(dv_, axis=-1, keepdims=True) + 1e-9
    Q = np.stack([UU, VV], -1)
    plat = np.stack([UU * taille[0], VV * taille[1]], -1)
    bord0, bord1 = P[:, :1] - du[:, :1] * e[:, :1] * 0.7, P[:, -1:] + du[:, -1:] * e[:, -1:] * 0.7
    bout = P[-1:] + dv_[-1:] * e[-1:] * 0.7
    bout = np.concatenate([bord0[-1:], bout, bord1[-1:]], 1)        # coins fermés en un point : deux triangles, jamais un double volet
    for s in (1, -1):
        G = np.concatenate([bord0, P + n * e * s, bord1], 1)
        G = np.concatenate([G, bout], 0)
        q = np.concatenate([Q[:, :1] - (0.02, 0), Q, Q[:, -1:] + (0.02, 0)], 1)
        q = np.concatenate([q, q[-1:] + (0, 0.02)], 0)
        uv = np.concatenate([plat[:, :1] - (1.2, 0), plat, plat[:, -1:] + (1.2, 0)], 1)
        uv = np.concatenate([uv, uv[-1:] + (0, 1.2)], 0)
        k.grille(G, mat, q, uv * (s, 1) + (600 * s, 0))
    k.face(np.concatenate([bord0[0], (P + n * e)[0], bord1[0], (P - n * e)[0][::-1]]), "CACHE")


def _pectorale(k, cote):
    o, H, A, N = F.nageoire(cote)
    E = F.PECTORALE
    S = lambda u, v: (lambda q: o + A * q[..., :1] + H * q[..., 1:] + N * (2.2 * np.sin(PI * 0.5 * q[..., :1] / 34.0) - 0.9 * (q[..., :1] / 34) ** 2 * 2))(E.pt(u, v))
    eventail(k, S, N, E.ep, E.nu, E.nv, "NAG_P", U=E.U, V=E.V, taille=E.taille())
    # la charnière : un axe d'or, à demi noyé dans le flanc
    K.tube(k, [o + H * z for z in (-8.6, -7.8, 0, 7.8, 8.6)], (1.5, 2.1, 2.1, 2.1, 1.5), 8, "OR", haut=A)


def _guidon(k):
    E = F.GUIDON
    S = lambda u, v: (lambda q: np.stack([np.zeros(q.shape[:-1]), q[..., 0], q[..., 1]], -1))(E.pt(u, v))
    eventail(k, S, (1.0, 0, 0), E.ep, E.nu, E.nv, "NAG_V", U=E.U, V=E.V, taille=E.taille())


# --- les deux petites nageoires du dos, de part et d'autre du chien (ce que le joueur a sous les yeux)
T_DOS = (18.9, 22.7)


def nag_dos(cote):
    def S(u, v):
        out = np.zeros(u.shape + (3,))
        for i in np.ndindex(u.shape):
            t = T_DOS[0] + (T_DOS[1] - T_DOS[0]) * u[i]
            x = 8.3 + 1.5 * u[i]
            w, ex = float(dv(t)[2]), float(dv(t)[3])
            s = (x / w) ** (1 / ex)
            b = -(math.sqrt(1 - s * s)) ** ex
            p, n = F.sur_peau(t, b, 1.0)
            d = n + np.array((0.42, 0.0, 0.0))
            d /= np.linalg.norm(d)
            h = 8.4 * (math.sin(PI * min(1.0, 0.13 + 0.80 * u[i] ** 0.85)) ** 0.62)
            tg, _ = F.sur_peau(min(t + 0.25, 24), b, 1.0)
            tg = (tg - p) / np.linalg.norm(tg - p)
            out[i] = (p - d * 1.7 + d * (h + 1.7) * v[i] + tg * 3.4 * v[i] ** 1.4) * (cote, 1, 1)
        return out
    return S


def _nag_dos(k, cote):
    S = nag_dos(cote)

    def N(u, v):
        e = 0.02
        a = S(np.clip(u + e, 0, 1), v) - S(np.clip(u - e, 0, 1), v)
        b = S(u, np.clip(v + e, 0, 1)) - S(u, np.clip(v - e, 0, 1))
        n = np.cross(a, b)
        return n / np.linalg.norm(n, axis=-1, keepdims=True)
    eventail(k, S, N, lambda u, v: 1.45 - 0.45 * v, 9, 3, "NAG_D", taille=(36, 11))


# =================================================================== LA CARCASSE
def _peau_carcasse(k):
    ts = [10.95, 11.5, 12.0, 12.5, 13.0, 13.5, 14.0, 14.6, 15.2, 16.0, 16.8, 17.6, 18.2, 18.8, 19.3, 19.8, 20.3, 20.8, 21.3, 21.8, 22.3, 22.8, 23.4, 24.0, 24.7, 25.4, 26.0, 26.4]
    P, Q, UV = nappe(ts)
    deux_flancs(k, P, "PEAU", Q, UV)
    bouchon(k, P[0]); bouchon(k, P[-1])


def boite(k, x0, x1, y0, y1, z0, z1, mat="ACIER_S"):
    K.prisme(k, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], x0, x1, mat)


def prisme_y(k, xz, y0, y1, mat, mat_bord=None):
    """silhouette (x, z) extrudée en y"""
    Q = np.asarray(xz, float)
    for y in (y0, y1):
        k.face(np.column_stack([Q[:, 0], np.full(len(Q), y), Q[:, 1]]), mat, uv=Q + (0 if y == y0 else 400), par=Q)
    R = np.concatenate([Q, Q[:1]])
    L = K.cum(R)
    k.grille(np.stack([np.column_stack([R[:, 0], np.full(len(R), y), R[:, 1]]) for y in (y0, y1)]), mat_bord or mat,
             uv=np.stack([np.column_stack([np.full(len(R), y), L]) for y in (0, y1 - y0)]), dec=(0, 900))


def c_fenetre(k):
    K.revolution(k, [(F.Y_FEN[0], 0), (F.Y_FEN[0], F.R_FEN), (F.Y_FEN[1], F.R_FEN), (F.Y_FEN[1], 0)], 40, "ACIER_S", (0, ZC))


def c_passage(k):
    """le barillet sort à gauche : il monte un peu en tournant autour de la grue"""
    gx, gz, R = F.AXE_GRUE[0], F.AXE_GRUE[2], 54.9
    a = [(x, gz + math.sqrt(R * R - (x - gx) ** 2)) for x in np.linspace(-1.5, 34, 12)]
    # en bas à gauche, l'épaule de la carcasse s'efface juste assez pour laisser rouler le bord du barillet
    b = [(x, gz + math.sqrt(10.5 ** 2 - (x - gx) ** 2)) for x in np.linspace(14.6, 8.5, 7)]
    prisme_y(k, [(-1.5, 44.0)] + a + [(34, 24.0)] + b + [(7.0, 32.0)], F.Y_FEN[0] + 0.22, F.Y_FEN[1] - 0.22, "ACIER_S")


Y_GRUE = (-48.7, -43.5)
def c_grue1(k): boite(k, 4.3, 40, Y_GRUE[0] - 0.35, F.Y_FEN[0] + 1.0, 10.6, 41)
def c_grue2(k): boite(k, -5.9, 40, Y_GRUE[0] - 0.35, F.Y_FEN[0] + 1.0, 39.5, 53.2)
def c_chien(k): K.prisme(k, [(12.4, 99), (12.4, 58), (13.7, 44), (15.9, 36.4), (19.0, 33.4), (26.0, 33.2), (64, 51), (64, 99)], -4.5, 4.5, "ACIER_S")
def c_detente(k): K.prisme(k, [(-14.2, -6), (2.4, -6), (2.4, 14), (-2.0, 17), (-10.5, 17), (-14.2, 14)], -3.4, 3.4, "ACIER_S")


def c_anneau(k): K.prisme(k, [(-14.2, 0.8), (-0.6, 0.8), (-0.6, 17.5), (-14.2, 17.5)], -3.4, 3.4, "ACIER_S")      # la détente passe au travers, dans la carcasse


def _anneau(k):
    """l'anneau du couteau : plein, lourd, doublé d'or ; Par = (angle, tour du jonc)"""
    rm, hr = (F.AN_INT + F.AN_EXT) / 2, (F.AN_EXT - F.AN_INT) / 2
    an, kk = np.linspace(0, 2 * PI, 41), np.linspace(0, 2 * PI, 15)
    c, s = np.cos(kk), np.sin(kk)
    r, x = rm + hr * np.sign(c) * np.abs(c) ** 0.62, F.AN_X * np.sign(s) * np.abs(s) ** 0.62
    G = np.array([[(x[j], F.ANNEAU[0] + r[j] * math.cos(a), F.ANNEAU[1] + r[j] * math.sin(a)) for j in range(len(kk))] for a in an])
    Q = np.stack(np.meshgrid(an, kk, indexing="ij"), -1)
    k.grille(G, "ANNEAU", par=Q, uv=Q * (21.0, 4.9))


Z_CRAN, Y_CRAN, L_CRAN = 89.6, (5.0, 10.5), 5.8


def _hausse(k):
    """la bande d'acier se relève en vague et finit en cran de mire"""
    L = [(-54.0, Z_BANDE, 7.6), (-36.0, Z_BANDE, 7.6), (-22.0, Z_BANDE + 0.1, 7.6), (-12.0, 85.6, 8.6), (-4.0, 88.0, 10.6), (2.0, 91.2, 12.4), (Y_CRAN[0], 93.3, 13.2), (Y_CRAN[1], 93.4, 13.2), (11.9, 92.0, 12.8)]
    G = []
    for y, z, w in L:
        zb = dos_z(y) - 2.4
        c = 1.1 + 0.9 * float(doux(z, 86, 93))
        G.append([(x, y, q) for x, q in ((w / 2 + 0.5 * (z > 86), zb), (w / 2, z - c), (w / 2 - c * 0.8, z), (0, z), (-w / 2 + c * 0.8, z), (-w / 2, z - c), (-w / 2 - 0.5 * (z > 86), zb))])
    G = np.array(G)
    k.grille(G, "ACIER_P", par=np.stack([G[..., 1], G[..., 0]], -1))
    for i in (0, -1):
        k.face(G[i], "ACIER_P")
    k.grille(np.stack([G[:, 0], G[:, -1]], 1), "CACHE")


def c_cran(k):
    w = L_CRAN / 2
    prisme_y(k, [(-w, Z_CRAN), (w, Z_CRAN), (w + 0.25, 97), (-w - 0.25, 97)], -14, 16, "ACIER_S")


# =================================================================== LA CROSSE ET LA QUEUE
def _peau_crosse(k):
    N = F.NST
    ts = [25.75, 26.4, 27.2, 28.1, 29.0, 29.8, 30.6, 31.4, 32.1, 32.8, 33.5, 34.2, 34.9, 35.5, 36.1, 36.7, 37.2, 37.65, N]
    P, Q, UV = nappe(ts)
    k_ = P[-1] * (0, 1, 1) + np.array((0, 0.40, -0.92)) * (np.abs(P[-1][:, :1]) * 0.55)       # le bord de la queue est rond, jamais coupant
    P = np.concatenate([P, k_[None]])
    Q = np.concatenate([Q, Q[-1:] + (0.05, 0)])
    UV = np.concatenate([UV, UV[-1:] + (1.6, 0)])
    deux_flancs(k, P, "PEAU", Q, UV)
    bouchon(k, P[0])


PROF_VIR = ((0, -0.8), (0, 1.15), (0.12, 1.75), (0.28, 1.65), (0.34, 1.05), (0.66, 1.05), (0.72, 1.65), (0.88, 1.75), (1, 1.15), (1, -0.8))


# =================================================================== CANON, BARILLET, GRUE
def _canon(k):
    prof = [(-44.0, 0), (-44.0, 7.2), (-50.0, 7.2), (-50.5, 8.5), (-168.0, 8.5), (-228.0, 8.5), (-228.9, 9.1), (-229.6, 9.9), (-233.9, 9.9), (-235.0, 8.9), (-235.0, 6.6), (-234.2, 5.2), (-222.0, 4.6), (-222.0, 0)]
    K.revolution(k, prof, 28, ["CACHE", "ACIER_S", "CACHE", "CACHE", "ACIER_G", "ACIER_P", "ACIER_P", "ACIER_P", "ACIER_P", "ACIER_P", "ACIER_P", "ACIER_S", "ACIER_S"], (0, ZB), a0=PI)


pos_ch = lambda i, r=F.OFF_CH: (-math.sin(math.radians(60 * i)) * r, ZC + math.cos(math.radians(60 * i)) * r)      # 1 = haut, puis sens horaire vu de derrière


def _barillet(k):
    prof = [(CY1, 0), (CY1, 20.5), (CY1 - 0.9, 21.5), (1.4, 21.5), (0.7, 20.3), (-14.4, 20.3), (-15.0, 19.0), (-21.6, 19.0), (-22.2, 20.3), (-37.7, 20.3), (-38.4, 21.5), (CY0 + 0.9, 21.5), (CY0, 20.5), (CY0, 0)]
    K.revolution(k, prof, 36, ["ACIER_P", "ACIER_P", "ACIER_P", "ACIER_P", "ACIER_G", "OR", "OR", "OR", "ACIER_G", "ACIER_P", "ACIER_P", "ACIER_P", "ACIER_P"], (0, ZC), a0=PI)


def c_chambres(k):
    for i in range(6):
        K.revolution(k, [(CY0 - 2, 0), (CY0 - 2, F.R_CH), (CY1 + 2, F.R_CH), (CY1 + 2, 0)], 14, "ACIER_S", pos_ch(i), a0=0.2)


def _ejecteur(k):
    K.revolution(k, [(CY1 - 0.6, 0), (CY1 - 0.6, 8.9), (CY1 + 0.9, 8.9), (CY1 + 0.9, 3.0), (CY1 + 1.7, 2.6), (CY1 + 1.7, 0)], 18, ["CACHE", "OR", "OR", "ACIER_P", "ACIER_P"], (0, ZC))


def c_ejecteur(k):
    for i in range(6):
        K.revolution(k, [(CY1 - 3, 0), (CY1 - 3, 5.35), (CY1 + 3, 5.35), (CY1 + 3, 0)], 12, "OR", pos_ch(i))


def _tige(k):
    K.revolution(k, [(CY0 + 2, 0), (CY0 + 2, 2.2), (-49.0, 2.2), (-49.0, 0)], 10, "ACIER_P", (0, ZC))


def _cartouche(k, i):
    """culot d'or ; l'amorce est un des points rouges cerclés de crème du poisson"""
    c, y = pos_ch(i), CY1 + 1.5
    K.revolution(k, [(y, 0), (y, 4.45), (y - 0.35, 5.0), (y - 1.6, 5.0), (y - 1.6, 4.25), (-31.0, 4.2)], 14, ["CULOT", "CULOT", "CULOT", "CULOT", "CULOT"], c)
    K.revolution(k, [(-31.0, 4.2), (-35.5, 3.6), (-38.6, 2.2), (-39.8, 0)], 14, "BALLE", c)


def _grue(k):
    hors = [(5.9, 50.4), (9.8, 46.5), (12.1, 40), (12.75, 32), (12.7, 24), (12.3, 17), (11.5, 12.9), (8.5, 11.5)]
    ded = [(5.6, 12.9), (4.7, 17), (5.2, 25), (4.9, 33), (4.75, 39.9), (-2.0, 41.8), (-4.7, 44.3), (-5.1, 47.5), (-3.4, 50.5), (1.0, 51.8)]
    prisme_y(k, hors + ded, *Y_GRUE, "ACIER_P")


# =================================================================== CHIEN ET DÉTENTE
CHIEN = [(16.0, 41.5), (16.6, 46.0), (17.9, 52.5), (20.6, 59.0), (24.4, 64.6), (28.0, 69.0), (30.8, 71.2), (33.4, 69.2), (32.2, 65.6), (33.6, 60.6), (35.6, 55.0), (36.5, 50.0), (35.4, 46.3), (31.0, 43.6), (27.0, 40.2), (24.6, 36.9), (21.0, 35.6), (17.6, 36.9)]
NEZ = [(13.5, 60.6), (13.5, 64.4), (16.0, 65.2), (26.0, 64.5), (22.0, 57.0)]


def _crete(k):
    """la crête : une petite caudale d'acier, en éventail face au joueur"""
    o, d0, d1 = np.array((0, 29.8, 67.8)), np.array((0, 0.50, 0.87)), np.array((0, 0.93, 0.37))

    def S(u, v):
        a = (u - 0.5) * 2
        larg = 3.1 + (7.7 - 3.1) * v ** 1.25
        long_ = 14.2 * v * (1 - 0.14 * (1 - a ** 2) * v)                  # un peu fourchue
        d = d0 + (d1 - d0) * v[..., None] * 0.75
        d = d / np.linalg.norm(d, axis=-1, keepdims=True)
        p = o + d * long_[..., None]
        p[..., 0] = a * larg
        p[..., 2] -= 0.9 * a ** 2 * v
        return p

    def N(u, v):
        d = d0 + (d1 - d0) * v[..., None] * 0.75
        d = d / np.linalg.norm(d, axis=-1, keepdims=True)
        return np.stack([np.zeros(u.shape), -d[..., 2], d[..., 1]], -1)
    eventail(k, S, N, lambda u, v: 2.6 - 1.35 * v, 8, 4, "CRETE", taille=(17, 14))


DETENTE = [(-11.8, 13.2), (-4.4, 13.2), (-4.6, 7.5), (-6.0, 2.8), (-8.2, -1.8), (-10.6, -6.4), (-12.6, -9.8), (-14.0, -10.6), (-15.4, -9.9), (-15.5, -8.2), (-14.1, -5.6), (-12.5, -2.2), (-11.5, 2.2), (-11.4, 7.0)]       # un croissant à bout rond : jamais un hameçon


# =================================================================== ASSEMBLAGE
def construire(coll):
    """toutes les pièces dans la collection ; renvoie {nom: objet}, détail"""
    global K
    import bpy
    import outils_sheriff_bigcatch as K
    K.preparer(coll)
    p = K.piece
    A = "Corps_Poisson"
    p("Peau_corps", A, _peau_corps, vif=46)
    p("Levre_haut", A, lambda k: _levre(k, 1), vif=70)
    for s, n in COTES:
        p("Cercle_oeil_" + n, A, lambda k, s=s: _cercle_oeil(k, s), vif=70)
        q, nn = F.sur_peau(float(F.t_de_y(-171.0)), float(F.b_de_z(F.t_de_y(-171.0), 51.5)), s)
        p("Vis_machoire_" + n, A, lambda k, q=q, nn=nn: _vis(k, q, nn, 3.3), vif=48)
    p("Bande", A, _bande_corps, vif=30)
    p("Guidon", A, _guidon, vif=60)
    p("Ligature_1", A, lambda k: ruban(k, 10.55, 11.85, PROF_FIL, "FIL"), vif=50)
    p("Machoire_os", "Machoire", _machoire, vif=46)
    p("Levre_bas", "Machoire", lambda k: _levre(k, -1), vif=70)
    for s, n in COTES:
        p("Bille_" + n, "Oeil_" + n, lambda k, s=s: _oeil(k, s), vif=60)
        p("Pect_" + n, "Nageoire_" + n, lambda k, s=s: _pectorale(k, s), vif=60)
    C = "Corps_Carcasse"
    p("Peau_carcasse", C, _peau_carcasse, vif=42, coupes=[c_fenetre, c_passage, c_grue1, c_grue2, c_chien, c_detente])
    p("Anneau", C, _anneau, vif=70, coupes=[c_anneau])
    p("Hausse", C, _hausse, vif=32, coupes=[c_cran])
    for s, n in COTES:
        p("Nag_dos_" + n, C, lambda k, s=s: _nag_dos(k, s), vif=60)
    G = "Corps_Crosse"
    p("Peau_crosse", G, _peau_crosse, vif=60)
    p("Ligature_2", G, lambda k: ruban(k, 25.95, 27.5, PROF_FIL, "FIL"), vif=50)
    p("Virole", G, lambda k: ruban(k, 30.72, 31.34, PROF_VIR, "VIROLE", seg=12), vif=40)
    for s, n in COTES:
        q, nn = F.sur_peau(31.03, -0.05, s)
        p("Vis_virole_" + n, G, lambda k, q=q, nn=nn: _vis(k, q + nn * 1.0, nn, 3.3, haut=(0, 0.3, -1)), vif=48)
    p("Canon", "Corps_Canon", _canon, vif=36)
    p("Noyau", "Barillet", _barillet, vif=36, coupes=[c_chambres])
    p("Ejecteur", "Barillet", _ejecteur, vif=36, coupes=[c_ejecteur])
    p("Tige", "Barillet", _tige, vif=40)
    for i in range(6):
        p("Cart_%d" % (i + 1), "Barillet_Cartouche_%d" % (i + 1), lambda k, i=i: _cartouche(k, i), vif=40)
    p("Bras_grue", "Grue", _grue, biseau=0.55, vif=40)
    p("Col", "Chien", lambda k: K.prisme(k, CHIEN, -3.4, 3.4, "ACIER_P"), biseau=0.8, vif=34)
    p("Nez", "Chien", lambda k: K.prisme(k, NEZ, -2.4, 2.4, "ACIER_P"), vif=34)
    p("Crete", "Chien", _crete, vif=60)
    p("Lame", "Detente", lambda k: K.prisme(k, DETENTE, -2.7, 2.7, "ACIER_P"), biseau=0.8, vif=34)
    objs, detail = K.figer()
    une = objs["Barillet_Cartouche_1"].data              # six fois exactement la même cartouche : un seul dessin dans l'atlas
    for i in range(1, 6):
        o = objs["Barillet_Cartouche_%d" % (i + 1)]
        vieux, me = o.data, une.copy()
        a, b = pos_ch(i), pos_ch(0)
        d = np.array([a[0] - b[0], 0, a[1] - b[1]]) / 1000
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        me.vertices.foreach_set("co", (co.reshape(-1, 3) + d).astype(np.float32).ravel())
        o.data = me
        bpy.data.meshes.remove(vieux)
        me.name = o.name
        me.update()
    return objs, detail


PIECES = ["Corps_Poisson", "Machoire", "Oeil_G", "Oeil_D", "Nageoire_G", "Nageoire_D", "Corps_Canon", "Corps_Carcasse", "Corps_Crosse", "Barillet"] + \
         ["Barillet_Cartouche_%d" % i for i in range(1, 7)] + ["Grue", "Chien", "Detente"]
FIXES = [p for p in PIECES if p.startswith("Corps_")]


def reperes():
    m = lambda v: tuple(float(c) / 1000 for c in v)
    r = {"Prise": m(F.PRISE), "Haut": m(F.HAUT), "Bout": m(F.BOUT), "Centre": m(F.CENTRE), "Visee": m(F.VISEE), "AxeChien": m(F.AXE_CHIEN), "AxeDetente": m(F.AXE_DETENTE),
         "AxeGrue": m(F.AXE_GRUE), "AxeMachoire": m(F.AXE_MACHOIRE)}
    for s, n in COTES:
        r["AxeNageoire_" + n] = m(F.nageoire(s)[0])
        r["AxeOeil_" + n] = m(F.oeil(s)[0])
    return r


def pivots():
    """repère Blender en mètres, main droite : pos = point + R(axe, angle) * (pos0 - point), 0 = la pose modélisée"""
    R = reperes()
    a = lambda v: [round(float(c), 6) for c in v]
    L = [dict(pieces=["Machoire"], repere="AxeMachoire", point=a(R["AxeMachoire"]), axe=[1.0, 0.0, 0.0], min_deg=0, max_deg=18, pose_deg=0, role="machoire : positif = s'ouvre (le menton descend)")]
    for s, n in COTES:
        H = F.nageoire(s)[1]
        L.append(dict(pieces=["Nageoire_" + n], repere="AxeNageoire_" + n, point=a(R["AxeNageoire_" + n]), axe=a(-H * s), min_deg=0, max_deg=55, pose_deg=20,
                      role="nageoire : positif = s'écarte du corps, sur les deux flancs"))
    for s, n in COTES:
        c, r, ar, h, _ = F.oeil(s)
        L.append(dict(pieces=["Oeil_" + n], repere="AxeOeil_" + n, point=a(R["AxeOeil_" + n]), axe=a(h), axe2=a(ar), regard=a(r), min_deg=-8, max_deg=8, pose_deg=0,
                      role="bille : tourne en tous sens ; axe = gauche/droite, axe2 = haut/bas, regard = la direction de la pupille"))
    return L


def matiere_atlas(nom="BigCatch"):
    """la matière des 4 cartes livrées"""
    import bpy
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    for suf, prise in (("Couleur", "Base Color"), ("Metal", "Metallic"), ("Rugosite", "Roughness"), ("Normale", None)):
        f = os.path.join(ICI, "%s_%s.png" % (ID, suf))
        if not os.path.exists(f):
            continue
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(f, check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if suf == "Couleur" else "Non-Color"
        if prise:
            l.new(t.outputs[0], b.inputs[prise])
        else:
            q = n.new("ShaderNodeNormalMap")
            l.new(t.outputs[0], q.inputs["Color"])
            l.new(q.outputs[0], b.inputs["Normal"])
    return m


def monter_en_direct(collection, pause=0.0):
    """Dans un Blender ouvert : pose les pièces une à une dans `collection` (la sienne), depuis BigCatch_Sheriff.blend, avec les cartes peintes.
    N'efface et ne modifie rien d'autre. Renvoie {pièce: objet}. `pause` : secondes entre deux pièces (0 = d'un coup)."""
    import bpy
    avant = {m.name for m in bpy.data.materials}
    with bpy.data.libraries.load(os.path.join(ICI, "BigCatch_Sheriff.blend"), link=False) as (a, b):
        b.objects = [n for n in a.objects if n in PIECES or n.startswith("Marqueur_")]
    venus = {o.name.split(".")[0]: o for o in b.objects if o}
    ordre = ["Corps_Canon", "Corps_Poisson", "Machoire", "Oeil_G", "Oeil_D", "Corps_Carcasse", "Corps_Crosse", "Grue", "Barillet"] + ["Barillet_Cartouche_%d" % i for i in range(1, 7)] + \
            ["Detente", "Chien", "Nageoire_G", "Nageoire_D"]
    for n in ordre + sorted(k for k in venus if k.startswith("Marqueur_")):
        o = venus[n]
        collection.objects.link(o)
        if n.startswith("Marqueur_"):
            o.hide_render = True
            o.hide_set(True)
            continue
        if pause and not bpy.app.background:
            bpy.context.view_layer.update()
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
    return venus


if __name__ == "__main__":
    import bpy
    sys.path.insert(0, ICI)
    import suite_sheriff_bigcatch as Suite
    Suite.faire(sys.modules["__main__"], sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["tout"])
