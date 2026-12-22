# -*- coding: utf-8 -*-
"""Contrôles DAWNLOTUS sur le FBX réimporté dans un Blender vierge : noms, triangles, boîtes, coques fermées, couleurs et
normales, bouton fermé étanche (lancer de rayons), koï pliée sans entaille. Résultat écrit dans verification.json.
blender -b --factory-startup -P verifier_effets.py"""
import bpy
import json
import math
import os
import random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ICI = r"C:\Users\User\Documents\SixShots\blender\dawnlotus\effets"
O = {"__name__": "outils_effets"}
exec(compile(open(os.path.join(ICI, "outils_effets.py"), encoding="utf-8").read(), "outils_effets.py", "exec"), O)
O["vider"]()
OBJ = O["importer"]()
FI = O["lire_fiche"]()
TEM = json.load(open(os.path.join(ICI, "temoins.json"), encoding="utf-8"))
RES, ERR = {}, []
random.seed(7)

ATTENDUS = {"Petale_Ext": 260, "Petale_Mil": 240, "Petale_Int": 200, "Coeur_Lotus": 900, "Nenuphar": 220, "Petit_Lotus": 700, "Petale_Libre": 60, "Onde": 400,
            "Eau": 400, "Koi_Tete": 1100, "Koi_Corps": 1100, "Koi_Hanche": 1100, "Koi_Queue": 1100, "Koi_Voile_G": 160, "Koi_Voile_D": 160, "Libellule_Corps": 420,
            "Libellule_Voile_AvG": 60, "Libellule_Voile_AvD": 60, "Libellule_Voile_ArG": 60, "Libellule_Voile_ArD": 60}
REPERES = ["Marqueur_" + n for n in ("Origine", "Haut", "Avant", "Koi_1", "Koi_2", "Koi_3", "Libellule_AvG", "Libellule_AvD", "Libellule_ArG", "Libellule_ArD")]

# 1. noms, triangles, boîtes, coques
attendus = set(ATTENDUS) | set(REPERES)
if set(OBJ) != attendus:
    ERR.append("noms : manquants %s, en trop %s" % (sorted(attendus - set(OBJ)), sorted(set(OBJ) - attendus)))
tris = {n: len(o.data.polygons) for n, o in OBJ.items()}
for n, lim in ATTENDUS.items():
    if tris.get(n, 0) > lim:
        ERR.append("%s : %d triangles > %d" % (n, tris[n], lim))
if sum(tris[n] for n in ("Koi_Tete", "Koi_Corps", "Koi_Hanche", "Koi_Queue")) > 1100 or tris["Koi_Voile_G"] + tris["Koi_Voile_D"] > 160:
    ERR.append("koï hors budget")
ouvertes = {}
for n, o in OBJ.items():
    me = o.data
    cle = {}
    idx = [cle.setdefault(tuple(round(x, 5) for x in v.co), len(cle)) for v in me.vertices]
    dirige = {}
    for p in me.polygons:
        v = [idx[i] for i in p.vertices]
        for i in range(len(v)):
            e = (v[i], v[(i + 1) % len(v)])
            dirige[e] = dirige.get(e, 0) + 1
    k = sum(1 for (a, b) in dirige if (b, a) not in dirige)
    if k:
        ouvertes[n] = k
        ERR.append("%s : %d arêtes ouvertes" % (n, k))
    co = [v.co for v in me.vertices]
    mi, ma = [min(c[i] for c in co) for i in range(3)], [max(c[i] for c in co) for i in range(3)]
    f = FI["objets"][n]
    if max(abs(a - b) for a, b in zip(mi + ma, f["min"] + f["max"])) > 2e-4:
        ERR.append("%s : boîte différente de la fiche %s %s" % (n, mi, ma))
RES["triangles"] = {n: tris[n] for n in ATTENDUS}

# 2. couleurs et normales : témoins écrits avant l'export
pire, pire_n, nb, sans = 0, 0.0, 0, []
for n, l in TEM.items():
    me = OBJ[n].data
    if not me.color_attributes:
        sans.append(n)
        continue
    at = me.color_attributes[0]
    for i, pos, col, nor in l:
        co = me.vertices[me.loops[i].vertex_index].co
        if (co - Vector(pos)).length > 1e-4:
            ERR.append("%s : coin %d déplacé" % (n, i))
        c = [round(x * 255) for x in at.data[i].color_srgb[:3]]
        pire = max(pire, max(abs(a - b) for a, b in zip(c, col)))
        pire_n = max(pire_n, math.degrees(me.corner_normals[i].vector.angle(Vector(nor), 0.0)))
        nb += 1
if sans or pire > 2:
    ERR.append("couleurs : écart %d, sans couleur %s" % (pire, sans))
if pire_n > 1.0:
    ERR.append("normales : écart %.2f degrés" % pire_n)
