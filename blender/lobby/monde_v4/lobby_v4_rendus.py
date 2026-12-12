# LOBBY v4 — construction, export (FBX + JSON), contrôle des faces superposées, rendus de contrôle et verifs.txt.
# EN ARRIÈRE-PLAN SEULEMENT (jamais dans le Blender du user) :
#   blender -b --factory-startup -P lobby_v4_rendus.py -- [export] [plan] [aerien] [oeil] [plafond] [portail]
#                                  [inventaire] [ronds] [caisses] [details] [bas] [comparaison] [verifs] [vite]
# (sans argument : tout). Cycles (GPU OptiX si dispo) + débruitage, vue Standard, lumière des maps (soleil net, ciel
# clair) ; « bas » = soleil bas (le toit assombrit-il trop ?).
# Tout ce qui est PROVISOIRE (textes des panneaux, images des écrans, vortex, vraies caisses posées, armes exposées,
# lampes du toit, repères du plan) est dans la collection « Apercu », créée APRÈS l'export : jamais dans le FBX.
import bpy, bmesh, math, os, sys, json, importlib.util
import mathutils
sys.dont_write_bytecode = True
import numpy as np

ICI = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v4"
V3 = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v3\rendus\oeil_apparition.png"
V3_PORTAIL = r"C:\Users\User\Documents\SixShots\blender\lobby\monde_v3\rendus\portail.png"
P = os.path.join(ICI, "lobby_v4.py")
G = {"__name__": "rendus"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), G)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
vite = "vite" in args
tout = not [a for a in args if a != "vite"]
REND = os.path.join(ICI, "rendus")
os.makedirs(REND, exist_ok=True)
TMP = os.path.join(os.environ.get("TEMP", ICI), "lobby_v4_apercu")
os.makedirs(TMP, exist_ok=True)
B = r"C:\Users\User\Documents\SixShots\blender"
IMG_NOEL = B + r"\hollyquill\sheriff\rendus\vitrine_hero.png"
IMG_PASSE = B + r"\wyrmfire\sheriff\rendus\vitrine_hero.png"
ARMES = {
    "Wyrmfire": (B + r"\wyrmfire\sheriff\Sheriff_Wyrmfire.fbx", B + r"\wyrmfire\sheriff\Wyrmfire_Couleur.png"),
    "Hollyquill": (B + r"\hollyquill\sheriff\Sheriff_Hollyquill.fbx", B + r"\hollyquill\sheriff\Hollyquill_Couleur.png"),
    "Couteau": (B + r"\hollyquill\couteau\Knife_Hollyquill.fbx", B + r"\hollyquill\couteau\HollyquillKnife_Couleur.png"),
    "Marshal": (B + r"\skins_basiques\Marshal\Sheriff_Marshal.fbx", B + r"\skins_basiques\Marshal\Marshal_Couleur.png"),
}
CAISSES = B + r"\lobby\caisses_v3"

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
                continue
            cle = (round(n[0], 2), round(n[1], 2), round(n[2], 2), round(float(n @ a), 1))
            seaux.setdefault(cle, []).append((nom, n, (a, b, c)))
    soucis = {}
    for cle, lst in seaux.items():
        noms = {e[0] for e in lst}
        if len(noms) < 2:
            continue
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
for e in zf[:40]:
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
bg.inputs[0].default_value = (0.50, 0.68, 1.0, 1)     # ciel clair bleu-lavande (comme les maps et le lobby v2)
bg.inputs[1].default_value = 1.0
ap = bpy.data.collections.new("Apercu")
sc.collection.children.link(ap)
sun = bpy.data.objects.new("Apercu_Soleil", bpy.data.lights.new("Apercu_Soleil", "SUN"))
ap.objects.link(sun)
SOLEIL_HAUT = (math.radians(30), 0, math.radians(-35))     # soleil haut (heure 13,6), du sud-sud-ouest
SOLEIL_BAS = (math.radians(74), 0, math.radians(-60))      # soleil bas (16° au-dessus de l'horizon), du sud-ouest
sun.data.energy = 3.6
sun.data.angle = math.radians(1.5)
sun.rotation_euler = SOLEIL_HAUT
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

