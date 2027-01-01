# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff LAST TRAIN : LES CONTRÔLES (appelés par build : étapes « modele » ou « fiche »). Écrit triangles.txt et fiche.json.
  triangles et budget ; maillages fermés, sans face double ni normale retournée ; repères ; noms interdits ; UV dans l'atlas ;
  collisions (train de roues tous les 5 degrés, barillet, grue 0 à 80, chien, détente) ; ligne de mire ; garde au bras du jeu.
"""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import formes_sheriff as F
ICI = os.path.dirname(os.path.abspath(__file__))
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
INTERDITS = ("Aile Shroud Wing Crystal Reservoir Eau_ Neon Verre Teinte Reflet Eclat Poli Clair Compteur Bordure Bordeaux Rouge Noir Fonce Acier Crosse_ Trigger Crane Handle Bras Interne Flux Piston Pompe Epines Ampoule "
             "Grelot Etoile Lave Yeux Ame_ Linceul Couronne Lotus Coeur Iris Membrane Nervure Hublot Aiguille Sabord Vitrail Silex Doublon Halo Serum Facette").split()


def maillages(B):
    """-> (lignes, erreurs) : chaque arête sert deux fois, une par sens ; volume positif ; pas de face double ni nulle"""
    out, err = [], 0
    for n in B.PIECES:
        g = B.GEO[n]
        f, p = g["faces"], g["pos"]
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
        k = e[:, 0].astype(np.int64) * 10 ** 6 + e[:, 1]
        r = e[:, 1].astype(np.int64) * 10 ** 6 + e[:, 0]
        uniq, nb = np.unique(k, return_counts=True)
        ouvertes, mal = int((~np.isin(k, r)).sum()), int((nb > 1).sum())
        doubles = len(f) - len(np.unique(np.sort(f, 1), axis=0))
        aire = np.linalg.norm(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), axis=1) / 2
        sv = np.einsum("ij,ij->i", p[f[:, 0]], np.cross(p[f[:, 1]], p[f[:, 2]])) / 6
        neg = sum(1 for v in np.unique(g["vol"]) if sv[g["vol"] == v].sum() <= 0)
        nul = int((aire < 1e-5).sum())
        uv = g["uv"]
        hors = 0 if n in B.FEUX else int(((uv < 0) | (uv > 1)).any(axis=(1, 2)).sum())
        q = ouvertes + mal + doubles + neg + nul + hors
        err += q
        out.append("   %-22s %6d triangles%s" % (n, len(f), "" if not q else "   ouvertes %d, sens %d, doubles %d, volumes négatifs %d, nulles %d, hors atlas %d" % (ouvertes, mal, doubles, neg, nul, hors)))
    return out, err


def arbres(B):
    return {n: BVHTree.FromPolygons([Vector(v) / 1000 for v in B.GEO[n]["pos"]], [tuple(map(int, t)) for t in B.GEO[n]["faces"]], epsilon=0.0) for n in B.PIECES}


class Scene:
    def __init__(s, B):
        s.B = B
        s.V = {n: B.GEO[n]["pos"] / 1000 for n in B.PIECES}
        s.T = {n: [tuple(map(int, t)) for t in B.GEO[n]["faces"]] for n in B.PIECES}
        s.cache = {}

    def arbre(s, n, m):
        k = (n,) + tuple(round(v, 7) for r in m for v in r)
        if k not in s.cache:
            if len(s.cache) > 600:
                s.cache.clear()
            R, t = np.array(m.to_3x3()), np.array(m.translation)
            v = s.V[n] @ R.T + t
            s.cache[k] = (BVHTree.FromPolygons(v.tolist(), s.T[n], epsilon=0.0), v.min(0), v.max(0), v)
        return s.cache[k]

    def chocs(s, mobiles, pose, autres=None):
        M = s.B.matrices(**pose)
        out = {}
        for a in mobiles:
            ta, a0, a1, va = s.arbre(a, M[a])
            for b in autres or s.B.PIECES:
                if b == a or (b in mobiles and b < a):
                    continue
                tb, b0, b1, _ = s.arbre(b, M[b])
                if (a0 > b1).any() or (b0 > a1).any():
                    continue
                L = ta.overlap(tb)
                if L:
                    c = np.mean([va[list(s.T[a][i])].mean(0) for i, _ in L], 0) * 1000
                    out[a + " / " + b] = (len(L), c)
        return out


def collisions(B):
    S = Scene(B)
    train = B.ROUES + B.BIELLES
    bar = ["Barillet"] + B.CARTOUCHES
    CAS = [("train de roues, tour complet par pas de 5°", train, [dict(roues=a) for a in range(0, 360, 5)]),
           ("barillet, un cran (0 à 60° par 3°)", bar, [dict(barillet=a) for a in range(0, 61, 3)]),
           ("barillet et grue sortis (0 à 80° par 4°)", bar + ["Grue"], [dict(ouverture=a, roues=r) for r in (0, 50, 100, 150) for a in range(0, 81, 4)]),
           ("barillet ouvert, un tour (80°)", bar, [dict(ouverture=80, barillet=a) for a in range(0, 360, 10)]),
           ("chien (0 abattu, 24 armé, 29)", ["Chien"], [dict(chien=a) for a in (0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 29)]),
           ("détente (0 à 26°)", ["Detente"], [dict(detente=a) for a in range(0, 27, 2)])]
    out, total = [], 0
    dedans = {("Barillet", "Barillet_Cartouche")}
    for nom, mob, poses in CAS:
        T = {}
        for p in poses:
            for k, (n, c) in S.chocs(mob, p).items():
                a, b = k.split(" / ")
                if a.startswith("Barillet") and b.startswith("Barillet"):
                    if "barillet, un cran" not in nom:
                        continue
                if k not in T or n > T[k][0]:
                    T[k] = (n, c, p)
        total += len(T)
        out.append("   %-46s %s" % (nom, "aucune" if not T else "; ".join("%s : %d triangles vers (%.0f, %.0f, %.0f) à %s" % (k, n, *c, p) for k, (n, c, p) in T.items())))
    return out, total, S


def ecarts(B, S):
    """plus petite distance entre le train et le reste, en mm"""
    out = []
    for c in "GD":
        m = {}
        mob = [n for n in B.ROUES + B.BIELLES if "_%s" % c in n]
        fixe = B.FIXES
        for a in range(0, 360, 15):
            M = B.matrices(roues=a)
            for n in mob:
                va = S.arbre(n, M[n])[3]
                for f in fixe:
                    t, b0, b1, _ = S.arbre(f, M[f])
                    for v in va[((va > b0 - 0.003) & (va < b1 + 0.003)).all(1)]:
                        h = t.find_nearest(Vector(v), 0.003)
                        if h[0] is not None and h[3] * 1000 < m.get(f, (9,))[0]:
                            m[f] = (h[3] * 1000, n, a)
        out.append("   flanc %s : %s" % (c, "; ".join("%s à %.2f mm de %s (%d°)" % (v[1], v[0], k, v[2]) for k, v in m.items())))
    return out


def mire(B, S):
    """rien d'autre que le guidon au-dessus de Z 93,5 pour |X| < 12 ; jour du cran ; vu de la caméra de visée"""
    out, err = [], 0
    for nom, p in (("repos (chien armé)", dict(chien=24)), ("tir (chien abattu)", dict(chien=0)), ("chien armé + 5°", dict(chien=29))):
        M = B.matrices(**p)
        h = {}
        for n in B.PIECES:
            v = S.arbre(n, M[n])[3] * 1000
            k = np.abs(v[:, 0]) < 12
            if k.any():
                h[n] = float(v[k, 2].max())
        q = {n: z for n, z in h.items() if z > 93.5 and n != "Corps_Cheminee"}
        err += len(q)
        # dans le cran, vu de l'oeil (Y 336,7 ; Z 94,2) : qui dépasse le fond du cran ?
        oy, oz = 336.7, 94.2
        fond = (F.Z_CRAN - oz) / (oy - 3.5)
        gene = {}
        for n in B.PIECES:
            v = S.arbre(n, M[n])[3] * 1000
            d = oy - v[:, 1]
            el, az = (v[:, 2] - oz) / d, np.abs(v[:, 0]) / d
            k = (az < 2.5 / (oy - 3.5)) & (el > fond + 0.0006)
            if k.any() and n != "Corps_Cheminee" and not (n == "Corps_Carcasse"):
                gene[n] = float(((el[k] - fond) * 300).max())
        err += len(gene)
        out.append("   %-20s plus haut point hors guidon %.1f ; %s ; dans le cran : %s" % (nom, max(z for n, z in h.items() if n != "Corps_Cheminee"), "rien au-dessus de 93,5" if not q else str(q), "dégagé" if not gene else str(gene)))
    v = B.GEO["Corps_Cheminee"]["pos"]
    g = v[v[:, 2] > 93.0]
    out.append("   guidon : sommet Z %.2f, large de %.1f ; tête de cheminée %.1f ; cran : fond Z %.1f, jour de %.1f mm entre les voûtes" % (v[:, 2].max(), np.ptp(g[:, 0]), v[(np.abs(v[:, 0]) > 3)][:, 2].max(), F.Z_CRAN, 2 * F.TOIT_X[0]))
    return out, err


