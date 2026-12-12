# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- LOBBY v4 -- la caisse STARTER v4 (STARTER CRATE). 2026-12-12 (nuit).
Contrat : docs/lobby_v4/CONTRAT_CAISSES_V4.md (+ docs/lobby_v3/CONTRAT_CAISSES_V3.md, docs/lobby_v2/REGLES_BLENDER.md).

MÊME MODÈLE que la v3 (blender/lobby/caisses_v3/Starter/caisse_Starter_v3.py) : même silhouette, même gabarit,
mêmes pièces nommées, même charnière, mêmes marqueurs. Planches vertes laquées, cadre en bois miel, coins d'acier
bombés, cerclage de 2 feuillards, poignées, cadenas, médaillon trèfle qui tourne. Toujours la caisse la MOINS riche
(pas d'or, pas de gemme). Ce que la v4 pousse (beauté pure, finition, éclat, vie) :
  - géométrie plus propre et moins chère : faces toujours cachées des planches supprimées (bouts sous les montants,
    chants sous les ceintures), planches plus rondes (3 segments de biseau), lunette du médaillon TOURNÉE (profil
    bombé à épaulements, « bijou »), rivets lissés (dômes ronds), 2 rivets de plus sur le dessus des feuillards ;
  - VIE : une petite MÉDAILLE PORTE-BONHEUR (trèfle sur émail ivoire, anneau d'acier) pend à chaque poignée et se
    balance doucement en attente (Anim_Breloque_G / _D, oscillation, en décalé) ; le trèfle du dessus tourne
    toujours (Anim_Trefle_C), l'anse du cadenas s'ouvre toujours à l'ouverture (Anim_Anse) ;
  - matières repeintes : laque « bonbon » (ombre propre en bas de chaque planche, lèvre de lumière renvoyée,
    bande de vernis nette, filet brillant sous l'arête, reflets de fenêtre en diagonale), clous peints en relief au
    bout des planches, bois miel à veines « flamme », acier chrome cartoon (horizon net, reflets en diagonale,
    éclat peint sur chaque rivet), trèfle poinçonné sur les 4 coins du dessus, émail guilloché (rayons) avec reflet
    en croissant, trèfle bombé (relief + vernis), cadenas à panneau embouti, dessous du couvercle à rayons doux ;
  - éclat : un 6e point d'étincelle (coin avant droit du dessus).

DIRECT (Blender du user, scène CV4_Starter, étapes courtes) :
    p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\lobby\\caisses_v4\\Starter\\caisse_Starter_v4.py"
    G = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)
    G["construire"]("CV4_Starter", etapes=["corps"])   # puis couvercle, ferrures, serrure, medaillon, trefle,
                                                       # breloques, neons
    G["charger_final"]("CV4_Starter")                  # remplace par la version finale texturée (après le headless)
HEADLESS (construction, UV, cuisson, textures, FBX, fiche, rendus, icône, comparaison v3/v4) :
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier> -- [--rapide]
        [--rendus=vitrine,sombre,ouverte,gros_plan,lobby,icone,comparaison] [--sans-rendu]

Unités : 1 unité Blender = 1 stud. Avant = -Y, haut = +Z ; Roblox (x, y, z) = Blender (x, z, -y).
"""
import bpy
import bmesh
import math
import os
import sys
import json
import time
import zlib
import struct
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

ID = "Starter"
NOM_JEU = "STARTER CRATE"
SCENE = "CV4_Starter"
PRE = "CV4_Starter_"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v4\Starter"
V3_DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v3\Starter"
V3_FBX = os.path.join(V3_DOSSIER, "Caisse_Starter.fbx")
BLEND_DIRECT = r"C:\Users\User\AppData\Local\Temp\claude\s\793978202489\scratchpad\starter_v4_direct.blend"
RES = 1024
NOMS_TEX = ("Corps", "Couvercle", "Serrure", "Anim_Trefle_C", "Anim_Anse", "Anim_Breloque_G", "Anim_Breloque_D")
ECH = 12.0                       # cartes de position cuites : [-6, 6] studs -> [0, 1]
ACCENT = (80, 195, 110)          # vert UNCOMMON (vitrine)
RARE = (70, 140, 255)            # couleur de rareté pour le rendu « ouverte »
ENCRE = (30, 22, 34)
SIGNATURE = (72, 214, 104)       # couleur des effets de la caisse (vert trèfle)
SECONDAIRE = (255, 204, 110)     # miel doré du cadre

# ----------------------------------------------------------------------------------------------- GABARIT (= v2 = v3)
X, Y = 2.08, 1.565               # faces extérieures des montants d'angle
XF, YF = 2.03, 1.515             # faces des ceintures (bandes en bois miel)
XP, YP = 1.99, 1.475             # faces des planches vertes
XC, YC = 1.94, 1.425             # coque (fond des rainures)
XI, YI = 1.76, 1.245             # cavité
POTEAU = 0.40                    # côté des montants d'angle
CAPE = 0.045                     # débord des coins d'acier
HC, JEU, HT = 2.0, 0.08, 3.30    # haut du corps, jeu, haut du couvercle
HL = HC + JEU                    # bas du couvercle (2,08)
AXE_Y, AXE_Z, AXE_X = 1.64, 2.04, 1.25
CHARNIERE_A = (AXE_X, AXE_Y, AXE_Z)
CHARNIERE_B = (-AXE_X, AXE_Y, AXE_Z)
PITON_Y, PITON_Z = -1.73, 1.86   # anneau du moraillon où passe l'anse du cadenas
FEUILLARD_X = AXE_X
ZK = 1.29                        # hauteur du trou de serrure (face avant du cadenas)

# médaillon trèfle (v3) : sur le dessus du couvercle, au centre
MED_R, MED_RI = 0.68, 0.55       # lunette d'acier (extérieur, intérieur)
MED_Z0, MED_Z1 = 3.225, 3.355    # bas (dans les planches), haut de la lunette
DISQUE_Z = 3.30                  # dessus du fond d'émail
TREFLE_Z1 = 3.37                 # dessus des feuilles
CAB_Z, CAB_R, CAB_H = 3.375, 0.078, 0.065   # cabochon (dôme lumineux au cœur du trèfle)
ANGLES_FEUILLES = (45, 135, 225, 315)
LUNETTE_N = 36                   # segments de la lunette tournée (v4)

# poignées latérales (= v3) et médailles porte-bonheur qui y pendent (v4, Anim_Breloque_G / _D)
POIGNEE_Z, POIGNEE_L, POIGNEE_D, POIGNEE_RC, POIGNEE_R = 1.22, 0.46, 0.15, 0.1, 0.075
POIGNEE_X = XP + 0.03 + POIGNEE_D                      # axe de la barre de prise (2,17)
# anneau d'acier en « stade » passé autour de la barre : demi-cercle du haut CONCENTRIQUE à la barre (il ne la
# traverse jamais en se balançant), côtés droits, demi-cercle du bas qui passe dans le trou de la médaille.
# Il dépasse la barre de 2 épaisseurs de fil seulement (largeur de la caisse +1,5 %).
ANNEAU_T = 0.016                                        # rayon du fil
ANNEAU_RC = POIGNEE_R + 0.003 + ANNEAU_T                # rayon de la ligne médiane des demi-cercles (0,094)
ANNEAU_DROIT = 0.09                                     # longueur des côtés droits
ANNEAU_ZB = POIGNEE_Z - ANNEAU_DROIT                    # centre du demi-cercle du bas
TROU_Z = ANNEAU_ZB - ANNEAU_RC                          # point bas de l'anneau = trou de la médaille (1,036)
MEDAILLE_R, MEDAILLE_E = 0.17, 0.045                    # rayon, épaisseur de la médaille
MEDAILLE_Z = TROU_Z - (MEDAILLE_R - 0.055)              # centre de la médaille (0,92)
BRELOQUE_ANGLE, BRELOQUE_DUREE = 8, 2.6                 # balancement en attente (degrés, secondes)

# marqueurs d'effets (Blender)
ECLATS = [("Marqueur_Eclat_1_C", (-(X + CAPE) + 0.07, -(Y + CAPE) + 0.07, HT + 0.035)),   # coin d'acier haut avant gauche
          ("Marqueur_Eclat_2_C", (-0.435, -0.435, MED_Z1 + 0.03)),                         # rivet de la lunette
          ("Marqueur_Eclat_3_C", (0.0, PITON_Y, PITON_Z + 0.15)),                        # anneau du moraillon
          ("Marqueur_Eclat_4", (-(X + CAPE) + 0.05, -(Y + CAPE) + 0.05, 0.335)),         # coin d'acier bas avant gauche
          ("Marqueur_Eclat_5_C", (FEUILLARD_X, -(YF + 0.045), HT + 0.03)),               # feuillard, arête avant du dessus
          ("Marqueur_Eclat_6_C", ((X + CAPE) - 0.07, -(Y + CAPE) + 0.07, HT + 0.035))]     # coin d'acier haut avant droit (v4)
LUEUR = (0.0, -2.3, 2.3)
JAILLISSEMENT = (0.0, 0.0, 0.27)

# zones (ordre fixe -> identifiants de cuisson stables ; on n'ajoute qu'à la fin)
ZONES = ["Vert", "Vert_Fond", "Miel", "Miel_V", "Acier", "Rivet", "Cadenas", "Interieur", "Dessous", "Dessous_C",
         "Vert_B", "Trou", "Email", "Trefle", "Medaille", "Anneau"]
APERCU = {   # couleurs de prévisualisation (sRGB) + rugosité + métal (direct, avant cuisson)
    "Vert": ((46, 186, 74), 0.26, 0.0), "Vert_B": ((54, 196, 82), 0.26, 0.0), "Vert_Fond": ((18, 88, 54), 0.6, 0.0),
    "Miel": ((248, 176, 76), 0.42, 0.0), "Miel_V": ((242, 166, 68), 0.42, 0.0),
    "Acier": ((182, 196, 218), 0.22, 0.25), "Rivet": ((214, 224, 238), 0.2, 0.25),
    "Cadenas": ((190, 204, 224), 0.2, 0.25), "Interieur": ((176, 108, 52), 0.6, 0.0),
    "Dessous": ((120, 74, 36), 0.8, 0.0), "Dessous_C": ((206, 136, 64), 0.5, 0.0), "Trou": ((34, 30, 46), 0.8, 0.0),
    "Email": ((24, 140, 82), 0.15, 0.0), "Trefle": ((120, 226, 70), 0.25, 0.0),
    "Medaille": ((250, 244, 222), 0.15, 0.0), "Anneau": ((200, 212, 232), 0.2, 0.25),
}

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS


# =====================================================================================================  OUTILS
def lin(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def c01(c):
    return np.array(c[:3], np.float32) / 255.0


def rect(x, y):
    return [(-x, -y), (x, -y), (x, y), (-x, y)]


def cercle(r, n, a0=0.0):
    return [(r * math.cos(a0 + 2 * math.pi * i / n), r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def inset(profil, t):
    n = len(profil)
    res = []
    for i in range(n):
        p0, p1, p2 = Vector(profil[i - 1]), Vector(profil[i]), Vector(profil[(i + 1) % n])
        d1, d2 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n1, n2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
        a, b = p1 + n1 * t, p1 + n2 * t
        den = d1.x * d2.y - d1.y * d2.x
        if abs(den) < 1e-9:
            res.append(a)
        else:
            s = ((b.x - a.x) * d2.y - (b.y - a.y) * d2.x) / den
            res.append(a + d1 * s)
    return [(v.x, v.y) for v in res]


def coeur(n_arc=11, c=0.5, rho=0.58, h=1.25):
    """cœur de trèfle bien lisible : deux lobes ronds (cercles de rayon rho centrés en (+-c, 0)), échancrure
    profonde au milieu, pointe en (0, -h). Renvoie le contour (sens horaire) en unités brutes."""
    yn = math.sqrt(rho * rho - c * c)
    tn = math.atan2(yn, -c)                                   # échancrure, vue du centre du lobe droit
    D = math.hypot(c, h)
    tT = math.atan2(-h, -c)
    a = math.acos(rho / D)
    cands = [tT + a, tT - a]
    pts_c = [(c + rho * math.cos(t), rho * math.sin(t)) for t in cands]
    tP = cands[0] if pts_c[0][0] > pts_c[1][0] else cands[1]
    while tP > tn:
        tP -= 2 * math.pi
    droite = [(c + rho * math.cos(t), rho * math.sin(t)) for t in np.linspace(tn, tP, n_arc + 1)[1:]]
    gauche = [(-x, y) for x, y in reversed(droite)]
    return [(0.0, yn)] + droite + [(0.0, -h)] + gauche


def feuilles_trefle(L=0.46, d0=0.03, sx=0.9, angles=ANGLES_FEUILLES, ech=1.0, centre=(0.0, 0.0), n_arc=11):
    """4 feuilles en cœur, pointe vers le centre, lobes vers l'extérieur (longueur L depuis d0)"""
    h, haut = 1.25, 0.58
    k = L / (h + haut)
    polys = []
    for a in angles:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        poly = []
        for x, y in coeur(n_arc):
            lx, ly = x * k * sx, (y + h) * k + d0
            poly.append((centre[0] + (ly * ca - lx * sa) * ech, centre[1] + (ly * sa + lx * ca) * ech))
        polys.append(poly)
    return polys


# ------------------------------------------------------------------------------------------- géométrie (bmesh)
def bm_boite(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    return bm


def bm_prisme(profil, z0, z1):
    bm = bmesh.new()
    bas = [bm.verts.new((p[0], p[1], z0)) for p in profil]
    haut = [bm.verts.new((p[0], p[1], z1)) for p in profil]
    n = len(profil)
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(haut)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_anneau(ext, intr, z0, z1):
    bm = bmesh.new()
    n = len(ext)
    eb = [bm.verts.new((p[0], p[1], z0)) for p in ext]
    eh = [bm.verts.new((p[0], p[1], z1)) for p in ext]
    ib = [bm.verts.new((p[0], p[1], z0)) for p in intr]
    ih = [bm.verts.new((p[0], p[1], z1)) for p in intr]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((eb[i], eb[j], eh[j], eh[i]))
        bm.faces.new((ih[i], ih[j], ib[j], ib[i]))
        bm.faces.new((eh[i], eh[j], ih[j], ih[i]))
        bm.faces.new((ib[i], ib[j], eb[j], eb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_coque(profil, z0, z1, t):
    """murs extérieurs + fond + rebord plat vers l'intérieur (l'intérieur : bm_cuve)"""
    inner = inset(profil, t)
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    vi = [bm.verts.new((x, y, z1)) for x, y in inner]
    bm.faces.new(list(reversed(vb)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[i], vb[j], vh[j], vh[i]))
        bm.faces.new((vh[i], vh[j], vi[j], vi[i]))
    return bm


def bm_cuve(profil, z0, z1):
    """murs intérieurs, normales vers l'intérieur (sans fond : le fond est Neon_Interieur)"""
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[j], vb[i], vh[i], vh[j]))
    return bm


def bm_plaque_y(profil_xz, y0, y1):
    """plaque plate : profil (x, z) fermé (sens trigo vu de -Y) extrudé de y0 à y1"""
    bm = bmesh.new()
    av = [bm.verts.new((x, y0, z)) for x, z in profil_xz]
    ar = [bm.verts.new((x, y1, z)) for x, z in profil_xz]
    n = len(profil_xz)
    bm.faces.new(av)
    bm.faces.new(list(reversed(ar)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((av[i], ar[i], ar[j], av[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.connect_verts_concave(bm, faces=bm.faces)
    return bm


def bm_u_x(ext, intr, x0, x1):
    """volume entre deux polylignes ouvertes (y, z) de même longueur, extrudé le long de X (feuillard en U)"""
    bm = bmesh.new()
    n = len(ext)
    e0 = [bm.verts.new((x0, p[0], p[1])) for p in ext]
    e1 = [bm.verts.new((x1, p[0], p[1])) for p in ext]
    i0 = [bm.verts.new((x0, p[0], p[1])) for p in intr]
    i1 = [bm.verts.new((x1, p[0], p[1])) for p in intr]
    for k in range(n - 1):
        bm.faces.new((e0[k], e0[k + 1], e1[k + 1], e1[k]))
        bm.faces.new((i1[k], i1[k + 1], i0[k + 1], i0[k]))
        bm.faces.new((e0[k], i0[k], i0[k + 1], e0[k + 1]))
        bm.faces.new((e1[k + 1], i1[k + 1], i1[k], e1[k]))
    bm.faces.new((e0[0], e1[0], i1[0], i0[0]))
    bm.faces.new((e0[-1], i0[-1], i1[-1], e1[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_cyl(c, axe, r, L, n=12):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=r, depth=L)
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axe).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot, verts=bm.verts)
    return bm


def bm_rivet(c, axe, r=0.07, h=0.045, n=10):
    """rivet bombé (dôme bas), posé sur la surface ; sans fond (enfoncé dans la pièce)"""
    a = Vector(axe).normalized()
    t1 = a.orthogonal().normalized()
    t2 = a.cross(t1)
    C = Vector(c)
    bm = bmesh.new()
    anneaux = []
    for rr, hh in ((r, -0.015), (r * 0.86, h * 0.55)):
        anneaux.append([bm.verts.new(C + a * hh + (t1 * math.cos(2 * math.pi * i / n) +
                                                   t2 * math.sin(2 * math.pi * i / n)) * rr) for i in range(n)])
    som = bm.verts.new(C + a * h)
    a0, a1 = anneaux
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a0[i], a0[j], a1[j], a1[i]))
        bm.faces.new((a1[i], a1[j], som))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_dome(c, r, h, n=14, anneaux=3):
    """dôme (cabochon) posé à plat : base de rayon r à c, sommet à c.z + h ; sans fond"""
    C = Vector(c)
    bm = bmesh.new()
    rings = []
    for k in range(anneaux):
        t = k / anneaux * (math.pi / 2)
        rr, zz = r * math.cos(t), h * math.sin(t)
        rings.append([bm.verts.new(C + Vector((rr * math.cos(2 * math.pi * i / n), rr * math.sin(2 * math.pi * i / n),
                                                  zz))) for i in range(n)])
    som = bm.verts.new(C + Vector((0, 0, h)))
    for k in range(anneaux - 1):
        a, b = rings[k], rings[k + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for i in range(n):
        bm.faces.new((rings[-1][i], rings[-1][(i + 1) % n], som))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_tube(pts, r, n=8, ferme=False, normale0=None):
    """tube de section ronde le long de pts (transport parallèle du repère)"""
    pts = [Vector(p) for p in pts]
    m = len(pts)
    tang = []
    for i in range(m):
        if ferme:
            t = pts[(i + 1) % m] - pts[i - 1]
        else:
            t = pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]
        tang.append(t.normalized())
    nr = Vector(normale0) if normale0 is not None else tang[0].orthogonal()
    nr = (nr - tang[0] * nr.dot(tang[0])).normalized()
    bm = bmesh.new()
    anneaux = []
    for i in range(m):
        nr = (nr - tang[i] * nr.dot(tang[i])).normalized()
        b = tang[i].cross(nr)
        anneaux.append([bm.verts.new(pts[i] + (nr * math.cos(2 * math.pi * k / n) +
                                               b * math.sin(2 * math.pi * k / n)) * r) for k in range(n)])
    for i in range(m if ferme else m - 1):
        a, c = anneaux[i], anneaux[(i + 1) % m]
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]))
    if not ferme:
        bm.faces.new(list(reversed(anneaux[0])))
        bm.faces.new(anneaux[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# =====================================================================================================  SCÈNE / ATELIER
def scene_a_moi(nom_scene):
    sc = bpy.data.scenes.get(nom_scene)
    if sc is None:
        sc = bpy.data.scenes.new(nom_scene)
    coll = bpy.data.collections.get(nom_scene)
    if coll is None:
        coll = bpy.data.collections.new(nom_scene)
    if sc.collection.children.get(coll.name) is None:
        sc.collection.children.link(coll)
    sc.unit_settings.scale_length = 1.0
    return sc, coll


def nettoyer(nom_scene):
    """supprime SEULEMENT ce qui porte le préfixe CV4_Starter_ (objets de ma collection compris)"""
    coll = bpy.data.collections.get(nom_scene)
    if coll is not None:
        for o in list(coll.objects):
            if o.name.startswith(PRE):
                bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.name.startswith(PRE):
            bpy.data.objects.remove(o, do_unlink=True)
    for coll_data in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.images,
                      bpy.data.worlds):
        for x in list(coll_data):
            if x.name.startswith(PRE) and x.users == 0:
                coll_data.remove(x)


class Atelier:
    def __init__(self, sc, coll, appliquer):
        self.sc, self.coll, self.appliquer = sc, coll, appliquer
        self.parts = {}
        self.k = 0

    def mat_zone(self, z):
        nom = PRE + "Z_" + z
        m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
        col, rugo, met = APERCU[z]
        b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is not None:
            b.inputs["Base Color"].default_value = lin(col)
            b.inputs["Roughness"].default_value = rugo
            b.inputs["Metallic"].default_value = met
        m.diffuse_color = lin(col)
        m.roughness = rugo
        return m

    def mat_neon(self, nom, couleur=ACCENT, force=4.0):
        n = PRE + nom
        m = bpy.data.materials.get(n)
        if m is None:
            m = bpy.data.materials.new(n)
            b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            c = lin(couleur)
            b.inputs["Base Color"].default_value = c
            b.inputs["Emission Color"].default_value = c
            b.inputs["Emission Strength"].default_value = force
            b.inputs["Roughness"].default_value = 0.3
            m.diffuse_color = c
        return m

    def ajouter(self, piece, bm, zone, biseau=0.0, seg=2, angle=35, zones_faces=None, lisse=True, cacher=None):
        if cacher:                                   # faces toujours cachées : ni triangles ni place dans l'atlas
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if cacher(f)], context="FACES_ONLY")
        zs = [zone]
        if zones_faces:
            for f in bm.faces:
                z = zones_faces(f)
                if z and z not in zs:
                    zs.append(z)
                f.material_index = zs.index(z) if z else 0
        for f in bm.faces:
            f.smooth = lisse
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(angle)
        self.k += 1
        nom = "%s%s_%03d" % (PRE, piece, self.k)
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        for z in zs:
            me.materials.append(self.mat_neon(z) if z.startswith("Neon_") else self.mat_zone(z))
        o = bpy.data.objects.new(nom, me)
        o["piece"] = piece
        self.coll.objects.link(o)
        if biseau > 0:
            b = o.modifiers.new("Biseau", "BEVEL")
            b.width = biseau
            b.segments = seg
            b.limit_method = "ANGLE"
            b.angle_limit = math.radians(angle)
            b.use_clamp_overlap = True
            b.harden_normals = False
        if lisse:
            w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
            w.keep_sharp = True
            w.mode = "FACE_AREA"
        if self.appliquer and o.modifiers:
            dg = bpy.context.evaluated_depsgraph_get()
            me2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
            vieux = o.data
            o.modifiers.clear()
            o.data = me2
            bpy.data.meshes.remove(vieux)
            o.data.name = nom
        self.parts.setdefault(piece, []).append(o)
        return o

    def marqueur(self, nom, pos):
        bm = bm_boite(-0.05, 0.05, -0.05, 0.05, -0.05, 0.05)
        n = PRE + nom
        me = bpy.data.meshes.new(n)
        bm.transform(Matrix.Translation(Vector(pos)))
        bm.to_mesh(me)
        bm.free()
        m = bpy.data.materials.get(PRE + "Marqueur") or bpy.data.materials.new(PRE + "Marqueur")
        me.materials.append(m)
        o = bpy.data.objects.new(n, me)
        o["piece"] = nom
        o.hide_render = True
        o.display_type = "WIRE"
        self.coll.objects.link(o)
        self.parts.setdefault(nom, []).append(o)
        return o


def dessous(zone_bas="Dessous", zmax=0.05):
    return lambda f: zone_bas if (f.normal.z < -0.9 and f.calc_center_median().z < zmax) else None


def interieur_anneau(f):
    """face verticale d'un anneau qui regarde vers le centre de la caisse (noyée dans la coque)"""
    c = f.calc_center_median()
    return abs(f.normal.z) < 0.1 and (f.normal.x * c.x + f.normal.y * c.y) < 0


def dessous_couvercle(f):
    return "Dessous_C" if (f.normal.z < -0.9 and f.calc_center_median().z < HL + 0.02) else None


# =====================================================================================================  LA CAISSE
def planches_face(A, piece, axe, signe, zs, demi, ext, epais=0.08, chanfrein=0.045, depart=0):
    """planches horizontales sur la face axe=+-x ou +-y : zs = [(z0, z1)...], demi = demi-longueur,
    ext = position de la face extérieure (valeur absolue) ; teintes alternées Vert / Vert_B.
    v4 : on supprime les faces TOUJOURS cachées (dos, bouts noyés dans les montants d'angle, chant du bas de la
    1re planche et chant du haut de la dernière, noyés dans les ceintures) -> les triangles économisés paient les
    détails ; les arêtes visibles passent à 3 segments (planches plus rondes, reflet plus doux)."""
    n = len(zs)
    for k, (z0, z1) in enumerate(zs):
        zone = "Vert" if (k + depart) % 2 == 0 else "Vert_B"

        def cache(f, k=k):
            if k == 0 and f.normal.z < -0.9:
                return True
            if k == n - 1 and f.normal.z > 0.9:
                return True
            if axe == "y":
                return f.normal.y * signe < -0.9 or abs(f.normal.x) > 0.9
            return f.normal.x * signe < -0.9 or abs(f.normal.y) > 0.9
        if axe == "y":
            y0, y1 = sorted((signe * (ext - epais), signe * ext))
            A.ajouter(piece, bm_boite(-demi, demi, y0, y1, z0, z1), zone, chanfrein, 3, cacher=cache)
        else:
            x0, x1 = sorted((signe * (ext - epais), signe * ext))
            A.ajouter(piece, bm_boite(x0, x1, -demi, demi, z0, z1), zone, chanfrein, 3, cacher=cache)


def decoupe(z_bas, z_haut, n, jeu=0.036, deb=0.07):
    """n planches entre z_bas et z_haut séparées par un jeu ; la 1re et la dernière s'enfoncent sous les ceintures"""
    p = (z_haut - z_bas) / n
    res = []
    for k in range(n):
        a = z_bas + k * p + (jeu / 2 if k > 0 else -deb)
        b = z_bas + (k + 1) * p - (jeu / 2 if k < n - 1 else -deb)
        res.append((a, b))
    return res


def _visibles(bornes, lo, hi):
    return [(max(a, lo), min(b, hi)) for a, b in bornes]


def planches_dessus():
    yb = YF - 0.40
    p = 2 * yb / 3
    res = []
    for k in range(3):
        y0 = -yb + k * p + (0.018 if k > 0 else -0.08)
        y1 = -yb + (k + 1) * p - (0.018 if k < 2 else -0.08)
        res.append((y0, y1))
    return res


# bandes visibles des planches (pour la peinture : reflet verni sous l'arête du haut de chaque planche)
PLANCHES_COTE = _visibles(decoupe(0.34, 1.68, 3), 0.34, 1.68) + _visibles(decoupe(HL + 0.30, 2.99, 2), HL + 0.30, 2.99)
PLANCHES_DESSUS = _visibles(planches_dessus(), -(YF - 0.40), YF - 0.40)


def poteaux(A, piece, z0, z1):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (X - POTEAU), sx * X))
            y0, y1 = sorted((sy * (Y - POTEAU), sy * Y))
            A.ajouter(piece, bm_boite(x0, x1, y0, y1, z0, z1), "Miel_V", 0.085, 2,
                      zones_faces=dessous() if piece == "Corps" else dessous_couvercle,
                      cacher=lambda f, sx=sx, sy=sy: f.normal.x * sx < -0.9 or f.normal.y * sy < -0.9)


