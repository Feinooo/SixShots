# -*- coding: utf-8 -*-
"""
Les images d'étude de CONSTELLATION et NEW PLANET, SANS Blender (la file des rendus est partagée) : un petit moteur de triangles en numpy, nourri par ce que
le VRAI module a calculé (banc.py -> *.json) et par les vrais volumes (../formes.py, ceux du FBX).
    python -I -B rendu.py <scene.json> <sortie.png|dossier> <vue> <t1,t2,...|tout> [largeur] [colonnes] [x0,y0,x1,y1] [decor]
vues : pres (l'écran du tueur, FOV 80, tête fixe), suivi (le même, il suit des yeux), cote, loin (40 studs, taille réelle au centre d'un écran 1080p)
decor : clair, bleu, ombre, nuit. Ce qui est imité de Roblox : soleil et ambiance, néon (couleur x 3 en lumière puis halo), LightEmission et LightInfluence
des particules et des Beam, faces arrière invisibles. Ce n'est pas Roblox.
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
sys.path.insert(0, MON)
import formes

lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055)
unit = lambda v: v / max(np.linalg.norm(v), 1e-12)
DECORS = {  # sol, murs, ciel, ambiance, soleil
    "clair": ((.80, .86, .97), (.52, .65, .89), (.05, .87, .91), .52, .52),
    "bleu": ((.80, .86, .97), (.10, .42, .88), (.05, .87, .91), .52, .52),
    "ombre": ((.55, .58, .64), (.40, .44, .52), (.05, .87, .91), .48, .0),
    "nuit": ((.30, .31, .36), (.20, .22, .30), (.02, .03, .07), .16, .16),
}
SOLEIL = unit(np.array((-.30, .78, .42)))


def png(chemin):
    import OpenImageIO as o
    b = o.ImageBuf(chemin).get_pixels(o.FLOAT)
    return b if b.shape[2] == 4 else np.concatenate([b[..., :3] if b.shape[2] >= 3 else np.repeat(b[..., :1], 3, 2), np.ones(b.shape[:2] + (1,))], 2)


def ecrire(chemin, a):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    h, w = a.shape[:2]
    bloc = lambda t, c: struct.pack(">I", len(c)) + t + c + struct.pack(">I", zlib.crc32(t + c))
    brut = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, -1)], 1).tobytes()
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + bloc(b"IDAT", zlib.compress(brut, 5)) + bloc(b"IEND", b""))


# ---------------------------------------------------------------- les volumes, ramenés à une boîte de 1
MAILLES = {}
for nom, (S, T, C, N) in formes.formes().items():
    mi, ma = S.min(0), S.max(0)
    MAILLES[nom] = ((S - (mi + ma) / 2) / np.maximum(ma - mi, 1e-4), T, C, N)


def pave(b=.07):
    """un bloc aux arêtes cassées (les membres de l'avatar)"""
    V = []
    for x in (-.5, .5):
        for y in (-.5, .5):
            for z in (-.5, .5):
                s = np.sign((x, y, z))
                for k in range(3):
                    q = np.array((x, y, z)) - s * b
                    q[k] = (x, y, z)[k]
                    V.append(q)
    V = np.array(V)
    # enveloppe convexe : les 6 faces, 12 arêtes, 8 coins
    F = []
    I = lambda x, y, z, k: (x * 4 + y * 2 + z) * 3 + k
    for k in range(3):
        u, v = (k + 1) % 3, (k + 2) % 3
        for s in (0, 1):
            q = []
            for a, c in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0, 0, 0]
                p[k], p[u], p[v] = s, a, c
                q.append(I(*p, k))
            F.append(q)
        for a in (0, 1):
            for c in (0, 1):
                p, q = [0, 0, 0], [0, 0, 0]
                p[u] = q[u] = a
                p[v] = q[v] = c
                q[k] = 1
                F.append([I(*p, u), I(*q, u), I(*q, v), I(*p, v)])
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                F.append([I(x, y, z, 0), I(x, y, z, 1), I(x, y, z, 2)])
    T = []
    for q in F:
        for i in range(1, len(q) - 1):
            t = (q[0], q[i], q[i + 1])
            n = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]])
            T.append(t if n @ V[t[0]] > 0 else t[::-1])
    T = np.array(T)
    return V, T, np.ones((len(T), 3, 3)), formes.normales(V, T, False)


