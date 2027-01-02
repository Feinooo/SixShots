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
        j = int(np.abs(self.t - t).argmin()); g = [abs(self.t[j] - self.t[k]) for k in (j - 1, j + 1) if 0 <= k < len(self.t)]; s = max(s, min(g) * .6)      # (au bord d'un trou, seulement les images de ce côté-là)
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
OUVERT = (-4.0, 8.0)                                             # les angles L, B qui collent au couteau ouvert de la vidéo (chemin.py) ; dans le jeu : 0, 0
def relire(nom, n0, n1, sauf=()):
    """les pistes de chemin.py, angles ramenés à ceux du jeu : 0 = ouvert, 180 = fermé"""
    S = lire(nom, n0, n1, sauf)
    for _, p, _ in S: p[6], p[7] = (p[6] - OUVERT[0]) / (180 - OUVERT[0]) * 180, (p[7] - OUVERT[1]) / (180 - OUVERT[1]) * 180
    return S
M_ = np.diag([1, 1, -1.])
def remettre(S, n0, n1):
    """les poses encore dans le mauvais sens de profondeur (voir miroir.py) : la même silhouette, l'autre sens"""
    for n, p, _ in S:
        R = expm(p[3:6])
        if n0 <= n <= n1 and R[1, 2] > .1: p[3:6] = logm(M_ @ R @ M_)
    return S
def reprise():
    """images cachées par la main (reprise.py : lame supposée à 178) : c'est le MANCHE TENU qui est juste ; la lame est remise à son vrai angle par rapport à lui"""
    S = lire("reprise", 187, 232)
    for n, p, _ in S: L = np.interp(n, [187, 200, 228, 232], [145, 180, 180, 157]); p[3:6] = logm(expm(p[3:6]) @ Rz(p[6] - L)); p[6] = L
    return S
def piste(nom):
    if nom == "sortie":
        return Piste(relire("chemin_sortie", 101, 436, [(172, 174)]), lambda n: (n - SORTIE_0) / CADENCE, LB=[(0, 101, 186, 180, 180), (1, 101, 132, 180, 174), (0, 239, 436, 0, 0), (1, 239, 436, 0, 0)])
    if nom == "inspection":
        S = relire("chemin_inspection_70", 78, 452, [(185, 252)]) + reprise() + relire("ouverture", 235, 250) + relire("chemin_inspection_600", 614, 788) + remettre(relire("chemin_inspection_790", 790, 1042, [(819, 847)]), 848, 855) + relire("passage", 820, 846)
        return Piste(S, t_inspection, LB=[(0, 78, 130, 0, 5), (1, 78, 104, 0, 0), (1, 105, 116, 0, 9), (0, 850, 1042, 0, 0),
            (0, 187, 200, 145, 180), (0, 200, 228, 180, 180), (0, 228, 232, 180, 157), (1, 187, 216, 160, 164), (1, 216, 224, 164, 178), (1, 225, 232, 177, 156),   # fermé dans la main : le manche libre s'arrête contre les doigts, puis se plaque
            (1, 858, 860, 130, 112), (1, 860, 862, 112, 82), (1, 862, 864, 82, 52), (1, 864, 866, 52, 22), (1, 866, 870, 22, 0), (1, 870, 1042, 0, 0)])   # 858 à 870 : relevé à l'œil (le manche passe sous l'image)
    if nom in ("coup1", "coup2"): n0 = dict(coup1=COUP1_0, coup2=COUP2_0)[nom]; return Piste(relire("chemin_" + nom, 0, 999, [(180, 180)]), lambda n: (n - n0) / CADENCE, LB=[(0, 0, 999, 0, 0), (1, 0, 999, 0, 0)])
def tableau(nom):
    q = piste(nom); L = ["t (s);image;pivots x (% largeur);pivots y (% hauteur);lame : angle a l'ecran (deg);lame : vers l'oeil (deg);face (+1 = tranchant a gauche pointe en haut);longueur apparente (% hauteur);L lame-manche tenu (deg);B manche libre-lame (deg);erreur silhouette"]
    for i, (n, t) in enumerate(zip(q.n, q.t)):
        x, y, s, R, l, b = q.pose(t); d = R[:, 0]; L.append("%.4f;%d;%.1f;%.1f;%.0f;%.0f;%+.2f;%.1f;%.0f;%.0f;%.2f" % (t, n, x / 12.8, y / 7.2, np.degrees(np.arctan2(d[1], d[0])), np.degrees(np.arcsin(np.clip(d[2], -1, 1))), R[2, 2], np.hypot(d[0], d[1]) * np.exp(s) / 7.2, l, b, (1 / np.sqrt(q.w[i]) - .08)))
    open(ICI + "/%s.csv" % nom, "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print(nom, len(q.n), "images, %.3f s" % q.t[-1])
if __name__ == "__main__":
    for nom in sys.argv[1:] or ("sortie", "inspection", "coup1", "coup2"): tableau(nom)
