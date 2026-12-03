"""
SIX SHOTS — Sheriff v4 : revolver inox canon 6 pouces à masse pleine (photo du user du 03/12 :
Documents/SixShots/revolver-sw-617-22lr-6-10cps-160578.webp), généré par script dans Blender.
Lancer :  blender --background --factory-startup --python sheriff.py -- <dossier_rendus> <fichier.fbx>
En direct (MCP) : exec dans le Blender ouvert du user -> collection « Sheriff ».

Méthode : chaque pièce est relevée AU PIXEL sur la photo (600 x 600, canon vers la droite) puis convertie par px().
Silhouette (y, z) épaissie (Solidify), creusée (Boolean EXACT), chanfreinée (Bevel). Pas de marquage de marque
(textes et logo de la photo volontairement absents).

Convention : X = côté gauche du gun en jeu (celui que voit la caméra), Y négatif = vers l'avant (le canon), Z = haut.
Zones dans les noms, lues par le serveur : Poli (inox poli miroir), Acier (inox satiné), Noir (caoutchouc ;
« Strie » = quadrillage), Fonce (pièces noires). « Barillet* » tourne / bascule. « *Chien* » pivote autour d'AxeChien.
Les pièces de même nom sont fusionnées à la fin (moins de MeshParts dans Roblox).
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
DOSSIER = args[0] if len(args) > 0 else os.path.join(r"C:\Users\User\Documents\SixShots\blender", "rendus")
FBX = args[1] if len(args) > 1 else os.path.join(r"C:\Users\User\Documents\SixShots\blender", "Sheriff.fbx")
os.makedirs(DOSSIER, exist_ok=True)

EN_DIRECT = not bpy.app.background
if not EN_DIRECT:
    bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
if EN_DIRECT:
    COLL = bpy.data.collections.get("Sheriff") or bpy.data.collections.new("Sheriff")
    if COLL.name not in scene.collection.children:
        scene.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o)
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == COLL:
            lc.exclude = False
            lc.hide_viewport = False
            bpy.context.view_layer.active_layer_collection = lc
        elif lc.collection.name == "Couteau":
            lc.hide_viewport = True
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for zone3d in bpy.context.screen.areas:          # vue de profil côté caméra, en mode Matériau
        if zone3d.type == "VIEW_3D":
            esp = zone3d.spaces.active
            esp.shading.type = "MATERIAL"
            esp.region_3d.view_location = (0, -1.0, 0.2)
            esp.region_3d.view_distance = 4.0
            esp.region_3d.view_rotation = Vector((1.0, 0.25, 0.18)).to_track_quat("Z", "Y")
else:
    COLL = scene.collection

def montrer(pause=0.05):
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass

# ------------------------------------------------------------------ matériaux (aperçu proche du jeu)
def materiau(nom, rgb, metal=0.0, rugosite=0.5):
    m = bpy.data.materials.get("SixShots_" + nom) or bpy.data.materials.new("SixShots_" + nom)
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

MAT = {
    "Poli": materiau("Poli", (0.80, 0.82, 0.85), 1.0, 0.16),
    "Acier": materiau("Acier", (0.55, 0.57, 0.60), 1.0, 0.30),
    "Noir": materiau("Noir", (0.025, 0.025, 0.028), 0.0, 0.75),
    "Fonce": materiau("Fonce", (0.02, 0.02, 0.022), 0.4, 0.45),
}

def zone(nom):
    for z in MAT:
        if z in nom:
            return MAT[z]
    return MAT["Poli"]

EXPORT, DECOUPES = [], []

def lier(o):
    COLL.objects.link(o)
    return o

def biseauter(o, largeur, segments=3, angle=35):
    b = o.modifiers.new("Biseau", "BEVEL")
    b.width = largeur
    b.segments = segments
    b.limit_method = "ANGLE"
    b.angle_limit = math.radians(angle)
    b.use_clamp_overlap = True
    return b

def finir(o, nom, biseau=0.0, segments=3, angle=35):
    o.name = nom
    o.data.name = nom
    if biseau > 0:
        biseauter(o, biseau, segments, angle)
    o.data.materials.append(zone(nom))
    EXPORT.append(o)
    montrer()
    return o

# ------------------------------------------------------------------ PHOTO -> BLENDER
# Prise (là où la main tient) = pixel (125, 305) -> (Y 0.08, Z 0) comme avant ; échelle : prise -> bouche du canon
# = 2.5 unités (le serveur remet tout à LONGUEUR_SHERIFF = 2.3). x photo vers la bouche = Y négatif.
K = 2.5 / 476.0
def px(x, y):
    return (0.08 - (x - 125) * K, -(y - 305) * K)
def Yp(x):
    return 0.08 - (x - 125) * K
def Zp(y):
    return -(y - 305) * K
def L(n):
    return n * K
def pts(liste):
    return [px(x, y) for (x, y) in liste]

def profil(nom, points, epaisseur, biseau=0.01, segments=3, x=0.0, angle=35):
    """Silhouette (y, z) épaissie sur l'axe X (centrée sur x) puis chanfreinée."""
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
    s.use_even_offset = True
    return finir(o, nom, biseau, segments, angle)

