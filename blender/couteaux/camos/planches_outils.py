# -*- coding: utf-8 -*-
"""SIX SHOTS, camouflages du Classic : composer des planches (décor du jeu flouté, contour noir comme en jeu, textes)."""
import numpy as np, math, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_camos import *


def rgba(f):
    """PNG de Blender -> couleurs sRGB non prémultipliées, alpha"""
    a = lire(f, 4); return a[..., :3], a[..., 3]


def reech(a, w, h):
    b = oiio.ImageBuf(np.ascontiguousarray(a if a.ndim == 3 else np.repeat(a[..., None], 3, 2)))
    return np.clip(oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, w, 0, h, 0, 1, 0, b.nchannels), filtername="lanczos3" if w < a.shape[1] else "catmull-rom").get_pixels(oiio.FLOAT), 0, 1)


def flouter(a, s):
    b = oiio.ImageBuf(np.ascontiguousarray(np.repeat(a[..., None], 3, 2).astype(np.float32) if a.ndim == 2 else a.astype(np.float32)))
    r = oiio.ImageBufAlgo.convolve(b, oiio.ImageBufAlgo.make_kernel("gaussian", s * 3, s * 3)).get_pixels(oiio.FLOAT); return r[..., 0] if a.ndim == 2 else r


def grossir(m, r):
    o = m.copy(); n = int(math.ceil(r)); H, W = m.shape
    for dy in range(-n, n + 1):
        for dx in range(-n, n + 1):
            q = math.hypot(dx, dy)
            if 0 < q <= r + 0.5:
                o = np.maximum(o, np.roll(np.roll(m, dy, 0), dx, 1) * min(1.0, r + 0.5 - q))
    return o


def decor(w, h, lum, x0=740, y0=590, ech=1.0):
    """bout de décor de jeu très simple, en pixels d'écran : murs clairs et sol (soleil) ou hangar (ombre), un peu flou"""
    X, Y = np.meshgrid(x0 + np.arange(w) / ech, y0 + np.arange(h) / ech); C = lambda *c: np.array(c, np.float32) / 255
    if lum == "soleil":
        a, b, c, d = C(226, 201, 160), C(204, 170, 126), C(238, 220, 186), C(120, 170, 214)
    elif lum == "grid":                   # GRIDLOCK : murs bleus, sol presque blanc
        a, b, c, d = C(36, 130, 236), C(200, 220, 248), C(36, 130, 236), C(36, 130, 236)
    else:
        a, b, c, d = C(70, 76, 88), C(54, 58, 68), C(84, 90, 100), C(96, 84, 66)
    f = np.zeros((h, w, 3), np.float32) + a; hor = 742 - (X - 1000) * 0.05
    f[X < 905] = c; f[(X > 1105)] = a if lum == "grid" else b; f[(X > 1000) & (X < 1056) & (Y < 716)] = d
    sol = Y > hor; f[sol] = (b * 0.86 + 0.06)[None] if lum == "soleil" else b[None] if lum == "grid" else (b * 0.8)[None]
    lignes = np.abs(((X - 1000) / (np.maximum(Y - hor, 1) + 60) * 3) % 1 - 0.5) > 0.47; f[sol & lignes] *= 0.90
    f *= (1 + 0.05 * (fbm(plat((X * 0.03).ravel(), (Y * 0.03).ravel()), 3, 77) - 0.5)).reshape(h, w, 1)
    return np.clip(flouter(f, max(1, int(2.2 * ech))), 0, 1)


def comme_en_jeu(f, lum, gros=False, contour=True, coin=None):
    """le rendu du jeu posé sur le décor, avec le contour noir de 2 px"""
    c, a = rgba(f); h, w = a.shape; ech = 3.0 if gros else 1.0; x0, y0 = coin or ((815, 700) if gros else (740, 590)); d = decor(w, h, lum, x0, y0, ech)
    if contour:
        g = np.pad(a, 12, mode="edge"); g = grossir(g, 1.8 * ech)[12:-12, 12:-12]; d = d * (1 - np.clip(g, 0, 1))[..., None]
    return d * (1 - a[..., None]) + c * a[..., None]


