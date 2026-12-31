# -*- coding: utf-8 -*-
"""
SIX SHOTS, vitrine des couteaux : les 5 images de présentation (WINGBEAT, QUICKDRAW, BIG CATCH, LAST TRAIN, et l'affiche des quatre).

Lancer : "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup -P rendre_vitrine.py -- [images...] [options]
  images  : wingbeat quickdraw bigcatch lasttrain affiche      (rien = les cinq)
  essai   : 640 x 360, peu d'échantillons, dans le dossier de travail (rien n'est remplacé)
  retouche: ne refait que le fond peint et les couleurs, à partir des derniers rendus gardés dans le dossier de travail
  dossier=<sortie>   travail=<dossier des rendus bruts et des essais>   ech=<échantillons>   large=<largeur en px>
Rien n'est modifié dans les dossiers des couteaux : les .blend et les cartes livrés sont seulement lus.
"""
import sys, os, math, tempfile, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector, Matrix
import outils_vitrine as O
from outils_vitrine import lin, carte, carte_reflet, facettes, pas, grille, flou, bruit

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = dict(a.split("=", 1) for a in ARGS if "=" in a)
ESSAI, RETOUCHE = "essai" in ARGS, "retouche" in ARGS
W = int(OPT.get("large", 640 if ESSAI else 2560))
H = W * 9 // 16
ECH = int(OPT.get("ech", 48 if ESSAI else 320))
TRAVAIL = OPT.get("travail", os.path.join(tempfile.gettempdir(), "sixshots_vitrine"))
SORTIE = OPT.get("dossier", TRAVAIL if ESSAI else os.path.normpath(os.path.join(O.COUT, "..", "..", "..", "SixShots_fichiers_prives", "captures_couteaux")))
os.makedirs(TRAVAIL, exist_ok=True)
A = lambda *c: np.array(c, np.float32)
L = lambda r, v, b: A(*lin((r, v, b)))


def brut(nom, faire):
    """rend l'image brute « nom » (ou la relit, en mode retouche)"""
    f = os.path.join(TRAVAIL, "%s_%d.exr" % (nom, W))
    if RETOUCHE and os.path.exists(f):
        return O.lire_exr(f)
    faire()
    return O.tirer(f)


def cacher(objs, v=True):
    for o in objs:
        o.hide_render = v


def plats(pieces, nom, **k):
    return facettes(next(o for o in pieces if o.name.split(".")[0] == nom), **k)


# ================================================================== WINGBEAT : sous-bois, soleil bas derrière les feuilles
def feuille(nom, l=1.0, larg=0.42, pli=0.16, courbe=0.25):
    """une feuille : ovale pointu, pliée sur sa nervure, un peu tombante"""
    V, F = [], []
    n = 12
    for i in range(n + 1):
        t = i / n
        w = larg / 2 * (math.sin(math.pi * t ** 0.75) ** 0.9 if 0 < t < 1 else 0)
        z = -courbe * t * t
        V += [(t * l, -w, z + pli * w * 2), (t * l, 0, z), (t * l, w, z + pli * w * 2)]
    for i in range(n):
        a = 3 * i
        F += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(V, [], F)
    for p in me.polygons:
        p.use_smooth = True
    return me


def matiere_feuille(nom, c, trans=0.6, rug=0.75):
    m = bpy.data.materials.new(nom)
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, b, t, x = (n.new("ShaderNode" + k) for k in ("OutputMaterial", "BsdfPrincipled", "BsdfTranslucent", "MixShader"))
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*c, 1), rug
    t.inputs[0].default_value = (c[0] * 2.2, c[1] * 1.9, c[2] * 0.7, 1)
    x.inputs[0].default_value = trans
    for a, d in ((b.outputs[0], x.inputs[1]), (t.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])):
        l.new(a, d)
    return m


def lumiere_pure(nom, c, f):
    m = bpy.data.materials.new(nom)
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o, e = n.new("ShaderNodeOutputMaterial"), n.new("ShaderNodeEmission")
    e.inputs[0].default_value, e.inputs[1].default_value = (*c, 1), f
    l.new(e.outputs[0], o.inputs[0])
    return m


