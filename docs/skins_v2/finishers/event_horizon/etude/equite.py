# -*- coding: utf-8 -*-
"""
L'équité, calculée : un adversaire derrière (ou devant) le finisher reste-t-il visible ?
    python.exe -I -B equite.py <scene.json> [<scene.json> ...]
Pour chaque instant et chaque place possible d'un adversaire (de 3 à 40 studs derrière la victime, décalé de -6 à 6), on tire 27 rayons de la
caméra vers son corps et on additionne l'opacité de tout ce que le finisher met devant (images, bille, objets pleins, particules).
Caché = les trois quarts du corps derrière plus de 60 % d'opacité. « En plus » : sans compter les places que la victime, debout, cachait déjà.
"""
import json
import os
import sys
import numpy as np
import OpenImageIO as oiio

MON = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FICHIERS = {"galaxie": "MW_Galaxie", "disque": "EH_Disque", "lentille": "EH_Lentille", "onde": "EH_Onde", "etoile": "AN_Etoile", "semis": "AN_Semis", "trait": "MW_Trait"}
_im = {}


def alpha(nom, u, v):
    if nom not in _im:
        _im[nom] = oiio.ImageBuf(os.path.join(MON, FICHIERS[nom] + ".png")).get_pixels(oiio.FLOAT)[..., 3]
    a = _im[nom]
    h, l = a.shape
    dans = (abs(u) < .5) & (abs(v) < .5)
    x, y = np.clip(((u + .5) * l).astype(int), 0, l - 1), np.clip(((.5 - v) * h).astype(int), 0, h - 1)
    return np.where(dans, a[y, x], 0)


def boite(o, d, cf, taille, ronde):
    R = np.array(cf[3:]).reshape(3, 3)
    p, q = (o - np.array(cf[:3])) @ R / (np.array(taille) / 2), d @ R / (np.array(taille) / 2)
    if ronde:
        a, b, c = (q * q).sum(1), q @ p, p @ p - 1
        return (b * b - a * c > 0) & (-b > 0) & (-b / a < 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        t1, t2 = (-1 - p) / q, (1 - p) / q
    t0, t3 = np.minimum(t1, t2).max(1), np.maximum(t1, t2).min(1)
    return (t0 < t3) & (t3 > 0) & (t0 < 1)


def un(f):
    D = json.load(open(f, encoding="utf-8"))
    o = np.array(D["camera"], float)
    vise = np.array(D["vise"], float)
    av = (vise - o) * (1, 0, 1)
    av /= np.linalg.norm(av)
    co = np.cross(av, (0, 1, 0))
    base = np.array((vise[0], 0, vise[2]))
    lieux = [(a, b) for a in (3, 5, 8, 12, 18, 26, 40) for b in np.arange(-6, 6.1, 1)]
    T = [i["t"] for i in D["images"]]
    cache, corps = np.zeros((len(T), len(lieux)), bool), np.zeros((len(T), len(lieux)), bool)
    moy = 0.0
    deja = None
    for k, im in enumerate(D["images"]):
        P = np.array([base + av * a + co * b + co * x + np.array((0, y, 0)) for a, b in lieux for x in (-.9, 0, .9) for y in np.linspace(.3, 5, 9)])
        d = P - o
        clair, victime = np.ones(len(P)), np.zeros(len(P), bool)
        for q in im["plaques"]:
            R, c = np.array(q["cf"][3:]).reshape(3, 3), np.array(q["cf"][:3])
            n = d @ R[:, 2]
            t = ((c - o) @ R[:, 2]) / np.where(abs(n) < 1e-6, 1e-6, n)
            p = (o + d * t[:, None] - c) @ R
            for h in q["couches"]:
                a = alpha(h["im"], p[:, 0] / (q["l"] * h["k"]), p[:, 1] / (q["h"] * h["k"])) * (1 - h["tr"])
                clair *= 1 - np.where((t > 0) & (t < 1), a, 0)
        for q in im["particules"]:
            c = np.array(q["p"])
            z = (o - c) / np.linalg.norm(o - c)
            x = np.cross((0, 1, 0), z)
            x /= np.linalg.norm(x)
            n = d @ z
            t = ((c - o) @ z) / np.where(abs(n) < 1e-6, 1e-6, n)
            p = o + d * t[:, None] - c
            if q["s"] > .01:
                a = alpha(q["im"], p @ x / q["s"], p @ np.cross(z, x) / q["s"]) * (1 - q["tr"])
                clair *= 1 - np.where((t > 0) & (t < 1), a, 0)
        for q in im["pieces"]:
            if q["tr"] > .98:
                continue
            m = boite(o, d, q["cf"], q["taille"], q["nom"] == "Bille") if q["corps"] or q["nom"] == "Bille" else None
            if q["corps"]:
                victime |= m
            elif m is not None:
                clair *= 1 - m * (1 - q["tr"])
        op = (1 - clair).reshape(len(lieux), 27)
        cache[k] = (op > .6).mean(1) >= .75
        if deja is None:
            deja = victime.reshape(len(lieux), 27).mean(1) >= .75
        corps[k] = ((op > .6) | victime.reshape(len(lieux), 27)).mean(1) >= .75
        moy = max(moy, op.mean(1).max())
    dt = float(np.median(np.diff(T)))

    def suite(M):
        pire, ou = 0, None
        for j in range(M.shape[1]):
            n = 0
            for k in range(M.shape[0]):
                n = n + 1 if M[k, j] else 0
                if n > pire:
                    pire, ou = n, (lieux[j], T[k])
        return pire * dt, ou
    a, b, c = suite(cache), suite(corps), suite(cache & ~deja)
    apres = suite(cache & (np.array(T) >= (.70 if D["serie"] < 5 else 1.35))[:, None])
    print("%-22s en plus de la victime debout : %.2f s ; une fois le corps parti : %.2f s ; par l'effet seul : %.2f s %s ; victime comprise : %.2f s ; opacité moyenne la plus forte sur un corps : %d %%" % (
        os.path.basename(f)[:-5], c[0], apres[0], a[0], "" if not a[1] else "(à %d studs derrière, décalé de %d, à t = %.2f)" % (*a[1][0], a[1][1]), b[0], 100 * moy))


for f in sys.argv[1:]:
    un(f)
