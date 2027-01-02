# -*- coding: utf-8 -*-
"""Ce que les planches (planches.py, Blender) et l'aperçu (apercu.py, sans Blender) partagent : fond, contour noir du jeu, particules, réticule, chiffres."""
import math, os
import numpy as np
TEX = {"75562094751698": "blender/pirate/textures/PI_Fumee.png", "80901117081598": "docs/couteaux/finishers/lasttrain/LT_Rond.png", "124907795471858": "docs/couteaux/finishers/lasttrain/LT_Bouffee.png",
       "131552552266718": "blender/pirate/textures/PI_Eclair.png", "77684785687958": "blender/pirate/textures/PI_Flamme.png", "116346130098554": "blender/pirate/textures/PI_Lueur.png", "115614252751258": "blender/pirate/textures/PI_Poussiere.png"}
RAC = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "..", ".."))
def dilater(a, r):
    q = np.pad(a, r); o = a.copy(); h, w = a.shape
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1: o = np.maximum(o, q[r + dy:r + dy + h, r + dx:r + dx + w])
    return o
CH = {"0": "755557", "1": "262227", "2": "717747", "3": "717717", "4": "557711", "5": "747717", "6": "747757", "7": "711222", "8": "757757", "9": "757717", ".": "000002", "-": "000700"}
def ecrit(a, x, y, s, coul=(0, 0, 0), k=3):
    for ch in s:
        g = CH.get(ch)
        if g:
            for j, l in enumerate(g):
                for i in range(3):
                    if int(l) >> (2 - i) & 1: a[y + j * k:y + (j + 1) * k, x + i * k:x + (i + 1) * k, :3] = coul
        x += 4 * k
def fond(c, sombre=False, ech=1):
    """c : cadre (px du 1080p) ; ech : réduction"""
    x0, y0, x1, y1 = c; h, w = (y1 - y0) // ech, (x1 - x0) // ech; yy = (np.arange(h) * ech + y0) / 1080
    hau, bas = ((.10, .12, .17), (.20, .20, .24)) if sombre else ((.55, .68, .84), (.72, .68, .60)); u = np.clip((yy - .45) / .12, 0, 1)[:, None]
    F = np.empty((h, w, 3), np.float32); F[:] = (np.array(hau) * (1 - u) + np.array(bas) * u)[:, None, :]; return F
def composer(F, rgb, al, masque, im, c, texture, sombre=False, ech=1):
    """fond + contour + arme + particules (images du jeu, face à la caméra ; le rond : dans son plan) + réticule"""
    x0, y0 = c[0], c[1]; h_, w_ = al.shape; foc = 540 / math.tan(math.radians(im["fov"] / 2)) / ech
    F = F * (1 - np.clip(dilater(masque, 2 if ech == 1 else 1) - masque, 0, 1)[..., None]); F = F * (1 - al[..., None]) + rgb * al[..., None]
    for p in im["part"]:
        X, Y, Z = p["pos"]
        if Z > -.1: continue
        cx, cy, r = (960 - x0) / ech + X / -Z * foc, (540 - y0) / ech - Y / -Z * foc, p["taille"] / 2 / -Z * foc; t = texture(p["tex"]); n_ = t.shape[0]; m = 1.5
        X0, X1, Y0, Y1 = max(0, int(cx - r * m)), min(w_, int(cx + r * m) + 2), max(0, int(cy - r * m)), min(h_, int(cy + r * m) + 2)
        if X1 <= X0 or Y1 <= Y0 or r < .3: continue
        U, V = np.meshgrid(np.arange(X0, X1) + .5 - cx, np.arange(Y0, Y1) + .5 - cy)
        if p["perp"]:                                  # plan perpendiculaire à la vitesse : on inverse la projection de ses deux axes
            d = np.array(p["perp"]); e1 = np.cross(d, (0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); J = np.array([[e1[0], e2[0]], [-e1[1], -e2[1]]])
            if abs(np.linalg.det(J)) < .03: continue
            K = np.linalg.inv(J); U, V = K[0, 0] * U + K[0, 1] * V, K[1, 0] * U + K[1, 1] * V
        ca, sa = math.cos(p["rot"]), math.sin(p["rot"]); U, V = (U * ca + V * sa) / (2 * r) + .5, (-U * sa + V * ca) / (2 * r) + .5; ok = (U >= 0) & (U < 1) & (V >= 0) & (V < 1)
        q = t[np.clip((V * n_).astype(int), 0, n_ - 1), np.clip((U * n_).astype(int), 0, n_ - 1)]; av_ = (q[..., 3] * ok * p["alpha"])[..., None]
        F[Y0:Y1, X0:X1] = F[Y0:Y1, X0:X1] * (1 - av_ * (1 - p["le"])) + q[..., :3] * np.array(p["coul"], np.float32) * av_
    for dx, dy in [(i, 0) for i in range(-9, 10)] + [(0, i) for i in range(-9, 10)]:
        for k in (0, 1):
            X, Y = (960 + dx + (k if dy else 0) - x0) // ech, (540 + dy + (k if dx else 0) - y0) // ech
            if abs(dx) + abs(dy) > 3 and 0 <= X < w_ and 0 <= Y < h_: F[Y, X] = (1, 1, 1) if sombre else (.95, .1, .1)
    return F
def mosaique(L, col):
    c = min(col, len(L)); h_, w_ = L[0].shape[:2]; P = np.ones(((h_ + 4) * math.ceil(len(L) / c), (w_ + 4) * c, 3), np.float32)
    for i, F in enumerate(L): y, x = divmod(i, c); P[y * (h_ + 4):y * (h_ + 4) + h_, x * (w_ + 4):x * (w_ + 4) + w_] = F
    return P
