# -*- coding: utf-8 -*-
"""
ANDROMEDA : LE BANC DE LA TENUE. Pose les contours de formes_andromeda.py dans la caméra du jeu, par-dessus la capture du user (numpy seul, 2 s).
  python.exe -I -B banc_tenue.py <sortie.png>     la sortie va dans le dossier PRIVÉ : la capture ne doit jamais entrer dans le dépôt.
"""
import os, sys, math
sys.dont_write_bytecode = True
import numpy as np
import OpenImageIO as oiio
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [ICI, os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "docs", "couteaux"))]
import formes_andromeda as Fo
import silhouettes as Si
J = Si.J
PRIVE = r"C:\Users\User\Documents\SixShots_fichiers_prives\skins_v2"
LOOK = -J.COUDE
D_ = J.unit(np.cross(LOOK, [0, 1, 0]))
BRAS = np.array([D_, np.cross(D_, LOOK), -LOOK])        # lignes : droite, haut, vers le coude (repère caméra)
LO, HI = np.array([-0.48, -0.465, -0.5]), np.array([0.48, 0.465, 12.0])


def lire(f):
    return np.asarray(oiio.ImageBuf(f).get_pixels(oiio.FLOAT))[..., :3]


def ecrire(a, f):
    a = np.ascontiguousarray(np.clip(a, 0, 1).astype(np.float32))
    b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], oiio.UINT8))
    b.set_pixels(oiio.ROI(), a)
    assert b.write(f)


def capture():
    """la capture est le bas d'un écran 1920 x 1080 (le réticule y est à 188 px du haut : 540 - 352)"""
    r = lire(os.path.join(PRIVE, "reference", "karambit_tenue.png"))
    im = np.full((1080, 1920, 3), 0.25, np.float32)
    im[1080 - r.shape[0]:, :r.shape[1]] = r
    return im


def ecran(p):
    """(u, v, w) -> pixels 1920 x 1080"""
    q, _ = Si.projeter(Si.vers_camera(Fo.vers_modele(p)))
    return q


def dans_bras(p, marge=0.0):
    """points (u, v, w) dans la boîte du bras"""
    q = (Si.vers_camera(Fo.vers_modele(p)) - J.GRIP) @ BRAS.T
    return np.all((q > LO + marge) & (q < HI - marge), -1)


def caches(p):
    """points (u, v, w) cachés par le bras"""
    c = Si.vers_camera(Fo.vers_modele(p))
    o, d = BRAS @ (-J.GRIP), c @ BRAS.T
    with np.errstate(divide="ignore", invalid="ignore"):
        a, b = (LO - o) / d, (HI - o) / d
    t0, t1 = np.max(np.minimum(a, b), -1), np.min(np.maximum(a, b), -1)
    return (t0 < t1) & (t0 < 0.9995) & (t1 > 0)


def trait(im, P, c, cach=None, e=2):
    for i in range(len(P) - 1):
        if cach is not None and (cach[i] or cach[i + 1]):
            if i % 4 > 1:
                continue
            k, ep = np.array(c) * 0.5, 1
        else:
            k, ep = c, e
        n = int(max(np.abs(P[i + 1] - P[i]).max() * 2, 1)) + 1
        for t in np.linspace(0, 1, n):
            x, y = (P[i] + (P[i + 1] - P[i]) * t).astype(int)
            if 0 <= x < 1918 and 0 <= y < 1078:
                im[y:y + ep, x:x + ep] = k


def cercle(r, axe=None, n=96):
    a = np.linspace(0, 2 * math.pi, n + 1)
    if axe is None:
        return np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1)
    e1 = Fo.norme(np.cross([0, 1.0, 0], axe))
    e2 = np.cross(axe, e1)
    return r * (np.cos(a)[:, None] * e1 + np.sin(a)[:, None] * e2)


def plan(p):
    return np.concatenate([p, np.zeros((len(p), 1))], 1)


if __name__ == "__main__":
    im = capture() * 0.75
    c = np.array([J.GRIP + BRAS.T @ np.array([x, y, z]) for x in (-.48, .48) for y in (-.465, .465) for z in (-.5, 2.35)])
    q, _ = Si.projeter(c)
    for a in range(8):
        for b in range(a + 1, 8):
            if bin(a ^ b).count("1") == 1:
                trait(im, q[[a, b]], (1, 0, 0))
    s = np.linspace(0, 1, 120)
    T, D, _, _ = Fo.lame_bords(s)
    formes = {"anneau": (cercle(Fo.R_EXT), (1, .8, .2)), "trou": (cercle(Fo.R_INT), (1, .8, .2)), "orbite": (cercle(Fo.R_ORBITE, Fo.AXE_ORBITE), (1, 1, 1)),
              "tranchant": (plan(T), (.3, .1, 1)), "dos": (plan(D), (1, .1, .8)), "talon": (plan(np.stack([T[0], D[0]])), (1, .1, .8)), "manche": (plan(Fo.MANCHE), (0, 0, 0))}
    for n, (p, k) in formes.items():
        h = caches(p)
        trait(im, ecran(p), k, h)
        e = ecran(p)
        print("%-10s x %5.0f..%5.0f  y %5.0f..%5.0f   caché %3.0f %%   dans le bras %3.0f %%" % (n, e[:, 0].min(), e[:, 0].max(), e[:, 1].min(), e[:, 1].max(), 100 * h.mean(), 100 * dans_bras(p).mean()))
    for n, p in (("centre anneau", (0, 0, 0)), ("talon", (*Fo.mediane(0)[0], 0)), ("pointe", (*Fo.mediane(1)[0], 0))):
        e = ecran(np.array([p], float))[0]
        print("%-14s %5.1f %% x  %5.1f %% y" % (n, e[0] / 19.2, e[1] / 10.8))
    print("capture : centre anneau 58.6 / 68.2   talon (bas de la garde) 75.9 / 77.6   pointe 73.6 / 58.9")
    ecrire(im[540:, 860:1660], sys.argv[1])
