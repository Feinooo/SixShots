# -*- coding: utf-8 -*-
"""
SIX SHOTS - images du VIP de saison (tout est fait maison : géométrie Blender + textures calculées en numpy).

  blender -b --factory-startup -P vip_images.py -- badge --saison 1 [--sortie DOSSIER] [--rendu 1024] [--ech 256]
  blender -b --factory-startup -P vip_images.py -- icone_vip --saison 1 ...
  blender -b --factory-startup -P vip_images.py -- icone_luck [--duree 3H|1D|3D] ...
  blender -b --factory-startup -P vip_images.py -- icone_streak ...

  badge       Badge_VIP_Saison<N>.png (512, fond transparent) et Badge_VIP_Saison<N>_128.png
  icone_vip   Icone_VIP_Saison<N>.png (512, fond plein, tout tient dans le cercle inscrit)
  icone_luck  Icone_Luck_2X_Forever.png (512, fond plein) ; avec --duree : la luck de 3 heures, 1 jour ou 3 jours
  icone_streak Icone_Restore_Streak.png (512, fond plein)

NOUVELLE SAISON : choisir son émail dans EMAUX (une ligne), puis lancer « badge --saison 2 ». Le reste (laiton,
barillet, cartouche VIP) ne change pas : c'est la famille.
Police : Montserrat Black (SIL Open Font License), lue dans l'installation de Roblox ; à défaut, Inter de Blender (OFL).
Repère : l'image couvre x, y de -1 à 1 ; z vient vers la caméra.
"""
import glob
import math
import os
import struct
import sys
import tempfile
import zlib

import bpy
import numpy as np

# ------------------------------------------------------------------ RÉGLAGES
# un émail par saison : (couleur au centre, couleur au bord), RGB 0-255
EMAUX = {
    1: ((44, 74, 190), (10, 16, 58)),    # bleu nuit
    2: ((20, 140, 92), (4, 40, 30)),     # sapin (proposition, à valider le jour venu)
    3: ((178, 30, 58), (52, 5, 18)),     # rubis (proposition)
    4: ((132, 52, 160), (36, 10, 52)),   # prune (proposition)
}
LAITON = (232, 198, 132)
LAITON_CLAIR = (255, 236, 194)
BRONZE = (84, 56, 22)
GRAVURE = (56, 37, 12)


def arguments():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    o = {"quoi": a[0] if a else "badge", "saison": 1, "rendu": 1024, "ech": 256,
         "sortie": os.path.dirname(os.path.abspath(__file__)), "email": None, "duree": None}
    i = 1
    while i < len(a):
        c = a[i].lstrip("-")
        o[c] = int(a[i + 1]) if c in ("saison", "rendu", "ech", "email") else a[i + 1]
        i += 2
    return o


OPT = arguments()


# ------------------------------------------------------------------ COULEURS / PNG
def lin(c):
    c = np.asarray(c, dtype=float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin4(c):
    return tuple(float(v) for v in lin(c)) + (1.0,)


def vers_srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def ecrire_png(chemin, img):
    """img : HxWx3 ou 4, 0..1 (sRGB, alpha non prémultiplié). PNG nu, sans aucune métadonnée."""
    h, w, n = img.shape
    o = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    brut = b"".join(b"\x00" + o[y].tobytes() for y in range(h))

    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if n == 4 else 2, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))
    print("ECRIT", chemin)


def reduire(img, n):
    """HxHx4 (sRGB, alpha droit) -> n x n : moyenne en lumière linéaire prémultipliée (pas de liseré sale)."""
    k = img.shape[0] // n
    a = img[..., 3:4]
    p = np.concatenate([lin(img[..., :3] * 255) * a, a], axis=2)
    p = p.reshape(n, k, n, k, 4).mean(axis=(1, 3))
    a = p[..., 3:4]
    return np.concatenate([vers_srgb(p[..., :3] / np.maximum(a, 1e-6)), a], axis=2)


def nettete(img, force):
    """léger renfort de netteté, sans toucher à l'alpha."""
    a = img[..., 3:4]
    p = img[..., :3] * a
    flou, poids = np.zeros_like(p), np.zeros_like(a)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            q = (2 - abs(dx)) * (2 - abs(dy))
            flou += q * np.roll(p, (dy, dx), (0, 1))
            poids += q * np.roll(a, (dy, dx), (0, 1))
    c = img[..., :3] + force * (img[..., :3] - flou / np.maximum(poids, 1e-6)) * (a > 0.02)
    return np.concatenate([np.clip(c, 0, 1), a], axis=2)


def etaler(img, tours=24):
    """étale la couleur du bord sous les pixels transparents : aucun halo quand Roblox réduit l'image."""
    c, a = img[..., :3].copy(), img[..., 3:4]
    ok = (a > 0.5).astype(float)
    c *= ok
    for _ in range(tours):
        s, n = np.zeros_like(c), np.zeros_like(ok)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            s += np.roll(c * ok, (dy, dx), (0, 1))
            n += np.roll(ok, (dy, dx), (0, 1))
        neuf = (ok < 0.5) & (n > 0)
        c = np.where(neuf, s / np.maximum(n, 1), c)
        ok = np.where(neuf, 1.0, ok)
    bord = (a > 0.5)
    return np.concatenate([np.where(bord, img[..., :3], np.where(a > 0.02, 0.5 * c + 0.5 * img[..., :3], c)), a], axis=2)


