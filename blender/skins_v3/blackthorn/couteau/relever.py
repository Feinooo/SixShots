# -*- coding: utf-8 -*-
"""
BLACKTHORN, étape 1 : relevé de la photo au pixel. Redresse la photo dans le repère de dessin (image : x = y du modèle, y = z du modèle : pointe à
gauche, tranchant en bas), contour sous-pixel d'après la transparence. Écrit dans le dossier PRIVÉ (jamais dans le dépôt).
  python.exe -I -B relever.py
"""
import os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
from outils import *
PRIVE = "C:/Users/User/Documents/SixShots_fichiers_prives/skins_v3/"
PHOTO, SORTIE = PRIVE + "reference/bowie.png", PRIVE + "blackthorn_couteau/"
ECH = 700                                           # pixels par stud dans l'image redressée
Y0, Y1, Z0, Z1 = -2.36, 0.60, -0.36, 0.46
# repères lus sur la photo (512 x 384) : la pointe, et le milieu de la prise (entre les deux boulons, aux trois quarts)
POINTE = complex(41.9, 20.2)
PRISE = complex(402.0, 268.0)
BOUT = complex(-2.30, -0.01578)                     # Marqueur_Bout du Classic
U = -BOUT / (PRISE - POINTE)
V = -U * PRISE
cx = lambda P: P[..., 0] + 1j * P[..., 1]
xy = lambda c: np.stack([c.real, c.imag], -1)
vers_modele = lambda P: xy(U * cx(np.asarray(P, float)) + V)
vers_photo = lambda Q: xy((cx(np.asarray(Q, float)) - V) / U)


def redresser(im, e=ECH, y0=Y0, y1=Y1, z0=Z0, z1=Z1):
    W, H = int(round((y1 - y0) * e)), int(round((z1 - z0) * e))
    X, Y = np.meshgrid((np.arange(W) + 0.5) / e + y0, (np.arange(H) + 0.5) / e + z0)
    P = vers_photo(np.stack([X, Y], -1))
    return prendre(im, P[..., 0], P[..., 1])


def grille(A, e, y0, z0, pas=0.1, c=(0.2, 0.55, 1.0)):
    H, W = A.shape[:2]
    for k in range(int(np.ceil(y0 / pas)), int((y0 + W / e) / pas) + 1):
        x = (k * pas - y0) * e
        trait(A, [(x, 0), (x, H)], (1, 0.3, 0.2) if k % 5 == 0 else c, 0.6)
    for k in range(int(np.ceil(z0 / pas)), int((z0 + H / e) / pas) + 1):
        y = (k * pas - z0) * e
        trait(A, [(0, y), (W, y)], (1, 0.3, 0.2) if k == 0 else c, 0.6)


def photo():
    im = lire(PHOTO)
    a = im[..., 3:] if im.shape[2] == 4 else np.ones(im.shape[:2] + (1,), np.float32)
    return im[..., :3], a[..., 0]


if __name__ == "__main__":
    im, a = photo()
    print("photo", im.shape, "échelle %.6f stud par px, rotation %.2f°" % (abs(U), np.degrees(np.angle(U))), "alpha", a.min(), a.max())
    f = im * a[..., None] + 0.5 * (1 - a[..., None])
    R = redresser(f)
    ecrire(R, SORTIE + "redressee.png")
    L = [c for c in contours(a, 0.5) if len(c) > 30]
    for c in L:
        q = vers_modele(c)
        print(len(c), "de", q.min(0).round(4), "à", q.max(0).round(4))
    np.savez(SORTIE + "contours.npz", **{"c%d" % i: vers_modele(c) for i, c in enumerate(L)})
    for nom, (y0, y1, z0, z1, e) in dict(r_pointe=(-2.34, -1.55, -0.16, 0.26, 2000), r_dents=(-1.80, -0.95, -0.20, 0.26, 1900), r_talon=(-1.10, -0.45, -0.28, 0.34, 2000),
                                          r_manche=(-0.75, 0.20, -0.25, 0.30, 1700), r_pommeau=(0.05, 0.56, -0.22, 0.36, 2000)).items():
        A = redresser(f, e, y0, y1, z0, z1)
        for c in L:
            trait(A, (vers_modele(c) - [y0, z0]) * e, (1, 0.9, 0), 1.0, True)
        grille(A, e, y0, z0, 0.05)
        ecrire(A, SORTIE + nom + ".png")