def coins_acier(A, piece, z0, z1, rivet_z):
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (X - POTEAU - 0.06), sx * (X + CAPE)))
            y0, y1 = sorted((sy * (Y - POTEAU - 0.06), sy * (Y + CAPE)))
            A.ajouter(piece, bm_boite(x0, x1, y0, y1, z0, z1), "Acier", 0.1, 2,
                      zones_faces=dessous() if piece == "Corps" else None)
            cx = sx * (X - POTEAU / 2 + 0.01)
            cy = sy * (Y - POTEAU / 2 + 0.01)
            A.ajouter(piece, bm_rivet((cx, sy * (Y + CAPE), rivet_z), (0, sy, 0)), "Rivet", 0, angle=89)
            A.ajouter(piece, bm_rivet((sx * (X + CAPE), cy, rivet_z), (sx, 0, 0)), "Rivet", 0, angle=89)


def etape_corps(A):
    # coque (fond des rainures, vert sombre) + murs intérieurs
    A.ajouter("Corps", bm_coque(rect(XC, YC), 0.0, 1.70, XC - XI), "Vert_Fond", 0.0, lisse=False,
              zones_faces=dessous())
    A.ajouter("Corps", bm_cuve(rect(XI, YI), 0.26, 1.72), "Interieur", 0.0, lisse=False)
    # planches vertes : 3 par face
    zs = decoupe(0.34, 1.68, 3)
    for s in (-1, 1):
        planches_face(A, "Corps", "y", s, zs, X - 0.2, YP)
        planches_face(A, "Corps", "x", s, zs, Y - 0.2, XP)
    # ceintures en bois miel (bas et haut ; le haut forme le rebord de la cavité)
    A.ajouter("Corps", bm_anneau(rect(XF, YF), rect(XC - 0.06, YC - 0.06), 0.0, 0.34), "Miel", 0.07, 2,
              zones_faces=dessous(), cacher=interieur_anneau)
    A.ajouter("Corps", bm_anneau(rect(XF, YF), rect(XI, YI), 1.68, HC - 0.015), "Miel", 0.07, 2)
    poteaux(A, "Corps", 0.0, HC - 0.005)


def etape_couvercle(A):
    # âme pleine (dessous peint en planches) + ceinture basse + planches + cadre du dessus + planches du dessus
    A.ajouter("Couvercle", bm_boite(-XC, XC, -YC, YC, HL, 3.22), "Vert_Fond", 0.0, lisse=False,
              zones_faces=dessous_couvercle)
    A.ajouter("Couvercle", bm_anneau(rect(XF, YF), rect(XC - 0.06, YC - 0.06), HL, HL + 0.30), "Miel", 0.07, 2,
              zones_faces=dessous_couvercle, cacher=interieur_anneau)
    zs = decoupe(HL + 0.30, 2.99, 2)
    for s in (-1, 1):
        planches_face(A, "Couvercle", "y", s, zs, X - 0.2, YP, depart=1)
        planches_face(A, "Couvercle", "x", s, zs, Y - 0.2, XP, depart=1)
    A.ajouter("Couvercle", bm_anneau(rect(XF, YF), rect(XF - 0.40, YF - 0.40), 2.99, HT - 0.015), "Miel", 0.07, 2)
    for k, (y0, y1) in enumerate(planches_dessus()):
        # faces cachées : dessous, bouts (noyés dans le cadre), chant avant de la 1re / arrière de la dernière
        A.ajouter("Couvercle", bm_boite(-(XF - 0.32), XF - 0.32, y0, y1, 3.17, HT - 0.045),
                  "Vert" if k % 2 == 0 else "Vert_B", 0.045, 3,
                  cacher=lambda f, k=k: f.normal.z < -0.9 or abs(f.normal.x) > 0.9 or
                  (k == 0 and f.normal.y < -0.9) or (k == 2 and f.normal.y > 0.9))
    poteaux(A, "Couvercle", HL, HT - 0.005)


