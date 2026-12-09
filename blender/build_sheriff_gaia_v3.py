"""
SIX SHOTS — Sheriff « Gaia » v3 (2026-12-09) : refonte « premium » demandée par le user
(« supprimer cette impression cartoon tout en conservant le caractère reconnaissable du Gaia »).

Ce qui RESTE (identité + prise en main) :
  * même silhouette, mêmes cotes, mêmes repères Marqueur_* (le serveur pose l'arme avec), mêmes pivots
    (charnières des ailes, centre du cœur, axe du chien, axe de la détente) et mêmes NOMS de pièces
    (AnimsSkins anime les pièces par leur nom) -> la prise en main et les animations ne bougent pas ;
  * le concept : racines ivoire sculptées autour d'un squelette sombre, cœur de rubis flottant dans une cage
    de griffes, ailes-pétales, veines rouges, bagues et sertis or rose, crosse sombre quadrillée + médaillon.
Ce qui CHANGE (fini « cartoon ») :
  * racines = vrais volumes (tubes effilés qui s'enroulent et se croisent dessus/dessous autour du canon),
    plus des rubans plats ; arête dorsale et sous-canon = profils arrondis sculptés ;
  * veines lumineuses fines INCRUSTÉES dans des rainures (avant : bandes posées dessus) ;
  * canon rond avec couronne chanfreinée et âme creuse, pontet arrondi (avant : octogones) ;
  * bagues or rose profilées et gravées (filigrane), sertis de la fenêtre des ailes, vis bombées ;
  * matériaux PBR : ivoire nacré fibré, acier noirci aux arêtes polies, or rose brossé gravé, ébène quadrillée ;
    occlusion ambiante cuite dans la couleur + carte de normales (Roblox : SurfaceAppearance NormalMap).

En direct (MCP) : exec dans le Blender ouvert du user -> scène « Gaia_v3 », collection « Sheriff_Gaia_v3 ».
Headless :  blender -b --factory-startup -P build_sheriff_gaia_v3.py -- <dossier_sortie>
  -> textures/GaiaV3_{Color,Metalness,Roughness,Normal}.png, Sheriff_Gaia_v3_Jeu.fbx, sheriff_gaia_v3.blend,
     rendus/gaia_v3_{34,viewmodel,ads}.png

Convention (comme les autres armes) : mètres, X = flanc gauche (vu en jeu), -Y = avant (canon), Z = haut.
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix

# ------------------------------------------------------------------ RÉGLAGES
COULEUR_CRISTAL = (1.0, 0.0, 0.012)
FORCE_CRISTAL = 2.2
TEX_RES = int(os.environ.get("TEX_RES", "1024"))
ZB_MAT = 0.060               # axe du canon (pour le veinage de l'ivoire, avant les cotes)

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = args[0] if args else r"C:\Users\User\Documents\SixShots\blender\gaia_v3"
TEX_DIR, REN_DIR = os.path.join(SORTIE, "textures"), os.path.join(SORTIE, "rendus")

EN_DIRECT = not bpy.app.background
if not EN_DIRECT:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (SORTIE, TEX_DIR, REN_DIR):
        os.makedirs(d, exist_ok=True)
    scene = bpy.context.scene
    COLL = scene.collection
    WIN = None
else:
    # scène à part dans le Blender du user : on ne touche à rien d'autre (et on n'enregistre jamais son fichier)
    scene = bpy.data.scenes.get("Gaia_v3") or bpy.data.scenes.new("Gaia_v3")
    WIN = bpy.context.window or bpy.context.window_manager.windows[0]
    WIN.scene = scene
    COLL = bpy.data.collections.get("Sheriff_Gaia_v3") or bpy.data.collections.new("Sheriff_Gaia_v3")
    if COLL.name not in scene.collection.children:
        scene.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    scene.render.engine = "CYCLES"
    for zone3d in WIN.screen.areas:
        if zone3d.type == "VIEW_3D":
            sp = zone3d.spaces.active
            sp.shading.type = "MATERIAL"
            sp.clip_start = 0.001
            r = sp.region_3d
            r.view_location = Vector((0, -0.09, 0.02))
            r.view_distance = 0.5
            r.view_rotation = Vector((0.50, -0.31, 0.16)).to_track_quat("Z", "Y")
VL = scene.view_layers[0]

def ctx(**kw):
    """contexte pour les opérateurs (en direct : la fenêtre du user, sur NOTRE scène)"""
    base = dict(scene=scene, view_layer=VL)
    if WIN:
        base["window"] = WIN
        base["screen"] = WIN.screen
    base.update(kw)
    return bpy.context.temp_override(**base)

def montrer(pause=0.02):
    if EN_DIRECT:
        try:
            with ctx():
                bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass

# =================================================================== MATÉRIAUX
def _nodes(m):
    if not m.node_tree:
        try:
            m.use_nodes = True
        except Exception:
            pass
    return m.node_tree.nodes, m.node_tree.links

def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

def mat_base(nom, rgb, metal, rough):
    m = bpy.data.materials.get(nom)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(nom)
    n, l = _nodes(m)
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m

class G:
    """petit constructeur de nœuds (évite 200 lignes de n.new / l.new)"""
    def __init__(self, m):
        self.n, self.l = _nodes(m)
        self.b = _bsdf(m)
    def lien(self, s, d):
        if isinstance(s, (int, float)):
            d.default_value = s
        elif isinstance(s, tuple):
            d.default_value = s
        else:
            self.l.new(s, d)
    def obj(self, echelle=(1, 1, 1)):
        tc = self.n.new("ShaderNodeTexCoord")
        mp = self.n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = echelle
        self.l.new(tc.outputs["Object"], mp.inputs["Vector"])
        return mp.outputs["Vector"]
    def bruit(self, vec, echelle, detail=4.0, rugo=0.55):
        nz = self.n.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = echelle
        nz.inputs["Detail"].default_value = detail
        nz.inputs["Roughness"].default_value = rugo
        self.l.new(vec, nz.inputs["Vector"])
        return nz.outputs["Fac"]
    def math(self, op, a, b=None, clamp=False):
        x = self.n.new("ShaderNodeMath")
        x.operation = op
        x.use_clamp = clamp
        self.lien(a, x.inputs[0])
        if b is not None:
            self.lien(b, x.inputs[1])
        return x.outputs[0]
    def plage(self, v, a, b, fmin=0.0, fmax=1.0):
        mr = self.n.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = fmin, fmax
        mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = a, b
        self.l.new(v, mr.inputs["Value"])
        return mr.outputs["Result"]
    def mix(self, fac, c1, c2):
        x = self.n.new("ShaderNodeMix")
        x.data_type = "RGBA"
        self.lien(fac, x.inputs["Factor"])
        self.lien(c1, x.inputs[6])
        self.lien(c2, x.inputs[7])
        return x.outputs[2]
    def melange_val(self, fac, a, b):
        x = self.n.new("ShaderNodeMix")
        x.data_type = "FLOAT"
        self.lien(fac, x.inputs["Factor"])
        self.lien(a, x.inputs[2])
        self.lien(b, x.inputs[3])
        return x.outputs[0]
    def ao(self, distance):
        a = self.n.new("ShaderNodeAmbientOcclusion")
        a.inputs["Distance"].default_value = distance
        a.samples = 16
        return a.outputs["AO"]
    def arete(self, rayon):
        """masque d'arête (0 à plat, ~1 sur les arêtes vives) : écart entre la normale biseautée et la vraie"""
        bv = self.n.new("ShaderNodeBevel")
        bv.inputs["Radius"].default_value = rayon
        bv.samples = 8
        geo = self.n.new("ShaderNodeNewGeometry")
        vm = self.n.new("ShaderNodeVectorMath"); vm.operation = "DOT_PRODUCT"
        self.l.new(bv.outputs["Normal"], vm.inputs[0]); self.l.new(geo.outputs["Normal"], vm.inputs[1])
        return self.plage(vm.outputs["Value"], 1.0, 0.0, 0.92, 1.0)
    def bosse(self, h, force, dist, normale=None):
        bp = self.n.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = force
        bp.inputs["Distance"].default_value = dist
        self.l.new(h, bp.inputs["Height"])
        if normale is not None:
            self.l.new(normale, bp.inputs["Normal"])
        return bp.outputs["Normal"]

