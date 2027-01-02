# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN : L'OMBRE DES CREUX ET LES ARÊTES, en Python seul (remplace la cuisson Cycles quand la carte graphique n'est pas libre). python.exe -I -B ombre_numpy.py [aretes]
  ombre.npy : part du ciel vue par chaque point de l'atlas (cartes de profondeur dans 64 directions ; un obstacle compte moins au-delà de 14 mm). Chaque groupe mobile est seul, (barillet, chien, baïonnette : ils bougent).
  arete.npy : 1 sur les arêtes vives saillantes, fondu sur 0,7 mm.
"""
import os, sys, math, time
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import apercu_numpy as A, peindre_blackthorn as Pe
GROUPES = (("Corps_", "Grue", "Detente"), ("Barillet",), ("Chien",), ("Baionnette",))


def aretes(D):
    """pour chaque triangle, ses trois côtés : 1 si l'arête (i, i+1) est vive et saillante"""
    n = len(D["pos"])
    cle = np.round(D["pos"].astype(float) * 1000).astype(np.int64).reshape(-1, 3)
    cle = np.concatenate([np.repeat(D["piece"] * 1000 + D["coque"], 3)[:, None], cle], 1)
    _, v = np.unique(cle, axis=0, return_inverse=True)
    v = np.asarray(v).reshape(-1, 3)
    P = D["pos"].astype(float)
    fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    c = P.mean(1)
    a, b = v.ravel(), np.roll(v, -1, 1).ravel()
    t = np.repeat(np.arange(n), 3)
    k = np.minimum(a, b).astype(np.int64) * (v.max() + 1) + np.maximum(a, b)
    o = np.argsort(k, kind="stable")
    vif = np.zeros(n * 3, bool)
    i = np.nonzero(k[o][1:] == k[o][:-1])[0]
    x, y = o[i], o[i + 1]
    ta, tb = t[x], t[y]
    cos = np.sum(fn[ta] * fn[tb], 1)
    saillant = np.sum(fn[ta] * (c[tb] - c[ta]), 1) < 0
    # un arrondi lissé (mêmes normales des deux côtés) n'est pas une arête : sinon l'usure y dessine des traits et des coches
    no = D["nor"].astype(float).reshape(-1, 3)
    nb = np.roll(D["nor"].astype(float), -1, 1).reshape(-1, 3)
    bas, haut = np.where((a <= b)[:, None], no, nb), np.where((a <= b)[:, None], nb, no)
    lisse = np.minimum(np.sum(bas[x] * bas[y], 1), np.sum(haut[x] * haut[y], 1)) > math.cos(math.radians(14))
    q = (cos < math.cos(math.radians(24))) & saillant & ~lisse
    vif[x[q]] = vif[y[q]] = True
    return vif.reshape(-1, 3), v


