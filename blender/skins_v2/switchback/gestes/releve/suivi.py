"""LE SUIVI : on rend la silhouette 3D du couteau de la vidéo (couteau_video.py) et on cherche la pose (place, rotation, angles des deux manches) qui recouvre l'image.
Moindres carrés (Levenberg-Marquardt, dérivées numériques) sur la différence de silhouettes lissée ; le gant, la peau et la main gauche = « on ne sait pas ».
Pose d'une image : p = [x px, y px, ln(px par unité), rx, ry, rz (vecteur rotation, lame -> caméra), L, B (degrés, 0 = ouvert, 180 = fermé)].
Repère caméra : X droite, Y haut, -Z devant (comme le jeu). unité = longueur pivots -> pointe."""
from video import *
import couteau_video as K
FOC = 360 / np.tan(np.radians(53.67 / 2))                       # champ vertical de l'arme dans la vidéo (68 degrés en 4:3)
EP_A, EP_L = 0.044, 0.008                                       # demi-épaisseurs (manches, lame)
OUV_A, OUV_B = 180.0, 186.0                                     # direction des manches, couteau ouvert, dans le repère de la lame
def Rz(d): a = np.radians(d); c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
def expm(r):
    t = np.linalg.norm(r)
    if t < 1e-9: return np.eye(3)
    k = r / t; Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t) * Kx + (1 - np.cos(t)) * Kx @ Kx
def logm(R):
    a = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if a < 1e-6: return np.zeros(3)
    if np.pi - a < 1e-3: w, V = np.linalg.eigh((R + R.T) / 2); return V[:, 2] * a
    return a / (2 * np.sin(a)) * np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
BASE = [np.eye(3)]                                              # rotation de départ de l'ajustement en cours (on cherche une petite rotation autour)
def pieces(L, B):
    """{pièce: (contour dans le repère de la lame (n,2), demi-épaisseur)}"""
    f = lambda P, o, a: P @ Rz(a)[:2, :2].T + o
    return dict(lame=(K.LAME, EP_L), A=(f(K.MA, K.PA2, OUV_A + L), EP_A), B=(f(K.MB, K.PB2, OUV_B - B), EP_A))
def inserts(L, B):
    f = lambda P, o, a: P @ Rz(a)[:2, :2].T + o
    return [f(K.OA, K.PA2, OUV_A + L), f(K.OB, K.PB2, OUV_B - B), f(K.OB2, K.PB2, OUV_B - B)]
def couvre_orange(p, fen, r):
    """ce qui peut être orange à l'image : les deux bandes des manches (face tournée vers l'œil) et la lame"""
    x0, y0, x1, y1 = fen; a = r["lame"].copy(); z = FOC / np.exp(p[2]); R = expm(p[3:6]) @ BASE[0]; T = np.array([(p[0] - 640) / FOC * z, (360 - p[1]) / FOC * z, -z]); e = EP_A if R[:, 2] @ -T > 0 else -EP_A
    for P in inserts(p[6], p[7]): a = np.maximum(a, remplir(projeter(p, P, e) / ECH, y1 - y0, x1 - x0, 2, x0, y0))
    return a
def projeter(p, P2, w):
    R = expm(p[3:6]) @ BASE[0]; z = FOC / np.exp(p[2]); T = np.array([(p[0] - 640) / FOC * z, (360 - p[1]) / FOC * z, -z])
    Q = np.c_[P2, np.full(len(P2), w)] @ R.T + T; d = np.maximum(-Q[:, 2], 0.05); return np.c_[640 + Q[:, 0] / d * FOC, 360 - Q[:, 1] / d * FOC]
def remplir(poly, h, w, ss=2, x00=0, y00=0):
    """recouvrement (h, w) d'un polygone dans la fenêtre qui commence en (x00, y00) : ss lignes par pixel, bords horizontaux exacts, règle « enroulement non nul »"""
    x0, y0 = poly[:, 0] - x00, (poly[:, 1] - y00) * ss; x1, y1 = np.roll(x0, -1), np.roll(y0, -1); H2 = h * ss
    lo, hi = np.minimum(y0, y1), np.maximum(y0, y1); a, b = np.clip(np.ceil(lo - .5), 0, H2).astype(int), np.clip(np.ceil(hi - .5), 0, H2).astype(int)
    n = b - a; ok = np.nonzero(n > 0)[0]
    if not len(ok): return np.zeros((h, w))
    m = n[ok]; i = np.repeat(ok, m); r = np.arange(m.sum()) - np.repeat(np.cumsum(m) - m, m) + a[i]
    x = np.clip(x0[i] + (r + .5 - y0[i]) * (x1[i] - x0[i]) / (y1[i] - y0[i]), 0, w); s = np.where(y1[i] > y0[i], 1.0, -1.0); k = x.astype(int); fr = x - k; c = r * (w + 2) + k
    acc = np.bincount(np.r_[c, c + 1], np.r_[s * (1 - fr), s * fr], H2 * (w + 2)).reshape(H2, w + 2)
    return np.minimum(np.abs(np.cumsum(acc, 1))[:, :w], 1).reshape(h, ss, w).mean(1)
