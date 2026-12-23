# -*- coding: utf-8 -*-
"""CURSED TREASURE : textures de particules, dessinées ici au point près (aucune image extérieure).
"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I build_textures.py [noms]     (numpy seul, ~40 s)
PI_Eclair, PI_Fumee, PI_Poussiere, PI_Onde, PI_Lueur, PI_Flamme (256 px), PI_Spectre (512 px). La planche PI_Piece vient de build_piece.py.
Tout est blanc ou gris neutre : le jeu donne la teinte."""
import math
import os
import struct
import sys
import zlib
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
SUR = 3


def png(nom, rgba, dossier=None):
    a = (np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8)
    h, l = a.shape[:2]
    brut = b"".join(b"\0" + a[i].tobytes() for i in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(os.path.join(dossier or ICI, nom), "wb").write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", l, h, 8, 6, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    b = max(a[0, :, 3].max(), a[-1, :, 3].max(), a[:, 0, 3].max(), a[:, -1, 3].max())
    print("%-20s %d x %d, alpha maxi %d, alpha au bord %d, moyenne %.3f" % (nom, l, h, a[..., 3].max(), b, a[..., 3].mean() / 255))


def lire(chemin):
    """Relit un PNG RGBA 8 bits sans filtre (les nôtres)."""
    d = open(chemin, "rb").read()
    w, h = struct.unpack(">II", d[16:24])
    i, z = 8, b""
    while i < len(d):
        n, t = struct.unpack(">I", d[i:i + 4])[0], d[i + 4:i + 8]
        if t == b"IDAT":
            z += d[i + 8:i + 8 + n]
        i += 12 + n
    return np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1 + w * 4)[:, 1:].reshape(h, w, 4) / 255.0


def grille(n):
    v = (np.arange(n * SUR) + .5) / (n * SUR) * 2 - 1
    return np.meshgrid(v, -v)


def reduire(g, a):
    """gris g et alpha a (suréchantillonnés) -> RGBA."""
    n = a.shape[0] // SUR
    a = np.clip(a, 0, 1)
    g = np.broadcast_to(np.clip(g, 0, 1), a.shape)
    m = a.reshape(n, SUR, n, SUR).mean((1, 3))
    c = (g * a).reshape(n, SUR, n, SUR).mean((1, 3))
    s = np.where(m > 1e-4, c / np.maximum(m, 1e-4), g.reshape(n, SUR, n, SUR).mean((1, 3)))
    return np.dstack([s, s, s, m])


def lisse(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def courbe(p, n=8):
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


def trait(X, Y, pts, r):
    """Distance signée (> 0 dedans) à un trait de rayon variable."""
    pts = np.asarray(pts, float)
    r = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(r)), r) if len(r) != len(pts) else np.asarray(r)
    d = np.full(X.shape, -9.0)
    for (x0, y0), (x1, y1), r0, r1 in zip(pts[:, :2], pts[1:, :2], r, r[1:]):
        dx, dy = x1 - x0, y1 - y0
        q = dx * dx + dy * dy
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / q, 0, 1) if q > 1e-12 else 0
        d = np.maximum(d, r0 + (r1 - r0) * t - np.hypot(X - x0 - dx * t, Y - y0 - dy * t))
    return d


def poly(X, Y, p):
    """Distance signée (> 0 dedans) à un polygone."""
    p = np.asarray(p, float)
    d, ins = np.full(X.shape, 9.0), np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        dx, dy = x1 - x0, y1 - y0
        q = max(dx * dx + dy * dy, 1e-12)
        t = np.clip(((X - x0) * dx + (Y - y0) * dy) / q, 0, 1)
        d = np.minimum(d, np.hypot(X - x0 - dx * t, Y - y0 - dy * t))
        if y0 != y1:
            c = (Y > min(y0, y1)) & (Y <= max(y0, y1))
            ins ^= c & (X < x0 + (Y - y0) * dx / dy)
    return np.where(ins, d, -d)


def bruit(X, Y, graine, f):
    """Bruit de valeurs lisse."""
    g = np.random.default_rng(graine).random((64, 64))
    x, y = (X + 2) * f, (Y + 2) * f
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)
    G = lambda a, b: g[a % 64, b % 64]
    return (G(i, j) * (1 - u) + G(i + 1, j) * u) * (1 - v) + (G(i, j + 1) * (1 - u) + G(i + 1, j + 1) * u) * v


def fbm(X, Y, graine, f, n=4):
    return sum(bruit(X, Y, graine + k, f * 2 ** k) / 2 ** k for k in range(n)) / (2 - 2 ** (1 - n))


