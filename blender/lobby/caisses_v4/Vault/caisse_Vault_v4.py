# -*- coding: utf-8 -*-
"""
SIXSHOT REVOLVERS -- LEGEND VAULT v4 (mission LOBBY v4, 2026-12-12) : même modèle que la v3, encore plus belle.
Contrats : docs/lobby_v4/CONTRAT_CAISSES_V4.md (+ docs/lobby_v3/CONTRAT_CAISSES_V3.md, docs/lobby_v2/REGLES_BLENDER.md).
Base v3 : blender/lobby/caisses_v3/Vault/caisse_Vault_v3.py (même silhouette, mêmes pièces, même charnière, mêmes
marqueurs ; le code du jeu marche sans changement).

Coffre-fort légendaire orange + or. Ce que la v4 ajoute à la v3 :
  - netteté : faces cachées retirées (dessous, dos des pièces posées), atlas UV repacké bien plus serré : beaucoup
    plus de pixels par stud partout (la v3 n'utilisait que 41 % de l'atlas) ; arêtes claires plus fines ;
  - matières : or « bijou » repris (point d'éclat or pâle, plus de taches blanches ; bandes dorées moulurées à double
    filet), occlusion cuite sur deux échelles (contact net + ombre douce), laque orange plus profonde avec une gloire
    de rayons derrière la porte, bagues d'or peintes sur les colonnes, gâches bordées d'or, porte d'émail à index d'or
    façon cadran de montre, lunette gravée, soleil gravé sur le panneau arrière, moraillons ciselés ;
  - détails : couronne-soleil refaite (anneau bombé + 16 rayons taillés à arête vive) ;
  - vie : la couronne tourne ET lévite doucement ; un dernier tour rapide à l'ouverture ;
  - effets : 2 points d'éclat de plus (coins avant du socle) ;
  - corrections de fond : cuisson SANS marge (en v3, les marges d'une pièce écrasaient les texels d'une autre :
    taches claires, coutures aux coins du socle / de la ceinture), peinture en 2048 réduite en 1024 (pas
    d'escaliers), relief de la carte de normales calculé sur la vraie distance entre texels.
  - rendus de contrôle (pas livrés) : --rendus=coin,porte,dos

DIRECT (Blender du user, scène CV4_Vault, construction + matériaux d'aperçu, aucun opérateur) :
    p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\lobby\\caisses_v4\\Vault\\caisse_Vault_v4.py"
    G = {"__name__": "direct"}; exec(compile(open(p, encoding="utf-8").read(), p, "exec"), G)
    G["construire"]("CV4_Vault", jusqua=5)          # étapes 1..5 : on peut monter la caisse étape par étape
    G["charger_apercu"]("CV4_Vault")                 # puis : maillages finaux texturés (Vault_v4_apercu.blend)
HEADLESS (tout : construction, UV, cuisson, textures, FBX, fiche, rendus, icône, comparaison) :
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce script> -- [options]
    options : --rapide (rendus d'essai, pas de FBX/fiche) ; --sans-rendus ; --rendus=vitrine,icone,... (liste) ;
              --cache (reprend la cuisson précédente si les maillages n'ont pas changé)

Unités : 1 unité Blender = 1 stud. Avant = -Y, haut = +Z ; Roblox (x, y, z) = Blender (x, z, -y).
"""
import bpy
import bmesh
import math
import os
import sys
import json
import time
import struct
import zlib
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

ID = "Vault"
NOM_JEU = "LEGEND VAULT"
SCENE = "CV4_Vault"
PRE = "CV4_Vault_"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v4\Vault"
V3_FBX = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v3\Vault\Caisse_Vault.fbx"
VERSION = "v4 (lobby v4, 2026-12-12) : même modèle que la v3, netteté / matières / couronne / vie poussées"
HEADLESS = bpy.app.background
RES = 1024
SUR = 2                          # v4 : cuisson + peinture en 2048 puis réduction 2x2 -> 1024 : traits fins sans
RES_C = RES * SUR                # crénelage (sur-échantillonnage x4)
ECH = 12.0                       # cartes de position cuites : [-6, 6] studs -> [0, 1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS
SOL_REFLET = "--sol-reflet" in ARGS
# lampes du studio vues dans les reflets (test : --sans-reflet=Appoint,Dessus)
SANS_REFLET = next((a.split("=", 1)[1].split(",") for a in ARGS if a.startswith("--sans-reflet=")), [])
ENCRE = (30, 22, 34)
ACCENT = (255, 165, 40)          # LEGENDARY
NEON_VITRINE = (255, 160, 30)    # néon des vitrines : orange doré bien saturé (sinon la gemme sort blanche)

# ------------------------------------------------------------------------------------------------ DIMENSIONS
NS = 4                           # segments par coin arrondi
X, Y, R = 2.04, 1.42, 0.40       # corps : demi-largeur, demi-profondeur, rayon des coins (vue de dessus)
Z_SOCLE = 0.34                   # haut du socle doré
HC = 2.32                        # haut du corps (dessus de la ceinture dorée)
GAP = 0.06
HL = HC + GAP                    # dessous du couvercle
Z_COUV = 2.86                    # dessus de la dalle du couvercle (avant le plateau)
T_PAROI = 0.30                   # épaisseur des parois (cavité)
Z_FOND = 0.62                    # fond de la cavité
ZC_PORTE = 1.23                  # centre de la porte ronde
X_MORA = 1.24                    # moraillons, sangles et charnières sont alignés sur x = +-1.24
AXE_Y, AXE_Z = Y + 0.22, HC + GAP / 2
# v3 : nouveaux détails
Z_CABO = 1.20                    # cabochons des colonnes (entre les 2 boulons 0.74 / 1.66)
ZM = Z_COUV + 0.1                # dessous du médaillon du couvercle (dessus du plateau)
Z_MED = ZM + 0.12                # dessus du médaillon (la couronne-soleil y tourne)
ZC_ECU = 2.60                    # centre de l'écusson du couvercle
ECU = dict(w=0.28, zt=ZC_ECU + 0.24, zs=ZC_ECU + 0.0, zp=ZC_ECU - 0.24)   # écu (x, z) : 0,56 x 0,48 stud
ZC_GEMME_ECU = ZC_ECU + 0.04
Y_ECU = -(Y + 0.18)              # face avant de l'écusson (0.08 devant la bande dorée du couvercle, -Y-0.1)

# ------------------------------------------------------------------------------------------------ OUTILS
def lin(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def c01(c):
    return np.array(c[:3], np.float32) / 255.0


def nom_obj(piece):
    """headless : noms nus (exportés tels quels) ; direct : préfixés (le Blender du user est partagé)"""
    return piece if HEADLESS else PRE + piece


PIECES = {}          # pièce -> [bmesh accumulé, [zones], lisse(bool)]
MATS = {}            # zone -> matériau
ETAT = {"sc": None, "coll": None}

# couleurs d'aperçu (direct) ; les vraies couleurs sont peintes en headless (SPECS)
APERCU = {
    "Orange": ((255, 122, 14), 0.22, 0.0), "Orange_C": ((255, 132, 20), 0.22, 0.0),
    "Orange_Fonce": ((226, 62, 12), 0.4, 0.0),
    "Or": ((252, 182, 34), 0.2, 0.3), "Or_Clair": ((255, 214, 80), 0.18, 0.3),
    "Or_Cadran": ((250, 182, 40), 0.22, 0.3), "Or_Couronne": ((255, 196, 50), 0.18, 0.3),
    "Or_Ecusson": ((252, 182, 34), 0.2, 0.3), "Sombre": ((56, 38, 132), 0.2, 0.0),
    "Dessous": ((40, 28, 40), 0.8, 0.0), "Interieur": ((120, 54, 170), 0.8, 0.0),
    "Dessous_C": ((120, 54, 170), 0.8, 0.0),
    # v4 : zones à part (peinture / place dans l'atlas propres)
    "Or_Bande": ((252, 182, 34), 0.2, 0.3), "Or_Lunette": ((252, 182, 34), 0.2, 0.3),
    "Or_Moraillon": ((252, 182, 34), 0.2, 0.3), "Or_Rayons": ((255, 200, 60), 0.18, 0.3),
    "Orange_Plateau": ((255, 140, 28), 0.22, 0.0),
}


def materiau(zone):
    if zone in MATS:
        return MATS[zone]
    nom = PRE + "Z_" + zone
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if zone.startswith("Neon_"):
        c = lin(ACCENT)
        b.inputs["Base Color"].default_value = c
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = 3.0
        b.inputs["Roughness"].default_value = 0.3
    else:
        col, rg, mt = APERCU.get(zone, ((255, 0, 255), 0.5, 0.0))
        b.inputs["Base Color"].default_value = lin(col)
        b.inputs["Roughness"].default_value = rg
        b.inputs["Metallic"].default_value = mt
    m.diffuse_color = lin(APERCU.get(zone, (ACCENT, 0, 0))[0]) if not zone.startswith("Neon_") else lin(ACCENT)
    MATS[zone] = m
    return m


# ------------------------------------------------------------------------------------------- géométrie (bmesh)
def _pt(p, a, axe):
    if axe == "z":
        return (p[0], p[1], a)
    if axe == "x":
        return (a, p[0], p[1])
    return (p[0], a, p[1])                          # axe "y" : profil dans (x, z)


def rrect(x, y, r, n=NS, cx=0.0, cy=0.0):
    """rectangle aux coins arrondis (CCW), 4 (n+1) points"""
    r = max(r, 0.004)
    pts = []
    for ccx, ccy, a0 in ((x - r, -(y - r), -90), (x - r, y - r, 0), (-(x - r), y - r, 90), (-(x - r), -(y - r), 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + ccx + r * math.cos(a), cy + ccy + r * math.sin(a)))
    return pts


def d_rr(p, x=X, y=Y, r=R):
    """distance (signée, > 0 dehors) du point p (x, y) au rectangle arrondi de base du corps"""
    qx, qy = abs(p[0]) - (x - r), abs(p[1]) - (y - r)
    return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r


def dehors(e, d=0.03):
    return all(d_rr(v.co) > d for v in e.verts)


def vertical(e):
    a, b = e.verts
    return abs(a.co.z - b.co.z) > 1e-4 and abs(a.co.x - b.co.x) < 1e-4 and abs(a.co.y - b.co.y) < 1e-4


def cercle(r, n, cx=0.0, cy=0.0, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n)) for k in range(n)]


def bm_prisme(profil, a0, a1, axe="z", cap0=True, cap1=True):
    """prisme de profil 2D entre a0 et a1 ; v4 : cap0 / cap1 = False retire le bouchon côté a0 / a1 (caché)"""
    bm = bmesh.new()
    bas = [bm.verts.new(_pt(p, a0, axe)) for p in profil]
    haut = [bm.verts.new(_pt(p, a1, axe)) for p in profil]
    n = len(profil)
    if cap0:
        bm.faces.new(list(reversed(bas)))
    if cap1:
        bm.faces.new(haut)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    if cap0 and cap1:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    else:
        _normales_dehors(bm, profil, a0, a1, axe)
    return bm


def _normales_dehors(bm, profil, a0, a1, axe):
    """recalc_face_normals se trompe sur un volume ouvert : on oriente chaque face vers l'extérieur du prisme
    (bouchons : selon l'axe ; flancs : en s'éloignant du centre du profil)"""
    k = {"z": 2, "x": 0, "y": 1}[axe]
    cx = sum(p[0] for p in profil) / len(profil)
    cy = sum(p[1] for p in profil) / len(profil)
    c3 = Vector(_pt((cx, cy), (a0 + a1) / 2, axe))
    bm.normal_update()
    for f in bm.faces:
        n = f.normal
        m = f.calc_center_median()
        if abs(n[k]) > 0.99 and len(f.verts) > 2 and all(abs(v.co[k] - m[k]) < 1e-6 for v in f.verts):
            dehors = 1.0 if (m[k] - c3[k]) * n[k] > 0 else -1.0
        else:
            d = m - c3
            d[k] = 0.0
            dehors = 1.0 if d.dot(n) > 0 else -1.0
        if dehors < 0:
            f.normal_flip()
    bm.normal_update()


def bm_bande(ext, intr, a0, a1, axe="z", ferme=False, sans0=False, sans1=False, sans_int=False):
    """volume entre deux polylignes (même nombre de points) extrudé de a0 à a1 ; ferme = anneau ; v4 : sans0 / sans1
    = pas de face plate côté a0 / a1, sans_int = pas de paroi intérieure (posées contre une surface, jamais vues)"""
    bm = bmesh.new()
    n = len(ext)
    eb = [bm.verts.new(_pt(p, a0, axe)) for p in ext]
    eh = [bm.verts.new(_pt(p, a1, axe)) for p in ext]
    ib = [bm.verts.new(_pt(p, a0, axe)) for p in intr]
    ih = [bm.verts.new(_pt(p, a1, axe)) for p in intr]
    m = n if ferme else n - 1
    for i in range(m):
        j = (i + 1) % n
        bm.faces.new((eb[i], eb[j], eh[j], eh[i]))
        if not sans_int:
            bm.faces.new((ih[i], ih[j], ib[j], ib[i]))
        if not sans1:
            bm.faces.new((eh[i], eh[j], ih[j], ih[i]))
        if not sans0:
            bm.faces.new((ib[i], ib[j], eb[j], eb[i]))
    if not ferme:
        bm.faces.new((eb[0], eh[0], ih[0], ib[0]))
        bm.faces.new((eb[-1], ib[-1], ih[-1], eh[-1]))
    for v in list(bm.verts):
        if not v.link_faces:
            bm.verts.remove(v)
    if sans0 or sans1 or sans_int:
        # volume ouvert : orientation donnée par la construction (sens des polylignes) ; on vérifie avec la face du
        # dehors : elle doit regarder loin de la polyligne intérieure
        bm.normal_update()
        bm.faces.ensure_lookup_table()
        f0 = bm.faces[0]
        mi = sum((Vector(_pt(p, (a0 + a1) / 2, axe)) for p in intr), Vector()) / len(intr)
        me = f0.calc_center_median()
        if (me - mi).dot(f0.normal) < 0:
            for f in bm.faces:
                f.normal_flip()
        bm.normal_update()
    else:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_anneau(ext, intr, a0, a1, axe="z", sans0=False, sans1=False, sans_int=False):
    return bm_bande(ext, intr, a0, a1, axe, ferme=True, sans0=sans0, sans1=sans1, sans_int=sans_int)


def bm_coque(profil, inner, z0, z1, fond=True, rebord=True, droits=None):
    """corps ouvert : murs extérieurs + fond + rebord jusqu'au profil intérieur ; v4 : fond (dans le socle) et rebord
    (sous la ceinture) sont cachés : fond=False, rebord=False ; droits = n : seulement les murs droits d'un rrect à n
    segments par coin (les murs arrondis des coins sont cachés derrière les colonnes)"""
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    vi = [bm.verts.new((x, y, z1)) for x, y in inner]
    if fond:
        bm.faces.new(list(reversed(vb)))
    for i in range(n):
        j = (i + 1) % n
        if droits is None or i % (droits + 1) == droits:
            bm.faces.new((vb[i], vb[j], vh[j], vh[i]))
        if rebord:
            bm.faces.new((vh[i], vh[j], vi[j], vi[i]))
    for v in list(bm.verts):
        if not v.link_faces:
            bm.verts.remove(v)
    return bm


def bm_dalle(ext, trou, z0, z1):
    """v4 : dalle du couvercle : dessous plein, flancs, dessus en ANNEAU (le milieu est caché sous le plateau) ;
    ext et trou = rrect de même nombre de points"""
    bm = bmesh.new()
    vb = [bm.verts.new((x, y, z0)) for x, y in ext]
    vh = [bm.verts.new((x, y, z1)) for x, y in ext]
    vt = [bm.verts.new((x, y, z1)) for x, y in trou]
    n = len(ext)
    bm.faces.new(list(reversed(vb)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[i], vb[j], vh[j], vh[i]))
        bm.faces.new((vh[i], vh[j], vt[j], vt[i]))
    bm.normal_update()
    return bm


def bm_cuve(profil, z0, z1):
    """murs intérieurs, normales vers l'intérieur de la cavité"""
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[j], vb[i], vh[i], vh[j]))
    return bm


def bm_cyl(c, axe, r, L, n=12, r2=None, cap0=True, cap1=True):
    """cylindre (ou tronc de cône) centré en c le long de axe ; v4 : cap0 / cap1 = False retire le bouchon côté
    -axe / +axe (enfoncé dans une autre pièce : jamais vu)"""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r,
                          radius2=r if r2 is None else r2, depth=L)
    bm.normal_update()
    retirer = [f for f in bm.faces if (not cap0 and f.normal.z < -0.99) or (not cap1 and f.normal.z > 0.99)]
    if retirer:
        bmesh.ops.delete(bm, geom=retirer, context="FACES_ONLY")
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axe).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot, verts=bm.verts)
    bm.normal_update()
    return bm


