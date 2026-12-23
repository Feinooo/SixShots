# -*- coding: utf-8 -*-
"""MOSQUITO : textures de particules, dessinées ici au point près (aucune image extérieure, aucune photo).
"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I build_textures.py      (numpy seul, ~15 s)
MQ_Silhouette (planche 2x2, 512 px ; la même en 1024 px à côté), MQ_Eclair, MQ_Onde, MQ_Perle, MQ_Lueur, MQ_Brume, MQ_Frisson (256 px)."""
import math
import os
import struct
import zlib
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SUR = 4


def png(nom, rgba):
    a = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, l = a.shape[:2]
    brut = b"".join(b"\0" + a[i].tobytes() for i in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(os.path.join(ICI, nom), "wb").write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    b = max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max())
    print("%-24s %d x %d, alpha maxi %d, alpha au bord %d, moyenne %.3f" % (nom, l, h, a[..., 3].max(), b, a[..., 3].mean() / 255))


def grille(n):
    v = (np.arange(n * SUR) + .5) / (n * SUR) * 2 - 1
    return np.meshgrid(v, -v)


def reduire(g, a):
    """gris g et alpha a (suréchantillonnés) -> RGBA."""
    n = a.shape[0] // SUR
    a = np.clip(a, 0, 1)
    m = a.reshape(n, SUR, n, SUR).mean((1, 3))
    c = (np.broadcast_to(g, a.shape) * a).reshape(n, SUR, n, SUR).mean((1, 3))
    s = np.where(m > 1e-4, c / np.maximum(m, 1e-4), np.broadcast_to(g, a.shape).reshape(n, SUR, n, SUR).mean((1, 3)))
    return np.dstack([s, s, s, m])


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def courbe(p, n=8):
    """Catmull-Rom : n points par tronçon."""
    p = np.asarray(p, float)
    out = []
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        ta = (b - p[i - 1]) / 2 if i else b - a
        tb = (p[i + 2] - a) / 2 if i + 2 < len(p) else b - a
        for k in range(n):
            u = k / n
            out.append(a * (2 * u ** 3 - 3 * u * u + 1) + ta * (u ** 3 - 2 * u * u + u) + b * (-2 * u ** 3 + 3 * u * u) + tb * (u ** 3 - u * u))
    return np.array(out + [p[-1]])


def trait(X, Y, pts, r, dist=False):
    """Trait de rayon variable le long de pts : couverture 0..1 (ou distance signée, > 0 dedans)."""
    pts = np.asarray(pts, float)
    r = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(r)), r) if len(r) != len(pts) else np.asarray(r)
    d = np.full(X.shape, -9.0)
    for (x0, y0), (x1, y1), r0, r1 in zip(pts[:, :2], pts[1:, :2], r, r[1:]):
        m = max(r0, r1) + .02
        if not dist:
            i = (X[0] > min(x0, x1) - m) & (X[0] < max(x0, x1) + m)
            j = (Y[:, 0] > min(y0, y1) - m) & (Y[:, 0] < max(y0, y1) + m)
            if not i.any() or not j.any():
                continue
            z = np.ix_(j, i)
        else:
            z = np.s_[:, :]
        dx, dy = x1 - x0, y1 - y0
        q = dx * dx + dy * dy
        t = np.clip(((X[z] - x0) * dx + (Y[z] - y0) * dy) / q, 0, 1) if q > 1e-12 else 0
        d[z] = np.maximum(d[z], r0 + (r1 - r0) * t - np.hypot(X[z] - x0 - dx * t, Y[z] - y0 - dy * t))
    if dist:
        return d
    px = X[0, 1] - X[0, 0]
    return np.clip(d / px + .5, 0, 1)


def polygone(X, Y, p):
    out = np.zeros(X.shape)
    i, j = (X[0] > p[:, 0].min()) & (X[0] < p[:, 0].max()), (Y[:, 0] > p[:, 1].min()) & (Y[:, 0] < p[:, 1].max())
    if not i.any() or not j.any():
        return out
    z = np.ix_(j, i)
    X, Y = X[z], Y[z]
    ins = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        if y0 != y1:
            c = (Y > min(y0, y1)) & (Y <= max(y0, y1))
            ins ^= c & (X < x0 + (Y - y0) * (x1 - x0) / (y1 - y0))
    out[z] = ins
    return out


