# -*- coding: utf-8 -*-
# ICÔNES DU LOBBY de SixShot Revolvers (Agent B2, 2026-12-11) : rangs du mode classé, pièce + packs de pièces,
# passe de combat, boutique, cadeaux de connexion, modes de jeu. Toutes en PNG 512 x 512, fond transparent.
#
# Méthode (une seule recette pour toute la famille) :
#  1. chaque icône est un petit modèle 3D fait par script (profils extrudés + biseaux, cylindres, sphères) ;
#  2. rendu Cycles avec UN SEUL shader « toon » maison (groupe de nœuds « Toon ») : la couleur dépend de l'angle
#     entre la normale (repère caméra) et une lumière fixe en haut à gauche de l'écran -> ombre / base / clair /
#     éclat en aplats nets, sans lampe ni bruit : toutes les icônes sont éclairées pareil ;
#  3. 2e rendu « identifiants » (chaque objet/matière = une couleur) pour tracer les traits intérieurs ;
#  4. retouche numpy : traits intérieurs foncés, CONTOUR SOMBRE épais autour de la silhouette (lisible à 64 px sur
#     fond clair ou sombre), lueurs / rayons / étincelles dessinés en 2D, réduction 1024 -> 512 (bords lisses).
#  Aucun texte dans les images (le jeu écrit les noms, les I / II / III et le « 2X »).
#
# Lancer (headless, chemins absolus) :
#   "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup -P <dossier>\icones.py -- <dossier_sortie> [noms ...]
# Sans nom : toutes les icônes + planche.png. Avec des noms (ex. piece rang_GOLD) : seulement celles-là (+ planche).
import bpy, bmesh, math, os, sys, random, struct, zlib, tempfile, time
import numpy as np
from mathutils import Vector, Matrix, Euler
from bpy_extras.object_utils import world_to_camera_view

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = os.path.abspath(ARGS[0]) if ARGS else os.path.dirname(os.path.abspath(__file__))
CHOIX = ARGS[1:]
TRAVAIL = os.path.join(tempfile.gettempdir(), "sixshot_icones_travail")
os.makedirs(SORTIE, exist_ok=True)
os.makedirs(TRAVAIL, exist_ok=True)

TAILLE = 512            # taille finale
SUR = 2                 # rendu en 1024 puis réduction
RES = TAILLE * SUR
CONTOUR = 12.0          # épaisseur du contour sombre extérieur (px à 512)
TRAIT = 1.15            # demi-épaisseur des traits intérieurs (px à 512)
ENCRE = (30, 22, 34)    # couleur du contour (presque noir, un peu violacé : même encre pour toute la famille)
LUMIERE = Vector((-0.45, 0.60, 0.66)).normalized()   # lumière fixe dans le repère de la caméra (haut gauche, vers nous)

# ----------------------------------------------------------------------------------------------------------------
# Couleurs
# ----------------------------------------------------------------------------------------------------------------
def _lin(v):
    v = v / 255.0
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4

def LIN(c):
    return (_lin(c[0]), _lin(c[1]), _lin(c[2]), 1.0)

def melange(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

# palette commune
OR = (255, 200, 48);      OR_OMBRE = (214, 112, 22);  OR_CLAIR = (255, 228, 120); OR_ECLAT = (255, 250, 214)
TRANCHE = (206, 104, 24); TRANCHE_OMBRE = (140, 58, 12)
ROUGE = (255, 46, 86);    VIOLET = (165, 90, 245);    BLEU = (70, 140, 255);      VERT = (80, 195, 110)

# ----------------------------------------------------------------------------------------------------------------
# Scène, rendu
# ----------------------------------------------------------------------------------------------------------------
sc = bpy.context.scene

def regler_rendu():
    try:
        sc.render.engine = 'CYCLES'
    except TypeError as e:
        print("moteur ?", e)
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type in ('OPTIX',)
        sc.cycles.device = 'GPU'
    except Exception as e:
        print("GPU indisponible, CPU :", e)
    sc.cycles.use_denoising = False
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = 4
    sc.render.film_transparent = True
    sc.render.dither_intensity = 0.0
    sc.render.resolution_x = RES
    sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '8'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0
    sc.view_settings.gamma = 1
    if sc.world is None:
        sc.world = bpy.data.worlds.new("Monde")
    sc.world.use_nodes = True
    fond = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    fond.inputs[1].default_value = 0.0

_ids = {"obj": 0, "mat": 0}

def scene_neuve():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.curves):
        for d in list(coll):
            coll.remove(d)
    for im in list(bpy.data.images):
        if im.users == 0:
            bpy.data.images.remove(im)
    _ids["obj"] = 0
    _ids["mat"] = 0

# ----------------------------------------------------------------------------------------------------------------
# Le shader « Toon » (groupe de nœuds partagé par toutes les matières)
# ----------------------------------------------------------------------------------------------------------------
def groupe_toon():
    g = bpy.data.node_groups.get("Toon")
    if g:
        return g
    g = bpy.data.node_groups.new("Toon", "ShaderNodeTree")
    itf = g.interface
    def entree(nom, typ, defaut):
        s = itf.new_socket(nom, in_out='INPUT', socket_type=typ)
        s.default_value = defaut
    entree("Couleur", "NodeSocketColor", (0.8, 0.8, 0.8, 1))
    entree("OmbreMul", "NodeSocketColor", (0.5, 0.5, 0.5, 1))
    entree("ClairCol", "NodeSocketColor", (1, 1, 1, 1))
    entree("ClairAmt", "NodeSocketFloat", 1.0)
    entree("EclatCol", "NodeSocketColor", (1, 1, 1, 1))
    entree("EclatAmt", "NodeSocketFloat", 1.0)
    for nom, v in (("O0", 0.70), ("O1", 0.75), ("C0", 0.875), ("C1", 0.895), ("E0", 0.95), ("E1", 0.97),
                   ("Degrade", 0.0), ("Ident", 0.0)):
        entree(nom, "NodeSocketFloat", v)
    itf.new_socket("Shader", in_out='OUTPUT', socket_type='NodeSocketShader')
    N, Lk = g.nodes, g.links
    gi = N.new("NodeGroupInput")
    go = N.new("NodeGroupOutput")
    geo = N.new("ShaderNodeNewGeometry")
    # la lumière est donnée en repère MONDE (calculée depuis la caméra de l'icône : voir regler_lumiere)
    lum = N.new("ShaderNodeCombineXYZ")
    lum.name = "LUM"
    dot = N.new("ShaderNodeVectorMath")
    dot.operation = 'DOT_PRODUCT'
    Lk.new(geo.outputs["Normal"], dot.inputs[0])
    Lk.new(lum.outputs[0], dot.inputs[1])
    t = N.new("ShaderNodeMapRange")
    t.inputs[1].default_value = -1.0
    t.inputs[2].default_value = 1.0
    Lk.new(dot.outputs["Value"], t.inputs[0])

    def palier(a, b):
        m = N.new("ShaderNodeMapRange")
        m.interpolation_type = 'SMOOTHSTEP'
        m.clamp = True
        Lk.new(t.outputs[0], m.inputs[0])
        Lk.new(gi.outputs[a], m.inputs[1])
        Lk.new(gi.outputs[b], m.inputs[2])
        return m.outputs[0]

    def mix(fac, a, b, blend='MIX'):
        m = N.new("ShaderNodeMix")
        m.data_type = 'RGBA'
        m.blend_type = blend
        if isinstance(fac, float):
            m.inputs[0].default_value = fac
        else:
            Lk.new(fac, m.inputs[0])
        Lk.new(a, m.inputs[6])
        Lk.new(b, m.inputs[7])
        return m.outputs[2]

    coul = gi.outputs["Couleur"]
    ombre = mix(1.0, coul, gi.outputs["OmbreMul"], 'MULTIPLY')
    clair_m = N.new("ShaderNodeMix"); clair_m.data_type = 'RGBA'
    Lk.new(gi.outputs["ClairAmt"], clair_m.inputs[0]); Lk.new(coul, clair_m.inputs[6]); Lk.new(gi.outputs["ClairCol"], clair_m.inputs[7])
    eclat_m = N.new("ShaderNodeMix"); eclat_m.data_type = 'RGBA'
    Lk.new(gi.outputs["EclatAmt"], eclat_m.inputs[0]); Lk.new(coul, eclat_m.inputs[6]); Lk.new(gi.outputs["EclatCol"], eclat_m.inputs[7])
    c = mix(palier("O0", "O1"), ombre, coul)
    c = mix(palier("C0", "C1"), c, clair_m.outputs[2])
    c = mix(palier("E0", "E1"), c, eclat_m.outputs[2])
    # léger dégradé écran (haut gauche plus clair) pour les aplats
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    Lk.new(tc.outputs["Window"], sep.inputs[0])
    d = N.new("ShaderNodeMath"); d.operation = 'SUBTRACT'
    Lk.new(sep.outputs[1], d.inputs[0]); Lk.new(sep.outputs[0], d.inputs[1])
    d2 = N.new("ShaderNodeMath"); d2.operation = 'MULTIPLY_ADD'
    Lk.new(d.outputs[0], d2.inputs[0]); Lk.new(gi.outputs["Degrade"], d2.inputs[1]); d2.inputs[2].default_value = 1.0
    c = mix(1.0, c, d2.outputs[0], 'MULTIPLY')
    em = N.new("ShaderNodeEmission")
    Lk.new(c, em.inputs[0])
    # mode « identifiants » : R/B = numéro d'objet, G = numéro de matière
    oi = N.new("ShaderNodeObjectInfo")
    r = N.new("ShaderNodeMath"); r.operation = 'MODULO'
    Lk.new(oi.outputs["Object Index"], r.inputs[0]); r.inputs[1].default_value = 16
    r2 = N.new("ShaderNodeMath"); r2.operation = 'DIVIDE'; Lk.new(r.outputs[0], r2.inputs[0]); r2.inputs[1].default_value = 16
    b = N.new("ShaderNodeMath"); b.operation = 'DIVIDE'; Lk.new(oi.outputs["Object Index"], b.inputs[0]); b.inputs[1].default_value = 16
    b2 = N.new("ShaderNodeMath"); b2.operation = 'FLOOR'; Lk.new(b.outputs[0], b2.inputs[0])
    b3 = N.new("ShaderNodeMath"); b3.operation = 'DIVIDE'; Lk.new(b2.outputs[0], b3.inputs[0]); b3.inputs[1].default_value = 16
    gch = N.new("ShaderNodeMath"); gch.operation = 'DIVIDE'; Lk.new(gi.outputs["Ident"], gch.inputs[0]); gch.inputs[1].default_value = 16
    cc = N.new("ShaderNodeCombineColor")
    Lk.new(r2.outputs[0], cc.inputs[0]); Lk.new(gch.outputs[0], cc.inputs[1]); Lk.new(b3.outputs[0], cc.inputs[2])
    em2 = N.new("ShaderNodeEmission")
    Lk.new(cc.outputs[0], em2.inputs[0])
    mode = N.new("ShaderNodeValue")
    mode.name = "MODE"
    mode.outputs[0].default_value = 0.0
    ms = N.new("ShaderNodeMixShader")
    Lk.new(mode.outputs[0], ms.inputs[0])
    Lk.new(em.outputs[0], ms.inputs[1])
    Lk.new(em2.outputs[0], ms.inputs[2])
    Lk.new(ms.outputs[0], go.inputs[0])
    return g

SANS_TRAIT = 15

def mat(nom, base, ombre=None, clair=None, eclat=None, degrade=0.10, seuils=None, image=None, rayon_img=1.0,
        trait=True, clair_amt=1.0, eclat_amt=1.0):
    """Matière toon. base/ombre/clair/eclat en sRGB 0-255. image = chemin d'une texture plaquée en coordonnées
    objet sur le plan XY (disque de rayon rayon_img)."""
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    grp = nt.nodes.new("ShaderNodeGroup")
    grp.node_tree = groupe_toon()
    nt.links.new(grp.outputs[0], out.inputs[0])
    if ombre is None:
        ombre = tuple(v * 0.58 for v in base)
    if clair is None:
        clair = melange(base, (255, 255, 255), 0.28)
    if eclat is None:
        eclat = melange(base, (255, 255, 255), 0.75)
    bl = LIN(base)
    ol = LIN(ombre)
    grp.inputs["Couleur"].default_value = bl
    grp.inputs["OmbreMul"].default_value = tuple(min(2.0, ol[i] / max(bl[i], 1e-4)) for i in range(3)) + (1.0,)
    grp.inputs["ClairCol"].default_value = LIN(clair)
    grp.inputs["EclatCol"].default_value = LIN(eclat)
    grp.inputs["ClairAmt"].default_value = clair_amt
    grp.inputs["EclatAmt"].default_value = eclat_amt
    grp.inputs["Degrade"].default_value = degrade
    if seuils:
        for k, v in seuils.items():
            grp.inputs[k].default_value = v
    if trait:
        _ids["mat"] = _ids["mat"] % 14 + 1
        grp.inputs["Ident"].default_value = _ids["mat"]
    else:
        grp.inputs["Ident"].default_value = SANS_TRAIT
    if image:
        im = bpy.data.images.load(image, check_existing=True)
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = im
        tex.extension = 'EXTEND'
        tco = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Location"].default_value = (0.5, 0.5, 0)
        mp.inputs["Scale"].default_value = (0.5 / rayon_img, 0.5 / rayon_img, 1)
        nt.links.new(tco.outputs["Object"], mp.inputs[0])
        nt.links.new(mp.outputs[0], tex.inputs[0])
        nt.links.new(tex.outputs[0], grp.inputs["Couleur"])
        # avec une texture, l'ombre multiplie la texture par une teinte (OmbreMul tel que réglé ci-dessus : ombre/base)
    return m

