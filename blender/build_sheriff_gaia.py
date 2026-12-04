"""
SIX SHOTS — Sheriff « Gaia » : racines sculptées ivoire autour d'un châssis obsidienne, cœur cristallin flottant,
riggé (armature Sheriff_Gaia_Rig) et animé (Idle, Equip, Fire, Reload, Inspect à 60 i/s).
Design original (style organique-cristallin), pas une copie d'un skin existant.

En direct (MCP) : exec dans le Blender ouvert du user -> collection « Sheriff_Gaia », construit pièce par pièce,
puis rig + animations, et lance l'Idle en boucle dans la vue. Pas de bake ni d'export en direct.
Headless :  blender -b --factory-startup -P build_sheriff_gaia.py -- <dossier_sortie>
  -> sheriff_gaia.blend, sheriff_gaia_model.fbx, animations/<Nom>.fbx, textures/Gaia_*.png (1024),
     rendus/gaia_34.png, gaia_viewmodel.png, gaia_ads.png, gaia_planche.png

Convention (comme build_sheriff.py) : mètres, X = flanc gauche (vu en jeu), -Y = avant (canon), Z = haut.
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix, Quaternion

# ------------------------------------------------------------------ RÉGLAGES (en haut, faciles à changer)
COULEUR_CRISTAL = (1.0, 0.0, 0.012)          # rubis ; cyan = (0.0, 0.85, 1.0) ; émeraude = (0.05, 1.0, 0.35)
FORCE_CRISTAL = 2.2
TEX_RES = int(os.environ.get("TEX_RES", "1024"))
FPS = 60

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SORTIE = args[0] if args else r"C:\Users\User\Documents\SixShots\blender\gaia"
TEX_DIR, REN_DIR, ANIM_DIR = (os.path.join(SORTIE, d) for d in ("textures", "rendus", "animations"))

EN_DIRECT = not bpy.app.background
if not EN_DIRECT:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for d in (SORTIE, TEX_DIR, REN_DIR, ANIM_DIR):
        os.makedirs(d, exist_ok=True)
scene = bpy.context.scene
scene.render.fps = FPS

if EN_DIRECT:
    COLL = bpy.data.collections.get("Sheriff_Gaia") or bpy.data.collections.new("Sheriff_Gaia")
    if COLL.name not in scene.collection.children:
        scene.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o)
    for a in list(bpy.data.actions):
        if a.name.startswith("Gaia_"):
            bpy.data.actions.remove(a)
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == COLL:
            lc.exclude = False
            lc.hide_viewport = False
            bpy.context.view_layer.active_layer_collection = lc
        else:
            lc.hide_viewport = True
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    for zone3d in bpy.context.screen.areas:
        if zone3d.type == "VIEW_3D":
            sp = zone3d.spaces.active
            sp.shading.type = "MATERIAL"
            sp.clip_start = 0.001
            r = sp.region_3d
            r.view_location = Vector((0, -0.09, 0.02))
            r.view_distance = 0.5
            r.view_rotation = Vector((0.50, -0.31, 0.16)).to_track_quat("Z", "Y")
else:
    COLL = scene.collection

def montrer(pause=0.03):
    if EN_DIRECT:
        try:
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
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    n, l = _nodes(m)
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    return m

def coords(n, l, echelle=(1, 1, 1)):
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = echelle
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]

def plage(n, l, src, a, b, socket, fmin=0.0, fmax=1.0):
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = fmin, fmax
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = a, b
    l.new(src, mr.inputs["Value"])
    l.new(mr.outputs["Result"], socket)

def m_ivoire():
    """bois sacré blanc nacré : veines fines le long des racines"""
    m = mat_base("GA_Ivoire", (0.86, 0.83, 0.76), 0.0, 0.42)
    n, l = _nodes(m); b = _bsdf(m)
    v = coords(n, l)
    wv = n.new("ShaderNodeTexWave")
    wv.wave_type = "BANDS"
    try:
        wv.bands_direction = "Y"
    except Exception:
        pass
    wv.inputs["Scale"].default_value = 90
    wv.inputs["Distortion"].default_value = 9
    wv.inputs["Detail"].default_value = 3
    l.new(v, wv.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (0.80, 0.765, 0.69, 1)
    ramp.color_ramp.elements[1].position = 0.95
    ramp.color_ramp.elements[1].color = (0.90, 0.87, 0.81, 1)
    l.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], b.inputs["Base Color"])
    plage(n, l, wv.outputs["Fac"], 0.50, 0.36, b.inputs["Roughness"])
    return m

def m_obsidienne():
    m = mat_base("GA_Obsidienne", (0.024, 0.024, 0.027), 0.25, 0.5)
    n, l = _nodes(m); b = _bsdf(m)
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1200
    l.new(coords(n, l), nz.inputs["Vector"])
    plage(n, l, nz.outputs["Fac"], 0.42, 0.58, b.inputs["Roughness"], 0.3, 0.7)
    return m

def m_grip():
    """grip anthracite : losanges fins (couleur + rugosité)"""
    m = mat_base("GA_Grip", (0.05, 0.05, 0.055), 0.0, 0.75)
    n, l = _nodes(m); b = _bsdf(m)
    k = 1 / 0.0030
    tc = n.new("ShaderNodeTexCoord")
    sp = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sp.inputs["Vector"])
    def op(t, a, bb=None):
        x = n.new("ShaderNodeMath"); x.operation = t
        for i, s in enumerate((a, bb)):
            if s is None: continue
            if isinstance(s, float): x.inputs[i].default_value = s
            else: l.new(s, x.inputs[i])
        return x.outputs[0]
    u = op("MULTIPLY", op("ADD", sp.outputs["Y"], sp.outputs["Z"]), k)
    w = op("MULTIPLY", op("SUBTRACT", sp.outputs["Y"], sp.outputs["Z"]), k)
    h = op("SUBTRACT", 0.5, op("MAXIMUM", op("ABSOLUTE", op("SUBTRACT", op("FRACT", u), 0.5)),
                                          op("ABSOLUTE", op("SUBTRACT", op("FRACT", w), 0.5))))
    plage(n, l, h, 0.88, 0.62, b.inputs["Roughness"], 0.0, 0.3)
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Max"].default_value = 0.3
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.025, 0.07
    l.new(h, mr.inputs["Value"])
    cc = n.new("ShaderNodeCombineColor")
    for i in range(3):
        l.new(mr.outputs["Result"], cc.inputs[i])
    l.new(cc.outputs[0], b.inputs["Base Color"])
    return m

def m_or_rose():
    m = mat_base("GA_OrRose", (0.86, 0.58, 0.48), 1.0, 0.28)
    n, l = _nodes(m); b = _bsdf(m)
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.0
    l.new(coords(n, l, (500, 6, 500)), nz.inputs["Vector"])
    plage(n, l, nz.outputs["Fac"], 0.22, 0.34, b.inputs["Roughness"], 0.3, 0.7)
    return m

def m_cristal():
    m = mat_base("GA_Cristal", tuple(c * 0.55 for c in COULEUR_CRISTAL), 0.0, 0.08)   # rouge rubis profond (pas rose)
    b = _bsdf(m)
    b.inputs["Emission Color"].default_value = (*COULEUR_CRISTAL, 1)
    b.inputs["Emission Strength"].default_value = FORCE_CRISTAL
    m.diffuse_color = (*COULEUR_CRISTAL, 1)
    return m

MAT = {"Ivoire": m_ivoire(), "Obsidienne": m_obsidienne(), "Grip": m_grip(), "OrRose": m_or_rose(),
       "Cristal": m_cristal(), "Repere": mat_base("GA_Repere", (1, 0, 1), 0, 1)}

# =================================================================== GÉOMÉTRIE : outils
PIECES, CUTTERS = [], []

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

def bm_cyl(bm, r, y0, y1, cxz, seg=16, axe="Y"):
    L = abs(y1 - y0)
    if axe == "Y":
        M = Matrix.Translation((cxz[0], (y0 + y1) / 2, cxz[1])) @ Matrix.Rotation(math.pi / 2, 4, "X")
    else:
        M = Matrix.Translation(((y0 + y1) / 2, cxz[0], cxz[1])) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=L, matrix=M)

def bm_cristal(bm, anneaux, centre, n=6, rot=0.0, axe=Vector((0, 1, 0))):
    """bipyramide facettée : anneaux = [(t, rayon)] le long de l'axe, rayon 0 = pointe"""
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

