# -*- coding: utf-8 -*-
"""
Planches des gestes du Sheriff WINGBEAT : ce que le VRAI module a calculé (simuler.py -> banc/images.json), sur le VRAI modèle (FBX et textures du modeleur, lus
par banc/modele.py), vu par la caméra du jeu (FOV vertical 80°, 1280 x 720 ; zoom de visée). Petit moteur de rendu en numpy : pas besoin de Blender.
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\5.3\\python\\bin\\python.exe" -I -B planches.py [dossier] [nom,nom... | toutes] [x2]
Éclairage simple (soleil + ciel, couleur, rugosité, métal et carte émissive du skin) : pas l'aspect exact de Roblox. Les particules sont cachées par les pièces.
"""
import json, math, os, sys
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
BANC = os.path.join(ICI, "banc")
RACINE = r"C:\Users\User\Documents\SixShots"
PLUS = 2 if "x2" in sys.argv else 1
A = [a for a in sys.argv[1:] if a != "x2"]
SORTIE, NOMS = A[0] if A else os.path.join(ICI, "planches"), A[1].split(",") if len(A) > 1 else ["toutes"]


def charger(p, n=None):
    b = oiio.ImageBuf(p)
    a = np.asarray(b.get_pixels(oiio.FLOAT), np.float32)
    a = a if a.ndim == 3 else a[..., None]
    if n:                                                                  # réduite : les pièces sont petites à l'écran (pas de moiré)
        q = a.shape[0] // n
        a = a.reshape(n, q, n, q, -1).mean((1, 3))
    return a