def mode_id(actif):
    groupe_toon().nodes["MODE"].outputs[0].default_value = 1.0 if actif else 0.0

# ----------------------------------------------------------------------------------------------------------------
# Géométrie
# ----------------------------------------------------------------------------------------------------------------
def objet(nom, bm, mats, lisse=True, angle=35, biseau=None, seg=3, mat_biseau=-1, loc=(0, 0, 0), rot=(0, 0, 0),
          echelle=(1, 1, 1)):
    bm.normal_update()
    if lisse:
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2:
                try:
                    if e.calc_face_angle() > math.radians(angle):
                        e.smooth = False
                except ValueError:
                    pass
    else:
        for f in bm.faces:
            f.smooth = False
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    sc.collection.objects.link(o)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    _ids["obj"] += 1
    o.pass_index = _ids["obj"]
    if biseau:
        md = o.modifiers.new("Biseau", 'BEVEL')
        md.width = biseau
        md.segments = seg
        md.limit_method = 'ANGLE'
        md.angle_limit = math.radians(angle)
        md.harden_normals = lisse
        md.material = mat_biseau
        md.profile = 0.5
        md.miter_outer = 'MITER_ARC'
    o.location = loc
    o.rotation_euler = rot
    o.scale = echelle
    return o

def aire(pts):
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))

def ccw(pts):
    return list(pts) if aire(pts) > 0 else list(reversed(pts))

def nettoyer(pts, eps=1e-5):
    out = []
    for p in pts:
        if not out or (abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps):
            out.append((p[0], p[1]))
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) < eps and abs(out[0][1] - out[-1][1]) < eps:
        out.pop()
    return out

def bm_prisme(pts, z0, z1, bm=None, mat_cote=None, mat_dessus=None):
    """Profil 2D (x, y) extrudé de z0 à z1."""
    pts = ccw(nettoyer(pts))
    bm = bm or bmesh.new()
    bas = [bm.verts.new((x, y, z0)) for x, y in pts]
    haut = [bm.verts.new((x, y, z1)) for x, y in pts]
    n = len(pts)
    fh = bm.faces.new(haut)
    fb = bm.faces.new(list(reversed(bas)))
    cotes = []
    for i in range(n):
        j = (i + 1) % n
        cotes.append(bm.faces.new((bas[i], bas[j], haut[j], haut[i])))
    if mat_dessus is not None:
        fh.material_index = mat_dessus
        fb.material_index = mat_dessus
    if mat_cote is not None:
        for f in cotes:
            f.material_index = mat_cote
    return bm

def bm_anneau(ext, intr, z0, z1, bm=None):
    """Anneau entre deux profils de même nombre de points (intr = décalage de ext)."""
    bm = bm or bmesh.new()
    n = len(ext)
    eb = [bm.verts.new((x, y, z0)) for x, y in ext]
    eh = [bm.verts.new((x, y, z1)) for x, y in ext]
    ib = [bm.verts.new((x, y, z0)) for x, y in intr]
    ih = [bm.verts.new((x, y, z1)) for x, y in intr]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((eh[i], eh[j], ih[j], ih[i]))      # dessus
        bm.faces.new((ib[i], ib[j], eb[j], eb[i]))      # dessous
        bm.faces.new((eb[i], eb[j], eh[j], eh[i]))      # flanc extérieur
        bm.faces.new((ih[i], ih[j], ib[j], ib[i]))      # flanc intérieur
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def decaler(pts, d, mini=0.3):
    """Décalage d'un polygone CCW (d > 0 vers l'extérieur), coins en onglet."""
    pts = ccw(nettoyer(pts))
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e1 = (p1 - p0).normalized()
        e2 = (p2 - p1).normalized()
        n1 = Vector((e1.y, -e1.x))
        n2 = Vector((e2.y, -e2.x))
        m = (n1 + n2)
        if m.length < 1e-6:
            m = n1
        m.normalize()
        k = d / max(m.dot(n1), mini)
        q = p1 + m * k
        out.append((q.x, q.y))
    return out

def bez2(a, b, c, n):
    return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0],
             (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1]) for t in (i / n for i in range(n + 1))]

def bez3(a, b, c, d, n):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u ** 3 * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t ** 3 * d[0],
                    u ** 3 * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t ** 3 * d[1]))
    return out

def cercle(r, n=64, cx=0.0, cy=0.0, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]

def tourner2(pts, ang, cx=0.0, cy=0.0):
    c, s = math.cos(ang), math.sin(ang)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]

def miroir_x(pts):
    return [(-x, y) for x, y in reversed(pts)]

def prisme(nom, pts, z0, z1, m, biseau=0.04, seg=3, lisse=True, angle=35, **kw):
    return objet(nom, bm_prisme(pts, z0, z1), m, lisse=lisse, biseau=biseau, seg=seg, angle=angle, **kw)

def cylindre(nom, r, h, mats, n=64, biseau=0.04, seg=3, loc=(0, 0, 0), rot=(0, 0, 0), mat_biseau=0, r2=None):
    """Cylindre d'axe Z centré à l'origine ; matière 0 = faces des bouts, 1 = flanc (si 2 matières)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if isinstance(mats, (list, tuple)) and len(mats) > 1:
        for f in bm.faces:
            f.material_index = 0 if abs(f.normal.z) > 0.9 else 1
    return objet(nom, bm, mats, lisse=True, angle=30, biseau=biseau, seg=seg, mat_biseau=mat_biseau, loc=loc, rot=rot)

def sphere(nom, r, m, loc=(0, 0, 0), echelle=(1, 1, 1), n=32):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n // 2, radius=r)
    return objet(nom, bm, m, lisse=True, angle=89, loc=loc, echelle=echelle)

def boite(nom, dx, dy, dz, m, biseau=0.04, seg=3, loc=(0, 0, 0), rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= dx
        v.co.y *= dy
        v.co.z *= dz
    return objet(nom, bm, m, lisse=True, angle=35, biseau=biseau, seg=seg, loc=loc, rot=rot)

def etoile_facettes(nom, n, r_ext, r_int, z0, z1, pic, m, a0=math.pi / 2, boules=None, m_boule=None):
    """Étoile pyramidale (facettes nettes : une claire, une sombre par branche), pointes éventuellement boulées."""
    bm = bmesh.new()
    pts = []
    for i in range(2 * n):
        r = r_ext if i % 2 == 0 else r_int
        a = a0 + math.pi * i / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    bas = [bm.verts.new((x, y, z0)) for x, y in pts]
    haut = [bm.verts.new((x, y, z1)) for x, y in pts]
    c = bm.verts.new((0, 0, z1 + pic))
    k = len(pts)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((haut[i], haut[j], c))
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bm.faces.new(list(reversed(bas)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = objet(nom, bm, m, lisse=False)
    objs = [o]
    if boules:
        for i in range(n):
            a = a0 + 2 * math.pi * i / n
            objs.append(sphere(nom + "_boule%d" % i, boules, m_boule or m,
                               loc=((r_ext + boules * 0.35) * math.cos(a), (r_ext + boules * 0.35) * math.sin(a), z1 + 0.02)))
    return objs

# ----------------------------------------------------------------------------------------------------------------
# Caméra et cadrage automatique
# ----------------------------------------------------------------------------------------------------------------
def camera(ortho=False, echelle=5.0, pos=(0, 0, 20), cible=(0, 0, 0), focale=50):
    cd = bpy.data.cameras.new("Cam")
    cd.sensor_fit = 'HORIZONTAL'
    if ortho:
        cd.type = 'ORTHO'
        cd.ortho_scale = echelle
    else:
        cd.lens = focale
    cd.clip_start = 0.05
    cd.clip_end = 500
    cam = bpy.data.objects.new("Cam", cd)
    sc.collection.objects.link(cam)
    cam.location = pos
    d = Vector(cible) - Vector(pos)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam
    # même éclairage pour toutes les icônes : la lumière suit la caméra (haut gauche de l'écran, vers nous)
    lm = cam.rotation_euler.to_matrix() @ LUMIERE
    lum = groupe_toon().nodes["LUM"]
    for i in range(3):
        lum.inputs[i].default_value = lm[i]
    return cam

def points_projetes(cam):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    us, vs = [], []
    for o in sc.objects:
        if o.type != 'MESH':
            continue
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        mw = oe.matrix_world
        for v in me.vertices:
            p = world_to_camera_view(sc, cam, mw @ v.co)
            us.append(p.x)
            vs.append(p.y)
        oe.to_mesh_clear()
    return np.array(us), np.array(vs)

def cadrer(cam, boite=(0.06, 0.06, 0.94, 0.94)):
    """Ajuste le zoom et le décalage pour que tout tienne dans la boîte (x0, y0, x1, y1), fractions de l'image,
    y vers le bas."""
    cd = cam.data
    for _ in range(3):
        cd.shift_x = cd.shift_y = 0
        bpy.context.view_layer.update()
        u, v = points_projetes(cam)
        w, h = u.max() - u.min(), v.max() - v.min()
        bw, bh = boite[2] - boite[0], boite[3] - boite[1]
        k = min(bw / w, bh / h)
        if cd.type == 'ORTHO':
            cd.ortho_scale /= k
        else:
            cd.lens *= k
    cd.shift_x = cd.shift_y = 0
    bpy.context.view_layer.update()
    u, v = points_projetes(cam)
    cu, cv = (u.max() + u.min()) / 2, (v.max() + v.min()) / 2
    tu = (boite[0] + boite[2]) / 2
    tv = 1 - (boite[1] + boite[3]) / 2
    cd.shift_x = cu - tu
    cd.shift_y = cv - tv
    bpy.context.view_layer.update()

def projeter(cam, p):
    """Point 3D -> pixel (x, y) dans l'image finale 512 (y vers le bas)."""
    bpy.context.view_layer.update()
    q = world_to_camera_view(sc, cam, Vector(p))
    return (q.x * TAILLE, (1 - q.y) * TAILLE)

# ----------------------------------------------------------------------------------------------------------------
# Images (numpy) : lecture, écriture, distance, contour, effets
# ----------------------------------------------------------------------------------------------------------------
def ecrire_png(chemin, tab):
    tab = np.ascontiguousarray(np.clip(tab, 0, 255).astype(np.uint8))
    h, w, c = tab.shape
    brut = b"".join(b"\x00" + tab[y].tobytes() for y in range(h))
    def bloc(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    typ = 6 if c == 4 else 2
    with open(chemin, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloc(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, typ, 0, 0, 0))
                + bloc(b"IDAT", zlib.compress(brut, 9)) + bloc(b"IEND", b""))

def lire_png(chemin):
    im = bpy.data.images.load(chemin, check_existing=False)
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()

def distance(masque, rmax):
    """Distance euclidienne (px) de chaque pixel au pixel True le plus proche (exacte jusqu'à rmax)."""
    H, W = masque.shape
    idx = np.arange(W, dtype=np.float32)[None, :].repeat(H, 0)
    g = np.where(masque, idx, -1e6)
    gauche = np.maximum.accumulate(g, axis=1)
    d = np.where(masque, idx, 1e6)
    droite = np.minimum.accumulate(d[:, ::-1], axis=1)[:, ::-1]
    dx = np.minimum(idx - gauche, droite - idx)
    cap = rmax + 2
    dx = np.minimum(dx, cap)
    dx2 = dx * dx
    best = dx2.copy()
    for dy in range(1, int(math.ceil(cap)) + 1):
        dd = dy * dy
        np.minimum(best[dy:], dx2[:-dy] + dd, out=best[dy:])
        np.minimum(best[:-dy], dx2[dy:] + dd, out=best[:-dy])
    return np.sqrt(best)

def sur(haut_rgb, haut_a, bas_rgb, bas_a):
    a = haut_a + bas_a * (1 - haut_a)
    rgb = (haut_rgb * haut_a[..., None] + bas_rgb * (bas_a * (1 - haut_a))[..., None]) / np.maximum(a, 1e-6)[..., None]
    return rgb, a

YY, XX = np.mgrid[0:RES, 0:RES].astype(np.float32)
XX += 0.5
YY += 0.5

class Calque:
    """Calque RGBA (0-255, alpha 0-1) en 1024, pour les effets 2D."""
    def __init__(self):
        self.rgb = np.zeros((RES, RES, 3), np.float32)
        self.a = np.zeros((RES, RES), np.float32)
    def peindre(self, alpha, coul):
        rgb = np.broadcast_to(np.array(coul, np.float32), self.rgb.shape)
        self.rgb, self.a = sur(rgb, np.clip(alpha, 0, 1), self.rgb, self.a)

