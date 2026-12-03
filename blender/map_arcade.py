"""
SIX SHOTS — map « ARCADE PLAZA » v2 : style cartoon (tout arrondi, lisse), plus grande, rampes partout.
Lancer :  blender --background --factory-startup --python map_arcade.py -- <dossier_rendus> <fichier.fbx>
En direct (MCP) : exec dans le Blender ouvert du user -> collection « MapArcade » (le reste est caché).

1 unité = 1 stud. X = est, Y = nord, Z = haut. Sol à Z = 0. Murs : face intérieure à ±(D - 1.5).
Règle : chaque objet est une forme CONVEXE (boîte arrondie, cylindre, rampe) -> collisions justes dans Roblox.
Noms = rôle + couleur (lus par le serveur, PALETTE_ARCADE) : Sol_*, Bloc_<Couleur>_*, Mur_<Couleur>, Neon_<Couleur>_*,
Pad_X (jump pad) + Cible_X (où il envoie), Marqueur_Origine / Marqueur_Echelle (+100 en X) / Marqueur_Haut (+10 en Z).
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ICI = r"C:\Users\User\Documents\SixShots\blender"
DOSSIER = args[0] if len(args) > 0 else os.path.join(ICI, "rendus")
FBX = args[1] if len(args) > 1 else os.path.join(ICI, "map_arcade.fbx")
os.makedirs(DOSSIER, exist_ok=True)

EN_DIRECT = not bpy.app.background
if not EN_DIRECT:
    bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
if EN_DIRECT:
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    COLL = bpy.data.collections.get("MapArcade") or bpy.data.collections.new("MapArcade")
    if COLL.name not in scene.collection.children:
        scene.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o)
    for lc in bpy.context.view_layer.layer_collection.children:
        lc.hide_viewport = lc.collection != COLL
        if lc.collection == COLL:
            lc.exclude = False
            bpy.context.view_layer.active_layer_collection = lc
    for zone in bpy.context.screen.areas:
        if zone.type == "VIEW_3D":
            esp = zone.spaces.active
            esp.shading.type = "MATERIAL"
            esp.clip_end = 2000
            esp.region_3d.view_location = (0, 0, 0)
            esp.region_3d.view_distance = 330
            esp.region_3d.view_rotation = Vector((0.75, -0.75, 0.75)).to_track_quat("Z", "Y")
else:
    COLL = scene.collection

def montrer(pause=0.02):
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass

# ------------------------------------------------------------------ couleurs (aperçu ; les vraies sont dans le serveur)
PALETTE = {
    "Clair": (232, 235, 246), "Blanc": (248, 248, 255), "Gris": (120, 126, 150),
    "Rouge": (255, 46, 76), "Orange": (255, 132, 0), "Jaune": (255, 214, 0),
    "Bleu": (28, 104, 255), "Cyan": (0, 214, 255), "Violet": (146, 64, 255),
    "Rose": (255, 82, 176), "Vert": (36, 222, 112), "Corail": (255, 122, 122), "Ciel": (104, 186, 255),
}
def lin(c):
    return tuple(((v / 255) ** 2.2) for v in c)
MATS = {}
def materiau(nom_couleur, neon=False):
    cle = nom_couleur + ("_N" if neon else "")
    if cle not in MATS:
        rgb = lin(PALETTE.get(nom_couleur, PALETTE["Gris"]))
        m = bpy.data.materials.get("MA_" + cle) or bpy.data.materials.new("MA_" + cle)
        m.diffuse_color = (*rgb, 1)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Roughness"].default_value = 0.35
        if neon:
            b.inputs["Emission Color"].default_value = (*rgb, 1)
            b.inputs["Emission Strength"].default_value = 4
        MATS[cle] = m
    return MATS[cle]

def couleur_de(nom):
    for c in PALETTE:
        if "_" + c in nom:
            return c
    if nom.startswith("Sol"):
        return "Clair"
    if nom.startswith("Pad"):
        return "Jaune"
    return "Gris"

# ------------------------------------------------------------------ formes de base (toutes convexes)
EXPORT = []
compteur = {}

def nommer(base):
    compteur[base] = compteur.get(base, 0) + 1
    return "%s_%d" % (base, compteur[base])

def objet(base, bm, rond, garder_nom=False, segments=4):
    nom = base if garder_nom else nommer(base)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    COLL.objects.link(o)
    if rond > 0:
        b = o.modifiers.new("Arrondi", "BEVEL")
        b.width = rond
        b.segments = segments
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(30)
        b.use_clamp_overlap = True
        b.harden_normals = True
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(materiau(couleur_de(base), base.startswith("Neon") or base.startswith("Pad")))
    EXPORT.append(o)
    if len(EXPORT) % 6 == 0:
        montrer()
    return o

def boite(base, cx, cy, z0, sx, sy, sz, rond=None, garder_nom=False):
    """Boîte arrondie posée : (cx, cy) = centre, z0 = bas, (sx, sy, sz) = taille. rond = rayon des arêtes."""
    if rond is None:
        rond = min(1.1, min(sx, sy, sz) * 0.24)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((cx, cy, z0 + sz / 2)) @ Matrix.Diagonal((sx, sy, sz, 1)))
    return objet(base, bm, rond, garder_nom)

def cylindre(base, cx, cy, z0, r, h, rond=None, sommets=40, garder_nom=False):
    if rond is None:
        rond = min(0.9, r * 0.3, h * 0.3)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sommets, radius1=r, radius2=r, depth=h,
                          matrix=Matrix.Translation((cx, cy, z0 + h / 2)))
    return objet(base, bm, rond, garder_nom)

def rampe(base, xa, ya, xb, yb, largeur, z_bas, z_haut, rond=0.5):
    """Rampe pleine (prisme) : bas en (xa, ya) à z_bas, haut en (xb, yb) à z_haut, posée sur z_bas."""
    L = math.hypot(xb - xa, yb - ya)
    h = z_haut - z_bas
    w = largeur / 2
    lip = 0.25                       # petit rebord au pied : évite une arête trop fine
    pts = [(0, -w, 0), (L, -w, 0), (L, w, 0), (0, w, 0), (L, -w, h), (L, w, h), (0, -w, lip), (0, w, lip)]
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in pts]
    for f in ((0, 3, 2, 1), (1, 2, 5, 4), (0, 1, 4, 6), (3, 7, 5, 2), (6, 4, 5, 7), (0, 6, 7, 3)):
        bm.faces.new([v[i] for i in f])
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    a = math.atan2(yb - ya, xb - xa)
    bmesh.ops.transform(bm, matrix=Matrix.Translation((xa, ya, z_bas)) @ Matrix.Rotation(a, 4, "Z"), verts=bm.verts)
    return objet(base, bm, rond)

def repere(nom, x, y, z):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.4, matrix=Matrix.Translation((x, y, z)))
    o = objet(nom, bm, 0, garder_nom=True)
    o.data.materials[0] = materiau("Violet", True)

def pad(lettre, x, y, cible):
    cylindre("Pad_" + lettre, x, y, 0, 2.6, 0.5, rond=0.2, garder_nom=True)
    cylindre("Neon_Jaune_Anneau", x, y, 0, 3.3, 0.3, rond=0.12)
    repere("Cible_" + lettre, *cible)

def sym4(f):
    """Appelle f(sx, sy) pour les 4 quarts de la map."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            f(sx, sy)

