# -*- coding: utf-8 -*-
"""
ANDROMEDA v3, étape 1 : LE RELEVÉ. Lit la photo du user (dossier PRIVÉ) et en tire les contours au pixel, dans le repère de dessin (u, v) :
  origine = centre du trou de l'anneau ; u = le long du manche, vers la lame ; v = le côté où la lame se courbe ; unité = 1000 pixels de la photo.
La photo montre l'AUTRE flanc : le passage photo -> (u, v) est un miroir, c'est voulu.
  python.exe -I -B relever.py        écrit releve_andromeda.py (des nombres seulement) ; aucune image ne sort du dossier privé.
"""
import os, sys, math
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import numpy as np
from outils import *
PRIVE = "C:/Users/User/Documents/SixShots_fichiers_prives/skins_v3/"
PHOTO, SORTIE = PRIVE + "reference/karambit.png", PRIVE + "andromeda_couteau/"
O = np.array([338.9, 1681.2])                       # centre du trou (pixels)
ANGLE = math.radians(69.0)                          # la ligne des deux vis : l'axe du manche
AU, AV = np.array([math.cos(ANGLE), -math.sin(ANGLE)]), np.array([math.sin(ANGLE), math.cos(ANGLE)])
vers_uv = lambda P: np.stack([(np.asarray(P, float) - O) @ AU, (np.asarray(P, float) - O) @ AV], -1) / 1000
vers_photo = lambda Q: O + 1000 * (np.asarray(Q, float)[..., :1] * AU + np.asarray(Q, float)[..., 1:] * AV)


def flou(a, r):
    k = np.exp(-(np.arange(-3 * r, 3 * r + 1) / r) ** 2 / 2)
    k /= k.sum()
    for ax in (0, 1):
        a = sum(w * np.roll(a, i - 3 * r, ax) for i, w in enumerate(k))
    return a


def morceau(C, a, b, c=None):
    """le bout de la boucle C qui va du point a au point b (en passant par c)"""
    p = lambda q: int(np.argmin(np.hypot(*(C - q).T)))
    i, j = p(a), p(b)
    L1 = C[i:j + 1] if i <= j else np.vstack([C[i:], C[:j + 1]])
    L2 = (C[j:i + 1] if j <= i else np.vstack([C[j:], C[:i + 1]]))[::-1]
    if c is None:
        return L1 if len(L1) < len(L2) else L2
    d = lambda L: np.hypot(*(L - c).T).min()
    return L1 if d(L1) < d(L2) else L2


def lisser(L, pas, r):
    """rééchantillonne tous les « pas » pixels après un lissage de rayon r (les bouts ne bougent pas)"""
    L = np.asarray(L, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(L, axis=0).T))])
    k = np.concatenate([[True], np.diff(s) > 1e-6])
    L, s = L[k], s[k]
    t = np.linspace(0, s[-1], max(int(s[-1]), 4))
    P = np.stack([np.interp(t, s, L[:, i]) for i in (0, 1)], 1)
    if r:
        n = len(P)
        Q = np.vstack([2 * P[0] - P[1:3 * r + 1][::-1], P, 2 * P[-1] - P[-3 * r - 1:-1][::-1]]) if n > 3 * r + 1 else P
        if n > 3 * r + 1:
            g = np.exp(-(np.arange(-3 * r, 3 * r + 1) / r) ** 2 / 2)
            g /= g.sum()
            P = np.stack([np.convolve(Q[:, i], g, "valid") for i in (0, 1)], 1)
    m = max(2, int(round(t[-1] / pas)) + 1)
    i = np.linspace(0, len(P) - 1, m).round().astype(int)
    return P[i]


def simplifier(P, tol):
    P = np.asarray(P, float)

    def dp(a, b):
        if b <= a + 1:
            return []
        d, q = P[b] - P[a], P[a + 1:b] - P[a]
        t = np.clip(q @ d / max(d @ d, 1e-15), 0, 1)
        e = np.hypot(*(q - t[:, None] * d).T)
        i = int(np.argmax(e))
        return [] if e[i] < tol else dp(a, a + 1 + i) + [a + 1 + i] + dp(a + 1 + i, b)
    return P[[0] + dp(0, len(P) - 1) + [len(P) - 1]]


