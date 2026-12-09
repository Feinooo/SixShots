"""
SIX SHOTS — « WATER GUN » : le pistolet modélisé à la main par Celio devient un blaster à eau premium.

La BASE (silhouette, culasse, canon bas, crosse, crête, cage arrière, détente) vient du modèle d'origine
(blender/watergun/original/celiotgun.fbx) : elle est nettoyée, lissée, biseautée — jamais remplacée.
Ce script ajoute par-dessus : réservoirs jumeaux en verre (les deux boules) avec de l'eau à 7 niveaux,
bulles, bagues, tambour à 6 capsules, pompe sous le canon, buse, jauge, incrustations lumineuses.

EN DIRECT dans le Blender ouvert (scène « WaterGun », ne touche à rien d'autre) :
    P = r"C:\\Users\\User\\Documents\\SixShots\\blender\\build_watergun.py"
    exec(compile(open(P, encoding="utf-8").read(), P, "exec"), {"__name__": "__main__"})
En arrière-plan :
    blender -b --factory-startup -P build_watergun.py

Repère final (comme les autres armes) : mètres, -Y = avant (bout du canon), Z = haut,
+X = flanc gauche de l'arme = celui que voit le joueur. Longueur totale 0,297 m.
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

try:
    ICI = os.path.dirname(os.path.abspath(__file__))
except NameError:
    ICI = r"C:\Users\User\Documents\SixShots\blender"
DOSSIER = os.path.join(ICI, "watergun")
FBX_ORIGINAL = os.path.join(DOSSIER, "original", "celiotgun.fbx")
LONGUEUR = 0.297          # longueur totale voulue (m)
NIVEAUX = 7               # niveaux d'eau : 0 balle ... 6 balles
NB_BULLES = 5             # bulles par réservoir

# ---------------------------------------------------------------- couleurs (sRGB 0-255)
PALETTE = {
    "Blanc":   (238, 242, 247),   # coque nacrée
    "Ocean":   (22, 118, 222),    # canon bas, cage
    "Marine":  (20, 32, 66),      # crosse caoutchouc
    "Corail":  (255, 104, 64),    # détente, pompe, buse (touche « jouet »)
    "Aqua":    (40, 224, 255),    # lumière d'eau (néon)
    "Gris":    (176, 184, 196),   # visserie, bagues
    "Sombre":  (26, 30, 40),      # intérieurs
    "Cuve":    (16, 62, 140),     # intérieur des réservoirs : bleu profond (en noir, la boule ressemblait à un œil)
    "EauFond": (6, 64, 178),      # eau profonde
    "EauHaut": (70, 226, 255),    # eau près de la surface
    "Mousse":  (226, 250, 255),   # écume, bulles
}


def lin(c):
    """sRGB 0-255 -> linéaire Blender (r, g, b, 1)."""
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


# ---------------------------------------------------------------- scène et collections
def scene_watergun():
    sc = bpy.data.scenes.get("WaterGun") or bpy.data.scenes.new("WaterGun")
    def coll(nom):
        c = bpy.data.collections.get(nom) or bpy.data.collections.new(nom)
        if c.name not in [x.name for x in sc.collection.children]:
            sc.collection.children.link(c)
        return c
    cols = {n: coll(n) for n in ("WG_Original", "WaterGun", "WG_Apercu")}
    try:
        if bpy.context.window and bpy.context.window.scene != sc:
            bpy.context.window.scene = sc
    except Exception:
        pass
    return sc, cols


def vider(col):
    for o in list(col.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)


def charger_original(col):
    o = bpy.data.objects.get("WG_Original_Celio")
    if o is None:
        avant = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=FBX_ORIGINAL)
        o = [x for x in bpy.data.objects if x not in avant and x.type == "MESH"][0]
        o.name = o.data.name = "WG_Original_Celio"
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    o.data.use_fake_user = True
    o.hide_render = True
    o.hide_viewport = True
    return o


# ---------------------------------------------------------------- lecture du modèle d'origine
ROLES = {238: "Culasse", 147: "CanonBas", 309: "Crosse", 332: "Crete", 256: "Cage",
         58: "Detente", 64: "BoucheHaut", 112: "BoucheBas"}


def lire_original(orig):
    """Découpe le maillage d'origine en ses pièces détachées et les remet dans le repère du projet."""
    bm = bmesh.new()
    bm.from_mesh(orig.data)
    bm.transform(orig.matrix_world.to_3x3().to_4x4())  # garde sa taille, pas sa position
    bm.verts.ensure_lookup_table()
    xs = [v.co.x for v in bm.verts]
    ech = LONGUEUR / (max(xs) - min(xs))
    # canon d'origine vers -X  ->  vers -Y ;  (x, y, z) -> (-y, x, z)
    N = Matrix(((0, -ech, 0, 0), (ech, 0, 0, 0), (0, 0, ech, 0), (0, 0, 0, 1)))
    bm.transform(N)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    vus, iles = set(), []
    for v in bm.verts:
        if v.index in vus:
            continue
        pile, ile = [v], []
        vus.add(v.index)
        while pile:
            a = pile.pop()
            ile.append(a.index)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in vus:
                    vus.add(b.index)
                    pile.append(b)
        iles.append(set(ile))
    brut = {}
    for ile in iles:
        b2 = bm.copy()
        b2.verts.ensure_lookup_table()
        bmesh.ops.delete(b2, geom=[v for v in b2.verts if v.index not in ile], context="VERTS")
        n = len(ile)
        if n == 482:   # une des 4 boules
            c = sum((v.co for v in b2.verts), Vector()) / n
            r = max((v.co - c).length for v in b2.verts)
            brut.setdefault("Boules", []).append((c, r))
            b2.free()
        else:
            brut[ROLES.get(n, "Inconnu_%d" % n)] = b2
    bm.free()
    return brut, ech


