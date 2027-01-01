# -*- coding: utf-8 -*-
"""APERÇU RAPIDE sans Blender (le modèle en semis de points, couleurs unies, bras = un bloc) : pour travailler le geste sans attendre un tour de rendu.
   python -I apercu.py <dossier de sortie> nom [nom...] [de=0 a=9 pas=0.1 | t=0.5,0.7] [cadre=x0,y0,x1,y1] [ech=2] [col=6] [serie=n] [fond=sombre]"""
import math, os, pickle, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
from calques import RAC, TEX, composer, ecrit, fond, mosaique
from maths import outil, S
from scenes import SCENES, jouer
def lire_png(c):
    b = open(c, "rb").read(); i, d = 8, b""
    while i < len(b):
        n = struct.unpack(">I", b[i:i + 4])[0]; k = b[i + 4:i + 8]; x = b[i + 8:i + 8 + n]; i += 12 + n
        if k == b"IHDR": w, h, pb, ct, _, _, il = struct.unpack(">IIBBBBB", x); assert pb == 8 and il == 0 and ct in (2, 6), c
        elif k == b"IDAT": d += x
    q = 4 if ct == 6 else 3; r = np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, w * q + 1); f, r = r[:, 0], r[:, 1:].reshape(h, w, q).astype(np.int32); o = np.zeros((h + 1, w + 1, q), np.int32)
    for y in range(h):
        if f[y] == 0: o[y + 1, 1:] = r[y]
        elif f[y] == 2: o[y + 1, 1:] = (r[y] + o[y, 1:]) & 255
        elif f[y] == 1: o[y + 1, 1:] = np.cumsum(r[y], 0) & 255
        else:
            for x in range(w):
                a, b_, c_ = o[y + 1, x], o[y, x + 1], o[y, x]
                if f[y] == 3: p = (a + b_) >> 1
                else: e = a + b_ - c_; pa, pb_, pc = abs(e - a), abs(e - b_), abs(e - c_); p = np.where((pa <= pb_) & (pa <= pc), a, np.where(pb_ <= pc, b_, c_))
                o[y + 1, x + 1] = (r[y, x] + p) & 255
    o = o[1:, 1:].astype(np.float32) / 255; return o if q == 4 else np.dstack([o, np.ones((h, w), np.float32)])
