# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BIG CATCH : LES RENDUS, depuis le FBX livré et les cartes livrées (ou « source=geo » : les volumes en couleurs unies).
  bash .../lancer_blender.sh C:/.../rendre_sheriff_bigcatch.py -- [vues...] [source=geo] [dossier=<sortie>] [ech=<échantillons>] [cartes=<dossier>/<préfixe>]
Même lumière que les rendus du couteau (ciels de blender/couteaux/bigcatch/rendre_bigcatch.py) : la paire se juge à armes égales.
La vue du jeu : pose SHERIFF_HANCHE et visée du jeu, champ vertical 80°, bras du jeu, contour noir du jeu (Highlight).
"""
import bpy, os, sys, math, json, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
COUTEAU = os.path.normpath(os.path.join(ICI, "..", "..", "..", "couteaux", "bigcatch"))
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
sys.path[:0] = [ICI, COUTEAU]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda n, d=None: next((a[len(n) + 1:] for a in ARGS if a.startswith(n + "=")), d)
SORTIE, SOURCE, CARTES = opt("dossier", os.path.join(ICI, "rendus")), opt("source"), opt("cartes", os.path.join(ICI, "BigCatch"))
ECH = float(opt("ech", "1"))
sys.argv = sys.argv[:sys.argv.index("--")] if "--" in sys.argv else sys.argv
import rendre_bigcatch as RK
FICHE = json.load(open(os.path.join(ICI, "fiche.json"), encoding="utf-8"))
REP = {k: Vector(v) for k, v in FICHE["reperes"].items()}
S = None
OBJ = {}
K_JEU = 2.3 / (REP["Prise"].y - REP["Bout"].y)
OUTIL = Matrix(((-K_JEU, 0, 0, 0), (0, 0, K_JEU, 0), (0, K_JEU, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation(-REP["Prise"])
ang = lambda a, b, c: Matrix.Rotation(a, 4, "X") @ Matrix.Rotation(b, 4, "Y") @ Matrix.Rotation(c, 4, "Z")
HANCHE = Matrix.Translation((1.05, -1.25, -2.6)) @ ang(0.12, 0.24, 0.16)
ADS = Matrix.Translation((0, -(REP["Visee"].z - REP["Prise"].z) * K_JEU, -2.7))


def matiere_cartes(pref, nom="Atlas", secours=os.path.join(ICI, "BigCatch")):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    for suf, prise in (("Couleur", "Base Color"), ("Metal", "Metallic"), ("Rugosite", "Roughness"), ("Normale", None)):
        f = pref + "_" + suf + ".png"
        if not os.path.exists(f):                     # une couleur ne livre que ce qui change
            f = secours + "_" + suf + ".png"
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(f, check_existing=False)
        t.image.colorspace_settings.name = "sRGB" if suf == "Couleur" else "Non-Color"
        if prise:
            l.new(t.outputs[0], b.inputs[prise])
        else:
            q = n.new("ShaderNodeNormalMap")
            l.new(t.outputs[0], q.inputs["Color"])
            l.new(q.outputs[0], b.inputs["Normal"])
    return m


def scene(couteau=False):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = RK.S = bpy.context.scene
    S.render.engine = "CYCLES"
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = "OPTIX"
        cp.get_devices()
        for d in cp.devices:
            d.use = d.type != "CPU"
        S.cycles.device = "GPU"
    except Exception as e:
        print("GPU :", e)
    S.cycles.use_denoising = True
    S.render.film_transparent = True
    S.render.image_settings.file_format, S.render.image_settings.color_mode = "PNG", "RGBA"
    S.view_settings.view_transform, S.view_settings.look = "Standard", "None"
    S.render.use_persistent_data = True
    S.cycles.blur_glossy, S.cycles.sample_clamp_indirect = 0.6, 3
    L = RK.LUM
    L["soleil"], L["ombre"], L["studio"], L["cargo"] = RK.monde("soleil", 0.80, 0.6), RK.monde("ombre", 2.1), RK.monde("studio", 1.1), RK.monde("cargo", 2.4)
    L["noir"], L["gridlock"], L["vitrine"] = L["ombre"], RK.monde("gridlock", 1.65, 0.6), RK.monde("studio", 1.75)
    d = bpy.data.lights.new("Soleil", "SUN")
    d.energy, d.angle, d.color = 2.6, 0.03, (1, 0.96, 0.89)
    o = bpy.data.objects.new("Soleil", d)
    S.collection.objects.link(o)
    o.rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
    L["lampe"] = o
    if SOURCE == "geo":
        with bpy.data.libraries.load(os.path.join(ICI, "_cache", "geo.blend")) as (a, b):
            b.objects = list(a.objects)
        L_ = [o for o in b.objects if o]
        for o in L_:
            S.collection.objects.link(o)
    else:
        L_ = RK.importer(os.path.join(ICI, "Sheriff_BigCatch.fbx"))
        m = matiere_cartes(CARTES)
        for o in L_:
            o.data.materials.clear()
            o.data.materials.append(m)
            for p in o.data.polygons:
                p.material_index = 0
    bpy.context.view_layer.update()
    OBJ["arme"] = {}
    for o in L_:
        o.hide_render = o.name.startswith("Marqueur")
        if not o.hide_render:
            o["repos"] = [v for r in o.matrix_world for v in r]
            OBJ["arme"][o.name.split(".")[0]] = o
    OBJ["couteau"] = []
    if couteau:
        m = RK.B.matiere()
        for o in RK.importer(RK.B.FBX):
            o["repos"] = [v for r in o.matrix_world for v in r]
            o.hide_render = o.name.startswith("Marqueur")
            if not o.hide_render:
                o.data.materials.clear()
                o.data.materials.append(m)
                OBJ["couteau"].append(o)
    bras()


def bras():
    """le bras du jeu, dans son repère : main à l'origine, coude vers +z (comme commun_basique.rendu_jeu)"""
    N = {o.name.split(".")[0]: o for o in RK.importer(os.path.join(BL, "Bras.fbx"))}
    pm, pc = N["Marqueur_Main"].matrix_world.translation.copy(), N["Marqueur_Coude"].matrix_world.translation.copy()
    hm = next((o for b, o in N.items() if b.startswith("Marqueur_Haut")), None)
    ph = hm.matrix_world.translation.copy() if hm else pm + Vector((0, 0, 1))
    z = (pc - pm).normalized()
    y = ph - pm
    y = (y - z * y.dot(z)).normalized()
    x = y.cross(z).normalized()
    rep = RK.repere(pm, x, y, z)
    e = 4.8 / max(0.01, (pc - pm).length)
    p = N["Peau_Bras"]
    p.data.transform(Matrix.Diagonal((e * 0.6, e * 0.6, e, 1)) @ rep.inverted() @ p.matrix_world)
    p.matrix_world = Matrix.Identity(4)
    p.data.materials.clear()
    p.data.materials.append(RK.uni("Peau", (204, 142, 105), 0, 0.8))
    for o in N.values():
        o.hide_render = True
    OBJ["bras"] = p


