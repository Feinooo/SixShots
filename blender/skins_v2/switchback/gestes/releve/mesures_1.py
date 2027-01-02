"""PREMIÈRE version des pistes (avant le choix du sens de profondeur) : ne sert plus qu'à miroir.py, graines.py et chemin.py, qui en partent. La version juste est mesures.py."""
"""Rassemble les suivis (brut/*.npz) en une piste continue par geste, lissée, et écrit les tableaux releve/<geste>.csv.
Piste : t (secondes vraies depuis le début du geste), place des pivots à l'écran, taille, orientation de la lame, L (lame / manche tenu) et B (manche libre / lame).
mesures.py : écrit les tableaux. Dans un autre script : piste("inspection").pose(t) -> (x px, y px, ln(px par unité), rotation lame -> caméra, L, B)"""
import os, sys
import numpy as np
from suivi import expm, logm, Rz
ICI = os.path.dirname(os.path.abspath(__file__)); CADENCE = 400.0       # images du ralenti par seconde vraie (ralenti 0,15 fois)
def lire(nom, n0, n1, sauf=()): z = np.load(ICI + "/brut/%s.npz" % nom); return [(float(n), p.copy(), float(e)) for n, p, e in zip(z["n"], z["p"], z["e"]) if n0 <= n <= n1 and not any(a <= n <= b for a, b in sauf)]
class Piste:
    def __init__(self, S, t, sig=.0065, sig_lb=.0065, LB=None):
        """S : [(n, p, e)], t : fonction image -> secondes ; LB : {n: (L, B)} imposés là où le manche est caché (poing fermé)"""
        S = sorted(S, key=lambda x: x[0]); self.n = np.array([x[0] for x in S]); self.t = np.array([t(x) for x in self.n]); P = np.array([x[1] for x in S]); self.P = P; self.sig, self.sl = sig, sig_lb
        self.w = 1 / (np.array([x[2] for x in S]) + .08) ** 2; self.R = np.array([expm(p[3:6]) for p in P]); self.LB = P[:, 6:8].copy()
        for j, n0, n1, v0, v1 in LB or ():                        # (pièce 0 = L, 1 = B ; de l'image n0 à n1 ; de v0 à v1)
            k = (self.n >= n0) & (self.n <= n1); self.LB[k, j] = np.interp(self.n[k], [n0, n1], [v0, v1])
        self.LB = np.clip(self.LB, 0, 180); self.duree = self.t[-1]
    def _poids(self, t, s):
        i = np.searchsorted(self.t, t); trou = self.t[min(i, len(self.t) - 1)] - self.t[max(i - 1, 0)]; s = max(s, trou * .6)
        d = (self.t - t) / s; return self.w * np.exp(-.5 * d * d)
    def _val(self, t, V, s):                                     # droite locale (moindres carrés pondérés) : ni retard ni sommet écrasé
        w = self._poids(t, s); d = self.t - t; a, b, c = w.sum(), (w * d).sum(), (w * d * d).sum(); D = a * c - b * b
        m0 = (w[:, None] * V).sum(0); m1 = (w[:, None] * d[:, None] * V).sum(0); return (c * m0 - b * m1) / D if D > 1e-9 * a * c and a * c > 0 else m0 / a
    def pose(self, t):
        t = float(np.clip(t, self.t[0], self.t[-1])); i = int(np.clip(np.searchsorted(self.t, t), 1, len(self.t) - 1)); ta, tb = self.t[i - 1], self.t[i]
        if tb - ta > .06 and ta < t < tb:                          # arrêt (ou main hors de l'image) : de l'une à l'autre des deux poses qui l'entourent
            a, b = self.pose(ta), self.pose(tb); u = (t - ta) / (tb - ta); u = u * u * (3 - 2 * u); return (*[p + (q - p) * u for p, q in zip(a[:3], b[:3])], expm(u * logm(b[3] @ a[3].T)) @ a[3], a[4] + (b[4] - a[4]) * u, a[5] + (b[5] - a[5]) * u)
        v = self._val(t, self.P[:, :3], self.sig); lb = self._val(t, self.LB, self.sl)
        R0 = self.R[np.abs(self.t - t).argmin()]; k = np.abs(self.t - t) < .12; k = k if k.sum() > 1 else np.abs(self.t - t) <= np.sort(np.abs(self.t - t))[1] + 1e-9; X = np.zeros((len(self.t), 3)); X[k] = [logm(R @ R0.T) for R in self.R[k]]; w = self.w.copy(); self.w = np.where(k, self.w, 0); r = self._val(t, X, self.sig); self.w = w
        return v[0], v[1], v[2], expm(r) @ R0, float(np.clip(lb[0], 0, 180)), float(np.clip(lb[1], 0, 180))
