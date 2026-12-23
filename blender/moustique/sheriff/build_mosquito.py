# -*- coding: utf-8 -*-
"""
SIX SHOTS — Sheriff « MOSQUITO » (LEGENDARY) : un moustique tigre devenu revolver.
Contrats : docs/moustique/CONTRAT_SHERIFF.md + DIRECTION_ARTISTIQUE.md (+ docs/skins_basiques/CONTRAT_MODELE.md §2-4).

Intention : chaque morceau de l'insecte EST une pièce du revolver.
  - THORAX = l'arrière de la carcasse, bossu, 5 tergites de laque qui se recouvrent ; entre eux la membrane s'allume (1 par kill) ;
  - TÊTE = l'avant de la carcasse : un oeil à facettes par flanc sous une arcade sévère ;
  - TROMPE = le canon : fourreau en gouttière, ouvert sur le dessus, l'aiguille dedans, 4 gouttes de lumière dessous ;
    bouche = aiguille taillée en biseau (trou rond), deux palpes à bout d'argent ;
  - AILES = deux par flanc, en toit de part et d'autre du canon, nervures en relief ;
  - BARILLET = l'abdomen gorgé : 6 chambres, 6 ampoules de sérum ; CROSSE = l'abdomen annelé ;
  - PATTES = 4 repliées sous le canon, le pontet (une patte), le chien (la patte arrière relevée).

Lancer :
  en direct (Blender du user, verrou blender/.verrou_blender pris d'abord) :
      p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\moustique\\sheriff\\build_mosquito.py"
      exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
  arrière-plan (UV, cuisson 2048, rendus, export) :
      "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
      MQ_ETAPES=geo     : géométrie + contrôles
      MQ_ETAPES=apercu  : + rendus rapides sans cuisson dans MQ_APERCU_DIR (MQ_PLANS=jeu,couchee,5kills,ads,hero,dos... ; MQ_ECH)
      MQ_ETAPES=tout    : tout (défaut)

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

ID = "Mosquito"
D = r"C:\Users\User\Documents\SixShots\blender\moustique\sheriff"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("MQ_ETAPES", "tout")
APERCU_DIR = os.environ.get("MQ_APERCU_DIR", "") or os.path.join(D, "apercu")
NOM_SCENE = "Mosquito_Sheriff"
BUDGET = (14000, 20000)
B["BUDGET"] = BUDGET
T0 = time.time()


def preparer():
    """Scène « Mosquito_Sheriff » (en direct) ou scène vidée (arrière-plan) + collection du même nom vidée.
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


for _f in ("outils_mosquito.py", "matieres_mosquito.py"):
    exec(compile(open(os.path.join(D, _f), encoding="utf-8").read(), os.path.join(D, _f), "exec"), globals())
MAT.update(creer_materiaux())
if EN_DIRECT:
    B["montrer"](Vector((0.0, -0.08, 0.005)), 0.52)
print("matériaux prêts (%.1f s)" % (time.time() - T0))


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


def anneau_y(bm, y, r0, h, demi, seg=18, c=(0.0, 60.0), mat=0):
    """anneau bombé autour d'un axe parallèle à Y : fermé, donc visible aussi par la fente du fourreau."""
    bm_revolution(bm, [(y - demi, r0 - 0.7), (y - demi, r0 + h * 0.45), (y - demi * 0.5, r0 + h), (y + demi * 0.5, r0 + h), (y + demi, r0 + h * 0.45)], seg, c, mats=[mat] * 5)


# =================================================================== COTES (mm)
ZB = 60.0                              # axe du canon = chambre du haut
OFF_CH = 13.5                          # rayon du cercle des chambres
ZC = ZB - OFF_CH                       # 46.5 : axe du barillet
CY0, CY1 = -42.5, 5.5                  # face avant / arrière du barillet
R_BAR = 21.0
R_CH = 4.7
R_FEN = 24.6                           # fenêtre du barillet (ampoules comprises)
VISEE_Z = 89.0
Z_CRAN, Y_CRAN = 84.9, 9.0
Z_GUIDON, Y_GUIDON = 88.7, -206.0
PRISE = Vector((0.0, 0.028, -0.014))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DETENTE = Vector((0.0, -0.0075, 0.0115))
AXE_GRUE = Vector((0.0090, -0.0455, 0.0140))
BOUT = Vector((0.0, -0.2385, ZB / 1000))
CAM_ADS = Vector((0.0, 0.028 + 0.3087, VISEE_Z / 1000))

V3 = lambda x, y, z: Vector((x, y, z)) / 1000.0     # mm -> m

# --- THORAX : surface paramétrée (th = angle depuis le haut, vers l'arrière ; ph = angle vers le flanc ; h = hauteur sur la surface)
P0 = (9.0, 34.0)
EX = 2.25
_R, _W = table([(-30, 47.0, 8.6), (-15, 47.6, 9.6), (0, 48.3, 11.0), (20, 48.3, 13.6), (40, 46.8, 15.6), (60, 44.6, 16.6), (80, 42.2, 16.4), (100, 40.2, 15.2),
                (120, 38.6, 13.6), (145, 36.6, 12.4)])
TK = {5: 17.0, 4: 35.0, 3: 53.0, 2: 73.0, 1: 94.0}      # centre des 5 lumières
SWING = 27.0                                            # elles plongent vers les flancs : des côtes, jamais des traits droits
PHE = 80.0                                              # bout des plaques
X_FENTE = 4.4                                           # demi-largeur de la fente du chien


def th_pt(th, ph, h):
    a, p = math.radians(th), math.radians(ph)
    R, W = float(_R(th)), float(_W(th))
    c = max(0.0, math.cos(p)) ** (2 / EX)
    s = math.copysign(abs(math.sin(p)) ** (2 / EX), p)
    q = (R + h) * c
    return Vector(((W + h) * s, P0[0] + math.sin(a) * q, P0[1] + math.cos(a) * q))


def th_ligne(k, ph):
    p = math.radians(abs(ph))
    return TK[k] + SWING * (1 - math.cos(p)) + 1.1 * math.sin(3.1 * p + 1.7 * k)


def th_larg(k, ph):
    """largeur de la lumière (mm) : gonflée au dos, effilée sur le flanc, irrégulière."""
    p = math.radians(abs(ph))
    return (3.7 + 0.25 * (k == 3)) * max(0.0, math.cos(p * 0.98)) ** 0.75 * (1 + 0.20 * math.sin(5.0 * p + 2.1 * k)) + 0.25


def th_deg(th, ph, mm_):
    """mm le long du dos -> degrés."""
    c = max(0.12, math.cos(math.radians(ph))) ** (2 / EX)
    return math.degrees(mm_ / (float(_R(th)) * c))


def ph_fente(th):
    """angle du bord de la fente du chien (x = X_FENTE)."""
    return math.degrees(math.asin((X_FENTE / float(_W(th))) ** (EX / 2)))


FENDUES = (5, 4, 3)                                     # plaques et lumières coupées en deux par le chien


def segments(k, bout):
    if k in FENDUES:
        a = ph_fente(TK[k])
        return [(a, bout), (-bout, -a)]
    return [(-bout, bout)]


# --- CANON
_ro = table([(-226, 7.4), (-214, 8.6), (-200, 8.7), (-180, 8.9), (-150, 9.4), (-120, 10.1), (-95, 10.9), (-80, 11.6), (-66, 12.4)])
_al = table([(-226, 2.0), (-206, 2.0), (-201, 12.0), (-194, 30.0), (-180, 41.0), (-150, 46.0), (-110, 49.0), (-96, 46.0), (-88, 34.0), (-82, 12.0), (-77, 2.0), (-60, 2.0)], 6)
EP_F = 1.9                             # épaisseur du fourreau
Y_PONTS = (-111.0, -144.0, -174.0)     # anneaux d'argent qui ferment la fente entre deux gouttes
Z_AIG, R_AIG = 62.2, 3.1               # l'aiguille couchée dans la gouttière

# --- OEIL (flanc gauche ; le droit est le miroir)
O_N = Vector((0.88, 0.36, 0.31)).normalized()
O_C = Vector((5.2, -60.5, 60.8))       # centre de la sphère
O_RS, O_RB = 11.6, 9.9                 # rayon de la sphère, rayon du cercle visible

# --- AILES
L_AILE = 101.0
SR_AILE = {1: 87.0, 2: 40.0}           # début de l'arrondi du bout (grande lame, lobe)
H_AILE = Vector((8.8, -62.0, 75.8))    # charnière
POSE_AILE, OUV_JEU, OUV_MAX = 18.0, 40.0, 75.0


def base_ortho(s, n):
    s = Vector(s).normalized()
    n = Vector(n)
    n = (n - s * n.dot(s)).normalized()
    return s, n


