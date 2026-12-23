# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « CURSED TREASURE » (id Pirate, LEGENDARY) : un galion maudit devenu revolver de capitaine.
Contrats : docs/pirate/CONTRAT_SHERIFF.md + DIRECTION_ARTISTIQUE.md (+ docs/skins_basiques/CONTRAT_MODELE.md §2-4).

Chaque morceau du galion EST une pièce du revolver :
  - CHÂTEAU ARRIÈRE = le dos de la carcasse, face au joueur : fronton brisé d'or, 5 fenêtres en arc (une par kill), tableau de poupe ;
  - FANAL = le chien : chien de platine à silex en col de cygne, ses mâchoires serrent le silex turquoise ;
  - PIÈCE DE CHASSE = le canon : pans côté barillet, puis rond, puis bouche évasée de tromblon cerclée d'une torsade ;
  - COQUE = le fût de bois bordé, sa lisse d'or, 5 sabords par flanc, embout de proue ;
  - CALE AU TRÉSOR = le barillet : 6 chambres, 6 doublons sertis ;
  - CAPITAINE = la crosse courbe, fil d'or incrusté, calotte d'or au crâne ciselé. Rien ne pend.

Lancer :
  en direct (Blender du user, verrou blender/.verrou_blender pris d'abord) :
      p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\pirate\\sheriff\\build_pirate.py"
      exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
  arrière-plan :
      "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
      PR_ETAPES=geo     : géométrie + contrôles
      PR_ETAPES=apercu  : + rendus rapides sans cuisson dans PR_APERCU_DIR (PR_PLANS=jeu,5kills,ads,hero,dos... ; PR_ECH)
      PR_ETAPES=tout    : tout (défaut)

Convention : cotes en mm (mises en mètres à la fin de chaque pièce), X = flanc GAUCHE vu en jeu, -Y = avant, Z = haut.
Pivots : pos = point + R(axe, angle) * (pos0 - point), règle de la main droite, 0 deg = pose modélisée.
"""
import re
import os
import io
import json
import math
import time
import contextlib
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_tri_2d

P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), B)
CS = B["CS"]

ID = "Pirate"
D = r"C:\Users\User\Documents\SixShots\blender\pirate\sheriff"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("PR_ETAPES", "tout")
APERCU_DIR = os.environ.get("PR_APERCU_DIR", "") or os.path.join(D, "apercu")
NOM_SCENE = "Pirate_Sheriff"
BUDGET = (14000, 20000)
B["BUDGET"] = BUDGET
T0 = time.time()


def preparer():
    """Scène « Pirate_Sheriff » (en direct) ou scène vidée (arrière-plan) + collection du même nom vidée.
    En direct, une collection étrangère liée à cette scène est seulement détachée, jamais vidée."""
    if EN_DIRECT:
        sc = bpy.data.scenes.get(NOM_SCENE) or bpy.data.scenes.new(NOM_SCENE)
        win = bpy.context.window or bpy.context.window_manager.windows[0]
        win.scene = sc
        for c in list(sc.collection.children):
            if c.name != NOM_SCENE:
                sc.collection.children.unlink(c)
    else:
        sc = bpy.context.scene
        for o in list(sc.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    coll = bpy.data.collections.get(NOM_SCENE) or bpy.data.collections.new(NOM_SCENE)
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)
    for o in list(coll.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    sc.unit_settings.scale_length = 1.0
    B["SCENE"], B["COLL"] = sc, coll
    CS["SCENE"], CS["COLL"] = sc, coll
    return sc, coll


SCENE, COLL = preparer()
lin = lambda c: tuple(B["srgb"](c)[:3])          # sRGB 0-255 -> linéaire


def ctx(**kw):
    base = dict(scene=SCENE, view_layer=SCENE.view_layers[0])
    if EN_DIRECT:
        win = bpy.context.window or bpy.context.window_manager.windows[0]
        base.update(window=win, screen=win.screen)
    base.update(kw)
    return bpy.context.temp_override(**base)


def rafraichir(pause=0.0):
    if EN_DIRECT:
        try:
            with ctx():
                bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            if pause:
                time.sleep(pause)
        except Exception:
            pass


def charger(f):
    exec(compile(open(os.path.join(D, f), encoding="utf-8").read(), os.path.join(D, f), "exec"), globals())


charger("outils_pirate.py")
charger("ornements_pirate.py")


# =================================================================== PETITS OUTILS (tout en mm)
def en_mm(f):
    """la pièce est écrite en millimètres ; mise en mètres une fois construite."""
    def g(bm):
        f(bm)
        for v in bm.verts:
            v.co *= 0.001
    return g


def pc(nom, f, groupe, mat, **kw):
    return piece(nom, en_mm(f), groupe, mat, **kw)


def table(pts, n=10):
    """courbe douce passant par des points (x croissant, valeurs...) : renvoie une fonction vectorisée de x."""
    d = np.array(lisse_nd([tuple(float(c) for c in p) for p in pts], n))
    d = d[np.argsort(d[:, 0], kind="stable")]
    f = [lambda x, j=j: np.interp(x, d[:, 0], d[:, j]) for j in range(1, d.shape[1])]
    return f[0] if len(f) == 1 else f


def doux(x, a, b):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# =================================================================== COTES (mm)
ZB = 60.0                              # axe du canon = chambre du haut
OFF_CH = 13.5                          # rayon du cercle des chambres
ZC = ZB - OFF_CH                       # 46.5 : axe du barillet
CY0, CY1 = -42.5, 5.5                  # face avant / arrière du barillet
R_BAR, R_CH = 21.0, 4.7
R_DBL, Y_DBL, RELIEF_DBL = 7.6, -15.6, 0.75          # doublon : rayon, position, relief gravé (mm)
R_FEN = 24.6                           # fenêtre du barillet (doublons compris)
VISEE_Z = 89.4
Z_CRAN, Y_CRAN = 85.2, 8.5
Z_GUIDON, Y_GUIDON = 89.2, -231.0
PRISE = Vector((0.0, 0.028, -0.014))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DETENTE = Vector((0.0, -0.0075, 0.0115))
AXE_GRUE = Vector((0.0090, -0.0455, 0.0140))
BOUT = Vector((0.0, -0.2385, ZB / 1000))
CAM_ADS = Vector((0.0, 0.028 + 0.3087, VISEE_Z / 1000))
V3 = lambda x, y, z: Vector((x, y, z)) / 1000.0     # mm -> m
COTES = ((1.0, "G"), (-1.0, "D"))
PIVOTS = []                            # -> fiche.json
mir = lambda v, cote: Vector((v[0] * cote, v[1], v[2]))

# ------------------------------------------------------------------ CANON
Y_OCT = -129.0                         # fin des pans
_ap = lambda y: 10.1 + (y + 50.0) * (0.95 / 79.0)                                   # demi-largeur sur pans : 10,1 -> 9,15
_ro = table([(-239.0, 17.1), (-237.0, 17.1), (-234.5, 16.5), (-231.0, 14.9), (-227.0, 12.7), (-222.0, 10.7), (-216.0, 9.2), (-210.0, 8.4), (-204.0, 8.0), (-190.0, 8.05), (-165.0, 8.4),
             (-134.0, 8.95), (-120.0, 9.1)], 8)


def r_canon(y, ang):
    """rayon du canon à l'angle ang (degrés depuis le haut, vers la gauche)."""
    if y > Y_OCT:
        return _ap(y) / math.cos(math.radians((ang + 22.5) % 45.0 - 22.5))
    return float(_ro(y))


def canon_pt(u, y, h=0.0):
    """toile du canon (u = mm d'arc depuis le haut, y) -> point 3D, h au-dessus de la surface."""
    ang = u / (64.0 / 360.0)
    r = r_canon(y, ang) + h
    a = math.radians(ang)
    return Vector((r * math.sin(a), y, ZB + r * math.cos(a)))


# le filet maudit : une ligne de houle qui remonte de la bouche vers le chien ; 4 tronçons, sur le pan haut gauche
FILET_CANON = {      # (u, y)
    1: [(5.0, -232.0), (7.6, -226.5), (9.2, -219.5), (8.6, -211.5), (6.6, -203.5), (6.0, -195.0), (7.6, -187.0), (9.6, -180.5)],
    2: [(9.75, -178.8), (10.0, -171.0), (8.0, -163.0), (6.2, -155.0), (6.6, -146.5), (8.4, -139.5), (8.9, -134.4)],
    3: [(8.9, -127.4), (10.2, -119.0), (9.4, -110.0), (6.9, -101.5), (5.9, -92.5), (7.4, -83.5), (9.7, -75.0), (9.2, -66.5), (8.2, -60.8)]}
CROSSES_FILET = {    # crêtes qui s'enroulent : (tronçon, position 0..1, côté, élan, rayon)
    1: [(0.40, 1, 2.6, 1.35), (0.80, -1, 2.6, 1.25)], 2: [(0.16, 1, 2.6, 1.35), (0.62, -1, 2.6, 1.3)], 3: [(0.13, 1, 2.8, 1.5), (0.47, -1, 2.8, 1.5), (0.80, 1, 2.8, 1.45)]}

# ------------------------------------------------------------------ FÛT (coque) : un vrai plan pour les sabords
Y_F0, Y_F1, Y_PROUE = -56.5, -152.0, -176.0
Z_LISSE, Z_CHARN, PORT_L, PORT_H = 58.8, 55.6, 8.2, 7.4
Y_PORTS = (-69.0, -86.5, -104.0, -121.5, -139.0)
X_PLAN = lambda y, z: 12.2 + 0.0225 * (y + 58.0) + 0.16 * (Z_LISSE - z)          # flanc de la coque : un plan exact
_zf = table([(-176, 55.6), (-170, 52.8), (-163, 49.4), (-152, 46.6), (-130, 45.4), (-100, 44.6), (-56, 44.0)])
_zk = table([(-176, 52.6), (-171, 49.6), (-163, 45.8), (-152, 42.4), (-130, 39.0), (-100, 36.6), (-56, 34.6)])


def coupe_fut(y, plus=0.0, nf=2, nb=6):
    """demi-section gauche du fût, de la lisse à la quille : [(x, z, tv)]."""
    q = max(0.0, (Y_F1 - y) / (Y_F1 - Y_PROUE)) ** 1.9
    xh, zf, zk = X_PLAN(y, Z_LISSE), float(_zf(y)), float(_zk(y))
    xb = X_PLAN(y, zf)
    rb = float(_ro(min(y, -134.0))) * 0.97
    xh, xb = xh + (rb - xh) * q, xb + (rb * 0.72 - xb) * q
    out = [(xh + (xb - xh) * i / nf, Z_LISSE + (zf - Z_LISSE) * i / nf, 0.55 * i / nf) for i in range(nf + 1)]
    for i in range(1, nb + 1):
        a = math.pi / 2 * i / nb
        out.append((xb * math.cos(a) ** 0.80 if i < nb else 0.0, zf - (zf - zk) * math.sin(a) ** 0.95, 0.55 + 0.45 * i / nb))
    if plus:
        c = Vector((0.0, (Z_LISSE + zk) / 2 + 3))
        out = [((x + plus * (0.3 + 0.7 * x / max(1e-6, xb))) if x > 0 else 0.0, z - plus * (i / (nf + nb)) ** 2, t) for i, (x, z, t) in enumerate(out)]
    return out


# repère du flanc : avant = le long des charnières, t = vers le bas dans le plan, n = vers l'extérieur
FL_E = Vector((-0.0225, -1.0, 0.0)).normalized()                                   # vers la bouche
FL_T = Vector((0.16, 0.0, -1.0)).normalized()
FL_N = FL_E.cross(FL_T).normalized()
if FL_N.x < 0:
    FL_N = -FL_N
FL_T = FL_N.cross(FL_E).normalized()
if FL_T.z > 0:
    FL_T = -FL_T
N_AXE = 0.40                                                                       # l'axe est au nu du volet


def flanc(y, e, t, n, cote):
    """point du flanc : autour de la charnière du sabord centré en y ; e vers la bouche, t vers la quille, n dehors."""
    H = Vector((X_PLAN(y, Z_CHARN), y, Z_CHARN))
    return mir(H + FL_E * e + FL_T * t + FL_N * n, cote)


# ------------------------------------------------------------------ CHÂTEAU ARRIÈRE : surface paramétrée (v = mm le long du dos, w = mm en travers, h = hauteur)
DOS = [(15.5, 80.2), (20.0, 76.8), (26.0, 70.4), (32.5, 62.2), (38.2, 53.0), (42.4, 43.5), (45.2, 33.5), (47.0, 24.0), (48.2, 16.0)]
_dos = np.array([p[:2] for p in lisse_nd([tuple(map(float, p)) for p in DOS], 8)])
_ldos = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_dos, axis=0), axis=1))])
_wv = table([(-4, 7.6), (0, 8.2), (12, 10.6), (22, 13.6), (31, 15.6), (40, 16.0), (49, 15.5), (58, 14.2), (66, 12.9), (76, 12.4)])
PROF_COIN, EX_COIN = 9.0, 2.5
X_FENTE = 5.0                                                                      # demi-largeur de la fente du chien
V_CORN, V_FEN0, V_FEN1, V_BAS = 37.6, 39.2, 49.8, 52.0                               # corniche, fenêtres, appui
W_BAIE = 5.7                                                                       # pas des fenêtres


