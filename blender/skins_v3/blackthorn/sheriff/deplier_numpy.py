# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN : LE DÉPLIAGE, en Python seul. deplier(D) : D = triangles de sans_blender (pos, nor, loc, zone, piece, coque) -> uv (n, 3, 2), densité (px/mm), nombre d'îlots.
  plaques : le dessus et ses chanfreins, rainures comprises, en UN îlot (projeté à plat) ; les chants et parois de trous sont déroulés (surfaces développables), coupés tous les 140 mm.
  lame : un îlot par flanc ; pièces tournées : chaque bande est déroulée. Rangement « ligne d'horizon », densité commune trouvée par dichotomie.
"""
import math, time, sys
import numpy as np
RES, MARGE = 2048, 5
V = np.array


def densite(piece, zone, x):
    """px par mm relatifs (l'échelle générale vient du rangement) ; x = position moyenne en travers (le flanc gauche est celui du joueur)"""
    d = {"garde": 7.6, "lame": 9.0, "tube": 8.0, "micarta": 7.2, "boulon": 11.0, "laiton": 7.0, "etui": 5.0, "acier": 4.0, "soie": 5.0, "ame": 1.4, "cache": 0.7, "barillet": 9.0, "cannelure": 8.0, "chien": 9.0, "detente": 6.0, "hausse": 9.0}.get(zone, 5.0)
    if zone in ("cache", "ame"):
        return d
    if x < -4 and piece.startswith("Corps_"):
        d *= 0.84
    return d


def composantes(n, liens):
    p = list(range(n))

    def r(i):
        while p[i] != i:
            p[i] = p[p[i]]
            i = p[i]
        return i
    for a, b in liens:
        p[r(a)] = r(b)
    return V([r(i) for i in range(n)])


def derouler(T, P, vois, lot):
    """déroule un lot de triangles (surface développable) ; T = sommets, P = points ; -> {triangle : 3 points 2D}"""
    U, lot = {}, set(lot)
    for d in list(lot):
        if d in U:
            continue
        a, b, c = P[T[d]]
        e = (b - a) / (np.linalg.norm(b - a) + 1e-12)
        x, y = (c - a) @ e, np.linalg.norm(np.cross(e, c - a))
        U[d] = V([[0, 0], [np.linalg.norm(b - a), 0], [x, y]])
        file = [d]
        for t in file:
            for k in range(3):
                for o in vois.get((T[t][(k + 1) % 3], T[t][k]), ()):
                    if o not in lot or o in U:
                        continue
                    i = [j for j in range(3) if T[o][j] == T[t][(k + 1) % 3] and T[o][(j + 1) % 3] == T[t][k]][0]
                    A, B = U[t][(k + 1) % 3], U[t][k]
                    a, b, c = P[T[o][i]], P[T[o][(i + 1) % 3]], P[T[o][(i + 2) % 3]]
                    L = np.linalg.norm(b - a) + 1e-12
                    e = (b - a) / L
                    x, y = (c - a) @ e, np.linalg.norm(np.cross(e, c - a))
                    f = (B - A) / (np.linalg.norm(B - A) + 1e-12)
                    q = np.zeros((3, 2))
                    q[i], q[(i + 1) % 3], q[(i + 2) % 3] = A, B, A + f * x + V([-f[1], f[0]]) * y
                    U[o] = q
                    file.append(o)
    return U


def _profil(X):
    """bas et haut d'un îlot (points en px, coin à 0) pour chaque colonne de PAS px"""
    A, B = X.reshape(-1, 2), np.roll(X, -1, 1).reshape(-1, 2)
    n = np.ceil(np.abs(A - B).max(1) / 2).astype(int) + 2
    i = np.repeat(np.arange(len(A)), n)
    t = (np.arange(len(i)) - np.repeat(np.cumsum(n) - n, n)) / (n[i] - 1)
    q = A[i] + (B[i] - A[i]) * t[:, None]
    l = int(q[:, 0].max() // PAS) + 1
    c = np.minimum((q[:, 0] // PAS).astype(int), l - 1)
    bas, haut = np.full(l, 1e9), np.full(l, -1e9)
    np.minimum.at(bas, c, q[:, 1])
    np.maximum.at(haut, c, q[:, 1])
    bas = np.minimum(bas, np.minimum(np.roll(bas, 1), np.roll(bas, -1))) if l > 2 else bas
    haut = np.maximum(haut, np.maximum(np.roll(haut, 1), np.roll(haut, -1))) if l > 2 else haut
    return bas, haut


PAS = 4                                                             # finesse du rangement en largeur, px
def _rang(iles, W):
    """ligne d'horizon au profil réel : les manches courbes s'emboîtent ; iles = points en px -> (positions, tourné de 180 degrés), hauteur"""
    w = W // PAS
    dim = [np.ptp(x.reshape(-1, 2), 0) for x in iles]
    ordre = sorted(range(len(iles)), key=lambda i: (-dim[i][1] * (1 + dim[i][0] / 900), -dim[i][0]))
    H = np.zeros(w)
    pos = [None] * len(iles)
    M = MARGE / PAS
    for i in ordre:
        best = None
        for demi in ((0, 1) if dim[i][0] > 120 else (0,)):
            X = dim[i] - iles[i] if demi else iles[i]
            bas, haut = _profil(X)
            bas = np.concatenate([bas, [bas[-1]] * 2])              # la marge à droite
            haut = np.concatenate([haut, [haut[-1]] * 2])
            l = len(bas)
            if l > w:
                return None, 1e9
            F = np.lib.stride_tricks.sliding_window_view(H, l)
            y = (F - bas).max(1)
            y = np.maximum(y, 0)
            perdu = (y[:, None] + bas - F).mean(1)
            s = y + haut.max() + 0.8 * perdu
            x = int(s.argmin())
            if best is None or s[x] < best[0]:
                best = (s[x], x, y[x], demi, haut, l)
        _, x, y, demi, haut, l = best
        pos[i] = (x * PAS, float(y), demi)
        H[x:x + l] = np.maximum(H[x:x + l], y + haut + MARGE)
    return pos, float(H.max())


def deplier(D, journal=True):
    t0 = time.time()
    pos, loc, zone, piece, coque = D["pos"].astype(float), D["loc"], D["zone"], D["piece"], D["coque"]
    noms, zones, ronds = [str(x) for x in D["pieces"]], [str(x) for x in D["zones"]], set(map(tuple, D["ronds"]))
    n = len(pos)
    fn = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    ar = np.linalg.norm(fn, axis=1) / 2
    fn /= ar[:, None] * 2 + 1e-12
    g = np.rint(loc[:, 0, 0]).astype(int)
    iles = []                                                       # (triangles, points 2D en mm)
    for p, c in sorted({(a, b) for a, b in zip(piece, coque)}):
        I = np.nonzero((piece == p) & (coque == c))[0]
        ids, T, Q = {}, [], []
        for t in I:
            T.append([ids.setdefault(tuple(np.round(x, 3)), len(ids)) for x in pos[t]])
        Q = V(list(ids))
        vois = {}
        for k, t in enumerate(T):
            for j in range(3):
                vois.setdefault((t[j], t[(j + 1) % 3]), []).append(k)
        N, G, Z, K = fn[I], g[I], zone[I], D["bande"][I]
        paires = [(a, b) for (u, v), L in vois.items() if u < v for a in L for b in vois.get((v, u), ())]
        plats, roules = [], []
        if (p, c) in ronds or 30 <= G.max() < 36:                   # pièce tournée : une bande = un îlot
            lab = composantes(len(I), [(a, b) for a, b in paires if (K[a] == K[b] if (p, c) in ronds else N[a] @ N[b] > 0.93 and G[a] == G[b])])
            for l in np.unique(lab):
                k = np.nonzero(lab == l)[0]
                m = (N[k] * ar[I][k][:, None]).sum(0)
                m /= np.linalg.norm(m) + 1e-12
                (plats if (N[k] @ m).min() > 0.99 else roules).append((k, m))
        elif G.max() >= 20 and G.max() < 30:                        # la lame : un îlot par flanc, le chant déroulé
            for s in (1, -1):
                plats.append((np.nonzero((G != 29) & (G != 28) & (N[:, 0] * s > 0))[0], V([s, 0, 0.0])))
            for m in np.unique(np.round(N[G == 28], 2), axis=0):       # le dedans de la fente : chaque paroi à part
                plats.append((np.nonzero((G == 28) & (N @ m > 0.99))[0], m))
            lab = composantes(len(I), [(a, b) for a, b in paires if G[a] == 29 and G[b] == 29])
            roules += [(np.nonzero((lab == l) & (G == 29))[0], None) for l in np.unique(lab[G == 29])]
        else:                                                       # plaque usinée, vis, rondelle
            f = np.isin(G, (0, 10, 14))
            A = np.zeros(3)
            for a, m in zip(ar[I][f], N[f]):
                A += a * np.abs(m)
            W = np.eye(3)[int(A.argmax())]
            d = N @ W
            d[np.isin(G, (2, 5, 12, 13)) & (Z != zones.index("cache"))] = 0
            for s in (1, -1):
                k = np.nonzero(d * s > 0.22)[0]
                # deux faces superposées (fond de rainure sous son bord ? non : tout se voit de dessus), mais séparer les faces cachées
                for z in ("cache", None):
                    q = k[(Z[k] == zones.index("cache")) == (z == "cache")]
                    if len(q):
                        plats.append((q, W * s))
            b = np.abs(d) <= 0.22
            lab = composantes(len(I), [(x, y) for x, y in paires if b[x] and b[y]])
            roules += [(np.nonzero((lab == l) & b)[0], None) for l in np.unique(lab[b])]
        for k, m in plats:
            if not len(k):
                continue
            h = V([0, 1.0, 0]) if abs(m[1]) < 0.9 else V([0, 0, 1.0])
            u = h - m * (h @ m)
            u /= np.linalg.norm(u)
            v = np.cross(m, u)
            X = pos[I[k]]
            iles.append((I[k], np.stack([X @ u, X @ v], -1)))
        for k, m in roules:
            U = derouler(T, Q, vois, k)
            k = V(sorted(U))
            X = np.stack([U[i] for i in k])
            q = X.reshape(-1, 2)
            ev, ew = np.linalg.eigh(np.cov((q - q.mean(0)).T))
            e = ew[:, 1]
            s = (X.mean(1) - q.mean(0)) @ e
            L = np.ptp(q @ e)
            if L > 150 and (p, c) not in ronds:
                num = np.minimum(((s - s.min()) / (np.ptp(s) + 1e-9) * math.ceil(L / 140)).astype(int), math.ceil(L / 140) - 1)
                iles += [(I[k[num == j]], X[num == j]) for j in np.unique(num)]
            else:
                iles.append((I[k], X))
    # orientation de moindre encombrement, densité relative
    L = []
    for t, X in iles:
        q = X.reshape(-1, 2)
        best = None
        for a in np.arange(0, 180, 3.0):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            r = q @ V([[c, -s], [s, c]])
            w, h = np.ptp(r, 0)
            if best is None or w * h < best[0] - 1e-9:
                best = (w * h, a, w, h)
        a = best[1] + (90 if best[3] > best[2] else 0)
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        r = q @ V([[c, -s], [s, c]])
        z = np.bincount(zone[t], weights=ar[t] + 1e-9)
        k = densite(noms[piece[t[0]]], zones[int(z.argmax())], float(pos[t][..., 0].mean()))
        if zones[int(z.argmax())] == "tube":                        # l'intérieur du canon ne se voit que par la bouche
            rt = np.hypot(pos[t][..., 0], pos[t][..., 2] - 60.0).max()
            k = k if rt > 6.0 else (4.0 if pos[t][..., 1].min() < -225 and np.ptp(pos[t][..., 1]) < 40 else 1.0)
        L.append((t, (r - r.min(0)).reshape(-1, 3, 2) * k, k))
    lo, hi = 0.3, 1.2
    bon = None
    for _ in range(8):
        m = (lo + hi) / 2
        P, H = _rang([x * m for _, x, _ in L], RES - 2 * MARGE)
        if H <= RES - MARGE:
            lo, bon = m, P
        else:
            hi = m
    uv, dens = np.zeros((n, 3, 2), np.float32), np.zeros(n, np.float32)
    for (t, x, k), (ox, oy, demi) in zip(L, bon):
        x = x * lo
        if demi:
            x = np.ptp(x.reshape(-1, 2), 0) - x
        uv[t] = (x + V([ox + MARGE, oy + MARGE])) / RES
        dens[t] = k * lo
    if journal:
        u = uv * RES
        plein = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 2, 0] - u[:, 0, 0]) * (u[:, 1, 1] - u[:, 0, 1])).sum() / 2 / RES ** 2
        print("dépliage : %d îlots, échelle %.2f (carcasse %.1f px/mm, lame %.1f), atlas rempli à %.0f %%, %.0f s" % (len(L), lo, 7.6 * lo, 9 * lo, 100 * plein, time.time() - t0))
    return uv, dens


if __name__ == "__main__":
    import os
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_cache")
    D = dict(np.load(os.path.join(d, "libre.npz")))
    D["uv"], D["dens"] = deplier(D)
    np.savez_compressed(os.path.join(d, "geo.npz"), **D)
