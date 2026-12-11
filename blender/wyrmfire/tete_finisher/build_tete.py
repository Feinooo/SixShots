# -*- coding: utf-8 -*-
"""
WYRMFIRE - TETE DE DRAGON DE FEU du finisher « WYRM'S MAW » (Six Shots).

Tout est généré par ce script (relançable) :
  - en HEADLESS : construction + vérifications (collisions de la mâchoire, crocs) + rendus + export FBX + fiche.json
        "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier> [-- --rapide] [-- --sans-rendu]
  - en DIRECT (Blender ouvert, via MCP) : construction seule dans la scène « Wyrmfire_Tete » (collection du même nom),
        rien d'autre n'est touché, pas de sauvegarde.

Repère de construction (« repère tête ») : X = côté, Y = avant (museau), Z = haut (crâne).
À la fin, tout est tourné de +90° autour de X : museau -> +Z, crâne -> -Y, mâchoire du bas -> +Y (contrat §3),
mis à l'échelle (longueur 1,0 m) et posé avec le bas du cou (Marqueur_Base) à l'origine.
La gueule s'ouvre par une rotation NÉGATIVE autour de +X (charnière = Marqueur_AxeMachoire).
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

DOSSIER = r"C:\Users\User\Documents\SixShots\blender\wyrmfire\tete_finisher"
NOM_SCENE = "Wyrmfire_Tete"
NOM_COLL = "Wyrmfire_Tete"
PM = "TeteWF_"                       # préfixe des matériaux / objets temporaires (pas de collision de noms)
EN_DIRECT = not bpy.app.background

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS
SANS_RENDU = "--sans-rendu" in ARGS
DEBUG_DIR = None
for a in ARGS:
    if a.startswith("--debug="):
        DEBUG_DIR = a.split("=", 1)[1]

# ----------------------------------------------------------------------------------------------- paramètres
G = 0.0015                            # demi-écart des lèvres (gueule fermée : lèvres jointes, crocs du haut dehors)
H = Vector((0.0, -0.080, 0.0))        # charnière de la mâchoire (repère tête)
ANGLE_OUVERT = -55.0                  # rotation autour de +X qui ouvre la gueule en grand
ANGLE_MAX_TEST = -80.0                # on cherche l'angle max sans collision jusque-là
LONGUEUR = 1.0

# crâne : y, z_haut, (w,z) épaule, (w,z) haut d'arcade, (w,z) bord d'arcade, (w,z) creux de l'œil, (w,z) flanc,
#         w_levre (bord du palais, à z=G), v (hauteur de la voûte du palais)
CRANE = [
    (0.480, 0.106, 0.026, 0.107, 0.040, 0.100, 0.050, 0.087, 0.050, 0.070, 0.050, 0.040, 0.045, 0.030),
    (0.435, 0.132, 0.048, 0.150, 0.072, 0.132, 0.083, 0.110, 0.082, 0.083, 0.082, 0.046, 0.080, 0.072),
    (0.380, 0.130, 0.038, 0.134, 0.064, 0.127, 0.079, 0.107, 0.078, 0.081, 0.080, 0.046, 0.080, 0.080),
    (0.290, 0.143, 0.044, 0.146, 0.075, 0.139, 0.093, 0.120, 0.091, 0.090, 0.093, 0.050, 0.092, 0.084),
    (0.200, 0.162, 0.056, 0.168, 0.092, 0.162, 0.112, 0.140, 0.108, 0.105, 0.108, 0.055, 0.106, 0.087),
    (0.140, 0.185, 0.070, 0.215, 0.125, 0.235, 0.160, 0.205, 0.122, 0.145, 0.122, 0.060, 0.116, 0.088),
    (0.070, 0.225, 0.088, 0.275, 0.155, 0.315, 0.215, 0.265, 0.145, 0.180, 0.148, 0.070, 0.130, 0.085),
    (-0.010, 0.250, 0.092, 0.280, 0.155, 0.290, 0.195, 0.245, 0.172, 0.170, 0.172, 0.070, 0.147, 0.060),
    (-0.090, 0.258, 0.090, 0.268, 0.140, 0.262, 0.178, 0.222, 0.185, 0.160, 0.183, 0.065, 0.157, 0.020),
    (-0.170, 0.248, 0.080, 0.252, 0.120, 0.238, 0.152, 0.202, 0.158, 0.140, 0.152, 0.065, 0.127, 0.012),
    (-0.240, 0.228, 0.070, 0.228, 0.100, 0.212, 0.127, 0.182, 0.132, 0.130, 0.127, 0.065, 0.102, 0.010),
]
POINTE_MUSEAU = (0.0, 0.505, 0.075)

# mâchoire du bas (partie pleine, de la pointe du menton au fond du plancher) : y, w (demi-largeur), z du dessous
MACHOIRE = [
    (0.465, 0.024, -0.072),
    (0.432, 0.034, -0.152),     # barbillon du menton (pointe vers le bas)
    (0.395, 0.037, -0.094),     # creux
    (0.300, 0.048, -0.116),
    (0.190, 0.064, -0.152),
    (0.115, 0.077, -0.195),
    (0.068, 0.084, -0.210),
]
POINTE_MENTON = (0.0, 0.482, -0.060)
# branches (rami) : y, x intérieur, x extérieur, z haut, z bas  (entre elles : la gorge, qui ne bouge pas)
RAMI = [
    (0.100, 0.054, 0.080, -G, -0.202),
    (0.020, 0.068, 0.095, -G, -0.228),
    (-0.045, 0.076, 0.103, -G, -0.158),
    (-0.080, 0.080, 0.106, -0.006, -0.075),
]
BOUT_RAMI = (0.086, -0.090, -0.044)

# crocs : (y, longueur visible, rayon)
DENTS_HAUT = [(0.488, 0.042, 0.009), (0.445, 0.140, 0.022), (0.385, 0.045, 0.010), (0.325, 0.070, 0.013),
              (0.265, 0.048, 0.011), (0.205, 0.100, 0.018), (0.145, 0.050, 0.011), (0.088, 0.066, 0.013)]
DENTS_BAS = [(0.415, 0.078, 0.016), (0.355, 0.050, 0.011), (0.295, 0.070, 0.013), (0.235, 0.055, 0.011),
             (0.175, 0.080, 0.014), (0.115, 0.060, 0.012)]

# gorge : arc autour de la charnière
R_GORGE, EP_GORGE = 0.115, 0.024
GORGE_LARGE, GORGE_ETROITE = 0.095, 0.058

# cou : y, z centre, demi-largeur, demi-hauteur
COU = [(-0.100, 0.135, 0.118, 0.100), (-0.200, 0.112, 0.106, 0.090), (-0.300, 0.102, 0.098, 0.088),
       (-0.380, 0.098, 0.100, 0.090), (-0.440, 0.098, 0.108, 0.096)]

# cornes (droite ; la gauche est en miroir)
CORNE = [(0.105, 0.020, 0.240), (0.132, -0.070, 0.298), (0.165, -0.170, 0.338), (0.195, -0.268, 0.366),
         (0.218, -0.350, 0.408), (0.232, -0.400, 0.470)]
CORNE_R = [0.060, 0.054, 0.044, 0.032, 0.019, 0.0]

# collerette : flammes (psi = angle autour de l'axe du cou, 0 = flanc droit, 90 = dessus)
#   (psi, longueur, y racine, alpha = ouverture vers l'extérieur, largeur, phase de l'onde, amplitude de l'onde)
#   ce sont des « ailerons » de feu : leur plat est dans le plan qui contient l'axe du cou, donc on les voit de face
#   depuis toute vue horizontale de la tête dressée ; la pointe se rabat vers le museau (vers le HAUT, tête dressée)
AXE_COL = (0.0, 0.115)
FLAMMES = [
    (-46, 0.255, -0.140, 70, 0.110, 0.6, 0.028),
    (-14, 0.290, -0.155, 72, 0.120, 2.2, 0.030),
    (17, 0.290, -0.170, 72, 0.120, 4.0, 0.030),
]
RECUL_FLAMMES = -0.130
EP_FLAMMES = 0.058         # flammes en volume (losange épais) : lisibles sous tous les angles, pas des aiguilles
# éventails de la collerette (un de chaque côté) : angles couverts, racine, ouverture, langues (hauteur, ondulation)
COL_PSI = (-40.0, 50.0)
COL_R = (0.130, 0.118)
COL_Y = -0.120
COL_ALPHA = 56.0
COL_BASE, COL_POINTE = 0.140, 0.215
COL_RABAT = 0.32           # le bord se rabat vers le museau (vers le haut, tête dressée)
COL_EP = 0.040
COL_LANGUES = [(0.70, 0.012, 0.045), (0.95, -0.014, -0.050), (1.00, 0.014, 0.055),   # (hauteur, ondulation dans
               (0.88, -0.012, -0.050), (0.62, 0.010, 0.040)]                         # le plan, vague hors du plan)
FLAMME_CENTRE = None

# joues : lame de flamme qui couvre la charnière (côté extérieur des branches de la mâchoire)
X_JOUE_INT = 0.118

COULEURS = {  # aperçu (sRGB 0-255 du contrat)
    "Tete_Crane": (255, 110, 30), "Tete_Machoire": (255, 110, 30), "Tete_Gorge": (255, 210, 90),
    "Tete_Yeux": (255, 245, 200), "Marqueur": (90, 200, 255),
}


# ----------------------------------------------------------------------------------------------- outils géométrie
def interp(table, y, col):
    pts = sorted((r[0], r[col]) for r in table)
    if y <= pts[0][0]:
        return pts[0][1]
    if y >= pts[-1][0]:
        return pts[-1][1]
    for (y0, v0), (y1, v1) in zip(pts, pts[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return v0 + (v1 - v0) * t


def loft(rings, avant=None, arriere=None):
    """anneaux (même nombre de points) reliés en quads ; avant/arriere = point de pointe (éventail) ou 'centre'"""
    n = len(rings[0])
    V, F = [], []
    for r in rings:
        V += [Vector(p) for p in r]
    m = len(rings)
    for i in range(m - 1):
        for j in range(n):
            F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))

    def fermer(i0, tip):
        if tip is None:
            return
        if isinstance(tip, str):
            c = Vector((0, 0, 0))
            for j in range(n):
                c += V[i0 + j]
            tip = c / n
        V.append(Vector(tip))
        t = len(V) - 1
        for j in range(n):
            F.append((i0 + j, i0 + (j + 1) % n, t))

    fermer(0, avant)
    fermer((m - 1) * n, arriere)
    return V, F


def repere(T, up):
    T = T.normalized()
    u = Vector(up)
    N = u - u.dot(T) * T
    if N.length < 1e-6:
        N = Vector((1, 0, 0)) - Vector((1, 0, 0)).dot(T) * T
    N.normalize()
    B = T.cross(N)
    return T, N, B


def tangentes(P):
    out = []
    for i in range(len(P)):
        if i == 0:
            t = P[1] - P[0]
        elif i == len(P) - 1:
            t = P[-1] - P[-2]
        else:
            t = P[i + 1] - P[i - 1]
        out.append(t.normalized())
    return out


def tube(P, sections, up, pointe=True, cap_debut="centre"):
    """P = ligne centrale ; sections[i] = liste de (a, b) dans le repère (N, B) ; dernier point = pointe si pointe"""
    T = tangentes(P)
    rings = []
    last = len(P) - 1 if pointe else len(P)
    for i in range(last):
        _, N, B = repere(T[i], up(i) if callable(up) else up)
        rings.append([P[i] + N * a + B * b for (a, b) in sections[i]])
    return loft(rings, avant=cap_debut, arriere=(P[-1] if pointe else "centre"))


def catmull(P, n):
    P = [Vector(p) for p in P]
    ext = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-1])
    return out


def miroir(VF):
    V, F = VF
    return [Vector((-v.x, v.y, v.z)) for v in V], [tuple(reversed(f)) for f in F]


def fusion_vf(liste):
    V, F = [], []
    for (v, f) in liste:
        o = len(V)
        V += v
        F += [tuple(i + o for i in ff) for ff in f]
    return V, F


# ----------------------------------------------------------------------------------------------- pièces (repère tête)
def anneau_crane(r):
    y, ztop, wt, zt, wbt, zbt, wb, zb, wu, zu, ws, zs, wp, v = r
    gi = max(0.5 * wp, wp - 0.030)
    wv = max(0.25 * wp, wp - 0.045)
    # derrière la charnière, le dessous du crâne remonte : le bout des branches de la mâchoire y passe en s'ouvrant
    zl = G + 0.032 * min(1.0, max(0.0, (-0.05 - y) / 0.08))
    droite = [(wt, zt), (wbt, zbt), (wb, zb), (wu, zu), (ws, zs), (wp, zl), (gi, zl), (wv, zl + min(0.080, 0.9 * v))]
    return ([Vector((0, y, ztop))] + [Vector((x, y, z)) for x, z in droite] + [Vector((0, y, zl + v))]
            + [Vector((-x, y, z)) for x, z in reversed(droite)])


def piece_crane():
    return loft([anneau_crane(r) for r in CRANE], avant=POINTE_MUSEAU, arriere="centre")


Z_DESSUS_MACHOIRE = 0.004   # le dessus de la mâchoire (plus étroite) remonte un peu dans la voûte : pas de fente en profil


def anneau_machoire(y, w, zb):
    gi = max(0.4 * w, w - 0.026)
    zt = Z_DESSUS_MACHOIRE
    droite = [(gi, zt), (w, zt), (w * 0.97, zt + (zb - zt) * 0.45), (w * 0.55, zb + 0.018)]
    return ([Vector((0, y, zt - 0.014))] + [Vector((x, y, z)) for x, z in droite] + [Vector((0, y, zb))]
            + [Vector((-x, y, z)) for x, z in reversed(droite)])


def piece_plancher():
    return loft([anneau_machoire(*r) for r in MACHOIRE], avant=POINTE_MENTON, arriere="centre")


def piece_ramus():
    rings = []
    for (y, xi, xo, zt, zb) in RAMI:
        rings.append([Vector((xi, y, zt)), Vector((xo, y, zt)), Vector((xo, y, (zt + zb) / 2)),
                      Vector((xo - 0.010, y, zb + 0.008)), Vector(((xi + xo) / 2, y, zb)), Vector((xi, y, zb + 0.016))])
    return loft(rings, avant="centre", arriere=BOUT_RAMI)


def dent(base, dirv, L, r, crochet, cotes=5, aplat=0.78, enfonce=0.014):
    """croc facetté : un peu aplati sur les côtés (tranchant avant/arrière), légèrement crochu vers l'arrière"""
    dirv = dirv.normalized()
    ss = [-enfonce / L, 0.36, 0.72]
    rs = [r * 1.04, r * 0.70, r * 0.40]
    P = [base + dirv * L * s + crochet * L * max(s, 0) ** 2 for s in ss] + [base + dirv * L + crochet * L]
    secs = []
    for k, rr in enumerate(rs):
        off = math.pi / cotes * (k % 2) * 0.5
        secs.append([(rr * math.cos(2 * math.pi * j / cotes + off), rr * aplat * math.sin(2 * math.pi * j / cotes + off))
                     for j in range(cotes)])
    secs.append([])
    return tube(P, secs, up=Vector((0, 1, 0)))


