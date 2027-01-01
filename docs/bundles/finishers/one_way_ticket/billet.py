# -*- coding: utf-8 -*-
"""
SIX SHOTS : le billet de ONE WAY TICKET, dessiné par le calcul (aucune police, aucune image extérieure).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I billet.py [couleur ...]
Écrit OW_Billet.png (1024 x 1536 : la face à gauche, le dos à droite) et, pour chaque couleur à 10 Robux, OW_Billet_<Couleur>.png.
Tout est en studs, comme le maillage (forme_billet.py) : x de -2,7 à 2,7, y de 0 à 9 vers le haut. Chaque trait est une distance, lissée au pixel près.
Un titre de transport, jamais un billet de banque ni de loterie : ni portrait, ni ovale, ni chiffre dans les coins ; une locomotive, un quai, des rails.
"""
import math
import os
import struct
import sys
import zlib
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import forme_billet as F

PI = math.pi
# papier, papier bruni, encre, encre rouge (RVB). Les teintes des couleurs suivent les palettes du couteau LAST TRAIN
# (Turquoise garde un papier crème : sur du vert, on dirait un billet de banque)
PALETTES = {
    "": dict(papier=(245, 229, 191), vieux=(188, 146, 92), encre=(66, 38, 26), rouge=(158, 32, 20)),
    "GoldenSpike": dict(papier=(243, 230, 194), vieux=(196, 150, 72), encre=(84, 56, 20), rouge=(186, 118, 14)),
    "Snowplow": dict(papier=(224, 232, 238), vieux=(150, 168, 188), encre=(22, 46, 92), rouge=(206, 92, 18)),
    "Turquoise": dict(papier=(243, 233, 210), vieux=(196, 164, 120), encre=(14, 66, 70), rouge=(200, 82, 62)),
    "NightOwl": dict(papier=(226, 216, 236), vieux=(154, 134, 180), encre=(48, 28, 92), rouge=(176, 118, 10)),
}


# ------------------------------------------------------------------ la feuille
class Feuille:
    """des couches d'encre (0 à 1) sur une grille en studs ; tout dessin se fait dans une fenêtre, pour aller vite"""

    def __init__(s, w, h, x0, x1, y0=0.0, y1=F.H, sur=2):
        s.sur, s.w, s.h = sur, w * sur, h * sur
        s.px, s.py = s.w / (x1 - x0), s.h / (y1 - y0)
        s.x = x0 + (np.arange(s.w, dtype=np.float32) + .5) / s.px
        s.y = y1 - (np.arange(s.h, dtype=np.float32) + .5) / s.py
        s.net = math.sqrt(s.px * s.py)
        s.couches = {}

    def couche(s, nom):
        if nom not in s.couches:
            s.couches[nom] = np.zeros((s.h, s.w), np.float32)
        return s.couches[nom]

    def fen(s, x0, x1, y0, y1):
        i0, i1 = np.searchsorted(s.x, (x0, x1))
        j0, j1 = np.searchsorted(-s.y, (-y1, -y0))
        X, Y = np.meshgrid(s.x[i0:i1], s.y[j0:j1])
        return (slice(j0, j1), slice(i0, i1)), X, Y

    def plein(s, d):
        return np.clip(.5 - d * s.net, 0, 1)

    def trait(s, d, e):
        """une ligne d'épaisseur e (studs) le long de d = 0"""
        return np.clip(.5 - (np.abs(d) - e / 2) * s.net, 0, 1)

    def encrer(s, nom, f, a, force=1.0):
        c = s.couche(nom)
        c[f] = np.maximum(c[f], a * force)

    def gommer(s, f, a, noms=None):
        for n, c in s.couches.items():
            if noms is None or n in noms:
                c[f] *= 1 - a


# ------------------------------------------------------------------ distances
def rect(X, Y, x0, y0, x1, y1, r=0.0):
    a, b = np.abs(X - (x0 + x1) / 2) - (x1 - x0) / 2 + r, np.abs(Y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
    return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r


def rond(X, Y, x, y, r):
    return np.hypot(X - x, Y - y) - r


def barre(X, Y, x0, y0, x1, y1, e):
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - x0 - t * dx, Y - y0 - t * dy) - e


def poly(X, Y, P):
    d = np.full(X.shape, 1e9, np.float32)
    s = np.ones(X.shape, np.float32)
    n = len(P)
    for i in range(n):
        ax, ay = P[i]
        bx, by = P[i - 1]
        ex, ey = bx - ax, by - ay
        if ex * ex + ey * ey < 1e-12:
            continue
        wx, wy = X - ax, Y - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c1, c2, c3 = Y >= ay, Y < by, ex * wy > ey * wx
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)


