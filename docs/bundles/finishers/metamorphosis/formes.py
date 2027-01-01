# -*- coding: utf-8 -*-
"""
METAMORPHOSIS : LE DESSIN (numpy seul) des deux ailes et des deux facettes de la chrysalide. Lu par effets.py (Blender).
Le trait est celui du couteau : mêmes fonctions (formes_monarch.py), mêmes cellules en éventail aux coins ronds, même pointe noire à trois
fenêtres, même rangée unique de gros points blancs. Unités : studs. Aile : x vers le bout, y vers le haut, charnière sur x = 0.
    python -I -B formes.py <apercu.png>     (aperçu à plat)
"""
import math
import os
import sys
sys.dont_write_bytecode = True
import numpy as np
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(D, "..", "..", "..", "..", "blender", "couteaux", "monarch")))
import formes_monarch as Fo

PAS = 0.02


def festonner(P, n, a):
    """la ligne P en n festons (creux de profondeur a entre deux)"""
    L = Fo.longueur(P)
    s = np.linspace(0, L[-1], n * 5 + 1)
    Q = Fo.le_long(P, s)
    t = np.gradient(Q, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    N = np.stack([-t[:, 1], t[:, 0]], 1)
    return Q - N * (a * (1 - np.abs(np.sin(np.pi * s / L[-1] * n))) ** 2)[:, None]


class Aile:
    """marge : (bord d'attaque, bord du dehors, bord du corps) ; nerv : Béziers ; noir : la ligne au-delà de laquelle tout est noir"""

    def __init__(s, attaque, dehors, corps, marges, nerv, noir, fenetres, nb, festons, a):
        s.attaque, s.corps = Fo.courbe(attaque, 8), Fo.courbe(corps, 8)
        s.dehors0 = Fo.courbe(dehors, 10)
        s.dehors = festonner(s.dehors0, festons, a)
        s.marges, s.nerv, s.noir, s.fenetres, s.nb = marges, nerv, noir, fenetres, nb
        s.contour = Fo.simplifier(np.concatenate([s.attaque, s.dehors[1:], s.corps[1:-1]]), .027)
        s.points = s._points()

    def champ(s, X, Y):
        c = np.concatenate([s.attaque, s.dehors0[1:], s.corps[1:-1]])
        sg = np.where(Fo.dedans(X, Y, c), 1, -1)
        F = np.full(X.shape, 9.0)
        for P, m in zip((s.attaque, s.dehors0, s.corps), s.marges):
            F = Fo.mini_doux(F, sg * Fo.dist_ligne(X, Y, P) - m, .05)
        for p, l0, l1 in s.nerv:
            P = Fo.bezier(*p)
            F = Fo.mini_doux(F, Fo.dist_ligne(X, Y, P, np.linspace(l0, l1, len(P)) / 2), .09)
        if s.noir:
            P = Fo.bezier(*s.noir)
            F = Fo.mini_doux(F, np.interp(Y, P[::-1, 1], P[::-1, 0]) - X, .08)
        for cx, cy, a, b, ang in s.fenetres:
            k, q = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            u, v = (X - cx) * k + (Y - cy) * q, -(X - cx) * q + (Y - cy) * k
            F = np.maximum(F, (1 - np.hypot(u / a, v / b)) * b)
        return F

    def cellules(s, tol=.036, mini=.035):
        x, y = np.arange(-.3, 3.9, PAS), np.arange(-3.2, 3.3, PAS)
        F = s.champ(*np.meshgrid(x, y))
        out = []
        for c in Fo.contours(F, x[0], y[0], PAS):
            if aire(c) < 0:
                c = c[::-1]
            if aire(c) > mini:
                for _ in range(3):
                    c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
                out.append(Fo.simplifier(c, tol))
        return out

    def _points(s):
        """une seule rangée de gros points, au milieu du bord noir, un par feston"""
        P, _ = Fo.decaler_contour(np.concatenate([s.attaque, s.dehors0[1:], s.corps[1:-1]]), -s.marges[1] * .52)
        n = len(s.attaque)
        P = P[n - 1:n - 1 + len(s.dehors0)]
        L = Fo.longueur(P)
        return [(*Fo.le_long(P, L[-1] * (k + .5) / s.nb), .088 + .022 * math.sin(math.pi * (k + .7) / s.nb)) for k in range(s.nb)]


def aire(p):
    p = np.asarray(p)
    return .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])


_A = (.16, .36)
AVANT = Aile(
    attaque=[(.06, .62), (.40, 1.12), (1.10, 1.84), (1.95, 2.44), (2.72, 2.80), (3.16, 2.90)],
    dehors=[(3.16, 2.90), (3.47, 2.72), (3.50, 2.24), (3.34, 1.62), (3.20, 1.00), (3.06, .34), (2.78, -.06)],
    corps=[(2.78, -.06), (1.9, -.10), (.9, -.09), (.06, -.06), (.06, .62)],
    marges=(.13, .36, .10),
    nerv=[((_A, (1.20, 1.66), (2.62, 2.44)), .15, .11), ((_A, (1.55, 1.34), (3.15, 2.02)), .13, .10), ((_A, (1.60, .84), (3.10, 1.22)), .13, .10),
          ((_A, (1.50, .44), (3.0, .50)), .12, .09), (((1.50, 1.90), (1.98, 1.26), (1.62, .40)), .11, .09)],
    noir=((2.16, 2.80), (2.34, 2.06), (3.02, 1.40)),
    fenetres=[(2.62, 2.36, .25, .12, 42), (2.92, 1.94, .24, .115, 62), (3.00, 2.44, .17, .09, 52)],
    nb=8, festons=8, a=.055)
