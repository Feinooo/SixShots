"""
SIX SHOTS — map « ARCADE PLAZA » (style arène arcade), générée par script dans Blender.
Lancer :  blender --background --factory-startup --python map_arcade.py -- <dossier_rendus> <fichier.fbx>

1 unité = 1 stud. X = est, Y = nord, Z = haut. Le sol est à Z = 0, la map fait 116 x 116.
Règle : chaque objet est une forme CONVEXE simple (boîte / cylindre) -> collisions justes dans Roblox.
Noms = rôle + couleur (lus par le jeu) : Sol_*, Bloc_<Couleur>_*, Mur_*, Neon_<Couleur>_*,
Pad_X (jump pad) + Cible_X (où il envoie), Marqueur_Origine / Marqueur_Echelle (+100 en X) / Marqueur_Haut (+10 en Z).
"""
import bpy, math, os, sys
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DOSSIER = args[0] if len(args) > 0 else os.path.join(os.path.dirname(__file__), "rendus")
FBX = args[1] if len(args) > 1 else os.path.join(os.path.dirname(__file__), "map_arcade.fbx")
os.makedirs(DOSSIER, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# palette arcade (même noms que dans le jeu)
PALETTE = {
    "Clair": (0.78, 0.79, 0.83), "Blanc": (0.86, 0.87, 0.9), "Gris": (0.55, 0.57, 0.62),
    "Rouge": (0.95, 0.25, 0.22), "Orange": (1.0, 0.55, 0.15), "Jaune": (1.0, 0.82, 0.15),
    "Bleu": (0.18, 0.45, 0.95), "Cyan": (0.1, 0.85, 0.95), "Violet": (0.55, 0.3, 0.95),
}
MATS = {}
def materiau(nom_couleur, neon=False):
    cle = nom_couleur + ("_N" if neon else "")
    if cle in MATS:
        return MATS[cle]
    rgb = PALETTE.get(nom_couleur, (0.8, 0.8, 0.8))
    m = bpy.data.materials.new(cle)
    m.diffuse_color = (*rgb, 1)
    try:
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Roughness"].default_value = 0.45
        if neon:
            b.inputs["Emission Color"].default_value = (*rgb, 1)
            b.inputs["Emission Strength"].default_value = 5
    except Exception:
        pass
    MATS[cle] = m
    return m

def couleur_de(nom):
    for c in PALETTE:
        if "_" + c in nom or nom.startswith(c):
            return c
    if nom.startswith("Sol"):
        return "Clair"
    return "Gris"

EXPORT = []
compteur = {}

def nommer(base):
    compteur[base] = compteur.get(base, 0) + 1
    return "%s_%d" % (base, compteur[base])

def finir(o, base, biseau, segments=1, garder_nom=False):
    nom = base if garder_nom else nommer(base)
    o.name = nom
    o.data.name = nom
    if biseau > 0:
        b = o.modifiers.new("Biseau", "BEVEL")
        b.width = biseau
        b.segments = segments
        b.limit_method = "ANGLE"
    o.data.materials.append(materiau(couleur_de(base), base.startswith("Neon") or base.startswith("Pad")))
    EXPORT.append(o)
    return o

# AGRANDISSEMENT : toute la map est décrite à l'échelle d'origine (116 x 116) puis agrandie ici.
# EH = largeur/profondeur (x1.42 -> surface x2), EV = hauteur (x1.15 : les marches restent à 1 stud)
EH, EV = 1.42, 1.15

def boite_brute(base, cx, cy, z0, sx, sy, sz, biseau=0.3, garder_nom=False):
    """Boîte posée, en studs réels : (cx, cy) = centre, z0 = bas, (sx, sy, sz) = taille."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, z0 + sz / 2))
    o = bpy.context.active_object
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finir(o, base, min(biseau * 0.25, 0.15, sx / 2.2, sy / 2.2, sz / 2.2), garder_nom=garder_nom)

def boite(base, cx, cy, z0, sx, sy, sz, biseau=0.3, garder_nom=False):
    """Boîte à l'échelle d'origine (agrandie automatiquement). Les objets très fins (néons) ne s'épaississent pas."""
    ex = EH if sx > 1 else 1
    ey = EH if sy > 1 else 1
    ez = EV if sz > 0.5 else 1
    return boite_brute(base, cx * EH, cy * EH, z0 * EV, sx * ex, sy * ey, sz * ez, biseau, garder_nom)

def cylindre(base, cx, cy, z0, rayon, hauteur, biseau=0.05, garder_nom=False, sommets=32, agrandir_rayon=True):
    r = rayon * (EH if agrandir_rayon else 1)
    h = hauteur * (EV if hauteur > 0.5 else 1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=sommets, radius=r, depth=h, location=(cx * EH, cy * EH, z0 * EV + h / 2))
    return finir(bpy.context.active_object, base, biseau, garder_nom=garder_nom)

def repere(nom, x, y, z, brut=False):
    pos = (x, y, z) if brut else (x * EH, y * EH, z * EV)
    bpy.ops.mesh.primitive_cube_add(size=0.4, location=pos)
    o = bpy.context.active_object
    o.name = nom
    o.data.name = nom
    o.data.materials.append(materiau("Violet", True))
    EXPORT.append(o)

def escalier(base, x_bas, x_haut, cy, largeur, hauteur):
    """Marches de 1 stud qui montent de x_bas vers x_haut (chaque marche = 1 objet), échelle d'origine en entrée."""
    xb, xh, y, l = x_bas * EH, x_haut * EH, cy * EH, largeur * EH
    n = int(round(hauteur * EV))
    pas = (xh - xb) / n
    for i in range(1, n + 1):
        boite_brute(base, xb + pas * (i - 0.5), y, 0, abs(pas) + 0.02, l, i, biseau=0.12)

def pad(lettre, x, y, z, cible):
    # les pads gardent leur taille (2.3 de rayon) : seule leur position s'agrandit
    cylindre("Pad_" + lettre, x, y, z, 2.3, 0.45, biseau=0.12, garder_nom=True, agrandir_rayon=False)
    cylindre("Neon_Jaune_Anneau", x, y, z, 2.8, 0.3, biseau=0.08, agrandir_rayon=False)
    repere("Cible_" + lettre, *cible)

# ------------------------------------------------------------------ LA MAP (en studs réels, ~190 x 190)
B = boite_brute  # tout est donné en studs réels ici

def marches(base, axe, a_bas, a_haut, autre, largeur, hauteur, z0=0.0):
    """Marches de 1 stud. axe = "x" ou "y" : on monte de a_bas vers a_haut ; autre = position sur l'autre axe."""
    n = int(round(hauteur))
    pas = (a_haut - a_bas) / n
    for i in range(1, n + 1):
        a = a_bas + pas * (i - 0.5)
        if axe == "x":
            B(base, a, autre, z0, abs(pas) + 0.02, largeur, i, biseau=0.12)
        else:
            B(base, autre, a, z0, largeur, abs(pas) + 0.02, i, biseau=0.12)

D = 96  # demi-largeur jusqu'au milieu des murs

# sol + zones de couleur
B("Sol_Clair", 0, 0, -2.5, 2 * D + 4, 2 * D + 4, 2.5, biseau=0.2)
B("Sol_Rouge", 0, 62.25, 0, 2 * D - 3, 64.5, 0.06, biseau=0)  # touche pile le pied des murs
B("Sol_Bleu", 0, -62.25, 0, 2 * D - 3, 64.5, 0.06, biseau=0)
bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=27, depth=0.07, location=(0, 0, 0.035))
finir(bpy.context.active_object, "Sol_Jaune_Centre", 0)