def mat_image(nom, chemin, force=1.0, alpha=False):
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
    if alpha:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(t.outputs["Alpha"], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(e.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], o.inputs["Surface"])
    else:
        nt.links.new(e.outputs[0], o.inputs["Surface"])
    return m

def plaque(nom, C, R, U, N, larg, haut, mat, decal=0.03, ombre=False):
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
    ob.visible_shadow = ombre
    return ob

def texte(nom, corps, C, R, U, N, larg, haut, rgb, rempl=0.86, rempl_h=0.62, force=1.0):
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

# --- textes provisoires, comme le jeu les dessine (LobbyMonde.lua / Monde.lua) ---
SOUS = {"Jouer": ("Normal match", (255, 132, 0)), "Classe": ("OPENS IN 10 DAYS", (150, 80, 255)),
        "Caisses": ("Open crates, win skins", (255, 202, 24)), "Inventaire": ("Pick your Sheriff and knife", (56, 204, 255)),
        "Passe": ("Play to unlock rewards", (255, 196, 60)), "Boutique": ("Coins, Premium Pass, offers", (40, 225, 105)),
        "Classements": ("The best players", (70, 140, 255)), "Titre": (None, (255, 202, 24))}
TITRES_T = {"Classe": ("RANKED", (150, 80, 255)), "Kills": ("KILLS", (255, 56, 72)), "Serie": ("BEST STREAK", (255, 132, 0)),
            "Victoires": ("WINS", (255, 202, 24)), "SuiteVictoires": ("WIN STREAK", (40, 225, 105))}
FOND = emission("Apercu_fond_panneau", (18, 22, 34), 1.0)
ob = sc.objects.get(G["NOM_FOND"])            # v4 : tous les panneaux = un seul MeshPart sombre
if ob is not None:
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
    elif nom == "Portail_Jouer_Ecran":
        texte(nom + "_t", "MATCH LIVE ON SANDBAR - 2:31", C + U * H * 0.18, R, U, N, L, H * 0.45, (255, 255, 255))
        texte(nom + "_s", "JUMP IN!", C - U * H * 0.27, R, U, N, L, H * 0.36, (140, 230, 50))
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

# --- vortex provisoires (le jeu les anime) : spirale dessinée ici, sur la Part plate de chaque portail ---
def image_vortex(nom, c1, c2, c3, intensite=1.0):
    n = 512
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    bras = 0.5 + 0.5 * np.sin(5 * a + 9.0 * np.log(r + 0.03))
    t = np.clip(1.0 - r, 0, 1)
    k = np.clip(bras * 0.75 + t ** 2 * 0.9, 0, 1)
    c1, c2, c3 = (np.array(c, np.float32) / 255 for c in (c1, c2, c3))
    col = np.where(k[..., None] < 0.5, c1 + (c2 - c1) * (k[..., None] / 0.5), c2 + (c3 - c2) * ((k[..., None] - 0.5) / 0.5))
    col = np.clip(col * intensite, 0, 1)
    alpha = (r < 0.995).astype(np.float32)
    img = bpy.data.images.new(nom, n, n, alpha=True)
    px = np.concatenate([col, alpha[..., None]], axis=2)
    img.pixels = px[::-1].ravel()
    chemin = os.path.join(TMP, nom + ".png")
    img.filepath_raw = chemin
    img.file_format = "PNG"
    img.save()
    return chemin

def poser_vortex(nom_marq, chemin, force):
    m = next(m for m in G["MARQUEURS"] if m["nom"] == nom_marq)
    rx, ry = m["regard"][:2]
    N = mathutils.Vector((rx, ry, 0.0))
    R = mathutils.Vector((-ry, rx, 0.0))        # R x haut = N : la face regarde la place
    d = 2 * m["attrs"]["Rayon"] + 0.2
    plaque("Apercu_" + nom_marq, m["pos"], R, (0, 0, 1), N, d, d, mat_image("Apercu_mat_" + nom_marq, chemin, force,
                                                                         alpha=True), decal=0.0)

