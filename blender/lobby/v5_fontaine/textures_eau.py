# Textures d'eau FAITES MAISON de la fontaine du lobby v5 (agent FONTAINE, 2026-12-13).
# Toutes calculées ici (bruit filtré par FFT = raccord parfait sur les bords, Worley périodique), aucune image extérieure.
#   eau_ondes.png        512 x 512  reflets d'ondes de la surface (lignes claires sur fond transparent, raccordable)
#   eau_caustiques.png   512 x 512  caustiques du fond du bassin (réseau de lignes claires, raccordable)
#   eau_lame.png         256 x 512  filets verticaux d'une lame d'eau qui tombe (raccordable en haut / en bas)
#   eau_jet.png          256 x 64   jet laminaire pour un Beam (U = le long du jet, V = en travers)
#   goutte.png, ecume.png, brume.png  128 x 128  particules (goutte, écume, brume)
# Lancer : "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I textures_eau.py [dossier]
import os, sys, struct, zlib
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, "textures")
os.makedirs(SORTIE, exist_ok=True)
rng = np.random.default_rng(20261213)


def ecrire_png(chemin, rgba):
    """rgba : tableau (h, w, 4) de 0..1 -> PNG 8 bits RGBA (écrit à la main : zlib + struct)"""
    a = (np.clip(rgba, 0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    h, w, _ = a.shape
    brut = b"".join(b"\x00" + a[y].tobytes() for y in range(h))

    def bloc(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
    png += bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b"")
    with open(chemin, "wb") as f:
        f.write(png)
    print("écrit", chemin, w, "x", h)


def bruit(h, w, fmin, fmax, anis=(1.0, 1.0), pente=1.0):
    """bruit périodique (raccordable) : bruit blanc filtré en bande dans l'espace des fréquences ;
    anis = (étirement en y, en x) : > 1 étire les formes dans cette direction (fréquences resserrées)"""
    blanc = rng.standard_normal((h, w))
    F = np.fft.fft2(blanc)
    fy = np.fft.fftfreq(h)[:, None] * h * anis[0]
    fx = np.fft.fftfreq(w)[None, :] * w * anis[1]
    f = np.sqrt(fx * fx + fy * fy)
    filtre = ((f >= fmin) & (f <= fmax)).astype(float) / np.maximum(f, 1.0) ** pente
    n = np.real(np.fft.ifft2(F * filtre))
    return n / (np.abs(n).max() + 1e-9)


def lissage(x, a, b):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def worley_f2f1(h, w, n_pts, warp=None):
    """distance F2 - F1 (Worley) périodique, en pixels ; warp = (dy, dx) déformation en pixels"""
    pts = rng.random((n_pts, 2)) * np.array([h, w])
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    if warp is not None:
        yy = yy + warp[0]
        xx = xx + warp[1]
    f1 = np.full((h, w), 1e9)
    f2 = np.full((h, w), 1e9)
    for (py, px) in pts:
        dy = np.abs(yy - py) % h
        dy = np.minimum(dy, h - dy)
        dx = np.abs(xx - px) % w
        dx = np.minimum(dx, w - dx)
        d = np.sqrt(dx * dx + dy * dy)
        plus_petit = d < f1
        f2 = np.where(plus_petit, f1, np.minimum(f2, d))
        f1 = np.where(plus_petit, d, f1)
    return f2 - f1


def rgba(intensite, alpha, teinte=(1.0, 1.0, 1.0)):
    h, w = intensite.shape
    out = np.zeros((h, w, 4))
    for k in range(3):
        out[..., k] = np.clip(intensite * teinte[k] + (1 - intensite) * 1.0, 0, 1)   # blanc teinté
    out[..., 3] = np.clip(alpha, 0, 1)
    return out


# 1) ONDES de la surface : lignes claires ondulantes (zéros d'un bruit en bande), 2 octaves
def ondes():
    N = 512
    a = bruit(N, N, 3, 7, pente=0.6)
    b = bruit(N, N, 8, 16, pente=0.6)
    l1 = np.exp(-(a / 0.045) ** 2)
    l2 = np.exp(-(b / 0.06) ** 2) * 0.55
    glint = np.clip(l1 + l2, 0, 1)
    # éclats plus forts par endroits (reflets du ciel / des lampes qui scintillent)
    m = lissage(bruit(N, N, 2, 4), 0.1, 0.7)
    alpha = glint * (0.45 + 0.55 * m)
    ecrire_png(os.path.join(SORTIE, "eau_ondes.png"), rgba(np.ones_like(alpha), alpha))


# 2) CAUSTIQUES du fond : réseau Worley déformé, lignes fines et brillantes
def caustiques():
    N = 512
    warp = (bruit(N, N, 2, 5) * 14.0, bruit(N, N, 2, 5) * 14.0)
    d = worley_f2f1(N, N, 34, warp)
    lignes = 1.0 - lissage(d, 0.0, 9.0)
    lignes = lignes ** 1.6
    noeuds = 1.0 - lissage(d, 0.0, 3.0)        # points plus vifs aux croisements
    alpha = np.clip(lignes * 0.85 + noeuds * 0.3, 0, 1)
    ecrire_png(os.path.join(SORTIE, "eau_caustiques.png"), rgba(np.ones_like(alpha), alpha))


# 3) LAME D'EAU : filets verticaux (bruit étiré en y), voile de fond léger, raccordable
def lame():
    H, W = 512, 256
    filets = bruit(H, W, 3, 60, anis=(6.0, 1.0), pente=0.8)     # formes très allongées en y (verticales)
    fins = bruit(H, W, 10, 110, anis=(5.0, 1.0), pente=0.5)
    f = 0.5 + 0.5 * filets
    clair = lissage(f, 0.45, 0.95) * 0.8 + lissage(0.5 + 0.5 * fins, 0.6, 1.0) * 0.45
    alpha = np.clip(0.16 + clair * 0.8, 0, 1)
    ecrire_png(os.path.join(SORTIE, "eau_lame.png"), rgba(np.ones_like(alpha), alpha))


# 4) JET LAMINAIRE : coeur brillant, bord doux, perles légères le long du jet (raccordable en U)
def jet():
    H, W = 64, 256
    v = (np.arange(H) + 0.5) / H * 2 - 1
    profil = np.exp(-(v / 0.28) ** 2) * 0.75 + np.exp(-(v / 0.62) ** 2) * 0.35
    rebord = np.exp(-((np.abs(v) - 0.55) / 0.12) ** 2) * 0.35       # liseré lumineux des bords (tube de verre)
    long = bruit(8, W, 2, 10, anis=(1.0, 1.0))[0]
    long = 0.82 + 0.18 * long
    alpha = np.clip((profil[:, None] + rebord[:, None]) * long[None, :], 0, 1)
    ecrire_png(os.path.join(SORTIE, "eau_jet.png"), rgba(np.ones_like(alpha), alpha))


def disque(N, r):
    y, x = np.mgrid[0:N, 0:N].astype(float)
    c = (N - 1) / 2
    return np.sqrt((x - c) ** 2 + (y - c) ** 2) / (N / 2), y, x


# 5) PARTICULES
def goutte():
    N = 128
    d, y, x = disque(N, 1)
    corps = 1 - lissage(d, 0.35, 0.9)                     # goutte pleine, bord doux
    bord = np.exp(-((d - 0.6) / 0.1) ** 2) * 0.25
    eclat = np.exp(-(((x - N * 0.4) ** 2 + (y - N * 0.38) ** 2) / (N * 0.08) ** 2))
    alpha = np.clip(corps * 0.8 + bord + eclat, 0, 1) * (1 - lissage(d, 0.85, 1.0))
    ecrire_png(os.path.join(SORTIE, "goutte.png"), rgba(np.ones_like(alpha), alpha))


def ecume():
    N = 128
    d, y, x = disque(N, 1)
    a = np.zeros((N, N))
    for _ in range(26):                      # petites bulles dans un nuage
        r = rng.uniform(0.04, 0.13) * N
        ang = rng.uniform(0, 2 * np.pi)
        rr = rng.uniform(0, 0.33) * N
        cx, cy = N / 2 + rr * np.cos(ang), N / 2 + rr * np.sin(ang)
        dd = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
        a = np.maximum(a, (1 - lissage(dd, 0.6, 1.0)) * 0.55 + np.exp(-((dd - 0.8) / 0.15) ** 2) * 0.45)
    alpha = np.clip(a, 0, 1) * (1 - lissage(d, 0.6, 1.0))
    ecrire_png(os.path.join(SORTIE, "ecume.png"), rgba(np.ones_like(alpha), alpha))


def brume():
    N = 128
    d, y, x = disque(N, 1)
    n = 0.5 + 0.5 * bruit(N, N, 1, 4, pente=1.5)
    alpha = np.clip((1 - lissage(d, 0.05, 1.0)) ** 1.5 * (0.55 + 0.45 * n), 0, 1) * 0.85
    ecrire_png(os.path.join(SORTIE, "brume.png"), rgba(np.ones_like(alpha), alpha))


if __name__ == "__main__":
    ondes()
    caustiques()
    lame()
    jet()
    goutte()
    ecume()
    brume()
