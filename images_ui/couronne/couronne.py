# Couronne du 1er (classement en jeu) : icône plate faite maison, 3 pointes fines terminées par une boule, un bandeau,
# une seule couleur d'or + un reflet clair, contour sombre. PNG transparent 256 x 192.
# Lancer : "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" -I couronne.py <sortie.png>
import sys, struct, zlib
import numpy as np

L, H, SS = 256, 192, 4           # taille finale, sur-échantillonnage (bords lisses)
OR = (255, 198, 34)
OR_CLAIR = (255, 232, 120)
OR_SOMBRE = (226, 150, 16)
BORD = (34, 24, 8)
EP = 9.0                         # épaisseur du contour (pixels finaux)

ys, xs = np.mgrid[0:H * SS, 0:L * SS].astype(np.float32)
xs = (xs + 0.5) / SS
ys = (ys + 0.5) / SS

def dans_poly(pts):
    pts = np.asarray(pts, np.float32)
    dedans = np.zeros(xs.shape, bool)
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]; xj, yj = pts[j]
        croise = ((yi > ys) != (yj > ys)) & (xs < (xj - xi) * (ys - yi) / (yj - yi + 1e-9) + xi)
        dedans ^= croise
        j = i
    return dedans

def dist_poly(pts):
    pts = np.asarray(pts, np.float32)
    d = np.full(xs.shape, 1e9, np.float32)
    for i in range(len(pts)):
        ax, ay = pts[i]; bx, by = pts[(i + 1) % len(pts)]
        vx, vy = bx - ax, by - ay
        t = np.clip(((xs - ax) * vx + (ys - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        d = np.minimum(d, np.hypot(xs - (ax + t * vx), ys - (ay + t * vy)))
    return d

def rect_arrondi(x0, y0, x1, y1, r, marge=0.0):
    x0 -= marge; y0 -= marge; x1 += marge; y1 += marge; r += marge
    cx = np.clip(xs, x0 + r, x1 - r); cy = np.clip(ys, y0 + r, y1 - r)
    return np.hypot(xs - cx, ys - cy) <= r

def disque(cx, cy, r):
    return np.hypot(xs - cx, ys - cy) <= r

# silhouette des pointes (le bas passe sous le bandeau)
POINTES = [(30, 140), (20, 58), (78, 104), (128, 34), (178, 104), (236, 58), (226, 140)]
BOULES = [(20, 50, 13), (128, 26, 14), (236, 50, 13)]
BANDEAU = (16, 126, 240, 168, 12)

pointes = dans_poly(POINTES)
contour = pointes | (dist_poly(POINTES) <= EP)
boules = np.zeros(xs.shape, bool)
for cx, cy, r in BOULES:
    boules |= disque(cx, cy, r)
    contour |= disque(cx, cy, r + EP)
bandeau = rect_arrondi(*BANDEAU)
contour |= rect_arrondi(*BANDEAU, marge=EP)

img = np.zeros(xs.shape + (4,), np.float32)
def peindre(masque, coul):
    img[masque, 0:3] = coul
    img[masque, 3] = 255
peindre(contour, BORD)
peindre(pointes, OR)
# reflet clair sur la moitié gauche de chaque pointe (une seule nuance, pas de dégradé)
reflet = dans_poly([(30, 136), (24, 74), (60, 110)]) | dans_poly([(84, 104), (128, 46), (118, 104)]) | dans_poly([(184, 104), (230, 74), (196, 110)])
peindre(reflet & pointes, OR_CLAIR)
peindre(boules, OR)
for cx, cy, r in BOULES:
    peindre(disque(cx - r * 0.3, cy - r * 0.3, r * 0.38), OR_CLAIR)
peindre(bandeau, OR_SOMBRE)
peindre(rect_arrondi(BANDEAU[0] + 8, BANDEAU[1] + 7, BANDEAU[2] - 8, BANDEAU[1] + 15, 4), OR)

# réduction (moyenne des sous-pixels, couleurs pondérées par l'opacité)
img = img.reshape(H, SS, L, SS, 4)
a = img[..., 3].mean(axis=(1, 3))
rgb = (img[..., 0:3] * img[..., 3:4]).sum(axis=(1, 3)) / np.maximum(img[..., 3:4].sum(axis=(1, 3)), 1e-6)
out = np.dstack([rgb, a]).clip(0, 255).astype(np.uint8)

def png(chemin, tab):
    h, w, _ = tab.shape
    brut = b"".join(b"\x00" + tab[y].tobytes() for y in range(h))
    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
png(sys.argv[1] if len(sys.argv) > 1 else "couronne.png", out)
print("ok", out.shape)
