# LOBBY v2 — construction, export (FBX + JSON), contrôle des faces superposées, rendus de contrôle et verifs.txt.
# EN ARRIÈRE-PLAN SEULEMENT (jamais dans le Blender du user) :
#   blender -b --factory-startup -P lobby_v2_rendus.py -- [export] [plan] [aerien] [oeil] [comparaison] [verifs] [vite]
# (sans argument : tout). Cycles (GPU OptiX si dispo) + débruitage, vue Standard, plein jour proche du jeu.
# Tout ce qui est PROVISOIRE (textes des panneaux, images sur les écrans, caisses posées, revolvers exposés, repères du
# plan) est dans la collection « Apercu », créée APRÈS l'export : jamais dans le FBX.
import bpy, bmesh, math, os, sys, json, importlib.util
import mathutils
sys.dont_write_bytecode = True
import numpy as np

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v2"
P = os.path.join(ICI, "lobby_v2.py")
G = {"__name__": "rendus"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
vite = "vite" in args
tout = not [a for a in args if a != "vite"]
REND = os.path.join(ICI, "rendus")
os.makedirs(REND, exist_ok=True)
ARENE = r"C:\Users\User\Documents\SixShots_fichiers_prives\references_arene\lobby_arene_28.3s.png"
IMG_NOEL = r"C:\Users\User\Documents\SixShots\blender\hollyquill\sheriff\rendus\vitrine_hero.png"
IMG_PASSE = r"C:\Users\User\Documents\SixShots\blender\wyrmfire\sheriff\rendus\vitrine_hero.png"
FBX_WYRM = r"C:\Users\User\Documents\SixShots\blender\wyrmfire\sheriff\Sheriff_Wyrmfire.fbx"
TEX_WYRM = r"C:\Users\User\Documents\SixShots\blender\wyrmfire\sheriff\Wyrmfire_Couleur.png"
FBX_HOLLY = r"C:\Users\User\Documents\SixShots\blender\hollyquill\sheriff\Sheriff_Hollyquill.fbx"
TEX_HOLLY = r"C:\Users\User\Documents\SixShots\blender\hollyquill\sheriff\Hollyquill_Couleur.png"

sc = G["preparer_arriere_plan"]()
G["construire"](G["SCENE"], controle=True)
print("TOTAL", sum(G["TRIANGLES"].values()), "triangles,", len(G["TRIANGLES"]), "MeshParts")

# ---------------------------------------------------------------------------------------------------------
# contrôle : faces superposées (deux faces dans le même plan, même sens, qui se recouvrent), entre pièces différentes
# ---------------------------------------------------------------------------------------------------------
def tri_panneaux():
    out = {}
    for nom, pa in G["PANNEAUX"].items():
        bm = bmesh.new()
        G["bm_boite_orientee"](bm, pa["centre"], pa["droite"], pa["haut_v"], pa["normale"], pa["larg"], pa["haut"], pa["ep"])
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        out[nom] = [tuple(tuple(v.co) for v in f.verts) for f in bm.faces]
        bm.free()
    return out

def clip(poly, a, b):
    """Sutherland-Hodgman : garde la partie de poly à gauche de a->b"""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        cp = (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        cq = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])
        if cp >= 0:
            out.append(p)
        if (cp >= 0) != (cq >= 0):
            t = cp / (cp - cq)
            out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out

def aire(poly):
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1]
                     for i in range(len(poly)))

