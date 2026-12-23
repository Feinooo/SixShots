# -*- coding: utf-8 -*-
"""
Suite de build_mosquito.py (exécutée dans SON espace de noms) : figer, repères, fiche.json, contrôles, atlas, cuisson, rendus, export.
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
    "Visee": V3(0.0, 0.0285 * 1000, VISEE_Z), "AxeChien": AXE_CHIEN, "AxeDetente": AXE_DETENTE, "AxeGrue": AXE_GRUE}
for p in PIVOTS:
    REPERES[p["repere"]] = p["point"]
for nom, p in REPERES.items():
    B["marqueur"](nom, tuple(p))
objs = B["objets"]()


# =================================================================== FICHE (écrite tôt : tout le reste la RELIT)
def fiche():
    r5 = lambda v: [round(float(c), 6) for c in v]
    return {
        "id": ID, "nom": "MOSQUITO", "modele": "SheriffMesh_Mosquito", "rarete": "LEGENDARY",
        "corps": list(LAQUE), "crosse": list(LAQUE), "detail": list(ARGENT), "accent": list(SERUM),
        "reperes": {b[len("Marqueur_"):]: r5(B["pos"](o)) for b, o in sorted(objs.items()) if b.startswith("Marqueur_")},
        "convention_pivots": "repère Blender en mètres, règle de la main droite ; 0 deg = pose modélisée ; pos = point + R(axe, angle) * (pos0 - point). "
                             "AILES : ouverture (0 = couchée, 75 = inspection) = pose_deg + angle, donc angle = ouverture - 18 ; positif = s'ouvre, sur les deux flancs. "
                             "PALPES : positif = s'écarte (0 à 14). PATTES : positif = remonte contre le fourreau (s'agrippe), négatif = s'étire.",
        "pivots": [{"pieces": p["pieces"], "point": r5(p["point"]), "axe": r5(p["axe"]), "min_deg": round(p["min_deg"], 2), "max_deg": round(p["max_deg"], 2),
                    "pose_deg": round(p["pose_deg"], 2), "role": p["role"], "repere": p["repere"]} for p in PIVOTS],
        "retard_lobe_max_deg": RETARD_LOBE,
        "aiguille": {"pieces": ["Aiguille"], "avance_mm": 6.0, "direction": [0.0, -1.0, 0.0]},
        "lumieres": {"eteint": list(SERUM_ETEINT), "allume": list(SERUM), "plein_feu": list(SERUM_VIF), "violet": list(ACCENT)},
        "transparence_membrane": round(1.0 - ALPHA_AILE, 2),
        "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png", "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png", "masques": ID + "_Masques.png"}}


RETARD_LOBE = 6.0                                   # le lobe suit la grande lame avec au plus ce retard (degrés)
F_FICHE = os.path.join(D if ETAPES == "tout" and not EN_DIRECT else APERCU_DIR, "fiche.json")
if not EN_DIRECT:
    os.makedirs(os.path.dirname(F_FICHE), exist_ok=True)
    with open(F_FICHE, "w", encoding="utf-8") as f:
        json.dump(fiche(), f, ensure_ascii=False, indent=2)
    with open(F_FICHE, encoding="utf-8") as f:
        FICHE = json.load(f)                        # on travaille avec les valeurs ÉCRITES (arrondies), pas avec les variables
else:
    FICHE = fiche()
OUVERTURE = [0.0, 8.0, 16.0, 24.0, 32.0, 40.0]      # ailes selon les kills de la vie


def poser_mq(objs, ailes=POSE_AILE, retard=0.0, palpes=0.0, pattes=0.0, aiguille=0.0):
    """Pose les pièces de l'insecte d'après fiche.json. ailes = ouverture (0 couchée .. 75) ; retard = degrés de retard du petit lobe ;
    pattes = degrés, ou {(lettre, i): degrés} ; aiguille = avance en mm. Renvoie une fonction qui remet tout."""
    sauve = {b: o.matrix_world.copy() for b, o in objs.items() if b.startswith(("Membrane_", "Nervure_", "Palpe_", "Patte_", "Aiguille"))}
    for p in FICHE["pivots"]:
        n = p["pieces"][0]
        if p["role"] == "aile":
            a = ailes - p["pose_deg"] - (retard if n.endswith("_2") else 0.0)
            a = max(p["min_deg"], min(p["max_deg"], a))
        elif p["role"] == "palpe":
            a = palpes
        else:
            a = pattes.get(tuple(n.split("_")[1:]), 0.0) if isinstance(pattes, dict) else pattes
        c = Vector(p["point"])
        M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(a), 4, Vector(p["axe"])) @ Matrix.Translation(-c)
        for n in p["pieces"]:
            objs[n].matrix_world = M @ objs[n].matrix_world
    objs["Aiguille"].matrix_world = Matrix.Translation((0.0, -aiguille / 1000, 0.0)) @ objs["Aiguille"].matrix_world

    def remettre():
        for b, m in sauve.items():
            objs[b].matrix_world = m
    return remettre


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
    nom = "MQ_L_" + B["base"](o.name)
    m = bpy.data.materials.get(nom)
    if m is None or o.data.materials[0] != m:
        m = m or MAT[cle].copy()
        m.name = nom
        o.data.materials[0] = m
    return m


def allumer(serie=0, tirees=()):
    """lumières comme le client : ampoules (éteintes si la balle est partie), thorax (1 bande par kill), trompe, yeux, nervures."""
    et, al, vi = lin(SERUM_ETEINT), lin(SERUM), lin(SERUM_VIF)
    mel = lambda a, b, t: [x + (y - x) * t for x, y in zip(a, b)]
    for i in range(1, 7):
        m = mat_propre(objs["Barillet_Serum_%d" % i], "Serum")
        neon(m, et if i in tirees else (mel(al, vi, 0.35) if serie >= 5 else al), 0.50, 0.85)
    for k in range(1, 6):
        m = mat_propre(objs["Lueur_Thorax_%d" % k], "Thorax")
        neon(m, (vi if serie >= 5 else al) if serie >= k else mel(et, al, 0.05), 1.0 if serie >= k else 0.75, 0.2)
    for k in range(1, 5):
        m = mat_propre(objs["Lueur_Trompe_%d" % k], "Trompe")
        neon(m, mel(et, al, min(1.0, 0.30 + 0.14 * serie)), 1.0, 0.25)
    for c in "GD":
        m = mat_propre(objs["Facette_" + c], "Facette")
        neon(m, mel(al, lin(ACCENT), 0.12), 0.012 + 0.030 * serie)
        b = B["bsdf"](m)
        b.inputs["Base Color"].default_value = (*lin((52, 8, 26)), 1.0)
        b.inputs["Specular IOR Level"].default_value = 0.6
        b.inputs["Roughness"].default_value = 0.14
    for m, f in ((MAT["Nervure"], 0.01 + 0.055 * serie), (MAT["Membrane"], 0.01 + 0.020 * serie)):
        B["bsdf"](m).inputs["Emission Strength"].default_value = f


# =================================================================== CONTRÔLES
CARTOUCHES = tuple("Barillet_Cartouche_%d" % i for i in range(1, 7))
SERUMS = tuple("Barillet_Serum_%d" % i for i in range(1, 7))
PREFIXES = ("Corps_", "Barillet", "Grue", "Chien", "Detente", "Lueur_", "Membrane_", "Nervure_", "Aiguille", "Palpe_", "Patte_", "Facette_")
INTERDITS = tuple(B["INTERDITS"]) + ("Epines", "Ampoule", "Grelot", "Etoile", "Lave", "Yeux", "Machoire", "Ame_", "Linceul", "Couronne",
                                     "Lotus", "Coeur", "Iris", "Paupiere")
OBLIG = (("Corps_Carcasse", "Corps_Canon", "Corps_Crosse", "Corps_Anneaux", "Barillet", "Grue", "Chien", "Detente", "Aiguille", "Palpe_G", "Palpe_D", "Facette_G", "Facette_D")
         + CARTOUCHES + SERUMS + tuple("Lueur_Thorax_%d" % i for i in range(1, 6)) + tuple("Lueur_Trompe_%d" % i for i in range(1, 5))
         + tuple("%s_%s_%d" % (p, c, i) for p in ("Membrane", "Nervure", "Patte") for c in "GD" for i in (1, 2)))
REPERES_PLUS = tuple("AxeVoilure_" + c for c in "GD") + tuple("AxePalpe_" + c for c in "GD") + tuple("AxePatte_%s_%d" % (c, i) for c in "GD" for i in (1, 2))
UNIS = lambda b: b.startswith(("Barillet_Serum_", "Lueur_", "Facette_"))
SOMMETS = lambda b: b.startswith(("Membrane_", "Nervure_"))


def verifier_mq(objs, uv=False):
    """Contrôle du contrat Mosquito."""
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
    t = B["compter"](objs, afficher=False)
    tot = sum(t.values())
    if not (BUDGET[0] <= tot <= BUDGET[1]):
        err.append("triangles : %d hors budget %d-%d" % (tot, BUDGET[0], BUDGET[1]))
    for b, n in t.items():
        if n > 9500:
            err.append("%s : %d triangles (> 9 500)" % (b, n))
    ailes = sum(n for b, n in t.items() if SOMMETS(b))
    if ailes > 3600:
        err.append("ailes : %d triangles (> 3 600)" % ailes)
    boite = lambda o: [f((o.matrix_world @ v.co)[i] for v in o.data.vertices) for i in range(3) for f in (min, max)]
    for b, o in pieces.items():
        if any(abs(s - 1.0) > 1e-4 for s in o.scale) or any(abs(r) > 1e-4 for r in o.rotation_euler) or o.location.length > 1e-4:
            err.append("%s : transformation non appliquée" % b)
        if not o.data.materials or any(s.material is None for s in o.material_slots):
            err.append("%s : slot de matériau vide" % b)
        if UNIS(b) or SOMMETS(b):
            if len(o.data.materials) != 1:
                err.append("%s : une pièce unie = UN matériau" % b)
        elif uv and not o.data.uv_layers:
            err.append("%s : pas d'UV" % b)
        if SOMMETS(b) and "Col" not in o.data.color_attributes:
            err.append("%s : pas de couleurs de sommet" % b)
        hors = [v.co for v in o.data.vertices if v.co.z * 1000 > VISEE_Z - 0.05]
        if b == "Corps_Carcasse":
            hors = [p for p in hors if abs(p.y * 1000 - Y_CRAN) > 2.5]       # la hausse
        elif b == "Corps_Canon":
            hors = [p for p in hors if abs(p.y * 1000 - Y_GUIDON) > 6]
        if hors:
            err.append("%s : %d sommets au-dessus de la ligne de mire" % (b, len(hors)))
    bc = boite(pieces["Corps_Carcasse"])
    if bc[1] - bc[0] < 0.028 or bc[3] - bc[2] < 0.110 or t["Corps_Carcasse"] < 2500:
        err.append("Corps_Carcasse incomplète (%d triangles, boîte %s)" % (t["Corps_Carcasse"], ["%.3f" % v for v in bc]))
    bas = boite(pieces["Corps_Crosse"])[4]
    if not -0.125 <= bas <= -0.105:
        err.append("bas de la crosse à %.4f (contrat -0.105 à -0.125)" % bas)
    print("VERIFICATION : %d erreur(s), %d triangles (dont ailes %d)" % (len(err), tot, ailes))
    for e in err:
        print("  - " + e)
    return err


def contacts(objs, mobiles, permis=()):
    """paires (mobile, autre) qui se traversent ; permis = couples (préfixe, préfixe) qui se touchent par construction."""
    return {p: v for p, v in paires(objs, mobiles, autres(objs, mobiles)).items()
            if not any((p.split("/")[0].startswith(a) and p.split("/")[1].startswith(b)) or (p.split("/")[0].startswith(b) and p.split("/")[1].startswith(a)) for a, b in permis)}


GENS = lambda objs, *pre: [o for b, o in objs.items() if b.startswith(pre)]
AILES_ = ("Membrane_", "Nervure_")
RACINE_AILE = 0.0075                                # sous ce rayon autour de la charnière, l'aile vit dans sa rotule (contact voulu)


def collisions_mq(objs):
    """Toutes les poses du jeu (contacts exacts triangle contre triangle), pièces posées d'après fiche.json."""
    lignes, total = [], [0]
    barils, grue, chiens, detentes = B["pieces_animees"](objs)
    H = [Vector(p["point"]) for p in FICHE["pivots"]]

    def filtrer(vus, perm):
        """retire les contacts qui n'ont lieu que dans la racine d'une pièce articulée (aile dans sa rotule, patte dans sa hanche, palpe dans sa charnière)."""
        out = {}
        for p, v in vus.items():
            m, f = p.split("/")
            if m.startswith(AILES_ + ("Patte_", "Palpe_")) and f.startswith("Corps_"):
                r = {"Memb": 7.5, "Nerv": 7.5, "Patt": 8.5, "Palp": 6.5}[m[:4]]
                tm, tf = arbre1(objs[m])[0], arbre1(objs[f])[0]
                loin = 0
                centre = lambda o, i: sum((o.matrix_world @ o.data.vertices[q].co for q in o.data.polygons[i].vertices), Vector()) / 3
                for i, k in tm.overlap(tf):
                    # contact voulu : le triangle mobile est dans la racine, ou le triangle fixe est celui de la rotule (4,5 mm autour de la charnière)
                    if min((centre(objs[m], i) - h).length for h in H) * 1000 > r and min((centre(objs[f], k) - h).length for h in H) * 1000 > 4.5:
                        loin += 1
                if not loin:
                    continue
                v = "%d hors racine ; %s" % (loin, v)
            out[p] = v
        return out

    def essai(nom, kw, poses, mobiles, permis=()):
        vus = {}
        for etat, j in poses:
            r1 = B["poser"](objs, **kw)
            r2 = poser_mq(objs, **j)
            for p, ou in filtrer(contacts(objs, mobiles, permis), permis).items():
                vus.setdefault(p, []).append("%s : %s" % (etat, ou))
            r2()
            r1()
        total[0] += len(vus)
        lignes.append("   %-40s %s" % (nom, "OK" if not vus else " ; ".join("%s (%s)" % (p, ", ".join(e[:2])) for p, e in sorted(vus.items()))))
    repos_ = [("pose", {})]
    ouv = [("ailes %d" % a, dict(ailes=a)) for a in (0, 18, 40, 60, 75)]
    for nom, a in (("chien abattu", 0.0), ("chien mi-course 12°", 0.21), ("chien armé 24°", 0.42), ("chien armé + 5°", 0.51)):
        essai(nom, dict(chien=a), repos_, chiens, permis=())
    essai("détente tirée 26°", dict(detente=0.45), repos_, detentes)
    essai("détente au repos", {}, repos_, detentes)
    INT = (("Barillet", "Barillet"), ("Barillet", "Grue"))
    for a in range(0, 60, 10):
        essai("barillet tourné %d°" % a, dict(chien=0.42, barillet=math.radians(a)), ouv[:3], barils, permis=INT)
    for a in range(5, 81, 15):
        essai("barillet basculé %d° x ailes 0 à 75°" % a, dict(chien=0.42, ouverture=math.radians(a)), ouv, barils + grue, permis=INT)
    essai("ailes 0 à 75° (tous les 5°), lobe en retard", dict(chien=0.42), [("ailes %d retard %d" % (a, r), dict(ailes=a, retard=r)) for a in range(0, 76, 5) for r in (0, RETARD_LOBE, -RETARD_LOBE)],
          GENS(objs, *AILES_), permis=(("Membrane_G_1", "Nervure_G_1"), ("Membrane_G_2", "Nervure_G_2"), ("Membrane_D_1", "Nervure_D_1"), ("Membrane_D_2", "Nervure_D_2")))
    # feuillets l'un contre l'autre (hors racine)
    vus = {}
    for a in range(0, 76, 15):
        for r in (0, RETARD_LOBE, -RETARD_LOBE):
            r2 = poser_mq(objs, ailes=a, retard=r)
            for c in "GD":
                for x in ("Membrane", "Nervure"):
                    for y in ("Membrane", "Nervure"):
                        m, f = objs["%s_%s_1" % (x, c)], objs["%s_%s_2" % (y, c)]
                        loin = [i for i, _ in arbre1(m)[0].overlap(arbre1(f)[0]) if min((sum((m.matrix_world @ m.data.vertices[q].co for q in m.data.polygons[i].vertices), Vector()) / 3 - h).length for h in H) * 1000 > 9.0]
                        if loin:
                            vus.setdefault("%s_1/%s_2 %s" % (x, y, c), []).append("%d/%d : %d" % (a, r, len(loin)))
            r2()
    total[0] += len(vus)
    lignes.append("   %-40s %s" % ("feuillet 1 x feuillet 2 (retard ±%d°)" % RETARD_LOBE, "OK" if not vus else " ; ".join("%s (%s)" % (p, ", ".join(e[:3])) for p, e in sorted(vus.items()))))
    essai("palpes 0 à 14° x aiguille 0 à 6 mm", dict(chien=0.42), [("palpes %d aiguille %d" % (a, q), dict(palpes=a, aiguille=q)) for a in (0, 7, 14) for q in (0, 3, 6)], GENS(objs, "Palpe_", "Aiguille"))
    essai("pattes ±10° (ensemble) x ailes 0 à 75°", dict(chien=0.42), [("pattes %+d ailes %d" % (a, w), dict(pattes=a, ailes=w)) for a in (-10, -5, 0, 5, 10) for w in (0, 18, 40, 75)], GENS(objs, "Patte_"))
    croise = [("avant %+d arrière %+d" % (a, b), dict(pattes={(c, i): (a if i == "1" else b) for c in "GD" for i in "12"})) for a in (-10, 0, 10) for b in (-10, 0, 10)]
    vus = {}
    for etat, j in croise:
        r2 = poser_mq(objs, **j)
        L = GENS(objs, "Patte_")
        for x in range(len(L)):
            for y in range(x + 1, len(L)):
                n = len(arbre1(L[x])[0].overlap(arbre1(L[y])[0]))
                if n:
                    vus.setdefault("%s/%s" % (B["base"](L[x].name), B["base"](L[y].name)), []).append(etat)
        r2()
    total[0] += len(vus)
    lignes.append("   %-40s %s" % ("pattes entre elles, ±10° croisés", "OK" if not vus else " ; ".join("%s (%s)" % (p, ", ".join(e[:4])) for p, e in sorted(vus.items()))))
    essai("pattes ±10° x barillet basculé 80°", dict(chien=0.42, ouverture=math.radians(80)), [("pattes %+d" % a, dict(pattes=a)) for a in (-10, 0, 10)], barils + grue, permis=INT)
    return lignes, total[0]


