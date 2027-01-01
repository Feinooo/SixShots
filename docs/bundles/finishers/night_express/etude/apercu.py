# -*- coding: utf-8 -*-
"""
Aperçu rapide SANS Blender (quand les rendus attendent leur tour) : un petit traceur de triangles en numpy, à partir des mêmes *.json et des vrais FBX.
Moins beau qu'etude.py (pas d'ombre, halo du néon approché), mais mêmes places, mêmes tailles, mêmes transparences.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I apercu.py <scene.json> <sortie.png> <vue> <t1,t2,...|tout> [largeur] [colonnes] [x0,y0,x1,y1 : un morceau de l'écran, de 0 à 1]
Si la sortie est un dossier : une image par instant, lissée, nommée comme celles d'etude.py (pour planche.ps1 et film.py).
"""
import json
import math
import os
import struct
import sys
import zlib
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(ICI)
TRAIN = os.path.normpath(os.path.join(MON, "..", "..", "..", "couteaux", "finishers", "lasttrain"))


def fbx(chemin):
    """les maillages d'un FBX binaire : { nom : (sommets, triangles, gris par coin) }, dans le repère de Blender"""
    b = open(chemin, "rb").read()
    v = struct.unpack("<I", b[23:27])[0]
    tete = "<QQQB" if v >= 7500 else "<IIIB"
    n0 = struct.calcsize(tete)

    def noeud(p):
        fin, np_, lp, ln = struct.unpack(tete, b[p:p + n0])
        if fin == 0:
            return None, p + n0
        nom = b[p + n0:p + n0 + ln].decode()
        q, props = p + n0 + ln, []
        f = q + lp
        for _ in range(np_):
            t = chr(b[q])
            q += 1
            if t in "YCIFDL":
                k = {"Y": "h", "C": "?", "I": "i", "F": "f", "D": "d", "L": "q"}[t]
                props.append(struct.unpack("<" + k, b[q:q + struct.calcsize(k)])[0])
                q += struct.calcsize(k)
            elif t in "SR":
                l = struct.unpack("<I", b[q:q + 4])[0]
                props.append(b[q + 4:q + 4 + l])
                q += 4 + l
            else:
                n, enc, l = struct.unpack("<III", b[q:q + 12])
                d = b[q + 12:q + 12 + l]
                props.append(np.frombuffer(zlib.decompress(d) if enc else d, {"f": "<f4", "d": "<f8", "l": "<i8", "i": "<i4", "b": "i1"}[t]))
                q += 12 + l
        enfants = []
        q = f
        while q < fin:
            e, q = noeud(q)
            if e is None:
                break
            enfants.append(e)
        return (nom, props, enfants), fin
    p, racine = 27, []
    while p < len(b):
        e, p = noeud(p)
        if e is None:
            break
        racine.append(e)
    objets = next(x for x in racine if x[0] == "Objects")[2]
    liens = [(c[1][1], c[1][2]) for c in next(x for x in racine if x[0] == "Connections")[2] if c[1][0] == b"OO"]
    modeles = {o[1][0]: o[1][1].split(b"\0")[0].decode() for o in objets if o[0] == "Model"}
    R = {}
    for o in objets:
        if o[0] != "Geometry":
            continue
        f = {e[0]: e for e in o[2]}
        S, I = f["Vertices"][1][0].reshape(-1, 3), f["PolygonVertexIndex"][1][0]
        g = np.ones(len(I))
        if "LayerElementColor" in f:
            c = {e[0]: e for e in f["LayerElementColor"][2]}
            g = c["Colors"][1][0].reshape(-1, 4)[c["ColorIndex"][1][0], 0]
        T, G, poly = [], [], []
        for k, i in enumerate(I):
            poly.append((i if i >= 0 else -i - 1, g[k]))
            if i < 0:
                for a in range(1, len(poly) - 1):
                    T.append((poly[0][0], poly[a][0], poly[a + 1][0]))
                    G.append((poly[0][1], poly[a][1], poly[a + 1][1]))
                poly = []
        nom = next(modeles[y] for x, y in liens if x == o[1][0] and y in modeles)
        R[nom] = (S, np.array(T), np.array(G))
    return R