def etape_ferrures(A):
    # coins d'acier bombés (8) + rivets
    coins_acier(A, "Corps", 0.0, 0.34, 0.17)
    coins_acier(A, "Couvercle", 2.99, HT + 0.035, 3.15)
    # cerclage : 2 feuillards d'acier qui ceinturent la caisse (alignés sur les charnières)
    for sx in (-1, 1):
        x0, x1 = sx * FEUILLARD_X - 0.15, sx * FEUILLARD_X + 0.15
        for sy in (-1, 1):
            y0, y1 = sorted((sy * (YP - 0.03), sy * (YF + 0.045)))
            A.ajouter("Corps", bm_boite(x0, x1, y0, y1, 0.03, HC - 0.03), "Acier", 0.035, 2,
                      cacher=lambda f, sy=sy: f.normal.y * sy < -0.9)
        for z in (0.17, 1.83):
            A.ajouter("Corps", bm_rivet((sx * FEUILLARD_X, -(YF + 0.045), z), (0, -1, 0)), "Rivet", 0, angle=89)
        ye, yi = YF + 0.045, YP - 0.03
        ext = [(-ye, HL + 0.02), (-ye, HT + 0.045), (ye, HT + 0.045), (ye, HL + 0.02)]
        intr = [(-yi, HL + 0.02), (-yi, HT - 0.05), (yi, HT - 0.05), (yi, HL + 0.02)]
        A.ajouter("Couvercle", bm_u_x(ext, intr, x0, x1), "Acier", 0.035, 2)
        A.ajouter("Couvercle", bm_rivet((sx * FEUILLARD_X, -(YF + 0.045), HL + 0.15), (0, -1, 0)), "Rivet", 0, angle=89)
        for yr in (-0.75, 0.75):                    # v4 : un rivet de plus sur le dessus (vers l'arrière)
            A.ajouter("Couvercle", bm_rivet((sx * FEUILLARD_X, yr, HT + 0.045), (0, 0, 1)), "Rivet", 0, angle=89)
    # poignées latérales : plaques + anse en U horizontale
    zh, L, d, rc = POIGNEE_Z, POIGNEE_L, POIGNEE_D, POIGNEE_RC
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * (XP - 0.01), sx * (XP + 0.055)))
            A.ajouter("Corps", bm_boite(x0, x1, sy * L - 0.13, sy * L + 0.13, zh - 0.17, zh + 0.17), "Acier", 0.035, 1)
        x0p = XP + 0.03
        pts = [(-0.04, -L), (d - rc, -L)]
        pts += [(d - rc + rc * math.cos(a), -L + rc + rc * math.sin(a)) for a in np.linspace(-math.pi / 2, 0, 4)[1:]]
        pts += [(d - rc + rc * math.cos(a), L - rc + rc * math.sin(a)) for a in np.linspace(0, math.pi / 2, 4)[:-1]]
        pts += [(d - rc, L), (-0.04, L)]
        P3 = [(sx * (x0p + a), b, zh) for a, b in pts]
        A.ajouter("Corps", bm_tube(P3, POIGNEE_R, 8, normale0=(0, 0, 1)), "Acier", 0.0)
    # charnières (à l'arrière, sur l'axe) : nœud sur le corps, plaques sur le corps et le couvercle
    for sx in (-1, 1):
        cx = sx * AXE_X
        A.ajouter("Corps", bm_cyl((cx, AXE_Y, AXE_Z), (1, 0, 0), 0.105, 0.5, 12), "Acier", 0.02, 1)
        A.ajouter("Corps", bm_boite(cx - 0.21, cx + 0.21, YF - 0.01, YF + 0.06, 1.72, 1.98), "Acier", 0.03, 1)
        A.ajouter("Couvercle", bm_boite(cx - 0.21, cx + 0.21, YF - 0.01, YF + 0.06, 2.12, 2.36), "Acier", 0.03, 1)
    # moraillon (couvercle) : plaque qui descend devant la ceinture du corps + piton (anneau) pour le cadenas
    lang = [(-0.21, HL + 0.30)] + [(0.21 * math.cos(a), 1.91 + 0.21 * math.sin(a))
                                   for a in np.linspace(math.pi, 2 * math.pi, 9)] + [(0.21, HL + 0.30)]
    A.ajouter("Couvercle", bm_plaque_y(lang, -(YF + 0.075), -(YF + 0.007)), "Acier", 0.045, 2)
    A.ajouter("Couvercle", bm_rivet((0, -(YF + 0.07), 2.25), (0, -1, 0), 0.065), "Rivet", 0, angle=89)
    eye = [(0, PITON_Y + 0.12 * math.cos(a), PITON_Z + 0.12 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]
    A.ajouter("Couvercle", bm_tube(eye, 0.036, 8, ferme=True, normale0=(1, 0, 0)), "Acier", 0.0)


def profil_trou(k=1.18):
    """trou de serrure (rond + fente évasée), centré sur (0, ZK), échelle k"""
    zk = ZK
    trou = [(0.055 * math.cos(a), zk + 0.035 + 0.055 * math.sin(a)) for a in np.linspace(-math.pi * 0.28, math.pi * 1.28, 12)]
    trou += [(-0.032, zk - 0.095), (0.032, zk - 0.095)]
    trou = [trou[-1]] + trou[:-1]
    return [(x * k, zk + (z - zk) * k) for x, z in trou]


def etape_serrure(A):
    # gros cadenas trapu (point focal de la face avant)
    A.ajouter("Serrure", bm_boite(-0.40, 0.40, -1.93, -1.62, 0.98, 1.62), "Cadenas", 0.13, 4)
    # écusson d'émail vert (bord d'acier peint) + trou de serrure LUMINEUX (Neon_Serrure, suit la Serrure)
    A.ajouter("Serrure", bm_cyl((0, -1.93, ZK), (0, 1, 0), 0.172, 0.05, 24), "Email", 0.012, 1)
    # v4 : 4 petits rivets aux coins de la face avant du cadenas (autour de l'écusson)
    for rx in (-0.215, 0.215):
        for rz in (1.30 - 0.145, 1.30 + 0.145):
            A.ajouter("Serrure", bm_rivet((rx, -1.93, rz), (0, -1, 0), 0.03, 0.022, 8), "Rivet", 0, angle=89)
    A.ajouter("Neon_Serrure", bm_plaque_y(profil_trou()[::-1], -1.966, -1.946), "Neon_Serrure", 0.0, lisse=False)
    # anse (Anim_Anse, suit la Serrure) : jambe gauche dans le cadenas (axe de pivot), jambe droite posée dessus ;
    # à l'ouverture elle pivote autour de sa jambe gauche (le cadenas « s'ouvre » en s'envolant)
    r, zc = 0.24, PITON_Z - 0.24
    pts = [(-r, PITON_Y, zc - 0.1), (-r, PITON_Y, zc)] + \
          [(r * math.cos(a), PITON_Y, zc + r * math.sin(a)) for a in np.linspace(math.pi, 0, 13)[1:-1]] + \
          [(r, PITON_Y, zc + 0.004)]
    A.ajouter("Anim_Anse", bm_tube(pts, 0.06, 12, normale0=(0, 1, 0)), "Acier", 0.0)


def bm_tour(profil, n, a0=0.0):
    """surface de révolution autour de Z (origine) d'un profil OUVERT [(r, z)...] parcouru de l'extérieur-bas vers
    l'intérieur-bas : normales vers l'extérieur / le haut / l'axe (mur intérieur)"""
    bm = bmesh.new()
    anneaux = []
    for r, z in profil:
        anneaux.append([bm.verts.new((r * math.cos(a0 + 2 * math.pi * j / n), r * math.sin(a0 + 2 * math.pi * j / n), z))
                        for j in range(n)])
    for k in range(len(profil) - 1):
        a, b = anneaux[k], anneaux[k + 1]
        for j in range(n):
            i = (j + 1) % n
            bm.faces.new((a[j], a[i], b[i], b[j]))
    return bm


# lunette TOURNÉE (v4) : mur extérieur, épaulement arrondi, couronne bombée (assise des rivets), épaulement intérieur
PROFIL_LUNETTE = [(MED_R, 3.24), (MED_R, 3.29), (0.664, 3.334), (0.632, 3.356), (0.598, 3.354), (0.566, 3.334),
                  (MED_RI + 0.002, 3.305), (MED_RI + 0.002, 3.288)]


def etape_medaillon(A):
    # lunette d'acier rivetée (tournée, bombée) + fond d'émail ivoire (sur le Couvercle)
    A.ajouter("Couvercle", bm_tour(PROFIL_LUNETTE, LUNETTE_N), "Acier", 0.0, angle=50)
    A.ajouter("Couvercle", bm_prisme(cercle(MED_RI + 0.012, LUNETTE_N), MED_Z0, DISQUE_Z), "Email", 0.0, lisse=False,
              cacher=lambda f: f.normal.z < 0.9)
    rm = 0.615
    for a in ANGLES_FEUILLES:
        t = math.radians(a)
        A.ajouter("Couvercle", bm_rivet((rm * math.cos(t), rm * math.sin(t), 3.349), (0, 0, 1), 0.042, 0.03, 10),
                  "Rivet", 0, angle=89)


def etape_trefle(A):
    # trèfle à 4 feuilles (Anim_Trefle_C : tourne en attente, suit le couvercle)
    for poly in feuilles_trefle():
        A.ajouter("Anim_Trefle_C", bm_prisme(poly, DISQUE_Z - 0.012, TREFLE_Z1), "Trefle", 0.02, 2,
                  cacher=lambda f: f.normal.z < -0.9)
    tige = [(rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)), DISQUE_Z + 0.014)
            for rr, a in ((0.06, 0), (0.17, 0), (0.28, 1), (0.38, 3), (0.47, 7))]
    A.ajouter("Anim_Trefle_C", bm_tube(tige, 0.03, 6, normale0=(0, 0, 1)), "Trefle", 0.0)
    # sertissure du cabochon (acier)
    A.ajouter("Anim_Trefle_C", bm_prisme(cercle(0.10, 16), DISQUE_Z - 0.01, CAB_Z + 0.01), "Acier", 0.025, 2,
              cacher=lambda f: f.normal.z < -0.9)


BRELOQUES = (("Anim_Breloque_G", -1), ("Anim_Breloque_D", 1))


def etape_breloques(A):
    """v4 : à chaque poignée pend une MÉDAILLE PORTE-BONHEUR (disque d'émail ivoire, trèfle vert, tranche d'acier)
    par un anneau d'acier passé autour de la barre de prise (il repose dessus). Toute la breloque (anneau + médaille)
    se balance autour de l'axe de la barre (Marqueur_Pivot_Breloque_*) : l'anneau tourne autour de la barre sans
    jamais la traverser, la médaille reste à plus de 6 cm (0,08 stud) des planches à +-8 degrés."""
    for nom, sx in BRELOQUES:
        px = sx * POIGNEE_X
        rc = ANNEAU_RC
        haut = [(px + rc * math.cos(a), 0.0, POIGNEE_Z + rc * math.sin(a)) for a in np.linspace(0, math.pi, 7)]
        bas = [(px + rc * math.cos(a), 0.0, ANNEAU_ZB + rc * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 7)]
        anneau = haut + bas
        A.ajouter(nom, bm_tube(anneau, ANNEAU_T, 6, ferme=True, normale0=(0, 1, 0)), "Anneau", 0.0, angle=89)
        A.ajouter(nom, bm_cyl((px, 0.0, MEDAILLE_Z), (1, 0, 0), MEDAILLE_R, MEDAILLE_E, 20), "Medaille", 0.016, 1)


def etape_neons(A):
    A.ajouter("Neon_Fente", bm_anneau(rect(XF - 0.09, YF - 0.09), rect(XF - 0.19, YF - 0.19), 1.97, HC + 0.062),
              "Neon_Fente", 0.0, lisse=False)
    A.ajouter("Neon_Interieur", bm_prisme(rect(XI + 0.01, YI + 0.01), 0.22, 0.26), "Neon_Interieur", 0.0, lisse=False)
    # liseré lumineux tout autour des planches du dessus, contre le cadre miel
    A.ajouter("Neon_Filet_C", bm_anneau(rect(XF - 0.40, YF - 0.40), rect(XF - 0.465, YF - 0.465), 3.20, 3.268),
              "Neon_Filet_C", 0.0, lisse=False)
    A.ajouter("Neon_Cabochon_C", bm_dome((0, 0, CAB_Z), CAB_R, CAB_H, 14, 3), "Neon_Cabochon_C", 0.0)
    A.marqueur("Marqueur_Charniere_A", CHARNIERE_A)
    A.marqueur("Marqueur_Charniere_B", CHARNIERE_B)
    A.marqueur("Marqueur_Centre", (0, 0, (HT + 0.035) / 2))
    A.marqueur("Marqueur_Dessous", (0, 0, 0))
    A.marqueur("Marqueur_Avant", (0, -(Y + CAPE) - 1.0, (HT + 0.035) / 2))
    A.marqueur("Marqueur_Pivot_Trefle_C", (0, 0, DISQUE_Z))
    A.marqueur("Marqueur_Pivot_Anse", (-0.24, PITON_Y, PITON_Z - 0.24))
    for nom, sx in BRELOQUES:
        A.marqueur("Marqueur_Pivot_" + nom[len("Anim_"):], (sx * POIGNEE_X, 0.0, POIGNEE_Z))
    for nom, p in ECLATS:
        A.marqueur(nom, p)
    A.marqueur("Marqueur_Lueur", LUEUR)
    A.marqueur("Marqueur_Jaillissement", JAILLISSEMENT)


ETAPES = {"corps": etape_corps, "couvercle": etape_couvercle, "ferrures": etape_ferrures,
          "serrure": etape_serrure, "medaillon": etape_medaillon, "trefle": etape_trefle,
          "breloques": etape_breloques, "neons": etape_neons}
ORDRE = ["corps", "couvercle", "ferrures", "serrure", "medaillon", "trefle", "breloques", "neons"]


def construire(nom_scene=SCENE, etapes=None, appliquer=False, repartir=None):
    """construit la caisse dans la scène nom_scene (collection du même nom). etapes = sous-ensemble de ORDRE ;
    repartir (défaut : seulement si l'étape « corps » est demandée) efface d'abord ce qui porte mon préfixe."""
    etapes = etapes or ORDRE
    if repartir is None:
        repartir = "corps" in etapes
    if repartir:
        nettoyer(nom_scene)
    sc, coll = scene_a_moi(nom_scene)
    A = Atelier(sc, coll, appliquer)
    A.k = len(coll.objects) + 1
    for e in ORDRE:
        if e in etapes:
            ETAPES[e](A)
    n = sum(len(v) for v in A.parts.values())
    print("construire %s : %d objets ajoutés (%s)" % (nom_scene, n, ", ".join(etapes)))
    return A


def charger_final(nom_scene=SCENE, chemin=BLEND_DIRECT):
    """DIRECT : remplace la construction de prévisualisation par la version finale texturée (sauvée par le
    headless dans un .blend à part : objets CV4_Starter_V4_*), ajoutée à MA collection (aucun contexte touché)"""
    if not os.path.exists(chemin):
        print("pas de", chemin)
        return
    nettoyer(nom_scene)
    sc, coll = scene_a_moi(nom_scene)
    with bpy.data.libraries.load(chemin, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(PRE + "V4_")]
    for o in dst.objects:
        if o is not None:
            coll.objects.link(o)
    print("charger_final : %d objets" % len([o for o in dst.objects if o is not None]))


# =====================================================================================================  HEADLESS
def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def assembler(A):
    """joint chaque pièce et lui donne son nom EXACT (headless : aucun autre agent dans ce Blender)"""
    objs = {}
    for piece, lst in A.parts.items():
        if len(lst) > 1:
            with bpy.context.temp_override(active_object=lst[0], object=lst[0], selected_objects=lst,
                                           selected_editable_objects=lst):
                bpy.ops.object.join()
        o = lst[0]
        o.name = piece
        o.data.name = piece
        objs[piece] = o
    return objs


def gpu():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA"):
            try:
                cp.compute_device_type = backend
                cp.get_devices()
                ok = False
                for d in cp.devices:
                    d.use = d.type != "CPU"
                    ok = ok or d.use
                if ok:
                    sc.cycles.device = "GPU"
                    return backend
            except Exception:
                continue
    except Exception:
        pass
    sc.cycles.device = "CPU"
    return "CPU"


def _mode_edition(objs, fn):
    vl = bpy.context.view_layer
    for o in bpy.context.scene.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    vl.objects.active = objs[0]
    with bpy.context.temp_override(active_object=objs[0], object=objs[0], selected_objects=objs,
                                   selected_editable_objects=objs, objects_in_mode=objs):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        fn()
        bpy.ops.object.mode_set(mode="OBJECT")


def _ilots(bm, uvl):
    parent = list(range(len(bm.faces)))

    def trouver(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    bm.faces.ensure_lookup_table()
    for e in bm.edges:
        if len(e.link_faces) != 2:
            continue
        f1, f2 = e.link_faces
        ok = True
        for v in e.verts:
            l1 = next(l for l in f1.loops if l.vert == v)
            l2 = next(l for l in f2.loops if l.vert == v)
            if (l1[uvl].uv - l2[uvl].uv).length > 1e-5:
                ok = False
        if ok:
            a, b = trouver(f1.index), trouver(f2.index)
            if a != b:
                parent[a] = b
    groupes = {}
    for f in bm.faces:
        groupes.setdefault(trouver(f.index), []).append(f)
    return list(groupes.values())


# taille relative des îlots dans l'atlas (< 1 : moins de pixels ; > 1 : plus de détail)
TAILLE_UV = {"Dessous": 0.25, "Interieur": 0.55, "Dessous_C": 1.0, "Vert_Fond": 0.3, "Rivet": 0.5, "Trou": 0.4,
             "Email": 1.5, "Trefle": 1.7, "Cadenas": 1.45, "Medaille": 3.0, "Anneau": 0.6}
POINCON_UV = 2.4      # dessus des 4 coins d'acier du couvercle (trèfle poinçonné) : plus de pixels


def _facteur_ilot(ilot, noms):
    k = max(TAILLE_UV.get(noms[f.material_index], 1.0) for f in ilot)
    if all(noms[f.material_index] == "Acier" for f in ilot):
        c = sum((f.calc_center_median() for f in ilot), Vector()) / len(ilot)
        nz = sum(f.normal.z * f.calc_area() for f in ilot) / max(sum(f.calc_area() for f in ilot), 1e-9)
        if nz > 0.8 and c.z > 3.30 and abs(c.x) > 1.55 and abs(c.y) > 1.05:
            k = POINCON_UV
    if all(noms[f.material_index] == "Email" for f in ilot):
        c = sum((f.calc_center_median() for f in ilot), Vector()) / len(ilot)
        if c.z < 3.0:                               # écusson du cadenas (petit) : plus de pixels
            k = 2.6
    return k


def uv_atlas(tex):
    _mode_edition(tex, lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.002,
                                                        area_weight=0.0, correct_aspect=True,
                                                        scale_to_bounds=False))
    for o in tex:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        noms = [s.material.name[len(PRE) + 2:] if s.material else "" for s in o.material_slots]
        for ilot in _ilots(bm, uvl):
            k = _facteur_ilot(ilot, noms)
            if abs(k - 1.0) > 1e-6:
                uvs = [l[uvl] for f in ilot for l in f.loops]
                c = sum((u.uv for u in uvs), Vector((0, 0))) / len(uvs)
                for u in uvs:
                    u.uv = c + (u.uv - c) * k
        bm.to_mesh(o.data)
        bm.free()
    _mode_edition(tex, lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION",
                                                       margin=0.0055, shape_method="CONCAVE"))


def taille_texel(tex):
    r = []
    for o in tex:
        me = o.data
        uv = me.uv_layers.active.data
        noms = [s.material.name[len(PRE) + 2:] if s.material else "" for s in o.material_slots]
        for p in me.polygons:
            if p.normal.z < -0.7 or noms[p.material_index] not in ("Vert", "Vert_B", "Miel", "Miel_V"):
                continue
            pts = [uv[i].uv for i in p.loop_indices]
            a = 0.0
            for k in range(1, len(pts) - 1):
                a += abs((pts[k] - pts[0]).cross(pts[k + 1] - pts[0])) / 2
            if a > 1e-9 and p.area > 1e-6:
                r.append(p.area / a)
    return math.sqrt(float(np.median(r))) / RES


def _passe(m, quoi, img):
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.nodes.active = t
    z = m.name[len(PRE) + 2:]
    zid = ZONES.index(z) + 1 if z in ZONES else 0
    if quoi == "id":
        em.inputs["Color"].default_value = (zid / 255.0, 0, 0, 1)
    elif quoi == "pos":
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vm = nt.nodes.new("ShaderNodeVectorMath")
        vm.operation = "MULTIPLY_ADD"
        vm.inputs[1].default_value = (1 / ECH, 1 / ECH, 1 / ECH)
        vm.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(tc.outputs["Object"], vm.inputs[0])
        nt.links.new(vm.outputs[0], em.inputs["Color"])
    elif quoi == "nor":
        g = nt.nodes.new("ShaderNodeNewGeometry")
        vm = nt.nodes.new("ShaderNodeVectorMath")
        vm.operation = "MULTIPLY_ADD"
        vm.inputs[1].default_value = (0.5, 0.5, 0.5)
        vm.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(g.outputs["Normal"], vm.inputs[0])
        nt.links.new(vm.outputs[0], em.inputs["Color"])
    elif quoi == "bord":
        g = nt.nodes.new("ShaderNodeNewGeometry")
        bv = nt.nodes.new("ShaderNodeBevel")
        bv.samples = 8
        bv.inputs["Radius"].default_value = 0.05
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        nt.links.new(bv.outputs["Normal"], d.inputs[0])
        nt.links.new(g.outputs["Normal"], d.inputs[1])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "SUBTRACT"
        mm.inputs[0].default_value = 1.0
        nt.links.new(d.outputs["Value"], mm.inputs[1])
        nt.links.new(mm.outputs[0], em.inputs["Color"])


