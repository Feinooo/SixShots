# -*- coding: utf-8 -*-
"""Le crâne de CURSED TREASURE : UN dessin (front fuyant, arcades sévères, orbites en amande inclinées, dents serrées), en trois usages :
relief à plat (doublon, plaque de serrure), volume (le Capitaine), silhouette 2D (textures). Hauteur 1,0, centre (0, 0), z vers le haut.
Aucune référence à un pavillon, un film ou un jeu : ni tibias croisés, ni sourire, ni cache-oeil."""
import math

# demi-dessin (x >= 0) : contour, orbite, nez, bouche
CONTOUR = [(0, .500), (.150, .480), (.272, .404), (.338, .286), (.348, .150), (.318, .024), (.336, -.072), (.296, -.170), (.222, -.234), (.208, -.372), (.128, -.482), (0, -.500)]
ORBITE = [(.046, .008), (.118, .078), (.232, .098), (.292, .034), (.272, -.074), (.170, -.126), (.070, -.082)]
FOND = [(.074, .004), (.130, .054), (.222, .070), (.264, .026), (.248, -.056), (.166, -.100), (.090, -.064)]
NEZ = [(0, -.056), (.026, -.104), (.054, -.184), (.024, -.206), (0, -.186)]
NEZ_F = [(0, -.092), (.017, -.124), (.034, -.174)]
DENTS_Z = (-.270, -.326, -.380)
DENTS_X = (0, .050, .100, .148)


def relief(N, H, cx=0.0, cz=0.0, ech=1.0, base=0.0, dents=True, serrure=None, sombre=.16):
    """Ajoute le crâne à une Nappe. H = hauteur du relief ; renvoie le contour (pour percer / colorier). Le pied du contour est à `base`."""
    P = lambda x, z, h, k: (cx + x * ech, cz + z * ech, base + H * h, k)
    C = CONTOUR

    def sym(pts, h, k):
        """ligne ouverte, en miroir ; h, k : valeur ou liste."""
        q = [P(x, z, h[i] if isinstance(h, (list, tuple)) else h, k[i] if isinstance(k, (list, tuple)) else k) for i, (x, z) in enumerate(pts)]
        N.ligne(q)
        N.ligne([(2 * cx - a, b, hh, kk) for a, b, hh, kk in q])

    def symf(pts, h, k):
        q = [P(x, z, h[i] if isinstance(h, (list, tuple)) else h, k[i] if isinstance(k, (list, tuple)) else k) for i, (x, z) in enumerate(pts)]
        N.ligne(q, True)
        N.ligne([(2 * cx - a, b, hh, kk) for a, b, hh, kk in q], True)
    sym(C, 0, .42)
    # flanc du crâne : monte vite, puis s'arrondit
    sym([(0, .456), (.132, .436), (.236, .368), (.292, .268), (.302, .160)], .62, 1.05)
    sym([(0, .300), (.120, .285), (.205, .215)], [1.0, .97, .86], 1.12)
    # arcade : une seule ligne sévère, basse au milieu, haute dehors
    sym([(0, .084), (.048, .070), (.124, .130), (.256, .152)], [.86, .96, 1.02, .82], [.95, 1.22, 1.32, 1.15])
    symf(ORBITE, [.84, .84, .70, .58, .66, .74, .80], [.66, .60, .60, .75, 1.15, 1.18, .95])
    symf(FOND, .16, sombre)
    # pommette
    sym([(.314, -.058), (.284, -.146), (.196, -.194)], [.42, .62, .74], [1.1, 1.3, 1.15])
    if serrure:                                                    # le nez devient un trou de serrure
        N.ligne([P(x, z, .86, 1.25) for x, z in serrure[0]], True)
        N.ligne([P(x, z, .10, .12) for x, z in serrure[1]], True)
    else:
        sym(NEZ, [1.0, .92, .80, .84, .90], [1.3, 1.2, 1.15, 1.2, 1.1])
        sym(NEZ_F, .22, sombre)
        N.ligne([P(-.034, -.174, .22, sombre), P(.034, -.174, .22, sombre)])
    # dents serrées : creux sombres entre les dents, une ligne de contact ; menton
    x = DENTS_X
    if dents:
        zs = DENTS_Z
        dem = [0]
        for a, b in zip(x, x[1:]):
            dem += [(a + b) / 2, b]
        for r, (z, hc, hg, kc, kg) in enumerate(((zs[0], .84, .80, 1.12, .66), (zs[1], .62, .56, .46, .20), (zs[2], .76, .72, 1.05, .60))):
            N.ligne([P(s * d, z + .10 * d * d * (1 if r == 0 else .4), (hg if i % 2 == 0 else hc) - 1.6 * d * d, kg if i % 2 == 0 else kc) for s, i, d in [(-1, i, d) for i, d in reversed(list(enumerate(dem)))] + [(1, i, d) for i, d in list(enumerate(dem))[1:]]])
    else:
        for z, h, k, kg in ((DENTS_Z[0], .80, 1.1, .7), (DENTS_Z[1], .50, .34, .14), (DENTS_Z[2], .72, 1.0, .6)):
            N.ligne([P(s, z, h - 1.6 * s * s, kg if i % 2 else k) for i, s in enumerate((-.148, -.104, -.052, 0, .052, .104, .148))])
    sym([(0, -.440), (.092, -.430), (.180, -.386)], [.74, .64, .42], [1.25, 1.15, 1.0])
    d = [(cx + a * ech, cz + b * ech) for a, b in C]
    return d + [(2 * cx - a, b) for a, b in reversed(d[1:-1])]


