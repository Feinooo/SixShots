"""
SIX SHOTS — Couteau baïonnette + bras low-poly de la vue FPS, générés par script dans Blender.
Lancer :  blender --background --factory-startup --python couteau.py -- <dossier_rendus> <dossier_fbx>
Produit <dossier_fbx>/Knife.fbx (-> « KnifeMesh ») et <dossier_fbx>/Bras.fbx (-> « BrasMesh »).

Convention : X = droite, Y négatif = vers l'avant (la lame), Z = haut (le dos de la lame). 1 unité ≈ 1 stud.
Zones dans les noms (Acier, Clair, Corps, Crosse, Fonce, Neon, Peau) = couleurs dans le jeu.
« Marqueur_* » = repères pour le jeu (supprimés en jeu).
Le rendu « couteau_jeu.png » reproduit la caméra du jeu (FOV 80) avec les MÊMES valeurs que ArenaJeu
(COUTEAU_MAIN, COUTEAU_DIR, bras) : on le compare à la capture.
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ICI = os.path.dirname(os.path.abspath(__file__))
DOSSIER = args[0] if len(args) > 0 else os.path.join(ICI, "rendus")
SORTIE = args[1] if len(args) > 1 else ICI
os.makedirs(DOSSIER, exist_ok=True)

# EN DIRECT = lancé dans le Blender ouvert du user (MCP) : on ne vide pas sa scène, tout va dans la collection
# « Couteau » (vidée à chaque lancement), la vue se rafraîchit à chaque pièce ; pas d'export ni de rendus.
EN_DIRECT = not bpy.app.background
if not EN_DIRECT:
    bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
if EN_DIRECT:
    COLL = bpy.data.collections.get("Couteau") or bpy.data.collections.new("Couteau")
    if COLL.name not in scene.collection.children:
        scene.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o)
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == COLL:
            bpy.context.view_layer.active_layer_collection = lc
            lc.exclude = False
        elif lc.collection.name == "Sheriff":
            lc.hide_viewport = True          # on range le Sheriff pendant qu'on travaille sur le couteau
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for zone3d in bpy.context.screen.areas:  # vue sur le plat de la lame (côté visible en jeu), mode Matériau
        if zone3d.type == "VIEW_3D":
            esp = zone3d.spaces.active
            esp.shading.type = "MATERIAL"
            esp.region_3d.view_location = (0, -0.85, 0.05)
            esp.region_3d.view_distance = 3.6
            esp.region_3d.view_rotation = Vector((1.0, 0.25, 0.3)).to_track_quat("Z", "Y")
else:
    COLL = scene.collection

def direct(pause=0.05):
    """En direct : redessine la fenêtre pour que la pièce qui vient d'être faite apparaisse."""
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass

# ------------------------------------------------------------------ valeurs du jeu (identiques à ArenaJeu)
COUTEAU_MAIN = Vector((1.62, -1.08, -2.35))        # main droite, coordonnées caméra Roblox
COUTEAU_DIR = Vector((-0.96, 0.1, -0.26))       # direction de la lame (caméra Roblox)
BRAS_DROIT_DIR = Vector((0.9, -0.75, 0.8))        # de la main vers le coude
BRAS_DROIT_DECALAGE = Vector((0.24, 0.14, 0.05))  # la main un peu au-dessus de la prise (cache le manche)
BRAS_GAUCHE_MAIN = Vector((-1.55, -1.45, -2.15))
BRAS_GAUCHE_DIR = Vector((-0.55, -1.0, 0.9))
FOV = 80

# ------------------------------------------------------------------ matériaux (aperçu)
def materiau(nom, rgb, metal=0.0, rugosite=0.5):
    m = bpy.data.materials.get("SSK_" + nom) or bpy.data.materials.new("SSK_" + nom)
    m.diffuse_color = (*rgb, 1.0)
    m.metallic = metal
    m.roughness = rugosite
    try:
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rugosite
    except Exception:
        pass
    return m

# ordre = priorité quand un nom contient plusieurs zones
MAT = {
    "Fonce": materiau("Fonce", (0.02, 0.02, 0.022), 0.1, 0.6),
    "Neon": materiau("Neon", (0.35, 0.37, 0.4), 1.0, 0.3),
    "Reflet": materiau("Reflet", (1.0, 1.0, 1.0), 0.0, 0.1),
    "Clair": materiau("Clair", (0.95, 0.96, 0.98), 1.0, 0.08),
    "Poli": materiau("Poli", (0.86, 0.88, 0.91), 1.0, 0.1),
    "Acier": materiau("Acier", (0.55, 0.57, 0.6), 1.0, 0.32),
    "Corps": materiau("Corps", (0.04, 0.04, 0.045), 0.4, 0.45),
    "Crosse": materiau("Crosse", (0.025, 0.025, 0.028), 0.0, 0.7),
    "Peau": materiau("Peau", (0.45, 0.25, 0.15), 0.0, 0.8),
    "Rouge": materiau("Rouge", (0.42, 0.06, 0.03), 0.0, 0.55),
    "Bordeaux": materiau("Bordeaux", (0.2, 0.012, 0.06), 0.5, 0.35),
    "Noir": materiau("Noir", (0.016, 0.016, 0.018), 0.0, 0.75),
}

def zone(nom):
    for z in MAT:
        if z in nom:
            return MAT[z]
    return MAT["Corps"]

COUTEAU, BRAS, DECOUPES = [], [], []
CIBLE = COUTEAU

def lier(o):
    COLL.objects.link(o)
    return o