# ------------------------------------------------
def eclair():
    """Éclat du tir : une gerbe de poudre à canon. Un coeur déchiré, couché d'un côté, et des grains brûlants projetés en éventail."""
    X, Y = grille(256)
    al = np.random.default_rng(17)
    cx, cy = -.10, -.08                                             # le départ n'est pas au centre : la gerbe part vers le haut à droite
    x, y = X - cx, Y - cy
    R, TH = np.hypot(x, y), np.arctan2(y, x)
    d0 = math.radians(34)                                           # axe de la gerbe
    dt = (TH - d0 + np.pi) % (2 * np.pi) - np.pi
    # coeur : langues de feu irrégulières, longues dans l'axe, presque rien derrière
    bord = .13 + .06 * np.exp(-(dt / 1.5) ** 2)
    for a, l, w in ((-.62, .30, .13), (-.30, .52, .10), (-.05, .40, .09), (.16, .68, .085), (.47, .38, .11), (.86, .27, .13), (1.55, .13, .16), (-1.25, .16, .15), (2.7, .08, .22)):
        bord = np.maximum(bord, .12 + l * np.exp(-(np.abs(dt - a) / w) ** 1.35))
    q = R / (bord * (.80 + .42 * fbm(X, Y, 5, 5.0, 3)))
    a = np.exp(-(q / .82) ** 3.2)
    g = np.ones(X.shape)
    a = np.maximum(a, .45 * np.exp(-(R / .24) ** 2))
    # grains : traits courts, effilés, de tailles très inégales
    for i in range(78):
        t = al.normal(0, .60) if i % 5 else al.uniform(-2.6, 2.6)
        r0 = .22 + (.80 if abs(t) < .9 else .42) * al.random() ** .75
        an = d0 + t
        p = np.array([math.cos(an), math.sin(an)])
        c = p * r0 + (cx, cy)
        if np.abs(c).max() > .93:
            continue
        l = al.uniform(.012, .075) * (1.15 - r0 * .6)
        ray = al.uniform(.0050, .0125)
        zx, zy = np.abs(X[0] - c[0]) < .16, np.abs(Y[:, 0] - c[1]) < .16
        z = np.ix_(zy, zx)
        dd = trait(X[z], Y[z], [c - p * l, c + p * l * .4], [ray * .15, ray])
        a[z] = np.maximum(a[z], lisse(dd, -.005, .004) * al.uniform(.65, 1))
        a[z] = np.maximum(a[z], .30 * np.exp(-np.clip(-dd, 0, None) / .016))
    # fine poussière de poudre entre les grains
    a = np.maximum(a, .55 * lisse(bruit(X, Y, 31, 46), .80, .97) * np.exp(-(dt / .85) ** 2) * lisse(R, .15, .4) * (1 - lisse(R, .75, 1.15)))
    return reduire(g, a * (1 - lisse(np.maximum(np.abs(X), np.abs(Y)), .90, .99)))


def fumee():
    """Volute de poudre noire : une crosse molle dont les filets suivent l'enroulement, dense au coeur, effilochée partout ailleurs."""
    X, Y = grille(256)
    wx, wy = fbm(X, Y, 3, 1.9, 3) - .5, fbm(X, Y, 23, 1.9, 3) - .5
    x, y = X + .30 * wx, Y + .30 * wy
    ch = courbe([(.62, -.60), (.20, -.56), (-.26, -.40), (-.50, .00), (-.30, .38), (.10, .46), (.36, .20), (.24, -.10), (-.02, -.12), (-.12, .08), (.02, .17)], 30)
    la = np.interp(np.linspace(0, 1, len(ch)), [0, .15, .45, .75, 1], [.05, .15, .25, .20, .10])
    D = np.zeros(X.shape)                                           # densité : un boudin très doux le long de la crosse
    for (px, py), r in zip(ch, la):
        D = np.maximum(D, np.exp(-((x - px) ** 2 + (y - py) ** 2) / (r * r) * 1.25))
    xc, yc = x - .02, y - .06
    to = 4.4 * np.exp(-np.hypot(xc, yc) * 1.9)                       # filets enroulés : le plan est tordu, de plus en plus vers le coeur (sans couture)
    fil = fbm((xc * np.cos(to) - yc * np.sin(to)) * .42, (xc * np.sin(to) + yc * np.cos(to)) * 1.5, 43, 2.6, 4)
    mou = fbm(X + .5 * wx, Y + .5 * wy, 61, 3.0, 3)
    d = D * (.30 + 1.05 * lisse(fil, .22, .78)) * (.55 + .75 * mou)
    voile = .30 * np.exp(-(np.hypot(X + .04, Y - .02) / .60) ** 3) * lisse(mou, .28, .72)
    a = 1 - (1 - np.clip(d, 0, 1) * .86) * (1 - voile)
    haut = lisse(-x * .55 + y * .75, -.75, .75)                     # plus claire du côté de la lumière, sans modelé dur
    g = .60 + .26 * haut + .20 * (fil - .5) + .10 * (mou - .5)
    return reduire(np.clip(g, .35, 1), np.clip(a, 0, .86) * (1 - lisse(np.hypot(X, Y), .66, .98)))


