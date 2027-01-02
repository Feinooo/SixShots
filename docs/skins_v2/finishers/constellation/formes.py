# -*- coding: utf-8 -*-
"""
Les volumes de CONSTELLATION et NEW PLANET, par le calcul (numpy seul). Lus par objets.py (export FBX) et par etude/rendu.py (images d'étude).
Repère du JEU : y = le haut, -z = l'avant. La planète a un rayon de 1 (le code la met à sa taille) ; l'axe de ses pôles est y.
formes() -> { nom : (S sommets (n,3), T triangles (m,3), C couleurs par coin (m,3,3) en sRGB de 0 à 1, N normales par coin (m,3,3)) }
Ce qui change de couleur pendant l'effet ou avec la couleur du skin est en gris neutre, teinté par `Color` dans le code.
"""
import numpy as np

PI = np.pi
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
lisse = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def geode(n):
    """icosaèdre divisé n fois : 20 n² triangles, sommets sur la sphère de rayon 1"""
    p = (1 + 5 ** .5) / 2
    A = unit(np.array([(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)], float))
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    S, D, T = [], {}, []

    def point(q):
        k = tuple(np.round(q, 6))
        if k not in D:
            D[k] = len(S)
            S.append(q)
        return D[k]
    for a, b, c in F:
        a, b, c = A[a], A[b], A[c]
        G = [[point(unit(a * (n - i - j) + b * i + c * j)) for j in range(n - i + 1)] for i in range(n + 1)]
        for i in range(n):
            for j in range(n - i):
                T.append((G[i][j], G[i + 1][j], G[i][j + 1]))
                if j < n - i - 1:
                    T.append((G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]))
    S, T = np.array(S), np.array(T)
    # (un pôle bien droit : on tourne un peu la géode pour qu'aucune arête ne dessine l'équateur)
    c, s = np.cos(.35), np.sin(.35)
    return S @ np.array([(1, 0, 0), (0, c, -s), (0, s, c)]), T


def bruit(n, graine, f=3.0, octaves=3):
    """bruit doux sur la sphère (somme de sinus dans des directions tirées au sort), de -1 à 1"""
    r = np.random.default_rng(graine)
    v, a = np.zeros(n.shape[:-1]), 1.0
    for _ in range(octaves):
        for _ in range(4):
            d = unit(r.normal(size=3))
            v += a * np.sin(n @ d * f * r.uniform(.8, 1.3) + r.uniform(0, 6.3)) / 4
        a, f = a * .5, f * 2.1
    return v / 1.2


def normales(S, T, doux=True):
    a, b, c = S[T[:, 0]], S[T[:, 1]], S[T[:, 2]]
    f = np.cross(b - a, c - a)
    if not doux:
        return np.repeat(unit(f)[:, None], 3, 1)
    N = np.zeros_like(S)
    for i in range(3):
        np.add.at(N, T[:, i], f)
    return unit(N)[T]


def gris(c, T):
    """une valeur par sommet -> couleurs par coin"""
    c = np.clip(c, 0, 1)
    return np.repeat(c[T][..., None], 3, -1) if c.ndim == 1 else c[T]


# ------------------------------------------------------------------ LA PLANÈTE
# continents : direction, rayon (radians). Le premier est la prairie du pôle nord, où elle se tient debout
def dir_(lat, lon):
    a, b = np.radians(lat), np.radians(lon)
    return np.array((np.cos(a) * np.sin(b), np.sin(a), -np.cos(a) * np.cos(b)))


TERRES = [(90, 0, .40), (18, 10, .52), (-16, 34, .34), (30, 128, .40), (-8, 150, .46), (-34, 128, .26), (22, 240, .50), (-22, 262, .36), (4, 292, .24), (-42, 205, .24), (-88, 0, .34)]
ILES = [(-8, 88, .10), (10, 78, .085), (-28, 76, .07), (38, 62, .09), (-30, 318, .10), (36, 330, .11), (2, 196, .09)]


def altitude(n):
    """distance à la côte, en radians : > 0 dans les terres"""
    tordu = unit(n + .16 * np.stack([bruit(n, 3, 3.2), bruit(n, 4, 3.2), bruit(n, 5, 3.2)], -1))
    h = np.full(n.shape[:-1], -9.0)
    for la, lo, r in TERRES + ILES:
        h = np.maximum(h, r - np.arccos(np.clip(tordu @ dir_(la, lo), -1, 1)))
    return h


