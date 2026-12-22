# -*- coding: utf-8 -*-
"""Outils communs aux contrôles et aux rendus : relit Dawnlotus_Effets.fbx (ce que Roblox recevra) et monte le lotus géant
d'après les inclinaisons / rayons de fiche.json, et rien d'autre."""
import bpy
import json
import math
import os
from mathutils import Vector, Matrix

D = r"C:\Users\User\Documents\SixShots\blender\dawnlotus\effets"
FBX = os.path.join(D, "Dawnlotus_Effets.fbx")
FICHE = os.path.join(D, "fiche.json")


def vider():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def importer():
    """{nom: objet} depuis le FBX, transformations figées dans la géométrie."""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=FBX)
    bpy.context.view_layer.update()
    out = {}
    for o in [o for o in bpy.data.objects if o not in avant]:
        if o.type == "MESH":
            o.data.transform(o.matrix_world)
            o.parent = None
            o.matrix_world = Matrix.Identity(4)
            out[o.name] = o
    return out


def lire_fiche():
    with open(FICHE, encoding="utf-8") as f:
        return json.load(f)


def angles(fiche, etat):
    """{rang: inclinaison en degrés}, relèvement. etat = 'ferme' | 'mi' | 'ouvert'."""
    L = fiche["lotus"]
    return {k: r["inclinaison_deg"][etat] for k, r in L["rangs"].items()}, L["releve_charnieres"][etat]


def matrices_lotus(fiche, etat, H=1.0, centre=(0, 0, 0), releve=None):
    """[(nom d'objet, matrice monde)] du lotus monté : 8 ext + 8 mil + 6 int + coeur. H = hauteur du pétale extérieur."""
    L = fiche["lotus"]
    inc, rel = angles(fiche, etat)
    rel = rel if releve is None else releve
    out = []
    for k, r in L["rangs"].items():
        for i in range(r["nombre"]):
            az = math.radians(r["decalage_azimut_deg"] + 360.0 * i / r["nombre"])
            M = (Matrix.Translation(Vector(centre) + Vector((math.cos(az), math.sin(az), 0)) * r["rayon_charnieres"] * H
                                    + Vector((0, 0, rel * H)))
                 @ Matrix.Rotation(az - math.pi / 2, 4, "Z") @ Matrix.Rotation(-math.radians(inc[k]), 4, "X")
                 @ Matrix.Scale(r["echelle"] * H, 4))
            out.append((r["objet"], M))
    c = L["coeur"]
    out.append((c["objet"], Matrix.Translation(Vector(centre) + Vector((0, 0, c["z"][etat] * H))) @ Matrix.Scale(c["echelle"] * H, 4)))
    return out


def copie(objs, nom, M):
    o = bpy.data.objects.new(nom + "_c", objs[nom].data)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = M
    return o


def monter_lotus(objs, fiche, etat, H=1.0, centre=(0, 0, 0), releve=None):
    return [copie(objs, n, M) for n, M in matrices_lotus(fiche, etat, H, centre, releve)]


def personnage(H=7.0):
    """Mannequin 6 de haut, 3 de large (épaules + bras) pour des pétales de 7 : [(centre, demi-dimensions)] en studs."""
    s = H / 7.0
    b = [((-.5, 0, 1.0), (.45, .5, 1.0)), ((.5, 0, 1.0), (.45, .5, 1.0)), ((0, 0, 3.3), (1.0, .55, 1.3)),
         ((-1.25, 0, 3.3), (.25, .4, 1.3)), ((1.25, 0, 3.3), (.25, .4, 1.3)), ((0, 0, 5.3), (.65, .65, .7))]
    return [(Vector(c) * s, Vector(d) * s) for c, d in b]