def axe_ailes():
    """axe oblique : de « couchée en toit contre le canon » à « grande ouverte, face au joueur »."""
    s0, n0 = base_ortho((0.045, -1.0, -0.020), (0.52, 0.0, 0.85))
    s1, n1 = base_ortho((0.93, -0.33, -0.16), (0.36, 0.78, 0.50))
    F0 = Matrix((s0, n0, s0.cross(n0))).transposed()
    F1 = Matrix((s1, n1, s1.cross(n1))).transposed()
    q = (F1 @ F0.transposed()).to_quaternion()
    ax, an = q.to_axis_angle()
    print("aile : axe %s, rotation idéale %.1f deg" % (tuple(round(c, 3) for c in ax), math.degrees(an)))
    return ax.normalized(), s0, n0


AX_AILE, S_AILE0, N_AILE0 = axe_ailes()
_Rp = Matrix.Rotation(math.radians(POSE_AILE), 3, AX_AILE)
S_AILE, N_AILE = _Rp @ S_AILE0, _Rp @ N_AILE0
C_AILE = S_AILE.cross(N_AILE)
if C_AILE.x < 0:
    C_AILE = -C_AILE


def mir(v, cote):
    return Vector((v[0] * cote, v[1], v[2]))


def axe_mir(a, cote):
    """un axe de rotation est un pseudo-vecteur : même angle positif = même geste sur les deux flancs."""
    return Vector(a) if cote > 0 else Vector((a[0], -a[1], -a[2]))


COTES = ((1.0, "G"), (-1.0, "D"))
PIVOTS = []                            # -> fiche.json

# =================================================================== 1) CARCASSE : sculpture par champ de distance
PROFIL_C = [(12, 80.4), (2, 80.2), (-12, 77.8), (-28, 76.2), (-42, 76.0), (-54, 76.4), (-64, 73.6), (-71, 67), (-73, 59), (-71, 51), (-66.5, 44), (-61.5, 36), (-57.5, 27),
            (-53.5, 18), (-47.5, 10.8), (-38, 7.6), (-22, 6.0), (-6, 4.6), (6, 2.6), (14, -1), (28, -3), (40, 4), (44.5, 13), (43.6, 24), (41, 38), (36, 53), (29, 65), (21, 73)]
PAS_SDF = float(os.environ.get("MQ_PAS", "0.45"))
TRI_CARCASSE = int(os.environ.get("MQ_TRI_CARCASSE", "1770"))
COL_A, COL_B = Vector((13.0, 1.0)), Vector((48.6, 19.5))         # coupe carcasse / crosse

# --- chien (abattu) : ligne moyenne (y, z, demi-épaisseur dans le plan, demi-largeur x)
CHIEN = [(20.4, 36.8, 4.2, 3.0), (21.4, 45.0, 4.4, 3.0), (23.0, 53.0, 3.8, 3.0), (25.6, 61.0, 3.6, 3.1), (29.4, 67.6, 3.4, 3.2), (34.4, 71.6, 2.5, 2.9), (39.6, 75.0, 2.2, 3.2), (44.0, 78.2, 1.9, 3.9),
         (47.2, 81.8, 1.4, 3.3), (48.6, 85.0, 0.6, 1.5)]


def contour_chien(marge):
    P = [Vector((a, b)) for a, b, _, _ in CHIEN]
    g, d = [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = Vector((-t.y, t.x)) * (CHIEN[i][2] + marge)
        g.append(tuple(p + n))
        d.append(tuple(p - n))
    t = (P[1] - P[0]).normalized() * (marge + 0.8)               # marge aussi sous le pied du chien
    g[0], d[0] = tuple(Vector(g[0]) - t), tuple(Vector(d[0]) - t)
    return g + list(reversed(d))


def pli(e, premier, periode):
    """tuiles : creux net juste après chaque lèvre, puis la surface remonte doucement (0..1)."""
    f = np.mod((e - premier) / periode, 1.0)
    return np.where(f < 0.16, rampe_np(f, 0.0, 0.16), (1.0 - np.clip((f - 0.16) / 0.84, 0.0, 1.0)) ** 1.25)


def champ_carcasse():
    lo, hi = (0.0, -80.0, -10.0), (22.0, 54.0, 92.0)
    X, Y, Z = axes_grille(lo, hi, PAS_SDF)
    # corps : profil extrudé, taille de guêpe au-dessus du barillet, sternum fin dessous
    prof = dist_poly([tuple(p) for p in spline(PROFIL_C, 5, ferme=True)], Y, Z)
    W = 6.6 + 2.6 * rampe_np(Y, -6.0, 10.0) + 1.6 * rampe_np(Z, 30.0, 12.0) * rampe_np(Y, -52.0, -36.0) + 1.0 * rampe_np(Y, -44.0, -58.0) * rampe_np(Z, 40.0, 60.0)
    d = smax(prof, X - W, 4.2)
    # coeur du thorax, en retrait sous les plaques
    dy, dz = Y - P0[0], Z - P0[1]
    th = np.degrees(np.arctan2(dy, dz))
    rho = np.sqrt(dy ** 2 + dz ** 2)
    R_, W_ = _R(th).astype(np.float32), _W(th).astype(np.float32)
    a, b = (rho / R_) ** (EX / 2), (X / W_) ** (EX / 2)
    ph = np.arctan2(b, a)
    k0 = np.sqrt(a ** 2 + b ** 2) ** (2 / EX) + 1e-6
    ligne1 = TK[1] + SWING * (1 - np.cos(ph)) + 1.1 * np.sin(3.1 * ph + 1.7) + 2.2
    ins = 3.2 * (1.0 - rampe_np(th, ligne1, ligne1 + 3.0)) * rampe_np(ph, 1.48, 1.20)
    dt = (k0 - 1.0) * np.sqrt(rho ** 2 + X ** 2) / k0 + ins
    dt = np.where(np.abs(th) > 150, 20.0, dt)
    dt = smax(dt, -1.0 - Y, 2.0)
    d = smin(d, dt, 3.0)
    # joue de recul : un bouclier ovale derrière le barillet, d'où partent les plaques
    joue = dist_ellipsoide((X - 9.4, Y - 13.0, Z - 38.0), (8.2, 7.6, 19.0))
    d = smin(d, joue, 2.6)
    # tête
    tete = dist_ellipsoide((X, Y + 60.0, Z - 61.0), (13.4, 15.0, 15.6))
    d = smin(d, tete, 5.0)
    d = smin(d, np.maximum(np.sqrt(X ** 2 + (Z - ZB) ** 2) - 12.9, np.maximum(-78.0 - Y, Y + 62.0)), 3.0)
    # arcade : une paupière de laque qui descend vers l'avant, au-dessus de l'oeil (l'air sévère)
    arc = dist_tube(X, Y, Z, [(6.0, -47.0, 73.0), (10.4, -52.0, 73.6), (13.3, -58.0, 71.0), (12.8, -66.0, 66.2), (10.2, -74.0, 61.2)], [1.6, 2.4, 2.6, 2.0, 1.0])
    d = smin(d, arc, 2.6)
    # orbite : l'oeil est serti, un filet d'ombre tout autour
    qx, qy, qz = X - O_C.x, Y - O_C.y, Z - O_C.z
    n = qx * O_N.x + qy * O_N.y + qz * O_N.z
    r = np.sqrt(np.maximum(0.0, qx ** 2 + qy ** 2 + qz ** 2 - n ** 2))
    fond = math.sqrt(O_RS ** 2 - O_RB ** 2)
    d = smax(d, -np.maximum(r - (O_RB + 0.10 + 0.40 * np.maximum(0.0, n - fond - 0.6)), fond - 3.2 - n), 0.6)
    # hanches des pattes
    for (px, py, pz), rr in HANCHES:
        d = smin(d, np.sqrt((X - px) ** 2 + (Y - py) ** 2 + (Z - pz) ** 2) - rr, 2.0)
    # fente du chien : tout ce qu'il balaie (abattu -> armé 24 deg + marge), ouverte vers l'arrière et le haut
    contour = [tuple(p) for p in contour_chien(1.1)]
    fente = None
    for k in range(17):
        an = math.radians(31.0) * k / 16
        c, s = math.cos(an), math.sin(an)
        ya, za = AXE_CHIEN.y * 1000, AXE_CHIEN.z * 1000
        pol = [(ya + c * (y - ya) + s * (z - za), za - s * (y - ya) + c * (z - za)) for y, z in contour]
        q = dist_poly(pol, Y, Z)
        fente = q if fente is None else np.minimum(fente, q)
    nez = np.maximum(np.maximum(13.4 - Y, Y - 30.0), np.maximum(57.0 - Z, Z - 67.6))
    fente = np.minimum(np.minimum(fente, nez), np.maximum(np.maximum(13.4 - Y, 66.0 - Z), Z - 82.0))
    d = smax(d, -np.maximum(fente, X - (X_FENTE - 0.3)), 0.6)
    # passage des ampoules quand le barillet bascule : arc autour de l'axe de la grue
    q0 = np.sqrt((X - AXE_GRUE.x * 1000) ** 2 + (Z - AXE_GRUE.z * 1000) ** 2)
    for rr, y0, y1 in ((57.7, CY0 - 0.6, -0.6), (56.0, -2.0, CY1 + 0.3), (52.9, CY1 - 1.0, CY1 + 2.2)):      # ampoules, bague, culots
        d = smax(d, -np.maximum(np.maximum(np.maximum(q0 - rr, 56.0 - Z), 3.0 - X), np.maximum(y0 - Y, Y - y1)), 0.9)
    # sternites sous le barillet : trois petites tuiles ; suture en arc sous le thorax (relief seul, jamais une veine peinte)
    e = Y + 0.42 * (Z - 12.0) + 0.010 * (Z - 12.0) ** 2
    d = d + 0.85 * pli(-e, -3.0, 13.5) * rampe_np(Z, 23.0, 19.0) * rampe_np(Y, 6.0, 0.0) * rampe_np(Y, -47.0, -42.0)
    for S_, prof_ in (([(4.0, 27.0), (12.0, 17.0), (24.0, 11.6), (37.0, 11.0), (50.0, 15.0)], 0.9), ([(-59.0, 45.0), (-55.0, 36.0), (-50.5, 26.0), (-47.0, 14.0)], 0.0)):
        if prof_:
            P_ = [tuple(p) for p in spline([(a, b, 0.0) for a, b in S_], 4)]
            q = dist_tube(X * 0.0, Y, Z, [(0.0, a, b) for a, b, _ in P_], [0.0] * len(P_))
            d = d + prof_ * np.exp(-(q / 0.95) ** 2)
    # coupe franche sous le collet
    c = (COL_B - COL_A).normalized()
    plan = -((Y - COL_A.x) * -c.y + (Z - COL_A.y) * c.x) - 1.5
    d = np.where(Y > 9.0, smax(d, plan, 0.6), d)
    return d, lo


# --- pattes repliées : (angle du plan tangent sous l'horizontale, y de la hanche, [(avance, montée, rayon)])
PATTES = {      # longueurs, genoux et plans réglés au calcul : ±10 deg chacune, dans tous les sens, sans toucher ni l'autre, ni le fourreau, ni l'aile couchée
    1: dict(beta=2.5, y=-74.0, r0=3.7, r1=2.4, pts=[(0, -0.5, 2.7), (7.5, 1.9, 2.6), (16.1, 4.1, 2.4), (21.0, 4.6, 2.8), (25.8, 3.7, 2.1), (35.5, 0.6, 1.8), (45.2, -2.0, 1.75), (48.9, -2.4, 2.1), (52.7, -2.1, 1.5), (60.2, -1.3, 1.1), (67.7, -1.2, 0.5)]),
    2: dict(beta=52.8, y=-67.0, r0=3.5, r1=2.6, pts=[(0, 0.0, 2.6), (4.4, 1.5, 2.5), (7.9, 2.6, 2.3), (10.6, 2.9, 2.6), (13.2, 2.3, 2.0), (18.5, -0.2, 1.7), (22.9, -2.3, 1.6), (25.1, -2.8, 1.9), (27.7, -2.5, 1.4), (31.7, -1.2, 1.0), (35.2, 0.2, 0.5)])}


def patte_repere(i, cote):
    """(hanche, avant, montée, normale) du plan tangent au fourreau où vit la patte."""
    p = PATTES[i]
    b = math.radians(p["beta"])
    N = Vector((math.cos(b), 0.0, -math.sin(b)))
    y0, y1 = p["y"], p["y"] - p["pts"][-1][0]
    r0 = float(_ro(min(y0, -66.0))) + p["r0"]
    r1 = float(_ro(y1)) + p["r1"]
    h = Vector((0.0, y0, ZB)) + N * r0
    b_ = Vector((0.0, y1, ZB)) + N * r1
    F = (b_ - h).normalized()
    N2 = (N - F * N.dot(F)).normalized()
    T = N2.cross(F)
    if T.z < 0:
        T = -T
    return mir(h, cote), mir(F, cote), mir(T, cote), mir(N2, cote)


HANCHES = []
for _i in (1, 2):
    _h, _F, _T, _N = patte_repere(_i, 1.0)
    _q = _h + _T * PATTES[_i]["pts"][0][1] - _N * 1.6
    HANCHES.append((tuple(_q), 4.2))


def _coupe_1(bm):
    bm_cyl(bm, R_FEN, CY0 - 0.9, CY1 + 2.3, (0.0, ZC), seg=44)                       # fenêtre du barillet
    bm_boite(bm, (4.0, -48.8, 6.0), (50.0, -42.8, 40.0))                              # logement de la grue
    bm_boite(bm, (-3.2, -13.5, -4.0), (3.2, 2.0, 16.5))                               # fente de la détente


def _coupe_2(bm):
    bm_boite(bm, (-5.2, -48.8, 38.0), (50.0, -42.8, 53.0))                            # moyeu de la grue


def tailler(me, constructeurs):
    """coupes franches (booléens exacts) dans la sculpture DENSE : un maillage propre, donc jamais de copeau."""
    o = bpy.data.objects.new("tmp_taille", me)
    COLL.objects.link(o)
    outils = []
    for f in constructeurs:
        bm = bmesh.new()
        en_mm(f)(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mc = bpy.data.meshes.new("tmp_outil")
        bm.to_mesh(mc)
        bm.free()
        c = bpy.data.objects.new("tmp_outil", mc)
        COLL.objects.link(c)
        outils.append(c)
        m = o.modifiers.new("Coupe", "BOOLEAN")
        m.operation, m.object = "DIFFERENCE", c
        try:
            m.solver = "MANIFOLD"
        except TypeError:
            m.solver = "EXACT"
    vl = SCENE.view_layers[0]
    vl.update()
    out = bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph), depsgraph=vl.depsgraph)
    for x in [o] + outils:
        bpy.data.objects.remove(x, do_unlink=True)
    print("taille : %d -> %d faces (%.1f s)" % (len(me.polygons), len(out.polygons), time.time() - T0))
    return out