def fond_image(nom, a, dist, force=1.0):
    """une toile peinte (tableau H x L x 3, lumière linéaire), loin derrière, qui remplit tout le champ"""
    h, w = a.shape[:2]
    im = bpy.data.images.new(nom, w, h, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1))], 2).astype(np.float32).ravel())
    im.update()
    im.pack()
    c = O.S.camera
    l = dist * 36 / c.data.lens * 1.25
    me = bpy.data.meshes.new(nom)
    x, y, z = c.location
    me.from_pydata([(x - l / 2, y + dist, z - l * h / w / 2), (x + l / 2, y + dist, z - l * h / w / 2), (x + l / 2, y + dist, z + l * h / w / 2), (x - l / 2, y + dist, z + l * h / w / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UV")
    for i, v in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = v
    m = lumiere_pure(nom, (1, 1, 1), force)
    n = m.node_tree.nodes
    t = n.new("ShaderNodeTexImage")
    t.image = im
    m.node_tree.links.new(t.outputs[0], next(k for k in n if k.type == "EMISSION").inputs[0])
    me.materials.append(m)
    o = bpy.data.objects.new(nom, me)
    O.S.collection.objects.link(o)
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = o.visible_transmission = False
    return o


def foret(cam):
    """les feuilles floues du fond : une voûte claire au loin, un feuillage sombre plus près, qui encadre"""
    rng = np.random.default_rng(11)
    F = [feuille("Feuille%d" % i, 1, w, p, c) for i, (w, p, c) in enumerate(((0.42, 0.2, 0.25), (0.34, 0.35, 0.1), (0.5, 0.12, 0.4)))]
    M = [matiere_feuille("Vert%d" % i, c, t) for i, (c, t) in enumerate((((0.022, 0.10, 0.020), 0.65), ((0.06, 0.17, 0.016), 0.75), ((0.008, 0.040, 0.022), 0.40), ((0.22, 0.11, 0.010), 0.75)))]
    x0, y0, z0 = cam.location
    f = cam.data.lens / 36
    objs = []

    def une(u, v, d, t, inc, m):
        """une feuille vue à (u, v) (fractions d'image) à la distance d"""
        o = bpy.data.objects.new("F", F[rng.integers(3)])
        O.S.collection.objects.link(o)
        o.location = (x0 + u * d / f, y0 + d, z0 + v * d / f)
        o.rotation_euler = (rng.uniform(-0.9, 0.9), rng.uniform(-0.7, 0.7), inc)
        o.scale = (t, t, t)
        o.data = o.data.copy()
        o.data.materials.append(M[m])
        objs.append(o)
    for _ in range(620):                                               # la voûte, au loin : de petites feuilles traversées par le soleil
        u, v = rng.uniform(-0.62, 0.62), rng.uniform(-0.38, 0.38)
        if math.hypot(u - 0.02, v - 0.10) < rng.uniform(0.10, 0.19):
            continue
        une(u, v, rng.uniform(27, 37), rng.uniform(1.0, 2.0), rng.uniform(0, 6.3), rng.choice([0, 1, 3], p=[0.45, 0.43, 0.12]))
    for _ in range(330):                                               # un feuillage qui encadre : dense sur les bords, percé au milieu
        while True:
            u, v = rng.uniform(-0.62, 0.62), rng.uniform(-0.38, 0.38)
            r = math.hypot(u / 0.62, (v - 0.03) / 0.40)
            if rng.random() < pas(r, 0.50, 1.05):
                break
        d = rng.uniform(13, 26)
        une(u, v, d, rng.uniform(1.1, 2.3) * d / 18, rng.uniform(0, 6.3), rng.choice([0, 1, 2, 3], p=[0.42, 0.25, 0.26, 0.07]))
    return objs


def wingbeat():
    O.scene(W, H, ECH)
    O.degrade_monde((0.010, 0.022, 0.014), (0.03, 0.045, 0.028), (0.12, 0.14, 0.08))
    mat = O.matiere("wingbeat", poli=0.52, vernis=0.9, lueur=1.0, acier=0.95, onde=0.03, satur=1.08, brillant=0.15)
    P = O.couteau("wingbeat", mat, dict(Lame=81, MancheB=80), lueurs={"*": [v * 1.5 for v in lin((244, 92, 2))], "Corps_JadeA": [v * .5 for v in lin((60, 196, 140))], "Corps_JadeB": [v * .5 for v in lin((60, 196, 140))]})
    O.poser(P, yaw=27, tilt=20, roulis=-5, centre=(0, -1.0, 0.2))
    cam = O.cadrer(P, 58, 0.85, 0.88, (0, 0.0))
    La, MA, MB = plats(P, "Teinte_Lame"), plats(P, "Corps_MancheA", dit=False), plats(P, "Corps_MancheB", dit=False)
    jour, or_, vert = (1, 0.95, 0.86), (1, 0.62, 0.22), (0.55, 1.0, 0.55)
    axe = (0.25, 0, -1)                                                # la lame descend
    lame = lambda *a, **k: O.lier(carte_reflet(*a, axe=axe, diffus=False, **k), P, ["Teinte_Lame", "Corps_Talon"])
    lame("Lame0", La[0], 5, 3.0, 4.0, jour, 4.5, dec=(-0.6, 0), doux=(0.5, 0.3))
    lame("Lame1", La[1], 5, 2.4, 1.6, jour, 4.5, dec=(0.7, 0), doux=(0.5, 0.4))
    lame("Lame2", La[2], 5, 2.6, 1.6, jour, 3.5, dec=(-0.4, 0), doux=(0.5, 0.4))
    Pi = plats(P, "Corps_PivotA", dit=False)
    O.lier(carte_reflet("Ailes", MA[0], 6, 0.5, 5, jour, 3.2, dec=(0.4, 0), doux=(0.25, 0.3), rot=-30, diffus=False), P, ["Corps_MancheA"])
    O.lier(carte_reflet("AilesB", MB[0], 6, 0.5, 5, jour, 3.2, dec=(-0.2, 0), doux=(0.25, 0.3), rot=-30, diffus=False), P, ["Corps_MancheB"])
    O.lier(carte("Pivots", (1.5, -6, -1.0), (0, 0, 0), 9, 7, jour, 5.0, diffus=False), P, ["Corps_Pivot"])
    O.lier(carte("PivotsB", (3.5, -4, 1.5), (0, 0, 0), 2, 4, jour, 8, diffus=False), P, ["Corps_Pivot"])
    carte("Cle", (-1.5, -6, 2), (0, 0, 0), 4, 3, jour, 16, reflet=False)
    carte("CleReflet", (-3.0, -6, 5), (0, 0, 0), 4, 3, jour, 12)
    carte("Dessus", (0, 1.5, 6), (0, 0, 0), 9, 2.5, (1, 0.86, 0.55), 11)
    carte("ContreG", (-6, 3.5, 1.5), (-1, 0, 0), 1.6, 6, or_, 26)
    carte("ContreD", (6, 3.0, 1.0), (1, 0, 0), 1.4, 6, (0.75, 1.0, 0.45), 20)
    carte("Bas", (1, -2, -6), (0, 0, 0), 6, 3, vert, 2.0)
    a = brut("wingbeat", lambda: None)

    # le fond : une toile de lumière, un vrai feuillage devant, tout flou
    w2, h2 = 1280, 720
    X, Y = grille(w2, h2)
    r = np.hypot((X + 0.02) / 0.42, (Y - 0.10) / 0.30)
    toile = L(4, 20, 14) + L(255, 226, 160) * 1.5 * np.exp(-(r * 3.6) ** 2)[..., None] + L(255, 178, 58) * 0.42 * np.exp(-(r * 1.8) ** 2)[..., None] + (L(30, 112, 70) * 0.7) * np.exp(-(r * 0.8) ** 2)[..., None]
    toile = toile * (0.75 + 0.5 * bruit(w2, h2, 9, 3)[..., None])

    def fond():
        cacher(O.S.collection.objects)
        O.S.render.film_transparent = False
        fond_image("Toile", toile.astype(np.float32), 40)
        rng = np.random.default_rng(5)
        f = cam.data.lens / 36
        ms = [lumiere_pure("Eclat%d" % i, c, k) for i, (c, k) in enumerate((((1, 0.74, 0.28), 13), ((0.62, 1, 0.35), 5), ((1, 0.52, 0.14), 10)))]
        for i in range(17):                                            # trouées de soleil
            u, v = rng.normal(-0.02, 0.32), rng.normal(0.07, 0.15)
            d = rng.uniform(16, 34)
            bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=rng.uniform(0.03, 0.075) * d / 24, location=(cam.location.x + u * d / f, cam.location.y + d, cam.location.z + v * d / f))
            o = bpy.context.object
            o.data.materials.append(ms[rng.integers(3)])
            o.visible_diffuse = o.visible_glossy = False
        foret(cam)
        s = bpy.data.lights.new("Soleil", "SUN")
        s.energy, s.angle, s.color = 5.0, 0.05, (1, 0.84, 0.50)
        so = bpy.data.objects.new("Soleil", s)
        O.S.collection.objects.link(so)
        so.rotation_euler = (math.radians(-62), math.radians(12), 0)    # il vient de derrière, un peu haut
        cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, 6.0, 0.24
        cam.data.dof.aperture_blades = 0
        O.S.cycles.samples = max(ECH, 128)
    b = brut("wingbeat_fond", fond)[..., :3]
    b = flou(b, W * 0.0016)
    y = b.mean(2, keepdims=True)
    b = b * (0.55 + 0.45 * pas(y, 0.0, 0.32)) + L(4, 28, 24) * 0.5     # ombres vert-bleu, clairs dorés
    X, Y = grille(W, H)
    # rayons de soleil qui descendent du haut à gauche
    ang = np.arctan2(X + 0.30, -(Y - 0.52))
    n = np.interp(ang.ravel(), np.linspace(-1.6, 1.6, 400), flou(np.random.default_rng(2).random((1, 400)).astype(np.float32), 3.0, 0.01)[0]).reshape(H, W)
    ray = flou((pas(n, 0.46, 0.75) * np.exp(-((ang - 0.45) / 0.50) ** 2) * np.exp(-np.hypot(X + 0.30, Y - 0.40) * 1.5)).astype(np.float32), W * 0.006)
    b = b + ray[..., None] * L(255, 206, 100) * 0.42
    # et d'autres, plus doux, qui rayonnent de la clairière
    ang = np.arctan2(Y - 0.115, X - 0.012)
    s = flou(np.random.default_rng(14).random((1, 900)).astype(np.float32), 5.0, 0.01)[0]
    s[-60:] = s[-60:] + (s[0] - s[-1]) * np.linspace(0, 1, 60)
    n = np.interp(ang.ravel(), np.linspace(-math.pi, math.pi, 900), s).reshape(H, W)
    d = np.hypot(X - 0.012, Y - 0.115)
    ray = flou((pas(n, 0.44, 0.66) * pas(d, 0.02, 0.12) * np.exp(-d / 0.17)).astype(np.float32), W * 0.003)
    b = b + ray[..., None] * L(255, 222, 130) * 0.40
    b *= (1 - 0.72 * pas(np.hypot(X / 0.56, Y / 0.36), 0.55, 1.35))[..., None]
    im = O.melange(b, a)
    # poussière dorée
    rng = np.random.default_rng(8)
    pts = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.28, 0.28), rng.uniform(0.0008, 0.0026), (1, 0.75, 0.3), rng.uniform(0.15, 0.9)) for _ in range(90)]
    im = im + O.disques(W, H, pts, 0.8, 0) * 0.8 * (1 - a[..., 3:])
    im = O.halo(im, 0.9, 0.16)
    return O.ton(im, 1.0, 0.6, 0.22, 1.06)


