# -*- coding: utf-8 -*-
"""
SIX SHOTS — Couteau « HOLLYQUILL » (bundle exclusif Noël 2026, le skin le plus rare du jeu).
Direction artistique : docs/hollyquill/DIRECTION_ARTISTIQUE.md ; contrat : docs/hollyquill/CONTRAT_COUTEAU.md

Un couteau de combat « hérisson de Noël » :
  - lame d'ACIER GIVRÉ (motif de givre en fougère plus clair, filets dorés, flocon doré sur le talon), même
    silhouette que la lame du couteau de base (enveloppe et boîte de « Teinte_Lame » identiques : le touché du jeu
    reste exactement aussi juste), et sur le DOS une crête de PIQUANTS givrés couchés vers le manche (à la place des
    dents de la baïonnette) ;
  - GARDE en or ciselé faite de DEUX FEUILLES DE HOUX (émail vert sapin serti d'or : bords dentelés, nervures)
    autour d'un médaillon guilloché, 3 BAIES rouges de chaque côté ;
  - MANCHE vert sapin couvert d'écailles de piquants couchés (châtaigne -> pointe givrée), RUBAN rouge à liserés
    dorés enroulé dessus, viroles dorées à filets ;
  - POMMEAU en boule de Noël ancienne dorée (cannelée, coiffe à couronne) avec un anneau où pend un GRELOT de
    traîneau (pièce « Grelot » : le jeu le fait balancer autour de Marqueur_AxeGrelot, axe parallèle à X).

Repère : celui de blender/couteau.py / Knife.fbx (1 unité = 1 stud). X = normale du plat, -Y = vers la pointe,
Z+ = DOS de la lame (en bas de l'écran en jeu), Z- = fil. Prise (0, 0, 0), Haut (0, 0, 1), Bout = la pointe.

Lancer :
  - EN DIRECT (Blender ouvert du user, MCP) : exec(compile(open(p, encoding="utf-8").read(), p, "exec"),
    {"__name__": "__main__"}) -> scène « Hollyquill_Couteau », pièce par pièce, matériaux procéduraux. Rien
    d'autre n'est touché, rien n'est sauvegardé.
  - HEADLESS : "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P <ce fichier>
    -- [apercu | tout]   (défaut : tout = vérifications, atlas UV, bake 2048, rendus, export FBX, fiche.json)
"""
import bpy
import bmesh
import math
import os
import re
import sys
import time
import json
import subprocess
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

DOSSIER = r"C:\Users\User\Documents\SixShots\blender\hollyquill\couteau"
RENDUS = os.path.join(DOSSIER, "rendus")
RACINE = r"C:\Users\User\Documents\SixShots\blender"
KNIFE_FBX = os.path.join(RACINE, "Knife.fbx")
BRAS_FBX = os.path.join(RACINE, "Bras.fbx")
LUA = r"C:\Users\User\Documents\SixShots\src\StarterPlayerScripts\ArenaJeu.client.lua"
STUDIO = r"C:\Users\User\.claude\skills\blender-armes\scripts\studio_rendu.py"
NOM = "Hollyquill_Couteau"
TEX = "HollyquillKnife"
FBX = os.path.join(DOSSIER, "Knife_Hollyquill.fbx")
RES_ATLAS = 2048

EN_DIRECT = not bpy.app.background
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ETAPES = set(ARGS) if ARGS else {"tout"}

# ------------------------------------------------------------------ RÉFÉRENCES (relevées sur Knife.fbx en headless)
REPERES = {"Prise": (0.0, 0.0, 0.0), "Haut": (0.0, 0.0, 1.0), "Bout": (0.0, -2.3, -0.015778)}
LAME_BASE_MIN = (-0.029, -2.263169, -0.156615)       # boîte de « Teinte_Lame » du couteau de base
LAME_BASE_MAX = (0.029, -0.443008, 0.161425)

# ------------------------------------------------------------------ SCÈNE
SCENE = None
COLL = None
VL = None


def preparer():
    """En direct : scène « Hollyquill_Couteau » (créée au besoin), seule SA collection est vidée.
    Headless : scène vide (c'est un Blender à part, jamais celui du user)."""
    global SCENE, COLL, VL
    if EN_DIRECT:
        SCENE = bpy.data.scenes.get(NOM) or bpy.data.scenes.new(NOM)
        try:
            bpy.context.window.scene = SCENE
        except Exception:
            pass
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        SCENE = bpy.context.scene
        SCENE.name = NOM
    COLL = bpy.data.collections.get(NOM) or bpy.data.collections.new(NOM)
    if COLL.name not in SCENE.collection.children:
        SCENE.collection.children.link(COLL)
    for o in list(COLL.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    VL = SCENE.view_layers[0]
    SCENE.unit_settings.scale_length = 1.0
    return COLL


def direct(pause=0.05):
    """En direct : redessine la fenêtre pour que la pièce qui vient d'être faite apparaisse."""
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass


def objets():
    VL.update()
    return {o.name.split(".")[0]: o for o in COLL.objects}


# ------------------------------------------------------------------ OUTILS DE MAILLAGE
def lerp(a, b, t):
    return a + (b - a) * t


def smooth01(s):
    s = min(1.0, max(0.0, s))
    return s * s * (3.0 - 2.0 * s)


class Maille:
    """bmesh + calque UV « UV_Motif » (coordonnées de motif, lues par les matériaux ; retiré à l'export)."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UV_Motif")
        self.motif = {}

    def v(self, co, motif=(0.0, 0.0)):
        bv = self.bm.verts.new(Vector(co))
        self.motif[bv] = motif
        return bv

    def f(self, verts, mat=0):
        vs = []
        for v in verts:                                # sommets répétés (pôles, cônes) : on les retire
            if not vs or vs[-1] is not v:
                vs.append(v)
        while len(vs) > 1 and vs[0] is vs[-1]:
            vs.pop()
        verts = vs
        if len(set(verts)) < 3 or len(set(verts)) != len(verts):
            return None
        try:
            fa = self.bm.faces.new(verts)
        except ValueError:
            return None
        fa.material_index = mat
        for lp in fa.loops:
            lp[self.uv].uv = self.motif.get(lp.vert, (0.0, 0.0))
        return fa


def finir_bm(bm, angle=35.0, recalc=True):
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges)
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    seuil = math.radians(angle)
    for fa in bm.faces:
        fa.smooth = True
    for e in bm.edges:
        if e.is_manifold:
            try:
                e.smooth = e.calc_face_angle(0.0) < seuil
            except Exception:
                e.smooth = True
        else:
            e.smooth = False


def objet(nom, bm, mats, angle=35.0, recalc=True):
    finir_bm(bm, angle, recalc)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(nom, me)
    COLL.objects.link(o)
    direct()
    return o


def repere_de(d):
    d = Vector(d).normalized()
    a = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 0, 1))
    e1 = d.cross(a).normalized()
    e2 = d.cross(e1).normalized()
    return d, e1, e2


def tour(M, profil, n, mat, centre=(0, 0, 0), axe="Y", mod=None, motif=(0.0, 0.0), phase=0.0, fermer=True):
    """Révolution d'un profil [(h, r)] autour d'un axe (X, Y ou Z) passant par centre.
    mod(theta, h, r, i) -> (h, r) : déformation (cannelures, couronne...)."""
    c = Vector(centre)
    anneaux = []
    for i, (h, r) in enumerate(profil):
        an = []
        for j in range(n):
            th = phase + 2.0 * math.pi * j / n
            hh, rr = mod(th, h, r, i) if mod else (h, r)
            if axe == "Y":
                p = (rr * math.cos(th), hh, rr * math.sin(th))
            elif axe == "Z":
                p = (rr * math.cos(th), rr * math.sin(th), hh)
            else:
                p = (hh, rr * math.cos(th), rr * math.sin(th))
            an.append(M.v(c + Vector(p), motif))
        anneaux.append(an)
    for i in range(len(anneaux) - 1):
        a, b = anneaux[i], anneaux[i + 1]
        for j in range(n):
            k = (j + 1) % n
            M.f([a[j], a[k], b[k], b[j]], mat)
    if fermer:
        for an, (h, r) in ((anneaux[0], profil[0]), (anneaux[-1], profil[-1])):
            if r > 1e-7:
                if axe == "Y":
                    cc = c + Vector((0, h, 0))
                elif axe == "Z":
                    cc = c + Vector((0, 0, h))
                else:
                    cc = c + Vector((h, 0, 0))
                ctr = M.v(cc, motif)
                for j in range(n):
                    M.f([an[j], an[(j + 1) % n], ctr], mat)
    return anneaux


def tore(M, centre, normale, R, r, n_maj, n_min, mat, motif=(0.0, 0.0)):
    a, e1, e2 = repere_de(normale)
    c = Vector(centre)
    grille = []
    for i in range(n_maj):
        th = 2 * math.pi * i / n_maj
        rad = e1 * math.cos(th) + e2 * math.sin(th)
        ci = c + rad * R
        grille.append([M.v(ci + (rad * math.cos(2 * math.pi * j / n_min) + a * math.sin(2 * math.pi * j / n_min)) * r, motif)
                       for j in range(n_min)])
    for i in range(n_maj):
        for j in range(n_min):
            i2, j2 = (i + 1) % n_maj, (j + 1) % n_min
            M.f([grille[i][j], grille[i2][j], grille[i2][j2], grille[i][j2]], mat)


def sphere(M, centre, r, mat, motif_fn=None, subdiv=2):
    b2 = bmesh.new()
    bmesh.ops.create_icosphere(b2, subdivisions=subdiv, radius=r)
    c = Vector(centre)
    m = {}
    for v in b2.verts:
        m[v] = M.v(c + v.co, motif_fn(v.co) if motif_fn else (0.0, 0.0))
    for fa in b2.faces:
        M.f([m[v] for v in fa.verts], mat)
    b2.free()


def ajouter_mesh(M, me, mat_map=None):
    """Ajoute un maillage (Mesh) dans la Maille (UV_Motif gardé)."""
    b2 = bmesh.new()
    b2.from_mesh(me)
    uv2 = b2.loops.layers.uv.get("UV_Motif")
    m = {v: M.bm.verts.new(v.co) for v in b2.verts}
    for fa in b2.faces:
        try:
            nf = M.bm.faces.new([m[v] for v in fa.verts])
        except ValueError:
            continue
        nf.material_index = mat_map.get(fa.material_index, fa.material_index) if mat_map else fa.material_index
        for l1, l2 in zip(fa.loops, nf.loops):
            l2[M.uv].uv = l1[uv2].uv if uv2 else (0.0, 0.0)
    b2.free()


def evaluer(o):
    """Maillage évalué (modificateurs appliqués) sans bpy.ops : marche en direct comme en headless."""
    dg = VL.depsgraph
    dg.update()
    ev = o.evaluated_get(dg)
    return bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)


def temp_obj(nom, bm, mats=()):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = bpy.data.objects.new(nom, me)
    COLL.objects.link(o)
    o.hide_render = True
    return o


def supprimer(o):
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    if me is not None and me.users == 0:
        bpy.data.meshes.remove(me)


def prisme(contour_yz, x0, x1):
    """Contour (y, z) extrudé de x0 à x1 (outil de découpe)."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for (y, z) in contour_yz]
    b = [bm.verts.new((x1, y, z)) for (y, z) in contour_yz]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(contour_yz)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def stade(cy, cz, longueur, hauteur, n=10):
    r = hauteur / 2
    demi = longueur / 2 - r
    c = []
    for cote, a0 in ((-1, -math.pi / 2), (1, math.pi / 2)):
        for i in range(n + 1):
            a = a0 + math.pi * i / n
            c.append((cy + cote * demi - r * math.cos(a), cz + r * math.sin(a)))
    return c


# ================================================================== LA LAME (profil (y, z), dos = Z+)
Y_R, Y_T, Z_T = -0.443008, -2.3, -0.015778          # racine (dans la garde), pointe = Marqueur_Bout
Z_DOS, Z_TALON, Z_FIL = 0.161425, -0.156615, -0.172348
Y_E = -2.263169                                       # avant du plat (= avant de la boîte de base)
EP = 0.058                                            # épaisseur au dos
Z_LIT = 0.094                                         # fond de l'encoche du dos : le lit des piquants
Z_EPAULE = 0.1517
ZB0, ZB1 = Z_FIL - 0.006, Z_DOS + 0.006              # cadre du motif (UV_Motif de la lame)


def bez(points, n=600):
    P = np.array(points, dtype=float)
    t = np.linspace(0.0, 1.0, n)[:, None]
    deg = len(points) - 1
    out = np.zeros((n, 2))
    for i, p in enumerate(P):
        out += math.comb(deg, i) * (t ** i) * ((1 - t) ** (deg - i)) * p
    return out[:, 0], out[:, 1]


def sur(courbe, y):
    ys, zs = courbe
    o = np.argsort(ys)
    return float(np.interp(y, ys[o], zs[o]))


CLIP = bez([(-1.60, Z_EPAULE), (-1.95, 0.045), (Y_T, Z_T)])                    # contre-tranchant un peu creux
VENTRE = bez([(-1.76, Z_FIL), (-2.02, Z_FIL), (-2.215, -0.092), (Y_T, Z_T)])   # ventre -> pointe


def z_dos(y):
    if y >= -0.60:
        return Z_DOS
    if y >= -0.665:
        return Z_DOS - (Z_DOS - Z_LIT) * smooth01((-0.60 - y) / 0.065)
    if y >= -1.47:
        return Z_LIT
    if y >= -1.535:
        return Z_LIT + (Z_EPAULE - Z_LIT) * smooth01((-1.47 - y) / 0.065)
    if y >= -1.60:
        return Z_EPAULE
    return sur(CLIP, y)


def z_fil(y):
    if y >= -0.64:
        return Z_TALON
    if y >= -0.70:                                     # petite encoche d'affûtage (choil)
        s = (-0.64 - y) / 0.06
        return Z_TALON + (Z_FIL - Z_TALON) * s + 0.030 * math.sin(math.pi * s) ** 0.8
    if y >= -1.76:
        return Z_FIL
    return sur(VENTRE, y)


Y_P0, Y_P1, Z_G0 = -0.665, -0.775, -0.090             # plongée du grand biseau
Y_C0, Y_C1, Z_C1 = -1.555, -1.64, 0.100               # plongée du contre-tranchant
W_FIL = 0.016
F_FIL, F_B, F_C = 0.06, 0.24, 0.36                    # épaisseur relative : fil, haut du fil, arête du dos
Z_E = z_fil(Y_E) + 0.52 * (z_dos(Y_E) - z_fil(Y_E))


def emouture(y):
    return Z_G0 + (Z_E - Z_G0) * (y - Y_P1) / (Y_E - Y_P1)


def ligne_clip(y):
    return Z_C1 + (Z_E - Z_C1) * (y - Y_C1) / (Y_E - Y_C1)


def a_aff(y):                                          # 0 = talon non affûté, 1 = lame affûtée
    return smooth01((Y_P0 - y) / 0.04)


def c_clip(y):
    return smooth01((Y_C0 - y) / (Y_C0 - Y_C1))


def distal(y):                                         # la lame s'amincit vers la pointe
    if y >= -1.3:
        return 1.0
    return 1.0 - 0.38 * (-1.3 - y) / (-1.3 - Y_T)


def lignes(y):
    """z des 5 lignes de la lame à l'abscisse y : fil, haut du fil, émouture, ligne du contre-tranchant, dos."""
    z0, z4 = z_fil(y), z_dos(y)
    if y < Y_E:                                        # bout de la pointe : fractions constantes
        h0, h4 = z_fil(Y_E), z_dos(Y_E)
        fr1 = (min(h0 + W_FIL, Z_E - 0.004) - h0) / (h4 - h0)
        fr2 = (Z_E - h0) / (h4 - h0)
        z1 = z0 + fr1 * (z4 - z0)
        z2 = z3 = z0 + fr2 * (z4 - z0)
        return [z0, z1, z2, z3, z4]
    if y >= Y_P0:
        z2 = z0
    elif y >= Y_P1:
        z2 = z_fil(Y_P0) + (Z_G0 - z_fil(Y_P0)) * math.sin(0.5 * math.pi * (Y_P0 - y) / (Y_P0 - Y_P1))
    else:
        z2 = emouture(y)
    z1 = min(z0 + W_FIL * a_aff(y), z2 - 0.002 * a_aff(y))
    if y >= Y_C0:
        z3 = z4
    elif y >= Y_C1:
        z3 = z4 + (Z_C1 - z4) * math.sin(0.5 * math.pi * (Y_C0 - y) / (Y_C0 - Y_C1))
    else:
        z3 = ligne_clip(y)
    z3 = min(z3, z4)
    z3 = max(z3, z2)
    return [z0, max(z0, z1), max(z1, z2), z3, z4]


def epaisseurs(y):
    a, c, d = a_aff(y), c_clip(y), distal(y)
    return [d * (1 - (1 - F_FIL) * a), d * (1 - (1 - F_B) * a), d, d, d * (1 - (1 - F_C) * c)]


def motif_lame(y, z):
    return ((y - Y_T) / (Y_R - Y_T), (z - ZB0) / (ZB1 - ZB0))


def stations():
    s = set()

    def plage(a, b, pas):
        n = max(1, int(math.ceil(abs(b - a) / pas)))
        for i in range(n + 1):
            s.add(round(a + (b - a) * i / n, 6))
    plage(Y_R, -0.60, 0.06)
    plage(-0.60, -0.665, 0.013)
    plage(-0.64, -0.70, 0.01)
    plage(Y_P0, Y_P1, 0.018)
    plage(Y_P1, -1.47, 0.0695)
    plage(-1.47, -1.535, 0.013)
    plage(-1.535, Y_C0, 0.02)
    plage(Y_C0, Y_C1, 0.017)
    plage(Y_C1, Y_E, 0.034)
    plage(Y_E, Y_T, 0.0125)
    s.discard(round(Y_T, 6))
    return sorted(s, reverse=True)


ZONES = ["Clair_Fil", "Poli_Biseau", "Teinte_Lame", "Poli_ContreTranchant"]


def construire_lame(MAT):
    M = Maille()
    rangs = []
    for y in stations():
        zs = lignes(y)
        fs = epaisseurs(y)
        av = [M.v((EP / 2 * fs[k], y, zs[k]), motif_lame(y, zs[k])) for k in range(5)]
        ar = [M.v((-EP / 2 * fs[k], y, zs[k]), motif_lame(y, zs[k])) for k in range(5)]
        rangs.append((av, ar))
    pointe = M.v((0.0, Y_T, Z_T), motif_lame(Y_T, Z_T))
    for i in range(len(rangs) - 1):
        (A0, B0), (A1, B1) = rangs[i], rangs[i + 1]
        for k in range(4):
            M.f([A0[k], A0[k + 1], A1[k + 1], A1[k]], k)
            M.f([B0[k], B1[k], B1[k + 1], B0[k + 1]], k)
        M.f([A0[0], A1[0], B1[0], B0[0]], 0)
        M.f([A0[4], B0[4], B1[4], A1[4]], 3 if c_clip(rangs[i][0][4].co.y) > 0 else 2)
    A, B = rangs[-1]
    for k in range(4):
        M.f([A[k], A[k + 1], pointe], k)
        M.f([B[k], pointe, B[k + 1]], k)
    M.f([A[0], pointe, B[0]], 0)
    M.f([A[4], B[4], pointe], 3)
    A, B = rangs[0]
    for k in range(4):
        M.f([A[k], B[k], B[k + 1], A[k + 1]], k)
    finir_bm(M.bm, 30.0)
    tmp_mats = []
    for k in range(4):
        m = bpy.data.materials.get("HQK_tmp_%d" % k) or bpy.data.materials.new("HQK_tmp_%d" % k)
        tmp_mats.append(m)
    lame = temp_obj("HQK_Lame_Brute", M.bm, tmp_mats)
    # GOUTTIÈRE (creusée des deux côtés) : outils avec le matériau du plat (TRANSFER -> les faces creusées = plat)
    outils = []
    contour = stade(-1.10, 0.031, 0.58, 0.038)
    for cote in (1, -1):
        x_in = cote * (EP / 2 - 0.0065)
        x_out = cote * (EP / 2 + 0.05)
        o = temp_obj("HQK_Outil", prisme(contour, min(x_in, x_out), max(x_in, x_out)), [tmp_mats[2]])
        outils.append(o)
        b = lame.modifiers.new("Gouttiere", "BOOLEAN")
        b.operation = "DIFFERENCE"
        b.solver = "EXACT"
        try:
            b.material_mode = "TRANSFER"
        except Exception:
            pass
        b.object = o
        o.hide_set(True) if EN_DIRECT else None
    me = evaluer(lame)
    for o in outils:
        supprimer(o)
    supprimer(lame)
    # répartition en 4 pièces par zone (matériau de construction) + UV_Motif recalculé (projection de côté)
    pieces = {}
    noms_mats = [m.name for m in me.materials]
    for k, nom in enumerate(ZONES):
        bm = bmesh.new()
        bm.from_mesh(me)
        idx_k = [i for i, n in enumerate(noms_mats) if n == tmp_mats[k].name]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in idx_k], context="FACES")
        uv = bm.loops.layers.uv.get("UV_Motif") or bm.loops.layers.uv.new("UV_Motif")
        for fa in bm.faces:
            fa.material_index = 0
            for lp in fa.loops:
                lp[uv].uv = motif_lame(lp.vert.co.y, lp.vert.co.z)
        mat = MAT["lame"] if nom == "Teinte_Lame" else MAT["poli"]
        pieces[nom] = objet(nom, bm, [mat], 30.0, recalc=False)   # normales déjà orientées sur la lame fermée
    bpy.data.meshes.remove(me)
    for m in tmp_mats:
        if m.users == 0:
            bpy.data.materials.remove(m)
    return pieces


