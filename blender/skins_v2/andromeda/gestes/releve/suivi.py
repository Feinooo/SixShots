"""Relevé du karambit ANDROMEDA, étape 2 : la pose 3D du couteau image par image (modèle plat recalé sur les masques).
Repère caméra : x à droite, y en haut, -z devant. Repère du couteau : origine = centre du trou de l'anneau ; e1 = vers la lame le long du
manche, e2 = vers les creux de doigts (côté creux du croissant), e3 = e1 x e2 (normale du plat). Unité : anneau -> pointe = 1.
Une pose = [x, y (pixels 1280 x 720 du centre de l'anneau), log(profondeur), rotation (vecteur)]."""
import numpy as np, math, sys, os, json
W_, H_ = 1280, 720
F = 711.0                       # champ vertical 54 degrés (arme tenue à la main, réglage courant)
# contour relevé sur la pause de l'inspection (image 120, gros plan x3 : x0 = 600, y0 = 260), le couteau presque de face
ANNEAU_PX = np.array([868.0, 100.0]); POINTE_PX = np.array([5.0, 1128.0])
EXT = [(845, -6), (900, 10), (942, 55), (972, 84), (986, 130), (994, 230), (987, 370), (963, 474), (930, 550), (872, 612), (838, 695), (826, 775), (800, 830),
       (740, 892), (652, 970), (514, 1060), (378, 1116), (250, 1146), (130, 1153), (2, 1129), (130, 1088), (250, 1040), (380, 960), (470, 878), (530, 790), (572, 700), (578, 650), (582, 606),
       (640, 590), (690, 560), (700, 500), (680, 450), (705, 400), (722, 350), (702, 300), (722, 250), (752, 205), (775, 170), (782, 120), (795, 60), (820, 20)]
R_TROU = 63.0
AXE = np.array([730.0, 700.0]) - ANNEAU_PX; AXE /= np.linalg.norm(AXE); PERP = np.array([AXE[1], -AXE[0]])
if PERP @ (POINTE_PX - ANNEAU_PX) < 0: PERP = -PERP
LONG = np.linalg.norm(POINTE_PX - ANNEAU_PX)
def corps(p): q = (np.asarray(p, float) - ANNEAU_PX) / LONG; return np.stack([q @ AXE, q @ PERP], -1)
CONTOUR = corps(EXT); TROU = R_TROU / LONG; POINTE = corps(POINTE_PX)
POINTE = corps(POINTE_PX)
_e = os.path.join(os.path.dirname(os.path.abspath(__file__)), "etalon.json")
if os.path.exists(_e):                                          # les vraies proportions (etalonner.py) remplacent la vue de face supposée
    _e = json.load(open(_e)); CONTOUR, TROU, F = np.array(_e["contour"]), _e["trou"], _e["focale"]; POINTE = CONTOUR[19]
def dans(P, C):
    x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool); n = len(C)
    for i in range(n):
        (x0, y0), (x1, y1) = C[i], C[(i + 1) % n]; c = (y0 > y) != (y1 > y)
        r ^= c & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-12) + x0)
    return r
def epaisseur(P):
    """demi-épaisseur en un point du plat : manche et anneau épais, lame mince"""
    lame = np.clip((P[:, 0] + 0.35 * P[:, 1] - 0.56) / 0.06, 0, 1); return 0.036 * (1 - lame) + 0.012 * lame
def points(pas=0.0105):
    C = CONTOUR; X, Y = np.meshgrid(np.arange(C[:, 0].min(), C[:, 0].max() + pas, pas), np.arange(C[:, 1].min(), C[:, 1].max() + pas, pas)); P = np.stack([X.ravel(), Y.ravel()], 1)
    P = P[dans(P, C) & (np.hypot(P[:, 0], P[:, 1]) > TROU)]; b = []
    for p, q in zip(C, np.roll(C, -1, 0)): n = max(1, int(np.linalg.norm(q - p) / pas)); b += [p + (q - p) * k / n for k in range(n)]
    a = np.linspace(0, 2 * np.pi, 50)[:-1]; b += list(np.stack([TROU * np.cos(a), TROU * np.sin(a)], 1)); b = np.array(b); out = []
    for s in (-1, 1): out.append(np.column_stack([P, s * epaisseur(P)]))
    for s in (-1, -.33, .33, 1): out.append(np.column_stack([b, s * epaisseur(b)]))
    return np.concatenate(out), len(P) * 2, b
