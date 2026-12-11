"""
SIX SHOTS — motif du camo « Void » : tuile de CHAMP D'ÉTOILES, tuilable.
Lancé par skin_void.py s'il manque (ou à la main) :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I motif_void.py
Sortie : motif/Void_Etoiles.png (RGBA, données) pour une tuile carrée de TUILE_MM (fixée dans skin_void.py) :
  R = cœur des étoiles (net)
  G = halo des étoiles (doux, large)
  B = aigrettes en croix des plus grosses étoiles (4 branches, une un peu inclinée : pas une croix de logo)
  A = température : 0 = blanc bleuté, 1 = rose-lilas (chaque étoile a la sienne)
Tailles pensées pour l'atlas du RGX (~0,9 texel par mm) : les petites étoiles font ~2 mm, sinon elles disparaissent.
"""
import math
import os
import struct
import zlib

import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
TAILLE = 1024
TUILE_MM = 80.0
PXMM = TAILLE / TUILE_MM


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
    rng = np.random.default_rng(1977)
    yy, xx = np.mgrid[0:TAILLE, 0:TAILLE].astype(np.float32) + 0.5
    coeur = np.zeros((TAILLE, TAILLE), np.float32)
    halo = np.zeros_like(coeur)
    aigr = np.zeros_like(coeur)
    temp = np.zeros_like(coeur)
    poids_t = np.full_like(coeur, 1e-3)

    def etoile(cx, cy, r_mm, eclat, t, branches=0.0, ang=0.0, k_halo=3.2, f_halo=1.0):
        r = r_mm * PXMM
        ext = int(max(r * 6, branches * PXMM) + 3)
        for ox in (-TAILLE, 0, TAILLE):
            for oy in (-TAILLE, 0, TAILLE):
                x0, y0 = cx + ox, cy + oy
                lx, hx = max(0, int(x0 - ext)), min(TAILLE, int(x0 + ext))
                ly, hy = max(0, int(y0 - ext)), min(TAILLE, int(y0 + ext))
                if lx >= hx or ly >= hy:
                    continue
                dx, dy = xx[ly:hy, lx:hx] - x0, yy[ly:hy, lx:hx] - y0
                d = np.hypot(dx, dy)
                c = np.clip((r + 0.7 - d) / 1.4, 0, 1) * eclat
                h = np.exp(-(d / (r * k_halo)) ** 2) * eclat * f_halo
                np.maximum(coeur[ly:hy, lx:hx], c, out=coeur[ly:hy, lx:hx])
                np.maximum(halo[ly:hy, lx:hx], h, out=halo[ly:hy, lx:hx])
                temp[ly:hy, lx:hx] += h * t
                poids_t[ly:hy, lx:hx] += h
                if branches > 0:
                    L = branches * PXMM
                    a = np.zeros_like(d)
                    for k, (an, lg) in enumerate(((ang, 1.0), (ang + math.pi / 2 + 0.12, 0.62))):
                        ca, sa = math.cos(an), math.sin(an)
                        u = dx * ca + dy * sa
                        v = -dx * sa + dy * ca
                        larg = 0.65 * PXMM * np.clip(1 - np.abs(u) / (L * lg), 0, 1)
                        a = np.maximum(a, np.clip(1 - np.abs(v) / np.maximum(larg, 1e-3), 0, 1)
                                       * np.clip(1 - np.abs(u) / (L * lg), 0, 1) ** 1.5)
                    np.maximum(aigr[ly:hy, lx:hx], a * eclat, out=aigr[ly:hy, lx:hx])

    # petites étoiles : nombreuses, ~2 mm, éclat varié
    for _ in range(75):
        etoile(rng.uniform(0, TAILLE), rng.uniform(0, TAILLE), rng.uniform(0.75, 1.0), rng.uniform(0.45, 1.0),
               rng.uniform(0, 1), k_halo=1.8, f_halo=0.45)
    # moyennes : un halo net
    for _ in range(10):
        etoile(rng.uniform(0, TAILLE), rng.uniform(0, TAILLE), rng.uniform(1.2, 1.5), 1.0, rng.uniform(0, 1), k_halo=2.6)
    # grosses : aigrettes (4 branches inégales)
    for _ in range(3):
        etoile(rng.uniform(0, TAILLE), rng.uniform(0, TAILLE), 1.9, 1.0, rng.uniform(0.2, 0.9),
               branches=rng.uniform(9.0, 13.0), ang=rng.uniform(0.2, 0.5))
    temp = np.clip(temp / poids_t, 0, 1)
    out = np.stack([coeur, np.clip(halo, 0, 1), np.clip(aigr, 0, 1), temp], axis=-1)
    os.makedirs(os.path.join(D, "motif"), exist_ok=True)
    f = os.path.join(D, "motif", "Void_Etoiles.png")
    png(f, np.round(np.clip(out, 0, 1) * 255)[::-1])
    lum = np.clip(coeur + 0.5 * halo + 0.8 * aigr, 0, 1)
    ap = np.stack([0.12 + 0.88 * lum * (0.85 + 0.15 * temp), 0.06 + 0.85 * lum * (0.85 - 0.1 * temp), 0.2 + 0.8 * lum], axis=-1)
    png(os.path.join(D, "motif", "apercu_etoiles.png"), np.round(np.clip(ap, 0, 1) * 255)[::-1])
    print("motif ->", f)


main()
