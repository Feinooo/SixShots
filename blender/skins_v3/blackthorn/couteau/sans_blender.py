# -*- coding: utf-8 -*-
"""BLACKTHORN : fabrique _cache/mailles.npz et _cache/geo.npz SANS Blender (triangulation maison, ombres absentes) pour que apercu.py et la peinture
tournent pendant que la file d'attente avance. Le FBX livré, lui, vient toujours de build_blackthorn.py.   python.exe -I -B sans_blender.py"""
import sys, os, types
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np


def delaunay(P, aretes):
    """Delaunay contraint : insertion (Bowyer-Watson) puis bascules"""
    P = np.asarray(P, float)
    n = len(P)
    rng = np.random.default_rng(1)
    P = P + rng.normal(size=P.shape) * 1e-9
    c, r = P.mean(0), np.ptp(P, 0).max() * 3000
    Q = np.vstack([P, c + [(-r, -r), (r, -r), (0, r)]])
    T = [(n, n + 1, n + 2)]

    def cer(t):
        a, b, d = Q[list(t)]
        m = 2 * np.array([b - a, d - a])
        o = np.linalg.solve(m, [(b - a) @ (b + a), (d - a) @ (d + a)])
        return (*o, (o - a) @ (o - a))
    C = np.array([cer(T[0])])
    for i in range(n):
        k = ((Q[i, 0] - C[:, 0]) ** 2 + (Q[i, 1] - C[:, 1]) ** 2) < C[:, 2]
        bord = {}
        for j in np.nonzero(k)[0]:
            a, b, d = T[j]
            for e in ((a, b), (b, d), (d, a)):
                if (e[1], e[0]) in bord:
                    del bord[(e[1], e[0])]
                else:
                    bord[e] = 1
        g = [j for j in range(len(T)) if not k[j]]
        neufs = [(a, b, i) for a, b in bord]
        T = [T[j] for j in g] + neufs
        C = np.vstack([C[g], [cer(t) for t in neufs]])
    cr = lambda a, b, d: (Q[b, 0] - Q[a, 0]) * (Q[d, 1] - Q[a, 1]) - (Q[b, 1] - Q[a, 1]) * (Q[d, 0] - Q[a, 0])
    T = [t if cr(*t) > 0 else (t[0], t[2], t[1]) for t in T]
    V = {}
    for t in T:
        for j in range(3):
            V[(t[j], t[(j + 1) % 3])] = t[(j + 2) % 3]

    def bascule(a, b):
        c_, d = V[(a, b)], V[(b, a)]
        for e in ((a, b), (b, c_), (c_, a), (b, a), (a, d), (d, b)):
            V.pop(e, None)
        for t in ((c_, d, b), (d, c_, a)):
            for j in range(3):
                V[(t[j], t[(j + 1) % 3])] = t[(j + 2) % 3]
    for (a, b) in aretes:
        for _ in range(2000):
            if (a, b) in V or (b, a) in V:
                break
            coupe = [(p, q) for (p, q) in V if p < q and len({a, b, p, q}) == 4 and cr(a, b, p) * cr(a, b, q) < 0 and cr(p, q, a) * cr(p, q, b) < 0]
            fait = False
            for (p, q) in coupe:
                c_, d = V[(p, q)], V.get((q, p))
                if d is not None and cr(c_, d, q) > 0 and cr(d, c_, p) > 0:
                    bascule(p, q)
                    fait = True
                    break
            if not fait:
                print("arête impossible", a, b)
                break
    vus, R = set(), []
    for (a, b), c_ in V.items():
        k = frozenset((a, b, c_))
        if k not in vus and max(k) < n:
            vus.add(k)
            R.append((a, b, c_))
    return R


def dedans(p, boucles):
    r = False
    for B in boucles:
        for a, b in zip(B, B[1:] + B[:1]):
            if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]:
                r = not r
    return r


def tessellate(boucles):
    B = [[(float(p[0]), float(p[1])) for p in b] for b in boucles]
    P = [p for b in B for p in b]
    E, d = [], 0
    for b in B:
        E += [(d + i, d + (i + 1) % len(b)) for i in range(len(b))]
        d += len(b)
    return [t for t in delaunay(P, E) if dedans(np.mean([P[i] for i in t], 0), B)]


def cdt(pts, aretes, f, o, e):
    P = [(float(p[0]), float(p[1])) for p in pts]
    n = next(i for i, (a, b) in enumerate(aretes) if b == 0) + 1          # l'anneau : les premières arêtes
    T = [t for t in delaunay(P, aretes) if dedans(np.mean([P[i] for i in t], 0), [P[:n]])]
    return P, aretes, T, [[i] for i in range(len(P))], [], []


if __name__ == "__main__":
    for n in ("bpy", "mathutils", "mathutils.geometry", "mathutils.bvhtree"):
        sys.modules[n] = types.ModuleType(n)
    m = sys.modules["mathutils"]
    m.Vector, m.Matrix = (lambda p: tuple(p)), None
    sys.modules["mathutils.geometry"].tessellate_polygon, sys.modules["mathutils.geometry"].delaunay_2d_cdt = tessellate, cdt
    sys.modules["mathutils.bvhtree"].BVHTree = None
    import build_blackthorn as B
    B.construire()
    F, G, Z = B.F, B.GEO, np.array
    print({n: len(g["faces"]) for n, g in G.items()}, sum(len(g["faces"]) for g in G.values()))
    os.makedirs(B.CACHE, exist_ok=True)
    np.savez_compressed(os.path.join(B.CACHE, "mailles.npz"), **{n + "_" + k: v for n in B.PIECES for k, v in (
        ("pos", F.finale(Z(G[n]["pos"])[Z(G[n]["faces"])].reshape(-1, 3)).reshape(-1, 3, 3)), ("nor", F.finale(G[n]["N"]).reshape(-1, 3, 3)), ("uv", Z(G[n]["U"]).reshape(-1, 3, 2)))})
    D = {k: [] for k in ("uv", "pos", "nor", "mat", "piece", "dens")}
    for i, n in enumerate(B.PIECES):
        g = G[n]
        k = np.nonzero([not c and not p.startswith("cache") for c, p in zip(g["copie"], g["pl"])])[0]
        D["uv"].append(Z(g["U"]).reshape(-1, 3, 2)[k]); D["pos"].append(Z(g["pos"])[Z(g["faces"])[k]]); D["nor"].append(Z(g["N"]).reshape(-1, 3, 3)[k])
        D["mat"].append(Z(g["mat"])[k]); D["piece"].append(np.full(len(k), i)); D["dens"].append(Z([B.PLACE[g["pl"][j]][2] for j in k]))
    np.savez_compressed(os.path.join(B.CACHE, "geo.npz"), pieces=Z(B.PIECES), **{k: np.concatenate(v) for k, v in D.items()})
    if not os.path.exists(os.path.join(B.CACHE, "ombre.npy")):
        np.save(os.path.join(B.CACHE, "ombre.npy"), np.full((2048, 2048), 255, np.uint8))
        np.save(os.path.join(B.CACHE, "arete.npy"), np.zeros((2048, 2048), np.uint8))
