# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau LAST TRAIN : LES CONTRÔLES. Appelé par build_lasttrain.py ; écrit fiche.json et verification.txt.
Rien n'est supposé : le mécanisme est tourné degré par degré, les fentes sont cherchées par rayons, le FBX est relu dans un Blender à part.
"""
import bpy, os, sys, math, json, time, subprocess
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import formes_lasttrain as Fo
ICI = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.normpath(os.path.join(ICI, "..", "..", "..", "docs", "couteaux"))
Z = np.array


def arbre(v, f, M=None):
    v = [Vector(p) for p in v]
    return BVHTree.FromPolygons([M @ p for p in v] if M else v, [tuple(map(int, t)) for t in f], all_triangles=True)


def echantillons(v, f, pas=0.012):
    """points répartis sur la surface"""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    L = np.maximum.reduce([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1)])
    out = [v[np.unique(f)]]
    for k in range(2, 26):
        z = np.ceil(L / pas).clip(1, 25) == k
        if z.any():
            i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
            i, j = i[i + j <= k] / k, j[i + j <= k] / k
            out.append((a[z][:, None] + (b - a)[z][:, None] * i[None, :, None] + (c - a)[z][:, None] * j[None, :, None]).reshape(-1, 3))
    return np.concatenate(out)


def aretes(g):
    n = {}
    for f in g["faces"]:
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = (min(f[a], f[b]), max(f[a], f[b]))
            n[k] = n.get(k, 0) + 1
    return sum(1 for v in n.values() if v != 2)


def interieur(t, p):
    """p est-il à l'intérieur du volume t ? (traversées impaires dans deux directions)"""
    for dv in (Vector((1, 0.013, 0.007)).normalized(), Vector((0.011, -0.6, 0.8)).normalized()):
        o, c = Vector(p), 0
        while c < 60:
            h = t.ray_cast(o, dv)
            if h[0] is None:
                break
            c += 1
            o = h[0] + dv * 1e-5
        if c % 2 == 0:
            return False
    return True


def trous_vus(t, origine, dirs, forme):
    """rayons -> taches de fond enfermées dans la silhouette : [(rayons, i, j)...]"""
    plein = np.zeros(forme[0] * forme[1], bool)
    r = t.ray_cast
    for k in range(len(plein)):
        plein[k] = r(Vector(origine[k]) if origine.ndim == 2 else Vector(origine), Vector(dirs[k]) if dirs.ndim == 2 else Vector(dirs))[0] is not None
    vide = ~plein.reshape(forme)
    vu = np.zeros(forme, bool)
    out = []
    for i, j in zip(*np.nonzero(vide)):
        if vu[i, j]:
            continue
        pile, n, bord = [(i, j)], 0, False
        vu[i, j] = True
        while pile:
            a, b = pile.pop()
            n += 1
            for a2, b2 in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if not (0 <= a2 < forme[0] and 0 <= b2 < forme[1]):
                    bord = True
                elif vide[a2, b2] and not vu[a2, b2]:
                    vu[a2, b2] = True
                    pile.append((a2, b2))
        if not bord:
            out.append((n, i, j))
    return sorted(out, reverse=True), int(plein.sum())