# ================================================================== LES PIQUANTS DU DOS (crête de hérisson)
def piquant(M, base, d, L, r0, mat, n=6, phase=0.0, g_pointe=1.0):
    d, e1, e2 = repere_de(d)
    base = Vector(base)
    anneaux = []
    for (t, k, g) in ((0.0, 1.0, 0.0), (0.5, 0.64, 0.5 * g_pointe), (0.78, 0.34, 0.78 * g_pointe)):
        c = base + d * (L * t)
        anneaux.append([M.v(c + (e1 * math.cos(phase + 2 * math.pi * j / n) + e2 * math.sin(phase + 2 * math.pi * j / n)) * r0 * k,
                            (g, j / n)) for j in range(n)])
    bout = M.v(base + d * L, (g_pointe, 0.5))
    fond = M.v(base, (0.0, 0.5))
    for a, b in zip(anneaux, anneaux[1:]):
        for j in range(n):
            M.f([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]], mat)
    for j in range(n):
        M.f([anneaux[-1][j], anneaux[-1][(j + 1) % n], bout], mat)
        M.f([anneaux[0][(j + 1) % n], anneaux[0][j], fond], mat)


QUILLS_Z0 = Z_LIT - 0.008


def construire_piquants(MAT):
    """Deux rangs de piquants en quinconce plantés dans l'encoche du dos, couchés vers le manche."""
    M = Maille()
    rng = np.random.default_rng(7)
    n = 16
    for i in range(n):
        y = -1.462 + i * (0.668 / (n - 1))         # de -1.462 (avant de l'encoche) à -0.794
        x0, splay = (0.0095, 0.085) if i % 2 == 0 else (-0.0095, -0.085)
        a = math.radians(25.0 + rng.uniform(-2.5, 2.5))
        L = 0.112 + 0.040 * math.sin(math.pi * (i + 0.5) / n) ** 0.7 + rng.uniform(-0.005, 0.005)   # dos bombé
        d = Vector((splay * (0.8 + 0.4 * rng.random()), math.cos(a), math.sin(a)))
        piquant(M, (x0, y, QUILLS_Z0), d, L, 0.0165, 0, phase=rng.uniform(0, 1))
    return objet("Corps_Piquants", M.bm, [MAT["piquant"]], 50.0)


# ================================================================== LA GARDE : médaillon + 2 feuilles de houx + baies
Y_G = -0.447
MED_A, MED_B, MED_P = 0.058, 0.19, 2.4


def super_ellipse(n, a, b, p, cy, cz):
    pts = []
    for j in range(n):
        th = 2 * math.pi * j / n
        c, s = math.cos(th), math.sin(th)
        pts.append((cy + a * math.copysign(abs(c) ** (2 / p), c), cz + b * math.copysign(abs(s) ** (2 / p), s)))
    return pts


def medaillon(M, mat):
    n = 32
    contour = super_ellipse(n, MED_A, MED_B, MED_P, Y_G, 0.0)
    couches = [(0.056, 0.0), (0.054, 0.50), (0.049, 0.76), (0.052, 0.85), (0.048, 0.95), (0.040, 1.0)]
    profil = couches + [(-x, k) for (x, k) in reversed(couches)]
    anneaux = []
    for (x, k) in profil:
        if k == 0.0:
            anneaux.append([M.v((x, Y_G, 0.0), (0.0, 0.0))] * n)
        else:
            anneaux.append([M.v((x, Y_G + (y - Y_G) * k, z * k),
                                (k * math.cos(2 * math.pi * j / n), k * math.sin(2 * math.pi * j / n)))
                            for j, (y, z) in enumerate(contour)])
    for a, b in zip(anneaux, anneaux[1:]):
        for j in range(n):
            M.f([a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]], mat)


PIQUES = [(0.0, 0.15), (0.21, 1.0), (0.46, 0.96), (0.71, 0.80), (1.0, 0.0)]
CREUX = [-0.06, 0.34, 0.32, 0.24]


def largeur_feuille(t):
    for (t0, w0), (t1, w1), sg in zip(PIQUES, PIQUES[1:], CREUX):
        if t0 <= t <= t1 + 1e-9:
            s = (t - t0) / (t1 - t0)
            return max(0.0, w0 + (w1 - w0) * s - sg * math.sin(math.pi * s) ** 0.85)
    return 0.0


def feuille(M, base, u, v, L, W, mat, onde=1.0):
    """Feuille de houx (plan de la lame) : bords dentelés (3 piquants de chaque côté + la pointe), nervure en
    relief, ondulation (les piquants sortent du plan, alternés). UV_Motif = (s en travers [-1, 1], t le long)."""
    base, u, v = Vector(base), Vector(u).normalized(), Vector(v).normalized()
    X = Vector((1, 0, 0))
    ts = []
    for (t0, _), (t1, _) in zip(PIQUES, PIQUES[1:]):
        for s in (0.0, 0.2, 0.42, 0.62, 0.82):
            ts.append(t0 + (t1 - t0) * s)
    ts.append(1.0)
    cols = [-1.0, -0.86, -0.45, -0.07, 0.07, 0.45, 0.86, 1.0]
    pics = [p[0] for p in PIQUES[1:4]]
    av, ar = [], []
    for t in ts:
        w = largeur_feuille(t) * W
        wn = largeur_feuille(t)
        ra, rr = [], []
        for s in cols:
            tt = t
            if abs(s) == 1.0 and any(abs(t - p) < 1e-6 for p in pics):
                tt = t + 0.035                         # les piquants pointent un peu vers le bout de la feuille
            centre = base + u * (tt * L) + v * (s * w) + Vector((0, -0.03 * tt * tt, 0))
            ond = onde * 0.017 * math.copysign(abs(s) ** 1.5, s) * wn * math.cos(math.pi * (t - 0.21) / 0.25) * smooth01((t - 0.05) / 0.12)
            h = (0.0042 + 0.0105 * (1 - s * s)) * (1 - t ** 3) + 0.0055 * math.exp(-(s / 0.09) ** 2) * (1 - t)
            ra.append(M.v(centre + X * (ond + h), (s, t)))
            rr.append(M.v(centre + X * (ond - h), (s, t)))
        av.append(ra)
        ar.append(rr)
    nc = len(cols)
    for i in range(len(ts) - 1):
        for c in range(nc - 1):
            M.f([av[i][c], av[i][c + 1], av[i + 1][c + 1], av[i + 1][c]], mat)
            M.f([ar[i][c], ar[i + 1][c], ar[i + 1][c + 1], ar[i][c + 1]], mat)
        for c in (0, nc - 1):
            M.f([av[i][c], av[i + 1][c], ar[i + 1][c], ar[i][c]], mat)
    for c in range(nc - 1):
        M.f([av[0][c], ar[0][c], ar[0][c + 1], av[0][c + 1]], mat)


