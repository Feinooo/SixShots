# -*- coding: utf-8 -*-
"""
Les images d'étude des finishers ANDROMEDA, SANS Blender : un petit moteur d'images en numpy, à partir des *.json de banc.py, des mêmes maillages
(formes.py) et des mêmes textures que le jeu.
    python.exe -I -B apercu.py <scene.json> <sortie.jpg> <t1,t2,...> [largeur d'une vignette=640] [colonnes=3] [clair|ombre|nuit] [x0,y0,x1,y1]
    python.exe -I -B apercu.py <scene.json> <dossier/> tout [largeur] : une image par instant (film.py)
Réglé sur ce qu'on sait du jeu : néon = sa couleur x 3 (en lumière) + un halo ; images sans lumière du lieu ; faces arrière invisibles.
"""
import json
import math
import os
import sys
from multiprocessing import Pool
import numpy as np
import OpenImageIO as oiio

ICI = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(ICI)
sys.path.insert(0, MON)
from formes import formes

F = np.float32
lin = lambda c: np.where(np.asarray(c, F) <= .04045, np.asarray(c, F) / 12.92, ((np.asarray(c, F) + .055) / 1.055) ** 2.4).astype(F)
SOLEIL = np.array((-.38, .78, .50)) / np.linalg.norm((-.38, .78, .50))
DECORS = {  # ciel, sol, traits du sol, murs, soleil, ambiance
    "clair": ((.05, .87, .91), (.77, .84, .96), (.58, .69, .94), (.50, .63, .89), .72, .55),
    "ombre": ((.10, .12, .17), (.30, .34, .42), (.22, .25, .33), (.20, .25, .37), .10, .52),
    "nuit": ((.02, .03, .07), (.16, .17, .22), (.10, .11, .16), (.10, .12, .19), .05, .30),
}


def maillages():
    R = {}
    for nom, (v, t, g) in formes().items():
        b, a = v.max(0), v.min(0)
        V = (v - (a + b) / 2) / (b - a)
        n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        R[nom] = (V, t, lin(g[:, 0]), nom == "Bille", v - (a + b) / 2)
    return R


def boite_ronde(n=3):
    """une boîte aux coins ronds : chaque sommet = (signe du coin, direction sur la boule)"""
    q = np.concatenate([np.linspace(-1, 0, n), np.linspace(0, 1, n)])
    s1 = np.array([-1] * n + [1] * n)
    S, N, T, k = [], [], [], 0
    for ax in range(3):
        for s in (-1, 1):
            u, v = [(1, 2), (2, 0), (0, 1)][ax]
            for i in range(2 * n):
                for j in range(2 * n):
                    p, c = np.zeros(3), np.zeros(3)
                    p[ax], p[u], p[v] = s, math.tan(q[i] * math.pi / 4), math.tan(q[j] * math.pi / 4)
                    c[ax], c[u], c[v] = s, s1[i], s1[j]
                    N.append(p / np.linalg.norm(p))
                    S.append(c)
            for i in range(2 * n - 1):
                for j in range(2 * n - 1):
                    a, b, c, d = k + i * 2 * n + j, k + (i + 1) * 2 * n + j, k + (i + 1) * 2 * n + j + 1, k + i * 2 * n + j + 1
                    T += [(a, b, c), (a, c, d)] if s > 0 else [(a, c, b), (a, d, c)]
            k += 4 * n * n
    return np.array(S, float), np.array(N), np.array(T)


MAILLES = maillages()
RS, RN, RT = boite_ronde()
IM = {}