# ================================================================== QUICKDRAW : désert au couchant, grand soleil derrière les buttes
def silhouette(w, h, base, buttes, rug, graine):
    """profil de buttes : base = hauteur du sol ; buttes = (centre, demi-largeur, hauteur, pente du talus). 1 = roche, 0 = ciel"""
    X, Y = grille(w, h)
    x = X[0]
    rng = np.random.default_rng(graine)
    n = np.interp(x, np.linspace(-0.5, 0.5, 60), rng.random(60)) * 0.6 + np.interp(x, np.linspace(-0.5, 0.5, 240), rng.random(240)) * 0.4
    haut = np.full(w, base) + (n - 0.5) * rug
    for c, l, t, p in buttes:
        d = np.abs(x - c + (n - 0.5) * 0.006)
        mur = np.where(d < l, t, np.maximum(t * 0.52 - (d - l) * p, 0))
        haut = np.maximum(haut, base + mur + (n - 0.5) * rug * (d < l))
    return np.clip((haut[None] - Y) * w * 0.5 + 0.5, 0, 1)


def desert(w, h, soleil=(0.055, 0.005, 0.172), hor=-0.150, loin=((-0.40, 0.050, 0.095, 1.1), (-0.30, 0.012, 0.085, 1.0), (0.31, 0.070, 0.080, 1.0), (0.43, 0.018, 0.10, 1.2)),
           pres=((-0.47, 0.070, 0.165, 1.3), (0.485, 0.075, 0.150, 1.2), (0.36, 0.014, 0.12, 1.6)), cactus=((-0.215, 0.080), (0.245, 0.062), (-0.145, 0.040))):
    X, Y = grille(w, h)
    t = np.clip((Y - hor) / 0.45, 0, 1)
    ciel = np.zeros((h, w, 3), np.float32)
    arrets = [(0.0, L(255, 176, 72) * 1.05), (0.14, L(250, 122, 48) * 0.95), (0.34, L(206, 58, 44) * 0.8), (0.62, L(112, 26, 52) * 0.75), (1.0, L(38, 12, 40) * 0.8)]
    for k in range(3):
        ciel[..., k] = np.interp(t, [a for a, _ in arrets], [c[k] for _, c in arrets])
    sx, sy, sr = soleil
    d = np.hypot(X - sx, Y - sy)
    ciel += L(255, 140, 50) * 0.55 * np.exp(-np.maximum(d - sr, 0) / 0.10)[..., None]
    n = bruit(w, h, 3.0, 4, 5, 0.5, (2.6, 0.42))
    ciel += (L(255, 150, 80) * 0.5) * (pas(n, 0.54, 0.75) * np.exp(-((Y - 0.10) / 0.13) ** 2))[..., None]
    disque = 1 - pas(d, sr - 0.0015, sr + 0.0015)
    so = L(255, 226, 150) * 1.25 + (L(255, 128, 46) * 1.0 - L(255, 226, 150) * 1.25) * pas(-(Y - sy) / sr, -0.5, 1.0)[..., None]
    im = ciel * (1 - disque[..., None]) + so * disque[..., None]
    couches = [(hor + 0.004, loin, 0.006, L(196, 66, 50) * 0.8, 1),
               (hor - 0.012, pres, 0.008, L(118, 30, 44) * 0.7, 2),
               (hor - 0.045, [], 0.020, L(56, 14, 30) * 0.7, 3)]
    for base, but, rug, c, g in couches:
        m = silhouette(w, h, base, but, rug, g)[..., None]
        vers = np.exp(-((X - sx) / 0.30) ** 2)[..., None] * L(255, 120, 50) * 0.22        # brume éclairée du côté du soleil
        bas = pas(base + 0.09 - Y, 0, 0.10)[..., None]
        im = im * (1 - m) + (c + vers * bas) * m
        if g == 2:                                                     # quelques grands cactus à contre-jour
            for cx, t in cactus:
                m = np.zeros((h, w), np.float32)
                y0 = hor - 0.045
                for x0, xa, ya, yb, e in ((0, 0, 0, 1, 0.075), (-1, -0.26, 0.42, 0.78, 0.055), (1, 0.24, 0.30, 0.66, 0.055)):
                    d = np.hypot(X - cx - xa * t, Y - np.clip(Y, y0 + ya * t, y0 + yb * t))
                    m = np.maximum(m, np.clip((e * t - d) * w * 0.5 + 0.5, 0, 1))
                    if x0:
                        d = np.hypot(X - np.clip(X, cx + min(0, xa * t), cx + max(0, xa * t)), Y - y0 - ya * t)
                        m = np.maximum(m, np.clip((e * t - d) * w * 0.5 + 0.5, 0, 1))
                im = im * (1 - m[..., None]) + (L(70, 16, 32) * 0.7 + vers * bas * 0.6) * m[..., None]
    im = flou(im, w * 0.0026)
    brume = np.exp(-((Y - hor + 0.02) / 0.040) ** 2) * (0.35 + 0.9 * bruit(w, h, 4, 9, 5, 0.55, (2.5, 0.6)))
    im += brume[..., None] * L(255, 130, 60) * 0.30
    sol = pas(hor - 0.02 - Y, 0, 0.10)[..., None]
    return im * (1 - 0.65 * sol)


def quickdraw():
    O.scene(W, H, ECH)
    O.degrade_monde((0.05, 0.012, 0.012), (0.12, 0.035, 0.03), (0.05, 0.022, 0.06))
    mat = O.matiere("quickdraw", poli=0.50, vernis=0.6, acier=0.95, onde=0.02, satur=1.12)
    P = O.couteau("quickdraw", mat)
    O.poser(P, yaw=180 + 27, tilt=13, roulis=23, centre=(0, -0.8, 0))
    cam = O.cadrer(P, 58, 0.84, 0.86)
    La, Ma = plats(P, "Teinte_Lame"), plats(P, "Corps_Manche")
    blanc, or_, viol = (1, 0.96, 0.9), (1, 0.55, 0.2), (0.62, 0.55, 1.0)
    axe = (1, 0, 0.45)
    pour = lambda noms, *a, **k: O.lier(carte_reflet(*a, axe=axe, diffus=False, **k), P, noms)
    pour(["Teinte_Lame"], "Lame0", La[0], 5, 3.2, 3.0, blanc, 3.6, dec=(-0.9, 0), doux=(0.45, 0.3), rot=18)
    pour(["Teinte_Lame"], "Lame1", La[1], 5, 4.0, 1.6, blanc, 4.2, dec=(0.4, 0), doux=(0.5, 0.4))
    pour(["Teinte_Lame"], "Lame2", La[2], 5, 3.0, 1.6, or_, 4, dec=(0.4, 0), doux=(0.35, 0.4))
    pour(["Corps_Manche", "Corps_Vis"], "Manche0", Ma[0], 6, 8.5, 3.8, blanc, 3.3, dec=(0, 0.4), doux=(0.3, 0.5), rot=8, pente=(0.8, 1.0))
    Po = plats(P, "Corps_Poussoir", dit=False)
    pour(["Corps_Poussoir"], "Poussoir", Po[0], 5, 1.6, 3.0, blanc, 1.5, dec=(-0.9, 0), doux=(0.6, 0.4), rot=20)
    carte_reflet("Dessus", Ma[1], 6, 6, 1.3, (1, 0.72, 0.5), 7, dec=(0, 0.3), axe=axe, doux=(0.25, 0.5), diffus=False)
    carte_reflet("Chanfrein", Ma[2], 6, 6, 1.4, blanc, 9, axe=axe, doux=(0.2, 0.4), diffus=False)
    carte_reflet("ChanfreinBas", Ma[3], 6, 6, 1.4, or_, 6, axe=axe, doux=(0.2, 0.4), diffus=False)
    carte("Cle", (-1.5, -6, 2), (0, 0, 0), 4, 3, blanc, 12, reflet=False)
    carte("ContreG", (-6, 3.5, 1.5), (-1, 0, 0), 1.6, 6, or_, 22)
    carte("ContreD", (6, 3.0, 2.0), (1, 0, 0), 1.6, 6, (1, 0.45, 0.25), 22)
    a = brut("quickdraw", lambda: None)
    b = desert(W, H)
    X, Y = grille(W, H)
    b *= (1 - 0.6 * pas(np.hypot(X / 0.56, Y / 0.36), 0.6, 1.4))[..., None]
    im = O.melange(b, a)
    rng = np.random.default_rng(3)
    pts = [(rng.uniform(-0.5, 0.5), -0.28 + rng.random() ** 1.6 * 0.5, rng.uniform(0.0008, 0.0024), (1, 0.6, 0.25), rng.uniform(0.15, 0.8)) for _ in range(110)]
    im = im + O.disques(W, H, pts, 0.8, 0) * 0.7 * (1 - a[..., 3:])
    im = O.halo(im, 0.95, 0.14)
    return O.ton(im, 1.0, 0.6, 0.22, 1.04)