def boite(bm):
    cs = [v.co for v in bm.verts]
    return (Vector((min(c.x for c in cs), min(c.y for c in cs), min(c.z for c in cs))),
            Vector((max(c.x for c in cs), max(c.y for c in cs), max(c.z for c in cs))))


# ---------------------------------------------------------------- outils de maillage
MAT = {}


def materiau(nom, couleur, rugosite=0.35, metal=0.0, emission=0.0, alpha=1.0, transmission=0.0, ior=1.45):
    m = bpy.data.materials.get("WG_" + nom) or bpy.data.materials.new("WG_" + nom)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = lin(couleur)
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal
    b.inputs["Alpha"].default_value = alpha
    b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = transmission
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = emission
    m.diffuse_color = (c[0], c[1], c[2], 1.0 if (alpha >= 1 and transmission <= 0) else 0.35)
    MAT[nom] = m
    return m


def objet(col, nom, bm, mat, lisse=35.0, biseau=None, segments=2):
    """bmesh -> objet fini (ombrage lisse à arêtes vives, biseau fin, normales pondérées)."""
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MAT[mat] if isinstance(mat, str) else mat)
    o = bpy.data.objects.new(nom, me)
    col.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(lisse))
    if biseau:
        b = o.modifiers.new("Biseau", "BEVEL")
        b.width = biseau
        b.segments = int(segments)
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(lisse)
        b.use_clamp_overlap = True
        b.harden_normals = True
        b.miter_outer = "MITER_ARC"
        w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
        w.keep_sharp = True
    return o