def objet_bm(nom, bm):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    return lier(bpy.data.objects.new(nom, me))

ROTS = {"X": Matrix.Rotation(math.radians(90), 4, "Y"), "Y": Matrix.Rotation(math.radians(90), 4, "X"), "Z": Matrix()}

def bm_cyl(bm, r, longueur, centre, axe="Y", seg=24):
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=longueur,
                          matrix=Matrix.Translation(centre) @ ROTS[axe])

def bm_boite(bm, taille, centre, rot=(0, 0, 0)):
    m = (Matrix.Translation(centre) @ Matrix.Rotation(math.radians(rot[0]), 4, "X")
         @ Matrix.Rotation(math.radians(rot[1]), 4, "Y") @ Matrix.Rotation(math.radians(rot[2]), 4, "Z")
         @ Matrix.Diagonal((*taille, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)

def bm_capsule(bm, r, longueur, centre, seg=12):
    """Gélule le long de Y (cannelure du barillet) : demi-sphères aux deux bouts."""
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=seg, v_segments=9, radius=r)
    h = max(0.0, longueur / 2 - r)
    for v in tmp.verts:
        x, y, z = v.co
        z += h if z > 0 else -h
        v.co = Vector((x, z, -y)) + Vector(centre)
    me = bpy.data.meshes.new("tmp")
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)

def cylindre(nom, r, longueur, centre, axe="Y", seg=32, biseau=0.0, segments=2):
    bm = bmesh.new()
    bm_cyl(bm, r, longueur, centre, axe, seg)
    return finir(objet_bm(nom, bm), nom, biseau, segments)

def boite(nom, taille, centre, rot=(0, 0, 0), biseau=0.006, segments=2):
    bm = bmesh.new()
    bm_boite(bm, taille, centre, rot)
    return finir(objet_bm(nom, bm), nom, biseau, segments)

def couper(cible, construire):
    """Un seul booléen pour tout un groupe d'outils (construire(bm) remplit le bmesh)."""
    bm = bmesh.new()
    construire(bm)
    c = objet_bm("Decoupe", bm)
    c.hide_render = True
    c.display_type = "WIRE"
    DECOUPES.append(c)
    m = cible.modifiers.new("Creux", "BOOLEAN")
    m.operation = "DIFFERENCE"
    m.solver = "EXACT"
    m.use_self = True
    m.object = c
    for mod in list(cible.modifiers):
        if mod.type == "BEVEL":
            cible.modifiers.move(cible.modifiers.find(mod.name), len(cible.modifiers) - 1)
    if EN_DIRECT:
        c.hide_set(True)
    montrer()

def marqueur(nom, pos):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.02, matrix=Matrix.Translation(pos))
    o = objet_bm("Marqueur_" + nom, bm)
    o.data.materials.append(MAT["Fonce"])
    o.hide_render = True
    EXPORT.append(o)

# ================================================================== LE SHERIFF (relevé sur la photo)
AME_PX = 190                      # axe du canon (chambre du haut) : y photo
AME_Z = Zp(AME_PX)
CYL_PX = (242, 212)               # centre du barillet sur la photo
CENTRE = (0, Yp(CYL_PX[0]), Zp(CYL_PX[1]))
R_CYL = L(38.5)                   # rayon du barillet : un peu plus gros que la photo pour qu'il déborde bien de la carcasse (dessin du user)
DEMI = 0.12                       # demi-épaisseur de la carcasse : bien plus étroite que le barillet (dessin du user : vu de derrière, le barillet dépasse des deux côtés)
VISEE = Zp(155)                   # haut du guidon = fond du cran de hausse

# ------------------------------------------------ 1) carcasse inox
carcasse = pts([
    (330, 169), (300, 163), (250, 159), (196, 157), (184, 160),            # pont au-dessus du barillet
    (178, 166), (172, 178), (166, 190), (160, 199), (148, 204),            # derrière, sous le chien
    (126, 212), (106, 219), (98, 226),                                      # dos qui file dans la crosse
    (96, 248), (115, 270), (150, 289), (183, 289),                          # armature cachée dans la crosse
    (190, 279), (276, 279),                                                 # dessous = haut du pontet
    (286, 282), (321, 282), (323, 250), (330, 236),                         # avant : la console sous le canon
])
corps = profil("Poli_Carcasse", carcasse, DEMI * 2, biseau=0.012)

def _fenetres(bm):
    y0, y1 = Yp(193), Yp(292)
    z0, z1 = Zp(253), Zp(171)
    bm_boite(bm, (1.0, abs(y1 - y0), z1 - z0), (0, (y0 + y1) / 2, (z0 + z1) / 2))      # fenêtre du barillet
    bm_boite(bm, (0.112, L(36), L(56)), (0, Yp(166), Zp(188)))                           # fente du chien
couper(corps, _fenetres)