def dos_c(v):
    v = min(max(v, 0.0), float(_ldos[-1]))
    p = Vector((float(np.interp(v, _ldos, _dos[:, 0])), float(np.interp(v, _ldos, _dos[:, 1]))))
    a, b = max(v - 0.8, 0.0), min(v + 0.8, float(_ldos[-1]))
    t = Vector((float(np.interp(b, _ldos, _dos[:, 0]) - np.interp(a, _ldos, _dos[:, 0])), float(np.interp(b, _ldos, _dos[:, 1]) - np.interp(a, _ldos, _dos[:, 1])))).normalized()
    return p, t, Vector((-t.y, t.x))                                               # point, tangente (vers le bas), normale dehors


_COIN = {}


def coin(W):
    """demi-section du dos : longueur d'arc -> (x, profondeur, nx, nn)."""
    k = round(W, 2)
    if k not in _COIN:
        q = np.linspace(0, math.pi / 2, 90)
        x, a = W * np.sin(q) ** (2 / EX_COIN), np.cos(q) ** (2 / EX_COIN)
        s = PROF_COIN * (1 - a)
        L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(s)))])
        nx, nn = (x / W) ** (EX_COIN - 1) / W, a ** (EX_COIN - 1) / PROF_COIN
        n = np.hypot(nx, nn)
        _COIN[k] = (L, x, s, nx / n, nn / n)
    return _COIN[k]


