# -*- coding: utf-8 -*-
"""
ANDROMEDA v3 : LE BANC DE LA TENUE. La référence du user posée dans le plan du couteau, vue par la caméra du jeu, avec le bras (numpy seul, quelques secondes).
  python.exe -I -B banc_tenue.py <sortie.png> [echelle,tilt,pente,x,y,z ...]      la sortie va dans le dossier PRIVÉ : c'est la photo.
"""
import os, sys, math
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "docs", "couteaux"))]
import formes_andromeda as Fo
import silhouettes as Si
J = Si.J
LOOK = -J.COUDE
D_ = J.unit(np.cross(LOOK, [0, 1, 0]))
BRAS = np.array([D_, np.cross(D_, LOOK), -LOOK])        # lignes : droite, haut, vers le coude (repère caméra)
LO, HI = np.array([-0.48, -0.465, -0.5]), np.array([0.48, 0.465, 12.0])
CAM = np.stack([-J.RX, J.RZ, J.RY])                      # lignes : axes du modèle, dans la caméra


def ecran(p):
    """(u, v, w) -> pixels 1920 x 1080"""
    q, _ = Si.projeter(Si.vers_camera(Fo.vers_modele(p)))
    return q


def dans_bras(p, marge=0.0):
    q = (Si.vers_camera(Fo.vers_modele(p)) - J.GRIP) @ BRAS.T
    return np.all((q > LO + marge) & (q < HI - marge), -1)


def bras_rayon(d):
    """profondeur (t le long du rayon d, repère caméra) où le bras commence, et la face touchée"""
    o = BRAS @ (-J.GRIP)
    k = d @ BRAS.T
    with np.errstate(divide="ignore", invalid="ignore"):
        a, b = (LO - o) / k, (HI - o) / k
    mi = np.minimum(a, b)
    t0, t1 = mi.max(-1), np.maximum(a, b).min(-1)
    return np.where((t0 < t1) & (t1 > 0), t0, np.inf), mi.argmax(-1)


def image(photo, R, regl, cadre=(820, 420, 1620, 1000), k=1):
    """la vue du jeu, avec la référence en guise de couteau"""
    e, tilt, pente, x, y, z = regl
    B, C = Fo.base(tilt, pente), np.array([x, y, z])
    g, h, dr, b = cadre
    X, Y = np.meshgrid((np.arange((dr - g) * k) + .5) / k + g, (np.arange((b - h) * k) + .5) / k + h)
    f = 540 / J.TAN
    d = np.stack([(X - 960) / f, -(Y - 540) / f, -np.ones_like(X)], -1)
    tb, face = bras_rayon(d)
    im = np.ones(X.shape + (3,), np.float32) * np.array((0.80, 0.74, 0.62))
    im[np.isfinite(tb)] = np.array([(0.66, 0.45, 0.34), (0.88, 0.63, 0.49), (0.8, 0.55, 0.42)])[face[np.isfinite(tb)]]
    o = -J.MAIN @ CAM.T - C                              # l'oeil, dans le modèle, depuis le centre de l'anneau
    dm = d @ CAM.T
    t = -(o @ B[2]) / (dm @ B[2])
    p = o + dm * t[..., None]
    uv = np.stack([p @ B[0], p @ B[1]], -1) / e
    px = R.vers_photo(uv)
    c = R.prendre(photo, px[..., 0], px[..., 1])
    m = (px > 1).all(-1) & (px < 1999).all(-1) & (c[..., 3] > 0.5) & (t < tb)
    im[m] = c[m][:, :3]
    return im


def photo_detouree():
    import relever as R
    im = R.lire(R.PHOTO)[..., :3]
    G = im[..., 1]
    a = (R.flou(G, 1) < 0.72) | (R.flou(np.maximum(im[..., 0], im[..., 2]) - G, 1) > 0.12)
    return np.concatenate([im, a[..., None].astype(np.float32)], -1), R


if __name__ == "__main__":
    P, R = photo_detouree()
    L = [tuple(float(v) for v in a.split(",")) for a in sys.argv[2:]] or [(Fo.ECHELLE, Fo.TILT, Fo.PENTE, *Fo.CENTRE)]
    I = []
    for r in L:
        im = image(P, R, r)
        im[540 - 420:541 - 420, :60] = 0
        for n, q in (("anneau", (0, 0)), ("pointe", R.vers_uv((1948.5, 278.5))), ("garde", R.vers_uv((690, 640)))):
            B, C = Fo.base(r[1], r[2]), np.array(r[3:])
            m = C + np.array([q[0] * r[0], q[1] * r[0], 0]) @ B
            e, _ = Si.projeter(Si.vers_camera(m))
            print("%-7s %5.1f %% x  %5.1f %% y" % (n, e[0] / 19.2, e[1] / 10.8), end="   ")
        print(r)
        I.append(im)
    while len(I) % 2 and len(I) > 1:
        I.append(I[-1] * 0)
    n = 2 if len(I) > 1 else 1
    assert "fichiers_prives" in sys.argv[1] or "scratchpad" in sys.argv[1], "la photo ne sort pas du dossier privé"
    R.ecrire(np.concatenate([np.concatenate(I[i:i + n], 1) for i in range(0, len(I), n)], 0), sys.argv[1])
