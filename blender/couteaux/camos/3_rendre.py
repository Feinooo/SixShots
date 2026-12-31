# -*- coding: utf-8 -*-
"""
SIX SHOTS, camouflages du Classic : RENDUS.   blender -b --factory-startup -P 3_rendre.py -- <travaux.json>
travaux = [ {"arme": "camo" | "classic" | "<skin de blender/couleurs/sources.py>", "cartes": {"Couleur": f, ...}, "vues": [...], "sortie": prefixe}, ... ]
Vues (fond transparent, l'image est posée sur un décor par les planches) :
  jeu_soleil, jeu_ombre   : la caméra du jeu (FOV 80, 1920x1080), recadrée autour du couteau, 1 pixel = 1 pixel du jeu
  gros_soleil, gros_ombre : la même vue, 3 fois plus fine (gros plan)
  profil_d, profil_g      : le couteau entier de côté (face vue en jeu / l'autre face)
  hero                    : 3/4, pour les belles planches
La pose, la caméra et le bras sont lus dans ArenaJeu.client.lua (comme build_hollyquill_couteau.py).
"""
import bpy, os, sys, math, json, re, time
sys.dont_write_bytecode = True
import numpy as np
from mathutils import Matrix, Vector
ICI = os.path.dirname(os.path.abspath(__file__)); BL = os.path.normpath(os.path.join(ICI, "..", ".."))
CACHE = os.path.join(ICI, "_cache")
LUA = os.path.join(BL, "..", "src", "StarterPlayerScripts", "ArenaJeu.client.lua")
sys.path.insert(0, os.path.join(BL, "couleurs"))
C_CAM = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # caméra Roblox -> monde Blender
L_MOD = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # modèle Blender -> repère Roblox de l'arme
CADRE_JEU = (740, 590, 1260, 890)            # px de l'écran 1920x1080 : gauche, haut, droite, bas
CADRE_GROS = (815, 700, 1175, 868)
ECH_GROS = 3