poser_vortex("Portail_Jouer_Vortex", image_vortex("vortex_jouer", (20, 120, 40), (70, 235, 100), (230, 255, 220)), 1.6)

# v4 : ÉTAT DU PORTAIL PLAY. Fermé = lames posées (comme dans le FBX), voyant rouge ; ouvert = chaque lame tournée de
# OuvertureAngle autour de l'axe Y de son pivot (exactement ce que fera le code), voyant vert, vortex vert (le code
# l'allume) ; une petite lampe dans la chambre (Lumiere_Portail_Jouer)
LAMES = []
for m in G["MARQUEURS"]:
    if m["nom"].startswith("Marqueur_Pivot_Lame_"):
        ob = sc.objects.get(m["attrs"]["Lame"])
        LAMES.append((ob, ob.matrix_world.copy(), mathutils.Vector(m["pos"]), mathutils.Vector(m["haut"]),
                      math.radians(m["attrs"]["OuvertureAngle"])))
VOY = sc.objects.get("Portail_Jouer_Voyant")
MAT_VOY = {k: emission("Apercu_voyant_" + k, c, 3.0) for k, c in G["VOYANT"].items()}
lp = next(m for m in G["MARQUEURS"] if m["nom"] == "Lumiere_Portail_Jouer")
LAMPE_P = bpy.data.objects.new("Apercu_Lampe_Portail", bpy.data.lights.new("Apercu_Lampe_Portail", "POINT"))
ap.objects.link(LAMPE_P)
LAMPE_P.location = lp["pos"]
LAMPE_P.data.shadow_soft_size = 1.5
VORTEX_OB = sc.objects.get("Apercu_Portail_Jouer_Vortex")

def etat_portail(etat, k=1.0):
    """etat = « ferme » ou « ouvert » (k = fraction de l'ouverture, pour les vues à mi-course)"""
    for ob, M0, Pv, axe, ang in LAMES:
        a = ang * (k if etat == "ouvert" else 0.0)
        R = mathutils.Matrix.Rotation(a, 4, axe)
        ob.matrix_world = mathutils.Matrix.Translation(Pv) @ R @ mathutils.Matrix.Translation(-Pv) @ M0
    VOY.data.materials.clear()
    VOY.data.materials.append(MAT_VOY["ouvert" if etat == "ouvert" else "ferme"])
    LAMPE_P.data.color = tuple(c / 255 for c in G["VOYANT"]["ouvert" if etat == "ouvert" else "ferme"])
    LAMPE_P.data.energy = 250
    if VORTEX_OB is not None:
        VORTEX_OB.hide_render = etat != "ouvert"

etat_portail("ferme")
poser_vortex("Portail_Classe_Vortex", image_vortex("vortex_classe", (40, 16, 80), (100, 50, 170), (170, 120, 230)), 0.6)

# --- armes et caisses (vraies pièces des autres dossiers, en lecture seule) ---
def importer(fbx):
    avant = set(bpy.data.objects)
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        bpy.ops.import_scene.fbx(filepath=fbx)
    objs = [o for o in bpy.data.objects if o not in avant]
    for o in objs:
        for c in o.users_collection:
            c.objects.unlink(o)
        ap.objects.link(o)
    return objs

def mat_tex(nom, tex, rough=0.45, metal=0.3):
    mat = bpy.data.materials.new("Apercu_" + nom)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if tex and os.path.exists(tex):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(tex)
        nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return mat

def boite_de(meshes):
    sc.view_layers[0].update()
    pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
    lo = mathutils.Vector([min(p[i] for p in pts) for i in range(3)])
    hi = mathutils.Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi

