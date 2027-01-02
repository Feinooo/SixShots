# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA : LES CONTRÔLES (appelés par build : étapes « modele » ou « fiche »). Écrit triangles.txt et fiche.json.
  triangles et budget ; maillages fermés, sans face double ni normale retournée ; noms interdits ; UV dans l'atlas ;
  collisions (barillet, grue 0 à 80, chien, détente, griffe 0 à 100) ; ligne de mire ; garde au bras du jeu.
"""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import formes_andromeda as F
ICI = os.path.dirname(os.path.abspath(__file__))
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
GRIFFE = list(range(0, int(F.COURSE_GRIFFE) + 1, 5))
INTERDITS = ("Aile Shroud Wing Crystal Reservoir Eau_ Neon Verre Teinte Reflet Eclat Poli Clair Compteur Bordure Bordeaux Rouge Noir Fonce Acier Crosse_ Trigger Crane Handle Bras Interne Flux Piston Pompe Epines Ampoule "
             "Grelot Etoile Lave Yeux Ame_ Linceul Couronne Lotus Coeur Iris Membrane Nervure Hublot Aiguille Sabord Vitrail Silex Doublon Halo Serum Facette Lueur_Foyer Voilure Poisson Machoire Oeil Nageoire Roue Bielle Coulisse Manche_").split()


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
        ouv = ~np.isin(k, r)
        ouvertes, mal = int(ouv.sum()), int((nb > 1).sum())
        doubles = len(f) - len(np.unique(np.sort(f, 1), axis=0))
        aire = np.linalg.norm(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), axis=1) / 2
        sv = np.einsum("ij,ij->i", p[f[:, 0]], np.cross(p[f[:, 1]], p[f[:, 2]])) / 6
        neg = sum(1 for v in np.unique(g["vol"]) if sv[g["vol"] == v].sum() <= 0)
        nul = int((aire < 1e-5).sum())
        hors = int(((g["uv"] < 0) | (g["uv"] > 1)).any(axis=(1, 2)).sum())
        q = ouvertes + mal + doubles + neg + nul + hors
        err += q
        ou = ""
        if ouvertes:
            i = np.nonzero(ouv)[0][0] % len(f)
            ou = " (ex. %s vers %s)" % (g["pl"][i], np.round(p[f[i]].mean(0), 1))
        out.append("   %-22s %6d triangles%s" % (n, len(f), "" if not q else "   ouvertes %d%s, sens %d, doubles %d, volumes négatifs %d, nulles %d, hors atlas %d" % (ouvertes, ou, mal, doubles, neg, nul, hors)))
    return out, err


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
    bar = ["Barillet"] + B.CARTOUCHES
    CAS = [("barillet, un cran (0 à 60° par 3°)", bar, [dict(barillet=a) for a in range(0, 61, 3)]),
           ("barillet et grue sortis (0 à 80° par 4°)", bar + ["Grue"], [dict(ouverture=a) for a in range(0, 81, 4)]),
           ("barillet ouvert, un tour (80°)", bar, [dict(ouverture=80, barillet=a) for a in range(0, 360, 10)]),
           ("chien (0 abattu, 24 armé, 29)", ["Chien"], [dict(chien=a) for a in (0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 29)]),
           ("détente (0 à 26°)", ["Detente"], [dict(detente=a) for a in range(0, 27, 2)]),
           ("griffe (0 à %d° par 5°)" % F.COURSE_GRIFFE, ["Griffe"], [dict(griffe=a) for a in GRIFFE]),
           ("griffe, barillet sorti (0, 40, 80°)", ["Griffe"], [dict(griffe=a, ouverture=o) for o in (0, 40, 80) for a in GRIFFE[::2]])]
    out, total = [], 0
    for nom, mob, poses in CAS:
        T = {}
        for p in poses:
            for k, (n, c) in S.chocs(mob, p).items():
                a, b = k.split(" / ")
                if a.startswith("Barillet") and b.startswith("Barillet"):      # les cartouches sont dans leurs chambres
                    continue
                if k not in T or n > T[k][0]:
                    T[k] = (n, c, p)
        total += len(T)
        out.append("   %-46s %s" % (nom, "aucune" if not T else "; ".join("%s : %d triangles vers (%.0f, %.0f, %.0f) à %s" % (k, n, *c, p) for k, (n, c, p) in T.items())))
    # le jeu de la griffe entre les joues, et ce qui dépasse quand elle est ouverte
    G = B.GEO["Griffe"]["pos"]
    out.append("   griffe : épaisse de %.2f mm entre les joues écartées de %.2f (jeu %.2f de chaque côté)" % (np.ptp(G[:, 0]), 2 * F.X_GARDE[0], F.X_GARDE[0] - np.ptp(G[:, 0]) / 2))
    for a in (0, 50, F.COURSE_GRIFFE):
        v = S.arbre("Griffe", B.matrices(griffe=a)["Griffe"])[3] * 1000
        o = {n: S.arbre(n, Matrix.Identity(4))[0] for n in ("Corps_Canon", "Detente")}
        d = {n: min(t.find_nearest(Vector(p / 1000))[3] for p in v) * 1000 for n, t in o.items()}
        out.append("   griffe à %3d° : Y %.0f à %.0f, Z %.0f à %.0f ; à %.1f mm du canon, %.1f mm de la détente" % (a, v[:, 1].min(), v[:, 1].max(), v[:, 2].min(), v[:, 2].max(), d["Corps_Canon"], d["Detente"]))
    return out, total, S


def mire(B, S):
    """rien d'autre que le guidon au-dessus de la ligne de mire moins 0,7 pour |X| < 12 ; dans le berceau : rien que le guidon"""
    out, err = [], 0
    oz, oy = F.VISEE[2], 336.7
    for nom, p in (("repos (chien armé)", dict(chien=24)), ("tir (chien abattu)", dict(chien=0)), ("chien armé + 5°", dict(chien=29))):
        M = B.matrices(**p)
        h, gene = {}, {}
        fond = (F.Z_CRAN - oz) / (oy - 12.7)
        for n in B.PIECES:
            v = S.arbre(n, M[n])[3] * 1000
            if n == "Corps_Canon":
                v = v[v[:, 1] > -183]
            k = np.abs(v[:, 0]) < 12
            if k.any():
                h[n] = float(v[k, 2].max())
            d = oy - v[:, 1]
            el, az = (v[:, 2] - oz) / d, np.abs(v[:, 0]) / d
            k = (az < 1.6 / (oy - 12.7)) & (el > fond + 0.0012)
            if k.any():
                gene[n] = float(((el[k] - fond) * 320).max())
        q = {n: z for n, z in h.items() if z > oz - 0.7}
        err += len(q) + len(gene)
        out.append("   %-20s plus haut point hors guidon %.1f ; %s ; dans le berceau : %s" % (nom, max(h.values()), "rien au-dessus de %.1f" % (oz - 0.7) if not q else str(q), "dégagé" if not gene else str(gene)))
    v = B.GEO["Corps_Canon"]["pos"]
    g = v[v[:, 2] > oz - 1]
    out.append("   guidon : sommet Z %.2f, large de %.1f ; berceau : fond Z %.1f, jour de %.1f mm en haut" % (v[:, 2].max(), np.ptp(g[:, 0]), F.Z_CRAN, 12.6))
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
                            ("Détente", ["Detente"], [{}, dict(detente=26)]), ("Griffe (0 à 100°)", ["Griffe"], [dict(griffe=a) for a in (0, 50, 100)]), ("Carcasse (au-dessus de Z 15)", ["Corps_Carcasse"], [{}]), ("Anneau de crosse", ["Corps_Anneau"], [{}])):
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
        if "crosse" not in nom:
            mini = min(mini, m)
        out.append("   %-42s %.1f mm" % (nom, m))
    return out, mini


