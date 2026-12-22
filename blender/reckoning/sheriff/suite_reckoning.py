# -*- coding: utf-8 -*-
"""
Suite de build_reckoning.py (exécutée dans SON espace de noms) : figer, repères, fiche.json, contrôles, atlas, cuisson,
rendus, export. Aucune forme n'est décidée ici.
"""
# =================================================================== FIGER + REPÈRES
FINAUX, DETAIL = figer()
DENSES = {}
for cle, cible in (("DENSE", "Corps_Carcasse"), ("DENSE_CR", "Corps_Crosse")):
    o = FINAUX.pop(cle, None)
    if o is not None:
        COLL.objects.unlink(o)                      # version dense : gardée à part pour la cuisson de la normale
        DENSES[cible] = o
DETAIL = {k: v for k, v in DETAIL.items() if not k[0].startswith("DENSE")}
print("géométrie figée (%.1f s)" % (time.time() - T0))
REPERES = {
    "Prise": PRISE, "Haut": Vector((0.0, 0.028, 0.106)), "Bout": BOUT, "Centre": V(0.0, (CY0 + CY1) / 2, ZC),
    "Visee": V(0.0, Y_CRAN, VISEE_Z), "AxeChien": AXE_CHIEN, "AxeDetente": AXE_DETENTE, "AxeGrue": AXE_GRUE,
    "AxeFleau": V(0.0, Y_FLEAU, ZB), "AxePlateau_G": V(*CROCHET), "AxePlateau_D": V(-CROCHET[0], CROCHET[1], CROCHET[2]),
    "AxeOeil_G": O_C / 1000.0, "AxeOeil_D": miroir_v(O_C, -1.0) / 1000.0}
for nom, p in REPERES.items():
    B["marqueur"](nom, tuple(p))
objs = B["objets"]()


# =================================================================== FICHE (écrite tôt : tout le reste la RELIT)
def fiche():
    r5 = lambda v: [round(float(c), 6) for c in v]
    return {
        "id": ID, "nom": "Reckoning", "modele": "SheriffMesh_Reckoning", "rarete": "MYTHIC",
        "corps": list(NOIR), "crosse": list(CUIR), "detail": list(OR), "accent": list(LUMIERE),
        "reperes": {b[len("Marqueur_"):]: r5(B["pos"](o)) for b, o in sorted(objs.items()) if b.startswith("Marqueur_")},
        "convention_paupieres": "repère Blender en mètres, règle de la main droite ; 0 deg = pose modélisée (à demi ouverte) ; angle positif = OUVRE, "
                                "négatif = ferme ; pos = point + R(axe, angle) * (pos0 - point)",
        "paupieres": [{"nom": p["nom"], "point": r5(p["point"]), "axe": r5(p["axe"]), "clos_deg": round(p["clos_deg"], 2),
                       "ouvert_deg": round(p["ouvert_deg"], 2)} for p in PAUPIERES],
        "iris": 1.83,
        "iris_note": "course maximale du regard en mm (REGARD = 0.016 stud au plus), déjà permise par les jeux entre iris, globe et paupières ; "
                     "iris_axes = axes propres à chaque oeil, si le code veut un regard qui glisse dans le plan de l'oeil",
        "iris_axes": IRIS_AXES(r5),
        "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png", "rugosite": ID + "_Rugosite.png",
                     "normale": ID + "_Normale.png"}}


def IRIS_AXES(r5):
    return {c: {"arriere": r5(miroir_v(-O_U, s)), "haut": r5(miroir_v(O_V, s)), "regard": r5(miroir_v(O_N, s))}
            for c, s in (("G", 1.0), ("D", -1.0))}


F_FICHE = os.path.join(D if ETAPES == "tout" and not EN_DIRECT else APERCU_DIR, "fiche.json")
if not EN_DIRECT:
    os.makedirs(os.path.dirname(F_FICHE), exist_ok=True)
    with open(F_FICHE, "w", encoding="utf-8") as f:
        json.dump(fiche(), f, ensure_ascii=False, indent=2)
    with open(F_FICHE, encoding="utf-8") as f:
        FICHE = json.load(f)                        # on travaille avec les valeurs ÉCRITES (arrondies), pas avec les variables
else:
    FICHE = fiche()