def regard(p, cible):
    f = (cible - p).normalized()
    d = f.cross(Vector((0, 1, 0))).normalized()
    return RK.repere(p, d, d.cross(f), -f)


GRIP = HANCHE @ Vector((0, -0.12, 0.14))
M_BRAS = HANCHE.inverted() @ regard(GRIP, GRIP - Vector((0.9, -1.05, 1.5)).normalized())


def tour(p, axe, deg):
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-Vector(p))


def poses(chien=24, detente=0, barillet=0, ouverture=0, machoire=0, nag=20, oeil=(0, 0), tirees=()):
    """{pièce: matrice} : exactement ce que le jeu fait, d'après fiche.json"""
    G = {n: Matrix.Identity(4) for n in OBJ["arme"]}
    ouv = tour(REP["AxeGrue"], (0, 1, 0), ouverture)
    for n in G:
        if n.startswith("Barillet"):
            G[n] = ouv @ tour(REP["Centre"], (0, 1, 0), -barillet)
        elif n.startswith("Grue"):
            G[n] = ouv
        elif n.startswith("Chien"):
            G[n] = tour(REP["AxeChien"], (1, 0, 0), -chien)
        elif n.startswith("Detente"):
            G[n] = tour(REP["AxeDetente"], (1, 0, 0), detente)
    for p in FICHE["pivots"]:
        a = machoire if "Machoire" in p["pieces"] else nag if p["repere"].startswith("AxeNag") else oeil[0]
        for n in p["pieces"]:
            G[n] = tour(Vector(p["point"]), p["axe"], a)
            if "axe2" in p and oeil[1]:
                G[n] = G[n] @ tour(Vector(p["point"]), p["axe2"], oeil[1])
    return G


def poser(F, pose, avec_bras=None):
    G = poses(**pose)
    for n, o in OBJ["arme"].items():
        o.matrix_world = F @ G[n] @ RK.repos(o)
    OBJ["bras"].hide_render = avec_bras is None
    if avec_bras is not None:
        OBJ["bras"].matrix_world = avec_bras


def montrer(arme=True, couteau=False):
    for o in OBJ["arme"].values():
        o.hide_render = not arme
    for o in OBJ["couteau"]:
        o.hide_render = not couteau


