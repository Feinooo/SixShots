# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : LA CHAÎNE (appelée par build_sheriff_bigcatch.py). Aucune forme n'est décidée ici.
  geo    pièces, repères, fiche.json, _cache/geo.blend, triangles
  uv     dépliage et rangement de l'atlas
  cuire  _cache/ pour la peinture : geo.npz (coins des faces), ombre.npy (occlusion), arete.npy (normales adoucies des arêtes vives)
  fbx    Sheriff_BigCatch.fbx et BigCatch_Sheriff.blend
"""
import bpy, bmesh, os, sys, math, json, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import outils_sheriff_bigcatch as K
RES = 2048
INTERDITS = ("Aile", "Shroud", "Wing", "Crystal", "Reservoir", "Eau_", "Neon", "Verre", "Teinte", "Reflet", "Eclat", "Poli", "Clair", "Compteur", "Bordure", "Bordeaux", "Rouge", "Noir",
             "Fonce", "Acier", "Crosse_", "Trigger", "Crane", "Handle", "Bras", "Interne", "Flux", "Piston", "Pompe", "Epines", "Ampoule", "Grelot", "Etoile", "Lave", "Yeux", "Ame_",
             "Linceul", "Couronne", "Lotus", "Coeur", "Iris", "Membrane", "Nervure", "Hublot", "Aiguille", "Sabord", "Vitrail", "Silex", "Doublon", "Halo", "Serum", "Facette")


def vider():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)


def marqueur(nom, pos, coll):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.003, matrix=Matrix.Translation(Vector(pos)))
    me = bpy.data.meshes.new("Marqueur_" + nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(K.mat_uni("BC_Repere", (255, 0, 255), 0, 0.5))
    o = bpy.data.objects.new("Marqueur_" + nom, me)
    coll.objects.link(o)
    o.hide_render = True
    return o


def fiche(B):
    r = B.reperes()
    return {
        "id": B.ID, "nom": "BIG CATCH", "modele": "SheriffMesh_BigCatch", "rarete": "EPIC",
        "corps": [66, 118, 58], "crosse": [34, 66, 38], "detail": [210, 162, 82], "accent": [222, 92, 24],
        "reperes": {n: [round(c, 6) for c in v] for n, v in sorted(r.items())},
        "convention_pivots": "repère Blender en mètres, règle de la main droite ; 0 deg = pose modélisée ; pos = point + R(axe, angle) * (pos0 - point). Repère outil Roblox : "
                             "(x, y, z) - Prise -> (-x, z, y) * 8,75 ; un axe se transforme de la même façon, même angle, même signe.",
        "pivots": B.pivots(),
        "mecanique": {"chien_arme_deg": 24, "detente_tiree_deg": 26, "barillet_pas_deg": 60, "barillet_ouvert_deg": 80},
        "pieces": list(B.PIECES),
        "textures": {"taille": RES, "couleur": "BigCatch_Couleur.png", "metal": "BigCatch_Metal.png", "rugosite": "BigCatch_Rugosite.png", "normale": "BigCatch_Normale.png", "emissif": None},
    }


def geo(B):
    vider()
    c = bpy.data.collections.new("BigCatch_Sheriff")
    bpy.context.scene.collection.children.link(c)
    objs, detail = B.construire(c)
    for n, p in B.reperes().items():
        marqueur(n, p, c)
    json.dump(fiche(B), open(os.path.join(B.ICI, "fiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(B.CACHE, exist_ok=True)
    json.dump(detail, open(os.path.join(B.CACHE, "detail.json"), "w"))
    tot = {}
    for g, n, t in detail:
        tot[g] = tot.get(g, 0) + t
        print("   %-22s %-18s %6d" % (g, n, t))
    for g, t in tot.items():
        print("   %-24s %6d" % (g, t))
    print("   TOTAL %d triangles" % sum(tot.values()))
    for n in B.PIECES:
        assert n in objs, "pièce absente : " + n
        assert not [x for x in INTERDITS if x in n], "nom interdit : " + n
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(B.CACHE, "geo.blend"), compress=True)
    return objs


def faire(B, etapes):
    t0 = time.time()
    tout = "tout" in etapes
    if tout or "geo" in etapes:
        geo(B)
    else:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(B.CACHE, "geo.blend"))
    for e in ("uv", "cuire", "fbx"):
        if tout or e in etapes:
            getattr(__import__("sortie_sheriff_bigcatch"), e)(B)
    print("FAIT %s en %.1f s" % (" ".join(etapes), time.time() - t0), flush=True)
