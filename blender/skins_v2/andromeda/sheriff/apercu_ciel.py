# -*- coding: utf-8 -*-
"""aperçu du ciel, à plat : le médaillon et le croissant, en grand et à la taille du jeu (python seul)"""
import os, sys, numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import ciel_andromeda as C, formes_andromeda as F
import OpenImageIO as oiio
def ecrire(a, f):
    a = np.ascontiguousarray(np.clip(a, 0, 1).astype(np.float32))
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8)); b.set_pixels(oiio.ROI(), a); b.write(f)
def reduire(a, k):
    h, w = a.shape[0] // k * k, a.shape[1] // k * k
    return a[:h, :w].reshape(h // k, k, w // k, k, 3).mean((1, 3))
def medaillon(px, p=C.CIEL):
    R = F.R_MED
    n = int(2 * R * px)
    Y, X = np.mgrid[0:n, 0:n]
    x, y = (X.ravel() + .5) / px - R, R - (Y.ravel() + .5) / px
    c, e = C.galaxie(x / (0.94 * R), y / (0.94 * R), 0.94 * R, p, g=0, aa=.5 / px)
    c[np.hypot(x, y) > R] = (.6, .6, .6)
    return c.reshape(n, n, 3)
def croissant(px, p=C.CIEL):
    y0, y1, z0, z1 = -222, -52, -22, 46
    w, h = int((y1 - y0) * px), int((z1 - z0) * px)
    Yp, Xp = np.mgrid[0:h, 0:w]
    y, z = y0 + (Xp.ravel() + .5) / px, z1 - (Yp.ravel() + .5) / px
    t, n, W, s = F.coord_croissant(y, z)
    c, k, g = F.fenetre(t, W)
    col = np.full((len(y), 3), .6, np.float32)
    dans = (n > 0) & (n < W) & (t > 0) & (t < 1)
    col[dans] = (.66, .67, .70)
    i = np.nonzero(dans & (np.abs(n - c) < k))[0]
    import peindre_andromeda_sheriff as Pe
    col[i] = Pe.ciel_croissant(s[i], (n - c)[i], t[i], p, .5 / px)[0]
    col[dans & (np.abs(n - c) >= k) & (np.abs(n - c) < k + F.L_FILET) & (g > .3)] = (.83, .63, .29)
    return col.reshape(h, w, 3)
if __name__ == "__main__":
    S = sys.argv[1]
    px = 24
    m, q = medaillon(px), None
    ecrire(m, os.path.join(S, "ciel_medaillon.png"))
    petit = np.repeat(np.repeat(reduire(m, px // 2 * 1), 8, 0), 8, 1)
    ecrire(petit, os.path.join(S, "ciel_medaillon_petit.png"))
    if "croissant" in sys.argv:
        q = croissant(10)
        ecrire(q, os.path.join(S, "ciel_croissant.png"))
        ecrire(np.repeat(np.repeat(reduire(q, 10), 6, 0), 6, 1), os.path.join(S, "ciel_croissant_petit.png"))