def superposees():
    pieces = {}
    for i, tris in G["MESHES_PIECES"].items():
        p = G["PIECES"][i]
        pieces["%s/%s#%d" % (p["fam"], p["zone"], i)] = tris
    pieces.update(tri_panneaux())
    seaux = {}
    for nom, tris in pieces.items():
        for t in tris:
            a, b, c = (np.array(v) for v in t)
            n = np.cross(b - a, c - a)
            L = np.linalg.norm(n)
            if L < 1e-6:
                continue
            n = n / L
            if max(a[2], b[2], c[2]) < -0.01:
                continue                 # sous le dessus du sol (dans la dalle) : jamais vu
            cle = (round(n[0], 2), round(n[1], 2), round(n[2], 2), round(float(n @ a), 1))
            seaux.setdefault(cle, []).append((nom, n, (a, b, c)))
    soucis = {}
    for cle, lst in seaux.items():
        noms = {e[0] for e in lst}
        if len(noms) < 2:
            continue
        # face tournée vers le bas posée sur un dessus (même plan, sens opposé) ou sur le sol : cachée
        if cle[2] < -0.99:
            z = -cle[3]
            if z < 0.05 or (-0.0, -0.0, 1.0, round(z, 1)) in seaux or (0.0, 0.0, 1.0, round(z, 1)) in seaux:
                continue
        n = lst[0][1]
        u = np.cross(n, [0, 0, 1] if abs(n[2]) < 0.9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        proj = []
        for nom, nn, (a, b, c) in lst:
            pts = [(float(p @ u), float(p @ v)) for p in (a, b, c)]
            if aire(pts) < 0:
                pts = pts[::-1]
            xs = [q[0] for q in pts]
            ys = [q[1] for q in pts]
            proj.append((nom, pts, (min(xs), max(xs), min(ys), max(ys)), float(n @ a)))
        for i in range(len(proj)):
            ni, pi, bi, di = proj[i]
            for j in range(i + 1, len(proj)):
                nj, pj, bj, dj = proj[j]
                if ni == nj or abs(di - dj) > 0.004:
                    continue
                if bi[1] <= bj[0] or bj[1] <= bi[0] or bi[3] <= bj[2] or bj[3] <= bi[2]:
                    continue
                poly = pi
                for k in range(3):
                    poly = clip(poly, pj[k], pj[(k + 1) % 3])
                    if len(poly) < 3:
                        break
                if len(poly) >= 3 and aire(poly) > 0.01:
                    k = tuple(sorted((ni, nj)))
                    e = soucis.setdefault(k, [0.0, None, None])
                    e[0] += aire(poly)
                    if e[1] is None:
                        cu = sum(q[0] for q in poly) / len(poly)
                        cv = sum(q[1] for q in poly) / len(poly)
                        c = n * cle[3] + u * cu + v * cv
                        e[1] = [round(float(x), 1) for x in c]
                        e[2] = [round(float(x), 2) for x in n]
    return ["%s et %s : %.2f studs² vers %s (normale %s)" % (k[0], k[1], v[0], v[1], v[2])
            for k, v in sorted(soucis.items())]

zf = superposees()
print("faces superposées :", len(zf))
for e in zf[:30]:
    print("   ", e)
json.dump({"triangles": G["TRIANGLES"], "superposees": zf}, open(os.path.join(REND, "_controle.json"), "w",
          encoding="utf-8"), ensure_ascii=False, indent=0)
if tout or "export" in args:
    G["exporter"](ICI)

# ---------------------------------------------------------------------------------------------------------
# réglages de rendu
# ---------------------------------------------------------------------------------------------------------
try:
    sc.render.engine = "CYCLES"
except TypeError as e:
    print("moteur :", e)
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    for typ in ("OPTIX", "CUDA"):
        try:
            pr.compute_device_type = typ
            pr.get_devices()
            if any(d.type == typ for d in pr.devices):
                for d in pr.devices:
                    d.use = d.type == typ
                sc.cycles.device = "GPU"
                print("Cycles sur", typ)
                break
        except TypeError:
            pass
except Exception as e:
    print("GPU :", e)
sc.cycles.samples = 32 if vite else 96
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = (960, 540) if vite else (1600, 900)
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0
w = bpy.data.worlds.new("Apercu_Ciel")
sc.world = w
w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.50, 0.68, 1.0, 1)     # ciel clair bleu-lavande (comme les maps et le lobby v1)
bg.inputs[1].default_value = 1.0
ap = bpy.data.collections.new("Apercu")
sc.collection.children.link(ap)
sun = bpy.data.objects.new("Apercu_Soleil", bpy.data.lights.new("Apercu_Soleil", "SUN"))
ap.objects.link(sun)
sun.data.energy = 3.6
sun.data.angle = math.radians(1.5)
sun.rotation_euler = (math.radians(34), 0, math.radians(-35))     # soleil haut (heure 13,6), du sud-ouest
cam = bpy.data.objects.new("Apercu_Camera", bpy.data.cameras.new("Apercu_Camera"))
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