# vis de la carcasse (deux faces) : sous le chien, devant le barillet
for sx in (-1, 1):
    for (vx, vy, r) in ((181, 271, 4.0), (252, 257, 5.0)):
        v = cylindre("Acier_Vis", L(r), 0.012, (sx * (DEMI + 0.003), Yp(vx), Zp(vy)), axe="X", seg=16, biseau=0.003, segments=1)
        couper(v, lambda bm, sx=sx, vx=vx, vy=vy, r=r: bm_boite(bm, (0.01, L(r) * 2.4, L(1.2)), (sx * (DEMI + 0.01), Yp(vx), Zp(vy)), rot=(30, 0, 0)))

# ------------------------------------------------ 2) canon à masse pleine (section balayée) + guidon
# section (x, z) autour de l'axe : nervure plate en haut, tube rond, masse pleine dessous (lignes de la photo :
# dessus 169, bas de nervure 177-181, transition tube/masse ~213, dessous 228)
_DROITE = [(0.045, L(21)), (0.056, L(19.5)), (0.061, L(12.5)), (0.086, L(8.5)), (0.100, 0.0),
           (0.098, -L(12)), (0.090, -L(23)), (0.085, -L(33)), (0.072, -L(37.6))]
SECTION = [(0.0, L(21))] + _DROITE + [(0.0, -L(38))] + [(-x, z) for (x, z) in reversed(_DROITE)]

def canon_balaye(nom, y_arriere, y_avant):
    bm = bmesh.new()
    arr = [bm.verts.new((x, y_arriere, AME_Z + z)) for (x, z) in SECTION]
    av = [bm.verts.new((x, y_avant, AME_Z + z)) for (x, z) in SECTION]
    n = len(SECTION)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((arr[i], arr[j], av[j], av[i]))
    bm.faces.new(list(reversed(arr)))
    bm.faces.new(av)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return objet_bm(nom, bm)

FRONT = Yp(587)
tube = finir(canon_balaye("Poli_Canon", Yp(322), FRONT), "Poli_Canon", biseau=0.008, segments=3, angle=40)
couper(tube, lambda bm: (bm_cyl(bm, L(5), 0.5, (0, FRONT, AME_Z), "Y", 20),                       # âme (.22)
                         bm_cyl(bm, L(9.5), 0.012, (0, FRONT, AME_Z), "Y", 28)))                  # couronne
cylindre("Fonce_Ame", L(5.2), 0.02, (0, FRONT + 0.06, AME_Z), seg=20)

# rampe du guidon (inox) + lame du guidon (noire), relevées à 548..587 / 153..169
profil("Poli_Rampe", pts([(506, 170), (520, 166), (535, 163), (549, 161.5), (586, 161.5), (587, 170)]),
       0.05, biseau=0.006, segments=2)
profil("Fonce_Guidon", pts([(549, 162), (549, 154), (578, 153.5), (583, 155), (586, 158), (586.5, 162)]),
       0.034, biseau=0.004, segments=1)
cylindre("Acier_Vis", L(1.6), 0.036, (0, Yp(570), Zp(158)), axe="X", seg=10)   # goupille du guidon

# ------------------------------------------------ 3) hausse réglable noire (178..200 / 153..168) avec cran
hausse = profil("Fonce_Hausse", pts([(176, 167), (177, 157), (181, 153), (191, 153.5), (195, 157), (205, 160),
                                     (205, 166)]), 0.10, biseau=0.005, segments=2)
couper(hausse, lambda bm: bm_boite(bm, (0.028, L(14), L(8)), (0, Yp(185), Zp(153) + L(1.5))))
cylindre("Acier_Vis", L(2.2), 0.012, (0.052, Yp(198), Zp(162)), axe="X", seg=12)   # vis de réglage

# ------------------------------------------------ 4) barillet inox : 10 cannelures, 10 chambres, encoches
N_CHAMBRES = 10
CY0, CY1 = Yp(195), Yp(289)           # arrière / avant du barillet
LONG_CYL = abs(CY1 - CY0)
barillet = cylindre("Barillet_Poli", R_CYL, LONG_CYL, (0, (CY0 + CY1) / 2, CENTRE[2]), seg=48, biseau=0.014, segments=3)

def _barillet(bm):
    pas = 2 * math.pi / N_CHAMBRES
    for i in range(N_CHAMBRES):
        a = i * pas                                   # cannelure face au tireur à a = 0 (comme sur la photo)
        rc = R_CYL + L(3.0)
        fy0, fy1 = Yp(212), Yp(284)                   # cannelures : de 212 à 284 sur la photo
        bm_capsule(bm, L(6.5), abs(fy1 - fy0), (math.sin(a + math.pi / 2) * rc, (fy0 + fy1) / 2,
                                                CENTRE[2] + math.cos(a + math.pi / 2) * rc))
        b = a + pas / 2                               # chambres entre les cannelures
        rr = R_CYL * 0.60
        cx, cz = math.sin(b + math.pi / 2) * rr, CENTRE[2] + math.cos(b + math.pi / 2) * rr
        bm_cyl(bm, L(4.6), 0.16, (cx, CY1, cz), "Y", 16)          # bouche des chambres (avant)
        bm_cyl(bm, L(4.6), 0.16, (cx, CY0, cz), "Y", 16)          # chambres (arrière)
        # encoche d'arrêt sur la ceinture arrière (x 208..216 sur la photo), dans l'axe de la cannelure
        ex, ez = math.sin(a + math.pi / 2) * R_CYL, CENTRE[2] + math.cos(a + math.pi / 2) * R_CYL
        bm_boite(bm, (L(5), L(8), L(5)), (ex, Yp(212), ez), rot=(0, -math.degrees(a + math.pi / 2), 0))
