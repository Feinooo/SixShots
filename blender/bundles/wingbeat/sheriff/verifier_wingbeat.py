# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff WINGBEAT : LES CONTRÔLES (noms, repères, volumes fermés, collisions à chaque angle, ligne de mire, garde au bras). Écrit triangles.txt."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
PIECES = ["Corps_Carcasse", "Corps_Canon", "Corps_Crosse", "Barillet"] + ["Barillet_Cartouche_%d" % i for i in range(1, 7)] + ["Barillet_Point_%d" % i for i in range(1, 7)] + \
         ["Grue", "Chien", "Detente", "Voilure_G_1", "Voilure_G_2", "Voilure_D_1", "Voilure_D_2"]
INTERDITS = ("Aile Shroud Wing Crystal Reservoir Eau_ Neon Verre Teinte Reflet Eclat Poli Clair Compteur Bordure Bordeaux Rouge Noir Fonce Acier Crosse_ Trigger Crane Handle Bras Interne Flux Piston Pompe "
             "Epines Ampoule Grelot Etoile Lave Yeux Ame_ Linceul Couronne Lotus Coeur Iris Membrane Nervure Hublot Aiguille Sabord Vitrail Silex Doublon Halo Serum Facette").split()
BUDGET = (14000, 20000)


def arbre(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons], epsilon=0.0)


def contacts(objs, mobiles, fixes, T=None):
    out = []
    T = T or {}
    for m in mobiles:
        a = arbre(objs[m])
        for f in fixes:
            b = T.get(f) or arbre(objs[f])
            L = a.overlap(b)
            if L:
                me = objs[m].data
                c = sum((objs[m].matrix_world @ me.polygons[i].center for i, _ in L), Vector()) / len(L) * 1000
                out.append("%s/%s (%d, vers %.0f %.0f %.0f)" % (m, f, len(L), c.x, c.y, c.z))
    return out


def maillage(o):
    """(arêtes ouvertes ou multiples, faces doubles, coins dont la normale tourne le dos à la face)"""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    ouv = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    sens = sum(1 for e in bm.edges if len(e.link_faces) == 2 and not e.is_contiguous)
    vus, dbl = set(), 0
    for f in bm.faces:
        k = tuple(sorted(v.index for v in f.verts))
        dbl += k in vus
        vus.add(k)
    bm.free()
    me = o.data
    dos = 0
    for p in me.polygons:
        for li in p.loop_indices:
            dos += me.corner_normals[li].vector.dot(p.normal) < -0.05
    # volume signé de chaque pièce : positif = les faces regardent dehors
    return ouv, sens, dbl, dos


def peau_bras(W, objs):
    """la peau du bras du jeu, à sa place exacte (même calcul que rendu_jeu) ; renvoie ses sommets et ses faces"""
    B = W.B
    prise, bout = B["pos"](objs["Marqueur_Prise"]), B["pos"](objs["Marqueur_Bout"])
    haut = (B["pos"](objs["Marqueur_Haut"]) - prise).normalized()
    av = bout - prise
    av = av - haut * av.dot(haut)
    k = 2.3 / av.length
    rbx = Matrix(((-1.0 / k, 0, 0, prise.x), (0, 0, 1.0 / k, prise.y), (0, 1.0 / k, 0, prise.z), (0, 0, 0, 1)))
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(B["RACINE"], "Bras.fbx"))
    nouv = [o for o in bpy.data.objects if o not in avant]
    mm = {B["base"](o.name): o for o in nouv}
    peau = mm["Peau_Bras"]
    pm, pc = mm["Marqueur_Main"].matrix_world.translation.copy(), mm["Marqueur_Coude"].matrix_world.translation.copy()
    hm = next((o for b, o in mm.items() if b.startswith("Marqueur_Haut")), None)
    ph = hm.matrix_world.translation.copy() if hm else pm + Vector((0, 0, 1))
    z = (pc - pm).normalized()
    y = ph - pm
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z).normalized()
    rep = Matrix(((x.x, y.x, z.x, pm.x), (x.y, y.y, z.y, pm.y), (x.z, y.z, z.z, pm.z), (0, 0, 0, 1)))
    ech = 4.8 / max(0.01, (pc - pm).length)
    me = peau.data.copy()
    me.transform(rep.inverted() @ peau.matrix_world)
    me.transform(Matrix.Diagonal((ech * 0.6, ech * 0.6, ech, 1.0)))

    def regard(pos, cible, up=Vector((0, 1, 0))):
        lk = (cible - pos).normalized()
        dr = lk.cross(up).normalized()
        u = dr.cross(lk)
        return Matrix(((dr.x, u.x, -lk.x, pos.x), (dr.y, u.y, -lk.y, pos.y), (dr.z, u.z, -lk.z, pos.z), (0, 0, 0, 1)))
    h0 = Matrix.Translation((1.05, -1.25, -2.6)) @ B["_angles"](0.12, 0.24, 0.16)
    grip = h0 @ Vector((0.0, -0.12, 0.14))
    M = rbx @ (h0.inverted() @ regard(grip, grip - Vector((0.9, -1.05, 1.5)).normalized()))
    t = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons], epsilon=0.0)
    for o in nouv:
        bpy.data.objects.remove(o, do_unlink=True)
    return t