# ------------------------------------------------ le moustique : un squelette 3D (x = côté, y = arrière, z = haut) projeté
AV = [(0, .010), (.05, .013), (.12, .026), (.26, .044), (.45, .055), (.64, .058), (.80, .049), (.90, .033), (.965, .013), (1, -.016)]
AR = [(0, -.010), (.04, -.015), (.09, -.036), (.16, -.066), (.28, -.100), (.44, -.120), (.60, -.124), (.75, -.111), (.87, -.084), (.95, -.052), (1, -.016)]
NERV = [[(.01, .003), (.16, .012), (.40, .031), (.64, .036), (.835, .043)], [(.20, .015), (.32, .010), (.50, .012), (.66, .012), (.80, .024), (.925, .024)], [(.66, .012), (.78, .007), (.985, -.004)],
        [(.32, .010), (.46, -.008), (.70, -.020), (.972, -.034)], [(.01, -.001), (.16, -.012), (.40, -.036), (.62, -.050), (.76, -.049), (.945, -.054)], [(.62, -.050), (.74, -.066), (.855, -.087)],
        [(.02, -.004), (.14, -.028), (.30, -.064), (.50, -.083), (.715, -.113)], [(.30, -.064), (.40, -.090), (.50, -.121)], [(.14, -.028), (.20, -.060), (.275, -.098)]]


def rot(ax, d):
    c, s = math.cos(math.radians(d)), math.sin(math.radians(d))
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


def aile3d(uv, s, leve, recul):
    """(u, f) -> 3D. leve = degrés au-dessus de l'horizontale, recul = degrés vers l'arrière."""
    uv = np.asarray(uv, float)
    u, f = uv[:, 0], uv[:, 1]
    p = np.stack([u * .80, -f * 1.05 + .05 * u ** 1.6, .06 * np.sin(np.pi * u) - .03 * u ** 3], 1)
    p = p @ rot("x", 24).T @ rot("z", recul).T @ rot("y", -leve).T
    p[:, 0] *= s
    return p + np.array([.035 * s, -.01, .075])