def roche():
    S, T = geode(8)
    h, b = altitude(S), bruit(S, 21, 7)
    r = .955 + .060 * lisse(h, -.10, .035) + .010 * b * lisse(h, .05, .2) + .006 * b
    g = .80 + .16 * b + .10 * lisse(h, -.15, .1)
    V = S * r[:, None]
    return V, T, gris(g, T), normales(V, T)


def ocean():
    S, T = geode(7)
    h = altitude(S)
    c = lisse(h, -.26, -.02)[:, None]
    fond, bord = np.array((.44, .54, .80)), np.array((1, 1, 1.))
    c = fond + (bord - fond) * c ** 1.3
    return S, T, gris(c, T), normales(S, T)


def vert():
    S, T = geode(10)
    h, b = altitude(S), bruit(S, 33, 6)
    relief = lisse(h, .12, .30)
    r = np.where(h > .045, 1.030 + .012 * b + .055 * relief * (.55 + .45 * bruit(S, 9, 5)), .955)
    plat = S[:, 1] > np.cos(.20)                                    # le pôle nord : plat, elle s'y tient debout
    r = np.where(plat, 1.040, r)
    g = .70 + .20 * lisse(h, .03, .12) - .26 * relief + .10 * b
    V = S * r[:, None]
    garde = (h[T] > .045).any(1)
    U, T = np.unique(T[garde], return_inverse=True)
    T = T.reshape(-1, 3)
    V, g = V[U], g[U]
    # (une teinte un peu plus chaude sur la côte, plus froide en hauteur : même multipliée par un vert, on voit la différence)
    c = np.stack([g * 1.04, g, g * .92], -1)
    return V, T, gris(c, T), normales(V, T)


def boule(centre, rayons, n=2, repere=None, garde=None):
    S, T = geode(n)
    V = S * np.array(rayons)
    if repere is not None:
        V = V @ np.array(repere)
    V = V + centre
    N = unit(S / np.array(rayons))
    if repere is not None:
        N = N @ np.array(repere)
    if garde is not None:
        T = T[garde(V[T].mean(1))]
    return V, T, N[T]


def souder(L):
    """[(S, T, C, N)] -> un seul maillage"""
    S, T, C, N, k = [], [], [], [], 0
    for s, t, c, n in L:
        S.append(s), T.append(t + k), C.append(c), N.append(n)
        k += len(s)
    return np.concatenate(S), np.concatenate(T), np.concatenate(C), np.concatenate(N)


NUAGES = [(24, 52, .22, 1), (-20, 352, .25, -1), (6, 110, .18, 1), (34, 186, .24, -1), (-26, 222, .22, 1), (12, 318, .20, -1), (-44, 84, .20, 1)]


def nuages():
    L = []
    for la, lo, t, sens in NUAGES:
        c = dir_(la, lo)
        e = unit(np.cross((0, 1, 0), c))
        n = np.cross(c, e)
        M = np.stack([e, c, n])
        boules = [(0, 0, 1.0), (-.95 * sens, .05, .72), (.92 * sens, -.08, .78), (1.62 * sens, .10, .46)]
        places = [(c * 1.085 + (e * x + n * y) * t, t * k) for x, y, k in boules]
        for i, (p, r) in enumerate(places):
            def garde(q, i=i):
                ok = np.linalg.norm(q, axis=1) > 1.06
                for j, (p2, r2) in enumerate(places):
                    if j != i:
                        d = (q - p2) @ M.T / (np.array((1, .50, .86)) * r2)
                        ok &= np.linalg.norm(d, axis=1) > .86
                return ok
            V, T, N = boule(p, np.array((1, .50, .86)) * r, 2, M, garde)
            haut = (N * unit(V[T])).sum(-1)
            g = .84 + .16 * lisse(haut, -.1, .75)
            L.append((V, T, np.stack([g, g * 1.0 + .0, np.minimum(g * 1.04, 1)], -1), N))
    return souder(L)