def bras(B, S):
    """distance à la peau du bras du jeu (Bras.fbx), posée comme dans rendu_jeu"""
    P = os.path.join(BL, "skins_basiques", "commun_basique.py")
    C = {"__name__": "commun_basique"}
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), C)
    src = open(os.path.join(BL, "pirate", "sheriff", "outils_pirate.py"), encoding="utf-8").read()
    a, b = src.index("def bras_jeu(objs):"), src.index("def facteur_ilot")
    C.setdefault("RACINE", BL)
    E = dict(os=os, bpy=bpy, Vector=Vector, Matrix=Matrix, BVHTree=BVHTree, EN_DIRECT=False, B=C)
    exec(src[a:b], E)
    objs = {o.name: o for o in bpy.data.objects if o.name.startswith("Marqueur_")}
    t = E["bras_jeu"](objs)
    if t is None:
        return ["   Bras.fbx introuvable : garde non mesurée"], 99
    out, mini = [], 99
    for nom, pre, poses in (("Chien (0 à 29°)", ["Chien"], [dict(chien=a) for a in (0, 12, 24, 29)]), ("Barillet et grue (0 à 80°)", ["Barillet", "Grue"] + B.CARTOUCHES, [dict(ouverture=a) for a in (0, 20, 40, 60, 80)]),
                            ("Détente", ["Detente"], [{}, dict(detente=26)]), ("Cabine et carcasse (au-dessus de Z 15)", ["Corps_Carcasse"], [{}]), ("Roues, bielles", B.ROUES + B.BIELLES, [{}])):
        m = 99
        for p in poses:
            M = B.matrices(**p)
            for n in pre:
                v = S.arbre(n, M[n])[3]
                if n == "Corps_Carcasse":
                    v = v[v[:, 2] > 0.015]
                for q in v:
                    h = t.find_nearest(Vector(q))
                    if h[0] is not None:
                        m = min(m, 1000 * h[3] * (-1 if (Vector(q) - h[0]).dot(h[1]) < 0 else 1))
        mini = min(mini, m)
        out.append("   %-42s %.1f mm" % (nom, m))
    return out, mini