# ------------------------------------------------------------------ LA MAP (~250 x 250)
D = 126                      # demi-largeur jusqu'au milieu des murs (face intérieure à D - 1.5 = 124.5)
CHAUD = {"fort": "Rouge", "moyen": "Orange", "doux": "Rose", "sol": "Corail"}     # nord
FROID = {"fort": "Bleu", "moyen": "Cyan", "doux": "Vert", "sol": "Ciel"}          # sud
def camp(sy):
    return CHAUD if sy > 0 else FROID

# sol + zones de couleur
boite("Sol_Clair", 0, 0, -3, 2 * D + 4, 2 * D + 4, 3, rond=0.3)
for sy in (-1, 1):
    boite("Sol_" + camp(sy)["sol"], 0, sy * (D + 8) / 2, 0, 2 * D - 3, D - 9, 0.08, rond=0)
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=72, radius1=32, radius2=32, depth=0.1, matrix=Matrix.Translation((0, 0, 0.05)))
objet("Sol_Jaune_Centre", bm, 0)

# murs de bordure arrondis + néon dessus
for (cx, cy, sx, sy, coul, neon) in ((0, D, 2 * D + 3, 3, "Rouge", "Rose"), (0, -D, 2 * D + 3, 3, "Bleu", "Cyan"),
                                     (D, 0, 3, 2 * D - 3, "Violet", "Violet"), (-D, 0, 3, 2 * D - 3, "Violet", "Violet")):
    boite("Mur_" + coul, cx, cy, 0, sx, sy, 10, rond=1.2)
    if sx > sy:
        boite("Neon_" + neon + "_Mur", cx, cy, 10, sx - 2, 1.0, 0.35, rond=0.15)
    else:
        boite("Neon_" + neon + "_Mur", cx, cy, 10, 1.0, sy - 2, 0.35, rond=0.15)

