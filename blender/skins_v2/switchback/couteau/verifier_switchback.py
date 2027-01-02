# -*- coding: utf-8 -*-
"""SWITCHBACK : les preuves (appelé par build_switchback.py, étape « modele »). Écrit fiche.json et verification.txt.
Rien ne se traverse sur toute la course, volumes fermés, pas de fente, repères identiques au Classic."""
import bpy, os, math, json, time, subprocess
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
Z = np.array

MESURE = r'''
import bpy, json, collections
def ouvertes(me):
    n = collections.Counter(me.loops[i].edge_index for p in me.polygons for i in p.loop_indices); chef = list(range(len(me.vertices)))
    def tete(i):
        while chef[i] != i: chef[i] = chef[chef[i]]; i = chef[i]
        return i
    for e in me.edges: chef[tete(e.vertices[0])] = tete(e.vertices[1])
    return [sum(n[i] != 2 for i in range(len(me.edges))), len(me.edges), len({tete(i) for i in range(len(chef))})]
r = {}
for k, f in (("classic", %r), ("neuf", %r)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); bpy.context.view_layer.update(); d = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        p = [o.matrix_world @ v.co for v in o.data.vertices]; o.data.calc_loop_triangles()
        d[o.name] = {"min": [min(q[i] for q in p) for i in range(3)], "max": [max(q[i] for q in p) for i in range(3)], "tris": len(o.data.loop_triangles), "ouvertes": ouvertes(o.data), "uv": [u.name for u in o.data.uv_layers]}
    r[k] = d
print("MESURE_JSON" + json.dumps(r))
'''


def mesurer(B):
    p = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-expr", MESURE % (os.path.join(B.ICI, "..", "..", "..", "Knife.fbx"), B.FBX)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    for l in p.stdout.splitlines():
        if l.startswith("MESURE_JSON"):
            return json.loads(l[11:])
    raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])


def contacts(B, objs, pas=3):
    """triangles qui se coupent entre les trois groupes, sur toute la course. Les rondelles tournent sur place dans le talon : comptées à part."""
    F = B.F
    geo = {}
    for g, noms in B.GROUPES.items():
        v, f, qui = [], [], []
        for n in noms:
            me = objs[n].data
            d = len(v)
            v += [x.co.copy() for x in me.vertices]
            me.calc_loop_triangles()
            f += [tuple(d + i for i in t.vertices) for t in me.loop_triangles]
            qui += [n] * len(me.loop_triangles)
        geo[g] = (v, f, qui)

    def rondelle(g, t):
        v, f, _ = geo[g]
        c = F.PB_F if g == "Roulis" else F.PA_F
        return all(math.hypot(v[i].y - c[0], v[i].z - c[1]) < 0.0525 and F.X_LAME - 0.0035 < abs(v[i].x) < F.X0 + 0.0045 for i in f[t])
    libres = {g: {i for i in range(len(geo[g][1])) if "Vis" in geo[g][2][i] and rondelle(g, i)} for g in ("Roulis", "MancheA")}

    def arbre(g, M, sans=()):
        v, f, _ = geo[g]
        return BVHTree.FromPolygons([M @ p for p in v], [t for i, t in enumerate(f) if i not in sans], all_triangles=True)
    I = Matrix.Identity(4)
    fautes = {}
    B_, L0 = arbre("Roulis", I, libres["Roulis"]), arbre("Lame", I)
    B0 = {}
    n = 0
    for L in range(0, 181):
        q = len(B_.overlap(arbre("Lame", B.matrices(L)["Lame"])))
        n += 1
        if q:
            fautes.setdefault("Manche B / Lame", []).append((L, q))
    for b in range(0, 181):
        q = len(L0.overlap(arbre("MancheA", B.pivot((0, *F.PA_F), (-1, 0, 0), b), libres["MancheA"])))
        n += 1
        if q:
            fautes.setdefault("Lame / Manche A", []).append((b, q))
    for L in range(0, 181, pas):
        for b in range(0, 181, pas):
            q = len(B_.overlap(arbre("MancheA", B.matrices(L, b)["MancheA"])))
            n += 1
            if q:
                fautes.setdefault("Manche B / Manche A", []).append((L, b, q))
    temoin = len(L0.overlap(arbre("MancheA", Matrix.Translation((0.010, 0, 0)) @ B.pivot((0, *F.PA_F), (-1, 0, 0), 180))))
    jeu = {}
    sa = BVHTree.FromPolygons(geo["Roulis"][0], [t for i, t in enumerate(geo["Roulis"][1]) if i not in libres["Roulis"]], all_triangles=True)
    for g1, g2, ar in (("Roulis", "Lame", sa), ("Lame", "MancheA", L0), ("Roulis", "MancheA", sa)):
        d = (9.0, None)
        ron = {i for t in libres.get(g2, ()) for i in geo[g2][1][t]}
        for L in ((0,) if g1 == "Lame" else range(0, 181, 15)):
            for b in ((0,) if g2 == "Lame" else range(0, 181, 15)):
                m = B.matrices(L, b)
                R = m[g1].inverted() @ m[g2]
                for i, p in enumerate(geo[g2][0][::2]):
                    if 2 * i in ron:
                        continue
                    r = ar.find_nearest(R @ p, d[0])
                    if r[3] is not None and r[3] < d[0]:
                        d = (r[3], (L, b))
        jeu[g1 + " / " + g2] = d
    return fautes, n, temoin, jeu