def construire_garde(MAT):
    M = Maille()
    medaillon(M, 3)
    tau = math.radians(14)
    for cote in (1, -1):
        u = Vector((0, -math.sin(tau), cote * math.cos(tau)))
        v = Vector((0, math.cos(tau), cote * math.sin(tau)))
        feuille(M, (0.0, Y_G + 0.004, cote * 0.158), u, v, 0.235, 0.058, 1, onde=cote)
    # 3 baies de chaque côté du médaillon (UV_Motif.x = orientation vers l'extérieur : le calice est au bout)
    for sx in (1, -1):
        for (dy, dz, r) in ((0.0, 0.043, 0.031), (-0.031, -0.012, 0.029), (0.030, -0.014, 0.030)):
            c = Vector((sx * 0.068, Y_G + dy, dz))
            dirx = Vector((sx, 0.15 * math.copysign(1, dy) if dy else 0.0, 0.25 * math.copysign(1, dz))).normalized()
            sphere(M, c, r, 2, motif_fn=lambda co, d=dirx: (co.normalized().dot(d), 0.0), subdiv=2)
    return objet("Corps_Garde", M.bm, [MAT["or"], MAT["houx"], MAT["baie"], MAT["cisele"]], 40.0)


# ================================================================== LE MANCHE : viroles, âme, écailles de piquants, ruban
Y_V0, Y_V1 = -0.392, -0.296          # virole avant
Y_M0, Y_M1 = -0.300, 0.432           # âme
Y_A0, Y_A1 = 0.428, 0.488            # virole arrière


def r_ame(y):
    s = (y - Y_M0) / (Y_M1 - Y_M0)
    return 0.0865 + 0.0085 * math.sin(math.pi * s)


RUBAN_TOURS, RUBAN_PHASE, RUBAN_LARG, RUBAN_R, RUBAN_EP = 1.5, 0.6, 0.058, 0.112, 0.0075
RUBAN_Y0, RUBAN_Y1 = Y_V1 - 0.016, Y_A0 + 0.016     # les deux bouts du ruban rentrent sous les viroles


def sous_ruban(theta, y, marge=0.012):
    """Ce point (theta, y) du manche est-il sous le ruban ? (distance dans le plan déroulé du cylindre)"""
    R = 0.10
    span = RUBAN_Y1 - RUBAN_Y0
    pas = span / RUBAN_TOURS                       # pas de l'hélice (y par tour)
    circ = 2 * math.pi * R
    # hélice : theta = phase + 2 pi (y - y0) / pas  ->  droite dans (x = R theta, y)
    x = R * theta
    best = 9.0
    for k in range(-3, 4):
        # distance du point à la droite x = R phase + circ (y - y0)/pas + k circ
        x_l = R * RUBAN_PHASE + circ * (y - RUBAN_Y0) / pas + k * circ
        dx = x - x_l
        best = min(best, abs(dx) * pas / math.hypot(pas, circ))
    return best < RUBAN_LARG / 2 + marge


def ecaille(M, th, y0, L, w0, mat, plat):
    lift_max = 0.019 if not plat else 0.010
    rangs = [(0.0, 1.0), (0.38, 1.08), (0.72, 0.62)]
    haut, bas = [], []
    for (t, kw) in rangs:
        y = y0 + t * L
        rc = r_ame(min(y, Y_M1))
        lift = lift_max * t ** 1.25
        r_bord = rc - 0.003 + lift
        r_crete = r_bord + (0.0055 if not plat else 0.003) * (1 - 0.4 * t)
        r_bas = rc - 0.004 + lift * 0.55
        g = 0.70 * t ** 1.35
        pts = []
        for (dth, r, s) in ((-kw * w0, r_bord, -1.0), (0.0, r_crete, 0.0), (kw * w0, r_bord, 1.0)):
            a = th + dth
            pts.append(M.v((r * math.cos(a), y, r * math.sin(a)), (g, s)))
        haut.append(pts)
        bas.append(M.v((r_bas * math.cos(th), y, r_bas * math.sin(th)), (g, 0.0)))
    yt = y0 + L
    rt = r_ame(min(yt, Y_M1)) - 0.003 + lift_max + 0.001
    bout = M.v((rt * math.cos(th), yt, rt * math.sin(th)), (0.80, 0.0))
    for i in range(len(rangs) - 1):
        a, b = haut[i], haut[i + 1]
        M.f([a[0], a[1], b[1], b[0]], mat)
        M.f([a[1], a[2], b[2], b[1]], mat)
        M.f([a[0], b[0], bas[i + 1], bas[i]], mat)
        M.f([a[2], bas[i], bas[i + 1], b[2]], mat)
    a = haut[-1]
    M.f([a[0], a[1], bout], mat)
    M.f([a[1], a[2], bout], mat)
    M.f([a[0], bout, bas[-1]], mat)
    M.f([a[2], bas[-1], bout], mat)
    M.f([haut[0][0], bas[0], haut[0][2], haut[0][1]], mat)


def ruban(M, mat):
    y0, y1 = RUBAN_Y0, RUBAN_Y1
    n = int(RUBAN_TOURS * 32)
    w = 2 * math.pi * RUBAN_TOURS
    st = []
    for i in range(n + 1):
        s = i / n
        th = RUBAN_PHASE + w * s
        y = lerp(y0, y1, s)
        rad = Vector((math.cos(th), 0, math.sin(th)))
        T = Vector((-math.sin(th) * RUBAN_R * w, y1 - y0, math.cos(th) * RUBAN_R * w)).normalized()
        b = rad.cross(T).normalized()
        rr = RUBAN_R - 0.013 * (1 - smooth01(min(y - y0, y1 - y) / 0.030))   # rentre sous la virole
        P = Vector((rr * math.cos(th), y, rr * math.sin(th)))
        hb = RUBAN_LARG / 2
        st.append([M.v(P - b * hb, (s, -1.0)), M.v(P + b * hb, (s, 1.0)),
                   M.v(P + b * hb * 0.96 + rad * RUBAN_EP, (s, 1.0)), M.v(P - b * hb * 0.96 + rad * RUBAN_EP, (s, -1.0)),
                   M.v(P + rad * (RUBAN_EP * 1.25), (s, 0.0))])
    for a, b in zip(st, st[1:]):
        M.f([a[0], a[1], b[1], b[0]], mat)        # dessous
        M.f([a[1], a[2], b[2], b[1]], mat)        # bord
        M.f([a[2], a[4], b[4], b[2]], mat)        # dessus (bombé)
        M.f([a[4], a[3], b[3], b[4]], mat)
        M.f([a[3], a[0], b[0], b[3]], mat)        # bord
    for a in (st[0], st[-1]):
        M.f([a[0], a[1], a[2], a[4], a[3]], mat)


def construire_manche(MAT):
    M = Maille()
    # virole avant (or, deux filets en relief)
    tour(M, [(Y_V0, 0.085), (Y_V0 + 0.004, 0.106), (Y_V0 + 0.010, 0.117), (Y_V0 + 0.018, 0.119), (Y_V0 + 0.026, 0.113),
             (Y_V0 + 0.032, 0.111), (Y_V1 - 0.020, 0.111), (Y_V1 - 0.014, 0.116), (Y_V1 - 0.008, 0.118),
             (Y_V1 - 0.002, 0.112), (Y_V1, 0.096)], 24, 0)
    # âme vert sapin (légèrement bombée)
    prof = [(lerp(Y_M0, Y_M1, i / 7), r_ame(lerp(Y_M0, Y_M1, i / 7))) for i in range(8)]
    tour(M, prof, 16, 1)
    # écailles de piquants couchés vers le pommeau, en quinconce ; aplaties sous le ruban
    nb = 10
    w0 = math.pi / nb * 1.07
    for rang in range(7):
        y0 = Y_M0 + 0.005 + rang * 0.094
        L = 0.138 if rang < 6 else min(0.138, Y_M1 - y0 - 0.004)
        for j in range(nb):
            th = 2 * math.pi * j / nb + (rang % 2) * math.pi / nb + 0.12
            plat = any(sous_ruban(th + dth, y0 + L * t) for t in (0.0, 0.35, 0.7, 1.0) for dth in (-w0, 0.0, w0))
            ecaille(M, th, y0, L, w0, 2, plat)
    ruban(M, 3)
    # virole arrière
    tour(M, [(Y_A0, 0.092), (Y_A0 + 0.004, 0.110), (Y_A0 + 0.011, 0.118), (Y_A0 + 0.020, 0.119), (Y_A0 + 0.028, 0.113),
             (Y_A1 - 0.014, 0.112), (Y_A1 - 0.007, 0.116), (Y_A1, 0.104)], 24, 0)
    return objet("Corps_Manche", M.bm, [MAT["or"], MAT["sapin"], MAT["piquant"], MAT["ruban"]], 40.0)


# ================================================================== LE POMMEAU : boule de Noël ancienne + couronne + anneau
Y_BOULE, R_BOULE = 0.585, 0.108
Y_COUR0, Y_COUR1 = 0.668, 0.742
Y_COU1 = 0.784
ANNEAU_R, ANNEAU_r = 0.034, 0.0088
Y_ANNEAU = Y_COU1 + ANNEAU_R + ANNEAU_r - 0.003
PIVOT_GRELOT = (0.0, Y_ANNEAU, 0.0)


def construire_pommeau(MAT):
    M = Maille()
    # boule cannelée (10 côtes)
    prof = []
    for i in range(13):
        a = math.radians(-58 + i * (120 + 0.0) / 12)
        prof.append((Y_BOULE + R_BOULE * math.sin(a), R_BOULE * math.cos(a)))

    def cannelures(th, h, r, i):
        if i == 0:
            return h, r
        return h, r * (1.0 + 0.055 * math.cos(10 * th) * min(1.0, r / 0.07))
    tour(M, prof, 30, 0, mod=cannelures)
    # coiffe à couronne : 10 pointes qui descendent sur la boule
    def couronne(th, h, r, i):
        if i == 0:                                   # lèvre intérieure (cachée dans la boule)
            yr = Y_COUR0 - 0.030 * max(0.0, math.cos(10 * th)) ** 3 + 0.001
            rr = math.sqrt(max(0.0, R_BOULE ** 2 - (yr - Y_BOULE) ** 2)) - 0.006
            return yr, rr
        if i == 1:                                   # bord de la couronne, posé sur la boule
            yr = Y_COUR0 - 0.030 * max(0.0, math.cos(10 * th)) ** 3
            rr = math.sqrt(max(0.0, R_BOULE ** 2 - (yr - Y_BOULE) ** 2)) + 0.008
            return yr, rr
        return h, r
    tour(M, [(Y_COUR0, 0.05), (Y_COUR0, 0.05), (Y_COUR0 + 0.020, 0.064), (Y_COUR0 + 0.042, 0.046), (Y_COUR1 - 0.010, 0.033),
             (Y_COUR1, 0.027)], 30, 0, mod=couronne)
    # col + perle
    tour(M, [(Y_COUR1 - 0.004, 0.022), (Y_COUR1 + 0.012, 0.021), (Y_COUR1 + 0.020, 0.027), (Y_COUR1 + 0.028, 0.021),
             (Y_COU1 + 0.004, 0.020)], 12, 0)
    # anneau (plan YZ, axe X) : le grelot y est accroché
    tore(M, PIVOT_GRELOT, (1, 0, 0), ANNEAU_R, ANNEAU_r, 16, 6, 0)
    return objet("Corps_Pommeau", M.bm, [MAT["or"]], 40.0)


# ================================================================== LE GRELOT (pend vers Z+ = vers le bas de l'écran en jeu)
BELIERE_R, BELIERE_r = 0.0205, 0.0052
Z_BELIERE = ANNEAU_R - (ANNEAU_r + BELIERE_r) - 0.0015 + BELIERE_R   # le haut de la bélière repose sur le fil de l'anneau
R_GRELOT = 0.058
Z_GRELOT = Z_BELIERE + BELIERE_R + 0.010 + R_GRELOT * 0.93


def construire_grelot(MAT):
    M = Maille()
    yc = Y_ANNEAU
    tore(M, (0.0, yc, Z_BELIERE), (0, 1, 0), BELIERE_R, BELIERE_r, 12, 6, 0)
    # collet
    tour(M, [(Z_BELIERE + BELIERE_R - 0.004, 0.0095), (Z_BELIERE + BELIERE_R + 0.004, 0.012),
             (Z_BELIERE + BELIERE_R + 0.012, 0.0175)], 12, 0, centre=(0, yc, 0), axe="Z")
    # la cloche : sphère + bourrelet à l'équateur (le jonc des grelots de traîneau)
    prof = []
    for i in range(15):
        a = -math.pi / 2 + math.pi * i / 14
        r = R_GRELOT * math.cos(a)
        z = Z_GRELOT + R_GRELOT * math.sin(a)
        prof.append((z, r))
    prof = [(Z_GRELOT - R_GRELOT, 0.0)] + prof[1:-1] + [(Z_GRELOT + R_GRELOT, 0.0)]

    def jonc(th, h, r, i):
        dz = (h - Z_GRELOT) / R_GRELOT
        return h, r * (1.0 + 0.075 * math.exp(-(dz / 0.11) ** 2))
    tour(M, prof, 18, 0, centre=(0, yc, 0), axe="Z", mod=jonc)
    cloche = temp_obj("HQK_Cloche", M.bm, [MAT["or"]])
    # fente du bas (plan XZ) terminée par deux trous ronds
    outils = []
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.088, yc + v.co.y * 0.0105, Z_GRELOT + 0.012 + (v.co.z + 0.5) * 0.08))
    outils.append(temp_obj("HQK_Outil", bm, [MAT["or"]]))
    for sx in (1, -1):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.0115, radius2=0.0115, depth=0.04)
        for v in bm.verts:
            v.co = Vector((v.co.x + sx * 0.048, yc + v.co.z, Z_GRELOT + 0.017 + v.co.y))
        outils.append(temp_obj("HQK_Outil", bm, [MAT["or"]]))
    for o in outils:
        b = cloche.modifiers.new("Fente", "BOOLEAN")
        b.operation = "DIFFERENCE"
        b.solver = "EXACT"
        b.object = o
        o.hide_set(True) if EN_DIRECT else None
    me = evaluer(cloche)
    for o in outils:
        supprimer(o)
    supprimer(cloche)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return objet("Grelot", bm, [MAT["or"]], 40.0)


