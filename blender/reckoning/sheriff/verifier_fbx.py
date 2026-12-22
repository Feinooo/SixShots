# -*- coding: utf-8 -*-
"""
Contre-vérification INDÉPENDANTE de la livraison : scène vide, on n'importe que Sheriff_Reckoning.fbx, on ne lit que fiche.json et les 4 PNG.
Rejoue les charnières des paupières, le regard, la balance et la mécanique, comme AnimsReckoning.lua, et compte les contacts.
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
Ajoute son résultat à la fin de triangles.txt et rend rendus/verif_fbx_ouvert.png (vue du jeu, 5 kills, depuis le FBX).
"""
import os, json, math, bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = r"C:\Users\User\Documents\SixShots\blender\reckoning\sheriff"
P = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(D, "Sheriff_Reckoning.fbx"))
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
tri = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur"))
pieces = [b for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]
L.append("   %d pièces, %d triangles relus dans le FBX" % (len(pieces), tri))
if not 15000 <= tri <= 22000:
    err.append("budget")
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
    if not b.startswith(("Iris_", "Pupille_", "Lueur_")):
        uv = objs[b].data.uv_layers.active
        if uv is None or any(not (-1e-4 <= c <= 1.0001) for l in uv.data for c in l.uv):
            err.append("UV absents ou hors de l'atlas : " + b)
for n in F["textures"].values():
    im = bpy.data.images.load(os.path.join(D, n))
    if tuple(im.size) != (2048, 2048):
        err.append("%s : %s" % (n, tuple(im.size)))
REPOS = {b: o.matrix_world.copy() for b, o in objs.items()}


def rot(b, c, M):
    objs[b].matrix_world = Matrix.Translation(c) @ M @ Matrix.Translation(-c) @ objs[b].matrix_world


def juge(x=0.5, penche=0.0, pl=(0.0, 0.0), regard=(0.0, 0.0), pupille=1.0):
    for p in F["paupieres"]:
        a = p["clos_deg"] * (1 - 2 * x) if x < 0.5 else p["ouvert_deg"] * (2 * x - 1)
        rot(p["nom"], Vector(p["point"]), Matrix.Rotation(math.radians(a), 4, Vector(p["axe"])))
    g = F["iris"] / 1000
    for c in "GD":
        ax = F["iris_axes"][c]
        T = Matrix.Translation(Vector(ax["arriere"]) * regard[0] * g + Vector(ax["haut"]) * regard[1] * 0.6 * g)      # comme PLAN_OEIL du code
        o = objs["Iris_" + c]
        o.matrix_world = T @ o.matrix_world
        o = objs["Pupille_" + c]
        v = [o.matrix_world @ w.co for w in o.data.vertices]
        m = Vector([(min(w[i] for w in v) + max(w[i] for w in v)) / 2 for i in range(3)])          # centre de boîte = ce que Roblox rétrécit
        o.matrix_world = T @ Matrix.Translation(m) @ Matrix.Scale(pupille, 4) @ Matrix.Translation(-m) @ o.matrix_world
    axe, R = Vector(F["reperes"]["AxeFleau"]), Matrix.Rotation(math.radians(penche), 4, "Y")
    rot("Fleau", axe, R)
    for c in "GD":
        h = Vector(F["reperes"]["AxePlateau_" + c])
        objs["Plateau_" + c].matrix_world = (Matrix.Translation(axe + R @ (h - axe)) @ Matrix.Rotation(math.radians(pl[1]), 4, "X")
                                             @ Matrix.Rotation(math.radians(pl[0]), 4, "Y") @ Matrix.Translation(-h) @ objs["Plateau_" + c].matrix_world)


def repos():
    for b, m in REPOS.items():
        objs[b].matrix_world = m


CACHE = {}


def bvh(b):
    o = objs[b]
    k = (b, tuple(round(x, 7) for l in o.matrix_world for x in l))
    if k not in CACHE:
        CACHE[k] = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    return CACHE[k]


VOULUS = (("Barillet", "Barillet"), ("Barillet", "Grue"), ("Fleau", "Plateau_"), ("Iris_", "Pupille_"), ("Corps_", "Corps_"), ("Lueur_", "Corps_"),
          ("Lueur_", "Lueur_"), ("Corps_Globes", "Corps_"))


def contacts(sauf=()):
    out = set()
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            if any((a.startswith(p) and b.startswith(q)) or (a.startswith(q) and b.startswith(p)) for p, q in VOULUS + tuple(sauf)):
                continue
            if bvh(a).overlap(bvh(b)):
                out.add(a + "/" + b)
    return out