def lin(c):
    return tuple((v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c[:3])


# ------------------------------------------------------------------ ciels (images HDR faites maison)
def ciel(nom):
    """soleil : ciel bleu, nuages, horizon clair, sol sable ; ombre : hangar (plafond sombre, ouverture claire, sol gris) ; studio : grandes boîtes à lumière"""
    H, W = 256, 512; el = (np.arange(H) + 0.5) / H * math.pi - math.pi / 2; az = (np.arange(W) + 0.5) / W * 2 * math.pi; A, E = np.meshgrid(az, el)
    d = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], 2); rng = np.random.default_rng(4); m = lambda a, b, t: a + (b - a) * t[..., None]
    s = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); L = lambda *c: np.array(lin(c), np.float32)
    n = np.zeros((H, W))
    for o in range(4):
        for _ in range(7):
            k = rng.normal(size=3) * (2.2 * 1.9 ** o); n += 0.55 ** o * np.sin(d @ k + rng.random() * 6.28)
    n = n / np.abs(n).max()
    if nom == "soleil":
        c = m(L(214, 230, 246), L(110, 164, 230), s(d[..., 2], 0.0, 0.8)); c = m(c, L(252, 252, 252) * 1.15, s(n, -0.35, 0.30) * s(d[..., 2], 0.05, 0.3) * 0.9)
        sol = m(L(206, 184, 150), L(120, 108, 92), s(-d[..., 2], 0.0, 0.8)); bat = 0.10 + 0.10 * np.sin(A * 3 + 1) + 0.05 * np.sign(np.sin(A * 11))
        c = m(c, L(188, 160, 128), (d[..., 2] < bat) * 1.0); c = m(c, sol, s(-d[..., 2], -0.02, 0.02))
    elif nom == "grid":
        c = m(L(90, 220, 240), L(0, 196, 224), s(d[..., 2], 0.0, 0.8)); c = m(c, L(236, 240, 240) * 1.2, s(n, -0.15, 0.35) * s(d[..., 2], 0.02, 0.25)); mur = 0.16 + 0.08 * np.sign(np.sin(A * 3 + 1))
        c = m(c, L(40, 130, 236), (d[..., 2] < mur) * 1.0); c = m(c, L(204, 220, 248), s(-d[..., 2], -0.02, 0.02))
    elif nom == "ombre":
        c = m(L(86, 92, 104), L(58, 62, 72), s(d[..., 2], 0.0, 0.8)); c = m(c, L(74, 70, 66), s(-d[..., 2], -0.02, 0.05))
        c = m(c, L(214, 226, 240) * 1.3, s(np.cos(A - 3.9), 0.86, 0.93) * s(d[..., 2], 0.0, 0.04) * (1 - s(d[..., 2], 0.42, 0.50)))
        c = m(c, L(150, 168, 196), s(n, 0.2, 0.6) * s(d[..., 2], 0.45, 0.6) * 0.6)
    else:
        c = m(L(96, 100, 112), L(206, 212, 224), s(d[..., 2], -0.5, 0.9)); c = c * (0.55 + 0.45 * s(np.sin(A * 2 + E * 3), -0.8, 0.8))[..., None]
        for a, e, la, le, f in ((math.pi, 0.35, 0.50, 0.42, 1.9), (2.35, -0.30, 0.25, 0.40, 1.2), (4.2, 0.1, 0.16, 0.8, 2.6), (0.35, 0.75, 0.55, 0.30, 2.4), (1.6, 0.15, 0.8, 0.10, 1.5)):
            da = np.abs((A - a + math.pi) % (2 * math.pi) - math.pi); c = c + f * (s(la - da, -0.12, 0.12) * s(le - np.abs(E - e), -0.12, 0.12))[..., None]
    im = bpy.data.images.new("Ciel_" + nom, W, H, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(np.concatenate([c, np.ones((H, W, 1))], 2).astype(np.float32).ravel()); im.update()
    return im


def monde(nom, force, rot=0.0):
    w = bpy.data.worlds.new("Monde_" + nom); w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear()
    o, b, t, c, r = (n.new("ShaderNode" + x) for x in ("OutputWorld", "Background", "TexEnvironment", "TexCoord", "Mapping"))
    im = ciel(nom); f = os.path.join(CACHE, "ciel_%s.exr" % nom); im.filepath_raw = f; im.file_format = "OPEN_EXR"; im.save(); t.image = bpy.data.images.load(f)
    r.inputs["Rotation"].default_value = (0, 0, rot); b.inputs[1].default_value = force
    l.new(c.outputs["Generated"], r.inputs[0]); l.new(r.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs[0]); l.new(b.outputs[0], o.inputs[0])
    return w


# ------------------------------------------------------------------ matières
def nouveau(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True; n = m.node_tree.nodes; n.clear(); o = n.new("ShaderNodeOutputMaterial")
    b = n.new("ShaderNodeBsdfPrincipled"); m.node_tree.links.new(b.outputs[0], o.inputs[0]); return m, n, m.node_tree.links, b


def uni(nom, rgb, met, rug):
    m, n, l, b = nouveau(nom); b.inputs["Base Color"].default_value = (*lin(rgb), 1); b.inputs["Metallic"].default_value = met; b.inputs["Roughness"].default_value = rug; return m


def pbr(nom, c):
    m, n, l, b = nouveau(nom)

    def tex(f, nc):
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f, check_existing=False); t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"; return t.outputs[0]
    l.new(tex(c["Couleur"], False), b.inputs["Base Color"]); l.new(tex(c["Metal"], True), b.inputs["Metallic"]); l.new(tex(c["Rugosite"], True), b.inputs["Roughness"])
    if c.get("Normale") and os.path.exists(c["Normale"]):
        nm = n.new("ShaderNodeNormalMap"); l.new(tex(c["Normale"], True), nm.inputs["Color"]); l.new(nm.outputs[0], b.inputs["Normal"])
    return m


def habiller_classic(objs):
    """l'aspect que le serveur donne au Classic (ArenaServer.server.lua l.727-960) ; Reflectance -> métal plus lisse"""
    T = os.path.join(BL, "textures", "lame_")
    M = {"Teinte": pbr("Cl_Teinte", dict(Couleur=T + "couleur.png", Metal=T + "metal.png", Rugosite=T + "rugosite.png", Normale=T + "normale.png")),
         "Bordeaux": uni("Cl_B", (112, 22, 58), 1, 0.35), "Noir": uni("Cl_N", (24, 24, 27), 0, 0.55), "Clair": uni("Cl_C", (236, 239, 243), 1, 0.18),
         "Poli": uni("Cl_P", (196, 201, 209), 1, 0.22), "Acier": uni("Cl_A", (138, 143, 151), 1, 0.35), "Fonce": uni("Cl_F", (26, 27, 31), 1, 0.4)}
    for o in objs:
        o.data.materials.clear(); o.data.materials.append(next(M[k] for k in M if k in o.name))


# ------------------------------------------------------------------ pose du jeu
def repere(p, X, Y, Z):
    return Matrix(((X.x, Y.x, Z.x, p.x), (X.y, Y.y, Z.y, p.y), (X.z, Y.z, Z.z, p.z), (0, 0, 0, 1)))


def look_at(p, cible):
    f = (cible - p).normalized(); d = f.cross(Vector((0, 1, 0))).normalized(); return repere(p, d, d.cross(f), -f)


def valeurs():
    t = open(LUA, encoding="utf-8").read(); N = r"([-\d.]+)"; V = r"\(\s*" + N + r",\s*" + N + r",\s*" + N + r"\s*\)"; v = lambda g: Vector([float(x) for x in g])
    r = {"main": v(re.search(r"local COUTEAU_MAIN = CFrame\.new" + V, t).groups()), "dir": v(re.search(r"local COUTEAU_DIR = Vector3\.new" + V, t).groups())}
    g = re.search(r"local COUTEAU_ROT = CFrame\.fromMatrix\(Vector3\.zero,\s*Vector3\.new" + V + r",\s*Vector3\.new" + V, t).groups(); r["rx"], r["ry"] = v(g[:3]), v(g[3:])
    g = re.search(r"brasAccroche\(COUTEAU_MAIN,\s*COUTEAU_MAIN\.Position \+ Vector3\.new" + V + r",\s*Vector3\.new" + V + r",\s*\"Bras\",\s*true,\s*\{\s*L\s*=\s*" + N, t).groups()
    r["grip"], r["coude"], r["L"] = v(g[:3]), v(g[3:6]), float(g[6]); return r


def importer(f):
    a = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f); bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o not in a and o.type == "MESH"]