K_STUD = 2.3 / 0.263                                # studs par mètre
OUVERTURE = [0.0, 0.24, 0.42, 0.60, 0.80, 1.0]      # AnimsReckoning.lua : ouverture de l'oeil selon les kills
PENCHE = [0.0, 2.5, 5.0, 8.0, 11.0, 15.0]           # degrés du fléau


def poser_juge(objs, x=0.5, penche=0.0, plateaux=(0.0, 0.0), regard=(0.0, 0.0), pupille=1.0):
    """Pose les pièces du Juge comme AnimsReckoning.lua. x = ouverture (0 clos, 0,5 pose modélisée, 1 grand ouvert) ;
    penche = degrés du fléau (+ = plateau gauche en bas) ; plateaux = balancement (degrés, autour de Y et de X) ;
    regard = (x, y) du code, -1..1. Renvoie une fonction qui remet tout."""
    sauve = {b: o.matrix_world.copy() for b, o in objs.items() if b.startswith(("Paupiere_", "Iris_", "Pupille_", "Fleau", "Plateau_"))}

    def tourner(b, c, M):
        objs[b].matrix_world = Matrix.Translation(c) @ M @ Matrix.Translation(-c) @ objs[b].matrix_world
    for p in FICHE["paupieres"]:
        a = p["clos_deg"] * (1 - 2 * x) if x < 0.5 else p["ouvert_deg"] * (2 * x - 1)
        tourner(p["nom"], Vector(p["point"]), Matrix.Rotation(math.radians(a), 4, Vector(p["axe"])))
    g = 0.016 / K_STUD                              # REGARD du code (0,0154 stud, marge comprise), en mètres : l'iris glisse dans le plan de son oeil
    for c in "GD":
        ax = FICHE["iris_axes"][c]
        T = Matrix.Translation(Vector(ax["arriere"]) * regard[0] * g + Vector(ax["haut"]) * regard[1] * 0.6 * g)
        objs["Iris_" + c].matrix_world = T @ objs["Iris_" + c].matrix_world
        o = objs["Pupille_" + c]
        m = B["pos"](o)
        o.matrix_world = T @ Matrix.Translation(m) @ Matrix.Scale(pupille, 4) @ Matrix.Translation(-m) @ o.matrix_world
    axe = Vector(FICHE["reperes"]["AxeFleau"])
    R = Matrix.Rotation(math.radians(penche), 4, "Y")
    tourner("Fleau", axe, R)
    for c in "GD":
        h = Vector(FICHE["reperes"]["AxePlateau_" + c])
        h2 = axe + R @ (h - axe)
        S = Matrix.Rotation(math.radians(plateaux[1]), 4, "X") @ Matrix.Rotation(math.radians(plateaux[0]), 4, "Y")
        objs["Plateau_" + c].matrix_world = Matrix.Translation(h2) @ S @ Matrix.Translation(-h) @ objs["Plateau_" + c].matrix_world

    def remettre():
        for b, m in sauve.items():
            objs[b].matrix_world = m
    return remettre


def allumer(x=0.5, serie=0):
    """lumières comme le client : iris, gouttière (tronçons 1..série), fissures (4 et 5 kills)."""
    vif = min(1.0, 0.25 * x + 0.12 * serie + 0.05)
    et, lu, vi = lin((104, 78, 40)), lin((255, 226, 168)), lin((255, 246, 224))

    def mel(f, s=1.5, seuil=0.6, k=1.8):
        a, b = min(f * s, 1.0), max(0.0, f - seuil) * k
        c = [et[i] + (lu[i] - et[i]) * a for i in range(3)]
        return [c[i] + (vi[i] - c[i]) * min(1.0, b) for i in range(3)] + [1.0]

    def neon(cle, c, force=1.0):
        b = B["bsdf"](MAT[cle])
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        b.inputs["Specular IOR Level"].default_value = 0.0
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = force
    for e in ("Iris",):
        for l in list(MAT[e].node_tree.links):
            if l.to_node == B["bsdf"](MAT[e]):
                MAT[e].node_tree.links.remove(l)
    neon("Iris", mel(vif), 1.0 + 0.35 * serie / 5)
    for i in range(1, 5):
        f = (0.62 if serie >= i else 0.05) + (0.22 if serie >= 5 else 0.0)
        o = objs["Lueur_Lame_%d" % i]
        m = o.data.materials[0]
        if m.name.startswith("RK_LueurLame") and not m.name.endswith("_%d" % i):
            m = MAT["Lame"].copy()
            m.name = "RK_LueurLame_%d" % i
            o.data.materials[0] = m
        MAT["_L%d" % i] = m
        for l in list(m.node_tree.links):
            if l.to_node == B["bsdf"](m):
                m.node_tree.links.remove(l)
        neon("_L%d" % i, mel(f, 1.4, 0.65, 2.0), 1.0 + 0.3 * serie / 5)
    objs["Lueur_Fissure"].hide_render = serie < 4
    for l in list(MAT["Fissure"].node_tree.links):
        if l.to_node == B["bsdf"](MAT["Fissure"]):
            MAT["Fissure"].node_tree.links.remove(l)
    neon("Fissure", list(lu) + [1.0], 1.0 if serie >= 5 else 0.5)


