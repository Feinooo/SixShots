# -*- coding: utf-8 -*-
"""
Suite de build_pirate.py (exécutée dans SON espace de noms) : figer, repères, fiche.json, contrôles, atlas, cuisson, rendus, export.
Aucune forme n'est décidée ici.
"""
# =================================================================== FIGER + REPÈRES
FINAUX, DETAIL = figer()
DENSES = {}
_o = FINAUX.pop("DENSE", None)
if _o is not None:
    COLL.objects.unlink(_o)                         # version dense : gardée à part pour la cuisson de la normale
    DENSES["Corps_Carcasse"] = _o
DETAIL = {k: v for k, v in DETAIL.items() if not k[0].startswith("DENSE")}
print("géométrie figée (%.1f s)" % (time.time() - T0))
REPERES = {
    "Prise": PRISE, "Haut": Vector((0.0, 0.028, 0.106)), "Bout": BOUT, "Centre": V3(0.0, (CY0 + CY1) / 2, ZC),
    "Visee": V3(0.0, 28.5, VISEE_Z), "AxeChien": AXE_CHIEN, "AxeDetente": AXE_DETENTE, "AxeGrue": AXE_GRUE}
for cote, L_ in COTES:
    REPERES["AxeSabord_" + L_] = flanc(Y_PORTS[2], 0.0, 0.0, N_AXE, cote) / 1000
for nom, p in REPERES.items():
    B["marqueur"](nom, tuple(p))
objs = B["objets"]()


# =================================================================== FICHE (écrite tôt : tout le reste la RELIT)
def fiche():
    r5 = lambda v: [round(float(c), 6) for c in v]
    return {
        "id": ID, "nom": "CURSED TREASURE", "modele": "SheriffMesh_Pirate", "rarete": "LEGENDARY",
        "corps": list(FONTE), "crosse": list(BOIS), "detail": list(OR), "accent": list(MAUDIT),
        "reperes": {b[len("Marqueur_"):]: r5(B["pos"](o)) for b, o in sorted(objs.items()) if b.startswith("Marqueur_")},
        "convention_pivots": "repère Blender en mètres, règle de la main droite ; 0 deg = pose modélisée ; pos = point + R(axe, angle) * (pos0 - point). "
                             "SABORDS : 0 = fermé (pose modélisée), 75 = ouvert ; positif = s'ouvre, sur les deux flancs. Les 5 charnières d'un flanc sont sur la même "
                             "droite, qui passe par Marqueur_AxeSabord_G / _D : un seul point et un seul axe par flanc suffisent.",
        "pivots": [{"pieces": p["pieces"], "point": r5(p["point"]), "axe": r5(p["axe"]), "min_deg": round(p["min_deg"], 2), "max_deg": round(p["max_deg"], 2),
                    "pose_deg": round(p["pose_deg"], 2), "role": p["role"], "repere": p["repere"]} for p in PIVOTS],
        "ordre": {"Sabord": "1 = le plus près du barillet, 5 = près de la proue", "Lueur_Vitrail": "1 = à gauche du joueur (première allumée), 5 = à droite",
                  "Lueur_Gravure": "1 = à la bouche, 4 = près du chien", "Barillet_Doublon": "1 = chambre du haut, puis sens horaire vu de derrière, comme Barillet_Cartouche"},
        "lumieres": {"tresor": {"eteint": list(TRESOR_ETEINT), "allume": list(TRESOR), "plein_feu": list(TRESOR_VIF)},
                     "maudit": {"eteint": list(MAUDIT_ETEINT), "allume": list(MAUDIT), "plein_feu": list(MAUDIT_VIF)},
                     "pieces": {"tresor": ["Barillet_Halo_", "Lueur_Sabord_", "Lueur_Vitrail_"], "maudit": ["Lueur_Gravure_", "Chien_Silex"]}},
        "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png", "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png", "masques": ID + "_Masques.png"}}


F_FICHE = os.path.join(D if ETAPES in ("tout", "figee") and not EN_DIRECT else APERCU_DIR, "fiche.json")
if not EN_DIRECT:
    os.makedirs(os.path.dirname(F_FICHE), exist_ok=True)
    with open(F_FICHE, "w", encoding="utf-8") as f:
        json.dump(fiche(), f, ensure_ascii=False, indent=2)
    with open(F_FICHE, encoding="utf-8") as f:
        FICHE = json.load(f)                        # on travaille avec les valeurs ÉCRITES (arrondies), pas avec les variables