def m_ivoire():
    """ivoire nacré sculpté : fibres fines dans le sens des racines, creux plus chauds (occlusion cuite)"""
    m = mat_base("GA3_Ivoire", (0.84, 0.80, 0.71), 0.0, 0.32)
    g = G(m); b = g.b
    sep = g.n.new("ShaderNodeSeparateXYZ"); g.l.new(g.obj(), sep.inputs["Vector"])
    crosse = g.plage(sep.outputs["Z"], 1.0, 0.0, -0.004, 0.012)          # 1 dans la crosse (fibres verticales)
    f_canon = g.bruit(g.obj((1500, 60, 1500)), 1.0, 6.0, 0.62)
    f_crosse = g.bruit(g.obj((1500, 1500, 60)), 1.0, 6.0, 0.62)
    fibres = g.melange_val(crosse, f_canon, f_crosse)
    ondes = g.bruit(g.obj(), 160.0, 3.0, 0.5)                            # légères ondulations de sculpture
    # veinage du bois sacré : lignes fines et ondulées, dans la longueur (canon : Y ; crosse : Z)
    def veinage(axe):
        # cernes de croissance : cylindres autour de l'axe du canon (Y) ou de la crosse (Z) -> sur toutes les faces,
        # les lignes courent dans le sens des racines, comme le fil d'un bois sculpté
        tc = g.n.new("ShaderNodeTexCoord")
        mp = g.n.new("ShaderNodeMapping")
        if axe == "Y":
            mp.inputs["Scale"].default_value = (1.0, 0.03, 1.0)
            mp.inputs["Location"].default_value = (0.0, 0.0, -ZB_MAT)
        else:
            mp.inputs["Scale"].default_value = (1.0, 1.0, 0.03)
            mp.inputs["Location"].default_value = (0.0, -0.055, 0.0)
        g.l.new(tc.outputs["Object"], mp.inputs["Vector"])
        wv = g.n.new("ShaderNodeTexWave")
        wv.wave_type = "RINGS"
        wv.inputs["Scale"].default_value = 125.0
        wv.inputs["Distortion"].default_value = 11.0
        wv.inputs["Detail"].default_value = 4.0
        wv.inputs["Detail Scale"].default_value = 1.2
        g.l.new(mp.outputs["Vector"], wv.inputs["Vector"])
        return wv.outputs["Fac"]
    grain = g.melange_val(crosse, veinage("Y"), veinage("Z"))
    ligne = g.math("MULTIPLY", g.plage(grain, 1.0, 0.0, 0.0, 0.10),                    # 1 dans une ligne de grain,
                   g.plage(g.bruit(g.obj((90, 18, 90)), 1.0, 2.0), 0.15, 1.0, 0.35, 0.65))   # plus ou moins marquée
    # ivoire CHAUD (pas un blanc plastique) : ~ sRGB 0.80-0.86, creux nettement patinés, arêtes polies plus claires
    c = g.mix(g.plage(fibres, 0.0, 1.0, 0.35, 0.68), (0.665, 0.620, 0.525, 1), (0.775, 0.730, 0.635, 1))
    c = g.mix(g.math("MULTIPLY", ligne, 0.22), c, (0.50, 0.44, 0.34, 1))
    occ = g.ao(0.0065)
    c = g.mix(g.plage(occ, 1.0, 0.0, 0.22, 1.0), c, (0.20, 0.145, 0.095, 1))   # creux : ivoire patiné
    c = g.mix(g.math("MULTIPLY", g.arete(0.0007), 0.40), c, (0.88, 0.85, 0.78, 1))  # arêtes polies plus claires
    g.l.new(c, b.inputs["Base Color"])
    g.l.new(g.plage(fibres, 0.26, 0.40, 0.3, 0.7), b.inputs["Roughness"])
    h = g.math("ADD", g.math("ADD", g.math("MULTIPLY", fibres, 0.5), g.math("MULTIPLY", ondes, 0.5)), g.math("MULTIPLY", ligne, -0.4))
    nrm = g.bosse(h, 0.35, 0.00025)
    g.l.new(nrm, b.inputs["Normal"])
    if "Coat Weight" in b.inputs:                     # (rendus Blender seulement : Roblox n'a pas de vernis)
        b.inputs["Coat Weight"].default_value = 0.25
        b.inputs["Coat Roughness"].default_value = 0.2
    return m

def m_acier():
    """acier noirci (bleui) : brossé dans la longueur, arêtes polies qui accrochent la lumière"""
    m = mat_base("GA3_Acier", (0.030, 0.032, 0.037), 0.92, 0.32)
    g = G(m); b = g.b
    brosse = g.bruit(g.obj((900, 12, 900)), 1.3, 5.0, 0.6)
    ar = g.arete(0.0006)
    occ = g.ao(0.004)
    c = g.mix(g.plage(brosse, 0.0, 1.0, 0.3, 0.7), (0.026, 0.028, 0.033, 1), (0.046, 0.049, 0.056, 1))
    c = g.mix(g.math("MULTIPLY", ar, 0.85), c, (0.30, 0.31, 0.33, 1))
    c = g.mix(g.plage(occ, 1.0, 0.0, 0.4, 1.0), c, (0.010, 0.010, 0.012, 1))
    g.l.new(c, b.inputs["Base Color"])
    rough = g.plage(brosse, 0.27, 0.40, 0.3, 0.7)
    g.l.new(g.melange_val(ar, rough, 0.16), b.inputs["Roughness"])
    g.l.new(g.bosse(g.bruit(g.obj((2600, 30, 2600)), 1.0, 3.0), 0.05, 0.0001), b.inputs["Normal"])
    return m

def m_or_rose():
    """or rose brossé, gravé d'un filigrane fin (creux sombres et mats), arêtes brillantes"""
    m = mat_base("GA3_OrRose", (0.90, 0.62, 0.50), 1.0, 0.22)
    g = G(m); b = g.b
    brosse = g.bruit(g.obj((520, 8, 520)), 1.4, 4.0)
    wv = g.n.new("ShaderNodeTexWave")                                    # guilloché : lignes fines ondulées
    wv.wave_type = "RINGS"
    wv.inputs["Scale"].default_value = 900.0
    wv.inputs["Distortion"].default_value = 2.5
    wv.inputs["Detail"].default_value = 1.0
    g.l.new(g.obj(), wv.inputs["Vector"])
    trait = g.plage(wv.outputs["Fac"], 1.0, 0.0, 0.0, 0.22)             # 1 dans le trait gravé
    c = g.mix(g.plage(brosse, 0.0, 1.0, 0.3, 0.7), (0.84, 0.56, 0.45, 1), (0.93, 0.67, 0.55, 1))
    c = g.mix(g.math("MULTIPLY", trait, 0.35), c, (0.55, 0.33, 0.25, 1))
    c = g.mix(g.plage(g.ao(0.003), 1.0, 0.0, 0.4, 1.0), c, (0.25, 0.14, 0.10, 1))
    g.l.new(c, b.inputs["Base Color"])
    rough = g.melange_val(g.math("MULTIPLY", trait, 0.6), g.plage(brosse, 0.18, 0.28, 0.3, 0.7), 0.42)
    g.l.new(g.melange_val(g.arete(0.0005), rough, 0.12), b.inputs["Roughness"])
    g.l.new(g.bosse(g.math("SUBTRACT", 1.0, trait), 0.18, 0.00008), b.inputs["Normal"])
    return m

def m_grip():
    """ébène noire quadrillée (losanges de 2,2 mm en relief) — le côté sombre de la crosse"""
    m = mat_base("GA3_Grip", (0.030, 0.026, 0.024), 0.0, 0.66)
    g = G(m); b = g.b
    k = 1 / 0.0022
    sep = g.n.new("ShaderNodeSeparateXYZ"); g.l.new(g.obj(), sep.inputs["Vector"])
    xy = g.math("ADD", sep.outputs["X"], sep.outputs["Y"])
    u = g.math("MULTIPLY", g.math("ADD", xy, sep.outputs["Z"]), k)
    w = g.math("MULTIPLY", g.math("SUBTRACT", xy, sep.outputs["Z"]), k)
    du = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", u), 0.5))
    dw = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", w), 0.5))
    h = g.math("SUBTRACT", 0.5, g.math("MAXIMUM", du, dw))              # pointes de losange = 0.5
    grain = g.bruit(g.obj((60, 60, 2200)), 1.0, 5.0)
    c = g.mix(g.plage(grain, 0.0, 1.0, 0.35, 0.65), (0.020, 0.017, 0.016, 1), (0.045, 0.038, 0.033, 1))
    c = g.mix(g.plage(h, 0.0, 1.0, 0.0, 0.25), (0.008, 0.007, 0.007, 1), c)
    c = g.mix(g.plage(g.ao(0.004), 1.0, 0.0, 0.4, 1.0), c, (0.004, 0.004, 0.004, 1))
    g.l.new(c, b.inputs["Base Color"])
    g.l.new(g.plage(h, 0.82, 0.55, 0.0, 0.3), b.inputs["Roughness"])
    g.l.new(g.bosse(h, 0.9, 0.0005), b.inputs["Normal"])
    return m

def m_cristal():
    m = mat_base("GA3_Cristal", tuple(c * 0.55 for c in COULEUR_CRISTAL), 0.0, 0.08)
    b = _bsdf(m)
    b.inputs["Emission Color"].default_value = (*COULEUR_CRISTAL, 1)
    b.inputs["Emission Strength"].default_value = FORCE_CRISTAL
    m.diffuse_color = (*COULEUR_CRISTAL, 1)
    return m

MAT = {"Ivoire": m_ivoire(), "Acier": m_acier(), "OrRose": m_or_rose(), "Grip": m_grip(),
       "Cristal": m_cristal(), "Repere": mat_base("GA3_Repere", (1, 0, 1), 0, 1)}