# =================================================================== CONTRÔLES
CARTOUCHES = tuple("Barillet_Cartouche_%d" % i for i in range(1, 7))
PREFIXES = ("Corps_", "Barillet", "Grue", "Chien", "Detente", "Fleau", "Plateau_", "Paupiere_", "Iris_", "Pupille_", "Lueur_")
INTERDITS = tuple(B["INTERDITS"]) + ("Epines", "Ampoule", "Grelot", "Etoile", "Lave", "Yeux", "Machoire", "Ame_", "Linceul", "Couronne",
                                     "Lotus", "Coeur")
OBLIG = (("Corps_Carcasse", "Corps_Canon", "Corps_Lame", "Corps_Moulures", "Corps_Crosse", "Corps_Socle", "Barillet", "Grue", "Chien", "Detente",
          "Fleau", "Plateau_G", "Plateau_D", "Iris_G", "Iris_D", "Pupille_G", "Pupille_D", "Lueur_Fissure") + CARTOUCHES
         + tuple("Barillet_Sceau_%d" % i for i in range(1, 7)) + tuple("Paupiere_%s_%s" % (c, h) for c in "GD" for h in "HB")
         + tuple("Lueur_Lame_%d" % i for i in range(1, 5)))
REPERES_PLUS = ("AxeFleau", "AxePlateau_G", "AxePlateau_D", "AxeOeil_G", "AxeOeil_D")
UNIS = lambda b: b.startswith(("Iris_", "Pupille_", "Lueur_"))