PTS, NPLAT, BORD = points(); FIN, GROS = (PTS, NPLAT), points(0.02)[:2]; print("points du modèle :", len(PTS)) if __name__ == "__main__" else None
def rot(r):
    a = np.linalg.norm(r)
    if a < 1e-9: return np.eye(3)
    x, y, z = r / a; c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])
def rotvec(R):
    a = math.acos(max(-1, min(1, (np.trace(R) - 1) / 2)))
    if a < 1e-7: return np.zeros(3)
    if math.pi - a < 1e-3: w, V = np.linalg.eigh((R + R.T) / 2); return V[:, 2] * a
    return np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * math.sin(a)) * a
def lieu(p):
    z = math.exp(p[2]); return np.array([(p[0] - W_ / 2) / F * z, -(p[1] - H_ / 2) / F * z, -z])
def projette(R, T, P): Q = P @ R.T + T; z = np.maximum(-Q[:, 2], 1e-3); return np.stack([W_ / 2 + Q[:, 0] / z * F, H_ / 2 - Q[:, 1] / z * F], 1)
# ---------------------------------------------------------------------- distances (transformée par balayages, suffisante ici)
def distance(m, n=26):
    """distance (pas de 1 : octogonale) au masque m, plafonnée à n"""
    d = np.where(m, 0, n).astype(np.float32); s2 = 1.414
    for _ in range(n):
        e = d.copy()
        for dy, dx, c in ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, s2), (1, -1, s2), (-1, 1, s2), (-1, -1, s2)):
            q = np.full_like(d, n); ys, yd = (slice(0, -1), slice(1, None)) if dy == 1 else (slice(1, None), slice(0, -1)) if dy == -1 else (slice(None), slice(None))
            xs, xd = (slice(0, -1), slice(1, None)) if dx == 1 else (slice(1, None), slice(0, -1)) if dx == -1 else (slice(None), slice(None)); q[yd, xd] = d[ys, xs] + c; np.minimum(e, q, out=e)
        if np.array_equal(e, d): break
        d = e
    return d