def bm_sphere(c, r, u=10, v=6, ech=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    for x in bm.verts:
        x.co = Vector((x.co.x * ech[0], x.co.y * ech[1], x.co.z * ech[2])) + Vector(c)
    return bm


def bm_bouton(c, axe, r, h, n=8, seg=2):
    """tête de boulon bombée posée sur la surface (c = point de la surface, axe = normale)"""
    a = Vector(axe).normalized()
    bm = bm_cyl(Vector(c) + a * (h / 2 - 0.01), a, r, h + 0.02, n, cap0=False)      # v4 : dessous enfoncé : retiré
    haut = [e for e in bm.edges if all((v.co - Vector(c)).dot(a) > h * 0.98 for v in e.verts)]
    bm.normal_update()
    bmesh.ops.bevel(bm, geom=haut, offset=min(r * 0.62, h * 0.9), offset_type="OFFSET", segments=seg, profile=0.5,
                    affect="EDGES", clamp_overlap=True)
    return bm


def bm_gemme(c, axe, r, h_haut, h_bas, n=8):
    """gemme taillée : table, couronne, rondiste, culasse en pointe (facettes nettes)"""
    a = Vector(axe).normalized()
    t1 = a.orthogonal().normalized()
    t2 = a.cross(t1)
    bm = bmesh.new()
    C = Vector(c)

    def anneau(rr, h, dec):
        return [bm.verts.new(C + a * h + (t1 * math.cos(2 * math.pi * (i + dec) / n) +
                                          t2 * math.sin(2 * math.pi * (i + dec) / n)) * rr) for i in range(n)]
    table = anneau(r * 0.55, h_haut, 0.5)
    cour = anneau(r * 0.86, h_haut * 0.55, 0.0)
    rond = anneau(r, 0.0, 0.5)
    pointe = bm.verts.new(C - a * h_bas)
    bm.faces.new(table)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((cour[i], cour[j], table[i]))
        bm.faces.new((table[i], cour[j], table[j]))
        bm.faces.new((rond[i], cour[j], cour[i]))
        bm.faces.new((rond[i], rond[(i + 1) % n], cour[(i + 1) % n]))
        bm.faces.new((rond[(i + 1) % n], rond[i], pointe))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_cabochon(c, axe, r, h, u=10, v=4):
    """cabochon (demi-ellipsoïde lisse) : base ronde de rayon r posée en c, bombé de h le long de axe ; le dessous
    plat est un peu enfoncé dans le chaton"""
    a = Vector(axe).normalized()
    bm = bmesh.new()
    anneaux = [[bm.verts.new((math.cos(2 * math.pi * i / u), math.sin(2 * math.pi * i / u), -0.4)) for i in range(u)]]
    for k in range(v):                                  # jupe cachée (z = -0.4) puis dôme de l'équateur au sommet
        phi = math.radians(90.0 * k / v)
        anneaux.append([bm.verts.new((math.cos(phi) * math.cos(2 * math.pi * i / u),
                                      math.cos(phi) * math.sin(2 * math.pi * i / u), math.sin(phi))) for i in range(u)])
    pole = bm.verts.new((0, 0, 1))
    # v4 : pas de fond (la jupe est enfoncée dans le chaton / l'écu : jamais vue)
    for A, B in zip(anneaux[:-1], anneaux[1:]):
        for i in range(u):
            j = (i + 1) % u
            bm.faces.new((A[i], A[j], B[j], B[i]))
    for i in range(u):
        bm.faces.new((anneaux[-1][i], anneaux[-1][(i + 1) % u], pole))
    rot = Vector((0, 0, 1)).rotation_difference(a).to_matrix().to_4x4()
    S = Matrix.Diagonal((r, r, h, 1.0))
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot @ S, verts=bm.verts)
    bm.normal_update()                  # surface ouverte : l'ordre des sommets donne déjà des normales vers le dehors
    return bm


ECU_BOMBE = 0.065                # le haut de l'écu est bombé (plus haut au milieu)


def profil_ecusson(w, zt, zs, zp, n=6):
    """écu (x, z) : haut bombé (zt au milieu, zt - ECU_BOMBE aux coins), flancs droits jusqu'à zs, puis pointe
    parabolique en zp"""
    droite = [(w * k / 4, zt - ECU_BOMBE * (k / 4) ** 2) for k in range(5)]
    for k in range(1, n + 1):
        t = k / n
        droite.append((w * (1 - t * t), zs - (zs - zp) * t))
    gauche = [(-x, z) for x, z in reversed(droite[1:-1])]
    return droite + gauche                             # sens horaire vu de face (bm_prisme recalcule les normales)


def demi_largeur_ecusson(z, w, zt, zs, zp):
    """numpy : demi-largeur de l'écu à la hauteur z (0 en dehors)"""
    t = np.clip((zs - z) / (zs - zp), 0, 1)
    hw = np.where(z > zs, w, w * (1 - t * t))
    return np.where((z > zt) | (z < zp), 0.0, hw)


def bm_tube(pts, r, n=8, bouts=True):
    """tube de section ronde le long d'une polyligne (repère transporté : pas de torsion)"""
    P = [Vector(p) for p in pts]
    bm = bmesh.new()
    anneaux = []
    ref = None
    for i in range(len(P)):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if ref is None:
            ref = t.orthogonal().normalized()
        else:
            ref = (ref - t * ref.dot(t)).normalized()
        b = t.cross(ref)
        anneaux.append([bm.verts.new(P[i] + (ref * math.cos(2 * math.pi * j / n) +
                                              b * math.sin(2 * math.pi * j / n)) * r) for j in range(n)])
    for i in range(len(P) - 1):
        a, b2 = anneaux[i], anneaux[i + 1]
        for j in range(n):
            bm.faces.new((a[j], a[(j + 1) % n], b2[(j + 1) % n], b2[j]))
    if bouts:
        bm.faces.new(list(reversed(anneaux[0])))
        bm.faces.new(anneaux[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    else:
        bm.normal_update()          # v4 : bouts enfoncés (retirés) ; l'ordre des sommets donne des normales dehors
    return bm


def arc_pts(c, rr, a0, a1, n):
    return [(c[0] + rr * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             c[1] + rr * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def coin_arrondi(x, y, r, e, ti, w, sx, sy, n=NS):
    """polylignes (ext, int) d'une colonne d'angle qui épouse le coin arrondi (sx, sy) + 2 ailes de longueur w"""
    cx, cy = sx * (x - r), sy * (y - r)
    a0 = {(1, -1): -90, (1, 1): 0, (-1, 1): 90, (-1, -1): 180}[(sx, sy)]

    def arc(d):
        return [Vector((cx + (r + d) * math.cos(math.radians(a0 + 90.0 * k / n)),
                        cy + (r + d) * math.sin(math.radians(a0 + 90.0 * k / n)))) for k in range(n + 1)]
    t0 = Vector((-math.sin(math.radians(a0)), math.cos(math.radians(a0))))
    t1 = Vector((-math.sin(math.radians(a0 + 90)), math.cos(math.radians(a0 + 90))))
    ae, ai = arc(e), arc(-ti)
    ext = [ae[0] - t0 * w] + ae + [ae[-1] + t1 * w]
    intr = [ai[0] - t0 * w] + ai + [ai[-1] + t1 * w]
    return [(p.x, p.y) for p in ext], [(p.x, p.y) for p in intr]


def biseau(bm, largeur, seg=3, angle=50, filtre=None):
    """biseau arrondi sur les arêtes vives (angle > angle°) choisies"""
    bm.normal_update()
    ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(angle)
          and (filtre is None or filtre(e))]
    if ed:
        bmesh.ops.bevel(bm, geom=ed, offset=largeur, offset_type="OFFSET", segments=seg, profile=0.5,
                        affect="EDGES", clamp_overlap=True)
    bm.normal_update()
    return bm


def ajouter(piece, bm, zone, bis=0.0, seg=3, angle=50, filtre=None, zones_faces=None, lisse=True):
    """ajoute une partie à la pièce « piece » (bmesh accumulé), biseau et zones (matériaux) compris"""
    if bis > 0:
        biseau(bm, bis, seg, angle, filtre)
    bm.normal_update()
    if piece not in PIECES:
        PIECES[piece] = [bmesh.new(), [], lisse]
    acc, zones, _ = PIECES[piece]
    vm = {}
    for v in bm.verts:
        vm[v] = acc.verts.new(v.co)
    for f in bm.faces:
        z = (zones_faces(f) if zones_faces else None) or zone
        if z not in zones:
            zones.append(z)
        nf = acc.faces.new([vm[v] for v in f.verts])
        nf.material_index = zones.index(z)
        nf.smooth = lisse
    bm.free()


ZONES_VIVES = ("Or_Rayons",)       # v4 : facettes taillées : toutes leurs arêtes restent vives (bijou)


def normales_ponderees(me, angle=50.0, vifs=()):
    """normales « pondérées par l'aire » (comme le modificateur WeightedNormal, sans contexte) : les grandes faces
    restent plates, les biseaux s'arrondissent ; arêtes > angle = vives ; v4 : faces des matériaux d'indice « vifs »
    = facettes plates (arêtes toujours vives)"""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bm.normal_update()
    seuil = math.cos(math.radians(angle))
    lisse = {}
    for e in bm.edges:
        lf = e.link_faces
        lisse[e.index] = (len(lf) == 2 and lf[0].normal.dot(lf[1].normal) > seuil
                          and lf[0].material_index not in vifs and lf[1].material_index not in vifs)
    table = {}
    for v in bm.verts:
        fs = list(v.link_faces)
        if not fs:
            continue
        par = {f.index: f.index for f in fs}

        def tr(a):
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a
        for e in v.link_edges:
            if lisse[e.index]:
                f1, f2 = e.link_faces
                a, b = tr(f1.index), tr(f2.index)
                if a != b:
                    par[a] = b
        somme = {}
        for f in fs:
            g = tr(f.index)
            somme[g] = somme.get(g, Vector()) + f.normal * max(f.calc_area(), 1e-7)
        for f in fs:
            n = somme[tr(f.index)]
            table[(f.index, v.index)] = n.normalized() if n.length > 1e-12 else f.normal.copy()
    bm.free()
    nl = [None] * len(me.loops)
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            nl[li] = table[(p.index, vi)]
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set(nl)


def plates(me):
    me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))


def finir_pieces():
    sc, coll = ETAT["sc"], ETAT["coll"]
    objs = {}
    for piece, (bm, zones, lisse) in PIECES.items():
        bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
        nom = nom_obj(piece)
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        for z in zones:
            me.materials.append(materiau(z))
        if lisse:
            normales_ponderees(me, vifs={i for i, z in enumerate(zones) if z in ZONES_VIVES})
        else:
            plates(me)
        o = bpy.data.objects.new(nom, me)
        coll.objects.link(o)
        objs[piece] = o
    PIECES.clear()
    return objs


def marqueur(nom, pos):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.1)
    me = bpy.data.meshes.new(nom_obj(nom))
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.get(PRE + "Marqueur") or bpy.data.materials.new(PRE + "Marqueur")
    me.materials.append(m)
    me.transform(Matrix.Translation(Vector(pos)))
    o = bpy.data.objects.new(nom_obj(nom), me)
    ETAT["coll"].objects.link(o)
    o.hide_render = True
    return o


def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# ------------------------------------------------------------------------------------------------ SCÈNE
def scene_vault(nom):
    if HEADLESS:
        sc = bpy.context.scene
        sc.name = nom
    else:
        sc = bpy.data.scenes.get(nom) or bpy.data.scenes.new(nom)
    coll = bpy.data.collections.get(nom)
    if coll is None:
        coll = bpy.data.collections.new(nom)
    if coll.name not in sc.collection.children:
        sc.collection.children.link(coll)
    sc.unit_settings.scale_length = 1.0
    ETAT["sc"], ETAT["coll"] = sc, coll
    return sc, coll