# TOUR CENTRALE : niveau 1 (dessus Z=12, 46x46), niveau 2 (dessus Z=22, 20x20)
for sx in (-1, 1):
    for sy in (-1, 1):
        cylindre("Bloc_Violet_Pilier", sx * 18, sy * 18, 0, 3.2, 10.6)
        cylindre("Bloc_Violet_Pilier2", sx * 7.5, sy * 7.5, 12, 1.7, 8.6)
boite("Bloc_Blanc_Niveau1", 0, 0, 10.5, 46, 46, 1.5, rond=0.6)
boite("Bloc_Orange_Niveau2", 0, 0, 20.5, 20, 20, 1.5, rond=0.6)
for sy in (-1, 1):
    boite("Neon_Cyan_Bord1", 0, sy * 23.05, 10.9, 40, 0.35, 0.7, rond=0.12)
    boite("Neon_Jaune_Bord2", 0, sy * 10.05, 20.9, 16, 0.35, 0.7, rond=0.12)
# rampes sol -> niveau 1 (est / ouest)
rampe("Bloc_Blanc_Rampe", 52, 0, 23, 0, 12, 0, 12)
rampe("Bloc_Blanc_Rampe", -52, 0, -23, 0, 12, 0, 12)
# rampes niveau 1 -> niveau 2 : longent le bord nord (vers l'ouest) et le bord sud (vers l'est), palier collé au niveau 2
rampe("Bloc_Jaune_Rampe", 21.5, 16.5, -2, 16.5, 7, 12, 22)
boite("Bloc_Orange_Palier", -6, 15, 20.5, 8, 10, 1.5, rond=0.6)
rampe("Bloc_Jaune_Rampe", -21.5, -16.5, 2, -16.5, 7, 12, 22)
boite("Bloc_Orange_Palier", 6, -15, 20.5, 8, 10, 1.5, rond=0.6)
# murets du niveau 1 (couverture), coupés là où arrivent les rampes du sol
for sy in (-1, 1):
    c = camp(sy)["fort"]
    boite("Bloc_" + c + "_Muret", sy * -12, sy * 21.8, 12, 16, 1.6, 3.5, rond=0.7)
for sx in (-1, 1):
    boite("Bloc_Rose_Muret", sx * 21.8, sx * -14, 12, 1.6, 12, 3.5, rond=0.7)
# murets du niveau 2
for sx in (-1, 1):
    boite("Bloc_Orange_Muret2", sx * 9.2, 0, 22, 1.4, 10, 3, rond=0.6)
# petit cœur sous la tour
cylindre("Bloc_Jaune_Coeur", 0, 0, 0, 4, 4.5)

# PASSERELLES latérales (dessus Z=14) sur piliers ronds, rampes aux deux bouts
for sx in (-1, 1):
    x = sx * 88
    boite("Bloc_Blanc_Passerelle", x, 0, 12.5, 14, 124, 1.5, rond=0.6)
    for y in (-56, -28, 0, 28, 56):
        cylindre("Bloc_Violet_PilierP", x, y, 0, 2.3, 12.6)
    for (y0, y1) in ((-60, -8), (8, 60)):
        boite("Bloc_Violet_Rambarde", x + sx * 6.4, (y0 + y1) / 2, 14, 1.0, y1 - y0, 2.6, rond=0.45)
        boite("Neon_Violet_Rambarde", x + sx * 6.4, (y0 + y1) / 2, 16.6, 1.1, y1 - y0 - 1, 0.25, rond=0.1)
    for sy in (-1, 1):
        rampe("Bloc_Blanc_Rampe", x, sy * 95, x, sy * 62, 12, 0, 14)

# NIDS dans les coins (dessus Z=7) avec leur rampe
def nid(sx, sy):
    c = camp(sy)
    cx, cy = sx * 108, sy * 108
    boite("Bloc_" + c["moyen"] + "_Nid", cx, cy, 0, 26, 26, 7, rond=1.0)
    boite("Bloc_" + c["fort"] + "_MuretNid", cx - sx * 12, cy - sy * 4, 7, 1.6, 12, 3.2, rond=0.7)
    boite("Bloc_" + c["fort"] + "_MuretNid", cx + sx * 4, cy - sy * 12, 7, 12, 1.6, 3.2, rond=0.7)
    rampe("Bloc_Blanc_Rampe", sx * 108, sy * 70, sx * 108, sy * 95, 10, 0, 7)
sym4(nid)

