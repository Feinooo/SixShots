# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau BIG CATCH (identifiants « BigCatch ») : LES RENDUS, depuis le FBX livré et les cartes livrées (rien d'autre).
Lancer : "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P rendre_bigcatch.py [-- vues...] [dossier=<sortie>] [source=<dossier>] [avant=<dossier>]
  vues : les noms de VUES ci-dessous, ou « planche » (assemble planche_bigcatch.png). Rien = tout.
  source : prend le FBX et les 4 cartes dans un autre dossier (une ancienne version). « avant_apres » assemble planche_avant_apres.png avec les vues
  déjà rendues de l'ancienne version (avant=<dossier>) et celles de rendus/.

La vue de jeu est celle du jeu : pose, caméra (champ vertical 80°) et bras lus dans ArenaJeu.client.lua, 1920 x 1080.
« taille » = recadrage, 1 pixel d'image = 1 pixel d'écran ; « gros » = la même vue, 3 fois plus fine.
Contour noir : celui du jeu (Highlight), refait à partir des masques du couteau et du bras. Ciels : images HDR calculées ici.
"""
import bpy, os, sys, math, re, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import build_bigcatch as B
BL = os.path.normpath(os.path.join(ICI, "..", ".."))
LUA = os.path.join(BL, "..", "src", "StarterPlayerScripts", "ArenaJeu.client.lua")
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = next((a[8:] for a in ARGS if a.startswith("dossier=")), os.path.join(ICI, "rendus"))
SOURCE = next((a[7:] for a in ARGS if a.startswith("source=")), None)
AVANT = next((a[6:] for a in ARGS if a.startswith("avant=")), None)
if SOURCE:
    B.ICI, B.FBX = SOURCE, os.path.join(SOURCE, "Knife_BigCatch.fbx")
C_CAM = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # caméra Roblox -> monde Blender
L_MOD = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # modèle Blender -> repère de l'outil
lin = B.lin

# ------------------------------------------------------------------ LES VUES
# (caméra, pose, lumière, recadrage (g, h, d, b) en px d'écran, finesse)
REPOS = {}
TOUR = lambda a, **k: dict(T=a, Av=0.85, mx=0.95, my=-1.10, **k)        # main baissée et écartée pendant les tours (DA §2.4)
T, G, GR = (780, 570, 1240, 950), (830, 585, 1190, 945), (760, 440, 1620, 1080)
VUES = {
    "taille_soleil": ("jeu", REPOS, "soleil", T, 1), "taille_ombre": ("jeu", REPOS, "ombre", T, 1), "taille_gridlock": ("jeu", REPOS, "gridlock", T, 1),
    "gros_soleil": ("jeu", REPOS, "soleil", G, 3), "gros_ombre": ("jeu", REPOS, "ombre", G, 3), "gros_gridlock": ("jeu", REPOS, "gridlock", G, 3),
    "taille_cargo": ("jeu", REPOS, "cargo", T, 1), "gros_cargo": ("jeu", REPOS, "cargo", G, 3),
    "classic_soleil": ("jeu", REPOS, "soleil", T, 1, "classic"), "classic_gros": ("jeu", REPOS, "soleil", G, 3, "classic"),
    "tour_060": ("jeu", TOUR(60), "soleil", GR, 1), "tour_150": ("jeu", TOUR(150), "soleil", GR, 1), "tour_270": ("jeu", TOUR(270), "soleil", GR, 1),
    "tour_060_ombre": ("jeu", TOUR(60), "ombre", GR, 1), "tour_150_gridlock": ("jeu", TOUR(150), "gridlock", GR, 1), "tour_270_ombre": ("jeu", TOUR(270), "ombre", GR, 1),
    "tour_060_gridlock": ("jeu", TOUR(60), "gridlock", GR, 1), "tour_270_gridlock": ("jeu", TOUR(270), "gridlock", GR, 1),
    "gros_060_gridlock": ("jeu", TOUR(60), "gridlock", (900, 620, 1400, 1080), 2), "gros_150_gridlock": ("jeu", TOUR(150), "gridlock", (980, 520, 1480, 840), 2),
    "gros_270_gridlock": ("jeu", TOUR(270), "gridlock", (900, 520, 1400, 840), 2),
    "roule_20_gridlock": ("jeu", dict(Ro=20), "gridlock", G, 3), "roule_m20_gridlock": ("jeu", dict(Ro=-20), "gridlock", G, 3),
    "silhouette": ("jeu", REPOS, "noir", G, 3), "taille_silhouette": ("jeu", REPOS, "noir", T, 1),
    "roule_20": ("jeu", dict(Ro=20), "soleil", G, 3), "roule_m20": ("jeu", dict(Ro=-20), "soleil", G, 3),
    "profil_recto": ("profil", REPOS, "studio", (-1,), 1), "profil_verso": ("profil", REPOS, "studio", (1,), 1),
    "hero": ("hero", REPOS, "studio", None, 1), "detail_tete": ("detail", REPOS, "studio", None, 1), "detail_queue": ("detail_q", REPOS, "studio", None, 1),
    "dos": ("dos", REPOS, "studio", None, 1), "face": ("face", REPOS, "studio", None, 1),
    "icone": ("icone", REPOS, "vitrine", None, 1),
}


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


def scene():
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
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
    S.render.image_settings.file_format = "PNG"
    S.render.image_settings.color_mode = "RGBA"
    S.view_settings.view_transform = "Standard"
    S.view_settings.look = "None"
    S.render.use_persistent_data = True
    S.cycles.blur_glossy = 0.6
    S.cycles.sample_clamp_indirect = 3
    LUM["soleil"], LUM["ombre"], LUM["studio"] = monde("soleil", 0.80, 0.6), monde("ombre", 2.1), monde("studio", 1.1)
    LUM["cargo"] = monde("cargo", 2.4)
    LUM["noir"] = LUM["ombre"]
    # gridlock : recalé sur une vraie capture du jeu (plats, biseau, laiton, crème de la version du 31 décembre 05:00), un peu plus sévère que le jeu
    LUM["gridlock"], LUM["vitrine"] = monde("gridlock", 1.65, 0.6), monde("studio", 1.75)
    d = bpy.data.lights.new("Soleil", "SUN")
    d.energy, d.angle, d.color = 2.6, 0.03, (1, 0.96, 0.89)
    o = bpy.data.objects.new("Soleil", d)
    S.collection.objects.link(o)
    o.rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
    LUM["lampe"] = o
    # le couteau
    mat = B.matiere()
    OBJ["bigcatch"] = []
    for o in importer(B.FBX):
        o["repos"] = [v for r in o.matrix_world for v in r]
        if o.name.startswith("Marqueur"):
            o.hide_render = True
            continue
        o.data.materials.clear()
        o.data.materials.append(mat)
        o["groupe"] = next(g for g, l in B.GROUPES.items() if o.name in l)
        OBJ["bigcatch"].append(o)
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
    G_ = B.matrices(**p)
    for k in ("bigcatch", "classic"):
        for o in OBJ[k]:
            o.hide_render = k != arme
            o.matrix_world = F @ (G_[o["groupe"]] if k == "bigcatch" else Matrix.Identity(4)) @ repos(o)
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
    o = m.copy()
    k = int(math.ceil(r))
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            t = np.clip(r + 0.5 - math.hypot(i, j), 0, 1)
            if t > 0:
                o = np.maximum(o, t * np.roll(m, (i, j), (0, 1)))
    return o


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


def icone(a):
    """carré 512 sur fond transparent, couteau en diagonale, cadré au plus juste -> BigCatch_Icone.png (à côté des textures)"""
    y, x = np.nonzero(a[..., 3] > 0.02)
    w = int(max(np.ptp(x), np.ptp(y)) * 1.06)
    x0, y0 = int((x.min() + x.max()) / 2 - w / 2), int((y.min() + y.max()) / 2 - w / 2)
    q = np.zeros((w, w, 4), np.float32)
    im = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    ys, xs = slice(max(y0, 0), min(y0 + w, a.shape[0])), slice(max(x0, 0), min(x0 + w, a.shape[1]))
    q[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = im[ys, xs]
    c, al = reduire(q[..., :3], 512), reduire(np.repeat(q[..., 3:], 3, 2), 512)[..., :1]
    c = np.where(al > 1e-3, c / np.maximum(al, 1e-3), 0)
    im = bpy.data.images.new("icone", 512, 512, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(np.clip(np.dstack([c, al]), 0, 1)[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = os.path.join(ICI if os.path.basename(SORTIE) == "rendus" else SORTIE, "BigCatch_Icone.png"), "PNG"
    im.save()
    bpy.data.images.remove(im)


def vue(nom, v):
    cam, pose, lum, cadre, ech = v[:5]
    arme = v[5] if len(v) > 5 else "bigcatch"
    t0 = time.time()
    jeu = cam == "jeu"
    poser(arme, pose, jeu)
    S.world = LUM[lum]
    LUM["lampe"].hide_render = lum not in ("soleil", "gridlock")
    LUM["lampe"].data.energy = 3.6 if lum == "gridlock" else 2.6
    if jeu:
        c = camera(Matrix.Rotation(math.pi / 2, 4, "X"), 80)
        a = tirer(c, 1920, 1080, cadre, ech, 256 if ech == 1 else 160)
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
        rgb = a[..., :3] * tout[..., None] if False else a[..., :3]
        im = im * (1 - tout[..., None]) + rgb * tout[..., None]
        im = im * (1 - np.clip(trait + entre, 0, 1)[..., None])
        ecrire(im, os.path.join(SORTIE, nom + ".png"))
    else:
        if cam == "profil":                          # comme à l'écran : pointe à gauche (recto) ou à droite (verso)
            s = cadre[0]
            X, Y_, Zc = Vector((0, -s, 0)), Vector((0, 0, -1)), Vector((s, 0, 0))
            M = Matrix(((X.x, Y_.x, Zc.x, 6 * s), (X.y, Y_.y, Zc.y, -1.08), (X.z, Y_.z, Zc.z, -0.26), (0, 0, 0, 1)))
            a = tirer(camera(M, ortho=2.30), 1500, 1200, n=192)
        else:
            d, c, dist, fov, roul, (w, h) = {
                "icone": ((-1.0, -0.42, -0.42), (0, -1.08, -0.26), 9, 19.0, -10, (1500, 1500)),   # même caméra que le papillon ; pointe et anneau sur la même diagonale
                "hero": ((-1.0, -0.50, -0.40), (0, -1.08, -0.26), 9, 15.5, -14, (1600, 1200)),
                "detail": ((-1.0, -0.35, -0.30), (0, -0.46, -0.52), 6, 10.0, 0, (1600, 1200)),
                "detail_q": ((-1.0, -0.20, 0.28), (0, -0.86, 0.10), 6, 9.5, 0, (1600, 1200)),
                "dos": ((-0.55, 1.0, -0.10), (0, -0.60, -0.26), 9, 13.0, 0, (1200, 1200)),
                "face": ((-0.45, -1.0, -0.55), (0, -0.80, -0.36), 9, 13.0, 0, (1200, 1200))}[cam]
            d, c = Vector(d).normalized(), Vector(c)
            Xc = Vector((0, 0, -1)).cross(d).normalized()
            Yc = d.cross(Xc)
            p = c + d * dist
            M = Matrix(((Xc.x, Yc.x, d.x, p.x), (Xc.y, Yc.y, d.y, p.y), (Xc.z, Yc.z, d.z, p.z), (0, 0, 0, 1))) @ Matrix.Rotation(math.radians(roul), 4, "Z")
            a = tirer(camera(M, fov=fov), w, h, n=224)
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


# ------------------------------------------------------------------ PLANCHE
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


def avant_apres():
    """rendus/planche_avant_apres.png : l'ancienne version (dossier avant=) à gauche, la nouvelle à droite, mêmes vues, même lumière"""
    L = lambda d, n: lire(os.path.join(d, n + ".png"))[..., :3]
    ap = os.path.join(ICI, "rendus")
    W, mg, e = 2400, 40, 24
    blocs, txt = [], [(mg, 62, 46, "BIG CATCH : AVANT / APRÈS", True), (mg + 760, 62, 24, "l'acier, l'anneau, la bavette ; lumière de GRIDLOCK recalée sur une capture du jeu", False)]
    y = 118
    def rang(t, noms, l=None):
        nonlocal y
        txt.append((mg, y + 4, 25, t, True))
        y += 20
        x, hm = mg, 0
        for d, n, leg in noms:
            a = L(d, n)
            if l and l != a.shape[1]:
                a = reduire(a, l)
            blocs.append((x, y, a))
            txt.append((x + 4, y + a.shape[0] + 24, 19, leg, False))
            x += a.shape[1] + e
            hm = max(hm, a.shape[0])
        y += hm + 68
    rang("AU SOLEIL DE GRIDLOCK, TAILLE RÉELLE (1920 x 1080, 1 pixel = 1 pixel)", [(AVANT, "taille_gridlock", "avant"), (ap, "taille_gridlock", "après"),
         (AVANT, "taille_silhouette", "silhouette avant"), (ap, "taille_silhouette", "silhouette après")])
    rang("LA MÊME VUE, 3 FOIS PLUS FINE", [(AVANT, "gros_gridlock", "avant"), (ap, "gros_gridlock", "après")], 1080)
    for g in (60, 150, 270):
        rang("EN ROTATION, %d° (2 fois plus fin)" % g, [(AVANT, "gros_%03d_gridlock" % g, "avant"), (ap, "gros_%03d_gridlock" % g, "après")], 1000)
    rang("SOLEIL SUR SABLE, OMBRE, HANGAR DE PORT CARGO", [(d, n, "%s, %s" % (q, m)) for n, m in (("taille_soleil", "sable"), ("taille_ombre", "ombre")) for d, q in ((AVANT, "avant"), (ap, "après"))])
    rang("HANGAR DE PORT CARGO", [(AVANT, "gros_cargo", "avant"), (ap, "gros_cargo", "après")], 1080)
    rang("SILHOUETTE", [(AVANT, "silhouette", "avant"), (ap, "silhouette", "après")], 1080)
    H = int(y + 10)
    im = np.zeros((H, W, 3), np.float32)
    im[:] = np.array((24, 25, 30), np.float32) / 255
    for x, yy, a in blocs:
        im[yy:yy + a.shape[0], x:x + a.shape[1]] = a[:, :W - x]
    t = ecrire_textes(W, H, txt)[..., None]
    ecrire(im * (1 - t) + np.array((232, 232, 236), np.float32) / 255 * t, os.path.join(ap, "planche_avant_apres.png"))