def bm_gemme(bm, anneaux, centre, n=8, axe=Vector((0, 1, 0)), rot0=0.0, ecrase=1.0):
    """cristal taillé : anneaux = [(t, rayon, décalage en fraction de facette)] ; rayon 0 = pointe ;
    ecrase < 1 aplatit la section (gemme sertie)"""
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
            # facettes en triangles alternés (look taillé, pas cylindrique)
            for k in range(n):
                k1 = (k + 1) % n
                bm.faces.new((a[k], a[k1], b[k1]))
                bm.faces.new((a[k], b[k1], b[k]))

def ruban(chemin, w0, w1, pointe=False):
    """contour (u, v) d'une racine qui suit le chemin, largeur w0 -> w1 (pointe = finit en pointe)"""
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

def bez(p0, p1, p2, p3, n):
    out = []
    for i in range(n):
        t = i / (n - 1)
        out.append(tuple((1 - t) ** 3 * Vector(p0) + 3 * (1 - t) ** 2 * t * Vector(p1)
                         + 3 * (1 - t) * t * t * Vector(p2) + t ** 3 * Vector(p3)))
    return out

def piece(nom, construire, groupe, mat, biseau=0.0008, segs=1, angle=30, lisse=True):
    bm = bmesh.new()
    construire(bm)
    o = obj_bm(nom, bm)
    o.data.materials.append(MAT[mat])
    for p in o.data.polygons:
        p.use_smooth = lisse
    o["biseau"] = (biseau, segs, angle)
    PIECES.append((o, groupe))
    montrer()
    return o

def couper(o, construire):
    bm = bmesh.new()
    construire(bm)
    c = obj_bm(o.name + "_coupe", bm)
    c.data.materials.append(o.data.materials[0])
    c.display_type = "WIRE"
    c.hide_render = True
    m = o.modifiers.new("Coupe", "BOOLEAN")
    m.operation = "DIFFERENCE"
    try: m.solver = "EXACT"
    except TypeError: pass
    try: m.use_self = True
    except Exception: pass
    m.object = c
    if EN_DIRECT:
        c.hide_set(True)
    CUTTERS.append(c)
    montrer()

# =================================================================== COTES (mètres)
ZB = 0.060                   # axe du canon
HWC = 0.0085                 # demi-largeur du canon intérieur (obsidienne)
YC, ZC = -0.019, 0.052       # centre de la chambre / du cristal
Y_BOUCHE = -0.236
TOP = 0.080
DEMI_C = 0.0115              # demi-épaisseur du châssis
PRISE = Vector((0, 0.028, -0.014))
AXE_CHIEN = Vector((0, 0.021, 0.041))
AXE_DETENTE = Vector((0, -0.0075, 0.0115))
VISEE_Z = 0.0925
CHARN_X, CHARN_Z = 0.0165, 0.0775     # charnière des ailes (axe le long de Y)

# ------------------------------------------------------------------ 1) châssis obsidienne
chassis = piece("Chassis", lambda bm: bm_prisme(bm, [
    (0.022, TOP), (-0.054, TOP), (-0.060, 0.072), (-0.060, 0.016), (-0.048, 0.010), (0.004, 0.010),
    (0.014, 0.006), (0.032, 0.018), (0.044, 0.040), (0.043, 0.062), (0.034, 0.076)], -DEMI_C, DEMI_C),
    "Handle_Frame", "Obsidienne", biseau=0.0010)
couper(chassis, lambda bm: (
    bm_boite(bm, (-0.03, -0.046, 0.028), (0.03, 0.008, 0.076)),        # chambre ouverte
    bm_boite(bm, (-0.0048, 0.012, 0.046), (0.0048, 0.052, 0.095)),     # fente du chien
))
octo = lambda hw, ch: [(hw - ch, hw), (-hw + ch, hw), (-hw, hw - ch), (-hw, -hw + ch),
                       (-hw + ch, -hw), (hw - ch, -hw), (hw, -hw + ch), (hw, hw - ch)]
canon = piece("CanonInterieur", lambda bm: bm_prisme(bm, [(x, z + ZB) for x, z in octo(HWC, 0.003)], -0.044, Y_BOUCHE, axe="Y"),
              "Handle_Frame", "Obsidienne", biseau=0.0006)
couper(canon, lambda bm: bm_cyl(bm, 0.0046, Y_BOUCHE - 0.01, Y_BOUCHE + 0.03, (0, ZB), seg=16))

# grip anthracite (creux pour les doigts)
piece("Grip", lambda bm: bm_prisme(bm, [
    (0.008, 0.010), (0.016, -0.014), (0.023, -0.022), (0.021, -0.034), (0.027, -0.046), (0.031, -0.052),
    (0.029, -0.064), (0.034, -0.076), (0.037, -0.082), (0.035, -0.094), (0.036, -0.103),
    (0.046, -0.110), (0.064, -0.109), (0.076, -0.102), (0.077, -0.080), (0.068, -0.040),
    (0.058, -0.004), (0.050, 0.026), (0.044, 0.040), (0.030, 0.018)], -0.0175, 0.0175),
    "Handle_Frame", "Grip", biseau=0.005, segs=2, angle=25)
pontet = piece("Pontet", lambda bm: bm_prisme(bm, [
    (-0.041, 0.012), (-0.045, -0.004), (-0.036, -0.024), (-0.012, -0.028), (0.008, -0.020),
    (0.016, 0.004), (0.010, 0.010)], -0.0050, 0.0050), "Handle_Frame", "Obsidienne", biseau=0.0012, angle=40)
couper(pontet, lambda bm: bm_prisme(bm, [
    (-0.036, 0.011), (-0.039, -0.003), (-0.032, -0.019), (-0.012, -0.022), (0.004, -0.016),
    (0.009, 0.002), (0.004, 0.011)], -0.01, 0.01))