TEX_MATS = ("Ivoire", "Acier", "OrRose", "Grip")

# =================================================================== GÉOMÉTRIE : outils
PIECES = []

def lier(o):
    COLL.objects.link(o)
    return o

def obj_bm(nom, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    return lier(bpy.data.objects.new(nom, me))

def bm_prisme(bm, pts, a0, a1, axe="X"):
    def P(u, v, w):
        if axe == "X": return (w, u, v)
        if axe == "Y": return (u, w, v)
        return (u, v, w)
    vs0 = [bm.verts.new(P(u, v, a0)) for (u, v) in pts]
    vs1 = [bm.verts.new(P(u, v, a1)) for (u, v) in pts]
    bm.faces.new(vs0)
    bm.faces.new(list(reversed(vs1)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))
    return vs0 + vs1

def bm_boite(bm, mini, maxi):
    c = [(mini[i] + maxi[i]) / 2 for i in range(3)]
    t = [maxi[i] - mini[i] for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))

def bm_cyl(bm, r, a0, a1, c2, seg=16, axe="Y"):
    L = abs(a1 - a0)
    if axe == "Y":
        M = Matrix.Translation((c2[0], (a0 + a1) / 2, c2[1])) @ Matrix.Rotation(math.pi / 2, 4, "X")
    else:
        M = Matrix.Translation(((a0 + a1) / 2, c2[0], c2[1])) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=L, matrix=M)

def bm_revolution(bm, profil, seg=24, centre=None, axe="Y", dephase=0.0):
    """profil FERMÉ [(a, r)] (a le long de l'axe, r = rayon) tourné autour de l'axe -> anneau / tube plein"""
    cx, cz = centre if centre else (0.0, ZB)
    anneaux = []
    for k in range(seg):
        t = 2 * math.pi * (k + dephase) / seg
        s, c = math.sin(t), math.cos(t)
        if axe == "Y":
            anneaux.append([bm.verts.new((cx + r * s, a, cz + r * c)) for a, r in profil])
        else:   # axe X, centre = (y, z)
            anneaux.append([bm.verts.new((a, cx + r * s, cz + r * c)) for a, r in profil])
    n = len(profil)
    for k in range(seg):
        A, B = anneaux[k], anneaux[(k + 1) % seg]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((A[i], A[j], B[j], B[i]))

def bm_gemme(bm, anneaux, centre, n=8, axe=Vector((0, 1, 0)), rot0=0.0, ecrase=1.0):
    q = Vector((0, 1, 0)).rotation_difference(axe.normalized())
    rings = []
    for t, rr, dec in anneaux:
        if rr == 0:
            rings.append([bm.verts.new(Vector(centre) + q @ Vector((0, t, 0)))])
        else:
            ring = []
            for k in range(n):
                a = rot0 + 2 * math.pi * (k + dec) / n
                ring.append(bm.verts.new(Vector(centre) + q @ Vector((rr * math.sin(a), t, rr * math.cos(a) * ecrase))))
            rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(n): bm.faces.new((a[0], b[(k + 1) % n], b[k]))
        elif len(b) == 1:
            for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[0]))
        else:
            for k in range(n):
                k1 = (k + 1) % n
                bm.faces.new((a[k], a[k1], b[k1]))
                bm.faces.new((a[k], b[k1], b[k]))

def bm_cristal(bm, anneaux, centre, n=6, rot=0.0, axe=Vector((0, 1, 0))):
    q = Vector((0, 1, 0)).rotation_difference(axe.normalized())
    rings = []
    for t, r in anneaux:
        if r == 0:
            rings.append([bm.verts.new(Vector(centre) + q @ Vector((0, t, 0)))])
        else:
            rings.append([bm.verts.new(Vector(centre) + q @ Vector((r * math.sin(rot + 2 * math.pi * k / n), t,
                                                                     r * math.cos(rot + 2 * math.pi * k / n))))
                          for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1:
            for k in range(n): bm.faces.new((a[0], b[(k + 1) % n], b[k]))
        elif len(b) == 1:
            for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[0]))
        else:
            for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))

def bm_tube(bm, chemin, rayon, n=8, aplat=1.0, pointe=False, haut=None, ferme=False, rot=0.0):
    """tube le long d'un chemin 3D. rayon = nombre ou fonction(s) (s de 0 à 1). haut(p) = direction « vers
    l'extérieur » de la section (aplat < 1 écrase la section dans cette direction : racine posée sur une surface).
    pointe = finit en pointe ; ferme = boucle (pas de bouchons)."""
    pts = [Vector(p) for p in chemin]
    N = len(pts)
    rings = []
    for i, p in enumerate(pts):
        s = i / (N - 1)
        if ferme:
            a, b = pts[(i - 1) % N], pts[(i + 1) % N]
        else:
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, N - 1)]
        t = (b - a).normalized()
        h = Vector(haut(p)) if haut else Vector((0, 0, 1))
        if abs(h.normalized().dot(t)) > 0.98:
            h = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 0, 1))
        cote = t.cross(h).normalized()
        h = cote.cross(t).normalized()
        r = rayon(s) if callable(rayon) else rayon
        if pointe and i == N - 1 and not ferme:
            rings.append([bm.verts.new(p)])
            continue
        rings.append([bm.verts.new(p + cote * (r * math.cos(rot + 2 * math.pi * k / n))
                                   + h * (r * aplat * math.sin(rot + 2 * math.pi * k / n))) for k in range(n)])
    paires = list(zip(rings, rings[1:]))
    if ferme:
        paires.append((rings[-1], rings[0]))
    for A, B in paires:
        if len(B) == 1:
            for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], B[0]))
        else:
            for k in range(n): bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    if not ferme:
        bm.faces.new(list(reversed(rings[0])))
        if len(rings[-1]) > 1:
            bm.faces.new(rings[-1])

def bm_loft(bm, sections):
    """sections = listes de points 3D (même nombre, boucles fermées) -> volume bouché aux deux bouts"""
    rings = [[bm.verts.new(p) for p in sec] for sec in sections]
    n = len(rings[0])
    for A, B in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])

def bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(tuple((1 - t) ** 3 * Vector(p0) + 3 * (1 - t) ** 2 * t * Vector(p1)
                         + 3 * (1 - t) * t * t * Vector(p2) + t ** 3 * Vector(p3)))
    return out

def spline(pts, par_segment=4, ferme=False):
    """Catmull-Rom : courbe douce qui passe par les points (contours « sculptés » au lieu de polygones)"""
    P = [Vector(p) for p in pts]
    n = len(P)
    out = []
    nseg = n if ferme else n - 1
    for i in range(nseg):
        p0 = P[(i - 1) % n] if ferme else P[max(i - 1, 0)]
        p1, p2 = P[i], P[(i + 1) % n]
        p3 = P[(i + 2) % n] if ferme else P[min(i + 2, n - 1)]
        for k in range(par_segment):
            t = k / par_segment
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
    if not ferme:
        out.append(tuple(P[-1]))
    return out

def ruban(chemin, w0, w1, pointe=False):
    n = len(chemin)
    gauche, droite = [], []
    for i, p in enumerate(chemin):
        a = Vector(chemin[max(i - 1, 0)]); b = Vector(chemin[min(i + 1, n - 1)])
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x))
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        if pointe and i == n - 1:
            gauche.append(tuple(p)); continue
        gauche.append(tuple(Vector(p) + nn * w))
        droite.append(tuple(Vector(p) - nn * w))
    return gauche + list(reversed(droite))

def piece(nom, construire, groupe, mat, biseau=0.0008, segs=1, angle=30, lisse=True):
    bm = bmesh.new()
    construire(bm)
    o = obj_bm(nom, bm)
    o.data.materials.append(MAT[mat])
    for p in o.data.polygons:
        p.use_smooth = lisse
    o["biseau"] = (biseau, segs, angle)
    o["coupes"] = []
    PIECES.append((o, groupe))
    montrer()
    return o

COUPEURS = []
def couper(o, construire):
    """creuse o (rainure, fenêtre…) : le coupeur prend le matériau de la cible (sinon slot vide au bake)"""
    bm = bmesh.new()
    construire(bm)
    c = obj_bm(o.name + "_coupe", bm)
    c.data.materials.append(o.data.materials[0])
    c.display_type = "WIRE"
    c.hide_render = True
    if EN_DIRECT:
        c.hide_set(True)
    COUPEURS.append(c)
    o["coupes"] = list(o["coupes"]) + [c.name]

# =================================================================== COTES (mètres) — IDENTIQUES à la v2
ZB = 0.060                   # axe du canon
YC, ZC = -0.019, 0.052       # centre de la chambre / du cœur
Y_BOUCHE = -0.236
TOP = 0.080
DEMI_C = 0.0115              # demi-épaisseur du châssis
PRISE = Vector((0, 0.028, -0.014))
AXE_CHIEN = Vector((0, 0.021, 0.041))
AXE_DETENTE = Vector((0, -0.0075, 0.0115))
VISEE_Z = 0.0925
CHARN_X, CHARN_Z = 0.0165, 0.0775
YH0, YH1 = 0.008, 0.0215
RB = 0.0086                  # rayon du canon (rond)
R_AME = 0.0042               # âme (trou)

