# -*- coding: utf-8 -*-
"""
SixShot Revolvers -- LOBBY v4 : la caisse BOUNTY (BOUNTY CRATE, 4 000 pièces), même modèle que la v3, encore plus belle.
2026-12-12 (nuit). Contrat : docs/lobby_v4/CONTRAT_CAISSES_V4.md (+ docs/lobby_v3/CONTRAT_CAISSES_V3.md) ;
règles Blender : docs/lobby_v2/REGLES_BLENDER.md. Copie de caisse_Bounty_v3.py qui évolue.

Ce que la v4 ajoute (même silhouette, même gabarit, mêmes pièces, même charnière, mêmes marqueurs) :
  - courbes du dôme, des arches et des sangles rééchantillonnées « à angle égal » : plus de cassures sur les épaules ;
    rivets, perles, boules et pieds plus ronds (les fonds cachés des rivets sont retirés pour payer) ;
  - or « bijou » propre (même famille que la Vault) : or franc sur les faces droites, ciel clair dessus, point d'éclat
    presque blanc, ligne d'horizon ambrée, reflet chaud dessous ; cuisson AO / arêtes bien plus propre (plus de taches) ;
  - grosse gemme du dôme : couronne taillée PEINTE (facettes violettes nettes, éclats blancs : elles se voient en jeu,
    le Neon les effaçait) + cœur en étoile à 8 branches en Neon (Neon_Gemme_C : table + étoiles de la taille) ;
  - étoile de shérif des flancs refaite nette (2 tons par branche, double anneau gravé) et 1,7 x plus de place dans
    l'atlas ; moyeu de la serrure bombé avec un anneau de perles gravées ; pieds tournés « en brioche » ;
  - vie : l'étoile-serrure se balance doucement en attente (Anim_Etoile, en plus de son tour aux secousses), rosaces
    plus lentes ; ambiance « pièces d'or » (une prime se paie en pièces d'or).
--- (texte de la v3 ci-dessous) ---
SixShot Revolvers -- LOBBY v3 : la caisse BOUNTY (BOUNTY CRATE, 4 000 pièces), même base que la v2, plus belle.
2026-12-12. Contrat : docs/lobby_v3/CONTRAT_CAISSES_V3.md (+ docs/lobby_v2/CONTRAT_CAISSES_V2.md §3-4) ;
règles Blender : docs/lobby_v2/REGLES_BLENDER.md.

Coffre de prime : laque violette en larges planches bombées, ferrures d'or épaisses et arrondies, couvercle bombé,
grosse gemme sertie dans une coupelle d'or sur le devant du dôme (Neon_Gemme_C), étoile de shérif en or à boules
qui verrouille la jointure, liseré lumineux entre corps et couvercle (Neon_Fente), fond lumineux (Neon_Interieur),
velours capitonné dedans et sous le couvercle.
Ce que la v3 ajoute (même silhouette, mêmes pièces) :
  - laque plus profonde (dégradé indigo -> violet -> orchidée, reflets de vernis peints sur chaque planche),
    or « bijou » (rampe franche, reflets et éclats peints, filets gravés sur les ferrures), velours plus riche ;
  - gemme du dôme taillée en brillant, sertie de 8 griffes et d'un rang de perles d'or ;
  - rosaces d'or rayonnantes autour des gemmes des flancs : elles TOURNENT doucement en attente (Anim_Rosettes_C) ;
  - liserés lumineux incrustés sur les deux arches d'or du couvercle (Neon_Arches_C) ;
  - deux cabochons lumineux sur les cornières avant (Neon_Cabochons) ;
  - étoile de shérif sur la jointure : elle tourne comme un cadran pendant les secousses (Anim_Etoile, suit la
    Serrure), puis s'envole avec elle ; la Serrure = le moyeu au trou de serrure ;
  - étoiles d'or incrustées (peintes) sur les flancs et le dos du coffre ;
  - marqueurs d'effets : Marqueur_Eclat_*, Marqueur_Lueur, Marqueur_Jaillissement.

DIRECT (Blender du user ; scène CV4_Bounty seulement ; tout est préfixé CV4_Bounty_ ; la scène affichée ne change pas) :
    p = r"C:\\Users\\User\\Documents\\SixShots\\blender\\lobby\\caisses_v4\\Bounty\\caisse_Bounty_v4.py"
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "direct", "ETAPE": 7})
  ETAPE 1..7 : construit la caisse jusqu'à l'étape (matériaux d'aperçu, pas de cuisson ni d'export) ;
  ETAPE "final" : charge la caisse finie (textures cuites) depuis Bounty_v4_final.blend (écrit par le headless).
HEADLESS (construction + UV + cuisson + peinture numpy + FBX + fiche + rendus + icône) :
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier> -- [--rapide]
  --rapide : rendus d'aperçu (peu d'échantillons). --sans-rendus : pas de rendus.
  --seulement <rendu> : ne refait que ce rendu (vitrine, sombre, ouverte, gros_plan, lobby, icone, studio) ;
    textures, FBX, fiche et .blend final sont toujours refaits ensemble (le dépliage UV change à chaque lancement).
  --compte : construit seulement et affiche les triangles par élément (pas de cuisson, rien n'est écrit).
  comparaison_v3_v4.png : vitrine v3 (rendue par le même studio, même caméra auto) | vitrine v4.

Unités : 1 unité Blender = 1 stud. Avant de la caisse = -Y, haut = +Z ; Roblox (x, y, z) = Blender (x, z, -y).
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
from bpy_extras.object_utils import world_to_camera_view

ID = "Bounty"
NOM_JEU = "BOUNTY CRATE"
SCENE = "CV4_" + ID
PFX = SCENE + "_"
DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v4\Bounty"
V3_DOSSIER = r"C:\Users\User\Documents\SixShots\blender\lobby\caisses_v3\Bounty"
V3_VITRINE = os.path.join(V3_DOSSIER, "rendus", "vitrine.png")
FINAL_BLEND = os.path.join(DOSSIER, "Bounty_v4_final.blend")
RES = 1024
ECH = 12.0
HEADLESS = (__name__ == "__main__") and bpy.app.background
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RAPIDE = "--rapide" in ARGS
SANS_RENDUS = "--sans-rendus" in ARGS
COMPTE = "--compte" in ARGS
ETIQ = ["?"]                      # étiquette courante (compte des triangles par élément, --compte)


def _arg(nom):
    return ARGS[ARGS.index(nom) + 1] if nom in ARGS and ARGS.index(nom) + 1 < len(ARGS) else None


SEULEMENT = _arg("--seulement")

ACCENT = (165, 90, 245)        # EPIC : couleur des néons au repos (vitrine)
OUVERTURE = (255, 165, 40)     # LEGENDARY : néons du rendu « ouverte »
ENCRE = (30, 22, 34)           # contour des icônes du lobby
AZ, EL = -35.0, 22.0           # caméra commune des icônes (3/4 gauche)
SIGNATURE = (150, 70, 245)     # violet de la caisse (effets codés : lueur, étincelles)
SECONDAIRE = (255, 200, 70)    # or (paillettes)

SC = None
COL = None
PIECES = {}
MATS = {}
ZID = {}
ZONE_DE = {}
NEON_MATS = {}


# =====================================================================================================  OUTILS
def lin(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


def c01(c):
    return np.array(c[:3], np.float32) / 255.0


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def preparer_scene(nom):
    """ma scène + ma collection ; supprime seulement MES objets / datablocks (préfixe)"""
    global SC, COL
    if HEADLESS:
        SC = bpy.context.scene
        SC.name = nom
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
    else:
        SC = bpy.data.scenes.get(nom) or bpy.data.scenes.new(nom)
    COL = bpy.data.collections.get(nom)
    if COL is None:
        COL = bpy.data.collections.new(nom)
    if COL.name not in [c.name for c in SC.collection.children]:
        SC.collection.children.link(COL)
    for o in list(COL.all_objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.lights, bpy.data.cameras, bpy.data.materials, bpy.data.images):
        for x in list(coll):
            if x.name.startswith(PFX) and x.users == 0:
                coll.remove(x)
    if SC.world is None or not SC.world.name.startswith(PFX):
        SC.world = bpy.data.worlds.get(PFX + "Monde") or bpy.data.worlds.new(PFX + "Monde")
    SC.unit_settings.scale_length = 1.0
    SC.render.film_transparent = False
    for d in (PIECES, MATS, ZID, ZONE_DE, NEON_MATS):
        d.clear()


def lier(o):
    COL.objects.link(o)
    return o


APERCU = {"Trou": (36, 10, 60), "Violet": (118, 48, 208), "Violet_Dome": (128, 56, 220), "Dessous": (52, 20, 90),
          "Dessous_C": (104, 42, 176), "Interieur": (92, 36, 156), "Or": (255, 188, 40), "Or_Fonce": (226, 140, 28),
          "Or_Rivet": (255, 214, 90), "Or_Etoile": (255, 200, 50), "Or_Serrure": (255, 205, 70),
          "Or_Perle": (255, 222, 110), "Or_Rosette": (255, 196, 46), "Gemme": (150, 70, 240)}


def mat_zone(z):
    if z not in MATS:
        m = bpy.data.materials.new(PFX + "Z_" + z)
        c = lin(APERCU.get(z, (200, 200, 200)))
        b = bsdf(m)
        b.inputs["Base Color"].default_value = c
        b.inputs["Roughness"].default_value = 0.32
        b.inputs["Metallic"].default_value = 0.3 if z.startswith("Or") else 0.0
        m.diffuse_color = c
        ZID[z] = len(ZID) + 1
        MATS[z] = m
        ZONE_DE[m.name] = z
    return MATS[z]


def mat_neon(nom, couleur, force=4.0):
    m = bpy.data.materials.new(PFX + nom)
    b = bsdf(m)
    c = lin(couleur)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    b.inputs["Roughness"].default_value = 0.3
    m.diffuse_color = c
    return m


# ------------------------------------------------------------------------------------------- géométrie (bmesh)
def _pt(p, a, axe):
    if axe == "z":
        return (p[0], p[1], a)
    if axe == "x":
        return (a, p[0], p[1])
    return (p[0], a, p[1])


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


def decaler_ligne(pts, t):
    """décale une polyligne ouverte de t vers sa gauche (t < 0 : vers la droite)"""
    P = [Vector(p) for p in pts]
    res = []
    for i in range(len(P)):
        ds = []
        if i > 0:
            ds.append((P[i] - P[i - 1]).normalized())
        if i < len(P) - 1:
            ds.append((P[i + 1] - P[i]).normalized())
        ns = [Vector((-d.y, d.x)) for d in ds]
        nm = sum(ns, Vector((0, 0))).normalized()
        k = 1.0 / max(0.35, nm.dot(ns[0]))
        res.append(P[i] + nm * t * k)
    return [(v.x, v.y) for v in res]


def rect(X, Y, c=0.0):
    if c <= 0:
        return [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
    return [(-X + c, -Y), (X - c, -Y), (X, -Y + c), (X, Y - c), (X - c, Y), (-X + c, Y), (-X, Y - c), (-X, -Y + c)]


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


def bm_bande(ext, intr, a0, a1, axe="z", ferme=False):
    bm = bmesh.new()
    lay = bm.verts.layers.int.new("ext")             # côté visible : seul biseauté (biseau « ext »)
    n = len(ext)
    eb = [bm.verts.new(_pt(p, a0, axe)) for p in ext]
    eh = [bm.verts.new(_pt(p, a1, axe)) for p in ext]
    ib = [bm.verts.new(_pt(p, a0, axe)) for p in intr]
    ih = [bm.verts.new(_pt(p, a1, axe)) for p in intr]
    for v in eb + eh:
        v[lay] = 1
    m = n if ferme else n - 1
    for i in range(m):
        j = (i + 1) % n
        bm.faces.new((eb[i], eb[j], eh[j], eh[i]))
        bm.faces.new((ih[i], ih[j], ib[j], ib[i]))
        bm.faces.new((eh[i], eh[j], ih[j], ih[i]))
        bm.faces.new((ib[i], ib[j], eb[j], eb[i]))
    if not ferme:
        bm.faces.new((eb[0], eh[0], ih[0], ib[0]))
        bm.faces.new((eb[-1], ib[-1], ih[-1], eh[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_anneau(ext, intr, z0, z1):
    return bm_bande(ext, intr, z0, z1, "z", ferme=True)


def bm_coque(profil, z0, z1, t):
    """caisse ouverte : murs extérieurs + fond + rebord"""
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
    """murs intérieurs, normales vers l'intérieur"""
    bm = bmesh.new()
    n = len(profil)
    vb = [bm.verts.new((x, y, z0)) for x, y in profil]
    vh = [bm.verts.new((x, y, z1)) for x, y in profil]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vb[j], vb[i], vh[i], vh[j]))
    return bm


def bm_cyl(c, axe, r, L, n=12, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r,
                          radius2=r if r2 is None else r2, depth=L)
    rot = Vector((0, 0, 1)).rotation_difference(Vector(axe).normalized()).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ rot, verts=bm.verts)
    return bm


def bm_sphere(c, r, u=8, v=6, ech=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    for x in bm.verts:
        x.co = Vector((x.co.x * ech[0], x.co.y * ech[1], x.co.z * ech[2])) + Vector(c)
    return bm


def bm_bouton(c, axe, r, h=0.55, u=12, v=4, fond=False):
    """rivet cartoon : demi-sphère aplatie posée sur la surface (c = point de la surface, axe = normale).
    v4 : 12 côtés (plus rond) et SANS fond (il est enfoncé dans la surface : jamais vu) sauf fond=True"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r)
    bmesh.ops.delete(bm, geom=[x for x in bm.verts if x.co.z < -1e-4], context="VERTS")
    for x in bm.verts:
        x.co.z *= h
    if fond:
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    a = Vector(axe).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(a).to_matrix().to_4x4()
    bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c) - a * 0.012) @ rot, verts=bm.verts)
    if fond:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm                                   # (sans fond : normales de la sphère d'origine, vers l'extérieur)


def bm_tour(c, profil, n=14, bas=True, haut=False):
    """pièce tournée autour de +z (profil [(r, z)] de bas en haut, centre c) ; bas / haut = bouchons plats (un
    bouchon caché dans la caisse n'est pas fait)"""
    bm = bmesh.new()
    C = Vector(c)
    anneaux = [[bm.verts.new(C + Vector((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)))
                for i in range(n)] for r, z in profil]
    for a0, a1 in zip(anneaux[:-1], anneaux[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a0[i], a0[j], a1[j], a1[i]))
    if bas:
        bm.faces.new(list(reversed(anneaux[0])))
    if haut:
        bm.faces.new(anneaux[-1])
    return bm


def bm_gemme(c, axe, r, h_haut, h_bas, n=12):
    """gemme taillée : table, couronne, culasse en pointe (facettes nettes)"""
    a = Vector(axe).normalized()
    t1 = a.orthogonal().normalized()
    t2 = a.cross(t1)
    bm = bmesh.new()
    C = Vector(c)
    table = [bm.verts.new(C + a * h_haut + (t1 * math.cos(2 * math.pi * (i + 0.5) / n) +
                                            t2 * math.sin(2 * math.pi * (i + 0.5) / n)) * r * 0.56) for i in range(n)]
    rond = [bm.verts.new(C + (t1 * math.cos(2 * math.pi * i / n) + t2 * math.sin(2 * math.pi * i / n)) * r)
            for i in range(n)]
    pointe = bm.verts.new(C - a * h_bas)
    bm.faces.new(table)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rond[i], rond[j], table[i]))
        bm.faces.new((table[i], rond[j], table[j]))
        bm.faces.new((rond[j], rond[i], pointe))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_etoile(r_ext, r_int, ep, relief, n=5):
    """étoile de shérif à facettes : dos plat (z = 0), flancs d'épaisseur ep, pyramide de hauteur relief (+z)"""
    bm = bmesh.new()
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + i * math.pi / n
        r = r_ext if i % 2 == 0 else r_int
        pts.append((r * math.cos(a), r * math.sin(a)))
    dos = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    face = [bm.verts.new((x, y, ep)) for x, y in pts]
    sommet = bm.verts.new((0.0, 0.0, ep + relief))
    centre = bm.verts.new((0.0, 0.0, 0.0))
    m = 2 * n
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new((dos[i], dos[j], face[j], face[i]))
        bm.faces.new((face[i], face[j], sommet))
        bm.faces.new((dos[j], dos[i], centre))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _repere(axe):
    a = Vector(axe).normalized()
    t1 = a.orthogonal().normalized()
    return a, t1, a.cross(t1)