# ------------------------------------------------------------------ 2) racines ivoire
IV = dict(biseau=0.0014, segs=2, angle=30)
# arête dorsale : de la hausse jusqu'au guidon, au-dessus du canon
DOS = bez((0.018, 0.0828), (-0.040, 0.0850), (-0.130, 0.0775), (-0.232, 0.0745), 12)
piece("RacineDos", lambda bm: bm_prisme(bm, ruban(DOS, 0.0085, 0.0062), -0.0046, 0.0046), "Handle_Frame", "Ivoire", **IV)
# racines latérales du canon (2 par côté) : elles s'enroulent autour du canon sombre
HAUT_C = bez((-0.060, 0.0735), (-0.105, 0.0760), (-0.150, 0.0500), (-0.232, 0.0640), 12)
BAS_C = bez((-0.062, 0.0330), (-0.110, 0.0300), (-0.150, 0.0680), (-0.230, 0.0520), 12)
for s in (1, -1):
    x0, x1 = sorted((s * 0.0080, s * 0.0118))
    piece("RacineHaut", lambda bm, a=x0, b=x1: bm_prisme(bm, ruban(HAUT_C, 0.0090, 0.0050), a, b), "Handle_Frame", "Ivoire", **IV)
    piece("RacineBas", lambda bm, a=x0, b=x1: bm_prisme(bm, ruban(BAS_C, 0.0130, 0.0055), a, b), "Handle_Frame", "Ivoire", **IV)
# sous-canon sculpté
LUG = bez((-0.058, 0.0410), (-0.110, 0.0400), (-0.170, 0.0440), (-0.218, 0.0470), 10)
piece("RacineSous", lambda bm: bm_prisme(bm, ruban(LUG, 0.0200, 0.0100), -0.0062, 0.0062), "Handle_Frame", "Ivoire", **IV)
# coques arrière et avant du châssis
for s in (1, -1):
    x0, x1 = sorted((s * (DEMI_C - 0.0005), s * 0.0150))
    piece("CoqueArriere", lambda bm, a=x0, b=x1: bm_prisme(bm, [
        (0.008, 0.0800), (0.024, 0.0830), (0.040, 0.0660), (0.046, 0.0400), (0.034, 0.0170), (0.016, 0.0100),
        (0.008, 0.0260)], a, b), "Handle_Frame", "Ivoire", **IV)
    piece("CoqueAvant", lambda bm, a=x0, b=x1: bm_prisme(bm, [
        (-0.046, 0.0800), (-0.060, 0.0790), (-0.071, 0.0640), (-0.069, 0.0400), (-0.060, 0.0240),
        (-0.046, 0.0280)], a, b), "Handle_Frame", "Ivoire", **IV)
# racine du dos de la crosse + vrille sur le flanc
DOS_CROSSE = [(0.044, 0.042), (0.051, 0.024), (0.059, -0.004), (0.069, -0.040), (0.077, -0.080), (0.0765, -0.100)]
piece("RacineCrosse", lambda bm: bm_prisme(bm, ruban(DOS_CROSSE, 0.0085, 0.0100), -0.0190, 0.0190),
      "Handle_Frame", "Ivoire", biseau=0.0025, segs=2, angle=30)
VRILLE = bez((0.046, 0.012), (0.036, -0.030), (0.046, -0.070), (0.062, -0.096), 10)
for s in (1, -1):
    x0, x1 = sorted((s * 0.0168, s * 0.0189))
    piece("VrilleCrosse", lambda bm, a=x0, b=x1: bm_prisme(bm, ruban(VRILLE, 0.0090, 0.0, pointe=True), a, b),
          "Handle_Frame", "Ivoire", biseau=0.0008, segs=1)
# griffes de la cage (2 partent de l'avant en haut, 2 de l'arrière en bas), arquées vers l'extérieur
def griffe(angle_deg, depuis_avant):
    def f(bm):
        ch = [(-0.050, 0.0170), (-0.035, 0.0190), (-0.019, 0.0200), (-0.004, 0.0186), (0.004, 0.0172)]
        if not depuis_avant:
            ch = [(-(y - YC) + YC, r) for (y, r) in ch]
        ch = [(y, r) for (y, r) in ch]
        vs = bm_prisme(bm, ruban(ch, 0.0034, 0.0, pointe=True), -0.0015, 0.0015)
        M = Matrix.Translation((0, 0, ZC)) @ Matrix.Rotation(math.radians(angle_deg), 4, "Y")
        bmesh.ops.transform(bm, matrix=M, verts=vs)
    return f
for a, av in ((30, True), (330, True), (150, False), (210, False)):
    piece("Griffe", griffe(a, av), "Handle_Frame", "Ivoire", biseau=0.0006, segs=1)

# ------------------------------------------------------------------ 3) or rose : bagues, axes des ailes, capot
piece("BagueBouche", lambda bm: bm_prisme(bm, [(x, z + ZB) for x, z in octo(0.0135, 0.0045)], -0.2245, -0.2305, axe="Y"),
      "Handle_Frame", "OrRose", biseau=0.0005)
piece("BagueJoint", lambda bm: bm_prisme(bm, [(x, z + ZB) for x, z in octo(0.0130, 0.0045)], -0.0700, -0.0750, axe="Y"),
      "Handle_Frame", "OrRose", biseau=0.0005)
for s in (1, -1):
    for (y0, y1) in ((0.0090, 0.0125), (-0.0570, -0.0530)):
        piece("AxeAile", lambda bm, s=s, y0=y0, y1=y1: bm_cyl(bm, 0.0024, y0, y1, (s * CHARN_X, CHARN_Z), seg=10),
              "Handle_Frame", "OrRose", biseau=0.0)
piece("CapotCrosse", lambda bm: bm_prisme(bm, [
    (0.033, -0.104), (0.046, -0.1125), (0.064, -0.1115), (0.078, -0.104), (0.0785, -0.100),
    (0.064, -0.106), (0.046, -0.107), (0.034, -0.100)], -0.0168, 0.0168), "Handle_Frame", "OrRose", biseau=0.0008)

# ------------------------------------------------------------------ 4) viseurs : pointes de racines + guidon cristal
YH0, YH1 = 0.008, 0.0215
for s in (1, -1):
    x0, x1 = sorted((s * 0.0022, s * 0.0056))
    piece("PointeHausse", lambda bm, a=x0, b=x1: bm_prisme(bm, [
        (YH0, 0.0845), (YH1, 0.0845), (YH1 - 0.0015, VISEE_Z), (YH0 + 0.004, VISEE_Z + 0.0028)], a, b),
        "Handle_Frame", "Ivoire", biseau=0.0004)
