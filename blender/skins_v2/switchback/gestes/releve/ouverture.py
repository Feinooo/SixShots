"""Inspection, images 226 à 250 : le manche libre et la lame ressortent derrière la main (tic 2 -> éventail). reprise.py y suppose un poignet qui tourne à vitesse régulière ; ici le roulis est LIBRE
(départs : toutes les avances du poignet x tous les angles L, B), la taille tenue, puis le chemin le plus lisse. -> brut/ouverture.npz"""
from pister import *
from chemin import voie, trier
from multiprocessing import Pool
H = lambda p: expm(p[3:6]) @ Rz(p[6])
def un(a):
    (c, w, m, o), Z_ = a; R = []; rapide.PTS[:] = []
    for z in Z_:
        try: q, e = affiner(z, c, w, o, prior=z, k=np.array([.03, .03, .5, .02, .02, .02, .01, .03]), flous=(4, 2), it=8); R.append((e + 2.0 * (q[2] - z[2]) ** 2, q))
        except np.linalg.LinAlgError: pass
    return R
if __name__ == "__main__":
    z = np.load(ICI + "/brut/chemin_inspection_70.npz"); r = np.load(ICI + "/brut/reprise.npz"); g = lambda z, n: z["p"][np.argmin(abs(z["n"] - n))]; a, b = g(z, 184), g(z, 253); Ha, Hb = H(a), H(b)
    ns = list(range(220, 254, 3)); I = images(IR, ns[0], ns[-1] - ns[0] + 1); f = np.load(S + IR + "_fond.npy"); A = []
    for n in ns:
        q = g(r, n) if n <= 241 else g(z, n); Z_ = []
        for u in (0, .25, .5, .75, 1):
            Ht = expm(u * logm(Hb @ Ha.T)) @ Ha
            for L in ((178, 165, 150, 135, 120, 105) if n < 244 else (120, 105)):
                for B in (172, 155, 140): Z_.append(np.r_[q[:2], 5.56, logm(Ht @ Rz(-L)), L, B])
        A.append((masques(I[n - ns[0]], f, None), Z_))
    with Pool(6) as pool: R = pool.map(un, A, 1)
    R = [trier(r, 12) for r in R]; K_ = voie(ns, R, .05); P = np.array([R[i][k][1] for i, k in enumerate(K_)]); E = np.array([R[i][k][0] for i, k in enumerate(K_)])
    # le manche tenu est caché par la main : sa direction va régulièrement de celle de reprise.py (232) à celle du suivi (253) ; la lame et le manche libre, bien visibles, ne bougent pas (l'écart passe dans L)
    ta, tb = H(g(r, 232))[:, 0], H(b)[:, 0]
    for i, n in enumerate(ns):
        if n >= 232: u = (n - 232) / 21; t = ta + (tb - ta) * u; d = expm(P[i][3:6]).T @ t; P[i][6] = np.degrees(np.arctan2(d[1], d[0]))
    np.savez(ICI + "/brut/ouverture.npz", n=np.array(ns), p=P, e=E)
    for n, p, e, r in zip(ns, P, E, R): h = H(p); print(n, "%.3f (%.3f) x%.0f y%.0f s%.2f n" % (e, r[0][0], *p[:3]), h[:, 2].round(2), "L%.0f B%.0f" % (p[6], p[7]), "tenu", h[:, 0].round(2))
    ecrire(S + "v8.jpg", planche([superposer(I[n - ns[0]], p)[200:720, 640:1200] for n, p in zip(ns, P)], 6, [str(n) for n in ns]))
