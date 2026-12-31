# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau LAST TRAIN (MYTHIC ; identifiants « LastTrain ») : LE MODÈLE.
Un grand Bowie forgé avec les pièces de la dernière locomotive à vapeur. Commande : docs/couteaux/DIRECTION_ARTISTIQUE.md §4.

Lancer :
  "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P build_lasttrain.py [-- etapes]
  étapes : modele (pièces, atlas, FBX, fiche.json, verification.txt, .blend) ; textures (ombres cuites puis peinture) ; rien = les deux.
  Les rendus : rendre_lasttrain.py. La peinture seule : python -I -B peindre_lasttrain.py (relit _cache/).

Repère : celui de blender/Knife.fbx. -y = la pointe, prise en y = 0, z+ = bas de l'écran, x- = vers l'oeil. 1 unité = 1 stud.
Mécanique : RoueA et RoueB (pivots) ; Bielle (pivot sur le maneton de RoueA, angle opposé : elle reste horizontale).
Chaque pièce est faite de volumes FERMÉS ; la lame (rail, plat, biseau, contre-tranchant) est UN SEUL maillage soudé. Deux pièces fixes
voisines se rentrent dedans d'au moins 0,02.
On ne modèle que la moitié tournée vers l'oeil (x < 0) ; l'autre est son miroir et relit les mêmes textures (sauf la lame : deux faces à elle).
"""
import bpy, os, sys, math, json, time, subprocess
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_lasttrain as Fo
FBX = os.path.join(ICI, "Knife_LastTrain.fbx")
CACHE = os.path.join(ICI, "_cache")
Z = np.array
RES = 2048

FIXES = ["Teinte_Lame", "Corps_Chassis", "Corps_Foyer", "Corps_Cheminee", "Corps_Laiton", "Corps_Manche", "Corps_Pommeau"]
GROUPES = {"RoueA": ["Corps_RoueA"], "RoueB": ["Corps_RoueB"], "Bielle": ["Corps_Bielle"]}
PIECES = FIXES + [n for g in GROUPES.values() for n in g]
REPERES = {"Prise": (0, 0, 0), "Haut": (0, 0, 1), "Bout": (0, *Fo.BOUT), "AxeRoueA": (0, *Fo.ROUE_A), "AxeRoueB": (0, *Fo.ROUE_B),
           "AxeBielle": (0, *Fo.AXE_BIELLE), "Cheminee": (0, *Fo.CHEMINEE)}
# matières (numéro lu par la peinture)
LAME, FONTE, LAITON, ROUGE, ACIER, BOIS, CHARBON, FOYER = range(8)


def norme(v):
    v = Z(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


# ------------------------------------------------------------------ MAILLE : faces + planche d'atlas (chaque face sait dans quel dessin elle se déplie)
class Planches:
    """les dessins de l'atlas : nom -> [min u, min v, max u, max v, densité]. Coordonnées locales en studs."""
    def __init__(s):
        s.d = {}

    def note(s, nom, uv, dens):
        a = s.d.setdefault(nom, [9e9, 9e9, -9e9, -9e9, dens])
        a[0], a[1] = min(a[0], uv[0]), min(a[1], uv[1])
        a[2], a[3] = max(a[2], uv[0]), max(a[3], uv[1])


PL = Planches()
_vol = [0]


class Maille:
    def __init__(s, nom):
        s.nom, s.f = nom, []                      # face = (points, uv locaux, planche, matière, volume, copie, polygone, lissage)
        s.v, s.np, s.liss = 0, 0, -1              # lissage : -1 = selon l'angle ; sinon, on ne lisse qu'entre faces du même numéro

    def volume(s):
        """un nouveau volume fermé commence"""
        _vol[0] += 1
        s.v = _vol[0]
        return s.v

    def face(s, pts, uvs, pl, mat, dens=1.0, copie=False, suite=False):
        s.np += not suite                         # suite : un triangle de plus du même polygone plat
        q = [(tuple(map(float, p)), tuple(map(float, u))) for p, u in zip(pts, uvs)]
        q = [c for i, c in enumerate(q) if max(abs(a - b) for a, b in zip(c[0], q[i - 1][0])) > 2e-6]
        if len(q) < 3:
            return
        if not copie:
            for c in q:
                PL.note(pl, c[1], dens)
        s.f.append(([c[0] for c in q], [c[1] for c in q], pl, mat, s.v, copie, s.np, s.liss))

    def bande(s, A, B, UA, UB, pl, mat, ferme=False, dens=1.0, copie=False):
        n = len(A)
        for i in range(n if ferme else n - 1):
            j = (i + 1) % n
            s.face([A[i], A[j], B[j], B[i]], [UA[i], UA[j], UB[j], UB[i]], pl, mat, dens, copie)

    def pleine(s, boucles, uvs, pl, mat, dens=1.0, copie=False):
        """face plane à trous (boucles[0] = dehors)"""
        P, U = [p for b in boucles for p in b], [u for b in uvs for u in b]
        a = Z(boucles[0], float)
        n = np.zeros(3)
        for i in range(len(a)):
            n += np.cross(a[i], a[(i + 1) % len(a)])
        k = int(np.argmax(np.abs(n)))
        ax = [i for i in range(3) if i != k]
        s.np += 1
        for t in tessellate_polygon([[Vector((p[ax[0]], p[ax[1]], 0)) for p in b] for b in boucles]):
            s.face([P[i] for i in t], [U[i] for i in t], pl, mat, dens, copie, True)

    def miroir(s, debut, meme=False):
        """copie en x -> -x des faces depuis « debut ». meme = la moitié se recoud au plan x = 0 ; sinon un autre volume."""
        neuf, dec = {}, s.np + 1
        s.np += dec
        for (P, U, pl, m, v, c, q, l) in s.f[debut:]:
            if not meme and v not in neuf:
                _vol[0] += 1
                neuf[v] = _vol[0]
            s.f.append(([(-p[0], p[1], p[2]) for p in P][::-1], U[::-1], pl, m, v if meme else neuf[v], True, q + dec, l))


