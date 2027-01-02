# -*- coding: utf-8 -*-
"""
SIX SHOTS, couteau BLACKTHORN : LES RENDUS, depuis le FBX livré et les cartes livrées. La vue de jeu est celle du jeu : pose, champ 80° et bras lus
dans ArenaJeu.client.lua. Mêmes ciels, même contour noir, même cadrage d'icône que blender/couteaux/monarch/rendre_monarch.py.
  bash blender/bundles/lancer_blender.sh <ici>/rendre_blackthorn.py -- vues... [dossier=<sortie>] [peau=<couleur>] [n=<échantillons>] [cycles]
  vues : les noms de VUES, des groupes (jeu, pres, mouvement), photo (comparaison, dossier PRIVÉ), ou « planche ». EEVEE ; « cycles » = 64 au plus.
"""
import bpy, os, sys, math, re, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import build_blackthorn as B
BL = os.path.normpath(os.path.join(ICI, "..", "..", ".."))
LUA = os.path.join(BL, "..", "src", "StarterPlayerScripts", "ArenaJeu.client.lua")
PRIVE = "C:/Users/User/Documents/SixShots_fichiers_prives/skins_v3/blackthorn_couteau/"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d: next((a[len(k) + 1:] for a in ARGS if a.startswith(k + "=")), d)
SORTIE = opt("dossier", os.path.join(ICI, "rendus"))
CYCLES = "cycles" in ARGS
N_ECH = min(int(opt("n", 48)), 64)
C_CAM = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # caméra Roblox -> monde Blender
L_MOD = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # modèle Blender -> repère de l'outil


def lin(c):
    return tuple(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)


# ------------------------------------------------------------------ LES VUES
REPOS = {}
T, G, GR = (740, 590, 1260, 890), (790, 640, 1250, 880), (560, 420, 1420, 1080)
BAS, INV = dict(Ba=180), dict(Av=0.9, Pi=180)
VUES = {
    "taille_soleil": ("jeu", REPOS, "soleil", T, 1), "taille_ombre": ("jeu", REPOS, "ombre", T, 1), "taille_gridlock": ("jeu", REPOS, "gridlock", T, 1),
    "gros_soleil": ("jeu", REPOS, "soleil", G, 3), "gros_ombre": ("jeu", REPOS, "ombre", G, 3), "gros_gridlock": ("jeu", REPOS, "gridlock", G, 3),
    "classic_soleil": ("jeu", REPOS, "soleil", T, 1, "classic"), "classic_gros": ("jeu", REPOS, "soleil", G, 3, "classic"), "classic_ombre": ("jeu", REPOS, "ombre", T, 1, "classic"),
    "classic_gros_ombre": ("jeu", REPOS, "ombre", G, 3, "classic"),
    "jeu_bas": ("jeu", BAS, "soleil", GR, 1), "jeu_inverse": ("jeu", INV, "soleil", GR, 1), "jeu_braise": ("jeu", REPOS, "ombre", G, 3, "braise"),
    "profil_recto": ("profil", REPOS, "studio", (-1,), 1), "profil_verso": ("profil", REPOS, "studio", (1,), 1),
    "hero": ("hero", REPOS, "studio", None, 1), "detail_talon": ("detail", REPOS, "studio", None, 1), "detail_lame": ("detail_l", REPOS, "studio", None, 1), "detail_bout": ("detail_b", REPOS, "studio", None, 1),
    "dos": ("chant", REPOS, "studio", None, 1),
    "icone": ("icone", REPOS, "vitrine", None, 1),
}
GROUPES_VUES = {"jeu": ["taille_soleil", "taille_ombre", "gros_soleil", "gros_ombre"], "pres": ["profil_recto", "detail_talon", "detail_lame", "detail_bout", "hero"],
                "mouvement": ["jeu_bas", "jeu_inverse", "jeu_braise"]}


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
    elif nom == "ombre":
        c = m(L(86, 92, 104), L(58, 62, 72), s(z, 0.0, 0.8))
        c = m(c, L(74, 70, 66), s(-z, -0.02, 0.05))
        c = m(c, L(214, 226, 240) * 1.3, s(np.cos(A - 3.9), 0.86, 0.93) * s(z, 0.0, 0.04) * (1 - s(z, 0.42, 0.50)))
        c = m(c, L(150, 168, 196), s(n, 0.2, 0.6) * s(z, 0.45, 0.6) * 0.6)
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
    if CYCLES:
        S.render.engine = "CYCLES"
    else:
        for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
            try:
                S.render.engine = e
                break
            except TypeError:
                pass
        S.eevee.taa_render_samples = N_ECH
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
    S.render.use_persistent_data = True
    S.cycles.blur_glossy = 0.6
    S.cycles.sample_clamp_indirect = 3
    LUM["soleil"], LUM["ombre"], LUM["studio"] = monde("soleil", 0.80, 0.6), monde("ombre", 2.1), monde("studio", 1.1)
    LUM["gridlock"], LUM["vitrine"] = monde("gridlock", 1.15, 0.6), monde("studio", 1.75)
    d = bpy.data.lights.new("Soleil", "SUN")
    d.energy, d.angle, d.color = 2.6, 0.03, (1, 0.96, 0.89)
    o = bpy.data.objects.new("Soleil", d)
    S.collection.objects.link(o)
    o.rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
    LUM["lampe"] = o
    # le couteau (ou une de ses couleurs)
    peau = opt("peau", "")
    mat = B.matiere(prefixe="K_Blackthorn_" + peau, dossier=os.path.join(ICI, "couleurs")) if peau else B.matiere()
    OBJ["neuf"] = []
    for o in importer(B.FBX):
        o["repos"] = [v for r in o.matrix_world for v in r]
        if o.name.startswith("Marqueur"):
            o.hide_render = True
            continue
        o.data.materials.clear()
        o.data.materials.append(mat)
        o["groupe"] = next(g for g, l in B.GROUPES.items() if o.name in l)
        OBJ["neuf"].append(o)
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
    mx, my = p.pop("mx", 0.0), p.pop("my", 0.0)
    dec = Vector((mx, my, 0))
    F = Matrix.Identity(4)
    if jeu:
        F = C_CAM @ Matrix.Translation(VAL["main"] + dec) @ repere(Vector((0, 0, 0)), VAL["rx"].normalized(), VAL["ry"].normalized(), -VAL["dir"].normalized()) @ L_MOD
        gr = VAL["main"] + VAL["grip"] + dec
        cadre = look_at(gr, gr - VAL["coude"].normalized())
        for o in OBJ["bras"]:
            o.matrix_world = C_CAM @ cadre @ L_MOD @ Matrix.Diagonal((1, VAL["L"] / 4.8, 1, 1)) @ repos(o)
    G_ = B.matrices(**p)
    for k in ("neuf", "classic"):
        for o in OBJ[k]:
            o.hide_render = k != arme
            o.matrix_world = F @ (G_[o["groupe"]] if k == "neuf" else Matrix.Identity(4)) @ repos(o)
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
    S.cycles.samples = min(n, N_ECH)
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