s = None; VAL = valeurs(); LUMS = {}


def scene():
    global s
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; LUMS.clear()
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences; cp.compute_device_type = "OPTIX"; cp.get_devices()
        for d in cp.devices:
            d.use = d.type != "CPU"
        s.cycles.device = "GPU"
    except Exception as e:
        print("GPU :", e)
    s.cycles.use_denoising = True; s.render.film_transparent = True; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "Standard"; s.view_settings.look = "None"; s.render.use_persistent_data = True
    s.cycles.blur_glossy = 0.6; s.cycles.sample_clamp_indirect = 3
    LUMS["soleil"] = monde("soleil", 0.80, 0.6); LUMS["ombre"] = monde("ombre", 2.6, 0.0); LUMS["studio"] = monde("studio", 1.5, 0.0); LUMS["grid"] = monde("grid", 0.85, 0.0)
    d = bpy.data.lights.new("Soleil", "SUN"); d.energy = 2.6; d.angle = 0.03; d.color = (1, 0.96, 0.89); o = bpy.data.objects.new("Soleil", d); s.collection.objects.link(o)
    o.rotation_euler = SOLEIL; LUMS["lampe"] = o


def eclairer(nom, F=None):
    s.world = LUMS[nom]; o = LUMS["lampe"]; o.hide_render = nom not in ("soleil", "grid"); o.rotation_euler = SOLEIL; o.data.energy = 2.6
    if nom == "grid":                        # plein soleil de face : il rebondit sur le plat de la lame à 24 degrés de l'oeil, le pire cas vu en jeu
        nm = (F.to_3x3() @ Vector((-1, 0, 0))).normalized(); r = (F @ Vector((0, -1.3, 0))).normalized(); reb = (r - 2 * r.dot(nm) * nm).normalized()
        reb = Matrix.Rotation(math.radians(24), 3, "Z") @ reb; o.rotation_euler = reb.to_track_quat("Z", "Y").to_euler(); o.data.energy = 3.4