def image(nom):
    """l'image et ses réductions, en lumière, multipliée par son opacité"""
    if nom not in IM:
        f = {"disque": "EH_Disque", "lentille": "EH_Lentille", "onde": "EH_Onde", "etoile": "AN_Etoile", "semis": "AN_Semis", "galaxie": "MW_Galaxie", "trait": "MW_Trait"}[nom]
        v = os.environ.get("VARIANTE")
        p = os.path.join(MON, "couleurs", "%s_%s.png" % (f, v)) if v else ""
        b = oiio.ImageBuf(p if v and os.path.exists(p) else os.path.join(MON, f + ".png")).get_pixels(oiio.FLOAT)
        a = np.concatenate([lin(b[..., :3]) * b[..., 3:], b[..., 3:]], 2).astype(F)
        L = [a]
        while L[-1].shape[0] > 4:
            m = L[-1]
            L.append((m[::2, ::2] + m[1::2, ::2] + m[::2, 1::2] + m[1::2, 1::2]) / 4)
        IM[nom] = L
    return IM[nom]


def lire_image(nom, u, v, pas):
    """u à droite, v en haut, de 0 à 1 ; pas : combien de fois l'image est réduite à l'écran"""
    L = image(nom)
    m = L[min(max(int(round(math.log2(max(pas, 1)))), 0), len(L) - 1)]
    n = m.shape[0]
    x, y = np.clip(u * n - .5, 0, n - 1.001), np.clip((1 - v) * n - .5, 0, n - 1.001)
    i, j = x.astype(np.int32), y.astype(np.int32)
    fx, fy = (x - i)[..., None], (y - j)[..., None]
    return (m[j, i] * (1 - fx) + m[j, i + 1] * fx) * (1 - fy) + (m[j + 1, i] * (1 - fx) + m[j + 1, i + 1] * fx) * fy


