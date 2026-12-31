# -*- coding: utf-8 -*-
"""ICÔNES DE PRODUIT des couleurs de couteaux (512x512) : python -I -B icones.py [<id> ...]  -> icones/<id>.png (et _cache/icones_planche.png)
Même autocollant que blender/couleurs/icones_produits.py (contour blanc, ombre, rayons de la teinte des lueurs, trois points de la palette), dont on
reprend le dessin. Seule la pose change : le couteau de la vue « icone » (rendre.py), centré et agrandi au plus juste dans le rond que montre Roblox."""
import math, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.path.join(os.path.dirname(os.path.dirname(ICI)), "couleurs")]
import icones_produits as Ic                                    # lecture seule
from outils_couleurs import np, oiio, ecrire                 # (jamais « import * » : il remplacerait ICI, et on écrirait chez les autres)
from fiches import FICHES
RAYON, MONTE = 216, 20                                          # le couteau tient dans ce rayon, monté de 20 px (la place des trois points)
POSE = {"BigCatch": (190, 40)}                                  # (la lame courbe passe en bas : plus petit, plus haut)
T = Ic.T


def arme(f, angle, larg, dy):
    """le rendu carré -> centré sur son plus petit cercle, réduit ou agrandi pour tenir dans RAYON"""
    b = oiio.ImageBuf(f)
    p = b.get_pixels(oiio.FLOAT)
    y, x = np.nonzero(p[..., 3] > 0.3)
    c = np.array([x.mean(), y.mean()])
    for i in range(400):                                        # plus petit cercle, par pas décroissants vers le point le plus loin
        k = np.argmax((x - c[0]) ** 2 + (y - c[1]) ** 2)
        c += (np.array([x[k], y[k]]) - c) * 0.5 / (i + 2)
    k = RAYON / np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2).max()
    n = int(round(p.shape[1] * k))
    q = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, n, 0, n, 0, 1, 0, 4), filtername="lanczos3").get_pixels(oiio.FLOAT)
    g = np.zeros((3 * T, 3 * T, 4), np.float32)
    x0, y0 = int(round(1.5 * T - c[0] * k)), int(round(1.5 * T - MONTE - c[1] * k))
    g[y0:y0 + n, x0:x0 + n] = q
    return np.clip(g[T:2 * T, T:2 * T], 0, 1)


Ic.arme = arme
if __name__ == "__main__":
    faites = []
    for f in FICHES:
        i = f["base"] + "_" + f["cle"]
        r = os.path.join(ICI, "_cache", "rendus", i, f["base"] + "_Icone.png")
        if (len(sys.argv) > 1 and i not in sys.argv[1:]) or not os.path.exists(r):
            continue
        g = dict(f, effets=dict(f["effets"]))
        if f.get("fond_icone"):                                 # quand la lueur a la teinte du couteau, le fond prend une autre teinte de la palette
            g["effets"]["principal"], g["effets"]["sombre"] = f["fond_icone"]
        s = os.path.join(ICI, "icones", i + ".png")
        RAYON, MONTE = POSE.get(f["base"], (216, 20))
        Ic.icone(g, r, s)
        faites.append(s)
    pl = np.zeros((max(1, math.ceil(len(faites) / 4)) * 264, 4 * 264 + 4 * 72, 3), np.float32) + 0.12
    for j, s in enumerate(faites):
        for q, x, y in ((256, (j % 4) * 336, 4), (64, (j % 4) * 336 + 264, 4)):
            r = oiio.ImageBufAlgo.resize(oiio.ImageBuf(s), roi=oiio.ROI(0, q, 0, q, 0, 1, 0, 3)).get_pixels(oiio.FLOAT)
            yy, xx = np.mgrid[0:q, 0:q] - q / 2 + 0.5
            m = (np.hypot(yy, xx) < q / 2)[..., None]                                  # le rond de Roblox
            z = pl[(j // 4) * 264 + y:(j // 4) * 264 + y + q, x:x + q]
            z[:] = r * m + z * (1 - m)
    ecrire(pl, os.path.join(ICI, "_cache", "icones_planche.png"))
    print(len(faites), "icônes")
