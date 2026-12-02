"""
SIX SHOTS — Couteau baïonnette + bras low-poly de la vue FPS, générés par script dans Blender.
Lancer :  blender --background --factory-startup --python couteau.py -- <dossier_rendus> <dossier_fbx>
Produit <dossier_fbx>/Knife.fbx (-> « KnifeMesh ») et <dossier_fbx>/Bras.fbx (-> « BrasMesh »).

Convention : X = droite, Y négatif = vers l'avant (la lame), Z = haut (le dos de la lame). 1 unité ≈ 1 stud.
Zones dans les noms (Acier, Clair, Corps, Crosse, Fonce, Neon, Peau) = couleurs dans le jeu.
« Marqueur_* » = repères pour le jeu (supprimés en jeu).
Le rendu « couteau_jeu.png » reproduit la caméra du jeu (FOV 80) avec les MÊMES valeurs que ArenaJeu
(COUTEAU_MAIN, COUTEAU_DIR, bras) : on le compare à la capture.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER = args[0] if len(args) > 0 else os.path.join(ICI, "rendus")
SORTIE = args[1] if len(args) > 1 else ICI
os.makedirs(DOSSIER, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ------------------------------------------------------------------ valeurs du jeu (identiques à ArenaJeu)
COUTEAU_MAIN = Vector((0.98, -0.92, -2.65))        # main droite, coordonnées caméra Roblox
COUTEAU_DIR = Vector((-0.95, -0.22, -0.25))       # direction de la lame (caméra Roblox)
BRAS_DROIT_DIR = Vector((0.6, -0.75, 1.2))        # de la main vers le coude
BRAS_DROIT_DECALAGE = Vector((0.24, 0.14, 0.05))  # la main un peu au-dessus de la prise (cache le manche)
BRAS_GAUCHE_MAIN = Vector((-1.45, -1.35, -1.85))
BRAS_GAUCHE_DIR = Vector((-0.8, -0.9, 1.2))
FOV = 80

# ------------------------------------------------------------------ matériaux (aperçu)
def materiau(nom, rgb, metal=0.0, rugosite=0.5):
    m = bpy.data.materials.new(nom)
    m.diffuse_color = (*rgb, 1.0)
    m.metallic = metal
    m.roughness = rugosite
    try:
        m.use_nodes = True
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rugosite
    except Exception:
        pass
    return m

# ordre = priorité quand un nom contient plusieurs zones
MAT = {
    "Fonce": materiau("Fonce", (0.02, 0.02, 0.022), 0.1, 0.6),
    "Neon": materiau("Neon", (0.35, 0.37, 0.4), 1.0, 0.3),
    "Reflet": materiau("Reflet", (1.0, 1.0, 1.0), 0.0, 0.1),
    "Clair": materiau("Clair", (0.95, 0.96, 0.98), 1.0, 0.08),
    "Poli": materiau("Poli", (0.86, 0.88, 0.91), 1.0, 0.1),
    "Acier": materiau("Acier", (0.55, 0.57, 0.6), 1.0, 0.32),
    "Corps": materiau("Corps", (0.04, 0.04, 0.045), 0.4, 0.45),
    "Crosse": materiau("Crosse", (0.025, 0.025, 0.028), 0.0, 0.7),
    "Peau": materiau("Peau", (0.45, 0.25, 0.15), 0.0, 0.8),
    "Rouge": materiau("Rouge", (0.42, 0.06, 0.03), 0.0, 0.55),
}

def zone(nom):
    for z in MAT:
        if z in nom:
            return MAT[z]
    return MAT["Corps"]

COUTEAU, BRAS, DECOUPES = [], [], []
CIBLE = COUTEAU

def lier(o):
    bpy.context.collection.objects.link(o)
    return o

def finir(o, nom, biseau=0.0, segments=3, angle=40):
    o.name = nom
    o.data.name = nom
    if biseau > 0:
        b = o.modifiers.new("Biseau", "BEVEL")
        b.width = biseau
        b.segments = segments
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(angle)
    o.data.materials.append(zone(nom))
    CIBLE.append(o)
    return o

def profil(nom, points, epaisseur, biseau=0.02, segments=3, x=0.0):
    """Silhouette (y, z) épaissie sur l'axe X puis arrondie."""
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, z)) for (y, z) in points]
    bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = lier(bpy.data.objects.new(nom, me))
    s = o.modifiers.new("Epaisseur", "SOLIDIFY")
    s.thickness = epaisseur
    s.offset = 0
    return finir(o, nom, biseau, segments)