def fentes(objs, noms, zone, dirs, pas, secousse=0.0, taille=30):
    """taches de fond enfermées dans la silhouette, plus petites que `taille` rayons (les vrais trous sont bien plus grands)"""
    rng = np.random.default_rng(7)
    v, f = [], []
    for n in noms:
        me = objs[n].data
        me.calc_loop_triangles()
        d, q = len(v), rng.normal(size=3)
        q = Vector(q / np.linalg.norm(q) * secousse)
        v += [x.co + q for x in me.vertices]
        f += [tuple(d + i for i in t.vertices) for t in me.loop_triangles]
    t = BVHTree.FromPolygons(v, f, all_triangles=True)
    (y0, y1), (z0, z1) = zone
    ys, zs = np.arange(y0, y1, pas), np.arange(z0, z1, pas)
    tot, ou = 0, []
    for d in dirs:
        d = Vector(d).normalized()
        vide = Z([[t.ray_cast(Vector((0, y, z)) - d * 3, d)[0] is None for z in zs] for y in ys])
        tot += vide.size
        dehors = np.zeros_like(vide)
        dehors[[0, -1], :], dehors[:, [0, -1]] = vide[[0, -1], :], vide[:, [0, -1]]
        while True:
            g = dehors.copy()
            g[1:] |= dehors[:-1]; g[:-1] |= dehors[1:]; g[:, 1:] |= dehors[:, :-1]; g[:, :-1] |= dehors[:, 1:]
            g &= vide
            if (g == dehors).all():
                break
            dehors = g
        reste = {tuple(k) for k in np.argwhere(vide & ~dehors)}
        while reste:
            pile = [reste.pop()]
            tache = list(pile)
            while pile:
                i, j = pile.pop()
                for k in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if k in reste:
                        reste.remove(k); pile.append(k); tache.append(k)
            if len(tache) < taille:
                ou.append((round(float(ys[tache[0][0]]), 3), round(float(zs[tache[0][1]]), 3)))
    return len(ou), tot, ou