def ellipse(X, Y, x, y, a, b):
    k0 = np.hypot((X - x) / a, (Y - y) / b)
    k1 = np.hypot((X - x) / a ** 2, (Y - y) / b ** 2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-4)


def union(*d):
    r = d[0]
    for q in d[1:]:
        r = np.minimum(r, q)
    return r


# ------------------------------------------------------------------ les lettres : un caractère de bois, gras, à empattements carrés (hauteur 1)
ST, SE = .215, .125                       # jambage, empattement


def lettre(c, X, Y):
    """distance à la lettre c, posée en x = 0 ; renvoie aussi sa largeur"""
    R = lambda *a: rect(X, Y, *a)
    P = lambda *p: poly(X, Y, p)
    if c == "O":
        return np.maximum(ellipse(X, Y, .36, .5, .36, .515), -ellipse(X, Y, .36, .5, .135, .375)), .72
    if c == "N":
        return union(R(.06, 0, .06 + .17, 1), R(0, 0, .31, SE), R(0, 1 - SE, .24, 1), R(.60, 0, .77, 1), R(.52, 1 - SE, .84, 1),
                     P((.06, 1), (.30, 1), (.77, .16), (.77, 0), (.55, 0), (.06, .86))), .84
    if c == "E":
        return union(R(.07, 0, .07 + ST, 1), R(0, 0, .62, SE), R(0, 1 - SE, .60, 1), R(.07, .44, .44, .565), R(.38, .33, .47, .675),
                     P((.62, 0), (.62, .33), (.52, .33), (.44, SE), (.44, 0)), P((.60, 1), (.60, .70), (.50, .70), (.42, 1 - SE), (.42, 1))), .64
    if c == "W":
        w = 1.14
        j = lambda x: P((x, 1), (x + .225, 1), (x + .395, .24), (x + .345, 0), (x + .225, 0))
        k = lambda x: P((x, 1), (x + .105, 1), (x - .115, 0), (x - .225, 0), (x - .245, .12))
        return union(j(.06), k(.535), j(.445), k(.955), R(0, 1 - SE, .36, 1), R(.40, 1 - SE, .75, 1), R(.84, 1 - SE, w, 1)), w
    if c == "A":
        return union(P((.285, 1), (.47, 1), (.76, 0), (.515, 0)), P((.335, 1), (.40, .80), (.185, 0), (.075, 0)), R(.20, .25, .58, .355),
                     R(0, 0, .30, SE), R(.44, 0, .84, SE)), .84
    if c == "Y":
        return union(P((.05, 1), (.295, 1), (.50, .50), (.50, .36), (.30, .36)), P((.63, 1), (.735, 1), (.50, .40), (.38, .40)), R(.295, 0, .51, .50),
                     R(0, 1 - SE, .36, 1), R(.50, 1 - SE, .80, 1), R(.19, 0, .615, SE)), .80
    if c == "5":
        # (le « 5 » de la plaque de la machine : celui du couteau)
        bol = np.maximum(ellipse(X, Y, .325, .335, .345, .345), -ellipse(X, Y, .30, .335, .165, .205))
        bol = np.maximum(bol, -P((-.3, .22), (.16, .22), (.30, .335), (.20, .62), (-.3, .62)))
        return union(bol, R(.09, .83, .62, 1), R(.09, .48, .235, 1), P((.02, .24), (.19, .24), (.22, .14), (.07, .09)), P((.62, 1), (.62, .76), (.55, .76), (.49, .83))), .67
    if c == "o":                           # le petit rond de « N° », souligné
        return union(np.maximum(ellipse(X, Y, .20, .74, .20, .25), -ellipse(X, Y, .20, .74, .085, .15)), R(.03, .36, .37, .44)), .40
    raise KeyError(c)


def mot(X, Y, texte, x, y, h, gras=1.0, entre=.065):
    """distance à un mot centré en x, pied en y, hauteur h ; gras : largeur relative"""
    k = h * gras
    larg = lambda c: .30 if c == " " else lettre(c, np.zeros((1, 1)), np.zeros((1, 1)))[1]
    w = sum(larg(c) for c in texte) + entre * (len(texte) - 1)
    u, D_ = -w / 2, np.full(X.shape, 9.0, np.float32)
    for c in texte:
        if c != " ":
            d, _ = lettre(c, (X - x) / k - u, (Y - y) / h)
            D_ = np.minimum(D_, d * min(k, h))
        u += larg(c) + entre
    return D_, w * k


