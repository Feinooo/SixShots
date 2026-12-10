# Textures de la map SNOWGLOBE (place de village de Noël) : faites maison, numpy seul (PNG écrit à la main).
# 8 familles (une texture + une teinte chacune) :
#   neige  : blanc à peine bleuté, grain doux + paillettes (facteur : la teinte lavande vient de SurfaceAppearance.Color)
#   rouge  : bardage à clin horizontal (planches de 1 stud)            -> teinte rouge de Noël
#   vert   : planches verticales + couvre-joints                      -> teinte vert sapin
#   bois   : planches verticales en bois naturel (veinage, noeuds)    -> teinte miel
#   creme  : enduit (crépi lissé) très doux                           -> teinte crème
#   sapin  : rangées d'aiguilles en écailles (style cartoon)         -> teinte vert sapin
#   glace  : glace de patinoire (traces de patins, fines fêlures)    -> teinte bleu glace
#   deco   : ATLAS 8 x 8 cases de 128 px en VRAIES couleurs (teinte blanche) : aplats (Père Noël, boules, or...),
#            papiers cadeaux (dessus avec croix de ruban / côtés avec bande), fenêtres éclairées, portes,
#            vitrine du chalet, enseigne, rayures de sucre d'orge, écharpe, lanterne.
# Toutes les textures « monde » sont RACCORDABLES (périodiques) : répétées en coordonnées monde comme le
# quadrillage de GRIDLOCK. Taille 1024 x 1024 (+ 2 cartes de relief : planches et bois).
# usage : python -I snowglobe_textures.py <dossier_sortie>
import sys, os, zlib, struct
import numpy as np

sortie = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(sortie, exist_ok=True)
N = 1024
rng = np.random.default_rng(2026)

lin = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(np.clip(c, 0, 1), 1 / 2.4) - 0.055)


def ecrire_png(chemin, img):
    # img : float [0,1] (H, W, 3) en sRGB
    a = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, w = a.shape[:2]
    brut = b"".join(b"\x00" + a[r].tobytes() for r in range(h))
    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("écrit", chemin)


def bruit_periodique(n, echelle, graine, anis=(1.0, 1.0)):
    # bruit raccordable : bruit blanc filtré dans l'espace de Fourier (périodique par construction), écart-type 1
    r = np.random.default_rng(graine)
    b = r.normal(0, 1, (n, n))
    fy = np.fft.fftfreq(n)[:, None] * n * anis[1]
    fx = np.fft.fftfreq(n)[None, :] * n * anis[0]
    f = np.sqrt(fx ** 2 + fy ** 2)
    filtre = np.exp(-(f * echelle / n) ** 2 * 4.0)
    filtre[0, 0] = 0
    o = np.real(np.fft.ifft2(np.fft.fft2(b) * filtre))
    return o / (o.std() + 1e-9)


