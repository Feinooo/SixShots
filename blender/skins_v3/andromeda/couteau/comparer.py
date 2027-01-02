# -*- coding: utf-8 -*-
"""ANDROMEDA v3 : NOTRE RENDU ET LA RÉFÉRENCE, au pixel. Lit _cache/photo.npy (vue « photo » de rendre_andromeda.py : même cadre que la référence, à l'échelle 1/2).
   python.exe -I -B comparer.py        mesures dans la console et dans _cache/ecarts.txt ; planches dans le dossier PRIVÉ (elles contiennent la photo)."""
import os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
from outils import *
import relever as R
import formes_andromeda as Fo
im = lire(R.PHOTO)[..., :3]
a = np.load(os.path.join(ICI, "_cache", "photo.npy")).astype(np.float32) / 255
n = a.shape[0]
N = [c * 2000 / n for c in contours(a[..., 3], 0.5) if len(c) > 200]
rgb = a[..., :3] * a[..., 3:] + 0.93 * (1 - a[..., 3:])
Y, X = np.mgrid[0:2000, 0:2000] + 0.5
G = prendre(rgb, X * n / 2000, Y * n / 2000)
long_ = float(np.hypot(1948.5 - 259.5, 278.5 - 1914.5))                            # de la pointe de l'ergot à la pointe de la lame
ref = {"lame, dos": R.vers_photo(Fo.Rl.DOS), "lame, tranchant": R.vers_photo(Fo.Rl.FIL + Fo.Rl.RICASSO), "garde": R.vers_photo(Fo.Rl.M_BEC), "creux des doigts": R.vers_photo(Fo.Rl.M_CREUX), "dos du manche": R.vers_photo(Fo.Rl.M_DOS),
       "anneau, dehors": R.vers_photo(Fo.Rl.A_ROND + Fo.Rl.A_ERGOT + Fo.Rl.A_PLAT + Fo.Rl.A_COTE), "anneau, trou": R.vers_photo(Fo.Rl.A_TROU)}
L = ["Écart entre le contour de NOTRE RENDU et celui de la référence (pixels de la photo ; longueur totale %.0f px)" % long_]
for k, P in ref.items():
    d = np.min([np.abs(Fo.distance(P, c)) for c in N], 0)
    L.append("  %-18s moyen %.1f px   plus grand %.1f px = %.2f %% de la longueur" % (k, d.mean(), d.max(), 100 * d.max() / long_))
# contre-épreuve sans le relevé : la photo seuillée, pixel par pixel
M = ((R.flou(im[..., 1], 1) < 0.66) | (R.flou(np.maximum(im[..., 0], im[..., 2]) - im[..., 1], 1) > 0.10))
m = prendre(a[..., 3:], X * n / 2000, Y * n / 2000)[..., 0] > 0.5
L.append("  surface commune / surface réunie : %.2f %%   (photo seule %.2f %%, rendu seul %.2f %%)" % (100 * (M & m).sum() / (M | m).sum(), 100 * (M & ~m).sum() / M.sum(), 100 * (m & ~M).sum() / M.sum()))
print("\n".join(L))
open(os.path.join(ICI, "_cache", "ecarts.txt"), "w", encoding="utf-8").write("\n".join(L) + "\n")
A = im.copy()
for c in N:
    trait(A, c, (0.1, 1, 0.2), 2.4, True)
q = lambda i: i.reshape(1000, 2, 1000, 2, 3).mean((1, 3))
ecrire(np.concatenate([q(im), q(G)], 1), R.SORTIE + "cote_a_cote.png")
ecrire(np.concatenate([q(A), q(0.5 * im + 0.5 * G)], 1), R.SORTIE + "superposition.png")