def radial(p):
    """direction du canon vers ce point (sert à poser les racines à plat sur le canon)"""
    d = Vector((p[0], 0, p[2] - ZB))
    return d.normalized() if d.length > 1e-6 else Vector((0, 0, 1))

def sur_canon(y, theta_deg, rr):
    t = math.radians(theta_deg)
    return (rr * math.sin(t), y, ZB + rr * math.cos(t))

# ------------------------------------------------------------------ 1) squelette d'acier noirci
chassis = piece("Chassis", lambda bm: bm_prisme(bm, [
    (0.022, TOP), (-0.054, TOP), (-0.060, 0.072), (-0.060, 0.016), (-0.048, 0.010), (0.004, 0.010),
    (0.014, 0.006), (0.032, 0.018), (0.044, 0.040), (0.043, 0.062), (0.034, 0.076)], -DEMI_C, DEMI_C),
    "Handle_Frame", "Acier", biseau=0.0007, segs=1, angle=30)
couper(chassis, lambda bm: (
    bm_boite(bm, (-0.03, -0.046, 0.028), (0.03, 0.008, 0.076)),        # chambre ouverte (le cœur flotte dedans)
    bm_boite(bm, (-0.0048, 0.012, 0.046), (0.0048, 0.052, 0.095)),     # fente du chien
))
# canon rond creux : couronne chanfreinée + âme qu'on voit à la bouche
piece("Canon", lambda bm: bm_revolution(bm, [
    (-0.044, R_AME), (-0.044, RB), (-0.2290, RB), (Y_BOUCHE, RB - 0.0011), (Y_BOUCHE, R_AME + 0.0009),
    (Y_BOUCHE + 0.0012, R_AME)], seg=20), "Handle_Frame", "Acier", biseau=0.0004, segs=1, angle=40)
# pontet arrondi (avant : octogone)
GARDE = spline([(-0.0385, 0.0118), (-0.0428, -0.0035), (-0.0345, -0.0218), (-0.0120, -0.0252),
                (0.0060, -0.0182), (0.0128, 0.0030), (0.0085, 0.0105)], 3)
piece("Pontet", lambda bm: bm_prisme(bm, ruban(GARDE, 0.0046, 0.0040), -0.0029, 0.0029),
      "Handle_Frame", "Acier", biseau=0.0010, segs=2, angle=30)

# ------------------------------------------------------------------ 2) crosse : ébène quadrillée (même contour)
GRIP = spline([
    (0.008, 0.010), (0.016, -0.014), (0.023, -0.022), (0.021, -0.034), (0.027, -0.046), (0.031, -0.052),
    (0.029, -0.064), (0.034, -0.076), (0.037, -0.082), (0.035, -0.094), (0.036, -0.103),
    (0.046, -0.110), (0.064, -0.109), (0.076, -0.102), (0.077, -0.080), (0.068, -0.040),
    (0.058, -0.004), (0.050, 0.026), (0.044, 0.040), (0.030, 0.018)], 2, ferme=True)
piece("Grip", lambda bm: bm_prisme(bm, GRIP, -0.0175, 0.0175), "Handle_Frame", "Grip", biseau=0.0058, segs=2, angle=25)

# ------------------------------------------------------------------ 3) racines ivoire sculptées
IV = dict(biseau=0.0016, segs=2, angle=28)
# arête dorsale : profil arrondi qui pousse SUR le canon (de la hausse au guidon)
DOS = bez((0.018, 0.0828), (-0.040, 0.0850), (-0.130, 0.0775), (-0.232, 0.0745), 13)
def section_dos(y, ztop, hw, zbas, n=8):
    pts = [(hw, zbas)]
    for k in range(n + 1):
        a = math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        x = hw * math.copysign(abs(c) ** 0.55, c)
        z = (ztop - 0.0045) + 0.0045 * (abs(s) ** 0.55)
        pts.append((x, z))
    pts.append((-hw, zbas))
    return [Vector((x, y, z)) for x, z in pts]
def dos(bm):
    secs = []
    for i, (y, zc) in enumerate(DOS):
        s = i / (len(DOS) - 1)
        hw = 0.0047 - 0.0011 * s
        ztop = zc + 0.0041 - 0.0010 * s
        secs.append(section_dos(y, ztop, hw, ZB + 0.004))
    bm_loft(bm, secs)
racine_dos = piece("RacineDos", dos, "Handle_Frame", "Ivoire", biseau=0.0005, segs=1, angle=50)

# racines du canon : 2 par flanc, elles s'enroulent et se croisent (dessus puis dessous) jusqu'à la bouche
Y_R0, Y_R1 = -0.060, -0.2262
def theta_A(s): return 52 + 58 * math.sin(math.pi * s) - 6 * s
def theta_B(s): return 126 - 56 * math.sin(math.pi * s) + 4 * s
def rayon_A(s): return 0.0053 * (1 - s) + 0.0026 * s + 0.0005 * math.sin(math.pi * s * 3) ** 2
def rayon_B(s): return 0.0060 * (1 - s) + 0.0028 * s + 0.0005 * math.sin(math.pi * s * 2.5 + 1) ** 2
CROIS = []
_prev = None
for i in range(201):
    s = i / 200
    d = theta_A(s) - theta_B(s)
    if _prev is not None and (d > 0) != (_prev > 0):
        CROIS.append(s)
    _prev = d
def bosse_crois(s, k):
    """au k-ième croisement, la racine qui passe dessus s'écarte un peu du canon"""
    return 0.0019 * math.exp(-((s - CROIS[k]) / 0.07) ** 2) if k < len(CROIS) else 0.0
APLAT = 0.60
def chemin_racine(theta, rayon, dessus_k, sx, n=20, s0=0.0, s1=1.0):
    out = []
    for i in range(n):
        s = s0 + (s1 - s0) * i / (n - 1)
        rr = RB + 0.35 * rayon(s) + sum(bosse_crois(s, k) for k in dessus_k)
        y = Y_R0 + (Y_R1 - Y_R0) * s
        x, yy, z = sur_canon(y, theta(s), rr)
        out.append((sx * x, yy, z))
    return out
RACINES = {}
for sx in (1, -1):
    RACINES[("A", sx)] = chemin_racine(theta_A, rayon_A, (0,), sx)
    RACINES[("B", sx)] = chemin_racine(theta_B, rayon_B, (1,), sx)
    piece("RacineA", lambda bm, sx=sx: bm_tube(bm, RACINES[("A", sx)], rayon_A, n=7, aplat=APLAT, haut=radial),
          "Handle_Frame", "Ivoire", biseau=0.0)
    piece("RacineB", lambda bm, sx=sx: bm_tube(bm, RACINES[("B", sx)], rayon_B, n=7, aplat=APLAT, haut=radial),
          "Handle_Frame", "Ivoire", biseau=0.0)
    # vrilles : petites racines en pointe qui partent des grosses et serrent le canon
    for (th, y0, dth, dy, r0) in ((theta_A(0.55), Y_R0 + (Y_R1 - Y_R0) * 0.55, 40, -0.030, 0.0017),
                                  (theta_B(0.42), Y_R0 + (Y_R1 - Y_R0) * 0.42, -38, -0.028, 0.0016)):
        ch = []
        for i in range(8):
            u = i / 7
            x, y, z = sur_canon(y0 + dy * u, th + dth * (u ** 0.8), RB + 0.0004)
            ch.append((sx * x, y, z))
        piece("Vrille", lambda bm, ch=ch, r0=r0: bm_tube(bm, ch, lambda s, r0=r0: r0 * (1 - s) ** 0.7 + 0.0002, n=6,
              aplat=0.7, haut=radial, pointe=True), "Handle_Frame", "Ivoire", biseau=0.0)

# sous-canon sculpté (profil arrondi qui pend sous le canon, nez effilé)
LUG = bez((-0.058, 0.0410), (-0.110, 0.0400), (-0.170, 0.0440), (-0.222, 0.0490), 12)
def section_lug(y, zbas, hw, ztop, n=8):
    pts = [(-hw, ztop)]
    for k in range(n + 1):
        a = math.pi + math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        x = hw * math.copysign(abs(c) ** 0.6, c)
        z = (zbas + 0.0055) + 0.0055 * math.copysign(abs(s) ** 0.6, s)
        pts.append((x, z))
    pts.append((hw, ztop))
    return [Vector((x, y, z)) for x, z in pts]
def lug(bm):
    secs = []
    for i, (y, zc) in enumerate(LUG):
        s = i / (len(LUG) - 1)
        hw = 0.0064 - 0.0016 * s
        nez = 1 - 0.55 * max(0.0, (s - 0.82) / 0.18) ** 1.5      # le bout s'arrondit
        zb = zc - (0.0100 - 0.0050 * s) * nez
        secs.append(section_lug(y, zb, hw * (0.75 + 0.25 * nez), ZB - 0.004))
    bm_loft(bm, secs)