def moustique(X, Y, lacet, tangage, roulis, leve, recul, ech, dec):
    """Une pose : renvoie l'alpha. lacet 90 = profil, la tête à gauche."""
    M = rot("x", tangage) @ rot("y", roulis) @ rot("z", lacet)
    V = lambda p: ((np.atleast_2d(np.asarray(p, float)) @ M.T)[:, [0, 2]] * [1, 1] * ech + dec)
    prof = lambda p: float((np.atleast_2d(np.asarray(p, float)) @ M.T)[:, 1].mean())
    A = np.zeros(X.shape)

    def pose(c, a):
        nonlocal A
        A = np.maximum(A, c * a) if a >= 1 else A + (1 - A) * c * a
    ailes = []
    cont = [(u, np.interp(u, *zip(*AV))) for u in np.linspace(0, .985, 40)] + [(1, -.016)] + [(u, np.interp(u, *zip(*AR))) for u in np.linspace(.985, 0, 40)]
    c2 = courbe([(u, f) for u, f in AV] + [(u, f) for u, f in AR[-2::-1]], 6)
    for s in (1, -1):
        ailes.append((prof(aile3d(cont, s, leve, recul)), s))
    ailes.sort(reverse=True)                                       # la plus loin d'abord

    def aile(s, fond, trait_a):
        pose(polygone(X, Y, V(aile3d(c2, s, leve, recul))), fond)
        pose(trait(X, Y, V(aile3d(c2, s, leve, recul)), [.0060 * ech] * 2), trait_a)
        pose(trait(X, Y, V(aile3d([(u, np.interp(u, *zip(*AV))) for u in np.linspace(0, .96, 24)], s, leve, recul)), [.0125 * ech, .0070 * ech]), 1)
        for n in NERV:
            pose(trait(X, Y, V(aile3d(courbe(n, 5), s, leve, recul)), [.0062 * ech, .0040 * ech]), trait_a)
    aile(ailes[0][1], .26, .62)
    # abdomen effilé, annelé
    ab = courbe([(0, .085, -.012), (0, .20, -.012), (0, .36, -.045), (0, .52, -.115), (0, .60, -.165)], 10)
    pose(trait(X, Y, V(ab), np.interp(np.linspace(0, 1, len(ab)), [0, .08, .30, .55, .80, 1], [.030, .030, .046, .044, .028, .008]) * ech), 1)
    va = V(ab)
    for k in (11, 20, 29):                                         # les anneaux du moustique tigre : trois fentes plus claires
        t = va[k + 1] - va[k - 1]
        n = np.array([-t[1], t[0]]) / (np.linalg.norm(t) + 1e-9) * .060 * ech
        A *= 1 - .62 * trait(X, Y, [va[k] - n, va[k] + n], [.0068 * ech] * 2)
    # pattes : fines, genoux hauts et nets, arrière relevées
    P = [[(.036, -.075, -.060), (.150, -.190, .035), (.165, -.255, -.165), (.120, -.235, -.330)], [(.044, -.010, -.074), (.200, .050, .060), (.225, .125, -.180), (.185, .225, -.365)],
         [(.036, .050, -.064), (.165, .200, .160), (.220, .425, -.050), (.185, .660, .130)]]
    for s in (1, -1):
        for l in P:
            l = np.array(l) * [s, 1, 1]
            for q, (a, b) in enumerate(zip(l, l[1:])):             # chaque tronçon à peine cambré, coude franc
                m = (a + b) / 2 + np.array([.012 * s, 0, (.012, -.008, -.010)[q]])
                r = (.0135, .0100, .0072, .0030)
                pose(trait(X, Y, V(courbe([a, m, b], 5)), [r[q] * ech, r[q + 1] * ech]), 1)
            for c in l[1:-1]:
                pose(trait(X, Y, V([c, c + [0, .001, 0]]), [.0125 * ech] * 2), 1)
    # corps : tête, cou, thorax bossu
    th = courbe([(0, -.115, -.012), (0, -.060, .008), (0, .010, .006), (0, .075, -.010)], 8)
    pose(trait(X, Y, V(th), np.interp(np.linspace(0, 1, len(th)), [0, .30, .62, 1], [.046, .086, .080, .040]) * ech), 1)
    pose(trait(X, Y, V([(0, -.12, -.022), (0, -.18, -.050)]), [.028 * ech, .022 * ech]), 1)
    for s in (1, -1):
        pose(trait(X, Y, V([(.016 * s, -.200, -.052), (.018 * s, -.212, -.060)]), [.043 * ech, .040 * ech]), 1)
    # trompe, palpes, antennes en plume
    pose(trait(X, Y, V(courbe([(0, -.225, -.078), (0, -.330, -.165), (0, -.455, -.285)], 6)), [.0150 * ech, .0115 * ech, .0100 * ech, .0035 * ech]), 1)
    for s in (1, -1):
        pose(trait(X, Y, V(courbe([(.012 * s, -.230, -.070), (.034 * s, -.285, -.105), (.030 * s, -.335, -.150)], 5)), [.0075 * ech, .0070 * ech, .0025 * ech]), 1)
        an = courbe([(.014 * s, -.225, -.022), (.050 * s, -.300, .035), (.120 * s, -.365, .085), (.200 * s, -.385, .105)], 6)
        pose(trait(X, Y, V(an), [.0062 * ech, .0032 * ech]), 1)
        for i in range(3, len(an) - 1, 2):
            t = an[i + 1] - an[i - 1]
            t /= np.linalg.norm(t)
            n = np.cross(t, [0, -1, .25])
            n /= np.linalg.norm(n)
            L = .058 * math.sin(math.pi * (i / len(an)) ** .8) + .010
            for c in (1, -1):
                pose(trait(X, Y, V([an[i], an[i] + (n * c * .7 + t * .75) * L]), [.0042 * ech, .0014 * ech]), 1)
    aile(ailes[1][1], .40, .85)
    return A