SOLEIL = (math.radians(50), math.radians(-20), math.radians(35))


def voile(objs, repos, alpha):
    """« Eclat_Lame » du jeu (ArenaJeu.client.lua) : une copie blanche NÉON du plat de la lame, un peu plus épaisse, posée par-dessus ; alpha = son opacité"""
    o = next((x for x in s.objects if x.name == "Eclat_Lame"), None)
    if o is None:
        b = next(x for x in objs if x.name.startswith("Teinte_Lame")); o = b.copy(); o.data = b.data.copy(); o.name = "Eclat_Lame"; s.collection.objects.link(o); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        R = np.array(repos[b].to_3x3()); ax = int(np.argmax(np.abs(R[0]))); c = (v[:, ax].min() + v[:, ax].max()) / 2; v[:, ax] = c + (v[:, ax] - c) * 1.35; o.data.vertices.foreach_set("co", v.ravel()); o.data.update(); o["repos"] = [x for l in repos[b] for x in l]
        m, n, l, b2 = nouveau("Eclat"); e, tr, mx = n.new("ShaderNodeEmission"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader"); mx.name = "Voile"; e.inputs[0].default_value = (1, 0.96, 0.92, 1); l.new(tr.outputs[0], mx.inputs[1]); l.new(e.outputs[0], mx.inputs[2])
        l.new(mx.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs[0]); o.data.materials.clear(); o.data.materials.append(m); o.visible_shadow = o.visible_glossy = o.visible_diffuse = False
    o.hide_render = alpha <= 0; o.data.materials[0].node_tree.nodes["Voile"].inputs[0].default_value = alpha; q = o["repos"]; return o, Matrix([q[i * 4:i * 4 + 4] for i in range(4)])

def camera(nom, M, fov=None, ortho=None):
    c = bpy.data.cameras.new(nom); o = bpy.data.objects.new(nom, c); s.collection.objects.link(o); o.matrix_world = M; c.clip_start = 0.02; c.clip_end = 200
    if ortho:
        c.type = "ORTHO"; c.ortho_scale = ortho
    else:
        c.sensor_fit = "VERTICAL"; c.angle_y = math.radians(fov)
    return o


def tirer(cam, w, h, f, cadre=None, ech=1, n=96):
    r = s.render; s.camera = cam; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100 * ech; s.cycles.samples = n; r.use_border = r.use_crop_to_border = bool(cadre)
    if cadre:
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = cadre[0] / w, cadre[2] / w, 1 - cadre[3] / h, 1 - cadre[1] / h
    r.filepath = f; os.makedirs(os.path.dirname(f), exist_ok=True); bpy.ops.render.render(write_still=True)


def charger(arme):
    """importe l'arme ; renvoie ses pièces et la matrice monde de chacune au repos"""
    scene()
    if arme in ("camo", "classic"):
        o = importer(os.path.join(ICI, "Knife_Camo.fbx") if arme == "camo" else os.path.join(BL, "Knife.fbx")); g = []
        for x in o:
            if x.name.startswith(("Marqueur", "Reflet")):
                x.hide_render = True
            else:
                g.append(x)
        P = Vector((0, 0, 0)); bras = [x for x in importer(os.path.join(BL, "Bras.fbx"))]; peau = uni("Peau", (204, 142, 105), 0, 0.8)
        gr = VAL["main"] + VAL["grip"]; e = VAL["coude"].normalized(); C = look_at(gr, gr - e)
        for x in bras:
            x.hide_render = True
            if not x.name.startswith("Marqueur"):
                x.data.materials.clear(); x.data.materials.append(peau); x["bras"] = 1; x.matrix_world = C_CAM @ C @ L_MOD @ Matrix.Diagonal((1, VAL["L"] / 4.8, 1, 1)) @ x.matrix_world
        return g, {x: x.matrix_world.copy() for x in g}
    return charger_revolver(arme)


# revolvers de comparaison, tenus à la hanche comme dans blender/couleurs/rendre.py, sous la même lumière que le couteau
def charger_revolver(arme):
    from sources import SOURCES, uni_de
    K = os.path.join(BL, "couleurs", "Kraken"); X = os.path.join(BL, "rgx")
    if arme == "RGX":
        S = dict(fbx=os.path.join(X, "Sheriff_RGX.fbx"), **{k: os.path.join(X, "textures", "RGX_%s.png" % v) for k, v in (("couleur", "Color"), ("metal", "Metalness"), ("rugosite", "Roughness"), ("normale", "Normal"))})
    elif arme == "KrakenPearl":
        S = dict(SOURCES["Kraken"], couleur=os.path.join(K, "Kraken_Pearl_Couleur.png"), metal=os.path.join(K, "Kraken_Mineral_Metal.png"))
    else:
        S = SOURCES[arme]
    A = pbr("Atlas_" + arme, dict(Couleur=S["couleur"], Metal=S["metal"], Rugosite=S["rugosite"], Normale=S["normale"])); o = importer(S["fbx"]); g = []; c = lambda x: sum((x.matrix_world @ Vector(q) for q in x.bound_box), Vector()) / 8
    F = json.load(open(os.path.join(K, "fiche_Kraken.json"), encoding="utf-8")) if arme == "KrakenPearl" else None; rep = {}
    for x in o:
        if x.name.startswith("Marqueur"):
            rep[x.name.split("_")[1].split(".")[0]] = c(x); x.hide_render = True; continue
        u = (("", (43, 255, 110), "neon") if "Neon" in x.name else ("", (30, 40, 44), "verre") if "Verre" in x.name else None) if arme == "RGX" else uni_de("Kraken" if arme == "KrakenPearl" else arme, x.name)
        if u:
            m = uni_revolver(u[2], u[1])
        else:
            m = A
        x.data.materials.clear(); x.data.materials.append(m); g.append(x)
    prise, bout, haut = rep["Prise"], rep["Bout"], (rep["Haut"] - rep["Prise"]).normalized(); av = bout - prise; av = av - haut * av.dot(haut); k = 2.3 / av.length; av.normalize(); d = av.cross(haut)
    B = Matrix(((d.x / k, haut.x / k, -av.x / k, prise.x), (d.y / k, haut.y / k, -av.y / k, prise.y), (d.z / k, haut.z / k, -av.z / k, prise.z), (0, 0, 0, 1)))
    H = Matrix.Translation((1.05, -1.25, -2.6)) @ Matrix.Rotation(0.12, 4, "X") @ Matrix.Rotation(0.24, 4, "Y") @ Matrix.Rotation(0.16, 4, "Z")
    return g, {x: C_CAM @ H @ B.inverted() @ x.matrix_world for x in g}


def uni_revolver(typ, coul):
    m, n, l, b = nouveau("Uni_" + typ)
    if typ == "neon":
        e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*lin(coul), 1); l.new(e.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs[0]); return m
    b.inputs["Base Color"].default_value = (*lin(coul), 1); b.inputs["Roughness"].default_value = {"verre": 0.08, "membrane": 0.16, "oeil": 0.14}.get(typ, 0.36)
    if typ in ("verre", "membrane"):
        b.inputs["Alpha"].default_value = 0.42
    if typ in ("membrane", "nervure"):
        a = n.new("ShaderNodeVertexColor"); a.layer_name = "Col"; l.new(a.outputs[0], b.inputs["Base Color"])
    return m


