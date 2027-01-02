# -*- coding: utf-8 -*-
"""
SIX SHOTS : les objets 3D des finishers ANDROMEDA, calculés en numpy (le même calcul sert au FBX : decors.py, et aux images d'étude : etude/apercu.py).
Repère du JEU : X la droite, Y le haut, Z l'arrière. Le disque et la galaxie sont à plat (normale +Y).
Gris de sommet, teintés par le code (`Color`). formes() -> { nom : (sommets n x 3, triangles m x 3, gris par coin m x 3) }
  Ceinture_1, Ceinture_2, Anneau : en studs, pour une bille de 0,6 de rayon.
  Etoiles_* : pour une galaxie de rayon 1 (multipliées par son vrai rayon). Elles suivent les bras de MW_Galaxie.png (textures.angle_bras).
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textures import angle_bras

OCTA = (np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float),
        np.array([(0, 2, 4), (4, 2, 1), (1, 2, 5), (5, 2, 0), (4, 3, 0), (1, 3, 4), (5, 3, 1), (0, 3, 5)]))


class Lot:
    def __init__(self):
        self.v, self.t, self.g, self.n = [], [], [], 0

    def ajoute(self, v, t, g):
        self.v.append(v)
        self.t.append(t + self.n)
        self.g.append(np.broadcast_to(g, t.shape) if np.ndim(g) < 2 else g)
        self.n += len(v)

    def fini(self):
        return np.concatenate(self.v), np.concatenate(self.t), np.clip(np.concatenate(self.g), .02, 1)


def normales(v, t):
    n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def pepite(rng, c, s, cap):
    """une pépite d'or : un octaèdre cabossé, allongé dans le sens du courant, une facette claire, une facette sombre"""
    v, t = OCTA
    v = v * rng.uniform(.65, 1.15, (6, 1)) * np.array((1.55, .75, .85)) * s
    a = rng.uniform(-.6, .6)
    R = np.array(((np.cos(cap), 0, np.sin(cap)), (0, 1, 0), (-np.sin(cap), 0, np.cos(cap))))
    Q = np.array(((1, 0, 0), (0, np.cos(a), -np.sin(a)), (0, np.sin(a), np.cos(a))))
    v = v @ (R @ Q).T
    n = normales(v, t)
    g = .62 + .38 * n[:, 1] + .22 * n[:, 2] + rng.uniform(-.08, .08, len(t))
    return v + c, t, np.repeat(g[:, None], 3, 1)


def ceinture(graine, n, r0, r1, s0, s1):
    rng = np.random.default_rng(graine)
    L = Lot()
    for i in range(n):
        a = (i + rng.uniform(.1, .9)) / n * 2 * np.pi
        r = rng.uniform(r0, r1)
        L.ajoute(*pepite(rng, np.array((r * np.cos(a), rng.normal(0, .035), -r * np.sin(a))), rng.uniform(s0, s1) * (1 if i % 5 else 1.5), a + np.pi / 2))
    return L.fini()


def anneau(R=.90, larg=.085, haut=.040, n=48):
    """l'anneau d'or massif, celui du couteau en petit : un bandeau bombé, une gorge au milieu"""
    prof = np.array([(-1, -.55), (-.72, -1), (.72, -1), (1, -.55), (1, .55), (.72, 1), (.14, 1), (0, .55), (-.14, 1), (-.72, 1), (-1, .55)], float)
    m = len(prof)
    a = np.arange(n) / n * 2 * np.pi
    r = R + prof[None, :, 0] * larg
    v = np.stack([r * np.cos(a)[:, None], np.broadcast_to(prof[:, 1] * haut, (n, m)), -r * np.sin(a)[:, None]], 2).reshape(-1, 3)
    T = []
    for i in range(n):
        for j in range(m):
            p, q, s, u = i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m
            T += [(p, s, q), (p, u, s)]
    T = np.array(T)
    nn = normales(v, T)
    m3 = v[T].mean(1)
    dehors = m3 - np.stack([m3[:, 0], 0 * m3[:, 0], m3[:, 2]], 1) / np.hypot(m3[:, 0], m3[:, 2])[:, None] * R
    if (nn * dehors).sum() < 0:
        T, nn = T[:, ::-1], -nn
    g = .58 + .42 * np.clip(nn[:, 1], -.6, 1) + .16 * np.cos(4 * np.arctan2(m3[:, 2], m3[:, 0]))
    return v, T, np.repeat(g[:, None], 3, 1)