def dents_haut():
    out = []
    for (y, L, r) in DENTS_HAUT:
        wp = interp(CRANE, y, 12)
        x = wp - 0.012
        if y > 0.47:
            x = 0.021
        base = Vector((x, y, G + 0.002))
        dirv = Vector((math.sin(math.radians(7)), 0, -math.cos(math.radians(7))))
        cotes = 6 if L > 0.1 else 5
        vf = dent(base, dirv, L, r, Vector((0, -0.22, 0)), cotes=cotes)
        out += [vf, miroir(vf)]
    return out


def dents_bas():
    out = []
    for (y, L, r) in DENTS_BAS:
        w = interp(MACHOIRE, y, 1)
        x = w - 0.012
        base = Vector((x, y, -G - 0.002))
        dirv = Vector((-math.sin(math.radians(5)), 0, math.cos(math.radians(5))))
        vf = dent(base, dirv, L, r, Vector((0, -0.16, 0)))
        out += [vf, miroir(vf)]
    return out


def piece_cou():
    rings = []
    n = 10
    for i, (y, zc, a, b) in enumerate(COU):
        off = (i % 2) * math.pi / n
        rings.append([Vector((a * math.cos(2 * math.pi * k / n + off + math.pi / 2), y,
                              zc + b * math.sin(2 * math.pi * k / n + off + math.pi / 2))) for k in range(n)])
    y, zc, a, b = COU[-1]
    return loft(rings, avant="centre", arriere=(0.0, y, zc))


