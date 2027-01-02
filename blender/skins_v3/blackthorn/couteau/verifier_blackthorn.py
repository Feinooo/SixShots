# -*- coding: utf-8 -*-
"""BLACKTHORN : les preuves (appelé par build_blackthorn.py, étape « modele »). Écrit fiche.json et verification.txt.
Volumes fermés, pièces enfoncées l'une dans l'autre, aucun rayon au travers de la lame, repères identiques au Classic, silhouette posée sur la photo."""
import bpy, os, math, json, time, subprocess
import numpy as np
from mathutils import Vector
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
# le bras du jeu dans le repère du modèle (mesuré pour le karambit v2, même bras, même pose)
BRAS = dict(centre=(0.00956, 0.22934, -0.16437), droite=(0.72034, 0.61415, -0.32243), haut=(-0.68853, 0.57685, -0.43951), coude=(-0.08385, 0.53857, 0.83837), demi=(0.48, 0.465), devant=0.50)


def mesurer(B):
    p = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-expr", MESURE % (os.path.join(B.ICI, "..", "..", "..", "Knife.fbx"), B.FBX)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    for l in p.stdout.splitlines():
        if l.startswith("MESURE_JSON"):
            return json.loads(l[11:])
    raise RuntimeError(p.stdout[-2000:] + p.stderr[-2000:])


def arbre(o):
    o.data.calc_loop_triangles()
    return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [tuple(t.vertices) for t in o.data.loop_triangles], all_triangles=True)


def dedans(t, p):
    """parité sur trois directions (une pièce peut être faite de plusieurs volumes qui se recouvrent : au moins un les contient)"""
    v = 0
    for d in (Vector((0.31, 0.83, 0.46)), Vector((-0.72, 0.11, 0.68)), Vector((0.2, -0.64, 0.74))):
        d = d.normalized()
        q, s = p.copy(), 0
        for _ in range(40):
            h = t.ray_cast(q, d)
            if h[0] is None:
                break
            s += 1 if h[1] @ d > 0 else -1          # sorties moins entrées
            q = h[0] + d * 1e-5
        v += s > 0
    return v >= 2


def enfonce(objs, a, b):
    """de combien la pièce a entre dans la pièce b (le point le plus profond), et combien de sommets"""
    t = arbre(objs[b])
    k = [t.find_nearest(v.co)[3] for v in objs[a].data.vertices if dedans(t, v.co)]
    return (max(k) if k else 0.0), len(k)


def rayons(objs, dirs, pas=0.004):
    """la lame : rayons tirés à l'intérieur de son contour, aucun ne doit passer au travers"""
    import formes_blackthorn as F
    t = arbre(objs["Teinte_Lame"])
    C, _ = F.contour_lame()
    C = F.decaler(C, -0.004)[0]
    y, z = np.meshgrid(np.arange(-2.30, -0.69, pas), np.arange(-0.13, 0.17, pas))
    P = np.stack([y.ravel(), z.ravel()], 1)
    P = F.finale(P[F.dedans(P, C)])
    r = []
    for d in dirs:
        d = Vector(d).normalized()
        r.append(sum(t.ray_cast(Vector((0, *p)) - d * 3, d)[0] is None for p in P))
    return r, len(P)


def bras(objs, B):
    """part des points du couteau dans la boîte du bras, sur un tour complet de Pivot, selon l'avance vers l'oeil"""
    P = np.concatenate([Z([tuple(v.co) for v in objs[n].data.vertices]) for n in B.PIECES])
    c, D = Z(BRAS["centre"]), np.stack([BRAS[k] for k in ("droite", "haut", "coude")])
    r = {}
    for av in (0, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4):
        n = 0
        for a in range(0, 360, 10):
            M = Z(B.matrices(Av=av, Pi=a)["Pivot"])
            q = (P @ M[:3, :3].T + M[:3, 3] - c) @ D.T
            n += ((np.abs(q[:, 0]) < BRAS["demi"][0]) & (np.abs(q[:, 1]) < BRAS["demi"][1]) & (q[:, 2] > -BRAS["devant"])).mean()
        r[av] = 100 * n / 36
    return r