def bm_brillant(c, axe, r, h_couronne, h_pavillon, t1=None, partie="tout"):
    """gemme taillée en brillant (16 au rondiste) : table octogonale, étoiles, losanges, haléfis, pavillon à colette.
    c = centre du rondiste, axe = vers le haut de la gemme.
    v4 : partie = "coeur" (table + 8 étoiles : l'étoile à 8 branches qui sera en Neon), "couronne" (le reste :
    losanges, haléfis, pavillon, peints) ou "tout" ; les deux parties ont exactement les mêmes sommets"""
    bm = _brillant(c, axe, r, h_couronne, h_pavillon, t1)
    coeur = [f for f in bm.faces if f[bm.faces.layers.int["coeur"]]]
    if partie == "coeur":
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in coeur], context="FACES")
    elif partie == "couronne":
        bmesh.ops.delete(bm, geom=coeur, context="FACES_ONLY")
    return bm


def _brillant(c, axe, r, h_couronne, h_pavillon, t1=None):
    a, u, v = _repere(axe)
    if t1 is not None:
        u = Vector(t1).normalized()
        v = a.cross(u)
    C = Vector(c)
    bm = bmesh.new()

    def pt(ang, rr, h):
        return bm.verts.new(C + a * h + (u * math.cos(ang) + v * math.sin(ang)) * rr)
    st = 2 * math.pi / 16
    G = [pt(i * st, r, 0.0) for i in range(16)]                               # rondiste
    M = [pt(2 * k * st, r * 0.80, h_couronne * 0.50) for k in range(8)]      # mi-couronne
    T = [pt((2 * k + 1) * st, r * 0.55, h_couronne) for k in range(8)]       # table
    Q = [pt((2 * k + 1) * st, r * 0.52, -h_pavillon * 0.55) for k in range(8)]
    cul = bm.verts.new(C - a * h_pavillon)
    lay = bm.faces.layers.int.new("coeur")
    bm.faces.new(T)[lay] = 1
    for k in range(8):
        k1 = (k + 1) % 8
        bm.faces.new((T[k], M[k1], T[k1]))[lay] = 1                           # étoiles
        bm.faces.new((T[k], M[k], G[2 * k + 1], M[k1]))                       # losanges
        bm.faces.new((M[k], G[2 * k], G[2 * k + 1]))                          # haléfis
        bm.faces.new((M[k1], G[2 * k + 1], G[(2 * k + 2) % 16]))
        bm.faces.new((G[2 * k + 1], G[2 * k], Q[k]))                          # pavillon
        bm.faces.new((G[(2 * k + 2) % 16], G[2 * k + 1], Q[k]))
        bm.faces.new((Q[k], G[(2 * k + 2) % 16], Q[k1]))
        bm.faces.new((Q[k1], cul, Q[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_rosace(r_long, r_court, r_creux, n, ep, relief):
    """rosace rayonnante à facettes : n grands rayons + n petits entre eux ; dos plat (z = 0), pyramide (+z)"""
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + i * math.pi / n
        rr = r_long if i % 2 == 0 else r_court
        pts.append((rr * math.cos(a), rr * math.sin(a)))
        a2 = a + math.pi / (2 * n)
        pts.append((r_creux * math.cos(a2), r_creux * math.sin(a2)))
    bm = bmesh.new()
    dos = [bm.verts.new((x, y, 0.0)) for x, y in pts]
    face = [bm.verts.new((x, y, ep)) for x, y in pts]
    sommet = bm.verts.new((0.0, 0.0, ep + relief))
    centre = bm.verts.new((0.0, 0.0, 0.0))
    m = len(pts)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new((dos[i], dos[j], face[j], face[i]))
        bm.faces.new((face[i], face[j], sommet))
        bm.faces.new((dos[j], dos[i], centre))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def transformer(bm, M):
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    return bm


def coin_L(X, Y, e, ti, a, sx, sy):
    """cornière en L autour du coin (sx*X, sy*Y) : e = débord extérieur, ti = profondeur dans le mur, a = ailes"""
    ext = [(X + e, Y - a), (X + e, Y + e), (X - a, Y + e)]
    intr = [(X - ti, Y - a), (X - ti, Y - ti), (X - a, Y - ti)]
    f = lambda p: (p[0] * sx, p[1] * sy)
    return [f(p) for p in ext], [f(p) for p in intr]


# ------------------------------------------------------------------------------------- pièces + modificateurs
def ajouter(piece, bm, zone, biseau=0.0, seg=2, angle=35, zones_faces=None, lisse=True, ext=False):
    """ext = True : seules les arêtes du côté visible d'une bande (sommets marqués « ext ») sont biseautées"""
    zs = [zone]
    if ext:
        if bm.edges.layers.float.get("bevel_weight_edge") is None:
            bm.edges.layers.float.new("bevel_weight_edge")
        lay = bm.verts.layers.int.get("ext")
        bw = bm.edges.layers.float.get("bevel_weight_edge")
        for e in bm.edges:
            if (len(e.link_faces) == 2 and e.verts[0][lay] and e.verts[1][lay]
                    and e.calc_face_angle(0.0) >= math.radians(angle)):
                e[bw] = 1.0
    if zones_faces:
        for f in bm.faces:
            z = zones_faces(f)
            if z and z not in zs:
                zs.append(z)
            f.material_index = zs.index(z) if z else 0
    for f in bm.faces:
        f.smooth = lisse
    for e in bm.edges:
        if len(e.link_faces) == 2:
            e.smooth = e.calc_face_angle(0.0) < math.radians(angle)
        else:
            e.smooth = False
    me = bpy.data.meshes.new(PFX + piece + "_tmp")
    bm.to_mesh(me)
    bm.free()
    for z in zs:
        me.materials.append(NEON_MATS[z] if z in NEON_MATS else mat_zone(z))
    o = lier(bpy.data.objects.new(PFX + piece + "_tmp", me))
    o["etiq"] = ETIQ[0]
    if biseau > 0:
        b = o.modifiers.new("Biseau", "BEVEL")
        b.width = biseau
        b.segments = seg
        if ext:
            b.limit_method = "WEIGHT"
        else:
            b.limit_method = "ANGLE"
            b.angle_limit = math.radians(angle)
        b.use_clamp_overlap = True
        b.harden_normals = False
    if lisse:
        w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
        w.keep_sharp = True
        w.mode = "FACE_AREA"
    PIECES.setdefault(piece, []).append(o)
    return o


def appliquer_et_assembler():
    vl = SC.view_layers[0]
    vl.update()
    dg = vl.depsgraph
    for lst in PIECES.values():
        for o in lst:
            if o.modifiers:
                me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
                vieux = o.data
                o.modifiers.clear()
                o.data = me
                bpy.data.meshes.remove(vieux)
                me.name = PFX + "tmp"
    if COMPTE:                                       # triangles par élément (étiquette ETIQ au moment d'ajouter)
        par = {}
        for piece, lst in PIECES.items():
            for o in lst:
                k = "%s / %s" % (piece, o.get("etiq", "?"))
                par[k] = par.get(k, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
        for k in sorted(par, key=lambda k: -par[k]):
            print("      %-44s %5d" % (k, par[k]))
    objs = {}
    for piece, lst in PIECES.items():
        if len(lst) > 1:
            with bpy.context.temp_override(scene=SC, view_layer=vl, active_object=lst[0], object=lst[0],
                                           selected_objects=lst, selected_editable_objects=lst):
                bpy.ops.object.join()
        o = lst[0]
        o.name = PFX + piece
        o.data.name = PFX + piece
        objs[piece] = o
    return objs


def marqueur(nom, pos):
    bm = bm_boite(-0.05, 0.05, -0.05, 0.05, -0.05, 0.05)
    me = bpy.data.meshes.new(PFX + nom)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.get(PFX + "Marqueur") or bpy.data.materials.new(PFX + "Marqueur")
    me.materials.append(m)
    o = lier(bpy.data.objects.new(PFX + nom, me))
    o.data.transform(Matrix.Translation(Vector(pos)))
    o.hide_render = True
    return o


def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


# =====================================================================================================  LA CAISSE
X, Y = 2.12, 1.42          # demi-largeur / demi-profondeur du coffre (bois)
ZB, ZH = 0.20, 1.76        # bas / haut du corps
GAP = 0.05                 # jour entre corps et couvercle (le liseré lumineux s'y voit)
ZL = ZH + GAP              # bas du couvercle
ZS = ZH + GAP / 2          # hauteur de la jointure (centre de l'étoile, axe des charnières)
JUPE = 0.24
ZC = ZL + JUPE             # naissance du dôme
HD = 1.06                  # hauteur du dôme
PEXP = 2.5                 # dôme en super-ellipse (un peu « carré », cartoon)
T = 0.26                   # épaisseur des parois
E1, E2 = 0.07, 0.10        # débords : ceintures / ferrures en relief
ZF = 0.56                  # fond de la cavité
CH_Y = Y + 0.14            # axe des charnières (à l'arrière)
XS = 1.02                  # sangles du couvercle et du corps (et charnières)
Z_ETOILE = ZS - 0.12       # centre de l'étoile-serrure (à cheval sur la jointure)
A_GEMME = None             # angle du dôme où est sertie la gemme (calculé)


def dome(a, d=0.0):
    """point (y, z) du profil du dôme à l'angle a (0 = arrière, pi = avant), décalé de d vers l'extérieur"""
    k = 2.0 / PEXP
    c, s = math.cos(a), math.sin(a)
    y = Y * math.copysign(abs(c) ** k, c)
    z = ZC + HD * abs(s) ** k
    if d:
        ny, nz = dome_normale(a)
        y, z = y + ny * d, z + nz * d
    return (y, z)


def dome_normale(a):
    e = 1e-4
    y0, z0 = dome(min(max(a - e, 0.0), math.pi))
    y1, z1 = dome(min(max(a + e, 0.0), math.pi))
    ty, tz = y1 - y0, z1 - z0
    l = math.hypot(ty, tz)
    return (tz / l, -ty / l)


_EQUI = {}


def angles_equi(n, w_long=0.2):
    """v4 : n angles du profil répartis à pas égal de « virage + un peu de longueur » (au lieu d'un pas égal de
    paramètre) : les cassures des épaules du dôme passent de 14,6° à moins de 10°"""
    if n not in _EQUI:
        a = np.linspace(0, math.pi, 8001)
        P = np.array([dome(x) for x in a])
        d = np.diff(P, axis=0)
        seg = np.hypot(d[:, 0], d[:, 1])
        ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        dth = np.concatenate([[0.0], np.abs(np.diff(ang))])
        inc = (1 - w_long) * dth / dth.sum() + w_long * seg / seg.sum()
        met = np.concatenate([[0.0], np.cumsum(inc)])
        met /= met[-1]
        _EQUI[n] = [float(x) for x in np.interp(np.linspace(0, 1, n), met, a)]
    return _EQUI[n]


def arc(n=25):
    return [dome(a) for a in angles_equi(n)]


def angle_gemme(elev=50.0):
    """angle du dôme dont la normale monte de « elev » degrés au-dessus de l'horizontale (côté avant)"""
    best, ab = 1e9, math.pi * 0.6
    for a in np.linspace(math.pi / 2, math.pi, 400):
        ny, nz = dome_normale(a)
        el = math.degrees(math.atan2(nz, -ny))
        if abs(el - elev) < best:
            best, ab = abs(el - elev), a
    return float(ab)


ZB_ROSACE = 2.44           # hauteur du centre des médaillons / rosaces des flancs du couvercle
X_CABOCHON = 1.93          # cabochons lumineux des cornières avant
Z_CABOCHON = 0.99
SUIT_SPECIAL = {"Anim_Etoile": "Serrure"}
# v4 : pied tourné « en brioche » (r, z) de bas en haut ; même empreinte que le pied conique de la v3 (0,25 -> 0,31)
PROFIL_PIED = [(0.215, 0.0), (0.262, 0.014), (0.296, 0.062), (0.290, 0.124), (0.258, 0.160), (0.286, 0.192),
               (0.312, 0.262)]
# v4 : moyeu de la serrure bombé (r, z dans le repère de l'étoile : z = vers l'avant) ; dos caché dans l'étoile
PROFIL_MOYEU = [(0.22, 0.14), (0.22, 0.298), (0.213, 0.324), (0.194, 0.343), (0.166, 0.352)]
# v4 : coupelle de la gemme (repère de la gemme : z = normale du dôme ; même cône 0,44 -> 0,62 que la v3, bord arrondi,
# dessus jusque sous la bague) et bague (r 0,47, dessus jusque sous le pavillon de la gemme)
PROFIL_COUPELLE = [(0.44, -0.28), (0.598, 0.030), (0.618, 0.058), (0.603, 0.078), (0.575, 0.080), (0.455, 0.080)]
PROFIL_BAGUE = [(0.47, 0.068), (0.47, 0.162), (0.463, 0.182), (0.446, 0.190), (0.330, 0.190)]
# v4 : bague des cabochons (repère : z = vers l'avant, 0 = surface de la cornière ; dessus caché sous le cabochon)
PROFIL_BAGUE_CABOCHON = [(0.15, -0.01), (0.15, 0.050), (0.143, 0.071), (0.128, 0.080)]


def repere_gemme(P, N, t1):
    """matrice : repère local (x = t1, z = N) posé en P"""
    t2 = N.cross(t1).normalized()
    return Matrix(((t1.x, t2.x, N.x, P.x), (t1.y, t2.y, N.y, P.y), (t1.z, t2.z, N.z, P.z), (0, 0, 0, 1)))


def construire_caisse(etape=99):
    global A_GEMME
    for n in ("Neon_Fente", "Neon_Interieur", "Neon_Gemme_C", "Neon_Gemmes_C", "Neon_Arches_C", "Neon_Cabochons"):
        NEON_MATS[n] = mat_neon("NeonZ_" + n, ACCENT)
    # ---------------------------------------------------------------- 1. le coffre nu + pieds + cavité
    ETIQ[0] = "pieds"
    for sx in (-1, 1):
        for sy in (-1, 1):
            ajouter("Corps", bm_tour((sx * (X - 0.24), sy * (Y - 0.22), 0.0), PROFIL_PIED, 12), "Or_Fonce", 0,
                    angle=50)
    ETIQ[0] = "coque"
    bmc = bm_coque(rect(X, Y), ZB, ZH, T)
    # v4 : coupes (invisibles, faces planes) qui isolent le panneau de l'étoile gravée des flancs et du dos : son îlot
    # UV aura plus de place (motif net) ; les coupes horizontales passent sous les ceintures d'or
    flancs = lambda f: abs(f.normal.x) > 0.9
    dos = lambda f: f.normal.y > 0.9
    for co, no, quelles in (((0, 0.5, 0), (0, 1, 0), flancs), ((0, -0.5, 0), (0, 1, 0), flancs),
                            ((0.5, 0, 0), (1, 0, 0), dos), ((-0.5, 0, 0), (1, 0, 0), dos),
                            ((0, 0, Z_EMBLEME - 0.5), (0, 0, 1), lambda f: flancs(f) or dos(f)),
                            ((0, 0, Z_EMBLEME + 0.5), (0, 0, 1), lambda f: flancs(f) or dos(f))):
        fs = [f for f in bmc.faces if quelles(f)]
        es = list({e for f in fs for e in f.edges})
        vs = list({v for f in fs for v in f.verts})
        bmesh.ops.bisect_plane(bmc, geom=vs + es + fs, dist=1e-5, plane_co=co, plane_no=no)
    ajouter("Corps", bmc, "Violet", 0.09, 3, zones_faces=lambda f: "Dessous" if f.normal.z < -0.9 else None)
    cav = rect(X - T, Y - T)
    ETIQ[0] = "cuve + neon fond"
    ajouter("Corps", bm_cuve(cav, ZF, ZH), "Interieur", 0.0)
    ajouter("Neon_Interieur", bm_prisme(cav, ZF - 0.04, ZF, "z"), "Neon_Interieur", 0, lisse=False)
    # ---------------------------------------------------------------- 2. ferrures du corps
    if etape >= 2:
        ETIQ[0] = "ceintures corps"
        for z0, z1 in ((ZB - 0.02, ZB + 0.30), (ZH - 0.27, ZH)):
            ajouter("Corps", bm_anneau(rect(X + E1, Y + E1), rect(X - 0.02, Y - 0.02), z0, z1), "Or", 0.035, 3, ext=True)
        for sx in (-1, 1):
            for sy in (-1, 1):
                ETIQ[0] = "cornieres"
                e, i = coin_L(X, Y, E2, 0.22, 0.42, sx, sy)
                ajouter("Corps", bm_bande(e, i, ZB + 0.01, ZH - 0.02), "Or", 0.045, 3, ext=True)
                ETIQ[0] = "rivets corps"
                ajouter("Corps", bm_bouton((sx * (X + E2), sy * (Y - 0.21), 0.99), (sx, 0, 0), 0.08), "Or_Rivet", 0,
                        angle=70)
                if sy < 0:                # rivets écartés, le cabochon prend le milieu de la cornière
                    for z in (0.66, 1.32):
                        ajouter("Corps", bm_bouton((sx * X_CABOCHON, sy * (Y + E2), z), (0, sy, 0), 0.07),
                                "Or_Rivet", 0, angle=70)
        for xs in (-XS, XS):          # sangles du corps (prolongent celles du couvercle)
            for sy in (-1, 1):
                ETIQ[0] = "sangles corps"
                e = [(xs - 0.17, sy * (Y + 0.09)), (xs + 0.17, sy * (Y + 0.09))]
                i = [(xs - 0.17, sy * (Y - 0.02)), (xs + 0.17, sy * (Y - 0.02))]
                if sy > 0:
                    e, i = e[::-1], i[::-1]
                ajouter("Corps", bm_bande(e, i, ZB - 0.01, ZH - 0.01), "Or", 0.04, 2, ext=True)
                if sy < 0:
                    ETIQ[0] = "rivets corps"
                    for z in (0.80, 1.18):
                        ajouter("Corps", bm_bouton((xs, -(Y + 0.09), z), (0, -1, 0), 0.07), "Or_Rivet", 0, angle=70)
        ETIQ[0] = "charnieres"
        for xs in (-XS, XS):          # charnières (côté corps)
            # (v4 : biseaux à 1 segment : elles sont à l'arrière, presque jamais vues de près)
            ajouter("Corps", bm_boite(xs - 0.21, xs + 0.21, Y - 0.02, Y + 0.12, 1.30, ZH - 0.02), "Or_Fonce", 0.035, 1)
            ajouter("Corps", bm_cyl((xs, CH_Y, ZS), (1, 0, 0), 0.12, 0.42, 12), "Or_Fonce", 0.03, 1)
        ETIQ[0] = "neon fente"
        ajouter("Neon_Fente", bm_anneau(rect(X - 0.03, Y - 0.03), rect(X - 0.12, Y - 0.12), ZH - 0.05,
                                        ZL - 0.008), "Neon_Fente", 0, lisse=False)
    # ---------------------------------------------------------------- 3. couvercle bombé
    if etape >= 3:
        ETIQ[0] = "dome"
        prof = [(-Y, ZL), (Y, ZL)] + arc(25)
        ajouter("Couvercle", bm_prisme(prof, -X, X, "x"), "Violet_Dome", 0.12, 3, angle=30,
                zones_faces=lambda f: "Dessous_C" if f.normal.z < -0.9 else None)
    # ---------------------------------------------------------------- 4. ferrures du couvercle
    if etape >= 4:
        ligne = [(Y, ZL + 0.012)] + arc(25) + [(-Y, ZL + 0.012)]
        ETIQ[0] = "ceinture couvercle"
        ajouter("Couvercle", bm_anneau(rect(X + E1, Y + E1), rect(X - 0.02, Y - 0.02), ZL, ZL + 0.25), "Or",
                0.035, 3, ext=True)
        ETIQ[0] = "arches"
        l_e, l_i = decaler_ligne(ligne, -E2), decaler_ligne(ligne, 0.30)
        for x0, x1 in ((X - 0.32, X + 0.08), (-X - 0.08, -X + 0.32)):
            ajouter("Couvercle", bm_bande(l_e, l_i, x0, x1, "x"), "Or", 0.045, 2, angle=30, ext=True)
        ETIQ[0] = "sangles couvercle"
        s_e, s_i = decaler_ligne(ligne, -E2), decaler_ligne(ligne, 0.03)
        for xs in (-XS, XS):
            ajouter("Couvercle", bm_bande(s_e, s_i, xs - 0.18, xs + 0.18, "x"), "Or", 0.045, 2, angle=30, ext=True)
        ETIQ[0] = "rivets couvercle"
        for xs in (-(X - 0.12), X - 0.12):
            for a in (0.55, math.pi / 2, math.pi - 0.55):
                y, z = dome(a, E2)
                ny, nz = dome_normale(a)
                ajouter("Couvercle", bm_bouton((xs, y, z), (0, ny, nz), 0.08), "Or_Rivet", 0, angle=70)
        for xs in (-XS, XS):
            for a in (math.pi - 0.42, math.pi - 1.05):
                y, z = dome(a, E2)
                ny, nz = dome_normale(a)
                ajouter("Couvercle", bm_bouton((xs, y, z), (0, ny, nz), 0.075), "Or_Rivet", 0, angle=70)
    # ---------------------------------------------------------------- 5. serrure : étoile de shérif
    # l'étoile (+ ses 5 boules) = Anim_Etoile (elle se balance en attente, tourne comme un cadran pendant les
    # secousses, elle suit la Serrure) ; la Serrure = le moyeu au trou de serrure, devant l'étoile (le trou reste droit)
    C0 = Vector((0.0, -(Y + 0.09) - 0.004, Z_ETOILE))
    M = Matrix.Translation(C0) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    r_ext, ep = 0.70, 0.14
    if etape >= 5:
        ETIQ[0] = "etoile"
        ajouter("Anim_Etoile", transformer(bm_etoile(r_ext, 0.33, ep, 0.18), M), "Or_Etoile", 0.022, 2, angle=40)
        ETIQ[0] = "boules etoile"
        for i in range(5):
            a = math.pi / 2 + i * 2 * math.pi / 5
            p = M @ Vector(((r_ext + 0.02) * math.cos(a), (r_ext + 0.02) * math.sin(a), ep * 0.55))
            ajouter("Anim_Etoile", bm_sphere(p, 0.11, 10, 6), "Or_Perle", 0, angle=70)
        ETIQ[0] = "moyeu + trou"
        ajouter("Serrure", transformer(bm_tour((0, 0, 0), PROFIL_MOYEU, 20, bas=False, haut=True), M), "Or_Serrure",
                0, angle=60)
        cle = [(0.06 * math.cos(a), 0.035 + 0.06 * math.sin(a)) for a in np.linspace(math.radians(-60),
                                                                                       math.radians(240), 13)]
        cle += [(-0.05, -0.115), (0.05, -0.115)]
        ajouter("Serrure", transformer(bm_prisme(cle, 0.337, 0.3555, "z"), M), "Trou", 0.0, lisse=False)
    # ---------------------------------------------------------------- 6. gemme du dôme (brillant serti) + flancs
    A_GEMME = angle_gemme(58.0)
    y, z = dome(A_GEMME)
    ny, nz = dome_normale(A_GEMME)
    P, N = Vector((0.0, y, z)), Vector((0.0, ny, nz))
    t1 = Vector((1, 0, 0))
    t2 = N.cross(t1).normalized()
    if etape >= 6:
        ETIQ[0] = "coupelle gemme"
        # v4 : coupelle et bague TOURNÉES (profil arrondi seulement là où ça se voit ; bas enfoui dans le dôme)
        ajouter("Couvercle", transformer(bm_tour((0, 0, 0), PROFIL_COUPELLE, 20, bas=False), repere_gemme(P, N, t1)),
                "Or", 0, angle=50)
        ajouter("Couvercle", transformer(bm_tour((0, 0, 0), PROFIL_BAGUE, 20, bas=False), repere_gemme(P, N, t1)),
                "Or_Rivet", 0, angle=50)
        # v4 : la couronne (losanges, haléfis, pavillon) est PEINTE (zone Gemme : facettes nettes, visibles en jeu) ;
        # le cœur (table + 8 étoiles de la taille = une étoile à 8 branches) reste en Neon (couleur de la rareté)
        ETIQ[0] = "gemme"
        ajouter("Couvercle", bm_brillant(P + N * 0.25, N, 0.45, 0.21, 0.27, t1=t1, partie="couronne"), "Gemme", 0,
                lisse=False)
        ajouter("Neon_Gemme_C", bm_brillant(P + N * 0.25, N, 0.45, 0.21, 0.27, t1=t1, partie="coeur"), "Neon_Gemme_C",
                0, lisse=False)
        ETIQ[0] = "perles gemme"
        for k in range(16):                                    # rang de perles entre la bague et le bord de la coupelle
            a = (k + 0.5) * 2 * math.pi / 16
            p = P + N * 0.09 + (t1 * math.cos(a) + t2 * math.sin(a)) * 0.53
            ajouter("Couvercle", bm_bouton(p, N, 0.055, 1.0, 8, 4), "Or_Perle", 0, angle=70)
        ETIQ[0] = "griffes gemme"
        for k in range(6):                                     # 6 griffes rondes à cheval sur le rondiste
            a = (k + 0.5) * 2 * math.pi / 6
            dr = t1 * math.cos(a) + t2 * math.sin(a)
            ajouter("Couvercle", bm_sphere(P + N * 0.265 + dr * 0.44, 0.072, 8, 4), "Or_Perle", 0, angle=70)
        for sx in (-1, 1):                                     # médaillons des flancs du couvercle
            c = Vector((sx * X, 0.0, ZB_ROSACE))
            ax = Vector((sx, 0, 0))
            ETIQ[0] = "medaillons + gemmes flancs"
            ajouter("Couvercle", bm_cyl(c - ax * 0.03, ax, 0.25, 0.16, 16), "Or", 0.04, 2)
            ajouter("Neon_Gemmes_C", bm_gemme(c + ax * 0.05, ax, 0.18, 0.08, 0.11, 10),
                    "Neon_Gemmes_C", 0, lisse=False)
            # rosace rayonnante derrière le médaillon : elle tourne en attente (Anim_Rosettes_C)
            ETIQ[0] = "rosaces"
            Mr = Matrix.Translation(c - ax * 0.004) @ Vector((0, 0, 1)).rotation_difference(ax).to_matrix().to_4x4()
            ajouter("Anim_Rosettes_C", transformer(bm_rosace(0.42, 0.335, 0.265, 6, 0.03, 0.06), Mr), "Or_Rosette",
                    0, angle=20)
    # ---------------------------------------------------------------- 7. liserés lumineux + cabochons
    if etape >= 7:
        ETIQ[0] = "neon arches"
        ligne = [(Y, ZL + 0.10)] + arc(21) + [(-Y, ZL + 0.10)]   # liseré incrusté sur le flanc des 2 arches
        n_e, n_i = decaler_ligne(ligne, 0.05), decaler_ligne(ligne, 0.15)
        for sx in (-1, 1):
            x0, x1 = sorted((sx * (X + 0.08 - 0.012), sx * (X + 0.08 + 0.016)))
            ajouter("Neon_Arches_C", bm_bande(n_e if sx > 0 else n_i, n_i if sx > 0 else n_e, x0, x1, "x"),
                    "Neon_Arches_C", 0, lisse=False)
        for sx in (-1, 1):                                     # cabochons sertis sur les cornières avant
            c = Vector((sx * X_CABOCHON, -(Y + E2), Z_CABOCHON))
            ETIQ[0] = "cabochons (bague)"
            Mc = Matrix.Translation(c) @ Vector((0, 0, 1)).rotation_difference(Vector((0, -1, 0))).to_matrix().to_4x4()
            ajouter("Corps", transformer(bm_tour((0, 0, 0), PROFIL_BAGUE_CABOCHON, 16, bas=False, haut=True), Mc),
                    "Or_Rivet", 0, angle=50)
            ETIQ[0] = "cabochons (neon)"
            ajouter("Neon_Cabochons", bm_bouton(c + Vector((0, -0.078, 0)), (0, -1, 0), 0.115, 0.75, 12, 4),
                    "Neon_Cabochons", 0, lisse=True, angle=80)
    # ---------------------------------------------------------------- marqueurs d'animation et d'effets
    zr = ZB_ROSACE
    pg = P + N * (0.25 + 0.21)                                 # table de la gemme du dôme
    cfg = dict(
        charniere_A=(XS + 0.21, CH_Y, ZS), charniere_B=(-(XS + 0.21), CH_Y, ZS), rayon_charniere=0.13,
        centre_cavite=(0.0, 0.0, 1.05), avant=(0.0, -(Y + E2) - 1.0, None),
        note_serrure="moyeu d'or au trou de serrure, au centre de l'étoile de shérif (Anim_Etoile, qui le suit) "
                     "posée sur la jointure avant : ils sautent ensemble avant l'ouverture",
        marqueurs={
            "Marqueur_Pivot_Rosettes_C": (0.0, 0.0, zr),
            "Marqueur_Pivot_Etoile": tuple(C0 + Vector((0, -0.16, 0))),
            "Marqueur_Eclat_1_C": tuple(pg),
            "Marqueur_Eclat_2": tuple(M @ Vector((0, r_ext + 0.02, ep * 0.55 + 0.11))),
            "Marqueur_Eclat_3_C": (-(X + 0.05), 0.0, zr + 0.38),
            "Marqueur_Eclat_4": (-X_CABOCHON, -(Y + E2) - 0.16, Z_CABOCHON + 0.04),
            "Marqueur_Eclat_5_C": (-(X - 0.12),) + tuple(dome(math.pi * 0.66, E2 + 0.02)),
            "Marqueur_Eclat_6": (X + E2, -(Y + E2), ZH - 0.03),
            "Marqueur_Lueur": (0.0, -(Y + 0.8), ZS + 0.6),
            "Marqueur_Jaillissement": (0.0, 0.0, ZF + 0.03),
        },
    )
    return cfg


def suit(nom):
    if nom in SUIT_SPECIAL:
        return SUIT_SPECIAL[nom]
    return "Couvercle" if nom.endswith("_C") or nom == "Couvercle" else ("Serrure" if nom == "Serrure" else "Corps")


def construire(nom_scene=SCENE, etape=99):
    t0 = time.time()
    preparer_scene(nom_scene)
    cfg = construire_caisse(etape)
    objs = appliquer_et_assembler()
    if etape >= 7:
        mn, mx, _ = boite_englobante(list(objs.values()))
        av = list(cfg["avant"])
        av[2] = (mn.z + mx.z) / 2
        for nom, p in (("Marqueur_Charniere_A", cfg["charniere_A"]), ("Marqueur_Charniere_B", cfg["charniere_B"]),
                       ("Marqueur_Centre", (0.0, 0.0, (mn.z + mx.z) / 2)), ("Marqueur_Dessous", (0.0, 0.0, mn.z)),
                       ("Marqueur_Avant", av)):
            objs[nom] = marqueur(nom, p)
        for nom, p in cfg["marqueurs"].items():
            objs[nom] = marqueur(nom, p)
    tot = 0
    for n, o in objs.items():
        if not n.startswith("Marqueur"):
            tot += triangles(o)
            print("   %-16s %6d triangles" % (n, triangles(o)))
    print("   TOTAL %d triangles (budget 9000) ; étape %s ; %.1f s" % (tot, etape, time.time() - t0))
    return objs, cfg


# =====================================================================================================  UV + BAKE
def gpu():
    SC.render.engine = "CYCLES"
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
                    SC.cycles.device = "GPU"
                    return backend
            except Exception:
                continue
    except Exception:
        pass
    SC.cycles.device = "CPU"
    return "CPU"


def _mode_edition(objs, fn):
    vl = SC.view_layers[0]
    for o in SC.objects:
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


REDUCTION_UV = {"Dessous": 0.3, "Interieur": 0.5, "Dessous_C": 0.75}
AGRANDIR_UV = {"Anim_Etoile": 1.5, "Serrure": 2.0}      # v4 : pièces vues de très près (menu d'ouverture)


def agrandir(nom_piece, f, zone):
    """v4 : (clé, facteur) si la face f doit avoir plus de place dans l'atlas, sinon None"""
    if nom_piece in AGRANDIR_UV:
        return (nom_piece,), AGRANDIR_UV[nom_piece]
    if zone == "Gemme":
        return ("gemme",), 1.3
    if nom_piece != "Corps":
        return None
    c, n = f.calc_center_median(), f.normal
    if not (Z_EMBLEME - 0.5 < c.z < Z_EMBLEME + 0.5):
        return None
    if abs(n.x) > 0.85 and abs(abs(c.x) - X) < 0.01 and abs(c.y) < 0.5:
        return ("flanc", c.x > 0), 1.8                  # étoile gravée des flancs (vue en 3/4)
    if n.y > 0.85 and abs(c.y - Y) < 0.01 and abs(c.x) < 0.5:
        return ("dos",), 1.35
    return None


def uv_atlas(tex):
    _mode_edition(tex, lambda: bpy.ops.uv.smart_project(angle_limit=math.radians(52), island_margin=0.002,
                                                        area_weight=0.0, correct_aspect=True,
                                                        scale_to_bounds=False))
    for o in tex:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uvl = bm.loops.layers.uv.active
        noms = [ZONE_DE.get(s.material.name, "") if s.material else "" for s in o.material_slots]
        for ilot in _ilots(bm, uvl):
            k = 1.0
            for f in ilot:
                kf = REDUCTION_UV.get(noms[f.material_index], 1.0)
                if f.normal.z < -0.7 and f.calc_center_median().z < 0.45:
                    kf = 0.3
                k = kf if f is ilot[0] else max(k, kf)
            if k < 1.0:
                uvs = [l[uvl] for f in ilot for l in f.loops]
                c = sum((u.uv for u in uvs), Vector((0, 0))) / len(uvs)
                for u in uvs:
                    u.uv = c + (u.uv - c) * k
        piece = o.name[len(PFX):]
        sous = {}
        for f in bm.faces:
            r = agrandir(piece, f, noms[f.material_index])
            if r:
                sous.setdefault(r[0], (r[1], []))[1].append(f)
        for k, fs in sous.values():                     # le sous-ensemble devient son propre îlot, plus grand
            uvs = [l[uvl] for f in fs for l in f.loops]
            c = sum((u.uv for u in uvs), Vector((0, 0))) / len(uvs)
            for u in uvs:
                u.uv = c + (u.uv - c) * k
        bm.to_mesh(o.data)
        bm.free()
    _mode_edition(tex, lambda: bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="SCALED",
                                                       margin=0.0045, shape_method="CONCAVE"))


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
    zid = ZID.get(ZONE_DE.get(m.name, ""), 0)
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
        bv.samples = 16
        bv.inputs["Radius"].default_value = 0.045
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        nt.links.new(bv.outputs["Normal"], d.inputs[0])
        nt.links.new(g.outputs["True Normal"], d.inputs[1])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "SUBTRACT"
        mm.inputs[0].default_value = 1.0
        nt.links.new(d.outputs["Value"], mm.inputs[1])
        nt.links.new(mm.outputs[0], em.inputs["Color"])


def cuire_donnees(tex, groupes_ecartes):
    """cartes de données (float) : id de zone, position, normale lissée, arêtes, AO.
    groupes_ecartes : groupes d'objets éloignés ENSEMBLE pendant l'AO (couvercle + ses néons ; serrure)"""
    gpu()
    SC.render.bake.margin = 10
    vl = SC.view_layers[0]
    for o in SC.objects:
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
    SC.world.light_settings.distance = 0.7
    for quoi, typ, ech in (("id", "EMIT", 1), ("pos", "EMIT", 1), ("nor", "EMIT", 1), ("bord", "EMIT", 32),
                           ("ao", "AO", 384)):                     # v4 : 2 x plus d'échantillons (plus de taches)
        t0 = time.time()
        img = bpy.data.images.new(PFX + "D_" + quoi, RES, RES, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        for m in mats:
            _passe(m, quoi, img)
        SC.cycles.samples = ech
        if quoi == "ao":
            for k, g in enumerate(groupes_ecartes):
                for o in g:
                    o.matrix_world = Matrix.Translation((0, 0, 40 + 25 * k)) @ o.matrix_world
        bpy.ops.object.bake(type=typ, margin=10, margin_type="EXTEND", use_clear=True)
        if quoi == "ao":
            for g in groupes_ecartes:
                for o in g:
                    o.matrix_world = Matrix.Identity(4)
        a = np.empty(RES * RES * 4, np.float32)
        img.pixels.foreach_get(a)
        res[quoi] = a.reshape(RES, RES, 4)
        bpy.data.images.remove(img)
        print("   bake %-5s %.1f s" % (quoi, time.time() - t0))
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


def mix(a, b, t):
    t = np.asarray(t, dtype=np.float32)
    if a.ndim == 2:
        t = t[..., None]
    return a * (1 - t) + b * t


def rampe(t, pts):
    t = np.clip(t, 0, 1)
    pos = [p for p, _ in pts]
    cols = [c01(c) for _, c in pts]
    return np.stack([np.interp(t, pos, [c[k] for c in cols]) for k in range(3)], axis=-1).astype(np.float32)


LK = np.array([-0.55, -0.50, 0.67], np.float32)
LK /= np.linalg.norm(LK)         # lumière clé peinte (haut gauche, comme les icônes)


class Toile:
    def __init__(self, P, N, B, AO):
        self.P, self.N, self.B, self.AO = P, N, B, AO
        ax = np.abs(N)
        self.dom = np.argmax(ax, axis=1)
        self.u = np.where(self.dom == 0, P[:, 1], P[:, 0])
        self.v = np.where(self.dom == 2, P[:, 1], P[:, 2])
        n = len(P)
        self.C = np.zeros((n, 3), np.float32)
        self.R = np.full(n, 0.6, np.float32)
        self.M = np.zeros(n, np.float32)
        self.H = np.zeros(n, np.float32)


def _dir_vue(az, el):
    a, e = math.radians(az), math.radians(el)
    return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)], np.float32)


HV = LK + _dir_vue(AZ, EL)
HV /= np.linalg.norm(HV)        # demi-vecteur lumière clé / vue commune (gardé pour mémoire)
# reflets peints (or, vernis) : lumière du dessus-devant, un peu à gauche. Volontairement SANS grosse composante x :
# les sangles et arches du dôme (normales dans le plan y-z) attrapent ainsi une bande de brillance nette
LS = np.array([-0.25, -0.55, 0.80], np.float32)
LS /= np.linalg.norm(LS)


def _norm(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-6)


def lumiere_peinte(T, f=1.0):
    up = T.N[:, 2]
    k = np.clip(T.N @ LK, 0, 1)
    return 0.90 + f * (0.10 * np.clip(up, 0, 1) - 0.16 * np.clip(-up, 0, 1) + 0.10 * k)


def f_laque(T, bas, haut, sommet, sombre, clair, brillant, largeur=0.33, orig=0.0, dome=False, var=0.02, rugo=0.22,
            seed=5, reflet=0.0, z0=ZB, z1=ZH, vernis=0.55, arete=0.30):
    """laque violette cartoon, v3 : larges planches bombées, joints sombres francs, arête claire ; dégradé profond
    indigo -> violet -> orchidée selon la hauteur ; chaque planche a son reflet de vernis peint (là où sa face
    bombée regarde la lumière clé) ; sur le dôme, un double reflet de fenêtre net"""
    P, N = T.P, T.N
    n = len(P)
    if dome:
        phi = np.arctan2((P[:, 2] - ZC) / HD, P[:, 1] / Y)
        bout = np.abs(N[:, 0]) > 0.6
        v = np.where(bout, P[:, 2] - orig, (phi - math.pi / 2) * (Y + HD) / 2 + largeur / 2)
        plat = np.zeros(n, bool)
        tv = np.cross(np.broadcast_to(np.array([1.0, 0, 0], np.float32), (n, 3)), N)
        tv = np.where(bout[:, None], np.array([0, 0, 1.0], np.float32), tv)
    else:
        phi = None
        bout = np.zeros(n, bool)
        v = P[:, 2] - orig
        plat = np.abs(N[:, 2]) > 0.8
        tv = np.broadcast_to(np.array([0, 0, 1.0], np.float32), (n, 3))
    t = v / largeur
    k = np.floor(t)
    f = t - k
    d = np.minimum(f, 1 - f) * largeur
    pl = (~plat).astype(np.float32)
    joint = (1 - sstep(0.009, 0.024, d)) * pl
    bombe = np.where(plat, 0.75, 1 - (2 * f - 1) ** 2)
    hp = hash2(k + 40 * bout, 3, seed)
    g = sstep(0.0, 1.0, np.clip((P[:, 2] - z0) / (z1 - z0), 0, 1))
    base = rampe(g, [(0.0, bas), (0.62, haut), (1.0, sommet)])
    b = base * (1 + (hp[:, None] - 0.5) * 2 * var)
    C = b * (0.84 + 0.22 * bombe[:, None])
    # vernis : normale « bombée » de la planche (penchée vers ses bords), reflet là où elle regarde LS
    Nb = _norm(N + tv * ((2 * f - 1) * 0.75 * pl)[:, None])
    sp = np.clip(Nb @ LS, 0, 1) ** 9 * pl
    C = mix(C, np.broadcast_to(c01(brillant), C.shape), np.clip(sp * vernis, 0, 0.8))
    # effet « bonbon laqué » : dans chaque planche, le bas plus sombre et un liseré de vernis net sous le bord haut
    fu = np.where(tv[:, 2] >= 0, f, 1 - f)                    # 0 = bord bas de la planche, 1 = bord haut
    C = C * (0.90 + 0.12 * fu)[:, None]
    bande = sstep(0.70, 0.78, fu) * (1 - sstep(0.86, 0.92, fu)) * pl
    C = mix(C, np.broadcast_to(c01(brillant), C.shape), bande * (0.16 + 0.22 * np.clip(N @ LS, 0, 1)))
    if reflet and dome:                     # double reflet de fenêtre, net, sur le devant du dôme
        r1 = 1 - sstep(0.07, 0.10, np.abs(phi - 2.05))
        r2 = 1 - sstep(0.016, 0.030, np.abs(phi - 2.27))
        r = np.clip(r1 + 0.85 * r2, 0, 1) * (~bout) * (1 - joint)
        C = mix(C, np.broadcast_to(c01(brillant), C.shape), r * reflet)
    lisere = sstep(0.022, 0.034, d) * (1 - sstep(0.040, 0.075, d)) * pl
    C = mix(C, np.broadcast_to(c01(clair), C.shape), lisere * 0.22)
    e = np.clip(T.B * 3.0, 0, 1)
    C = mix(C, np.broadcast_to(c01(clair), C.shape), e * arete)
    C = mix(C, np.broadcast_to(c01(sombre), C.shape), joint * 0.92)
    C = C * lumiere_peinte(T)[:, None]
    T.C[:] = C
    T.R[:] = rugo + 0.30 * joint - 0.06 * sp
    T.M[:] = 0.0
    T.H[:] = -0.024 * (1 - sstep(0.006, 0.032, d)) * pl - 0.005 * (1 - bombe)


def f_or(T, base=(255, 174, 18), clair=(255, 210, 62), eclat=(255, 244, 186), chaud=(240, 134, 12),
         profond=(204, 94, 4), ombre=(178, 66, 0), rugo=0.20, metal=0.20, k_horizon=0.55, k_dessus=1.0,
         k_spec=0.85, s0=0.905, s1=0.955, k_point=0.0, k_arete=0.75, k_lk=0.10):
    """v4 : or « bijou » propre, même famille que la Vault (invariant autour de la verticale : net et régulier, plus de
    taches) : or franc sur les faces droites, ciel clair dessus (k_dessus), reflet chaud dessous, fine ligne d'horizon
    ambrée juste sous l'horizontale ; reflet de studio NET (bande où la normale regarde LS, bords francs s0 -> s1) ;
    k_point : point d'éclat presque blanc des formes rondes (rivets, perles, boules) ; arêtes claires en haut-devant,
    plus chaudes en bas ; un soupçon de lumière clé peinte (k_lk) pour que les facettes se distinguent"""
    N = T.N
    nz = N[:, 2]
    C = np.repeat(c01(base)[None, :], len(nz), 0)
    C = mix(C, np.broadcast_to(c01(chaud), C.shape), sstep(-0.30, -0.85, nz))
    hz = 1 - sstep(0.05, 0.16, np.abs(nz + 0.22))
    C = mix(C, np.broadcast_to(c01(profond), C.shape), hz * k_horizon)
    C = mix(C, np.broadcast_to(c01(clair), C.shape), sstep(0.20, 0.72, nz) * k_dessus)
    C = C * (1 + k_lk * np.clip(N @ LK, -1, 1))[:, None]
    ls = N @ LS
    bande = sstep(s0, s1, ls)
    C = mix(C, np.broadcast_to(c01(eclat), C.shape), bande * k_spec)
    if k_point:
        C = mix(C, np.broadcast_to(c01((255, 253, 238)), C.shape), sstep(0.962, 0.990, ls) * k_point)
    e = np.clip(T.B * 3.0, 0, 1)
    le = np.clip(0.30 + 0.85 * ls, 0, 1)                      # arêtes : claires en haut-devant, chaudes en bas
    C = mix(C, np.broadcast_to(c01(eclat), C.shape), e * k_arete * le)
    C = mix(C, np.broadcast_to(c01(ombre), C.shape), e * 0.35 * (1 - le))
    T.C[:] = np.clip(C, 0, 1)
    T.R[:] = rugo - 0.05 * e - 0.06 * bande
    T.M[:] = metal
    T.H[:] = 0.0


def f_gemme(T, profond=(34, 4, 98), sombre=(76, 16, 182), base=(118, 44, 236), clair=(166, 98, 252),
            pale=(206, 168, 255), rugo=0.22):
    """v4 : couronne de la gemme du dôme PEINTE facette par facette (normale constante par facette : chaque facette
    a un ton franc) : violet profond -> lilas pâle selon la lumière clé, des facettes un peu plus claires ou plus
    sombres au hasard (scintillement), éclat blanc sur celles qui regardent le reflet, arêtes de cristal claires.
    (En Neon, Roblox efface toutes les facettes : la couronne peinte les garde ; le cœur en étoile reste en Neon.)"""
    N = T.N
    t = np.clip(0.36 + 0.52 * (N @ LK), 0, 1)              # (plus sombre que le cœur en Neon : l'étoile ressort)
    q = np.round(N * 9).astype(np.int64)
    hv = hash2(q[:, 0] * 31 + q[:, 1], q[:, 2], 11)
    t = np.clip(t + (hv - 0.5) * 0.34, 0, 1)
    C = rampe(t, [(0.0, profond), (0.30, sombre), (0.55, base), (0.80, clair), (1.0, pale)])
    ls = N @ LS
    C = mix(C, np.broadcast_to(c01((255, 255, 255)), C.shape), sstep(0.95, 0.985, ls) * 0.9)
    e = np.clip(T.B * 3.0, 0, 1)
    C = mix(C, np.broadcast_to(c01(clair), C.shape), e * 0.3)
    T.C[:] = C
    T.R[:] = rugo
    T.M[:] = 0.0
    T.H[:] = 0.0


def f_velours(T, base, sombre, reflet=None, bouton=None, pas=0.62, rugo=0.86):
    """velours capitonné en losanges (coussins au reflet rosé), boutons dorés aux croisements"""
    q1, q2 = (T.u + T.v) / pas, (T.u - T.v) / pas
    d1, d2 = np.abs(q1 - np.round(q1)), np.abs(q2 - np.round(q2))
    dm = np.minimum(d1, d2)
    couture = 1 - sstep(0.02, 0.07, dm)
    coussin = np.sqrt(np.clip(dm * 2, 0, 1))
    b = c01(base)[None, :] * (0.74 + 0.30 * coussin[:, None])
    if reflet is not None:
        b = mix(b, np.broadcast_to(c01(reflet), b.shape), sstep(0.55, 1.0, coussin) * 0.35)
    T.C[:] = mix(b, np.broadcast_to(c01(sombre), b.shape), couture * 0.7)
    T.R[:] = rugo
    T.M[:] = 0.0
    T.H[:] = 0.035 * coussin
    if bouton is not None:
        rb = np.hypot(d1, d2)
        bt = 1 - sstep(0.07, 0.1, rb)
        cb = mix(np.broadcast_to(c01(bouton), T.C.shape), np.broadcast_to(c01((255, 246, 190)), T.C.shape),
                 (1 - sstep(0.0, 0.05, rb)) * 0.7)
        T.C[:] = mix(T.C, cb, bt)
        T.M[:] = 0.2 * bt
        T.R[:] = T.R * (1 - bt) + 0.3 * bt
        T.H[:] = T.H * (1 - bt) + 0.04 * bt


# ------------------------------------------------------------------------- motifs (filets, étoile incrustée)
def _filet(T, masque, dist, largeur=0.015, force=0.55, sombre=(150, 58, 0)):
    """filet gravé : trait sombre net + petit creux (carte de normales) là où dist ~ 0"""
    gv = (1 - sstep(largeur * 0.55, largeur * 1.6, dist)) * masque
    T.C[:] = mix(T.C, np.broadcast_to(c01(sombre), T.C.shape) * 0.5 + T.C * 0.5, gv * force)
    T.H[:] = T.H - 0.010 * gv
    T.R[:] = T.R + 0.10 * gv


def motif_filets(T):
    """filets gravés sur les sangles et les ceintures d'or (deux traits parallèles aux bords)"""
    P, N = T.P, T.N
    ax_, ay, z = np.abs(P[:, 0]), np.abs(P[:, 1]), P[:, 2]
    dxs = np.abs(ax_ - XS)
    # sangles du corps (faces avant / arrière)
    m1 = (np.abs(N[:, 1]) > 0.9) & (np.abs(ay - (Y + 0.09)) < 0.012) & (dxs < 0.165) & (z < ZH)
    # sangles du couvercle (dessus bombé + chutes avant / arrière)
    surf_ceinture = (np.abs(ay - (Y + E1)) < 0.01) | (np.abs(ax_ - (X + E1)) < 0.01)
    m2 = (dxs < 0.165) & (z > ZL - 0.01) & (np.abs(N[:, 0]) < 0.35) & ~surf_ceinture & \
        ~((np.abs(N[:, 2]) > 0.9) & (z < ZL + 0.3))
    _filet(T, (m1 | m2).astype(np.float32), np.abs(dxs - 0.108))
    # ceintures (bas et haut du corps, bas du couvercle)
    mc = (np.abs(N[:, 2]) < 0.35) & surf_ceinture
    for z0, z1 in ((ZB - 0.02, ZB + 0.30), (ZH - 0.27, ZH), (ZL, ZL + 0.25)):
        m = mc & (z > z0) & (z < z1)
        _filet(T, m.astype(np.float32), np.minimum(np.abs(z - (z0 + 0.068)), np.abs(z - (z1 - 0.068))))


def sd_etoile5(px, py, r, rf):
    """distance signée à une étoile à 5 branches (pointe vers +y) ; < 0 dedans"""
    k1x, k1y = 0.809016994375, -0.587785252292
    k2x, k2y = -k1x, k1y
    px = np.abs(px)
    d = np.maximum(k1x * px + k1y * py, 0)
    px, py = px - 2 * d * k1x, py - 2 * d * k1y
    d = np.maximum(k2x * px + k2y * py, 0)
    px, py = px - 2 * d * k2x, py - 2 * d * k2y
    px = np.abs(px)
    py = py - r
    bax, bay = rf * (-k1y), rf * k1x - 1.0
    h = np.clip((px * bax + py * bay) / (bax * bax + bay * bay), 0, r)
    dx, dy = px - bax * h, py - bay * h
    return np.sqrt(dx * dx + dy * dy) * np.sign(py * bax - px * bay)


Z_EMBLEME = (ZB + 0.30 + ZH - 0.27) / 2
L2 = np.array([-0.55, 0.83], np.float32)
L2 /= np.linalg.norm(L2)                       # lumière des motifs peints (en haut à gauche, dans le plan du motif)
RAMPE_OR = [(0.0, (150, 52, 0)), (0.25, (214, 104, 0)), (0.45, (246, 150, 6)), (0.62, (255, 184, 24)),
            (0.80, (255, 214, 70)), (1.0, (255, 242, 170))]


def _tons_facettes(r, rf):
    """étoile à 5 branches en relief : ton (0..1) de chacune de ses 10 facettes (2 par branche), d'après la normale
    de son bord extérieur et la lumière L2"""
    lums = []
    for j in range(10):
        k = j // 2
        a_t = math.radians(90 + 72 * k + (72 if j % 2 else 0))
        a_v = math.radians(90 + 72 * k + 36)
        tp = np.array([math.cos(a_t), math.sin(a_t)]) * r
        vp = np.array([math.cos(a_v), math.sin(a_v)]) * r * rf
        d = vp - tp
        nn = np.array([d[1], -d[0]])
        nn /= np.linalg.norm(nn)
        if nn @ (tp + vp) < 0:
            nn = -nn
        lums.append(0.5 + 0.5 * float(nn @ L2))
    return np.array(lums, np.float32)


def ton_etoile(u, v, r, rf, aa):
    """ton (0..1) de la facette sous chaque point, fondu sur ~1 px à la crête entre deux facettes (pas d'escalier)"""
    lums = _tons_facettes(r, rf)
    rel = np.mod(np.arctan2(v, u) - math.pi / 2, 2 * math.pi) / (math.pi / 5)
    idx = np.clip(np.floor(rel).astype(np.int64), 0, 9)
    f = rel - idx
    voisin = np.where(f < 0.5, (idx - 1) % 10, (idx + 1) % 10)
    dist = np.hypot(u, v) * np.sin(np.minimum(f, 1 - f) * math.pi / 5)
    w = 0.5 * (1 - sstep(0.0, aa, dist))
    return lums[idx] * (1 - w) + lums[voisin] * w


def motif_embleme(T):
    """v4 : étoile de shérif d'or incrustée dans la laque (flancs et dos du coffre), NETTE : 10 facettes à 2 tons
    (une étoile en relief, lumière en haut à gauche), 5 boules aux pointes, anneau d'or à filet gravé, cerne violet
    sombre fin et régulier, petite ombre portée en bas à droite (relief). L'îlot UV du motif a 1,8 x plus de place."""
    P, N = T.P, T.N
    flanc = (np.abs(N[:, 0]) > 0.85) & (np.abs(np.abs(P[:, 0]) - X) < 0.012)
    dos = (N[:, 1] > 0.85) & (np.abs(P[:, 1] - Y) < 0.012)
    sel = np.where(flanc | dos)[0]
    if len(sel) == 0:
        return
    u = np.where(flanc[sel], P[sel, 1] * np.sign(P[sel, 0]), -P[sel, 0])
    v = P[sel, 2] - Z_EMBLEME
    r_et, rf, aa = 0.30, 0.46, 0.0065
    R1, R2 = 0.392, 0.438                                     # anneau
    sd = sd_etoile5(u, v, r_et, rf)
    rr = np.hypot(u, v)
    etoile = 1 - sstep(-aa, aa, sd)
    anneau = sstep(R1 - aa, R1 + aa, rr) * (1 - sstep(R2 - aa, R2 + aa, rr))
    boules = np.zeros(len(sel), np.float32)
    bl = np.zeros(len(sel), np.float32)
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5
        du, dv = u - (r_et + 0.012) * math.cos(a), v - (r_et + 0.012) * math.sin(a)
        d = np.hypot(du, dv)
        b = 1 - sstep(0.046 - aa, 0.046 + aa, d)
        boules = np.maximum(boules, b)
        lb = np.clip(0.5 + 0.5 * (du * L2[0] + dv * L2[1]) / 0.046, 0, 1)
        bl = np.where(b > 0.01, lb, bl)
    m = np.clip(np.maximum(np.maximum(etoile, anneau), boules), 0, 1)
    t_et = 0.36 + 0.56 * ton_etoile(u, v, r_et, rf, aa * 1.5)
    t_an = 0.56 + 0.30 * np.clip(v / R2, -1, 1)
    t = np.where(boules > 0.5, 0.50 + 0.46 * bl, np.where(etoile > 0.5, t_et, t_an))
    cor = rampe(t, RAMPE_OR)
    # filet gravé au milieu de l'anneau, point d'éclat sur les boules
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5
        cx, cy = (r_et + 0.012) * math.cos(a) - 0.016, (r_et + 0.012) * math.sin(a) + 0.018
        g = 1 - sstep(0.008, 0.016, np.hypot(u - cx, v - cy))
        cor = mix(cor, np.broadcast_to(c01((255, 252, 226)), cor.shape), g * 0.9)
    # ombre portée (en bas à droite) sur la laque autour du motif
    sd_o = sd_etoile5(u - 0.014, v + 0.016, r_et, rf)
    rr_o = np.hypot(u - 0.014, v + 0.016)
    ombre = np.maximum(1 - sstep(-aa, aa * 2, sd_o), sstep(R1 - aa, R1 + aa, rr_o) * (1 - sstep(R2 - aa, R2 + aa, rr_o)))
    C = T.C[sel] * (1 - 0.38 * (ombre * (1 - m))[:, None])
    C = mix(C, cor, m)
    # cerne violet sombre régulier (bords de l'étoile, de l'anneau, des boules)
    cerne = np.maximum(1 - sstep(0.0035, 0.0085, np.abs(sd)),
                       np.maximum(1 - sstep(0.0035, 0.0085, np.abs(rr - R1)), 1 - sstep(0.0035, 0.0085, np.abs(rr - R2))))
    cerne = np.where(boules > 0.02, np.maximum(cerne * (1 - boules), 0), cerne)
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5
        d = np.hypot(u - (r_et + 0.012) * math.cos(a), v - (r_et + 0.012) * math.sin(a))
        cerne = np.maximum(cerne, 1 - sstep(0.0035, 0.0085, np.abs(d - 0.046)))
    C = mix(C, np.broadcast_to(c01((40, 8, 84)), C.shape), np.clip(cerne, 0, 1) * 0.8)
    T.C[sel] = C
    T.H[sel] = T.H[sel] * (1 - m) + 0.012 * m + 0.010 * etoile * np.clip(-sd / 0.06, 0, 1) + 0.006 * boules
    T.R[sel] = T.R[sel] * (1 - m) + 0.18 * m
    T.M[sel] = T.M[sel] * (1 - m) + 0.18 * m


def motif_moyeu(T):
    """v4 : filet gravé autour du trou de serrure (face avant du moyeu)"""
    P, N = T.P, T.N
    u, v = P[:, 0], P[:, 2] - Z_ETOILE
    devant = sstep(-0.5, -0.85, N[:, 1])
    g = (1 - sstep(0.007, 0.013, np.abs(np.hypot(u, v) - 0.142))) * devant
    T.C[:] = mix(T.C, np.broadcast_to(c01((176, 74, 0)), T.C.shape), g * 0.8)
    T.H[:] = T.H - 0.008 * g


def f_uni(T, base, rugo=0.7, metal=0.0):
    T.C[:] = c01(base)[None, :]
    T.R[:] = rugo
    T.M[:] = metal
    T.H[:] = 0.0


def specs_peinture():
    violet_s, violet_c, vernis = (40, 8, 86), (220, 172, 255), (230, 200, 255)
    ao_or = (176, 64, 0)
    return {
        "Violet": dict(f=f_laque, bas=(58, 14, 146), haut=(120, 40, 234), sommet=(146, 62, 252), sombre=violet_s,
                       clair=violet_c, brillant=vernis, largeur=0.33, orig=ZB + 0.30, ao=0.45, degrade=0.0,
                       motifs=[motif_embleme]),
        "Violet_Dome": dict(f=f_laque, bas=(92, 26, 204), haut=(132, 50, 246), sommet=(152, 66, 255),
                            sombre=violet_s, clair=violet_c, brillant=vernis, largeur=0.47, orig=ZL, dome=True,
                            reflet=0.48, vernis=0.45, ao=0.45, seed=8, z0=ZL, z1=ZC + HD, degrade=0.0),
        "Trou": dict(f=f_uni, base=(34, 8, 58), rugo=0.85, ao=0.0, degrade=0.0),
        "Dessous": dict(f=f_uni, base=(50, 18, 88), rugo=0.8, ao=0.3),
        "Dessous_C": dict(f=f_velours, base=(134, 58, 214), sombre=(54, 16, 104), reflet=(206, 140, 255),
                          bouton=(255, 204, 80), degrade=0.0, ao=0.2),
        "Interieur": dict(f=f_velours, base=(122, 48, 200), sombre=(46, 12, 90), reflet=(196, 128, 255),
                          bouton=(255, 204, 80), degrade=0.0, ao=0.35),
        # v4 : or « bijou » propre (voir f_or) ; occlusion teintée vers un orange profond
        "Or": dict(f=f_or, ao=0.34, teinte_ao=ao_or, degrade=0.10, motifs=[motif_filets]),
        "Or_Fonce": dict(f=f_or, base=(248, 156, 12), clair=(255, 196, 50), chaud=(226, 112, 6), profond=(190, 80, 0),
                         k_spec=0.6, ao=0.40, teinte_ao=ao_or),
        "Or_Rivet": dict(f=f_or, base=(255, 182, 26), clair=(255, 220, 86), k_point=0.95, s0=0.84, s1=0.93,
                         k_spec=0.7, k_arete=0.2, ao=0.20, teinte_ao=ao_or),
        "Or_Perle": dict(f=f_or, base=(255, 184, 30), clair=(255, 222, 92), k_point=1.0, s0=0.84, s1=0.93,
                         k_spec=0.7, k_arete=0.15, ao=0.15, teinte_ao=ao_or),
        "Or_Rosette": dict(f=f_or, base=(255, 180, 22), k_spec=0.9, k_arete=0.85, k_lk=0.16, ao=0.20, teinte_ao=ao_or),
        "Or_Etoile": dict(f=f_or, k_arete=0.9, k_spec=0.9, k_lk=0.30, ao=0.25, teinte_ao=ao_or),
        "Or_Serrure": dict(f=f_or, k_point=0.6, s0=0.86, s1=0.94, ao=0.25, teinte_ao=ao_or, motifs=[motif_moyeu]),
        "Gemme": dict(f=f_gemme, ao=0.12, degrade=0.0),
    }


def peindre(D, specs, tex_s, hauteur_totale):
    Z = np.rint(D["id"][..., 0] * 255).astype(np.int32)
    P = (D["pos"][..., :3] - 0.5) * ECH
    N = D["nor"][..., :3] * 2 - 1
    N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-6)
    B = D["bord"][..., 0]
    AO = np.clip(D["ao"][..., 0], 0, 1)
    valide = Z > 0
    AO = flou_continu(AO, P, valide, tex_s, 3)
    B = flou_continu(B, P, valide, tex_s, 1)
    C = np.zeros((RES, RES, 3), np.float32)
    R = np.full((RES, RES), 0.6, np.float32)
    M = np.zeros((RES, RES), np.float32)
    H = np.zeros((RES, RES), np.float32)
    nom_de = {i: z for z, i in ZID.items()}
    for zid in np.unique(Z[valide]):
        z = nom_de.get(int(zid))
        sp = dict(specs.get(z, {"f": f_uni, "base": (255, 0, 255)}))
        msk = Z == zid
        T = Toile(P[msk], N[msk], B[msk], AO[msk])
        fn = sp.pop("f")
        aof = sp.pop("ao", 0.5)
        motifs = sp.pop("motifs", [])
        degrade = sp.pop("degrade", 0.10)
        teinte_ao = sp.pop("teinte_ao", None)
        fn(T, **sp)
        for mf in motifs:
            mf(T)
        g = 1 - degrade + degrade * np.clip(T.P[:, 2] / hauteur_totale, 0, 1)
        fac = g * (1 - aof + aof * T.AO)
        if teinte_ao is None:
            T.C *= fac[:, None]
        else:                       # occlusion teintée (or : vers un orange profond, jamais vers le gris)
            T.C = mix(np.broadcast_to(c01(teinte_ao), T.C.shape) * T.C.max(axis=1, keepdims=True), T.C, fac)
        C[msk], R[msk], M[msk], H[msk] = T.C, T.R, T.M, T.H
    Nrm = normale_depuis_hauteur(H, P, valide, tex_s)
    C, R, M, Nrm = [dilater(x, valide, 24) for x in (C, R[..., None], M[..., None], Nrm)]
    return np.clip(C, 0, 1), np.clip(R[..., 0], 0.04, 1), np.clip(M[..., 0], 0, 1), Nrm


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