def silhouettes(n):
    X, Y = grille(n // 2)
    poses = [(-90, 0, 0, 58, 22, 1.42, (-.10, -.12)),              # profil, ailes hautes
             (-90, 14, 0, 4, 34, 1.42, (-.10, .10)),               # profil, nez bas, ailes basses qui filent en arrière
             (-46, -20, -8, 40, 12, 1.40, (-.02, -.10)),           # trois quarts avant, ailes en V
             (138, -24, 10, 24, 18, 1.36, (.02, .02))]             # trois quarts arrière, il s'éloigne
    c = [reduire(1.0, moustique(X, Y, *p)) for p in poses]
    return np.vstack([np.hstack(c[:2]), np.hstack(c[2:])])


# ------------------------------------------------ les autres
def eclair():
    """Une goutte percée : un noyau en larme, cinq jets fins et courbes, inégaux, qui tournent tous dans le même sens."""
    X, Y = grille(256)
    R = np.hypot(X, Y)
    a = np.zeros(X.shape)
    for ang, lg, cb, r0 in ((8, .93, .62, .032), (76, .56, .74, .025), (131, .80, .56, .029), (207, .47, .80, .023), (274, .70, .66, .028)):
        t = np.linspace(0, 1, 26)
        th = np.radians(ang) + cb * t ** 1.3
        p = np.stack([np.cos(th) * lg * t, np.sin(th) * lg * t], 1)
        r = r0 * (1 - t) ** 1.15 + .0030 * (1 - t ** 6)
        d = trait(X, Y, p, r, True)
        a = np.maximum(a, lisse(d, -.006, .004))
        a = np.maximum(a, .42 * np.exp(-np.clip(-d, 0, None) / .035) * (1 - lisse(R, .55, .95)))
        # une perle détachée au bout du jet
        e = np.radians(ang) + cb * 1.22
        q = np.array([math.cos(e), math.sin(e)]) * min(.93, lg * 1.13)
        a = np.maximum(a, lisse(.016 * (lg + .25) - np.hypot(X - q[0], Y - q[1]), -.006, .004) * .9)
    lar = trait(X, Y, [(-.018, -.030), (.010, .016), (.030, .048)], [.086, .066, .040], True)
    a = np.maximum(a, lisse(lar, -.02, .015))
    a = np.maximum(a, .70 * np.exp(-(R / .21) ** 2))
    trou = np.hypot((X + .020) / .027, (Y + .033) / .036)          # le trou de l'aiguille
    a = a * (1 - .80 * np.exp(-trou ** 4))
    return reduire(1.0, a)


def onde():
    """Anneau fin : deux fils irréguliers reliés par des nervures, comme un bord d'aile refermé en cercle."""
    X, Y = grille(256)
    R, TH = np.hypot(X, Y), np.arctan2(Y, X)
    ext = .895 + .012 * np.sin(5 * TH + .6) + .009 * np.sin(9 * TH + 2.1) + .005 * np.sin(17 * TH + 1.0)
    int_ = .815 + .018 * np.sin(4 * TH + 2.4) + .012 * np.sin(7 * TH + .3) + .008 * np.sin(13 * TH + 4.0)
    a = np.exp(-((R - ext) / .0135) ** 2)
    a = np.maximum(a, .70 * np.exp(-((R - int_) / .0075) ** 2))
    al = np.random.default_rng(8)
    t = 0.0
    while t < 2 * math.pi - .10:
        s = .10 + .16 * al.random()
        inc = al.uniform(-.09, .09)
        f = np.clip((R - int_) / (ext - int_), 0, 1)
        d = (TH - (t + inc * f) + np.pi) % (2 * np.pi) - np.pi
        a = np.maximum(a, .62 * np.exp(-(d * R / .0062) ** 2) * (R > int_ - .004) * (R < ext + .004))
        if al.random() < .38:                                      # petite fourche, comme au bout d'une nervure
            g = d - .045 * np.clip((f - .45) / .55, 0, 1) * (1 if inc > 0 else -1)
            a = np.maximum(a, .55 * np.exp(-(g * R / .0055) ** 2) * (f > .45) * (f < 1))
        t += s
    a = np.maximum(a, .16 * lisse(R, int_ - .20, int_) * (R <= int_))                      # traînée douce vers l'intérieur
    a = np.maximum(a, .24 * ((R > int_) & (R < ext)))                                       # membrane
    a = np.maximum(a, .30 * np.exp(-((R - ext) / .040) ** 2))
    return reduire(1.0, a * (1 - lisse(R, .955, .995)))


def perle():
    """Goutte lumineuse, tête en haut (le sens de la marche), traîne en bas ; reflet en croissant, halo court."""
    X, Y = grille(256)
    y = np.linspace(.36, -.78, 40)
    u = np.linspace(0, 1, 40)
    r = .250 * np.sqrt(np.clip(1 - (u / 1.0) ** .85, 0, 1)) * (1 - .55 * u) + .001
    d = trait(X, Y, np.stack([0 * y, y], 1), r, True)
    a = lisse(d, -.012, .010)
    halo = .55 * np.exp(-np.clip(-d, 0, None) / .075)
    g = .74 + .26 * lisse(d, .02, .17)
    rf = np.hypot(X + .085, Y - .44)
    croissant = lisse(.115 - rf, 0, .02) * lisse(np.hypot(X + .045, Y - .395) - .100, 0, .02)
    g = np.maximum(g, croissant)
    g = np.where(d > 0, g * (1 - .16 * lisse(d, .0, .035) * (1 - lisse(d, .035, .07))), g)
    R = np.hypot(X, Y)
    return reduire(np.clip(g, 0, 1), np.maximum(a, halo) * (1 - lisse(R, .86, .995)))


def lueur():
    X, Y = grille(256)
    R = np.hypot(X, Y)
    a = (.62 * np.exp(-(R / .30) ** 2) + .38 * np.exp(-(R / .55) ** 2)) * (1 - lisse(R, .55, .985))
    return reduire(1.0, a)


def bruit(X, Y, graine, f):
    """Bruit de valeurs lisse."""
    g = np.random.default_rng(graine).random((64, 64))
    x, y = (X + 2) * f, (Y + 2) * f
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)
    G = lambda a, b: g[a % 64, b % 64]
    return (G(i, j) * (1 - u) + G(i + 1, j) * u) * (1 - v) + (G(i, j + 1) * (1 - u) + G(i + 1, j + 1) * u) * v


