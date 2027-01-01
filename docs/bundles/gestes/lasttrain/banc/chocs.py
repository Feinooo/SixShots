# -*- coding: utf-8 -*-
"""COLLISIONS des pièces mobiles, sur les vrais triangles du modèle, aux poses que le module donne VRAIMENT (chocs.json, écrit par poses_chocs.py).
Sans Blender : chaque arête contre chaque triangle, dans les deux sens.    python -I chocs.py <dossier de geo.npz et chocs.json> [pas=1]"""
import json, os, sys, time
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); S = 2.3 / .27418
def outil(b): d = np.asarray(b, float) - np.array([0, .028, -.014]); return np.c_[-d[:, 0], d[:, 2], d[:, 1]] * S
def perce(P, T):
    """arêtes des triangles P (n,3,3) à travers les triangles T (n,3,3), paire à paire -> n booléens"""
    o = np.zeros(len(P), bool); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
    for i in range(3):
        a, d = P[:, i], P[:, (i + 1) % 3] - P[:, i]; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = abs(det) > 1e-14; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = a - T[:, 0]
        u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (d * q).sum(1); t = f * (e2 * q).sum(1); o |= ok & (u > 1e-6) & (v > 1e-6) & (u + v < 1 - 1e-6) & (t > 1e-6) & (t < 1 - 1e-6)
    return o
def run(T, pas=1):
    d = np.load(os.path.join(T, "geo.npz")); N = [k[:-2] for k in d.files if k.endswith("|v")]; TRI = {}
    for n in N:
        v = outil(d[n + "|v"]); f = []
        for g in d[n + "|f"].tolist():
            g = [i for i in g if i >= 0]
            for i in range(1, len(g) - 1): f.append((g[0], g[i], g[i + 1]))
        TRI[n] = v[np.array(f)]
    cache = {}
    def pose(n, q):
        k = (n, tuple(q))
        if k not in cache:
            if len(cache) > 120: cache.clear()
            M = np.array(q).reshape(3, 4); t = TRI[n] @ M[:, :3].T + M[:, 3]; cache[k] = (t, t.min(1), t.max(1), t.min((0, 1)), t.max((0, 1)))
        return cache[k]
    def paire(A, B):
        if (A[3] > B[4]).any() or (B[3] > A[4]).any(): return 0
        ia = np.nonzero(((A[1] <= B[4]) & (A[2] >= B[3])).all(1))[0]; ib = np.nonzero(((B[1] <= A[4]) & (B[2] >= A[3])).all(1))[0]
        if not len(ia) or not len(ib): return 0
        m = np.ones((len(ia), len(ib)), bool)
        for x in range(3): m &= (A[1][ia, x][:, None] <= B[2][ib, x]) & (A[2][ia, x][:, None] >= B[1][ib, x])
        i, j = np.nonzero(m)
        if not len(i): return 0
        P, Q = A[0][ia[i]], B[0][ib[j]]; return int((perce(P, Q) | perce(Q, P)).sum())
    def chocs(P, mob):
        o = {}
        for a in mob:
            if a not in P: continue
            for b in P:
                if b == a or b not in TRI or (b in mob and b < a): continue
                n = paire(pose(a, P[a]), pose(b, P[b]))
                if n: o[" / ".join(sorted((a, b)))] = n
        return o
    D = json.load(open(os.path.join(T, "chocs.json"))); L = []; t0 = time.time()
    repos = chocs(D["repos"], [n for n in N if n != "Corps_Carcasse"])
    L.append("pièces déjà emboîtées dans la pose modelée (nombre de triangles qui se croisent) : " + (", ".join("%s %d" % x for x in sorted(repos.items())) or "aucune")); print(L[-1], flush=True)
    for nom, mob, poses in D["cas"]:
        pire = {}
        for t, P in poses[::pas]:
            for k, n in chocs(P, mob).items():
                if n > pire.get(k, (0, 0))[0]: pire[k] = (n, t)
        vide = {k: v for k, v in pire.items() if k.count("Cartouche") == 2}                 # deux douilles qui s'entrechoquent en tombant : normal
        neuf = {k: v for k, v in pire.items() if k not in repos and k not in vide}; plus = {k: v for k, v in pire.items() if k in repos and v[0] > 1.5 * repos[k] + 4}
        L.append("  %s %s (%d poses)%s%s" % ("RATÉ" if neuf else "OK  ", nom, len(poses[::pas]), " : " + ", ".join("%s %d à %.2f" % (k, *v) for k, v in sorted(neuf.items(), key=lambda x: -x[1][0])[:9]) if neuf else (" ; douilles qui se touchent en tombant : " + ", ".join("%s à %.2f" % (k.replace("Barillet_Cartouche_", ""), v[1]) for k, v in vide.items())) if vide else "",
                 " ; emboîtements plus serrés qu'au repos : " + ", ".join("%s %d à %.2f" % (k, *v) for k, v in plus.items()) if plus else "")); print(L[-1], "  (%.0f s)" % (time.time() - t0), flush=True)
    open(os.path.join(ICI, "chocs.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
if __name__ == "__main__": run(sys.argv[1], int(dict(a.split("=") for a in sys.argv[2:] if "=" in a).get("pas", 1)))