def verifier_rk(objs, uv=False):
    """Contrôle du contrat Reckoning."""
    err = []
    pieces = {b: o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")}
    for b in OBLIG:
        if b not in pieces:
            err.append("pièce obligatoire absente : " + b)
    for b in pieces:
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
    boite = lambda o: [f((o.matrix_world @ v.co)[i] for v in o.data.vertices) for i in range(3) for f in (min, max)]
    for b, o in pieces.items():
        if any(abs(s - 1.0) > 1e-4 for s in o.scale) or any(abs(r) > 1e-4 for r in o.rotation_euler) or o.location.length > 1e-4:
            err.append("%s : transformation non appliquée" % b)
        if not o.data.materials or any(s.material is None for s in o.material_slots):
            err.append("%s : slot de matériau vide" % b)
        if UNIS(b):
            if len(o.data.materials) != 1:
                err.append("%s : une pièce unie = UN matériau" % b)
        elif uv and not o.data.uv_layers:
            err.append("%s : pas d'UV" % b)
        zmax = boite(o)[5]
        if zmax > VISEE_Z + 1e-6 - 0.0002 and b != "Corps_Moulures":
            err.append("%s touche la ligne de mire (z max %.4f, mire %.4f)" % (b, zmax, VISEE_Z / 1000))
    hors = [v.co for v in pieces["Corps_Moulures"].data.vertices if v.co.z > VISEE_Z / 1000 - 0.0002 and abs(v.co.y - Y_CRAN / 1000) > 0.004]
    if hors:
        err.append("Corps_Moulures : %d sommets au-dessus de la ligne de mire hors de la hausse" % len(hors))
    bc = boite(pieces["Corps_Carcasse"])                      # un booléen raté vide la carcasse : on le voit ici
    if bc[1] - bc[0] < 0.045 or bc[3] - bc[2] < 0.110 or t["Corps_Carcasse"] < 2500 or not 2.0e-5 < sum(
            abs(p.area) for p in pieces["Corps_Carcasse"].data.polygons) < 1.0:
        err.append("Corps_Carcasse incomplète (%d triangles, boîte %s)" % (t["Corps_Carcasse"], ["%.3f" % v for v in bc]))
    bas_carcasse = boite(pieces["Corps_Carcasse"])[4]
    for c in "GD":
        z = boite(pieces["Plateau_" + c])[4]
        if z < bas_carcasse:
            err.append("Plateau_%s descend sous la carcasse (%.4f < %.4f)" % (c, z, bas_carcasse))
    bx = boite(pieces["Fleau"])
    if not 0.070 <= bx[1] - bx[0] <= 0.0825:
        err.append("Fleau : envergure %.1f mm (contrat 70-80)" % ((bx[1] - bx[0]) * 1000))
    bas = boite(pieces["Corps_Socle"])[4]
    if not -0.125 <= bas <= -0.105:
        err.append("bas de la crosse à %.4f (contrat -0.105 à -0.125)" % bas)
    print("VERIFICATION : %d erreur(s), %d triangles" % (len(err), tot))
    for e in err:
        print("  - " + e)
    return err


def contacts(objs, mobiles, permis=(), detail=True):
    """paires (mobile, autre) qui se traversent ; permis = couples (préfixe, préfixe) qui se touchent par construction."""
    return {p: v for p, v in paires(objs, mobiles, autres(objs, mobiles)).items()
            if not any(p.split("/")[0].startswith(a) and p.split("/")[1].startswith(b) for a, b in permis)}


GENS = lambda objs, *pre: [o for b, o in objs.items() if b.startswith(pre)]


def collisions_rk(objs):
    """Toutes les poses du jeu (contacts exacts triangle contre triangle, pièces de l'oeil et de la balance posées d'après fiche.json)."""
    lignes, total = [], [0]
    barils, grue, chiens, detentes = B["pieces_animees"](objs)

    def essai(nom, kw, juges, mobiles, permis=()):
        vus = {}
        for etat, j in juges:
            r1 = B["poser"](objs, **kw)
            r2 = poser_juge(objs, **j)
            for p, ou in contacts(objs, mobiles, permis).items():
                vus.setdefault(p, []).append("%s : %s" % (etat, ou))
            r2()
            r1()
        total[0] += len(vus)
        lignes.append("   %-34s %s" % (nom, "OK" if not vus else " ; ".join("%s (%s)" % (p, ", ".join(e[:2])) for p, e in sorted(vus.items()))))
    yeux = [("clos", dict(x=0.0)), ("demi", dict(x=0.5)), ("ouvert", dict(x=1.04))]
    for nom, a in (("maillet abattu", 0.0), ("maillet mi-course 12°", 0.21), ("maillet armé 24°", 0.42), ("maillet levé 39° (inspection)", 0.42 + 0.2618), ("maillet levé 54° (inspection)", 0.42 + 0.5236)):
        essai(nom, dict(chien=a), yeux, chiens, permis=(("Chien", "Corps_Moulures"),) if a == 0.0 else ())
    essai("détente tirée 26°", dict(detente=0.45), yeux[1:2], detentes)
    essai("détente au repos", {}, yeux[1:2], detentes)
    for a in (0, 10, 20, 30, 40, 50):
        essai("barillet tourné %d°" % a, dict(chien=0.42, barillet=math.radians(a)), yeux, barils, permis=(("Barillet", "Grue"), ("Barillet", "Barillet")))
    pl = [("plateaux %+d/%+d" % (u, v), dict(penche=p, plateaux=(u, v))) for p in (-16, 0, 16) for u in (-26, 0, 26) for v in (-26, 0, 26)]
    for a in range(5, 81, 15):
        essai("barillet basculé %d°" % a, dict(chien=0.42, ouverture=math.radians(a)), yeux, barils + grue, permis=(("Barillet", "Barillet"), ("Barillet", "Grue"), ("Grue", "Barillet")))
    essai("barillet basculé 80° + balance", dict(chien=0.42, ouverture=math.radians(80), barillet=math.radians(30)), pl, barils + grue, permis=(("Barillet", "Barillet"), ("Barillet", "Grue"), ("Grue", "Barillet")))
    essai("fléau ±16° x plateaux ±26°", dict(chien=0.42), pl, GENS(objs, "Fleau"), permis=(("Fleau", "Plateau_"),))
    essai("plateaux ±26° (deux axes)", dict(chien=0.42), pl, GENS(objs, "Plateau_"), permis=(("Plateau_", "Fleau"),))
    regards = [("x%.1f regard %+d/%+d" % (x, a, b), dict(x=x, regard=(a, b))) for x in (0.0, 0.24, 0.5, 0.8, 1.04) for a, b in ((0, 0), (1, .4), (1, -.4), (-1, .4), (-1, -.4))]
    essai("iris et pupille, regard à fond", {}, regards, GENS(objs, "Iris_", "Pupille_"), permis=(("Pupille_", "Iris_"), ("Iris_", "Pupille_")))
    essai("paupières closes / ouvertes", {}, yeux, GENS(objs, "Paupiere_"), permis=())
    return lignes, total[0]


def oeil_mesures(objs):
    """largeur de l'oeil vue par la caméra du jeu, ouverture réelle entre paupières, jeu des paupières closes."""
    cam = Vector((0.1521, 0.2695, 0.1903))
    c = O_C / 1000
    d = (cam - c).normalized()
    out = []
    P = [v.co for v in objs["Corps_Moulures"].data.vertices if (v.co - c).length < 0.0215 and v.co.x > 0.004]
    dr = d.cross(Vector((0, 0, 1))).normalized()
    L = [p.dot(dr) for p in P]
    out.append("   amande : %.1f mm de long (coin à coin), %.1f mm vue de la caméra du jeu" % (2 * 18.7, (max(L) - min(L)) * 1000))
    for x, nom in ((0.0, "clos"), (0.24, "1 kill"), (0.5, "pose modélisée"), (1.0, "5 kills")):
        r = poser_juge(objs, x)
        h = arbre([objs["Paupiere_G_H"]])
        b = arbre([objs["Paupiere_G_B"]])
        lo = max((k for k in range(-60, 61) if b.ray_cast(pt_oeil(1.0, 0.0, k, 25.0), (pt_oeil(1.0, 0.0, k, 1.0) - pt_oeil(1.0, 0.0, k, 25.0)).normalized(), 0.020)[0] is not None), default=-61)
        hi = min((k for k in range(-60, 61) if h.ray_cast(pt_oeil(1.0, 0.0, k, 25.0), (pt_oeil(1.0, 0.0, k, 1.0) - pt_oeil(1.0, 0.0, k, 25.0)).normalized(), 0.020)[0] is not None), default=61)
        out.append("   %-15s bord bas %+d°, bord haut %+d° : fente de %.1f mm" % (nom, lo, hi, max(0.0, math.radians(hi - lo - 1)) * O_R))
        r()
    return out


def garde_bras(objs, bras):
    out, mini = [], 9.0
    cas = [("Paupières (3 états)", ("Paupiere_",), [dict(x=0.0), dict(x=0.5), dict(x=1.04)], [{}]),
           ("Iris, pupilles", ("Iris_", "Pupille_"), [dict()], [{}]),
           ("Maillet (abattu, armé, levé 54°)", ("Chien",), [dict()], [dict(), dict(chien=0.42), dict(chien=0.9436)]),
           ("Balance ±16° / ±26°", ("Fleau", "Plateau_"), [dict(penche=p, plateaux=(u, v)) for p in (-16, 16) for u in (-26, 26) for v in (-26, 26)], [{}]),
           ("Barillet et grue (0 à 80°)", ("Barillet", "Grue"), [dict()], [dict(ouverture=math.radians(a)) for a in (0, 20, 40, 60, 80)]),
           ("Détente (repos, tirée)", ("Detente",), [dict()], [dict(), dict(detente=0.45)])]
    for nom, pre, juges, poses in cas:
        m = 1.0
        for j in juges:
            for kw in poses:
                r1, r2 = B["poser"](objs, **kw), poser_juge(objs, **j)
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
    """Fenêtre du cran vue de la caméra de visée : rien d'autre que le guidon au-dessus du fond du cran ; et la balance reste sous la mire."""
    out, gene = [], 0
    V_, d0 = VISEE_Z / 1000, CAM_ADS.y - Y_CRAN / 1000
    fond, demi = (Z_CRAN / 1000 - V_) / d0, 0.0025 / d0
    dg = CAM_ADS.y - Y_GUIDON / 1000
    hg = (Z_GUIDON / 1000 - V_) / dg
    out.append("   fond du cran %.4f rad, sommet du guidon %.4f rad : %.1f mm de guidon visibles dans le cran (large de 5,0 mm)" % (fond, hg, (hg - fond) * dg * 1000))
    for nom, kw, j in (("repos", dict(chien=0.42), {}), ("tir", {}, dict(x=1.0, penche=15)), ("5 kills, penché à fond", dict(chien=0.42), dict(x=1.0, penche=16, plateaux=(26, 26))),
                       ("penché à l'envers", dict(chien=0.42), dict(x=1.0, penche=-16, plateaux=(-26, -26)))):
        r1, r2 = B["poser"](objs, **kw), poser_juge(objs, **j)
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
                if b.startswith(("Fleau", "Plateau_")):
                    haut = max(haut, el)
                if el > fond + 0.0004 and az < demi and not (b == "Corps_Canon" and p.y < Y_GUIDON / 1000 + 0.017) and not (b == "Corps_Moulures" and abs(p.y * 1000 - Y_CRAN) < 4):
                    intrus[b] = max(intrus.get(b, -9.0), el)
        gene += len(intrus)
        out.append("   %-24s cran %s ; point le plus haut de la balance à %.4f rad (%s la mire)" % (
            nom, "dégagé" if not intrus else "GÊNÉ par " + ", ".join("%s (%.4f)" % x for x in sorted(intrus.items())), haut, "sous" if haut < 0 else "AU-DESSUS DE"))
        gene += haut >= 0
        r2()
        r1()
    return out, gene


def audit_dos(objs, n=110):
    """Roblox ne dessine pas le dos des faces : rayons tirés de 30 directions ; toute première face touchée DE DOS est un trou en jeu."""
    dirs = [Vector((0.42, 0.78, 0.46)), Vector((0, 1, 0.1)), Vector((0.6, 0.4, 0.3)), Vector((-0.6, 0.4, 0.3))]
    dirs += [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for e in (-0.35, 0.0, 0.45, 0.95) for a in (2 * math.pi * k / 8 + 0.2 for k in range(8))]
    tot = dos = 0
    par = {}
    for x in (0.0, 0.5, 1.0):
        r1, r2 = B["poser"](objs, chien=0.42), poser_juge(objs, x)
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
        print("=== Sheriff « Reckoning » : triangles par pièce ===")
        B["compter"](objs)
        print("\n=== Détail par sous-pièce ===")
        for (g, n), t in sorted(DETAIL.items(), key=lambda kv: (kv[0][0], -kv[1])):
            if g.startswith(("Corps_", "Barillet", "Chien", "Plateau_G")) and "Cartouche" not in g and "Sceau" not in g:
                print("   %-22s %-18s %6d" % (g, n, t))
        print("\n=== verifier_rk(objs, uv=%s) (contrat Reckoning ; budget %d-%d) ===" % (uv, BUDGET[0], BUDGET[1]))
        err = verifier_rk(objs, uv=uv)
    texte = re.sub(r"\(budget \d+-\d+\)", "(budget %d-%d)" % BUDGET, tampon.getvalue())
    print(texte)
    return err, texte


def textures_rk(objs):
    """Pièces de l'atlas : tout sauf les repères et les pièces de couleur unie."""
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and not UNIS(b)]