def finir(o, nom, biseau=0.0, segments=3, angle=40):
    o.name = nom
    o.data.name = nom
    if biseau > 0:
        b = o.modifiers.new("Biseau", "BEVEL")
        b.width = biseau
        b.segments = segments
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(angle)
    o.data.materials.append(zone(nom))
    CIBLE.append(o)
    direct()
    return o

def profil(nom, points, epaisseur, biseau=0.02, segments=3, x=0.0):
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

def boite(nom, taille, pos, rot=(0, 0, 0), biseau=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object
    o.scale = taille
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finir(o, nom, biseau, 2)

def creuser_ovale(cible, ry, rz, pos):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=0.5, location=pos, rotation=(0, math.radians(90), 0))
    c = bpy.context.active_object
    c.scale = (rz, ry, 1)  # après rotation : local X = hauteur (Z monde), local Y = long de la lame, local Z = épaisseur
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
    o.hide_render = True
    CIBLE.append(o)

# ================================================================== LE COUTEAU : BAÏONNETTE M9
CIBLE = COUTEAU
# Relevé sur la photo du user (Documents/SixShots/real-cs2-m9-bayonet-...webp), redressée à l'horizontale
# (rotation de 45°, image 2828 px) : X photo vers la pointe, Y photo vers le bas, en pixels.
# Prise (là où la main tient le manche) = X photo 860 ; pointe = (2755, 1405) ; axe du manche = Y photo 1418.
# En jeu, Z+ est EN BAS de l'écran : bas de la photo (tranchant) = Z+, crans du dos = Z-.
K = 2.3 / (2755 - 860)          # unités par pixel : prise -> pointe = 2.3 (LONGUEUR_COUTEAU du serveur)
def P(x, y):
    return (-(x - 860) * K, (y - 1418) * K)
def Y(x):
    return -(x - 860) * K
def R(px):
    return px * K

def interp(poly, y):
    """Valeur z d'une ligne brisée [(y, z)...] à l'abscisse y (y décroissant vers la pointe)."""
    pts_ = sorted(poly)
    if y <= pts_[0][0]:
        return pts_[0][1]
    if y >= pts_[-1][0]:
        return pts_[-1][1]
    for (ya, za), (yb, zb) in zip(pts_, pts_[1:]):
        if ya <= y <= yb:
            return za + (zb - za) * (y - ya) / max(1e-9, yb - ya)
    return pts_[-1][1]

def prisme(contour, demi=0.3, x=0.0):
    """Volume caché (contour (y, z) extrudé sur X) qui sert d'outil de découpe."""
    me = bpy.data.meshes.new("Decoupe")
    bm = bmesh.new()
    bas = [bm.verts.new((x - demi, y, z)) for (y, z) in contour]
    haut = [bm.verts.new((x + demi, y, z)) for (y, z) in contour]
    bm.faces.new(bas)
    bm.faces.new(list(reversed(haut)))
    for i in range(len(contour)):
        j = (i + 1) % len(contour)
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    c = lier(bpy.data.objects.new("Decoupe", me))
    c.hide_render = True
    DECOUPES.append(c)
    return c

def booleen(cible, outil, operation):
    m = cible.modifiers.new("Bool", "BOOLEAN")
    m.operation = operation
    m.object = outil
    for mod in list(cible.modifiers):
        if mod.type == "BEVEL":
            cible.modifiers.move(cible.modifiers.find(mod.name), len(cible.modifiers) - 1)

def appliquer(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    for mod in list(o.modifiers):
        if mod.type != "BEVEL":
            bpy.ops.object.modifier_apply(modifier=mod.name)

def stade(cy, cz, longueur, hauteur, angle=0.0, n=12):
    """Contour d'un trou oblong (bouts ronds), incliné de « angle »."""
    r = hauteur / 2
    demi = longueur / 2 - r
    c = []
    for cote, a0 in ((-1, -math.pi / 2), (1, math.pi / 2)):
        for i in range(n + 1):
            a = a0 + math.pi * i / n
            c.append((cote * demi - r * math.cos(a), r * math.sin(a)))
    ca, sa = math.cos(angle), math.sin(angle)
    return [(cy + u * ca - v * sa, cz + u * sa + v * ca) for (u, v) in c]

def rect_arrondi(y0, z0, y1, z1, r, n=4):
    c = []
    for (cy, cz, a0) in ((y1 + r, z0 + r, math.pi), (y0 - r, z0 + r, 1.5 * math.pi),
                         (y0 - r, z1 - r, 0.0), (y1 + r, z1 - r, 0.5 * math.pi)):
        for i in range(n + 1):
            a = a0 + 0.5 * math.pi * i / n
            c.append((cy + r * math.cos(a), cz + r * math.sin(a)))
    return c

# --- LAME : dos droit avec 9 crans arrondis, contre-tranchant droit jusqu'à la pointe, ventre, long
# tranchant droit, petite encoche d'affûtage, talon carré contre la garde.
EP = 0.058                                   # épaisseur au dos
dos = [(1225, 1285), (1403, 1285)]
for cx in (1422, 1501, 1580, 1659, 1738, 1817, 1896, 1975, 2054):   # 9 crans (photo)
    l, prof = 19, 47
    dos += [(cx - l, 1285)]
    for i in range(7):                       # fond arrondi
        a = math.pi * i / 6
        dos.append((cx - l * math.cos(a), 1285 + prof - l + l * math.sin(a)))
    dos += [(cx + l, 1287)]
dos += [(2090, 1288), (2181, 1293)]
POINTE_PX = (2755, 1405)
ventre = [(2680, 1450), (2600, 1485), (2500, 1520), (2400, 1545), (2300, 1558)]
fil = [(1445, 1560)]
talon = [(1428, 1546), (1225, 1546)]
contour_px = dos + [POINTE_PX] + ventre + fil + talon
pts = [P(x, y) for (x, y) in contour_px]

me = bpy.data.meshes.new("Teinte_Lame")
bm = bmesh.new()
bas = [bm.verts.new((-EP / 2, y, z)) for (y, z) in pts]
haut = [bm.verts.new((EP / 2, y, z)) for (y, z) in pts]
bm.faces.new(bas)
bm.faces.new(list(reversed(haut)))
for i in range(len(pts)):
    j = (i + 1) % len(pts)
    bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
# VRAI AFFÛTAGE : la lame s'amincit vers le tranchant (grand biseau sous la ligne d'émouture) et vers
# le contre-tranchant (au-dessus de sa ligne). On coupe le maillage le long de ces lignes puis on rapproche
# les sommets du plan central.
A, B = Vector((0, *P(1430, 1478))), Vector((0, *P(*POINTE_PX)))      # ligne d'émouture -> pointe
Cs, Ds = Vector((0, *P(2150, 1335))), B                              # ligne du contre-tranchant
for (p0, p1) in ((A, B), (Cs, Ds)):
    d = (p1 - p0).normalized()
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p0,
                           plane_no=Vector((0, -d.z, d.y)))
