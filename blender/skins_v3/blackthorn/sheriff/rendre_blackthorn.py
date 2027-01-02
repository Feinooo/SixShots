# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff BLACKTHORN : LES RENDUS. Appelé par build_blackthorn.py (aperçus), ou seul : lancer_blender.sh rendre_blackthorn.py -- <listes>"""
import bpy, os, sys, math, time, json
import numpy as np
from mathutils import Vector, Matrix
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
RAPIDE = False
STUDIO = r"C:\Users\User\.claude\skills\blender-armes\scripts\studio_rendu.py"


def eevee(ech):
    s = bpy.context.scene
    for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            s.render.engine = e
            break
        except TypeError:
            continue
    s.eevee.taa_render_samples = 32
    try:
        s.eevee.use_raytracing = True
    except Exception:
        pass


CADRES = {"hanche": (0.47, 0.72, 0.18, 0.56), "ads": (0.38, 0.62, 0.22, 0.60)}


def jeu(W, objs, nom, deg, mode="hanche", ech=24, zoom=False, **kw):
    """la caméra exacte du jeu ; RAPIDE = seulement le cadre de l'arme ; zoom = le même cadre, trois fois plus de pixels (pour juger les détails), dans nom_x3"""
    f = W.bras(objs, *deg)
    r = bpy.context.scene.render
    r.use_border = r.use_crop_to_border = RAPIDE
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = CADRES[mode]
    W.B["rendu_jeu"](objs, os.path.join(W.REN, nom + ".png"), mode=mode, echantillons=ech, **kw)
    if zoom:
        r.use_border = r.use_crop_to_border = True
        vrai = W.B["poser"]                                        # rendu_jeu appelle poser juste après avoir réglé la taille : on regrossit là

        def poser(*q, **w):
            r.resolution_percentage = 300
            return vrai(*q, **w)
        W.B["poser"] = poser
        W.B["rendu_jeu"](objs, os.path.join(W.REN, nom + "_x3.png"), mode=mode, echantillons=ech, **kw)
        W.B["poser"] = vrai
    r.use_border = r.use_crop_to_border = False
    f()


PLANS = {"profil": ((1.0, 0.02, 0.05), None), "droite": ((-1.0, 0.02, 0.05), None), "hero": ((0.86, -0.42, 0.30), None), "trois": ((0.62, 0.62, 0.46), None),
         "dos": ((0.0, 1.0, 0.22), None), "dessus": ((0.12, 0.25, 1.0), None), "face": ((0.35, -1.0, 0.12), None), "dessous": ((0.7, -0.1, -0.7), None)}


def vue(W, objs, nom, plan, deg, ech=24, res=(1100, 620), chien=0.42, zoom=1.0, cible=None, poser=None, ciel=(0.62, 0.66, 0.74), force=0.9):
    """vitrine simple : trois grandes lampes douces, fond gris ; cadrage automatique sur l'arme (ou sur une cible en mm)"""
    S = bpy.context.scene
    f = W.bras(objs, *deg)
    g = W.B["poser"](objs, **(poser or dict(chien=chien)))
    bpy.context.view_layer.update()
    W.B["cycles"](ech)
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = *res, 100
    S.view_settings.view_transform = "Standard"
    d = Vector(PLANS[plan][0] if isinstance(plan, str) else plan).normalized()
    pts = [o.matrix_world @ v.co for n, o in objs.items() if not n.startswith("Marqueur") for v in list(o.data.vertices)[::3]]
    R = d.to_track_quat("Z", "Y").to_matrix()
    q = np.array([R.transposed() @ p for p in pts])
    lo, hi = q.min(0), q.max(0)
    c = R @ Vector(((lo + hi) / 2).tolist()) if cible is None else Vector(cible) / 1000
    larg = max(hi[0] - lo[0], (hi[1] - lo[1]) * res[0] / res[1]) * 1.10 / zoom
    cd = bpy.data.cameras.new("c")
    cd.lens, cd.clip_start = 85, 0.01
    co = bpy.data.objects.new("c", cd)
    S.collection.objects.link(co)
    co.matrix_world = Matrix.Translation(c + d * (larg * 85 / 36)) @ R.to_4x4()
    S.camera = co
    w = bpy.data.worlds.new("w")
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*ciel, 1), force
    S.world = w
    tmp = [co]
    for v, e, t in (((0.5, 0.6, 1.1), 9, 0.5), ((-0.9, 0.2, 0.5), 5, 0.4), ((0.3, -0.9, 0.2), 4, 0.4)):
        l = bpy.data.lights.new("l", "AREA")
        l.energy, l.size = e, t
        o = bpy.data.objects.new("l", l)
        S.collection.objects.link(o)
        p = c + (R @ Vector(v)).normalized() * 0.7
        o.matrix_world = Matrix.Translation(p) @ (p - c).to_track_quat("Z", "Y").to_matrix().to_4x4()
        tmp.append(o)
    S.render.filepath = os.path.join(W.REN, nom + ".png")
    bpy.ops.render.render(write_still=True)
    for o in tmp:
        bpy.data.objects.remove(o, do_unlink=True)
    g()
    f()


