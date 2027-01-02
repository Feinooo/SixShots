# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- STAND DES BUNDLES du lobby (id : Stand_Bundles), 2027-01-02. Tout est calculé ici.
  blender.exe -b --factory-startup -P stand_bundles.py              -> textures, FBX, .blend, fiche.json, rendus
  ... -P stand_bundles.py -- --rapide --essais=<dossier> [--rendus=face,trois_quarts,...] [--sans-cuisson] [--compte]
Unités : 1 unité = 1 stud. Origine = centre de l'emprise, au sol. Repère de TRAVAIL : avant = -Y, comme le stand des amis.
À l'EXPORT tout est tourné d'un demi-tour (contrat : la face avant regarde -Z de Roblox) : Roblox (x, y, z) = travail (-x, z, y).
"""
import bpy
import bmesh
import math
import os
import sys
import json
import time
import numpy as np
from mathutils import Vector, Matrix

ICI = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, ICI)
import outils3d as O                                                                     # noqa: E402
from outils3d import *                                                                   # noqa: E402,F403

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS
OPT = {a.split("=")[0]: a.split("=", 1)[1] for a in ARGS if "=" in a}
ESSAIS = OPT.get("--essais", os.path.join(ICI, "rendus"))
IDENT = "Stand_Bundles"
O.PRE = "SB_"
O.ZONES[:] = ["Pierre", "Ivoire", "Graphite", "Champagne", "Bois", "Niche", "Fond", "Givre", "Medaille", "Ecran"]
LED_CHAUD = (255, 214, 170)
# couleurs d'essai des rendus seulement (le jeu met la rareté) : MYTHIC, LEGENDARY, EPIC
RARETES = {1: (255, 64, 96), 2: (255, 176, 40), 3: (176, 92, 255)}

HAUT, AVANT = (0, 0, 1), (0, -1, 0)
U, V = (1, 0, 0), (0, 0, 1)
# estrade en arc
SX, YAV, YAR, SH = 6.20, -2.50, 2.50, 0.34
FLECHE, RC_AV, RC_AR = 1.10, 0.90, 0.28
R_AV = (SX * SX + FLECHE * FLECHE) / (2 * FLECHE)
# portique ivoire : avant, mur du fond, dos
MX, YP, YW, YB = 6.05, 1.30, 2.10, 2.42
ZT, FL_H, RM = 7.46, 0.24, 0.85                     # sommet au milieu, flèche du cintre, rayon des épaules
R_H = (MX * MX + FL_H * FL_H) / (2 * FL_H)
BX, BZ, RB = 5.65, 6.30, 0.30                       # baie : demi-largeur, haut, rayon des coins
ZP, ZL = 0.50, 2.06                                 # lattes : bas, haut
ZG = 2.16                                           # dessus de la lisse champagne, départ du fond graphite
XM = 2.02                                           # montants champagne entre les trois travées
# titre
TL, TH, TZ = 6.0, 0.68, 6.86
GX, GH = 3.62, 0.80                                 # cartouche : demi-longueur, hauteur
# socles : x, y, rayon, dessus, hauteur de l'arme ; plaque : largeur, hauteur, bas
SOCLES = {1: (0.0, -0.42, 1.40, 2.02, 4.78), 2: (-3.92, 0.15, 1.25, 1.70, 4.60), 3: (3.92, 0.15, 1.25, 1.70, 4.60)}
PLAQUES = {1: (2.44, 0.94, 0.56), 2: (2.24, 0.86, 0.44), 3: (2.24, 0.86, 0.44)}
TILT = math.radians(32)


# ===================================================================================================  FORMES
def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(a0 + (a1 - a0) * k / n), cy + r * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


def contour_estrade(d=0.0):
    """(x, y) CCW : avant en arc de cercle, tous les coins ronds ; d = marge vers l'intérieur (courbes parallèles exactes)"""
    yc = YAV + R_AV
    a1 = math.acos((SX - RC_AV) / (R_AV - RC_AV))
    yf = yc - (R_AV - RC_AV) * math.sin(a1)
    p = arc(0, yc, R_AV - d, -math.pi + a1, -a1, 22)                                     # l'arc avant, de gauche à droite
    p += arc(SX - RC_AV, yf, RC_AV - d, -a1, 0, 6)[1:]
    p += arc(SX - RC_AR, YAR - RC_AR, RC_AR - d, 0, math.pi / 2, 3)
    p += arc(-SX + RC_AR, YAR - RC_AR, RC_AR - d, math.pi / 2, math.pi, 3)
    p += arc(-SX + RC_AV, yf, RC_AV - d, math.pi, math.pi + a1, 6)[:-1]
    return p




def contour_portique(d=0.0, z0=SH):
    """(x, z) ouvert, du bas droit au bas gauche par le haut cintré ; fermé par l'estrade"""
    zc = ZT - R_H
    a1 = math.acos((MX - RM) / (R_H - RM))
    zf = zc + (R_H - RM) * math.sin(a1)
    p = [(MX - d, z0)] + arc(MX - RM, zf, RM - d, 0, a1, 8)
    p += arc(0, zc, R_H - d, a1, math.pi - a1, 12)[1:-1]
    p += arc(-MX + RM, zf, RM - d, math.pi - a1, math.pi, 8) + [(-MX + d, z0)]
    return p


def contour_baie(d=0.0, z0=SH):
    """(x, z) ouvert, du bas gauche au bas droit ; d > 0 : vers l'ivoire"""
    r = RB + d
    p = [(-BX - d, z0)] + arc(-BX + RB, BZ - RB, r, math.pi, math.pi / 2, 4)
    return p + arc(BX - RB, BZ - RB, r, math.pi / 2, 0, 4) + [(BX + d, z0)]


def pilule(x, h, zc, n=12):
    r = h / 2
    return arc(x - r, zc, r, -math.pi / 2, math.pi / 2, n) + arc(-x + r, zc, r, math.pi / 2, 3 * math.pi / 2, n)


def bm_ecran(L, H, y0, y1, z=0.0):
    """plan d'écriture : la face lisible et un dos caché, sans chants (aucun trait visible au bord) ; l'épaisseur de la pièce reste"""
    bm = bm_boite(-L / 2, L / 2, y0, y1, z - H / 2, z + H / 2)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.y) < 0.5], context="FACES")
    return bm


def face_plane(poly, y, avant=True):
    """face pleine dans (x, z), à la profondeur y"""
    bm = bm_plaque_trouee(poly, [], (0, y, 0), U, V)
    if not avant:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.normal_update()
    return bm


def filtrer_bas(p):
    return p.z < SH + 0.001


def etape_estrade():
    def s(d, z):
        return (contour_estrade(d), z)
    ajouter(IDENT, bm_empile([s(0.20, 0.0), s(0.20, 0.085)], bas=False, haut=False), "Graphite")
    ajouter(IDENT, bm_empile([s(0.20, 0.085), s(0.0, 0.085), s(0.0, SH - 0.05), s(0.05, SH)], bas=False), "Pierre", lissage=50)
    ajouter("Neon_Led", bm_anneau(contour_estrade(0.06), contour_estrade(0.19), 0.014, 0.080, sans_interieur=True), "Ivoire")


