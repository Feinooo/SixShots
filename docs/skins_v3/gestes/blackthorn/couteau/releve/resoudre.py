"""Relevé : le mouvement du couteau de la référence, une trajectoire lisse par passage calée d'un coup sur les repères pointés à l'oeil (reperes.txt, images de 1280 x 720, 60 par seconde).
  bash ../py.sh releve/resoudre.py [passage ...]  -> trajectoires.json : par image [x, y (px, garde), z, axe u (3), axe w (3)] ; caméra : X droite, Y haut, -Z devant."""
import sys, os, math, json
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np
from modele import POINTS
F = 711.0; Z0 = math.log(1.45)
def rot(v):
    a = np.linalg.norm(v)
    if a < 1e-12: return np.eye(3)
    x, y, z = np.array(v) / a; c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])
def rotvec(M):
    v = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]]) / 2; s, c = np.linalg.norm(v), (np.trace(M) - 1) / 2
    if s < 1e-9:
        if c > 0: return np.zeros(3)
        w, V = np.linalg.eigh((M + M.T) / 2); return V[:, 2] * math.pi
    return v / s * math.atan2(s, c)
def cadre(u, v): u = np.array(u, float); u /= np.linalg.norm(u); v = np.array(v, float); v -= u * (u @ v); v /= np.linalg.norm(v); return np.c_[u, v, np.cross(u, v)]
def lire(f=D + "/reperes.txt"):
    """{passage : {image : {repère : (x, y[, sigma])}, ...}} ; u= v= : sens attendu"""
    S, p = {}, None
    for l in open(f, encoding="utf-8"):
        l = l.split("#")[0].strip()
        if not l: continue
        if l[0] == "[": p = S.setdefault(l.strip("[]"), {}); continue
        n, r = l.split(":"); d = p.setdefault(int(n), {})
        for q in r.split(";"):
            q = q.split()
            if not q: continue
            d[q[0]] = tuple(float(x) for x in q[1:])
    return S
def lot(A, B):
    Q = np.einsum("nij,nkj->nik", np.asarray(A), np.asarray(B)); v = np.stack([Q[:, 2, 1] - Q[:, 1, 2], Q[:, 0, 2] - Q[:, 2, 0], Q[:, 1, 0] - Q[:, 0, 1]], 1) / 2; s = np.linalg.norm(v, axis=1); c = (np.trace(Q, axis1=1, axis2=2) - 1) / 2
    return v * np.where(s > 1e-9, np.arctan2(s, c) / np.maximum(s, 1e-12), 1)[:, None]
def projette(P, R, pts):
    z = np.exp(P[:, 2]); X = np.c_[(P[:, 0] - 640) * z / F, (360 - P[:, 1]) * z / F, -z] + np.einsum("nij,nj->ni", R, pts); return np.c_[640 + F * X[:, 0] / -X[:, 2], 360 - F * X[:, 1] / -X[:, 2]], X
