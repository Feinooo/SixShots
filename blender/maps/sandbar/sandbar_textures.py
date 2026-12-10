# Textures de la map SANDBAR, faites maison (numpy) : 6 images, 1024 x 1024, toutes répétables (bords raccord).
#   Sandbar_sable.png  sable : rides de vent très douces + grains        (16 studs par répétition, facteur x teinte)
#   Sandbar_roche.png  grès  : blocs de pierre (Voronoï étiré) + fissures (16 studs, facteur x teinte)
#   Sandbar_bois.png   planches de la promenade / tour / rampes : lames de 1 stud, joints, veinage, clous (8 studs)
#   Sandbar_peint.png  bardage peint à clins (lames horizontales de 1 stud) : familles corail / turquoise / jaune (8 studs)
#   Sandbar_eau.png    mer turquoise, crêtes de vagues cartoon (couleurs réelles, 48 studs)
#   Sandbar_deco.png   palette 4 x 4 cases unies (couleurs réelles) : blanc, herbe, feuilles, troncs, voiles, coque...
# Les 4 premières : fond BLANC + motif = facteur multiplicatif, la couleur vient de SurfaceAppearance.Color (comme
# GRIDLOCK : on règle la teinte en jeu sans réimporter). Les 2 dernières : couleurs dans l'image (teinte blanche).
# usage : python -I sandbar_textures.py <dossier_sortie>
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sortie = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "textures")
os.makedirs(sortie, exist_ok=True)

N = 1024
SS = 2
M = N * SS

def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)

def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)

def ecrire(nom, img_lin):
    # img_lin : (M, M, 3) linéaire -> réduction 2x (anti-crénelage) -> sRGB 8 bits -> PNG
    img = img_lin.reshape(N, SS, N, SS, 3).mean((1, 3))
    octets = (srgb(img) * 255 + 0.5).astype(np.uint8)
    import zlib, struct
    h, w, _ = octets.shape
    brut = b"".join(b"\x00" + octets[r].tobytes() for r in range(h))
    def bloc(t, data):
        c = struct.pack(">I", len(data)) + t + data
        return c + struct.pack(">I", zlib.crc32(t + data) & 0xFFFFFFFF)
    chemin = os.path.join(sortie, nom)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("écrit", chemin)

yy, xx = np.mgrid[0:M, 0:M].astype(np.float32) + 0.5
u = xx / M                      # 0..1 de gauche à droite
v = 1 - yy / M                  # 0..1 de bas en haut (v = 1 en haut de l'image, comme les UV)
TAU = 2 * np.pi

def bruit_periodique(rng, n, amp=1.0):
    # bruit de valeur répétable : grille n x n aléatoire, interpolation lissée avec bouclage
    g = rng.normal(0, 1, (n, n)).astype(np.float32)
    fx = u * n
    fy = v * n
    x0 = np.floor(fx).astype(int) % n
    y0 = np.floor(fy).astype(int) % n
    x1 = (x0 + 1) % n
    y1 = (y0 + 1) % n
    tx = fx - np.floor(fx)
    ty = fy - np.floor(fy)
    tx = tx * tx * (3 - 2 * tx)
    ty = ty * ty * (3 - 2 * ty)
    a = g[y0, x0] * (1 - tx) + g[y0, x1] * tx
    b = g[y1, x0] * (1 - tx) + g[y1, x1] * tx
    return (a * (1 - ty) + b * ty) * amp

def grain(rng, taille_px, amp):
    # grain fin en blocs de taille_px (travail), répétable
    n = M // taille_px
    g = rng.normal(0, amp, (n, n)).astype(np.float32)
    return np.kron(g, np.ones((taille_px, taille_px), np.float32))

# --------------------------------------------------------------------------------------------------------
# SABLE : rides de vent très douces (4 par stud... non : ~1 ride par 1,5 stud), grains clairs et foncés
# --------------------------------------------------------------------------------------------------------
def sable():
    rng = np.random.default_rng(21)
    # 16 studs par répétition ; rides ondulées (fréquences entières => raccord parfait)
    phase = 11 * v + 0.55 * np.sin(TAU * (2 * u + 0.2)) + 0.25 * np.sin(TAU * (3 * u + v + 0.6)) \
        + 0.12 * np.sin(TAU * (5 * u - 2 * v))
    r = 0.5 + 0.5 * np.sin(TAU * phase)
    rides = np.clip((r - 0.70) / 0.30, 0, 1) ** 1.5          # crête fine et douce
    base = 1.0 - 0.050 * rides + 0.018 * bruit_periodique(rng, 8) + 0.010 * bruit_periodique(rng, 32)
    base += grain(rng, 4, 0.012)
    # grains : petits points clairs / foncés
    for amp, nb in ((-0.10, 2600), (0.05, 1800)):
        px = rng.integers(0, M, nb)
        py = rng.integers(0, M, nb)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if dx * dx + dy * dy <= 4:
                    base[(py + dy) % M, (px + dx) % M] += amp * (1 - (dx * dx + dy * dy) / 6)
    img = lin(np.clip(base, 0, 1))[..., None] * np.ones(3, np.float32)
    ecrire("Sandbar_sable.png", img)