# ================================================================== BIG CATCH : sous l'eau d'un lac, le jour tombe d'en haut
def lac(w, h):
    X, Y = grille(w, h)
    t = np.clip((Y + 0.28) / 0.56, 0, 1)
    im = np.zeros((h, w, 3), np.float32)
    arrets = [(0.0, L(2, 22, 34)), (0.35, L(3, 62, 78)), (0.7, L(12, 132, 140)), (1.0, L(96, 214, 196))]
    for k in range(3):
        im[..., k] = np.interp(t, [a for a, _ in arrets], [c[k] for _, c in arrets])
    # la surface, vue d'en dessous : un filet de lumière qui fuit vers le haut, en perspective
    p = 1 / np.maximum(Y + 0.02, 0.02)
    u, v = (X + 0.08) * p * 2.6, p * 2.1
    qx, qy = O.bruit_uv(u * 0.8, v * 0.8, 31, 3) - 0.5, O.bruit_uv(u * 0.8, v * 0.8, 32, 3) - 0.5
    f = sum(g * (1 - np.abs(2 * O.bruit_uv(u * e + qx * 2.6, v * e + qy * 2.6, s, 2) - 1)) ** 7 for g, e, s in ((1.0, 1.0, 41), (0.6, 1.9, 42)))
    im += (L(190, 255, 236) * 1.1) * (np.minimum(f, 1.6) * pas(Y, 0.06, 0.27) ** 1.3)[..., None]
    im += (L(200, 255, 230) * 0.75) * np.exp(-(np.hypot((X + 0.10) / 0.30, (Y - 0.33) / 0.13)) ** 2)[..., None]
    # rayons
    ox, oy = -0.10, 0.62
    ang = np.arctan2(X - ox, -(Y - oy))
    rng = np.random.default_rng(12)
    k = flou(rng.random((1, 700)).astype(np.float32), 4.0, 0.01)[0] * 0.65 + flou(rng.random((1, 700)).astype(np.float32), 14.0, 0.01)[0] * 0.35 * 3
    k = (k - k.min()) / np.ptp(k)
    r = np.interp(ang.ravel(), np.linspace(-1.4, 1.4, 700), k).reshape(h, w)
    r = pas(r, 0.42, 0.95) * pas(Y, -0.30, 0.25)
    im += (L(150, 250, 226) * 0.50) * r[..., None]
    im = flou(im, w * 0.0022)
    # herbes d'eau et pierres au fond, en ombres floues
    rng = np.random.default_rng(23)
    for net, c, nb, t0 in ((0.0045, L(4, 58, 66) * 0.8, 26, 0.20), (0.0028, L(2, 26, 34) * 0.7, 20, 0.15)):
        m = np.zeros((h, w), np.float32)
        for _ in range(nb):
            x0 = rng.choice([-1, 1]) * (0.52 - abs(rng.normal(0, 0.12)))
            t = t0 * rng.uniform(0.5, 1.25) * (0.4 + 1.2 * abs(x0))
            e, a, ph, q = rng.uniform(0.0035, 0.0085), rng.uniform(0.008, 0.022), rng.uniform(0, 6.3), rng.uniform(16, 30)
            s = np.clip((Y + 0.29) / t, 0, 1)
            xx = x0 + a * s * np.sin(Y * q + ph) + 0.03 * s * s * np.sign(-x0)
            m = np.maximum(m, np.clip((e * (1 - s) ** 0.6 - np.abs(X - xx)) * w * 0.4 + 0.5, 0, 1) * (Y + 0.29 < t))
        n = O.bruit_uv(X * 7 + 3, X * 0, int(nb), 4)
        m = np.maximum(m, np.clip((-0.262 + (n - 0.5) * 0.09 + 0.05 * (np.abs(X) * 2) ** 2 - Y) * w * 0.4 + 0.5, 0, 1))
        m = flou(m, w * net)[..., None]
        im = im * (1 - m) + (c + im * 0.12) * m
    return im


def bulles(w, h, liste):
    """bulles d'air : un fin liseré plus clair en haut, un point brillant, le milieu presque transparent. Rend (lumière ajoutée, ombre)"""
    add, om = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
    for x, y, r, net, f in liste:
        cx, cy, R = (x + 0.5) * w, 0.5 * h - y * w, r * w
        m = R * 1.3 + 3
        x0, x1, y0, y1 = int(max(cx - m, 0)), int(min(cx + m, w)), int(max(cy - m, 0)), int(min(cy + m, h))
        if x0 >= x1 or y0 >= y1:
            continue
        V, U = np.mgrid[y0:y1, x0:x1]
        U, V = (U + 0.5 - cx) / R, (V + 0.5 - cy) / R
        d = np.hypot(U, V)
        dedans = 1 - pas(d, 1 - net, 1 + net * 0.3)
        bord = np.clip(d, 0, 1) ** 7 * dedans
        haut = np.clip(-V * 0.8 + 0.35, 0.10, 1.2)
        bas = np.exp(-(np.hypot(U * 0.8, V - 0.62) / 0.30) ** 2) * dedans * 0.35
        point = np.exp(-(np.hypot(U + 0.36, V + 0.42) / (0.10 + net * 0.3)) ** 2) * 1.8
        g = (bord * haut + bas + point * dedans + 0.05 * dedans) * f
        add[y0:y1, x0:x1] += g[..., None] * L(196, 255, 240)
        om[y0:y1, x0:x1] = np.maximum(om[y0:y1, x0:x1], dedans * 0.18)
    return add, om