couper(barillet, _barillet)
# fond noir des chambres + étoile d'extraction et axe
for i in range(N_CHAMBRES):
    b = (i + 0.5) * 2 * math.pi / N_CHAMBRES
    rr = R_CYL * 0.60
    cx, cz = math.sin(b + math.pi / 2) * rr, CENTRE[2] + math.cos(b + math.pi / 2) * rr
    cylindre("Barillet_Fonce", L(4.4), 0.01, (cx, CY1 + 0.07, cz), seg=14)
    cylindre("Barillet_Fonce", L(4.4), 0.01, (cx, CY0 - 0.07, cz), seg=14)
cylindre("Barillet_Acier", L(13), 0.03, (0, CY0 + 0.012, CENTRE[2]), seg=28, biseau=0.004)   # étoile d'extraction
cylindre("Barillet_Acier", L(4), LONG_CYL + 0.04, (0, (CY0 + CY1) / 2, CENTRE[2]), seg=16)  # axe

# ------------------------------------------------ 5) chien (inox satiné) + ergot quadrillé
chien = pts([(127, 181), (134, 180.5), (141, 182), (148, 185), (153, 188), (158, 185), (163, 180), (169, 175.5),
             (177, 171), (184, 176), (185, 206), (166, 207), (155, 203.5), (147, 197), (139, 191), (131, 188.5),
             (127, 187)])
profil("Acier_Chien", chien, 0.10, biseau=0.008, segments=2)
for i in range(6):                                            # stries de l'ergot, sur le dessus du bec
    t = i / 5.0
    xx, yy = 129 + t * 20, 181.2 + t * 5.5
    boite("Fonce_Chien_Strie", (0.104, L(1.1), L(1.6)), (0, Yp(xx), Zp(yy) + L(0.3)), rot=(-15, 0, 0), biseau=0)

# ------------------------------------------------ 6) pontet (anneau inox) et détente (inox satiné)
CX, CYp = 231, 292
ext = [(CX + 50 * math.cos(math.radians(t)), CYp + 51 * math.sin(math.radians(t))) for t in range(-28, 209, 8)]
inte = [(CX + 42 * math.cos(math.radians(t)), CYp + 44 * math.sin(math.radians(t))) for t in range(208, -29, -8)]
profil("Poli_Pontet", pts(ext + inte), 0.11, biseau=0.016, segments=3)
detente = pts([(204, 276), (240, 276), (237, 283), (231, 291), (228, 301), (229, 311), (235, 319), (245, 325),
               (249, 330), (246, 332), (238, 331), (227, 326), (218, 316), (213, 302), (208, 288)])
profil("Acier_Detente", detente, 0.075, biseau=0.014, segments=3)

# ------------------------------------------------ 7) crosse caoutchouc noire : creux de doigts, panneau quadrillé
crosse = pts([
    (105, 219), (112, 221), (118, 224), (124, 230), (128, 240), (136, 255), (148, 263), (160, 269), (172, 277),
    (180, 283), (183, 292), (183, 305), (181, 318), (175, 321), (165, 315), (150, 312), (140, 315), (133, 322),
    (129, 332), (126, 345), (121, 358), (115, 368), (113, 378), (114, 388), (114, 396), (110, 404), (106, 412),
    (104, 420), (103, 428), (99, 433), (90, 435), (40, 434), (22, 431), (16, 428), (14, 420), (18, 405), (20, 393),
    (25, 375), (28, 360), (32, 343), (36, 330), (41, 320), (48, 308), (54, 300), (60, 292), (67, 284), (74, 275),
    (80, 262), (84, 248), (88, 233), (94, 226), (100, 221),
])
DEMI_CROSSE = 0.15
# CROSSE « COUSSIN » : plus de flancs plats. Le contour est rempli d'un maillage fin (Delaunay) et chaque point
# est gonflé selon sa distance au bord (profil arrondi comme du caoutchouc moulé) ; le dos est plus épais
# au creux de la paume. Les creux des doigts suivent donc la forme en 3D.
import numpy as np
from mathutils.geometry import delaunay_2d_cdt

def reechantillonner(contour, pas):
    out = []
    n = len(contour)
    for i in range(n):
        a, b = Vector(contour[i]), Vector(contour[(i + 1) % n])
        k = max(1, int((b - a).length / pas))
        out += [tuple(a.lerp(b, j / k)) for j in range(k)]
    return out

def dans_poly(P, poly):
    x, y = P[:, 0], P[:, 1]
    dedans = np.zeros(len(P), bool)
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        c = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / ((y2 - y1) + 1e-12) + x1)
        dedans ^= c
    return dedans