def fiche(B):
    m = lambda p: [round(float(c) / 1000, 6) for c in p]
    R = lambda p, axe, a, b, pose=0, **k: dict(pieces=p, point=m(k.pop("point")), axe=axe, min_deg=a, max_deg=b, pose_deg=pose, **k)
    bar = ["Barillet"] + B.CARTOUCHES
    piv = [R(["Chien"], [1, 0, 0], -F.COURSE_CHIEN, 0, 0, point=F.AXE_CHIEN, note="modelé abattu ; armé = -24° (soit -0,42 rad) autour de +X"),
           R(["Detente"], [1, 0, 0], 0, F.COURSE_DETENTE, 0, point=F.AXE_DETENTE, note="tirée = +26°"),
           R(bar, [0, 1, 0], -360, 360, 0, point=F.CENTRE, note="un cran = 60°"),
           R(bar + ["Grue"], [0, 1, 0], 0, 80, 0, point=F.AXE_GRUE, note="barillet sorti vers le flanc gauche = +80°")]
    for c, s in (("G", 1), ("D", -1)):
        for i, (y, z) in enumerate(F.ROUES):
            piv.append(R(["Roue_%s_%d" % (c, i + 1)], [1, 0, 0], 0, 360, 0, point=(s * sum(F.X_ROUE) / 2, y, z), tour_complet=True,
                         rapport=1.0 if i < 2 else round(F.R_ROUE / F.R_PORT, 5), marqueur="Marqueur_AxeRoue_%s_%d" % (c, i + 1)))
    biel = dict(
        explication=[
            "t = angle du train en degrés depuis la pose modélisée ; t croissant = marche avant (rotation main droite autour de +X). Tout est exact, une seule variable par flanc : a = angle_repos_deg + t.",
            "maneton(a) = (0, R cos a, R sin a), à ajouter au centre d'une roue ; l'angle part de +Y (la main) et monte vers +Z.",
            "Roue_*_1 et _2 : rotation t autour de leur axe. Roue_*_3 (porteuse) : rotation t x rapport.",
            "Bielle_* (accouplement) : TRANSLATION pure de maneton(a) - maneton(angle_repos_deg), sans rotation.",
            "Coulisse_* : translation en Y de y_coulisse(a) - y_coulisse(angle_repos_deg), avec y_coulisse(a) = Y_roue2 + R cos a - racine(L² - (R sin a)²).",
            "BielleAv_* (motrice) : translation maneton(a) - maneton(repos), puis rotation autour de +X, au maneton, de inclinaison(a) - inclinaison(repos), avec inclinaison(a) = arcsin(R sin a / L).",
            "Les deux flancs sont décalés de 90°, comme sur une vraie locomotive."],
        rayon_maneton_m=F.R_MANETON / 1000, longueur_bielle_motrice_m=F.L_BIELLE_AV / 1000, entraxe_accouplement_m=(F.ROUES[0][0] - F.ROUES[1][0]) / 1000,
        rayon_roue_motrice_m=F.R_ROUE / 1000, rayon_roue_porteuse_m=F.R_PORT / 1000, rapport_porteuse=round(F.R_ROUE / F.R_PORT, 5), course_coulisse_m=round(2 * F.R_MANETON / 1000, 5), flancs={})
    for c, a0, s in (("G", F.A0_G, 1), ("D", F.A0_D, -1)):
        a = math.radians(a0)
        mx, my, mz = s * (F.X_MOT[0] + F.X_MOT[1]) / 2, F.R_MANETON * math.cos(a), F.R_MANETON * math.sin(a)
        biel["flancs"][c] = dict(
            angle_repos_deg=a0, bielle="Bielle_" + c, bielle_motrice="BielleAv_" + c, coulisse="Coulisse_" + c, roue_motrice="Roue_%s_2" % c,
            centre_roue_1=m((s * 17.5, *F.ROUES[0])), centre_roue_2=m((s * 17.5, *F.ROUES[1])), centre_roue_3=m((s * 17.5, *F.ROUES[2])),
            maneton_1_au_repos=m((s * 22.05, F.ROUES[0][0] + my, F.ROUES[0][1] + mz)), maneton_2_au_repos=m((mx, F.ROUES[1][0] + my, F.ROUES[1][1] + mz)),
            axe_coulisse_au_repos=m((mx, F.y_coulisse(a0), F.Z_ROUE)), inclinaison_bielle_motrice_au_repos_deg=round(F.a_bielle(a0), 4),
            table_y_coulisse_m={str(t): round(F.y_coulisse(a0 + t) / 1000, 6) for t in range(0, 360, 60)})
    h = lambda *c: list(c)
    d = dict(id="LastTrain", nom="LAST TRAIN", modele="SheriffMesh_LastTrain", rarete="MYTHIC", corps=h(72, 82, 102), crosse=h(88, 48, 30), detail=h(216, 160, 70), accent=h(235, 128, 34),
             repere="Blender, mètres, +X = flanc gauche, -Y = avant, +Z = haut ; angles main droite",
             reperes={k: m(v) for k, v in sorted(B.REPERES.items())}, pivots=piv, bielles=biel,
             foyer=dict(pieces=B.FEUX, teinte_emissive=h(235, 96, 24), carte_emissive="LastTrain_Emissif.png : masque gris, comme celui du couteau (sur Corps_Carcasse, EmissiveTint = teinte_emissive, EmissiveStrength = reflet)",
                        serie=[dict(kills=i, couleur=list(c), reflet=r, tours_par_seconde=t) for i, c, r, t in ((0, (70, 16, 6), 0, 0), (1, (124, 30, 10), 0.10, 0.3), (2, (168, 46, 12), 0.20, 0.6), (3, (204, 70, 16), 0.32, 1.0),
                                                                                                                 (4, (224, 98, 22), 0.42, 1.5), (5, (235, 128, 34), 0.55, 2.2))]),
             fumee=dict(point=m((0, F.Y_CHEM, F.Z_CHEM)), direction=[0, 0, 1], rayon_m=0.0068), rail=dict(points=[m((0, F.RAIL_Y[0], F.RAIL_Z[1])), m((0, F.RAIL_Y[1], F.RAIL_Z[1]))]),
             triangles={n: int(len(B.GEO[n]["faces"])) for n in B.PIECES})
    json.dump(d, open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def tout(B, O):
    fiche(B)
    L, err = maillages(B)
    tri = sum(len(B.GEO[n]["faces"]) for n in B.PIECES)
    gros = max(B.PIECES, key=lambda n: len(B.GEO[n]["faces"]))
    noms = [(n, i) for n in B.PIECES for i in INTERDITS if i in n]
    col, nc, S = collisions(B)
    mi, em = mire(B, S)
    br, garde = bras(B, S)
    V = np.concatenate([B.GEO[n]["pos"] for n in B.PIECES])
    z = [B.GEO["Corps_Crosse"]["pos"]]
    T = ["SIX SHOTS, Sheriff LAST TRAIN : triangles et contrôles", ""] + L + ["   %-22s %6d triangles, %d pièces (budget 14 000 à 20 000 ; plus grosse : %s, %d, limite 9 500)" % ("TOTAL", tri, len(B.PIECES), gros, len(B.GEO[gros]["faces"])), "",
         "Maillages (arêtes ouvertes, sens, faces doubles ou nulles, volumes retournés, UV hors atlas) : %d erreur" % err,
         "Noms interdits : %s" % (noms or "aucun"),
         "Encombrement (mm) : X %.1f à %.1f, Y %.1f à %.1f, Z %.1f à %.1f ; bas de la crosse Z %.1f, arrière Y %.1f" % (*[v for i in range(3) for v in (V[:, i].min(), V[:, i].max())], z[0][:, 2].min(), z[0][:, 1].max()),
         "", "Collisions (paires de pièces qui se touchent) : %d" % nc] + col + ["", "Plus petit jeu entre le train et les pièces fixes :"] + ecarts(B, S) + \
        ["", "Ligne de mire (guidon et œil à Z 94,2) : %d erreur" % em] + mi + ["", "Garde au bras (au moins 5 mm pour les pièces mobiles) :"] + br + [""]
    open(os.path.join(ICI, "triangles.txt"), "w", encoding="utf-8").write("\n".join(T))
    print("\n".join(T), flush=True)
