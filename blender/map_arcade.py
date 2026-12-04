"""
SIX SHOTS — map « ARCADE PLAZA » v3 : cartoon lisse (petits arrondis nets), gros blocs, tout calé sur une grille de 4 studs.
Lancer :  blender --background --factory-startup --python map_arcade.py -- <dossier_rendus> <fichier.fbx>
En direct (MCP) : exec dans le Blender ouvert du user -> collection « MapArcade » (le reste est caché).

1 unité = 1 stud. X = est, Y = nord, Z = haut. Sol à Z = 0. Murs : face intérieure à ±124.
Règles v3 :
- chaque bord de bloc tombe sur un multiple de 4 (= TAILLE_CARREAU du serveur) -> les blocs se touchent sans trou
  et le quadrillage continue d'un bloc à l'autre ;
- l'arrondi ne se fait PAS sur une arête qui touche un autre objet (sol, mur, bloc voisin) -> les blocs ont l'air soudés ;
- les formes sont convexes (Hull dans Roblox), sauf les noms en « _L » (forme en L -> PreciseConvexDecomposition).
Noms = rôle + couleur (lus par le serveur, PALETTE_ARCADE) : Sol_*, Bloc_<Couleur>_*, Mur_<Couleur>, Neon_<Couleur>_*,
Pad_X (jump pad) + Cible_X (où il envoie), Marqueur_Origine / Marqueur_Echelle (+100 en X) / Marqueur_Haut (+10 en Z).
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
    "Noir": (20, 20, 22),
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

# ------------------------------------------------------------------ formes de base
EXPORT = []
compteur = {}
ROND = 0.35          # rayon des arêtes (petit = net, style cartoon lisse)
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
        p.use_smooth = rond > 0          # sans arrondi = faces plates
    me.materials.append(materiau(couleur_de(base), base.startswith("Neon") or base.startswith("Pad")))
    EXPORT.append(o)
    if len(EXPORT) % 6 == 0:
        montrer()
    return o

def boite(base, x0, y0, z0, x1, y1, z1, rond=ROND, garder_nom=False):
    """Boîte par ses bords : de (x0, y0, z0) à (x1, y1, z1). Ordre libre (pratique pour les symétries)."""
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
                          @ Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    return objet(base, bm, rond, garder_nom)

def cylindre(base, cx, cy, z0, r, h, rond=ROND, sommets=40, garder_nom=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=sommets, radius1=r, radius2=r, depth=h,
                          matrix=Matrix.Translation((cx, cy, z0 + h / 2)))
    return objet(base, bm, rond, garder_nom)

def plan(base, points, z0, z1, rond=ROND):
    """Forme plate (contour 2D) extrudée de z0 à z1 : sert aux formes en L (un seul objet, pas de joint)."""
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
    """Bloc plein dont le dessus est en pente : hauteur h0 au début de l'axe (x0 ou y0), h1 à la fin. Sert de rampe.
    Si h0 ou h1 vaut 0, le pied garde un petit rebord de 0.25 (pas d'arête trop fine)."""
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
    """Rampe le long de X : pied en xa (z_bas), sommet en xb (z_haut). Posée sur z_bas."""
    return coin(base, xa, xb, y0, y1, 0, z_haut - z_bas, "X", z_bas)

def rampe_y(base, ya, yb, x0, x1, z_bas, z_haut):
    return coin(base, x0, x1, ya, yb, 0, z_haut - z_bas, "Y", z_bas)

def repere(nom, x, y, z):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.4, matrix=Matrix.Translation((x, y, z)))
    o = objet(nom, bm, 0, garder_nom=True)
    o.data.materials[0] = materiau("Violet", True)

def anneau(base, cx, cy, z0, r_in, r_out, h, sommets=64, rond=0.04):
    """Anneau plat (couronne) : rayon intérieur r_in, extérieur r_out, épaisseur h."""
    bm = bmesh.new()
    cercles = []
    for z in (z0, z0 + h):
        for r in (r_in, r_out):
            cercles.append([bm.verts.new((cx + r * math.cos(2 * math.pi * i / sommets),
                                          cy + r * math.sin(2 * math.pi * i / sommets), z)) for i in range(sommets)])
    bi, be, hi, he = cercles
    for i in range(sommets):
        j = (i + 1) % sommets
        bm.faces.new((bi[i], bi[j], be[j], be[i]))      # dessous
        bm.faces.new((hi[i], he[i], he[j], hi[j]))      # dessus
        bm.faces.new((be[i], be[j], he[j], he[i]))      # bord extérieur
        bm.faces.new((bi[i], hi[i], hi[j], bi[j]))      # bord intérieur
    return objet(base, bm, rond)