piece("Repere", lambda bm: bm_boite(bm, (-0.0009, YH1 - 0.0010, 0.0852), (0.0009, YH1 + 0.0003, 0.0870)),
      "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
piece("GuidonCristal", lambda bm: bm_prisme(bm, [(-0.2215, 0.0760), (-0.2300, 0.0760), (-0.2285, VISEE_Z - 0.002),
      (-0.2255, VISEE_Z), (-0.2228, VISEE_Z - 0.002)], -0.0011, 0.0011), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)

# ------------------------------------------------------------------ 5) veines lumineuses
for s in (1, -1):
    sx = s * 0.0118
    piece("VeineCanon", lambda bm, sx=sx: bm_prisme(bm, ruban(HAUT_C[1:], 0.0013, 0.0007), sx - 0.0003, sx + 0.0003),
          "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
    piece("VeineBas", lambda bm, sx=sx: bm_prisme(bm, ruban(BAS_C[2:], 0.0015, 0.0006), sx - 0.0003, sx + 0.0003),
          "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
    sx2 = s * 0.0189
    piece("VeineCrosse", lambda bm, sx=sx2: bm_prisme(bm, ruban(VRILLE[:-1], 0.0016, 0.0004), sx - 0.0003, sx + 0.0003),
          "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
    sx3 = s * 0.0150
    piece("VeineCoque", lambda bm, sx=sx3: bm_prisme(bm, ruban([(0.012, 0.0720), (0.026, 0.0700), (0.036, 0.0560), (0.040, 0.0400)],
          0.0012, 0.0006), sx - 0.0003, sx + 0.0003), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)

# ------------------------------------------------------------------ 6) ailes latérales (pétales) + veines
PETALE = [(0.009, 0.0785), (-0.019, 0.0790), (-0.047, 0.0785), (-0.056, 0.0640), (-0.048, 0.0440),
          (-0.035, 0.0300), (-0.019, 0.0255), (-0.004, 0.0295), (0.006, 0.0420), (0.011, 0.0600)]
FENETRE = [(YC + 0.0195 * math.cos(t), ZC + 0.0102 * math.sin(t) * (1 - 0.25 * math.cos(t) ** 2))
           for t in [2 * math.pi * k / 14 for k in range(14)]]
for s, nom in ((1, "Wing_Left"), (-1, "Wing_Right")):
    x0, x1 = sorted((s * 0.0160, s * 0.0195))
    aile = piece("Aile", lambda bm, a=x0, b=x1: bm_prisme(bm, PETALE, a, b), nom, "Ivoire", biseau=0.0011, segs=2)
    couper(aile, lambda bm: bm_prisme(bm, FENETRE, -0.03, 0.03))
    sx = s * 0.0195
    piece("VeineAile", lambda bm, sx=sx: bm_prisme(bm, ruban(
        [(0.004, 0.0470), (-0.006, 0.0700), (-0.022, 0.0735), (-0.040, 0.0715), (-0.050, 0.0620)], 0.0014, 0.0005),
        sx - 0.0003, sx + 0.0003), "Neon_" + nom, "Cristal", biseau=0.0, lisse=False)

# ------------------------------------------------------------------ 7) cœur cristallin + éclats
CORE = [(-0.0175, 0, 0), (-0.0125, 0.0062, 0.5), (-0.0065, 0.0100, 0), (0.0, 0.0108, 0.5), (0.0065, 0.0100, 0),
        (0.0125, 0.0062, 0.5), (0.0175, 0, 0)]
def coeur(bm):
    bm_gemme(bm, CORE, (0, YC, ZC), n=8)
    # petits cristaux qui poussent en grappe sur le flanc du cœur (dans la fenêtre, loin des éclats en orbite)
    for ang, dy, L in ((60, -0.002, 0.0062), (-35, 0.003, 0.0052), (170, 0.0, 0.0058)):
        a = math.radians(ang)
        d = Vector((math.sin(a), 0.15 if dy > 0 else -0.15, math.cos(a))).normalized()
        base = Vector((0, YC + dy, ZC)) + d * 0.0072
        bm_gemme(bm, [(0, 0.0016, 0), (L * 0.55, 0.0018, 0.5), (L, 0, 0)], base, n=5, axe=d)
piece("Coeur", coeur, "Neon_CrystalCore", "Cristal", biseau=0.0, lisse=False)
ORBITE = 0.0125
def eclats(bm):
    # 5 éclats taillés (pointe longue devant, courte derrière), alternés devant / derrière le cœur
    for k in range(5):
        a = math.radians(72 * k + 20)
        y = YC + (0.0128 if k % 2 else -0.0128)
        c = (ORBITE * math.sin(a), y, ZC + ORBITE * math.cos(a))
        axe = Vector((math.cos(a) * 0.35, 1, -math.sin(a) * 0.35))
        bm_gemme(bm, [(-0.0026, 0, 0), (-0.0008, 0.0016, 0), (0.0012, 0.0014, 0.5), (0.0042, 0, 0)], c, n=5,
                 axe=axe, rot0=a)
piece("Eclats", eclats, "Neon_CrystalShards", "Cristal", biseau=0.0, lisse=False)

# ------------------------------------------------------------------ 8) chien (pointe de bois + cristal) et détente
piece("Chien", lambda bm: bm_prisme(bm, [
    (0.014, 0.034), (0.027, 0.032), (0.035, 0.050), (0.046, 0.066), (0.060, 0.076), (0.068, 0.082),
    (0.060, 0.0855), (0.046, 0.0830), (0.032, 0.0770), (0.020, 0.0680), (0.012, 0.0540)], -0.0040, 0.0040),
    "Hammer", "Ivoire", biseau=0.0007, segs=2, angle=35)
piece("PointeChien", lambda bm: bm_cristal(bm, [(-0.0030, 0), (-0.0008, 0.0016), (0.0008, 0.0016), (0.0045, 0)],
      (0, 0.0680, 0.0815), n=4, axe=Vector((0, 0.8, 0.45))), "Neon_HammerTip", "Cristal", biseau=0.0, lisse=False)
piece("Detente", lambda bm: bm_prisme(bm, [
    (-0.0110, 0.0120), (-0.0040, 0.0120), (-0.0040, 0.0010), (-0.0058, -0.0090), (-0.0102, -0.0148),
    (-0.0150, -0.0158), (-0.0124, -0.0098), (-0.0108, 0.0000)], -0.0032, 0.0032),
    "Trigger", "OrRose", biseau=0.0006, angle=35)

# ------------------------------------------------------------------ 9) DÉTAILS (vis, goupilles, médaillons, gemmes, veines fines)
# goupilles or rose des axes du chien et de la détente + vis du châssis (les deux flancs)
def surface(y, z):
    """flanc visible à cet endroit : la coque ivoire arrière (x = 0.015) ou le châssis (x = DEMI_C)"""
    return 0.0150 if (0.008 < y < 0.046 and 0.012 < z < 0.082) else DEMI_C
VIS = ((0.030, 0.028), (-0.052, 0.020), (0.000, 0.016))
for s in (1, -1):
    for (y, z, r, nom) in ((AXE_CHIEN.y, AXE_CHIEN.z, 0.0030, "GoupilleChien"), (AXE_DETENTE.y, AXE_DETENTE.z + 0.002, 0.0024, "GoupilleDetente"),
                           *[(vy, vz, 0.0019, "Vis") for vy, vz in VIS]):
        xs = surface(y, z)
        x0, x1 = sorted((s * (xs - 0.0003), s * (xs + 0.0011)))
        piece(nom, lambda bm, y=y, z=z, r=r, a=x0, b=x1: bm_cyl(bm, r, a, b, (y, z), seg=8, axe="X"),
              "Handle_Frame", "OrRose", biseau=0.0, lisse=True)

# troisième bague or rose au milieu du canon + anneau de cristal au fond de la bouche
piece("BagueMilieu", lambda bm: bm_prisme(bm, [(x, z + ZB) for x, z in octo(0.0128, 0.0044)], -0.1480, -0.1515, axe="Y"),
      "Handle_Frame", "OrRose", biseau=0.0)
# (disque lumineux au fond du canon : on voit la lueur rouge en regardant la bouche)
piece("AnneauBouche", lambda bm: bm_cyl(bm, 0.0047, Y_BOUCHE + 0.0060, Y_BOUCHE + 0.0080, (0, ZB), seg=12), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)

# médaillon or rose serti d'un rubis taillé sur chaque flanc de la crosse
MED = (0.057, -0.060)
for s in (1, -1):
    x0, x1 = sorted((s * 0.0172, s * 0.0186))
    piece("Medaillon", lambda bm, a=x0, b=x1: bm_cyl(bm, 0.0068, a, b, MED, seg=12, axe="X"), "Handle_Frame", "OrRose",
          biseau=0.0)
    # griffes de sertissage (4 petites pointes or rose)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        c = (MED[0] + 0.0052 * math.cos(a), MED[1] + 0.0052 * math.sin(a))
        xa, xb = sorted((s * 0.0185, s * 0.0196))
        piece("Serti", lambda bm, c=c, a=xa, b=xb: bm_cyl(bm, 0.0009, a, b, c, seg=4, axe="X"), "Handle_Frame", "OrRose", biseau=0.0)
    piece("RubisCrosse", lambda bm, s=s: bm_gemme(bm, [(0.0, 0.0050, 0), (0.0014, 0.0050, 0.5), (0.0030, 0.0032, 0), (0.0040, 0, 0)],
          (s * 0.0184, MED[0], MED[1]), n=8, axe=Vector((s, 0, 0))), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)

# cristal de pommeau sous le capot de crosse (pointe vers le bas-arrière)
piece("CristalPommeau", lambda bm: bm_gemme(bm, [(0.0, 0.0034, 0), (0.0030, 0.0040, 0.5), (0.0070, 0.0026, 0), (0.0110, 0, 0)],
      (0, 0.058, -0.1085), n=6, axe=Vector((0, 0.35, -1))), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)

# petits rubis au bout de chaque griffe de la cage (sur la griffe, ne bougent pas)
for a, av in ((30, True), (330, True), (150, False), (210, False)):
    ytip = 0.004 if av else -(0.004 - YC) + YC
    aa = math.radians(a)
    c = Vector((0.0172 * math.sin(aa), ytip, ZC + 0.0172 * math.cos(aa)))
    d = Vector((0, 1 if av else -1, 0))   # la griffe pointe vers +Y (avant) ou -Y (arrière)
    piece("RubisGriffe", lambda bm, c=c, d=d: bm_gemme(bm, [(-0.0006, 0, 0), (0.0006, 0.0011, 0.5), (0.0030, 0, 0)], c, n=4, axe=d),
          "Neon_Veines", "Cristal", biseau=0.0, lisse=False)

# vrilles secondaires (petites racines en pointe qui partent des racines du canon) + veine fine dessus
VR_C = [bez((-0.160, 0.0560), (-0.172, 0.0470), (-0.184, 0.0440), (-0.196, 0.0420), 6),
        bez((-0.120, 0.0700), (-0.132, 0.0770), (-0.146, 0.0790), (-0.160, 0.0775), 6)]
for s in (1, -1):
    x0, x1 = sorted((s * 0.0116, s * 0.0132))
    for ch in VR_C:
        piece("VrilleCanon", lambda bm, ch=ch, a=x0, b=x1: bm_prisme(bm, ruban(ch, 0.0042, 0.0, pointe=True), a, b),
              "Handle_Frame", "Ivoire", biseau=0.0)
    # veines fines le long de l'arête dorsale et du sous-canon
    sx = s * 0.0047
    piece("VeineDos", lambda bm, sx=sx: bm_prisme(bm, ruban(DOS[2:-1], 0.0011, 0.0005), sx - 0.0003, sx + 0.0003),
          "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
    sx = s * 0.0063
    piece("VeineSous", lambda bm, sx=sx: bm_prisme(bm, ruban(LUG[1:-1], 0.0012, 0.0005), sx - 0.0003, sx + 0.0003),
          "Neon_Veines", "Cristal", biseau=0.0, lisse=False)
    # veine en Y sur la coque avant
    sx = s * 0.0150
    piece("VeineCoqueAv", lambda bm, sx=sx: bm_prisme(bm, ruban([(-0.050, 0.0740), (-0.060, 0.0660), (-0.064, 0.0520), (-0.061, 0.0380)],
          0.0011, 0.0005), sx - 0.0003, sx + 0.0003), "Neon_Veines", "Cristal", biseau=0.0, lisse=False)

# =================================================================== FIGER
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
        w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
        w.keep_sharp = True
        w.weight = 50
    t = o.modifiers.new("Tri", "TRIANGULATE")
    t.min_vertices = 5
    try: t.keep_custom_normals = True
    except Exception: pass

deps = bpy.context.evaluated_depsgraph_get()
groupes = {}
for o, g in PIECES:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
    n = lier(bpy.data.objects.new(g, me))
    n.matrix_world = o.matrix_world.copy()
    groupes.setdefault(g, []).append(n)
for o, g in PIECES:
    bpy.data.objects.remove(o)
for c in CUTTERS:
    bpy.data.objects.remove(c)
FINAUX = {}
for g, objs in groupes.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active
    j.name = j.data.name = g
    FINAUX[g] = j
montrer()

# marqueurs pour le jeu (comme les autres armes)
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
print("\n=== SIX SHOTS — Sheriff Gaia : triangles ===")
for g, o in FINAUX.items():
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    TRIS += t
    print("  %-22s %6d" % (g, t))
print("  %-22s %6d" % ("TOTAL", TRIS))

# =================================================================== RIG
arm_data = bpy.data.armatures.new("Sheriff_Gaia_Rig")
ARM = lier(bpy.data.objects.new("Sheriff_Gaia_Rig", arm_data))
arm_data.display_type = "STICK"
ARM.show_in_front = True
bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = ARM
ARM.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
OS = {
    # nom : (tête, queue, parent)
    "Root": (PRISE, PRISE + Vector((0, -0.04, 0)), None),
    "Handle_Bone": (PRISE, PRISE + Vector((0, -0.03, 0)), "Root"),
    "Crystal_Core": (Vector((0, YC, ZC)), Vector((0, YC - 0.02, ZC)), "Handle_Bone"),
    "Crystal_Shards": (Vector((0, YC, ZC)), Vector((0, YC - 0.014, ZC)), "Handle_Bone"),
    "Wing_Left": (Vector((CHARN_X, YC, CHARN_Z)), Vector((CHARN_X, YC - 0.02, CHARN_Z)), "Handle_Bone"),
    "Wing_Right": (Vector((-CHARN_X, YC, CHARN_Z)), Vector((-CHARN_X, YC - 0.02, CHARN_Z)), "Handle_Bone"),
    "Hammer_Bone": (AXE_CHIEN, AXE_CHIEN + Vector((0.015, 0, 0)), "Handle_Bone"),
    "Trigger_Bone": (AXE_DETENTE, AXE_DETENTE + Vector((0.012, 0, 0)), "Handle_Bone"),
}
for nom, (h, t, p) in OS.items():
    eb = arm_data.edit_bones.new(nom)
    eb.head, eb.tail, eb.roll = h, t, 0.0
    eb.use_deform = nom != "Root"
    if p:
        eb.parent = arm_data.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT")

OS_DE = {"Handle_Frame": "Handle_Bone", "Neon_Veines": "Handle_Bone", "Neon_CrystalCore": "Crystal_Core",
         "Neon_CrystalShards": "Crystal_Shards", "Wing_Left": "Wing_Left", "Wing_Right": "Wing_Right",
         "Neon_Wing_Left": "Wing_Left", "Neon_Wing_Right": "Wing_Right", "Hammer": "Hammer_Bone",
         "Neon_HammerTip": "Hammer_Bone", "Trigger": "Trigger_Bone"}
def lier_os(o, os_nom):
    """liaison rigide : 100 % du poids sur un seul os (aucune déformation molle)"""
    vg = o.vertex_groups.new(name=os_nom)
    vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
    m = o.modifiers.new("Armature", "ARMATURE")
    m.object = ARM
    o.parent = ARM
for g, o in FINAUX.items():
    lier_os(o, OS_DE[g])
for o in MARQ:
    lier_os(o, "Handle_Bone")
muzzle = lier(bpy.data.objects.new("MuzzlePoint", None))
muzzle.empty_display_type = "SINGLE_ARROW"
muzzle.empty_display_size = 0.02
muzzle.parent = ARM
muzzle.parent_type = "BONE"
muzzle.parent_bone = "Handle_Bone"
bpy.context.view_layer.update()
muzzle.matrix_world = Matrix.Translation((0, Y_BOUCHE, ZB)) @ Matrix.Rotation(math.radians(90), 4, "X")
montrer()

# =================================================================== ANIMATIONS
def seg(f, a, b):
    return 0.0 if f <= a else 1.0 if f >= b else (f - a) / (b - a)
def e_out3(t): return 1 - (1 - t) ** 3
def e_in2(t): return t * t
def e_io3(t): return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2
def e_outback(t, s=1.9): return 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2
def e_outexpo(t): return 1.0 if t >= 1 else 1 - 2 ** (-10 * t)
def mix(a, b, t): return a + (b - a) * t

def T(v): return Matrix.Translation(v)
def autour(pivot, M): return T(pivot) @ M @ T(-pivot)
def rot(deg, axe): return Matrix.Rotation(math.radians(deg), 4, axe)

def arme(dx=0, dy=0, dz=0, lever=0, lacet=0, roulis=0):
    """mouvement de toute l'arme (os Root) : lever = canon vers le haut (°), lacet = canon vers la caméra (+X),
    roulis = dessus vers la caméra"""
    return T((dx, dy, dz)) @ autour(PRISE, rot(lacet, "Z") @ rot(-lever, "X") @ rot(roulis, "Y"))

def cristal(dx=0, dy=0, dz=0, tour=0, echelle=1.0):
    c = Vector((0, YC, ZC))
    return T((dx, dy, dz)) @ autour(c, rot(tour, "Y") @ Matrix.Diagonal((echelle, echelle, echelle, 1)))
def aile(gauche, deg):
    h = Vector((CHARN_X if gauche else -CHARN_X, 0, CHARN_Z))
    return autour(h, rot(-deg if gauche else deg, "Y"))
def chien(deg):                       # + = armé (vers l'arrière)
    return autour(AXE_CHIEN, rot(-deg, "X"))
def detente(deg):                     # + = pressée
    return autour(AXE_DETENTE, rot(deg, "X"))

def pose_neutre():
    return {"Root": Matrix(), "Crystal_Core": Matrix(), "Crystal_Shards": Matrix(), "Wing_Left": Matrix(),
            "Wing_Right": Matrix(), "Hammer_Bone": Matrix(), "Trigger_Bone": Matrix()}

def bob(f, amp=0.002, periode=120):
    return amp * math.sin(2 * math.pi * f / periode)

def a_idle(f):
    p = pose_neutre()
    p["Crystal_Core"] = cristal(dz=bob(f), tour=120 * f / 120)
    p["Crystal_Shards"] = autour(Vector((0, YC, ZC)), rot(-120 * f / 120, "Y"))
    return p

def a_equip(f):
    p = pose_neutre()
    t = e_outback(seg(f, 0, 17), 1.4)
    p["Root"] = arme(dy=mix(0.03, 0, t), dz=mix(-0.11, 0, t), lever=mix(-40, 0, t), roulis=mix(-28, 0, t))
    w = 18 * e_out3(seg(f, 5, 11)) * (1 - e_in2(seg(f, 12, 15)))
    p["Wing_Left"], p["Wing_Right"] = aile(True, w), aile(False, w)
    flash = 1 + 0.14 * math.sin(math.pi * seg(f, 13, 19))
    p["Crystal_Core"] = cristal(tour=60 * e_out3(seg(f, 9, 16)), echelle=mix(0.55, 1, e_out3(seg(f, 0, 13))) * flash)
    p["Crystal_Shards"] = autour(Vector((0, YC, ZC)), rot(-120 * e_out3(seg(f, 4, 21)), "Y"))
    return p

def a_fire(f):
    p = pose_neutre()
    k = e_outexpo(seg(f, 0, 2)) * (1 - e_out3(seg(f, 2, 14)))
    p["Root"] = arme(dy=0.024 * k, dz=0.007 * k, lever=17 * k, roulis=-3 * k)
    p["Hammer_Bone"] = chien(26 * seg(f, 0, 0.6) * (1 - seg(f, 0.6, 1.6)))
    p["Trigger_Bone"] = detente(20 * seg(f, 0, 1) * (1 - e_out3(seg(f, 3, 10))))
    vib = [0, 3, 10, 4, 7, 2, 4, 0.5, 1.5, 0, 0, 0, 0, 0, 0]
    w = vib[min(int(f), 14)] + (vib[min(int(f) + 1, 14)] - vib[min(int(f), 14)]) * (f - int(f))
    p["Wing_Left"], p["Wing_Right"] = aile(True, w), aile(False, w)
    p["Crystal_Core"] = cristal(dy=0.002 * k, tour=60 * e_out3(seg(f, 1, 8)))
    p["Crystal_Shards"] = autour(Vector((0, YC, ZC)), rot(-40 * e_out3(seg(f, 1, 12)), "Y"))
    return p

def a_reload(f):
    p = pose_neutre()
    t = e_io3(seg(f, 0, 12)) * (1 - e_outback(seg(f, 63, 75), 1.2))
    p["Root"] = arme(dz=0.012 * t, lever=14 * t, lacet=12 * t, roulis=30 * t)
    w = 80 * e_outback(seg(f, 8, 18), 1.3) * (1 - e_in2(seg(f, 59, 63)))
    w += 4 * math.sin(math.pi * seg(f, 63, 67))                       # petit rebond quand elles claquent
    p["Wing_Left"], p["Wing_Right"] = aile(True, w), aile(False, w)
    # éjection : sort à gauche (+X) en tournant, rétrécit et disparaît
    so = e_in2(seg(f, 18, 30))
    if f < 31:
        p["Crystal_Core"] = cristal(dx=0.062 * so, tour=180 * so, echelle=1 - e_in2(seg(f, 25, 31)) * 0.999)
    elif f < 38:
        p["Crystal_Core"] = cristal(dx=0.045, dz=-0.04, echelle=0.001)
    else:
        # le nouveau cristal remonte par le bas, rentre dans la cage et se verrouille (sursaut magnétique)
        monte = e_out3(seg(f, 38, 48))
        rentre = e_io3(seg(f, 46, 54))
        saut = math.sin(math.pi * seg(f, 54, 58))
        p["Crystal_Core"] = cristal(dx=0.045 * (1 - rentre) - 0.0018 * saut, dz=mix(-0.04, 0.0, monte) + 0.0025 * saut,
                                    tour=mix(-120, 0, e_out3(seg(f, 38, 56))),
                                    echelle=max(0.001, e_out3(seg(f, 38, 43))) * (1 + 0.08 * saut))
    p["Crystal_Shards"] = autour(Vector((0, YC, ZC)), rot(-240 * e_io3(seg(f, 10, 64)), "Y"))
    return p

def a_inspect(f):
    p = pose_neutre()
    t = e_io3(seg(f, 0, 26)) * (1 - e_io3(seg(f, 104, 130)))
    flotte = 0.003 * math.sin(2 * math.pi * seg(f, 26, 104)) * t
    p["Root"] = arme(dx=-0.010 * t, dz=0.016 * t + flotte, lever=8 * t, lacet=30 * t, roulis=24 * t)
    w = 25 * e_outback(seg(f, 20, 32), 1.6) * (1 - e_in2(seg(f, 98, 103)))
    p["Wing_Left"], p["Wing_Right"] = aile(True, w), aile(False, w)
    h = 0.004 * e_io3(seg(f, 25, 40)) * (1 - e_io3(seg(f, 96, 104)))
    saut = math.sin(math.pi * seg(f, 104, 109))
    p["Crystal_Core"] = cristal(dz=h + 0.0015 * saut, tour=720 * e_io3(seg(f, 22, 106)), echelle=1 + 0.06 * saut)
    p["Crystal_Shards"] = T((0, 0, h)) @ autour(Vector((0, YC, ZC)), rot(-1080 * e_io3(seg(f, 20, 108)), "Y"))
    return p

ANIMS = [("Idle", 120, a_idle, True), ("Equip", 22, a_equip, False), ("Fire", 14, a_fire, False),
         ("Reload", 75, a_reload, False), ("Inspect", 130, a_inspect, False)]

def poser(pose):
    """pose = transformations (repère armature, autour des pivots) -> canaux locaux des os"""
    pbs = ARM.pose.bones
    arm_pose = {}
    ordre = ["Root", "Handle_Bone", "Crystal_Core", "Crystal_Shards", "Wing_Left", "Wing_Right", "Hammer_Bone", "Trigger_Bone"]
    for nom in ordre:
        b = arm_data.bones[nom]
        D_root = pose["Root"]
        if nom in ("Root", "Handle_Bone"):
            M = D_root @ b.matrix_local
        else:
            M = D_root @ pose[nom] @ b.matrix_local
        arm_pose[nom] = M
        if b.parent is None:
            basis = b.matrix_local.inverted() @ M
        else:
            rel = b.parent.matrix_local.inverted() @ b.matrix_local
            basis = rel.inverted() @ arm_pose[b.parent.name].inverted() @ M
        loc, q, sc = basis.decompose()
        pb = pbs[nom]
        pb.rotation_mode = "QUATERNION"
        prev = pb.get("_q")
        if prev is not None and Quaternion(prev).dot(q) < 0:
            q.negate()
        pb["_q"] = list(q)
        pb.location, pb.rotation_quaternion, pb.scale = loc, q, sc

prefs = bpy.context.preferences.edit
ancien_interp = prefs.keyframe_new_interpolation_type
prefs.keyframe_new_interpolation_type = "LINEAR"
ARM.animation_data_create()
ACTIONS = {}
try:
    for nom, n, fn, boucle in ANIMS:
        for pb in ARM.pose.bones:
            if "_q" in pb: del pb["_q"]
        act = bpy.data.actions.new("Gaia_" + nom)
        act.use_fake_user = True
        ARM.animation_data.action = act
        dernier = n if boucle else n - 1
        for f in range(0, dernier + 1):
            poser(fn(float(f)))
            for pb in ARM.pose.bones:
                for chemin in ("location", "rotation_quaternion", "scale"):
                    pb.keyframe_insert(data_path=chemin, frame=f, group=pb.name)
        act.frame_range = (0, dernier)
        ACTIONS[nom] = act
        tr = ARM.animation_data.nla_tracks.new()
        tr.name = nom
        try:
            st = tr.strips.new(nom, 0, act)
        except Exception as e:
            print("NLA :", e)
        tr.mute = True
        ARM.animation_data.action = None
        print("  animation %-8s %4d images" % (nom, dernier + 1))
        montrer()
finally:
    prefs.keyframe_new_interpolation_type = ancien_interp
for pb in ARM.pose.bones:
    if "_q" in pb: del pb["_q"]

def activer(nom):
    ad = ARM.animation_data
    ad.action = ACTIONS[nom]
    try:
        if ad.action_slot is None and ACTIONS[nom].slots:
            ad.action_slot = ACTIONS[nom].slots[0]
    except AttributeError:
        pass
    a, b = ACTIONS[nom].frame_range
    scene.frame_start, scene.frame_end = int(a), int(b)

TEX_OBJS = [FINAUX[g] for g in ("Handle_Frame", "Wing_Left", "Wing_Right", "Hammer", "Trigger")]

# =================================================================== UV + BAKE (headless)
def uv_atlas():
    bpy.ops.object.select_all(action="DESELECT")
    for o in TEX_OBJS:
        o.select_set(True)
    bpy.context.view_layer.objects.active = TEX_OBJS[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    try:
        bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=0.004)
    except TypeError:
        bpy.ops.uv.pack_islands(rotate=True, margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")

def bake_tout():
    TEX_MATS = [MAT[k] for k in ("Ivoire", "Obsidienne", "Grip", "OrRose")]
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    fichiers = []
    for nom, canal, nc in (("Gaia_Color", "Base Color", False), ("Gaia_Metalness", "Metallic", True),
                           ("Gaia_Roughness", "Roughness", True)):
        img = bpy.data.images.new(nom, TEX_RES, TEX_RES, alpha=False)
        img.colorspace_settings.name = "Non-Color" if nc else "sRGB"
        sauv = []
        for m in TEX_MATS:
            n, l = m.node_tree.nodes, m.node_tree.links
            tex = n.get("GA_Bake") or n.new("ShaderNodeTexImage")
            tex.name = "GA_Bake"; tex.image = img; n.active = tex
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
        bpy.ops.object.select_all(action="DESELECT")
        for o in TEX_OBJS:
            o.select_set(True)
        bpy.context.view_layer.objects.active = TEX_OBJS[0]
        bpy.ops.object.bake(type="EMIT", margin=8, use_clear=True)
        for m, b, out, e in sauv:
            m.node_tree.links.new(b.outputs[0], out.inputs["Surface"])
            m.node_tree.nodes.remove(e)
        f = os.path.join(TEX_DIR, nom + ".png")
        img.filepath_raw = f; img.file_format = "PNG"; img.save()
        fichiers.append(f)
    for m in TEX_MATS:
        x = m.node_tree.nodes.get("GA_Bake")
        if x: m.node_tree.nodes.remove(x)
    return fichiers

# =================================================================== RENDUS
def rendus():
    for moteur in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scene.render.engine = moteur; break
        except TypeError:
            continue
    try: scene.eevee.taa_render_samples = 48
    except Exception: pass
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
    try:
        tree = bpy.data.node_groups.new("Bloom", "CompositorNodeTree")
        scene.compositing_node_group = tree
        rl = tree.nodes.new("CompositorNodeRLayers"); gl = tree.nodes.new("CompositorNodeGlare")
        for inp in gl.inputs:
            if inp.name == "Type": inp.default_value = "Bloom"
            elif inp.name in ("Strength", "Intensity"): inp.default_value = 0.5
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        tree.links.new(rl.outputs["Image"], gl.inputs["Image"]); tree.links.new(gl.outputs["Image"], out.inputs[0])
    except Exception as e:
        print("  (pas de bloom :", e, ")")
    def cam(nom, mat, fov_v=None, lens=None):
        c = bpy.data.cameras.new(nom); c.clip_start = 0.002
        if fov_v: c.sensor_fit = "VERTICAL"; c.angle_y = math.radians(fov_v)
        if lens: c.lens = lens
        o = lier(bpy.data.objects.new(nom, c)); o.matrix_world = mat
        return o
    def regard(pos, cible):
        return T(pos) @ (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    def rendre(c, f, fichier):
        scene.camera = c
        scene.frame_set(f)
        scene.render.filepath = os.path.join(REN_DIR, fichier)
        bpy.ops.render.render(write_still=True)
        return scene.render.filepath
    activer("Idle")
    rendre(cam("Cam34", regard((0.50, -0.40, 0.17), (0, -0.088, 0.012)), lens=58), 0, "gaia_34.png")
    d = Vector((-0.22, 0.03, -1)).normalized()
    u = Vector((0.06, 1, 0)); u = (u - d * u.dot(d)).normalized(); r = d.cross(u)
    Mc = Matrix(((r.x, u.x, -d.x), (r.y, u.y, -d.y), (r.z, u.z, -d.z)))
    Mg = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
    Tm = T((0.080, -0.082, -0.160)) @ (Mc @ Mg.transposed()).to_4x4() @ T(-PRISE)
    rendre(cam("CamFPS", Tm.inverted(), fov_v=80), 0, "gaia_viewmodel.png")
    rendre(cam("CamADS", regard((0, YH1 + 0.20, VISEE_Z + 0.0003), (0, -1.2, VISEE_Z + 0.0003)), fov_v=30), 0, "gaia_ads.png")
    # planche : caméra accrochée à l'arme (suit le mouvement) -> on vérifie ailes / cristal / collisions
    activer("Reload"); scene.frame_set(0)
    for pb in ARM.pose.bones:
        pb.matrix_basis = Matrix()
    bpy.context.view_layer.update()
    cp = cam("CamPlanche", regard((0.21, -0.05, 0.11), (0.012, YC, ZC + 0.004)), lens=50)
    mw = cp.matrix_world.copy()
    cp.parent = ARM; cp.parent_type = "BONE"; cp.parent_bone = "Handle_Bone"
    bpy.context.view_layer.update()
    cp.matrix_world = mw
    scene.render.resolution_x, scene.render.resolution_y = 640, 360
    images = []
    for nom, f in (("Reload", 16), ("Reload", 27), ("Reload", 47), ("Inspect", 60)):
        activer(nom)
        images.append(rendre(cp, f, "_planche_%s_%d.png" % (nom, f)))
    import numpy as np
    W, H = 640, 360
    planche = np.zeros((H * 2, W * 2, 4), dtype=np.float32)
    for i, f in enumerate(images):
        im = bpy.data.images.load(f)
        px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
        lig, col = divmod(i, 2)
        y0 = (1 - lig) * H                       # pixels Blender : origine en bas à gauche
        planche[y0:y0 + H, col * W:(col + 1) * W] = px
        bpy.data.images.remove(im)
        os.remove(f)
    out = bpy.data.images.new("planche", W * 2, H * 2, alpha=True)
    out.pixels = planche.ravel()
    out.filepath_raw = os.path.join(REN_DIR, "gaia_planche.png"); out.file_format = "PNG"; out.save()
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720

# =================================================================== EXPORTS
def exporter():
    commun = dict(apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                  add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X", path_mode="STRIP")
    bpy.ops.object.select_all(action="DESELECT")
    for o in [ARM, muzzle] + list(FINAUX.values()) + MARQ:
        o.select_set(True)
    ARM.animation_data.action = None
    for pb in ARM.pose.bones:
        pb.matrix_basis = Matrix()
    modele = os.path.join(SORTIE, "sheriff_gaia_model.fbx")
    bpy.ops.export_scene.fbx(filepath=modele, use_selection=True, object_types={"ARMATURE", "MESH", "EMPTY"},
                             use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=True, bake_anim=False, **commun)
    fichiers = [modele]
    for nom in ACTIONS:
        activer(nom)
        bpy.ops.object.select_all(action="DESELECT")
        ARM.select_set(True)
        f = os.path.join(ANIM_DIR, nom + ".fbx")
        bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={"ARMATURE"}, bake_anim=True,
                                 bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False,
                                 bake_anim_force_startend_keying=True, bake_anim_step=1.0,
                                 bake_anim_simplify_factor=0.0, **commun)
        fichiers.append(f)
    return fichiers

if EN_DIRECT:
    for lc in bpy.context.view_layer.layer_collection.children:      # autres collections masquées (pas supprimées)
        if lc.collection != COLL:
            lc.exclude = True
    for nom, pos, e, t, c in (("GA_Lampe_Cle", (0.45, -0.05, 0.40), 5, 0.35, (1, 0.96, 0.9)),
                              ("GA_Lampe_Contre", (-0.35, -0.30, 0.25), 3, 0.5, (0.75, 0.85, 1)),
                              ("GA_Lampe_Bas", (0.20, 0.40, -0.10), 1.0, 0.4, (1, 1, 1)),
                              ("GA_Lampe_Dessus", (0, -0.1, 0.55), 2.5, 1.2, (1, 1, 1))):
        d = bpy.data.lights.new(nom, "AREA"); d.energy, d.size, d.color = e, t, c
        o = lier(bpy.data.objects.new(nom, d)); o.location = pos
        o.rotation_euler = (Vector((0, -0.09, 0.03)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    activer("Idle")
    scene.frame_set(0)
    bpy.ops.object.select_all(action="DESELECT")
    try:
        for win in bpy.context.window_manager.windows:
            for area in win.screen.areas:
                if area.type == "VIEW_3D":
                    with bpy.context.temp_override(window=win, screen=win.screen, area=area):
                        if not bpy.context.screen.is_animation_playing:
                            bpy.ops.screen.animation_play()
                    raise StopIteration
    except StopIteration:
        pass
    except Exception as e:
        print("lecture auto impossible :", e)
    print("Sheriff Gaia (en direct) :", TRIS, "triangles - Idle en lecture")
else:
    uv_atlas()
    tex = bake_tout()
    if os.environ.get("SANS_RENDU") != "1":
        rendus()
    fx = exporter()
    activer("Idle")
    blend = os.path.join(SORTIE, "sheriff_gaia.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("\n=== FICHIERS ===")
    for f in tex + fx + [blend]:
        print("  ", f)
    print("TOTAL TRIANGLES :", TRIS)