def marqueur(nom, pos, MAT):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.02, matrix=Matrix.Translation(Vector(pos)))
    me = bpy.data.meshes.new("Marqueur_" + nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MAT["repere"])
    o = bpy.data.objects.new("Marqueur_" + nom, me)
    COLL.objects.link(o)
    o.hide_render = True
    if EN_DIRECT:
        o.hide_set(True)
    return o


# ================================================================== MOTIF DE LA LAME (givre en fougère + filets dorés)
def image_motif(W=2048, H=384, seed=2026):
    """R = givre en fougère (net), G = incrustations dorées (filets, flocon), B = voile de givre (doux).
    Espace : u = (y - Y_T) / (Y_R - Y_T), v = (z - ZB0) / (ZB1 - ZB0) (= UV_Motif de la lame)."""
    rng = np.random.default_rng(seed)
    sx = W / (Y_R - Y_T)
    sz = H / (ZB1 - ZB0)
    R = np.zeros((H, W), np.float32)
    G = np.zeros((H, W), np.float32)

    def trait(img, a, b, w, val=1.0):
        ax, ay = (a[0] - Y_T) * sx, (a[1] - ZB0) * sz
        bx, by = (b[0] - Y_T) * sx, (b[1] - ZB0) * sz
        wp = max(0.35, w * sx * 0.5)
        x0 = int(max(0, math.floor(min(ax, bx) - wp - 2)))
        x1 = int(min(W, math.ceil(max(ax, bx) + wp + 2)))
        y0 = int(max(0, math.floor(min(ay, by) - wp - 2)))
        y1 = int(min(H, math.ceil(max(ay, by) + wp + 2)))
        if x0 >= x1 or y0 >= y1:
            return
        X, Yg = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = np.clip(((X - ax) * dx + (Yg - ay) * dy) / max(L2, 1e-9), 0, 1)
        d = np.hypot(X - (ax + t * dx), Yg - (ay + t * dy))
        v = np.clip(wp + 0.5 - d, 0, 1) * val
        np.maximum(img[y0:y1, x0:x1], v, out=img[y0:y1, x0:x1])

    def fougere(p, ang, L, niv, w, val):
        pas = (0.0062, 0.0044, 0.0032)[niv]
        n = max(2, int(L / pas))
        courb = rng.normal(0, (1.4, 2.4, 3.0)[niv])
        pos = np.array(p, float)
        a = ang
        cote = 1 if rng.random() < 0.5 else -1
        for i in range(n):
            q = pos + pas * np.array([math.cos(a), math.sin(a)])
            k = i / n
            trait(R, pos, q, w * (1 - 0.55 * k), val)
            if niv < 2 and i >= 1 and i % (2 if niv == 0 else 3) == 0:
                for side in (cote, -cote):
                    bl = L * (0.36 if niv == 0 else 0.45) * (1 - k) ** 0.85 * (0.75 + 0.5 * rng.random())
                    if bl > 0.007:
                        fougere(q, a + side * math.radians(57 + rng.normal(0, 7)), bl, niv + 1, w * 0.6, val * 0.92)
            a += courb * pas + rng.normal(0, 0.04)
            pos = q

    # fougères : depuis la garde (le froid part du houx), depuis l'émouture (vers le dos), depuis le filet du dos
    for (y, z, ang, L) in ((-0.52, -0.08, -170, 0.42), (-0.53, 0.03, 175, 0.36), (-0.55, -0.13, -160, 0.22)):
        fougere((y, z), math.radians(ang), L, 0, 0.0046, 1.0)
    for y in (-0.92, -1.17, -1.42, -1.68, -1.93, -2.12):
        z = emouture(y) + 0.004
        fougere((y, z), math.radians(118 + rng.normal(0, 8)), 0.17 + 0.08 * rng.random(), 0, 0.0042, 0.95)
    for y in (-0.80, -1.05, -1.30, -1.55, -1.80):
        z = min(lignes(y)[3], Z_LIT) - 0.022
        fougere((y, z), math.radians(-128 + rng.normal(0, 8)), 0.12 + 0.06 * rng.random(), 0, 0.0040, 0.9)

    # incrustations dorées : filet sous le lit des piquants puis le long du contre-tranchant, filet le long de
    # l'émouture ; les deux se rejoignent avant le plat de la pointe
    def filet(fz, y0, y1, w, pas=0.004):
        y = y0
        prev = None
        while y >= y1:
            z = fz(y)
            if z is not None:
                if prev is not None:
                    trait(G, prev, (y, z), w)
                prev = (y, z)
            else:
                prev = None
            y -= pas
    w_f = 0.0048
    filet(lambda y: (min(lignes(y)[3], Z_LIT) - 0.016) if y < -0.52 else None, -0.505, Y_E + 0.07, w_f)
    filet(lambda y: lignes(y)[2] + 0.013 if y < -0.80 else None, -0.79, Y_E + 0.07, w_f)
    # flocon doré sur le talon
    cy, cz, Rf = -0.585, 0.004, 0.046
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        d = np.array([math.cos(a), math.sin(a)])
        c = np.array([cy, cz])
        trait(G, c, c + d * Rf, 0.0046)
        for (f, lb) in ((0.42, 0.34), (0.70, 0.24)):
            p = c + d * Rf * f
            for s in (1, -1):
                b = a + s * math.pi / 3
                trait(G, p, p + np.array([math.cos(b), math.sin(b)]) * Rf * lb, 0.0036)
    hexa = [np.array([cy, cz]) + 0.011 * np.array([math.cos(math.pi / 6 + k * math.pi / 3), math.sin(math.pi / 6 + k * math.pi / 3)]) for k in range(7)]
    for a, b in zip(hexa, hexa[1:]):
        trait(G, a, b, 0.0034)

    # voile de givre : bruit doux, plus fort près de la garde et des bords du plat
    lo = rng.random((14, 72))
    xs = np.linspace(0, 71, W)
    ys_ = np.linspace(0, 13, H)
    tmp = np.array([np.interp(xs, np.arange(72), row) for row in lo])
    haze = np.array([np.interp(ys_, np.arange(14), tmp[:, j]) for j in range(W)]).T
    haze = np.clip((haze - 0.45) * 1.8, 0, 1)
    u = (np.arange(W) + 0.5) / W
    yy = Y_T + u * (Y_R - Y_T)
    z2 = np.array([lignes(y)[2] for y in yy])
    z3 = np.array([lignes(y)[3] for y in yy])
    zc = ZB0 + (np.arange(H) + 0.5) / H * (ZB1 - ZB0)
    Z = zc[:, None]
    dans = np.clip((Z - z2[None, :] - 0.002) / 0.006, 0, 1) * np.clip((z3[None, :] - Z - 0.002) / 0.006, 0, 1)
    bord = np.exp(-np.minimum(Z - z2[None, :], z3[None, :] - Z).clip(0) / 0.035)
    garde = np.clip((yy[None, :] + 0.95) / 0.45, 0, 1)
    # halo doux autour des fougères (lisible de loin)
    k = np.exp(-0.5 * (np.arange(-12, 13) / 4.5) ** 2)
    k /= k.sum()
    halo = np.apply_along_axis(lambda r: np.convolve(r, k, mode="same"), 1, R)
    halo = np.apply_along_axis(lambda c: np.convolve(c, k, mode="same"), 0, halo)
    halo = np.clip(halo * 2.2, 0, 1)
    B = np.clip(np.maximum(haze * (0.35 + 0.65 * np.maximum(bord, garde)), 0.55 * halo), 0, 1) * dans
    R = R * dans * (1 - G)
    B = B * (1 - G)
    return np.stack([R, G, B], axis=2)


# ================================================================== MATÉRIAUX (un seul Principled par matériau)
def srgb(c):
    out = []
    for v in c[:3]:
        v = v / 255.0
        out.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