else:
    FICHE = fiche()


def poser_pr(objs, sabords=0.0):
    """ouvre les sabords d'après fiche.json : degrés, ou {n° (1..5) : degrés}. Renvoie une fonction qui remet tout."""
    sauve = {}
    for p in FICHE["pivots"]:
        n = p["pieces"][0]
        a = sabords.get(int(n[-1]), 0.0) if isinstance(sabords, dict) else sabords
        a = max(p["min_deg"], min(p["max_deg"], a))
        c = Vector(p["point"])
        M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, Vector(p["axe"])) @ Matrix.Translation(-c)
        sauve[n] = objs[n].matrix_world.copy()
        objs[n].matrix_world = M @ objs[n].matrix_world

    def remettre():
        for b, m in sauve.items():
            objs[b].matrix_world = m
    return remettre


def selon_serie(serie):
    return {k: (75.0 if k <= serie else 0.0) for k in range(1, 6)}


def neon(m, c, force=1.0, base=0.0):
    b = B["bsdf"](m)
    for l in list(m.node_tree.links):
        if l.to_node == b:
            m.node_tree.links.remove(l)
    b.inputs["Base Color"].default_value = [x * base for x in c[:3]] + [1.0]
    b.inputs["Specular IOR Level"].default_value = 0.5 if base else 0.0
    b.inputs["Roughness"].default_value = 0.25
    b.inputs["Emission Color"].default_value = (*c[:3], 1.0)
    b.inputs["Emission Strength"].default_value = force


def mat_propre(o, cle):
    """un matériau à elle seule pour chaque pièce lumineuse (elles s'allument une par une)."""
    nom = "PR_L_" + B["base"](o.name)
    m = bpy.data.materials.get(nom)
    if m is None or o.data.materials[0] != m:
        m = m or MAT[cle].copy()
        m.name = nom
        o.data.materials[0] = m
    return m


def allumer(serie=0, tirees=(), filet=None):
    """lumières comme le client : doublons (éteints si la balle est partie), fenêtres et sabords (un par kill), filet et silex."""
    mel = lambda a, b, t: [x + (y - x) * t for x, y in zip(a, b)]
    te, ta, tv, me_, ma, mv = (lin(c) for c in (TRESOR_ETEINT, TRESOR, TRESOR_VIF, MAUDIT_ETEINT, MAUDIT, MAUDIT_VIF))
    for i in range(1, 7):
        neon(mat_propre(objs["Barillet_Halo_%d" % i], "Tresor"), te if i in tirees else (tv if serie >= 5 else ta), 0.85, 0.3)
    for k in range(1, 6):
        c = (tv if serie >= 5 else ta) if serie >= k else te
        neon(mat_propre(objs["Lueur_Vitrail_%d" % k], "Tresor"), c, 1.0 if serie >= k else 0.55, 0.3)
        for q in "GD":
            neon(mat_propre(objs["Lueur_Sabord_%s_%d" % (q, k)], "Tresor"), c, 1.0 if serie >= k else 0.55, 0.3)
    f = filet if filet is not None else (0.05 + 0.03 * serie if serie < 5 else 0.75)
    for k in range(1, 5):
        neon(mat_propre(objs["Lueur_Gravure_%d" % k], "Maudit"), mel(me_, ma, f), 0.9, 0.4)
    neon(mat_propre(objs["Chien_Silex"], "Silex"), mel(ma, mv, 0.10 * serie), 0.42 + 0.07 * serie, 0.75)


