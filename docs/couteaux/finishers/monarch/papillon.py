# -*- coding: utf-8 -*-
"""
SIX SHOTS : le petit monarque du finisher BUTTERFLY EFFECT (couteau WINGBEAT, id Monarch).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
Livre Monarch_Effets.fbx : 5 pièces + 3 repères (même contrat que PirateEffets : ReplicatedStorage.MonarchEffets, lu par OutilsPremium.gabarits).
Repère Blender : -Y = la tête, +Z = le dos, 1 unité = 1 stud (envergure 1,1). Dans le jeu : (x, y, z) -> (-x, z, y), donc -Z = la tête.
Les ailes sont à plat, leur charnière sur l'axe du corps (x = 0, z = 0). Vitraux : gris de sommet, teintés par le code. Aucune texture.
"""
import bpy
import json
import math
import os
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

D = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.join(D, "Monarch_Effets.fbx")
ATTR = "Couleur"
BUDGET = 800

# ------------------------------------------------------------------ l'aile droite, à plat : (x vers le bout, f vers la tête)
AVANT = [(.015, .115), (.10, .215), (.21, .315), (.33, .395), (.44, .442), (.515, .447), (.55, .405), (.545, .32), (.515, .225), (.497, .13),
         (.485, .045), (.44, -.012), (.30, -.012), (.015, -.01)]
ARRIERE = [(.015, .02), (.20, .035), (.36, .02), (.452, -.05), (.485, -.15), (.468, -.26), (.41, -.35), (.325, -.41), (.225, -.44), (.145, -.40),
           (.09, -.30), (.05, -.17), (.015, -.08)]
# cellules orange (vitraux) entre les nervures noires
CELLULES = [
    # aile avant : la grande cellule, le bord d'attaque, trois panneaux vers l'extérieur, le bas
    [(.045, .10), (.13, .195), (.235, .265), (.265, .215), (.17, .115), (.055, .055)],
    [(.262, .305), (.335, .355), (.388, .372), (.392, .325), (.315, .275), (.284, .262)],
    [(.305, .232), (.405, .292), (.452, .295), (.446, .222), (.395, .182), (.29, .172)],
    [(.275, .142), (.39, .148), (.437, .172), (.424, .092), (.35, .066), (.235, .085)],
    [(.060, .028), (.165, .078), (.225, .055), (.33, .038), (.405, .052), (.392, .022), (.29, .018), (.06, .014)],
    # aile arrière : cinq panneaux en éventail, et la cellule du centre
    [(.045, -.012), (.17, .000), (.225, -.045), (.205, -.115), (.13, -.135), (.05, -.075)],
    [(.205, -.002), (.335, -.012), (.402, -.060), (.40, -.105), (.255, -.062)],
    [(.246, -.095), (.402, -.138), (.414, -.215), (.375, -.232), (.236, -.142)],
    [(.222, -.166), (.36, -.258), (.356, -.302), (.315, -.338), (.262, -.308), (.194, -.182)],
    [(.166, -.180), (.232, -.312), (.278, -.358), (.225, -.378), (.172, -.336), (.134, -.205)],
    [(.108, -.168), (.138, -.318), (.150, -.342), (.112, -.268), (.072, -.150)],
]
# petits points blancs du bord (x, f, rayon)
POINTS = [(.405, .407, .015), (.455, .412, .016), (.503, .398, .017), (.512, .345, .017), (.492, .268, .016), (.474, .195, .016), (.463, .115, .015),
          (.446, .04, .014), (.440, -.105, .016), (.450, -.185, .017), (.432, -.265, .017), (.380, -.325, .017), (.312, -.378, .016), (.235, -.408, .015),
          (.155, -.374, .014)]
EP = .008      # demi-épaisseur du cadre noir
SUR = .004     # les vitraux et les points affleurent au-dessus du cadre


def tri2d(p):
    return tessellate_polygon([[Vector((x, y, 0)) for x, y in p]])