class NT:
    def __init__(self, nom):
        m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
        try:
            m.use_nodes = True
        except Exception:
            pass
        self.m = m
        self.n = m.node_tree.nodes
        self.l = m.node_tree.links
        for x in list(self.n):
            self.n.remove(x)
        self.out = self.n.new("ShaderNodeOutputMaterial")
        self.b = self.n.new("ShaderNodeBsdfPrincipled")
        self.l.new(self.b.outputs[0], self.out.inputs["Surface"])

    def _in(self, sock, val):
        if hasattr(val, "is_linked") or hasattr(val, "links"):
            self.l.new(val, sock)
        elif isinstance(val, (tuple, list)):
            sock.default_value = val if len(val) == 4 or len(sock.default_value) == len(val) else (*val, 1.0)
        else:
            sock.default_value = val

    def math(self, op, a, b=None, clamp=False):
        nd = self.n.new("ShaderNodeMath")
        nd.operation = op
        nd.use_clamp = clamp
        self._in(nd.inputs[0], a)
        if b is not None:
            self._in(nd.inputs[1], b)
        return nd.outputs[0]

    def mix(self, fac, a, b, typ="RGBA"):
        nd = self.n.new("ShaderNodeMix")
        nd.data_type = typ
        suf = "Color" if typ == "RGBA" else "Float"
        ins = {s.identifier: s for s in nd.inputs}
        self._in(ins["Factor_Float"], fac)
        self._in(ins["A_" + suf], a)
        self._in(ins["B_" + suf], b)
        return {s.identifier: s for s in nd.outputs}["Result_" + suf]

    def col(self, rgb):
        nd = self.n.new("ShaderNodeRGB")
        nd.outputs[0].default_value = srgb(rgb)
        return nd.outputs[0]

    def mr(self, x, a, b, c=0.0, d=1.0, smooth=True):
        nd = self.n.new("ShaderNodeMapRange")
        nd.interpolation_type = "SMOOTHSTEP" if smooth else "LINEAR"
        nd.clamp = True
        self._in(nd.inputs["Value"], x)
        nd.inputs["From Min"].default_value = a
        nd.inputs["From Max"].default_value = b
        nd.inputs["To Min"].default_value = c
        nd.inputs["To Max"].default_value = d
        return nd.outputs["Result"]

    def uv(self, nom="UV_Motif"):
        nd = self.n.new("ShaderNodeUVMap")
        nd.uv_map = nom
        sp = self.n.new("ShaderNodeSeparateXYZ")
        self.l.new(nd.outputs["UV"], sp.inputs[0])
        return nd.outputs["UV"], sp.outputs["X"], sp.outputs["Y"]

    def objco(self, echelle=(1, 1, 1)):
        tc = self.n.new("ShaderNodeTexCoord")
        mp = self.n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = echelle
        self.l.new(tc.outputs["Object"], mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def bruit(self, vec, scale, detail=3.0, rough=0.5):
        nd = self.n.new("ShaderNodeTexNoise")
        self._in(nd.inputs["Vector"], vec)
        nd.inputs["Scale"].default_value = scale
        nd.inputs["Detail"].default_value = detail
        nd.inputs["Roughness"].default_value = rough
        return nd.outputs["Fac"]

    def ao(self, dist=0.05):
        nd = self.n.new("ShaderNodeAmbientOcclusion")
        nd.samples = 16
        nd.inputs["Distance"].default_value = dist
        return nd.outputs["AO"]

    def arete(self, rayon=0.006):
        bv = self.n.new("ShaderNodeBevel")
        bv.samples = 8
        bv.inputs["Radius"].default_value = rayon
        geo = self.n.new("ShaderNodeNewGeometry")
        dp = self.n.new("ShaderNodeVectorMath")
        dp.operation = "DOT_PRODUCT"
        self.l.new(bv.outputs[0], dp.inputs[0])
        self.l.new(geo.outputs["Normal"], dp.inputs[1])
        return self.mr(self.math("SUBTRACT", 1.0, dp.outputs["Value"]), 0.004, 0.06)

    def bump(self, h, force=0.3, dist=0.003):
        nd = self.n.new("ShaderNodeBump")
        nd.inputs["Strength"].default_value = force
        nd.inputs["Distance"].default_value = dist
        self.l.new(h, nd.inputs["Height"])
        self.l.new(nd.outputs["Normal"], self.b.inputs["Normal"])

    def sortie(self, couleur, metal, rugo):
        self._in(self.b.inputs["Base Color"], couleur)
        self._in(self.b.inputs["Metallic"], metal)
        self._in(self.b.inputs["Roughness"], rugo)


OR = (226, 172, 62)


def or_couleur(nt):
    """Or des décorations : cavités brunies (AO), arêtes plus claires, grain fin. Renvoie (couleur, rugosité, bruit)."""
    ao = nt.ao(0.05)
    ar = nt.arete(0.006)
    nz = nt.bruit(nt.objco((60, 60, 60)), 1.0, 4.0, 0.6)
    c = nt.mix(nt.mr(ao, 0.25, 0.95), nt.col((128, 84, 24)), nt.col(OR))
    c = nt.mix(nt.math("MULTIPLY", ar, 0.65), c, nt.col((252, 218, 132)))
    c = nt.mix(nt.math("MULTIPLY", nz, 0.18), c, nt.col((200, 146, 46)))
    r = nt.math("ADD", 0.34, nt.math("MULTIPLY", nz, 0.06))
    r = nt.math("ADD", r, nt.math("MULTIPLY", nt.math("SUBTRACT", 1.0, ao), 0.08))
    r = nt.math("SUBTRACT", r, nt.math("MULTIPLY", ar, 0.04))
    return c, r, nz


def materiaux(img_motif):
    MAT = {}
    # --- or ciselé (guilloché léger : anneaux fins en relief)
    nt = NT("HQK_Or")
    c, r, nz = or_couleur(nt)
    wv = nt.n.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    try:
        wv.rings_direction = "SPHERICAL"
    except Exception:
        pass
    nt._in(wv.inputs["Vector"], nt.objco((1, 1, 1)))
    wv.inputs["Scale"].default_value = 70.0
    wv.inputs["Distortion"].default_value = 1.5
    nt.sortie(c, 1.0, r)
    nt.bump(nt.math("ADD", nt.math("MULTIPLY", wv.outputs["Fac"], 0.5), nt.math("MULTIPLY", nz, 0.5)), 0.12, 0.002)
    MAT["or"] = nt.m
    # --- or ciselé du médaillon : filet gravé près du bord, rayons guillochés autour des baies
    nt = NT("HQK_OrCisele")
    uvs, u, v = nt.uv()
    k = nt.math("SQRT", nt.math("ADD", nt.math("MULTIPLY", u, u), nt.math("MULTIPLY", v, v)))
    ang = nt.math("ARCTAN2", v, u)
    filet = nt.math("MULTIPLY", nt.mr(k, 0.775, 0.80), nt.math("SUBTRACT", 1.0, nt.mr(k, 0.825, 0.85)))
    ray = nt.math("ABSOLUTE", nt.math("SUBTRACT", nt.math("FRACT", nt.math("MULTIPLY", ang, 36.0 / (2 * math.pi))), 0.5))
    ray = nt.math("MULTIPLY", nt.mr(ray, 0.18, 0.32), nt.math("MULTIPLY", nt.mr(k, 0.20, 0.30), nt.math("SUBTRACT", 1.0, nt.mr(k, 0.70, 0.76))))
    c, r, nz = or_couleur(nt)
    c = nt.mix(nt.math("MULTIPLY", filet, 0.85), c, nt.col((110, 70, 18)))
    c = nt.mix(nt.math("MULTIPLY", ray, 0.25), c, nt.col((250, 214, 120)))
    nt.sortie(c, 1.0, nt.math("ADD", r, nt.math("MULTIPLY", filet, 0.12)))
    nt.bump(nt.math("SUBTRACT", nt.math("MULTIPLY", ray, 0.35), filet), 0.5, 0.002)
    MAT["cisele"] = nt.m
    # --- feuilles de houx : émail vert sapin serti d'or (bord, nervure, nervures secondaires)
    nt = NT("HQK_Houx")
    _, s, t = nt.uv()
    ab = nt.math("ABSOLUTE", s)
    bord = nt.mr(ab, 0.80, 0.87)
    nerv = nt.math("SUBTRACT", 1.0, nt.mr(ab, 0.055, 0.10))
    q = nt.math("FRACT", nt.math("ADD", nt.math("SUBTRACT", nt.math("MULTIPLY", t, 5.0), nt.math("MULTIPLY", ab, 0.85)), 0.3))
    dq = nt.math("MINIMUM", q, nt.math("SUBTRACT", 1.0, q))
    veine = nt.math("SUBTRACT", 1.0, nt.mr(dq, 0.03, 0.065))
    veine = nt.math("MULTIPLY", veine, nt.mr(ab, 0.10, 0.17))
    veine = nt.math("MULTIPLY", veine, nt.math("SUBTRACT", 1.0, nt.mr(ab, 0.68, 0.78)))
    veine = nt.math("MULTIPLY", veine, nt.math("SUBTRACT", 1.0, nt.mr(t, 0.84, 0.94)))
    gm = nt.math("MAXIMUM", nt.math("MAXIMUM", bord, nerv), veine)
    co, ro, nz = or_couleur(nt)
    em = nt.mix(nt.mr(ab, 0.15, 0.8), nt.col((36, 128, 74)), nt.col((22, 92, 54)))
    em = nt.mix(nt.math("MULTIPLY", nt.bruit(nt.objco((30, 30, 30)), 1.0, 2.0), 0.25), em, nt.col((30, 108, 64)))
    em = nt.mix(nt.mr(nt.ao(0.03), 0.3, 1.0), nt.col((12, 52, 30)), em)
    nt.sortie(nt.mix(gm, em, co), gm, nt.mix(gm, 0.30, ro, "FLOAT"))
    nt.bump(nt.math("ADD", gm, nt.math("MULTIPLY", nz, 0.1)), 0.55, 0.003)
    MAT["houx"] = nt.m
    # --- baies de houx (rouge brillant, petit calice sombre au bout)
    nt = NT("HQK_Baie")
    _, u, _ = nt.uv()
    cal = nt.mr(u, 0.955, 0.985)
    rouge = nt.mix(nt.mr(u, -0.8, 0.7), nt.col((150, 12, 24)), nt.col((214, 26, 40)))
    nt.sortie(nt.mix(cal, rouge, nt.col((70, 34, 22))), 0.0, nt.mix(cal, 0.25, 0.6, "FLOAT"))
    nt.bump(cal, 0.4, 0.002)
    MAT["baie"] = nt.m
    # --- piquants : châtaigne -> pointe givrée blanc-bleuté « sucrée » (UV_Motif.x = 0 base .. 1 pointe)
    nt = NT("HQK_Piquant")
    _, g, a = nt.uv()
    rp = nt.n.new("ShaderNodeValToRGB")
    nt._in(rp.inputs[0], g)
    el = rp.color_ramp.elements
    stops = [(0.0, (74, 45, 28)), (0.40, (110, 70, 44)), (0.585, (128, 86, 56)), (0.665, (206, 218, 234)), (0.80, (236, 244, 255)),
             (1.0, (246, 250, 255))]
    el[0].position, el[0].color = stops[0][0], srgb(stops[0][1])
    el[1].position, el[1].color = stops[-1][0], srgb(stops[-1][1])
    for (p, cc) in stops[1:-1]:
        e = el.new(p)
        e.color = srgb(cc)
    cmb = nt.n.new("ShaderNodeCombineXYZ")
    nt._in(cmb.inputs[0], nt.math("MULTIPLY", a, 36.0))
    nt._in(cmb.inputs[1], nt.math("MULTIPLY", g, 3.0))
    fib = nt.bruit(cmb.outputs[0], 1.0, 2.0, 0.5)
    vor = nt.n.new("ShaderNodeTexVoronoi")
    nt._in(vor.inputs["Vector"], nt.objco((1, 1, 1)))
    vor.inputs["Scale"].default_value = 260.0
    sucre = nt.math("MULTIPLY", nt.math("SUBTRACT", 1.0, nt.mr(vor.outputs["Distance"], 0.05, 0.16)), nt.mr(g, 0.62, 0.8))
    c = nt.mix(nt.math("MULTIPLY", nt.math("SUBTRACT", 1.0, nt.mr(g, 0.55, 0.72)), 0.22), rp.outputs[0], nt.col((60, 36, 22)))
    c = nt.mix(nt.math("MULTIPLY", fib, 0.35), c, nt.mix(nt.mr(g, 0.60, 0.68), nt.col((92, 58, 36)), nt.col((236, 244, 255))))
    c = nt.mix(nt.math("MULTIPLY", sucre, 0.5), c, nt.col((255, 255, 255)))
    c = nt.mix(nt.mr(nt.ao(0.03), 0.2, 1.0), nt.col((40, 26, 18)), c)
    rg = nt.math("SUBTRACT", nt.mix(nt.mr(g, 0.6, 0.8), 0.52, 0.6, "FLOAT"), nt.math("MULTIPLY", sucre, 0.2))
    nt.sortie(c, 0.0, rg)
    nt.bump(nt.math("ADD", nt.math("MULTIPLY", fib, 0.6), nt.math("MULTIPLY", sucre, 0.4)), 0.25, 0.002)
    MAT["piquant"] = nt.m
    # --- âme du manche : émail vert sapin satiné
    nt = NT("HQK_Sapin")
    nz = nt.bruit(nt.objco((25, 25, 25)), 1.0, 3.0)
    c = nt.mix(nt.math("MULTIPLY", nz, 0.4), nt.col((34, 120, 72)), nt.col((26, 98, 58)))
    c = nt.mix(nt.mr(nt.ao(0.04), 0.15, 0.9), nt.col((10, 44, 26)), c)
    nt.sortie(c, 0.0, 0.45)
    MAT["sapin"] = nt.m
    # --- ruban : laque rouge de Noël à paillettes fines, liserés dorés
    nt = NT("HQK_Ruban")
    _, u, v = nt.uv()
    bordr = nt.mr(nt.math("ABSOLUTE", v), 0.70, 0.79)
    vor = nt.n.new("ShaderNodeTexVoronoi")
    nt._in(vor.inputs["Vector"], nt.objco((1, 1, 1)))
    vor.inputs["Scale"].default_value = 340.0
    pail = nt.math("SUBTRACT", 1.0, nt.mr(vor.outputs["Distance"], 0.04, 0.12))
    laque = nt.mix(nt.math("MULTIPLY", pail, 0.35), nt.col((200, 32, 46)), nt.col((246, 92, 96)))
    laque = nt.mix(nt.mr(nt.ao(0.03), 0.2, 1.0), nt.col((90, 10, 18)), laque)
    co, ro, nz = or_couleur(nt)
    nt.sortie(nt.mix(bordr, laque, co), nt.mix(bordr, nt.math("ADD", 0.35, nt.math("MULTIPLY", pail, 0.3)), 1.0, "FLOAT"),
              nt.mix(bordr, nt.math("SUBTRACT", 0.40, nt.math("MULTIPLY", pail, 0.06)), ro, "FLOAT"))
    nt.bump(nt.math("ADD", bordr, nt.math("MULTIPLY", pail, 0.15)), 0.35, 0.002)
    MAT["ruban"] = nt.m
    # --- lame : acier givré (motif cuit en image dans l'espace de la lame)
    for cle, nom, k_givre, rug in (("lame", "HQK_LameGivre", 1.0, 0.34), ("poli", "HQK_LamePolie", 0.35, 0.32)):
        nt = NT(nom)
        uvs, _, _ = nt.uv()
        im = nt.n.new("ShaderNodeTexImage")
        im.image = img_motif
        im.interpolation = "Linear"
        im.extension = "EXTEND"
        nt.l.new(uvs, im.inputs["Vector"])
        sp = nt.n.new("ShaderNodeSeparateColor")
        nt.l.new(im.outputs["Color"], sp.inputs[0])
        fr, go, hz = sp.outputs[0], sp.outputs[1], sp.outputs[2]
        stri = nt.bruit(nt.objco((90, 2.5, 90)), 1.0, 2.0, 0.6)
        givre = nt.math("MULTIPLY", nt.math("MAXIMUM", fr, nt.math("MULTIPLY", hz, 0.62)), k_givre, clamp=True)
        acier = nt.mix(stri, nt.col((150, 172, 198) if cle == "lame" else (186, 204, 224)),
                       nt.col((176, 196, 220) if cle == "lame" else (208, 222, 238)))
        c = nt.mix(givre, acier, nt.col((238, 246, 255)))
        co, ro, _ = or_couleur(nt)
        c = nt.mix(go, c, co)
        met = nt.mix(go, nt.mix(givre, 1.0, 0.4, "FLOAT"), 1.0, "FLOAT")
        rg = nt.mix(go, nt.mix(givre, nt.math("ADD", rug, nt.math("MULTIPLY", stri, 0.04)), 0.55, "FLOAT"), 0.36, "FLOAT")
        nt.sortie(c, met, rg)
        h = nt.math("ADD", nt.math("MULTIPLY", fr, 0.8), nt.math("MULTIPLY", hz, 0.15))
        h = nt.math("ADD", h, nt.math("MULTIPLY", stri, 0.08))
        h = nt.math("SUBTRACT", h, nt.math("MULTIPLY", go, 0.35))
        nt.bump(h, 0.45, 0.0025)
        MAT[cle] = nt.m
    rep = NT("HQK_Repere")
    rep.sortie((1.0, 0.0, 1.0, 1.0), 0.0, 0.5)
    MAT["repere"] = rep.m
    return MAT


def creer_image_motif():
    arr = image_motif()
    H, W, _ = arr.shape
    img = bpy.data.images.get("HQK_Motif_Lame")
    if img is not None:
        bpy.data.images.remove(img)
    img = bpy.data.images.new("HQK_Motif_Lame", W, H, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate([arr, np.ones((H, W, 1), np.float32)], axis=2)
    img.pixels.foreach_set(rgba.astype(np.float32).ravel())
    img.pack()
    return img


# ================================================================== CONSTRUCTION
def construire():
    preparer()
    t0 = time.time()
    img = creer_image_motif()
    MAT = materiaux(img)
    print("  motif + matériaux %.1f s" % (time.time() - t0))
    construire_lame(MAT)
    construire_piquants(MAT)
    construire_garde(MAT)
    construire_manche(MAT)
    construire_pommeau(MAT)
    construire_grelot(MAT)
    for nom, pos in REPERES.items():
        marqueur(nom, pos, MAT)
    marqueur("AxeGrelot", PIVOT_GRELOT, MAT)
    print("  construction %.1f s" % (time.time() - t0))
    return objets()


# ================================================================== CONTRÔLES
PIECES_PERMISES = ("Teinte_Lame", "Grelot")
PREFIXES = ("Corps_", "Poli_", "Clair_")
INTERDITS = ("Reflet", "Eclat", "Bras", "Handle", "Neon", "Verre", "Aile", "Wing", "Reservoir", "Eau_", "Bordeaux",
             "Noir", "Rouge", "Fonce", "Acier", "Bordure")
MARQUEURS = ("Marqueur_Prise", "Marqueur_Haut", "Marqueur_Bout", "Marqueur_AxeGrelot")


def triangles(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def boite(o):
    pts = [o.matrix_world @ v.co for v in o.data.vertices]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def comparer_boites(mn, mx, bmn=LAME_BASE_MIN, bmx=LAME_BASE_MAX):
    c = [(a + b) / 2 for a, b in zip(mn, mx)]
    t = [b - a for a, b in zip(mn, mx)]
    bc = [(a + b) / 2 for a, b in zip(bmn, bmx)]
    bt = [b - a for a, b in zip(bmn, bmx)]
    ec_t = [100.0 * abs(x - y) / y for x, y in zip(t, bt)]
    ec_c = [100.0 * abs(x - y) / ty for x, y, ty in zip(c, bc, bt)]   # écart du centre en % de la taille
    return c, t, bc, bt, ec_c, ec_t


def pieces_maillage(objs):
    return {b: o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")}


def balayage_grelot(objs, angles=range(-60, 61, 5)):
    """Pour chaque angle, le grelot tourné autour de Marqueur_AxeGrelot (axe X) touche-t-il une autre pièce ?"""
    gre = objs["Grelot"]
    autres = [o for b, o in pieces_maillage(objs).items() if b != "Grelot"]
    arbres = []
    for o in autres:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        arbres.append((o.name, BVHTree.FromBMesh(bm)))
        bm.free()
    piv = Vector(PIVOT_GRELOT)
    res = {}
    for a in angles:
        bm = bmesh.new()
        bm.from_mesh(gre.data)
        bm.transform(Matrix.Translation(piv) @ Matrix.Rotation(math.radians(a), 4, "X") @ Matrix.Translation(-piv) @ gre.matrix_world)
        t = BVHTree.FromBMesh(bm)
        bm.free()
        res[a] = [n for (n, ar) in arbres if t.overlap(ar)]
    return res


def verifier(objs):
    err, info = [], []
    pieces = pieces_maillage(objs)
    for b in pieces:
        if not (b in PIECES_PERMISES or b.startswith(PREFIXES)):
            err.append("nom de pièce hors contrat : " + b)
        for x in INTERDITS:
            if x in b:
                err.append("sous-chaîne interdite « %s » dans %s" % (x, b))
    if "Teinte_Lame" not in pieces:
        err.append("Teinte_Lame absente")
    if not any(b.startswith("Corps_") for b in pieces):
        err.append("aucune pièce Corps_")
    for m in MARQUEURS:
        if m not in objs:
            err.append("repère absent : " + m)
    for nom, ref in REPERES.items():
        o = objs.get("Marqueur_" + nom)
        if o:
            mn, mx = boite(o)
            p = (mn + mx) / 2
            if (p - Vector(ref)).length > 0.0005:
                err.append("Marqueur_%s en %s (référence %s)" % (nom, tuple(round(v, 5) for v in p), ref))
    tri = {b: triangles(o) for b, o in pieces.items()}
    tot = sum(tri.values())
    if not (5000 <= tot <= 10000):
        err.append("triangles : %d hors budget 5 000-10 000" % tot)
    for b, n in tri.items():
        if n > 6000:
            err.append("%s : %d triangles (> 6 000)" % (b, n))
    for b, o in pieces.items():
        if o.location.length > 1e-6 or any(abs(r) > 1e-6 for r in o.rotation_euler) or any(abs(s - 1) > 1e-6 for s in o.scale):
            err.append(b + " : transformation non appliquée")
        if not o.data.materials or any(s.material is None for s in o.material_slots):
            err.append(b + " : slot de matériau vide")
    # boîte de Teinte_Lame = celle du couteau de base à 1 % près
    if "Teinte_Lame" in pieces:
        mn, mx = boite(pieces["Teinte_Lame"])
        c, t, bc, bt, ec_c, ec_t = comparer_boites(mn, mx)
        info.append("Teinte_Lame centre %s taille %s" % (tuple(round(v, 6) for v in c), tuple(round(v, 6) for v in t)))
        info.append("base        centre %s taille %s" % (tuple(round(v, 6) for v in bc), tuple(round(v, 6) for v in bt)))
        info.append("écarts : centre %s %% de la taille, taille %s %%" % (tuple(round(v, 3) for v in ec_c), tuple(round(v, 3) for v in ec_t)))
        if max(ec_c + ec_t) > 1.0:
            err.append("boîte de Teinte_Lame hors tolérance 1 %")
    # enveloppe : la lame et la crête restent dans la silhouette de la lame de base (± 4 mm)
    for b in ("Teinte_Lame", "Poli_Biseau", "Clair_Fil", "Poli_ContreTranchant", "Corps_Piquants"):
        if b in pieces:
            mn, mx = boite(pieces[b])
            if mn.y < -2.3 - 1e-4 or mx.z > Z_DOS + 0.004 or mn.z < Z_FIL - 0.004 or mx.x > 0.029 + 0.001 or mn.x < -0.030:
                err.append("%s sort de l'enveloppe de la lame : min %s max %s" % (b, tuple(round(v, 4) for v in mn), tuple(round(v, 4) for v in mx)))
    # pointe de la lame = Marqueur_Bout
    pts = [v.co for b in ZONES if b in pieces for v in pieces[b].data.vertices]
    if pts:
        p = min(pts, key=lambda c: c.y)
        info.append("pointe de la lame %s" % (tuple(round(v, 5) for v in p),))
        if (p - Vector(REPERES["Bout"])).length > 0.0005:
            err.append("la pointe n'est pas sur Marqueur_Bout")
    # manche : diamètre et longueur
    if "Corps_Manche" in pieces:
        mn, mx = boite(pieces["Corps_Manche"])
        info.append("manche : diamètre %.3f, longueur %.3f (de y %.3f à %.3f)" % (max(mx.x - mn.x, mx.z - mn.z), mx.y - mn.y, mn.y, mx.y))
    # grelot : balayage ±60°
    if "Grelot" in pieces:
        res = balayage_grelot(objs)
        libre = [a for a, l in res.items() if not l]
        bloque = {a: l for a, l in res.items() if l}
        amax = 0
        for a in range(0, 61, 5):
            if a in libre and -a in libre:
                amax = a
            else:
                break
        info.append("grelot : balancement libre jusqu'à ±%d° (testé de -60 à +60 par pas de 5°) ; contacts : %s" % (amax, bloque or "aucun"))
        if amax < 35:
            err.append("le grelot touche une pièce avant ±35°")
    print("VERIFICATION : %d erreur(s), %d triangles" % (len(err), tot))
    for b, n in sorted(tri.items(), key=lambda kv: -kv[1]):
        print("   %-24s %6d" % (b, n))
    for x in info:
        print("  · " + x)
    for e in err:
        print("  ERREUR " + e)
    return err, info, tri


# ================================================================== EN DIRECT : cadrer la vue
def montrer():
    if not EN_DIRECT:
        return
    try:
        for zone in bpy.context.screen.areas:
            if zone.type == "VIEW_3D":
                sp = zone.spaces.active
                sp.shading.type = "MATERIAL"
                sp.clip_start = 0.01
                r = sp.region_3d
                r.view_location = Vector((0.0, -0.75, 0.0))
                r.view_distance = 4.2
                r.view_rotation = Vector((1.0, -0.18, 0.32)).to_track_quat("Z", "Y")
        bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
    except Exception:
        pass


# ================================================================== CYCLES, UV, BAKE
def cycles(echantillons=32):
    s = SCENE
    s.render.engine = "CYCLES"
    s.cycles.samples = echantillons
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
                    s.cycles.device = "GPU"
                    return backend
            except Exception:
                continue
    except Exception:
        pass
    s.cycles.device = "CPU"
    return "CPU"


def textures(objs):
    return [o for b, o in pieces_maillage(objs).items()]


def uv_atlas(objs):
    """Atlas commun : smart project pour tout, puis les deux faces de la lame en bandes « vue de côté » (sans
    déformation, motif bien net), un peu plus de résolution pour la lame, puis pack de toutes les îles."""
    tex = textures(objs)
    for o in tex:
        me = o.data
        uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
        me.uv_layers.active = uv
        uv.active_render = True
    vl = VL
    for o in vl.objects:
        o.select_set(False)
    for o in tex:
        o.select_set(True)
    vl.objects.active = tex[0]
    with bpy.context.temp_override(active_object=tex[0], object=tex[0], selected_objects=tex, selected_editable_objects=tex):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.002, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")
    # densité actuelle (UV par unité de surface) mesurée sur les pièces hors lame
    aire_uv = aire_3d = 0.0
    for o in tex:
        if o.name in ZONES:
            continue
        me = o.data
        uvl = me.uv_layers["UVMap"].data
        for p in me.polygons:
            pts = [uvl[li].uv for li in p.loop_indices]
            a = 0.0
            for i in range(1, len(pts) - 1):
                a += abs((pts[i] - pts[0]).cross(pts[i + 1] - pts[0])) / 2
            aire_uv += a
            aire_3d += p.area
    k = math.sqrt(aire_uv / max(aire_3d, 1e-9)) * 1.30
    for o in tex:
        if o.name not in ZONES:
            continue
        me = o.data
        uvl = me.uv_layers["UVMap"].data
        # la lame est entièrement dépliée à la main (le smart project y couche des faces sur la tranche : îles
        # plates et très longues qui écrasaient tout l'atlas) : projection selon l'axe principal de chaque face
        for p in me.polygons:
            n = p.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for li in p.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                if ax == 0 and n.x > 0:
                    uvl[li].uv = (k * (co.y - Y_T), k * (co.z - ZB0))
                elif ax == 0:
                    uvl[li].uv = (k * (Y_R - co.y), k * (co.z - ZB0) + k * 0.5)
                elif ax == 2:
                    uvl[li].uv = (k * (co.y - Y_T), k * (co.x + 0.05) + k * (1.0 if n.z > 0 else 1.2))
                else:
                    uvl[li].uv = (k * (co.x + 0.05) + k * 2.0, k * (co.z - ZB0) + k * (1.5 if n.y > 0 else 1.9))
    # tout ramener dans la case 0-1 (même échelle pour tous) : le pack range chaque île dans la case UDIM la plus
    # proche, une île restée au-delà de u = 1 partirait dans la case 1002 (et le bake la replierait sur les autres)
    def toutes_uv():
        for o in tex:
            yield from o.data.uv_layers["UVMap"].data
    us = [d.uv.x for d in toutes_uv()]
    vs = [d.uv.y for d in toutes_uv()]
    u0, v0 = min(us), min(vs)
    ech = 0.98 / max(max(us) - u0, max(vs) - v0, 1e-6)
    for d in toutes_uv():
        d.uv = (0.01 + (d.uv.x - u0) * ech, 0.01 + (d.uv.y - v0) * ech)
    with bpy.context.temp_override(active_object=tex[0], object=tex[0], selected_objects=tex, selected_editable_objects=tex):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        # sélection UV = sélection du maillage (tout) : sinon les îles réécrites à la main peuvent rester hors du pack
        ts = SCENE.tool_settings
        sync = ts.use_uv_select_sync
        ts.use_uv_select_sync = True
        for o in tex:
            uvc = o.data.uv_layers["UVMap"]
            for attr in ("vertex_selection", "edge_selection"):
                for d in getattr(uvc, attr, []):
                    d.value = True
            for d in getattr(uvc, "pin", []):
                d.value = False
        try:
            # rotation « CARDINAL » (quarts de tour) : avec « ANY » le pack de Blender 5.3 laisse ici une île géante
            # et tasse tout le reste dans une colonne (3 % de remplissage) ; marge = 0,25 % de l'atlas (~5 px)
            bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="CARDINAL",
                                    margin_method="FRACTION", margin=0.0025, shape_method="CONCAVE")
        except TypeError:
            bpy.ops.uv.pack_islands(rotate=True, margin=0.0025)
        bpy.ops.object.mode_set(mode="OBJECT")
        ts.use_uv_select_sync = sync
    us = [d.uv.x for d in toutes_uv()]
    vs = [d.uv.y for d in toutes_uv()]
    aire = 0.0
    for o in tex:
        me = o.data
        uvl = me.uv_layers["UVMap"].data
        for po in me.polygons:
            pts = [uvl[li].uv for li in po.loop_indices]
            for i in range(1, len(pts) - 1):
                aire += abs((pts[i] - pts[0]).cross(pts[i + 1] - pts[0])) / 2
    print("  atlas UV : u [%.4f, %.4f]  v [%.4f, %.4f]  remplissage %.0f %%" % (min(us), max(us), min(vs), max(vs), 100 * aire))
    if min(us) < -1e-4 or min(vs) < -1e-4 or max(us) > 1.0001 or max(vs) > 1.0001:
        raise RuntimeError("atlas UV hors de la case 0-1")
    if aire < 0.25:
        raise RuntimeError("atlas UV trop peu rempli (%.0f %%)" % (100 * aire))
    return aire


def cuire(objs, res=RES_ATLAS, echantillons=48):
    """4 cartes : <TEX>_Couleur (sRGB), _Metal, _Rugosite, _Normale (tangente OpenGL Y+). Canal par canal en EMIT
    (même méthode que les autres skins), normale en NORMAL."""
    s = SCENE
    print("  bake sur", cycles(echantillons))
    s.render.bake.margin = 10
    atlas = textures(objs)
    mats = []
    for o in atlas:
        for sl in o.material_slots:
            if sl.material and sl.material not in mats:
                mats.append(sl.material)
    fichiers = []

    def image(nom, nc):
        im = bpy.data.images.get(nom)
        if im:
            bpy.data.images.remove(im)
        im = bpy.data.images.new(nom, res, res, alpha=False, float_buffer=False)
        im.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return im

    def un_bake(typ, im, canal):
        sauv = []
        for m in mats:
            n, l = m.node_tree.nodes, m.node_tree.links
            t = n.get("HQK_Bake") or n.new("ShaderNodeTexImage")
            t.name = "HQK_Bake"
            t.image = im
            n.active = t
            if canal:
                b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
                out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
                avant = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
                e = n.new("ShaderNodeEmission")
                src = b.inputs[canal]
                if src.is_linked:
                    l.new(src.links[0].from_socket, e.inputs["Color"])
                else:
                    v = src.default_value
                    e.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1.0)
                l.new(e.outputs[0], out.inputs["Surface"])
                sauv.append((m, avant, out, e))
        for o in VL.objects:
            o.select_set(False)
        for o in atlas:
            o.select_set(True)
        VL.objects.active = atlas[0]
        kw = dict(type=typ, margin=10, use_clear=True)
        if typ == "NORMAL":
            kw.update(normal_space="TANGENT")
        bpy.ops.object.bake(**kw)
        for m, avant, out, e in sauv:
            if avant is not None:
                m.node_tree.links.new(avant, out.inputs["Surface"])
            m.node_tree.nodes.remove(e)

    for nom, canal, nc, typ in (("Couleur", "Base Color", False, "EMIT"), ("Metal", "Metallic", True, "EMIT"),
                                ("Rugosite", "Roughness", True, "EMIT"), ("Normale", None, True, "NORMAL")):
        t0 = time.time()
        s.cycles.samples = echantillons if nom == "Couleur" else 16
        im = image(TEX + "_" + nom, nc)
        un_bake(typ, im, canal)
        f = os.path.join(DOSSIER, TEX + "_" + nom + ".png")
        im.filepath_raw = f
        im.file_format = "PNG"
        im.save()
        fichiers.append(f)
        print("  bake %-9s %.1f s -> %s" % (nom, time.time() - t0, f))
    for m in mats:
        x = m.node_tree.nodes.get("HQK_Bake")
        if x:
            m.node_tree.nodes.remove(x)
    plancher_rugosite()
    return fichiers


def plancher_rugosite(mini=0.30):
    """Piège Roblox : métal + rugosité < 0,3 = reflet du ciel tout blanc. Les seuls pixels concernés sont des bords
    d'îles (marges du bake) : on les remonte à 0,30 dans _Rugosite.png."""
    def charger(suf):
        im = bpy.data.images.load(os.path.join(DOSSIER, TEX + "_" + suf + ".png"), check_existing=False)
        im.colorspace_settings.name = "Non-Color"
        w, h = im.size
        return im, np.array(im.pixels[:], np.float32).reshape(h, w, 4)
    im_m, met = charger("Metal")
    im_r, rug = charger("Rugosite")
    bas = (met[..., 0] > 0.5) & (rug[..., 0] < mini)
    rug[bas, :3] = mini
    im_r.pixels.foreach_set(rug.ravel())
    im_r.filepath_raw = os.path.join(DOSSIER, TEX + "_Rugosite.png")
    im_r.file_format = "PNG"
    im_r.save()
    print("  rugosité : %d pixels métal remontés à %.2f" % (int(bas.sum()), mini))
    bpy.data.images.remove(im_m)
    bpy.data.images.remove(im_r)


def mat_cuit():
    nt = NT("HQK_Cuit")

    def tex(suf, nc):
        t = nt.n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(DOSSIER, TEX + "_" + suf + ".png"), check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        uvn = nt.n.new("ShaderNodeUVMap")
        uvn.uv_map = "UVMap"
        nt.l.new(uvn.outputs["UV"], t.inputs["Vector"])
        return t.outputs["Color"]
    nt.sortie(tex("Couleur", False), tex("Metal", True), tex("Rugosite", True))
    nm = nt.n.new("ShaderNodeNormalMap")
    nm.uv_map = "UVMap"
    nt.l.new(tex("Normale", True), nm.inputs["Color"])
    nt.l.new(nm.outputs["Normal"], nt.b.inputs["Normal"])
    return nt.m


def appliquer_cuit(objs):
    m = mat_cuit()
    for o in textures(objs):
        o.data.materials.clear()
        o.data.materials.append(m)
        for p in o.data.polygons:
            p.material_index = 0
    return m


# ================================================================== RENDUS
C_CAM = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))    # caméra Roblox -> monde Blender
L_MOD = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))    # modèle Blender -> repère Roblox de l'arme