def apercus(W, objs, quoi):
    """vues rapides en couleurs unies : jeu, ads, vitrine"""
    global RAPIDE
    RAPIDE = True
    W.B["cycles"] = eevee
    tout = not quoi
    if tout or "jeu" in quoi:
        jeu(W, objs, "vue_jeu", (0, 0), zoom="jeu" in quoi or tout)
    if tout or "ads" in quoi:
        jeu(W, objs, "vue_ads", (0, 0), "ads")
    if tout or "vitrine" in quoi:
        vue(W, objs, "vitrine_profil", "profil", (0, 0))
        vue(W, objs, "vitrine_dos", "trois", (0, 0))
        vue(W, objs, "vitrine_hero", "hero", (0, 0))
    if "plus" in quoi:
        vue(W, objs, "essai_droite", "droite", (0, 0))
        vue(W, objs, "essai_dessus", "dessus", (0, 0))
        vue(W, objs, "essai_ouverte", "hero", (W.F.OUV, 0))
    if "gros" in quoi:
        vue(W, objs, "essai_gros_dos", "trois", (0, 0), zoom=2.3, cible=(4, 5, 48))
        vue(W, objs, "essai_gros_bout", "hero", (0, 0), zoom=2.3, cible=(0, -190, 58))


# =================================================================== RENDUS FINIS, depuis Blackthorn_Sheriff.blend et les cartes livrées
CL, SO = dict(ciel=(0.86, 0.93, 1.0), soleil=4.6), dict(ciel=(0.16, 0.18, 0.24), soleil=1.6)
VUES_JEU = {"vue_jeu": ((0, 0), "hanche", {}), "vue_jeu_clair": ((0, 0), "hanche", CL), "vue_jeu_sombre": ((0, 0), "hanche", SO), "vue_ads": ((0, 0), "ads", {}),
            "vue_jeu_baionnette": ((185.6, 0), "hanche", {})}
COUTEAU = os.path.normpath(os.path.join(ICI, "..", "couteau"))