def aire(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


class Maille:
    def __init__(self):
        self.v, self.f, self.c = [], [], []

    def tri(self, a, b, c, col):
        """col : une couleur (r, v, b) sRGB 0-1, ou trois."""
        n = len(self.v)
        self.v += [tuple(a), tuple(b), tuple(c)]
        self.f.append((n, n + 1, n + 2))
        self.c += list(col) if isinstance(col[0], (tuple, list)) else [col] * 3


def deux_faces(m, poly, z, couleur, cotes=False, bord=None):
    """un polygone à plat, dessus et dessous (à ±z), avec ou sans tranche."""
    poly = list(poly)
    if aire(poly) < 0:
        poly.reverse()
    fc = couleur if callable(couleur) else (lambda x, f: couleur)
    for t in tri2d(poly):
        q = [poly[i] for i in t]
        if aire(q) < 0:
            q.reverse()
        # (repère de travail : x = x, f = -y) ; dessus = normale +Z
        P = [(x, -f, z) for x, f in q]
        m.tri(P[2], P[1], P[0], [fc(*q[2]), fc(*q[1]), fc(*q[0])])
        P = [(x, -f, -z) for x, f in q]
        m.tri(P[0], P[1], P[2], [fc(*q[0]), fc(*q[1]), fc(*q[2])])
    if cotes:
        for a, b in zip(poly, poly[1:] + poly[:1]):
            A, B = (a[0], -a[1]), (b[0], -b[1])
            m.tri((*A, z), (*A, -z), (*B, -z), bord)
            m.tri((*A, z), (*B, -z), (*B, z), bord)


NOIR = tuple(c / 255 for c in (24, 22, 25))
BLANC = tuple(c / 255 for c in (236, 232, 222))


def aile():
    cadre, vitrail = Maille(), Maille()
    deux_faces(cadre, AVANT, EP, NOIR, True, NOIR)
    # (l'aile arrière passe un rien dessous : pas de scintillement là où elles se recouvrent)
    deux_faces(cadre, ARRIERE, EP - .0025, NOIR, True, NOIR)
    for x, f, r in POINTS:
        deux_faces(cadre, [(x + r * math.cos(a), f + r * math.sin(a)) for a in (.4 + k * math.pi / 2 for k in range(4))], EP + SUR, BLANC)
    for cel in CELLULES:
        cx, cf = sum(p[0] for p in cel) / len(cel), sum(p[1] for p in cel) / len(cel)

        def gris(x, f):
            # clair au coeur de l'aile, plus dense vers le bord : un vitrail éclairé par derrière
            d = math.hypot(x - .20, (f - .06) * .9)
            g = max(.70, min(1.0, 1.06 - .85 * max(0, d - .08)))
            return (g, g, g)
        deux_faces(vitrail, cel, EP + SUR, gris)
    return cadre, vitrail


def miroir(m):
    r = Maille()
    r.v = [(-x, y, z) for x, y, z in m.v]
    r.f = [(c, b, a) for a, b, c in m.f]
    r.c = list(m.c)
    return r


def corps():
    m = Maille()
    n = 6
    # tête, thorax, abdomen : (y, rayon, z)
    A = [(-.205, 0, .010), (-.190, .030, .012), (-.150, .036, .012), (-.128, .024, .010), (-.085, .050, .012), (-.02, .052, .010), (.022, .030, .004),
         (.075, .040, .002), (.17, .036, -.004), (.27, .020, -.012), (.305, 0, -.016)]

    def anneau(y, r, z):
        return [(r * math.cos(a), y, z + r * math.sin(a)) for a in (2 * math.pi * k / n for k in range(n))]
    gris = tuple(c / 255 for c in (38, 34, 38))
    for (a, b) in zip(A, A[1:]):
        P, Q = anneau(*a), anneau(*b)
        for k in range(n):
            j = (k + 1) % n
            if a[1] == 0:
                m.tri((0, a[0], a[2]), Q[j], Q[k], gris)
            elif b[1] == 0:
                m.tri(P[k], P[j], (0, b[0], b[2]), NOIR)
            else:
                m.tri(P[k], P[j], Q[j], gris)
                m.tri(P[k], Q[j], Q[k], gris)
    # antennes : deux brins triangulaires, un petit bouton au bout
    for s in (-1, 1):
        pts = [Vector((s * .012, -.195, .028)), Vector((s * .060, -.300, .085)), Vector((s * .098, -.365, .105))]
        ray = [.006, .0055, .013]

        def sec(i):
            return [pts[i] + Vector((ray[i] * math.cos(a), 0, ray[i] * math.sin(a))) for a in (math.pi / 2 + 2 * math.pi * k / 3 for k in range(3))]
        for i in range(2):
            P, Q = sec(i), sec(i + 1)
            for k in range(3):
                j = (k + 1) % 3
                m.tri(Q[k], Q[j], P[j], NOIR)
                m.tri(Q[k], P[j], P[k], NOIR)
        P = sec(2)
        bout = pts[2] + Vector((s * .010, -.016, .003))
        for k in range(3):
            m.tri(bout, P[(k + 1) % 3], P[k], NOIR)
    return m


def objet(nom, m, mat):
    me = bpy.data.meshes.new(nom)
    # sommets soudés (les couleurs restent par coin)
    idx, v, f = {}, [], []
    for t in m.f:
        q = []
        for i in t:
            c = tuple(round(x, 5) for x in m.v[i])
            if c not in idx:
                idx[c] = len(v)
                v.append(c)
            q.append(idx[c])
        f.append(q)
    me.from_pydata(v, [], f)
    at = me.color_attributes.new(ATTR, "BYTE_COLOR", "CORNER")
    at.data.foreach_set("color_srgb", [x for c in m.c for x in (*c, 1.0)])
    me.materials.append(mat)
    me.validate()
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def lisser(o):
    for p in o.data.polygons:
        p.use_smooth = True


def main():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mat = bpy.data.materials.new("Monarch_Blanc")
    mat.use_nodes = True
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    cadre, vitrail = aile()
    # D = la droite du papillon : +X dans le jeu, donc -X ici
    objs = [objet("Monarque_Cadre_D", miroir(cadre), mat), objet("Monarque_Cadre_G", cadre, mat),
            objet("Monarque_Vitrail_D", miroir(vitrail), mat), objet("Monarque_Vitrail_G", vitrail, mat), objet("Monarque_Corps", corps(), mat)]
    lisser(objs[-1])
    total = 0
    fiche = {"repere": "Blender : -Y la tete, +Z le dos, 1 = 1 stud. Dans le jeu : (-x, z, y).", "objets": {}}
    for o in objs:
        n = len(o.data.polygons)
        total += n
        co = [v.co for v in o.data.vertices]
        fiche["objets"][o.name] = {"triangles": n, "min": [round(min(c[i] for c in co), 3) for i in range(3)], "max": [round(max(c[i] for c in co), 3) for i in range(3)]}
        # contrôle : chaque face regarde vers l'extérieur
        if "Corps" not in o.name:
            mauvais = sum(1 for p in o.data.polygons if abs(p.normal.z) > .5 and p.normal.z * p.center.z < 0)
            print("  %-20s %4d triangles, faces à l'envers : %d" % (o.name, n, mauvais))
        else:
            print("  %-20s %4d triangles" % (o.name, n))
    for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 0, 1), "Avant": (0, -1, 0)}.items():
        c = .005
        m = Maille()
        s = [(p[0] + x * c, p[1] + y * c, p[2] + z * c) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
            m.tri(s[q[0]], s[q[1]], s[q[2]], (1.0, 0.0, 1.0))
            m.tri(s[q[0]], s[q[2]], s[q[3]], (1.0, 0.0, 1.0))
        objet("Marqueur_" + nom, m, mat)
    fiche["triangles"] = total
    print("  TOTAL %d triangles (budget %d)" % (total, BUDGET), "OK" if total < BUDGET else "!!! HORS BUDGET")
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=1)
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
    print("EXPORT", FBX, os.path.getsize(FBX), "octets")


main()