def piece_corne():
    P = catmull(CORNE, 2)
    n = len(P)
    # rayon le long de la corne (interpolé sur les points de contrôle)
    rs = []
    for i in range(n):
        s = i / (n - 1) * (len(CORNE_R) - 1)
        k = min(int(s), len(CORNE_R) - 2)
        t = s - k
        rs.append(CORNE_R[k] * (1 - t) + CORNE_R[k + 1] * t)
    secs = []
    cotes = 6
    for i in range(n - 1):
        off = (i % 2) * math.pi / cotes
        r = rs[i]
        secs.append([(r * math.cos(2 * math.pi * j / cotes + off), r * 0.80 * math.sin(2 * math.pi * j / cotes + off))
                     for j in range(cotes)])
    secs.append([])
    return tube(P, secs, up=Vector((0.35, 0, 1)))


def profil_flamme(s):
    """largeur relative d'une langue de feu le long de sa longueur (0 = racine, 1 = pointe)"""
    pts = [(0.0, 0.70), (0.14, 1.0), (0.34, 0.92), (0.54, 0.66), (0.72, 0.42), (0.87, 0.20), (1.0, 0.0)]
    for (s0, v0), (s1, v1) in zip(pts, pts[1:]):
        if s0 <= s <= s1:
            return v0 + (v1 - v0) * (s - s0) / (s1 - s0)
    return 0.0