# --------------------------------------------------------------------------------------------------------
# ROCHE : blocs de grès (Voronoï répétable, étiré en largeur), fissures sombres, léger relief peint
# --------------------------------------------------------------------------------------------------------
def roche():
    rng = np.random.default_rng(5)
    # graines sur une grille décalée (pas deux graines trop proches = pas de cellule écrasée)
    gx, gy = 4, 7
    pts = []
    for i in range(gx):
        for j in range(gy):
            pts.append(((i + 0.5 + rng.uniform(-0.32, 0.32)) / gx, (j + 0.5 + rng.uniform(-0.30, 0.30) + 0.5 * (i % 2)) / gy % 1.0))
    pts = np.array(pts, np.float32)
    n = len(pts)
    ton = rng.uniform(0.90, 1.03, n).astype(np.float32)
    ETIRE = 1.0                                      # (la grille 4 x 7 donne déjà des blocs plus larges que hauts)
    F1 = np.full((M, M), 9.0, np.float32)
    F2 = np.full((M, M), 9.0, np.float32)
    idx = np.zeros((M, M), np.int32)
    vecx = np.zeros((M, M), np.float32)
    vecy = np.zeros((M, M), np.float32)
    for k, (px, py) in enumerate(pts):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                dx = (u - (px + ox)) / ETIRE
                dy = v - (py + oy)
                d = np.sqrt(dx * dx + dy * dy)
                plus_proche = d < F1
                F2 = np.where(plus_proche, F1, np.minimum(F2, d))
                idx = np.where(plus_proche, k, idx)
                vecx = np.where(plus_proche, dx, vecx)
                vecy = np.where(plus_proche, dy, vecy)
                F1 = np.where(plus_proche, d, F1)
    bord = F2 - F1
    w = 0.010
    fissure = np.clip(1 - bord / w, 0, 1)
    base = ton[idx]
    # faux relief : le haut de chaque bloc un peu plus clair, le bas un peu plus sombre (lumière d'en haut)
    base *= 1 + 0.06 * np.clip(-vecy / 0.08, -1, 1) * np.clip(bord / 0.05, 0, 1)
    base *= 1 - 0.05 * np.clip(1 - bord / 0.035, 0, 1)          # bords des blocs légèrement assombris
    base = base * (1 - 0.42 * fissure)
    base += 0.020 * bruit_periodique(rng, 16) + grain(rng, 8, 0.012)
    img = lin(np.clip(base, 0, 1))[..., None] * np.ones(3, np.float32)
    ecrire("Sandbar_roche.png", img)

# --------------------------------------------------------------------------------------------------------
# BOIS : lames de 1 stud (8 par répétition) le long de v, joints sombres, aboutages décalés, veinage, clous
# --------------------------------------------------------------------------------------------------------
def bois():
    rng = np.random.default_rng(9)
    NL = 8
    fu = u * NL
    lame = np.floor(fu).astype(int) % NL
    pos = fu - np.floor(fu)                         # 0..1 en travers de la lame
    ton = rng.uniform(0.86, 1.04, (NL, 4)).astype(np.float32)
    # aboutages : chaque lame est coupée en 2 ou 3 morceaux (v), décalés d'une lame à l'autre
    coupes = [np.sort(rng.choice([0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875], size=2, replace=False)) for _ in range(NL)]
    morceau = np.zeros((M, M), np.int32)
    d_coupe = np.full((M, M), 9.0, np.float32)
    for k in range(NL):
        m = lame == k
        c = coupes[k]
        vv = v[m]
        morceau[m] = (vv > c[0]).astype(int) + (vv > c[1]).astype(int)
        dd = np.minimum(np.abs(vv - c[0]), np.abs(vv - c[1]))
        dd = np.minimum(dd, np.minimum(vv, 1 - vv) + 0.0)     # le bord de la répétition est un aboutage aussi
        d_coupe[m] = dd
    base = ton[lame, morceau]
    # veinage le long de la lame
    vein = np.zeros((M, M), np.float32)
    for k in range(3):
        f = rng.uniform(40, 90)
        vein += np.sin(TAU * (np.round(f) * u + 0.8 * np.sin(TAU * (2 * v + rng.random())) + rng.random())) / (k + 1)
    base *= 1 + 0.025 * vein + 0.02 * bruit_periodique(rng, 24)
    # joints entre lames (sombres) + arrondi des bords
    J = 0.045
    joint = np.clip(1 - np.minimum(pos, 1 - pos) / J, 0, 1)
    base *= 1 - 0.50 * joint ** 1.5
    base *= 1 - 0.08 * np.clip(1 - np.minimum(pos, 1 - pos) / 0.16, 0, 1)
    # aboutages (fins traits sombres en travers)
    base *= 1 - 0.40 * np.clip(1 - d_coupe / 0.004, 0, 1)
    # clous : 2 par lame de chaque côté des aboutages
    for k in range(NL):
        for c in list(coupes[k]) + [0.0]:
            for dv in (-0.012, 0.012):
                for cu in (0.25, 0.75):
                    cx, cy = (k + cu) / NL, (c + dv) % 1.0
                    d = np.hypot((u - cx + 0.5) % 1 - 0.5, (v - cy + 0.5) % 1 - 0.5)
                    base *= 1 - 0.45 * np.clip(1 - d / 0.0042, 0, 1)
    base += grain(rng, 4, 0.010)
    img = lin(np.clip(base, 0, 1))[..., None] * np.ones(3, np.float32)
    ecrire("Sandbar_bois.png", img)