def boite(nom, taille, pos, rot=(0, 0, 0), biseau=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object
    o.scale = taille
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finir(o, nom, biseau, 2)

def creuser_ovale(cible, ry, rz, pos):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=0.5, location=pos, rotation=(0, math.radians(90), 0))
    c = bpy.context.active_object
    c.scale = (rz, ry, 1)  # après rotation : local X = hauteur (Z monde), local Y = long de la lame, local Z = épaisseur
    c.name = "Decoupe"
    c.hide_render = True
    DECOUPES.append(c)
    m = cible.modifiers.new("Creux", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = c
    for mod in list(cible.modifiers):
        if mod.type == "BEVEL":
            cible.modifiers.move(cible.modifiers.find(mod.name), len(cible.modifiers) - 1)

def marqueur(nom, pos):
    bpy.ops.mesh.primitive_cube_add(size=0.02, location=pos)
    o = bpy.context.active_object
    o.name = "Marqueur_" + nom
    o.data.name = o.name
    o.data.materials.append(MAT["Fonce"])
    o.hide_render = True
    CIBLE.append(o)

# ================================================================== LE COUTEAU
CIBLE = COUTEAU
# Couteau relevé point par point sur la capture du 02/12 (Screenshots 2026-12-02 005310, « Vanilla Knife ») :
# s = distance depuis la garde, t = distance depuis le dos, en pixels de la capture, puis K = unités par pixel.
# En jeu, Z+ est EN BAS de l'écran : le côté tranchant (dents + gros anneau) est donc en Z+, le dos en Z-.
TALON, BOUT_Y = -0.34, -2.3
K = 0.002016
DOS = -0.30                                  # ligne du dos (t = 0)
def P(s, t):
    return (TALON - s * K, DOS + t * K)

# --- lame : dos droit + petite encoche près de la garde, contre-tranchant qui descend vers la pointe,
# ventre qui remonte vers la pointe, petite marche, 8 dents de scie, fil droit jusqu'à la garde.
clip = [P(415, 0), P(590, 15), P(765, 42), P(880, 85)]
POINTE = P(972, 142)
ventre = [P(900, 185), P(800, 225), P(700, 250), P(637, 259), P(590, 261), P(572, 262)]
pts = [P(0, 0), P(12, 0), P(16, 12), P(32, 12), P(36, 0)] + clip + [POINTE] + ventre
y0, y1, base, creux, n = P(560, 0)[0], P(356, 0)[0], DOS + 246 * K, 0.034, 8
pas = (y1 - y0) / n
pts.append((y0, base))
for i in range(n):  # dents de scie (creusées dans le fil)
    pts += [(y0 + pas * (i + 0.62), base - creux), (y0 + pas * (i + 1), base)]
pts += [P(0, 241)]
lame = profil("Acier_Lame", pts, 0.055, biseau=0.01)

def prisme(contour, demi=0.3):
    """Volume caché (contour (y, z) extrudé sur X) qui sert d'outil de découpe."""
    me = bpy.data.meshes.new("Decoupe")
    bm = bmesh.new()
    bas = [bm.verts.new((-demi, y, z)) for (y, z) in contour]
    haut = [bm.verts.new((demi, y, z)) for (y, z) in contour]
    bm.faces.new(bas)
    bm.faces.new(list(reversed(haut)))
    for i in range(len(contour)):
        j = (i + 1) % len(contour)
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    c = lier(bpy.data.objects.new("Decoupe", me))
    c.hide_render = True
    DECOUPES.append(c)
    return c

def booleen(cible, outil, operation):
    m = cible.modifiers.new("Bool", "BOOLEAN")
    m.operation = operation
    m.object = outil
    for mod in list(cible.modifiers):
        if mod.type == "BEVEL":
            cible.modifiers.move(cible.modifiers.find(mod.name), len(cible.modifiers) - 1)

# fente arrondie (pas un ovale) au milieu de la lame
fy, fz = P(347, 134)
def contour_fente(cy, cz, longueur, hauteur):
    r = hauteur / 2
    demi = longueur / 2 - r
    c = []
    for i in range(13):
        a = -math.pi / 2 + math.pi * i / 12
        c.append((cy - demi - r * math.cos(a), cz + r * math.sin(a)))
    for i in range(13):
        a = math.pi / 2 + math.pi * i / 12
        c.append((cy + demi - r * math.cos(a), cz + r * math.sin(a)))
    return c
outil_fente = prisme(contour_fente(fy, fz, 0.19, 0.09))
booleen(lame, outil_fente, "DIFFERENCE")
# silhouette exacte de la lame (pour garder les reflets à l'intérieur)
outil_silhouette = prisme(pts, 0.2)

# VRAIE LAME : grand biseau poli (côté tranchant, sur ~45 % de la hauteur) jusqu'à la pointe ;
# le haut de la lame reste en acier satiné. Le biseau suit le fil (au fond des dents sur la partie dentée).
fil_biseau = [P(40, 241), P(356, 243)]
fil_biseau += [(y0, base - creux - 0.004), (y0 + 0.005, base - 0.004)]
fil_biseau += [P(575, 258), P(637, 256), P(700, 247), P(800, 222), P(900, 182), P(960, 148)]
ligne_biseau = [P(930, 120), P(700, 128), P(400, 132), P(120, 134), P(40, 140)]
profil("Poli_Biseau", fil_biseau + ligne_biseau, 0.059, biseau=0.0)

# BANDES DE REFLET (soleil) : 6 traits en biais, invisibles au repos ; le jeu les allume l'une après
# l'autre selon l'angle de la lame et du soleil -> un reflet qui glisse sur l'acier.
for i, s0 in enumerate((95, 205, 455, 575, 700, 830)):
    bande = profil("Reflet_%d" % (i + 1), [P(s0, -30), P(s0 + 34, -30), P(s0 + 34 + 90, 300), P(s0 + 90, 300)], 0.066, biseau=0.0)
    booleen(bande, outil_silhouette, "INTERSECT")
    booleen(bande, outil_fente, "DIFFERENCE")
    bande.hide_render = True

# biseaux brillants : contre-tranchant (entre la courbe du dos et la ligne droite vers la pointe)
# et fil du ventre (bande fine de la pointe jusqu'à la marche)
profil("Clair_ContreTranchant", clip + [POINTE, P(800, 95), P(600, 40)], 0.062, biseau=0.0)
fil_ext = [POINTE] + ventre[:-1]
fil_int = [(y, z - 0.036) for (y, z) in reversed(ventre[:-1])]
profil("Clair_Fil", fil_ext + fil_int + [P(955, 140)], 0.062, biseau=0.0)

# --- garde noire : barre fine qui dépasse un peu côté dos (petit crochet) et descend côté tranchant
# jusqu'au gros anneau.
GY0, GY1 = -0.30, -0.37
profil("Fonce_Garde", [(GY0, DOS - 0.06), (GY0, 0.27), (GY1, 0.27), (GY1, DOS - 0.06)], 0.13, biseau=0.02)
bpy.ops.mesh.primitive_torus_add(major_radius=0.042, minor_radius=0.014, major_segments=20, minor_segments=8,
                                 location=(0, -0.335, DOS - 0.095), rotation=(0, math.radians(90), 0))
finir(bpy.context.active_object, "Fonce_Crochet")
# gros anneau côté tranchant, un peu tourné (on voit le trou en ellipse sur la capture)
bpy.ops.mesh.primitive_torus_add(major_radius=0.125, minor_radius=0.036, major_segments=36, minor_segments=12,
                                 location=(0, -0.29, 0.39),
                                 rotation=(0, math.radians(90), math.radians(-55)))
finir(bpy.context.active_object, "Fonce_Anneau")

# --- manche rouge uni (plat, presque aussi haut que la lame), pommeau noir
profil("Rouge_Manche", [(GY0, -0.25), (-0.1, -0.235), (0.1, -0.225), (0.32, -0.215),
                         (0.32, 0.15), (0.1, 0.16), (-0.1, 0.17), (GY0, 0.18)], 0.2, biseau=0.05, segments=4)
profil("Fonce_Pommeau", [(0.31, -0.23), (0.4, -0.22), (0.43, -0.03), (0.4, 0.16), (0.31, 0.17)], 0.22, biseau=0.03)

PRISE = (0, 0.0, 0)
marqueur("Prise", PRISE)
marqueur("Bout", (0, BOUT_Y, 0))
marqueur("Haut", (0, 0.0, 1.0))

# ================================================================== LE BRAS (low-poly, facettes)
CIBLE = BRAS
def tube_carre(nom, sections, biseau=0.03):
    """sections = [(y, largeur, hauteur, chanfrein, dz)] : rectangle aux coins chanfreinés (8 sommets),
    décalé en hauteur de dz. Grandes faces planes + petits chanfreins = low-poly lisse de la capture."""
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    rings = []
    for (yy, w, h, c, dz) in sections:
        x, z = w / 2, h / 2
        coins = [(x - c, z), (x, z - c), (x, -z + c), (x - c, -z), (-x + c, -z), (-x, -z + c), (-x, z - c), (-x + c, z)]
        rings.append([bm.verts.new((px, yy, pz + dz)) for (px, pz) in coins])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(8):
            bm.faces.new((r0[k], r0[(k + 1) % 8], r1[(k + 1) % 8], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = lier(bpy.data.objects.new(nom, me))
    return finir(o, nom, biseau, 2, 30)

# BRAS façon Roblox (capture du 02/12) : un BLOC CARRÉ, presque aussi épais que large, arêtes nettes
# (tout petit chanfrein), qui ne s'affine pas. La main = le bout plat du bloc, d'où sort le couteau.
# Main en Y = 0 (bout du bloc en Y = -0.42), coude vers +Y.
tube_carre("Peau_Bras", [
    (-0.2, 0.96, 0.93, 0.045, 0.0),    # bout plat (la main)
    (4.8, 1.0, 0.97, 0.045, 0.0),      # coude (hors écran)
], biseau=0.018)

marqueur("Main", (0, 0, 0))
marqueur("Coude", (0, 4.8, 0))
marqueur("Haut", (0, 0, 1.0))

for d in DECOUPES:
    d.hide_set(True)

# tout lissé par angle : grandes faces planes, chanfreins doux
for o in COUTEAU + BRAS:
    if not o.name.startswith("Marqueur"):
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(22 if o in BRAS else 35))
        except Exception:
            try:
                bpy.ops.object.shade_smooth_by_angle(angle=math.radians(22 if o in BRAS else 35))
            except Exception:
                pass

# ------------------------------------------------------------------ export FBX (avant de déplacer quoi que ce soit)
def exporter(objets, chemin):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objets:
        o.hide_set(False)
        o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=chemin, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
        mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z", axis_up="Y", bake_space_transform=True,
    )

exporter(COUTEAU, os.path.join(SORTIE, "Knife.fbx"))
exporter(BRAS, os.path.join(SORTIE, "Bras.fbx"))

# ------------------------------------------------------------------ rendus
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
for moteur in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"):
    try:
        scene.render.engine = moteur
        break
    except Exception:
        continue
world = bpy.data.worlds.new("Fond")
scene.world = world
try:
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.6, 0.68, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
except Exception:
    world.color = (0.55, 0.6, 0.68)

def lumiere(p, e, cible=(0, 0, 0)):
    bpy.ops.object.light_add(type="AREA", location=p)
    l = bpy.context.active_object
    l.data.energy = e
    l.data.size = 3
    l.rotation_euler = (Vector(cible) - Vector(p)).to_track_quat("-Z", "Y").to_euler()

def camera(nom, pos, cible, ortho=None):
    bpy.ops.object.camera_add(location=pos)
    cam = bpy.context.active_object
    cam.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    return cam

def rendre(cam, fichier):
    scene.camera = cam
    scene.render.filepath = os.path.join(DOSSIER, fichier)
    bpy.ops.render.render(write_still=True)

def montrer(objets, oui):
    for o in objets:
        if not o.name.startswith("Marqueur"):
            o.hide_render = not oui

# 1) profil du couteau et du bras
lumiere((3, 1, 3), 500)
lumiere((-3, -2, 2), 300)
montrer(BRAS, False)
rendre(camera("CamCote", (5, -0.7, 0.15), (0, -0.7, 0.15), ortho=3.2), "couteau_cote.png")
montrer(BRAS, True)
montrer(COUTEAU, False)
rendre(camera("CamBras", (3.2, -2.2, 2.0), (0, 1.2, 0)), "bras_34.png")
montrer(COUTEAU, True)

# 2) vue « comme en jeu » : caméra Roblox à l'origine (Roblox X, Y, Z) -> Blender (X, -Z, Y)
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
# modèle Blender -> repère local Roblox de l'arme (même résultat que l'import FBX + les marqueurs)
L = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

def repere(pos, X, Y, Z):
    return Matrix(((X.x, Y.x, Z.x, pos.x), (X.y, Y.y, Z.y, pos.y), (X.z, Y.z, Z.z, pos.z), (0, 0, 0, 1)))

def look_at(pos, cible, haut=Vector((0, 1, 0))):
    """CFrame.lookAt de Roblox."""
    look = (cible - pos).normalized()
    droite = look.cross(haut).normalized()
    h = droite.cross(look)
    return repere(pos, droite, h, -look)

def couteau_rot():
    d = COUTEAU_DIR.normalized()
    z = -d
    face = Vector((0, 0, 1))
    x = (face - d * face.dot(d)).normalized()
    return repere(Vector((0, 0, 0)), x, z.cross(x), z)

def placer(objets, F, origine):
    for o in objets:
        o.matrix_world = C @ F @ L @ Matrix.Translation(-Vector(origine)) @ o.matrix_world

def dupliquer(objets):
    copies = []
    for o in objets:
        c = o.copy()
        c.data = o.data.copy()
        bpy.context.collection.objects.link(c)
        copies.append(c)
    return copies

bpy.context.view_layer.update()
F_couteau = Matrix.Translation(COUTEAU_MAIN) @ couteau_rot()
bras_gauche = []
for o in dupliquer(BRAS):
    if "Poing" in o.name:
        bpy.data.objects.remove(o, do_unlink=True)  # le bras gauche n'a pas de poing
    else:
        bras_gauche.append(o)
placer(COUTEAU, F_couteau, PRISE)
MAIN_D = COUTEAU_MAIN + BRAS_DROIT_DECALAGE
placer(BRAS, look_at(MAIN_D, MAIN_D - BRAS_DROIT_DIR), (0, 0, 0))
placer(bras_gauche, look_at(BRAS_GAUCHE_MAIN, BRAS_GAUCHE_MAIN - BRAS_GAUCHE_DIR), (0, 0, 0))

lumiere((2, -2, 3), 250, (0.5, 2, -0.8))
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(40), math.radians(-25), math.radians(20)))
bpy.context.active_object.data.energy = 2.5
lumiere((-2, 1, 2), 120, (0.5, 2, -0.8))
bpy.ops.object.camera_add(location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
camjeu = bpy.context.active_object
camjeu.data.sensor_fit = "VERTICAL"
camjeu.data.angle = math.radians(FOV)
camjeu.data.clip_start = 0.05
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
rendre(camjeu, "couteau_jeu.png")

# ------------------------------------------------------------------ aperçu du LANCER (variable d'env. LANCER=1)
# Recopie de CLES_LANCER / poseCles d'ArenaJeu : à garder identique si on change le geste dans le jeu.
if os.environ.get("LANCER"):
    CLES = [
        (0.00, 0.2, -1.3, 0.3, -0.9, 0.2, 0.35), (0.13, 0.03, -0.14, 0.05, 0.08, 0, 0.1),
        (0.22, -0.05, 0.14, -0.05, 0.3, 0, -0.32), (0.36, 0.07, -0.12, 0.06, -0.12, 0.05, 0.08),
        (0.54, 0.02, -0.02, 0.02, 0, 0, 0), (0.66, -0.03, 0.11, -0.02, 0.06, 0, -0.05),
        (0.70, -0.03, 0.1, -0.02, 0.05, 0, -0.04), (0.80, 0.03, -0.14, 0.06, -0.14, 0, 0.14),
        (0.91, -0.01, 0.03, 0, 0.04, 0, -0.03), (1.00, 0, 0, 0, 0, 0, 0),
    ]
    def cfr(x, y, z, rx, ry, rz):
        return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(rx, 4, "X")
                @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rz, 4, "Z"))
    def pose(p):
        p = max(0.0, min(1.0, p))
        i = 0
        while i < len(CLES) - 2 and p > CLES[i + 1][0]:
            i += 1
        a, b = CLES[i], CLES[i + 1]
        av, ap = CLES[max(0, i - 1)], CLES[min(len(CLES) - 1, i + 2)]
        u = max(0.0, min(1.0, (p - a[0]) / max(1e-4, b[0] - a[0])))
        v = []
        for k in range(1, 7):
            p0, p1, p2, p3 = av[k], a[k], b[k], ap[k]
            v.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                            + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
        return cfr(*v)
    def lerp_cf(A, B, u):
        ta, ra, _ = A.decompose()
        tb, rb, _ = B.decompose()
        return Matrix.Translation(ta.lerp(tb, u)) @ ra.slerp(rb, u).to_matrix().to_4x4()
    T = Matrix.Translation(COUTEAU_MAIN)
    Ti = Matrix.Translation(-COUTEAU_MAIN)
    Ci = C.inverted()
    base_c = {o: o.matrix_world.copy() for o in COUTEAU}
    base_b = {o: o.matrix_world.copy() for o in BRAS}
    # centre du couteau dans le repère de la main (comme vue.pivot) : 40 % de la prise vers la pointe
    piv = COUTEAU_DIR.normalized() * 2.3 * 0.4
    scene.render.resolution_x, scene.render.resolution_y = 960, 540
    for k, p in enumerate((0.08, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)):
        anim = pose(p)
        if 0.22 < p < 0.7:
            u = (p - 0.22) / 0.48
            arc = Matrix.Translation((-0.22 * math.sin(math.pi * u), 0.85 * 4 * u * (1 - u), -0.12 * math.sin(math.pi * u)))
            tourne = (Matrix.Translation(piv) @ Matrix.Rotation(0.35 * math.sin(math.pi * u), 4, "Y")
                      @ Matrix.Rotation(-math.pi * 4 * u, 4, "Z") @ Matrix.Translation(-piv))
            vol = arc @ lerp_cf(pose(0.22), pose(0.7), u) @ tourne
        else:
            vol = anim
        for o, m0 in base_c.items():
            o.matrix_world = C @ T @ vol @ Ti @ Ci @ m0
        for o, m0 in base_b.items():
            o.matrix_world = C @ T @ anim @ Ti @ Ci @ m0
        rendre(camjeu, "lancer_%d.png" % k)
print("SIX SHOTS : couteau", len(COUTEAU), "bras", len(BRAS), "- moteur", scene.render.engine)
