# Textures de la map GRIDLOCK : quadrillage + croix aux intersections (famille visuelle des clips de référence).
# Chaque texture couvre 2 x 2 carreaux de 4 studs (8 studs), 1024 px => 128 px par stud.
# Fond BLANC + motif coloré = facteur multiplicatif : la couleur réelle vient de SurfaceAppearance.Color,
# donc on peut régler la teinte d'une famille en jeu sans réimporter la texture.
# Facteurs mesurés sur les clips (motif / fond, en linéaire) : sol (195,204,248), bleu (178,188,240), orange (225,201,199).
# usage : python -I map_gridlock_textures.py <dossier_sortie> <ffmpeg>
import sys, os, subprocess
import numpy as np

sortie, ff = sys.argv[1], sys.argv[2]
os.makedirs(sortie, exist_ok=True)

N = 1024          # taille finale
SS = 2            # sur-échantillonnage (anti-crénelage)
M = N * SS
TUILE = M // 2    # 2 x 2 carreaux

# proportions relevées sur les clips (par rapport au carreau)
TRAIT = 0.011     # épaisseur des lignes du quadrillage
CROIX = 0.200     # envergure de la croix (mesurée 0,20-0,22 du carreau sur les murs proches)
BRAS = 0.064      # épaisseur des bras de la croix
ARRONDI = 0.006   # coins des bras très légèrement adoucis

FAMILLES = {
    # nom : (facteur motif (sRGB), force des lignes (0..1, la croix = 1), variation par carreau)
    # sol renforcé après comparaison en jeu (2026-12-09) : croix et lignes trop pâles avec (195, 204, 248), 0.55
    "sol":    ((160, 176, 242), 0.75, 0.012),
    "bleu":   ((178, 188, 240), 0.60, 0.010),
    "orange": ((225, 201, 199), 0.60, 0.010),
    "mur":    ((198, 208, 248), 0.50, 0.010),
}

yy, xx = np.mgrid[0:M, 0:M].astype(np.float32) + 0.5
# distance (en fraction de carreau) à la ligne de quadrillage la plus proche, sur chaque axe
fx = (xx % TUILE) / TUILE
fy = (yy % TUILE) / TUILE
dx = np.minimum(fx, 1 - fx)
dy = np.minimum(fy, 1 - fy)

lignes = (dx < TRAIT / 2) | (dy < TRAIT / 2)

def bras(a, b):
    # rectangle arrondi : |a| <= CROIX/2, |b| <= BRAS/2, coins adoucis
    ea = np.maximum(np.abs(a) - (CROIX / 2 - ARRONDI), 0)
    eb = np.maximum(np.abs(b) - (BRAS / 2 - ARRONDI), 0)
    return np.hypot(ea, eb) <= ARRONDI

croix = bras(dx, dy) | bras(dy, dx)

rng = np.random.default_rng(7)
for nom, (facteur, forceLignes, variation) in FAMILLES.items():
    f = np.array(facteur, np.float32) / 255
    lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.clip(c, 0, 1), 1 / 2.4) - 0.055)
    fl = lin(f)
    # fond : très légère variation de valeur d'un carreau à l'autre (casse la répétition, invisible de loin)
    fond = np.ones((M, M, 3), np.float32)
    for i in range(2):
        for j in range(2):
            fond[j * TUILE:(j + 1) * TUILE, i * TUILE:(i + 1) * TUILE] *= 1 - rng.uniform(0, variation)
    # grain très fin (±0,4 %), en blocs de 8 px pour rester propre
    grain = rng.normal(0, 0.004, (M // 16, M // 16)).astype(np.float32)
    grain = np.kron(grain, np.ones((16, 16), np.float32))
    fond *= (1 + grain)[..., None]
    img = lin(np.clip(fond, 0, 1))
    motif = np.where(croix, 1.0, np.where(lignes, forceLignes, 0.0)).astype(np.float32)[..., None]
    img = img * (1 - motif) + img * fl * motif
    img = srgb(img)
    # réduction 2x (moyenne) = anti-crénelage
    img = img.reshape(N, SS, N, SS, 3).mean((1, 3))
    octets = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    chemin = os.path.join(sortie, "Gridlock_%s.png" % nom)
    subprocess.run([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (N, N), "-i", "-",
                    "-frames:v", "1", chemin], input=octets.tobytes(), check=True)
    print("écrit", chemin)