def garde_bras(objs, bras):
    out, mini = [], 9.0
    cas = [("Ailes (0, 18, 40, 75°)", AILES_, [dict(ailes=a) for a in (0, 18, 40, 75)], [{}]),
           ("Chien (abattu, armé, +5°)", ("Chien",), [{}], [dict(), dict(chien=0.42), dict(chien=0.51)]),
           ("Barillet et grue (0 à 80°)", ("Barillet", "Grue"), [{}], [dict(ouverture=math.radians(a)) for a in (0, 20, 40, 60, 80)]),
           ("Détente (repos, tirée)", ("Detente",), [{}], [dict(), dict(detente=0.45)]),
           ("Pattes, palpes, aiguille", ("Patte_", "Palpe_", "Aiguille"), [dict(pattes=a, palpes=14, aiguille=6) for a in (-10, 10)], [{}]),
           ("Lumières du thorax", ("Lueur_Thorax_",), [{}], [{}])]
    for nom, pre, js, poses in cas:
        m = 1.0
        for j in js:
            for kw in poses:
                r1, r2 = B["poser"](objs, **kw), poser_mq(objs, **j)
                for o in GENS(objs, *pre):
                    for v in o.data.vertices:
                        h = bras.find_nearest(o.matrix_world @ v.co)
                        if h[0] is not None:
                            m = min(m, (-1.0 if ((o.matrix_world @ v.co) - h[0]).dot(h[1]) < 0 else 1.0) * h[3])
                r2()
                r1()
        mini = min(mini, m)
        out.append("   garde %-34s <-> bras : %.1f mm" % (nom, m * 1000))
    return out, mini


