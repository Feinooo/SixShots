"""
SIX SHOTS — Sheriff v3 : revolver « hard-surface » moderne (style KILLSTREAK), généré par script dans Blender.
Lancer :  blender --background --factory-startup --python sheriff.py -- <dossier_rendus> <fichier.fbx>

Technique : silhouette de profil (y, z) épaissie (Solidify), creusée (Boolean), puis chanfreinée (Bevel)
-> arêtes nettes mais adoucies, pièces bien séparées (carcasse, canon, nervure ventilée, barillet cannelé,
chien strié, pontet, détente, crosse à doigts, panneaux texturés, vis).

Convention : X = côté gauche du gun en jeu (celui que voit la caméra), Y négatif = vers l'avant (le canon), Z = haut.
Zones dans les noms (Corps, Bordure, Crosse, Neon, Fonce) = couleurs des skins dans le jeu (serveur).
« Marqueur_* » = repères pour le jeu. « Barillet* » tourne / bascule à la recharge. « *Chien* » pivote autour d'AxeChien.
Les repères sont IDENTIQUES à la v2 (Prise, Bout, Centre, AxeChien) : le placement en jeu ne change pas.
Les pièces de même nom sont fusionnées à la fin (moins de MeshParts dans Roblox).
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DOSSIER = args[0] if len(args) > 0 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "rendus")
FBX = args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "Sheriff.fbx")
os.makedirs(DOSSIER, exist_ok=True)

# EN DIRECT = lancé dans le Blender ouvert du user (MCP) : on ne vide pas sa scène, tout va dans la collection
# « Sheriff » (vidée à chaque lancement) et la vue se rafraîchit à chaque pièce pour qu'il voie l'arme se monter.
EN_DIRECT = not bpy.app.background
if not EN_DIRECT:
    bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
if EN_DIRECT:
    COLL = bpy.data.collections.get("Sheriff") or bpy.data.collections.new("Sheriff")
    if COLL.name not in scene.collection.children:
        scene.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o)
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == COLL:
            bpy.context.view_layer.active_layer_collection = lc
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for zone3d in bpy.context.screen.areas:          # vue 3/4 côté joueur, en mode Matériau
        if zone3d.type == "VIEW_3D":
            esp = zone3d.spaces.active
            esp.shading.type = "MATERIAL"
            esp.region_3d.view_location = (0, -0.9, 0.25)
            esp.region_3d.view_distance = 4.2
            esp.region_3d.view_rotation = Vector((1.0, 0.45, 0.35)).to_track_quat("Z", "Y")
else:
    COLL = scene.collection

def montrer(pause=0.06):
    """En direct : redessine la fenêtre pour que la pièce qui vient d'être faite apparaisse."""
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass

# ------------------------------------------------------------------ matériaux (aperçu skin « Stock » éclairci)
def materiau(nom, rgb, metal=0.0, rugosite=0.5, emission=0.0):
    m = bpy.data.materials.get("SixShots_" + nom) or bpy.data.materials.new("SixShots_" + nom)
    m.diffuse_color = (*rgb, 1.0)
    m.metallic = metal
    m.roughness = rugosite
    try:
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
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
    "Corps": materiau("Corps", (0.55, 0.04, 0.05), 0.35, 0.32),
    "Bordure": materiau("Bordure", (0.62, 0.64, 0.68), 1.0, 0.25),
    "Crosse": materiau("Crosse", (0.035, 0.035, 0.04), 0.0, 0.6),
    "Neon": materiau("Neon", (1.0, 0.25, 0.2), 0.0, 0.3, emission=4.0),
    "Fonce": materiau("Fonce", (0.025, 0.025, 0.03), 0.5, 0.45),
}

def zone(nom):
    for z in MAT:
        if z in nom:
            return MAT[z]
    return MAT["Corps"]

EXPORT, DECOUPES = [], []

def lier(o):
    COLL.objects.link(o)
    return o

def biseauter(o, largeur, segments=3, angle=35):
    b = o.modifiers.new("Biseau", "BEVEL")
    b.width = largeur
    b.segments = segments
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(angle)
    b.use_clamp_overlap = True
    return b

def finir(o, nom, biseau=0.0, segments=3, angle=35):
    o.name = nom
    o.data.name = nom
    if biseau > 0:
        biseauter(o, biseau, segments, angle)
    o.data.materials.append(zone(nom))
    EXPORT.append(o)
    montrer()
    return o

