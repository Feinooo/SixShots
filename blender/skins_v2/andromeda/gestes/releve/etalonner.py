"""Relevé, étape 1 bis : le champ de la caméra de la vidéo et les vraies proportions du karambit, par cinq repères pointés à l'œil sur quatre images
(centre du trou, pointe de l'anneau, dent de garde, coin du collier côté dos, pointe de la lame). Moindres carrés (poses + plan + focale)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from suivi import rot, rotvec
from piste import base
V = {"i120": ([(889.3, 293.3), (881.7, 258), (793.3, 462), (871.7, 539.3), (601, 636.3)], [-.225, -.974, 0], [-.974, .225, 0]),
     "i1": ([(700, 539), (662.5, 536), (909, 541.5), (976, 606.5), (1066, 492.5)], [.95, -.1, .2], [.2, .5, -.8]),
     "c1_15": ([(580.5, 500), (621.5, 507.5), (381, 451), (302.5, 490), (266.5, 378.5)], [-.97, .1, .1], [0.0, .5, -.8]),
     "i60": ([(915.5, 491), (905, 514), (981, 484.5), (1059, 418.8), (1038.6, 607.7)], [.8, .3, .5], [.3, -.8, .5])}
TROUS = {"i120": dict(ymin=274, ymax=313.3, xmax=910), "i1": dict(xmin=682.5, ymin=519, ymax=559), "c1_15": dict(xmax=598.5, ymin=482.5, ymax=517.5)}
POIDS_A = 0.05      # le centre du trou est caché par l'index : ses bords (TROUS) comptent, pas lui
DOS = {"i120": 0.40, "i1": 0.30, "c1_15": 0.30, "i60": 0.30}
def smax(v): m = v.max(); return m + math.log(np.exp((v - m) * 3).sum()) / 3 - 0.5
N = list(V)
def plan(q): return np.array([[0, 0, 0], [q[0], q[1], 0], [q[2], q[3], 0], [q[4], q[5], 0], [q[6], q[7], 0]])
def proj(F, R, T, P): Q = P @ R.T + T; return np.stack([640 + F * Q[:, 0] / -Q[:, 2], 360 - F * Q[:, 1] / -Q[:, 2]], 1)
def deplie(x): return x[0], plan(x[1:9]), [(x[9 + 6 * i:12 + 6 * i], x[12 + 6 * i:15 + 6 * i]) for i in range(len(N))]
def res(x, bases, F0=None):
    F, P, L = deplie(x); r = []
    for (t, w), n, B in zip(L, N, bases): r.append((proj(math.exp(F), rot(w) @ B, np.array([t[0], t[1], -math.exp(t[2])]), P) - V[n][0])); r[-1][0] *= POIDS_A; r[-1] = r[-1].ravel()
    a = np.linspace(0, 2 * np.pi, 73)[:-1]; rt = x[-1]; cer = np.stack([rt * np.cos(a), rt * np.sin(a), 0 * a], 1)
    for (t, w), n, B in zip(L, N, bases):
        M = rot(w) @ B; T = np.array([t[0], t[1], -math.exp(t[2])]); q = proj(math.exp(F), M, T, cer); ext = dict(xmin=-smax(-q[:, 0]), xmax=smax(q[:, 0]), ymin=-smax(-q[:, 1]), ymax=smax(q[:, 1]))
        r.append(np.array([ext[k] - v for k, v in TROUS.get(n, {}).items()]))
        r.append([6 * (-M[:, 1] @ (-T / np.linalg.norm(T)) - DOS[n])])      # ce qu'on voit de la tranche du dos
    P5 = P[4]; r.append([200 * (np.linalg.norm(P5) - 1), 200 * (P[2][1] - 0.13)])     # échelle : anneau -> pointe = 1 ; orientation de e1 dans le plan (jauge)
    if F0: r.append([300 * (F - math.log(F0))])
    return np.concatenate(r)
def lm(f, x, n=200):
    r = f(x); c = r @ r; l = 1e-2
    for _ in range(n):
        J = np.stack([(f(x + h) - r) / 1e-5 for h in np.eye(len(x)) * 1e-5], 1); A = J.T @ J
        for _ in range(8):
            d = np.linalg.solve(A + l * np.diag(np.diag(A) + 1e-6), -J.T @ r); r2 = f(x + d); c2 = r2 @ r2
            if c2 < c: x, r, dc, c = x + d, r2, c - c2, c2; l = max(l / 4, 1e-9); break
            l *= 4
        else: break
        if dc < 1e-7: break
    return x, c
if __name__ == "__main__":
    rng = np.random.default_rng(3); T = []
    for essai in range(24):
        f = 711.0; x = [math.log(f), -.11, 0, .48, .13, .61, -.03, .9, .44]; bases = []
        for n in N:
            p, e1, e2 = V[n]; z = f / max(np.linalg.norm(np.subtract(p[4], p[0])), 330); x += [(p[0][0] - 640) / f * z, -(p[0][1] - 360) / f * z, math.log(z), *rng.normal(0, 0.35, 3)]; bases.append(base(e1, e2))
        x.append(0.065); x, c = lm(lambda y: res(y, bases, 711.0), np.array(x), 80); T.append((c, x, bases))
    T.sort(key=lambda k: k[0])
    for c, x, bases in [k for i, k in enumerate(T) if i == 0 or k[0] > T[i-1][0] * 1.01][:5]:
        F, P, L = deplie(x); r = res(x, bases)[:40].reshape(4, 5, 2); r[:, 0] = 0
        print("F %.0f (champ vertical %.1f)" % (math.exp(F), 2 * math.degrees(math.atan(360 / math.exp(F)))), "coût %.1f" % c, "erreur px", np.round(np.sqrt((r ** 2).sum(2)).max(1), 1), "plan", np.round(P[:, :2], 3).tolist(), "trou %.3f" % x[-1])
        for n, B, (t, w) in zip(N, bases, L): R = rot(w) @ B; print("    ", n, "e1", np.round(R[:, 0], 2), "e2", np.round(R[:, 1], 2), "e3", np.round(R[:, 2], 2), "z %.2f" % math.exp(t[2]))
    # le contour entier : celui pointé sur la pause (image 120), reprojeté sur le plan trouvé (la face visible est du côté -e3)
    import json; from suivi import EXT
    c, x, bases = T[0]; F, P, L = deplie(x); F = math.exp(F); t, w = L[0]; R = rot(w) @ bases[0]; O = np.array([t[0], t[1], -math.exp(t[2])]); C = []
    for a, b in EXT:
        d = np.array([(a / 3 + 600 - 640) / F, -(b / 3 + 260 - 360) / F, -1.0]); O2 = O - 0.018 * R[:, 2]; k = (O2 @ R[:, 2]) / (d @ R[:, 2]); q = R.T @ (d * k - O); C.append([round(float(q[0]), 4), round(float(q[1]), 4)])
    C = C[:36] + [[0.13, 0.062], [0.085, 0.088], [0.03, 0.103], [-0.03, 0.094], [-0.075, 0.052]]      # le bord caché par l'index : un anneau rond
    json.dump(dict(focale=F, trou=float(x[-1]), contour=C, poses={n: dict(t=[t[0], t[1], -math.exp(t[2])], R=(rot(w) @ B).tolist()) for n, B, (t, w) in zip(N, bases, L)}), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "etalon.json"), "w"), indent=1)
    print("contour", C)
