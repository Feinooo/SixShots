# -*- coding: utf-8 -*-
"""
Le déroulé dessiné SANS Blender (numpy seul, une demi-seconde par image) : pour juger poses et rythme. Pas les matières : voir etude.py.
    python.exe -I croquis.py <mailles.npz> <scene.json> <dossier> <vue pres|zoom|loin|cote> <t1,t2,...|pas=0.05> [largeur]
(mailles.npz : écrit par etude.py à côté de ses images, ou sans Blender par fbx2npz.py <SheriffWingbeat_Effets.fbx> <mailles.npz>)
"""
import json
import os
import sys
import zlib
import struct
import numpy as np

npz, scene, sortie, vue, temps = sys.argv[1:6]
W = int(sys.argv[6]) if len(sys.argv) > 6 else 480
H = W * 9 // 16
M = np.load(npz)
M = {k: M[k] for k in M.files}
d = json.load(open(scene, encoding="utf-8"))
T = None if temps.startswith("pas=") else [float(x) for x in temps.split(",")]
PAS = float(temps[4:]) if T is None else None
NOM = os.path.splitext(os.path.basename(scene))[0]
lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4)
SOLEIL = np.array([.38, .78, .48]) / np.linalg.norm([.38, .78, .48])
q = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]]) / 2
CUBE = q[np.array([0, 3, 2, 0, 2, 1, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 3, 7, 6, 3, 6, 2, 0, 4, 7, 0, 7, 3, 1, 2, 6, 1, 6, 5])].reshape(-1, 3, 3)

k = np.linspace(0, 2 * np.pi, 17)
CYL = np.array([t for a, b in zip(k, k[1:]) for t in (
    [(.5, 0, 0), (.5, np.cos(a) / 2, np.sin(a) / 2), (.5, np.cos(b) / 2, np.sin(b) / 2)], [(-.5, 0, 0), (-.5, np.cos(b) / 2, np.sin(b) / 2), (-.5, np.cos(a) / 2, np.sin(a) / 2)],
    [(-.5, np.cos(a) / 2, np.sin(a) / 2), (-.5, np.cos(b) / 2, np.sin(b) / 2), (.5, np.cos(b) / 2, np.sin(b) / 2)], [(-.5, np.cos(a) / 2, np.sin(a) / 2), (.5, np.cos(b) / 2, np.sin(b) / 2), (.5, np.cos(a) / 2, np.sin(a) / 2)])])


def png(nom, a):
    a = np.clip(a * 255 + .5, 0, 255).astype(np.uint8)
    brut = b"".join(b"\0" + l.tobytes() for l in a)
    b = lambda t, x: struct.pack(">I", len(x)) + t + x + struct.pack(">I", zlib.crc32(t + x))
    open(nom, "wb").write(b"\x89PNG\r\n\x1a\n" + b(b"IHDR", struct.pack(">IIBBBBB", a.shape[1], a.shape[0], 8, 2, 0, 0, 0)) + b(b"IDAT", zlib.compress(brut, 4)) + b(b"IEND", b""))


oeil = np.array(d["camera"], float)
haut0 = max(min(p["cf"][1] for p in d["images"][0]["pieces"]), 0)
vise = np.array([0, haut0 + 3.4, 0])
fov = np.radians(80)
if vue == "zoom":
    fov = 2 * np.arctan(4.6 / np.linalg.norm(oeil - vise))
    vise[1] += .5
elif vue == "cote":
    fov = np.radians(50)
z = oeil - vise
z /= np.linalg.norm(z)
x = np.cross([0, 1, 0], z)
x /= np.linalg.norm(x)
R = np.stack([x, np.cross(z, x), z])
F = H / 2 / np.tan(fov / 2) * (3 if vue == "loin" else 1)   # (loin : le tiers du milieu de l'écran)


def proj(p):
    c = (p - oeil) @ R.T
    w = np.maximum(-c[..., 2], .05)
    return np.stack([W / 2 + c[..., 0] * F / w, H / 2 - c[..., 1] * F / w, w], -1)


def remplir(im, zb, P, C, al, ecrit):
    """P : 3 x (x, y, profondeur) ; C : 3 couleurs"""
    x0, x1 = max(int(P[:, 0].min()), 0), min(int(P[:, 0].max()) + 2, W)
    y0, y1 = max(int(P[:, 1].min()), 0), min(int(P[:, 1].max()) + 2, H)
    if x0 >= x1 or y0 >= y1:
        return
    a = (P[1, 0] - P[0, 0]) * (P[2, 1] - P[0, 1]) - (P[2, 0] - P[0, 0]) * (P[1, 1] - P[0, 1])
    if a <= 1e-9 and a >= -1e-9 or a > 0:
        return
    X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
    u = ((P[1, 0] - X) * (P[2, 1] - Y) - (P[2, 0] - X) * (P[1, 1] - Y)) / a
    v = ((P[2, 0] - X) * (P[0, 1] - Y) - (P[0, 0] - X) * (P[2, 1] - Y)) / a
    w = 1 - u - v
    m = (u >= -1e-4) & (v >= -1e-4) & (w >= -1e-4)
    if not m.any():
        return
    zi = 1 / (u / P[0, 2] + v / P[1, 2] + w / P[2, 2])
    zz = zb[y0:y1, x0:x1]
    m &= zi < zz
    c = u[..., None] * C[0] + v[..., None] * C[1] + w[..., None] * C[2]
    dest = im[y0:y1, x0:x1]
    dest[m] = dest[m] * (1 - al) + c[m] * al
    if ecrit:
        zz[m] = zi[m]


