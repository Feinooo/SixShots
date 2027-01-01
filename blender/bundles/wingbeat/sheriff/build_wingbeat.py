# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff WINGBEAT (LEGENDARY, id « Wingbeat ») : LE MODÈLE. Assorti au couteau papillon WINGBEAT (blender/couteaux/monarch).

Lancer (toujours par le lanceur, en tâche de fond) :
  bash .../blender/bundles/lancer_blender.sh .../build_wingbeat.py [-- etapes]
  étapes : volumes (pièces, fiche.json, aperçus en couleurs unies) ; modele (pièces, UV, contrôles, FBX, .blend) ; cuisson (_cache/)
  La peinture : peindre_wingbeat.py (Python seul). Les rendus : rendre_wingbeat.py.
EN DIRECT (Blender ouvert du user, par le pilote) : monter_en_direct(collection=None, pause=0.35)
"""
import bpy, os, sys, math, json, time
sys.dont_write_bytecode = True
sys.stdout.reconfigure(line_buffering=True)
if os.environ.get("WB_TRACE"):
    import faulthandler
    faulthandler.dump_traceback_later(60, repeat=True)
import numpy as np
from mathutils import Vector, Matrix
try:
    ICI = os.path.dirname(os.path.abspath(__file__))
except NameError:
    ICI = r"C:\Users\User\Documents\SixShots\blender\bundles\wingbeat\sheriff"
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import importlib
import formes_wingbeat as F, outils_wingbeat as O, pieces_wingbeat as P
ID = "Wingbeat"
REN = os.path.join(ICI, "rendus")
CACHE = os.path.join(ICI, "_cache")
BLEND, FBX = os.path.join(ICI, "Wingbeat_Sheriff.blend"), os.path.join(ICI, "Sheriff_Wingbeat.fbx")
P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
V = np.array
V3 = lambda x, y, z: Vector((x, y, z)) / 1000.0
B = None
REPERES = {"Prise": (0, 28.0, -14.0), "Haut": (0, 28.0, 106.0), "Bout": (0, F.BOUT_Y, 60.0), "Centre": (0, -18.5, F.ZC), "Visee": (0, 28.5, F.VISEE),
           "AxeChien": tuple(F.AXE_CHIEN), "AxeDetente": tuple(F.AXE_DETENTE), "AxeGrue": tuple(F.AXE_GRUE),
           "AxeVoilure_G": (F.X_CH, -131.0, F.Z_CH), "AxeVoilure_D": (-F.X_CH, -131.0, F.Z_CH)}
AXE_AILE = {"G": (0.0, -1.0, 0.0), "D": (0.0, 1.0, 0.0)}            # main droite : angle positif = l'aile s'ouvre et monte
RETARD = {"ouverture": 12.0, "fermeture": 1.0}                      # de combien l'aile arrière peut être derrière l'aile avant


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
UNI = {"laque": (13, 12, 14, 0, 0.45), "aile": (226, 112, 8, 0, 0.58), "jade": (42, 166, 124, 0, 0.42), "or": (216, 166, 72, 1, 0.36), "acier": (136, 143, 154, 1, 0.42), "lame": (150, 157, 168, 1, 0.40),
       "chrysalide": (42, 166, 124, 0, 0.42), "vis": (216, 166, 72, 1, 0.36), "ame": (16, 16, 18, 0, 0.7), "dos": (226, 112, 8, 0, 0.58), "crosse": (226, 112, 8, 0, 0.58), "jade_crosse": (42, 166, 124, 0, 0.42),
       "laiton": (206, 158, 74, 1, 0.38), "plomb": (150, 92, 60, 1, 0.45), "detente": (150, 157, 168, 1, 0.38), "abdomen": (13, 12, 14, 0, 0.45), "point": (235, 184, 78, 1, 0.34), "email": (236, 232, 222, 0, 0.55),
       "cache": (13, 12, 14, 0, 0.5), "rail": (150, 157, 168, 1, 0.42)}


def apercu(objs):
    """couleurs unies par zone ; sur les panneaux, le fond des cellules est orange, le reste noir"""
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
            nom = O.ZONES[k]
            u = UNI[nom]
            c = lin(u)
            if nom in ("aile", "dos", "crosse"):
                h = loc[li, 2].max()
                haut = {"aile": F.EP / 2, "dos": 0.9, "crosse": 0.0}[nom]
                if h > haut - 0.6:
                    c = lin(UNI["laque"])
                    u = UNI["laque"]
            K[li] = c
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


def ailes(objs, deg, deg_ar=None):
    """pose les quatre ailes (depuis la pose du FBX, 0 degré) ; renvoie une fonction de remise"""
    noms = [n for n in objs if n.startswith("Voilure_")]
    av = {n: objs[n].matrix_world.copy() for n in noms}
    for c in "GD":
        p = V3(*REPERES["AxeVoilure_" + c])
        tourner([objs["Voilure_%s_1" % c]], p, AXE_AILE[c], deg)
        tourner([objs["Voilure_%s_2" % c]], p, AXE_AILE[c], deg if deg_ar is None else deg_ar)
    bpy.context.view_layer.update()

    def remettre():
        for n in noms:
            objs[n].matrix_world = av[n]
        bpy.context.view_layer.update()
    return remettre


# ------------------------------------------------------------------ FICHE
def fiche():
    r = lambda v: [round(float(x), 6) + 0.0 for x in v]
    piv = []
    for c in "GD":
        for k, role in ((1, "aile avant"), (2, "aile arrière")):
            piv.append({"pieces": ["Voilure_%s_%d" % (c, k)], "point": r(V3(*REPERES["AxeVoilure_" + c])), "axe": r(AXE_AILE[c]), "min_deg": 0.0, "max_deg": 165.0, "pose_deg": 0.0, "role": role,
                        "repere": "AxeVoilure_" + c})
    d = {"id": ID, "nom": "WINGBEAT", "modele": "SheriffMesh_Wingbeat", "rarete": "LEGENDARY", "couteau": "Monarch",
         "corps": [13, 12, 14], "crosse": [226, 112, 8], "detail": [216, 166, 72], "accent": [42, 166, 124],
         "reperes": {k: r(V3(*v)) for k, v in sorted(REPERES.items())},
         "convention_pivots": "repère Blender en mètres (X+ = flanc gauche en jeu, -Y = avant, Z = haut), règle de la main droite ; pos = point + R(axe, angle) * (pos0 - point). "
                              "Le FBX est modélisé AILES À 0 DEGRÉ (plaquées contre le canon) : angle = ouverture, sans décalage, positif = s'ouvre, sur les deux flancs.",
         "pivots": piv,
         "poses_deg": {"repos": 26, "serie": [26, 32, 38, 46, 54, 66], "tir": 78, "visee_repos_max": 40, "visee_tir": 52, "sortie": 95, "horizontale": 90, "relevees": 165, "recharge": 70},
         "retard_max_deg": dict(RETARD, note="l'aile 2 (arrière) passe SOUS l'aile 1 : en s'ouvrant elle peut traîner de 12 deg derrière l'aile 1 ; en se fermant elle ne doit jamais être plus ouverte que l'aile 1 de plus de 1 deg."),
         "points_barillet": "Barillet_Point_1..6 : même numérotation que les cartouches (1 = en haut, puis sens horaire vu de derrière), or uni, sans texture",
         "textures": ["Wingbeat_Couleur.png", "Wingbeat_Metal.png", "Wingbeat_Rugosite.png", "Wingbeat_Normale.png", "Wingbeat_Emissif.png"]}
    json.dump(d, open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return d


# ------------------------------------------------------------------ MATIÈRE FINIE (les cartes livrées)
def matiere(nom="Wingbeat_PBR", dossier=ICI, prefixe="Wingbeat", lueur=0.35, teinte=None, remplace=None):
    """la même matière que le couteau : couleur, métal, rugosité, normale, et la lueur = masque gris x teinte (RVB 0..255).
    remplace = {"Couleur": fichier, "Metal": fichier} pour une couleur"""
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
    if teinte is None:
        l.new(tex("Emissif", False), b.inputs["Emission Color"])
    else:
        x = n.new("ShaderNodeVectorMath")
        x.operation = "MULTIPLY"
        l.new(tex("Emissif", True), x.inputs[0])
        x.inputs[1].default_value = [((v / 255 + 0.055) / 1.055) ** 2.4 for v in teinte]
        l.new(x.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = lueur
    return m


def matiere_point(nom="Wingbeat_Point", c=(235, 184, 78)):
    """les six points d'or du barillet : unis, sans texture (le jeu les éteint)"""
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*[((v / 255 + 0.055) / 1.055) ** 2.4 for v in c], 1)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 0.85, 0.34
    return m


