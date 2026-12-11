"""
SIX SHOTS — motif du camo « Gold » : tuile de PERLAGE (« guillochage à la meule » : pastilles de poli circulaire qui
se recouvrent en écailles, comme sur les platines d'horlogerie), tuilable.
Lancé par skin_gold.py s'il manque (ou à la main) :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I motif_gold.py
Sortie : motif/Gold_Perlage.png (RGBA, données) pour une tuile de NB x NB pastilles (taille réelle dans skin_gold.py) :
  R = reflet en « nœud papillon » du poli circulaire (la lumière accroche deux quartiers opposés de chaque pastille)
  G = distance au centre de la pastille visible (0 au centre, 1 au bord)
  B = liseré : le bord net où une pastille recouvre la précédente (creux)
  A = cercles concentriques du poli (fins, donnent le grain une fois cuits)
Règle de recouvrement : la pastille dont le centre est le plus BAS (puis le plus à droite) gagne, comme une meule
qu'on descend rang après rang ; la règle ne dépend que des positions, donc la tuile se raccorde sans couture.
"""
import math
import os
import struct
import zlib

import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
NB = 6
TAILLE = 768
PAS = TAILLE / NB
RAYON = 0.70 * PAS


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
    yy, xx = np.mgrid[0:TAILLE, 0:TAILLE].astype(np.float64) + 0.5
    meilleur = np.full((TAILLE, TAILLE), -1e9)
    dxw = np.zeros((TAILLE, TAILLE))
    dyw = np.zeros((TAILLE, TAILLE))
    # centres : grille carrée, rangs décalés d'un demi-pas (écailles plus régulières)
    centres = []
    for b in range(-1, NB + 1):
        for a in range(-1, NB + 1):
            cx = (a + 0.5 + 0.5 * (b % 2)) * PAS
            cy = (b + 0.5) * PAS
            centres.append((cx, cy))
    for cx, cy in centres:
        dx, dy = xx - cx, yy - cy
        dedans = dx * dx + dy * dy < RAYON * RAYON
        cle = cy * 10.0 + cx * 0.001
        gagne = dedans & (cle > meilleur)
        meilleur[gagne] = cle
        dxw[gagne] = dx[gagne]
        dyw[gagne] = dy[gagne]
    r = np.hypot(dxw, dyw) / RAYON
    th = np.arctan2(dyw, dxw)
    papillon = np.abs(np.cos(th - math.radians(35.0))) ** 1.6 * np.clip(0.25 + 0.95 * r, 0, 1)
    lisere = np.clip(1.0 - (1.0 - r) * RAYON / 5.0, 0, 1) ** 2       # ~5 px de large au bord visible
    anneaux = 0.5 + 0.5 * np.sin(r * RAYON / 3.2)
    out = np.stack([papillon, r, lisere, anneaux], axis=-1)
    os.makedirs(os.path.join(D, "motif"), exist_ok=True)
    f = os.path.join(D, "motif", "Gold_Perlage.png")
    png(f, np.round(np.clip(out, 0, 1) * 255)[::-1])
    ap = np.stack([0.55 + 0.45 * papillon - 0.35 * lisere] * 3, axis=-1) * np.array([1.0, 0.78, 0.36])
    png(os.path.join(D, "motif", "apercu_perlage.png"), np.round(np.clip(ap, 0, 1) * 255)[::-1])
    print("motif ->", f)


main()
