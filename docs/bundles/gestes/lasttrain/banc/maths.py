# -*- coding: utf-8 -*-
"""Les formules du jeu (ArenaJeu) utiles aux gestes : CFrame, poses clés, projection à l'écran. Repère caméra AVANT l'échelle de la vue (0,25)."""
import math
import numpy as np
S = 2.3 / 0.27418                                   # studs de l'outil par mètre du modèle
PRISE = np.array([0, .028, -.014])
def tr(x, y=0., z=0.):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M
def Angles(rx, ry, rz):
    M = np.eye(4)
    for a, i, j in ((rx, 1, 2), (ry, 2, 0), (rz, 0, 1)):
        c, s = math.cos(a), math.sin(a); R = np.eye(4); R[i, i] = R[j, j] = c; R[i, j], R[j, i] = -s, s; M = M @ R
    return M
HANCHE = tr(1.05, -1.25, -2.6) @ Angles(.12, .24, .16)
VISEE = tr(0, -(.0942 + .014) * S, -2.7)
def outil(b):                                       # point Blender (m) -> repère de l'outil (Roblox)
    d = np.asarray(b, float) - PRISE; return np.array([-d[..., 0], d[..., 2], d[..., 1]]).T * S
def pose(v): return tr(*v[:3]) @ Angles(*v[3:6])
COURBES = {"vif": lambda u: 1 - (1 - u) ** 2, "lent": lambda u: u * u, "tenu": lambda u: u * u * (3 - 2 * u)}
def cles(C, p):
    p = min(1, max(0, p)); i = 0
    while i < len(C) - 2 and p > C[i + 1][0]: i += 1
    a, b, av, ap = C[i], C[i + 1], C[max(0, i - 1)], C[min(len(C) - 1, i + 2)]
    u = min(1, max(0, (p - a[0]) / max(1e-4, b[0] - a[0])))
    if len(a) > 7 and a[7]: u = COURBES[a[7]](u)
    return [.5 * (2 * a[k] + (-av[k] + b[k]) * u + (2 * av[k] - 5 * a[k] + 4 * b[k] - ap[k]) * u * u + (-av[k] + 3 * a[k] - 3 * b[k] + ap[k]) * u ** 3) for k in range(1, 7)]
def ecran(W, b, k=643.5):                            # -> px depuis le réticule (x droite, y bas), profondeur
    c = (W @ np.append(outil(b), 1))[:3]; return np.array([k * c[0] / -c[2], -k * c[1] / -c[2], -c[2]])
POINTS = dict(cheminee=(0, -.21, .0925), soupape=(-.015, .006, .085), cyl_d=(-.0235, -.188, .0345), roue1=(.0175, -.089, .0345), roue2=(.0175, -.127, .0345), roue3=(.0175, -.163, .027), bout=(0, -.236, .06), fen=(.016, .022, .052), dos=(0, .033, .054), crosse=(0, .06, -.07), rail_av=(.0178, -.30, .0164))
def dire(W, noms=None):
    return "  ".join("%s %4.0f,%4.0f(%3.0f)" % (n, *ecran(W, p)[:2], math.hypot(*ecran(W, p)[:2])) for n, p in POINTS.items() if not noms or n in noms)