def flamme(racine, d, lat, up, L, larg, ep, onde, phase, boucle=0.025, n=7, recul=0.0):
    """lame de feu : section en losange (fine selon 'up', large selon lat), qui ondule dans son plan ;
    recul = la pointe se rabat vers l'arrière (-Y), comme une flamme couchée par la vitesse"""
    P = []
    for i in range(n + 1):
        s = i / n
        P.append(racine + d * L * s + lat * onde * math.sin(math.pi * 1.7 * s + phase) * s + up * boucle * s * s
                 + Vector((0, -recul * s * s, 0)))
    secs = []
    for i in range(n):
        s = i / n
        w = larg * profil_flamme(s) / 2
        e = ep * (1 - s) ** 0.6 / 2 + 0.002
        secs.append([(e, 0), (0, w), (-e, 0), (0, -w)])
    secs.append([])
    return tube(P, secs, up=up)


def eventail_collerette():
    """collerette : un éventail de chaque côté de la nuque (le dessus est aux cornes, le dessous à la mâchoire),
    membrane facettée dont le bord est découpé en LANGUES DE FEU effilées qui ondulent et se rabattent vers l'avant"""
    xc, zc = AXE_COL
    p0, p1 = COL_PSI
    n_l = len(COL_LANGUES)
    pas = 6
    ts = [0.0, 0.30, 0.58, 0.82, 1.0]
    rings = []
    for k in range(n_l * pas + 1):
        u_glob = k / (n_l * pas)
        psi = math.radians(p0 + (p1 - p0) * u_glob)
        i_l = min(int(k / pas), n_l - 1)
        u = k / pas - i_l
        haut_l, ondule, vague = COL_LANGUES[i_l]
        pic = (1 - abs(2 * u - 1)) ** 1.7
        doux = math.sin(math.pi * u)            # nul entre deux langues : les anneaux voisins ne se croisent pas
        L = COL_BASE + COL_POINTE * haut_l * pic
        rad = Vector((math.cos(psi), 0, math.sin(psi)))
        tang = Vector((-math.sin(psi), 0, math.cos(psi)))
        racine = Vector((xc + COL_R[0] * math.cos(psi), COL_Y, zc + COL_R[1] * math.sin(psi)))
        a = math.radians(COL_ALPHA)
        d = (rad * math.sin(a) - Vector((0, 1, 0)) * math.cos(a)).normalized()
        nrm = d.cross(tang).normalized()
        haut_s, bas_s = [], []
        for t in ts:
            p = (racine + d * L * t + Vector((0, 1, 0)) * COL_RABAT * L * t * t
                 + tang * ondule * doux * t * t + nrm * vague * doux * t * t)
            ep = COL_EP * (1 - t) ** 0.8 + 0.004
            haut_s.append(p + nrm * ep / 2)
            bas_s.append(p - nrm * ep / 2)
        # anneau : racine dessus -> pointe -> racine dessous
        rings.append(haut_s[:-1] + [(haut_s[-1] + bas_s[-1]) / 2] + list(reversed(bas_s[:-1])))
    vf = loft(rings, avant="centre", arriere="centre")
    return [vf, miroir(vf)]


def flammes_collerette():
    out = []
    xc, zc = AXE_COL
    Rx, Rz = 0.130, 0.110
    for (psi, L, yr, alpha, larg, ph, amp) in FLAMMES:
        p = math.radians(psi)
        rad = Vector((math.cos(p), 0, math.sin(p)))
        lat = Vector((-math.sin(p), 0, math.cos(p)))
        racine = Vector((xc + Rx * math.cos(p), yr, zc + Rz * math.sin(p)))
        a = math.radians(alpha)
        d = (Vector((0, -math.cos(a), 0)) + rad * math.sin(a)).normalized()
        onde = lat.cross(d).normalized()      # dans le plan de l'aileron, perpendiculaire à sa longueur
        vf = flamme(racine, d, onde, lat, L, larg, EP_FLAMMES, amp, ph, boucle=0.0, recul=RECUL_FLAMMES)
        out += [vf, miroir(vf)]
    if FLAMME_CENTRE:
        psi, L, yr, alpha, larg, ph, amp = FLAMME_CENTRE
        rad = Vector((0, 0, 1))
        racine = Vector((0, yr, zc + Rz))
        a = math.radians(alpha)
        d = (Vector((0, -math.cos(a), 0)) + rad * math.sin(a)).normalized()
        out.append(flamme(racine, d, Vector((1, 0, 0)), rad, L, larg, 0.026, 0.0, 0.0, boucle=0.03))
    return out


def lames_joues():
    """lame de flamme sur chaque joue, côté extérieur des branches : cache la charnière, ne touche pas la mâchoire"""
    out = []
    ep = 0.030
    racine = Vector((X_JOUE_INT + ep / 2, 0.040, 0.010))
    d = Vector((0, -1, -0.45)).normalized()
    vf = flamme(racine, d, Vector((0, 0.45, -1)).normalized(), Vector((1, 0, 0)), 0.32, 0.13, ep, 0.024, 0.4,
                boucle=0.0)
    out += [vf, miroir(vf)]
    return out


def piece_gorge():
    """coque en arc autour de la charnière : ferme le fond de la gueule à toutes les ouvertures"""
    angles = [-82, -70, -58, -46, -34, -22, -12, -4, 0, 8, 17, 27, 38, 50, 62, 74]
    rings = []
    for phi in angles:
        # entonnoir : étroite entre les branches de la mâchoire (phi <= 0), s'évase progressivement vers le palais
        hw = GORGE_ETROITE + (GORGE_LARGE - GORGE_ETROITE) * min(1.0, max(0.0, phi / 30.0))
        c = math.radians(phi)
        u = Vector((0, math.cos(c), math.sin(c)))
        ri, ro = R_GORGE - EP_GORGE / 2, R_GORGE + EP_GORGE / 2
        creux = 0.018
        rings.append([H + u * ro + Vector((-hw, 0, 0)), H + u * (ro - creux), H + u * ro + Vector((hw, 0, 0)),
                      H + u * ri + Vector((hw, 0, 0)), H + u * (ri - creux * 0.6), H + u * ri + Vector((-hw, 0, 0))])
    return loft(rings, avant="centre", arriere="centre")