def fond():
    Y, X = np.mgrid[0:H, 0:W] + .5
    r = np.stack([(X - W / 2) / F, (H / 2 - Y) / F, -np.ones_like(X)], -1) @ R
    im = np.broadcast_to(lin([.05, .87, .91]), (H, W, 3)).copy()
    zb = np.full((H, W), 1e9)
    for axe, val, coul in ((1, 0, (.80, .86, .97)), (2, -20, (.52, .65, .89))):
        t = (val - oeil[axe]) / np.where(np.abs(r[..., axe]) < 1e-9, 1e-9, r[..., axe])
        p = oeil + r * t[..., None]
        m = (t > 0) & (t < zb) & ((p[..., 1] < 12) if axe == 2 else (p[..., 2] > -20))
        g = (np.abs(((p[..., 0] / 4) % 1) - .5) > .49) | (np.abs(((p[..., 2 if axe == 1 else 1] / 4) % 1) - .5) > .49)
        im[m] = lin(coul) * (1.0 if axe == 1 else .8)
        im[m & g] *= .8
        zb[m] = t[m]
    return im, zb


FOND = fond()
MURS = []                                            # (les murs et plafonds de la scène : des boîtes, translucides devant l'oeil)
for b in d["boites"]:
    if b["nom"] in ("sol", "mur du fond"):
        continue
    mi, ma = np.array(b["min"], float), np.array(b["max"], float)
    mi, ma = np.maximum(mi, (-14, 0, -14)), np.minimum(ma, (14, 13, 8))
    if (ma > mi).all():
        MURS.append((CUBE + .5) * (ma - mi) + mi)
for s in d["images"]:
    t = s["t"]
    if T and not any(abs(t - a) < .0084 for a in T) or PAS and abs(t / PAS - round(t / PAS)) > .0084 / PAS:
        continue
    im, zb = FOND[0].copy(), FOND[1].copy()
    plein, clair = [], []
    for v in MURS:
        n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        c = lin([.52, .65, .89]) * (.6 + .5 * np.clip(n @ SOLEIL, 0, 1))[:, None, None] * np.ones((12, 3, 3))
        e = proj(v)
        clair.extend((e[i], c[i], .45) for i in range(12))
    vo = s.get("voile")
    kv = 1 - vo["tr"] if vo else 0
    for p in s["pieces"]:
        r, c0 = np.array(p["cf"][3:]).reshape(3, 3), np.array(p["cf"][:3])
        effet = p["nom"] + "|p" in M
        v = M[p["nom"] + "|p"] if effet else CYL if p["nom"] == "Part" else CUBE
        col = lin(p["c"]) * (lin(M[p["nom"] + "|c"]) if effet else 1.0)
        v = (v * np.array(p["taille"])) @ r.T + c0
        if not effet:
            if p["nom"] == "Head":
                y = []
                for dx, dy, sx, sy in ((-.2, .1, .1, .2), (.2, .1, .1, .2), (0, -.24, .34, .07)):
                    y.append((CUBE * (sx, sy, .03) + (dx, dy, -.60)) @ r.T + c0)
                v = np.concatenate([v] + y)
                col = np.concatenate([np.broadcast_to(col, (12, 3, 3)), np.broadcast_to(lin([.1, .09, .09]), (36, 3, 3))])
            if vo:
                col = col * (1 - kv) + lin(vo["c"]) * kv
        col = np.broadcast_to(col, v.shape)
        if p["neon"]:
            col = np.minimum(col * 3, 1)
        else:
            n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            col = col * (.50 + .62 * np.clip(n @ SOLEIL, 0, 1) + .06 * n[:, 1])[:, None, None]
        e = proj(v)
        (plein if p["tr"] < .03 else clair).extend((e[i], col[i], 1 - p["tr"]) for i in range(len(v)))
    for P, C, al in plein:
        remplir(im, zb, P, C, 1, True)
    for l in s["trainees"]:
        for u, w in zip(l, l[1:]):
            e = proj(np.array([u["a"], u["b"], w["b"], w["a"]]))
            for tri in ((0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)):
                clair.append((e[list(tri)], np.broadcast_to(lin(w["c"]), (3, 3)), 1 - (u["tr"] + w["tr"]) / 2))
    clair.sort(key=lambda a: -a[0][:, 2].mean())
    for P, C, al in clair:
        remplir(im, zb, P, C, al, False)
    for p in s["particules"]:
        e = proj(np.array(p["p"]))
        rr = p["s"] / 2 * F / e[2]
        if p["tr"] > .98 or rr < .3:
            continue
        x0, x1, y0, y1 = max(int(e[0] - rr), 0), min(int(e[0] + rr) + 2, W), max(int(e[1] - rr), 0), min(int(e[1] + rr) + 2, H)
        if x0 >= x1 or y0 >= y1:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        q = np.hypot(X - e[0], Y - e[1]) / rr
        a = (np.clip(1 - q, 0, 1) ** 2 if p["im"] == "lueur" else (q < .62) * 1.0) * (1 - p["tr"]) * (zb[y0:y1, x0:x1] > e[2])
        im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - a[..., None]) + lin(p["c"]) * a[..., None]
    im = np.clip(im, 0, 1)
    png(os.path.join(sortie, "%s_%s_%03d.png" % (NOM, vue, round(t * 100))), np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055))
print("FINI")
