# -*- coding: utf-8 -*-
"""
ANDROMEDA : LES CONTRÔLES ET LA FICHE (appelé par build_andromeda.py, étape « modele »). Écrit fiche.json et verification.txt. Rien n'est supposé :
arêtes ouvertes, rayons au travers de la lame, jours dans la vue du jeu, enfoncement des pièces, tour de l'anneau, bras, repères, FBX réimporté.
"""
import bpy, os, sys, math, json, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
Z = np.array


def arbre(v, f):
    return BVHTree.FromPolygons([Vector(p) for p in v], [tuple(map(int, t)) for t in f], all_triangles=True)


def echantillons(v, f, pas=0.014):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    L = np.maximum.reduce([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1)])
    out = [v]
    for k in range(2, 12):
        z = np.ceil(L / pas).clip(1, 11) == k
        if z.any():
            i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
            i, j = i[i + j <= k] / k, j[i + j <= k] / k
            out.append((a[z][:, None] + (b - a)[z][:, None] * i[None, :, None] + (c - a)[z][:, None] * j[None, :, None]).reshape(-1, 3))
    return np.concatenate(out)


def aretes(faces):
    e = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
    _, n = np.unique(e, axis=0, return_counts=True)
    return int((n == 1).sum()), int((n > 2).sum())


def interieur(t, p):
    r = []
    for d in (Vector((1, 0.013, 0.007)).normalized(), Vector((0.011, -0.6, 0.8)).normalized(), Vector((-0.3, 0.7, 0.2)).normalized()):
        o, c = Vector(p), 0
        while c < 80:
            h = t.ray_cast(o, d)
            if h[0] is None:
                break
            c += 1
            o = h[0] + d * 1e-5
        r.append(c % 2)
    return sum(r) >= 2


def tourner(p, c, axe, deg):
    a = math.radians(deg)
    q = p - c
    return c + q * math.cos(a) + np.cross(axe, q) * math.sin(a) + np.outer(q @ axe, axe) * (1 - math.cos(a))


def chemins():
    """où passent les bras et les grandes étoiles (repère du modèle, sur la face côté oeil) : pour les effets de la série de kills"""
    import numpy as np
    import formes_andromeda as Fo, ciel_andromeda as Ci
    M = lambda P, w: [[round(float(c), 4) for c in p] for p in Fo.vers_modele(np.column_stack([P, np.full(len(P), w)]))]
    R = lambda P, n: P[np.linspace(0, len(P) - 1, n).round().astype(int)]
    return {"bras_pointe": M(R(Ci.BRAS[0]["P"], 16), Fo.X_LAME), "bras_garde": M(R(Ci.BRAS[1]["P"], 9), Fo.X_LAME), "bras_anneau": M(R(Ci.BRAS[4]["P"], 14), Fo.X_ANNEAU),
            "etoiles_anneau": M(np.array([g[:2] for g in Ci.GRANDES_A]), Fo.X_ANNEAU), "etoiles_lame": M(np.array([Ci._place(a, b) for a, b, _ in Ci.GRANDES]), Fo.X_LAME),
            "note_chemins": "suites de points du noyau vers le bout (bras_pointe : jusqu'à la pointe ; bras_garde : jusqu'à la garde ; bras_anneau : le tour de l'anneau), repère du modèle"}


