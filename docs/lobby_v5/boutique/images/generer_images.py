# -*- coding: utf-8 -*-
"""
SIX SHOTS - LOBBY v5 - agent BOUTIQUE : images faites maison du menu SHOP (2026-12-13).
Aucune image d'un autre jeu : tout est dessiné ici, formes géométriques (champs de distance + suréchantillonnage).
Lancer avec n'importe quel Python 3 qui a numpy (ex. le Python de Blender, en mode isolé) :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I generer_images.py <dossier de sortie>
Sorties (PNG RGBA) :
  robux.png      128 x 128  icône de prix (hexagone + carré), BLANCHE : teintée par ImageColor3
  trefle.png     256 x 256  trèfle à 4 feuilles (la LUCK), en couleurs, contour encre
  halo.png       256 x 256  lueur ronde douce, BLANCHE (halos de rareté, teintés)
  rayons.png     512 x 512  12 rayons doux, BLANCS (derrière les offres vedettes, teintés)
  etincelle.png  128 x 128  étoile à 4 branches + lueur, BLANCHE (scintillements, teintée)
"""
import os
import sys
import struct
import zlib

import numpy as np

SS = 4  # suréchantillonnage (anticrénelage)


def ecrire_png(chemin, rgba):
    """rgba : tableau HxWx4 float 0..1 (couleurs NON prémultipliées)."""
    h, w, _ = rgba.shape
    octets = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    brut = b"".join(b"\x00" + octets[y].tobytes() for y in range(h))

    def bloc(type_, donnees):
        c = struct.pack(">I", len(donnees)) + type_ + donnees
        return c + struct.pack(">I", zlib.crc32(type_ + donnees) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    png += bloc(b"IDAT", zlib.compress(brut, 9))
    png += bloc(b"IEND", b"")
    with open(chemin, "wb") as f:
        f.write(png)


def grille(n):
    """coordonnées -1..1 (y vers le HAUT), suréchantillonnées."""
    m = n * SS
    v = (np.arange(m) + 0.5) / m * 2 - 1
    x, y = np.meshgrid(v, -v)
    return x, y


def reduire(a, n):
    """moyenne des blocs SS x SS (anticrénelage) ; a : (n*SS, n*SS[, c])."""
    if a.ndim == 2:
        return a.reshape(n, SS, n, SS).mean(axis=(1, 3))
    return a.reshape(n, SS, n, SS, a.shape[2]).mean(axis=(1, 3))


def couverture(d, px):
    """distance signée (négative dedans) -> couverture 0..1, bord doux de ~1 px."""
    return np.clip(0.5 - d / px, 0, 1)


def composer(fond, couleur, alpha):
    """« over » : fond (rgb, a) + calque (rgb constant ou tableau, alpha)."""
    rgb, a = fond
    c = np.asarray(couleur, dtype=float)
    if c.ndim == 1:
        c = np.broadcast_to(c, rgb.shape)
    a_out = alpha + a * (1 - alpha)
    num = c * alpha[..., None] + rgb * (a * (1 - alpha))[..., None]
    rgb_out = np.where(a_out[..., None] > 1e-6, num / np.maximum(a_out, 1e-6)[..., None], 0)
    return rgb_out, a_out


def vide(n):
    m = n * SS
    return np.zeros((m, m, 3)), np.zeros((m, m))


def fini(fond, n):
    rgb, a = fond
    # moyenne en prémultiplié pour éviter les franges sombres
    pre = reduire(rgb * a[..., None], n)
    al = reduire(a, n)
    rgb_r = np.where(al[..., None] > 1e-6, pre / np.maximum(al, 1e-6)[..., None], 1)
    return np.concatenate([rgb_r, al[..., None]], axis=2)


# ---------------------------------------------------------------------------
# formes
# ---------------------------------------------------------------------------
def sd_cercle(x, y, cx, cy, r):
    return np.hypot(x - cx, y - cy) - r


def sd_segment(x, y, a, b, r):
    """capsule (segment épais aux bouts ronds) de a à b, rayon r."""
    ax, ay = a
    bx, by = b
    pax, pay = x - ax, y - ay
    bax, bay = bx - ax, by - ay
    h = np.clip((pax * bax + pay * bay) / (bax * bax + bay * bay), 0, 1)
    return np.hypot(pax - bax * h, pay - bay * h) - r


def sd_boite(x, y, cx, cy, hx, hy, r=0.0):
    qx = np.abs(x - cx) - (hx - r)
    qy = np.abs(y - cy) - (hy - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def sd_hexagone(x, y, r, arrondi=0.0):
    """hexagone régulier « pointe en haut », rayon du cercle inscrit r (iq)."""
    k = (-0.866025404, 0.5, 0.577350269)
    px, py = np.abs(x), np.abs(y)
    # pointe en haut : on travaille dans le repère tourné (on échange x / y)
    px, py = py, px
    d = 2 * np.minimum(k[0] * px + k[1] * py, 0)
    px = px - d * k[0]
    py = py - d * k[1]
    px = px - np.clip(px, -k[2] * (r - arrondi), k[2] * (r - arrondi))
    py = py - (r - arrondi)
    return np.hypot(px, py) * np.sign(py) - arrondi


def tourner(x, y, ang):
    c, s = np.cos(ang), np.sin(ang)
    return c * x + s * y, -s * x + c * y


# ---------------------------------------------------------------------------
# images
# ---------------------------------------------------------------------------
def robux(n=128):
    x, y = grille(n)
    px = 2.0 / (n * SS)  # ~1 px de l'image finale
    exterieur = sd_hexagone(x, y, 0.80, 0.12)
    interieur = sd_hexagone(x, y, 0.54, 0.06)
    anneau = np.maximum(exterieur, -interieur)
    carre = sd_boite(x, y, 0, 0, 0.25, 0.25, 0.07)
    forme = np.minimum(anneau, carre)
    fond = vide(n)
    fond = composer(fond, (1, 1, 1), couverture(forme, px))
    return fini(fond, n)


def sd_coeur(u, v):
    """coeur d'I. Quilez : pointe en (0, 0), lobes vers +v (hauteur ~1,1, largeur ~1,2)."""
    u = np.abs(u)
    haut = (v + u) > 1.0
    d_haut = np.hypot(u - 0.25, v - 0.75) - np.sqrt(2.0) / 4.0
    m = 0.5 * np.maximum(u + v, 0.0)
    d_bas = np.sqrt(np.minimum(u ** 2 + (v - 1.0) ** 2, (u - m) ** 2 + (v - m) ** 2)) * np.sign(u - v)
    return np.where(haut, d_haut, d_bas)


def trefle(n=256):
    x, y = grille(n)
    px = 2.0 / (n * SS)
    encre = np.array([22, 24, 38]) / 255
    vert_fonce = np.array([22, 128, 62]) / 255
    vert = np.array([64, 210, 100]) / 255
    vert_clair = np.array([190, 255, 180]) / 255
    cy = 0.10        # le centre du trèfle (un peu au-dessus du milieu : la tige descend)
    echelle = 0.70   # taille d'une feuille
    ecart = 0.035    # la pointe de chaque feuille part un peu du centre (petits jours entre les feuilles)
    fond = vide(n)
    # tige : arc épais qui part du centre vers le bas, un peu à gauche
    pts = [(0.0, cy), (-0.05, -0.40), (-0.16, -0.66), (-0.32, -0.84)]
    tige = sd_segment(x, y, pts[0], pts[1], 0.05)
    for i in range(1, len(pts) - 1):
        tige = np.minimum(tige, sd_segment(x, y, pts[i], pts[i + 1], 0.05))
    fond = composer(fond, encre, couverture(tige - 0.045, px))
    fond = composer(fond, vert_fonce, couverture(tige, px))
    feuilles = []
    for k in range(4):
        ang = np.pi / 4 + k * np.pi / 2
        u, v = tourner(x, y - cy, ang)
        d = sd_coeur(u / echelle, (v - ecart) / echelle) * echelle
        feuilles.append((d, u, v))
    # contours d'abord (chaque feuille a le sien), puis les feuilles : elles restent bien séparées
    for d, u, v in feuilles:
        fond = composer(fond, encre, couverture(d - 0.045, px))
    for d, u, v in feuilles:
        t = np.clip((v - 0.05) / (0.95 * echelle), 0, 1)
        coul = vert_fonce[None, None, :] * (1 - t[..., None]) + vert[None, None, :] * t[..., None]
        fond = composer(fond, coul, couverture(d, px))
        # nervure : de la pointe vers le creux entre les lobes
        nervure = np.maximum(np.abs(u) - 0.016, np.maximum(-(v - 0.08), v - 0.62 * echelle - ecart))
        fond = composer(fond, vert_clair, couverture(nervure, px) * 0.6 * couverture(d + 0.03, px))
        # reflet sur le lobe gauche
        r1 = sd_cercle(u, v, -0.17 * echelle * 1.4, 0.86 * echelle, 0.07)
        fond = composer(fond, (1, 1, 1), couverture(r1, px) * 0.5 * couverture(d + 0.02, px))
    # le centre
    fond = composer(fond, encre, couverture(sd_cercle(x, y, 0, cy, 0.075), px))
    fond = composer(fond, vert_fonce, couverture(sd_cercle(x, y, 0, cy, 0.05), px))
    return fini(fond, n)


def halo(n=256):
    x, y = grille(n)
    r = np.hypot(x, y)
    a = np.clip(1 - r, 0, 1) ** 2.2
    fond = (np.ones(x.shape + (3,)), a)
    return fini(fond, n)


def rayons(n=512, nb=12):
    x, y = grille(n)
    r = np.hypot(x, y)
    ang = np.arctan2(y, x)
    # profil angulaire : rayons doux (cos élevé)
    profil = np.clip(np.cos(ang * nb / 2) ** 2, 0, 1) ** 1.8
    radial = np.clip(1 - r, 0, 1) ** 1.3 * np.clip(r / 0.12, 0, 1)
    a = profil * radial
    fond = (np.ones(x.shape + (3,)), a)
    return fini(fond, n)


def etincelle(n=128):
    x, y = grille(n)
    px = 2.0 / (n * SS)
    # étoile à 4 branches : |x|^p + |y|^p astroïde
    p = 0.42
    d = (np.abs(x) ** p + np.abs(y) ** p) ** (1 / p) - 0.92
    etoile = couverture(d * 0.6, px)
    lueur = np.clip(1 - np.hypot(x, y) / 0.75, 0, 1) ** 2.5 * 0.55
    a = np.clip(np.maximum(etoile, lueur), 0, 1)
    fond = (np.ones(x.shape + (3,)), a)
    return fini(fond, n)


def main():
    sortie = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(sortie, exist_ok=True)
    for nom, f in (("robux", robux), ("trefle", trefle), ("halo", halo), ("rayons", rayons), ("etincelle", etincelle)):
        img = f()
        ecrire_png(os.path.join(sortie, nom + ".png"), img)
        print(nom, img.shape)


if __name__ == "__main__":
    main()