def passage(nom, r, raides=(.14, .25), tours=60, lisse_px=10, lisse_z=.012):
    N = np.arange(min(r), max(r) + 1); n = len(N); a = N[0]; obs, hint = [], []
    for k in sorted(r):
        d = r[k]
        for q, v in d.items():
            if q in POINTS: obs.append((k - a, POINTS[q], v[:2], v[2] if len(v) > 2 else 4.0, q))
        if "u" in d: hint.append((k - a, cadre(d["u"][:3], d["v"][:3]), d["u"][3] if len(d["u"]) > 3 else .6))
    R0 = np.zeros((n, 3, 3)); cle = [(i, R) for i, R, _ in hint]
    for i in range(n):
        av = [c for c in cle if c[0] <= i]; ap = [c for c in cle if c[0] >= i]; A = av[-1] if av else ap[0]; B = ap[0] if ap else av[-1]; R0[i] = A[1] if A[0] == B[0] else rot(rotvec(B[1] @ A[1].T) * (i - A[0]) / (B[0] - A[0])) @ A[1]
    oi = np.array([o[0] for o in obs]); ou = np.array([o[1] for o in obs]); oq = np.array([o[2] for o in obs], float); os_ = np.array([o[3] for o in obs]); R = R0.copy()
    z = math.exp(Z0); est = {}
    for i, u, q, s in zip(oi, ou, oq, os_): est.setdefault(i, []).append(q - np.array([1, -1]) * (R0[i] @ u)[:2] * F / z)
    I = sorted(est); P = np.stack([np.interp(np.arange(n), I, [np.mean(est[i], 0)[k] for i in I]) for k in (0, 1)] + [np.full(n, Z0)], 1); rd = [raides[0]]
    def residus(P, R):
        q, X = projette(P[oi], R[oi], ou); d = (q - oq) / os_[:, None]; m = np.linalg.norm(d, axis=1, keepdims=True); d = d * np.sqrt(np.where(m > 3, 6 * m - 9, m * m)) / np.maximum(m, 1e-9); S = [(d, oi[:, None])]
        S.append(((P[:, 2:] - Z0) / .25, np.arange(n)[:, None])); i = np.array([h[0] for h in hint]); S.append((lot(R[i], [h[1] for h in hint]) / np.array([[h[2]] for h in hint]), i[:, None]))
        if n > 2:
            t = np.arange(n - 2)[:, None] + np.array([0, 1, 2]); S.append(((P[2:] - 2 * P[1:-1] + P[:-2]) / np.array([lisse_px, lisse_px, lisse_z]), t)); w = lot(R[1:], R[:-1]); S.append(((w[1:] - w[:-1]) / rd[0], t))
        return S
    h = np.array([1, 1, .003, .003, .003, .003])
    for rd[0] in raides:
        lam = 1e-2; S = residus(P, R); c = sum((s ** 2).sum() for s, _ in S)
        for _ in range(tours):
            H, g = np.zeros((6 * n, 6 * n)), np.zeros(6 * n); J = [np.zeros((s.shape[0], s.shape[1], im.shape[1], 6)) for s, im in S]
            for k in range(6):
                for mod in range(3):
                    P2, R2 = P.copy(), R.copy(); M = np.arange(mod, n, 3)
                    if k < 3: P2[M, k] += h[k]
                    else: R2[M] = rot(np.eye(3)[k - 3] * h[k]) @ R[M]
                    for (s, im), (s2, _), Q in zip(S, residus(P2, R2), J):
                        for e in range(im.shape[1]): q = im[:, e] % 3 == mod; Q[q, :, e, k] = (s2[q] - s[q]) / h[k]
            for (s, im), Q in zip(S, J):
                m, d, e, _ = Q.shape; Q = Q.reshape(m, d, 6 * e); col = (im[:, :, None] * 6 + np.arange(6)).reshape(m, 6 * e); np.add.at(H, (col[:, :, None], col[:, None, :]), np.einsum("mda,mdb->mab", Q, Q)); np.add.at(g, col, np.einsum("mda,md->ma", Q, s))
            ok = False
            for _ in range(8):
                x = -np.linalg.solve(H + lam * np.diag(np.diag(H) + 1e-6), g).reshape(n, 6); P2 = P + x[:, :3]; R2 = np.array([rot(a_) @ b for a_, b in zip(x[:, 3:], R)]); S2 = residus(P2, R2); c2 = sum((s ** 2).sum() for s, _ in S2)
                if c2 < c: ok = True; break
                lam *= 5
            if not ok: break
            fini = c - c2 < 1e-4 * c; P, R, S, c, lam = P2, R2, S2, c2, lam / 4
            if fini: break
    e = np.linalg.norm(projette(P[oi], R[oi], ou)[0] - oq, axis=1); v = np.degrees(np.linalg.norm(lot(R[1:], R[:-1]), axis=1)) if n > 1 else np.zeros(1)
    print("%s %d-%d : %d repères, écart moyen %.1f px, pire %.0f ; z %.2f à %.2f ; tour le plus vif %.0f degrés par image" % (nom, N[0], N[-1], len(e), e.mean(), e.max(), np.exp(P[:, 2]).min(), np.exp(P[:, 2]).max(), v.max()))
    print("   les pires :", ", ".join("%d%s %.0f" % (N[oi[i]], obs[i][4], e[i]) for i in np.argsort(-e)[:12])); return N, P, R
if __name__ == "__main__":
    S = lire(); f = D + "/trajectoires.json"; T = json.load(open(f)) if os.path.exists(f) else {}
    for nom in sys.argv[1:] or S:
        N, P, R = passage(nom, S[nom]); T[nom] = {str(k): [round(float(x), 4) for x in (p[0], p[1], math.exp(p[2]), *r[:, 0], *r[:, 2])] for k, p, r in zip(N, P, R)}
    open(f, "w").write("{\n" + ",\n".join('"%s": {\n%s\n}' % (c, ",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in t.items())) for c, t in T.items()) + "\n}\n")