def etape_portique():
    ext, baie = contour_portique(), contour_baie()
    ajouter(IDENT, face_plane(baie + ext, YP), "Ivoire", lisse=False)                                          # façade en U
    ajouter(IDENT, bm_tube_plan(ext, 0.0, YB - YP - 0.08, (0, YP, 0), U, V, (0, 1, 0)), "Ivoire", lissage=40, cachee=filtrer_bas)
    ajouter(IDENT, bm_tube_plan(list(reversed(baie)), 0.0, YW - YP, (0, YP, 0), U, V, (0, 1, 0), dedans=True), "Ivoire", lissage=40, cachee=filtrer_bas)
    # dos chanfreiné
    bm = bmesh.new()
    a, b = [[bm.verts.new((p[0], y, p[1])) for p in contour_portique(d)] for d, y in ((0, YB - 0.08), (0.08, YB))]
    for i in range(len(a) - 1):
        bm.faces.new((a[i + 1], a[i], b[i], b[i + 1]))
    bm.faces.new(list(reversed(b)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    ajouter(IDENT, bm, "Ivoire", lissage=30)
    # au dos, vu des classements : le barillet à six chambres du lobby, en filets champagne
    def filet(cx, cz, R, w, n):
        ajouter(IDENT, bm_revolution([(R - w, -0.004), (R - w + 0.012, 0.045), (R - 0.012, 0.045), (R, -0.004)], (cx, YB, cz), (0, 1, 0), n), "Champagne", lissage=40)
    filet(0, 3.30, 1.45, 0.085, 40)
    for k in range(6):
        filet(0.86 * math.sin(k * math.pi / 3), 3.30 + 0.86 * math.cos(k * math.pi / 3), 0.33, 0.065, 16)
    ajouter(IDENT, bm_revolution([(0, 0.055), (0.16, 0.045), (0.22, -0.004)], (0, YB, 3.30), (0, 1, 0), 16), "Champagne", lissage=40)
    # jonc champagne sur l'arête du dehors, ruban de lumière au bord de la baie
    ajouter(IDENT, bm_bande(contour_portique(-0.04), contour_portique(0.05), YP - 0.055, YP + 0.05, axe="y"), "Champagne", lissage=40)
    ajouter("Neon_Led", bm_bande(contour_baie(0.015), contour_baie(0.085), YP - 0.030, YP + 0.01, axe="y"), "Ivoire", lissage=40)


def etape_fond():
    """au fond de la baie : plinthe, lattes de chêne, lisse champagne à gorge lumineuse, grand fond graphite à trois travées"""
    def r(z0, z1, x=BX):
        return [(-x, z0), (x, z0), (x, z1), (-x, z1)]
    ajouter(IDENT, bm_polygone(r(SH, ZP), (0, YW - 0.11, 0), U, V), "Graphite")
    ajouter(IDENT, bm_polygone([(-BX, YW - 0.11), (BX, YW - 0.11), (BX, YW), (-BX, YW)], (0, 0, ZP), (1, 0, 0), (0, 1, 0)), "Graphite")
    ajouter(IDENT, bm_polygone(r(ZP, ZL), (0, YW, 0), U, V), "Niche")
    nb = 41
    pas = 2 * BX / nb
    for k in range(nb):
        x = -BX + pas * (k + 0.5)
        bm = bm_boite(x - pas * 0.34, x + pas * 0.34, YW - 0.085, YW, ZP, ZL)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > 0.5 or abs(f.normal.z) > 0.5], context="FACES")
        ajouter(IDENT, bm, "Bois", lisse=False)
    # lisse : nez champagne, gorge lumineuse derrière
    bm = bm_boite(-BX, BX, YW - 0.16, YW - 0.07, ZL - 0.015, ZG)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.x) > 0.5], context="FACES")
    ajouter(IDENT, bm, "Champagne", lisse=False)
    ajouter(IDENT, bm_polygone([(-BX, YW - 0.07), (-BX, YW), (BX, YW), (BX, YW - 0.07)], (0, 0, ZL - 0.015), (1, 0, 0), (0, 1, 0)), "Champagne")
    ajouter("Neon_Led", bm_polygone([(-BX, YW - 0.07), (BX, YW - 0.07), (BX, YW), (-BX, YW)], (0, 0, ZG - 0.03), (1, 0, 0), (0, 1, 0)), "Ivoire", lisse=False)
    # fond
    ajouter(IDENT, face_plane([(-BX, ZL)] + contour_baie()[1:-1] + [(BX, ZL)], YW - 0.0), "Fond", lisse=False)
    for s in (-1, 1):
        bm = bm_boite(s * XM - 0.04, s * XM + 0.04, YW - 0.11, YW, ZG - 0.04, BZ)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > 0.5 or abs(f.normal.z) > 0.5], context="FACES")
        ajouter(IDENT, bm, "Champagne", lisse=False)
    # trois petits projecteurs sous le linteau
    for i, (x, y, rr, zt, za) in SOCLES.items():
        c = (x, (YP + YW) / 2, BZ)
        ajouter(IDENT, bm_revolution([(0.15, 0.015), (0.15, 0.045), (0.20, 0.045), (0.22, 0.02), (0.22, -0.005)], c, (0, 0, -1), 20), "Champagne", lissage=40)
        ajouter("Neon_Led", bm_revolution([(0, 0.02), (0.15, 0.02)], c, (0, 0, -1), 20), "Ivoire")


def etape_titre():
    c = pilule(GX, GH, TZ)
    ajouter(IDENT, face_plane(c, YP - 0.034), "Graphite", lisse=False)
    ajouter(IDENT, bm_cadre_plan(c, 0.0, 0.050, -0.01, 0.085, (0, YP, 0), U, V, AVANT), "Champagne", lissage=40)
    ajouter("Panneau_Titre", bm_ecran(TL, TH, YP - 0.040, YP - 0.01, TZ), "Ecran", lisse=False)
    for s in (-1, 1):                                                                     # médailles barillet
        o = (s * 4.62, YP, TZ - 0.03)
        ajouter(IDENT, bm_revolution([(0, 0.055), (0.235, 0.055), (0.27, 0.035), (0.28, -0.005)], o, AVANT, 24), "Medaille", lissage=50)