def dist_bord(P, poly):
    A = np.array(poly)
    B = np.roll(A, -1, 0)
    AB = B - A
    AP = P[:, None, :] - A[None, :, :]
    t = np.clip((AP * AB[None]).sum(2) / ((AB * AB).sum(1)[None] + 1e-12), 0, 1)
    proj = A[None] + t[..., None] * AB[None]
    return np.sqrt(((P[:, None, :] - proj) ** 2).sum(2)).min(1)

BORD, _ARETE = [], []
for _i in range(len(crosse)):
    _a, _b = Vector(crosse[_i]), Vector(crosse[(_i + 1) % len(crosse)])
    _k = max(1, int((_b - _a).length / 0.011))
    for _j in range(_k):
        BORD.append(tuple(_a.lerp(_b, _j / _k)))
        _ARETE.append(_i)
# CONTACT avec la carcasse : le haut de la crosse, de (112, 221) à (180, 283) (arêtes 1 à 8 du contour).
# Là, le caoutchouc garde toute son épaisseur (il affleure le métal) au lieu de s'arrondir à zéro.
CONTACT = [1 <= e <= 8 or (e == 9 and BORD[i] == tuple(Vector(crosse[9]))) for i, e in enumerate(_ARETE)]
_n = len(BORD)
_SEG = [(BORD[i], BORD[(i + 1) % _n]) for i in range(_n) if not (CONTACT[i] and CONTACT[(i + 1) % _n])]
_SA = np.array([a for a, b in _SEG])
_SB = np.array([b for a, b in _SEG])
ARRONDI = 0.095                                   # rayon de l'arrondi du caoutchouc
PAUME = np.array(px(52, 335))                     # gonflement de la paume (dos de la crosse)

def dist_expose(P):
    AB = _SB - _SA
    AP = P[:, None, :] - _SA[None]
    t = np.clip((AP * AB[None]).sum(2) / ((AB * AB).sum(1)[None] + 1e-12), 0, 1)
    proj = _SA[None] + t[..., None] * AB[None]
    return np.sqrt(((P[:, None, :] - proj) ** 2).sum(2)).min(1)

_CA = np.array([BORD[i] for i in range(_n) if CONTACT[i]])
def dist_contact(P):
    return np.sqrt(((P[:, None, :] - _CA[None]) ** 2).sum(2)).min(1)

def demi_epaisseur(P):
    d = dist_expose(P)
    t = np.clip(d / ARRONDI, 0, 1)
    gonfle = DEMI_CROSSE + 0.022 * np.exp(-((P - PAUME) ** 2).sum(1) / (2 * 0.16 ** 2))
    h = gonfle * np.sqrt(1 - (1 - t) ** 2)
    # sous la carcasse la crosse part de la largeur du métal et s'évase en douceur (pas de marche)
    return np.minimum(h, DEMI + 0.008 + 0.55 * dist_contact(P))

def coussin(nom, contour_fin):
    ys = [p[0] for p in contour_fin]
    zs = [p[1] for p in contour_fin]
    gy, gz = np.meshgrid(np.arange(min(ys), max(ys), 0.017), np.arange(min(zs), max(zs), 0.017))
    G = np.stack([gy.ravel(), gz.ravel()], 1)
    G = G[dans_poly(G, contour_fin)]
    G = G[dist_bord(G, contour_fin) > 0.007]
    nb = len(contour_fin)
    sommets = [Vector(p) for p in contour_fin] + [Vector(p) for p in G]
    res = delaunay_2d_cdt(sommets, [(i, (i + 1) % nb) for i in range(nb)], [list(range(nb))], 1, 1e-7)
    co, tris, orig = res[0], res[2], res[3]
    sortie = {}                                   # indice d'entrée (bord) -> indice de sortie
    for o_i, ins in enumerate(orig):
        for k in ins:
            if k < nb:
                sortie[k] = o_i
    P = np.array([[v.x, v.y] for v in co])
    hx = demi_epaisseur(P)
    bm = bmesh.new()
    haut, bas = [], []
    for (y, z), h in zip(P, hx):
        if h < 1e-5:
            v = bm.verts.new((0.0, y, z))
            haut.append(v)
            bas.append(v)
        else:
            haut.append(bm.verts.new((h, y, z)))
            bas.append(bm.verts.new((-h, y, z)))
    for f in tris:
        try:
            bm.faces.new([haut[i] for i in f])
            bm.faces.new([bas[i] for i in reversed(f)])
        except ValueError:
            pass
    for i in range(nb):                           # paroi plate contre la carcasse
        j = (i + 1) % nb
        if CONTACT[i] and CONTACT[j] and i in sortie and j in sortie:
            a, b = sortie[i], sortie[j]
            try:
                bm.faces.new((haut[a], haut[b], bas[b], bas[a]))
            except ValueError:
                pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finir(objet_bm(nom, bm), nom)

poignee = coussin("Noir_Poignee", BORD)
_lisse = poignee.modifiers.new("Lisse", "SMOOTH")          # efface les petites bosses du maillage
_lisse.factor = 0.6
_lisse.iterations = 4