rad = math.radians
CAS = [("repos, oeil demi", dict(chien=0.42), {}), ("oeil clos", dict(chien=0.42), dict(x=0)), ("tir : maillet abattu, détente tirée", dict(detente=0.45), dict(x=1.04, penche=15, pupille=0.53)),
       ("inspection : maillet levé 54°", dict(chien=0.42 + rad(30)), dict(x=0.24)), ("barillet 20°", dict(chien=0.42, barillet=rad(20)), dict(x=1)),
       ("barillet 40°", dict(chien=0.42, barillet=rad(40)), dict(x=1))]
CAS += [("bascule %d°" % a, dict(chien=0.42, ouverture=rad(a)), dict(x=x, penche=p, pl=(26, 26))) for a in (10, 25, 40, 60, 80) for x, p in ((1.04, 16), (0.2, -16))]
CAS += [("regard %+.0f/%+.1f x=%.2f" % (u, v, x), dict(chien=0.42), dict(x=x, regard=(u, v), pupille=0.78, penche=q, pl=(26 * u, -26 * u))) for u in (-1, 1) for v in (-0.4, 0.4) for x, q in ((0, 16), (0.24, -16), (1.0, 8))]
n = 0
for nom, kw, j in CAS:
    r = B["poser"](objs, **kw)
    juge(**j)
    voulus = [("Chien", "Corps_Moulures")] if "abattu" in nom else []                  # le maillet frappe sa plaque
    if j.get("x", 0.5) < 0.05:
        voulus += [("Paupiere_%s_H" % s, "Paupiere_%s_B" % s) for s in "GD"]            # closes, les deux paupières se touchent bord à bord
    c = contacts(tuple(voulus))
    n += len(c)
    if c:
        L.append("   CONTACT %-34s %s" % (nom, ", ".join(sorted(c))))
    r()
    repos()
L.append("   %d poses rejouées depuis fiche.json seule : %d contact(s)" % (len(CAS), n))
if n:
    err.append("%d contacts" % n)
# or : couleur médiane réellement cuite (texels métalliques lus au centre des faces)
import numpy as np


def carte(n):
    im = bpy.data.images[n]
    im.colorspace_settings.name = "Non-Color"
    a = np.empty(2048 * 2048 * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(2048, 2048, 4)


C_, M_, R_ = carte(F["textures"]["couleur"]), carte(F["textures"]["metal"]), carte(F["textures"]["rugosite"])
for b, titre in (("Corps_Moulures", "moulures"), ("Fleau", "balance"), ("Paupiere_G_H", "paupière"), ("Barillet", "bagues du barillet"), ("Corps_Lame", "lame")):
    px = []
    o = objs[b]
    uv = o.data.uv_layers.active.data
    for p in o.data.polygons:
        u = sum((uv[i].uv for i in p.loop_indices), Vector((0, 0))) / len(p.loop_indices)
        j, i = min(2047, int(u.y * 2048)), min(2047, int(u.x * 2048))
        if M_[j, i, 0] > 0.9:
            px.append((p.area, C_[j, i, :3] * 255, R_[j, i, 0]))
    if px:
        k = np.median(np.array([x[1] for x in px]), axis=0)
        r = np.array([x[2] for x in px])
        L.append("   or cuit, %-20s sRGB médian (%d, %d, %d), rugosité %.2f à %.2f" % ((titre,) + tuple(int(v + 0.5) for v in k) + (np.percentile(r, 5), np.percentile(r, 95))))
print("\n".join(L))
print("VERIF FBX : %d erreur(s) %s" % (len(err), err))
t = os.path.join(D, "triangles.txt")
s = open(t, encoding="utf-8").read().split("\n=== FBX réimporté")[0].rstrip("\n")
open(t, "w", encoding="utf-8").write(s + "\n\n=== FBX réimporté dans une scène vide (verifier_fbx.py ; seules sources : le FBX, fiche.json, les PNG) ===\n" + "\n".join(L)
                                     + "\n   VERIFICATION FBX : %d erreur(s) %s\n" % (len(err), err or ""))
# image de contrôle depuis le FBX
m = B["CS"]["mat_cuit"]("Verif_Cuit", D, "Reckoning")
uni = lambda nom, c, f: B["CS"]["mat_uni"](nom, c, 0.0, 0.5)
lum, sombre = B["CS"]["mat_uni"]("Lum", (255, 236, 196), 0.0, 0.5), B["CS"]["mat_uni"]("Pup", (20, 16, 22), 0.0, 0.45)
b = B["bsdf"](lum)
b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (1.0, 0.84, 0.55, 1), 1.0
for x in pieces:
    o = objs[x]
    o.data.materials.clear()
    o.data.materials.append(sombre if x.startswith("Pupille_") else lum if x.startswith(("Iris_", "Lueur_")) else m)
    for p in o.data.polygons:
        p.material_index = 0
juge(x=1.0, penche=15, pupille=0.78)
B["rendu_jeu"](objs, os.path.join(D, "rendus", "verif_fbx_ouvert.png"), echantillons=48)
