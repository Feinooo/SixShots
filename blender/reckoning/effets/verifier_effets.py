# -*- coding: utf-8 -*-
"""Contrôles RECKONING sur le FBX réimporté dans un Blender vierge, avec les formules du code (poses.py) :
noms, triangles, boîtes, coques fermées, repères, couleurs et normales ; puis traversées image par image (fléau / pied, paupières,
plateaux, mannequin de 6 studs, bras du Juge, maillet). Résultat : verification.json.
blender -b --factory-startup -P verifier_effets.py"""
import bpy
import json
import math
import os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ICI = r"C:\Users\User\Documents\SixShots\blender\reckoning\effets"
Z = {"__name__": "poses"}
exec(compile(open(os.path.join(ICI, "poses.py"), encoding="utf-8").read(), "poses.py", "exec"), Z)
for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o, do_unlink=True)
OBJ = Z["importer"]()
F = Z["Fiche"]()
TEM = json.load(open(os.path.join(ICI, "temoins.json"), encoding="utf-8"))
RES, ERR, NOTE = {}, [], []

BUDGET = {"Balance_Pied": 1100, "Balance_Fleau": 700, "Balance_Paupiere_H": 400, "Balance_Paupiere_B": 400, "Lueur_Balance_Oeil": 400, "Balance_Plateau": 700,
          "Maillet_Tete": 700, "Maillet_Manche": 400, "Lueur_Maillet": 160, "Juge_Robe": 1800, "Juge_Capuchon": 900, "Juge_Etole": 400, "Juge_Epaule_D": 1100, "Juge_Bras_D": 1100,
          "Juge_Bras_G": 700, "Lueur_Juge_Oeil": 120, "Juge_Paupiere_H": 200, "Juge_Paupiere_B": 200, "Sceau": 350, "Sceau_Eclat_1": 400, "Sceau_Eclat_2": 400, "Sceau_Eclat_3": 400,
          "Sceau_Eclat_4": 400, "Feuille_Or": 40, "Eclat_Marbre": 40, "Astre": 200, "Lueur_Couronne": 500}
ENSEMBLE = {"oeil de la balance": (("Balance_Paupiere_H", "Balance_Paupiere_B", "Lueur_Balance_Oeil"), 400), "bras droit": (("Juge_Epaule_D", "Juge_Bras_D"), 1100),
            "paupières du Juge": (("Juge_Paupiere_H", "Juge_Paupiere_B"), 200), "éclats du sceau": (tuple("Sceau_Eclat_%d" % i for i in range(1, 5)), 400)}
REPERES = ["Marqueur_" + n for n in ("Origine", "Haut", "Avant", "Fleau", "Crochet_G", "Crochet_D", "Epaule_D", "Coude_D", "Main_D")]

# ------------------------------------------------ 1. noms, triangles, boîtes, coques
if set(OBJ) != set(BUDGET) | set(REPERES):
    ERR.append("noms : manquants %s, en trop %s" % (sorted((set(BUDGET) | set(REPERES)) - set(OBJ)), sorted(set(OBJ) - set(BUDGET) - set(REPERES))))
tris = {n: len(o.data.polygons) for n, o in OBJ.items()}
RES["triangles / budget"] = {n: "%d / %d" % (tris[n], b) for n, b in BUDGET.items() if not any(n in q[0] for q in ENSEMBLE.values())}
for n, b in BUDGET.items():
    if tris[n] > b:
        ERR.append("%s : %d triangles > %d" % (n, tris[n], b))
for k, (l, b) in ENSEMBLE.items():
    t = sum(tris[n] for n in l)
    RES["triangles / budget"][k + " (total)"] = "%d / %d" % (t, b)
    if t > b:
        ERR.append("%s : %d > %d" % (k, t, b))