bord_fil = [P(x, y) for (x, y) in [(1445, 1560), (2300, 1558)] + ventre + [POINTE_PX]]
bord_dos = [P(x, y) for (x, y) in [(2090, 1288), (2181, 1293), POINTE_PX]]

# FIL : micro-biseau le long du tranchant (comme un vrai couteau affûté) = une fine bande à part, très brillante.
# On recoupe le maillage parallèlement à chaque segment du tranchant, à W de lui, côté dos.
W_FIL = R(13)
def dist_fil(y, z):
    best = 9.0
    for (ya, za), (yb, zb) in zip(bord_fil, bord_fil[1:]):
        dy, dz = yb - ya, zb - za
        L2 = dy * dy + dz * dz
        t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((y - ya) * dy + (z - za) * dz) / L2))
        best = min(best, math.hypot(y - (ya + t * dy), z - (za + t * dz)))
    return best
for (ya, za), (yb, zb) in zip(bord_fil, bord_fil[1:]):
    d = Vector((0, yb - ya, zb - za)).normalized()
    n = Vector((0, -d.z, d.y))
    if n.z > 0:
        n = -n                                   # vers le dos de la lame
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                           plane_co=Vector((0, ya, za)) + n * W_FIL, plane_no=n)
def ligne(p0, p1, y):
    t = (y - p0.y) / (p1.y - p0.y)
    return p0.z + (p1.z - p0.z) * t
for v in bm.verts:
    y, z = v.co.y, v.co.z
    f = 1.0
    if y <= A.y + 1e-6:
        zl = ligne(A, B, y)
        if z > zl + 1e-6:
            ze = interp(bord_fil, y)
            t = 1.0 if ze - zl < 1e-6 else min(1.0, (z - zl) / (ze - zl))
            f = min(f, 1 - 0.85 * t)
        df = dist_fil(y, z)
        if df < W_FIL + 1e-6:                    # micro-biseau : pente plus raide juste au bord
            f = min(f, 0.05 + 0.2 * df / W_FIL)
    if y <= Cs.y + 1e-6:
        zl = ligne(Cs, Ds, y)
        if z < zl - 1e-6:
            zd = interp(bord_dos, y)
            t = 1.0 if zl - zd < 1e-6 else min(1.0, (zl - z) / (zl - zd))
            f = min(f, 1 - 0.6 * t)
    v.co.x *= f
bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 4])
bm.to_mesh(me)
bm.free()
lame = lier(bpy.data.objects.new("Teinte_Lame", me))
# gouttière (creusée des deux côtés) + trou oblong
gouttiere = rect_arrondi(Y(1435), (1355 - 1418) * K, Y(2115), (1425 - 1418) * K, R(9))
booleen(lame, prisme(gouttiere, 0.05, EP / 2 - 0.009 + 0.05), "DIFFERENCE")
booleen(lame, prisme(gouttiere, 0.05, -(EP / 2 - 0.009 + 0.05)), "DIFFERENCE")
trou = stade(Y(2260), (1386 - 1418) * K, R(130), R(72), math.radians(-4))
outil_trou = prisme(trou, 0.2)
booleen(lame, outil_trou, "DIFFERENCE")
appliquer(lame)
me = lame.data

# ACIER : plus aucune couleur. Texture « acier brossé » faite maison (gris neutre, stries fines dans le sens
# de la lame, un peu plus sombre vers le dos) ; UV = vue de côté. Elle va sur le PLAT (« Teinte_Lame » : le jeu
# garde sa texture, la passe en Metal réfléchissant et pose dessus l'éclat blanc quand le soleil tape).
YMIN, YMAX = Y(2755), Y(1225)
ZMIN, ZMAX = (1285 - 1418) * K, (1560 - 1418) * K
import numpy as np
TW, TH = 1024, 256
rng = np.random.default_rng(9)
iy = (np.arange(TW) + 0.5) / TW * (YMAX - YMIN) + YMIN
iz = (np.arange(TH) + 0.5) / TH * (ZMAX - ZMIN) + ZMIN
YY, ZZ = np.meshgrid(iy, iz)
stries = rng.normal(0, 1, (TH, 1)) * 0.55 + rng.normal(0, 1, (TH, TW)) * 0.12   # lignes horizontales
for _ in range(3):                                                                # étirées le long de la lame
    stries = (stries + np.roll(stries, 1, axis=1) + np.roll(stries, -1, axis=1) + np.roll(stries, 2, axis=1)
              + np.roll(stries, -2, axis=1)) / 5