def dater(me, angle):
    """arêtes vives au-delà de « angle » degrés."""
    bm = bmesh.new()
    bm.from_mesh(me)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(angle))
    bm.to_mesh(me)
    bm.free()


_champ, _lo = champ_carcasse()
_, ME_PLEIN = alleger("Corps", mailler_champ("Carcasse", _champ, _lo, PAS_SDF), 3000, lissages=2)
SURF = Surface(ME_PLEIN)                                       # surface où l'on pose le filet d'argent (avant les coupes)
ME_DENSE = tailler(ME_PLEIN, [_coupe_1, _coupe_2])
ME_LEGER, _ = alleger("Carcasse", ME_DENSE, TRI_CARCASSE, lissages=0, symetrie=False)
dater(ME_DENSE, 48)
piece("Coque", lambda bm: bm.from_mesh(ME_LEGER), "Corps_Carcasse", "LaqueCoque", vif=50)
if not EN_DIRECT and ETAPES == "tout":
    piece("Dense", lambda bm: bm.from_mesh(ME_DENSE), "DENSE", "LaqueCoque", vif=48)
print("carcasse (%.1f s)" % (time.time() - T0))


# ------------------------------------------------------------------ 2) THORAX : 5 tergites + la lumière entre eux
def _plaque(bm, k):
    for a, b in segments(k, PHE):
        N = 16 if len(segments(k, PHE)) == 1 else 8
        secs = []
        for i in range(N + 1):
            u = i / N
            ph = a + (b - a) * u
            ap = abs(ph)
            lib = th_ligne(k, ph)
            lip = lib - th_deg(lib, ph, th_larg(k, ph) / 2)
            if k == 5:
                deb = -11.0 + 44.0 * (1 - math.cos(math.radians(ap))) + 1.5 * math.sin(math.radians(ap) * 3)      # bord avant : un col arrondi
                prof = [(0.0, -2.6), (0.015, -0.4), (0.10, 0.45), (0.60, 0.95), (0.93, 0.70), (0.995, -0.35), (0.97, -2.8)]
            else:
                l2 = th_ligne(k + 1, ph)
                deb = l2 + th_deg(l2, ph, th_larg(k + 1, ph) / 2 - 0.9)
                if k == 2:
                    deb += 5.5 * doux(ap, 15.0, 5.0)            # encoche de pouce : le chien armé y descend
                prof = [(0.0, -2.8), (0.07, -0.9), (0.30, 0.35), (0.75, 0.98), (0.93, 0.70), (0.995, -0.35), (0.97, -2.8)]
            e = doux(ap, PHE, PHE - 20.0)                       # les bouts plongent sous la joue
            m = 1.0
            if k in FENDUES:
                m = doux(ap, ph_fente(TK[k]) - 1.0, ph_fente(TK[k]) + 6.0)      # bord de fente adouci
            secs.append([th_pt(deb + (lip - deb) * t, ph, (h - (1 - m) * 0.55) * e + (1 - e) * -2.9 if h > -2 else h) for t, h in prof])
        bm_loft(bm, secs)


for k in (5, 4, 3, 2, 1):
    pc("Tergite_%d" % k, lambda bm, k=k: _plaque(bm, k), "Corps_Carcasse", "LaquePlaque", vif=55)


