"""
SIX SHOTS — Sheriff futuriste, généré par script dans Blender.
Lancer :  blender --background --python sheriff.py -- <dossier_rendus> <fichier.fbx>

Convention : X = droite, Y négatif = vers l'avant (le canon), Z = haut. 1 unité ≈ 1 stud.
Chaque objet a dans son nom une ZONE (Corps, Bordure, Crosse, Neon, Fonce) :
le jeu s'en sert pour appliquer les couleurs des skins.
Les objets « Marqueur_* » servent au jeu pour placer l'arme (bout du canon, prise, haut,
centre du barillet, ligne de visée) puis sont supprimés.
Tout ce qui commence par « Barillet » tourne pendant la recharge.
"""
import bpy, math, os, sys

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DOSSIER = args[0] if len(args) > 0 else os.path.join(os.path.dirname(__file__), "rendus")
FBX = args[1] if len(args) > 1 else os.path.join(os.path.dirname(__file__), "Sheriff.fbx")
os.makedirs(DOSSIER, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ------------------------------------------------------------------ matériaux
def materiau(nom, rgb, metal=0.0, rugosite=0.5, emission=0.0):
    m = bpy.data.materials.new(nom)
    m.diffuse_color = (*rgb, 1.0)
    m.metallic = metal
    m.roughness = rugosite
    try:
        m.use_nodes = True
    except Exception:
        pass
    try:
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rugosite
        if emission > 0:
            bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission
    except Exception:
        pass
    return m

MAT = {
    "Corps": materiau("Corps", (0.07, 0.075, 0.085), 0.6, 0.35),
    "Bordure": materiau("Bordure", (0.62, 0.64, 0.68), 1.0, 0.25),
    "Crosse": materiau("Crosse", (0.025, 0.025, 0.03), 0.0, 0.8),
    "Neon": materiau("Neon", (0.0, 0.85, 1.0), 0.0, 0.3, 6.0),
    "Fonce": materiau("Fonce", (0.015, 0.015, 0.02), 0.7, 0.4),
}

def zone(nom):
    for z in MAT:
        if z in nom:
            return MAT[z]
    return MAT["Corps"]

# ------------------------------------------------------------------ outils
EXPORT = []
DECOUPES = []

def finir(o, nom, biseau=0.0, segments=3, exporter=True):
    o.name = nom
    o.data.name = nom
    if biseau > 0:
        b = o.modifiers.new("Biseau", "BEVEL")
        b.width = biseau
        b.segments = segments
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(40)
    o.data.materials.append(zone(nom))
    if exporter:
        EXPORT.append(o)
    return o

def boite(nom, taille, pos, rot=(0, 0, 0), biseau=0.03, segments=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object
    o.scale = taille
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finir(o, nom, biseau, segments)

def cylindre(nom, rayon, longueur, pos, axe="Y", sommets=40, biseau=0.0, segments=2, rot_extra=(0, 0, 0)):
    rot = {"X": (0, 90, 0), "Y": (90, 0, 0), "Z": (0, 0, 0)}[axe]
    rot = [math.radians(a + b) for a, b in zip(rot, rot_extra)]
    bpy.ops.mesh.primitive_cylinder_add(vertices=sommets, radius=rayon, depth=longueur, location=pos, rotation=rot)
    return finir(bpy.context.active_object, nom, biseau, segments)

def tore(nom, grand, petit, pos, rot):
    bpy.ops.mesh.primitive_torus_add(major_radius=grand, minor_radius=petit, major_segments=40, minor_segments=12,
                                     location=pos, rotation=[math.radians(a) for a in rot])
    return finir(bpy.context.active_object, nom)

def decoupe(cible, forme, *a, **k):
    """Crée un objet de découpe invisible et creuse la cible avec (booléen)."""
    if forme == "boite":
        bpy.ops.mesh.primitive_cube_add(size=1, location=a[1], rotation=[math.radians(x) for x in k.get("rot", (0, 0, 0))])
        c = bpy.context.active_object
        c.scale = a[0]
    else:
        rot = {"X": (0, 90, 0), "Y": (90, 0, 0), "Z": (0, 0, 0)}[k.get("axe", "Y")]
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=a[0], depth=a[1], location=a[2], rotation=[math.radians(x) for x in rot])
        c = bpy.context.active_object
    c.name = "Decoupe"
    c.display_type = "WIRE"
    c.hide_render = True
    DECOUPES.append(c)
    m = cible.modifiers.new("Creux", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.object = c
    # le biseau doit passer après les creux
    for mod in list(cible.modifiers):
        if mod.type == "BEVEL":
            cible.modifiers.move(cible.modifiers.find(mod.name), len(cible.modifiers) - 1)
    return c

def marqueur(nom, pos):
    bpy.ops.mesh.primitive_cube_add(size=0.02, location=pos)
    o = bpy.context.active_object
    o.name = "Marqueur_" + nom
    o.data.name = o.name
    o.data.materials.append(MAT["Fonce"])
    EXPORT.append(o)
    return o

# ------------------------------------------------------------------ LE SHERIFF
CENTRE = (0, -0.42, 0.5)

# carcasse anguleuse + arrière arrondi + bande du dessus
carcasse = boite("Corps_Carcasse", (0.26, 0.7, 0.4), (0, -0.2, 0.47), biseau=0.035)
cylindre("Corps_CarcasseArriere", 0.17, 0.26, (0, 0.03, 0.58), axe="X", biseau=0.02)
boite("Corps_Bande", (0.18, 0.95, 0.1), (0, -0.4, 0.75), biseau=0.025)
boite("Bordure_Plaque", (0.272, 0.32, 0.2), (0, -0.07, 0.42), biseau=0.02)
for sx in (-1, 1):
    cylindre("Bordure_Vis", 0.03, 0.02, (sx * 0.14, 0.04, 0.55), axe="X", sommets=16)
    cylindre("Bordure_Vis", 0.025, 0.02, (sx * 0.14, -0.38, 0.32), axe="X", sommets=16)

# barillet : cannelures creusées, 6 chambres, anneau néon
barillet = cylindre("Barillet_Bordure", 0.28, 0.56, CENTRE, axe="Y", sommets=48, biseau=0.03)
for i in range(6):
    a = math.radians(i * 60 + 30)
    decoupe(barillet, "cyl", 0.065, 0.42, (math.sin(a) * 0.30, CENTRE[1], CENTRE[2] + math.cos(a) * 0.30), axe="Y")
    b = math.radians(i * 60)
    decoupe(barillet, "cyl", 0.05, 0.12, (math.sin(b) * 0.15, CENTRE[1] - 0.29, CENTRE[2] + math.cos(b) * 0.15), axe="Y")
cylindre("Barillet_Fonce", 0.045, 0.6, CENTRE, axe="Y", sommets=16)

# canon carré futuriste : rainures néon sur les côtés, évents sur le dessus
canon = boite("Corps_Canon", (0.22, 1.45, 0.28), (0, -1.48, 0.66), biseau=0.05, segments=4)
for sx in (-1, 1):
    decoupe(canon, "boite", (0.04, 1.0, 0.06), (sx * 0.11, -1.55, 0.66))
boite("Neon_Canon", (0.2, 0.98, 0.04), (0, -1.55, 0.66), biseau=0)
nervure = boite("Bordure_Nervure", (0.1, 1.42, 0.06), (0, -1.48, 0.825), biseau=0.015)
for k in range(5):
    decoupe(nervure, "boite", (0.2, 0.1, 0.05), (0, -1.0 - k * 0.22, 0.85))
boite("Fonce_Dessous", (0.16, 1.05, 0.15), (0, -1.28, 0.455), biseau=0.03)
cylindre("Bordure_TeteBaguette", 0.07, 0.06, (0, -1.8, 0.455), axe="Y", sommets=24)

# compensateur au bout : ports et âme
bout = boite("Bordure_Bout", (0.27, 0.2, 0.34), (0, -2.2, 0.64), biseau=0.04)
for z in (0.72, 0.61):
    decoupe(bout, "boite", (0.4, 0.05, 0.05), (0, -2.18, z))
decoupe(bout, "cyl", 0.055, 0.3, (0, -2.2, 0.66), axe="Y")

# visée
boite("Neon_Guidon", (0.04, 0.09, 0.08), (0, -2.12, 0.87), biseau=0.01)
for sx in (-1, 1):
    boite("Fonce_Cran", (0.04, 0.08, 0.08), (sx * 0.05, 0.02, 0.84), biseau=0.01)

# chien + détente + pontet
boite("Fonce_Chien", (0.08, 0.12, 0.22), (0, 0.13, 0.66), biseau=0.015)
boite("Fonce_Ergot", (0.09, 0.22, 0.07), (0, 0.2, 0.79), rot=(25, 0, 0), biseau=0.015)
tore("Bordure_Pontet", 0.15, 0.025, (0, -0.33, 0.24), (0, 90, 0))
boite("Fonce_Detente", (0.04, 0.05, 0.16), (0, -0.28, 0.27), rot=(-15, 0, 0), biseau=0.01)

# crosse : forme douce, creux pour les doigts, plaquettes, dos métal, calotte, néon
from mathutils import Vector
INCL = 16  # inclinaison de la crosse (le bas part vers l'arrière)
poignee = boite("Crosse_Poignee", (0.24, 0.34, 0.95), (0, 0.1, -0.12), rot=(INCL, 0, 0), biseau=0.09, segments=5)
bpy.context.view_layer.update()
MG = poignee.matrix_world.copy()
def L(x, y, z):
    """Position dans le repère de la poignée (y- = devant, z+ = haut)."""
    return tuple(MG @ Vector((x, y, z)))
print("CROSSE haut", L(0, 0, 0.475), "bas", L(0, 0, -0.475))
for zz in (0.24, 0.02, -0.2):
    decoupe(poignee, "cyl", 0.065, 0.4, L(0, -0.19, zz), axe="X")
boite("Corps_Plaquette", (0.255, 0.22, 0.58), L(0, 0.03, -0.05), rot=(INCL, 0, 0), biseau=0.05, segments=4)
for sx in (-1, 1):
    cylindre("Bordure_VisCrosse", 0.035, 0.02, L(sx * 0.13, 0.03, 0.06), axe="X", sommets=16)
    boite("Neon_Crosse", (0.01, 0.035, 0.5), L(sx * 0.129, -0.11, -0.05), rot=(INCL, 0, 0), biseau=0)
boite("Bordure_Dos", (0.235, 0.05, 0.9), L(0, 0.185, 0), rot=(INCL, 0, 0), biseau=0.02)
boite("Bordure_Calotte", (0.26, 0.38, 0.08), L(0, 0.01, -0.49), rot=(INCL, 0, 0), biseau=0.03)

# marqueurs pour le jeu
marqueur("Bout", (0, -2.32, 0.66))
marqueur("Prise", (0, 0, 0))
marqueur("Haut", (0, 0, 1))
marqueur("Centre", CENTRE)
marqueur("Visee", (0, 0, 0.88))

for c in DECOUPES:
    c.hide_set(True)

# lissage
for o in EXPORT:
    if o.type == "MESH" and not o.name.startswith("Marqueur"):
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
        except Exception:
            try:
                bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
            except Exception:
                pass

# ------------------------------------------------------------------ rendus de contrôle
def camera(nom, pos, cible, ortho=None):
    bpy.ops.object.camera_add(location=pos)
    cam = bpy.context.active_object
    cam.name = nom
    direction = (cible[0] - pos[0], cible[1] - pos[1], cible[2] - pos[2])
    from mathutils import Vector
    cam.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    return cam

def rendre(cam, fichier):
    scene.camera = cam
    scene.render.filepath = os.path.join(DOSSIER, fichier)
    bpy.ops.render.render(write_still=True)

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
moteur_ok = False
for moteur in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"):
    try:
        scene.render.engine = moteur
        moteur_ok = True
        break
    except Exception:
        continue
if scene.render.engine == "BLENDER_WORKBENCH":
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
world = bpy.data.worlds.new("Fond")
scene.world = world
try:
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.12, 0.13, 0.16, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
except Exception:
    world.color = (0.12, 0.13, 0.16)
for p, e in (((3, 2, 4), 600), ((-3, -2, 2), 300), ((0, 3, -1), 200)):
    bpy.ops.object.light_add(type="AREA", location=p)
    l = bpy.context.active_object
    l.data.energy = e
    l.data.size = 3
    from mathutils import Vector
    l.rotation_euler = (Vector((0, -1, 0.3)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()

centre_vue = (0, -1.0, 0.25)
rendre(camera("CamCote", (4.5, -1.0, 0.25), centre_vue, ortho=3.2), "sheriff_cote.png")
rendre(camera("Cam34", (2.6, 1.2, 1.4), centre_vue), "sheriff_34.png")
rendre(camera("CamAvant", (1.2, -4.2, 1.0), centre_vue), "sheriff_avant.png")

# ------------------------------------------------------------------ export FBX
bpy.ops.object.select_all(action="DESELECT")
for o in EXPORT:
    o.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
    mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
    axis_forward="-Z", axis_up="Y", bake_space_transform=True,
)
print("SIX SHOTS : rendus dans", DOSSIER, "- FBX :", FBX, "- objets :", len(EXPORT), "- moteur :", scene.render.engine)