ECH = 4
def rendre(p, ech=ECH, sep=False, tranches=3, fen=None):
    x0, y0, x1, y1 = fen or (0, 0, W // ech, H // ech); h, w = y1 - y0, x1 - x0; out = {}
    for n, (P, e) in pieces(p[6], p[7]).items():
        a = np.zeros((h, w))
        for q in (np.linspace(-e, e, tranches) if n != "lame" else (-e, e)): a = np.maximum(a, remplir(projeter(p, P, q) / ech, h, w, 2, x0, y0))
        out[n] = a
    return out if sep else np.maximum(np.maximum(out["lame"], out["A"]), out["B"])
def fenetre(p, cible, marge=14):
    P = np.vstack([projeter(p, P, 0) for P, _ in pieces(p[6], p[7]).values()]) / ECH; ys, xs = np.nonzero(cible > .3)
    if len(ys) > 8: P = np.vstack([P, np.c_[xs, ys]])
    a, b = P.min(0) - marge, P.max(0) + marge; return (int(max(0, a[0])), int(max(0, a[1])), int(min(W // ECH, max(20, b[0]))), int(min(H // ECH, max(20, b[1]))))
# ------------------------------------------------------------------ les masques
HALO = 9                                                         # (cases de 4 px) autour de la main, un pixel sombre compte de moins en moins : manche ou gant ?
def boite(a, r):
    if r < 1: return a
    c = np.cumsum(np.pad(a, ((r + 1, r), (0, 0)), mode="edge"), 0); a = (c[2 * r + 1:] - c[:-2 * r - 1]) / (2 * r + 1)
    c = np.cumsum(np.pad(a, ((0, 0), (r + 1, r)), mode="edge"), 1); return (c[:, 2 * r + 1:] - c[:, :-2 * r - 1]) / (2 * r + 1)
def flou(a, r): return boite(boite(a, r), r)
def disque(m, r):
    """dilatation par un disque (rayon r en cases)"""
    o = m.copy(); h, w = m.shape
    for dy in range(-r, r + 1):
        k = int(np.sqrt(r * r - dy * dy)); l = boite1(m, k); y0, y1 = max(0, dy), min(h, h + dy); o[y0:y1] |= l[y0 - dy:y1 - dy]
    return o
def boite1(m, k):
    c = np.cumsum(np.pad(m.astype(np.int32), ((0, 0), (k + 1, k))), 1); return (c[:, 2 * k + 1:] - c[:, :-2 * k - 1]) > 0
def enveloppe(P):
    P = np.array(sorted(set(map(tuple, P)))); 
    def demi(Q):
        o = []
        for q in Q:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (q[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (q[0] - o[-2][0]) <= 0: o.pop()
            o.append(q)
        return o[:-1]
    return np.array(demi(P) + demi(P[::-1]))
def masques(im, fond, gauche=None):
    """(cible, poids, main, orange) à l'échelle 1/ECH : cible = part de couteau ; poids 0 = gant, peau, inconnu ; orange = bandes des manches, visibles même devant le gant"""
    a, f = im.astype(float), fond.astype(float); R, G, B = a[..., 0], a[..., 1], a[..., 2]; fg = np.abs(a - f).max(-1) > 26
    rose = fg & (R > 105) & (B > 75) & (R - G > 45) & (B - G > 15)
    turq = fg & (B - R > 35) & (G - R > 12) & (B > 105) & (G > 84)
    peau = fg & (R > 120) & (G > 85) & (R - B > 28) & (R - G < 75) & (B > 62)
    orange = fg & (R > 120) & (R - B > 75) & (G < .72 * R) & (B < 75)
    b = lambda x: x.astype(float).reshape(H // ECH, ECH, W // ECH, ECH).mean((1, 3)); F, O = b(fg), b(orange)
    m = b(rose | turq | peau); noyau = boite(m, 1) > .55; m = disque(noyau, 3) & (m > .15)
    if gauche: x0, y0 = gauche; m[y0 // ECH:, :x0 // ECH] = False
    zone = m.copy()                                             # la main = l'enveloppe convexe de ses parties colorées (la paume et le dos du gant sont noirs, comme les manches)
    if m.sum() > 6: zone = remplir(enveloppe(np.argwhere(m)[:, ::-1] + .5), *m.shape) > .05
    doute = np.zeros(m.shape); z = disque(zone, 1)
    for k in range(HALO): doute = np.maximum(doute, z * (1 - k / HALO)); z = disque(z, 1)
    sur = np.where(O > .5, 1.0, 1 - doute); P = np.where(F > .05, sur, 1.0); C = np.where(F > .05, F, 0.0)
    libre = (F > .05) & (F < .95) & (doute > .5); P[libre] = np.minimum(P[libre], .3)
    if gauche: x0, y0 = gauche; P[y0 // ECH:, :x0 // ECH] = 0; C[y0 // ECH:, :x0 // ECH] = 0; O[y0 // ECH:, :x0 // ECH] = 0
    return C, P, m.astype(float), O
def ajuster(p, cible, poids, orange=None, flous=(5, 2, 1), it=8, libre=None, prior=None, k_prior=None):
    """rend (p, erreur). prior : pose attendue (image d'avant + vitesse), k_prior : raideur par paramètre"""
    p = p.copy(); pas = np.array([1.5, 1.5, .01, .015, .015, .015, 1.0, 1.0]); L = np.arange(8) if libre is None else np.array(libre)
    F = fenetre(p, cible); x0, y0, x1, y1 = F; C, Q = cible[y0:y1, x0:x1], poids[y0:y1, x0:x1]; O = None if orange is None else orange[y0:y1, x0:x1]; ray = lambda q: (k_prior * (q - prior) / pas) if prior is not None else np.zeros(8)
    for r in flous:
        den = np.sqrt(flou(Q, r) + .05); 
        def f(q):
            d = rendre(q, sep=True, fen=F); u = (flou((np.maximum(np.maximum(d["lame"], d["A"]), d["B"]) - C) * Q, r) / den).ravel()
            return u if O is None else np.r_[u, 1.5 * flou(O * (1 - couvre_orange(q, F, d)), r).ravel()]
        lam = 1e-2; e = f(p); c = e @ e + (ray(p) ** 2).sum()
        for _ in range(it):
            J = np.array([f(p + pas[i] * (np.arange(8) == i)) - e for i in L]).T; A = J.T @ J; g = J.T @ e
            if prior is not None: A = A + np.diag(k_prior[L] ** 2); g = g + k_prior[L] * ray(p)[L]
            ok = False
            for _ in range(5):
                d = np.clip(-np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), g), -12, 12); q = p.copy(); q[L] += d * pas[L]; q[6:] = np.clip(q[6:], -6, 186); e2 = f(q); c2 = e2 @ e2 + (ray(q) ** 2).sum()
                if c2 < c: ok = True; break
                lam *= 5
            if not ok: break
            fini = c - c2 < 1e-3 * c; p, e, c = q, e2, c2; lam = max(lam / 4, 1e-5)
            if fini: break
    d = np.abs(rendre(p, fen=F) - C) * Q; return p, d.sum() / max(20, (C * Q).sum())
def affiner(p, cible, poids, orange=None, prior=None, k=None, **o):
    """ajuster, autour de la rotation de départ (jamais de vecteur rotation près d'un demi-tour) ; prior et rend : poses absolues"""
    p = p.copy(); R0 = expm(p[3:6]); BASE[0] = R0; q = p.copy(); q[3:6] = 0; pr = None
    if prior is not None: pr = np.array(prior, float); pr[3:6] = logm(expm(pr[3:6]) @ R0.T)
    try: q, e = ajuster(q, cible, poids, orange, prior=pr, k_prior=None if k is None else np.array(k, float), **o)
    finally: BASE[0] = np.eye(3)
    q[3:6] = logm(expm(q[3:6]) @ R0); return q, e
def suite(p2, p1, a=1.0):
    """pose attendue : p1 + a fois le mouvement de p2 à p1"""
    q = p1 + a * (p1 - p2); R1, R2 = expm(p1[3:6]), expm(p2[3:6]); q[3:6] = logm(expm(a * logm(R1 @ R2.T)) @ R1); return q
def superposer(im, p, coul=dict(lame=(255, 255, 0), A=(0, 255, 0), B=(255, 0, 255)), ep=2):
    """l'image avec le contour des trois pièces (faces avant et arrière)"""
    a = im.copy()
    for n, (P, e) in pieces(p[6], p[7]).items():
        for q, k in ((e, 1.0), (-e, .55)):
            X = projeter(p, P, q); X = np.vstack([X, X[:1]])
            for u, v in zip(X, X[1:]):
                m = int(max(2, np.abs(v - u).max())); t = np.linspace(0, 1, m)[:, None]; c = (u + (v - u) * t).round().astype(int)
                for dx in range(ep):
                    for dy in range(ep): ok = (c[:, 0] + dx >= 0) & (c[:, 0] + dx < W) & (c[:, 1] + dy >= 0) & (c[:, 1] + dy < H); a[c[ok, 1] + dy, c[ok, 0] + dx] = np.array(coul[n]) * k
    return a
def init(px, py, s, R, L, B): return np.array([px, py, np.log(s), *logm(R), L, B], float)
def cap(ang, bascule=0, tangage=0):
    """rotation : lame à l'angle ang de l'écran (0 = droite, sens inverse des aiguilles), puis tournée autour de sa longueur (bascule) et vers l'œil (tangage), en degrés"""
    r = np.radians; R = Rz(ang) @ expm(np.array([0, -r(tangage), 0])) @ expm(np.array([r(bascule), 0, 0])); return R