def pad(lettre, x, y, cible):
    """JUMP PAD moderne : socle sombre arrondi, anneau néon fin, plaque de lancement jaune (le déclencheur),
    et 3 flèches néon au sol qui montrent où la pad envoie."""
    cylindre("Bloc_Noir_PadSocle", x, y, 0, 4.4, 0.6, rond=0.3, sommets=64)
    anneau("Neon_Orange_PadAnneau", x, y, 0.6, 3.25, 3.7, 0.1)
    cylindre("Pad_" + lettre, x, y, 0.6, 2.8, 0.22, rond=0.08, sommets=64, garder_nom=True)
    dx, dy = cible[0] - x, cible[1] - y
    n = math.hypot(dx, dy) or 1
    ux, uy = dx / n, dy / n                      # direction vers la cible
    vx, vy = -uy, ux
    forme = [(0.55, 0), (-0.45, 1.0), (-1.05, 1.0), (-0.05, 0), (-1.05, -1.0), (-0.45, -1.0)]   # chevron
    for dist in (6.5, 8.5, 10.5):
        cx, cy = x + ux * dist, y + uy * dist
        plan("Neon_Orange_Fleche", [(cx + (u * ux + v * vx) * 1.2, cy + (u * uy + v * vy) * 1.2) for u, v in forme],
             0, 0.06, rond=0.02)
    repere("Cible_" + lettre, *cible)

def sym4(f):
    """Appelle f(sx, sy) pour les 4 quarts de la map."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            f(sx, sy)

# ------------------------------------------------------------------ LA MAP (intérieur 248 x 248, grille de 4)
M = 124                      # face intérieure des murs
CHAUD = {"fort": "Rouge", "moyen": "Orange", "doux": "Rose", "sol": "Corail"}     # nord
FROID = {"fort": "Bleu", "moyen": "Cyan", "doux": "Vert", "sol": "Ciel"}          # sud
def camp(sy):
    return CHAUD if sy > 0 else FROID

# sol : une seule surface plane continue (plus de zones de couleur ni de rond central : leurs bords faisaient une marche)
# tous les blocs sont posés à Z = 0, directement sur ce sol
boite("Sol_Clair", -128, -128, -3, 128, 128, 0)

# MURS DE LIMITE (épaisseur 4, hauteur 40) : on doit voir tout de suite que c'est le bord de la map (décor plus bas).
HM = 40
boite("Mur_Rouge", -128, M, 0, 128, 128, HM)
boite("Mur_Bleu", -128, -M, 0, 128, -128, HM)
for sx in (-1, 1):
    boite("Mur_Violet", sx * M, -M, 0, sx * 128, M, HM)

def sur_mur(base, cote, a0, a1, d0, d1, z0, z1, rond=ROND):
    """Boîte collée à la face intérieure d'un mur. cote = 'N', 'S', 'E', 'O' ; a = position le long du mur ;
    d = distance vers l'intérieur depuis la face du mur (d < 0 = dans le mur) ; z = hauteur."""
    if cote in ("N", "S"):
        s = 1 if cote == "N" else -1
        return boite(base, a0, s * (M - d1), z0, a1, s * (M - d0), z1, rond)
    s = 1 if cote == "E" else -1
    return boite(base, s * (M - d1), a0, z0, s * (M - d0), a1, z1, rond)

# Décor MODERNE de la face intérieure (arène sci-fi épurée) :
# - en bas (seulement là où rien n'est collé au mur) : socle sombre en retrait + rail bumper continu arrondi + néon encastré
# - au-dessus des passerelles (z >= 20, libre partout) : modules = pilastres gris + panneaux sombres + fine ligne néon
# - en haut : rebord orange net en porte-à-faux, avec un néon caché dessous
W_PIL, MODULES = 1.6, 16
for cote in ("N", "S", "E", "O"):
    ns = cote in ("N", "S")
    lc = 128 if ns else 122                              # rebord : est/ouest s'arrête contre celui du nord/sud
    sur_mur("Bloc_Orange_Rebord", cote, -lc, lc, -4, 2, HM, HM + 1.2, rond=0.3)
    sur_mur("Neon_Orange_SousRebord", cote, -(lc if ns else 122), (lc if ns else 122), 0.3, 1.7, HM - 0.25, HM, rond=0.08)
    pas = (2 * M - W_PIL) / MODULES
    centres = [-M + W_PIL / 2 + k * pas for k in range(MODULES + 1)]
    if not ns:
        centres = centres[1:-1]                          # les coins appartiennent aux murs nord/sud
    for c in centres:
        sur_mur("Mur_Pilastre", cote, c - W_PIL / 2, c + W_PIL / 2, 0, 1.2, 20, HM)
    bords = [] if ns else [-(M - 1.2)]
    for c in centres:
        bords += [c - W_PIL / 2, c + W_PIL / 2]
    if not ns:
        bords.append(M - 1.2)
    else:
        bords = bords[1:-1]
    for i in range(0, len(bords), 2):
        a0, a1 = bords[i], bords[i + 1]
        sur_mur("Bloc_Noir_Panneau", cote, a0, a1, 0, 0.25, 22, 38, rond=0.1)
        sur_mur("Neon_Orange_Mur", cote, a0, a1, 0, 0.4, 21, 21.3, rond=0.08)
    # rail bumper bas : nord/sud entre les rampes des nids (x -64..64), est/ouest sous les passerelles (y -60..60)
    lim = 64 if ns else 60
    sur_mur("Bloc_Noir_Socle", cote, -lim, lim, 0, 1.0, 0, 1)
    sur_mur("Bumper_Noir_Rail", cote, -lim, lim, 0, 1.8, 1, 4.5, rond=0.9)
    sur_mur("Neon_Orange_Bumper", cote, -lim + 1, lim - 1, 1.75, 1.92, 2.6, 2.9, rond=0.06)

