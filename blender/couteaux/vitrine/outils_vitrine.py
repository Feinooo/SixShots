# -*- coding: utf-8 -*-
"""
SIX SHOTS, vitrine des couteaux : LES OUTILS (scène, matières, lumières, caméra, retouche). Le chef d'orchestre est rendre_vitrine.py.

Repère du studio : la caméra regarde vers +Y, X = la droite de l'image, Z = le haut. Couteau à yaw 0 : la pointe à gauche, le recto vers nous.
Lumières = des « cartes » : panneaux lumineux invisibles à la caméra, à bords fondus, posés là où la lame les reflète (carte_reflet).
"""
import bpy, os, math, json
import numpy as np
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
COUT = os.path.normpath(os.path.join(ICI, ".."))
BASE = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))         # modèle (-y pointe, x- l'oeil, z- le haut) -> studio
NOMS = {"wingbeat": ("monarch", "Monarch"), "quickdraw": ("quickdraw", "Quickdraw"), "bigcatch": ("bigcatch", "BigCatch"), "lasttrain": ("lasttrain", "LastTrain")}
S = None


def lin(c):
    return tuple(v / 255 / 12.92 if v / 255 <= 0.04045 else ((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)


# ------------------------------------------------------------------ SCÈNE
def scene(w, h, ech, monde=(0.02, 0.02, 0.025), force=1.0):
    """scène vide, Cycles sur la carte graphique, sortie en lumière brute (EXR) : les couleurs finales se font dans la retouche"""
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    r = S.render
    r.engine = "CYCLES"
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = "OPTIX"
        cp.get_devices()
        for d in cp.devices:
            d.use = d.type == "OPTIX"
        S.cycles.device = "GPU"
    except Exception as e:
        print("GPU :", e)
    c = S.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = ech, True, 0.008
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.denoising_input_passes, c.denoising_prefilter = "RGB_ALBEDO_NORMAL", "ACCURATE"
    for p, v in (("denoising_quality", "HIGH"), ("denoising_use_gpu", True)):
        try:
            setattr(c, p, v)
        except Exception:
            pass
    c.max_bounces, c.glossy_bounces, c.diffuse_bounces, c.transparent_max_bounces = 10, 5, 4, 24
    c.blur_glossy, c.sample_clamp_indirect = 0.4, 6
    c.caustics_reflective = c.caustics_refractive = False
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.film_transparent = True
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = "OPEN_EXR", "RGBA", "32"
    S.view_settings.view_transform = "Standard"
    r.filter_size = 1.3 if w > 1500 else 1.5
    m = bpy.data.worlds.new("Monde")
    S.world = m
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b = n.new("ShaderNodeOutputWorld"), n.new("ShaderNodeBackground")
    b.inputs[0].default_value, b.inputs[1].default_value = (*monde, 1), force
    l.new(b.outputs[0], o.inputs[0])
    return S


def degrade_monde(bas, milieu, haut, force=1.0):
    """le monde que l'acier reflète entre les cartes : un dégradé du bas vers le haut"""
    n, l = S.world.node_tree.nodes, S.world.node_tree.links
    b = next(x for x in n if x.type == "BACKGROUND")
    t, s, r = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    m = n.new("ShaderNodeMapRange")
    m.inputs[1].default_value, m.inputs[2].default_value = -1, 1
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.15, (*bas, 1)
    e[1].position, e[1].color = 0.85, (*haut, 1)
    k = e.new(0.5)
    k.color = (*milieu, 1)
    for x, y in ((t.outputs["Generated"], s.inputs[0]), (s.outputs[2], m.inputs[0]), (m.outputs[0], r.inputs[0]), (r.outputs[0], b.inputs[0])):
        l.new(x, y)
    b.inputs[1].default_value = force


# ------------------------------------------------------------------ MATIÈRES DE RENDU
def matiere(k, poli=0.55, vernis=0.8, lueur=1.0, acier=1.0, satur=1.0, relief=1.0, arete=0.007, onde=0.05, vernis_rug=0.06, brillant=0.5):
    """les cartes livrées, telles quelles, avec des réflexions de studio :
    poli = facteur de rugosité du métal ; vernis = couche brillante sur ce qui n'est pas du métal ; acier = clarté du métal ;
    arete = rayon (modèle) des arêtes adoucies qui accrochent la lumière ; onde = très légère ondulation d'un vrai plat poli"""
    dos, nom = NOMS[k]
    m = bpy.data.materials.new("Vitrine_" + nom)
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    N = lambda t, **a: (lambda x: ([setattr(x, p, v) for p, v in a.items()], x)[1])(n.new("ShaderNode" + t))
    o, b = N("OutputMaterial"), N("BsdfPrincipled")
    l.new(b.outputs[0], o.inputs[0])

    def tex(suf, nc):
        t = N("TexImage", interpolation="Cubic")
        t.image = bpy.data.images.load(os.path.join(COUT, dos, "%s_%s.png" % (nom, suf)), check_existing=True)
        t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        return t.outputs[0]

    def calc(op, a, c, d=None):
        x = N("Math", operation=op)
        for i, v in enumerate((a, c, d)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                l.new(v, x.inputs[i])
        return x.outputs[0]
    coul, met, rug = tex("Couleur", False), tex("Metal", True), tex("Rugosite", True)
    # couleur : le métal peut être assombri ou éclairci (les cartes contiennent déjà un peu de lumière peinte)
    hs = N("HueSaturation")
    l.new(calc("ADD", calc("MULTIPLY", calc("SUBTRACT", 1.0, met), satur - 1.0), 1.0), hs.inputs["Saturation"])    # la peinture seulement
    l.new(coul, hs.inputs["Color"])
    l.new(calc("ADD", calc("MULTIPLY", met, acier - 1.0), 1.0), hs.inputs["Value"])
    l.new(hs.outputs[0], b.inputs["Base Color"])
    l.new(met, b.inputs["Metallic"])
    f = calc("ADD", calc("MULTIPLY", met, poli - 1.0), 1.0)
    l.new(calc("MULTIPLY", rug, f), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = brillant            # reflets des matières qui ne sont pas du métal, sous le vernis
    nm = N("NormalMap")
    nm.inputs["Strength"].default_value = relief
    l.new(tex("Normale", True), nm.inputs["Color"])
    nor = nm.outputs[0]
    if onde:
        tc, mp, tn, bu = N("TexCoord"), N("Mapping"), N("TexNoise"), N("Bump")
        mp.inputs["Scale"].default_value = (2.0, 0.9, 3.2)
        tn.inputs["Scale"].default_value, tn.inputs["Detail"].default_value = 1.6, 1.0
        bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = 1.0, onde
        l.new(tc.outputs["Object"], mp.inputs[0])
        l.new(mp.outputs[0], tn.inputs["Vector"])
        l.new(tn.outputs[0], bu.inputs["Height"])
        l.new(nor, bu.inputs["Normal"])
        nor = bu.outputs[0]
    if arete:
        be = N("Bevel", samples=6)
        be.inputs["Radius"].default_value = arete
        l.new(nor, be.inputs["Normal"])
        nor = be.outputs[0]
    l.new(nor, b.inputs["Normal"])
    if vernis:
        l.new(calc("MULTIPLY", calc("SUBTRACT", 1.0, met), vernis), b.inputs["Coat Weight"])
        b.inputs["Coat Roughness"].default_value = vernis_rug
        l.new(nor, b.inputs["Coat Normal"])
    f = os.path.join(COUT, dos, nom + "_Emissif.png")
    if os.path.exists(f) and lueur:
        a, mx = N("Attribute", attribute_type="OBJECT", attribute_name="teinte_lueur"), N("VectorMath", operation="MULTIPLY")
        l.new(tex("Emissif", True), mx.inputs[0])
        l.new(a.outputs["Color"], mx.inputs[1])
        l.new(mx.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = lueur
    return m


def feu(force=5.0):
    """le foyer du LAST TRAIN : braise orange, plus claire au coeur, qui éclaire vraiment ses barreaux"""
    m = bpy.data.materials.new("Foyer")
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, e, t, r, tc = (n.new("ShaderNode" + x) for x in ("OutputMaterial", "Emission", "TexNoise", "ValToRGB", "TexCoord"))
    t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = 9.0, 3.0
    q = r.color_ramp.elements
    q[0].position, q[0].color = 0.32, (*[v * 0.55 for v in lin((235, 74, 10))], 1)
    q[1].position, q[1].color = 0.70, (*lin((255, 172, 54)), 1)
    for a, b in ((tc.outputs["Object"], t.inputs["Vector"]), (t.outputs[0], r.inputs[0]), (r.outputs[0], e.inputs[0]), (e.outputs[0], o.inputs[0])):
        l.new(a, b)
    e.inputs[1].default_value = force
    return m


# ------------------------------------------------------------------ COUTEAUX
def pivot(p, axe, deg):
    p = Vector(p)
    return Matrix.Translation(p) @ Matrix.Rotation(math.radians(deg), 4, Vector(axe)) @ Matrix.Translation(-p)


def couteau(k, mat, articule=None, feu_mat=None, lueurs=None):
    """charge le .blend livré (sans y toucher), articule les pièces d'après fiche.json ; rend la liste des pièces, dans le repère du studio"""
    dos, nom = NOMS[k]
    with bpy.data.libraries.load(os.path.join(COUT, dos, nom + ".blend"), link=False) as (src, dst):
        dst.objects = [o for o in src.objects if not o.startswith("Marqueur")]
    fiche = json.load(open(os.path.join(COUT, dos, "fiche.json"), encoding="utf-8"))
    art = {a["nom"]: a for a in fiche["articulations"]}
    val = articule or {}

    def mat_de(g):
        a = art[g]
        v = val.get(g, 0.0)
        d = Vector(a["direction"])
        m = Matrix.Translation(d * v) if a["type"] == "glisse" else pivot(a["axe"], d, v)
        return (mat_de(a["parent"]) if a["parent"] else Matrix.Identity(4)) @ m
    pieces = []
    for o in dst.objects:
        S.collection.objects.link(o)
        o.data.materials.clear()
        o.data.materials.append(feu_mat if (feu_mat and o.name.startswith("Corps_Foyer")) else mat)
        for p in o.data.polygons:
            p.material_index = 0
        g = next((g for g, l in fiche["groupes"].items() if o.name.split(".")[0] in l), None)
        o["art"] = [v for r in (mat_de(g) if g else Matrix.Identity(4)) for v in r]
        o["teinte_lueur"] = list((lueurs or {}).get(o.name.split(".")[0], (lueurs or {}).get("*", (0.0, 0.0, 0.0))))
        o["couteau"] = k
        pieces.append(o)
    return pieces


def poser(pieces, yaw=0, tilt=0, roulis=0, centre=(0, -0.8, 0), pos=(0, 0, 0), taille=1.0):
    """yaw + = la pointe (gauche) vient vers nous ; tilt + = on voit le dessus ; roulis + = sens inverse des aiguilles à l'écran"""
    R = lambda d, a: Matrix.Rotation(math.radians(d), 4, a)
    M = Matrix.Translation(pos) @ R(-roulis, "Y") @ R(tilt, "X") @ R(yaw, "Z") @ Matrix.Scale(taille, 4) @ BASE @ Matrix.Translation(-Vector(centre))
    for o in pieces:
        v = list(o["art"])
        o.matrix_world = M @ Matrix([v[i:i + 4] for i in (0, 4, 8, 12)])
    bpy.context.view_layer.update()
    return M


def sommets(pieces):
    P = []
    for o in pieces:
        a = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.vertices.foreach_get("co", a)
        a = np.c_[a.reshape(-1, 3), np.ones(len(a) // 3)]
        P.append((np.array(o.matrix_world) @ a.T).T[:, :3])
    return np.concatenate(P)


# ------------------------------------------------------------------ CAMÉRA
def cadrer(pieces, focale=85, largeur=0.82, hauteur=0.88, decal=(0, 0)):
    """caméra qui regarde vers +Y ; recule jusqu'à ce que le couteau remplisse la largeur (ou la hauteur) voulue, centré sur decal (fraction d'image)"""
    c = bpy.data.cameras.new("Cam")
    o = bpy.data.objects.new("Cam", c)
    S.collection.objects.link(o)
    o.rotation_euler = (math.pi / 2, 0, 0)
    c.lens, c.sensor_width, c.clip_start, c.clip_end = focale, 36, 0.05, 500
    P = sommets(pieces)
    asp = S.render.resolution_y / S.render.resolution_x
    f = focale / 36
    x, y, z = 0.0, -10.0, 0.0
    for _ in range(60):
        q = P[:, 1] - y
        u, v = (P[:, 0] - x) * f / q, (P[:, 2] - z) * f / q            # en fraction de la largeur d'image
        l, h = np.ptp(u), np.ptp(v) / asp
        e = max(l / largeur, h / hauteur)
        prof = float(np.median(q))
        y -= prof * (e - 1) * 0.7
        x += ((u.max() + u.min()) / 2 - decal[0]) * prof / f
        z += ((v.max() + v.min()) / 2 - decal[1] * asp) * prof / f
    o.location = (x, y, z)
    S.camera = o
    bpy.context.view_layer.update()
    print("  cadre : largeur %.0f %%, hauteur %.0f %%, distance %.2f" % (100 * l, 100 * h, prof), flush=True)
    return o


def ecran(p, W, H):
    """point du studio -> pixel (x, y depuis le haut)"""
    c = S.camera
    d = Vector(p) - c.location
    f = c.data.lens / 36
    return (0.5 + d.x * f / d.y) * W, 0.5 * H - d.z * f / d.y * W


# ------------------------------------------------------------------ LUMIÈRES
def carte(nom, pos, vise, larg, haut, coul, force, doux=(0.35, 0.35), rot=0.0, pente=None, diffus=True, reflet=True):
    """un panneau lumineux à bords fondus, invisible à la caméra. pente = (a, b) : clarté d'un bout à l'autre de la largeur"""
    me = bpy.data.meshes.new(nom)
    a, b = larg / 2, haut / 2
    me.from_pydata([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UV")
    for i, v in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = v
    o = bpy.data.objects.new(nom, me)
    S.collection.objects.link(o)
    pos, vise = Vector(pos), Vector(vise)
    o.matrix_world = Matrix.Translation(pos) @ (vise - pos).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(rot), 4, "Z")
    o.visible_camera = o.visible_shadow = False
    o.visible_diffuse, o.visible_glossy = diffus, reflet
    m = bpy.data.materials.new(nom)
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    N = lambda t: n.new("ShaderNode" + t)
    ou, em, tr, ad, uvn, sp, ge = N("OutputMaterial"), N("Emission"), N("BsdfTransparent"), N("AddShader"), N("UVMap"), N("SeparateXYZ"), N("NewGeometry")
    l.new(uvn.outputs[0], sp.inputs[0])

    def mul(x, y):
        k = N("Math")
        k.operation = "MULTIPLY"
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)):
                k.inputs[i].default_value = v
            else:
                l.new(v, k.inputs[i])
        return k.outputs[0]

    def fondu(s, d):
        d = max(d, 0.001)
        r = []
        for x0, x1 in ((0, d), (1, 1 - d)):
            k = N("MapRange")
            k.interpolation_type = "SMOOTHSTEP"
            if x0 == 0:
                k.inputs[1].default_value, k.inputs[2].default_value, k.inputs[3].default_value, k.inputs[4].default_value = 0, d, 0, 1
            else:
                k.inputs[1].default_value, k.inputs[2].default_value, k.inputs[3].default_value, k.inputs[4].default_value = 1 - d, 1, 1, 0
            l.new(s, k.inputs[0])
            r.append(k.outputs[0])
        return mul(*r)
    g = mul(fondu(sp.outputs[0], doux[0]), fondu(sp.outputs[1], doux[1]))
    if pente:
        k = N("MapRange")
        k.inputs[3].default_value, k.inputs[4].default_value = pente
        l.new(sp.outputs[0], k.inputs[0])
        g = mul(g, k.outputs[0])
    av = N("Math")
    av.operation = "SUBTRACT"
    av.inputs[0].default_value = 1.0
    l.new(ge.outputs["Backfacing"], av.inputs[1])
    l.new(mul(mul(g, av.outputs[0]), force), em.inputs[1])
    em.inputs[0].default_value = (*coul, 1)
    l.new(em.outputs[0], ad.inputs[0])
    l.new(tr.outputs[0], ad.inputs[1])
    l.new(ad.outputs[0], ou.inputs[0])
    me.materials.append(m)
    try:
        m.cycles.emission_sampling = "FRONT"
    except Exception:
        pass
    return o


def facettes(o, seuil=9.0, mini=0.004, dit=True):
    """les plats du maillage tournés vers la caméra : (aire, centre, normale, direction du reflet), du plus grand au plus petit"""
    M, cam = o.matrix_world, S.camera.location
    N3 = M.to_3x3().inverted().transposed()
    G = []
    for p in sorted(o.data.polygons, key=lambda p: -p.area):
        n = (N3 @ p.normal).normalized()
        c = M @ p.center
        v = (c - cam).normalized()
        if n.dot(v) > -0.05:
            continue
        for g in G:
            if g[1].normalized().dot(n) > math.cos(math.radians(seuil)):
                g[0] += p.area
                g[1] += n * p.area
                g[2] += c * p.area
                break
        else:
            G.append([p.area, n * p.area, c * p.area])
    r = []
    for a, n, c in sorted(G, key=lambda g: -g[0]):
        if a < mini:
            continue
        n, c = n.normalized(), c / a
        v = (c - cam).normalized()
        r.append((a, c, n, v - 2 * v.dot(n) * n))
    if dit:
        for i, (a, c, n, d) in enumerate(r[:8]):
            print("   %s plat %d : aire %.3f, centre (%.2f %.2f %.2f), normale (%.2f %.2f %.2f), reflète (%.2f %.2f %.2f)" % (o.name, i, a, *c, *n, *d), flush=True)
    return r


def lier(c, pieces, noms):
    """cette carte n'éclaire que les pièces dont le nom commence par un des noms donnés (les autres ne la voient pas)"""
    g = bpy.data.collections.new("Pour_" + c.name)
    for o in pieces:
        if o.name.startswith(tuple(noms)):
            g.objects.link(o)
    c.hide_render = not g.objects                                      # une liste vide voudrait dire « tout le monde »
    c.light_linking.receiver_collection = g
    return c


def carte_reflet(nom, plat, dist, larg, haut, coul, force, dec=(0, 0), axe=(1, 0, 0), **k):
    """une carte posée exactement là où ce plat la reflète. axe = direction de l'image le long de laquelle court la largeur ;
    dec = décalage (le long de l'axe, en travers), en unités : c'est lui qui fait glisser le bord du reflet sur la lame"""
    a, c, n, d = plat
    u = Vector(axe)
    u = (u - 2 * u.dot(n) * n)                                         # l'axe vu dans le miroir
    u = (u - u.dot(d) * d).normalized()
    w = d.cross(u)
    p = c + d * dist + u * dec[0] + w * dec[1]
    o = carte(nom, p, c, larg, haut, coul, force, **k)
    z = (c - p).normalized()
    x = (u - u.dot(z) * z).normalized()
    y = z.cross(x)
    o.matrix_world = Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1))) @ Matrix.Rotation(math.radians(k.get("rot", 0)), 4, "Z")
    return o


# ------------------------------------------------------------------ RENDU ET IMAGES
def lire_exr(f):
    im = bpy.data.images.load(f, check_existing=False)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1].copy()
    bpy.data.images.remove(im)
    return np.nan_to_num(a)


def tirer(f):
    import time
    t = time.time()
    S.render.filepath = f
    bpy.ops.render.render(write_still=True)
    print("  rendu %s : %.0f s" % (os.path.basename(f), time.time() - t), flush=True)
    return lire_exr(f)


def ecrire_png(a, f):
    """a : 0..1, déjà en couleurs d'écran. Un grain d'un demi-niveau évite les marches dans les dégradés."""
    h, w = a.shape[:2]
    rng = np.random.default_rng(7)
    a = np.clip(a + (rng.random((h, w, 1)) + rng.random((h, w, 1)) - 1) * (0.9 / 255), 0, 1)
    im = bpy.data.images.new("png", w, h, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1))], 2).astype(np.float32).ravel())
    im.filepath_raw, im.file_format = f, "PNG"
    im.save()
    bpy.data.images.remove(im)
    print("IMAGE", f, flush=True)