_B = (.18, -.18)
ARRIERE = Aile(
    attaque=[(.06, .10), (.60, .30), (1.35, .38), (2.05, .26), (2.58, -.02)],
    dehors=[(2.58, -.02), (2.92, -.42), (3.04, -1.00), (2.90, -1.68), (2.50, -2.26), (1.92, -2.64), (1.36, -2.74), (.92, -2.50)],
    corps=[(.92, -2.50), (.56, -1.86), (.30, -1.05), (.10, -.42), (.06, .10)],
    marges=(.10, .36, .11),
    nerv=[((_B, (1.40, -.02), (2.75, -.50)), .13, .09), ((_B, (1.35, -.46), (2.72, -1.34)), .12, .09), ((_B, (1.10, -.80), (2.18, -2.24)), .12, .09),
          ((_B, (.72, -1.05), (1.34, -2.55)), .12, .09), (((1.28, .25), (1.52, -.62), (.52, -1.30)), .11, .09)],
    noir=None, fenetres=[], nb=9, festons=9, a=.055)


# ------------------------------------------------------------------ la facette : u = de l'arête (0) à la couture (1), h = la hauteur (studs)
H_ANNEAU = (4.18, 4.66)
U_ECH = 1.36                                         # (largeur d'une facette au ventre : pour dessiner sans déformer)


class Facette(Aile):
    """une aile repliée dans l'émail : trois cellules qui descendent en éventail"""

    def __init__(s):
        s.nerv = [(((.10, 4.10), (.42, 2.75), (1.34, 2.02)), .10, .09), (((.10, 4.10), (.26, 2.15), (1.02, 1.18)), .10, .09)]
        s.c = Fo.courbe([(.17, 3.92), (.62, 3.98), (1.20, 3.90), (1.22, 3.30), (1.21, 2.40), (1.14, 1.60), (.86, 1.00), (.48, .84), (.21, 1.14), (.15, 2.0), (.17, 3.92)], 8)[:-1]

    def champ(s, U, H):
        F = np.where(Fo.dedans(U, H, s.c), 1, -1) * Fo.dist_ligne(U, H, np.concatenate([s.c, s.c[:1]]))
        for p, l0, l1 in s.nerv:
            P = Fo.bezier(*p)
            F = Fo.mini_doux(F, Fo.dist_ligne(U, H, P, np.linspace(l0, l1, len(P)) / 2), .09)
        return F

    def niveau(s, v, tol=.02):
        x, y = np.arange(-.1, 1.5, PAS), np.arange(.3, 4.3, PAS)
        F = s.champ(*np.meshgrid(x, y))
        r = []
        for c in Fo.contours(F - v, x[0], y[0], PAS):
            if aire(c) < 0:
                c = c[::-1]
            if aire(c) > .03:
                for _ in range(2):
                    c = (np.roll(c, 1, 0) + 2 * c + np.roll(c, -1, 0)) / 4
                r.append(c)
        return r


def apercu(f):
    import OpenImageIO as oiio
    k = 100
    X, Y = np.meshgrid(np.arange(-4, 4, 1 / k), np.arange(3.3, -3.2, -1 / k))
    im = np.full(X.shape + (3,), (.62, .74, .87))
    for a in (ARRIERE, AVANT):
        x = np.abs(X)
        im[Fo.dedans(x, Y, a.contour)] = (.07, .065, .075)
        n = 0
        for c in a.cellules():
            n += len(c)
            im[Fo.dedans(x, Y, c)] = (.92, .46, .08)
        for px, py, r in a.points:
            im[np.hypot(x - px, Y - py) < r] = (.93, .91, .87)
        print("contour", len(a.contour), "cellules", [len(c) for c in a.cellules()], n)
    fa = Facette()
    U, H = np.meshgrid(np.arange(-1.45, 1.45, 1 / k), np.arange(4.8, 0, -1 / k))
    i2 = np.full(U.shape + (3,), (.16, .65, .49))
    F = fa.champ(np.abs(U), H)
    i2[F > -.055] = (.85, .65, .28)
    i2[F > 0] = (.92, .46, .08)
    im[:480, 400 - 145:400 + 145][:] = im[:480, 400 - 145:400 + 145]
    g = np.full((max(im.shape[0], 480), im.shape[1] + 320, 3), .2)
    g[:im.shape[0], :im.shape[1]] = im
    g[:480, im.shape[1] + 15:im.shape[1] + 305] = i2
    b = oiio.ImageBuf(oiio.ImageSpec(g.shape[1], g.shape[0], 3, oiio.UINT8))
    b.set_pixels(oiio.ROI(), np.ascontiguousarray(g.astype(np.float32)))
    b.write(f)


if __name__ == "__main__":
    apercu(sys.argv[1])