def etape_socles():
    n = 40
    for i, (x, y, r, zt, za) in SOCLES.items():
        c, neon = (x, y, 0), "Neon_Socle_%d" % i
        # pied : âme graphite, filet de lumière, dessous
        ajouter(IDENT, bm_revolution([(r - 0.14, SH + 0.105), (r - 0.14, SH - 0.005)], c, HAUT, n), "Graphite", lissage=60)
        ajouter(neon, bm_revolution([(r - 0.035, SH + 0.106), (r - 0.035, SH + 0.015), (r - 0.14, SH + 0.015)], c, HAUT, n), "Ivoire", lissage=60)
        ajouter(IDENT, bm_revolution([(r, zt - 0.16), (r, SH + 0.125), (r - 0.02, SH + 0.105), (r - 0.14, SH + 0.105)], c, HAUT, n), "Ivoire", lissage=40)
        # couronne champagne
        ajouter(IDENT, bm_revolution([(r - 0.045, zt), (r + 0.030, zt), (r + 0.055, zt - 0.025), (r + 0.055, zt - 0.165), (r + 0.030, zt - 0.20), (r, zt - 0.20)], c, HAUT, n), "Champagne", lissage=40)
        # anneau de lumière du dessus
        ajouter(neon, bm_revolution([(r - 0.245, zt - 0.02), (r - 0.225, zt + 0.018), (r - 0.065, zt + 0.018), (r - 0.045, zt)], c, HAUT, n), "Ivoire", lissage=60)
        # plateau givré, fin jonc champagne
        ajouter(IDENT, bm_revolution([(r - 0.300, zt - 0.015), (r - 0.290, zt + 0.008), (r - 0.245, zt + 0.008), (r - 0.240, zt - 0.02)], c, HAUT, n), "Champagne", lissage=60)
        ajouter(IDENT, bm_revolution([(0.36, zt - 0.012), (r - 0.300, zt - 0.012)], c, HAUT, n), "Givre", lissage=40)
        ajouter(IDENT, bm_revolution([(0, zt + 0.055), (0.17, zt + 0.048), (0.27, zt + 0.022), (0.30, zt + 0.022), (0.345, zt + 0.010), (0.36, zt - 0.012)], c, HAUT, n // 2), "Champagne", lissage=32)


def repere_plaque(i):
    """centre de la face lisible, matrice (rotation) : x = droite, -y = vers le joueur, z = haut de la plaque"""
    x, y, r = SOCLES[i][:3]
    L, H, z0 = PLAQUES[i]
    c = Vector((x, y - r - 0.10 - H / 2 * math.sin(TILT), z0 + H / 2 * math.cos(TILT)))
    return c, Matrix.Rotation(-TILT, 4, "X")


def taille_plaque(i):
    return PLAQUES[i][0] - 0.20, PLAQUES[i][1] - 0.18


def etape_plaques():
    for i, (L, H, z0) in PLAQUES.items():
        x, y, r = SOCLES[i][:3]
        c, R = repere_plaque(i)
        M = Matrix.Translation(c) @ R
        e = 0.05
        P = rect_rond(L / 2 - e, H / 2 - e, 0.09, 3)
        ajouter(IDENT, transformer(bm_cadre_plan(P, 0.0, e, -0.085, 0.022, (0, 0, 0), U, V, AVANT), M), "Champagne", lissage=40)
        ajouter(IDENT, transformer(face_plane(P, -0.004), M), "Graphite", lisse=False)
        ajouter(IDENT, transformer(face_plane(inset(P, -e), 0.085, False), M), "Graphite", lisse=False)
        w, h = taille_plaque(i)
        ajouter("Plaque_%d" % i, transformer(bm_ecran(w, h, -0.012, 0.03), M), "Ecran", lisse=False)
        # pupitre : du dos de la plaque jusque dans le socle
        b0, b1 = M @ Vector((0, 0.084, -H / 2 + 0.10)), M @ Vector((0, 0.084, H / 2 - 0.30))
        yf = y - r + 0.42
        p = [(b0.y + 0.07, SH), (yf, SH), (yf, b1.z), (b1.y, b1.z), (b0.y, b0.z)]
        bm = bm_prisme(p, x - 0.62, x + 0.62, "x")
        mortes = [f for f in bm.faces if all(v.co.y > yf - 1e-4 for v in f.verts) or all(v.co.z < SH + 1e-4 for v in f.verts)]
        bmesh.ops.delete(bm, geom=mortes, context="FACES")
        ajouter(IDENT, bm, "Graphite", lisse=False)


MARQUEURS = {"Marqueur_Origine": (0, 0, 0)}
MARQUEURS.update({"Marqueur_Arme_%d" % i: (s[0], s[1], s[4]) for i, s in SOCLES.items()})
ORDRE = [IDENT, "Panneau_Titre", "Plaque_1", "Plaque_2", "Plaque_3"]


def construire(coll):
    for f in (etape_estrade, etape_portique, etape_fond, etape_titre, etape_socles, etape_plaques):
        f()
    return poser_pieces(coll, ORDRE)


# ===================================================================================================  PEINTURE
R_CHAMP = [(0.0, (92, 66, 40)), (0.25, (150, 116, 74)), (0.45, (198, 164, 112)), (0.65, (226, 198, 150)), (0.85, (250, 232, 198)), (1.0, (255, 250, 236))]
R_GRAPHITE = [(0.0, (22, 24, 31)), (0.35, (36, 40, 50)), (0.6, (54, 59, 72)), (0.85, (92, 99, 116)), (1.0, (140, 148, 168))]


def f_metal(Tl, pts, force=1.0, ao=0.65, ombre=(30, 24, 22), arete=0.55, rugo=0.28, metal=0.25, plus=0.0, strie=0.0):
    e = 0.44 + (reflets(Tl.NL) - 0.44) * force + plus + strie
    ar = usure_claire(Tl)
    C = rampe(np.clip(e + ar * arete * 0.5, 0, 1), pts)
    Tl.C[:] = mix(c01(ombre)[None, :], C, 1 - ao * (1 - np.clip(Tl.AO, 0, 1)))
    Tl.R[:] = rugo - 0.05 * ar
    Tl.M[:] = metal


def brosse(P, axe, pas=0.035, g=3):
    e1, e2 = [6.0] * 3, [3.0] * 3
    e1[axe], e2[axe] = pas, pas * 2.7
    return (bruit(P, e1, g) - 0.5) * 0.6 + (bruit(P, e2, g + 1) - 0.5) * 0.4


def mat_douce(Tl, bas, haut, z0, z1, ao=0.55, ombre=(120, 104, 96), rugo=0.32, relief=0.10):
    """surface satinée claire : dégradé vertical discret, occlusion chaude, arêtes plus claires"""
    C = mix(c01(bas)[None, :], c01(haut)[None, :], sstep(z0, z1, Tl.P[:, 2]))
    C = C * (1.0 + relief * (np.clip(reflets(Tl.NL), 0, 1) - 0.42))[:, None]
    C = mix(C, c01((255, 253, 248))[None, :], usure_claire(Tl) * 0.45)
    k = (1 - ao * (1 - np.clip(Tl.AO, 0, 1))) * (1 - 0.25 * (1 - np.clip(Tl.AOC, 0, 1)))
    Tl.C[:] = mix(c01(ombre)[None, :], C, k)
    Tl.R[:] = rugo


def joint(Tl, d, masque, demi=0.014, couleur=(74, 74, 80), force=0.9):
    m = lisse_bande(d, demi, 0.012) * masque
    Tl.poser(couleur, m * force)
    Tl.H[:] -= 0.010 * m


def dist_poly(x, y, poly):
    """distance (studs) de chaque pixel au contour fermé"""
    d = np.full(len(x), 1e9, np.float32)
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        L = ex * ex + ey * ey
        if L < 1e-12:
            continue
        t = np.clip(((x - ax) * ex + (y - ay) * ey) / L, 0, 1)
        np.minimum(d, np.hypot(x - ax - t * ex, y - ay - t * ey), out=d)
    return d


def s_pierre(Tl):
    mat_douce(Tl, (196, 194, 194), (218, 215, 212), 0.0, SH, ao=0.6, ombre=(96, 90, 92), rugo=0.26, relief=0.08)
    P = Tl.P
    for ech, g, c, s in ((0.115, 21, (244, 240, 234), 0.86), (0.10, 22, (150, 148, 156), 0.885), (0.13, 23, (206, 178, 136), 0.90)):
        Tl.poser(c, sstep(s, s + 0.03, bruit(P, ech, g)) * 0.75)
    dessus = Tl.N[:, 2] > 0.9
    d = dist_poly(P[:, 0], P[:, 1], contour_estrade())
    Tl.poser((206, 172, 116), lisse_bande(d - 0.17, 0.020, 0.012) * dessus)


def s_ivoire(Tl):
    P, N = Tl.P, Tl.N
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    mat_douce(Tl, (232, 226, 217), (244, 240, 233), SH, 5.0)
    for i, (cx, cy, r, zt, za) in SOCLES.items():                                          # joints creux des socles, comme les socles des caisses
        rr = np.hypot(x - cx, y - cy)
        a = np.degrees(np.arctan2(x - cx, -(y - cy)))
        d = np.abs((a / 60) % 1 - 0.5) * 60 * math.pi / 180 * r
        joint(Tl, d, (np.abs(rr - r) < 0.03) & (np.abs(N[:, 2]) < 0.4), demi=0.020, couleur=(44, 46, 56))
    # dos et flancs : panneaux et bandeau champagne
    dos = (N[:, 1] > 0.9) & (y > YB - 0.01)
    joint(Tl, np.abs(np.abs(x) - XM), dos & (z < 5.90))
    flanc = (np.abs(x) > MX - 0.01) & (np.abs(N[:, 0]) > 0.9)
    Tl.poser((205, 172, 118), lisse_bande(z - 5.95, 0.050, 0.012) * (dos | flanc))
    # la lumière du ruban remonte un peu sur l'ivoire du portique
    face = (N[:, 1] < -0.9) & (np.abs(y - YP) < 0.01)
    d = dist_poly(x, z, contour_baie(0.05))
    Tl.poser((255, 240, 214), np.exp(-np.maximum(d - 0.04, 0) / 0.10) * 0.55 * face)
    tab = (y > YP + 0.01) & (y < YW - 0.001) & (np.abs(x) < BX + 0.01) & (z < BZ + 0.01) & (z > SH + 0.01)      # tableaux de la baie
    tab = tab & ((np.abs(np.abs(x) - BX) < 0.32) | (z > BZ - 0.02))
    Tl.poser((255, 238, 210), np.exp(-(y - YP) / 0.35) * 0.45 * tab)


def s_graphite(Tl):
    f_metal(Tl, R_GRAPHITE, 0.8, ao=0.6, ombre=(8, 8, 12), rugo=0.42, metal=0.10, arete=0.8, strie=(bruit(Tl.P, 0.06, 5) - 0.5) * 0.03)
    P = Tl.P
    plat = (Tl.N[:, 1] < -0.5) & ((np.abs(P[:, 1] - (YP - 0.034)) < 0.01) | (Tl.N[:, 2] > 0.3) & (P[:, 2] < 1.7))
    Tl.poser((30, 33, 42), plat * 1.0)                                                      # même ton que les plans d'écriture
    Tl.R[plat], Tl.M[plat] = 0.5, 0.0


def s_champagne(Tl):
    f_metal(Tl, R_CHAMP, 1.0, ao=0.55, ombre=(70, 46, 28), rugo=0.26, metal=0.28, plus=0.13, strie=brosse(Tl.P, 2, 0.028) * 0.05)


def s_medaille(Tl):
    """petit barillet à six chambres"""
    s_champagne(Tl)
    P = Tl.P
    x, z = P[:, 0] - np.sign(P[:, 0]) * 4.62, P[:, 2] - (TZ - 0.03)
    r, a = np.hypot(x, z), np.arctan2(x, z)
    k = np.round(a / (math.pi / 3)) * (math.pi / 3)
    d = np.hypot(x - 0.145 * np.sin(k), z - 0.145 * np.cos(k))
    Tl.poser((36, 34, 40), 1 - sstep(0.040, 0.056, d))
    Tl.poser((36, 34, 40), 1 - sstep(0.022, 0.036, r))
    Tl.H[:] -= 0.02 * (1 - sstep(0.036, 0.062, d))


def _hash(k, g):
    q = np.sin(k * 12.9898 + g * 78.233) * 43758.5453
    return (q - np.floor(q)).astype(np.float32)


def s_bois(Tl):
    P = Tl.P
    k = np.floor((P[:, 0] + BX) / (2 * BX / 41))
    ton = (_hash(k, 3) - 0.5)
    Q = P + np.stack([k * 3.7, k * 0, k * 1.9], -1).astype(np.float32)
    v = bruit(Q, (0.030, 9, 0.9), 31) * 0.6 + bruit(Q, (0.075, 9, 1.7), 32) * 0.4
    C = rampe(np.clip(0.5 + (v - 0.5) * 0.9 + ton * 0.30, 0, 1), [(0, (150, 106, 68)), (0.5, (198, 154, 108)), (1, (226, 188, 142))])
    C = C * (1 + 0.16 * usure_claire(Tl))[:, None]
    Tl.C[:] = mix(c01((58, 36, 24))[None, :], C, 1 - 0.75 * (1 - np.clip(Tl.AO, 0, 1)))
    Tl.R[:] = 0.46
    Tl.H[:] = (v - 0.5) * 0.004


def s_niche(Tl):
    Tl.C[:] = mix(c01((9, 9, 13))[None, :], c01((30, 33, 42))[None, :], 1 - 0.55 * (1 - np.clip(Tl.AO, 0, 1)))
    Tl.R[:] = 0.5


def s_fond(Tl):
    """graphite satiné, éclairé par la gorge, le ruban et un halo doux derrière chaque arme (les armes sombres s'y détachent)"""
    P = Tl.P
    x, z = P[:, 0], P[:, 2]
    C = np.broadcast_to(c01((33, 37, 47))[None, :], Tl.C.shape).copy()
    C *= (1 + 0.05 * (bruit(P, (0.5, 9, 3.0), 41) - 0.5))[:, None]
    for i, (cx, cy, r, zt, za) in SOCLES.items():
        travee = (x > -XM) & (x < XM) if i == 1 else (x < -XM) if i == 2 else (x > XM)
        g = np.exp(-(((x - cx) / 1.45) ** 2 + ((z - za + 0.10) / 1.55) ** 2))
        C = mix(C, c01((124, 131, 150))[None, :], g * 0.56 * travee)
    bas = np.exp(-np.maximum(z - ZG, 0) / 0.50)
    C = mix(C, c01((236, 196, 146))[None, :], bas * 0.58)
    d = dist_poly(x, z, [(-BX, ZL - 3)] + contour_baie()[1:-1] + [(BX, ZL - 3)])
    C = mix(C, c01((230, 196, 152))[None, :], np.exp(-d / 0.28) * 0.26)
    # filet en creux, ton sur ton, à l'intérieur de chaque travée
    xa = np.abs(x)
    bord = np.where(xa < XM, XM - xa, np.minimum(xa - XM, BX - xa))
    dd = np.minimum(np.minimum(bord, BZ - z), z - ZG)
    m = lisse_bande(dd - 0.27, 0.020, 0.014)
    Tl.C[:] = C
    Tl.poser((150, 130, 100), m * 0.60)
    Tl.H[:] -= 0.008 * m
    Tl.C[:] = mix(c01((10, 10, 14))[None, :], Tl.C, 1 - 0.35 * (1 - np.clip(Tl.AO, 0, 1)))
    Tl.R[:] = 0.46
    Tl.M[:] = 0.05


def s_givre(Tl):
    """plateau blanc givré, barillet à six chambres en filet champagne (le motif du sol du lobby)"""
    mat_douce(Tl, (238, 240, 244), (246, 247, 249), 1.5, 2.2, ao=0.35, ombre=(150, 140, 136), rugo=0.24, relief=0.02)
    P = Tl.P
    for i, (cx, cy, r, zt, za) in SOCLES.items():
        x, y = P[:, 0] - cx, P[:, 1] - cy
        q = np.hypot(x, y)
        ici = q < r
        R = r - 0.30
        a = np.arctan2(x, -y)
        k = np.round(a / (math.pi / 3)) * (math.pi / 3)
        rm = (0.36 + R) / 2
        d = np.hypot(x - rm * np.sin(k), y + rm * np.cos(k))
        rc = (R - 0.36) / 2 * 0.62
        Tl.poser((226, 232, 241), (1 - sstep(rc - 0.01, rc + 0.01, d)) * ici * 0.9)
        Tl.poser((206, 172, 116), lisse_bande(d - rc, 0.026, 0.014) * ici)


def s_ecran(Tl):
    Tl.C[:] = c01((30, 33, 42))[None, :]
    Tl.R[:] = 0.5


SPECS = {"Pierre": s_pierre, "Ivoire": s_ivoire, "Graphite": s_graphite, "Champagne": s_champagne, "Bois": s_bois, "Niche": s_niche,
         "Fond": s_fond, "Givre": s_givre, "Medaille": s_medaille, "Ecran": s_ecran}


def poids_uv(objet, zone, f):
    c = f.calc_center_median()
    if zone == "Ecran":
        return 0.06
    if f.normal.z < -0.7 and not (zone == "Ivoire" and c.z > BZ - 0.1):
        return 0.25                                                                         # dessous, jamais vus
    if zone == "Bois" and abs(f.normal.x) > 0.9:
        return 0.40                                                                         # chants des lattes
    k = {"Bois": 0.85, "Niche": 0.2, "Champagne": 0.62, "Graphite": 0.4, "Pierre": 0.80, "Fond": 1.0, "Givre": 1.30, "Medaille": 2.2}.get(zone, 0.85)
    if zone == "Ivoire":
        if f.normal.y > 0.7:
            return 0.42                                                                     # le dos, jamais vu de près
        if (abs(c.x) > MX - 0.9 or c.z > BZ + 0.3) and c.y > YP + 0.01:
            return 0.50
        if c.z < 2.2 and abs(c.x) < BX - 0.1:
            return 1.05                                                                     # les socles
    if zone == "Graphite" and c.z < SH:
        return 0.3
    return k


# ===================================================================================================  RENDUS
def poser_neons(objs, force=1.7):
    for n, o in objs.items():
        if n == "Neon_Led":
            un_seul_materiau(o, mat_neon("Studio_" + n, LED_CHAUD, force))
        elif n.startswith("Neon_Socle_"):
            un_seul_materiau(o, mat_neon("Studio_" + n, RARETES[int(n[-1])], 1.35))


def mat_simple(nom, c, rugo=0.5, emi=0.0):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(c)
    b.inputs["Roughness"].default_value = rugo
    if emi:
        b.inputs["Emission Color"].default_value = lin(c)
        b.inputs["Emission Strength"].default_value = emi
    return m


def bloc(coll, nom, x0, x1, y0, y1, z0, z1, m, biseau=0.0):
    bm = bm_boite(x0, x1, y0, y1, z0, z1)
    if biseau:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=biseau, segments=2, profile=0.5, affect="EDGES")
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    o = bpy.data.objects.new("Studio_" + nom, me)
    coll.objects.link(o)
    return o


def decor(coll, joueur):
    """morceau de lobby pour juger : sol en pierre claire, mur ivoire, panneaux de classement sombres, un joueur de 5 studs"""
    sol = mat_simple("Studio_SolM", (214, 206, 202), 0.22)
    nt = sol.node_tree
    if not any(n.type == "TEX_NOISE" for n in nt.nodes):
        geo, no, rp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeValToRGB")
        no.inputs["Scale"].default_value = 3.2
        nt.links.new(geo.outputs["Position"], no.inputs["Vector"])
        nt.links.new(no.outputs[0], rp.inputs["Fac"])
        rp.color_ramp.elements[0].position, rp.color_ramp.elements[1].position = 0.66, 0.70
        rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = lin((214, 206, 202)), lin((172, 164, 166))
        nt.links.new(rp.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
    bloc(coll, "Sol", -70, 70, -70, 16.0, -0.5, 0, sol)
    iv, gr, ch = mat_simple("Studio_Iv", (236, 230, 222)), mat_simple("Studio_Gr", (40, 44, 54)), mat_simple("Studio_Ch", (205, 175, 125), 0.3)
    bloc(coll, "Mur", -70, 70, 15.5, 16.5, 0, 24, iv)
    bloc(coll, "Plinthe", -70, 70, 15.35, 15.6, 0, 0.8, gr)
    bloc(coll, "Bandeau", -70, 70, 15.38, 15.6, 14.6, 14.9, ch)
    for x in (-15, -5, 5):
        bloc(coll, "Classement", x - 4.5, x + 4.5, 15.2, 15.6, 1.5, 13.7, gr)
        bloc(coll, "ClassementCadre", x - 4.65, x + 4.65, 15.3, 15.6, 1.35, 13.85, ch)
    if joueur:
        x, y = joueur
        r, p, g = mat_simple("Studio_Rouge", (224, 52, 60)), mat_simple("Studio_Peau", (244, 204, 160)), mat_simple("Studio_Noir", (42, 44, 54))
        bloc(coll, "Torse", x - 1, x + 1, y - .5, y + .5, 2, 4, r, .06)
        bloc(coll, "Tete", x - .6, x + .6, y - .6, y + .6, 4.02, 5.2, p, .12)
        for s in (-1, 1):
            bloc(coll, "Bras", x + s * 1.5 - .48, x + s * 1.5 + .48, y - .5, y + .5, 2, 4, p, .06)
            bloc(coll, "Jambe", x + s * .5 - .48, x + s * .5 + .48, y - .5, y + .5, 0, 2, g, .06)


BLE = os.path.normpath(os.path.join(ICI, "..", ".."))
# armes des rendus seulement : les vrais bundles déjà livrés, et le Sheriff LAST TRAIN en attendant BLACKTHORN
ARMES = {
    1: (("skins_v2/andromeda/sheriff", "Sheriff_Andromeda.fbx", "Andromeda"), ("skins_v2/andromeda/couteau", "Knife_Andromeda.fbx", "Andromeda")),
    2: (("skins_v2/switchback/sheriff", "Sheriff_Switchback.fbx", "Switchback"), ("skins_v2/switchback/couteau", "Knife_Switchback.fbx", "Switchback")),
    3: (("bundles/lasttrain/sheriff", "Sheriff_LastTrain.fbx", "LastTrain"), ("skins_v2/switchback/couteau", "Knife_Switchback.fbx", "Switchback")),
}
LONG_S, LONG_C = 3.5, 2.8


def _arme(coll, dossier, fbx, ident, longueur, centre, couteau, lacet):
    d = os.path.join(BLE, *dossier.split("/"))
    if not os.path.exists(os.path.join(d, fbx)):
        print("   (pas d'arme", fbx, ")")
        return
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(d, fbx))
    neufs = [o for o in bpy.data.objects if o not in avant]
    mail = [o for o in neufs if o.type == "MESH" and not o.name.startswith("Marqueur")]
    bpy.context.view_layer.update()
    pts = np.array([list(o.matrix_world @ v.co) for o in mail for v in o.data.vertices])
    if couteau:                                                                             # axes principaux : long -> X, mince -> Y
        q = pts - pts.mean(0)
        w, e = np.linalg.eigh(q.T @ q)
        L, m, h = Vector(e[:, 2]), Vector(e[:, 0]), None
        h = m.cross(L) * -1
        R = Matrix((L, m, h)).to_4x4()
        if R.determinant() < 0:
            R = Matrix((L, -m, h)).to_4x4()
    else:
        R = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    Mr = np.array(R.to_3x3())
    q = pts @ Mr.T
    mn, mx = q.min(0), q.max(0)
    k = longueur / (mx[0] - mn[0])
    M = Matrix.Translation(centre) @ Matrix.Rotation(math.radians(lacet), 4, "Z") @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-Vector(((mn + mx) / 2).tolist())) @ R
    mat = mat_cuit(d, ident)
    for o in neufs:
        if o not in mail:
            bpy.data.objects.remove(o, do_unlink=True)
            continue
        o.parent = None
        o.matrix_world = M @ o.matrix_world
        nn = o.name.split(".")[0]
        o.name = "Arme_" + o.name
        un_seul_materiau(o, mat_neon("Studio_NArme_" + ident, (150, 120, 255), 1.2) if nn.startswith(("Neon", "Galaxie", "Planete")) else mat)
        if o.name not in coll.objects:
            coll.objects.link(o)
    print("   arme", ident, "hauteur", round((mx[2] - mn[2]) * k, 2), "épaisseur", round((mx[1] - mn[1]) * k, 2))