def cache(P):
    """uv d'une face cachée : elle lit un petit carré uni"""
    return [(0.001 * (i % 2), 0.001 * (i // 2 % 2)) for i in range(len(P))]


# ------------------------------------------------------------------ FORMES DE BASE
def plaque(M, nom, contour, X, c, mat, trous=(), xt=0.0, xa=None, dens=1.0, seg=2, mat_trou=None, dens_chant=0.8, fond=None):
    """pièce plate vue de côté : face en |x| = X, bord arrondi de rayon c, chants jusqu'à xa (None : la pièce traverse, elle se recoud en x = 0).
    trous : contours percés jusqu'à |x| = xt, avec un fond."""
    M.volume()
    d0 = len(M.f)
    P = Z(contour, float)
    _, m = Fo.decaler_contour(P, 0.0)
    ang = [math.pi / 2 * i / seg for i in range(seg + 1)]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))])
    anneaux = []
    for a in ang:
        q, _ = Fo.decaler_contour(P, -c * (1 - math.cos(a)))
        anneaux.append(([(-(X - c + c * math.sin(a)), *p) for p in q], q))
    xb = 0.0 if xa is None else xa
    # chants : déroulés le long du contour, coupés à chaque coin vif (planche en longueur)
    n = len(P)
    pc = nom + "_chant"
    for i in range(n):
        j = (i + 1) % n
        A, B = anneaux[0][0][i], anneaux[0][0][j]
        M.face([(-xb, *P[i]), (-xb, *P[j]), B, A], [(L[i], 0), (L[i + 1], 0), (L[i + 1], X - c - xb), (L[i], X - c - xb)], pc, mat, dens_chant)
    for (a, qa), (b, qb) in zip(anneaux, anneaux[1:]):
        M.bande(a, b, [tuple(p) for p in qa], [tuple(p) for p in qb], nom, mat, True, dens)
    haut = [anneaux[-1][0]]
    hu = [[tuple(p) for p in anneaux[-1][1]]]
    for t, (T, ct) in enumerate(trous):
        T = Z(T, float)
        LT = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(T, -1, 0) - T, axis=1))])
        prec = None
        for a in ang[::-1]:                       # du dessus vers le trou : le bord du trou s'arrondit
            q, _ = Fo.decaler_contour(T, ct * (1 - math.cos(a)))
            an = [(-(X - ct + ct * math.sin(a)), *p) for p in q]
            if prec is None:
                haut.append(an)
                hu.append([tuple(p) for p in q])
            else:
                M.bande(prec[0], an, prec[1], [tuple(p) for p in q], nom, mat_trou or mat, True, dens)
            prec = (an, [tuple(p) for p in q])
        n = len(T)
        for i in range(n):
            j = (i + 1) % n
            M.face([prec[0][i], prec[0][j], (-xt, *T[j]), (-xt, *T[i])], [(LT[i], 0), (LT[i + 1], 0), (LT[i + 1], X - ct - xt), (LT[i], X - ct - xt)],
                   nom + "_trou%d" % t, mat_trou or mat, dens_chant)
        if xt > 0:                                # sinon le trou traverse de part en part
            f = [(-xt, *p) for p in T]
            M.pleine([f], [cache(f)], "cache_%d" % mat, mat, 0.2)
    M.pleine(haut, hu, nom, mat, dens)
    if xa is not None:
        f = [(-xa, *p) for p in P]
        M.pleine([f], [cache(f)], "cache_%d" % mat, mat, 0.2)
    M.miroir(d0, xa is None)


def tour(M, nom, centre, axe, profil, n, mats, dens=1.0, demi=False, plat=(), angle0=0.0, copie=False, retourne=True, mode="deroule"):
    """pièce tournée. profil = [(h, r)...] le long de l'axe (r = 0 aux deux bouts : le volume est fermé) ; mats = une matière par tronçon.
    axe : « x » (vers l'oeil, h = |x|), « y », « z ». demi : seulement x <= 0, recousu en x = 0. plat : tronçons dessinés à plat, dans la planche nom_face (ou {tronçon: planche})."""
    M.volume()
    d0 = len(M.f)
    if axe == "x":
        e = lambda h, r, a: (-h, centre[0] + r * math.cos(a), centre[1] + r * math.sin(a))
    elif axe == "z":
        e = lambda h, r, a: (-r * math.sin(a), centre[0] + r * math.cos(a), h)
    else:
        e = lambda h, r, a: (-r * math.sin(a), h, centre[0] + r * math.cos(a))
    A = [angle0 + (math.pi if demi else 2 * math.pi) * i / n for i in range(n + 1)]
    R = max(r for _, r in profil)
    s = 0.0
    for i, ((h0, r0), (h1, r1)) in enumerate(zip(profil, profil[1:])):
        l = math.hypot(h1 - h0, r1 - r0)
        m = mats[i] if isinstance(mats, (list, tuple)) else mats
        a = [e(h0, r0, t) for t in A]
        b = [e(h1, r1, t) for t in A]
        if i in plat:
            pt = lambda r, t: (r * math.cos(t), r * math.sin(t))
            M_uv = ([pt(r0, t) for t in A], [pt(r1, t) for t in A])
            pl = plat[i] if isinstance(plat, dict) else nom + "_face"
        else:
            M_uv = ([(R * (t - angle0), s) for t in A], [(R * (t - angle0), s + l) for t in A])
            pl = nom + "_tour"
        s += l
        if r0 < 1e-9 or r1 < 1e-9:                # un bout : disque plein
            P, U = (b, M_uv[1]) if r0 < 1e-9 else (a, M_uv[0])
            h = h0 if r0 < 1e-9 else h1
            if abs(h0 - h1) < 1e-9 and not demi:
                P, U = P[:-1], U[:-1]
                M.pleine([P], [U if i in plat else cache(P)], pl if i in plat else "cache_%d" % m, m, dens if i in plat else 0.2, copie)
                continue
            if demi and abs(h0 - h1) < 1e-9:
                M.pleine([P], [U if i in plat else cache(P)], pl if i in plat else "cache_%d" % m, m, dens if i in plat else 0.2, copie)
                continue
        M.bande(a, b, M_uv[0], M_uv[1], pl, m, False, dens, copie)
    if demi:
        M.miroir(d0, True)
    return d0