def brume():
    """Volute sombre : une fumée qui s'enroule (deux bras de spirale effilochés)."""
    X, Y = grille(256)
    wx = sum(bruit(X, Y, 3 + k, 1.7 * 2 ** k) / 2 ** k for k in range(4)) - .94
    wy = sum(bruit(X, Y, 23 + k, 1.7 * 2 ** k) / 2 ** k for k in range(4)) - .94
    x, y = X + .30 * wx + .06, Y + .30 * wy - .02
    R, TH = np.hypot(x, y * 1.08), np.arctan2(y, x)
    ph = TH + 3.9 * np.log(R + .10)
    bras = (.5 + .5 * np.cos(ph)) ** 1.6 * .80 + (.5 + .5 * np.cos(2 * ph + 1.3)) ** 3 * .30
    fin = sum(bruit(x, y, 43 + k, 3.2 * 2 ** k) / 2 ** k for k in range(4)) / 1.88
    a = 1.45 * (.26 + bras) * (.35 + 1.05 * fin) * np.exp(-(R / .66) ** 3) * (1 - lisse(np.hypot(X, Y), .60, .97))
    g = .10 + .22 * lisse(bras * fin, .10, .62)
    return reduire(g, np.clip(a * 1.05, 0, .92))


def frisson():
    """Une aile qui bat : éventail flou, plus dense aux deux bouts de la course (là où l'aile s'arrête). Attache en bas au centre."""
    X, Y = grille(256)
    ox, oy, L = 0.0, -.90, 1.78
    R, TH = np.hypot(X - ox, Y - oy), np.arctan2(X - ox, Y - oy)
    u = R / L
    av, ar = np.interp(u, *zip(*AV)) * 2.05, -np.interp(u, *zip(*AR)) * 2.05
    a = np.zeros(X.shape)
    lim = math.radians(36)
    N = 61
    for k in range(N):
        q = k / (N - 1) - .5
        s = .55 * math.sin(math.pi * q) + .90 * q                  # position de l'aile : un peu plus lente aux extrémités
        d = np.sin(TH - s * lim) * R / 1.0
        dedans = lisse(d + av * .52, 0, .05) * lisse(ar * .52 - d, 0, .05) * (u < 1)
        a += dedans * (.80 + .20 * abs(s) ** 3)
    a = a / N * 2.6
    for s, f in ((-1, 1), (1, 1), (-.72, .45), (.70, .45), (-.25, .28), (.28, .28)):       # quelques positions figées, nettes, avec leur bord d'attaque
        d = np.sin(TH - s * lim) * R
        sg = 1 if s > 0 else -1
        a = np.maximum(a, a + .34 * f * np.exp(-((d - sg * av * .50) / .010) ** 2) * (u < .97) * (u > .03))
        for q in (.15, -.30, -.62):
            a += .10 * f * np.exp(-((d - sg * av * q) / .006) ** 2) * lisse(u, .06, .25) * (1 - lisse(u, .75, .95))
    a *= lisse(u, .015, .10) * (1 - lisse(u, .80, 1.0) * .75)
    return reduire(1.0, np.clip(a, 0, .95) * (1 - lisse(np.maximum(np.abs(X), np.abs(Y)), .93, .995)))


if __name__ == "__main__":
    g = silhouettes(1024)
    png("MQ_Silhouette_1024.png", g)
    m = g[..., 3].reshape(512, 2, 512, 2).mean((1, 3))
    png("MQ_Silhouette.png", np.dstack([np.ones_like(m)] * 3 + [m]))
    png("MQ_Eclair.png", eclair())
    png("MQ_Onde.png", onde())
    png("MQ_Perle.png", perle())
    png("MQ_Lueur.png", lueur())
    png("MQ_Brume.png", brume())
    png("MQ_Frisson.png", frisson())