def oeil(c, n, a, L, h, bombe, prof):
    n = n.normalized()
    a = (a - a.dot(n) * n).normalized()
    b = n.cross(a)
    contour = [(0.5, 0), (0.22, 0.5), (-0.2, 0.5), (-0.5, 0.05), (-0.22, -0.46), (0.2, -0.48)]
    ext = [c + a * L * u + b * h * v for (u, v) in contour]
    mid = [c + (a * L * u + b * h * v) * 0.55 + n * bombe * 0.75 for (u, v) in contour]
    V = ext + mid + [c + n * bombe, c - n * prof]
    k = len(contour)
    F = []
    for j in range(k):
        j2 = (j + 1) % k
        F.append((j, j2, k + j2, k + j))
        F.append((k + j, k + j2, 2 * k))
        F.append((j2, j, 2 * k + 1))
    return V, F


def piece_yeux():
    c = Vector((0.150, 0.066, 0.152))
    vf = oeil(c, Vector((1, 0.36, -0.22)), Vector((0, 1, -0.48)), 0.074, 0.026, 0.014, 0.035)
    return fusion_vf([vf, miroir(vf)])


def cornes_nasales():
    """petites cornes sur les naseaux, couchées vers l'arrière"""
    vf = dent(Vector((0.046, 0.445, 0.150)), Vector((0.25, -0.55, 1.0)), 0.062, 0.017, Vector((0, -0.35, 0)), cotes=5)
    return [vf, miroir(vf)]


# ----------------------------------------------------------------------------------------------- Blender : objets
def mat_apercu(nom, rgb, force=1.5, bord=None):
    """matériau « feu facetté » : émission, plus vive et plus jaune sur les facettes de profil (comme un champ de force)"""
    m = bpy.data.materials.get(PM + nom) or bpy.data.materials.new(PM + nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    lin = [((c / 255) / 12.92 if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4) for c in rgb]
    m.diffuse_color = (*lin, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs[0], out.inputs[0])
    if bord is None:
        em.inputs[0].default_value = (*lin, 1)
        em.inputs[1].default_value = force
        return m
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.42
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[0].color = (*lin, 1)
    bl = [((c / 255) / 12.92 if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4) for c in bord[0]]
    ramp.color_ramp.elements[1].color = (*bl, 1)
    nt.links.new(lw.outputs[1], ramp.inputs[0])            # Facing
    nt.links.new(ramp.outputs[0], em.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value, mr.inputs[2].default_value = 0.0, 1.0
    mr.inputs[3].default_value, mr.inputs[4].default_value = force, bord[1]
    nt.links.new(lw.outputs[1], mr.inputs[0])
    nt.links.new(mr.outputs[0], em.inputs[1])
    return m


def creer(nom, V, F, coll, mat=None):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    me.update()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nom, me)
    coll.objects.link(ob)
    if mat:
        me.materials.append(mat)
    return ob


def stats_manifold(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    nm = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    bm.free()
    return nm


def unir(nom, vf_principal, aides, coll, mat, scene):
    """union booléenne EXACT (une coque propre, sans faces internes) ; repli : simple fusion si l'union échoue"""
    ob = creer(nom, *vf_principal, coll, mat)
    tmp = bpy.data.collections.new(PM + "tmp_" + nom)
    coll.children.link(tmp)
    tmps = [creer(f"{PM}tmp_{nom}_{i}", V, F, tmp) for i, (V, F) in enumerate(aides)]
    mod = ob.modifiers.new("Union", "BOOLEAN")
    mod.operation = "UNION"
    mod.operand_type = "COLLECTION"
    mod.collection = tmp
    try:
        mod.solver = "EXACT"
    except TypeError:
        pass
    me = None
    for reglage in ({}, {"use_self": True}, {"use_self": True, "use_hole_tolerant": True}):
        for k_, v_ in reglage.items():
            setattr(mod, k_, v_)
        # depsgraph de NOTRE scène (en direct, le contexte peut encore pointer vers une autre scène)
        dg = scene.view_layers[0].depsgraph if scene is not None else bpy.context.evaluated_depsgraph_get()
        dg.update()
        ev = ob.evaluated_get(dg)
        if me is not None:
            bpy.data.meshes.remove(me)
        me = bpy.data.meshes.new_from_object(ev)
        ok = len(me.polygons) > 0 and stats_manifold(me) == 0
        print(f"  union {nom} {reglage or 'standard'} : non-manifold = {stats_manifold(me)}")
        if ok:
            break
    ob.modifiers.clear()
    if ok:
        old = ob.data
        ob.data = me
        bpy.data.meshes.remove(old)
    else:
        print(f"  !! union de {nom} imparfaite (arêtes non-manifold = {stats_manifold(me)}) -> simple fusion")
        bpy.data.meshes.remove(me)
        V, F = fusion_vf([vf_principal] + aides)
        old = ob.data
        ob.data = bpy.data.meshes.new(nom)
        ob.data.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
        bpy.data.meshes.remove(old)
    ob.data.name = nom
    if not ob.data.materials:
        ob.data.materials.append(mat)
    for o in tmps:
        me_o = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me_o)
    bpy.data.collections.remove(tmp)
    return ob


def finir_mesh(ob):
    """triangule sans créer d'arête en double : un n-gone dont deux sommets non voisins sont déjà reliés par une arête
    (cas laissé par l'union) est triangulé en éventail autour d'un point central, les autres normalement"""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    a_piquer = []
    for f in bm.faces:
        if len(f.verts) < 4:
            continue
        vs = set(f.verts)
        aretes_face = set(f.edges)
        if any(e not in aretes_face and e.other_vert(v) in vs for v in f.verts for e in v.link_edges):
            a_piquer.append(f)
    if a_piquer:
        bmesh.ops.poke(bm, faces=a_piquer)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-6)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    # triangles en double (même 3 sommets) = petit volet interne laissé par l'union : on retire les deux copies
    vus = {}
    for f in bm.faces:
        vus.setdefault(frozenset(v.index for v in f.verts), []).append(f)
    doubles = [f for fs in vus.values() if len(fs) > 1 for f in fs]
    if doubles:
        bmesh.ops.delete(bm, geom=doubles, context="FACES_ONLY")
        bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.data.update()