def vider(coll):
    """supprime seulement MES objets (ceux de ma collection) et leurs maillages"""
    for o in list(coll.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    for me in list(bpy.data.meshes):
        if me.users == 0 and (me.name.startswith(PRE) or HEADLESS):
            bpy.data.meshes.remove(me)


# ===================================================================================================  LA CAISSE
def etape_corps():
    """1. socle d'or massif, corps orange (coque + cavité), fond lumineux"""
    prof = rrect(X, Y, R)
    cav = rrect(X - T_PAROI, Y - T_PAROI, R - T_PAROI + 0.04)

    def dessous(f):
        return "Dessous" if f.normal.z < -0.9 else None
    # socle : dalle dorée plus large, gros arrondi sur le dessus ; v4 : le dessus est un anneau (le milieu est caché
    # sous la coque : il gâchait 11 studs² d'atlas), sans paroi intérieure ; dessous plein à part
    socle = bm_anneau(rrect(X + 0.13, Y + 0.13, R + 0.13), rrect(X - 0.1, Y - 0.1, R - 0.1), 0.0, Z_SOCLE,
                      sans0=True, sans_int=True)
    ajouter("Corps", socle, "Or", 0.11, 3, filtre=lambda e: min(v.co.z for v in e.verts) > Z_SOCLE - 0.01
            and dehors(e, 0.06))
    fond = bmesh.new()
    fond.faces.new([fond.verts.new((x, y, 0.0)) for x, y in reversed(rrect(X + 0.13, Y + 0.13, R + 0.13))])
    fond.normal_update()
    ajouter("Corps", fond, "Dessous", 0.0)
    # coque orange (v4 : sans le fond, caché dans le socle, ni le rebord, caché sous la ceinture, ni les murs des
    # coins, cachés derrière les colonnes)
    ajouter("Corps", bm_coque(prof, cav, Z_SOCLE - 0.04, HC - 0.03, fond=False, rebord=False, droits=NS), "Orange", 0.0)
    # parois de la cavité + fond lumineux
    ajouter("Corps", bm_cuve(cav, Z_FOND, HC - 0.2), "Interieur", 0.0)
    ajouter("Neon_Interieur", bm_prisme(cav, Z_FOND - 0.04, Z_FOND, "z", cap0=False), "Neon_Interieur", 0.0,
            lisse=False)


def etape_ferrures():
    """2. colonnes d'angle, ceinture haute, panneaux de côté, poignées, boulons"""
    cav = rrect(X - T_PAROI, Y - T_PAROI, R - T_PAROI + 0.04)
    # ceinture haute dorée (couvre tout le rebord jusqu'à la cavité)
    ceint = bm_anneau(rrect(X + 0.09, Y + 0.09, R + 0.09), cav, HC - 0.2, HC)
    ajouter("Corps", ceint, "Or_Bande", 0.045, 2,
            filtre=lambda e: dehors(e, 0.05) or all(v.co.z > HC - 0.01 and d_rr(v.co) < -0.2 for v in e.verts))
    # colonnes d'angle (épousent les coins arrondis) : biseau sur les arêtes verticales du dehors seulement
    for sx in (-1, 1):
        for sy in (-1, 1):
            e, i = coin_arrondi(X, Y, R, 0.075, 0.04, 0.12, sx, sy)
            # v4 : sans paroi intérieure, ni dessus (sous la ceinture), ni dessous (dans le socle)
            ajouter("Corps", bm_bande(e, i, Z_SOCLE - 0.02, HC - 0.19, sans0=True, sans1=True, sans_int=True),
                    "Orange_Fonce", 0.06, 3, filtre=lambda e: vertical(e) and dehors(e, 0.0))
            nrm = Vector((sx, sy, 0)).normalized()
            pc = Vector((sx * (X - R), sy * (Y - R), 0)) + nrm * (R + 0.075)
            for z in (0.74, 1.66):
                ajouter("Corps", bm_bouton(pc + Vector((0, 0, z)), nrm, 0.085, 0.06, 8, 1), "Or_Clair", 0.0)
            # chaton doré serti d'un cabochon lumineux, entre les 2 boulons (sur le filet d'or peint)
            cz = pc + Vector((0, 0, Z_CABO))
            ajouter("Corps", bm_cyl(cz + nrm * 0.005, nrm, 0.155, 0.13, 12, cap0=False), "Or", 0.035, 2,
                    filtre=lambda e: all((v.co - cz).dot(nrm) > 0.06 for v in e.verts))
            ajouter("Neon_Cabochons", bm_cabochon(cz + nrm * 0.07, nrm, 0.108, 0.075, 10, 3), "Neon_Cabochons", 0.0)
    # panneaux en relief sur les côtés et l'arrière + poignées dorées sur les côtés (v4 : dos des panneaux retiré)
    zp = (Z_SOCLE + HC - 0.2) / 2
    for sx in (-1, 1):
        pr = rrect(0.78, 0.5, 0.16, 3, 0.0, zp)
        a0, a1 = sorted((sx * (X - 0.02), sx * (X + 0.045)))
        ajouter("Corps", bm_prisme(pr, a0, a1, "x", cap0=sx < 0, cap1=sx > 0), "Orange", 0.03, 1,
                filtre=lambda e: dehors(e, 0.03))
        xs = sx * (X + 0.045)
        for yy in (-0.62, 0.62):
            for zz in (zp - 0.36, zp + 0.36):
                ajouter("Corps", bm_bouton((xs, yy, zz), (sx, 0, 0), 0.06, 0.045, 6, 1), "Or_Clair", 0.0)
        # poignée en D : 2 platines + tube arrondi
        zh = zp + 0.06
        for yy in (-0.46, 0.46):
            ajouter("Corps", bm_cyl((sx * (X + 0.07), yy, zh), (1, 0, 0), 0.12, 0.06, 10, cap0=sx < 0, cap1=sx > 0),
                    "Or", 0.02, 1, filtre=lambda e: all(abs(v.co.x) > X + 0.09 for v in e.verts))
        L, rc, xo = 0.46, 0.08, 0.17
        chemin = [Vector((sx * (X + 0.06), -L, zh))]
        for k in range(4):                          # arrondis du D
            a = math.radians(90 * k / 3)
            chemin.append(Vector((sx * (X + xo - rc + rc * math.sin(a)), -L + rc - rc * math.cos(a), zh)))
        for k in range(4):
            a = math.radians(90 * k / 3)
            chemin.append(Vector((sx * (X + xo - rc + rc * math.cos(a)), L - rc + rc * math.sin(a), zh)))
        chemin.append(Vector((sx * (X + 0.06), L, zh)))
        ajouter("Corps", bm_tube(chemin, 0.06, 8, bouts=False), "Or", 0.0)
    pr = rrect(1.05, 0.5, 0.16, 3, 0.0, zp)
    ajouter("Corps", bm_prisme(pr, Y - 0.02, Y + 0.045, "y", cap0=False), "Orange", 0.03, 1,
            filtre=lambda e: dehors(e, 0.03))


def etape_porte():
    """3. porte ronde : lunette dorée + boulons, anneau lumineux, face sombre, volant (Anim_Cadran), coeur lumineux"""
    n = 28
    yf = -Y
    ext, intr = cercle(0.85, n, 0, ZC_PORTE), cercle(0.65, n, 0, ZC_PORTE)
    lun = bm_anneau(ext, intr, yf - 0.15, yf + 0.03, "y", sans1=True)
    ajouter("Corps", lun, "Or_Lunette", 0.055, 2, filtre=lambda e: max(v.co.y for v in e.verts) < yf - 0.1)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        ajouter("Corps", bm_bouton((0.75 * math.cos(a), yf - 0.145, ZC_PORTE + 0.75 * math.sin(a)), (0, -1, 0),
                                   0.062, 0.05, 8, 1), "Or_Clair", 0.0)
    # anneau lumineux dans la gorge
    ajouter("Neon_Cadran", bm_anneau(cercle(0.665, n, 0, ZC_PORTE), cercle(0.585, n, 0, ZC_PORTE),
                                     yf - 0.07, yf + 0.01, "y", sans1=True), "Neon_Cadran", 0.0, lisse=False)
    # face de la porte (sombre)
    porte = bm_prisme(cercle(0.6, n, 0, ZC_PORTE), yf - 0.04, yf + 0.02, "y", cap1=False)
    ajouter("Corps", porte, "Sombre", 0.02, 1, filtre=lambda e: max(v.co.y for v in e.verts) < yf - 0.03)
    # volant (pièce animée) : cadran gradué + moyeu + 3 branches à boule
    yd = yf - 0.04
    cad = bm_prisme(cercle(0.33, 24, 0, ZC_PORTE), yd - 0.11, yd + 0.005, "y", cap1=False)
    ajouter("Anim_Cadran", cad, "Or_Cadran", 0.035, 2, filtre=lambda e: max(v.co.y for v in e.verts) < yd - 0.1)
    moy = bm_cyl((0, yd - 0.17, ZC_PORTE), (0, -1, 0), 0.135, 0.14, 14, cap0=False)
    ajouter("Anim_Cadran", moy, "Or", 0.035, 2, filtre=lambda e: max(v.co.y for v in e.verts) < yd - 0.2)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        d = Vector((math.cos(a), 0, math.sin(a)))
        c0 = Vector((0, yd - 0.2, ZC_PORTE))
        ajouter("Anim_Cadran", bm_cyl(c0 + d * 0.33, d, 0.052, 0.42, 8, cap0=False, cap1=False), "Or", 0.0)
        ajouter("Anim_Cadran", bm_sphere(c0 + d * 0.56, 0.1, 10, 6), "Or_Clair", 0.0)
    # coeur lumineux (rond : le volant tourne autour sans que ça se voie)
    ajouter("Neon_Coeur", bm_sphere((0, yd - 0.245, ZC_PORTE), 0.085, 10, 6, (1, 0.55, 1)), "Neon_Coeur", 0.0)


def profil_couvercle(dy, cote, n=4):
    """profil (y, z) d'une moitié du couvercle (flanc + gros arrondi du dessus), décalé de dy vers l'extérieur ;
    cote = -1 (avant), 1 (arrière)"""
    ye = Y + 0.05 + dy
    rb = 0.16 + dy
    pts = [(cote * ye, HL + 0.13)]
    pts += [(cote * (Y + 0.05 - 0.16 + rb * math.cos(math.radians(90 * k / n))),
             Z_COUV - 0.16 + rb * math.sin(math.radians(90 * k / n))) for k in range(n + 1)]
    return pts


# v4 : couronne-soleil refaite : anneau bombé (demi-jonc) + 16 rayons taillés à arête vive (8 longs, 8 courts)
COUR_RI, COUR_RE = 0.378, 0.49          # rayons intérieur / extérieur de l'anneau
COUR_Z0 = Z_MED - 0.012                 # dessous de l'anneau (un peu enfoncé dans le médaillon)
COUR_ZB = Z_MED + 0.036                 # départ de l'arrondi du demi-jonc
COUR_HJ = 0.05                          # hauteur du demi-jonc (dessus de l'anneau : COUR_ZB + COUR_HJ)
RAYONS = 16


def bm_couronne_anneau(n=20):
    """anneau de révolution : flanc extérieur droit, demi-jonc bombé, flanc intérieur droit (sans dessous : il est
    posé sur le médaillon)"""
    rc, rw = (COUR_RI + COUR_RE) / 2, (COUR_RE - COUR_RI) / 2
    prof = [(COUR_RE, COUR_Z0)]
    for k in range(5):
        a = math.radians(45 * k)
        prof.append((rc + rw * math.cos(a), COUR_ZB + COUR_HJ * math.sin(a)))
    prof.append((COUR_RI, COUR_Z0))
    bm = bmesh.new()
    anneaux = []
    for i in range(n):
        ph = 2 * math.pi * i / n
        anneaux.append([bm.verts.new((r * math.cos(ph), r * math.sin(ph), z)) for r, z in prof])
    for i in range(n):
        A, B = anneaux[i], anneaux[(i + 1) % n]
        for k in range(len(prof) - 1):
            bm.faces.new((A[k], B[k], B[k + 1], A[k + 1]))
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    # le flanc extérieur doit regarder vers le dehors
    f = bm.faces[0]
    if f.calc_center_median().xy.normalized().dot(f.normal.xy) < 0:
        for f in bm.faces:
            f.normal_flip()
        bm.normal_update()
    return bm


def bm_rayon(a, long_):
    """rayon taillé : lame à arête vive (2 pans dessus, 2 dessous), bout arrondi plat, base cachée dans l'anneau ;
    il descend de l'anneau vers le plateau (sans le toucher : la couronne tourne et lévite)"""
    r0 = COUR_RE - 0.03
    r1, w = (0.82, 0.105) if long_ else (0.665, 0.076)       # larges et francs : un soleil, pas des épines
    wt = 0.036 if long_ else 0.03                            # bout large et plat
    u = Vector((math.cos(a), math.sin(a), 0))
    t = Vector((-math.sin(a), math.cos(a), 0))
    zr0, zs0, zb0 = Z_MED + 0.062, Z_MED + 0.026, Z_MED + 0.004
    zr1, zs1, zb1 = ZM + 0.072, ZM + 0.056, ZM + 0.044
    if not long_:
        zr1, zs1, zb1 = zr1 + 0.03, zs1 + 0.03, zb1 + 0.03
    bm = bmesh.new()
    V = lambda p, z: bm.verts.new(p + Vector((0, 0, z)))
    Rb, Lb, Db, Bb = V(u * r0, zr0), V(u * r0 + t * w, zs0), V(u * r0 - t * w, zs0), V(u * r0, zb0)
    Rt, Lt, Dt, Bt = V(u * r1, zr1), V(u * r1 + t * wt, zs1), V(u * r1 - t * wt, zs1), V(u * r1, zb1)
    z = Vector((0, 0, 1))
    for vs, voulu in (((Rb, Lb, Lt, Rt), z + t), ((Rb, Rt, Dt, Db), z - t), ((Bb, Bt, Lt, Lb), -z + t),
                      ((Bb, Db, Dt, Bt), -z - t), ((Rt, Lt, Bt, Dt), u)):
        f = bm.faces.new(vs)
        f.normal_update()
        if f.normal.dot(voulu) < 0:             # chaque pan regarde vers le dehors de la lame
            f.normal_flip()
    bm.normal_update()
    return bm


def etape_couvercle():
    """4. couvercle : bande dorée, dalle orange arrondie, sangles dorées, médaillon + gemme"""
    def zc(f):
        if f.normal.z < -0.9:
            return "Dessous_C"
        return None
    # v4 : dessus en anneau (le milieu, caché sous le plateau, gâchait 6 studs² d'atlas)
    dalle = bm_dalle(rrect(X + 0.05, Y + 0.05, R + 0.05), rrect(X - 0.44, Y - 0.44, R - 0.18), HL + 0.04, Z_COUV)
    ajouter("Couvercle", dalle, "Orange_C", 0.16, 4, filtre=lambda e: min(v.co.z for v in e.verts) > Z_COUV - 0.01,
            zones_faces=zc)
    # bande dorée basse (répond à la ceinture du corps)
    bande = bm_anneau(rrect(X + 0.1, Y + 0.1, R + 0.1), rrect(X - 0.1, Y - 0.1, R - 0.1), HL, HL + 0.15)
    ajouter("Couvercle", bande, "Or_Bande", 0.04, 2, filtre=lambda e: dehors(e, 0.06))
    # plateau surélevé : dessus orange (v4 : zone à part, plus de pixels pour les rayons), arrondi + flancs dorés
    # (un liseré d'or vu d'en haut) ; v4 : sans dessous (caché dans la dalle)
    pla = bm_prisme(rrect(X - 0.42, Y - 0.42, R - 0.16), Z_COUV - 0.03, Z_COUV + 0.1, "z", cap0=False)
    ajouter("Couvercle", pla, "Or", 0.07, 3, filtre=lambda e: min(v.co.z for v in e.verts) > Z_COUV + 0.09,
            zones_faces=lambda f: "Orange_Plateau" if f.normal.z > 0.97 else None)
    # liseré lumineux autour du plateau (s'allume avec le couvercle)
    ajouter("Neon_Plateau_C", bm_anneau(rrect(X - 0.34, Y - 0.34, R - 0.08), rrect(X - 0.43, Y - 0.43, R - 0.17),
                                        Z_COUV - 0.03, Z_COUV + 0.022, sans0=True), "Neon_Plateau_C", 0.0, lisse=False)
    # médaillon central (socle de la couronne) + gemme taillée à 12 facettes
    zm = ZM
    med = bm_prisme(cercle(0.50, 24), zm - 0.03, Z_MED, "z", cap0=False)
    ajouter("Couvercle", med, "Or", 0.05, 2, filtre=lambda e: min(v.co.z for v in e.verts) > Z_MED - 0.01)
    ajouter("Neon_Gemme_C", bm_gemme((0, 0, Z_MED + 0.04), (0, 0, 1), 0.355, 0.27, 0.15, 12), "Neon_Gemme_C", 0.0,
            lisse=False)
    # v4 : couronne-soleil (Anim_Couronne_C) refaite : anneau en demi-jonc + 16 rayons taillés (arête vive) ; elle
    # tourne lentement autour de la gemme et lévite un peu (pivot Marqueur_Pivot_Couronne, axe vertical)
    ajouter("Anim_Couronne_C", bm_couronne_anneau(20), "Or_Couronne", 0.0)
    for k in range(RAYONS):
        ajouter("Anim_Couronne_C", bm_rayon(2 * math.pi * k / RAYONS, k % 2 == 0), "Or_Rayons", 0.0)
    # écusson d'or émaillé (motif peint) serti d'une gemme, au milieu du devant du couvercle (v4 : sans dos)
    ecu = bm_prisme(profil_ecusson(**ECU), -(Y - 0.06), Y_ECU, "y", cap0=False)
    ajouter("Couvercle", ecu, "Or_Ecusson", 0.035, 2, filtre=lambda e: max(v.co.y for v in e.verts) < Y_ECU + 0.01)
    ajouter("Neon_Ecusson_C", bm_cabochon((0, Y_ECU + 0.005, ZC_GEMME_ECU), (0, -1, 0), 0.108, 0.078, 12, 3),
            "Neon_Ecusson_C", 0.0)
    # ferrures du couvercle où s'accrochent les moraillons (v4 : sans dos)
    for sx in (-1, 1):
        f = bm_prisme(rrect(0.24, 0.085, 0.05, 2, sx * X_MORA, HC + 0.33), -Y - 0.1, -Y - 0.02, "y", cap1=False)
        ajouter("Couvercle", f, "Or", 0.025, 1, filtre=lambda e: max(v.co.y for v in e.verts) < -Y - 0.09)


def etape_serrure():
    """5. moraillons dorés (Serrure), gâches sombres, charnières, fente lumineuse"""
    yf = -Y
    for sx in (-1, 1):
        xm = sx * X_MORA
        # gâche (reste sur le corps : on la voit quand le moraillon s'envole) ; v4 : sans dos
        g = bm_prisme(rrect(0.2, 0.2, 0.07, 2, xm, HC - 0.4), yf - 0.08, yf + 0.02, "y", cap1=False)
        ajouter("Corps", g, "Sombre", 0.025, 1, filtre=lambda e: max(v.co.y for v in e.verts) < yf - 0.05)
        # moraillon : plaque arrondie à cheval sur la fente + bouton + charnière du moraillon
        m = bm_prisme(rrect(0.155, 0.4, 0.13, 3, xm, HC + 0.0), yf - 0.21, yf - 0.118, "y")
        ajouter("Serrure", m, "Or_Moraillon", 0.035, 2, filtre=lambda e: max(v.co.y for v in e.verts) < yf - 0.2)
        ajouter("Serrure", bm_bouton((xm, yf - 0.21, HC - 0.2), (0, -1, 0), 0.105, 0.075, 12, 2), "Or_Clair", 0.0)
        ajouter("Serrure", bm_cyl((xm, yf - 0.165, HC + 0.33), (1, 0, 0), 0.07, 0.36, 10), "Or", 0.02, 1)
    # charnières (arrière) : fût doré sur le corps, patte du corps (dessous) et patte du couvercle (dessus)
    for sx in (-1, 1):
        xm = sx * X_MORA
        ajouter("Corps", bm_cyl((xm, AXE_Y, AXE_Z), (1, 0, 0), 0.13, 0.5, 12, cap0=False, cap1=False), "Or", 0.03, 1)
        for d in (-0.27, 0.27):
            ajouter("Corps", bm_cyl((xm + d, AXE_Y, AXE_Z), (1, 0, 0), 0.145, 0.05, 12), "Or_Clair", 0.0)
        pl = bm_prisme(rrect(0.2, 0.26, 0.06, 2, xm, AXE_Z - 0.26), Y - 0.01, AXE_Y, "y", cap0=False)
        ajouter("Corps", pl, "Or", 0.025, 1)
        pc = bm_prisme(rrect(0.16, 0.09, 0.03, 1, xm, AXE_Z + 0.08), Y + 0.04, AXE_Y, "y", cap0=False)
        ajouter("Couvercle", pc, "Or", 0.02, 1)
    # fente lumineuse entre le corps et le couvercle (v4 : sans dessous, posé sur la ceinture)
    ajouter("Neon_Fente", bm_anneau(rrect(X + 0.0, Y + 0.0, R), rrect(X - 0.22, Y - 0.22, R - 0.18),
                                    HC - 0.01, HL - 0.004, sans0=True), "Neon_Fente", 0.0, lisse=False)


ETAPES = [etape_corps, etape_ferrures, etape_porte, etape_couvercle, etape_serrure]


def construire(nom_scene=SCENE, jusqua=5):
    t0 = time.time()
    sc, coll = scene_vault(nom_scene)
    vider(coll)
    PIECES.clear()
    MATS.clear()
    for k, f in enumerate(ETAPES[:jusqua]):
        f()
    objs = finir_pieces()
    mn, mx = boite(list(objs.values()))
    cfg = dict(charniere_A=(1.7, AXE_Y, AXE_Z), charniere_B=(-1.7, AXE_Y, AXE_Z), rayon_charniere=0.145,
               centre_cavite=(0, 0, (Z_FOND + HC) / 2), pivot_cadran=(0, -Y - 0.04, ZC_PORTE),
               pivot_couronne=(0, 0, Z_MED))
    liste = [("Marqueur_Charniere_A", cfg["charniere_A"]), ("Marqueur_Charniere_B", cfg["charniere_B"]),
             ("Marqueur_Centre", (0, 0, (mn.z + mx.z) / 2)), ("Marqueur_Dessous", (0, 0, mn.z)),
             ("Marqueur_Avant", (0, -Y - 1.0, HC / 2))]
    if jusqua >= 3:
        liste.append(("Marqueur_Pivot_Cadran", cfg["pivot_cadran"]))
    if jusqua >= 4:
        # v3 : points d'éclat (étincelles), lumière douce, jaillissement ; « _C » = suit le couvercle
        na = Vector((-1, -1, 0)).normalized()
        nb = Vector((1, -1, 0)).normalized()
        ca = Vector((-(X - R), -(Y - R), Z_CABO)) + na * (R + 0.075 + 0.07 + 0.075)
        cb = Vector((X - R, -(Y - R), Z_CABO)) + nb * (R + 0.075 + 0.07 + 0.075)
        a6 = math.radians(67.5)
        liste += [("Marqueur_Pivot_Couronne", cfg["pivot_couronne"]),
                  ("Marqueur_Eclat_1_C", (0, 0, Z_MED + 0.04 + 0.27)),
                  ("Marqueur_Eclat_2_C", (0, Y_ECU - 0.078, ZC_GEMME_ECU)),
                  ("Marqueur_Eclat_3", (0, -Y - 0.04 - 0.245 - 0.047, ZC_PORTE)),
                  ("Marqueur_Eclat_4", tuple(ca)), ("Marqueur_Eclat_5", tuple(cb)),
                  ("Marqueur_Eclat_6", (0.75 * math.cos(a6), -Y - 0.145 - 0.05, ZC_PORTE + 0.75 * math.sin(a6))),
                  # v4 : coins avant du socle d'or (arrondi du dessus)
                  ("Marqueur_Eclat_7", tuple(Vector((-(X - R), -(Y - R), Z_SOCLE - 0.035)) + na * (R + 0.1))),
                  ("Marqueur_Eclat_8", tuple(Vector((X - R, -(Y - R), Z_SOCLE - 0.035)) + nb * (R + 0.1))),
                  ("Marqueur_Lueur", (0, -Y - 0.9, 2.4)),
                  ("Marqueur_Jaillissement", (0, 0, Z_FOND + 0.02))]
    for nom, p in liste:
        objs[nom] = marqueur(nom, p)
    tot = sum(triangles(o) for n, o in objs.items() if not n.startswith("Marqueur"))
    print("construire(%s, %d) : %d triangles, %.2f x %.2f x %.2f studs, %.1f s" % (
        nom_scene, jusqua, tot, mx.x - mn.x, mx.z - mn.z, mx.y - mn.y, time.time() - t0))
    return objs, cfg


def boite(objs, M=None):
    pts = []
    for o in objs:
        if o.type != "MESH":
            continue
        for v in o.data.vertices:
            pts.append(o.matrix_world @ v.co)
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


# ====================================================================================================  HEADLESS
#                                 (UV, cuisson, peinture numpy, export, rendus) : jamais en direct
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


REDUCTION_UV = {"Dessous": 0.3, "Interieur": 0.6, "Dessous_C": 0.7}
# v4 : plus de place pour ce qui se regarde de près (gravures, filets, rayons, index de la porte)
AGRANDIR_UV = {"Or_Cadran": 2.4, "Sombre": 2.2, "Or_Ecusson": 2.4, "Orange_Fonce": 1.4, "Or_Couronne": 1.6,
               "Or_Rayons": 1.4, "Orange_Plateau": 1.5, "Or_Lunette": 1.4, "Or_Moraillon": 1.5}
# v4 : dessous presque toujours cachés (pièce, zone) -> réduction
REDUCTION_BAS = {("Corps", "Or_Bande"): 0.4, ("Corps", "Or"): 0.5}
UV_MARGE = 0.0025                # v4 : marge FIXE de 2,5 px (v3 : 0.004 « SCALED » : 41 % de l'atlas utilisé ;
                                 # « SCALED » plus petit laissait des îlots se toucher : bavures claires)


def zone_de(m):
    return m.name[len(PRE) + 2:] if m and m.name.startswith(PRE + "Z_") else ""


def uv_atlas(tex):
    """UN atlas pour toutes les pièces texturées ; faces cachées réduites, cadran agrandi (graduations nettes)"""
    _mode_edition(tex, lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.002,
                                                        area_weight=0.0, correct_aspect=True,
                                                        scale_to_bounds=False))
    for o in tex:
        piece = o.name[len(PRE):] if o.name.startswith(PRE) else o.name
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        noms = [zone_de(s.material) for s in o.material_slots]
        for ilot in _ilots(bm, uvl):
            k = 1.0
            for i, f in enumerate(ilot):
                z = noms[f.material_index]
                kf = REDUCTION_UV.get(z, AGRANDIR_UV.get(z, 1.0))
                if f.normal.z < -0.7:
                    kf = REDUCTION_BAS.get((piece, z), kf)
                if f.normal.z < -0.7 and f.calc_center_median().z < 0.4:
                    kf = 0.3
                k = kf if i == 0 else max(k, kf)
            if k != 1.0:
                uvs = [l[uvl] for f in ilot for l in f.loops]
                c = sum((u.uv for u in uvs), Vector((0, 0))) / len(uvs)
                for u in uvs:
                    u.uv = c + (u.uv - c) * k
        bm.to_mesh(o.data)
        bm.free()
    _mode_edition(tex, lambda: bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True,
                                                       margin_method=UV_METHODE, margin=UV_MARGE,
                                                       shape_method="CONCAVE"))