# =================================================================== CONTRÔLES
CARTOUCHES = tuple("Barillet_Cartouche_%d" % i for i in range(1, 7))
DOUBLONS = tuple("Barillet_%s_%d" % (n, i) for n in ("Doublon", "Halo") for i in range(1, 7))
SABORDS = tuple("%s_%s_%d" % (n, c, i) for n in ("Sabord", "Lueur_Sabord") for c in "GD" for i in range(1, 6))
PREFIXES = ("Corps_", "Barillet", "Grue", "Chien", "Detente", "Lueur_", "Sabord_")
INTERDITS = tuple(B["INTERDITS"]) + ("Epines", "Ampoule", "Grelot", "Etoile", "Lave", "Yeux", "Ame_", "Linceul", "Couronne", "Lotus", "Coeur", "Iris", "Membrane", "Nervure", "Hublot", "Aiguille")
OBLIG = (("Corps_Carcasse", "Corps_Canon", "Corps_Fut", "Corps_Crosse", "Corps_Calotte", "Barillet", "Grue", "Chien", "Chien_Silex", "Detente")
         + CARTOUCHES + DOUBLONS + SABORDS + tuple("Lueur_Vitrail_%d" % i for i in range(1, 6)) + tuple("Lueur_Gravure_%d" % i for i in range(1, 5)))
REPERES_PLUS = ("AxeSabord_G", "AxeSabord_D")
UNIS = lambda b: b.startswith(("Barillet_Halo_", "Lueur_", "Chien_Silex"))