def _lueur_thorax(bm, k):
    for a, b in segments(k, PHE - 7.0):
        N = 14 if len(segments(k, PHE)) == 1 else 7
        secs = []
        for i in range(N + 1):
            ph = a + (b - a) * i / N
            g = th_larg(k, ph)
            l = th_ligne(k, ph)
            bout = doux(abs(ph), PHE - 7.0, PHE - 22.0)
            pr = [(-0.5 * g - 0.7, -2.3), (-0.34 * g, -0.75), (0.0, -0.25), (0.34 * g, -0.75), (0.5 * g + 0.9, -2.5)]
            secs.append([th_pt(l + th_deg(l, ph, x * (0.35 + 0.65 * bout)), ph, h - 0.9 * (1 - bout)) for x, h in pr])
        bm_loft(bm, secs)


for k in range(1, 6):
    pc("Lueur_Thorax_%d" % k, lambda bm, k=k: _lueur_thorax(bm, k), "Lueur_Thorax_%d" % k, "Thorax", vif=0)
print("thorax (%.1f s)" % (time.time() - T0))


# ------------------------------------------------------------------ 3) OEIL COMPOSÉ : dôme de facettes hexagonales
def _facettes(bm, cote):
    """pavage d'hexagones plans posé sur la sphère : chaque facette renvoie la lumière à sa façon, comme l'oeil d'un insecte."""
    n = O_N
    u = Vector((0, 0, 1)).cross(n).normalized()
    w = n.cross(u)
    P = 2.72                                                    # pas entre deux facettes
    c = P / math.sqrt(3)
    lim = O_RS * math.asin(min(0.999, (O_RB + 1.2) / O_RS)) + 0.9
    vus = {}

    def som(a, b):
        cle = (round(a, 3), round(b, 3))
        if cle not in vus:
            rho = math.hypot(a, b)
            t = rho / O_RS
            q = (u * a + w * b) / max(1e-6, rho) * math.sin(t) + n * math.cos(t)
            vus[cle] = bm.verts.new(mir(O_C + q * O_RS, cote))
        return vus[cle]
    for i in range(-7, 8):
        for j in range(-7, 8):
            x, y = P * (i + j / 2), P * j * math.sqrt(3) / 2
            if math.hypot(x, y) > lim:
                continue
            h = [som(x + c * math.cos(math.radians(30 + 60 * q)), y + c * math.sin(math.radians(30 + 60 * q))) for q in range(6)]
            bm.faces.new(h if cote > 0 else list(reversed(h)))


def oeil(cote, lettre):
    pc("Facette_" + lettre, lambda bm: _facettes(bm, cote), "Facette_" + lettre, "Facette", vif=0, lisse=False, recalc=False)


for cote, lettre in COTES:
    oeil(cote, lettre)
print("oeil (%.1f s)" % (time.time() - T0))


# ------------------------------------------------------------------ 4) CANON : fourreau en gouttière, aiguille, gouttes de lumière, bouche
def _fourreau(bm):
    ys = [-66.0, -78.0, -81.0, -84.0, -88.0, -94.0, -104.0, -126.0, -152.0, -178.0, -189.0, -195.0, -199.0, -202.0, -205.0]
    secs = []
    NO, NI = 16, 6
    for y in ys:
        ro, al = float(_ro(y)), float(_al(y))
        ri = ro - EP_F
        pts = []
        for i in range(NO + 1):
            a = al + 4.5 + (360 - 2 * al - 9.0) * i / NO
            pts.append((a, ro))
        pts += [(360 - al, ro - 0.55), (360 - al, ri + 0.5)]
        for i in range(NI + 1):
            a = 360 - al - 5.0 - (360 - 2 * al - 10.0) * i / NI
            pts.append((a, ri))
        pts += [(al, ri + 0.5), (al, ro - 0.55)]
        secs.append([(r * math.sin(math.radians(a)), y, ZB + r * math.cos(math.radians(a))) for a, r in pts])
    nm = [0] * NO + [0, 0, 0] + [1] * NI + [1, 0, 0]
    bm_loft(bm, secs, mats=nm[:len(secs[0])])


pc("Fourreau", _fourreau, "Corps_Canon", ["Laque", "Ame"], vif=48)
pc("Aiguille_Fixe", lambda bm: bm_revolution(bm, [(-74.0, 0.2), (-74.0, R_AIG), (-203.6, R_AIG - 0.2), (-203.6, 0.2)], 12, (0.0, Z_AIG)), "Corps_Canon", "AcierPoli", vif=50)


def _labelle(bm):
    """bout de la trompe : le bourrelet qui guide l'aiguille."""
    bm_revolution(bm, [(-201.0, 5.75), (-201.0, 8.5), (-206.5, 9.2), (-211.0, 10.0), (-216.0, 9.6), (-220.0, 7.9), (-222.0, 6.3), (-221.4, 5.75)], 22, (0.0, ZB))


pc("Labelle", _labelle, "Corps_Canon", "Laque", vif=48)
GOUTTES = {4: (-85.0, -109.2), 3: (-112.8, -142.4), 2: (-145.6, -172.6), 1: (-175.4, -199.0)}


def _goutte(bm, k):
    """goutte étirée : tête ronde vers le barillet, queue vers la bouche ; l'aiguille la partage en deux croissants."""
    y0, y1 = GOUTTES[k]
    secs = []
    N = 10
    for i in range(N + 1):
        t = i / N
        t = t ** 1.25
        y = y0 + (y1 - y0) * t
        ri = float(_ro(y)) - EP_F
        w = (ri - 0.7) * (0.10 + 0.90 * min(1.0, (t / 0.26)) ** 0.6 * (1.0 - max(0.0, (t - 0.26) / 0.74)) ** 0.75)
        z = Z_AIG - 0.3
        secs.append([(x * w, y, z + h) for x, h in ((-1.0, -0.9), (-0.72, 0.25), (0.0, 0.7), (0.72, 0.25), (1.0, -0.9), (0.45, -2.2), (-0.45, -2.2))])
    bm_loft(bm, secs)


for k in range(1, 5):
    pc("Lueur_Trompe_%d" % k, lambda bm, k=k: _goutte(bm, k), "Lueur_Trompe_%d" % k, "Trompe", vif=0)


def _aiguille(bm):
    """aiguille d'hypodermique : tube au trou rond, bout taillé en biseau ; elle coulisse de 6 mm dans le bourrelet."""
    NS = 16
    RO, RI = 5.4, 4.15
    coupe = lambda z, j=0.0: -231.0 - j - (ZB + RO - z) / (2 * RO) * 15.0          # haut court, bas long
    anneaux = []
    for r, y in ((RO, -205.0), (RO, None), (RO - 0.25, "b"), (RI, "c"), (RI, -205.6)):
        ring = []
        for i in range(NS):
            a = 2 * math.pi * i / NS
            x, z = r * math.sin(a), ZB + r * math.cos(a)
            yy = y if isinstance(y, float) else coupe(z) + (0.45 if y is None else 0.0)
            ring.append(bm.verts.new((x, yy, z)))
        anneaux.append(ring)
    for q, (A_, B_) in enumerate(zip(anneaux, anneaux[1:])):
        for i in range(NS):
            j = (i + 1) % NS
            bm.faces.new((A_[i], A_[j], B_[j], B_[i])).material_index = 1 if q == 3 else 0
    bm.faces.new(anneaux[0])
    bm.faces.new(anneaux[-1]).material_index = 1


pc("Aiguille", _aiguille, "Aiguille", ["AcierPoli", "Ame"], vif=40)


def _guidon(bm):
    """une soie dressée, courbée vers l'arrière : lame fine, tête nette pour viser."""
    L = [(-218.0, -200.5, 67.0, 1.5), (-213.4, -202.0, 71.0, 1.4), (-210.2, -203.0, 76.0, 1.2), (-208.6, -203.6, 82.0, 1.05), (-207.8, -204.0, 86.4, 1.0), (-207.2, -204.4, Z_GUIDON, 0.9)]
    secs = []
    for y0, y1, z, e in lisse_nd(L, 2):
        ym = (y0 + y1) / 2
        secs.append([(0.0, y0, z), (e, y0 + 1.0, z), (e, y1 - 0.8, z), (0.0, y1, z), (-e, y1 - 0.8, z), (-e, y0 + 1.0, z)])
    bm_loft(bm, secs)


pc("Guidon", _guidon, "Corps_Canon", "Laque", vif=50)


# palpes : deux lames courtes à bout d'argent, de part et d'autre de la bouche
B_PALPE = math.radians(14.0)
H_PALPE = Vector((9.6 * math.cos(B_PALPE), -206.5, ZB + 9.6 * math.sin(B_PALPE)))
PALPE = [  # avance, écart à l'axe du canon, demi-hauteur, demi-épaisseur
    (-3.0, 9.2, 1.7, 1.1), (2.0, 10.4, 2.3, 1.4), (8.0, 11.5, 2.5, 1.4), (14.0, 11.5, 2.3, 1.3), (19.0, 10.6, 2.0, 1.2), (23.0, 9.6, 1.9, 1.15), (26.5, 8.7, 1.4, 0.9), (30.0, 7.9, 0.4, 0.3)]


