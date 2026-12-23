# -*- coding: utf-8 -*-
"""Contrôles CURSED TREASURE sur les DEUX FBX réimportés dans un Blender vierge : noms, triangles, boîtes, coques fermées, repères, tailles du
contrat, couleurs de sommet et normales (témoins écrits avant l'export), gris du FBX neutre, or caché coffre fermé, couvercle libre à 105 degrés,
mains posées sur le couvercle. Résultat : verification.json.
blender -b --factory-startup -P verifier_effets.py"""
import bpy
import json
import math
import os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

D = os.path.dirname(os.path.abspath(__file__))
lire = lambda n: json.load(open(os.path.join(D, n), encoding="utf-8"))
F, TEM, POSE = lire("fiche.json"), lire("temoins.json"), lire("pose_conseillee.json")
R = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax)
Tr = Matrix.Translation
RES, ERR = {}, []
CONTRAT = {"Coffre_Corps": 1500, "Coffre_Couvercle": 900, "Coffre_Or": 1100, "Lueur_Coffre": 60, "Lueur_Serrure": 80, "Capitaine_Tete": 1600, "Capitaine_Manteau": 1100, "Capitaine_Main_G": 700, "Capitaine_Main_D": 700,
           "Capitaine_Poing_D": 600, "Lueur_Orbites": 80, "Doublon": 700, "Doublon_Simple": 44, "Rose_Vents": 500, "Rose_Fleche": 60, "Fissures_Corps": 500}
REPERES = {"Marqueur_" + n for n in ("Origine", "Haut", "Avant", "Charniere", "Poignet_G", "Poignet_D", "Cou")}          # Cou : ajouté, pour pencher la tête
RUBANS = {"Rose_Vents", "Fissures_Corps"}                          # rubans minces à deux faces (volume nul)


def charger(fichier):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes):
        bpy.data.meshes.remove(m)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, fichier))
    bpy.context.view_layer.update()
    O = {}
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
        O[o.name] = o
    return O


def boite(o):
    co = [v.co for v in o.data.vertices]
    return [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]


def geometrie(OBJ, qui):
    if set(OBJ) != set(CONTRAT) | REPERES:
        ERR.append("%s, noms : manquants %s, en trop %s" % (qui, sorted((set(CONTRAT) | REPERES) - set(OBJ)), sorted(set(OBJ) - set(CONTRAT) - REPERES)))
    for n, o in OBJ.items():
        me, cle, dirige = o.data, {}, {}
        if n in CONTRAT and len(me.polygons) > CONTRAT[n]:
            ERR.append("%s, %s : %d triangles > %d" % (qui, n, len(me.polygons), CONTRAT[n]))
        idx = [cle.setdefault(tuple(round(x, 5) for x in v.co), len(cle)) for v in me.vertices]
        for p in me.polygons:
            v = [idx[i] for i in p.vertices]
            if len(v) != 3:
                ERR.append(n + " : face non triangulaire")
            if len(set(v)) == 3:
                for i in range(3):
                    e = (v[i], v[(i + 1) % 3])
                    dirige[e] = dirige.get(e, 0) + 1
        ouv = sum(1 for (a, b), k in dirige.items() if dirige.get((b, a), 0) != k)
        if ouv:
            ERR.append("%s, %s : %d arêtes ouvertes ou mal orientées" % (qui, n, ouv))
        vol = sum(me.vertices[p.vertices[0]].co.dot(me.vertices[p.vertices[1]].co.cross(me.vertices[p.vertices[2]].co)) for p in me.polygons) / 6
        if vol <= 0 and n not in RUBANS:
            ERR.append("%s, %s : volume %.2e, faces à l'envers" % (qui, n, vol))
        f, (lo, hi) = F["objets"][n], boite(o)
        if max(abs(x - y) for x, y in zip(lo + hi, f["min"] + f["max"])) > 2e-4 or len(me.polygons) != f["triangles"]:
            ERR.append("%s, %s : différent de la fiche" % (qui, n))
        if n.startswith("Marqueur_") and (sum((v.co for v in me.vertices), Vector()) / len(me.vertices) - Vector(F["reperes"][n])).length > 1e-4:
            ERR.append("%s, %s mal placé" % (qui, n))


