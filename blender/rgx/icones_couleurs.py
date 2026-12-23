# -*- coding: utf-8 -*-
"""Icônes des 4 couleurs du RGX (512x512) :  python.exe -I icones_couleurs.py  -> icones/RGX_<couleur>.png
Les rendus rgx/rendus/rgx_chroma_*.png, posés dans un halo de leur couleur (le fond du rendu est uni : on le fond dans le nôtre)."""
import os, numpy as np, OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__)); T = 512
yy, xx = np.mgrid[0:T, 0:T].astype(np.float32); cx, cy = xx - 256, yy - 256; R = np.hypot(cx, cy)
doux = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
for src, nom, c in (("ROUGE", "Crimson", (255, 52, 62)), ("BLEU", "Cobalt", (48, 128, 255)), ("OR", "Gold", (255, 186, 44)), ("VIOLET", "Violet", (166, 70, 255))):
    c = np.array(c, np.float32) / 255
    b = oiio.ImageBuf(os.path.join(ICI, "rendus", "rgx_chroma_%s.png" % src)); w, h = b.spec().width, b.spec().height
    L = 540; H = int(h * L / w)
    p = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, L, 0, H, 0, 1, 0, 3), filtername="lanczos3").get_pixels(oiio.FLOAT)[..., :3]
    fond = p[2:30, L - 60:L - 4].mean((0, 1)); x0, y0 = 22, (T - H) // 2 + 4   # l'arme est à gauche dans le rendu : on la recentre
    toile = np.zeros((T, T, 3), np.float32) + fond
    toile[y0:y0 + H, x0:T] = p[:, :T - x0]
    m = np.zeros((T, T), np.float32); m[y0:y0 + H, x0:T] = 1
    bord = np.minimum.reduce([yy - y0, y0 + H - 1 - yy, xx - x0 + 12, np.full_like(xx, 99)]); m *= doux(bord, 0, 26)
    ecart = np.clip((toile - fond) * m[..., None], -1, 1)                       # ce que le rendu ajoute à son fond
    ray = 0.5 + 0.5 * np.cos(np.arctan2(cy, cx) * 12 + 0.4)
    a = c * (0.52 * (1 - doux(R, 10, 300)))[..., None] + np.array([0.03, 0.035, 0.06]) * 1.0
    a = a * (1 + 0.20 * (doux(ray, 0.45, 0.6) * doux(R, 60, 150))[..., None])
    # l'arme elle-même (sombre) garde ses noirs : masque = là où le rendu n'est pas son fond, bouché et adouci
    k = (np.abs(ecart).max(-1) > 0.022).astype(np.float32)
    k = oiio.ImageBufAlgo.median_filter(oiio.ImageBuf(np.ascontiguousarray(np.repeat(k[..., None], 3, 2))), 5, 5).get_pixels(oiio.FLOAT)
    g = oiio.ImageBufAlgo.erode(oiio.ImageBufAlgo.dilate(oiio.ImageBuf(np.ascontiguousarray(k)), 13, 13), 13, 13)
    g = oiio.ImageBufAlgo.convolve(g, oiio.ImageBufAlgo.make_kernel("gaussian", 3, 3)).get_pixels(oiio.FLOAT)
    a = a * (1 - g) + np.clip(toile * 1.35 + 0.01, 0, 1) * g
    anneau = doux(R, 236, 240) * (1 - doux(R, 246, 250)); a = a * (1 - anneau[..., None]) + c * anneau[..., None]
    os.makedirs(os.path.join(ICI, "icones"), exist_ok=True)
    o = oiio.ImageBuf(oiio.ImageSpec(T, T, 3, oiio.UINT8)); o.set_pixels(oiio.ROI(), np.ascontiguousarray(np.clip(a, 0, 1).astype(np.float32))); o.write(os.path.join(ICI, "icones", "RGX_%s.png" % nom))
