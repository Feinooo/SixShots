"""
SIX SHOTS — motif du camo « Cyber » : tuile de CIRCUITS (pistes de circuit imprimé), tuilable.
Lancé par skin_cyber.py s'il manque (ou à la main) :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I motif_cyber.py
Sortie : motif/Cyber_Circuit.png (RGBA, données) pour une tuile carrée de TUILE_MM (fixée dans skin_cyber.py) :
  R = pistes + pastilles (1 = cuivre allumé)
  G = halo autour des pistes (flou large)
  B = intensité propre à chaque piste (0,45..1 : toutes ne « tirent » pas le même courant)
  A = pastilles et vias (bouts de pistes)
Tracé : une grille de 12 x 12 nœuds (pas = tuile / 12). Les pistes courent surtout le long du canon (axe U), avec
des crochets à 45° ; certaines vont par 2 ou 3 en BUS parallèles ; chaque bout finit sur une pastille pleine ou
un via (anneau). Les nœuds pris ne sont jamais réutilisés : pas de croisement.
"""
import os
import struct
import sys
import zlib

import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
TAILLE = 1024
N = 12
PAS = TAILLE / N
LARG = 0.205 * PAS        # demi-largeur d'une piste (~ 2,2 mm de large pour une tuile de 64 mm)
R_PAST = 0.34 * PAS       # rayon d'une pastille
R_VIA_INT = 0.15 * PAS
GRAINE = 11            # choisie parmi plusieurs pour la répartition la plus égale (pas de grand vide)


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


def routage(rng):
    pris = set()
    diags = set()
    pistes = []

    def libre(n):
        return (n[0] % N, n[1] % N) not in pris

    def chemin(depart, du, longueur):
        p = [depart]
        cur = depart
        dv = 0
        for _ in range(longueur):
            if rng.random() < 0.28 and len(p) > 1:
                dv = rng.choice([-1, 1])
                nxt = (cur[0] + du, cur[1] + dv)
                cle = (min(cur[0], nxt[0]) % N, min(cur[1], nxt[1]) % N)
                if cle in diags or not libre(nxt):
                    break
                p.append(nxt)
                cur = nxt
                continue
            nxt = (cur[0] + du, cur[1])
            if not libre(nxt):
                break
            p.append(nxt)
            cur = nxt
        return p

    def diag_cles(p):
        out = []
        for a, b in zip(p, p[1:]):
            if a[1] != b[1]:
                out.append((min(a[0], b[0]) % N, min(a[1], b[1]) % N))
        return out

    essais = 0
    while essais < 900 and len(pris) < 0.34 * N * N:
        essais += 1
        d = (int(rng.integers(N)), int(rng.integers(N)))
        if not libre(d):
            continue
        if rng.random() < 0.82:                      # le long du canon (U)
            du = 1 if rng.random() < 0.5 else -1
            p = chemin(d, du, int(rng.integers(3, 9)))
            p = [(a, b) for a, b in p]
        else:                                        # en travers (V) : courte
            dv = 1 if rng.random() < 0.5 else -1
            p = [d]
            for _ in range(int(rng.integers(2, 4))):
                nxt = (p[-1][0], p[-1][1] + dv)
                if not libre(nxt):
                    break
                p.append(nxt)
        if len(p) < 3:
            continue
        groupe = [p]
        if rng.random() < 0.4:                       # bus : 1 ou 2 pistes parallèles décalées en V
            for k in (1, 2)[: int(rng.integers(1, 3))]:
                q = [(a, b + k) for a, b in p]
                if all(libre(n) for n in q) and not set(diag_cles(q)) & diags:
                    groupe.append(q)
                else:
                    break
        for q in groupe:
            if not all(libre(n) for n in q):
                continue
            for n in q:
                pris.add((n[0] % N, n[1] % N))
            diags.update(diag_cles(q))
            pistes.append((q, float(rng.uniform(0.55, 1.0)), [rng.random() < 0.55, rng.random() < 0.55]))
    return pistes