def poussiere():
    """Paillette d'or : losange doux, une moitié plus claire (la facette), une étoile de reflet très fine, halo court."""
    X, Y = grille(256)
    los = np.abs(X) / .30 + np.abs(Y) / .46
    a = 1 - lisse(los, .62, 1.12)
    g = .82 + .18 * (1 - lisse(X * .46 + Y * .105, -.03, .03))
    g = g + (1 - g) * np.exp(-(los / .42) ** 2)
    ecl = np.maximum(np.exp(-np.abs(X) / .012) * np.exp(-(Y / .50) ** 2), np.exp(-np.abs(Y) / .012) * np.exp(-(X / .34) ** 2)) * .85
    halo = .34 * np.exp(-((X / .40) ** 2 + (Y / .52) ** 2) * 1.5)
    a2 = np.maximum(np.maximum(a, ecl), halo)
    g = np.where(ecl > a * .9, 1.0, g)
    return reduire(g, a2 * (1 - lisse(np.hypot(X, Y), .80, .985)))


def onde():
    """Anneau fin torsadé comme un cordage : trois torons qui tournent, bords bosselés, quelques fibres."""
    X, Y = grille(256)
    R, TH = np.hypot(X, Y), np.arctan2(Y, X)
    R0, w, N = .862, .0385, 58                                      # N torons sur le tour (entier : l'anneau se referme)
    t = (R - R0) / w
    ph = TH / (2 * np.pi) * N + .42 * t                             # torsion en Z
    f = ph - np.floor(ph)
    bo = 1 + .10 * np.cos(2 * np.pi * (f - .5)) - .06
    dedans = lisse(bo - np.abs(t), 0, .16)
    bosse = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1))
    g = .30 + .70 * bosse ** .8 * (.72 + .28 * np.sqrt(np.clip(1 - (t / 1.15) ** 2, 0, 1)))
    g = g + .16 * np.sin(2 * np.pi * 3 * (f + .25 * t)) * bosse     # les fils dans le toron
    a = dedans * (.72 + .28 * bosse)
    halo = .26 * np.exp(-((R - R0) / .050) ** 2)
    tr = .13 * lisse(R, .50, R0) * (R < R0)                         # voile léger vers l'intérieur
    for k in range(26):                                            # fibres échappées
        a0 = 2 * math.pi * k * .3819
        d = (TH - a0 + np.pi) % (2 * np.pi) - np.pi
        s = 1 if k % 2 else -1
        a = np.maximum(a, .55 * np.exp(-((d * R0 - s * .9 * (R - R0)) / .0045) ** 2) * (np.abs(t) > .9) * (np.abs(t) < 1.75) * (np.sign(t) == s) * (np.abs(d) < .2))
    g = np.where(a > .2, g, 1.0)
    return reduire(np.clip(g, 0, 1), np.maximum(np.maximum(a, halo), tr) * (1 - lisse(R, .945, .995)))


def lueur():
    X, Y = grille(256)
    R = np.hypot(X, Y)
    return reduire(1.0, (.60 * np.exp(-(R / .30) ** 2) + .40 * np.exp(-(R / .56) ** 2)) * (1 - lisse(R, .52, .985)))


def flamme():
    """Feu Saint-Elme : une flamme froide, mince, deux langues inégales, un coeur clair dans un voile."""
    X, Y = grille(256)
    wob = .030 * np.sin(5.2 * Y + .6) * lisse(Y, -.6, .6) + .05 * (fbm(X, Y, 7, 3.2, 3) - .5) * lisse(Y, -.5, .8)
    x = X + wob
    g1 = courbe([(-.02, -.62), (-.05, -.34), (.02, .00), (-.05, .34), (.05, .62), (.02, .84)], 12)
    g2 = courbe([(.03, -.58), (.12, -.34), (.17, -.08), (.15, .14), (.22, .33)], 12)
    d1 = trait(x, Y, g1, [.10, .205, .195, .110, .045, .002])
    d2 = trait(x, Y, g2, [.09, .130, .095, .045, .002])
    k = .07
    m = np.maximum(k - np.abs(d1 - d2), 0) / k
    d = np.maximum(d1, d2) + m * m * k / 4
    a = lisse(d, -.050, .120)
    coeur = trait(x, Y + .06, g1, [.03, .130, .115, .050, .012, .001])
    a = a * (.50 + .16 * fbm(x, Y * .5, 27, 6.0, 3)) + .50 * lisse(coeur, -.11, .10)      # voile mince, coeur clair
    a *= 1 - .42 * np.exp(-((x + .03) / .055) ** 2 - ((Y + .50) / .12) ** 2)               # presque rien à la mèche
    a = 1 - (1 - a) * (1 - .36 * np.exp(-(np.clip(.10 - d, 0, None) / .16) ** 1.5))
    a *= lisse(Y, -.90, -.52)
    return reduire(1.0, a * (1 - lisse(np.maximum(np.abs(X), np.abs(Y)), .86, .99)))