RES["couleurs"] = {"coins_compares": nb, "ecart_maxi_sur_255": pire, "objets_sans_couleur": sans, "normales_ecart_maxi_deg": round(pire_n, 3),
                   "exemples": {n: [{"avant": e[2], "apres": [round(x * 255) for x in OBJ[n].data.color_attributes[0].data[e[0]].color_srgb[:3]]} for e in TEM[n][::8]]
                                for n in ("Petale_Ext", "Koi_Corps", "Nenuphar", "Eau")}}


# 3. bouton fermé
def arbre(liste):
    v, f = [], []
    for me, M in liste:
        b = len(v)
        v += [M @ x.co for x in me.vertices]
        f += [[b + i for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(v, f)


def boites(l):
    v, f = [], []
    for c, d in l:
        b = len(v)
        v += [c + Vector((x * d.x, y * d.y, z * d.z)) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        f += [[b + i for i in q] for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    return v, f


def cylindre(r, h, n=32, haut=None):
    pr = [(r, 0), (r, h)] if haut is None else haut
    v = [Vector((q * math.cos(2 * math.pi * k / n), q * math.sin(2 * math.pi * k / n), z)) for q, z in pr for k in range(n)]
    f = [[i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k] for i in range(len(pr) - 1) for k in range(n)]
    return v, f + [list(range((len(pr) - 1) * n, len(pr) * n))]


def test_bouton(petales, cible, n_dir=26, n_pts=700):
    """Rayons depuis des yeux placés tout autour (12 studs, du ras du sol à la verticale) vers des points pris sur la cible :
    part des rayons qui atteignent la cible sans rencontrer de pétale. Compte seulement les points visibles sans pétales."""
    v, f = cible
    tc = BVHTree.FromPolygons(v, f)
    aires = []
    for q in f:
        a = sum(((v[q[i]] - v[q[0]]).cross(v[q[i + 1]] - v[q[0]])).length / 2 for i in range(1, len(q) - 1))
        aires.append(a)
    tot, vus, fuites = 0, 0, []
    for el in (2, 8, 15, 25, 40, 60, 80):
        for k in range(n_dir):
            az = 2 * math.pi * (k + .37 * el) / n_dir
            e = math.radians(el)
            oeil = Vector((math.cos(az) * math.cos(e), math.sin(az) * math.cos(e), math.sin(e))) * 14 + Vector((0, 0, 2.0 if el > 5 else .6))
            for _ in range(n_pts // 7):
                q = random.choices(f, aires)[0]
                i = random.randrange(1, len(q) - 1)
                a, b = random.random(), random.random()
                if a + b > 1:
                    a, b = 1 - a, 1 - b
                p = v[q[0]] + (v[q[i]] - v[q[0]]) * a + (v[q[i + 1]] - v[q[0]]) * b
                d = (p - oeil).normalized()
                h = tc.ray_cast(oeil, d)
                if h[0] is None:
                    continue
                tot += 1
                g = petales.ray_cast(oeil, d)
                if g[0] is None or g[3] > h[3] - 1e-4:
                    vus += 1
                    fuites.append([round(x, 2) for x in h[0]])
    return tot, vus, fuites


H = 7.0
L = O["matrices_lotus"](FI, "ferme", H)
tout = arbre([(OBJ[n].data, M) for n, M in L if n != "Coeur_Lotus"])
ext = arbre([(OBJ[n].data, M) for n, M in L if n == "Petale_Ext"])
manne = boites(O["personnage"](H))
rond = cylindre(0, 0, haut=[(1.5, 0), (1.5, 4.6), (1.0, 4.75), (.72, 4.9), (.75, 5.4), (.62, 5.85), (.35, 6.0)])     # 3 de large dans tous les sens, tête ronde
dur = cylindre(1.5, 6.0)
RES["bouton_ferme"] = {}
for nom, A, C in (("mannequin 6x3 (bras, tête cubique), 3 rangs", tout, manne), ("mannequin 6x3, rang extérieur seul", ext, manne),
                  ("volume de révolution 3 de large à tête ronde, 3 rangs", tout, rond), ("volume de révolution, rang extérieur seul", ext, rond),
                  ("cylindre plein 3 x 6 (cas extrême), 3 rangs", tout, dur)):
    t, vu, fu = test_bouton(A, C)
    RES["bouton_ferme"][nom] = {"rayons": t, "trous": vu, "pourcentage": round(100 * vu / t, 3)}
    if vu:
        RES["bouton_ferme"][nom]["hauteur_mini_des_fuites"] = min(p[2] for p in fu)
    if vu and "cas extrême" not in nom:
        ERR.append("bouton : %s -> %d fuites, ex. %s" % (nom, vu, fu[:4]))
# trous du bouton lui-même : rayons qui traversent la fleur en visant son axe sans toucher un pétale
nb, trous = 0, 0
for _ in range(40000):
    z = random.uniform(.1, .93 * H)
    az, el = random.uniform(0, 2 * math.pi), random.uniform(0, math.radians(75))
    d = -Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    p = Vector((0, 0, z))
    nb += 1
    if tout.ray_cast(p - d * 20, d, 20)[0] is None:
        trous += 1
RES["bouton_ferme"]["rayons vers l'axe, du sol à 93 % de la hauteur"] = {"rayons": nb, "trous": trous, "pourcentage": round(100 * trous / nb, 3)}
RES["bouton_ferme"]["hauteur_du_bouton_en_studs"] = round(max((M @ v.co).z for n, M in L for v in OBJ[n].data.vertices), 2)

# 4. koï pliée : rayons vers chaque articulation, à +-40 degrés du plan de coupe ; rayon touché / rayon de la section
A = {i: Vector(FI["koi"]["articulations"]["Marqueur_Koi_%d" % i]) for i in (1, 2, 3)}
SUITE = ("Koi_Tete", "Koi_Corps", "Koi_Hanche", "Koi_Queue")
for i in A:
    m = OBJ["Marqueur_Koi_%d" % i]
    c = sum((v.co for v in m.data.vertices), Vector()) / 8
    if (c - A[i]).length > 1e-4:
        ERR.append("Marqueur_Koi_%d mal placé" % i)


def koi_pose(plis):
    """plis = [(angle Z, angle X)] par articulation. Matrices des 4 tronçons + repère de chaque articulation."""
    cur, out, rep = Matrix.Identity(4), [Matrix.Identity(4)], {}
    for i in (1, 2, 3):
        rep[i] = cur.copy()
        T = Matrix.Translation(A[i])
        cur = cur @ T @ Matrix.Rotation(math.radians(plis[i - 1][0]), 4, "Z") @ Matrix.Rotation(math.radians(plis[i - 1][1]), 4, "X") @ T.inverted()
        out.append(cur.copy())
    return out, rep


droit = {i: BVHTree.FromPolygons([v.co.copy() for v in OBJ[SUITE[i - 1]].data.vertices], [list(p.vertices) for p in OBJ[SUITE[i - 1]].data.polygons]) for i in A}
sec = {}
for i in A:                                                      # rayon de la section du corps, tous les 10 degrés
    sec[i] = []
    for k in range(36):
        u = Vector((math.sin(math.radians(k * 10)), 0, math.cos(math.radians(k * 10))))
        h = droit[i].ray_cast(A[i] + Vector((0, -1e-4, 0)) + u * .06 * 0, u)
        sec[i].append(h[3] if h[0] else None)
pire_pli, detail = 9.0, None
poses = [[(a, 0), (b, 0), (c, 0)] for a in (-25, 0, 25) for b in (-25, 0, 25) for c in (-25, 0, 25)]
poses += [[(0, a), (0, b), (0, c)] for a in (-25, 0, 25) for b in (-25, 0, 25) for c in (-25, 0, 25)]
poses += [[(a, a), (-a, a), (a, -a)] for a in (-17.5, 17.5)]
dos, rayons = 0, 0
for plis in poses:
    Ms, rep = koi_pose(plis)
    T = arbre([(OBJ[n].data, M) for n, M in zip(SUITE, Ms)])
    for i in A:
        c = rep[i] @ A[i]
        for k in range(36):
            th = math.radians(k * 10)
            for psi in range(-40, 41, 4):
                p = math.radians(psi)
                d = (rep[i].to_3x3() @ Vector((math.sin(th) * math.cos(p), math.sin(p), math.cos(th) * math.cos(p)))).normalized()
                h = T.ray_cast(c + d * .6, -d)
                rayons += 1
                if h[0] is None:
                    ERR.append("koï : rayon qui traverse, pli %s" % plis)
                    continue
                if h[1].dot(-d) > 0:
                    dos += 1
                r = (.6 - h[3]) / sec[i][k]
                if r < pire_pli:
                    pire_pli, detail = r, (plis, i, k * 10, psi)
RES["koi_pliee"] = {"poses": len(poses), "rayons": rayons, "faces_vues_a_l_envers": dos, "creux_maxi_pourcent_du_rayon": round(100 * (1 - pire_pli), 1), "pire_cas": str(detail)}
if pire_pli < .90 or dos:
    ERR.append("koï : creux %.1f %% (%s), %d faces à l'envers" % (100 * (1 - pire_pli), detail, dos))

# 5. repères de la libellule, pivots, tailles
for k, p in FI["libellule"]["charnieres"].items():
    c = sum((v.co for v in OBJ[k].data.vertices), Vector()) / 8
    if (c - Vector(p)).length > 1e-4:
        ERR.append(k + " mal placé")
dim = {n: [round(FI["objets"][n]["max"][i] - FI["objets"][n]["min"][i], 3) for i in range(3)] for n in ATTENDUS}
RES["tailles_xyz"] = dim
RES["erreurs"] = ERR
json.dump(RES, open(os.path.join(ICI, "verification.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in RES.items() if k != "erreurs"}, ensure_ascii=False, indent=1))
print("ERREURS : %d" % len(ERR))
for e in ERR[:20]:
    print("  -", e)