# =================================================================== RENDUS
def rendu_jeu(objs, fichier, serie=None, x=None, echantillons=64, **kw):
    """serie = kills de la vie (oeil, balance, lumières comme en jeu) ; x force l'ouverture de l'oeil."""
    s = serie or 0
    xx = x if x is not None else (OUVERTURE[s] if serie is not None else 0.5)
    r = poser_juge(objs, xx, PENCHE[s], pupille=1 - 0.22 * s / 5)
    allumer(xx, s)
    B["rendu_jeu"](objs, fichier, echantillons=echantillons, **kw)
    allumer(0.5, 0)
    r()


VUE_OEIL = tuple((O_C + O_N * 8.0) / 1000.0)


def rendu_vitrine(objs, dossier, plans, echantillons=96, serie=0, x=0.5, chien=0.42, resolution=(1920, 1080), prefixe="vitrine", ambiance="studio"):
    """Studio de la skill blender-armes ; « detail » = l'oeil et le maillet, « dos » = l'angle de la caméra du jeu, de près."""
    G = {"__name__": "studio"}
    exec(compile(open(B["STUDIO"], encoding="utf-8").read(), B["STUDIO"], "exec"), G)
    G["PLANS"]["detail"] = dict(dir=(0.80, 0.72, 0.42), lens=135, cadre=0.36)
    G["PLANS"]["dos"] = dict(dir=(0.52, 0.86, 0.42), lens=100, cadre=0.62)
    G["PLANS"]["ouvert"] = dict(dir=(1.0, 0.42, 0.30), lens=90, cadre=0.98)
    G["PLANS"]["bouche"] = dict(dir=(1.0, -0.9, 0.45), lens=120, cadre=0.55)
    G["PLANS"]["droite"] = dict(dir=(-1.0, -0.30, 0.25), lens=90, cadre=1.0)
    G["PLANS"]["derriere"] = dict(dir=(0.0, 1.0, 0.20), lens=120, cadre=0.5)
    G["PLANS"]["dessus2"] = dict(dir=(0.05, 0.1, 1.0), lens=100, cadre=1.0)
    G["PLANS"]["avant"] = dict(dir=(0.95, -0.10, 0.45), lens=135, cadre=0.36)
    G["PLANS"]["gorge"] = dict(dir=(0.40, 1.0, 0.75), lens=135, cadre=0.30)
    G["PLANS"]["robe"] = dict(dir=(0.35, 1.0, 0.10), lens=120, cadre=0.60)
    G["PLANS"]["face"] = dict(dir=(0.0, -1.0, 0.0), lens=120, cadre=0.55)
    r1 = B["poser"](objs, chien=chien, ouverture=math.radians(float(os.environ.get("RK_OUV", "0"))))      # RK_OUV : barillet basculé (contrôle)
    r2 = poser_juge(objs, x, PENCHE[serie], pupille=1 - 0.22 * serie / 5)
    allumer(x, serie)
    arme = [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur")]
    centre, dim = G["studio"](cibles=[o.name for o in arme], ambiance=ambiance)
    G["PLANS"]["dos"]["vise"] = tuple((Vector((0.004, 0.002, 0.044)) - centre) / dim.length)
    G["PLANS"]["derriere"]["vise"] = tuple((Vector((0.0, 0.0, 0.040)) - centre) / dim.length)
    G["PLANS"]["face"]["vise"] = tuple((Vector((0.0, 0.0, 0.040)) - centre) / dim.length)
    G["PLANS"]["bouche"]["vise"] = tuple((Vector((0.0, -0.160, 0.050)) - centre) / dim.length)
    G["PLANS"]["avant"]["vise"] = tuple((Vector((0.010, 0.008, 0.055)) - centre) / dim.length)
    G["PLANS"]["gorge"]["vise"] = tuple((Vector((0.004, 0.034, 0.046)) - centre) / dim.length)
    G["PLANS"]["robe"]["vise"] = tuple((Vector((0.0, 0.045, -0.025)) - centre) / dim.length)
    for p in plans:
        G["rendre"](dossier, plans=[p], echantillons=echantillons, prefixe=prefixe, vise_detail=VUE_OEIL if p == "detail" else None, resolution=resolution)
    G["demonter"]()
    allumer(0.5, 0)
    r2()
    r1()


CIEL_CLAIR = dict(ciel=(0.86, 0.93, 1.0), soleil=4.6)
CIEL_SOMBRE = dict(ciel=(0.16, 0.18, 0.24), soleil=1.6)
ERR, RAPPORT = controles(objs)
ETUDE, N_COL, MINI_BRAS, N_MIRE = [], 0, 9.0, 0
if not EN_DIRECT and (ETAPES in ("geo", "tout") or os.environ.get("RK_ETUDES")):
    t0 = time.time()
    L_COL, N_COL = collisions_rk(objs)
    ETUDE += ["", "=== Collisions des pièces animées (arbres BVH ; oeil et balance posés d'après fiche.json ; contacts voulus exclus : maillet abattu"
              " sur sa plaque, plateaux à leur crochet, barillet sur sa grue) ==="] + L_COL + ["   TOTAL : %d couple(s) de pièces en contact" % N_COL]
    ETUDE += ["", "=== L'oeil (contrat : 3 à 4 cm vus de derrière à gauche) ==="] + oeil_mesures(objs)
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
    ech = int(os.environ.get("RK_ECH", "24"))
    plans = os.environ.get("RK_PLANS", "jeu,ouvert,clos,ads,hero,profil,detail,dos").split(",")
    for p, kw in (("jeu", {}), ("clos", dict(serie=0)), ("ouvert", dict(serie=5)), ("ads", dict(mode="ads")), ("adsouvert", dict(serie=5, mode="ads")),
                  ("clair", CIEL_CLAIR), ("sombre", CIEL_SOMBRE)):
        if p in plans:
            rendu_jeu(objs, os.path.join(d, "vue_%s.png" % p), echantillons=ech, **kw)
    vit = [p for p in ("hero", "profil", "detail", "dos", "bouche", "droite", "derriere", "dessus2", "face", "avant", "robe", "gorge") if p in plans]
    if vit:
        rendu_vitrine(objs, d, vit, echantillons=ech, resolution=(1440, 810))
    for p, q, s in (("vouvert", "ouvert", 5), ("vdetailo", "detail", 5), ("vdoso", "dos", 5), ("vdetailc", "detail", 0), ("vdosc", "dos", 0)):
        if p in plans:
            rendu_vitrine(objs, d, [q], echantillons=ech, serie=s, x=OUVERTURE[s], resolution=(1440, 810), prefixe="k%d" % s)
    if "faces" in plans:
        g_ = Graphe("RK_Faces2")
        geo = g_.nd("ShaderNodeNewGeometry")
        g_.b.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1)
        g_.b.inputs["Emission Color"].default_value = (1, 0, 1, 1)
        g_.l.new(geo.outputs["Backfacing"], g_.b.inputs["Emission Strength"])
        g_.b.inputs["Roughness"].default_value = 0.9
        SCENE.view_layers[0].material_override = g_.m
        rendu_vitrine(objs, d, ["hero", "dos", "bouche", "droite", "face"], echantillons=6, serie=5, x=0.3, resolution=(960, 540), prefixe="faces")
        SCENE.view_layers[0].material_override = None
    if "meca" in plans:
        B["rendu_planche_mecanique"](objs, d, echantillons=10)
    print("APERCU : %s (%.1f s)" % (d, time.time() - T0))