def ecrire_png(a, c):
    a = (np.clip(a[..., :3], 0, 1) * 255 + .5).astype(np.uint8); h, w = a.shape[:2]; r = np.zeros((h, w * 3 + 1), np.uint8); r[:, 1:] = a.reshape(h, -1); k = lambda n, x: struct.pack(">I", len(x)) + n + x + struct.pack(">I", zlib.crc32(n + x))
    open(c, "wb").write(b"\x89PNG\r\n\x1a\n" + k(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + k(b"IDAT", zlib.compress(r.tobytes(), 6)) + k(b"IEND", b"")); print("IMAGE", c, flush=True)
IMG = {}
def texture(t):
    k = t.split("//")[-1]
    if k not in IMG: IMG[k] = lire_png(os.path.join(RAC, TEX[k]))
    return IMG[k]
COUL = np.array([(72, 82, 102), (216, 160, 70), (142, 22, 12), (186, 192, 201), (214, 219, 227), (88, 48, 30), (30, 28, 30), (38, 34, 36), (204, 70, 16), (150, 120, 96)]) / 255.
SEMIS = {}
def semer(n_total=520000):
    G = pickle.load(open(os.path.join(RAC, "blender", "bundles", "lasttrain", "sheriff", "_cache", "geometrie.pkl"), "rb"))[2]; A = np.random.default_rng(1); tri = {}
    for n, g in G.items():
        v = outil(np.array([list(p) for p in g["pos"]]) / 1000); T, M = [], []
        for f, m in zip(g["faces"], g["mat"]):
            for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1])); M.append(m)
        T = v[np.array(T)]; c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(c, axis=1) / 2; tri[n] = (T, c / (2 * a[:, None] + 1e-12), a, np.array(M))
    tot = sum(t[2].sum() for t in tri.values())
    for n, (T, N, a, M) in tri.items():
        k = A.choice(len(a), max(200, int(n_total * a.sum() / tot)), p=a / a.sum()); u, w = A.random((2, len(k))); f = u + w > 1; u[f], w[f] = 1 - u[f], 1 - w[f]
        P = T[k, 0] + (T[k, 1] - T[k, 0]) * u[:, None] + (T[k, 2] - T[k, 0]) * w[:, None]; SEMIS[n] = (P, N[k], COUL[M[k]], n.startswith("Lueur_Foyer"))
    P = A.random((260000, 3)) - .5; i = np.arange(len(P)); f = A.integers(0, 4, len(P)); P[i, f // 2] = np.where(f % 2, .5, -.5); N = np.zeros_like(P); N[i, f // 2] = np.sign(P[i, f // 2])
    SEMIS["BRAS"] = (P * (.96 * .6, .93 * .6, 4.8) + (0, 0, 2.4), N, np.tile((.72, .52, .40), (len(P), 1)), False)
LUM = np.array((.45, .80, .40)); LUM = LUM / np.linalg.norm(LUM)
def image(im, c, ech, sombre=False):
    if not SEMIS: semer()
    x0, y0, x1, y1 = c; h, w = (y1 - y0) // ech, (x1 - x0) // ech; foc = 540 / math.tan(math.radians(im["fov"] / 2)) / ech; Ps, Cs, rail = [], [], []
    Q = [(n, q) for n, q in im["pieces"].items()] + [("BRAS", im["bras"])]
    for n, q in Q:
        if n[0] == "+":
            M = np.array(q[0]).reshape(3, 4); g = np.stack(np.meshgrid(*[np.linspace(-.5, .5, max(2, int(s * foc / 2.2 * 2.5))) if s > .05 else np.array([-.5, .5]) for s in q[1:4]]), -1).reshape(-1, 3) * q[1:4]
            Ps.append(g @ M[:, :3].T + M[:, 3]); Cs.append(np.tile((*q[4:7], 1 - q[7]), (len(g), 1))); continue
        if n.startswith("Barillet_Cartouche") and im["cart"][int(n[-1]) - 1] > .5: continue
        M = np.array(q).reshape(3, 4); P, N, C, feu = SEMIS[n]; N = N @ M[:, :3].T; P = P @ M[:, :3].T + M[:, 3]
        face = (N * P).sum(1) < .02; P, N, C = P[face], N[face], C[face]
        if feu: C = np.tile(im["foyer"], (len(P), 1))
        else:
            k = (.25 if sombre else .46) + (.35 if sombre else .62) * np.clip(N @ LUM, 0, 1) + .12 * np.clip(N[:, 1], -1, 1); v = -P / np.linalg.norm(P, axis=1)[:, None]; H = v + LUM; H /= np.linalg.norm(H, axis=1)[:, None]; C = C * k[:, None] + .28 * np.clip((N * H).sum(1), 0, 1)[:, None] ** 24
        Ps.append(P); Cs.append(np.c_[C, np.ones(len(P))])
    P, C = np.concatenate(Ps), np.concatenate(Cs); ok = P[:, 2] < -.15; P, C = P[ok], C[ok]; X = ((960 - x0) / ech + P[:, 0] / -P[:, 2] * foc).astype(int); Y = ((540 - y0) / ech - P[:, 1] / -P[:, 2] * foc).astype(int)
    ok = (X >= 0) & (X < w) & (Y >= 0) & (Y < h); P, C, X, Y = P[ok], C[ok], X[ok], Y[ok]; o = np.argsort(P[:, 2], kind="stable"); R = np.zeros((h, w, 4), np.float32); solide = C[o, 3] > .999
    R[Y[o][solide], X[o][solide]] = C[o][solide]; Zb = np.full((h, w), -1e9); Zb[Y[o][solide], X[o][solide]] = P[o, 2][solide]; m = R[..., 3].copy()
    t = o[~solide]
    if len(t):                                          # les rails : derrière l'arme, mélangés au fond
        t = t[P[t, 2] > Zb[Y[t], X[t]] - 1e-3]; L = np.zeros((h, w, 4), np.float32); L[Y[t], X[t]] = C[t]; a = L[..., 3:4]; R[..., :3] = (R[..., :3] * R[..., 3:] * (1 - a) + L[..., :3] * a) / np.maximum(1e-6, a + R[..., 3:] * (1 - a)); R[..., 3:] = a + R[..., 3:] * (1 - a)
    return composer(fond(c, sombre, ech), R[..., :3], R[..., 3], m, im, c, texture, sombre, ech)
if __name__ == "__main__":
    dos = sys.argv[1]; opt = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a); noms = [a for a in sys.argv[2:] if "=" not in a]; ech = int(opt.get("ech", 2)); os.makedirs(dos, exist_ok=True)
    for nom in noms:
        o, ev, duree, cadre, ts = SCENES[nom]; o = dict(o)
        if "serie" in opt: o["serie"] = int(opt["serie"])
        im = jouer(scene=(o, ev, max(duree, float(opt.get("a", 0))), cadre, ts)); c = tuple(int(x) for x in opt["cadre"].split(",")) if "cadre" in opt else cadre
        if "t" in opt: ts = [float(x) for x in opt["t"].split(",")]
        elif "pas" in opt: ts = np.arange(float(opt.get("de", 0)), float(opt.get("a", duree)) + 1e-6, float(opt["pas"]))
        L = []
        for t in ts: i = min(im, key=lambda i: abs(i["t"] - t)); F = image(i, c, ech, opt.get("fond") == "sombre"); ecrit(F, 6, 6, "%.2f" % i["t"]); L.append(F)
        ecrire_png(mosaique(L, int(opt.get("col", 6))), os.path.join(dos, nom + opt.get("suf", "") + ".png"))