def rivet(M, y, z, x0, r, h, n=8, mat=LAITON, nom="rivet", copie=False, enfonce=0.022, tourne=0.0):
    """tête ronde : tous les rivets partagent le même dessin"""
    M.volume()
    p = [None, (-enfonce, 1.0), (0.45 * h, 0.96), (0.90 * h, 0.58), None]
    A = [tourne + 2 * math.pi * (i + 0.5) / n for i in range(n)]
    an = [[(-(x0 + a), y + r * b * math.cos(t), z + r * b * math.sin(t)) for t in A] for a, b in p[1:-1]]
    un = [[(0.02 * b * math.cos(t), 0.02 * b * math.sin(t)) for t in A] for a, b in p[1:-1]]
    M.pleine([an[0]], [cache(an[0])], "cache_%d" % mat, mat, 0.2, copie)
    for a, b, u, v in zip(an, an[1:], un, un[1:]):
        M.bande(a, b, u, v, nom, mat, True, 1.6, copie)
    M.pleine([an[-1]], [un[-1]], nom, mat, 1.6, copie)


def boulon(M, y, z, x0, r, h, mat=LAITON, copie=False, tourne=0.0, nom="boulon", enfonce=0.022):
    """écrou à six pans, bord abattu"""
    rivet_ = [(-enfonce, 1.0), (0.62 * h, 1.0), (h, 0.80)]
    M.volume()
    A = [tourne + math.pi / 3 * i for i in range(6)]
    an = [[(-(x0 + a), y + r * b * math.cos(t), z + r * b * math.sin(t)) for t in A] for a, b in rivet_]
    un = [[(0.024 * b * math.cos(t), 0.024 * b * math.sin(t)) for t in A] for b in (1.25, 1.0, 0.80)]
    M.pleine([an[0]], [cache(an[0])], "cache_%d" % mat, mat, 0.2, copie)
    for a, b, u, v in zip(an, an[1:], un, un[1:]):
        M.bande(a, b, u, v, nom, mat, True, 1.6, copie)
    M.pleine([an[-1]], [un[-1]], nom, mat, 1.6, copie)


def dalle(M, nom, y0, y1, contour, c, mat, dens=1.0):
    """plaque traversée par la lame (collier, garde) : contour dans le plan (|x|, z), épaisseur le long de y, bords arrondis. Demi-contour x <= 0,
    de haut en bas, recousu en x = 0."""
    M.volume()
    d0 = len(M.f)
    P = Z(contour, float)
    # direction du décalage : contour complet (miroir) pour que les deux bouts restent sur x = 0
    plein = np.concatenate([P, np.stack([-P[1:-1, 0], P[1:-1, 1]], 1)[::-1]])
    n = len(P)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    st = []
    for (y, d) in ((y0, c), (y0 + c * 0.29, c * 0.29), (y0 + c, 0), (y1 - c, 0), (y1 - c * 0.29, c * 0.29), (y1, c)):
        q, _ = Fo.decaler_contour(plein, -d)
        q = q[:n].copy()
        q[0, 0] = q[-1, 0] = 0.0
        st.append((y, q))
    v = 0.0
    for (ya, qa), (yb, qb) in zip(st, st[1:]):
        l = math.hypot(yb - ya, float(np.abs(qa - qb).max()))
        M.bande([(p[0], ya, p[1]) for p in qa], [(p[0], yb, p[1]) for p in qb], [(L[i], v) for i in range(n)], [(L[i], v + l) for i in range(n)], nom, mat, False, dens)
        v += l
    for y, q in (st[0], st[-1]):
        f = [(p[0], y, p[1]) for p in q]
        M.pleine([f], [[(p[0], p[1]) for p in q]], nom + "_bout", mat, dens * 0.6)
    M.miroir(d0, True)


# ------------------------------------------------------------------ LES PIÈCES
def lame(M):
    """un seul volume : champignon du rail, âme creusée, patin, plat, biseau ; devant, le champignon devient le contre-tranchant"""
    M.volume()
    Y = Fo.STATIONS
    S = [Fo.section(y) for y in Y]
    n, k = len(Y), len(S[0])
    pointe = (0.0024, Fo.BOUT[0], Fo.BOUT[1])
    for c, pl in ((-1, "lameR"), (1, "lameV")):
        an = [[(c * x, y, z) for x, z in s] for y, s in zip(Y, S)] + [[(c * pointe[0], pointe[1], pointe[2])] * k]
        # arêtes vives dans la longueur : dessous du champignon, âme, patin, plat, biseau ; lisse le long de la lame
        for j, l in enumerate((1, 1, 1, 1, 2, 3, 4, 4, 4, 5, 6)):
            M.liss = l + 10 * (c + 1)
            for a, b in zip(an, an[1:]):
                M.bande(a[j:j + 2], b[j:j + 2], [(p[1], p[2]) for p in a[j:j + 2]], [(p[1], p[2]) for p in b[j:j + 2]], pl, LAME)
        M.liss = -1
    # dessus du rail et tranche du fil
    for j, pl in ((0, "lame_dos"), (k - 1, "lame_fil")):
        g = [(-s[j][0], y, s[j][1]) for y, s in zip(Y, S)] + [(-pointe[0], pointe[1], pointe[2])]
        d = [(-p[0], p[1], p[2]) for p in g]
        M.bande(g, d, [(p[1], p[0]) for p in g], [(p[1], p[0]) for p in d], pl, LAME, False, 0.8)
    f = [(-x, Y[0], z) for x, z in S[0]] + [(x, Y[0], z) for x, z in S[0]][::-1]
    M.pleine([f], [cache(f)], "cache_0", LAME, 0.2)