def spectre():
    """Un crâne de fumée qui se devine : le même dessin que le doublon, déformé par la fumée, qui se défait vers le haut."""
    sys.path.insert(0, os.path.join(ICI, "..", "effets"))
    sys.dont_write_bytecode = True
    import crane
    X, Y = grille(512)
    e = 1.22                                                       # taille du crâne
    mo = lisse(Y, -.10, .75)
    wx, wy = fbm(X, Y, 3, 2.2) - .5, fbm(X, Y, 33, 2.2) - .5
    fx, fy = fbm(X, Y, 71, 7.0) - .5, fbm(X, Y, 91, 7.0) - .5
    x = (X + (.12 + .42 * mo) * wx + .060 * fx) / e
    y = (Y + .06 + (.09 + .30 * mo) * wy + .060 * fy - .16 * mo) / e
    xa = np.abs(x)
    C = crane.CONTOUR + [(-a, b) for a, b in reversed(crane.CONTOUR[1:-1])]
    d = poly(x, y, C)
    os_ = lisse(d, -.050, .110)
    # relief : arcades, pommettes, front, plus denses ; orbites, nez, bouche, vides
    orb = poly(xa, y, crane.ORBITE)
    nez = poly(xa, y, crane.NEZ + [(0, -.19)])
    a = os_ * (.34 + .26 * lisse(d, .02, .16))
    a = a + .34 * np.exp(-((orb + .030) / .026) ** 2) * os_ * lisse(y, -.12, .06)               # bord lumineux de l'arcade
    a = a + .24 * np.exp(-(((xa - .25) / .085) ** 2 + ((y + .135) / .040) ** 2)) * os_             # pommette
    a = a + .22 * np.exp(-((xa / .16) ** 2 + ((y - .28) / .10) ** 2)) * os_
    a = a + .22 * np.exp(-((xa / .030) ** 2 + ((y - .01) / .055) ** 2)) * os_
    a *= 1 - .97 * lisse(orb, -.012, .022)
    a *= 1 - .95 * lisse(nez, -.010, .012)
    # dents : des vides verticaux et la ligne des mâchoires
    b = (xa < .160) * lisse(y, -.400, -.385) * (1 - lisse(y, -.265, -.250))
    v = np.abs((xa + .028) % .056 - .028)
    pr = np.where(y > -.326, 1 - lisse(y, -.285, -.245), .45 * (1 - lisse(-y, .345, .375)))                   # les joints s'effacent vers les racines
    a *= 1 - .62 * b * pr * np.exp(-(v / .0060) ** 2)
    a *= 1 - .42 * np.exp(-((y + .326 - 1.2 * xa * xa) / .0100) ** 2) * (1 - lisse(xa, .110, .165))
    a *= 1 - .55 * np.exp(-(((xa - .205) / .035) ** 2 + ((y + .26) / .055) ** 2))                 # joue creuse
    # la matière : une fumée qui file
    fin = fbm(X * 1.0 + .5 * wx, Y * .55 + .5 * wy, 143, 4.6, 5)
    fil = fbm(X * 2.6 + .8 * wx, Y * .8, 163, 3.0, 4)
    a *= .34 + 1.0 * lisse(fin, .30, .70)
    a *= 1 - .55 * mo * lisse(fil, .42, .60)
    vo = np.exp(-(((X + .02) / .60) ** 2 + ((Y - .10) / .80) ** 2) ** 1.6) * lisse(fin * fil, .16, .46)     # voile alentour
    a = np.maximum(a, .42 * vo * (1 - .8 * lisse(orb, -.012, .022)) * (1 - .9 * lisse(nez, -.01, .012)))
    g = .66 + .34 * lisse(a, .15, .70)
    return reduire(g, np.clip(a * 1.12, 0, .96) * (1 - lisse(np.maximum(np.abs(X), np.abs(Y)), .82, .985)))


if __name__ == "__main__":
    F = {"PI_Eclair": eclair, "PI_Fumee": fumee, "PI_Poussiere": poussiere, "PI_Onde": onde, "PI_Lueur": lueur, "PI_Flamme": flamme, "PI_Spectre": spectre}
    for n in (sys.argv[1:] or F):
        png(n + ".png", F[n]())
