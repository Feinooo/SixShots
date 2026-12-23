# -*- coding: utf-8 -*-
"""Contrôles MOSQUITO sur le FBX réimporté dans un Blender vierge : noms, triangles, boîtes, coques fermées, repères, tailles du contrat,
couleurs et normales (témoins écrits avant l'export), symétrie, et ce qui se touche dans la pose conseillée. Résultat : verification.json.
blender -b --factory-startup -P verifier_effets.py"""
import bpy
import json
import math
import os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

D = os.path.dirname(os.path.abspath(__file__))
lire = lambda n: json.load(open(os.path.join(D, n), encoding="utf-8"))
F, TEM, POSE = lire("fiche.json"), lire("temoins.json"), lire("pose_reine.json")
for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(D, "Mosquito_Effets.fbx"))
bpy.context.view_layer.update()
OBJ = {}
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix.Identity(4)
    OBJ[o.name] = o
RES, ERR = {}, []
R = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax)
Tr = Matrix.Translation

# ------------------------------------------------ 1. noms, triangles, boîtes, coques
CONTRAT = {"Reine_Corps": 1600, "Reine_Trompe": 350, "Lueur_Aiguille": 60, "Reine_Membrane_G": 500, "Reine_Membrane_D": 500, "Reine_Nervure_G": 700, "Reine_Nervure_D": 700, "Reine_Cuisse": 220,
           "Reine_Tibia": 220, "Reine_Tarse": 220, "Lueur_Yeux": 400, "Moustique": 260, "Moustique_Aile_G": 24, "Moustique_Aile_D": 24, "Moustique_Pose": 300, "Nervures_Corps": 600, "Perle": 120}
GROUPES = {"Reine_Abdomen_1..4": (["Reine_Abdomen_%d" % i for i in range(1, 5)], 900), "Lueur_Abdomen_1..4": (["Lueur_Abdomen_%d" % i for i in range(1, 5)], 500)}
NOMS = set(CONTRAT) | {n for l, _ in GROUPES.values() for n in l}
REPERES = {"Marqueur_" + n for n in ("Origine", "Haut", "Avant", "Trompe", "Trompe_Pointe", "AileReine_G", "AileReine_D", "Pose_Contact", *("Patte_%d" % i for i in range(1, 7)))}
if set(OBJ) != NOMS | REPERES:
    ERR.append("noms : manquants %s, en trop %s" % (sorted((NOMS | REPERES) - set(OBJ)), sorted(set(OBJ) - NOMS - REPERES)))
tris = {n: len(o.data.polygons) for n, o in OBJ.items()}
RES["triangles / budget"] = {n: "%d / %d" % (tris[n], b) for n, b in CONTRAT.items()}
RES["triangles / budget"].update({k: "%d / %d" % (sum(tris[n] for n in l), b) for k, (l, b) in GROUPES.items()})
ERR += ["%s : %d triangles > %d" % (n, tris[n], b) for n, b in CONTRAT.items() if tris[n] > b] + ["%s hors budget" % k for k, (l, b) in GROUPES.items() if sum(tris[n] for n in l) > b]
RES["triangles_total_sans_reperes"] = sum(tris[n] for n in NOMS)
B = {}
for n, o in OBJ.items():
    me, cle, dirige = o.data, {}, {}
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
        ERR.append("%s : %d arêtes ouvertes ou mal orientées" % (n, ouv))
    vol = sum(me.vertices[p.vertices[0]].co.dot(me.vertices[p.vertices[1]].co.cross(me.vertices[p.vertices[2]].co)) for p in me.polygons) / 6
    if vol <= 0:
        ERR.append("%s : volume %.2e, faces à l'envers" % (n, vol))
    co = [v.co for v in me.vertices]
    B[n] = [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]
    f = F["objets"][n]
    if max(abs(x - y) for x, y in zip(B[n][0] + B[n][1], f["min"] + f["max"])) > 2e-4:
        ERR.append("%s : boîte différente de la fiche" % n)