def bigcatch():
    O.scene(W, H, ECH)
    O.degrade_monde((0.004, 0.025, 0.035), (0.015, 0.10, 0.12), (0.18, 0.50, 0.48))
    mat = O.matiere("bigcatch", poli=0.50, vernis=1.0, acier=1.08, onde=0.03, satur=1.16, brillant=0.3)
    P = O.couteau("bigcatch", mat)
    O.poser(P, yaw=17, tilt=9, roulis=-24, centre=(0, -1.1, -0.2))
    cam = O.cadrer(P, 62, 0.80, 0.86)
    La, Po = plats(P, "Teinte_Lame"), plats(P, "Corps_Poisson")
    blanc, cyan, chaud = (1, 0.98, 0.92), (0.45, 0.95, 1.0), (1, 0.62, 0.30)
    carte_reflet("Lame0", La[0], 5, 3.4, 2.4, blanc, 3.2, dec=(-0.5, 0), doux=(0.5, 0.4), rot=20, diffus=False)
    carte_reflet("Lame1", La[1], 5, 2.6, 1.8, blanc, 2.6, dec=(0.7, 0), doux=(0.6, 0.4), rot=-15, diffus=False)
    carte_reflet("Lame2", La[2], 5, 2.6, 1.6, cyan, 4.0, doux=(0.45, 0.4), diffus=False)
    carte("Cle", (-2.0, -6, 3.5), (0, 0, 0), 4, 3, blanc, 27, reflet=False)
    carte("CleReflet", (-2.5, -5, 5.5), (0, 0, 0), 3.0, 1.4, blanc, 16, diffus=False)
    carte("AnneauReflet", (3.5, -5, 3.5), (1, 0, 0.5), 1.4, 4, blanc, 26, diffus=False)
    carte("AnneauFace", (0.2, -7, 1.5), (1, 0, 0.5), 2.6, 1.2, blanc, 6, diffus=False)
    O.lier(carte("Anneau", (1.5, -7, -1.0), (0, 0, 0), 10, 8, blanc, 2.4, diffus=False), P, ["Corps_Anneau", "Corps_Virole", "Corps_Bavette"])
    carte("Dessus", (0, 1.0, 6), (0, 0, 0), 9, 2.5, (0.7, 1.0, 0.95), 18)
    carte("ContreG", (-6, 3.5, 1.5), (-1, 0, 0), 1.6, 6, cyan, 28)
    carte("ContreD", (6, 3.0, 0.0), (1, 0, 0), 1.6, 6, chaud, 30)
    carte("DessousArriere", (-1.0, 3.0, -5), (0, 0, 0), 8, 2.0, cyan, 26)
    a = brut("bigcatch", lambda: None)
    b = lac(W, H)
    X, Y = grille(W, H)
    b *= (1 - 0.6 * pas(np.hypot(X / 0.56, (Y - 0.05) / 0.36), 0.6, 1.4))[..., None]
    rng = np.random.default_rng(6)
    loin = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.28, 0.28), rng.uniform(0.003, 0.010), 0.35, rng.uniform(0.15, 0.45)) for _ in range(60)]
    add, om = bulles(W, H, loin)
    b = b * (1 - om[..., None]) + add
    pres = []
    for cx, cy, n in ((-0.40, 0.00, 15), (0.38, -0.14, 13), (0.02, 0.05, 6)):
        for _ in range(n):
            q = rng.random()
            pres.append((cx + rng.normal(0, 0.035) + 0.02 * q, cy + q * 0.24 - 0.06, 0.0025 + 0.013 * rng.random() ** 2.5, 0.10, rng.uniform(0.7, 1.2)))
    add, om = bulles(W, H, pres)
    im = O.melange(b * (1 - om[..., None]) + add, a)                   # les bulles passent toutes derrière : la lame reste lisible
    im = O.halo(im, 0.95, 0.14)
    return O.ton(im, 1.0, 0.6, 0.22, 1.04)


# ================================================================== LAST TRAIN : la nuit, sur ses rails, vapeur éclairée par le foyer
def pbr(nom, c, met, rug, bosse=0.0, ech=8.0):
    m = bpy.data.materials.new(nom)
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value, b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = (*c, 1), met, rug
    if bosse:
        t, u, tc = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"), n.new("ShaderNodeTexCoord")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value = ech, 6
        u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = 0.8, bosse
        for a, d in ((tc.outputs["Object"], t.inputs["Vector"]), (t.outputs[0], u.inputs["Height"]), (u.outputs[0], b.inputs["Normal"])):
            l.new(a, d)
    return m


def boite(nom, x0, x1, y0, y1, z0, z1, mat, bis=0.0):
    me = bpy.data.meshes.new(nom)
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    O.S.collection.objects.link(o)
    if bis:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bis, 2
    return o


def voie(M, zr, xr):
    """rails, traverses et ballast, dans le repère du modèle (z+ = le bas), puis posés comme le couteau. zr = dessus du rail, xr = demi-écartement"""
    rng = np.random.default_rng(4)
    acier, cote, bois = pbr("RailDessus", (0.62, 0.66, 0.72), 1, 0.16, 0.0008, 30), pbr("RailCote", (0.10, 0.075, 0.065), 0.7, 0.45, 0.003, 30), pbr("Traverse", (0.030, 0.022, 0.020), 0, 0.5, 0.012, 14)
    R = []
    for s in (-1, 1):
        R.append(boite("Rail", s * xr - 0.033, s * xr + 0.033, -14, 22, zr, zr + 0.045, acier, 0.010))
        R.append(boite("Ame", s * xr - 0.012, s * xr + 0.012, -14, 22, zr + 0.04, zr + 0.11, cote))
        R.append(boite("Patin", s * xr - 0.055, s * xr + 0.055, -14, 22, zr + 0.105, zr + 0.125, cote, 0.004))
    for i in range(-40, 64):
        y = i * 0.34 + rng.normal(0, 0.008)
        R.append(boite("Traverse", -0.52, 0.52, y - 0.075, y + 0.075, zr + 0.122, zr + 0.20, bois, 0.010))
        R[-1].rotation_euler = (0, 0, rng.normal(0, 0.012))
    pierres = []
    mats = [pbr("Pierre%d" % i, c, 0, r, 0.01, 9) for i, (c, r) in enumerate((((0.020, 0.023, 0.030), 0.34), ((0.034, 0.035, 0.042), 0.42), ((0.012, 0.014, 0.020), 0.28)))]
    for i in range(9):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
        o = bpy.context.object
        for v in o.data.vertices:
            q = v.co.copy()
            v.co *= 1 + 0.35 * math.sin(q.x * (2.1 + i * 0.3) + i) * math.cos(q.y * 2.7 - i) + 0.12 * math.sin(q.z * 6 + i * 2)
        o.data.materials.append(mats[i % 3])
        pierres.append(o.data)
        bpy.data.objects.remove(o)
    R.append(boite("Sol", -60, 60, -60, 90, zr + 0.215, zr + 0.4, mats[2]))
    n = 0
    while n < 13000:
        x, y = rng.uniform(1.0, 9.0) if rng.random() < 0.55 else rng.uniform(-1.6, 1.4), rng.uniform(-3.5, 10.0)
        o = bpy.data.objects.new("P", pierres[rng.integers(9)])
        O.S.collection.objects.link(o)
        t = rng.uniform(0.026, 0.052) * (1 + 0.16 * max(x - 1, 0))
        o.scale = (t * rng.uniform(0.8, 1.3), t * rng.uniform(0.8, 1.3), t * rng.uniform(0.6, 0.9))
        o.rotation_euler = rng.uniform(0, 6.3, 3)
        o.location = (x, y, zr + 0.195 - rng.uniform(0, 0.03) + 0.03 * min(max(abs(x) - 0.6, 0), 1.5))
        R.append(o)
        n += 1
    bpy.context.view_layer.update()
    for o in R:
        o.matrix_world = M @ o.matrix_basis
    return R