def sauver_png(chemin, rgb, srgb=True, alpha=None):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new(PFX + "tmp_png", w, h, alpha=alpha is not None, float_buffer=False)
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
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)


def mat_cuit():
    m = bpy.data.materials.new(PFX + "Caisse")
    nt = m.node_tree
    b = bsdf(m)

    def tex(suffixe, nc):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(DOSSIER, "%s_%s.png" % (ID, suffixe)), check_existing=False)
        t.image.name = PFX + suffixe
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t
    nt.links.new(tex("Couleur", False).outputs[0], b.inputs["Base Color"])
    nt.links.new(tex("Metal", True).outputs[0], b.inputs["Metallic"])
    nt.links.new(tex("Rugosite", True).outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normale", True).outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


# =====================================================================================================  CHARNIÈRE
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
        return d.length < cfg["rayon_charniere"] + 0.14
    fixes = [o for n, o in objs.items() if not n.startswith("Marqueur") and suit(n) == "Corps"]
    mobiles = [o for n, o in objs.items() if not n.startswith("Marqueur") and suit(n) == "Couvercle"]
    t_fixe = bvh(fixes, exclure=pres_axe)
    dernier = 0
    for ang in range(5, 181, 5):
        if t_fixe.overlap(bvh(mobiles, M=mat_ouverture(cfg, ang), exclure=pres_axe)):
            break
        dernier = ang
    return dernier


# =====================================================================================================  RENDUS
def boite_englobante(objs):
    pts = []
    for o in objs:
        for v in o.data.vertices:
            pts.append(o.matrix_world @ v.co)
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs))), pts