def main(travaux):
    courant = None
    for T in travaux:
        arme = T["arme"]
        if arme != courant:
            objs, repos = charger(arme); courant = arme
            if arme == "classic":
                habiller_classic(objs)
        if arme == "camo":
            m = pbr(os.path.basename(T["sortie"]), T["cartes"])
            for o in objs:
                o.data.materials.clear(); o.data.materials.append(m)
        for v in T["vues"]:
            t0 = time.time(); f = T["sortie"] + "_%s.png" % v; k, _, lum = v.partition("_"); jeu = k in ("jeu", "gros")
            for o in s.objects:
                if o.get("bras"):
                    o.hide_render = not jeu
            R = repere(Vector((0, 0, 0)), VAL["rx"].normalized(), VAL["ry"].normalized(), -VAL["dir"].normalized()); F = C_CAM @ Matrix.Translation(VAL["main"]) @ R @ L_MOD
            if k == "arme":                 # revolver à la hanche, au soleil ou à l'ombre
                for o in objs:
                    o.matrix_world = repos[o]
                eclairer(lum); tirer(camera("Arme", Matrix.Rotation(math.pi / 2, 4, "X"), 80), 1920, 1080, f, T.get("cadre", (960, 480, 1760, 1080)), 1, 192)
            elif jeu:
                for o in objs:
                    o.matrix_world = F @ repos[o]
                if arme == "camo":
                    e, M0 = voile(objs, repos, T.get("voile", 0.0) if lum == "grid" else 0.0); e.matrix_world = F @ M0
                eclairer(lum, F); cam = camera("Jeu", Matrix.Rotation(math.pi / 2, 4, "X"), 80)
                tirer(cam, 1920, 1080, f, (T.get("cadre") or CADRE_JEU) if k == "jeu" else CADRE_GROS, 1 if k == "jeu" else ECH_GROS, 256 if k == "jeu" else 128)
            else:
                if arme == "camo":
                    voile(objs, repos, 0.0)
                for o in objs:
                    o.matrix_world = repos[o]
                eclairer(T.get("lumiere", "studio"))
                if k == "profil":           # tranchant en haut comme en jeu ; pointe à gauche (face droite) ou à droite
                    sg = -1 if lum == "d" else 1; X = Vector((0, -sg, 0)); Y = Vector((0, 0, -1)); Z = Vector((sg, 0, 0)); M = Matrix(((X.x, Y.x, Z.x, 6 * sg), (X.y, Y.y, Z.y, -0.75), (X.z, Y.z, Z.z, 0.04), (0, 0, 0, 1)))
                    # léger biais pour que les plats accrochent la lumière
                    tirer(camera("Profil", M, ortho=3.3), 1800, 640, f, n=160)
                elif k in ("hero", "icone"):  # 3/4 avant, pointe en bas à gauche, haut de l'image = tranchant (-Z) ; icone = carré, couteau en diagonale
                    d = Vector((-1.0, -0.42, -0.42)).normalized(); c = Vector((0, -0.80, 0.03)); Zc = d; Xc = Vector((0, 0, -1)).cross(Zc).normalized(); Yc = Zc.cross(Xc)
                    M = Matrix(((Xc.x, Yc.x, Zc.x, c.x + d.x * 9), (Xc.y, Yc.y, Zc.y, c.y + d.y * 9), (Xc.z, Yc.z, Zc.z, c.z + d.z * 9), (0, 0, 0, 1)))
                    M = M @ Matrix.Rotation(math.radians(T.get("roulis", -6) if k == "hero" else -32), 4, "Z"); im = (2200, 1100) if k == "hero" else (1500, 1500)
                    tirer(camera("Hero", M, 10.0 if k == "hero" else 19.0), *im, f, n=256)
            print("RENDU %.1f s %s" % (time.time() - t0, f), flush=True)


if __name__ == "__main__":
    main(json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")))