# ------------------------------------------------------------------ les ornements
def guilloche(f, x0, y0, x1, y1, ep, n, phase=0.0):
    """une tresse de sinusoïdes dans un bandeau, de (x0, y0) à (x1, y1) ; n : nombre de boucles (entier : elle tombe juste aux deux bouts)"""
    vert = abs(y1 - y0) > abs(x1 - x0)
    a, b = (min(y0, y1), max(y0, y1)) if vert else (min(x0, x1), max(x0, x1))
    c = x0 if vert else y0
    fen, X, Y = f.fen(*((c - ep, c + ep, a, b) if vert else (a, b, c - ep, c + ep)))
    S, T = (Y, X - c) if vert else (X, Y - c)
    k = 2 * PI * n / (b - a)
    th = (S - a) * k + phase

    def onde(A, m, p, e, encre, force=1.0):
        g, dg = A * np.sin(m * th + p), A * m * k * np.cos(m * th + p)
        f.encrer(encre, fen, f.trait((T - g) / np.sqrt(1 + dg * dg), e), force)
    for i in range(6):                      # la tresse brune : six brins
        onde(ep * .84, 1, 2 * PI * i / 6, .0125, "encre", .95)
    for i in range(4):                      # dedans, une corde rouge plus serrée
        onde(ep * .40, 2, 2 * PI * i / 4 + .4, .0125, "rouge", .95)


def rosace(f, cx, cy, r0, r1, n, brins, encre, e=.0125, force=1.0):
    fen, X, Y = f.fen(cx - r1 - .05, cx + r1 + .05, cy - r1 - .05, cy + r1 + .05)
    X, Y = X - cx, Y - cy
    q, a = np.hypot(X, Y), np.arctan2(Y, X)
    m, A = (r0 + r1) / 2, (r1 - r0) / 2
    for i in range(brins):
        p = 2 * PI * i / brins
        g, dg = m + A * np.sin(n * a + p), A * n * np.cos(n * a + p) / np.maximum(q, .05)
        f.encrer(encre, fen, f.trait((q - g) / np.sqrt(1 + dg * dg), e), force)


def roue_imprimee(f, s):
    """la roue à poinçonner : jante brune, cinq fenêtres rouges (ce sont elles que la pince enlève), moyeu"""
    cx, cy = s * F.ROUE[0], F.ROUE[1]
    R = F.R_JANTE
    fen, X, Y = f.fen(cx - .75, cx + .75, cy - .75, cy + .75)
    X, Y = X - cx, Y - cy
    q = np.hypot(X, Y)
    f.gommer(fen, f.plein(q - R - .055))
    f.encrer("encre", fen, f.trait(q - R - .005, .035))
    f.encrer("encre", fen, f.trait(q - (R + F.R_FEN) / 2, .040))
    a = np.arctan2(Y, X)
    f.encrer("encre", fen, f.plein(q - R) * f.plein(-(q - F.R_FEN - .01)) * (np.sin(a * 40) > 0) * .75)      # le bandage, cranté
    D_ = np.full(X.shape, 9.0, np.float32)
    for P in F.jours(s, 10):
        D_ = np.minimum(D_, poly(X + cx, Y + cy, P))
    f.encrer("rouge", fen, f.plein(D_ + .022))
    f.encrer("encre", fen, f.trait(D_ + .006, .014))
    f.encrer("encre", fen, f.trait(q - .115, .018))
    f.encrer("encre", fen, f.plein(q - .055))