MAILLES = {}
for f in (os.path.join(TRAIN, "LastTrain_Effets.fbx"), os.path.join(MON, "SheriffLastTrainNuit_Effets.fbx")):
    fiche = json.load(open(os.path.join(os.path.dirname(f), "fiche.json"), encoding="utf-8"))["objets"]
    for nom, (S, T, G) in fbx(f).items():
        if nom.startswith("Marqueur") or nom not in fiche:
            continue
        t = S.max(0) - S.min(0)
        bon = np.array(fiche[nom]["max"]) - np.array(fiche[nom]["min"])
        k = bon.max() / t.max()
        assert np.allclose(t * k, bon, atol=.02), (nom, t * k, bon)
        V = np.stack([-S[:, 0], S[:, 2], S[:, 1]], 1)
        V = (V - (V.max(0) + V.min(0)) / 2) / np.maximum(V.max(0) - V.min(0), 1e-4)
        MAILLES[nom] = (V, T, G)
C = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
CT = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
MAILLES["cube"] = (C, CT, np.ones((12, 3)))


def png(chemin):
    b = open(chemin, "rb").read()
    p, d = 8, b""
    while p < len(b):
        n, t = struct.unpack(">I4s", b[p:p + 8])
        c = b[p + 8:p + 8 + n]
        if t == b"IHDR":
            w, h, prof, genre = struct.unpack(">IIBB", c[:10])
        elif t == b"IDAT":
            d += c
        p += 12 + n
    k = {6: 4, 2: 3, 0: 1, 4: 2}[genre]
    o = k * prof // 8
    d, l = np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, -1), w * o
    A, av = np.zeros((h, l), np.uint8), np.zeros(l, np.int32)
    for y in range(h):
        f, x = d[y, 0], d[y, 1:].astype(np.int32)
        if f == 0:
            r = x
        elif f == 2:
            r = (x + av) & 255
        else:
            r = np.zeros(l, np.int32)
            for i in range(l):
                a, u, c = (r[i - o] if i >= o else 0), av[i], (av[i - o] if i >= o else 0)
                if f == 1:
                    q = a
                elif f == 3:
                    q = (a + u) // 2
                else:
                    z = a + u - c
                    pa, pb, pc = abs(z - a), abs(z - u), abs(z - c)
                    q = a if pa <= pb and pa <= pc else u if pb <= pc else c
                r[i] = (x[i] + q) & 255
        A[y] = r
        av = r
    A = A.reshape(h, w, k, prof // 8)[..., 0] / 255
    return A if k == 4 else np.concatenate([A[..., :1]] * 3 + [A[..., 1:2] if k == 2 else np.ones((h, w, 1))], 2)


def ecrire(chemin, a):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    h, w = a.shape[:2]
    bloc = lambda t, c: struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c))
    brut = b"".join(b"\0" + a[y].tobytes() for y in range(h))
    open(chemin, "wb").write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))


IM = {k: png(os.path.join(x, n)) for k, x, n in (("bouffee", TRAIN, "LT_Bouffee.png"), ("rond", TRAIN, "LT_Rond.png"), ("nuit", MON, "NE_Nuit.png"),
      ("semis", MON, "NE_Semis.png"), ("etoile", MON, "NE_Etoile.png"), ("faisceau", MON, "NE_Faisceau.png"))}
lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + .055) / 1.055) ** 2.4)
SOLEIL = np.array((-.30, .78, .42)) / np.linalg.norm((-.30, .78, .42))