racine_sous = piece("RacineSous", lug, "Handle_Frame", "Ivoire", biseau=0.0005, segs=1, angle=50)

# coques ivoire autour de la chambre (bords en coussin, contours adoucis)
COQ_AR = spline([(0.008, 0.0800), (0.024, 0.0830), (0.040, 0.0660), (0.046, 0.0400), (0.034, 0.0170),
                 (0.016, 0.0100), (0.008, 0.0260)], 2, ferme=True)
COQ_AV = spline([(-0.046, 0.0800), (-0.060, 0.0790), (-0.071, 0.0640), (-0.069, 0.0400), (-0.060, 0.0240),
                 (-0.046, 0.0280)], 2, ferme=True)
X_COQ = 0.0158
COQUES = []
for s in (1, -1):
    x0, x1 = sorted((s * (DEMI_C - 0.0005), s * X_COQ))
    COQUES.append((s, piece("CoqueArriere", lambda bm, a=x0, b=x1: bm_prisme(bm, COQ_AR, a, b), "Handle_Frame", "Ivoire", **IV),
                   piece("CoqueAvant", lambda bm, a=x0, b=x1: bm_prisme(bm, COQ_AV, a, b), "Handle_Frame", "Ivoire", **IV)))
# racine du dos de la crosse + vrilles en relief sur les flancs de la crosse
DOS_CROSSE = spline([(0.044, 0.042), (0.051, 0.024), (0.059, -0.004), (0.069, -0.040), (0.077, -0.080), (0.0765, -0.100)], 2)
piece("RacineCrosse", lambda bm: bm_prisme(bm, ruban(DOS_CROSSE, 0.0085, 0.0100), -0.0190, 0.0190),
      "Handle_Frame", "Ivoire", biseau=0.0040, segs=2, angle=30)
VRILLE = bez((0.046, 0.012), (0.036, -0.030), (0.046, -0.070), (0.062, -0.096), 12)
X_GRIP = 0.0175
def r_vrille(s): return 0.0027 * (1 - s) ** 0.8 + 0.0002
VRILLES_CROSSE = {}
for s in (1, -1):
    ch = [(s * (X_GRIP + 0.0003), y, z) for (y, z) in VRILLE]
    VRILLES_CROSSE[s] = ch
    piece("VrilleCrosse", lambda bm, ch=ch, s=s: bm_tube(bm, ch, r_vrille, n=6, aplat=0.5,
          haut=lambda p, s=s: (s, 0, 0), pointe=True), "Handle_Frame", "Ivoire", biseau=0.0)

# griffes de la cage du cœur : tubes effilés en arc (avant : rubans plats)
def griffe_chemin(angle_deg, depuis_avant):
    ch = [(-0.050, 0.0170), (-0.035, 0.0190), (-0.019, 0.0200), (-0.004, 0.0186), (0.004, 0.0172)]
    if not depuis_avant:
        ch = [(-(y - YC) + YC, r) for (y, r) in ch]
    a = math.radians(angle_deg)
    return [(r * math.sin(a), y, ZC + r * math.cos(a)) for (y, r) in spline(ch, 2)]
GRIFFES = [(30, True), (330, True), (150, False), (210, False)]
for a, av in GRIFFES:
    piece("Griffe", lambda bm, a=a, av=av: bm_tube(bm, griffe_chemin(a, av), lambda s: 0.0019 * (1 - s) ** 0.75 + 0.00015,
          n=6, aplat=0.8, pointe=True, haut=lambda p: (p[0], 0, p[2] - ZC)), "Handle_Frame", "Ivoire", biseau=0.0)

# ------------------------------------------------------------------ 4) or rose : bagues gravées, sertis, capot
def rayon_racines_max(y):
    s = (y - Y_R0) / (Y_R1 - Y_R0)
    if s < 0 or s > 1:
        return RB
    return RB + 0.35 * max(rayon_A(s), rayon_B(s)) + APLAT * max(rayon_A(s), rayon_B(s)) + 0.0019
def interp(courbe, y):
    """z de la courbe (y décroissant) à cet y, et la fraction s le long de la courbe"""
    for i in range(len(courbe) - 1):
        (y0, z0), (y1, z1) = courbe[i], courbe[i + 1]
        if y1 <= y <= y0:
            u = (y0 - y) / (y0 - y1)
            return z0 + (z1 - z0) * u, (i + u) / (len(courbe) - 1)
    return None, None
def contour_bande(y, n=24):
    """bande d'or ovale qui ceinture TOUT le canon à cet y (racines + arête dorsale + sous-canon)"""
    zd, sd = interp(DOS, y)
    ztop = zd + 0.0041 - 0.0010 * sd + 0.0009
    zl, sl = interp(LUG, y)
    if zl is not None:
        nez = 1 - 0.55 * max(0.0, (sl - 0.82) / 0.18) ** 1.5
        zbot = zl - (0.0100 - 0.0050 * sl) * nez - 0.0009
    else:
        zbot = ZB - RB - 0.0016
    W = rayon_racines_max(y) * 0.97 + 0.0006
    zc, H = (ztop + zbot) / 2, (ztop - zbot) / 2
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        pts.append((W * math.copysign(abs(c) ** 0.72, c), y, zc + H * math.copysign(abs(s) ** 0.72, s)))
    return pts, zc
def bande(bm, y, w, ep):
    """cerclage : profil plat aux bords chanfreinés, balayé le long du contour ovale (boucle fermée)"""
    pts, zc = contour_bande(y, n=22)
    prof = [(-w, -0.0005), (-w, ep * 0.6), (-w * 0.62, ep), (w * 0.62, ep), (w, ep * 0.6), (w, -0.0005)]
    rings = []
    for p in pts:
        nrm = Vector((p[0], 0, p[2] - zc)).normalized()
        rings.append([bm.verts.new(Vector(p) + Vector((0, dy, 0)) + nrm * dn) for (dy, dn) in prof])
    n, m = len(rings), len(prof)
    for i in range(n):
        A, B = rings[i], rings[(i + 1) % n]
        for k in range(m):
            k1 = (k + 1) % m
            bm.faces.new((A[k], B[k], B[k1], A[k1]))
piece("BandeJoint", lambda bm: bande(bm, -0.0742, 0.0024, 0.0011), "Handle_Frame", "OrRose", biseau=0.0)
piece("BandeMilieu", lambda bm: bande(bm, -0.1480, 0.0016, 0.0009), "Handle_Frame", "OrRose", biseau=0.0)
piece("BandeBouche", lambda bm: bande(bm, -0.2118, 0.0021, 0.0010), "Handle_Frame", "OrRose", biseau=0.0)
for s in (1, -1):
    for (y0, y1) in ((0.0090, 0.0125), (-0.0570, -0.0530)):
        piece("AxeAile", lambda bm, s=s, y0=y0, y1=y1: bm_cyl(bm, 0.0024, y0, y1, (s * CHARN_X, CHARN_Z), seg=8),
              "Handle_Frame", "OrRose", biseau=0.0003, segs=1, angle=40)
piece("CapotCrosse", lambda bm: bm_prisme(bm, spline([
    (0.033, -0.104), (0.046, -0.1125), (0.064, -0.1115), (0.078, -0.104), (0.0785, -0.100),
    (0.064, -0.106), (0.046, -0.107), (0.034, -0.100)], 2, ferme=True), -0.0170, 0.0170), "Handle_Frame", "OrRose",
    biseau=0.0008, segs=2, angle=30)
# filet d'or le long du bas du châssis (des deux côtés)
for s in (1, -1):
    x0, x1 = sorted((s * (DEMI_C - 0.0002), s * (DEMI_C + 0.0005)))
    piece("FiletOr", lambda bm, a=x0, b=x1: bm_prisme(bm, ruban([(0.006, 0.0128), (-0.020, 0.0128), (-0.047, 0.0128),
          (-0.057, 0.0185)], 0.0011, 0.0011), a, b), "Handle_Frame", "OrRose", biseau=0.0002, segs=1)
# embase or rose du guidon
piece("EmbaseGuidon", lambda bm: bm_prisme(bm, [(-0.2200, 0.0752), (-0.2312, 0.0752), (-0.2305, 0.0790), (-0.2207, 0.0790)],
      -0.0021, 0.0021), "Handle_Frame", "OrRose", biseau=0.0004, segs=1)

# ------------------------------------------------------------------ 5) viseurs (comme la v2 : visée testée)
for s in (1, -1):
    x0, x1 = sorted((s * 0.0022, s * 0.0056))
    piece("PointeHausse", lambda bm, a=x0, b=x1: bm_prisme(bm, [
        (YH0, 0.0845), (YH1, 0.0845), (YH1 - 0.0015, VISEE_Z), (YH0 + 0.004, VISEE_Z + 0.0028)], a, b),
        "Handle_Frame", "Ivoire", biseau=0.0005, segs=2)