def etude_mire(objs):
    """Fenêtre du cran vue de la caméra de visée : rien d'autre que le guidon au-dessus du fond du cran, à toutes les ouvertures d'ailes."""
    out, gene = [], 0
    V_, d0 = VISEE_Z / 1000, CAM_ADS.y - Y_CRAN / 1000
    fond, demi = (Z_CRAN / 1000 - V_) / d0, 0.0026 / d0
    dg = CAM_ADS.y - Y_GUIDON / 1000
    hg = (Z_GUIDON / 1000 - V_) / dg
    out.append("   fond du cran %.4f rad, sommet du guidon %.4f rad : %.1f mm de guidon visibles dans le cran (large de 5,2 mm)" % (fond, hg, (hg - fond) * dg * 1000))
    for nom, kw, j in (("chien armé, ailes 0°", dict(chien=0.42), dict(ailes=0)), ("chien armé, ailes 18°", dict(chien=0.42), {}), ("chien armé, ailes 40°", dict(chien=0.42), dict(ailes=40)),
                       ("tir (abattu), ailes 40°", {}, dict(ailes=40, palpes=14, aiguille=6)), ("ailes 75° (inspection)", dict(chien=0.42), dict(ailes=75))):
        r1, r2 = B["poser"](objs, **kw), poser_mq(objs, **j)
        intrus, haut = {}, -9.0
        for b, o in objs.items():
            if o.type != "MESH" or b.startswith("Marqueur"):
                continue
            for v in o.data.vertices:
                p = o.matrix_world @ v.co
                dy = CAM_ADS.y - p.y
                if dy < 0.02:
                    continue
                el, az = (p.z - V_) / dy, abs(p.x) / dy
                if SOMMETS(b):
                    haut = max(haut, el)
                if el > fond + 0.0004 and az < demi and not (b == "Corps_Canon" and p.y < Y_GUIDON / 1000 + 0.017) and not (b == "Corps_Carcasse" and abs(p.y * 1000 - Y_CRAN) < 3):
                    intrus[b] = max(intrus.get(b, -9.0), el)
        gene += len(intrus)
        out.append("   %-26s cran %s ; point le plus haut des ailes à %.4f rad (%s la mire)" % (
            nom, "dégagé" if not intrus else "GÊNÉ par " + ", ".join("%s (%.4f)" % x for x in sorted(intrus.items())), haut, "sous" if haut < 0 else "AU-DESSUS DE"))
        gene += haut >= 0
        r2()
        r1()
    return out, gene