def habiller(objs, couleur="Base"):
    """pose les cartes livrées ; couleur = "Morpho", "LunaMoth", "Glasswing", "Peacock" (blender/bundles/wingbeat/couleurs)"""
    c = os.path.join(os.path.dirname(ICI), "couleurs")
    (ta, fa), (tb, fb), pt, r = ((235, 118, 20), 0.5), ((60, 196, 140), 0.45), (235, 184, 78), {}
    if couleur != "Base":
        e = next(x for x in json.load(open(os.path.join(c, "palettes.json"), encoding="utf-8")) if x["id"] == "Wingbeat_" + couleur)
        q = e["emissif"]["pieces"]["Barillet"]
        ta, fa, tb, fb, pt = e["emissif"]["defaut"]["teinte"], e["emissif"]["defaut"]["force"], q["teinte"], q["force"], e["unis"]["Barillet_Point_"]["couleur"]
        r = {k.capitalize(): os.path.join(c, os.path.basename(v)) for k, v in e["textures"].items()}
    s = "" if couleur == "Base" else "_" + couleur
    a, j, p = matiere("Wingbeat_PBR" + s, lueur=0.7 * fa, teinte=ta, remplace=r), matiere("Wingbeat_PBR_Barillet" + s, lueur=0.7 * fb, teinte=tb, remplace=r), matiere_point("Wingbeat_Point" + s, pt)
    for n, o in objs.items():
        if not n.startswith("Marqueur"):
            o.data.materials.clear()
            o.data.materials.append(p if n.startswith("Barillet_Point") else j if n == "Barillet" else a)


