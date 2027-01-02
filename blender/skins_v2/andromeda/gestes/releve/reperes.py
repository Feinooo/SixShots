"""Relevé, étape finale : une seule trajectoire lisse par plan (position du centre de l'anneau, profondeur, orientation du couteau), calée d'un coup sur
tous les repères pointés à l'œil (reperes.json), les images étalonnées (etalon.json) et, là où il est bon, le suivi des masques (piste.py).
  python -B reperes.py <dossier de travail>      -> trajectoires.json (nombres seulement) : par plan et par image [x, y, z, e1x, e1y, e1z, e3x, e3y, e3z]"""
import sys, os, math, json; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np
from suivi import CONTOUR, F, lieu, rot, rotvec
PLAN = {"G": (-.11, -.005), "A": (0, 0), "B": (.486, .130), "C": (.620, -.022), "D": (.899, .437), "K": (.60, .03), "N": (.365, 0.073), "H": (.15, -.01), "V": tuple(CONTOUR[np.argmax(CONTOUR[:, 0])][:2])}
SIGMA = {"G": 5, "A": 8, "B": 5, "C": 6, "D": 5, "K": 7, "N": 4, "H": 25, "V": 30}
SEG = {"sortie": [(6, 72)], "inspection": [(1, 121), (119, 291)], "coup1": [(9, 24), (50, 78)], "coup2": [(5, 99)]}
ET = json.load(open(D + "/etalon.json"))["poses"]
FIXE = {"sortie": [("i1", 69, 72, 0)], "inspection": [("i1", 1, 10, 1), ("i60", 60, 60, 1), ("i120", 118, 122, 1), ("i1", 291, 291, 0)], "coup1": [("c1_15", 15, 15, 1), ("i1", 71, 78, 0)], "coup2": [("i1", 5, 7, 1), ("i1", 94, 99, 0)]}
SUIVI = {"sortie": ("a", 56, 72), "inspection": None, "coup1": None, "coup2": None}
def ecran(t): return np.array([640 - F * t[0] / t[2], 360 + F * t[1] / t[2], math.log(-t[2])])
def cadre(e1, e3): e1 = np.array(e1, float); e1 /= np.linalg.norm(e1); e3 = np.array(e3, float); e3 -= e1 * (e1 @ e3); e3 /= np.linalg.norm(e3); return np.c_[e1, np.cross(e3, e1), e3]
def resoudre(clip, a, b, W, rep, tours=60):
    N = np.arange(a, b + 1); n = len(N); r = {int(k): v for k, v in rep.items() if k != "_" and a <= int(k) <= b}; obs, hint, fixe = [], [], []
    for k, v in sorted(r.items()):
        obs += [(k - a, PLAN[q], v[q], SIGMA[q]) for q in PLAN if q in v]
        if "e1" in v: hint.append((k - a, cadre(v["e1"], v["e3"]), .15 if v.get("sur") else .9))
    for nom, i, j, place in FIXE[clip]:
        for k in range(i, j + 1):
            if a <= k <= b: fixe.append((k - a, ecran(ET[nom]["t"]), np.array(ET[nom]["R"], float), place))
    if SUIVI[clip]:
        q = np.load("%s/piste_%s_%s.npz" % (W, clip, SUIVI[clip][0]))
        for k, p, R in zip(q["n"], q["p"], q["R"]):
            if max(a, SUIVI[clip][1]) <= k <= min(b, SUIVI[clip][2]): fixe.append((k - a, p[:3], R, 2))
    cle = sorted([(i, R) for i, R, _ in hint] + [(i, R) for i, _, R, _ in fixe], key=lambda c: c[0]); R0 = np.zeros((n, 3, 3))    # départ : arcs entre les sens attendus
    for i in range(n):
        av = [c for c in cle if c[0] <= i]; ap = [c for c in cle if c[0] >= i]; A = av[-1] if av else ap[0]; B = ap[0] if ap else av[-1]
        R0[i] = A[1] if A[0] == B[0] else rot(rotvec(B[1] @ A[1].T) * (i - A[0]) / (B[0] - A[0])) @ A[1]
    px = {}
    for i, _, uv, _ in obs: px.setdefault(i, []).append(uv)
    for i, p, _, pl in fixe:
        if pl: px[i] = [p[:2]]
    I = sorted(px); P = np.c_[[np.interp(np.arange(n), I, [np.mean(px[i], 0)[k] for i in I]) for k in (0, 1)]].T; P = np.c_[P, np.full(n, math.log(1.82))]; R = R0.copy()
    oi = np.array([o[0] for o in obs]); ou = np.array([o[1] for o in obs], float); oq = np.array([o[2] for o in obs], float); os_ = np.array([o[3] for o in obs], float)
    def lot(f, A, B):
        """vecteur tour de A @ B transposée, pour tout un lot"""
        Q = np.einsum("nij,nkj->nik", np.asarray(A), np.asarray(B)); v = np.stack([Q[:, 2, 1] - Q[:, 1, 2], Q[:, 0, 2] - Q[:, 2, 0], Q[:, 1, 0] - Q[:, 0, 1]], 1) / 2; s = np.linalg.norm(v, axis=1); c = (np.trace(Q, axis1=1, axis2=2) - 1) / 2
        return v * np.where(s > 1e-9, np.arctan2(s, c) / np.maximum(s, 1e-12), 1)[:, None]
    raide = [.05]                                                # d'abord un mouvement raide (bon bassin), puis de plus en plus libre
    def residus(P, R):
        """liste de (residu, images touchées)"""
        z = np.exp(P[oi, 2]); X = np.c_[(P[oi, 0] - 640) * z / F, (360 - P[oi, 1]) * z / F, -z] + np.einsum("nij,nj->ni", R[oi], np.c_[ou, np.zeros(len(ou))]); q = np.c_[640 + F * X[:, 0] / -X[:, 2], 360 - F * X[:, 1] / -X[:, 2]]
        d = (q - oq) / os_[:, None]; m = np.linalg.norm(d, axis=1, keepdims=True); d = d * np.sqrt(np.where(m > 3, (6 * m - 9), m * m)) / np.maximum(m, 1e-9); S = [(d, oi[:, None])]
        S.append(((P[:, 2:] - math.log(1.82)) / .12, np.arange(n)[:, None]))
        if hint: i = np.array([h[0] for h in hint]); S.append((lot(rotvec, R[i], [h[1] for h in hint]) / np.array([[h[2]] for h in hint]), i[:, None]))
        if fixe:
            i = np.array([h[0] for h in fixe]); g = np.array([{0: .15, 1: .06, 2: .2}[h[3]] for h in fixe]); S.append((lot(rotvec, R[i], [h[2] for h in fixe]) / g[:, None], i[:, None]))
            k = [h for h in fixe if h[3]]
            if k: i = np.array([h[0] for h in k]); S.append(((P[i] - np.array([h[1] for h in k])) / np.array([[6, 6, .05] if h[3] == 1 else [14, 14, .1] for h in k]), i[:, None]))
        t = np.arange(n - 2)[:, None] + np.array([0, 1, 2]); S.append(((P[2:] - 2 * P[1:-1] + P[:-2]) / np.array([14, 14, .015]), t))
        w = lot(rotvec, R[1:], R[:-1]); S.append(((w[1:] - w[:-1]) / raide[0], t)); return S
    for raide[0] in (.05, .09, .13):
        lam = 1e-2; S = residus(P, R); c = sum((s ** 2).sum() for s, _ in S); h = np.array([1, 1, .003, .003, .003, .003])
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
                m, d, e, _ = Q.shape; Q = Q.reshape(m, d, 6 * e); col = (im[:, :, None] * 6 + np.arange(6)).reshape(m, 6 * e)
                np.add.at(H, (col[:, :, None], col[:, None, :]), np.einsum("mda,mdb->mab", Q, Q)); np.add.at(g, col, np.einsum("mda,md->ma", Q, s))
            ok = False
            for _ in range(8):
                x = -np.linalg.solve(H + lam * np.diag(np.diag(H) + 1e-6), g).reshape(n, 6); P2 = P + x[:, :3]; R2 = np.array([rot(a) @ b for a, b in zip(x[:, 3:], R)]); S2 = residus(P2, R2); c2 = sum((s ** 2).sum() for s, _ in S2)
                if c2 < c: ok = True; break
                lam *= 5
            if not ok: break
            fini = c - c2 < 1e-4 * c; P, R, S, c, lam = P2, R2, S2, c2, lam / 4
            if fini: break
    z = np.exp(P[oi, 2]); X = np.c_[(P[oi, 0] - 640) * z / F, (360 - P[oi, 1]) * z / F, -z] + np.einsum("nij,nj->ni", R[oi], np.c_[ou, np.zeros(len(ou))]); q = np.c_[640 + F * X[:, 0] / -X[:, 2], 360 - F * X[:, 1] / -X[:, 2]]; e = np.linalg.norm(q - oq, axis=1)
    noms = [k for i, v in sorted(r.items()) for k in PLAN if k in v]; print("%s %d-%d : %d repères, écart moyen %.1f px, pire %.0f ; z %.2f à %.2f ; tour le plus vif %.0f degrés par image" % (clip, a, b, len(e), e.mean(), e.max(), np.exp(P[:, 2]).min(), np.exp(P[:, 2]).max(), np.degrees(np.linalg.norm(lot(rotvec, R[1:], R[:-1]), axis=1)).max()))
    W0 = np.degrees(np.linalg.norm(lot(rotvec, R[1:], R[:-1]), axis=1)); print("   les pires :", ", ".join("%d%s %.0f" % (N[oi[i]], noms[i], e[i]) for i in np.argsort(-e)[:10])); return N, P, R