# ------------------------------------------------------------------ SCÈNE
def scene_vide():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = OPT["ech"]
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.cycles.glossy_bounces = 2  # pas de rougeoiement entre deux faces dorées
    s.cycles.sample_clamp_indirect = 4.0
    try:
        p = bpy.context.preferences.addons["cycles"].preferences
        for t in ("OPTIX", "CUDA"):
            try:
                p.compute_device_type = t
                break
            except TypeError:
                pass
        p.get_devices()
        for d in p.devices:
            d.use = d.type != "CPU"
        s.cycles.device = "GPU"
    except Exception as e:
        print("GPU indisponible :", e)
    s.render.resolution_x = s.render.resolution_y = OPT["rendu"]
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = "Khronos PBR Neutral"
    s.view_settings.look = "None"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.render.image_settings.color_depth = "16"
    d = 7.0
    cam = bpy.data.cameras.new("Cam")
    cam.angle = 2 * math.atan(1 / d)
    co = bpy.data.objects.new("Cam", cam)
    co.location = (0, 0, d)
    s.collection.objects.link(co)
    s.camera = co
    return s


def environnement(force=1.0, zenith=1.0):
    """le studio : une image d'environnement calculée (boîtes à lumière douces), pour de vrais reflets de métal."""
    H, W = 512, 1024
    v = ((np.arange(H) + 0.5) / H - 0.5) * math.pi
    u = ((np.arange(W) + 0.5) / W - 0.5) * 2 * math.pi
    U, V = np.meshgrid(u, v)
    D = np.stack([-np.cos(V) * np.cos(U), -np.cos(V) * np.sin(U), np.sin(V)], axis=2)
    E = np.zeros((H, W, 3))

    def pas(x):
        x = np.clip(x, 0, 1)
        return x * x * (3 - 2 * x)

    def boite(c, a, b, val, coul, doux=0.12):
        c = np.array(c, float) / np.linalg.norm(c)
        t = np.cross((0, 0, 1.0), c)
        t = t / np.linalg.norm(t) if np.linalg.norm(t) > 1e-3 else np.array((1.0, 0, 0))
        w = np.cross(c, t)
        z = D @ c
        zz = np.maximum(z, 1e-3)
        x, y = np.abs(D @ t) / zz, np.abs(D @ w) / zz
        m = pas((a - x) / doux + 0.5) * pas((b - y) / doux + 0.5) * (z > 0.02)
        E[...] += (m * val)[..., None] * np.array(coul)

    chaud, neutre, or_ = (1, 0.95, 0.86), (1, 0.98, 0.95), (1, 0.80, 0.52)
    E += 0.05 * np.array((1, 0.95, 0.9))
    # au-dessus : dégradé en y (clair en haut, bande sombre juste sous le milieu, remontée en bas) = laiton poli
    ang = np.degrees(np.arctan2(D[..., 1], np.maximum(D[..., 2], 1e-3)))
    g = np.interp(ang, [-60, -34, -18, -7, 3, 14, 28, 50, 80], [0.05, 0.25, 0.85, 0.42, 0.75, 1.15, 1.3, 0.6, 0.1])
    E += (g * (D[..., 2] > 0) * zenith)[..., None] * np.array(chaud)
    boite((-0.25, 0.85, 0.55), 1.1, 0.28, 5.0, neutre)
    boite((-0.95, 0.15, 0.45), 0.7, 0.14, 2.6, chaud)
    boite((0.95, -0.05, 0.40), 0.7, 0.12, 2.2, chaud)
    boite((0.25, -0.92, 0.32), 0.9, 0.10, 1.6, or_)
    img = bpy.data.images.new("env", W, H, float_buffer=True)
    px = np.ones((H, W, 4), dtype=np.float32)
    px[..., :3] = E * force
    img.pixels.foreach_set(px.ravel())
    w = bpy.context.scene.world or bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    n = w.node_tree.nodes
    n.clear()
    t, b, o = n.new("ShaderNodeTexEnvironment"), n.new("ShaderNodeBackground"), n.new("ShaderNodeOutputWorld")
    t.image = img
    w.node_tree.links.new(t.outputs[0], b.inputs[0])
    w.node_tree.links.new(b.outputs[0], o.inputs[0])


def lampe(pos, energie, taille, coul=(1, 0.96, 0.9)):
    l = bpy.data.lights.new("L", "AREA")
    l.energy, l.size, l.color = energie, taille, coul
    o = bpy.data.objects.new("L", l)
    o.location = pos
    from mathutils import Vector
    o.rotation_euler = (-Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


# ------------------------------------------------------------------ MATIÈRES
def matiere(nom, coul, metal=1.0, rug=0.2, vernis=0.0, rug_vernis=0.03, bombe=None):
    """bombe = (kx, ky, cx, cy) : la face plate prend les reflets d'une face doucement galbée autour de (cx, cy)"""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = lin4(coul)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rug
    b.inputs["Coat Weight"].default_value = vernis
    b.inputs["Coat Roughness"].default_value = rug_vernis
    if bombe:
        a = m.node_tree
        g, t = a.nodes.new("ShaderNodeNewGeometry"), a.nodes.new("ShaderNodeTexCoord")
        d, k, p, n = (a.nodes.new("ShaderNodeVectorMath") for _ in range(4))
        d.operation, k.operation, p.operation, n.operation = "SUBTRACT", "MULTIPLY", "ADD", "NORMALIZE"
        d.inputs[1].default_value = (bombe[2], bombe[3], 0)
        k.inputs[1].default_value = (bombe[0], bombe[1], 0)
        a.links.new(t.outputs["Object"], d.inputs[0])
        a.links.new(d.outputs[0], k.inputs[0])
        a.links.new(g.outputs["Normal"], p.inputs[0])
        a.links.new(k.outputs[0], p.inputs[1])
        a.links.new(p.outputs[0], n.inputs[0])
        a.links.new(n.outputs[0], b.inputs["Normal"])
    return m


def image_np(nom, a, donnees=False):
    """tableau HxWx3 (linéaire) ou HxW, y vers le haut, plan [-1, 1]"""
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, axis=2)
    h, w, _ = a.shape
    img = bpy.data.images.new(nom, w, h, float_buffer=True, is_data=donnees)
    px = np.ones((h, w, 4), dtype=np.float32)
    px[..., :3] = a
    img.pixels.foreach_set(px.ravel())
    return img