# ------------------------------------------------ le volume (numpy) : y = profondeur, -y = devant
def volume(X, Y, Z, creux=True):
    import numpy as np
    x = np.abs(X)
    sg = np.sqrt

    def ell(c, r, a=0.0, b=0.0):
        """a : inclinaison dans le plan (x, z) ; b : dans le plan (y, z). degrés"""
        px, py, pz = x - c[0], Y - c[1], Z - c[2]
        if a:
            k, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            px, pz = px * k + pz * s, -px * s + pz * k
        if b:
            k, s = math.cos(math.radians(b)), math.sin(math.radians(b))
            py, pz = py * k + pz * s, -py * s + pz * k
        k0 = sg((px / r[0]) ** 2 + (py / r[1]) ** 2 + (pz / r[2]) ** 2)
        k1 = sg((px / r[0] ** 2) ** 2 + (py / r[1] ** 2) ** 2 + (pz / r[2] ** 2) ** 2)
        return k0 * (k0 - 1) / np.maximum(k1, 1e-6)

    def cap(a, b, ra, rb=None):
        rb = ra if rb is None else rb
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (Y - a[1]) * d[1] + (Z - a[2]) * d[2]) / d.dot(d), 0, 1)
        return sg((x - a[0] - d[0] * t) ** 2 + (Y - a[1] - d[1] * t) ** 2 + (Z - a[2] - d[2] * t) ** 2) - (ra + (rb - ra) * t)

    def u(a, b, k):
        h = np.maximum(k - np.abs(a - b), 0) / k
        return np.minimum(a, b) - h * h * k / 4

    def moins(a, b, k):
        return -u(-a, b, k)
    d = ell((0, .085, .190), (.318, .410, .318))                                   # crâne
    d = u(d, ell((0, -.170, .150), (.232, .205, .215)), .12)                        # front
    d = u(d, ell((0, -.100, -.080), (.240, .235, .235)), .08)                       # face
    d = u(d, cap((.030, -.352, .040), (.150, -.336, .110), .046, .046), .045)       # arcades : sévères, basses au milieu
    d = u(d, cap((.150, -.336, .110), (.296, -.196, .128), .046, .040), .045)
    d = u(d, cap((.296, -.196, .128), (.318, -.140, -.030), .034, .034), .04)       # bord externe de l'orbite
    d = u(d, cap((.150, -.318, -.146), (.300, -.180, -.082), .044, .050), .05)      # pommette
    d = u(d, cap((.296, -.180, -.082), (.322, .060, -.040), .042, .036), .05)       # arcade zygomatique
    d = u(d, ell((0, -.246, -.205), (.150, .124, .130)), .06)                       # maxillaire
    d = u(d, cap((0, -.352, .030), (0, -.392, -.070), .034, .026), .035)            # os du nez
    mand = ell((0, -.262, -.436), (.118, .086, .066))                               # menton carré
    mand = u(mand, cap((.080, -.268, -.440), (.226, .010, -.322), .052, .050), .05)
    mand = u(mand, cap((.226, .010, -.322), (.262, .062, -.070), .046, .038), .05)
    d = u(d, mand, .035)
    d = moins(d, ell((.392, -.130, .040), (.074, .150, .130)), .06)                 # tempes
    d = moins(d, ell((.262, -.150, -.232), (.086, .150, .082), -18), .06)           # joues creuses
    if not creux:                                                  # surface avant perçage : sert à peindre la profondeur
        return d
    d = moins(d, ell((.160, -.330, -.004), (.108, .190, .082), 17), .022)           # orbites en amande, inclinées
    d = moins(d, ell((.030, -.400, -.150), (.030, .110, .062), 12), .014)           # nez : un coeur renversé
    d = moins(d, ell((0, -.400, -.104), (.026, .100, .048)), .014)
    bo = np.maximum(np.maximum(np.abs(Z + .318) - .082, x - .150), Y + .250)        # logement des dents
    d = moins(d, bo, .016)
    return d