def anneau_or(n=44):
    """trois bandes d'or dans le plan de l'équateur ; l'éclat tourne avec lui"""
    L = []
    a = np.arange(n + 1) / n * 2 * PI
    u = np.stack([np.cos(a), 0 * a, np.sin(a)], -1)
    glint = .66 + .34 * np.abs(np.cos(a * 1.0 + .4)) ** 6
    for r0, r1, e, k, flanc in ((1.36, 1.50, .012, .72, False), (1.57, 1.86, .024, 1.0, True), (1.91, 1.985, .012, .84, False)):
        rr = np.linspace(r0, r1, 3 if flanc else 2)
        for s in (1, -1):
            for i, (x, y) in enumerate(zip(rr, rr[1:])):
                S = np.concatenate([u * x + (0, s * e, 0), u * y + (0, s * e, 0)])
                j = np.arange(n)
                T = np.concatenate([np.stack([j, n + 1 + j, n + 2 + j], 1), np.stack([j, n + 2 + j, j + 1], 1)])
                if s < 0:
                    T = T[:, ::-1]
                if (np.cross(S[T[0, 1]] - S[T[0, 0]], S[T[0, 2]] - S[T[0, 0]])[1] > 0) != (s > 0):
                    T = T[:, ::-1]
                g = np.concatenate([glint * k * (.80 if i == 0 and flanc else 1.0), glint * k * (1.0 if i == 0 and flanc else .86)])
                L.append((S, T, gris(g, T), np.tile((0., s, 0.), (len(T), 3, 1))))
        if flanc:
            for r, s in ((r0, -1), (r1, 1)):
                S = np.concatenate([u * r + (0, e, 0), u * r - (0, e, 0)])
                j = np.arange(n)
                T = np.concatenate([np.stack([j, n + 1 + j, n + 2 + j], 1), np.stack([j, n + 2 + j, j + 1], 1)])
                nn = np.cross(S[T[0, 1]] - S[T[0, 0]], S[T[0, 2]] - S[T[0, 0]])
                if (nn @ u[0] > 0) != (s > 0):
                    T = T[:, ::-1]
                L.append((S, T, gris(np.full(len(S), .95), T), (np.concatenate([u, u]) * s)[T]))
    return souder(L)


def lune():
    S, T = geode(3)
    r, g = np.ones(len(S)), .92 + .06 * bruit(S, 8, 4)
    for la, lo, k in ((20, 10, .42), (-25, 40, .30), (35, 80, .34), (-10, 120, .46), (-45, -30, .36), (10, 190, .44), (40, 240, .32), (-25, 280, .42), (5, 320, .26)):
        d = np.arccos(np.clip(S @ dir_(la, lo), -1, 1)) / k
        r -= .085 * (1 - lisse(d, .55, .95)) - .035 * np.exp(-((d - 1.0) / .16) ** 2)
        g -= .26 * (1 - lisse(d, .6, .98))
    V = S * r[:, None]
    return V, T, gris(g, T), normales(V, T)


def arbre():
    """un tout petit arbre, pied en y = 0, 1 de haut : tronc et deux boules (couleurs peintes, elles ne changent pas)"""
    L = []
    n = 6
    a = np.arange(n) / n * 2 * PI
    u = np.stack([np.cos(a), 0 * a, np.sin(a)], -1)
    S = np.concatenate([u * .085, u * .055 + (.03, .50, 0)])
    j = np.arange(n)
    T = np.concatenate([np.stack([j, n + j, n + (j + 1) % n], 1), np.stack([j, n + (j + 1) % n, (j + 1) % n], 1)])
    L.append((S, T, np.tile(np.array((120, 78, 48)) / 255, (len(T), 3, 1)), np.concatenate([u, u])[T]))
    for p, r, k in (((.02, .66, 0), .30, 1.0), ((.05, .90, .02), .20, 1.12)):
        V, T, N = boule(np.array(p), (r, r * .92, r), 2)
        g = (.74 + .30 * lisse(N[..., 1], -.6, .8))[..., None] * k
        L.append((V, T, np.clip(np.array((92, 176, 74)) / 255 * g, 0, 1), N))
    return souder(L)


# ------------------------------------------------------------------ LES PLAQUES (14 morceaux d'écorce, chacun autour de son propre centre)
def voronoi():
    n = 14
    i = np.arange(n) + .5
    y, a = 1 - 2 * i / n, PI * (1 + 5 ** .5) * i
    P = np.stack([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)], -1)
    P = unit(P + .14 * np.random.default_rng(5).normal(size=P.shape))
    R = []
    for k in range(n):                                              # la cellule : on rabote un grand polygone par les plans médiateurs
        c = P[k]
        x = unit(np.cross(c, (.3, 1, .2)))
        z = np.cross(x, c)
        poly = [(-3., -3.), (3., -3.), (3., 3.), (-3., 3.)]        # (projection centrale : les grands cercles y sont des droites)
        for m in range(n):
            if m == k:
                continue
            d = c - P[m]
            A, B, C = d @ x, d @ z, d @ c
            Q = []
            for p, q in zip(poly, poly[1:] + poly[:1]):
                u, v = A * p[0] + B * p[1] + C, A * q[0] + B * q[1] + C
                if u >= 0:
                    Q.append(p)
                if u * v < 0:
                    t = u / (u - v)
                    Q.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
            poly = Q
        R.append((c, np.array([unit(c + x * p[0] + z * p[1]) for p in poly])))
    return R