def tout(B, O, tri):
    t0 = time.time()
    Fo, ICI = B.Fo, B.ICI
    import banc_tenue as Ba
    Si, J = Ba.Si, Ba.J
    G = {n: B.poser_dans_le_modele(B.GEO[n]) for n in B.PIECES}
    geo = {n: (G[n]["pos"], G[n]["faces"]) for n in B.PIECES}
    R = {"ouvertes": {n: aretes(f) for n, (v, f) in geo.items()}}
    arb = {n: arbre(*g) for n, g in geo.items()}
    ech = {n: echantillons(*g) for n, g in geo.items()}
    # 1. rayons perpendiculaires au plat, sur toute la lame ; puis depuis l'oeil
    W = -B.AXE_W
    oeil = -J.MAIN @ np.stack([-J.RX, J.RZ, J.RY], 1)
    s = np.linspace(0.002, 0.985, 230)
    q, _ = Fo.lame_rangs(s)
    n = m1 = m2 = 0
    for i in range(len(s)):
        for k in np.arange(q[i, 0] + 0.003, q[i, -1] - 0.003, 0.010):
            p = B.MODELE((0, *Fo.lame_point(Z([s[i]]), Z([k]))[0]))
            n += 1
            m1 += arb["Teinte_Lame"].ray_cast(Vector(p - W), Vector(W))[0] is None
            m2 += arb["Teinte_Lame"].ray_cast(Vector(oeil), Vector(p - oeil).normalized())[0] is None
    R["rayons"] = (n, m1, m2)
    # 2. jours fermés dans la vue du jeu (1 rayon par pixel)
    v, f = [], []
    for a, b in geo.values():
        f += [tuple(map(int, t + len(v))) for t in b]
        v += [Vector(p) for p in a]
    tous = BVHTree.FromPolygons(v, f, all_triangles=True)
    base = np.stack([-J.RX, J.RZ, J.RY], 1)
    e, _ = Si.projeter(Si.vers_camera(Z([p[:] for p in v])))
    X, Y = np.meshgrid(np.arange(e[:, 0].min() - 2, e[:, 0].max() + 2, 1.0), np.arange(e[:, 1].min() - 2, e[:, 1].max() + 2, 1.0))
    fo = 540 / J.TAN
    D = np.stack([(X - 960) / fo, -(Y - 540) / fo, -np.ones_like(X)], -1) @ base
    vide = Z([[tous.ray_cast(Vector(oeil), Vector(D[i, j]).normalized())[0] is None for j in range(X.shape[1])] for i in range(X.shape[0])])
    vu = np.zeros(vide.shape, bool)
    jours = []
    for i, j in zip(*np.nonzero(vide)):
        if vu[i, j]:
            continue
        pile, t, bord = [(i, j)], 0, False
        vu[i, j] = True
        while pile:
            a, b = pile.pop()
            t += 1
            for a2, b2 in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if not (0 <= a2 < vide.shape[0] and 0 <= b2 < vide.shape[1]):
                    bord = True
                elif vide[a2, b2] and not vu[a2, b2]:
                    vu[a2, b2] = True
                    pile.append((a2, b2))
        if not bord:
            jours.append((t, round(float(X[i, j])), round(float(Y[i, j]))))
    R["jours"] = sorted(jours, reverse=True)
    R["ecran"] = [round(float(k)) for k in (e[:, 0].min(), e[:, 0].max(), e[:, 1].min(), e[:, 1].max())]
    # 3. enfoncement
    R["enfonce"] = {}
    rng = np.random.default_rng(1)
    for a, b in (("Teinte_Lame", "Corps_Manche"), ("Corps_Anneau", "Corps_Manche"), ("Corps_Vis", "Corps_Manche")):
        E = ech[a][rng.permutation(len(ech[a]))[:2500]]
        z = [arb[b].find_nearest(Vector(p))[3] for p in E if interieur(arb[b], p)]
        R["enfonce"][a + " dans " + b] = (len(z), max(z) if z else 0.0)
    # 5. au repos : ce qui est dans le bras
    def bras(p, marge=0.0):
        c = (Si.vers_camera(p) - J.GRIP) @ Ba.BRAS.T
        return np.all((c > Ba.LO - marge) & (c < Ba.HI + marge), -1)
    R["bras"] = {n_: float(bras(ech[n_]).mean()) for n_ in B.PIECES}
    # 6. le tour autour de l'anneau : de combien la main doit s'écarter pour que rien ne traverse le bras
    E = np.concatenate([ech[n_][::24] for n_ in B.PIECES])
    dehors = Ba.BRAS @ base                                                        # droite, haut, coude du bras, dans le modèle
    R["tour"] = []
    for nom, d in (("vers l'oeil (normale du plat)", B.AXE_W), ("vers l'oeil (x- du modèle)", Z([-1.0, 0, 0])), ("hors du poing, par la gauche du bras", -dehors[0]), ("devant le bout du poing", -dehors[2])):
        for g in np.arange(0, 1.61, 0.1):
            r = [bras(tourner(E, Fo.CENTRE, B.AXE_W, a) + d * g).mean() for a in range(0, 360, 8)]
            if max(r) == 0 or g >= 1.59:
                R["tour"].append((nom, [round(float(k), 4) for k in d], round(float(g), 2), float(max(r))))
                break
    print("  contrôles : %.0f s" % (time.time() - t0))
    # 7. le FBX réimporté
    avant = {k: v for k, v in B.REPERES.items()}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    def mesurer(f):
        a = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=f)
        bpy.context.view_layer.update()
        d = {}
        for o in [o for o in bpy.data.objects if o not in a and o.type == "MESH"]:
            p = Z([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
            o.data.calc_loop_triangles()
            d[o.name.split(".")[0]] = {"min": p.min(0), "max": p.max(0), "tris": len(o.data.loop_triangles), "uv": [u.name for u in o.data.uv_layers],
                                       "ouvertes": aretes(Z([t.vertices[:] for t in o.data.loop_triangles]))[0]}
        return d
    m, cl = mesurer(B.FBX), mesurer(os.path.join(ICI, "..", "..", "..", "Knife.fbx"))
    centre = lambda d: [round(float(k), 5) for k in (d["min"] + d["max"]) / 2]
    outil = lambda d: [round(float(k), 5) for k in (-d[0], d[2], d[1])]
    r5 = lambda d: [round(float(k), 5) for k in d]
    art = lambda nom, par, typ, axe, d, **k: {"nom": nom, "parent": par, "type": typ, "axe": r5(axe), "direction": r5(d), "direction_outil": outil(d), **k}
    fiche = {
        "id": "Andromeda", "id_jeu": "K_Andromeda", "nom_affiche": "ANDROMEDA", "modele": "KnifeMesh_Andromeda", "fbx": "Knife_Andromeda.fbx",
        "pose_exportee": "au repos : toutes les articulations à 0",
        "repere": "Blender du modèle, comme blender/Knife.fbx : -y la pointe du Classic, z+ le bas de l'écran, x- vers l'oeil. Outil Roblox = (-x, z, y) ; direction_outil est déjà convertie.",
        "tenue": "prise inversée, dans la géométrie : l'anneau à gauche du poing, la lame à droite. Le plan du couteau est tourné de %.0f degrés ; il n'est PAS dans le plan x = 0." % Fo.TILT,
        "groupes": B.GROUPES,
        "articulations": [
            art("Avance", None, "glisse", Fo.CENTRE, B.AXE_W, pieces=[], libre=True, note="sans pièce : tout le couteau vient vers l'oeil (studs), pour passer devant le bras pendant un tour ; 0 = repos"),
            art("Bascule", "Avance", "pivot", Fo.CENTRE, Fo.BASE[0], marqueur="AxeAnneau", pieces=[], libre=True, note="sans pièce : le plat se couche autour de la ligne du manche ; 0 = repos"),
            art("Roulis", "Bascule", "pivot", Fo.CENTRE, Fo.BASE[1], marqueur="AxeAnneau", pieces=[], libre=True, note="sans pièce : le couteau pivote autour de la verticale de l'anneau ; 0 = repos"),
            art("Anneau", "Roulis", "pivot", Fo.CENTRE, B.AXE_W, marqueur="AxeAnneau", pieces=B.PIECES, libre=True, note="tout le couteau autour du doigt : l'axe passe au centre du trou de l'anneau")],
        "sens": "angle + = sens inverse des aiguilles d'une montre vu de l'oeil ; toutes les articulations sont libres (aucune butée), 0 = repos. mêmes noms, mêmes parents et mêmes sens que la v2 ; seul le centre de l'anneau et l'orientation changent. Galaxie, Orbite et Planete n'existent plus",
        "main": {"note": "le tour complet de l'Anneau traverse le bras si la main ne s'écarte pas. Écart mesuré pour zéro point dans le bras sur 360 degrés (c'est l'articulation « Avance »)",
                 "ecarts": [{"sens": a, "direction": b, "direction_outil": outil(b), "distance": c, "part_restante": d} for a, b, c, d in R["tour"]],
                 "bras_droite": r5(dehors[0]), "bras_haut": r5(dehors[1]), "bras_vers_coude": r5(dehors[2]), "bras_centre": r5((J.GRIP - J.MAIN) @ base),
                 "bras_boite": "demi-largeurs 0,48 et 0,465 ; bout du poing à 0,50 devant le centre"},
        "reperes": {n_: centre(d) for n_, d in sorted(m.items()) if n_.startswith("Marqueur")},
        "ecart_reperes_classic": {k: round(float(np.abs((m["Marqueur_" + k]["min"] + m["Marqueur_" + k]["max"] - cl["Marqueur_" + k]["min"] - cl["Marqueur_" + k]["max"]) / 2).max()), 6) for k in ("Prise", "Haut", "Bout")},
        "base": {"u": r5(Fo.BASE[0]), "v": r5(Fo.BASE[1]), "w": r5(Fo.BASE[2]), "note": "u : anneau vers lame ; v : vers la pointe ; w : normale du plat, vers l'oeil"},
        "anneau": {"centre": r5(Fo.CENTRE), "rayon_exterieur": round(Fo.R_EXT, 4), "rayon_interieur": round(Fo.R_TROU, 4), "demi_epaisseur": Fo.X_ANNEAU},
        "galaxie": {"noyau": r5(B.MODELE((0, *Fo.NOYAU))), "noyau_uv": r5(Fo.NOYAU), "note": "où est peint le noyau sur la lame (les effets de la série de kills partent de là) ; sur la face, x = -%.3f dans le repère de dessin" % Fo.X_LAME, **chemins()},
        "talon": r5(B.REPERES["Talon"]),
        "echelle": {"studs_pour_1000_px_de_la_reference": Fo.ECHELLE, "longueur_ergot_pointe": round(float(np.linalg.norm(B.POINTE - Fo.ANNEAU[np.argmin(Fo.ANNEAU[:, 0])])), 4)},
        "pointe_visible": r5(B.REPERES["Pointe"]),
        "pieces": {n_: {"triangles": tri[n_], "centre": centre(m[n_]), "taille": r5(m[n_]["max"] - m[n_]["min"])} for n_ in B.PIECES},
        "triangles": sum(tri.values()),
        "lueurs": {"note": "Andromeda_Emissif(_Gris).png : masque x carte de couleur x EmissiveStrength, pièce par pièce", "Teinte_Lame": "noyau, bras, étoiles (kills 1 à 3, puis 5)",
                   "Corps_Anneau": "étoiles et fin du bras (kill 4)", "Corps_Manche": "aucune (les étoiles de la platine sont peintes, éteintes)", "Corps_Vis": "aucune"},
        "textures": {"taille": B.RES, **{k.lower(): "Andromeda_%s.png" % k for k in ("Couleur", "Metal", "Rugosite", "Normale", "Emissif", "Emissif_Gris")}},
    }
    with open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(fiche, h, ensure_ascii=False, indent=1)
    L = ["ANDROMEDA (couteau) : contrôles écrits par build_andromeda.py le %s" % time.strftime("%Y-%m-%d %H:%M"), "", "1. TRIANGLES (6 000 à 12 000 ; aucune pièce au-dessus de 6 000)"]
    L += ["   %-20s %5d" % k for k in tri.items()] + ["   %-20s %5d" % ("TOTAL", sum(tri.values())), "", "2. ARÊTES OUVERTES / à plus de deux faces, à la construction ; puis ouvertes dans le FBX réimporté"]
    L += ["   %-20s %d / %d    FBX %d" % (k, a, b, m[k]["ouvertes"]) for k, (a, b) in R["ouvertes"].items()]
    L += ["", "3. RAYONS SUR LA LAME : %d points ; perpendiculaire au plat, %d traverse ; depuis l'oeil du joueur, %d traverse" % R["rayons"],
          "   Jours fermés dans la vue du jeu, couteau seul (surface px, place) : %s   (attendu : le trou de l'anneau)" % R["jours"][:8],
          "", "4. PIÈCES QUI SE TOUCHENT : enfoncement (0,02 au moins)"]
    L += ["   %-44s %.3f  (%d points)" % (k, z, n_) for k, (n_, z) in R["enfonce"].items()]
    L += ["", "5. COURSE : aucune pièce ne bouge par rapport aux autres ; « Anneau » emporte tout le couteau (tour complet contre le bras : point 7)"]
    L += ["", "6. LE BRAS AU REPOS (part de chaque pièce dans la boîte du bras ; le manche traverse le poing, c'est la prise)"]
    L += ["   %-20s %5.1f %%" % (k, 100 * v) for k, v in R["bras"].items()]
    L += ["   À l'écran (1920 x 1080) : x %d à %d, y %d à %d" % tuple(R["ecran"]), "", "7. LE TOUR DE L'ANNEAU : écart de la main pour que rien ne touche le bras sur 360 degrés"]
    L += ["   %-40s %.2f stud   (reste %.1f %%)" % (a, c, 100 * d) for a, b, c, d in R["tour"]]
    L += ["", "8. REPÈRES, FBX réimporté, écart avec blender/Knife.fbx : " + str(fiche["ecart_reperes_classic"]), "   UV : " + ("une carte UVMap partout" if all(d["uv"] == ["UVMap"] for d in m.values()) else "ERREUR")]
    with open(os.path.join(ICI, "verification.txt"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("\n".join(L))
