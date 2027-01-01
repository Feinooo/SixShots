# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : CONTRÔLE INDÉPENDANT. Scène vide ; on n'importe que Sheriff_BigCatch.fbx, on ne lit que fiche.json et les 4 PNG
(« source=geo » : les volumes de _cache/geo.blend, avant la peinture).
  bash .../lancer_blender.sh C:/.../verifier_sheriff_bigcatch.py -- [source=geo]
Budget, noms, mailles fermées, UV, repères, ligne de mire, jeu des pièces mobiles à toutes leurs butées (d'après fiche.json seule), bras du joueur.
"""
import bpy, bmesh, os, sys, json, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__))
GEO = "source=geo" in sys.argv
F = json.load(open(os.path.join(ICI, "fiche.json"), encoding="utf-8"))
L, err = [], []
dit = lambda s: (L.append(s), print("   " + s))
faute = lambda s: (err.append(s), print("   !! " + s))
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
if GEO:
    with bpy.data.libraries.load(os.path.join(ICI, "_cache", "geo.blend")) as (a, b):
        b.objects = list(a.objects)
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o)
else:
    bpy.ops.import_scene.fbx(filepath=os.path.join(ICI, "Sheriff_BigCatch.fbx"))
bpy.context.view_layer.update()
O = {o.name.split(".")[0]: o for o in bpy.data.objects if o.type == "MESH"}
P = [n for n in O if not n.startswith("Marqueur_")]
R = {n: Vector(v) for n, v in F["reperes"].items()}
# --- pièces, noms, budget
for n in sorted(set(P) ^ set(F["pieces"])):
    faute("pièce absente ou en trop : " + n)
from suite_sheriff_bigcatch import INTERDITS
for n in P:
    if [x for x in INTERDITS if x in n] or ("Chien" in n and not n.startswith("Chien")):
        faute("nom interdit : " + n)
BM, tri = {}, {}
for n in P:
    bm = bmesh.new()
    bm.from_mesh(O[n].data)
    bm.transform(O[n].matrix_world)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.normal_update()
    BM[n] = bm
    tri[n] = len(bm.faces)
tot = sum(tri.values())
dit("%d pièces, %d triangles (la plus lourde : %s, %d)" % (len(P), tot, max(tri, key=tri.get), max(tri.values())))
if not 12000 <= tot <= 16000 or max(tri.values()) > 9500:
    faute("budget de triangles")
# --- mailles fermées, normales dehors (volume positif, île par île)
for n, bm in BM.items():
    ouv = sum(len(e.link_faces) != 2 for e in bm.edges)
    inc = sum(len(e.link_faces) == 2 and not e.is_contiguous for e in bm.edges)
    vus, neg = set(), 0
    for f in bm.faces:
        if f in vus:
            continue
        pile, v = [f], 0.0
        vus.add(f)
        while pile:
            g = pile.pop()
            a, b, c = (x.co for x in g.verts)
            v += a.dot(b.cross(c)) / 6
            for e in g.edges:
                for h in e.link_faces:
                    if h not in vus:
                        vus.add(h)
                        pile.append(h)
        neg += v < -1e-12
    if ouv or inc or neg:
        faute("%s : %d arêtes non fermées, %d mal orientées, %d volumes retournés" % (n, ouv, inc, neg))
dit("mailles fermées et normales contrôlées île par île")
# --- UV, couleurs de sommet, transformations
if not GEO:
    lo, hi = 9, -9
    for n in P:
        me = O[n].data
        if len(me.uv_layers) != 1 or len(me.color_attributes) or len(me.materials) != 1:
            faute("%s : %d jeux d'UV, %d couleurs, %d matières" % (n, len(me.uv_layers), len(me.color_attributes), len(me.materials)))
        for d in me.uv_layers[0].data:
            lo, hi = min(lo, *d.uv), max(hi, *d.uv)
    dit("un atlas, UV dans [%.4f ; %.4f]" % (lo, hi))
    if lo < 0 or hi > 1:
        faute("UV hors de l'atlas")
    for k, n in F["textures"].items():
        if k != "taille" and n:
            im = bpy.data.images.load(os.path.join(ICI, n))
            if tuple(im.size) != (2048, 2048):
                faute("%s : %s" % (n, tuple(im.size)))
# --- repères
for n, p in R.items():
    o = O.get("Marqueur_" + n)
    if not o:
        faute("repère absent : " + n)
        continue
    c = sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
    if (c - p).length > 2e-4:
        faute("repère %s à %.2f mm de la fiche" % (n, (c - p).length * 1000))
dit("%d repères à leur place" % len(R))
ATT = {"Prise": (0, 28, -14), "Haut": (0, 28, 106), "Bout": (0, -235, 60), "Centre": (0, -18.5, 46.5), "AxeChien": (0, 21, 41), "AxeDetente": (0, -7.5, 11.5)}
for n, p in ATT.items():
    if (R[n] * 1000 - Vector(p)).length > 0.6:
        faute("repère %s hors contrat : %s" % (n, tuple(R[n] * 1000)))
if abs(R["Visee"].z * 1000 - 94.2) > 0.05:
    faute("Visee")
# --- pièces mobiles
CACHE = {}


def arbre(n, M=None):
    M = M or Matrix.Identity(4)
    vs = [M @ v.co for v in BM[n].verts]
    BM[n].verts.index_update()
    return BVHTree.FromPolygons(vs, [[v.index for v in f.verts] for f in BM[n].faces])


def tour(p, axe, deg):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-p)


FIX = {n: arbre(n) for n in P}
def touche(n, M, autres):
    t = arbre(n, M)
    r = {}
    for a in autres:
        k = len(t.overlap(FIX[a] if isinstance(a, str) else a[1]))
        if k:
            r[a if isinstance(a, str) else a[0]] = k
    return r


piv = {n: p for p in F["pivots"] for n in p["pieces"]}
corps = [n for n in P if n.startswith("Corps_")]
def serie(nom, n, poses, autres, permis=()):
    pire = {}
    for M in poses:
        for a, k in touche(n, M, autres).items():
            if a not in permis:
                pire[a] = max(pire.get(a, 0), k)
    (faute if pire else dit)("%-34s %s" % (nom, "touche " + str(pire) if pire else "libre"))


C, V = R["Centre"], R["AxeGrue"]
tir = [n for n in P if n.startswith("Barillet")]
for n in ["Barillet"] + ["Barillet_Cartouche_1"]:
    serie("%s, 0 a 60 deg" % n, n, [tour(C, (0, 1, 0), -a) for a in range(0, 61, 5)], corps + ["Grue", "Detente"], ("Grue",) if n == "Barillet" else ())
for a in (4, 12, 25, 45, 80):
    for n in tir + ["Grue"]:
        x = touche(n, tour(V, (0, 1, 0), a), corps + ["Nageoire_G", "Chien", "Detente"])
        if x:
            faute("%s ouvert a %d deg touche %s" % (n, a, x))
dit("barillet et grue, 4 a 80 deg : parcourus")
serie("Chien, 0 a 24 deg", "Chien", [tour(R["AxeChien"], (1, 0, 0), -a) for a in range(0, 25, 4)], ["Corps_Carcasse"] + tir)
serie("Detente, 0 a 26 deg", "Detente", [tour(R["AxeDetente"], (1, 0, 0), a) for a in range(0, 27, 2)], ["Corps_Carcasse"] + tir)
M = piv["Machoire"]
serie("Machoire, 3 a 18 deg", "Machoire", [tour(M["point"], M["axe"], a) for a in (3, 6, 10, 14, 18)], ["Corps_Carcasse", "Oeil_G", "Oeil_D", "Nageoire_G", "Nageoire_D"])
x = {a: touche("Machoire", tour(M["point"], M["axe"], a), ["Corps_Poisson", "Corps_Canon"]) for a in (0, 6, 12, 18)}
dit("Machoire contre poisson et canon (contact voulu a la charniere) : " + str(x))
bvh = lambda n, M_: (n, arbre(n, M_))
for q in "GD":
    N = piv["Nageoire_" + q]
    serie("Nageoire_%s, 0 a 55 deg" % q, "Nageoire_" + q, [tour(N["point"], N["axe"], a) for a in (0, 10, 20, 34, 45, 55)],
          ["Corps_Carcasse", "Corps_Crosse", "Grue"] + tir + [bvh("Barillet", tour(V, (0, 1, 0), a)) for a in (25, 80)])
    N0 = arbre("Nageoire_" + q)
    E = piv["Oeil_" + q]
    for (i, j) in ((8, 0), (-8, 0), (0, 8), (0, -8)):
        o = BM["Oeil_" + q]
        Mo = tour(E["point"], E["axe"], i) @ tour(E["point"], E["axe2"], j)
        bout = min((v.co - R["AxeOeil_" + q]).length for v in o.verts), max((v.co - R["AxeOeil_" + q]).length for v in o.verts)
    dit("Oeil_%s : bille de %.2f mm autour de son pivot" % (q, bout[1] * 1000))
# --- ligne de mire
arr = lambda n, M=None: [(M or Matrix.Identity(4)) @ v.co * 1000 for v in BM[n].verts]
haut = []
for cas, mob in (("repos", dict(chien=24, det=0, mac=0, nag=20)), ("tir", dict(chien=0, det=26, mac=18, nag=55)), ("serie", dict(chien=24, det=0, mac=0, nag=34))):
    m = -9
    qui = ""
    for n in P:
        X = Matrix.Identity(4)
        if n == "Chien": X = tour(R["AxeChien"], (1, 0, 0), -mob["chien"])
        if n == "Detente": X = tour(R["AxeDetente"], (1, 0, 0), mob["det"])
        if n in piv:
            X = tour(piv[n]["point"], piv[n]["axe"], mob["mac"] if n == "Machoire" else mob["nag"] if n.startswith("Nag") else 0)
        for v in arr(n, X):
            if abs(v.x) < 12 and not (v.y < -165 and n == "Corps_Poisson") and v.z > m:
                m, qui = v.z, n
    haut.append("%s %.1f (%s)" % (cas, m, qui))
    if m > 93.55:
        faute("au-dessus de la ligne de mire : " + haut[-1])
g = max((v for v in arr("Corps_Poisson") if v.y < -165), key=lambda v: v.z)
dit("guidon : sommet Z %.2f a Y %.1f ; le reste culmine a : %s" % (g.z, g.y, ", ".join(haut)))
if abs(g.z - 94.2) > 0.15:
    faute("sommet du guidon")
t = FIX["Corps_Carcasse"]
def libre(x, z):
    return t.ray_cast(Vector((x, 120, z)) / 1000, Vector((0, -1, 0)), 0.3)[0] is None
bas = next((z / 10 for z in range(935, 850, -1) if not libre(0, z / 10)), None)
larg = [max((x / 20 for x in range(0, 120) if libre(x / 20, z)), default=0) * 2 for z in (90.5, 92.0, 93.0)]
dit("cran : fond Z %.1f, largeur %s mm" % (bas, [round(x, 1) for x in larg]))
if min(larg) < 5:
    faute("cran de mire trop étroit")
gl = [v.x for v in arr("Corps_Poisson") if v.y < -165 and v.z > 88.5]
dit("largeur du guidon au-dessus de Z 88,5 : %.1f mm" % (max(gl) - min(gl)))
# --- bras du joueur (pose du jeu)
sys.argv = sys.argv[:1]
import rendre_sheriff_bigcatch as Re
Re.S = bpy.context.scene
Re.bras()
pb = Re.OBJ["bras"]
MB = (Re.HANCHE @ Re.OUTIL).inverted() @ Re.HANCHE @ Re.M_BRAS
bm = bmesh.new()
bm.from_mesh(pb.data)
bm.transform(MB)
bm.normal_update()
tb = BVHTree.FromBMesh(bm)
d = {}
for n in P:
    for f in BM[n].faces:
        for c in [f.calc_center_median()] + [v.co for v in f.verts]:
            h = tb.find_nearest(c)
            if h[0] is None:
                continue
            k = (c - h[0]).length * (1 if (c - h[0]).dot(h[1]) > 0 else -1) * 1000
            if k < d.get(n, (99, 0))[0]:
                d[n] = (k, tuple(round(x * 1000) for x in c))
dit("bras : " + ", ".join("%s %.1f" % (n, k[0]) for n, k in sorted(d.items(), key=lambda q: q[1][0])[:6]))
for n in P:
    if n not in ("Corps_Crosse", "Corps_Carcasse") and d.get(n, (99,))[0] < 5:
        faute("le bras passe a %.1f mm de %s %s" % (d[n][0], n, d[n][1]))
B = [v for n in P for v in arr(n)]
dit("encombrement : X %.1f..%.1f  Y %.1f..%.1f  Z %.1f..%.1f mm" % tuple(f(getattr(v, c) for v in B) for c in "xyz" for f in (min, max)))
print("RESULTAT : " + ("%d FAUTE(S)" % len(err) if err else "TOUT PASSE"))
if not GEO:
    open(os.path.join(ICI, "triangles.txt"), "w", encoding="utf-8").write(
        "BIG CATCH (Sheriff), relu dans Sheriff_BigCatch.fbx\n" + "\n".join("%-24s %6d" % (n, tri[n]) for n in F["pieces"]) + "\n%-24s %6d  (budget 12000-16000)\n\nCONTRÔLES\n" % ("TOTAL", tot)
        + "\n".join(L) + "\n" + ("FAUTES\n" + "\n".join(err) if err else "TOUT PASSE") + "\n")