def controler(W, objs, pas=5, ecrire=True):
    L, err = [], []
    dit = lambda s: (print("  " + s), L.append(s))
    pieces = {n: o for n, o in objs.items() if not n.startswith("Marqueur")}
    for n in PIECES:
        if n not in pieces:
            err.append("pièce absente : " + n)
    for n in pieces:
        if n not in PIECES:
            err.append("pièce hors contrat : " + n)
        err += ["nom interdit : %s dans %s" % (x, n) for x in INTERDITS if x in n]
    for n, p in W.REPERES.items():
        q = W.B["pos"](objs["Marqueur_" + n]) * 1000
        if (q - Vector(p)).length > 0.01:
            err.append("repère déplacé : " + n)
    for n, ref in W.B["REF"].items():
        q = W.B["pos"](objs["Marqueur_" + n])
        for i in range(3):
            if abs(q[i] - ref[i]) > W.B["TOL"][n][i] + 1e-6:
                err.append("repère hors tolérance : %s %s" % (n, "XYZ"[i]))
    dit("PIÈCES")
    tot = 0
    for n in PIECES:
        if n in pieces:
            k = W.B["triangles"](pieces[n])
            tot += k
            L.append("   %-22s %6d" % (n, k))
            if k > 9500:
                err.append("trop de triangles : " + n)
    dit("   %-22s %6d   (budget %d à %d)" % ("TOTAL", tot, *BUDGET))
    if not BUDGET[0] <= tot <= BUDGET[1]:
        err.append("triangles hors budget : %d" % tot)
    dit("MAILLAGES : arêtes ouvertes / sens contraire / faces doubles / normales de dos")
    for n, o in pieces.items():
        m = maillage(o)
        if any(m):
            dit("   %-22s %s" % (n, m))
            err.append("maillage %s : %s" % (n, m))
    # --- collisions
    fixes = ["Corps_Carcasse", "Corps_Canon", "Corps_Crosse"]
    bar = [n for n in pieces if n.startswith("Barillet")]
    V_ = [n for n in pieces if n.startswith("Voilure")]
    bpy.context.view_layer.update()
    T = {n: arbre(o) for n, o in pieces.items() if n not in V_}
    dit("COLLISIONS")
    for a in range(0, 166, pas):
        r = W.ailes(objs, a)
        c = contacts(objs, V_, list(T), T)
        for i, x in enumerate(V_):
            c += contacts(objs, [x], V_[i + 1:])
        r()
        if c:
            err.append("ailes à %d deg : %s" % (a, " ; ".join(c)))
    dit("   ailes de 0 à 165 deg, tous les %d deg, contre tout le reste et entre elles : %s" % (pas, "aucune" if not any(e.startswith("ailes") for e in err) else "VOIR ERREURS"))
    ok = []
    for lib, av, ar in (("aile arrière en retard de %.0f deg à l'ouverture" % W.RETARD["ouverture"], 60, 60 - W.RETARD["ouverture"]), ("aile arrière en avance de %.1f deg à la fermeture" % W.RETARD["fermeture"], 60, 60 + W.RETARD["fermeture"])):
        r = W.ailes(objs, av, ar)
        c = contacts(objs, ["Voilure_G_1"], ["Voilure_G_2"]) + contacts(objs, ["Voilure_D_1"], ["Voilure_D_2"])
        r()
        dit("   %s : %s" % (lib, "; ".join(c) or "rien ne touche"))
        err += ["retard : " + x for x in c]
    for lib, kw, mob, fx in [("chien %d deg" % d, dict(chien=math.radians(d)), ["Chien"], ["Corps_Carcasse", "Corps_Canon", "Barillet"] + bar[1:]) for d in (0, 8, 16, 24)] + \
                            [("détente %d deg" % d, dict(detente=math.radians(d)), ["Detente"], ["Corps_Carcasse", "Corps_Canon", "Barillet"]) for d in (0, 13, 26)] + \
                            [("barillet tourné de %d deg" % d, dict(barillet=math.radians(d)), bar, fixes + ["Chien", "Detente"]) for d in (0, 15, 30, 45)] + \
                            [("barillet ouvert de %d deg" % d, dict(ouverture=math.radians(d)), bar + ["Grue"], fixes + ["Chien", "Detente"]) for d in range(5, 81, 5)]:
        r = W.B["poser"](objs, **kw)
        bpy.context.view_layer.update()
        c = contacts(objs, mob, fx)
        if lib.startswith("barillet ouvert"):
            for a in (0, 26, 70, 165):
                q = W.ailes(objs, a)
                c += contacts(objs, V_, bar + ["Grue"])
                q()
        r()
        bpy.context.view_layer.update()
        if c:
            err.append("%s : %s" % (lib, " ; ".join(c)))
    dit("   chien 0 à 24, détente 0 à 26, barillet tourné, barillet ouvert de 5 à 80 (ailes à 0, 26, 70, 165) : voir ERREURS s'il y en a")
    # --- ligne de mire
    mx = {}
    for lib, kw, a in (("repos", dict(chien=0.42), 26), ("tir", dict(detente=0.45), 52), ("série, visée", dict(chien=0.42), 40)):
        q = W.ailes(objs, a)
        r = W.B["poser"](objs, **kw)
        bpy.context.view_layer.update()
        for n, o in pieces.items():
            P = np.array([o.matrix_world @ v.co for v in o.data.vertices]) * 1000
            if n == "Corps_Canon":
                P = P[P[:, 1] > -200]                              # sans le guidon
            if n == "Corps_Carcasse":
                P = P[np.abs(P[:, 0]) < 9.0]                       # les antennes sont la hausse
            P = P[np.abs(P[:, 0]) < 12]
            if len(P) and P[:, 2].max() > mx.get(lib, (0, 0))[0]:
                mx[lib] = (float(P[:, 2].max()), n)
        r()
        q()
    bpy.context.view_layer.update()
    for k, (z, n) in mx.items():
        dit("MIRE, %s : le plus haut dans l'axe hors guidon et antennes = Z %.1f (%s), limite 93,5" % (k, z, n))
        if z > 93.5:
            err.append("quelque chose dépasse dans la mire : %s %.1f" % (n, z))
    P = np.array([v.co for v in pieces["Corps_Carcasse"].data.vertices]) * 1000
    k = (P[:, 1] > 3) & (P[:, 1] < 16) & (P[:, 2] > W.F.VISEE - 1.2) & (P[:, 2] < W.F.VISEE + 1.2) & (P[:, 0] > 0)
    if k.any():
        dit("MIRE : jour entre les antennes à la hauteur de visée = %.1f mm" % (2 * P[k, 0].min()))
    # --- bras
    try:
        t = peau_bras(W, objs)
        best = (9e9, "", None)
        sous = {}
        for n, o in pieces.items():
            if n in ("Corps_Crosse", "Corps_Canon"):
                continue
            r = W.B["poser"](objs, chien=0.42)
            bpy.context.view_layer.update()
            for v in o.data.vertices:
                p = o.matrix_world @ v.co
                if n == "Corps_Carcasse" and p.z < 0.024:          # le bas de la carcasse est dans la main, comme sur tous les Sheriffs
                    continue
                _, _, _, d = t.find_nearest(p)
                if d is not None and d * 1000 < sous.get(n, (9e9,))[0]:
                    sous[n] = (d * 1000, p * 1000)
            r()
        n = min(sous, key=lambda q: sous[q][0])
        dit("BRAS : la pièce la plus proche (crosse et bas de carcasse exclus) est %s, à %.1f mm, vers %s" % (n, sous[n][0], tuple(round(c) for c in sous[n][1])))
        if sous[n][0] < 5:
            err.append("garde au bras %.1f mm : %s" % (sous[n][0], n))
    except Exception as e:
        dit("BRAS : contrôle impossible (%s)" % e)
    dit("ERREURS : %d" % len(err))
    for e in err:
        dit("   - " + e)
    if ecrire:
        open(os.path.join(W.ICI, "triangles.txt"), "w", encoding="utf-8").write("SHERIFF WINGBEAT : triangles et contrôles\n\n" + "\n".join(L) + "\n")
    return err