MARQ = {}
for n in REPERES & set(OBJ):
    MARQ[n] = sum((v.co for v in OBJ[n].data.vertices), Vector()) / len(OBJ[n].data.vertices)
    if (MARQ[n] - Vector(F["reperes"][n])).length > 1e-4:
        ERR.append(n + " mal placé")

# ------------------------------------------------ 2. tailles demandées
reine = [n for n in NOMS if n.startswith(("Reine_Corps", "Reine_Abdomen", "Reine_Trompe", "Lueur_Abdomen", "Lueur_Yeux"))]
long_ = max(B[n][1][1] for n in reine) - min(B[n][0][1] for n in reine)
env = B["Reine_Nervure_G"][1][0] - B["Reine_Nervure_D"][0][0]
RES["tailles"] = {"Reine, longueur": round(long_, 3), "Reine, envergure": round(env, 3), "Moustique, longueur": round(B["Moustique"][1][1] - B["Moustique"][0][1], 3), "Perle, longueur": round(B["Perle"][1][1] - B["Perle"][0][1], 3),
                  "Nervures_Corps, x y z": [round(B["Nervures_Corps"][1][i] - B["Nervures_Corps"][0][i], 3) for i in range(3)]}


def attendu(quoi, v, cible, tol):
    if abs(v - cible) > tol:
        ERR.append("%s : %.3f au lieu de %.3f" % (quoi, v, cible))


attendu("longueur de la Reine", long_, 1.0, .02)
attendu("envergure", env, 1.6, .02)
attendu("Perle", B["Perle"][1][1] - B["Perle"][0][1], 1, 1e-3)
for i in (0, 1, 2):
    attendu("Nervures_Corps axe %d" % i, B["Nervures_Corps"][1][i] - B["Nervures_Corps"][0][i], 1, .02)
for n in ("Reine_Cuisse", "Reine_Tibia", "Reine_Tarse", "Lueur_Aiguille"):
    attendu(n + " haut", B[n][1][2], 0, 1e-4)
    attendu(n + " bas", B[n][0][2], -1, 1e-4)
corps_m = [n for n in ("Moustique",)]
attendu("Moustique", B["Moustique"][1][1] - B["Moustique"][0][1], 1.0, .20)
for a, b in (("Reine_Membrane_G", "Reine_Membrane_D"), ("Reine_Nervure_G", "Reine_Nervure_D"), ("Moustique_Aile_G", "Moustique_Aile_D")):
    va = sorted((round(v.co.x, 4), round(v.co.y, 4), round(v.co.z, 4)) for v in OBJ[a].data.vertices)
    vb = sorted((round(-v.co.x, 4) + 0.0, round(v.co.y, 4), round(v.co.z, 4)) for v in OBJ[b].data.vertices)
    if max(abs(p - q) for x, y in zip(va, vb) for p, q in zip(x, y)) > 3e-4:
        ERR.append("%s et %s ne sont pas en miroir" % (a, b))
    if B[a][0][0] < -1e-4:
        ERR.append(a + " : pas du côté +X")

# ------------------------------------------------ 3. couleurs et normales
pire, pire_n, nb = 0, 0.0, 0
for n, l in TEM.items():
    me = OBJ[n].data
    if not me.color_attributes:
        ERR.append(n + " : sans couleur de sommet")
        continue
    at = me.color_attributes[0]
    for i, pos, col, nor in l:
        if (me.vertices[me.loops[i].vertex_index].co - Vector(pos)).length > 1e-4:
            ERR.append("%s : coin %d déplacé" % (n, i))
        pire = max(pire, max(abs(round(a * 255) - b) for a, b in zip(at.data[i].color_srgb[:3], col)))
        pire_n = max(pire_n, math.degrees(me.corner_normals[i].vector.angle(Vector(nor), 0.0)))
        nb += 1
if pire > 2:
    ERR.append("couleurs : écart %d" % pire)
