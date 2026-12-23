# -*- coding: utf-8 -*-
"""
SIX SHOTS : objets d'effets du Sheriff LEGENDARY « CURSED TREASURE » (id Pirate) : coffre maudit, Capitaine spectral, doublon, rose des vents,
fissures. Contrat : docs/pirate/CONTRAT_EFFETS.md. Livre Pirate_Effets.fbx (couleurs), Pirate_Effets_neutres.fbx (gris de même luminosité),
fiche.json. Couleurs de sommet, aucune texture.

    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
puis verifier_effets.py (contrôles) et rendre_effets.py (images), qui relisent les FBX livrés.
Géométrie : maille.py (outils), crane.py (le crâne), pieces.py (doublon, rose, fissures), coffre.py, capitaine.py.
"""
import bpy
import json
import os
import sys
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
sys.dont_write_bytecode = True
from maille import finir, ATTR
import pieces
import coffre
import capitaine

FBX, NEUTRE, FICHE = (os.path.join(D, n) for n in ("Pirate_Effets.fbx", "Pirate_Effets_neutres.fbx", "fiche.json"))
BUDGET = {"Coffre_Corps": 1500, "Coffre_Couvercle": 900, "Coffre_Or": 1100, "Lueur_Coffre": 60, "Lueur_Serrure": 80,
          "Capitaine_Tete": 1600, "Capitaine_Manteau": 1100, "Capitaine_Main_G": 700, "Capitaine_Main_D": 700, "Capitaine_Poing_D": 600, "Lueur_Orbites": 80,
          "Doublon": 700, "Doublon_Simple": 44, "Rose_Vents": 500, "Rose_Fleche": 60, "Fissures_Corps": 500}
REPERES = {"Origine": (0, 0, 0), "Haut": (0, 0, 1), "Avant": (0, -1, 0)}
NOTES = {
    "couleurs": "couleurs de sommet partout, Color = blanc dans le jeu pour Pirate_Effets.fbx. Lueur_* : blanc uni. Fissures_Corps : blanc vers gris (le jeu donne la teinte).",
    "neutres": "Pirate_Effets_neutres.fbx : mêmes objets, mêmes noms, mêmes sommets ; chaque couleur est remplacée par le gris de même luminance (Rec. 709 en linéaire). Teinter avec Color.",
}
P = {}


def repere(nom, pos, blanc):
    c = .005
    s = [(-c, -c, -c), (c, -c, -c), (c, c, -c), (-c, c, -c), (-c, -c, c), (c, -c, c), (c, c, c), (-c, c, c)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    tri = [t for q in f for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
    me = bpy.data.meshes.new("Marqueur_" + nom)
    me.from_pydata([tuple(Vector(p) + Vector(pos)) for p in s], [], tri)
    at = me.color_attributes.new(ATTR, "BYTE_COLOR", "CORNER")
    at.data.foreach_set("color_srgb", [1.0, 0.0, 1.0, 1.0] * (3 * len(tri)))
    me.materials.append(blanc)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("Marqueur_" + nom, me))


def fiche():
    objs = {}
    for o in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        co = [v.co for v in o.data.vertices]
        objs[o.name] = {"min": [round(min(c[i] for c in co), 4) for i in range(3)], "max": [round(max(c[i] for c in co), 4) for i in range(3)], "triangles": len(o.data.polygons)}
    d = {"repere": "Blender : +Z haut, -Y avant, +X = la gauche du Capitaine (la droite de celui qui le regarde), metres. Dans le cadre du code (Roblox) : (-x, z, y). Groupes superposes a l'origine.",
         "objets": objs, "budget": {n: b for n, b in BUDGET.items() if n in objs}, "reperes": {"Marqueur_" + n: [round(x, 4) for x in p] for n, p in REPERES.items()}, "notes": NOTES}
    ph = os.path.join(D, "pose_conseillee.json")
    if os.path.exists(ph):
        d["pose_conseillee"] = json.load(open(ph, encoding="utf-8"))
    with open(FICHE, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    for n, b in BUDGET.items():
        if n not in objs:
            print("  !!! MANQUE", n)
        elif objs[n]["triangles"] > b:
            print("  !!! HORS BUDGET", n, objs[n]["triangles"], ">", b)
    print("  total livré : %d triangles" % sum(objs[n]["triangles"] for n in BUDGET if n in objs))


def lineaire(c):
    return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4


def srgb(c):
    return c * 12.92 if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055


def griser():
    """Chaque couleur de sommet -> le gris de même luminance (les repères aussi)."""
    for o in bpy.context.scene.objects:
        at = o.data.color_attributes[ATTR]
        t = [0.0] * (4 * len(at.data))
        at.data.foreach_get("color_srgb", t)
        for i in range(0, len(t), 4):
            y = srgb(.2126 * lineaire(t[i]) + .7152 * lineaire(t[i + 1]) + .0722 * lineaire(t[i + 2]))
            t[i] = t[i + 1] = t[i + 2] = y
        at.data.foreach_set("color_srgb", t)


def temoins():
    tem = {}
    for o in bpy.context.scene.objects:
        me = o.data
        at, n = me.color_attributes[ATTR], len(me.loops)
        tem[o.name] = [[i, [round(x, 5) for x in me.vertices[me.loops[i].vertex_index].co], [round(c * 255) for c in at.data[i].color_srgb[:3]],
                        [round(x, 4) for x in me.corner_normals[i].vector]] for i in sorted({int(k * (n - 1) / 47) for k in range(48)})]
    return tem


def exporter(chemin):
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = bpy.context.scene.objects[0]
    bpy.ops.export_scene.fbx(filepath=chemin, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
    print("EXPORT", chemin, os.path.getsize(chemin), "octets")


def main():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    blanc = bpy.data.materials.new("Pirate_Blanc")
    blanc.use_nodes = True
    b = next(n for n in blanc.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (1, 1, 1, 1)
    b.inputs["Roughness"].default_value = .45
    print("CURSED TREASURE : objets d'effets")
    for mod in (coffre, capitaine, pieces):
        mod.construire(P)
        REPERES.update(getattr(mod, "REPERES", {}))
        NOTES.update(getattr(mod, "NOTES", {}))
    for n in BUDGET:
        if n in P:
            p = P[n]
            r = dict(dict(ombres=(n,), portee=.12, force=.9, bosse=.9), **getattr(p, "reglages", {}))
            finir(p, [P[q] for q in r["ombres"]], portee=r["portee"], blanc=blanc, bosse=r["bosse"], force=r["force"], teinte=getattr(p, "teinte", None))
    for n, p in REPERES.items():
        repere(n, p, blanc)
    fiche()
    t = {"couleurs": temoins()}
    exporter(FBX)
    griser()
    t["neutres"] = temoins()
    exporter(NEUTRE)
    with open(os.path.join(D, "temoins.json"), "w", encoding="utf-8") as f:
        json.dump(t, f)


main()