# murs de bordure + néon dessus
for (cx, cy, sx, sy, coul, neon) in ((0, D, 2 * D + 3, 3, "Rouge", "Rouge"), (0, -D, 2 * D + 3, 3, "Bleu", "Bleu"),
                                     (D, 0, 3, 2 * D - 3, "Blanc", "Cyan"), (-D, 0, 3, 2 * D - 3, "Blanc", "Cyan")):
    B("Mur_" + coul, cx, cy, 0, sx, sy, 8, biseau=0.5)
    B("Neon_" + neon + "_Mur", cx, cy, 8, sx, 1.2, 0.3, biseau=0) if sx > sy else B("Neon_" + neon + "_Mur", cx, cy, 8, 1.2, sy, 0.3, biseau=0)

# TOUR CENTRALE — niveau 1 (dessus à Z=12), niveau 2 (dessus à Z=23)
for sx in (-1, 1):
    for sy in (-1, 1):
        B("Bloc_Gris_Pilier", sx * 16, sy * 16, 0, 6, 6, 10.5, biseau=0.5)
B("Bloc_Blanc_Niveau1", 0, 0, 10.5, 40, 40, 1.5, biseau=0.3)
for sy in (-1, 1):
    B("Neon_Cyan_Bord1", 0, sy * 20.1, 10.7, 40, 0.3, 0.8, biseau=0)
for sy, coul in ((1, "Rouge"), (-1, "Bleu")):
    for sx in (-1, 1):
        B("Bloc_" + coul + "_Muret", sx * 12.5, sy * 19, 12, 15, 2, 4.5, biseau=0.5)