# ------------------------------------------------------------------ la locomotive, gravée au trait (elle regarde à droite)
def locomotive(f, ox, oy, k, couche="fil"):
    fen, X, Y = f.fen(ox - 2.3 * k, ox + 2.35 * k, oy - .25 * k, oy + 4.6 * k)
    X, Y = (X - ox) / k, (Y - oy) / k
    hach = lambda e, p=0.0, pas=.052: np.clip(.5 - (np.abs(((Y + p) / pas) % 1 - .5) * pas - e / 2) * f.net * k, 0, 1)      # des lignes couchées, comme au burin
    enc = f.couche(couche)[fen].copy()
    N = f.net * k
    plein = lambda d: np.clip(.5 - d * N, 0, 1)
    trait = lambda d, e=.030: np.clip(.5 - (np.abs(d) - e / 2) * N, 0, 1)

    def masse(d, ton, cerne=.030):
        """une masse : on efface ce qu'il y a derrière, puis des lignes plus ou moins grasses (ton : 0 à 1, peut varier), et son cerne"""
        nonlocal enc
        p = plein(d)
        lignes = np.clip(.5 - (np.abs((Y / .052) % 1 - .5) * .052 - .026 * np.clip(ton, 0, 1)) * N, 0, 1)
        enc = enc * (1 - p) + p * lignes
        enc = np.maximum(enc, trait(d + cerne / 2, cerne))
    tube = lambda y0, y1: np.clip(.92 - 1.5 * np.exp(-(((Y - y0) / (y1 - y0) - .72) / .17) ** 2) + .1 * ((Y - y0) / (y1 - y0) < .2), .12, 1)
    R = lambda *a: rect(X, Y, *a)
    # la fumée : un seul grand panache qui monte et file vers l'arrière ; dans chaque boule, les tailles du burin suivent son arrondi
    B = ((1.30, 3.12, .17), (1.16, 3.34, .24), (.86, 3.56, .33), (.42, 3.78, .40), (-.16, 3.90, .43), (-.72, 3.86, .41), (-1.24, 3.98, .33), (-1.64, 3.86, .24), (-1.94, 3.96, .15),
         (.12, 3.52, .30), (-.46, 3.52, .28), (-1.02, 3.60, .25))
    dB = [rond(X, Y, *q) for q in B]
    U = np.minimum.reduce(dB)
    enc *= 1 - plein(U)
    enc = np.maximum(enc, trait(U + .012, .030))
    for i, (x, y, r) in enumerate(B):
        seul = np.minimum.reduce([d for j, d in enumerate(dB) if j != i])
        a = np.arctan2(Y - y, X - x)
        bas = np.clip((np.cos(a + PI * .36) - .05) * 1.8, 0, 1)      # l'ombre est en bas à droite
        for j in range(1, 6):
            enc = np.maximum(enc, plein(dB[i]) * (dB[i] < seul + .05) * np.clip(.5 - (np.abs(dB[i] + .050 * j) - .016 * bas * (1 - j / 7)) * N, 0, 1) * (bas > .02))
    # derrière : les roues porteuses, le châssis
    masse(R(-1.9, .56, 1.5, .86), .9 + 0 * X)
    # la chaudière, la boîte à fumée
    masse(R(-1.15, 1.02, 1.08, 1.98), tube(1.02, 1.98))
    masse(R(1.02, .96, 1.60, 2.06, .03), tube(.96, 2.06) + .10)
    masse(R(1.58, 1.16, 1.70, 1.86, .05), tube(1.16, 1.86) * .7)
    for x in (-.78, -.20, .38):
        masse(R(x - .045, .99, x + .045, 2.01), tube(.99, 2.01) * .45)
    # dôme, cloche, cheminée évasée, fanal
    masse(np.maximum(union(ellipse(X, Y, -.02, 2.16, .24, .26), R(-.24, 1.96, .20, 2.16)), 1.97 - Y), .35 + .5 * (X > .06))
    masse(union(ellipse(X, Y, -.50, 2.18, .11, .14), R(-.64, 2.06, -.36, 2.12)), .25 + .5 * (X > -.47))
    masse(poly(X, Y, [(-.66, 1.98), (-.61, 1.98), (-.61, 2.42), (-.39, 2.42), (-.39, 1.98), (-.34, 1.98), (-.34, 2.47), (-.66, 2.47)]), .9 + 0 * X, .02)
    masse(poly(X, Y, [(1.06, 2.05), (1.52, 2.05), (1.41, 2.16), (1.40, 2.42), (1.66, 2.80), (.92, 2.80), (1.18, 2.42), (1.17, 2.16)]), np.clip(.30 + .8 * (X - 1.20) / .3, .15, 1))
    masse(poly(X, Y, [(.89, 2.79), (1.69, 2.79), (1.66, 2.90), (1.50, 3.02), (1.08, 3.02), (.92, 2.90)]), np.clip(.35 + .7 * (X - 1.15) / .4, .2, 1))
    masse(R(1.50, 2.06, 1.82, 2.38, .03), .55 + 0 * X)
    masse(rond(X, Y, 1.84, 2.22, .12), 0 * X)
    # la cabine : toit, fenêtre, foyer à barreaux
    masse(R(-1.98, .86, -1.06, 2.44), .78 + 0 * X)
    masse(poly(X, Y, [(-2.18, 2.42), (-.88, 2.42), (-.94, 2.54), (-1.30, 2.63), (-1.74, 2.63), (-2.12, 2.54)]), .25 + .5 * (Y < 2.5))
    masse(np.maximum(union(R(-1.80, 1.74, -1.24, 2.06), ellipse(X, Y, -1.52, 2.06, .28, .20)), 1.74 - Y), 0 * X)
    b = np.maximum(union(R(-1.76, 1.06, -1.28, 1.34), ellipse(X, Y, -1.52, 1.34, .24, .20)), 1.06 - Y)
    masse(b, 0 * X)
    for i in range(5):
        enc = np.maximum(enc, plein(b) * trait(X + 1.52 - (i - 2) * .092, .030))
    # le tablier, le cylindre, la traverse de tête, le chasse-pierres
    masse(R(-1.10, .86, 1.72, .97), .15 + 0 * X)
    masse(R(1.00, .34, 1.50, .78, .04), tube(.34, .78))
    masse(R(.94, .30, 1.05, .82), .15 + 0 * X)
    masse(R(1.60, .52, 1.78, .98), .6 + 0 * X)
    masse(poly(X, Y, [(1.62, .56), (1.84, .56), (2.26, .05), (1.62, .05)]), 0 * X)
    for i in range(5):
        enc = np.maximum(enc, plein(barre(X, Y, 1.68 + .030 * i, .54, 1.70 + .122 * i, .07, .016)))
    # les roues : deux grandes à cinq rayons, deux petites ; bielles
    for x, r, n in ((.78, .235, 0), (1.34, .235, 0), (-1.00, .50, 5), (.10, .50, 5)):
        q, a = np.hypot(X - x, Y - r), np.arctan2(Y - r, X - x)
        enc *= 1 - plein(q - r - .03)
        enc = np.maximum(enc, trait(q - r + .025, .050))
        enc = np.maximum(enc, trait(q - r + .095 * (1 if n else .7), .018))
        enc = np.maximum(enc, plein(q - (.115 if n else .075)))
        if n:
            w = (a - .5) / (2 * PI / n)
            w = (w - np.round(w)) * (2 * PI / n)
            enc = np.maximum(enc, plein(np.maximum(np.abs(q * np.sin(w)) - .038 + .02 * q, np.maximum(q - r + .05, -np.cos(w)))))
    masse(barre(X, Y, -1.00, .27, .10, .27, .052), .1 + 0 * X, .024)
    masse(barre(X, Y, .10, .27, 1.02, .56, .040), .1 + 0 * X, .022)
    for x in (-1.0, .10):
        enc = np.maximum(enc, plein(rond(X, Y, x, .27, .030)))
    # le rail et ses traverses
    enc = np.maximum(enc, plein(rect(X, Y, -2.28, -.045, 2.32, 0)))
    enc = np.maximum(enc, plein(np.maximum(np.abs(((X + .1) / .24) % 1 - .5) * .24 - .062, np.abs(Y + .105) - .035)) * (np.abs(X) < 2.28))
    f.couche(couche)[fen] = np.maximum(f.couche(couche)[fen], enc)