def ciel_studio():
    """boîtes à lumière sur fond gris : la recette du couteau (rendre_monarch.ciel("studio"))"""
    H, L = 256, 512
    el, az = (np.arange(H) + 0.5) / H * math.pi - math.pi / 2, (np.arange(L) + 0.5) / L * 2 * math.pi
    A, E = np.meshgrid(az, el)
    z = np.sin(E)
    s = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    lin = lambda c: np.array([((v / 255 + 0.055) / 1.055) ** 2.4 for v in c])
    c = lin((70, 74, 84)) + (lin((120, 126, 138)) - lin((70, 74, 84))) * s(z, -0.4, 0.9)[..., None]
    for a, e, la, le, f in ((0.35, 0.75, 0.55, 0.30, 3.4), (2.9, 0.55, 0.35, 0.40, 2.2), (5.0, 0.35, 0.18, 0.7, 2.6), (1.6, 0.15, 0.8, 0.10, 1.5)):
        da = np.abs((A - a + math.pi) % (2 * math.pi) - math.pi)
        c = c + f * (s(la - da, -0.06, 0.06) * s(le - np.abs(E - e), -0.06, 0.06))[..., None]
    im = bpy.data.images.new("Ciel_studio", L, H, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    im.pixels.foreach_set(np.concatenate([c, np.ones((H, L, 1))], 2).astype(np.float32).ravel())
    im.update()
    im.pack()
    w = bpy.data.worlds.new("Studio")
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    n.clear()
    o, b, t, c_, r = (n.new("ShaderNode" + x) for x in ("OutputWorld", "Background", "TexEnvironment", "TexCoord", "Mapping"))
    t.image = im
    b.inputs[1].default_value = 1.15
    for x, y in ((c_.outputs["Generated"], r.inputs[0]), (r.outputs[0], t.inputs[0]), (t.outputs[0], b.inputs[0]), (b.outputs[0], o.inputs[0])):
        l.new(x, y)
    return w, r


_W = {}


def tirer(W, fichier, d, vis, res, ech=96, rot=0.0, roulis=0.0, cadre=None, marge=1.08, fond=(0.205, 0.215, 0.235), transparent=False, cible=None, larg=None, expo=0.38):
    """photo de studio : même ciel pour tout ; cadrage automatique ; fond uni posé après coup"""
    S = bpy.context.scene
    (eevee if ech < 20 else W.B["cycles"])(ech)                     # moins de 20 échantillons = aperçu EEVEE
    if ech >= 20:
        S.cycles.use_denoising = True
    S.render.film_transparent = True
    S.render.image_settings.file_format, S.render.image_settings.color_mode = "PNG", "RGBA"
    S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = *res, 100
    S.view_settings.view_transform, S.view_settings.exposure = "Standard", expo
    if not _W:
        _W["w"], _W["r"] = ciel_studio()
    S.world = _W["w"]
    d = Vector(d).normalized()
    _W["r"].inputs["Rotation"].default_value = (0, 0, rot - math.atan2(d.y, d.x))
    R = (d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roulis), 4, "Z")).to_3x3()
    bpy.context.view_layer.update()
    q = np.concatenate([np.array([R.transposed() @ (o.matrix_world @ v.co) for v in list(o.data.vertices)[::2]]) for o in vis])
    lo, hi = q.min(0), q.max(0)
    c = R @ Vector(((lo + hi) / 2).tolist()) if cible is None else Vector(cible) / 1000
    larg = larg / 1000 if larg else max(hi[0] - lo[0], (hi[1] - lo[1]) * res[0] / res[1]) * marge
    cd = bpy.data.cameras.new("c")
    cd.lens, cd.clip_start = 110, 0.01
    cd.sensor_fit = "HORIZONTAL"
    co = bpy.data.objects.new("c", cd)
    S.collection.objects.link(co)
    co.matrix_world = Matrix.Translation(c + d * (larg * 110 / 36)) @ R.to_4x4()
    S.camera = co
    f = fichier if os.path.isabs(fichier) else os.path.join(W.REN, fichier + ".png")
    S.render.filepath = f
    t0 = time.time()
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co, do_unlink=True)
    S.render.film_transparent, S.view_settings.exposure = False, 0.0
    S.render.image_settings.color_mode = "RGB"
    if not transparent:
        im = bpy.data.images.load(f, check_existing=False)
        im.colorspace_settings.name = "Non-Color"
        L, H = im.size
        a = np.empty(L * H * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(H, L, 4)
        y, x = np.mgrid[0:H, 0:L]
        k = 1.18 - 0.5 * np.hypot((x / L - 0.5), (y / H - 0.5) * 0.9)
        a[..., :3] = a[..., :3] * a[..., 3:] + np.array(fond, np.float32) ** 0.45 * k[..., None] * (1 - a[..., 3:])
        a[..., 3] = 1
        im.pixels.foreach_set(np.clip(a, 0, 1).ravel())
        im.filepath_raw, im.file_format = f, "PNG"
        im.save()
        bpy.data.images.remove(im)
    print("  %s %.0f s" % (os.path.basename(f), time.time() - t0))


def couteau(W, couleur="Base"):
    """le couteau BLACKTHORN livré (FBX + cartes), à la même échelle que l'arme (1 m = 8,75 studs), pointe à gauche, au-dessus du Sheriff"""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(COUTEAU, "Knife_Blackthorn.fbx"))
    objs = [o for o in bpy.data.objects if o not in avant]
    vis = [o for o in objs if o.type == "MESH" and not o.name.startswith("Marqueur")]
    r = {}
    if couleur != "Base":
        for s in ("Couleur", "Metal", "Rugosite"):
            for d in (os.path.join(COUTEAU, "couleurs"), COUTEAU):
                f = os.path.join(d, "K_Blackthorn_%s_%s.png" % (couleur, s))
                if os.path.exists(f):
                    r[s] = f
    pre = "Blackthorn" if os.path.exists(os.path.join(COUTEAU, "Blackthorn_Couleur.png")) else "K_Blackthorn"
    m = W.matiere("Couteau_" + couleur, COUTEAU, pre, r)
    for o in objs:
        o.hide_render = o not in vis
    for o in vis:
        o.data.materials.clear()
        o.data.materials.append(m)
    bpy.context.view_layer.update()
    k = 1 / 8.75
    M = Matrix.Translation((0, 0.020, 0.165)) @ Matrix.Diagonal((k, k, k, 1))      # le fil en bas, les dents en haut, comme le canon et comme la photo
    for o in vis:
        mw = M @ o.matrix_world
        o.parent = None
        o.matrix_world = mw
    return objs, vis


