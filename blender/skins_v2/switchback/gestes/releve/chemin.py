"""Chaque piste reliée d'un bout à l'autre, les deux sens de profondeur (miroir.py) comme candidats : chaque image essaie aussi les poses de ses voisines, puis le chemin le plus lisse
(programmation dynamique ; l'orientation du MANCHE TENU, donc de la main, ne saute pas). Écrit brut/chemin_<piste>.npz. chemin.py <piste> [tours] [image a] [image b] (inspection : en deux parties, 70 500 puis 600 9999, pour la mémoire)"""
import rapide, sys, time
from suivi import *
from pister import S
from miroir import CLIPS, mir, K1
from relier import ecart, S3, I1, pointes
import coups as Co
from mesures_1 import piste                                # (la 1re version des pistes : point de départ, voir NOTES.md)
from multiprocessing import Pool
PTSN = dict(sortie=pointes(S3, .4), inspection=pointes(I1, .3), coup1={**pointes(Co.C1, .4), **pointes(Co.R1, .4)}, coup2={**pointes(Co.C2, .4), **pointes(Co.R2, .4)})
def un(a):
    (c, w, m, o), Z_, libre, pts = a; r = []; rapide.PTS[:] = pts
    for z in Z_:
        try:
            q, e = affiner(z, c, w, o, prior=z, k=K1, flous=(3, 1), it=6, libre=libre); pt = (np.abs(rapide.projeter_points(q)).mean() * .01 if pts else 0); r.append((e + pt, q))
        except np.linalg.LinAlgError: pass
    return r
def trier(r, k=7):
    s = []
    for x in sorted(r, key=lambda x: x[0]):
        if all(ecart(x[1], y[1]) > .15 for y in s): s.append(x)
        if len(s) == k: break
    return s
OUVERT = np.array([-4.0, 8.0])                                   # couteau ouvert : les deux angles qui collent le mieux à celui de la vidéo (rendus 0, 0 dans le jeu)
def voie(ns, R, lisse, fin=None):
    C, D = [np.array([x[0] for x in R[0]])], []
    for i in range(1, len(ns)):
        dn = max(1.0, min(ns[i] - ns[i - 1], 40) / 3); m = np.array([[C[-1][a] + lisse / dn * ecart(R[i - 1][a][1], x[1]) for a in range(len(R[i - 1]))] for x in R[i]]); D.append(m.argmin(1)); C.append(m.min(1) + np.array([x[0] for x in R[i]]))
    if fin is not None: C[-1] = C[-1] + .08 * np.array([ecart(x[1], fin) for x in R[-1]])      # la dernière image est le repos : le même que celui d'où part l'inspection
    k = int(C[-1].argmin()); K_ = [k]
    for d in D[::-1]: k = int(d[k]); K_.append(k)
    return K_[::-1]
if __name__ == "__main__":
    nom = sys.argv[1]; tours = int(sys.argv[2]) if len(sys.argv) > 2 else 5; t0 = time.time(); clip, ga = CLIPS[nom]; q = piste(nom); z = np.load(ICI + "/brut/miroir.npz"); ns = [int(n) for n in z[nom + "_n"]]; P, E = z[nom + "_p"], z[nom + "_e"]
    a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 9999); g_ = [i for i, n in enumerate(ns) if a <= n <= b]; ns = [ns[i] for i in g_]; P, E = P[g_], E[g_]; q.P, q.LB = q.P[g_], q.LB[g_]; suf = "_%d" % a if a else ""
    f = np.load(S + clip + "_fond.npy"); I = images(clip, ns[0], ns[-1] - ns[0] + 1); M = [masques(I[n - ns[0]], f, ga(n)) for n in ns]; pts = PTSN[nom]
    fixe = lambda i: (q.LB[i] == 0).all() or nom.startswith("coup"); lib = [list(range(6)) if fixe(i) else None for i in range(len(ns))]; LBf = lambda i, p: np.r_[p[:6], OUVERT if fixe(i) else p[6:]]
    with Pool(6) as pool:
        R = [[] for _ in ns]; fait = [[] for _ in ns]; neuf = [[LBf(i, x) for x in (q.P[i], mir(q.P[i]), *P[i])] for i in range(len(ns))]
        if os.path.exists(ICI + "/brut/graines_%s.npz" % nom):
            z = np.load(ICI + "/brut/graines_%s.npz" % nom); [neuf[ns.index(int(n))].append(p) for n, p in zip(z["n"], z["p"]) if int(n) in ns]
        for tour in range(tours + 1):
            A = []
            for i in range(len(ns)):
                g = []
                for x in neuf[i]:
                    if all(ecart(x, y) > .2 for y in fait[i]): g.append(x); fait[i].append(x)
                A.append((M[i], g, lib[i], pts.get(ns[i], [])))
            V = pool.map(un, A, 1); R = [trier(r + v) for r, v in zip(R, V)]; print("tour", tour, sum(len(a[1]) for a in A), "essais, %.0f s" % (time.time() - t0), flush=True)
            neuf = [[LBf(i, x[1]) for j in (i - 1, i + 1) if 0 <= j < len(ns) for x in R[j][:4]] for i in range(len(ns))]
    def garde(n, x): return not (nom == "inspection" and 819 <= n <= 855 and (expm(x[1][3:6]) @ Rz(x[1][6]))[1, 2] > .1)      # (la main ne peut pas basculer de 57 degrés en 5 ms et revenir : ce sens-là est écarté)
    R = [[x for x in r if garde(n, x)] or r for n, r in zip(ns, R)]
    ref = piste("inspection").P[0].copy() if b > 999 else None; K_ = voie(ns, R, .04, ref); P2 = np.array([R[i][k][1] for i, k in enumerate(K_)]); E2 = np.array([R[i][k][0] for i, k in enumerate(K_)]); np.savez(ICI + "/brut/chemin_%s%s.npz" % (nom, suf), n=np.array(ns), p=P2, e=E2)
    H = [expm(p[3:6]) @ Rz(p[6]) for p in P2]
    print(nom, " ".join("%d:%.2f(%.2f)n%+.1f%+.1f%+.1f/%.0f" % (n, e, r[0][0], *h[:, 2], np.degrees(np.linalg.norm(logm(h @ g.T)))) for n, e, r, h, g in zip(ns, E2, R, H, [H[0]] + H[:-1])))
