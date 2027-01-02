"""Relevé, étape 4 : la main droite dans l'image (centre du gant, direction de l'avant-bras), image par image, depuis les masques.
  python -B main_suivi.py <dossier de travail> : écrit <dossier>/main_<clip>.npz (c : centre du gant px, a : centre de la peau px, n : nombre de pixels)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from masques import CLIPS, erode
W = sys.argv[1]
for clip in CLIPS:
    M = np.load("%s/masques_%s.npz" % (W, clip))["m"]; C, A, N = [], [], []
    for i, m in enumerate(M):
        k = m[::2, ::2].copy(); x0 = 300 if not (clip == "coup1" and 8 <= i < 30) else 0; k[:, :x0] = 0
        g = erode(k == 2, 1); p = erode(k == 3, 2); ys, xs = np.nonzero(g); 
        if len(ys) < 60: C.append([np.nan] * 2); A.append([np.nan] * 2); N.append(0); continue
        c = np.array([np.median(xs), np.median(ys)]); d = np.hypot(xs - c[0], ys - c[1]); o = d < 110; c = np.array([xs[o].mean(), ys[o].mean()])
        yp, xp = np.nonzero(p); far = (yp > c[1] - 10) if len(yp) else np.zeros(0, bool); far &= np.hypot(xp - c[0], yp - c[1]) > 35
        A.append([xp[far].mean() * 2, yp[far].mean() * 2] if far.sum() > 40 else [np.nan] * 2); C.append(list(c * 2)); N.append(int(o.sum()))
    np.savez("%s/main_%s.npz" % (W, clip), c=np.array(C), a=np.array(A), n=np.array(N)); print(clip, np.round(np.array(C)[::8]).tolist())