def cuire_donnees(tex, groupes=()):
    """cartes de données : zone, position, normale, arêtes, occlusion. groupes = listes d'objets écartés ENSEMBLE
    pendant la cuisson de l'occlusion (ce qui bouge en jeu ne doit pas laisser d'ombre cuite sur le reste)"""
    sc = bpy.context.scene
    gpu()
    sc.render.bake.margin = 4
    vl = bpy.context.view_layer
    for o in sc.objects:
        o.select_set(False)
    for o in tex:
        o.select_set(True)
    vl.objects.active = tex[0]
    mats = []
    for o in tex:
        for s in o.material_slots:
            if s.material and s.material not in mats:
                mats.append(s.material)
    if sc.world is None:
        sc.world = bpy.data.worlds.new(PRE + "Monde")
    sc.world.light_settings.distance = 0.8
    res = {}
    for quoi, typ, ech in (("id", "EMIT", 1), ("pos", "EMIT", 1), ("nor", "EMIT", 4), ("bord", "EMIT", 16),
                           ("ao", "AO", 160 if not RAPIDE else 48)):
        t0 = time.time()
        img = bpy.data.images.new(PRE + "D_" + quoi, RES, RES, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in mats:
            _passe(m, quoi, img)
        sc.cycles.samples = ech
        if quoi == "ao":
            for k, g in enumerate(groupes):
                for o in g:
                    o.matrix_world = Matrix.Translation((0, 0, 40 + 20 * k)) @ o.matrix_world
        bpy.ops.object.bake(type=typ, margin=4, margin_type="ADJACENT_FACES", use_clear=True)
        if quoi == "ao":
            for g in groupes:
                for o in g:
                    o.matrix_world = Matrix.Identity(4)
        a = np.empty(RES * RES * 4, np.float32)
        img.pixels.foreach_get(a)
        res[quoi] = a.reshape(RES, RES, 4)
        bpy.data.images.remove(img)
        print("   cuisson %-5s %.1f s" % (quoi, time.time() - t0))
    return res


# =====================================================================================================  PEINTURE (numpy)
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def hash2(i, j, seed=0):
    i = np.asarray(i).astype(np.int64)
    j = np.asarray(j).astype(np.int64)
    n = (i * 73856093) ^ (j * 19349663) ^ (seed * 83492791)
    n = (n ^ (n >> 13)) * 1274126177
    n = n ^ (n >> 16)
    return (n & 0xFFFF).astype(np.float32) / 65535.0


def bruit(u, v, seed=0):
    i, j = np.floor(u), np.floor(v)
    fu, fv = u - i, v - j
    fu = fu * fu * (3 - 2 * fu)
    fv = fv * fv * (3 - 2 * fv)
    a, b = hash2(i, j, seed), hash2(i + 1, j, seed)
    c, d = hash2(i, j + 1, seed), hash2(i + 1, j + 1, seed)
    return a + (b - a) * fu + (c - a) * fv + (a - b - c + d) * fu * fv


def fbm(u, v, octaves=3, seed=0):
    s, amp, tot = 0.0, 1.0, 0.0
    for k in range(octaves):
        s = s + amp * bruit(u * (2 ** k), v * (2 ** k), seed + 17 * k)
        tot += amp
        amp *= 0.5
    return s / tot


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 1:
        t = t[:, None]
    return a * (1 - t) + b * t


def plein(c, n):
    return np.broadcast_to(c01(c), (n, 3)).astype(np.float32)


def sdf_polygone(px, py, poly):
    """distance signée (négative dedans) de points (px, py) à un polygone fermé"""
    d2 = np.full(px.shape, 1e9, np.float32)
    dedans = np.zeros(px.shape, bool)
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        wx, wy = px - ax, py - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12), 0, 1)
        dx, dy = wx - ex * t, wy - ey * t
        d2 = np.minimum(d2, dx * dx + dy * dy)
        croise = (ay > py) != (by > py)
        xint = ax + (py - ay) * (bx - ax) / (by - ay + 1e-12)
        dedans ^= croise & (px < xint)
    d = np.sqrt(d2)
    return np.where(dedans, -d, d)


class Toile:
    """texels d'une zone : P (n,3), N (n,3), B (arêtes), AO ; u = le long des planches, v = en travers"""

    def __init__(self, P, N, B, AO):
        self.P, self.N, self.B, self.AO = P, N, B, AO
        self.dom = np.argmax(np.abs(N), axis=1)
        self.u = np.where(self.dom == 0, P[:, 1], P[:, 0])
        self.v = np.where(self.dom == 2, P[:, 1], P[:, 2])
        n = len(P)
        self.C = np.zeros((n, 3), np.float32)
        self.R = np.full(n, 0.4, np.float32)
        self.M = np.zeros(n, np.float32)
        self.H = np.zeros(n, np.float32)


def frac_bandes(x, bornes):
    """position (0 = bas / avant, 1 = haut / arrière) dans la bande qui contient x"""
    f = np.full(x.shape, 0.5, np.float32)
    for a, b in bornes:
        m = (x >= a - 0.015) & (x <= b + 0.015)
        f = np.where(m, np.clip((x - a) / (b - a), 0, 1), f)
    return f


L_ECLAT = np.array([-0.42, -0.58, 0.70], np.float32)
L_ECLAT = L_ECLAT / np.linalg.norm(L_ECLAT)        # lumière principale des rendus (haut, avant, gauche)

# centres des 4 coins d'acier du dessus (trèfle poinçonné) et des clous peints au bout des planches
COIN_CX = ((X - POTEAU - 0.06) + (X + CAPE)) / 2
COIN_CY = ((Y - POTEAU - 0.06) + (Y + CAPE)) / 2
CLOU_X = ((FEUILLARD_X + 0.15) + (X - POTEAU)) / 2   # entre le feuillard et le montant d'angle (faces avant / arrière)
CLOU_Y = (Y - POTEAU) - 0.11                         # près du montant (flancs)
BANDES_MIEL = [(0.0, 0.34), (1.68, HC - 0.015), (HL, HL + 0.30), (2.99, HT - 0.015)]


def coord_droite(T):
    """coordonnée horizontale dans le plan de la face, croissante vers la DROITE de qui regarde la face de dehors
    (avant : +x ; flanc gauche : -y ; arrière : -x ; flanc droit : +y) : les reflets penchent pareil partout"""
    N = T.N
    avant = np.abs(N[:, 1]) >= np.abs(N[:, 0])
    return np.where(avant, -T.P[:, 0] * np.sign(N[:, 1] + 1e-6), T.P[:, 1] * np.sign(N[:, 0] + 1e-6))


def eclat_peint(T, seuil=0.86, force=0.7, couleur=(255, 255, 255)):
    """éclat peint (« bijou ») là où la normale regarde la lumière principale : un point brillant sur chaque rivet /
    dôme, une arête claire sur les biseaux qui lui font face"""
    k = sstep(seuil, min(seuil + 0.11, 0.995), T.N @ L_ECLAT) * force
    T.C[:] = mix(T.C, plein(couleur, len(T.P)), k)
    T.R[:] = T.R - 0.08 * k
    return k


def p_laque(T, sp):
    """planches vertes laquées « bonbon » : teinte vert sapin (bas de la caisse) -> vert pomme (haut) ; chaque
    planche : ombre propre en bas, lèvre de lumière renvoyée tout en bas, corps qui s'éclaircit, bande de vernis
    NETTE, filet brillant sous l'arête ; reflets de fenêtre en diagonale (interrompus par les rainures)"""
    n = len(T.P)
    z = T.P[:, 2]
    h = sstep(0.0, 1.0, np.clip(z / 3.3, 0, 1))
    base = mix(plein(sp["bas"], n), plein(sp["haut"], n), h) * sp.get("ton", 1.0)
    dessus = (T.N[:, 2] > 0.7) & (z > 3.1)
    f = np.where(dessus, frac_bandes(T.P[:, 1], PLANCHES_DESSUS), frac_bandes(z, PLANCHES_COTE))
    s = fbm(T.u * 0.9 + 3.1, T.v * 9.0, 3, sp.get("seed", 3))
    ombre_c = 0.20 * (1 - sstep(0.05, 0.42, f))
    levre = 0.30 * np.exp(-((f - 0.03) / 0.03) ** 2)
    bande = sstep(0.69, 0.715, f) * (1 - sstep(0.83, 0.86, f))
    filet = np.exp(-((f - 0.925) / 0.022) ** 2)
    ombre_d = 0.08 * (1 - np.exp(-((f - 0.52) / 0.40) ** 2))
    C = base * (1 + 0.03 * (s[:, None] - 0.5) * 2)
    # le bois sous la laque : veines « flamme » LARGES et douces (pas de trait fin), un ton plus sombre doublé d'un
    # liseré clair ; la laque (bande de vernis, filet) passe par-dessus
    a = coord_droite(T)
    along = np.where(dessus, T.P[:, 0], a)
    across = np.where(dessus, T.P[:, 1], z)
    sd = sp.get("seed", 3)
    w = fbm(along * 0.32 + 5.0, across * 1.1, 2, sd + 5)
    g = across * 3.4 + (w - 0.5) * 2.4 + 0.15 * np.sin(along * 2.0 + w * 3.0)
    fr = np.mod(g, 1.0)
    pres = sstep(0.32, 0.62, fbm(along * 0.45 + 1.3, across * 2.6, 2, sd + 9))
    veine = (1 - sstep(0.05, 0.15, np.abs(fr - 0.5))) * pres
    liser = (1 - sstep(0.02, 0.08, np.abs(fr - 0.64))) * pres
    C = C * (1 - sp.get("veine", 0.07) * veine)[:, None]
    C = mix(C, plein(sp["clair"], n), liser * sp.get("veine", 0.07) * 0.8)
    C = C * (1 - np.where(dessus, ombre_d, ombre_c))[:, None]
    C = np.where(dessus[:, None], C * sp.get("ton_dessus", 0.9), C)
    C = mix(C, plein(sp["renvoi"], n), np.where(dessus, 0.0, levre))
    C = mix(C, plein(sp["clair"], n), np.where(dessus, 0.0, bande * 0.34 + filet * 0.55))
    # reflet de fenêtre : UNE large bande douce en diagonale (un trait fin se lisait comme une rayure : retiré)
    zc = np.where(z < 2.04, 1.0, 2.68)
    sd = np.where(dessus, T.P[:, 0] * 0.55 + T.P[:, 1], a + 0.6 * (z - zc))
    c1 = np.where(dessus, -0.55, -0.85)
    large = sstep(0.30, 0.08, np.abs(sd - c1))
    vitre = large * 0.11 * sp.get("vitre", 1.0) * (np.abs(T.N[:, 2]) < 0.3) + \
        large * 0.10 * sp.get("vitre", 1.0) * dessus
    C = mix(C, plein(sp["clair"], n), vitre)
    T.C[:] = C
    T.R[:] = sp.get("rugo", 0.22) - 0.08 * (np.where(dessus, 0.0, bande + filet)) - 0.05 * vitre + 0.03 * (s - 0.5)
    T.H[:] = 0.0008 * (s - 0.5) - 0.0012 * veine


def motif_clous():
    """clous peints en relief au bout de chaque planche des côtés (entre le feuillard et le montant d'angle) : tête
    vernie un peu plus claire, liseré d'ombre, point de lumière"""
    centres = [(a + b) / 2 for a, b in PLANCHES_COTE]

    def f(T):
        N, P = T.N, T.P
        n = len(P)
        face = np.abs(N[:, 2]) < 0.3
        avant = np.abs(N[:, 1]) > np.abs(N[:, 0])
        a = np.where(avant, np.abs(P[:, 0]) - CLOU_X, np.abs(P[:, 1]) - CLOU_Y)
        dz = np.full(n, 9.0, np.float32)
        for zc in centres:
            dz = np.where(np.abs(P[:, 2] - zc) < np.abs(dz), P[:, 2] - zc, dz)
        r = np.hypot(a, dz)
        tete = (1 - sstep(0.025, 0.031, r)) * face
        ombre = sstep(0.026, 0.031, r) * (1 - sstep(0.036, 0.048, r)) * face
        point = (1 - sstep(0.004, 0.010, np.hypot(a, dz - 0.011))) * tete
        C = T.C * (1 - 0.28 * ombre[:, None])
        C = mix(C, plein((214, 255, 176), n), tete * 0.22)
        C = mix(C, plein((255, 255, 255), n), point * 0.75)
        T.C[:] = C
        T.H[:] = T.H + 0.0045 * tete * np.clip(1 - (r / 0.031) ** 2, 0, 1)
        T.R[:] = T.R - 0.06 * tete
    return f


def p_bois(T, sp):
    """bois miel satiné : dégradé doré (haut) -> orangé (bas), veines « flamme » qui ondulent doublées d'un liseré
    clair, bande satinée le long de chaque planche (ceintures) ou du côté intérieur (montants d'angle)"""
    n = len(T.P)
    veine = c01(sp["veine"])
    along, across = T.u.copy(), T.v.copy()
    vertical = bool(sp.get("vertical"))
    if vertical:
        cote = T.dom != 2
        along = np.where(cote, T.P[:, 2], along)
        across = np.where(cote, np.where(T.dom == 0, T.P[:, 1], T.P[:, 0]), across)
    dessus = T.dom == 2
    flanc = np.abs(T.P[:, 0]) > XF - 0.45
    along = np.where(dessus, np.where(flanc, T.P[:, 1], T.P[:, 0]), along)
    across = np.where(dessus, np.where(flanc, T.P[:, 0], T.P[:, 1]), across)
    sd = sp.get("seed", 5)
    s = fbm(along * 0.7 + 1.7, across * 7.0, 3, sd)
    w = fbm(along * 0.35, across * 1.2, 2, sd + 5)
    g = across * 3.2 + (w - 0.5) * 2.2 + 0.16 * np.sin(along * 2.3 + w * 3.0)
    fr = np.mod(g, 1.0)
    pres = sstep(0.35, 0.6, fbm(along * 0.5, across * 3.0, 2, sd + 9))
    ligne = (1 - sstep(0.03, 0.07, np.abs(fr - 0.5))) * pres
    liser = (1 - sstep(0.015, 0.045, np.abs(fr - 0.585))) * pres
    h = sstep(0.0, 1.0, np.clip(T.P[:, 2] / 3.3, 0, 1))
    base = mix(plein(sp["bas"], n), plein(sp["haut"], n), h)
    C = base * (1 + 0.05 * (s[:, None] - 0.5) * 2)
    # satiné (position dans la planche)
    if vertical:
        avant = np.abs(T.N[:, 1]) > np.abs(T.N[:, 0])
        t = np.where(avant, (np.abs(T.P[:, 0]) - (X - POTEAU)) / POTEAU, (np.abs(T.P[:, 1]) - (Y - POTEAU)) / POTEAU)
        satin = np.exp(-((t - 0.36) / 0.15) ** 2) * (~dessus)
        ombre = 0.10 * sstep(0.7, 1.0, t) * (~dessus)
    else:
        fz = frac_bandes(T.P[:, 2], BANDES_MIEL)
        t_d = np.where(flanc, (XF - np.abs(T.P[:, 0])) / 0.40, (YF - np.abs(T.P[:, 1])) / 0.40)
        satin = np.where(dessus, np.exp(-((t_d - 0.5) / 0.2) ** 2) * 0.7, np.exp(-((fz - 0.66) / 0.13) ** 2))
        ombre = np.where(dessus, 0.0, 0.12 * (1 - sstep(0.0, 0.4, fz)))
    C = C * (1 - ombre[:, None]) * np.where(dessus, 0.93, 1.0)[:, None]
    C = mix(C, np.broadcast_to(veine, C.shape), ligne * 0.30)
    C = mix(C, plein(sp["clair"], n), liser * 0.16 + satin * sp.get("satin", 0.2))
    T.C[:] = C
    T.R[:] = sp.get("rugo", 0.40) + 0.05 * ligne - 0.07 * satin
    T.H[:] = -0.004 * ligne