class Ecran:
    def __init__(self, oeil, vise, fov, w, h):
        self.w, self.h, self.o = w, h, oeil
        z = vise - oeil
        z = z / np.linalg.norm(z)
        x = np.cross(z, (0, 1, 0))
        x /= np.linalg.norm(x)
        self.R = np.stack([x, np.cross(x, z), z])
        self.f = h / 2 / math.tan(math.radians(fov / 2))
        yy, xx = np.mgrid[:h, :w]
        self.d = ((xx + .5 - w / 2) / self.f)[..., None] * self.R[0] - ((yy + .5 - h / 2) / self.f)[..., None] * self.R[1] + self.R[2]
        self.c = np.ones((h, w, 3)) * lin((.05, .87, .91))
        self.z = np.full((h, w), 1e9)

    def tri(self, P, c, alpha=1.0, im=None, uv=None, em=0.0, ecrit=True):
        """un triangle : couleur par coin (linéaire), ou une image"""
        q = (P - self.o) @ self.R.T
        if q[:, 2].min() < .05:
            return
        s = np.stack([self.w / 2 + q[:, 0] / q[:, 2] * self.f, self.h / 2 - q[:, 1] / q[:, 2] * self.f], 1)
        x0, y0 = np.maximum(np.floor(s.min(0)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(s.max(0)).astype(int) + 1, (self.w, self.h))
        if x0 >= x1 or y0 >= y1:
            return
        a, b, d = s
        D = (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0])
        if abs(D) < 1e-9:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1] + .5
        u = ((xx - a[0]) * (d[1] - a[1]) - (yy - a[1]) * (d[0] - a[0])) / D
        v = ((b[0] - a[0]) * (yy - a[1]) - (b[1] - a[1]) * (xx - a[0])) / D
        m = (u >= 0) & (v >= 0) & (u + v <= 1)
        if not m.any():
            return
        iz = (1 - u - v) / q[0, 2] + u / q[1, 2] + v / q[2, 2]
        z = 1 / np.maximum(iz, 1e-9)
        Z, K = self.z[y0:y1, x0:x1], self.c[y0:y1, x0:x1]
        m &= z < Z
        if not m.any():
            return
        W = np.stack([(1 - u - v) / q[0, 2], u / q[1, 2], v / q[2, 2]], -1)[m] * z[m][:, None]
        if im is not None:
            t = W @ uv
            h, w = im.shape[:2]
            px = im[np.clip(((1 - t[:, 1]) * h).astype(int), 0, h - 1), np.clip((t[:, 0] * w).astype(int), 0, w - 1)]
            A, c_ = px[:, 3:] * alpha, lin(px[:, :3]) * c
        else:
            A, c_ = alpha, W @ c
        K[m] = K[m] * (1 - A * (1 - em)) + c_ * A
        if ecrit and alpha > .999 and im is None:
            Z[m] = z[m]


def carre(E, c, x, y, coul, alpha, im, em=0.0):
    P = np.array([c - x - y, c + x - y, c + x + y, c - x + y])
    U = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)
    for t in ((0, 1, 2), (0, 2, 3)):
        E.tri(P[list(t)], coul, alpha, im, U[list(t)], em, False)