def chassis(M, B):
    """M : la fonte ; B : le laiton"""
    F = Fo
    # le bloc du foyer, sa fenêtre et ses barreaux
    plaque(M, "bloc", F.CONTOUR_BLOC, F.X_BLOC, 0.022, FONTE, trous=[(F.contour_fenetre(), 0.007)], xt=F.X_FOND, dens=1.15)
    anneau(M, "cadre", F.contour_fenetre(0.024), F.contour_fenetre(0.001), F.X_BLOC - 0.022, F.X_BLOC + 0.014, 0.007, FONTE, 1.15)
    for i, y in enumerate(F.BARREAUX):
        h = float(F.haut_fenetre(y)) - 0.022
        barreau(M, "barreau%d" % i, y, h, F.FEN[3] + 0.022, F.L_BARREAU, F.X_FOYER + 0.008, F.X_BLOC - 0.004)
    # un lit de charbon au pied des barreaux
    rng = np.random.default_rng(5)
    ys = np.linspace(F.FEN[0] - 0.02, F.FEN[1] + 0.02, 12)
    zs = F.FEN[3] - np.array([0.030, 0.044, 0.028, 0.052, 0.036, 0.060, 0.040, 0.056, 0.030, 0.048, 0.034, 0.030])
    plaque(M, "charbon", [(ys[0], F.FEN[3] + 0.02)] + list(zip(ys + rng.uniform(-0.004, 0.004, 12), zs)) + [(ys[-1], F.FEN[3] + 0.02)], F.X_FOYER + 0.009, 0.006, CHARBON,
           xa=F.X_FOYER - 0.022, seg=1)
    # longerons (deux trous pour les essieux), tablier, traverse
    trou = lambda c: F.arc(*c, F.R_PALIER, 0, 360, 12)[:-1]
    plaque(M, "longeron", F.LONGERON, F.X_LONGERON, 0.010, FONTE, trous=[(trou(F.ROUE_A), 0.003), (trou(F.ROUE_B), 0.003)], xt=0.0, dens=0.7)
    y0, y1, z0, z1 = F.TABLIER
    plaque(M, "tablier", [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], F.X_TABLIER, 0.008, FONTE)
    y0, y1, z0, z1 = F.TRAVERSE
    plaque(M, "traverse", [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], F.X_TABLIER + 0.004, 0.009, FONTE)
    # l'éclisse boulonnée sur l'âme du rail
    a, b = F.ECLISSE
    zc = float(np.mean(F.bandes(-1.0)[1:3]))
    e = 0.027
    plaque(M, "eclisse", [(a, zc - e + 0.012), (a + 0.012, zc - e), (b - 0.012, zc - e), (b, zc - e + 0.012), (b, zc + e - 0.012), (b - 0.012, zc + e), (a + 0.012, zc + e), (a, zc + e - 0.012)],
           0.0400, 0.006, FONTE)
    # LAITON : collier-garde, bande arrière, filet du tablier, rivets, boulons
    x, zh, zb = 0.133, F.BLOC[2] - 0.014, 0.112
    dalle(B, "collier", -0.872, -0.832, [(0, zh), (-x + 0.030, zh), (-x + 0.009, zh + 0.009), (-x, zh + 0.030), (-x, zb), (0, zb)], 0.008, LAITON)
    dalle(B, "cerclage", -0.462, -0.428, [(0, zh + 0.004), (-x + 0.034, zh + 0.004), (-x + 0.013, zh + 0.013), (-x + 0.004, zh + 0.034), (-x + 0.004, zb), (0, zb)], 0.008, LAITON)
    d0 = len(B.f)
    for i, (y, z) in enumerate(F.RIVETS):
        rivet(B, y, z, F.X_BLOC, F.R_RIVET, 0.013, copie=i > 0)
    for i, y in enumerate(np.linspace(-1.120, -0.930, 4)):
        boulon(B, y, zc, 0.0400, 0.0185, 0.013, copie=i > 0, tourne=0.35 * i, enfonce=0.036)
    B.miroir(d0)
    y0, y1, z0, z1 = F.TABLIER
    zm = (z0 + z1) / 2
    plaque(B, "filet", [(y0 + 0.045, zm - 0.0085), (y1 - 0.01, zm - 0.0085), (y1 - 0.01, zm + 0.0085), (y0 + 0.045, zm + 0.0085)], F.X_TABLIER + 0.005, 0.004, LAITON, xa=F.X_TABLIER - 0.022, seg=1)


def anneau(M, nom, ext, inte, xa, xb, c, mat, dens=1.0):
    """cadre en relief : deux contours de même nombre de points, section à bords abattus, volume fermé à part"""
    M.volume()
    d0 = len(M.f)
    E, I = Z(ext, float), Z(inte, float)
    e2, _ = Fo.decaler_contour(E, -c)
    i2, _ = Fo.decaler_contour(I, c)
    an = [(xa, I), (xb - c, I), (xb, i2), (xb, e2), (xb - c, E), (xa, E)]
    for (x0, a), (x1, b) in zip(an, an[1:]):
        M.bande([(-x0, *p) for p in a], [(-x1, *p) for p in b], _dep(a, I, E, x0, xa), _dep(b, I, E, x1, xa), nom, mat, True, dens)
    M.bande([(-xa, *p) for p in E], [(-xa, *p) for p in I], [(0, 0)] * len(E), [(0.001, 0.001)] * len(E), "cache_%d" % mat, mat, True, 0.2)
    M.miroir(d0)


def _dep(a, I, E, x, xa):
    """uv d'un anneau : à plat, sauf le bord caché qui s'écarte pour déplier le flanc"""
    if abs(x - xa) < 1e-9:
        q = Fo.decaler_contour(a, -0.018 if a is I else 0.018)[0]
        return [tuple(p) for p in q]
    return [tuple(p) for p in a]


def barreau(M, nom, y, z0, z1, l, xa, xb):
    """barreau vertical, trois pans vers l'oeil"""
    M.volume()
    d0 = len(M.f)
    c = l * 0.30
    S = [(xa, -l / 2), (xb - c, -l / 2), (xb, -l / 2 + c), (xb, l / 2 - c), (xb - c, l / 2), (xa, l / 2)]
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Z(S), axis=0).T))])
    a, b = [(-x, y + d, z0) for x, d in S], [(-x, y + d, z1) for x, d in S]
    M.bande(a, b, [(u, 0) for u in L], [(u, z1 - z0) for u in L], nom, FONTE, False, 1.15)
    M.face([a[0], a[-1], b[-1], b[0]], cache(range(4)), "cache_%d" % FONTE, FONTE, 0.2)
    for f in (a, b):
        M.pleine([f], [cache(f)], "cache_%d" % FONTE, FONTE, 0.2)
    M.miroir(d0)


