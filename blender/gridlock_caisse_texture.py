# Texture des CAISSES de la map GRIDLOCK : caisses en bois peint orange (cadre cloué + planches), 4 variantes
# dans un atlas 2 x 2 (chaque variante = une face de caisse de 4 x 4 studs, 512 px => 128 px par stud, comme
# les textures quadrillées). Couleurs RÉELLES dans l'image (SurfaceAppearance.Color reste blanc) pour que les
# clous restent gris acier. + carte de relief (normal map OpenGL, vert = haut) : rainures entre planches,
# joints du cadre, veinage léger, têtes de clous.
# Le cadre fait 0,15 de la face = CADRE 0,6 / 4 de map_gridlock.py (le panneau en retrait du modèle tombe pile
# sur le panneau de planches de la texture).
# usage : python -I gridlock_caisse_texture.py <dossier_sortie> <ffmpeg>
import sys, os, subprocess
import numpy as np

sortie, ff = sys.argv[1], sys.argv[2]
os.makedirs(sortie, exist_ok=True)

V = 512           # taille finale d'une variante
SS = 2            # sur-échantillonnage
W = V * SS        # taille de travail d'une variante
F = 0.15          # largeur du cadre (fraction de la face)
rng = np.random.default_rng(11)

lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.clip(c, 0, 1), 1 / 2.4) - 0.055)

# orange de la map (mesuré en jeu sur les blocs orange : ~ 250,119,37), bois peint un peu plus chaud
ORANGE = lin(np.array([248, 124, 40], np.float32) / 255)
CLOU = lin(np.array([118, 108, 100], np.float32) / 255)

# u = colonne (gauche -> droite), v = 1 en haut de l'image
yy, xx = np.mgrid[0:W, 0:W].astype(np.float32) + 0.5
u = xx / W
v = 1 - yy / W
px = 1.0 / W

def lisse(a, n):
    # flou boîte séparable (n px) le long des colonnes
    k = np.ones(n, np.float32) / n
    return np.apply_along_axis(lambda r: np.convolve(np.pad(r, n, mode="wrap"), k, "same")[n:-n], 1, a)

