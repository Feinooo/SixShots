"""Contrôle du relevé : le contour du couteau calculé, posé sur les images de la vidéo (images extraites hors du dépôt ; sortie hors du dépôt).
  bash ../py.sh releve/superposer.py <dossier des images> <sortie.jpg> <passage> <colonnes> <x> <y> <l> <h> <images ...>"""
import sys, json, os
import numpy as np, OpenImageIO as oiio
from resoudre import D, F; from modele import CONTOUR, TB, TM, TP, K, POINTS
def ligne(a, p, q, c):
    n = int(max(abs(np.subtract(q, p))) * 2) + 2; t = np.linspace(0, 1, n)[:, None]; X = np.round(np.array(p) + (np.array(q) - p) * t).astype(int); ok = (X[:, 0] >= 0) & (X[:, 1] >= 0) & (X[:, 0] < a.shape[1] - 1) & (X[:, 1] < a.shape[0] - 1); X = X[ok]; a[X[:, 1], X[:, 0]] = c
def proj(d, pts):
    d = np.array(d); R = np.c_[d[3:6], np.cross(d[6:9], d[3:6]), d[6:9]]; z = d[2]; X = np.array([(d[0] - 640) * z / F, (360 - d[1]) * z / F, -z]) + np.asarray(pts) @ R.T; return np.stack([640 + F * X[:, 0] / -X[:, 2], 360 - F * X[:, 1] / -X[:, 2]], 1), X
def epais(u): return np.where(u > .03, TB, np.where(u > -.03, 8, np.where(u > -.62, 9, TP))) / K
if __name__ == "__main__":
    src, out, nom, c, x, y, l, h = sys.argv[1:5] + [0] * 0 if False else (*sys.argv[1:4], *[int(v) for v in sys.argv[4:9]]); T = json.load(open(D + "/trajectoires.json"))[nom]; L = [int(v) for v in sys.argv[9:]]; r = -(-len(L) // c); S = np.zeros((r * (h + 4), c * (l + 4), 3), np.float32)
    for i, n in enumerate(L):
        a = oiio.ImageBuf("%s/%04d.jpg" % (src, n)).get_pixels(oiio.FLOAT)[..., :3].copy()
        if str(n) in T:
            for s, col in ((1, (1, .1, .1)), (-1, (1, .9, 0))):
                P, X = proj(T[str(n)], np.c_[CONTOUR, s * epais(CONTOUR[:, 0])])
                for j in range(len(P)):
                    k = (j + 1) % len(P)
                    if X[j, 2] < -.2 and X[k, 2] < -.2: ligne(a, P[j], P[k], col)
        Y, Z = (i // c) * (h + 4), (i % c) * (l + 4); q = a[max(0, y):y + h, max(0, x):x + l]; S[Y:Y + q.shape[0], Z:Z + q.shape[1]] = q
    oiio.ImageBuf(S).write(out)