def mat_image(nom, chemin, force=1.0):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(chemin)
    t.extension = "CLIP"
    nt.links.new(t.outputs["Color"], e.inputs["Color"])
    e.inputs["Strength"].default_value = force
    nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m

def plaque(nom, C, R, U, N, larg, haut, mat, decal=0.03):
    """rectangle plat (UV 0..1) devant un panneau"""
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    C = mathutils.Vector(C) + mathutils.Vector(N) * decal
    R, U = mathutils.Vector(R), mathutils.Vector(U)
    vs = [bm.verts.new(C + R * (sx * larg / 2) + U * (sy * haut / 2)) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    for l, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = (a, b)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(nom, me)
    ap.objects.link(ob)
    me.materials.append(mat)
    ob.visible_shadow = False
    return ob

def texte(nom, corps, C, R, U, N, larg, haut, rgb, rempl=0.86, rempl_h=0.62, force=1.0):
    """texte provisoire posé à plat devant un panneau : C centre, R droite, U haut, N normale (vers le joueur)"""
    cu = bpy.data.curves.new(nom, "FONT")
    cu.body = corps
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    cu.size = 1.0
    cu.space_line = 1.05
    cu.extrude = 0.0
    ob = bpy.data.objects.new(nom, cu)
    ap.objects.link(ob)
    ob.data.materials.append(emission("Apercu_texte_%d_%d_%d" % tuple(rgb), rgb, force))
    bpy.context.view_layer.update()
    wd, ht = max(ob.dimensions.x, 1e-3), max(ob.dimensions.y, 1e-3)
    s = min(larg * rempl / wd, haut * rempl_h / ht)
    M = mathutils.Matrix((R, U, N)).transposed().to_4x4()
    ob.matrix_world = mathutils.Matrix.Translation(C) @ M @ mathutils.Matrix.Scale(s, 4)
    ob.visible_shadow = False
    return ob

# --- textes provisoires, comme le jeu les dessine (LobbyMonde.lua / Monde.lua) : fond sombre (18, 22, 34), texte
# blanc, sous-titre dans la couleur d'accent de la zone ; tableaux : titre en couleur + 10 lignes ---
SOUS = {"Jouer": ("Normal match", (255, 132, 0)), "Classe": ("OPENS IN 10 DAYS", (150, 80, 255)),
        "Caisses": ("Open crates, win skins", (255, 202, 24)), "Inventaire": ("Pick your Sheriff and knife", (56, 204, 255)),
        "Passe": ("Play to unlock rewards", (255, 196, 60)), "Boutique": ("Coins, Premium Pass, offers", (40, 225, 105)),
        "Recompenses": ("A gift every day", (255, 56, 72)), "Classements": ("The best players", (70, 140, 255)),
        "Reglages": ("Controls, sensitivity, sound", (164, 176, 202)), "Titre": (None, (255, 202, 24))}
TITRES_T = {"Classe": ("RANKED", (150, 80, 255)), "Kills": ("KILLS", (255, 56, 72)), "Serie": ("BEST STREAK", (255, 132, 0)),
            "Victoires": ("WINS", (255, 202, 24)), "SuiteVictoires": ("WIN STREAK", (40, 225, 105))}
FOND = emission("Apercu_fond_panneau", (18, 22, 34), 1.0)
for nom, pa in G["PANNEAUX"].items():
    ob = sc.objects.get(nom)
    if ob is not None:                       # le panneau (pièce du FBX) prend le fond sombre du SurfaceGui
        ob.data.materials.clear()
        ob.data.materials.append(FOND)
for nom, pa in G["PANNEAUX"].items():
    if not pa["texte"]:
        continue
    N = mathutils.Vector(pa["normale"])
    R = mathutils.Vector(pa["droite"])
    U = mathutils.Vector(pa["haut_v"])
    C = mathutils.Vector(pa["centre"]) + N * (pa["ep"] / 2 + 0.06)
    L, H = pa["larg"], pa["haut"]
    if nom.startswith("Tableau_") and nom != "Tableau_Passe":
        t, coul = TITRES_T[nom[len("Tableau_"):]]
        texte(nom + "_t", t, C + U * H * 0.41, R, U, N, L, H * 0.10, coul)
        lignes = "\n".join("%d.  PLAYER%02d   %d" % (i, i, 1000 - 87 * i) for i in range(1, 11))
        texte(nom + "_l", lignes, C - U * H * 0.07, R, U, N, L * 0.9, H * 0.8, (235, 240, 255), rempl=0.9, rempl_h=0.95)
    elif nom == "Tableau_Passe":
        texte(nom + "_t", "BATTLE PASS  -  TIER 12", C + U * H * 0.36, R, U, N, L, H * 0.16, (255, 255, 255))
        for i in range(6):
            cc = C + R * (-L * 0.39 + i * L * 0.156) - U * H * 0.08
            plaque("palier%d" % i, cc, R, U, N, 2.4, 4.2,
                   emission("Apercu_palier%d" % (i < 3), (80, 195, 110) if i < 3 else (120, 140, 200)), decal=-0.03)
    elif nom.startswith("Ecran_"):
        titre, sous = pa["texte"].split("\n")
        img = {"Ecran_Noel": IMG_NOEL, "Ecran_Passe": IMG_PASSE}.get(nom)
        if img and os.path.exists(img):
            plaque(nom + "_img", C - U * H * 0.09, R, U, N, H * 0.74 * 16 / 9, H * 0.74,
                   mat_image("Apercu_img_" + nom, img, 1.0), decal=-0.04)
            texte(nom + "_s", sous, C - U * H * 0.36, R, U, N, L, H * 0.12, (255, 202, 24))
        else:
            plaque(nom + "_fond", C, R, U, N, L * 0.96, H * 0.92, emission("Apercu_fond_" + nom, (70, 36, 140), 1.0),
                   decal=-0.04)
            texte(nom + "_s", sous, C - U * H * 0.1, R, U, N, L, H * 0.34, (255, 202, 24))
        texte(nom + "_t", titre, C + U * H * 0.39, R, U, N, L, H * 0.13, (255, 255, 255))
    else:
        z = nom[len("Enseigne_"):]
        sous, coul = SOUS.get(z, (None, (255, 255, 255)))
        if sous:
            texte(nom + "_t", pa["texte"], C + U * H * 0.14, R, U, N, L, H * 0.62, (255, 255, 255), rempl_h=0.8)
            texte(nom + "_s", sous.upper(), C - U * H * 0.30, R, U, N, L, H * 0.26, coul, rempl=0.8, rempl_h=0.8)
        else:
            texte(nom + "_t", pa["texte"], C, R, U, N, L, H, coul)

# --- caisses provisoires (socles, piles de décor) ---
COUL_TYPE = {"Starter": (80, 195, 110), "Outlaw": (70, 140, 255), "Bounty": (165, 90, 245), "Vault": (255, 165, 40),
             "Noel": (230, 40, 60)}
mat_bois = G["materiau"]("caisse", "Apercu_")

def caisse_apercu(nom, centre, rot_deg, type_, L=4.5, H=3.3, Pp=3.6):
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
        rot = math.degrees(math.atan2(ry, rx)) - 90
        if t == "Noel":
            caisse_apercu(m["nom"] + "_apercu", (m["pos"][0], m["pos"][1], m["pos"][2] + 2.4), rot, t, L=5.0, H=4.8, Pp=4.0)
        else:
            caisse_apercu(m["nom"] + "_apercu", (m["pos"][0], m["pos"][1], m["pos"][2] + 1.65), rot, t)
    elif m["nom"].startswith("Deco_Caisse_"):
        e = m["attrs"].get("Echelle", 1.0)
        caisse_apercu(m["nom"] + "_apercu", m["pos"], m["rotY"], m["attrs"]["Type"], 4.5 * e, 3.3 * e, 3.6 * e)

# --- revolvers exposés (provisoires) : WYRMFIRE sur son socle, Hollyquill au présentoir de l'armurerie ---
def revolver_expose(fbx, tex, pos, regard, longueur, nom):
    if not os.path.exists(fbx):
        return
    avant = set(bpy.data.objects)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        bpy.ops.import_scene.fbx(filepath=fbx)
    objs = [o for o in bpy.data.objects if o not in avant]
    for o in objs:              # marqueurs et épines (mode hérissé) : pas montrés
        if o.name.startswith(("Marqueur", "Epines")):
            o.hide_render = True
    meshes = [o for o in objs if o.type == "MESH" and not o.hide_render]
    for o in objs:
        for c in o.users_collection:
            c.objects.unlink(o)
        ap.objects.link(o)
    if not meshes:
        return
    mat = bpy.data.materials.new("Apercu_" + nom)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if os.path.exists(tex):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(tex)
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.45
    bsdf.inputs["Metallic"].default_value = 0.3
    for o in meshes:
        o.data.materials.clear()
        o.data.materials.append(mat)
    sc.view_layers[0].update()
    pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
    lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)])
    hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
    dims = hi - lo
    centre = (lo + hi) / 2
    ax = max(range(3), key=lambda i: dims[i])        # axe du canon (le plus long)
    s = longueur / dims[ax]
    racine = bpy.data.objects.new("Apercu_" + nom + "_pivot", None)
    ap.objects.link(racine)
    for o in objs:
        if o.parent is None:
            o.parent = racine
            o.matrix_parent_inverse = mathutils.Matrix.Translation(-centre)
    # le canon le long de la « droite » du regard (profil face à la place)
    rx, ry = regard[0], regard[1]
    ang = math.atan2(ry, rx)
    rot_ax = {0: mathutils.Matrix.Identity(4), 1: mathutils.Matrix.Rotation(-math.pi / 2, 4, "Z"),
              2: mathutils.Matrix.Rotation(math.pi / 2, 4, "Y")}[ax]
    racine.matrix_world = (mathutils.Matrix.Translation(pos) @ mathutils.Matrix.Rotation(ang - math.pi / 2, 4, "Z")
                           @ mathutils.Matrix.Scale(s, 4) @ rot_ax)
    sc.view_layers[0].update()
    pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
    print("exposé", nom, "objets", len(meshes), "boîte", [round(min(p[i] for p in pts), 2) for i in range(3)],
          [round(max(p[i] for p in pts), 2) for i in range(3)], "visé", [round(v, 2) for v in pos])