def arc(cy, cz, r, a0, a1, n=8, rz=None):
    """Points d'un arc dans le plan (y, z). Angles en degrés, 0° = vers l'arrière (+y), 90° = haut."""
    rz = rz or r
    return [(cy + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def profil(nom, points, epaisseur, biseau=0.025, segments=3, x=0.0, angle=35):
    """Silhouette (y, z) épaissie sur l'axe X (centrée sur x) puis chanfreinée."""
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
    s.use_even_offset = True
    return finir(o, nom, biseau, segments, angle)

def boite(nom, taille, pos, rot=(0, 0, 0), biseau=0.012, segments=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object
    o.scale = taille
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finir(o, nom, biseau, segments)

ROT = {"X": (0, 90, 0), "Y": (90, 0, 0), "Z": (0, 0, 0)}

def cylindre(nom, rayon, longueur, pos, axe="Y", sommets=32, biseau=0.0, segments=2):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sommets, radius=rayon, depth=longueur, location=pos,
                                        rotation=[math.radians(a) for a in ROT[axe]])
    return finir(bpy.context.active_object, nom, biseau, segments)

def _couper(cible, c):
    c.name = "Decoupe"
    c.hide_render = True
    DECOUPES.append(c)
    m = cible.modifiers.new("Creux", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.solver = "EXACT"
    m.object = c
    # le chanfrein passe toujours après les découpes
    for mod in list(cible.modifiers):
        if mod.type == "BEVEL":
            cible.modifiers.move(cible.modifiers.find(mod.name), len(cible.modifiers) - 1)

def creuser(cible, rayon, longueur, pos, axe="Y", sommets=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=sommets, radius=rayon, depth=longueur, location=pos,
                                        rotation=[math.radians(a) for a in ROT[axe]])
    _couper(cible, bpy.context.active_object)

def entailler(cible, taille, pos, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=[math.radians(a) for a in rot])
    c = bpy.context.active_object
    c.scale = taille
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _couper(cible, c)

def marqueur(nom, pos):
    bpy.ops.mesh.primitive_cube_add(size=0.02, location=pos)
    o = bpy.context.active_object
    o.name = "Marqueur_" + nom
    o.data.name = o.name
    o.data.materials.append(MAT["Fonce"])
    o.hide_render = True
    EXPORT.append(o)

# ================================================================== LE SHERIFF
CENTRE = (0, -0.42, 0.5)        # axe du barillet (inchangé)
AME_Z = 0.655                   # axe du canon = chambre du haut
HAUT = 0.86                     # dessus de la carcasse / de la nervure
VISEE = 0.905                   # ligne de visée (haut du guidon = fond du cran)
DEMI = 0.13                     # demi-épaisseur de la carcasse

# ------------------------------------------------ 1) carcasse : fenêtre du barillet, dos du chien, armature de crosse
carcasse = (
    [(-0.88, HAUT), (0.0, HAUT)]
    + arc(0.0, 0.62, 0.24, 90, 5, 7)                          # dos arrondi derrière le chien
    + [(0.255, 0.45), (0.29, 0.15), (0.34, -0.15), (0.40, -0.42), (0.45, -0.58)]
    + arc(0.34, -0.61, 0.115, 15, -110, 6)                    # talon de crosse
    + [(0.2, -0.70), (0.12, -0.62), (0.06, -0.42), (0.02, -0.22), (-0.02, -0.04), (-0.06, 0.06)]
    + [(-0.62, 0.08), (-0.80, 0.12), (-0.88, 0.22)]
)
corps = profil("Corps_Carcasse", carcasse, DEMI * 2, biseau=0.03)
entailler(corps, (0.6, 0.6, 0.58), (0, -0.42, 0.50))          # fenêtre : Y -0.72..-0.12, Z 0.21..0.79
entailler(corps, (0.14, 0.4, 0.3), (0, 0.16, 0.86))            # fente du chien dans le dos de la carcasse

# plaque latérale en léger relief des deux côtés (ligne de contour visible) + 3 vis
plaque = [(-0.08, 0.80), (0.02, 0.80), (0.12, 0.70), (0.19, 0.50), (0.21, 0.30), (0.12, 0.16), (-0.02, 0.10), (-0.08, 0.14)]
for sx in (-1, 1):
    profil("Corps_Plaque", plaque, 0.012, biseau=0.005, segments=1, x=sx * (DEMI + 0.004))
    for (vy, vz) in ((0.10, 0.66), (0.14, 0.24), (-0.03, 0.18)):
        v = cylindre("Bordure_Vis", 0.022, 0.012, (sx * (DEMI + 0.012), vy, vz), axe="X", sommets=14, biseau=0.004, segments=1)
        entailler(v, (0.02, 0.034, 0.006), (sx * (DEMI + 0.018), vy, vz), rot=(35, 0, 0))

# loquet du barillet (côté caméra), strié
boite("Bordure_Loquet", (0.03, 0.17, 0.075), (DEMI + 0.018, -0.02, 0.61), biseau=0.012)
for i in range(4):
    boite("Fonce_Loquet", (0.008, 0.012, 0.06), (DEMI + 0.034, -0.08 + i * 0.04, 0.61), biseau=0)

# ------------------------------------------------ 2) canon à nervure ventilée et sous-garde pleine longueur
FRONT = -2.30
canon = [(-0.84, 0.785), (FRONT + 0.03, 0.785), (FRONT, 0.755), (FRONT, 0.50), (-0.84, 0.50)]
tube = profil("Corps_Canon", canon, 0.21, biseau=0.03)
creuser(tube, 0.058, 0.3, (0, FRONT, AME_Z))                   # âme
entailler(tube, (0.05, 1.0, 0.045), (0.105, -1.42, 0.65))      # rainures latérales (le néon va dedans)
entailler(tube, (0.05, 1.0, 0.045), (-0.105, -1.42, 0.65))
for i in range(3):                                             # évents du compensateur, traversants
    entailler(tube, (0.4, 0.032, 0.085), (0, -2.0 - i * 0.075, 0.70), rot=(-20, 0, 0))
cylindre("Fonce_Ame", 0.059, 0.02, (0, FRONT + 0.09, AME_Z), sommets=24)
for sx in (-1, 1):
    boite("Neon_Filet", (0.012, 0.96, 0.022), (sx * 0.1, -1.42, 0.65), biseau=0.004, segments=1)

# sous-garde (logement de l'extracteur) : plus étroite, arrondie devant
lug = [(-0.80, 0.53), (FRONT, 0.53), (FRONT, 0.43)] + arc(FRONT + 0.07, 0.43, 0.07, 180, 270, 5)[1:] + [(-0.86, 0.36), (-0.80, 0.40)]
sous = profil("Corps_SousGarde", lug, 0.165, biseau=0.03)
entailler(sous, (0.4, 0.5, 0.012), (0, -1.45, 0.45))           # ligne de séparation sur les côtés
cylindre("Fonce_Extracteur", 0.035, 0.03, (0, FRONT + 0.005, 0.45), sommets=16)

# nervure ventilée (bordure), affleurante avec la carcasse, 7 fenêtres
rib = profil("Bordure_Nervure", [(-0.86, HAUT), (FRONT + 0.06, HAUT), (FRONT + 0.03, 0.78), (-0.86, 0.78)], 0.085, biseau=0.012, segments=2)
for i in range(7):
    entailler(rib, (0.3, 0.11, 0.035), (0, -1.02 - i * 0.16, 0.815))
for i in range(16):                                            # stries anti-reflet sur le dessus
    boite("Fonce_Strie", (0.07, 0.008, 0.006), (0, -0.95 - i * 0.075, HAUT + 0.001), biseau=0)

# guidon (rampe) avec insert lumineux face au tireur
profil("Corps_Guidon", [(-2.06, HAUT - 0.01), (-2.24, HAUT - 0.01), (-2.21, VISEE), (-2.12, VISEE)], 0.045, biseau=0.008, segments=1)
boite("Neon_Guidon", (0.03, 0.012, 0.022), (0, -2.118, VISEE - 0.018), rot=(-30, 0, 0), biseau=0)

# ------------------------------------------------ 3) hausse réglable (cran) sur le dessus de la carcasse
boite("Fonce_Hausse", (0.13, 0.15, 0.03), (0, -0.04, HAUT + 0.014), biseau=0.008)
for sx in (-1, 1):
    boite("Fonce_Cran", (0.045, 0.06, 0.06), (sx * 0.043, 0.0, VISEE - 0.01), biseau=0.006)
    boite("Neon_Point", (0.012, 0.004, 0.012), (sx * 0.043, 0.031, VISEE + 0.005), biseau=0)
cylindre("Bordure_Reglage", 0.012, 0.02, (0.075, -0.04, HAUT + 0.02), axe="X", sommets=10)

# ------------------------------------------------ 4) barillet cannelé, 6 chambres, encoches, axe
barillet = cylindre("Barillet_Bordure", 0.27, 0.56, CENTRE, axe="Y", sommets=48, biseau=0.03, segments=3)
for i in range(6):
    a = math.radians(i * 60 + 30)
    creuser(barillet, 0.068, 0.36, (math.sin(a) * 0.305, CENTRE[1] - 0.04, CENTRE[2] + math.cos(a) * 0.305), sommets=16)
    b = math.radians(i * 60)
    creuser(barillet, 0.058, 0.2, (math.sin(b) * 0.155, CENTRE[1] - 0.29, CENTRE[2] + math.cos(b) * 0.155), sommets=20)
    entailler(barillet, (0.035, 0.05, 0.04), (math.sin(b) * 0.27, CENTRE[1] + 0.2, CENTRE[2] + math.cos(b) * 0.27),
              rot=(0, -i * 60, 0))
for i in range(6):                                             # culots des balles au fond des chambres
    b = math.radians(i * 60)
    cylindre("Barillet_Fonce", 0.05, 0.02, (math.sin(b) * 0.155, CENTRE[1] - 0.205, CENTRE[2] + math.cos(b) * 0.155), sommets=14)
cylindre("Barillet_Fonce", 0.035, 0.66, CENTRE, axe="Y", sommets=14)
cylindre("Barillet_Bordure", 0.08, 0.06, (0, CENTRE[1] - 0.29, CENTRE[2]), axe="Y", sommets=24, biseau=0.012)  # étoile d'extraction

# ------------------------------------------------ 5) chien : corps + ergot strié
chien = [(-0.03, 0.58), (-0.02, 0.84), (0.04, 0.92), (0.13, 0.96), (0.25, 0.99), (0.30, 0.97),
         (0.29, 0.91), (0.21, 0.87), (0.15, 0.80), (0.12, 0.68), (0.09, 0.58)]
profil("Bordure_Chien", chien, 0.11, biseau=0.018)
for i in range(4):                                             # stries sur l'ergot
    t = 0.09 + i * 0.05
    boite("Fonce_Chien_Strie", (0.115, 0.012, 0.012), (0, t, 0.945 + (t - 0.09) * 0.27), rot=(-15, 0, 0), biseau=0)

# ------------------------------------------------ 6) pontet (anneau) et détente
pontet = (arc(-0.29, 0.10, 0.24, 180, 345, 12, rz=0.22) + [(-0.03, 0.06)]
          + arc(-0.29, 0.10, 0.195, 340, 180, 12, rz=0.175))
profil("Corps_Pontet", pontet, 0.12, biseau=0.02)
detente = [(-0.29, 0.13), (-0.30, 0.06), (-0.285, 0.0), (-0.25, -0.05), (-0.22, -0.06), (-0.235, -0.02),
           (-0.25, 0.03), (-0.245, 0.09), (-0.23, 0.13)]
profil("Bordure_Detente", detente, 0.07, biseau=0.015)

# ------------------------------------------------ 7) crosse enveloppante à doigts + panneaux texturés + talon
def avant_crosse(z):
    """Ligne de la face avant de la crosse (y en fonction de z), avec 3 creux pour les doigts."""
    base = -0.03 - 0.22 * (z + 0.02)
    return base - 0.02 - 0.025 * math.cos(2 * math.pi * (z + 0.18) / 0.19 + math.pi)

face = [(avant_crosse(-0.66 + i * 0.62 / 24), -0.66 + i * 0.62 / 24) for i in range(25)]
crosse = ([(0.21, 0.33), (0.25, 0.10), (0.29, -0.15), (0.345, -0.40), (0.39, -0.56)]
          + arc(0.30, -0.60, 0.1, 10, -100, 6)[1:]
          + [(0.15, -0.70)] + face + [(-0.05, 0.02), (0.06, 0.18), (0.14, 0.29)])
profil("Crosse_Poignee", crosse, 0.31, biseau=0.04, segments=3, angle=30)

panneau = [(0.12, 0.17), (0.20, 0.17), (0.24, -0.05), (0.29, -0.32), (0.32, -0.50), (0.26, -0.58), (0.15, -0.58),
           (0.10, -0.40), (0.08, -0.15), (0.08, 0.05)]
for sx in (-1, 1):
    p = profil("Fonce_Panneau", panneau, 0.02, biseau=0.006, segments=1, x=sx * 0.157)
    for i in range(11):                                        # stries de prise
        entailler(p, (0.012, 0.4, 0.014), (sx * 0.168, 0.2, 0.12 - i * 0.065), rot=(-14, 0, 0))
    v = cylindre("Bordure_Vis", 0.026, 0.012, (sx * 0.168, 0.21, -0.2), axe="X", sommets=16, biseau=0.004, segments=1)
    cylindre("Neon_Medaillon", 0.012, 0.004, (sx * 0.175, 0.21, -0.2), axe="X", sommets=12)

profil("Bordure_Talon", arc(0.30, -0.60, 0.115, 10, -100, 6) + [(0.15, -0.715), (0.15, -0.66), (0.29, -0.64), (0.38, -0.58)],
       0.25, biseau=0.015)

# ------------------------------------------------ marqueurs pour le jeu (mêmes positions que la v2, visée remontée)
marqueur("Bout", (0, -2.33, 0.66))
marqueur("Prise", (0, 0.08, 0.0))
marqueur("Haut", (0, 0.08, 1.0))
marqueur("Centre", CENTRE)
marqueur("Visee", (0, 0, VISEE))
marqueur("AxeChien", (0, 0.03, 0.59))

# ------------------------------------------------------------------ figer : appliquer les modificateurs, lisser, fusionner
deps = bpy.context.evaluated_depsgraph_get()
FIGES = []
for o in EXPORT:
    if o.name.startswith("Marqueur"):
        FIGES.append(o)
        continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps))
    nom = o.name.split(".")[0]
    n = lier(bpy.data.objects.new(nom, me))
    n.matrix_world = o.matrix_world.copy()
    FIGES.append(n)
for o in EXPORT:
    if not o.name.startswith("Marqueur"):
        bpy.data.objects.remove(o)
for d in DECOUPES:
    bpy.data.objects.remove(d)

groupes = {}
for o in FIGES:
    groupes.setdefault(o.name.split(".")[0], []).append(o)
EXPORT = []
for nom, objs in groupes.items():
    if nom.startswith("Marqueur") or len(objs) == 1:
        EXPORT.extend(objs)
        objs[0].name = nom
        continue
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    j = bpy.context.active_object
    j.name = nom
    j.data.name = nom
    EXPORT.append(j)

TRIS = 0
for o in EXPORT:
    if o.name.startswith("Marqueur"):
        continue
    for p in o.data.polygons:
        p.use_smooth = True
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    except Exception:
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
        except Exception:
            pass
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    TRIS += t
    print("  %-22s %6d triangles" % (o.name, t))

def rendus_et_export():
    """Hors direct : rendus PNG de contrôle + export FBX."""
    # ------------------------------------------------------------------ rendus de contrôle
    def camera(nom, pos, cible, ortho=None, focale=50):
        bpy.ops.object.camera_add(location=pos)
        cam = bpy.context.active_object
        cam.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = focale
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
        except TypeError:
            continue
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass
    world = bpy.data.worlds.new("Fond")
    scene.world = world
    try:
        world.use_nodes = True
        bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value = (0.32, 0.42, 0.58, 1)
        bg.inputs[1].default_value = 0.6
    except Exception:
        world.color = (0.32, 0.42, 0.58)
    for p, e, t in (((3, 1.5, 4), 900, 3), ((-3, -2, 2), 300, 4), ((0.5, 3, 0.5), 500, 1.5)):
        bpy.ops.object.light_add(type="AREA", location=p)
        l = bpy.context.active_object
        l.data.energy = e
        l.data.size = t
        l.rotation_euler = (Vector((0, -0.9, 0.3)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()

    if os.environ.get("SANS_RENDU") != "1":
        centre_vue = (0, -0.95, 0.15)
        rendre(camera("CamCote", (4.5, -0.95, 0.15), centre_vue, ortho=3.3), "sheriff_cote.png")
        rendre(camera("Cam34", (2.2, 1.5, 1.4), (0, -0.85, 0.35), focale=40), "sheriff_34.png")
        rendre(camera("CamAvant", (1.4, -3.9, 1.2), (0, -0.9, 0.4), focale=45), "sheriff_avant.png")
        rendre(camera("CamDessus", (1.2, -1.0, 3.5), (0, -1.0, 0.5), focale=35), "sheriff_dessus.png")

    # ------------------------------------------------------------------ export FBX
    bpy.ops.object.select_all(action="DESELECT")
    for o in EXPORT:
        o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
        mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z", axis_up="Y", bake_space_transform=True,
    )
    print("SIX SHOTS : objets", len(EXPORT), "- triangles", TRIS, "- moteur", scene.render.engine)

if EN_DIRECT:
    bpy.ops.object.select_all(action="DESELECT")
    montrer()
    print("SIX SHOTS (en direct) : objets", len(EXPORT), "- triangles", TRIS)
else:
    rendus_et_export()
