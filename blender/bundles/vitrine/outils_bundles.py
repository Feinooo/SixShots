# -*- coding: utf-8 -*-
"""
SIX SHOTS, vitrine des bundles : LES OUTILS EN PLUS (charger et articuler les Sheriffs, les poser à côté des couteaux, lumières par arme).
Tout le reste (scène, matières, cartes de lumière, retouche, décors) vient de blender/couteaux/vitrine : importé, jamais recopié.

Repère du studio : la caméra regarde vers +Y, X = la droite de l'image, Z = le haut. Unité : le stud (1 m du modèle = 8,75), celle des couteaux.
"""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
ICI = os.path.dirname(os.path.abspath(__file__))
BUN = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, os.path.normpath(os.path.join(BUN, "..", "couteaux", "vitrine")))
import outils_vitrine as O

K = 8.75
BASE_S = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))       # Sheriff (-y bouche, x+ l'oeil, z+ le haut) -> studio
SH = {"wingbeat": "Wingbeat", "bigcatch": "BigCatch", "lasttrain": "LastTrain"}
for _k, _n in SH.items():
    O.NOMS[_k + "_s"] = (os.path.join("..", "bundles", _k, "sheriff"), _n)       # O.matiere("wingbeat_s") lit les cartes du Sheriff


def _sheriff_matrices(k, fiche, pose):
    """{début de nom de pièce : matrice, en mètres} d'après fiche.json"""
    T = {}
    piv = lambda p, a, d: O.pivot(p, a, d)
    re = fiche["reperes"]
    T["Chien"] = piv(re["AxeChien"], (1, 0, 0), -pose.get("chien", 24))
    T["Detente"] = piv(re["AxeDetente"], (1, 0, 0), pose.get("detente", 0))
    T["Barillet"] = piv(re["Centre"], (0, 1, 0), -pose.get("barillet", 0))
    if k == "wingbeat":
        for p in fiche["pivots"]:
            n = p["pieces"][0]
            T[n] = piv(p["point"], p["axe"], pose.get("ailes2" if n.endswith("2") else "ailes", pose.get("ailes", 26)))
    if k == "bigcatch":
        for p in fiche["pivots"]:
            n = p["pieces"][0]
            T[n] = piv(p["point"], p["axe"], pose.get("machoire", 8) if n == "Machoire" else pose.get("nageoires", 30) if n.startswith("Nageoire") else pose.get("oeil", 0))
    if k == "lasttrain":
        r, b = pose.get("roues", 0.0), fiche["bielles"]
        R, L = b["rayon_maneton_m"], b["longueur_bielle_motrice_m"]
        rad = math.radians
        m = lambda a: Vector((0, R * math.cos(rad(a)), R * math.sin(rad(a))))
        inc = lambda a: math.degrees(math.asin(R * math.sin(rad(a)) / L))
        yc = lambda a: R * math.cos(rad(a)) - math.sqrt(L * L - (R * math.sin(rad(a))) ** 2)
        for c, f in b["flancs"].items():
            a0 = f["angle_repos_deg"]
            a = a0 + r
            for i in (1, 2, 3):
                T["Roue_%s_%d" % (c, i)] = piv(f["centre_roue_%d" % i], (1, 0, 0), r * (b["rapport_porteuse"] if i == 3 else 1))
            T["Bielle_" + c] = Matrix.Translation(m(a) - m(a0))
            T["BielleAv_" + c] = Matrix.Translation(m(a) - m(a0)) @ piv(f["maneton_2_au_repos"], (1, 0, 0), inc(a) - inc(a0))
            T["Coulisse_" + c] = Matrix.Translation((0, yc(a) - yc(a0), 0))
    return T


def sheriff(k, mat, pose=None, lueurs=None, autres=None):
    """charge le .blend livré (sans y toucher), en studs, articulé. autres = {début de nom : matière} pour les pièces sans carte"""
    d = os.path.join(BUN, k, "sheriff")
    with bpy.data.libraries.load(os.path.join(d, SH[k] + "_Sheriff.blend"), link=False) as (src, dst):
        dst.objects = [o for o in src.objects if not o.startswith("Marqueur")]
    fiche = json.load(open(os.path.join(d, "fiche.json"), encoding="utf-8"))
    T = _sheriff_matrices(k, fiche, pose or {})
    E, Ei = Matrix.Scale(K, 4), Matrix.Scale(1 / K, 4)
    P = []
    for o in dst.objects:
        if o is None or o.type != "MESH":
            continue
        O.S.collection.objects.link(o)
        n = o.name.split(".")[0]
        t = T.get(n) or next((m for c, m in T.items() if n.startswith(c) and c == "Barillet"), Matrix.Identity(4))
        mw = o.matrix_world.copy()
        o.parent = None
        for c in list(o.modifiers):
            o.modifiers.remove(c)
        o.data.transform(E)
        o["art"] = [v for r in (E @ t @ mw @ Ei) for v in r]
        o.data.materials.clear()
        o.data.materials.append(next((m for c, m in (autres or {}).items() if n.startswith(c)), mat))
        for p in o.data.polygons:
            p.material_index = 0
        o["teinte_lueur"] = list((lueurs or {}).get(n, (lueurs or {}).get("*", (0.0, 0.0, 0.0))))
        P.append(o)
    P.append(_ame(P, fiche))
    return P