piece("Repere", lambda bm: bm_boite(bm, (-0.0009, YH1 - 0.0010, 0.0852), (0.0009, YH1 + 0.0003, 0.0870)),
      "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
piece("GuidonCristal", lambda bm: bm_prisme(bm, [(-0.2215, 0.0785), (-0.2300, 0.0785), (-0.2285, VISEE_Z - 0.002),
      (-0.2255, VISEE_Z), (-0.2228, VISEE_Z - 0.002)], -0.0011, 0.0011), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)

# ------------------------------------------------------------------ 6) veines lumineuses INCRUSTÉES
R_RAINURE, R_VEINE = 0.00075, 0.00052
def effile(r0):
    """veine qui naît et meurt en pointe (pas une bande de course de bout en bout)"""
    return lambda s: r0 * max(0.18, math.sin(math.pi * s)) ** 0.55
def veine(nom, chemin, groupe="Neon_Veines", r=R_VEINE, n=6, haut=None):
    piece(nom, lambda bm: bm_tube(bm, chemin, r, n=n, haut=haut), groupe, "Cristal", biseau=0.0, lisse=True)
def rainure(cible, chemin, r=R_RAINURE, haut=None):
    couper(cible, lambda bm: bm_tube(bm, chemin, r, n=5, haut=haut))

# sur la crête des racines du canon (posées dessus, à moitié noyées : un fil de rubis dans l'ivoire)
for (nom, rayon), sxs in ((("A", rayon_A), (1, -1)), (("B", rayon_B), (1, -1))):
    for sx in sxs:
        theta = theta_A if nom == "A" else theta_B
        ch = []
        for i in range(22):
            s = 0.06 + 0.84 * i / 21
            rr = RB + 0.35 * rayon(s) + APLAT * rayon(s) - 0.00025 + sum(bosse_crois(s, k) for k in ((0,) if nom == "A" else (1,)))
            x, y, z = sur_canon(Y_R0 + (Y_R1 - Y_R0) * s, theta(s), rr)
            ch.append((sx * x, y, z))
        veine("VeineRacine", ch, r=effile(R_VEINE), haut=radial)
# flancs de l'arête dorsale et du sous-canon : rainure + veine ONDULÉES, en deux tronçons qui naissent et meurent
# en pointe (avant : un trait droit sur toute la longueur = « bande de course »)
def flanc_dos(sx, s0, s1, decal=0.0, n=10, phase=0.0):
    out = []
    for i in range(n):
        s = s0 + (s1 - s0) * i / (n - 1)
        y = DOS[0][0] + (DOS[-1][0] - DOS[0][0]) * s
        zc, _ = interp(DOS, y)
        hw = 0.0047 - 0.0011 * s
        onde = 0.0011 * math.sin(2 * math.pi * (y / 0.042) + phase)
        out.append((sx * (hw + decal), y, zc + 0.0004 + onde))
    return out
def flanc_lug(sx, s0, s1, decal=0.0, n=9, phase=0.0):
    out = []
    for i in range(n):
        s = s0 + (s1 - s0) * i / (n - 1)
        y = LUG[0][0] + (LUG[-1][0] - LUG[0][0]) * s
        zc, _ = interp(LUG, y)
        hw = 0.0064 - 0.0016 * s
        onde = 0.0012 * math.sin(2 * math.pi * (y / 0.038) + phase)
        out.append((sx * (hw + decal), y, zc + 0.0002 + onde))
    return out
for sx in (1, -1):
    for (s0, s1, ph) in ((0.30, 0.62, 0.0), (0.58, 0.94, 2.1)):
        rainure(racine_dos, flanc_dos(sx, s0, s1, phase=ph), r=effile(R_RAINURE), haut=lambda p: (1, 0, 0))
        veine("VeineDos", flanc_dos(sx, s0, s1, -0.0003, phase=ph), r=effile(R_VEINE), haut=lambda p: (1, 0, 0))
    for (s0, s1, ph) in ((0.06, 0.50, 1.0), (0.44, 0.86, 3.0)):
        rainure(racine_sous, flanc_lug(sx, s0, s1, phase=ph), r=effile(R_RAINURE), haut=lambda p: (1, 0, 0))
        veine("VeineSous", flanc_lug(sx, s0, s1, -0.0003, phase=ph), r=effile(R_VEINE), haut=lambda p: (1, 0, 0))
# coques : rainures en Y + veines
V_COQ_AR = spline([(0.012, 0.0720), (0.026, 0.0700), (0.036, 0.0560), (0.040, 0.0400)], 3)
V_COQ_AV = spline([(-0.050, 0.0740), (-0.060, 0.0660), (-0.064, 0.0520), (-0.061, 0.0380)], 3)
for s, ar, av in COQUES:
    for (cible, ch2) in ((ar, V_COQ_AR), (av, V_COQ_AV)):
        rainure(cible, [(s * X_COQ, y, z) for (y, z) in ch2], r=effile(R_RAINURE), haut=lambda p: (1, 0, 0))
        veine("VeineCoque", [(s * (X_COQ - 0.0003), y, z) for (y, z) in ch2], r=effile(R_VEINE), haut=lambda p: (1, 0, 0))
# veine sur le dessus des vrilles de la crosse
for s, ch in VRILLES_CROSSE.items():
    cv = []
    for i, p in enumerate(ch[1:-2]):
        u = (i + 1) / (len(ch) - 1)
        cv.append((p[0] + s * (r_vrille(u) * 0.5 - 0.00025), p[1], p[2]))
    veine("VeineCrosse", cv, r=effile(R_VEINE), haut=lambda p: (1, 0, 0))

# ------------------------------------------------------------------ 7) ailes-pétales (même contour, même charnière)
PETALE = spline([(0.009, 0.0785), (-0.019, 0.0790), (-0.047, 0.0785), (-0.056, 0.0640), (-0.048, 0.0440),
                 (-0.035, 0.0300), (-0.019, 0.0255), (-0.004, 0.0295), (0.006, 0.0420), (0.011, 0.0600)], 3, ferme=True)
def fenetre(k=1.0):
    return [(YC + 0.0195 * k * math.cos(t), ZC + 0.0102 * k * math.sin(t) * (1 - 0.25 * math.cos(t) ** 2))
            for t in [2 * math.pi * i / 28 for i in range(28)]]
X_AILE0, X_AILE1 = 0.0160, 0.0198
V_AILE = spline([(0.004, 0.0470), (-0.006, 0.0700), (-0.022, 0.0735), (-0.040, 0.0715), (-0.050, 0.0620)], 4)
V_AILE_BAS = spline([(0.002, 0.0368), (-0.012, 0.0306), (-0.028, 0.0312), (-0.042, 0.0410)], 4)
for s, nom in ((1, "Wing_Left"), (-1, "Wing_Right")):
    x0, x1 = sorted((s * X_AILE0, s * X_AILE1))
    aile = piece("Aile", lambda bm, a=x0, b=x1: bm_prisme(bm, PETALE, a, b), nom, "Ivoire", biseau=0.0012, segs=3, angle=28)
    couper(aile, lambda bm: bm_prisme(bm, fenetre(), -0.03, 0.03))
    rainure(aile, [(s * X_AILE1, y, z) for (y, z) in V_AILE], r=effile(R_RAINURE), haut=lambda p: (1, 0, 0))
    rainure(aile, [(s * X_AILE1, y, z) for (y, z) in V_AILE_BAS], r=effile(0.00055), haut=lambda p: (1, 0, 0))
    # serti or rose autour de la fenêtre (le cœur apparaît dans un écrin)
    piece("SertiFenetre", lambda bm, s=s: bm_tube(bm, [(s * (X_AILE1 - 0.0002), y, z) for (y, z) in fenetre(1.07)],
          0.00085, n=8, ferme=True, haut=lambda p, s=s: (s, 0, 0)), nom, "OrRose", biseau=0.0)
    veine("VeineAile", [(s * (X_AILE1 - 0.0003), y, z) for (y, z) in V_AILE], groupe="Neon_" + nom, r=effile(R_VEINE),
          haut=lambda p: (1, 0, 0))

# ------------------------------------------------------------------ 8) cœur cristallin + éclats (mêmes encombrements)
CORE = [(-0.0175, 0, 0), (-0.0138, 0.0056, 0.5), (-0.0085, 0.0096, 0), (-0.0028, 0.0108, 0.5), (0.0028, 0.0108, 0),
        (0.0085, 0.0096, 0.5), (0.0138, 0.0056, 0), (0.0175, 0, 0)]
def coeur(bm):
    bm_gemme(bm, CORE, (0, YC, ZC), n=10)
    for ang, dy, L in ((60, -0.002, 0.0062), (-35, 0.003, 0.0052), (170, 0.0, 0.0058)):
        a = math.radians(ang)
        d = Vector((math.sin(a), 0.15 if dy > 0 else -0.15, math.cos(a))).normalized()
        base = Vector((0, YC + dy, ZC)) + d * 0.0072
        bm_gemme(bm, [(0, 0.0016, 0), (L * 0.55, 0.0018, 0.5), (L, 0, 0)], base, n=5, axe=d)
piece("Coeur", coeur, "Barillet_Neon_CrystalCore", "Cristal", biseau=0.0, lisse=False)
ORBITE = 0.0125
def eclats(bm):
    for k in range(5):
        a = math.radians(72 * k + 20)
        y = YC + (0.0128 if k % 2 else -0.0128)
        c = (ORBITE * math.sin(a), y, ZC + ORBITE * math.cos(a))
        axe = Vector((math.cos(a) * 0.35, 1, -math.sin(a) * 0.35))
        bm_gemme(bm, [(-0.0026, 0, 0), (-0.0008, 0.0016, 0), (0.0012, 0.0014, 0.5), (0.0042, 0, 0)], c, n=5,
                 axe=axe, rot0=a)
piece("Eclats", eclats, "Barillet_Neon_CrystalShards", "Cristal", biseau=0.0, lisse=False)

# ------------------------------------------------------------------ 9) chien (ivoire, crête striée) et détente (or rose)
chien = piece("Chien", lambda bm: bm_prisme(bm, spline([
    (0.014, 0.034), (0.027, 0.032), (0.035, 0.050), (0.046, 0.066), (0.060, 0.076), (0.068, 0.082),
    (0.060, 0.0855), (0.046, 0.0830), (0.032, 0.0770), (0.020, 0.0680), (0.012, 0.0540)], 2, ferme=True), -0.0040, 0.0040),
    "Chien_Hammer", "Ivoire", biseau=0.0011, segs=3, angle=30)
couper(chien, lambda bm: [bm_cyl(bm, 0.00062, -0.006, 0.006, (yz[0], yz[1] + 0.0002), seg=8, axe="X")
                          for yz in ((0.0505, 0.0848), (0.0545, 0.0858), (0.0585, 0.0861))])
piece("PointeChien", lambda bm: bm_cristal(bm, [(-0.0030, 0), (-0.0008, 0.0016), (0.0008, 0.0016), (0.0045, 0)],
      (0, 0.0680, 0.0815), n=4, axe=Vector((0, 0.8, 0.45))), "Chien_Neon_HammerTip", "Cristal", biseau=0.0, lisse=False)
detente = piece("Detente", lambda bm: bm_prisme(bm, spline([
    (-0.0110, 0.0120), (-0.0040, 0.0120), (-0.0040, 0.0010), (-0.0058, -0.0090), (-0.0102, -0.0148),
    (-0.0150, -0.0158), (-0.0124, -0.0098), (-0.0108, 0.0000)], 2, ferme=True), -0.0032, 0.0032),
    "Trigger", "OrRose", biseau=0.0007, segs=2, angle=30)
couper(detente, lambda bm: [bm_cyl(bm, 0.00045, -0.005, 0.005, yz, seg=6, axe="X")
                            for yz in ((-0.0114, -0.0030), (-0.0122, -0.0068), (-0.0134, -0.0102))])

# ------------------------------------------------------------------ 10) DÉTAILS (vis bombées, goupilles, médaillons, rubis)
def surface(y, z):
    return X_COQ if (0.008 < y < 0.046 and 0.012 < z < 0.082) else DEMI_C
VIS = ((0.030, 0.028), (-0.052, 0.020), (0.000, 0.016))
def vis_bombee(bm, s, xs, y, z, r):
    # tête bombée : profil (x, r) tourné autour de l'axe X
    x0 = s * (xs - 0.0003)
    prof = [(x0, 0.00001), (x0, r), (x0 + s * 0.0007, r * 0.92), (x0 + s * 0.0012, 0.00001)]
    if s < 0:
        prof = list(reversed(prof))
    bm_revolution(bm, prof, seg=6, centre=(y, z), axe="X")
for s in (1, -1):
    for (y, z, r) in ((AXE_CHIEN.y, AXE_CHIEN.z, 0.0030), (AXE_DETENTE.y, AXE_DETENTE.z + 0.002, 0.0024),
                      *[(vy, vz, 0.0019) for vy, vz in VIS]):
        piece("Vis", lambda bm, s=s, y=y, z=z, r=r: vis_bombee(bm, s, surface(y, z), y, z, r),
              "Handle_Frame", "OrRose", biseau=0.0, lisse=True)
piece("AnneauBouche", lambda bm: bm_cyl(bm, R_AME - 0.0003, Y_BOUCHE + 0.0060, Y_BOUCHE + 0.0080, (0, ZB), seg=14),
      "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
MED = (0.057, -0.060)
for s in (1, -1):
    xa = s * (X_GRIP - 0.0003)
    # médaillon : disque + lunette profilée (écrin), 4 griffes de sertissage
    piece("Medaillon", lambda bm, s=s, xa=xa: bm_revolution(bm, ([(xa, 0.00001), (xa, 0.0070), (xa + s * 0.0010, 0.0071),
          (xa + s * 0.0016, 0.0064), (xa + s * 0.0012, 0.0054), (xa + s * 0.0009, 0.00001)] if s > 0 else
          list(reversed([(xa, 0.00001), (xa, 0.0070), (xa + s * 0.0010, 0.0071), (xa + s * 0.0016, 0.0064),
                         (xa + s * 0.0012, 0.0054), (xa + s * 0.0009, 0.00001)]))), seg=14, centre=MED, axe="X"),
          "Handle_Frame", "OrRose", biseau=0.0)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        c = (MED[0] + 0.0050 * math.cos(a), MED[1] + 0.0050 * math.sin(a))
        xb0, xb1 = sorted((s * (X_GRIP + 0.0008), s * (X_GRIP + 0.0021)))
        piece("Serti", lambda bm, c=c, a=xb0, b=xb1: bm_cyl(bm, 0.00085, a, b, c, seg=6, axe="X"), "Handle_Frame", "OrRose", biseau=0.0)
    piece("RubisCrosse", lambda bm, s=s: bm_gemme(bm, [(0.0, 0.0049, 0), (0.0014, 0.0049, 0.5), (0.0030, 0.0031, 0), (0.0040, 0, 0)],
          (s * (X_GRIP + 0.0006), MED[0], MED[1]), n=10, axe=Vector((s, 0, 0))), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
piece("CristalPommeau", lambda bm: bm_gemme(bm, [(0.0, 0.0034, 0), (0.0030, 0.0040, 0.5), (0.0070, 0.0026, 0), (0.0110, 0, 0)],
      (0, 0.058, -0.1085), n=8, axe=Vector((0, 0.35, -1))), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
for a, av in GRIFFES:
    ch = griffe_chemin(a, av)
    tip, avant = Vector(ch[-1]), Vector(ch[-2])
    piece("RubisGriffe", lambda bm, c=tuple(tip), d=(tip - avant).normalized(): bm_gemme(bm, [(-0.0006, 0, 0), (0.0006, 0.0011, 0.5),
          (0.0030, 0, 0)], c, n=5, axe=d), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)

# =================================================================== FIGER : biseau -> creux -> normales -> triangles
for o, g in PIECES:
    b, s, a = o["biseau"]
    if b > 0:
        m = o.modifiers.new("Biseau", "BEVEL")
        m.width, m.segments = b, int(s)
        m.limit_method = "ANGLE"
        m.angle_limit = math.radians(a)
        m.use_clamp_overlap = True
        try: m.harden_normals = True
        except Exception: pass
    for nom_c in o["coupes"]:
        c = bpy.data.objects[nom_c]
        mb = o.modifiers.new("Coupe", "BOOLEAN")
        mb.operation = "DIFFERENCE"
        try: mb.solver = "EXACT"
        except TypeError: pass
        try: mb.use_self = True
        except Exception: pass
        mb.object = c
    if b > 0 or o["coupes"]:
        w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
        w.keep_sharp = True
        w.weight = 50
    t = o.modifiers.new("Tri", "TRIANGULATE")
    t.min_vertices = 5
    try: t.keep_custom_normals = True
    except Exception: pass
montrer()

with ctx():
    deps = bpy.context.evaluated_depsgraph_get()
groupes = {}
COMPTE = {}
for o, g in PIECES:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
    cle = (g, o.name.split(".")[0])
    COMPTE[cle] = COMPTE.get(cle, 0) + sum(len(p.vertices) - 2 for p in me.polygons)
    n = lier(bpy.data.objects.new(g, me))
    n.matrix_world = o.matrix_world.copy()
    groupes.setdefault(g, []).append(n)
for o, g in PIECES:
    bpy.data.objects.remove(o)
for c in COUPEURS:
    bpy.data.objects.remove(c)
FINAUX = {}
for g, objs in groupes.items():
    if len(objs) > 1:
        with ctx(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
            bpy.ops.object.join()
    j = objs[0]
    j.name = j.data.name = g
    FINAUX[g] = j
montrer()

def marqueur(nom, pos):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.003, matrix=Matrix.Translation(pos))
    o = obj_bm("Marqueur_" + nom, bm)
    o.data.materials.append(MAT["Repere"])
    o.hide_render = True
    if EN_DIRECT:
        o.hide_set(True)
    return o
MARQ = [marqueur("Bout", (0, Y_BOUCHE + 0.003, ZB)), marqueur("Prise", tuple(PRISE)),
        marqueur("Haut", (0, PRISE.y, PRISE.z + 0.12)), marqueur("Centre", (0, YC, ZC)),
        marqueur("Visee", (0, YH1, VISEE_Z)), marqueur("AxeChien", tuple(AXE_CHIEN))]

TRIS = 0
print("\n=== SIX SHOTS — Sheriff Gaia v3 : triangles ===")
for g, o in sorted(FINAUX.items()):
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    TRIS += t
    print("  %-30s %6d%s" % (g, t, "   <-- TROP (max 10000 par MeshPart)" if t > 10000 else ""))
print("  %-30s %6d" % ("TOTAL", TRIS))
print("  -- plus grosses pièces de Handle_Frame :")
for (g, nom), t in sorted(COMPTE.items(), key=lambda kv: -kv[1])[:14]:
    if g == "Handle_Frame":
        print("     %-24s %6d" % (nom, t))

TEX_OBJS = [FINAUX[g] for g in ("Handle_Frame", "Wing_Left", "Wing_Right", "Chien_Hammer", "Trigger")]

# =================================================================== UV + BAKE (headless)
def uv_atlas():
    with ctx(active_object=TEX_OBJS[0], object=TEX_OBJS[0], selected_objects=TEX_OBJS, selected_editable_objects=TEX_OBJS):
        for o in TEX_OBJS:
            o.select_set(True)
        VL.objects.active = TEX_OBJS[0]
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(55), island_margin=0.003, area_weight=0.0,
                                 correct_aspect=True, scale_to_bounds=False)
        try:
            bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=0.004)
        except TypeError:
            bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
        bpy.ops.object.mode_set(mode="OBJECT")

def configurer_cycles(samples):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA"):
            try:
                cp.compute_device_type = backend
                cp.get_devices()
                ok = False
                for d in cp.devices:
                    d.use = d.type != "CPU"
                    ok = ok or d.use
                if ok:
                    scene.cycles.device = "GPU"
                    return backend
            except Exception:
                continue
    except Exception:
        pass
    scene.cycles.device = "CPU"
    return "CPU"

def bake_tout():
    print("  bake sur", configurer_cycles(16))
    fichiers = []
    for nom, canal, nc, typ in (("GaiaV3_Color", "Base Color", False, "EMIT"), ("GaiaV3_Metalness", "Metallic", True, "EMIT"),
                                ("GaiaV3_Roughness", "Roughness", True, "EMIT"), ("GaiaV3_Normal", None, True, "NORMAL")):
        t0 = time.time()
        img = bpy.data.images.new(nom, TEX_RES, TEX_RES, alpha=False)
        img.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        sauv = []
        for k in TEX_MATS:
            m = MAT[k]
            n, l = m.node_tree.nodes, m.node_tree.links
            tex = n.get("GA3_Bake") or n.new("ShaderNodeTexImage")
            tex.name = "GA3_Bake"; tex.image = img; n.active = tex
            if canal:
                b = _bsdf(m)
                out = next(x for x in n if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
                e = n.new("ShaderNodeEmission")
                src = b.inputs[canal]
                if src.is_linked:
                    l.new(src.links[0].from_socket, e.inputs["Color"])
                else:
                    v = src.default_value
                    e.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
                l.new(e.outputs[0], out.inputs["Surface"])
                sauv.append((m, b, out, e))
        kw = dict(type=typ, margin=8, use_clear=True)
        if typ == "NORMAL":
            kw["normal_space"] = "TANGENT"
        with ctx(active_object=TEX_OBJS[0], object=TEX_OBJS[0], selected_objects=TEX_OBJS, selected_editable_objects=TEX_OBJS):
            for o in TEX_OBJS:
                o.select_set(True)
            VL.objects.active = TEX_OBJS[0]
            bpy.ops.object.bake(**kw)
        for m, b, out, e in sauv:
            m.node_tree.links.new(b.outputs[0], out.inputs["Surface"])
            m.node_tree.nodes.remove(e)
        f = os.path.join(TEX_DIR, nom + ".png")
        img.filepath_raw = f; img.file_format = "PNG"; img.save()
        fichiers.append(f)
        print("  bake %-18s %.1f s" % (nom, time.time() - t0))
    for k in TEX_MATS:
        x = MAT[k].node_tree.nodes.get("GA3_Bake")
        if x: MAT[k].node_tree.nodes.remove(x)
    return fichiers

# =================================================================== RENDUS DE CONTRÔLE (vue 3/4, vue du joueur, visée)
def T(v): return Matrix.Translation(v)
def rendus_jeu():
    configurer_cycles(48)
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "Medium High Contrast"
    except Exception: pass
    w = bpy.data.worlds.new("Studio"); scene.world = w
    try: w.use_nodes = True
    except Exception: pass
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.045, 0.05, 0.062, 1)
    def lampe(pos, e, t, c=(1, 1, 1), cible=(0, -0.09, 0.03)):
        d = bpy.data.lights.new("L", "AREA"); d.energy, d.size, d.color = e, t, c
        o = lier(bpy.data.objects.new("L", d)); o.location = pos
        o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    lampe((0.45, -0.05, 0.40), 5, 0.35, (1.0, 0.96, 0.9))
    lampe((-0.35, -0.30, 0.25), 3, 0.5, (0.75, 0.85, 1.0))
    lampe((0.20, 0.40, -0.10), 1.0, 0.4)
    lampe((0.0, -0.1, 0.55), 2.5, 1.2)
    def cam(nom, mat, fov_v=None, lens=None):
        c = bpy.data.cameras.new(nom); c.clip_start = 0.002
        if fov_v: c.sensor_fit = "VERTICAL"; c.angle_y = math.radians(fov_v)
        if lens: c.lens = lens
        o = lier(bpy.data.objects.new(nom, c)); o.matrix_world = mat
        return o
    def regard(pos, cible):
        return T(pos) @ (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    def rendre(c, fichier):
        scene.camera = c
        scene.render.filepath = os.path.join(REN_DIR, fichier)
        bpy.ops.render.render(write_still=True)
    rendre(cam("Cam34", regard((0.50, -0.40, 0.17), (0, -0.088, 0.012)), lens=58), "gaia_v3_34.png")
    d = Vector((-0.22, 0.03, -1)).normalized()
    u = Vector((0.06, 1, 0)); u = (u - d * u.dot(d)).normalized(); r = d.cross(u)
    Mc = Matrix(((r.x, u.x, -d.x), (r.y, u.y, -d.y), (r.z, u.z, -d.z)))
    Mg = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
    Tm = T((0.080, -0.082, -0.160)) @ (Mc @ Mg.transposed()).to_4x4() @ T(-PRISE)
    rendre(cam("CamFPS", Tm.inverted(), fov_v=80), "gaia_v3_viewmodel.png")
    rendre(cam("CamADS", regard((0, YH1 + 0.20, VISEE_Z + 0.0003), (0, -1.2, VISEE_Z + 0.0003)), fov_v=30), "gaia_v3_ads.png")

# =================================================================== EXPORT « JEU » (meshes seuls, noms du jeu)
def exporter():
    f = os.path.join(SORTIE, "Sheriff_Gaia_v3_Jeu.fbx")
    objs = list(FINAUX.values()) + MARQ
    with ctx(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
        for o in objs:
            o.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False,
                                 mesh_smooth_type="FACE", use_tspace=True, apply_unit_scale=True,
                                 apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP")
    return f

if EN_DIRECT:
    for lc in VL.layer_collection.children:
        lc.exclude = lc.collection != COLL
    for nom, pos, e, t, c in (("GA3_Lampe_Cle", (0.45, -0.05, 0.40), 5, 0.35, (1, 0.96, 0.9)),
                              ("GA3_Lampe_Contre", (-0.35, -0.30, 0.25), 3, 0.5, (0.75, 0.85, 1)),
                              ("GA3_Lampe_Bas", (0.20, 0.40, -0.10), 1.0, 0.4, (1, 1, 1)),
                              ("GA3_Lampe_Dessus", (0, -0.1, 0.55), 2.5, 1.2, (1, 1, 1))):
        d = bpy.data.lights.new(nom, "AREA"); d.energy, d.size, d.color = e, t, c
        o = lier(bpy.data.objects.new(nom, d)); o.location = pos
        o.rotation_euler = (Vector((0, -0.09, 0.03)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if scene.world is None:
        w = bpy.data.worlds.new("GA3_Monde"); scene.world = w
        try: w.use_nodes = True
        except Exception: pass
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value = (0.045, 0.05, 0.062, 1)
    try:
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "Medium High Contrast"
    except Exception: pass
    print("Sheriff Gaia v3 (en direct) :", TRIS, "triangles")
else:
    uv_atlas()
    tex = bake_tout()
    if os.environ.get("SANS_RENDU") != "1":
        rendus_jeu()
    fx = exporter()
    blend = os.path.join(SORTIE, "sheriff_gaia_v3.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("\n=== FICHIERS ===")
    for f in tex + [fx, blend]:
        print("  ", f)
    print("TOTAL TRIANGLES :", TRIS)
