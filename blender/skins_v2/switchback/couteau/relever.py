# -*- coding: utf-8 -*-
"""
SWITCHBACK, étape 1 : relevé de la photo au pixel. Redresse la photo dans le repère du modèle (image : x = y du modèle, y = z du modèle, donc
pointe à gauche, tranchant en bas), masque par la couleur du fond, contours sous-pixel. Écrit dans le dossier PRIVÉ (jamais dans le dépôt).
  python.exe -I -B relever.py
"""
import os, sys, json
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
from outils import *
PRIVE = "C:/Users/User/Documents/SixShots_fichiers_prives/skins_v2/"
PHOTO, SORTIE = PRIVE + "reference/papillon_ref.png", PRIVE + "switchback_couteau/"
ECH = 1000                                          # pixels par unité dans l'image redressée
Y0, Y1, Z0, Z1 = -2.40, 0.56, -0.42, 0.42
# repères lus sur la photo (pixels de 2000 x 2000) : la pointe et les deux axes
K = 2000 / 1932
POINTE = np.array([373.0, 86.0]) * K
AXE1, AXE2 = np.array([893.0, 925.0]) * K, np.array([1050.5, 910.0]) * K
Y_PIVOT = -0.98
BOUT = (-2.30, -0.01578)


def similitude():
    """photo -> modèle : complexe u*p + v (sans miroir)"""
    a, b = complex(*POINTE), complex(*((AXE1 + AXE2) / 2))
    A, B = complex(*BOUT), complex(Y_PIVOT, 0)
    u = (B - A) / (b - a)
    return u, A - u * a


U, V = similitude()
vers_modele = lambda P: (lambda c: np.stack([c.real, c.imag], -1))(U * (P[..., 0] + 1j * P[..., 1]) + V)
vers_photo = lambda Q: (lambda c: np.stack([c.real, c.imag], -1))(((Q[..., 0] + 1j * Q[..., 1]) - V) / U)

if __name__ == "__main__":
    im = lire(PHOTO)[..., :3]
    print("photo", im.shape, "échelle", abs(U), "unité par px, rotation", np.degrees(np.angle(U)))
    W, H = int((Y1 - Y0) * ECH), int((Z1 - Z0) * ECH)
    X, Y = np.meshgrid((np.arange(W) + 0.5) / ECH + Y0, (np.arange(H) + 0.5) / ECH + Z0)
    P = vers_photo(np.stack([X, Y], -1))
    R = prendre(im, P[..., 0], P[..., 1])
    ecrire(R, SORTIE + "redressee.png")
    C = np.minimum(im[..., 0], im[..., 2]) - im[..., 1]           # violet du fond : fort ; couteau : ~0
    L = [c for c in contours(-C, -0.13) if len(c) > 60]
    for c in L:
        q = vers_modele(c)
        print(len(c), "centre", q.mean(0).round(4), "taille", np.ptp(q, 0).round(4))
    np.savez(SORTIE + "contours.npz", **{"c%d" % i: vers_modele(c) for i, c in enumerate(L)})