class Ecran:
    def __init__(self, oeil, vise, fov, w, h):
        self.w, self.h, self.o = w, h, np.asarray(oeil, float)
        z = np.asarray(vise, float) - self.o
        z /= np.linalg.norm(z)
        x = np.cross(z, (0, 1, 0))
        x /= np.linalg.norm(x)
        self.R = np.stack([x, np.cross(x, z), z])
        self.f = h / 2 / math.tan(math.radians(fov / 2))
        yy, xx = np.mgrid[:h, :w]
        self.d = (((xx + .5 - w / 2) / self.f)[..., None] * self.R[0] - ((yy + .5 - h / 2) / self.f)[..., None] * self.R[1] + self.R[2]).astype(F)   # (profondeur 1)
        self.c = np.zeros((h, w, 3), F)
        self.z = np.full((h, w), 1e9, F)
        self.corps = np.zeros((h, w), bool)

    def points(self, P):
        q = (P - self.o) @ self.R.T
        return np.stack([self.w / 2 + q[..., 0] / np.maximum(q[..., 2], 1e-3) * self.f, self.h / 2 - q[..., 1] / np.maximum(q[..., 2], 1e-3) * self.f, q[..., 2]], -1)

    def maille(self, P, T, C, alpha=1.0, corps=False):
        """P sommets, T triangles, C couleur par sommet de triangle (m, 3, 3) ou par triangle (m, 3) ; faces arrière cachées"""
        s = self.points(P)[T]
        D = (s[:, 1, 0] - s[:, 0, 0]) * (s[:, 2, 1] - s[:, 0, 1]) - (s[:, 1, 1] - s[:, 0, 1]) * (s[:, 2, 0] - s[:, 0, 0])
        bon = (D < -1e-6) & (s[..., 2].min(1) > .06)
        x0, x1 = np.floor(s[..., 0].min(1)), np.ceil(s[..., 0].max(1))
        y0, y1 = np.floor(s[..., 1].min(1)), np.ceil(s[..., 1].max(1))
        bon &= (x1 > 0) & (y1 > 0) & (x0 < self.w) & (y0 < self.h)
        for k in np.nonzero(bon)[0]:
            a, b, c = s[k]
            X0, X1, Y0, Y1 = int(max(x0[k], 0)), int(min(x1[k] + 1, self.w)), int(max(y0[k], 0)), int(min(y1[k] + 1, self.h))
            xx, yy = np.arange(X0, X1) + .5, (np.arange(Y0, Y1) + .5)[:, None]
            u = ((xx - a[0]) * (c[1] - a[1]) - (yy - a[1]) * (c[0] - a[0])) / D[k]
            v = ((b[0] - a[0]) * (yy - a[1]) - (b[1] - a[1]) * (xx - a[0])) / D[k]
            m = (u >= 0) & (v >= 0) & (u + v <= 1)
            z = 1 / np.maximum((1 - u - v) / a[2] + u / b[2] + v / c[2], 1e-6)
            Z = self.z[Y0:Y1, X0:X1]
            m &= z < Z
            if not m.any():
                continue
            col = C[k] if C.ndim == 2 else (1 - u - v)[m][:, None] * C[k, 0] + u[m][:, None] * C[k, 1] + v[m][:, None] * C[k, 2]
            K = self.c[Y0:Y1, X0:X1]
            K[m] = K[m] * (1 - alpha) + col * alpha
            if alpha > .98:
                Z[m] = z[m]
                self.corps[Y0:Y1, X0:X1][m] = corps

    def plaque(self, c, x, y, l, h, nom, teinte, alpha, em=0.0, zo=0.0):
        """une image dans le plan (x, y), centrée en c, des deux côtés"""
        c, x, y = np.asarray(c, float), np.asarray(x, float), np.asarray(y, float)
        P = np.array([c - x * l / 2 - y * h / 2, c + x * l / 2 - y * h / 2, c + x * l / 2 + y * h / 2, c - x * l / 2 + y * h / 2])
        s = self.points(P)
        if s[:, 2].max() < .1:
            return
        if s[:, 2].min() < .1:
            X0, X1, Y0, Y1 = 0, self.w, 0, self.h
        else:
            X0, X1 = int(max(s[:, 0].min(), 0)), int(min(s[:, 0].max() + 2, self.w))
            Y0, Y1 = int(max(s[:, 1].min(), 0)), int(min(s[:, 1].max() + 2, self.h))
        if X0 >= X1 or Y0 >= Y1:
            return
        n = np.cross(x, y)
        d = self.d[Y0:Y1, X0:X1]
        dn = d @ n
        t = ((c - self.o) @ n) / np.where(np.abs(dn) < 1e-5, 1e-5, dn)
        p = self.o - c + d * t[..., None]
        u, v = p @ x / l + .5, p @ y / h + .5
        m = (t > .08) & (t - zo < self.z[Y0:Y1, X0:X1]) & (u > 0) & (u < 1) & (v > 0) & (v < 1)
        if not m.any():
            return
        taille = image(nom)[0].shape[0]
        incl = abs(float((c - self.o) @ n)) / max(np.linalg.norm(c - self.o), 1e-3)
        pas = taille / max(self.f * max(l, h) / max(np.linalg.norm(c - self.o), .2), 1) / max(incl, .35) ** .5
        q = lire_image(nom, u[m], v[m], pas)
        A = q[:, 3:] * alpha
        K = self.c[Y0:Y1, X0:X1]
        K[m] = K[m] * (1 - A * (1 - em)) + q[:, :3] * lin(teinte) * alpha

    def monde(self, b, sol, trait, mur, amb, sun):
        """une boîte du décor, lancée au rayon"""
        mi, ma = np.array(b["min"]), np.array(b["max"])
        with np.errstate(divide="ignore", invalid="ignore"):
            t0, t1 = (mi - self.o) / self.d, (ma - self.o) / self.d
        a, z = np.minimum(t0, t1), np.maximum(t0, t1)
        ax = a.argmax(-1)
        t = a.max(-1)
        m = (t < z.min(-1)) & (t > .05) & (t < self.z)
        if not m.any():
            return
        p = self.o + self.d[m] * t[m][:, None]
        k, s = ax[m], -np.sign(np.take_along_axis(self.d[m], ax[m][:, None], 1)[:, 0])
        N = np.zeros((len(k), 3))
        N[np.arange(len(k)), k] = s
        ecl = amb + sun * np.maximum(N @ SOLEIL, 0) + .05 * N[:, 1]
        q = np.where((k == 0)[:, None], p[:, [2, 1]], np.where((k == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]]))
        ep = .02 + t[m] * .0014
        g = (np.abs((q[:, 0] + 2) % 4 - 2) < ep) | (np.abs((q[:, 1] + 2) % 4 - 2) < ep)
        base = np.where(((k == 1) & (s > 0))[:, None], np.where(g[:, None], lin(trait), lin(sol)), np.where(g[:, None], lin(mur) * .8, lin(mur)))
        self.c[m] = base * ecl[:, None]
        self.z[m] = t[m]