def audit_dos(objs, n=110):
    """Roblox ne dessine pas le dos des faces : rayons tirés de 36 directions ; toute première face touchée DE DOS est un trou en jeu."""
    dirs = [Vector((0.42, 0.78, 0.46)), Vector((0, 1, 0.1)), Vector((0.6, 0.4, 0.3)), Vector((-0.6, 0.4, 0.3))]
    dirs += [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for e in (-0.35, 0.0, 0.45, 0.95) for a in (2 * math.pi * k / 8 + 0.2 for k in range(8))]
    tot = dos = 0
    par = {}
    for x in (0.0, 18.0, 40.0):
        r1, r2 = B["poser"](objs, chien=0.42), poser_mq(objs, x)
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
                    p = Vector((0, -0.085, 0.0)) + d * 0.5 + u * ((i + 0.5) / n - 0.5) * 0.40 + w * ((j + 0.5) / n - 0.5) * 0.26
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


def controles(objs, uv=False):
    tampon = io.StringIO()
    with contextlib.redirect_stdout(tampon):
        print("=== Sheriff « MOSQUITO » : triangles par pièce ===")
        B["compter"](objs)
        print("\n=== Détail par sous-pièce ===")
        for (g, n), t in sorted(DETAIL.items(), key=lambda kv: (kv[0][0], -kv[1])):
            if g.startswith(("Corps_", "Chien")) or g == "Barillet":
                print("   %-22s %-18s %6d" % (g, n, t))
        print("\n=== verifier_mq(objs, uv=%s) (contrat Mosquito ; budget %d-%d, ailes 3600 au plus) ===" % (uv, BUDGET[0], BUDGET[1]))
        err = verifier_mq(objs, uv=uv)
    texte = re.sub(r"\(budget \d+-\d+\)", "(budget %d-%d)" % BUDGET, tampon.getvalue())
    print(texte)
    return err, texte


