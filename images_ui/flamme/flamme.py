# Grosse flamme de la SÉRIE DE KILLS (StarterPlayerScripts.FlammeSerie) : 4 calques + 1 halo, dessinés maison.
# Calques blancs (teintés dans le jeu par ImageColor3 : une palette par palier de série) et superposés au même endroit :
#   flamme_bord (contour sombre), flamme_ext, flamme_mil, flamme_coeur ; flamme_halo = lueur ronde douce.
# Usage : python flamme.py <dossier>   (numpy ; 256 x 320, fond transparent)
import sys, os, zlib, struct
import numpy as np

L, H, SS = 256, 320, 4
ML, MH = L * SS, H * SS
yy, xx = np.mgrid[0:MH, 0:ML]
X = (xx + 0.5) / ML * 100.0          # repère du dessin : 100 x 125
Y = (yy + 0.5) / MH * 125.0

def bezier(p0, segs, n=26):
    pts = [p0]
    for a, b, c in segs:
        q = pts[-1]
        for i in range(1, n + 1):
            t = i / n
            u = 1 - t
            pts.append((u**3 * q[0] + 3*u*u*t * a[0] + 3*u*t*t * b[0] + t**3 * c[0],
                        u**3 * q[1] + 3*u*u*t * a[1] + 3*u*t*t * b[1] + t**3 * c[1]))
    return pts[:-1]

def distance(pts):                    # distance signée au contour (négative dedans)
    d = np.full(X.shape, 1e9, np.float32)
    dedans = np.zeros(X.shape, bool)
    for i in range(len(pts)):
        ax, ay = pts[i]
        bx, by = pts[(i + 1) % len(pts)]
        dx, dy = bx - ax, by - ay
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx*dx + dy*dy + 1e-9), 0, 1)
        d = np.minimum(d, np.hypot(X - ax - t*dx, Y - ay - t*dy))
        if ay != by:
            dedans ^= ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay) + ax)
    return np.where(dedans, -d, d)

EXT = bezier((50, 119), [
    ((26, 119), (9, 103), (9, 78)), ((9, 61), (17, 50), (23, 37)),        # ventre gauche, pointe de gauche
    ((24, 48), (28, 54), (35, 56)), ((31, 37), (40, 17), (60, 6)),        # creux, grande pointe
    ((56, 21), (62, 31), (70, 41)), ((74, 46), (77, 50), (78, 56)),       # flanc droit, petit creux
    ((81, 53), (83, 49), (83, 44)), ((90, 56), (93, 67), (92, 80)),       # petite pointe de droite
    ((91, 104), (74, 119), (50, 119))])
MIL = bezier((50, 117), [
    ((33, 117), (21, 105), (21, 88)), ((21, 77), (27, 67), (33, 58)),
    ((34, 66), (37, 71), (43, 73)), ((41, 57), (47, 43), (58, 33)),
    ((57, 45), (62, 53), (69, 61)), ((76, 69), (80, 78), (79, 89)),
    ((78, 106), (67, 117), (50, 117))])
COEUR = bezier((50, 115), [
    ((40, 115), (33, 107), (33, 98)), ((33, 88), (41, 81), (50, 67)),
    ((53, 78), (66, 86), (66, 99)), ((66, 109), (59, 115), (50, 115))])

def couvrir(d, marge=0.0):
    a = np.clip(0.5 - (d - marge) / (100.0 / ML), 0, 1)
    return a.reshape(H, SS, L, SS).mean(axis=(1, 3))

def png(chemin, alpha, gris=None):
    h, l = alpha.shape
    g = np.full((h, l), 255.0) if gris is None else gris
    img = np.dstack([g, g, g, alpha * 255]).clip(0, 255).round().astype(np.uint8)
    brut = b"".join(b"\0" + img[i].tobytes() for i in range(h))
    def bloc(t, c): return struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c))
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))

if __name__ == "__main__":
    dossier = sys.argv[1] if len(sys.argv) > 1 else "."
    ligne = np.linspace(0, 1, H)[:, None] * np.ones((1, L))
    dE = distance(EXT)
    aE, aM, aC = couvrir(dE), couvrir(distance(MIL)), couvrir(distance(COEUR))
    png(os.path.join(dossier, "flamme_bord.png"), couvrir(dE, 4.6))
    # léger dégradé : un peu plus sombre en bas (volume), les pointes restent vives
    png(os.path.join(dossier, "flamme_ext.png"), aE, 255 - 42 * np.clip((ligne - 0.45) / 0.5, 0, 1))
    png(os.path.join(dossier, "flamme_mil.png"), aM, 255 - 26 * np.clip((0.75 - ligne) / 0.5, 0, 1))
    png(os.path.join(dossier, "flamme_coeur.png"), aC)
    y, x = np.mgrid[0:256, 0:256]
    r = np.hypot(x - 127.5, y - 127.5) / 127.5
    png(os.path.join(dossier, "flamme_halo.png"), np.clip(1 - r, 0, 1) ** 2.2)
    # aperçu : une palette, sur fond sombre (contrôle, pas envoyé)
    def poser(fond, a, c): return fond * (1 - a[..., None]) + np.array(c, float) * a[..., None]
    im = np.full((H, L, 3), (40, 46, 60), float)
    for a, c in ((couvrir(dE, 4.6), (52, 14, 12)), (aE, (255, 84, 24)), (aM, (255, 176, 40)), (aC, (255, 246, 205))): im = poser(im, a, c)
    im = im.clip(0, 255).astype(np.uint8)
    def bloc(t, c): return struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c))
    with open(os.path.join(dossier, "apercu.png"), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", L, H, 8, 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(b"".join(b"\0" + im[i].tobytes() for i in range(H)), 9)) + bloc(b"IEND", b""))