def armes(coll):
    for i, ((a, b, c), (e, f, g)) in ARMES.items():
        x, y, r, zt, za = SOCLES[i]
        lac = {1: 0, 2: 8, 3: -8}[i]
        _arme(coll, a, b, c, LONG_S, (x, y, za + 0.38), False, lac)
        _arme(coll, e, f, g, LONG_C, (x, y, za - 1.12), True, lac)


def textes(coll):
    """faux textes d'essai (le jeu met les vrais) : seulement pour juger la place"""
    def t(txt, M, h, c, nom):
        cu = bpy.data.curves.new("Studio_T", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = txt, h, "CENTER", "CENTER"
        cu.offset, cu.space_character = 0.008, 1.12
        o = bpy.data.objects.new("Studio_T", cu)
        coll.objects.link(o)
        o.matrix_world = M @ Matrix.Rotation(math.pi / 2, 4, "X")
        cu.materials.append(mat_simple("Studio_T_" + nom, c, 0.5, 0.9))
    t("BUNDLES", Matrix.Translation((0, YP - 0.05, TZ - 0.02)), 0.78, (255, 240, 214), "titre")
    for i, (n, ra, p) in {1: ("ANDROMEDA", "MYTHIC", "249"), 2: ("SWITCHBACK", "LEGENDARY", "149"), 3: ("BLACKTHORN", "EPIC", "79")}.items():
        c, R = repere_plaque(i)
        for txt, z, h, co in ((n, 0.19, 0.27, (255, 255, 255)), (ra, -0.03, 0.15, RARETES[i]), ("R$ " + p, -0.22, 0.20, (255, 236, 190))):
            t(txt, Matrix.Translation(c) @ R @ Matrix.Translation((0, -0.018, z)), h, co, "%d%s" % (i, ra if co == RARETES[i] else h))


def camera_jeu(sc, coll, pos, vise, vfov=70.0, res=(1920, 1080)):
    cd = bpy.data.cameras.new("Studio_Cam")
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 24
    cd.lens = 12 / math.tan(math.radians(vfov / 2))
    cd.clip_end = 600
    o = bpy.data.objects.new("Studio_Cam", cd)
    coll.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = res


VUES = {
    "face": dict(pos=(0, -19, 6.0), vise=(0, 0, 3.75), vfov=34, res=(1600, 1100)),
    "trois_quarts": dict(pos=(-11.5, -14.5, 7.6), vise=(-0.1, 0, 3.5), vfov=36, res=(1600, 1100)),
    "droite": dict(pos=(12.5, -13.5, 6.4), vise=(0, 0, 3.5), vfov=36, res=(1600, 1100)),
    "dessus": dict(pos=(0, -11.5, 15.0), vise=(0, -0.2, 2.2), vfov=40, res=(1600, 1100)),
    "loin": dict(pos=(-6, -36, 8.5), vise=(0, 0, 5.2), vfov=70, res=(1920, 1080)),
    "joueur": dict(pos=(-2.6, -15.5, 8.2), vise=(-0.3, 0, 4.0), vfov=70, res=(1920, 1080)),
    "dos": dict(pos=(10, 14.5, 7.4), vise=(0, 0, 3.6), vfov=36, res=(1600, 1100)),
    "detail": dict(pos=(-2.9, -8.2, 4.6), vise=(-0.7, -0.4, 2.2), vfov=34, res=(1600, 1000)),
    "nu": dict(pos=(-5.5, -17.5, 6.6), vise=(0, 0, 3.7), vfov=36, res=(1600, 1100)),
}


def rendus(sc, coll, objs):
    liste = OPT.get("--rendus", ",".join(VUES)).split(",")
    dos = ESSAIS if RAPIDE else os.path.join(ICI, "rendus")
    ech, k = (32, 0.6) if RAPIDE else (128, 1.0)
    sc.world.node_tree.nodes.clear()
    monde(sc, (206, 214, 236), force=0.75)
    armes(coll)
    bras = [o for o in coll.objects if o.name.startswith("Arme_")]
    for nom in liste:
        if nom not in VUES:
            continue
        v = dict(VUES[nom])
        nettoyer_studio(coll)
        poser_neons(objs)
        decor(coll, {"detail": None, "nu": None, "dos": (8.2, -1.0), "dessus": None, "joueur": (-2.2, -7.5)}.get(nom, (-8.4, -1.6)))
        if nom != "nu":
            textes(coll)
        for o in bras:
            o.hide_render = nom == "nu"
        s = 1 if nom != "dos" else -1
        lampe(coll, "Studio_Cle", (-9, -14 * s, 17), (0, 0, 3), 2300, 6, (1.0, 0.95, 0.88))
        lampe(coll, "Studio_App", (12, -12 * s, 10), (0, 0, 3), 900, 8, (0.92, 0.95, 1.0))
        lampe(coll, "Studio_Dessus", (0, 6, 20), (0, 0, 4), 900, 6, (1.0, 0.97, 0.92))
        v["res"] = tuple(int(q * k) for q in v["res"])
        camera_jeu(sc, coll, **v)
        regler_rendu(sc, ech)
        rendre(sc, os.path.join(dos, nom + ".png"))
    nettoyer_studio(coll)
    for o in bras:
        bpy.data.objects.remove(o, do_unlink=True)
    if "loin" in liste:                                      # loupe : ce que voit le joueur de loin, agrandi 3 fois
        a = lire_png(os.path.join(dos, "loin.png"))
        h, w = a.shape[:2]
        c = a[int(h * .30):int(h * .72), int(w * .34):int(w * .66), :3]
        sauver_png(os.path.join(dos, "loin_loupe.png"), np.repeat(np.repeat(c, 3, 0), 3, 1), True)


# ===================================================================================================  CONTRÔLES + FICHE
def vr(p):
    """repère de travail -> Roblox (demi-tour compris)"""
    return [round(-p[0], 4) + 0.0, round(p[2], 4) + 0.0, round(p[1], 4) + 0.0]


def collisions():
    """[(zone, centre, taille, lacet en degrés autour de la verticale)] dans le repère de travail"""
    yc = YAV + R_AV

    def yarc(x):
        return yc - math.sqrt(R_AV ** 2 - x * x)
    r = []
    y0 = YAR
    for x in (SX - 0.10, 4.70, 2.90):                                                       # l'estrade en arc : trois boîtes en escalier
        y1 = yarc(x) + (0.25 if x > 6 else 0.06)
        r.append(("Estrade", (0, (y0 + y1) / 2, SH / 2), (2 * x, y0 - y1, SH), 0))
        y0 = y1
    r.append(("Portique", (0, (YP + YB) / 2, (SH + ZT) / 2), (2 * MX, YB - YP, ZT - SH), 0))
    for i, (x, y, rr, zt, za) in SOCLES.items():
        c = 2 * rr * 0.80
        for a in (0, 45):
            r.append(("Socle_%d" % i, (x, y, (SH + BZ) / 2), (c * 1.08, c * 1.08, BZ - SH), a))
        L, H, z0 = PLAQUES[i]
        yb = y - rr - 0.10 - H * math.sin(TILT)
        yh = y - rr * 0.80
        r.append(("Plaque_%d" % i, (x, (yb + yh) / 2, (SH + z0 + H * 0.85) / 2), (L, yh - yb, z0 + H * 0.85 - SH), 0))
    return r


def trous(objs):
    """rayons tirés de tous les côtés : la première face touchée doit regarder l'oeil (sinon Roblox ne la dessine pas = trou)"""
    tout = bvh(list(objs.values()))
    rng = np.random.default_rng(3)
    mauvais, total = {}, 0
    for az in range(0, 360, 15):
        for el in (4, 20, 45, 75):
            d = direction(az, el)
            u = d.cross(Vector((0, 0, 1))).normalized()
            w = u.cross(d)
            for a, b in rng.uniform(-1, 1, (500, 2)):
                o = Vector((0, 0, 3.6)) + d * 30 + u * (a * 7) + w * (b * 5)
                p, n, idx, dist = tout.ray_cast(o, -d)
                if p is None:
                    continue
                total += 1
                if n.dot(d) < -1e-4 and sum(1 for e in (u, -u, w, -w) if (lambda q: q[0] is not None and q[1].dot(d) < -1e-4)(tout.ray_cast(o + e * 0.003, -d))) >= 2:
                    c = tuple(round(q, 1) for q in p)
                    mauvais[c] = mauvais.get(c, 0) + 1
    return {"rayons": total, "faces_a_l_envers": sum(mauvais.values()), "ou": sorted(mauvais.items(), key=lambda q: -q[1])[:12]}


def etirement(tex):
    """rapport entre les deux sens de la texture sur chaque face (1 = aucun étirement), pondéré par l'aire"""
    r, a = [], []
    for o in tex:
        me = o.data
        uv = me.uv_layers.active.data
        for p in me.polygons:
            if p.area < 1e-4:
                continue
            i0 = p.loop_indices[0]
            q = [me.vertices[me.loops[i].vertex_index].co for i in p.loop_indices]
            t = [uv[i].uv for i in p.loop_indices]
            n = p.normal
            e1 = (q[1] - q[0]).normalized()
            e2 = n.cross(e1)
            k = max(range(2, len(q)), key=lambda j: abs((q[j] - q[0]).dot(e2)))
            A = np.array([[(q[1] - q[0]).dot(e1), (q[k] - q[0]).dot(e1)], [(q[1] - q[0]).dot(e2), (q[k] - q[0]).dot(e2)]])
            B = np.array([[t[1].x - t[0].x, t[k].x - t[0].x], [t[1].y - t[0].y, t[k].y - t[0].y]])
            if abs(np.linalg.det(A)) < 1e-9:
                continue
            s = np.linalg.svd(B @ np.linalg.inv(A), compute_uv=False)
            r.append(s[0] / max(s[1], 1e-9))
            a.append(p.area)
    r, a = np.array(r), np.array(a)
    o = np.argsort(r)
    c = np.cumsum(a[o]) / a.sum()
    return {"median": round(float(r[o][np.searchsorted(c, 0.5)]), 3), "p95": round(float(r[o][np.searchsorted(c, 0.95)]), 3), "max": round(float(r.max()), 3),
            "part_au_dessus_de_1_5": round(float(a[r > 1.5].sum() / a.sum()), 4)}


def uv_ecrans(objs):
    """les plans d'écriture sont unis : toutes leurs faces lisent le coeur de la face avant, loin des bords de l'îlot"""
    for n in ("Panneau_Titre", "Plaque_1", "Plaque_2", "Plaque_3"):
        me = objs[n].data
        uv = me.uv_layers.active.data
        nn = Vector((0, -1, 0)) if n == "Panneau_Titre" else repere_plaque(int(n[-1]))[1] @ Vector((0, -1, 0))
        av = max(me.polygons, key=lambda p: p.normal.dot(nn))
        c = sum((uv[i].uv for i in av.loop_indices), Vector((0, 0))) / len(av.loop_indices)
        for p in me.polygons:
            for i in p.loop_indices:
                uv[i].uv = c + (uv[i].uv - c) * 0.2 if p.index == av.index else c


def controles(objs):
    r = {}
    mn, mx, _ = boite(list(objs.values()))
    r["boite_travail"] = [[round(v, 3) for v in mn], [round(v, 3) for v in mx]]
    fixe = bvh([objs[IDENT], objs["Panneau_Titre"]] + [o for n, o in objs.items() if n.startswith(("Neon", "Plaque"))])
    libre = {}
    for i, (x, y, rr, zt, za) in SOCLES.items():
        # le plus grand cylindre vertical libre autour de l'arme (hauteur : 1,25 au-dessus et au-dessous du repère)
        m = 9.0
        for z in np.arange(za - 1.25, za + 1.26, 0.1):
            for a in range(0, 360, 5):
                h = fixe.ray_cast(Vector((x, y, z)), Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)))
                if h[0] is not None:
                    m = min(m, h[3])
        libre[i] = round(m, 3)
    r["rayon_libre_autour_de_l_arme"] = libre
    r["trous"] = trous(objs)
    for n in ("Panneau_Titre", "Plaque_1", "Plaque_2", "Plaque_3"):
        c, R = (Vector((0, YP - 0.040, TZ)), Matrix.Identity(4)) if n == "Panneau_Titre" else repere_plaque(int(n[-1]))
        nn = R @ Vector((0, -1, 0))
        av = [p for p in objs[n].data.polygons if p.normal.dot(nn) > 0.999]
        r[n] = {"faces_avant": len(av), "aire": round(sum(p.area for p in av), 4)}
    return r