def plaque(c, poly):
    # (arêtes courtes retirées, côtés coupés en deux et un peu tordus : de la roche, pas un ballon de foot)
    q = [p for p, r in zip(poly, np.roll(poly, 1, 0)) if np.linalg.norm(p - r) > .10]
    b = []
    for p, r in zip(q, q[1:] + q[:1]):
        b += [p, unit((p + r) / 2 + .05 * bruit(((p + r) / 2)[None], 44, 9)[0] * c)]
    b = np.array(b)
    n = len(b)
    vers = lambda k: unit(c + (b - c) * k)
    bosse = lambda d: (1.0 + .022 * bruit(d, 52, 6))[:, None]
    A = [vers(.50), vers(.86), vers(.94), vers(.90)]
    R = [A[0] * bosse(A[0]), A[1] * bosse(A[1]), A[2] * .955, A[3] * .80]
    S = np.concatenate([(c * 1.012)[None]] + R)
    T = []
    for j in range(n):
        T.append((0, 1 + j, 1 + (j + 1) % n))
        for k in range(3):
            a0, a1, b0, b1 = 1 + k * n + j, 1 + k * n + (j + 1) % n, 1 + (k + 1) * n + j, 1 + (k + 1) * n + (j + 1) % n
            T += [(a0, b0, b1), (a0, b1, a1)]
    k = 1 + 3 * n
    T += [(k, k + j + 1, k + j) for j in range(1, n - 1)]           # le dessous, fermé (on le voit quand elles arrivent)
    T = np.array(T)
    f = np.cross(S[T[:, 1]] - S[T[:, 0]], S[T[:, 2]] - S[T[:, 0]])
    if (f[0] @ c) < 0:
        T = T[:, ::-1]
    g = np.concatenate([[.80], np.full(n, .78), np.full(n, .92), np.full(n, .66), np.full(n, .40)]) + .10 * bruit(unit(S), 61, 8)
    return S, T, gris(g, T), normales(S, T, False)


def lave():
    S, T = geode(6)
    g = .88 + .12 * bruit(S, 70, 7)
    return S, T, gris(g, T), normales(S, T)


# ------------------------------------------------------------------ LA CONSTELLATION
def astre():
    """l'étoile à quatre branches, 1 d'une pointe à l'autre, face à -z et à +z : un bijou à facettes, plus clair au coeur"""
    a = np.arange(16) / 16 * 2 * PI
    R = {0: .50, 2: .215, 1: .118, 3: .118}
    r = np.array([.50 if i % 4 == 0 else .225 if i % 4 == 2 else .125 for i in range(16)])
    B = np.stack([np.sin(a) * r, np.cos(a) * r, 0 * a], -1)
    S = np.concatenate([B, [(0, 0, -.105), (0, 0, .105)]])
    T, C = [], []
    for i in range(16):
        j = (i + 1) % 16
        for s, t in ((16, (16, i, j)), (17, (17, j, i))):
            T.append(t)
            cote = .80 if i % 2 == 0 else 1.0                       # (une facette sur deux plus sombre : on voit qu'elle est taillée)
            C.append([(1, 1, 1) if v >= 16 else (cote, cote, cote) for v in t])
    T, C = np.array(T), np.array(C, float)
    f = np.cross(S[T[0, 1]] - S[T[0, 0]], S[T[0, 2]] - S[T[0, 0]])
    if f[2] > 0:
        T, C = T[:, ::-1], C[:, ::-1]
    return S, T, C, normales(S, T, False)


