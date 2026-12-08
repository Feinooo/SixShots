"""
SIX SHOTS — map « ARCADE PLAZA » v4 : DA saturée non-éblouissante (inspirée du ressenti plein jour
des clips de référence), architecture travaillée sur grille de 4 studs, silhouettes d'horizon hors-arène,
zéro néon aveuglant.

Lancer :  blender --background --factory-startup --python map_arcade.py -- <dossier_rendus> <fichier.fbx>
En direct (MCP) : exec dans le Blender ouvert du user -> collection « MapArcade » (le reste est caché).

1 unité = 1 stud. X = est, Y = nord, Z = haut. Sol à Z = 0. Murs : face intérieure à ±124.
Règles v4 :
- chaque bord de bloc tombe sur la grille de 4 studs -> les blocs se touchent sans trou et les textures s'alignent ;
- l'arrondi ne se fait PAS sur une arête qui touche un autre objet -> les blocs ont l'air soudés ;
- formes convexes (Hull dans Roblox), sauf les noms en « _L » (PreciseConvexDecomposition) ;
- « Horizon_* » et « DecoSol_* » : purement visuels (CanCollide = false côté serveur, zéro marche au sol) ;
- aucune surface blanche pure ni néon aveuglant sur les murs : couleurs saturées à luminosité maîtrisée.
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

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
            esp.clip_end = 2500
            esp.region_3d.view_location = (0, 0, 12)
            esp.region_3d.view_distance = 360
            esp.region_3d.view_rotation = Vector((0.78, -0.78, 0.58)).to_track_quat("Z", "Y")
else:
    COLL = scene.collection

def montrer(pause=0.015):
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            if pause > 0:
                time.sleep(pause)
        except Exception:
            pass

# ------------------------------------------------------------------ palette exacte façon Arène des revolvers
# Échantillonnée directement sur les clips Medal : murs pervenche clair (#86A9F8), sol lavande glacé (#C4D6FE),
# plateformes crème doux (#EFEBDE), herbe menthe vive (#18F496), orange pur (#F38E13), cobalt (#1863BE),
# azur (#308DF9), lilas pastel (#9C80C6), or ensoleillé (#F2DC24), sombres bleu marine profond (#0B4799).
PALETTE = {
    "Sol":       (184, 202, 240),  # sol gris-lavande glacé clair (#C4D6FE)
    "Herbe":     (36, 224, 130),   # herbe vert menthe électrique (#18F496)
    "Pierre":    (224, 218, 200),  # plateformes / rampes / passerelles crème doux (#EFEBDE)
    "Rebord":    (190, 202, 236),  # créneaux & rebords lavande-pierre clair
    "Mur":       (134, 154, 226),  # murs d'enceinte bleu pervenche clair (#86A9F8)
    "Pilastre":  (96, 118, 198),   # pilastres pervenche soutenu
    "Panneau":   (122, 142, 214),  # renfoncements des murs pervenche doux
    "Sombre":    (20, 62, 148),    # socles & rails bleu marine profond (#0B4799, zéro gris terne)
    "Ecran":     (12, 42, 98),     # panneaux géants bleu nuit profond (#0A285B)
    "Chaud":     (246, 130, 22),   # orange vif pur (#F38E13)
    "Brique":    (214, 102, 86),   # terracotta corail chaleureux (#BF836C / #D66656)
    "Sable":     (244, 166, 62),   # ambre doré chaud (#E89D1F)
    "Froid":     (24, 102, 212),   # bleu cobalt classique (#1863BE)
    "Teal":      (42, 146, 248),   # bleu azur électrique (#308DF9)
    "Menthe":    (162, 132, 212),  # lilas-lavande pastel signature (#9C80C6)
    "Or":        (252, 206, 36),   # jaune-or ensoleillé pur (#F2DC24)
    "Horizon1":  (12, 78, 178),    # tours d'horizon plan proche cobalt profond (#074DA7)
    "Horizon2":  (28, 118, 226),   # tours d'horizon plan lointain azur (#0D66F3)
    "Marqueur":  (150, 70, 240),
}

def lin(c):
    return tuple(((v / 255) ** 2.2) for v in c)

MATS = {}
def materiau(nom_couleur, emissif=False):
    cle = nom_couleur + ("_E" if emissif else "")
    if cle not in MATS:
        rgb = lin(PALETTE.get(nom_couleur, PALETTE["Pierre"]))
        m = bpy.data.materials.get("MA4_" + cle) or bpy.data.materials.new("MA4_" + cle)
        m.diffuse_color = (*rgb, 1)
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Roughness"].default_value = 0.78  # mat propre (pas de reflet plastique aveuglant)
        if emissif:
            b.inputs["Emission Color"].default_value = (*rgb, 1)
            b.inputs["Emission Strength"].default_value = 1.4
        MATS[cle] = m
    return MATS[cle]

def couleur_de(nom):
    for c in PALETTE:
        if "_" + c in nom:
            return c
    if nom.startswith("Sol"):
        return "Sol"
    if nom.startswith("Pad_"):
        return "Or"
    if nom.startswith("Horizon_"):
        return "Horizon1"
    return "Pierre"

# ------------------------------------------------------------------ formes de base
EXPORT = []
compteur = {}
ROND = 0.32
SEGMENTS = 3

def nommer(base):
    compteur[base] = compteur.get(base, 0) + 1
    return "%s_%d" % (base, compteur[base])

def objet(base, bm, rond=ROND, garder_nom=False):
    nom = base if garder_nom else nommer(base)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    COLL.objects.link(o)
    o["rond"] = rond
    for p in me.polygons:
        p.use_smooth = rond > 0
    emissif = base.startswith("Pad_") or "PadAnneau" in base
    me.materials.append(materiau(couleur_de(base), emissif=emissif))
    EXPORT.append(o)
    if len(EXPORT) % 8 == 0:
        montrer(0.01)
    return o

def boite(base, x0, y0, z0, x1, y1, z1, rond=ROND, garder_nom=False):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
                          @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    return objet(base, bm, rond, garder_nom)

def cylindre(base, cx, cy, z0, r, h, rond=ROND, sommets=36, garder_nom=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sommets, radius1=r, radius2=r, depth=h,
                          matrix=Matrix.Translation((cx, cy, z0 + h / 2)))
    return objet(base, bm, rond, garder_nom)

def plan(base, points, z0, z1, rond=ROND):
    aire = sum(points[i][0] * points[(i + 1) % len(points)][1] - points[(i + 1) % len(points)][0] * points[i][1]
               for i in range(len(points)))
    if aire < 0:
        points = list(reversed(points))
    bm = bmesh.new()
    bas = [bm.verts.new((x, y, z0)) for x, y in points]
    haut = [bm.verts.new((x, y, z1)) for x, y in points]
    bm.faces.new(list(reversed(bas)))
    bm.faces.new(haut)
    n = len(points)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    return objet(base, bm, rond)

def coin(base, x0, x1, y0, y1, h0, h1, axe="X", z0=0, rond=ROND):
    h0, h1 = max(h0, 0.25), max(h1, 0.25)
    if axe == "X":
        coins = [(x0, y0, h0), (x1, y0, h1), (x1, y1, h1), (x0, y1, h0)]
    else:
        coins = [(x0, y0, h0), (x1, y0, h0), (x1, y1, h1), (x0, y1, h1)]
    bm = bmesh.new()
    bas = [bm.verts.new((x, y, z0)) for x, y, _ in coins]
    haut = [bm.verts.new((x, y, z0 + h)) for x, y, h in coins]
    bm.faces.new(bas)
    bm.faces.new(haut)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((bas[i], bas[j], haut[j], haut[i]))
    return objet(base, bm, rond)

def rampe_x(base, xa, xb, y0, y1, z_bas, z_haut):
    return coin(base, xa, xb, y0, y1, 0, z_haut - z_bas, "X", z_bas)

def rampe_y(base, ya, yb, x0, x1, z_bas, z_haut):
    return coin(base, x0, x1, ya, yb, 0, z_haut - z_bas, "Y", z_bas)

def repere(nom, x, y, z):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.4, matrix=Matrix.Translation((x, y, z)))
    o = objet(nom, bm, 0, garder_nom=True)
    o.data.materials[0] = materiau("Marqueur", True)

def anneau(base, cx, cy, z0, r_in, r_out, h, sommets=56, rond=0.04):
    bm = bmesh.new()
    cercles = []
    for z in (z0, z0 + h):
        for r in (r_in, r_out):
            cercles.append([bm.verts.new((cx + r * math.cos(2 * math.pi * i / sommets),
                                          cy + r * math.sin(2 * math.pi * i / sommets), z)) for i in range(sommets)])
    bi, be, hi, he = cercles
    for i in range(sommets):
        j = (i + 1) % sommets
        bm.faces.new((bi[i], bi[j], be[j], be[i]))
        bm.faces.new((hi[i], he[i], he[j], hi[j]))
        bm.faces.new((be[i], be[j], he[j], he[i]))
        bm.faces.new((bi[i], hi[i], hi[j], bi[j]))
    return objet(base, bm, rond)

def pad(lettre, x, y, cible):
    """Jump pad moderne : socle sombre arrondi, anneau doré fin, plaque jaune-or, 3 flèches mates au sol."""
    cylindre("Bloc_Sombre_PadSocle", x, y, 0, 4.4, 0.55, rond=0.28, sommets=56)
    anneau("Bloc_Or_PadAnneau", x, y, 0.55, 3.25, 3.7, 0.1)
    cylindre("Pad_" + lettre, x, y, 0.55, 2.8, 0.22, rond=0.08, sommets=56, garder_nom=True)
    dx, dy = cible[0] - x, cible[1] - y
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n
    vx, vy = -uy, ux
    forme = [(0.55, 0), (-0.45, 1.0), (-1.05, 1.0), (-0.05, 0), (-1.05, -1.0), (-0.45, -1.0)]
    for dist in (6.5, 8.5, 10.5):
        cx, cy = x + ux * dist, y + uy * dist
        plan("DecoSol_Or_Fleche", [(cx + (u * ux + v * vx) * 1.2, cy + (u * uy + v * vy) * 1.2) for u, v in forme],
             0.01, 0.05, rond=0.01)
    repere("Cible_" + lettre, *cible)

def sym4(f):
    for sx in (-1, 1):
        for sy in (-1, 1):
            f(sx, sy)

# ------------------------------------------------------------------ LA MAP (intérieur 248 x 248, grille de 4)
M = 124
HM = 36  # murs un peu plus ouverts (36 au lieu de 40) pour laisser respirer le ciel cyan + la skyline

CHAUD = {"fort": "Brique", "moyen": "Chaud", "doux": "Sable"}
FROID = {"fort": "Froid",  "moyen": "Teal",  "doux": "Menthe"}
def camp(sy):
    return CHAUD if sy > 0 else FROID

# 1. SOL CONTINU (zéro marche : un seul grand plan gris-bleu doux + marquages affleurants sans collision)
boite("Sol_Sol", -128, -128, -3, 128, 128, 0)
# zones pelouse vert menthe doux sur les deux côtés latéraux (purement visuel, affleurant Z=0.03, CanCollide=false)
for sx in (-1, 1):
    boite("DecoSol_Herbe_Aile", sx * 76, -84, 0.01, sx * 108, 84, 0.04, rond=0)
# allée centrale claire (guide le regard vers la tour et les jump pads, CanCollide=false)
boite("DecoSol_Pierre_AlleeNS", -14, -104, 0.01, 14, 104, 0.04, rond=0)
boite("DecoSol_Pierre_AlleeEO", -68, -14, 0.01, 68, 14, 0.04, rond=0)
# liserés directionnels de camp (nord chaud / sud froid)
for sy in (-1, 1):
    col = "Chaud" if sy > 0 else "Froid"
    boite("DecoSol_" + col + "_Bande", -14, sy * 54, 0.02, 14, sy * 56, 0.05, rond=0)
    boite("DecoSol_" + col + "_Bande", -14, sy * 92, 0.02, 14, sy * 94, 0.05, rond=0)
montrer(0.03)

# 2. MURS D'ENCEINTE ARCHITECTURAUX (bleu ardoise + pilastres profonds + créneaux modernes + écrans de stade)
boite("Mur_Mur", -128, M, 0, 128, 128, HM)
boite("Mur_Mur", -128, -M, 0, 128, -128, HM)
for sx in (-1, 1):
    boite("Mur_Mur", sx * M, -M, 0, sx * 128, M, HM)

def sur_mur(base, cote, a0, a1, d0, d1, z0, z1, rond=ROND):
    if cote in ("N", "S"):
        s = 1 if cote == "N" else -1
        return boite(base, a0, s * (M - d1), z0, a1, s * (M - d0), z1, rond)
    s = 1 if cote == "E" else -1
    return boite(base, s * (M - d1), a0, z0, s * (M - d0), a1, z1, rond)

W_PIL, MODULES = 2.0, 12
for cote in ("N", "S", "E", "O"):
    ns = cote in ("N", "S")
    lc = 128 if ns else 122
    col_bande = "Chaud" if cote == "N" else ("Froid" if cote == "S" else "Or")
    # corniche claire douce en haut du mur + bande couleur mate dessous (zéro néon aveuglant)
    sur_mur("Bloc_Rebord_Corniche", cote, -lc, lc, -4, 1.8, HM, HM + 1.6, rond=0.28)
    sur_mur("Bloc_" + col_bande + "_Liseret", cote, -(lc if ns else 122), (lc if ns else 122), 0.1, 1.4, HM - 1.1, HM, rond=0.1)
    # créneaux espacés façon arène monumentale (cassent la ligne droite contre le ciel cyan)
    for k in range(-112, 113, 16):
        sur_mur("Bloc_Rebord_Creneau", cote, k - 4, k + 4, -3.5, 1.2, HM + 1.6, HM + 4.4, rond=0.22)
    # pilastres bleu profond et travées en léger relief au-dessus des passerelles
    pas = (2 * M - W_PIL) / MODULES
    centres = [-M + W_PIL / 2 + k * pas for k in range(MODULES + 1)]
    if not ns:
        centres = centres[1:-1]
    for c in centres:
        sur_mur("Mur_Pilastre", cote, c - W_PIL / 2, c + W_PIL / 2, 0, 1.4, 18, HM)
    bords = [] if ns else [-(M - 1.4)]
    for c in centres:
        bords += [c - W_PIL / 2, c + W_PIL / 2]
    if not ns:
        bords.append(M - 1.4)
    else:
        bords = bords[1:-1]
    for i in range(0, len(bords), 2):
        a0, a1 = bords[i], bords[i + 1]
        sur_mur("Mur_Panneau", cote, a0 + 0.4, a1 - 0.4, 0, 0.4, 21, 33, rond=0.12)
    # rail bumper bas propre avec filet or mat (non-éblouissant)
    lim = 64 if ns else 60
    sur_mur("Bloc_Sombre_Socle", cote, -lim, lim, 0, 1.0, 0, 1.0)
    sur_mur("Bumper_Sombre_Rail", cote, -lim, lim, 0, 1.8, 1.0, 4.4, rond=0.85)
    sur_mur("Bloc_" + col_bande + "_FiletBumper", cote, -lim + 1, lim - 1, 1.72, 1.92, 2.45, 2.95, rond=0.06)

# 2b. GRANDS PANNEAUX / ARCHES DE STADE au-dessus des murs Nord et Sud (repères forts contre le ciel)
for cote, col_camp in (("N", "Chaud"), ("S", "Froid")):
    for sx in (-1, 1):
        sur_mur("Bloc_Pilastre_Mat", cote, sx * 24 - 2, sx * 24 + 2, -2, 1.5, HM + 1.6, HM + 14, rond=0.2)
    sur_mur("Bloc_Rebord_CadreEcran", cote, -28, 28, -2.2, 1.8, HM + 11, HM + 28, rond=0.3)
    sur_mur("Bloc_Ecran_Stade", cote, -25.5, 25.5, 1.4, 2.2, HM + 13.5, HM + 25.5, rond=0.12)
    sur_mur("Bloc_" + col_camp + "_BandeEcran", cote, -26, 26, 1.2, 2.1, HM + 25.5, HM + 27.2, rond=0.1)
    sur_mur("Bloc_Or_BasEcran", cote, -26, 26, 1.2, 2.1, HM + 12.2, HM + 13.5, rond=0.08)
# tours d'angle au sommet des 4 coins (silhouette château/stade lisible de toute la map)
sym4(lambda sx, sy: (
    boite("Bloc_Pilastre_TourCoin", sx * 114, sy * 114, HM, sx * 128, sy * 128, HM + 16, rond=0.3),
    boite("Bloc_Rebord_Chapiteau", sx * 113, sy * 113, HM + 16, sx * 129, sy * 129, HM + 18.2, rond=0.25),
))
montrer(0.03)

# 3. HORIZON / SKYLINE HORS-ARÈNE (donne une vraie profondeur contre le ciel cyan, CanCollide=false)
# Silhouettes variées (tours élancées, terrasses larges, pont aérien) en deux plans de bleu atmosphérique
TOURS_HORIZON = [
    # Nord (au-delà de Y = +155)
    (-124, 178, 34, 26, 78, "Horizon1"),  (-74, 204, 42, 30, 146, "Horizon2"),
    (-12, 220, 30, 28, 168, "Horizon2"),  (44, 186, 46, 28, 94, "Horizon1"),
    (112, 196, 36, 30, 128, "Horizon2"),
    # Sud (au-delà de Y = -155)
    (-120, -188, 38, 28, 118, "Horizon1"), (-56, -214, 44, 32, 158, "Horizon2"),
    (14, -184, 34, 26, 86, "Horizon1"),    (76, -210, 42, 30, 144, "Horizon2"),
    (132, -180, 30, 26, 74, "Horizon1"),
    # Est (au-delà de X = +155)
    (184, -108, 28, 36, 108, "Horizon1"),  (208, -36, 34, 44, 162, "Horizon2"),
    (182, 32, 26, 34, 82, "Horizon1"),     (204, 104, 32, 42, 134, "Horizon2"),
    # Ouest (au-delà de X = -155)
    (-188, -102, 28, 38, 92, "Horizon1"),  (-212, -26, 34, 46, 154, "Horizon2"),
    (-180, 42, 26, 32, 116, "Horizon1"),   (-202, 110, 32, 40, 84, "Horizon2"),
]
for cx, cy, wx, wy, h, col in TOURS_HORIZON:
    boite("Horizon_" + col + "_Tour", cx - wx / 2, cy - wy / 2, -8, cx + wx / 2, cy + wy / 2, h, rond=0)
    if h >= 100:
        boite("Horizon_" + col + "_Sommet", cx - wx * 0.34, cy - wy * 0.34, h, cx + wx * 0.34, cy + wy * 0.34, h + 16, rond=0)
# ponts aériens décoratifs reliant deux tours d'horizon (Est et Nord) pour une vraie signature visuelle
boite("Horizon_Horizon2_PontN", -74, 200, 96, -12, 212, 106, rond=0)
boite("Horizon_Horizon2_PontE", 198, -36, 84, 212, 104, 94, rond=0)
montrer(0.03)

# 4. TOUR CENTRALE (repère fort, 2 niveaux Z=12 et Z=24, centre au sol dégagé)
for sx in (-1, 1):
    for sy in (-1, 1):
        # piliers solides à socle carré + fût cylindrique bleu profond
        boite("Bloc_Sombre_SoclePilier", sx * 18 - 3.6, sy * 18 - 3.6, 0, sx * 18 + 3.6, sy * 18 + 3.6, 1.4, rond=0.2)
        cylindre("Bloc_Pilastre_Pilier", sx * 18, sy * 18, 1.4, 3.0, 8.6)
        cylindre("Bloc_Pilastre_Pilier2", sx * 8, sy * 8, 12, 1.8, 10)
boite("Bloc_Pierre_Niveau1", -24, -24, 10, 24, 24, 12)
boite("Bloc_Chaud_Niveau2", -12, -12, 22, 12, 12, 24)
# bordures contrastées mates (remplacent le néon cyan éblouissant)
for s in (-1, 1):
    boite("Bloc_Or_Bord1", -18, s * 24, 10.4, 18, s * 24.45, 11.6, rond=0.12)
    boite("Bloc_Rebord_Bord2", -12.4, s * 12, 22.3, 12.4, s * 12.45, 23.7, rond=0.12)
# rampes centrales (exact même flow éprouvé)
for s in (1, -1):
    rampe_x("Bloc_Pierre_Rampe", s * 60, s * 24, -s * 24, -s * 12, 0, 12)
    rampe_y("Bloc_Sable_Rampe", -s * 12, s * 12, s * 12, s * 20, 12, 24)
# murets du niveau 1 avec chapeau clair pour la lisibilité des têtes
boite("Bloc_Chaud_Muret", 22, 12, 12, 24, 24, 15.6)
boite("Bloc_Rebord_CapMuret", 21.8, 12, 15.6, 24.2, 24, 16.2, rond=0.12)
boite("Bloc_Froid_Muret", -22, -12, 12, -24, -24, 15.6)
boite("Bloc_Rebord_CapMuret", -21.8, -12, 15.6, -24.2, -24, 16.2, rond=0.12)
boite("Bloc_" + CHAUD["fort"] + "_Muret", -8, 22, 12, 8, 24, 15.6)
boite("Bloc_Rebord_CapMuret", -8, 21.8, 15.6, 8, 24.2, 16.2, rond=0.12)
boite("Bloc_" + FROID["fort"] + "_Muret", -8, -22, 12, 8, -24, 15.6)
boite("Bloc_Rebord_CapMuret", -8, -21.8, 15.6, 8, -24.2, 16.2, rond=0.12)
montrer(0.03)

# 5. PASSERELLES EST / OUEST (dessus Z=16, rambardes propres sans néon, pentes vers les nids)
for sx in (-1, 1):
    boite("Bloc_Pierre_Passerelle", sx * 108, -60, 14, sx * M, 60, 16)
    boite("Bloc_Pilastre_BandePasserelle", sx * 107.6, -60, 14.3, sx * 108, 60, 15.7, rond=0.1)
    for y in (-48, -24, 0, 24, 48):
        boite("Bloc_Sombre_SocleP", sx * 116 - 2.8, y - 2.8, 0, sx * 116 + 2.8, y + 2.8, 1.2, rond=0.2)
        cylindre("Bloc_Pilastre_PilierP", sx * 116, y, 1.2, 2.2, 12.8)
    for (y0, y1) in ((-60, -12), (12, 60)):
        boite("Bloc_Pilastre_Rambarde", sx * 108, y0, 16, sx * 110, y1, 18.8)
        boite("Bloc_Or_CapRambarde", sx * 107.9, y0, 18.8, sx * 110.1, y1, 19.4, rond=0.1)
    for sy in (-1, 1):
        coin("Bloc_Pierre_Pente", min(sx * 108, sx * M), max(sx * 108, sx * M),
             min(sy * 60, sy * 96), max(sy * 60, sy * 96),
             16 if sy > 0 else 8, 8 if sy > 0 else 16, "Y")

# 6. NIDS DANS LES 4 COINS (dessus Z=8, identité Nord Chaud / Sud Froid + pergola ouverte en hauteur)
def nid(sx, sy):
    c = camp(sy)
    for (xa, xb) in ((96, 108), (108, M)):
        for (ya, yb) in ((96, 112), (112, M)):
            boite("Bloc_Pierre_Nid", sx * xa, sy * ya, 0, sx * xb, sy * yb, 8)
    # bandeau couleur de camp sur le pourtour du nid
    boite("Bloc_" + c["moyen"] + "_BandeNid", sx * 95.8, sy * 96, 6.6, sx * 96.2, sy * 112, 8.0, rond=0.1)
    boite("Bloc_" + c["fort"] + "_MuretNid", sx * 96, sy * 96, 8, sx * 98, sy * 112, 11.6)
    boite("Bloc_Rebord_CapNid", sx * 95.8, sy * 96, 11.6, sx * 98.2, sy * 112, 12.2, rond=0.1)
    boite("Bloc_" + c["fort"] + "_MuretNid", sx * 98, sy * 96, 8, sx * 108, sy * 98, 11.6)
    boite("Bloc_Rebord_CapNid", sx * 98, sy * 95.8, 11.6, sx * 108, sy * 98.2, 12.2, rond=0.1)
    # pergola haute (poteau d'angle + 2 poutres à Z=20, zéro gêne au gameplay, joli repère architectural)
    boite("Bloc_Pilastre_PoteauNid", sx * 96, sy * 96, 12.2, sx * 98.5, sy * 98.5, 21.5, rond=0.15)
    boite("Bloc_" + c["moyen"] + "_PoutreNid", sx * 96, sy * 96, 20.0, sx * M, sy * 98.5, 21.5, rond=0.15)
    boite("Bloc_" + c["moyen"] + "_PoutreNid", sx * 96, sy * 96, 20.0, sx * 98.5, sy * M, 21.5, rond=0.15)
    rampe_x("Bloc_Pierre_Rampe", sx * 64, sx * 96, sy * 112, sy * M, 0, 8)
sym4(nid)
montrer(0.03)

# 7. COUVERTURES AU SOL (bicolores avec socle sombre + corps riche saturé + couronnement net)
for sy in (-1, 1):
    c = camp(sy)
    boite("Bloc_Sombre_SocleAbri", -20.2, sy * 63.8, 0, 20.2, sy * 72.2, 1.2, rond=0.15)
    boite("Bloc_" + c["fort"] + "_Abri", -20, sy * 64, 1.2, 20, sy * 72, 11.2)
    boite("Bloc_Rebord_CapAbri", -20.3, sy * 63.7, 11.2, 20.3, sy * 72.3, 12.0, rond=0.2)
    boite("Bloc_" + c["doux"] + "_Muret", -12, sy * 100, 0, 12, sy * 104, 4)
    pad("A" if sy > 0 else "B", 0, sy * 44, (0, sy * 4, 24.6))

def couvertures(sx, sy):
    c = camp(sy)
    # L près de la tour (un seul objet)
    plan("Bloc_" + c["moyen"] + "_L", [(sx * x, sy * y) for x, y in
         ((32, 40), (48, 40), (48, 28), (52, 28), (52, 44), (32, 44))], 0, 8)
    cylindre("Bloc_Or_Rond", sx * 60, sy * 36, 0, 4, 11.4)
    cylindre("Bloc_Sombre_CapRond", sx * 60, sy * 36, 11.4, 4.15, 0.7, rond=0.15)
    # gros cube + cube empilé avec rebord propre
    boite("Bloc_Sombre_SocleCube", sx * 59.8, sy * 79.8, 0, sx * 76.2, sy * 96.2, 1.2, rond=0.15)
    boite("Bloc_" + c["fort"] + "_Cube", sx * 60, sy * 80, 1.2, sx * 76, sy * 96, 12)
    boite("Bloc_" + c["doux"] + "_Cube", sx * 64, sy * 84, 12, sx * 72, sy * 92, 18)
    # bosse de glissade / jump
    rampe_x("Bloc_" + c["doux"] + "_Bosse", sx * 32, sx * 44, sy * 80, sy * 88, 0, 4)
    boite("Bloc_" + c["doux"] + "_Bosse", sx * 44, sy * 80, 0, sx * 52, sy * 88, 4)
    cylindre("Bloc_" + c["moyen"] + "_Borne", sx * 80, sy * 56, 0, 3, 6)
    boite("Bloc_" + c["doux"] + "_Caisse", sx * 40, sy * 60, 0, sx * 48, sy * 68, 8)
    boite("Bloc_Pierre_Paroi", sx * 24, sy * 44, 0, sx * 28, sy * 60, 8)
    cylindre("Bloc_" + c["fort"] + "_Rond", sx * 28, sy * 112, 0, 3.6, 8)
sym4(couvertures)
for sx in (-1, 1):
    boite("Bloc_Pierre_Central", sx * 68, -12, 0, sx * 76, 12, 7.4)
    boite("Bloc_Or_CapCentral", sx * 67.8, -12.2, 7.4, sx * 76.2, 12.2, 8.2, rond=0.15)

# repères pour le jeu (taille / orientation)
repere("Marqueur_Origine", 0, 0, 0)
repere("Marqueur_Echelle", 100, 0, 0)
repere("Marqueur_Haut", 0, 0, 10)
montrer(0.03)

# ------------------------------------------------------------------ arrondis : seulement les arêtes vives LIBRES
def arrondir():
    arbres = []
    for o in EXPORT:
        if o.name.startswith(("Horizon_", "DecoSol_")):
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        pts = [v.co for v in bm.verts]
        mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        arbres.append((o, BVHTree.FromBMesh(bm), mn, mx))
        bm.free()
    TOL = 0.03
    for o, _, mn, mx in arbres:
        rond = o.get("rond", ROND)
        if rond <= 0 or o.name.startswith(("Marqueur_", "Cible_")):
            continue
        ign = o.get("ignore")
        voisins = [a for p, a, vmn, vmx in arbres if p is not o and not p.name.startswith(("Marqueur_", "Cible_"))
                   and not (ign and p.name.startswith(ign))
                   and all(vmn[i] - TOL <= mx[i] and mn[i] <= vmx[i] + TOL for i in range(3))]
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.edges.ensure_lookup_table()
        poids, vives = [], []
        for e in bm.edges:
            vive = e.is_manifold and e.calc_face_angle(0) > math.radians(30)
            vives.append(vive)
            colle = False
            if vive:
                a, b = e.verts[0].co, e.verts[1].co
                for t in (0.2, 0.5, 0.8):
                    p = a.lerp(b, t)
                    if not any((arb.find_nearest(p, TOL)[0] is not None) for arb in voisins):
                        break
                else:
                    colle = True
            poids.append(1.0 if vive and not colle else 0.0)
        bm.free()
        me = o.data
        att = me.attributes.get("bevel_weight_edge") or me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")
        att.data.foreach_set("value", poids)
        net = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
        net.data.foreach_set("value", [v and p == 0 for v, p in zip(vives, poids)])
        dims = o.dimensions
        b = o.modifiers.new("Arrondi", "BEVEL")
        b.width = min(rond, max(min(d for d in dims if d > 0.01) * 0.3, 0.05))
        b.segments = SEGMENTS
        b.limit_method = "WEIGHT"
        b.use_clamp_overlap = True
        b.harden_normals = True
arrondir()
montrer(0.05)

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
    cd.clip_end = 2500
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
    bg.inputs[0].default_value = (0.14, 0.68, 0.96, 1)
    bg.inputs[1].default_value = 0.9
    sd = bpy.data.lights.new("Soleil", "SUN")
    sd.energy = 2.6
    sun = bpy.data.objects.new("Soleil", sd)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(42), math.radians(15), math.radians(32))
    rendre(camera((0, 0, 420), (0, 0, 0), ortho=280), "map_dessus.png")
    rendre(camera((210, -210, 145), (0, 0, 12), focale=28), "map_34.png")
    rendre(camera((-34, -108, 6.5), (4, 10, 12), focale=22), "map_joueur.png")
    bpy.ops.object.select_all(action="DESELECT")
    for o in EXPORT:
        o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
        mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z", axis_up="Y", bake_space_transform=True,
    )
    print("ARCADE v4 : objets", len(EXPORT), "- triangles", TRIS)

if EN_DIRECT:
    sd = bpy.data.lights.get("Soleil_Apercu") or bpy.data.lights.new("Soleil_Apercu", "SUN")
    sd.energy = 2.6
    sun = bpy.data.objects.new("Soleil_Apercu", sd)
    COLL.objects.link(sun)
    sun.rotation_euler = (math.radians(42), math.radians(15), math.radians(32))
    ciel = bpy.data.worlds.get("Ciel_Apercu") or bpy.data.worlds.new("Ciel_Apercu")
    ciel.use_nodes = True
    fond = next(n for n in ciel.node_tree.nodes if n.type == "BACKGROUND")
    fond.inputs[0].default_value = (0.14, 0.68, 0.96, 1)
    fond.inputs[1].default_value = 0.9
    scene.world = ciel
    montrer(0.05)
    print("ARCADE v4 (en direct) : objets", len(EXPORT), "- triangles", TRIS)
else:
    rendus_et_export()
