# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff ANDROMEDA v3 : la section du canon, lue par le modèle et par la peinture (numpy seul)."""
import formes_andromeda as F


def section(y, pont=False):
    """demi-section de la lame à l'abscisse y, du dessus au dessous : plat du dos, chanfrein, gorge, flanc bombé, biseau. Large au-dessus du barillet, fine vers la bouche ;
    pont : au-dessus du barillet, son dos seulement"""
    zt, w = F.dessus(y), F.X_LAME
    h = zt - 60.0
    b = float(F.doux(-y, 20, 120))
    g = 0.85 * float(F.doux(-y, 62, 92)) * float(1 - F.doux(-y, 165, 200))           # la gorge suit la courbe, puis meurt vers la bouche
    P = [(3.4, zt), (4.5, zt - 0.6), (6.0, zt - 1.9), (6.9, zt - 3.0), (7.8, zt - 4.5), (8.5, zt - 6.0), (9.0, zt - 7.6)]
    L = [(2.1, zt), (3.1, zt - 0.05 * h), (4.6, zt - 0.17 * h), (5.5, zt - 0.27 * h), (6.5, zt - 0.40 * h), (7.5, zt - 0.54 * h), (8.3, zt - 0.70 * h)]
    Q = [(p[0] + (l[0] - p[0]) * b, p[1] + (l[1] - p[1]) * b) for p, l in zip(P, L)]
    Q[3], Q[4] = (Q[3][0] - g, Q[3][1]), (Q[4][0] - g, Q[4][1])
    return Q + ([(9.2, 72.4), (9.2, 71.3), (8.6, 70.5), (4.6, 70.3)] if pont else [(w, 60.5), (w - 0.1, 57.6), (w - 0.5, F.dessous(y) + 5.6), (w - 3.9, F.dessous(y))])
