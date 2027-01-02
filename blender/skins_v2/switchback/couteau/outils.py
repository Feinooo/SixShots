# -*- coding: utf-8 -*-
"""Petits outils communs (numpy + OpenImageIO) : lire / écrire une image, rééchantillonner, tracer des lignes, contours au pixel."""
import numpy as np
import OpenImageIO as oiio


def lire(f):
    b = oiio.ImageBuf(f)
    a = b.get_pixels(oiio.FLOAT)
    return np.asarray(a, np.float32)


def ecrire(a, f, bits="uint8"):
    a = np.clip(np.asarray(a, np.float32), 0, 1)
    if a.ndim == 2:
        a = a[..., None]
    o = oiio.ImageOutput.create(f)
    s = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], bits)
    s.attribute("compression", "zip:9")
    o.open(f, s)
    o.write_image(np.ascontiguousarray(a))
    o.close()
    print("IMAGE", f, a.shape, flush=True)


def prendre(im, X, Y):
    """bilinéaire ; X, Y en pixels (centre du pixel i = i + 0.5)"""
    H, W = im.shape[:2]
    x, y = np.clip(X - 0.5, 0, W - 1.001), np.clip(Y - 0.5, 0, H - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = (x - i)[..., None], (y - j)[..., None]
    return (im[j, i] * (1 - u) + im[j, i + 1] * u) * (1 - v) + (im[j + 1, i] * (1 - u) + im[j + 1, i + 1] * u) * v


def trait(im, pts, coul, ep=1.0, ferme=False):
    """ligne brisée lissée ; pts en pixels"""
    P = np.asarray(pts, float)
    if ferme:
        P = np.vstack([P, P[:1]])
    H, W = im.shape[:2]
    for a, b in zip(P[:-1], P[1:]):
        x0, x1 = int(max(0, min(a[0], b[0]) - ep - 2)), int(min(W, max(a[0], b[0]) + ep + 3))
        y0, y1 = int(max(0, min(a[1], b[1]) - ep - 2)), int(min(H, max(a[1], b[1]) + ep + 3))
        if x1 <= x0 or y1 <= y0:
            continue
        Y, X = np.mgrid[y0:y1, x0:x1] + 0.5
        d = b - a
        t = np.clip(((X - a[0]) * d[0] + (Y - a[1]) * d[1]) / max(d @ d, 1e-9), 0, 1)
        k = np.clip(ep / 2 + 0.5 - np.hypot(X - a[0] - t * d[0], Y - a[1] - t * d[1]), 0, 1)[..., None]
        im[y0:y1, x0:x1, :3] = im[y0:y1, x0:x1, :3] * (1 - k) + np.asarray(coul, np.float32) * k


def contours(F, seuil):
    """marching squares : toutes les boucles F = seuil, en pixels (x, y), sous-pixel"""
    G = F - seuil
    s = G > 0
    H, W = s.shape
    c = s[:-1, :-1] * 1 + s[:-1, 1:] * 2 + s[1:, 1:] * 4 + s[1:, :-1] * 8
    TAB = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 2), (1, 0)], 6: [(0, 2)], 7: [(3, 2)], 8: [(2, 3)], 9: [(2, 0)], 10: [(0, 3), (2, 1)], 11: [(2, 1)],
           12: [(1, 3)], 13: [(1, 0)], 14: [(0, 3)]}
    suite = {}
    for j, i in np.argwhere((c > 0) & (c < 15)):
        for a, b in TAB[int(c[j, i])]:
            def cle(k):
                return ((j, i, "h"), (j, i + 1, "v"), (j + 1, i, "h"), (j, i, "v"))[k]
            suite[cle(a)] = cle(b)

    def pos(k):
        j, i, t = k
        a = G[j, i]
        b = G[j, i + 1] if t == "h" else G[j + 1, i]
        u = a / (a - b)
        return (i + 0.5 + (u if t == "h" else 0), j + 0.5 + (u if t == "v" else 0))
    r = []
    while suite:
        k0, k = next(iter(suite.items()))
        del suite[k0]
        l = [k0]
        while k in suite:
            l.append(k)
            k = suite.pop(k)
        r.append(np.array([pos(q) for q in l]))
    return sorted(r, key=len, reverse=True)