def fiche(B, mes, tri):
    F, m = B.F, mes["neuf"]
    centre = lambda d: [round((a + b) / 2, 5) for a, b in zip(d["min"], d["max"])]
    dim = lambda d: [round(b - a, 5) for a, b in zip(d["min"], d["max"])]
    X, ZA = [-1, 0, 0], [0, 1, 0]
    f = {
        "id": "Switchback", "nom_affiche": "SWITCHBACK", "rarete": "LEGENDARY", "modele": "KnifeMesh_Switchback", "fbx": "Knife_Switchback.fbx",
        "pose_exportee": "ouvert, prêt à frapper : toutes les articulations à 0",
        "repere": "Blender du modèle, comme blender/Knife.fbx : -y la pointe, z+ le bas de l'écran, x- vers l'oeil. Outil Roblox = (-x, z, y).",
        "groupes": B.GROUPES,
        "articulations": [
            {"nom": "Dos", "parent": None, "type": "glisse", "axe": [0, 0, 0], "direction": X, "direction_outil": "Vector3.xAxis", "min": 0, "max": 0.85, "note": "tout le couteau passe sur le dos de la main, vers l'oeil"},
            {"nom": "Paume", "parent": "Dos", "type": "pivot", "axe": [0, 0, 0], "direction": X, "direction_outil": "Vector3.xAxis", "min": -360, "max": 360, "note": "tout le couteau pivote dans la main, autour de la prise"},
            {"nom": "Avance", "parent": "Paume", "type": "glisse", "axe": [0, B.Y_AXE, 0], "direction": [0, -1, 0], "direction_outil": "-Vector3.zAxis", "min": 0, "max": 0.85, "note": "la main recule le long du manche B"},
            {"nom": "Roulis", "parent": "Avance", "type": "pivot", "axe": [0, B.Y_AXE, 0], "direction": ZA, "direction_outil": "Vector3.zAxis", "min": -360, "max": 360},
            {"nom": "Lame", "parent": "Roulis", "type": "pivot", "axe": [0, *F.PB_F], "direction": X, "direction_outil": "Vector3.xAxis", "min": 0, "max": 180},
            {"nom": "MancheA", "parent": "Lame", "type": "pivot", "axe": [0, *F.PA_F], "direction": X, "direction_outil": "Vector3.xAxis", "min": 0, "max": 180}],
        "sens": "angle + = sens inverse des aiguilles d'une montre à l'écran ; 0 = ouvert, 180 = fermé. TRANCHANT EN HAUT. Le manche B (côté dos, sans éperon) reste dans la main, la lame tourne sur B, le manche A (côté éperon) tourne sur la lame.",
        "manche_exporte_angle": "les deux manches ne sont pas tout à fait parallèles à l'ouverture : %.1f degrés, comme sur la référence" % F.TOUR_B,
        "reperes": {n: centre(d) for n, d in sorted(m.items()) if n.startswith("Marqueur")},
        "ecart_reperes_classic": {k: round(max(abs(a - b) for a, b in zip(centre(m["Marqueur_" + k]), centre(mes["classic"]["Marqueur_" + k]))), 6) for k in ("Prise", "Haut", "Bout")},
        "reperes_visuels": {"pointe": [0, *F.BOUT], "goujon": [0, *[round(float(v), 4) for v in F.finale([F.GOUJON])[0]]], "eperon": [0, *[round(float(v), 4) for v in F.finale([(-0.9650, 0.2015)])[0]]], "bout_manche_A": [0, *[round(float(v), 4) for v in F.finale(F.dans_manche([F.TROU2], "A"))[0]]],
                            "bout_manche_B": [0, *[round(float(v), 4) for v in F.finale(F.dans_manche([F.TROU2], "B"))[0]]], "demi_epaisseur": F.X1 + 0.002},
        "lame": {"centre": centre(m["Teinte_Lame"]), "taille": dim(m["Teinte_Lame"])},
        "pieces": {n: {"triangles": tri[n], "centre": centre(m[n]), "taille": dim(m[n])} for n in B.PIECES},
        "triangles": sum(tri.values()),
        "textures": {"taille": B.RES, **{k: "Switchback_%s.png" % v for k, v in (("couleur", "Couleur"), ("metal", "Metal"), ("rugosite", "Rugosite"), ("normale", "Normale"))}},
    }
    with open(os.path.join(B.ICI, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(f, h, ensure_ascii=False, indent=1)
    return f


def tout(B, objs, tri):
    mes = mesurer(B)
    f = fiche(B, mes, tri)
    m = mes["neuf"]
    fa, n, te, jeu = contacts(B, objs)
    L = ["SWITCHBACK : vérification écrite par build_switchback.py le %s" % time.strftime("%Y-%m-%d %H:%M"), "", "1. TRIANGLES PAR PIÈCE (repères exclus)"]
    L += ["   %-16s %5d" % (k, v) for k, v in tri.items()]
    L += ["   %-16s %5d   (budget 5 000 à 12 000, aucune pièce au-dessus de 6 000)" % ("TOTAL", sum(tri.values())), "",
          "2. RIEN NE SE TRAVERSE : triangles qui se coupent entre le manche B (tenu), la lame et le manche A (libre), %d poses" % n,
          "   Lame sur B : tous les degrés de 0 à 180 ; A sur la lame : tous les degrés ; A contre B : Lame 0 à 180 x MancheA 0 à 180, tous les 3 degrés."]
    for k, e in fa.items():
        L.append("   ERREUR %s : %d poses, par exemple %s" % (k, len(e), e[:4]))
    if not fa:
        L.append("   Résultat : 0 contact sur toute la course.")
    L.append("   Témoin (A décalé exprès de 0,010 en largeur) : %d triangles en contact trouvés : le contrôle voit bien les contacts." % te)
    L += ["   Jeu le plus petit (sommets, tous les 15 degrés) :"] + ["     %-20s %.4f en %s" % (k, d[0], d[1]) for k, d in jeu.items()]
    L += ["   (Les rondelles de laiton rentrent de 0,003 dans le talon : même axe que la rotation, elles y tournent sur place. Comptées à part.)"]
    L += ["", "3. VOLUMES FERMÉS : arêtes qui n'ont pas exactement deux faces, dans le FBX réimporté"]
    for k in tri:
        o, t, v = m[k]["ouvertes"]
        L.append("   %-16s %d ouverte sur %d, %d volume%s%s" % (k, o, t, v, "s" if v > 1 else "", "   <- la lame : un seul maillage soudé" if k == "Teinte_Lame" and not o and v == 1 else ("   ERREUR" if o else "")))
    vues = [(1, 0, 0), (1, .25, 0), (1, 0, .3), (-1, -.3, -.3)]
    a = fentes(objs, B.GROUPES["Lame"], ((-2.32, -0.84), (-0.24, 0.18)), vues, 0.003, 0.0015)
    b = fentes(objs, B.PIECES, ((-2.32, 0.46), (-0.26, 0.28)), vues[:2], 0.004, taille=8)
    L += ["   Fentes (taches de fond minuscules dans la silhouette) : lame, pièces décalées exprès de 0,0015 : %d sur %d rayons ; couteau entier : %d sur %d.%s" % (a[0], a[1], b[0], b[1], (" Où : %s" % (a[2] + b[2])[:12]) if a[0] + b[0] else "")]
    L += ["", "4. REPÈRES, FBX réimporté (écart maximal avec blender/Knife.fbx)"] + ["   Marqueur_%-6s %.6f" % (k, v) for k, v in f["ecart_reperes_classic"].items()]
    L += ["   Pointe visible en y = %.4f (Marqueur_Bout : %.4f)" % (m["Teinte_Lame"]["min"][1], f["reperes"]["Marqueur_Bout"][1]), "",
          "5. PIÈCES DU FBX : " + ", ".join(sorted(m)), "   UV : " + ("une seule carte UVMap partout" if all(d["uv"] == ["UVMap"] for d in m.values()) else "ERREUR")]
    with open(os.path.join(B.ICI, "verification.txt"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("\n".join(L), flush=True)