def lumiere(n):
    S.world = RK.LUM[n]
    L = RK.LUM["lampe"]
    L.hide_render = n not in ("soleil", "gridlock")
    L.data.energy = 3.6 if n == "gridlock" else 2.6


def jeu(nom, lum="soleil", mode="hanche", cadre=None, ech=1, pose=None, taille=(1280, 720), contour=True, n=128):
    H = HANCHE if mode == "hanche" else ADS
    poser(RK.C_CAM @ H @ OUTIL, pose or {}, RK.C_CAM @ H @ M_BRAS)
    lumiere(lum)
    c = RK.camera(Matrix.Rotation(math.pi / 2, 4, "X"), 80)
    w, h = taille
    a = RK.tirer(c, w, h, cadre, ech, max(8, int(n * ECH)))
    b = OBJ["bras"]
    b.is_holdout = True
    k = RK.tirer(c, w, h, cadre, ech, 12)[..., 3]
    b.is_holdout = False
    f = os.path.join(SORTIE, nom + ".png")
    if lum == "noir":
        q = np.ones(a.shape[:2] + (3,), np.float32) * 0.93
        q = q + (0.72 - q) * np.clip(a[..., 3:] - k[..., None], 0, 1)
        RK.ecrire(q * (1 - k[..., None]), f)
        return
    s = w / 1920
    im = decor(lum, a.shape, cadre or (0, 0, w, h), ech, 1 / s)
    t = a[..., 3]
    e = 1.7 * ech * s
    trait = np.maximum(RK.dilater(t, e) - t, 0) if contour else 0 * t
    entre = np.clip(np.minimum(RK.dilater(k, 0.9 * ech * s), RK.dilater(np.clip(t - k, 0, 1), 0.9 * ech * s)), 0, 1) if contour else 0 * t
    im = im * (1 - t[..., None]) + a[..., :3] * t[..., None]
    RK.ecrire(im * (1 - np.clip(trait + entre, 0, 1)[..., None]), f)


def decor(lum, forme, cadre, ech, z):
    g, h, d, b = [int(round(v * z)) for v in cadre]
    im = RK.decor("gridlock" if lum == "gridlock" else "soleil" if lum == "soleil" else "ombre", (g, h, d, b), ech / z)
    if lum == "cargo":
        im = im * np.array((0.62, 0.86, 1.30))
    H, W = forme[:2]
    y = np.clip((np.arange(H) * im.shape[0] / H).astype(int), 0, im.shape[0] - 1)
    x = np.clip((np.arange(W) * im.shape[1] / W).astype(int), 0, im.shape[1] - 1)
    return im[y][:, x]


STUDIO_V = {   # direction de la caméra, point visé (mm), champ, distance (m), (l, h)
    "hero": ((0.86, -0.42, 0.30), (0, -73, -12), 9.6, 1.5, (1920, 1080)),
    "profil": ((1.0, -0.02, 0.06), (0, -73, -14), 9.3, 1.5, (1920, 1080)),
    "droite": ((-1.0, -0.28, 0.22), (0, -73, -13), 9.5, 1.5, (1920, 1080)),
    "dos": ((0.50, 0.90, 0.42), (2, 2, 38), 8.2, 1.5, (1600, 1200)),
    "detail": ((0.95, -0.34, 0.34), (4, -168, 60), 5.0, 1.5, (1600, 1200)),
    "gueule": ((0.72, -0.86, 0.22), (0, -188, 60), 4.6, 1.5, (1600, 1200)),
    "barillet": ((0.95, 0.30, 0.30), (6, -18, 46), 5.6, 1.5, (1600, 1200)),
    "crosse": ((0.95, 0.35, 0.05), (0, 48, -55), 7.6, 1.5, (1200, 1200)),
    "dessous": ((0.55, -0.25, -0.75), (0, -68, 0), 9.6, 1.5, (1600, 1000)),
    "dessus": ((0.12, 0.02, 1.0), (0, -72, 40), 6.9, 1.5, (1600, 800)),
    "derriere": ((0.0, 1.0, 0.16), (0, 0, 46), 6.4, 1.5, (1200, 1200)),
    "face": ((0.0, -1.0, 0.05), (0, 0, 40), 8.6, 1.5, (1200, 1200)),
    "fps": ((0.42, 0.78, 0.46), (4, -46, 42), 10.0, 1.5, (1400, 1200)),
}