if __name__ == "__main__":
    W = sys.argv[1]; SEG = {k: v for k, v in SEG.items() if len(sys.argv) < 3 or k in sys.argv[2:]}; rep = json.load(open(D + "/reperes.json", encoding="utf-8")); T = json.load(open(D + "/trajectoires.json")) if os.path.exists(D + "/trajectoires.json") else {}
    for clip in SEG:
        T[clip] = {}; L = []
        for a, b in SEG[clip]:
            N, P, R = resoudre(clip, a, b, W, rep[clip]); L.append((N, P, R))
            if clip == "inspection" and a > 1: P[:3] += (L[0][1][-3:] - P[:3]) * np.array([1, .6, .3])[:, None]
            for k, p, r in zip(N, P, R): T[clip][str(k)] = [round(float(x), 4) for x in (p[0], p[1], math.exp(p[2]), *r[:, 0], *r[:, 2])]
        np.savez("%s/piste_%s_final.npz" % (W, clip), n=np.concatenate([l[0] for l in L]), p=np.concatenate([l[1] for l in L]), R=np.concatenate([l[2] for l in L]))
    open(D + "/trajectoires.json", "w").write("{\n" + ",\n".join('"%s": {\n%s\n}' % (c, ",\n".join('"%s": %s' % (k, json.dumps(v)) for k, v in t.items())) for c, t in T.items()) + "\n}\n")
