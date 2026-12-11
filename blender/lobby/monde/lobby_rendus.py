# Construit le LOBBY, l'exporte (FBX + JSON) et fait les rendus de contrôle + verifs.txt — Blender en arrière-plan :
#   blender -b --factory-startup -P lobby_rendus.py -- [export] [plan] [aerien] [oeil] [verifs] [direct] [vite]
# (sans argument : tout). Rendus Eevee, lumière de plein jour proche du jeu (soleil haut, ciel clair, vue Standard).
# Les textes des enseignes / tableaux, les caisses posées sur les socles et sur les piles et l'arme du présentoir
# sont PROVISOIRES : collection « Lobby_Apercu », créée APRÈS l'export (jamais dans le FBX), pour juger la lisibilité.
# « direct » : écrit aussi _direct/lobby_direct.blend (objets du lobby seulement) pour l'afficher dans le Blender du
# user (lobby_direct.py), sans calcul lourd dans sa fenêtre.
import bpy, bmesh, math, os, sys, json, importlib.util
import mathutils

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde"
P = os.path.join(ICI, "lobby.py")
G = {"__name__": "lobby"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
tout = not [a for a in args if a != "vite"]
REND = os.path.join(ICI, "rendus")
os.makedirs(REND, exist_ok=True)

sc = G["construire"]()
json.dump(G["TRIANGLES"], open(os.path.join(REND, "_triangles.json"), "w", encoding="utf-8"), indent=0)
if tout or "export" in args:
    G["exporter"](ICI)
if tout or "direct" in args:
    dd = os.path.join(r"C:\Users\User\AppData\Local\Temp\claude\s\202472330291\scratchpad", "_direct")
    os.makedirs(dd, exist_ok=True)
    objs = set(bpy.data.collections[G["COLL"]].objects)
    bpy.data.libraries.write(os.path.join(dd, "lobby_direct.blend"), objs, path_remap="ABSOLUTE")
    print("écrit", os.path.join(dd, "lobby_direct.blend"), len(objs), "objets")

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
w = bpy.data.worlds.get("Lobby_Ciel") or bpy.data.worlds.new("Lobby_Ciel")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.50, 0.68, 1.0, 1)     # ciel clair bleu-lavande (comme VERTEX)
bg.inputs[1].default_value = 1.15
ap = bpy.data.collections.get(G["COLL_APERCU"]) or bpy.data.collections.new(G["COLL_APERCU"])
if ap.name not in sc.collection.children:
    sc.collection.children.link(ap)
for o in list(ap.objects):
    bpy.data.objects.remove(o, do_unlink=True)
sun = bpy.data.objects.new("Lobby_Soleil", bpy.data.lights.new("Lobby_Soleil", "SUN"))
ap.objects.link(sun)
sun.data.energy = 3.4
sun.data.angle = math.radians(1.0)
sun.rotation_euler = (math.radians(32), 0, math.radians(-35))     # soleil haut (heure 13,6), du sud-ouest
cam = bpy.data.objects.new("Lobby_Camera", bpy.data.cameras.new("Lobby_Camera"))
ap.objects.link(cam)
sc.camera = cam
cam.data.clip_end = 3000
lin = G["lin"]

def vise(pos, cible):
    cam.location = pos
    d = mathutils.Vector(cible) - mathutils.Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def rendu(nom):
    sc.render.filepath = os.path.join(REND, nom)
    bpy.ops.render.render(write_still=True)
    print("rendu", nom)

def emission(nom, rgb, force=1.0):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (lin(rgb[0]), lin(rgb[1]), lin(rgb[2]), 1)
    e.inputs["Strength"].default_value = force
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m