def repere(pos, X, Y, Z):
    return Matrix(((X.x, Y.x, Z.x, pos.x), (X.y, Y.y, Z.y, pos.y), (X.z, Y.z, Z.z, pos.z), (0, 0, 0, 1)))


def look_at(pos, cible, haut=Vector((0, 1, 0))):
    """CFrame.lookAt de Roblox."""
    look = (cible - pos).normalized()
    droite = look.cross(haut).normalized()
    h = droite.cross(look)
    return repere(pos, droite, h, -look)


def valeurs_jeu():
    """Pose de repos du couteau en vue FPS, lue dans ArenaJeu.client.lua (valeurs actuelles du jeu)."""
    V = dict(main=Vector((1.415, -1.492, -4.041)), dir=Vector((-0.9776, -0.2049, -0.0473)),
             rx=Vector((-0.1533, 0.5401, 0.8275)), ry=Vector((0.144, -0.8163, 0.5594)),
             grip=Vector((0.202, 0.176, -0.089)), coude=Vector((0.9, -0.75, 0.8)), L=12.0,
             main_g=Vector((-2.415, -2.27, -3.87)), coude_g=Vector((-0.54, -0.471, 0.698)), roulis=0.133)
    try:
        t = open(LUA, encoding="utf-8").read()
        num = r"([-\d.]+)"
        vec = r"\(\s*" + num + r",\s*" + num + r",\s*" + num + r"\s*\)"
        m = re.search(r"local COUTEAU_MAIN = CFrame\.new" + vec, t)
        V["main"] = Vector([float(x) for x in m.groups()])
        m = re.search(r"local COUTEAU_DIR = Vector3\.new" + vec, t)
        V["dir"] = Vector([float(x) for x in m.groups()])
        m = re.search(r"local COUTEAU_ROT = CFrame\.fromMatrix\(Vector3\.zero,\s*Vector3\.new" + vec + r",\s*Vector3\.new" + vec, t)
        g = [float(x) for x in m.groups()]
        V["rx"], V["ry"] = Vector(g[:3]), Vector(g[3:])
        m = re.search(r"brasAccroche\(COUTEAU_MAIN,\s*COUTEAU_MAIN\.Position \+ Vector3\.new" + vec + r",\s*Vector3\.new" + vec
                      + r",\s*\"Bras\",\s*true,\s*\{\s*L\s*=\s*" + num, t)
        g = [float(x) for x in m.groups()]
        V["grip"], V["coude"], V["L"] = Vector(g[:3]), Vector(g[3:6]), g[6]
        m = re.search(r"local MAIN_GAUCHE = CFrame\.new" + vec, t)
        V["main_g"] = Vector([float(x) for x in m.groups()])
        m = re.search(r"brasAccroche\(MAIN_GAUCHE,\s*MAIN_GAUCHE\.Position,\s*Vector3\.new" + vec
                      + r",\s*\"BrasFixe\",\s*true,\s*\{\s*roulis\s*=\s*" + num, t)
        g = [float(x) for x in m.groups()]
        V["coude_g"], V["roulis"] = Vector(g[:3]), g[3]
        print("  valeurs du jeu lues dans ArenaJeu.client.lua")
    except Exception as e:
        print("  valeurs du jeu : repli sur les valeurs connues (", e, ")")
    return V