def st_pt(v, w, h=0.0):
    """point du château arrière ; au-delà du coin on continue tout droit sur le flanc."""
    p, t, n = dos_c(v)
    L, x, s, nx, nn = coin(float(_wv(v)))
    q = abs(w)
    sg = 1.0 if w >= 0 else -1.0
    X, S, a, b = (float(np.interp(q, L, c)) for c in (x, s, nx, nn))
    S += max(0.0, q - float(L[-1]))
    X, S = X + a * h, S - b * h
    return Vector((sg * X, p.x - n.x * S, p.y - n.y * S))


def w_fente(v):
    """distance en travers du bord de la fente du chien."""
    L, x, _, _, _ = coin(float(_wv(v)))
    return float(np.interp(X_FENTE, x, L))


# ------------------------------------------------------------------ CHIEN (abattu) : col de cygne (y, z, demi-épaisseur dans le plan, demi-largeur x)
CHIEN = [(20.6, 36.4, 4.4, 3.2), (20.4, 43.0, 4.4, 3.2), (21.6, 50.0, 3.5, 3.2), (25.0, 56.4, 2.9, 3.2), (29.4, 61.4, 2.8, 3.1), (30.4, 65.8, 2.8, 3.1), (28.0, 68.8, 2.6, 3.2)]
ERGOT = [(29.6, 65.6, 2.3, 2.5), (33.6, 66.6, 1.9, 2.3), (37.0, 69.4, 1.6, 2.6), (38.4, 73.2, 1.35, 3.2), (37.8, 76.8, 1.0, 3.3), (36.4, 79.0, 0.5, 2.2)]
AXE_TETE = Vector((0.0, math.sin(math.radians(9.0)), math.cos(math.radians(9.0))))      # des mâchoires vers la vis
AV_TETE = Vector((0.0, -AXE_TETE.z, AXE_TETE.y))                                       # vers l'avant, là où mord le silex
TETE = Vector((0.0, 26.6, 69.6))                                                        # milieu de la mâchoire du bas