RES["triangles_total"] = sum(tris[n] for n in BUDGET)
for n, o in OBJ.items():
    me = o.data
    cle, dirige = {}, {}
    idx = [cle.setdefault(tuple(round(x, 5) for x in v.co), len(cle)) for v in me.vertices]
    for p in me.polygons:
        v = [idx[i] for i in p.vertices]
        if len(v) != 3:
            ERR.append(n + " : face non triangulaire")
        if len(set(v)) < 3:
            continue
        for i in range(3):
            e = (v[i], v[(i + 1) % 3])
            dirige[e] = dirige.get(e, 0) + 1
    ouv = sum(1 for (a, b), k in dirige.items() if dirige.get((b, a), 0) != k)
    if ouv:
        ERR.append("%s : %d arêtes ouvertes ou mal orientées" % (n, ouv))
    co = [v.co for v in me.vertices]
    b = [min(c[i] for c in co) for i in range(3)] + [max(c[i] for c in co) for i in range(3)]
    f = F.o[n]
    if max(abs(x - y) for x, y in zip(b, f["min"] + f["max"])) > 2e-4:
        ERR.append("%s : boîte différente de la fiche" % n)
for n in REPERES:
    c = sum((v.co for v in OBJ[n].data.vertices), Vector()) / len(OBJ[n].data.vertices)
    if (c - Vector(F.f["reperes"][n])).length > 1e-4:
        ERR.append(n + " mal placé")
RES["tailles_xyz"] = {n: [round(F.o[n]["max"][i] - F.o[n]["min"][i], 3) for i in range(3)] for n in BUDGET}