def flou(g, s):
    for ax in (0, 1):
        for _ in range(2):
            z = np.cumsum(np.pad(g, [(s + 1, s) if i == ax else (0, 0) for i in range(3)], mode="edge"), ax, dtype=np.float64)
            n = g.shape[ax]
            g = ((np.take(z, range(2 * s + 1, 2 * s + 1 + n), ax) - np.take(z, range(n), ax)) / (2 * s + 1)).astype(F)
    return g


def eclaire(N, amb, sun):
    return amb * (.78 + .22 * N[..., 1:2]) + sun * np.maximum(N @ SOLEIL, 0)[..., None]


def corps(E, p, amb, sun, voile, alpha):
    cf = np.array(p["cf"])
    R, T = cf[3:].reshape(3, 3), np.array(p["taille"], float)
    r = {"Head": .46, "Handle": .42}.get(p["nom"], .17) * min(min(T), 1.2)
    P = (RS * (T / 2 - r) + RN * r) @ R.T + cf[:3]
    N = RN @ R.T
    c = lin(p["c"])
    col = c * eclaire(N, amb, sun)
    if voile and voile["tr"] < .995:
        col = col * voile["tr"] + lin(voile["c"]) * (1 - voile["tr"])
    E.maille(P, RT, col[RT], alpha, True)
    if p["nom"] == "Head":            # un visage simple, qui s'étire avec la tête
        h = T / 1.2
        for x, y, sx, sy in ((-.21, .12, .055, .12), (.21, .12, .055, .12), (0, -.22, .17, .035)):
            c0 = np.array((x * h[0], y * h[1], -T[2] / 2 - .012)) @ R.T + cf[:3]
            a = np.linspace(0, 2 * np.pi, 13)[:-1]
            Q = c0 + np.outer(np.cos(a) * sx * h[0], R[:, 0]) + np.outer(np.sin(a) * sy * h[1], R[:, 1])
            tri = np.array([(0, i + 1, i) for i in range(1, 11)])
            f = .02 if not (voile and voile["tr"] < .995) else .02 * voile["tr"] + .3 * (1 - voile["tr"])
            E.maille(Q, tri, np.full((10, 3), f) + (0 if f <= .02 else lin(voile["o"]) * .6 * (1 - voile["tr"])), alpha, True)


def adversaire(E, x, z, amb, sun):
    """un adversaire debout, au loin : on doit le lire à travers"""
    for nom, t, c, col in (("t", (2, 1.6, 1), (0, 3.55, 0), (.18, .62, .34)), ("Head", (1.2, 1.2, 1.2), (0, 4.95, 0), (.92, .76, .62)), ("b", (1, 2.3, 1), (-1.5, 3.2, 0), (.18, .62, .34)),
                           ("b", (1, 2.3, 1), (1.5, 3.2, 0), (.18, .62, .34)), ("j", (.96, 2.7, 1), (-.5, 1.35, 0), (.2, .2, .26)), ("j", (.96, 2.7, 1), (.5, 1.35, 0), (.2, .2, .26))):
        corps(E, {"nom": nom, "taille": t, "cf": [x + c[0], c[1], z + c[2], -1, 0, 0, 0, 1, 0, 0, 0, -1], "c": col}, amb, sun, None, 1.0)