def foyer(M):
    """les braises : une simple dalle derrière les barreaux. Le code lui donne le matériau Neon et sa couleur."""
    M.volume()
    d0 = len(M.f)
    P = Z(Fo.contour_fenetre(0.021), float)
    a, b = [(0, *p) for p in P], [(-Fo.X_FOYER, *p) for p in P]
    for i in range(len(P)):
        j = (i + 1) % len(P)
        M.face([a[i], a[j], b[j], b[i]], cache(range(4)), "foyer", FOYER, 0.5)
    M.pleine([b], [[(0.01 + 0.02 * (p[0] + 0.7), 0.01 + 0.02 * p[1]) for p in P]], "foyer", FOYER, 0.5)
    M.miroir(d0, True)


def cheminee(M):
    """cheminée de l'Ouest : socle, fût, cône évasé, grande couronne, cône de suie, lèvre ; creuse"""
    z = [(-0.196, 0), (-0.196, 0.094), (-0.232, 0.099), (-0.240, 0.092), (-0.247, 0.072), (-0.262, 0.061), (-0.318, 0.058), (-0.322, 0.071), (-0.340, 0.071), (-0.344, 0.062),
         (-0.424, 0.142), (-0.446, 0.142), (-0.450, 0.128), (-0.484, 0.092), (-0.486, 0.101), (-0.498, 0.101), (-0.500, 0.094), (-0.500, 0.080), (-0.462, 0.074), (-0.462, 0)]
    m = [FONTE, FONTE, FONTE, FONTE, FONTE, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON, FONTE, LAITON, LAITON, LAITON, LAITON, CHARBON, CHARBON]
    tour(M, "cheminee", (Fo.CHEMINEE[0],), "z", z, 14, m, demi=True, dens=1.0)


def roue(M, c, copie):
    """une paire de roues sur leur essieu. Disque plein derrière les rayons : rien ne passe au travers, et le creux est sombre."""
    F = Fo
    x0, x1 = F.X_ROUE
    v0 = len(M.f)
    # jante : boudin, bandage d'acier, jante rouge, creux
    p = [(x0, 0), (x0, F.R_BOUDIN), (x0 + 0.010, F.R_BOUDIN), (x0 + 0.015, F.R_ROUE), (x1 - 0.007, F.R_ROUE), (x1, F.R_ROUE - 0.007),
         (x1, 0.1440), (x1 - 0.005, 0.1405), (x1 - 0.005, 0.1235), (x1 - 0.011, 0.1180), (x0 + 0.016, 0.1150), (x0 + 0.016, 0)]
    m = [ACIER, ACIER, ACIER, ACIER, ACIER, ACIER, ACIER, ROUGE, ROUGE, ROUGE, ROUGE]
    # des dessins séparés pour chaque étage : la jante, le fond, les rayons, le contrepoids, le moyeu se recouvrent vus de face
    tour(M, "roue", c, "x", p, 36, m, plat={4: "roue_jante", 5: "roue_jante", 6: "roue_jante", 7: "roue_jante", 8: "roue_jante", 9: "roue_fond", 10: "roue_fond"}, copie=copie, dens=1.25)
    a0 = math.radians(F.A_MANETON)
    P = lambda r, t, x: (-x, c[0] + r * math.cos(t), c[1] + r * math.sin(t))
    U = lambda r, t: (r * math.cos(t), r * math.sin(t))
    fond = x0 + 0.004
    # cinq rayons, à section trapèze, plus larges au moyeu
    for i in range(5):
        a = a0 + 2 * math.pi * i / 5
        ca, sa = math.cos(a), math.sin(a)
        q = lambda r, l, x: (-x, c[0] + r * ca - l * sa, c[1] + r * sa + l * ca)
        w = lambda r, l: (r * ca - l * sa, r * sa + l * ca)
        M.volume()
        S = [(-1.0, fond), (-0.92, x1 - 0.021), (-0.52, x1 - 0.012), (0.52, x1 - 0.012), (0.92, x1 - 0.021), (1.0, fond)]
        bouts = []
        for r, l in ((0.030, 0.0190), (0.1230, 0.0135)):
            bouts.append(([q(r, l * s, x) for s, x in S], [w(r, l * s * (1.0 if abs(s) < 1 else 1.12)) for s, x in S]))
        M.bande(bouts[0][0], bouts[1][0], bouts[0][1], bouts[1][1], "roue_rayons", ROUGE, False, 1.25, copie)
        f = [bouts[0][0][0], bouts[0][0][-1], bouts[1][0][-1], bouts[1][0][0]]
        M.face(f, cache(f), "cache_3", ROUGE, 0.2, copie)
        for b in bouts:
            M.pleine([b[0]], [cache(b[0])], "cache_3", ROUGE, 0.2, copie)
    # contrepoids : un croissant en face du maneton
    M.volume()
    k = 7
    t = [a0 + math.pi + math.radians(-50 + 100 * i / (k - 1)) for i in range(k)]
    dehors, dedans_ = [(0.1235, a) for a in t], [(0.086 - 0.012 * math.cos((a - a0 - math.pi) * 1.8), a) for a in t]
    C = dehors + dedans_[::-1]
    Q = Z([U(r, a) for r, a in C])
    Qi, _ = Fo.decaler_contour(Q, -0.005)
    xb = x1 - 0.009
    pt = lambda L_, x: [(-x, c[0] + p_[0], c[1] + p_[1]) for p_ in L_]
    M.bande(pt(Q, fond), pt(Q, xb - 0.005), [tuple(p_) for p_ in Fo.decaler_contour(Q, 0.004)[0]], [tuple(p_) for p_ in Q], "roue_poids", ROUGE, True, 1.25, copie)
    M.bande(pt(Q, xb - 0.005), pt(Qi, xb), [tuple(p_) for p_ in Q], [tuple(p_) for p_ in Qi], "roue_poids", ROUGE, True, 1.25, copie)
    M.pleine([pt(Qi, xb)], [[tuple(p_) for p_ in Qi]], "roue_poids", ROUGE, 1.25, copie)
    M.pleine([pt(Q, fond)], [cache(Q)], "cache_3", ROUGE, 0.2, copie)
    # moyeu et son bouchon de laiton
    tour(M, "moyeu", c, "x", [(fond, 0), (fond, 0.046), (x1 - 0.004, 0.044), (x1 + 0.001, 0.038), (x1 + 0.001, 0.0265), (x1 + 0.003, 0.0255), (x1 + 0.006, 0.0195), (x1 + 0.007, 0)], 12,
         [ROUGE, ROUGE, ROUGE, ROUGE, LAITON, LAITON, LAITON], plat=(2, 3, 4, 5, 6), copie=copie, dens=1.25)
    # bossage du maneton, tourillon, écrou (il tourne avec la roue et retient la bielle)
    m_ = (c[0] + F.MANETON[0], c[1] + F.MANETON[1])
    d1 = len(M.f)
    tour(M, "manet", m_, "x", [(fond, 0), (fond, 0.032), (x1 + 0.001, 0.031), (x1 + 0.005, 0.027), (x1 + 0.005, 0)], 10, [ROUGE, ROUGE, ROUGE, ACIER], plat=(2, 3), copie=copie, dens=1.25)
    xe = F.X_BIELLE[1] + 0.003
    tour(M, "manet2", m_, "x", [(x1 - 0.010, 0), (x1 - 0.010, F.R_TOURILLON), (xe, F.R_TOURILLON), (xe, 0.0245), (xe + 0.007, 0.0245), (xe + 0.011, 0.0190), (xe + 0.011, 0)], 8,
         [ACIER, ACIER, ACIER, ACIER, ACIER, ACIER], plat=(4, 5), copie=copie, dens=1.25)
    M.miroir(v0)
    # essieu
    d = len(M.f)
    tour(M, "essieu", c, "x", [(-(x0 + 0.022), 0), (-(x0 + 0.022), F.R_AXE), (x0 + 0.022, F.R_AXE), (x0 + 0.022, 0)], 10, ACIER, copie=copie, dens=0.4)