def email_guilloche(nom, centre, bord, rayon, rayons=90, relief=0.38, rug=0.24, ondes=4.5, centre_xy=(0, 0), amp=1.3,
                    fondu=1.0):
    """émail translucide sur métal guilloché : soleil ondulé gravé dessous, couleur plus dense au bord, vernis lisse."""
    N = 2048
    v = (np.arange(N) + 0.5) / N * 2 - 1
    x, y = np.meshgrid(v, v)
    x, y = x - centre_xy[0], y - centre_xy[1]
    r, t = np.hypot(x, y), np.arctan2(y, x)
    h = 0.5 + 0.5 * np.cos(rayons * t + amp * np.sin(2 * math.pi * r * ondes / 2))
    h = h ** 0.8 * np.clip(r / 0.22, 0, 1) ** 1.5
    k = np.clip(r / rayon, 0, 1) ** (1.6 * fondu)
    coul = lin(centre) * (1 - k)[..., None] + lin(bord) * k[..., None]
    m = matiere(nom, bord, 1.0, rug, 1.0, 0.04)
    a = m.node_tree
    b = next(n for n in a.nodes if n.type == "BSDF_PRINCIPLED")
    tc, mp = a.nodes.new("ShaderNodeTexCoord"), a.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    mp.inputs["Scale"].default_value = (0.5, 0.5, 1)
    a.links.new(tc.outputs["Object"], mp.inputs[0])
    ti, tb, bu = a.nodes.new("ShaderNodeTexImage"), a.nodes.new("ShaderNodeTexImage"), a.nodes.new("ShaderNodeBump")
    ti.image, tb.image = image_np(nom + "_c", coul, True), image_np(nom + "_h", h, True)
    for q in (ti, tb):
        q.extension = "EXTEND"
        q.interpolation = "Cubic"
        a.links.new(mp.outputs[0], q.inputs[0])
    bu.inputs["Strength"].default_value = relief
    bu.inputs["Distance"].default_value = 0.02
    a.links.new(tb.outputs[0], bu.inputs["Height"])
    a.links.new(bu.outputs[0], b.inputs["Normal"])
    a.links.new(ti.outputs[0], b.inputs["Base Color"])
    return m


# ------------------------------------------------------------------ GÉOMÉTRIE
def objet(nom, donnees, mat=None, z=0.0):
    o = bpy.data.objects.new(nom, donnees)
    o.location.z = z
    bpy.context.scene.collection.objects.link(o)
    if mat:
        donnees.materials.append(mat)
    return o


def maille_anneaux(nom, anneaux, mat, ferme_centre=False, lisse=True):
    """anneaux : liste de tableaux Nx3 (même N), reliés entre eux, de l'extérieur vers l'intérieur."""
    n = len(anneaux[0])
    v = np.concatenate(anneaux)
    f = []
    for k in range(len(anneaux) - 1):
        for i in range(n):
            j = (i + 1) % n
            f.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if ferme_centre:
        f.append(tuple((len(anneaux) - 1) * n + i for i in range(n)))
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v.tolist(), [], f)
    if lisse:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    return objet(nom, me, mat)


def arc(cx, cz, r, a0, a1, n):
    t = np.radians(np.linspace(a0, a1, n))
    return [(cx + r * math.cos(q), cz + r * math.sin(q)) for q in t]


def police():
    base = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Roblox", "Versions")
    c = sorted(glob.glob(os.path.join(base, "*", "content", "fonts", "Montserrat-Black.ttf")))
    if c:
        return bpy.data.fonts.load(c[-1], check_existing=True)
    print("ATTENTION : Montserrat introuvable, police Inter de Blender")
    return bpy.data.fonts.load(os.path.join(bpy.utils.system_resource("DATAFILES"), "fonts", "Inter.woff2"))


def bornes(o):
    bpy.context.view_layer.update()
    b = np.array([tuple(c) for c in o.bound_box])
    return b.min(0), b.max(0)