def fleche(f, x0, x1, y, encre):
    """ALLER SIMPLE : un rail qui devient une flèche"""
    fen, X, Y = f.fen(x0 - .1, x1 + .1, y - .2, y + .2)
    for s in (-1, 1):
        f.encrer(encre, fen, f.plein(rect(X, Y, x0, y + s * .052 - .013, x1 - .26, y + s * .052 + .013)))
    t = np.maximum(np.abs(((X - x0) / .135) % 1 - .5) * .135 - .027, np.abs(Y - y) - .098)
    f.encrer(encre, fen, f.plein(np.maximum(t, rect(X, Y, x0, y - .2, x1 - .36, y + .2))))
    f.encrer(encre, fen, f.plein(poly(X, Y, [(x1, y), (x1 - .34, y + .165), (x1 - .25, y), (x1 - .34, y - .165)])))


# ------------------------------------------------------------------ la face
def face(f):
    f.couche("encre"), f.couche("rouge"), f.couche("fil"), f.couche("fond")
    toute = f.fen(-3, 3, -1, 10)
    fen, X, Y = toute
    # le fond de sûreté : des ondes très pâles, sur tout le papier
    for i, (a, p) in enumerate(((.10, 0), (.10, 2.1), (.10, 4.2))):
        g = a * np.sin(X * 4.1 + p) + .05 * np.sin(X * 9.7 + 2 * p)
        dg = a * 4.1 * np.cos(X * 4.1 + p) + .05 * 9.7 * np.cos(X * 9.7 + 2 * p)
        t = ((Y - g) / .165) % 1 - .5
        f.encrer("fond", fen, f.trait(t * .165 / np.sqrt(1 + dg * dg), .012))
    # ---- le cadre : filet gras, filet fin, tresse, filet
    x, y0, y1 = 2.48, F.TALON + .22, 8.79
    d = rect(X, Y, -x, y0, x, y1)
    f.encrer("encre", fen, f.trait(d, .052))
    f.encrer("encre", fen, f.trait(d + .060, .013))
    ep = .145
    m = .060 + .035 + ep
    d2 = rect(X, Y, -x + 2 * m, y0 + 2 * m, x - 2 * m, y1 - 2 * m)
    f.encrer("encre", fen, f.trait(d2 - .020, .013))
    f.encrer("encre", fen, f.trait(d2 + .030, .030))
    cx, cy = F.ROUE
    guilloche(f, -x + m, y0 + .30, -x + m, cy - .52, ep, 17)
    guilloche(f, x - m, y0 + .30, x - m, cy - .52, ep, 17)
    guilloche(f, -x + .30, y0 + m, x - .30, y0 + m, ep, 13)
    guilloche(f, -cx + .50, y1 - m, cx - .50, y1 - m, ep, 9)
    # ---- en bas, deux petites rosaces dans les coins ; en haut, les deux roues à poinçonner
    for s in (-1, 1):
        px, py = s * (x - .235), y0 + .235
        f2, X2, Y2 = f.fen(px - .4, px + .4, py - .4, py + .4)
        f.gommer(f2, f.plein(rond(X2, Y2, px, py, .275)))
        f.encrer("encre", f2, f.trait(rond(X2, Y2, px, py, .262), .026))
        rosace(f, px, py, .07, .225, 5, 5, "rouge")
        f.encrer("encre", f2, f.plein(rond(X2, Y2, px, py, .055)))
        rosace(f, s * cx, cy, .60, .69, 24, 3, "encre", .012, .8)
        roue_imprimee(f, s)
    # ---- ONE WAY : la face brune, un filet de papier dedans, l'ombre portée rouge, hachurée
    ty, th = 6.68, .90
    f3, X3, Y3 = f.fen(-2.08, 2.08, ty - .15, ty + th + .08)
    g = .70
    dm, w = mot(X3, Y3, "ONE WAY", 0, ty, th, g)
    ombre = np.full(X3.shape, 9.0, np.float32)
    for i in range(1, 9):
        ombre = np.minimum(ombre, mot(X3 - .0125 * i, Y3 + .0125 * i, "ONE WAY", 0, ty, th, g)[0])
    f.gommer(f3, f.plein(union(dm, ombre) - .045), ("fond", "fil"))
    f.encrer("rouge", f3, f.plein(ombre) * (1 - f.plein(dm - .022)))
    f.encrer("encre", f3, f.plein(dm))
    f.couche("encre")[f3] *= 1 - f.trait(dm + .030, .010) * .40
    print("   ONE WAY : %.2f studs de large" % w)
    fleche(f, -1.14, 1.17, 7.99, "rouge")
    f4, X4, Y4 = f.fen(-2, 2, 6.35, 6.65)
    f.encrer("encre", f4, f.plein(rect(X4, Y4, -1.92, 6.500, 1.92, 6.525)))
    f.encrer("encre", f4, f.plein(rect(X4, Y4, -1.92, 6.470, 1.92, 6.480)))
    # ---- la locomotive en filigrane, et le quai où elle attend
    locomotive(f, -.02, 2.62, .865)
    qy = 2.36
    f5, X5, Y5 = f.fen(-1.96, 1.96, qy - .18, qy + .06)
    f.encrer("encre", f5, f.plein(rect(X5, Y5, -1.94, qy - .018, 1.94, qy + .018)))
    p = f.plein(rect(X5, Y5, -1.94, qy - .15, 1.94, qy))
    f.encrer("encre", f5, p * np.clip(.5 - (np.abs(((X5 + Y5) / .060) % 1 - .5) * .060 - .009) * f.net * .7, 0, 1), .8)
    # ---- la ligne perforée : des trous ronds, leur ombre
    f6, X6, Y6 = f.fen(-2.6, 2.6, F.TALON - .1, F.TALON + .1)
    u = ((X6 / .15) % 1 - .5) * .15
    dansL = np.abs(X6) < 2.7 - F.ENCOCHE - .08
    f.encrer("trou", f6, f.plein(np.hypot(u, Y6 - F.TALON) - .036) * dansL)
    f.encrer("trou", f6, f.plein(np.hypot(u - .010, Y6 - F.TALON - .012) - .050) * dansL, .35)
    # ---- le talon : N° 5, la plaque de la machine, entre deux rails
    f7, X7, Y7 = f.fen(-2.6, 2.6, .05, F.TALON - .1)
    c = rect(X7, Y7, -2.36, .22, 2.36, 1.24, .10)
    f.encrer("encre", f7, f.trait(c, .040))
    f.encrer("encre", f7, f.trait(c + .055, .013))
    pl = rect(X7, Y7, -1.02, .22, 1.02, 1.24, .02)
    f.couche("encre")[f7] *= 1 - f.plein(pl)
    for s in (-1, 1):                       # de chaque côté de la plaque, la tresse et une petite roue
        a, b = sorted((s * 1.06, s * 2.28))
        guilloche(f, a, .73, b, .73, .40, 2, 0 if s > 0 else PI)
        rx = s * 1.67
        f8, X8, Y8 = f.fen(rx - .36, rx + .36, .37, 1.09)
        q = np.hypot(X8 - rx, Y8 - .73)
        f.gommer(f8, f.plein(q - .335))
        f.encrer("encre", f8, f.trait(q - .290, .050))
        f.encrer("encre", f8, f.trait(q - .235, .012))
        f.encrer("encre", f8, f.plein(q - .075))
        w = (np.arctan2(Y8 - .73, X8 - rx) - PI / 2) / (2 * PI / 5)
        w = (w - np.round(w)) * (2 * PI / 5)
        f.encrer("encre", f8, f.plein(np.maximum(np.abs(q * np.sin(w)) - .024, np.maximum(q - .29, -np.cos(w)))))
    f.encrer("encre", f7, f.trait(pl + .02, .040))
    f.encrer("encre", f7, f.trait(pl + .068, .013))
    for sx in (-1, 1):
        for y in (.33, 1.13):
            f.encrer("encre", f7, f.plein(rond(X7, Y7, sx * .90, y, .032)))
    dn, _ = mot(X7, Y7, "No", -.285, .375, .70, .92, .05)
    d5, _ = mot(X7, Y7, "5", .56, .375, .70, 1.0)
    dn = union(dn, d5)
    om = np.full(X7.shape, 9.0, np.float32)
    for i in range(1, 6):
        om = np.minimum(om, union(mot(X7 - .0125 * i, Y7 + .0125 * i, "No", -.285, .375, .70, .92, .05)[0], mot(X7 - .0125 * i, Y7 + .0125 * i, "5", .56, .375, .70, 1.0)[0]))
    f.gommer(f7, f.plein(union(dn, om) - .03), ("fond",))
    f.encrer("encre", f7, f.plein(om) * (1 - f.plein(dn - .020)))
    f.encrer("rouge", f7, f.plein(dn))