def main():
    graine = int(sys.argv[1]) if len(sys.argv) > 1 else GRAINE
    rng = np.random.default_rng(graine)
    pistes = routage(rng)
    yy, xx = np.mgrid[0:TAILLE, 0:TAILLE].astype(np.float32) + 0.5
    piste = np.zeros((TAILLE, TAILLE), np.float32)
    past = np.zeros_like(piste)
    inten = np.zeros_like(piste)
    decal = [(-TAILLE, -TAILLE), (-TAILLE, 0), (-TAILLE, TAILLE), (0, -TAILLE), (0, 0), (0, TAILLE),
             (TAILLE, -TAILLE), (TAILLE, 0), (TAILLE, TAILLE)]

    def segment(ax, ay, bx, by, r, cible, valeur, inten_v):
        for ox, oy in decal:
            x0, y0, x1, y1 = ax + ox, ay + oy, bx + ox, by + oy
            lo_x, hi_x = int(max(0, min(x0, x1) - r - 2)), int(min(TAILLE, max(x0, x1) + r + 2))
            lo_y, hi_y = int(max(0, min(y0, y1) - r - 2)), int(min(TAILLE, max(y0, y1) + r + 2))
            if lo_x >= hi_x or lo_y >= hi_y:
                continue
            px, py = xx[lo_y:hi_y, lo_x:hi_x], yy[lo_y:hi_y, lo_x:hi_x]
            dx, dy = x1 - x0, y1 - y0
            ll = max(1e-6, dx * dx + dy * dy)
            t = np.clip(((px - x0) * dx + (py - y0) * dy) / ll, 0, 1)
            d = np.hypot(px - (x0 + t * dx), py - (y0 + t * dy))
            m = np.clip(r + 0.5 - d, 0, 1)                 # bord net anticrénelé
            zone = cible[lo_y:hi_y, lo_x:hi_x]
            np.maximum(zone, m * valeur, out=zone)
            zi = inten[lo_y:hi_y, lo_x:hi_x]
            np.maximum(zi, m * inten_v, out=zi)

    def pt(n):
        return (n[0] + 0.5) * PAS, (n[1] + 0.5) * PAS

    for q, iv, bouts in pistes:
        for a, b in zip(q, q[1:]):
            ax, ay = pt(a)
            bx, by = pt(b)
            segment(ax, ay, bx, by, LARG, piste, 1.0, iv)
        for n, plein in ((q[0], bouts[0]), (q[-1], bouts[1])):
            cx, cy = pt(n)
            segment(cx, cy, cx, cy, R_PAST, piste, 1.0, iv)
            segment(cx, cy, cx, cy, R_PAST, past, 1.0, iv)
            if not plein:                                  # via : anneau (trou au centre)
                for ox, oy in decal:
                    d = np.hypot(xx - (cx + ox), yy - (cy + oy))
                    trou = np.clip(R_VIA_INT + 0.5 - d, 0, 1)
                    piste *= (1 - trou)
                    past *= (1 - 0.6 * trou)
    # halo : flou gaussien périodique (FFT), large
    f = np.fft.fftfreq(TAILLE)
    fx, fy = np.meshgrid(f, f)
    sig = 0.55 * PAS
    noyau = np.exp(-2 * (np.pi * sig) ** 2 * (fx ** 2 + fy ** 2))
    halo = np.real(np.fft.ifft2(np.fft.fft2(piste) * noyau))
    halo = np.clip(halo / max(1e-6, halo.max()) * 1.6, 0, 1)
    out = np.stack([piste, halo, np.where(piste > 0.01, inten, 0.0), past], axis=-1)
    os.makedirs(os.path.join(D, "motif"), exist_ok=True)
    fic = os.path.join(D, "motif", "Cyber_Circuit.png")
    png(fic, np.round(np.clip(out, 0, 1) * 255)[::-1])
    blocs = piste.reshape(4, TAILLE // 4, 4, TAILLE // 4).mean(axis=(1, 3))
    print("graine", graine, "vide max %.3f" % blocs.min(), "pistes :", len(pistes), "couverture : %.1f %%" % (100 * (piste > 0.5).mean()), "->", fic)
    # aperçu lisible (pistes cyan sur fond sombre)
    ap = np.zeros((TAILLE, TAILLE, 3), np.float32)
    ap[..., 0] = 0.08 + 0.0 * piste
    ap[..., 1] = 0.09 + 0.25 * halo + 0.6 * piste * inten
    ap[..., 2] = 0.12 + 0.3 * halo + 0.8 * piste * inten
    png(os.path.join(D, "motif", "apercu_circuit.png"), np.round(np.clip(ap, 0, 1) * 255)[::-1])


main()