def preparer_scene():
    if EN_DIRECT:
        sc = bpy.data.scenes.get(NOM_SCENE) or bpy.data.scenes.new(NOM_SCENE)
        try:
            bpy.context.window.scene = sc
        except Exception:
            pass
    else:
        sc = bpy.context.scene
        for o in list(sc.objects):
            bpy.data.objects.remove(o)
        sc.name = NOM_SCENE
    coll = bpy.data.collections.get(NOM_COLL)
    if coll is None:
        coll = bpy.data.collections.new(NOM_COLL)
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)
    # on ne vide QUE notre collection
    for c in list(coll.children):
        for o in list(c.objects):
            bpy.data.objects.remove(o)
        bpy.data.collections.remove(c)
    for o in list(coll.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    return sc, coll


def matrice_finale(objs):
    R = Matrix.Rotation(math.radians(90), 4, "X")
    zs = [(R @ v.co).z for o in objs for v in o.data.vertices]
    k = LONGUEUR / (max(zs) - min(zs))
    S = Matrix.Scale(k, 4)
    base_tete = Vector((0.0, COU[-1][0], COU[-1][1]))
    b = S @ R @ base_tete
    return Matrix.Translation(-b) @ S @ R, k


def construire():
    sc, coll = preparer_scene()
    bord_feu = ((255, 190, 70), 1.9)        # facettes de profil : jaune, plus vives (effet « champ de force »)
    mats = {
        "Tete_Crane": mat_apercu("Tete_Crane", (235, 70, 12), 0.95, bord_feu),
        "Tete_Machoire": mat_apercu("Tete_Machoire", (235, 70, 12), 0.95, bord_feu),
        "Tete_Gorge": mat_apercu("Tete_Gorge", COULEURS["Tete_Gorge"], 2.6),
        "Tete_Yeux": mat_apercu("Tete_Yeux", COULEURS["Tete_Yeux"], 5.0),
        "Marqueur": mat_apercu("Marqueur", COULEURS["Marqueur"], 1.0),
    }

    aides_crane = ([piece_cou(), piece_corne(), miroir(piece_corne())] + eventail_collerette() + lames_joues()
                   + dents_haut() + cornes_nasales())
    crane = unir("Tete_Crane", piece_crane(), aides_crane, coll, mats["Tete_Crane"], sc)
    mach = unir("Tete_Machoire", piece_plancher(), [piece_ramus(), miroir(piece_ramus())] + dents_bas(), coll,
                mats["Tete_Machoire"], sc)
    gorge = creer("Tete_Gorge", *piece_gorge(), coll, mats["Tete_Gorge"])
    yeux = creer("Tete_Yeux", *piece_yeux(), coll, mats["Tete_Yeux"])
    pieces = [crane, mach, yeux, gorge]

    M, k = matrice_finale(pieces)
    for o in pieces:
        o.data.transform(M)
        finir_mesh(o)

    # repères (petits cubes de 1 cm, posés en coordonnées finales)
    c = math.radians(ANGLE_OUVERT / 2)
    gueule_tete = H + Vector((0, math.cos(c), math.sin(c))) * 0.33
    reperes = {
        "Marqueur_AxeMachoire": M @ H,
        "Marqueur_Gueule": M @ gueule_tete,
        "Marqueur_Base": M @ Vector((0.0, COU[-1][0], COU[-1][1])),
    }
    marq = []
    for nom, p in reperes.items():
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.01)
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nom, me)
        coll.objects.link(o)
        me.transform(Matrix.Translation(p))
        me.materials.append(mats["Marqueur"])
        o.hide_render = True
        marq.append(o)
    return sc, coll, pieces, marq, reperes, k, M


# ----------------------------------------------------------------------------------------------- vérifications
def matrice_machoire(angle_deg, axe):
    return Matrix.Translation(axe) @ Matrix.Rotation(math.radians(angle_deg), 4, "X") @ Matrix.Translation(-axe)


def bvh(ob, mat=None):
    me = ob.data
    vs = [(mat @ v.co) if mat else v.co.copy() for v in me.vertices]
    return BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons])


def verifier(pieces, reperes):
    crane, mach, yeux, gorge = pieces
    axe = reperes["Marqueur_AxeMachoire"]
    t_crane, t_yeux, t_gorge = bvh(crane), bvh(yeux), bvh(gorge)
    res = {}
    angle_max = 0.0
    premier_choc = None
    a = 0.0
    while a >= ANGLE_MAX_TEST - 1e-6:
        tm = bvh(mach, matrice_machoire(a, axe))
        chocs = {"crane": len(tm.overlap(t_crane)), "gorge": len(tm.overlap(t_gorge)), "yeux": len(tm.overlap(t_yeux))}
        res[round(a, 1)] = chocs
        if any(chocs.values()):
            if premier_choc is None:
                paires = tm.overlap(t_crane)
                if paires:
                    pc = Vector((0, 0, 0))
                    for (_, j) in paires:
                        pc += crane.data.polygons[j].center
                    chocs["ou_crane"] = [round(c, 3) for c in pc / len(paires)]
                premier_choc = (a, chocs)
        elif premier_choc is None:
            angle_max = a
        a -= 2.5
    # témoin : refermer 6° de trop DOIT faire entrer les crocs dans l'autre mâchoire (sinon le test ne vaut rien)
    tm = bvh(mach, matrice_machoire(6.0, axe))
    res["temoin_+6"] = len(tm.overlap(t_crane))
    return angle_max, premier_choc, res


def mesures(pieces, reperes, k, M):
    """ouverture de la gueule à l'angle ouvert, vue de face (le long du museau = Z)"""
    crane, mach, yeux, gorge = pieces
    axe = reperes["Marqueur_AxeMachoire"]
    Mo = matrice_machoire(ANGLE_OUVERT, axe)
    zs = [v.co.z for o in pieces for v in o.data.vertices]
    longueur = max(zs) - min(zs)
    # longueur de la tête seule : bout du museau -> arrière du crâne (sans cou ni collerette)
    l_tete = (M @ Vector(POINTE_MUSEAU)).z - (M @ Vector((0, CRANE[-1][0], 0.2))).z
    # pointe du museau (dessous) <-> pointe du menton (dessus), gueule ouverte
    haut = M @ Vector((0, POINTE_MUSEAU[1] - 0.02, G))
    bas = Mo @ (M @ Vector((0, POINTE_MENTON[1] - 0.02, -G)))
    ecart_pointes = (bas - haut).length
    return {"longueur_m": round(longueur, 4), "longueur_tete_m": round(l_tete, 4),
            "ecart_pointes_m": round(ecart_pointes, 4),
            "ratio_longueur_totale": round(ecart_pointes / longueur, 3),
            "ratio_longueur_tete": round(ecart_pointes / l_tete, 3)}


