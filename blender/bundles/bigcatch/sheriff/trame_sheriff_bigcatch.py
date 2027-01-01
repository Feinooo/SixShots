# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : LA TRAME (numpy seul). Du dépliage (_cache/geo.npz) aux texels : pour chaque point de l'atlas, sa place sur l'arme,
sa normale, sa matière, sa distance aux arêtes. La peinture (peindre_sheriff_bigcatch.py) travaille là-dessus, puis écrit les cartes d'ici.
"""
import os, sys, math
import numpy as np
RES = 2048


def charger(cache):
    G = dict(np.load(os.path.join(cache, "geo.npz")))
    G["matieres"], G["pieces"] = [str(x) for x in G["matieres"]], [str(x) for x in G["pieces"]]
    G["ao"] = np.load(os.path.join(cache, "ombre.npy")).astype(np.float32)
    return G


def _aretes(G):
    """demi-arêtes appariées : (a, ka, b, kb) ; l'arête k d'un triangle va de son coin k au coin k+1"""
    V = G["V"]
    n = len(V)
    i, j = V[:, [0, 1, 2]].ravel(), V[:, [1, 2, 0]].ravel()
    cle = np.minimum(i, j).astype(np.int64) * (V.max() + 1) + np.maximum(i, j)
    o = np.argsort(cle, kind="stable")
    c = cle[o]
    d = np.nonzero(c[:-1] == c[1:])[0]
    d = d[np.concatenate([[True], np.diff(d) > 1])] if len(d) else d
    A, B = o[d], o[d + 1]
    return A // 3, A % 3, B // 3, B % 3


def _union(n, a, b):
    p = np.arange(n)

    def r(x):
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x
    for x, y in zip(a.tolist(), b.tolist()):
        x, y = r(x), r(y)
        if x != y:
            p[max(x, y)] = min(x, y)
    return np.array([r(x) for x in range(n)])


def tramer(G):
    UV = G["UV"].astype(np.float64) * RES
    n = len(UV)
    P, N, Q = G["P"].astype(np.float64), G["N"].astype(np.float64), G["Q"].astype(np.float64)
    e1, e2 = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]
    det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    ok = np.abs(det) > 1e-9
    # --- à quel triangle appartient chaque texel (centre dedans ; sinon à moins de 0,8 px)
    T = np.full((RES, RES), -1, np.int32)
    M = np.full((RES, RES), 9.0, np.float32)
    lo, hi = np.floor(UV.min(1) - 1.2).astype(int), np.ceil(UV.max(1) + 1.2).astype(int)
    lo, hi = np.clip(lo, 0, RES), np.clip(hi, 0, RES)
    for i in np.nonzero(ok)[0]:
        x0, y0, x1, y1 = lo[i, 0], lo[i, 1], hi[i, 0], hi[i, 1]
        if x1 <= x0 or y1 <= y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5 - UV[i, 0, 0], np.arange(y0, y1) + 0.5 - UV[i, 0, 1])
        D = det[i]
        b = (X * e2[i, 1] - Y * e2[i, 0]) / D
        c = (Y * e1[i, 0] - X * e1[i, 1]) / D
        a = 1 - b - c
        L = np.abs(D)
        h0, h1, h2 = L / (np.hypot(*(UV[i, 2] - UV[i, 1])) + 1e-9), L / (np.hypot(*e2[i]) + 1e-9), L / (np.hypot(*e1[i]) + 1e-9)
        dehors = np.maximum(np.maximum(-a * h0, -b * h1), -c * h2)          # distance (px) hors du triangle
        dehors = np.maximum(dehors, 0)
        z = M[y0:y1, x0:x1]
        m = (dehors < 0.85) & (dehors < z)
        z[m] = dehors[m]
        T[y0:y1, x0:x1][m] = i
    idx = np.nonzero(T.ravel() >= 0)[0]
    tri = T.ravel()[idx]
    X, Y = (idx % RES) + 0.5 - UV[tri, 0, 0], (idx // RES) + 0.5 - UV[tri, 0, 1]
    b = np.clip((X * e2[tri, 1] - Y * e2[tri, 0]) / det[tri], 0, 1)
    c = np.clip((Y * e1[tri, 0] - X * e1[tri, 1]) / det[tri], 0, 1)
    k = np.maximum(b + c, 1)
    b, c = b / k, c / k
    w = np.stack([1 - b - c, b, c], 1)
    f = lambda A: np.einsum("ij,ijk->ik", w, A[tri]).astype(np.float32)
    E = {"idx": idx, "tri": tri, "P": f(P), "N": f(N), "Q": f(Q), "mat": G["mat"][tri], "piece": G["piece"][tri]}
    E["N"] /= np.linalg.norm(E["N"], axis=1, keepdims=True) + 1e-9
    # --- base de la surface : dP/du, dP/dv par pixel
    d1, d2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
    dd = np.where(ok, det, 1)[:, None]
    Ju, Jv = (d1 * e2[:, 1:2] - d2 * e1[:, 1:2]) / dd, (d2 * e1[:, 0:1] - d1 * e2[:, 0:1]) / dd
    aire3 = np.linalg.norm(np.cross(d1, d2), axis=1)
    E["Ju"], E["Jv"] = Ju.astype(np.float32), Jv.astype(np.float32)
    Nf = np.cross(d1, d2)
    Nf /= np.linalg.norm(Nf, axis=1, keepdims=True) + 1e-12
    Nf = np.where((np.einsum("ij,ij->i", Nf, N.mean(1)) < 0)[:, None], -Nf, Nf)
    E["pxmm"] = np.sqrt(np.abs(det) / np.maximum(aire3, 1e-9)).astype(np.float32)          # densité de chaque triangle
    # --- îlots et arêtes
    a, ka, bb, kb = _aretes(G)
    c0a, c1a, c0b, c1b = UV[a, ka], UV[a, (ka + 1) % 3], UV[bb, (kb + 1) % 3], UV[bb, kb]
    colle = (np.abs(c0a - c0b).max(1) < 0.02) & (np.abs(c1a - c1b).max(1) < 0.02)
    il = _union(n, a[colle], bb[colle])
    vif = (np.linalg.norm(N[a, ka] - N[bb, (kb + 1) % 3], axis=1) > 0.05) | (np.linalg.norm(N[a, (ka + 1) % 3] - N[bb, kb], axis=1) > 0.05)
    opp = P[bb, (kb + 2) % 3] - P[a, ka]
    creux = np.einsum("ij,ij->i", opp, Nf[a]) > 1e-4
    mats = G["mat"][a] != G["mat"][bb]
    R_MM = 3.2
    D = {k: np.full(RES * RES, 9.0, np.float32) for k in ("arete", "creux", "bord")}
    autre = np.zeros((RES * RES, 3), np.float32)
    TT = T.ravel()
    for s, (A, KA, B, KB) in enumerate(((a, ka, bb, kb), (bb, kb, a, ka))):
        for q in np.nonzero(vif | mats)[0]:
            i, k = A[q], KA[q]
            if not ok[i]:
                continue
            p0, p1 = UV[i, k], UV[i, (k + 1) % 3]
            r = R_MM * E["pxmm"][i]
            x0, y0 = np.clip(np.floor(np.minimum(p0, p1) - r).astype(int), 0, RES)
            x1, y1 = np.clip(np.ceil(np.maximum(p0, p1) + r).astype(int), 0, RES)
            if x1 <= x0 or y1 <= y0:
                continue
            Xg, Yg = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            e = p1 - p0
            t = np.clip(((Xg - p0[0]) * e[0] + (Yg - p0[1]) * e[1]) / (e @ e + 1e-12), 0, 1)
            d = np.hypot(Xg - p0[0] - t * e[0], Yg - p0[1] - t * e[1]) / E["pxmm"][i]
            pix = (np.arange(y0, y1)[:, None] * RES + np.arange(x0, x1)[None]).ravel()
            tt = TT[pix]
            bon = (tt >= 0) & (d.ravel() < R_MM)
            bon[bon] = il[tt[bon]] == il[i]
            pix, d = pix[bon], d.ravel()[bon]
            if mats[q]:
                D["bord"][pix] = np.minimum(D["bord"][pix], d)
            if vif[q]:
                cle = "creux" if creux[q] else "arete"
                z = d < D[cle][pix]
                D[cle][pix[z]] = d[z]
                if not creux[q]:
                    m = N[B[q], KB[q]] + N[B[q], (KB[q] + 1) % 3]
                    autre[pix[z]] = m / (np.linalg.norm(m) + 1e-9)
    for k in D:
        E[k] = D[k][idx]
    E["autre"] = autre[idx]
    # --- occlusion, agrandie en douceur
    ao = G["ao"]
    r = ao.shape[0]
    x, y = ((idx % RES) + 0.5) * r / RES - 0.5, ((idx // RES) + 0.5) * r / RES - 0.5
    i, j = np.clip(np.floor(x).astype(int), 0, r - 2), np.clip(np.floor(y).astype(int), 0, r - 2)
    u, v = np.clip(x - i, 0, 1), np.clip(y - j, 0, 1)
    E["ao"] = ((ao[j, i] * (1 - u) + ao[j, i + 1] * u) * (1 - v) + (ao[j + 1, i] * (1 - u) + ao[j + 1, i + 1] * u) * v).astype(np.float32)
    E["couvre"] = len(idx) / RES ** 2
    return E


def combler(A, pris, pas=5):
    """remplit le vide de l'atlas : d'abord la couleur du bord, sur quelques pixels, puis de plus en plus large"""
    A = A.reshape(RES, RES, -1).astype(np.float32)
    m = pris.reshape(RES, RES).copy()
    A[~m] = 0
    for _ in range(pas):
        s, n = np.zeros_like(A), np.zeros(m.shape, np.float32)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            s += np.roll(A, (dy, dx), (0, 1)) * np.roll(m, (dy, dx), (0, 1))[..., None]
            n += np.roll(m, (dy, dx), (0, 1))
        z = ~m & (n > 0)
        A[z] = s[z] / n[z][:, None]
        m |= z
    N = [(A * m[..., None], m.astype(np.float32))]
    while N[-1][0].shape[0] > 1:
        a, w = N[-1]
        r = a.shape[0] // 2
        N.append((a.reshape(r, 2, r, 2, -1).sum((1, 3)), w.reshape(r, 2, r, 2).sum((1, 3))))
        N[-1] = (N[-1][0] / np.maximum(N[-1][1], 1)[..., None], np.minimum(N[-1][1], 1))
    a = N[-1][0]
    for b, w in N[-2::-1]:
        a = np.where((w > 0)[..., None], b, a.repeat(2, 0).repeat(2, 1))
    return a


def normales(E, h, rayon=0.45):
    """carte de normales : la pente du relief (mm) + l'arrondi peint des arêtes vives, dans le repère tangent de chaque triangle"""
    idx, tri = E["idx"], E["tri"]
    pris = np.zeros(RES * RES, bool)
    pris[idx] = True
    H = np.zeros(RES * RES, np.float32)
    H[idx] = h
    H = combler(H, pris, 3)[..., 0]
    for ax in (0, 1):                                  # un souffle de flou : les marches d'un texel scintillaient au bord des écailles
        H = 0.25 * np.roll(H, 1, ax) + 0.5 * H + 0.25 * np.roll(H, -1, ax)
    gy, gx = np.gradient(H)
    gu, gv = gx.ravel()[idx][:, None], gy.ravel()[idx][:, None]
    Ju, Jv, N = E["Ju"][tri], E["Jv"][tri], E["N"]
    a, b, c = (Ju * Ju).sum(1, keepdims=True), (Ju * Jv).sum(1, keepdims=True), (Jv * Jv).sum(1, keepdims=True)
    d = np.maximum(a * c - b * b, 1e-12)
    g = ((c * gu - b * gv) * Ju + (a * gv - b * gu) * Jv) / d              # le gradient, sur la vraie surface (mm/mm)
    l = np.linalg.norm(g, axis=1, keepdims=True)
    g = g * np.minimum(1, 0.9 / np.maximum(l, 1e-6))
    M = N.copy()
    w = (0.5 * np.clip(1 - E["arete"] / rayon, 0, 1) ** 1.3)[:, None]
    M = M * (1 - w) + E["autre"] * w
    M /= np.linalg.norm(M, axis=1, keepdims=True) + 1e-9
    M = M - g
    M /= np.linalg.norm(M, axis=1, keepdims=True)
    T = Ju - N * (Ju * N).sum(1, keepdims=True)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    B = np.cross(N, T)
    B *= np.sign((B * Jv).sum(1, keepdims=True)) + 1e-9
    n = np.stack([(M * T).sum(1), (M * B).sum(1), np.maximum((M * N).sum(1), 0.15)], 1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return (n * 0.5 + 0.5).astype(np.float32)


def ecrire(a, f):
    import OpenImageIO as oiio
    a = np.clip(a, 0, 1).astype(np.float32)
    if a.ndim == 2 or a.shape[2] == 1:
        a = np.repeat(a.reshape(a.shape[0], a.shape[1], 1), 3, 2)
    a = np.ascontiguousarray(a[::-1])
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    if not b.write(f):
        raise RuntimeError(b.geterror())
