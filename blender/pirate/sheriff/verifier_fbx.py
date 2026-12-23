# -*- coding: utf-8 -*-
"""
Contre-vérification INDÉPENDANTE de la livraison : scène vide, on n'importe que Sheriff_Pirate.fbx, on ne lit que fiche.json et les 5 PNG.
Rejoue les sabords et la mécanique depuis fiche.json seule, et compte les contacts.
  "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
Ajoute son résultat à la fin de triangles.txt et rend rendus/verif_fbx_5kills.png (vue du jeu, 5 sabords ouverts, depuis le FBX).
"""
import os, json, math, bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = r"C:\Users\User\Documents\SixShots\blender\pirate\sheriff"
P = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(D, "Sheriff_Pirate.fbx"))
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
UNIES = ("Barillet_Halo_", "Lueur_", "Chien_Silex")
pieces = [b for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]
tris = {b: sum(len(p.vertices) - 2 for p in objs[b].data.polygons) for b in pieces}
tri = sum(tris.values())
L.append("   %d pièces, %d triangles relus dans le FBX (la plus lourde : %s, %d)" % ((len(pieces), tri) + max(((b, n) for b, n in tris.items()), key=lambda x: x[1])))
if not 14000 <= tri <= 20000 or max(tris.values()) > 9500:
    err.append("budget")
att = (["Corps_Carcasse", "Corps_Canon", "Corps_Fut", "Corps_Crosse", "Corps_Calotte", "Barillet", "Grue", "Chien", "Chien_Silex", "Detente"]
       + ["Barillet_%s_%d" % (n, i) for n in ("Cartouche", "Doublon", "Halo") for i in range(1, 7)] + ["Lueur_Vitrail_%d" % i for i in range(1, 6)] + ["Lueur_Gravure_%d" % i for i in range(1, 5)]
       + ["%s_%s_%d" % (p, c, i) for p in ("Sabord", "Lueur_Sabord") for c in "GD" for i in range(1, 6)])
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
    if len(objs[b].data.color_attributes):
        err.append("couleurs de sommet inattendues : " + b)
    if not b.startswith(UNIES):
        uv = objs[b].data.uv_layers.active
        if uv is None or any(not (-1e-4 <= c <= 1.0001) for l in uv.data for c in l.uv):
            err.append("UV absents ou hors de l'atlas : " + b)
for n in F["textures"].values():
    im = bpy.data.images.load(os.path.join(D, n))
    if tuple(im.size) != (2048, 2048):
        err.append("%s : %s" % (n, tuple(im.size)))
REPOS = {b: o.matrix_world.copy() for b, o in objs.items()}


def sabords(angles):
    """angles = degrés pour tous, ou fonction (n° 1..5) -> degrés ; un seul point et un seul axe par flanc, comme le fera le client."""
    for q in "GD":
        p0 = next(p for p in F["pivots"] if p["pieces"][0].startswith("Sabord_" + q))
        c, axe = Vector(F["reperes"]["AxeSabord_" + q]), Vector(p0["axe"])
        for i in range(1, 6):
            a = angles(i) if callable(angles) else angles
            M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, axe) @ Matrix.Translation(-c)
            o = objs["Sabord_%s_%d" % (q, i)]
            o.matrix_world = M @ o.matrix_world


def repos():
    for b, m in REPOS.items():
        objs[b].matrix_world = m


CACHE = {}