def exposer(nom, pos, regard, longueur):
    fbx, tex = ARMES[nom]
    if not os.path.exists(fbx):
        print("absent :", fbx)
        return
    objs = importer(fbx)
    for o in objs:
        if o.name.startswith(("Marqueur", "Epines")):
            o.hide_render = True
    meshes = [o for o in objs if o.type == "MESH" and not o.hide_render]
    if not meshes:
        return
    mat = mat_tex(nom, tex)
    for o in meshes:
        o.data.materials.clear()
        o.data.materials.append(mat)
    lo, hi = boite_de(meshes)
    dims = hi - lo
    centre = (lo + hi) / 2
    ax = max(range(3), key=lambda i: dims[i])
    s = longueur / dims[ax]
    racine = bpy.data.objects.new("Apercu_" + nom + "_pivot", None)
    ap.objects.link(racine)
    for o in objs:
        if o.parent is None:
            o.parent = racine
            o.matrix_parent_inverse = mathutils.Matrix.Translation(-centre)
    rx, ry = regard[0], regard[1]
    ang = math.atan2(ry, rx)
    rot_ax = {0: mathutils.Matrix.Identity(4), 1: mathutils.Matrix.Rotation(-math.pi / 2, 4, "Z"),
              2: mathutils.Matrix.Rotation(math.pi / 2, 4, "Y")}[ax]
    # profil face à la place, un peu tourné (trois quarts) pour montrer le volume
    racine.matrix_world = (mathutils.Matrix.Translation(pos) @ mathutils.Matrix.Rotation(ang - math.pi / 2 + 0.35, 4, "Z")
                           @ mathutils.Matrix.Scale(s, 4) @ rot_ax)
    lo, hi = boite_de(meshes)
    print("exposé", nom, [round(v, 2) for v in lo], [round(v, 2) for v in hi], "visé", [round(v, 2) for v in pos])

def marq(nom):
    return next(m for m in G["MARQUEURS"] if m["nom"] == nom)

ws = marq("Socle_Wyrmfire")
exposer("Wyrmfire", ws["pos"], ws["regard"], 5.0)
for k, arme, L in (("Arme", "Hollyquill", 5.0), ("Couteau", "Couteau", 3.6), ("Collection", "Marshal", 4.6)):
    m = marq("Presentoir_" + k)
    exposer(arme, m["pos"], m["regard"], L)

COUL_TYPE = {"Starter": (80, 195, 110), "Outlaw": (70, 140, 255), "Bounty": (165, 90, 245), "Vault": (255, 165, 40),
             "Noel": (230, 40, 60)}
mat_bois = G["materiau"]("caisse", "Apercu_")

def caisse_boite(nom, centre, rot_deg, type_, L=4.5, H=3.3, Pp=3.6):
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

def caisse_vraie(id_, pos, regard, echelle=1.0, rot=None):
    """vraie caisse v3 (dossier caisses_v3, lecture seule) : avant (-Y Blender) tourné vers regard, base sur pos"""
    fbx = os.path.join(CAISSES, id_, "Caisse_%s.fbx" % id_)
    if not os.path.exists(fbx):
        return False
    objs = importer(fbx)
    meshes = [o for o in objs if o.type == "MESH" and not o.name.startswith("Marqueur")]
    for o in objs:
        if o.type == "MESH" and o.name.startswith("Marqueur"):
            o.hide_render = True
    mat = mat_tex("caisse_" + id_, os.path.join(CAISSES, id_, "%s_Couleur.png" % id_), rough=0.5, metal=0.1)
    neon = emission("Apercu_neon_caisse_" + id_, COUL_TYPE[id_], 3.0)
    for o in meshes:
        o.data.materials.clear()
        o.data.materials.append(neon if o.name.startswith("Neon") else mat)
    lo, hi = boite_de(meshes)
    piv = bpy.data.objects.new("Apercu_caisse_%s_pivot" % id_, None)
    ap.objects.link(piv)
    base = mathutils.Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    for o in objs:
        if o.parent is None:
            o.parent = piv
            o.matrix_parent_inverse = mathutils.Matrix.Translation(-base)
    ang = math.atan2(regard[1], regard[0]) + math.pi / 2 if rot is None else math.radians(rot)
    piv.matrix_world = (mathutils.Matrix.Translation(pos) @ mathutils.Matrix.Rotation(ang, 4, "Z")
                        @ mathutils.Matrix.Scale(echelle, 4))
    return True

