# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau ANDROMEDA : LES RENDUS, depuis le FBX livré et les cartes livrées (rien d'autre).
Lancer : bash blender/bundles/lancer_blender.sh <ce fichier> [-- vues...] [dossier=<sortie>] [cartes=<dossier>/<Nom>] [argile]
  vues : les noms de VUES, ou « jeu », « pres », « planche ». cartes : une autre couleur (couleurs/K_Andromeda_<Nom>). argile : sans cartes, teintes unies.
La vue de jeu est celle du jeu : pose, caméra (champ vertical 80°) et bras lus dans ArenaJeu.client.lua, 1920 x 1080.
« taille » = recadrage, 1 pixel d'image = 1 pixel d'écran ; « gros » = la même vue, 3 fois plus fine. Contour noir : celui du jeu (Highlight).
Lueur : comme dans Roblox, carte émissive x carte de couleur x force. Ciels : images HDR calculées ici (mêmes lumières que les autres couteaux).
"""
import bpy, os, sys, math, re, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import build_andromeda as B
Fo = B.Fo
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
LUA = os.path.join(BL, "..", "src", "StarterPlayerScripts", "ArenaJeu.client.lua")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = next((a[8:] for a in ARGS if a.startswith("dossier=")), os.path.join(ICI, "rendus"))
CARTES = next((a[7:] for a in ARGS if a.startswith("cartes=")), None)
ICONE = next((a[6:] for a in ARGS if a.startswith("icone=")), os.path.join(ICI, "Andromeda_Icone.png"))
ARGILE = "argile" in ARGS
CYCLES = "cycles" in ARGS                          # EEVEE par défaut (quelques secondes par vue) ; « cycles » pour les images livrées
C_CAM = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # caméra Roblox -> monde Blender
L_MOD = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # modèle Blender -> repère de l'outil
N_ECH = 32


def lin(c):
    return tuple(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)


# ------------------------------------------------------------------ LES VUES
# (caméra, pose, lumière, recadrage (g, h, d, b) en px d'écran, finesse)
REPOS = {}
T, G = (980, 480, 1640, 920), (1030, 520, 1540, 850)
VUES = {
    "taille_soleil": ("jeu", REPOS, "soleil", T, 1), "taille_ombre": ("jeu", REPOS, "ombre", T, 1), "taille_gridlock": ("jeu", REPOS, "gridlock", T, 1), "taille_cargo": ("jeu", REPOS, "cargo", T, 1),
    "gros_soleil": ("jeu", REPOS, "soleil", G, 3), "gros_ombre": ("jeu", REPOS, "ombre", G, 3), "gros_gridlock": ("jeu", REPOS, "gridlock", G, 3),
    "classic_soleil": ("jeu", REPOS, "soleil", (800, 480, 1640, 920), 1, "classic"), "ecran_soleil": ("jeu", REPOS, "soleil", (0, 0, 1920, 1080), 1), "silhouette": ("jeu", REPOS, "noir", G, 3),
    "lame_soleil": ("jeu", REPOS, "soleil", (1330, 530, 1540, 820), 3), "lame_ombre": ("jeu", REPOS, "ombre", (1330, 530, 1540, 820), 3),
    "serie5_ombre": ("jeu", dict(force=2.4), "ombre", G, 3),
    "profil_recto": ("profil", REPOS, "studio", (1,), 1), "profil_verso": ("profil", REPOS, "studio", (-1,), 1), "photo": ("photo", REPOS, "studio", None, 1),
    "hero": ("hero", REPOS, "studio2", None, 1), "detail_galaxie": ("galaxie", REPOS, "studio2", None, 1), "detail_garde": ("garde", REPOS, "studio2", None, 1), "detail_anneau": ("anneau", REPOS, "studio", None, 1),
    "detail_manche": ("manche", REPOS, "studio2", None, 1), "dessus": ("dessus", REPOS, "studio", None, 1), "tranche": ("tranche", REPOS, "studio", None, 1),
    "icone": ("icone", REPOS, "vitrine", None, 1),
}
LOTS = {"jeu": ["taille_soleil", "taille_ombre", "gros_soleil", "gros_ombre"], "pres": ["hero", "detail_galaxie", "detail_garde", "detail_anneau", "detail_manche"]}


# ------------------------------------------------------------------ ciels
def ciel(nom):
    """soleil : ciel bleu, nuages, sol de sable ; ombre : hangar sombre, une grande ouverture claire ; studio : boîtes à lumière.
    (même recette que blender/couteaux/camos/3_rendre.py, pour que tous les couteaux soient jugés à la même lumière)"""
    H, W = 256, 512
    el, az = (np.arange(H) + 0.5) / H * math.pi - math.pi / 2, (np.arange(W) + 0.5) / W * 2 * math.pi
    A, E = np.meshgrid(az, el)
    d = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], 2)
    rng = np.random.default_rng(4)
    m = lambda a, b, t: a + (b - a) * t[..., None]
    s = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    L = lambda *c: np.array(lin(c), np.float32)
    n = np.zeros((H, W))
    for o in range(4):
        for _ in range(7):
            n += 0.55 ** o * np.sin(d @ (rng.normal(size=3) * (2.2 * 1.9 ** o)) + rng.random() * 6.28)
    n = n / np.abs(n).max()
    z = d[..., 2]
    if nom == "soleil":
        c = m(L(214, 230, 246), L(110, 164, 230), s(z, 0.0, 0.8))
        c = m(c, L(252, 252, 252) * 1.15, s(n, -0.35, 0.30) * s(z, 0.05, 0.3) * 0.9)
        bat = 0.10 + 0.10 * np.sin(A * 3 + 1) + 0.05 * np.sign(np.sin(A * 11))
        c = m(c, L(188, 160, 128), (z < bat) * 1.0)
        c = m(c, m(L(206, 184, 150), L(120, 108, 92), s(-z, 0.0, 0.8)), s(-z, -0.02, 0.02))
    elif nom == "gridlock":                          # la map la plus claire du jeu : ciel turquoise, gros nuages blancs, sol bleu très pâle
        c = m(L(150, 226, 240), L(20, 214, 226), s(z, 0.0, 0.8))
        c = m(c, L(246, 250, 250) * 1.25, s(n, -0.45, 0.15) * s(z, 0.02, 0.25))
        c = m(c, L(206, 222, 246) * 1.15, s(-z, -0.02, 0.02))
    elif nom in ("ombre", "cargo"):
        c = m(L(86, 92, 104), L(58, 62, 72), s(z, 0.0, 0.8))
        c = m(c, L(74, 70, 66), s(-z, -0.02, 0.05))
        c = m(c, L(214, 226, 240) * 1.3, s(np.cos(A - 3.9), 0.86, 0.93) * s(z, 0.0, 0.04) * (1 - s(z, 0.42, 0.50)))
        c = m(c, L(150, 168, 196), s(n, 0.2, 0.6) * s(z, 0.45, 0.6) * 0.6)
        if nom == "cargo":                           # PORT CARGO : hangar, lumière bleue
            c = c * np.array((0.42, 0.70, 1.25))
    else:
        c = m(L(70, 74, 84), L(120, 126, 138), s(z, -0.4, 0.9))
        for a, e, la, le, f in ((0.35, 0.75, 0.55, 0.30, 3.4), (2.9, 0.55, 0.35, 0.40, 2.2), (5.0, 0.35, 0.18, 0.7, 2.6), (1.6, 0.15, 0.8, 0.10, 1.5)):
            da = np.abs((A - a + math.pi) % (2 * math.pi) - math.pi)
            c = c + f * (s(la - da, -0.06, 0.06) * s(le - np.abs(E - e), -0.06, 0.06))[..., None]
    im = bpy.data.images.new("Ciel_" + nom, W, H, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(np.concatenate([c, np.ones((H, W, 1))], 2).astype(np.float32).ravel())
    im.update()
    im.pack()
    return im


def monde(nom, force, rot=0.0):
    w = bpy.data.worlds.new("Monde_" + nom)
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    o, b, t, c, r = (n.new("ShaderNode" + x) for x in ("OutputWorld", "Background", "TexEnvironment", "TexCoord", "Mapping"))
    t.image = ciel(nom)
    r.inputs["Rotation"].default_value = (0, 0, rot)
    b.inputs[1].default_value = force
    for x, y in ((c.outputs["Generated"], r.inputs[0]), (r.outputs[0], t.inputs[0]), (t.outputs[0], b.inputs[0]), (b.outputs[0], o.inputs[0])):
        l.new(x, y)
    return w


# ------------------------------------------------------------------ pose du jeu
def repere(p, X, Y, Z_):
    return Matrix(((X.x, Y.x, Z_.x, p.x), (X.y, Y.y, Z_.y, p.y), (X.z, Y.z, Z_.z, p.z), (0, 0, 0, 1)))


def look_at(p, cible):
    f = (cible - p).normalized()
    d = f.cross(Vector((0, 1, 0))).normalized()
    return repere(p, d, d.cross(f), -f)


def valeurs():
    t = open(LUA, encoding="utf-8").read()
    N = r"([-\d.]+)"
    V = r"\(\s*" + N + r",\s*" + N + r",\s*" + N + r"\s*\)"
    v = lambda g: Vector([float(x) for x in g])
    r = {"main": v(re.search(r"local COUTEAU_MAIN = CFrame\.new" + V, t).groups()), "dir": v(re.search(r"local COUTEAU_DIR = Vector3\.new" + V, t).groups())}
    g = re.search(r"local COUTEAU_ROT = CFrame\.fromMatrix\(Vector3\.zero,\s*Vector3\.new" + V + r",\s*Vector3\.new" + V, t).groups()
    r["rx"], r["ry"] = v(g[:3]), v(g[3:])
    g = re.search(r"brasAccroche\(COUTEAU_MAIN,\s*COUTEAU_MAIN\.Position \+ Vector3\.new" + V + r",\s*Vector3\.new" + V + r",\s*\"Bras\",\s*true,\s*\{\s*L\s*=\s*" + N, t).groups()
    r["grip"], r["coude"], r["L"] = v(g[:3]), v(g[3:6]), float(g[6])
    return r


def importer(f):
    a = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f)
    bpy.context.view_layer.update()
    return [o for o in bpy.data.objects if o not in a and o.type == "MESH"]


def uni(nom, c, met, rug):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*lin(c), 1)
    b.inputs["Metallic"].default_value = met
    b.inputs["Roughness"].default_value = rug
    return m


VAL = valeurs()
S = None
LUM, OBJ = {}, {}
UNIS = {"Teinte_Lame": ((96, 84, 170), 0.5, 0.36), "Corps_Anneau": ((120, 84, 170), 0.5, 0.36), "Corps_Manche": ((44, 44, 48), 0, 0.5), "Corps_Vis": ((200, 200, 204), 1, 0.34)}


def matiere(prefixe):
    """les cartes du jeu ; lueur = émissif x couleur x force (attribut « force » de l'objet)"""
    m = bpy.data.materials.new("Andromeda_PBR")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeBsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc):
        t = n.new("ShaderNodeTexImage")
        f = (CARTES or "") + "_%s.png" % suf
        if not (CARTES and os.path.exists(f)):
            f = os.path.join(ICI, "Andromeda_%s.png" % suf)
        t.image = bpy.data.images.load(f, check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t.outputs[0]
    c = tex("Couleur", False)
    l.new(c, b.inputs["Base Color"])
    l.new(tex("Metal", True), b.inputs["Metallic"])
    l.new(tex("Rugosite", True), b.inputs["Roughness"])
    nm = n.new("ShaderNodeNormalMap")
    l.new(tex("Normale", True), nm.inputs["Color"])
    l.new(nm.outputs[0], b.inputs["Normal"])
    a = n.new("ShaderNodeAttribute")
    a.attribute_type, a.attribute_name = "OBJECT", "force"
    x, y = (n.new("ShaderNodeVectorMath") for _ in range(2))
    x.operation, y.operation = "MULTIPLY", "SCALE"
    l.new(tex("Emissif", False), x.inputs[0])
    l.new(c, x.inputs[1])
    l.new(x.outputs[0], y.inputs[0])
    l.new(a.outputs["Fac"], y.inputs["Scale"])
    l.new(y.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    return m


def scene():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    if CYCLES:
        S.render.engine = "CYCLES"
    else:
        for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try:
                S.render.engine = e
                break
            except TypeError:
                pass
        S.eevee.taa_render_samples = 32
        for k, v in (("use_raytracing", True), ("use_shadows", True), ("use_fast_gi", True)):
            if hasattr(S.eevee, k):
                setattr(S.eevee, k, v)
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
    S.render.image_settings.file_format = "PNG"
    S.render.image_settings.color_mode = "RGBA"
    S.view_settings.view_transform = "Standard"
    S.view_settings.look = "None"
    S.render.use_persistent_data = False                # (la mémoire du PC est partagée : un rendu a déjà été coupé faute de place)
    S.cycles.blur_glossy = 0.6
    S.cycles.sample_clamp_indirect = 3
    LUM["soleil"], LUM["ombre"], LUM["studio"] = monde("soleil", 0.80, 0.6), monde("ombre", 2.1), monde("studio", 1.1)
    LUM["cargo"] = monde("cargo", 2.4)
    LUM["studio2"] = monde("studio", 1.0, 0.70)        # le même studio, tourné : sur les vues penchées, le talon brûlait
    LUM["noir"] = LUM["ombre"]
    # gridlock : recalé sur une vraie capture du jeu (plats, biseau, laiton, crème de la version du 31 décembre 05:00), un peu plus sévère que le jeu
    LUM["gridlock"], LUM["vitrine"] = monde("gridlock", 1.65, 0.6), monde("studio", 1.6, -0.5)        # (tourné d'un demi-radian : sinon le tranchant est tout blanc)
    d = bpy.data.lights.new("Soleil", "SUN")
    d.energy, d.angle, d.color = 2.6, 0.03, (1, 0.96, 0.89)
    o = bpy.data.objects.new("Soleil", d)
    S.collection.objects.link(o)
    o.rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
    LUM["lampe"] = o
    # le couteau
    mat = None if ARGILE else matiere(CARTES)
    OBJ["arme"] = []
    for o in importer(B.FBX):
        o["repos"] = [v for r in o.matrix_world for v in r]
        if o.name.startswith("Marqueur"):
            o.hide_render = True
            continue
        o.data.materials.clear()
        o.data.materials.append(mat or uni("U_" + o.name, *UNIS[o.name]))
        o["groupe"] = next(g for g, l in B.GROUPES.items() if o.name in l)
        OBJ["arme"].append(o)
    # le Classic, avec l'aspect que le serveur lui donne
    X = os.path.join(BL, "textures", "lame_")
    M = {"Bordeaux": uni("Cl_B", (112, 22, 58), 1, 0.35), "Noir": uni("Cl_N", (24, 24, 27), 0, 0.55), "Clair": uni("Cl_C", (236, 239, 243), 1, 0.18),
         "Poli": uni("Cl_P", (196, 201, 209), 1, 0.22), "Acier": uni("Cl_A", (138, 143, 151), 1, 0.35), "Fonce": uni("Cl_F", (26, 27, 31), 1, 0.4),
         "Teinte": uni("Cl_T", (188, 191, 196), 1, 0.3)}
    n, l = M["Teinte"].node_tree.nodes, M["Teinte"].node_tree.links
    b = next(k for k in n if k.type == "BSDF_PRINCIPLED")
    for suf, prise in (("couleur", "Base Color"), ("rugosite", "Roughness")):
        t = n.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(X + suf + ".png")
        t.image.colorspace_settings.name = "sRGB" if suf == "couleur" else "Non-Color"
        l.new(t.outputs[0], b.inputs[prise])
    OBJ["classic"] = []
    for o in importer(os.path.join(BL, "Knife.fbx")):
        o["repos"] = [v for r in o.matrix_world for v in r]
        if o.name.startswith(("Marqueur", "Reflet")):
            o.hide_render = True
            continue
        o.data.materials.clear()
        o.data.materials.append(next(M[k] for k in M if k in o.name))
        OBJ["classic"].append(o)
    peau = uni("Peau", (204, 142, 105), 0, 0.8)
    OBJ["bras"] = []
    for o in importer(os.path.join(BL, "Bras.fbx")):
        o["repos"] = [v for r in o.matrix_world for v in r]
        o.hide_render = True
        if not o.name.startswith("Marqueur"):
            o.data.materials.clear()
            o.data.materials.append(peau)
            OBJ["bras"].append(o)


def repos(o):
    v = list(o["repos"])
    return Matrix([v[i:i + 4] for i in (0, 4, 8, 12)])


def poser(arme, pose, jeu):
    p = dict(pose)
    mx, my, ro = p.pop("mx", 0.0), p.pop("my", 0.0), p.pop("Ro", 0.0)
    dec = Vector((mx, my, 0))
    F = Matrix.Identity(4)
    if jeu:
        F = C_CAM @ Matrix.Translation(VAL["main"] + dec) @ repere(Vector((0, 0, 0)), VAL["rx"].normalized(), VAL["ry"].normalized(), -VAL["dir"].normalized()) @ L_MOD
        gr = VAL["main"] + VAL["grip"] + dec
        cadre = look_at(gr, gr - VAL["coude"].normalized())
        for o in OBJ["bras"]:
            o.matrix_world = C_CAM @ cadre @ L_MOD @ Matrix.Diagonal((1, VAL["L"] / 4.8, 1, 1)) @ repos(o)
    F = F @ B.pivot((0, 0, 0), (0, 1, 0), ro)      # le couteau roule autour de sa lame, dans la main
    force = p.pop("force", 1.0)
    G_ = B.matrices(**p)
    for k in ("arme", "classic"):
        for o in OBJ[k]:
            o.hide_render = k != arme
            o["force"] = float(force)
            o.matrix_world = F @ (G_[o["groupe"]] if k == "arme" else Matrix.Identity(4)) @ repos(o)
    for o in OBJ["bras"]:
        o.hide_render = not jeu


def camera(M, fov=None, ortho=None):
    c = bpy.data.cameras.new("Cam")
    o = bpy.data.objects.new("Cam", c)
    S.collection.objects.link(o)
    o.matrix_world = M
    c.clip_start, c.clip_end = 0.02, 200
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho
    else:
        c.sensor_fit, c.angle_y = "VERTICAL", math.radians(fov)
    return o


def tirer(cam, w, h, cadre=None, ech=1, n=128):
    r = S.render
    S.camera = cam
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100 * ech
    S.cycles.samples = n
    r.use_border = r.use_crop_to_border = bool(cadre)
    if cadre:
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = cadre[0] / w, cadre[2] / w, 1 - cadre[3] / h, 1 - cadre[1] / h
    f = os.path.join(bpy.app.tempdir, "tir.png")
    r.filepath = f
    bpy.ops.render.render(write_still=True)
    return lire(f)


def lire(f):
    im = bpy.data.images.load(f, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1].copy()
    bpy.data.images.remove(im)
    return a


def ecrire(a, f):
    os.makedirs(os.path.dirname(f), exist_ok=True)
    a = np.clip(a, 0, 1)
    h, w = a.shape[:2]
    im = bpy.data.images.new("ecrit", w, h, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.concatenate([a[::-1, :, :3], np.ones((h, w, 1))], 2).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = f, "PNG"
    im.save()
    bpy.data.images.remove(im)
    print("IMAGE", f, flush=True)


def dilater(m, r):
    """masque gonflé d'un disque de rayon r px (adouci)"""
    k = int(math.ceil(r))
    m = np.pad(m, k, mode="edge")
    o = m.copy()
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            t = np.clip(r + 0.5 - math.hypot(i, j), 0, 1)
            if t > 0:
                o = np.maximum(o, t * np.roll(m, (i, j), (0, 1)))
    return o[k:-k, k:-k]


def decor(nom, cadre, ech):
    """un fond de jeu simple : ciel et sol, flous comme un décor lointain"""
    g, h, d, b = cadre
    Y, X = np.mgrid[h:b:1 / ech, g:d:1 / ech][:, :int((b - h) * ech), :int((d - g) * ech)]
    s = lambda x, a, c: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (c - a), 0, 1))[..., None]
    c = lambda *v: np.array(v, np.float32) / 255
    n = 0.5 + 0.5 * np.sin(X / 210 + 1.3 * np.sin(Y / 90)) * np.sin(Y / 47 + X / 520)
    if nom == "gridlock":
        a = c(200, 222, 248) + (c(214, 230, 250) - c(200, 222, 248)) * (0.6 * n[..., None])
        a = a + (c(120, 160, 240) - a) * (np.clip(1 - np.abs((X + 0.45 * Y) % 260 - 130) / 2.5, 0, 1) * 0.5)[..., None]
        a = a + (c(60, 210, 230) - a) * (1 - s(Y, 536, 546))
    elif nom == "soleil":
        a = c(196, 176, 142) + (c(222, 202, 166) - c(196, 176, 142)) * s(Y, 560, 1080)
        a = a + (c(178, 156, 124) - a) * (0.35 * n[..., None])
        a = a + (c(158, 196, 228) - a) * (1 - s(Y, 536, 546))
    else:
        a = c(58, 62, 72) + (c(80, 84, 94) - c(58, 62, 72)) * s(Y, 560, 1080)
        a = a + (c(48, 50, 60) - a) * (0.4 * n[..., None])
    return a


def icone(a, n=1024):
    """carré sur fond transparent, couteau en diagonale, cadré au plus juste"""
    y, x = np.nonzero(a[..., 3] > 0.02)
    w = int(max(np.ptp(x), np.ptp(y)) * 1.06)
    x0, y0 = int((x.min() + x.max()) / 2 - w / 2), int((y.min() + y.max()) / 2 - w / 2)
    q = np.zeros((w, w, 4), np.float32)
    im = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    ys, xs = slice(max(y0, 0), min(y0 + w, a.shape[0])), slice(max(x0, 0), min(x0 + w, a.shape[1]))
    q[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = im[ys, xs]
    c, al = reduire(q[..., :3], n), reduire(np.repeat(q[..., 3:], 3, 2), n)[..., :1]
    c = np.where(al > 1e-3, c / np.maximum(al, 1e-3), 0)
    im = bpy.data.images.new("icone", n, n, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(np.clip(np.dstack([c, al]), 0, 1)[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = ICONE, "PNG"
    im.save()
    bpy.data.images.remove(im)
    print("IMAGE", ICONE, flush=True)


def vue(nom, v):
    cam, pose, lum, cadre, ech = v[:5]
    arme = v[5] if len(v) > 5 else "arme"
    t0 = time.time()
    jeu = cam == "jeu"
    poser(arme, pose, jeu)
    S.world = LUM[lum]
    LUM["lampe"].hide_render = lum not in ("soleil", "gridlock")
    LUM["lampe"].data.energy = 3.6 if lum == "gridlock" else 2.6
    if jeu:
        c = camera(Matrix.Rotation(math.pi / 2, 4, "X"), 80)
        a = tirer(c, 1920, 1080, cadre, ech, 64 if ech == 1 else N_ECH)
        for o in OBJ["bras"]:
            o.is_holdout = True
        k = tirer(c, 1920, 1080, cadre, ech, 16)[..., 3]
        for o in OBJ["bras"]:
            o.is_holdout = False
        if lum == "noir":                            # silhouette seule : le couteau en noir, le bras en gris
            f = np.ones(a.shape[:2] + (3,), np.float32) * 0.93
            f = f + (0.72 - f) * np.clip(a[..., 3:] - k[..., None], 0, 1)
            ecrire(f * (1 - k[..., None]), os.path.join(SORTIE, nom + ".png"))
            print("  %-20s %.1f s" % (nom, time.time() - t0), flush=True)
            return
        im = decor(lum, cadre, ech)
        tout = a[..., 3]
        e = 1.7 * ech
        trait = np.maximum(dilater(tout, e) - tout, 0)
        entre = np.clip(np.minimum(dilater(k, 0.9 * ech), dilater(np.clip(tout - k, 0, 1), 0.9 * ech)), 0, 1)
        rgb = a[..., :3]
        im = im * (1 - tout[..., None]) + rgb * tout[..., None]
        im = im * (1 - np.clip(trait + entre, 0, 1)[..., None])
        ecrire(im, os.path.join(SORTIE, nom + ".png"))
    else:
        U_, V_, W_ = (Vector([float(k) for k in r]) for r in Fo.BASE)
        m3 = lambda u, v, w=0.0: Vector([float(k) for k in Fo.vers_modele((u, v, w))])
        mil = m3(1.35, 0.52)
        # (direction de l'oeil en u, v, w ; cible ; distance ; champ vertical ; roulis ; taille)
        s = cadre[0] if cam == "profil" else 1
        d, c, dist, fov, roul, (w, h) = {
            "profil": ((0, 0, s), mil, 9, None, 0, (1500, 1000)), "photo": ((0, 0, -1), mil, 9, None, 0, (1000, 1000)),
            "icone": ((0.10, 0.20, 1.0), mil, 9, 26.0, 166, (1500, 1500)),        # comme les autres icônes : pointe en bas à gauche, anneau en haut à droite
            "hero": ((0.16, 0.24, 1.0), mil, 9, 18.5, -10, (1500, 1000)),
            "galaxie": ((0.05, 0.12, 1.0), m3(2.45, 0.42), 6, 14.5, 0, (1200, 1200)),
            "garde": ((-0.10, 0.20, 1.0), m3(1.72, -0.05), 6, 9.5, 0, (1200, 1000)),
            "anneau": ((-0.25, 0.22, 1.0), m3(0.06, 0.0), 6, 11.0, 0, (1200, 1000)),
            "manche": ((0.06, 0.20, 1.0), m3(1.00, -0.12), 6, 10.5, 0, (1500, 800)),
            "tranche": ((0.05, 1.0, 0.45), mil, 9, 15.0, 0, (1500, 700)),
            "dessus": ((0.10, -1.0, 0.45), mil, 9, 15.0, 0, (1500, 700))}[cam]
        d = (U_ * d[0] + V_ * d[1] + W_ * d[2]).normalized()
        Xc = V_.cross(d).normalized() if cam not in ("dessus", "tranche") else (-W_ if cam == "tranche" else W_).cross(d).normalized()
        if (Xc.dot(U_) < 0) and cam not in ("profil", "photo", "dessus"):
            Xc = -Xc
        Yc = d.cross(Xc)
        p = c + d * dist
        M = Matrix(((Xc.x, Yc.x, d.x, p.x), (Xc.y, Yc.y, d.y, p.y), (Xc.z, Yc.z, d.z, p.z), (0, 0, 0, 1))) @ Matrix.Rotation(math.radians(roul), 4, "Z")
        if cam == "photo":                          # exactement le cadre de la référence : 2000 pixels de côté, vue du flanc w-
            an = math.radians(69.0)
            Xc, Yc = U_ * math.cos(an) + V_ * math.sin(an), U_ * math.sin(an) - V_ * math.cos(an)
            k = Fo.ECHELLE / 1000
            p = m3(0, 0) + Xc * (1000 - 338.9) * k - Yc * (1000 - 1681.2) * k - W_ * 9
            M = Matrix(((Xc.x, Yc.x, -W_.x, p.x), (Xc.y, Yc.y, -W_.y, p.y), (Xc.z, Yc.z, -W_.z, p.z), (0, 0, 0, 1)))
        a = tirer(camera(M, fov=fov, ortho=None if fov else (4.1 if cam != "photo" else 2 * Fo.ECHELLE)), w, h, n=48)
        if cam == "photo":
            np.save(os.path.join(B.CACHE, "photo.npy"), (a * 255).astype(np.uint8))
        if cam == "icone":
            icone(a)
            print("  %-20s %.1f s" % (nom, time.time() - t0), flush=True)
            return
        H, W = a.shape[:2]
        Y, X = np.mgrid[0:H, 0:W]
        q = np.clip(np.hypot((X - W * 0.5) / W, (Y - H * 0.45) / H) / 0.72, 0, 1)[..., None]
        im = np.array((96, 104, 118), np.float32) / 255 * (1 - q) + np.array((38, 41, 50), np.float32) / 255 * q
        ecrire(im * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:], os.path.join(SORTIE, nom + ".png"))
    print("  %-20s %.1f s" % (nom, time.time() - t0), flush=True)




def ecrire_textes(W, H, lignes):
    """tous les textes d'un coup, en blanc sur transparent. lignes = [(x, y, taille, texte, gras)]"""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = 12
    s.cycles.use_denoising = False
    s.render.film_transparent = True
    s.view_settings.view_transform = "Standard"
    s.render.image_settings.color_mode = "RGBA"
    s.render.resolution_x, s.render.resolution_y = W, H
    m = bpy.data.materials.new("T")
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    e, o = n.new("ShaderNodeEmission"), n.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(e.outputs[0], o.inputs[0])
    for x, y, t, txt, gras in lignes:
        c = bpy.data.curves.new("t", "FONT")
        c.body, c.size = txt, t
        c.offset = 0.35 if gras else 0.0
        c.materials.append(m)
        ob = bpy.data.objects.new("t", c)
        s.collection.objects.link(ob)
        ob.location = (x, -y, 0)
    k = bpy.data.cameras.new("c")
    k.type, k.ortho_scale = "ORTHO", max(W, H)
    k.clip_end = 1000
    ko = bpy.data.objects.new("c", k)
    s.collection.objects.link(ko)
    ko.location = (W / 2, -H / 2, 100)
    s.camera = ko
    f = os.path.join(bpy.app.tempdir, "textes.png")
    s.render.filepath = f
    bpy.ops.render.render(write_still=True)
    return lire(f)[..., 3]


def reduire(a, w):
    """réduction par moyenne de surface (largeur w)"""
    k = a.shape[1] / w
    h = int(round(a.shape[0] / k))
    b = a[..., :3]
    for ax, n in ((0, h), (1, w)):
        c = np.concatenate([np.zeros_like(np.take(b, [0], ax)), np.cumsum(b, ax, dtype=np.float64)], ax)
        x = np.linspace(0, b.shape[ax], n + 1)
        i = np.minimum(np.floor(x).astype(int), b.shape[ax] - 1)
        t = (x - i).reshape([-1 if q == ax else 1 for q in range(3)])
        v = np.take(c, i, ax) * (1 - t) + np.take(c, i + 1, ax) * t
        b = (np.take(v, range(1, n + 1), ax) - np.take(v, range(0, n), ax)) / (b.shape[ax] / n)
    return b.astype(np.float32)


if __name__ == "__main__":
    noms = [a for a in ARGS if "=" not in a and a != "argile"]
    noms = [k for a in noms for k in LOTS.get(a, [a])]
    liste = [n for n in VUES if not noms or n in noms]
    if liste:
        scene()
        for n in liste:
            vue(n, VUES[n])
