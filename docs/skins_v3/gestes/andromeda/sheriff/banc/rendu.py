# -*- coding: utf-8 -*-
"""Le modèle ANDROMEDA vu par la caméra du jeu, SANS Blender : vrai maillage, vraies cartes (couleur, métal, rugosité, émissif), tampon de profondeur,
contour noir du jeu, pièces ajoutées par le module, particules. Lit blender/skins_v3/andromeda/sheriff (rien n'y est écrit).
L'éclairage est une approximation de celui de Roblox (soleil + ciel + reflet du ciel) ; les formes, les places et les tailles sont exactes."""
import math, os, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import OpenImageIO as oiio
import maillage
from maths import outil, S
ICI = os.path.dirname(os.path.abspath(__file__)); RAC = os.path.normpath(os.path.join(ICI, *[".."] * 6))
MOD = os.path.join(RAC, "blender", "skins_v3", "andromeda", "sheriff")
def lire8(c, n=3):
    b = oiio.ImageBuf(c); a = b.get_pixels(oiio.UINT8); return a[..., :n] if a.shape[2] >= n else np.repeat(a[..., :1], n, 2)
def ecrire(a, c):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); o = oiio.ImageOutput.create(c); o.open(c, oiio.ImageSpec(a.shape[1], a.shape[0], 3, "uint8")); o.write_image(a); o.close(); print("IMAGE", c, a.shape[1], "x", a.shape[0], flush=True)
lin = np.array([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in np.arange(256) / 255.], np.float32)
def sr(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
class Modele:
    def __init__(s):
        G = maillage.charger(True); s.noms = list(G); P = np.concatenate([G[n][0] for n in s.noms]); N = np.concatenate([G[n][1] for n in s.noms]); s.UV = np.concatenate([G[n][2] for n in s.noms]).astype(np.float32)
        s.P = outil(P.reshape(-1, 3) / 1000).reshape(-1, 3, 3).astype(np.float32); s.N = np.stack([-N[..., 0], N[..., 2], N[..., 1]], -1).astype(np.float32); s.Q = np.repeat(np.arange(len(G)), [len(G[n][0]) for n in s.noms])
        s.UNI = None
        if not os.path.exists(os.path.join(MOD, "Andromeda_Couleur.png")):                       # (pas encore peint : une teinte par matière, rangée dans un damier de 10 cases)
            tt = ((34, 35, 38), (74, 66, 158), (196, 200, 208), (150, 155, 164), (214, 218, 226), (190, 40, 36), (20, 20, 22), (176, 140, 80), (110, 110, 116), (30, 31, 34)); me = (0, .35, 1, 1, 1, 0, 0, 1, .8, 0); ru = (.55, .3, .3, .35, .2, .4, .9, .35, .5, .35)
            mt = np.concatenate([G[n][3] for n in s.noms]); s.UV = np.repeat(np.stack([(mt + .5) / 10, np.full(len(mt), .5)], 1)[:, None], 3, 1).astype(np.float32); i = np.minimum(np.arange(2048) * 10 // 2048, 9); z = lambda a: np.repeat(a[i][None], 2048, 0)
            s.T, s.M, s.R, s.E = z(np.array(tt, np.uint8)), z((np.array(me) * 255).astype(np.uint8)), z((np.array(ru) * 255).astype(np.uint8)), z(np.array([0, 90] + [0] * 8, np.uint8)); s.tri = {n: np.nonzero(s.Q == i)[0] for i, n in enumerate(s.noms)}; return
        s.T = lire8(os.path.join(MOD, "Andromeda_Couleur.png")); s.M = lire8(os.path.join(MOD, "Andromeda_Metal.png"), 1)[..., 0]; s.R = lire8(os.path.join(MOD, "Andromeda_Rugosite.png"), 1)[..., 0]
        s.E = lire8(os.path.join(MOD, "Andromeda_Emissif_Gris.png"), 1)[..., 0]
        s.tri = {n: np.nonzero(s.Q == i)[0] for i, n in enumerate(s.noms)}
MODELE = None
def modele():
    global MODELE
    if MODELE is None: MODELE = Modele()
    return MODELE
def boite():
    v = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([[v[f[0]], v[f[i]], v[f[i + 1]]] for f in F for i in (1, 2)])
def boule(n=10):
    a = lambda i, j: np.array([math.sin(math.pi * i / n) * math.cos(2 * math.pi * j / (2 * n)), math.cos(math.pi * i / n), math.sin(math.pi * i / n) * math.sin(2 * math.pi * j / (2 * n))]) / 2; T = []
    for i in range(n):
        for j in range(2 * n):
            q = [a(i, j), a(i + 1, j), a(i + 1, j + 1), a(i, j + 1)]
            if i < n - 1: T.append([q[0], q[2], q[1]])
            if i > 0: T.append([q[0], q[3], q[2]])
    return np.array(T)
def cylindre(n=18):
    c = lambda x, j: np.array([x, math.cos(2 * math.pi * j / n) / 2, math.sin(2 * math.pi * j / n) / 2]); T = []
    for j in range(n):
        for x in (-.5, .5): T.append([np.array([x, 0, 0]), c(x, j), c(x, j + 1)])
        T += [[c(-.5, j), c(.5, j), c(.5, j + 1)], [c(-.5, j), c(.5, j + 1), c(-.5, j + 1)]]
    return np.array(T)
BOITE, BOULE, CYLINDRE = boite(), boule(), cylindre()
def bras_():
    a, b, L = .288, .279, 4.8; Z = np.linspace(0, L, 41); q = [(-a, -b), (a, -b), (a, b), (-a, b)]; T, N = [], []
    for i in range(4):
        (x0, y0), (x1, y1) = q[i], q[(i + 1) % 4]; n = ((y1 - y0), -(x1 - x0), 0); n = np.array(n) / np.linalg.norm(n)
        for z0, z1 in zip(Z, Z[1:]): T += [[(x0, y0, z0), (x1, y1, z0), (x1, y1, z1)], [(x0, y0, z0), (x1, y1, z1), (x0, y0, z1)]]; N += [n, n]
    for z in (0,): T += [[(*q[0], z), (*q[1], z), (*q[2], z)], [(*q[0], z), (*q[2], z), (*q[3], z)]]; N += [(0, 0, -1)] * 2
    return np.array(T, float), np.array(N, float)
BRAS = bras_()
LUM = np.array((-.40, .82, .42)); LUM = (LUM / np.linalg.norm(LUM)).astype(np.float32)
AMBIANCES = {"jour": dict(soleil=2.6, ciel=(.50, .60, .78), sol=(.34, .31, .27), fond=((.55, .68, .84), (.72, .68, .60))), "ombre": dict(soleil=0., ciel=(.40, .47, .60), sol=(.20, .20, .21), fond=((.42, .47, .55), (.42, .40, .38))),
             "nuit": dict(soleil=.25, ciel=(.10, .12, .20), sol=(.06, .06, .08), fond=((.07, .08, .14), (.12, .12, .15)))}
def image(im, c, ech=2, amb="jour", bras=True):
    """im : une image de scenes.py ; c : cadre (x0, y0, x1, y1) du 1080p ; ech : 2 = réduit de moitié, 1 = vrais pixels, .5 = agrandi 2 fois"""
    m = modele(); A = AMBIANCES[amb]; ss = 2 if ech <= 1 else 1; r = 2 if ech >= 2 else 1     # (toujours quatre échantillons par pixel rendu)
    k = (2 / ech) if ech >= 2 else ss / ech                                                     # pixels calculés par pixel du 1080p
    k = 1. if ech == 2 else ss / ech if ech < 2 else 2. / ech
    red = int(round(ech * k)); x0, y0, x1, y1 = c; W, H = int((x1 - x0) * k), int((y1 - y0) * k); foc = 540 / math.tan(math.radians(im["fov"] / 2)) * k; cx, cy = (960 - x0) * k, (540 - y0) * k
    Ps, Ns, UVs, Ks, L = [], [], [], [], []                                                      # L : par pièce : (force émissive, teinte, néon)
    def met(P, N, UV, M, f):
        Ps.append(P @ M[:, :3].T + M[:, 3]); Ns.append(N @ M[:, :3].T if N is not None else np.zeros_like(P)); UVs.append(UV if UV is not None else np.zeros(P.shape[:2] + (2,))); Ks.append(np.full(len(P), len(L))); L.append(f)
    for n, q in im["pieces"].items():
        if n[0] == "+":
            M = np.array(q["cf"], float).reshape(3, 4); T = (BOULE if "Ball" in q["forme"] else CYLINDRE if "Cyl" in q["forme"] else BOITE) * np.array(q["t"]); met(T, None, None, M, (0, (1, 1, 1), tuple(q["c"]) + (1 - q["tr"],))); continue
        if im["sa"].get(n, [1, 1, 1, 1, 0])[4] > .5: continue
        t = m.tri[n]; f = im["sa"].get(n, (0, 1, 1, 1, 0)); met(m.P[t], m.N[t], m.UV[t], np.array(q, float).reshape(3, 4), (f[0], f[1:4], None))
    if bras:
        M = np.array(im["bras"], float).reshape(3, 4); T, N = BRAS
        met(T, np.repeat(N[:, None], 3, 1), None, M, "peau")
    P, N, UV, K = np.concatenate(Ps), np.concatenate(Ns), np.concatenate(UVs), np.concatenate(Ks)
    ok = (P[..., 2] < -.12).all(1); P, N, UV, K = P[ok], N[ok], UV[ok], K[ok]
    iz = 1 / -P[..., 2]; X = cx + P[..., 0] * iz * foc; Y = cy - P[..., 1] * iz * foc
    a = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0])
    bx0, bx1 = np.clip(np.ceil(X.min(1) - .5), 0, W).astype(int), np.clip(np.floor(X.max(1) - .5) + 1, 0, W).astype(int); by0, by1 = np.clip(np.ceil(Y.min(1) - .5), 0, H).astype(int), np.clip(np.floor(Y.max(1) - .5) + 1, 0, H).astype(int)
    w, h = np.maximum(bx1 - bx0, 0), np.maximum(by1 - by0, 0); n = w * h; t = np.nonzero((n > 0) & (np.abs(a) > 1e-9))[0]; Zb = np.zeros(W * H, np.float32); G = np.full(W * H, -1, np.int64); B = np.zeros((W * H, 3), np.float32)
    lots, s0, tot = [], 0, 0
    for i, v in enumerate(n[t]):                                                                # par lots de 1,5 million (mémoire)
        tot += v
        if tot > 1500000: lots.append(t[s0:i + 1]); s0, tot = i + 1, 0
    lots.append(t[s0:])
    for t in lots:
        if not len(t): continue
        q = np.repeat(t, n[t]); loc = np.arange(len(q)) - np.repeat(np.cumsum(n[t]) - n[t], n[t]); px, py = bx0[q] + loc % w[q], by0[q] + loc // w[q]; x, y = px + .5, py + .5
        b1 = ((x - X[q, 0]) * (Y[q, 2] - Y[q, 0]) - (X[q, 2] - X[q, 0]) * (y - Y[q, 0])) / a[q]; b2 = ((X[q, 1] - X[q, 0]) * (y - Y[q, 0]) - (x - X[q, 0]) * (Y[q, 1] - Y[q, 0])) / a[q]; b0 = 1 - b1 - b2
        d = (b0 >= -1e-5) & (b1 >= -1e-5) & (b2 >= -1e-5); q, f, b0, b1, b2 = q[d], (py * W + px)[d], b0[d], b1[d], b2[d]; z = b0 * iz[q, 0] + b1 * iz[q, 1] + b2 * iz[q, 2]
        o = np.argsort(z); q, f, z = q[o], f[o], z[o].astype(np.float32); b = np.stack([b0[o] * iz[q, 0], b1[o] * iz[q, 1], b2[o] * iz[q, 2]], 1) / z[:, None]
        av = z > Zb[f]; q, f, z, b = q[av], f[av], z[av], b[av]; Zb[f] = z; G[f] = q; B[f] = b
    v = np.nonzero(G >= 0)[0]; q, b = G[v], B[v][..., None]; p = (P[q] * b).sum(1); nn = (N[q] * b).sum(1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; uv = (UV[q] * b).sum(1); kk = K[q]
    face = -p / np.linalg.norm(p, axis=1)[:, None]; tx = np.clip((uv[:, 0] * 2048).astype(int), 0, 2047); ty = np.clip(((1 - uv[:, 1]) * 2048).astype(int), 0, 2047)
    alb = lin[m.T[ty, tx]]; me = m.M[ty, tx] / 255.; ru = m.R[ty, tx] / 255.; em = m.E[ty, tx] / 255.
    peau = np.array([f == "peau" for f in L]); force = np.array([0 if f == "peau" else f[0] for f in L]); teinte = np.array([(1, 1, 1) if f == "peau" else f[1] for f in L]); neon = np.array([(0, 0, 0, 0) if f == "peau" or not f[2] else f[2] for f in L], float)
    alb = np.where(peau[kk][:, None], (.48, .25, .14), alb * teinte[kk]); me = np.where(peau[kk], 0, me); ru = np.where(peau[kk], .8, ru)
    nv = (nn * face).sum(1); nn = np.where((nv < 0)[:, None], -nn, nn); nl = np.clip(nn @ LUM, 0, 1); u = (nn[:, 1:2] + 1) / 2; cie, sol = np.array(A["ciel"]), np.array(A["sol"]); amb_ = sol * (1 - u) + cie * u
    dif = alb * (1 - me)[:, None] * (amb_ + A["soleil"] * .62 * nl[:, None])
    rr = 2 * (nn * face).sum(1)[:, None] * nn - face; ur = np.clip(.5 + rr[:, 1] / (2 * (.35 + .65 * ru)), 0, 1)[:, None]; env = sol * .8 * (1 - ur) + cie * 1.25 * ur; H_ = face + LUM; H_ /= np.linalg.norm(H_, axis=1)[:, None]; nh = np.clip((nn * H_).sum(1), 0, 1)
    al2 = np.maximum(ru, .2) ** 4; D = al2 / (math.pi * (nh * nh * (al2 - 1) + 1) ** 2); F0 = .04 * (1 - me)[:, None] + alb * me[:, None]; fre = F0 + (1 - F0) * ((1 - np.clip((nn * face).sum(1), 0, 1)) ** 5 * (1 - ru))[:, None]
    spe = fre * (env + A["soleil"] * .25 * (np.minimum(D, 8) * nl)[:, None]); C = dif + spe + alb * (em * force[kk])[:, None] * 1.25
    ne = neon[kk]; C = np.where(ne[:, 3:] > 0, ne[:, :3] ** 2.2 * 1.25, C)
    fo = A["fond"]; yy = (np.arange(H) / k + y0) / 1080; uu = np.clip((yy - .45) / .12, 0, 1)[:, None]; Fo = np.empty((H, W, 3), np.float32); Fo[:] = (np.array(fo[0]) * (1 - uu) + np.array(fo[1]) * uu)[:, None, :]; Fo = Fo.reshape(-1, 3)
    ma = np.zeros(W * H, np.float32); ma[v[~(ne[:, 3] > 0)]] = 1; ma = ma.reshape(H, W); rc = max(1, int(round(1.6 * k))); di = ma.copy(); pa = np.pad(ma, rc)
    for dy in range(-rc, rc + 1):
        for dx in range(-rc, rc + 1):
            if dx * dx + dy * dy <= rc * rc + 1: di = np.maximum(di, pa[rc + dy:rc + dy + H, rc + dx:rc + dx + W])
    Fo *= (1 - np.clip(di - ma, 0, 1)).reshape(-1, 1); al = np.where(ne[:, 3] > 0, ne[:, 3], 1)[:, None]; Fo[v] = Fo[v] * (1 - al) + sr(C) * al; Fo = Fo.reshape(H, W, 3); Zb = Zb.reshape(H, W)
    for q in sorted(im.get("part", []), key=lambda q: q["pos"][2]):
        X_, Y_, Z_ = q["pos"]
        if Z_ > -.1: continue
        px, py, rp = cx + X_ / -Z_ * foc, cy - Y_ / -Z_ * foc, q["taille"] / 2 / -Z_ * foc; g = 1.5; X0, X1, Y0, Y1 = max(0, int(px - rp * g)), min(W, int(px + rp * g) + 2), max(0, int(py - rp * g)), min(H, int(py + rp * g) + 2)
        if X1 <= X0 or Y1 <= Y0 or rp < .3: continue
        U, V = np.meshgrid(np.arange(X0, X1) + .5 - px, np.arange(Y0, Y1) + .5 - py); ca, sa = math.cos(q["rot"]), math.sin(q["rot"]); U, V = (U * ca + V * sa) / (2 * rp) + .5, (-U * sa + V * ca) / (2 * rp) + .5; dd = (U >= 0) & (U < 1) & (V >= 0) & (V < 1)
        T = texture(q["tex"]); nT = T.shape[0]; s_ = T[np.clip((V * nT).astype(int), 0, nT - 1), np.clip((U * nT).astype(int), 0, nT - 1)]; vis = Zb[Y0:Y1, X0:X1] < 1 / (-Z_ - q.get("zoff", 0) * 4 + 1e-6)
        av = (s_[..., 3] * dd * vis * q["alpha"])[..., None]; Fo[Y0:Y1, X0:X1] = Fo[Y0:Y1, X0:X1] * (1 - av * (1 - q["le"])) + s_[..., :3] * np.array(q["coul"], np.float32) * av
    if red > 1: H2, W2 = H // red * red, W // red * red; Fo = Fo[:H2, :W2].reshape(H2 // red, red, W2 // red, red, 3).mean((1, 3))
    Fo = np.clip(Fo, 0, 1); e = ech
    for d in range(-9, 10):
        if abs(d) < 4: continue
        for dx, dy in ((d, 0), (0, d)):
            x, y = int((960 + dx - x0) / e), int((540 + dy - y0) / e)
            if 0 <= x < Fo.shape[1] and 0 <= y < Fo.shape[0]: Fo[y, x] = (.95, .1, .1)
    return Fo
TEX = {}
def texture(t):
    """les images en ligne (ids du Pirate) ; une image pas encore envoyée (id 0) : le nom du fichier est donné par FICHIERS"""
    from scenes import FICHIERS
    if t not in TEX:
        c = FICHIERS[t]; b = oiio.ImageBuf(os.path.join(RAC, c)); b = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, 128, 0, 128, 0, 1, 0, b.spec().nchannels)); TEX[t] = b.get_pixels(oiio.FLOAT)
    return TEX[t]