# ------------------------------------------------------------------ RETOUCHE (tableaux H x L x canaux, lumière linéaire)
def _axe(a, sigma, ax):
    """flou gaussien exact le long d'un axe, bords prolongés"""
    n = a.shape[ax]
    k = int(min(math.ceil(sigma * 3), n - 1))
    a = np.moveaxis(a, ax, 0)
    b = np.concatenate([np.repeat(a[:1], k, 0), a, np.repeat(a[-1:], k, 0)])
    m = b.shape[0]
    fr = np.fft.rfftfreq(m)
    g = np.exp(-2 * (math.pi * sigma * fr) ** 2).reshape([-1] + [1] * (b.ndim - 1))
    r = np.fft.irfft(np.fft.rfft(b, axis=0) * g, m, axis=0)[k:k + n]
    return np.moveaxis(r, 0, ax).astype(np.float32)


def flou(a, sigma, sy=None):
    """gaussienne (sigma en pixels ; sy = autre valeur en vertical). Les gros flous passent par une image réduite."""
    sy = sigma if sy is None else sy
    q = int(max(1, min(sigma, sy) // 4))
    if q > 1:
        h, w = a.shape[:2]
        H, W = -(-h // q), -(-w // q)
        b = np.pad(a, ((0, H * q - h), (0, W * q - w)) + ((0, 0),) * (a.ndim - 2), mode="edge")
        b = b.reshape((H, q, W, q) + a.shape[2:]).mean((1, 3))
        b = _axe(_axe(b, sy / q, 0), sigma / q, 1)
        return agrandir(b, w, h, q)
    return _axe(_axe(a, sy, 0), sigma, 1)


def agrandir(b, w, h, q):
    y, x = np.clip((np.arange(h) + 0.5) / q - 0.5, 0, b.shape[0] - 1), np.clip((np.arange(w) + 0.5) / q - 0.5, 0, b.shape[1] - 1)
    i, j = np.minimum(y.astype(int), max(b.shape[0] - 2, 0)), np.minimum(x.astype(int), max(b.shape[1] - 2, 0))
    s = (-1, 1) + (1,) * (b.ndim - 2)
    ty, tx = (y - i).reshape(s).astype(np.float32), (x - j).reshape((1, -1) + (1,) * (b.ndim - 2)).astype(np.float32)
    i2, j2 = np.minimum(i + 1, b.shape[0] - 1), np.minimum(j + 1, b.shape[1] - 1)
    v = b[i] * (1 - ty) + b[i2] * ty
    return v[:, j] * (1 - tx) + v[:, j2] * tx


def halo(a, seuil=1.0, force=0.12, tailles=(0.004, 0.012, 0.035), teinte=(1, 1, 1)):
    """la lueur d'un objectif autour de ce qui brille ; tailles en fraction de la largeur"""
    b = np.maximum(a - seuil, 0)
    b = np.minimum(b, 6.0)
    W = a.shape[1]
    return a + sum(flou(b, t * W) * f for t, f in zip(tailles, (0.5, 0.3, 0.2))) * force / 0.33 * np.array(teinte, np.float32)


def ton(a, expo=1.0, genou=0.60, contraste=0.0, satur=1.0):
    """lumière -> écran : droit jusqu'au genou puis épaule douce (les blancs ne claquent pas), petit contraste, sRGB"""
    a = np.maximum(a * expo, 0)
    y = (a * np.array((0.2126, 0.7152, 0.0722), np.float32)).sum(2, keepdims=True)
    a = np.maximum(y + (a - y) * satur, 0)
    ep = lambda x: np.where(x <= genou, x, genou + (1 - genou) * (1 - np.exp(-(x - genou) / (1 - genou))))
    m = np.maximum(a.max(2, keepdims=True), 1e-6)
    a = 0.45 * ep(a) + 0.55 * a * ep(m) / m                            # canal par canal, l'or vire au citron : on garde à moitié la teinte d'origine
    s = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.maximum(a, 1e-8) ** (1 / 2.4) - 0.055)
    if contraste:
        s = s + contraste * (s * s * (3 - 2 * s) - s)
    return s


def grille(w, h):
    """X, Y en fraction de la LARGEUR, centre de l'image = 0, Y vers le haut"""
    X, Y = np.meshgrid((np.arange(w) + 0.5) / w - 0.5, -((np.arange(h) + 0.5) / w - 0.5 * h / w))
    return X.astype(np.float32), Y.astype(np.float32)


def pas(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bruit(w, h, ech, graine=0, octaves=5, gain=0.5, etire=(1, 1)):
    """bruit fractal 0..1, ech = nombre de bosses dans la largeur"""
    rng = np.random.default_rng(graine)
    r = np.zeros((h, w), np.float32)
    X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / w)
    tot = 0
    for o in range(octaves):
        f = ech * 2 ** o
        gx, gy = f / etire[0], f / etire[1]
        G = rng.random((int(gy * h / w) + 4, int(gx) + 4)).astype(np.float32)
        x, y = X * gx + 0.5, Y * gy + 0.5
        i, j = x.astype(int), y.astype(int)
        u, v = x - i, y - j
        u, v = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10)
        a = gain ** o
        r += a * ((G[j, i] * (1 - u) + G[j, i + 1] * u) * (1 - v) + (G[j + 1, i] * (1 - u) + G[j + 1, i + 1] * u) * v)
        tot += a
    return r / tot


def bruit_uv(u, v, graine=0, octaves=4, gain=0.5):
    """bruit fractal 0..1 lu en des points quelconques (perspective, volutes)"""
    T = np.random.default_rng(graine).random((256, 256)).astype(np.float32)
    r, tot = 0, 0
    for o in range(octaves):
        x, y = u * 2 ** o + 17.3 * o, v * 2 ** o + 9.1 * o
        i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
        a, b = (x - i).astype(np.float32), (y - j).astype(np.float32)
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        g = lambda di, dj: T[(j + dj) & 255, (i + di) & 255]
        r = r + gain ** o * ((g(0, 0) * (1 - a) + g(1, 0) * a) * (1 - b) + (g(0, 1) * (1 - a) + g(1, 1) * a) * b)
        tot += gain ** o
    return r / tot


def disques(w, h, liste, bord=0.12, anneau=0.35):
    """taches rondes d'un arrière-plan flou : liste de (x, y, r, (r, v, b), force) en fraction de largeur ; bord un peu plus clair, comme un vrai objectif"""
    im = np.zeros((h, w, 3), np.float32)
    for x, y, r, c, f in liste:
        cx, cy, R = (x + 0.5) * w, 0.5 * h - y * w, r * w
        x0, x1, y0, y1 = int(max(cx - R - 2, 0)), int(min(cx + R + 3, w)), int(max(cy - R - 2, 0)), int(min(cy + R + 3, h))
        if x0 >= x1 or y0 >= y1:
            continue
        Y, X = np.mgrid[y0:y1, x0:x1]
        d = np.hypot(X + 0.5 - cx, Y + 0.5 - cy) / R
        m = (1 - pas(d, 1 - bord, 1.0)) * (1 - anneau + anneau * np.clip(d, 0, 1) ** 3)
        im[y0:y1, x0:x1] += (m * f)[..., None] * np.array(c, np.float32)
    return im


def melange(fond, a, transparence=None):
    """a (RGBA prémultiplié) posé sur le fond"""
    return a[..., :3] + fond * (1 - a[..., 3:])
