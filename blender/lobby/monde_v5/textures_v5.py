# LOBBY v5 — textures NEUVES du lobby (faites maison, numpy) : terrazzo clair du sol, chêne clair des lattes,
# champagne brossé. Toutes RACCORDABLES (le motif se répète sans couture).
# Lancement (python de Blender, avec numpy) :
#   "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I textures_v5.py
# Sortie : blender/lobby/monde_v5/textures/LV5_*.png
import os, struct, zlib
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SORTIE = os.path.join(ICI, "textures")


def ecrire_png(chemin, img):
    """img : tableau (h, w, 3) ou (h, w) en 0..255"""
    a = np.clip(np.asarray(img), 0, 255).astype(np.uint8)
    if a.ndim == 2:
        ct, a3 = 0, a
    else:
        ct, a3 = 2, a
    h, w = a.shape[:2]
    lignes = b"".join(b"\x00" + a3[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ct, 0, 0, 0))
    png += bloc(b"IDAT", zlib.compress(lignes, 9)) + bloc(b"IEND", b"")
    with open(chemin, "wb") as f:
        f.write(png)


def bruit_doux(n, echelle, graine):
    """bruit basse fréquence raccordable (somme de cosinus entiers)"""
    rng = np.random.default_rng(graine)
    y, x = np.mgrid[0:n, 0:n] / n
    out = np.zeros((n, n))
    for k in range(1, echelle + 1):
        for _ in range(3):
            fx, fy = rng.integers(-k, k + 1, 2)
            ph = rng.uniform(0, 2 * np.pi)
            out += np.cos(2 * np.pi * (fx * x + fy * y) + ph) / k
    return out / (np.abs(out).max() + 1e-9)


def terrazzo(n=1024, graine=7):
    """terrazzo clair à grain fin : une tuile = 16 x 16 studs (64 px par stud) ; éclats de 2 à 14 px"""
    rng = np.random.default_rng(graine)
    base = np.array([203.0, 202.0, 200.0])
    img = np.ones((n, n, 3)) * base
    img += bruit_doux(n, 3, graine)[..., None] * 3.0          # léger nuage dans la pâte
    rug = np.full((n, n), 150.0)                              # rugosité (0..255) : pâte polie
    couleurs = [((232, 231, 228), 0.38, 120), ((182, 183, 187), 0.26, 140), ((104, 108, 118), 0.08, 110),
                ((214, 204, 188), 0.18, 140), ((196, 176, 140), 0.06, 90), ((224, 220, 212), 0.04, 130)]
    poids = np.array([c[1] for c in couleurs])
    poids /= poids.sum()
    nb = 7000
    choix = rng.choice(len(couleurs), size=nb, p=poids)
    rayons = np.clip(rng.gamma(2.0, 1.4, size=nb), 1.0, 6.0)
    cx = rng.uniform(0, n, nb)
    cy = rng.uniform(0, n, nb)
    for i in range(nb):
        r = rayons[i]
        R = int(np.ceil(r * 1.4)) + 1
        ys = (np.arange(int(cy[i]) - R, int(cy[i]) + R + 1)) % n
        xs = (np.arange(int(cx[i]) - R, int(cx[i]) + R + 1)) % n
        dy = (np.arange(int(cy[i]) - R, int(cy[i]) + R + 1) - cy[i])[:, None]
        dx = (np.arange(int(cx[i]) - R, int(cx[i]) + R + 1) - cx[i])[None, :]
        # éclat anguleux : ellipse tournée + un peu de bruit d'angle
        a = rng.uniform(0, np.pi)
        e = rng.uniform(0.55, 1.0)
        u = dx * np.cos(a) + dy * np.sin(a)
        v = (-dx * np.sin(a) + dy * np.cos(a)) / e
        d = np.maximum(np.abs(u), np.abs(v)) * 0.55 + np.hypot(u, v) * 0.45
        m = np.clip(r - d + 0.5, 0, 1)
        if m.max() <= 0:
            continue
        c, _, rr = couleurs[choix[i]]
        c = np.array(c, float) + rng.normal(0, 4)
        bloc = img[np.ix_(ys, xs)]
        img[np.ix_(ys, xs)] = bloc * (1 - m[..., None]) + c * m[..., None]
        rb = rug[np.ix_(ys, xs)]
        rug[np.ix_(ys, xs)] = rb * (1 - m) + rr * m
    return img, rug


def bois(n=512, graine=11):
    """chêne clair : fil vertical (les lattes sont verticales), une tuile = 4 x 4 studs"""
    rng = np.random.default_rng(graine)
    y, x = np.mgrid[0:n, 0:n] / n
    base = np.array([198.0, 158.0, 114.0])
    fil = np.zeros((n, n))
    for k in range(1, 40):
        f = rng.integers(8, 90)
        ph = rng.uniform(0, 2 * np.pi)
        ond = 0.015 * np.sin(2 * np.pi * (rng.integers(1, 4) * y) + rng.uniform(0, 6.3))
        fil += np.sin(2 * np.pi * f * (x + ond) + ph) * rng.uniform(0.2, 1.0) / (1 + k * 0.08)
    fil /= np.abs(fil).max()
    veines = np.clip(fil, 0.55, 1.0) - 0.55                 # veines plus sombres, fines
    nuage = bruit_doux(n, 4, graine)
    img = base[None, None, :] * (1 + 0.05 * nuage[..., None]) - veines[..., None] * np.array([70, 62, 52]) \
        + fil[..., None] * 4.0
    return img


def brosse(n=512, graine=5, couleur=(205, 175, 125)):
    """métal brossé (fils horizontaux) : couleur + rugosité"""
    rng = np.random.default_rng(graine)
    lignes = rng.normal(0, 1, (n, 1))
    lignes = np.convolve(lignes[:, 0], np.ones(3) / 3, mode="same")[:, None]
    fils = np.tile(lignes, (1, n))
    fils += rng.normal(0, 0.35, (n, n))
    img = np.array(couleur, float)[None, None, :] * (1 + 0.05 * fils[..., None])
    rug = 95 + 22 * fils
    return img, rug


if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    t, r = terrazzo()
    ecrire_png(os.path.join(SORTIE, "LV5_terrazzo_couleur.png"), t)
    ecrire_png(os.path.join(SORTIE, "LV5_terrazzo_rugosite.png"), r)
    ecrire_png(os.path.join(SORTIE, "LV5_bois_couleur.png"), bois())
    c, r = brosse()
    ecrire_png(os.path.join(SORTIE, "LV5_champagne_couleur.png"), c)
    ecrire_png(os.path.join(SORTIE, "LV5_champagne_rugosite.png"), r)
    print("ok", os.listdir(SORTIE))
