# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN (EPIC, id « Blackthorn ») : LE MODÈLE. Assorti au couteau Bowie (blender/skins_v3/blackthorn/couteau).

Les pièces sont construites et dépliées en Python seul : sans_blender.py (+ deplier_numpy.py) -> _cache/geo.npz ; ombre_numpy.py puis peindre_blackthorn.py -> les cartes. Ici, Blender les pose, contrôle, exporte.
Lancer (toujours par le lanceur, en tâche de fond) :
  bash .../blender/bundles/lancer_blender.sh .../sheriff/build_blackthorn.py -- modele [vite] [jeu ads vitrine plus gros]
  étapes : modele (FBX, .blend, contrôles) ou, séparées : peindre, controle ; des noms de vues = aperçus. vite = collisions tous les 15 degrés au lieu de 5.
EN DIRECT (Blender ouvert du user, par le pilote) : monter_en_direct(collection="Blackthorn_Sheriff", pause=0.35)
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
    ICI = r"C:\Users\User\Documents\SixShots\blender\skins_v3\blackthorn\sheriff"
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import formes_blackthorn as F, outils_blackthorn as O
ID = "Blackthorn"
REN = os.path.join(ICI, "rendus")
CACHE = os.path.join(ICI, "_cache")
COUL = os.path.join(ICI, "couleurs")
BLEND, FBX = os.path.join(ICI, "Blackthorn_Sheriff.blend"), os.path.join(ICI, "Sheriff_Blackthorn.fbx")
P_COMMUN = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
V = np.array
V3 = lambda x, y, z: Vector((float(x), float(y), float(z))) / 1000.0
B = None
REPERES = {"Prise": (0, 28.0, -14.0), "Haut": (0, 28.0, 106.0), "Bout": (0, F.BOUT_Y, 60.0), "Centre": (0, -18.5, F.ZC), "Visee": (0, 28.5, F.VISEE),
           "AxeChien": F.AXE_CHIEN, "AxeDetente": F.AXE_DETENTE, "AxeGrue": F.AXE_GRUE,
           "AxeBaionnette": (0.0, F.PIV[0], F.PIV[1])}
AXE_BAI = (-1.0, 0.0, 0.0)                                          # main droite : + = la pointe DESCEND, passe sous l'arme, et s'ouvre vers l'avant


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
from apercu_numpy import UNI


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
            for l, t in (((13, 14), (30, 32, 34)), ((22,), (136, 139, 143)), ((21,), (214, 216, 218)), ((23,), (112, 115, 119)), ((31,), (150, 153, 157))):
                if g in l:
                    u = (*t, u[3], u[4])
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
    """ouvre la baïonnette de g degrés (depuis la pose du FBX, 0 = couchée) ; renvoie une fonction de remise"""
    av = objs["Baionnette"].matrix_world.copy()
    tourner([objs["Baionnette"]], V3(*REPERES["AxeBaionnette"]), AXE_BAI, g)
    bpy.context.view_layer.update()

    def remettre():
        objs["Baionnette"].matrix_world = av
        bpy.context.view_layer.update()
    return remettre