def _palpe(bm, cote):
    e, t = Vector((math.cos(B_PALPE), 0, math.sin(B_PALPE))), Vector((-math.sin(B_PALPE), 0, math.cos(B_PALPE)))
    rings = []
    P = lisse_nd(PALPE, 2)
    for a, r, h, ep in P:
        c = Vector((0, H_PALPE.y - a, ZB)) + e * r
        rings.append([mir(c + e * (ep * math.cos(q)) + t * (h * math.sin(q)), cote) for q in (2 * math.pi * i / 6 for i in range(6))])
    v = [[bm.verts.new(p) for p in s] for s in rings]
    for i, (A_, B_) in enumerate(zip(v, v[1:])):
        for k in range(6):
            bm.faces.new((A_[k], A_[(k + 1) % 6], B_[(k + 1) % 6], B_[k])).material_index = 1 if P[i][0] >= 20.5 else 0
    bm.faces.new(v[0])
    bm.faces.new(v[-1]).material_index = 1


for cote, lettre in COTES:
    pc("Palpe_" + lettre, lambda bm, cote=cote: _palpe(bm, cote), "Palpe_" + lettre, ["Laque", "Argent"], vif=50)
    axe = Vector((-math.sin(B_PALPE), 0, math.cos(B_PALPE)))      # angle positif = s'écarte du canon
    PIVOTS.append(dict(pieces=["Palpe_" + lettre], point=mir(H_PALPE, cote) / 1000, axe=axe_mir(axe, cote), min_deg=0.0, max_deg=14.0, pose_deg=0.0, role="palpe", repere="AxePalpe_" + lettre))
print("canon (%.1f s)" % (time.time() - T0))


# ------------------------------------------------------------------ 5) AILES : membrane fermée et fine, nervures en relief
def contours_aile(k):
    """(longueur, bord d'attaque, bord de fuite) en fonction de l'avance s : c = travers, vers l'extérieur. Bout en demi-ellipse."""
    if k == 1:
        L, sr = L_AILE, SR_AILE[1]
        at = table([(0, -1.0), (8, -2.0), (20, -3.2), (40, -4.3), (62, -4.2), (80, -2.4), (101, 1.4)])
        fu = table([(0, 1.0), (7, 2.2), (14, 4.6), (24, 10.0), (38, 16.4), (54, 20.0), (70, 21.2), (84, 20.4), (101, 17.0)])
    else:
        L, sr = 50.0, SR_AILE[2]
        at = table([(0, -0.6), (6, -1.2), (14, -2.8), (26, -5.0), (38, -5.8), (50, -5.4)])
        fu = table([(0, 0.9), (6, 1.3), (14, 3.9), (24, 7.6), (36, 8.8), (50, 7.0)])

    def bord(sens):
        def f(s):
            m, w = (at(s) + fu(s)) / 2, (fu(s) - at(s)) / 2
            return m + sens * w * math.sqrt(max(0.0, 1.0 - max(0.0, (s - sr) / (L - sr)) ** 2))
        return f
    return L, bord(-1.0), bord(1.0)


A_LOBE = math.radians(35.0)            # le petit lobe s'écarte de la grande lame


def aile_pt(k, cote, s, v, h=0.0):
    """point de l'aile k : avance s, travers v (0 = attaque, 1 = fuite), hauteur h sur la membrane."""
    L, at, fu = AILE_F[k]
    c = float(at(s)) + (float(fu(s)) - float(at(s))) * v
    sr = SR_AILE[k]
    e = math.sqrt(max(0.0, 1.0 - max(0.0, (s - sr) / (L - sr)) ** 2))       # le galbe s'éteint avec la largeur : bout plat et net, jamais pincé
    if k == 1:
        z = e * 1.9 * math.sin(math.pi * v) * doux(s, 4, 40) - 5.0 * (s / L) ** 2 + e * 0.28 * (1 if int(round(v * 7)) % 2 else -1) * doux(s, 8, 25) * doux(s, L, L - 14) - 2.2 * (0.5 + e * (v - 0.5)) * doux(s, 20, 70)
        q = S_AILE * s + C_AILE * c + N_AILE * (z + h)
    else:
        z = e * 1.2 * math.sin(math.pi * v) * doux(s, 3, 20) - 0.5 - 1.1 * doux(s, 8, 26) - 2.2 * (s / L) ** 2 - 1.5 * (0.5 + e * (v - 0.5))
        S2 = S_AILE * math.cos(A_LOBE) + C_AILE * math.sin(A_LOBE)
        C2 = C_AILE * math.cos(A_LOBE) - S_AILE * math.sin(A_LOBE)
        q = S2 * (s + 2.0) + C2 * c + N_AILE * (z + h)
    return mir(H_AILE + q, cote)


AILE_F = {k: contours_aile(k) for k in (1, 2)}
FUME, GRENAT, SOMBRE, VIOLET = (128, 96, 140), (170, 40, 66), (72, 60, 90), (112, 78, 156)
BRONZE, BRONZE_VIF = (146, 70, 80), (104, 50, 62)


def aile_stations(k):
    """tranches : régulières, puis serrées dans l'arrondi du bout."""
    L, sr = AILE_F[k][0], SR_AILE[k]
    n, m = (9, 6) if k == 1 else (5, 4)
    return [sr * i / n for i in range(n)] + [sr + (L - sr) * math.sin(math.pi / 2 * i / m) for i in range(m)] + [L]


def couleur_membrane(k, s, v):
    L = AILE_F[k][0]
    t = s / L
    bord = max(doux(t, 0.80, 1.0), 0.85 * doux(v, 0.84, 1.0) * doux(t, 0.15, 0.5), 0.40 * doux(v, 0.10, 0.0) * doux(t, 0.4, 0.8))
    c = [a + (b - a) * doux(t, 0.0, 0.42) for a, b in zip(SOMBRE, FUME)]
    m = 0.55 * math.exp(-((t - 0.52) / 0.20) ** 2) * math.exp(-((v - 0.45) / 0.28) ** 2)
    c = [a + (b - a) * m for a, b in zip(c, VIOLET)]
    return [a + (b - a) * bord for a, b in zip(c, GRENAT)]


def _membrane(bm, k, cote):
    M = 7 if k == 1 else 4
    st = aile_stations(k)
    ep = 0.24
    col = bm.verts.layers.float_color.new("Col")

    def som(s, v, h):
        w = bm.verts.new(aile_pt(k, cote, s, v, h))
        w[col] = (*lin(couleur_membrane(k, s, v)), 1.0)
        return w
    H, Bb = [], []
    for s in st[:-1]:
        H.append([som(s, j / M, ep if 0 < j < M else 0.06) for j in range(M + 1)])
        Bb.append([som(s, j / M, -ep if 0 < j < M else -0.06) for j in range(M + 1)])
    pt = som(st[-1], 0.5, 0.0)
    for A_, B_ in ((H, 0), (Bb, 1)):
        for r, r2 in zip(A_, A_[1:]):
            for j in range(M):
                bm.faces.new((r[j], r[j + 1], r2[j + 1], r2[j]) if B_ == 0 else (r[j + 1], r[j], r2[j], r2[j + 1]))
        for j in range(M):
            bm.faces.new((A_[-1][j], A_[-1][j + 1], pt) if B_ == 0 else (A_[-1][j + 1], A_[-1][j], pt))
    n = len(H)
    for i in range(n - 1):
        for j in (0, M):
            bm.faces.new((H[i][j], H[i + 1][j], Bb[i + 1][j], Bb[i][j]))
    bm.faces.new((H[-1][0], pt, Bb[-1][0]))
    bm.faces.new((H[-1][M], pt, Bb[-1][M]))
    for j in range(M):
        bm.faces.new((H[0][j], H[0][j + 1], Bb[0][j + 1], Bb[0][j]))


