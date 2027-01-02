"""Relevé du karambit ANDROMEDA, étape 1 : masques (ciel / couteau / main / bras) de chaque image de la vidéo.
  python -I -B masques.py <dossier de travail> : lit <dossier>/f/<clip>/%04d.png (extraites par ffmpeg), écrit <dossier>/masques_<clip>.npz
Le fond (ciel, nuages) ne bouge pas : il est pris sur les images vides du coup 1 (26 à 43)."""
import OpenImageIO as oiio, numpy as np, glob, os, sys
CLIPS = ("sortie", "inspection", "coup1", "coup2")
def lire(f): return oiio.ImageBuf(f).get_pixels(oiio.UINT8)[..., :3]
def fond(W): return np.median(np.stack([lire("%s/f/coup1/%04d.png" % (W, n)) for n in range(27, 44, 2)]), axis=0)
def dilate(m, k=1):
    for _ in range(k):
        n = m.copy(); n[1:] |= m[:-1]; n[:-1] |= m[1:]; n[:, 1:] |= m[:, :-1]; n[:, :-1] |= m[:, 1:]; m = n
    return m
def erode(m, k=1): return ~dilate(~m, k)
def classer(im, bg):
    """0 ciel, 1 couteau (gris ou noir), 2 main (gant), 3 bras (peau), 4 incertain (gris clair : lame au soleil ou liseré du gant)"""
    I = im.astype(np.float32); d = abs(I - bg).max(2); fg = d > 22; fg[:75, :240] = False
    fg = dilate(erode(fg, 1), 1)
    r, g, b = I[..., 0], I[..., 1], I[..., 2]; v = I.max(2); s = v - I.min(2)
    c = np.zeros(im.shape[:2], np.uint8); c[fg] = 2
    gris = fg & (s < np.where(v > 120, 34, 18 + 0.05 * v)) & (r - b < np.where(v > 120, 30, 16))
    c[gris & (v < 120)] = 1; c[gris & (v >= 120)] = 4
    c[fg & (v < 42) & (r - b < 14)] = 1
    peau = fg & (r > 105) & (r - b > 32) & (r - b < 105) & (g - b > 8) & (r - g < 62)
    c[peau] = 3
    return c
if __name__ == "__main__":
    W = sys.argv[1]; bg = fond(W)
    for v in CLIPS:
        F = sorted(glob.glob("%s/f/%s/*.png" % (W, v))); M = np.stack([classer(lire(f), bg) for f in F])
        np.savez_compressed("%s/masques_%s.npz" % (W, v), m=M); print(v, M.shape, [(M == k).mean().round(4) for k in range(5)])
