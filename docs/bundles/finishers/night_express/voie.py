# -*- coding: utf-8 -*-
"""
SIX SHOTS : la voie en hélice de NIGHT EXPRESS (le seul objet neuf ; le train est celui du couteau, LastTrainEffets).
    bash blender/bundles/lancer_blender.sh <ce fichier>
Livre SheriffLastTrainNuit_Effets.fbx : Helice_D (la voie monte en tournant vers la droite du tueur) et Helice_G (son miroir), un sixième de tour
chacune, à l'échelle du train (rayon 10, écartement 3,2, dessus du rail à 0), pas 11,2 par tour. Le code les pose 8 fois et les étire en hauteur.
Repère du jeu : x à droite, y en haut, z vers le tueur ; le tronçon part de (0, 0, 10) vers +x (D) ou -x (G). Blender = (-x, z, y).
"""
import bpy
import json
import math
import os
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.join(D, "SheriffLastTrainNuit_Effets.fbx")
R, PAS, ARC, DEVERS = 10.0, 11.2, 60, .23
N_RAIL, N_TRAV = 6, 6
PI = math.pi


def pt(a, x, y, sens):
    """a : degrés depuis le départ ; x : écart vers le dehors ; y : hauteur sur le rail"""
    r = R + x
    return (sens * r * math.sin(math.radians(a)), PAS * a / 360 + x * DEVERS + y, r * math.cos(math.radians(a)))


def troncon(sens):
    V, F, C = [], [], []

    def quad(p, dehors, ton):
        n = len(V)
        q = [Vector(x) for x in p]
        nrm = (q[1] - q[0]).cross(q[2] - q[0])
        m = sum(q, Vector()) / len(q)
        if nrm.dot(Vector(dehors) if not callable(dehors) else dehors(m)) < 0:
            q.reverse()
        V.extend(q)
        for t in ((0, 1, 2), (0, 2, 3)):
            F.append([n + i for i in t])
            C.append(ton)
    # deux rails : un fond plat (on les voit beaucoup d'en dessous) et deux pentes, sans couture d'un tronçon à l'autre
    for x0 in (-1.60, 1.60):
        S = [(x0 - .13, -.16), (x0 + .13, -.16), (x0, .0)]
        for i in range(N_RAIL):
            a, b = ARC * i / N_RAIL, ARC * (i + 1) / N_RAIL
            for j in range(3):
                p, q = S[j], S[(j + 1) % 3]
                c = lambda m, a=(a + b) / 2, x0=x0: m - Vector(pt(a, x0, -.10, sens))
                quad([pt(a, *p, sens), pt(b, *p, sens), pt(b, *q, sens), pt(a, *q, sens)], c, .84 if j == 0 else 1.0)
    # les traverses : des poutres, plus sombres ; dessus, dessous, deux chants
    for i in range(N_TRAV):
        a = ARC * (i + .5) / N_TRAV
        e = .26 / R * 180 / PI
        h, b = -.16, -.34
        L = 2.15
        g, d = a - e, a + e
        quad([pt(g, -L, h, sens), pt(d, -L, h, sens), pt(d, L, h, sens), pt(g, L, h, sens)], (0, 1, 0), .50)
        quad([pt(g, -L, b, sens), pt(d, -L, b, sens), pt(d, L, b, sens), pt(g, L, b, sens)], (0, -1, 0), .40)
        for u, v in ((g, -1), (d, 1)):
            t = Vector(pt(a + v * 3, 0, 0, sens)) - Vector(pt(a, 0, 0, sens))
            quad([pt(u, -L, h, sens), pt(u, L, h, sens), pt(u, L, b, sens), pt(u, -L, b, sens)], t, .30)
    return V, F, C


def objet(nom, V, F, C, mat):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([(-v[0], v[2], v[1]) for v in V], [], F)           # (-x, z, y) : une rotation, l'orientation des faces ne change pas
    at = me.color_attributes.new("Couleur", "BYTE_COLOR", "CORNER")
    at.data.foreach_set("color_srgb", [x for c in C for _ in range(3) for x in (c, c, c, 1.0)])
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    return o


for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o, do_unlink=True)
mat = bpy.data.materials.new("Voie_Blanc")
mat.use_nodes = True
fiche = {"repere": "Blender -> jeu : (-x, z, y). Rayon 10, pas 11,2, un sixième de tour, devers 0,23 (pente en travers), dessus du rail à 0.", "objets": {}}
for nom, sens in (("Helice_D", 1), ("Helice_G", -1)):
    V, F, C = troncon(sens)
    o = objet(nom, V, F, C, mat)
    fiche["objets"][nom] = {"triangles": len(F), "min": [round(min(v.co[i] for v in o.data.vertices), 4) for i in range(3)], "max": [round(max(v.co[i] for v in o.data.vertices), 4) for i in range(3)]}
    print(nom, len(F), "triangles", fiche["objets"][nom]["min"], fiche["objets"][nom]["max"])
c = .005
for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 1, 0), "Avant": (0, 0, -1)}.items():     # (avant = -z)
    V = [(p[0] + x * c, p[1] + y * c, p[2] + z * c) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    F = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    objet("Marqueur_" + nom, V, F, [1.0] * 12, mat)
json.dump(fiche, open(os.path.join(D, "fiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for o in bpy.context.scene.objects:
    o.select_set(True)
bpy.context.view_layer.objects.active = bpy.data.objects["Helice_D"]
bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                         apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
print("EXPORT", FBX, os.path.getsize(FBX), "octets")