def verifier_pr(objs, uv=False):
    """Contrôle du contrat Pirate."""
    err = []
    pieces = {b: o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")}
    for b in OBLIG:
        if b not in pieces:
            err.append("pièce obligatoire absente : " + b)
    for b in pieces:
        if b not in OBLIG:
            err.append("pièce hors du tableau du contrat : " + b)
        if not b.startswith(PREFIXES):
            err.append("nom de pièce hors contrat : " + b)
        for x in INTERDITS:
            if x in b:
                err.append("sous-chaîne interdite « %s » dans %s" % (x, b))
        if "Chien" in b and not b.startswith("Chien"):
            err.append("« Chien » ailleurs qu'au début du nom : " + b)
        if b.startswith("Corps_") and ("Barillet" in b or "Chien" in b):
            err.append("pièce fixe avec un nom animé : " + b)
    for nom, ref in B["REF"].items():
        o = objs.get("Marqueur_" + nom)
        if not o:
            err.append("repère absent : Marqueur_" + nom)
            continue
        p = B["pos"](o)
        for i, axe in enumerate("XYZ"):
            if abs(p[i] - ref[i]) > B["TOL"][nom][i] + 1e-6:
                err.append("Marqueur_%s : %s = %.4f (référence %.4f ± %.4f)" % (nom, axe, p[i], ref[i], B["TOL"][nom][i]))
    for nom in tuple(B["REPERES_NOUVEAUX"]) + REPERES_PLUS:
        if "Marqueur_" + nom not in objs:
            err.append("repère absent : Marqueur_" + nom)
    g, c = B["pos"](objs["Marqueur_AxeGrue"]), B["pos"](objs["Marqueur_Centre"])
    if not (0.002 <= g.x - c.x <= 0.012 and 0.020 <= c.z - g.z <= 0.034):
        err.append("Marqueur_AxeGrue mal placé (dx %.4f, dz %.4f)" % (g.x - c.x, c.z - g.z))
    # les 5 charnières d'un flanc sur une seule droite
    for q in "GD":
        P = [Vector(p["point"]) for p in FICHE["pivots"] if p["pieces"][0].startswith("Sabord_" + q)]
        A = [Vector(p["axe"]) for p in FICHE["pivots"] if p["pieces"][0].startswith("Sabord_" + q)]
        m = B["pos"](objs["Marqueur_AxeSabord_" + q])
        e = max(((p - m) - A[0] * (p - m).dot(A[0])).length for p in P) * 1000
        if len(P) != 5 or e > 0.02 or any((a - A[0]).length > 1e-5 for a in A):
            err.append("charnières du flanc %s non alignées (%.3f mm)" % (q, e))
    t = B["compter"](objs, afficher=False)
    tot = sum(t.values())
    if not (BUDGET[0] <= tot <= BUDGET[1]):
        err.append("triangles : %d hors budget %d-%d" % (tot, BUDGET[0], BUDGET[1]))
    for b, n in t.items():
        if n > 9500:
            err.append("%s : %d triangles (> 9 500)" % (b, n))
    boite = lambda o: [f((o.matrix_world @ v.co)[i] for v in o.data.vertices) for i in range(3) for f in (min, max)]
    for b, o in pieces.items():
        if any(abs(s - 1.0) > 1e-4 for s in o.scale) or any(abs(r) > 1e-4 for r in o.rotation_euler) or o.location.length > 1e-4:
            err.append("%s : transformation non appliquée" % b)
        if not o.data.materials or any(s.material is None for s in o.material_slots):
            err.append("%s : slot de matériau vide" % b)
        if UNIS(b):
            if len(o.data.materials) != 1:
                err.append("%s : une pièce unie = UN matériau" % b)
        elif uv and o.data.uv_layers and any(not (-1e-6 <= c <= 1 + 1e-6) for d in o.data.uv_layers.active.data for c in d.uv):
            err.append("UV hors de l'atlas : " + b)
        elif uv and not o.data.uv_layers:
            err.append("%s : pas d'UV" % b)
        hors = [v.co for v in o.data.vertices if v.co.z * 1000 > VISEE_Z - 0.05]
        if b == "Corps_Carcasse":
            hors = [p for p in hors if abs(p.y * 1000 - Y_CRAN) > 4.5]
        elif b == "Corps_Canon":
            hors = [p for p in hors if abs(p.y * 1000 - Y_GUIDON) > 6]
        if hors:
            err.append("%s : %d sommets au-dessus de la ligne de mire" % (b, len(hors)))
    if t["Corps_Carcasse"] < 2500:
        err.append("Corps_Carcasse incomplète (%d triangles)" % t["Corps_Carcasse"])
    bas = min(boite(pieces[b])[4] for b in ("Corps_Crosse", "Corps_Calotte"))
    arr = max(boite(pieces[b])[3] for b in ("Corps_Crosse", "Corps_Calotte"))
    if not -0.125 <= bas <= -0.105:
        err.append("bas de la crosse à %.4f (contrat -0.105 à -0.125)" % bas)
    if arr > 0.092:
        err.append("arrière de la crosse à %.4f (contrat 0.06 à 0.09)" % arr)
    print("VERIFICATION : %d erreur(s), %d triangles ; bas de crosse %.4f, arrière %.4f" % (len(err), tot, bas, arr))
    for e in err:
        print("  - " + e)
    return err


def contacts(objs, mobiles, permis=()):
    """paires (mobile, autre) qui se traversent ; permis = couples (préfixe, préfixe) qui se touchent par construction."""
    return {p: v for p, v in paires(objs, mobiles, autres(objs, mobiles)).items()
            if not any((p.split("/")[0].startswith(a) and p.split("/")[1].startswith(b)) or (p.split("/")[0].startswith(b) and p.split("/")[1].startswith(a)) for a, b in permis)}


GENS = lambda objs, *pre: [o for b, o in objs.items() if b.startswith(pre)]


def collisions_pr(objs):
    """Toutes les poses du jeu (contacts exacts triangle contre triangle), pièces posées d'après fiche.json."""
    lignes, total = [], [0]
    barils, grue, chiens, detentes = B["pieces_animees"](objs)

    def essai(nom, kw, poses, mobiles, permis=()):
        vus = {}
        for etat, j in poses:
            r1 = B["poser"](objs, **kw)
            r2 = poser_pr(objs, j)
            for p, ou in contacts(objs, mobiles, permis).items():
                vus.setdefault(p, []).append("%s : %s" % (etat, ou))
            r2()
            r1()
        total[0] += len(vus)
        lignes.append("   %-44s %s" % (nom, "OK" if not vus else " ; ".join("%s (%s)" % (p, ", ".join(e[:2])) for p, e in sorted(vus.items()))))
    ferme, ouvert = [("fermés", 0.0)], [("fermés", 0.0), ("ouverts", 75.0)]
    for nom, a in (("chien abattu", 0.0), ("chien 6°", 0.105), ("chien 12°", 0.21), ("chien 18°", 0.315), ("chien armé 24°", 0.42), ("chien armé + 5°", 0.51)):
        essai(nom, dict(chien=a), ferme, chiens)
    essai("détente au repos", {}, ferme, detentes)
    essai("détente tirée 26°", dict(detente=0.45), ferme, detentes)
    INT = (("Barillet", "Barillet"), ("Barillet", "Grue"))
    for a in range(0, 60, 10):
        essai("barillet tourné %d°" % a, dict(chien=0.42, barillet=math.radians(a)), ouvert, barils, permis=INT)
    for a in range(5, 81, 15):
        essai("barillet basculé %d° x sabords" % a, dict(chien=0.42, ouverture=math.radians(a)), ouvert, barils + grue, permis=INT)
    essai("sabords 0 à 75° (tous les 5°)", dict(chien=0.42), [("%d°" % a, float(a)) for a in range(0, 76, 5)], GENS(objs, "Sabord_"))
    vus = 0                                                     # volets voisins, en cascade
    for a, b in ((0, 75), (30, 75), (75, 0), (40, 60)):
        r = poser_pr(objs, {k: (a if k % 2 else b) for k in range(1, 6)})
        for q in "GD":
            for k in range(1, 5):
                vus += len(arbre1(objs["Sabord_%s_%d" % (q, k)])[0].overlap(arbre1(objs["Sabord_%s_%d" % (q, k + 1)])[0]))
        r()
    total[0] += vus
    lignes.append("   %-44s %s" % ("volets voisins en cascade", "OK" if not vus else "%d contacts" % vus))
    return lignes, total[0]


def garde_bras(objs, bras):
    out, mini = [], 9.0
    cas = [("Chien et silex (abattu, armé, +5°)", ("Chien",), 0.0, [dict(), dict(chien=0.21), dict(chien=0.42), dict(chien=0.51)]),
           ("Barillet et grue (0 à 80°)", ("Barillet", "Grue"), 0.0, [dict(ouverture=math.radians(a)) for a in (0, 20, 40, 60, 80)]),
           ("Détente (repos, tirée)", ("Detente",), 0.0, [dict(), dict(detente=0.45)]),
           ("Sabords (ouverts)", ("Sabord_",), 75.0, [{}]), ("Fenêtres", ("Lueur_Vitrail_",), 0.0, [{}])]
    for nom, pre, j, poses in cas:
        m = 1.0
        for kw in poses:
            r1, r2 = B["poser"](objs, **kw), poser_pr(objs, j)
            for o in GENS(objs, *pre):
                for v in o.data.vertices:
                    h = bras.find_nearest(o.matrix_world @ v.co)
                    if h[0] is not None:
                        m = min(m, (-1.0 if ((o.matrix_world @ v.co) - h[0]).dot(h[1]) < 0 else 1.0) * h[3])
            r2()
            r1()
        mini = min(mini, m)
        out.append("   garde %-36s <-> bras : %.1f mm" % (nom, m * 1000))
    return out, mini


def etude_mire(objs):
    """Fenêtre du cran vue de la caméra de visée : rien d'autre que le guidon au-dessus du fond du cran, sabords fermés et ouverts."""
    out, gene = [], 0
    V_, d0 = VISEE_Z / 1000, CAM_ADS.y - Y_CRAN / 1000
    fond, demi = (Z_CRAN / 1000 - V_) / d0, 0.0026 / d0
    dg = CAM_ADS.y - Y_GUIDON / 1000
    hg = (Z_GUIDON / 1000 - V_) / dg
    out.append("   fond du cran %.4f rad, sommet du guidon %.4f rad : %.1f mm de guidon visibles dans le cran (large de 5,2 mm)" % (fond, hg, (hg - fond) * dg * 1000))
    for nom, kw, j in (("chien armé, sabords fermés", dict(chien=0.42), 0.0), ("chien armé, sabords ouverts", dict(chien=0.42), 75.0), ("tir (abattu), ouverts", {}, 75.0)):
        r1, r2 = B["poser"](objs, **kw), poser_pr(objs, j)
        intrus = {}
        for b, o in objs.items():
            if o.type != "MESH" or b.startswith("Marqueur"):
                continue
            for v in o.data.vertices:
                p = o.matrix_world @ v.co
                dy = CAM_ADS.y - p.y
                if dy < 0.02:
                    continue
                el, az = (p.z - V_) / dy, abs(p.x) / dy
                if el > fond + 0.0004 and az < demi and not (b == "Corps_Canon" and p.y < Y_GUIDON / 1000 + 0.017) and not (b == "Corps_Carcasse" and abs(p.y * 1000 - Y_CRAN) < 5):
                    intrus[b] = max(intrus.get(b, -9.0), el)
        gene += len(intrus)
        out.append("   %-28s cran %s" % (nom, "dégagé" if not intrus else "GÊNÉ par " + ", ".join("%s (%.4f)" % x for x in sorted(intrus.items()))))
        r2()
        r1()
    return out, gene


def audit_dos(objs, n=110):
    """Roblox ne dessine pas le dos des faces : rayons tirés de 36 directions ; toute première face touchée DE DOS est un trou en jeu."""
    dirs = [Vector((0.42, 0.78, 0.46)), Vector((0, 1, 0.1)), Vector((0.6, 0.4, 0.3)), Vector((-0.6, 0.4, 0.3))]
    dirs += [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for e in (-0.35, 0.0, 0.45, 0.95) for a in (2 * math.pi * k / 8 + 0.2 for k in range(8))]
    tot = dos = 0
    par = {}
    for x in (0.0, 75.0):
        r1, r2 = B["poser"](objs, chien=0.42), poser_pr(objs, x)
        L = autres(objs, [])
        vs, fs, cl = [], [], []
        for o in L:
            i0 = len(vs)
            vs += [o.matrix_world @ v.co for v in o.data.vertices]
            fs += [tuple(i0 + i for i in p.vertices) for p in o.data.polygons]
            cl += [B["base"](o.name)] * len(o.data.polygons)
        T = BVHTree.FromPolygons(vs, fs, epsilon=0.0)
        for d in dirs:
            d = d.normalized()
            u = d.cross(Vector((0, 0, 1))).normalized()
            w = u.cross(d)
            for i in range(n):
                for j in range(n):
                    p = Vector((0, -0.075, 0.0)) + d * 0.5 + u * ((i + 0.5) / n - 0.5) * 0.40 + w * ((j + 0.5) / n - 0.5) * 0.27
                    q, nn, k, _ = T.ray_cast(p, -d)
                    if q is None:
                        continue
                    tot += 1
                    if nn.dot(d) < 0:
                        dos += 1
                        e = par.setdefault(cl[k], [0, Vector()])
                        e[0] += 1
                        e[1] += q
        r2()
        r1()
    return ["   %d rayons touchent l'arme, %d par le dos d'une face (%.2f %%)" % (tot, dos, 100.0 * dos / max(1, tot))] + [
        "   %-22s %4d vers %s" % (b, e[0], " ".join("%.0f" % (c / e[0] * 1000) for c in e[1])) for b, e in sorted(par.items(), key=lambda z: -z[1][0])], dos / max(1, tot)


def lumieres_visibles(objs):
    """Une lumière cachée derrière du métal ne sert à rien : part de chaque pièce lumineuse vue sans obstacle (sabords ouverts, chien armé)."""
    r1, r2 = B["poser"](objs, chien=0.42), poser_pr(objs, 75.0)
    vs, fs = [], []
    for o in autres(objs, []):
        i0 = len(vs)
        vs += [o.matrix_world @ v.co for v in o.data.vertices]
        fs += [tuple(i0 + i for i in p.vertices) for p in o.data.polygons]
    T = BVHTree.FromPolygons(vs, fs, epsilon=0.0)
    out, cache = [], 0
    jeu_ = Vector((0.42, 0.78, 0.46)).normalized()
    for pre, dirs in (("Lueur_Vitrail_", [jeu_, Vector((0, 1, 0.35)).normalized()]), ("Lueur_Sabord_G_", [Vector((1, 0.1, 0.0)).normalized(), Vector((0.9, 0.3, -0.2)).normalized()]),
                      ("Lueur_Sabord_D_", [Vector((-1, 0.1, 0.0)).normalized()]), ("Lueur_Gravure_", [jeu_, Vector((0.7, 0.2, 0.7)).normalized()]), ("Chien_Silex", [jeu_]), ("Barillet_Halo_6", [jeu_, Vector((1, 0, 0.6)).normalized()])):
        L = []
        for o in sorted(GENS(objs, pre), key=lambda o: o.name):
            m = 0.0
            for d in dirs:
                vu = tot = 0.0
                for p in o.data.polygons:
                    n = p.normal
                    if n.dot(d) <= 0.05:
                        tot += p.area * 0.0
                        continue
                    for a, b in ((0.33, 0.33), (0.15, 0.15), (0.7, 0.15), (0.15, 0.7)):
                        c = [o.data.vertices[i].co for i in p.vertices[:3]]
                        q = c[0] * (1 - a - b) + c[1] * a + c[2] * b
                        w = p.area * n.dot(d)
                        tot += w
                        vu += w * (T.ray_cast(q + n * 2e-5, d)[0] is None)
                m = max(m, vu / tot if tot else 0.0)
            L.append(m)
            cache += m < 0.30
        out.append("   %-18s part visible : %s" % (pre, " ".join("%.0f %%" % (100 * x) for x in L)))
    r2()
    r1()
    return out, cache


def controles(objs, uv=False):
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        print("=== Sheriff « CURSED TREASURE » : triangles par pièce ===")
        B["compter"](objs)
        print("\n=== Détail par sous-pièce ===")
        for (g, n), t in sorted(DETAIL.items(), key=lambda kv: (kv[0][0], -kv[1])):
            if g.startswith(("Corps_", "Chien")) or g == "Barillet":
                print("   %-22s %-18s %6d" % (g, n, t))
        print("\n=== verifier_pr(objs, uv=%s) (contrat Pirate ; budget %d-%d) ===" % (uv, BUDGET[0], BUDGET[1]))
        err = verifier_pr(objs, uv=uv)
    texte = re.sub(r"\(budget \d+-\d+\)", "(budget %d-%d)" % BUDGET, tampon.getvalue())
    print(texte)
    return err, texte


def textures_arme(objs):
    """Pièces de l'atlas : tout sauf les repères et les pièces de couleur unie."""
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and not UNIS(b)]


