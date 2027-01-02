# -*- coding: utf-8 -*-
"""
Petite boîte à outils de géométrie des finishers (Python et numpy seuls), reprise telle quelle de docs/skins_v2/finishers/folded/forme.py :
Lot (triangles, un gris par coin, lisse ou à facettes), polygones à trous, chanfreins, plaques, balayage d'une section le long d'une courbe.
Repère du JEU : x = la droite du tueur, y = le haut, z = vers le tueur. 1 = 1 stud. Les couleurs de sommet sont des gris : le code pose la teinte.
"""
import math
import numpy as np

PI = math.pi


# ------------------------------------------------------------------ un maillage : des triangles, un gris par coin, lisse ou à facettes
class Lot:
    def __init__(s):
        s.T, s.C, s.L = [], [], []

    def tri(s, a, b, c, g, lisse=False):
        s.T.append((a, b, c))
        s.C.append(tuple(g) if isinstance(g, (list, tuple)) else (g, g, g))
        s.L.append(lisse)

    def quad(s, a, b, c, d, g, lisse=False):
        g = tuple(g) if isinstance(g, (list, tuple)) else (g,) * 4
        s.tri(a, b, c, (g[0], g[1], g[2]), lisse)
        s.tri(a, c, d, (g[0], g[2], g[3]), lisse)

    def anneau(s, A, B, ga, gb, lisse=False, ferme=True):
        """la peau entre deux boucles de même longueur (A puis B) ; la normale sort à droite quand on suit A avec B devant soi"""
        n = len(A)
        for i in range(n if ferme else n - 1):
            j = (i + 1) % n
            f = lambda g, k: g[k] if isinstance(g, (list, tuple, np.ndarray)) else g
            s.quad(A[i], A[j], B[j], B[i], (f(ga, i), f(ga, j), f(gb, j), f(gb, i)), lisse)

    def plus(s, o, M=None):
        for (a, b, c), g, l in zip(o.T, o.C, o.L):
            q = [tuple(M @ np.array([*p, 1.0]))[:3] for p in (a, b, c)] if M is not None else (a, b, c)
            s.T.append(tuple(q))
            s.C.append(g)
            s.L.append(l)
        return s

    def tableaux(s):
        """-> sommets (n, 3, 3), gris (n, 3), normales par coin (n, 3, 3) : lissées seulement entre faces lisses (angle < 50 degrés)"""
        V, G = np.array(s.T, float), np.array(s.C, float)
        n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0])
        aire = np.linalg.norm(n, axis=1)
        ok = aire > 1e-9
        V, G, n, aire = V[ok], G[ok], n[ok], aire[ok]
        L = np.array(s.L)[ok]
        u = n / aire[:, None]
        N = np.repeat(u[:, None], 3, 1)
        cle = {}
        for i in np.flatnonzero(L):
            for k in range(3):
                cle.setdefault(tuple(np.round(V[i, k], 4)), []).append((i, k))
        for l in cle.values():
            I = np.array([i for i, _ in l])
            for i, k in l:
                w = (u[I] @ u[i]) > .64
                m = n[I[w]].sum(0)
                N[i, k] = m / max(np.linalg.norm(m), 1e-9)
        return V, G, N


# ------------------------------------------------------------------ géométrie plane
def aire(P):
    P = np.asarray(P)
    Q = np.roll(P, -1, 0)
    return float((P[:, 0] * Q[:, 1] - Q[:, 0] * P[:, 1]).sum() / 2)


def direct(P, s=1):
    return list(P) if aire(P) * s > 0 else list(P)[::-1]


def _croix(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def remplir(contour, trous=()):
    """triangles (sens direct) d'un polygone à trous, par oreilles ; chaque trou est relié au contour par une coupure"""
    P = [tuple(p) for p in direct(contour)]

    def coupe(a, b, c, d):
        return _croix(a, b, c) * _croix(a, b, d) < -1e-14 and _croix(c, d, a) * _croix(c, d, b) < -1e-14
    restants = [[tuple(p) for p in direct(t, -1)] for t in trous]
    restants.sort(key=lambda t: -max(p[1] for p in t))
    while restants:
        t = restants.pop(0)
        best = None
        for i, a in enumerate(P):
            for j, b in enumerate(t):
                d = math.dist(a, b)
                if best and d >= best[0]:
                    continue
                if any(coupe(a, b, P[k - 1], P[k]) for k in range(len(P))) or any(coupe(a, b, q[k - 1], q[k]) for q in [t] + restants for k in range(len(q))):
                    continue
                # la coupure doit partir vers l'intérieur
                p0, p1 = P[i - 1], P[(i + 1) % len(P)]
                dedans = (_croix(a, p1, b) > 0 and _croix(p0, a, b) > 0) if _croix(p0, a, p1) > 0 else not (_croix(a, p1, b) < 0 and _croix(p0, a, b) < 0)
                if dedans:
                    best = (d, i, j)
        _, i, j = best
        P = P[:i + 1] + t[j:] + t[:j + 1] + P[i:]
    I, T = list(range(len(P))), []
    garde = 0
    while len(I) > 3 and garde < 20000:
        mieux = None
        for k in range(len(I)):
            garde += 1
            a, b, c = P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]]
            x = _croix(a, b, c)
            if x <= 1e-12:
                continue
            if any(_croix(a, b, q) > -1e-12 and _croix(b, c, q) > -1e-12 and _croix(c, a, q) > -1e-12 for q in (P[m] for m in I) if q not in (a, b, c)):
                continue
            l = [math.dist(a, b), math.dist(b, c), math.dist(c, a)]
            note = x / (max(l) ** 2)                       # (les oreilles les plus rondes d'abord : pas d'aiguilles)
            if mieux is None or note > mieux[0]:
                mieux = (note, k)
        if mieux is None:
            k = min(range(len(I)), key=lambda k: abs(_croix(P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]])))
            I.pop(k)
            continue
        k = mieux[1]
        T.append((P[I[k - 1]], P[I[k]], P[I[(k + 1) % len(I)]]))
        I.pop(k)
    if len(I) == 3:
        T.append(tuple(P[i] for i in I))
    return T