def textures_arme(objs):
    """Pièces de l'atlas : tout sauf les repères, les pièces de couleur unie et les ailes (couleurs de sommet)."""
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and not UNIS(b) and not SOMMETS(b)]


# =================================================================== RENDUS
def rendu_jeu(objs, fichier, serie=2, ailes=None, echantillons=64, **kw):
    """serie = kills de la vie (ailes et lumières comme en jeu) ; ailes force l'ouverture."""
    r = poser_mq(objs, POSE_AILE if ailes is None else ailes)
    allumer(serie)
    B["rendu_jeu"](objs, fichier, echantillons=echantillons, **kw)
    r()


PLANS_MQ = {   # direction caméra, objectif, cadre, point visé (m) ou None
    "detail": ((0.95, 0.10, 0.38), 135, 0.40, (0.008, -0.034, 0.056)),
    "dos": ((0.50, 0.86, 0.42), 100, 0.55, (0.004, 0.006, 0.050)),
    "droite": ((-1.0, -0.30, 0.25), 90, 1.0, None),
    "ailes": ((0.22, 1.0, 0.62), 85, 0.72, (0.0, -0.060, 0.058)),
    "dessous": ((0.75, 0.25, -0.62), 120, 0.55, (0.0, -0.020, 0.015)),
    "derriere": ((0.0, 1.0, 0.20), 120, 0.5, (0.0, 0.0, 0.040)),
    "dessus2": ((0.05, 0.25, 1.0), 100, 1.0, None),
    "face": ((0.0, -1.0, 0.0), 120, 0.55, (0.0, 0.0, 0.040)),
    "bouche": ((1.0, -0.9, 0.55), 120, 0.50, (0.0, -0.185, 0.060)),
    "tete": ((0.9, 0.35, 0.40), 135, 0.30, (0.012, -0.060, 0.062)),
    "sous": ((0.9, -0.5, -0.45), 100, 0.8, (0.0, -0.10, 0.030)),
    "crosse": ((0.8, 0.8, 0.10), 110, 0.55, (0.0, 0.040, -0.040)),
    "fps": ((0.42, 0.78, 0.46), 100, 0.85, (0.004, -0.050, 0.045)),
}