def dos(f):
    """le dos : la tresse, une grande roue, un rail ; rien à lire"""
    f.couche("encre"), f.couche("rouge"), f.couche("fil"), f.couche("fond")
    fen, X, Y = f.fen(-3, 3, -1, 10)
    for s in (-1, 1):                       # un treillis
        t = ((X * .9 + s * Y * .62) / .36) % 1 - .5
        f.encrer("fond", fen, f.trait(t * .36 / 1.09, .034))
    d = rect(X, Y, -2.40, .30, 2.40, 8.70, .05)
    f.encrer("encre", fen, f.trait(d, .07))
    f.encrer("encre", fen, f.trait(d + .14, .035))
    q, a = np.hypot(X, Y - 4.9), np.arctan2(Y - 4.9, X)
    f.gommer(fen, f.plein(q - 2.0))
    for i in range(4):
        g = 1.72 + .20 * np.sin(18 * a + PI / 2 * i)
        f.encrer("rouge", fen, f.trait((q - g) / 2.2, .022))
    f.encrer("encre", fen, f.trait(q - 1.30, .20))
    f.encrer("encre", fen, f.plein(q - .32))
    w = (a - PI / 2) / (2 * PI / 5)
    w = (w - np.round(w)) * (2 * PI / 5)
    f.encrer("encre", fen, f.plein(np.maximum(np.abs(q * np.sin(w)) - .10 + .02 * q, np.maximum(q - 1.3, -np.cos(w)))))
    for y in (1.55, 2.05):
        f.encrer("encre", fen, f.plein(rect(X, Y, -2.2, y - .05, 2.2, y + .05)))
    f.encrer("encre", fen, f.plein(np.maximum(np.abs(((X + .2) / .55) % 1 - .5) * .55 - .10, np.abs(Y - 1.8) - .42)) * (np.abs(X) < 2.15), .9)