def texte(nom, corps, C, R, U, N, larg, haut, rgb, rempl=0.86, rempl_h=0.62, gras=True):
    """texte provisoire posé à plat devant un panneau : C centre, R droite, U haut, N normale (vers le joueur)"""
    cu = bpy.data.curves.new(nom, "FONT")
    cu.body = corps
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = 1.0
    cu.space_line = 1.05
    ob = bpy.data.objects.new(nom, cu)
    ap.objects.link(ob)
    ob.data.materials.append(emission("Apercu_texte_%d_%d_%d" % rgb, rgb))
    bpy.context.view_layer.update()
    wd, ht = max(ob.dimensions.x, 1e-3), max(ob.dimensions.y, 1e-3)
    s = min(larg * rempl / wd, haut * rempl_h / ht)
    M = mathutils.Matrix((R, U, N)).transposed().to_4x4()
    ob.matrix_world = mathutils.Matrix.Translation(C) @ M @ mathutils.Matrix.Scale(s, 4)
    ob.visible_shadow = False
    return ob

# --- textes provisoires sur les enseignes et les tableaux ---
for nom, pa in G["PANNEAUX"].items():
    if not pa["texte"]:
        continue
    cx, cy, cz = pa["centre"]
    nx, ny = pa["normale"]
    s = pa["ep"] / 2 + 0.04
    N = mathutils.Vector((nx, ny, 0))
    R = mathutils.Vector((-ny, nx, 0))
    U = mathutils.Vector((0, 0, 1))
    C = mathutils.Vector((cx + nx * s, cy + ny * s, cz))
    if nom.startswith("Tableau_") and nom != "Tableau_Passe":
        texte(nom + "_t", pa["texte"], C + U * pa["haut"] * 0.40, R, U, N, pa["larg"], pa["haut"] * 0.12, (255, 205, 70))
        lignes = "\n".join("%d.  PLAYER%02d   %d" % (i, i, 1000 - 87 * i) for i in range(1, 11))
        texte(nom + "_l", lignes, C - U * pa["haut"] * 0.08, R, U, N, pa["larg"] * 0.9, pa["haut"] * 0.8, (235, 240, 255),
              rempl=0.9, rempl_h=0.95)
    elif nom == "Tableau_Passe":
        texte(nom + "_t", "BATTLE PASS  -  TIER 12", C + U * pa["haut"] * 0.36, R, U, N, pa["larg"], pa["haut"] * 0.16, (255, 255, 255))
        for i in range(6):
            # paliers provisoires (petites cases)
            bm = bmesh.new()
            me = bpy.data.meshes.new("palier")
            cc = C + R * (-pa["larg"] * 0.39 + i * pa["larg"] * 0.156) - U * pa["haut"] * 0.08
            G["bm_boite_orientee"](bm, cc, R, U, N, 3.0, 4.6, 0.05)
            bm.to_mesh(me)
            bm.free()
            o = bpy.data.objects.new("palier%d" % i, me)
            ap.objects.link(o)
            o.data.materials.append(emission("Apercu_palier%d" % (i < 3), (80, 195, 110) if i < 3 else (120, 140, 200)))
    else:
        texte(nom + "_t", pa["texte"], C, R, U, N, pa["larg"], pa["haut"], pa["couleur_texte"])

# --- caisses provisoires (socles, piles de décor) et arme du présentoir ---
COUL_TYPE = {"Starter": (80, 195, 110), "Outlaw": (70, 140, 255), "Bounty": (165, 90, 245), "Vault": (255, 165, 40),
             "Noel": (230, 40, 60)}
mat_bois = G["materiau"]("caisse")

def caisse_apercu(nom, centre, rot_deg, type_, L=4.5, H=3.2, Pp=3.2):
    a = math.radians(rot_deg)
    R = (math.cos(a), math.sin(a), 0.0)
    F = (-math.sin(a), math.cos(a), 0.0)
    for k, (dl, dh, dp, mat) in enumerate(((L, H, Pp, mat_bois), (L + 0.08, 0.7, Pp + 0.08, None))):
        bm = bmesh.new()
        me = bpy.data.meshes.new(nom)
        G["bm_boite_orientee"](bm, centre, R, (0, 0, 1), F, dl, dh, dp)
        uv = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops:
                co = l.vert.co
                n = f.normal
                ax = max(range(3), key=lambda i: abs(n[i]))
                u, v = {2: (co.x, co.y), 0: (co.y, co.z), 1: (co.x, co.z)}[ax]
                l[uv].uv = (u / 4.5 * 0.5, v / 3.2 * 0.5)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nom + ("_bande" if k else ""), me)
        ap.objects.link(o)
        o.data.materials.append(mat or G["materiau_uni"]("Apercu_type_" + type_, COUL_TYPE[type_]))