for m in G["MARQUEURS"]:
    if m["nom"].startswith("Socle_Caisse_"):
        t = m["attrs"]["Caisse"]
        if not caisse_vraie(t, mathutils.Vector(m["pos"]) + mathutils.Vector((0, 0, 0.35)), m["regard"]):
            caisse_boite(m["nom"] + "_apercu", (m["pos"][0], m["pos"][1], m["pos"][2] + 1.65),
                         math.degrees(math.atan2(m["regard"][1], m["regard"][0])) - 90, t)
    elif m["nom"].startswith("Deco_Caisse_"):
        e = m["attrs"].get("Echelle", 1.0)
        x, y, z = m["pos"]
        if not caisse_vraie(m["attrs"]["Type"], (x, y, z - G["CAISSE_H"] * e / 2), None, echelle=e, rot=m["rotY"] + 180):
            caisse_boite(m["nom"] + "_apercu", m["pos"], m["rotY"], m["attrs"]["Type"], 4.5 * e, 3.3 * e, 3.6 * e)

# --- lampes du toit (le jeu y pose des PointLight douces) ---
for k, (x, y, z) in enumerate(G["LAMPES"], 1):
    l = bpy.data.objects.new("Apercu_Lampe_%d" % k, bpy.data.lights.new("Apercu_Lampe_%d" % k, "POINT"))
    ap.objects.link(l)
    l.location = (x, y, z)
    l.data.energy = 6000
    l.data.color = (1.0, 0.95, 0.86)
    l.data.shadow_soft_size = 1.2

def montrer_toit(oui):
    for o in sc.objects:
        if o.type == "MESH" and (o.name.startswith("Toit_") or o.name.endswith("_Tambour")):
            o.hide_render = not oui
    for o in ap.objects:
        if o.name.startswith("Apercu_Lampe_"):
            o.hide_render = not oui

# ---------------------------------------------------------------------------------------------------------
# plan : vue de dessus orthographique (sans toit), zones nommées, apparitions, ronds, socles, cercle de 40 studs
# ---------------------------------------------------------------------------------------------------------
NOMS = {"Jouer": "PLAY", "Classe": "RANKED", "Passe": "BATTLE PASS", "Boutique": "SHOP", "Inventaire": "INVENTORY",
        "Caisses": "CRATES", "Classements": "LEADERBOARDS"}