# ----------------------------------------------------------------------------------------------- export / fiche
def exporter(pieces, marq):
    f = os.path.join(DOSSIER, "Wyrmfire_TeteFinisher.fbx")
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in pieces + marq:
        o.select_set(True)
    bpy.context.view_layer.objects.active = pieces[0]
    bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False,
                             mesh_smooth_type="FACE", use_tspace=False, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             add_leaf_bones=False, path_mode="STRIP", embed_textures=False, bake_anim=False)
    return f


def fiche(pieces, reperes, angle_max, mes):
    d = {
        "longueur_m": mes["longueur_m"],
        "axe_machoire": [round(c, 4) for c in reperes["Marqueur_AxeMachoire"]],
        "axe_machoire_direction": [1, 0, 0],
        "angle_ouvert_deg": ANGLE_OUVERT,
        "angle_max_deg": angle_max,
        "gueule": [round(c, 4) for c in reperes["Marqueur_Gueule"]],
        "base": [round(c, 4) for c in reperes["Marqueur_Base"]],
        "triangles": {o.name: len(o.data.polygons) for o in pieces},
        "triangles_total": sum(len(o.data.polygons) for o in pieces),
        "longueur_tete_seule_m": mes["longueur_tete_m"],
        "ouverture_pointes_m": mes["ecart_pointes_m"],
        "ouverture_ratio_longueur_totale": mes["ratio_longueur_totale"],
        "ouverture_ratio_longueur_tete": mes["ratio_longueur_tete"],
        "orientation": "museau +Z, crane -Y, machoire du bas +Y, charniere parallele a X ; gueule FERMEE",
    }
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as fh:
        json.dump(d, fh, indent=2, ensure_ascii=False)
    return d


# ----------------------------------------------------------------------------------------------- rendus
def regler_rendu(sc, echantillons):
    sc.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = t
                prefs.get_devices()
                if any(d.type == t for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == t
                    sc.cycles.device = "GPU"
                    break
            except TypeError:
                continue
    except Exception as e:
        print("GPU ?", e)
    sc.cycles.samples = echantillons
    sc.cycles.use_denoising = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.film_transparent = False
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    sc.view_settings.exposure = 0.0


def monde(sc, couleur, force=1.0):
    w = bpy.data.worlds.get(PM + "Monde") or bpy.data.worlds.new(PM + "Monde")
    sc.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*couleur, 1)
    bg.inputs[1].default_value = force


def bloom(sc, actif=True):
    if not actif:
        try:
            sc.compositing_node_group = None
        except Exception:
            pass
        return
    try:
        tree = bpy.data.node_groups.get(PM + "Bloom")
        if tree is None:
            tree = bpy.data.node_groups.new(PM + "Bloom", "CompositorNodeTree")
            rl = tree.nodes.new("CompositorNodeRLayers")
            gl = tree.nodes.new("CompositorNodeGlare")
            for inp in gl.inputs:
                if inp.name == "Type":
                    inp.default_value = "Bloom"
                elif inp.name in ("Strength", "Intensity"):
                    inp.default_value = 0.22
                elif inp.name == "Threshold":
                    inp.default_value = 1.0
                elif inp.name == "Size":
                    try:
                        inp.default_value = 0.6
                    except Exception:
                        pass
            out = tree.nodes.new("NodeGroupOutput")
            tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
            tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
            tree.links.new(gl.outputs["Image"], out.inputs[0])
        sc.compositing_node_group = tree
    except Exception as e:
        print("bloom ?", e)


