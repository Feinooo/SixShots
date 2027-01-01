# -*- coding: utf-8 -*-
"""
Équité : combien de temps NIGHT EXPRESS cache-t-il quelque chose au tueur ? On reprend ce que le VRAI module a posé, image par image (banc.py, scène
« couverture », 60 images par seconde), et on tire un rayon de l'oeil du tueur vers des points placés 5 et 10 studs derrière l'hélice, et au ras de
la victime. Un point est caché quand moins de la moitié de la lumière passe (pièces translucides, bouffées et ronds de vapeur compris).
    blender.exe -b --factory-startup -P couverture.py -- <scene.json> [<autre.json> ...]
Rend, par distance : pour un adversaire entier (2 x 5 studs, caché à plus de 70 %), la plus longue durée d'affilée et la durée en tout ; et pour le pire
point, hors de la voie (un point derrière un rail, large de deux doigts, y reste tant que la voie est là : il ne cache personne).
"""
import bpy
import json
import math
import os
import sys
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ICI = os.path.dirname(os.path.abspath(__file__))
MON = os.path.dirname(ICI)
TRAIN = os.path.normpath(os.path.join(MON, "..", "..", "..", "couteaux", "finishers", "lasttrain"))
S = bpy.context.scene


def vider():
    for o in list(S.objects):
        bpy.data.objects.remove(o, do_unlink=True)


vider()
MAILLES = {}
for f in (os.path.join(TRAIN, "LastTrain_Effets.fbx"), os.path.join(MON, "SheriffLastTrainNuit_Effets.fbx")):
    bpy.ops.import_scene.fbx(filepath=f)
    bpy.context.view_layer.update()
    for o in S.objects:
        if o.type == "MESH" and not o.name.startswith("Marqueur"):
            v = np.array([tuple(o.matrix_world @ x.co) for x in o.data.vertices])
            v = np.stack([-v[:, 0], v[:, 2], v[:, 1]], 1)          # repère du jeu
            mi, ma = v.min(0), v.max(0)
            MAILLES[o.name] = ((v - (mi + ma) / 2) / np.maximum(ma - mi, 1e-4), [list(p.vertices) for p in o.data.polygons])
    vider()


def image(im):
    """un arbre par pièce translucide, un seul pour les pleines"""
    R = []
    for p in im["pieces"]:
        if p["nom"] not in MAILLES or p["tr"] > .97:
            continue
        v, f = MAILLES[p["nom"]]
        x, y, z, *r = p["cf"]
        w = (v * np.array(p["taille"])) @ np.array(r).reshape(3, 3).T + np.array((x, y, z))
        c = (w.max(0) + w.min(0)) / 2
        R.append((BVHTree.FromPolygons([Vector(q) for q in w], f), p["tr"], Vector(c), float(np.linalg.norm(w - c, axis=1).max()), p["nom"].startswith(("Helice", "Rails"))))
    return R


def passe(R, im, o, d, l):
    """la part de lumière qui passe le long du rayon : en tout, et sans compter la voie"""
    k, voie = 1.0, 1.0
    for T, tr, c, r, rail in R:
        q = c - o
        s = q.dot(d)
        if s < -r or s > l + r or (q - d * s).length > r:
            continue
        n, a = 0, 0.0
        while n < 12:                                            # (une face sur deux : on entre, puis on sort ; seule l'entrée se voit)
            h = T.ray_cast(o + d * a, d, l - a)
            if h[0] is None:
                break
            n += 1
            a += h[3] + 1e-3
        if rail:
            voie *= tr ** ((n + 1) // 2)
        else:
            k *= tr ** ((n + 1) // 2)
        if k < .02:
            return k, k
    for q in im["particules"]:
        if q["im"] != "bouffee" or q["tr"] > .97:
            continue
        v = Vector(q["p"]) - o
        s = v.dot(d)
        if 0 < s < l:
            e = (v - d * s).length / (q["s"] / 2)
            if e < .8:
                k *= 1 - (1 - q["tr"]) * min(1, (.8 - e) / .35)
    for q in im.get("images", []):
        if q["im"] not in ("rond", "nuit") or q["face"] == "Top":
            continue
        x, y, z, *r = q["cf"]
        r = np.array(r).reshape(3, 3)
        n = Vector(r[:, 2])
        if abs(d.dot(n)) < 1e-3 or (d.dot(n) < 0) == (q["face"] == "Front"):
            continue
        s = (Vector((x, y, z)) - o).dot(n) / d.dot(n)
        if 0 < s < l:
            p = o + d * s - Vector((x, y, z))
            e = math.hypot(p.dot(Vector(r[:, 0])) / (q["taille"][0] / 2), p.dot(Vector(r[:, 1])) / (q["taille"][1] / 2))
            if e < 1:
                k *= 1 - (1 - q["tr"]) * (1 if q["im"] == "nuit" and e < .6 or q["im"] == "rond" and .55 < e < .9 else .3)
    return k * voie, k


for f in sys.argv[sys.argv.index("--") + 1:]:
    D = json.load(open(f, encoding="utf-8"))
    o, k, piv = Vector(D["camera"]), D["k"], Vector(D["pivot"])
    ims = [im for im in D["images"] if .2 <= im["t"] <= 3.1]
    dt = ims[1]["t"] - ims[0]["t"]
    X, H = np.arange(-16, 16.1, 1.0), np.arange(.5, 5.3, .75)
    fond = piv.z - 12 * k
    plans = {"au ras de la victime": piv.z - .8, "5 studs derrière l'hélice": fond - 5, "10 studs derrière": fond - 10}
    vu = {n: np.zeros((2, len(ims), len(X), len(H)), bool) for n in plans}
    for i, im in enumerate(ims):
        R = image(im)
        for n, z in plans.items():
            for a, x in enumerate(X):
                for b, h in enumerate(H):
                    v = Vector((x, piv.y + h - .2, z)) - o
                    vu[n][:, i, a, b] = [q < .5 for q in passe(R, im, o, v.normalized(), v.length)]
    print("\n%s : tueur à %.1f studs, échelle %.2f, une image = %.3f s" % (os.path.basename(f), math.hypot(o.x, o.z), k, dt))
    def suite(m):
        """la plus longue durée d'affilée, par colonne"""
        n, pire = np.zeros(m.shape[1:]), np.zeros(m.shape[1:])
        for l in m:
            n = np.where(l, n + 1, 0)
            pire = np.maximum(pire, n)
        return pire

    for n, (tout, sans) in vu.items():
        corps = np.stack([tout[:, a:a + 3].reshape(len(tout), -1).mean(1) > .7 for a in range(len(X) - 2)], 1)
        pire = suite(sans)
        q = np.unravel_index(pire.argmax(), pire.shape)
        quand = [round(ims[i]["t"], 2) for i in range(len(ims)) if sans[i][q]]
        print("  %-27s adversaire entier : %.3f s d'affilée, %.3f s en tout ; le pire point : %.3f s d'affilée, %.3f s en tout (x %+.0f, h %.1f, de %s à %s)" % (
            n, suite(corps).max() * dt, corps.sum(0).max() * dt, pire.max() * dt, sans.sum(0).max() * dt, X[q[0]], H[q[1]], quand[0] if quand else "-", quand[-1] if quand else "-"), flush=True)
print("FINI")
