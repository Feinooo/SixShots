# Construit VERTEX, l'exporte (FBX + JSON) et fait les rendus de contrôle + verifs.txt — Blender en arrière-plan :
#   blender -b --factory-startup -P vertex_rendus.py -- [export] [plan] [aerien] [oeil] [verifs] [vite]
# (sans argument : tout). Rendus Eevee, lumière de plein jour proche du jeu (soleil haut, ciel clair, vue Standard).
import bpy, bmesh, math, os, sys, json, importlib.util
import mathutils

ICI = r"C:\Users\User\Documents\SixShots\blender\maps\vertex"
P = os.path.join(ICI, "map_vertex.py")
G = {"__name__": "vertex"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
tout = not [a for a in args if a != "vite"]
REND = os.path.join(ICI, "rendus")
os.makedirs(REND, exist_ok=True)

sc = G["construire"]()
json.dump(G["TRIANGLES"], open(os.path.join(REND, "_triangles.json"), "w", encoding="utf-8"), indent=0)
if tout or "export" in args:
    G["exporter"](ICI)

# --- réglages de rendu ---
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = e
        break
    except TypeError:
        pass
sc.render.resolution_x, sc.render.resolution_y = (960, 540) if "vite" in args else (1600, 900)
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
try:
    sc.eevee.taa_render_samples = 32 if "vite" in args else 64
except Exception:
    pass
w = bpy.data.worlds.get("Vertex_Ciel") or bpy.data.worlds.new("Vertex_Ciel")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.50, 0.68, 1.0, 1)     # ciel clair bleu-lavande
bg.inputs[1].default_value = 1.15
sun = bpy.data.objects.get("Vertex_Soleil")
if sun is None:
    sun = bpy.data.objects.new("Vertex_Soleil", bpy.data.lights.new("Vertex_Soleil", "SUN"))
    sc.collection.objects.link(sun)
sun.data.energy = 3.4
sun.data.angle = math.radians(1.0)
# soleil haut (heure 13,6, latitude 30 comme GRIDLOCK) : ~58° au-dessus de l'horizon, venant du sud-ouest
sun.rotation_euler = (math.radians(32), 0, math.radians(-35))
cam = bpy.data.objects.get("Vertex_Camera")
if cam is None:
    cam = bpy.data.objects.new("Vertex_Camera", bpy.data.cameras.new("Vertex_Camera"))
    sc.collection.objects.link(cam)
sc.camera = cam
cam.data.clip_end = 2000

def vise(pos, cible):
    cam.location = pos
    d = mathutils.Vector(cible) - mathutils.Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def rendu(nom):
    sc.render.filepath = os.path.join(REND, nom)
    bpy.ops.render.render(write_still=True)
    print("rendu", nom)

def emission(nom, rgb):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*rgb, 1)
    e.inputs["Strength"].default_value = 1.0
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m

# --- plan : vue de dessus orthographique + contours des collisions, spawns (vert), barils (rouge) ---
if tout or "plan" in args:
    D = G["D"]
    me = bpy.data.meshes.new("Vertex_Contours")
    bm = bmesh.new()
    Z = 70
    def trait(x0, y0, x1, y1, e=0.35):
        if abs(x1 - x0) > abs(y1 - y0):
            a, b = sorted((x0, x1))
            G["bm_boite"](bm, a - e, b + e, y0 - e, y0 + e, Z, Z + 0.1)
        else:
            a, b = sorted((y0, y1))
            G["bm_boite"](bm, x0 - e, x0 + e, a - e, b + e, Z, Z + 0.1)
    for fam, t, b, haut in G["solides_collision"]():
        if fam == "sol" and t == "box":
            continue
        x0, x1, y0, y1 = b[:4]
        x0, x1 = max(x0, -D - 4), min(x1, D + 4)
        y0, y1 = max(y0, -D - 4), min(y1, D + 4)
        for (a, c, d_, e_) in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
            trait(a, c, d_, e_)
        if t == "rampe":
            # flèche de pente : trait du bas vers le haut de la rampe
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if haut in ("+x", "-x"):
                trait(x0 + 2, cy, x1 - 2, cy, 0.25)
            else:
                trait(cx, y0 + 2, cx, y1 - 2, 0.25)
    bm.to_mesh(me)
    bm.free()
    oc = bpy.data.objects.new("Vertex_Contours", me)
    sc.collection.objects.link(oc)
    oc.data.materials.append(emission("Vertex_Trait", (0.02, 0.03, 0.12)))
    def disques(nom, pts, r, rgb):
        me = bpy.data.meshes.new(nom)
        bm = bmesh.new()
        for (x, y, z) in pts:
            bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=r,
                                    matrix=mathutils.Matrix.Translation((x, y, Z + 1)))
            bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=r * 0.55,
                                    matrix=mathutils.Matrix.Translation((x, y, Z + 1.2)))
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nom, me)
        sc.collection.objects.link(ob)
        ob.data.materials.append(emission(nom + "_m", rgb))
        return ob
    os_ = disques("Vertex_Spawns", G["SPAWNS"], 3.0, (0.05, 0.85, 0.15))
    ob_ = disques("Vertex_Barils", G["BARILS"], 2.4, (0.95, 0.05, 0.05))
    over = [oc, os_, ob_]
    for o in over:
        o.visible_shadow = False
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2 * D + 20
    vise((0, 0, 300), (0, 0, 0))
    cam.rotation_euler = (0, 0, 0)
    rx, ry = sc.render.resolution_x, sc.render.resolution_y
    sc.render.resolution_x = sc.render.resolution_y = 1400
    rendu("plan.png")
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    for o in over:
        bpy.data.objects.remove(o, do_unlink=True)
    cam.data.type = "PERSP"

# --- vue aérienne 3/4 ---
if tout or "aerien" in args:
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(42)
    vise((-150, -205, 165), (0, 4, -6))
    rendu("aerien.png")
    vise((175, -150, 120), (0, 0, -4))
    rendu("aerien_2.png")

# --- 6 vues à hauteur d'yeux (caméra à 4,5 studs du sol, FOV vertical 70°) ---
VUES = G.get("VUES_OEIL", [])
if tout or "oeil" in args:
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(70)
    for i, (x, y, h, cx, cy, ch, legende) in enumerate(VUES, 1):
        vise((x, y, h + 4.5), (cx, cy, ch + 4.5))
        rendu("oeil_%d.png" % i)

if tout or "verifs" in args:
    spec = importlib.util.spec_from_file_location("vertex_verifs", os.path.join(ICI, "vertex_verifs.py"))
    V = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(V)
    txt = V.verifier(G, G["TRIANGLES"], 4.0)
    if VUES:
        txt += "\nVUES À HAUTEUR D'YEUX (rendus/oeil_N.png) :\n" + "".join(
            "   oeil_%d : %s\n" % (i, v[6]) for i, v in enumerate(VUES, 1))
    open(os.path.join(ICI, "verifs.txt"), "w", encoding="utf-8").write(txt)
