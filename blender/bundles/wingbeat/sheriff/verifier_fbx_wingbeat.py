# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff WINGBEAT : contre-vérification INDÉPENDANTE de la livraison. Scène vide, on n'importe que Sheriff_Wingbeat.fbx, on ne lit que fiche.json et les 5 cartes ;
on rejoue les ailes et la mécanique depuis fiche.json seule et on compte les contacts. Ajoute son résultat à triangles.txt. Lancer par lancer_blender.sh (ou appeler verifier())."""
import os, json, math
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
D = os.path.dirname(os.path.abspath(__file__))
ATTENDUES = ["Corps_Carcasse", "Corps_Canon", "Corps_Crosse", "Barillet", "Grue", "Chien", "Detente", "Voilure_G_1", "Voilure_G_2", "Voilure_D_1", "Voilure_D_2"] + \
            ["Barillet_%s_%d" % (n, i) for n in ("Cartouche", "Point") for i in range(1, 7)]


def verifier(fbx="Sheriff_Wingbeat.fbx", prefixe="Wingbeat", ecrire=True):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, fbx))
    bpy.context.view_layer.update()
    O = {o.name.split(".")[0]: o for o in bpy.data.objects}
    F = json.load(open(os.path.join(D, "fiche.json"), encoding="utf-8"))
    L, err = [], []
    P = [b for b, o in O.items() if o.type == "MESH" and not b.startswith("Marqueur")]
    for b in sorted(set(ATTENDUES) ^ set(P)):
        err.append("pièce absente ou en trop : " + b)
    tri = {b: sum(len(p.vertices) - 2 for p in O[b].data.polygons) for b in P}
    lourde = max(tri, key=tri.get)
    L.append("   %d pièces, %d triangles relus dans le FBX (la plus lourde : %s, %d)" % (len(P), sum(tri.values()), lourde, tri[lourde]))
    if not 14000 <= sum(tri.values()) <= 20000 or tri[lourde] > 9500:
        err.append("budget")
    for n, p in F["reperes"].items():
        o = O.get("Marqueur_" + n)
        c = o and sum((o.matrix_world @ Vector(v) for v in o.bound_box), Vector()) / 8
        if not o or (c - Vector(p)).length > 2e-4:
            err.append("repère %s absent ou déplacé" % n)
    L.append("   %d repères de fiche.json comparés au FBX (écart toléré 0,2 mm)" % len(F["reperes"]))
    for b in P:
        if not b.startswith("Barillet_Point"):
            u = O[b].data.uv_layers.active
            if u is None or any(not -1e-4 <= c <= 1.0001 for q in u.data for c in q.uv):
                err.append("UV absents ou hors de l'atlas : " + b)
    for s in ("Couleur", "Metal", "Rugosite", "Normale", "Emissif"):
        im = bpy.data.images.load(os.path.join(D, "%s_%s.png" % (prefixe, s)))
        if tuple(im.size) != (2048, 2048):
            err.append("carte %s : %s" % (s, tuple(im.size)))
    base = {b: O[b].matrix_world.copy() for b in P}
    ail = [p for p in F["pivots"] if p["pieces"][0].startswith("Voilure")]

    def arbre(b):
        return BVHTree.FromPolygons([O[b].matrix_world @ v.co for v in O[b].data.vertices], [tuple(p.vertices) for p in O[b].data.polygons], epsilon=0.0)

    def tourner(p, a):
        c = Vector(p["point"])
        M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, Vector(p["axe"])) @ Matrix.Translation(-c)
        for b in p["pieces"]:
            if b in base:
                O[b].matrix_world = M @ base[b]
    fixes = [b for b in P if not b.startswith("Voilure")]
    AF = {b: arbre(b) for b in fixes}
    n = 0
    for a in range(0, 166, 5):
        for p in ail:
            tourner(p, a)
        bpy.context.view_layer.update()
        A = {b: arbre(b) for p in ail for b in p["pieces"]}
        N = list(A)
        for i, x in enumerate(N):
            for y in fixes + N[i + 1:]:
                k = len(A[x].overlap(AF.get(y) or A[y]))
                if k:
                    n += 1
                    err.append("ailes à %d : %s touche %s (%d)" % (a, x, y, k))
    L.append("   ailes rejouées depuis fiche.json, 0 à 165 degrés tous les 5 : %d contact" % n)
    T = ["CONTRE-VÉRIFICATION du FBX réimporté seul"] + L + ["   ERREURS : %d" % len(err)] + ["     - " + e for e in err[:30]]
    print("\n".join(T))
    if ecrire:
        f = os.path.join(D, "triangles.txt")
        s = open(f, encoding="utf-8").read().split("CONTRE-VÉRIFICATION")[0].rstrip()
        open(f, "w", encoding="utf-8", newline="\n").write(s + "\n\n" + "\n".join(T) + "\n")
    return err


if __name__ == "__main__":
    verifier()