MAILLES["bloc"] = pave()
S, T = formes.geode(5)
S = S / (np.abs(S) ** 5).sum(1, keepdims=True) ** .2
MAILLES["rond"] = (S / 2, T, np.ones((len(T), 3, 3)), formes.normales(S, T))
IM = {n[:-4]: png(os.path.join(MON, n)) for n in os.listdir(MON) if n.endswith(".png")}
VAP = os.path.normpath(os.path.join(MON, "..", "..", "..", "couteaux", "finishers", "lasttrain", "LT_Bouffee.png"))
IM["LT_Bouffee"] = png(VAP)


class Ecran:
    def __init__(self, oeil, vise, fov, w, h, decor):
        self.w, self.h, self.o, self.decor = w, h, oeil, DECORS[decor]
        z = unit(vise - oeil)
        x = unit(np.cross(z, (0, 1, 0)))
        self.R = np.stack([x, np.cross(x, z), z])
        self.f = h / 2 / math.tan(math.radians(fov / 2))
        yy, xx = np.mgrid[:h, :w]
        self.d = ((xx + .5 - w / 2) / self.f)[..., None] * self.R[0] - ((yy + .5 - h / 2) / self.f)[..., None] * self.R[1] + self.R[2]
        d = self.d[..., 1] / np.linalg.norm(self.d, axis=-1)
        self.c = lin(self.decor[2]) * (1 - .18 * np.clip(d, 0, 1))[..., None] * np.ones((h, w, 3))
        self.z = np.full((h, w), 1e9)
        self.lum = []

    def eclaire(self, N, P, brillant=0.0):
        """la lumière reçue (ambiance, soleil, petites lampes) par des points de normale N"""
        _, _, _, amb, sol = self.decor
        l = (amb * (.80 + .20 * N[..., 1:2])) * np.array((.94, .98, 1.06)) + sol * np.clip(N @ SOLEIL, 0, None)[..., None] * np.array((1.05, 1.0, .92))
        for p, c, portee, force in self.lum:
            v = p - P
            d = np.linalg.norm(v, axis=-1, keepdims=True)
            l = l + force * .9 * c * np.clip((N * v).sum(-1, keepdims=True) / np.maximum(d, .01) * .7 + .3, 0, None) * np.clip(1 - d / portee, 0, 1) ** 2
        if brillant and sol > 0:
            H = SOLEIL + (self.o - P) / np.maximum(np.linalg.norm(self.o - P, axis=-1, keepdims=True), .01)
            H = H / np.linalg.norm(H, axis=-1, keepdims=True)
            return l, brillant * sol * np.clip((N * H).sum(-1, keepdims=True), 0, 1) ** 40
        return l, 0

    def projeter(self, P):
        q = (P - self.o) @ self.R.T
        z = np.maximum(q[..., 2], 1e-3)
        return np.stack([self.w / 2 + q[..., 0] / z * self.f, self.h / 2 - q[..., 1] / z * self.f], -1), q[..., 2]

    def tri(self, s, zz, c, alpha=1.0, im=None, uv=None, em=0.0, ecrit=True, biais=0.0):
        """un triangle déjà projeté (s, zz) : couleur par coin en lumière, ou une image. em : LightEmission"""
        if zz.min() < .05:
            return
        x0, y0 = max(int(s[:, 0].min()), 0), max(int(s[:, 1].min()), 0)
        x1, y1 = min(int(s[:, 0].max()) + 2, self.w), min(int(s[:, 1].max()) + 2, self.h)
        if x0 >= x1 or y0 >= y1:
            return
        (ax, ay), (bx, by), (dx, dy) = s
        D = (bx - ax) * (dy - ay) - (by - ay) * (dx - ax)
        if abs(D) < 1e-9:
            return
        xx = np.arange(x0, x1) + .5
        yy = (np.arange(y0, y1) + .5)[:, None]
        u = ((xx - ax) * (dy - ay) - (yy - ay) * (dx - ax)) / D
        v = ((bx - ax) * (yy - ay) - (by - ay) * (xx - ax)) / D
        m = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        if not m.any():
            return
        iz = (1 - u - v) / zz[0] + u / zz[1] + v / zz[2]
        z = 1 / np.maximum(iz, 1e-9)
        Z, K = self.z[y0:y1, x0:x1], self.c[y0:y1, x0:x1]
        m &= (z - biais) < Z
        if not m.any():
            return
        zm = z[m]
        W = np.stack([(1 - u - v)[m] / zz[0], u[m] / zz[1], v[m] / zz[2]], -1) * zm[:, None]
        if im is not None:
            t = W @ uv
            h, w = im.shape[:2]
            fx, fy = np.clip(t[:, 0], 0, 1) * (w - 1), (1 - np.clip(t[:, 1], 0, 1)) * (h - 1)
            px = im[(fy + .5).astype(int), (fx + .5).astype(int)]
            A, c_ = px[:, 3:] * alpha, lin(px[:, :3]) * c
        else:
            A, c_ = alpha, W @ c
        K[m] = K[m] * (1 - A * (1 - em)) + c_ * A
        if ecrit:
            Z[m] = zm

    def maille(self, nom, cf, taille, couleur, tr, neon, brillant=0.0, L=None):
        V, T, C, N = MAILLES[nom]
        R, t = np.array(cf[3:]).reshape(3, 3), np.array(taille)
        P = (V * t) @ R.T + np.array(cf[:3])
        tt = P[T]
        n = np.cross(tt[:, 1] - tt[:, 0], tt[:, 2] - tt[:, 0])
        vu = ((self.o - tt[:, 0]) * n).sum(1) > 0
        if not vu.any():
            return
        T, tt = T[vu], tt[vu]
        N = N[vu] / np.maximum(t, 1e-4)
        N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9) @ R.T
        col = lin(couleur) * lin(C[vu])
        if neon:
            c = col * 3
        else:
            l, sp = self.eclaire(N, tt, brillant)
            c = col * l + sp
        s, z = self.projeter(P)
        for k in range(len(T)):
            a = (s[T[k]], z[T[k]], c[k])
            if L is None:
                self.tri(*a)
            else:
                L.append((a[1].mean(), "t", a, 1 - tr))

    def sol(self, y, boite, ombre):
        """un plan horizontal, quadrillé, avec l'ombre du corps"""
        k = (y - self.o[1]) / np.where(np.abs(self.d[..., 1]) < 1e-6, 1e-6, self.d[..., 1])
        p = self.o + self.d * k[..., None]
        m = (k > 0) & (k < self.z) & (p[..., 0] > boite["min"][0]) & (p[..., 0] < boite["max"][0]) & (p[..., 2] > boite["min"][2]) & (p[..., 2] < boite["max"][2])
        e = .03 + k * .0016
        g = (np.abs((p[..., 0] + 1) % 4 - 1) < e) | (np.abs((p[..., 2] + 1) % 4 - 1) < e)
        c = lin(self.decor[0])
        _, _, _, amb, so = self.decor
        n = 1 if y < self.o[1] else -1
        l = amb * (1 if n > 0 else .62) + (so * SOLEIL[1] if n > 0 else 0)
        col = np.where(g[..., None], c * np.array((.55, .66, .93)), c)
        r = np.ones(k.shape) * l
        if n > 0 and so > 0:
            r = np.where(ombre, amb * .95, r)
        L = col * r[..., None]
        for q, cl, portee, force in self.lum:
            d = np.linalg.norm(p - q, axis=-1)
            L = L + (col * cl) * (force * .6 * np.clip(1 - d / portee, 0, 1) ** 2)[..., None]
        self.c[m], self.z[m] = L[m], k[m]


