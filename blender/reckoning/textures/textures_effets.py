"""RECKONING : petites images des particules (dessinées ici, aucune image extérieure).
   python -I textures_effets.py -> RK_Eclair.png, RK_Feuille.png, RK_Cire.png, RK_Choc.png, RK_Rayon.png (256 x 256, RGBA)"""
import os, struct, zlib
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
N, SUR = 256, 3


def png(nom, rgba):
    a = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, l = a.shape[:2]
    brut = b"".join(b"\0" + a[i].tobytes() for i in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(os.path.join(ICI, nom), "wb").write(
        b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6, 0, 0, 0))
        + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))


def reduire(rgb, a):
    al = np.clip(a, 0, 1)[..., None]
    c = (rgb * al).reshape(N, SUR, N, SUR, 3).mean((1, 3))
    m = al.reshape(N, SUR, N, SUR, 1).mean((1, 3))
    s = np.where(m > 1e-4, c / np.maximum(m, 1e-4), rgb.reshape(N, SUR, N, SUR, 3).mean((1, 3)))
    return np.concatenate([s, m], -1)


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


v = (np.arange(N * SUR) + 0.5) / (N * SUR) * 2 - 1
X, Y = np.meshgrid(v, -v)
R, TH = np.hypot(X, Y), np.arctan2(Y, X)
UN = np.ones(X.shape + (3,))


def mel(a, b, t):
    return np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]


def dans_polygone(pts):
    """distance signée approchée (positive dedans) à un polygone convexe donné dans le sens direct"""
    d = np.full(X.shape, 9.0)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        n = np.hypot(x1 - x0, y1 - y0)
        d = np.minimum(d, ((x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0)) / n)
    return d


def main():
    # éclair : un losange étiré + des rayons fins à des angles irréguliers (jamais à 90 degrés : pas de croix)
    los = np.abs(X) / 0.17 + np.abs(Y) / 0.62
    a = np.exp(-np.clip(los - 0.30, 0, None) ** 2 * 2.6) * (1 - lisse(los, 1.3, 2.0))
    for ang, lg in ((29, .80), (63, .46), (121, .50), (149, .88), (211, .86), (243, .44), (299, .52), (333, .74)):
        t = np.radians(ang)
        lo, tr = X * np.cos(t) + Y * np.sin(t), -X * np.sin(t) + Y * np.cos(t)
        k = np.clip(lo / lg, 0, 1)
        a = np.maximum(a, 0.85 * np.exp(-(tr / (0.030 * (1 - k) + 0.004)) ** 2) * (lo > 0) * (1 - lisse(k, .45, 1)))
    a = np.maximum(a, np.exp(-(R / 0.16) ** 2))
    rgb = mel((1.0, .985, .94), (1.0, .80, .46), lisse(R, .12, .75))
    png("RK_Eclair.png", reduire(rgb, a))

    # feuille d'or : lambeau froissé, facettes claires et sombres
    pts = [(-.30, -.84), (.24, -.70), (.46, -.18), (.34, .38), (.10, .86), (-.26, .62), (-.44, .06)]
    d = dans_polygone(pts)
    bord = 0.035 * np.sin(TH * 13 + 1.2) + 0.022 * np.sin(TH * 23)
    a = lisse(d + bord * .6, 0.0, 0.03)
    pli = np.zeros(X.shape)
    for i, (ang, f, p) in enumerate(((25, 5.2, .3), (-38, 6.6, 1.7), (74, 4.1, .9))):
        t = np.radians(ang)
        s = (X * np.cos(t) + Y * np.sin(t)) * f + p
        pli += np.abs((s / np.pi) % 1 - .5) * 2 / 3
    rgb = mel((.66, .43, .15), (.98, .79, .42), lisse(pli, .22, .62))
    rgb = rgb + (lisse(pli, .66, .86) * .35)[..., None] * np.asarray((1, .95, .8))
    png("RK_Feuille.png", reduire(np.clip(rgb, 0, 1), a))

    # éclat de cire : fragment anguleux cramoisi, bord éclairé
    d = dans_polygone([(-.62, -.46), (.18, -.66), (.66, -.08), (.30, .58), (-.40, .44)])
    a = lisse(d, 0, .02)
    rgb = mel((.50, .035, .085), (.78, .10, .17), lisse(Y - X * .5, -.6, .7))
    rgb = rgb + ((1 - lisse(d, .02, .11)) * lisse(Y - X, -.1, .7) * .42)[..., None] * np.asarray((1, .55, .5))
    png("RK_Cire.png", reduire(np.clip(rgb, 0, 1), a))

    # onde de choc : anneau mince et net, traînée vers l'intérieur
    a = np.exp(-((R - .88) / .020) ** 2) + .45 * lisse(R, .52, .88) * (R < .88)
    a *= (.86 + .14 * np.sin(TH * 7 + .4) * np.sin(TH * 3)) * (1 - lisse(R, .94, 1))
    png("RK_Choc.png", reduire(UN, a))
    # rayon : la colonne de lumière (Beam). Bords fondus, quelques filets plus vifs, constant dans la longueur
    x = np.abs(X)
    filets = 0.10 * np.cos(X * 23.0 + 0.6) + 0.07 * np.cos(X * 41.0 + 2.1)
    a = np.clip((1 - lisse(x, 0.05, 0.96)) ** 1.5 * (0.85 + filets), 0, 1)
    png("RK_Rayon.png", reduire(UN * [1.0, 0.965, 0.87], a))


main()