def ecrire_fiche(objs, ctl, tex_s, fbx, uv):
    pieces = {}
    for n, o in objs.items():
        mn, mx, _ = boite([o])
        c, t = (mn + mx) / 2, mx - mn
        pieces[n] = {"triangles": triangles(o), "centre_roblox": vr(c), "taille_roblox": [round(t.x, 4), round(t.z, 4), round(t.y, 4)],
                     "matiere": "Neon (sans texture)" if n.startswith("Neon_") else "SurfaceAppearance (planche Stand_Bundles)", "id_mesh": None}
    ecrans = {}
    c = Vector((0, YP - 0.040, TZ))
    ecrans["Panneau_Titre"] = {"centre": vr(c), "normale": [0, 0, -1], "haut": [0, 1, 0], "taille": [TL, TH], "inclinaison_deg": 0,
                               "cframe_local": "CFrame.new(%g, %g, %g)" % tuple(vr(c)),
                               "surface_gui": "Face = Enum.NormalId.Front, directement sur la pièce : elle est droite, sa boîte tombe juste"}
    for i in (1, 2, 3):
        c, R = repere_plaque(i)
        c = c + (R @ Vector((0, -0.012, 0)))
        w, h = taille_plaque(i)
        nn, hh = R @ Vector((0, -1, 0)), R @ Vector((0, 0, 1))
        ecrans["Plaque_%d" % i] = {
            "centre": vr(c), "normale": vr(nn), "haut": vr(hh), "taille": [round(w, 3), round(h, 3)], "inclinaison_deg": round(math.degrees(TILT), 1),
            "cframe_local": "CFrame.new(%g, %g, %g) * CFrame.Angles(math.rad(%g), 0, 0)" % (*vr(c), round(math.degrees(TILT), 2)),
            "surface_gui": "ATTENTION : la pièce est penchée, la boîte de son MeshPart est plus grosse qu'elle. Poser une Part invisible de taille (%g, %g, 0.02), "
                           "CFrame = pivot du stand * cframe_local * CFrame.new(0, 0, 0.005), et y mettre la SurfaceGui (Face = Front)" % (round(w, 3), round(h, 3))}
    f = {
        "id": IDENT, "version": "v1 (2027-01-02)", "fbx": "Stand_Bundles.fbx", "blend": "Stand_Bundles.blend",
        "textures": {k: "%s_%s.png" % (IDENT, k) for k in ("Couleur", "Metal", "Normale", "Rugosite")},
        "identifiants": {"modele": None, "Couleur": None, "Metal": None, "Normale": None, "Rugosite": None, "note": "à remplir après l'envoi"},
        "repere": "1 unité = 1 stud ; origine = centre de l'emprise, au sol ; coordonnées Roblox locales (x, y, z) ; l'AVANT du stand regarde -Z (LookVector), "
                  "donc la gauche du joueur qui regarde le stand est le côté +X",
        "pose_conseillee": {"position": [-15, 0, 29], "regarde": [0, 0, 0], "cframe": "CFrame.lookAt(Vector3.new(-15, sol, 29), Vector3.new(0, sol, 0))",
                            "note": "sans demi-tour, contrairement au stand des amis (qui, lui, regarde +Z)"},
        "taille_studs": {"largeur_x": round(ctl["boite_travail"][1][0] - ctl["boite_travail"][0][0], 3), "profondeur_z": round(ctl["boite_travail"][1][1] - ctl["boite_travail"][0][1], 3),
                         "hauteur_y": round(ctl["boite_travail"][1][2], 3)},
        "triangles_total": sum(p["triangles"] for p in pieces.values()), "texel_px_par_stud": round(1 / tex_s, 1),
        "pieces": pieces, "ecrans": ecrans, "couleur_fond_ecrans": [30, 33, 42],
        "marqueurs": {n: vr(p) for n, p in MARQUEURS.items()},
        "socles": {str(i): {"place": {1: "milieu", 2: "à gauche vu de face", 3: "à droite vu de face"}[i], "centre_dessus": vr((x, y, zt + 0.055)), "rayon": r,
                            "marqueur_arme": "Marqueur_Arme_%d" % i, "neon": "Neon_Socle_%d" % i, "plaque": "Plaque_%d" % i,
                            "rayon_libre": ctl["rayon_libre_autour_de_l_arme"][i],
                            "conseil": "Sheriff de 3,5 studs centré 0,38 au-dessus du repère, couteau de 2,8 centré 1,12 au-dessous ; tour complet sans toucher le stand ni l'arme voisine jusqu'à %.1f studs de long" % min(2 * ctl["rayon_libre_autour_de_l_arme"][i], 3.9)}
                   for i, (x, y, r, zt, za) in SOCLES.items()},
        "neons": {"Neon_Led": list(LED_CHAUD), "Neon_Socle_1": "couleur de la rareté", "Neon_Socle_2": "couleur de la rareté", "Neon_Socle_3": "couleur de la rareté"},
        "collisions": [{"t": "box", "zone": z, "c": vr(c), "s": [round(s[0], 3), round(s[2], 3), round(s[1], 3)], "r": [0, a, 0]} for z, c, s, a in collisions()],
        "collisions_note": "toutes les pièces du modèle en CanCollide = false ; ces boîtes invisibles suffisent. CanQuery = false sur les boîtes : le clic et le contour au survol doivent toucher le modèle. "
                           "Les boîtes Socle_i montent exprès jusqu'au linteau : personne ne grimpe au milieu des armes.",
        "controles": dict(ctl, uv=uv, fbx_reimporte=fbx),
    }
    with open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(f, h, ensure_ascii=False, indent=1)
    print("   fiche :", f["taille_studs"], f["triangles_total"], "triangles")