def nuit(w, h, hor):
    """ciel de nuit : bleu profond, lueur à l'horizon, montagnes, étoiles"""
    X, Y = grille(w, h)
    t = np.clip((Y - hor) / 0.35, 0, 1)
    im = np.zeros((h, w, 3), np.float32)
    arrets = [(0.0, L(66, 108, 168) * 0.75), (0.25, L(36, 66, 128) * 0.7), (0.6, L(16, 32, 78) * 0.7), (1.0, L(8, 14, 44) * 0.7)]
    for k in range(3):
        im[..., k] = np.interp(t, [a for a, _ in arrets], [c[k] for _, c in arrets])
    rng = np.random.default_rng(1)
    et = [(rng.uniform(-0.5, 0.5), rng.uniform(hor + 0.06, 0.29), rng.uniform(0.0004, 0.0008) * (1 + (rng.random() < 0.08)), (0.8, 0.9, 1), rng.uniform(0.15, 1.0) ** 2 * 1.3) for _ in range(210)]
    etoiles, ciel = O.disques(w, h, et, 0.9, 0), np.ones((h, w, 1), np.float32)
    for base, amp, c, g, e in ((hor + 0.035, 0.085, L(30, 54, 104) * 0.75, 3, 5), (hor + 0.010, 0.060, L(15, 28, 62) * 0.7, 8, 8)):
        n = bruit(w, h, e, g, 5, 0.5)[h // 2]
        prof = base + (n - 0.5) * 2 * amp
        m = np.clip((prof[None] - Y) * w * 0.4 + 0.5, 0, 1)[..., None]
        im = im * (1 - m) + (c + L(60, 100, 160) * 0.18 * np.exp(-((Y - hor) / 0.03) ** 2)[..., None]) * m
        ciel = ciel * (1 - m)
    return flou(im, w * 0.0022) + etoiles * flou(ciel, w * 0.002)


def vapeur(w, h, axe, larg, graine=0, ech=7.0, dens=1.0):
    """un panache : axe = points (x, y) du départ vers la fin, larg = demi-largeurs. Rend (opacité 0..1, relief éclairé d'en haut à gauche)"""
    X, Y = grille(w, h)
    dx, dy = bruit(w, h, ech, graine + 1, 5, 0.6) - 0.5, bruit(w, h, ech, graine + 2, 5, 0.6) - 0.5
    # l'axe est repris en une suite serrée de boules ; leur mélange doux évite toute couture entre deux morceaux
    s0, s1 = np.linspace(0, 1, len(axe)), np.linspace(0, 1, 34)
    pts = np.stack([np.interp(s1, s0, [p[k] for p in axe]) for k in (0, 1)], 1)
    for _ in range(6):
        pts[1:-1] = (pts[:-2] + 2 * pts[1:-1] + pts[2:]) / 4
    la = np.interp(s1, s0, larg)
    som, pt, pr = 0, 0, 0
    for (x, y), r, t in zip(pts, la, s1):
        p = np.exp(-4.0 * np.minimum(np.hypot(X - x, Y - y) / r, 12))
        som, pt, pr = som + p, pt + p * t, pr + p * r
    som = np.maximum(som, 1e-24)
    tt, r = (pt / som).astype(np.float32), pr / som
    best = np.full((h, w), 9.0, np.float32)
    U, V = X + dx * r * 3.0, Y + dy * r * 3.0
    som = 0
    for (x, y), q in zip(pts, la):
        som = som + np.exp(-9.0 * np.minimum(np.hypot(U - x, V - y) / q, 8))
    best = (-np.log(np.maximum(som, 1e-30)) / 9.0 + 0.12).astype(np.float32)
    k = O.bruit_uv(X * ech * 1.6 + dx * 1.6, Y * ech * 1.6 + dy * 1.6, graine + 5, 5, 0.55)
    v = pas(1.05 - best + (k - 0.5) * 1.5, 0.0, 0.9)
    v = v * (0.55 + 0.7 * k) * (1 - pas(tt, 0.35, 1.0)) * dens
    relief = 0
    for s in (0.004, 0.012, 0.026):                                    # ce que la vapeur cache de la lumière, à trois échelles
        g = flou(v.astype(np.float32), s * w * 0.6)
        q = max(int(s * w), 1)
        p = np.pad(g, ((q, 0), (q // 2, 0)), mode="edge")[:h, :w]
        relief = relief + (g - p)
    return np.clip(v, 0, 1), np.clip(0.5 + 1.6 * relief, 0, 1.6)


def lasttrain():
    O.scene(W, H, ECH)
    O.degrade_monde((0.012, 0.012, 0.02), (0.025, 0.045, 0.09), (0.05, 0.085, 0.17))
    mat = O.matiere("lasttrain", poli=0.50, vernis=0.55, acier=0.92, onde=0.02, satur=1.10, brillant=0.4, lueur=1.0)
    braise = O.feu(7.0)
    P = O.couteau("lasttrain", mat, dict(RoueA=-14, RoueB=-14, Bielle=14), braise, {"Corps_Chassis": [v * 1.3 for v in lin((235, 96, 24))]})
    M = O.poser(P, yaw=30, tilt=6, roulis=0, centre=(0, -0.7, 0))
    cam = O.cadrer(P, 50, 0.84, 0.80, (0, 0.02))
    La, Ch = plats(P, "Teinte_Lame"), plats(P, "Corps_Chassis")
    lune, ambre, blanc = (0.62, 0.80, 1.0), (1, 0.50, 0.14), (1, 0.97, 0.92)
    carte_reflet("Lame0", La[0], 5, 3.6, 3.0, (0.80, 0.90, 1.0), 2.4, dec=(-0.7, 0), doux=(0.5, 0.4), rot=20, diffus=False)
    O.lier(carte_reflet("Fil", La[1], 4, 4.4, 2.4, (0.85, 0.93, 1.0), 2.3, dec=(0.5, 0), doux=(0.5, 0.3), pente=(0.5, 1.1), diffus=False), P, ["Teinte_Lame"])
    carte_reflet("Rail", La[2], 5, 4.0, 1.4, lune, 6, doux=(0.35, 0.4), diffus=False)
    carte("Cle", (-1.0, -6, 2.5), (0.3, 0, 0), 4, 3, blanc, 15, reflet=False)
    carte("CleReflet", (-3.5, -5, 4.5), (0, 0, 0), 3.0, 1.6, blanc, 11, diffus=False)
    carte("Dessus", (-1, 1.0, 6), (0, 0, 0), 9, 2.2, lune, 13)
    carte("ContreG", (-6, 4, 2.0), (-1, 0, 0), 1.6, 6, lune, 26)
    carte("ContreD", (6, 3.0, 1.2), (1, 0, 0), 1.6, 5, ambre, 34)
    carte("SousFoyer", (0.3, -1.6, -1.2), (0.1, 0, -0.1), 1.6, 0.8, ambre, 5)
    roue = [o for o in P if o.name.startswith("Corps_Roue")]
    vr = np.empty(len(roue[0].data.vertices) * 3, np.float32)
    roue[0].data.vertices.foreach_get("co", vr)
    vr = vr.reshape(-1, 3)
    zr = float(vr[:, 2].max())
    bas = vr[vr[:, 2] > zr - 0.01]
    print("  roue : bas du modèle z = %.3f, |x| = %.3f à %.3f" % (zr, np.abs(bas[:, 0]).min(), np.abs(bas[:, 0]).max()))
    V = voie(M, zr, float(np.abs(bas[:, 0]).mean()))
    for o in V:                                                        # la voie éclaire le couteau, mais ne cache pas les cartes à l'acier
        o.visible_camera = o.visible_glossy = False
    a = brut("lasttrain", lambda: None)

    def fond():
        for o in V:
            o.visible_camera = o.visible_glossy = True
        for o in P:
            o.visible_camera = False
        for nom, p, f, r in (("LFoyer", (0.3, -0.75, 0.38), 9, 0.10), ("LFoyer2", (0, -0.2, 0.5), 5, 0.2)):
            d = bpy.data.lights.new(nom, "POINT")
            d.energy, d.color, d.shadow_soft_size = f, (1, 0.42, 0.10), r
            o = bpy.data.objects.new(nom, d)
            O.S.collection.objects.link(o)
            o.location = M @ Vector(p)
        c = cam.data.dof
        c.use_dof, c.aperture_fstop = True, 0.45
        c.focus_distance = -(cam.matrix_world.inverted() @ (M @ Vector((-0.2, -0.8, zr)))).z
    g = brut("lasttrain_voie", fond)
    hor = math.tan(math.radians(6)) * cam.data.lens / 36
    b = nuit(W, H, hor)
    # lampes de gare au loin
    rl = np.random.default_rng(5)
    lampes = O.disques(W, H, [(x, hor + dy, r, (1, 0.46, 0.10), f) for x, dy, r, f in ((0.315, 0.004, 0.0035, 2.0), (0.352, 0.010, 0.0050, 3.0), (0.366, 0.003, 0.0030, 1.6), (0.418, 0.007, 0.0042, 2.4), (0.463, 0.012, 0.0055, 3.0))] + [(-0.405, hor + 0.006, 0.0036, (1, 0.07, 0.03), 2.6)], 0.5)
    b += lampes + 2.2 * flou(lampes, W * 0.008) + 5 * flou(lampes, W * 0.03)
    X, Y = grille(W, H)
    b = O.melange(b, g)
    brume = np.exp(-((Y - hor + 0.02) / 0.045) ** 2) * (0.4 + 0.8 * bruit(W, H, 4, 9, 5, 0.55, (2.5, 0.6)))
    c = pas(X, 0.05, 0.5)[..., None]
    b = b * (1 - 0.55 * brume[..., None]) + brume[..., None] * (0.42 * L(66, 104, 164) * (1 - c) + 0.30 * L(255, 124, 36) * c)
    return finir_train(b, a, M, cam, hor)


def finir_train(b, a, M, cam, hor):
    """vapeur, escarbilles, lueur du foyer et couleurs, à partir des images brutes"""
    X, Y = grille(W, H)
    f = cam.data.lens / 36
    d = (M @ Vector((0, -0.62, -0.47))) - cam.location
    px, py = d.x * f / d.y, d.z * f / d.y
    d2 = (M @ Vector((-0.1, -0.63, -0.03))) - cam.location
    fx, fy = d2.x * f / d2.y, d2.z * f / d2.y
    v, re = vapeur(W, H, [(px, py - 0.004), (px + 0.018, py + 0.040), (px + 0.09, py + 0.085), (px + 0.24, py + 0.095), (px + 0.55, py + 0.10)], [0.015, 0.036, 0.062, 0.085, 0.13], 40, 7, 1.25)
    chaud = np.exp(-(np.hypot((X - px - 0.03) * 0.8, Y - py + 0.01) / 0.085) ** 2)[..., None]
    re = re[..., None]
    cv = (L(168, 192, 232) * re * 0.95 + L(40, 58, 104) * 0.5) * (1 - chaud) + L(255, 150, 62) * (0.45 + 0.9 * (1.1 - re)) * 1.15 * chaud
    b = b * (1 - v[..., None] * 0.95) + cv * v[..., None] * 0.95
    # le foyer éclaire l'air autour de lui
    g = np.exp(-(np.hypot(X - fx, Y - fy) / 0.16) ** 2)[..., None]
    b = b * (1 - 0.45 * g) + L(255, 118, 26) * 0.17 * g
    b *= (1 - 0.62 * pas(np.hypot(X / 0.56, (Y - 0.02) / 0.36), 0.6, 1.4))[..., None]
    im = O.melange(b, a)
    im = im + L(255, 104, 24) * (0.22 * np.exp(-(np.hypot(X - fx, Y - fy) / 0.045) ** 2) + 0.05 * np.exp(-(np.hypot(X - fx, Y - fy) / 0.11) ** 2))[..., None]
    rng = np.random.default_rng(9)
    pts, libre = [], (1 - a[..., 3:])
    for _ in range(85):                                                # escarbilles
        t = rng.random() ** 0.8
        pts.append((px + 0.01 + t * 0.46 + rng.normal(0, 0.02), py + 0.02 + 0.12 * t ** 0.7 + rng.normal(0, 0.012 + 0.05 * t), rng.uniform(0.0007, 0.0022) * (1.1 - 0.5 * t), (1, 0.42, 0.08), rng.uniform(0.8, 3.0) * (1.1 - 0.7 * t)))
    im = im + O.disques(W, H, pts, 0.7, 0) * libre
    im = O.halo(im, 0.95, 0.20)
    return O.ton(im, 1.0, 0.6, 0.22, 1.05)


# ================================================================== L'AFFICHE : les quatre, chacun devant son monde, en bandes inclinées
PENCHE = math.tan(math.radians(17))                                    # les bandes et les couteaux penchent vers la gauche


def eclairage_auto(P, blanc, ga, dr, axe, forces=(2.6, 3.4, 2.6), manche=()):
    """le même studio pour les quatre : une carte par grand plat de lame (vue d'elle seule), une clé, deux contre-jours teintés"""
    La = plats(P, "Teinte_Lame", dit=False)
    for i, (f, d) in enumerate(zip(forces, (-0.6, 0.6, -0.3))):
        if i < len(La):
            O.lier(carte_reflet("Lame%d" % i, La[i], 5, 3.4, 3.0, blanc, f, dec=(d, 0), axe=axe, doux=(0.5, 0.35), rot=16, diffus=False), P, ["Teinte_Lame", "Corps_Talon"])
    for nom, n, f, l, h, d, r in manche:
        F = plats(P, nom, dit=False)
        O.lier(carte_reflet(nom, F[n], 6, l, h, blanc, f, dec=d, axe=axe, doux=(0.35, 0.5), rot=r, diffus=False), P, [nom])
    O.lier(carte("Petites", (1.5, -7, -1.0), (0, 0, 0), 10, 8, blanc, 2.6, diffus=False), P, ["Corps_Pivot", "Corps_Vis", "Corps_Poussoir", "Corps_Bielle", "Corps_Cheminee", "Corps_Laiton", "Corps_Anneau", "Corps_Virole", "Corps_Bavette"])
    carte("Cle", (-2.0, -7, 3.0), (0, 0, 0), 4, 3, blanc, 21, reflet=False)
    carte("CleReflet", (-3.5, -6, 5.0), (0, 0, 0), 3.0, 1.6, blanc, 14, diffus=False)
    carte("Dessus", (0, 1.5, 7), (0, 0, 0), 9, 2.4, blanc, 12)
    carte("ContreG", (-6, 3.5, 1.5), (-0.5, 0, 0), 1.6, 7, ga, 28)
    carte("ContreD", (6, 3.5, 0.5), (0.5, 0, 0), 1.6, 7, dr, 28)


# nom : (articulations, yaw, tilt, roulis en plus, centre du modèle, position x, y (fraction de largeur), longueur (fraction de largeur), contre-jours)
AFFICHE = {
    "wingbeat": (dict(Lame=13, MancheB=13), 14, 14, -11, (0, -0.9, 0.0), (-0.345, -0.050), 0.455, ((1, 0.65, 0.25), (0.7, 1.0, 0.4))),
    "quickdraw": (None, 16, 18, 0, (0, -0.79, 0), (-0.110, -0.050), 0.455, ((1, 0.45, 0.2), (1, 0.6, 0.25))),
    "bigcatch": (None, 14, 8, -32, (0, -1.15, -0.25), (0.108, -0.050), 0.455, ((0.45, 0.95, 1.0), (1, 0.62, 0.3))),
    "lasttrain": (dict(RoueA=-14, RoueB=-14, Bielle=14), 18, 14, 0, (0, -0.72, 0), (0.345, -0.050), 0.455, ((0.55, 0.75, 1.0), (1, 0.5, 0.15))),
}


def affiche_couteau(k):
    art, yaw, tilt, rl, centre, (cx, cy), long_, (ga, dr) = AFFICHE[k]
    O.scene(W, H, ECH)
    mondes = {"wingbeat": ((0.010, 0.022, 0.014), (0.03, 0.045, 0.028), (0.12, 0.14, 0.08)), "quickdraw": ((0.05, 0.012, 0.012), (0.12, 0.04, 0.03), (0.07, 0.04, 0.06)),
              "bigcatch": ((0.004, 0.025, 0.035), (0.015, 0.10, 0.12), (0.18, 0.50, 0.48)), "lasttrain": ((0.012, 0.012, 0.02), (0.025, 0.045, 0.09), (0.05, 0.085, 0.17))}
    O.degrade_monde(*mondes[k])
    reg = {"wingbeat": dict(poli=0.52, vernis=0.9, acier=0.95, onde=0.03, satur=1.08, brillant=0.15), "quickdraw": dict(poli=0.5, vernis=0.6, acier=0.95, onde=0.02, satur=1.12),
           "bigcatch": dict(poli=0.5, vernis=1.0, acier=1.08, onde=0.03, satur=1.16, brillant=0.3), "lasttrain": dict(poli=0.5, vernis=0.55, acier=0.92, onde=0.02, satur=1.1, brillant=0.4)}
    jade = [v * .5 for v in lin((60, 196, 140))]
    lu = {"wingbeat": {"*": [v * 1.5 for v in lin((244, 92, 2))], "Corps_JadeA": jade, "Corps_JadeB": jade}, "lasttrain": {"Corps_Chassis": [v * 1.3 for v in lin((235, 96, 24))]}}
    P = O.couteau(k, O.matiere(k, **reg[k]), art, O.feu(7.0) if k == "lasttrain" else None, lu.get(k))
    pen = 90 - math.degrees(math.atan(PENCHE))
    O.poser(P, yaw=yaw, tilt=tilt, roulis=-pen + rl, centre=centre)
    cam = O.cadrer(P, 85, 5.0, long_ * math.cos(math.atan(PENCHE)) * W / H, (cx, cy * W / H))
    axe = (-PENCHE, 0, 1)
    m = {"quickdraw": [("Corps_Manche", 0, 2.3, 7.5, 3.4, (-0.4, 0.4), 8), ("Corps_Manche", 1, 5, 6, 1.4, (0, 0), 0), ("Corps_Manche", 2, 7, 6, 1.4, (0, 0), 0)],
         "wingbeat": [("Corps_MancheA", 0, 3.0, 0.5, 5, (0.4, 0), -30), ("Corps_MancheB", 0, 3.0, 0.5, 5, (0.4, 0), -30), ("Corps_PivotA", 0, 3, 3.5, 2.2, (0.5, 0.5), 0)]}
    forces = {"bigcatch": (2.4, 1.6, 1.6), "lasttrain": (2.6, 1.9, 2.4)}.get(k, (2.6, 3.4, 2.6))    # un tranchant large brûle vite en blanc
    eclairage_auto(P, (1, 0.97, 0.93), ga, dr, axe, forces, m.get(k, ()))
    return brut("affiche_" + k, lambda: None)


def affiche():
    X, Y = grille(W, H)
    T = [affiche_couteau(k) for k in AFFICHE]
    U = X + Y * PENCHE                                                 # abscisse le long des bandes : constante sur une ligne penchée
    # les quatre mondes, chacun recentré derrière son couteau
    glisse = lambda im, dx: np.roll(im, int(round(dx * W)), 1)
    f = os.path.join(TRAVAIL, "wingbeat_fond_%d.exr" % W)
    if not os.path.exists(f):
        wingbeat()
    foret_ = flou(O.lire_exr(f)[..., :3], W * 0.0022)
    y = foret_.mean(2, keepdims=True)
    foret_ = foret_ * (0.55 + 0.45 * pas(y, 0.0, 0.32)) + L(4, 28, 24) * 0.5
    ho = -0.135
    des = desert(W, H, (-0.098, -0.095, 0.105), -0.165, ((-0.205, 0.022, 0.075, 1.0), (0.000, 0.030, 0.060, 1.0), (-0.155, 0.007, 0.062, 1.2)), ((-0.245, 0.030, 0.120, 1.5), (0.055, 0.030, 0.110, 1.4)), ((-0.150, 0.050), (-0.012, 0.040)))
    n4 = nuit(W, H, ho)
    c = np.exp(-((Y - ho) / 0.055) ** 2)[..., None]
    n4 = n4 * (1 - 0.75 * c) + c * L(255, 124, 34) * 0.20
    lampes = O.disques(W, H, [(x, ho + dy, r, (1, 0.46, 0.10), f) for x, dy, r, f in ((0.285, 0.004, 0.0040, 2.0), (0.318, 0.010, 0.0055, 3.0), (0.415, 0.006, 0.0045, 2.4), (0.452, 0.012, 0.0060, 3.0), (0.478, 0.004, 0.0040, 2.0))], 0.5)
    n4 = n4 * 1.25 + lampes + 2.2 * flou(lampes, W * 0.008) + 5 * flou(lampes, W * 0.03)
    # la vapeur du train monte derrière lui, éclairée d'en bas par le foyer
    px, py = 0.425, -0.045
    v, re = vapeur(W, H, [(px, py), (px + 0.012, py + 0.05), (px - 0.012, py + 0.12), (px - 0.005, py + 0.20), (px - 0.05, py + 0.32)], [0.013, 0.028, 0.044, 0.060, 0.085], 60, 8, 1.15)
    re, v = re[..., None], v[..., None]
    chaud = np.exp(-(np.hypot(X - px, (Y - py) * 0.8) / 0.075) ** 2)[..., None]
    n4 = n4 * (1 - v * 0.9) + v * 0.9 * ((L(168, 192, 232) * re * 0.75 + L(40, 58, 104) * 0.45) * (1 - chaud) + L(255, 150, 62) * (0.45 + 0.9 * (1.1 - re)) * chaud)
    n4 = n4 + L(255, 110, 30) * (0.30 * np.exp(-(np.hypot(X - 0.358, Y + 0.075) / 0.10) ** 2))[..., None]
    # la clairière descend derrière les ailes, la lame se découpe sur le feuillage sombre
    foret_ = foret_[::-1]                                              # tout est flou : à l'envers, la clairière tombe juste derrière les ailes
    y = foret_.mean(2, keepdims=True)
    foret_ = np.maximum(foret_ + (foret_ - y) * 0.20, 0) * L(226, 255, 214) * (1 - 0.35 * pas(y, 0.25, 0.9))
    mondes = [glisse(foret_, -0.37), des, glisse(lac(W, H), 0.12), n4]
    bords = [-9, -0.236, -0.012, 0.208, 9]
    im = np.zeros((H, W, 3), np.float32)
    for i, m in enumerate(mondes):
        a = np.clip((U - bords[i]) * W * 0.9 + 0.5, 0, 1) * np.clip((bords[i + 1] - U) * W * 0.9 + 0.5, 0, 1)
        im += m * a[..., None]
    # le haut s'éteint doucement : la place du titre
    im *= (1 - 0.55 * pas(Y, 0.10, 0.27))[..., None]
    for x in bords[1:4]:
        d = np.abs(U - x) * math.cos(math.atan(PENCHE))
        im = im * (1 - 0.6 * np.exp(-(d / 0.012) ** 2))[..., None]
        im += (np.clip((0.0011 - d) * W * 0.8 + 0.5, 0, 1) * 1.1)[..., None] * L(255, 236, 206)
    im *= (1 - 0.6 * pas(np.hypot(X / 0.56, Y / 0.36), 0.7, 1.45))[..., None]
    for a in T:
        o = flou(a[..., 3], W * 0.010)                                 # ombre douce, un peu décalée : le couteau se détache de sa bande
        q = int(W * 0.007)
        o = np.pad(o, ((q, 0), (q, 0)), mode="edge")[:H, :W]
        im = im * (1 - 0.55 * o)[..., None]
        im = O.melange(im, a)
    rng = np.random.default_rng(9)
    pts = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.28, 0.28), rng.uniform(0.0007, 0.0020), (1, 0.72, 0.36), rng.uniform(0.15, 0.8)) for _ in range(110)]
    pts += [(px - 0.01 + rng.normal(0, 0.028), py + 0.02 + 0.28 * rng.random() ** 1.4, rng.uniform(0.0007, 0.0020), (1, 0.42, 0.08), rng.uniform(1.0, 3.0)) for _ in range(32)]
    libre = 1
    for a in T:
        libre = libre * (1 - a[..., 3:])
    im = im + O.disques(W, H, pts, 0.8, 0) * 0.8 * libre               # jamais de poussière sur un couteau : on la prendrait pour un défaut
    im = O.halo(im, 0.95, 0.16)
    return O.ton(im, 1.0, 0.6, 0.22, 1.05)


IMAGES = {"wingbeat": ("wingbeat_rendu", wingbeat), "quickdraw": ("quickdraw_rendu", quickdraw), "bigcatch": ("bigcatch_rendu", bigcatch), "lasttrain": ("lasttrain_rendu", lasttrain),
          "affiche": ("les_4_couteaux", affiche)}                      # l'affiche en dernier : elle réutilise le sous-bois du WINGBEAT
if __name__ == "__main__":
    for k in [a for a in ARGS if a in IMAGES] or list(IMAGES):
        t = time.time()
        print("==", k, flush=True)
        nom, f = IMAGES[k]
        O.ecrire_png(f(), os.path.join(SORTIE, nom + ("_essai" if ESSAI else "") + ".png"))
        print("== %s : %.0f s" % (k, time.time() - t), flush=True)
