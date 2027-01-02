# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff BLACKTHORN : LES COLLISIONS sans Blender (segments contre triangles). Mêmes poses que verifier_blackthorn.py : détente, chien, barillet, grue. python.exe -I -B controle_numpy.py"""
import os, sys, math
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import formes_blackthorn as F
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def tourne(P, c, axe, a):
    """main droite, degrés, autour de X ou Y"""
    a = math.radians(a)
    k, s = math.cos(a), math.sin(a)
    Q = P - np.array(c)
    x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    R = np.stack([x, k * y - s * z, s * y + k * z], -1) if axe == "X" else np.stack([k * x + s * z, y, -s * x + k * z], -1)
    return R + np.array(c)


def coupe(A, B):
    """nombre de rencontres entre les arêtes de A et les triangles de B, et inversement ; + un point"""
    n, pt = 0, None
    for S, T in ((A, B), (B, A)):
        E = np.concatenate([S[:, [0, 1]], S[:, [1, 2]], S[:, [2, 0]]])
        lo, hi = T.min((0, 1)), T.max((0, 1))
        E = E[np.all((E.max(1) > lo) & (E.min(1) < hi), 1)]
        lo, hi = (E.min((0, 1)), E.max((0, 1))) if len(E) else (0, 0)
        if not len(E):
            continue
        T = T[np.all((T.max(1) > lo) & (T.min(1) < hi), 1)]
        if not len(T):
            continue
        el, eh, tl, th = E.min(1), E.max(1), T.min(1), T.max(1)
        for i in range(0, len(E), 400):
            m = np.all((el[i:i + 400, None] < th[None]) & (eh[i:i + 400, None] > tl[None]), -1)
            a, b = np.nonzero(m)
            if not len(a):
                continue
            p, d = E[i + a, 0], E[i + a, 1] - E[i + a, 0]
            v0, e1, e2 = T[b, 0], T[b, 1] - T[b, 0], T[b, 2] - T[b, 0]
            h = np.cross(d, e2)
            det = np.sum(e1 * h, 1)
            det = np.where(np.abs(det) < 1e-9, np.inf, det)
            s = p - v0
            u = np.sum(s * h, 1) / det
            q = np.cross(s, e1)
            v = np.sum(d * q, 1) / det
            t = np.sum(e2 * q, 1) / det
            k = (u > 0) & (v > 0) & (u + v < 1) & (t > 0) & (t < 1)
            if k.any():
                n += int(k.sum())
                pt = (p[k] + d[k] * t[k][:, None]).mean(0).round(0)
    return n, pt


if __name__ == "__main__":
    D = np.load(os.path.join(ICI, "_cache", "libre.npz"))
    noms = [str(x) for x in D["pieces"]]
    P = {n: D["pos"][D["piece"] == i].astype(np.float64) for i, n in enumerate(noms)}
    fixes = ["Corps_Carcasse", "Corps_Canon", "Corps_Crosse"]
    bar = [n for n in noms if n.startswith("Barillet")]
    Ba = np.concatenate([P[n] for n in bar])
    C = (0.0, -18.5, F.ZC)
    err = []

    def voir(nom, M, contre):
        for f in contre:
            n, pt = coupe(M, P[f] if isinstance(f, str) else f)
            if n:
                err.append("%s / %s : %d, vers %s" % (nom, f if isinstance(f, str) else "barillet", n, pt))
    for a in (0, 9, 18, 26):
        voir("détente %d" % a, tourne(P["Detente"], F.AXE_DETENTE, "X", a), fixes + [P["Barillet"]])
    for a in (0, 8, 16, 24, 28):
        voir("chien %d" % a, tourne(P["Chien"], F.AXE_CHIEN, "X", -a), fixes + [Ba])
    for a in (0, 15, 30, 45):
        voir("barillet tourné %d" % a, tourne(Ba, C, "Y", -a), fixes + ["Chien", "Detente"])
    for a in range(0, 81, 8):
        voir("barillet ouvert %d" % a, tourne(Ba, F.AXE_GRUE, "Y", a), fixes + ["Chien", "Detente"])
        voir("grue %d" % a, tourne(P["Grue"], F.AXE_GRUE, "Y", a), fixes + ["Chien", "Detente"])
    Bi = P["Baionnette"]
    autres = np.concatenate([P[n] for n in noms if n not in fixes + ["Baionnette"]])
    for a in np.append(np.arange(0, F.OUV, 5.0), F.OUV):
        voir("baïonnette %.0f" % a, tourne(Bi, (0, *F.PIV), "X", -a), fixes + [autres])
    for a in range(0, 81, 20):                                      # barillet ouvert, baïonnette à tous les angles
        q = np.concatenate([tourne(Ba, F.AXE_GRUE, "Y", a), tourne(P["Grue"], F.AXE_GRUE, "Y", a)])
        for b in range(0, 186, 15):
            voir("barillet ouvert %d, baïonnette %d" % (a, b), tourne(Bi, (0, *F.PIV), "X", -b), [q])
    print("COLLISIONS :", "aucune" if not err else len(err))
    for e in err:
        print("  -", e)