if __name__ == "__main__":
    im = lire(PHOTO)[..., :3]
    G = im[..., 1]
    C = np.maximum(im[..., 0], im[..., 2]) - G
    L = contours(-G, -0.70)
    EXT, TROU = L[0], L[1]
    H = np.maximum(flou(G, 1) / 0.66, flou(C, 1) / 0.095)
    M = contours(-H, -1.0)[0]
    R = {}
    # --- la lame : dos, pointe, fil ; le blanc du biseau a trompé le seuil au bout : la pointe se lit à l'oeil (1948, 278)
    POINTE = (1948.5, 278.5)
    dos = morceau(EXT, (557, 490), (1890, 250), (1300, 131))
    R["DOS"] = np.vstack([lisser(dos, 46, 9), [(1920, 263.5), POINTE]])
    fil = morceau(EXT, (1905, 278), (905, 677), (1500, 300))
    R["FIL"] = np.vstack([[POINTE], lisser(fil, 46, 12), [(891, 696), (876.5, 716.5)]])
    R["RICASSO"] = np.array([(876.5, 716.5), (874, 721), (859, 740), (846, 762), (830, 790)])
    # --- la ligne blanche entre la peinture et l'acier : le plus clair, en partant du fil vers le dedans
    F = lisser(R["FIL"][2:-2], 23, 0)
    t = np.gradient(F, axis=0)
    t /= np.hypot(*t.T)[:, None]
    n = np.stack([t[:, 1], -t[:, 0]], 1)
    n *= np.sign((np.array([1100, 300]) - F[len(F) // 2]) @ n[len(F) // 2])
    w = []
    for p, k in zip(F, n):
        d = np.arange(5, 24, 0.5)
        q = p + k * d[:, None]
        w.append(d[int(np.argmax(prendre(G[..., None], q[:, 0], q[:, 1])[:, 0]))])
    print("largeur de l'acier, du bout vers la garde (px) :", np.round(w, 1).tolist())
    # --- le manche : tout son contour, la languette et le côté de l'anneau compris
    m = lambda a, b, c, tol, r=1: simplifier(lisser(morceau(M, a, b, c), 1, r), tol)
    e = lambda a, b, c, tol, r=1: simplifier(lisser(morceau(EXT, a, b, c), 1, r), tol)
    R["M_GARDE"] = m((560, 494), (826, 791), (725, 560), 0.7, 2)                   # le long de la lame, du dos vers le tranchant
    R["M_BEC"] = np.vstack([[(834, 797)], e((842, 807), (806, 881), (844, 815), 0.6)])
    R["M_CREUX"] = e((800, 882), (437, 1500), (540, 950), 0.8, 4)
    R["M_ANNEAU"] = m((424, 1494), (130, 1603), (320, 1481), 0.9, 4)
    R["M_DOS"] = np.vstack([e((118, 1618), (136, 1283), (74, 1560), 0.8, 1)[:-1], e((136, 1283), (290, 845), (200, 1040), 1.4, 6)[:-1], e((290, 845), (520, 470), (400, 690), 0.8, 1)])
    R["M_COIN"] = e((520, 470), (558, 493), (540, 481), 0.5)
    # --- l'anneau
    a1 = morceau(EXT, (432, 1499), (328, 1876), (547, 1680))
    R["A_ROND"] = lisser(a1, 22, 5)
    R["A_ERGOT"] = np.array([(328, 1876), (320, 1877.5), (259.5, 1914.5), (255.5, 1911), (249, 1903)], float)
    R["A_PLAT"] = e((249, 1903), (115, 1690), (180, 1795), 0.6)
    R["A_COTE"] = e((114, 1688), (127, 1607), (119, 1650), 0.6)
    Cf = flou(C, 1)                                                                # (au seuil de gris, l'ombre portée mordait dans le trou : ici, la couleur)
    T_ = [c for c in contours(Cf, 0.15) if 700 < len(c) < 1400 and np.hypot(*(c.mean(0) - O)) < 30][0]
    R["A_TROU"] = lisser(np.vstack([T_, T_[:1]]), 21, 6)[:-1]
    # --- le dedans du manche, lu sur la photo agrandie 2,4 fois (pixels de la photo)
    R["P_STRIE"] = np.array([(531, 600), (534, 588), (541, 581), (551, 581), (594, 620), (630, 664), (678, 711), (726, 754), (739, 765), (742, 776), (735, 812), (728, 822), (712, 823), (678, 819), (630, 815), (583, 817), (535, 822), (488, 831),
                             (466, 834), (453, 827), (447, 812), (451, 798), (464, 780), (489, 748), (507, 711), (519, 678), (528, 640)], float)
    R["P_PLATINE"] = np.array([(447, 842), (457, 846), (459, 857), (446, 871), (426, 896), (411, 925), (406, 952), (409, 978), (421.7, 1008), (437, 1026), (440, 1038), (427, 1051), (384, 1067), (347, 1096), (324, 1133), (316.7, 1175), (324, 1208),
                               (342.5, 1237), (357, 1253), (358, 1267), (343, 1277), (306, 1291), (278, 1311), (260, 1335), (244, 1350), (229, 1346), (212, 1319), (201, 1285), (195, 1252), (197, 1219), (221, 1162), (254, 1067), (288, 976), (321, 895),
                               (331, 878), (343, 869), (388, 856)], float)
    R["P_BARRE"] = np.array([(350, 881), (394, 896), (399, 904), (261, 1273), (256, 1275), (211, 1258), (208, 1253), (345, 884)], float)
    R["P_VIS"] = np.array([(366, 914), (242.4, 1237.5)])
    R["P_POINT"] = np.array([(679.2, 542)])
    # la limite du quadrillé, côté dos (au-delà : la bande lisse qui s'arrondit)
    R["P_BANDE"] = np.array([(500, 489), (494, 530), (496, 576), (492, 617), (477, 659), (458, 705), (429, 742), (387, 780), (346, 817), (297, 845), (288, 876), (249, 967), (211, 1067), (178, 1181), (164, 1290)], float)
    # les gros crans du dos : (début, fin) de chaque fente, sur la face
    R["P_CRANS"] = np.array([(122, 1307), (168, 1316), (108, 1366), (169, 1375), (97, 1418), (170, 1428), (88, 1470), (148, 1479), (80, 1522), (131, 1531)], float)
    # les trois creux de doigts : centre, puis un point du bord
    R["P_DOIGTS"] = np.array([(566, 955), (408, 955), (488, 1178), (317, 1178), (432, 1380), (268, 1372)], float)
    def sans_retour(P):
        """enlève les aller-retour du seuil (un reflet blanc le long du dos, l'ombre au coin du manche)"""
        P = [np.asarray(p, float) for p in P]
        i = 1
        while i < len(P) - 1:
            if (P[i] - P[i - 1]) @ (P[i + 1] - P[i]) < 0:
                P.pop(i + 1 if i + 2 < len(P) and (P[i] - P[i - 1]) @ (P[i + 2] - P[i]) >= 0 else i)
                i = max(1, i - 1)
            else:
                i += 1
        return np.array(P)
    R["DOS"], R["M_ANNEAU"] = sans_retour(R["DOS"]), sans_retour(R["M_ANNEAU"][3:])
    for k, v in R.items():
        print("%-10s %3d points, de %s à %s" % (k, len(v), np.round(v[0], 1) if len(v) else "", np.round(v[-1], 1) if len(v) else ""))
    with open(os.path.join(ICI, "releve_andromeda.py"), "w", encoding="utf-8", newline="\n") as h:
        h.write('# -*- coding: utf-8 -*-\n"""ANDROMEDA v3 : les contours relevés (écrit par relever.py, ne pas retoucher à la main). (u, v) en milliers de pixels de la référence ;\n'
                'origine = centre du trou de l\'anneau, u = le long du manche vers la lame, v = le côté où la lame se courbe."""\n')
        for k, v in R.items():
            h.write(k + " = [" + ", ".join("(%.4f, %.4f)" % tuple(p) for p in vers_uv(v)) + "]\n")
    A = im.copy()
    cl = [(0, 1, 0), (1, 1, 0), (0, 1, 1), (1, .5, 0)]
    for i, (k, v) in enumerate(R.items()):
        trait(A, v, cl[i % 4], 1.4, k == "A_TROU" or k[:3] in ("P_S", "P_P") or k == "P_BARRE")
    ecrire(A, SORTIE + "releve.png")
