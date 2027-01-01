# -*- coding: utf-8 -*-
"""
SIX SHOTS, finisher GULP (Sheriff BIG CATCH) : le leurre géant, ses bosses, son ombre.
    bash /c/Users/User/Documents/SixShots/blender/bundles/lancer_blender.sh <ce fichier>
Livre SheriffBigCatch_Effets.fbx (ReplicatedStorage.SheriffBigCatchEffets, lu par OutilsPremium.gabarits) et fiche.json.
Repère Blender : y = 0 au bout du museau, +y vers la queue, +z le dos, 1 unité = 1 stud. Dans le jeu : (x, y, z) -> (-x, z, y).
Un leurre articulé, en bois : tête (avec le palais et la gorge), mâchoire, avant, arrière, queue, deux pectorales, deux yeux qui roulent.
Chaque tronçon finit par une rotule qui entre dans le précédent : quand le corps plie, il n'y a pas de trou. Une seule image pour tout : SB_Leurre.png.
"""
import bpy
import json
import math
import os
import sys
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
sys.dont_write_bytecode = True
import formes_leurre as Fo
from formes_leurre import doux

RES = 1024
ILES = {"flanc": (4, 4, 936, 580), "laiton": (948, 4, 72, 580), "queue": (4, 592, 420, 250), "pectorale": (4, 850, 330, 168), "dorsale": (342, 850, 300, 120),
        "bouche": (432, 592, 236, 250), "oeil": (676, 592, 250, 250), "rotule": (934, 592, 86, 250), "vis": (650, 850, 120, 120)}      # (les mêmes que peindre_leurre.py)
PI = math.pi
FBX = os.path.join(D, "SheriffBigCatch_Effets.fbx")


def uv(nom, a, b):
    x, y, w, h = ILES[nom]
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float))
    return np.stack([(x + .5 + np.clip(a, 0, 1) * (w - 1)) / RES, (y + .5 + np.clip(b, 0, 1) * (h - 1)) / RES], -1)


AXE = lambda c: np.stack([c[:, 0] * 0, c[:, 1], c[:, 2] * 0], -1)
BOUCHE = lambda c: np.stack([c[:, 0] * 0, c[:, 1], Fo.BOUCHE(c[:, 1])], -1)
fixe = lambda *p: (lambda c: np.broadcast_to(np.array(p, float), c.shape))