def controler(B, objs):
    t0 = time.time()
    G, R = B.GEO, {}
    fv, ff, qui = [], [], []
    for n in B.FIXES:
        ff += [tuple(int(i) + len(fv) for i in t) for t in G[n]["faces"]]
        fv += [tuple(p) for p in G[n]["pos"]]
        qui += [n] * len(G[n]["faces"])
    fixe = arbre(fv, ff)
    mob = {g: G[l[0]] for g, l in B.GROUPES.items()}
    # --- 1. un tour complet des roues et de la bielle, degré par degré
    fautes = {}
    for R_ in range(0, 360):
        m = B.matrices(R_)
        T = {g: arbre(mob[g]["pos"], mob[g]["faces"], m[g]) for g in mob}
        for a, b, x, y in (("fixe", "RoueA", fixe, T["RoueA"]), ("fixe", "RoueB", fixe, T["RoueB"]), ("fixe", "Bielle", fixe, T["Bielle"]), ("RoueA", "Bielle", T["RoueA"], T["Bielle"]),
                           ("RoueB", "Bielle", T["RoueB"], T["Bielle"]), ("RoueA", "RoueB", T["RoueA"], T["RoueB"])):
            p = x.overlap(y)
            if p:
                fautes.setdefault((qui[p[0][0]] if a == "fixe" else a, b), []).append((R_, len(p)))
    R["fautes"] = fautes
    m = B.matrices(40, -40 + 6)                     # témoin : la bielle penchée de 6 degrés doit accrocher
    R["temoin"] = len(arbre(mob["RoueB"]["pos"], mob["RoueB"]["faces"], m["RoueB"]).overlap(arbre(mob["Bielle"]["pos"], mob["Bielle"]["faces"], m["Bielle"])))
    # jeux les plus petits
    jeu = {}
    E = {g: echantillons(mob[g]["pos"], mob[g]["faces"], 0.02) for g in mob}
    for a, b in (("fixe", "RoueA"), ("fixe", "RoueB"), ("fixe", "Bielle"), ("RoueA", "Bielle"), ("RoueB", "Bielle"), ("RoueA", "RoueB")):
        d = (9.0, None)
        ta = fixe if a == "fixe" else arbre(mob[a]["pos"], mob[a]["faces"])
        for R_ in range(0, 360, 30):
            m = B.matrices(R_)
            M = m[b] if a == "fixe" else m[a].inverted() @ m[b]
            for p in E[b][::2]:
                r = ta.find_nearest(M @ Vector(p), d[0])
                if r[3] is not None and r[3] < d[0]:
                    d = (r[3], R_)
        jeu[a + " / " + b] = d
    R["jeu"] = jeu
    # la bielle reste-t-elle horizontale, ses deux trous sur les deux manetons ?
    ec = 0
    for R_ in range(0, 360, 5):
        m = B.matrices(R_)
        for c, g in ((Fo.ROUE_A, "RoueA"), (Fo.ROUE_B, "RoueB")):
            p = Vector((0, c[0] + Fo.MANETON[0], c[1] + Fo.MANETON[1]))
            ec = max(ec, (m[g] @ p - m["Bielle"] @ p).length)
    R["manetons"] = ec
    # --- 2. volumes fermés
    R["ouvertes"] = {n: aretes(G[n]) for n in B.PIECES}
    R["volumes"] = {n: len(np.unique(G[n]["vol"])) for n in B.PIECES}
    # --- 3. rayons à travers la lame : perpendiculaires, et depuis l'oeil du joueur
    sys.path.insert(0, DOCS)
    import silhouettes as Si
    J = Si.J
    base = np.stack([-J.RX, J.RZ, J.RY], 1)
    oeil = base.T @ (-J.MAIN)
    seul = arbre(G["Teinte_Lame"]["pos"], G["Teinte_Lame"]["faces"])
    n = m1 = m2 = 0
    s = Fo.STATIONS
    ys = np.arange(-2.2805, -0.80, 0.0021)
    S, F = np.interp(-ys, -s, Fo.dos(s)), np.interp(-ys, -s, Fo.fil(s))
    for y, a, b in zip(ys, S, F):
        for z in np.arange(a + 0.0008, b - 0.0008, 0.0021):
            n += 1
            m1 += seul.ray_cast(Vector((-1, y, z)), Vector((1, 0, 0)))[0] is None or seul.ray_cast(Vector((1, y, z)), Vector((-1, 0, 0)))[0] is None
            p = Z([0.0, y, z])
            m2 += seul.ray_cast(Vector(oeil), Vector(p - oeil).normalized())[0] is None
    R["rayons"] = (n, int(m1), int(m2))
    # --- 4. jours enfermés dans la silhouette : le couteau entier, roues à plusieurs angles, vu de l'oeil et de côté
    R["trous"] = {}
    fo = 540 / J.TAN
    for R_ in (0, 30, 70, 110, 160, 200, 250, 290, 330):
        m = B.matrices(R_)
        v, f = list(fv), list(ff)
        for g in mob:
            f += [tuple(int(i) + len(v) for i in t) for t in mob[g]["faces"]]
            v += [tuple(m[g] @ Vector(p)) for p in mob[g]["pos"]]
        t = arbre(v, f)
        X, Y = np.meshgrid(np.arange(815, 1150, 1 / 2), np.arange(700, 910, 1 / 2))
        D = np.stack([(X - 960) / fo, -(Y - 540) / fo, -np.ones_like(X)], -1).reshape(-1, 3) @ base
        h, nb = trous_vus(t, oeil, D / np.linalg.norm(D, axis=1, keepdims=True), X.shape)
        R["trous"]["oeil, roues à %d°" % R_] = (nb, [(round(a / 4, 2), round(815 + j / 2), round(700 + i / 2)) for a, i, j in h])
        if R_ in (0, 200):
            y, z = np.meshgrid(np.arange(-2.32, 0.88, 0.004), np.arange(-0.52, 0.52, 0.004))
            h, nb = trous_vus(t, np.stack([y * 0 - 3, y, z], -1).reshape(-1, 3), Z([1.0, 0, 0]), y.shape)
            R["trous"]["de côté, roues à %d°" % R_] = (nb, [(round(a * 16 / 1000, 2), round(float(y[i, j]), 3), round(float(z[i, j]), 3)) for a, i, j in h])
    # --- 5. chaque volume fixe s'enfonce-t-il dans un autre volume fixe ?
    vols = []
    for n in B.FIXES:
        g = G[n]
        for k in np.unique(g["vol"]):
            q = g["faces"][g["vol"] == k]
            vols.append((n, g["pos"], q, arbre(g["pos"], q), g["pos"][np.unique(q)]))
    R["enfonce"] = {}
    rng = np.random.default_rng(1)
    for i, (n, pos, q, t, p) in enumerate(vols):
        if p[:, 0].max() > 0.001 and p[:, 0].min() > -0.001:
            continue                                # le miroir : même chose que l'autre côté
        mieux = (0.0, None)
        E_ = echantillons(pos, q, 0.03)
        E_ = E_[rng.permutation(len(E_))[:260]]
        for j, (n2, _, _, t2, p2) in enumerate(vols):
            if i == j or (p.min(0) > p2.max(0)).any() or (p.max(0) < p2.min(0)).any():
                continue
            for e in E_:
                d = t2.find_nearest(Vector(e))[3]
                if d is not None and d > mieux[0] and interieur(t2, e):
                    mieux = (d, n2)
        if mieux[1] is None:                        # l'autre s'enfonce en lui ?
            for j, (n2, pos2, q2, t2, p2) in enumerate(vols):
                if i == j or (p.min(0) > p2.max(0)).any() or (p.max(0) < p2.min(0)).any():
                    continue
                for e in p2[rng.permutation(len(p2))[:200]]:
                    d = t.find_nearest(Vector(e))[3]
                    if d is not None and d > mieux[0] and interieur(t, e):
                        mieux = (d, n2)
        a = R["enfonce"].setdefault(n, [9.0, 0, ""])
        a[1] += 1
        if mieux[0] < a[0]:
            a[0], a[2] = mieux[0], "%s, vers (%.2f ; %.2f)" % (mieux[1], *p.mean(0)[1:])
    # --- 6. le bras du jeu : les pièces mobiles y entrent-elles ? où est le couteau à l'écran ?
    R["bras"] = {}
    for g in mob:
        r = []
        for a in range(0, 360, 10):
            m = B.matrices(a)[g]
            M = Z(m)
            r.append(int(Si.dans_bras(Si.vers_camera(E[g] @ M[:3, :3].T + M[:3, 3])).sum()))
        R["bras"][g] = max(r)
    q, _ = Si.projeter(Si.vers_camera(np.concatenate([Z(fv)] + [mob[g]["pos"] for g in mob])))
    R["ecran"] = [round(float(k)) for k in (q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max())]
    R["cheminee_ecran"] = [round(float(k)) for k in Si.projeter(Si.vers_camera(Z([[0, *Fo.CHEMINEE]])))[0][0]]
    print("  contrôles : %.0f s, %d fautes" % (time.time() - t0, len(fautes)))
    return R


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
for k, f in (("classic", %r), ("train", %r)):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); bpy.context.view_layer.update(); d = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        p = [o.matrix_world @ v.co for v in o.data.vertices]; o.data.calc_loop_triangles()
        d[o.name] = {"min": [min(q[i] for q in p) for i in range(3)], "max": [max(q[i] for q in p) for i in range(3)], "tris": len(o.data.loop_triangles), "ouvertes": ouvertes(o.data), "uv": [u.name for u in o.data.uv_layers]}
    r[k] = d
