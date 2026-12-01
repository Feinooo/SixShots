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
COUTEAU_MAIN = Vector((0.8, -0.52, -1.7))        # main droite, coordonnées caméra Roblox
COUTEAU_DIR = Vector((-0.95, -0.22, -0.25))       # direction de la lame (caméra Roblox)
BRAS_DROIT_DIR = Vector((0.8, -0.6, 0.9))        # de la main vers le coude
BRAS_DROIT_DECALAGE = Vector((0.06, 0.15, 0.0))  # la main un peu au-dessus de la prise (cache le manche)
BRAS_GAUCHE_MAIN = Vector((-1.3, -1.18, -1.07))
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
    "Clair": materiau("Clair", (0.95, 0.96, 0.98), 1.0, 0.12),
    "Acier": materiau("Acier", (0.78, 0.8, 0.83), 1.0, 0.18),
    "Corps": materiau("Corps", (0.04, 0.04, 0.045), 0.4, 0.45),
    "Crosse": materiau("Crosse", (0.025, 0.025, 0.028), 0.0, 0.7),
    "Peau": materiau("Peau", (0.45, 0.25, 0.15), 0.0, 0.8),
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
DOS, FIL, TALON, BOUT_Y = 0.2, -0.3, -0.34, -2.3

# --- lame (comme la capture) : DOS droit avec des dents fines près de la garde, la POINTE est sur la ligne
# du dos ; le FIL fait un gros ventre qui remonte jusqu'à la pointe. En jeu le dos est en bas.
POINTE_Z = DOS - 0.04
pts = [(TALON, FIL + 0.02), (TALON, DOS)]
y = -0.62
pts.append((y, DOS))
for i in range(12):  # dents fines
    pts += [(y - 0.032, DOS + 0.045), (y - 0.046, DOS)]
    y -= 0.046
pts += [(-1.95, DOS), (-2.12, DOS - 0.01), (BOUT_Y, POINTE_Z)]
bord = []  # le fil, de la pointe vers le talon (ventre)
for i in range(1, 15):
    u = 1 - i / 14
    yy = -0.95 + (BOUT_Y + 0.95) * u
    bord.append((yy, FIL + (POINTE_Z - FIL) * (u ** 1.9)))
bord += [(-0.6, FIL), (TALON + 0.03, FIL)]
pts += bord
lame = profil("Acier_Lame", pts, 0.055, biseau=0.012)
creuser_ovale(lame, 0.15, 0.045, (0, -0.9, -0.02))

# biseau brillant le long du fil (bande claire de 0.08)
fil_int = [(yy, zz + 0.08) for (yy, zz) in bord[:-1]]
fil_pts = [(BOUT_Y + 0.03, POINTE_Z - 0.01)] + bord[1:-1] + list(reversed(fil_int[1:]))
profil("Clair_Fil", fil_pts, 0.062, biseau=0.0)
# filet le long du dos (lumineux pour les skins à néon)
profil("Neon_Gouttiere", [(-1.3, DOS - 0.07), (-2.0, DOS - 0.07), (-2.02, DOS - 0.05), (-1.3, DOS - 0.045)], 0.06, biseau=0.0)

# --- garde : dépasse côté FIL ; anneau côté DOS, collé à la garde
profil("Corps_Garde", [(-0.3, FIL - 0.16), (-0.3, DOS + 0.05), (-0.37, DOS + 0.05), (-0.37, FIL - 0.16)], 0.15, biseau=0.025)
bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.033, major_segments=32, minor_segments=10,
                                 location=(0, -0.24, DOS + 0.17), rotation=(0, math.radians(90), 0))
finir(bpy.context.active_object, "Corps_Anneau")

# --- manche noir arrondi, anneaux en relief, pommeau
profil("Crosse_Manche", [(-0.37, 0.15), (-0.1, 0.16), (0.1, 0.155), (0.3, 0.14),
                          (0.3, -0.15), (0.1, -0.165), (-0.1, -0.17), (-0.37, -0.16)], 0.22, biseau=0.07, segments=4)
for yy in (-0.2, -0.04, 0.12):
    profil("Fonce_Strie", [(yy - 0.022, 0.172), (yy + 0.022, 0.17), (yy + 0.022, -0.182), (yy - 0.022, -0.184)], 0.245, biseau=0.015)
profil("Corps_Pommeau", [(0.28, 0.15), (0.4, 0.14), (0.42, 0.0), (0.4, -0.15), (0.28, -0.16)], 0.24, biseau=0.03)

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

# BRAS + MAIN d'un seul tenant (pas de couture au poignet) : gros bloc plus large que haut,
# grandes faces planes, chanfreins doux. La main (Y < 0.3) est un peu plus large que le poignet,
# sans doigts, avec un bout franc (comme la capture). Main en Y = 0, coude vers +Y.
tube_carre("Peau_Bras", [
    (-0.46, 0.66, 0.5, 0.14, -0.03),   # bout de la main (jointures)
    (-0.32, 0.72, 0.56, 0.13, -0.01),
    (0.05, 0.74, 0.58, 0.12, 0.0),     # paume
    (0.32, 0.7, 0.54, 0.11, 0.0),      # poignet
    (0.75, 0.77, 0.58, 0.12, 0.01),
    (1.6, 0.92, 0.68, 0.15, 0.03),
    (3.2, 1.06, 0.78, 0.17, 0.04),
    (4.8, 1.14, 0.84, 0.18, 0.04),     # coude (hors écran)
], biseau=0.03)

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
print("SIX SHOTS : couteau", len(COUTEAU), "bras", len(BRAS), "- moteur", scene.render.engine)
