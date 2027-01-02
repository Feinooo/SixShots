"""Inspection, images 818 à 848 (tout se rouvre vers la gauche) : le couteau pointe vers l'oeil, et l'autre sens de profondeur colle presque aussi bien SI on laisse la distance varier de 40 %.
Distance constante et main continue (large.py, taille libre) : c'est vers l'oeil. Ici : départs sur le manche tenu interpolé entre 818 et 848, lame à tous les angles ; puis le chemin le plus lisse. -> brut/passage.npz"""
from pister import *
from chemin import voie, trier
from multiprocessing import Pool
H = lambda p: expm(p[3:6]) @ Rz(p[6])
def un(a):
    (c, w, m, o), Z_ = a; R = []; rapide.PTS[:] = []
    for z in Z_:
        try: q, e = affiner(z, c, w, o, prior=z, k=np.array([.02, .02, .5, .05, .05, .05, .01, .03]), flous=(4, 2), it=8); R.append((e + 2.0 * (q[2] - z[2]) ** 2, q))
        except np.linalg.LinAlgError: pass
    return R
if __name__ == "__main__":
    z = np.load(ICI + "/brut/chemin_inspection_790.npz"); g = lambda n: z["p"][np.argmin(abs(z["n"] - n))]; a, b = g(818), g(848); Ha, Hb = H(a), H(b); print("manche tenu 818 -> 848 : %.0f degrés" % np.degrees(np.linalg.norm(logm(Hb @ Ha.T))), Ha[:, 2].round(2), Hb[:, 2].round(2), Ha[:, 0].round(2), Hb[:, 0].round(2))
    ns = list(range(818, 850, 2)); I = images(IR, 818, 31); f = np.load(S + IR + "_fond.npy"); A = []
    for n in ns:
        u = (n - 818) / 30; Ht = expm(u * logm(Hb @ Ha.T)) @ Ha; Z_ = []
        for L in range(0, 165, 12):
            for B in (150, 176): Z_.append(np.r_[a[:2] + (b[:2] - a[:2]) * u, a[2] + (b[2] - a[2]) * u, logm(Ht @ Rz(-L)), L, B])
        xy = g(n)[:2]; Z_ = [np.r_[xy, q[2:]] for q in Z_]
        A.append((masques(I[n - 818], f, None), Z_))
    with Pool(6) as pool: R = pool.map(un, A, 1)
    R = [trier(r, 10) for r in R]; R[0] = [(0, a)]; R[-1] = [(0, b)]; K_ = voie(ns, R, .05); P = np.array([R[i][k][1] for i, k in enumerate(K_)]); E = np.array([R[i][k][0] for i, k in enumerate(K_)]); np.savez(ICI + "/brut/passage.npz", n=np.array(ns), p=P, e=E)
    for n, p, e, r in zip(ns, P, E, R): h = H(p); print(n, "%.3f (%.3f) s%.2f n" % (e, r[0][0], p[2]), h[:, 2].round(2), "lame", expm(p[3:6])[:, 0].round(2), "L%.0f B%.0f" % (p[6], p[7]), "tenu", h[:, 0].round(2))
    ecrire(S + "v7.jpg", planche([superposer(I[n - 818], p)[200:720, 500:1160] for n, p in zip(ns, P)], 8, [str(n) for n in ns]))