def bielle(M):
    """bielle d'accouplement : deux têtes rondes percées, un corps en I. Elle ne touche rien : un jeu de 0,003 autour des tourillons."""
    F = Fo
    M.volume()
    d0 = len(M.f)
    y1, z1 = F.AXE_BIELLE
    y0 = y1 + F.ROUE_B[0] - F.ROUE_A[0]
    x0, x1, c, R, h = *F.X_BIELLE, 0.005, 0.0360, 0.0235
    a = math.degrees(math.asin(h / R))
    n = 9
    E = Z(F.arc(y0, z1, R, a, 360 - a, n + 3) + F.arc(y1, z1, R, 180 + a, 540 - a, n + 3))
    trous = [Z(F.arc(yy, z1, F.R_ALESAGE, 11 + 9 * k_, 371 + 9 * k_, 10)[:-1]) for k_, yy in enumerate((y0, y1))]
    # la gorge du corps en I
    g = 0.0105
    G = Z([(y0 + R + 0.014, z1 - g), (y1 - R - 0.014, z1 - g), (y1 - R - 0.004, z1), (y1 - R - 0.014, z1 + g), (y0 + R + 0.014, z1 + g), (y0 + R + 0.004, z1)])
    lo = lambda P: [(p[0] - y0, p[1] - z1) for p in P]
    v = lambda P, x: [(-x, *p) for p in P]
    E1 = F.decaler_contour(E, -c)[0]
    M.bande(v(E, x0), v(E, x1 - c), lo(F.decaler_contour(E, 0.022)[0]), lo(E), "bielle", LAITON, True, 1.15)
    M.bande(v(E, x1 - c), v(E1, x1), lo(E), lo(E1), "bielle", LAITON, True, 1.15)
    G1 = F.decaler_contour(G, -0.004)[0]
    M.bande(v(G, x1), v(G1, x1 - 0.008), lo(G), lo(G1), "bielle", LAITON, True, 1.15)
    M.pleine([v(G1, x1 - 0.008)], [lo(G1)], "bielle", LAITON, 1.15)
    M.pleine([v(E1, x1), v(G, x1)] + [v(t, x1) for t in trous], [lo(E1), lo(G)] + [lo(t) for t in trous], "bielle", LAITON, 1.15)
    M.pleine([v(E, x0)] + [v(t, x0) for t in trous], [cache(E)] + [cache(t) for t in trous], "cache_2", LAITON, 0.2)
    for t in trous:
        M.bande(v(t, x1), v(t, x0), [(0, 0)] * len(t), [(0.001, 0.001)] * len(t), "cache_2", LAITON, True, 0.2)
    M.miroir(d0)


def manche(M, B):
    """deux plaquettes de bois rivetées sur la soie d'acier"""
    Y = [-0.440, -0.36, -0.24, -0.06, 0.12, 0.32, 0.48, 0.625]
    # une poignée de Bowie : creux pour l'index, ventre dans la paume, talon évasé
    haut = np.array([-0.128, -0.116, -0.112, -0.124, -0.130, -0.120, -0.114, -0.132])
    bas = np.array([0.140, 0.122, 0.116, 0.140, 0.150, 0.132, 0.126, 0.150])
    ep = np.array([0.092, 0.084, 0.082, 0.096, 0.100, 0.088, 0.084, 0.096])
    M.volume()
    d0 = len(M.f)
    an, uv_ = [], []
    for y, h, b, e in zip(Y, haut, bas, ep):
        c, d = (h + b) / 2, (b - h) / 2
        s = [(0.0, h), (-0.017, h)] + [(-(0.017 + (e - 0.017) * math.sin(t) ** 0.62), c - d * math.copysign(abs(math.cos(t)) ** 0.80, math.cos(t))) for t in np.linspace(0.22, math.pi - 0.22, 9)] \
            + [(-0.017, b), (0.0, b)]
        L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Z(s), axis=0).T))])
        an.append([(x, y, z) for x, z in s])
        uv_.append([(y, l) for l in L])
    k = len(an[0])
    for i in range(len(Y) - 1):
        for j in range(k - 1):
            M.face([an[i][j], an[i + 1][j], an[i + 1][j + 1], an[i][j + 1]], [uv_[i][j], uv_[i + 1][j], uv_[i + 1][j + 1], uv_[i][j + 1]], "manche",
                   ACIER if j in (0, k - 2) else BOIS, 0.62)
    for a in (an[0], an[-1]):
        M.pleine([a], [cache(a)], "cache_5", BOIS, 0.2)
    M.miroir(d0, True)
    d0 = len(B.f)
    for y in (-0.300, -0.050, 0.200, 0.450):
        x = float(np.interp(y, Y, ep)) - 0.004
        rivet(B, y, float(np.interp(y, Y, haut) + np.interp(y, Y, bas)) / 2, x, 0.024, 0.012, copie=True)
    B.miroir(d0)