spec = importlib.util.spec_from_file_location("lobby_v4_verifs", os.path.join(ICI, "lobby_v4_verifs.py"))
VM = importlib.util.module_from_spec(spec)
spec.loader.exec_module(VM)
if tout or "plan" in args:
    montrer_toit(False)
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
    for f in VM.formes(G):
        if f["fam"] == "sol" or f["t"] == "wedge":
            continue
        P_ = f["poly"]
        for i in range(len(P_)):
            segment(P_[i], P_[(i + 1) % len(P_)])
    for i in range(180):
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
    over.append(disques("Apercu_Zones", [p[:2] for p, r in G["ZONES"].values()], 1.2, (255, 215, 0)))
    over.append(disques("Apercu_Socles", [m["pos"][:2] for m in G["MARQUEURS"] if m["nom"].startswith(("Socle_", "Presentoir_"))],
                        0.9, (255, 60, 60)))
    for z, (pos, reg) in G["ZONES"].items():
        d = math.hypot(pos[0], pos[1])
        k = (d - 9.0) / d
        ob = texte("plan_" + z, NOMS[z], mathutils.Vector((pos[0] * k, pos[1] * k, Z + 2)), (1, 0, 0), (0, 1, 0),
                   (0, 0, 1), 18, 3.6, (10, 14, 40))
        over.append(ob)
    for nom_, (pp, txt_) in {"pod": (G["PAN"]["Podium"].p(G["UPo"], 10.0), "PODIUM"),
                             "fon": (G["PAN"]["Fontaine"].p(G["UF"], 11.0), "FOUNTAIN")}.items():
        over.append(texte("plan_" + nom_, txt_, mathutils.Vector((pp[0], pp[1], Z + 2)), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                          14, 3.0, (90, 90, 120)))
    over.append(texte("plan_spawn", "SPAWN (12)", mathutils.Vector((0, -21.5, Z + 2)), (1, 0, 0), (0, 1, 0), (0, 0, 1),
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
    montrer_toit(True)

# --- vues aériennes (avec et sans toit) ---
if tout or "aerien" in args:
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(42)
    vise((0, -104, 128), (0, -2, 6))
    rendu("aerien.png")
    vise((118, -100, 92), (0, 2, 8))
    rendu("aerien_2.png")
    montrer_toit(False)
    vise((0, -104, 128), (0, -2, 6))
    rendu("aerien_sans_toit.png")
    montrer_toit(True)

# --- vues à hauteur d'yeux (caméra à 5 studs au-dessus des pieds, FOV vertical 70°) ---
SP = (0.0, -7.6, G["Z_PLACE"])
PB, PI_ = G["PAN"]["Boutique"], G["PAN"]["Inventaire"]
VUES = [
    ("oeil_apparition", (SP[0], SP[1], SP[2] + 5.0), (0, 60, SP[2] + 5.0), 70,
     "apparition (chambre sud du barillet), regard nord : le portail barillet PLAY et le titre en face, RANKED à droite, "
     "CRATES à gauche, écrans en hauteur, toit ouvrant au-dessus"),
    ("oeil_est", (-4, 2, 6.0), (60, -6, 6.0), 70, "depuis la place vers l'est : BATTLE PASS (Wyrmfire), SHOP, PODIUM"),
    ("oeil_ouest", (4, -2, 6.0), (-60, 8, 6.0), 70, "depuis la place vers l'ouest : CRATES (Noël), INVENTORY, FONTAINE"),
    ("oeil_sud", (0, 6, 6.0), (0, -60, 6.0), 70, "depuis la place vers le sud : les 5 LEADERBOARDS, le PODIUM, la FONTAINE"),
    ("plafond", (-3.0, -16.0, 5.5), (2.0, 10.0, 40.0), 80, "depuis la place, on lève les yeux : l'ouverture, les volets, "
     "les rails, les fermes, les lampes"),
    ("portail_ferme", (0.0, 22.0, 6.0), (0.0, 44.0, 7.2), 62, "le portail PLAY de près, FERMÉ (hors match) : diaphragme "
     "à 6 lames, voyant rouge"),
    ("portail_ouvert", (0.0, 22.0, 6.0), (0.0, 44.0, 7.2), 62, "même cadrage, OUVERT (match en cours) : lames rentrées, "
     "vortex, voyant vert"),
    ("portail_loin_ferme", (SP[0], SP[1], SP[2] + 5.0), (0.0, 44.0, 7.0), 46, "le portail PLAY fermé vu de la place "
     "(apparition) : se lit-il « fermé » de loin ?"),
    ("portail", (7.0, 6.0, 7.0), (14.0, 44.0, 9.5), 62, "PLAY (fermé) et RANKED de près"),
    ("caisses", (-8.0, 2.0, 7.5), (-36.0, 22.0, 3.5), 66, "les 5 socles des caisses (CRATES), Noël au milieu"),
    ("details_1", tuple(G["PAN"]["Caisses_N"].p(-1.0, 21.0, 8.0)), tuple(G["PAN"]["Caisses_N"].p(1.0, 0.0, 9.5)), 60,
     "détail : lambris, cimaise à filet d'or, étoiles de la corniche, guirlande de Noël, socles chargés de balles"),
    ("details_2", tuple(G["PAN"]["Podium"].p(G["UPo"] + 3.0, 24.0, 7.0)), tuple(G["PAN"]["Podium"].p(G["UPo"], 2.0, 6.0)),
     64, "détail : le podium, son tapis rouge, la coupe (qui tourne)"),
    ("details_3", tuple(G["PAN"]["Boutique"].p(G["UB"] - 3.0, 13.0, 6.0)), tuple(G["PAN"]["Boutique"].p(G["UB"] - 4.0, 0.0, 5.0)),
     56, "détail : le comptoir du SHOP et ses cactus en pot"),
    ("details_4", (G["ETOILES_SOL"][1][0] * 0.55, G["ETOILES_SOL"][1][1] * 0.55, 5.5),
     (G["ETOILES_SOL"][1][0] * 1.15, G["ETOILES_SOL"][1][1] * 1.15, 0.0), 60,
     "détail : étoile de shérif incrustée au sol (7 autour de la place), chevrons, ronds"),
    ("inventaire", tuple(PI_.p(G["UI"] + 4.0, 21.0, 6.0)), tuple(PI_.p(G["UI"], -0.5, 5.2)), 60,
     "la vitrine de l'INVENTORY à hauteur d'yeux (Sheriff, couteau, collection provisoires)"),
    ("ronds", tuple(PB.p(G["UB"] + 3.0, 19.0, 6.0)), tuple(PB.p(G["UB"], 4.5, 2.0)), 64,
     "le rond du SHOP vu en arrivant (hauteur d'yeux)"),
]
def vue(nom, pos, cible, fov):
    cam.data.sensor_fit = "VERTICAL"
    cam.data.angle_y = math.radians(fov)
    vise(pos, cible)
    rendu(nom + ".png")

for nom, pos, cible, fov, _ in VUES:
    cle = {"plafond": "plafond", "inventaire": "inventaire", "ronds": "ronds", "caisses": "caisses"}.get(nom, "oeil")
    if nom.startswith("portail"):
        cle = "portail"
    if nom.startswith("details"):
        cle = "details"
    if tout or cle in args:
        etat_portail("ouvert" if nom == "portail_ouvert" else "ferme")
        vue(nom, pos, cible, fov)
        etat_portail("ferme")
if tout or "oeil" in args:
    vue("troisieme_personne", (0, -20, 11), (0, 30, 6), 70)
if tout or "bas" in args:
    sun.rotation_euler = SOLEIL_BAS
    vue("oeil_apparition_soleil_bas", (SP[0], SP[1], SP[2] + 5.0), (0, 60, SP[2] + 5.0), 70)
    sun.rotation_euler = SOLEIL_HAUT

# --- comparaisons côte à côte v3 | v4 (même vue d'apparition ; portail v3 | v4 fermé | v4 ouvert) ---
def charger_png(chemin, H):
    im = bpy.data.images.load(chemin)
    im.scale(int(round(im.size[0] * H / im.size[1])), H)
    return np.array(im.pixels[:], dtype=np.float32).reshape(H, im.size[0], 4)

def cote_a_cote(chemins, sortie, H=720):
    if not all(os.path.exists(c) for c in chemins):
        print("comparaison impossible (image absente) :", sortie)
        return
    morceaux = []
    for i, c in enumerate(chemins):
        if i:
            morceaux.append(np.ones((H, 12, 4), np.float32))
        morceaux.append(charger_png(c, H))
    comp = np.concatenate(morceaux, axis=1)
    out = bpy.data.images.new(os.path.basename(sortie), comp.shape[1], H, alpha=False)
    out.pixels = comp.ravel()
    out.filepath_raw = os.path.join(REND, sortie)
    out.file_format = "PNG"
    out.save()
    print("rendu", sortie)

if tout or "comparaison" in args:
    cote_a_cote([V3, os.path.join(REND, "oeil_apparition.png")], "comparaison_v3_v4.png")
    cote_a_cote([V3_PORTAIL, os.path.join(REND, "portail_ferme.png"), os.path.join(REND, "portail_ouvert.png")],
                "comparaison_portail.png", H=480)

if tout or "verifs" in args:
    ctl = {"triangles": G["TRIANGLES"], "superposees": zf}
    txt = VM.verifier(G, ctl)
    txt += "\nVUES (rendus/*.png ; à hauteur d'yeux : caméra à 5 studs au-dessus des pieds) :\n" + "".join(
        "   %s : %s\n" % (v[0], v[4]) for v in VUES)
    txt += "   oeil_apparition_soleil_bas : même vue, soleil bas (16°) : le toit assombrit-il trop ?\n"
    txt += ("   aerien / aerien_2 / aerien_sans_toit / plan : vues d'ensemble ; comparaison_v3_v4 : gauche v3, droite v4 ;"
            " comparaison_portail : portail v3 | v4 fermé | v4 ouvert\n")
    open(os.path.join(ICI, "verifs.txt"), "w", encoding="utf-8").write(txt)
