"""
SIX SHOTS — Sheriff (revolver western stylisé), généré par script dans Blender.
Lancer :  blender --background --factory-startup --python sheriff.py -- <dossier_rendus> <fichier.fbx>

Technique : on dessine la SILHOUETTE de profil des pièces (courbes), on l'épaissit (Solidify)
et on arrondit les arêtes (Bevel) -> formes lisses façon dessin animé.

Convention : X = droite, Y négatif = vers l'avant (le canon), Z = haut. 1 unité ≈ 1 stud.
Zones dans les noms (Corps, Bordure, Crosse, Neon, Fonce) = couleurs des skins dans le jeu.
« Marqueur_* » = repères pour le jeu (supprimés en jeu). « Barillet* » tourne à la recharge.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DOSSIER = args[0] if len(args) > 0 else os.path.join(os.path.dirname(__file__), "rendus")
FBX = args[1] if len(args) > 1 else os.path.join(os.path.dirname(__file__), "Sheriff.fbx")
os.makedirs(DOSSIER, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ------------------------------------------------------------------ matériaux (aperçu « rouge et argent »)
def materiau(nom, rgb, metal=0.0, rugosite=0.5, emission=0.0):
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
        if emission > 0:
            bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
            bsdf.inputs["Emission Strength"].default_value = emission
    except Exception:
        pass
    return m

MAT = {
    "Corps": materiau("Corps", (0.62, 0.03, 0.04), 0.2, 0.35),
    "Bordure": materiau("Bordure", (0.75, 0.77, 0.8), 1.0, 0.22),
    "Crosse": materiau("Crosse", (0.55, 0.02, 0.03), 0.1, 0.4),
    "Neon": materiau("Neon", (0.75, 0.77, 0.8), 1.0, 0.22),
    "Fonce": materiau("Fonce", (0.03, 0.03, 0.035), 0.3, 0.55),
}

def zone(nom):
    for z in MAT:
        if z in nom:
            return MAT[z]
    return MAT["Corps"]

EXPORT, DECOUPES = [], []

def lier(o):
    bpy.context.collection.objects.link(o)
    return o

def finir(o, nom, biseau=0.0, segments=4, angle=40):
    o.name = nom
    o.data.name = nom
    if biseau > 0:
        b = o.modifiers.new("Biseau", "BEVEL")
        b.width = biseau
        b.segments = segments
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(angle)
    o.data.materials.append(zone(nom))
    EXPORT.append(o)
    return o

def arc(cy, cz, r, a0, a1, n=8, rz=None):
    """Points d'un arc dans le plan (y, z). Angles en degrés, 0° = vers l'arrière (+y), 90° = haut."""
    rz = rz or r
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def profil(nom, points, epaisseur, biseau=0.03, segments=4, x=0.0):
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

def tube(nom, points, rayon):
    """Tube lisse qui suit des points (y, z) — pontet, détente."""
    cu = bpy.data.curves.new(nom, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = rayon
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for i, (y, z) in enumerate(points):
        sp.points[i].co = (0, y, z, 1)
    o = lier(bpy.data.objects.new(nom, cu))
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.active_object
    return finir(o, nom)

def boite(nom, taille, pos, rot=(0, 0, 0), biseau=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object
    o.scale = taille
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finir(o, nom, biseau, 3)

def cylindre(nom, rayon, longueur, pos, axe="Y", sommets=40, biseau=0.0):
    rot = {"X": (0, 90, 0), "Y": (90, 0, 0), "Z": (0, 0, 0)}[axe]
    bpy.ops.mesh.primitive_cylinder_add(vertices=sommets, radius=rayon, depth=longueur, location=pos, rotation=[math.radians(a) for a in rot])
    return finir(bpy.context.active_object, nom, biseau, 3)

def creuser(cible, rayon, longueur, pos, axe="Y"):
    rot = {"X": (0, 90, 0), "Y": (90, 0, 0), "Z": (0, 0, 0)}[axe]
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=rayon, depth=longueur, location=pos, rotation=[math.radians(a) for a in rot])
    c = bpy.context.active_object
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
    EXPORT.append(o)

# ------------------------------------------------------------------ LE SHERIFF
CENTRE = (0, -0.42, 0.5)

# 1) carcasse + crosse en une seule silhouette courbée (bec d'oiseau)
carcasse = (
    [(-0.72, 0.74), (0.02, 0.74)]
    + arc(0.02, 0.56, 0.18, 90, 0, 6)                       # arrondi derrière le chien
    + [(0.24, 0.4), (0.28, 0.15), (0.33, -0.15), (0.39, -0.42), (0.44, -0.56)]   # dos de la crosse
    + arc(0.33, -0.6, 0.12, 20, -110, 8)                    # bas arrondi de la crosse
    + [(0.2, -0.68), (0.12, -0.6), (0.07, -0.42), (0.03, -0.22), (0.0, -0.04), (-0.04, 0.1), (-0.12, 0.22)]  # devant
    + [(-0.56, 0.22), (-0.66, 0.26), (-0.72, 0.34)]
)
profil("Corps_Carcasse", carcasse, 0.24, biseau=0.045)

# 2) insert noir avec creux pour les doigts (dépasse un peu devant)
insert = [(-0.05, 0.07), (-0.02, 0.0), (-0.06, -0.08), (-0.01, -0.17), (-0.04, -0.25), (0.02, -0.34),
          (0.0, -0.42), (0.06, -0.5), (0.1, -0.6), (0.18, -0.6), (0.14, -0.44), (0.1, -0.24), (0.07, -0.04), (0.05, 0.07)]
profil("Fonce_Insert", insert, 0.255, biseau=0.03)

# 3) plaquettes de crosse (couleur du skin, dépassent sur les côtés) + vis
plaquette = [(0.11, 0.12), (0.2, 0.22), (0.27, 0.0), (0.33, -0.3), (0.36, -0.5), (0.3, -0.6), (0.19, -0.58),
             (0.14, -0.4), (0.11, -0.2), (0.09, 0.0)]
profil("Crosse_Plaquette", plaquette, 0.29, biseau=0.035)
for sx in (-1, 1):
    cylindre("Bordure_Vis", 0.035, 0.02, (sx * 0.146, 0.2, -0.12), axe="X", sommets=20)
    cylindre("Bordure_Vis", 0.03, 0.02, (sx * 0.146, 0.27, -0.45), axe="X", sommets=20)

# 4) bouclier argent derrière le barillet + vis de carcasse
profil("Bordure_Bouclier", [(-0.15, 0.72), (0.0, 0.72), (0.04, 0.6), (0.02, 0.4), (-0.02, 0.3), (-0.15, 0.28)], 0.255, biseau=0.025)
for sx in (-1, 1):
    cylindre("Bordure_Vis", 0.028, 0.02, (sx * 0.13, -0.62, 0.3), axe="X", sommets=16)

# 5) canon : long, nervure dessus, dessous foncé, filet argent sur le côté, bout arrondi
canon = [(-0.7, 0.76), (-2.3, 0.76), (-2.3, 0.56), (-0.7, 0.56)]
profil("Corps_Canon", canon, 0.2, biseau=0.045)
profil("Fonce_Dessous", [(-0.7, 0.57), (-1.62, 0.57), (-1.68, 0.5), (-1.62, 0.42), (-0.82, 0.38), (-0.7, 0.42)], 0.17, biseau=0.03)
boite("Bordure_Nervure", (0.09, 1.5, 0.05), (0, -1.47, 0.785), biseau=0.015)
for sx in (-1, 1):
    boite("Neon_Filet", (0.005, 1.35, 0.025), (sx * 0.1, -1.47, 0.64), biseau=0)
cylindre("Fonce_Ame", 0.055, 0.03, (0, -2.295, 0.66), axe="Y", sommets=24)

# 6) visée : guidon devant, cran derrière (ligne de visée Z = 0.86)
profil("Corps_Guidon", [(-2.08, 0.8), (-2.2, 0.8), (-2.18, 0.88), (-2.11, 0.88)], 0.05, biseau=0.01)
for sx in (-1, 1):
    boite("Fonce_Cran", (0.04, 0.07, 0.1), (sx * 0.05, 0.0, 0.8), biseau=0.01)

# 7) barillet argent : cannelures creusées + 6 chambres devant
barillet = cylindre("Barillet_Bordure", 0.27, 0.56, CENTRE, axe="Y", sommets=56, biseau=0.035)
for i in range(6):
    a = math.radians(i * 60 + 30)
    creuser(barillet, 0.075, 0.42, (math.sin(a) * 0.31, CENTRE[1], CENTRE[2] + math.cos(a) * 0.31))
    b = math.radians(i * 60)
    creuser(barillet, 0.05, 0.1, (math.sin(b) * 0.15, CENTRE[1] - 0.29, CENTRE[2] + math.cos(b) * 0.15))
cylindre("Barillet_Fonce", 0.04, 0.6, CENTRE, axe="Y", sommets=16)

# 8) chien argent avec gros ergot
chien = [(-0.02, 0.62), (0.02, 0.8), (0.1, 0.84), (0.2, 0.9), (0.3, 0.97), (0.36, 0.95), (0.3, 0.86),
         (0.2, 0.76), (0.14, 0.64), (0.04, 0.56)]
profil("Bordure_Chien", chien, 0.13, biseau=0.03)

# 9) pontet arrondi + détente courbée (tubes lisses)
pontet = [(-0.3 + 0.19 * math.cos(math.radians(t)), 0.22 + 0.17 * math.sin(math.radians(t))) for t in range(180, 361, 12)]
tube("Bordure_Pontet", pontet, 0.028)
tube("Bordure_Detente", [(-0.3, 0.24), (-0.29, 0.17), (-0.26, 0.11), (-0.21, 0.07)], 0.022)

# marqueurs pour le jeu
marqueur("Bout", (0, -2.33, 0.66))
marqueur("Prise", (0, 0.08, 0.0))
marqueur("Haut", (0, 0.08, 1.0))
marqueur("Centre", CENTRE)
marqueur("Visee", (0, 0, 0.86))
marqueur("AxeChien", (0, 0.03, 0.59))   # axe du chien (il pivote autour quand on l'arme / au tir)

for d in DECOUPES:
    d.hide_set(True)

for o in EXPORT:
    if not o.name.startswith("Marqueur"):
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
    cam.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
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
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.35, 0.55, 0.85, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
except Exception:
    world.color = (0.35, 0.55, 0.85)
for p, e in (((3, 2, 4), 700), ((-3, -2, 2), 350), ((0, 3, -1), 250)):
    bpy.ops.object.light_add(type="AREA", location=p)
    l = bpy.context.active_object
    l.data.energy = e
    l.data.size = 3
    l.rotation_euler = (Vector((0, -1, 0.2)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()

centre_vue = (0, -0.95, 0.1)
rendre(camera("CamCote", (4.5, -0.95, 0.1), centre_vue, ortho=3.3), "sheriff_cote.png")
rendre(camera("Cam34", (2.4, 1.6, 1.3), (0, -0.9, 0.3)), "sheriff_34.png")
rendre(camera("CamAvant", (1.5, -4.0, 1.1), centre_vue), "sheriff_avant.png")

# ------------------------------------------------------------------ export FBX
bpy.ops.object.select_all(action="DESELECT")
for o in EXPORT:
    o.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
    mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
    axis_forward="-Z", axis_up="Y", bake_space_transform=True,
)
print("SIX SHOTS : objets", len(EXPORT), "- moteur", scene.render.engine)