def contour(P, marge):
    P = lisse_nd([tuple(map(float, p)) for p in P], 2)
    V = [Vector(p[:2]) for p in P]
    g, d = [], []
    for i, p in enumerate(V):
        t = (V[min(i + 1, len(V) - 1)] - V[max(i - 1, 0)]).normalized()
        n = Vector((-t.y, t.x)) * (P[i][2] + marge)
        g.append(tuple(p + n))
        d.append(tuple(p - n))
    t = (V[1] - V[0]).normalized() * (marge + 0.8)
    g[0], d[0] = tuple(Vector(g[0]) - t), tuple(Vector(d[0]) - t)
    t = (V[-1] - V[-2]).normalized() * marge
    g[-1], d[-1] = tuple(Vector(g[-1]) + t), tuple(Vector(d[-1]) + t)
    return g + list(reversed(d))


def rect_tete(av0, av1, h0, h1, marge=0.0):
    c = Vector((TETE.y, TETE.z))
    a, h = Vector((AV_TETE.y, AV_TETE.z)), Vector((AXE_TETE.y, AXE_TETE.z))
    return [tuple(c + a * x + h * y) for x, y in ((av0 - marge, h0 - marge), (av1 + marge, h0 - marge), (av1 + marge, h1 + marge), (av0 - marge, h1 + marge))]