# ------------------------------------------------------------------ MONTAGE
def monter():
    mat = bpy.data.materials.new("Wingbeat_PBR")
    for m in P.construire().values():
        m.objet(mat)
    for n, p in REPERES.items():
        B["marqueur"](n, V3(*p))
    return objets()


ORDRE_DIRECT = ["Corps_Carcasse", "Corps_Canon", "Corps_Crosse", "Detente", "Grue", "Barillet"] + ["Barillet_Cartouche_%d" % i for i in range(1, 7)] + ["Barillet_Point_%d" % i for i in range(1, 7)] + \
               ["Chien", "Voilure_G_2", "Voilure_D_2", "Voilure_G_1", "Voilure_D_1"]


def monter_en_direct(collection="Wingbeat_Sheriff", pause=0.35, scene="Wingbeat_Sheriff"):
    """Pour le Blender OUVERT du user (lancé par le pilote) : une scène à part, où l'arme finie (pièces et cartes de Wingbeat_Sheriff.blend) se monte pièce par pièce,
    puis bat des ailes. N'efface et ne modifie rien d'autre ; n'enregistre rien. Renvoie {nom : objet}."""
    sc = bpy.data.scenes.new(scene)
    co = bpy.data.collections.new(collection)
    sc.collection.children.link(co)
    with bpy.data.libraries.load(BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.split(".")[0] in ORDRE_DIRECT]
    objs = {o.name.split(".")[0]: o for o in dst.objects if o}
    w = bpy.data.worlds.new("Wingbeat_Monde")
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
                r.view_location, r.view_distance = Vector((0.0, -0.075, 0.03)), 0.42
                r.view_rotation = Vector((0.62, 0.62, 0.46)).to_track_quat("Z", "Y")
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

    def battre(a0, a1, n, t):
        for i in range(n + 1):
            k = i / n
            a = a0 + (a1 - a0) * k * k * (3 - 2 * k)
            for c in "GD":
                for j in (1, 2):
                    p = V3(*REPERES["AxeVoilure_" + c])
                    objs["Voilure_%s_%d" % (c, j)].matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(a), 4, Vector(AXE_AILE[c])) @ Matrix.Translation(-p)
            dessiner(t / n)
    for a0, a1, n, t in ((0, 95, 8, 0.15), (95, 26, 10, 0.3), (26, 165, 24, 1.0), (165, 90, 6, 0.1), (90, 26, 20, 0.9)):
        battre(a0, a1, n, t)
    return objs


def arguments():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def main():
    et = arguments() or ["modele"]
    commun()
    moi = sys.modules[__name__]
    objs = monter()
    for b, n in sorted(B["compter"](objs, False).items()):
        if not b.startswith("Barillet_"):
            print("   %-22s %6d" % (b, n))
    fiche()
    import verifier_wingbeat as Ve
    if "volumes" in et:
        if "controle" in et:
            Ve.controler(moi, objs, 11 if "vite" in et else 5)
        apercu(objs)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(CACHE, "volumes.blend"))
        import rendre_wingbeat as R
        R.apercus(moi, objs, [x for x in et if x not in ("volumes", "controle", "vite")])
    if "modele" in et:
        import cuire_wingbeat as Cu
        Cu.deplier(moi, objs)
        Ve.controler(moi, objs, 5)
        Cu.cuire(moi, objs)
        habiller(objs)
        for o in objs.values():
            o.hide_render = o.name.startswith("Marqueur")
        B["exporter_fbx"](objs, FBX)
        bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)


if __name__ == "__main__":
    if bpy.app.background:
        sys.modules["build_wingbeat"] = sys.modules[__name__]
        os.makedirs(CACHE, exist_ok=True)
        os.makedirs(REN, exist_ok=True)
        main()