# COUVERTURES au sol (nouvelle disposition, symétrique nord/sud et est/ouest)
for sy in (-1, 1):
    c = camp(sy)
    boite("Bloc_" + c["fort"] + "_Abri", 0, sy * 66, 0, 30, 7, 8)              # gros abri devant chaque camp
    boite("Bloc_" + c["doux"] + "_Muret", 0, sy * 96, 0, 18, 3, 3.5)           # muret bas (s'accroupir)
    pad("A" if sy > 0 else "B", 0, sy * 44, (0, sy * 4, 22.6))                 # jump pad -> sommet de la tour

def couvertures(sx, sy):
    c = camp(sy)
    # L près de la tour
    boite("Bloc_" + c["moyen"] + "_L", sx * 38, sy * 40, 0, 16, 5, 6)
    boite("Bloc_" + c["moyen"] + "_L", sx * 43.5, sy * 33.5, 0, 5, 8, 6)
    # gros pilier rond
    cylindre("Bloc_Jaune_Rond", sx * 58, sy * 24, 0, 3.8, 9)
    # gros cube + petit cube posé dessus
    boite("Bloc_" + c["fort"] + "_Cube", sx * 62, sy * 84, 0, 13, 13, 10)
    boite("Bloc_" + c["doux"] + "_Cube", sx * 64, sy * 86, 10, 7, 7, 5)
    # mini rampe-couverture (on peut monter dessus)
    rampe("Bloc_" + c["doux"] + "_Bosse", sx * 30, sy * 84, sx * 40, sy * 84, 8, 0, 4)
    boite("Bloc_" + c["doux"] + "_Bosse", sx * 43, sy * 84, 0, 6, 8, 4)
    # couloir le long des passerelles
    boite("Bloc_Blanc_Bloc", sx * 108, sy * 30, 0, 8, 14, 6)
    cylindre("Bloc_" + c["moyen"] + "_Borne", sx * 70, sy * 52, 0, 2.6, 5)
    # remplissage du milieu de terrain
    boite("Bloc_" + c["doux"] + "_Caisse", sx * 46, sy * 62, 0, 8, 8, 7)
    boite("Bloc_Blanc_Paroi", sx * 22, sy * 52, 0, 3, 14, 7)
    cylindre("Bloc_" + c["fort"] + "_Rond", sx * 26, sy * 108, 0, 3.2, 6)
sym4(couvertures)
for sx in (-1, 1):
    boite("Bloc_Blanc_Central", sx * 68, 0, 0, 6, 20, 6)                        # entre rampe de la tour et passerelle

# repères pour le jeu (taille / orientation)
repere("Marqueur_Origine", 0, 0, 0)
repere("Marqueur_Echelle", 100, 0, 0)
repere("Marqueur_Haut", 0, 0, 10)

TRIS = 0
dg = bpy.context.evaluated_depsgraph_get()
for o in EXPORT:
    me = o.evaluated_get(dg).to_mesh()
    TRIS += sum(len(p.vertices) - 2 for p in me.polygons)
    o.evaluated_get(dg).to_mesh_clear()

# ------------------------------------------------------------------ rendus de contrôle + export
def camera(pos, cible, ortho=None, focale=None):
    cd = bpy.data.cameras.new("Cam")
    cam = bpy.data.objects.new("Cam", cd)
    scene.collection.objects.link(cam)
    cam.location = pos
    cam.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    if focale:
        cd.lens = focale
    cd.clip_end = 2000
    return cam

def rendre(cam, fichier):
    scene.camera = cam
    scene.render.filepath = os.path.join(DOSSIER, fichier)
    bpy.ops.render.render(write_still=True)

def rendus_et_export():
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 720
    for moteur in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"):
        try:
            scene.render.engine = moteur
            break
        except TypeError:
            continue
    world = bpy.data.worlds.new("Ciel")
    scene.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.35, 0.6, 1.0, 1)
    bg.inputs[1].default_value = 1.0
    sd = bpy.data.lights.new("Soleil", "SUN")
    sd.energy = 4
    sun = bpy.data.objects.new("Soleil", sd)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(40), math.radians(15), math.radians(30))
    rendre(camera((0, 0, 400), (0, 0, 0), ortho=262), "map_dessus.png")
    rendre(camera((190, -190, 130), (0, 0, 2), focale=30), "map_34.png")
    rendre(camera((-30, -110, 5.5), (0, 0, 9), focale=22), "map_joueur.png")
    bpy.ops.object.select_all(action="DESELECT")
    for o in EXPORT:
        o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
        mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z", axis_up="Y", bake_space_transform=True,
    )
    print("ARCADE : objets", len(EXPORT), "- triangles", TRIS)

if EN_DIRECT:
    montrer()
    print("ARCADE (en direct) : objets", len(EXPORT), "- triangles", TRIS)
else:
    rendus_et_export()