def p_acier(T, sp):
    """acier « chrome cartoon ». Mode « chrome » : faces verticales = ciel clair au-dessus d'un horizon NET (à la
    hauteur zh), bande plus sombre juste dessous, sol qui remonte doucement ; dessus bleu-blanc (un peu plus bleu
    vers l'arrière), dessous bleu profond ; reflets en diagonale. Mode « normale » (rivets, anneaux) : selon la
    normale seulement. Puis l'éclat peint."""
    n = len(T.P)
    N, P = T.N, T.P
    nz = N[:, 2]
    z = P[:, 2]
    base, clair, sombre = plein(sp["base"], n), plein(sp["clair"], n), plein(sp["sombre"], n)
    hor = plein(sp.get("horizon_c", sp["sombre"]), n)
    w_h = sstep(0.35, 0.85, nz)
    w_b = sstep(-0.35, -0.85, nz)
    w_v = 1 - w_h - w_b
    # dessus : acier clair (pas blanc pur : le reflet et l'éclat doivent s'y lire), plus bleu vers l'arrière
    dessusC = mix(mix(base, sombre, 0.06), mix(base, sombre, 0.28), sstep(-1.8, 1.8, P[:, 1]))
    dessousC = mix(sombre, base, 0.3)
    if sp.get("mode", "chrome") == "normale":
        vertC = mix(mix(hor, base, 0.35), mix(base, clair, 0.45), sstep(-0.45, 0.45, nz))
        zh = np.zeros(n, np.float32)
    else:
        if "zh" in sp:
            zh = np.full(n, sp["zh"], np.float32)
            ech = np.full(n, sp.get("ech", 0.3), np.float32)
        else:
            zh = np.where(z < 2.04, 0.98, 2.68).astype(np.float32)
            moraillon = (np.abs(P[:, 0]) < 0.26) & (P[:, 1] < -1.50) & (z > 1.62) & (z < 2.45)
            poignee = (np.abs(P[:, 0]) > XP - 0.05) & (np.abs(P[:, 1]) < POIGNEE_L + 0.16) & \
                (np.abs(z - POIGNEE_Z) < 0.2)
            # coins d'acier : leur propre horizon, à mi-hauteur (ils brillent en haut, s'assombrissent en bas)
            coin = (np.abs(P[:, 0]) > X - POTEAU - 0.075) & (np.abs(P[:, 1]) > Y - POTEAU - 0.075)
            zh = np.where(moraillon, 2.03, np.where(poignee, POIGNEE_Z - 0.02, zh))
            zh = np.where(coin & (z < 1.0), 0.19, np.where(coin & (z > 2.9), 3.17, zh))
            ech = np.where(moraillon, 0.3, np.where(poignee, 0.16, 0.75)).astype(np.float32)
            ech = np.where(coin & ((z < 1.0) | (z > 2.9)), 0.1, ech).astype(np.float32)
        dz = (z - zh) / ech
        ciel = mix(base, clair, 0.30 + 0.55 * sstep(0.0, 1.0, dz))
        sol = mix(hor, base, 0.4 + 0.5 * sstep(-0.12, -1.3, dz))
        vertC = mix(sol, ciel, sstep(-0.025, 0.025, dz))
    C = vertC * w_v[:, None] + dessusC * w_h[:, None] + dessousC * w_b[:, None]
    # reflets en diagonale (deux bandes) sur les faces verticales et le dessus
    rf = sp.get("reflets", 0.0)
    if rf > 0:
        a = coord_droite(T)
        sdg = np.where(nz > 0.5, P[:, 0] * 0.6 + P[:, 1], a + 0.6 * (z - zh))
        m = np.mod(sdg + 0.4, 2.3)
        large = sstep(0.0, 0.03, m) * (1 - sstep(0.13, 0.16, m))
        fine = sstep(0.235, 0.25, m) * (1 - sstep(0.28, 0.295, m))
        k = (large * 0.42 + fine * 0.5) * rf * (1 - w_b)
        C = mix(C, clair, k)
    b = fbm(T.u * 2.0, T.v * 2.0, 2, sp.get("seed", 7))
    T.C[:] = C * (0.985 + 0.03 * b[:, None])
    T.R[:] = sp.get("rugo", 0.2)
    T.M[:] = sp.get("metal", 0.15)
    eclat_peint(T, sp.get("seuil", 0.86), sp.get("eclat", 0.6))


def motif_poincon():
    """trèfle POINÇONNÉ sur le dessus des 4 coins d'acier du couvercle (creux bleuté + liseré sombre, relief)"""
    polys = feuilles_trefle(L=0.105, d0=0.012, sx=0.9, n_arc=8)

    def f(T):
        sel = (T.N[:, 2] > 0.9) & (T.P[:, 2] > 3.31) & (np.abs(T.P[:, 0]) > 1.55) & (np.abs(T.P[:, 1]) > 1.05)
        if not sel.any():
            return
        px, py = T.P[sel, 0], T.P[sel, 1]
        lx = px - np.sign(px) * COIN_CX
        ly = py - np.sign(py) * COIN_CY
        d = np.full(px.shape, 1e9, np.float32)
        for poly in polys:
            d = np.minimum(d, sdf_polygone(lx, ly, poly))
        d = np.minimum(d, np.hypot(lx, ly) - 0.028)
        dedans = 1 - sstep(-0.004, 0.004, d)
        bord = 1 - sstep(0.002, 0.008, np.abs(d))
        k = len(px)
        C = T.C[sel]
        C = mix(C, plein((150, 170, 212), k), dedans * 0.55)
        C = mix(C, plein((92, 108, 160), k), bord * 0.45)
        T.C[sel] = C
        T.H[sel] = T.H[sel] - 0.004 * dedans
    return f


def motif_rivets_cadenas():
    """4 petits rivets peints en relief aux coins de la face avant du cadenas (autour de l'écusson)"""
    pts = [(sx * 0.215, 1.30 + sz * 0.145) for sx in (-1, 1) for sz in (-1, 1)]

    def f(T):
        sel = T.N[:, 1] < -0.9
        if not sel.any():
            return
        px, pz = T.P[sel, 0], T.P[sel, 2]
        r = np.full(px.shape, 9.0, np.float32)
        for cx, cz in pts:
            r = np.minimum(r, np.hypot(px - cx, pz - cz))
        k = len(px)
        tete = 1 - sstep(0.024, 0.03, r)
        ombre = sstep(0.025, 0.03, r) * (1 - sstep(0.034, 0.046, r))
        C = T.C[sel] * (1 - 0.3 * ombre[:, None])
        C = mix(C, plein((236, 242, 255), k), tete * 0.5)
        T.C[sel] = C
        T.H[sel] = T.H[sel] + 0.004 * tete * np.clip(1 - (r / 0.03) ** 2, 0, 1)
    return f


def p_email(T, sp):
    """émail brillant : médaillon du dessus IVOIRE guilloché (rayons fins) avec un filet vert ; écusson du cadenas
    VERT (bord d'acier peint) avec un reflet en croissant"""
    n = len(T.P)
    haut = T.P[:, 2] > 3.0
    ry = np.where(haut, T.P[:, 1], T.P[:, 2] - ZK)
    R = np.where(haut, MED_RI, 0.172)
    r = np.hypot(T.P[:, 0], ry)
    rn = r / R
    ang = np.arctan2(ry, T.P[:, 0])
    vert = mix(plein(sp["centre"], n), plein(sp["bord"], n), sstep(0.05, 1.0, rn) ** 0.8)
    # l'écusson n'a plus de bague peinte (crénelée en v3) : son bord s'assombrit en douceur, la tranche d'acier
    # fait la bague
    vert = vert * (1 - 0.25 * sstep(0.78, 1.0, rn))[:, None]
    ivoire = mix(plein(sp["ivoire"], n), plein(sp["ivoire_bord"], n), sstep(0.35, 1.0, rn))
    guill = 0.5 + 0.5 * np.cos(ang * 32)
    ivoire = ivoire * (1 - 0.05 * guill * sstep(0.15, 0.45, rn))[:, None]
    C = np.where(haut[:, None], ivoire, vert)
    # filet vert fin et net dans l'ivoire (médaillon)
    filet = np.where(haut, 1 - sstep(0.005, 0.011, np.abs(r - (MED_RI - 0.05))), 0.0)
    col_filet = np.where(haut[:, None], plein(sp["filet_med"], n), plein(sp["acier"], n))
    C = mix(C, col_filet, filet * 0.95)
    avant = (~haut) & (T.N[:, 1] < -0.75)
    croissant = (1 - sstep(0.112, 0.122, np.hypot(T.P[:, 0] + 0.016, ry - 0.016))) * \
        sstep(0.112, 0.124, np.hypot(T.P[:, 0] - 0.008, ry + 0.008)) * avant
    C = mix(C, plein((236, 255, 230), n), croissant * 0.6)
    tranche = (~haut) & (np.abs(T.N[:, 1]) < 0.75)
    C = np.where(tranche[:, None], plein(sp["acier"], n), C)
    T.C[:] = C
    T.R[:] = np.where(tranche | ((~haut) & (filet > 0.5)), 0.2, sp.get("rugo", 0.13)) - 0.05 * croissant
    T.M[:] = np.where(tranche, 0.22, 0.0)


def p_trefle(T, sp):
    """feuilles vert pomme BOMBÉES (relief peint vers le cœur de chaque feuille, bord plus soutenu), plus soutenues
    au cœur du trèfle, claires aux lobes, nervure claire, une tache de vernis sur chaque lobe ; tige plus sombre"""
    n = len(T.P)
    px, py = T.P[:, 0], T.P[:, 1]
    r = np.hypot(px, py)
    phi = np.degrees(np.arctan2(py, px))
    dpsi = np.mod(phi - 45.0 + 45.0, 90.0) - 45.0
    dist_axe = r * np.sin(np.radians(np.abs(dpsi)))
    d = np.full(n, 1e9, np.float32)
    for poly in feuilles_trefle():
        d = np.minimum(d, sdf_polygone(px, py, poly))
    dessus = T.N[:, 2] > 0.6
    inte = sstep(0.0, 0.065, -d)
    C = mix(plein(sp["coeur"], n), plein(sp["lobe"], n), sstep(0.05, 0.40, r))
    C = C * (0.84 + 0.16 * inte)[:, None]
    nerv = (1 - sstep(0.007, 0.015, dist_axe)) * sstep(0.08, 0.13, r) * (1 - sstep(0.29, 0.35, r)) * dessus * \
        (np.abs(dpsi) < 30)
    C = mix(C, plein(sp["nervure"], n), nerv * 0.7)
    gloss = np.zeros(n, np.float32)
    for a in ANGLES_FEUILLES:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        gx, gy = 0.33 * ca - 0.03, 0.33 * sa - 0.04
        gloss = np.maximum(gloss, 1 - sstep(0.02, 0.075, np.hypot(px - gx, py - gy)))
    gloss = gloss * dessus * inte
    C = mix(C, plein(sp["clair"], n), gloss * 0.42)
    tige = (T.P[:, 2] < TREFLE_Z1 - 0.025) & (np.abs(phi) < 15) & (r > 0.04)
    C = np.where(tige[:, None], C * 0.78, C)
    bas = 1 - sstep(DISQUE_Z - 0.005, DISQUE_Z + 0.04, T.P[:, 2])
    C = C * (1 - 0.3 * bas[:, None])
    flanc = T.N[:, 2] < 0.5
    C = np.where(flanc[:, None], mix(C, plein(sp["flanc"], n), 0.65), C)
    T.C[:] = C
    T.R[:] = sp.get("rugo", 0.22) - 0.08 * gloss
    T.H[:] = 0.012 * sstep(0.0, 0.07, -d) * dessus


def p_medaille(T, sp):
    """médaille porte-bonheur : face d'émail ivoire guillochée, petit trèfle vert bombé, filet vert, œillet d'acier
    autour du trou (l'anneau y passe), tranche et biseaux d'acier"""
    n = len(T.P)
    face = np.abs(T.N[:, 0]) > 0.8
    py = T.P[:, 1]
    pz = T.P[:, 2] - MEDAILLE_Z
    r = np.hypot(py, pz)
    rn = r / MEDAILLE_R
    ang = np.arctan2(pz, py)
    C = mix(plein(sp["ivoire"], n), plein(sp["ivoire_bord"], n), sstep(0.25, 1.0, rn))
    C = C * (1 - 0.045 * (0.5 + 0.5 * np.cos(ang * 24)) * sstep(0.2, 0.5, rn))[:, None]
    # trèfle (même dessin que le médaillon, en petit) + tige courbe vers le bas
    cz = -0.014
    d = np.full(n, 1e9, np.float32)
    for poly in feuilles_trefle(L=0.088, d0=0.006, sx=0.9, centre=(0.0, cz), n_arc=8):
        d = np.minimum(d, sdf_polygone(py, pz, poly))
    t = np.clip((cz - pz) / 0.075, 0, 1)
    tige = np.hypot(py - 0.014 * np.sin(t * 2.4), np.where((pz < cz) & (pz > cz - 0.075), 0.0,
                                                          np.minimum(np.abs(pz - cz), np.abs(pz - cz + 0.075)))) - 0.008
    d = np.minimum(d, tige)
    dedans = 1 - sstep(-0.003, 0.003, d)
    rc = np.hypot(py, pz - cz)
    vert = mix(plein(sp["coeur"], n), plein(sp["lobe"], n), sstep(0.0, 0.08, rc))
    vert = vert * (0.86 + 0.14 * sstep(0.0, 0.02, -d))[:, None]
    C = mix(C, vert, dedans)
    contour = (1 - sstep(0.001, 0.006, np.abs(d)))
    C = mix(C, plein(sp["contour"], n), contour * 0.6)
    # filet vert (interrompu autour du trou), œillet d'acier, trou sombre
    yt, zt = 0.0, TROU_Z - MEDAILLE_Z
    rt = np.hypot(py - yt, pz - zt)
    filet = (1 - sstep(0.004, 0.009, np.abs(r - (MEDAILLE_R - 0.037)))) * sstep(0.045, 0.055, rt)
    C = mix(C, plein(sp["filet"], n), filet * 0.9)
    oeillet = (1 - sstep(0.034, 0.039, rt)) * sstep(0.022, 0.027, rt)
    trou = 1 - sstep(0.022, 0.027, rt)
    C = mix(C, plein(sp["acier"], n), oeillet)
    C = mix(C, plein((40, 46, 70), n), trou)
    # bord et tranche : acier
    bord = sstep(MEDAILLE_R - 0.024, MEDAILLE_R - 0.018, r)
    acier = np.maximum(bord, (~face).astype(np.float32))
    C = mix(C, plein(sp["acier"], n), acier)
    T.C[:] = C
    T.R[:] = np.where(acier > 0.5, 0.2, sp.get("rugo", 0.14))
    T.M[:] = np.where(acier > 0.5, 0.15, 0.0)
    T.H[:] = (0.004 * sstep(0.0, 0.02, -d) * dedans + 0.003 * oeillet) * face
    eclat_peint(T, 0.87, 0.65)


def p_planches(T, sp):
    """faces cachées / intérieur : aplat + joints de planches peints (pas = sp['pas'], sens = sp['sens'])"""
    base, sombre = c01(sp["base"]), c01(sp["joint"])
    coord = T.P[:, 1] if sp.get("sens") == "y" else np.where(T.dom == 0, T.P[:, 1], T.P[:, 0])
    f = np.mod(coord / sp["pas"] + 0.5, 1.0)
    d = np.minimum(f, 1 - f) * sp["pas"]
    joint = 1 - sstep(0.012, 0.03, d)
    s = fbm(T.u * 0.8, T.v * 6.0, 2, sp.get("seed", 11))
    C = base[None, :] * (1 + 0.05 * (s[:, None] - 0.5) * 2)
    # v4 : un liseré clair d'un côté de chaque joint (arête de planche qui prend la lumière)
    clair = (1 - sstep(0.004, 0.012, np.abs(f * sp["pas"] - 0.04))) * 0.18
    C = mix(C, plein(sp.get("clair", (255, 236, 190)), len(T.P)), clair)
    T.C[:] = mix(C, np.broadcast_to(sombre, C.shape), joint * 0.8)
    T.R[:] = sp.get("rugo", 0.6)
    T.H[:] = -0.01 * joint


def p_uni(T, sp):
    T.C[:] = c01(sp["base"])[None, :]
    T.R[:] = sp.get("rugo", 0.7)
    T.M[:] = sp.get("metal", 0.0)


PEINTRES = {"laque": p_laque, "bois": p_bois, "acier": p_acier, "planches": p_planches, "uni": p_uni,
            "email": p_email, "trefle": p_trefle, "medaille": p_medaille}


def motif_lueur_bas(couleur, force=0.32, z0=0.26, z1=1.0):
    """intérieur : la lumière du fond peinte (clair en bas, se perd vers le haut)"""
    def f(T):
        k = (1 - sstep(z0, z1, T.P[:, 2])) * force
        T.C[:] = mix(T.C, np.broadcast_to(c01(couleur), T.C.shape), k)
    return f


def motif_rayons_dessous(couleur, force=0.1):
    """sous le couvercle (v4) : rayons doux qui partent du trèfle peint (la surprise de l'ouverture)"""
    def f(T):
        m = T.N[:, 2] < -0.9
        px, py = T.P[:, 0], T.P[:, 1]
        r = np.hypot(px, py)
        ang = np.arctan2(py, px)
        ray = sstep(0.5, 0.78, 0.5 + 0.5 * np.cos(ang * 16 + 0.2))
        k = ray * sstep(0.66, 0.95, r) * (1 - sstep(1.25, 1.95, r)) * m * force
        T.C[:] = mix(T.C, np.broadcast_to(c01(couleur), T.C.shape), k)
    return f


def motif_trefle_dessous(fond, contour, nervure):
    """sous le couvercle : un grand trèfle peint (la surprise de l'ouverture), tige vers la charnière"""
    polys = feuilles_trefle(L=0.62, d0=0.05, sx=0.9, angles=ANGLES_FEUILLES, ech=1.0, n_arc=16)

    def f(T):
        m = (T.N[:, 2] < -0.9) & (np.abs(T.P[:, 0]) < 1.3) & (np.abs(T.P[:, 1]) < 1.1)
        px, py = T.P[:, 0], T.P[:, 1]
        d = np.full(px.shape, 1e9, np.float32)
        for poly in polys:
            d = np.minimum(d, sdf_polygone(px, py, poly))
        # tige (vers +Y = la charnière : en bas quand le couvercle est ouvert)
        t = np.clip((py - 0.05) / 0.55, 0, 1)
        cx = 0.10 * np.sin(t * 2.2)
        tige = np.hypot(px - cx, np.where((py > 0.05) & (py < 0.62), 0, np.minimum(np.abs(py - 0.05), np.abs(py - 0.62)))) - 0.035
        d = np.minimum(d, tige)
        d = np.minimum(d, np.hypot(px, py) - 0.13)
        e = 0.02
        rempli = (1 - sstep(-e, e, d)) * m
        bord = (1 - sstep(0.04 - e, 0.04 + e, d)) * m * (1 - rempli)
        T.C[:] = mix(T.C, np.broadcast_to(c01(contour), T.C.shape), bord * 0.95)
        r = np.hypot(px, py)
        ang = np.degrees(np.arctan2(py, px))
        dpsi = np.mod(ang, 90.0) - 45.0
        nerv = (1 - sstep(0.01, 0.02, r * np.sin(np.radians(np.abs(dpsi))))) * sstep(0.15, 0.2, r) * \
            (1 - sstep(0.48, 0.55, r)) * (np.abs(dpsi) < 30)
        # v4 : feuilles bombées (cœur plus clair, bord plus soutenu)
        inte = sstep(0.0, 0.16, -d)
        col = mix(np.broadcast_to(c01(fond), T.C.shape) * 0.86, np.broadcast_to(c01(fond), T.C.shape) * 1.08,
                  inte)
        col = mix(col, np.broadcast_to(c01(nervure), T.C.shape), nerv * 0.7)
        T.C[:] = mix(T.C, col, rempli * 0.95)
        T.R[:] = T.R * (1 - rempli) + 0.3 * rempli
        T.H[:] = T.H + 0.004 * rempli
    return f