UV_METHODE = "FRACTION"


def taille_texel(tex):
    r = []
    for o in tex:
        me = o.data
        uv = me.uv_layers.active.data
        for p in me.polygons:
            if p.normal.z < -0.7:
                continue
            pts = [uv[i].uv for i in p.loop_indices]
            a = 0.0
            for k in range(1, len(pts) - 1):
                a += abs((pts[k] - pts[0]).cross(pts[k + 1] - pts[0])) / 2
            if a > 1e-9 and p.area > 1e-6:
                r.append(p.area / a)
    return math.sqrt(float(np.median(r))) / RES


ZID = {}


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
    zid = ZID.get(zone_de(m), 0)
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
        bv.inputs["Radius"].default_value = 0.04
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        nt.links.new(bv.outputs["Normal"], d.inputs[0])
        # v4 : normale LISSÉE (pas la vraie normale de face) : les arrondis à facettes (coins du socle, de la
        # ceinture, colonnes) ne prennent plus de fausses arêtes claires ; les vraies arêtes vives restent
        nt.links.new(g.outputs["Normal"], d.inputs[1])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "SUBTRACT"
        mm.inputs[0].default_value = 1.0
        nt.links.new(d.outputs["Value"], mm.inputs[1])
        nt.links.new(mm.outputs[0], em.inputs["Color"])