def arbre(b):
    o = objs[b]
    k = (b, tuple(round(x, 7) for l in o.matrix_world for x in l))
    if k not in CACHE:
        CACHE[k] = BVHTree.FromPolygons([o.matrix_world @ w.co for w in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    return CACHE[k]


FIXES = ("Corps_", "Lueur_")


def voulu(a, b):
    """contacts par construction : pièces fixes entre elles, intérieur du barillet, silex dans ses mâchoires."""
    for x, y in ((a, b), (b, a)):
        if x.startswith(FIXES) and y.startswith(FIXES):
            return True
        if x.startswith("Barillet") and y.startswith(("Barillet", "Grue")):
            return True
        if x.startswith("Chien") and y.startswith("Chien"):
            return True
    return False


def contacts():
    out = {}
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            if not voulu(a, b):
                n = len(arbre(a).overlap(arbre(b)))
                if n:
                    out[a + "/" + b] = n
    return out


rad = math.radians
CAS = [("repos", dict(chien=0.42), 0.0), ("tir, tout ouvert", dict(detente=0.45), 75.0), ("chien 12°", dict(chien=0.21), 0.0), ("chien armé + 5°", dict(chien=0.51), 75.0)]
CAS += [("barillet %d°" % a, dict(chien=0.42, barillet=rad(a)), 75.0) for a in (10, 20, 30, 40, 50)]
CAS += [("bascule %d° sabords %d°" % (a, w), dict(chien=0.42, ouverture=rad(a)), float(w)) for a in (10, 25, 40, 60, 80) for w in (0, 75)]
CAS += [("sabords %d°" % w, dict(chien=0.42), float(w)) for w in range(5, 80, 10)]
CAS += [("%d kills" % k, dict(chien=0.42), (lambda i, k=k: 75.0 if i <= k else 0.0)) for k in range(1, 6)]
n = 0
for nom, kw, j in CAS:
    r = B["poser"](objs, **kw)
    sabords(j)
    c = contacts()
    n += len(c)
    if c:
        L.append("   CONTACT %-34s %s" % (nom, ", ".join("%s (%d)" % x for x in sorted(c.items()))))
    r()
    repos()
L.append("   %d poses rejouées depuis fiche.json seule : %d contact(s)" % (len(CAS), n))
if n:
    err.append("%d contacts" % n)
# un sabord qui s'ouvre doit s'écarter de l'arme et remonter
for q, s in (("G", 1), ("D", -1)):
    o = objs["Sabord_%s_1" % q]
    m = lambda: sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    a = m()
    sabords(75.0)
    b = m()
    repos()
    if not ((b.x - a.x) * s > 0.001 and b.z > a.z + 0.001):
        err.append("Sabord_%s s'ouvre à l'envers" % q)
print("\n".join(L))
print("VERIF FBX : %d erreur(s) %s" % (len(err), err))
t = os.path.join(D, "triangles.txt")
s = open(t, encoding="utf-8").read().split("\n=== FBX réimporté")[0].rstrip("\n")
open(t, "w", encoding="utf-8").write(s + "\n\n=== FBX réimporté dans une scène vide (verifier_fbx.py ; seules sources : le FBX, fiche.json, les PNG) ===\n" + "\n".join(L)
                                     + "\n   VERIFICATION FBX : %d erreur(s) %s\n" % (len(err), err or ""))
# image de contrôle depuis le FBX : 5 kills
m = B["CS"]["mat_cuit"]("Verif_Cuit", D, "Pirate")


def lumiere(nom, c, f=0.85):
    x = B["CS"]["mat_uni"](nom, c, 0.0, 0.3)
    b = B["bsdf"](x)
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = B["srgb"](c), f
    return x


tresor, maudit = lumiere("Tresor", tuple(F["lumieres"]["tresor"]["plein_feu"])), lumiere("Maudit", tuple(F["lumieres"]["maudit"]["allume"]))
for x in pieces:
    o = objs[x]
    o.data.materials.clear()
    o.data.materials.append(maudit if x.startswith(("Lueur_Gravure_", "Chien_Silex")) else tresor if x.startswith(UNIES) else m)
    for p in o.data.polygons:
        p.material_index = 0
for b, o in objs.items():
    o.hide_render = b.startswith("Marqueur")
sabords(75.0)
os.makedirs(os.path.join(D, "rendus"), exist_ok=True)
B["rendu_jeu"](objs, os.path.join(D, "rendus", "verif_fbx_5kills.png"), echantillons=48)