ws = next(m for m in G["MARQUEURS"] if m["nom"] == "Socle_Wyrmfire")
revolver_expose(FBX_WYRM, TEX_WYRM, ws["pos"], ws["regard"], 4.6, "Wyrmfire")
revolver_expose(FBX_HOLLY, TEX_HOLLY, G["PRESENTOIR"][0], G["PRESENTOIR"][1], 3.2, "Hollyquill")

# ---------------------------------------------------------------------------------------------------------
# plan : vue de dessus orthographique, zones nommées, apparitions (vert), points d'interaction (jaune), socles (rouge),
# cercle de 40 studs autour de l'apparition
# ---------------------------------------------------------------------------------------------------------
NOMS = {"Jouer": "PLAY", "Classe": "RANKED", "Passe": "BATTLE PASS", "Boutique": "SHOP", "Inventaire": "INVENTORY",
        "Caisses": "CRATES", "Classements": "LEADERBOARDS", "Recompenses": "DAILY\nREWARDS", "Reglages": "SETTINGS"}
if tout or "plan" in args:
    Z = 90
    me = bpy.data.meshes.new("Apercu_Contours")
    bm = bmesh.new()
    def segment(a, b, e=0.25):
        ax, ay = a
        bx, by = b
        L = math.hypot(bx - ax, by - ay)
        if L < 1e-6:
            return
        ux, uy = (bx - ax) / L, (by - ay) / L
        nx, ny = -uy * e, ux * e
        vs = [bm.verts.new((x, y, Z)) for (x, y) in ((ax - ux * e + nx, ay - uy * e + ny), (bx + ux * e + nx, by + uy * e + ny),
                                                     (bx + ux * e - nx, by + uy * e - ny), (ax - ux * e - nx, ay - uy * e - ny))]
        bm.faces.new(vs)
    V = {}
    spec = importlib.util.spec_from_file_location("lobby_v2_verifs", os.path.join(ICI, "lobby_v2_verifs.py"))
    VM = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(VM)
    for f in VM.formes(G):
        if f["fam"] == "sol":
            continue
        P_ = f["poly"]
        for i in range(len(P_)):
            segment(P_[i], P_[(i + 1) % len(P_)])
    for i in range(180):         # cercle de 40 studs
        a0, a1 = math.tau * i / 180, math.tau * (i + 0.6) / 180
        segment((40 * math.cos(a0), 40 * math.sin(a0)), (40 * math.cos(a1), 40 * math.sin(a1)), 0.18)
    bm.to_mesh(me)
    bm.free()
    oc = bpy.data.objects.new("Apercu_Contours", me)
    ap.objects.link(oc)
    oc.data.materials.append(emission("Apercu_Trait", (10, 14, 40)))
    def disques(nom, pts, r, rgb):
        me = bpy.data.meshes.new(nom)
        bm = bmesh.new()
        for (x, y) in pts:
            bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=r,
                                    matrix=mathutils.Matrix.Translation((x, y, Z + 1)))
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(nom, me)
        ap.objects.link(ob)
        ob.data.materials.append(emission(nom + "_m", rgb))
        return ob
    over = [oc]
    over.append(disques("Apercu_Spawns", [s[:2] for s in G["SPAWNS"]], 1.0, (20, 200, 40)))
    over.append(disques("Apercu_Zones", [p[:2] for p, r in G["ZONES"].values()], 1.5, (255, 215, 0)))
    over.append(disques("Apercu_Socles", [m["pos"][:2] for m in G["MARQUEURS"] if m["nom"].startswith("Socle_")], 0.9,
                        (255, 60, 60)))
    for z, (pos, reg) in G["ZONES"].items():
        d = math.hypot(pos[0], pos[1])
        k = (d - 9.0) / d
        ob = texte("plan_" + z, NOMS[z], mathutils.Vector((pos[0] * k, pos[1] * k, Z + 2)), (1, 0, 0), (0, 1, 0),
                   (0, 0, 1), 18, 3.6 if "\n" not in NOMS[z] else 6.4, (10, 14, 40))
        over.append(ob)
    over.append(texte("plan_spawn", "SPAWN (12)", mathutils.Vector((0, -19.5, Z + 2)), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                      12, 2.6, (20, 140, 30)))
    over.append(texte("plan_40", "40 studs", mathutils.Vector((29.5, -29.5, Z + 2)), (0.707, 0.707, 0),
                      (-0.707, 0.707, 0), (0, 0, 1), 10, 2.2, (10, 14, 40)))
    for o in over:
        o.visible_shadow = False
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2 * 58 + 8
    vise((0, 0, 300), (0, 0, 0))
    cam.rotation_euler = (0, 0, 0)
    rx, ry = sc.render.resolution_x, sc.render.resolution_y
    sc.render.resolution_x = sc.render.resolution_y = 1000 if vite else 1400
    rendu("plan.png")
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    for o in over:
        bpy.data.objects.remove(o, do_unlink=True)
    cam.data.type = "PERSP"