if pire_n > 1.5:
    ERR.append("normales : écart %.2f degrés" % pire_n)
med = {}
for n in sorted(NOMS):
    c = [d.color_srgb[:3] for d in OBJ[n].data.color_attributes[0].data]
    if n.startswith("Lueur") and min(min(x) for x in c) < .99:
        ERR.append(n + " : pas blanc uni")
    if n in ("Nervures_Corps", "Perle") and max(max(x) - min(x) for x in c) > .01:
        ERR.append(n + " : pas en niveaux de gris")
    med[n] = [round(255 * sorted(x[i] for x in c)[len(c) // 2]) for i in range(3)]
RES["couleurs"] = {"coins_compares": nb, "ecart_maxi_sur_255": pire, "normales_ecart_maxi_deg": round(pire_n, 3), "couleur_mediane": med}

# ------------------------------------------------ 4. ce qui se touche
GEO = {n: ([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]) for n, o in OBJ.items()}


def arbre(nom, M=Matrix.Identity(4), garde=None):
    v, f = GEO[nom]
    return BVHTree.FromPolygons([M @ p for p in v], [q for q in f if garde is None or all(garde(v[i]) for i in q)])


def autour(p, r):
    return Tr(Vector(p)) @ r @ Tr(-Vector(p))


libre = lambda p: abs(p.x) > .15                                   # l'aile, sans son attache
corps = {n: arbre(n) for n in ("Reine_Corps", "Reine_Abdomen_1", "Reine_Abdomen_2", "Lueur_Yeux")}
touche = {}
for a in range(-30, 81, 5):
    for inc in (0, 20, 40):
        A = arbre("Reine_Membrane_G", autour(MARQ["Marqueur_AileReine_G"], R(-a, "Y") @ R(-inc, "X")), libre)
        for n, c in corps.items():
            if A.overlap(c):
                touche.setdefault(n, []).append((a, inc))
RES["aile_contre_le_corps (de -30 a +80 degres, incidence 0 a 40)"] = touche or "rien ne se touche"
if touche:
    ERR.append("l'aile touche %s" % touche)
bas = lambda p: p.z < MARQ["Marqueur_Trompe"].z - .03
touche = [a for a in range(-20, 46, 5) if arbre("Reine_Trompe", autour(MARQ["Marqueur_Trompe"], R(a, "X")), bas).overlap(corps["Reine_Corps"])]
RES["trompe_contre_le_corps (de -20 a +45 degres)"] = touche or "rien ne se touche"
if touche and min(abs(a) for a in touche) < 35:
    ERR.append("la trompe touche le corps à %s degrés" % touche)
# nervures posées sur la membrane : aucun point de nervure à plus de 0,008 de la membrane
m = arbre("Reine_Membrane_G")
e = max(m.find_nearest(v)[3] for v in GEO["Reine_Nervure_G"][0])
RES["nervures_a_la_membrane_ecart_maxi"] = round(e, 4)
if e > .012:
    ERR.append("nervures décollées de la membrane : %.4f" % e)
# la lumière du ventre : cachée du dessus, visible de dessous
coq = [arbre("Reine_Abdomen_%d" % i) for i in range(1, 5)] + [corps["Reine_Corps"]]
vus = {}
for nom, d in (("de dessus", Vector((0, 0, -1))), ("de cote", Vector((-1, 0, 0))), ("de dessous", Vector((0, 0, 1)))):
    t = v = 0
    for i in range(1, 5):
        L = arbre("Lueur_Abdomen_%d" % i)
        for x in range(-30, 31, 2):
            for y in range(0, 100):
                o = (Vector((x * .0022, .10 + y * .0058, 0)) if d.z else Vector((0, .10 + y * .0058, -.12 + x * .006))) - d * 1.0
                h = L.ray_cast(o, d, 3)
                if h[0] is None:
                    continue
                t += 1
                g = min([q[3] for q in (c.ray_cast(o, d, 3) for c in coq) if q[0] is not None] or [9])
                v += h[3] < g
    vus[nom] = "%.0f %%" % (100 * v / max(t, 1))
    if nom == "de dessus" and v > .02 * t or nom == "de dessous" and v < .6 * t:
        ERR.append("ventre lumineux vu %s : %s" % (nom, vus[nom]))
RES["ventre_lumineux_visible"] = vus

# ------------------------------------------------ 5. pose conseillée : pattes, personnage de 6 studs
K = POSE["echelle_K"]
M = Tr(Vector(POSE["origine"])) @ R(-POSE["tangage_deg"], "X") @ Matrix.Scale(K, 4)
tout = [M @ v for n in reine for v in GEO[n][0]]
lon, touche = {}, []


def boite(c, d):
    v = [Vector(c) + Vector((x * d[0], y * d[1], z * d[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    return BVHTree.FromPolygons(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])


HOMME = [boite((0, 0, 3.0), (2.0, .6, 3.0))]
AB = [arbre("Reine_Abdomen_%d" % i, M) for i in range(1, 5)]
AIL = [arbre("Reine_Membrane_" + c, M @ autour(MARQ["Marqueur_AileReine_" + c], R(-POSE["ailes_relevees_deg"] * s, "Y") @ R(-POSE["ailes_incidence_deg"], "X"))) for c, s in (("G", 1), ("D", -1))]
rayon = 0
for q, P in POSE["pattes"].items():
    pts = [M @ MARQ["Marqueur_Patte_" + q]] + [Vector(P[k]) for k in ("genou", "cheville", "pied")]
    lon["patte " + q] = [round((b - a).length, 2) for a, b in zip(pts, pts[1:])]
    rayon = max(rayon, max(math.hypot(p.x, p.y) for p in pts[1:]))
    for n, a, b in zip(("Reine_Cuisse", "Reine_Tibia", "Reine_Tarse"), pts, pts[1:]):
        L = (b - a).length
        T = arbre(n, Tr(a) @ (a - b).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(L, 4))
        for quoi, l in (("le personnage", HOMME), ("l'abdomen", AB), ("une aile", AIL)):
            if any(T.overlap(x) for x in l):
                touche.append("%s (patte %s) touche %s" % (n, q, quoi))
T = M @ autour(MARQ["Marqueur_Trompe"], R(POSE["trompe_deg"], "X"))
o, t, v = T @ MARQ["Marqueur_Trompe"], T @ MARQ["Marqueur_Trompe_Pointe"], Vector(POSE["aiguille_vers"])
ec = (v - o).cross((t - o).normalized()).length
if ec > .05:
    ERR.append("la trompe ne vise pas le point touché : écart %.2f stud" % ec)
bp = sorted(v_.z for v_ in GEO["Moustique_Pose"][0])[:7]
RES["moustique_pose, sept points les plus bas"] = [round(z, 4) for z in bp]
if bp[0] < -.262 - .012 or bp[5] > -.255:
    ERR.append("moustique posé : contacts %s" % bp)
RES["pose_conseillee"] = {"aiguille_longueur": round((v - t).length, 2), "ecart_trompe_cible": round(ec, 3), "longueurs_cuisse_tibia_tarse_studs": lon, "rayon_maxi_des_pattes": round(rayon, 2), "point_le_plus_haut_du_corps": round(max(p.z for p in tout), 2), "point_le_plus_haut_ailes_comprises": round(max((M @ autour(MARQ["Marqueur_AileReine_G"], R(-POSE["ailes_relevees_deg"], "Y") @ R(-POSE["ailes_incidence_deg"], "X")) @ v).z for v in GEO["Reine_Nervure_G"][0]), 2), "contacts": touche or "aucun"}
ERR += touche
RES["erreurs"] = ERR
json.dump(RES, open(os.path.join(D, "verification.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in RES.items() if k != "erreurs"}, ensure_ascii=False, indent=1))
print("ERREURS : %d" % len(ERR))
for e in ERR:
    print("  -", e)