def lueur(calque, cx, cy, r, coul, force=0.8, expo=2.0):
    """Halo rond doux (centre en px 512)."""
    d = np.hypot(XX - cx * SUR, YY - cy * SUR) / (r * SUR)
    calque.peindre(force * np.clip(1 - d, 0, 1) ** expo, coul)

def rayons(calque, cx, cy, r, coul, n=12, force=0.55, largeur=0.35, a0=0.0, r0=0.0):
    """Rayons en éventail (faisceaux nets qui s'effacent vers l'extérieur)."""
    dx, dy = XX - cx * SUR, YY - cy * SUR
    d = np.hypot(dx, dy) / (r * SUR)
    ang = np.arctan2(dy, dx) - a0
    f = (np.cos(ang * n) * 0.5 + 0.5)
    bord = np.clip((f - (1 - largeur)) / 0.04, 0, 1)
    calque.peindre(force * bord * np.clip(1 - d, 0, 1) ** 1.3 * np.clip((d - r0) / 0.08, 0, 1), coul)

def etincelle_masque(cx, cy, r, fin=0.5):
    """Étincelle à 4 branches (astroïde) : masque doux, centre en px 512, rayon en px 512."""
    dx = np.abs(XX - cx * SUR) / (r * SUR)
    dy = np.abs(YY - cy * SUR) / (r * SUR)
    s = np.sqrt(dx) ** (1 / fin) + np.sqrt(dy) ** (1 / fin) if fin != 0.5 else np.sqrt(dx) + np.sqrt(dy)
    largeur = 1.6 / (r * SUR)
    return np.clip((1 - s) / largeur + 0.5, 0, 1)

def etincelle(calque, cx, cy, r, coul=(255, 255, 255), coeur=(255, 244, 170), contour=True):
    m = etincelle_masque(cx, cy, r)
    if contour:
        ep = max(2.2, r * 0.12) * SUR
        dist = distance(m > 0.5, ep + 1)
        calque.peindre(np.clip(ep + 0.5 - dist, 0, 1), ENCRE)
    calque.peindre(m, coul)
    calque.peindre(etincelle_masque(cx, cy, r * 0.45) * 0.9, coeur)

def finaliser(nom, dessous=None, dessus=None, contour=CONTOUR):
    """Assemble : effets dessous (lueurs) < contour sombre < rendu + traits intérieurs < effets dessus."""
    C = lire_png(os.path.join(TRAVAIL, nom + "_c.png"))
    I = lire_png(os.path.join(TRAVAIL, nom + "_id.png"))
    rgb = C[..., :3] * 255.0
    a = C[..., 3]
    # traits intérieurs : là où l'identifiant (objet, matière) change
    cle = np.round(I[..., 0] * 255).astype(np.int32) * 65536 + np.round(I[..., 1] * 255).astype(np.int32) * 256 + np.round(I[..., 2] * 255).astype(np.int32)
    plein = I[..., 3] > 0.5
    g_sans = int(round((((SANS_TRAIT / 16) ** (1 / 2.4)) * 1.055 - 0.055) * 255))
    sans = np.abs(np.round(I[..., 1] * 255) - g_sans) <= 1
    bord = np.zeros(cle.shape, bool)
    for ax in (0, 1):
        if ax == 1:
            dif = (cle[:, 1:] != cle[:, :-1]) & plein[:, 1:] & plein[:, :-1] & ~sans[:, 1:] & ~sans[:, :-1]
            bord[:, 1:] |= dif
            bord[:, :-1] |= dif
        else:
            dif = (cle[1:] != cle[:-1]) & plein[1:] & plein[:-1] & ~sans[1:] & ~sans[:-1]
            bord[1:] |= dif
            bord[:-1] |= dif
    t = TRAIT * SUR
    la = np.clip(t + 0.5 - distance(bord, t + 1), 0, 1) * (a > 0.02)
    trait = rgb * 0.30 + np.array(ENCRE, np.float32) * 0.25
    rgb = rgb * (1 - la[..., None]) + trait * la[..., None]
    # contour extérieur
    R = contour * SUR
    dist = distance(a > 0.5, R + 1)
    oa = np.clip(R + 0.5 - dist, 0, 1)
    fond = Calque()
    if dessous:
        for f in dessous:
            f(fond)
    orgb = np.broadcast_to(np.array(ENCRE, np.float32), rgb.shape)
    frgb, fa = sur(orgb, oa, fond.rgb, fond.a)
    frgb, fa = sur(rgb, a, frgb, fa)
    if dessus:
        haut = Calque()
        for f in dessus:
            f(haut)
        frgb, fa = sur(haut.rgb, haut.a, frgb, fa)
    # réduction 2x (couleurs pondérées par l'opacité)
    pm = frgb * fa[..., None]
    pm = pm.reshape(TAILLE, SUR, TAILLE, SUR, 3).mean(axis=(1, 3))
    aa = fa.reshape(TAILLE, SUR, TAILLE, SUR).mean(axis=(1, 3))
    out_rgb = pm / np.maximum(aa, 1e-6)[..., None]
    out = np.dstack([out_rgb, aa * 255.0])
    out[aa < 1e-4] = 0
    chemin = os.path.join(SORTIE, nom + ".png")
    ecrire_png(chemin, out)
    return out

def rendre(nom):
    sc.render.filepath = os.path.join(TRAVAIL, nom + "_c.png")
    sc.cycles.samples = 64
    sc.cycles.filter_width = 1.5
    mode_id(False)
    bpy.ops.render.render(write_still=True)
    sc.render.filepath = os.path.join(TRAVAIL, nom + "_id.png")
    sc.cycles.samples = 1
    sc.cycles.filter_width = 0.01
    mode_id(True)
    bpy.ops.render.render(write_still=True)
    mode_id(False)

# ----------------------------------------------------------------------------------------------------------------
# La pièce du jeu (même dessin que le HUD : facePiece / dessinerPiece dans ArenaJeu.client.lua)
# ----------------------------------------------------------------------------------------------------------------
def texture_face_piece():
    chemin = os.path.join(TRAVAIL, "face_piece.png")
    T, S = 1024, 2
    ys, xs = np.mgrid[0:T * S, 0:T * S].astype(np.float32)
    xs = (xs + 0.5) / (T * S)
    ys = (ys + 0.5) / (T * S)
    img = np.zeros(xs.shape + (3,), np.float32)
    def disque(r):
        return np.hypot(xs - 0.5, ys - 0.5) <= r
    def degrade(a, b):
        t = np.clip(0.5 + ((xs - 0.5) + (ys - 0.5)) / 2, 0, 1)[..., None]
        return np.array(a, np.float32) * (1 - t) + np.array(b, np.float32) * t
    img[:] = degrade((255, 228, 100), (242, 140, 22))                       # la face (déborde : tranche du biseau)
    img[disque(0.40)] = (212, 106, 16)                                       # le cercle gravé (0,8)
    m = disque(0.36)
    img[m] = degrade((255, 216, 72), (248, 158, 30))[m]                      # l'intérieur (0,72)
    P = [(0.61, 0.24), (0.38, 0.5), (0.62, 0.5), (0.39, 0.77)]
    # l'éclair : même tracé que le HUD (3 traits en zigzag, orange foncé épais puis jaune clair fin), en trait continu
    # à jonctions arrondies (les rectangles superposés du HUD faisaient des crans visibles en grand)
    dmin = np.full(xs.shape, 1e9, np.float32)
    for k in range(3):
        (ax, ay), (bx, by) = P[k], P[k + 1]
        vx, vy = bx - ax, by - ay
        t = np.clip(((xs - ax) * vx + (ys - ay) * vy) / (vx * vx + vy * vy), 0, 1)
        dmin = np.minimum(dmin, np.hypot(xs - (ax + t * vx), ys - (ay + t * vy)))
    for ep, coul in ((0.15, (194, 84, 12)), (0.075, (255, 246, 170))):
        img[dmin <= ep / 2] = coul
    # reflet blanc en haut à gauche (pilule tournée de -50°, 80 % opaque)
    a = math.radians(-50)
    px, py = xs - 0.26, ys - 0.31
    u = px * math.cos(a) + py * math.sin(a)
    v = -px * math.sin(a) + py * math.cos(a)
    L2, W2 = 0.11, 0.035
    cu = np.clip(u, -(L2 - W2), L2 - W2)
    m = np.hypot(u - cu, v) <= W2
    img[m] = img[m] * 0.2 + 255 * 0.8
    img = img.reshape(T, S, T, S, 3).mean(axis=(1, 3))
    ecrire_png(chemin, img)
    return chemin

_cache_piece = {}

def mats_piece():
    if "face" not in _cache_piece:
        tex = os.path.join(TRAVAIL, "face_piece.png")
        _cache_piece["face"] = mat("PieceFace", (255, 210, 70), ombre=(214, 126, 17), clair=(255, 255, 255),
                                   eclat=(255, 244, 190), image=tex, degrade=0.0, clair_amt=0.12, eclat_amt=0.4,
                                   seuils={"C0": 0.93, "C1": 0.955, "E0": 0.985, "E1": 0.995})
        _cache_piece["tranche"] = mat("PieceTranche", TRANCHE, ombre=TRANCHE_OMBRE, clair=(236, 140, 50),
                                      eclat=(255, 196, 110), degrade=0.0)
    return [_cache_piece["face"], _cache_piece["tranche"]]

def piece(nom, r=1.0, ep=0.24, loc=(0, 0, 0), rot=(0, 0, 0), n=64):
    """Une pièce du jeu (axe Z local = normale de la face, Y local = haut du dessin)."""
    o = cylindre(nom, r, ep, mats_piece(), n=n, biseau=r * 0.06, seg=3, loc=loc, rot=rot, mat_biseau=0)
    return o

def face_vers(normale, haut=(0, 0, 1), roulis=0.0):
    """Rotation qui oriente le Z local d'une pièce selon 'normale' (Y local le plus possible vers 'haut')."""
    z = Vector(normale).normalized()
    hv = Vector(haut)
    x = hv.cross(z)
    if x.length < 1e-4:
        x = Vector((1, 0, 0))
    x.normalize()
    y = z.cross(x)
    m = Matrix((x, y, z)).transposed()
    m = m @ Matrix.Rotation(roulis, 3, 'Z')
    return m.to_euler()

# ----------------------------------------------------------------------------------------------------------------
# ICÔNE : la pièce seule
# ----------------------------------------------------------------------------------------------------------------
def icone_piece(nom):
    piece("Piece", r=1.0, ep=0.30, rot=(math.radians(90 - 6), 0, math.radians(-32)))
    cam = camera(pos=(0, -12, 0.6), cible=(0, 0, 0), focale=80)
    cadrer(cam, (0.08, 0.08, 0.92, 0.92))
    rendre(nom)
    finaliser(nom, dessus=[lambda c: etincelle(c, 392, 118, 34)])

# ----------------------------------------------------------------------------------------------------------------
# RANGS (mode classé) : écusson commun, de plus en plus orné et brillant
# ----------------------------------------------------------------------------------------------------------------
def profil_ecusson(l=1.2, haut=1.22, pic=1.40, bas=-1.62):
    droite = []
    droite += bez2((0, pic), (l * 0.55, pic), (l, haut), 16)
    droite += [(l, 0.25)]
    droite += bez3((l, 0.25), (l, -0.6), (0.55, -1.15), (0, bas), 24)[1:]
    gauche = [(-x, y) for x, y in reversed(droite[1:-1])]
    return nettoyer(droite + gauche)

def plume_profil(L, w, courbe=0.18, n=18):
    haut, bas = [], []
    for i in range(n + 1):
        t = i / n
        h = w * (t ** 0.4) * ((1 - t) ** 0.55) * 1.9
        c = courbe * t * t * L
        haut.append((L * t, c + h * 1.05))
        bas.append((L * t, c - h * 0.75))
    return nettoyer(haut + list(reversed(bas[1:-1])))

