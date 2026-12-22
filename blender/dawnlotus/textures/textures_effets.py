"""DAWNLOTUS : petites images des particules (dessinées ici, aucune image extérieure).
   python -I textures_effets.py  -> DL_Petale.png, DL_Onde.png, DL_Lueur.png, DL_Eclair.png (256 x 256, RGBA)"""
import os, struct, zlib
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
N = 256


def png(nom, rgba):
    a = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, l = a.shape[:2]
    brut = b"".join(b"\0" + a[i].tobytes() for i in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(os.path.join(ICI, nom), "wb").write(
        b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6, 0, 0, 0))
        + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))


def grille(sur=3):
    n = N * sur
    v = (np.arange(n) + 0.5) / n * 2 - 1
    return np.meshgrid(v, -v)          # x vers la droite, y vers le haut


def reduire(a, sur=3):
    n = N
    # moyenne pondérée par l'alpha : pas de liseré sombre au bord
    al = a[..., 3:4]
    c = (a[..., :3] * al).reshape(n, sur, n, sur, 3).mean((1, 3))
    m = al.reshape(n, sur, n, sur, 1).mean((1, 3))
    rgb = np.where(m > 1e-4, c / np.maximum(m, 1e-4), a[..., :3].reshape(n, sur, n, sur, 3).mean((1, 3)))
    return np.concatenate([rgb, m], -1)


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mel(a, b, t):
    return np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]


CREME, ROSE, MAGENTA = (1.0, .90, .90), (.97, .52, .69), (.86, .26, .52)


def petale(x, y, long=0.92, large=0.40):
    """pétale de lotus vu de face, base en bas, pointe en haut : (rgb, alpha)"""
    t = np.clip((y + long) / (2 * long), 0, 1)
    w = large * np.sin(np.pi * np.clip(t, 0, 1) ** 0.82) ** 0.80 * (1 - 0.12 * t)
    u = x / np.maximum(w, 1e-4)
    bord = 1 - lisse(np.abs(u), 0.93, 1.0)
    dedans = ((y > -long) & (y < long)).astype(float)
    rgb = mel(CREME, ROSE, lisse(t, 0.05, 0.62))
    rgb = rgb * (1 - lisse(t, 0.62, 1.0)[..., None]) + np.asarray(MAGENTA) * lisse(t, 0.62, 1.0)[..., None]
    # volume : un côté dans l'ombre, l'autre éclairé, creux au milieu, nervures fines
    rgb = rgb * (1 - 0.20 * lisse(u, 0.05, 1.0)[..., None]) + 0.10 * lisse(-u, 0.15, 0.9)[..., None]
    nerv = 0.5 + 0.5 * np.cos(u * 17)
    rgb = rgb * (1 - 0.07 * (nerv ** 6 * lisse(t, .1, .4) * (1 - lisse(t, .8, 1)))[..., None])
    rgb = rgb + 0.10 * np.exp(-(u / 0.07) ** 2)[..., None] * (1 - t)[..., None]
    return np.clip(rgb, 0, 1), bord * dedans


def main():
    x, y = grille()
    rgb, a = petale(x, y)
    png("DL_Petale.png", reduire(np.concatenate([rgb, a[..., None]], -1)))

    r, th = np.hypot(x, y), np.arctan2(y, x)
    # onde : anneau fin, un peu irrégulier, avec un second anneau plus faible à l'intérieur
    r1 = 0.86 + 0.007 * np.sin(2 * th + .6) + 0.004 * np.sin(3 * th)
    a = np.exp(-((r - r1) / 0.032) ** 2) + 0.38 * np.exp(-((r - 0.66 * r1 / .86) / 0.026) ** 2)
    a *= 0.80 + 0.20 * np.sin(2 * th + 1.1)
    a *= 1 - lisse(r, 0.95, 1.0)
    png("DL_Onde.png", reduire(np.concatenate([np.ones(x.shape + (3,)), np.clip(a, 0, 1)[..., None]], -1)))

    a = np.exp(-(r / 0.20) ** 2) + 0.42 * np.exp(-(r / 0.46) ** 2)
    a = np.clip(a, 0, 1) * (1 - lisse(r, 0.80, 1.0))
    png("DL_Lueur.png", reduire(np.concatenate([np.ones(x.shape + (3,)), a[..., None]], -1)))

    # éclair de bouche : une fleur de lumière à 8 pétales fins, cœur doré
    rgb, a = np.zeros(x.shape + (3,)), np.zeros(x.shape)
    for i in range(8):
        an = i * np.pi / 4
        k = 1.0 if i % 2 == 0 else 0.74
        xr, yr = x * np.cos(an) + y * np.sin(an), -x * np.sin(an) + y * np.cos(an)
        t = yr / (0.96 * k)
        w = 0.105 * np.sin(np.pi * np.clip(t, 0, 1) ** 0.62) + 1e-4
        b = np.exp(-(xr / w) ** 2 * 1.3) * (t > 0) * (1 - lisse(t, 0.55, 1.0))
        col = mel((1.0, .93, .78), (1.0, .42, .66), lisse(t, .10, .55))
        rgb = np.where((b > a)[..., None], col, rgb)
        a = np.maximum(a, b)
    c = np.exp(-(r / 0.17) ** 2)
    rgb = rgb * (1 - c[..., None]) + np.asarray((1.0, .95, .80)) * c[..., None]
    png("DL_Eclair.png", reduire(np.concatenate([rgb, np.clip(np.maximum(a, c), 0, 1)[..., None]], -1)))


main()