def bm_cyl(r, y0, y1, seg=24, centre=(0, 0), r1=None, bouche0=True, bouche1=True):
    """Cylindre (ou cône) d'axe Y, de y0 à y1, centré en (x, z) = centre."""
    bm = bmesh.new()
    r1 = r if r1 is None else r1
    a = [bm.verts.new((centre[0] + r * math.cos(2 * math.pi * i / seg), y0, centre[1] + r * math.sin(2 * math.pi * i / seg))) for i in range(seg)]
    b = [bm.verts.new((centre[0] + r1 * math.cos(2 * math.pi * i / seg), y1, centre[1] + r1 * math.sin(2 * math.pi * i / seg))) for i in range(seg)]
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((a[i], a[j], b[j], b[i]))
    if bouche0:
        bm.faces.new(a)
    if bouche1:
        bm.faces.new(list(reversed(b)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_tour(profil, seg=24, axe="Y", centre=Vector((0, 0, 0))):
    """Révolution d'un profil [(rayon, hauteur), ...] autour d'un axe passant par centre."""
    bm = bmesh.new()
    anneaux = []
    for r, h in profil:
        if r <= 1e-7:
            anneaux.append([bm.verts.new((0, h, 0))])
        else:
            anneaux.append([bm.verts.new((r * math.cos(2 * math.pi * i / seg), h, r * math.sin(2 * math.pi * i / seg))) for i in range(seg)])
    for k in range(len(anneaux) - 1):
        a, b = anneaux[k], anneaux[k + 1]
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1:
                bm.faces.new((a[i], a[j], b[0]))
            else:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    if len(anneaux[0]) > 1:
        bm.faces.new(anneaux[0])
    if len(anneaux[-1]) > 1:
        bm.faces.new(list(reversed(anneaux[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if axe == "X":
        bm.transform(Matrix.Rotation(-math.pi / 2, 4, "Z"))   # +Y -> +X
    elif axe == "Z":
        bm.transform(Matrix.Rotation(math.pi / 2, 4, "X"))    # +Y -> +Z
    bm.transform(Matrix.Translation(centre))
    return bm


def bm_boite(mn, mx):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    c = (Vector(mn) + Vector(mx)) / 2
    d = Vector(mx) - Vector(mn)
    bm.transform(Matrix.Translation(c) @ Matrix.Diagonal((d.x, d.y, d.z, 1)))
    return bm


def teinter(bm, fonction):
    """Couleurs par sommet (dégradés d'eau) : fonction(co) -> (r, g, b) sRGB 0-255."""
    couche = bm.loops.layers.color.get("Col") or bm.loops.layers.color.new("Col")
    for f in bm.faces:
        for l in f.loops:
            l[couche] = lin(fonction(l.vert.co))


# ---------------------------------------------------------------- caméra « comme en jeu »
def camera_jeu(sc, col, prise, bout):
    """Caméra FPS du jeu (FOV 80, SHERIFF_HANCHE) + bras en bloc : même image qu'en match."""
    k = 2.3 / (bout - prise).length                       # studs par mètre (le serveur fait pareil)
    R = Matrix.Rotation(0.12, 4, "X") @ Matrix.Rotation(0.24, 4, "Y") @ Matrix.Rotation(0.16, 4, "Z")
    hanche = Matrix.Translation(Vector((1.05, -1.25, -2.6)) / k) @ R
    L = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # Blender -> repère outil Roblox
    arme_vers_cam = hanche @ L @ Matrix.Translation(-prise)
    monde = arme_vers_cam.inverted()
    cd = bpy.data.cameras.get("WG_CamJeu") or bpy.data.cameras.new("WG_CamJeu")
    cd.sensor_fit = "VERTICAL"
    cd.angle = math.radians(80)
    cd.clip_start, cd.clip_end = 0.01, 50
    cam = bpy.data.objects.get("WG_CamJeu") or bpy.data.objects.new("WG_CamJeu", cd)
    if cam.name not in col.objects:
        col.objects.link(cam)
    cam.matrix_world = monde
    # bras : poing sous la prise, avant-bras vers le coude (mêmes valeurs que ClientJeu, épaisseur 0.6)
    main = hanche @ (Vector((0, -0.12, 0.14)) / k)
    e = Vector((0.9, -1.05, 1.5)).normalized()
    look = -e
    droite = look.cross(Vector((0, 1, 0))).normalized()
    haut = droite.cross(look)
    F = Matrix(((droite.x, haut.x, e.x, main.x), (droite.y, haut.y, e.y, main.y), (droite.z, haut.z, e.z, main.z), (0, 0, 0, 1)))
    peau = bpy.data.materials.get("WG_Peau") or materiau("Peau", (108, 70, 48), 0.6)
    for nom, dec, taille in (("WG_Bras", 0.26 * 0.6 + 2.3, (0.576, 0.558, 4.6)), ("WG_Poing", 0.01, (0.53, 0.57, 0.30))):
        o = bpy.data.objects.get(nom)
        if o is None:
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            me = bpy.data.meshes.new(nom)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(peau)
            o = bpy.data.objects.new(nom, me)
            col.objects.link(o)
        o.matrix_world = monde @ F @ Matrix.Translation((0, 0, dec / k)) @ Matrix.Diagonal((taille[0] / k, taille[1] / k, taille[2] / k, 1))
    sc.camera = cam
    return cam, k


def eclairage(sc):
    """Petit studio pour travailler : ciel doux + 3 lampes (quelques watts à cette échelle) + moteur Cycles."""
    col = bpy.data.collections.get("WG_Lumieres") or bpy.data.collections.new("WG_Lumieres")
    if col.name not in [c.name for c in sc.collection.children]:
        sc.collection.children.link(col)
    if sc.world is None or sc.world.name != "WG_Monde":
        sc.world = bpy.data.worlds.get("WG_Monde") or bpy.data.worlds.new("WG_Monde")
    w = sc.world
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    if not any(n.type == "TEX_SKY" for n in nt.nodes):
        g = nt.nodes.new("ShaderNodeTexGradient")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)
        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].position = 0.25
        rp.color_ramp.elements[0].color = (0.10, 0.14, 0.22, 1)
        rp.color_ramp.elements[1].position = 0.75
        rp.color_ramp.elements[1].color = (0.62, 0.80, 1.0, 1)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], g.inputs["Vector"])
        nt.links.new(g.outputs["Color"], rp.inputs["Fac"])
        nt.links.new(rp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.6
    lampes = (("WG_Cle", (0.35, -0.25, 0.40), 4.0, 0.30, (1.0, 0.97, 0.92)),
              ("WG_Debouche", (-0.40, -0.10, 0.15), 1.5, 0.45, (0.80, 0.90, 1.0)),
              ("WG_Contre", (0.05, 0.40, 0.30), 4.0, 0.25, (0.65, 0.90, 1.0)))
    for nom, pos, watts, taille, coul in lampes:
        o = bpy.data.objects.get(nom)
        if o is None:
            d = bpy.data.lights.new(nom, "AREA")
            o = bpy.data.objects.new(nom, d)
            col.objects.link(o)
        o.data.energy = watts
        o.data.size = taille
        o.data.color = coul
        o.location = pos
        o.rotation_euler = (Vector((0, -0.02, 0.02)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    try:
        sc.render.engine = "CYCLES"
        sc.cycles.samples = 96
        sc.cycles.use_denoising = True
        sc.cycles.device = "GPU"
        sc.cycles.max_bounces = 10
        sc.cycles.transmission_bounces = 10
        sc.cycles.transparent_max_bounces = 12
    except Exception:
        pass
    sc.view_settings.view_transform = "Standard"   # couleurs vives fidèles (AgX délave les saturés)
    sc.render.film_transparent = False


def rendre(sc, chemin, vue="jeu", zoom=None, echantillons=48, taille=(1920, 1080)):
    """Rend la scène dans un PNG. vue = « jeu » (caméra FPS + bras) ou un objet caméra. zoom = (x0, x1, y0, y1) en 0..1."""
    apercu = bpy.data.collections.get("WG_Apercu")
    if vue == "jeu":
        sc.camera = bpy.data.objects["WG_CamJeu"]
    else:
        sc.camera = vue
    for o in (apercu.objects if apercu else []):
        if o.type == "MESH":
            o.hide_render = (vue != "jeu")
    sc.render.resolution_x, sc.render.resolution_y = taille
    sc.render.resolution_percentage = 100
    sc.render.use_border = zoom is not None
    sc.render.use_crop_to_border = zoom is not None
    if zoom:
        sc.render.border_min_x, sc.render.border_max_x, sc.render.border_min_y, sc.render.border_max_y = zoom
    try:
        sc.cycles.samples = echantillons
    except Exception:
        pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = chemin
    bpy.ops.render.render(write_still=True)
    sc.render.use_border = False
    sc.render.use_crop_to_border = False


def camera_vitrine(sc, nom, position, cible=(0, -0.03, 0.02), focale=85):
    col = bpy.data.collections.get("WG_Lumieres")
    cd = bpy.data.cameras.get(nom) or bpy.data.cameras.new(nom)
    cd.lens = focale
    cd.clip_start, cd.clip_end = 0.01, 50
    cam = bpy.data.objects.get(nom) or bpy.data.objects.new(nom, cd)
    if cam.name not in col.objects:
        col.objects.link(cam)
    cam.location = position
    cam.rotation_euler = (Vector(cible) - Vector(position)).to_track_quat("-Z", "Y").to_euler()
    return cam


# ================================================================ CONSTRUCTION
def construire():
    sc, cols = scene_watergun()
    col = cols["WaterGun"]
    vider(col)
    orig = charger_original(cols["WG_Original"])
    brut, ech = lire_original(orig)
    for vieux in list(bpy.data.collections.get("WG_Pieces").objects) if bpy.data.collections.get("WG_Pieces") else []:
        bpy.data.objects.remove(vieux, do_unlink=True)

    for nom, c in PALETTE.items():
        materiau(nom, c)
    materiau("Blanc", PALETTE["Blanc"], 0.22)
    materiau("Ocean", PALETTE["Ocean"], 0.25)
    materiau("Marine", PALETTE["Marine"], 0.62)
    materiau("Corail", PALETTE["Corail"], 0.3)
    materiau("Gris", PALETTE["Gris"], 0.3, metal=0.85)
    materiau("Sombre", PALETTE["Sombre"], 0.5)
    materiau("Aqua", PALETTE["Aqua"], 0.3, emission=3.0)

    info = {"ech": ech}
    for nom in ("Culasse", "CanonBas", "Crosse", "Crete", "Cage", "Detente", "BoucheHaut", "BoucheBas"):
        info[nom] = boite(brut[nom])
    info["Boules"] = brut["Boules"]

    materiaux_speciaux()

    # ------------------------------------------------------------ pièces d'origine (base de Celio)
    # culasse : les rainures en V du flanc deviennent des canaux lumineux (matériau Aqua sur leurs fonds)
    bm = brut["Culasse"]
    bm.faces.ensure_lookup_table()
    o = objet(col, "Corps_Culasse", bm, "Blanc", 32, 0.00035)
    o.data.materials.append(MAT["Aqua"])
    for p in o.data.polygons:
        if abs(p.normal.x) > 0.5 and abs(p.center.x) < 0.0112 and 0.0625 < p.center.z < 0.0685 and p.center.y < -0.05:
            p.material_index = 1
    o["groupe"] = "Corps_Haut"
    o = objet(col, "Corps_CanonBas", brut["CanonBas"], "Ocean", 32, 0.00035)
    o["groupe"] = "Corps_Bas"
    bas = [o]
    o = objet(col, "Corps_Cage", brut["Cage"], "Ocean", 32, 0.0003, 1)
    o["groupe"] = "Corps_Bas"
    bas.append(o)
    # crosse : maillage d'origine adouci (subdivision 1) -> plus de facettes, même silhouette
    o = objet(col, "Grip", brut["Crosse"], "Marine", 60)
    s = o.modifiers.new("Lissage", "SUBSURF")
    s.levels = s.render_levels = 1
    o["groupe"] = "Corps_Bas"
    bas.append(o)
    o = objet(col, "Trigger", brut["Detente"], "Corail", 60)
    s = o.modifiers.new("Lissage", "SUBSURF")
    s.levels = s.render_levels = 1
    o["groupe"] = "Trigger"
    # crête « flammes » -> éclaboussure d'eau : bords arrondis
    o = objet(col, "Crete_Splash", brut["Crete"], "Splash", 40, 0.0012, 2)
    o["groupe"] = "Crete_Splash"
    o = objet(col, "Buse_Bague", brut["BoucheHaut"], "Corail", 32, 0.0004, 1)
    o["groupe"] = "Corps_Haut"
    o = objet(col, "Bouchon_Bas", brut["BoucheBas"], "Gris", 32, 0.0003, 1)
    o["groupe"] = "Corps_Bas"

    reservoirs(col)
    berceaux(cols["WG_Apercu"], bas)
    tambour(col)
    pompe(col)
    buse(col, info)
    details(col, info)
    reperes(col, info)
    return sc, cols, info


# ---------------------------------------------------------------- petits détails (peu, mais bien placés)
def details(col, info):
    flanc = info["Culasse"][1].x          # demi-largeur de la culasse
    haut = info["Culasse"][1].z
    # guidon corail au bout du canon
    bm = bmesh.new()
    pts = [(-0.1668, haut - 0.0004), (-0.1668, haut + 0.0042), (-0.1630, haut + 0.0052), (-0.1560, haut + 0.0018), (-0.1560, haut - 0.0004)]
    for x in (-0.0011, 0.0011):
        bm.faces.new([bm.verts.new((x, y, z)) for y, z in pts])
    bm.verts.ensure_lookup_table()
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bm.verts[i], bm.verts[j], bm.verts[n + j], bm.verts[n + i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = objet(col, "Guidon", bm, "Corail", 40, 0.0002, 1)
    o["groupe"] = "Corps_Haut"
    for cote, s in (("G", 1), ("D", -1)):
        # 3 vis à tête bombée
        for i, (y, z) in enumerate(((-0.1500, 0.0530), (-0.0480, 0.0700), (0.0300, 0.0700))):
            bm = bm_tour([(0.0018, flanc - 0.0002), (0.0018, flanc + 0.0003), (0.0012, flanc + 0.0006), (0.0, flanc + 0.0006)], 8, "X", Vector((0, y, z)))
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES")
            if s < 0:
                miroir(bm)
            o = objet(col, "Vis_%s_%d" % (cote, i + 1), bm, "Gris", 50)
            o["groupe"] = "Corps_Haut"
        # goutte lumineuse : l'emblème de l'arme, entre le canal lumineux et le réservoir
        r, d = 0.0030, 0.0030 * 2.3
        phi = math.degrees(math.acos(r / d))
        contour = [(0.0, d)]
        a0, a1 = 90 + phi, 450 - phi
        for k in range(13):
            a = math.radians(a0 + (a1 - a0) * k / 12)
            contour.append((r * math.cos(a), r * math.sin(a)))
        bm = bmesh.new()
        cy, cz = -0.0460, 0.0500
        devant = [bm.verts.new((flanc + 0.0005, cy + y, cz + z)) for y, z in contour]
        derriere = [bm.verts.new((flanc - 0.0003, cy + y, cz + z)) for y, z in contour]
        bm.faces.new(devant)
        for k in range(len(contour)):
            j = (k + 1) % len(contour)
            bm.faces.new((devant[k], derriere[k], derriere[j], devant[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        orienter(bm, (1, 0, 0)) if False else None
        if s < 0:
            miroir(bm)
        o = objet(col, "Lueur_Goutte_" + cote, bm, "Aqua", 50)
        o["groupe"] = "Lueur_Corps"


# ---------------------------------------------------------------- matériaux « eau »
def materiaux_speciaux():
    """Verre, eau (dégradé par sommet), éclaboussure : réglés pour le rendu Blender (Cycles / EEVEE)."""
    v = materiau("Verre", (214, 244, 255), 0.02, transmission=1.0, ior=1.12)
    e = materiau("Eau", PALETTE["EauHaut"], 0.06, transmission=0.55, ior=1.33, emission=0.55)
    sp = materiau("Splash", (64, 214, 255), 0.05, transmission=0.8, ior=1.33, emission=0.35)
    materiau("Mousse", PALETTE["Mousse"], 0.2, emission=1.6)
    materiau("Capsule", PALETTE["Aqua"], 0.1, emission=2.6)
    materiau("Eclat", (255, 255, 255), 0.1, emission=2.2)
    for m in (v, e, sp):
        for attr, val in (("surface_render_method", "DITHERED"), ("use_raytrace_refraction", True)):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    # l'eau prend ses couleurs dans l'attribut « Col » (profond en bas, clair vers la surface)
    nt = e.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if not any(n.type == "VERTEX_COLOR" for n in nt.nodes):
        a = nt.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(a.outputs["Color"], b.inputs["Emission Color"])


# ---------------------------------------------------------------- réservoirs jumeaux
RES_C = Vector((0.0130, -0.0115, 0.0460))   # centre du réservoir gauche (+X) ; le droit est son miroir
RES_R = 0.0185                               # rayon extérieur du verre
EAU_R = 0.0160                               # rayon du volume d'eau (2,5 mm de jeu sous le verre : place des bulles)
BULLE_D = EAU_R + 0.0004                     # distance centre du réservoir -> centre des bulles (à fleur d'eau)
FOND_X = 0.0150                              # flanc de la culasse à cet endroit
FOND_E = 0.0008                              # la plaque sombre du fond est décollée du flanc (sinon les deux faces se battent)
REMPLISSAGE = [0.14 + 0.115 * n for n in range(NIVEAUX)]   # part du diamètre remplie : 0 balle ... 6 balles


def melange(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def bm_calotte(R, h, seg=20, pas=math.radians(20)):
    """Volume d'eau : boule de rayon R (centre à l'origine) coupée à la hauteur z = h, surface plane dessus."""
    bm = bmesh.new()
    th_c = math.acos(max(-1.0, min(1.0, -h / R)))
    n = max(2, int(math.ceil(th_c / pas)))
    pole = bm.verts.new((0, 0, -R))
    anneaux = []
    for i in range(1, n + 1):
        th = th_c * i / n
        r, z = R * math.sin(th), -R * math.cos(th)
        anneaux.append([bm.verts.new((r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), z)) for j in range(seg)])
    cote = []
    for j in range(seg):
        cote.append(bm.faces.new((pole, anneaux[0][(j + 1) % seg], anneaux[0][j])))
    for k in range(n - 1):
        a, b = anneaux[k], anneaux[k + 1]
        for j in range(seg):
            cote.append(bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j])))
    rc = R * math.sin(th_c)
    bord = [bm.verts.new((rc * math.cos(2 * math.pi * j / seg), rc * math.sin(2 * math.pi * j / seg), h)) for j in range(seg)]
    dedans = [bm.verts.new((0.72 * rc * math.cos(2 * math.pi * j / seg), 0.72 * rc * math.sin(2 * math.pi * j / seg), h)) for j in range(seg)]
    centre = bm.verts.new((0, 0, h))
    dessus = []
    for j in range(seg):
        k = (j + 1) % seg
        dessus.append(bm.faces.new((bord[j], bord[k], dedans[k], dedans[j])))
        dessus.append(bm.faces.new((dedans[j], dedans[k], centre)))
    # couleurs : flanc = profond en bas -> clair sous la surface ; dessus = anneau d'écume + centre clair
    couche = bm.loops.layers.color.new("Col")
    fond, haut, mousse = PALETTE["EauFond"], PALETTE["EauHaut"], PALETTE["Mousse"]
    for f in cote:
        for l in f.loops:
            t = max(0.0, min(1.0, 1.0 - (h - l.vert.co.z) / (1.15 * R)))
            l[couche] = lin(melange(fond, haut, t ** 1.6))
    for f in dessus:
        for l in f.loops:
            d = Vector((l.vert.co.x, l.vert.co.y)).length / max(rc, 1e-6)
            c = melange(haut, mousse, 0.85) if d > 0.9 else (melange(haut, mousse, 0.18) if d > 0.5 else melange(haut, fond, 0.12))
            l[couche] = lin(c)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def bm_boule(R, seg=8, anneaux=4):
    return bm_tour([(R * math.sin(math.pi * i / anneaux), -R * math.cos(math.pi * i / anneaux)) for i in range(anneaux + 1)], seg, "Z")


def miroir(bm):
    bm.transform(Matrix.Diagonal((-1, 1, 1, 1)))
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return bm


def orienter(bm, direction):
    """Surface ouverte (disque, anneau) : toutes les faces regardent vers direction."""
    bm.normal_update()
    d = Vector(direction)
    bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if f.normal.dot(d) < 0])
    return bm


# bulles : (azimut autour de la verticale, 0° = droit vers l'extérieur ; hauteur en part de BULLE_D ; rayon)
# Elles sont posées entre l'eau et le verre : dans Roblox l'eau est opaque, une bulle noyée dedans ne se verrait pas.
BULLES = [(-34, -0.55, 0.0012), (22, -0.18, 0.0015), (-8, 0.05, 0.0010), (40, -0.70, 0.0016), (4, -0.42, 0.0011)]


def reservoirs(col):
    for cote, s in (("G", 1), ("D", -1)):
        c = Vector((RES_C.x * s, RES_C.y, RES_C.z))
        cx = Vector((0, RES_C.y, RES_C.z))     # axe X du réservoir
        # coque de verre (pôles sur l'axe X : anneaux concentriques côté joueur)
        n = 10
        bm = bm_tour([(RES_R * math.sin(math.pi * i / n), RES_C.x - RES_R * math.cos(math.pi * i / n)) for i in range(n + 1)], 22, "X", cx)
        if s < 0:
            miroir(bm)
        o = objet(col, "Reservoir_Verre_" + cote, bm, "Verre", 80)
        o["groupe"] = o.name
        # bague de montage (blanche) + fond sombre + filet lumineux au pied du dôme
        bm = bm_tour([(0.0187, FOND_X), (0.0187, 0.0163), (0.0197, 0.0163), (0.0206, 0.0153), (0.0206, 0.0112), (0.0187, 0.0112)], 22, "X", cx)
        if s < 0:
            miroir(bm)
        o = objet(col, "Reservoir_Bague_" + cote, bm, "Blanc", 40, 0.00025, 1)
        o["groupe"] = "Corps_Haut"
        bm = bm_tour([(0.0, FOND_X + FOND_E), (0.0181, FOND_X + FOND_E)], 22, "X", cx)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES")
        orienter(bm, (1, 0, 0))
        if s < 0:
            miroir(bm)
        o = objet(col, "Reservoir_Fond_" + cote, bm, "Cuve", 40)
        o["groupe"] = "Corps_Haut"
        bm = bm_tour([(0.0170, FOND_X + FOND_E + 0.0004), (0.0181, FOND_X + FOND_E + 0.0004)], 22, "X", cx)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context="FACES")
        orienter(bm, (1, 0, 0))
        if s < 0:
            miroir(bm)
        o = objet(col, "Lueur_Bague_" + cote, bm, "Aqua", 40)
        o["groupe"] = "Lueur_Corps"
        # eau : une calotte par niveau (0 balle ... 6 balles), toutes centrées sur le réservoir
        for niv in range(NIVEAUX):
            h = (2 * REMPLISSAGE[niv] - 1) * EAU_R
            bm = bm_calotte(EAU_R, h)
            bm.transform(Matrix.Translation(c))
            o = objet(col, "Eau_%s_%d" % (cote, niv), bm, "Eau", 50)
            o["groupe"] = o.name
            o["niveau"] = niv
            o.hide_viewport = o.hide_render = (niv != 4)
        # bulles
        for i, (az, bz, br) in enumerate(BULLES):
            bm = bm_boule(br)
            z = bz * BULLE_D
            r = math.sqrt(BULLE_D ** 2 - z ** 2)
            bm.transform(Matrix.Translation(c + Vector((s * r * math.cos(math.radians(az)), r * math.sin(math.radians(az)), z))))
            o = objet(col, "Bulle_%s_%d" % (cote, i + 1), bm, "Mousse", 80)
            o["groupe"] = o.name
        # éclat de lumière sur le verre (reflet cartoon, en haut vers l'arrière)
        bm = bmesh.new()
        Re = RES_R + 0.00015
        grille = []
        for i in range(7):
            lat = math.radians(38 + 20 * i / 6)       # depuis l'axe X (pôle = vers l'extérieur)
            rang = []
            for j in range(3):
                lon = math.radians(52 + 13 * j / 2)   # autour de l'axe X, 90° = haut
                larg = math.sin(math.pi * (i + 0.5) / 7)
                lon = math.radians(58.5) + (lon - math.radians(58.5)) * larg
                rang.append(bm.verts.new((Re * math.cos(lat), Re * math.sin(lat) * math.cos(lon), Re * math.sin(lat) * math.sin(lon))))
            grille.append(rang)
        for i in range(6):
            for j in range(2):
                bm.faces.new((grille[i][j], grille[i][j + 1], grille[i + 1][j + 1], grille[i + 1][j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            if f.normal.dot(f.calc_center_median()) < 0:
                f.normal_flip()
        if s < 0:
            miroir(bm)
        bm.transform(Matrix.Translation(c))
        o = objet(col, "Eclat_Verre_" + cote, bm, "Eclat", 80)
        o["groupe"] = "Eclat_Verre"


def berceaux(col_outils, corps):
    """Creuse dans le bas du corps le logement sphérique des deux réservoirs, à paroi sombre : la boule de verre
    est posée dans un berceau net au lieu de traverser l'épaule du canon (on voyait du bleu DANS le verre)."""
    for vieux in [o for o in col_outils.objects if o.get("wg_coupeur")]:
        bpy.data.objects.remove(vieux, do_unlink=True)
    for cote, s in (("G", 1), ("D", -1)):
        bm = bm_boule(RES_R - 0.0003, 20, 10)
        bm.transform(Matrix.Translation(Vector((RES_C.x * s, RES_C.y, RES_C.z))))
        coupeur = objet(col_outils, "WG_Coupe_Berceau_" + cote, bm, "Cuve", 80)
        coupeur["wg_coupeur"] = True
        coupeur.display_type = "WIRE"
        coupeur.hide_render = True
        for cible in corps:
            m = cible.modifiers.new("Berceau_" + cote, "BOOLEAN")
            m.operation = "DIFFERENCE"
            m.object = coupeur
            m.solver = "EXACT"
            try:
                m.material_mode = "TRANSFER"
            except Exception:
                pass
            # avant le biseau (le bord du logement est adouci avec le reste), après le lissage de la crosse
            i = len(cible.modifiers) - 1
            cible_i = next((k for k, x in enumerate(cible.modifiers) if x.type in ("BEVEL", "WEIGHTED_NORMAL")), i)
            if cible_i < i:
                cible.modifiers.move(i, cible_i)


# ---------------------------------------------------------------- tambour à 6 capsules d'eau (dans la cage)
TAMB_Z = 0.0455
TAMB_Y0, TAMB_Y1 = 0.0182, 0.0576


def tambour(col):
    y0, y1 = TAMB_Y0, TAMB_Y1
    c = Vector((0, 0, TAMB_Z))
    bm = bm_tour([(0.0, y0), (0.0116, y0), (0.0123, y0 + 0.0007), (0.0123, y0 + 0.0027), (0.0062, y0 + 0.0031),
                  (0.0062, y1 - 0.0031), (0.0123, y1 - 0.0027), (0.0123, y1 - 0.0007), (0.0116, y1), (0.0, y1)], 18, "Y", c)
    o = objet(col, "Tambour", bm, "Blanc", 35, 0.0002, 1)
    o.data.materials.append(MAT["Sombre"])
    for p in o.data.polygons:
        if y0 + 0.0029 < p.center.y < y1 - 0.0029:
            p.material_index = 1
    o["groupe"] = "Tambour"
    for i in range(6):
        a = math.radians(90 + 60 * i)
        ctr = (0.0090 * math.cos(a), TAMB_Z + 0.0090 * math.sin(a))
        bm = bm_cyl(0.0030, y0 + 0.0030, y1 - 0.0030, 10, ctr, bouche0=False, bouche1=False)
        o = objet(col, "Capsule_%d" % (i + 1), bm, "Capsule", 80)
        o["groupe"] = o.name


# ---------------------------------------------------------------- pompe sous le canon
POMPE_Y0, POMPE_Y1 = -0.1300, -0.0900
TUBE_ZC, TUBE_R = 0.0191, 0.0094


def bm_u(r_int, r_ext, zc, zhaut, y0, y1, seg=8):
    """Manchon en U (demi-rond en bas, flancs droits) extrudé le long de Y."""
    def chemin(r):
        pts = [(-r, zhaut)]
        for i in range(seg + 1):
            a = math.pi + math.pi * i / seg
            pts.append((r * math.cos(a), zc + r * math.sin(a)))
        pts.append((r, zhaut))
        return pts
    ext, inte = chemin(r_ext), chemin(r_int)
    bm = bmesh.new()
    n = len(ext)
    V = {}
    for nom, pts in (("e", ext), ("i", inte)):
        for y in (y0, y1):
            V[(nom, y)] = [bm.verts.new((x, y, z)) for x, z in pts]
    for k in range(n - 1):
        bm.faces.new((V[("e", y0)][k], V[("e", y0)][k + 1], V[("e", y1)][k + 1], V[("e", y1)][k]))
        bm.faces.new((V[("i", y0)][k], V[("i", y1)][k], V[("i", y1)][k + 1], V[("i", y0)][k + 1]))
        for y in (y0, y1):
            bm.faces.new((V[("e", y)][k], V[("i", y)][k], V[("i", y)][k + 1], V[("e", y)][k + 1]))
    for k in (0, n - 1):
        bm.faces.new((V[("e", y0)][k], V[("e", y1)][k], V[("i", y1)][k], V[("i", y0)][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def pompe(col):
    bm = bm_u(TUBE_R + 0.0002, TUBE_R + 0.0019, TUBE_ZC, 0.0302, POMPE_Y0, POMPE_Y1)
    for k in range(3):     # 3 nervures de prise
        y = POMPE_Y0 + 0.0060 + k * 0.0120
        b2 = bm_u(TUBE_R + 0.0010, TUBE_R + 0.0029, TUBE_ZC, 0.0296, y, y + 0.0034)
        me = bpy.data.meshes.new("tmp")
        b2.to_mesh(me)
        b2.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    o = objet(col, "Pompe", bm, "Corail", 35, 0.0003, 1)
    o["groupe"] = "Pompe"


# ---------------------------------------------------------------- buse (bout du canon haut)
def buse(col, info):
    mn, mx = info["BoucheHaut"]
    zc = (mn.z + mx.z) / 2
    y_face = mn.y                        # face avant de la bague corail
    c = Vector((0, 0, zc))
    # fond sombre + embout blanc percé
    bm = bm_tour([(0.0, y_face + 0.0030), (0.0082, y_face + 0.0030), (0.0082, y_face + 0.0004)], 20, "Y", c)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4 and f.calc_center_median().y < y_face + 0.001], context="FACES")
    bm.normal_update()
    if sum(f.normal.y for f in bm.faces if abs(f.normal.y) > 0.9) > 0:   # le fond doit regarder vers l'avant
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    o = objet(col, "Buse_Fond", bm, "Sombre", 40)
    o["groupe"] = "Corps_Haut"
    bm = bm_tour([(0.0048, y_face + 0.0030), (0.0040, y_face - 0.0016), (0.0030, y_face - 0.0026), (0.0013, y_face - 0.0026),
                  (0.0013, y_face + 0.0010), (0.0, y_face + 0.0010)], 16, "Y", c)
    o = objet(col, "Buse_Embout", bm, "Blanc", 40)
    o["groupe"] = "Corps_Haut"
    info["Bout"] = Vector((0, y_face - 0.0026, zc))


# ---------------------------------------------------------------- repères pour le jeu
PRISE = Vector((0, 0.0660, 0.0000))


def reperes(col, info):
    rep = materiau("Repere", (255, 0, 255), 0.5)
    pts = {
        "Bout": info["Bout"],
        "Prise": PRISE,
        "Haut": PRISE + Vector((0, 0, 0.05)),
        "Centre": Vector((0, (TAMB_Y0 + TAMB_Y1) / 2, TAMB_Z)),
        "Visee": Vector((0, 0.03, 0.0880)),
    }
    for nom, p in pts.items():
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.002, matrix=Matrix.Translation(p))
        o = objet(col, "Marqueur_" + nom, bm, rep, 180)
        o.hide_render = True
        o.display_type = "WIRE"
        o["groupe"] = o.name
    info["Prise"] = PRISE


if __name__ == "__main__":
    sc, cols, info = construire()
    for k_, v_ in info.items():      # mesures utiles (boîtes des pièces d'origine, repères, échelle)
        print(k_, v_)