def pyramide(nom, pts, z0, z1, pic, m, centre=None):
    """Polygone extrudé dont le dessus est une pyramide à facettes nettes (cristaux, éclats)."""
    pts = ccw(nettoyer(pts))
    if centre is None:
        centre = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    bm = bmesh.new()
    bas = [bm.verts.new((x, y, z0)) for x, y in pts]
    haut = [bm.verts.new((x, y, z1)) for x, y in pts]
    c = bm.verts.new((centre[0], centre[1], z1 + pic))
    k = len(pts)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((haut[i], haut[j], c))
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bm.faces.new(list(reversed(bas)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet(nom, bm, m, lisse=False)

def cristal_profil(L, w):
    return [(0, -w * 0.45), (L * 0.62, -w * 0.62), (L, 0.04 * L), (L * 0.5, w * 0.72), (0, w * 0.5)]

def aile(prefixe, cote, m_list, pivot, plumes, z0=-0.5, cristal=False):
    """plumes = liste de (angle_deg, longueur, largeur). cote = +1 droite, -1 gauche. m_list = matières alternées.
    cristal = éclats taillés (facettes) au lieu de plumes arrondies."""
    objs = []
    for k, (ang, L, w) in enumerate(plumes):
        pts = cristal_profil(L, w * 1.6) if cristal else plume_profil(L, w)
        pts = tourner2(pts, math.radians(ang))
        pts = [(pivot[0] + x, pivot[1] + y) for x, y in pts]
        if cote < 0:
            pts = [(-x, y) for x, y in pts]
        zz = z0 - k * 0.05
        nom = "%s_%d_%d" % (prefixe, cote, k)
        if cristal:
            a = math.radians(ang)
            cx, cy = pivot[0] + L * 0.5 * math.cos(a), pivot[1] + L * 0.5 * math.sin(a)
            objs.append(pyramide(nom, pts, zz, zz + 0.06, 0.16, m_list[k % len(m_list)], centre=(cx * cote, cy)))
        else:
            objs.append(prisme(nom, pts, zz, zz + 0.14, m_list[k % len(m_list)], biseau=0.035, seg=3))
    return objs

def ailes(prefixe, m_list, pivot, plumes, z0=-0.5, cristal=False):
    return aile(prefixe, 1, m_list, pivot, plumes, z0, cristal) + aile(prefixe, -1, m_list, pivot, plumes, z0, cristal)

def gemme(nom, r, z, m, n=8, loc=(0, 0), haut=0.18):
    """Gemme taillée vue de face : table plate + couronne de facettes (aplats nets)."""
    bm = bmesh.new()
    ext = [bm.verts.new((loc[0] + r * math.cos(math.pi / 2 + 2 * math.pi * i / n), loc[1] + r * math.sin(math.pi / 2 + 2 * math.pi * i / n), z)) for i in range(n)]
    tab = [bm.verts.new((loc[0] + r * 0.55 * math.cos(math.pi / 2 + math.pi / n + 2 * math.pi * i / n), loc[1] + r * 0.55 * math.sin(math.pi / 2 + math.pi / n + 2 * math.pi * i / n), z + haut)) for i in range(n)]
    bm.faces.new(tab)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ext[i], ext[j], tab[i]))
        bm.faces.new((ext[j], tab[j], tab[i]))
    bm.faces.new(list(reversed(ext)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet(nom, bm, m, lisse=False)

def couronne_profil(s=1.0, cy=0.0):
    """La couronne du classement (images_ui/couronne/couronne.py) en coordonnées 3D."""
    def P(x, y):
        return ((x - 128) / 128 * s, cy + (96 - y) / 128 * s)
    pointes = [P(30, 140), P(20, 58), P(78, 104), P(128, 34), P(178, 104), P(236, 58), P(226, 140)]
    boules = [(P(20, 50), 13 / 128 * s), (P(128, 26), 14 / 128 * s), (P(236, 50), 13 / 128 * s)]
    bandeau = [P(16, 126), P(240, 126), P(240, 168), P(16, 168)]
    return pointes, boules, bandeau

def couronne3d(prefixe, s, cy, z0, m_or, m_bandeau=None, m_gemme=None):
    pointes, boules, bandeau = couronne_profil(s, cy)
    objs = [prisme(prefixe + "_pointes", pointes, z0, z0 + 0.16 * s, m_or, biseau=0.035 * s)]
    for i, (c, r) in enumerate(boules):
        objs.append(sphere(prefixe + "_boule%d" % i, r, m_or, loc=(c[0], c[1], z0 + 0.1 * s)))
    x0, y0 = bandeau[0]
    x1, y1 = bandeau[2]
    objs.append(boite(prefixe + "_bandeau", abs(x1 - x0), abs(y1 - y0), 0.24 * s, m_bandeau or m_or, biseau=0.05 * s,
                      loc=((x0 + x1) / 2, (y0 + y1) / 2, z0 + 0.14 * s)))
    if m_gemme:
        objs.append(gemme(prefixe + "_gemme", 0.11 * s, z0 + 0.26 * s, m_gemme, n=6, loc=(0, (y0 + y1) / 2), haut=0.05 * s))
    return objs

def barillet_profil(r=1.0, n=6, encoche=0.2, rc=None):
    """Silhouette d'un barillet vu de face : cercle avec 6 cannelures (encoches arrondies) entre les chambres."""
    pts = []
    N = 192
    for i in range(N):
        a = 2 * math.pi * i / N
        rr = r
        for k in range(n):
            ak = math.pi / 2 + math.pi / n + 2 * math.pi * k / n
            da = math.atan2(math.sin(a - ak), math.cos(a - ak))
            x = da * r / encoche
            if abs(x) < 1:
                rr = min(rr, r - encoche * 0.55 * math.sqrt(1 - x * x))
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    return pts

RANGS = {
    #            bord (base, ombre, clair, éclat)                         champ (base, ombre)           étoile
    "IRON":     dict(bord=((150, 158, 172), (78, 86, 104), (184, 192, 206), (228, 234, 244)), champ=((78, 86, 102), (50, 56, 70)),
                     etoile=((176, 184, 198), (98, 106, 124)), ailes=None, sommet=None, eclat=0),
    "BRONZE":   dict(bord=((222, 132, 66), (138, 64, 30), (246, 170, 104), (255, 222, 176)), champ=((112, 52, 36), (72, 30, 22)),
                     etoile=((240, 152, 82), (150, 72, 34)), ailes=None, sommet=None, eclat=0),
    "SILVER":   dict(bord=((208, 218, 234), (112, 126, 160), (236, 242, 250), (255, 255, 255)), champ=((54, 74, 128), (34, 46, 88)),
                     etoile=((222, 230, 242), (124, 138, 172)), ailes="petites", sommet=None, eclat=1),
    "GOLD":     dict(bord=(OR, OR_OMBRE, OR_CLAIR, OR_ECLAT), champ=((36, 76, 196), (22, 44, 130)),
                     etoile=(OR, OR_OMBRE), ailes="moyennes", sommet="gemme", eclat=2),
    "PLATINUM": dict(bord=((196, 240, 236), (62, 150, 166), (228, 252, 250), (255, 255, 255)), champ=((16, 110, 124), (8, 66, 80)),
                     etoile=((206, 244, 240), (70, 158, 172)), ailes="grandes", sommet="pointes", eclat=3),
    "DIAMOND":  dict(bord=((172, 222, 255), (64, 110, 226), (214, 240, 255), (255, 255, 255)), champ=((34, 46, 150), (20, 26, 96)),
                     etoile=((150, 214, 255), (46, 100, 222)), ailes="cristal", sommet="cristaux", eclat=4),
}

def icone_rang(nom, rang):
    d = RANGS.get(rang)
    if rang == "SIXSHOOTER":
        return icone_sixshooter(nom)
    bord = mat("Bord", d["bord"][0], ombre=d["bord"][1], clair=d["bord"][2], eclat=d["bord"][3], degrade=0.10)
    champ = mat("Champ", d["champ"][0], ombre=d["champ"][1], degrade=0.22)
    et = mat("Etoile", d["etoile"][0], ombre=d["etoile"][1], clair=melange(d["etoile"][0], (255, 255, 255), 0.3),
             eclat=melange(d["etoile"][0], (255, 255, 255), 0.8), degrade=0.06)
    ext = profil_ecusson()
    intr = decaler(ext, -0.17)
    prisme("Champ", decaler(ext, -0.06), 0, 0.22, champ, biseau=0.0)
    objet("Bord", bm_anneau(ccw(ext), intr, 0, 0.36), bord, biseau=0.045, seg=3)
    # étoile de shérif à 6 branches (Iron : simple, sans boules)
    if rang == "IRON":
        etoile_facettes("Etoile", 6, 0.62, 0.34, 0.22, 0.34, 0.16, et)
    else:
        etoile_facettes("Etoile", 6, 0.64, 0.36, 0.22, 0.34, 0.18, et, boules=0.105)
    if d["ailes"]:
        ma = mat("Aile", d["bord"][0], ombre=d["bord"][1], clair=d["bord"][2], eclat=d["bord"][3], degrade=0.08)
        mb = mat("Aile2", melange(d["bord"][0], d["bord"][1], 0.22), ombre=d["bord"][1], clair=d["bord"][2], eclat=d["bord"][3], degrade=0.08)
        if d["ailes"] == "petites":
            ailes("Aile", [ma, mb], (0.95, 0.55), [(28, 1.05, 0.24), (2, 0.85, 0.2)])
        elif d["ailes"] == "moyennes":
            ailes("Aile", [ma, mb], (0.95, 0.6), [(34, 1.3, 0.26), (10, 1.12, 0.24), (-14, 0.9, 0.2)])
        elif d["ailes"] == "grandes":
            ailes("Aile", [ma, mb], (0.95, 0.65), [(40, 1.32, 0.27), (16, 1.2, 0.26), (-7, 1.02, 0.23), (-28, 0.82, 0.2)])
        elif d["ailes"] == "cristal":
            ailes("Aile", [ma, mb], (0.95, 0.65), [(42, 1.3, 0.25), (18, 1.2, 0.24), (-5, 1.02, 0.22), (-27, 0.82, 0.19)], cristal=True)
    if d["sommet"] == "gemme":
        mg = mat("Gemme", (255, 60, 90), ombre=(150, 10, 50), eclat=(255, 230, 235))
        gemme("GemmeHaut", 0.2, 0.36, mg, n=8, loc=(0, 1.42))
    elif d["sommet"] == "pointes":
        mp = mat("Pointes", d["bord"][0], ombre=d["bord"][1], clair=d["bord"][2], eclat=d["bord"][3])
        for i, (x, h) in enumerate(((-0.55, 0.3), (0, 0.4), (0.55, 0.3))):
            y0 = 1.22 + (0.12 if x == 0 else 0.0)
            pts = [(x - 0.17, y0 - 0.25), (x + 0.17, y0 - 0.25), (x, y0 + h)]
            prisme("Pointe%d" % i, pts, -0.1, 0.1, mp, biseau=0.03)
        mg = mat("GemmeC", (110, 236, 255), ombre=(20, 130, 190), eclat=(255, 255, 255))
        gemme("GemmeEt", 0.17, 0.53, mg, n=8)
    elif d["sommet"] == "cristaux":
        mc = mat("Cristal", (150, 214, 255), ombre=(46, 100, 222), clair=(210, 240, 255), eclat=(255, 255, 255), degrade=0.05)
        for i, (x, h, w) in enumerate(((-0.6, 0.34, 0.17), (0, 0.44, 0.22), (0.6, 0.34, 0.17))):
            y0 = 1.18 + (0.14 if x == 0 else 0.0)
            cr = [(x - w, y0 - 0.2), (x, y0 - 0.32), (x + w, y0 - 0.2), (x + w * 0.8, y0 + h * 0.55), (x, y0 + h), (x - w * 0.8, y0 + h * 0.55)]
            pyramide("Cristal%d" % i, cr, -0.1, 0.06, 0.14, mc, centre=(x, y0 + h * 0.2))
        mg = mat("GemmeD", (240, 250, 255), ombre=(110, 170, 255), eclat=(255, 255, 255))
        gemme("GemmeEt", 0.19, 0.53, mg, n=8)
    cam = camera(ortho=True, echelle=4.6, pos=(0, -0.37, 20), cible=(0, -0.37, 0))
    rendre(nom)
    dessous, dessus = [], []
    if rang == "DIAMOND":
        dessous.append(lambda c: lueur(c, 256, 200, 250, (110, 190, 255), 0.55, 1.6))
    sp = [(404, 92, 26), (112, 300, 19), (120, 70, 16), (400, 318, 15)]
    for i in range(d["eclat"]):
        x, y, r = sp[i]
        dessus.append(lambda c, x=x, y=y, r=r: etincelle(c, x, y, r))
    finaliser(nom, dessous, dessus)

def icone_sixshooter(nom):
    m_or = mat("Or", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT, degrade=0.10)
    m_or2 = mat("Or2", (246, 178, 36), ombre=(196, 96, 18), clair=OR_CLAIR, eclat=OR_ECLAT, degrade=0.10)
    champ = mat("Champ", (214, 28, 62), ombre=(122, 10, 40), degrade=0.25)
    ext = profil_ecusson()
    intr = decaler(ext, -0.17)
    prisme("Champ", decaler(ext, -0.06), 0, 0.22, champ, biseau=0.0)
    objet("Bord", bm_anneau(ccw(ext), intr, 0, 0.36), m_or, biseau=0.045, seg=3)
    # le barillet (6 chambres lumineuses)
    bar = barillet_profil(0.98, encoche=0.26)
    prisme("Barillet", bar, 0.3, 0.62, m_or, biseau=0.06, seg=3)
    m_ch = mat("Chambre", (120, 8, 30), ombre=(70, 0, 20), degrade=0.0)
    m_feu = mat("Feu", (255, 70, 96), ombre=(200, 20, 60), clair=(255, 170, 180), eclat=(255, 255, 255), degrade=0.0,
                seuils={"O0": 0.3, "O1": 0.5, "C0": 0.80, "C1": 0.86, "E0": 0.90, "E1": 0.94})
    for k in range(6):
        a = math.pi / 2 + 2 * math.pi * k / 6
        x, y = 0.56 * math.cos(a), 0.56 * math.sin(a)
        cylindre("Chambre%d" % k, 0.235, 0.06, m_ch, n=48, biseau=0.0, loc=(x, y, 0.62))
        sphere("Feu%d" % k, 0.19, m_feu, loc=(x, y, 0.64), echelle=(1, 1, 0.45))
    cylindre("Axe", 0.17, 0.1, m_or2, n=48, biseau=0.03, loc=(0, 0, 0.66))
    cylindre("AxeTrou", 0.07, 0.04, m_ch, n=32, biseau=0.0, loc=(0, 0, 0.72))
    couronne3d("Couronne", 0.5, 1.42, 0.4, m_or, m_bandeau=m_or2, m_gemme=mat("GemmeR", ROUGE, ombre=(150, 10, 50), eclat=(255, 235, 240)))
    ma = mat("Aile", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT, degrade=0.08)
    mb = mat("Aile2", (255, 92, 112), ombre=(170, 20, 60), clair=(255, 160, 170), eclat=(255, 230, 235), degrade=0.06)
    ailes("Aile", [ma, mb], (0.95, 0.62), [(44, 1.38, 0.27), (21, 1.3, 0.27), (0, 1.14, 0.25), (-21, 0.94, 0.22), (-40, 0.74, 0.18)])
    cam = camera(ortho=True, echelle=4.6, pos=(0, -0.37, 20), cible=(0, -0.37, 0))
    rendre(nom)
    cx, cy = projeter(cam, (0, 0, 0.6))
    dessous = [lambda c: rayons(c, cx, cy, 236, (255, 236, 190), n=14, force=0.5, largeur=0.32, a0=math.pi / 2, r0=0.25),
               lambda c: lueur(c, cx, cy, 225, (255, 70, 100), 0.6, 1.5),
               lambda c: lueur(c, cx, cy, 150, (255, 240, 220), 0.55, 1.4)]
    dessus = [lambda c: etincelle(c, 410, 86, 28), lambda c: etincelle(c, 98, 296, 20), lambda c: etincelle(c, 108, 64, 17),
              lambda c: etincelle(c, 418, 330, 16)]
    finaliser(nom, dessous, dessus)

# ----------------------------------------------------------------------------------------------------------------
# Outils pour les objets en 3/4 (tas de pièces, sacs, caisses, cadeaux)
# ----------------------------------------------------------------------------------------------------------------
def tore(nom, R, r, m, n=48, nr=16, loc=(0, 0, 0), rot=(0, 0, 0), echelle=(1, 1, 1), rz=None):
    """Tore autour de Z. Section elliptique : r = demi-épaisseur radiale, rz = demi-hauteur (ruban plat si rz > r)."""
    rz = r if rz is None else rz
    bm = bmesh.new()
    vs = [bm.verts.new((R + r * math.cos(2 * math.pi * i / nr), 0, rz * math.sin(2 * math.pi * i / nr))) for i in range(nr)]
    es = [bm.edges.new((vs[i], vs[(i + 1) % nr])) for i in range(nr)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=n, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet(nom, bm, m, lisse=True, angle=89, loc=loc, rot=rot, echelle=echelle)

def tour(nom, profil, m, n=64, loc=(0, 0, 0), rot=(0, 0, 0), deformer=None, lisse=True, angle=50):
    """Objet de révolution autour de Z : profil = [(r, z), ...]."""
    bm = bmesh.new()
    vs = [bm.verts.new((max(r, 0.0), 0, z)) for r, z in profil]
    es = [bm.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=n, use_duplicate=False)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    if deformer:
        for v in bm.verts:
            v.co = deformer(v.co.copy())
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet(nom, bm, m, lisse=lisse, angle=angle, loc=loc, rot=rot)

def pile_pieces(prefixe, x, y, z0, n, graine, r=0.5, ep=0.14, ecart=0.035):
    rnd = random.Random(graine)
    return [piece("%s_%d" % (prefixe, k), r, ep, loc=(x + rnd.uniform(-ecart, ecart), y + rnd.uniform(-ecart, ecart), z0 + ep / 2 + k * ep),
                  rot=(0, 0, rnd.random() * 2 * math.pi), n=48) for k in range(n)]

def tas_pieces(prefixe, cx, cy, z0, R, H, n, graine, r=0.5, ep=0.14, incl=26, sx=1.0, coeur=True, ecart=0.78):
    """Montagne de pièces posées sur un cône arrondi (avec un cœur doré dessous pour boucher les trous)."""
    rnd = random.Random(graine)
    def h(d):
        return H * max(0.0, 1 - (d / R) ** 1.7)
    if coeur:
        prof = [(0, z0)] + [(R * 0.94 * (1 - i / 10), z0 + max(0.0, h(R * 0.94 * (1 - i / 10)) - ep * 0.5)) for i in range(11)]
        prof[1] = (R * 0.94, z0)
        mc = _cache_piece.get("coeur") or mat("CoeurTas", (226, 138, 30), ombre=(170, 80, 14), degrade=0.0)
        _cache_piece["coeur"] = mc
        tour(prefixe + "_coeur", prof, mc, n=48, loc=(cx, cy, 0))
        bpy.data.objects[prefixe + "_coeur"].scale.x = sx
    pts = []
    essais = 0
    while len(pts) < n and essais < n * 200:
        essais += 1
        d = R * math.sqrt(rnd.random()) * 0.97
        a = rnd.random() * 2 * math.pi
        x, y = d * math.cos(a), d * math.sin(a)
        if all((x - px) ** 2 + (y - py) ** 2 > (r * ecart) ** 2 for px, py in pts):
            pts.append((x, y))
    pts.sort(key=lambda p: math.hypot(*p), reverse=True)
    objs = []
    for i, (x, y) in enumerate(pts):
        d = math.hypot(x, y)
        e = 0.01
        dh = (h(d + e) - h(max(d - e, 0))) / (2 * e) if d > e else 0.0
        nrm = Vector((-dh * x / max(d, 1e-6), -dh * y / max(d, 1e-6), 1)).normalized()
        q = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
        nrm = (nrm + q * math.tan(math.radians(incl)) * rnd.random()).normalized()
        if nrm.z < 0.25:
            nrm.z = 0.25
            nrm.normalize()
        z = z0 + h(d) + ep * 0.25
        objs.append(piece("%s_%d" % (prefixe, i), r, ep, loc=(cx + x * sx, cy + y, z),
                          rot=face_vers(nrm, haut=(0, 1, 0), roulis=rnd.random() * 2 * math.pi), n=48))
    return objs

def piece_debout(nom, loc, vers, r=0.5, ep=0.14, roulis=0.0):
    """Pièce posée sur la tranche ou appuyée, face tournée vers 'vers' (vecteur)."""
    return piece(nom, r, ep, loc=loc, rot=face_vers(Vector(vers), haut=(0, 0, 1), roulis=roulis), n=48)

def camera_34(cible=(0, 0, 0.6), azimut=-28, elevation=26, dist=12, focale=55):
    a, e = math.radians(azimut), math.radians(elevation)
    pos = (cible[0] + dist * math.sin(a) * math.cos(e), cible[1] - dist * math.cos(a) * math.cos(e), cible[2] + dist * math.sin(e))
    return camera(pos=pos, cible=cible, focale=focale)

CUIR = ((190, 116, 60), (118, 62, 32), (222, 156, 96))
TOILE = ((222, 172, 106), (154, 104, 54), (240, 204, 146))

def vers_cam(cam, loc, lacet=0.0, tangage=0.0):
    """Direction de 'loc' vers la caméra, tournée de 'lacet' degrés (autour de Z) et relevée de 'tangage' degrés."""
    v = cam.location - Vector(loc)
    v.z = 0
    v.normalize()
    v = Matrix.Rotation(math.radians(lacet), 3, 'Z') @ v
    t = math.radians(tangage)
    return Vector((v.x * math.cos(t), v.y * math.cos(t), math.sin(t)))

def sac(prefixe, echelle=1.0, ouvert=False, m_sac=None, m_lien=None):
    """Petit sac de cuir (fermé, noué, col froncé) ou grand sac ouvert au bord roulé. Base au sol (z = 0)."""
    s = echelle
    if not ouvert:
        prof = [(0, 0), (0.48, 0.02), (0.82, 0.14), (0.99, 0.42), (1.02, 0.74), (0.92, 1.04), (0.7, 1.28), (0.46, 1.42),
                (0.37, 1.5), (0.4, 1.58), (0.48, 1.7), (0.56, 1.84), (0.6, 1.95), (0.5, 1.99), (0.3, 1.93), (0, 1.9)]
        def deformer(co):
            if co.z > 1.54:
                a = math.atan2(co.y, co.x)
                k = 1 + 0.2 * math.sin(6 * a + 0.4) * min(1.0, (co.z - 1.54) / 0.3)
                co.x *= k
                co.y *= k
                co.z += 0.06 * math.sin(6 * a + 0.4) * min(1.0, (co.z - 1.54) / 0.4)
            return co
    else:
        prof = [(0, 0), (0.5, 0.02), (0.86, 0.14), (1.04, 0.42), (1.08, 0.76), (0.98, 1.1), (0.8, 1.32), (0.7, 1.44),
                (0.76, 1.56), (0.92, 1.72), (1.08, 1.86), (1.03, 1.91), (0.88, 1.84), (0.6, 1.72), (0, 1.68)]
        def deformer(co):
            if co.z > 1.47:
                a = math.atan2(co.y, co.x)
                f = min(1.0, (co.z - 1.47) / 0.35)
                k = 1 + 0.15 * math.sin(7 * a + 0.5) * f
                co.x *= k
                co.y *= k
                co.z += 0.09 * math.sin(7 * a + 0.5) * f
            return co
    prof = [(r * s, z * s) for r, z in prof]
    def def_s(co):
        co2 = deformer(Vector((co.x / s, co.y / s, co.z / s)))
        return co2 * s
    if m_sac is None:
        if ouvert:   # grand sac de toile, plus clair que la bourse de cuir
            m_sac = mat("Toile", TOILE[0], ombre=TOILE[1], clair=TOILE[2], eclat=melange(TOILE[2], (255, 255, 255), 0.4), degrade=0.08)
        else:
            m_sac = mat("Cuir", CUIR[0], ombre=CUIR[1], clair=CUIR[2], eclat=melange(CUIR[2], (255, 255, 255), 0.4), degrade=0.08)
    o = tour(prefixe, prof, m_sac, n=96 if ouvert else 72, deformer=def_s, angle=60)
    objs = [o]
    m_lien = m_lien or mat("Lien", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT)
    if not ouvert:
        objs.append(tore(prefixe + "_lien", 0.4 * s, 0.075 * s, m_lien, loc=(0, 0, 1.5 * s)))
    else:          # cordon desserré autour du col
        objs.append(tore(prefixe + "_lien", 0.74 * s, 0.06 * s, m_lien, loc=(0, 0, 1.45 * s), rot=(math.radians(6), math.radians(-4), 0)))
    return objs

def finir_34(nom, cam, boite=(0.06, 0.07, 0.94, 0.93), dessous=None, dessus=None):
    cadrer(cam, boite)
    rendre(nom)
    finaliser(nom, dessous, dessus)

# ----------------------------------------------------------------------------------------------------------------
# PACKS DE PIÈCES (pieces_1 petit sac ... pieces_5 coffre qui déborde)
# ----------------------------------------------------------------------------------------------------------------
def icone_pieces_1(nom):
    cam = camera_34(cible=(0, -0.3, 0.8), azimut=-18, elevation=20)
    sac("Sac", 1.0)
    p = (-0.98, -0.62, 0.47)
    piece_debout("P_a", p, vers_cam(cam, p, lacet=-16, tangage=18))
    piece("P_b", 0.5, 0.14, loc=(0.72, -0.98, 0.07), rot=(0, 0, 0.7), n=48)
    piece("P_c", 0.5, 0.14, loc=(0.4, -1.22, 0.19), rot=(math.radians(12), math.radians(-12), 2.1), n=48)
    finir_34(nom, cam, (0.12, 0.08, 0.88, 0.92))

def icone_pieces_2(nom):
    pile_pieces("A", -0.75, 0.35, 0, 5, 1)
    pile_pieces("B", 0.35, 0.55, 0, 8, 2)
    pile_pieces("C", 0.95, -0.25, 0, 4, 3)
    pile_pieces("D", -0.2, -0.45, 0, 3, 4)
    piece_debout("E", (-1.05, -0.75, 0.45), (-0.2, -1, 0.3), roulis=-0.2)
    piece("F", 0.5, 0.14, loc=(0.55, -1.05, 0.07), rot=(0, 0, 1.0), n=48)
    cam = camera_34(cible=(0, 0, 0.6), azimut=-20, elevation=24)
    finir_34(nom, cam, (0.07, 0.08, 0.93, 0.92), dessus=[lambda c: etincelle(c, 330, 70, 22)])

def icone_pieces_3(nom):
    cam = camera_34(cible=(0, -0.2, 1.1), azimut=-16, elevation=24)
    sac("Sac", 1.25, ouvert=True)
    tas_pieces("Tas", 0, 0, 2.02, 1.08, 0.72, 18, 11, incl=26, ecart=0.72)
    q = (1.15, -1.2, 0.47)
    piece_debout("P_a", q, vers_cam(bpy.data.objects["Cam"], q, lacet=-8, tangage=14))
    piece("P_b", 0.5, 0.14, loc=(-0.9, -1.35, 0.07), rot=(0, 0, 0.4), n=48)
    piece("P_c", 0.5, 0.14, loc=(-0.2, -1.6, 0.07), rot=(math.radians(6), 0, 1.7), n=48)
    piece("P_d", 0.5, 0.14, loc=(-0.75, -1.25, 0.2), rot=(math.radians(14), math.radians(-10), 2.4), n=48)
    pile_pieces("Pile", 1.45, 0.1, 0, 4, 12)
    finir_34(nom, cam, (0.06, 0.06, 0.94, 0.93), dessus=[lambda c: etincelle(c, 120, 92, 22), lambda c: etincelle(c, 410, 150, 16)])

def icone_pieces_4(nom):
    cam = camera_34(cible=(0, 0, 0.7), azimut=-14, elevation=26)
    tas_pieces("Tas", 0, 0.1, 0, 2.0, 1.35, 56, 21, incl=16)
    pile_pieces("PileG", -1.95, 0.55, 0, 6, 22)
    pile_pieces("PileD", 1.9, 0.7, 0, 8, 23)
    for nom_p, p, lac in (("P_a", (1.3, -1.75, 0.47), 14), ("P_b", (-1.4, -1.6, 0.47), -16)):
        piece_debout(nom_p, p, vers_cam(cam, p, lacet=lac, tangage=12))
    piece("P_c", 0.5, 0.14, loc=(0.0, -2.15, 0.07), rot=(0, 0, 0.9), n=48)
    finir_34(nom, cam, (0.05, 0.08, 0.95, 0.92),
             dessous=[lambda c: lueur(c, 256, 250, 230, (255, 214, 90), 0.45, 1.6)],
             dessus=[lambda c: etincelle(c, 300, 84, 26), lambda c: etincelle(c, 84, 220, 18), lambda c: etincelle(c, 440, 250, 16)])

BOIS = ((184, 104, 56), (116, 58, 30), (212, 140, 84))
BOIS_CLAIR = ((214, 150, 88), (148, 88, 46), (236, 184, 120))

def icone_pieces_5(nom):
    l, p, h = 2.6, 1.6, 1.2
    cam = camera_34(cible=(0, -0.4, 0.9), azimut=-18, elevation=27)
    m_bois = mat("BoisCoffre", BOIS[0], ombre=BOIS[1], clair=BOIS[2], degrade=0.08)
    m_or = mat("OrCoffre", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT)
    m_trou = mat("Trou", (60, 30, 20), ombre=(40, 20, 14), degrade=0.0)
    m_vel = mat("Velours", (218, 40, 72), ombre=(138, 16, 48), clair=(240, 92, 112), eclat=(255, 190, 200), degrade=0.06)
    boite("Corps", l, p, h, m_bois, biseau=0.05, loc=(0, 0, h / 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            boite("Coin%d%d" % (sx, sy), 0.26, 0.26, h + 0.04, m_or, biseau=0.045, loc=(sx * (l / 2 - 0.1), sy * (p / 2 - 0.1), h / 2))
    boite("Bande", l + 0.08, p + 0.08, 0.2, m_or, biseau=0.045, loc=(0, 0, h - 0.1))
    boite("BandeB", l + 0.08, p + 0.08, 0.16, m_or, biseau=0.045, loc=(0, 0, 0.1))
    boite("Serrure", 0.5, 0.14, 0.56, m_or, biseau=0.05, loc=(0, -p / 2 - 0.06, h - 0.44))
    cylindre("TrouSerrure", 0.075, 0.05, m_trou, n=24, biseau=0.0, loc=(0, -p / 2 - 0.14, h - 0.4), rot=(math.radians(90), 0, 0))
    # couvercle bombé ouvert vers l'arrière (demi-cylindre d'axe X articulé sur l'arête arrière) : on voit son
    # intérieur en velours rouge cerclé d'or
    ang = math.radians(-106)
    def couv(nom_o, prof2, x0, x1, m, biseau=0.05):
        bm = bm_prisme(prof2, x0, x1)
        for v in bm.verts:
            v.co = Vector((v.co.z, v.co.x, v.co.y))
        rot = Matrix.Rotation(ang, 3, 'X')
        for v in bm.verts:
            q = v.co - Vector((0, p / 2, 0))
            v.co = rot @ q + Vector((0, p / 2, h))
        return objet(nom_o, bm, m, lisse=True, angle=40, biseau=biseau)
    prof = [((p / 2) * math.cos(math.pi * i / 20), 0.46 * math.sin(math.pi * i / 20)) for i in range(21)]
    couv("Couvercle", prof, -l / 2, l / 2, m_bois)
    pint = [((p / 2 - 0.13) * math.cos(math.pi * i / 20), 0.33 * math.sin(math.pi * i / 20) - 0.03) for i in range(21)]
    couv("CouvercleInt", pint, -l / 2 + 0.16, l / 2 - 0.16, m_vel, biseau=0.0)
    for k, x in enumerate((-l / 2 + 0.12, 0.0, l / 2 - 0.12)):
        ext = [((p / 2 + 0.03) * math.cos(math.pi * i / 20), 0.49 * math.sin(math.pi * i / 20)) for i in range(21)]
        intr = [((p / 2 - 0.1) * math.cos(math.pi * i / 20), 0.36 * math.sin(math.pi * i / 20)) for i in range(21)]
        if k == 1:
            ext = [(x2, y2) for x2, y2 in ext]
        poly = ext + list(reversed(intr))
        couv("Cerclage%d" % k, poly, x - 0.12, x + 0.12, m_or, biseau=0.03)
    # le trésor : montagne de pièces dans le coffre, deux pièces qui débordent devant, quelques-unes au sol
    tas_pieces("Tresor", 0, -0.05, h - 0.14, 1.12, 0.62, 36, 31, r=0.36, ep=0.1, incl=30, sx=1.12, ecart=0.82)
    for i, (x, lac) in enumerate(((-0.62, -12), (0.55, 16))):
        q = (x, -p / 2 - 0.14, h - 0.02)
        piece_debout("Deb%d" % i, q, vers_cam(cam, q, lacet=lac, tangage=34), r=0.36, ep=0.1)
    piece("S1", 0.36, 0.1, loc=(-0.95, -1.35, 0.05), rot=(0, 0, 0.4), n=48)
    piece("S2", 0.36, 0.1, loc=(-0.25, -1.5, 0.05), rot=(0, 0, 1.4), n=48)
    piece("S3", 0.36, 0.1, loc=(0.55, -1.45, 0.05), rot=(0, 0, 2.4), n=48)
    piece("S4", 0.36, 0.1, loc=(-0.62, -1.42, 0.14), rot=(math.radians(14), math.radians(-8), 0.9), n=48)
    q = (1.12, -1.3, 0.35)
    piece_debout("S5", q, vers_cam(cam, q, lacet=-14, tangage=10), r=0.36, ep=0.1)
    pile_pieces("PileG", -1.78, -0.95, 0, 6, 33, r=0.36, ep=0.1)
    pile_pieces("PileD", 1.85, -0.7, 0, 4, 34, r=0.36, ep=0.1)
    cadrer(cam, (0.05, 0.06, 0.95, 0.94))
    rendre(nom)
    cx, cy = projeter(cam, (0, 0, h + 0.5))
    finaliser(nom,
              dessous=[lambda c: rayons(c, cx, cy, 215, (255, 236, 160), n=12, force=0.45, largeur=0.3, a0=math.pi / 2, r0=0.2),
                       lambda c: lueur(c, cx, cy, 215, (255, 200, 70), 0.55, 1.5)],
              dessus=[lambda c: etincelle(c, 420, 70, 26), lambda c: etincelle(c, 66, 150, 18), lambda c: etincelle(c, 460, 260, 16)])

# ----------------------------------------------------------------------------------------------------------------
# PASSE DE COMBAT
# ----------------------------------------------------------------------------------------------------------------
def hexagone(r, n=6, a0=math.pi / 2):
    return [(r * math.cos(a0 + 2 * math.pi * i / n), r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]

def ruban_queue(x0, y0, ang, L, w):
    """Queue de ruban (bande droite à bout fendu en V), partant de (x0, y0) dans la direction ang."""
    pts = [(-w / 2, 0.2), (w / 2, 0.2), (w / 2, -L), (0, -L + w * 0.55), (-w / 2, -L)]
    pts = tourner2(pts, ang)
    return [(x0 + x, y0 + y) for x, y in pts]

def icone_passe(nom, premium):
    if premium:
        c_cadre = (OR, OR_OMBRE, OR_CLAIR, OR_ECLAT)
        c_champ = ((132, 58, 222), (76, 26, 150))
        c_etoile = (OR, OR_OMBRE)
        c_ruban = ((170, 92, 248), (98, 40, 178))
        c_rivet = (OR, OR_OMBRE)
    else:
        c_cadre = ((196, 212, 234), (104, 122, 162), (228, 236, 248), (255, 255, 255))
        c_champ = ((56, 124, 240), (30, 70, 170))
        c_etoile = ((232, 240, 252), (130, 150, 196))
        c_ruban = ((76, 146, 255), (36, 80, 190))
        c_rivet = ((196, 212, 234), (104, 122, 162))
    m_cadre = mat("Cadre", c_cadre[0], ombre=c_cadre[1], clair=c_cadre[2], eclat=c_cadre[3])
    m_champ = mat("Champ", c_champ[0], ombre=c_champ[1], degrade=0.22)
    m_et = mat("Etoile", c_etoile[0], ombre=c_etoile[1], clair=melange(c_etoile[0], (255, 255, 255), 0.3),
               eclat=melange(c_etoile[0], (255, 255, 255), 0.8), degrade=0.05)
    m_rub = mat("Ruban", c_ruban[0], ombre=c_ruban[1], degrade=0.12)
    m_rub2 = mat("Ruban2", melange(c_ruban[0], c_ruban[1], 0.25), ombre=c_ruban[1], degrade=0.12)
    m_riv = mat("Rivet", c_rivet[0], ombre=c_rivet[1], eclat=(255, 255, 255))
    cy = 0.32
    ext = hexagone(1.32)
    ext = [(x, y + cy) for x, y in ext]
    intr = [(x, y + cy) for x, y in hexagone(1.04)]
    prisme("Champ", [(x, y + cy) for x, y in hexagone(1.2)], 0, 0.22, m_champ, biseau=0.0)
    objet("Cadre", bm_anneau(ccw(ext), ccw(intr), 0, 0.38), m_cadre, biseau=0.05, seg=3)
    et = etoile_facettes("Etoile", 5, 0.78, 0.34, 0.22, 0.34, 0.24, m_et)
    for o in et:
        o.location.y += cy
    for i, (x, y) in enumerate(hexagone(1.18)):
        sphere("Rivet%d" % i, 0.075, m_riv, loc=(x, y + cy, 0.4), echelle=(1, 1, 0.6))
    prisme("RubanG", ruban_queue(-0.42, cy - 0.7, math.radians(-17), 1.55, 0.62), -0.4, -0.22, m_rub, biseau=0.03)
    prisme("RubanD", ruban_queue(0.42, cy - 0.7, math.radians(17), 1.55, 0.62), -0.36, -0.18, m_rub2, biseau=0.03)
    if premium:
        ma = mat("Aile", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT, degrade=0.08)
        mb = mat("Aile2", (186, 112, 250), ombre=(98, 40, 178), clair=(214, 170, 255), eclat=(245, 230, 255), degrade=0.06)
        ailes("Aile", [ma, mb], (1.0, cy + 0.3), [(36, 1.15, 0.25), (12, 1.0, 0.23), (-12, 0.78, 0.19)], z0=-0.6)
    cam = camera(ortho=True, echelle=5.0, pos=(0, 0, 20), cible=(0, 0, 0))
    cadrer(cam, (0.06, 0.05, 0.94, 0.95))
    rendre(nom)
    if premium:
        cx, cy2 = projeter(cam, (0, cy, 0.3))
        finaliser(nom, dessous=[lambda c: lueur(c, cx, cy2, 240, (190, 120, 255), 0.55, 1.6)],
                  dessus=[lambda c: etincelle(c, 420, 84, 26), lambda c: etincelle(c, 92, 120, 18), lambda c: etincelle(c, 400, 330, 15)])
    else:
        finaliser(nom)

def chevron_profil(larg=1.1, haut=0.75, ep=0.62):
    return [(0, haut), (larg, haut - larg), (larg, haut - larg - ep), (0, haut - ep), (-larg, haut - larg - ep), (-larg, haut - larg)]

def icone_saut(nom, dix):
    if not dix:
        m = mat("Chevron", (170, 96, 250), ombre=(92, 40, 176), clair=(204, 156, 255), eclat=(244, 228, 255), degrade=0.14)
        prisme("Chevron", chevron_profil(), 0, 0.42, m, biseau=0.08, seg=4)
        cam = camera(ortho=True, echelle=5.0, pos=(0, 0, 20), cible=(0, 0, 0))
        cadrer(cam, (0.1, 0.16, 0.9, 0.84))
        rendre(nom)
        finaliser(nom, dessus=[lambda c: etincelle(c, 400, 120, 22)])
    else:
        m = mat("Chevron", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT, degrade=0.12)
        m2 = mat("Chevron2", (255, 184, 40), ombre=(206, 98, 18), clair=OR_CLAIR, eclat=OR_ECLAT, degrade=0.12)
        prisme("ChevronH", [(x, y + 0.5) for x, y in chevron_profil()], 0.1, 0.52, m, biseau=0.08, seg=4)
        prisme("ChevronB", [(x, y - 0.42) for x, y in chevron_profil()], 0, 0.42, m2, biseau=0.08, seg=4)
        cam = camera(ortho=True, echelle=5.0, pos=(0, 0, 20), cible=(0, 0, 0))
        cadrer(cam, (0.1, 0.08, 0.9, 0.92))
        rendre(nom)
        finaliser(nom, dessous=[lambda c: lueur(c, 256, 256, 230, (255, 210, 80), 0.45, 1.6)],
                  dessus=[lambda c: etincelle(c, 408, 96, 26), lambda c: etincelle(c, 104, 380, 18), lambda c: etincelle(c, 110, 110, 15)])

# ----------------------------------------------------------------------------------------------------------------
# BOUTIQUE
# ----------------------------------------------------------------------------------------------------------------
def caisse_bois(prefixe, l=1.9, p=1.5, h=1.45, loc=(0, 0, 0), rot_z=0.0):
    """Petite caisse en bois : 3 planches par face (joints marqués), montants foncés aux arêtes, plaque verte devant."""
    m_p = mat("Planche", BOIS_CLAIR[0], ombre=BOIS_CLAIR[1], clair=BOIS_CLAIR[2], degrade=0.08)
    m_p2 = mat("Planche2", melange(BOIS_CLAIR[0], BOIS[0], 0.25), ombre=BOIS_CLAIR[1], clair=BOIS_CLAIR[2], degrade=0.08)
    m_m = mat("Montant", BOIS[0], ombre=BOIS[1], clair=BOIS[2], degrade=0.08)
    m_v = mat("Vert", (84, 210, 116), ombre=(28, 128, 70), clair=(150, 240, 170), eclat=(235, 255, 240))
    piv = bpy.data.objects.new(prefixe, None)
    sc.collection.objects.link(piv)
    objs = []
    nb = 3
    hp = (h - 0.04) / nb
    for k in range(nb):
        objs.append(boite(prefixe + "_planche%d" % k, l - 0.05, p - 0.05, hp - 0.035, [m_p, m_p2][k % 2], biseau=0.03,
                          loc=(0, 0, 0.02 + hp * k + hp / 2)))
    t = 0.22
    for sy in (-1, 1):
        for sz in (-1, 1):
            objs.append(boite(prefixe + "_mx%d%d" % (sy, sz), l, t, t, m_m, biseau=0.035, loc=(0, sy * (p / 2 - t / 2 + 0.01), h / 2 + sz * (h / 2 - t / 2))))
    for sx in (-1, 1):
        for sz in (-1, 1):
            objs.append(boite(prefixe + "_my%d%d" % (sx, sz), t, p - 2 * t + 0.02, t, m_m, biseau=0.035, loc=(sx * (l / 2 - t / 2 + 0.01), 0, h / 2 + sz * (h / 2 - t / 2))))
    for sx in (-1, 1):
        for sy in (-1, 1):
            objs.append(boite(prefixe + "_mz%d%d" % (sx, sy), t, t, h - 2 * t + 0.02, m_m, biseau=0.035, loc=(sx * (l / 2 - t / 2 + 0.01), sy * (p / 2 - t / 2 + 0.01), h / 2)))
    los = prisme(prefixe + "_losange", [(0, 0.3), (0.24, 0), (0, -0.3), (-0.24, 0)], 0, 0.1, m_v, biseau=0.035)
    los.rotation_euler = (math.radians(90), 0, 0)
    los.location = (0, -p / 2 + 0.03, h / 2)
    objs.append(los)
    for o in objs:
        o.parent = piv
    piv.location = loc
    piv.rotation_euler = (0, 0, rot_z)
    return objs

def icone_starter_pack(nom):
    cam = camera_34(cible=(0.1, -0.2, 0.7), azimut=-22, elevation=24)
    caisse_bois("Caisse", loc=(-0.35, 0.45, 0), rot_z=math.radians(10))
    pile_pieces("Pile", 1.3, -0.3, 0, 5, 41)
    p = (0.55, -0.95, 0.47)
    piece_debout("P_a", p, vers_cam(cam, p, lacet=10, tangage=14))
    piece("P_b", 0.5, 0.14, loc=(-0.45, -1.05, 0.07), rot=(0, 0, 0.6), n=48)
    piece("P_c", 0.5, 0.14, loc=(-0.05, -1.35, 0.08), rot=(math.radians(-10), math.radians(8), 2.2), n=48)
    finir_34(nom, cam, (0.07, 0.07, 0.93, 0.93), dessus=[lambda c: etincelle(c, 70, 96, 20)])

def eclat_profil(n=14, re=1.6, ri=1.12, a0=math.pi / 2, irreg=None):
    pts = []
    for i in range(2 * n):
        r = re if i % 2 == 0 else ri
        if irreg and i % 2 == 0:
            r *= irreg[(i // 2) % len(irreg)]
        a = a0 + math.pi * i / n
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts

def icone_x2_pieces(nom):
    m_ec = mat("Eclat", (255, 236, 120), ombre=(255, 170, 40), clair=(255, 248, 190), eclat=(255, 255, 240), degrade=0.10)
    # l'éclat derrière (plan XZ, face vers la caméra placée en -Y)
    pts = eclat_profil(12, 1.95, 1.4, irreg=[1.0, 0.86, 0.95, 0.82])
    o = prisme("Eclat", pts, 0, 0.12, m_ec, biseau=0.03)
    o.rotation_euler = (math.radians(90), 0, 0)
    o.location = (0.1, 0.8, 0.1)
    piece("PieceArriere", 0.95, 0.28, loc=(0.55, 0.3, 0.45), rot=(math.radians(84), 0, math.radians(28)))
    piece("PieceAvant", 1.05, 0.3, loc=(-0.35, -0.3, -0.35), rot=(math.radians(96), 0, math.radians(-30)))
    cam = camera(pos=(0, -14, 0), cible=(0, 0, 0), focale=70)
    finir_34(nom, cam, (0.06, 0.06, 0.94, 0.94), dessus=[lambda c: etincelle(c, 430, 420, 24), lambda c: etincelle(c, 74, 92, 18)])

# ----------------------------------------------------------------------------------------------------------------
# CADEAUX DE CONNEXION
# ----------------------------------------------------------------------------------------------------------------
def cadeau(prefixe, c_boite, c_ruban, l=1.7, h=1.25, gros=False):
    m_b = mat("Boite", c_boite[0], ombre=c_boite[1], clair=c_boite[2], eclat=c_boite[3], degrade=0.10)
    m_c = mat("CouvercleC", melange(c_boite[0], (255, 255, 255), 0.06), ombre=c_boite[1], clair=c_boite[2], eclat=c_boite[3], degrade=0.10)
    m_r = mat("Ruban", c_ruban[0], ombre=c_ruban[1], clair=c_ruban[2], eclat=c_ruban[3], degrade=0.06)
    m_r2 = mat("Ruban2", melange(c_ruban[0], c_ruban[1], 0.18), ombre=c_ruban[1], clair=c_ruban[2], eclat=c_ruban[3], degrade=0.06)
    hc = 0.34
    lc = l + 0.14
    boite(prefixe + "_boite", l, l, h, m_b, biseau=0.04, loc=(0, 0, h / 2))
    boite(prefixe + "_couvercle", lc, lc, hc, m_c, biseau=0.05, loc=(0, 0, h + hc / 2 - 0.04))
    w = 0.34
    boite(prefixe + "_rubanX", l + 0.03, w, h + 0.02, m_r, biseau=0.02, loc=(0, 0, h / 2))
    boite(prefixe + "_rubanY", w, l + 0.03, h + 0.02, m_r, biseau=0.02, loc=(0, 0, h / 2))
    boite(prefixe + "_rubanCX", lc + 0.03, w, hc + 0.03, m_r, biseau=0.02, loc=(0, 0, h + hc / 2 - 0.04))
    boite(prefixe + "_rubanCY", w, lc + 0.03, hc + 0.03, m_r, biseau=0.02, loc=(0, 0, h + hc / 2 - 0.04))
    top = h + hc - 0.04
    k = 1.22 if gros else 1.0
    # le nœud : deux boucles de ruban plat (anneaux ovales inclinés vers l'extérieur), un nœud central, deux pans
    R = 0.32 * k
    for s in (-1, 1):
        tore(prefixe + "_boucle%d" % s, R, 0.045 * k, m_r2, rz=0.18 * k, n=64,
             loc=(s * R * 1.2, 0.0, top + R * 0.7), rot=(math.radians(90), math.radians(-s * 18), math.radians(s * 38)), echelle=(1.4, 0.95, 1.0))
    sphere(prefixe + "_noeud", 0.2 * k, m_r, loc=(0, -0.02, top + 0.14 * k), echelle=(1.1, 0.95, 0.95))
    for s in (-1, 1):
        pts = ruban_queue(0, 0, math.radians(s * 34), 0.78 * k, 0.3 * k)
        o = prisme(prefixe + "_pan%d" % s, pts, 0, 0.04, m_r2, biseau=0.012)
        o.location = (0, -0.05, top + 0.005)

def icone_cadeau(nom, gros):
    if not gros:
        cadeau("Cadeau", ((66, 140, 255), (34, 70, 196), (130, 182, 255), (220, 236, 255)),
               ((255, 214, 64), (222, 130, 20), (255, 236, 140), (255, 252, 220)))
        cam = camera_34(cible=(0, 0, 1.0), azimut=-30, elevation=24)
        finir_34(nom, cam, (0.1, 0.06, 0.9, 0.94), dessus=[lambda c: etincelle(c, 428, 112, 20)])
    else:
        cadeau("Cadeau", (OR, OR_OMBRE, OR_CLAIR, OR_ECLAT), ((255, 52, 90), (160, 14, 54), (255, 130, 150), (255, 226, 232)),
               l=1.9, h=1.55, gros=True)
        cam = camera_34(cible=(0, 0, 1.1), azimut=-30, elevation=24)
        cadrer(cam, (0.13, 0.1, 0.87, 0.92))
        rendre(nom)
        cx, cy = projeter(cam, (0, 0, 1.1))
        finaliser(nom,
                  dessous=[lambda c: rayons(c, cx, cy, 256, (255, 238, 160), n=12, force=0.62, largeur=0.3, a0=math.pi / 2, r0=0.2),
                           lambda c: lueur(c, cx, cy, 245, (255, 196, 60), 0.55, 1.5)],
                  dessus=[lambda c: etincelle(c, 430, 96, 28), lambda c: etincelle(c, 72, 150, 20), lambda c: etincelle(c, 440, 400, 16),
                          lambda c: etincelle(c, 120, 430, 14)])

# ----------------------------------------------------------------------------------------------------------------
# MODES DE JEU : revolver + cible (normal), revolver + laurier + couronne (classé)
# ----------------------------------------------------------------------------------------------------------------
def revolver(prefixe, m_acier, m_acier2, m_poignee, m_detail, m_sombre):
    """Revolver dessiné de profil (canon vers +X), épaisseur en Z. Rend un Empty parent à placer/tourner."""
    piv = bpy.data.objects.new(prefixe, None)
    sc.collection.objects.link(piv)
    objs = []
    R90 = (0, math.radians(90), 0)
    objs.append(cylindre(prefixe + "_canon", 0.17, 1.95, m_acier, n=48, biseau=0.03, loc=(1.45, 0.64, 0), rot=R90))
    objs.append(cylindre(prefixe + "_bouche", 0.2, 0.16, m_acier2, n=48, biseau=0.03, loc=(2.38, 0.64, 0), rot=R90))
    objs.append(cylindre(prefixe + "_ame", 0.085, 0.02, m_sombre, n=32, biseau=0.0, loc=(2.465, 0.64, 0), rot=R90))
    objs.append(prisme(prefixe + "_nervure", [(0.42, 0.74), (2.3, 0.74), (2.3, 0.86), (0.42, 0.88)], -0.075, 0.075, m_acier2, biseau=0.025))
    objs.append(prisme(prefixe + "_guidon", [(2.08, 0.82), (2.3, 0.82), (2.3, 1.0), (2.18, 1.0)], -0.05, 0.05, m_acier2, biseau=0.02))
    objs.append(cylindre(prefixe + "_tige", 0.055, 0.8, m_acier2, n=24, biseau=0.015, loc=(0.92, 0.38, 0), rot=R90))
    objs.append(boite(prefixe + "_patte", 0.14, 0.24, 0.12, m_acier2, biseau=0.02, loc=(1.38, 0.44, 0)))
    carc = [(-0.66, 0.98), (0.55, 0.98), (0.55, 0.26), (0.14, 0.26), (0.02, 0.12), (-0.42, 0.12), (-0.7, 0.42), (-0.8, 0.74)]
    objs.append(prisme(prefixe + "_carcasse", carc, -0.17, 0.17, m_acier, biseau=0.04))
    bar = barillet_profil(0.38, encoche=0.11)
    o = prisme(prefixe + "_barillet", bar, -0.31, 0.31, m_acier2, biseau=0.05)
    o.rotation_euler = R90
    o.location = (0.02, 0.6, 0)
    objs.append(o)
    objs.append(prisme(prefixe + "_chien", [(-0.62, 0.92), (-0.74, 0.86), (-1.0, 1.1), (-0.96, 1.2), (-0.66, 1.05)], -0.08, 0.08, m_acier2, biseau=0.02))
    ge = [(0.08 + 0.36 * math.cos(2 * math.pi * i / 40), 0.1 + 0.3 * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    gi = [(0.08 + 0.26 * math.cos(2 * math.pi * i / 40), 0.1 + 0.2 * math.sin(2 * math.pi * i / 40)) for i in range(40)]
    objs.append(objet(prefixe + "_pontet", bm_anneau(ge, gi, -0.07, 0.07), m_acier2, biseau=0.025))
    objs.append(prisme(prefixe + "_detente", [(0.0, 0.16), (0.1, 0.16), (0.08, 0.02), (-0.02, -0.08), (-0.04, -0.04), (0.02, 0.04)], -0.05, 0.05, m_acier2, biseau=0.015))
    # crosse inclinée vers l'arrière (comme le Sheriff du jeu)
    pg = bez3((-0.04, 0.16), (-0.08, -0.32), (-0.32, -0.66), (-0.6, -0.98), 14)
    pg += bez3((-0.6, -0.98), (-0.78, -1.2), (-1.12, -1.16), (-1.2, -0.86), 12)[1:]
    pg += bez3((-1.2, -0.86), (-1.1, -0.44), (-0.92, 0.06), (-0.76, 0.42), 14)[1:]
    pg += [(-0.42, 0.3)]
    objs.append(prisme(prefixe + "_poignee", pg, -0.21, 0.21, m_poignee, biseau=0.07, seg=4))
    objs.append(cylindre(prefixe + "_medaillon", 0.1, 0.06, m_detail, n=32, biseau=0.02, loc=(-0.7, -0.44, 0.21)))
    for o in objs:
        o.parent = piv
    return piv

def laurier(prefixe, cx, cy, Rl, z0, m_f, m_f2, m_tige):
    """Couronne de laurier ouverte en haut : une tige en arc de chaque côté, feuilles alternées dedans / dehors."""
    a0, a1 = math.radians(-96), math.radians(44)
    N = 36
    k = 0
    for s in (1, -1):
        ext = [((Rl + 0.04) * math.cos(a0 + (a1 - a0) * i / N), (Rl + 0.04) * math.sin(a0 + (a1 - a0) * i / N)) for i in range(N + 1)]
        intr = [((Rl - 0.04) * math.cos(a0 + (a1 - a0) * i / N), (Rl - 0.04) * math.sin(a0 + (a1 - a0) * i / N)) for i in range(N + 1)]
        poly = ext + list(reversed(intr))
        poly = [(s * x + cx, y + cy) for x, y in poly]
        prisme("%s_tige%d" % (prefixe, s), poly, z0, z0 + 0.06, m_tige, biseau=0.015)
        nf = 7
        for i in range(nf):
            for cote, decal, spread, L, w in ((1, 0.15, 30, 0.6, 0.22), (-1, 0.65, -24, 0.48, 0.18)):
                a = a0 + (a1 - a0) * (i + decal) / nf
                if a > a1:
                    continue
                px, py = Rl * math.cos(a), Rl * math.sin(a)
                ang = a + math.pi / 2 - math.radians(spread)
                feu = []
                for j in range(13):
                    t = j / 12
                    feu.append((L * t, w * math.sin(math.pi * t) ** 0.75 * (1 - 0.35 * t)))
                feu += [(L * (1 - j / 12), -w * math.sin(math.pi * (1 - j / 12)) ** 0.75 * (1 - 0.35 * (1 - j / 12))) for j in range(1, 12)]
                feu = tourner2(feu, ang)
                feu = [(s * (x + px) + cx, y + py + cy) for x, y in feu]
                prisme("%s_f%d" % (prefixe, k), feu, z0 + 0.02 + 0.012 * (k % 3), z0 + 0.13 + 0.012 * (k % 3), [m_f, m_f2][k % 2], biseau=0.025)
                k += 1
        # feuille du bout de la tige
        ang = a1 + math.pi / 2
        L, w = 0.56, 0.2
        feu = [(L * j / 12, w * math.sin(math.pi * j / 12) ** 0.75 * (1 - 0.35 * j / 12)) for j in range(13)]
        feu += [(L * (1 - j / 12), -w * math.sin(math.pi * (1 - j / 12)) ** 0.75 * (1 - 0.35 * (1 - j / 12))) for j in range(1, 12)]
        feu = tourner2(feu, ang)
        px, py = Rl * math.cos(a1), Rl * math.sin(a1)
        feu = [(s * (x + px) + cx, y + py + cy) for x, y in feu]
        prisme("%s_bout%d" % (prefixe, s), feu, z0 + 0.03, z0 + 0.14, m_f, biseau=0.025)

def icone_mode(nom, classe):
    if not classe:
        m_acier = mat("Acier", (168, 182, 208), ombre=(86, 98, 130), clair=(206, 216, 234), eclat=(250, 252, 255))
        m_acier2 = mat("Acier2", (140, 154, 182), ombre=(72, 82, 112), clair=(190, 202, 224), eclat=(245, 248, 255))
        m_poi = mat("Poignee", (150, 84, 46), ombre=(92, 46, 24), clair=(186, 118, 72), eclat=(230, 180, 140))
        m_det = mat("Detail", OR, ombre=OR_OMBRE, eclat=OR_ECLAT)
        m_som = mat("Sombre", (40, 40, 52), ombre=(24, 24, 32), degrade=0.0)
        piv = revolver("Revolver", m_acier, m_acier2, m_poi, m_det, m_som)
        piv.location = (-0.45, -0.45, 0.6)
        piv.rotation_euler = (math.radians(-12), math.radians(-14), math.radians(12))
        # la cible (anneaux orange / crème, centre rouge), derrière en haut à droite
        orange = mat("Orange", (255, 121, 38), ombre=(200, 66, 14), clair=(255, 170, 90), eclat=(255, 226, 190))
        creme = mat("Creme", (255, 244, 226), ombre=(226, 196, 170), clair=(255, 255, 255), eclat=(255, 255, 255))
        rouge = mat("Centre", (255, 74, 54), ombre=(190, 30, 30), clair=(255, 140, 120), eclat=(255, 220, 210))
        for k, r in enumerate([1.5, 1.2, 0.9, 0.6, 0.3]):
            m = [orange, creme, orange, creme, rouge][k]
            cylindre("Anneau%d" % k, r, 0.16, m, n=96, biseau=0.035, loc=(0.75, 0.55, -0.9 + 0.05 * k))
        cam = camera(ortho=True, echelle=5.0, pos=(0, 0, 20), cible=(0, 0, 0))
        cadrer(cam, (0.05, 0.06, 0.95, 0.94))
        rendre(nom)
        finaliser(nom)
    else:
        m_or = mat("Or", OR, ombre=OR_OMBRE, clair=OR_CLAIR, eclat=OR_ECLAT)
        m_or2 = mat("Or2", (246, 176, 36), ombre=(196, 96, 18), clair=OR_CLAIR, eclat=OR_ECLAT)
        m_poi = mat("Poignee", (150, 72, 232), ombre=(80, 30, 150), clair=(190, 140, 255), eclat=(236, 220, 255))
        m_det = mat("Detail", (255, 255, 255), ombre=(180, 170, 220), eclat=(255, 255, 255))
        m_som = mat("Sombre", (52, 20, 70), ombre=(30, 10, 44), degrade=0.0)
        piv = revolver("Revolver", m_or, m_or2, m_poi, m_det, m_som)
        piv.location = (-0.45, -0.5, 0.6)
        piv.rotation_euler = (math.radians(-12), math.radians(-14), math.radians(12))
        # médaillon violet cerclé d'or + laurier doré + couronne du classement
        cx, cy = 0.62, 0.5
        m_vio = mat("Violet", (122, 52, 214), ombre=(70, 22, 140), degrade=0.24)
        cylindre("Disque", 1.32, 0.16, m_vio, n=96, biseau=0.0, loc=(cx, cy, -0.9))
        objet("Cerclage", bm_anneau(cercle(1.46, 96, cx, cy), cercle(1.28, 96, cx, cy), -0.95, -0.7), m_or, biseau=0.035)
        m_f = mat("Feuille", (250, 190, 40), ombre=(200, 100, 18), clair=OR_CLAIR, eclat=OR_ECLAT)
        m_f2 = mat("Feuille2", (236, 162, 30), ombre=(186, 86, 14), clair=OR_CLAIR, eclat=OR_ECLAT)
        laurier("Laurier", cx, cy, 1.68, -1.2, m_f, m_f2, m_or2)
        couronne3d("Couronne", 0.8, cy + 1.62, -0.4, m_or, m_bandeau=m_or2,
                   m_gemme=mat("GemmeV", (190, 110, 255), ombre=(100, 40, 190), eclat=(250, 240, 255)))
        cam = camera(ortho=True, echelle=5.0, pos=(0, 0, 20), cible=(0, 0, 0))
        cadrer(cam, (0.05, 0.05, 0.95, 0.95))
        rendre(nom)
        finaliser(nom, dessus=[lambda c: etincelle(c, 70, 120, 20)])

# ----------------------------------------------------------------------------------------------------------------
# Registre
# ----------------------------------------------------------------------------------------------------------------
ICONES = {}
for _r in ("IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "DIAMOND", "SIXSHOOTER"):
    ICONES["rang_" + _r] = (lambda r: (lambda nom: icone_rang(nom, r)))(_r)
ICONES["piece"] = icone_piece
ICONES["pieces_1"] = icone_pieces_1
ICONES["pieces_2"] = icone_pieces_2
ICONES["pieces_3"] = icone_pieces_3
ICONES["pieces_4"] = icone_pieces_4
ICONES["pieces_5"] = icone_pieces_5
ICONES["passe_premium"] = lambda nom: icone_passe(nom, True)
ICONES["passe_gratuit"] = lambda nom: icone_passe(nom, False)
ICONES["saut_1"] = lambda nom: icone_saut(nom, False)
ICONES["saut_10"] = lambda nom: icone_saut(nom, True)
ICONES["starter_pack"] = icone_starter_pack
ICONES["x2_pieces"] = icone_x2_pieces
ICONES["cadeau"] = lambda nom: icone_cadeau(nom, False)
ICONES["cadeau_gros"] = lambda nom: icone_cadeau(nom, True)
ICONES["mode_normal"] = lambda nom: icone_mode(nom, False)
ICONES["mode_classe"] = lambda nom: icone_mode(nom, True)

def planche(noms):
    """Toutes les icônes sur une grille (ordre du registre ICONES, de gauche à droite puis de haut en bas) : en 256 px
    sur fond sombre, et dessous en 64 px sur fond sombre, sur fond clair et sur fond orange (lisibilité en petit)."""
    col = 6
    cw, ch = 272, 352
    lignes = (len(noms) + col - 1) // col
    P = np.zeros((lignes * ch + 8, col * cw + 8, 3), np.float32)
    P[:] = (18, 18, 24)
    for i, n in enumerate(noms):
        chemin = os.path.join(SORTIE, n + ".png")
        if not os.path.exists(chemin):
            continue
        im = lire_png(chemin)
        rgb, a = im[..., :3] * 255, im[..., 3]
        x0 = 8 + (i % col) * cw
        y0 = 8 + (i // col) * ch
        P[y0:y0 + ch - 8, x0:x0 + cw - 8] = (40, 42, 56)
        for taille, ox, oy, fond in ((256, 4, 4, None), (64, 12, 272, (24, 26, 34)), (64, 98, 272, (236, 238, 244)),
                                     (64, 184, 272, (255, 150, 60))):
            k = TAILLE // taille
            r2 = (rgb * a[..., None]).reshape(taille, k, taille, k, 3).mean(axis=(1, 3))
            a2 = a.reshape(taille, k, taille, k).mean(axis=(1, 3))
            zone = P[y0 + oy:y0 + oy + taille, x0 + ox:x0 + ox + taille]
            if fond is not None:
                zone[:] = fond
            zone[:] = r2 + zone * (1 - a2[..., None])
    ecrire_png(os.path.join(SORTIE, "planche.png"), P)

def principal():
    regler_rendu()
    texture_face_piece()
    noms = CHOIX or list(ICONES.keys())
    for n in noms:
        t0 = time.time()
        scene_neuve()
        _cache_piece.clear()
        ICONES[n](n)
        print("ICONE", n, "%.1f s" % (time.time() - t0))
    planche([n for n in ICONES.keys() if os.path.exists(os.path.join(SORTIE, n + ".png"))])

if __name__ == "__main__":
    principal()