def decaler(P, d):
    """le contour rentré de d (sens direct), à sommets égaux"""
    P = np.array(direct(P), float)
    a, b = np.roll(P, 1, 0), np.roll(P, -1, 0)
    u, v = P - a, b - P
    u /= np.maximum(np.linalg.norm(u, axis=1), 1e-9)[:, None]
    v /= np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
    nu, nv = np.stack([-u[:, 1], u[:, 0]], 1), np.stack([-v[:, 1], v[:, 0]], 1)
    m = nu + nv
    m /= np.maximum((m * nu).sum(1), .55 * np.linalg.norm(m, axis=1))[:, None]
    return [tuple(p) for p in P + m * d]


def cercle(x, y, r, n, a0=0.0):
    return [(x + r * math.cos(a0 + 2 * PI * i / n), y + r * math.sin(a0 + 2 * PI * i / n)) for i in range(n)]


def arc(x, y, r, a, b, n):
    return [(x + r * math.cos(a + (b - a) * i / n), y + r * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]


def interp(x, X, Y):
    """courbe douce par des points (Hermite monotone simple)"""
    X, Y = np.array(X, float), np.array(Y, float)
    m = np.gradient(Y, X)
    i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2)
    h = X[i + 1] - X[i]
    t = np.clip((np.asarray(x, float) - X[i]) / h, 0, 1)
    return (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (-2 * t ** 3 + 3 * t ** 2) * Y[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1]

def plaque(C, trous, z, g, gc, ch=.03, tranche=.5):
    """une plaque pleine chanfreinée, d'épaisseur 2 z ; g(x, y) : le gris des faces, gc : celui du chanfrein"""
    o = Lot()
    C = direct(C)
    CI = decaler(C, ch)
    for s in (-1, 1):
        for t in remplir(CI, trous):
            q = [(*p, s * z) for p in t]
            k = [g(*p) for p in t]
            o.tri(*(q if s > 0 else q[::-1]), k if s > 0 else k[::-1])
        a, b = [(*p, s * (z - ch)) for p in C], [(*p, s * z) for p in CI]
        o.anneau(a, b, gc, gc) if s > 0 else o.anneau(b, a, gc, gc)
    o.anneau([(*p, -z + ch) for p in C], [(*p, z - ch) for p in C], tranche, tranche)
    for T in trous:
        T = direct(T, -1)
        o.anneau([(*p, -z) for p in T], [(*p, z) for p in T], .25, .35)
    return o


def balayer(o, P, section, gris, haut=(0, 1, 0), ferme=False, tourne=0.0, lisse=True, bouts=True, echelle=None):
    """une section (liste de (u, v)) menée le long de la courbe P (n, 3), sans torsion parasite ; gris[i] = gris du point i de la section, ou (k, i) -> gris ;
    tourne : torsion ajoutée (rad) sur toute la longueur ; echelle(t) : grosseur le long de la courbe"""
    P = np.asarray(P, float)
    n, m = len(P), len(section)
    T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if ferme else np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(haut, T[0])
    u /= np.linalg.norm(u)
    U = [u]
    for k in range(1, n):                       # transport parallèle
        u = U[-1] - T[k] * (U[-1] @ T[k])
        U.append(u / np.linalg.norm(u))
    reste = 0.0
    if ferme:                                   # ce qui manque pour boucler
        u = U[-1] - T[0] * (U[-1] @ T[0])
        u /= np.linalg.norm(u)
        reste = -math.atan2(np.cross(U[0], u) @ T[0], U[0] @ u)
    R, N = [], n + 1 if ferme else n
    for k in range(N):
        i = k % n
        a = (tourne + reste) * k / (N - 1)
        V = np.cross(T[i], U[i])
        c, s = math.cos(a), math.sin(a)
        x, y = U[i] * c + V * s, V * c - U[i] * s
        e = echelle(k / (N - 1)) if echelle else 1
        R.append([tuple(P[i] + (x * p + y * q) * e) for p, q in section])
    g = (lambda k: [gris(k / (N - 1), i) for i in range(m)]) if callable(gris) else (lambda k: gris)
    for k in range(N - 1):
        o.anneau(R[k], R[k + 1], g(k), g(k + 1), lisse)
    if bouts and not ferme:
        for k, s in ((0, 1), (N - 1, -1)):
            c = tuple(np.mean(R[k], 0))
            for i in range(m):
                a, b = R[k][i], R[k][(i + 1) % m]
                o.tri(*((c, a, b) if s < 0 else (c, b, a)), .7)
    return R