lin = lambda c: np.where(np.asarray(c) <= 0.04045, np.asarray(c) / 12.92, ((np.asarray(c) + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 1e-9, None) ** (1 / 2.4) - 0.055)
T_ = lambda t, n: charger(os.path.join(BANC, "skin", "Wingbeat_%s.png" % t), n)
COUL, EMI, MET, RUG = lin(T_("Couleur", 1024)), T_("Emissif", 1024), T_("Metal", 512)[..., :1], T_("Rugosite", 512)[..., :1]
Z = np.load(os.path.join(BANC, "mailles.npz"))
M = {n[:-2]: tuple(Z[n[:-2] + "/" + t].astype(np.float64) for t in "pnuc") for n in Z.files if n.endswith("/p")}
_g = np.linspace(-1, 1, 128)
LUEUR = np.dstack([np.ones((128, 128, 3)), np.clip(1 - np.hypot(*np.meshgrid(_g, _g)), 0, 1) ** 1.8]).astype(np.float32)
TEX = {"71157572792722": (charger(os.path.join(RACINE, "docs", "couteaux", "finishers", "monarch", "MN_Ecaille.png")), 4),
       "1": (charger(os.path.join(ICI, "SW_Ailes.png")), 2), "113374688455200": (LUEUR, 1)}
SOLEIL = np.array([-0.45, 1.0, 0.55]) / np.linalg.norm([-0.45, 1.0, 0.55])
CIEL = np.array([0.42, 0.55, 0.78]) * 0.9
VITRAIL, PEAU = lin(np.array([235, 118, 20]) / 255), lin(np.array([0.42, 0.24, 0.15]))


def lis(T, uv):
    n, m = T.shape[:2]
    return T[np.clip(((1 - uv[..., 1]) * n).astype(int), 0, n - 1), np.clip((uv[..., 0] * m).astype(int), 0, m - 1)]


def couper(p, n, pres=-0.05):
    """triangles coupés au plan z = pres"""
    P, N = [], []
    for t, m in zip(p, n):
        s, k = [], []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if a[2] < pres:
                s.append(a), k.append(m[i])
            if (a[2] < pres) != (b[2] < pres):
                u = (pres - a[2]) / (b[2] - a[2])
                s.append(a + (b - a) * u), k.append(m[i])
        for i in range(1, len(s) - 1):
            P.append((s[0], s[i], s[i + 1])), N.append((k[0], k[i], k[i + 1]))
    return np.array(P).reshape(-1, 3, 3), np.array(N).reshape(-1, 3, 3)


def image(im, cadre, ech):
    x0, y0, x1, y1 = cadre
    W, H = round((x1 - x0) * ech), round((y1 - y0) * ech)
    f = 360 / math.tan(math.radians(im["fov"] / 2)) * ech
    img = np.broadcast_to(CIEL, (H, W, 3)).copy()
    zb = np.full((H, W), 1e9)
    L = [(n, x["m"], 1.0, x) for n, x in im["pieces"].items() if x["a"] >= 0.35] + [("Bras", im["bras"], 1.0, {})]
    L += [("SW_" + n, x["m"], x["s"], x) for n, x in im["monarque"].items() if x["a"] > 0.3]
    for n, m, s, x in L:
        if n not in M:
            continue
        P, N, U, C = M[n]
        R = np.array(m).reshape(3, 4)
        p = P * s @ R[:, :3].T + R[:, 3]
        nn = N @ R[:, :3].T
        if n == "Bras":                                                    # il passe derrière l'œil : coupé au ras de la caméra
            p, nn = couper(p, nn)
        z = -p[..., 2]
        q = np.stack([640 * ech + f * p[..., 0] / np.maximum(z, 1e-3) - x0 * ech, 360 * ech - f * p[..., 1] / np.maximum(z, 1e-3) - y0 * ech], -1)
        ok = (z > 0.03).all(1) & (q[..., 0].max(1) > 0) & (q[..., 0].min(1) < W) & (q[..., 1].max(1) > 0) & (q[..., 1].min(1) < H)
        a, b, c = q[:, 0], q[:, 1], q[:, 2]
        aire = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
        # d'abord la profondeur, puis on éclaire les points gardés
        TI, TW = np.full((H, W), -1), np.zeros((H, W, 3))
        for i in np.nonzero(ok & (aire < -1e-9))[0]:                       # faces vers nous seulement
            lx, ly = max(0, int(q[i, :, 0].min())), max(0, int(q[i, :, 1].min()))
            hx, hy = min(W, int(q[i, :, 0].max()) + 2), min(H, int(q[i, :, 1].max()) + 2)
            if lx >= hx or ly >= hy:
                continue
            X, Y = np.arange(lx, hx)[None] + .5, np.arange(ly, hy)[:, None] + .5
            w0 = ((b[i, 0] - X) * (c[i, 1] - Y) - (b[i, 1] - Y) * (c[i, 0] - X)) / aire[i]
            w1 = ((c[i, 0] - X) * (a[i, 1] - Y) - (c[i, 1] - Y) * (a[i, 0] - X)) / aire[i]
            w2 = 1 - w0 - w1
            d = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not d.any():
                continue
            with np.errstate(divide="ignore", invalid="ignore"):
                zz = 1 / (w0 / z[i, 0] + w1 / z[i, 1] + w2 / z[i, 2])
            d &= zz < zb[ly:hy, lx:hx]
            zb[ly:hy, lx:hx][d] = zz[d]
            TI[ly:hy, lx:hx][d] = i
            TW[ly:hy, lx:hx][d] = np.stack([w0, w1, w2], -1)[d]
        g = TI >= 0
        if not g.any():
            continue
        t, w = TI[g], TW[g][..., None]
        met, rug, em = 0.0, 0.6, 0.0
        no = (nn[t] * w).sum(1)
        no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9
        if "c" in x:
            col, em = np.broadcast_to(lin(x["c"]), no.shape), lin(x["c"])
        elif n == "Bras":
            col, rug = np.broadcast_to(PEAU, no.shape), 0.8
        elif "Vitrail" in n:
            col, em = np.broadcast_to(VITRAIL, no.shape), 1.1 * VITRAIL
        elif n.startswith("SW_"):
            col = lin(np.clip((C[t] * w).sum(1), 0, 1))
        else:
            uv = (U[t] * w).sum(1)
            col, met, rug = lis(COUL, uv), lis(MET, uv), lis(RUG, uv)
            if n.startswith("Voilure") or n == "Corps_Carcasse":
                em = lin(lis(EMI, uv)) * im["lueur"] * (1 if n.startswith("Voilure") else 0.7)
        v = (p[t] * w).sum(1)
        v /= np.linalg.norm(v, axis=1, keepdims=True)
        h = SOLEIL - v
        h /= np.linalg.norm(h, axis=1, keepdims=True)
        dif = np.clip(no @ SOLEIL, 0, 1)[:, None]
        r = v - 2 * (v * no).sum(1, keepdims=True) * no                    # reflet du ciel et du sol
        ciel = np.where(r[:, 1:2] > 0, 1.0, 0.45) * (0.75 + 0.25 * r[:, 1:2]) * np.array([0.72, 0.80, 0.95])
        fres = 0.04 + 0.96 * (1 - np.clip(-(v * no).sum(1, keepdims=True), 0, 1)) ** 5 * (1 - rug)
        F0 = 0.04 * (1 - met) + col * met
        expo = 2 / np.maximum(rug, 0.15) ** 4
        spec = np.clip((no * h).sum(1, keepdims=True), 0, 1) ** expo * (expo + 2) / 8 * dif
        img[g] = col * (1 - met) * (1.0 * dif + CIEL * (0.35 + 0.35 * (1 + no[:, 1:2]))) + (F0 + fres * (1 - met)) * (ciel * (1 - 0.5 * rug) + np.minimum(spec, 6)) + em
    v = np.clip(srgb(img), 0, 1).astype(np.float32)
    for x, y, zc, s, rot, al0, r, g, b, le, num, tex in sorted(im["particules"], key=lambda q: q[2]):
        if zc > -0.05 or al0 < 0.01:
            continue
        px, py = 640 * ech + f * x / -zc - x0 * ech, 360 * ech - f * y / -zc - y0 * ech
        t = s * f / -zc
        T, n = TEX[tex]
        if n > 1 and num >= 0:
            c = T.shape[0] // n
            T = T[(num // n) * c:(num // n + 1) * c, (num % n) * c:(num % n + 1) * c]
        R = int(t * 0.75) + 2
        lx, hx, ly, hy = max(0, int(px) - R), min(W, int(px) + R + 1), max(0, int(py) - R), min(H, int(py) + R + 1)
        if lx >= hx or ly >= hy:
            continue
        X, Y = np.meshgrid(np.arange(lx, hx) + .5 - px, np.arange(ly, hy) + .5 - py)
        co, si = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        u, w = (X * co + Y * si) / t + .5, (-X * si + Y * co) / t + .5
        i, j = (w * T.shape[0]).astype(int), (u * T.shape[1]).astype(int)
        d = (u >= 0) & (u < 1) & (w >= 0) & (w < 1) & (zb[ly:hy, lx:hx] > -zc)
        q = T[np.clip(i, 0, T.shape[0] - 1), np.clip(j, 0, T.shape[1] - 1)] * d[..., None]
        al = (q[..., 3] * al0)[..., None]
        v[ly:hy, lx:hx] = np.clip(v[ly:hy, lx:hx] * (1 - al * (1 - le)) + q[..., :3] * np.array([r, g, b], np.float32) * al, 0, 1)
    return v


CHIFFRES = dict(zip("0123456789./skil ", [
    "111101101101111", "010110010010111", "111001111100111", "111001111001111", "101101111001001", "111100111001111", "111100111101111", "111001010010010", "111101111101111", "111101111001111",
    "000000000000010", "001001010100100", "011100010001110", "101101110101101", "010000010010010", "010010010010011", "0" * 15]))


def texte(img, x, y, t):
    """chiffres de 3 x 5 points, doublés (OpenImageIO n'a pas de polices ici)"""
    for c in t:
        q = np.array([int(k) for k in CHIFFRES[c]]).reshape(5, 3).repeat(2, 0).repeat(2, 1)[..., None]
        for d, v in ((1, 0.0), (0, 1.0)):
            z = img[y + d:y + d + 10, x + d:x + d + 6]
            z[:] = np.where(q > 0, v, z)
        x += 8
    return img


# cadre dans l'écran 1280 x 720, agrandissement (1 = la taille du jeu), colonnes
CADRES = {"defaut": ((560, 250, 920, 610), 1.15, 4), "repos": ((600, 300, 900, 600), 1.4, 3), "repos_visee": ((540, 260, 740, 460), 2.0, 3), "tir_visee": ((520, 240, 760, 480), 1.5, 4),
          "tir_visee_5": ((520, 240, 760, 480), 1.5, 4), "kill_5_visee": ((520, 240, 760, 480), 1.5, 4), "sortie": ((560, 220, 960, 720), 0.9, 4), "recharge": ((480, 120, 960, 620), 0.9, 4),
          "inspection": ((380, 120, 980, 720), 0.75, 6), "visite": ((600, 220, 860, 480), 1.6, 4), "coupee": ((400, 200, 900, 700), 0.8, 4), "soleil": ((580, 250, 880, 550), 1.3, 4)}


def planche(nom, L):
    cadre, ech, col = CADRES.get(nom, CADRES["defaut"])
    ech *= PLUS
    cases = []
    for q, im in enumerate(L):
        v = np.ascontiguousarray(image(im, cadre, ech))
        cx, cy = round((640 - cadre[0]) * ech), round((360 - cadre[1]) * ech)          # le réticule
        if 6 < cx < v.shape[1] - 6 and 6 < cy < v.shape[0] - 6 and nom != "inspection":
            v[cy - 1:cy + 2, cx - 5:cx + 6] = v[cy - 5:cy + 6, cx - 1:cx + 2] = 1
        t = "%d kills" % q if nom.startswith("repos") else "%.3f s" % float(im["nom"].split("|")[1])
        cases.append(texte(v, 6, 6, "%s   %.0f / %.0f" % (t, im["a1"], im["a2"])))
    h, w = cases[0].shape[:2]
    P = np.full(((len(cases) + col - 1) // col * (h + 4), col * (w + 4), 3), 0.08, np.float32)
    for q, v in enumerate(cases):
        a, b = q // col * (h + 4), q % col * (w + 4)
        P[a:a + h, b:b + w] = v
    oiio.ImageBuf(np.ascontiguousarray(P)).write(os.path.join(SORTIE, nom + ".png"), "uint8")
    print("PLANCHE", nom, P.shape, flush=True)


if __name__ == "__main__":
    os.makedirs(SORTIE, exist_ok=True)
    G = {}
    for im in json.load(open(os.path.join(BANC, "images.json"))):
        G.setdefault(im["nom"].split("|")[0], []).append(im)
    for nom in G if NOMS == ["toutes"] else NOMS:
        planche(nom, G[nom])
