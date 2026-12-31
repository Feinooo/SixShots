# -*- coding: utf-8 -*-
"""
SIX SHOTS, les 12 couleurs à 10 Robux des couteaux : ce que les trois scripts de peinture partagent (numpy + OpenImageIO).

Principe : chaque <Couteau>/peindre.py est la copie du script de peinture du modèle d'origine (même atlas, même dessin, même relief, même
usure), où toutes les teintes viennent d'une palette P. La palette « base » redonne la carte d'origine (contrôle : `verif`).
On peint en 2048, on livre en 1024 (moyenne de 2 x 2, en lumière). La carte normale, et sauf mention la carte métal, la rugosité et la
carte émissive, sont celles du modèle d'origine : rien à renvoyer.
"""
import os
import numpy as np
RES = 2048
RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
COUTEAUX = os.path.join(RACINE, "blender", "couteaux")


def rgb(*c):
    return np.array(c, np.float32) / 255


def doux(x, a, b):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def s2l(c):
    return np.where(c <= 0.04045, c / 12.92, ((np.maximum(c, 0) + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def moitie(a, couleur):
    """2048 -> 1024"""
    a = s2l(a.astype(np.float64)) if couleur else a.astype(np.float64)
    a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
    return l2s(a) if couleur else a


def ecrire(a, f):
    """a : ligne 0 = bas ; PNG RVB sans alpha"""
    import OpenImageIO as oiio
    os.makedirs(os.path.dirname(f), exist_ok=True)
    a = np.clip(a, 0, 1).astype(np.float32)
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, 2)
    a = np.ascontiguousarray(a[::-1])
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    if not b.write(f):
        raise RuntimeError(b.geterror())


def lire(f):
    """-> ligne 0 = bas, 3 canaux"""
    import OpenImageIO as oiio
    return oiio.ImageBuf(f).get_pixels(oiio.FLOAT)[::-1, :, :3].astype(np.float32)


def pieges(K, M, seuil=0.80):
    """métal sombre = noir pur dans Roblox : un vrai métal garde au moins 86 sur son canal le plus fort"""
    k = K.max(-1)
    s = (M > seuil) & (k < 86 / 255)
    K[s] *= (86 / 255 / np.maximum(k[s], 1e-3))[:, None]
    return K


def livrer(dossier, ident, K, M=None, R=None):
    ecrire(moitie(K, True), os.path.join(dossier, ident + "_Couleur.png"))
    if M is not None:
        ecrire(moitie(M, False), os.path.join(dossier, ident + "_Metal.png"))
    if R is not None:
        ecrire(moitie(R, False), os.path.join(dossier, ident + "_Rugosite.png"))


def comparer(nom, a, f):
    b = lire(f)
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, 2)
    d = np.abs(np.round(np.clip(a, 0, 1) * 255) - np.round(b * 255))
    print("  VERIF %-9s écart max %d, moyen %.4f" % (nom, d.max(), d.mean()))
