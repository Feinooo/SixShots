"""
SIX SHOTS — motif du camo « Heritage » : tuile de RINCEAU (gravure à volutes d'armurier), tuilable.
Lancé par skin_heritage.py s'il manque (ou à la main) :
  "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I motif_heritage.py
Sortie : motif/Heritage_Rinceau.png (RGBA, données) pour une tuile de L_MM x H_MM (U = le long du canon) :
  R = trait gravé (incrusté d'or), G = ombre douce autour du trait (le métal est un peu plus sombre près de la
  gravure), B = 0, A = 1.
Dessin : une tige ondulée court le long du canon ; dans chaque creux de l'onde, une branche quitte la tige et
s'enroule en volute (1,15 tour, tangente à la tige, le trait s'affine) ; une feuille effilée sur le dos de l'onde.
Traits de 2,3 mm (l'atlas du RGX n'a que ~0,9 texel par mm : un trait plus fin disparaîtrait).
"""
import math
import os
import struct
import zlib

import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
L_MM, H_MM = 64.0, 30.0
PXMM = 16.0
W, H = int(L_MM * PXMM), int(H_MM * PXMM)
AMPL = 6.5
LARG = 2.3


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


def tige(u):
    return H_MM / 2 + AMPL * math.sin(2 * math.pi * u / L_MM)


def traits():
    """liste de polylignes [(u, v, demi-largeur), ...] en mm."""
    out = []
    # tige : une période par tuile (+ un peu de chaque côté pour le raccord)
    out.append([(u, tige(u), LARG / 2) for u in np.linspace(-4, L_MM + 4, 160)])
    pente = lambda u: AMPL * 2 * math.pi / L_MM * math.cos(2 * math.pi * u / L_MM)
    for k in (0, 1):
        # k = 0 : crête (en haut), la volute se loge SOUS l'arche ; k = 1 : creux, la volute se loge AU-DESSUS
        u_cr = L_MM / 4 + k * L_MM / 2
        u0 = u_cr + 4.0
        px, py = u0, tige(u0)
        tx, ty = 1.0, pente(u0)
        nt = math.hypot(tx, ty)
        tx, ty = tx / nt, ty / nt
        nx, ny = (ty, -tx) if k == 0 else (-ty, tx)        # normale côté intérieur de l'arche
        r0 = 8.0
        cx, cy = px + r0 * nx, py + r0 * ny
        a0 = math.atan2(py - cy, px - cx)
        sens = -1 if k == 0 else 1                          # horaire sous la crête, anti-horaire au-dessus du creux
        pts = []
        for t in np.linspace(0, 1, 140):
            r = r0 * (1 - 0.72 * t)
            a = a0 + sens * 2 * math.pi * 1.15 * t
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a), (LARG / 2) * (1 - 0.45 * t)))
        out.append(pts)
        # feuille sur le dos de l'onde (côté extérieur), qui part de la tige vers l'arrière et se recourbe
        fu = u_cr - 1.0
        fx, fy = fu, tige(fu)
        sg = 1 if k == 0 else -1
        feuille = []
        for t in np.linspace(0, 1, 36):
            ang = math.radians(150) - math.radians(70) * t           # vers l'arrière puis vers le haut (miroir pour le creux)
            dist = 7.0 * t
            feuille.append((fx + dist * math.cos(ang), fy + sg * dist * abs(math.sin(ang)) * 0.85, (LARG / 2) * (1 - 0.85 * t)))
        out.append(feuille)
    return out


def main():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    xx, yy = xx / PXMM, yy / PXMM
    trait = np.zeros((H, W), np.float32)
    for pl in traits():
        for (x0, y0, w0), (x1, y1, w1) in zip(pl, pl[1:]):
            for ox in (-L_MM, 0.0, L_MM):
                for oy in (-H_MM, 0.0, H_MM):
                    ax, ay, bx, by = x0 + ox, y0 + oy, x1 + ox, y1 + oy
                    m = max(w0, w1) + 0.2
                    lx, hx = max(0, int((min(ax, bx) - m) * PXMM)), min(W, int((max(ax, bx) + m) * PXMM) + 1)
                    ly, hy = max(0, int((min(ay, by) - m) * PXMM)), min(H, int((max(ay, by) + m) * PXMM) + 1)
                    if lx >= hx or ly >= hy:
                        continue
                    px, py = xx[ly:hy, lx:hx], yy[ly:hy, lx:hx]
                    dx, dy = bx - ax, by - ay
                    ll = max(1e-9, dx * dx + dy * dy)
                    t = np.clip(((px - ax) * dx + (py - ay) * dy) / ll, 0, 1)
                    d = np.hypot(px - (ax + t * dx), py - (ay + t * dy))
                    w = w0 + (w1 - w0) * t
                    v = np.clip((w - d) * PXMM + 0.5, 0, 1)
                    np.maximum(trait[ly:hy, lx:hx], v, out=trait[ly:hy, lx:hx])
    fy = np.fft.fftfreq(H)[:, None]
    fx = np.fft.fftfreq(W)[None, :]
    sig = 1.6 * PXMM
    ombre = np.real(np.fft.ifft2(np.fft.fft2(trait) * np.exp(-2 * (np.pi * sig) ** 2 * (fx ** 2 + fy ** 2))))
    ombre = np.clip(ombre / max(1e-6, ombre.max()) * 1.4, 0, 1)
    out = np.stack([trait, ombre, np.zeros_like(trait), np.ones_like(trait)], axis=-1)
    os.makedirs(os.path.join(D, "motif"), exist_ok=True)
    f = os.path.join(D, "motif", "Heritage_Rinceau.png")
    png(f, np.round(np.clip(out, 0, 1) * 255)[::-1])
    ap = np.stack([0.20 + 0.62 * trait - 0.08 * ombre, 0.25 + 0.47 * trait - 0.08 * ombre, 0.42 - 0.1 * trait - 0.1 * ombre], axis=-1)
    ap = np.concatenate([ap, ap], axis=0)
    ap = np.concatenate([ap, ap], axis=1)
    png(os.path.join(D, "motif", "apercu_rinceau.png"), np.round(np.clip(ap, 0, 1) * 255)[::-1])
    print("motif ->", f, "couverture %.1f %%" % (100 * (trait > 0.5).mean()))


main()