for m in G["MARQUEURS"]:
    if m["nom"].startswith("Socle_Caisse_"):
        t = m["attrs"]["Caisse"]
        rx, ry = m["regard"]
        rot = math.degrees(math.atan2(ry, rx)) - 90          # face avant (+F) vers le regard
        H = 3.6 if t == "Noel" else 3.2
        caisse_apercu(m["nom"] + "_apercu", (m["pos"][0], m["pos"][1], m["pos"][2] + H / 2), rot, t, H=H)
    elif m["nom"].startswith("Deco_Caisse_"):
        caisse_apercu(m["nom"] + "_apercu", m["pos"], m["rotY"], m["attrs"]["Type"])
px, py, pz = G["PRESENTOIR"][0]
bm = bmesh.new()
me = bpy.data.meshes.new("arme_apercu")
G["bm_prisme"](bm, [[(u - 2.7, v - 1.2) for (u, v) in G["revolver_2d"](0.9)]], -0.25, 0.25,
               rep=((px, py, pz), (0, -1, 0), (0, 0, 1), (1, 0, 0)))
bm.to_mesh(me)
bm.free()
o = bpy.data.objects.new("arme_apercu", me)
ap.objects.link(o)
o.data.materials.append(G["materiau_uni"]("Apercu_arme", (255, 140, 40)))

# --- plan : vue de dessus orthographique, zones nommées, apparitions (vert), points d'interaction (jaune) ---
if tout or "plan" in args:
    D = G["D"]
    Z = 90
    me = bpy.data.meshes.new("Lobby_Contours")
    bm = bmesh.new()
    def trait(x0, y0, x1, y1, e=0.3):
        if abs(x1 - x0) > abs(y1 - y0):
            a, b = sorted((x0, x1))
            G["bm_boite"](bm, a - e, b + e, y0 - e, y0 + e, Z, Z + 0.1)
        else:
            a, b = sorted((y0, y1))
            G["bm_boite"](bm, x0 - e, x0 + e, a - e, b + e, Z, Z + 0.1)
    for fam, zone, t, d in G["solides_collision"]():
        if fam == "sol":
            continue
        if t == "cyl":
            cx, cy, r = d[:3]
            pts = G["cercle"](cx, cy, r, 24)
            for i in range(24):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % 24]
                G["bm_boite"](bm, min(xa, xb) - 0.25, max(xa, xb) + 0.25, min(ya, yb) - 0.25, max(ya, yb) + 0.25, Z, Z + 0.1)
            continue
        b = d if t == "box" else d[0]
        x0, x1, y0, y1 = b[:4]
        x0, x1 = max(x0, -D - 4), min(x1, D + 4)
        y0, y1 = max(y0, -D - 4), min(y1, D + 4)
        for (a, c, d_, e_) in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
            trait(a, c, d_, e_)
    bm.to_mesh(me)
    bm.free()
    oc = bpy.data.objects.new("Lobby_Contours", me)
    ap.objects.link(oc)
    oc.data.materials.append(emission("Lobby_Trait", (10, 14, 40)))
    def disques(nom, pts, r, rgb, anneau=False):
        me = bpy.data.meshes.new(nom)
        bm = bmesh.new()
        for (x, y) in pts:
            bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=r, matrix=mathutils.Matrix.Translation((x, y, Z + 1)))
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nom, me)
        ap.objects.link(ob)
        ob.data.materials.append(emission(nom + "_m", rgb))
        return ob
    over = [oc]
    over.append(disques("Lobby_Spawns", [s[:2] for s in G["SPAWNS"]], 1.3, (20, 200, 40)))
    over.append(disques("Lobby_Zones", [p[:2] for p, r in G["ZONES"].values()], 1.8, (255, 215, 0)))
    over.append(disques("Lobby_Socles", [m["pos"][:2] for m in G["MARQUEURS"] if m["nom"].startswith("Socle_")], 1.0, (255, 60, 60)))
    NOMS = {"Jouer": "PLAY", "Classe": "RANKED", "Passe": "BATTLE PASS", "Boutique": "SHOP", "Inventaire": "INVENTORY",
            "Caisses": "CRATES", "Classements": "LEADERBOARDS", "Recompenses": "DAILY\nREWARDS", "Reglages": "SETTINGS"}
    DEC = {"Jouer": (0, -7), "Classe": (0, -7), "Passe": (0, -6), "Boutique": (-8, -8), "Inventaire": (9, -8),
           "Caisses": (-8, 6), "Classements": (0, 6), "Recompenses": (0, -9), "Reglages": (0, -7)}
    for z, (pos, reg) in G["ZONES"].items():
        dx, dy = DEC[z]
        ob = texte("plan_" + z, NOMS[z], mathutils.Vector((pos[0] + dx, pos[1] + dy, Z + 2)), (1, 0, 0), (0, 1, 0),
                   (0, 0, 1), 22, 4.5 if "\n" not in NOMS[z] else 8, (10, 14, 40))
        over.append(ob)
    over.append(texte("plan_spawn", "SPAWN", mathutils.Vector((0, -22.5, Z + 2)), (1, 0, 0), (0, 1, 0), (0, 0, 1), 14, 3.6, (20, 140, 30)))
    over.append(texte("plan_tribune", "STANDS", mathutils.Vector((-66, -50, Z + 2)), (1, 0, 0), (0, 1, 0), (0, 0, 1), 14, 3.4, (10, 14, 40)))
    for o in over:
        o.visible_shadow = False
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2 * D + 16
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
    vise((0, -150, 190), (0, -6, 0))          # haute, depuis le sud : la cour des caisses reste visible
    rendu("aerien.png")
    vise((150, -120, 105), (0, 0, 2))
    rendu("aerien_2.png")