# =================================================================== RENDUS
def rendu_jeu(objs, fichier, serie=0, echantillons=64, **kw):
    """serie = kills de la vie (sabords et lumières comme en jeu)."""
    r = poser_pr(objs, selon_serie(serie))
    allumer(serie)
    B["rendu_jeu"](objs, fichier, echantillons=echantillons, **kw)
    r()


PLANS_PR = {   # direction caméra, objectif, cadre, point visé (m) ou None
    "detail": ((0.95, 0.12, 0.42), 135, 0.56, (0.008, -0.052, 0.054)),
    "dos": ((0.50, 0.86, 0.42), 100, 0.50, (0.004, 0.012, 0.050)),
    "droite": ((-1.0, -0.30, 0.25), 90, 1.0, None),
    "calotte": ((0.45, 0.30, -0.95), 120, 0.36, (0.0, 0.066, -0.092)),
    "dessous": ((0.75, 0.25, -0.62), 120, 0.55, (0.0, -0.020, 0.015)),
    "derriere": ((0.0, 1.0, 0.20), 120, 0.42, (0.0, 0.0, 0.048)),
    "dessus2": ((0.05, 0.25, 1.0), 100, 1.0, None),
    "face": ((0.0, -1.0, 0.0), 120, 0.55, (0.0, 0.0, 0.040)),
    "bouche": ((1.0, -0.9, 0.55), 120, 0.50, (0.0, -0.205, 0.060)),
    "chien": ((0.80, 0.55, 0.30), 135, 0.26, (0.0, 0.032, 0.062)),
    "crosse": ((0.9, 0.55, 0.10), 110, 0.55, (0.0, 0.048, -0.045)),
    "barillet": ((0.95, 0.35, 0.30), 135, 0.28, (0.008, -0.016, 0.050)),
    "rosace": ((1.0, 0.25, 0.10), 135, 0.26, (0.010, 0.022, 0.044)),
    "fps": ((0.42, 0.78, 0.46), 100, 0.85, (0.004, -0.050, 0.045)),
}