def dir_cam(az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def camera_auto(direction, lens, remplir, res, objs, vise_decal=(0, 0, 0)):
    SC.render.resolution_x, SC.render.resolution_y = res
    SC.render.resolution_percentage = 100
    for o in list(COL.objects):
        if o.name.startswith(PFX + "Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new(PFX + "Cam")
    cd.lens = lens
    cd.sensor_fit = "AUTO"
    cam = lier(bpy.data.objects.new(PFX + "Cam", cd))
    SC.camera = cam
    mn, mx, pts = boite_englobante(objs)
    c = (mn + mx) / 2 + Vector(vise_decal)
    d = Vector(direction).normalized()
    dist = (mx - mn).length * lens / 30.0
    cd.clip_start, cd.clip_end = 0.05, 500
    for it in range(10):
        cam.location = c + d * dist
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        SC.view_layers[0].update()
        pr = [world_to_camera_view(SC, cam, p) for p in pts]
        x0, x1 = min(p.x for p in pr), max(p.x for p in pr)
        y0, y1 = min(p.y for p in pr), max(p.y for p in pr)
        cx, cy = (x0 + x1) / 2 - 0.5, (y0 + y1) / 2 - 0.5
        asp = res[1] / res[0]
        cd.shift_x += cx * (1.0 if res[0] >= res[1] else res[0] / res[1])
        cd.shift_y += cy * (asp if res[0] >= res[1] else 1.0)
        k = max((x1 - x0) / remplir[0], (y1 - y0) / remplir[1])
        dist *= 0.35 + 0.65 * k
    return cam


def camera_libre(pos, vise, lens, res, ouverture=None, focus=None):
    SC.render.resolution_x, SC.render.resolution_y = res
    for o in list(COL.objects):
        if o.name.startswith(PFX + "Cam"):
            bpy.data.objects.remove(o, do_unlink=True)
    cd = bpy.data.cameras.new(PFX + "Cam")
    cd.lens = lens
    cd.clip_start, cd.clip_end = 0.05, 500
    cam = lier(bpy.data.objects.new(PFX + "Cam", cd))
    cam.location = pos
    cam.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if ouverture:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = ouverture
        cd.dof.focus_distance = (Vector(focus) - Vector(pos)).length
    SC.camera = cam
    return cam


def lampe(nom, pos, vise, energie, taille, couleur=(1, 1, 1), typ="AREA"):
    d = bpy.data.lights.new(PFX + "Studio_" + nom, typ)
    d.energy = energie
    d.color = couleur
    if typ == "AREA":
        d.size = taille
        d.shape = "DISK"
    elif typ == "SUN":
        d.angle = math.radians(taille)
    else:
        d.shadow_soft_size = taille
    o = lier(bpy.data.objects.new(PFX + "Studio_" + nom, d))
    o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def pos_rel(c, droite, haut, vers_cam, dist, az=AZ, el=EL):
    """position autour de c dans le repère de la caméra commune (droite, haut, vers la caméra)"""
    f = dir_cam(az, el)                              # du centre vers la caméra
    r = Vector((-f.y, f.x, 0)).normalized()          # droite de l'image
    u = r.cross(-f).normalized()                     # haut de l'image
    d = (r * droite + u * haut + f * vers_cam).normalized()
    return c + d * dist


def monde_degrade(bas, haut, force=1.0, p0=0.40, p1=0.75):
    w = SC.world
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
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = p0, p1
    ramp.color_ramp.elements[0].color = lin(bas)
    ramp.color_ramp.elements[1].color = lin(haut)
    nt.links.new(ramp.outputs[0], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = force


def monde_uni(c, force):
    nt = SC.world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = lin(c)
    bg.inputs["Strength"].default_value = force
    nt.links.new(bg.outputs[0], out.inputs[0])


def nettoyer_studio():
    for o in list(COL.objects):
        if o.name.startswith((PFX + "Studio_", PFX + "Lueur")):
            bpy.data.objects.remove(o, do_unlink=True)


def sol_ombre():
    """sol invisible qui ne garde que l'ombre de la caisse (composée ensuite sur le fond peint)"""
    bm = bm_boite(-80, 80, -80, 80, -0.02, 0.0)
    me = bpy.data.meshes.new(PFX + "Studio_SolOmbre")
    bm.to_mesh(me)
    bm.free()
    o = lier(bpy.data.objects.new(PFX + "Studio_SolOmbre", me))
    o.is_shadow_catcher = True
    return o


def regler_rendu(ech, transparent=False):
    dev = gpu()
    SC.cycles.samples = ech
    SC.cycles.use_denoising = True
    try:
        SC.cycles.denoiser = "OPTIX" if dev == "OPTIX" else "OPENIMAGEDENOISE"
    except TypeError:
        pass
    SC.cycles.max_bounces = 8
    SC.cycles.sample_clamp_indirect = 4.0
    SC.view_settings.view_transform = "Standard"
    SC.view_settings.look = "None"
    SC.view_settings.exposure = 0.0
    SC.render.film_transparent = transparent
    SC.render.image_settings.file_format = "PNG"
    SC.render.image_settings.color_mode = "RGBA" if transparent else "RGB"


def neons(objs, couleur, force):
    for n, o in objs.items():
        if n.startswith("Neon_"):
            f = force * (0.6 if n == "Neon_Gemmes_C" else 1.0)
            m = mat_neon("NeonRendu_" + n, couleur, f)
            o.data.materials.clear()
            o.data.materials.append(m)


def sol_plat(couleur, grille=None, rugo=0.6, pas=2.0):
    bm = bm_boite(-150, 150, -150, 150, -0.02, 0.0)
    me = bpy.data.meshes.new(PFX + "Studio_Sol")
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new(PFX + "Studio_Sol")
    b = bsdf(m)
    b.inputs["Base Color"].default_value = lin(couleur)
    b.inputs["Roughness"].default_value = rugo
    if grille:
        nt = m.node_tree
        br = nt.nodes.new("ShaderNodeTexBrick")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
        br.offset = 0.0
        br.squash = 1.0
        br.inputs["Color1"].default_value = lin(couleur)
        br.inputs["Color2"].default_value = lin(couleur)
        br.inputs["Mortar"].default_value = lin(grille)
        br.inputs["Scale"].default_value = 1.0 / pas
        br.inputs["Mortar Size"].default_value = 0.022
        br.inputs["Mortar Smooth"].default_value = 0.2
        br.inputs["Brick Width"].default_value = 1.0
        br.inputs["Row Height"].default_value = 1.0
        br.inputs["Bias"].default_value = 0.0
        nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    me.materials.append(m)
    return lier(bpy.data.objects.new(PFX + "Studio_Sol", me))


def compo(bloom):
    """halo léger sur les néons (Glare « Bloom », seuil haut : seuls les néons bavent)"""
    SC.render.use_compositing = bool(bloom)
    if not bloom:
        return
    ng = bpy.data.node_groups.get(PFX + "Compo")
    if ng is None:
        ng = bpy.data.node_groups.new(PFX + "Compo", "CompositorNodeTree")
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        out = ng.nodes.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        ng.links.new(rl.outputs["Image"], gl.inputs["Image"])
        ng.links.new(gl.outputs["Image"], out.inputs[0])
    gl = next(n for n in ng.nodes if n.bl_idname == "CompositorNodeGlare")
    gl.inputs["Type"].default_value = "Bloom"
    gl.inputs["Threshold"].default_value = 1.0
    gl.inputs["Strength"].default_value = bloom
    SC.compositing_node_group = ng


def studio(ambiance, visibles):
    nettoyer_studio()
    mn, mx, _ = boite_englobante(visibles)
    c = (mn + mx) / 2
    if ambiance == "clair":            # studio clair et saturé façon Arène
        monde_degrade((172, 198, 252), (78, 128, 240), 0.7)
        sol_ombre()
        lampe("Cle", pos_rel(c, -0.75, 0.9, 0.5, 10), c, 2500, 6.0, (1.0, 0.96, 0.9))
        lampe("Appoint", pos_rel(c, 0.9, 0.3, 0.7, 10), c, 420, 8.0, (0.92, 0.95, 1.0))
        lampe("Contour", pos_rel(c, 0.85, 0.6, -0.7, 9), c, 2800, 4.0, (0.75, 0.85, 1.0))
        lampe("Dessus", c + Vector((0, 0, 9)), c, 250, 9.0)
        SC.view_settings.exposure = -0.4
        compo(0)
    elif ambiance == "sombre":         # fond de l'écran d'ouverture
        monde_degrade((12, 10, 24), (34, 26, 60), 0.6)
        sol_ombre()
        lampe("Cle", pos_rel(c, -0.7, 1.1, 0.45, 10), c, 2900, 6.0, (1.0, 0.96, 0.9))
        lampe("Appoint", pos_rel(c, 0.9, 0.6, 0.6, 10), c, 900, 8.0, (0.85, 0.82, 1.0))
        lampe("Contour", pos_rel(c, 0.85, 0.7, -0.7, 9), c, 4000, 4.0, (0.72, 0.80, 1.0))
        lampe("Contour2", pos_rel(c, -0.9, 0.6, -0.7, 9), c, 2400, 4.0, (0.85, 0.6, 1.0))
        lampe("Dessus", c + Vector((0, 0, 9)), c, 350, 9.0)
        SC.view_settings.exposure = -0.3
        compo(0)
    elif ambiance == "lobby":          # soleil franc, ciel clair, sol blanc-bleu quadrillé
        monde_degrade((214, 230, 252), (92, 156, 242), 0.9, 0.48, 0.62)
        sol_plat((226, 234, 250), grille=(150, 180, 232), rugo=0.65, pas=2.0)
        lampe("Soleil", c + Vector((-6, -5, 9)), c, 4.0, 2.0, (1.0, 0.97, 0.9), typ="SUN")
        SC.view_settings.exposure = -0.25
        compo(0.3)
    elif ambiance == "icone":
        monde_uni((96, 104, 124), 0.45)
        lampe("Cle", pos_rel(c, -0.75, 0.85, 0.55, 10), c, 2200, 6.0, (1.0, 0.96, 0.9))
        lampe("Appoint", pos_rel(c, 0.9, 0.2, 0.8, 10), c, 650, 8.0, (0.95, 0.96, 1.0))
        lampe("Contour", pos_rel(c, 0.85, 0.5, -0.75, 9), c, 3600, 4.0, (0.70, 0.82, 1.0))
        SC.view_settings.exposure = -0.25
        compo(0)


# --- composition (numpy) : même fond peint que les autres caisses de la famille
FOND_CLAIR = dict(haut=(104, 170, 255), bas=(224, 236, 255), lueur=((255, 255, 255), 0.6), centre=(0.5, 0.52),
                  rayon=0.7)
FOND_SOMBRE = dict(haut=(18, 16, 36), bas=(44, 38, 74), centre=(0.5, 0.5), rayon=0.6)


def fond_degrade(h, w, haut, bas, lueur=None, centre=(0.5, 0.45), rayon=0.55):
    """image de haut en bas (ligne 0 = haut)"""
    yy = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    img = c01(haut)[None, None, :] * (1 - yy) + c01(bas)[None, None, :] * yy
    img = np.broadcast_to(img, (h, w, 3)).copy()
    if lueur is not None:
        Y_, X_ = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot((X_ / w - centre[0]) * (w / h), Y_ / h - centre[1]) / rayon
        k = np.clip(1 - d, 0, 1) ** 1.6
        img = img * (1 - k[..., None] * lueur[1]) + c01(lueur[0])[None, None, :] * (k[..., None] * lueur[1])
    return img


def fond_clair(h=1080, w=1920):
    f = FOND_CLAIR
    return fond_degrade(h, w, f["haut"], f["bas"], lueur=f["lueur"], centre=f["centre"], rayon=f["rayon"])


def fond_sombre(couleur, force, centre=(0.5, 0.5), h=1080, w=1920):
    f = FOND_SOMBRE
    return fond_degrade(h, w, f["haut"], f["bas"], lueur=(couleur, force), centre=centre, rayon=f["rayon"])


def flou_boite(a, r, axe):
    if r < 1:
        return a
    c = np.cumsum(a, axis=axe, dtype=np.float64)
    n = a.shape[axe]
    idx = np.arange(n)
    hi = np.clip(idx + r, 0, n - 1)
    lo = idx - r - 1
    forme = [-1 if i == axe else 1 for i in range(a.ndim)]
    s_hi = np.take(c, hi, axis=axe)
    s_lo = np.where((lo >= 0).reshape(forme), np.take(c, np.clip(lo, 0, n - 1), axis=axe), 0)
    cnt = (hi - np.maximum(lo, -1)).reshape(forme)
    return ((s_hi - s_lo) / cnt).astype(np.float32)


def flou(a, r):
    for _ in range(3):
        a = flou_boite(flou_boite(a, r, 0), r, 1)
    return a


def halo(rgb, seuil=0.93, force=0.55, r=18):
    """lueur douce autour des zones très claires (néons, gemmes)"""
    h, w, _ = rgb.shape
    br = rgb * sstep(seuil, 1.0, rgb.max(axis=-1))[..., None]
    k = 4
    hh, ww = h // k, w // k
    petit = br[:hh * k, :ww * k].reshape(hh, k, ww, k, 3).mean(axis=(1, 3))
    petit = flou(petit, max(1, r // k))
    out = rgb.copy()
    out[:hh * k, :ww * k] += np.repeat(np.repeat(petit, k, 0), k, 1) * force
    return np.clip(out, 0, 1)


def faisceau_2d(rgb, xc, yc, w, couleur, force=0.5):
    """lumière qui jaillit de la caisse ouverte : colonne douce qui s'évase et s'efface vers le haut"""
    h, wi, _ = rgb.shape
    Y_, X_ = np.mgrid[0:h, 0:wi].astype(np.float32)
    t = np.clip((yc - Y_) / max(yc, 1), 0, 1)
    larg = w * (1 + 0.6 * t)
    k = np.exp(-((X_ - xc) / larg) ** 2 * 2.2) * (1 - t) ** 1.6 * (Y_ < yc)
    k *= sstep(0.0, 0.08, t)
    return np.clip(rgb + k[..., None] * c01(couleur)[None, None, :] * force, 0, 1)


def rendre_compose(nom, fond, visibles, lueur=0.0, teinte=(96, 120, 190), force_ombre=0.62, jaillit=None):
    """2 passes : la caisse seule (fond transparent), puis l'ombre seule sur le sol (caisse invisible à la
    caméra) ; composition sur le fond peint, ombre teintée (jamais un aplat gris)"""
    sol = bpy.data.objects[PFX + "Studio_SolOmbre"]
    sol.hide_render = True
    brut = rendre("_brut.png")
    sol.hide_render = False
    ech = SC.cycles.samples
    SC.cycles.samples = 16 if RAPIDE else 48
    for o in visibles:
        o.visible_camera = False
    ombre = rendre("_ombre.png")
    for o in visibles:
        o.visible_camera = True
    SC.cycles.samples = ech
    a = lire_png(brut)[::-1]                          # lignes de haut en bas
    sh = np.clip(lire_png(ombre)[::-1][..., 3] * force_ombre, 0, 1)[..., None]
    img = fond * (1 - sh) + fond * c01(teinte)[None, None, :] * sh
    rgb = a[..., :3] * a[..., 3:4] + img * (1 - a[..., 3:4])
    if jaillit is not None:
        rgb = faisceau_2d(rgb, *jaillit)
    if lueur > 0:
        rgb = halo(rgb, force=lueur)
    chemin = os.path.join(DOSSIER, "rendus", nom)
    sauver_png(chemin, rgb[::-1], True)
    os.remove(brut)
    os.remove(ombre)
    print("   composé -> %s" % chemin)
    return chemin


def rendre(nom):
    chemin = os.path.join(DOSSIER, "rendus", nom)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    SC.render.filepath = chemin
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("   rendu %.1f s -> %s" % (time.time() - t0, chemin))
    return chemin


def poser_couvercle(objs, cfg, angle):
    M = mat_ouverture(cfg, angle)
    for n, o in objs.items():
        if not n.startswith("Marqueur") and suit(n) == "Couvercle":
            o.matrix_world = M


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


def icone_contour(source, cible, contour_512=12.0):
    """rendu 1024 transparent -> contour ENCRE (12 px à 512) -> réduction 2x (moyenne prémultipliée)"""
    a = lire_png(source)
    rgb, al = a[..., :3], a[..., 3]
    R = contour_512 * 2
    dist = distance(al > 0.5, R + 1)
    oa = np.clip(R + 0.5 - dist, 0, 1)
    oc = c01(ENCRE)[None, None, :]
    fa = al + oa * (1 - al)
    frgb = (rgb * al[..., None] + oc * (oa * (1 - al))[..., None]) / np.maximum(fa[..., None], 1e-6)
    h, w = al.shape
    pm = (frgb * fa[..., None]).reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
    aa = fa.reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3))
    col = pm / np.maximum(aa[..., None], 1e-6)
    col[aa < 1e-4] = 0
    sauver_png(cible, col, True, aa)


def comparaison(v4, cible):
    """v3 (gauche) | v4 (droite), 960 x 540 chacune, même cadrage, même studio (le rendu vitrine de la v3 a été fait
    par le même code de studio et la même caméra automatique)"""
    imgs = []
    for p in (V3_VITRINE, v4):
        a = lire_png(p)[..., :3]
        h, w = a.shape[:2]
        a = a[: h - h % 2, : w - w % 2].reshape(h // 2, 2, w // 2, 2, 3).mean(axis=(1, 3))
        imgs.append(a)
    sep = np.full((imgs[0].shape[0], 8, 3), 0.12, np.float32)
    sauver_png(cible, np.concatenate([imgs[0], sep, imgs[1]], axis=1), True)


def cacher(objs, noms, cache=True):
    for n in noms:
        if n in objs:
            objs[n].hide_render = cache


def rendu_studio_skill(objs):
    """rendu « héros » avec le studio de la skill blender-armes (studio sombre, sol brillant, éclairage 4 points)"""
    sk = r"C:\Users\User\.claude\skills\blender-armes\scripts\studio_rendu.py"
    if not (HEADLESS and os.path.exists(sk)):
        return
    G = {"__name__": "studio"}
    exec(compile(open(sk, encoding="utf-8").read(), sk, "exec"), G)
    nettoyer_studio()
    neons(objs, ACCENT, 1.6)
    G["studio"](cibles=[o.name for n, o in objs.items() if not n.startswith("Marqueur")], ambiance="studio",
                exposition=-0.6)
    G["moteur"]("CYCLES", 24 if RAPIDE else 128)
    SC.view_settings.view_transform = "Standard"
    G["camera"]("hero", (1920, 1080))
    SC.camera.data.lens = 70
    compo(0.35)
    rendre("studio_hero.png")
    G["demonter"]()


def rendus(objs, cfg):
    vis = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    ech = 24 if RAPIDE else 128
    W, H = 1920, 1080

    def faire(nom):
        return SEULEMENT is None or nom in SEULEMENT.split(",")
    # --- vitrine claire + sombre (même cadrage, caméra commune 3/4 gauche), fond peint commun à la famille
    if faire("vitrine") or faire("sombre"):
        regler_rendu(ech, transparent=True)
        camera_auto(dir_cam(AZ, EL + 4), 50, (0.56, 0.74), (W, H), vis)
    if faire("vitrine"):
        neons(objs, ACCENT, 1.4)
        studio("clair", vis)
        v4 = rendre_compose("vitrine.png", fond_clair(), vis, lueur=0.15)
        comparaison(v4, os.path.join(DOSSIER, "rendus", "comparaison_v3_v4.png"))
    if faire("sombre"):
        studio("sombre", vis)
        neons(objs, ACCENT, 2.0)
        rendre_compose("vitrine_sombre.png", fond_sombre(ACCENT, 0.16), vis, lueur=0.4, teinte=(10, 8, 20),
                       force_ombre=0.7)
    # --- ouverte : couvercle à 110°, serrure (moyeu + étoile) partie, néons d'une rareté (LEGENDARY), lumière
    if faire("ouverte"):
        regler_rendu(ech, transparent=True)
        poser_couvercle(objs, cfg, 110)
        partis = [n for n in objs if suit(n) == "Serrure" and not n.startswith("Marqueur")]
        cacher(objs, partis)
        vis2 = [o for n, o in objs.items() if not n.startswith("Marqueur") and n not in partis]
        neons(objs, OUVERTURE, 1.0)
        cam = camera_auto(dir_cam(AZ + 8, 36), 45, (0.62, 0.84), (W, H), vis2)
        studio("sombre", vis2)
        ci = Vector(cfg["centre_cavite"])
        lampe("Lueur_Interieur", ci + Vector((0, 0, 0.3)), ci + Vector((0, 0, 3)), 130, 1.2,
              tuple(lin(OUVERTURE)[:3]), typ="POINT")
        lampe("Lueur_Jaillit", ci + Vector((0, -0.3, 1.6)), ci + Vector((0, 3, 3)), 300, 1.5,
              tuple(lin(OUVERTURE)[:3]), typ="POINT")
        SC.view_layers[0].update()
        pc = world_to_camera_view(SC, cam, Vector((0, 0, ZH)))
        pg = world_to_camera_view(SC, cam, Vector((-(X - T), 0, ZH)))
        pd = world_to_camera_view(SC, cam, Vector((X - T, 0, ZH)))
        jaillit = (pc.x * W, (1 - pc.y) * H, abs(pd.x - pg.x) * W * 0.45, OUVERTURE, 0.75)
        rendre_compose("ouverte.png", fond_sombre(OUVERTURE, 0.22, (0.5, 0.42)), vis2, lueur=0.5,
                       teinte=(10, 8, 20), force_ombre=0.7, jaillit=jaillit)
        poser_couvercle(objs, cfg, 0)
        cacher(objs, partis, False)
    # --- gros plan : la gemme taillée sertie, les perles, la rosace du flanc et l'étoile de shérif
    if faire("gros_plan"):
        regler_rendu(ech, transparent=True)
        neons(objs, ACCENT, 1.4)
        studio("clair", vis)
        y, z = dome(A_GEMME)
        vise = Vector((-0.55, (y + -(Y + 0.2)) / 2, (z + Z_ETOILE) / 2 + 0.12))
        camera_libre(vise + dir_cam(-34, 18) * 10.5, vise, 62, (W, H), ouverture=9.0, focus=vise)
        rendre_compose("gros_plan.png", fond_clair(), vis, lueur=0.15)
    # --- lobby : soleil, ciel, sol quadrillé
    if faire("lobby"):
        regler_rendu(ech)
        neons(objs, ACCENT, 1.4)
        camera_auto(dir_cam(AZ, 16), 35, (0.40, 0.50), (W, H), vis)
        studio("lobby", vis)
        rendre("lobby.png")
    # --- icône 512 (fond transparent, caméra commune 35 mm, azimut -35°, élévation 22°)
    if faire("icone"):
        regler_rendu(32 if RAPIDE else 160, transparent=True)
        neons(objs, ACCENT, 1.3)
        camera_auto(dir_cam(AZ, EL), 35, (0.86, 0.85), (1024, 1024), vis)
        studio("icone", vis)
        brut = rendre("_icone_brute.png")
        icone_contour(brut, os.path.join(DOSSIER, "icone_%s.png" % ID))
        os.remove(brut)
    nettoyer_studio()
    if faire("studio"):
        rendu_studio_skill(objs)


def exporter_fbx(objs, chemin):
    vl = SC.view_layers[0]
    for o in SC.objects:
        o.select_set(False)
    liste = list(objs.values())
    noms = {}
    for n, o in objs.items():                       # noms EXACTS du contrat dans le FBX
        noms[o] = (o.name, o.data.name)
        o.name, o.data.name = n, n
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
        o.name, o.data.name = noms[o]
    print("   FBX", chemin, os.path.getsize(chemin), "octets")


def verifier_fbx(chemin):
    """réimport du FBX dans une scène jetable : noms + taille (1 unité = 1 stud)"""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=chemin)
    neufs = [o for o in bpy.data.objects if o not in avant]
    noms = sorted(o.name for o in neufs)
    A = next(o for o in neufs if o.name == "Marqueur_Charniere_A")
    B = next(o for o in neufs if o.name == "Marqueur_Charniere_B")
    ca = sum((A.matrix_world @ v.co for v in A.data.vertices), Vector()) / len(A.data.vertices)
    cb = sum((B.matrix_world @ v.co for v in B.data.vertices), Vector()) / len(B.data.vertices)
    d = (ca - cb).length
    for o in neufs:
        bpy.data.objects.remove(o, do_unlink=True)
    print("   réimport FBX :", noms, "distance charnières %.3f" % d)
    return noms, d


def vers_roblox(p):
    return [round(p[0], 4), round(p[2], 4), round(-p[1], 4)]


PIECES_TEXTUREES = ("Corps", "Couvercle", "Serrure", "Anim_Etoile", "Anim_Rosettes_C")

ANIMATIONS = [
    {"piece": "Anim_Rosettes_C", "pivot": "Marqueur_Pivot_Rosettes_C", "axe_roblox": [1, 0, 0], "type": "rotation",
     "angle": 360, "duree": 15, "vitesse": 24, "moment": "attente", "va_et_vient": False, "suit": "Couvercle",
     "note": "les 2 rosaces d'or rayonnantes des flancs du couvercle (une seule pièce) tournent lentement autour de "
             "l'axe gauche-droite de la caisse qui passe par leurs 2 centres (v4 : un tour en 15 s, plus calme ; sans "
             "fin). Les gemmes Neon_Gemmes_C au centre restent fixes (rondes : ça ne se voit pas). Elles suivent le "
             "couvercle à l'ouverture."},
    {"piece": "Anim_Etoile", "pivot": "Marqueur_Pivot_Etoile", "axe_roblox": [0, 0, 1], "type": "oscillation",
     "angle": 6, "duree": 4.5, "phase": 0, "moment": "attente", "va_et_vient": True, "suit": "Serrure",
     "note": "v4 : en attente, l'étoile de shérif se balance doucement (+/- 6 degrés, aller-retour en 4,5 s) autour "
             "de l'axe avant, comme un insigne suspendu ; le moyeu (Serrure) reste droit. Elle s'arrête là où elle "
             "est quand les secousses commencent (son geste « secousses » prend le relais)."},
    {"piece": "Anim_Etoile", "pivot": "Marqueur_Pivot_Etoile", "axe_roblox": [0, 0, 1], "type": "rotation",
     "angle": 720, "duree": 1.3, "moment": "secousses", "va_et_vient": False, "suit": "Serrure",
     "note": "l'étoile de shérif (avec ses 5 boules) tourne comme le cadran d'un coffre pendant les secousses "
             "(2 tours qui ralentissent), autour de l'axe avant de la caisse ; le moyeu au trou de serrure "
             "(Serrure) reste droit devant elle. Puis l'étoile s'envole AVEC la Serrure (suit = Serrure)."},
]


def ecrire_fiche(objs, cfg, angle_libre, tex_s, reimport):
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite_englobante(list(pieces.values()))
    tri = {n: triangles(o) for n, o in pieces.items()}
    mk = {n: list(sum((v.co for v in o.data.vertices), Vector()) / len(o.data.vertices))
          for n, o in objs.items() if n.startswith("Marqueur")}
    A, B = Vector(cfg["charniere_A"]), Vector(cfg["charniere_B"])
    eclats = sorted(n for n in mk if n.startswith("Marqueur_Eclat_"))
    fiche = {
        "id": ID,
        "nom_jeu": NOM_JEU,
        "version": "v4 « même modèle, encore plus belle » (2026-12-12)",
        "unites": "1 unité Blender = 1 stud. Roblox (x, y, z) = Blender (x, z, -y) : l'avant de la caisse regarde +Z "
                  "dans Roblox (-Y dans Blender). Si l'import n'arrive pas à la bonne taille, multiplier par "
                  "taille_studs.x / largeur importée (contrôle : distance Charniere_A-Charniere_B ci-dessous).",
        "taille_studs": {"x_largeur": round(mx.x - mn.x, 3), "y_hauteur": round(mx.z - mn.z, 3),
                         "z_profondeur": round(mx.y - mn.y, 3)},
        "changements_v4": [
            "même silhouette, même gabarit, mêmes pièces, même charnière, mêmes marqueurs que la v3 (le code marche "
            "sans changement) ; aucune pièce nouvelle, aucune pièce enlevée",
            "Neon_Gemme_C = seulement le CŒUR de la grosse gemme (table + 8 étoiles de la taille : une étoile à 8 "
            "branches qui prend la couleur de la rareté) ; sa couronne taillée est maintenant PEINTE dans le Couvercle "
            "(en Neon, Roblox effaçait toutes ses facettes)",
            "Anim_Etoile : 2 animations (oscillation douce en attente + le tour des secousses, comme en v3)",
            "Anim_Rosettes_C : 24 degrés/s au lieu de 36 (plus calme)",
            "textures refaites (même atlas 1024, mêmes 4 cartes ; or propre, couronne de gemme peinte, étoiles des "
            "flancs nettes) ; ambiance : pièces d'or + paillettes (plus de mot « éclair » qui déclenchait les éclairs "
            "électriques de l'ouverture)",
        ],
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
            "pieces_qui_tournent": [n for n in pieces if suit(n) == "Couvercle"],
        },
        "serrure": cfg["note_serrure"],
        "animations": ANIMATIONS,
        "effets": {
            "couleur_signature": list(SIGNATURE),
            "couleur_secondaire": list(SECONDAIRE),
            "eclats": eclats,
            "note_eclats": "étincelles (petite croix blanche-or qui grossit puis s'éteint, ~0,3 s, de temps en temps, "
                           "jamais toutes ensemble) : 1_C = cœur en étoile de la gemme du dôme, 2 = boule du haut de l'étoile, "
                           "3_C = rayon du haut de la rosace gauche, 4 = cabochon avant gauche, 5_C = haut de l'arche "
                           "gauche, 6 = coin d'or avant droit. Suffixe _C = suit le couvercle.",
            "lueur": "Marqueur_Lueur",
            "note_lueur": "devant la caisse, à hauteur du couvercle (0,8 stud devant la face avant) : lumière douce "
                          "couleur_signature qui baigne l'or et la gemme (portée ~8 studs, faible).",
            "jaillissement": "Marqueur_Jaillissement",
            "ambiance": "En attente : de fines paillettes d'or et quelques petites étoiles violettes qui montent "
                        "doucement autour du coffre, la lueur violette posée devant, et les étincelles sur l'or et "
                        "les gemmes (coffre de prime précieux, calme mais riche). À l'ouverture : une pluie de pièces "
                        "d'or (une prime se paie en or) et une gerbe de paillettes qui jaillit du fond velours avec un "
                        "flash blanc puis la couleur de la rareté ; les rosaces des flancs peuvent accélérer un instant.",
        },
        "textures": {"Couleur": "%s_Couleur.png" % ID, "Normale": "%s_Normale.png" % ID,
                     "Rugosite": "%s_Rugosite.png" % ID, "Metal": "%s_Metal.png" % ID,
                     "sur": list(PIECES_TEXTUREES),
                     "note": "un seul atlas 1024 pour les pièces texturées (SurfaceAppearance identique) ; normale "
                             "tangente OpenGL (Y+) ; Metal <= 0,2 partout (or 0,10, boutons du velours 0,2 : l'or est peint) ; les Neon_* n'ont pas "
                             "de texture",
                     "studs_par_pixel": round(tex_s, 4)},
        "accent_vitrine": list(ACCENT),
        "triangles_total": sum(tri.values()),
        "verification_reimport_fbx": {"objets": reimport[0], "distance_charnieres": round(reimport[1], 3)},
    }
    for n, o in pieces.items():
        e = {"triangles": tri[n]}
        if n == "Corps":
            e["role"] = "fixe (tout ce qui ne bouge pas)"
        elif n == "Couvercle":
            e["role"] = "s'ouvre autour de la charnière"
        elif n == "Serrure":
            e["role"] = "saute à l'ouverture (moyeu au trou de serrure)"
        elif n.startswith("Anim_"):
            e["role"] = "pièce animée (voir animations), texturée avec l'atlas"
            e["suit"] = suit(n)
        else:
            e["role"] = "Neon : le jeu choisit la couleur (rareté)"
            e["suit"] = suit(n)
        pmn, pmx, _ = boite_englobante([o])
        e["centre_blender"] = [round(x, 3) for x in (pmn + pmx) / 2]
        fiche["pieces"][n] = e
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    return fiche


def finaliser_materiaux(objs):
    mc = mat_cuit()
    for n, o in objs.items():
        if n in PIECES_TEXTUREES:
            o.data.materials.clear()
            o.data.materials.append(mc)
        elif n.startswith("Neon_"):
            o.data.materials.clear()
            o.data.materials.append(mat_neon("Neon", ACCENT))


def principal():
    t0 = time.time()
    os.makedirs(os.path.join(DOSSIER, "rendus"), exist_ok=True)
    objs, cfg = construire(SCENE, 99)
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    mn, mx, _ = boite_englobante(list(pieces.values()))
    print("   taille : %.2f x %.2f x %.2f studs (l x h x p)" % (mx.x - mn.x, mx.z - mn.z, mx.y - mn.y))
    tex = [objs[n] for n in PIECES_TEXTUREES]
    uv_atlas(tex)
    s = taille_texel(tex)
    print("   texel : %.4f stud/px (%.0f px/stud)" % (s, 1 / s))
    groupes = [[o for n, o in objs.items() if not n.startswith("Marqueur") and suit(n) == "Couvercle"],
               [o for n, o in objs.items() if not n.startswith("Marqueur") and suit(n) == "Serrure"]]
    D = cuire_donnees(tex, groupes)
    C, R, M, Nrm = peindre(D, specs_peinture(), s, mx.z - mn.z)
    sauver_png(os.path.join(DOSSIER, ID + "_Couleur.png"), C, True)
    sauver_png(os.path.join(DOSSIER, ID + "_Rugosite.png"), np.repeat(R[..., None], 3, -1), False)
    sauver_png(os.path.join(DOSSIER, ID + "_Metal.png"), np.repeat(M[..., None], 3, -1), False)
    sauver_png(os.path.join(DOSSIER, ID + "_Normale.png"), Nrm, False)
    print("   textures : metal max %.2f" % float(M.max()))
    finaliser_materiaux(objs)
    # (le dépliage UV change d'un lancement à l'autre : textures, FBX, fiche et .blend sont TOUJOURS refaits ensemble)
    angle = angle_max_libre(objs, cfg)
    print("   ouverture libre jusqu'à %d°" % angle)
    fbx = os.path.join(DOSSIER, "Caisse_%s.fbx" % ID)
    exporter_fbx(objs, fbx)
    reimp = verifier_fbx(fbx)
    f = ecrire_fiche(objs, cfg, angle, s, reimp)
    print("   fiche : %s, %d triangles" % (json.dumps(f["taille_studs"]), f["triangles_total"]))
    # caisse finie (textures cuites) pour le Blender du user (ETAPE « final »)
    for o in list(SC.objects):
        if o.name.startswith((PFX + "Studio_", PFX + "Cam")):
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.preferences.filepaths.save_version = 0      # pas de .blend1 (headless : préférences d'usine)
    bpy.ops.wm.save_as_mainfile(filepath=FINAL_BLEND, copy=True)
    if not SANS_RENDUS:
        rendus(objs, cfg)
    print("   %s fini en %.0f s" % (ID, time.time() - t0))


def charger_final():
    """DIRECT : remplace ma scène par la caisse finie (textures cuites) du fichier Bounty_v4_final.blend"""
    preparer_scene(SCENE)
    with bpy.data.libraries.load(FINAL_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.startswith(PFX) and not n.startswith((PFX + "Studio_", PFX + "Cam"))]
    for o in dst.objects:
        if o is not None:
            lier(o)
    print("   caisse finie chargée :", sorted(o.name for o in COL.objects))


# =====================================================================================================  LANCEMENT
if HEADLESS and COMPTE:
    construire(SCENE, 99)
elif HEADLESS:
    principal()
elif __name__ == "direct":
    _e = globals().get("ETAPE", 99)
    if _e == "final":
        charger_final()
    else:
        construire(SCENE, int(_e))