def pommeau(M):
    """tampon de wagon : virole, fût, plateau bombé"""
    p = [(0.598, 0), (0.598, 0.128), (0.604, 0.134), (0.648, 0.134), (0.654, 0.128), (0.654, 0.080), (0.735, 0.074), (0.742, 0.140), (0.750, 0.150), (0.782, 0.150), (0.796, 0.142), (0.838, 0.085), (0.850, 0)]
    m = [LAITON, LAITON, LAITON, LAITON, LAITON, FONTE, FONTE, ROUGE, ROUGE, ACIER, ACIER, ACIER]
    tour(M, "pommeau", (0.012,), "y", p, 11, m, demi=True, dens=0.6)


def construire():
    M = {n: Maille(n) for n in PIECES}
    lame(M["Teinte_Lame"])
    chassis(M["Corps_Chassis"], M["Corps_Laiton"])
    foyer(M["Corps_Foyer"])
    cheminee(M["Corps_Cheminee"])
    roue(M["Corps_RoueA"], Fo.ROUE_A, False)
    roue(M["Corps_RoueB"], Fo.ROUE_B, True)
    bielle(M["Corps_Bielle"])
    manche(M["Corps_Manche"], M["Corps_Laiton"])
    pommeau(M["Corps_Pommeau"])
    return M


# ------------------------------------------------------------------ ATLAS : ranger les planches dans le carré
MARGE = 6


def ranger(D):
    """D : nom -> [u0, v0, u1, v1, densité]. Rend nom -> (x px, y px, px par stud, tourné, u0, v0). La plus grande densité commune qui tient."""
    def essai(k):
        libres = [(0, 0, RES, RES)]
        out = {}
        tailles = []
        for n, (u0, v0, u1, v1, d) in D.items():
            dd = LAME_PX * d if n in ("lameR", "lameV") else k * d
            tailles.append((n, max(4, math.ceil((u1 - u0) * dd)) + 2 * MARGE, max(4, math.ceil((v1 - v0) * dd)) + 2 * MARGE, dd))
        for n, w, h, dd in sorted(tailles, key=lambda t: -max(t[1], t[2]) * 4096 - min(t[1], t[2])):
            mieux = None
            for (x, y, W, H) in libres:
                for (a, b, t) in ((w, h, False), (h, w, True)):
                    if a <= W and b <= H:
                        s = (min(W - a, H - b), max(W - a, H - b))
                        if mieux is None or s < mieux[0]:
                            mieux = (s, x, y, a, b, t)
            if mieux is None:
                return None
            _, x, y, a, b, t = mieux
            out[n] = (x + MARGE, y + MARGE, dd, t, D[n][0], D[n][1])
            neuf = []
            for (X, Y, W, H) in libres:
                if x >= X + W or x + a <= X or y >= Y + H or y + b <= Y:
                    neuf.append((X, Y, W, H))
                    continue
                if x > X:
                    neuf.append((X, Y, x - X, H))
                if x + a < X + W:
                    neuf.append((x + a, Y, X + W - x - a, H))
                if y > Y:
                    neuf.append((X, Y, W, y - Y))
                if y + b < Y + H:
                    neuf.append((X, y + b, W, Y + H - y - b))
            libres = [r for i, r in enumerate(neuf) if not any(i != j and r[0] >= q[0] and r[1] >= q[1] and r[0] + r[2] <= q[0] + q[2] and r[1] + r[3] <= q[1] + q[3] and (r != q or i > j)
                                                              for j, q in enumerate(neuf))]
        return out
    bas, haut, bon = 300.0, 1800.0, None
    for _ in range(11):
        k = (bas + haut) / 2
        r = essai(k)
        if r:
            bon, bas = (k, r), k
        else:
            haut = k
    print("  atlas : %d planches, %.0f px par stud (lame : %d)" % (len(D), bon[0], LAME_PX))
    return bon[1]


LAME_PX = 1000


def poser_uv(place, pl, u, v):
    x, y, d, t, u0, v0 = place[pl]
    a, b = (u - u0) * d, (v - v0) * d
    if t:
        a, b = b, a
    return ((x + a) / RES, (y + b) / RES)