def regard(D, im, vue, oeil):
    """où regarde celui qui regarde"""
    c0 = np.array(D["centre"])
    if vue == "suivi" and im.get("sujet"):
        s = np.array(im["sujet"])
        v, r = unit(c0 + (0, .4, 0) - oeil), unit(s - oeil)
        u = im["t"]
        k = .72 * (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (u - D.get("leve", 9)) / .5)))
        a = .30 * (lambda x: x * x * (3 - 2 * x))(min(1, max(0, u / .6))) if D.get("special") else 0
        return oeil + unit(v * (1 - max(k, a)) + r * max(k, a)), 80
    if vue == "cote":
        return c0 + (0, 2.2 if D.get("special") else .6, 0), 58
    return c0 + (0, .4, 0), 80


def rendre(D, im, vue, w, decor="clair", ss=2, cadre=None):
    oeil = np.array(D["camera"], float)
    vise, fov = regard(D, im, vue, oeil)
    if vue == "loin":                                               # le centre d'un écran 1080p, à sa vraie taille
        fov = 2 * math.degrees(math.atan(math.tan(math.radians(40)) * (w * 9 / 16) / 1080))
    h = w * 9 // 16 * ss
    if cadre:                                                       # un zoom : centre et part de l'écran
        fov = 2 * math.degrees(math.atan(math.tan(math.radians(fov / 2)) * cadre[2]))
        vise = oeil + unit(unit(vise - oeil) + np.array((0, cadre[1], 0)) + unit(np.cross(vise - oeil, (0, 1, 0))) * cadre[0])
    E = Ecran(oeil, vise, fov, w * ss, h, decor)
    if im.get("lum") and im["lum"]["force"] > .01:
        q = im["lum"]
        E.lum.append((np.array(q["p"]), lin(q["c"]), q["portee"], q["force"]))
    # l'ombre du corps au sol (les effets n'en font pas, comme dans le jeu)
    ysol = D["sol"]
    O = Ecran(oeil, vise, fov, w * ss, h, decor)
    O.c[:] = 0
    if E.decor[4] > 0:
        for p in im["pieces"]:
            if p["corps"] and p["tr"] < .5:
                V, T, _, _ = MAILLES["bloc"]
                P = (V * np.array(p["taille"])) @ np.array(p["cf"][3:]).reshape(3, 3).T + np.array(p["cf"][:3])
                P = P - SOLEIL * ((P[:, 1:2] - ysol - .004) / SOLEIL[1])
                s, z = O.projeter(P)
                for k in T[:12]:
                    O.tri(s[k], z[k], np.ones((3, 3)), ecrit=False)
    ombre = O.c[..., 0] > .5
    for b in D["boites"]:
        mi, ma = np.array(b["min"]), np.array(b["max"])
        if b["nom"] in ("sol", "plancher", "sol du bas"):
            E.sol(ma[1], b, ombre if b["nom"] != "sol du bas" else ombre & False)
        elif b["nom"] == "plafond":
            E.sol(mi[1], b, ombre & False)
    murs = [b for b in D["boites"] if b["nom"] not in ("sol", "plancher", "sol du bas", "plafond")]
    if not murs and not any(b["nom"] == "plafond" for b in D["boites"]):
        murs = [{"min": (-80, 0, -36), "max": (80, 12, -34), "nom": "m"}, {"min": (-46, 0, -80), "max": (-44, 12, 80), "nom": "m"}]
    fantomes = []
    for b in murs:
        mi, ma = np.array(b["min"], float), np.array(b["max"], float)
        V = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)]) * (ma - mi) + mi
        devant = vue == "cote" and b["nom"] != "m" and "fond" not in b["nom"]
        for k in range(3):
            for s in (0, 1):
                n = np.zeros(3)
                n[k] = s * 2 - 1
                q = [i for i in range(8) if ((i >> (2 - k)) & 1) == s]
                P = V[[q[0], q[1], q[3], q[2]]]
                if (oeil - P[0]) @ n <= 0:
                    continue
                l, _ = E.eclaire(n[None], P[:1])
                c = lin(E.decor[1]) * l[0]
                # (coupé en carreaux : le plan proche ne mange pas tout le mur, et on voit des lignes)
                nx, ny = max(1, int(np.linalg.norm(P[1] - P[0]) / 4)), max(1, int(np.linalg.norm(P[3] - P[0]) / 4))
                nx, ny = min(nx, 40), min(ny, 40)
                for i in range(nx):
                    for j in range(ny):
                        f = lambda a, b_: P[0] + (P[1] - P[0]) * a / nx + (P[3] - P[0]) * b_ / ny
                        Q = np.array([f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)])
                        t = .965 if (i + j) % 2 else 1
                        sx, zx = E.projeter(Q)
                        for tr_ in ((0, 1, 2), (0, 2, 3)):
                            a = (sx[list(tr_)], zx[list(tr_)], np.ones((3, 3)) * c * t)
                            if devant:
                                fantomes.append((a[1].mean() + 50, "t", a, .16))
                            else:
                                E.tri(*a)
    L = list(fantomes)
    for p in im.get("adversaire") or []:
        E.maille("bloc", p["cf"], p["taille"], p["c"], 0, False)
    for p in im["pieces"]:
        nom = p["nom"] if p["nom"] in MAILLES and not p["corps"] else "rond" if p["nom"] in ("Head", "Handle") else "bloc"
        neon = p["neon"]
        br = {"Ocean": .55, "Anneau_Or": .8}.get(nom, 0)
        E.maille(nom, p["cf"], p["taille"], p["c"], p["tr"], neon, br, L if p["tr"] > .004 else None)
        if p["nom"] == "Head" and p.get("visage") is not None and p["visage"] < .98:
            t, r = np.array(p["taille"]), np.array(p["cf"][3:]).reshape(3, 3)
            if (oeil - np.array(p["cf"][:3])) @ -r[:, 2] > 0:
                for a, b, sx, sy in ((-.19, .09, .050, .105), (.19, .09, .050, .105), (-.10, -.22, .06, .028), (.0, -.245, .07, .028), (.10, -.22, .06, .028)):
                    c0 = np.array(p["cf"][:3]) + r @ (np.array((a, b, -.505)) * t)
                    X, Y = r[:, 0] * sx * t[0], r[:, 1] * sy * t[1]
                    s, z = E.projeter(np.array((c0 - X - Y, c0 + X - Y, c0 + X + Y, c0 - X + Y)))
                    for k in ((0, 1, 2), (0, 2, 3)):
                        L.append((z.mean() - .3, "t", (s[list(k)], z[list(k)], np.zeros((3, 3)) + .012), 1 - p["visage"]))
    U4 = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)

    def carre(P, uv, c, a, nomIm, em, li, z0=0.0, dist=None):
        s, z = E.projeter(P)
        amb = E.decor[3] + E.decor[4] * .55
        c = lin(c) * ((1 - li) + li * min(amb, 1.2))
        L.append(((z.mean() if dist is None else dist) - z0, "i", (s, z, c), a, IM[nomIm], uv, em, z0))
    for q in im.get("images", []):
        c, r = np.array(q["cf"][:3]), np.array(q["cf"][3:]).reshape(3, 3)
        t = np.array(q["taille"]) / 2
        carre(np.array([c + r[:, 0] * t[0] - r[:, 1] * t[1], c - r[:, 0] * t[0] - r[:, 1] * t[1], c - r[:, 0] * t[0] + r[:, 1] * t[1], c + r[:, 0] * t[0] + r[:, 1] * t[1]]), U4, q["c"], 1 - q["tr"], q["im"], 0, 1)
    for q in im.get("rayons", []):                                  # les Beam tournés vers la caméra
        a, b = np.array(q["a"]), np.array(q["b"])
        x = np.cross(b - a, oeil - (a + b) / 2)
        if np.linalg.norm(x) < 1e-6:
            continue
        x = unit(x)
        za = unit(oeil - a) * 0
        P = np.array([a + x * q["la"] / 2, a - x * q["la"] / 2, b - x * q["lb"] / 2, b + x * q["lb"] / 2]) + za
        carre(P, np.array([(0, 0), (0, 1), (1, 1), (1, 0)], float), q["c"], 1 - q["tr"], q["im"], q["em"], q["li"], q.get("z", 0))
    for h_ in im.get("traines", []):
        for p, q in zip(h_, h_[1:]):
            a, b = np.array(p["p"]), np.array(q["p"])
            x = np.cross(b - a, oeil - a)
            if np.linalg.norm(x) < 1e-6:
                continue
            x = unit(x)
            P = np.array([a + x * p["l"] / 2, a - x * p["l"] / 2, b - x * q["l"] / 2, b + x * q["l"] / 2])
            s, z = E.projeter(P)
            for k in ((0, 1, 2), (0, 2, 3)):
                L.append((z.mean(), "e", (s[list(k)], z[list(k)], np.ones((3, 3)) * lin(q["c"])), 1 - (p["tr"] + q["tr"]) / 2, q.get("em", 0)))
    for q in im["particules"]:
        if q["tr"] > .99 or q["s"] < .01:
            continue
        c = np.array(q["p"])
        z = unit(oeil - c)
        x = unit(np.cross((0, 1, 0), z))
        y = np.cross(z, x)
        if q.get("v"):                                              # (VelocityParallel : le haut de l'image suit la vitesse)
            y = np.array(q["v"]) - z * (np.array(q["v"]) @ z)
            if np.linalg.norm(y) < 1e-4:
                continue
            y = unit(y)
            x = np.cross(y, z)
        else:
            a = math.radians(q["rot"])
            x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        c = c + z * q["z"]
        k = q["s"] / 2
        carre(np.array([c - x * k - y * k, c + x * k - y * k, c + x * k + y * k, c - x * k + y * k]), U4, q["c"], 1 - q["tr"], q["im"], q["em"], q["li"], 0)
    for q in sorted(L, key=lambda x: -x[0]):
        if q[1] == "t":
            E.tri(*q[2], alpha=q[3], ecrit=False)
        elif q[1] == "e":
            E.tri(*q[2], alpha=q[3], em=q[4], ecrit=False)
        else:
            s, z, c = q[2]
            for k in ((0, 1, 2), (0, 2, 3)):
                E.tri(s[list(k)], z[list(k)], c, q[3], q[4], q[5][list(k)], q[6], False, q[7])
    c = E.c
    vif = np.minimum(c, 3) * np.clip((c.max(-1, keepdims=True) - 1) / .35, 0, 1)
    c = np.minimum(c, 1) + .50 * flou(vif, .0046 * w * ss) + .15 * flou(vif, .016 * w * ss)
    c = np.clip(c, 0, 1)
    c = c.reshape(h // ss, ss, w, ss, 3).mean((1, 3))
    return srgb(c)


def flou(im, s):
    """trois moyennes glissantes : presque une gaussienne"""
    r = max(1, int(s * .95))
    for ax in (0, 1):
        for _ in range(3):
            z = np.cumsum(np.pad(im, [(r + 1, r) if i == ax else (0, 0) for i in range(3)]), ax)
            n = im.shape[ax]
            im = (np.take(z, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(z, np.arange(n), ax)) / (2 * r + 1)
    return im


POLICE = {"0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111", "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001010010010", "8": "111101111101111",
          "9": "111101111001111", ",": "000000000010100", "s": "000011110011110", " ": "0" * 15}


def heure(a, t):
    texte, k = ("%.2f s" % t).replace(".", ","), max(2, a.shape[0] // 130)
    a[:k * 7, :k * (4 * len(texte) + 1)] *= .35
    for n, c in enumerate(texte):
        for j, b in enumerate(POLICE[c]):
            if b == "1":
                y, x = k * (1 + j // 3), k * (1 + 4 * n + j % 3)
                a[y:y + k, x:x + k] = 1
    return a


def planche(R, col):
    h, l = max(c.shape[0] for c in R), max(c.shape[1] for c in R)
    n = (len(R) + col - 1) // col
    P = np.zeros((n * (h + 4) - 4, col * (l + 4) - 4, 3)) + .06
    for i, c in enumerate(R):
        P[i // col * (h + 4):i // col * (h + 4) + c.shape[0], i % col * (l + 4):i % col * (l + 4) + c.shape[1]] = c
    return P


def une(a):
    chemin, t, vue, w, decor, cadre = a
    global _D
    if "_D" not in globals() or _D[0] != chemin:
        _D = (chemin, json.load(open(chemin, encoding="utf-8")))
    D = _D[1]
    im = min(D["images"], key=lambda i: abs(i["t"] - t))
    return heure(rendre(D, im, vue, w, decor, 2, cadre), im["t"])


def serie(travaux, n=6):
    """plusieurs images à la fois"""
    import multiprocessing as mp
    with mp.Pool(min(n, len(travaux))) as P:
        return P.map(une, travaux, 1)


if __name__ == "__main__":
    a = sys.argv[1:]
    D = json.load(open(a[0], encoding="utf-8"))
    T = [i["t"] for i in D["images"]] if a[3] == "tout" else [float(x) for x in a[3].split(",")]
    w = int(a[4]) if len(a) > 4 else 640
    cadre = [float(x) for x in a[6].split(",")] if len(a) > 6 and a[6] != "-" else None
    decor = a[7] if len(a) > 7 else "clair"
    R = serie([(a[0], t, a[2], w, decor, cadre) for t in T])
    if os.path.isdir(a[1]):
        for i, c in enumerate(R):
            ecrire(os.path.join(a[1], "%04d.png" % i), c)
    else:
        ecrire(a[1], planche(R, int(a[5]) if len(a) > 5 else 3))
    print("FINI", a[1], len(R), "images")