# --- vues à hauteur d'yeux (caméra à 5 studs du sol, FOV vertical 70°) ---
VUES = [
    ("oeil_apparition", (0, -10.5), (0, 40), "apparition (chambre sud du barillet), regard vers le nord : PLAY en face, RANKED à droite, BATTLE PASS à gauche"),
    ("oeil_est", (-6, 3), (60, -14), "depuis la place vers l'est : la boutique, la borne, la cour des caisses"),
    ("oeil_ouest", (6, 3), (-60, 6), "depuis la place vers l'ouest : l'armurerie, son présentoir, le kiosque à cadeaux"),
    ("oeil_sud", (3, 12), (-6, -70), "depuis la place vers le sud : les classements, la tribune, la cour des caisses"),
    ("oeil_caisses", (37, -28), (60, -56), "dans la cour des caisses : les 5 socles, Noël au milieu, le dépôt"),
]
if tout or "oeil" in args:
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(70)
    for nom, (x, y), (cx, cy), _ in VUES:
        vise((x, y, 5.0), (cx, cy, 5.0))
        rendu(nom + ".png")
    # en bonus : la caméra de jeu (3e personne, derrière le perso qui apparaît)
    vise((0, -24, 10), (0, 30, 5))
    rendu("troisieme_personne.png")

if tout or "verifs" in args:
    spec = importlib.util.spec_from_file_location("lobby_verifs", os.path.join(ICI, "lobby_verifs.py"))
    V = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(V)
    txt = V.verifier(G, G["TRIANGLES"])
    txt += "\nVUES À HAUTEUR D'YEUX (rendus/*.png, caméra à 5 studs du sol, FOV 70°) :\n" + "".join(
        "   %s : %s\n" % (v[0], v[3]) for v in VUES)
    open(os.path.join(ICI, "verifs.txt"), "w", encoding="utf-8").write(txt)