def principal():
    t0 = time.time()
    sc, coll = nouvelle_scene(IDENT)
    objs = construire(coll)
    n = {k: triangles(o) for k, o in objs.items()}
    print("   triangles :", n, "TOTAL", sum(n.values()))
    if "--compte" in ARGS:
        for k, v in sorted(O.COMPTES.items(), key=lambda q: -q[1])[:30]:
            print("     ", v, k)
        print("   contrôles :", controles(objs))
        return
    tex = [o for k, o in objs.items() if not k.startswith("Neon_")]
    dossier = ICI if not RAPIDE else ESSAIS
    os.makedirs(dossier, exist_ok=True)
    uv_atlas(tex, poids_uv)
    s = taille_texel(tex)
    tex_s = s * O.RES / O.RES_FINALE
    uv = etirement(tex)
    print("   texel livré : %.4f stud/px (%.0f px/stud)" % (tex_s, 1 / tex_s), "étirement", uv)
    if "--sans-cuisson" not in ARGS:
        D = cuire_donnees(sc, tex, [], dist_ao=0.9)
        ecrire_textures(dossier, IDENT, *peindre(D, SPECS, s))
        del D
    uv_ecrans(objs)
    ctl = controles(objs)
    print("   contrôles :", ctl)
    m = mat_cuit(dossier, IDENT)
    for k, o in objs.items():
        if not k.startswith("Neon_"):
            un_seul_materiau(o, m)
    poser_neons(objs)
    if not RAPIDE:
        tout = dict(objs)
        for k, p in MARQUEURS.items():
            tout[k] = poser_marqueur(coll, k, p)
        demi = Matrix.Rotation(math.pi, 4, "Z")
        for o in tout.values():
            o.data.transform(demi)
        chemin = os.path.join(ICI, "Stand_Bundles.fbx")
        exporter_fbx(sc, tout, chemin)
        fbx = verifier_fbx(chemin, tout)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, "Stand_Bundles.blend"), compress=True, copy=True, relative_remap=True)
        for o in tout.values():
            o.data.transform(demi)
        ecrire_fiche(objs, ctl, tex_s, fbx, uv)
        for k in MARQUEURS:
            bpy.data.objects.remove(tout[k], do_unlink=True)
    rendus(sc, coll, objs)
    print("   %s fini en %.0f s" % (IDENT, time.time() - t0))


if __name__ == "__main__":
    principal()
