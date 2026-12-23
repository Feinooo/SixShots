# -*- coding: utf-8 -*-
"""
Contre-vérification INDÉPENDANTE de la livraison : scène vide, on n'importe que Sheriff_Mosquito.fbx, on ne lit que fiche.json et les 5 PNG.
Rejoue les pivots (ailes, palpes, pattes), l'aiguille et la mécanique depuis fiche.json seule, et compte les contacts.
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
Ajoute son résultat à la fin de triangles.txt et rend rendus/verif_fbx_5kills.png (vue du jeu, ailes 40°, depuis le FBX).
"""
import os, json, math, bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = r"C:\Users\User\Documents\SixShots\blender\moustique\sheriff"
P = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(D, "Sheriff_Mosquito.fbx"))
sc = bpy.context.scene
coll = bpy.data.collections.new("Verif")
sc.collection.children.link(coll)
B["SCENE"], B["COLL"], B["CS"]["SCENE"], B["CS"]["COLL"] = sc, coll, sc, coll
objs = {}
for o in list(bpy.data.objects):
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)
    objs[B["base"](o.name)] = o
bpy.context.view_layer.update()
F = json.load(open(os.path.join(D, "fiche.json"), encoding="utf-8"))
L, err = [], []
pieces = [b for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]
tris = {b: sum(len(p.vertices) - 2 for p in objs[b].data.polygons) for b in pieces}
tri = sum(tris.values())
L.append("   %d pièces, %d triangles relus dans le FBX (ailes %d)" % (len(pieces), tri, sum(n for b, n in tris.items() if b.startswith(("Membrane_", "Nervure_")))))
if not 14000 <= tri <= 20000:
    err.append("budget")
att = (["Corps_Carcasse", "Corps_Canon", "Corps_Crosse", "Corps_Anneaux", "Barillet", "Grue", "Chien", "Detente", "Aiguille", "Palpe_G", "Palpe_D", "Facette_G", "Facette_D"]
       + ["Barillet_%s_%d" % (n, i) for n in ("Cartouche", "Serum") for i in range(1, 7)] + ["Lueur_Thorax_%d" % i for i in range(1, 6)] + ["Lueur_Trompe_%d" % i for i in range(1, 5)]
       + ["%s_%s_%d" % (p, c, i) for p in ("Membrane", "Nervure", "Patte") for c in "GD" for i in (1, 2)])
for b in sorted(set(att) ^ set(pieces)):
    err.append("pièce absente ou en trop : " + b)
for nom, p in F["reperes"].items():
    o = objs.get("Marqueur_" + nom)
    if o is None:
        err.append("repère absent : " + nom)
        continue
    d = (B["pos"](o) - Vector(p)).length
    if d > 0.0002:
        err.append("repère %s à %.2f mm de fiche.json" % (nom, d * 1000))
L.append("   %d repères de fiche.json retrouvés à moins de 0,2 mm" % len(F["reperes"]))
for b in pieces:
    if b.startswith(("Membrane_", "Nervure_")):
        ca = objs[b].data.color_attributes
        if not len(ca):
            err.append("couleurs de sommet absentes : " + b)
            continue
        a = np.array([tuple(x.color_srgb)[:3] for x in ca[0].data]) * 255
        if a.std(axis=0).max() < 4 or not (20 < a.mean() < 200):
            err.append("couleurs de sommet suspectes : " + b)
        if b in ("Membrane_G_1", "Nervure_G_1"):
            L.append("   %s : couleurs de sommet sRGB de (%s) à (%s)" % (b, ", ".join("%d" % v for v in a.min(0).round()), ", ".join("%d" % v for v in a.max(0).round())))
    elif not b.startswith(("Barillet_Serum_", "Lueur_", "Facette_")):
        uv = objs[b].data.uv_layers.active
        if uv is None or any(not (-1e-4 <= c <= 1.0001) for l in uv.data for c in l.uv):
            err.append("UV absents ou hors de l'atlas : " + b)
for n in F["textures"].values():
    im = bpy.data.images.load(os.path.join(D, n))
    if tuple(im.size) != (2048, 2048):
        err.append("%s : %s" % (n, tuple(im.size)))
REPOS = {b: o.matrix_world.copy() for b, o in objs.items()}


def insecte(ailes=18.0, retard=0.0, palpes=0.0, pattes=0.0, aiguille=0.0):
    for p in F["pivots"]:
        a = {"aile": ailes - p["pose_deg"] - (retard if p["pieces"][0].endswith("_2") else 0.0), "palpe": palpes, "patte": pattes}[p["role"]]
        a = max(p["min_deg"], min(p["max_deg"], a))
        c = Vector(p["point"])
        M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, Vector(p["axe"])) @ Matrix.Translation(-c)
        for n in p["pieces"]:
            objs[n].matrix_world = M @ objs[n].matrix_world
    q = F["aiguille"]
    for n in q["pieces"]:
        objs[n].matrix_world = Matrix.Translation(Vector(q["direction"]) * aiguille / 1000) @ objs[n].matrix_world


def repos():
    for b, m in REPOS.items():
        objs[b].matrix_world = m


CACHE = {}


def arbre(b):
    o = objs[b]
    k = (b, tuple(round(x, 7) for l in o.matrix_world for x in l))
    if k not in CACHE:
        v = [o.matrix_world @ w.co for w in o.data.vertices]
        f = [tuple(p.vertices) for p in o.data.polygons]
        CACHE[k] = (BVHTree.FromPolygons(v, f), [sum((v[i] for i in p), Vector()) / len(p) for p in f])
    return CACHE[k]