def rendu_vitrine(objs, dossier, plans, echantillons=96, serie=3, ailes=POSE_AILE, chien=0.42, resolution=(1920, 1080), prefixe="vitrine", ambiance="studio", ouverture=0.0, exposition=-0.9, sol=True):
    """Studio de la skill blender-armes, plans propres au Mosquito (PLANS_MQ)."""
    G = {"__name__": "studio"}
    exec(compile(open(B["STUDIO"], encoding="utf-8").read(), B["STUDIO"], "exec"), G)
    r1 = B["poser"](objs, chien=chien, ouverture=math.radians(ouverture))
    r2 = poser_mq(objs, ailes)
    allumer(serie)
    arme = [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]
    centre, dim = G["studio"](cibles=[o.name for o in arme], ambiance=ambiance, exposition=exposition, sol=sol)
    for p in plans:
        if p in PLANS_MQ:
            d, l, c, v = PLANS_MQ[p]
            G["PLANS"][p] = dict(dir=d, lens=l, cadre=c)
            if v is not None:
                G["PLANS"][p]["vise"] = tuple((Vector(v) - centre) / dim.length)
        G["rendre"](dossier, plans=[p], echantillons=echantillons, prefixe=prefixe, vise_detail=PLANS_MQ["detail"][3] if p == "detail" else None, resolution=resolution)
    G["demonter"]()
    r2()
    r1()