TI = 1024
ICONE = opt("icone", os.path.join(ICI, "Blackthorn_Icone.png"))


def icone(a):
    """carré 1024 sur fond transparent, couteau en diagonale, cadré au plus juste -> Blackthorn_Icone.png"""
    y, x = np.nonzero(a[..., 3] > 0.02)
    w = int(max(np.ptp(x), np.ptp(y)) * 1.06)
    x0, y0 = int((x.min() + x.max()) / 2 - w / 2), int((y.min() + y.max()) / 2 - w / 2)
    q = np.zeros((w, w, 4), np.float32)
    im = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    ys, xs = slice(max(y0, 0), min(y0 + w, a.shape[0])), slice(max(x0, 0), min(x0 + w, a.shape[1]))
    q[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0] = im[ys, xs]
    c, al = reduire(q[..., :3], TI), reduire(np.repeat(q[..., 3:], 3, 2), TI)[..., :1]
    c = np.where(al > 1e-3, c / np.maximum(al, 1e-3), 0)
    im = bpy.data.images.new("icone", TI, TI, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "STRAIGHT"
    im.pixels.foreach_set(np.clip(np.dstack([c, al]), 0, 1)[::-1].astype(np.float32).ravel())
    im.filepath_raw, im.file_format = ICONE, "PNG"
    im.save()
    bpy.data.images.remove(im)


def braise(force):
    """le biseau rougi des 5 kills : EmissiveMaskContent allumé (ici : la carte _Emissif.png, force au choix)"""
    for m in {o.data.materials[0] for o in OBJ["neuf"]}:
        n, l = m.node_tree.nodes, m.node_tree.links
        b = next(k for k in n if k.type == "BSDF_PRINCIPLED")
        if force and not b.inputs["Emission Color"].links:
            t = n.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.join(ICI, "Blackthorn_Emissif.png"), check_existing=True)
            l.new(t.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = force


def vue(nom, v):
    cam, pose, lum, cadre, ech = v[:5]
    arme = v[5] if len(v) > 5 else "neuf"
    braise(2.0 if arme == "braise" else 0.0)
    arme = "neuf" if arme == "braise" else arme
    t0 = time.time()
    jeu = cam == "jeu"
    poser(arme, pose, jeu)
    S.world = LUM[lum]
    LUM["lampe"].hide_render = lum not in ("soleil", "gridlock")
    LUM["lampe"].data.energy = 4.2 if lum == "gridlock" else 2.6
    LUM["lampe"].rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
    if cam in ("icone", "hero", "detail", "detail_l", "detail_b", "profil"):      # le studio seul laissait le grand biseau dans le noir : une lampe au-dessus, du côté du fil
        LUM["lampe"].hide_render = False
        LUM["lampe"].data.energy = 2.4
        LUM["lampe"].rotation_euler = Vector((-0.62 if nom == "profil_verso" else 0.62, 0.16, 0.77)).to_track_quat("-Z", "Y").to_euler()
    if jeu:
        c = camera(Matrix.Rotation(math.pi / 2, 4, "X"), 80)
        a = tirer(c, 1920, 1080, cadre, ech, 64)
        for o in OBJ["bras"]:
            o.is_holdout = True
        k = tirer(c, 1920, 1080, cadre, ech, 16)[..., 3]
        for o in OBJ["bras"]:
            o.is_holdout = False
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
        if cam == "profil":                          # comme à l'écran : le fil en haut ; pointe à gauche (recto) ou à droite (verso)
            s = cadre[0]
            cy, cz, o = -0.935, -0.02, 2.95
            X, Y_, Zc = Vector((0, -s, 0)), Vector((0, 0, -1)), Vector((s, 0, 0))
            M = Matrix(((X.x, Y_.x, Zc.x, 6 * s), (X.y, Y_.y, Zc.y, cy), (X.z, Y_.z, Zc.z, cz), (0, 0, 0, 1)))
            w, h = 1800, 480
            a = tirer(camera(M, ortho=o), w, h, n=64)
        else:
            d, c, dist, fov, roul, (w, h) = {
                "icone": ((-1.0, -0.42, -0.42), (0, -0.95, 0.0), 9, 19.5, -32, (1800, 1800)),    # comme les icônes des autres couteaux
                "hero": ((-1.0, -0.45, -0.50), (0, -0.95, 0.0), 9, 17.0, -14, (1600, 900)),
                "detail": ((-1.0, -0.30, -0.40), (0, -0.78, 0.0), 6, 8.2, -8, (1600, 900)),
                "detail_l": ((-1.0, 0.25, -0.45), (0, -1.75, -0.04), 6, 9.5, -6, (1600, 900)),
                "detail_b": ((-1.0, 0.45, -0.35), (0, 0.08, -0.02), 6, 8.5, -6, (1600, 900)),
                "chant": ((-0.75, -0.25, 0.85), (0, -0.95, 0.0), 9, 17.0, 190, (1600, 900))}[cam]
            d, c = Vector(d).normalized(), Vector(c)
            Xc = Vector((0, 0, -1)).cross(d).normalized()
            Yc = d.cross(Xc)
            p = c + d * dist
            M = Matrix(((Xc.x, Yc.x, d.x, p.x), (Xc.y, Yc.y, d.y, p.y), (Xc.z, Yc.z, d.z, p.z), (0, 0, 0, 1))) @ Matrix.Rotation(math.radians(roul), 4, "Z")
            a = tirer(camera(M, fov=fov), w, h, n=64)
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


def photo():
    """même cadrage que la référence, côte à côte (dossier PRIVÉ seulement)"""
    import relever as R
    poser("neuf", REPOS, False)
    T_ = np.column_stack([B.F.finale(np.eye(3)), np.zeros(3)])          # on défait le demi-tour : la référence a le tranchant en bas
    for o in OBJ["neuf"]:
        o.matrix_world = Matrix([list(T_[:, i]) [:3] + [0] for i in range(3)] + [[0, 0, 0, 1]]) @ o.matrix_world
    S.world = LUM["studio"]
    LUM["lampe"].hide_render = False
    LUM["lampe"].data.energy = 1.2
    LUM["lampe"].rotation_euler = (0, math.radians(-125), math.radians(18))      # la lumière de la photo vient du côté du dos : biseau dans l'ombre
    # caméra droite devant le plat, tournée comme la photo (512 x 384, rendue 3 fois plus grande)
    p = complex(256, 192) * R.U + R.V
    X, Yc = Vector((0, R.U.real, R.U.imag)).normalized(), Vector((0, R.U.imag, -R.U.real)).normalized()
    Zc = X.cross(Yc)
    M = Matrix(((X.x, Yc.x, Zc.x, -6), (X.y, Yc.y, Zc.y, p.real), (X.z, Yc.z, Zc.z, p.imag), (0, 0, 0, 1)))
    a = tirer(camera(M, ortho=abs(R.U) * 512), 1536, 1152, n=64)
    im = lire(R.PHOTO)
    i = np.minimum((np.arange(1152) / 3).astype(int), 383)
    j = np.minimum((np.arange(1536) / 3).astype(int), 511)
    im = im[i][:, j]
    f = np.full((1152, 1536, 3), 0.62, np.float32)
    sur = lambda q: f * (1 - q[..., 3:]) + q[..., :3] * q[..., 3:]
    P_, N_ = sur(im), sur(a)
    ecrire(np.concatenate([P_, N_], 1), PRIVE + opt("photo", "cote_a_cote") + ".png")
    d = f.copy() * 0.3                               # silhouettes : rouge = la photo seule, bleu = nous seuls, gris = d'accord
    d[..., 0], d[..., 2] = im[..., 3], a[..., 3]
    d[..., 1] = np.minimum(im[..., 3], a[..., 3])
    ecrire(np.concatenate([d, 0.5 * P_ + 0.5 * N_], 1), PRIVE + opt("photo", "cote_a_cote").replace("cote_a_cote", "superposition") + ".png")
    u, v = (im[..., 3] > 0.5), (a[..., 3] > 0.5)
    print("  SILHOUETTE : %.2f %% de la surface en désaccord (photo %d px, nous %d px)" % (100 * (u ^ v).sum() / u.sum(), u.sum(), v.sum()), flush=True)


def planche():
    R = lambda n: lire(os.path.join(SORTIE, n + ".png"))[..., :3]
    W, mg, e = 2000, 40, 20
    blocs, txt, y = [], [(40, 62, 46, "BLACKTHORN", True), (400, 62, 24, "couteau Bowie, EPIC : modèle et cartes livrés, rendus depuis le FBX", False)], 118

    def rang(titre, noms, larg=None):
        nonlocal y
        txt.append((mg, y + 4, 25, titre, True))
        y += 20
        x, hm = mg, 0
        for n, leg in noms:
            a = R(n)
            if larg and larg != a.shape[1]:
                a = reduire(a, larg)
            blocs.append((x, y, a))
            txt.append((x + 4, y + a.shape[0] + 24, 19, leg, False))
            x += a.shape[1] + e
            hm = max(hm, a.shape[0])
        y += hm + 68
    rang("DANS LE JEU, TAILLE RÉELLE (écran 1920 x 1080)", [("taille_soleil", "au soleil"), ("taille_ombre", "à l'ombre"), ("classic_soleil", "le Classic, au même endroit")])
    rang("LA MÊME VUE, 3 FOIS PLUS GROS", [("gros_soleil", "au soleil"), ("gros_ombre", "à l'ombre"), ("gros_gridlock", "ciel très clair (GRIDLOCK)")], 625)
    rang("EN MOUVEMENT", [("jeu_bas", "Bascule 180 : la tenue de la photo"), ("jeu_inverse", "Pivot 180 : prise inversée"), ("jeu_braise", "5 kills : le biseau rougit")], 625)
    rang("DE PRÈS", [("hero", "trois quarts"), ("detail_talon", "talon, marque, garde, creux de l'index")], 945)
    rang("", [("detail_lame", "le grand biseau, le contre-tranchant, les dents"), ("detail_bout", "boulons, pommeau, téton")], 945)
    rang("DE CÔTÉ", [("profil_recto", "recto"), ("profil_verso", "verso")], 945)
    H = int(y + 10)
    im = np.zeros((H, W, 3), np.float32)
    im[:] = np.array((24, 25, 30), np.float32) / 255
    for x, yy, a in blocs:
        im[yy:yy + a.shape[0], x:x + a.shape[1]] = a[:, :W - x]
    t = ecrire_textes(W, H, txt)[..., None]
    ecrire(im * (1 - t) + np.array((232, 232, 236), np.float32) / 255 * t, os.path.join(ICI, "rendus", "planche_blackthorn.png"))


NOMS = ["", "Sandstorm", "Redwood", "Snowblind", "NightPatrol"]


def couleurs(quoi):
    """toutes les couleurs en un lancement : vues de jeu et profil (_cache/couleurs/), icônes (couleurs/)"""
    global SORTIE, ICONE
    SORTIE = os.path.join(B.CACHE, "couleurs")
    for n in NOMS:
        mat = B.matiere(nom="M_" + n, prefixe="K_Blackthorn_" + n, dossier=os.path.join(ICI, "couleurs")) if n else B.matiere(nom="M_base")
        for o in OBJ["neuf"]:
            o.data.materials.clear()
            o.data.materials.append(mat)
        if "vues" in quoi:
            for v in ("gros_soleil", "gros_ombre", "profil_recto"):
                vue(v + "_" + (n or "Base"), VUES[v][:4] + ((2,) if v != "profil_recto" else (1,)))
        if "icones" in quoi:
            ICONE = os.path.join(ICI, "couleurs", "K_Blackthorn_%s_Icone.png" % n) if n else os.path.join(ICI, "Blackthorn_Icone.png")
            vue("icone", VUES["icone"])
    ICONE = os.path.join(ICI, "Blackthorn_Icone.png")


def planche_couleurs():
    Rd = lambda v, n: lire(os.path.join(B.CACHE, "couleurs", v + "_" + n + ".png"))[..., :3]
    W, y = 2000, 100
    blocs, txt = [], [(40, 62, 44, "BLACKTHORN : la base et ses quatre couleurs", True)]
    for n in NOMS:
        a = [reduire(Rd("profil_recto", n or "Base"), 840), reduire(Rd("gros_soleil", n or "Base"), 520), reduire(Rd("gros_ombre", n or "Base"), 520)]
        h = max(i.shape[0] for i in a)
        x = 40
        for i in a:
            blocs.append((x, y + (h - i.shape[0]) // 2, i))
            x += i.shape[1] + 20
        txt.append((46, y + 24, 26, n or "Base", True))
        y += h + 22
    im = np.zeros((y + 10, W, 3), np.float32)
    im[:] = np.array((24, 25, 30), np.float32) / 255
    for x, yy, a in blocs:
        im[yy:yy + a.shape[0], x:x + a.shape[1]] = a
    t = ecrire_textes(W, im.shape[0], txt)[..., None]
    ecrire(im * (1 - t) + np.array((232, 232, 236), np.float32) / 255 * t, os.path.join(ICI, "couleurs", "planche_couleurs.png"))


def cache_apercu():
    """bras et Classic en repère caméra de Blender, pose du couteau : lus par apercu.py"""
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    C = {}
    gr = VAL["main"] + VAL["grip"]
    cadre = look_at(gr, gr - VAL["coude"].normalized())
    F_ = C_CAM @ Matrix.Translation(VAL["main"]) @ repere(Vector((0, 0, 0)), VAL["rx"].normalized(), VAL["ry"].normalized(), -VAL["dir"].normalized()) @ L_MOD
    C["F"] = np.array(F_)
    for cle, fic, mat in (("bras", "Bras.fbx", C_CAM @ cadre @ L_MOD @ Matrix.Diagonal((1, VAL["L"] / 4.8, 1, 1))), ("classic", "Knife.fbx", F_)):
        P, Q = [], []
        for o in importer(os.path.join(BL, fic)):
            if o.name.startswith(("Marqueur", "Reflet")):
                continue
            o.data.calc_loop_triangles()
            g = mat @ o.matrix_world
            v = np.array([g @ x.co for x in o.data.vertices])
            t = np.array([t.vertices for t in o.data.loop_triangles])
            P.append(v[t]); Q += [o.name] * len(t)
        C[cle], C[cle + "_noms"] = np.concatenate(P), np.array(Q)
    np.savez_compressed(os.path.join(B.CACHE, "scene.npz"), **C)


if __name__ == "__main__":
    noms = []
    for a in ARGS:
        if "=" not in a and a != "cycles":
            noms += GROUPES_VUES.get(a, [a])
    liste = [n for n in VUES if n in noms]
    if "vues" in noms or "icones" in noms:           # les cinq couleurs d'un coup
        scene()
        couleurs(noms)
    if "planche_couleurs" in noms:
        planche_couleurs()
    if liste or "photo" in noms:
        scene()
        for n in liste:
            vue(n, VUES[n])
        if "photo" in noms:
            photo()
    if "planche" in noms:
        planche()
