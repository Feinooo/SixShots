"""Suit un extrait image par image. pister.py <tâche> : tâches en bas. Écrit releve/brut/<tâche>.npz (poses) et des planches de contrôle (dossier de travail)."""
import rapide
from suivi import *
import time
S = "C:/Users/User/AppData/Local/Temp/claude/s/362246802065/scratchpad/v/"
os.makedirs(ICI + "/brut", exist_ok=True)
K0 = np.array([.05, .05, .4, .05, .05, .05, .05, .05])           # raideur vers la pose attendue : la taille bouge lentement
DEPARTS = [np.array(x, float) for x in ((0, 0, 0, 0, 0), (25, 0, 0, 0, 0), (-25, 0, 0, 0, 0), (0, 0, 0, 0, 25), (0, 0, 0, 0, -25), (0, 0, 0, 25, 0), (0, 0, 0, -25, 0), (0, 20, 0, 0, 0), (0, -20, 0, 0, 0), (0, 0, 12, 0, 0), (0, 0, -12, 0, 0))]
def suivre(nom, clip, indices, p, gauche=None, k=K0, flous=(3, 1), it=6, ecrit=True, elan=.8, verr=None, seuil=.22):
    fond = np.load(S + clip + "_fond.npy"); lo, hi = min(indices), max(indices); I = images(clip, lo, hi - lo + 1); P, E = [], []; prec = None
    for j, n in enumerate(indices):
        c, w, m, o = masques(I[n - lo], fond, gauche(n) if callable(gauche) else gauche); pr = p if prec is None else suite(prec, p, elan * (indices[j] - indices[j - 1]) / max(1, abs(indices[j - 1] - indices[j - 2])) * np.sign(1))
        q, e = affiner(pr, c, w, o, prior=pr, k=k, flous=(5, 2, 1) if j == 0 else flous, it=it, libre=verr)
        if e > seuil:                                            # perdu ? on essaie d'autres départs : basculé autour de la lame, penché, manches plus ou moins ouverts
            for d in DEPARTS:
                for base in (pr, p):
                    z = base.copy(); R = expm(z[3:6]); z[3:6] = logm(R @ expm(np.radians(d[:3]))); z[6:] = np.clip(z[6:] + d[3:], 0, 180); q2, e2 = affiner(z, c, w, o, prior=pr, k=k * .5, flous=(3, 1), it=5, libre=verr)
                    if e2 < e - .01: q, e = q2, e2
                if e < seuil * .8: break
        prec, p = p, q; P.append(q); E.append(e)
    P, E = np.array(P), np.array(E); ordre = np.argsort(indices); idx = np.array(indices)[ordre]; P, E = P[ordre], E[ordre]
    if ecrit: np.savez(ICI + "/brut/%s.npz" % nom, n=idx, p=P, e=E)
    print(nom, " ".join("%d:%.2f" % x for x in zip(idx, E))); return idx, P, E
def controle(nom, clip, pas=1, col=6, cadre=(400, 0, 1280, 720), red=2, n0=None, n1=None):
    z = np.load(ICI + "/brut/%s.npz" % nom); n, P, E = z["n"], z["p"], z["e"]; k = [i for i in range(len(n)) if (n0 is None or n[i] >= n0) and (n1 is None or n[i] <= n1)][::pas]
    I = images(clip, n[k[0]], n[k[-1]] - n[k[0]] + 1); x0, y0, x1, y1 = cadre
    a = [superposer(I[n[i] - n[k[0]]], P[i])[y0:y1, x0:x1][::red, ::red] for i in k]; ecrire(S + nom + ".jpg", planche(a, col, ["%d" % n[i] + "  L%.0f B%.0f" % (P[i, 6], P[i, 7]) for i in k]))
def retourne(p): q = p.copy(); return q
REPOS = init(815, 552, 250, cap(155, 180), 0, 0); POSE = init(*K.MIL, 282, cap(50), 8, 27)
REPOS = init(822, 556, 285, cap(154, 180), 0, 0); POSE = init(*K.MIL, 282, cap(50), 8, 27); G = (592, 530)
def de(nom, n): z = np.load(ICI + "/brut/%s.npz" % nom); return z["p"][np.argmin(abs(z["n"] - n))]
IR = "papillon_inspection_ralenti"; SR = "papillon_sortie_ralenti"; CO = "papillon_coups"
if __name__ == "__main__":
    t = time.time(); a = sys.argv[1]
    if a == "i1": suivre("i1", IR, list(range(60, 150, 2)), REPOS, lambda n: G if n < 128 else None); controle("i1", IR, 2)
    if a == "i1b": suivre("i1b", IR, list(range(302, 100, -2)), de("i2", 302), lambda n: G if n < 128 else None); controle("i1b", IR, 2)
    if a == "i2": suivre("i2", IR, list(range(452, 290, -2)), POSE); controle("i2", IR, 4)
    if a == "i3": suivre("i3", IR, list(range(614, 760, 2)), POSE); controle("i3", IR, 4)
    if a == "i4": suivre("i4", IR, list(range(746, 900, 2)), de("i3", 746)); controle("i4", IR, 2)
    if a == "i5": suivre("i5", IR, list(range(1048, 850, -3)), REPOS, lambda n: G if n > 930 else None); controle("i5", IR, 2)
    if a == "s1": suivre("s1", SR, list(range(440, 90, -3)), REPOS, lambda n: G if n > 195 else None); controle("s1", SR, 3)
    if a == "c1": suivre("c1", CO, list(range(12, 76, 1)), REPOS, lambda n: G if n < 31 else None); controle("c1", CO, 2)
    print("%.0f s" % (time.time() - t))