# ------------------------------------------------------------------ le papier et l'encre
def bruit(h, w, pas, rng):
    """un bruit doux : des valeurs tous les `pas` pixels, adoucies"""
    gh, gw = int(h / pas) + 3, int(w / pas) + 3
    g = rng.random((gh, gw)).astype(np.float32)
    y, x = np.arange(h) / pas, np.arange(w) / pas
    j, i = y.astype(int), x.astype(int)
    v, u = (y - j)[:, None], (x - i)[None]
    v, u = v * v * (3 - 2 * v), u * u * (3 - 2 * u)
    a = g[j][:, i] * (1 - u) + g[j][:, i + 1] * u
    b = g[j + 1][:, i] * (1 - u) + g[j + 1][:, i + 1] * u
    return (a * (1 - v) + b * v).astype(np.float32)


def imprimer(f, P, rng, use=True):
    h, w = f.h, f.w
    C = {k: np.array(v, np.float32) / 255 for k, v in P.items()}
    X, Y = np.meshgrid(f.x, f.y)
    grain = .5 * bruit(h, w, 3 * f.sur, rng) + .5 * bruit(h, w, 7 * f.sur, rng)
    nuage = .55 * bruit(h, w, 150 * f.sur, rng) + .45 * bruit(h, w, 52 * f.sur, rng)
    bord = -poly(X, Y, F.contour()) if use else np.minimum(2.7 - np.abs(X), np.minimum(Y, 9 - Y))
    # le papier : bruni vers les bords, des nuages, un grain, des fibres
    vieux = .62 * np.exp(-np.maximum(bord, 0) / .16) + .17 * np.exp(-np.maximum(bord, 0) / .60) + .30 * np.clip((nuage - .52) * 3, 0, 1)
    for x, y, r, k in ((1.55, 5.05, .52, .15), (-1.9, 1.15, .36, .13), (-.9, 8.5, .42, .12)):      # trois taches d'humidité, un bord plus sombre
        q = np.hypot(X - x, (Y - y) * .9) + .10 * (bruit(h, w, 40 * f.sur, rng) - .5)
        vieux += k * (.5 * np.clip((r - q) / .05, 0, 1) + np.exp(-((q - r) / .03) ** 2))
    col = C["papier"] * (1 - np.clip(vieux, 0, .8)[..., None]) + C["vieux"] * np.clip(vieux, 0, .8)[..., None]
    col *= (.955 + .09 * grain)[..., None]
    plis = np.zeros_like(grain)
    for y, s in ((4.55, .018), (6.55, -.012)):       # deux plis de poche : une arête claire, une ombre fine
        t = Y - y - s * X - .012 * (bruit(h, w, 60 * f.sur, rng) - .5)
        plis = np.maximum(plis, np.exp(-(t / .012) ** 2) * (.5 + .5 * nuage))
        col *= (1 - .13 * np.exp(-((t + .022) / .020) ** 2))[..., None]
    # l'encre : un rien inégale, mangée par les plis et par l'usure des bords ; le rouge est imprimé un cheveu à côté
    use_ = np.clip(1 - .75 * plis, 0, 1) * np.clip(.35 + np.maximum(bord, 0) / .10, 0, 1)
    charge = (.84 + .16 * np.clip(grain * 2.2 - .35, 0, 1)) * (.90 + .10 * nuage) * use_
    c = f.couches
    rouge = np.roll(c["rouge"], (1, 1), (0, 1))
    for nom, encre, force in (("fond", "rouge", .15), ("fil", "encre", .42), ("rouge", "rouge", .93), ("encre", "encre", .93)):
        k = ((rouge if nom == "rouge" else c[nom]) * charge * force)[..., None]
        col = col * (1 - k) + C[encre] * k
    col = col * (1 - .25 * plis[..., None]) + np.minimum(C["papier"] * 1.06, 1) * .25 * plis[..., None]
    if "trou" in c:
        k = (c["trou"] * .80)[..., None]
        col = col * (1 - k) + C["encre"] * .55 * k
    return np.clip(col, 0, 1).reshape(h // f.sur, f.sur, w // f.sur, f.sur, 3).mean((1, 3))


def png(chemin, im):
    h, w = im.shape[:2]
    b = np.clip(np.round(im * 255), 0, 255).astype(np.uint8)
    brut = b"".join(b"\0" + b[y].tobytes() for y in range(h))
    bloc = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(chemin, "wb") as s:
        s.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("  ", os.path.basename(chemin), w, "x", h, os.path.getsize(chemin) // 1024, "Ko")


def main():
    noms = sys.argv[1:] or list(PALETTES)
    noms = ["" if n == "base" else n for n in noms]
    def zone(px):                            # une zone un peu plus large que le billet : l'image déborde, le bord du maillage n'attrape jamais le voisin
        k = (px[1] - px[0]) / F.L
        return px[0], px[1], -F.L / 2, F.L / 2, k
    a, b = F.FACE
    w = 760
    k = (b - a) / F.L
    fa = Feuille(w, F.IH, -F.L / 2 - a / k, -F.L / 2 + (w - a) / k)
    face(fa)
    c, d = F.DOS
    k = (d - c) / F.L
    do = Feuille(F.IW - w, F.IH, -F.L / 2 - (c - w) / k, -F.L / 2 + (F.IW - c) / k)
    dos(do)
    for n in noms:
        im = np.zeros((F.IH, F.IW, 3), np.float32)
        im[:, :w] = imprimer(fa, PALETTES[n], np.random.default_rng(5))
        im[:, w:] = imprimer(do, PALETTES[n], np.random.default_rng(9), False)
        png(os.path.join(D, "OW_Billet%s.png" % ("_" + n if n else "")), im)


if __name__ == "__main__":
    main()