def semis(pts):
    """des étoiles pleines : de petits octaèdres, clairs dessus et dessous (ils brillent : néon)"""
    v, t = OCTA
    L = Lot()
    for x, y, h, s, g in pts:
        L.ajoute(v * np.array((1, 1.15, 1)) * s + np.array((x, h, -y)), t, g)    # (le haut de l'image est à -Z)
    return L.fini()


def bras(graine, n, r0, r1, s0, s1, etal, ep=.030, dec=0.0):
    rng = np.random.default_rng(graine)
    P = []
    while len(P) < n:
        r = rng.uniform(r0 ** 1.5, r1 ** 1.5) ** (1 / 1.5)
        a = angle_bras(r) + (len(P) % 2) * np.pi + rng.normal(dec, etal) * (1.2 - .5 * r)
        s = rng.uniform(s0, s1) * (1.7 if len(P) % 11 == 0 else 1)
        p = (r * np.cos(a), r * np.sin(a))
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (1.3 * (s + q[3])) ** 2 for q in P):
            P.append((*p, rng.normal(0, ep), s, rng.uniform(.72, 1)))
    return semis(P)


def coeur(n=110):
    rng = np.random.default_rng(8)
    P = []
    a0 = angle_bras(.115)
    for i in range(n):
        x, y, h = rng.normal(0, .088), rng.normal(0, .060), rng.normal(0, .042)
        P.append((x * np.cos(a0) - y * np.sin(a0), x * np.sin(a0) + y * np.cos(a0), h, rng.uniform(.0045, .0090), rng.uniform(.7, 1)))
    return semis(P)


def bille(nx=32, ny=16):
    """la bille noire, rayon 1 (un maillage : elle s'écrase et se gonfle, une Part ronde ne sait pas)"""
    v = [(0, 1, 0)]
    for j in range(1, ny):
        b = np.pi * j / ny
        v += [(np.sin(b) * np.cos(2 * np.pi * i / nx), np.cos(b), np.sin(b) * np.sin(2 * np.pi * i / nx)) for i in range(nx)]
    v.append((0, -1, 0))
    k = lambda j, i: 1 + (j - 1) * nx + i % nx
    t = [(0, k(1, i + 1), k(1, i)) for i in range(nx)] + [(len(v) - 1, k(ny - 1, i), k(ny - 1, i + 1)) for i in range(nx)]
    for j in range(1, ny - 1):
        for i in range(nx):
            t += [(k(j, i), k(j, i + 1), k(j + 1, i + 1)), (k(j, i), k(j + 1, i + 1), k(j + 1, i))]
    return np.array(v, float), np.array(t), np.ones((len(t), 3))


def volute(graine, n, tours=1.35):
    """la poussière qui monte : un ruban d'étoiles enroulé en hélice autour de la victime. Hauteur 1 (de 0 à 1), rayon 1.
    Il tourne dans le sens de la galaxie, donc il a l'air de monter."""
    rng = np.random.default_rng(graine)
    v, t = OCTA
    L = Lot()
    for i in range(n):
        u = (i + rng.uniform(0, 1)) / n
        a = u * tours * 2 * np.pi + rng.normal(0, .16)
        fin = np.sin(np.pi * min(u * 1.0, 1)) ** .5                          # (le ruban s'affine aux deux bouts)
        r = 1 + rng.normal(0, .11) * fin
        h = u + rng.normal(0, .030) * fin
        s = rng.uniform(.022, .046) * (.5 + .6 * fin) * (1.6 if i % 9 == 0 else 1)
        L.ajoute(v * np.array((1, .30, 1)) * s + np.array((r * np.cos(a), h, -r * np.sin(a))), t, rng.uniform(.72, 1))
    return L.fini()


def formes():
    return {
        "Bille": bille(),
        "Volute_1": volute(41, 104),
        "Volute_2": volute(42, 74, 1.15),
        "Anneau": anneau(),
        "Ceinture_1": ceinture(3, 26, 1.10, 1.50, .045, .085),
        "Ceinture_2": ceinture(5, 34, 1.50, 2.05, .035, .070),
        "Etoiles_Coeur": coeur(70),
        "Etoiles_Bras_1": bras(31, 84, .13, .44, .0048, .0095, .20),
        "Etoiles_Bras_2": bras(32, 118, .40, .93, .0050, .0100, .17),
        "Etoiles_Nebuleuse": bras(33, 30, .18, .74, .0055, .0105, .12, dec=-.10),
        "Etoiles_Or": bras(34, 26, .16, .90, .0072, .0118, .26, ep=.05),
    }


if __name__ == "__main__":
    for k, (v, t, g) in formes().items():
        print("%-20s %4d triangles, taille %s" % (k, len(t), np.round(v.max(0) - v.min(0), 3)))
