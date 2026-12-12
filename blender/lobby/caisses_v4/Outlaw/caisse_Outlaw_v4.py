# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- LOBBY v4 -- la caisse OUTLAW (OUTLAW CRATE, 1 500 pièces), 2026-12-12.
Contrat : docs/lobby_v4/CONTRAT_CAISSES_V4.md (+ docs/lobby_v3/CONTRAT_CAISSES_V3.md) ;
règles Blender : docs/lobby_v2/REGLES_BLENDER.md.

v4 = MÊME MODÈLE que la v3 (caisses_v3/Outlaw/caisse_Outlaw_v3.py : même silhouette, même gabarit, mêmes pièces
nommées, même charnière, mêmes marqueurs + Marqueur_Eclat_7) ; « beauté pure » :
  - bijoux : bague de laiton crantée autour du barillet, jonc de laiton incrusté tout autour du bandeau du couvercle,
    boucle de ceinturon émaillée (bleu nuit + lunette chromée) sous les cartouches croisées, lunettes chromées
    autour des barrettes néon et des chevrons du couvercle, nervure vernie en relief sur les leviers ;
  - chrome : l'horizon peint fait au moins 4 texels (en v3 il était plus fin qu'un texel : chrome « plastique blanc »),
    rivets bombés lisses (v3 : cônes à 8 pans), culots à 14 pans ;
  - laque bleue plus profonde, 2 reflets francs sur le dessus du couvercle, flancs de la trappe en dégradé, dessous
    du couvercle (soleil + médaillon chromé) refait net ;
  - faces cachées supprimées (pieds des pièces noyées dans les murs) : triangles et place dans l'atlas rendus aux
    détails ; barillet qui avance CRAN PAR CRAN, plaque d'identité qui tourne aussi un peu sur elle-même.
Rappel de la v3 :
  - barillet de la serrure CHARGÉ : 6 culots de cartouches en laiton (amorce, filet) ;
  - 4 cabochons Neon sur les coiffes chromées du couvercle (Neon_Cabochons_C) et 4 barrettes Neon sur les sangles
    d'angle (Neon_Sangles) : le jeu les allume à la couleur de la rareté ;
  - emblème : deux cartouches croisées en laiton sur le panneau bas de la face ;
  - loquets à levier séparés (Anim_Loquet_G / Anim_Loquet_D : ils claquent pendant les secousses) ;
  - plaque d'identité chromée accrochée à la poignée gauche (Anim_Medaillon : elle oscille en attente) ;
  - matières repeintes : laque bleue plus profonde et vernie, chrome « bijou » (reflets peints nets), marine mate,
    laiton brillant, reflets et éclats peints à partir des normales lissées cuites ;
  - marqueurs d'effets : Marqueur_Eclat_*, Marqueur_Lueur, Marqueur_Jaillissement.

DEUX façons de lancer ce MÊME script :
  1) EN DIRECT dans le Blender du user (scène CV4_Outlaw, rien d'autre), par étapes courtes :
       p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\lobby\\caisses_v4\\Outlaw\\caisse_Outlaw_v4.py"
       exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "direct", "ETAPES": ["socle"]})
     étapes : socle, corps, facade, couvercle, serrure, assemblage (ETAPES absent = tout) ; « texture » remplace les
     pièces de la scène par la version texturée cuite en arrière-plan (fichier .blend écrit par le headless avec
     --blend=<chemin>, passé dans BLEND_TEXTURE). En direct : données seulement (pas d'opérateur, pas de contexte).
  2) EN ARRIÈRE-PLAN (headless) : construit, déplie les UV, cuit les cartes, peint l'atlas (numpy), exporte le FBX,
     écrit fiche.json, fait les rendus et l'icône :
       "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce script> -- [options]
     options : --rapide (aperçus peu échantillonnés, sans FBX ni fiche), --sans-cuisson (réutilise les textures
     déjà écrites : la géométrie ne doit pas avoir changé), --rendus=vitrine,sombre,ouverte,gros_plan,lobby,icone,
     comparaison,viewport (sous-ensemble), --sans-rendus, --blend=<fichier .blend pour l'étape directe « texture »>.

Unités : 1 unité Blender = 1 stud. Avant = -Y (Blender) ; Roblox (x, y, z) = Blender (x, z, -y).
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
from mathutils.bvhtree import BVHTree

ID = "Outlaw"
NOM_JEU = "OUTLAW CRATE"
SCENE = "CV4_Outlaw"
PRE = "CV4_Outlaw_"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v4\Outlaw"
V3_VITRINE = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v3\Outlaw\rendus\vitrine.png"
BROUILLON = r"C:\Users\User\AppData\Local\Temp\claude\s\793978202489\scratchpad\outlaw"   # contrôles non livrés
RES = 1024
ECH = 12.0                       # cartes de position : [-6, 6] studs -> [0, 1]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS
SANS_CUISSON = "--sans-cuisson" in ARGS
SANS_RENDUS = "--sans-rendus" in ARGS
COMPTE = "--compte" in ARGS          # contrôle : triangles par appel (construction seule)
COMPTES = {}
TOUS_RENDUS = ["vitrine", "sombre", "ouverte", "gros_plan", "lobby", "icone", "comparaison", "viewport"]
RENDUS = TOUS_RENDUS
BLEND_SORTIE = None
for _a in ARGS:
    if _a.startswith("--rendus="):
        RENDUS = [x for x in _a.split("=", 1)[1].split(",") if x]
    if _a.startswith("--blend="):
        BLEND_SORTIE = _a.split("=", 1)[1]

# ------------------------------------------------------------------------------------------------- DIMENSIONS (v2)
X, Y, C = 1.94, 1.36, 0.36       # demi-largeur, demi-profondeur, pan coupé des angles (corps et couvercle)
T = 0.30                         # épaisseur des parois
HS = 0.38                        # haut du socle
HC = 2.14                        # haut du corps
GAP = 0.06                       # fente entre corps et couvercle
HL = HC + GAP                    # bas du couvercle
HT = 2.94                        # haut du couvercle (sans la trappe)
Z_FOND = 0.55                    # fond lumineux de la caisse
CEINT = (1.00, 1.32)             # ceinture argent
ZS = HC + GAP / 2                # centre de la serrure (à cheval sur la fente)
XL = 1.12                        # loquets à +-XL
XH = 1.10                        # charnières à +-XH
YAXE, ZAXE = Y + 0.12, HC + 0.03 # axe des charnières
TRAPPE_BAS = (1.36, 0.86, 0.30)  # trappe blindée du couvercle (demi-l, demi-p, pan coupé) en bas / en haut
TRAPPE_HAUT = (1.22, 0.72, 0.25)
ZTB, ZTH = HT - 0.03, HT + 0.22
RCH = 0.235                      # rayon du cercle des chambres du barillet
YB0, YB1 = -Y - 0.36, -Y - 0.17  # barillet (avant, arrière)
# v3
R_CULOT = 0.074                  # culot de cartouche dans chaque chambre
Z_LOQ = 1.60                     # axe des leviers des loquets
X_POIG = X + 0.19                # barre des poignées latérales
Z_POIG = 1.67
Z_EMBL = 0.695                   # centre de l'emblème (cartouches croisées) sur le panneau bas de la face
SANGLE_NEON = (0.88, 1.58)       # barrettes néon des sangles d'angle (bas, haut)
# v4
BOUCLE = (0.33, 0.172, 0.054)   # boucle de ceinturon de l'emblème : demi-largeur, demi-hauteur, largeur de la lunette
K_CART = 0.82                    # échelle des cartouches croisées de l'emblème (v3 : 1)
Z_JONC = (0.104, 0.140)          # jonc de laiton du bandeau du couvercle (au-dessus de HL)
R_BAGUE = (0.414, 0.448)         # bague de laiton autour du barillet (intérieur, extérieur)

ACCENT = (70, 140, 255)          # RARE : couleur des néons sur la vitrine
RARETE_OUVERTE = (255, 165, 40)  # LEGENDARY : couleur des néons sur le rendu « ouverte »
ENCRE = (30, 22, 34)

ZONES = ["Bleu", "Marine", "Argent", "Rivet", "Rebord", "Interieur", "Dessous", "Barillet", "Laiton", "Medaille",
         "Email", "Neon_Interieur", "Neon_Fente", "Neon_Chevrons_C", "Neon_Cabochons_C", "Neon_Sangles"]
APERCU = {   # zone : (couleur sRGB, rugosité, métal) pour la prévisualisation en direct
    "Bleu": ((26, 98, 238), 0.22, 0.0), "Marine": ((18, 40, 120), 0.55, 0.0), "Argent": ((214, 224, 244), 0.2, 0.25),
    "Rivet": ((230, 236, 248), 0.2, 0.25), "Rebord": ((30, 60, 150), 0.5, 0.0), "Interieur": ((40, 90, 200), 0.6, 0.0),
    "Dessous": ((18, 34, 90), 0.8, 0.0), "Barillet": ((206, 218, 240), 0.2, 0.25), "Laiton": ((240, 176, 50), 0.2, 0.25),
    "Medaille": ((214, 224, 244), 0.2, 0.25), "Email": ((16, 52, 170), 0.12, 0.0),
}
SUIT = {"Neon_Interieur": "Corps", "Neon_Fente": "Corps", "Neon_Chevrons_C": "Couvercle",
        "Neon_Cabochons_C": "Couvercle", "Neon_Sangles": "Corps", "Anim_Barillet": "Serrure",
        "Anim_Loquet_G": "Corps", "Anim_Loquet_D": "Corps", "Anim_Medaillon": "Corps"}
TEXTUREES = ["Corps", "Couvercle", "Serrure", "Anim_Barillet", "Anim_Loquet_G", "Anim_Loquet_D", "Anim_Medaillon"]


# ===================================================================================================  OUTILS
def lin(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def c01(c):
    return np.array(c[:3], np.float32) / 255.0


def materiau(zone):
    nom = PRE + "Z_" + zone
    m = bpy.data.materials.get(nom)
    if m is not None:
        return m
    m = bpy.data.materials.new(nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if zone.startswith("Neon_"):
        c = lin(ACCENT)
        b.inputs["Base Color"].default_value = c
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = 4.0
        m.diffuse_color = c
    else:
        col, r, me = APERCU[zone]
        b.inputs["Base Color"].default_value = lin(col)
        b.inputs["Roughness"].default_value = r
        b.inputs["Metallic"].default_value = me
        m.diffuse_color = lin(col)
    return m


# ------------------------------------------------------------------------------------------ géométrie (bmesh)
def _pt(p, a, axe):
    if axe == "z":
        return (p[0], p[1], a)
    if axe == "x":
        return (a, p[0], p[1])
    return (p[0], a, p[1])          # axe "y" : profil dans (x, z)


def inset(profil, t):
    """décale un polygone CCW vers l'intérieur de t (t < 0 : vers l'extérieur)"""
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


def rect(x, y, c=0.0):
    if c <= 0:
        return [(-x, -y), (x, -y), (x, y), (-x, y)]
    return [(-x + c, -y), (x - c, -y), (x, -y + c), (x, y - c), (x - c, y), (-x + c, y), (-x, y - c), (-x, -y + c)]


PROF = rect(X, Y, C)
CAV = inset(PROF, T)
CHANFREINS = [1, 3, 5, 7]           # indice i du pan coupé (sommets i, i+1) : avant-droit, arrière-droit, ...


def bm_boite(x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((x0 if v.co.x < 0 else x1, y0 if v.co.y < 0 else y1, z0 if v.co.z < 0 else z1))
    return bm


def bm_prisme(profil, a0, a1, axe="z"):
    bm = bmesh.new()
    bas = [bm.verts.new(_pt(p, a0, axe)) for p in profil]
    haut = [bm.verts.new(_pt(p, a1, axe)) for p in profil]
    n = len(profil)
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(haut)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.connect_verts_concave(bm, faces=bm.faces)
    return bm


def bm_prisme_plan(profil, a0, a1, O, U, V, W):
    """profil 2D (u, v) posé dans le plan (O, U, V), extrudé le long de W de a0 à a1"""
    bm = bmesh.new()
    O, U, V, W = Vector(O), Vector(U), Vector(V), Vector(W)
    bas = [bm.verts.new(O + U * p[0] + V * p[1] + W * a0) for p in profil]
    haut = [bm.verts.new(O + U * p[0] + V * p[1] + W * a1) for p in profil]
    n = len(profil)
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(haut)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_loft(p0, z0, p1, z1):
    """tronc entre deux profils (même nombre de points) : trappe à flancs inclinés"""
    bm = bmesh.new()
    bas = [bm.verts.new((p[0], p[1], z0)) for p in p0]
    haut = [bm.verts.new((p[0], p[1], z1)) for p in p1]
    n = len(p0)
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(haut)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_bande(ext, intr, a0, a1, axe="z", ferme=False, sans_interieur=False):
    """volume entre deux polylignes (même nombre de points), extrudé de a0 à a1 ; ferme = anneau ;
    sans_interieur : pas de face côté intr (elle est noyée dans le mur : triangles économisés)"""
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
        if not sans_interieur:
            bm.faces.new((ih[i], ih[j], ib[j], ib[i]))
        bm.faces.new((eh[i], eh[j], ih[j], ih[i]))
        bm.faces.new((ib[i], ib[j], eb[j], eb[i]))
    if not ferme:
        bm.faces.new((eb[0], eh[0], ih[0], ib[0]))
        bm.faces.new((eb[-1], ib[-1], ih[-1], eh[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_anneau(ext, intr, z0, z1, sans_interieur=False):
    return bm_bande(ext, intr, z0, z1, "z", ferme=True, sans_interieur=sans_interieur)


def bm_coque(profil, z0, z1, t):
    """murs extérieurs + rebord du haut (sans fond : il est caché dans le socle)"""
    inner = inset(profil, t)
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    vi = [bm.verts.new((x, y, z1)) for x, y in inner]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[i], vb[j], vh[j], vh[i]))
        bm.faces.new((vh[i], vh[j], vi[j], vi[i]))
    return bm


def bm_cuve(profil, z0, z1):
    """murs intérieurs, normales vers l'intérieur (le fond est le néon)"""
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[j], vb[i], vh[i], vh[j]))
    return bm


def _orienter(bm, c, axe):
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axe).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot, verts=bm.verts)


def bm_cyl(c, axe, r, L, n=12, r2=None, sans_bas=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r,
                          radius2=r if r2 is None else r2, depth=L)
    if sans_bas:
        f = min(bm.faces, key=lambda f: f.calc_center_median().z)
        bm.faces.remove(f)
    _orienter(bm, c, axe)
    return bm


def bm_rivet(c, axe, r=0.075, h=0.055, n=10):
    """tête de rivet BOMBÉE (v4 : vraie calotte lisse à 10 côtés, plus de cône facetté) posée sur la surface
    (c = point de la surface, axe = normale) ; le pied descend de 0,012 dans la surface"""
    prof = [(0.0, h), (r * 0.46, h * 0.95), (r * 0.82, h * 0.66), (r, -0.012)]   # (matière à droite du parcours)
    return bm_revolution(prof, c, axe, n, depart=math.pi / n)


def bm_dome(c, r, h, nu=10, nv=3):
    """calotte (cabochon) posée sur un plan horizontal, ouverte dessous"""
    bm = bmesh.new()
    anneaux = []
    for k in range(nv):
        phi = (math.pi / 2) * k / nv
        rr, zz = r * math.cos(phi), h * math.sin(phi)
        anneaux.append([bm.verts.new((c[0] + rr * math.cos(2 * math.pi * j / nu), c[1] + rr * math.sin(2 * math.pi * j / nu),
                                      c[2] + zz)) for j in range(nu)])
    som = bm.verts.new((c[0], c[1], c[2] + h))
    for k in range(nv - 1):
        for j in range(nu):
            j2 = (j + 1) % nu
            bm.faces.new((anneaux[k][j], anneaux[k][j2], anneaux[k + 1][j2], anneaux[k + 1][j]))
    for j in range(nu):
        bm.faces.new((anneaux[-1][j], anneaux[-1][(j + 1) % nu], som))
    return bm


