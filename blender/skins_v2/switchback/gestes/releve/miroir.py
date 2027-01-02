"""Ambiguïté de profondeur : une figure presque plate vue de loin a la même silhouette que son miroir (avant <-> arrière). Chaque pose gardée est réajustée dans les deux sens ;
la perspective (la pointe plus grosse si elle vient vers l'oeil) départage. Écrit brut/miroir.npz : par piste, image -> (pose, erreur) des deux sens."""
import rapide, sys
from suivi import *
from pister import S, G, IR, SR, CO
from mesures_1 import piste                                # (la 1re version des pistes : point de départ, voir NOTES.md)
from multiprocessing import Pool
M = np.diag([1, 1, -1.]); K1 = np.array([.02, .02, .2, .02, .02, .02, .05, .05])
CLIPS = dict(sortie=(SR, lambda n: G if n > 195 else None), inspection=(IR, lambda n: G if n < 128 or n > 930 else None), coup1=(CO, lambda n: G if n < 31 or n > 170 else None), coup2=(CO, lambda n: G if n > 590 else None))
def mir(p): q = p.copy(); R = expm(p[3:6]); q[3:6] = logm(M @ R @ M); return q
def un(a):
    (c, w, m, o), p, libre = a; r = []
    for z in (p, mir(p)):
        try: r.append(affiner(z, c, w, o, prior=z, k=K1, flous=(3, 2, 1), it=8, libre=libre))
        except np.linalg.LinAlgError: r.append((z, 9.0))
    return r
if __name__ == "__main__":
    D = {}
    with Pool(6) as pool:
        for nom in sys.argv[1:] or ("sortie", "inspection", "coup1", "coup2"):
            clip, ga = CLIPS[nom]; q = piste(nom); f = np.load(S + clip + "_fond.npy"); ns = [int(n) for n in q.n]; I = images(clip, ns[0], ns[-1] - ns[0] + 1); P = q.P.copy(); P[:, 6:8] = q.LB
            A = [(masques(I[n - ns[0]], f, ga(n)), p, None) for n, p in zip(ns, P)]; R = pool.map(un, A, 4)
            D[nom + "_n"] = np.array(ns); D[nom + "_p"] = np.array([[x[0] for x in r] for r in R]); D[nom + "_e"] = np.array([[x[1] for x in r] for r in R])
            print("==", nom); print(" ".join("%d:%.3f/%.3f%s(z%+.1f)" % (n, r[0][1], r[1][1], "<" if r[0][1] < r[1][1] - .01 else ">" if r[1][1] < r[0][1] - .01 else "=", expm(r[0][0][3:6])[2, 0]) for n, r in zip(ns, R)))
    np.savez(ICI + "/brut/miroir.npz", **D)