def planche():
    R = lambda n: lire(os.path.join(SORTIE, n + ".png"))[..., :3]
    W = 2400
    mg, e = 40, 20
    blocs, txt = [], []
    y = 118
    txt += [(mg, 62, 46, "BIG CATCH", True), (mg + 330, 62, 24, "karambit en leurre de pêche, EPIC : modèle et textures livrés, rendus depuis le FBX", False)]

    def titre(t):
        nonlocal y
        txt.append((mg, y + 4, 25, t, True))
        y += 20

    def rang(noms, larg=None, haut=None):
        """images côte à côte : (nom, légende). larg = largeur imposée (None : taille d'origine, pixel pour pixel)"""
        nonlocal y
        x, hm = mg, 0
        for (n, leg), l in zip(noms, larg or [None] * len(noms)):
            a = R(n)
            if l and l != a.shape[1]:
                a = reduire(a, l)
            blocs.append((x, y, a))
            txt.append((x + 4, y + a.shape[0] + 24, 19, leg, False))
            x += a.shape[1] + e
            hm = max(hm, a.shape[0])
        y += hm + 68
    titre("DANS LE JEU, TAILLE RÉELLE (écran 1920 x 1080, 1 pixel = 1 pixel)")
    rang([("taille_soleil", "au soleil"), ("taille_ombre", "à l'ombre"), ("taille_gridlock", "sous le ciel très clair de GRIDLOCK"), ("classic_soleil", "le Classic, au même endroit")])
    titre("LA MÊME VUE, PLUS GROS")
    rang([("gros_soleil", "au soleil"), ("gros_ombre", "à l'ombre"), ("gros_gridlock", "ciel très clair")], [760, 760, 760])
    titre("EN ROTATION AUTOUR DE L'ANNEAU, TAILLE RÉELLE (avancé de 0,85, main baissée)")
    rang([("tour_060", "Tour 60"), ("tour_150", "Tour 150"), ("tour_270", "Tour 270")], [760, 760, 760])
    rang([("tour_060_ombre", "Tour 60, à l'ombre"), ("tour_150_gridlock", "Tour 150, ciel très clair"), ("tour_270_ombre", "Tour 270, à l'ombre")], [760, 760, 760])
    titre("L'INSPECTION ROULE DE 20° : LES ÉCAILLES CHANGENT")
    rang([("roule_m20", "roulé de -20°"), ("gros_soleil", "droit"), ("roule_20", "roulé de 20°")], [760, 760, 760])
    titre("DE PRÈS")
    rang([("hero", "entier"), ("detail_tete", "la tête mord l'anneau")], [1150, 1150])
    rang([("detail_queue", "la queue serre la lame"), ("classic_gros", "le Classic, au même endroit")], [1150, 862])
    rang([("dos", "le dos"), ("face", "de face : la bavette")], [1150, 1150])
    titre("DE CÔTÉ")
    rang([("profil_recto", "recto"), ("profil_verso", "verso")], [1150, 1150])
    H = int(y + 10)
    im = np.zeros((H, W, 3), np.float32)
    im[:] = np.array((24, 25, 30), np.float32) / 255
    for x, yy, a in blocs:
        im[yy:yy + a.shape[0], x:x + a.shape[1]] = a[:, :W - x]
    t = ecrire_textes(W, H, txt)[..., None]
    ecrire(im * (1 - t) + np.array((232, 232, 236), np.float32) / 255 * t, os.path.join(ICI, "rendus", "planche_bigcatch.png"))


if __name__ == "__main__":
    noms = [a for a in ARGS if "=" not in a]
    liste = [n for n in VUES if not noms or n in noms]
    if liste:
        scene()
        for n in liste:
            vue(n, VUES[n])
    if not noms or "planche" in noms:
        planche()
    if "avant_apres" in noms:
        avant_apres()