def bm_tore(c, axe, R, r, nu=10, nv=4):
    bm = bmesh.new()
    rangs = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        ca, sa = math.cos(a), math.sin(a)
        rangs.append([bm.verts.new(((R + r * math.cos(2 * math.pi * j / nv)) * ca,
                                    (R + r * math.cos(2 * math.pi * j / nv)) * sa,
                                    r * math.sin(2 * math.pi * j / nv))) for j in range(nv)])
    for i in range(nu):
        i2 = (i + 1) % nu
        for j in range(nv):
            j2 = (j + 1) % nv
            bm.faces.new((rangs[i][j], rangs[i2][j], rangs[i2][j2], rangs[i][j2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    _orienter(bm, c, axe)
    return bm


def bm_demi_revolution(profil, O, d, lat, sortie, n=6):
    """demi-solide de révolution (la moitié tournée vers « sortie », l'autre moitié serait noyée dans le mur) :
    profil = [(s, r)] le long de l'axe O + d*s ; les points de rayon 0 ferment les bouts"""
    bm = bmesh.new()
    O, d, lat, sortie = Vector(O), Vector(d), Vector(lat), Vector(sortie)
    rangs = []
    for s, r in profil:
        if r < 1e-6:
            rangs.append([bm.verts.new(O + d * s)])
        else:
            rangs.append([bm.verts.new(O + d * s + (lat * math.cos(math.pi * k / n) + sortie * math.sin(math.pi * k / n)) * r)
                          for k in range(n + 1)])
    for a, b in zip(rangs[:-1], rangs[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(n):
                bm.faces.new((a[0], b[k], b[k + 1]))
        elif len(b) == 1:
            for k in range(n):
                bm.faces.new((a[k], b[0], a[k + 1]))
        else:
            for k in range(n):
                bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    bm.normal_update()
    # normales vers l'extérieur : radiales sur les flancs, le long de l'axe sur les bouts
    s_mil = (profil[0][0] + profil[-1][0]) / 2
    for f in bm.faces:
        c = f.calc_center_median()
        rel = c - O
        s = rel.dot(d)
        rad = rel - d * s
        dehors = rad + d * (s - s_mil) * 0.6
        if f.normal.dot(dehors) < 0:
            f.normal_flip()
    return bm


def chanfreiner(bm, filtre, largeur, seg=1):
    ed = [e for e in bm.edges if filtre(e)]
    if ed:
        bmesh.ops.bevel(bm, geom=ed, offset=largeur, offset_type="OFFSET", segments=seg, profile=0.5,
                        affect="EDGES", clamp_overlap=True)
    return bm


def _v2(p):
    return Vector((p[0], p[1]))


def coin_points(O, i, a):
    n = len(O)
    Pa, Pb = _v2(O[i]), _v2(O[(i + 1) % n])
    Pa2 = Pa + (_v2(O[i - 1]) - Pa).normalized() * a
    Pb2 = Pb + (_v2(O[(i + 2) % n]) - Pb).normalized() * a
    da = (Pa - _v2(O[i - 1])).normalized()
    db = (_v2(O[(i + 2) % n]) - Pb).normalized()
    return Pa2, Pa, Pb, Pb2, Vector((-da.y, da.x)), Vector((-db.y, db.x))   # + normales intérieures des 2 faces


def coiffe_poly(O, i, a, d):
    Pa2, Pa, Pb, Pb2, na, nb = coin_points(O, i, a)
    return [Pa2, Pa, Pb, Pb2, Pb2 + nb * d, Pa2 + na * d]


def coiffe(O, i, a, d, z0, z1):
    """coiffe d'angle pleine (pan coupé + ailes de longueur a, profondeur d vers l'intérieur)"""
    return bm_prisme([(p.x, p.y) for p in coiffe_poly(O, i, a, d)], z0, z1)


def sangle(e, ti, i, a, z0, z1):
    """sangle d'angle (bande qui épouse le pan coupé) : débord e, ancrée de ti dans le mur, ailes a"""
    Oe, Oi = inset(PROF, -e), inset(PROF, ti)
    Pa2, Pa, Pb, Pb2, na, nb = coin_points(Oe, i, a)
    w = e + ti
    ext = [Pa2, Pa, Pb, Pb2]
    intr = [Pa2 + na * w, _v2(Oi[i]), _v2(Oi[(i + 1) % len(Oi)]), Pb2 + nb * w]
    return bm_bande([(p.x, p.y) for p in ext], [(p.x, p.y) for p in intr], z0, z1, sans_interieur=True)


def milieu_pan(e, i):
    """centre et normale extérieure du pan coupé i de l'octogone décalé de e"""
    O = inset(PROF, -e)
    Pa, Pb = _v2(O[i]), _v2(O[(i + 1) % len(O)])
    d = (Pb - Pa).normalized()
    return (Pa + Pb) / 2, Vector((d.y, -d.x, 0.0))


# ------------------------------------------------------------------ v4 : outils (révolution, arêtes cachées)
def dans_octo(x, y, marge=0.0):
    """le point (x, y) est-il dans l'octogone du corps rentré de « marge » (marge > 0 : bien dedans) ?"""
    O = inset(PROF, marge)
    n = len(O)
    for i in range(n):
        ax, ay = O[i]
        bx, by = O[(i + 1) % n]
        if (bx - ax) * (y - ay) - (by - ay) * (x - ax) < 0:
            return False
    return True


def visible_sauf(*tests):
    """filtre de biseau : une arête n'est biseautée que si AUCUN test « caché » ne vaut pour ses 2 sommets"""
    def f(e):
        for t in tests:
            if all(t(v.co) for v in e.verts):
                return False
        return True
    return f


def non_verticale(e, aussi=None):
    """filtre : arêtes non verticales (les arêtes verticales des angles sont cachées sous les sangles)"""
    d = e.verts[1].co - e.verts[0].co
    if d.length > 1e-6 and abs(d.z) > 0.95 * d.length:
        return False
    return aussi(e) if aussi else True


def au_sol(p):
    return p.z < 1e-4


def dans_le_corps(p):
    return dans_octo(p.x, p.y, 0.03)


def bm_revolution(profil, O, d, n=24, depart=0.0):
    """solide de révolution autour de l'axe O + d*s : profil = [(r, s)] parcouru avec la matière à DROITE (la
    normale sortante est donc à gauche du sens de parcours) ; r = 0 -> un seul sommet (pointe / centre)"""
    bm = bmesh.new()
    O, d = Vector(O), Vector(d).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    rangs = []
    for r, s in profil:
        if r < 1e-7:
            rangs.append([bm.verts.new(O + d * s)])
        else:
            rangs.append([bm.verts.new(O + d * s + (u * math.cos(depart + 2 * math.pi * k / n)
                                                    + w * math.sin(depart + 2 * math.pi * k / n)) * r)
                          for k in range(n)])
    attendu = {}
    for i, (a, b) in enumerate(zip(rangs[:-1], rangs[1:])):
        (r0, s0), (r1, s1) = profil[i], profil[i + 1]
        n2 = (-(s1 - s0), (r1 - r0))                          # normale 2D sortante (r, s)
        for k in range(n):
            k2 = (k + 1) % n
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                f = bm.faces.new((a[0], b[k], b[k2]))
            elif len(b) == 1:
                f = bm.faces.new((a[k], a[k2], b[0]))
            else:
                f = bm.faces.new((a[k], a[k2], b[k2], b[k]))
            attendu[f] = n2
    bm.normal_update()
    for f, (nr, ns) in attendu.items():
        c = f.calc_center_median()
        rad = (c - O) - d * (c - O).dot(d)
        rad = rad.normalized() if rad.length > 1e-9 else u
        if f.normal.dot(rad * nr + d * ns) < 0:
            f.normal_flip()
    bm.normal_update()
    return bm


def bm_cadre_plan(poly, o_in, o_out, a0, a1, O, U, V, W):
    """cadre (lunette) autour d'un polygone 2D CCW posé dans le plan (O, U, V) : de o_in à o_out à l'extérieur du
    polygone, extrudé le long de W de a0 à a1 ; murs extérieur et intérieur + dessus (le dessous est posé)"""
    ext, intr = inset(poly, -o_out), inset(poly, -o_in)
    O, U, V, W = Vector(O), Vector(U), Vector(V), Vector(W)
    bm = bmesh.new()

    def pt(p, a):
        return bm.verts.new(O + U * p[0] + V * p[1] + W * a)
    eb, eh = [pt(p, a0) for p in ext], [pt(p, a1) for p in ext]
    ib, ih = [pt(p, a0) for p in intr], [pt(p, a1) for p in intr]
    n = len(poly)
    attendu = {}
    for i in range(n):
        j = (i + 1) % n
        dx, dy = poly[j][0] - poly[i][0], poly[j][1] - poly[i][1]
        dehors = U * dy - V * dx                       # normale sortante de l'arête (polygone CCW)
        attendu[bm.faces.new((eb[i], eb[j], eh[j], eh[i]))] = dehors
        attendu[bm.faces.new((ih[i], ih[j], ib[j], ib[i]))] = -dehors
        attendu[bm.faces.new((eh[i], eh[j], ih[j], ih[i]))] = W
    bm.normal_update()
    for f, v in attendu.items():
        if f.normal.dot(v) < 0:
            f.normal_flip()
    bm.normal_update()
    return bm


def bm_ovale_balaye(a, b, profil, O, U, V, F, n=24, centre=None):
    """lunette balayée le long d'une ellipse (demi-axes a sur U, b sur V, dans le plan (O, U, V), F = vers
    l'extérieur du mur) : profil = [(o, s)] (o = décalage le long de la normale de l'ellipse, s = hauteur vers F),
    parcouru matière à droite ; centre = s : ferme l'intérieur du 1er point du profil par un disque à cette hauteur"""
    bm = bmesh.new()
    O, U, V, F = Vector(O), Vector(U), Vector(V), Vector(F)
    pts, nrm = [], []
    for k in range(n):
        t = 2 * math.pi * k / n
        pts.append(Vector((a * math.cos(t), b * math.sin(t))))
        g = Vector((math.cos(t) / a, math.sin(t) / b))           # gradient de l'ellipse = normale sortante
        nrm.append(g.normalized())
    rangs = [[bm.verts.new(O + U * (p.x + q.x * o) + V * (p.y + q.y * o) + F * s) for p, q in zip(pts, nrm)]
             for o, s in profil]
    attendu = {}
    for i in range(len(profil) - 1):
        (o0, s0), (o1, s1) = profil[i], profil[i + 1]
        for k in range(n):
            k2 = (k + 1) % n
            f = bm.faces.new((rangs[i][k], rangs[i][k2], rangs[i + 1][k2], rangs[i + 1][k]))
            attendu[f] = (k, -(s1 - s0), (o1 - o0))
    if centre is not None:
        c = bm.verts.new(O + F * centre)
        for k in range(n):
            f = bm.faces.new((c, rangs[0][k], rangs[0][(k + 1) % n]))
            attendu[f] = (k, 0.0, 1.0)
    bm.normal_update()
    for f, (k, no, ns) in attendu.items():
        q = nrm[k]
        if f.normal.dot(U * (q.x * no) + V * (q.y * no) + F * ns) < 0:
            f.normal_flip()
    bm.normal_update()
    return bm


# points calculés une fois (géométrie et peinture s'en servent)
def centres_cabochons():
    O = inset(PROF, -0.11)
    res = []
    for i in CHANFREINS:
        poly = coiffe_poly(O, i, 0.30, 0.62)
        c = sum(poly, Vector((0, 0))) / len(poly)
        # centre du plus grand cercle posé sur le plat du dessus (hors chanfrein de 0,135) : rayon libre 0,164
        Pa, Pb = _v2(O[i]), _v2(O[(i + 1) % len(O)])
        m = (Pa + Pb) / 2
        res.append(c + (m - c) * -0.04)
    return res


CABOCHONS = centres_cabochons()
Z_CABOCHON = HT + 0.07
# chevrons lumineux du dessus de la trappe (pointent vers l'avant) : polygones CCW (x, y)
CHEVRONS = [[(-0.84, y0 + 0.40), (0.0, y0), (0.84, y0 + 0.40), (0.84, y0 + 0.61), (0.0, y0 + 0.21), (-0.84, y0 + 0.61)]
            for y0 in (-0.64, -0.10)]


def profil_barrette():
    """barrette néon des sangles : pilule verticale (t, z) CCW, demi-largeur 0,052"""
    w = 0.052
    prof = []
    for k in range(4):
        a = math.pi * k / 3
        prof.append((w * math.cos(a), SANGLE_NEON[1] - w + w * math.sin(a)))
    for k in range(4):
        a = math.pi + math.pi * k / 3
        prof.append((w * math.cos(a), SANGLE_NEON[0] + w + w * math.sin(a)))
    return prof


def profil_cartouche(L=0.62):
    """profil (s, r) d'une cartouche couchée : culot à bourrelet, étui, ogive"""
    h = L / 2
    return [(-h, 0.0), (-h, 0.066), (-h + 0.03, 0.066), (-h + 0.04, 0.056), (h - 0.24, 0.056), (h - 0.21, 0.050),
            (h - 0.11, 0.040), (h - 0.03, 0.020), (h, 0.0)]


ANGLE_EMBL = math.radians(19)


# ------------------------------------------------------------------------------- pièces (accumulées par étape)
ACC = {}


def ajouter(piece, bm, zone, biseau=0.0, seg=2, angle=35, zones_faces=None, lisse=True, lissage=50, filtre=None,
            cachee=None):
    """ajoute une partie à la pièce : biseau (bmesh, limite par angle), zones par face, arêtes vives au-delà
    de « lissage » degrés ; les normales pondérées sont calculées sur la pièce entière.
    v4 : cachee(point) -> True pour un point noyé dans un mur : les faces dont TOUS les sommets le sont sont
    supprimées (ni triangles ni place dans l'atlas pour rien)."""
    bm.normal_update()
    if biseau > 0:
        ed = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(angle)
              and (filtre is None or filtre(e))]
        if ed:
            bmesh.ops.bevel(bm, geom=ed, offset=biseau, offset_type="OFFSET", segments=seg, profile=0.5,
                            affect="EDGES", clamp_overlap=True)
    if cachee is not None:
        mortes = [f for f in bm.faces if all(cachee(v.co) for v in f.verts)]
        if mortes:
            bmesh.ops.delete(bm, geom=mortes, context="FACES")      # (arêtes et sommets orphelins partent aussi)
    bm.normal_update()
    zi = ZONES.index(zone)
    for f in bm.faces:
        z = zones_faces(f) if zones_faces else None
        f.material_index = ZONES.index(z) if z else zi
        f.smooth = lisse
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = lisse and e.calc_face_angle(0.0) < math.radians(lissage)
        else:
            e.smooth = False
    if COMPTE:
        fr = sys._getframe(1)
        cle = "%s:%d %s/%s" % (fr.f_code.co_name, fr.f_lineno, piece, zone)
        COMPTES[cle] = COMPTES.get(cle, 0) + sum(len(f.verts) - 2 for f in bm.faces)
    me = bpy.data.meshes.new(PRE + "tmp")
    bm.to_mesh(me)
    bm.free()
    if piece not in ACC:
        ACC[piece] = bmesh.new()
    ACC[piece].from_mesh(me)
    bpy.data.meshes.remove(me)


def normales_ponderees(me, expo=2.0):
    """normales « pondérées par l'aire » (comme le modificateur Weighted Normal) : les grandes faces restent
    plates, les biseaux s'arrondissent. Calcul numpy, sans opérateur (marche dans le Blender du user)."""
    n = len(me.polygons)
    if n == 0:
        return
    me.polygons.foreach_set("use_smooth", [True] * n)
    pn = np.empty(n * 3, np.float32)
    me.polygons.foreach_get("normal", pn)
    pn = pn.reshape(n, 3)
    pa = np.empty(n, np.float32)
    me.polygons.foreach_get("area", pa)
    lt = np.empty(n, np.int32)
    me.polygons.foreach_get("loop_total", lt)
    nl = len(me.loops)
    lv = np.empty(nl, np.int32)
    me.loops.foreach_get("vertex_index", lv)
    lp = np.repeat(np.arange(n), lt)
    grp, ng = me.calc_smooth_groups(use_bitflags=False)
    g = np.asarray(grp, np.int64)[lp]
    cle = lv.astype(np.int64) * (int(ng) + 2) + g
    _, inv = np.unique(cle, return_inverse=True)
    inv = inv.ravel()
    w = (np.maximum(pa, 1e-9) ** expo)[lp]
    acc = np.zeros((inv.max() + 1, 3))
    np.add.at(acc, inv, pn[lp] * w[:, None])
    ln = acc[inv]
    ln /= np.maximum(np.linalg.norm(ln, axis=1, keepdims=True), 1e-12)
    me.normals_split_custom_set([tuple(v) for v in ln])


def collection():
    sc = bpy.data.scenes.get(SCENE)
    if sc is None:
        sc = bpy.data.scenes.new(SCENE)
    coll = bpy.data.collections.get(SCENE)
    if coll is None:
        coll = bpy.data.collections.new(SCENE)
    if sc.collection.children.get(coll.name) is None:
        sc.collection.children.link(coll)
    return sc, coll


def supprimer(o):
    me = o.data if o.type == "MESH" else None
    bpy.data.objects.remove(o, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)


def poser_etape(coll, etape):
    for o in list(coll.objects):
        if o.name.startswith(PRE) and o.name.endswith("__" + etape):
            supprimer(o)
    for piece, bm in ACC.items():
        nom = PRE + piece + "__" + etape
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        for z in ZONES:
            me.materials.append(materiau(z))
        normales_ponderees(me)
        o = bpy.data.objects.new(nom, me)
        coll.objects.link(o)
    ACC.clear()


def marqueur(coll, nom, pos):
    bm = bm_boite(-0.05, 0.05, -0.05, 0.05, -0.05, 0.05)
    bmesh.ops.translate(bm, vec=Vector(pos), verts=bm.verts)
    me = bpy.data.meshes.new(PRE + nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(materiau("Dessous"))
    o = bpy.data.objects.new(PRE + nom, me)
    coll.objects.link(o)
    o.hide_render = True
    return o


def pos_marqueurs(zmin, zmax):
    yf = -Y
    cg = CABOCHONS[3]          # coin avant-gauche (pan i=7)
    cd = CABOCHONS[0]          # coin avant-droit (pan i=1)
    O = inset(PROF, -0.15)
    sg = coiffe_poly(O, 7, 0.26, 0.45)
    pied = (sg[1] + sg[2]) / 2
    return [
        ("Marqueur_Charniere_A", (XH + 0.24, YAXE, ZAXE)), ("Marqueur_Charniere_B", (-XH - 0.24, YAXE, ZAXE)),
        ("Marqueur_Centre", (0, 0, (zmin + zmax) / 2)), ("Marqueur_Dessous", (0, 0, zmin)),
        ("Marqueur_Avant", (0, -Y - 1.0, HT / 2)), ("Marqueur_Pivot_Barillet", (0, (YB0 + YB1) / 2, ZS)),
        ("Marqueur_Pivot_Loquet_G", (-XL, yf - 0.115, Z_LOQ)), ("Marqueur_Pivot_Loquet_D", (XL, yf - 0.115, Z_LOQ)),
        ("Marqueur_Pivot_Medaillon", (-X_POIG, 0.0, Z_POIG)),
        # éclats : cabochons avant (suivent le couvercle), pointe du chevron avant, coin chromé du socle, bout de la
        # poignée gauche, haut du barillet (il ne bouge qu'à l'ouverture)
        ("Marqueur_Eclat_1_C", (cg.x, cg.y, Z_CABOCHON + 0.08)),
        ("Marqueur_Eclat_2_C", (cd.x, cd.y, Z_CABOCHON + 0.08)),
        ("Marqueur_Eclat_3_C", (0.0, -0.64, ZTH + 0.04)),
        ("Marqueur_Eclat_4", (pied.x, pied.y, HS + 0.12)),
        ("Marqueur_Eclat_5", (-X_POIG - 0.06, -0.62, Z_POIG + 0.05)),
        ("Marqueur_Eclat_6", (-0.22, YB0 - 0.03, ZS + 0.30)),
        # v4 : la lunette chromée de la boucle de ceinturon (en haut à gauche)
        ("Marqueur_Eclat_7", (-0.17, -Y - 0.05, Z_EMBL + 0.12)),
        ("Marqueur_Lueur", (0.0, -Y - 1.6, HT + 0.5)),
        ("Marqueur_Jaillissement", (0.0, 0.0, Z_FOND + 0.05)),
    ]


def assembler(coll):
    groupes = {}
    for o in list(coll.objects):
        if o.name.startswith(PRE) and "__" in o.name:
            groupes.setdefault(o.name[len(PRE):].split("__")[0], []).append(o)
    for o in list(coll.objects):         # anciens objets finaux + marqueurs
        if o.name.startswith(PRE) and "__" not in o.name:
            supprimer(o)
    for piece in sorted(groupes, key=lambda p: (p.startswith("Anim_"), p.startswith("Neon_"), p)):
        lst = groupes[piece]
        bm = bmesh.new()
        for o in sorted(lst, key=lambda o: o.name):
            bm.from_mesh(o.data)
        me = bpy.data.meshes.new(PRE + piece)
        bm.to_mesh(me)
        bm.free()
        for z in ZONES:
            me.materials.append(materiau(z))
        normales_ponderees(me)
        o = bpy.data.objects.new(PRE + piece, me)
        coll.objects.link(o)
        for x in lst:
            supprimer(x)
    pts = [o.matrix_world @ v.co for o in coll.objects if o.type == "MESH" for v in o.data.vertices]
    zmin, zmax = min(p.z for p in pts), max(p.z for p in pts)
    for nom, p in pos_marqueurs(zmin, zmax):
        marqueur(coll, nom, p)


# ===================================================================================================  LES ÉTAPES
def dessous(f):
    return "Dessous" if f.normal.z < -0.99 else None


def etape_socle():
    # socle marine à pans coupés, haut chanfreiné
    bm = bm_prisme(inset(PROF, -0.10), 0.0, HS)
    chanfreiner(bm, lambda e: all(abs(v.co.z - HS) < 1e-4 for v in e.verts), 0.09)
    ajouter("Corps", bm, "Marine", 0.035, 2, zones_faces=dessous, filtre=visible_sauf(au_sol))
    # coiffes d'angle chromées (bas) ; v4 : pas de biseau sur les arêtes posées au sol ni noyées dans le corps
    O = inset(PROF, -0.15)
    for i in CHANFREINS:
        bm = coiffe(O, i, 0.26, 0.45, 0.0, HS + 0.16)
        chanfreiner(bm, lambda e: all(abs(v.co.z - (HS + 0.16)) < 1e-4 for v in e.verts), 0.07)
        ajouter("Corps", bm, "Argent", 0.045, 2, zones_faces=dessous, filtre=visible_sauf(au_sol, dans_le_corps),
                cachee=dans_le_corps)


def etape_corps():
    # coque bleue (murs + rebord marine) et intérieur
    ajouter("Corps", bm_coque(PROF, HS - 0.06, HC, T), "Bleu", 0.07, 3,
            zones_faces=lambda f: "Rebord" if f.normal.z > 0.99 else None)
    ajouter("Corps", bm_cuve(CAV, Z_FOND, HC), "Interieur", 0.0, lissage=30)
    ajouter("Neon_Interieur", bm_prisme(CAV, Z_FOND - 0.04, Z_FOND), "Neon_Interieur", lisse=False)
    ajouter("Neon_Fente", bm_anneau(inset(PROF, 0.05), inset(PROF, T - 0.06), HC - 0.03, HL - 0.012),
            "Neon_Fente", lisse=False)
    # ceinture chromée
    ajouter("Corps", bm_anneau(inset(PROF, -0.06), inset(PROF, 0.03), CEINT[0], CEINT[1], True), "Argent", 0.035, 2,
            filtre=non_verticale)
    # sangles d'angle marine + rivets + barrette néon (v3) dans une lunette chromée (v4)
    prof = profil_barrette()
    for i in CHANFREINS:
        ajouter("Corps", sangle(0.085, 0.03, i, 0.24, HS - 0.02, HC - 0.06), "Marine", 0.04, 1)
        c, nrm = milieu_pan(0.085, i)
        for z in (0.70, 1.76):
            ajouter("Corps", bm_rivet((c.x, c.y, z), nrm, 0.075), "Rivet", 0.022, 1, angle=50, lissage=60)
        t = Vector((-nrm.y, nrm.x, 0.0))
        ajouter("Neon_Sangles", bm_prisme_plan(prof, -0.01, 0.022, (c.x, c.y, 0.0), t, (0, 0, 1), nrm),
                "Neon_Sangles", lisse=False)
        ajouter("Corps", bm_cadre_plan(prof, 0.010, 0.040, -0.004, 0.015, (c.x, c.y, 0.0), t, (0, 0, 1), nrm),
                "Argent", 0.0, lissage=40)
    # rivets de la ceinture
    zc = (CEINT[0] + CEINT[1]) / 2
    for x in (-0.72, 0.72):
        for s in (-1, 1):
            ajouter("Corps", bm_rivet((x, s * (Y + 0.06), zc), (0, s, 0), 0.07), "Rivet", 0.022, 1, angle=50,
                    lissage=60)
    for y in (-0.42, 0.42):
        for s in (-1, 1):
            ajouter("Corps", bm_rivet((s * (X + 0.06), y, zc), (s, 0, 0), 0.07), "Rivet", 0.022, 1, angle=50,
                    lissage=60)
    # emblème (v4) : une BOUCLE DE CEINTURON western ovale (lunette chromée bombée + émail bleu nuit) et, dessus,
    # les deux cartouches croisées en laiton de la v3 (un peu plus courtes pour tenir dans la boucle)
    a, b, l = BOUCLE
    O_emb, U, V, F = (0.0, -Y, Z_EMBL), (1, 0, 0), (0, 0, 1), (0, -1, 0)
    ajouter("Corps", bm_ovale_balaye(a, b, [(-l, 0.012)], O_emb, U, V, F, 24, centre=0.012), "Email", 0.0,
            lissage=30)
    lunette = [(-l, 0.012), (-l + 0.005, 0.027), (-l + 0.014, 0.035), (-0.012, 0.035), (-0.003, 0.026),
               (0.0, -0.004)]
    ajouter("Corps", bm_ovale_balaye(a, b, lunette, O_emb, U, V, F, 24), "Argent", 0.0, lissage=70)
    prof = [(s * K_CART, r * K_CART) for s, r in profil_cartouche()]
    for sgn in (-1, 1):
        d = Vector((math.cos(ANGLE_EMBL), 0.0, sgn * math.sin(ANGLE_EMBL)))
        lat = Vector((-d.z, 0.0, d.x))
        ajouter("Corps", bm_demi_revolution(prof, (0.0, -Y - 0.010, Z_EMBL), d, lat, (0, -1, 0), 6),
                "Laiton", 0.0, lisse=True, lissage=70)


def etape_facade():
    yf = -Y
    for xs, nom in ((-XL, "Anim_Loquet_G"), (XL, "Anim_Loquet_D")):
        # embase chromée (fixe) ; levier marine + axe chromé = pièce animée (le levier bascule vers l'avant)
        ajouter("Corps", bm_boite(xs - 0.25, xs + 0.25, yf - 0.07, yf + 0.02, 1.46, 1.98), "Argent", 0.04, 2,
                filtre=visible_sauf(lambda p: p.y > yf - 1e-4), cachee=lambda p: p.y > yf - 1e-4)
        lev = [(xs - 0.17, 1.52), (xs + 0.17, 1.52), (xs + 0.12, HC), (xs - 0.12, HC)]
        ajouter(nom, bm_prisme(lev, yf - 0.18, yf - 0.06, axe="y"), "Marine", 0.035, 2)
        ajouter(nom, bm_cyl((xs, yf - 0.115, Z_LOQ), (1, 0, 0), 0.075, 0.46, 10), "Argent", 0.02, 1, angle=40)
        # tirette chromée en haut du levier
        ajouter(nom, bm_boite(xs - 0.10, xs + 0.10, yf - 0.215, yf - 0.15, HC - 0.13, HC - 0.03), "Argent", 0.025, 1)
        # v4 : nervure emboutie en relief sur le levier (bleu verni sur marine mat), en géométrie : la v3 n'avait
        # qu'un aplat
        stade = ([(xs + 0.036 * math.cos(math.pi * k / 6), 1.92 + 0.036 * math.sin(math.pi * k / 6)) for k in range(7)]
                 + [(xs - 0.036 * math.cos(math.pi * k / 6), 1.77 - 0.036 * math.sin(math.pi * k / 6)) for k in range(7)])
        ajouter(nom, bm_prisme(stade, yf - 0.204, yf - 0.17, axe="y"), "Bleu", 0.010, 1,
                filtre=visible_sauf(lambda p: p.y > yf - 0.18 + 1e-4), cachee=lambda p: p.y > yf - 0.18 + 1e-4)
    # poignées latérales : pattes marine + barre chromée
    for s in (-1, 1):
        for yy in (-0.52, 0.52):
            x0, x1 = sorted((s * (X - 0.02), s * (X + 0.17)))
            ajouter("Corps", bm_boite(x0, x1, yy - 0.11, yy + 0.11, 1.50, 1.84), "Marine", 0.045, 1,
                    filtre=visible_sauf(lambda p: abs(p.x) < X + 1e-4), cachee=lambda p: abs(p.x) < X + 1e-4)
        ajouter("Corps", bm_cyl((s * X_POIG, 0, Z_POIG), (0, 1, 0), 0.08, 1.30, 12), "Argent", 0.03, 1)
    # plaque d'identité (v3) accrochée à la poignée gauche : anneau + écusson chromé
    xm = -X_POIG
    # (anneau : rayon intérieur 0,09 > barre 0,08 ; centre abaissé pour que l'anneau pende sans toucher la barre ;
    # son bas traverse le haut de l'écusson, où un trou est peint)
    ajouter("Anim_Medaillon", bm_tore((xm, 0.0, Z_POIG - 0.005), (0, 1, 0), 0.11, 0.02, 10, 4), "Argent", 0.0,
            lissage=100)
    ecu = [(-0.15, 1.56), (-0.135, 1.59), (-0.11, 1.60), (0.11, 1.60), (0.135, 1.59), (0.15, 1.56), (0.15, 1.31),
           (0.0, 1.165), (-0.15, 1.31)]
    ajouter("Anim_Medaillon", bm_prisme(ecu, xm - 0.024, xm + 0.024, axe="x"), "Medaille", 0.018, 2, angle=30)
    # charnières (côté corps) : pattes + nœuds extérieurs
    for xs in (-XH, XH):
        ajouter("Corps", bm_boite(xs - 0.24, xs + 0.24, Y - 0.02, Y + 0.08, HC - 0.44, HC - 0.06), "Marine", 0.035, 1,
                filtre=visible_sauf(lambda p: p.y < Y + 1e-4), cachee=lambda p: p.y < Y + 1e-4)
        for s in (-1, 1):
            x0, x1 = sorted((xs + s * 0.125, xs + s * 0.24))
            ajouter("Corps", bm_cyl(((x0 + x1) / 2, YAXE, ZAXE), (1, 0, 0), 0.12, x1 - x0, 10), "Argent", 0.02, 1, angle=40)


def etape_couvercle():
    # bloc du couvercle (bleu), haut chanfreiné
    bm = bm_prisme(PROF, HL, HT)
    chanfreiner(bm, lambda e: all(abs(v.co.z - HT) < 1e-4 for v in e.verts), 0.16)
    # (v4 : arêtes verticales cachées sous les sangles / coiffes, arêtes du bas cachées dans le bandeau)
    ajouter("Couvercle", bm, "Bleu", 0.06, 3, zones_faces=dessous,
            filtre=lambda e: non_verticale(e, visible_sauf(lambda p: p.z < HL + 1e-4)))
    # bandeau marine du bas du couvercle
    ajouter("Couvercle", bm_anneau(inset(PROF, -0.06), inset(PROF, 0.03), HL, HL + 0.24, True), "Marine", 0.035, 2,
            zones_faces=dessous, filtre=non_verticale)
    # v4 : jonc de laiton incrusté à mi-hauteur du bandeau (passe sous les sangles, les gâches et la serrure)
    ajouter("Couvercle", bm_anneau(inset(PROF, -0.069), inset(PROF, -0.054), HL + Z_JONC[0], HL + Z_JONC[1], True),
            "Laiton", 0.0, lissage=40)
    # sangles d'angle (suite de celles du corps) + coiffes chromées + cabochons néon (v3)
    O = inset(PROF, -0.11)
    for k, i in enumerate(CHANFREINS):
        ajouter("Couvercle", sangle(0.085, 0.03, i, 0.24, HL, HT - 0.26), "Marine", 0.04, 1, zones_faces=dessous)
        bm = coiffe(O, i, 0.30, 0.62, HT - 0.36, Z_CABOCHON)
        chanfreiner(bm, lambda e: all(abs(v.co.z - Z_CABOCHON) < 1e-4 for v in e.verts), 0.09)
        ajouter("Couvercle", bm, "Argent", 0.045, 2, zones_faces=dessous)
        cc = CABOCHONS[k]
        ajouter("Neon_Cabochons_C", bm_dome((cc.x, cc.y, Z_CABOCHON - 0.012), 0.12, 0.095, 10, 3),
                "Neon_Cabochons_C", lisse=True, lissage=80)
    # trappe blindée marine (flancs inclinés) + rivets
    ajouter("Couvercle", bm_loft(rect(*TRAPPE_BAS), ZTB, rect(*TRAPPE_HAUT), ZTH), "Marine", 0.04, 2,
            filtre=visible_sauf(lambda p: p.z < ZTB + 1e-4), cachee=lambda p: p.z < ZTB + 1e-4)
    for x in (-0.98, 0.98):
        for y in (-0.48, 0.48):
            ajouter("Couvercle", bm_rivet((x, y, ZTH), (0, 0, 1), 0.065), "Rivet", 0.022, 1, angle=50, lissage=60)
    # chevrons lumineux (pointent vers l'avant), chacun serti dans un cadre chromé fin (v4)
    for chev in CHEVRONS:
        ajouter("Neon_Chevrons_C", bm_prisme(chev, ZTH - 0.01, ZTH + 0.03), "Neon_Chevrons_C", lisse=False)
        ajouter("Couvercle", bm_cadre_plan(chev, 0.012, 0.048, -0.004, 0.018, (0, 0, ZTH), (1, 0, 0), (0, 1, 0),
                                           (0, 0, 1)), "Argent", 0.0, lissage=40)
    # gâches des loquets (chrome) avec leur bec
    yf = -Y
    for xs in (-XL, XL):
        ajouter("Couvercle", bm_boite(xs - 0.2, xs + 0.2, yf - 0.11, yf + 0.0, HL, HL + 0.36), "Argent", 0.04, 2,
                zones_faces=dessous, filtre=visible_sauf(lambda p: p.y > yf - 1e-4),
                cachee=lambda p: p.y > yf - 1e-4)
        ajouter("Couvercle", bm_boite(xs - 0.13, xs + 0.13, yf - 0.19, yf - 0.08, HL, HL + 0.10), "Argent", 0.03, 2,
                zones_faces=dessous, filtre=visible_sauf(lambda p: p.y > yf - 0.11 + 1e-4),
                cachee=lambda p: p.y > yf - 0.11 + 1e-4)
    # charnières (côté couvercle) : patte + nœud central
    for xs in (-XH, XH):
        ajouter("Couvercle", bm_boite(xs - 0.11, xs + 0.11, Y - 0.03, Y + 0.10, HL + 0.04, HL + 0.42), "Marine", 0.035,
                1, zones_faces=dessous, filtre=visible_sauf(lambda p: p.y < Y + 1e-4), cachee=lambda p: p.y < Y + 1e-4)
        ajouter("Couvercle", bm_cyl((xs, YAXE, ZAXE), (1, 0, 0), 0.12, 0.23, 10), "Argent", 0.02, 1, angle=40)


def profil_barillet(R=0.40, n=36, creux=0.075, larg=0.24):
    """cercle à 6 cannelures (entre les chambres) : la silhouette d'un barillet de revolver"""
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        r = R
        for f in range(6):
            af = math.radians(60 * f)          # cannelures à 0, 60, ... ; chambres à 30 + 60k
            d = math.atan2(math.sin(a - af), math.cos(a - af))
            if abs(d) < larg:
                r -= creux * (math.cos(d / larg * math.pi / 2) ** 2)
        pts.append((r * math.cos(a), ZS + r * math.sin(a)))
    return pts


def angles_chambres():
    return [math.radians(30 + 60 * k) for k in range(6)]


def etape_serrure():
    yf = -Y
    # plaque hexagonale chromée à cheval sur la fente + 2 pênes latéraux
    hexa = [(0.53 * math.cos(math.radians(60 * k)), ZS + 0.53 * math.sin(math.radians(60 * k))) for k in range(6)]
    ajouter("Serrure", bm_prisme(hexa, yf - 0.17, yf - 0.01, axe="y"), "Argent", 0.045, 3)
    for s in (-1, 1):
        ajouter("Serrure", bm_cyl((s * 0.60, yf - 0.09, ZS), (1, 0, 0), 0.07, 0.22, 10), "Argent", 0.02, 1,
                angle=40)
    # v4 : bague de laiton bombée autour du barillet (le bijou de la façade), posée sur la plaque
    ri, re = R_BAGUE
    # (le pied descend de 0,02 dans la plaque : rien ne flotte au-dessus de son biseau)
    bague = [(ri, -0.02), (ri, 0.040), (ri + 0.007, 0.054), (ri + 0.017, 0.060), (re - 0.010, 0.056), (re, 0.038),
             (re, -0.02)]
    ajouter("Serrure", bm_revolution(bague, (0.0, yf - 0.17, ZS), (0, -1, 0), 24), "Laiton", 0.0, lissage=60)
    # barillet (pièce animée) : 6 cannelures, 6 chambres CHARGÉES (culots en laiton), axe central
    prof = profil_barillet()
    ajouter("Anim_Barillet", bm_prisme(prof, YB1, YB0, axe="y"), "Barillet", 0.045, 2, angle=40, lissage=40,
            filtre=lambda e: all(v.co.y < YB0 + 0.01 for v in e.verts))
    for a in angles_chambres():
        cx, cz = RCH * math.cos(a), ZS + RCH * math.sin(a)
        bm = bm_cyl((cx, YB0 - 0.001, cz), (0, -1, 0), R_CULOT, 0.042, 14, sans_bas=True)   # v4 : 14 pans (v3 : 10)
        ajouter("Anim_Barillet", bm, "Laiton", 0.012, 1, angle=40, lissage=60,
                filtre=lambda e: all(v.co.y < YB0 - 0.015 for v in e.verts))
    ajouter("Anim_Barillet", bm_cyl((0, YB0 - 0.025, ZS), (0, -1, 0), 0.08, 0.07, 10, r2=0.058), "Argent", 0.015, 1,
            angle=40)


ETAPES_ORDRE = [("socle", etape_socle), ("corps", etape_corps), ("facade", etape_facade),
                ("couvercle", etape_couvercle), ("serrure", etape_serrure)]


def construire(nom_scene=SCENE, etapes=None):
    """construit la caisse dans la scène nom_scene (collection du même nom). Marche en direct ET en headless :
    pas d'opérateur, pas de contexte, seulement des données à préfixe CV4_Outlaw_."""
    assert nom_scene == SCENE
    sc, coll = collection()
    voulues = etapes or [e for e, _ in ETAPES_ORDRE] + ["assemblage"]
    for nom, fn in ETAPES_ORDRE:
        if nom in voulues:
            t0 = time.time()
            ACC.clear()
            fn()
            poser_etape(coll, nom)
            print("   étape %-10s %.2f s" % (nom, time.time() - t0))
    if "assemblage" in voulues:
        assembler(coll)
    tri = {}
    for o in coll.objects:
        if o.type == "MESH" and "Marqueur" not in o.name:
            tri[o.name] = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print("   triangles :", tri, "TOTAL", sum(tri.values()))
    return sc, coll


def poser_version_texturee(chemin):
    """EN DIRECT : remplace les pièces de la scène par celles du .blend cuit en arrière-plan (ajout de données
    seulement ; noms déjà préfixés CV4_Outlaw_V4_ dans le fichier, renommés CV4_Outlaw_<pièce> ici)."""
    sc, coll = collection()
    with bpy.data.libraries.load(chemin, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(PRE + "V4_")]
    for o in list(coll.objects):
        if o.name.startswith(PRE):
            supprimer(o)
    for o in dst.objects:
        if o is None:
            continue
        piece = o.name[len(PRE + "V4_"):]
        o.name = PRE + piece
        if o.data is not None:
            o.data.name = PRE + piece
        coll.objects.link(o)
    # anciennes matières / images de CETTE caisse devenues orphelines (seulement mon préfixe)
    for m in list(bpy.data.materials):
        if m.name.startswith(PRE + "V4_") and m.users == 0:
            bpy.data.materials.remove(m)
    for im in list(bpy.data.images):
        if im.name.startswith(PRE + "V4_") and im.users == 0:
            bpy.data.images.remove(im)
    print("   version texturée posée :", len([o for o in dst.objects if o]), "objets")


# ===================================================================================================  HEADLESS
# --------------------------------------------------------------------------------------------- UV + cuisson
def gpu(sc):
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


K_OBJ = {"Serrure": 1.7, "Anim_Barillet": 2.3, "Anim_Medaillon": 1.5, "Anim_Loquet_G": 1.1, "Anim_Loquet_D": 1.1}


def uv_atlas(tex):
    """UN atlas pour les pièces texturées ; le dessous de la caisse et l'intérieur reçoivent moins de place"""
    _mode_edition(tex, lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.002,
                                                        area_weight=0.0, correct_aspect=True,
                                                        scale_to_bounds=False))
    for o in tex:
        k_obj = K_OBJ.get(o.name, 1.0)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        for ilot in _ilots(bm, uvl):
            k = 1.0
            for idx, f in enumerate(ilot):
                z = ZONES[f.material_index]
                kf = {"Interieur": 0.8, "Dessous": 0.45, "Laiton": 1.4, "Email": 2.2, "Argent": 1.2, "Rivet": 1.2}.get(z, 1.0)
                cz = f.calc_center_median().z
                if f.normal.z < -0.7 and cz < 0.2:
                    kf = 0.25
                elif z == "Dessous" and abs(cz - HL) < 0.03 and f.calc_area() > 0.5:
                    kf = 0.95          # v4 : dessous du couvercle (vu en grand à l'ouverture) : emblème net
                k = kf if idx == 0 else max(k, kf)
            k *= k_obj
            if k != 1.0:
                uvs = [l[uvl] for f in ilot for l in f.loops]
                c = sum((u.uv for u in uvs), Vector((0, 0))) / len(uvs)
                for u in uvs:
                    u.uv = c + (u.uv - c) * k
        bm.to_mesh(o.data)
        bm.free()
    _mode_edition(tex, lambda: bpy.ops.uv.pack_islands(rotate=True, rotate_method="ANY", scale=True,
                                                       margin_method="FRACTION", margin=0.004, shape_method="CONCAVE"))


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


def _passe(m, zid, quoi, img):
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.nodes.active = t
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
    elif quoi in ("nor", "nls"):
        g = nt.nodes.new("ShaderNodeNewGeometry")
        vm = nt.nodes.new("ShaderNodeVectorMath")
        vm.operation = "MULTIPLY_ADD"
        vm.inputs[1].default_value = (0.5, 0.5, 0.5)
        vm.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt.links.new(g.outputs["True Normal" if quoi == "nor" else "Normal"], vm.inputs[0])
        nt.links.new(vm.outputs[0], em.inputs["Color"])
    elif quoi == "bord":
        g = nt.nodes.new("ShaderNodeNewGeometry")
        bv = nt.nodes.new("ShaderNodeBevel")
        bv.samples = 8
        bv.inputs["Radius"].default_value = 0.03
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        nt.links.new(bv.outputs["Normal"], d.inputs[0])
        nt.links.new(g.outputs["True Normal"], d.inputs[1])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "SUBTRACT"
        mm.inputs[0].default_value = 1.0
        nt.links.new(d.outputs["Value"], mm.inputs[1])
        nt.links.new(mm.outputs[0], em.inputs["Color"])


def cuire_donnees(sc, tex, groupes_ecartes):
    """cartes de données (float) : zone, position, normale vraie, normale lissée, arêtes, AO. Pendant l'AO, le
    couvercle et la serrure sont éloignés (rien de noir n'apparaît quand ils bougent)."""
    gpu(sc)
    sc.render.bake.margin = 0           # pas de marge : celle d une pièce écraserait les îlots des pièces cuites avant (dilatation numpy ensuite)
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
    res = {}
    for quoi, typ, ech in (("id", "EMIT", 1), ("pos", "EMIT", 1), ("nor", "EMIT", 1), ("nls", "EMIT", 1),
                           ("bord", "EMIT", 48), ("ao", "AO", 192), ("aoc", "AO", 128)):
        t0 = time.time()
        img = bpy.data.images.new("D_" + quoi, RES, RES, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in mats:
            _passe(m, ZONES.index(m.name[len(PRE) + 2:]) + 1, quoi, img)
        sc.cycles.samples = ech
        sc.world.light_settings.distance = 0.07 if quoi == "aoc" else 0.7     # aoc : creux tout proches (jonctions)
        if quoi == "ao":
            for k, g in enumerate(groupes_ecartes):
                for o in g:
                    o.matrix_world = Matrix.Translation((0, 0, 40 + 40 * k)) @ o.matrix_world
        bpy.ops.object.bake(type=typ, margin=0, use_clear=True)
        if quoi == "ao":
            for g in groupes_ecartes:
                for o in g:
                    o.matrix_world = Matrix.Identity(4)
        a = np.empty(RES * RES * 4, np.float32)
        img.pixels.foreach_get(a)
        res[quoi] = a.reshape(RES, RES, 4)
        bpy.data.images.remove(img)
        print("   cuisson %-5s %.1f s" % (quoi, time.time() - t0))
    return res


# ------------------------------------------------------------------------------------------ peinture (numpy)
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    t = np.asarray(t, np.float32)
    a = np.asarray(a, np.float32)
    b = np.asarray(b, np.float32)
    if t.ndim == 1:
        t = t[:, None]
    return a * (1 - t) + b * t


def _dir(az, el):
    a, e = math.radians(az), math.radians(el)
    return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)], np.float32)


L_PEINT = np.array([-0.45, -0.45, 0.77], np.float32)
L_PEINT /= np.linalg.norm(L_PEINT)
H_SPEC = L_PEINT + _dir(-35.0, 22.0)            # demi-vecteur lumière clé / vue 3/4 (vitrine, icône, menu)
H_SPEC /= np.linalg.norm(H_SPEC)
H_SPEC2 = np.array([0.55, -0.35, 0.76], np.float32)   # 2e éclat, plus petit (lumière de contour à droite)
H_SPEC2 /= np.linalg.norm(H_SPEC2)


class Toile:
    def __init__(self, P, N, NL, B, AO, AOC):
        self.P, self.N, self.NL, self.B, self.AO, self.AOC = P, N, NL, B, AO, AOC
        n = len(P)
        self.C = np.zeros((n, 3), np.float32)
        self.R = np.full(n, 0.35, np.float32)
        self.M = np.zeros(n, np.float32)
        self.H = np.zeros(n, np.float32)


H_TOTAL = 3.2


def f_peint(Tl, base, haut, ombre, arete, dessus=None, rugo=0.32, metal=0.0, grad=(0.0, H_TOTAL), ao=0.6,
            arete_force=0.8, haut_bord=0.55, chrome=None, cle=0.0, spec=0.0, spec_seuil=(0.955, 0.992)):
    """peinture vernie cartoon : dégradé vertical doux, dessus plus clair, « chrome » peint (les biseaux tournés vers
    le haut prennent le ciel, ceux du bas une bande sombre), lumière clé peinte douce, arêtes claires peintes,
    éclats peints (normales lissées), occlusion teintée (vers une ombre saturée, jamais vers le noir)"""
    z = Tl.P[:, 2]
    t = sstep(0.0, 1.0, (z - grad[0]) / (grad[1] - grad[0]))
    C = mix(c01(base)[None, :], c01(haut)[None, :], t)
    nl = Tl.NL
    if dessus is not None:
        C = mix(C, c01(dessus)[None, :], sstep(0.6, 0.97, Tl.N[:, 2]))
    if chrome is not None:
        clair, sombre, force = chrome
        up = sstep(0.30, 0.80, nl[:, 2]) * (1 - sstep(0.93, 0.99, nl[:, 2]))
        dn = sstep(0.12, 0.55, -nl[:, 2])
        C = mix(C, c01(clair)[None, :], up * force)
        C = mix(C, c01(sombre)[None, :], dn * force * 0.85)
    if cle:
        lam = np.clip(nl @ L_PEINT, -1, 1)
        C = C * (1.0 + cle * (sstep(-0.3, 1.0, lam) - 0.5))[:, None]
    # arêtes : carte « bord » (fines) + biseaux / pans tournés vers le haut (ils « prennent » la lumière)
    nz = Tl.N[:, 2]
    biseau_haut = sstep(0.15, 0.40, nz) * (1 - sstep(0.86, 0.97, nz))
    convexe = sstep(0.80, 0.95, Tl.AOC)                     # arête saillante (pas une jonction entre deux pièces)
    e = np.clip(np.clip(Tl.B * 2.6, 0, 1) * 0.7 * convexe + biseau_haut * haut_bord, 0, 1) * np.clip(Tl.AO * 1.3, 0, 1) ** 2
    C = mix(C, c01(arete)[None, :], e * arete_force)
    if spec:
        s1 = sstep(spec_seuil[0], spec_seuil[1], nl @ H_SPEC)
        s2 = sstep(spec_seuil[0] + 0.01, spec_seuil[1], nl @ H_SPEC2) * 0.55
        s = np.clip(np.maximum(s1, s2) * np.clip(Tl.AO * 1.4, 0, 1), 0, 1)
        C = mix(C, np.ones(3, np.float32)[None, :], s * spec)
        e = np.maximum(e, s)
    k = 1 - ao * (1 - np.clip(Tl.AO, 0, 1))
    C = mix(c01(ombre)[None, :], C, k)
    Tl.C[:] = C
    Tl.R[:] = rugo - 0.06 * e
    Tl.M[:] = metal
    Tl.H[:] = 0.0


def motif_chambres(Tl):
    """face avant du barillet : bouche sombre autour de chaque culot, chanfrein clair, cercle gravé"""
    m = (Tl.N[:, 1] < -0.8).astype(np.float32)
    px, pz = Tl.P[:, 0], Tl.P[:, 2] - ZS
    bouche = np.zeros_like(px)
    chanf = np.zeros_like(px)
    for ang in angles_chambres():
        d = np.hypot(px - RCH * math.cos(ang), pz - RCH * math.sin(ang))
        bouche = np.maximum(bouche, 1 - sstep(0.084, 0.090, d))
        chanf = np.maximum(chanf, (1 - sstep(0.108, 0.116, d)) * sstep(0.088, 0.094, d))
    rr = np.hypot(px, pz)
    g = (1 - sstep(0.006, 0.012, np.abs(rr - 0.375)))
    bouche, chanf, g = bouche * m, chanf * m, g * m
    Tl.C[:] = mix(Tl.C, c01((250, 253, 255))[None, :], chanf * 0.9)
    Tl.C[:] = mix(Tl.C, c01((10, 18, 52))[None, :], bouche * 0.95)
    Tl.C[:] = mix(Tl.C, c01((56, 74, 130))[None, :], g * 0.8)
    Tl.H[:] = Tl.H + 0.006 * chanf - 0.010 * bouche - 0.008 * g


def motif_culots(Tl):
    """culots des cartouches (face avant, laiton) : amorce argentée sertie, filet du culot"""
    m = (Tl.N[:, 1] < -0.8) & (Tl.P[:, 1] < YB0 - 0.01)
    if not m.any():
        return
    px, pz = Tl.P[:, 0], Tl.P[:, 2] - ZS
    amorce = np.zeros_like(px)
    sert = np.zeros_like(px)
    filet = np.zeros_like(px)
    for ang in angles_chambres():
        d = np.hypot(px - RCH * math.cos(ang), pz - RCH * math.sin(ang))
        amorce = np.maximum(amorce, 1 - sstep(0.024, 0.028, d))
        sert = np.maximum(sert, (1 - sstep(0.031, 0.035, d)) * sstep(0.026, 0.029, d))
        filet = np.maximum(filet, 1 - sstep(0.003, 0.007, np.abs(d - 0.052)))
    mf = m.astype(np.float32)
    # amorce : argent clair
    Tl.C[:] = mix(Tl.C, c01((222, 230, 246))[None, :], amorce * mf)
    Tl.C[:] = mix(Tl.C, c01((120, 66, 14))[None, :], sert * mf * 0.95)
    Tl.C[:] = mix(Tl.C, c01((150, 88, 20))[None, :], filet * mf * 0.7)
    Tl.H[:] = Tl.H - 0.006 * sert * mf - 0.004 * filet * mf + 0.002 * amorce * mf
    Tl.R[:] = np.where(amorce * mf > 0.5, 0.18, Tl.R)


def motif_sertis(Tl):
    """coiffes du couvercle : sertissure sombre + liseré chromé clair autour de chaque cabochon"""
    m = ((Tl.N[:, 2] > 0.9) & (Tl.P[:, 2] > Z_CABOCHON - 0.03)).astype(np.float32)
    s = np.zeros(len(Tl.P), np.float32)
    lis = np.zeros(len(Tl.P), np.float32)
    for c in CABOCHONS:
        d = np.hypot(Tl.P[:, 0] - c.x, Tl.P[:, 1] - c.y)
        s = np.maximum(s, 1 - sstep(0.130, 0.137, d))
        lis = np.maximum(lis, (1 - sstep(0.150, 0.160, d)) * sstep(0.136, 0.142, d))
    Tl.C[:] = mix(Tl.C, c01((14, 26, 74))[None, :], s * m)
    Tl.C[:] = mix(Tl.C, c01((255, 255, 255))[None, :], lis * m * 0.85)
    Tl.H[:] = Tl.H - 0.008 * s * m + 0.006 * lis * m


def motif_trappe(Tl):
    """filet gravé autour du dessus de la trappe (plaque blindée) + liseré clair"""
    m = ((Tl.N[:, 2] > 0.9) & (Tl.P[:, 2] > ZTH - 0.05)).astype(np.float32)
    x1, y1, c1 = TRAPPE_HAUT
    x, y = np.abs(Tl.P[:, 0]), np.abs(Tl.P[:, 1])
    d = np.maximum(np.maximum(x - x1, y - y1), (x + y - (x1 + y1 - c1)) / math.sqrt(2))
    ligne = (1 - sstep(0.010, 0.018, np.abs(d + 0.085))) * m
    clair = (1 - sstep(0.010, 0.020, np.abs(d + 0.05))) * m
    # dessus de la trappe : léger dégradé avant -> arrière (le chevron avant ressort)
    fond = sstep(-0.8, 0.8, Tl.P[:, 1]) * m * (d < -0.09)
    Tl.C[:] = mix(Tl.C, Tl.C * 0.82, fond * 0.6)
    Tl.C[:] = mix(Tl.C, c01((8, 16, 50))[None, :], ligne * 0.9)
    Tl.C[:] = mix(Tl.C, c01((214, 228, 255))[None, :], clair * 0.85)      # liseré chromé
    Tl.H[:] = Tl.H - 0.012 * ligne + 0.006 * clair
    # v4 : autour des chevrons sertis (cadre chromé en relief, 0,012 -> 0,048) : gorge sombre dans l'interstice,
    # halo de lumière bleutée sur la plaque autour du cadre
    if m.any():
        dmin = np.full(len(Tl.P), 9.0, np.float32)
        for poly in CHEVRONS:
            dmin = np.minimum(dmin, dist_poly(Tl.P[:, 0], Tl.P[:, 1], poly))
        dmin = np.maximum(dmin, 0.0)
        halo = (1 - sstep(0.05, 0.24, dmin)) ** 1.6 * m
        gorge = (1 - sstep(0.012, 0.020, dmin)) * m
        Tl.C[:] = mix(Tl.C, c01((40, 88, 212))[None, :], halo * 0.45)
        Tl.C[:] = mix(Tl.C, c01((3, 8, 34))[None, :], gorge * 0.95)
        Tl.H[:] = Tl.H - 0.008 * gorge


def dist_poly(px, py, poly):
    """distance (numpy) des points au contour d'un polygone 2D quelconque ; négative dedans"""
    d = np.full(px.shape, 1e9, np.float32)
    dedans = np.zeros(px.shape, bool)
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        ex, ey = bx - ax, by - ay
        t = np.clip(((px - ax) * ex + (py - ay) * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, np.hypot(px - ax - t * ex, py - ay - t * ey))
        if abs(ey) > 1e-12:
            dedans ^= ((ay > py) != (by > py)) & (px < ax + (py - ay) * ex / ey)
    return np.where(dedans, -d, d)


def motif_flancs_trappe(Tl):
    """v4 : flancs inclinés de la trappe blindée : dégradé franc (sombre en bas, clair en haut) + filet de lumière
    net sous l'arête du haut (avant : un aplat violet)"""
    z = Tl.P[:, 2]
    m = ((Tl.N[:, 2] > 0.3) & (Tl.N[:, 2] < 0.85) & (z > ZTB - 0.02) & (z < ZTH + 0.02)
         & (np.abs(Tl.P[:, 0]) < TRAPPE_BAS[0] + 0.05) & (np.abs(Tl.P[:, 1]) < TRAPPE_BAS[1] + 0.05)).astype(np.float32)
    if not m.any():
        return
    u = np.clip((z - ZTB) / (ZTH - ZTB), 0, 1)
    face_avant = sstep(-0.3, -0.7, Tl.N[:, 1])                    # le flanc avant est un peu plus clair
    deg = mix(c01((8, 22, 84))[None, :], c01((52, 98, 214))[None, :], sstep(0.0, 1.0, u)[:, None])
    deg = deg * (1 + 0.12 * face_avant)[:, None]
    fil = sstep(0.74, 0.80, u) * (1 - sstep(0.86, 0.91, u))
    Tl.C[:] = mix(Tl.C, deg, m * 0.85)
    Tl.C[:] = mix(Tl.C, c01((140, 190, 255))[None, :], fil * m * 0.7)


def motif_gorges_neon(Tl):
    """v4 : les barrettes néon des sangles d'angle sont serties : gorge sombre autour + lèvre chromée fine"""
    m = (np.abs(Tl.N[:, 2]) < 0.3)
    if not m.any():
        return
    w = 0.052
    zm, hh = (SANGLE_NEON[0] + SANGLE_NEON[1]) / 2, (SANGLE_NEON[1] - SANGLE_NEON[0]) / 2 - w
    d = np.full(len(Tl.P), 9.0, np.float32)
    for i in CHANFREINS:
        c, nrm = milieu_pan(0.085, i)
        dx, dy = Tl.P[:, 0] - c.x, Tl.P[:, 1] - c.y
        dh = np.abs(dx * -nrm.y + dy * nrm.x)                      # le long du pan
        dn = np.abs(dx * nrm.x + dy * nrm.y)                       # hors du plan du pan
        dz = np.maximum(np.abs(Tl.P[:, 2] - zm) - hh, 0)
        d = np.minimum(d, np.where(dn < 0.03, np.hypot(dh, dz), 9.0))
    mf = m.astype(np.float32)
    gorge = (1 - sstep(w + 0.010, w + 0.018, d)) * mf                # interstice néon / lunette chromée
    halo = (1 - sstep(w + 0.04, w + 0.17, d)) ** 1.5 * mf
    Tl.C[:] = mix(Tl.C, c01((30, 76, 196))[None, :], halo * 0.4)
    Tl.C[:] = mix(Tl.C, c01((3, 8, 34))[None, :], gorge * 0.95)
    Tl.H[:] = Tl.H - 0.006 * gorge


def motif_leviers(Tl):
    """v4 : leviers des loquets : nervure centrale embouties (bord clair à gauche, gorge sombre autour)"""
    for xs in (-XL, XL):
        m = ((Tl.N[:, 1] < -0.8) & (Tl.P[:, 1] < -Y - 0.17) & (np.abs(Tl.P[:, 0] - xs) < 0.2)
             & (Tl.P[:, 2] > 1.5) & (Tl.P[:, 2] < HC + 0.01)).astype(np.float32)
        if not m.any():
            continue
        dx = Tl.P[:, 0] - xs
        dz = np.maximum(np.abs(Tl.P[:, 2] - 1.845) - 0.075, 0)
        d = np.hypot(dx, dz)
        nerv = (1 - sstep(0.036, 0.042, d)) * m
        gorge = (1 - sstep(0.048, 0.054, d)) * sstep(0.040, 0.046, d) * m
        clair = nerv * (1 - sstep(-0.03, 0.01, dx))                 # côté gauche de la nervure : lumière
        Tl.C[:] = mix(Tl.C, c01((34, 78, 196))[None, :], nerv * 0.8)
        Tl.C[:] = mix(Tl.C, c01((120, 170, 255))[None, :], clair * 0.5)
        Tl.C[:] = mix(Tl.C, c01((3, 8, 34))[None, :], gorge * 0.85)
        Tl.H[:] = Tl.H + 0.006 * nerv - 0.006 * gorge


def motif_jonc_ombre(Tl):
    """v4 : petite ombre de contact sous le jonc de laiton du bandeau (le jonc est en géométrie)"""
    z = Tl.P[:, 2]
    m = ((np.abs(Tl.N[:, 2]) < 0.3) & (z > HL) & (z < HL + 0.24)).astype(np.float32)
    z0 = HL + Z_JONC[0]
    ombre = (1 - sstep(0.0, 0.035, z0 - z)) * (z < z0 + 0.002) * m
    Tl.C[:] = mix(Tl.C, c01((3, 8, 34))[None, :], ombre * 0.45)


def motif_email(Tl):
    """v4 : émail de la boucle de ceinturon : bleu nuit profond -> bleu vif (en haut), filet de laiton à l'intérieur
    de la lunette, petite étoile d'éclat"""
    a, b, l = BOUCLE
    px, pz = Tl.P[:, 0], Tl.P[:, 2] - Z_EMBL
    A, B = a - l, b - l
    q = np.maximum(np.hypot(px / A, pz / B), 1e-6)
    gq = np.maximum(np.hypot(px / (A * A), pz / (B * B)) / q, 1e-6)
    dist = (q - 1) / gq                                              # ~ distance au bord intérieur (négative dedans)
    Tl.C[:] = mix(Tl.C, c01((4, 12, 60))[None, :], sstep(-0.035, -0.004, dist) * 0.55)   # ombre sous la lunette
    fil = (1 - sstep(0.0075, 0.0115, np.abs(dist + 0.030)))
    Tl.C[:] = mix(Tl.C, c01((236, 172, 58))[None, :], fil)
    Tl.C[:] = mix(Tl.C, c01((255, 232, 150))[None, :], fil * sstep(-0.02, 0.08, pz) * 0.7)
    # reflet de vernis en biais sur l'émail (en haut à gauche), comme une boucle émaillée neuve
    w = pz - 0.9 * px
    gloss = (1 - sstep(0.012, 0.022, np.abs(w - 0.165))) * sstep(-0.24, -0.18, px) * (1 - sstep(-0.07, -0.03, px))
    Tl.C[:] = mix(Tl.C, c01((120, 176, 255))[None, :], gloss * (1 - sstep(-0.05, -0.04, dist)) * 0.75)
    ex, ez = px - 0.175, pz - 0.062
    etoile = np.clip(np.maximum(1 - np.abs(ex) / 0.005 - np.abs(ez) / 0.030, 1 - np.abs(ez) / 0.005 - np.abs(ex) / 0.030),
                     0, 1)
    Tl.C[:] = mix(Tl.C, c01((255, 255, 255))[None, :], np.clip(etoile * 2, 0, 1))
    Tl.H[:] = Tl.H + 0.003 * fil
    Tl.R[:] = np.where(fil > 0.5, 0.16, 0.10)


def motif_bague(Tl):
    """v4 : bague de laiton autour du barillet : laiton clair éclairé en haut à gauche, crantée (24 crans gravés sur
    le dessus, comme une lunette de montre)"""
    px, pz = Tl.P[:, 0], Tl.P[:, 2] - ZS
    r = np.hypot(px, pz)
    m = ((Tl.P[:, 1] < -Y - 0.17 + 0.03) & (Tl.P[:, 1] > -Y - 0.17 - 0.07) & (r > R_BAGUE[0] - 0.012)
         & (r < R_BAGUE[1] + 0.012)).astype(np.float32)
    if not m.any():
        return
    ang = np.arctan2(pz, px)
    lum = sstep(-1.0, 1.0, np.cos(ang - math.radians(135)))
    frais = mix(c01((178, 104, 18))[None, :], c01((255, 220, 118))[None, :], lum[:, None])
    Tl.C[:] = mix(Tl.C, frais, m * 0.55)
    dessus = m * sstep(0.6, 0.85, -Tl.N[:, 1])
    f = (ang / (2 * math.pi) * 24) % 1.0
    cran = (1 - sstep(0.06, 0.12, np.abs(f - 0.5))) * dessus
    Tl.C[:] = mix(Tl.C, c01((120, 62, 10))[None, :], cran * 0.75)
    Tl.H[:] = Tl.H - 0.004 * cran


def motif_dessous_couvercle(Tl):
    """dessous du couvercle (vu en grand à l'ouverture) : cadre gravé + emblème barillet chromé chargé de laiton,
    auréole bleu clair"""
    m = ((Tl.N[:, 2] < -0.9) & (Tl.P[:, 2] > HL - 0.05) & (Tl.P[:, 2] < HL + 0.05)).astype(np.float32)
    x, y = np.abs(Tl.P[:, 0]), np.abs(Tl.P[:, 1])
    d = np.maximum(np.maximum(x - X, y - Y), (x + y - (X + Y - C)) / math.sqrt(2))
    cadre = (1 - sstep(0.012, 0.022, np.abs(d + 0.20))) * m
    cadre2 = (1 - sstep(0.008, 0.016, np.abs(d + 0.25))) * m
    px, py = Tl.P[:, 0], Tl.P[:, 1]
    r = np.hypot(px, py)
    aureole = np.clip(1 - np.abs(r - 0.70) / 0.12, 0, 1) ** 2
    disque = (1 - sstep(0.60, 0.615, r))
    bord_disque = (1 - sstep(0.012, 0.02, np.abs(r - 0.585)))
    trou = np.zeros_like(r)
    culot = np.zeros_like(r)
    amorce = np.zeros_like(r)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        dd = np.hypot(px - 0.36 * math.cos(a), py - 0.36 * math.sin(a))
        trou = np.maximum(trou, 1 - sstep(0.125, 0.135, dd))
        culot = np.maximum(culot, 1 - sstep(0.098, 0.106, dd))
        amorce = np.maximum(amorce, 1 - sstep(0.030, 0.037, dd))
    axe = 1 - sstep(0.085, 0.10, r)
    emb = disque * m
    # v4 : soleil de 12 rayons bleu clair derrière l'emblème (l'effet « récompense » quand le couvercle s'ouvre)
    ang = np.arctan2(py, px)
    rayons = sstep(0.15, 0.55, np.cos(12 * ang)) * sstep(0.60, 0.72, r) * (1 - sstep(0.95, 1.55, r)) * (d < -0.27)
    Tl.C[:] = mix(Tl.C, c01((64, 138, 255))[None, :], rayons * m * 0.32)
    # chrome du disque : dégradé doux (clair vers l'avant du couvercle = en haut une fois ouvert) + deux reflets
    # francs en biais, comme les dessus chromés de la caisse
    u = -py / 0.6
    chrome = mix(c01((150, 172, 222))[None, :], c01((240, 246, 255))[None, :], sstep(-0.9, 0.7, u)[:, None])
    w = (px * 0.8 + py * 0.6) / 0.6
    reflet = (1 - sstep(0.05, 0.09, np.abs(w + 0.35))) + (1 - sstep(0.015, 0.035, np.abs(w + 0.05))) * 0.8
    chrome = mix(chrome, c01((255, 255, 255))[None, :], np.clip(reflet, 0, 1)[:, None] * 0.9)
    Tl.C[:] = mix(Tl.C, c01((90, 160, 255))[None, :], aureole * m * 0.55)
    Tl.C[:] = mix(Tl.C, chrome, emb * 0.95)
    Tl.C[:] = mix(Tl.C, c01((255, 255, 255))[None, :], bord_disque * m * 0.8)
    Tl.C[:] = mix(Tl.C, c01((12, 26, 84))[None, :], np.maximum(trou * disque, axe) * m * 0.95)
    laiton = mix(c01((226, 150, 44))[None, :], c01((255, 226, 128))[None, :], sstep(-0.6, 0.6, -py)[:, None])
    Tl.C[:] = mix(Tl.C, laiton, culot * disque * m)
    Tl.C[:] = mix(Tl.C, c01((226, 234, 250))[None, :], amorce * disque * m)
    Tl.C[:] = mix(Tl.C, c01((8, 20, 70))[None, :], np.maximum(cadre, cadre2 * 0.6) * 0.9)
    Tl.H[:] = Tl.H + 0.01 * emb - 0.012 * cadre - 0.006 * trou * m + 0.004 * culot * m


def motif_ceinture(Tl):
    """deux filets gravés le long de la ceinture chromée (corps seulement)"""
    m = ((np.abs(Tl.N[:, 2]) < 0.5) & (Tl.P[:, 2] > CEINT[0] - 0.05) & (Tl.P[:, 2] < CEINT[1] + 0.05)).astype(np.float32)
    z = Tl.P[:, 2]
    ligne = np.zeros_like(z)
    for zz in (CEINT[0] + 0.07, CEINT[1] - 0.07):
        ligne = np.maximum(ligne, 1 - sstep(0.006, 0.012, np.abs(z - zz)))
    ligne *= m
    Tl.C[:] = mix(Tl.C, c01((70, 88, 140))[None, :], ligne * 0.8)
    Tl.H[:] = Tl.H - 0.008 * ligne


def motif_chrome_vertical(Tl):
    """grands pans chromés verticaux (ceinture, coiffes, embases) : reflet de ciel en haut, ligne d'horizon sombre
    au milieu (le chrome des dessins animés), retour clair en bas"""
    serrure = (np.abs(Tl.P[:, 0]) < 0.62) & (Tl.P[:, 1] < -Y - 0.005) & (Tl.P[:, 2] > 1.6) & (Tl.P[:, 2] < 2.75)
    a, b, _ = BOUCLE
    boucle = (np.abs(Tl.P[:, 0]) < a + 0.03) & (Tl.P[:, 1] < -Y + 0.01) & (np.abs(Tl.P[:, 2] - Z_EMBL) < b + 0.03)
    m = ((np.abs(Tl.NL[:, 2]) < 0.35) & ~serrure & ~boucle).astype(np.float32)
    z = Tl.P[:, 2]
    # hauteur relative dans la bande de chaque élément chromé
    bandes = [(CEINT[0], CEINT[1]), (0.0, HS + 0.16), (HT - 0.36, Z_CABOCHON), (1.46, 1.98), (HL, HL + 0.36)]
    u = np.full_like(z, -1.0)
    # lunettes des barrettes néon (sur les pans coupés des sangles) : leur propre bande
    diag = (np.abs(Tl.N[:, 0]) > 0.35) & (np.abs(Tl.N[:, 1]) > 0.35) & (z > 0.78) & (z < 1.70)
    for z0, z1 in bandes:
        dans = (z > z0 - 0.01) & (z < z1 + 0.01) & ~diag
        u = np.where(dans, np.clip((z - z0) / (z1 - z0), 0, 1), u)
    z0, z1 = SANGLE_NEON[0] - 0.04, SANGLE_NEON[1] + 0.04
    u = np.where(diag, np.clip((z - z0) / (z1 - z0), 0, 1), u)
    m = m * (u >= 0)
    # v4 « chrome bijou » : retour de sol bleuté en bas, horizon sombre NET (bord haut franc), ciel presque blanc
    # juste au-dessus qui s'adoucit vers le haut, petit filet clair au ras du bas
    # (l'horizon fait au moins 4 texels de haut : plus fin, la texture 1024 ne le rend pas et le chrome vire au
    # blanc « plastique », défaut de la v3)
    sol = mix(c01((140, 160, 212))[None, :], c01((92, 112, 172))[None, :], sstep(0.0, 0.30, u)[:, None])
    ciel = mix(c01((255, 255, 255))[None, :], c01((190, 208, 248))[None, :], sstep(0.52, 1.0, u)[:, None])
    col = np.where((u < 0.47)[:, None], sol, ciel)
    horizon = sstep(0.22, 0.38, u) * (1 - sstep(0.455, 0.47, u))
    col = mix(col, c01((30, 42, 98))[None, :], np.clip(horizon, 0, 1))
    pied = (1 - sstep(0.0, 0.05, np.abs(u - 0.07)))
    col = mix(col, c01((226, 236, 255))[None, :], pied * 0.5)
    Tl.C[:] = mix(Tl.C, col, m * 0.82)


def motif_panneaux(Tl):
    """plaques de blindage sur les pans bas (entre socle et ceinture) : plaque en relief (bord haut éclairé, bord
    bas dans l'ombre), filet sombre autour, plaque un peu plus claire"""
    z = Tl.P[:, 2]
    vert = np.abs(Tl.N[:, 2]) < 0.3
    face = vert & (np.abs(Tl.N[:, 1]) > 0.9)
    cote = vert & (np.abs(Tl.N[:, 0]) > 0.9)
    lim = np.where(face, X - C - 0.24 - 0.13, Y - C - 0.24 - 0.13)
    t = np.where(face, np.abs(Tl.P[:, 0]), np.abs(Tl.P[:, 1]))
    z0, z1 = HS + 0.13, CEINT[0] - 0.12
    d = np.maximum(np.maximum(t - lim, z0 - z), z - z1)          # < 0 dans la plaque
    m = ((face | cote) & (z > HS) & (z < CEINT[0])).astype(np.float32)
    filet = (1 - sstep(0.010, 0.020, np.abs(d))) * m
    plaque = (1 - sstep(-0.02, 0.0, d)) * m
    dt, db, ds = z1 - z, z - z0, lim - t
    mn = np.minimum(np.minimum(dt, db), ds)
    bord = plaque * (1 - sstep(0.026, 0.040, mn))
    haut_k = (dt <= mn + 1e-6).astype(np.float32)
    bas_k = (db <= mn + 1e-6).astype(np.float32)
    Tl.C[:] = mix(Tl.C, Tl.C * 1.12 + 0.025, plaque * 0.8)
    Tl.C[:] = mix(Tl.C, c01((140, 196, 255))[None, :], bord * haut_k * 0.55)
    Tl.C[:] = mix(Tl.C, c01((10, 34, 120))[None, :], bord * bas_k * 0.5)
    Tl.C[:] = mix(Tl.C, c01((6, 24, 96))[None, :], filet * 0.85)
    Tl.H[:] = Tl.H - 0.012 * filet + 0.006 * plaque


def motif_reflet(Tl):
    """reflets peints du vernis : bande claire franche en haut des grands pans bleus verticaux + filet clair fin"""
    m = (np.abs(Tl.N[:, 2]) < 0.3).astype(np.float32)
    z = Tl.P[:, 2]
    # bandes nettes (bord haut franc, bas un peu plus doux) : le vernis « bonbon » des dessins animés
    corps = sstep(HC - 0.41, HC - 0.385, z) * (1 - sstep(HC - 0.22, HC - 0.17, z)) * (z < HC + 0.01)
    fin = (1 - sstep(0.004, 0.012, np.abs(z - (HC - 0.47)))) * (z < HC)
    couv = sstep(HL + 0.34, HL + 0.365, z) * (1 - sstep(HL + 0.46, HL + 0.51, z)) * (z > HL)
    couv_doux = sstep(HL + 0.28, HL + 0.34, z) * (1 - sstep(HT - 0.24, HT - 0.15, z)) * (z > HL)
    bas = sstep(CEINT[1] + 0.02, CEINT[1] + 0.10, z) * (1 - sstep(CEINT[1] + 0.12, CEINT[1] + 0.30, z))
    r = np.clip(corps * 0.75 + fin * 0.5 + couv * 0.7 + couv_doux * 0.25 + bas * 0.18, 0, 1) * m
    Tl.C[:] = mix(Tl.C, c01((184, 224, 255))[None, :], r * 0.62)
    Tl.R[:] = Tl.R - 0.06 * r


def motif_dessus_bleu(Tl):
    """dessus bleu du couvercle autour de la trappe : reflet doux en éventail vers l'avant-gauche (vernis)"""
    m = ((Tl.N[:, 2] > 0.9) & (Tl.P[:, 2] > HT - 0.05)).astype(np.float32)
    px, py = Tl.P[:, 0], Tl.P[:, 1]
    g = sstep(0.4, -1.2, px * 0.55 + py * 0.85)
    Tl.C[:] = mix(Tl.C, c01((96, 172, 255))[None, :], g * m * 0.3)
    # v4 : reflet « fenêtre » du vernis : deux barres claires en biais près de l'avant-gauche (une large, une fine)
    u = px * 0.82 + py * 0.57
    large = sstep(-1.62, -1.58, u) * (1 - sstep(-1.38, -1.34, u))
    fine = sstep(-1.24, -1.22, u) * (1 - sstep(-1.16, -1.14, u))
    fondu = sstep(0.9, -0.6, py)                                     # plus fort vers l'avant
    Tl.C[:] = mix(Tl.C, c01((176, 222, 255))[None, :], np.clip(large * 0.62 + fine * 0.5, 0, 1) * fondu * m)
    Tl.R[:] = Tl.R - 0.05 * (large + fine) * m


def motif_interieur(Tl):
    """intérieur = écrin : velours bleu capitonné en losanges (coussins bombés, piqûres, petits boutons chromés),
    éclairé par le fond lumineux ; petit rail clair en haut"""
    z = Tl.P[:, 2]
    N = Tl.N
    u = Tl.P[:, 0] * (-N[:, 1]) + Tl.P[:, 1] * N[:, 0]           # coordonnée horizontale le long de chaque mur
    s = 0.50
    a, b = (u + z) / s, (u - z) / s
    da, db = np.abs(a - np.round(a)) * s, np.abs(b - np.round(b)) * s
    m = ((np.abs(N[:, 2]) < 0.3) & (z > Z_FOND + 0.03) & (z < HC - 0.20)).astype(np.float32)
    k = np.clip(np.minimum(da, db) / (s * 0.354), 0, 1)          # 0 sur la piqûre, 1 au centre du coussin
    piqure = (1 - sstep(0.008, 0.020, np.minimum(da, db))) * m
    bouton = (1 - sstep(0.018, 0.026, np.hypot(da, db))) * m
    Tl.C[:] = Tl.C * (1 + m * (0.34 * np.sqrt(k) - 0.20))[:, None]
    Tl.C[:] = mix(Tl.C, c01((14, 34, 110))[None, :], piqure * 0.55)
    Tl.C[:] = mix(Tl.C, c01((226, 236, 255))[None, :], bouton * 0.95)
    Tl.H[:] = Tl.H + m * 0.014 * np.sqrt(k) - 0.006 * piqure + 0.006 * bouton
    Tl.R[:] = np.where(m > 0.5, 0.75, Tl.R)                     # velours : mat
    rail = (1 - sstep(0.006, 0.014, np.abs(z - (HC - 0.12))))
    Tl.C[:] = mix(Tl.C, c01((150, 200, 255))[None, :], rail * 0.6)


def motif_chrome_dessus(Tl):
    """dessus plats des chromes : reflet peint en biais (deux traits clairs) sur fond gris bleuté"""
    m = (Tl.N[:, 2] > 0.95).astype(np.float32)
    w = (Tl.P[:, 0] * 0.8 - Tl.P[:, 1] * 0.6) / 0.55
    f = w - np.floor(w)
    trait = (1 - sstep(0.0, 0.05, np.abs(f - 0.30))) + (1 - sstep(0.0, 0.025, np.abs(f - 0.42))) * 0.7
    fond = sstep(0.0, 1.0, f)
    # v4 : fond plus soutenu (les dessus des coiffes ne virent plus au blanc « plastique ») : les traits ressortent
    Tl.C[:] = mix(Tl.C, c01((150, 170, 218))[None, :], fond * m * 0.6)
    Tl.C[:] = mix(Tl.C, c01((255, 255, 255))[None, :], np.clip(trait, 0, 1) * m * 0.9)


def motif_medaille(Tl):
    """plaque d'identité : émail bleu au centre (barillet stylisé), éclat, bord chromé"""
    m = (np.abs(Tl.N[:, 0]) > 0.9).astype(np.float32)
    py, pz = Tl.P[:, 1], Tl.P[:, 2] - 1.37
    r = np.hypot(py, pz)
    email = 1 - sstep(0.092, 0.100, r)
    cerne = (1 - sstep(0.008, 0.014, np.abs(r - 0.100)))
    trous = np.zeros_like(r)
    for k in range(6):
        a = math.radians(30 + 60 * k)
        trous = np.maximum(trous, 1 - sstep(0.017, 0.022, np.hypot(py - 0.055 * math.cos(a), pz - 0.055 * math.sin(a))))
    centre = 1 - sstep(0.012, 0.017, r)
    eclat = (1 - sstep(0.008, 0.016, np.hypot(py + 0.035, pz - 0.05))) * email
    trou_anneau = 1 - sstep(0.026, 0.032, np.hypot(py, Tl.P[:, 2] - 1.555))
    Tl.C[:] = mix(Tl.C, c01((12, 20, 60))[None, :], trou_anneau * m)
    bleu = mix(c01((20, 80, 230))[None, :], c01((90, 170, 255))[None, :], sstep(-0.1, 0.1, pz)[:, None])
    Tl.C[:] = mix(Tl.C, bleu, email * m)
    Tl.C[:] = mix(Tl.C, c01((230, 240, 255))[None, :], np.maximum(trous, centre) * email * m * 0.9)
    Tl.C[:] = mix(Tl.C, c01((14, 24, 70))[None, :], cerne * m * 0.9)
    Tl.C[:] = mix(Tl.C, c01((255, 255, 255))[None, :], eclat * m)
    Tl.H[:] = Tl.H - 0.006 * cerne * m - 0.004 * email * m
    Tl.R[:] = np.where(email * m > 0.5, 0.12, Tl.R)


CHROME = dict(base=(92, 112, 166), haut=(180, 198, 240), dessus=(178, 196, 238), ombre=(34, 46, 96),
              arete=(255, 255, 255), rugo=0.18, metal=0.25, haut_bord=0.45, chrome=((236, 243, 255), (56, 72, 128), 0.7),
              cle=0.14, spec=0.9)
SPECS = {
    "Bleu": dict(base=(8, 46, 186), haut=(42, 128, 255), dessus=(38, 122, 254), ombre=(4, 14, 88),
                 arete=(136, 200, 255), rugo=0.18, haut_bord=0.34, cle=0.18, spec=0.6,
                 chrome=((74, 156, 255), (10, 36, 146), 0.38),
                 motifs=[motif_reflet, motif_panneaux, motif_dessus_bleu]),
    "Marine": dict(base=(8, 28, 98), haut=(16, 52, 150), dessus=(22, 62, 168), ombre=(3, 8, 38),
                   arete=(92, 146, 246), rugo=0.55, haut_bord=0.45, cle=0.10,
                   motifs=[motif_trappe, motif_flancs_trappe, motif_gorges_neon, motif_jonc_ombre]),
    "Email": dict(base=(3, 10, 50), haut=(22, 70, 196), dessus=(22, 70, 196), ombre=(2, 6, 34),
                  arete=(110, 160, 255), rugo=0.10, haut_bord=0.0, arete_force=0.2, ao=0.45, cle=0.08, spec=0.9,
                  spec_seuil=(0.96, 0.995), grad=(Z_EMBL - 0.10, Z_EMBL + 0.12), motifs=[motif_email]),
    "Argent": dict(CHROME, motifs=[motif_chrome_vertical, motif_chrome_dessus, motif_ceinture, motif_sertis]),
    "Rivet": dict(CHROME, ao=0.4, spec=1.0, spec_seuil=(0.93, 0.985)),
    "Rebord": dict(base=(22, 50, 140), haut=(34, 68, 170), dessus=(38, 74, 178), ombre=(8, 16, 54),
                   arete=(110, 165, 245), rugo=0.45),
    "Interieur": dict(base=(60, 140, 255), haut=(20, 58, 178), ombre=(4, 16, 64), arete=(120, 170, 245), rugo=0.6,
                      grad=(Z_FOND, HC), ao=0.4, arete_force=0.3, haut_bord=0.0, motifs=[motif_interieur]),
    "Dessous": dict(base=(18, 48, 146), haut=(30, 72, 190), ombre=(6, 14, 50), arete=(80, 130, 220), rugo=0.6,
                    grad=(0.0, 3.0), ao=0.3, arete_force=0.3, haut_bord=0.0, motifs=[motif_dessous_couvercle]),
    "Barillet": dict(CHROME, grad=(ZS - 0.45, ZS + 0.45), motifs=[motif_chambres]),
    "Laiton": dict(base=(196, 116, 22), haut=(255, 204, 84), dessus=(255, 232, 150), ombre=(96, 46, 8),
                   arete=(255, 248, 214), rugo=0.18, metal=0.25, haut_bord=0.5,
                   chrome=((255, 238, 168), (150, 80, 14), 0.7), cle=0.18, spec=1.0, spec_seuil=(0.93, 0.985),
                   ao=0.45, motifs=[motif_culots, motif_bague]),
    "Medaille": dict(CHROME, grad=(1.15, 1.55), motifs=[motif_medaille]),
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


def peindre(D, tex_s):
    Z = np.rint(D["id"][..., 0] * 255).astype(np.int32)
    P = (D["pos"][..., :3] - 0.5) * ECH

    def unit(a):
        a = a * 2 - 1
        return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-6)
    N = unit(D["nor"][..., :3])
    NL = unit(D["nls"][..., :3])
    valide = Z > 0
    B = flou_continu(D["bord"][..., 0], P, valide, tex_s, 2)
    AO = flou_continu(np.clip(D["ao"][..., 0], 0, 1), P, valide, tex_s, 2)
    AOC = flou_continu(np.clip(D["aoc"][..., 0], 0, 1), P, valide, tex_s, 2)
    C = np.zeros((RES, RES, 3), np.float32)
    R = np.full((RES, RES), 0.5, np.float32)
    M = np.zeros((RES, RES), np.float32)
    H = np.zeros((RES, RES), np.float32)
    for zid in np.unique(Z[valide]):
        z = ZONES[int(zid) - 1]
        sp = dict(SPECS.get(z, dict(base=(255, 0, 255), haut=(255, 0, 255), ombre=(0, 0, 0), arete=(255, 255, 255))))
        motifs = sp.pop("motifs", [])
        msk = Z == zid
        Tl = Toile(P[msk], N[msk], NL[msk], B[msk], AO[msk], AOC[msk])
        f_peint(Tl, **sp)
        for mf in motifs:
            mf(Tl)
        C[msk], R[msk], M[msk], H[msk] = Tl.C, Tl.R, Tl.M, Tl.H
    Nrm = normale_depuis_hauteur(H, P, valide, tex_s)
    C, R, M, Nrm = [dilater(x, valide, 24) for x in (C, R[..., None], M[..., None], Nrm)]
    return np.clip(C, 0, 1), np.clip(R[..., 0], 0.04, 1), np.clip(M[..., 0], 0, 1), Nrm


def diag_zones(tex, Cc):
    """contrôle (option --diag) : couleur moyenne lue dans l'atlas au centre des faces, par pièce et par zone"""
    H, W = Cc.shape[:2]
    stats = {}
    for o in tex:
        uv = o.data.uv_layers.active.data
        for p in o.data.polygons:
            u = np.mean([uv[i].uv[0] for i in p.loop_indices])
            v = np.mean([uv[i].uv[1] for i in p.loop_indices])
            stats.setdefault((o.name, ZONES[p.material_index]), []).append(Cc[min(H - 1, int(v * H)), min(W - 1, int(u * W))])
    for k, l in sorted(stats.items()):
        print("   DIAG", k, len(l), (np.mean(l, axis=0) * 255).astype(int))


def sauver_png(chemin, rgb, srgb=True, alpha=None):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(os.path.basename(chemin), w, h, alpha=alpha is not None, float_buffer=False)
    img.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(rgb, 0, 1)
    if alpha is not None:
        px[..., 3] = np.clip(alpha, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = chemin
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def lire_png(chemin):
    """-> tableau (h, w, 4) float 0-1, ligne 0 = bas de l'image (convention Blender)"""
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)


def mat_cuit():
    m = bpy.data.materials.new(PRE + "V4_Caisse")
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def tex(suffixe, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(DOSSIER, "%s_%s.png" % (ID, suffixe)), check_existing=False)
        t.image.name = PRE + "V4_" + suffixe
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t
    nt.links.new(tex("Couleur", False).outputs[0], b.inputs["Base Color"])
    nt.links.new(tex("Metal", True).outputs[0], b.inputs["Metallic"])
    nt.links.new(tex("Rugosite", True).outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normale", True).outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def mat_neon(nom, couleur, force):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(couleur)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    b.inputs["Roughness"].default_value = 0.3
    return m


def un_seul_materiau(o, m):
    o.data.materials.clear()
    o.data.materials.append(m)
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))


# ------------------------------------------------------------------------------------------- charnière
def mat_ouverture(angle_deg):
    A, B = Vector((XH + 0.24, YAXE, ZAXE)), Vector((-XH - 0.24, YAXE, ZAXE))
    axe = (B - A).normalized()
    return Matrix.Translation(A) @ Matrix.Rotation(math.radians(angle_deg), 4, axe) @ Matrix.Translation(-A)


def mat_loquet(xs, angle_deg):
    P = Vector((xs, -Y - 0.115, Z_LOQ))
    return Matrix.Translation(P) @ Matrix.Rotation(math.radians(angle_deg), 4, "X") @ Matrix.Translation(-P)


def suit(nom):
    if nom == "Couvercle" or SUIT.get(nom) == "Couvercle":
        return "Couvercle"
    if nom == "Serrure" or SUIT.get(nom) == "Serrure":
        return "Serrure"
    return "Corps"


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


def angle_max_libre(objs):
    A = Vector((XH + 0.24, YAXE, ZAXE))
    axe = Vector((-1, 0, 0))

    def pres_axe(c):
        d = (c - A) - axe * (c - A).dot(axe)
        return d.length < 0.32
    fixes = [o for n, o in objs.items() if suit(n) == "Corps" and not n.startswith("Marqueur")]
    mobiles = [o for n, o in objs.items() if suit(n) == "Couvercle"]
    t_fixe = bvh(fixes, exclure=pres_axe)
    dernier = 0
    for ang in range(5, 181, 5):
        t_mob = bvh(mobiles, M=mat_ouverture(ang), exclure=pres_axe)
        if t_fixe.overlap(t_mob):
            break
        dernier = ang
    return dernier


def angle_max_loquet(objs, xs, nom):
    """angle max (degrés) du levier avant de toucher autre chose que son embase (le bas du levier passe derrière
    l'axe, dans l'embase : on ne teste que le corps hors embase et le couvercle fermé)"""
    def pres_embase(c):
        return abs(c.x - xs) < 0.27 and c.y > -Y - 0.09 and 1.44 < c.z < 2.0
    autres = [o for n, o in objs.items() if not n.startswith(("Marqueur", "Anim_Loquet", "Anim_Barillet", "Serrure"))]
    t_fixe = bvh(autres, exclure=pres_embase)
    dernier = 0
    for ang in range(5, 181, 5):
        t_mob = bvh([objs[nom]], M=mat_loquet(xs, ang))
        if t_fixe.overlap(t_mob):
            break
        dernier = ang
    return dernier


def collisions_repos(objs):
    """pièces qui se traversent au repos (contrôle)"""
    noms = [n for n in objs if not n.startswith("Marqueur")]
    arbres = {n: bvh([objs[n]]) for n in noms}
    r = []
    for i, a in enumerate(noms):
        for b in noms[i + 1:]:
            if arbres[a].overlap(arbres[b]):
                r.append((a, b))
    return r


def oscillation_libre(objs):
    """la plaque d'identité oscille autour de la barre : angle max (degrés) vers le mur avant de toucher le corps"""
    P = Vector((-X_POIG, 0.0, Z_POIG))
    corps = [objs["Corps"]]

    def pres_barre(c):
        return abs(c.x + X_POIG) < 0.10 and abs(c.z - Z_POIG) < 0.10
    t_fixe = bvh(corps, exclure=pres_barre)
    res = {}
    for signe in (1, -1):
        dernier = 0
        for ang in range(1, 31):
            M = Matrix.Translation(P) @ Matrix.Rotation(math.radians(signe * ang), 4, "Y") @ Matrix.Translation(-P)
            t_mob = bvh([objs["Anim_Medaillon"]], M=M, exclure=lambda c: (c - P).length < 0.14)
            if t_fixe.overlap(t_mob):
                break
            dernier = ang
        res[signe] = dernier
    # v4 : balancier (+-7°) combiné à la torsion autour de la verticale (+-6°) : les 4 extrêmes, sans contact ?
    contacts = 0
    for sb in (7, -7):
        for st in (6, -6):
            M = (Matrix.Translation(P) @ Matrix.Rotation(math.radians(sb), 4, "Y")
                 @ Matrix.Rotation(math.radians(st), 4, "Z") @ Matrix.Translation(-P))
            t_mob = bvh([objs["Anim_Medaillon"]], M=M, exclure=lambda c: (c - P).length < 0.14)
            contacts += bool(t_fixe.overlap(t_mob))
    res["torsion_contacts"] = contacts
    return res


# ---------------------------------------------------------------------------------------------- rendus
def boite(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))), pts)