CIEL_CLAIR = dict(ciel=(0.86, 0.93, 1.0), soleil=4.6)
CIEL_SOMBRE = dict(ciel=(0.16, 0.18, 0.24), soleil=1.6)
ERR, RAPPORT = controles(objs)
ETUDE, N_COL, MINI_BRAS, N_MIRE = [], 0, 9.0, 0
if not EN_DIRECT and (ETAPES in ("geo", "tout") or os.environ.get("MQ_ETUDES")):
    t0 = time.time()
    L_COL, N_COL = collisions_mq(objs)
    ETUDE += ["", "=== Collisions des pièces animées (arbres BVH, pièces posées d'après fiche.json ; contacts voulus exclus : racines d'ailes dans leur rotule, pattes dans"
              " leur hanche, palpes dans leur charnière, barillet sur sa grue) ==="] + L_COL + ["   TOTAL : %d couple(s) de pièces en contact" % N_COL]
    ARBRE_BRAS = bras_jeu(objs)
    ETUDE += ["", "=== Bras du jeu (Bras.fbx posé comme dans rendu_jeu ; contrat : 5 mm au moins) ==="]
    if ARBRE_BRAS:
        L_B, MINI_BRAS = garde_bras(objs, ARBRE_BRAS)
        ETUDE += L_B
    else:
        ETUDE.append("   non vérifié (Bras.fbx absent)")
    L_D, T_DOS = audit_dos(objs)
    ETUDE += ["", "=== Faces vues de dos (invisibles dans Roblox) ==="] + L_D
    L_M, N_MIRE = etude_mire(objs)
    ETUDE += ["", "=== Visée (caméra du jeu à %.1f mm derrière la prise, z = %.1f mm) ===" % ((CAM_ADS.y - PRISE.y) * 1000, CAM_ADS.z * 1000)] + L_M
    print("\n".join(ETUDE))
    print("études : %.1f s" % (time.time() - t0))