def rendu_vitrine(objs, dossier, plans, echantillons=96, serie=0, chien=0.42, resolution=(1920, 1080), prefixe="vitrine", ambiance="studio", ouverture=0.0, exposition=-0.9, sol=True, filet=None):
    """Studio de la skill blender-armes, plans propres au Pirate (PLANS_PR)."""
    G = {"__name__": "studio"}
    exec(compile(open(B["STUDIO"], encoding="utf-8").read(), B["STUDIO"], "exec"), G)
    r1 = B["poser"](objs, chien=chien, ouverture=math.radians(ouverture))
    r2 = poser_pr(objs, selon_serie(serie))
    allumer(serie, filet=filet)
    arme = [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]
    centre, dim = G["studio"](cibles=[o.name for o in arme], ambiance=ambiance, exposition=exposition, sol=sol)
    for p in plans:
        if p in PLANS_PR:
            d, l, c, v = PLANS_PR[p]
            G["PLANS"][p] = dict(dir=d, lens=l, cadre=c)
            if v is not None:
                G["PLANS"][p]["vise"] = tuple((Vector(v) - centre) / dim.length)
        G["rendre"](dossier, plans=[p], echantillons=echantillons, prefixe=prefixe, vise_detail=PLANS_PR["detail"][3] if p == "detail" else None, resolution=resolution)
    G["demonter"]()
    r2()
    r1()