VERT_HAUT = (104, 230, 86)
VERT_BAS = (16, 140, 76)
VERT_CLAIR = (200, 255, 166)
VERT_RENVOI = (120, 232, 186)
MIEL_HAUT = (255, 200, 96)
MIEL_BAS = (240, 144, 52)
MIEL_CLAIR = (255, 240, 184)
ACIER = (202, 214, 240)
ACIER_CLAIR = (255, 255, 255)
ACIER_SOMBRE = (84, 100, 150)
ACIER_HORIZON = (116, 142, 208)

SPECS = {
    "Vert": dict(type="laque", haut=VERT_HAUT, bas=VERT_BAS, clair=VERT_CLAIR, renvoi=VERT_RENVOI, rugo=0.16,
                 ao=0.5, arete=0.55, degrade=0.0, lumiere=0.0, ao_teinte=(10, 80, 90), ton_dessus=0.78),
    "Vert_B": dict(type="laque", haut=VERT_HAUT, bas=VERT_BAS, clair=VERT_CLAIR, renvoi=VERT_RENVOI, rugo=0.16,
                   ao=0.5, arete=0.55, degrade=0.0, lumiere=0.0, ao_teinte=(10, 80, 90), ton=1.05, seed=19,
                   ton_dessus=0.78),
    "Vert_Fond": dict(type="uni", base=(12, 74, 52), rugo=0.62, ao=0.4, arete=0.0, lumiere=0.0, ao_teinte=(0, 40, 50)),
    "Miel": dict(type="bois", haut=MIEL_HAUT, bas=MIEL_BAS, veine=(208, 114, 42), clair=MIEL_CLAIR, rugo=0.4,
                 satin=0.28, ao=0.5, arete=0.8, degrade=0.0, lumiere=0.03, ao_teinte=(150, 50, 30)),
    "Miel_V": dict(type="bois", haut=(254, 192, 88), bas=(234, 134, 48), veine=(202, 108, 40), clair=MIEL_CLAIR,
                   rugo=0.4, satin=0.26, ao=0.5, arete=0.8, vertical=True, seed=8, degrade=0.0, lumiere=0.03,
                   ao_teinte=(150, 50, 30)),
    "Acier": dict(type="acier", base=ACIER, clair=ACIER_CLAIR, sombre=ACIER_SOMBRE, horizon_c=ACIER_HORIZON,
                  rugo=0.18, metal=0.15, reflets=0.8, eclat=0.55, ao=0.45, arete=0.9, lumiere=0.0,
                  ao_teinte=(50, 60, 140), motifs=[motif_poincon()]),
    "Rivet": dict(type="acier", mode="normale", base=(212, 224, 244), clair=(255, 255, 255), sombre=(100, 114, 156),
                  horizon_c=(126, 140, 186), rugo=0.16, metal=0.15, eclat=0.85, seuil=0.80, ao=0.3, arete=0.5,
                  lumiere=0.0, ao_teinte=(50, 60, 140)),
    "Anneau": dict(type="acier", mode="normale", base=(206, 218, 242), clair=(255, 255, 255), sombre=(96, 110, 154),
                   horizon_c=(122, 136, 184), rugo=0.16, metal=0.15, eclat=0.8, seuil=0.82, ao=0.3, arete=0.4,
                   lumiere=0.0, ao_teinte=(50, 60, 140)),
    "Cadenas": dict(type="acier", base=(200, 214, 238), clair=ACIER_CLAIR, sombre=(92, 108, 150),
                    horizon_c=(110, 132, 198), zh=1.24, ech=0.32, rugo=0.17, metal=0.15, reflets=1.0, eclat=0.6,
                    ao=0.35, arete=0.85, lumiere=0.0, ao_teinte=(50, 60, 140)),
    "Email": dict(type="email", centre=(56, 210, 112), bord=(8, 100, 64), filet=(210, 255, 170),
                  ivoire=(255, 252, 238), ivoire_bord=(242, 228, 188), filet_med=(36, 168, 80), acier=(222, 232, 248),
                  rugo=0.12, ao=0.25, arete=0.0, lumiere=0.0, degrade=0.0, ao_teinte=(100, 110, 120)),
    "Trefle": dict(type="trefle", coeur=(8, 118, 48), lobe=(58, 200, 74), nervure=(180, 252, 154), flanc=(6, 84, 40),
                   rugo=0.16, ao=0.4, arete=0.6, clair=(206, 255, 176), lumiere=0.06, degrade=0.0, ao_teinte=(0, 80, 40)),
    "Medaille": dict(type="medaille", ivoire=(255, 252, 238), ivoire_bord=(240, 226, 186), coeur=(10, 122, 50),
                     lobe=(60, 202, 76), contour=(6, 84, 40), filet=(36, 168, 80), acier=(214, 226, 246), rugo=0.13,
                     ao=0.35, arete=0.5, clair=(255, 255, 255), lumiere=0.0, degrade=0.0, ao_teinte=(0, 60, 60)),
    "Trou": dict(type="uni", base=(34, 30, 46), rugo=0.85, ao=0.0, arete=0.0, lumiere=0.0, degrade=0.0),
    "Interieur": dict(type="planches", base=(180, 110, 52), joint=(108, 58, 24), pas=0.44, rugo=0.6, ao=0.35,
                      arete=0.0, lumiere=0.0, degrade=0.0, ao_teinte=(120, 40, 20),
                      motifs=[motif_lueur_bas((255, 228, 170), 0.38)]),
    "Dessous": dict(type="uni", base=(120, 74, 36), rugo=0.8, ao=0.2, arete=0.0, lumiere=0.0, degrade=0.0),
    "Dessous_C": dict(type="planches", base=(208, 134, 60), joint=(132, 72, 28), pas=0.5, sens="y", rugo=0.5,
                      ao=0.3, arete=0.3, clair=MIEL_CLAIR, lumiere=0.0, degrade=0.0, ao_teinte=(120, 40, 20),
                      motifs=[motif_rayons_dessous((255, 236, 186), 0.12),
                              motif_trefle_dessous((30, 160, 66), (255, 244, 200), (156, 240, 132))]),
}


def finir(T, sp, H):
    """occlusion douce TEINTÉE + lumière du dessus peinte + léger dégradé vertical + arêtes claires (convexes)"""
    aof = sp.get("ao", 0.5)
    lum = 1.0 + sp.get("lumiere", 0.07) * T.N[:, 2]
    deg = sp.get("degrade", 0.10)
    g = 1 - deg + deg * np.clip(T.P[:, 2] / H, 0, 1)
    T.C *= (lum * g * (1 - aof + aof * T.AO))[:, None]
    te = sp.get("ao_teinte")
    if te is not None:
        tn = c01(te)
        tn = tn / max(float(tn.max()), 1e-3)
        k = np.clip(1 - T.AO, 0, 1) ** 0.8 * sp.get("force_teinte", 0.65)
        T.C[:] = T.C * mix(np.ones_like(T.C), np.broadcast_to(tn, T.C.shape), k)
    if sp.get("arete", 0) > 0:
        clair = c01(sp.get("clair", (255, 255, 255)))
        e = np.clip(T.B * 4.0, 0, 1) * sstep(0.62, 0.9, T.AO)
        T.C[:] = mix(T.C, np.broadcast_to(clair, T.C.shape), e * sp["arete"])
        T.R[:] = T.R - 0.06 * e


def flou_continu(img, P, valide, s, n=2):
    out = img.copy()
    for _ in range(n):
        acc = out * 1.0
        poids = np.ones_like(out)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            ok = valide & _voisin(valide, dy, dx) & (np.linalg.norm(_voisin(P, dy, dx) - P, axis=-1) < 3 * s)
            acc = acc + np.where(ok, _voisin(out, dy, dx), 0)
            poids = poids + ok
        out = acc / poids
    return out


def _voisin(a, dy, dx):
    return np.roll(np.roll(a, -dy, axis=0), -dx, axis=1)