def _ame(P, fiche):
    """le noir de l'âme : mes cartes de lumière entrent dans le canon et le font paraître bouché. Un disque noir, 2,5 mm derrière la bouche, dans MA scène seulement"""
    o = next(x for x in P if x.name.startswith("Corps_Canon"))
    t = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons])
    b = Vector(fiche["reperes"]["Bout"]) * K
    y = min(v.co.y for v in o.data.vertices if math.hypot(v.co.x - b.x, v.co.z - b.z) < 0.012 * K) + 0.0025 * K
    c, n = Vector((b.x, y, b.z)), 32
    pts = []
    for i in range(n):
        d = Vector((math.cos(2 * math.pi * i / n), 0, math.sin(2 * math.pi * i / n)))
        q = t.ray_cast(c, d, 0.012 * K)[0]
        pts.append(c + d * ((q - c).length * 1.03 if q else 0.0))
    print("  âme : rayon %.1f mm" % ((pts[0] - c).length / K * 1000))
    me = bpy.data.meshes.new("Ame")
    me.from_pydata(pts, [], [list(range(n))])
    m = bpy.data.materials.new("Ame")
    m.use_nodes = True
    p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = (0.002, 0.002, 0.002, 1), 1.0, 0.0
    me.materials.append(m)
    a = bpy.data.objects.new("Ame", me)
    O.S.collection.objects.link(a)
    a["art"], a["teinte_lueur"] = list(o["art"]), [0.0, 0.0, 0.0]
    return a


def poser_s(P, yaw=0, tilt=0, roulis=0, centre=(0, -0.078, 0.0), pos=(0, 0, 0), taille=1.0):
    """comme O.poser, pour un Sheriff : yaw + = la bouche (gauche) vient vers nous ; centre en mètres, dans le repère du modèle"""
    b, O.BASE = O.BASE, BASE_S
    try:
        return O.poser(P, yaw, tilt, roulis, tuple(v * K for v in centre), pos, taille)
    finally:
        O.BASE = b


def groupe(nom, pieces):
    """collection de pièces, pour lier une lumière à une arme entière"""
    g = bpy.data.collections.new(nom)
    for o in pieces:
        g.objects.link(o)
    return g


def pour(c, pieces, noms=None, sauf=None):
    """cette carte n'éclaire que ces pièces (noms = débuts de noms à garder, sauf = à écarter)"""
    L = [o for o in pieces if (noms is None or o.name.startswith(tuple(noms))) and not (sauf and o.name.startswith(tuple(sauf)))]
    c.light_linking.receiver_collection = groupe("Pour_" + c.name, L)
    c.hide_render = not L
    return c


def boite(P):
    """milieu et taille de l'arme posée, dans le studio"""
    V = O.sommets(P)
    a, b = V.min(0), V.max(0)
    return Vector((a + b) / 2), Vector(b - a)


# ------------------------------------------------------------------ LUMIÈRES : les mêmes cartes qu'hier, réservées à une arme
def plat(M, p, n):
    """un plat imaginaire du modèle (point et normale en studs, repère du modèle) : de quoi poser une carte là où il la reflète.
    Une arme montrée par son flanc droit (x-) prend le plat symétrique : les mêmes réglages servent des deux côtés"""
    if (M.to_3x3() @ Vector((1, 0, 0))).y > 0:
        p, n = (-p[0], p[1], p[2]), (-n[0], n[1], n[2])
    c = M @ Vector(p)
    n = (M.to_3x3() @ Vector(n)).normalized()
    v = (c - O.S.camera.location).normalized()
    return 1.0, c, n, v - 2 * v.dot(n) * n


def axe_de(M, d=(0, -1, 0)):
    """la direction du modèle d, vue dans le studio (pour aligner une carte sur le canon)"""
    return tuple((M.to_3x3() @ Vector(d)).normalized())


def reflet(nom, P, M, p, n, dist, larg, haut, coul, force, noms=None, sauf=None, dec=(0, 0), axe=None, **k):
    """carte vue par ce plat, réservée à l'arme P (ou à certaines pièces), sans lumière diffuse"""
    k.setdefault("diffus", False)
    return pour(O.carte_reflet(nom, plat(M, p, n), dist, larg, haut, coul, force, dec=dec, axe=axe or axe_de(M), **k), P, noms, sauf)