def poser(P, im, x, y):
    h, w = im.shape[:2]; P[y:y + h, x:x + w] = im[..., :3]


def poser_a(P, f, x, y, w, h=None, ombre=None):
    """pose un PNG transparent, réduit à la largeur w"""
    a = lire(f, 4) if isinstance(f, str) else f; h = h or int(a.shape[0] * w / a.shape[1]); p = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], 2); p = reech(p, w, h)
    X0, Y0, X1, Y1 = max(x, 0), max(y, 0), min(x + w, P.shape[1]), min(y + h, P.shape[0]); q = p[Y0 - y:Y1 - y, X0 - x:X1 - x]; Z = P[Y0:Y1, X0:X1]
    if ombre:
        dx, dy, s, op = ombre; m = np.zeros(P.shape[:2], np.float32); m[Y0:Y1, X0:X1] = q[..., 3]; m = flouter(np.roll(np.roll(m, dy, 0), dx, 1), s) * op; P *= (1 - m)[..., None]
    P[Y0:Y1, X0:X1] = P[Y0:Y1, X0:X1] * (1 - q[..., 3:]) + q[..., :3]


_POL = {}


def texte(t, taille, police="gras", inter=0.0):
    """image (alpha) d'une ligne de texte ; taille = hauteur de police en px ; la ligne de base est à 1,1 x taille du haut"""
    if police not in _POL:
        _POL[police] = dict(np.load(os.path.join(CACHE, "police_%s.npz" % police)))
    P = _POL[police]; E = 120; x = 0.0; pos = []
    for c in t:
        pos.append(x); x += float(P.get("a%d" % ord(c), P["a32"])) + inter
    im = np.zeros((int(1.5 * E), int((x + 0.5) * E)), np.float32)
    for c, q in zip(t, pos):
        g = P.get("g%d" % ord(c))
        if g is not None:
            i = int(round(q * E)); w = min(g.shape[1], im.shape[1] - i); im[:, i:i + w] = np.maximum(im[:, i:i + w], g[:, :w])
    k = taille / E; return reech(im, max(1, int(im.shape[1] * k)), max(1, int(im.shape[0] * k)))[..., 0]


def ecrire_texte(P, t, x, y, taille, coul=(1, 1, 1), police="gras", centre=False, inter=0.0):
    """y = ligne de base ; renvoie la largeur"""
    a = texte(t, taille, police, inter); h, w = a.shape; x = int(x - w / 2 if centre else x - 0.15 * taille); y = int(y - 1.1 * taille); X0, Y0 = max(x, 0), max(y, 0); X1, Y1 = min(x + w, P.shape[1]), min(y + h, P.shape[0])
    q = a[Y0 - y:Y1 - y, X0 - x:X1 - x][..., None]; P[Y0:Y1, X0:X1] = P[Y0:Y1, X0:X1] * (1 - q) + np.array(coul, np.float32) * q; return w


def boite(P, x, y, w, h, c, r=10, op=1.0):
    H, W = P.shape[:2]; X0, Y0, X1, Y1 = max(x - 1, 0), max(y - 1, 0), min(x + w + 1, W), min(y + h + 1, H); X, Y = np.meshgrid(np.arange(X0, X1) + 0.5, np.arange(Y0, Y1) + 0.5)
    dx, dy = np.abs(X - x - w / 2) - w / 2 + r, np.abs(Y - y - h / 2) - h / 2 + r; sd = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r
    a = np.clip(0.5 - sd, 0, 1)[..., None] * op; P[Y0:Y1, X0:X1] = P[Y0:Y1, X0:X1] * (1 - a) + np.array(c, np.float32) * a