# TOUR CENTRALE : niveau 1 (dessus Z=12, 48x48), niveau 2 (dessus Z=24)
for sx in (-1, 1):
    for sy in (-1, 1):
        cylindre("Bloc_Violet_Pilier", sx * 18, sy * 18, 0, 3.2, 10)
        cylindre("Bloc_Violet_Pilier2", sx * 8, sy * 8, 12, 1.8, 10)
boite("Bloc_Blanc_Niveau1", -24, -24, 10, 24, 24, 12)
boite("Bloc_Orange_Niveau2", -12, -12, 22, 12, 12, 24)
for s in (-1, 1):
    boite("Neon_Cyan_Bord1", -16, s * 24, 10.6, 16, s * 24.35, 11.4, rond=0.12)
# Parcours (même chose des deux côtés, symétrie par demi-tour) : la rampe du sol arrive sur un coin du niveau 1,
# le joueur tourne d'un quart de tour vers l'intérieur et trouve tout de suite le pied de la 2e rampe,
# qui longe le niveau 2 ; en haut, il passe de côté sur le niveau 2 (la rampe est collée contre lui).
for s in (1, -1):
    rampe_x("Bloc_Blanc_Rampe", s * 60, s * 24, -s * 24, -s * 12, 0, 12)        # sol -> niveau 1 (couloir sud-est / nord-ouest)
    rampe_y("Bloc_Jaune_Rampe", -s * 12, s * 12, s * 12, s * 20, 12, 24)        # niveau 1 -> niveau 2, collée au niveau 2
# murets du niveau 1 (là où il n'y a pas de rampe)
boite("Bloc_Rose_Muret", 22, 12, 12, 24, 24, 16)
boite("Bloc_Rose_Muret", -22, -12, 12, -24, -24, 16)
boite("Bloc_" + CHAUD["fort"] + "_Muret", -8, 22, 12, 8, 24, 16)
boite("Bloc_" + FROID["fort"] + "_Muret", -8, -22, 12, 8, -24, 16)
# (2026-12-04) le petit pilier orange au centre, au sol (Bloc_Jaune_Coeur), a été retiré à la demande du user

# PASSERELLES collées aux murs est/ouest (dessus Z=16), qui descendent en pente douce sur les nids des coins
for sx in (-1, 1):
    boite("Bloc_Blanc_Passerelle", sx * 108, -60, 14, sx * M, 60, 16)
    for y in (-48, -24, 0, 24, 48):
        cylindre("Bloc_Violet_PilierP", sx * 116, y, 0, 2.4, 14)
    for (y0, y1) in ((-60, -12), (12, 60)):
        boite("Bloc_Violet_Rambarde", sx * 108, y0, 16, sx * 110, y1, 19)
        boite("Neon_Violet_Rambarde", sx * 108.4, y0 + 0.5, 19, sx * 109.6, y1 - 0.5, 19.3, rond=0.1)
    for sy in (-1, 1):
        # pente pleine : 16 de haut contre la passerelle, 8 de haut contre le nid
        coin("Bloc_Blanc_Pente", min(sx * 108, sx * M), max(sx * 108, sx * M),
             min(sy * 60, sy * 96), max(sy * 60, sy * 96),
             16 if sy > 0 else 8, 8 if sy > 0 else 16, "Y")