def charger(W, couleur="Base"):
    W.commun()
    with bpy.data.libraries.load(W.BLEND, link=False) as (src, dst):
        dst.objects = list(src.objects)
    for o in dst.objects:
        W.B["COLL"].objects.link(o)
    objs = W.objets()
    W.habiller(objs, couleur)
    for n, o in objs.items():
        o.hide_render = n.startswith("Marqueur")
    return objs


def icone(W, arme, f, ech):
    """même cadrage que les icônes des autres Sheriffs : de profil, canon à gauche et un peu plus bas"""
    for e in (ech, 16):                                            # Cycles ; si la carte graphique refuse, EEVEE
        try:
            tirer(W, f, (1.0, -0.14, 0.24), arme, (1024, 1024), e, roulis=-14, transparent=True, marge=1.06, expo=0.95)      # arme noire : un peu plus exposée, pour se lire sur les fiches sombres de la boutique
            return
        except RuntimeError as x:
            print("icône : rendu refusé à %d échantillons, %s" % (e, str(x)[:80]))


def couleurs(W, objs, noms, ech=40):
    """pour chaque couleur : l'icône livrée, la paire et la vue du jeu dans couleurs/rendus (pour la planche)"""
    global RAPIDE
    VV = os.path.join(W.COUL, "rendus")
    os.makedirs(VV, exist_ok=True)
    arme = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    for c in noms:
        W.habiller(objs, c)
        g = W.B["poser"](objs, chien=0.42)
        if c != "Base":
            icone(W, arme, os.path.join(W.COUL, "Blackthorn_%s_Icone.png" % c), ech)
        try:
            co, vis = couteau(W, c)
            tirer(W, os.path.join(VV, "paire_%s.png" % c), (1.0, -0.10, 0.20), arme + vis, (900, 860), ech)
            for o in co:
                bpy.data.objects.remove(o, do_unlink=True)
        except Exception as x:
            print("couteau absent pour", c, x)
            tirer(W, os.path.join(VV, "paire_%s.png" % c), (1.0, -0.10, 0.20), arme, (900, 560), ech)
        g()
        RAPIDE = True
        jeu(W, objs, "../couleurs/rendus/jeu_%s" % c, (0, 0), "hanche", ech, zoom=True)
        RAPIDE = False
        for f in ("jeu_%s.png" % c,):
            f = os.path.join(VV, f)
            if os.path.exists(f):
                os.remove(f)
    W.habiller(objs, "Base")