def nettoyer(c):
    """Montserrat a des contours qui se recoupent (V, P, A...) : on garde le vrai pourtour (règle non nulle), exact."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt, interpolate_bezier
    boucles = []
    for s in c.splines:
        P, pts = list(s.bezier_points), []
        for i, p in enumerate(P):
            q = P[(i + 1) % len(P)]
            v = q.co - p.co
            droit = all(abs(v.cross(h - p.co).z) < 1e-6 for h in (p.handle_right, q.handle_left))
            pts += [p.co.copy()] if droit else interpolate_bezier(p.co, p.handle_right, q.handle_left, q.co, 21)[:-1]
        boucles.append([(p.x, p.y) for p in pts])
    V, E = [], []
    for b in boucles:
        d = len(V)
        V += [Vector(p) for p in b]
        E += [(d + i, d + (i + 1) % len(b)) for i in range(len(b))]
    v, _, f = delaunay_2d_cdt(V, E, [], 0, 1e-6)[:3]
    A = np.concatenate([np.array(b) for b in boucles])
    B = np.concatenate([np.roll(np.array(b), -1, 0) for b in boucles])
    bords = {}
    for t in f:
        m = sum((v[i] for i in t), Vector((0, 0))) / len(t)
        cote = (B[:, 0] - A[:, 0]) * (m.y - A[:, 1]) - (m.x - A[:, 0]) * (B[:, 1] - A[:, 1])
        n = np.sum((A[:, 1] <= m.y) & (B[:, 1] > m.y) & (cote > 0)) - np.sum((A[:, 1] > m.y) & (B[:, 1] <= m.y) & (cote < 0))
        if n != 0:
            for i in range(len(t)):
                a, b = t[i], t[(i + 1) % len(t)]
                if (b, a) in bords:
                    del bords[(b, a)]
                else:
                    bords[(a, b)] = True
    suite = dict(bords.keys())
    c.splines.clear()
    while suite:
        a0 = next(iter(suite))
        ch, a = [], a0
        while a in suite:
            ch.append(v[a])
            a = suite.pop(a)
        s = c.splines.new("POLY")
        s.points.add(len(ch) - 1)
        for p, q in zip(s.points, ch):
            p.co = (q.x, q.y, 0, 1)
        s.use_cyclic_u = True


def courbe_texte(corps, haut, cx, cy, espace=1.0, largeur_max=None):
    """texte -> courbe 2D (contours), centrée sur (cx, cy), hauteur des capitales = haut"""
    d = bpy.data.curves.new("T_" + corps, "FONT")
    d.body, d.font, d.size, d.space_character = corps, police(), 1.0, espace
    o = objet("T_" + corps, d)
    a, b = bornes(o)
    e = haut / (b[1] - a[1])
    if largeur_max:
        e = min(e, largeur_max / (b[0] - a[0]))
    d.size = e
    a, b = bornes(o)
    for q in bpy.context.selected_objects:
        q.select_set(False)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target="CURVE")
    o = bpy.context.view_layer.objects.active
    from mathutils import Matrix
    o.data.transform(Matrix.Translation((cx - (a[0] + b[0]) / 2, cy - (a[1] + b[1]) / 2, 0)))
    nettoyer(o.data)
    return o


def relief(o, mat, z, ep, biseau, grossir=0.0, res=4):
    """donne une épaisseur biseautée à une courbe 2D ; grossir > 0 : contour élargi"""
    c = o.data
    c.dimensions, c.fill_mode = "2D", "BOTH"
    c.resolution_u = 24
    c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = ep, biseau, res, grossir - biseau
    c.materials.clear()
    c.materials.append(mat)
    o.location.z = z
    return o


def copie(o):
    n = bpy.data.objects.new(o.name + "_c", o.data.copy())
    bpy.context.scene.collection.objects.link(n)
    return n


def rect_arrondi(c, cx, cy, dx, dy, r, trou=False):
    """ajoute un rectangle arrondi (demi-tailles dx, dy) aux contours de la courbe c (trou : tourne à l'envers)"""
    k = 0.5523 * r
    pts = []
    for sx, sy, ordre in ((1, 1, 0), (-1, 1, 1), (-1, -1, 0), (1, -1, 1)):
        A = (cx + sx * dx, cy + sy * (dy - r))
        B = (cx + sx * (dx - r), cy + sy * dy)
        Ah, Bh = (A[0], A[1] + sy * k), (B[0] + sx * k, B[1])
        pts += [(A, None, Ah), (B, Bh, None)] if ordre == 0 else [(B, None, Bh), (A, Ah, None)]
    if trou:
        pts = [(p, hd, hg) for p, hg, hd in reversed(pts)]
    s = c.splines.new("BEZIER")
    s.bezier_points.add(len(pts) - 1)
    for i, (p, hg, hd) in enumerate(pts):
        b = s.bezier_points[i]
        b.handle_left_type = b.handle_right_type = "FREE"
        q, n = pts[i - 1][0], pts[(i + 1) % len(pts)][0]
        b.co = (*p, 0)
        b.handle_left = (*(hg or [p[j] + (q[j] - p[j]) / 3 for j in (0, 1)]), 0)
        b.handle_right = (*(hd or [p[j] + (n[j] - p[j]) / 3 for j in (0, 1)]), 0)
    s.use_cyclic_u = True


def courbe_vide(nom):
    c = bpy.data.curves.new(nom, "CURVE")
    c.dimensions = "2D"
    return objet(nom, c)


def en_maille(o):
    """courbe -> maille soudée"""
    import bmesh
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    # arêtes vives gardées, le reste lissé ; les grandes faces restent bien plates
    b = bmesh.new()
    b.from_mesh(me)
    for f in b.faces:
        f.smooth = True
    for e in b.edges:
        e.smooth = e.calc_face_angle(0) < math.radians(33)
    b.to_mesh(me)
    b.free()
    n = objet(o.name + "_m", me)
    m = n.modifiers.new("Normales", "WEIGHTED_NORMAL")
    m.keep_sharp = True
    n.matrix_world = o.matrix_world
    bpy.data.objects.remove(o, do_unlink=True)
    return n


def plaque_vip(cx, cy, dx, dy, r, h_texte, z, ep, biseau, m_plaque, m_fond, m_lisere, lisere=0.0, saillie=0.02,
               espace=1.04, creux=0.03):
    """plaque de laiton, « VIP » gravé (les lettres sont de vrais trous chanfreinés), fond d'émail brun, liseré en saillie"""
    o = courbe_texte("VIP", h_texte, cx, cy, espace)
    for s in o.data.splines:  # lettres à l'envers = trous dans la plaque
        c = [tuple(p.co) for p in s.points][::-1]
        for p, q in zip(s.points, c):
            p.co = q
    rect_arrondi(o.data, cx, cy, dx, dy, r)
    en_maille(relief(o, m_plaque, z, ep, biseau))
    haut = z + ep + biseau
    # l'émail brun remplit le fond des lettres
    f = courbe_vide("Fond_VIP")
    rect_arrondi(f.data, cx, cy, dx - 0.03, dy - 0.03, max(r - 0.03, 0.01))
    f.data.materials.append(m_fond)
    f.data.fill_mode = "BOTH"
    f.data.extrude = 0.002
    f.location.z = haut - creux + 0.006
    if lisere:
        l = courbe_vide("Lisere")
        rect_arrondi(l.data, cx, cy, dx, dy, r)
        rect_arrondi(l.data, cx, cy, dx - lisere, dy - lisere, max(r - lisere, 0.01), True)
        relief(l, m_lisere, z + saillie, ep, min(biseau, lisere * 0.45))


def email_de(saison):
    k = OPT["email"] or saison  # --email N : essayer l'émail d'une autre saison
    if k not in EMAUX:
        raise SystemExit("Saison %d : ajoute d'abord sa couleur d'émail dans EMAUX" % k)
    return EMAUX[k]


# ------------------------------------------------------------------ LE BADGE
def badge(saison):
    s = scene_vide()
    s.render.film_transparent = True
    cy = 0.035
    environnement(1.0)
    lampe((-1.6, 2.6, 3.2), 55, 1.2)
    laiton = matiere("Laiton", (243, 211, 148), 1, 0.17)  # plus clair que la plaque : le bord doit tenir à 28 px
    clair = matiere("Laiton_clair", LAITON_CLAIR, 1, 0.24, bombe=(0.10, 0.30, 0, cy + 0.02))
    bronze = matiere("Bronze", BRONZE, 1, 0.35)
    brun = matiere("Gravure", (44, 27, 8), 0.0, 0.5)
    centre, bord = email_de(saison)
    m_cart = matiere("Laiton_cartouche", (243, 211, 148), 1, 0.2, bombe=(0.1, 1.3, 0, cy - 0.76))
    N = 720
    th = np.arange(N) / N * 2 * math.pi

    # silhouette : un barillet de revolver vu de face, six cannelures (0, 60, ... 300 degrés)
    def cannelure(prof, larg):
        d = (np.degrees(th) + 30) % 60 - 30
        c = prof * np.sqrt(np.clip(1 - (d / larg) ** 2, 0, 1))  # gouge ronde de la fraise...
        g = np.exp(-0.5 * (np.arange(-12, 13) / 4.0) ** 2)      # ... aux arêtes adoucies
        return np.convolve(np.tile(c, 3), g / g.sum(), "same")[N:2 * N]

    R = 0.915

    def anneau(d, z, k):
        r = R - d - k * cannelure(0.105, 10.5)
        return np.stack([r * np.cos(th), r * np.sin(th) + cy, np.full(N, z)], axis=1)

    # semelle de bronze foncé : un fin trait sombre dehors, le bord reste net sur fond clair
    prof = [(-0.018, -0.06, 1), (-0.018, 0.012, 1), (-0.012, 0.02, 1), (0.05, 0.02, 1)]
    maille_anneaux("Semelle", [anneau(*p) for p in prof], bronze, True)
    # jonc de laiton bombé, puis gorge et petit filet au bord de l'émail
    larg = 0.175
    prof = [(0.0, 0.0, 1.0)]
    for x, z in arc(0, 0, 1, 180, 0, 25):
        q = (x + 1) / 2
        prof.append((q * 0.142, 0.02 + 0.022 * min(q * 2, 1) + (0.088 - 0.022 * min(q * 2, 1)) * max(z, 0) ** 0.8, 1 - 0.55 * q))
    for x, z in arc(0, 0, 1, 180, 0, 13):
        q = (x + 1) / 2
        prof.append((0.144 + q * (larg - 0.144), 0.038 + 0.024 * z, 0.45 * (1 - q)))
    prof.append((larg, -0.02, 0))
    maille_anneaux("Jonc", [anneau(*p) for p in prof], laiton)
    # émail : léger bombé
    Re = R - larg + 0.004
    ann = []
    for q in 1 - np.linspace(0, 0.98 ** 0.5, 70) ** 2:
        z = 0.012 + 0.03 * (1 - q * q) + 0.04 * (1 - q ** 14) ** 0.6  # cabochon : plat au milieu, plongeant au bord
        ann.append(np.stack([Re * q * np.cos(th), Re * q * np.sin(th) + cy, np.full(N, z)], axis=1))
    maille_anneaux("Email", ann, email_guilloche("Email", centre, bord, Re, centre_xy=(0, cy)), True)

    # le grand chiffre, en relief
    t = courbe_texte(str(saison), 1.02, -0.02, cy + 0.085, largeur_max=0.98)
    ombre = copie(t)
    en_maille(relief(ombre, bronze, 0.07, 0.02, 0.008, 0.02))
    en_maille(relief(t, clair, 0.10, 0.05, 0.036, 0.0, 6))
    # le cartouche « VIP », posé en bas entre deux cannelures
    b = courbe_vide("Cartouche_semelle")
    rect_arrondi(b.data, 0, cy - 0.775, 0.352, 0.172, 0.085)
    relief(b, bronze, 0.07, 0.06, 0.008)
    plaque_vip(0, cy - 0.775, 0.33, 0.15, 0.07, 0.185, 0.12, 0.05, 0.012, m_cart, brun, laiton)
    return "Badge_VIP_Saison%d" % saison, True, []


# ------------------------------------------------------------------ LES ICÔNES DE PRODUIT
def fond_email(centre, bord, cy, **k):
    me = bpy.data.meshes.new("Fond")
    e = 1.3
    me.from_pydata([(-e, -e, 0), (e, -e, 0), (e, e, 0), (-e, e, 0)], [], [(0, 1, 2, 3)])
    return objet("Fond", me, email_guilloche("Fond", centre, bord, 1.25, centre_xy=(0, cy), **k), -0.14)


def icone_vip(saison):
    scene_vide()
    environnement(1.0)
    lampe((-1.8, 3.0, 3.4), 90, 1.0)
    cy = 0.15
    bronze = matiere("Bronze", BRONZE, 1, 0.35)
    brun = matiere("Gravure", (44, 27, 8), 0.0, 0.5)
    laiton = matiere("Laiton", LAITON, 1, 0.18, bombe=(0.08, 0.75, 0, cy - 0.02))
    lis = matiere("Liseré", LAITON_CLAIR, 1, 0.16)
    lettres = matiere("Lettres", LAITON_CLAIR, 1, 0.24, bombe=(0.05, 1.2, 0, -0.52))
    centre, bord = email_de(saison)
    fond_email([c * 0.88 for c in centre], [c * 0.45 for c in bord], 0.12, rayons=60, relief=0.22, rug=0.35, ondes=2.0, amp=0.5, fondu=0.8)
    b = courbe_vide("Semelle")
    rect_arrondi(b.data, 0, cy, 0.79, 0.355, 0.185)
    relief(b, bronze, 0.0, 0.05, 0.015)
    plaque_vip(0, cy, 0.765, 0.33, 0.16, 0.42, 0.06, 0.06, 0.02, laiton, brun, lis, 0.045, 0.022, creux=0.05)
    t = courbe_texte("SEASON %d" % saison, 0.185, 0, -0.45, 1.08, 1.36)
    o = copie(t)
    en_maille(relief(o, matiere("Encre", (8, 10, 26), 0.0, 0.4), -0.08, 0.02, 0.006, 0.02))
    en_maille(relief(t, lettres, -0.03, 0.03, 0.012, 0.0))
    return "Icone_VIP_Saison%d" % saison, False, [(-0.665, 0.425, 0.17, 1.0), (0.70, -0.125, 0.12, 0.8)]


def trefle(cx, cy, L, z0, H, mat):
    """quatre feuilles en coeur, galbées, avec leur nervure (même dessin que le trèfle du menu SHOP)"""
    q = np.linspace(0, 1, 80)

    def champ(u, v):
        """distance signée à une feuille de longueur 1, pointe à l'origine (négative dedans)"""
        d = []
        for sg in (1, -1):
            cu, cv, ra = 0.05 + 0.62 * q, sg * 0.235 * q, 0.03 + 0.30 * q
            d.append((np.hypot(u[..., None] - cu, v[..., None] - cv) - ra).min(-1))
        k = 0.10
        h = np.clip(0.5 + 0.5 * (d[1] - d[0]) / k, 0, 1)
        return d[1] * (1 - h) + d[0] * h - k * h * (1 - h)

    n = 400
    a = np.arange(n) / n * 2 * math.pi
    c0 = 0.56
    pas = np.linspace(0, 0.9, 901)
    F = champ(c0 + pas[None] * np.cos(a)[:, None], pas[None] * np.sin(a)[:, None])
    i = np.argmax(F > 0, axis=1)
    f0, f1 = F[np.arange(n), i - 1], F[np.arange(n), i]
    ray = pas[i - 1] + (pas[i] - pas[i - 1]) * (-f0) / (f1 - f0)
    for feuille in range(4):
        w = math.radians(45 + 90 * feuille)
        ann = [np.stack([c0 + ray * np.cos(a), ray * np.sin(a), np.zeros(n)], 1)]
        for t in np.linspace(0, 0.995, 110):
            s = 1 - t ** 1.7
            u, v = c0 + s * ray * np.cos(a), s * ray * np.sin(a)
            h = np.full(n, math.sqrt(max(1 - s ** 3.2, 0)))
            m = np.clip((u - 0.12) / 0.12, 0, 1) * np.clip((0.62 - u) / 0.25, 0, 1)
            h = h - 0.10 * np.exp(-(v / 0.018) ** 2) * m
            ann.append(np.stack([u, v, 0.02 + h], 1))
        for r_ in ann:
            u, v = r_[:, 0] * L, r_[:, 1] * L
            r_[:, 0], r_[:, 1] = cx + u * math.cos(w) - v * math.sin(w), cy + u * math.sin(w) + v * math.cos(w)
            r_[:, 2] = z0 + r_[:, 2] * H
        maille_anneaux("Feuille%d" % feuille, ann, mat, True)
    th = np.arange(96) / 96 * 2 * math.pi
    ann = [np.stack([cx + 0.105 * L * k * np.cos(th), cy + 0.105 * L * k * np.sin(th),
                     np.full(96, z0 + H * (0.35 + 0.55 * math.sqrt(max(1 - k * k, 0))))], 1) for k in np.linspace(1, 0.02, 24)]
    maille_anneaux("Coeur", ann, mat, True)


def infini(cx, cy, a, rayon, z, mat, nom="Infini"):
    """lemniscate en jonc de métal ; un brin passe au-dessus de l'autre"""
    c = bpy.data.curves.new(nom, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", rayon, 8
    s = c.splines.new("POLY")
    n = 240
    s.points.add(n - 1)
    for i in range(n):
        t = i / n * 2 * math.pi
        k = 1 + math.sin(t) ** 2
        s.points[i].co = (cx + a * math.cos(t) / k, cy + 1.25 * a * math.sin(t) * math.cos(t) / k, z + 0.5 * rayon * math.sin(t), 1)
    s.use_cyclic_u = True
    s.use_smooth = True
    return objet(nom, c, mat)


# les lucks à durée : (texte, métal du trèfle) ; or et infini = pour toujours
DUREES = {"3H": ("3 HOURS", (226, 140, 92)), "1D": ("1 DAY", (214, 224, 236)), "3D": ("3 DAYS", (248, 204, 116))}


def icone_luck():
    scene_vide()
    environnement(1.0)
    lampe((-1.8, 3.0, 3.4), 90, 1.0)
    duree = DUREES[OPT["duree"]] if OPT["duree"] else None
    or_ = matiere("Or", duree[1] if duree else (248, 204, 116), 1, 0.2)
    lisere = matiere("Or_lisere", (246, 200, 110), 1, 0.2)
    ivoire = matiere("Ivoire", (255, 250, 238), 0.0, 0.25, 0.5)
    nuit = matiere("Nuit", (3, 24, 17), 0.0, 0.4)
    fond_email((22, 120, 78), (2, 22, 17), 0.25, rayons=60, relief=0.22, rug=0.35, ondes=2.0, amp=0.5, fondu=0.8)
    trefle(0, 0.32, 0.585, -0.10, 0.13, or_)
    t = courbe_texte("2X", 0.49, 0, -0.345, 1.02)
    a, b = copie(t), copie(t)
    en_maille(relief(a, nuit, 0.10, 0.03, 0.01, 0.055))
    en_maille(relief(b, lisere, 0.14, 0.03, 0.012, 0.024))
    en_maille(relief(t, ivoire, 0.19, 0.02, 0.014, 0.0))
    if duree:
        d = courbe_texte(duree[0], 0.17, 0, -0.775, 1.06, 1.0)
        o = copie(d)
        en_maille(relief(o, nuit, -0.06, 0.02, 0.006, 0.03))
        en_maille(relief(d, matiere("Or_duree", LAITON_CLAIR, 1, 0.24), -0.01, 0.03, 0.012, 0.0))
        return "Icone_Luck_2X_" + OPT["duree"], False, [(-0.30, 0.74, 0.15, 0.9), (0.475, 0.62, 0.10, 0.7)]
    infini(0, -0.79, 0.215, 0.031, 0.0, or_)
    return "Icone_Luck_2X_Forever", False, [(-0.30, 0.74, 0.15, 0.9), (0.475, 0.62, 0.10, 0.7)]


def contour_lisse(morceaux, pas=14):
    """morceaux = listes de points ; courbe lisse dans un morceau, pointe franche entre deux"""
    pts = []
    for m in morceaux:
        m = [np.array(p, float) for p in m]
        q = [2 * m[0] - m[1]] + m + [2 * m[-1] - m[-2]]
        for i in range(1, len(q) - 2):
            for k in range(pas):
                t = k / pas
                pts.append(0.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t
                                  + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3))
    return pts


def poly(c, pts):
    s = c.splines.new("POLY")
    s.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        s.points[i].co = (p[0], p[1], 0, 1)
    s.use_cyclic_u = True


def icone_streak():
    """la flamme de la série de kills, et la flèche qui la ramène"""
    scene_vide()
    environnement(1.0)
    lampe((-1.8, 3.0, 3.4), 90, 1.0)
    or_ = matiere("Or", (248, 204, 116), 1, 0.2)
    nuit = matiere("Nuit", (34, 6, 10), 0.0, 0.4)
    rouge = matiere("Feu", (255, 74, 16), 0.0, 0.25, 0.6)
    jaune = matiere("Coeur", (255, 206, 52), 0.0, 0.25, 0.6)
    fond_email((150, 34, 40), (36, 5, 16), 0.0, rayons=60, relief=0.22, rug=0.35, ondes=2.0, amp=0.5, fondu=0.8)
    grande = [[(-0.08, 0.92), (0.10, 0.66), (0.20, 0.40), (0.22, 0.12)], [(0.22, 0.12), (0.32, 0.20), (0.41, 0.40)],
              [(0.41, 0.40), (0.53, 0.14), (0.56, -0.16), (0.42, -0.46), (0.16, -0.61), (-0.14, -0.61), (-0.42, -0.46), (-0.56, -0.16),
               (-0.47, 0.12), (-0.25, 0.36), (-0.11, 0.60), (-0.08, 0.92)]]
    petite = [[(0.02, 0.34), (0.15, 0.10), (0.33, -0.10), (0.33, -0.34), (0.16, -0.53), (-0.13, -0.53), (-0.31, -0.36), (-0.28, -0.12), (-0.08, 0.08), (0.02, 0.34)]]
    k, dy = 0.60, -0.06

    def forme(nom, m, e=1.0):
        c = courbe_vide(nom)
        poly(c.data, [(p[0] * k * e, p[1] * k * e + dy) for p in contour_lisse(m)])
        return c
    en_maille(relief(forme("F0", grande), nuit, 0.02, 0.05, 0.012, 0.075))
    en_maille(relief(forme("F1", grande), or_, 0.08, 0.05, 0.016, 0.036))
    en_maille(relief(forme("F2", grande), rouge, 0.13, 0.05, 0.022, 0.0))
    en_maille(relief(forme("F3", petite), jaune, 0.19, 0.04, 0.020, 0.0))
    # la flèche : presque un tour complet, dans le sens « retour »
    R, ep, a0, a1 = 0.755, 0.062, math.radians(62), math.radians(62 + 292)
    n = 90
    ext = [((R + ep) * math.cos(a0 + (a1 - a0) * i / n), (R + ep) * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    inte = [((R - ep) * math.cos(a0 + (a1 - a0) * i / n), (R - ep) * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n, -1, -1)]
    # la pointe est au départ (62°) : la flèche tourne dans le sens inverse des aiguilles vue de la fin vers le début
    u, t = np.array((math.cos(a0), math.sin(a0))), np.array((math.sin(a0), -math.cos(a0)))
    c0 = u * R
    tete = [tuple(c0 + u * 0.17), tuple(c0 + t * 0.27), tuple(c0 - u * 0.17)]
    f = courbe_vide("Fleche")
    poly(f.data, inte + [tete[2], tete[1], tete[0]] + ext)
    g = copie(f)
    en_maille(relief(g, nuit, -0.06, 0.03, 0.01, 0.035))
    en_maille(relief(f, or_, -0.01, 0.05, 0.018, 0.0))
    return "Icone_Restore_Streak", False, [(-0.50, 0.56, 0.13, 0.9), (0.16, 0.42, 0.10, 0.8)]


# ------------------------------------------------------------------ RENDU
def eclats(img, liste):
    """petits éclats à quatre branches, comme ceux du titre VIP au lobby : (x, y, taille, force)"""
    n = img.shape[0]
    v = (np.arange(n) + 0.5) / n * 2 - 1
    x, y = np.meshgrid(v, -v)
    l = lin(img[..., :3] * 255)
    for cx, cy, t, f in liste:
        a, b = np.abs(x - cx) / t, np.abs(y - cy) / t
        branche = lambda p, q: np.clip(1 - p, 0, 1) ** 2 * np.exp(-(q / (0.012 + 0.05 * np.clip(1 - p, 0, 1) ** 2)) ** 2)
        e = np.maximum(branche(a, b), branche(b, a)) + 0.22 * np.exp(-(a * a + b * b) / 0.06)
        l += (np.clip(e, 0, 1) * f)[..., None] * (np.array((1, 0.96, 0.86)) - l).clip(0)
    img = img.copy()
    img[..., :3] = vers_srgb(l)
    return img


def rendre(nom, transparent, brillants):
    import OpenImageIO as oiio
    tmp = os.path.join(tempfile.gettempdir(), "vip_rendu_tmp_%d.png" % os.getpid())
    s = bpy.context.scene
    s.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    img = np.asarray(oiio.ImageBuf(tmp).get_pixels(oiio.FLOAT), dtype=float)
    os.remove(tmp)
    if img.shape[2] == 3:
        img = np.concatenate([img, np.ones_like(img[..., :1])], axis=2)
    # OpenImageIO rend l'alpha prémultiplié : on revient en alpha droit
    a = img[..., 3:4]
    img[..., :3] = np.where(a > 0, img[..., :3] / np.maximum(a, 1e-6), 0)
    img = eclats(img, brillants)
    n = min(512, OPT["rendu"])
    p = nettete(reduire(img, n), 0.25)
    if not transparent:
        ecrire_png(os.path.join(OPT["sortie"], nom + ".png"), p[..., :3])
        return
    ecrire_png(os.path.join(OPT["sortie"], nom + ".png"), etaler(p))
    ecrire_png(os.path.join(OPT["sortie"], nom + "_128.png"), etaler(nettete(reduire(img, 128), 0.35)))


if __name__ == "__main__":
    q = OPT["quoi"]
    if q == "badge":
        rendre(*badge(OPT["saison"]))
    elif q == "icone_vip":
        rendre(*icone_vip(OPT["saison"]))
    elif q == "icone_luck":
        rendre(*icone_luck())
    elif q == "icone_streak":
        rendre(*icone_streak())
    else:
        raise SystemExit("choix : badge, icone_vip, icone_luck, icone_streak")