H = {"aile": [Vector(p["point"]) for p in F["pivots"] if p["role"] == "aile"], "palpe": [Vector(p["point"]) for p in F["pivots"] if p["role"] == "palpe"],
     "patte": [Vector(p["point"]) for p in F["pivots"] if p["role"] == "patte"]}
RACINE = {"Memb": ("aile", 7.5, 4.5), "Nerv": ("aile", 7.5, 4.5), "Patt": ("patte", 8.5, 4.5), "Palp": ("palpe", 6.5, 4.5)}
AILE = ("Membrane_", "Nervure_")
FIXES = ("Corps_", "Lueur_", "Facette_")


def voulu(a, b):
    """contacts par construction : pièces fixes entre elles, intérieur du barillet, nervures dans leur membrane."""
    for x, y in ((a, b), (b, a)):
        if x.startswith(FIXES) and y.startswith(FIXES):
            return True
        if x.startswith("Barillet") and y.startswith(("Barillet", "Grue")):
            return True
        if x.startswith("Membrane_") and y == x.replace("Membrane_", "Nervure_"):
            return True
    return False


def contacts():
    out = {}
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            if voulu(a, b):
                continue
            (ta, ca), (tb, cb) = arbre(a), arbre(b)
            n = 0
            for x, y in ta.overlap(tb):
                loin = True
                for q, c, c2 in ((a, ca[x], cb[y]), (b, cb[y], ca[x])):
                    r = RACINE.get(q[:4])
                    if r and (min((c - h).length for h in H[r[0]]) * 1000 <= (9.0 if a.startswith(AILE) and b.startswith(AILE) else r[1]) or min((c2 - h).length for h in H[r[0]]) * 1000 <= r[2]):
                        loin = False                      # la racine vit dans sa rotule, sa hanche ou sa charnière
                n += loin
            if n:
                out[a + "/" + b] = n
    return out


rad = math.radians
R = F["retard_lobe_max_deg"]
CAS = [("repos", dict(chien=0.42), {}), ("tir", dict(detente=0.45), dict(ailes=40, palpes=14, aiguille=6)), ("chien armé + 5°", dict(chien=0.51), dict(ailes=0))]
CAS += [("barillet %d°" % a, dict(chien=0.42, barillet=rad(a)), dict(ailes=0)) for a in (10, 20, 30, 40, 50)]
CAS += [("bascule %d° ailes %d" % (a, w), dict(chien=0.42, ouverture=rad(a)), dict(ailes=w, pattes=q)) for a in (10, 25, 40, 60, 80) for w, q in ((0, -10), (40, 10), (75, 0))]
CAS += [("ailes %d retard %+d pattes %+d" % (w, r, q), dict(chien=0.42), dict(ailes=w, retard=r, pattes=q, palpes=7, aiguille=3)) for w in (0, 9, 18, 29, 40, 52, 63, 75) for r, q in ((0, 0), (R, 10), (-R, -10))]
n = 0
for nom, kw, j in CAS:
    r = B["poser"](objs, **kw)
    insecte(**j)
    c = contacts()
    n += len(c)
    if c:
        L.append("   CONTACT %-34s %s" % (nom, ", ".join("%s (%d)" % x for x in sorted(c.items()))))
    r()
    repos()
L.append("   %d poses rejouées depuis fiche.json seule : %d contact(s)" % (len(CAS), n))
if n:
    err.append("%d contacts" % n)
print("\n".join(L))
print("VERIF FBX : %d erreur(s) %s" % (len(err), err))
t = os.path.join(D, "triangles.txt")
s = open(t, encoding="utf-8").read().split("\n=== FBX réimporté")[0].rstrip("\n")
open(t, "w", encoding="utf-8").write(s + "\n\n=== FBX réimporté dans une scène vide (verifier_fbx.py ; seules sources : le FBX, fiche.json, les PNG) ===\n" + "\n".join(L)
                                     + "\n   VERIFICATION FBX : %d erreur(s) %s\n" % (len(err), err or ""))
# image de contrôle depuis le FBX : 5 kills, ailes 40°
m = B["CS"]["mat_cuit"]("Verif_Cuit", D, "Mosquito")


def lumiere(nom, c):
    x = B["CS"]["mat_uni"](nom, c, 0.0, 0.3)
    b = B["bsdf"](x)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = B["srgb"](c), 0.8
    return x


vif, oeil = lumiere("Lum", tuple(F["lumieres"]["plein_feu"])), B["CS"]["mat_uni"]("Oeil", (70, 8, 28), 0.0, 0.14)


def sommets(nom, alpha):
    x = B["CS"]["mat_uni"](nom, (128, 96, 140), 0.0, 0.2)
    nt, b = x.node_tree, B["bsdf"](x)
    a = nt.nodes.new("ShaderNodeVertexColor")
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Alpha"].default_value = alpha
    return x


memb, nerv = sommets("Memb", 1.0 - F["transparence_membrane"]), sommets("Nerv", 1.0)
for x in pieces:
    o = objs[x]
    o.data.materials.clear()
    o.data.materials.append(memb if x.startswith("Membrane_") else nerv if x.startswith("Nervure_") else oeil if x.startswith("Facette_") else vif if x.startswith(("Lueur_", "Barillet_Serum")) else m)
    for p in o.data.polygons:
        p.material_index = 0
for b, o in objs.items():
    o.hide_render = b.startswith("Marqueur")
insecte(ailes=40)
B["rendu_jeu"](objs, os.path.join(D, "rendus", "verif_fbx_5kills.png"), echantillons=48)