def autour(nom, P, d, larg, haut, coul, force, noms=None, sauf=None, c=None, **k):
    """carte placée à d (studs) du milieu de l'arme, tournée vers lui, réservée à l'arme"""
    c = c or boite(P)[0]
    return pour(O.carte(nom, c + Vector(d), c, larg, haut, coul, force, **k), P, noms, sauf)


def ecran(p):
    """point du studio -> (x, y) en fraction de la LARGEUR, centre de l'image = 0, y vers le haut"""
    c = O.S.camera
    d = c.matrix_world.inverted() @ Vector(p)
    f = c.data.lens / 36
    return d.x * f / -d.z + c.data.shift_x, d.y * f / -d.z


def bouche(P):
    """le contour de l'âme (disque noir) à l'écran, mêmes unités que ecran()"""
    a = next(o for o in P if o.name.split(".")[0] == "Ame")
    r = O.S.render
    q = [world_to_camera_view(O.S, O.S.camera, a.matrix_world @ v.co) for v in a.data.vertices]
    return [(v.x - 0.5, (v.y - 0.5) * r.resolution_y / r.resolution_x) for v in q]


def halo(im, seuil, force, brute, bouches):
    """O.halo, mais le fond des canons reste noir : la lueur de la bouche brillante ne doit pas le remplir"""
    h, w = im.shape[:2]
    X, Y = O.grille(w, h)
    m = np.zeros((h, w), np.float32)
    for c in bouches:
        c = np.array(c, np.float32)
        o = c.mean(0)
        d = np.full((h, w), 9.0, np.float32)
        for (x0, y0), (x1, y1) in zip(c, np.roll(c, -1, 0)):
            n = np.array((y1 - y0, x0 - x1))
            l = np.hypot(*n)
            if l < 1e-7:
                continue
            n = n / l * (1 if n @ (o - (x0, y0)) > 0 else -1)
            d = np.minimum(d, (X - x0) * n[0] + (Y - y0) * n[1])
        m = np.maximum(m, np.clip(d * w / 1.5 + 0.5, 0, 1))
    m = m * np.exp(-brute[..., :3].max(2) / 0.06)                       # seulement là où le rendu brut est noir : le rebord garde sa lueur
    g = O.halo(im, seuil, force)
    return im + (g - im) * (1 - 0.85 * m[..., None])


def lampe(nom, pos, coul, force, rayon=0.1, pieces=None, reflet=True):
    """une vraie petite lampe (lueur du foyer)"""
    d = bpy.data.lights.new(nom, "POINT")
    d.energy, d.color, d.shadow_soft_size = force, coul, rayon
    o = bpy.data.objects.new(nom, d)
    O.S.collection.objects.link(o)
    o.location = pos
    o.visible_glossy = reflet
    if pieces:
        o.light_linking.receiver_collection = groupe("Pour_" + nom, pieces)
    return o


def caustiques(pos, pieces, coul, force, ech=9.0):
    """la lumière du jour passée par les vagues : une lampe lointaine qui projette un filet clair sur la peinture"""
    o = lampe("Caustiques", pos, coul, force, 0.03, pieces, False)
    d = o.data
    try:
        d.use_nodes = True
    except Exception:
        pass
    n, l = d.node_tree.nodes, d.node_tree.links
    n.clear()
    N = lambda t, **a: (lambda x: ([setattr(x, p, v) for p, v in a.items()], x)[1])(n.new("ShaderNode" + t))
    ou, em, tc, no, mx, vo, mr = N("OutputLight"), N("Emission"), N("TexCoord"), N("TexNoise"), N("VectorMath", operation="MULTIPLY_ADD"), N("TexVoronoi", feature="SMOOTH_F1"), N("MapRange", interpolation_type="SMOOTHSTEP")
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = ech * 0.8, 2
    l.new(tc.outputs["Normal"], no.inputs["Vector"])
    l.new(no.outputs["Color"], mx.inputs[0])
    mx.inputs[1].default_value = (0.16,) * 3
    l.new(tc.outputs["Normal"], mx.inputs[2])
    vo.inputs["Scale"].default_value, vo.inputs["Smoothness"].default_value = ech, 0.25
    l.new(mx.outputs[0], vo.inputs["Vector"])
    l.new(vo.outputs["Distance"], mr.inputs[0])
    mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[3].default_value, mr.inputs[4].default_value = 0.42, 0.72, 0.10, 2.6
    l.new(mr.outputs[0], em.inputs[1])
    em.inputs[0].default_value = (*coul, 1)
    l.new(em.outputs[0], ou.inputs[0])
    return o