def veinage(long_axe):
    # veinage = bruit étiré dans le sens du bois (long_axe 0 : le long de u, 1 : le long de v)
    base = rng.normal(0, 1, (W // 4, 24)).astype(np.float32)
    fin = rng.normal(0, 1, (W // 2, 48)).astype(np.float32)
    def etirer(b):
        r, c = b.shape
        # interpolation linéaire le long de l'axe du bois, répétition en travers
        xs = np.linspace(0, c - 1, W)
        i0 = np.floor(xs).astype(int); i1 = np.minimum(i0 + 1, c - 1); t = xs - i0
        e = b[:, i0] * (1 - t) + b[:, i1] * t
        e = np.repeat(e, W // r, axis=0)
        return e
    g = 0.65 * etirer(base) + 0.35 * etirer(fin)
    g = lisse(g.T, 3).T          # adoucit en travers du bois
    g /= g.std() + 1e-6
    return g if long_axe == 0 else g.T

def variante(nb_planches, teinte, diagonale, graine):
    r = np.random.default_rng(graine)
    img = np.zeros((W, W, 3), np.float32)
    haut = np.zeros((W, W), np.float32)     # relief (en px de travail)
    ao = np.ones((W, W), np.float32)

    cadre_v = (u < F) | (u > 1 - F)
    cadre_h = ~cadre_v & ((v < F) | (v > 1 - F))
    panneau = ~cadre_v & ~cadre_h

    # --- planches du panneau ---
    hp = (1 - 2 * F) / nb_planches
    idx = np.clip(np.floor((v - F) / hp), 0, nb_planches - 1)
    pos = (v - F) - idx * hp                # position dans la planche (0 en bas)
    d_joint = np.minimum(pos, hp - pos)     # distance au joint le plus proche
    valeurs = r.uniform(0.93, 1.04, nb_planches + 4)
    teintes = [(1.0, 1 + r.uniform(-0.05, 0.05), 1 + r.uniform(-0.10, 0.10)) for _ in range(nb_planches + 4)]
    g_h = veinage(0)
    g_v = veinage(1)

    def couleur_planche(k, grain):
        c = ORANGE * teinte * np.array(teintes[k], np.float32) * valeurs[k]
        return c[None, None, :] * (1 + 0.035 * grain)[..., None]

    for k in range(nb_planches):
        m = panneau & (idx == k)
        img[m] = couleur_planche(k, g_h)[m]
    # rainure entre planches + arrondi des bords de planche
    J = 3.0 * px * SS
    rain = panneau & (d_joint < J)
    haut[panneau] -= 3.2 * np.clip(1 - d_joint[panneau] / (J * 2.2), 0, 1) ** 2
    img[rain] *= 0.55

    # --- cadre : montants (verticaux, pleine hauteur) + traverses (horizontales entre les montants) ---
    for k, m in ((nb_planches, cadre_v & (u < F)), (nb_planches + 1, cadre_v & (u > 1 - F))):
        img[m] = (couleur_planche(k, g_v) * 0.93)[m]
    for k, m in ((nb_planches + 2, cadre_h & (v < F)), (nb_planches + 3, cadre_h & (v > 1 - F))):
        img[m] = (couleur_planche(k, g_h) * 0.95)[m]
    # joints montant / traverse
    for x0 in (F, 1 - F):
        j = (np.abs(u - x0) < J) & ((v < F) | (v > 1 - F))
        img[j] *= 0.62
        haut[j] -= 2.6
    # bord extérieur de la caisse et bord intérieur du cadre (le modèle a un vrai retrait) : ombre douce
    d_bord = np.minimum.reduce([u, 1 - u, v, 1 - v])
    ao *= 1 - 0.07 * np.clip(1 - d_bord / (10 * px * SS), 0, 1)
    d_cadre = np.minimum.reduce([u - F, 1 - F - u, v - F, 1 - F - v])
    ao[panneau] *= (1 - 0.13 * np.clip(1 - d_cadre / (22 * px * SS), 0, 1) ** 1.5)[panneau]

    # --- diagonale de renfort (une variante) : planche posée sur le panneau, du bas-gauche au haut-droit ---
    if diagonale:
        a = np.array([F, F]); b = np.array([1 - F, 1 - F])
        dvec = (b - a) / np.linalg.norm(b - a)
        nrm = np.array([-dvec[1], dvec[0]])
        dist = (u - a[0]) * nrm[0] + (v - a[1]) * nrm[1]
        larg = 0.075
        diag = panneau & (np.abs(dist) < larg)
        img[diag] = (couleur_planche(nb_planches + 2, g_h * 0.6 + g_v * 0.4) * 0.97)[diag]
        haut[diag] = 0
        # ombre portée sous la diagonale (côté bas-droit) + bords
        omb = panneau & (dist < -larg) & (dist > -larg - 0.025)
        ao[omb] *= (0.80 + 0.20 * np.clip((-larg - dist[omb]) / 0.025, 0, 1))
        bordd = panneau & (np.abs(np.abs(dist) - larg) < J)
        img[bordd] *= 0.7
        haut[diag] += 2.4

    # --- clous (têtes d'acier) ---
    # 2 clous à chaque coin (montant) + 1 sur chaque traverse près des joints : discret, comme une vraie caisse
    clous = []
    for cu in (F / 2, 1 - F / 2):
        clous += [(cu, F / 2), (cu, 1 - F / 2)]
        if nb_planches >= 4:
            clous += [(cu, 0.5)]
    for cv in (F / 2, 1 - F / 2):
        clous += [(F + 0.07, cv), (1 - F - 0.07, cv)]
    R = 0.0085
    for (cu, cv) in clous:
        cu += r.uniform(-0.006, 0.006); cv += r.uniform(-0.006, 0.006)
        d = np.hypot(u - cu, v - cv)
        m = d < R
        dome = np.sqrt(np.clip(1 - (d / R) ** 2, 0, 1))
        # éclairage figé du dôme : haut-gauche clair
        lum = 0.75 + 0.45 * np.clip(((cu - u) + (v - cv)) / R, -1, 1) * dome
        img[m] = (CLOU[None, :] * lum[m][:, None])
        haut[m] += 2.0 * dome[m]
        # petite ombre autour de la tête
        o = (d >= R) & (d < R * 1.6)
        ao[o] *= 0.88 + 0.12 * ((d[o] - R) / (R * 0.6))
        # usure de peinture autour du clou (un peu plus clair)
        w_ = (d >= R * 1.6) & (d < R * 2.6)
        img[w_] *= 1.025

    img *= ao[..., None]
    haut += 0.10 * (g_h * (~cadre_v) + g_v * cadre_v)     # veinage dans le relief
    return img, haut

VARIANTES = [
    (4, np.array([1.00, 1.00, 1.00], np.float32), False, 101),   # A : 4 planches
    (3, np.array([1.00, 0.95, 0.92], np.float32), False, 202),   # B : 3 larges planches, un peu plus rouge
    (4, np.array([1.00, 1.02, 1.04], np.float32), True, 303),    # C : 4 planches + diagonale de renfort
    (5, np.array([1.01, 1.04, 1.00], np.float32), False, 404),   # D : 5 planches étroites, un peu plus jaune
]

atlas = np.zeros((2 * V, 2 * V, 3), np.float32)
normale = np.zeros((2 * V, 2 * V, 3), np.float32)
for k, (nb, teinte, diag, graine) in enumerate(VARIANTES):
    img, haut = variante(nb, teinte, diag, graine)
    # normale depuis le relief (gradient en px de travail)
    dz_du = np.gradient(haut, axis=1)
    dz_dr = np.gradient(haut, axis=0)       # lignes vers le bas = v décroissant
    force = 0.55
    n = np.stack([-dz_du * force, dz_dr * force, np.ones_like(haut)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    img = srgb(np.clip(img, 0, 1)).reshape(V, SS, V, SS, 3).mean((1, 3))
    n = n.reshape(V, SS, V, SS, 3).mean((1, 3))
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    # atlas : variante k en colonne k % 2, ligne (k // 2) en partant du BAS de l'image (v = 0 en bas)
    c0 = (k % 2) * V
    r0 = (1 - k // 2) * V
    atlas[r0:r0 + V, c0:c0 + V] = img
    normale[r0:r0 + V, c0:c0 + V] = n * 0.5 + 0.5

for nom, data in (("Gridlock_caisse.png", atlas), ("Gridlock_caisse_normal.png", normale)):
    octets = (np.clip(data, 0, 1) * 255 + 0.5).astype(np.uint8)
    chemin = os.path.join(sortie, nom)
    subprocess.run([ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (2 * V, 2 * V),
                    "-i", "-", "-frames:v", "1", chemin], input=octets.tobytes(), check=True)
    print("écrit", chemin)