def normale_depuis_relief(h, force):
    # carte de relief (OpenGL, vert = haut) depuis une hauteur ; h[0] = haut de l'image
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * 0.5
    n = np.stack([-dx * force, -dy * force, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) + 0.5
U = xx / N            # 0 -> 1 de gauche à droite
V = 1 - yy / N        # 0 en bas -> 1 en haut (convention UV de Blender)

# ------------------------------------------------------------------------------------------------
# NEIGE : tuile de 16 studs (64 px / stud). Facteur presque blanc : ondulations douces bleutées, grain fin,
# rares paillettes. Volontairement très calme (le sol occupe la moitié de l'écran).
# ------------------------------------------------------------------------------------------------
def tex_neige():
    b1 = bruit_periodique(N, 90, 1)                    # grandes ondulations (congères)
    b2 = bruit_periodique(N, 22, 2)                    # grain moyen
    b3 = bruit_periodique(N, 4, 3)                     # grain fin
    v = 0.955 + 0.020 * b1 + 0.008 * b2 + 0.006 * b3
    # ombre douce bleutée dans les creux : un peu moins de rouge/vert que de bleu
    creux = np.clip(-b1, 0, None)
    img = np.stack([v - 0.012 * creux, v - 0.008 * creux, v + 0.002 * creux], -1)
    # paillettes : points isolés plus clairs (facteur 1)
    r = np.random.default_rng(4)
    for _ in range(420):
        cx, cy = r.uniform(0, N, 2)
        d = np.hypot(((xx - cx + N / 2) % N) - N / 2, ((yy - cy + N / 2) % N) - N / 2)
        m = d < 2.2
        img[m] = np.maximum(img[m], 0.995)
    return np.clip(img, 0, 1)

# ------------------------------------------------------------------------------------------------
# PLANCHES (rouge = bardage à clin horizontal ; tuile 8 studs = 8 planches de 128 px)
# ------------------------------------------------------------------------------------------------
def tex_clin():
    P = N // 8
    ligne = (yy % P) / P                               # 0 en haut de la planche -> 1 en bas
    k = (yy // P).astype(int)
    r = np.random.default_rng(5)
    val = r.uniform(0.95, 1.0, 8)[k]
    grain = 0.025 * bruit_periodique(N, 6, 6, anis=(0.08, 1.0))   # veinage étiré à l'horizontale
    v = val * (1.0 - 0.07 * ligne) + grain               # la planche s'assombrit vers le bas (recouvrement)
    rainure = ligne > 0.94
    v = np.where(rainure, 0.58 + 0.15 * (1 - (ligne - 0.94) / 0.06), v)
    v = np.where((ligne < 0.035), v * 1.03, v)           # petit reflet sur l'arête haute de la planche
    # joints verticaux décalés (bout à bout des planches), très discrets
    for kk in range(8):
        x0 = (kk * 389 + 131) % N
        m = (k == kk) & (np.abs(((xx - x0 + N / 2) % N) - N / 2) < 1.6)
        v = np.where(m, v * 0.80, v)
    haut = -6.0 * np.clip((ligne - 0.90) / 0.1, 0, 1) + 1.5 * (1 - ligne)
    img = np.repeat(np.clip(v, 0, 1)[..., None], 3, -1)
    return img, normale_depuis_relief(haut, 0.9)

# vert = planches verticales de 1 stud + couvre-joints (board and batten)
def tex_couvre_joints():
    P = N // 8
    col = (xx % P) / P
    k = (xx // P).astype(int)
    r = np.random.default_rng(7)
    val = r.uniform(0.95, 1.0, 8)[k]
    grain = 0.025 * bruit_periodique(N, 6, 8, anis=(1.0, 0.08))
    v = val + grain
    d = np.abs(col - 0.0)
    d = np.minimum(d, np.abs(col - 1.0))                # distance au joint (bords de la planche)
    latte = d < 0.11                                    # couvre-joint (0,22 stud de large)
    v = np.where(latte, 1.0 + 0.5 * grain, v)
    ombre = (d >= 0.11) & (d < 0.17)
    v = np.where(ombre, v * (0.72 + 0.28 * (d - 0.11) / 0.06), v)
    haut = np.where(latte, 3.0, 0.0) + 0.3 * grain
    img = np.repeat(np.clip(v, 0, 1)[..., None], 3, -1)
    return img, normale_depuis_relief(haut, 0.8)

# bois naturel : planches verticales de 1 stud, veinage, quelques noeuds, joints sombres
def tex_bois():
    P = N // 8
    col = (xx % P) / P
    k = (xx // P).astype(int)
    r = np.random.default_rng(9)
    val = r.uniform(0.90, 1.0, 8)[k]
    teinte = np.stack([np.ones(8), r.uniform(0.96, 1.02, 8), r.uniform(0.92, 1.04, 8)], -1)[k]
    g1 = bruit_periodique(N, 5, 10, anis=(1.0, 0.05))
    g2 = bruit_periodique(N, 2, 11, anis=(1.0, 0.12))
    v = val * (1 + 0.06 * g1 + 0.03 * g2)
    # noeuds
    for _ in range(9):
        cx, cy = r.uniform(0, N), r.uniform(0, N)
        cx = (np.floor(cx / P) + r.uniform(0.3, 0.7)) * P
        dd = np.hypot(((xx - cx + N / 2) % N) - N / 2, (((yy - cy + N / 2) % N) - N / 2) * 0.55)
        v = v * (1 - 0.30 * np.exp(-(dd / 7.0) ** 2)) * (1 - 0.06 * np.sin(dd / 2.2) * np.exp(-(dd / 18) ** 2))
    j = np.minimum(col, 1 - col)
    v = np.where(j < 0.025, v * 0.45, v)
    v = np.where((j >= 0.025) & (j < 0.06), v * 0.85, v)
    haut = np.where(j < 0.03, -4.0, 0.0) + 0.6 * g1
    img = np.clip(v[..., None] * teinte, 0, 1)
    return img, normale_depuis_relief(haut, 0.8)

# crème : enduit lissé, nuages très doux + petites marques de taloche
def tex_creme():
    b1 = bruit_periodique(N, 60, 12)
    b2 = bruit_periodique(N, 10, 13)
    b3 = bruit_periodique(N, 3, 14)
    v = 0.965 + 0.018 * b1 + 0.010 * b2 + 0.006 * b3
    return np.repeat(np.clip(v, 0, 1)[..., None], 3, -1)

# sapin : écailles d'aiguilles (rangées décalées), tuile 4 studs
def tex_sapin():
    R = 8                  # rangées par tuile
    C = 8                  # écailles par rangée
    hr = N / R
    lr = N / C
    rang = np.floor(yy / hr)
    decal = (rang % 2) * 0.5
    fx = ((xx / lr) + decal) % 1.0
    fy = (yy % hr) / hr                                   # 0 en haut de la rangée
    # écaille = demi-ellipse qui pend : plus claire en bas (pointes), sombre en haut (sous la rangée du dessus)
    dx = (fx - 0.5) * 2
    bord = 0.55 + 0.45 * np.sqrt(np.clip(1 - dx ** 2, 0, 1))   # bas de l'écaille (profil arrondi)
    dans = fy < bord
    t = np.clip(fy / bord, 0, 1)
    v = np.where(dans, 0.62 + 0.38 * t ** 1.4, 0.55)
    # aiguilles : fines stries obliques
    stries = 0.5 + 0.5 * np.sin((fx * 26 + fy * 7) * np.pi)
    v = v * (0.93 + 0.07 * stries)
    v = v * (1 + 0.04 * bruit_periodique(N, 8, 15))
    img = np.stack([v * 0.97, v, v * 0.96], -1)
    return np.clip(img, 0, 1)

# glace : base claire, traces de patins (arcs fins plus clairs), fêlures sombres très fines
def tex_glace():
    b1 = bruit_periodique(N, 80, 16)
    v = 0.93 + 0.02 * b1
    img = np.repeat(v[..., None], 3, -1).astype(np.float64)
    r = np.random.default_rng(17)
    for _ in range(70):                                  # traces de patins
        cx, cy = r.uniform(0, N, 2)
        rad = r.uniform(120, 520)
        a0 = r.uniform(0, 2 * np.pi); da = r.uniform(0.4, 1.4)
        dx = ((xx - cx + N / 2) % N) - N / 2
        dy = ((yy - cy + N / 2) % N) - N / 2
        d = np.abs(np.hypot(dx, dy) - rad)
        ang = (np.arctan2(dy, dx) - a0) % (2 * np.pi)
        m = (d < 1.1) & (ang < da)
        img[m] = np.minimum(1.0, img[m] + 0.05)
    for _ in range(10):                                  # fêlures (segments brisés)
        x, y = r.uniform(0, N, 2)
        a = r.uniform(0, 2 * np.pi)
        for _s in range(8):
            l = r.uniform(15, 40)
            x2, y2 = x + l * np.cos(a), y + l * np.sin(a)
            for t in np.linspace(0, 1, int(l)):
                px, py = int(x + (x2 - x) * t) % N, int(y + (y2 - y) * t) % N
                img[py, px] *= 0.86
            x, y = x2, y2
            a += r.uniform(-0.8, 0.8)
    return np.clip(img, 0, 1)

# ------------------------------------------------------------------------------------------------
# ATLAS DECO : 8 x 8 cases de 128 px, couleurs réelles (sRGB). Les cases doivent rester identiques aux noms
# de CASES dans map_snowglobe.py (copie ci-dessous, vérifiée à l'exécution).
# ------------------------------------------------------------------------------------------------
TEINTES = {
    # rangée 0
    "rouge": (206, 36, 48), "rouge_fonce": (150, 22, 34), "vert": (34, 128, 74), "vert_fonce": (22, 86, 52),
    "or": (226, 172, 62), "or_clair": (255, 212, 108), "blanc": (246, 248, 255), "noir": (36, 36, 44),
    # rangée 1
    "peau": (246, 200, 170), "joue": (240, 138, 128), "carotte": (248, 128, 30), "brun": (104, 64, 40),
    "argent": (200, 212, 228), "bleu": (52, 116, 220), "creme": (246, 234, 208), "gris": (120, 126, 140),
    # rangée 2 (ampoules : plus vives)
    "ampoule_rouge": (255, 60, 60), "ampoule_verte": (70, 236, 120), "ampoule_or": (255, 204, 84),
    "ampoule_bleue": (84, 172, 255), "lumiere": (255, 214, 134), "rose": (240, 120, 170), "violet": (150, 84, 206),
    "bleu_glace": (172, 216, 246),
}
CASES = {}
for i, n in enumerate(["rouge", "rouge_fonce", "vert", "vert_fonce", "or", "or_clair", "blanc", "noir"]):
    CASES[n] = (i, 0)
for i, n in enumerate(["peau", "joue", "carotte", "brun", "argent", "bleu", "creme", "gris"]):
    CASES[n] = (i, 1)
for i, n in enumerate(["ampoule_rouge", "ampoule_verte", "ampoule_or", "ampoule_bleue", "lumiere", "rose", "violet", "bleu_glace"]):
    CASES[n] = (i, 2)
EMBALLAGES = ["R", "V", "B", "O", "C", "S"]
for i, w in enumerate(EMBALLAGES):
    CASES["cadeau_%s_dessus" % w] = (i, 3)
    CASES["cadeau_%s_cote" % w] = (i, 4)
CASES["sucre_orge"] = (6, 3)
CASES["echarpe"] = (7, 3)
CASES["fenetre"] = (6, 4)
CASES["lanterne"] = (7, 4)
for i, n in enumerate(["porte_rouge", "porte_verte", "porte_bois", "vitrine", "enseigne_etoile", "enseigne_cadeau", "fenetre_atelier", "bois_fonce"]):
    CASES[n] = (i, 5)
TEINTES["bois_fonce"] = (120, 76, 46)
for _i, _n in enumerate(["pain_epice", "pain_epice_fenetre", "ecorce", "buche", "bonbon", "vitrine_jouets", "vitrine_sucres", "porte_chocolat"]):
    CASES[_n] = (_i, 6)
CASES["bande"] = (0, 7)

C = 128
atlas = np.zeros((N, N, 3), np.float64)
cy_, cx_ = np.mgrid[0:C, 0:C].astype(np.float64) + 0.5
A = cx_ / C            # 0 -> 1 gauche -> droite dans la case
B = 1 - cy_ / C        # 0 -> 1 bas -> haut dans la case
M = 0.06               # marge : le contenu « utile » est dans [M, 1-M] (les UV n'en sortent pas)
Ai = (A - M) / (1 - 2 * M)   # coordonnées dans la zone utile
Bi = (B - M) / (1 - 2 * M)

def c3(rgb):
    return np.array(rgb, np.float64) / 255

def poser(nom, img):
    c, r = CASES[nom]
    atlas[r * C:(r + 1) * C, c * C:(c + 1) * C] = img

def aplat(rgb):
    return np.ones((C, C, 3)) * c3(rgb)

for n, rgb in TEINTES.items():
    if n in CASES:
        poser(n, aplat(rgb))

# papiers cadeaux : (papier, motif, couleur motif, ruban)
PAPIERS = {
    "R": ((206, 36, 48), "fines", (236, 92, 96), (240, 190, 80)),       # rouge, rayures fines, ruban or
    "V": ((30, 132, 78), "flocons", (232, 246, 255), (214, 34, 46)),   # vert, flocons blancs, ruban rouge
    "B": ((246, 246, 250), "pois", (220, 40, 52), (36, 140, 80)),      # blanc à pois rouges, ruban vert
    "O": ((234, 182, 70), "losanges", (248, 214, 120), (200, 30, 44)), # or, losanges, ruban rouge
    "C": ((84, 160, 236), "etoiles", (246, 250, 255), (246, 248, 255)),# bleu ciel, étoiles blanches, ruban blanc
    "S": ((246, 246, 250), "rayures", (214, 38, 50), (36, 140, 80)),   # rayures rouge et blanc, ruban vert
}
LR = 0.16   # largeur du ruban (fraction de la face la plus grande de la boîte : les UV gardent les proportions)

def etoile5(a, b, cx, cy, r):
    # masque étoile à 5 branches
    ang = np.arctan2(b - cy, a - cx)
    d = np.hypot(a - cx, b - cy)
    k = (ang + np.pi / 2) % (2 * np.pi / 5) / (2 * np.pi / 5)
    lim = r * (0.45 + 0.55 * np.abs(1 - 2 * k) ** 1.6)
    return d < lim

def papier(w):
    fond, motif, cm, ruban = PAPIERS[w]
    img = aplat(fond)
    a, b = Ai * 4, Bi * 4                       # motif répété 4 fois dans la face
    fa, fb = a % 1, b % 1
    if motif == "fines":
        m = ((a + b) % 0.5) < 0.09
    elif motif == "pois":
        m = np.hypot(fa - 0.5, fb - 0.5) < 0.17
    elif motif == "flocons":
        d = np.hypot(fa - 0.5, fb - 0.5)
        ang = np.arctan2(fb - 0.5, fa - 0.5)
        m = (d < 0.26) & (np.abs(np.sin(3 * ang)) * d < 0.025) | (d < 0.05)
    elif motif == "losanges":
        m = (np.abs(fa - 0.5) + np.abs(fb - 0.5)) < 0.22
    elif motif == "etoiles":
        m = etoile5(fa, fb, 0.5, 0.5, 0.25)
    else:  # rayures
        m = ((a + b) % 1.0) < 0.5
    img[m] = c3(cm)
    return img, c3(ruban)

for w in EMBALLAGES:
    img, ruban = papier(w)
    # dessus : croix de ruban centrée + bordure de ruban plus sombre
    dessus = img.copy()
    bande_v = np.abs(Ai - 0.5) < LR / 2
    bande_h = np.abs(Bi - 0.5) < LR / 2
    dessus[bande_v | bande_h] = ruban
    bord = (np.abs(np.abs(Ai - 0.5) - LR / 2) < 0.012) | (np.abs(np.abs(Bi - 0.5) - LR / 2) < 0.012)
    dessus[bord & (bande_v | bande_h)] = ruban * 0.78
    poser("cadeau_%s_dessus" % w, dessus)
    cote = img.copy()
    cote[bande_v] = ruban
    cote[(np.abs(np.abs(Ai - 0.5) - LR / 2) < 0.012)] = ruban * 0.78
    poser("cadeau_%s_cote" % w, cote)

# sucre d'orge : rayures diagonales périodiques sur la zone utile (u autour, v le long) -> hélice continue
def rayures(c1, c2, n, larg):
    t = (Ai + Bi) * n
    img = aplat(c1)
    img[(t % 1.0) < larg] = c3(c2)
    fin = ((t + 0.5) % 1.0) < 0.07
    img[fin] = c3(c2) * 0.9 + c3(c1) * 0.1
    return img
poser("sucre_orge", rayures((248, 248, 252), (214, 30, 44), 2, 0.38))
poser("echarpe", rayures((214, 36, 48), (34, 128, 74), 3, 0.5))

# fenêtre éclairée : encadrement blanc, 4 carreaux chauds (plus clairs en bas), croisillon
def fenetre(cadre=(246, 246, 250), verre_haut=(255, 196, 96), verre_bas=(255, 232, 160), rideaux=True):
    img = aplat(cadre)
    dedans = (Ai > 0.10) & (Ai < 0.90) & (Bi > 0.10) & (Bi < 0.90)
    t = np.clip((Bi - 0.1) / 0.8, 0, 1)[..., None]
    verre = c3(verre_bas) * (1 - t) + c3(verre_haut) * t
    img = np.where(dedans[..., None], verre, img)
    if rideaux:
        r1 = dedans & (Ai < 0.10 + 0.12 * np.clip(1 - (Bi - 0.1) / 0.8, 0, 1) ** 0.5 + 0.03)
        r2 = dedans & (Ai > 0.90 - 0.12 * np.clip(1 - (Bi - 0.1) / 0.8, 0, 1) ** 0.5 - 0.03)
        img[r1 | r2] = c3((214, 40, 52))
    crois = dedans & ((np.abs(Ai - 0.5) < 0.035) | (np.abs(Bi - 0.55) < 0.035))
    img[crois] = c3(cadre)
    reflet = dedans & (np.abs((Ai - 0.25) - (Bi - 0.75) * 0.6) < 0.03) & (Bi > 0.6)
    img[reflet] = np.minimum(1, img[reflet] + 0.10)
    return img
poser("fenetre", fenetre())
poser("fenetre_atelier", fenetre(cadre=(246, 236, 210), rideaux=False))

# lanterne : cadre or, verre chaud lumineux, montants
def lanterne():
    img = aplat((226, 172, 62))
    dedans = (Ai > 0.14) & (Ai < 0.86) & (Bi > 0.10) & (Bi < 0.90)
    d = np.hypot((Ai - 0.5) * 1.2, (Bi - 0.45))
    lum = np.clip(1 - d * 1.4, 0, 1)[..., None]
    img = np.where(dedans[..., None], c3((255, 206, 110)) * (1 - lum) + c3((255, 246, 210)) * lum, img)
    return img
poser("lanterne", lanterne())

# portes : planches + cadre + poignée dorée + petite fenêtre en demi-lune
def porte(coul):
    img = aplat(np.array(coul) * 0.82)
    dedans = (Ai > 0.07) & (Ai < 0.93) & (Bi > 0.0) & (Bi < 0.95)
    img[dedans] = c3(coul)
    planche = dedans & ((Ai * 5) % 1 < 0.05)
    img[planche] = c3(coul) * 0.78
    traverse = dedans & ((np.abs(Bi - 0.22) < 0.025) | (np.abs(Bi - 0.62) < 0.025))
    img[traverse] = c3(coul) * 0.85
    lune = (np.hypot((Ai - 0.5) * 1.0, (Bi - 0.80) * 1.4) < 0.17) & (Bi > 0.80)
    img[lune] = c3((255, 214, 140))
    poignee = np.hypot(Ai - 0.80, (Bi - 0.45) * 0.8) < 0.035
    img[poignee] = c3((236, 186, 70))
    return img
poser("porte_rouge", porte((176, 30, 42)))
poser("porte_verte", porte((30, 110, 66)))
poser("porte_bois", porte((150, 96, 56)))

# vitrine du chalet : étagères en bois chargées (coeurs en pain d'épices, boules, bougies), fond chaud
def vitrine():
    img = aplat((92, 56, 34))
    fond = (Bi > 0.05) & (Bi < 0.95) & (Ai > 0.03) & (Ai < 0.97)
    img[fond] = c3((150, 92, 54))
    for e in (0.36, 0.68):
        img[np.abs(Bi - e) < 0.03] = c3((104, 62, 36))
    r = np.random.default_rng(21)
    for rang, b0 in ((0, 0.07), (1, 0.39), (2, 0.71)):
        for k in range(7):
            a0 = 0.08 + k * 0.135 + r.uniform(-0.02, 0.02)
            typ = (k + rang) % 3
            if typ == 0:     # coeur en pain d'épices glacé
                x = (Ai - a0) / 0.06; y = (Bi - b0 - 0.11) / 0.06
                m = (x ** 2 + (y - np.abs(x) ** 0.66) ** 2) < 1.0
                img[m] = c3((176, 104, 50))
                m2 = np.abs((x ** 2 + (y - np.abs(x) ** 0.66) ** 2) - 0.62) < 0.10
                img[m2] = c3((250, 246, 240))
            elif typ == 1:   # boule de Noël
                d = np.hypot(Ai - a0, (Bi - b0 - 0.10) * 1.0)
                coul = [(214, 36, 48), (236, 184, 70), (60, 130, 220)][(k + rang) % 3]
                img[d < 0.055] = c3(coul)
                img[(d < 0.018) & (Ai < a0) & (Bi > b0 + 0.11)] = c3((255, 255, 255))
                img[(np.abs(Ai - a0) < 0.01) & (Bi > b0 + 0.15) & (Bi < b0 + 0.18)] = c3((200, 200, 200))
            else:            # bougie + flamme
                img[(np.abs(Ai - a0) < 0.022) & (Bi > b0) & (Bi < b0 + 0.17)] = c3((246, 240, 226))
                f = np.hypot((Ai - a0) * 1.6, Bi - b0 - 0.21) < 0.03
                img[f] = c3((255, 200, 80))
    return img
poser("vitrine", vitrine())

# enseignes (sans texte) : panneau vert à liseré or + étoile dorée / paquet cadeau
def enseigne(symbole):
    img = aplat((226, 172, 62))
    dedans = (Ai > 0.06) & (Ai < 0.94) & (Bi > 0.10) & (Bi < 0.90)
    img[dedans] = c3((24, 104, 62))
    if symbole == "etoile":
        img[etoile5(Ai, Bi, 0.5, 0.50, 0.30)] = c3((255, 210, 90))
        img[etoile5(Ai, Bi, 0.5, 0.50, 0.17)] = c3((255, 236, 160))
    else:
        bo = (np.abs(Ai - 0.5) < 0.18) & (Bi > 0.22) & (Bi < 0.62)
        img[bo] = c3((214, 36, 48))
        img[(np.abs(Ai - 0.5) < 0.035) & (Bi > 0.22) & (Bi < 0.62)] = c3((255, 210, 90))
        img[(np.abs(Bi - 0.42) < 0.03) & (np.abs(Ai - 0.5) < 0.18)] = c3((255, 210, 90))
        for s in (-1, 1):
            nd = np.hypot((Ai - 0.5 - s * 0.08) * 1.0, (Bi - 0.68) * 1.6) < 0.075
            img[nd] = c3((255, 210, 90))
    return img
poser("enseigne_etoile", enseigne("etoile"))
poser("enseigne_cadeau", enseigne("cadeau"))

# pain d'épices : tuile raccordable (une case = un carreau de 4 x 4 studs de mur) : biscuit brun moucheté,
# un cordon de glace royale festonné en haut de la tuile (rangées de biscuits empilés), petits points de glace
def pain_epice():
    img = aplat((178, 104, 52))
    r = np.random.default_rng(31)
    b = bruit_periodique(C, 6, 32)
    img *= (1 + 0.05 * b)[..., None]
    for _ in range(60):
        x, y = r.uniform(0, 1, 2)
        d = np.hypot(((Ai - x + 0.5) % 1) - 0.5, ((Bi - y + 0.5) % 1) - 0.5)
        img[d < 0.012] = c3((140, 78, 36))
    # feston de glace : vague en haut de la tuile (b entre 0,86 et 0,96)
    vague = 0.90 + 0.035 * np.cos(Ai * 2 * np.pi * 4)
    gl = (Bi > vague - 0.03) & (Bi < vague + 0.03)
    img[gl] = c3((250, 246, 238))
    for k in range(4):
        d = np.hypot(Ai - (k + 0.5) / 4, (Bi - 0.78) * 1.0)
        img[d < 0.03] = c3((250, 246, 238))
    for k in range(3):
        d = np.hypot(Ai - (k + 1) / 4, (Bi - 0.40) * 1.0)
        img[d < 0.025] = c3((230, 60, 70)) if k % 2 == 0 else c3((70, 180, 90))
    return img
poser("pain_epice", pain_epice())
def pain_epice_fenetre():
    img = aplat((250, 246, 238))
    dedans = (Ai > 0.12) & (Ai < 0.88) & (Bi > 0.12) & (Bi < 0.88)
    t = np.clip((Bi - 0.12) / 0.76, 0, 1)[..., None]
    verre = c3((255, 236, 170)) * (1 - t) + c3((255, 184, 90)) * t
    img = np.where(dedans[..., None], verre, img)
    crois = dedans & ((np.abs(Ai - 0.5) < 0.04) | (np.abs(Bi - 0.5) < 0.04))
    img[crois] = c3((214, 36, 48))
    feston = (~dedans) & (np.hypot(((Ai * 6) % 1) - 0.5, (Bi - 0.04) * 6) < 0.35)
    img[feston] = c3((246, 236, 220))
    return img
poser("pain_epice_fenetre", pain_epice_fenetre())
def ecorce():
    img = aplat((112, 70, 42))
    b = bruit_periodique(C, 3, 33, anis=(1.0, 0.06))
    img *= (1 + 0.16 * b)[..., None]
    return img
poser("ecorce", ecorce())
def buche():
    d = np.hypot(Ai - 0.5, Bi - 0.5) * 2
    img = aplat((112, 70, 42))
    coeur = d < 0.86
    cer = 0.5 + 0.5 * np.cos(d * 2 * np.pi * 5)
    img[coeur] = (c3((226, 178, 118)) * (0.88 + 0.12 * cer[..., None]))[coeur]
    img[(d >= 0.86) & (d < 0.93)] = c3((176, 122, 74))
    return img
poser("buche", buche())
poser("bonbon", rayures((250, 250, 252), (232, 60, 120), 2, 0.4))
def etageres():
    img = aplat((92, 56, 34))
    fond = (Bi > 0.05) & (Bi < 0.95) & (Ai > 0.03) & (Ai < 0.97)
    img[fond] = c3((150, 92, 54))
    for e in (0.36, 0.68):
        img[np.abs(Bi - e) < 0.03] = c3((104, 62, 36))
    return img
def vitrine_jouets():
    # jouets en bois : cubes de couleur, tambours rouge et blanc, oursons
    img = etageres()
    for rang, b0 in ((0, 0.07), (1, 0.39), (2, 0.71)):
        for k in range(6):
            a0 = 0.10 + k * 0.16
            typ = (k + rang) % 3
            if typ == 0:     # cube
                coul = [(214, 36, 48), (60, 130, 220), (236, 184, 70), (40, 150, 90)][(k + 2 * rang) % 4]
                m = (np.abs(Ai - a0) < 0.05) & (Bi > b0) & (Bi < b0 + 0.11)
                img[m] = c3(coul)
                img[m & ((np.abs(Ai - a0) > 0.04) | (Bi > b0 + 0.10))] = c3((250, 246, 236))
            elif typ == 1:   # tambour
                m = (np.abs(Ai - a0) < 0.055) & (Bi > b0) & (Bi < b0 + 0.15)
                img[m] = c3((214, 36, 48))
                z = m & (np.abs(((Ai - a0) * 18 + (Bi - b0) * 12) % 2 - 1) < 0.3)
                img[z] = c3((246, 240, 226))
                img[m & ((Bi < b0 + 0.02) | (Bi > b0 + 0.13))] = c3((236, 184, 70))
            else:            # ourson
                br = c3((168, 108, 60))
                img[np.hypot(Ai - a0, (Bi - b0 - 0.06) * 1.0) < 0.05] = br
                img[np.hypot(Ai - a0, (Bi - b0 - 0.15)) < 0.036] = br
                for sg in (-1, 1):
                    img[np.hypot(Ai - a0 - sg * 0.03, Bi - b0 - 0.185) < 0.015] = br
                img[np.hypot(Ai - a0, Bi - b0 - 0.14) < 0.012] = c3((60, 36, 24))
    return img
poser("vitrine_jouets", vitrine_jouets())
def vitrine_sucres():
    # sucres d'orge et sucettes en spirale
    img = etageres()
    for rang, b0 in ((0, 0.07), (1, 0.39), (2, 0.71)):
        for k in range(7):
            a0 = 0.08 + k * 0.14
            if (k + rang) % 2 == 0:  # sucre d'orge (crosse)
                tige = (np.abs(Ai - a0) < 0.014) & (Bi > b0) & (Bi < b0 + 0.17)
                d = np.hypot(Ai - a0 - 0.03, Bi - b0 - 0.17)
                crosse = (np.abs(d - 0.03) < 0.014) & (Bi > b0 + 0.17)
                m = tige | crosse
                img[m] = c3((248, 248, 252))
                img[m & (((Bi * 60) % 2) < 1)] = c3((214, 30, 44))
            else:                    # sucette
                img[(np.abs(Ai - a0) < 0.006) & (Bi > b0) & (Bi < b0 + 0.12)] = c3((246, 240, 226))
                d = np.hypot(Ai - a0, Bi - b0 - 0.17)
                ang = np.arctan2(Bi - b0 - 0.17, Ai - a0)
                m = d < 0.055
                coul = [(232, 60, 120), (60, 190, 110), (236, 184, 70)][(k + rang) % 3]
                spir = ((d * 70 + ang * 1.2) % 2) < 1
                img[m] = c3((250, 250, 252))
                img[m & spir] = c3(coul)
    return img
poser("vitrine_sucres", vitrine_sucres())
def porte_chocolat():
    img = aplat((92, 52, 30))
    for k in range(3):
        for j in range(2):
            m = (np.abs(Ai - (0.27 + 0.46 * j)) < 0.17) & (np.abs(Bi - (0.2 + 0.29 * k)) < 0.11)
            img[m] = c3((112, 66, 38))
            img[m & ((Ai - (0.27 + 0.46 * j)) + (Bi - (0.2 + 0.29 * k)) > 0.1)] = c3((128, 78, 46))
    feston = np.hypot(((Ai * 5) % 1) - 0.5, (Bi - 0.97) * 5) < 0.42
    img[feston | (Bi > 0.95)] = c3((250, 246, 238))
    img[np.hypot(Ai - 0.84, Bi - 0.45) < 0.03] = c3((236, 184, 70))
    return img
poser("porte_chocolat", porte_chocolat())

# bande de patinoire : panneau blanc, grand flocon bleu glacier, plinthe verte soulignée d'or
def _dist_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    t = np.clip(((px - ax) * vx + (py - ay) * vy) / (vx * vx + vy * vy), 0, 1)
    return np.hypot(px - ax - t * vx, py - ay - t * vy)
def bande():
    img = aplat((244, 248, 255))
    cx, cy, R = 0.5, 0.6, 0.27
    m = np.zeros(A.shape, bool)
    for k in range(6):
        th = np.pi / 2 + k * np.pi / 3
        ex, ey = cx + R * np.cos(th), cy + R * np.sin(th)
        m |= _dist_seg(Ai, Bi, cx, cy, ex, ey) < 0.022
        bx_, by_ = cx + 0.6 * R * np.cos(th), cy + 0.6 * R * np.sin(th)
        for s in (-1, 1):
            t2 = th + s * np.pi / 4
            m |= _dist_seg(Ai, Bi, bx_, by_, bx_ + 0.3 * R * np.cos(t2), by_ + 0.3 * R * np.sin(t2)) < 0.018
    m |= np.hypot(Ai - cx, Bi - cy) < 0.05
    img[m] = c3((128, 182, 236))
    img[Bi < 0.2] = c3((34, 128, 74))
    img[(Bi >= 0.2) & (Bi < 0.245)] = c3((226, 172, 62))
    return img
poser("bande", bande())

# très léger grain sur tout l'atlas (évite l'aspect « plastique » des aplats de près)
atlas *= (1 + 0.012 * bruit_periodique(N, 3, 30))[..., None]

# ------------------------------------------------------------------------------------------------
ecrire_png(os.path.join(sortie, "Snowglobe_neige.png"), tex_neige())
img, nrm = tex_clin()
ecrire_png(os.path.join(sortie, "Snowglobe_rouge.png"), img)
ecrire_png(os.path.join(sortie, "Snowglobe_rouge_normal.png"), nrm)
img, nrm = tex_couvre_joints()
ecrire_png(os.path.join(sortie, "Snowglobe_vert.png"), img)
ecrire_png(os.path.join(sortie, "Snowglobe_vert_normal.png"), nrm)
img, nrm = tex_bois()
ecrire_png(os.path.join(sortie, "Snowglobe_bois.png"), img)
ecrire_png(os.path.join(sortie, "Snowglobe_bois_normal.png"), nrm)
ecrire_png(os.path.join(sortie, "Snowglobe_creme.png"), tex_creme())
ecrire_png(os.path.join(sortie, "Snowglobe_sapin.png"), tex_sapin())
ecrire_png(os.path.join(sortie, "Snowglobe_glace.png"), tex_glace())
ecrire_png(os.path.join(sortie, "Snowglobe_deco.png"), np.clip(atlas, 0, 1))
