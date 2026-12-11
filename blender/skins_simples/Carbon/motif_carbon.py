"""
SIX SHOTS — motif du camo « Carbon » : tuile de FIBRE DE CARBONE TISSÉE en sergé 2/2 (twill), tuilable.
Lancé par skin_carbon.py s'il manque (ou à la main) :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I motif_carbon.py
Sortie : motif/Carbon_Serge.png (RGBA, données, pas de couleur) — 4 mèches x 4 mèches = une période du sergé.
  R = 1 si la mèche visible court le long du canon (chaîne), 0 si elle court en travers (trame)
  G = modelé de la mèche (bombée au milieu, creuse au bord et aux deux bouts du flotté)
  B = petite variation au hasard d'un flotté à l'autre (tension des fibres)
  A = fibres : stries fines dans le sens de la mèche (à peine visibles une fois cuites, donnent du grain)
La largeur réelle d'une mèche est fixée par le script du skin (TUILE / 4).
"""
import os
import struct
import zlib

import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
TAILLE = 512           # px pour 4 mèches
N = 4


def png(chemin, a):
    a = np.ascontiguousarray(a, dtype=np.uint8)
    h, w = a.shape[:2]
    c = 1 if a.ndim == 2 else a.shape[2]
    typ = {1: 0, 3: 2, 4: 6}[c]
    brut = b"".join(b"\x00" + a[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, typ, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))


def main():
    rng = np.random.default_rng(7)
    px = (np.arange(TAILLE) + 0.5) / TAILLE * N
    u, v = np.meshgrid(px, px)                     # u = le long du canon (colonnes), v = en travers (lignes)
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - i, v - j
    chaine = ((i - j) % 4) < 2                     # sergé 2/2 : le dessus décale d'une mèche à chaque rang
    # position dans le flotté (2 mèches de long) : 0 -> 1
    debut_ch = (i - ((i - j) % 4))                 # colonne où commence le flotté de chaîne de ce rang
    long_ch = (u - debut_ch) / 2.0
    debut_tr = (j - ((j - i) % 4))
    long_tr = (v - debut_tr) / 2.0
    travers = np.where(chaine, fv, fu)
    le_long = np.where(chaine, long_ch, long_tr) % 1.0
    bombe = np.sin(np.pi * np.clip(travers, 0, 1)) ** 0.55              # mèche bombée, bord creux
    bout = 0.55 + 0.45 * np.sin(np.pi * np.clip(le_long, 0, 1)) ** 0.7   # le flotté plonge sous la mèche voisine
    g = bombe * bout
    # variation d'un flotté à l'autre (tuilable : indices modulo N)
    var = rng.uniform(0.0, 1.0, size=(N, N))
    k_ch = (j % N, (debut_ch % N))
    k_tr = ((debut_tr % N), i % N)
    b = np.where(chaine, var[k_ch], var[k_tr[1], k_tr[0]])
    # fibres : stries dans le sens de la mèche (bruit 1D le long du travers, tuilable)
    stries = rng.uniform(0, 1, size=96)
    t = (np.where(chaine, v, u) * 24.0) % 96
    t0 = np.floor(t).astype(int)
    fr = t - t0
    s = stries[t0 % 96] * (1 - fr) + stries[(t0 + 1) % 96] * fr
    out = np.zeros((TAILLE, TAILLE, 4), np.float32)
    out[..., 0] = chaine
    out[..., 1] = g
    out[..., 2] = b
    out[..., 3] = s
    os.makedirs(os.path.join(D, "motif"), exist_ok=True)
    f = os.path.join(D, "motif", "Carbon_Serge.png")
    png(f, np.round(np.clip(out, 0, 1) * 255)[::-1])
    print("motif ->", f)


main()