def trait(n=6):
    """un trait d'or : une baguette debout, 1 de long, 1 de large (le code règle les deux), qui s'affine aux deux bouts"""
    a = (np.arange(n) + .5) / n * 2 * PI
    u = np.stack([np.cos(a), 0 * a, np.sin(a)], -1) * .5
    H = ((-.5, .30), (-.40, 1.), (.40, 1.), (.5, .30))
    S = np.concatenate([u * k + (0, y, 0) for y, k in H])
    T = []
    for h in range(3):
        for j in range(n):
            a0, a1, b0, b1 = h * n + j, h * n + (j + 1) % n, (h + 1) * n + j, (h + 1) * n + (j + 1) % n
            T += [(a0, b0, b1), (a0, b1, a1)]
    T = np.array(T)
    g = np.tile(np.array([.86 + .14 * np.cos(2 * x) for x in a]), 4)
    return S, T, gris(g, T), np.tile(unit(u), (4, 1))[T]


def anneau_tete(n=32, c=6, e=.030):
    """le rond de la tête : 1 de diamètre, face à -z"""
    a, b = np.arange(n) / n * 2 * PI, np.arange(c) / c * 2 * PI
    R = .5 - e
    S = np.array([((R + e * np.cos(y)) * np.cos(x), (R + e * np.cos(y)) * np.sin(x), e * np.sin(y)) for x in a for y in b])
    N = np.array([(np.cos(y) * np.cos(x), np.cos(y) * np.sin(x), np.sin(y)) for x in a for y in b])
    T = []
    for i in range(n):
        for j in range(c):
            p, q, r, s = i * c + j, ((i + 1) % n) * c + j, ((i + 1) % n) * c + (j + 1) % c, i * c + (j + 1) % c
            T += [(p, q, r), (p, r, s)]
    T = np.array(T)
    f = np.cross(S[T[0, 1]] - S[T[0, 0]], S[T[0, 2]] - S[T[0, 0]])
    if f @ N[T[0, 0]] < 0:
        T = T[:, ::-1]
    return S, T, gris(.9 + .1 * N[:, 1], T), N[T]


def visage():
    """son visage, dans le rond de la tête (1 de diamètre), face à -z : deux yeux en étoile et un sourire"""
    L = []
    for x in (-.17, .17):
        S, T, C, _ = astre()
        V = S * np.array((.21, .34, .25)) + (x, .075, 0)
        L.append((V, T.copy(), C * 0 + 1, normales(V, T, False)))
    n, c, e = 9, 5, .030
    a, b = np.radians(np.linspace(212, 328, n + 1)), np.arange(c) / c * 2 * PI
    k = e * np.sqrt(np.clip(np.sin(np.linspace(.12, PI - .12, n + 1)), 0, 1))
    S = np.array([((.235 + k[i] * np.cos(y)) * np.cos(x), (.235 + k[i] * np.cos(y)) * np.sin(x) - .005, k[i] * np.sin(y)) for i, x in enumerate(a) for y in b])
    N = np.array([(np.cos(y) * np.cos(x), np.cos(y) * np.sin(x), np.sin(y)) for x in a for y in b])
    T = []
    for i in range(n):
        for j in range(c):
            p, q, r, s = i * c + j, (i + 1) * c + j, (i + 1) * c + (j + 1) % c, i * c + (j + 1) % c
            T += [(p, q, r), (p, r, s)]
    T = np.array(T)
    L.append((S, T, np.ones((len(T), 3, 3)), N[T]))
    return souder(L)


def formes():
    F = {"Lave": lave(), "Roche": roche(), "Ocean": ocean(), "Vert": vert(), "Nuages": nuages(), "Anneau_Or": anneau_or(), "Lune": lune(), "Arbre": arbre(),
         "Astre": astre(), "Trait": trait(), "Anneau_Tete": anneau_tete(), "Visage": visage()}
    for i, (c, p) in enumerate(voronoi()):
        F["Plaque_%d" % (i + 1)] = plaque(c, p)
    for nom, (S, T, C, N) in F.items():                            # tout regarde dehors
        f = np.cross(S[T[:, 1]] - S[T[:, 0]], S[T[:, 2]] - S[T[:, 0]])
        k = (f * N.mean(1)).sum(1) < 0
        T[k] = T[k][:, ::-1]
        C[k], N[k] = C[k][:, ::-1], N[k][:, ::-1]
        F[nom] = (S, T, np.clip(C, 0, 1), N)
    return F


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    t = 0
    for nom, (S, T, C, N) in formes().items():
        t += len(T)
        print("%-12s %5d triangles   de %s à %s" % (nom, len(T), np.round(S.min(0), 2), np.round(S.max(0), 2)))
    print("en tout", t)