# ------------------------------------------------------------------ MAILLAGES BLENDER
def souder(M, place):
    """-> dict de tableaux : sommets, faces, uv par coin, normales par coin, matière, volume, copie. Faces orientées vers l'extérieur."""
    import bmesh
    ids, pos, F, garde = {}, [], [], []
    for f in M.f:
        q = []
        for p in f[0]:
            k = (f[4],) + tuple(round(c, 5) for c in p)
            if k not in ids:
                ids[k] = len(pos)
                pos.append(p)
            q.append(ids[k])
        r, u = [], []
        for i, a in enumerate(q):
            if a != q[i - 1]:
                r.append(a)
                u.append(f[1][i])
        if len(set(r)) == len(r) and len(r) >= 3:
            # tout en triangles, coupés par la diagonale la plus courte
            if len(r) == 4:
                d = lambda a, b: np.linalg.norm(Z(pos[r[a]]) - Z(pos[r[b]]))
                T = ((0, 1, 2), (0, 2, 3)) if d(0, 2) <= d(1, 3) else ((0, 1, 3), (1, 2, 3))
            else:
                T = [(0, i, i + 1) for i in range(1, len(r) - 1)]
            for t in T:
                P = [Z(pos[r[i]]) for i in t]
                if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) < 1e-12:
                    continue
                F.append([r[i] for i in t])
                garde.append(([u[i] for i in t], f[2], f[3], f[4], f[5], f[6], f[7]))
    # orientation : par volume, avec bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pos]
    bf = []
    for t in F:
        try:
            bf.append(bm.faces.new([vs[i] for i in t]))
        except ValueError:
            raise RuntimeError("face en double dans %s : %s" % (M.nom, [pos[i] for i in t]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    faces, uvs = [], []
    for f, t, g in zip(bf, F, garde):
        o = [v.index for v in f.verts]
        faces.append(o)
        uvs.append([poser_uv(place, g[1], *g[0][t.index(i)]) for i in o])
    bm.free()
    pos = Z(pos)
    faces = Z(faces)
    N = np.cross(pos[faces[:, 1]] - pos[faces[:, 0]], pos[faces[:, 2]] - pos[faces[:, 0]])
    aire = np.linalg.norm(N, axis=1)
    n = N / aire[:, None]
    # normales de coin : moyenne pondérée par la surface, entre faces du même volume à moins de 50 degrés
    # (un polygone coupé en triangles ne compte qu'une fois, avec sa surface entière : sinon l'ombrage dépend de la coupe)
    po, liss = Z([g[5] for g in garde]), Z([g[6] for g in garde])
    _, po = np.unique(po, return_inverse=True)
    PN = np.zeros((po.max() + 1, 3))
    np.add.at(PN, po, N)
    un = PN / (np.linalg.norm(PN, axis=1, keepdims=True) + 1e-12)
    voisins = [{} for _ in pos]
    for i, f in enumerate(faces):
        for v in f:
            voisins[v][po[i]] = liss[i]
    cn = np.zeros((len(faces), 3, 3))
    for i, f in enumerate(faces):
        a = un[po[i]]
        for k, v in enumerate(f):
            cn[i, k] = norme(sum(PN[j] for j, l in voisins[v].items() if l == liss[i] and a @ un[j] > 0.64))
    return dict(pos=pos, faces=faces, uv=Z(uvs), nor=cn, nf=n, mat=Z([g[2] for g in garde]), vol=Z([g[3] for g in garde]), copie=Z([g[4] for g in garde]), pl=[g[1] for g in garde])


def maillage(nom, g, mat, quoi=None):
    k = np.ones(len(g["faces"]), bool) if quoi is None else quoi
    me = bpy.data.meshes.new(nom)
    f = g["faces"][k]
    u, inv = np.unique(f, return_inverse=True)
    f = inv.reshape(f.shape)
    me.from_pydata([tuple(p) for p in g["pos"][u]], [], [tuple(map(int, t)) for t in f])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", g["uv"][k].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.normals_split_custom_set([tuple(v) for v in g["nor"][k].reshape(-1, 3)])
    me.materials.append(mat)
    me.update()
    return me


def matiere(nom="LastTrain_PBR"):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc):
        t = n.new("ShaderNodeTexImage")
        f = os.path.join(ICI, "LastTrain_%s.png" % suf)
        if os.path.exists(f):
            t.image = bpy.data.images.load(f, check_existing=True)
            t.image.reload()
            t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t.outputs[0]
    l.new(tex("Couleur", False), b.inputs["Base Color"])
    l.new(tex("Metal", True), b.inputs["Metallic"])
    l.new(tex("Rugosite", True), b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True), nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    # reflet chaud : masque x teinte de l'objet (0 = éteint)
    t = n.new("ShaderNodeAttribute")
    t.attribute_type, t.attribute_name = "OBJECT", "teinte_lueur"
    mx = n.new("ShaderNodeVectorMath")
    mx.operation = "MULTIPLY"
    l.new(tex("Emissif", True), mx.inputs[0])
    l.new(t.outputs["Color"], mx.inputs[1])
    l.new(mx.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    return m


def cube(nom, p, c=0.02):
    h = c / 2
    v = [(p[0] + a * h, p[1] + b * h, p[2] + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.uv_layers.new(name="UVMap")
    return me


GEO, PLACE = {}, {}


def monter():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PL.d.clear()
    M = construire()
    PLACE.clear()
    PLACE.update(ranger(PL.d))
    mat = matiere()
    objs = {}
    for n in PIECES:
        GEO[n] = souder(M[n], PLACE)
        o = bpy.data.objects.new(n, maillage(n, GEO[n], mat))
        bpy.context.scene.collection.objects.link(o)
        objs[n] = o
    for nom, p in REPERES.items():
        o = bpy.data.objects.new("Marqueur_" + nom, cube("Marqueur_" + nom, p))
        bpy.context.scene.collection.objects.link(o)
        o.hide_render = True
        o.display_type = "WIRE"
        objs[o.name] = o
    return objs


# ------------------------------------------------------------------ POSES (les mêmes axes que fiche.json)
def pivot(p, axe, deg):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-p)


def matrices(R=0.0, Bi=None):
    """R = angle des deux roues (degrés, + = le train avance vers la pointe). La bielle compense : -R."""
    a = pivot((0, *Fo.ROUE_A), (-1, 0, 0), R)
    return {"RoueA": a, "RoueB": pivot((0, *Fo.ROUE_B), (-1, 0, 0), R), "Bielle": a @ pivot((0, *Fo.AXE_BIELLE), (-1, 0, 0), -R if Bi is None else Bi)}


# ------------------------------------------------------------------ EXPORT
def exporter(objs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs.values():
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs["Teinte_Lame"]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True, mesh_smooth_type="FACE", use_tspace=True,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=True, path_mode="STRIP")
    print("EXPORT :", FBX, os.path.getsize(FBX), "octets")


if __name__ == "__main__":
    etapes = set(sys.argv[sys.argv.index("--") + 1:]) if "--" in sys.argv else set()
    O = monter()
    tri = {n: len(GEO[n]["faces"]) for n in PIECES}
    print(tri, sum(tri.values()))
    if not etapes or "modele" in etapes:
        exporter(O)
        import verifier_lasttrain as Ve
        Ve.tout(sys.modules["__main__"], O, tri)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, "LastTrain.blend"), compress=True, relative_remap=True)
    if not etapes or "textures" in etapes:
        import cuire_lasttrain as Cu
        Cu.cuire(sys.modules["__main__"], O)
        import peindre_lasttrain as Pe
        Pe.peindre()