def nettoyer_attributs(objs):
    for o in objs.values():
        if o.type == "MESH":
            for nom in ("pu", "pv", "pf", "ile", "sl", "an"):
                a = o.data.attributes.get(nom)
                if a is not None:
                    o.data.attributes.remove(a)


def appliquer_cuit(objs):
    m = CS["mat_cuit"]("RK_Cuit", D, ID)
    for o in textures_rk(objs):
        o.data.materials.clear()
        o.data.materials.append(m)
        for poly in o.data.polygons:
            poly.material_index = 0


def tous_les_rendus():
    R = lambda n, *a, **k: rendu_jeu(objs, os.path.join(REN, n), *a, **k)
    R("vue_jeu.png")
    R("vue_jeu_clos.png", serie=0)
    R("vue_jeu_ouvert.png", serie=5)
    R("vue_ads.png", mode="ads")
    R("vue_ads_ouvert.png", serie=5, mode="ads")
    R("vue_jeu_clair.png", **CIEL_CLAIR)
    R("vue_jeu_sombre.png", **CIEL_SOMBRE)
    B["rendu_planche_mecanique"](objs, REN)
    rendu_vitrine(objs, REN, ["hero", "profil", "detail", "dos"])
    rendu_vitrine(objs, REN, ["ouvert"], serie=5, x=1.0)