# ------------------------------------------------------------------ CROSSE : pistolet ancien, qui file vers l'arrière et s'évase
COL_A, COL_B = Vector((13.0, 1.0)), Vector((48.4, 17.5))                              # coupe carcasse / crosse
AVANT_CROSSE = [(13.0, 1.0), (16.2, -9.0), (19.8, -21.0), (23.8, -35.0), (28.2, -49.0), (33.0, -62.5), (37.8, -75.5), (41.4, -87.5), (43.0, -98.5)]
ARRIERE_CROSSE = [(48.4, 17.5), (50.0, 6.0), (51.8, -7.0), (54.6, -21.5), (59.6, -37.0), (66.6, -51.5), (74.4, -65.0), (81.0, -77.5), (85.0, -90.0)]
LARGEUR_CR = [12.6, 12.4, 12.2, 12.2, 12.4, 12.8, 13.6, 14.7, 15.9, 16.6]


def ligne_crosse(n):
    m = lambda L: [Vector((p[0], p[1])) for p in spline([(a, b, 0) for a, b in L], 4)]
    return reechantillonner(m(AVANT_CROSSE), n), reechantillonner(m(ARRIERE_CROSSE), n)


LCR = ligne_crosse(201)
MIL_CR = [(a + b) / 2 for a, b in zip(*LCR)]
L_CR = sum((b - a).length for a, b in zip(MIL_CR, MIL_CR[1:]))                         # longueur de la crosse le long de son milieu


def crosse_pt(s, ph, kk=1.0, ex=2.3, h=0.0):
    """point de la crosse : s = 0 (collet) à 1 (calotte), ph = 0 dos, pi/2 flanc gauche, pi = devant ; h = mm au-dessus."""
    av, ar = LCR
    x = min(max(s, 0.0), 1.0) * 200
    i = min(int(x), 199)
    t = x - i
    F, Bk = av[i].lerp(av[i + 1], t), ar[i].lerp(ar[i + 1], t)
    mid, demi = (F + Bk) / 2, (Bk - F) / 2
    W = interp(LARGEUR_CR, s)
    c, sn = math.cos(ph), math.sin(ph)
    u, xx = math.copysign(abs(c) ** (2 / ex), c), math.copysign(abs(sn) ** (2 / ex), sn)
    p = Vector((W * xx * kk, mid.x + demi.x * u * kk, mid.y + demi.y * u * kk))
    if h:
        n = Vector((xx / W, demi.x * u / demi.length_squared, demi.y * u / demi.length_squared)).normalized()
        p += n * h
    return p


CAL_S = 0.955                                                                       # la calotte commence là
_a, _b = LCR[0][200], LCR[1][200]
CAL_V = Vector((0.0, _b.x - _a.x, _b.y - _a.y)).normalized()                         # haut du crâne : vers le dos de l'arme
CAL_U = Vector((1.0, 0.0, 0.0))
CAL_N = CAL_U.cross(CAL_V)
if CAL_N.z > 0:
    CAL_N = -CAL_N
CAL_C = Vector((0.0, (_a.x + _b.x) / 2, (_a.y + _b.y) / 2))
CAL_RV, CAL_RU = (_b - _a).length / 2, LARGEUR_CR[-1]
print("crosse : %.0f mm ; calotte centre (%.1f, %.1f), normale (%.2f, %.2f), demi-axes %.1f x %.1f" % (L_CR, CAL_C.y, CAL_C.z, CAL_N.y, CAL_N.z, CAL_RU, CAL_RV))

charger("gravures_pirate.py")
charger("matieres_pirate.py")
MAT.update(creer_materiaux())
if EN_DIRECT:
    B["montrer"](Vector((0.0, -0.08, 0.005)), 0.52)
print("gravures et matières prêtes (%.1f s)" % (time.time() - T0))
charger("pieces_pirate.py")
charger("suite_pirate.py")