for sx in (-1, 1):
    for sy in (-1, 1):
        B("Bloc_Gris_Pilier2", sx * 9, sy * 9, 12, 3, 3, 9.5, biseau=0.4)
B("Bloc_Orange_Niveau2", 0, 0, 21.5, 24, 24, 1.5, biseau=0.3)
for sx in (-1, 1):
    B("Bloc_Orange_Muret2", sx * 11.3, 0, 23, 1.4, 12, 3, biseau=0.3)
# escaliers sol -> niveau 1 (est / ouest), niveau 1 -> niveau 2 (nord / sud, dans l'ouverture des murets)
marches("Bloc_Blanc_Marche", "x", 40, 20, 0, 12, 12)
marches("Bloc_Blanc_Marche", "x", -40, -20, 0, 12, 12)
marches("Bloc_Blanc_Marche", "y", 20, 12, 0, 8, 11, z0=12)
marches("Bloc_Blanc_Marche", "y", -20, -12, 0, 8, 11, z0=12)

# PASSERELLES latérales (dessus à Z=15)
for sx in (-1, 1):
    x = sx * 66
    B("Bloc_Blanc_Passerelle", x, 0, 13.5, 14, 108, 1.5, biseau=0.3)
    for y in (-50, -25, 0, 25, 50):
        B("Bloc_Gris_PilierP", x, y, 0, 4, 4, 13.5, biseau=0.4)
    for (y0, y1) in ((-54, -6), (6, 54)):
        B("Bloc_Violet_Rambarde", x + sx * 6.6, (y0 + y1) / 2, 15, 0.8, y1 - y0, 2.5, biseau=0.2)
        B("Neon_Violet_Rambarde", x + sx * 6.6, (y0 + y1) / 2, 17.5, 0.9, y1 - y0, 0.25, biseau=0)
    marches("Bloc_Blanc_Marche", "x", sx * 88, sx * 73, 0, 10, 15)

# GROS ABRIS (cachent tout le corps) — chaud au nord, froid au sud
for sy, coul, coul2 in ((1, "Rouge", "Orange"), (-1, "Bleu", "Cyan")):
    B("Bloc_" + coul, 0, sy * 56, 0, 22, 6, 7, biseau=0.6)
    for sx in (-1, 1):
        B("Bloc_" + coul2, sx * 32, sy * 44, 0, 14, 6, 6, biseau=0.6)
        B("Bloc_" + coul, sx * 20, sy * 78, 0, 12, 12, 9, biseau=0.6)
        B("Bloc_" + coul2, sx * 46, sy * 24, 0, 8, 8, 6, biseau=0.6)
        B("Bloc_" + coul, sx * 84, sy * 30, 0, 6, 16, 6, biseau=0.6)
        B("Bloc_Jaune", sx * 44, sy * 76, 0, 8, 8, 7, biseau=0.6)
for sx in (-1, 1):
    B("Bloc_Blanc", sx * 50, 0, 0, 6, 16, 6, biseau=0.6)

# repères pour le jeu (taille / orientation)
repere("Marqueur_Origine", 0, 0, 0, brut=True)
repere("Marqueur_Echelle", 100, 0, 0, brut=True)
repere("Marqueur_Haut", 0, 0, 10, brut=True)

for o in EXPORT:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    try:
        bpy.ops.object.shade_auto_smooth(angle=math.radians(35))
    except Exception:
        pass

# ------------------------------------------------------------------ rendus de contrôle
def camera(pos, cible, ortho=None, focale=None):
    bpy.ops.object.camera_add(location=pos)
    cam = bpy.context.active_object
    cam.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if ortho:
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = ortho
    if focale:
        cam.data.lens = focale
    cam.data.clip_end = 1000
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
world = bpy.data.worlds.new("Ciel")
scene.world = world
try:
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.7, 1.0, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
except Exception:
    pass
bpy.ops.object.light_add(type="SUN", location=(0, 0, 50))
soleil = bpy.context.active_object
soleil.data.energy = 4
soleil.rotation_euler = (math.radians(40), math.radians(15), math.radians(30))

rendre(camera((0, 0, 300), (0, 0, 0), ortho=205), "map_dessus.png")
rendre(camera((155, -155, 110), (0, 0, 2), focale=30), "map_34.png")
rendre(camera((-30, -88, 5.5), (0, 0, 9), focale=22), "map_joueur.png")

# ------------------------------------------------------------------ export FBX
bpy.ops.object.select_all(action="DESELECT")
for o in EXPORT:
    o.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
    mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
    axis_forward="-Z", axis_up="Y", bake_space_transform=True,
)
print("SIX SHOTS MAP : objets", len(EXPORT))