def monde_jeu(ciel=(0.42, 0.55, 0.78), force=0.9, soleil=3.2):
    w = bpy.data.worlds.new("HQK_Monde_Jeu")
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*ciel, 1.0)
    bg.inputs[1].default_value = force
    SCENE.world = w
    sd = bpy.data.lights.new("HQK_Soleil", "SUN")
    sd.energy = soleil
    so = bpy.data.objects.new("HQK_Soleil", sd)
    COLL.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
    return w, so


def importer(fbx):
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=fbx)
    nouv = [o for o in bpy.data.objects if o not in avant]
    for o in nouv:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        COLL.objects.link(o)
    VL.update()
    return nouv


def contour_freestyle(on=True, epaisseur=1.8):
    try:
        SCENE.render.use_freestyle = on
        if not on:
            return
        SCENE.render.line_thickness_mode = "ABSOLUTE"
        SCENE.render.line_thickness = epaisseur
        fs = VL.freestyle_settings
        ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("Contour")
        ls.select_by_visibility = True
        ls.select_by_edge_types = True
        for attr in ("select_silhouette", "select_border", "select_crease", "select_material_boundary", "select_edge_mark",
                     "select_contour", "select_suggestive_contour", "select_ridge_valley"):
            if hasattr(ls, attr):
                setattr(ls, attr, False)
        ls.select_external_contour = True
        if ls.linestyle is None:
            ls.linestyle = bpy.data.linestyles.new("HQK_Contour")
        ls.linestyle.color = (0, 0, 0)
        ls.linestyle.thickness = epaisseur
    except Exception as e:
        print("  (contour freestyle indisponible :", e, ")")


def rendu_vue_jeu(arme, fichier, echantillons=96, ciel=(0.42, 0.55, 0.78), soleil=3.2, contour=True):
    """Caméra FPS du jeu (FOV vertical 80°), couteau posé comme au repos dans ArenaJeu (COUTEAU_MAIN, COUTEAU_ROT),
    bras droit et bras gauche du jeu (Bras.fbx, brasAccroche) ; contour noir comme le Highlight du jeu."""
    V = valeurs_jeu()
    cycles(echantillons)
    SCENE.cycles.use_denoising = True
    SCENE.render.resolution_x, SCENE.render.resolution_y, SCENE.render.resolution_percentage = 1920, 1080, 100
    SCENE.view_settings.view_transform = "Standard"
    SCENE.view_settings.exposure = 0.0
    SCENE.render.film_transparent = False
    sauve = {o: o.matrix_world.copy() for o in arme}
    Zr = -V["dir"].normalized()
    R = repere(Vector((0, 0, 0)), V["rx"].normalized(), V["ry"].normalized(), Zr)
    F = Matrix.Translation(V["main"]) @ R
    for o in arme:
        o.matrix_world = C_CAM @ F @ L_MOD @ o.matrix_world
    temp = []
    w, so = monde_jeu(ciel, 0.9, soleil)
    temp.append(so)
    nt = NT("HQK_Peau")
    nt.sortie(srgb((196, 140, 104)), 0.0, 0.8)
    for cote in ("droite", "gauche"):
        nouv = importer(BRAS_FBX)
        temp += nouv
        bras = [o for o in nouv if o.type == "MESH" and not o.name.startswith("Marqueur")]
        for o in nouv:
            if o.name.startswith("Marqueur"):
                o.hide_render = True
        if cote == "droite":
            grip = V["main"] + V["grip"]
            e = V["coude"].normalized()
            cadre = look_at(grip, grip - e)
            S = Matrix.Diagonal((1.0, V["L"] / 4.8, 1.0, 1.0))
        else:
            grip = V["main_g"]
            e = V["coude_g"].normalized()
            cadre = look_at(grip, grip - e) @ Matrix.Rotation(V["roulis"], 4, "Z")
            S = Matrix.Identity(4)
        for o in bras:
            o.data.materials.clear()
            o.data.materials.append(nt.m)
            o.matrix_world = C_CAM @ cadre @ L_MOD @ S @ o.matrix_world
    cd = bpy.data.cameras.new("HQK_Cam_Jeu")
    cd.sensor_fit = "VERTICAL"
    cd.angle_y = math.radians(80.0)
    cd.clip_start = 0.05
    co = bpy.data.objects.new("HQK_Cam_Jeu", cd)
    COLL.objects.link(co)
    co.rotation_euler = (math.radians(90), 0, 0)
    temp.append(co)
    SCENE.camera = co
    contour_freestyle(contour)
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    SCENE.render.filepath = fichier
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    print("  rendu vue jeu %.1f s -> %s" % (time.time() - t0, fichier))
    contour_freestyle(False)
    for o in temp:
        supprimer(o) if o.type == "MESH" else bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.worlds.remove(w)
    for o, m in sauve.items():
        o.matrix_world = m


def charger_base(materiaux_jeu=True):
    """Knife.fbx (le couteau de base), avec des couleurs proches du jeu."""
    nouv = importer(KNIFE_FBX)
    cols = {"Teinte": ((196, 201, 209), 1.0, 0.3), "Poli": ((210, 214, 222), 1.0, 0.25), "Clair": ((236, 239, 243), 1.0, 0.2),
            "Bordeaux": ((112, 22, 58), 1.0, 0.35), "Noir": ((24, 24, 27), 0.0, 0.6), "Fonce": ((26, 27, 31), 1.0, 0.4),
            "Acier": ((138, 143, 151), 1.0, 0.35)}
    mats = {}
    for k, (c, mt, rg) in cols.items():
        nt = NT("HQK_Base_" + k)
        nt.sortie(srgb(c), mt, rg)
        mats[k] = nt.m
    garde = []
    for o in nouv:
        if o.type != "MESH":
            continue
        if o.name.startswith(("Marqueur", "Reflet")):
            o.hide_render = True
            continue
        if materiaux_jeu:
            m = next((mats[k] for k in mats if k in o.name), mats["Noir"])
            o.data.materials.clear()
            o.data.materials.append(m)
        garde.append(o)
    return nouv, garde