CIEL_CLAIR = dict(ciel=(0.86, 0.93, 1.0), soleil=4.6)
CIEL_SOMBRE = dict(ciel=(0.16, 0.18, 0.24), soleil=1.6)
ERR, RAPPORT = controles(objs)
ETUDE, N_COL, MINI_BRAS, N_MIRE = [], 0, 9.0, 0
if not EN_DIRECT and (ETAPES in ("geo", "tout", "figee") or os.environ.get("PR_ETUDES")):
    t0 = time.time()
    L_COL, N_COL = collisions_pr(objs)
    ETUDE += ["", "=== Collisions des pièces animées (arbres BVH, pièces posées d'après fiche.json ; contacts voulus exclus : barillet sur sa grue) ==="] + L_COL + ["   TOTAL : %d couple(s) de pièces en contact" % N_COL]
    ARBRE_BRAS = bras_jeu(objs)
    ETUDE += ["", "=== Bras du jeu (Bras.fbx posé comme dans rendu_jeu ; contrat : 5 mm au moins) ==="]
    if ARBRE_BRAS:
        L_B, MINI_BRAS = garde_bras(objs, ARBRE_BRAS)
        ETUDE += L_B
    else:
        ETUDE.append("   non vérifié (Bras.fbx absent)")
    L_D, T_DOS = audit_dos(objs)
    ETUDE += ["", "=== Faces vues de dos (invisibles dans Roblox) ==="] + L_D
    L_V, N_CACHE = lumieres_visibles(objs)
    ETUDE += ["", "=== Lumières réellement visibles ==="] + L_V + ["   %d lumière(s) cachée(s)" % N_CACHE]
    L_M, N_MIRE = etude_mire(objs)
    ETUDE += ["", "=== Visée (caméra du jeu à %.1f mm derrière la prise, z = %.1f mm) ===" % ((CAM_ADS.y - PRISE.y) * 1000, CAM_ADS.z * 1000)] + L_M
    print("\n".join(ETUDE))
    print("études : %.1f s" % (time.time() - t0))