F_BLEND = os.path.join(D, "Reckoning_Sheriff.blend")
if EN_DIRECT:
    B["montrer"](Vector((0.0, -0.08, 0.005)), 0.52)
    rafraichir()
elif ETAPES == "apercu":
    apercus()
elif ETAPES == "tout":
    assert not ERR and not N_COL and not N_MIRE and MINI_BRAS >= 0.005, "le modèle ne respecte pas le contrat (voir plus haut)"
    uv_atlas(objs)
    neutraliser_uv(objs)
    ERR, RAPPORT = controles(objs, uv=True)
    assert not ERR
    CS["cuire"](objs, D, ID, res=2048, cibles=textures_rk(objs))
    galbe_dense(objs)
    combler_fond(objs, D)
    appliquer_cuit(objs)
    allumer(0.5, 0)
    nettoyer_attributs(objs)
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write("SIX SHOTS — Sheriff « Reckoning » : triangles, contrat, collisions, oeil, bras, visée\n\n")
        f.write(RAPPORT)
        f.write("\n".join(ETUDE) + "\n")
    bpy.ops.wm.save_as_mainfile(filepath=F_BLEND, copy=True, relative_remap=True)
    if os.environ.get("RK_RENDUS", "1") != "0":
        tous_les_rendus()
    print("TOUT : %.1f s" % (time.time() - T0))