def camera(sc, coll, direction, objs, marge=0.86, lens=70, res=(1600, 1200), ortho=False, haut=Vector((0, 0, 1))):
    cd = bpy.data.cameras.get(PM + "Cam") or bpy.data.cameras.new(PM + "Cam")
    cam = bpy.data.objects.get(PM + "Cam") or bpy.data.objects.new(PM + "Cam", cd)
    if cam.name not in coll.objects:
        coll.objects.link(cam)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    dirv = Vector(direction).normalized()
    pts = []
    for o in objs:
        mw = o.matrix_world
        pts += [mw @ v.co for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centre = (lo + hi) / 2
    # repère caméra : regarde selon -dirv, « haut » de l'image = haut (projeté)
    avant = -dirv
    h = Vector(haut).normalized()
    if abs(avant.dot(h)) > 0.98:
        h = Vector((0, -1, 0))
    droite = avant.cross(h).normalized()
    hautc = droite.cross(avant).normalized()
    rot = Matrix((droite, hautc, -avant)).transposed()
    right, up = rot.col[0], rot.col[1]
    # recentre sur l'étendue projetée
    a = [(p - centre).dot(right) for p in pts]
    b = [(p - centre).dot(up) for p in pts]
    centre = centre + right * (max(a) + min(a)) / 2 + up * (max(b) + min(b)) / 2
    cd.clip_start, cd.clip_end = 0.01, 100
    if ortho:
        cd.type = "ORTHO"
        cd.sensor_fit = "AUTO"
        ea, eb = max(a) - min(a), max(b) - min(b)
        if res[0] >= res[1]:
            w = max(ea, eb * res[0] / res[1])
        else:
            w = max(eb, ea * res[1] / res[0])
        cd.ortho_scale = w / marge
        dist = 5.0
    else:
        cd.type = "PERSP"
        cd.lens = lens
        cd.sensor_fit = "AUTO"
        tx = (cd.sensor_width / 2) / lens
        ty = tx * res[1] / res[0]
        dist = 0.0
        for p in pts:
            r = p - centre
            aa, bb, cc = r.dot(right), r.dot(up), r.dot(dirv)
            dist = max(dist, cc + abs(aa) / (tx * marge), cc + abs(bb) / (ty * marge))
    cam.matrix_world = Matrix.Translation(centre + dirv * dist) @ rot.to_4x4()
    return cam


def rendre(sc, chemin):
    sc.render.filepath = chemin
    bpy.ops.render.render(write_still=True)
    print("  rendu :", chemin)


def rendus(sc, coll, pieces, reperes, angle_max):
    import numpy as np
    crane, mach, yeux, gorge = pieces
    axe = reperes["Marqueur_AxeMachoire"]
    R = os.path.join(DOSSIER, "rendus")
    os.makedirs(R, exist_ok=True)
    ech = 24 if RAPIDE else 96
    regler_rendu(sc, ech)
    monde(sc, (0.006, 0.0045, 0.0045))
    bloom(sc, True)

    def ouvrir(a):
        mach.matrix_world = matrice_machoire(a, axe)
        bpy.context.view_layer.update()

    # 3/4 : portrait classique (tête couchée dans l'image, « haut » = dessus du crâne) ;
    # profil / face / silhouette : orientation du JEU (tête dressée, museau en haut)
    COUCHE, DRESSE = Vector((0, -1, 0)), Vector((0, 0, 1))
    vues = [
        ("tete_34_fermee.png", 0.0, (0.85, -0.30, 0.60), 60, COUCHE),
        ("tete_34_ouverte.png", ANGLE_OUVERT, (0.85, 0.25, 0.70), 55, COUCHE),
        ("tete_profil_ouverte.png", ANGLE_OUVERT, (1.0, 0.0, 0.0), 90, DRESSE),
        ("tete_face_ouverte.png", ANGLE_OUVERT, (0.0, 0.42, 1.0), 70, DRESSE),
    ]
    for nom, a, d, lens, hh in vues:
        ouvrir(a)
        camera(sc, coll, d, pieces, lens=lens, marge=0.84, haut=hh)
        rendre(sc, os.path.join(R, nom))
    if DEBUG_DIR:
        os.makedirs(DEBUG_DIR, exist_ok=True)
        HZ = (0, -1, 0)      # « haut » = dessus du crâne : la tête apparaît couchée, en portrait classique
        for nom, a, d, hh in [("dbg_max.png", angle_max, (1.0, 0.0, 0.0), (0, 0, 1)),
                              ("dbg_az_machoire.png", 0.0, (0.0, 1.0, 0.12), (0, 0, 1)),
                              ("dbg_az_45.png", 0.0, (0.7, 0.7, 0.12), (0, 0, 1)),
                              ("dbg_dessus_bout.png", ANGLE_OUVERT, (0.05, 0.12, 1.0), (0, 0, 1)),
                              ("dbg_h_profil.png", 0.0, (1.0, 0.0, 0.0), HZ),
                              ("dbg_h_34.png", 0.0, (0.85, -0.3, 0.6), HZ),
                              ("dbg_h_face.png", 0.0, (0.25, -0.2, 1.0), HZ),
                              ("dbg_h_34_ouverte.png", ANGLE_OUVERT, (0.85, 0.25, 0.7), HZ)]:
            ouvrir(a)
            camera(sc, coll, d, pieces, lens=70, marge=0.84, res=(1000, 800), haut=Vector(hh))
            rendre(sc, os.path.join(DEBUG_DIR, nom))

    # silhouette : noir sur blanc, 3 panneaux (profil fermée | profil ouverte | 3/4 ouverte)
    noir = bpy.data.materials.get(PM + "Noir") or bpy.data.materials.new(PM + "Noir")
    noir.use_nodes = True
    nt = noir.node_tree
    nt.nodes.clear()
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    e_ = nt.nodes.new("ShaderNodeEmission")
    e_.inputs[0].default_value = (0, 0, 0, 1)
    nt.links.new(e_.outputs[0], o_.inputs[0])
    vl = sc.view_layers[0]
    vl.material_override = noir
    monde(sc, (1, 1, 1), 1.0)
    bloom(sc, False)
    sc.cycles.samples = 8
    sc.cycles.use_denoising = False
    panneaux = []
    for i, (a, d) in enumerate([(0.0, (1, 0, 0)), (ANGLE_OUVERT, (1, 0, 0)), (ANGLE_OUVERT, (1.0, 0.8, 0.5))]):
        ouvrir(a)
        camera(sc, coll, d, pieces, res=(700, 1000), ortho=True, marge=0.88)
        f = os.path.join(R, f"_sil_{i}.png")
        rendre(sc, f)
        panneaux.append(f)
    imgs = [bpy.data.images.load(f) for f in panneaux]
    arrs = [np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4) for im in imgs]
    comp = np.concatenate(arrs, axis=1)
    hh, ww = comp.shape[0], comp.shape[1]
    out = bpy.data.images.new(PM + "Silhouette", ww, hh, alpha=False)
    out.pixels = comp.ravel().tolist()
    out.filepath_raw = os.path.join(R, "tete_silhouette.png")
    out.file_format = "PNG"
    out.save()
    for im in imgs:
        bpy.data.images.remove(im)
    for f in panneaux:
        os.remove(f)
    vl.material_override = None
    ouvrir(0.0)
    mach.matrix_world = Matrix()


# ----------------------------------------------------------------------------------------------- principal
def principal():
    sc, coll, pieces, marq, reperes, k, M = construire()
    tris = {o.name: len(o.data.polygons) for o in pieces}
    print("TRIANGLES :", tris, "total =", sum(tris.values()))
    for o in pieces:
        print(f"  {o.name}: arêtes non-manifold = {stats_manifold(o.data)}")
    angle_max, choc, res = verifier(pieces, reperes)
    print("ANGLE MAX sans collision :", angle_max, " premier choc :", choc)
    print("  fermée :", res.get(0.0), " ouverte :", res.get(round(ANGLE_OUVERT, 1)), " témoin +6° (doit être > 0) :",
          res.get("temoin_+6"))
    mes = mesures(pieces, reperes, k, M)
    print("MESURES :", mes, " échelle k =", round(k, 4))
    print("REPERES :", {n: [round(c, 4) for c in p] for n, p in reperes.items()})
    if EN_DIRECT:
        return pieces, reperes
    d = fiche(pieces, reperes, angle_max, mes)
    exporter(pieces, marq)
    print("FICHE :", json.dumps(d, ensure_ascii=False))
    if not SANS_RENDU:
        rendus(sc, coll, pieces, reperes, angle_max)
    return pieces, reperes


if __name__ == "__main__":
    principal()
