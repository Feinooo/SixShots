# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff SWITCHBACK (LEGENDARY, id « Switchback ») : LE MODÈLE. Assorti au couteau papillon (blender/skins_v2/switchback/couteau).

Les pièces sont construites et dépliées en Python seul : sans_blender.py (+ deplier_numpy.py) -> _cache/geo.npz ; ombre_numpy.py puis peindre_switchback.py -> les cartes. Ici, Blender les pose, contrôle, exporte.
Lancer (toujours par le lanceur, en tâche de fond) :
  bash .../blender/bundles/lancer_blender.sh .../sheriff/build_switchback.py -- modele [vite] [jeu ads vitrine plus gros]
  étapes : modele (FBX, .blend, contrôles) ou, séparées : cuire, peindre, controle ; des noms de vues = aperçus. vite = collisions tous les 15 degrés au lieu de 5.
EN DIRECT (Blender ouvert du user, par le pilote) : monter_en_direct(collection="Switchback_Sheriff", pause=0.35)
"""
import bpy, os, sys, math, json, time
sys.dont_write_bytecode = True
try:
    sys.stdout.reconfigure(line_buffering=True)
except Exception:
    pass
import numpy as np
from mathutils import Vector, Matrix
try:
    ICI = os.path.dirname(os.path.abspath(__file__))
except NameError:
    ICI = r"C:\Users\User\Documents\SixShots\blender\skins_v2\switchback\sheriff"
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_switchback as F, outils_switchback as O
ID = "Switchback"
REN = os.path.join(ICI, "rendus")
CACHE = os.path.join(ICI, "_cache")
COUL = os.path.join(ICI, "couleurs")
BLEND, FBX = os.path.join(ICI, "Switchback_Sheriff.blend"), os.path.join(ICI, "Sheriff_Switchback.fbx")
P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
V = np.array
V3 = lambda x, y, z: Vector((float(x), float(y), float(z))) / 1000.0
B = None
XM = (F.X_BR0 + F.X_BR1) / 2
REPERES = {"Prise": (0, 28.0, -14.0), "Haut": (0, 28.0, 106.0), "Bout": (0, F.BOUT_Y, 60.0), "Centre": (0, -18.5, F.ZC), "Visee": (0, 28.5, F.VISEE),
           "AxeChien": F.AXE_CHIEN, "AxeDetente": F.AXE_DETENTE, "AxeGrue": F.AXE_GRUE,
           "AxeManche_G": (XM, F.PIV[0], F.PIV[1]), "AxeManche_D": (-XM, F.PIV[0], F.PIV[1])}
AXE_BRAS = (1.0, 0.0, 0.0)                                          # main droite : + = le bout libre MONTE, passe au-dessus du canon, par l'avant, et revient par-dessous


def commun():
    global B
    B = {"__name__": "commun_basique"}
    exec(compile(open(P_COMMUN, encoding="utf-8").read(), P_COMMUN, "exec"), B)
    B["preparer"](ID)
    O.SCENE, O.COLL = B["SCENE"], B["COLL"]
    return B


def objets():
    return B["objets"]()


# ------------------------------------------------------------------ MATIÈRES D'APERÇU (volumes)
UNI = {"titane": (92, 104, 108, 0.6, 0.48), "acier": (160, 165, 170, 0.9, 0.40), "lame": (168, 173, 178, 0.9, 0.40), "tube": (150, 156, 161, 0.9, 0.38), "vis": (168, 174, 178, 0.9, 0.36), "laiton": (198, 164, 104, 1, 0.38),
       "etui": (206, 170, 104, 1, 0.38), "plomb": (150, 100, 70, 1, 0.45), "ame": (26, 27, 29, 0.2, 0.7), "cache": (60, 66, 70, 0.3, 0.6), "goujon": (70, 80, 85, 0.6, 0.45), "barillet": (165, 170, 175, 0.9, 0.38),
       "cannelure": (62, 70, 75, 0.6, 0.45), "chien": (160, 165, 170, 0.9, 0.38), "detente": (165, 170, 175, 0.9, 0.38), "hausse": (58, 66, 70, 0.5, 0.55), "lunette": (196, 200, 204, 0.95, 0.34)}


def apercu(objs):
    lin = lambda c: tuple(((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in c[:3]) + (1.0,)
    m = bpy.data.materials.new("Apercu")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bs = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    for nom, sortie in (("coul", "Base Color"), ("mr", None)):
        a = n.new("ShaderNodeAttribute")
        a.attribute_name = nom
        if sortie:
            l.new(a.outputs["Color"], bs.inputs[sortie])
        else:
            s = n.new("ShaderNodeSeparateColor")
            l.new(a.outputs["Color"], s.inputs[0])
            l.new(s.outputs[0], bs.inputs["Metallic"])
            l.new(s.outputs[1], bs.inputs["Roughness"])
    for o in objs.values():
        if o.name.startswith("Marqueur"):
            continue
        me = o.data
        z = np.zeros(len(me.polygons), np.int32)
        me.attributes["zone"].data.foreach_get("value", z)
        loc = np.zeros(len(me.loops) * 3, np.float32)
        me.attributes["loc"].data.foreach_get("vector", loc)
        loc = loc.reshape(-1, 3)
        K, Q = np.ones((len(me.loops), 4), np.float32), np.ones((len(me.loops), 4), np.float32)
        for f, k in zip(me.polygons, z):
            li = list(f.loop_indices)
            u = UNI[O.ZONES[k]]
            g = int(round(loc[li[0], 0]))
            if O.ZONES[k] == "titane" and g in (4, 7):
                u = (46, 54, 59, 0.5, 0.6)
            if g in (1, 11) and O.ZONES[k] in ("titane",):
                u = (128, 142, 146, 0.65, 0.42)
            if g in (13, 14):
                u = (38, 42, 46, 0.5, 0.6)
            if g == 22:
                u = (78, 80, 83, 0.85, 0.34)
            if g in (21, 23):
                u = (218, 221, 224, 0.9, 0.33)
            K[li] = lin(u)
            Q[li] = (u[3], u[4], 0, 1)
        for nom, a in (("coul", K), ("mr", Q)):
            at = me.attributes.new(nom, "FLOAT_COLOR", "CORNER")
            at.data.foreach_set("color", a.ravel())
        me.materials.clear()
        me.materials.append(m)


# ------------------------------------------------------------------ POSES
def tourner(liste, p, axe, deg):
    M = Matrix.Translation(Vector(p)) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-Vector(p))
    for o in liste:
        o.matrix_world = M @ o.matrix_world


def bras(objs, g=0.0, d=None):
    """pose les deux bras (depuis la pose du FBX, 0 degré) ; renvoie une fonction de remise"""
    d = g if d is None else d
    av = {n: objs[n].matrix_world.copy() for n in ("Manche_G", "Manche_D")}
    tourner([objs["Manche_G"]], V3(*REPERES["AxeManche_G"]), AXE_BRAS, g)
    tourner([objs["Manche_D"]], V3(*REPERES["AxeManche_D"]), AXE_BRAS, d)
    bpy.context.view_layer.update()

    def remettre():
        for n, m in av.items():
            objs[n].matrix_world = m
        bpy.context.view_layer.update()
    return remettre


# ------------------------------------------------------------------ FICHE
def fiche():
    r = lambda v: [round(float(x), 6) + 0.0 for x in v]
    b = F.M_BRAS
    piv = [{"pieces": ["Manche_" + c], "point": r(V3(*REPERES["AxeManche_" + c])), "axe": r(AXE_BRAS), "min_deg": -360.0, "max_deg": 360.0, "pose_deg": 0.0, "role": "bras articulé, flanc " + ("gauche (X+)" if c == "G" else "droit (X-)"),
            "repere": "AxeManche_" + c} for c in "GD"]
    d = {"id": ID, "nom": "SWITCHBACK", "modele": "SheriffMesh_Switchback", "rarete": "LEGENDARY", "couteau": "K_Switchback",
         "corps": [92, 104, 108], "crosse": [92, 104, 108], "detail": [168, 174, 178], "accent": [214, 226, 232],
         "reperes": {k: r(V3(*v)) for k, v in sorted(REPERES.items())},
         "convention_pivots": "repère Blender en mètres (X+ = flanc gauche en jeu, -Y = avant, Z = haut), règle de la main droite ; pos = point + R(axe, angle) * (pos0 - point). Le FBX est modélisé BRAS À 0 DEGRÉ "
                              "(couchés le long du canon, bout libre vers le barillet) : c'est la pose de repos. Même axe et même signe pour les deux bras : + = le bout libre MONTE, passe au-dessus du canon, par l'avant, revient par-dessous.",
         "pivots": piv,
         "poses_deg": {"repos": 0, "clac_visee": [-10, 10], "flip": 360, "quart_haut": 90, "pointe_en_avant": 180, "eventail_exemple": [0, 40, 80, 120, 160]},
         "libertes": "chaque bras fait le tour complet, dans les deux sens, sans toucher rien, ni l'autre bras (ils vivent dans deux tranches séparées, 10,4 < |X| < 16,8 mm) ; les deux peuvent avoir des angles différents. "
                     "Barillet ouvert (0 à 80 degrés) : tous les angles sont libres aussi. En visée, rester entre -10 et +10 : rien ne dépasse de la ligne de mire.",
         "bouts": {"note": "centre du trou du bout, à 0 degré : à suivre pour les arcs d'argent ; rayon au pivot en mm", "Manche_G": r(V3(XM, *b["bout"])), "Manche_D": r(V3(-XM, *b["bout"])), "rayon_mm": round(float(np.hypot(*(b["bout"] - b["vis"]))), 2),
                   "rayon_balaye_mm": round(F.R_TOUR, 2), "pointe_guidon": r(V3(0, *F.DOS_L[-1]))},
         "mecanique_deg": {"chien_arme": 24, "detente": 26, "grue_ouverte": 80, "barillet_par_tir": 60},
         "textures": ["Switchback_Couleur.png", "Switchback_Metal.png", "Switchback_Rugosite.png", "Switchback_Normale.png"]}
    json.dump(d, open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return d


# ------------------------------------------------------------------ MATIÈRE FINIE (les cartes livrées)
def matiere(nom="Switchback_PBR", dossier=ICI, prefixe="Switchback", remplace=None):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc):
        t = n.new("ShaderNodeTexImage")
        f = (remplace or {}).get(suf) or os.path.join(dossier, "%s_%s.png" % (prefixe, suf))
        if os.path.exists(f):
            t.image = bpy.data.images.load(f, check_existing=True)
            t.image.reload()
            t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t.outputs[0]
    l.new(tex("Couleur", False), b.inputs["Base Color"])
    l.new(tex("Metal", True), b.inputs["Metallic"])
    l.new(tex("Rugosite", True), b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True), nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    return m


COULEURS = ("Base", "Rosewood", "Ivory", "Blackout", "Emerald")


def cartes_couleur(couleur):
    """fichiers qui remplacent ceux de la base (Couleur toujours ; Metal, Rugosite s'ils existent)"""
    r = {}
    if couleur != "Base":
        for s in ("Couleur", "Metal", "Rugosite"):
            f = os.path.join(COUL, "Switchback_%s_%s.png" % (couleur, s))
            if os.path.exists(f):
                r[s] = f
    return r


def habiller(objs, couleur="Base"):
    m = matiere("Switchback_PBR" + ("" if couleur == "Base" else "_" + couleur), remplace=cartes_couleur(couleur))
    for n, o in objs.items():
        if not n.startswith("Marqueur"):
            o.data.materials.clear()
            o.data.materials.append(m)


# ------------------------------------------------------------------ MONTAGE
def maille(nom, D, i, mat):
    """une pièce de _cache/geo.npz (fabriquée et dépliée en Python seul) -> objet Blender en mètres, normales choisies, uv, zone et repère local"""
    k = D["piece"] == i
    pos = D["pos"][k].reshape(-1, 3).astype(np.float64)
    cle = np.concatenate([np.repeat(D["coque"][k], 3)[:, None] * 1000000.0, np.round(pos * 1000)], 1)
    _, pre, inv = np.unique(cle, axis=0, return_index=True, return_inverse=True)
    f = np.asarray(inv).reshape(-1, 3)
    bon = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])
    c = np.repeat(bon, 3)
    me = bpy.data.meshes.new(nom)
    me.from_pydata((pos[pre] / 1000).tolist(), [], f[bon].tolist())
    assert len(me.loops) == int(c.sum()), nom
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", D["uv"][k].reshape(-1, 2)[c].astype(np.float32).ravel())
    a = me.attributes.new("loc", "FLOAT_VECTOR", "CORNER")
    a.data.foreach_set("vector", D["loc"][k].reshape(-1, 3)[c].astype(np.float32).ravel())
    a = me.attributes.new("zone", "INT", "FACE")
    a.data.foreach_set("value", D["zone"][k][bon].astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    n = D["nor"][k].reshape(-1, 3)[c].astype(np.float64)
    me.normals_split_custom_set((n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)).tolist())
    me.materials.append(mat)
    me.update()
    o = bpy.data.objects.new(nom, me)
    B["COLL"].objects.link(o)
    return o