def rendre(D, im, vue, w, regard, morceau=None):
    oeil, et, t = np.array(D["camera"]), np.array(D["etoile"]), im["t"]
    y0 = D["pivot"][1]
    vise, fov = {"cote": (np.array((-2, y0 + 6.5, -4)), 70), "loin": (np.array((0, 5.5, -3)), 30)}.get(vue, (np.array((0, y0 + 3.4, 0)), 80))
    v = (vise - oeil) / np.linalg.norm(vise - oeil)
    if vue == "leve" and t > 1.7:
        q = [x for x in im["pieces"] if x["nom"] == "Queue_Corps"]
        r = (np.array(q[0]["cf"][:3]) if q and t < 3.05 else et) - oeil
        u = min(1, (t - 1.7) / .5)
        v = v * (1 - .75 * u * u * (3 - 2 * u)) + r / np.linalg.norm(r) * .75 * u * u * (3 - 2 * u)
    E = Ecran(oeil, oeil + v, fov, w, w * 9 // 16)
    # le décor : sol quadrillé, murs
    for b in D["boites"]:
        if b["nom"] in ("sol", "toit", "sol du bas"):
            k = (b["max"][1] - oeil[1]) / np.where(np.abs(E.d[..., 1]) < 1e-6, 1e-6, E.d[..., 1])
            p = oeil + E.d * k[..., None]
            m = (k > 0) & (k < E.z) & (p[..., 0] > b["min"][0]) & (p[..., 0] < b["max"][0]) & (p[..., 2] > b["min"][2]) & (p[..., 2] < b["max"][2])
            g = (np.abs((p[..., 0] + 1) % 4 - 1) < .03 + k * .002) | (np.abs((p[..., 2] + 1) % 4 - 1) < .03 + k * .002)
            E.c[m] = np.where(g[..., None], lin((.58, .69, .94)), lin((.76, .82, .95)))[m]
            E.z[m] = k[m]
        elif b["nom"] != "invisible":
            mi, ma = np.array(b["min"]), np.array(b["max"])
            transp = vue == "cote"
            V, T, _ = MAILLES["cube"]
            P = V * (ma - mi) + (ma + mi) / 2
            for a in T:
                n = np.cross(P[a[1]] - P[a[0]], P[a[2]] - P[a[0]])
                if n @ (oeil - P[a[0]]) < 0:
                    n = -n
                n = n / np.linalg.norm(n)
                if (oeil - P[a[0]]) @ n > 0:
                    E.tri(P[a], np.ones((3, 3)) * lin((.50, .62, .87)) * (.62 + .45 * max(n @ SOLEIL, 0)), .15 if transp else 1.0)
    if [b["nom"] for b in D["boites"]] == ["sol"]:
        for mi, ma in (((-80, 0, -35), (80, 12, -34)), ((-45, 0, -80), (-44, 12, 80))):
            P = C * (np.array(ma) - mi) + (np.array(ma) + mi) / 2
            for a in CT:
                n = np.cross(P[a[1]] - P[a[0]], P[a[2]] - P[a[0]])
                n = n / np.linalg.norm(n) * (1 if n @ (oeil - P[a[0]]) > 0 else -1)
                E.tri(P[a], np.ones((3, 3)) * lin((.50, .62, .87)) * (.62 + .45 * max(n @ SOLEIL, 0)))
    # les pièces : les pleines, puis le reste, du plus loin au plus près
    fond, L = E.c.copy(), []
    for p in im["pieces"]:
        V, T, G = MAILLES[p["nom"] if p["nom"] in MAILLES else "cube"]
        x, y, z, *r = p["cf"]
        P = (V * np.array(p["taille"])) @ np.array(r).reshape(3, 3).T + np.array((x, y, z))
        N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        face = ((oeil - P[T[:, 0]]) * N).sum(1) > 0
        for k in np.nonzero(face)[0]:
            c = lin(p["c"]) * lin(G[k])[:, None]
            if p["neon"]:
                c = c * 3
            else:
                c = c * (.58 + .62 * max(N[k] @ SOLEIL, 0))
            L.append((np.linalg.norm(P[T[k]].mean(0) - oeil), p["tr"], P[T[k]], c))
        if p["nom"] == "Head":
            k = p["taille"][1] / 1.2
            r = np.array(r).reshape(3, 3)
            if (oeil - np.array((x, y, z))) @ -r[:, 2] > 0:
                for a, b, sx, sy in ((-.2, .1, .05, .1), (.2, .1, .05, .1), (0, -.24, .17, .035)):
                    c0 = np.array((x, y, z)) + r @ np.array((a * k, b * k, -.62 * k))
                    X, Y = r[:, 0] * sx * k, r[:, 1] * sy * k
                    L.append((np.linalg.norm(c0 - oeil) - .2, p["tr"], np.array((c0 - X - Y, c0 + X - Y, c0 + X + Y)), np.zeros((3, 3)) + .01))
                    L.append((np.linalg.norm(c0 - oeil) - .2, p["tr"], np.array((c0 - X - Y, c0 + X + Y, c0 - X + Y)), np.zeros((3, 3)) + .01))
    for q in (x for x in L if x[1] < .001):
        E.tri(q[2], q[3])
    L = [(a, "t", b, c, d) for a, b, c, d in L if b >= .001]
    for q in im.get("images", []):
        x, y, z, *r = q["cf"]
        r, t3 = np.array(r).reshape(3, 3), np.array(q["taille"])
        x_, y_, n = {"Top": (r[:, 0] * t3[0] / 2, -r[:, 2] * t3[2] / 2, r[:, 1]), "Back": (r[:, 0] * t3[0] / 2, r[:, 1] * t3[1] / 2, r[:, 2]),
                     "Front": (-r[:, 0] * t3[0] / 2, r[:, 1] * t3[1] / 2, -r[:, 2])}[q["face"]]
        c = np.array((x, y, z)) + n * .03
        if (oeil - c) @ n > 0:
            L.append((np.linalg.norm(c - oeil) - q["z"] * .01 + (30 if q["face"] == "Top" else 0), "i", q["tr"], (c, x_, y_), lin(q["c"]), IM[q["im"]], 0.0))
    for q in im["particules"]:
        if q["tr"] > .99 or q["s"] < .01:
            continue
        c = np.array(q["p"])
        z = (oeil - c) / np.linalg.norm(oeil - c)
        x = np.cross((0, 1, 0), z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        a, h = math.radians(q["rot"]), q["s"] / 2
        c = c + z * q["z"]
        L.append((np.linalg.norm(c - oeil), "i", q["tr"], (c, (x * math.cos(a) + y * math.sin(a)) * h, (y * math.cos(a) - x * math.sin(a)) * h), lin(q["c"]) * q["br"], IM[q["im"]], q["em"]))
    if im.get("faisceau"):
        q = im["faisceau"]
        a, b = np.array(q["a"]), np.array(q["b"])
        x = np.cross(b - a, oeil - a)
        L.append((np.linalg.norm((a + b) / 2 - oeil), "f", q, a, b, x / np.linalg.norm(x)))
    for h in im["traines"]:
        for p, q in zip(h, h[1:]):
            a, b = (np.array(p["a"]) + p["b"]) / 2, (np.array(q["a"]) + q["b"]) / 2
            l = np.linalg.norm(np.array(p["a"]) - p["b"]) / 2
            x = np.cross(b - a, oeil - a)
            if np.linalg.norm(x) > 1e-5:
                x = x / np.linalg.norm(x) * l
                for T in ((a - x, a + x, b + x), (a - x, b + x, b - x)):
                    L.append((np.linalg.norm(a - oeil), "t", (p["tr"] + q["tr"]) / 2, np.array(T), np.ones((3, 3)) * lin(q["c"]) * 1.4))
    for q in sorted(L, key=lambda x: -x[0]):
        if q[1] == "t":
            E.tri(q[3], q[4], 1 - q[2], ecrit=False)
        elif q[1] == "i":
            carre(E, *q[3], q[4], 1 - q[2], q[5], q[6])
        else:
            _, _, f, a, b, x = q
            for i in range(8):
                u0, u1 = i / 8, (i + 1) / 8
                l0, l1 = (f["la"] + (f["lb"] - f["la"]) * u0) / 2, (f["la"] + (f["lb"] - f["la"]) * u1) / 2
                p0, p1 = a + (b - a) * u0, a + (b - a) * u1
                P = np.array((p0 - x * l0, p0 + x * l0, p1 + x * l1, p1 - x * l1))
                U = np.array(((u0, 0), (u0, 1), (u1, 1), (u1, 0)))
                for T in ((0, 1, 2), (0, 2, 3)):
                    E.tri(P[list(T)], lin(f["c"]), 1 - f["tr"], IM["faisceau"], U[list(T)], f["em"], False)
    c = E.c
    vif = np.minimum(c, 3) * np.clip((c.max(-1, keepdims=True) - 1) / .35, 0, 1)
    for s in (max(1, w // 320), max(2, w // 110)):
        g = vif
        for ax in (0, 1):
            for _ in range(2):
                z_ = np.cumsum(np.pad(g, [(s + 1, s) if i == ax else (0, 0) for i in range(3)]), ax)
                n = g.shape[ax]
                g = (np.take(z_, range(2 * s + 1, 2 * s + 1 + n), ax) - np.take(z_, range(n), ax)) / (2 * s + 1)
        c = np.minimum(c, 3) + (.45 if s < 5 else .16) * g
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


if __name__ == "__main__":
    a = sys.argv[1:]
    D = json.load(open(a[0], encoding="utf-8"))
    T, w = [i["t"] for i in D["images"]] if a[3] == "tout" else [float(x) for x in a[3].split(",")], int(a[4]) if len(a) > 4 else 640
    if os.path.isdir(a[1]):
        for t in T:
            im = min(D["images"], key=lambda i: abs(i["t"] - t))
            c = rendre(D, im, a[2], w * 2, None)
            h = c.shape[0] // 4 * 4
            c = c[:h].reshape(h // 2, 2, w, 2, 3).mean((1, 3))
            ecrire(os.path.join(a[1], "%s_%s_%03d.png" % (os.path.splitext(os.path.basename(a[0]))[0], a[2], round(im["t"] * 100))), c)
        print("FINI", a[1], len(T), "images")
        sys.exit()
    col = int(a[5]) if len(a) > 5 else 3
    M = [float(x) for x in a[6].split(",")] if len(a) > 6 else (0, 0, 1, 1)
    R = []
    for t in T:
        im = min(D["images"], key=lambda i: abs(i["t"] - t))
        c = rendre(D, im, a[2], w, None)
        h = c.shape[0]
        c = c[int(M[1] * h):int(M[3] * h), int(M[0] * w):int(M[2] * w)].copy()
        c[:3, :int(c.shape[1] * im["t"] / 3.9)] = (1, .5, .1)      # (la barre du temps)
        R.append(c)
    h, l = R[0].shape[:2]
    n = (len(R) + col - 1) // col
    P = np.zeros((n * (h + 4) - 4, col * (l + 4) - 4, 3)) + .06
    for i, c in enumerate(R):
        P[i // col * (h + 4):i // col * (h + 4) + h, i % col * (l + 4):i % col * (l + 4) + l] = c
    ecrire(a[1], P)
    print("FINI", a[1])