CH = {"0": "75557", "1": "26227", "2": "71747", "3": "71717", "4": "55711", "5": "74717", "6": "74757", "7": "71222", "8": "75757", "9": "75717", ".": "00002", "-": "00700"}
def ecrit(a, x, y, s, coul=(0, 0, 0), k=3):
    for ch in s:
        g = CH.get(ch)
        if g:
            for j, l in enumerate(g):
                for i in range(3):
                    if int(l) >> (2 - i) & 1: a[y + j * k:y + (j + 1) * k, x + i * k:x + (i + 1) * k, :3] = coul
        x += 4 * k
def mosaique(L, col):
    c = min(col, len(L)); h_, w_ = L[0].shape[:2]; P = np.ones(((h_ + 4) * math.ceil(len(L) / c), (w_ + 4) * c, 3), np.float32)
    for i, F in enumerate(L): y, x = divmod(i, c); P[y * (h_ + 4):y * (h_ + 4) + h_, x * (w_ + 4):x * (w_ + 4) + w_] = F
    return P
if __name__ == "__main__":                            # l'arme au repos, sans le module : hanche, visée
    from maths import HANCHE, VISEE, Angles, tr
    m = modele(); d = sys.argv[1]
    def im(W, fov, force): return dict(fov=fov, pieces={n: W[:3].ravel() for n in m.noms}, sa={n: (force, 1, 1, 1, 0) for n in m.noms}, bras=(W @ tr(0, -.12, .14) @ np.eye(4))[:3].ravel(), part=[])
    def vise_bras(W):
        o = (W @ np.array([0, -.12, .14, 1]))[:3]; z = np.array([.9, -1.05, 1.5]); z /= np.linalg.norm(z); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); return np.c_[x, y, z, o].ravel()
    a = im(HANCHE, 80, .5); a["bras"] = vise_bras(HANCHE); b = im(VISEE, 80 * .72, .5); b["bras"] = vise_bras(VISEE)
    ecrire(image(a, (820, 420, 1480, 1080), 1), os.path.join(d, "repos.png")); ecrire(image(b, (660, 440, 1260, 1040), 1), os.path.join(d, "visee.png"))