def plaque_collee(nom, contour, sx, decalage, epaisseur, anneau=None):
    """Pièce fine plaquée SUR le caoutchouc bombé (Shrinkwrap) : panneau quadrillé ou liseré."""
    fin = reechantillonner(contour, 0.012)
    bm = bmesh.new()
    if anneau is None:
        nb = len(fin)
        sommets = [Vector(p) for p in fin]
        ys = [p[0] for p in fin]
        zs = [p[1] for p in fin]
        gy, gz = np.meshgrid(np.arange(min(ys), max(ys), 0.02), np.arange(min(zs), max(zs), 0.02))
        G = np.stack([gy.ravel(), gz.ravel()], 1)
        G = G[dans_poly(G, fin)]
        G = G[dist_bord(G, fin) > 0.006]
        sommets += [Vector(p) for p in G]
        res = delaunay_2d_cdt(sommets, [(i, (i + 1) % nb) for i in range(nb)], [list(range(nb))], 1, 1e-7)
        vs = [bm.verts.new((sx * 0.3, v.x, v.y)) for v in res[0]]
        for f in res[2]:
            try:
                bm.faces.new([vs[i] for i in (f if sx > 0 else list(reversed(f)))])
            except ValueError:
                pass
    else:                                             # bande de largeur « anneau » autour du contour
        c = Vector((sum(p[0] for p in fin) / len(fin), sum(p[1] for p in fin) / len(fin)))
        dedans = [bm.verts.new((sx * 0.3, *p)) for p in fin]
        dehors = []
        n = len(fin)
        for i, p in enumerate(fin):
            t = (Vector(fin[(i + 1) % n]) - Vector(fin[i - 1])).normalized()
            nrm = Vector((t.y, -t.x))
            if nrm.dot(Vector(p) - c) < 0:
                nrm = -nrm
            q = Vector(p) + nrm * anneau
            dehors.append(bm.verts.new((sx * 0.3, q.x, q.y)))
        for i in range(n):
            j = (i + 1) % n
            quad = [dedans[i], dedans[j], dehors[j], dehors[i]]
            bm.faces.new(quad if sx > 0 else list(reversed(quad)))
    o = objet_bm(nom, bm)
    sw = o.modifiers.new("Colle", "SHRINKWRAP")
    sw.target = poignee
    sw.wrap_method = "NEAREST_SURFACEPOINT"
    sw.offset = decalage
    s = o.modifiers.new("Epaisseur", "SOLIDIFY")
    s.thickness = epaisseur
    s.offset = 0
    return finir(o, nom)

def surface(xp, yp):
    """Demi-épaisseur de la crosse au pixel (xp, yp) de la photo (pour poser vis et médaillon dessus)."""
    return float(demi_epaisseur(np.array([px(xp, yp)]))[0])

panneau = [(84, 274), (110, 283), (135, 298), (131, 330), (123, 360), (116, 394), (107, 411), (42, 411),
           (32, 397), (39, 350), (51, 306), (66, 287)]
for sx in (-1, 1):
    plaque_collee("Noir_Strie_Panneau", pts(panneau), sx, 0.0015, 0.003)            # quadrillage (DiamondPlate)
    plaque_collee("Noir_Lisere", pts(panneau), sx, 0.0035, 0.004, anneau=L(2.2))      # bourrelet autour
    # vis de crosse noyée dans une collerette, et médaillon rond (lisse, sans logo)
    h = surface(68, 343)
    cylindre("Fonce_Vis_Crosse", L(6.5), 0.016, (sx * (h + 0.002), Yp(68), Zp(343)), axe="X", seg=24, biseau=0.004)
    v = cylindre("Acier_Vis", L(3.2), 0.012, (sx * (h + 0.009), Yp(68), Zp(343)), axe="X", seg=16, biseau=0.002, segments=1)
    couper(v, lambda bm, sx=sx, h=h: bm_cyl(bm, L(1.4), 0.02, (sx * (h + 0.016), Yp(68), Zp(343)), "X", 6))   # empreinte six pans
    h = surface(72, 386)
    m = cylindre("Noir_Medaillon", L(10), 0.012, (sx * (h + 0.001), Yp(72), Zp(386)), axe="X", seg=32, biseau=0.004)
    couper(m, lambda bm, sx=sx, h=h: bm_cyl(bm, L(7.5), 0.006, (sx * (h + 0.008), Yp(72), Zp(386)), "X", 32))

# ------------------------------------------------ 8) DÉTAILS « VRAI GUN » (surtout ce que voit la caméra : dessus et côté +X)
def z_pont(x):
    """Hauteur du dessus du pont (top strap) au pixel x : 157 à x=196 -> 163 à x=300."""
    return Zp(157 + (x - 196) * 6.0 / 104.0)

# a) canal de visée creusé dans le pont + stries anti-reflet au fond
PENTE = math.degrees(math.atan2(z_pont(300) - z_pont(196), Yp(300) - Yp(196)))
couper(corps, lambda bm: bm_boite(bm, (0.05, abs(Yp(318) - Yp(206)), 0.016),
                                  (0, (Yp(318) + Yp(206)) / 2, z_pont(262)), rot=(PENTE, 0, 0)))