# ------------------------------------------------ 2. couleurs et normales : témoins écrits avant l'export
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
sombre = {}
for n in BUDGET:
    if n.startswith("Lueur"):
        if any(min(c.color_srgb[:3]) < .99 for c in OBJ[n].data.color_attributes[0].data):
            ERR.append(n + " : pas blanc uni")
        continue
    l = sorted(max(c.color_srgb[:3]) * 255 for c in OBJ[n].data.color_attributes[0].data)
    sombre[n] = [round(l[0]), round(l[len(l) // 2]), round(l[-1])]
RES["couleurs"] = {"coins_compares": nb, "ecart_maxi_sur_255": pire, "normales_ecart_maxi_deg": round(pire_n, 3), "luminosite_mini_mediane_maxi": sombre}

# ------------------------------------------------ 3. traversées
GEO = {n: ([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]) for n, o in OBJ.items()}


def arbre(nom, M):
    v, f = GEO[nom]
    return BVHTree.FromPolygons([M @ p for p in v], f)


def boites(l, M):
    v, f = [], []
    for c, d in l:
        b = len(v)
        v += [M @ (c + Vector((x * d.x, y * d.y, z * d.z))) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        f += [[b + i for i in q] for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    return BVHTree.FromPolygons(v, f)


def croise(a, b):
    return len(a.overlap(b))


def croise_sans_pointe(P, n1, n2, pointes, eps):
    """Les deux paupières partagent leurs deux pointes, sur l'axe : on ignore les paires de triangles qui se touchent là."""
    M, N = P[(n1, 0)], P[(n2, 0)]
    (v1, f1), (v2, f2) = GEO[n1], GEO[n2]

    def pointe(M, v, f):
        return any((v[i] - q).length < eps for i in f for q in pointes)
    return sum(1 for i, j in arbre(n1, M).overlap(arbre(n2, N)) if not (pointe(M, v1, f1[i]) and pointe(N, v2, f2[j])))


def bilan(cle, pires, ok={}):
    """ok = contacts voulus : {paire: pourquoi}. Tout autre contact est une erreur."""
    RES[cle] = {" / ".join(k): "rien ne se touche" if not v[0] else {"paires_de_triangles_maxi": v[0], "a_t": v[1], "voulu": ok.get(k, "NON")} for k, v in pires.items()}
    for k, v in pires.items():
        if v[0] and k not in ok:
            ERR.append("%s : %s se traversent (%d paires, t = %s)" % (cle, " et ".join(k), v[0], v[1]))


PAUP = ("Balance_Paupiere_H", "Balance_Paupiere_B")
paires = [("Balance_Pied", "Balance_Fleau"), (PAUP[0], "Balance_Fleau"), (PAUP[1], "Balance_Fleau"), (PAUP[0], "Lueur_Balance_Oeil"), (PAUP[1], "Lueur_Balance_Oeil"), PAUP,
          ("Plateau 1", "Balance_Pied"), ("Plateau 2", "Balance_Pied"), ("Plateau 1", "Balance_Fleau"), ("Plateau 2", "Balance_Fleau"), ("VICTIME", "Balance_Fleau"), ("VICTIME", "Balance_Pied"), ("VICTIME", "Plateau de la victime")]
pires = {p: [0, None] for p in paires}
haut_max, bas_plateau = 0, 9
CORPS = dict.fromkeys(("jambe G", "jambe D", "torse", "bras G", "bras D", "tete"), 0)


def pointes(noms):
    v = [q for n in noms for q in GEO[n][0]]
    return [min(v, key=lambda q: q.x), max(v, key=lambda q: q.x)]


POINTES_B, POINTES_J = pointes(PAUP), pointes(("Juge_Paupiere_H", "Juge_Paupiere_B"))
t = .16
while t <= 2.95:
    P, i = Z["pesee"](F, t)
    A = {}
    for (n, k), M in P.items():
        if n == "VICTIME":
            A[n] = boites(Z["mannequin"](6.0), M)
        elif not n.startswith(("Maillet", "Lueur_Maillet")):
            A["Plateau %d" % k if n == "Balance_Plateau" else n] = arbre(n, M)
    A["Plateau de la victime"] = A["Plateau %d" % i["plateau"]]
    for p in paires:
        # avant 0,60 s le corps monte encore vers le plateau (le code le fait glisser) : contact voulu
        if p[0] == "VICTIME" and t < .60:
            continue
        if p[0] in A and p[1] in A:
            c = croise_sans_pointe(P, *p, POINTES_B, 1e-3) if p == PAUP else croise(A[p[0]], A[p[1]])
            if c > pires[p][0]:
                pires[p] = [c, round(t, 2)]
    if ("VICTIME", 0) in P and t >= .60:
        A = arbre("Balance_Plateau", P[("Balance_Plateau", i["plateau"])])
        for n, b in zip(CORPS, Z["mannequin"](6.0)):
            CORPS[n] = max(CORPS[n], croise(boites([b], P[("VICTIME", 0)]), A))
    if .6 < t < 2.45:
        haut_max = max(haut_max, max((P[(n, k)] @ v).z for (n, k) in P if n in ("Balance_Fleau",) for v in GEO[n][0]))
        bas_plateau = min(bas_plateau, min((P[("Balance_Plateau", k)] @ v).z for k in (1, 2) for v in GEO["Balance_Plateau"][0]))
    t += .02
bilan("balance (0,16 à 2,95 s, pas de 0,02 s, K = 13, personnage de 6 studs)", pires, ok={("VICTIME", "Plateau de la victime"): "les pieds posent sur le plateau (voir le detail par partie du corps)"})
P, i = Z["pesee"](F, 1.60, ciel_maillet=False)
tete = i["victime"].z + 6.0
yoke = min((P[("Balance_Plateau", i["plateau"])] @ v).z for v in GEO["Balance_Plateau"][0] if math.hypot(v.x, v.y) < .05 and v.z > -.06)
RES["balance_mesures_studs"] = {"K": i["K"], "pied_enterre_de": round(i["enfonce"], 2), "point_le_plus_haut_du_fleau_au_dessus_du_sol": round(haut_max, 2), "point_le_plus_bas_des_plateaux": round(bas_plateau, 2),
                                "tete_du_personnage_de_6": round(tete, 2), "dessous_du_crochet": round(yoke, 2), "jeu_au_dessus_de_la_tete": round(yoke - tete, 2)}
if yoke - tete < 0:
    ERR.append("le crochet touche la tête d'un personnage de 6 studs")

RES["personnage_de_6_studs_sur_le_plateau"] = {"de 0,60 s a la sentence, plateau qui se balance": CORPS, "note": "les pieds touchent le fond (voulu)"}
for n in ("torse", "tete", "bras G", "bras D"):
    if CORPS[n]:
        ERR.append("personnage de 6 studs : %s touche les chaines ou le crochet" % n)

# paupières : fermées, la lumière ne se voit pas de face ; signes du code
for nom, axe, dirv, paup, lum in (("balance", Vector(F.f["balance"]["axe_paupieres"]), 0, PAUP, "Lueur_Balance_Oeil"), ("juge", Vector(F.f["juge"]["axe_oeil"]), -24, ("Juge_Paupiere_H", "Juge_Paupiere_B"), "Lueur_Juge_Oeil")):
    c = RB_c = Vector([(F.o[lum]["min"][i] + F.o[lum]["max"][i]) / 2 for i in range(3)])
    if (c - axe).length > 5e-4:
        ERR.append("%s : centre de la boîte de la lumière à %.4f de l'axe" % (nom, (c - axe).length))
    r = {}
    for cas, a in (("ferme", 0), ("ouvert_signes_corriges", 52), ("ouvert_signes_du_code", -52)):
        T = Matrix.Translation(axe)
        L = [arbre(paup[0], T @ Matrix.Rotation(math.radians(-a), 4, "X") @ T.inverted()), arbre(paup[1], T @ Matrix.Rotation(math.radians(a), 4, "X") @ T.inverted())]
        lu = arbre(lum, Matrix.Identity(4))
        vus = tot = 0
        for az in range(-40, 41, 10):
            for el in range(-20, 21, 10):
                e, z = math.radians(el + dirv), math.radians(az)
                d = -Vector((math.sin(z) * math.cos(e), -math.cos(z) * math.cos(e), math.sin(e)))
                u = d.cross(Vector((0, 0, 1))).normalized()
                w = u.cross(d)
                for i in range(-20, 21):
                    for j in range(-20, 21):
                        o = axe - d + u * (i * .0055) + w * (j * .0040)
                        h = lu.ray_cast(o, d, 1.05)
                        if h[0] is None:
                            continue
                        tot += 1
                        g = min([q[3] for q in (l.ray_cast(o, d, 1.05) for l in L) if q[0] is not None] or [9])
                        vus += g > h[3]
        r[cas] = "%.1f %% de la lumière visible" % (100 * vus / tot)
        if cas == "ferme" and vus > .02 * tot or cas == "ouvert_signes_corriges" and vus < .75 * tot:
            ERR.append("paupières %s, %s : %s" % (nom, cas, r[cas]))
    RES["paupieres_" + nom] = r

# ------------------------------------------------ Juge
JP = ("Juge_Paupiere_H", "Juge_Paupiere_B")
paires = [(JP[0], "Juge_Capuchon"), (JP[1], "Juge_Capuchon"), (JP[0], "Lueur_Juge_Oeil"), (JP[1], "Lueur_Juge_Oeil"), JP, ("Juge_Epaule_D", "Juge_Capuchon"), ("Juge_Bras_D", "Juge_Capuchon"),
          ("Juge_Bras_D", "Juge_Robe"), ("Juge_Bras_D", "Juge_Etole"), ("Juge_Bras_D", "Juge_Bras_G"), ("Maillet_Tete", "Juge_Robe"), ("Maillet_Tete", "Juge_Capuchon"), ("Maillet_Tete", "Juge_Bras_G"),
          ("Maillet_Manche", "Juge_Bras_D"), ("Juge_Bras_G", "Juge_Capuchon"), ("Juge_Bras_G", "Juge_Etole")]
pires = {p: [0, None] for p in paires}
bas_m = 9
t = .95
while t <= 3.8:
    P, i = Z["jugement"](F, t, sceaux=False)
    A = {n: arbre(n, M) for (n, k), M in P.items() if n not in ("VICTIME", "Astre", "Lueur_Couronne")}
    for p in paires:
        if p[0].startswith("Maillet") and t > 3.1:
            continue
        if p[0] in A and p[1] in A:
            c = croise_sans_pointe(P, *p, POINTES_J, 1e-3) if p == JP else croise(A[p[0]], A[p[1]])
            if c > pires[p][0]:
                pires[p] = [c, round(t, 3)]
    if t < 2.3:
        z = min((P[("Maillet_Tete", 0)] @ v).z for v in GEO["Maillet_Tete"][0])
        if z < bas_m:
            bas_m, tb = z, t
    t += .025
G_OK = "l'epaule sort de dessous le bas du capuchon, qui retombe dessus"
bilan("juge (0,95 à 3,8 s, pas de 0,025 s, H = 22)", pires,
      ok={("Juge_Epaule_D", "Juge_Capuchon"): G_OK, ("Juge_Bras_G", "Juge_Capuchon"): G_OK, ("Maillet_Manche", "Juge_Bras_D"): "la main serre le manche",
          ("Juge_Bras_D", "Juge_Capuchon"): "pendant la frappe seulement (voir la duree)", ("Juge_Bras_D", "Juge_Robe"): "bras abattu : la manche s'appuie sur la robe", ("Juge_Bras_D", "Juge_Etole"): "bras abattu : la manche s'appuie sur l'etole"})
# combien de temps l'avant-bras passe dans le capuchon pendant la frappe
d = []
for q in range(2150, 2262, 3):
    P, _ = Z["jugement"](F, q / 1000, sceaux=False)
    if croise(arbre("Juge_Bras_D", P[("Juge_Bras_D", 0)]), arbre("Juge_Capuchon", P[("Juge_Capuchon", 0)])):
        d.append(q / 1000)
RES["avant_bras_dans_le_capuchon"] = "de %.3f a %.3f s (%.0f ms)" % (d[0], d[-1], 1000 * (d[-1] - d[0])) if d else "jamais"
P, i = Z["jugement"](F, 2.2499, sceaux=False)
RES["juge_mesures_studs_H22"] = {"kM": round(i["kM"], 2), "tete_du_maillet_a_l_impact": [round(x, 2) for x in i["maillet"]], "point_vise_par_le_code": [0, 0, 1.5],
                                 "point_le_plus_bas_du_maillet": round(bas_m, 2), "oeil": [round(x, 2) for x in i["oeil"]]}
for dist in (10, 14, 20, 30):
    e = i["oeil"]
    RES["juge_mesures_studs_H22"]["elevation_de_l_oeil_vu_a_%d_studs_de_la_victime" % dist] = "%.0f degrés au-dessus de l'horizon (oeil du joueur à 5)" % math.degrees(math.atan2(e.z - 5, e.y + dist))

# le grain de lumière caché qui recentre la boîte de l'oeil du Juge : invisible de partout
v = GEO["Lueur_Juge_Oeil"][0]
g = max(v, key=lambda q: q.z)
murs = [arbre(n, Matrix.Identity(4)) for n in ("Juge_Capuchon", "Juge_Robe")]
vu = 0
for az in range(0, 360, 10):
    for el in range(-60, 81, 10):
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        vu += all(m.ray_cast(g - Vector((0, 0, .0006)), d, 3)[0] is None for m in murs)
RES["grain_de_recentrage_oeil_du_juge"] = {"position": [round(x, 4) for x in g], "directions_ou_il_se_voit": vu}
if vu:
    ERR.append("le grain de lumière de l'oeil du Juge se voit dans %d directions" % vu)

RES["erreurs"] = ERR
json.dump(RES, open(os.path.join(ICI, "verification.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in RES.items() if k not in ("erreurs", "tailles_xyz")}, ensure_ascii=False, indent=1))
print("ERREURS : %d" % len(ERR))
for e in ERR:
    print("  -", e)