class Maille:
    """des nappes de points (n x m), chacune avec ses UV. Une nappe regarde à l'opposé de `centre` (l'axe du corps), ou vers lui si sens = -1"""
    def __init__(s):
        s.v, s.f, s.t, s.n = [], [], [], 0

    def nappe(s, P, T, centre=AXE, sens=1):
        P, T = np.asarray(P, float), np.asarray(T, float)
        n, m = P.shape[:2]
        k, V, W = s.n, P.reshape(-1, 3), T.reshape(-1, 2)
        s.v.append(V)
        s.n += n * m
        i, j = [a.ravel() for a in np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")]
        a, b, c, d = i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j
        # la diagonale la plus courte : les courbes restent lisses
        g = np.linalg.norm(V[a] - V[c], axis=1) <= np.linalg.norm(V[b] - V[d], axis=1)
        F = np.concatenate([np.where(g[:, None], np.stack([a, b, c], -1), np.stack([a, b, d], -1)), np.where(g[:, None], np.stack([a, c, d], -1), np.stack([b, c, d], -1))])
        N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        ok = np.linalg.norm(N, axis=1) > 2e-6
        F, N = F[ok], N[ok]
        M = V[F].mean(1)
        if (N * (M - centre(M))).sum() * sens < 0:
            F = F[:, ::-1]
        s.f += (F + k).tolist()
        s.t += [W[f] for f in F]

    def deux(s, P, T, centre=AXE, sens=1):
        """la nappe, et son image dans le miroir x -> -x"""
        s.nappe(P, T, centre, sens)
        Q = np.array(P, float)
        Q[..., 0] *= -1
        m = np.array([-1, 1, 1])
        s.nappe(Q, T, lambda c: centre(c * m) * m, sens)

    def objet(s, nom, mat):
        V = np.concatenate(s.v)
        me = bpy.data.meshes.new(nom)
        # les points confondus sont soudés (ombrage continu), les UV restent par coin de face
        cle = np.round(V / 2e-4).astype(np.int64)
        _, i0, inv = np.unique(cle, axis=0, return_index=True, return_inverse=True)
        inv = np.asarray(inv).ravel()
        F, T = [], []
        for f, t in zip(s.f, s.t):
            g = [int(inv[i]) for i in f]
            if len(set(g)) == 3:
                F.append(g)
                T.append(t)
        me.from_pydata(V[i0].tolist(), [], F)
        u = me.uv_layers.new(name="UV")
        u.data.foreach_set("uv", np.array(T, float).ravel())
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        o = bpy.data.objects.new(nom, me)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.objects.active = o
        me.set_sharp_from_angle(angle=math.radians(52))
        me.update()
        s.nb, s.V = len(F), V
        return o


# ------------------------------------------------------------------ LES MORCEAUX
TH = lambda a, b, n: np.linspace(a, b, n + 1)
DEMI = 13                                          # pans par demi-tour
CONE = 0.965


def coque(M, ys, th0, th1, n, ech=None, serre=None):
    """une portion de peau : ys (stations) ; th0, th1 : angles, nombres ou fonctions de y ; ech(y, q) : échelle autour de l'axe"""
    ys = np.asarray(ys, float)
    P, T = [], []
    for y in ys:
        a, b = (f(y) if callable(f) else f for f in (th0, th1))
        th = a + (b - a) * np.linspace(0, 1, n + 1)
        if serre:
            th = a + (b - a) * serre(np.linspace(0, 1, n + 1))
        q = Fo.q_de(th)
        yy = np.full(n + 1, y)
        X = Fo.peau(yy, th)
        if ech is not None:
            k = ech(yy, q)[..., None]
            X = X * np.concatenate([k, np.ones_like(k), k], -1)
        P.append(X)
        T.append(uv("flanc", yy / Fo.L, q))
    M.deux(P, T)
    return np.array(P)


def rotule(M, y, avant, n=DEMI, prof=0.90, ech=0.985):
    """une demi-bille de bois, du même rayon que le corps en y ; avant : elle dépasse vers le museau"""
    th = np.linspace(0, PI, n + 1)
    B = Fo.peau(np.full(n + 1, y), th)
    r = (Fo.DOS(y) + Fo.VENTRE(y) + 2 * Fo.LARGE(y)) / 4 * prof
    P, T = [], []
    for a in np.linspace(0, PI / 2, 5):
        k = max(math.cos(a), 1e-3) * ech
        q = B * np.array([k, 1, k])
        q[:, 1] = y + (-1 if avant else 1) * r * math.sin(a)
        P.append(q)
        T.append(uv("rotule", np.full(n + 1, a / PI * 2), th / PI))
    M.deux(P, T, fixe(0, y, 0))


def ligature(M, y, demi, ech=1.0, dehors=0.055, n=DEMI):
    """un bourrelet de fil d'or autour du corps"""
    th = np.linspace(0, PI, n + 1)
    P, T = [], []
    for i, a in enumerate(np.linspace(0, PI, 6)):
        yy = y - demi * math.cos(a)
        B = Fo.peau(np.full(n + 1, yy), th) * np.array([ech, 1, ech])
        R = np.hypot(B[:, 0], B[:, 2])[:, None]
        N = B * np.array([1, 0, 1]) / np.maximum(R, 1e-6)
        P.append(B + N * (dehors * math.sin(a) ** 0.6 - 0.012))
        T.append(uv("laiton", np.full(n + 1, i / 5), th / PI))
    M.deux(P, T)


def eventail(M, E, ile, x0=0.0):
    """une nageoire dans le plan du corps (queue, dorsale, anale) : deux faces et une tranche"""
    U, W = np.meshgrid(np.linspace(0, 1, E.nu + 1), np.linspace(0, 1, E.nv + 1), indexing="ij")
    p, e = E.pt(U, W), E.ep(U, W)
    P = np.stack([e, p[..., 0], p[..., 1]], -1)
    T = uv(ile, U, W)
    M.deux(P, T, lambda c: c * np.array([0, 1, 1]))
    # la tranche : le tour libre, d'un flanc à l'autre (toujours crème : le bord de l'image)
    tour = [(0, j) for j in range(E.nv + 1)] + [(i, E.nv) for i in range(1, E.nu + 1)] + [(E.nu, j) for j in range(E.nv - 1, -1, -1)]
    A = np.array([P[q] for q in tour])
    Tt = uv(ile, np.full(len(tour), .5), np.ones(len(tour)))
    M.nappe(np.stack([A, A * np.array([-1, 1, 1])]), np.stack([Tt, Tt]), fixe(0, *P[E.nu // 2, E.nv // 2, 1:]))


# ------------------------------------------------------------------ LA TÊTE
YC, ZC = Fo.CHARNIERE
ST_MUSEAU = [0.0, 0.10, 0.28, 0.55, 0.95, 1.4, 1.9, YC]


def boucle_levre(y, haut, n):
    """de la lèvre (dehors) à la lèvre (dedans), puis le creux : points (x, y, z), a = 0 au bord, 1 au milieu du creux"""
    th = Fo.th_bouche(y)
    bord = Fo.peau(y, th)
    zm = float(Fo.BOUCHE(y))
    xi = bord[0] - 0.20 - 0.04 * doux(y, 0.3, 1.2)
    fond = float((Fo.DOS(y) - 0.25) if haut else (Fo.VENTRE(y) - 0.25))
    k = min(y / 0.95, 1)
    r = math.sqrt(max(1 - (1 - k) ** 2, 0))
    prof = max(0.05, min(0.74, 0.80) * (fond + (0 if haut else zm)) * (0.20 + 0.80 * r) - 0.08)
    s = 1 if haut else -1
    a = np.linspace(0, 1, n + 1)
    x = xi * np.cos(a * PI / 2) ** 0.85
    z = zm + s * prof * np.sin(a * PI / 2) ** 0.85
    P = np.stack([x, np.full(n + 1, y + 0.02), z], -1)
    return bord, P


def museau(M, haut, ys, ech=None):
    """une des deux mâchoires : la peau, la lèvre, le creux, le bout"""
    n, ni = 8, 4
    th0 = (Fo.th_bouche, PI) if haut else (Fo.th_bouche, 0.0)
    serre = lambda t: t ** 1.35                    # (des pans plus serrés près de la lèvre : elle est ronde)
    P, T = [], []
    for y in ys:
        a, b = Fo.th_bouche(y), th0[1]
        th = a + (b - a) * serre(np.linspace(0, 1, n + 1))
        X = Fo.peau(np.full(n + 1, y), th)
        q = Fo.q_de(th)
        if ech is not None:
            k = ech(y)
            X = X * np.array([k, 1, k])
        P.append(X)
        T.append(uv("flanc", np.full(n + 1, y / Fo.L), q))
    M.deux(P, T)
    # le dedans
    I, Ti, Bd = [], [], []
    for y, X in zip(ys, P):
        _, q = boucle_levre(y, haut, ni)
        if ech is not None:
            q = q * np.array([ech(y), 1, 1])
        q = np.concatenate([[X[0]], q])
        I.append(q)
        a = np.concatenate([[0], np.linspace(0.05, 1, ni + 1)])
        Ti.append(uv("bouche", np.full(ni + 2, 0.08 + 0.74 * y / YC), 0.5 + 0.5 * (1 - a) ** 1.0))
    M.deux(I, Ti, lambda c: BOUCHE(c) - np.array([0, 0, .1 if haut else -.1]), -1)
    # le bout : du dedans au dehors, par-dessus la lèvre
    o, i = P[0], I[0]
    m = len(o)
    u = np.linspace(0, 1, m)
    ii = np.stack([np.interp(u * (len(i) - 1), np.arange(len(i)), i[:, k]) for k in range(3)], -1)
    mid = (o + ii) / 2 + np.array([0, -0.075, 0])
    rouge = uv("bouche", np.full(m, 0.0), np.full(m, .5))
    M.deux([ii, mid, o], [rouge, rouge, rouge], fixe(0, .6, 0))


def tete():
    M = Maille()
    museau(M, True, ST_MUSEAU)
    # le crâne : de la charnière au bord de l'ouïe ; il s'évase, comme un couvercle posé sur le corps
    n = DEMI + 3
    th = np.linspace(0, PI, n + 1)
    # (le haut reprend exactement les points du museau, le bas ceux de la gorge)
    a = Fo.th_bouche(YC)
    th = np.concatenate([np.linspace(0, a, 8)[:-1], a + (PI - a) * np.linspace(0, 1, 10) ** 1.35])
    q = Fo.q_de(th)
    y1 = Fo.ouie(q)
    P, T = [], []
    for t in (0, .35, .72, 1.0):
        y = YC + (y1 - YC) * t
        X = Fo.peau(y, th)
        k = (1 + 0.040 * doux(t, 0.0, 0.9))
        P.append(X * np.array([k, 1, k]))
        T.append(uv("flanc", (y - (0.03 if t == 1 else 0)) / Fo.L, q))
    X = P[-1] * np.array([0.93, 1, 0.93]) + np.array([0, -0.02, 0])      # l'épaisseur du couvercle
    P.append(X)
    T.append(uv("flanc", (y1 + 0.02) / Fo.L, q))
    M.deux(P, T)
    # la gorge : un entonnoir sombre
    B = P[0]
    G, Tg = [B], [uv("bouche", np.full(len(th), .90), th / PI)]
    for k, y in ((.70, YC + .30), (.0, YC + .80)):
        C = B * np.array([k, 1, k]) * np.array([1, 0, 1]) + np.array([0, y, 0])
        G.append(C)
        Tg.append(uv("bouche", np.full(len(th), 1.0), th / PI))
    M.deux(G, Tg, fixe(0, YC - 3, 0), -1)
    # l'axe de la mâchoire : une vis de laiton de chaque côté
    x = Fo.x_flanc(YC, ZC)
    c = np.linspace(0, 2 * PI, 13)
    S, Ts = [], []
    for r, h in ((.24, -.10), (.24, .05), (.19, .09), (.001, .095)):
        S.append(np.stack([np.full(13, x + h), YC + r * np.cos(c), ZC + r * np.sin(c)], -1))
        Ts.append(uv("vis", .5 + .5 * r / .24 * np.cos(c), .5 + .5 * r / .24 * np.sin(c)))
    M.deux(S, Ts, fixe(x - .2, YC, ZC))
    # l'orbite : un anneau d'or
    C0, N, E1, E2 = repere_oeil()
    c = np.linspace(0, 2 * PI, 17)
    A, Ta = [], []
    for k in np.linspace(-.35 * PI, 1.15 * PI, 5):
        r, h = 0.545 + 0.075 * math.cos(k), 0.005 + 0.075 * math.sin(k)
        A.append(C0 + N * (Fo.R_OEIL - Fo.SAILLIE + h) + (E1 * np.cos(c)[:, None] + E2 * np.sin(c)[:, None]) * r)
        Ta.append(uv("laiton", np.full(17, .30 + .1 * math.sin(k)), c / (2 * PI)))
    M.deux(A, Ta, fixe(*(C0 + N * .05)))
    return M


def repere_oeil():
    """centre de la bille (flanc +x), sa direction, et deux axes dans le plan du flanc"""
    y, z = Fo.OEIL
    th = Fo.angle_de(y, z)
    p = Fo.peau(y, th)
    a, b = Fo.peau(y + .05, th) - Fo.peau(y - .05, th), Fo.peau(y, th + .05) - Fo.peau(y, th - .05)
    N = np.cross(a, b)
    N = N / np.linalg.norm(N)
    N = N if N[0] > 0 else -N
    N = N * np.array([1, .55, .75])                # (un peu plus tourné vers l'extérieur : on le voit mieux de côté)
    N /= np.linalg.norm(N)
    E1 = np.array([0, 1.0, 0]) - N * N[1]
    E1 /= np.linalg.norm(E1)
    E2 = np.cross(N, E1)
    E2 = E2 if E2[2] > 0 else -E2
    return p - N * (Fo.R_OEIL - Fo.SAILLIE), N, E1, E2


def oeil(cote):
    M = Maille()
    C, N, E1, E2 = repere_oeil()
    P, T = [], []
    an = np.linspace(0, 2 * PI, 17)
    for f in np.radians((0.01, 16, 31, 46, 60, 76, 100)):
        d = N * math.cos(f) + (E1 * np.cos(an)[:, None] + E2 * np.sin(an)[:, None]) * math.sin(f)
        P.append(C + d * Fo.R_OEIL)
        r = math.degrees(f) / 100 / 2
        T.append(uv("oeil", .5 + r * np.cos(an), .5 + r * np.sin(an)))
    m = np.array([cote, 1, 1])
    M.nappe(np.array(P) * m, T, fixe(*(C * m)))
    return M


def machoire():
    """la mâchoire du bas ; derrière la charnière elle rentre dans la tête"""
    M = Maille()
    ys = [0.0, 0.10, 0.28, 0.55, 0.95, 1.4, 1.9, YC - .02, 2.75, 3.0]
    museau(M, False, ys, lambda y: 1 - .012 * float(doux(y, 2.2, YC)) - .24 * float(doux(y, YC, 3.0)))
    return M


# ------------------------------------------------------------------ LE CORPS
def avant():
    M = Maille()
    n = DEMI
    # devant, une demi-bille tronquée, cachée dans la tête : quand la nuque plie, on voit du bois, pas un trou
    th = np.linspace(0, PI, n + 1)
    B0, C = Fo.peau(np.full(n + 1, Fo.Y_COU), th), .93
    P, T = [], []
    plein = np.radians(14 + 30 * doux(th, 1.75, 2.3))       # (moins avancée sous la ligne de la bouche : elle se verrait dans la gueule)
    for t in (1, .66, .33, 0):
        a = plein * t
        X = B0 * np.stack([C * np.cos(a), 0 * a, C * np.cos(a)], -1)
        X[:, 1] = Fo.Y_COU - 1.75 * np.sin(a)
        P.append(X)
        T.append(uv("rotule", np.full(n + 1, t), th / PI))
    M.deux(P, T)
    s = lambda y, q: 1 - (1 - C) * (1 - doux(y, Fo.ouie(q) - .16, Fo.ouie(q) - .02))
    coque(M, [Fo.Y_COU, 3.12, 3.28, 3.5, 3.9, 4.35, 4.8, 5.2, Fo.Y_JOINT], 0.0, PI, n, s)
    ligature(M, Fo.Y_JOINT - .02, .17)
    eventail(M, Fo.DORSALE, "dorsale")
    return M


def arriere():
    M = Maille()
    coque(M, [Fo.Y_JOINT, 5.9, 6.4, 6.8, Fo.Y_QUEUE], 0.0, PI, DEMI, lambda y, q: 1 - .02 * (1 - doux(y, Fo.Y_JOINT, Fo.Y_JOINT + .4)))
    rotule(M, Fo.Y_JOINT, True)
    ligature(M, Fo.Y_QUEUE - .02, .14, dehors=.065)
    eventail(M, Fo.ANALE, "dorsale")
    return M


def queue():
    M = Maille()
    rotule(M, Fo.Y_QUEUE, True, ech=.97)
    eventail(M, Fo.QUEUE, "queue")
    return M


def pectorale(cote):
    """plantée dans le flanc, couchée vers l'arrière, un peu tombante"""
    M = Maille()
    E = Fo.PECTORALE
    y, z = Fo.EPAULE
    x = Fo.x_flanc(y, z) - .02
    A = np.array([.10, .97, -.20])                 # la corde, vers l'arrière
    A /= np.linalg.norm(A)
    B = np.array([.80, .02, -.60])                 # l'envergure, vers le large et le bas
    B -= A * (A @ B)
    B /= np.linalg.norm(B)
    N = np.cross(A, B)
    U, W = np.meshgrid(np.linspace(0, 1, E.nu + 1), np.linspace(0, 1, E.nv + 1), indexing="ij")
    p, e = E.pt(U, W), E.ep(U, W)[..., None]
    O = np.array([x, y, z])
    H = O + A * p[..., :1] + B * p[..., 1:] + N * e
    G = O + A * p[..., :1] + B * p[..., 1:] - N * e
    T = uv("pectorale", U, W)
    tour = [(0, j) for j in range(E.nv + 1)] + [(i, E.nv) for i in range(1, E.nu + 1)] + [(E.nu, j) for j in range(E.nv - 1, -1, -1)]
    a, b = np.array([H[q] for q in tour]), np.array([G[q] for q in tour])
    Tt = uv("pectorale", np.full(len(tour), .5), np.ones(len(tour)))
    m, C = np.array([cote, 1, 1]), (H + G)[E.nu // 2, E.nv // 2] / 2
    M.nappe(H * m, T, lambda c: c - N * m)
    M.nappe(G * m, T, lambda c: c + N * m)
    M.nappe(np.stack([a, b]) * m, np.stack([Tt, Tt]), fixe(*(C * m)))
    return M


def bosse(y0, dessus, ry, rb, h):
    """un bout de ventre (ou de dos) repoussé du dedans, un genou, un coude ; la même peinture ; le bord passe sous la peau. On le voit de profil,
    dans la silhouette. Étirée en hauteur par le code : à 0,66 elle est rentrée sous la peau"""
    M = Maille()
    n, m = 9, 13
    P, T = [], []
    for u in np.linspace(-1, 1, n):
        t = np.linspace(-1, 1, m)
        y = np.full(m, y0 + u * ry)
        th = np.abs(t) * rb
        th = PI - th if dessus else th
        X = Fo.peau(y, th)
        X[:, 0] *= np.sign(t)
        g = np.clip(1 - (u * u + t * t), 0, 1)
        d = np.sqrt(u * u + t * t)
        k = h * g ** 1.25 - .08 * np.clip(d * 1.25 - 0.70, 0, 1)
        R = np.hypot(X[:, 0], X[:, 2])[:, None]
        X = X + X * np.array([.55, 0, 1]) / R * k[:, None]
        P.append(X)
        T.append(uv("flanc", y / Fo.L, Fo.q_de(th)))
    M.nappe(P, T)
    return M


def ombre():
    """la silhouette du poisson vue de dessus, à plat : 5,4 studs de long"""
    M = Maille()
    k = .60
    y = np.array([0, .25, .8, 1.6, 2.6, 3.6, 4.8, 6.0, 7.0, 7.6, 8.4, 8.9])
    w = np.array([.30, .75, 1.15, 1.45, 1.62, 1.55, 1.20, .72, .36, .62, 1.25, 1.05])
    P = [np.stack([x * w * k, (y - 4.5) * k, np.zeros(12)], -1) for x in (-1, 0, 1)]
    P[1][-1, 1] -= .45 * k
    P[1][-1, 2] = .004
    M.nappe(np.array(P), np.broadcast_to(uv("oeil", .02, .02), (3, 12, 2)), fixe(0, 0, -5))
    return M


PIECES = {"Leurre_Tete": tete, "Leurre_Machoire": machoire, "Leurre_Avant": avant, "Leurre_Arriere": arriere, "Leurre_Queue": queue,
          "Leurre_Nageoire_G": lambda: pectorale(1), "Leurre_Nageoire_D": lambda: pectorale(-1), "Leurre_Oeil_G": lambda: oeil(1), "Leurre_Oeil_D": lambda: oeil(-1),
          "Leurre_Bosse_1": lambda: bosse(4.25, False, .95, .95, .80), "Leurre_Bosse_2": lambda: bosse(3.55, True, .62, .85, .62), "Ombre": ombre}


def main():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mat = bpy.data.materials.new("SB_Leurre")
    mat.use_nodes = True
    N, Li = mat.node_tree.nodes, mat.node_tree.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    im = N.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(os.path.join(D, "SB_Leurre.png"))
    Li.new(im.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .45
    C, n, e1, e2 = repere_oeil()
    x = Fo.x_flanc(*Fo.EPAULE) - .02
    fiche = {"repere": "Blender : y = 0 au museau, +y vers la queue, +z le dos, 1 = 1 stud. Dans le jeu : (-x, z, y).", "image": "SB_Leurre.png",
             "pivots": {"Cou": [0, Fo.Y_COU, 0], "Joint": [0, Fo.Y_JOINT, 0], "Queue": [0, Fo.Y_QUEUE, 0], "Machoire": [0, YC, ZC],
                        "Regard_G": [float(v) for v in C + n], "Regard_D": [-float(C[0] + n[0]), float(C[1] + n[1]), float(C[2] + n[2])],
                        "Oeil_G": [float(v) for v in C], "Oeil_D": [-float(C[0]), float(C[1]), float(C[2])],
                        "Nageoire_G": [x, *Fo.EPAULE], "Nageoire_D": [-x, *Fo.EPAULE]}, "objets": {}}
    fiche["pivots"] = {k: [round(float(a), 4) for a in v] for k, v in fiche["pivots"].items()}
    total, objs, points = 0, [], {}
    for nom, f in PIECES.items():
        M = f()
        o = M.objet(nom, mat)
        objs.append(o)
        co = np.array([v.co for v in o.data.vertices])
        fiche["objets"][nom] = {"triangles": M.nb, "min": [round(float(a), 4) for a in co.min(0)], "max": [round(float(a), 4) for a in co.max(0)]}
        U = [np.array((a, b, c), float) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if a or b or c]
        points[nom] = [[round(float(a), 3) for a in co[i]] for i in sorted({int((co @ u).argmax()) for u in U})]
        total += M.nb
        print("  %-20s %5d triangles  x %.2f  y %.2f a %.2f  z %.2f a %.2f" % (nom, M.nb, co[:, 0].max(), co[:, 1].min(), co[:, 1].max(), co[:, 2].min(), co[:, 2].max()))
    fiche["triangles"] = total
    print("  TOTAL", total)

    def marqueur(nom, p):
        M = Maille()
        c = .01
        q = np.array([[[p[0] - c, p[1] - c, p[2] - c], [p[0] + c, p[1] - c, p[2] - c], [p[0] + c, p[1] + c, p[2] - c], [p[0] - c, p[1] + c, p[2] - c], [p[0] - c, p[1] - c, p[2] - c]],
                      [[p[0] - c, p[1] - c, p[2] + c], [p[0] + c, p[1] - c, p[2] + c], [p[0] + c, p[1] + c, p[2] + c], [p[0] - c, p[1] + c, p[2] + c], [p[0] - c, p[1] - c, p[2] + c]]])
        M.nappe(q, np.zeros((2, 5, 2)), fixe(*p))
        M.objet("Marqueur_" + nom, mat)
    marqueur("Origine", (0, 0, 0))
    marqueur("Haut", (0, 0, 1))
    marqueur("Avant", (0, -1, 0))
    for k, v in fiche["pivots"].items():
        marqueur(k, v)
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(fiche, h, ensure_ascii=False, indent=1)
    with open(os.path.join(D, "etude", "points.json"), "w", encoding="utf-8") as h:       # (le bord de chaque pièce, pour les contrôles du banc)
        json.dump(points, h)
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="OFF", use_tspace=False,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="COPY", embed_textures=True)
    print("EXPORT", FBX, os.path.getsize(FBX), "octets")


if __name__ == "__main__":
    main()
