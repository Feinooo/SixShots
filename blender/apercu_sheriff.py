"""
SIX SHOTS — aperçu d'un geste du Sheriff « comme en jeu » (caméra FOV 80, SHERIFF_HANCHE, bras accroché au coude).
Lancer :  GESTE=<nom> [MOMENTS=0.1,0.2,...] blender --background --factory-startup --python apercu_sheriff.py -- <rendus> <fbx>
Construit le gun avec sheriff.py (export dans <fbx>, donc mettre un dossier temporaire), lit la table GESTES
dans ArenaJeu.client.lua et rend geste_<nom>_00.png ... Le bras est un simple bloc (même taille que dans le jeu).
"""
import bpy, math, os, re, runpy, sys
from mathutils import Vector, Matrix

ICI = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[sys.argv.index("--") + 1:]
DOSSIER = args[0]
mod = runpy.run_path(os.path.join(ICI, "sheriff.py"))  # construit le gun (et exporte dans args[1])
GUN = [o for o in mod["EXPORT"] if not o.name.startswith("Marqueur")]
scene = bpy.context.scene

NOM = os.environ.get("GESTE", "sortieSheriff")
texte = open(os.path.join(ICI, "..", "src", "StarterPlayerScripts", "ArenaJeu.client.lua"), encoding="utf-8").read()

def bloc(source, debut):
    i = source.index("{", debut)
    prof = 0
    for j in range(i, len(source)):
        if source[j] == "{":
            prof += 1
        elif source[j] == "}":
            prof -= 1
            if prof == 0:
                return source[i + 1:j]
    raise ValueError("accolade non fermée")

gestes = bloc(texte, re.search(r"local GESTES = ", texte).start())
m = re.search(r"\n\t" + NOM + r" = \{", gestes)
DEF = re.sub(r"--[^\n]*", "", bloc(gestes, m.start()))
r = re.search(r"\bdroite\s*=\s*\{", DEF)
CLES = []
for c in re.finditer(r"\{([^{}]*)\}", bloc(DEF, r.start())):
    mor = [x.strip() for x in c.group(1).split(",") if x.strip()]
    CLES.append(tuple(float(x) for x in mor[:7]) + ((mor[7].strip('"') if len(mor) > 7 else None),))
COURBES = {"vif": lambda u: 1 - (1 - u) ** 2, "lent": lambda u: u * u, "tenu": lambda u: u * u * (3 - 2 * u)}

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
    if a[7] in COURBES:
        u = COURBES[a[7]](u)
    v = [0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
         for p0, p1, p2, p3 in ((av[k], a[k], b[k], ap[k]) for k in range(1, 7))]
    return cfr(*v)

def repere(pos, X, Y, Z):
    return Matrix(((X.x, Y.x, Z.x, pos.x), (X.y, Y.y, Z.y, pos.y), (X.z, Y.z, Z.z, pos.z), (0, 0, 0, 1)))

def look_at(pos, cible, haut=Vector((0, 1, 0))):
    look = (cible - pos).normalized()
    droite = look.cross(haut).normalized()
    return repere(pos, droite, droite.cross(look), -look)

C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # Roblox caméra -> Blender
L = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))     # modèle Blender -> repère Roblox de l'arme
PRISE = Vector((0, 0.08, 0.0))
HANCHE = Matrix.Translation((1.05, -1.25, -2.6)) @ cfr(0, 0, 0, 0.12, 0.24, 0.16)
GRIP_LOCAL = Vector((0, -0.12, 0.14))
GRIP = HANCHE @ GRIP_LOCAL
E = Vector((0.9, -1.05, 1.5)).normalized()
COUDE = GRIP + E * 3.5

base_gun = {o: o.matrix_world.copy() for o in GUN}
for o in scene.objects:  # cache les outils de découpe de sheriff.py
    if o.type == "MESH" and o not in GUN:
        o.hide_render = True
peau = bpy.data.materials.new("Peau")
peau.diffuse_color = (0.42, 0.25, 0.16, 1)
try:
    peau.use_nodes = True
    next(n for n in peau.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[0].default_value = (0.42, 0.25, 0.16, 1)
except Exception:
    pass
bpy.ops.mesh.primitive_cube_add(size=1)
avant_bras = bpy.context.active_object
avant_bras.data.materials.append(peau)
bpy.ops.mesh.primitive_cube_add(size=1)
poing = bpy.context.active_object
poing.data.materials.append(peau)

bpy.ops.object.light_add(type="SUN", rotation=(math.radians(40), math.radians(-25), math.radians(20)))
bpy.context.active_object.data.energy = 3
bpy.ops.object.camera_add(location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
cam = bpy.context.active_object
cam.data.sensor_fit = "VERTICAL"
cam.data.angle = math.radians(80)
cam.data.clip_start = 0.05
scene.camera = cam
scene.render.resolution_x, scene.render.resolution_y = 640, 360
scene.render.resolution_percentage = 100
try:
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.6, 0.68, 1)
except Exception:
    pass

moments = [float(x) for x in os.environ.get("MOMENTS", "").split(",") if x] or [i / 11 for i in range(12)]
for k, p in enumerate(moments):
    R = HANCHE @ pose(p)
    for o, m0 in base_gun.items():
        o.matrix_world = C @ R @ L @ Matrix.Translation(-PRISE) @ m0
    main = R @ GRIP_LOCAL
    d = (COUDE - main).normalized()
    haut = (R.to_3x3().normalized() @ HANCHE.to_3x3().normalized().inverted()) @ Vector((0, 1, 0))
    if abs(d.dot(haut)) > 0.95:
        haut = Vector((0, 1, 0))
    F = look_at(main, main - d, haut)
    avant_bras.matrix_world = C @ F @ Matrix.Translation((0, 0, 0.26 + 2.3)) @ Matrix.Diagonal((0.96, 0.93, 4.6, 1))
    poing.matrix_world = C @ F @ Matrix.Translation((0, 0, 0.01)) @ Matrix.Diagonal((0.88, 0.95, 0.5, 1))
    scene.render.filepath = os.path.join(DOSSIER, "geste_%s_%02d.png" % (NOM, k))
    bpy.ops.render.render(write_still=True)
    print("image", k, "p =", round(p, 3))