# --------------------------------------------------------------------------------------------------------
# BARDAGE PEINT À CLINS : lames horizontales de 1 stud (8 par répétition, le long de v), ombre sous chaque lame
# --------------------------------------------------------------------------------------------------------
def peint():
    rng = np.random.default_rng(13)
    NL = 8
    fv = v * NL
    pos = fv - np.floor(fv)                         # 0 en bas de la lame, 1 en haut
    lame = np.floor(fv).astype(int) % NL
    ton = rng.uniform(0.975, 1.0, NL).astype(np.float32)
    base = ton[lame].copy()
    # recouvrement : le bas de la lame du dessus fait une ombre fine sur le haut de celle du dessous
    base *= 1 - 0.30 * np.clip(1 - pos / 0.06, 0, 1) ** 1.2       # bord bas (ombre portée de la lame)
    base *= 1 - 0.10 * np.clip((pos - 0.80) / 0.20, 0, 1)          # haut de lame un peu dans l'ombre
    base *= 1 + 0.03 * np.clip(1 - np.abs(pos - 0.12) / 0.05, 0, 1)  # arête éclairée
    # peinture : très léger coup de pinceau horizontal
    pinceau = np.zeros((M, M), np.float32)
    for k in range(2):
        pinceau += np.sin(TAU * (round(rng.uniform(30, 60)) * v + 0.5 * np.sin(TAU * (rng.integers(1, 4) * u + rng.random()))))
    base *= 1 + 0.008 * pinceau + 0.012 * bruit_periodique(rng, 16)
    base += grain(rng, 4, 0.006)
    img = lin(np.clip(base, 0, 1))[..., None] * np.ones(3, np.float32)
    ecrire("Sandbar_peint.png", img)

# --------------------------------------------------------------------------------------------------------
# EAU : turquoise saturé, bandes plus claires / plus sombres, crêtes de vagues blanches courtes (cartoon)
# --------------------------------------------------------------------------------------------------------
def eau():
    rng = np.random.default_rng(3)
    fonce = lin(np.array([20, 168, 190], np.float32) / 255)
    clair = lin(np.array([70, 222, 226], np.float32) / 255)
    blanc = lin(np.array([236, 252, 252], np.float32) / 255)
    t = 0.5 + 0.35 * bruit_periodique(rng, 6) + 0.15 * bruit_periodique(rng, 12)
    t = np.clip(t, 0, 1)[..., None]
    img = fonce * (1 - t) + clair * t
    # crêtes : arcs courts le long de lignes ondulées
    phase = 14 * v + 0.6 * np.sin(TAU * (3 * u + 0.1)) + 0.3 * np.sin(TAU * (5 * u + 2 * v + 0.4))
    lignes = 0.5 + 0.5 * np.cos(TAU * phase)
    hach = bruit_periodique(rng, 20)
    crete = np.clip((lignes - 0.965) / 0.035, 0, 1) * np.clip((hach - 0.35) / 0.25, 0, 1)
    img = img * (1 - crete[..., None] * 0.85) + blanc * crete[..., None] * 0.85
    ecrire("Sandbar_eau.png", img)

# --------------------------------------------------------------------------------------------------------
# DECO : palette 4 x 4 cases unies (ordre = PALETTE de map_sandbar.py, ligne du haut = cases 0..3)
# --------------------------------------------------------------------------------------------------------
def deco():
    sys.dont_write_bytecode = True
    from map_sandbar import PALETTE
    img = np.zeros((M, M, 3), np.float32)
    C = M // 4
    for k, (_nom, rgb) in enumerate(PALETTE):
        col, lig = k % 4, k // 4            # case k : colonne k % 4, ligne k // 4 en partant du HAUT de l'image
        img[lig * C:(lig + 1) * C, col * C:(col + 1) * C] = lin(np.array(rgb, np.float32) / 255)
    ecrire("Sandbar_deco.png", img)

if __name__ == "__main__":
    for f in (sable, roche, bois, peint, eau, deco):
        f()