def normale_depuis_hauteur(H, P, valide, s):
    def grad(axis):
        d = (0, 1) if axis == 1 else (1, 0)
        hp, hm = _voisin(H, *d), _voisin(H, -d[0], -d[1])
        pp, pm = _voisin(P, *d), _voisin(P, -d[0], -d[1])
        vp, vm = _voisin(valide, *d), _voisin(valide, -d[0], -d[1])
        okp = vp & (np.linalg.norm(pp - P, axis=-1) < 3 * s)
        okm = vm & (np.linalg.norm(pm - P, axis=-1) < 3 * s)
        return np.where(okp & okm, (hp - hm) / (2 * s), np.where(okp, (hp - H) / s, np.where(okm, (H - hm) / s, 0)))
    gx, gy = grad(1), grad(0)
    n = np.stack([-gx, -gy, np.ones_like(H)], axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5


def dilater(img, valide, n):
    out = img.copy()
    v = valide.copy()
    for _ in range(n):
        acc = np.zeros_like(out)
        cnt = np.zeros(v.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            vv = _voisin(v, dy, dx)
            acc += np.where(vv[..., None], _voisin(out, dy, dx), 0)
            cnt += vv
        neuf = (~v) & (cnt > 0)
        out[neuf] = acc[neuf] / cnt[neuf][:, None]
        v = v | neuf
    return out


def peindre(D, tex_s, H):
    Z = np.rint(D["id"][..., 0] * 255).astype(np.int32)
    P = (D["pos"][..., :3] - 0.5) * ECH
    N = D["nor"][..., :3] * 2 - 1
    N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    B = D["bord"][..., 0]
    AO = np.clip(D["ao"][..., 0], 0, 1)
    valide = Z > 0
    AO = flou_continu(AO, P, valide, tex_s, 2)
    C = np.zeros((RES, RES, 3), np.float32)
    R = np.full((RES, RES), 0.5, np.float32)
    M = np.zeros((RES, RES), np.float32)
    Hh = np.zeros((RES, RES), np.float32)
    for zid in np.unique(Z[valide]):
        z = ZONES[int(zid) - 1] if 0 < zid <= len(ZONES) else None
        sp = dict(SPECS.get(z, {"type": "uni", "base": (255, 0, 255)}))
        msk = Z == zid
        T = Toile(P[msk], N[msk], B[msk], AO[msk])
        PEINTRES[sp["type"]](T, sp)
        for mf in sp.get("motifs", []):
            mf(T)
        finir(T, sp, H)
        C[msk], R[msk], M[msk], Hh[msk] = T.C, T.R, T.M, T.H
    Nrm = normale_depuis_hauteur(Hh, P, valide, tex_s)
    C, R, M, Nrm = [dilater(x, valide, 24) for x in (C, R[..., None], M[..., None], Nrm)]
    return np.clip(C, 0, 1), np.clip(R[..., 0], 0.05, 1), np.clip(M[..., 0], 0, 0.3), Nrm


# ------------------------------------------------------------------------------------------- PNG (sans bpy)
def ecrire_png(chemin, tab):
    """tab : (h, w, 3|4) en 0-255, ligne 0 = haut de l'image"""
    tab = np.ascontiguousarray(np.clip(np.rint(tab), 0, 255).astype(np.uint8))
    h, w, c = tab.shape
    brut = b"".join(b"\x00" + tab[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    typ = 6 if c == 4 else 2
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, typ, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))


def lire_png(chemin):
    """-> (h, w, 4) float 0-1, ligne 0 = haut"""
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()


def texture_png(chemin, arr01):
    """arr01 : (RES, RES, 3) en 0-1 dans le repère UV (ligne 0 = v=0 = BAS de l'image)"""
    ecrire_png(chemin, arr01[::-1] * 255.0)


def mat_cuit(nom, dossier=DOSSIER, ident=ID, prefixe_img=PRE):
    m = bpy.data.materials.new(nom)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(suffixe, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(dossier, "%s_%s.png" % (ident, suffixe)), check_existing=False)
        t.image.name = prefixe_img + suffixe
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t
    nt.links.new(tex("Couleur", False).outputs[0], b.inputs["Base Color"])
    nt.links.new(tex("Metal", True).outputs[0], b.inputs["Metallic"])
    nt.links.new(tex("Rugosite", True).outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normale", True).outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def mat_neon_rendu(nom, couleur, force):
    """néon de rendu : émission pure (base noire) pour garder la couleur saturée de la rareté"""
    m = bpy.data.materials.get(PRE + nom) or bpy.data.materials.new(PRE + nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(couleur)
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    b.inputs["Roughness"].default_value = 0.3
    return m


# =====================================================================================================  CHARNIÈRE
def mat_ouverture(angle_deg):
    A, B = Vector(CHARNIERE_A), Vector(CHARNIERE_B)
    axe = (B - A).normalized()
    return Matrix.Translation(A) @ Matrix.Rotation(math.radians(angle_deg), 4, axe) @ Matrix.Translation(-A)


def suit_couvercle(nom):
    return nom == "Couvercle" or nom.endswith("_C")


def bvh(objs, M=None, exclure=None):
    vs, fs = [], []
    for o in objs:
        base = len(vs)
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            vs.append(M @ p if M is not None else p)
        for p in o.data.polygons:
            if exclure and exclure(o.matrix_world @ p.center):
                continue
            fs.append([base + i for i in p.vertices])
    return BVHTree.FromPolygons(vs, fs)


def angle_max_libre(objs):
    A, B = Vector(CHARNIERE_A), Vector(CHARNIERE_B)
    axe = (B - A).normalized()

    def pres_axe(c):
        d = (c - A) - axe * (c - A).dot(axe)
        return d.length < 0.105 + 0.14
    fixes = [objs[n] for n in ("Corps", "Neon_Fente", "Neon_Interieur")]
    mobiles = [o for n, o in objs.items() if suit_couvercle(n) and not n.startswith("Marqueur")]
    t_fixe = bvh(fixes, exclure=pres_axe)
    dernier = 0
    for ang in range(5, 181, 5):
        if t_fixe.overlap(bvh(mobiles, M=mat_ouverture(ang))):
            break
        dernier = ang
    return dernier


def collisions_fermee(objs):
    """contacts entre pièces caisse fermée (attendus : anse/couvercle (piton), trèfle/couvercle (posé), néons posés)"""
    res = {}
    noms = [n for n in objs if not n.startswith("Marqueur")]
    arbres = {n: bvh([objs[n]]) for n in noms}
    for i, a in enumerate(noms):
        for b in noms[i + 1:]:
            k = len(arbres[a].overlap(arbres[b]))
            if k:
                res["%s/%s" % (a, b)] = k
    return res


# =====================================================================================================  RENDUS
def boite_englobante(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs))), pts


def direction(az, el):
    """az = 0 : en face (-Y) ; az < 0 : vers la gauche du spectateur (-X) ; el : au-dessus de l'horizon"""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def camera(az, el, lens, remplir, res, objs, cible=None, pts_extra=()):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    cam = bpy.data.objects.get(PRE + "Cam")
    if cam is None:
        cd = bpy.data.cameras.new(PRE + "Cam")
        cam = bpy.data.objects.new(PRE + "Cam", cd)
        sc.collection.objects.link(cam)
    cd = cam.data
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cd.shift_x = cd.shift_y = 0.0
    cd.dof.use_dof = False
    sc.camera = cam
    mn, mx, pts = boite_englobante(objs)
    pts = list(pts) + [Vector(p) for p in pts_extra]
    c = Vector(cible) if cible is not None else (mn + mx) / 2
    d = direction(az, el)
    dist = (mx - mn).length * lens / 30.0
    cd.clip_start, cd.clip_end = 0.05, 500
    for _ in range(10):
        cam.location = c + d * dist
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        pr = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(p.x for p in pr), max(p.x for p in pr)
        y0, y1 = min(p.y for p in pr), max(p.y for p in pr)
        if cible is None:
            cx, cy = (x0 + x1) / 2 - 0.5, (y0 + y1) / 2 - 0.5
            asp = res[1] / res[0]
            cd.shift_x += cx * (1.0 if res[0] >= res[1] else res[0] / res[1])
            cd.shift_y += cy * (asp if res[0] >= res[1] else 1.0)
        k = max((x1 - x0) / remplir[0], (y1 - y0) / remplir[1])
        dist *= 0.35 + 0.65 * k
    return cam


def lampe(nom, pos, vise, energie, taille, couleur=(1, 1, 1), typ="AREA"):
    sc = bpy.context.scene
    d = bpy.data.lights.new(PRE + nom, typ)
    d.energy = energie
    d.color = couleur
    if typ == "AREA":
        d.size = taille
        d.shape = "DISK"
    elif typ == "SUN":
        d.angle = math.radians(taille)
    else:
        d.shadow_soft_size = taille
    o = bpy.data.objects.new(PRE + "Studio_" + nom, d)
    sc.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def monde(couleur, force, haut=None):
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new(PRE + "Monde")
    nt = sc.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs["Strength"].default_value = force
    if haut is None:
        bg.inputs["Color"].default_value = lin(couleur)
    else:                                           # ciel : dégradé selon la hauteur de la direction
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.85
        ramp.color_ramp.elements[0].color = lin(couleur)
        ramp.color_ramp.elements[1].color = lin(haut)
        nt.links.new(ramp.outputs[0], bg.inputs["Color"])


def demonter_studio():
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(PRE + "Studio_"):
            d = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if d is not None and d.users == 0:
                if isinstance(d, bpy.types.Light):
                    bpy.data.lights.remove(d)
                elif isinstance(d, bpy.types.Mesh):
                    bpy.data.meshes.remove(d)


def sol(nom, mat, taille=80.0):
    sc = bpy.context.scene
    bm = bm_boite(-taille, taille, -taille, taille, -0.02, 0.0)
    me = bpy.data.meshes.new(PRE + "Studio_" + nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(PRE + "Studio_" + nom, me)
    sc.collection.objects.link(o)
    return o


def sol_ombre():
    m = bpy.data.materials.get(PRE + "SolOmbre") or bpy.data.materials.new(PRE + "SolOmbre")
    o = sol("SolOmbre", m)
    o.is_shadow_catcher = True
    return o


def mat_sol_lobby():
    """sol blanc-bleu quadrillé (carreaux de 2 studs, joints bleutés)"""
    m = bpy.data.materials.get(PRE + "SolLobby")
    if m is not None:
        return m
    m = bpy.data.materials.new(PRE + "SolLobby")
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def ligne(sortie):
        a = nt.nodes.new("ShaderNodeMath")
        a.operation = "DIVIDE"
        a.inputs[1].default_value = 2.0
        nt.links.new(sortie, a.inputs[0])
        f = nt.nodes.new("ShaderNodeMath")
        f.operation = "PINGPONG"
        f.inputs[1].default_value = 0.5
        nt.links.new(a.outputs[0], f.inputs[0])
        s = nt.nodes.new("ShaderNodeMath")
        s.operation = "LESS_THAN"
        s.inputs[1].default_value = 0.025
        nt.links.new(f.outputs[0], s.inputs[0])
        return s.outputs[0]
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    nt.links.new(ligne(sep.outputs["X"]), mx.inputs[0])
    nt.links.new(ligne(sep.outputs["Y"]), mx.inputs[1])
    mc = nt.nodes.new("ShaderNodeMix")
    mc.data_type = "RGBA"
    nt.links.new(mx.outputs[0], mc.inputs["Factor"])
    mc.inputs["A"].default_value = lin((236, 242, 252))
    mc.inputs["B"].default_value = lin((176, 196, 236))
    nt.links.new(mc.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45
    return m


def regler_rendu(ech, transparent=False, expo=0.0):
    sc = bpy.context.scene
    dev = gpu()
    sc.cycles.samples = ech
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPTIX" if dev == "OPTIX" else "OPENIMAGEDENOISE"
    except TypeError:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.sample_clamp_indirect = 4.0
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = expo
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    sc.render.image_settings.color_depth = "8"


def rendre(chemin):
    sc = bpy.context.scene
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    sc.render.filepath = chemin
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("   rendu %.1f s -> %s" % (time.time() - t0, os.path.basename(chemin)))


def eclairage_studio(c, cle=1.0, contour=1.0, appoint=1.0, chaud=(1.0, 0.96, 0.9), froid=(0.78, 0.88, 1.0),
                     az_cam=-35.0):
    """clé en haut à gauche (vue de la caméra), contour froid à droite-arrière, appoint doux, douche du dessus"""
    def pos(az, el, d):
        return c + direction(az_cam + az, el) * d
    lampe("Cle", pos(-38, 54, 11), c, 2600 * cle, 6.0, chaud)
    lampe("Contour", pos(150, 30, 10), c, 3200 * contour, 3.5, froid)
    lampe("Appoint", pos(55, 12, 12), c, 700 * appoint, 8.0, (0.96, 0.98, 1.0))
    lampe("Dessus", c + Vector((0, 0.5, 9)), c, 500 * appoint, 7.0)


def appliquer_neons(objs, couleur, force):
    for n, o in objs.items():
        if n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon_rendu("NeonRendu_" + n, couleur, force))


def poser_couvercle(objs, angle):
    M = mat_ouverture(angle)
    for n, o in objs.items():
        if suit_couvercle(n):
            o.matrix_world = M


# ------------------------------------------------------------------------------------- composition (numpy)
def fond_degrade(h, w, haut, bas, lueur=None, centre=(0.5, 0.45), rayon=0.55):
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    img = c01(haut)[None, None, :] * (1 - yy) + c01(bas)[None, None, :] * yy
    img = np.broadcast_to(img, (h, w, 3)).copy()
    if lueur is not None:
        Y_, X_ = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((X_ / w - centre[0]) * (w / h), Y_ / h - centre[1]) / rayon
        k = np.clip(1 - d, 0, 1) ** 1.6
        img = img * (1 - k[..., None] * lueur[1]) + c01(lueur[0])[None, None, :] * (k[..., None] * lueur[1])
    return img


def flou_boite(a, r, axe):
    if r < 1:
        return a
    c = np.cumsum(a, axis=axe, dtype=np.float64)
    n = a.shape[axe]
    idx = np.arange(n)
    hi = np.clip(idx + r, 0, n - 1)
    lo = idx - r - 1
    s_hi = np.take(c, hi, axis=axe)
    s_lo = np.where((lo >= 0).reshape([-1 if i == axe else 1 for i in range(a.ndim)]),
                    np.take(c, np.clip(lo, 0, n - 1), axis=axe), 0)
    cnt = (hi - np.maximum(lo, -1)).reshape([-1 if i == axe else 1 for i in range(a.ndim)])
    return ((s_hi - s_lo) / cnt).astype(np.float32)


def flou(a, r):
    for _ in range(3):
        a = flou_boite(flou_boite(a, r, 0), r, 1)
    return a


def halo(rgb, seuil=0.93, force=0.55, r=18):
    """lueur douce autour des zones très claires (néons)"""
    h, w, _ = rgb.shape
    lum = rgb.max(axis=-1)
    br = rgb * sstep(seuil, 1.0, lum)[..., None]
    k = 4
    hh, ww = h // k, w // k
    petit = br[:hh * k, :ww * k].reshape(hh, k, ww, k, 3).mean(axis=(1, 3))
    petit = flou(petit, max(1, r // k))
    grand = np.repeat(np.repeat(petit, k, 0), k, 1)
    out = rgb.copy()
    out[:hh * k, :ww * k] += grand * force
    return np.clip(out, 0, 1)


def etincelle(rgb, x, y, taille, couleur=(255, 255, 255), force=1.0):
    """étincelle à 4 branches (+ 4 petites en diagonale) en mode « écran », centrée sur (x, y) pixels"""
    h, w, _ = rgb.shape
    R = int(taille * 1.1) + 2
    x0, x1, y0, y1 = max(0, int(x) - R), min(w, int(x) + R + 1), max(0, int(y) - R), min(h, int(y) + R + 1)
    if x0 >= x1 or y0 >= y1:
        return rgb
    Y_, X_ = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    dx, dy = (X_ - x) / taille, (Y_ - y) / taille
    br = np.exp(-(dy * 16) ** 2) * np.clip(1 - np.abs(dx), 0, 1) ** 2 + \
        np.exp(-(dx * 16) ** 2) * np.clip(1 - np.abs(dy), 0, 1) ** 2
    u, v = (dx + dy) * 0.7071, (dx - dy) * 0.7071
    diag = np.exp(-(v * 20) ** 2) * np.clip(1 - np.abs(u) * 2.4, 0, 1) ** 2 + \
        np.exp(-(u * 20) ** 2) * np.clip(1 - np.abs(v) * 2.4, 0, 1) ** 2
    coeur_ = np.exp(-(dx * dx + dy * dy) * 40) + 0.35 * np.exp(-(dx * dx + dy * dy) * 6)
    k = np.clip(br + 0.55 * diag + coeur_, 0, 1.5)[..., None] * force
    col = c01(couleur)[None, None, :]
    zone = rgb[y0:y1, x0:x1]
    rgb[y0:y1, x0:x1] = 1 - (1 - zone) * (1 - np.clip(col * k, 0, 1))
    return rgb


def etincelles(rgb, cam, objs, W, H, taille, force=1.0, couleur=(255, 255, 255)):
    sc = bpy.context.scene
    for nom, _ in ECLATS:
        o = objs.get(nom)
        if o is None:
            continue
        p = o.matrix_world @ (sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
        q = world_to_camera_view(sc, cam, p)
        rgb = etincelle(rgb, q.x * W, (1 - q.y) * H, taille * (0.8 + 0.4 * ((sum(map(ord, nom)) % 7) / 6.0)), couleur, force)
    return rgb


# --------------------------------------------------------------------------------------------- icône
def distance(masque, rmax):
    H, W = masque.shape
    idx = np.arange(W, dtype=np.float32)[None, :].repeat(H, 0)
    g = np.where(masque, idx, -1e6)
    gauche = np.maximum.accumulate(g, axis=1)
    d = np.where(masque, idx, 1e6)
    droite = np.minimum.accumulate(d[:, ::-1], axis=1)[:, ::-1]
    dx = np.minimum(idx - gauche, droite - idx)
    cap = rmax + 2
    dx = np.minimum(dx, cap)
    dx2 = dx * dx
    best = dx2.copy()
    for dy in range(1, int(math.ceil(cap)) + 1):
        dd = dy * dy
        np.minimum(best[dy:], dx2[:-dy] + dd, out=best[dy:])
        np.minimum(best[:-dy], dx2[dy:] + dd, out=best[:-dy])
    return np.sqrt(best)


def icone(brut, cible, contour_512=12.0):
    """rendu 1024 transparent -> contour ENCRE (12 px à 512) -> réduction 2x -> 512 x 512"""
    a = lire_png(brut)
    rgb, al = a[..., :3] * 255.0, a[..., 3]
    R = contour_512 * 2
    dist = distance(al > 0.5, R + 1)
    oa = np.clip(R + 0.5 - dist, 0, 1)
    out_a = al + oa * (1 - al)
    enc = np.array(ENCRE, np.float32)[None, None, :]
    out_rgb = (rgb * al[..., None] + enc * (oa * (1 - al))[..., None]) / np.maximum(out_a[..., None], 1e-6)
    h, w = al.shape
    pm = (out_rgb * out_a[..., None]).reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
    aa = out_a.reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3))
    col = pm / np.maximum(aa, 1e-6)[..., None]
    out = np.dstack([col, aa * 255.0])
    out[aa < 1e-4] = 0
    ecrire_png(cible, out)
    os.remove(brut)


def cote_a_cote(gauche, droite, sortie):
    a = lire_png(gauche)[..., :3]
    b = lire_png(droite)[..., :3]

    def demi(x):
        h, w, _ = x.shape
        return x[:h // 2 * 2, :w // 2 * 2].reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
    a2, b2 = demi(a), demi(b)
    h = max(a2.shape[0], b2.shape[0])
    sep = np.full((h, 8, 3), c01(ENCRE), np.float32)
    out = np.concatenate([a2, sep, b2], axis=1)
    ecrire_png(sortie, out * 255.0)


def faisceau(rgb, xc, yc, w, couleur, force=0.35):
    """lumière qui jaillit de la caisse ouverte : colonne douce qui s'évase et s'efface vers le haut"""
    h, wi, _ = rgb.shape
    Y_, X_ = np.mgrid[0:h, 0:wi].astype(np.float32)
    t = np.clip((yc - Y_) / max(yc, 1), 0, 1)                 # 0 à la cavité, 1 en haut de l'image
    larg = w * (1 + 0.6 * t)
    k = np.exp(-((X_ - xc) / larg) ** 2 * 2.2) * (1 - t) ** 1.6 * (Y_ < yc)
    k *= sstep(0.0, 0.08, t)
    return np.clip(rgb + k[..., None] * c01(couleur)[None, None, :] * force, 0, 1)


def rendre_studio(sortie, fond, visibles, lueur=0.0, teinte=(96, 120, 190), force_ombre=0.62, jaillit=None,
                  apres=None):
    """2 passes : la caisse seule (fond transparent), puis l'ombre seule sur le sol (caisse invisible à la
    caméra) ; composition sur le fond peint, ombre teintée (jamais un aplat gris) ; apres(rgb) -> rgb"""
    sc = bpy.context.scene
    rd = os.path.dirname(sortie)
    sol_o = bpy.data.objects[PRE + "Studio_SolOmbre"]
    sol_o.hide_render = True
    brut = os.path.join(rd, "_brut.png")
    rendre(brut)
    sol_o.hide_render = False
    ech = sc.cycles.samples
    sc.cycles.samples = 16 if RAPIDE else 48
    for o in visibles:
        o.visible_camera = False
    ombre = os.path.join(rd, "_ombre.png")
    rendre(ombre)
    for o in visibles:
        o.visible_camera = True
    sc.cycles.samples = ech
    a = lire_png(brut)
    sh = np.clip(lire_png(ombre)[..., 3] * force_ombre, 0, 1)[..., None]
    img = fond * (1 - sh) + fond * c01(teinte)[None, None, :] * sh
    rgb = a[..., :3] * a[..., 3:4] + img * (1 - a[..., 3:4])
    if jaillit is not None:
        rgb = faisceau(rgb, *jaillit)
    if lueur > 0:
        rgb = halo(rgb, force=lueur)
    if apres is not None:
        rgb = apres(rgb)
    ecrire_png(sortie, rgb * 255.0)
    os.remove(brut)
    os.remove(ombre)


FOND_CLAIR = dict(haut=(104, 170, 255), bas=(224, 236, 255), lueur=((255, 255, 255), 0.6), centre=(0.5, 0.52),
                  rayon=0.7)
FOND_SOMBRE = dict(haut=(18, 16, 36), bas=(44, 38, 74), centre=(0.5, 0.5), rayon=0.6)


def importer_v3():
    """la caisse v3 (FBX + textures v3) pour la comparaison, cachée au rendu jusqu'à son tour"""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=V3_FBX)
    neufs = [o for o in bpy.data.objects if o not in avant]
    m = mat_cuit(PRE + "CaisseV3", V3_DOSSIER, ID, PRE + "V3_")
    res = []
    for o in neufs:
        if o.type != "MESH":
            o.hide_render = True
            continue
        base = o.name.split(".")[0]
        if base.startswith("Marqueur"):
            o.hide_render = True
            continue
        o.data.materials.clear()
        if base.startswith("Neon_"):
            o.data.materials.append(mat_neon_rendu("NeonV3_" + base, ACCENT, 3.0))
        else:
            o.data.materials.append(m)
        o.hide_render = True
        res.append(o)
    return res


def rendus(objs, quels):
    rd = os.path.join(DOSSIER, "rendus")
    visibles = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    ech = 24 if RAPIDE else 128
    mn, mx, _ = boite_englobante(visibles)
    c = (mn + mx) / 2
    W, H_ = 1920, 1080

    def fond_clair():
        f = FOND_CLAIR
        return fond_degrade(H_, W, f["haut"], f["bas"], lueur=f["lueur"], centre=f["centre"], rayon=f["rayon"])

    def fond_sombre(couleur, force, centre=(0.5, 0.5)):
        f = FOND_SOMBRE
        return fond_degrade(H_, W, f["haut"], f["bas"], lueur=(couleur, force), centre=centre, rayon=f["rayon"])

    if "vitrine" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=True)
        monde((214, 228, 255), 0.6)
        sol_ombre()
        eclairage_studio(c)
        appliquer_neons(objs, ACCENT, 3.0)
        camera(-35, 20, 50, (0.60, 0.76), (W, H_), visibles)
        rendre_studio(os.path.join(rd, "vitrine.png"), fond_clair(), visibles)
        if "comparaison" in quels and os.path.exists(V3_FBX):
            v2 = importer_v3()                     # même caméra, même studio : seule la caisse change
            for o in visibles:
                o.hide_render = True
            for o in v2:
                o.hide_render = False
            tmp = os.path.join(rd, "_v3_vitrine.png")
            rendre_studio(tmp, fond_clair(), v2)
            for o in v2:
                o.hide_render = True
            for o in visibles:
                o.hide_render = False
            cote_a_cote(tmp, os.path.join(rd, "vitrine.png"), os.path.join(rd, "comparaison_v3_v4.png"))
            os.remove(tmp)
            for o in v2:
                bpy.data.objects.remove(o, do_unlink=True)

    if "sombre" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=True)
        monde((60, 66, 96), 0.35)
        sol_ombre()
        eclairage_studio(c, cle=0.95, contour=1.25, appoint=0.6, froid=(0.7, 0.85, 1.0))
        appliquer_neons(objs, ACCENT, 3.0)
        lampe("Lueur", Vector(LUEUR), Vector((0, 0, 1.6)), 6.0, 1.2, tuple(lin(SIGNATURE)[:3]), typ="POINT")
        cam = camera(-35, 20, 50, (0.60, 0.76), (W, H_), visibles)
        rendre_studio(os.path.join(rd, "vitrine_sombre.png"), fond_sombre(ACCENT, 0.16), visibles, lueur=0.4,
                      teinte=(10, 8, 20), force_ombre=0.7,
                      apres=lambda rgb: etincelles(rgb, cam, objs, W, H_, 34, 0.9))

    if "ouverte" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=True)
        monde((60, 66, 96), 0.35)
        sol_ombre()
        eclairage_studio(c, cle=0.9, contour=1.2, appoint=0.6, froid=(0.7, 0.85, 1.0))
        poser_couvercle(objs, 110)
        caches = [o for n, o in objs.items() if n in ("Serrure", "Anim_Anse", "Neon_Serrure")]
        for o in caches:
            o.hide_render = True
        appliquer_neons(objs, RARE, 1.15)
        for n in ("Neon_Filet_C", "Neon_Cabochon_C"):
            objs[n].data.materials.clear()
            objs[n].data.materials.append(mat_neon_rendu("NeonRendu_" + n, RARE, 2.6))
        ci = Vector((0, 0, 1.0))
        cr = tuple(lin(RARE)[:3])
        lampe("Lueur_Jaillit", ci + Vector((0, -0.2, 2.4)), ci + Vector((0, 0, 4)), 110, 1.8, cr, typ="POINT")
        vis2 = [o for o in visibles if o not in caches]
        cam = camera(-30, 34, 50, (0.62, 0.84), (W, H_), vis2)
        sc = bpy.context.scene
        pc = world_to_camera_view(sc, cam, Vector((0, 0, HC)))
        pg = world_to_camera_view(sc, cam, Vector((-XI, 0, HC)))
        pd = world_to_camera_view(sc, cam, Vector((XI, 0, HC)))
        jaillit = (pc.x * W, (1 - pc.y) * H_, abs(pd.x - pg.x) * W * 0.42, RARE, 0.55)
        rendre_studio(os.path.join(rd, "ouverte.png"), fond_sombre(RARE, 0.22, (0.5, 0.42)), vis2, lueur=0.5,
                      teinte=(10, 8, 20), force_ombre=0.7, jaillit=jaillit,
                      apres=lambda rgb: etincelles(rgb, cam, objs, W, H_, 30, 0.8, (220, 235, 255)))
        poser_couvercle(objs, 0)
        for o in caches:
            o.hide_render = False

    if "gros_plan" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=True)
        monde((214, 228, 255), 0.6)
        sol_ombre()
        eclairage_studio(c)
        appliquer_neons(objs, ACCENT, 3.0)
        cible = Vector((0.0, -0.45, 3.05))
        cam = camera(-24, 38, 70, (0.9, 0.9), (W, H_), visibles, cible=cible)
        cam.location = cible + direction(-24, 38) * 8.6
        cam.rotation_euler = (cible - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector((0, 0, 3.33)) - cam.location).length
        cam.data.dof.aperture_fstop = 6.3
        rendre_studio(os.path.join(rd, "gros_plan.png"), fond_clair(), visibles)

    if "face" in quels:                             # contrôle v4 (non exigé) : cadenas + médaille de gauche en grand
        demonter_studio()
        regler_rendu(ech, transparent=True)
        monde((214, 228, 255), 0.6)
        sol_ombre()
        eclairage_studio(c)
        appliquer_neons(objs, ACCENT, 3.0)
        cible = Vector((-1.0, -1.2, 1.25))
        cam = camera(-42, 16, 70, (0.9, 0.9), (W, H_), visibles, cible=cible)
        cam.location = cible + direction(-42, 16) * 7.2
        cam.rotation_euler = (cible - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (Vector((-0.9, -1.6, 1.2)) - cam.location).length
        cam.data.dof.aperture_fstop = 8.0
        rendre_studio(os.path.join(rd, "gros_plan_face.png"), fond_clair(), visibles)

    if "lobby" in quels:
        demonter_studio()
        regler_rendu(ech, transparent=False, expo=-0.1)
        monde((206, 226, 250), 1.0, haut=(110, 170, 245))
        sol("SolLobby", mat_sol_lobby())
        lampe("Soleil", c + direction(-70, 52) * 20, c, 4.2, 2.5, (1.0, 0.97, 0.9), typ="SUN")
        appliquer_neons(objs, ACCENT, 3.0)
        camera(-35, 18, 40, (0.45, 0.55), (W, H_), visibles)
        rendre(os.path.join(rd, "lobby.png"))

    if "dos" in quels:                              # contrôle (non livré) : arrière 3/4 et dessus
        demonter_studio()
        regler_rendu(ech, transparent=False)
        monde((200, 214, 240), 0.9)
        eclairage_studio(c)
        appliquer_neons(objs, ACCENT, 3.0)
        camera(150, 25, 50, (0.6, 0.7), (W, H_), visibles)
        rendre(os.path.join(rd, "_dos.png"))
        camera(-20, 70, 50, (0.6, 0.7), (W, H_), visibles)
        rendre(os.path.join(rd, "_dessus.png"))

    if "icone" in quels:
        demonter_studio()
        regler_rendu(32 if RAPIDE else 160, transparent=True)
        monde((150, 156, 176), 0.45)
        eclairage_studio(c, cle=1.0, contour=1.3, appoint=0.7)
        appliquer_neons(objs, ACCENT, 3.0)
        camera(-35, 22, 35, (0.80, 0.80), (1024, 1024), visibles)
        brut = os.path.join(DOSSIER, "_icone_brute.png")
        rendre(brut)
        icone(brut, os.path.join(DOSSIER, "icone_%s.png" % ID))
    demonter_studio()


# =====================================================================================================  EXPORT + FICHE
def exporter_fbx(objs, chemin):
    vl = bpy.context.view_layer
    for o in bpy.context.scene.objects:
        o.select_set(False)
    liste = list(objs.values())
    for o in liste:
        o.select_set(True)
    vl.objects.active = liste[0]
    for o in liste:
        md = o.modifiers.new("Triangule", "TRIANGULATE")
        md.quad_method, md.ngon_method, md.keep_custom_normals = "FIXED", "CLIP", True
    bpy.ops.export_scene.fbx(filepath=chemin, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
                             mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    for o in liste:
        o.modifiers.remove(o.modifiers["Triangule"])
    print("   FBX", chemin, os.path.getsize(chemin), "octets")


def verifier_fbx(chemin):
    """réimporte le FBX et mesure la distance Charniere_A - Charniere_B"""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=chemin)
    neufs = [o for o in bpy.data.objects if o not in avant]
    pos = {}
    for o in neufs:
        if o.type == "MESH":
            ps = [o.matrix_world @ v.co for v in o.data.vertices]
            pos[o.name] = sum(ps, Vector()) / len(ps)
    d = None
    a = next((v for k, v in pos.items() if k.startswith("Marqueur_Charniere_A")), None)
    b = next((v for k, v in pos.items() if k.startswith("Marqueur_Charniere_B")), None)
    if a is not None and b is not None:
        d = (a - b).length
    noms = sorted(o.name for o in neufs)
    for o in neufs:
        bpy.data.objects.remove(o, do_unlink=True)
    return d, noms


def vers_roblox(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


ANIMATIONS = [
    {"piece": "Anim_Trefle_C", "pivot": "Marqueur_Pivot_Trefle_C", "axe_roblox": [0, 1, 0], "type": "rotation",
     "angle": 360, "duree": 8, "vitesse": 45, "moment": "attente", "va_et_vient": False, "suit": "Couvercle",
     "note": "le trèfle du médaillon tourne doucement sur lui-même (1 tour en 8 s), il suit le couvercle"},
    {"piece": "Anim_Anse", "pivot": "Marqueur_Pivot_Anse", "axe_roblox": [0, 1, 0], "type": "rotation",
     "angle": -100, "duree": 0.55, "moment": "ouverture", "va_et_vient": False, "suit": "Serrure",
     "note": "au saut du couvercle, l'anse du cadenas pivote autour de sa jambe gauche (la jambe libre part vers "
             "l'avant) pendant que le cadenas s'envole : il s'ouvre"},
    {"piece": "Anim_Breloque_G", "pivot": "Marqueur_Pivot_Breloque_G", "axe_roblox": [0, 0, -1], "type": "oscillation",
     "angle": BRELOQUE_ANGLE, "duree": BRELOQUE_DUREE, "phase": 0.0, "moment": "attente", "va_et_vient": True,
     "note": "v4 : la médaille porte-bonheur de la poignée gauche se balance doucement autour de la barre de prise "
             "(+-8 degrés, 2,6 s) ; elle suit le Corps"},
    {"piece": "Anim_Breloque_D", "pivot": "Marqueur_Pivot_Breloque_D", "axe_roblox": [0, 0, -1], "type": "oscillation",
     "angle": BRELOQUE_ANGLE, "duree": BRELOQUE_DUREE, "phase": 0.35, "moment": "attente", "va_et_vient": True,
     "note": "v4 : la médaille de la poignée droite, même balancement, décalé (phase 0,35) pour que ça vive"},
]

EFFETS = {
    "couleur_signature": list(SIGNATURE),
    "couleur_secondaire": list(SECONDAIRE),
    "eclats": [n for n, _ in ECLATS],
    "lueur": "Marqueur_Lueur",
    "jaillissement": "Marqueur_Jaillissement",
    "ambiance": "En attente : quelques petites paillettes vertes et crème qui montent doucement autour de la caisse, "
                "une lueur verte douce devant la face (Marqueur_Lueur) et une étincelle blanche de temps en temps sur "
                "l'acier (Marqueur_Eclat_*), pendant que les deux médailles se balancent. À l'ouverture : une gerbe de "
                "petits trèfles verts et de confettis crème qui jaillit du fond (Marqueur_Jaillissement) dans un rayon "
                "de lumière de la couleur de la rareté.",
}


def ecrire_fiche(objs, angle_libre, tex_s, verif, contacts):
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite_englobante(list(pieces.values()))
    tri = {n: triangles(o) for n, o in pieces.items()}
    mk = {n: list(sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
          for n, o in objs.items() if n.startswith("Marqueur")}
    A, B = Vector(CHARNIERE_A), Vector(CHARNIERE_B)
    roles = {
        "Corps": ("fixe (tout ce qui ne bouge pas)", None),
        "Couvercle": ("s'ouvre autour de la charnière (avec le moraillon et la lunette du médaillon)", None),
        "Serrure": ("saute à l'ouverture (corps du cadenas + écusson d'émail)", None),
        "Anim_Trefle_C": ("trèfle du médaillon (texturé) : tourne en attente", "Couvercle"),
        "Anim_Anse": ("anse du cadenas (texturée) : s'ouvre à l'ouverture", "Serrure"),
        "Anim_Breloque_G": ("médaille porte-bonheur de la poignée gauche + son anneau (texturée) : se balance en "
                            "attente (v4)", None),
        "Anim_Breloque_D": ("médaille porte-bonheur de la poignée droite + son anneau (texturée) : se balance en "
                            "attente (v4)", None),
        "Neon_Fente": ("Neon : liseré entre le corps et le couvercle", "Corps"),
        "Neon_Interieur": ("Neon : fond de la caisse (la lumière qui jaillit)", "Corps"),
        "Neon_Filet_C": ("Neon : liseré autour des planches du dessus", "Couvercle"),
        "Neon_Cabochon_C": ("Neon : cabochon au cœur du trèfle", "Couvercle"),
        "Neon_Serrure": ("Neon : trou de serrure lumineux. ATTRIBUT Suit = \"Serrure\" à poser sur la MeshPart "
                         "(sinon il reste en l'air quand le cadenas s'envole)", "Serrure"),
    }
    fiche = {
        "id": ID,
        "nom_jeu": NOM_JEU,
        "version": "v4 (2026-12-12) : même modèle que la v3 (silhouette, gabarit, pièces, charnière, marqueurs) ; "
                   "médailles porte-bonheur qui se balancent aux poignées, lunette tournée, matières repeintes, "
                   "6e point d'éclat",
        "unites": "1 unité Blender = 1 stud. Roblox (x, y, z) = Blender (x, z, -y) : l'avant de la caisse regarde +Z "
                  "dans Roblox (-Y dans Blender). Si l'import n'arrive pas à la bonne taille, multiplier par "
                  "taille_studs.x_largeur / largeur importée (contrôle : distance Charniere_A-Charniere_B).",
        "taille_studs": {"x_largeur": round(mx.x - mn.x, 3), "y_hauteur": round(mx.z - mn.z, 3),
                         "z_profondeur": round(mx.y - mn.y, 3)},
        "pieces": {},
        "marqueurs_blender": {n: [round(x, 4) for x in p] for n, p in mk.items()},
        "marqueurs_roblox": {n: vers_roblox(p) for n, p in mk.items()},
        "charniere": {
            "axe": "Marqueur_Charniere_A -> Marqueur_Charniere_B",
            "axe_roblox": vers_roblox(list((B - A).normalized())),
            "distance_A_B_studs": round((B - A).length, 3),
            "ouverture": "rotation POSITIVE (main droite) autour de l'axe A -> B, pivot = Marqueur_Charniere_A : "
                         "le bord avant du couvercle monte puis part vers l'arrière. Roblox : "
                         "pivot = CFrame.new(A.Position) ; couvercle.CFrame = pivot * CFrame.fromAxisAngle("
                         "(B.Position - A.Position).Unit, math.rad(angle)) * pivot:Inverse() * couvercleFerme",
            "angle_rendu_ouverte_deg": 110,
            "angle_max_sans_collision_deg": angle_libre,
            "pieces_qui_tournent": [n for n in pieces if suit_couvercle(n)],
        },
        "serrure": "cadenas d'acier trapu (écusson d'émail vert + trou de serrure lumineux Neon_Serrure) dont l'anse "
                   "(Anim_Anse) passe dans le piton du moraillon (sur le Couvercle) : il saute et s'ouvre avant que le "
                   "couvercle s'ouvre. Pièces qui suivent la Serrure : Anim_Anse (champ « suit » de son animation) "
                   "et Neon_Serrure (attribut Suit = \"Serrure\").",
        "animations": ANIMATIONS,
        "effets": EFFETS,
        "textures": {"Couleur": "%s_Couleur.png" % ID, "Normale": "%s_Normale.png" % ID,
                     "Rugosite": "%s_Rugosite.png" % ID, "Metal": "%s_Metal.png" % ID,
                     "sur": list(NOMS_TEX),
                     "note": "un seul atlas 1024 pour les 7 pièces texturées (SurfaceAppearance identique) ; normale "
                             "tangente OpenGL (Y+) ; Metal <= 0,22 partout (acier 0,15, tranche de l'émail 0,22) ; les Neon_* n'ont pas de texture",
                     "studs_par_pixel": round(tex_s, 4)},
        "accent_vitrine": list(ACCENT),
        "triangles_total": sum(tri.values()),
        "contacts_caisse_fermee": contacts,
        "controle_fbx": {"distance_A_B_reimport": round(verif[0], 4) if verif[0] else None, "objets": verif[1]},
    }
    for n, o in pieces.items():
        role, suit = roles.get(n, ("?", None))
        e = {"triangles": tri[n], "role": role}
        if suit:
            e["suit"] = suit
        pmn, pmx, _ = boite_englobante([o])
        e["centre_blender"] = [round(x, 3) for x in (pmn + pmx) / 2]
        fiche["pieces"][n] = e
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    return fiche


def sauver_pour_direct(objs, chemin):
    """.blend à part (scratchpad) avec la version finale texturée, objets renommés CV4_Starter_V4_* : le direct
    l'ajoute à la scène du user avec charger_final() (sans toucher au contexte)"""
    mc = mat_cuit(PRE + "V4_Caisse", DOSSIER, ID, PRE + "V4_")
    for n, o in objs.items():
        if n in NOMS_TEX:
            o.data.materials.clear()
            o.data.materials.append(mc)
        elif n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon_rendu("V4_Neon", ACCENT, 3.0))
        o.name = PRE + "V4_" + n
        o.data.name = PRE + "V4_" + n
    bpy.ops.wm.save_as_mainfile(filepath=chemin, copy=True)
    print("   .blend du direct :", chemin)


# =====================================================================================================  PRINCIPAL
def principal():
    t0 = time.time()
    quels = ["vitrine", "comparaison", "sombre", "ouverte", "gros_plan", "lobby", "icone"]
    for a in ARGS:
        if a.startswith("--rendus="):
            quels = a.split("=", 1)[1].split(",")
    if "--sans-rendu" in ARGS:
        quels = []
    sc = bpy.context.scene
    for o in list(bpy.data.objects):                  # fichier d'usine : cube, caméra, lampe
        bpy.data.objects.remove(o, do_unlink=True)
    sc.name = SCENE
    sc.world = bpy.data.worlds.new(PRE + "Monde")
    A = construire(SCENE, appliquer=True)
    objs = assembler(A)
    for n, o in objs.items():
        if not n.startswith("Marqueur"):
            print("   %-16s %6d triangles" % (n, triangles(o)))
    total = sum(triangles(o) for n, o in objs.items() if not n.startswith("Marqueur"))
    print("   TOTAL %d triangles (budget 9000)" % total)
    noms_tex = NOMS_TEX
    tex = [objs[n] for n in noms_tex]
    uv_atlas(tex)
    s = taille_texel(tex)
    print("   texel : %.4f stud/px (%.0f px/stud)" % (s, 1 / s))
    mn, mx, _ = boite_englobante([o for n, o in objs.items() if not n.startswith("Marqueur")])
    groupes = [[objs["Serrure"], objs["Anim_Anse"], objs["Neon_Serrure"]],
               [objs["Couvercle"], objs["Neon_Filet_C"], objs["Neon_Cabochon_C"]],
               [objs["Anim_Trefle_C"]], [objs["Anim_Breloque_G"]], [objs["Anim_Breloque_D"]]]
    D = cuire_donnees(tex, groupes)
    C, R, M, Nrm = peindre(D, s, mx.z - mn.z)
    texture_png(os.path.join(DOSSIER, ID + "_Couleur.png"), C)
    texture_png(os.path.join(DOSSIER, ID + "_Rugosite.png"), np.repeat(R[..., None], 3, -1))
    texture_png(os.path.join(DOSSIER, ID + "_Metal.png"), np.repeat(M[..., None], 3, -1))
    texture_png(os.path.join(DOSSIER, ID + "_Normale.png"), Nrm)
    print("   métal max %.3f" % float(M.max()))
    mc = mat_cuit(PRE + "Caisse")
    for n in noms_tex:
        objs[n].data.materials.clear()
        objs[n].data.materials.append(mc)
    for n, o in objs.items():
        if n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon_rendu("Neon", ACCENT, 4.0))
    angle = angle_max_libre(objs)
    print("   ouverture libre jusqu'à %d°" % angle)
    contacts = collisions_fermee(objs)
    print("   contacts caisse fermée :", contacts)
    print("   taille : %.3f x %.3f x %.3f (l x h x p)" % (mx.x - mn.x, mx.z - mn.z, mx.y - mn.y))
    if not RAPIDE:
        fbx = os.path.join(DOSSIER, "Caisse_%s.fbx" % ID)
        exporter_fbx(objs, fbx)
        verif = verifier_fbx(fbx)
        print("   réimport FBX : A-B = %s ; objets %s" % (verif[0], verif[1]))
        ecrire_fiche(objs, angle, s, verif, contacts)
    rendus(objs, quels)
    if not RAPIDE and "--sans-direct" not in ARGS:
        sauver_pour_direct(objs, BLEND_DIRECT)
    print("STARTER v4 fini en %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    principal()