def finir(W, quoi, ech=96, rapide=False, res=1.0):
    """quoi = noms de vues, ou familles (jeu, vitrine, meca, paire, icone, couleurs) ; rien = tout sauf les couleurs"""
    global RAPIDE
    RAPIDE = rapide
    objs = charger(W)
    arme = [o for n, o in objs.items() if not n.startswith("Marqueur")]
    tout = not quoi
    if ech < 20:
        W.B["cycles"] = eevee
    for n, (a, mode, kw) in VUES_JEU.items():
        if tout or n in quoi or "jeu" in quoi:
            jeu(W, objs, n, a, mode, ech, zoom="x3" in quoi, **kw)

    def photo(nom, d, deg=(0, 0), taille=(1440, 900), pose=None, **kw):
        if not (tout or nom in quoi or nom.split("_")[0] in quoi):
            return
        f = W.bras(objs, *deg)
        g = W.B["poser"](objs, **(pose or dict(chien=0.42)))
        tirer(W, nom, d, arme, tuple(int(x * res) for x in taille), kw.pop("ech", ech), **kw)
        g()
        f()
    photo("vitrine_hero", (0.86, -0.46, 0.30))
    photo("vitrine_profil", (1, 0.0, 0.04))
    photo("vitrine_droite", (-1, 0.0, 0.04))
    photo("vitrine_dos", (0.34, 1.0, 0.42), cible=(0, -8, 40), larg=170)
    photo("vitrine_detail", (0.80, -0.42, 0.34), cible=(4, -92, 52), larg=185)
    photo("vitrine_baionnette", (0.86, -0.46, 0.30), (185.6, 0))
    for nom, d, a, pose in (("meca_repos", (1, 0, 0.04), (0, 0), dict(chien=0.42)), ("meca_tir", (1, 0, 0.04), (0, 0), dict(chien=0.0, detente=0.45)), ("meca_barillet30", (1, 0, 0.04), (0, 0), dict(chien=0.42, barillet=math.radians(30))),
                            ("meca_ouvert", (0.86, -0.30, 0.40), (0, 0), dict(chien=0.42, ouverture=math.radians(80))), ("meca_baionnette_45", (1, 0, 0.04), (45, 0), None), ("meca_baionnette_95", (1, 0, 0.04), (95.6, 0), None),
                            ("meca_baionnette_140", (1, 0, 0.04), (140, 0), None), ("meca_baionnette_ouverte", (1, 0, 0.04), (185.6, 0), None)):
        photo(nom, d, a, (1120, 700), pose, ech=16)
    if "braise" in quoi:                                           # le biseau rougi à 5 kills : la carte d'émission, allumée
        for m in {m for o in arme for m in o.data.materials if m}:
            b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.join(W.ICI, "Blackthorn_Emissif.png"), check_existing=True)
            m.node_tree.links.new(t.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 2.2
        jeu(W, objs, "vue_jeu_braise", (0, 0), "hanche", ech, zoom=True, **SO)
        g = W.B["poser"](objs, chien=0.42)
        tirer(W, "braise", (0.86, -0.46, 0.20), arme, (int(1440 * res), int(900 * res)), ech)
        g()
        W.habiller(objs, "Base")
    if tout or "paire" in quoi:
        g = W.B["poser"](objs, chien=0.42)
        co, vis = couteau(W)
        tirer(W, "paire", (1.0, -0.10, 0.20), arme + vis, (int(1600 * res), int(1400 * res)), ech)
        for o in co:
            bpy.data.objects.remove(o, do_unlink=True)
        g()
    if "couleurs" in quoi:
        couleurs(W, objs, [c for c in W.COULEURS if c in quoi] or list(W.COULEURS), ech)
    if "icones" in quoi:                                           # les icônes des 4 couleurs, sans les planches
        g = W.B["poser"](objs, chien=0.42)
        for c in W.COULEURS:
            if c != "Base":
                W.habiller(objs, c)
                icone(W, arme, os.path.join(W.COUL, "Blackthorn_%s_Icone.png" % c), ech)
        W.habiller(objs, "Base")
        g()
    if tout or "icone" in quoi:
        g = W.B["poser"](objs, chien=0.42)
        icone(W, arme, os.path.join(W.ICI, "Blackthorn_Icone.png"), ech)
        g()


if __name__ == "__main__":
    import build_blackthorn as W
    sys.stdout.reconfigure(line_buffering=True)
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    e = next((int(x[4:]) for x in a if x.startswith("ech=")), 64)
    q = next((float(x[4:]) for x in a if x.startswith("res=")), 1.0)
    finir(W, [x for x in a if "=" not in x and x != "rapide"], e, "rapide" in a, q)
