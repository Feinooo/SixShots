# -*- coding: utf-8 -*-
"""ICÔNES DES 72 PRODUITS (512x512) :  python.exe -I icones_produits.py [<id> ...]  -> _cache/icones/<id>.png
Le vrai rendu de la couleur (rendre.py, profil), en autocollant : contour blanc, ombre, rayons de la couleur de ses lueurs. Roblox montre
les produits dans un rond : l'arme et les trois points de sa palette tiennent dedans."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils_couleurs import *
T = 512; SOR = os.path.join(CACHE, "icones")
yy, xx = np.mgrid[0:T, 0:T].astype(np.float32); cx, cy = xx - T / 2, yy - T / 2
R = np.hypot(cx, cy)


def flou(a, s):
    b = oiio.ImageBuf(np.ascontiguousarray(np.repeat(a[..., None], 3, 2).astype(np.float32)))
    k = oiio.ImageBufAlgo.make_kernel("gaussian", s * 3, s * 3)
    return oiio.ImageBufAlgo.convolve(b, k).get_pixels(oiio.FLOAT)[..., 0]


def grossir(m, r):
    """contour rond de r pixels autour du masque"""
    o = m.copy()
    for a in range(24):
        for q in (r, r * 0.55):
            dx, dy = int(round(q * math.cos(a * math.pi / 12))), int(round(q * math.sin(a * math.pi / 12)))
            o = np.maximum(o, np.roll(np.roll(m, dy, 0), dx, 1))
    return o


def arme(f, angle, larg, dy):
    b = oiio.ImageBuf(f); s = b.spec(); k = larg / s.width
    b = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, int(s.width * k), 0, int(s.height * k), 0, 1, 0, 4), filtername="lanczos3")
    g = np.zeros((T, T, 4), np.float32); p = b.get_pixels(oiio.FLOAT); h, w = p.shape[:2]; y, x = (T - h) // 2 + dy, (T - w) // 2
    g[max(0, y):y + h, max(0, x):x + w] = p[max(0, -y):, max(0, -x):]
    r = oiio.ImageBufAlgo.rotate(oiio.ImageBuf(np.ascontiguousarray(g)), math.radians(angle), roi=oiio.ROI(0, T, 0, T, 0, 1, 0, 4))
    return np.clip(r.get_pixels(oiio.FLOAT), 0, 1)


def icone(f, rendu, sortie):
    n = lambda c: np.asarray(c, np.float32) / 255
    e = f["effets"]; lueur, sombre = n(e["principal"]), n(e["sombre"])
    # fond : la lueur au centre, sa version sombre au bord, des rayons doux
    bord = sombre * 0.45 + np.array([0.035, 0.035, 0.07], np.float32); centre = lueur * 0.80 + 0.06
    t = doux(R, 20, 330)[..., None]; a = centre * (1 - t) + bord * t
    ray = 0.5 + 0.5 * np.cos(np.arctan2(cy, cx) * 12 + 0.4)
    a = a * (1 + 0.16 * (doux(ray, 0.45, 0.60) * doux(R, 60, 150))[..., None] - 0.05)
    p = arme(rendu, -14, 432, 4); m = p[..., 3]
    ombre = flou(np.roll(np.roll(grossir(m, 8), 14, 0), 6, 1), 9); a = a * (1 - 0.55 * ombre[..., None])
    c = np.clip(flou(grossir(m, 7), 1), 0, 1)[..., None]; a = a * (1 - c) + c * 0.985
    # arme éclaircie d'un rien : à petite taille elle doit rester lisible (couleurs de rendu prémultipliées)
    a = a * (1 - m[..., None]) + np.clip(p[..., :3] * 1.10, 0, 1)
    # les trois couleurs de la palette
    for i, k in enumerate(("corps", "crosse", "accent")):
        d = np.hypot(cx - (i - 1) * 50, cy - 186)
        a = a * (1 - doux(22 - d, -0.7, 0.7)[..., None]) + 0.985 * doux(22 - d, -0.7, 0.7)[..., None]
        q = doux(17 - d, -0.7, 0.7)[..., None]; a = a * (1 - q) + n(f[k]) * q
    ecrire(a, sortie)


if __name__ == "__main__":
    n = 0
    for b in ORDRE:
        for f in json.load(open(os.path.join(ICI, b, "fiche_%s.json" % b), encoding="utf-8")) if os.path.exists(os.path.join(ICI, b, "fiche_%s.json" % b)) else []:
            if len(sys.argv) > 1 and f["id"] not in sys.argv[1:]:
                continue
            v = "_profil.png"
            icone(f, os.path.join(CACHE, "rendus", f["id"] + v), os.path.join(SOR, f["id"] + ".png")); n += 1
    F = sorted(x for x in os.listdir(SOR) if x.endswith(".png") and not x.startswith("_")); C = 12; q = 168
    pl = np.zeros((math.ceil(len(F) / C) * q, C * q, 3), np.float32) + 0.12
    for i, x in enumerate(F):
        r = oiio.ImageBufAlgo.resize(oiio.ImageBuf(os.path.join(SOR, x)), roi=oiio.ROI(0, 160, 0, 160, 0, 1, 0, 3)).get_pixels(oiio.FLOAT)
        pl[(i // C) * q + 4:(i // C) * q + 164, (i % C) * q + 4:(i % C) * q + 164] = r
    ecrire(pl, os.path.join(CACHE, "icones_planche.png")); print(n, "icônes")