# NIDS dans les coins (dessus Z=8), collés aux deux murs ; 4 blocs pour que pente et rampe tombent pile sur un bloc
def nid(sx, sy):
    c = camp(sy)
    for (xa, xb) in ((96, 108), (108, M)):
        for (ya, yb) in ((96, 112), (112, M)):
            boite("Bloc_" + c["moyen"] + "_Nid", sx * xa, sy * ya, 0, sx * xb, sy * yb, 8)
    boite("Bloc_" + c["fort"] + "_MuretNid", sx * 96, sy * 96, 8, sx * 98, sy * 112, 12)
    boite("Bloc_" + c["fort"] + "_MuretNid", sx * 98, sy * 96, 8, sx * 108, sy * 98, 12)
    # rampe du sol au nid, le long du mur nord/sud
    rampe_x("Bloc_Blanc_Rampe", sx * 64, sx * 96, sy * 112, sy * M, 0, 8)
sym4(nid)

# COUVERTURES au sol (symétriques nord/sud et est/ouest), toutes plus grosses qu'en v2
for sy in (-1, 1):
    c = camp(sy)
    boite("Bloc_" + c["fort"] + "_Abri", -20, sy * 64, 0, 20, sy * 72, 12)            # gros abri devant chaque camp
    boite("Bloc_" + c["doux"] + "_Muret", -12, sy * 100, 0, 12, sy * 104, 4)         # muret bas
    pad("A" if sy > 0 else "B", 0, sy * 44, (0, sy * 4, 24.6))                       # jump pad -> sommet de la tour

def couvertures(sx, sy):
    c = camp(sy)
    # L près de la tour (un seul objet)
    plan("Bloc_" + c["moyen"] + "_L", [(sx * x, sy * y) for x, y in
         ((32, 40), (48, 40), (48, 28), (52, 28), (52, 44), (32, 44))], 0, 8)
    cylindre("Bloc_Jaune_Rond", sx * 60, sy * 36, 0, 4, 12)
    # gros cube + petit cube centré dessus
    boite("Bloc_" + c["fort"] + "_Cube", sx * 60, sy * 80, 0, sx * 76, sy * 96, 12)
    boite("Bloc_" + c["doux"] + "_Cube", sx * 64, sy * 84, 12, sx * 72, sy * 92, 18)
    # bosse : petite rampe collée à un bloc de même hauteur
    rampe_x("Bloc_" + c["doux"] + "_Bosse", sx * 32, sx * 44, sy * 80, sy * 88, 0, 4)
    boite("Bloc_" + c["doux"] + "_Bosse", sx * 44, sy * 80, 0, sx * 52, sy * 88, 4)
    cylindre("Bloc_" + c["moyen"] + "_Borne", sx * 80, sy * 56, 0, 3, 6)
    boite("Bloc_" + c["doux"] + "_Caisse", sx * 40, sy * 60, 0, sx * 48, sy * 68, 8)
    boite("Bloc_Blanc_Paroi", sx * 24, sy * 44, 0, sx * 28, sy * 60, 8)
    cylindre("Bloc_" + c["fort"] + "_Rond", sx * 28, sy * 112, 0, 3.6, 8)
sym4(couvertures)
for sx in (-1, 1):
    boite("Bloc_Blanc_Central", sx * 68, -12, 0, sx * 76, 12, 8)

# repères pour le jeu (taille / orientation)
repere("Marqueur_Origine", 0, 0, 0)
repere("Marqueur_Echelle", 100, 0, 0)
repere("Marqueur_Haut", 0, 0, 10)

# ------------------------------------------------------------------ arrondis : seulement les arêtes vives LIBRES
# Une arête qui touche un autre objet (sol, mur, bloc voisin) reste droite -> les blocs ont l'air collés, sans rainure.
def arrondir():
    arbres = []
    for o in EXPORT:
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
        # arête vive laissée droite = ombrage net (sinon le lissage la fait paraître molle / transparente)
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
montrer()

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
    # soleil + ciel d'aperçu (pas exportés) pour voir la map éclairée dans le Blender du user
    sd = bpy.data.lights.get("Soleil_Apercu") or bpy.data.lights.new("Soleil_Apercu", "SUN")
    sd.energy = 4
    sun = bpy.data.objects.new("Soleil_Apercu", sd)
    COLL.objects.link(sun)
    sun.rotation_euler = (math.radians(40), math.radians(15), math.radians(30))
    ciel = bpy.data.worlds.get("Ciel_Apercu") or bpy.data.worlds.new("Ciel_Apercu")
    ciel.use_nodes = True
    fond = next(n for n in ciel.node_tree.nodes if n.type == "BACKGROUND")
    fond.inputs[0].default_value = (0.35, 0.6, 1.0, 1)
    scene.world = ciel
    montrer()
    print("ARCADE (en direct) : objets", len(EXPORT), "- triangles", TRIS)
else:
    rendus_et_export()