for i in range(19):
    xx = 210 + i * 5.6
    boite("Fonce_Strie_Pont", (0.046, L(1.3), 0.004), (0, Yp(xx), z_pont(xx) - 0.0075), rot=(PENTE, 0, 0), biseau=0)

# b) bande mate sur la nervure du canon + stries transversales (de la carcasse à la rampe du guidon)
Z_NERVURE = AME_Z + L(21)
boite("Acier_Bande", (0.072, abs(Yp(504) - Yp(334)), 0.004), (0, (Yp(504) + Yp(334)) / 2, Z_NERVURE + 0.0012), biseau=0.0015, segments=1)
for i in range(30):
    xx = 338 + i * 5.6
    boite("Fonce_Strie_Canon", (0.066, L(1.2), 0.002), (0, Yp(xx), Z_NERVURE + 0.0035), biseau=0)

# c) insert rouge à l'arrière du guidon (face au tireur)
boite("Rouge_Insert", (0.022, 0.006, L(5.5)), (0, Yp(549) + 0.002, Zp(157.5)), biseau=0.001, segments=1)

# d) hausse : vis d'élévation sur le dessus, ressort de dérive côté droit
cylindre("Acier_Vis", L(2.4), 0.01, (0, Yp(190), Zp(153) + 0.004), axe="Z", seg=12)
cylindre("Acier_Vis", L(2.2), 0.012, (-0.052, Yp(198), Zp(162)), axe="X", seg=12)

# e) joint canon / carcasse : liseré sombre tout autour du canon, et cône de forcement dans la fenêtre
def bague(nom, y, ep, echelle):
    bm = bmesh.new()
    sec = [(x * echelle, z * echelle) for (x, z) in SECTION]
    a = [bm.verts.new((x, y - ep / 2, AME_Z + z)) for (x, z) in sec]
    b = [bm.verts.new((x, y + ep / 2, AME_Z + z)) for (x, z) in sec]
    n = len(sec)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finir(objet_bm(nom, bm), nom)
bague("Fonce_Joint", Yp(333), 0.005, 1.012)
cylindre("Acier_Cone", L(8), abs(Yp(293) - Yp(289)), (0, (Yp(289) + Yp(293)) / 2, AME_Z), seg=20)

# f) bout de la masse pleine : logement et tête de la baguette d'éjection
Z_EJ = AME_Z - L(27.5)
couper(tube, lambda bm: bm_cyl(bm, L(6), 0.05, (0, FRONT, Z_EJ), "Y", 20))
cylindre("Acier_Ejecteur", L(4.2), 0.02, (0, FRONT + 0.016, Z_EJ), seg=18, biseau=0.002, segments=1)
cylindre("Fonce_Ejecteur", L(6.1), 0.006, (0, FRONT + 0.024, Z_EJ), seg=20)
for sx in (-1, 1):                                            # goupille du canon (point visible sur la photo)
    cylindre("Acier_Vis", L(1.8), 0.006, (sx * 0.099, Yp(410), Zp(206)), axe="X", seg=10)

# g) loquet de barillet strié, côté caméra (+X) comme sur le vrai revolver (côté gauche)
loquet = profil("Acier_Loquet", pts([(164, 203), (196, 203), (199, 206), (199, 214), (196, 217), (164, 217),
                                     (161, 214), (161, 206)]), 0.022, biseau=0.004, segments=2, x=DEMI + 0.008)
for i in range(6):
    boite("Fonce_Loquet", (0.006, L(1.1), L(11)), (DEMI + 0.019, Yp(168 + i * 5), Zp(210)), biseau=0)

# h) contour de la grue (yoke) : fine ligne sombre sur les deux flancs, sous l'avant du barillet
for sx in (-1, 1):
    profil("Fonce_Ligne", pts([(291, 253), (293.5, 253), (293.5, 279.5), (320, 279.5), (320, 281.5), (291, 281.5)]),
           0.002, biseau=0, x=sx * (DEMI + 0.0008))

# ------------------------------------------------ marqueurs pour le jeu
marqueur("Bout", (0, FRONT - 0.02, AME_Z))
marqueur("Prise", (0, 0.08, 0.0))
marqueur("Haut", (0, 0.08, 1.0))
marqueur("Centre", CENTRE)
marqueur("Visee", (0, 0, VISEE))
marqueur("AxeChien", (0, Yp(170), Zp(212)))

# ------------------------------------------------------------------ figer : appliquer les modificateurs, lisser, fusionner
deps = bpy.context.evaluated_depsgraph_get()
FIGES = []
for o in EXPORT:
    if o.name.startswith("Marqueur"):
        FIGES.append(o)
        continue
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps))
    nom = o.name.split(".")[0]
    n = lier(bpy.data.objects.new(nom, me))
    n.matrix_world = o.matrix_world.copy()
    FIGES.append(n)
