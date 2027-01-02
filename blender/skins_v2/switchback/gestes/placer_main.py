"""Où mettre notre bras (un bloc sans doigts) autour du manche tenu, pour que rien ne traverse le poing et que tout se lise.
À chaque instant : toutes les places possibles autour du manche (24 directions, 3 écarts) ; coût = ce qui entre dans le bloc + ce que le bloc cache + les sauts de la main ; puis le meilleur chemin.
placer_main.py [gestes] -> mains.json : {geste: [[t, gx, gy, gz], ...]} = le glissement du couteau dans la main, repère de l'outil (lu par choregraphie.py)."""
import json, os, sys
os.environ["SANS_MAINS"] = "1"
from choregraphie import *
from choregraphie import _GT
PTS = {n: np.c_[p, np.ones(len(p))] @ np.array(Z.B2T).T for n, p in Z.points_pleins(.075).items()}
TENU = np.concatenate([PTS["Corps_MancheB"], PTS["Corps_VisB"]]); LAME = PTS["Teinte_Lame"]; LIBRE = np.concatenate([PTS["Corps_MancheA"], PTS["Corps_VisA"]])
def dedans(P, M):
    """profondeur de chaque point dans le bloc (négatif : dehors)"""
    L = (P - M[:3, 3]) @ M[:3, :3]; return np.minimum(np.minimum(.48 - np.abs(L[..., 0]), .465 - np.abs(L[..., 1])), L[..., 2] + .5)
def poses(f, t):
    T, L, B, _ = f(t); TA = manche(T, L); return TA, (TENU @ TA.T)[:, :3], np.concatenate([(LAME @ T.T)[:, :3], (LIBRE @ (T @ pivot((1, 0, 0), AM, B)).T)[:, :3]])
def bloc(TA, g, b, t): return Z.cadreBras(Z.MAIN @ main(TA, g), b, .8391, 16 / 9, t)
PHI = np.radians(np.arange(0, 360, 15)); ECARTS = (.50, .55, .60, .66, .74); PRISES = (.55, .85); RAYS = np.linspace(.35, .97, 9)[:, None, None]
def candidats(TA, t, b, tenu, libre):
    c0, a = (TA @ np.array([0, AL[1], AL[2], 1.0]))[:3], TA[:3, 2]; c = c0 + .75 * a; e = -c / np.linalg.norm(c); n1 = e - a * (a @ e)
    if np.linalg.norm(n1) < .25: n1 = TA[:3, 0] - a * (a @ TA[:3, 0])
    n1 /= np.linalg.norm(n1); n2 = np.cross(a, n1); it = np.linalg.inv(TA); G, C = [], []
    for ph in PHI:
        for d, u in ((d, u) for d in ECARTS for u in PRISES):
            n = np.cos(ph) * n1 + np.sin(ph) * n2; m = c0 + u * a + d * n; g = _GT - (it @ np.append(m, 1))[:3]; M = bloc(TA, g, b, t)
            p1, p2 = dedans(tenu, M), dedans(libre, M); q1, q2 = (dedans(tenu * RAYS, M) > 0).any(0), (dedans(libre * RAYS, M) > 0).any(0)
            C.append(40 * max(0, p1.max() - .015) + 40 * max(0, p2.max() - .005) + 2.5 * q1.mean() + 4 * q2.mean() + 1.5 * (d - ECARTS[0]) + .35 * max(0, -n[0]) + .1 * (u > .8)); G.append(g)
    return np.array(G), np.array(C)
def chemin(f, T, raide=9.0):
    b = Z.bras_neufs()[0]; K = []
    for t in T: TA, a, l = poses(f, t); K.append(candidats(TA, t, b, a, l))
    V = [K[0][1]]; D = []
    for i in range(1, len(T)):
        d2 = ((K[i][0][:, None] - K[i - 1][0][None]) ** 2).sum(-1); dt = max(.0125, min(T[i] - T[i - 1], .05)); c = V[-1][None] + raide * d2 * (.0125 / dt); j = c.argmin(1); D.append(j); V.append(c[np.arange(len(j)), j] + K[i][1])
    i = int(V[-1].argmin()); S = [i]
    for j in D[::-1]: i = int(j[i]); S.append(i)
    S = S[::-1]; return np.array([K[k][0][s] for k, s in enumerate(S)]), [float(K[k][1][s]) for k, s in enumerate(S)]
def pousser(f, T, g, tours=45):
    """adoucir peut faire passer la main à travers le manche (d'un côté à l'autre) : on ressort ce qui est entré, on adoucit un peu, et on recommence"""
    b = Z.bras_neufs()[0]; PO = [poses(f, t) for t in T]; W = np.array([[np.exp(-.5 * ((a - c) / .009) ** 2) for c in T] for a in T]); W /= W.sum(1, keepdims=True); g = g.copy()
    def prof(i, x): M = bloc(PO[i][0], x, b, T[i]); return max(dedans(PO[i][1], M).max(), dedans(PO[i][2], M).max())
    for k in range(tours):
        pire = []
        for i in range(len(T)):
            p = prof(i, g[i]); pire.append(p)
            if p > -.01:
                d = np.array([prof(i, g[i] + e) - prof(i, g[i] - e) for e in np.eye(3) * .01]) / .02; n2 = d @ d
                if n2 > 1e-4: s = -d * (p + .02) / n2; g[i] = g[i] + s * min(1, .08 / np.linalg.norm(s))
        if k < tours - 3: g = .5 * g + .5 * (W @ g)
    print("  après poussée : au pire %.3f stud à %.3f s ; plus grand pas de la main %.2f stud par 1/60 s" % (max(pire), T[int(np.argmax(pire))], max(np.linalg.norm(g[1:] - g[:-1], axis=1) / np.maximum(T[1:] - T[:-1], 1e-6)) / 60)); return g
TEMPS = dict(sortie=np.arange(0, .601, .0125), inspection=np.r_[np.arange(.025, .95, .0125), 1.8, np.arange(2.64, 3.45, .0125)])
if __name__ == "__main__":
    FIC = os.path.join(ICI, "mains.json"); J = json.load(open(FIC)) if os.path.exists(FIC) else {}
    for nom in sys.argv[1:] or GESTES:
        if nom.startswith("coup"): continue
        f, d = GESTES[nom][:2]; T = TEMPS.get(nom, np.arange(0, d + 1e-6, .0125)); g, c = chemin(f, T)
        # adouci : une fenêtre de 0,05 s (moyenne pondérée)
        W = np.array([[np.exp(-.5 * ((a - b) / .016) ** 2) for b in T] for a in T]); W /= W.sum(1, keepdims=True); g = pousser(f, T, W @ g)
        J[nom] = [[round(float(t), 4), *[round(float(x), 4) for x in v]] for t, v in zip(T, g)]; print(nom, len(T), "coût moyen %.2f, pire %.2f à %.3f" % (np.mean(c), max(c), T[int(np.argmax(c))]))
        print("  " + " ".join("%.2f:%.1f" % (t, x) for t, x in zip(T, c) if x > 1.2)); json.dump(J, open(FIC, "w"))