def monter():
    """les pièces viennent de sans_blender.py + deplier_numpy.py (Python seul) : Blender n'a plus qu'à les poser"""
    mat = bpy.data.materials.new("Switchback_PBR")
    D = dict(np.load(os.path.join(CACHE, "geo.npz")))
    for i, n in enumerate(D["pieces"]):
        maille(str(n), D, i, mat)
    for n, p in REPERES.items():
        B["marqueur"](n, V3(*p))
    return objets()


ORDRE_DIRECT = ["Corps_Crosse", "Corps_Carcasse", "Detente", "Corps_Canon", "Grue", "Barillet"] + ["Barillet_Cartouche_%d" % i for i in range(1, 7)] + ["Chien", "Manche_D", "Manche_G"]


def monter_en_direct(collection="Switchback_Sheriff", pause=0.35, scene="Switchback_Sheriff"):
    """Pour le Blender OUVERT du user (lancé par le pilote) : une scène à part, où l'arme finie (pièces et cartes de Switchback_Sheriff.blend) se monte pièce par pièce,
    puis les deux bras font leur flip. N'efface et ne modifie rien d'autre ; n'enregistre rien. Renvoie {nom : objet}."""
    sc = bpy.data.scenes.new(scene)
    co = bpy.data.collections.new(collection)
    sc.collection.children.link(co)
    with bpy.data.libraries.load(BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.split(".")[0] in ORDRE_DIRECT]
    objs = {o.name.split(".")[0]: o for o in dst.objects if o}
    w = bpy.data.worlds.new("Switchback_Monde")
    w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (0.55, 0.60, 0.68, 1)
    sc.world = w
    try:
        bpy.context.window.scene = sc
        for z in bpy.context.screen.areas:
            if z.type == "VIEW_3D":
                e = z.spaces.active
                e.shading.type, e.clip_start = "MATERIAL", 0.001
                r = e.region_3d
                r.view_location, r.view_distance = Vector((0.0, -0.075, 0.02)), 0.44
                r.view_rotation = Vector((0.90, 0.10, 0.28)).to_track_quat("Z", "Y")
    except Exception as x:
        print("vue :", x)

    def dessiner(t):
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
        except Exception:
            pass
        time.sleep(t)
    for n in ORDRE_DIRECT:
        co.objects.link(objs[n])
        dessiner(pause * (0.3 if n.startswith("Barillet_") else 1.0))

    def tour(a0, a1, n, t, dec=0.0):
        for i in range(n + 1):
            for c, r in (("G", 0.0), ("D", dec)):
                k = min(1.0, max(0.0, i / n * (1 + dec) - r))
                a = a0 + (a1 - a0) * k * k * (3 - 2 * k)
                p = V3(*REPERES["AxeManche_" + c])
                objs["Manche_" + c].matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(a), 4, Vector(AXE_BRAS)) @ Matrix.Translation(-p)
            dessiner(t / n)
    tour(0, 360, 40, 1.0, 0.3)
    tour(0, -360, 30, 0.7, 0.2)
    return objs


