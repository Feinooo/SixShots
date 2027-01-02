"""le bras du jeu posé comme dans rendu_jeu, sans Blender : tri() pour les vues, mesure de la garde en ligne de commande"""
import sys, os, math
S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, S)
import numpy as np, voir as V, fbx
n_ = V.n_; B = V.B
def pose_bras():
    O = fbx.lire(os.path.join(os.path.dirname(S), "..", "..", "..", "Bras.fbx")); c = lambda n: next((g["pos"].min(0) + g["pos"].max(0)) / 2 for k, g in O.items() if k.startswith(n)); peau = O["Peau_Bras"]
    main, coude = c("Marqueur_Main"), c("Marqueur_Coude"); haut = c("Marqueur_Haut") if any(k.startswith("Marqueur_Haut") for k in O) else main + (0, 0, 1)
    z = n_(coude - main); y = haut - main; y = n_(y - z * (y @ z)); x = n_(np.cross(y, z)); rep = np.eye(4); rep[:3, 0], rep[:3, 1], rep[:3, 2], rep[:3, 3] = x, y, z, main
    e = 4.8 / max(.01, np.linalg.norm(coude - main)); D = np.diag([e * .6, e * .6, e, 1.0])
    R = B.REPERES; prise, bout, hau = (np.array(R[k]) / 1000 for k in ("Prise", "Bout", "Haut")); up = n_(hau - prise); av = bout - prise; av = av - up * (av @ up); k = 2.3 / np.linalg.norm(av)
    rbx = np.array([[-1 / k, 0, 0, prise[0]], [0, 0, 1 / k, prise[1]], [0, 1 / k, 0, prise[2]], [0, 0, 0, 1]])
    M_ = V.Matrix; ang = lambda a, b, c_: M_.Rotation(a, 4, "X") @ M_.Rotation(b, 4, "Y") @ M_.Rotation(c_, 4, "Z")
    h0 = (M_.Translation((1.05, -1.25, -2.6)) @ ang(.12, .24, .16)).m; grip = (h0 @ np.array([0, -.12, .14, 1]))[:3]; cd = n_(np.array([.9, -1.05, 1.5])); cible = grip - cd
    lk = n_(cible - grip); dr = n_(np.cross(lk, (0, 1, 0))); u = np.cross(dr, lk); reg = np.eye(4); reg[:3, 0], reg[:3, 1], reg[:3, 2], reg[:3, 3] = dr, u, -lk, grip
    T = rbx @ np.linalg.inv(h0) @ reg @ D @ np.linalg.inv(rep); P = peau["pos"] @ T[:3, :3].T + T[:3, 3]; tr = P[peau["faces"]]
    no = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0]); vol = np.einsum("ij,ij->", tr[:, 0], no); return tr if vol > 0 else tr[:, ::-1]
if __name__ == "__main__":
    A = pose_bras(); print("bras", len(A), np.round(A.min((0, 1)) * 1000, 1), np.round(A.max((0, 1)) * 1000, 1))
    X = V.semer(A, 2.0); X = X[np.all((X > (-.06, -.1, -.13)) & (X < (.06, .12, .11)), 1)]; x0 = X[::30]; print(len(X), "points de peau pres de l'arme", flush=True)
    B.geometrie(False)
    def nn(Q, Y):
        o = np.empty(len(Q), np.float32)
        for i in range(0, len(Q), 500): o[i:i + 500] = np.sqrt((Q[i:i + 500] ** 2).sum(1)[:, None] + (Y ** 2).sum(1)[None] - 2 * Q[i:i + 500] @ Y.T + 1e-9).min(1)
        return o
    def dist(Q):
        g = nn(Q[::6], x0); m = g.min(); K = Q[nn(Q, x0[::4]) < m + .012]; c = K.mean(0); Y = X[nn(X, K[::max(1, len(K) // 200)]) < m + .008]
        if not len(Y) or not len(K): return m * 1000, np.round(c * 1000, 1)
        d = nn(K, Y); return d.min() * 1000, np.round(K[d.argmin()] * 1000, 1)
    import collections
    pires = collections.defaultdict(lambda: (1e9, None))
    for nom, pose in [("repos", dict(chien=24.0)), ("arme", dict(chien=0.0)), ("detente", dict(chien=24.0, detente=26.0)), ("griffe", dict(chien=24.0, griffe=100.0))] + [("ouvert%d" % o, dict(chien=24.0, ouverture=float(o))) for o in (20, 40, 60, 80)]:
        P, N, UV, M, Q = V.assembler(pose)
        for q in np.unique(Q):
            Y = V.semer(P[Q == q], 1.0); d, w = dist(Y)
            if d < pires[q][0]: pires[q] = (d, w, nom)
    for q, v in sorted(pires.items(), key=lambda t: t[1][0]): print("  %-22s %6.1f mm  %s %s" % (list(B.PIECES)[q], v[0], v[1], v[2]))
    print("FINI")