def cuire_donnees(tex, ecarter=()):
    sc = bpy.context.scene
    gpu()
    # v4 : AUCUNE marge de cuisson : cuites objet par objet, les marges d'une pièce écrasaient les texels déjà
    # cuits d'une autre (bavures claires, coutures aux coins du socle) ; la dilatation de peindre() fait la marge
    sc.render.bake.margin = 0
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
    for m in mats:
        z = zone_de(m)
        if z not in ZID:
            ZID[z] = len(ZID) + 1
    res = {}
    # v4 : occlusion sur deux échelles : « ao » = ombre douce et large (0,6 stud), « ao2 » = ombre de contact nette
    # (0,14 stud : sous les boulons, les moraillons, au pied des colonnes)
    for quoi, typ, ech in (("id", "EMIT", 1), ("pos", "EMIT", 1), ("nor", "EMIT", 1), ("bord", "EMIT", 16),
                           ("ao", "AO", 192), ("ao2", "AO", 128)):
        t0 = time.time()
        sc.world.light_settings.distance = 0.14 if quoi == "ao2" else 0.6
        img = bpy.data.images.new(PRE + "D_" + quoi, RES_C, RES_C, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in mats:
            _passe(m, "ao" if quoi == "ao2" else quoi, img)
        sc.cycles.samples = ech
        if quoi in ("ao", "ao2"):
            for k, o in enumerate(ecarter):
                o.matrix_world = Matrix.Translation((0, 0, 40 + 20 * k)) @ o.matrix_world
        bpy.ops.object.bake(type=typ, margin=0, use_clear=True)
        if quoi in ("ao", "ao2"):
            for o in ecarter:
                o.matrix_world = Matrix.Identity(4)
        a = np.empty(RES_C * RES_C * 4, np.float32)
        img.pixels.foreach_get(a)
        a = a.reshape(RES_C, RES_C, 4)
        # on garde seulement les canaux utiles (cache plus léger)
        res[quoi] = a[..., :3].copy() if quoi in ("pos", "nor") else a[..., :1].copy()
        bpy.data.images.remove(img)
        print("   bake %-5s %.1f s" % (quoi, time.time() - t0))
    return res


# ------------------------------------------------------------------------------------------------ PEINTURE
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


def mixc(a, b, t):
    t = np.asarray(t, np.float32)
    if t.ndim == 1:
        t = t[:, None]
    return a * (1 - t) + b * t


class Toile:
    def __init__(self, P, N, B, AO):
        self.P, self.N, self.B, self.AO = P, N, B, AO
        ax = np.abs(N)
        self.dom = np.argmax(ax, axis=1)
        self.u = np.where(self.dom == 0, P[:, 1], P[:, 0])
        self.v = np.where(self.dom == 2, P[:, 1], P[:, 2])
        n = len(P)
        self.C = np.zeros((n, 3), np.float32)
        self.R = np.full(n, 0.5, np.float32)
        self.M = np.zeros(n, np.float32)
        self.H = np.zeros(n, np.float32)


def f_cartoon(T, base, clair, sombre, eclat, rugo=0.3, metal=0.0, k_arete=0.75, k_haut=1.0, var=0.025, seed=3):
    """peinture « cartoon vernie » : dessus clair, dessous sombre (lumière du ciel peinte), arêtes éclairées"""
    t = np.clip(0.5 + 0.5 * T.N[:, 2], 0, 1)
    C = mixc(c01(sombre), c01(base), sstep(0.05, 0.5, t))
    C = mixc(C, c01(clair), sstep(0.55, 0.98, t) * k_haut)
    n = fbm(T.P[:, 0] * 1.3 + T.P[:, 2] * 0.7, T.P[:, 1] * 1.3 - T.P[:, 2] * 0.5, 3, seed)
    C = C * (1 - var + 2 * var * n)[:, None]
    e = np.clip(T.B * 3.0, 0, 1)
    C = mixc(C, c01(eclat), e * k_arete)
    T.C[:] = C
    T.R[:] = rugo - 0.08 * e
    T.M[:] = metal
    T.H[:] = 0.0


def f_velours(T, base, sombre, bouton=None, pas=0.5, rugo=0.8):
    """capitonnage en losanges (gros, cartoon) + boutons dorés"""
    q1, q2 = (T.u + T.v) / pas, (T.u - T.v) / pas
    d1, d2 = np.abs(q1 - np.round(q1)), np.abs(q2 - np.round(q2))
    dm = np.minimum(d1, d2)
    couture = 1 - sstep(0.02, 0.07, dm)
    coussin = np.sqrt(np.clip(dm * 2, 0, 1))
    b = c01(base)[None, :] * (0.7 + 0.3 * coussin[:, None])
    T.C[:] = mixc(b, c01(sombre), couture * 0.75)
    T.R[:] = rugo
    T.M[:] = 0.0
    T.H[:] = 0.035 * coussin
    if bouton is not None:
        bt = 1 - sstep(0.075, 0.105, np.hypot(d1, d2))
        T.C[:] = mixc(T.C, c01(bouton), bt)
        T.M[:] = 0.25 * bt
        T.R[:] = T.R * (1 - bt) + 0.3 * bt
        T.H[:] = T.H * (1 - bt) + 0.04 * bt


def f_uni(T, base, rugo=0.7, metal=0.0):
    T.C[:] = c01(base)[None, :]
    T.R[:] = rugo
    T.M[:] = metal
    T.H[:] = 0.0


def f_laque(T, base, clair, sombre, eclat, z0=Z_SOCLE, z1=HC, rugo=0.2, metal=0.0, k_arete=0.7, k_haut=0.6,
            reflet=0.0, h_reflet=0.8):
    """v3 : laque cartoon profonde. Tout est invariant autour de l'axe vertical (la caisse tourne sur son socle) :
    dégradé en hauteur (bas profond -> haut lumineux), dessus plus clair (ciel), dessous plus sombre, bande de
    reflet « vernis » douce en haut des faces verticales, arêtes claires"""
    h = np.clip((T.P[:, 2] - z0) / (z1 - z0), 0, 1)
    nz = T.N[:, 2]
    C = mixc(c01(sombre), c01(base), sstep(0.0, 0.62, h))
    C = mixc(C, c01(clair), sstep(0.62, 1.0, h) * 0.5)
    C = mixc(C, c01(clair), sstep(0.35, 0.95, nz) * k_haut)
    C = mixc(C, c01(sombre) * 0.9, sstep(-0.3, -0.9, nz) * 0.6)
    if reflet > 0:
        bande = np.exp(-((h - h_reflet) / 0.075) ** 2) * (np.abs(nz) < 0.5)
        C = mixc(C, c01(eclat), bande * reflet)
    e = np.clip(T.B * 3.0, 0, 1)
    C = mixc(C, c01(eclat), e * k_arete)
    T.C[:] = C
    T.R[:] = rugo - 0.06 * e
    T.M[:] = metal
    T.H[:] = 0.0


OMBRE_ORANGE = (0.66, 0.36, 0.22)      # v3 : l'occlusion assombrit VERS une couleur (jamais vers le gris)
OMBRE_OR = (0.78, 0.45, 0.12)
# v4 : point d'éclat or pâle (la v3 peignait un quasi-blanc : taches blanches sur les moraillons et l'écusson)
OR = dict(type="or", base=(250, 172, 24), clair=(255, 214, 76), eclat=(255, 244, 188), profond=(188, 90, 8),
          chaud=(238, 138, 18), rugo=0.16, metal=0.25, k_arete=0.7, k_spec=0.85, ao=0.6, teinte_ao=OMBRE_OR,
          degrade=0.0)
OR_CLAIR = dict(OR, base=(252, 182, 34), clair=(255, 220, 96), eclat=(255, 246, 198), profond=(196, 96, 10),
                chaud=(242, 146, 26), rugo=0.14, metal=0.3, ao=0.45, k_spec=0.7, k_arete=0.6)


def teinte_or(nz, e, base, clair, eclat, profond, chaud, k_arete=0.7, k_spec=0.85, k_horizon=0.8,
              spec=(0.88, 0.985), **_):
    """couleur de l'or peint pour des normales (nz) et une proximité d'arête (e, 0-1) : reflet du ciel clair
    au-dessus, point d'éclat or pâle au sommet des formes rondes, ligne d'horizon ambrée juste sous l'horizontale,
    reflet chaud du sol en dessous ; faces verticales planes = or franc ; arêtes claires"""
    C = np.repeat(c01(base)[None, :], len(nz), 0)
    C = mixc(C, c01(chaud), sstep(-0.4, -0.85, nz))
    hz = 1 - sstep(0.05, 0.17, np.abs(nz + 0.24))
    C = mixc(C, c01(profond), hz * k_horizon)
    C = mixc(C, c01(clair), sstep(0.22, 0.62, nz))
    C = mixc(C, c01(eclat), sstep(spec[0], spec[1], nz) * k_spec)
    C = mixc(C, c01(eclat), e * k_arete)
    return C


def f_or(T, base, clair, eclat, profond, chaud, rugo=0.16, metal=0.3, k_arete=0.7, k_spec=0.85, k_horizon=0.8,
         spec=(0.88, 0.985)):
    """or « bijou » peint, façon métal cartoon (invariant autour de la verticale : la caisse tourne sur son socle)"""
    e = np.clip(T.B * 3.0, 0, 1)
    T.C[:] = teinte_or(T.N[:, 2], e, base, clair, eclat, profond, chaud, k_arete, k_spec, k_horizon, spec)
    T.R[:] = rugo - 0.05 * e
    T.M[:] = metal
    T.H[:] = 0.0


TYPES = {"cartoon": f_cartoon, "velours": f_velours, "uni": f_uni, "laque": f_laque, "or": f_or}


def d_rr_np(px, py, x=X, y=Y, r=R):
    """numpy : distance signée au rectangle arrondi de base du corps (> 0 dehors)"""
    qx, qy = np.abs(px) - (x - r), np.abs(py) - (y - r)
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


OR_FILET = (255, 198, 52)
OR_FILET_CLAIR = (255, 236, 150)


def poser_filet(T, f, contour, k_contour=0.55, relief=0.006):
    """incruste un filet d'or (masque f) cerné d'un liseré plus sombre (masque contour), plus brillant que la laque"""
    T.C[:] = mixc(T.C, T.C * 0.6, np.clip(contour, 0, 1) * k_contour)
    col = mixc(c01(OR_FILET)[None, :].repeat(len(f), 0), c01(OR_FILET_CLAIR), sstep(0.3, 1.0, T.P[:, 2] / HC) * 0.45)
    T.C[:] = mixc(T.C, col, f)
    T.R[:] = T.R * (1 - f) + 0.16 * f
    T.M[:] = T.M * (1 - f) + 0.25 * f
    T.H[:] = T.H + relief * f


def poser_or(T, m, nz_pseudo, relief=0.0, k_arete=0.0):
    """v4 : peint de l'or (masque m) avec des normales « peintes » (nz_pseudo) : une bague plate prend le modelé
    d'un jonc (haut clair, ligne d'horizon, bas chaud) ; relief = hauteur pour la carte de normales"""
    e = np.clip(T.B * 3.0, 0, 1) * k_arete
    col = teinte_or(np.clip(nz_pseudo, -1, 1), e, **OR)
    T.C[:] = mixc(T.C, col, m)
    T.R[:] = T.R * (1 - m) + 0.15 * m
    T.M[:] = T.M * (1 - m) + 0.25 * m
    T.H[:] = T.H + relief * m


def graver(T, m, k=0.85, prof=0.007, clair=None):
    """v4 : gravure (trait creusé ambré) + liseré clair facultatif (clair = masque) juste à côté (la lumière accroche
    la lèvre du sillon)"""
    T.C[:] = mixc(T.C, c01((150, 66, 6)), m * k)
    T.R[:] = T.R * (1 - m) + 0.35 * m
    T.H[:] = T.H - prof * m
    if clair is not None:
        T.C[:] = mixc(T.C, c01((255, 246, 196)), clair * 0.75)
        T.H[:] = T.H + 0.003 * clair


def trait(d, w, doux=0.006):
    """masque d'un trait de demi-largeur w autour de d = 0 (bords adoucis)"""
    return 1 - sstep(w - doux / 2, w + doux / 2, np.abs(d))


def motif_filet_colonne(T):
    """colonnes d'angle : filet d'or vertical au milieu de la face arrondie (relie boulon, cabochon, boulon)"""
    sx, sy = np.where(T.P[:, 0] >= 0, 1.0, -1.0), np.where(T.P[:, 1] >= 0, 1.0, -1.0)
    dx, dy = T.P[:, 0] - sx * (X - R), T.P[:, 1] - sy * (Y - R)
    da = np.abs(np.mod(np.arctan2(dy, dx) - np.arctan2(sy, sx) + np.pi, 2 * np.pi) - np.pi)
    arc = da * (R + 0.075)
    lat = ((np.abs(T.N[:, 2]) < 0.6) & (np.hypot(dx, dy) > R + 0.03)).astype(np.float32)
    f = (1 - sstep(0.03, 0.04, arc)) * lat
    contour = (1 - sstep(0.04, 0.054, arc)) * lat - f
    poser_filet(T, f, contour)


BAGUES = ((Z_SOCLE + 0.05, Z_SOCLE + 0.15), (HC - 0.19 - 0.17, HC - 0.19 - 0.07))


def motif_bagues(T):
    """v4 : colonnes : 2 bagues d'or (en bas et en haut) peintes avec le modelé d'un jonc + liseré sombre : les
    colonnes deviennent des piliers de coffre-fort finis"""
    lat = ((np.abs(T.N[:, 2]) < 0.6) & (d_rr_np(T.P[:, 0], T.P[:, 1]) > 0.03)).astype(np.float32)
    z = T.P[:, 2]
    for z0, z1 in BAGUES:
        t = (z - z0) / (z1 - z0)
        m = sstep(-0.06, 0.06, t) * (1 - sstep(0.94, 1.06, t)) * lat         # bords ~1 px (pas d'escalier)
        contour = (sstep(-0.16, -0.06, t) * (1 - sstep(1.06, 1.16, t)) * lat) - m
        T.C[:] = mixc(T.C, T.C * 0.55, np.clip(contour, 0, 1) * 0.6)
        poser_or(T, m, (t - 0.5) * 1.5, relief=0.014 * np.sin(np.pi * np.clip(t, 0, 1)))
        # filet clair au milieu de la bague (comme un jonc poli)
        T.C[:] = mixc(T.C, c01((255, 240, 170)), trait(t - 0.64, 0.09, 0.1) * m * 0.55)


def motif_panneaux(T):
    """panneaux des côtés et de l'arrière : cadre de filet d'or qui passe sous les boulons"""
    zp = (Z_SOCLE + HC - 0.2) / 2
    for masque, u, hx in (((np.abs(T.N[:, 0]) > 0.9) & (np.abs(T.P[:, 0]) > X + 0.03), T.P[:, 1], 0.78),
                          ((T.N[:, 1] > 0.9) & (T.P[:, 1] > Y + 0.03), T.P[:, 0], 1.05)):
        d = d_rr_np(u, T.P[:, 2] - zp, hx, 0.5, 0.16)
        m = masque.astype(np.float32)
        f = (1 - sstep(0.026, 0.036, np.abs(d + 0.15))) * m
        contour = (1 - sstep(0.036, 0.05, np.abs(d + 0.15))) * m - f
        poser_filet(T, f, contour, 0.45)


def motif_soleil_dos(T):
    """v4 : panneau arrière : soleil d'or gravé (disque clair cerclé d'un filet + 12 rayons en filet) : la caisse
    tourne sur son socle, le dos mérite son emblème"""
    zp = (Z_SOCLE + HC - 0.2) / 2
    m = ((T.N[:, 1] > 0.9) & (T.P[:, 1] > Y + 0.03)).astype(np.float32)
    px, pz = T.P[:, 0], T.P[:, 2] - zp
    r = np.hypot(px, pz)
    ang = np.arctan2(pz, px)
    # disque : laque plus claire, dégradé vers le centre
    T.C[:] = mixc(T.C, c01((255, 196, 86)), (1 - sstep(0.1, 0.155, r)) * m * 0.75)
    anneau = trait(r - 0.165, 0.014) * m
    contour = trait(r - 0.165, 0.026) * m - anneau
    poser_filet(T, anneau, contour, 0.45)
    # 12 rayons effilés (filets d'or) de 0,21 à 0,31
    k = np.round(ang / (np.pi / 6)) * (np.pi / 6)
    tau = r * np.sin(ang - k)
    rho = r * np.cos(ang - k)
    w = 0.006 + 0.026 * np.clip((0.31 - rho) / 0.1, 0, 1)
    ray = (1 - sstep(w - 0.004, w + 0.004, np.abs(tau))) * sstep(0.2, 0.215, rho) * (1 - sstep(0.305, 0.315, rho)) * m
    cray = (1 - sstep(w + 0.004, w + 0.016, np.abs(tau))) * sstep(0.19, 0.205, rho) * (1 - sstep(0.315, 0.33, rho)) * m
    poser_filet(T, ray, np.clip(cray - ray, 0, 1), 0.35)


def motif_facade(T):
    """v4 : façade : « gloire » de rayons doux qui partent de la porte (laque claire / laque profonde, fondue vers
    les bords) + halo chaud autour de la lunette : la façade n'a plus de zone morte"""
    m = ((T.N[:, 1] < -0.8) & (T.P[:, 1] < -(Y - 0.01))).astype(np.float32)
    px, pz = T.P[:, 0], T.P[:, 2] - ZC_PORTE
    r = np.hypot(px, pz)
    ang = np.arctan2(pz, px)
    a = np.abs(np.mod(ang * 24 / (2 * np.pi), 1.0) - 0.5) * 2
    ray = sstep(0.35, 0.65, a)
    fondu = sstep(0.84, 0.95, r) * (1 - sstep(1.25, 2.1, r)) * m
    T.C[:] = mixc(T.C, c01((255, 168, 56)), ray * fondu * 0.26)
    T.C[:] = mixc(T.C, c01((230, 70, 6)), (1 - ray) * fondu * 0.12)
    T.C[:] = mixc(T.C, c01((255, 196, 96)), (1 - sstep(0.85, 1.3, r)) * m * 0.3)


def motif_bande(T):
    """v4 : bandes d'or (ceinture du corps, bande du couvercle) : modelé de moulure peint sur le flanc plat (haut
    clair, bas chaud) + filet gravé au milieu avec sa lèvre claire"""
    flanc = ((np.abs(T.N[:, 2]) < 0.35) & (d_rr_np(T.P[:, 0], T.P[:, 1]) > 0.01)).astype(np.float32)
    z = T.P[:, 2]
    bas = z < (HC + HL) / 2
    z0 = np.where(bas, HC - 0.2 + 0.045, HL + 0.04)
    z1 = np.where(bas, HC - 0.045, HL + 0.15 - 0.04)
    t = np.clip((z - z0) / (z1 - z0), 0, 1)
    poser_or(T, flanc * 0.8, (t - 0.5) * 1.1)
    dz = z - (z0 + z1) / 2                       # traits en studs (au moins ~2,5 px dans l'atlas)
    sillon = trait(dz + 0.006, 0.013, 0.008) * flanc
    levre = trait(dz - 0.022, 0.009, 0.008) * flanc
    graver(T, sillon, 0.7, 0.006, levre)


def motif_socle(T):
    """socle d'or : moulure (gorge ambrée + filet clair) tout autour du flanc ; v4 : + modelé peint"""
    flanc = ((np.abs(T.N[:, 2]) < 0.5) & (T.P[:, 2] < Z_SOCLE - 0.06)
             & (d_rr_np(T.P[:, 0], T.P[:, 1]) > 0.06)).astype(np.float32)
    z = T.P[:, 2]
    poser_or(T, flanc * 0.6, (z / (Z_SOCLE - 0.1) - 0.55) * 1.0)
    gorge = sstep(0.092, 0.104, z) * (1 - sstep(0.146, 0.158, z)) * flanc
    T.C[:] = mixc(T.C, c01((176, 84, 8)), gorge * 0.85)
    T.H[:] = T.H - 0.012 * gorge
    clair = sstep(0.064, 0.072, z) * (1 - sstep(0.082, 0.09, z)) * flanc
    T.C[:] = mixc(T.C, c01((255, 246, 200)), clair * 0.8)
    T.H[:] = T.H + 0.004 * clair


def motif_lunette(T):
    """v4 : lunette de la porte : 2 sillons gravés qui encadrent le cercle de boulons (façon lunette de montre) +
    face intérieure plus claire (bombée)"""
    face = ((T.N[:, 1] < -0.8) & (T.P[:, 1] < -Y - 0.12)).astype(np.float32)
    r = np.hypot(T.P[:, 0], T.P[:, 2] - ZC_PORTE)
    T.C[:] = mixc(T.C, c01((255, 214, 84)), (1 - sstep(0.67, 0.72, r)) * face * 0.45)
    for rg in (0.688, 0.812):
        sillon = trait(r - rg, 0.01, 0.007) * face
        levre = trait(r - (rg + 0.022), 0.007, 0.007) * face
        graver(T, sillon, 0.8, 0.007, levre)


def motif_moraillon(T):
    """v4 : moraillons : bordure gravée à 0,045 du bord + chevron gravé (pointe vers le bas) au-dessus du bouton"""
    face = ((T.N[:, 1] < -0.8) & (T.P[:, 1] < -Y - 0.2)).astype(np.float32)
    for sx in (-1, 1):
        px, pz = T.P[:, 0] - sx * X_MORA, T.P[:, 2] - HC
        d = d_rr_np(px, pz, 0.155, 0.4, 0.13)
        cote = (np.abs(px) < 0.2).astype(np.float32) * face
        graver(T, trait(d + 0.045, 0.008, 0.006) * cote, 0.75, 0.006, trait(d + 0.062, 0.006, 0.006) * cote)
        # chevron : 2 traits de (+-0.075, +0.16) vers (0, +0.06)
        u = np.abs(px)
        dv = (pz - (0.06 + u * (0.10 / 0.075))) / math.hypot(1, 0.10 / 0.075)
        chev = trait(dv, 0.009, 0.006) * (u < 0.08) * cote
        graver(T, chev, 0.75, 0.006, trait(dv - 0.02, 0.007, 0.006) * (u < 0.075) * cote)


def motif_ecusson(T):
    """écusson : bord d'or, champ d'émail indigo (dégradé), sertissure d'or autour de la gemme"""
    face = ((T.N[:, 1] < -0.8) & (T.P[:, 1] < Y_ECU + 0.01)).astype(np.float32)
    x, z = np.abs(T.P[:, 0]), T.P[:, 2]
    dl = 0.058
    hw_in = demi_largeur_ecusson(z, ECU["w"] - dl, ECU["zt"] - dl, ECU["zs"], ECU["zp"] + 1.8 * dl)
    haut_in = ECU["zt"] - dl - ECU_BOMBE * np.clip(x / (ECU["w"] - dl), 0, 1) ** 2
    champ = sstep(-0.005, 0.005, hw_in - x) * sstep(-0.005, 0.005, haut_in - z) * face
    t = np.clip((z - (ECU["zp"] + 1.8 * dl)) / (ECU["zt"] - ECU["zp"] - 2.8 * dl), 0, 1)
    email = mixc(c01((40, 24, 118))[None, :].repeat(len(z), 0), c01((112, 86, 226)), sstep(0.1, 1.0, t))
    T.C[:] = mixc(T.C, email, champ)
    T.R[:] = T.R * (1 - champ) + 0.12 * champ
    T.M[:] = T.M * (1 - champ)
    T.H[:] = T.H - 0.01 * champ
    rg = np.hypot(T.P[:, 0], z - ZC_GEMME_ECU)
    serti = sstep(0.095, 0.103, rg) * (1 - sstep(0.138, 0.146, rg)) * champ
    T.C[:] = mixc(T.C, c01((255, 214, 80)), serti)
    T.M[:] = T.M + 0.25 * serti
    T.H[:] = T.H + 0.012 * serti


def motif_cadran(T):
    """graduations sombres (16 + 4 grandes, larges et adoucies) + couronne moletée du cadran (Anim_Cadran)"""
    px, pz = T.P[:, 0], T.P[:, 2] - ZC_PORTE
    rr = np.hypot(px, pz)
    ang = np.arctan2(pz, px)
    face = (T.N[:, 1] < -0.8).astype(np.float32)
    r = 0.33
    a = np.abs(np.mod(ang * 16 / (2 * np.pi) + 0.5, 1.0) - 0.5)
    trait16 = (1 - sstep(0.12, 0.2, a)) * sstep(r - 0.125, r - 0.11, rr) * (1 - sstep(r - 0.06, r - 0.045, rr))
    a4 = np.abs(np.mod(ang * 4 / (2 * np.pi) + 0.5, 1.0) - 0.5)
    grand = (1 - sstep(0.035, 0.055, a4)) * sstep(r - 0.17, r - 0.155, rr) * (1 - sstep(r - 0.06, r - 0.045, rr))
    anneau = 1 - sstep(0.008, 0.016, np.abs(rr - (r - 0.19)))
    m = np.clip(np.maximum(np.maximum(trait16, grand), anneau) * face, 0, 1)
    T.C[:] = mixc(T.C, c01((124, 58, 10)), m * 0.9)
    T.R[:] = T.R * (1 - m) + 0.45 * m
    T.H[:] = T.H - 0.008 * m
    # moletage du bord (faces radiales)
    rad = (np.abs(T.N[:, 1]) < 0.4).astype(np.float32) * (rr > 0.28)
    s = 0.5 + 0.5 * np.cos(ang * 40)
    T.C[:] = T.C * (1 - 0.2 * rad * s)[:, None]
    T.H[:] = T.H - 0.006 * rad * s


def motif_rayons(T):
    """dessus du plateau : soleil de rayons orange clair / orange (motif « légendaire »), centré sur la gemme"""
    m = ((T.N[:, 2] > 0.97) & (T.P[:, 2] > Z_COUV + 0.05)).astype(np.float32)
    ang = np.arctan2(T.P[:, 1], T.P[:, 0])
    rr = np.hypot(T.P[:, 0], T.P[:, 1] * 1.25)
    k = 16
    a = np.abs(np.mod(ang * k / (2 * np.pi), 1.0) - 0.5) * 2         # 0 au milieu d'un rayon, 1 au bord
    rayon = sstep(0.42, 0.58, a)
    fondu = sstep(0.5, 0.75, rr) * (1 - sstep(1.1, 1.7, rr) * 0.55)
    T.C[:] = mixc(T.C, c01((255, 192, 70)), rayon * fondu * m * 0.7)
    T.C[:] = mixc(T.C, c01((248, 108, 10)), (1 - rayon) * fondu * m * 0.32)
    T.C[:] = mixc(T.C, c01((255, 214, 110)), (1 - sstep(0.55, 1.15, rr)) * m * 0.55)
    # v4 : filet d'or fin à 0,1 du bord du plateau (cadre du soleil)
    d = d_rr_np(T.P[:, 0], T.P[:, 1], X - 0.42 - 0.07, Y - 0.42 - 0.07, R - 0.16 - 0.07)
    f = trait(d + 0.09, 0.011, 0.007) * m
    poser_filet(T, f, np.clip(trait(d + 0.09, 0.022, 0.008) * m - f, 0, 1), 0.35)


def motif_porte(T):
    """face de la porte : émail indigo, coeur lumineux, rayons doux, cercle d'or ; v4 : 12 index d'or (barrettes aux
    4 points cardinaux, perles ailleurs) façon cadran de montre"""
    px, pz = T.P[:, 0], T.P[:, 2] - ZC_PORTE
    rr = np.hypot(px, pz)
    porte = ((T.N[:, 1] < -0.8) & (rr < 0.64) & (np.abs(T.P[:, 0]) < 0.7)).astype(np.float32)
    T.C[:] = mixc(T.C, c01((124, 96, 236)), porte * (1 - sstep(0.3, 0.6, rr)) * 0.55)
    ang = np.arctan2(pz, px)
    ray = sstep(0.35, 0.65, np.abs(np.mod(ang * 24 / (2 * np.pi), 1.0) - 0.5) * 2)
    T.C[:] = T.C * (1 + porte * (ray - 0.5) * 0.14)[:, None]
    anneau = (1 - sstep(0.012, 0.024, np.abs(rr - 0.47))) * porte
    T.C[:] = mixc(T.C, c01((255, 196, 56)), anneau)
    T.M[:] = T.M * (1 - anneau) + 0.25 * anneau
    T.H[:] = T.H - 0.008 * anneau
    # index
    k = np.round(ang / (np.pi / 6))
    a_k = k * (np.pi / 6)
    rho, tau = rr * np.cos(ang - a_k), rr * np.sin(ang - a_k)
    cardinal = (np.mod(k, 3) == 0)
    barre = (1 - sstep(0.013, 0.019, np.abs(tau))) * (1 - sstep(0.03, 0.036, np.abs(rho - 0.535)))
    perle = 1 - sstep(0.017, 0.023, np.hypot(rho - 0.535, tau))
    idx = np.where(cardinal, barre, perle) * porte
    T.C[:] = mixc(T.C, c01((255, 214, 92)), idx)
    T.M[:] = T.M * (1 - idx) + 0.25 * idx
    T.R[:] = T.R * (1 - idx) + 0.15 * idx
    T.H[:] = T.H + 0.012 * idx


def motif_gache(T):
    """gâche des moraillons : fente sombre où s'accroche le moraillon ; v4 : cadre d'or (bord + biseau)"""
    for sx in (-1, 1):
        px, pz = T.P[:, 0] - sx * X_MORA, T.P[:, 2] - (HC - 0.4)
        zone = ((np.abs(px) < 0.23) & (np.abs(pz) < 0.23) & (T.P[:, 1] < -Y + 0.015)).astype(np.float32)
        d = d_rr_np(px, pz, 0.2, 0.2, 0.07)
        face = (T.N[:, 1] < -0.8).astype(np.float32)
        cadre = zone * np.maximum(1 - face, sstep(-0.05, -0.042, d))
        poser_or(T, cadre, np.where(face > 0.5, 0.15, T.N[:, 2]), relief=0.006 * face, k_arete=0.6)
        T.C[:] = mixc(T.C, T.C * 0.6, trait(d + 0.05, 0.006, 0.005) * zone * face * 0.6)
        dd = np.maximum(np.abs(px) - 0.075, np.abs(pz) - 0.03)
        m = (1 - sstep(-0.006, 0.006, dd)) * (T.N[:, 1] < -0.8)
        T.C[:] = mixc(T.C, c01((18, 12, 26)), m)
        T.H[:] = T.H - 0.015 * m


def motif_facettes(T):
    """v4 : rayons taillés de la couronne : un pan clair, un pan ambré (la lumière peinte « tourne » avec la
    couronne : effet de scintillement quand elle pivote), arête vive claire (arêtes), dessous chaud"""
    phi = np.arctan2(T.P[:, 1], T.P[:, 0])
    s = T.N[:, 0] * (-np.sin(phi)) + T.N[:, 1] * np.cos(phi)
    dessus = (T.N[:, 2] > 0.2).astype(np.float32)
    T.C[:] = mixc(T.C, c01((255, 238, 150)), sstep(0.05, 0.3, s) * dessus * 0.6)
    T.C[:] = mixc(T.C, c01((222, 128, 12)), sstep(-0.05, -0.3, s) * dessus * 0.5)


SPECS = {
    "Orange_Fonce": dict(type="laque", base=(242, 84, 14), clair=(255, 124, 30), sombre=(198, 50, 10),
                         eclat=(255, 170, 112), rugo=0.4, k_arete=0.6, k_haut=0.5, reflet=0.0, ao=0.55,
                         teinte_ao=OMBRE_ORANGE, degrade=0.0, motifs=[motif_filet_colonne, motif_bagues]),
    "Orange": dict(type="laque", base=(255, 122, 8), clair=(255, 178, 46), sombre=(240, 80, 8),
                   eclat=(255, 216, 150), rugo=0.2, reflet=0.16, h_reflet=0.84, ao=0.55, teinte_ao=OMBRE_ORANGE,
                   degrade=0.0, motifs=[motif_panneaux, motif_facade, motif_soleil_dos]),
    "Orange_C": dict(type="laque", base=(255, 130, 12), clair=(255, 182, 52), sombre=(242, 92, 10),
                     eclat=(255, 220, 160), z0=HL, z1=Z_COUV + 0.1, rugo=0.2, k_haut=0.55, ao=0.55,
                     teinte_ao=OMBRE_ORANGE, degrade=0.0),
    "Orange_Plateau": dict(type="laque", base=(255, 130, 12), clair=(255, 182, 52), sombre=(242, 92, 10),
                           eclat=(255, 220, 160), z0=HL, z1=Z_COUV + 0.1, rugo=0.2, k_haut=0.55, ao=0.55,
                           teinte_ao=OMBRE_ORANGE, degrade=0.0, motifs=[motif_rayons]),
    "Or": dict(OR, motifs=[motif_socle]),
    "Or_Bande": dict(OR, motifs=[motif_bande]),
    "Or_Lunette": dict(OR, motifs=[motif_lunette]),
    "Or_Moraillon": dict(OR, motifs=[motif_moraillon]),
    "Or_Clair": OR_CLAIR,
    "Or_Couronne": dict(OR, eclat=(255, 236, 140), k_spec=0.75, k_arete=0.55, k_horizon=0.9, ao=0.25),
    "Or_Rayons": dict(OR, eclat=(255, 236, 150), k_spec=0.55, k_arete=0.75, k_horizon=0.6, ao=0.2,
                      motifs=[motif_facettes]),
    "Or_Ecusson": dict(OR, k_spec=0.45, motifs=[motif_ecusson]),
    "Or_Cadran": dict(OR, base=(252, 184, 40), ao=0.35, motifs=[motif_cadran]),
    "Sombre": dict(type="cartoon", base=(62, 40, 150), clair=(98, 74, 206), sombre=(30, 18, 86),
                   eclat=(176, 156, 255), rugo=0.14, metal=0.0, ao=0.45, k_arete=0.6, var=0.0,
                   teinte_ao=(0.45, 0.35, 0.8), motifs=[motif_porte, motif_gache]),
    "Dessous": dict(type="uni", base=(44, 30, 46), rugo=0.85),
    "Interieur": dict(type="velours", base=(132, 54, 184), sombre=(48, 16, 82), bouton=(255, 204, 72),
                      degrade=0.0, ao=0.35, teinte_ao=(0.5, 0.25, 0.65)),
    "Dessous_C": dict(type="velours", base=(132, 54, 184), sombre=(48, 16, 82), bouton=(255, 204, 72),
                      degrade=0.0, ao=0.15, teinte_ao=(0.5, 0.25, 0.65)),
}


def _voisin(a, dy, dx):
    return np.roll(np.roll(a, -dy, axis=0), -dx, axis=1)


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


def normale_depuis_hauteur(H, P, valide, s):
    def grad(axis):
        d = (0, 1) if axis == 1 else (1, 0)
        hp, hm = _voisin(H, *d), _voisin(H, -d[0], -d[1])
        pp, pm = _voisin(P, *d), _voisin(P, -d[0], -d[1])
        vp, vm = _voisin(valide, *d), _voisin(valide, -d[0], -d[1])
        # v4 : pente divisée par la VRAIE distance 3D entre texels (pas un pas moyen) : les îlots agrandis, réduits
        # ou projetés en biais (arrondis) gardent le même relief -> plus de couture sur les coins du socle
        lp, lm = np.linalg.norm(pp - P, axis=-1), np.linalg.norm(pm - P, axis=-1)
        okp = vp & (lp < 3 * s) & (lp > 0.2 * s)
        okm = vm & (lm < 3 * s) & (lm > 0.2 * s)
        lp, lm = np.maximum(lp, 1e-6), np.maximum(lm, 1e-6)
        return np.where(okp & okm, (hp - hm) / (lp + lm), np.where(okp, (hp - H) / lp, np.where(okm, (H - hm) / lm, 0)))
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


def combler(img, masque):
    """v4 : remplit TOUT le vide de l'atlas (pousser-tirer) : plus de noir entre les îlots, donc pas de bord noirci
    quand Roblox réduit la texture (mipmaps) pour une caisse vue de loin"""
    h, w, c = img.shape
    if masque.all() or h < 2 or w < 2:
        return img
    m = masque.astype(np.float32)
    s = (img * m[..., None]).reshape(h // 2, 2, w // 2, 2, c).sum(axis=(1, 3))
    n = m.reshape(h // 2, 2, w // 2, 2).sum(axis=(1, 3))
    petit = s / np.maximum(n, 1e-6)[..., None]
    petit = combler(petit, n > 0)
    haut = petit.repeat(2, 0).repeat(2, 1)
    return np.where(masque[..., None], img, haut)


def reduire(img):
    """v4 : 2048 -> 1024 (moyenne de chaque carré SUR x SUR)"""
    h, w, c = img.shape
    return img.reshape(h // SUR, SUR, w // SUR, SUR, c).mean(axis=(1, 3))


def peindre(D, tex_s, hauteur_totale):
    tex_s = tex_s / SUR                               # v4 : on peint en RES_C (2048)
    Z = np.rint(D["id"][..., 0] * 255).astype(np.int32)
    P = (D["pos"][..., :3] - 0.5) * ECH
    N = D["nor"][..., :3] * 2 - 1
    N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    B = D["bord"][..., 0]
    AO = np.clip(D["ao"][..., 0], 0, 1)
    valide = Z > 0
    AO = flou_continu(AO, P, valide, tex_s, 3 * SUR)
    if "ao2" in D:
        # v4 : ombre de contact (nette, courte) par-dessus l'ombre douce : les pièces « posent » vraiment
        AOc = flou_continu(np.clip(D["ao2"][..., 0], 0, 1), P, valide, tex_s, SUR)
        AO = AO * (0.5 + 0.5 * sstep(0.15, 0.97, AOc))
    B = flou_continu(B, P, valide, tex_s, 2 * SUR)          # v3 : arêtes claires adoucies (pas de crénelage en gros plan)
    C = np.zeros((RES_C, RES_C, 3), np.float32)
    Rg = np.full((RES_C, RES_C), 0.5, np.float32)
    M = np.zeros((RES_C, RES_C), np.float32)
    H = np.zeros((RES_C, RES_C), np.float32)
    nom_de = {i: z for z, i in ZID.items()}
    for zid in np.unique(Z[valide]):
        z = nom_de.get(int(zid))
        sp = dict(SPECS.get(z, {"type": "uni", "base": (255, 0, 255)}))
        msk = Z == zid
        T = Toile(P[msk], N[msk], B[msk], AO[msk])
        typ = sp.pop("type")
        aof = sp.pop("ao", 0.5)
        motifs = sp.pop("motifs", [])
        degrade = sp.pop("degrade", 0.1)
        teinte = np.array(sp.pop("teinte_ao", (0.0, 0.0, 0.0)), np.float32)
        TYPES[typ](T, **sp)
        for mf in motifs:
            mf(T)
        g = 1 - degrade + degrade * np.clip(T.P[:, 2] / hauteur_totale, 0, 1)
        # v3 : occlusion teintée : dans l'ombre, la couleur tend vers C * teinte (rouge profond pour l'orange,
        # ambre pour l'or) au lieu de noircir (teinte 0 = comportement v2)
        k = (aof * (1 - sstep(0.0, 0.85, T.AO)))[:, None]
        T.C *= g[:, None]
        T.C[:] = T.C * (1 - k) + T.C * teinte[None, :] * k
        C[msk], Rg[msk], M[msk], H[msk] = T.C, T.R, T.M, T.H
    Nrm = normale_depuis_hauteur(H, P, valide, tex_s)
    vd = dilater(valide[..., None].astype(np.float32), valide, 24 * SUR)[..., 0] > 0.5
    C, Rg, M, Nrm = [reduire(combler(dilater(x, valide, 24 * SUR), vd)) for x in (C, Rg[..., None], M[..., None], Nrm)]
    Nrm = Nrm * 2 - 1
    Nrm = Nrm / np.maximum(np.linalg.norm(Nrm, axis=-1, keepdims=True), 1e-6) * 0.5 + 0.5
    return np.clip(C, 0, 1), np.clip(Rg[..., 0], 0.05, 1), np.clip(M[..., 0], 0, 0.3), Nrm


def ecrire_png(chemin, tab):
    """tab : (h, w, 3|4) en 0-255, ligne 0 = HAUT de l'image"""
    tab = np.ascontiguousarray(np.clip(np.rint(tab), 0, 255).astype(np.uint8))
    h, w, c = tab.shape
    brut = b"".join(b"\x00" + tab[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    typ = 6 if c == 4 else 2
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, typ, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 6)) + bloc(b"IEND", b""))


def lire_png(chemin):
    """-> (h, w, 4) float 0-1, ligne 0 = HAUT (valeurs stockées, sRGB pour un PNG 8 bits)"""
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()


def sauver_texture(chemin, rgb):
    """rgb (RES, RES, 3) 0-1, convention Blender (ligne 0 = BAS) -> PNG"""
    ecrire_png(chemin, rgb[::-1] * 255.0)


def mat_cuit(nom, dossier=DOSSIER):
    m = bpy.data.materials.new(nom)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(suffixe, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(dossier, "%s_%s.png" % (ID, suffixe)), check_existing=False)
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t
    nt.links.new(tex("Couleur", False).outputs[0], b.inputs["Base Color"])
    nt.links.new(tex("Metal", True).outputs[0], b.inputs["Metallic"])
    nt.links.new(tex("Rugosite", True).outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normale", True).outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def mat_neon(nom, couleur, force=6.0):
    m = bpy.data.materials.new(nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(couleur)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    b.inputs["Roughness"].default_value = 0.3
    return m


TEXTUREES = ("Corps", "Couvercle", "Serrure", "Anim_Cadran", "Anim_Couronne_C")


def suit_couvercle(n):
    return n == "Couvercle" or (n.startswith(("Neon_", "Anim_")) and n.endswith("_C"))


def finaliser_materiaux(objs):
    mc = mat_cuit(PRE + "Caisse_v4")
    for n, o in objs.items():
        if n in TEXTUREES:
            o.data.materials.clear()
            o.data.materials.append(mc)
        elif n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon(PRE + "Neon_v4", ACCENT))


# ------------------------------------------------------------------------------------------------ CHARNIÈRE
def mat_ouverture(cfg, angle_deg):
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    axe = (B - A).normalized()
    return Matrix.Translation(A) @ Matrix.Rotation(math.radians(angle_deg), 4, axe) @ Matrix.Translation(-A)


def bvh(objs, M=None, exclure=None):
    vs, fs = [], []
    for o in objs:
        me = o.data
        base = len(vs)
        for v in me.vertices:
            p = o.matrix_world @ v.co
            vs.append(M @ p if M is not None else p)
        for p in me.polygons:
            if exclure and exclure(o.matrix_world @ p.center):
                continue
            fs.append([base + i for i in p.vertices])
    return BVHTree.FromPolygons(vs, fs)


def angle_max_libre(objs, cfg):
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    axe = (B - A).normalized()

    def pres_axe(c):
        d = (c - A) - axe * (c - A).dot(axe)
        return d.length < cfg["rayon_charniere"] + 0.12
    fixes = [o for n, o in objs.items() if not n.startswith("Marqueur") and n != "Serrure" and not suit_couvercle(n)]
    mobiles = [o for n, o in objs.items() if suit_couvercle(n)]
    t_fixe = bvh(fixes, exclure=pres_axe)
    dernier = 0
    for ang in range(5, 181, 5):
        if t_fixe.overlap(bvh(mobiles, M=mat_ouverture(cfg, ang), exclure=pres_axe)):
            break
        dernier = ang
    return dernier


def poser_couvercle(objs, cfg, angle):
    M = mat_ouverture(cfg, angle)
    for n, o in objs.items():
        if suit_couvercle(n):
            o.matrix_world = M


# ------------------------------------------------------------------------------------------------ EXPORT + FICHE
def exporter_fbx(objs, chemin):
    vl = bpy.context.view_layer
    for o in bpy.context.scene.objects:
        o.select_set(False)
    liste = list(objs.values())
    for o in liste:
        o.select_set(True)
    vl.objects.active = liste[0]
    bpy.ops.export_scene.fbx(filepath=chemin, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
                             mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    print("   FBX", chemin, os.path.getsize(chemin), "octets")


def verifier_fbx(chemin, objs):
    """réimport dans une scène à part : mêmes pièces, même taille ?"""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=chemin)
    neufs = [o for o in bpy.data.objects if o not in avant]
    mn, mx = boite([o for o in neufs if not o.name.startswith("Marqueur")])
    noms = sorted(o.name for o in neufs)
    taille = mx - mn
    for o in neufs:
        bpy.data.objects.remove(o, do_unlink=True)
    print("   réimport FBX : %d objets, taille %.3f x %.3f x %.3f" % (len(noms), taille.x, taille.y, taille.z))
    return noms, taille


def vers_roblox(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


def ecrire_fiche(objs, cfg, angle_libre, tex_s, reimport):
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx = boite(list(pieces.values()))
    tri = {n: triangles(o) for n, o in pieces.items()}
    mk = {n: list(sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
          for n, o in objs.items() if n.startswith("Marqueur")}
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    fiche = {
        "id": ID,
        "nom_jeu": NOM_JEU,
        "version": VERSION,
        "unites": "1 unité Blender = 1 stud. Roblox (x, y, z) = Blender (x, z, -y) : l'avant de la caisse regarde +Z "
                  "dans Roblox (-Y dans Blender). Si l'import n'arrive pas à la bonne taille, multiplier par "
                  "taille_studs.x / largeur importée (contrôle : distance Charniere_A-Charniere_B ci-dessous).",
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
        "serrure": "2 moraillons dorés à cheval sur la fente (à gauche et à droite de la porte), UNE seule pièce "
                   "Serrure : elle suit le couvercle pendant les secousses puis s'envole à l'ouverture. Sous chaque "
                   "moraillon, une gâche sombre reste sur le Corps.",
        "animations": [
            {"piece": "Anim_Couronne_C", "pivot": "Marqueur_Pivot_Couronne", "axe_roblox": [0, 1, 0],
             "type": "rotation", "angle": 360, "duree": 12, "vitesse": 30, "moment": "attente", "va_et_vient": False,
             "suit": "Couvercle",
             "note": "couronne-soleil d'or (demi-jonc + 16 rayons taillés) autour de la gemme du couvercle : un tour "
                     "en 12 s, en boucle, sur le socle, dans le menu ET pendant l'ouverture (suffixe _C + champ "
                     "suit). Rien ne la touche en tournant (rayons au-dessus du plateau)."},
            {"piece": "Anim_Couronne_C", "type": "translation", "deplacement": [0, 0.06, 0], "duree": 4,
             "moment": "attente", "phase": 0, "suit": "Couvercle",
             "note": "v4 : la couronne lévite doucement (monte de 0,06 stud et redescend, 4 s), en même temps qu'elle "
                     "tourne : les 2 entrées « attente » de la même pièce se composent (Monde.lua et Ouverture.lua le "
                     "font déjà). Elle ne touche jamais rien (vérifié : 0 à 0,06 stud au-dessus de sa pose)."},
            {"piece": "Anim_Couronne_C", "pivot": "Marqueur_Pivot_Couronne", "axe_roblox": [0, 1, 0],
             "type": "rotation", "angle": 360, "duree": 0.9, "moment": "ouverture", "va_et_vient": False,
             "suit": "Couvercle",
             "note": "v4 : à l'ouverture, un dernier tour rapide qui ralentit (0,9 s), par-dessus la rotation lente."},
            {"piece": "Anim_Cadran", "pivot": "Marqueur_Pivot_Cadran", "axe_roblox": [0, 0, 1], "type": "oscillation",
             "angle": 25, "duree": 5, "moment": "attente", "va_et_vient": True, "phase": 0.25,
             "note": "volant de la porte en attente : il cherche la combinaison (+-25°, angle * sin, doux, 5 s ; "
                     "phase 0,25 : il ne part pas en même temps que la lévitation de la couronne)."},
            {"piece": "Anim_Cadran", "pivot": "Marqueur_Pivot_Cadran", "axe_roblox": [0, 0, 1], "type": "rotation",
             "angle": 720, "duree": 1.3, "moment": "secousses", "va_et_vient": False,
             "note": "pendant les secousses : 2 tours de volant qui ralentissent. Neon_Coeur (au centre) est rond : il "
                     "reste fixe sans que ça se voie."},
        ],
        "effets": {
            "couleur_signature": [255, 150, 28],
            "couleur_secondaire": [255, 226, 120],
            "eclats": ["Marqueur_Eclat_1_C", "Marqueur_Eclat_2_C", "Marqueur_Eclat_3", "Marqueur_Eclat_4",
                       "Marqueur_Eclat_5", "Marqueur_Eclat_6", "Marqueur_Eclat_7", "Marqueur_Eclat_8"],
            "eclats_detail": "1_C = sommet de la gemme du couvercle, 2_C = gemme de l'écusson, 3 = coeur du volant, "
                             "4 / 5 = cabochons des colonnes avant (gauche / droite), 6 = boulon haut-droit de la "
                             "porte, 7 / 8 (v4) = coins avant du socle d'or (gauche / droite). « _C » = suit le "
                             "couvercle.",
            "lueur": "Marqueur_Lueur",
            "lueur_detail": "0,9 stud devant la porte, à hauteur du couvercle : PointLight chaude (255,170,60), "
                            "Range ~8, Brightness ~1,2, Shadows off.",
            "jaillissement": "Marqueur_Jaillissement",
            "ambiance": "Attente : de fines paillettes d'or qui montent lentement autour du coffre et quelques braises "
                        "orange qui flottent (la chaleur d'un trésor), la couronne-soleil qui tourne et lévite, une "
                        "étincelle de temps en temps sur les gemmes et les coins du socle. Ouverture : la couronne "
                        "fait un dernier tour rapide, un geyser de lumière dorée jaillit du fond, une pluie de "
                        "paillettes d'or et de petites pièces, et un anneau d'onde orange qui s'élargit au sol."},
        "textures": {"Couleur": "%s_Couleur.png" % ID, "Normale": "%s_Normale.png" % ID,
                     "Rugosite": "%s_Rugosite.png" % ID, "Metal": "%s_Metal.png" % ID,
                     "sur": list(TEXTUREES),
                     "note": "un seul atlas 1024 pour les 5 pièces texturées (SurfaceAppearance identique) ; normale "
                             "tangente OpenGL (Y+) ; Metal <= 0,3 partout (l'or est PEINT : reflets, point d'éclat et "
                             "arêtes claires sont dans la couleur) ; les Neon_* n'ont pas de texture",
                     "studs_par_pixel": round(tex_s, 4)},
        "accent_vitrine": list(ACCENT),
        "triangles_total": sum(tri.values()),
        "reimport_fbx": {"objets": reimport[0], "taille": [round(reimport[1].x, 3), round(reimport[1].y, 3),
                                                            round(reimport[1].z, 3)]},
    }
    for n, o in pieces.items():
        e = {"triangles": tri[n]}
        if n == "Corps":
            e["role"] = "fixe (tout ce qui ne bouge pas)"
        elif n == "Couvercle":
            e["role"] = "s'ouvre autour de la charnière"
        elif n == "Serrure":
            e["role"] = "suit le couvercle, puis saute à l'ouverture"
        elif n.startswith("Anim_"):
            e["role"] = "pièce animée texturée (voir animations), fixe sinon"
            e["suit"] = "Couvercle" if suit_couvercle(n) else "Corps"
        else:
            e["role"] = "Neon : le jeu choisit la couleur (rareté)"
            e["suit"] = "Couvercle" if suit_couvercle(n) else "Corps"
        pmn, pmx = boite([o])
        e["centre_blender"] = [round(x, 3) for x in (pmn + pmx) / 2]
        fiche["pieces"][n] = e
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    return fiche


# ------------------------------------------------------------------------------------------------ RENDUS
def camera_auto(direction, lens, remplir, res, objs, vise_decal=(0, 0, 0), vise=None):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    cd = bpy.data.cameras.new(PRE + "Cam")
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cam = bpy.data.objects.new(PRE + "Cam", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam
    mn, mx = boite(objs)
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    c = Vector(vise) if vise is not None else (mn + mx) / 2 + Vector(vise_decal)
    d = Vector(direction).normalized()
    dist = (mx - mn).length * lens / 30.0
    cd.clip_start, cd.clip_end = 0.05, 800
    for it in range(10):
        cam.location = c + d * dist
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        pr = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(p.x for p in pr), max(p.x for p in pr)
        y0, y1 = min(p.y for p in pr), max(p.y for p in pr)
        if vise is None:
            cx, cy = (x0 + x1) / 2 - 0.5, (y0 + y1) / 2 - 0.5
            asp = res[1] / res[0]
            cd.shift_x += cx * (1.0 if res[0] >= res[1] else res[0] / res[1])
            cd.shift_y += cy * (asp if res[0] >= res[1] else 1.0)
        k = max((x1 - x0) / remplir[0], (y1 - y0) / remplir[1])
        dist *= 0.35 + 0.65 * k
    return cam


def dir_angles(azimut, elevation):
    a, e = math.radians(azimut), math.radians(elevation)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def lampe(nom, pos, vise, energie, taille, couleur=(1, 1, 1), typ="AREA"):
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
    bpy.context.scene.collection.objects.link(o)
    if nom in SANS_REFLET or "tout" in SANS_REFLET:
        o.visible_glossy = False
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def monde_degrade(bas, haut, force=1.0):
    w = bpy.context.scene.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.42, 0.75
    ramp.color_ramp.elements[0].color = lin(bas)
    ramp.color_ramp.elements[1].color = lin(haut)
    nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = force


def nettoyer_studio():
    for o in list(bpy.context.scene.objects):
        if o.name.startswith((PRE + "Studio_", PRE + "Cam", PRE + "Sol")):
            bpy.data.objects.remove(o, do_unlink=True)
    for o in bpy.context.scene.objects:
        o.is_holdout = False


def regler_rendu(ech, transparent=False):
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
    sc.view_settings.exposure = 0.0
    sc.render.film_transparent = transparent
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    sc.render.image_settings.color_depth = "8"


def sol(nom="Sol", couleur=(236, 240, 248), capteur=True, damier=None, rugo=0.55):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=150)
    me = bpy.data.meshes.new(PRE + nom)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new(PRE + nom)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin(couleur)
    b.inputs["Roughness"].default_value = rugo
    if damier:
        ch = nt.nodes.new("ShaderNodeTexChecker")
        ch.inputs["Scale"].default_value = 1.0 / damier[2]
        ch.inputs["Color1"].default_value = lin(damier[0])
        ch.inputs["Color2"].default_value = lin(damier[1])
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], ch.inputs["Vector"])
        nt.links.new(ch.outputs["Color"], b.inputs["Base Color"])
    me.materials.append(m)
    o = bpy.data.objects.new(PRE + nom, me)
    bpy.context.scene.collection.objects.link(o)
    o.is_shadow_catcher = capteur
    # v3 : le sol n'apparaît pas dans les reflets (Roblox ne reflète que le ciel, jamais le sol) : sinon le grand
    # sol blanc voile la laque orange en saumon sur toutes les faces verticales
    o.visible_glossy = SOL_REFLET
    return o


def appliquer_neons(objs, couleur, force):
    for n, o in objs.items():
        if n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon(PRE + "NeonRendu_" + n, couleur, force))


def rendre(chemin):
    sc = bpy.context.scene
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    sc.render.filepath = chemin
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("   rendu %.1f s -> %s" % (time.time() - t0, os.path.basename(chemin)))


def flou_boite(img, r):
    if r < 1:
        return img

    def axe(a, ax):
        pad = [(0, 0)] * a.ndim
        pad[ax] = (r + 1, r)
        p = np.pad(a, pad, mode="edge")
        c = np.cumsum(p, axis=ax, dtype=np.float64)
        n = a.shape[ax]
        hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax)
        lo = np.take(c, np.arange(0, n), axis=ax)
        return ((hi - lo) / (2 * r + 1)).astype(np.float32)
    return axe(axe(img, 0), 1)


def flou_gauss(img, r):
    for _ in range(3):
        img = flou_boite(img, max(1, int(r / 1.7)))
    return img


FOND_CLAIR = dict(haut=(104, 170, 255), bas=(224, 236, 255), lueur=((255, 255, 255), 0.6), centre=(0.5, 0.52),
                  rayon=0.7)
FOND_SOMBRE = dict(haut=(18, 16, 36), bas=(44, 38, 74), centre=(0.5, 0.5), rayon=0.6)
TEINTE_OMBRE = (96, 120, 190)


def fond_degrade(w, h, f, lueur=None):
    """fond 2D (0-1 sRGB) : dégradé vertical haut -> bas + halo doux (mêmes réglages que les autres caisses)"""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = sstep(0.0, 1.0, yy / h)[..., None]
    img = c01(f["haut"]) * (1 - t) + c01(f["bas"]) * t
    lu = lueur if lueur is not None else f.get("lueur")
    if lu:
        col, k = lu
        cx, cy = f["centre"]
        d = np.hypot((xx - cx * w) / h, (yy - cy * h) / h) / f["rayon"]
        g = np.clip(1 - d, 0, 1) ** 2 * k
        img = img * (1 - g[..., None]) + c01(col) * g[..., None]
    return np.clip(img, 0, 1)


def composer(rendu, fond, sortie, neon=None, k_glow=0.0):
    A = lire_png(rendu)
    rgb, a = A[..., :3], A[..., 3:4]
    out = rgb * a + fond * (1 - a)
    # ombre du capteur (pixels noirs) : teintée de bleu, jamais un aplat gris
    ombre = (rgb.max(axis=-1, keepdims=True) < 0.02) * a
    out = out * (1 - ombre) + fond * (1 - ombre * 0.85 * (1 - c01(TEINTE_OMBRE))) * ombre
    if neon is not None and k_glow > 0:
        Nn = lire_png(neon)
        h, w = out.shape[:2]
        nh, nw = Nn.shape[:2]
        g = Nn[..., :3] * Nn[..., 3:4]
        if (nh, nw) != (h, w):
            g = np.repeat(np.repeat(g, h // nh, axis=0), w // nw, axis=1)
        glow = flou_gauss(g, h * 0.012) * 0.6 + flou_gauss(g, h * 0.04) * 0.4
        out = 1 - (1 - out) * (1 - np.clip(glow * k_glow, 0, 1))
    ecrire_png(sortie, np.clip(out, 0, 1) * 255.0)


def projeter(cam, p):
    """point 3D -> pixel (x, y) du rendu (y = 0 en haut)"""
    sc = bpy.context.scene
    v = world_to_camera_view(sc, cam, Vector(p))
    return v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y


def pos_marqueur(objs, nom, cfg=None, angle=0.0):
    o = objs[nom]
    p = o.matrix_world @ (sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
    if cfg is not None and angle and nom.endswith("_C"):
        p = mat_ouverture(cfg, angle) @ p
    return p


def _etoile(XX, YY, cx, cy, r, diag=False):
    dx, dy = XX - cx, YY - cy
    if diag:
        dx, dy = (dx + dy) * 0.7071, (dx - dy) * 0.7071
    return etincelle_masque(dx, dy, 0.0, 0.0, r)


def effets_2d(chemin, etincelles=(), faisceau=None):
    """v3 : illustre sur un rendu les effets que le jeu codera (aux marqueurs) : étincelles (x, y, r) qui
    scintillent sur les parties brillantes et le faisceau du jaillissement ((x0, y0), (x1, y1), largeur, couleur, k)"""
    out = lire_png(chemin)[..., :3]
    h, w = out.shape[:2]
    YY, XX = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    if faisceau:
        (x0, y0), (x1, y1), larg, col, k = faisceau
        dx, dy = x1 - x0, y1 - y0
        L2 = dx * dx + dy * dy
        t = ((XX - x0) * dx + (YY - y0) * dy) / L2
        lat = np.abs((XX - x0) * dy - (YY - y0) * dx) / math.sqrt(L2)
        demi = larg * (0.5 + 0.45 * np.clip(t, 0, 1))
        g = np.exp(-2.2 * (lat / demi) ** 2) * sstep(-0.04, 0.06, t) * (1 - np.clip(t, 0, 1)) ** 1.4
        out = 1 - (1 - out) * (1 - np.clip(g * k, 0, 1)[..., None] * c01(col))
    for cx, cy, r in etincelles:
        d2 = (XX - cx) ** 2 + (YY - cy) ** 2
        halo = np.exp(-d2 / (2 * (r * 0.5) ** 2)) * 0.6
        out = 1 - (1 - out) * (1 - halo[..., None] * c01((255, 214, 120)))
        m = np.maximum(_etoile(XX, YY, cx, cy, r), _etoile(XX, YY, cx, cy, r * 0.5, diag=True) * 0.85)
        out = out * (1 - m[..., None]) + c01((255, 252, 236)) * m[..., None]
    ecrire_png(chemin, np.clip(out, 0, 1) * 255.0)


def passe_neons(objs, chemin, ech=16, demi=True):
    """rendu des néons seuls (le reste en « holdout ») : sert à faire la lueur en 2D"""
    sc = bpy.context.scene
    rx, ry = sc.render.resolution_x, sc.render.resolution_y
    ft, cm = sc.render.film_transparent, sc.render.image_settings.color_mode
    sm = sc.cycles.samples
    for o in sc.objects:
        if o.type == "MESH" and not o.name.startswith("Neon_"):
            o.is_holdout = True
    if demi:
        sc.render.resolution_percentage = 50
    sc.render.film_transparent = True
    sc.render.image_settings.color_mode = "RGBA"
    sc.cycles.samples = ech
    rendre(chemin)
    for o in sc.objects:
        o.is_holdout = False
    sc.render.resolution_percentage = 100
    sc.render.film_transparent, sc.render.image_settings.color_mode = ft, cm
    sc.cycles.samples = sm


def eclairage_studio(c, d_cam, k=1.0, froid=(0.82, 0.9, 1.0)):
    """clé en haut à gauche (vu de la caméra), contre-jour froid à droite, débouchage doux"""
    f = -d_cam
    droite = f.cross(Vector((0, 0, 1))).normalized()
    haut = droite.cross(f).normalized()
    lampe("Cle", c + (-droite * 5.5 + haut * 6.5 + d_cam * 5.0), c, 1500 * k, 5.0, (1.0, 0.97, 0.92))
    lampe("Contre", c + (droite * 6.0 + haut * 3.5 - d_cam * 6.0), c, 2600 * k, 3.0, froid)
    lampe("Appoint", c + (droite * 6.0 - haut * 0.5 + d_cam * 4.0), c, 520 * k, 8.0, (1.0, 0.98, 0.95))
    lampe("Dessus", c + Vector((0, 0, 9.0)), c, 260 * k, 8.0)


def rendus(objs, cfg, choix):
    sc = bpy.context.scene
    R_ = os.path.join(DOSSIER, "rendus")
    T_ = os.path.join(R_, "_travail")
    os.makedirs(T_, exist_ok=True)
    visibles = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    ech = 24 if RAPIDE else 128
    AZ, EL = -35.0, 22.0
    mn, mx = boite(visibles)
    c = (mn + mx) / 2

    def vitrine_base(sombre, od=None):
        od = od or objs
        vis = [o for n, o in od.items() if not n.startswith("Marqueur")]
        nettoyer_studio()
        regler_rendu(ech, transparent=True)
        monde_degrade((150, 156, 172) if not sombre else (34, 30, 52), (240, 240, 246) if not sombre else (70, 66, 104),
                      0.3 if not sombre else 0.5)
        sol(capteur=True)
        d = dir_angles(AZ, EL)
        eclairage_studio(c, d, 1.0 if not sombre else 0.9, (0.82, 0.9, 1.0) if not sombre else (0.6, 0.75, 1.0))
        appliquer_neons(od, NEON_VITRINE, 1.5 if not sombre else 2.6)
        cam = camera_auto(d, 50, (0.6, 0.74), (1920, 1080), vis)
        sc.view_settings.exposure = -0.35 if not sombre else -0.1
        return cam

    if "vitrine" in choix:
        vitrine_base(False)
        rendre(os.path.join(T_, "vitrine.png"))
        passe_neons(objs, os.path.join(T_, "vitrine_neon.png"))
        composer(os.path.join(T_, "vitrine.png"), fond_degrade(1920, 1080, FOND_CLAIR), os.path.join(R_, "vitrine.png"),
                 os.path.join(T_, "vitrine_neon.png"), 0.45)
    if "vitrine_sombre" in choix:
        cam = vitrine_base(True)
        rendre(os.path.join(T_, "vitrine_sombre.png"))
        passe_neons(objs, os.path.join(T_, "vitrine_sombre_neon.png"))
        fond = fond_degrade(1920, 1080, FOND_SOMBRE, lueur=((255, 150, 40), 0.16))
        composer(os.path.join(T_, "vitrine_sombre.png"), fond, os.path.join(R_, "vitrine_sombre.png"),
                 os.path.join(T_, "vitrine_sombre_neon.png"), 0.6)
        # étincelles aux marqueurs d'éclat (ce que le jeu fera de temps en temps sur la vitrine / l'écran d'ouverture)
        et = [projeter(cam, pos_marqueur(objs, n)) + (r,) for n, r in (("Marqueur_Eclat_1_C", 46),
              ("Marqueur_Eclat_4", 30), ("Marqueur_Eclat_6", 24), ("Marqueur_Eclat_2_C", 20))]
        effets_2d(os.path.join(R_, "vitrine_sombre.png"), et)
    if "ouverte" in choix:
        nettoyer_studio()
        regler_rendu(ech, transparent=True)
        poser_couvercle(objs, cfg, 110)
        objs["Serrure"].hide_render = True
        monde_degrade((34, 30, 52), (70, 66, 104), 0.7)
        sol(capteur=True)
        d = dir_angles(AZ + 5, 34)
        eclairage_studio(c, d, 0.85, (0.6, 0.75, 1.0))
        appliquer_neons(objs, ACCENT, 7.0)
        ci = Vector(cfg["centre_cavite"])
        lampe("Lueur_Interieur", ci + Vector((0, 0, 0.2)), ci + Vector((0, 0, 3)), 260, 1.0,
              tuple(lin(ACCENT)[:3]), typ="POINT")
        lampe("Lueur_Jaillit", ci + Vector((0, 0, 1.6)), ci + Vector((0, 3, 3)), 380, 1.4,
              tuple(lin(ACCENT)[:3]), typ="POINT")
        vis2 = [o for n, o in objs.items() if not n.startswith("Marqueur") and n != "Serrure"]
        cam = camera_auto(d, 50, (0.66, 0.86), (1920, 1080), vis2)
        rendre(os.path.join(T_, "ouverte.png"))
        passe_neons(objs, os.path.join(T_, "ouverte_neon.png"))
        fond = fond_degrade(1920, 1080, FOND_SOMBRE, lueur=((255, 160, 50), 0.24))
        composer(os.path.join(T_, "ouverte.png"), fond, os.path.join(R_, "ouverte.png"),
                 os.path.join(T_, "ouverte_neon.png"), 0.9)
        # jaillissement : colonne de lumière dorée depuis Marqueur_Jaillissement + paillettes + éclats des cabochons
        pj = pos_marqueur(objs, "Marqueur_Jaillissement")
        b0, b1 = projeter(cam, pj), projeter(cam, pj + Vector((0, 0, 5.5)))
        larg = abs(projeter(cam, pj + Vector((X - T_PAROI, 0, 0)))[0] - projeter(cam, pj - Vector((X - T_PAROI, 0, 0)))[0])
        import random
        alea = random.Random(7)
        et = [projeter(cam, pos_marqueur(objs, n)) + (r,) for n, r in (("Marqueur_Eclat_4", 30),
              ("Marqueur_Eclat_5", 24), ("Marqueur_Eclat_6", 20))]
        for k in range(7):
            q = pj + Vector((alea.uniform(-1.2, 1.2), alea.uniform(-0.6, 0.6), alea.uniform(1.6, 4.6)))
            et.append(projeter(cam, q) + (alea.uniform(12, 26),))
        effets_2d(os.path.join(R_, "ouverte.png"), et, (b0, b1, larg * 1.0, (255, 200, 96), 1.15))
        poser_couvercle(objs, cfg, 0)
        objs["Serrure"].hide_render = False
    if "gros_plan" in choix:
        nettoyer_studio()
        regler_rendu(ech, transparent=True)
        monde_degrade((150, 156, 172), (240, 240, 246), 0.3)
        sol(capteur=True)
        # v3 : le détail dont je suis le plus fier : la couronne-soleil, la gemme et l'écusson du couvercle
        d = dir_angles(-26, 30)
        eclairage_studio(c, d, 1.0)
        appliquer_neons(objs, NEON_VITRINE, 2.2)
        cible = [objs[n] for n in ("Anim_Couronne_C", "Neon_Gemme_C", "Neon_Ecusson_C")]
        cam = camera_auto(d, 85, (0.66, 0.7), (1920, 1080), cible, vise_decal=(0, 0, 0.0))
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (cam.location - Vector((0, -0.8, 2.85))).length
        cam.data.dof.aperture_fstop = 4.0
        sc.view_settings.exposure = -0.35
        rendre(os.path.join(T_, "gros_plan.png"))
        passe_neons(objs, os.path.join(T_, "gros_plan_neon.png"))
        fond = fond_degrade(1920, 1080, FOND_CLAIR)
        composer(os.path.join(T_, "gros_plan.png"), fond, os.path.join(R_, "gros_plan.png"),
                 os.path.join(T_, "gros_plan_neon.png"), 0.35)
    if "lobby" in choix:
        nettoyer_studio()
        regler_rendu(ech, transparent=False)
        monde_degrade((196, 222, 255), (92, 156, 246), 1.0)
        sol(capteur=False, damier=((242, 246, 255), (214, 228, 250), 4.0), rugo=0.45)
        d = dir_angles(-30, 16)
        sun = lampe("Soleil", c + Vector((-6, -4, 10)), c, 4.2, 2.0, (1.0, 0.97, 0.9), typ="SUN")
        appliquer_neons(objs, ACCENT, 3.0)
        camera_auto(d, 45, (0.54, 0.64), (1920, 1080), visibles, vise_decal=(0, 0, 0.3))
        rendre(os.path.join(R_, "lobby.png"))
    if "dos" in choix:
        # contrôle (pas livré) : 3/4 arrière droit, pour vérifier charnières, panneau arrière et couronne
        vitrine_base(False)
        nettoyer_studio()
        regler_rendu(ech, transparent=False)
        monde_degrade((150, 156, 172), (240, 240, 246), 0.6)
        d = dir_angles(150, 26)
        eclairage_studio(c, d, 1.0)
        camera_auto(d, 50, (0.6, 0.74), (1920, 1080), visibles)
        rendre(os.path.join(T_, "dos.png"))
    if "coin" in choix:
        # contrôle (pas livré) : coin avant gauche de près (socle, colonne, ceinture, moraillon), sans flou
        nettoyer_studio()
        regler_rendu(ech, transparent=False)
        monde_degrade((150, 156, 172), (240, 240, 246), 0.6)
        d = dir_angles(-34, 22)
        eclairage_studio(c, d, 1.0)
        appliquer_neons(objs, NEON_VITRINE, 1.5)
        cam = camera_auto(d, 85, (0.9, 0.9), (1600, 1600), visibles,
                          vise=(-(X - 0.5), -(Y - 0.3), 1.1))
        cam.location = Vector((-(X - 0.5), -(Y - 0.3), 1.1)) + d * 6.5
        sc.view_settings.exposure = -0.35
        rendre(os.path.join(T_, "coin.png"))
    if "porte" in choix:
        # contrôle (pas livré) : la porte de près (lunette gravée, index d'or, volant, gâches)
        nettoyer_studio()
        regler_rendu(ech, transparent=False)
        monde_degrade((150, 156, 172), (240, 240, 246), 0.6)
        d = dir_angles(-14, 12)
        eclairage_studio(c, d, 1.0)
        appliquer_neons(objs, NEON_VITRINE, 1.5)
        cam = camera_auto(d, 85, (0.9, 0.9), (1600, 1600), visibles, vise=(0.0, -Y, ZC_PORTE + 0.25))
        cam.location = Vector((0.0, -Y, ZC_PORTE + 0.25)) + d * 9.0
        sc.view_settings.exposure = -0.35
        rendre(os.path.join(T_, "porte.png"))
    if "icone" in choix:
        nettoyer_studio()
        regler_rendu(32 if RAPIDE else 160, transparent=True)
        monde_degrade((110, 116, 140), (200, 210, 235), 0.55)
        d = dir_angles(AZ, EL)
        eclairage_studio(c, d, 0.9)
        appliquer_neons(objs, ACCENT, 3.0)
        camera_auto(d, 35, (0.86, 0.86), (1024, 1024), visibles)
        brut = os.path.join(T_, "icone_brute.png")
        rendre(brut)
        icone(brut, os.path.join(DOSSIER, "icone_%s.png" % ID))
    if "comparaison" in choix and os.path.exists(V3_FBX) and os.path.exists(os.path.join(R_, "vitrine.png")):
        # comparaison honnête : la v3 (son FBX + ses textures, dossier caisses_v3) re-rendue dans EXACTEMENT le même
        # studio, la même caméra et le même compositing que la v4
        for o in visibles:
            o.hide_render = True
        avant = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=V3_FBX)
        od2 = {o.name.split(".")[0]: o for o in bpy.data.objects if o not in avant and o.type == "MESH"}
        m2 = mat_cuit(PRE + "Caisse_v3", os.path.dirname(V3_FBX))
        for n, o in od2.items():
            if n in ("Corps", "Couvercle", "Serrure", "Anim_Cadran", "Anim_Couronne_C"):
                o.data.materials.clear()
                o.data.materials.append(m2)
            if n.startswith("Marqueur"):
                o.hide_render = True
        vitrine_base(False, od2)
        rendre(os.path.join(T_, "v3_vitrine.png"))
        passe_neons(od2, os.path.join(T_, "v3_vitrine_neon.png"))
        composer(os.path.join(T_, "v3_vitrine.png"), fond_degrade(1920, 1080, FOND_CLAIR),
                 os.path.join(T_, "v3_meme_studio.png"), os.path.join(T_, "v3_vitrine_neon.png"), 0.45)
        for o in od2.values():
            bpy.data.objects.remove(o, do_unlink=True)
        for o in visibles:
            o.hide_render = False
        a = lire_png(os.path.join(T_, "v3_meme_studio.png"))[..., :3]
        b = lire_png(os.path.join(R_, "vitrine.png"))[..., :3]
        a = a.reshape(540, 2, 960, 2, 3).mean(axis=(1, 3))
        b = b.reshape(540, 2, 960, 2, 3).mean(axis=(1, 3))
        sep = np.ones((540, 8, 3), np.float32) * c01(ENCRE)
        ecrire_png(os.path.join(R_, "comparaison_v3_v4.png"), np.concatenate([a, sep, b], axis=1) * 255.0)
    nettoyer_studio()
    if not RAPIDE:
        import shutil
        shutil.rmtree(T_, ignore_errors=True)       # intermédiaires : pas livrés


def ecrire_apercu(objs):
    """Vault_v4_apercu.blend : les maillages finaux (UV + matériaux cuits) pour l'aperçu DIRECT dans le Blender du user
    (charger_apercu) ; noms préfixés, rien d'autre dedans"""
    for im in bpy.data.images:
        if im.filepath and os.path.basename(im.filepath).startswith(ID + "_"):
            im.name = PRE + "v4_" + os.path.basename(im.filepath)
    blocs = set()
    for n, o in objs.items():
        if n.startswith("Marqueur"):
            continue
        o.data.name = PRE + "Final_" + n
        if n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(bpy.data.materials.get(PRE + "Neon_v4") or mat_neon(PRE + "Neon_v4", ACCENT))
        blocs.add(o.data)
    chemin = os.path.join(DOSSIER, ID + "_v4_apercu.blend")
    bpy.data.libraries.write(chemin, blocs, path_remap="ABSOLUTE", compress=True)
    print("   aperçu :", chemin)


def charger_apercu(nom_scene=SCENE):
    """DIRECT : remplace les maillages d'aperçu de ma scène par les maillages finaux texturés (Vault_v4_apercu.blend)
    puis retire MES matériaux / images (préfixe CV4_Vault_) qui ne servent plus (ceux de l'aperçu) ; rien d'autre"""
    chemin = os.path.join(DOSSIER, ID + "_v4_apercu.blend")
    coll = bpy.data.collections.get(nom_scene)
    for me in list(bpy.data.meshes):
        if me.name.startswith(PRE + "Final_") and me.users == 0:
            bpy.data.meshes.remove(me)
    with bpy.data.libraries.load(chemin, link=False) as (src, dst):
        dst.meshes = [n for n in src.meshes if n.startswith(PRE + "Final_")]
    n_ok = 0
    for me in dst.meshes:
        piece = me.name.split("Final_", 1)[1].split(".")[0]
        o = bpy.data.objects.get(PRE + piece)
        if o is not None and coll is not None and o.name in coll.objects:
            vieux = o.data
            o.data = me
            if vieux.users == 0:
                bpy.data.meshes.remove(vieux)
            n_ok += 1
    for m in list(bpy.data.materials):
        if m.name.startswith(PRE) and m.users == 0:
            bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        if im.name.startswith(PRE) and im.users == 0:
            bpy.data.images.remove(im)
    print("aperçu texturé chargé :", n_ok, "pièces")
    return n_ok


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


def etincelle_masque(XX, YY, cx, cy, r):
    """étincelle à 4 branches (astroïde), centre et rayon en px"""
    dx = np.abs(XX - cx) / r
    dy = np.abs(YY - cy) / r
    s = np.sqrt(dx) + np.sqrt(dy)
    return np.clip((1 - s) / (1.6 / r) + 0.5, 0, 1)


def ajouter_etincelles(rgb, a, liste):
    """étincelles blanches à coeur jaune pâle, cernées d'ENCRE (même dessin que blender/lobby/icones/icones.py)"""
    h, w = a.shape
    YY, XX = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    for cx, cy, r in liste:
        m = etincelle_masque(XX, YY, cx, cy, r)
        ep = max(2.2, r * 0.5 * 0.12) * 2          # (r en px à 1024 : même trait qu'à 512 dans icones.py)
        oa = np.clip(ep + 0.5 - distance(m > 0.5, ep + 1), 0, 1)
        for alpha, col in ((oa, ENCRE), (m, (255, 255, 255)), (etincelle_masque(XX, YY, cx, cy, r * 0.45) * 0.9,
                                                                (255, 244, 170))):
            na = alpha + a * (1 - alpha)
            rgb = (c01(col) * alpha[..., None] + rgb * (a * (1 - alpha))[..., None]) / np.maximum(na, 1e-6)[..., None]
            a = na
    return rgb, a


def icone(source, cible, contour=12.0, etincelles=((88, 78, 46), (950, 112, 32))):
    """1024 -> contour ENCRE (12 px à 512) -> réduction 2x -> PNG 512 transparent"""
    A = lire_png(source)
    rgb, a = A[..., :3], A[..., 3]
    Rr = contour * 2
    dist = distance(a > 0.5, Rr + 1)
    oa = np.clip(Rr + 0.5 - dist, 0, 1)
    enc = c01(ENCRE)[None, None, :]
    fa = a + oa * (1 - a)
    frgb = (rgb * a[..., None] + enc * (oa * (1 - a))[..., None]) / np.maximum(fa, 1e-6)[..., None]
    if etincelles:
        frgb, fa = ajouter_etincelles(frgb, fa, etincelles)
    pm = (frgb * fa[..., None]).reshape(512, 2, 512, 2, 3).mean(axis=(1, 3))
    aa = fa.reshape(512, 2, 512, 2).mean(axis=(1, 3))
    out_rgb = pm / np.maximum(aa, 1e-6)[..., None]
    out = np.dstack([out_rgb * 255.0, aa * 255.0])
    out[aa < 1e-4] = 0
    ecrire_png(cible, out)


# ------------------------------------------------------------------------------------------------ PRINCIPAL
def principal():
    t0 = time.time()
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new(PRE + "Monde")
    objs, cfg = construire(SCENE)
    for n, o in objs.items():
        if not n.startswith("Marqueur"):
            print("   %-16s %6d triangles" % (n, triangles(o)))
    total = sum(triangles(o) for n, o in objs.items() if not n.startswith("Marqueur"))
    print("   TOTAL %d triangles (budget 9000)" % total)
    if "--test" in ARGS:
        print("   ouverture libre jusqu'à %d°" % angle_max_libre(objs, cfg))
        return
    choix_r = ["vitrine", "vitrine_sombre", "ouverte", "gros_plan", "lobby", "icone", "comparaison"]
    for a in ARGS:
        if a.startswith("--rendus="):
            choix_r = a.split("=", 1)[1].split(",")
    tex = [objs[n] for n in TEXTUREES]
    uv_atlas(tex)
    s = taille_texel(tex)
    print("   texel : %.4f stud/px (%.0f px/stud)" % (s, 1 / s))
    # pièces cuites à part (elles bougent : leur ombre ne doit pas rester peinte) ; v4 : la Serrure reste en place
    # (elle ne bouge qu'à l'ouverture) : ombre de contact des moraillons sur les gâches et la ceinture
    ecarter = [objs["Anim_Cadran"]] + [o for n, o in objs.items() if suit_couvercle(n)]
    # --cache : réutilise la cuisson précédente (mêmes maillages) pour régler la peinture vite
    import tempfile
    cache = os.path.join(tempfile.gettempdir(), "vault_v4_cuisson.npz")
    # v4 : le rangement des îlots (pack_islands) n'est pas toujours identique d'un lancement à l'autre : le cache
    # garde donc AUSSI les UV de la cuisson et les remet (sinon textures décalées = coutures)
    import hashlib

    def topo(o):
        lv = np.empty(len(o.data.loops), np.int32)
        o.data.loops.foreach_get("vertex_index", lv)
        return hashlib.md5(lv.tobytes()).hexdigest()[:8]
    # (l'ordre des boucles d'Anim_Cadran peut changer d'un lancement à l'autre : alors le cache est refusé)
    signature = "v4d-%d-%d-%s-%s" % (RES_C, total, ",".join(topo(o) for o in tex),
                                     ",".join(sorted(o.name for o in ecarter)))
    if "--cache" in ARGS and os.path.exists(cache) and str(np.load(cache)["signature"]) == signature:
        z = np.load(cache)
        D = {k: z[k] for k in ("id", "pos", "nor", "bord", "ao", "ao2")}
        for k, o in enumerate(tex):
            o.data.uv_layers.active.data.foreach_set("uv", z["uv_%d" % k])
            o.data.update()
        s = taille_texel(tex)
        ZID.clear()
        ZID.update(json.loads(str(z["zid"])))
        print("   cuisson + UV repris du cache")
    else:
        D = cuire_donnees(tex, ecarter)
        uvs = {}
        for k, o in enumerate(tex):
            a_ = np.empty(len(o.data.loops) * 2, np.float32)
            o.data.uv_layers.active.data.foreach_get("uv", a_)
            uvs["uv_%d" % k] = a_
        np.savez_compressed(cache, signature=signature, zid=json.dumps(ZID), **D, **uvs)
    mn, mx = boite([o for n, o in objs.items() if not n.startswith("Marqueur")])
    C, Rg, M, Nrm = peindre(D, s, mx.z - mn.z)
    sauver_texture(os.path.join(DOSSIER, ID + "_Couleur.png"), C)
    sauver_texture(os.path.join(DOSSIER, ID + "_Rugosite.png"), np.repeat(Rg[..., None], 3, -1))
    sauver_texture(os.path.join(DOSSIER, ID + "_Metal.png"), np.repeat(M[..., None], 3, -1))
    sauver_texture(os.path.join(DOSSIER, ID + "_Normale.png"), Nrm)
    finaliser_materiaux(objs)
    angle = angle_max_libre(objs, cfg)
    print("   ouverture libre jusqu'à %d°" % angle)
    if not RAPIDE:
        chemin = os.path.join(DOSSIER, "Caisse_%s.fbx" % ID)
        exporter_fbx(objs, chemin)
        reimp = verifier_fbx(chemin, objs)
        f = ecrire_fiche(objs, cfg, angle, s, reimp)
        print("   fiche : %s" % json.dumps(f["taille_studs"]))
    if "--sans-rendus" not in ARGS:
        rendus(objs, cfg, choix_r)
    if not RAPIDE:
        ecrire_apercu(objs)
    print("VAULT FINI en %.0f s" % (time.time() - t0))


if __name__ == "__main__":
    if HEADLESS:
        principal()
    else:
        # sécurité : principal() vide la scène ; dans le Blender du user, on construit seulement (scène CV4_Vault)
        construire(SCENE)