class Image:
    """ce qu'il faut pour juger une pose, réduit au cadre utile (r = 2 : une image de 640 x 360 ; r = 4 : deux fois moins) ; hors de l'écran tout est permis"""
    M = 40; poids_clair = 0.25
    def __init__(self, m, xmin=0, xmax=1280, r=2):
        self.r = r; self.pts, self.nplat = FIN if r == 2 else GROS; self.ech = (r / 2) ** 2
        k = m[::r, ::r].copy(); k[:, :xmin // r] = 0; k[:, xmax // r:] = 0; M = self.M
        k = np.pad(k, M, constant_values=9); u = (k > 0) & (k < 9); ys, xs = np.nonzero(u)
        if len(ys) == 0: ys, xs = np.array([100, 160]), np.array([100, 160])
        self.y0, self.y1, self.x0, self.x1 = max(0, ys.min() - 40), min(k.shape[0], ys.max() + 41), max(0, xs.min() - 40), min(k.shape[1], xs.max() + 41); k = k[self.y0:self.y1, self.x0:self.x1]
        self.K = k == 1; self.clair = k == 4; self.main = (k == 2) | (k == 3); self.D = distance(k > 0, 18 if r == 2 else 9)
        ys, xs = np.nonzero(self.K); self.nK = len(ys); i = np.random.default_rng(1).permutation(len(ys))[:160 if r == 2 else 90]; self.kx, self.ky = xs[i].astype(float), ys[i].astype(float)
def cout(p, im, R0, detail=False):
    R = rot(p[3:]) @ R0; q = projette(R, lieu(p), im.pts) / im.r + Image.M - [im.x0, im.y0]; h, l = im.D.shape
    x, y = np.round(q[:, 0]).astype(int), np.round(q[:, 1]).astype(int); ok = (x >= 0) & (x < l - 1) & (y >= 0) & (y < h - 1); g = np.zeros((h, l), bool); x, y = x[ok], y[ok]
    g[y, x] = True; g[y, x + 1] = True; g[y + 1, x] = True; g[y + 1, x + 1] = True
    A = im.D[g].clip(max=14 if im.r == 2 else 7).sum() * im.r / 2 + (~ok).sum() * 1.5           # le couteau dans le ciel
    B = (im.K & ~g).sum() * 1.6 + (im.clair & ~g).sum() * im.poids_clair      # du couteau visible que le modèle ne couvre pas
    C = (im.main & g).sum() * 0.10                                # caché par la main : permis, mais il faut une raison
    E = 0
    if im.nK:
        b = q[im.nplat::11 if im.r == 2 else 6]; dd = np.sqrt(((im.kx[:, None] - b[:, 0]) ** 2 + (im.ky[:, None] - b[:, 1]) ** 2).min(1)); E = np.where(g[im.ky.astype(int), im.kx.astype(int)], 0, np.minimum(dd, 40)).mean() * 6 * im.r / im.ech
    c = (A * 0.8 + B + C + E) * im.ech
    return (c, A, B, C, E, g) if detail else c
def simplexe(f, x0, pas, n=260, tol=0.4):
    N = len(x0); S = [np.array(x0, float)] + [np.array(x0, float) + np.eye(N)[i] * pas[i] for i in range(N)]; V = [f(s) for s in S]
    for _ in range(n):
        o = np.argsort(V); S = [S[i] for i in o]; V = [V[i] for i in o]
        if V[-1] - V[0] < tol: break
        c = np.mean(S[:-1], 0); r = c + (c - S[-1]); fr = f(r)
        if fr < V[0]:
            e = c + 2 * (c - S[-1]); fe = f(e); S[-1], V[-1] = (e, fe) if fe < fr else (r, fr)
        elif fr < V[-2]: S[-1], V[-1] = r, fr
        else:
            k = c + 0.5 * ((r if fr < V[-1] else S[-1]) - c); fk = f(k)
            if fk < min(fr, V[-1]): S[-1], V[-1] = k, fk
            else:
                S = [S[0]] + [S[0] + 0.5 * (s - S[0]) for s in S[1:]]; V = [V[0]] + [f(s) for s in S[1:]]
    i = int(np.argmin(V)); return S[i], V[i]
PAS = (9, 9, 0.06, 0.16, 0.16, 0.16)
def caler(im, p, R, essais=2, lien=None, n=260):
    """recale autour de (p, R) ; lien = (R_attendu, poids) retient la rotation. Rend (p, R, coût)"""
    for k in range(essais):
        f = (lambda q: cout(q, im, R)) if lien is None else (lambda q: cout(q, im, R) + lien[1] * np.linalg.norm(rotvec(rot(q[3:]) @ R @ lien[0].T)) ** 2)
        x0 = np.r_[p[:3], 0, 0, 0]; s = np.array(PAS) * (1 if k % 2 == 0 else -0.6); x, c = simplexe(f, x0, s, n); p = np.r_[x[:3], 0, 0, 0]; R = rot(x[3:]) @ R
    return p, R, c
# ---------------------------------------------------------------------- pour regarder
def dessine(img, p, R, coul=(255, 230, 0), coul2=(255, 120, 0)):
    a = img.copy(); T = lieu(p)
    def trait(P, c):
        q = projette(R, T, P); q2 = np.roll(q, -1, 0)
        for u, v in zip(q, q2):
            n = int(max(abs(v - u))) + 1; t = np.linspace(0, 1, n)[:, None]; w = np.round(u + (v - u) * t).astype(int); ok = (w[:, 0] >= 0) & (w[:, 0] < a.shape[1] - 1) & (w[:, 1] >= 0) & (w[:, 1] < a.shape[0] - 1); w = w[ok]
            a[w[:, 1], w[:, 0]] = c; a[w[:, 1] + 1, w[:, 0]] = c
    an = np.linspace(0, 2 * np.pi, 40)[:-1]; t = np.stack([TROU * np.cos(an), TROU * np.sin(an)], 1)
    for s, c in ((-1, coul2), (1, coul)):
        trait(np.column_stack([CONTOUR, s * epaisseur(CONTOUR)]), c); trait(np.column_stack([t, s * epaisseur(t)]), c)
    return a