def viser(d, c, dist, roul=0):
    d = Vector(d).normalized()
    c = Vector(c) / 1000
    h = Vector((0, 0, 1)) if abs(d.z) < 0.97 else Vector((-1, 0, 0))
    X = h.cross(d).normalized()
    return RK.repere(c + d * dist, X, d.cross(X), d) @ Matrix.Rotation(math.radians(roul), 4, "Z")


def fond(a):
    H, W = a.shape[:2]
    Y, X = np.mgrid[0:H, 0:W]
    q = np.clip(np.hypot((X - W * 0.5) / W, (Y - H * 0.45) / H) / 0.72, 0, 1)[..., None]
    im = np.array((96, 104, 118), np.float32) / 255 * (1 - q) + np.array((38, 41, 50), np.float32) / 255 * q
    return im * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]


def studio(nom, plan, pose=None, lum="studio", reduc=1.0, n=192):
    d, c, fov, dist, (w, h) = STUDIO_V[plan]
    w, h = int(w * reduc), int(h * reduc)
    poser(Matrix.Identity(4), pose or {})
    lumiere(lum)
    cam = RK.camera(viser(d, c, dist), fov=fov)
    cam.data.clip_start = 0.01
    a = RK.tirer(cam, w, h, n=max(8, int(n * ECH)))
    RK.ecrire(fond(a), os.path.join(SORTIE, nom + ".png"))


def paire(nom="paire", lum="studio", reduc=1.0):
    """le couteau et le Sheriff, même lumière, même plan, à la même échelle (1 stud = 114,3 mm)"""
    poser(Matrix.Identity(4), dict(nag=20))
    montrer(True, True)
    e = 1 / 8.75
    C = Matrix.Translation((0, -0.072 + 1.08 * e, 0.193 - 0.26 * e)) @ Matrix.Diagonal((-e, e, -e, 1))
    for o in OBJ["couteau"]:
        o.matrix_world = C @ RK.repos(o)
    lumiere(lum)
    cam = RK.camera(viser((1.0, -0.10, 0.10), (0, -73, 82), 1.5), fov=16.8)
    cam.data.clip_start = 0.01
    a = RK.tirer(cam, int(1600 * reduc), int(1700 * reduc), n=max(8, int(224 * ECH)))
    RK.ecrire(fond(a), os.path.join(SORTIE, nom + ".png"))
    montrer()


GROS = (600, 330, 920, 590)                          # la vue du jeu, recadrée (px d'un écran de 1280 x 720)
VUES = {
    "vue_jeu": lambda: jeu("vue_jeu"), "vue_jeu_clair": lambda: jeu("vue_jeu_clair", "gridlock"), "vue_jeu_sombre": lambda: jeu("vue_jeu_sombre", "cargo"),
    "vue_ads": lambda: jeu("vue_ads", mode="ads"), "vue_ads_tir": lambda: jeu("vue_ads_tir", mode="ads", pose=dict(chien=0, detente=26, machoire=18, nag=55)),
    "gros_jeu": lambda: jeu("gros_jeu", cadre=GROS, ech=4), "gros_clair": lambda: jeu("gros_clair", "gridlock", cadre=GROS, ech=4), "gros_sombre": lambda: jeu("gros_sombre", "cargo", cadre=GROS, ech=4),
    "gros_noir": lambda: jeu("gros_noir", "noir", cadre=GROS, ech=4), "gros_34": lambda: jeu("gros_34", cadre=GROS, ech=4, pose=dict(nag=34)), "gros_55": lambda: jeu("gros_55", cadre=GROS, ech=4, pose=dict(nag=55, machoire=18)),
    "gros_ads": lambda: jeu("gros_ads", mode="ads", cadre=(440, 250, 840, 720), ech=3),
    "paire": lambda: paire(), "paire_clair": lambda: paire("paire_clair", "gridlock"), "paire_p": lambda: paire("paire", reduc=0.6),
}
for _p in STUDIO_V:
    VUES["vitrine_" + _p] = lambda p=_p: studio("vitrine_" + p, p)
    VUES["v_" + _p] = lambda p=_p: studio("vitrine_" + p, p, reduc=0.6)


def principal():
    noms = [a for a in ARGS if "=" not in a]
    scene(any(n.startswith("paire") or n == "couleurs" for n in noms))
    montrer()
    import rendus_plus_bigcatch as Plus, couleurs_plus_bigcatch as Cp
    Plus.VUES["couleurs"] = Cp.couleurs
    for n in noms:
        t0 = time.time()
        (VUES[n] if n in VUES else Plus.VUES[n])()
        print("  %-20s %.1f s" % (n, time.time() - t0), flush=True)


if __name__ == "__main__":
    sys.modules["rendre_sheriff_bigcatch"] = sys.modules["__main__"]
    principal()