def rendu_vitrine(arme, dossier, prefixe="vitrine", echantillons=160, ambiance="studio", vue="Khronos PBR Neutral", exposition=-0.7,
                  plans=("hero", "profil", "detail"), grelot=True):
    """Studio de la skill blender-armes. Le couteau est posé dos en haut (lecture « hérisson »), le grelot tourné de
    180° autour de son anneau pour pendre vers le bas (dans le jeu il pend vers Z+, le bas de l'écran)."""
    G = {"__name__": "studio"}
    exec(compile(open(STUDIO, encoding="utf-8").read(), STUDIO, "exec"), G)
    gre = next((o for o in arme if o.name.startswith("Grelot")), None)
    piv = Vector(PIVOT_GRELOT)
    sauve = gre.matrix_world.copy() if gre else None
    if gre:
        gre.matrix_world = Matrix.Translation(piv) @ Matrix.Rotation(math.pi, 4, "X") @ Matrix.Translation(-piv) @ gre.matrix_world
    G["studio"](cibles=[o.name for o in arme], ambiance=ambiance, view=vue, exposition=exposition)
    sortie = G["rendre"](dossier, plans=list(plans), echantillons=echantillons, prefixe=prefixe,
                         vise_detail=(0.0, -0.50, 0.0))
    if grelot:                                       # gros plan du pommeau et du grelot
        G["camera"]("detail", (1920, 1080), (0.0, 0.70, -0.06))
        f = os.path.join(dossier, prefixe + "_grelot.png")
        SCENE.render.filepath = f
        bpy.ops.render.render(write_still=True)
        sortie.append(f)
    G["demonter"]()
    if gre:
        gre.matrix_world = sauve
    return sortie


def texte(contenu, pos, taille, couleur=(1, 1, 1)):
    cu = bpy.data.curves.new("HQK_Texte", "FONT")
    cu.body = contenu
    cu.size = taille
    o = bpy.data.objects.new("HQK_Texte", cu)
    COLL.objects.link(o)
    o.matrix_world = Matrix(((0, 0, 1, pos[0]), (1, 0, 0, pos[1]), (0, 1, 0, pos[2]), (0, 0, 0, 1)))
    cu.materials.append(mat_camera_seule("HQK_Texte_%d%d%d" % tuple(int(c * 9) for c in couleur), couleur, 1.0))
    return o


def mat_camera_seule(nom, couleur, force):
    """Émission vue par la caméra seulement (transparente pour les reflets et l'éclairage)."""
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    lp = n.new("ShaderNodeLightPath")
    em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*couleur, 1.0)
    em.inputs["Strength"].default_value = force
    tr = n.new("ShaderNodeBsdfTransparent")
    mx = n.new("ShaderNodeMixShader")
    l.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1])
    l.new(em.outputs[0], mx.inputs[2])
    l.new(mx.outputs[0], out.inputs["Surface"])
    return m


def cadre_boite(mn, mx, x, ep, couleur, nom):
    """Rectangle (contour) de la boîte (y, z) dans le plan x, en barres émissives."""
    mat = mat_camera_seule("HQK_Cadre_" + nom, couleur, 2.0)
    objs = []
    y0, y1, z0, z1 = mn.y, mx.y, mn.z, mx.z
    for (a, b) in (((y0, z0), (y1, z0)), ((y1, z0), (y1, z1)), ((y1, z1), (y0, z1)), ((y0, z1), (y0, z0))):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        cy, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ly, lz = abs(b[0] - a[0]) + ep, abs(b[1] - a[1]) + ep
        for v in bm.verts:
            v.co = Vector((x + v.co.x * 0.002, cy + v.co.y * ly, cz + v.co.z * lz))
        o = temp_obj("HQK_Cadre", bm, [mat])
        o.hide_render = False
        objs.append(o)
    return objs


def rendu_comparaison(arme, fichier, echantillons=48):
    """Profil orthographique : le couteau Hollyquill, le couteau de base par-dessus en rouge transparent, et les
    boîtes des deux Teinte_Lame (rouge épais = base, cyan fin = Hollyquill)."""
    cycles(echantillons)
    SCENE.cycles.use_denoising = True
    SCENE.render.resolution_x, SCENE.render.resolution_y, SCENE.render.resolution_percentage = 2400, 1000, 100
    SCENE.view_settings.view_transform = "Standard"
    SCENE.view_settings.exposure = 0.0
    temp = []
    w = bpy.data.worlds.new("HQK_Monde_Cmp")
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.05, 0.055, 0.065, 1.0)
    bg.inputs[1].default_value = 1.0
    SCENE.world = w
    for (rot, e) in (((math.radians(60), 0, math.radians(90)), 3.0), ((math.radians(120), 0, math.radians(70)), 1.2)):
        sd = bpy.data.lights.new("HQK_Soleil_Cmp", "SUN")
        sd.energy = e
        so = bpy.data.objects.new("HQK_Soleil_Cmp", sd)
        COLL.objects.link(so)
        so.rotation_euler = rot
        temp.append(so)
    nouv, base = charger_base(False)
    temp += nouv
    nt = NT("HQK_Base_Fantome")
    nt.sortie(srgb((255, 40, 40)), 0.0, 0.5)
    nt.b.inputs["Alpha"].default_value = 0.55
    nt.b.inputs["Emission Color"].default_value = srgb((255, 30, 30))
    nt.b.inputs["Emission Strength"].default_value = 0.25
    try:
        nt.m.surface_render_method = "BLENDED"
    except Exception:
        pass
    lame_base = None
    for o in base:
        o.data.materials.clear()
        o.data.materials.append(nt.m)
        o.matrix_world = Matrix.Translation((-0.45, 0, 0)) @ o.matrix_world      # derrière le Hollyquill
        if o.name.split(".")[0] == "Teinte_Lame":
            lame_base = o
    mine = next(o for o in arme if o.name == "Teinte_Lame")
    mn_m, mx_m = boite(mine)
    if lame_base:
        mn_b, mx_b = boite(lame_base)
        temp += cadre_boite(mn_b, mx_b, 0.6, 0.012, (1.0, 0.15, 0.15), "Base")
    temp += cadre_boite(mn_m, mx_m, 0.62, 0.004, (0.1, 0.95, 1.0), "Holly")
    c, t, bc, bt, ec_c, ec_t = comparer_boites(mn_m, mx_m)
    temp.append(texte("HOLLYQUILL (opaque)  +  couteau de base (rouge transparent)   |   boites Teinte_Lame : base = rouge epais, "
                      "Hollyquill = cyan fin", (0.7, -2.50, 0.60), 0.045))
    temp.append(texte("Teinte_Lame Hollyquill : centre (%.4f, %.4f, %.4f)  taille (%.4f, %.4f, %.4f)" % (*c, *t),
                      (0.7, -2.50, -0.56), 0.04))
    temp.append(texte("Teinte_Lame base       : centre (%.4f, %.4f, %.4f)  taille (%.4f, %.4f, %.4f)   ecart max %.3f %%"
                      % (*bc, *bt, max(ec_c + ec_t)), (0.7, -2.50, -0.64), 0.04))
    cd = bpy.data.cameras.new("HQK_Cam_Cmp")
    cd.type = "ORTHO"
    cd.ortho_scale = 3.75
    co = bpy.data.objects.new("HQK_Cam_Cmp", cd)
    COLL.objects.link(co)
    co.matrix_world = Matrix(((0, 0, 1, 6.0), (1, 0, 0, -0.68), (0, 1, 0, 0.0), (0, 0, 0, 1)))
    temp.append(co)
    for o in temp:
        if o.type in ("FONT", "MESH"):
            o.visible_glossy = False                  # pas de textes ni de cadres en reflet dans la lame
    SCENE.camera = co
    SCENE.render.filepath = fichier
    bpy.ops.render.render(write_still=True)
    print("  rendu comparaison ->", fichier)
    for o in temp:
        if o.name in bpy.data.objects:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.worlds.remove(w)


# ================================================================== EXPORT + CONTRÔLE DU FBX
def exporter(objs):
    liste = [o for b, o in objs.items() if o.type == "MESH"]
    for o in liste:
        me = o.data
        for nom in [u.name for u in me.uv_layers if u.name != "UVMap"]:
            me.uv_layers.remove(me.uv_layers[nom])
        for nom in [a.name for a in me.color_attributes]:
            me.color_attributes.remove(me.color_attributes[nom])
    for o in VL.objects:
        o.select_set(False)
    for o in liste:
        o.hide_set(False)
        o.select_set(True)
    VL.objects.active = liste[0]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
                             mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=True, path_mode="STRIP")
    print("EXPORT FBX :", FBX, os.path.getsize(FBX), "octets,", len(liste), "objets")


CODE_MESURE = r'''
import bpy, json, sys
from mathutils import Vector
res = {}
for cle, f in (("base", %r), ("hollyquill", %r)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    bpy.context.view_layer.update()
    d = {}
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        pts = [o.matrix_world @ v.co for v in o.data.vertices]
        mn = [min(p[i] for p in pts) for i in range(3)]
        mx = [max(p[i] for p in pts) for i in range(3)]
        d[o.name] = {"min": mn, "max": mx, "tris": sum(len(p.vertices) - 2 for p in o.data.polygons),
                     "uv": [u.name for u in o.data.uv_layers]}
    res[cle] = d
print("MESURE_JSON" + json.dumps(res))
'''


def mesurer_fbx():
    """Ré-importe Knife.fbx et Knife_Hollyquill.fbx dans un Blender à part et mesure leurs pièces (preuve)."""
    code = CODE_MESURE % (KNIFE_FBX, FBX)
    p = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-expr", code], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", timeout=300)
    for ligne in p.stdout.splitlines():
        if ligne.startswith("MESURE_JSON"):
            return json.loads(ligne[len("MESURE_JSON"):])
    print(p.stdout[-3000:], p.stderr[-3000:])
    raise RuntimeError("mesure du FBX impossible")


def ecrire_fiche(mes):
    def cb(d):
        mn, mx = d["min"], d["max"]
        return [round((a + b) / 2, 6) for a, b in zip(mn, mx)], [round(b - a, 6) for a, b in zip(mn, mx)]
    lc, lt = cb(mes["hollyquill"]["Teinte_Lame"])
    bc, bt = cb(mes["base"]["Teinte_Lame"])
    ec_t = [round(100 * abs(a - b) / b, 4) for a, b in zip(lt, bt)]
    ec_c = [round(100 * abs(a - b) / t, 4) for a, b, t in zip(lc, bc, bt)]
    g = mes["hollyquill"].get("Marqueur_AxeGrelot")
    axe = [round((a + b) / 2, 6) for a, b in zip(g["min"], g["max"])] if g else list(PIVOT_GRELOT)
    fiche = {
        "id": "Hollyquill",
        "modele": "KnifeMesh_Hollyquill",
        "lame": {"centre": lc, "taille": lt},
        "lame_base": {"centre": bc, "taille": bt},
        "ecart_lame_pct": {"centre_en_pct_de_la_taille": ec_c, "taille": ec_t, "max": max(ec_c + ec_t)},
        "grelot": {"axe": axe, "direction_axe": [1, 0, 0], "angle_max_deg": 35,
                   "repos": "pend vers Z+ du modèle (dos de la lame = bas de l'écran en vue FPS)"},
        "textures": {"couleur": TEX + "_Couleur.png", "metal": TEX + "_Metal.png", "rugosite": TEX + "_Rugosite.png",
                     "normale": TEX + "_Normale.png"},
        "unites": "studs = unités Blender du modèle (comme Knife.fbx) ; repère Blender (Roblox = (-x, z, y))",
        "mesure": "boîtes relevées en ré-important Knife.fbx et Knife_Hollyquill.fbx dans un Blender headless",
    }
    with open(os.path.join(DOSSIER, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    print("FICHE :", json.dumps(fiche, ensure_ascii=False))
    return fiche


def ecrire_triangles(tri, err, info, mes=None):
    lignes_ = ["Couteau HOLLYQUILL — triangles par pièce (repères exclus)", ""]
    for b, n in sorted(tri.items(), key=lambda kv: -kv[1]):
        lignes_.append("  %-24s %6d" % (b, n))
    lignes_.append("  %-24s %6d   (budget 5 000-10 000, aucune pièce > 6 000)" % ("TOTAL", sum(tri.values())))
    lignes_ += ["", "Vérifications : %d erreur(s)" % len(err)] + ["  ERREUR " + e for e in err] + ["  · " + x for x in info]
    if mes:
        lignes_ += ["", "Contrôle sur le FBX exporté (ré-import headless) :"]
        for b, d in sorted(mes["hollyquill"].items()):
            lignes_.append("  %-24s tris %5d  min %s  max %s  uv %s" % (b, d["tris"], [round(v, 4) for v in d["min"]],
                                                                   [round(v, 4) for v in d["max"]], d["uv"]))
    with open(os.path.join(DOSSIER, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lignes_) + "\n")


# ================================================================== PROGRAMME
if __name__ == "__main__":
    T0 = time.time()
    objs = construire()
    err, info, tri = verifier(objs)
    if EN_DIRECT:
        for d in list(COLL.objects):
            if d.name.startswith("Marqueur"):
                d.hide_set(True)
        montrer()
        print("HOLLYQUILL (en direct) : %d pièces, %d triangles" % (len(tri), sum(tri.values())))
    else:
        os.makedirs(RENDUS, exist_ok=True)
        arme = textures(objs)
        if "apercu" in ETAPES:
            d = os.path.join(RENDUS, "apercu")
            os.makedirs(d, exist_ok=True)
            rendu_vue_jeu(arme, os.path.join(d, "apercu_vue_jeu.png"), echantillons=48)
            rendu_vitrine(arme, d, prefixe="apercu", echantillons=48)
        if "tout" in ETAPES:
            uv_atlas(objs)
            cuire(objs)
            appliquer_cuit(objs)
            rendu_vue_jeu(arme, os.path.join(RENDUS, "vue_jeu.png"))
            rendu_vue_jeu(arme, os.path.join(RENDUS, "vue_jeu_sombre.png"), ciel=(0.16, 0.18, 0.24), soleil=1.6)
            rendu_vitrine(arme, RENDUS)
            rendu_comparaison(arme, os.path.join(RENDUS, "comparaison_base.png"))
            exporter(objs)
            mes = mesurer_fbx()
            ecrire_fiche(mes)
            ecrire_triangles(tri, err, info, mes)
            # le couteau de base dans la même vue de jeu (repère pour comparer)
            for o in arme:
                o.hide_render = True
            nouv, base = charger_base(True)
            rendu_vue_jeu(base, os.path.join(RENDUS, "vue_jeu_base.png"))
        else:
            ecrire_triangles(tri, err, info)
        print("TERMINÉ en %.0f s" % (time.time() - T0))