stries = (stries - stries.mean()) / (stries.std() + 1e-6)
vague = 0.5 + 0.5 * np.sin(YY * 2.3 + ZZ * 1.7)                                  # léger voile de lumière
dos_sombre = np.clip((ZZ - ZMIN) / (ZMAX - ZMIN), 0, 1)
gris = 0.60 + 0.035 * stries + 0.04 * vague + 0.05 * dos_sombre
rgb = np.repeat(np.clip(gris, 0, 1)[..., None], 3, axis=2) * np.array([0.985, 0.995, 1.0])  # acier un poil froid
img = bpy.data.images.get("lame_acier") or bpy.data.images.new("lame_acier", TW, TH)
img.pixels.foreach_set(np.concatenate([rgb, np.ones((TH, TW, 1))], axis=2).astype(np.float32).ravel())
os.makedirs(os.path.join(SORTIE, "textures"), exist_ok=True)
img.filepath_raw = os.path.join(SORTIE, "textures", "lame_acier.png")
img.file_format = "PNG"
img.save()
uv = me.uv_layers.new(name="UVMap")
for poly in me.polygons:
    for li in poly.loop_indices:
        co = me.vertices[me.loops[li].vertex_index].co
        uv.data[li].uv = ((co.y - YMIN) / (YMAX - YMIN), (co.z - ZMIN) / (ZMAX - ZMIN))
mat_lame = bpy.data.materials.get("SSK_Teinte") or bpy.data.materials.new("SSK_Teinte")
mat_lame.use_nodes = True
nt = mat_lame.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
tex = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage")
tex.image = img
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
bsdf.inputs["Metallic"].default_value = 1.0
bsdf.inputs["Roughness"].default_value = 0.26

# DÉCOUPE EN ZONES (une pièce par finition) : plat brossé / grand biseau poli miroir / contre-tranchant poli /
# fil très brillant. Les pièces se touchent exactement (mêmes arêtes), le jeu donne à chacune son acier.
def classe(c):
    y, z = c.y, c.z
    if y <= A.y + 1e-6 and dist_fil(y, z) < W_FIL * 0.95:
        return "Clair_Fil"
    if y <= A.y + 1e-6 and z > ligne(A, B, y) + 1e-5:
        return "Poli_Biseau"
    if y <= Cs.y + 1e-6 and z < ligne(Cs, Ds, y) - 1e-5:
        return "Poli_ContreTranchant"
    return "Teinte_Lame"
ZONES_LAME = {}
lame.name = "Lame_Brute"
for nom in ("Teinte_Lame", "Poli_Biseau", "Poli_ContreTranchant", "Clair_Fil"):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if classe(f.calc_center_median()) != nom], context="FACES")
    m2 = bpy.data.meshes.new(nom)
    bm.to_mesh(m2)
    bm.free()
    o = lier(bpy.data.objects.new(nom, m2))
    o.matrix_world = lame.matrix_world.copy()
    if nom == "Teinte_Lame":
        o.data.materials.append(mat_lame)
        COUTEAU.append(o)
        direct(0.15)
    else:
        finir(o, nom)
    ZONES_LAME[nom] = o
    print("  zone %-22s %5d faces" % (nom, len(m2.polygons)))
bpy.data.objects.remove(lame)
lame = ZONES_LAME["Teinte_Lame"]

# BANDES DE REFLET (soleil) : 6 traits en biais sur le PLAT de la lame (au-dessus de l'émouture et avant
# le contre-tranchant), invisibles au repos ; le jeu les allume selon l'angle de la lame et du soleil.
plat = [P(1225, 1150), P(2150, 1150), P(2150, 1335), P(*POINTE_PX), P(1430, 1478), P(1225, 1478)]
outil_plat = prisme(plat, 0.2)
outil_silhouette = prisme(pts, 0.2)
for i, x0 in enumerate((1290, 1480, 1700, 1880, 2050, 2380)):
    bande = profil("Reflet_%d" % (i + 1), [P(x0, 1250), P(x0 + 45, 1250), P(x0 + 45 - 110, 1590), P(x0 - 110, 1590)],
                   EP + 0.006, biseau=0.0)
    booleen(bande, outil_silhouette, "INTERSECT")
    booleen(bande, outil_plat, "INTERSECT")
    booleen(bande, outil_trou, "DIFFERENCE")
    bande.hide_render = True

