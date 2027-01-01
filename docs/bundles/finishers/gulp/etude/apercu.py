# -*- coding: utf-8 -*-
"""
Aperçu rapide du finisher GULP, sans Blender ni carte graphique : un petit moteur de rendu en numpy (une seconde par image). Les vrais maillages, les vraies
images, les places calculées par le vrai module. Pour juger la mise en scène ; les planches finales viennent d'etude.py (Blender).
    "...\\python.exe" -I apercu.py <scene.json> <sortie.jpg> <vue> <t1,t2,...> [colonnes] [largeur] [options]
(une sortie avec %03d : une image par temps, lissée, au lieu d'une planche ; temps « i-j » : les images i à j d'un film à 30 images par seconde)
vues : pres (écran du tueur, FOV 80), zoom (le même, resserré x2), cote, oeil:x,y,z/x,y,z (oeil / point visé). options : arme
"""
import json
import math
import os
import sys
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import mailles

a = sys.argv[1:]
d = json.load(open(a[0], encoding="utf-8"))
VUE = a[2]
FILM = "%" in a[1]
N0 = int(a[3].split("-")[0]) if FILM else 0
TEMPS = [i / 30 for i in range(N0, int(a[3].split("-")[1]) + 1)] if FILM else [float(x) for x in a[3].split(",")]
COL, W = int(a[4]) if len(a) > 4 else 4, int(a[5]) if len(a) > 5 else 480
OPT = a[6].split(",") if len(a) > 6 else []
W *= 2 if FILM else 1
H = W * 9 // 16
T = mailles.lire()
img = lambda n: oiio.ImageBuf(os.path.join(mailles.MON, n)).get_pixels(oiio.FLOAT)
PEINT = img(os.environ.get("SB_PEINTURE", "SB_Leurre.png"))[::-1, :, :3]
IM = {k: img("SB_%s.png" % n)[::-1] for k, n in (("eau", "Eau"), ("cercle", "Cercle"), ("goutte", "Goutte"), ("bulle", "Bulle"), ("clac", "Clac"))}
CUBE = np.array([(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
FC = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
SOLEIL = np.array((-.35, .80, .48))
SOLEIL /= np.linalg.norm(SOLEIL)
pv = np.array(d["victime"])
if VUE in ("pres", "zoom"):
    oeil, vise, fov = np.array(d["tueur"]) + (0, 1.6, 0), pv + (0, 3.1, 0), 80
elif VUE == "cote":
    oeil, vise, fov = np.array(d["camera"]), pv + (-2.2, 2.6, 0), 62
else:
    o, v = VUE[5:].split("/")
    oeil, vise, fov = np.array([float(x) for x in o.split(",")]), np.array([float(x) for x in v.split(",")]), 62
L = vise - oeil
L /= np.linalg.norm(L)
R = np.cross(L, (0, 1, 0))
R /= np.linalg.norm(R)
CAM = np.stack([R, np.cross(R, L), -L])
FOC = H / 2 / math.tan(math.radians(fov / 2)) * (2.0 if VUE == "zoom" else 1)
CX, CY = W / 2, H / 2 + (H * .05 if VUE == "zoom" else 0)
yy, xx = np.mgrid[0:H, 0:W] + .5
RAI = np.stack([(xx - CX) / FOC, (CY - yy) / FOC, -np.ones_like(xx)], -1) @ CAM     # (direction monde, profondeur 1)


def tracer(C, Z, V, F, couleur, UV=None, tex=None, alpha=1.0, ecrit=True, deux=False, mat=True):
    """V : sommets monde ; couleur : (3,) ; les faces arrière sont ignorées, comme dans le jeu"""
    P = (V - oeil) @ CAM.T
    tri, uvs = P[F], UV
    N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    n = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    vers = ((oeil - V[F].mean(1)) * N).sum(1)
    for i in range(len(F)):
        if vers[i] <= 0 and not deux:
            continue
        poly = [(tri[i, k], uvs[i, k] if uvs is not None else (0, 0)) for k in range(3)]
        if tri[i, :, 2].max() > -.1:                # (plan proche)
            out = []
            for k in range(len(poly)):
                (p, u), (q, w) = poly[k], poly[(k + 1) % len(poly)]
                if p[2] < -.1:
                    out.append((p, u))
                if (p[2] < -.1) != (q[2] < -.1):
                    s = (-.1 - p[2]) / (q[2] - p[2])
                    out.append((p + (q - p) * s, np.array(u) + (np.array(w) - np.array(u)) * s))
            poly = out
        lum = .50 + .62 * max(float(n[i] @ SOLEIL), 0) + .10 * max(n[i, 1], 0) if mat else 1
        for k in range(1, len(poly) - 1):
            q = [poly[0], poly[k], poly[k + 1]]
            z = np.array([-x[0][2] for x in q])
            X, Y = np.array([x[0][0] for x in q]) / z * FOC + CX, CY - np.array([x[0][1] for x in q]) / z * FOC
            x0, x1, y0, y1 = max(int(X.min()), 0), min(int(X.max()) + 1, W), max(int(Y.min()), 0), min(int(Y.max()) + 1, H)
            D = (X[1] - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (Y[1] - Y[0])
            if x0 >= x1 or y0 >= y1 or abs(D) < 1e-6:
                continue
            gx, gy = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
            b1 = ((gx - X[0]) * (Y[2] - Y[0]) - (X[2] - X[0]) * (gy - Y[0])) / D
            b2 = ((X[1] - X[0]) * (gy - Y[0]) - (gx - X[0]) * (Y[1] - Y[0])) / D
            b0 = 1 - b1 - b2
            m = (b0 >= -1e-4) & (b1 >= -1e-4) & (b2 >= -1e-4)
            iz = b0 / z[0] + b1 / z[1] + b2 / z[2]
            m &= iz > Z[y0:y1, x0:x1]
            if not m.any():
                continue
            c, al = np.array(couleur), alpha
            if tex is not None:
                u = [(b0 * q[0][1][j] / z[0] + b1 * q[1][1][j] / z[1] + b2 * q[2][1][j] / z[2])[m] / iz[m] for j in (0, 1)]
                t = tex[np.clip((u[1] * len(tex)).astype(int), 0, len(tex) - 1), np.clip((u[0] * tex.shape[1]).astype(int), 0, tex.shape[1] - 1)]
                c = c * t[:, :3]
                if tex.shape[2] == 4:
                    al = (alpha * t[:, 3])[:, None]
            s = C[y0:y1, x0:x1]
            s[m] = s[m] * (1 - al) + np.minimum(c * lum, 1) * al
            if ecrit:
                Z[y0:y1, x0:x1][m] = iz[m]


def fond():
    C, Z = np.empty((H, W, 3)), np.zeros((H, W))
    C[:] = (.05, .87, .91)
    for b in d["boites"] + ([{"min": (-60, 0, -26), "max": (60, 12, -24), "nom": "mur"}] if len(d["boites"]) == 1 else []):
        mi, ma = np.array(b["min"], float), np.array(b["max"], float)
        if b["nom"] in ("sol", "plancher"):
            with np.errstate(all="ignore"):
                t = (ma[1] - oeil[1]) / RAI[..., 1]
                P = oeil + RAI * t[..., None]
                m = (t > 0) & (P[..., 0] > mi[0]) & (P[..., 0] < ma[0]) & (P[..., 2] > mi[2]) & (P[..., 2] < ma[2]) & (1 / t > Z)
            g = (np.minimum(P[..., 0] % 4, P[..., 2] % 4) < .07)[..., None]
            C[m] = np.where(g, (.60, .69, .94), (.76, .83, .95))[m]
            Z[m] = (1 / t)[m]
        else:
            if VUE[:3] in ("cot", "oei") and any(k in b["nom"] for k in ("gauche", "droite", "plafond", "écran", "face")):
                continue
            tracer(C, Z, (CUBE + .5) * (ma - mi) + mi, FC, (.50, .62, .90))
    return C, Z


C0, Z0 = fond()
L_ = []
temps = np.array([i["t"] for i in d["images"]])
for voulu in TEMPS:
    im = d["images"][int(np.abs(temps - voulu).argmin())]
    C, Z = C0.copy(), Z0.copy()
    apres = []
    for p in im["pieces"]:
        A, c = mailles.matrice(p)
        if p["nom"] in T:
            V, F, UV = T[p["nom"]]
            if p["tr"] > .02:
                apres.append((V @ A.T + c, F, p["c"] if p["nom"] == "Ombre" else (1, 1, 1), UV, None if p["nom"] == "Ombre" else PEINT, 1 - p["tr"], p["nom"] == "Ombre", 2))
            else:
                tracer(C, Z, V @ A.T + c, F, (1, 1, 1), UV, PEINT)
        else:
            tracer(C, Z, CUBE @ A.T + c, FC, p["c"])
            if p["nom"] == "Head":
                for x, y, sx, sy in ((-.17, .08, .08, .17), (.17, .08, .08, .17), (0, -.2, .28, .06)):
                    tracer(C, Z, (CUBE * (sx, sy, .02) + (x, y, -.505)) @ A.T + c, FC, (.1, .09, .09))
    Q = np.array([(0, 1, 2), (0, 2, 3)])
    UQ = np.array([((0, 0), (1, 0), (1, 1)), ((0, 0), (1, 1), (0, 1))], float)
    for n, q in enumerate(im["images"]):
        A, c = mailles.matrice({"cf": q["cf"], "taille": q["taille"]})
        V = np.array([(-.5, .5 + .2 * n, .5), (.5, .5 + .2 * n, .5), (.5, .5 + .2 * n, -.5), (-.5, .5 + .2 * n, -.5)]) @ A.T + c
        apres.append((V, Q, q["c"], UQ, IM[q["im"]], 1 - q["tr"], True, 0 if q["im"] == "eau" else 1))
    for q in im["particules"]:
        if q["tr"] > .99:
            continue
        p = np.array(q["p"])
        z = oeil - p
        z /= np.linalg.norm(z)
        x = np.cross((0, 1, 0), z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        v = np.array(q["v"])
        v = v - z * (v @ z)
        if q["file"] and np.linalg.norm(v) > .05:
            y = -v / np.linalg.norm(v)
            x = np.cross(y, z)
        h = q["s"] / 2
        p = p + z * q["z"]
        apres.append((np.array([p - x * h - y * h, p + x * h - y * h, p + x * h + y * h, p - x * h + y * h]), Q, q["c"], UQ, IM[q["im"]], 1 - q["tr"], True, 3))
    for V, F, c, UV, tex, al, deux, _ in sorted(apres, key=lambda e: e[-1]):
        tracer(C, Z, V, F, c, UV, tex, al, False, deux, not deux)
    if "arme" in OPT:
        pts = np.array([(.545, .535), (.60, .50), (.66, .55), (.74, .70), (.86, .86), (.95, 1.01), (.62, 1.01), (.60, .78), (.565, .66)]) * (W, H)
        m = np.zeros((H, W), bool)
        for i in range(len(pts)):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
            with np.errstate(all="ignore"):
                m ^= ((y0 > yy) != (y1 > yy)) & (xx < (x1 - x0) * (yy - y0) / (y1 - y0) + x0)
        C[m] = (.30, .32, .38)
    k = int(im["t"] / 2 * W)
    C[H - 4:, :k] = (.9, .2, .1)                    # (une barre de temps, en bas)
    if FILM:
        C = C.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3)).astype(np.float32)
        b = oiio.ImageBuf(oiio.ImageSpec(W // 2, H // 2, 3, oiio.UINT8))
        b.set_pixels(oiio.ROI(), np.ascontiguousarray(C))
        b.write(a[1] % (N0 + len(L_)))
        L_.append(None)
        continue
    L_.append(np.pad(C, ((0, 3), (0, 3), (0, 0)), constant_values=1))
if FILM:
    sys.exit()
while len(L_) % COL:
    L_.append(np.ones_like(L_[0]))
M = np.ascontiguousarray(np.concatenate([np.concatenate(L_[i:i + COL], 1) for i in range(0, len(L_), COL)], 0).astype(np.float32))
s = oiio.ImageSpec(M.shape[1], M.shape[0], 3, oiio.UINT8)
b = oiio.ImageBuf(s)
b.set_pixels(oiio.ROI(), M)
b.write(a[1])
print(a[1], len(TEMPS), "images")