# --- vues aériennes ---
if tout or "aerien" in args:
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(42)
    vise((0, -98, 122), (0, -2, 2))
    rendu("aerien.png")
    vise((112, -96, 86), (0, 2, 4))
    rendu("aerien_2.png")

# --- vues à hauteur d'yeux (caméra à 5 studs au-dessus des pieds, FOV vertical 70°) ---
SP = (0.0, -7.6, G["Z_PLACE"])        # apparition de la chambre sud du barillet
VUES = [
    ("oeil_apparition", (SP[0], SP[1], SP[2] + 5.0), (0, 60, SP[2] + 5.0),
     "apparition (chambre sud du barillet), regard des apparitions (nord) : PLAY et le titre en face, RANKED à droite, "
     "CRATES à gauche, écrans en hauteur"),
    ("oeil_est", (-4, 2, 6.0), (60, -6, 6.0), "depuis la place vers l'est : BATTLE PASS (Wyrmfire), SHOP, SETTINGS"),
    ("oeil_ouest", (4, -2, 6.0), (-60, 8, 6.0), "depuis la place vers l'ouest : CRATES (Noël), INVENTORY, DAILY REWARDS"),
    ("oeil_sud", (0, 6, 6.0), (0, -60, 6.0), "depuis la place vers le sud : les 5 LEADERBOARDS, REWARDS, SETTINGS"),
]
if tout or "oeil" in args:
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(70)
    for nom, pos, cible, _ in VUES:
        vise(pos, cible)
        rendu(nom + ".png")
    vise((0, -20, 11), (0, 30, 6))       # caméra de jeu (3e personne, derrière le perso qui apparaît)
    rendu("troisieme_personne.png")