def _nervures(bm, k, cote):
    """losanges qui traversent la membrane : relief des deux côtés. Bord d'attaque fort, 6 longues nervures, fourches, quelques traverses."""
    col = bm.verts.layers.float_color.new("Col")
    L = AILE_F[k][0]
    st = aile_stations(k)

    def brin(pts, r0, r1, ha=1.0):
        P = [Vector(aile_pt(k, cote, s, v)) for s, v in pts]
        nor = [(Vector(aile_pt(k, cote, s, v, 1.0)) - p).normalized() for (s, v), p in zip(pts, P)]
        n = len(P)
        rings = []
        for i in range(n):
            T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
            Sx = T.cross(nor[i]).normalized()
            r = r0 + (r1 - r0) * (i / (n - 1)) ** 0.8
            c = [a + (b - a) * (1 - pts[i][0] / L) for a, b in zip(BRONZE, BRONZE_VIF)]
            ring = [bm.verts.new(P[i] + q) for q in (Sx * r, nor[i] * (r * ha + 0.14), -Sx * r, -nor[i] * (r * ha + 0.14))]
            for w in ring:
                w[col] = (*lin(c), 1.0)
            rings.append(ring)
        for A_, B_ in zip(rings, rings[1:]):
            for j in range(4):
                bm.faces.new((A_[j], A_[(j + 1) % 4], B_[(j + 1) % 4], B_[j]))
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])
    ut = lambda a, b, n: [L * (a + (b - a) * i / n) for i in range(n + 1)]
    if k == 1:
        bout = [(st[i], 0.0) for i in range(len(st) - 1)] + [(L - 0.05, 0.5)]
        brin(bout, 0.88, 0.30)                                                       # bord d'attaque
        brin([(st[-2 - i], 1.0) for i in range(0, len(st) - 4)] [::-1] + [(L - 0.05, 0.5)], 0.22, 0.24)                   # ourlet du bord de fuite
        fins = {1: 0.95, 2: 0.98, 3: 0.985, 4: 0.97, 5: 0.93, 6: 0.86}
        for j in range(1, 7):
            brin([(s, j / 7) for s in ut(0.05 + 0.012 * j, fins[j], 8)], 0.62 - 0.03 * j, 0.24)
        for j, s0 in ((2, 0.60), (4, 0.55), (5, 0.42)):                              # fourches : la nervure se dédouble vers le bord
            brin([(L * s0, j / 7), (L * (s0 + 0.10), (j + 0.38) / 7), (L * (s0 + 0.22), (j + 0.50) / 7), (L * min(0.93, fins[j] - 0.01), (j + 0.50) / 7)], 0.34, 0.20)
        for j, s0 in ((0, 0.36), (1, 0.50), (2, 0.40), (3, 0.34), (4, 0.46)):        # traverses
            brin([(L * s0, j / 7), (L * (s0 + 0.015), (j + 1) / 7)], 0.26, 0.26)
    else:
        brin([(st[i], 0.0) for i in range(len(st) - 1)] + [(L - 0.05, 0.5)], 0.60, 0.26)
        brin([(st[-2 - i], 1.0) for i in range(0, len(st) - 3)][::-1] + [(L - 0.05, 0.5)], 0.22, 0.22)
        for j, f in ((1, 0.93), (2, 0.95), (3, 0.90)):
            brin([(s, j / 4) for s in ut(0.06, f, 5)], 0.42, 0.20)
        brin([(L * 0.50, 0.25), (L * 0.52, 0.5)], 0.22, 0.22)


for cote, lettre in COTES:
    for k in (1, 2):
        pc("Membrane_%s_%d" % (lettre, k), lambda bm, k=k, cote=cote: _membrane(bm, k, cote), "Membrane_%s_%d" % (lettre, k), "Membrane", vif=0)
        pc("Nervure_%s_%d" % (lettre, k), lambda bm, k=k, cote=cote: _nervures(bm, k, cote), "Nervure_%s_%d" % (lettre, k), "Nervure", vif=0)
        PIVOTS.append(dict(pieces=["Membrane_%s_%d" % (lettre, k), "Nervure_%s_%d" % (lettre, k)], point=mir(H_AILE, cote) / 1000, axe=axe_mir(AX_AILE, cote), min_deg=-POSE_AILE, max_deg=OUV_MAX - POSE_AILE,
                           pose_deg=POSE_AILE, role="aile", repere="AxeVoilure_" + lettre))
    # attache : une rotule d'acier cerclée d'argent, sertie dans la tête
    pc("Rotule_" + lettre, lambda bm, cote=cote: bm_ellipsoide(bm, mir(H_AILE + Vector((-0.4, 0.4, -0.6)), cote), Vector((3.4, 0, 0)), Vector((0, 3.8, 0)), Vector((0, 0, 3.0)), su=9, sv=5), "Corps_Carcasse", "Acier", vif=0)
print("ailes (%.1f s)" % (time.time() - T0))

# ------------------------------------------------------------------ 6) BARILLET, ampoules, cartouches, grue
CA = (0.0, ZC)


def pos_ch(a, r=OFF_CH):
    return (math.sin(a) * r, ZC + math.cos(a) * r)


def _noyau_b(bm):
    """six lobes ; entre eux une cannelure en goutte qui part de l'avant et meurt vers l'arrière."""
    sect = (0.0, 20.0, 24.0, 30.0, 36.0, 40.0)
    ys = [CY1, CY1 - 1.0, -2.0, -5.0, -9.0, -18.0, CY0 + 1.0, CY0]
    rings = []
    for y in ys:
        ring = []
        R = R_BAR - (1.0 if y in (CY1, CY0) else 0.0)
        for q in range(6):
            for d in sect:
                L = min(1.0, max(0.0, (-2.0 - y) / 22.0)) ** 0.6
                f = max(0.0, 1.0 - ((d - 30.0) / (4.5 + 5.5 * L)) ** 2) ** 0.5
                r = R - 3.0 * f * L
                t = math.radians(60 * q + d)
                ring.append(bm.verts.new((r * math.sin(t), y, ZC + r * math.cos(t))))
        rings.append(ring)
    m = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(m):
            bm.faces.new((A_[k], A_[(k + 1) % m], B_[(k + 1) % m], B_[k]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))


noyau = pc("Noyau", _noyau_b, "Barillet", "Acier", vif=34)
couper(noyau, en_mm(lambda bm: [bm_cyl(bm, R_CH, CY0 - 2, CY1 + 2, pos_ch(math.radians(60 * i)), seg=14) for i in range(6)]), mat="Ame")


def _bagues_b(bm):
    R = R_BAR
    bm_revolution(bm, [(CY1 - 1.0, R - 1.2), (CY1 - 1.0, R + 0.25), (CY1 - 1.8, R + 0.8), (CY1 - 3.6, R + 0.8), (CY1 - 4.4, R + 0.1), (CY1 - 4.4, R - 1.2)], 28, CA)


pc("Bagues_B", _bagues_b, "Barillet", "Argent", vif=40)
ejec = pc("Ejecteur", lambda bm: bm_cyl(bm, 9.2, CY1 - 0.5, CY1 + 0.8, CA, seg=18), "Barillet", "AcierPoli", vif=50)
couper(ejec, en_mm(lambda bm: [bm_cyl(bm, 5.4, CY1 - 2, CY1 + 2, pos_ch(math.radians(60 * i)), seg=10) for i in range(6)]))
pc("Moyeu", lambda bm: bm_cyl(bm, 3.0, CY1, CY1 + 1.5, CA, seg=8), "Barillet", "Argent", vif=50)
pc("Tige", lambda bm: bm_revolution(bm, [(CY0 + 2, 0.1), (CY0 + 2, 2.1), (-48.4, 2.1), (-48.4, 0.1)], 10, CA), "Barillet", "AcierPoli", vif=50)

Y_AMP0, Y_AMP1 = -2.2, -34.0           # talon rond (vers le joueur), pointe vers l'avant : un abdomen gorgé
AMP = [(0.0, 0.3), (0.05, 0.62), (0.16, 0.93), (0.32, 1.0), (0.52, 0.93), (0.74, 0.72), (0.90, 0.44), (1.0, 0.12)]
W_AMP = 4.7


def _ampoule(bm, i, sertis=False):
    a0 = -math.radians(60 * i)
    rings = []
    for t, w in AMP:
        y = Y_AMP0 + (Y_AMP1 - Y_AMP0) * t
        ring = []
        if sertis:                      # collerette d'argent : un ruban bas qui suit le contour
            prof = [(-(w * W_AMP + 1.15), -0.8), (-(w * W_AMP + 0.75), 0.62), (-(w * W_AMP - 0.1), 0.50), (-(w * W_AMP - 0.5), -0.8)]
        else:
            prof = [(w * W_AMP * math.sin(q), -1.2 + (w ** 0.7 * 3.5) * max(0.0, math.cos(q)) ** 0.8) for q in (math.radians(b) for b in (-90, -50, -18, 18, 50, 90))]
        for s, h in prof:
            a = a0 + s / R_BAR
            q = R_BAR + h
            ring.append((q * math.sin(a), y, ZC + q * math.cos(a)))
        rings.append(ring)
    if not sertis:
        bm_loft(bm, rings)
        return
    # deux cerclages : ampoule de verre, et abdomen rayé d'un moustique gorgé
    for t0 in (0.26, 0.60):
        w = float(np.interp(t0, [a for a, _ in AMP], [b for _, b in AMP]))
        y = Y_AMP0 + (Y_AMP1 - Y_AMP0) * t0
        br = []
        for b in (-80, -28, 28, 80):
            s = w * W_AMP * math.sin(math.radians(b))
            h = -1.2 + (w ** 0.7 * 3.5) * max(0.0, math.cos(math.radians(b))) ** 0.8
            a, q = a0 + s / R_BAR, R_BAR + h
            br.append([bm.verts.new(((q + k) * math.sin(a), y + dy_, ZC + (q + k) * math.cos(a))) for dy_, k in ((0.75, -0.25), (0.40, 0.42), (-0.40, 0.42), (-0.75, -0.25))])
        for A_, B_ in zip(br, br[1:]):
            for k in range(3):
                bm.faces.new((A_[k], A_[k + 1], B_[k + 1], B_[k]))
            bm.faces.new((A_[3], A_[0], B_[0], B_[3]))
    # contour fermé : aller d'un côté, retour de l'autre
    def pt(s, y, h):
        a = a0 + s / R_BAR
        return Vector(((R_BAR + h) * math.sin(a), y, ZC + (R_BAR + h) * math.cos(a)))
    ctr = [(w * W_AMP, Y_AMP0 + (Y_AMP1 - Y_AMP0) * t) for t, w in AMP]
    tour_ = ctr + [(-s, y) for s, y in reversed(ctr)]
    n = len(tour_)
    secs = []
    for j in range(n):
        p, a, b = Vector(tour_[j]), Vector(tour_[j - 1]), Vector(tour_[(j + 1) % n])
        t = (b - a).normalized()
        nn = Vector((t.y, -t.x))
        if nn.dot(p - Vector((0, (Y_AMP0 + Y_AMP1) / 2))) < 0:
            nn = -nn
        secs.append([bm.verts.new(pt(*(p + nn * e), h)) for e, h in ((-0.45, -0.6), (-0.10, 0.62), (0.95, -0.5))])
    for A_, B_ in zip(secs, secs[1:] + secs[:1]):
        for k in range(3):
            bm.faces.new((A_[k], A_[(k + 1) % 3], B_[(k + 1) % 3], B_[k]))