# ---- les temps de la vidéo
SORTIE_0, COUP1_0, COUP2_0 = 91, 31, 364
def t_inspection(n):
    """78 -> 452 : ralenti ; 452 -> 614 : arrêt (image 73 -> 175 de l'extrait à vitesse réelle, soit 1,70 s) ; 614 -> 1045 : ralenti"""
    if n <= 452: return (n - 78) / CADENCE
    a = (452 - 78) / CADENCE; b = a + (175 - 73) / 60
    if n < 614: return a + (n - 452) / (614 - 452) * (b - a)
    return b + (n - 614) / CADENCE
def piste(nom):
    if nom == "sortie":
        S = lire("s1", 101, 175) + lire("s3", 176, 238) + lire("s1", 239, 259) + lire("s4", 260, 436)
        return Piste(S, lambda n: (n - SORTIE_0) / CADENCE, LB=[(0, 101, 176, 180, 180), (1, 101, 132, 180, 174), (0, 239, 436, 0, 0), (1, 239, 436, 0, 0)])
    if nom == "inspection":
        S = lire("i1", 78, 141) + lire("j1", 142, 222, [(156, 161)]) + lire("j2", 223, 301, [(236, 242)]) + lire("i2", 302, 452) + lire("i3", 614, 745) + lire("i4", 746, 871) + lire("i5", 874, 1042)
        return Piste(S, t_inspection, LB=[(0, 78, 130, 0, 5), (1, 78, 104, 0, 0), (1, 105, 116, 0, 9), (0, 846, 1042, 0, 0),
            (1, 858, 860, 130, 112), (1, 860, 862, 112, 82), (1, 862, 864, 82, 52), (1, 864, 866, 52, 22), (1, 866, 870, 22, 0), (1, 870, 1042, 0, 0)])   # 858 à 870 : relevé à l'œil (le manche passe sous l'image)
    if nom == "coup1": return Piste(lire("c1", 32, 66) + lire("r1", 180, 336), lambda n: (n - COUP1_0) / CADENCE)
    if nom == "coup2": return Piste(lire("c2", 365, 504) + lire("r2", 601, 617), lambda n: (n - COUP2_0) / CADENCE)
def tableau(nom):
    q = piste(nom); L = ["t (s);image;pivots x (% largeur);pivots y (% hauteur);lame : angle a l'ecran (deg);lame : vers l'oeil (deg);face (+1 = tranchant a gauche pointe en haut);longueur apparente (% hauteur);L lame-manche tenu (deg);B manche libre-lame (deg);erreur silhouette"]
    for i, (n, t) in enumerate(zip(q.n, q.t)):
        x, y, s, R, l, b = q.pose(t); d = R[:, 0]; L.append("%.4f;%d;%.1f;%.1f;%.0f;%.0f;%+.2f;%.1f;%.0f;%.0f;%.2f" % (t, n, x / 12.8, y / 7.2, np.degrees(np.arctan2(d[1], d[0])), np.degrees(np.arcsin(np.clip(d[2], -1, 1))), R[2, 2], np.hypot(d[0], d[1]) * np.exp(s) / 7.2, l, b, (1 / np.sqrt(q.w[i]) - .08)))
    open(ICI + "/%s.csv" % nom, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print(nom, len(q.n), "images, %.3f s" % q.t[-1])
if __name__ == "__main__":
    for nom in sys.argv[1:] or ("sortie", "inspection", "coup1", "coup2"): tableau(nom)