# --- comparaison côte à côte avec le lobby d'Arène ---
if (tout or "comparaison" in args) and os.path.exists(ARENE) and os.path.exists(os.path.join(REND, "oeil_apparition.png")):
    a = bpy.data.images.load(os.path.join(REND, "oeil_apparition.png"))
    b = bpy.data.images.load(ARENE)
    H = 720
    for im in (a, b):
        im.scale(int(round(im.size[0] * H / im.size[1])), H)
    pa = np.array(a.pixels[:], dtype=np.float32).reshape(H, a.size[0], 4)
    pb = np.array(b.pixels[:], dtype=np.float32).reshape(H, b.size[0], 4)
    gap = np.ones((H, 12, 4), np.float32)
    comp = np.concatenate([pa, gap, pb], axis=1)
    out = bpy.data.images.new("comparaison", comp.shape[1], H, alpha=False)
    out.pixels = comp.ravel()
    out.filepath_raw = os.path.join(REND, "comparaison_arene.png")
    out.file_format = "PNG"
    out.save()
    print("rendu comparaison_arene.png")

if tout or "verifs" in args:
    spec = importlib.util.spec_from_file_location("lobby_v2_verifs", os.path.join(ICI, "lobby_v2_verifs.py"))
    VM = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(VM)
    ctl = {"triangles": G["TRIANGLES"], "superposees": zf}
    txt = VM.verifier(G, ctl)
    txt += "\nVUES À HAUTEUR D'YEUX (rendus/*.png, caméra à 5 studs au-dessus des pieds, FOV vertical 70°) :\n" + "".join(
        "   %s : %s\n" % (v[0], v[3]) for v in VUES)
    open(os.path.join(ICI, "verifs.txt"), "w", encoding="utf-8").write(txt)