for i in range(6):
    nom = "Barillet_Serum_%d" % (i + 1)
    pc(nom, lambda bm, i=i: _ampoule(bm, i), nom, "Serum", vif=0)
pc("Sertis", lambda bm: [_ampoule(bm, i, True) for i in range(6)], "Barillet", "Argent", vif=45)

for i in range(6):
    c = pos_ch(-math.radians(60 * i))                       # _1 = haut, puis sens horaire vu de derrière
    Y_CUL = CY1 + 1.3
    n_c = "Barillet_Cartouche_%d" % (i + 1)
    pc("Culot", lambda bm, c=c: bm_rev_axe(bm, [(0.0, 2.3), (0.0, 4.4), (-0.4, 5.0), (-1.5, 5.0), (-1.5, 4.2), (-34.0, 4.1)], 9, (c[0], Y_CUL, c[1]), (0, 1, 0)), n_c, "Argent", vif=40)
    pc("Balle", lambda bm, c=c: bm_rev_axe(bm, [(33.8, 3.6), (39.0, 2.9), (43.0, 0.0)], 7, (c[0], Y_CUL, c[1]), (0, -1, 0)), n_c, "AcierPoli", vif=50)
    pc("Amorce", lambda bm, c=c: bm_rev_axe(bm, [(-0.3, 2.35), (0.3, 1.6), (0.35, 0.0)], 7, (c[0], Y_CUL, c[1]), (0, 1, 0)), n_c, "Grenat", vif=60)


def _grue(bm):
    ym = -45.6
    bras = [(0, 46.5, 2.0, 3.4), (4.4, 42.6, 2.0, 2.6), (8.6, 34.5, 2.0, 2.4), (10.4, 25.0, 2.0, 2.5), (10.0, 18.0, 2.0, 2.6), (9.0, 14.0, 2.0, 2.4)]
    bm_tube_ell(bm, [(x, ym, z, a, b) for x, z, a, b in lisse_nd(bras, 2)], seg=8, cote=(0, 1, 0), ex=2.6)
    bm_cyl(bm, 4.4, -48.0, -43.4, CA, seg=14)
    bm_cyl(bm, 3.3, -48.4, -43.0, (AXE_GRUE.x * 1000, AXE_GRUE.z * 1000), seg=12)


pc("Grue", _grue, "Grue", "Acier", vif=50)
print("barillet (%.1f s)" % (time.time() - T0))


# ------------------------------------------------------------------ 7) CHIEN = la patte arrière relevée ; DÉTENTE
def _chien(bm):
    P = lisse_nd([(0.0, y, z, x, e) for y, z, e, x in CHIEN], 2)
    bm_tube_ell(bm, P, seg=10, cote=(1, 0, 0), ex=2.5)
    bm.faces.ensure_lookup_table()
    n = len(P)
    for i in range(n - 1):
        z = P[i][2]
        arg = 7 <= i <= 8
        for j in range(10):
            bm.faces[i * 10 + j].material_index = 1 if arg else 0


pc("Patte_Chien", _chien, "Chien", ["Laque", "Argent"], vif=45)
pc("Nez", lambda bm: bm_prisme(bm, [(14.6, 59.4), (14.6, 64.8), (19.0, 66.2), (27.0, 66.0), (25.5, 58.6), (19.0, 58.0)], -2.6, 2.6), "Chien", "Acier", biseau=0.0006, segs=1, angle=30, vif=40)


def _crete(bm):
    """crête où le pouce accroche : trois stries d'argent, plus étroites que l'ergot (jamais une fourche en silhouette)."""
    P = lisse_nd([(0.0, y, z, x, e) for y, z, e, x in CHIEN], 2)
    for i in (13, 14, 15):
        p, a = Vector(P[i][:3]), Vector(P[i + 1][:3])
        t = (a - p).normalized()
        n = Vector((0, t.z, -t.y))
        if n.z < 0:                                               # dessus de l'ergot armé : là où le pouce appuie
            n = -n
        c = p + n * (P[i][4] * 0.86)
        w = P[i][3]
        bm_tube_ell(bm, [(-w * 0.66, c.y, c.z, 0.35, 0.3), (-w * 0.4, c.y, c.z, 0.62, 0.62), (w * 0.4, c.y, c.z, 0.62, 0.62), (w * 0.66, c.y, c.z, 0.35, 0.3)], seg=5, cote=tuple(t))


pc("Crete", _crete, "Chien", "Argent", vif=50)
DETENTE = [(-11.8, 13.5), (-3.0, 13.5), (-3.2, 6.5), (-4.8, -0.5), (-7.0, -7.5), (-9.8, -12.8), (-13.4, -16.6), (-15.8, -17.4), (-15.4, -15.2), (-13.0, -11.2), (-11.2, -6.0), (-10.4, 0.0), (-10.8, 7.0)]
pc("Detente", lambda bm: bm_prisme(bm, spline(DETENTE, 2, ferme=True), -2.4, 2.4), "Detente", "AcierPoli", biseau=0.0009, segs=1, angle=30, pondere=True)

# ------------------------------------------------------------------ 8) CROSSE = l'abdomen annelé
AVANT_CROSSE = [(13.0, 1.0), (15.4, -9.0), (17.2, -20.0), (18.2, -33.0), (19.8, -48.0), (22.8, -63.0), (27.0, -78.0), (31.6, -91.0), (35.2, -100.5), (38.4, -107.0)]
ARRIERE_CROSSE = [(48.6, 19.5), (52.6, 8.0), (56.8, -7.0), (60.8, -24.0), (64.0, -42.0), (66.2, -60.0), (67.6, -76.0), (68.2, -90.0), (67.6, -101.0), (65.4, -109.5)]
LARGEUR_CR = [13.0, 13.6, 14.2, 14.7, 15.0, 15.1, 15.0, 14.8, 14.5, 14.1, 13.6, 13.0, 12.2, 11.0]
NSEG = 7


def ligne_crosse(n):
    m = lambda L: [Vector((p[0], p[1])) for p in spline([(a, b, 0) for a, b in L], 4)]
    return reechantillonner(m(AVANT_CROSSE), n), reechantillonner(m(ARRIERE_CROSSE), n)


def section_crosse(s, kk, n=20, ex=2.25):
    K = 200
    av, ar = LCR
    x = min(max(s, 0.0), 1.0) * K
    i = min(int(x), K - 1)
    t = x - i
    F, Bk = av[i].lerp(av[i + 1], t), ar[i].lerp(ar[i + 1], t)
    mid, demi = (F + Bk) / 2, (Bk - F) / 2
    W = interp(LARGEUR_CR, s)
    out = []
    for j in range(n):
        ph = 2 * math.pi * (j + 0.5) / n
        c, sn = math.cos(ph), math.sin(ph)
        u, xx = math.copysign(abs(c) ** (2 / ex), c), math.copysign(abs(sn) ** (2 / ex), sn)
        out.append((W * xx * kk, mid.x + demi.x * u * kk, mid.y + demi.y * u * kk))
    return out


LCR = ligne_crosse(201)