def rendre(D, im, w, decor="clair", ss=2, adv=True, h=None):
    ciel, sol, trait, mur, sun, amb = DECORS[decor]
    W = w * ss
    H = (h or w * 9 // 16) * ss
    oeil = np.array(D["camera"])
    vise = np.array(D["vise"], float)
    dist = np.linalg.norm(oeil - vise)
    fov = D.get("fov") or (70 if dist < 25 else 34)
    if D["serie"] >= 5 and dist < 11 and D.get("suit", True):    # le tueur lève un peu les yeux vers la galaxie
        t = im["t"]
        q = min(max((t - .5) / .9, 0), 1)
        vise = vise + np.array((0, 1.5, 0)) * q * q * (3 - 2 * q)
    E = Ecran(oeil, vise, fov, W, H)
    E.c[:] = lin(ciel)
    if decor == "clair":
        E.c[:] = lin(ciel) * (1 + .15 * np.clip(1 - E.d[..., 1:2] * 2, 0, 1))
    for b in D["boites"]:
        if b["nom"] != "écran":
            E.monde(b, sol, trait, mur, amb, sun)
    if len(D["boites"]) == 1:
        for b in (((-80, 0, -40), (-6, 9, -36)), ((6, 0, -46), (80, 12, -42)), ((-34, 0, -80), (-30, 12, 80))):
            E.monde({"min": b[0], "max": b[1]}, sol, trait, mur, amb, sun)
        if adv:
            adversaire(E, 2.6, -13, amb, sun)
            adversaire(E, -6.5, -19, amb, sun)
            E.corps[:] = False                # (le contour du Highlight n'entoure que la victime)
    L = im.get("lum")
    if L and L["b"] > .02:        # la lumière du finisher, sur le décor
        m = E.z < 1e8
        p = E.o + E.d[m] * E.z[m][:, None] - np.array(L["p"])
        k = np.clip(1 - np.linalg.norm(p, axis=1) / L["r"], 0, 1) ** 2 * L["b"] * .5
        E.c[m] *= 1 + k[:, None] * lin(L["c"])
    V = im.get("voile")
    tard = []
    for p in im["pieces"]:
        if p["corps"]:
            if p["tr"] < .02:
                corps(E, p, amb, sun, V, 1.0)
            else:
                tard.append((np.linalg.norm(np.array(p["cf"][:3]) - E.o), "c", p))
            continue
        v, T, g, lisse, _ = MAILLES[p["nom"]]
        cf = np.array(p["cf"])
        R, tt = cf[3:].reshape(3, 3), np.array(p["taille"])
        # (maillage arrivé tourné : on retrouve sa pose par sa boîte)
        M0 = np.ptp(MAILLES[p["nom"]][4], 0)
        if D.get("tourne"):
            Q = D["tourne"]
            v = v @ Q
        P = (v * tt) @ R.T + cf[:3]
        n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        c = lin(p["c"]) * g[:, None]
        if p["neon"]:
            col = c * 3
        else:
            vue = E.o - P[T].mean(1)
            vue /= np.linalg.norm(vue, axis=1, keepdims=True)
            hh = vue + SOLEIL
            hh /= np.linalg.norm(hh, axis=1, keepdims=True)
            col = c * (eclaire(n, amb, sun) * 1.1) + np.maximum((n * hh).sum(1), 0)[:, None] ** 24 * .5 * sun
        if p["tr"] < .02:
            E.maille(P, T, col.astype(F), 1.0)
        else:
            tard.append((np.linalg.norm(cf[:3] - E.o), "m", (P, T, col.astype(F), 1 - p["tr"])))
    if V and V["otr"] < .99:      # le contour du Highlight
        m = E.corps
        e = m.copy()
        for _ in range(int(round(1.5 * ss * w / 960 + .5))):
            e = e | np.roll(e, 1, 0) | np.roll(e, -1, 0) | np.roll(e, 1, 1) | np.roll(e, -1, 1)
        e &= ~m
        E.c[e] = E.c[e] * V["otr"] + lin(V["o"]) * (1 - V["otr"])
    for q in im["plaques"]:
        cf = np.array(q["cf"])
        R = cf[3:].reshape(3, 3)
        tard.append((np.linalg.norm(cf[:3] - E.o) - (.0 if q["couches"][0]["im"] in ("galaxie", "disque") else .3), "p", (cf[:3], R, q)))
    for q in im["particules"]:
        if q["tr"] < .99 and q["s"] > .01:
            tard.append((np.linalg.norm(np.array(q["p"]) - E.o) - q.get("zo", 0), "g", q))
    for i, q in enumerate(im["traits"]):
        tard.append((np.linalg.norm((np.array(q["a"]) + q["b"]) / 2 - E.o) - .1 * i, "t", q))
    for _, genre, q in sorted(tard, key=lambda x: -x[0]):
        if genre == "c":
            corps(E, q, amb, sun, V, 1 - q["tr"])
        elif genre == "m":
            E.maille(*q)
        elif genre == "p":
            for c in q[2]["couches"]:
                E.plaque(q[0], q[1][:, 0], q[1][:, 1], q[2]["l"] * c["k"], q[2]["h"] * c["k"], c["im"], c["c"], 1 - c["tr"])
        elif genre == "g":
            c = np.array(q["p"])
            z = (E.o - c) / np.linalg.norm(E.o - c)
            x = np.cross((0, 1, 0), z)
            x /= max(np.linalg.norm(x), 1e-6)
            y, a = np.cross(z, x), math.radians(q["rot"])
            E.plaque(c, x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a), q["s"], q["s"], q["im"], q["c"], 1 - q["tr"], q["em"], q.get("zo", 0))
        else:
            a, b = np.array(q["a"]), np.array(q["b"])
            y = b - a
            l = np.linalg.norm(y)
            if l > .02:
                y /= l
                x = np.cross(y, E.o - (a + b) / 2)
                E.plaque((a + b) / 2, x / max(np.linalg.norm(x), 1e-6), y, (q["la"] + q["lb"]) / 2, l, q["im"], q["c"], 1 - q["tr"])
    c = E.c
    vif = np.minimum(c, 3) * np.clip((c.max(-1, keepdims=True) - 1) / .4, 0, 1)
    c = np.minimum(c, 3) + .40 * flou(vif, max(1, W // 420)) + .16 * flou(vif, max(2, W // 110))
    c = np.clip(c, 0, 1)
    c = c.reshape(H // ss, ss, w, ss, 3).mean((1, 3))
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055).astype(F)


def ecrire(chemin, a, q=90):
    a = np.ascontiguousarray(np.clip(a, 0, 1).astype(F))
    s = oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8)
    s.attribute("Compression", "jpeg:%d" % q)
    b = oiio.ImageBuf(s)
    b.set_pixels(oiio.ROI(), a)
    os.makedirs(os.path.dirname(os.path.abspath(chemin)), exist_ok=True)
    assert b.write(chemin), b.geterror()


CHIFFRES = {"0": "75557", "1": "26227", "2": "71747", "3": "71717", "4": "55711", "5": "74717", "6": "74757", "7": "71222", "8": "75757", "9": "75717", ".": "00002"}


def ecrit(c, texte, x=6, y=6, k=3):
    """le temps, en petits chiffres (pas de police sous la main)"""
    l = len(texte) * 4 * k + k
    c[y - 3:y + 5 * k + 3, x - 3:x + l] = c[y - 3:y + 5 * k + 3, x - 3:x + l] * .25
    for i, t in enumerate(texte):
        for j, r in enumerate(CHIFFRES[t]):
            for b in range(3):
                if int(r) >> (2 - b) & 1:
                    c[y + j * k:y + j * k + k, x + (i * 4 + b) * k:x + (i * 4 + b) * k + k] = 1


# les teintes du module (ses repères, dans cet ordre), et ce qu'elles deviennent dans les 4 couleurs : les mêmes valeurs que NOTES.md §6
REPERES = [(212, 162, 74), (255, 226, 178), (190, 92, 26), (22, 26, 70), (96, 168, 226), (58, 92, 190), (196, 62, 140), (190, 134, 62), (235, 158, 48), (214, 190, 150)]
TEINTES = {  # or, creme, braise, voile, bras, bleu, rose, noyau, puis l'ambre et la lueur (qui suivent l'or et la creme)
    "RedGiant": [(214, 138, 108), (255, 236, 190), (150, 42, 24), (44, 28, 40), (232, 118, 40), (176, 46, 18), (190, 26, 52), (214, 140, 70), (235, 140, 90), (214, 184, 150)],
    "Pulsar": [(178, 186, 198), (236, 246, 250), (30, 92, 124), (10, 24, 42), (70, 196, 226), (30, 84, 150), (60, 140, 200), (120, 190, 214), (190, 222, 235), (190, 214, 224)],
    "Stardust": [(222, 190, 132), (255, 240, 214), (176, 84, 120), (84, 60, 128), (232, 152, 186), (150, 84, 160), (206, 84, 140), (214, 164, 120), (235, 196, 130), (220, 204, 186)],
    "Wormhole": [(176, 122, 74), (236, 246, 214), (84, 42, 150), (12, 54, 48), (64, 214, 178), (16, 128, 112), (130, 60, 200), (150, 200, 120), (214, 146, 84), (200, 220, 180)],
}


def repeindre(x, v):
    """les couleurs d'une image de la scène, dans la couleur v"""
    if isinstance(x, dict):
        return {k: repeindre(y, v) for k, y in x.items()}
    if isinstance(x, list):
        if len(x) == 3 and all(isinstance(y, (int, float)) and 0 <= y <= 1 for y in x):
            for a, b in zip(REPERES, TEINTES[v]):
                if all(abs(y * 255 - z) < 1.5 for y, z in zip(x, a)):
                    return [z / 255 for z in b]
            return x
        return [repeindre(y, v) for y in x]
    return x


def une(a):
    f, t, w, decor, M, opt = a
    v = opt.get("variante")
    if (v or "") != os.environ.get("VARIANTE", ""):
        os.environ["VARIANTE"] = v or ""
        IM.clear()
    D = charge(f)
    D = dict(D, **opt.get("D", {}))
    im = min(D["images"], key=lambda i: abs(i["t"] - t))
    if v:
        im = repeindre(im, v)
    c = rendre(D, im, w, decor, opt.get("ss", 2), opt.get("adv", True), opt.get("h"))
    if M:
        h, l = c.shape[:2]
        c = c[int(M[1] * h):int(M[3] * h), int(M[0] * l):int(M[2] * l)].copy()
    if opt.get("temps", True):
        ecrit(c, "%.2f" % im["t"])
    return c


_D = {}


def charge(f):
    if f not in _D:
        _D[f] = json.load(open(f, encoding="utf-8"))
    return _D[f]


def planche(taches, sortie, col, bord=4, q=90):
    """taches : des arguments de une(), None pour une case vide"""
    with Pool(min(4, max(1, len(taches)))) as P:
        R = P.map(une, [t for t in taches if t], chunksize=1)
    R = iter(R)
    R = [next(R) if t else None for t in taches]
    h, l = next(r for r in R if r is not None).shape[:2]
    n = (len(R) + col - 1) // col
    G = np.zeros((n * (h + bord) - bord, col * (l + bord) - bord, 3), F) + .04
    for i, c in enumerate(R):
        if c is not None:
            G[i // col * (h + bord):i // col * (h + bord) + h, i % col * (l + bord):i % col * (l + bord) + l] = c
    ecrire(sortie, G, q)
    print("FINI", sortie, G.shape)


if __name__ == "__main__":
    a = sys.argv[1:]
    w = int(a[3]) if len(a) > 3 else 640
    if a[2] == "tout":
        D = charge(a[0])
        with Pool(4) as P:
            T = [(a[0], i["t"], w, "clair", None, {"temps": False}) for i in D["images"]]
            for i, c in enumerate(P.imap(une, T, chunksize=2)):
                ecrire(os.path.join(a[1], "%03d.png" % i), c)
        print("FINI", a[1], len(T))
    else:
        M = [float(x) for x in a[6].split(",")] if len(a) > 6 else None
        planche([(a[0], float(t), w, a[5] if len(a) > 5 else "clair", M, {}) for t in a[2].split(",")], a[1], int(a[4]) if len(a) > 4 else 3)
