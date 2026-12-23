# Icônes blanches du tableau des joueurs du serveur (lobby) : étoile de niveau, ordinateur, téléphone, manette, joueurs.
# Dessin par distances (bords nets), 128 x 128, fond transparent, teintées dans le jeu (ImageColor3).
# Usage : python icones_serveur.py <dossier>
import sys, os, zlib, struct
import numpy as np

N, SS = 128, 4
M = N * SS
yy, xx = np.mgrid[0:M, 0:M]
X = (xx + 0.5) / M * 100.0
Y = (yy + 0.5) / M * 100.0

def capsule(a, b, r):
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    return np.hypot(X - ax - t * dx, Y - ay - t * dy) - r

def disque(c, r):
    return np.hypot(X - c[0], Y - c[1]) - r

def rect(x0, y0, x1, y1, r):
    cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    qx, qy = np.abs(X - cx) - hx, np.abs(Y - cy) - hy
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

def polygone(pts, arrondi=0.0):
    d = np.full(X.shape, 1e9); dedans = np.zeros(X.shape, bool)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        d = np.minimum(d, capsule(a, b, 0))
        cond = (a[1] > Y) != (b[1] > Y)
        xi = (b[0] - a[0]) * (Y - a[1]) / ((b[1] - a[1]) if b[1] != a[1] else 1e-9) + a[0]
        dedans ^= cond & (X < xi)
    return np.where(dedans, -d, d) - arrondi

U = lambda *f: np.minimum.reduce(f)      # réunion
MOINS = lambda a, b: np.maximum(a, -b)   # a sans b

def etoile():
    # cinq branches larges et rondes : un nombre à deux chiffres tient au milieu
    pts = []
    for i in range(10):
        r = 42 if i % 2 == 0 else 26.5
        t = np.radians(-90 + 36 * i)
        pts.append((50 + r * np.cos(t), 53 + r * np.sin(t)))
    return polygone(pts, 5.5)

def ordinateur():
    ecran = MOINS(rect(8, 16, 92, 70, 7), rect(16, 24, 84, 62, 2.5))
    return U(ecran, rect(43, 68, 57, 82, 1), rect(28, 80, 72, 88, 4))

def telephone():
    return MOINS(MOINS(rect(27, 6, 73, 94, 9), rect(34, 18, 66, 76, 2)), disque((50, 85), 3.6))

def manette():
    corps = U(capsule((30, 44), (70, 44), 20), capsule((22, 50), (17, 70), 11.5), capsule((78, 50), (83, 70), 11.5))
    croix = U(rect(23, 40.8, 41, 47.2, 1.5), rect(28.8, 35, 35.2, 53, 1.5))
    return MOINS(corps, U(croix, disque((64, 50), 4.4), disque((73, 39), 4.4)))

def joueurs():
    devant = U(disque((38, 34), 15), np.maximum(rect(12, 54, 64, 110, 22), Y - 86))
    derriere = U(disque((68, 32), 12.5), np.maximum(rect(48, 50, 91, 110, 19), Y - 80))
    return U(devant, MOINS(derriere, devant - 5))

def png(chemin, d):
    a = np.clip(0.5 - d * M / 100.0, 0, 1)
    a = a.reshape(N, SS, N, SS).mean(axis=(1, 3))
    img = np.full((N, N, 4), 255, np.uint8)
    img[..., 3] = np.round(a * 255).astype(np.uint8)
    brut = b"".join(b"\0" + img[y].tobytes() for y in range(N))
    bloc = lambda t, c: struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c) & 0xffffffff)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))

if __name__ == "__main__":
    dossier = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    for nom, f in dict(etoile=etoile, ordinateur=ordinateur, telephone=telephone, manette=manette, joueurs=joueurs).items():
        png(os.path.join(dossier, "serveur_" + nom + ".png"), f())
        print("ok", nom)
