"""Recherche large sur quelques images (l'orientation de départ tirée au hasard dans toute la sphère) : large.py <extrait ralenti : inspection|sortie|coup1> n0 n1 pas essais -> brut/large_<n0>.npz (les 8 meilleures poses distinctes de chaque image)"""
import rapide, sys
from suivi import *
from pister import S
from miroir import CLIPS
from relier import ecart
from multiprocessing import Pool
SIG_S, RAIDE_S = .2, .06                                        # (la taille, donc la distance, presque libre)
def un(a):
    (c, w, m, o), g, graine, N = a; r = np.random.default_rng(graine); R = []; rapide.PTS[:] = []
    for i in range(N):
        z = g.copy(); z[:2] += r.normal(0, 12, 2); z[2] += r.normal(0, SIG_S); q = r.normal(size=4); q /= np.linalg.norm(q); v = q[1:] / max(1e-9, np.linalg.norm(q[1:])) * 2 * np.arctan2(np.linalg.norm(q[1:]), q[0]); z[3:6] = logm(expm(v)); z[6] = np.clip(g[6] + r.normal(0, 30), 0, 180); z[7] = np.clip(g[7] + r.normal(0, 20), 0, 180)
        try: q, e = affiner(z, c, w, o, prior=z, k=np.array([.02, .02, RAIDE_S, .005, .005, .005, .02, .02]), flous=(5, 2), it=9); R.append((e, q))
        except np.linalg.LinAlgError: pass
    return R
if __name__ == "__main__":
    nom, n0, n1, pas, N = sys.argv[1], *map(int, sys.argv[2:6]); clip, ga = CLIPS[nom]; ns = list(range(n0, n1 + 1, pas)); z = np.load(ICI + "/brut/chemin_%s.npz" % (sys.argv[6] if len(sys.argv) > 6 else nom)); f = np.load(S + clip + "_fond.npy"); I = images(clip, n0, n1 - n0 + 1); D = {}
    with Pool(6) as pool:
        M = [masques(I[n - n0], f, ga(n)) for n in ns]; G_ = [z["p"][np.argmin(abs(z["n"] - n))] for n in ns]; R = pool.map(un, [(m, g, 97 * i + j, N // 4) for i, (m, g) in enumerate(zip(M, G_)) for j in range(4)], 1); R = [sum(R[4 * i:4 * i + 4], []) for i in range(len(ns))]
    for n, r in zip(ns, R):
        s = []
        for x in sorted(r, key=lambda x: x[0]):
            if all(ecart(x[1], y[1]) > 2 for y in s): s.append(x)
            if len(s) == 8: break
        D["p%d" % n] = np.array([x[1] for x in s]); D["e%d" % n] = np.array([x[0] for x in s])
        print(n, " | ".join("%.3f s%.2f n%+.1f%+.1f%+.1f d%+.1f%+.1f%+.1f L%.0f B%.0f" % (e, p[2], *(expm(p[3:6]))[:, 2], *(expm(p[3:6]))[:, 0], p[6], p[7]) for e, p in s[:6]), flush=True)
    np.savez(ICI + "/brut/large_%d.npz" % n0, n=np.array(ns), **D)