for o in EXPORT:
    if not o.name.startswith("Marqueur"):
        bpy.data.objects.remove(o)
for d in DECOUPES:
    bpy.data.objects.remove(d)

groupes = {}
for o in FIGES:
    groupes.setdefault(o.name.split(".")[0], []).append(o)
EXPORT = []
for nom, objs in groupes.items():
    if nom.startswith("Marqueur") or len(objs) == 1:
        EXPORT.extend(objs)
        objs[0].name = nom
        continue
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    j = bpy.context.active_object
    j.name = nom
    j.data.name = nom
    EXPORT.append(j)

# UV « boîte » pour les pièces inox : le jeu leur met une SurfaceAppearance (inox brossé PBR, texture qui se
# répète). Le brossage (sens U de la texture) suit le canon (axe Y) sur les flancs et sur le dessus.
TUILE = 0.45                                       # la texture se répète tous les 0.45 unités
def uv_boite(o):
    me = o.data
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    mw = o.matrix_world
    for p in me.polygons:
        n = p.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for li in p.loop_indices:
            c = mw @ me.vertices[me.loops[li].vertex_index].co
            if ax >= ay and ax >= az:
                u, v = c.y, c.z
            elif az >= ay:
                u, v = c.y, c.x
            else:
                u, v = c.x, c.z
            uv.data[li].uv = (u / TUILE, v / TUILE)
for o in EXPORT:
    if o.name.startswith(("Poli", "Acier", "Barillet_Poli", "Barillet_Acier")):
        uv_boite(o)

TRIS = 0
for o in EXPORT:
    if o.name.startswith("Marqueur"):
        continue
    for p in o.data.polygons:
        p.use_smooth = True
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    try:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    except Exception:
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(32))
        except Exception:
            pass
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    TRIS += t
    print("  %-22s %6d triangles" % (o.name, t))

def rendus_et_export():
    """Hors direct : rendus PNG de contrôle + export FBX."""
    # ------------------------------------------------------------------ rendus de contrôle
    def camera(nom, pos, cible, ortho=None, focale=50):
        bpy.ops.object.camera_add(location=pos)
        cam = bpy.context.active_object
        cam.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = focale
        if ortho:
            cam.data.type = "ORTHO"
            cam.data.ortho_scale = ortho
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
        except TypeError:
            continue
    try:
        scene.view_settings.view_transform = "AgX"
    except Exception:
        pass
    world = bpy.data.worlds.new("Fond")
    scene.world = world
    try:
        world.use_nodes = True
        bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value = (0.32, 0.42, 0.58, 1)
        bg.inputs[1].default_value = 0.6
    except Exception:
        world.color = (0.32, 0.42, 0.58)
    for p, e, t in (((3, 1.5, 4), 900, 3), ((-3, -2, 2), 300, 4), ((0.5, 3, 0.5), 500, 1.5)):
        bpy.ops.object.light_add(type="AREA", location=p)
        l = bpy.context.active_object
        l.data.energy = e
        l.data.size = t
        l.rotation_euler = (Vector((0, -0.9, 0.3)) - Vector(p)).to_track_quat("-Z", "Y").to_euler()

    if os.environ.get("SANS_RENDU") != "1":
        centre_vue = (0, -0.95, 0.15)
        rendre(camera("CamCote", (4.5, -0.95, 0.15), centre_vue, ortho=3.3), "sheriff_cote.png")
        rendre(camera("Cam34", (2.2, 1.5, 1.4), (0, -0.85, 0.35), focale=40), "sheriff_34.png")
        rendre(camera("CamAvant", (1.4, -3.9, 1.2), (0, -0.9, 0.4), focale=45), "sheriff_avant.png")
        rendre(camera("CamDessus", (1.2, -1.0, 3.5), (0, -1.0, 0.5), focale=35), "sheriff_dessus.png")
        # vue EXACTE de la photo (600 x 600, même échelle, même cadrage) pour superposer et comparer au pixel
        rx, ry = scene.render.resolution_x, scene.render.resolution_y
        scene.render.resolution_x = scene.render.resolution_y = 600
        scene.render.film_transparent = True       # fond transparent : la silhouette = l'alpha
        rendre(camera("CamPhoto", (6.0, Yp(300), Zp(300)), (0, Yp(300), Zp(300)), ortho=600 * K), "sheriff_photo.png")
        scene.render.film_transparent = False
        scene.render.resolution_x, scene.render.resolution_y = rx, ry

    # ------------------------------------------------------------------ export FBX
    bpy.ops.object.select_all(action="DESELECT")
    for o in EXPORT:
        o.select_set(True)
    bpy.ops.export_scene.fbx(
        filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=True,
        mesh_smooth_type="FACE", apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z", axis_up="Y", bake_space_transform=True,
    )
    print("SIX SHOTS : objets", len(EXPORT), "- triangles", TRIS, "- moteur", scene.render.engine)

if EN_DIRECT:
    bpy.ops.object.select_all(action="DESELECT")
    montrer()
    print("SIX SHOTS (en direct) : objets", len(EXPORT), "- triangles", TRIS)
else:
    rendus_et_export()