# --- GARDE bordeaux : plaque plate perpendiculaire à la lame + ANNEAU de canon en haut (axe = la lame)
GY0, GY1 = Y(1200), Y(1245)
boite("Bordeaux_Garde", (0.2, GY0 - GY1, (1695 - 1290) * K), (0, (GY0 + GY1) / 2, ((1290 + 1695) / 2 - 1418) * K), biseau=0.018)
def anneau_plat(nom, y0, y1, cz, r_ext, r_int, n=40, biseau=0.006):
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    def cercle(r, y):
        return [bm.verts.new((r * math.cos(2 * math.pi * i / n), y, cz + r * math.sin(2 * math.pi * i / n))) for i in range(n)]
    eo0, eo1, ei0, ei1 = cercle(r_ext, y0), cercle(r_ext, y1), cercle(r_int, y0), cercle(r_int, y1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((eo0[i], eo0[j], eo1[j], eo1[i]))
        bm.faces.new((ei0[j], ei0[i], ei1[i], ei1[j]))
        bm.faces.new((eo0[j], eo0[i], ei0[i], ei0[j]))
        bm.faces.new((eo1[i], eo1[j], ei1[j], ei1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = lier(bpy.data.objects.new(nom, me))
    return finir(o, nom, biseau, 2, 50)
anneau_plat("Bordeaux_Anneau", Y(1203), Y(1250), (1186 - 1418) * K, R(114), R(87))

# --- MANCHE noir le long de l'axe Y : virole lisse, 4 x 4 blocs striés, plaquette à vis, partie lisse,
# pommeau strié, capot bordeaux avec son ergot.
def cylindre(nom, x0, x1, r, cz=0.0, n=32, biseau=0.012, segments=3):
    y0, y1 = Y(x0), Y(x1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=abs(y1 - y0), location=(0, (y0 + y1) / 2, cz),
                                        rotation=(math.radians(90), 0, 0))
    return finir(bpy.context.active_object, nom, biseau, segments, 50)
def secteur(nom, x0, x1, r_in, r_out, a0, a1, n=8, biseau=0.007):
    y0, y1 = Y(x0), Y(x1)
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    def arc(r, y):
        return [bm.verts.new((r * math.cos(a0 + (a1 - a0) * i / n), y, r * math.sin(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    o0, o1, i0, i1 = arc(r_out, y0), arc(r_out, y1), arc(r_in, y0), arc(r_in, y1)
    for i in range(n):
        bm.faces.new((o0[i], o0[i + 1], o1[i + 1], o1[i]))
        bm.faces.new((i0[i + 1], i0[i], i1[i], i1[i + 1]))
    bm.faces.new(o0 + list(reversed(i0)))
    bm.faces.new(list(reversed(o1)) + i1)
    bm.faces.new((o0[0], i0[0], i1[0], o1[0]))
    bm.faces.new((o0[-1], o1[-1], i1[-1], i0[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = lier(bpy.data.objects.new(nom, me))
    return finir(o, nom, biseau, 2, 50)

cylindre("Noir_Virole", 1060, 1205, R(113), biseau=0.014)
cylindre("Noir_Ame", 505, 1062, R(88), biseau=0.0)
ECART = math.radians(4)
for (x0, x1) in ((535, 650), (667, 783), (802, 915), (932, 1048)):
    for q in range(4):
        a0 = q * math.pi / 2 + ECART
        secteur("Noir_Strie_Bloc", x0, x1, R(86), R(110), a0, a0 + math.pi / 2 - 2 * ECART)
# plaquette à 2 vis (posée sur les blocs, côté visible et de l'autre côté)
zr = (1352 - 1418) * K
for cote in (1, -1):
    xr = cote * math.sqrt(max(0.0, R(112) ** 2 - zr ** 2))
    boite("Fonce_Plaquette", (0.014, Y(785) - Y(1060), R(26)), (xr, (Y(785) + Y(1060)) / 2, zr), biseau=0.004)
    for xv in (798, 1048):
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=R(10), depth=0.01, location=(xr + cote * 0.008, Y(xv), zr),
                                            rotation=(0, math.radians(90), 0))
        finir(bpy.context.active_object, "Acier_Vis", 0.0)
cylindre("Noir_Arriere", 432, 527, R(112), biseau=0.016)
cylindre("Noir_Strie_Pommeau", 298, 436, R(122), biseau=0.03, segments=4)
cylindre("Bordeaux_Capot", 250, 302, R(121), biseau=0.01)
cylindre("Bordeaux_Bride", 205, 256, R(125), cz=(1440 - 1418) * K, biseau=0.01)
boite("Bordeaux_Ergot", (0.09, Y(205) - Y(262), R(30)), (0, (Y(205) + Y(262)) / 2, (1557 - 1418) * K), biseau=0.006)

PRISE = (0, 0.0, 0)
BOUT_Y = Y(2755)
marqueur("Prise", PRISE)
marqueur("Bout", (0, BOUT_Y, P(*POINTE_PX)[1]))
marqueur("Haut", (0, 0.0, 1.0))

# ================================================================== LE BRAS (low-poly, facettes)
CIBLE = BRAS
def tube_carre(nom, sections, biseau=0.03):
    """sections = [(y, largeur, hauteur, chanfrein, dz)] : rectangle aux coins chanfreinés (8 sommets),
    décalé en hauteur de dz. Grandes faces planes + petits chanfreins = low-poly lisse de la capture."""
    me = bpy.data.meshes.new(nom)
    bm = bmesh.new()
    rings = []
    for (yy, w, h, c, dz) in sections:
        x, z = w / 2, h / 2
        coins = [(x - c, z), (x, z - c), (x, -z + c), (x - c, -z), (-x + c, -z), (-x, -z + c), (-x, z - c), (-x + c, z)]
        rings.append([bm.verts.new((px, yy, pz + dz)) for (px, pz) in coins])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(8):
            bm.faces.new((r0[k], r0[(k + 1) % 8], r1[(k + 1) % 8], r1[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = lier(bpy.data.objects.new(nom, me))
    return finir(o, nom, biseau, 2, 30)

# BRAS façon Roblox (capture du 02/12) : un BLOC CARRÉ, presque aussi épais que large, arêtes nettes
# (tout petit chanfrein), qui ne s'affine pas. La main = le bout plat du bloc, d'où sort le couteau.
# Main en Y = 0 (bout du bloc en Y = -0.42), coude vers +Y.
tube_carre("Peau_Bras", [
    (-0.2, 0.96, 0.93, 0.045, 0.0),    # bout plat (la main)
    (4.8, 1.0, 0.97, 0.045, 0.0),      # coude (hors écran)
], biseau=0.018)

marqueur("Main", (0, 0, 0))
marqueur("Coude", (0, 4.8, 0))
marqueur("Haut", (0, 0, 1.0))

# LAME INVERSÉE (demande du user le 03/12) : tranchant et dents échangés haut <-> bas, garde et manche
# inchangés. Miroir en Z autour de l'axe du manche (Z = 0) ; on applique d'abord les booléens, on retourne
# les faces et on inverse le V des UV pour que la texture acier (dos plus sombre) suive le dos de la lame.
INVERSER_LAME = True
if INVERSER_LAME:
    for o in COUTEAU:
        if not (o.name.startswith(("Teinte_Lame", "Poli_", "Clair_", "Reflet_"))):
            continue
        cache = o.hide_get()
        o.hide_set(False)
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        for mod in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=mod.name)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for v in bm.verts:
            v.co.z = -v.co.z
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        bm.to_mesh(o.data)
        bm.free()
        for uvl in o.data.uv_layers:
            for d in uvl.data:
                d.uv.y = 1.0 - d.uv.y
        o.data.update()
        o.hide_set(cache)
        direct(0.05)

for d in DECOUPES:
    d.hide_set(True)

# tout lissé par angle : grandes faces planes, chanfreins doux
for o in COUTEAU + BRAS:
    if not o.name.startswith("Marqueur"):
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(22 if o in BRAS else 35))
        except Exception:
            try:
                bpy.ops.object.shade_smooth_by_angle(angle=math.radians(22 if o in BRAS else 35))
            except Exception:
                pass

if EN_DIRECT:
    bpy.ops.object.select_all(action="DESELECT")
    for d in DECOUPES:
        d.hide_set(True)
    for o in COUTEAU:
        if o.name.startswith("Reflet"):  # bandes de reflet : invisibles tant que le soleil ne tape pas
            o.hide_set(True)
    for o in BRAS:                       # le bras est à la même place que le manche : on le cache
        o.hide_set(True)
    direct()
    print("SIX SHOTS (en direct) : couteau", len(COUTEAU), "bras", len(BRAS))
else:
    # ------------------------------------------------------------------ export FBX (avant de déplacer quoi que ce soit)
    def exporter(objets, chemin):
        bpy.ops.object.select_all(action="DESELECT")
        for o in objets:
            o.hide_set(False)
            o.select_set(True)
        bpy.ops.export_scene.fbx(
            filepath=chemin, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
            mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
            axis_forward="-Z", axis_up="Y", bake_space_transform=True,
            path_mode="COPY", embed_textures=True,  # la texture de la lame voyage dans le .fbx
        )

    exporter(COUTEAU, os.path.join(SORTIE, "Knife.fbx"))
    exporter(BRAS, os.path.join(SORTIE, "Bras.fbx"))

    # ------------------------------------------------------------------ rendus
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
        world.node_tree.nodes["Background"].inputs[0].default_value = (0.55, 0.6, 0.68, 1)
        world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    except Exception:
        world.color = (0.55, 0.6, 0.68)

    def lumiere(p, e, cible=(0, 0, 0)):
        bpy.ops.object.light_add(type="AREA", location=p)
        l = bpy.context.active_object
        l.data.energy = e
        l.data.size = 3
        l.rotation_euler = (Vector(cible) - Vector(p)).to_track_quat("-Z", "Y").to_euler()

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

    def montrer(objets, oui):
        for o in objets:
            if not o.name.startswith(("Marqueur", "Reflet")):  # bandes de reflet : éteintes comme en jeu au repos
                o.hide_render = not oui

    # 1) profil du couteau et du bras
    lumiere((3, 1, 3), 500)
    lumiere((-3, -2, 2), 300)
    montrer(BRAS, False)
    # vue de côté dans le même sens que la photo du user (pointe à droite, tranchant en bas)
    cam_cote = camera("CamCote", (5, -0.75, 0), (0, -0.75, 0), ortho=3.4)
    cam_cote.matrix_world = Matrix(((0, 0, 1, 5), (-1, 0, 0, -0.75), (0, -1, 0, 0), (0, 0, 0, 1)))
    rendre(cam_cote, "couteau_cote.png")
    montrer(BRAS, True)
    montrer(COUTEAU, False)
    rendre(camera("CamBras", (3.2, -2.2, 2.0), (0, 1.2, 0)), "bras_34.png")
    montrer(COUTEAU, True)

    # 2) vue « comme en jeu » : caméra Roblox à l'origine (Roblox X, Y, Z) -> Blender (X, -Z, Y)
    C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    # modèle Blender -> repère local Roblox de l'arme (même résultat que l'import FBX + les marqueurs)
    L = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    def repere(pos, X, Y, Z):
        return Matrix(((X.x, Y.x, Z.x, pos.x), (X.y, Y.y, Z.y, pos.y), (X.z, Y.z, Z.z, pos.z), (0, 0, 0, 1)))

    def look_at(pos, cible, haut=Vector((0, 1, 0))):
        """CFrame.lookAt de Roblox."""
        look = (cible - pos).normalized()
        droite = look.cross(haut).normalized()
        h = droite.cross(look)
        return repere(pos, droite, h, -look)

    def couteau_rot():
        d = COUTEAU_DIR.normalized()
        z = -d
        face = Vector((0, 0, 1))
        x = (face - d * face.dot(d)).normalized()
        return repere(Vector((0, 0, 0)), x, z.cross(x), z)

    def placer(objets, F, origine):
        for o in objets:
            o.matrix_world = C @ F @ L @ Matrix.Translation(-Vector(origine)) @ o.matrix_world

    def dupliquer(objets):
        copies = []
        for o in objets:
            c = o.copy()
            c.data = o.data.copy()
            bpy.context.collection.objects.link(c)
            copies.append(c)
        return copies

    bpy.context.view_layer.update()
    F_couteau = Matrix.Translation(COUTEAU_MAIN) @ couteau_rot()
    bras_gauche = dupliquer(BRAS)  # la main gauche a son poing : elle tient le couteau à la sortie
    placer(COUTEAU, F_couteau, PRISE)
    MAIN_D = COUTEAU_MAIN + BRAS_DROIT_DECALAGE
    placer(BRAS, look_at(MAIN_D, MAIN_D - BRAS_DROIT_DIR), (0, 0, 0))
    placer(bras_gauche, look_at(BRAS_GAUCHE_MAIN, BRAS_GAUCHE_MAIN - BRAS_GAUCHE_DIR), (0, 0, 0))

    lumiere((2, -2, 3), 250, (0.5, 2, -0.8))
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(40), math.radians(-25), math.radians(20)))
    bpy.context.active_object.data.energy = 2.5
    lumiere((-2, 1, 2), 120, (0.5, 2, -0.8))
    bpy.ops.object.camera_add(location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
    camjeu = bpy.context.active_object
    camjeu.data.sensor_fit = "VERTICAL"
    camjeu.data.angle = math.radians(FOV)
    camjeu.data.clip_start = 0.05
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    rendre(camjeu, "couteau_jeu.png")

    # ------------------------------------------------------------------ aperçu d'un GESTE (variable d'env. GESTE=<nom>)
    # Lit directement la table GESTES de src/StarterPlayerScripts/ArenaJeu.client.lua (rien n'est recopié à la main)
    # et rend 12 images « comme en jeu » : geste_<nom>_00.png ... geste_<nom>_11.png.
    # Mêmes calculs que le jeu : poseCles (Catmull-Rom + courbes), deux mains, PRISE_GAUCHE, vol en parabole.
    if os.environ.get("GESTE"):
        import re
        NOM = os.environ["GESTE"]
        LUA = os.path.join(ICI, "..", "src", "StarterPlayerScripts", "ArenaJeu.client.lua")
        texte = open(LUA, encoding="utf-8").read()

        def bloc(source, debut):
            """Texte entre l'accolade ouvrante trouvée à « debut » et l'accolade fermante qui lui correspond."""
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
        if not m:
            raise SystemExit("geste introuvable : " + NOM)
        DEF = bloc(gestes, m.start())
        sans_commentaires = re.sub(r"--[^\n]*", "", DEF)

        def champ(nom, defaut=None):
            r = re.search(r"\b" + nom + r"\s*=\s*([-\d.]+)", sans_commentaires)
            return float(r.group(1)) if r else defaut

        def chaine(nom, defaut=None):
            r = re.search(r"\b" + nom + r"\s*=\s*\"(\w+)\"", sans_commentaires)
            return r.group(1) if r else defaut

        def piste(nom):
            r = re.search(r"\b" + nom + r"\s*=\s*\{", sans_commentaires)
            if not r:
                return None
            cles = []
            for c in re.finditer(r"\{([^{}]*)\}", bloc(sans_commentaires, r.start())):
                morceaux = [x.strip() for x in c.group(1).split(",") if x.strip()]
                nombres = [float(x) for x in morceaux[:7]]
                courbe = morceaux[7].strip('"') if len(morceaux) > 7 else None
                cles.append(tuple(nombres) + (courbe,))
            return cles

        DUREE = champ("duree")
        PISTE_D, PISTE_G = piste("droite"), piste("gauche")
        LACHER, ATTRAPE = champ("lacher"), champ("attrape")
        HAUTEUR, TOURS = champ("hauteur", 0.5), champ("tours", 1)
        SOURCE, DEST = chaine("source", "droite"), chaine("dest", "droite")
        print("GESTE", NOM, "duree", DUREE, "lacher", LACHER, "attrape", ATTRAPE, SOURCE, "->", DEST)

        COURBES = {"vif": lambda u: 1 - (1 - u) ** 2, "lent": lambda u: u * u, "tenu": lambda u: u * u * (3 - 2 * u)}

        def cfr(x, y, z, rx, ry, rz):
            """CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz) de Roblox."""
            return (Matrix.Translation((x, y, z)) @ Matrix.Rotation(rx, 4, "X")
                    @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rz, 4, "Z"))

        def pose(cles, p):
            if not cles:
                return Matrix.Identity(4)
            p = max(0.0, min(1.0, p))
            i = 0
            while i < len(cles) - 2 and p > cles[i + 1][0]:
                i += 1
            a, b = cles[i], cles[i + 1]
            av, ap = cles[max(0, i - 1)], cles[min(len(cles) - 1, i + 2)]
            u = max(0.0, min(1.0, (p - a[0]) / max(1e-4, b[0] - a[0])))
            if a[7] in COURBES:
                u = COURBES[a[7]](u)
            v = []
            for k in range(1, 7):
                p0, p1, p2, p3 = av[k], a[k], b[k], ap[k]
                v.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                                + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
            return cfr(*v)

        def rot_de(M):
            return M.to_3x3().normalized().to_4x4()

        ROT = couteau_rot()
        dG = Vector((0.3, 0.92, -0.25)).normalized()
        zG = -dG
        xG = (Vector((0, 0, 1)) - dG * Vector((0, 0, 1)).dot(dG)).normalized()
        PRISE_GAUCHE = Matrix.Translation((0.06, 0.14, -0.08)) @ repere(Vector((0, 0, 0)), xG, zG.cross(xG), zG) @ ROT.inverted()
        MAIN_D = Matrix.Translation(COUTEAU_MAIN)
        MAIN_G = Matrix.Translation(BRAS_GAUCHE_MAIN)
        PIV = COUTEAU_DIR.normalized() * 2.3 * 0.35  # centre de masse (comme vue.pivot)
        DIR = COUTEAU_DIR.normalized()

        # bras accrochés à un coude fixe (comme cadreBras dans le jeu) ; poids > 0 = pendant un coup de couteau,
        # le coude suit la main en diagonale raide vers le bas à droite (DIR_BRAS_COUP du jeu)
        DIR_BRAS_COUP = Vector((0.5, -1, 0.25)).normalized()

        def bras_cadre(F, grip, versCoude, origine, poids=0.0):
            e = versCoude.normalized()
            repos = look_at(grip, grip - e)
            main = F @ (grip - origine)
            coude = grip + e * 3.5
            if poids > 0:
                coude = coude.lerp(main + DIR_BRAS_COUP * 3.5, poids)
            d = coude - main
            d.normalize()
            haut = F.to_3x3().normalized() @ Vector((0, 1, 0))
            if abs(d.dot(haut)) > 0.95:
                haut = Vector((0, 1, 0))
            return look_at(main, main - d, haut) @ repos.inverted()

        def mains(p):
            return MAIN_D @ pose(PISTE_D, p), MAIN_G @ pose(PISTE_G, p)

        def cadre(qui, R, G):
            return G @ PRISE_GAUCHE if qui == "gauche" else R

        vol = None
        if LACHER is not None:
            R0, G0 = mains(LACHER)
            Ws = cadre(SOURCE, R0, G0)
            R1, G1 = mains(ATTRAPE)
            Wd = cadre(DEST, R1, G1)
            d0 = rot_de(Ws).to_3x3() @ DIR
            d1 = rot_de(Wd).to_3x3() @ DIR
            ecart = (math.atan2(d0.y, d0.x) - math.atan2(d1.y, d1.x)) % (2 * math.pi)
            if ecart > 2 * math.pi - 0.4:
                ecart -= 2 * math.pi
            vol = dict(P0=Ws @ PIV, P1=Wd @ PIV, O0=rot_de(Ws), Od=rot_de(Wd),
                       total=-(ecart + 2 * math.pi * TOURS), H=HAUTEUR)
            print("tours en vol :", round(-vol["total"] / (2 * math.pi), 2))

        def arme(p, R, G):
            if vol is None:
                return R
            if p < LACHER:
                return cadre(SOURCE, R, G)
            if p >= ATTRAPE:
                return cadre(DEST, R, G)
            u = (p - LACHER) / (ATTRAPE - LACHER)
            pos = vol["P0"].lerp(vol["P1"], u) + Vector((0, 4 * vol["H"] * u * (1 - u), 0))
            O = Matrix.Rotation(vol["total"] * u, 4, "Z") @ vol["O0"]
            s = max(0.0, min(1.0, (u - 0.75) / 0.25))
            s = s * s * (3 - 2 * s)
            q = O.to_quaternion().slerp(vol["Od"].to_quaternion(), s)
            return Matrix.Translation(pos) @ q.to_matrix().to_4x4() @ Matrix.Translation(-PIV)

        Ci = C.inverted()
        Ti_d = Matrix.Translation(-COUTEAU_MAIN)
        Ti_g = Matrix.Translation(-BRAS_GAUCHE_MAIN)
        base_c = {o: o.matrix_world.copy() for o in COUTEAU}
        base_d = {o: o.matrix_world.copy() for o in BRAS}
        base_g = {o: o.matrix_world.copy() for o in bras_gauche}
        scene.render.resolution_x, scene.render.resolution_y = 640, 360
        moments = [float(x) for x in os.environ.get("MOMENTS", "").split(",") if x] or \
                  [0.05, 0.12, 0.2, 0.26, 0.31, 0.38, 0.45, 0.52, 0.6, 0.66, 0.75, 0.9]
        for k, p in enumerate(moments):
            R, G = mains(p)
            W = arme(p, R, G)
            for o, m0 in base_c.items():
                o.matrix_world = C @ W @ Ti_d @ Ci @ m0
            poids = 0.0
            if NOM.startswith("coup"):  # comme poidsBrasCoup dans le jeu
                poids = max(0.0, min(1.0, p / 0.12)) * max(0.0, min(1.0, (1 - p) / 0.15))
            Bd = bras_cadre(R, COUTEAU_MAIN + BRAS_DROIT_DECALAGE, BRAS_DROIT_DIR, COUTEAU_MAIN, poids)
            Bg = bras_cadre(G, BRAS_GAUCHE_MAIN, BRAS_GAUCHE_DIR, BRAS_GAUCHE_MAIN)
            for o, m0 in base_d.items():
                o.matrix_world = C @ Bd @ Ci @ m0
            for o, m0 in base_g.items():
                o.matrix_world = C @ Bg @ Ci @ m0
            rendre(camjeu, "geste_%s_%02d.png" % (NOM, k))
            print("image", k, "p =", p, "t =", round(p * DUREE, 3))
    print("SIX SHOTS : couteau", len(COUTEAU), "bras", len(BRAS), "- moteur", scene.render.engine)