def apercus():
    d = APERCU_DIR
    ech = int(os.environ.get("MQ_ECH", "24"))
    plans = os.environ.get("MQ_PLANS", "jeu,couchee,5kills,ads,hero,profil,dos").split(",")
    for p, kw in (("jeu", {}), ("couchee", dict(serie=0, ailes=0)), ("5kills", dict(serie=5, ailes=40)), ("ads", dict(mode="ads", ailes=0)), ("ads5", dict(serie=5, ailes=40, mode="ads")),
                  ("clair", CIEL_CLAIR), ("sombre", CIEL_SOMBRE)):
        if p in plans:
            rendu_jeu(objs, os.path.join(d, "vue_%s.png" % p), echantillons=ech, **kw)
    for p in ("sous", "dessous", "droite"):
        if p in plans:
            rendu_vitrine(objs, d, [p], echantillons=ech, resolution=(1280, 720), sol=False)
    vit = [p for p in ("hero", "profil", *PLANS_MQ) if p in plans and p not in ("ailes", "sous", "dessous", "droite")]
    if vit:
        rendu_vitrine(objs, d, vit, echantillons=ech, resolution=(1280, 720))
    if "ailes" in plans:
        rendu_vitrine(objs, d, ["ailes"], echantillons=ech, ailes=75, serie=5, resolution=(1280, 720), ambiance="dramatique")
    if "ouvert" in plans:
        rendu_vitrine(objs, d, ["hero"], echantillons=ech, ouverture=80, resolution=(1280, 720), prefixe="ouvert")
    if "zero" in plans:
        rendu_vitrine(objs, d, ["hero", "fps"], echantillons=ech, ailes=0, serie=0, resolution=(1280, 720), prefixe="zero")
    if "quarante" in plans:
        rendu_vitrine(objs, d, ["hero", "fps"], echantillons=ech, ailes=40, serie=5, resolution=(1280, 720), prefixe="quarante")
    print("APERCU : %s (%.1f s)" % (d, time.time() - T0))


if EN_DIRECT:
    allumer(3)
    B["montrer"](Vector((0.0, -0.08, 0.005)), 0.52)
    rafraichir()
elif ETAPES == "apercu":
    apercus()
elif ETAPES == "tout":
    exec(compile(open(os.path.join(D, "livrer_mosquito.py"), encoding="utf-8").read(), os.path.join(D, "livrer_mosquito.py"), "exec"), globals())