def _abdomen(bm):
    """7 segments en tuiles : chacun sort de sous la lèvre du précédent ; à sa base, une lunule d'argent (peinte : calques sg, pf)."""
    SG, PF = couche(bm, "sg"), couche(bm, "pf")
    secs = []
    bornes = [0.0]
    for q in range(NSEG):
        bornes.append(bornes[-1] + (1.0 - 0.055 * q))
    bornes = [b / bornes[-1] for b in bornes]
    n = 18
    ang = [min(j + 0.5, n - j - 0.5) / (n / 2) for j in range(n)]                 # 0 = dos, 1 = tranche avant
    for q in range(NSEG):
        a, b = bornes[q], bornes[q + 1]
        for t, k in ((0.0, 0.925), (0.24, 0.962), (0.52, 1.012), (0.92, 1.000), (0.995, 0.965)):
            if q == 0 and t == 0.0:
                k = 0.80                                                          # le haut de l'abdomen rentre franchement dans le col, sous le collier
            secs.append((section_crosse(a + (b - a) * t, k, n), t if t < 0.99 else 1.0))
    v = []
    for sec, t in secs:
        r = [bm.verts.new(p) for p in sec]
        for w, x in zip(r, ang):
            w[SG], w[PF] = t, x
        v.append(r)
    for A_, B_ in zip(v, v[1:]):
        for k in range(n):
            bm.faces.new((A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]))
    bm.faces.new(v[0])
    c = sum((Vector(p) for p in secs[-1][0]), Vector()) / n                      # talon : fermé en dôme
    d = Vector((0.0, 0.18, -1.0)).normalized()
    ds = []
    for k_, h in ((0.86, 3.4), (0.56, 6.2)):
        r = [bm.verts.new(c + (Vector(p) - c) * k_ + d * h) for p in secs[-1][0]]
        ds.append(r)
    f = bm.verts.new(c + d * 7.4)
    for r in ds + [[f]]:
        for w in r:
            w[SG], w[PF] = 1.0, 1.0
    for A_, B_ in ((v[-1], ds[0]), (ds[0], ds[1])):
        for k in range(n):
            bm.faces.new((A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]))
    for k in range(n):
        bm.faces.new((ds[1][k], ds[1][(k + 1) % n], f))


pc("Abdomen", _abdomen, "Corps_Crosse", "LaqueAbdomen", vif=42)
print("crosse (%.1f s)" % (time.time() - T0))


# ------------------------------------------------------------------ 9) PATTES repliées, pontet (une patte), anneaux d'argent, hausse
def _patte(bm, i, cote):
    h, F, T, N = patte_repere(i, cote)
    P = lisse_nd(PATTES[i]["pts"], 2)
    n = len(P)
    G = [h + F * s + T * t for s, t, r in P]
    seg = 7
    rings = []
    for j in range(n):
        t = (G[min(j + 1, n - 1)] - G[max(j - 1, 0)]).normalized()
        a = N
        b = t.cross(a).normalized()
        r = P[j][2]
        rings.append([bm.verts.new(G[j] + a * (r * 0.85 * math.cos(q)) + b * (r * math.sin(q))) for q in (2 * math.pi * z / seg for z in range(seg))])
    for j, (A_, B_) in enumerate(zip(rings, rings[1:])):
        s = (P[j][0] + P[j + 1][0]) / 2
        L = P[-1][0]
        arg = any(x0 <= s <= x1 for x0, x1 in ANN_PATTE[i])
        for z in range(seg):
            bm.faces.new((A_[z], A_[(z + 1) % seg], B_[(z + 1) % seg], B_[z])).material_index = 1 if arg else 0
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])


ANN_PATTE = {1: [(18.5, 23.4), (46.8, 51.0), (56.4, 60.4)], 2: [(8.8, 12.0), (23.8, 26.6), (29.6, 32.0)]}
for cote, lettre in COTES:
    for i in (1, 2):
        nom = "Patte_%s_%d" % (lettre, i)
        pc(nom, lambda bm, i=i, cote=cote: _patte(bm, i, cote), nom, ["Laque", "Argent"], vif=50)
        h, F, T, N = patte_repere(i, 1.0)
        ax = F.cross(T)                                       # angle positif = la patte remonte (elle s'agrippe)
        PIVOTS.append(dict(pieces=[nom], point=mir(h, cote) / 1000, axe=axe_mir(ax, cote), min_deg=-10.0, max_deg=10.0, pose_deg=0.0, role="patte", repere="AxePatte_%s_%d" % (lettre, i)))

PONTET = [(-49.0, 14.0, 3.0, 3.4), (-52.4, 5.0, 2.8, 2.9), (-54.2, -5.0, 2.6, 2.5), (-53.0, -13.0, 2.9, 2.9), (-48.0, -18.6, 2.6, 2.2), (-36.0, -23.4, 2.6, 1.9), (-22.0, -26.6, 2.6, 1.8), (-9.0, -27.0, 2.8, 2.1),
          (0.0, -23.6, 2.6, 1.8), (8.0, -16.6, 2.6, 1.7), (15.0, -9.6, 2.4, 1.6), (18.6, -6.8, 2.2, 1.4)]


def _pontet(bm):
    P = lisse_nd([(0.0, y, z, a, b) for y, z, a, b in PONTET], 2)
    bm_tube_ell(bm, P, seg=8, cote=(1, 0, 0), ex=2.4)
    bm.faces.ensure_lookup_table()
    for i in range(len(P) - 1):
        for j in range(8):
            bm.faces[i * 8 + j].material_index = 1 if i in (5, 6, 14) else 0


pc("Pontet", _pontet, "Corps_Carcasse", ["Laque", "Argent"], vif=50)


def _anneaux(bm):
    for y in Y_PONTS:
        anneau_y(bm, y, float(_ro(y)), 0.95, 2.1)
    anneau_y(bm, -78.4, float(_ro(-78.4)), 1.0, 2.0, seg=20)
    anneau_y(bm, -203.0, 8.95, 1.1, 2.3)


pc("Anneaux", _anneaux, "Corps_Anneaux", "Argent", vif=42)


def _collier(bm):
    """collier d'argent : le pédicelle entre thorax et abdomen ; large au dos, fin devant, il recouvre le joint des deux pièces."""
    n = 18
    L = 128.0                                                                     # longueur de la crosse le long de sa ligne (mm)
    rings = [[] for _ in range(4)]
    for j in range(n):
        a = min(j + 0.5, n - j - 0.5) / (n / 2)                                   # 0 = dos, 1 = tranche avant
        w = 1.15 + 1.35 * (1.0 - a) ** 0.8
        for q, (x, k) in enumerate(((-1.0, 0.93), (-0.80, 1.058), (0.55, 1.048), (1.0, 0.930))):
            rings[q].append(bm.verts.new(section_crosse((1.5 + w * 0.55 + w * x) / L, k, n)[j] if (1.5 + w * 0.55 + w * x) >= 0 else
                                         tuple(Vector(section_crosse(0.0, k, n)[j]) + Vector((0.0, -0.15, 1.0)) * -(1.5 + w * 0.55 + w * x))))
    for A_, B_ in zip(rings, rings[1:] + rings[:1]):
        for j in range(n):
            bm.faces.new((A_[j], A_[(j + 1) % n], B_[(j + 1) % n], B_[j]))


pc("Collier", _collier, "Corps_Anneaux", "Argent", vif=42)


def _raie(bm):
    """la raie d'argent du moustique tigre : un filet qui court sur le dos, de la tête à la hausse."""
    pts, nor, ech = [], [], []
    ys = [-62.0, -57.0, -50.0, -42.0, -32.0, -22.0, -12.0, -4.0, 1.5]
    for i, y in enumerate(ys):
        q, n = SURF.rayon((0.0, y / 1000, 0.12), (0, 0, -1))
        pts.append(Vector(q) * 1000)
        nor.append(n)
        ech.append(max(0.18, math.sin(math.pi * (i + 0.35) / (len(ys) - 0.3)) ** 0.7))
    balayer(bm, pts, lisser_vecteurs(nor, 2), [(-1.9, -0.6), (-1.3, 0.35), (0.0, 0.62), (1.3, 0.35), (1.9, -0.6)], ech)


pc("Raie", _raie, "Corps_Anneaux", "Argent", vif=0)


def _hausse(bm):
    """deux écailles couchées qui montent vers le tireur, comme des élytres : la brèche entre elles est le cran de mire."""
    ZT = [(-13.0, 80.2), (-8.0, 81.4), (-2.0, 84.0), (3.5, 87.2), (7.4, 89.0), (9.6, 89.1), (10.9, 88.2)]
    for s in (1.0, -1.0):
        secs = []
        for y, zt in ZT:
            q = max(0.0, min(1.0, (zt - 80.0) / 9.0))
            sec = [(2.6, 78.6), (2.6, zt - 0.35), (3.2, zt), (3.2 + 1.7 * q ** 0.5, zt - 0.25), (4.2 + 2.4 * q, zt - 0.6 - 1.6 * q), (5.2 + 2.0 * q, 78.6 + (zt - 78.6) * 0.42), (5.6 + 2.0 * q, 78.6)]
            k = 0.12 + 2.6 * (max(0.0, Y_CRAN - y) / (CAM_ADS.y * 1000 - Y_CRAN))          # la brèche s'évase vers l'avant : ses bords restent dans la ligne de l'oeil
            secs.append([(s * (x + k), y, z) for x, z in sec])
        bm_loft(bm, secs)
    bm_loft(bm, [[(-3.0, y, 78.6), (-3.0, y, z), (3.0, y, z), (3.0, y, 78.6)] for y, z in ((-9.0, 79.6), (-2.0, 82.2), (4.0, Z_CRAN - 0.5), (7.4, Z_CRAN), (10.4, Z_CRAN))])


pc("Hausse", _hausse, "Corps_Carcasse", "Acier", vif=45)
rafraichir()
exec(compile(open(os.path.join(D, "suite_mosquito.py"), encoding="utf-8").read(), os.path.join(D, "suite_mosquito.py"), "exec"), globals())
