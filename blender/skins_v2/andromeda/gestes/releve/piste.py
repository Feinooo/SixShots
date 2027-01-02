"""Relevé du karambit ANDROMEDA, étape 3 : suit le couteau d'une image à l'autre à partir d'images « ancres » (pose trouvée à la main).
  python -B piste.py <dossier de travail> <clip> <ancre> <debut> <fin> [nom] : écrit <dossier>/piste_<clip>_<nom>.npz (n, p, R, c)
Une ancre = une ligne de ancres.json : { "clip:image": [x, y, echelle px (anneau -> pointe), e1 (3), e2 (3)] }, axes caméra (x droite, y haut, z vers l'oeil)."""
import sys, os, json, math, time
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from suivi import *
def base(e1, e2):
    a = np.array(e1, float); a /= np.linalg.norm(a); b = np.array(e2, float); b -= a * (a @ b); b /= np.linalg.norm(b); return np.stack([a, b, np.cross(a, b)], 1)
def ancre(cle):
    """etalon.json (les quatre images pointées) ou ancres.json"""
    E = json.load(open(os.path.join(ICI, "etalon.json")))["poses"]; n = {"inspection:120": "i120", "inspection:1": "i1", "coup1:15": "c1_15", "inspection:60": "i60", "sortie:72": "i1", "coup1:8": "i1", "coup1:78": "i1", "coup2:7": "i1", "coup2:99": "i1", "inspection:291": "i1"}.get(cle)
    if n: t, R = np.array(E[n]["t"]), np.array(E[n]["R"]); q = projette(np.eye(3), t, np.zeros((1, 3)))[0]; return np.r_[q, math.log(-t[2]), 0, 0, 0], R
    x, y, L, e1, e2 = json.load(open(os.path.join(ICI, "ancres.json"), encoding="utf-8"))[cle]; return np.r_[x, y, math.log(F / L), 0, 0, 0], base(e1, e2)
def miroir(R, p):
    """l'autre pose d'un objet plat qui a (presque) la même silhouette : symétrie par rapport au plan perpendiculaire au regard"""
    d = lieu(p); d = d / np.linalg.norm(d); S = np.eye(3) - 2 * np.outer(d, d); M = S @ R; M[:, 2] *= -1; return M
def suivre(M, n0, p, R, n1, lache=1.0, verbeux=True, xmin=0, pas=1):
    """de l'image n0 (pose p, R donnée) à n1 ; rend { n : (p, R, coût) }. Recherche à gros grain puis retouche fine ; la rotation attendue (élan) retient"""
    s = pas if n1 >= n0 else -pas; out = {}; av = None
    for n in range(n0, n1 + (1 if s > 0 else -1), s):
        gros, fin = Image(M[n - 1], xmin=xmin, r=4), Image(M[n - 1], xmin=xmin)
        if fin.nK < 25:
            if av: p = np.r_[p[:3] + av[0], 0, 0, 0]; R = rot(av[1] * 0.9) @ R; av = (av[0] * .9, av[1] * .9)
            out[n] = (p[:3].copy(), R.copy(), -1.0); continue
        q, Ra = (p, R) if av is None else (np.r_[p[:3] + av[0], 0, 0, 0], rot(av[1]) @ R); za = q[2]; C = []
        for k, (x, X) in enumerate([(q, Ra)] + ([(np.r_[p[:3] + av[0] * .5, 0, 0, 0], rot(av[1] * 0.5) @ R)] if av else [])):
            x, X, c = caler(gros, x, X, 2, (Ra, 60 * lache), 90); C.append((c + 2500 * max(0, abs(x[2] - za) - 0.05) ** 1.5, x, X))
        c, x, X = min(C, key=lambda k: k[0]); x, X, c = caler(fin, x, X, 1, (Ra, 60 * lache), 60)
        if n != n0: d = (x[:3] - p[:3], rotvec(X @ R.T)); av = d if av is None else (0.35 * av[0] + 0.65 * d[0], 0.3 * av[1] + 0.7 * d[1])
        p, R = np.r_[x[:3], 0, 0, 0], X; out[n] = (p[:3].copy(), R.copy(), float(c))
        if verbeux: print(n, "coût %.0f" % c, "nK", fin.nK, "x %.0f y %.0f z %.2f" % (p[0], p[1], math.exp(p[2])), "e1", np.round(R[:, 0], 2), "e3", np.round(R[:, 2], 2), flush=True)
    return out
def sauver(chemin, o):
    n = sorted(o); np.savez(chemin, n=np.array(n), p=np.array([o[k][0] for k in n]), R=np.array([o[k][1] for k in n]), c=np.array([o[k][2] for k in n]))
if __name__ == "__main__":
    W, clip, a, d, f = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); nom = sys.argv[6] if len(sys.argv) > 6 else "%d" % a
    M = np.load("%s/masques_%s.npz" % (W, clip))["m"]; p, R = ancre("%s:%d" % (clip, a)); xm = 640 if clip != 'coup1' or a > 30 or a < 9 else 0; im = Image(M[a - 1], xmin=xm)
    p, R, c = caler(im, p, R, 4); print("ancre", a, "coût %.0f" % c, p[:3], "e1", R[:, 0], "e2", R[:, 1]); o = {}
    if f > a: o.update(suivre(M, a, p, R, f, xmin=xm))
    if d < a: o.update(suivre(M, a, p, R, d, xmin=xm))
    if d == f: o[a] = (p[:3], R, c)
    sauver("%s/piste_%s_%s.npz" % (W, clip, nom), o)
