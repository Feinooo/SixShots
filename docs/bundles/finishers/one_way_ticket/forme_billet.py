# -*- coding: utf-8 -*-
"""Le dessin du billet, commun à l'image (billet.py) et au maillage (objets.py). En studs : x de -2,7 à 2,7, y de 0 (en bas) à 9."""
import math
import random

L, H = 5.4, 9.0
NB = 9                                  # bandes d'un stud
TALON = 1.5                             # hauteur de la ligne perforée
ENCOCHE = .24                           # les deux demi-ronds, aux bouts de la ligne perforée
ROUE = (1.94, 8.22)                     # centre des deux roues à poinçonner (±x, y)
R_JANTE, R_FEN, R_MOYEU = .585, .475, .135  # rayon imprimé de la roue, fin des jours, début des jours
RAYON = .058                            # demi-largeur d'un rayon de la roue
# l'image : 1024 x 1536 ; la face à gauche, le dos à droite (bord compris dans chaque zone)
IW, IH = 1024, 1536
FACE, DOS = (6, 748), (770, 1018)       # pixels en x : x = -2,7 -> 2,7


def contour():
    """le tour du billet, sens direct : bouts dentelés (il sort d'un rouleau), côtés droits à peine ébréchés, coins usés, deux encoches"""
    r = random.Random(5)
    d = .27                             # pas des dents
    n = int(round(L / d))
    a = .062                            # creux d'une dent
    P = []

    def bout(y, s):                     # s = 1 : de gauche à droite (bas), -1 : de droite à gauche (haut)
        q = []
        for i in range(1, n):
            x = s * (-L / 2 + i * d)
            if abs(x) > L / 2 - .20:
                continue
            for k in range(3):
                t = math.pi * k / 2
                q.append((x - s * a * math.cos(t), y + s * a * math.sin(t)))
        return q

    def cote(x, y0, y1):                # des ébréchures presque rien
        q, y = [], y0
        while True:
            y += (1 if y1 > y0 else -1) * r.uniform(.35, .75)
            if (y1 - y) * (1 if y1 > y0 else -1) < .2:
                return q
            if abs(y - TALON) > ENCOCHE + .12 and abs(y - round(y)) > .09:
                q.append((x - math.copysign(r.uniform(0, .022), x), y))

    def coin(x, y, c):                  # un coin arrondi par les poches
        sx, sy = math.copysign(1, x), (1 if y > H / 2 else -1)
        q = []
        for k in range(4):
            t = math.pi / 2 * k / 3
            q.append((x - sx * c * (1 - math.cos(t)), y - sy * c * (1 - math.sin(t))))
        return q                        # du côté vertical vers le bout

    def encoche(x):
        s = math.copysign(1, x)
        return [(x - s * ENCOCHE * math.sin(math.pi * k / 8), TALON - s * ENCOCHE * math.cos(math.pi * k / 8)) for k in range(9)]
    X = L / 2
    P += bout(0, 1)
    P += list(reversed(coin(X, 0, .11)))
    P += cote(X, .1, TALON - ENCOCHE) + encoche(X) + cote(X, TALON + ENCOCHE, H - .1)
    P += coin(X, H, .15)
    P += bout(H, -1)
    P += list(reversed(coin(-X, H, .19)))
    P += cote(-X, H - .1, TALON + ENCOCHE) + encoche(-X) + cote(-X, TALON - ENCOCHE, .1)
    P += coin(-X, 0, .14)
    return P


def jours(s, n=5):
    """les cinq fenêtres de la roue (s = 1 : en haut à droite) : chacune est un petit secteur aux bords parallèles aux rayons"""
    cx, cy = s * ROUE[0], ROUE[1]
    R = []
    for i in range(5):
        a0, a1 = math.pi / 2 + 2 * math.pi * i / 5, math.pi / 2 + 2 * math.pi * (i + 1) / 5
        b = math.asin(RAYON / R_FEN)
        c = math.asin(min(.9, RAYON / (R_MOYEU + .05)))
        q = [(R_FEN * math.cos(a0 + b + (a1 - a0 - 2 * b) * k / n), R_FEN * math.sin(a0 + b + (a1 - a0 - 2 * b) * k / n)) for k in range(n + 1)]
        q += [((R_MOYEU + .05) * math.cos(a1 - c + (a0 - a1 + 2 * c) * k / 2), (R_MOYEU + .05) * math.sin(a1 - c + (a0 - a1 + 2 * c) * k / 2)) for k in range(3)]
        R.append([(cx + x, cy + y) for x, y in q])
    return R