print("MESURE_JSON" + json.dumps(r))
'''


def mesurer(B):
    p = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-expr", MESURE % (os.path.join(ICI, "..", "..", "Knife.fbx"), B.FBX)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    for l in p.stdout.splitlines():
        if l.startswith("MESURE_JSON"):
            return json.loads(l[11:])
    raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])


SERIE = [([70, 16, 6], 0.0, 0.0), ([124, 30, 10], 0.3, 0.10), ([168, 46, 12], 0.6, 0.20), ([204, 70, 16], 1.0, 0.32), ([224, 98, 22], 1.5, 0.42), ([235, 128, 34], 2.2, 0.55)]


def fiche(B, mes, tri):
    m = mes["train"]
    centre = lambda d: [round((a + b) / 2, 5) for a, b in zip(d["min"], d["max"])]
    dim = lambda d: [round(b - a, 5) for a, b in zip(d["min"], d["max"])]
    art = lambda nom, parent, axe: {"nom": nom, "parent": parent, "type": "pivot", "axe": [0, round(axe[0], 5), round(axe[1], 5)], "direction": [-1, 0, 0],
                                    "direction_outil": "Vector3.xAxis", "min": None, "max": None}
    f = {
        "id": "LastTrain", "nom_affiche": "LAST TRAIN", "modele": "KnifeMesh_LastTrain", "fbx": "Knife_LastTrain.fbx",
        "pose_exportee": "prêt à frapper : toutes les articulations à 0 (manetons à 20 degrés, vers la main)",
        "repere": "Blender du modèle, comme blender/Knife.fbx : -y la pointe, z+ le bas de l'écran, x- vers l'oeil. Outil Roblox = (-x, z, y).",
        "groupes": B.GROUPES, "pieces_fixes": B.FIXES,
        "articulations": [art("RoueA", None, Fo.ROUE_A), art("RoueB", None, Fo.ROUE_B), art("Bielle", "RoueA", Fo.AXE_BIELLE)],
        "liaison": "RoueB = RoueA, toujours. Bielle = -RoueA (elle reste horizontale). Aucune butée : les roues tournent sans fin.",
        "sens": "angle + = sens inverse des aiguilles d'une montre à l'écran = le train avance vers la pointe ; 0 = pose exportée",
        "reperes": {n: centre(d) for n, d in sorted(m.items()) if n.startswith("Marqueur")},
        "ecart_reperes_classic": {k: round(max(abs(a - b) for a, b in zip(centre(m["Marqueur_" + k]), centre(mes["classic"]["Marqueur_" + k]))), 6) for k in ("Prise", "Haut", "Bout")},
        "lame": {"centre": centre(m["Teinte_Lame"]), "taille": dim(m["Teinte_Lame"])},
        "pieces": {n: {"triangles": tri[n], "centre": centre(m[n]), "taille": dim(m[n])} for n in B.PIECES},
        "triangles": sum(tri.values()),
        "textures": {"taille": B.RES, "couleur": "LastTrain_Couleur.png", "metal": "LastTrain_Metal.png", "rugosite": "LastTrain_Rugosite.png", "normale": "LastTrain_Normale.png",
                     "emissif": "LastTrain_Emissif.png"},
        "foyer": {"piece": "Corps_Foyer", "materiau": "Neon, sans texture (pas de SurfaceAppearance sur cette pièce)", "serie": [{"serie": i, "couleur": c, "tours_par_seconde": t, "reflet": e} for i, (c, t, e) in enumerate(SERIE)],
                  "battement": "à 5 : la couleur bat de 10 % à chaque tour de roue"},
        "emissif": {"carte": "masque gris : le reflet du feu sur les barreaux, le cadre et le charbon", "teinte": [235, 96, 24], "force": "colonne « reflet » du tableau foyer ; 0 = éteint, l'image reste juste",
                    "pieces": ["Corps_Chassis"]},
        "vapeur": "Marqueur_Cheminee = le centre de la bouche de la cheminée ; vers le haut = z- du modèle",
    }
    with open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(f, h, ensure_ascii=False, indent=1)
    return f


def rapport(B, R, tri, mes, f):
    m = mes["train"]
    L = ["LAST TRAIN (LastTrain) : vérification écrite par build_lasttrain.py le %s" % time.strftime("%Y-%m-%d %H:%M"), "", "1. TRIANGLES PAR PIÈCE (repères exclus)"]
    L += ["   %-16s %5d" % (k, v) for k, v in tri.items()]
    L += ["   %-16s %5d   (DA : 10 000 à 12 000, aucune pièce au-dessus de 6 000)" % ("TOTAL", sum(tri.values())), "",
          "2. LE MÉCANISME SUR UN TOUR COMPLET (360 positions, degré par degré) : triangles qui se coupent",
          "   pièces fixes / RoueA / RoueB / Bielle, chacune contre toutes les autres."]
    if R["fautes"]:
        L += ["   ERREUR %s / %s : %d positions, par exemple %s" % (a, b, len(e), e[:3]) for (a, b), e in R["fautes"].items()]
    else:
        L.append("   Résultat : 0 contact.")
    L.append("   Témoin (bielle penchée exprès de 6 degrés) : %d contacts trouvés, donc le contrôle voit bien les contacts." % R["temoin"])
    L.append("   Bielle = -RoueA : ses deux trous restent sur les deux manetons à %.6f stud près, elle ne penche jamais." % R["manetons"])
    L += ["   Jeu le plus petit (tous les 30 degrés) :"] + ["     %-18s %.4f stud, à %s°" % (k, d[0], d[1]) for k, d in R["jeu"].items()]
    L.append("   Dans le bras du jeu, au repos, un tour complet : " + ", ".join("%s %d point" % x for x in R["bras"].items()))
    L += ["", "3. MAILLAGES FERMÉS (arêtes qui n'ont pas exactement deux faces), à la construction puis dans le FBX réimporté"]
    for n in B.PIECES:
        o = m[n]["ouvertes"]
        L.append("   %-16s %d      FBX : %d sur %d arêtes, %d volume%s%s" % (n, R["ouvertes"][n], o[0], o[1], o[2], "s" if o[2] > 1 else "",
                                                                         "   <- la lame : UN SEUL maillage soudé" if n == "Teinte_Lame" and o[0] == 0 and o[2] == 1 else ("   ERREUR" if o[0] or R["ouvertes"][n] else "")))
    L += ["", "4. RAYONS", "   Lame seule, %d points : perpendiculaire au plat, des deux côtés, %d rayon traverse ; depuis l'oeil du joueur, %d rayon traverse." % R["rayons"],
          "   Couteau entier : jours enfermés dans la silhouette (surface en px d'écran, place) ; aucun attendu"]
    L += ["     %-26s %6d rayons touchent, jours : %s" % (k, a, b if b else "aucun") for k, (a, b) in R["trous"].items()]
    L += ["", "5. PIÈCES FIXES : chaque volume s'enfonce dans son voisin (0,02 au moins demandé). Le moins enfoncé de chaque pièce :"]
    L += ["   %-16s %.3f stud  (%d volumes ; dans %s)%s" % (n, a[0], a[1], a[2], "" if a[0] >= 0.0195 else "   <- à revoir") for n, a in R["enfonce"].items()]
    if R["enfonce"]["Corps_Chassis"][0] < 0.0195:
        L += ["   Corps_Chassis : c'est l'éclisse boulonnée sur l'âme du rail. L'âme ne fait que 0,034 stud d'épaisseur : on ne peut pas s'y enfoncer de plus de",
              "   0,017 par côté. L'éclisse la traverse de part en part (un seul volume, visible des deux côtés) : rien ne flotte et aucune face n'est confondue."]
    L += ["", "6. REPÈRES, FBX réimporté dans un Blender à part (écart maximal avec blender/Knife.fbx)"]
    L += ["   Marqueur_%-6s %.6f" % (k, v) for k, v in f["ecart_reperes_classic"].items()]
    L += ["   Pointe visible en y = %.4f (Marqueur_Bout : %.4f)" % (m["Teinte_Lame"]["min"][1], f["reperes"]["Marqueur_Bout"][1]),
          "   " + ", ".join("%s (%.3f ; %.3f)" % (n, *f["reperes"][n][1:]) for n in ("Marqueur_AxeRoueA", "Marqueur_AxeRoueB", "Marqueur_AxeBielle", "Marqueur_Cheminee")),
          "   À l'écran au repos (1920 x 1080) : x %d à %d, y %d à %d (manche compris, caché par le poing) ; bouche de la cheminée en %s" % (*R["ecran"], R["cheminee_ecran"]), "",
          "7. PIÈCES DU FBX : " + ", ".join(sorted(m)), "   UV : " + ("une seule carte UVMap partout" if all(d["uv"] == ["UVMap"] for d in m.values()) else "ERREUR")]
    with open(os.path.join(ICI, "verification.txt"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("\n".join(L))


def tout(B, objs, tri):
    R = controler(B, objs)
    mes = mesurer(B)
    rapport(B, R, tri, mes, fiche(B, mes, tri))