def fiche(B):
    m = lambda p: [round(float(c) / 1000, 6) for c in p]
    u = lambda p: [round(float(c), 6) for c in p]
    R = lambda p, axe, a, b, pose=0, **k: dict(pieces=p, point=m(k.pop("point")), axe=u(axe), min_deg=a, max_deg=b, pose_deg=pose, **k)
    bar = ["Barillet"] + B.CARTOUCHES
    fil = [m((0, *p)) for p in F.griffe(np.linspace(F.Kn.S_NOTCH, 1.0, 13))[0]]
    tourne = lambda p, a: [p[0], round(F.AXE_GRIFFE[1] / 1000 + (p[1] - F.AXE_GRIFFE[1] / 1000) * math.cos(a) - (p[2] - F.AXE_GRIFFE[2] / 1000) * math.sin(a), 6), round(F.AXE_GRIFFE[2] / 1000 + (p[1] - F.AXE_GRIFFE[1] / 1000) * math.sin(a) + (p[2] - F.AXE_GRIFFE[2] / 1000) * math.cos(a), 6)]
    piv = [R(["Chien"], [1, 0, 0], -F.COURSE_CHIEN, 0, 0, point=F.AXE_CHIEN, marqueur="Marqueur_AxeChien", note="modelé abattu ; armé = -24° (soit -0,42 rad) autour de +X"),
           R(["Detente"], [1, 0, 0], 0, F.COURSE_DETENTE, 0, point=F.AXE_DETENTE, marqueur="Marqueur_AxeDetente", note="tirée = +26°"),
           R(bar, [0, 1, 0], -360, 360, 0, point=F.CENTRE, marqueur="Marqueur_Centre", note="un cran = 60°"),
           R(bar + ["Grue"], [0, 1, 0], 0, 80, 0, point=F.AXE_GRUE, marqueur="Marqueur_AxeGrue", note="barillet sorti vers le flanc gauche = +80°"),
           R(["Griffe"], [1, 0, 0], 0, F.COURSE_GRIFFE, 0, point=F.AXE_GRIFFE, marqueur="Marqueur_AxeGriffe", note="0° = repliée sous le canon, tranchant vers le haut ; l'angle + l'ouvre vers le bas et l'avant ; 100° = butée, pointe vers le bas, tranchant vers l'avant. Libre sur toute la course, barillet fermé ou sorti"),
           R(["(tout le revolver)"], [1, 0, 0], -360, 360, 0, point=(0, *F.ANNEAU_C), marqueur="Marqueur_AxeAnneau", tour_complet=True, note="l'arme entière tourne autour de l'anneau de crosse, comme le karambit ; angle + = le canon descend")]
    h = lambda *c: list(c)
    d = dict(id="Andromeda", nom="ANDROMEDA", modele="SheriffMesh_Andromeda", rarete="MYTHIC", corps=h(44, 44, 48), crosse=h(40, 40, 44), detail=h(190, 194, 202), accent=h(150, 110, 240),
             repere="Blender, mètres, +X = flanc gauche, -Y = avant, +Z = haut ; angles main droite",
             reperes={k: m(v) for k, v in sorted(B.REPERES.items())}, pivots=piv,
             griffe=dict(fil=fil, pointe=fil[-1], pointe_ouverte=tourne(fil[-1], math.radians(F.COURSE_GRIFFE)), note="le tranchant à 0°, du talon à la pointe (traînées, étincelles)"),
             anneau=dict(centre=m((0, *F.ANNEAU_C)), rayon_trou_m=round(min(F.R_TROU) / 1000, 5), rayon_exterieur_m=round(F.R_ANNEAU / 1000, 5), demi_epaisseur_m=F.E_ANNEAU / 1000, piece="Corps_Anneau", note="pièce séparée, pour l'allumer seule à l'élimination 4"),
             emissif=dict(carte="Andromeda_Emissif.png : en couleurs, sur fond noir. Andromeda_Emissif_Gris.png : le même en masque gris, si la teinte doit venir d'EmissiveTint (Roblox multiplie alors par la carte de couleur).",
                          pieces={"Corps_Canon": 1.0, "Griffe": 1.0, "Barillet": 1.0, "Corps_Anneau": 1.0, "Corps_Carcasse": 0.6, "Corps_Crosse": 0.4}),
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
    z = [np.concatenate([B.GEO[n]["pos"] for n in ("Corps_Crosse", "Corps_Anneau")])]
    T = ["SIX SHOTS, Sheriff ANDROMEDA : triangles et contrôles", ""] + L + ["   %-22s %6d triangles, %d pièces (budget 14 000 à 20 000 ; plus grosse : %s, %d, limite 9 500)" % ("TOTAL", tri, len(B.PIECES), gros, len(B.GEO[gros]["faces"])), "",
         "Maillages (arêtes ouvertes, sens, faces doubles ou nulles, volumes retournés, UV hors atlas) : %d erreur" % err,
         "Noms interdits : %s" % (noms or "aucun"),
         "Encombrement (mm) : X %.1f à %.1f, Y %.1f à %.1f, Z %.1f à %.1f ; bas de l'anneau Z %.1f, arrière Y %.1f" % (*[v for i in range(3) for v in (V[:, i].min(), V[:, i].max())], z[0][:, 2].min(), z[0][:, 1].max()),
         "", "Collisions (paires de pièces qui se touchent) : %d" % nc] + col + \
        ["", "Ligne de mire (guidon et œil à Z %.1f) : %d erreur" % (F.VISEE[2], em)] + mi + ["", "Garde au bras (au moins 5 mm pour les pièces mobiles) :"] + br + [""]
    open(os.path.join(ICI, "triangles.txt"), "w", encoding="utf-8").write("\n".join(T))
    print("\n".join(T), flush=True)