def arguments():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def main():
    """un passage coûte cher (file d'attente) : chaque étape est protégée, une panne n'empêche pas les suivantes ; le code de sortie dit s'il y en a eu"""
    import traceback
    et = arguments() or ["modele"]
    moi = sys.modules[__name__]
    pannes = []

    def essai(nom, f):
        t = time.time()
        try:
            f()
            print("ÉTAPE %s : %.0f s" % (nom, time.time() - t))
        except Exception:
            pannes.append(nom)
            print("ÉTAPE %s : PANNE" % nom)
            traceback.print_exc()
    commun()
    objs = monter()
    fiche()
    import verifier_switchback as Ve, cuire_switchback as Cu
    vite = 15 if "vite" in et else 5
    if "cuire" in et:                                                # facultatif : ombre_numpy.py fait la même chose sans Blender
        essai("cuisson", lambda: Cu.cuire(moi, objs))
    if "peindre" in et:                                             # gourmand en mémoire : plutôt peindre_switchback.py seul, après le passage
        import peindre_switchback as Pe
        essai("peinture", Pe.peindre)
    if "modele" in et:
        def livrer():
            habiller(objs)
            for o in objs.values():
                o.hide_render = o.name.startswith("Marqueur")
            B["exporter_fbx"](objs, FBX)
            bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
        essai("FBX et blend", livrer)
    vues = [x for x in et if x not in ("modele", "cuire", "peindre", "controle", "vite")]
    if vues:
        import rendre_switchback as R
        essai("teintes", lambda: habiller(objs) if os.path.exists(os.path.join(ICI, "Switchback_Couleur.png")) else apercu(objs))
        essai("aperçus", lambda: R.apercus(moi, objs, vues))
    if "controle" in et or "modele" in et:
        essai("contrôles", lambda: Ve.controler(moi, objs, vite))
    plan = os.path.join(CACHE, "plan.txt")                         # un passage coûte une longue attente : s'il existe, ce fichier dit quels rendus faire à la suite (arguments de tout_switchback.py)
    if os.path.exists(plan):
        import runpy
        sys.argv = [sys.argv[0], "--"] + open(plan, encoding="utf-8").read().split()
        essai("rendus (%s)" % " ".join(sys.argv[2:]), lambda: runpy.run_path(os.path.join(ICI, "tout_switchback.py"), run_name="__main__"))
    print("PASSAGE FINI :", "sans panne" if not pannes else "PANNES : " + ", ".join(pannes))


if __name__ == "__main__":
    if bpy.app.background:
        sys.modules["build_switchback"] = sys.modules[__name__]
        os.makedirs(CACHE, exist_ok=True)
        os.makedirs(REN, exist_ok=True)
        main()
