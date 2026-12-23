# Pub 16:9 (1920x1080) a partir de l'icone de Noel : le personnage reste tel quel, le decor est prolonge a droite, logo repris
# de la miniature du user. Usage : python pub_noel_16x9.py <roblox_assets_pack.zip du user> <dossier de sortie> (numpy + opencv)
import sys, zipfile, numpy as np, cv2
P, S = sys.argv[1], sys.argv[2]
L, H = 1920, 1080
rng = np.random.default_rng(6)

def du_pack(debut):
    with zipfile.ZipFile(P) as z:
        nom = next(n for n in z.namelist() if n.split('/')[-1].startswith(debut))
        return cv2.imdecode(np.frombuffer(z.read(nom), np.uint8), cv2.IMREAD_COLOR)

def lisse(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mel(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]

# --- 1. icone, sans ses traits noirs du haut et du bas, a la hauteur de la pub
ic = du_pack("02_")[10:1012, :, ::-1]
s = H / ic.shape[0]
W = int(round(ic.shape[1] * s))
ic = cv2.resize(ic, (W, H), interpolation=cv2.INTER_CUBIC)
flou = cv2.GaussianBlur(ic, (0, 0), 1.2)
ic = np.clip(ic.astype(np.float32) * 1.35 - flou.astype(np.float32) * 0.35, 0, 255)

# --- 2. le fond a droite du personnage (borne par son contour noir)
clair = (cv2.GaussianBlur(ic.astype(np.uint8), (0, 0), 0.8).max(axis=2) > 80).astype(np.uint8)
n, lab = cv2.connectedComponents(clair, connectivity=4)
fond = np.zeros((H, W), np.uint8)
for x, y in ((1000, 60), (1015, 300), (1015, 420), (1015, 560), (1000, 700), (1015, 760), (1015, 840)):
    k = lab[int((y - 10) * s), min(W - 3, int(x * s))]
    if k: fond |= (lab == k).astype(np.uint8)
fond = cv2.morphologyEx(fond, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
# petites taches noires isolees dans le fond (etincelles) : bouchees
nb, lb, st, _ = cv2.connectedComponentsWithStats(1 - fond)
for i in range(1, nb):
    if st[i, 4] < 4000: fond[lb == i] = 1

toile = np.zeros((H, L, 3), np.float32)
perso = np.zeros((H, L), np.float32)          # 1 = personnage
toile[:, :W] = ic
perso[:, :W] = 1 - fond

# --- 3. l'epaule coupee au bord droit : on prolonge ses bandes (contour, col blanc, reflet bleu, veste) en courbe
bord = np.median(ic[:, W - 7:W - 1], axis=1)
bord = cv2.GaussianBlur(bord.reshape(H, 1, 3), (1, 5), 0).reshape(H, 3)
y0 = np.where(fond[:, W - 3])[0].max() + 1    # haut du contour noir au bord
hv = H - 1 - y0
veste = bord[-20:].mean(axis=0)
for x in range(W - 1, min(L, W + 260)):
    d = x - (W - 4.5)
    f = y0 + 1.05 * d + 0.0052 * d * d
    ys = np.arange(H, dtype=np.float32)
    src = y0 + (ys - f)
    col = np.stack([np.interp(src, np.arange(H), bord[:, c]) for c in range(3)], axis=1)
    m = lisse(-0.7, 0.7, ys - f)
    toile[:, x] = np.where((m > 0)[:, None], col, toile[:, x])
    perso[:, x] = m

# --- 4. decor : rayons rouges et verts, lueur jaune le long du contour, comme sur l'icone
Y, X = np.mgrid[0:H, 0:L].astype(np.float32)
cx, cy = 560 * s, 640 * s
ang = np.degrees(np.arctan2(Y - cy, X - cx)); ray = np.hypot(X - cx, Y - cy)
lim = [-101, -89, -77, -65, -53, -41, -29.5, -17.5, -6, 5.7, 18.5, 31, 45, 60]
dist = cv2.distanceTransform((perso < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
R = lambda *c: np.array(c, np.float32)
def rampe(stops, d):
    o = np.empty(d.shape + (3,), np.float32)
    xs = [q[0] for q in stops]
    for c in range(3): o[..., c] = np.interp(d, xs, [q[1][c] for q in stops])
    return o
rouge = rampe([(0, R(255, 222, 0)), (13, R(255, 205, 10)), (20, R(255, 140, 8)), (75, R(253, 78, 10)), (190, R(248, 26, 14)), (480, R(222, 6, 12)), (900, R(176, 0, 14))], dist)
vert = rampe([(0, R(190, 255, 20)), (13, R(160, 245, 15)), (20, R(120, 232, 6)), (75, R(70, 222, 4)), (190, R(28, 200, 8)), (480, R(8, 164, 16)), (900, R(2, 122, 20))], dist)
q = np.zeros((H, L), np.float32)              # 0 rouge, 1 vert
for i in range(len(lim) - 1):
    vertici = (i % 2 == 1)
    if vertici:
        pas = np.degrees(1.1 / np.maximum(ray, 40))
        q = np.maximum(q, lisse(lim[i] - pas, lim[i] + pas, ang) * (1 - lisse(lim[i + 1] - pas, lim[i + 1] + pas, ang)))
decor = mel(rouge, vert, q)
# matiere : stries le long des rayons + grandes taches douces
bruit1 = cv2.GaussianBlur(rng.normal(0, 1, (1, 1440)).astype(np.float32), (0, 0), 2.2); bruit1 /= bruit1.std()
strie = np.interp(ang.ravel(), np.linspace(-180, 180, 1440), bruit1[0]).reshape(H, L)
tache = cv2.resize(cv2.GaussianBlur(rng.normal(0, 1, (27, 48)).astype(np.float32), (0, 0), 1.6), (L, H), interpolation=cv2.INTER_CUBIC); tache /= tache.std()
decor *= (1 + 0.035 * strie * lisse(60, 300, dist) + 0.05 * tache * lisse(20, 200, dist))[..., None]

# lumiere derriere le logo
LX, LY = 1480, 495
ETIRE = 1.22; MOT1, MOT2 = (738, 1486, 408), (800, 1462, 580)   # largeur, centre x, centre y de SIXSHOT et de REVOLVERS
halo = np.exp(-(((X - LX) / 430) ** 2 + ((Y - LY) / 270) ** 2))
decor = decor + (R(255, 205, 70) - decor) * (0.50 * halo)[..., None]

def ajouter(img, masque, couleur): return img + (R(*couleur) - img) * np.clip(masque, 0, 1)[..., None]
def zone(x, y, r):
    return slice(int(max(0, y - r)), int(min(H, y + r))), slice(int(max(0, x - r)), int(min(L, x + r)))
def etoile(x, y, r, z, f=1.0):
    dx, dy = np.abs(X[z] - x), np.abs(Y[z] - y)
    e = np.exp(-dy / (r * .035)) * np.exp(-dx / (r * .30)) + np.exp(-dx / (r * .035)) * np.exp(-dy / (r * .30))
    return np.clip(f * (e + 0.9 * np.exp(-(dx ** 2 + dy ** 2) / (2 * (r * .10) ** 2)) + 0.28 * np.exp(-(dx ** 2 + dy ** 2) / (2 * (r * .30) ** 2))), 0, 1)
def flocon(x, y, r, a0):
    SS = 4; n = int(r * 2.6) * SS; im = np.zeros((n, n), np.uint8); c = n / 2; ep = max(2, int(r * .115 * SS))
    def pt(rr, a): return (int(c + rr * SS * np.cos(a)), int(c + rr * SS * np.sin(a)))
    for k in range(6):
        a = np.radians(a0 + 60 * k); cv2.line(im, pt(0, a), pt(r, a), 255, ep, cv2.LINE_AA)
        for t, l in ((.50, .36), (.76, .24)):
            for sg in (-1, 1):
                b = pt(r * t, a); e = a + sg * np.radians(52)
                cv2.line(im, b, (int(b[0] + r * l * SS * np.cos(e)), int(b[1] + r * l * SS * np.sin(e))), 255, ep, cv2.LINE_AA)
    im = cv2.resize(im, (n // SS, n // SS), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    M = np.zeros((H, L), np.float32); w = im.shape[0]; ox, oy = int(x - w / 2), int(y - w / 2)
    x1, y1, x2, y2 = max(0, ox), max(0, oy), min(L, ox + w), min(H, oy + w)
    if x2 > x1 and y2 > y1: M[y1:y2, x1:x2] = im[y1 - oy:y2 - oy, x1 - ox:x2 - ox]
    return M

for x, y, r, a in ((1190, 118, 46, 12), (1822, 116, 60, 20), (1300, 860, 52, 5), (1836, 742, 42, 25), (1560, 985, 66, 14), (1130, 620, 30, 0), (1690, 60, 26, 8), (1420, 60, 24, 18), (1740, 905, 34, 3)):
    z = zone(x, y, r * 1.4 + 30); f = flocon(x, y, r, a)[z]
    decor[z] = ajouter(decor[z], cv2.GaussianBlur(f, (0, 0), 9) * 0.75, (255, 255, 235))
    decor[z] = ajouter(decor[z], f, (255, 255, 255))
for _ in range(95):                            # neige
    x, y, r = rng.uniform(1010, L), rng.uniform(0, H), rng.choice([2, 2.5, 3, 4, 5.5, 8], p=[.3, .25, .2, .13, .08, .04])
    z = zone(x, y, 14); dd = np.hypot(X[z] - x, Y[z] - y); decor[z] = ajouter(decor[z], (1 - lisse(r - 1, r + 1 + r * .25, dd)) * rng.uniform(.55, .95), (255, 255, 255))
for x, y, r in ((1255, 215, 80), (1868, 330, 70), (1150, 790, 62), (1460, 820, 74), (1700, 800, 58), (1885, 985, 80), (1080, 60, 56), (1590, 70, 50), (1215, 985, 40)):
    z = zone(x, y, r * 3); decor[z] = ajouter(decor[z], etoile(x, y, r, z), (255, 255, 225))

# --- 5. personnage par-dessus le decor (contour noir adouci)
m = cv2.GaussianBlur(perso, (0, 0), 0.9)
m[:, :int(560 * s)] = 1                        # gauche de l'icone : rien ne change
toile = toile * m[..., None] + decor * (1 - m[..., None])

# --- 6. logo
def logo():
    im = du_pack("03_")[45:430, 290:1500, ::-1]
    noir = im.max(axis=2) < 70
    fermer = noir.copy(); fermer[:12] = True
    n, lab = cv2.connectedComponents((~fermer).astype(np.uint8), connectivity=4)
    dehors = np.zeros(noir.shape, bool)
    for x, y in ((20, 100), (60, 130), (1100, 60), (1000, 140), (1195, 300), (60, 375), (600, 370), (1000, 372), (300, 372), (800, 360), (1195, 130), (10, 60)):
        if lab[y, x]: dehors |= lab == lab[y, x]
    lettres = (~dehors & ~fermer).astype(np.uint8)
    nb, lb, st, _ = cv2.connectedComponentsWithStats(lettres)
    for i in range(1, nb):
        if st[i, 4] < 900 or st[i, 1] > 335: lettres[lb == i] = 0
    return im.astype(np.float32), lettres
im, lettres = logo()
el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
# separation des deux mots : chemin le plus sombre entre les deux lignes de lettres
hl, ll = lettres.shape
lum = cv2.GaussianBlur(im, (0, 0), 0.8).max(axis=2); T = 14
base = lambda x: 188 - 0.034 * x
V = np.array([[lum[int(base(x)) + k, x] ** 1.5 + 0.6 * abs(k) for k in range(-T, T + 1)] for x in range(ll)])
cout = V.copy(); prec = np.zeros(V.shape, int)
for x in range(1, ll):
    for k in range(2 * T + 1):
        a, b = max(0, k - 3), min(2 * T + 1, k + 4); m_ = a + int(np.argmin(cout[x - 1, a:b])); prec[x, k] = m_; cout[x, k] = V[x, k] + cout[x - 1, m_]
k = int(np.argmin(cout[-1])); haut, bas = lettres.copy(), lettres.copy(); pres = np.zeros(lettres.shape, np.uint8)
for x in range(ll - 1, -1, -1):
    y = int(base(x)) + k - T; haut[y:, x] = 0; bas[:y + 1, x] = 0; pres[y - 9:y + 10, x] = 1; k = prec[x, k]
def propre(le):
    nb, lb, st, _ = cv2.connectedComponentsWithStats(le)
    for i in range(1, nb):
        if st[i, 4] < 900: le[lb == i] = 0
    return le
ouvre = lambda le: np.where(pres == 1, cv2.morphologyEx(le, cv2.MORPH_OPEN, el(6)), le).astype(np.uint8)   # miettes entre les deux mots
haut, bas = propre(ouvre(haut)), propre(ouvre(bas))
def mot(le, larg, cx_, cy_):
    ys, xs = np.where(le); x1, x2, y1, y2 = xs.min(), xs.max(), ys.min(), ys.max(); g = 60
    e = larg / (x2 - x1)
    ey = e * ETIRE
    M = np.float32([[e, 0, cx_ - e * (x1 + x2) / 2], [0, ey, cy_ - ey * (y1 + y2) / 2]])
    pose = lambda a: cv2.warpAffine(a.astype(np.float32), M, (L, H), flags=cv2.INTER_CUBIC)
    a = pose(cv2.GaussianBlur(cv2.dilate(le, el(2)).astype(np.float32), (0, 0), 1.0))
    return np.clip(a, 0, 1), pose(im * cv2.dilate(le, el(4))[..., None]), pose(le)
a1, c1, l1 = mot(haut, *MOT1); a2, c2, l2 = mot(bas, *MOT2)
lettre = ((l1 > .5) | (l2 > .5)).astype(np.uint8)
bm = 80; plein = cv2.copyMakeBorder(lettre, bm, bm, bm, bm, cv2.BORDER_CONSTANT, value=0)
plein = cv2.morphologyEx(cv2.dilate(plein, el(17)), cv2.MORPH_CLOSE, el(20))[bm:-bm, bm:-bm].astype(np.float32)
A = lisse(0.40, 0.60, cv2.GaussianBlur(plein, (0, 0), 3.2))        # contour noir bien lisse
C = np.zeros((H, L, 3), np.float32) + R(8, 5, 6)
C = C * (1 - a1[..., None]) + c1 * a1[..., None]
C = C * (1 - a2[..., None]) + c2 * a2[..., None]
def finir(t, nom):
    cv2.imwrite(f"{S}/{nom}.png", np.clip(t, 0, 255).astype(np.uint8)[..., ::-1])
finir(toile, "pub_noel_16x9_sans_texte")
ombre = cv2.GaussianBlur(np.roll(A, 12, axis=0), (0, 0), 14)
lueur = cv2.GaussianBlur(cv2.dilate(A, el(7)), (0, 0), 3.0)
t = toile * (1 - 0.35 * ombre[..., None])
t = ajouter(t, lueur, (255, 226, 60))
t = t * (1 - A[..., None]) + C * A[..., None]
finir(t, "pub_noel_16x9")