# ------------------------------------------------------------------ FICHE
def fiche():
    r = lambda v: [round(float(x), 6) + 0.0 for x in v]
    piv = [{"pieces": ["Baionnette"], "point": r(V3(*REPERES["AxeBaionnette"])), "axe": r(AXE_BAI), "min_deg": 0.0, "max_deg": F.OUV, "pose_deg": 0.0, "role": "baïonnette pliante sous le canon", "repere": "AxeBaionnette"}]
    b = lambda u, v: r(V3(0, *F.bai(V([[float(u), float(v)]]))[0]))
    d = {"id": ID, "nom": "BLACKTHORN", "modele": "SheriffMesh_Blackthorn", "rarete": "EPIC", "couteau": "K_Blackthorn",
         "corps": [66, 68, 70], "crosse": [120, 132, 112], "detail": [150, 153, 157], "accent": [158, 166, 146],
         "reperes": {k: r(V3(*v)) for k, v in sorted(REPERES.items())},
         "convention_pivots": "repère Blender en mètres (X+ = flanc gauche en jeu, -Y = avant, Z = haut), règle de la main droite ; pos = point + R(axe, angle) * (pos0 - point). Le FBX est modélisé BAÏONNETTE À 0 DEGRÉ "
                              "(repliée dans la fente sous le canon, pointe vers la garde, fil en haut, dents dessous) : c'est la pose de repos. + = la pointe descend, passe sous l'arme et s'ouvre vers l'avant (fil en bas, dents en haut).",
         "pivots": piv,
         "poses_deg": {"repos": 0.0, "ouverte": F.OUV, "course": [0.0, F.OUV], "droit_vers_le_bas": 95.6, "visee": 0.0},
         "libertes": "course exacte 0 à %.1f degrés (à fond, la baïonnette est à l'horizontale, droit devant, sous la bouche) ; zéro contact sur toute la course, barillet fermé ou ouvert (0 à 80 degrés). Ne jamais dépasser 0 ni %.1f. Jamais ouverte en visée." % (F.OUV, F.OUV),
         "baionnette": {"note": "points de la pièce à 0 degré ; rayon balayé en mm", "pointe": b(105, -1.2), "milieu_du_fil": b(62, -9.7), "rayon_balaye_mm": round(F.R_BAI, 2)},
         "biseau": {"note": "le fil du canon, de la garde vers la bouche (les étincelles de meule de la série de kills le suivent) ; demi-épaisseur %.1f mm dans la fente, puis un vrai fil devant" % F.E_JOUE,
                    "points": [r(V3(0, y, float(F.z_fil(y)))) for y in (-72, -100, -130, -160, -184, -205, -220, -227)]},
         "mecanique_deg": {"chien_arme": 24, "detente": 26, "grue_ouverte": 80, "barillet_par_tir": 60},
         "emissif": "Blackthorn_Emissif_Gris.png : le biseau seul (canon et baïonnette). Éteint au repos (EmissiveStrength 0) ; il rougit à 5 kills (teinte conseillée 255, 96, 28). Blackthorn_Emissif.png : le même en couleurs de forge.",
         "textures": ["Blackthorn_Couleur.png", "Blackthorn_Metal.png", "Blackthorn_Rugosite.png", "Blackthorn_Normale.png", "Blackthorn_Emissif_Gris.png"]}
    json.dump(d, open(os.path.join(ICI, "fiche.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return d


# ------------------------------------------------------------------ MATIÈRE FINIE (les cartes livrées)
def matiere(nom="Blackthorn_PBR", dossier=ICI, prefixe="Blackthorn", remplace=None):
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


COULEURS = ("Base", "Sandstorm", "Redwood", "Snowblind", "NightPatrol")


def cartes_couleur(couleur):
    """fichiers qui remplacent ceux de la base (Couleur toujours ; Metal, Rugosite s'ils existent)"""
    r = {}
    if couleur != "Base":
        for s in ("Couleur", "Metal", "Rugosite"):
            f = os.path.join(COUL, "Blackthorn_%s_%s.png" % (couleur, s))
            if os.path.exists(f):
                r[s] = f
    return r


def habiller(objs, couleur="Base"):
    m = matiere("Blackthorn_PBR" + ("" if couleur == "Base" else "_" + couleur), remplace=cartes_couleur(couleur))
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
    mat = bpy.data.materials.new("Blackthorn_PBR")
    D = dict(np.load(os.path.join(CACHE, "geo.npz")))
    for i, n in enumerate(D["pieces"]):
        maille(str(n), D, i, mat)
    for n, p in REPERES.items():
        B["marqueur"](n, V3(*p))
    return objets()


ORDRE_DIRECT = ["Corps_Crosse", "Corps_Carcasse", "Detente", "Corps_Canon", "Grue", "Barillet"] + ["Barillet_Cartouche_%d" % i for i in range(1, 7)] + ["Chien", "Baionnette"]


def monter_en_direct(collection="Blackthorn_Sheriff", pause=0.35, scene="Blackthorn_Sheriff"):
    """Pour le Blender OUVERT du user (lancé par le pilote) : une scène à part, où l'arme finie (pièces et cartes de Blackthorn_Sheriff.blend) se monte pièce par pièce,
    puis la baïonnette claque ouverte et se referme. N'efface et ne modifie rien d'autre ; n'enregistre rien. Renvoie {nom : objet}."""
    sc = bpy.data.scenes.new(scene)
    co = bpy.data.collections.new(collection)
    sc.collection.children.link(co)
    with bpy.data.libraries.load(BLEND, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n.split(".")[0] in ORDRE_DIRECT]
    objs = {o.name.split(".")[0]: o for o in dst.objects if o}
    w = bpy.data.worlds.new("Blackthorn_Monde")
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

    p = V3(*REPERES["AxeBaionnette"])
    for a0, a1, n in ((0, F.OUV, 24), (F.OUV, 0, 30)):
        for i in range(n + 1):
            k = i / n
            objs["Baionnette"].matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.radians(a0 + (a1 - a0) * k * k * (3 - 2 * k)), 4, Vector(AXE_BAI)) @ Matrix.Translation(-p)
            dessiner(0.6 / n)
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
    import verifier_blackthorn as Ve
    vite = 15 if "vite" in et else 5
    if "peindre" in et:                                             # gourmand en mémoire : plutôt peindre_blackthorn.py seul, après le passage
        import peindre_blackthorn as Pe
        essai("peinture", Pe.peindre)
    if "modele" in et:
        def livrer():
            habiller(objs)
            for o in objs.values():
                o.hide_render = o.name.startswith("Marqueur")
            B["exporter_fbx"](objs, FBX)
            bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
        essai("FBX et blend", livrer)
    vues = [x for x in et if x not in ("modele", "peindre", "controle", "vite")]
    if vues:
        import rendre_blackthorn as R
        essai("teintes", lambda: habiller(objs) if os.path.exists(os.path.join(ICI, "Blackthorn_Couleur.png")) else apercu(objs))
        essai("aperçus", lambda: R.apercus(moi, objs, vues))
    if "controle" in et or "modele" in et:
        essai("contrôles", lambda: Ve.controler(moi, objs, vite))
    plan = os.path.join(CACHE, "plan.txt")                         # un passage coûte une longue attente : s'il existe, ce fichier dit quels rendus faire à la suite (arguments de tout_blackthorn.py)
    if os.path.exists(plan):
        import runpy
        sys.argv = [sys.argv[0], "--"] + open(plan, encoding="utf-8").read().split()
        essai("rendus (%s)" % " ".join(sys.argv[2:]), lambda: runpy.run_path(os.path.join(ICI, "tout_blackthorn.py"), run_name="__main__"))
    print("PASSAGE FINI :", "sans panne" if not pannes else "PANNES : " + ", ".join(pannes))


if __name__ == "__main__":
    if bpy.app.background:
        sys.modules["build_blackthorn"] = sys.modules[__name__]
        os.makedirs(CACHE, exist_ok=True)
        os.makedirs(REN, exist_ok=True)
        main()