def fiche(B, mes, tri, br):
    F, m = B.F, mes["neuf"]
    centre = lambda d: [round((a + b) / 2, 5) for a, b in zip(d["min"], d["max"])]
    dim = lambda d: [round(b - a, 5) for a, b in zip(d["min"], d["max"])]
    outil = lambda v: [round(-v[0], 5) + 0.0, round(v[2], 5) + 0.0, round(v[1], 5) + 0.0]
    fin = lambda p: [0.0, *[round(float(v), 4) for v in F.finale([p])[0]]]
    O = [0.0, 0.0, 0.0]
    L = [round(v, 5) for v in B.LIGNE]

    def art(nom, parent, typ, d, note, pieces=()):
        e = {"nom": nom, "parent": parent, "type": typ, "axe": O, "direction": d, "direction_outil": outil(d)}
        if typ == "pivot":
            e["marqueur"] = "AxePivot"
        e.update(pieces=list(pieces), libre=True, note=note)
        return e
    y = np.linspace(-2.27, -0.95, 12)
    f = {
        "id": "Blackthorn", "id_jeu": "K_Blackthorn", "nom_affiche": "BLACKTHORN", "rarete": "EPIC", "modele": "KnifeMesh_Blackthorn", "fbx": "Knife_Blackthorn.fbx",
        "pose_exportee": "au repos : toutes les articulations à 0",
        "repere": "Blender du modèle, comme blender/Knife.fbx : -y la pointe, z+ le bas de l'écran, x- vers l'oeil. Outil Roblox = (-x, z, y) ; direction_outil est déjà convertie.",
        "tenue": ("lame vers la gauche comme le Classic, TRANCHANT EN HAUT et dents en bas, comme au repos dans la vidéo du user (et comme le SWITCHBACK). Bascule = 180 donne exactement la tenue de la photo (dents en haut)."
                  if F.TRANCHANT_EN_HAUT else "lame vers la gauche comme le Classic, tranchant en bas et dents en haut, comme sur la photo. Bascule = 180 donne exactement la tenue de la vidéo."),
        "groupes": B.GROUPES,
        "articulations": [
            art("Avance", None, "glisse", [-1, 0, 0], "sans pièce : tout le couteau vient vers l'oeil (studs), pour passer devant le bras pendant un tour ; 0 = repos"),
            art("Bascule", "Avance", "pivot", L, "sans pièce : le plat se couche autour de la ligne prise -> pointe (180 = tranchant et dents échangés, la pointe ne bouge pas) ; 0 = repos"),
            art("Roulis", "Bascule", "pivot", [0, 0, -1], "sans pièce : le couteau pivote autour de la verticale du poing (la pointe va vers l'oeil ou s'en éloigne) ; 0 = repos"),
            art("Pivot", "Roulis", "pivot", [-1, 0, 0], "tout le couteau tourne dans son plan autour de la prise : 180 = prise inversée, lame à droite", B.PIECES)],
        "facultative": {"nom": "Glisse", "parent": "Pivot", "type": "glisse", "axe": O, "direction": [0, -1, 0], "direction_outil": outil([0, -1, 0]), "min": -0.35, "max": 0.35,
                        "note": "PROPOSÉE, à l'agent des gestes de décider : la main glisse le long du manche. -0,25 en prise inversée fait dépasser le second boulon et le pommeau du poing, comme dans la pose B de la vidéo."},
        "sens": "angle + = sens inverse des aiguilles d'une montre vu de l'oeil (Pivot) ; toutes les articulations sont libres (aucune butée), 0 = repos",
        "main": {"note": "part du couteau dans la boîte du bras, en moyenne sur un tour complet de Pivot, selon Avance (au repos le manche est dans le poing : c'est la prise)",
                 "tour_de_pivot": {str(k): round(v, 2) for k, v in br.items()}, "bras_centre": BRAS["centre"], "bras_droite": BRAS["droite"], "bras_haut": BRAS["haut"], "bras_vers_coude": BRAS["coude"],
                 "bras_boite": "demi-largeurs 0,48 et 0,465 ; bout du poing à 0,50 devant le centre"},
        "reperes": {n: centre(d) for n, d in sorted(m.items()) if n.startswith("Marqueur")},
        "ecart_reperes_classic": {k: round(max(abs(a - b) for a, b in zip(centre(m["Marqueur_" + k]), centre(mes["classic"]["Marqueur_" + k]))), 6) for k in ("Prise", "Haut", "Bout")},
        "reperes_visuels": {"note": "points du plan x = 0 du modèle exporté (repère Blender)", "pointe": [0, *F.BOUT], "fil": [fin((v, float(F.fil(v)))) for v in y], "arete_du_biseau": [fin((v, float(F.arete_biseau(v)))) for v in y],
                            "pic_du_contre_tranchant": fin(F.CLIP[-1]), "dents": [fin(p) for p in F.PICS], "marque": fin(F.MARQUE), "garde_avant": fin((-0.7475, 0.0)), "quillon_cote_tranchant": fin((-0.63, 0.297)), "quillon_cote_dos": fin((-0.752, -0.201)),
                            "boulons": [fin(c) for c in F.BOULONS], "bec_du_pommeau": fin((0.4160, 0.2105)), "teton": fin((F.TETON["filet"][0], F.TETON["z"])), "demi_epaisseur": {"lame": F.X_LAME, "garde": F.X_GARDE, "manche": 0.088, "boulons": 0.0918, "pommeau": F.X_POMMEAU}},
        "lame": {"centre": centre(m["Teinte_Lame"]), "taille": dim(m["Teinte_Lame"])},
        "pieces": {n: {"triangles": tri[n], "centre": centre(m[n]), "taille": dim(m[n])} for n in B.PIECES},
        "triangles": sum(tri.values()),
        "lueurs": {"note": "Blackthorn_Emissif.png (RVB) et _Emissif_Gris.png (1 canal, pour Roblox) : le biseau seul, plus fort vers le fil ; éteint au repos (EmissiveStrength 0), il rougit une seconde à 5 kills",
                   "Teinte_Lame": "le grand biseau, du talon à la pointe", "teinte_conseillee": [255, 96, 32]},
        "textures": {"taille": B.RES, **{k: "Blackthorn_%s.png" % v for k, v in (("couleur", "Couleur"), ("metal", "Metal"), ("rugosite", "Rugosite"), ("normale", "Normale"), ("emissif", "Emissif"), ("emissif_gris", "Emissif_Gris"))}},
    }
    with open(os.path.join(B.ICI, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(f, h, ensure_ascii=False, indent=1)
    return f


def tout(B, objs, tri):
    mes, br = mesurer(B), bras(objs, B)
    f = fiche(B, mes, tri, br)
    m = mes["neuf"]
    L = ["BLACKTHORN (couteau) : contrôles écrits par build_blackthorn.py le %s" % time.strftime("%Y-%m-%d %H:%M"), "", "1. TRIANGLES PAR PIÈCE (repères exclus)"]
    L += ["   %-16s %5d" % (k, v) for k, v in tri.items()]
    L += ["   %-16s %5d   (budget 5 000 à 12 000, aucune pièce au-dessus de 6 000)" % ("TOTAL", sum(tri.values()))]
    L += ["", "2. VOLUMES FERMÉS : arêtes qui n'ont pas exactement deux faces, dans le FBX réimporté"]
    for k in tri:
        o, t, v = m[k]["ouvertes"]
        L.append("   %-16s %d ouverte sur %d, %d volume%s%s" % (k, o, t, v, "s" if v > 1 else "", "   <- la lame, dents comprises : un seul maillage soudé" if k == "Teinte_Lame" and not o and v == 1 else ("   ERREUR" if o else "")))
    dirs = [(1, 0, 0), (1, .25, 0), (1, 0, .3), (-1, -.3, -.3), (1, -.35, -.2)]
    r, n = rayons(objs, dirs)
    L += ["", "3. RAYONS SUR LA LAME : %d points, %d directions ; rayons qui passent au travers : %s" % (n, len(dirs), r if any(r) else "0")]
    L += ["", "4. PIÈCES QUI SE TOUCHENT : enfoncement (0,02 au moins ; les boulons : 0,01)"]
    for a, b in (("Teinte_Lame", "Corps_Garde"), ("Corps_Manche", "Corps_Garde"), ("Corps_Manche", "Corps_Pommeau"), ("Corps_Pommeau", "Corps_Manche"), ("Corps_Boulons", "Corps_Manche")):
        d, k = enfonce(objs, a, b)
        L.append("   %-16s dans %-16s %.3f  (%d sommets)" % (a, b, d, k))
    L += ["", "5. REPÈRES, FBX réimporté (écart maximal avec blender/Knife.fbx)"] + ["   Marqueur_%-6s %.6f" % (k, v) for k, v in f["ecart_reperes_classic"].items()]
    L += ["   Pointe visible en y = %.4f (Marqueur_Bout : %.4f)" % (m["Teinte_Lame"]["min"][1], f["reperes"]["Marqueur_Bout"][1])]
    L += ["", "6. UN TOUR COMPLET DE « Pivot » : part du couteau dans la boîte du bras, selon « Avance »", "   " + ", ".join("%.1f : %.1f %%" % (k, v) for k, v in br.items())]
    L += ["", "7. PIÈCES DU FBX : " + ", ".join(sorted(m)), "   UV : " + ("une seule carte UVMap partout" if all(d["uv"] == ["UVMap"] for d in m.values()) else "ERREUR")]
    L += ["", "8. SILHOUETTE POSÉE SUR LA PHOTO DU USER (caler.py, planches dans le dossier privé) : voir JOURNAL.md"]
    with open(os.path.join(B.ICI, "verification.txt"), "w", encoding="utf-8") as h:
        h.write("\n".join(L) + "\n")
    print("\n".join(L), flush=True)