def direction(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def camera(sc, coll, dirv, lens, remplir, res, objs, cible=None, decal=(0.0, 0.0)):
    from bpy_extras.object_utils import world_to_camera_view
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    cd = bpy.data.cameras.new("Studio_Cam")
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cam = bpy.data.objects.new("Studio_Cam", cd)
    coll.objects.link(cam)
    sc.camera = cam
    mn, mx, pts = boite(objs)
    c = Vector(cible) if cible is not None else (mn + mx) / 2
    d = Vector(dirv).normalized()
    dist = (mx - mn).length * lens / 30.0
    cd.clip_start, cd.clip_end = 0.05, 600
    for _ in range(10):
        cam.location = c + d * dist
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        pr = [world_to_camera_view(sc, cam, p) for p in pts]
        x0, x1 = min(p.x for p in pr), max(p.x for p in pr)
        y0, y1 = min(p.y for p in pr), max(p.y for p in pr)
        cx, cy = (x0 + x1) / 2 - 0.5 - decal[0], (y0 + y1) / 2 - 0.5 - decal[1]
        asp = res[1] / res[0]
        cd.shift_x += cx * (1.0 if res[0] >= res[1] else res[0] / res[1])
        cd.shift_y += cy * (asp if res[0] >= res[1] else 1.0)
        k = max((x1 - x0) / remplir[0], (y1 - y0) / remplir[1])
        dist *= 0.35 + 0.65 * k
    return cam


def lampe(coll, nom, pos, vise, energie, taille, couleur=(1, 1, 1), typ="AREA"):
    d = bpy.data.lights.new(nom, typ)
    d.energy = energie
    d.color = couleur
    if typ == "AREA":
        d.size = taille
        d.shape = "DISK"
    elif typ == "SUN":
        d.angle = math.radians(taille)
    else:
        d.shadow_soft_size = taille
    o = bpy.data.objects.new(nom, d)
    coll.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def monde(sc, haut, bas=None, force=1.0):
    w = sc.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    if bas is None:
        bg.inputs["Color"].default_value = lin(haut)
    else:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.8
        ramp.color_ramp.elements[0].color = lin(bas)
        ramp.color_ramp.elements[1].color = lin(haut)
        nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = force


def cyclo(coll, sol, mur, rugo=0.55, hauteur_degrade=(0.0, 7.0), damier=None, avec_mur=True):
    """fond studio : sol + mur courbe derrière (pas d'horizon visible) ; couleur sol -> mur selon la hauteur.
    damier = (clair, fonce, pas) : sol quadrillé (rendu « lobby »)."""
    bm = bmesh.new()
    if avec_mur:
        prof = [(-60.0, 0.0)]
        R, y0 = 9.0, 7.0
        for k in range(0, 13):
            a = math.radians(-90 + 90 * k / 12)
            prof.append((y0 + R * math.cos(a), R + R * math.sin(a)))
        prof.append((y0 + R, 60.0))
    else:
        prof = [(-300.0, 0.0), (300.0, 0.0)]
    rangs = []
    for x in ((-80.0, 80.0) if avec_mur else (-300.0, 300.0)):
        rangs.append([bm.verts.new((x, y, z)) for (y, z) in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rangs[0][i], rangs[1][i], rangs[1][i + 1], rangs[0][i + 1]))
    for f in bm.faces:
        f.smooth = True
    me = bpy.data.meshes.new("Studio_Cyclo")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new("Studio_Cyclo")
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value = rugo
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = hauteur_degrade
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = lin(sol)
    ramp.color_ramp.elements[1].color = lin(mur)
    nt.links.new(mr.outputs[0], ramp.inputs["Fac"])
    if damier:
        ck = nt.nodes.new("ShaderNodeTexChecker")
        ck.inputs["Color1"].default_value = lin(damier[0])
        ck.inputs["Color2"].default_value = lin(damier[1])
        ck.inputs["Scale"].default_value = 1.0
        mp = nt.nodes.new("ShaderNodeVectorMath")
        mp.operation = "SCALE"
        mp.inputs["Scale"].default_value = 1.0 / damier[2]
        nt.links.new(geo.outputs["Position"], mp.inputs[0])
        nt.links.new(mp.outputs[0], ck.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(mr.outputs[0], mx.inputs["Factor"])
        nt.links.new(ck.outputs["Color"], mx.inputs[6])
        mx.inputs[7].default_value = lin(mur)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    else:
        nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    me.materials.append(m)
    o = bpy.data.objects.new("Studio_Cyclo", me)
    coll.objects.link(o)
    return o


def nettoyer_studio(coll):
    for o in list(coll.objects):
        if o.name.startswith(("Studio_", "Lueur")):
            bpy.data.objects.remove(o, do_unlink=True)


def regler_rendu(sc, ech, transparent=False):
    dev = gpu(sc)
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


def rendre(sc, chemin):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    sc.render.filepath = chemin
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("   rendu %.1f s -> %s" % (time.time() - t0, chemin))


def neons(objs, couleur, force):
    for n, o in objs.items():
        if n.startswith("Neon_"):
            un_seul_materiau(o, mat_neon("Studio_Neon_" + n, couleur, force))


def poser_couvercle(objs, angle):
    M = mat_ouverture(angle)
    for n, o in objs.items():
        if suit(n) == "Couvercle":
            o.matrix_world = M


def poser_loquets(objs, angle):
    objs["Anim_Loquet_G"].matrix_world = mat_loquet(-XL, angle)
    objs["Anim_Loquet_D"].matrix_world = mat_loquet(XL, angle)


def eclairage_studio(coll, c, cle=2000, appoint=800, contour=2400, dessus=120, froid=(0.72, 0.84, 1.0)):
    """clé en haut à gauche (vue de la caméra 3/4 gauche), appoint doux à droite, contour froid à droite-arrière"""
    lampe(coll, "Studio_Cle", c + direction(-78, 52) * 11, c, cle, 5.5, (1.0, 0.97, 0.92))
    lampe(coll, "Studio_Appoint", c + direction(38, 14) * 12, c, appoint, 8.0, (0.94, 0.96, 1.0))
    lampe(coll, "Studio_Contour", c + direction(100, 18) * 10, c, contour, 3.0, froid)
    lampe(coll, "Studio_Dessus", c + Vector((0.0, 1.5, 9.0)), c, dessus, 8.0)


AZ, EL = -35.0, 22.0   # caméra commune aux 5 caisses (contrat)
FOND_CLAIR = dict(bas=(222, 234, 255), haut=(108, 172, 255), halo=(255, 255, 255), halo_force=0.5)
FOND_SOMBRE = dict(bas=(20, 24, 40), haut=(7, 9, 16), halo=(36, 62, 130), halo_force=0.55)


def sol_ombre(coll):
    """sol invisible qui ne garde que l'ombre (attrape-ombre) : le fond est composé ensuite en numpy"""
    bm = bm_boite(-80, 80, -80, 80, -0.01, 0.0)
    me = bpy.data.meshes.new("Studio_Sol")
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new("Studio_Sol", me)
    coll.objects.link(o)
    o.is_shadow_catcher = True
    return o


def composer(brut, cible, bas, haut, halo, halo_force=0.5, centre=(0.5, 0.52), rayon=0.42, masque=None,
             ombre=0.5, teinte=(0.45, 0.55, 0.85)):
    """rendu transparent (caisse + ombre) posé sur un fond dégradé + halo doux derrière la caisse ;
    masque = alpha de la caisse seule : l'ombre est séparée, adoucie et teintée"""
    A = lire_png(brut)
    h, w = A.shape[:2]
    yy = (np.arange(h, dtype=np.float32) + 0.5)[:, None] / h            # 0 = bas de l'image
    xx = (np.arange(w, dtype=np.float32) + 0.5)[None, :] / w
    t = sstep(0.0, 1.0, yy * 1.15 - 0.1)
    bg = c01(bas)[None, None, :] * (1 - t[..., None]) + c01(haut)[None, None, :] * t[..., None]
    bg = np.broadcast_to(bg, (h, w, 3)).copy()
    d = np.hypot((xx - centre[0]) * (w / h), yy - centre[1]) / rayon
    g = np.clip(1 - d, 0, 1) ** 1.6 * halo_force
    bg = bg * (1 - g[..., None]) + c01(halo)[None, None, :] * g[..., None]
    a = A[..., 3:4]
    if masque is None:
        out = A[..., :3] * a + bg * (1 - a)
    else:
        ac = np.clip(lire_png(masque)[..., 3:4], 0, 1)
        sh = np.clip((a - ac) / np.maximum(1 - ac, 1e-4), 0, 1) * ombre
        bg = bg * (1 - sh * (1 - np.array(teinte, np.float32)[None, None, :]))
        prem = A[..., :3] * a                                 # ce que la caisse apporte (prémultiplié)
        out = prem * (ac / np.maximum(a, 1e-4)) + bg * (1 - ac)
        os.remove(masque)
    sauver_png(cible, out, True)
    os.remove(brut)


def rendu_compose(sc, coll, chemin, fond, ombre=0.5):
    brut = chemin[:-4] + "_brut.png"
    rendre(sc, brut)
    # masque : la caisse seule (sans sol attrape-ombre), peu d'échantillons
    sol = coll.objects.get("Studio_Sol")
    ech, dn = sc.cycles.samples, sc.cycles.use_denoising
    sol.hide_render = True
    sc.cycles.samples, sc.cycles.use_denoising = 16, False
    msk = chemin[:-4] + "_masque.png"
    rendre(sc, msk)
    sol.hide_render = False
    sc.cycles.samples, sc.cycles.use_denoising = ech, dn
    composer(brut, chemin, fond["bas"], fond["haut"], fond["halo"], fond["halo_force"], masque=msk, ombre=ombre)


def studio(sc, coll, c, sombre=False, cle=2000, contour=2400):
    nettoyer_studio(coll)
    sol_ombre(coll)
    if sombre:
        monde(sc, (40, 52, 90), force=0.35)
    else:
        monde(sc, (150, 180, 236), force=0.3)
    eclairage_studio(coll, c, cle=cle, contour=contour)


def rendus(sc, coll, objs):
    visibles = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    mn, mx, _ = boite(visibles)
    c = (mn + mx) / 2
    ech = 32 if RAPIDE else 128
    R = os.path.join(DOSSIER, "rendus")
    os.makedirs(R, exist_ok=True)

    if "vitrine" in RENDUS:
        regler_rendu(sc, ech, transparent=True)
        studio(sc, coll, c)
        neons(objs, ACCENT, 1.8)
        camera(sc, coll, direction(AZ, EL), 50, (0.55, 0.74), (1920, 1080), visibles)
        rendu_compose(sc, coll, os.path.join(R, "vitrine.png"), FOND_CLAIR)

    if "sombre" in RENDUS:
        regler_rendu(sc, ech, transparent=True)
        studio(sc, coll, c, sombre=True, contour=3600)
        neons(objs, ACCENT, 1.8)
        camera(sc, coll, direction(AZ, EL), 50, (0.55, 0.74), (1920, 1080), visibles)
        rendu_compose(sc, coll, os.path.join(R, "vitrine_sombre.png"), FOND_SOMBRE, ombre=0.7)

    if "ouverte" in RENDUS:
        regler_rendu(sc, ech, transparent=True)
        studio(sc, coll, c, sombre=True, cle=1500, contour=3200)
        poser_couvercle(objs, 110)
        poser_loquets(objs, 80)
        for n in ("Serrure", "Anim_Barillet"):
            objs[n].hide_render = True
        neons(objs, RARETE_OUVERTE, 4.0)
        rc = tuple(lin(RARETE_OUVERTE)[:3])
        ci = Vector((0, 0, Z_FOND + 0.5))
        lampe(coll, "Lueur_Jaillit", ci + Vector((0, -0.3, 2.6)), ci + Vector((0, 0, 5)), 45, 1.6, rc, typ="POINT")
        vis2 = [o for n, o in objs.items() if not n.startswith("Marqueur") and n not in ("Serrure", "Anim_Barillet")]
        camera(sc, coll, direction(AZ + 5, 34), 50, (0.56, 0.80), (1920, 1080), vis2)
        fond = dict(FOND_SOMBRE, halo=(120, 80, 30), halo_force=0.5)
        rendu_compose(sc, coll, os.path.join(R, "ouverte.png"), fond, ombre=0.7)
        poser_couvercle(objs, 0)
        poser_loquets(objs, 0)
        for n in ("Serrure", "Anim_Barillet"):
            objs[n].hide_render = False

    if "gros_plan" in RENDUS:
        regler_rendu(sc, ech, transparent=True)
        studio(sc, coll, c)
        neons(objs, ACCENT, 1.8)
        cible = [objs["Serrure"], objs["Anim_Barillet"]]
        cam = camera(sc, coll, direction(-24, 14), 85, (0.34, 0.5), (1920, 1080), cible)
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = (cam.location - Vector((0, YB0, ZS))).length
        cam.data.dof.aperture_fstop = 4.0
        rendu_compose(sc, coll, os.path.join(R, "gros_plan.png"), FOND_CLAIR)

    if "lobby" in RENDUS:
        nettoyer_studio(coll)
        regler_rendu(sc, ech)
        monde(sc, (118, 182, 255), (226, 238, 255), force=1.0)
        cyclo(coll, (240, 244, 252), (188, 196, 246), rugo=0.7, hauteur_degrade=(0.0, 14.0),
              damier=((244, 247, 255), (206, 222, 248), 4.0), avec_mur=False)
        lampe(coll, "Studio_Soleil", c + direction(-55, 58) * 20, c, 4.2, 2.0, (1.0, 0.97, 0.9), typ="SUN")
        sc.view_settings.exposure = -0.35
        neons(objs, ACCENT, 1.8)
        camera(sc, coll, direction(AZ, 18), 35, (0.36, 0.5), (1920, 1080), visibles)
        rendre(sc, os.path.join(R, "lobby.png"))

    if "viewport" in RENDUS:     # contrôle : lumière plate façon ViewportFrame (ambiante + 1 directionnelle)
        nettoyer_studio(coll)
        regler_rendu(sc, 24)
        monde(sc, (150, 150, 150), force=0.9)
        cyclo(coll, (7, 9, 16), (7, 9, 16), rugo=1.0)
        lampe(coll, "Studio_Soleil", c + direction(-40, 50) * 20, c, 2.2, 1.0, typ="SUN")
        neons(objs, ACCENT, 1.8)
        sc.view_settings.exposure = 0.0
        camera(sc, coll, direction(AZ + 10, 26), 50, (0.5, 0.68), (960, 540), visibles)
        os.makedirs(BROUILLON, exist_ok=True)
        rendre(sc, os.path.join(BROUILLON, "outlaw_viewport.png"))

    if "icone" in RENDUS:
        nettoyer_studio(coll)
        regler_rendu(sc, 48 if RAPIDE else 192, transparent=True)
        monde(sc, (150, 176, 230), force=0.5)
        lampe(coll, "Studio_Cle", c + direction(-80, 55) * 11, c, 1900, 5.5, (1.0, 0.97, 0.92))
        lampe(coll, "Studio_Appoint", c + direction(20, 10) * 12, c, 700, 8.0)
        lampe(coll, "Studio_Contour", c + direction(100, 18) * 10, c, 3200, 3.0, (0.7, 0.83, 1.0))
        neons(objs, ACCENT, 1.8)
        camera(sc, coll, direction(AZ, EL), 35, (0.86, 0.85), (1024, 1024), visibles)
        brut = os.path.join(R, "_icone_brute.png")
        rendre(sc, brut)
        icone(brut, os.path.join(DOSSIER, "icone_%s.png" % ID))
        os.remove(brut)

    if "comparaison" in RENDUS and os.path.exists(V3_VITRINE):
        v4 = os.path.join(R, "vitrine.png")
        if os.path.exists(v4):
            a, b = lire_png(V3_VITRINE), lire_png(v4)

            def demi(x):
                h, w = x.shape[:2]
                return x[:h // 2 * 2, :w // 2 * 2, :3].reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
            a, b = demi(a), demi(b)
            sep = np.full((a.shape[0], 8, 3), 0.1, np.float32)
            sauver_png(os.path.join(R, "comparaison_v3_v4.png"), np.concatenate([a, sep, b], axis=1), True)
    nettoyer_studio(coll)


def distance_px(masque, rmax):
    """distance (px) au pixel True le plus proche (exacte jusqu'à rmax) - repris de icones.py"""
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


def icone(source, cible, contour=12.0):
    """rendu 1024 transparent -> contour ENCRE de 12 px (à 512) -> réduction 2x -> 512 x 512"""
    A = lire_png(source)
    rgb, a = A[..., :3], A[..., 3]
    Rr = contour * 2
    oa = np.clip(Rr + 0.5 - distance_px(a > 0.5, Rr + 1), 0, 1)
    enc = c01(ENCRE)[None, None, :]
    fa = a + oa * (1 - a)
    frgb = (rgb * a[..., None] + enc * (oa * (1 - a))[..., None]) / np.maximum(fa, 1e-6)[..., None]
    pm = (frgb * fa[..., None]).reshape(512, 2, 512, 2, 3).mean(axis=(1, 3))
    aa = fa.reshape(512, 2, 512, 2).mean(axis=(1, 3))
    out = pm / np.maximum(aa, 1e-6)[..., None]
    out[aa < 1e-4] = 0
    sauver_png(cible, out, True, aa)


# ------------------------------------------------------------------------------------------- export + fiche
def exporter_fbx(sc, objs, chemin):
    vl = bpy.context.view_layer
    for o in sc.objects:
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


def verifier_fbx(chemin, objs):
    """réimporte le FBX et compare tailles + triangles"""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=chemin)
    neufs = [o for o in bpy.data.objects if o not in avant]
    r = {}
    for o in neufs:
        if o.type != "MESH":
            continue
        mn, mx, _ = boite([o])
        r[o.name] = (round(mx.x - mn.x, 3), round(mx.y - mn.y, 3), round(mx.z - mn.z, 3),
                     sum(len(p.vertices) - 2 for p in o.data.polygons))
    for o in neufs:
        bpy.data.objects.remove(o, do_unlink=True)
    return r


def vers_roblox(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


ANIMATIONS = [
    # ordre voulu : l'entrée « attente » du barillet AVANT son entrée « secousses » (Ouverture.lua applique les
    # entrées dans l'ordre : la dernière gagne pendant l'ouverture)
    # v4 : le barillet avance CRAN PAR CRAN (60° toutes les 2 s, vrai temps d'arrêt entre deux crans) : la rotation
    # continue de la v3 (30°/s) + 2 oscillations sur le même axe qui s'y AJOUTENT (Monde.lua et Ouverture.lua
    # composent les entrées « attente » d'une même pièce). Angle(t) = 30 t - 12,732 sin(pi t) + 1,592 sin(2 pi t) :
    # vitesse(t) = 30 - 40 cos(pi t) + 10 cos(2 pi t) -> nulle et « plate » à t = 0, 2, 4... (le cran se pose), 80°/s
    # au milieu (le barillet claque vers le cran suivant). Aucun nouveau type : rien à changer dans le code.
    {"piece": "Anim_Barillet", "pivot": "Marqueur_Pivot_Barillet", "axe_roblox": [0, 0, 1], "type": "rotation",
     "angle": 360, "duree": 12, "vitesse": 30, "moment": "attente", "va_et_vient": False, "suit": "Serrure",
     "note": "base des crans : 30°/s (60° par période de 2 s). Les 2 entrées suivantes (oscillations) font les crans. "
             "Symétrique tous les 60° : aucun saut visible."},
    {"piece": "Anim_Barillet", "pivot": "Marqueur_Pivot_Barillet", "axe_roblox": [0, 0, 1], "type": "oscillation",
     "angle": -12.732, "duree": 2, "phase": 0, "moment": "attente", "va_et_vient": True, "suit": "Serrure",
     "note": "crans (1/2) : -40/pi degrés, période 2 s, phase 0 (calée sur la rotation)."},
    {"piece": "Anim_Barillet", "pivot": "Marqueur_Pivot_Barillet", "axe_roblox": [0, 0, 1], "type": "oscillation",
     "angle": 1.592, "duree": 1, "phase": 0, "moment": "attente", "va_et_vient": True, "suit": "Serrure",
     "note": "crans (2/2) : 5/pi degrés, période 1 s, phase 0 (rend l'arrêt sur le cran bien net)."},
    {"piece": "Anim_Medaillon", "pivot": "Marqueur_Pivot_Medaillon", "axe_roblox": [0, 0, 1], "type": "oscillation",
     "angle": 7, "duree": 2.8, "moment": "attente", "va_et_vient": True,
     "note": "plaque d'identité pendue à la poignée gauche : balancier doux de +-7° autour de la barre (période "
             "2,8 s, sinus). Vers le mur, elle touche à partir de ~12° : ne pas dépasser 9°. Pendant les secousses, "
             "elle peut suivre le roulis de la caisse en retard (+-14° qui s'amortit)."},
    {"piece": "Anim_Medaillon", "pivot": "Marqueur_Pivot_Medaillon", "axe_roblox": [0, 1, 0], "type": "oscillation",
     "angle": 6, "duree": 4.3, "phase": 0, "moment": "attente", "va_et_vient": True,
     "note": "v4 : en plus, la plaque tourne doucement sur elle-même (+-6° autour de la verticale, 4,3 s : pas "
             "calé sur le balancier, le mouvement ne se répète jamais tout à fait). Vérifié sans contact avec le "
             "balancier à +-7°."},
    {"piece": "Anim_Barillet", "pivot": "Marqueur_Pivot_Barillet", "axe_roblox": [0, 0, 1], "type": "rotation",
     "angle": 720, "duree": 1.3, "moment": "secousses", "va_et_vient": False, "suit": "Serrure",
     "note": "pendant les secousses, le barillet tourne vite (6 crans de 60° avec un clic chacun, ou 720° en "
             "douceur), puis saute avec la Serrure."},
    {"piece": "Anim_Loquet_G", "pivot": "Marqueur_Pivot_Loquet_G", "axe_roblox": [1, 0, 0], "type": "rotation",
     "angle": 80, "duree": 0.14, "moment": "secousses", "va_et_vient": False,
     "note": "le levier du loquet gauche se rabat vers l'avant (le haut du levier part vers le joueur et descend). "
             "Idéal : il CLAQUE d'un coup (0,14 s, petit rebond) à la 2e secousse, avec un « clac » métallique."},
    {"piece": "Anim_Loquet_D", "pivot": "Marqueur_Pivot_Loquet_D", "axe_roblox": [1, 0, 0], "type": "rotation",
     "angle": 80, "duree": 0.14, "moment": "secousses", "va_et_vient": False,
     "note": "pareil pour le loquet droit, à la 3e secousse : les deux loquets sautés, le couvercle peut partir."},
]

EFFETS = {
    "couleur_signature": [70, 140, 255],
    "couleur_secondaire": [255, 196, 70],
    "eclats": ["Marqueur_Eclat_1_C", "Marqueur_Eclat_2_C", "Marqueur_Eclat_3_C", "Marqueur_Eclat_4",
               "Marqueur_Eclat_5", "Marqueur_Eclat_6", "Marqueur_Eclat_7"],
    "lueur": "Marqueur_Lueur",
    "jaillissement": "Marqueur_Jaillissement",
    "ambiance": "En attente : de petites étincelles bleu électrique qui crépitent de temps en temps sur les chromes "
                "et les cabochons, une lueur bleue douce devant la caisse, et les néons qui « respirent » lentement. "
                "À l'ouverture : un éclair bleu-blanc qui jaillit du fond, une gerbe d'étincelles, et 6 douilles en "
                "laiton (couleur secondaire) qui sautent de la caisse en tournoyant, avec des petits « tink » ; puis "
                "la couleur de la rareté prend tout. La bague de laiton de la serrure et la boucle de ceinturon de la "
                "face accrochent la lumière (éclats 6 et 7).",
}


def ecrire_fiche(objs, angle_libre, tex_s, collisions, fbx_ok, angle_loquets, osc):
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite(list(pieces.values()))
    tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in pieces.items()}
    mk = {n: list(sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
          for n, o in objs.items() if n.startswith("Marqueur")}
    A, B = Vector(mk["Marqueur_Charniere_A"]), Vector(mk["Marqueur_Charniere_B"])
    fiche = {
        "id": ID, "nom_jeu": NOM_JEU, "version": "v4 (LOBBY v4, 2026-12-12) : même modèle que la v3 (mêmes pièces, même charnière, même gabarit)",
        "unites": "1 unité Blender = 1 stud. Roblox (x, y, z) = Blender (x, z, -y) : l'avant de la caisse regarde +Z "
                  "dans Roblox (-Y dans Blender). Contrôle d'échelle : distance Charniere_A-Charniere_B ci-dessous.",
        "taille_studs": {"x_largeur": round(mx.x - mn.x, 3), "y_hauteur": round(mx.z - mn.z, 3),
                         "z_profondeur": round(mx.y - mn.y, 3)},
        "pieces": {},
        "marqueurs_blender": {n: [round(x, 4) for x in p] for n, p in mk.items()},
        "marqueurs_roblox": {n: vers_roblox(p) for n, p in mk.items()},
        "charniere": {
            "axe": "Marqueur_Charniere_A -> Marqueur_Charniere_B",
            "axe_roblox": vers_roblox(list((B - A).normalized())),
            "distance_A_B_studs": round((B - A).length, 3),
            "ouverture": "rotation POSITIVE (main droite) autour de l'axe A -> B, pivot = Marqueur_Charniere_A : le bord "
                         "avant du couvercle monte puis part vers l'arrière. Roblox : pivot = CFrame.new(A.Position) ; "
                         "couvercle.CFrame = pivot * CFrame.fromAxisAngle((B.Position - A.Position).Unit, "
                         "math.rad(angle)) * pivot:Inverse() * couvercleFerme",
            "angle_rendu_ouverte_deg": 110,
            "angle_max_sans_collision_deg": angle_libre,
            "pieces_qui_tournent": [n for n in pieces if suit(n) == "Couvercle"],
        },
        "serrure": "plaque hexagonale chromée à cheval sur la fente (+ 2 pênes) et sa bague de laiton crantée (v4) ; le "
                   "barillet chargé Anim_Barillet est posé dessus et part AVEC elle quand elle saute (« suit » : "
                   "« Serrure » dans animations)",
        "loquets": "Anim_Loquet_G / Anim_Loquet_D : levier + axe + tirette ; ils restent avec le Corps. Rabattus de "
                   "%d° au plus sans rien toucher (hors leur embase)." % angle_loquets,
        "animations": ANIMATIONS,
        "effets": EFFETS,
        "textures": {"Couleur": "%s_Couleur.png" % ID, "Normale": "%s_Normale.png" % ID,
                     "Rugosite": "%s_Rugosite.png" % ID, "Metal": "%s_Metal.png" % ID, "sur": TEXTUREES,
                     "note": "un seul atlas 1024 pour les 7 pièces texturées (SurfaceAppearance identique) ; normale "
                             "tangente OpenGL (Y+) ; métal <= 0,25 (lisible dans un ViewportFrame) ; les Neon_* n'ont "
                             "pas de texture",
                     "studs_par_pixel": round(tex_s, 4)},
        "accent_vitrine": list(ACCENT),
        "triangles_total": sum(tri.values()),
        "controles": {"collisions_au_repos": [list(x) for x in collisions], "fbx_reimporte": fbx_ok,
                      "loquet_angle_max_deg": angle_loquets,
                      "medaillon_oscillation_libre_deg": {"vers_dehors": osc.get(1), "vers_le_mur": osc.get(-1)},
                      "medaillon_balancier_7_torsion_6_contacts": osc.get("torsion_contacts")},
    }
    for n, o in pieces.items():
        e = {"triangles": tri[n]}
        if n == "Corps":
            e["role"] = "fixe (tout ce qui ne bouge pas)"
        elif n == "Couvercle":
            e["role"] = "s'ouvre autour de la charnière"
        elif n == "Serrure":
            e["role"] = "saute à l'ouverture"
        elif n.startswith("Anim_"):
            e["role"] = "pièce animée (voir animations)"
            e["suit"] = SUIT[n]
        else:
            e["role"] = "Neon : le jeu choisit la couleur (rareté)"
            e["suit"] = SUIT.get(n, "Corps")
        pmn, pmx, _ = boite([o])
        e["centre_blender"] = [round(x, 3) for x in (pmn + pmx) / 2]
        fiche["pieces"][n] = e
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    return fiche


def sauver_blend_direct(objs, chemin):
    """fichier .blend (hors dépôt) avec les pièces texturées, pour l'étape directe « texture » : noms préfixés"""
    for n, o in objs.items():
        o.name = PRE + "V4_" + n
        o.data.name = PRE + "V4_" + n
        for s in o.material_slots:
            if s.material and not s.material.name.startswith(PRE):
                s.material.name = PRE + "V4_" + s.material.name
    bpy.ops.wm.save_as_mainfile(filepath=chemin, copy=True, compress=True)
    for n, o in objs.items():
        o.name = n
        o.data.name = n
    print("   .blend pour le direct :", chemin)


def principal():
    t0 = time.time()
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.name = SCENE
    if sc.world is None:
        sc.world = bpy.data.worlds.new(PRE + "Monde")
    sc, coll = construire(SCENE)
    objs = {}
    for o in list(coll.objects):
        n = o.name[len(PRE):]
        o.name = n
        o.data.name = n
        objs[n] = o
    tex = [objs[n] for n in TEXTUREES]
    uv_atlas(tex)
    s = taille_texel(tex)
    print("   texel : %.4f stud/px (%.0f px/stud)" % (s, 1 / s))
    textures_la = all(os.path.exists(os.path.join(DOSSIER, "%s_%s.png" % (ID, k)))
                      for k in ("Couleur", "Normale", "Rugosite", "Metal"))
    if not (SANS_CUISSON and textures_la):
        groupes = [[o for n, o in objs.items() if suit(n) == "Couvercle"],
                   [o for n, o in objs.items() if suit(n) == "Serrure"]]
        D = cuire_donnees(sc, tex, groupes)
        Cc, Rr, Mm, Nn = peindre(D, s)
        if "--diag" in ARGS:
            diag_zones(tex, Cc)
            Zid = np.rint(D["id"][..., 0] * 255).astype(np.int32)
            for o in tex:
                uv = o.data.uv_layers.active.data
                mauvais = {}
                for p in o.data.polygons:
                    u = np.mean([uv[i].uv[0] for i in p.loop_indices])
                    v = np.mean([uv[i].uv[1] for i in p.loop_indices])
                    lu = Zid[min(RES - 1, int(v * RES)), min(RES - 1, int(u * RES))] - 1
                    if lu != p.material_index:
                        cle = (ZONES[p.material_index], ZONES[lu] if lu >= 0 else "vide")
                        mauvais[cle] = mauvais.get(cle, 0) + 1
                print("   DIAG id", o.name, mauvais)
        sauver_png(os.path.join(DOSSIER, ID + "_Couleur.png"), Cc, True)
        sauver_png(os.path.join(DOSSIER, ID + "_Rugosite.png"), np.repeat(Rr[..., None], 3, -1), False)
        sauver_png(os.path.join(DOSSIER, ID + "_Metal.png"), np.repeat(Mm[..., None], 3, -1), False)
        sauver_png(os.path.join(DOSSIER, ID + "_Normale.png"), Nn, False)
    mc = mat_cuit()
    for n, o in objs.items():
        if n in TEXTUREES:
            un_seul_materiau(o, mc)
        elif n.startswith("Neon_"):
            un_seul_materiau(o, mat_neon(PRE + "V4_Neon", ACCENT, 4.0))
        else:
            un_seul_materiau(o, mat_neon(PRE + "V4_Marqueur", (40, 40, 40), 0.0))
    angle = angle_max_libre(objs)
    col = collisions_repos(objs)
    al = min(angle_max_loquet(objs, -XL, "Anim_Loquet_G"), angle_max_loquet(objs, XL, "Anim_Loquet_D"))
    osc = oscillation_libre(objs)
    print("   ouverture libre jusqu'à %d° ; loquets libres jusqu'à %d° ; plaque : %s ; pièces qui se touchent au "
          "repos : %s" % (angle, al, osc, col))
    if not RAPIDE:
        chemin = os.path.join(DOSSIER, "Caisse_%s.fbx" % ID)
        exporter_fbx(sc, objs, chemin)
        rf = verifier_fbx(chemin, objs)
        print("   réimport FBX :", rf)
        f = ecrire_fiche(objs, angle, s, col, rf, al, osc)
        print("   fiche : %s, %d triangles" % (json.dumps(f["taille_studs"]), f["triangles_total"]))
    if not SANS_RENDUS:
        rendus(sc, coll, objs)
    if BLEND_SORTIE:
        nettoyer_studio(coll)
        sauver_blend_direct(objs, BLEND_SORTIE)
    print("   %s fini en %.0f s" % (ID, time.time() - t0))


if __name__ == "direct":
    _et = globals().get("ETAPES")
    if _et == ["texture"]:
        poser_version_texturee(globals()["BLEND_TEXTURE"])
    else:
        construire(SCENE, _et)
elif __name__ == "__main__":
    if COMPTE:
        construire(SCENE)
        for k, v in sorted(COMPTES.items(), key=lambda kv: -kv[1]):
            print("   COMPTE %5d  %s" % (v, k))
    else:
        principal()