def apercus():
    d = APERCU_DIR
    ech = int(os.environ.get("PR_ECH", "24"))
    ser = int(os.environ.get("PR_SERIE", "0"))
    plans = os.environ.get("PR_PLANS", "jeu,5kills,ads,hero,profil,dos").split(",")
    for p, kw in (("jeu", {}), ("5kills", dict(serie=5)), ("ads", dict(mode="ads")), ("ads5", dict(serie=5, mode="ads")), ("clair", CIEL_CLAIR), ("sombre", CIEL_SOMBRE)):
        if p in plans:
            rendu_jeu(objs, os.path.join(d, "vue_%s.png" % p), echantillons=ech, **kw)
    res = (1280, 720)
    for p in ("dessous", "droite", "calotte"):
        if p in plans:
            rendu_vitrine(objs, d, [p], echantillons=ech, resolution=res, sol=False, serie=ser)
    vit = [p for p in ("hero", "profil", *PLANS_PR) if p in plans and p not in ("dessous", "droite", "calotte")]
    if vit:
        rendu_vitrine(objs, d, vit, echantillons=ech, resolution=res, serie=ser)
    if "ouvert" in plans:
        rendu_vitrine(objs, d, ["hero"], echantillons=ech, ouverture=80, resolution=res, prefixe="ouvert", serie=5)
    print("APERCU : %s (%.1f s)" % (d, time.time() - T0))


if EN_DIRECT:
    allumer(3)
    B["montrer"](Vector((0.0, -0.08, 0.005)), 0.52)
    rafraichir()
elif ETAPES == "apercu":
    apercus()
elif ETAPES in ("tout", "figee"):
    charger("livrer_pirate.py")