def couleurs(OBJ, T, qui):
    pire, pire_n, nb, sans = 0, 0.0, 0, []
    for n, l in T.items():
        me = OBJ[n].data
        if not me.color_attributes:
            sans.append(n)
            continue
        at = me.color_attributes[0]
        for i, pos, col, nor in l:
            if (me.vertices[me.loops[i].vertex_index].co - Vector(pos)).length > 1e-4:
                ERR.append("%s, %s : coin %d déplacé" % (qui, n, i))
            pire = max(pire, max(abs(round(a * 255) - b) for a, b in zip(at.data[i].color_srgb[:3], col)))
            pire_n = max(pire_n, math.degrees(me.corner_normals[i].vector.angle(Vector(nor), 0.0)))
            nb += 1
    med, ecart_gris, blancs = {}, 0.0, []
    for n in CONTRAT:
        if n in sans:
            continue
        c = [d.color_srgb[:3] for d in OBJ[n].data.color_attributes[0].data]
        ecart_gris = max(ecart_gris, max(max(x) - min(x) for x in c))
        if n.startswith("Lueur"):
            (blancs if min(min(x) for x in c) > .99 else ERR).append(n if min(min(x) for x in c) > .99 else "%s, %s : pas blanc uni" % (qui, n))
        med[n] = [round(255 * sorted(x[i] for x in c)[len(c) // 2]) for i in range(3)]
    if sans:
        ERR.append("%s, sans couleur de sommet : %s" % (qui, sans))
    if pire > 2:
        ERR.append("%s, couleurs : écart %d" % (qui, pire))
    if pire_n > 1.5:
        ERR.append("%s, normales : écart %.2f degrés" % (qui, pire_n))
    return {"objets_avec_couleur": len(T) - len(sans), "coins_compares": nb, "ecart_maxi_sur_255": pire, "normales_ecart_maxi_deg": round(pire_n, 3), "saturation_maxi_sur_255": round(255 * ecart_gris), "lueurs_blanches": blancs, "couleur_mediane": med}


# ------------------------------------------------ 1. le FBX neutre, puis le FBX en couleurs (il reste chargé pour la suite)
NEU = charger("Pirate_Effets_neutres.fbx")
geometrie(NEU, "neutres")
RES["neutres"] = couleurs(NEU, TEM["neutres"], "neutres")
if RES["neutres"]["saturation_maxi_sur_255"] > 1:
    ERR.append("neutres : il reste de la couleur (%d)" % RES["neutres"]["saturation_maxi_sur_255"])
lin = lambda c: c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
lum = lambda c: .2126 * lin(c[0]) + .7152 * lin(c[1]) + .0722 * lin(c[2])
LN = {n: [lum(d.color_srgb) for d in NEU[n].data.color_attributes[0].data] for n in CONTRAT}
OBJ = charger("Pirate_Effets.fbx")
geometrie(OBJ, "couleurs")
RES["couleurs"] = couleurs(OBJ, TEM["couleurs"], "couleurs")
e = max(abs(a - lum(d.color_srgb)) for n in CONTRAT for a, d in zip(LN[n], OBJ[n].data.color_attributes[0].data))
RES["neutres"]["ecart_maxi_de_luminance_avec_les_couleurs"] = round(e, 4)
if e > .012:
    ERR.append("neutres : luminance différente (%.3f)" % e)
RES["triangles / budget"] = {n: "%d / %d" % (len(OBJ[n].data.polygons), b) for n, b in CONTRAT.items()}
RES["triangles_total_sans_reperes"] = sum(len(OBJ[n].data.polygons) for n in CONTRAT)

# ------------------------------------------------ 2. tailles demandées
B = {n: boite(o) for n, o in OBJ.items()}
MARQ = {n: sum((v.co for v in OBJ[n].data.vertices), Vector()) / len(OBJ[n].data.vertices) for n in REPERES}
dim = lambda n, i: B[n][1][i] - B[n][0][i]


def attendu(quoi, v, cible, tol):
    RES.setdefault("tailles", {})[quoi] = round(v, 4)
    if abs(v - cible) > tol:
        ERR.append("%s : %.3f au lieu de %.3f" % (quoi, v, cible))


CO = ("Coffre_Corps", "Coffre_Couvercle", "Coffre_Or")
attendu("coffre, largeur", max(B[n][1][0] for n in CO) - min(B[n][0][0] for n in CO), 1, .002)
attendu("coffre, dessous", min(B[n][0][2] for n in CO), 0, .001)
attendu("Capitaine, bas du manteau", B["Capitaine_Manteau"][0][2], 0, .001)
attendu("Capitaine, sommet du tricorne", B["Capitaine_Tete"][1][2], 1, .002)
attendu("Doublon, diametre", max(dim("Doublon", 0), dim("Doublon", 2)), 1, .015)
attendu("Doublon_Simple, diametre", max(dim("Doublon_Simple", 0), dim("Doublon_Simple", 2)), 1, .02)
attendu("Rose_Vents, diametre", dim("Rose_Vents", 0), 1, .002)
attendu("Rose_Vents, epaisseur", dim("Rose_Vents", 2), .01, .001)
attendu("Fissures_Corps, hauteur", dim("Fissures_Corps", 2), 1, .002)
attendu("Fissures_Corps, rayon", max(math.hypot(v.co.x, v.co.y) for v in OBJ["Fissures_Corps"].data.vertices), .5, .008)

# ------------------------------------------------ 3. ce qui se touche
GEO = {n: ([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]) for n, o in OBJ.items()}


def arbre(nom, M=Matrix.Identity(4), garde=None):
    v, f = GEO[nom]
    return BVHTree.FromPolygons([M @ p for p in v], [q for q in f if garde is None or all(garde(v[i]) for i in q)])


def autour(p, r):
    return Tr(Vector(p)) @ r @ Tr(-Vector(p))


H = MARQ["Marqueur_Charniere"]
couv = lambda a: autour(H, R(-a, "X"))
n = len(arbre("Coffre_Couvercle").overlap(arbre("Coffre_Or")))
RES["or_contre_le_couvercle_ferme"] = n or "ne se touchent pas"
if n:
    ERR.append("l'or traverse le couvercle fermé (%d croisements)" % n)
# coffre fermé : l'or et la nappe de lumière ne se voient d'aucun côté
murs, vu = [arbre("Coffre_Corps"), arbre("Coffre_Couvercle")], {}
for quoi in ("Coffre_Or", "Lueur_Coffre"):
    t = c = 0
    for k in range(0, 360, 15):
        for h in (-10, 0, 10, 25, 50, 85):
            d = Vector((math.sin(math.radians(k)) * math.cos(math.radians(h)), -math.cos(math.radians(k)) * math.cos(math.radians(h)), math.sin(math.radians(h))))
            for v in GEO[quoi][0][::3]:
                t += 1
                c += all(m.ray_cast(v + d * .002, d, 5)[0] is None for m in murs)
    vu[quoi] = "%.2f %%" % (100 * c / t)
    if c > .002 * t:
        ERR.append("%s visible coffre fermé : %s" % (quoi, vu[quoi]))
RES["visible_coffre_ferme"] = vu
loin = lambda p: (p - Vector((p.x, H.y, H.z))).length > .06        # le couvercle, sans sa charnière
touche = [a for a in range(5, 106, 10) if arbre("Coffre_Couvercle", couv(a), loin).overlap(arbre("Coffre_Corps"))]
RES["couvercle_contre_la_caisse (de 5 a 105 degres, hors charniere)"] = touche or "rien ne se touche"
if touche:
    ERR.append("le couvercle traverse la caisse à %s degrés" % touche)
touche = [a for a in range(5, 106, 10) if arbre("Coffre_Couvercle", couv(a)).overlap(arbre("Coffre_Or"))]
RES["couvercle_contre_l_or (de 5 a 105 degres)"] = touche or "rien ne se touche"
if touche:
    ERR.append("le couvercle traverse l'or à %s degrés" % touche)

# ------------------------------------------------ 4. pose conseillée : les mains sur le couvercle fermé
KO, KA = POSE["echelle_coffre"], POSE["echelle_capitaine"]
MC, MA = Tr(Vector(POSE["coffre"])) @ Matrix.Scale(KO, 4), Tr(Vector(POSE["capitaine"])) @ Matrix.Scale(KA, 4)
L = arbre("Coffre_Couvercle", MC)
q = next(v for k, v in POSE["mains"].items() if k.startswith("claque"))
RES["mains_sur_le_couvercle, ecart mini en studs"] = {}
for c in "GD":
    M = Tr(Vector(q[c]["deplace"])) @ MA @ autour(MARQ["Marqueur_Poignet_" + c], R(q[c]["ry"], "Y") @ R(q[c]["rx"], "X"))
    e = min(L.find_nearest(M @ v)[3] for v in GEO["Capitaine_Main_" + c][0])
    RES["mains_sur_le_couvercle, ecart mini en studs"][c] = round(e, 3)
    if e > .08:
        ERR.append("main %s à %.2f stud du couvercle" % (c, e))
RES["erreurs"] = ERR
json.dump(RES, open(os.path.join(D, "verification.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("VERIF " + json.dumps({k: v for k, v in RES.items() if k != "erreurs"}, ensure_ascii=False))
print("ERREURS : %d" % len(ERR))
for e in ERR:
    print("  -", e)