def calculer(nd=64, fin=0.35, seules=False):
    t0 = time.time()
    D = dict(np.load(os.path.join(ICI, "_cache", "geo.npz")))
    # la position, la normale et la pièce de chaque point de l'atlas ; on passe les distances aux arêtes vives dans « loc »
    E = aretes(D)
    P = D["pos"].astype(float)
    E, V = E
    # chaque triangle connaît les arêtes vives qui passent par l'un de ses trois sommets (pas seulement les siennes : sinon l'usure s'interrompt à chaque facette)
    par = {}
    for t, j in zip(*np.nonzero(E)):
        for v in (V[t, j], V[t, (j + 1) % 3]):
            par.setdefault(int(v), {})[tuple(sorted((int(V[t, j]), int(V[t, (j + 1) % 3]))))] = (P[t, j], P[t, (j + 1) % 3])
    NS = 10
    SA, SB = np.full((len(P), NS, 3), 1e3), np.full((len(P), NS, 3), 1e3)
    for t in range(len(P)):
        L = {}
        for v in V[t]:
            L.update(par.get(int(v), {}))
        for k, (a, b) in enumerate(list(L.values())[:NS]):
            SA[t, k], SB[t, k] = a, b
    D2 = dict(D)
    D2["loc"] = np.repeat(np.repeat(np.arange(len(P), dtype=np.float32)[:, None, None], 3, 1), 3, 2)
    G, M, Q, K = Pe.rasteriser(D2)
    plein = M >= 0
    arete = np.zeros(plein.shape, np.float32)
    tri, pp = np.round(G["loc"][plein][:, 0]).astype(int), G["pos"][plein]
    dist = np.full(len(tri), 9.0, np.float32)
    for k in range(NS):
        u = np.nonzero(SA[tri, k, 0] < 900)[0]
        for o in range(0, len(u), 400000):
            z = u[o:o + 400000]
            a = SA[tri[z], k]
            d = SB[tri[z], k] - a
            q = pp[z] - a
            h = np.clip(np.sum(q * d, 1) / (np.sum(d * d, 1) + 1e-12), 0, 1)
            dist[z] = np.minimum(dist[z], np.linalg.norm(q - d * h[:, None], axis=1))
    arete[plein] = 1 - Pe.doux(dist, 0.10, 0.75)
    if seules:
        np.save(os.path.join(ICI, "_cache", "arete.npy"), np.clip(arete * 255 + 0.5, 0, 255).astype(np.uint8))
        print("arêtes seules, %.0f s" % (time.time() - t0))
        return
    pos, nor, pie = G["pos"][plein], G["nor"][plein], Q[plein]
    print("atlas relu, %.0f s" % (time.time() - t0), flush=True)
    noms = [str(x) for x in D["pieces"]]
    i = np.arange(nd) + 0.5
    ph = np.arccos(1 - 2 * i / nd)
    th = math.pi * (1 + 5 ** 0.5) * i
    Di = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    vu, tot = np.zeros(len(pos), np.float32), np.zeros(len(pos), np.float32)
    for gr in GROUPES:
        ids = [i for i, n in enumerate(noms) if n.startswith(gr)]
        k = np.nonzero(np.isin(pie, ids))[0]
        T = P[np.isin(D["piece"], ids)]
        lo, hi = T.min((0, 1)), T.max((0, 1))
        ci, ch = (lo + hi) / 2, float(np.linalg.norm(hi - lo)) * 1.01
        n = int(ch / fin)
        p, q = pos[k] + nor[k] * 0.12, nor[k]
        for d in Di:
            I, B, Z, _ = A.tracer(None, T, None, d, n, n, ci, ch, 1)
            r = np.cross((0, 0, 1.0), d)
            r /= np.linalg.norm(r)
            u = np.cross(d, r)
            c = (q @ d).astype(np.float32)
            f = np.nonzero(c > 0.04)[0]
            x = np.clip(((p[f] - ci) @ r * n / ch + n / 2).astype(int), 0, n - 1)
            y = np.clip((n / 2 - (p[f] - ci) @ u * n / ch).astype(int), 0, n - 1)
            e = Z[y, x] - p[f] @ d - 0.12 - 0.30 * np.sqrt(1 - c[f] ** 2) / c[f].clip(0.15)
            w = np.where(e > 0, 1 - 0.65 * np.clip((e - 14) / 46, 0, 1), 0)
            vu[k[f]] += c[f] * (1 - w)
            tot[k[f]] += c[f]
        print("  %s : %d points, %.0f s" % (gr[0], len(k), time.time() - t0), flush=True)
    ao = np.ones(plein.shape, np.float32)
    ao[plein] = vu / np.maximum(tot, 1e-6)
    # un flou très court dans l'atlas efface le grain des 64 directions
    m = plein.astype(np.float32)
    S, N = ao * m, m.copy()
    for ax in (0, 1):
        S = S + np.roll(S, 1, ax) + np.roll(S, -1, ax)
        N = N + np.roll(N, 1, ax) + np.roll(N, -1, ax)
    ao = np.where(plein, S / np.maximum(N, 1e-6), 1)
    for n, a in (("ombre", ao), ("arete", arete)):
        np.save(os.path.join(ICI, "_cache", n + ".npy"), np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8))
    print("ombre et arêtes : %.0f s ; ombre moyenne %.2f" % (time.time() - t0, ao[plein].mean()))


if __name__ == "__main__":
    calculer(seules="aretes" in sys.argv)
