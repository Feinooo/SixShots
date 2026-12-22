# Icônes blanches des boutons tactiles (téléphone) : tir, échange, glissade, recharge, menu, inspection.
# Dessin par distances (bords nets), 256 x 256, fond transparent. Usage : python icones_tactiles.py <dossier>
import sys, os, zlib, struct
import numpy as np

N, SS = 256, 3
M = N * SS
yy, xx = np.mgrid[0:M, 0:M]
X = (xx + 0.5) / M * 100.0
Y = (yy + 0.5) / M * 100.0

def capsule(a, b, r, r2=None):
    r2 = r if r2 is None else r2
    ax, ay = a; bx, by = b
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
    return np.hypot(X - ax - t * dx, Y - ay - t * dy) - (r + (r2 - r) * t)

def disque(c, r):
    return np.hypot(X - c[0], Y - c[1]) - r

def polygone(pts, arrondi=0.0):
    d = np.full(X.shape, 1e9); dedans = np.zeros(X.shape, bool)
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        d = np.minimum(d, capsule(a, b, 0))
        cond = (a[1] > Y) != (b[1] > Y)
        xi = (b[0] - a[0]) * (Y - a[1]) / ((b[1] - a[1]) if b[1] != a[1] else 1e-9) + a[0]
        dedans ^= cond & (X < xi)
    return np.where(dedans, -d, d) - arrondi

def tourner(pts, deg, c=(50, 50)):
    a = np.radians(deg); ca, sa = np.cos(a), np.sin(a)
    return [(c[0] + (x - c[0]) * ca - (y - c[1]) * sa, c[1] + (x - c[0]) * sa + (y - c[1]) * ca) for x, y in pts]

U = lambda *f: np.minimum.reduce(f)

def tir():
    # une balle penchée : ogive + douille + culot, séparés par un petit jour
    ogive = [(37, 42)] + [(50 - 13 * np.cos(t) , 42 - 30 * np.sin(t) ** 1.0) for t in np.linspace(0, np.pi, 40)][1:-1] + [(63, 42)]
    ogive = [(x, y) for x, y in ogive]
    douille = [(37, 47), (63, 47), (63, 76), (37, 76)]
    culot = [(35, 81), (65, 81), (65, 86), (35, 86)]
    a = 42
    return U(polygone(tourner(ogive, a), 0.8), polygone(tourner(douille, a), 0.8), polygone(tourner(culot, a), 1.0))

def fleche(y, sens):
    x0, x1 = (18, 82) if sens > 0 else (82, 18)
    p = 15 * sens
    return U(capsule((x0, y), (x1 - 3 * sens, y), 4.6), capsule((x1 - 2 * sens, y), (x1 - p, y - 14), 4.6), capsule((x1 - 2 * sens, y), (x1 - p, y + 14), 4.6))

def echange():
    return U(fleche(33, 1), fleche(67, -1))

def glisse():
    # un personnage qui glisse vers la droite, penché en arrière, traits de vitesse derrière lui
    return U(
        disque((41, 21), 9.2),
        capsule((40, 40), (53, 62), 7.6, 7.0),          # buste
        capsule((53, 63), (86, 72), 6.2, 4.6),          # jambe tendue devant
        capsule((54, 62), (68, 48), 6.0, 5.4), capsule((68, 48), (76, 61), 5.4, 4.4),  # jambe pliée
        capsule((41, 40), (58, 42), 4.4, 3.8),          # bras devant
        capsule((38, 42), (27, 58), 4.4, 3.8), capsule((27, 58), (33, 70), 3.8, 3.4),  # bras au sol
        capsule((18, 84), (90, 84), 3.2),               # le sol
        capsule((6, 34), (22, 34), 2.8), capsule((10, 48), (20, 48), 2.8), capsule((4, 62), (16, 62), 2.8))

def recharge():
    # flèche ronde
    r, e = 29, 5.2
    ang = np.degrees(np.arctan2(Y - 50, X - 50))
    a0, a1 = -20, 268      # l'arc va de a0 à a1 (sens horaire à l'écran), l'ouverture est en haut à droite
    rel = (ang - a0) % 360
    arc = np.where(rel <= (a1 - a0), np.abs(np.hypot(X - 50, Y - 50) - r) - e, 1e9)
    bout = (50 + r * np.cos(np.radians(a0)), 50 + r * np.sin(np.radians(a0)))
    fin = (50 + r * np.cos(np.radians(a1)), 50 + r * np.sin(np.radians(a1)))
    pointe = [(fin[0] - 2, fin[1] - 17), (fin[0] + 21, fin[1]), (fin[0] - 2, fin[1] + 17)]
    return U(arc, disque(bout, e), polygone(pointe, 1.6))

def menu():
    return U(capsule((22, 29), (78, 29), 5.2), capsule((22, 50), (78, 50), 5.2), capsule((22, 71), (78, 71), 5.2))

def inspecte():
    # un oeil : on regarde son arme (amande = croisement de deux grands cercles)
    h, r = 27.0, 0.0
    l = 40.0
    r = (l * l + h * h) / (2 * h)
    amande = np.maximum(disque((50, 50 + r - h), r), disque((50, 50 - r + h), r))
    contour = np.abs(amande + 4.4) - 4.4
    pupille = np.maximum(disque((50, 50), 13.5), -disque((55.5, 44.5), 4.6))
    return U(contour, pupille)

def png(chemin, d):
    px = 100.0 / M
    a = np.clip(0.5 - d / px, 0, 1).reshape(N, SS, N, SS).mean(axis=(1, 3))
    img = np.full((N, N, 4), 255, np.uint8)
    img[..., 3] = np.round(a * 255).astype(np.uint8)
    brut = b"".join(b"\0" + img[i].tobytes() for i in range(N))
    bloc = lambda t, c: struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c) & 0xffffffff)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    return a

if __name__ == "__main__":
    dossier = sys.argv[1]
    os.makedirs(dossier, exist_ok=True)
    formes = [("tir", tir), ("echange", echange), ("glisse", glisse), ("recharge", recharge), ("menu", menu), ("inspecte", inspecte)]
    planche = []
    for nom, f in formes:
        planche.append(png(os.path.join(dossier, "tactile_" + nom + ".png"), f()))
    if len(sys.argv) > 2:  # planche de contrôle sur fond sombre
        g = np.concatenate(planche, axis=1)
        v = (45 + 210 * g).astype(np.uint8)
        h, w = v.shape
        brut = b"".join(b"\0" + v[i].tobytes() for i in range(h))
        bloc = lambda t, c: struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c) & 0xffffffff)
        open(sys.argv[2], "wb").write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
