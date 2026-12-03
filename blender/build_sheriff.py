"""
SIX SHOTS — Sheriff « Neo-Cyber Tactical Luxury » (revolver lourd, skin haut de gamme).

Lancer (headless) :
  blender --background --factory-startup --python build_sheriff.py -- <dossier_sortie>
En direct (MCP) : exec dans le Blender ouvert du user -> collection « Sheriff_NeoCyber » (pas de bake ni d'export).

Sorties (dans <dossier_sortie>, par défaut blender/neo_cyber) :
  Sheriff_NeoCyber.blend, Sheriff_NeoCyber.fbx,
  textures/Sheriff_Color.png, _Metalness.png, _Roughness.png, _Normal.png (2048, un seul atlas UV partagé),
  rendus/neo_34.png, neo_viewmodel.png, neo_ads.png

Unités : mètres (arme ~0.33 m). Export FBX : 1 m = 1/0.28 stud (échelle réaliste Roblox).
Convention (la même que sheriff.py) : X = flanc gauche de l'arme (celui que voit la caméra en jeu),
-Y = vers l'avant (canon), Z = haut. À l'export : canon -> -Z Roblox, haut -> +Y.

Objets (pivots sur les axes mécaniques) :
  Handle_Frame        carcasse + crosse + canon + rail + viseurs (pivot = prise de la main)
  Barillet_Cylinder   barillet squelettique (pivot = son axe ; « Barillet* » tourne en jeu)
  Barillet_Neon_Core  noyau énergétique au centre du barillet (tourne avec lui)
  Chien_Hammer        chien (pivot = son axe ; « *Chien* » bascule en jeu)
  Chien_Neon          rainure lumineuse du chien
  Trigger             détente (pivot = son axe du haut)
  Crane               support du barillet (pivot = axe de la tige)
  Neon_Lueurs         rainures émissives du canon / carcasse / évents + points des viseurs
  Marqueur_*          repères lus par le serveur (Bout, Prise, Haut, Centre, Visee, AxeChien)
  MuzzlePoint         Empty au bout du canon (VFX)
Les pièces « Neon* » ne sont pas texturées : le jeu leur met le matériau Neon à la couleur du skin.
"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RACINE = r"C:\Users\User\Documents\SixShots\blender"
SORTIE = args[0] if args else os.path.join(RACINE, "neo_cyber")
TEX_DIR = os.path.join(SORTIE, "textures")
REN_DIR = os.path.join(SORTIE, "rendus")
for d in (SORTIE, TEX_DIR, REN_DIR):
    os.makedirs(d, exist_ok=True)
TEX_RES = int(os.environ.get("TEX_RES", "2048"))
STUD = 0.28                                    # 1 stud Roblox ~ 0.28 m

EN_DIRECT = not bpy.app.background
if not EN_DIRECT:
    bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

if EN_DIRECT:
    COLL = bpy.data.collections.get("Sheriff_NeoCyber") or bpy.data.collections.new("Sheriff_NeoCyber")
    if COLL.name not in scene.collection.children:
        scene.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o)
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == COLL:
            lc.exclude = False
            bpy.context.view_layer.active_layer_collection = lc
        else:
            lc.hide_viewport = True
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
else:
    COLL = scene.collection

def montrer(pause=0.03):
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass

# =================================================================== MATÉRIAUX (procéduraux -> bakés)
def _nodes(m):
    try:
        m.use_nodes = True
    except Exception:
        pass
    return m.node_tree.nodes, m.node_tree.links

def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

def mat_base(nom, rgb, metal, rough):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    nodes, links = _nodes(m)
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1)
    m.metallic, m.roughness = metal, rough
    return m

def coords_objet(nodes, links, echelle):
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = echelle
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]

def bruit_vers(nodes, links, vec, echelle_bruit, a, b, socket):
    """bruit procédural -> valeur entre a et b branchée sur socket"""
    nz = nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = echelle_bruit
    nz.inputs["Detail"].default_value = 6
    links.new(vec, nz.inputs["Vector"])
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.3
    mr.inputs["From Max"].default_value = 0.7
    mr.inputs["To Min"].default_value = a
    mr.inputs["To Max"].default_value = b
    links.new(nz.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], socket)
    return mr

def bosse(nodes, links, hauteur, force, distance):
    bp = nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = force
    bp.inputs["Distance"].default_value = distance
    links.new(hauteur, bp.inputs["Height"])
    return bp

def m_titane():
    """corps : titane noir mat satiné (micro-grain)"""
    m = mat_base("NC_Titane", (0.032, 0.033, 0.036), 0.85, 0.42)
    n, l = _nodes(m); b = _bsdf(m)
    v = coords_objet(n, l, (1, 1, 1))
    bruit_vers(n, l, v, 900, 0.36, 0.48, b.inputs["Roughness"])
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2500
    l.new(v, nz.inputs["Vector"])
    bp = bosse(n, l, nz.outputs["Fac"], 0.08, 0.0002)
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def m_brosse(nom, rgb, rmin, rmax):
    """métal brossé le long du canon (axe Y)"""
    m = mat_base(nom, rgb, 1.0, (rmin + rmax) / 2)
    n, l = _nodes(m); b = _bsdf(m)
    v = coords_objet(n, l, (500, 6, 500))
    bruit_vers(n, l, v, 1.0, rmin, rmax, b.inputs["Roughness"])
    nz = n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0
    l.new(v, nz.inputs["Vector"])
    bp = bosse(n, l, nz.outputs["Fac"], 0.05, 0.0002)
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def m_caoutchouc():
    """crosse : caoutchouc noir à losanges en relief (pyramides), pas 3.2 mm"""
    m = mat_base("NC_Caoutchouc", (0.022, 0.022, 0.024), 0.0, 0.82)
    n, l = _nodes(m); b = _bsdf(m)
    k = 1 / 0.0032
    tc = n.new("ShaderNodeTexCoord")
    sp = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sp.inputs["Vector"])
    def op(t, a, bb=None, val=None):
        x = n.new("ShaderNodeMath"); x.operation = t
        if isinstance(a, float): x.inputs[0].default_value = a
        else: l.new(a, x.inputs[0])
        if bb is not None:
            if isinstance(bb, float): x.inputs[1].default_value = bb
            else: l.new(bb, x.inputs[1])
        return x.outputs[0]
    yz = op("ADD", sp.outputs["Y"], sp.outputs["Z"])
    u = op("MULTIPLY", op("ADD", yz, sp.outputs["X"]), k)
    v = op("MULTIPLY", op("ADD", op("SUBTRACT", sp.outputs["Y"], sp.outputs["Z"]), sp.outputs["X"]), k)
    du = op("ABSOLUTE", op("SUBTRACT", op("FRACT", u), 0.5))
    dv = op("ABSOLUTE", op("SUBTRACT", op("FRACT", v), 0.5))
    h = op("SUBTRACT", 0.5, op("MAXIMUM", du, dv))          # pyramide : 0.5 au sommet, 0 dans les creux
    bp = bosse(n, l, h, 0.9, 0.0007)
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    # creux un peu plus sombres et plus rugueux
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.25
    mr.inputs["To Min"].default_value = 0.012; mr.inputs["To Max"].default_value = 0.03
    l.new(h, mr.inputs["Value"])
    cr = n.new("ShaderNodeCombineColor")
    for i in range(3):
        l.new(mr.outputs["Result"], cr.inputs[i])
    l.new(cr.outputs[0], b.inputs["Base Color"])
    return m

def m_neon():
    m = bpy.data.materials.get("NC_Neon") or bpy.data.materials.new("NC_Neon")
    n, l = _nodes(m)
    for x in list(n):
        if x.type != "OUTPUT_MATERIAL":
            n.remove(x)
    out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    e = n.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (0.0, 0.78, 1.0, 1)
    e.inputs["Strength"].default_value = 14.0
    l.new(e.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (0.0, 0.78, 1.0, 1)
    return m

MAT = {
    "Titane": m_titane(),
    "Acier": m_brosse("NC_AcierBrosse", (0.20, 0.205, 0.215), 0.24, 0.36),
    "Or": m_brosse("NC_OrChampagne", (0.83, 0.64, 0.40), 0.20, 0.30),
    "Caoutchouc": m_caoutchouc(),
    "Neon": m_neon(),
}
MAT["Repere"] = mat_base("NC_Repere", (1, 0, 1), 0, 1)

# =================================================================== OUTILS GÉOMÉTRIE
PIECES = []          # (objet, groupe) -> fusionnés par groupe à la fin
CUTTERS = []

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
    """polygone extrudé : pts (u, v) ; axe X -> pts = (y, z) ; axe Y -> pts = (x, z) ; axe Z -> pts = (x, y)"""
    def P(u, v, w):
        if axe == "X": return (w, u, v)
        if axe == "Y": return (u, w, v)
        return (u, v, w)
    vs0 = [bm.verts.new(P(u, v, a0)) for (u, v) in pts]
    vs1 = [bm.verts.new(P(u, v, a1)) for (u, v) in pts]
    bm.faces.new(vs0)
    bm.faces.new(list(reversed(vs1)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))

def bm_boite(bm, mini, maxi):
    c = [(mini[0] + maxi[0]) / 2, (mini[1] + maxi[1]) / 2, (mini[2] + maxi[2]) / 2]
    t = [maxi[i] - mini[i] for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))

def bm_cyl(bm, r, y0, y1, centre_xz, seg=24, axe="Y", rot=0.0):
    """cylindre le long de Y (ou X) entre y0 et y1"""
    L = abs(y1 - y0)
    if axe == "Y":
        M = Matrix.Translation((centre_xz[0], (y0 + y1) / 2, centre_xz[1])) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Rotation(rot, 4, "Z")
    else:  # axe X : centre_xz = (y, z)
        M = Matrix.Translation(((y0 + y1) / 2, centre_xz[0], centre_xz[1])) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(rot, 4, "Z")
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=L, matrix=M)

def piece(nom, construire, groupe, mat, biseau=0.0008, segs=1, angle=30):
    bm = bmesh.new()
    construire(bm)
    o = obj_bm(nom, bm)
    o.data.materials.append(MAT[mat])
    for p in o.data.polygons:
        p.use_smooth = True
    o["biseau"] = (biseau, segs, angle)
    PIECES.append((o, groupe))
    montrer()
    return o

def couper(o, construire):
    bm = bmesh.new()
    construire(bm)
    c = obj_bm(o.name + "_coupe", bm)
    c.data.materials.append(o.data.materials[0])      # sinon le booléen ajoute un emplacement vide
    c.display_type = "WIRE"
    c.hide_render = True
    m = o.modifiers.new("Coupe", "BOOLEAN")
    m.operation = "DIFFERENCE"
    try:
        m.solver = "EXACT"
    except TypeError:
        pass
    try:
        m.use_self = True
    except Exception:
        pass
    m.object = c
    if EN_DIRECT:
        c.hide_set(True)
    CUTTERS.append(c)
    montrer()

# =================================================================== COTES (mètres)
ZB = 0.060                  # axe du canon
R_CYL = 0.0215              # rayon du barillet
OFF_CH = 0.0135             # rayon des chambres
ZC = ZB - OFF_CH            # axe du barillet (chambre du haut alignée sur le canon)
CY0, CY1 = -0.039, 0.003    # barillet de l'avant à l'arrière
YC = (CY0 + CY1) / 2
DEMI = 0.0165               # demi-épaisseur de la carcasse (le barillet déborde : 0.0215)
Y_BOUCHE = -0.232           # bouche du canon
TOP = 0.082                 # dessus du pont
PRISE = Vector((0, 0.028, -0.014))
AXE_CHIEN = Vector((0, 0.021, 0.041))
AXE_DETENTE = Vector((0, -0.0075, 0.0115))
AXE_CRANE = Vector((0, -0.050, 0.019))
VISEE_Z = 0.0935            # haut du guidon = haut des montants de la hausse

# ------------------------------------------------------------------ 1) carcasse (titane)
def carcasse(bm):
    bm_prisme(bm, [
        (0.024, TOP), (-0.054, TOP), (-0.062, 0.074), (-0.062, 0.016), (-0.050, 0.010),
        (0.004, 0.010), (0.014, 0.006), (0.032, 0.018), (0.044, 0.040), (0.043, 0.064), (0.034, 0.078),
    ], -DEMI, DEMI)
cadre = piece("Carcasse", carcasse, "Handle_Frame", "Titane", biseau=0.0012)
couper(cadre, lambda bm: (
    bm_boite(bm, (-0.03, -0.0445, 0.0225), (0.03, 0.0052, 0.0725)),            # fenêtre du barillet
    bm_boite(bm, (-0.0048, 0.012, 0.046), (0.0048, 0.050, 0.095)),              # fente du chien
    bm_boite(bm, (DEMI - 0.0012, -0.052, 0.0738), (0.03, 0.012, 0.0762)),       # rainure néon flanc gauche
    bm_boite(bm, (-0.03, -0.052, 0.0738), (-DEMI + 0.0012, 0.012, 0.0762)),     # rainure néon flanc droit
    bm_boite(bm, (DEMI - 0.0010, -0.058, 0.026), (0.03, -0.049, 0.064)),        # usinage avant (flanc gauche)
    bm_boite(bm, (-0.03, -0.058, 0.026), (-DEMI + 0.0010, -0.049, 0.064)),
))

# ------------------------------------------------------------------ 2) crosse (caoutchouc à losanges)
def crosse(bm):
    bm_prisme(bm, [
        (0.008, 0.010), (0.016, -0.014), (0.023, -0.022), (0.021, -0.034), (0.027, -0.046), (0.031, -0.052),
        (0.029, -0.064), (0.034, -0.076), (0.037, -0.082), (0.035, -0.094), (0.036, -0.103),
        (0.046, -0.110), (0.064, -0.109), (0.076, -0.102), (0.077, -0.080), (0.068, -0.040),
        (0.058, -0.004), (0.050, 0.026), (0.044, 0.040), (0.030, 0.018),
    ], -0.0185, 0.0185)
piece("Crosse", crosse, "Handle_Frame", "Caoutchouc", biseau=0.0055, segs=2, angle=25)
# capot de crosse (or) + médaillons
piece("CapotCrosse", lambda bm: bm_prisme(bm, [
    (0.033, -0.104), (0.046, -0.1125), (0.064, -0.1115), (0.078, -0.104), (0.0785, -0.100),
    (0.064, -0.106), (0.046, -0.107), (0.034, -0.100)], -0.0170, 0.0170), "Handle_Frame", "Or", biseau=0.0008)
for sx in (1, -1):
    piece("Medaillon", lambda bm, sx=sx: bm_cyl(bm, 0.0055, sx * 0.0178, sx * 0.0192, (0.050, -0.050), seg=16, axe="X"),
          "Handle_Frame", "Or", biseau=0.0005)

# ------------------------------------------------------------------ 3) pontet (titane)
pontet = piece("Pontet", lambda bm: bm_prisme(bm, [
    (-0.041, 0.012), (-0.045, -0.004), (-0.036, -0.024), (-0.012, -0.028), (0.008, -0.020),
    (0.016, 0.004), (0.010, 0.010)], -0.0052, 0.0052), "Handle_Frame", "Titane", biseau=0.0012, angle=40)
couper(pontet, lambda bm: bm_prisme(bm, [
    (-0.036, 0.011), (-0.039, -0.003), (-0.032, -0.019), (-0.012, -0.022), (0.004, -0.016),
    (0.009, 0.002), (0.004, 0.011)], -0.01, 0.01))

# ------------------------------------------------------------------ 4) canon polygonal + évents + rail
HW, HH, CH = 0.0135, 0.0135, 0.0050
octo = [(HW - CH, HH), (-HW + CH, HH), (-HW, HH - CH), (-HW, -HH + CH),
        (-HW + CH, -HH), (HW - CH, -HH), (HW, -HH + CH), (HW, HH - CH)]
canon = piece("Canon", lambda bm: bm_prisme(bm, [(x, z + ZB) for x, z in octo], -0.042, Y_BOUCHE, axe="Y"),
              "Handle_Frame", "Titane", biseau=0.0009)
VENTS = [(-0.070 - i * 0.019, -0.081 - i * 0.019) for i in range(7)]
couper(canon, lambda bm: (
    bm_cyl(bm, 0.0058, Y_BOUCHE - 0.01, Y_BOUCHE + 0.026, (0, ZB), seg=20),          # âme
    bm_boite(bm, (HW - 0.0012, -0.062, ZB - 0.0011), (0.03, -0.208, ZB + 0.0011)),     # rainure néon gauche
    bm_boite(bm, (-0.03, -0.062, ZB - 0.0011), (-HW + 0.0012, -0.208, ZB + 0.0011)),   # rainure néon droite
    [bm_boite(bm, (-0.0062, a, ZB + HH - 0.0016), (0.0062, b, ZB + 0.03)) for a, b in VENTS],
))
bande = piece("Bande", lambda bm: bm_boite(bm, (-0.0058, -0.046, ZB + HH - 0.0004), (0.0058, -0.224, ZB + HH + 0.0058)),
              "Handle_Frame", "Acier", biseau=0.0007)
couper(bande, lambda bm: [bm_boite(bm, (-0.0062, a, ZB + HH - 0.002), (0.0062, b, ZB + 0.03)) for a, b in VENTS])
# lèvres or des évents (premier et dernier)
LUG_B = ZB - HH - 0.0145
lug = piece("SousCanon", lambda bm: bm_prisme(bm, [
    (-0.050, ZB - HH + 0.004), (-0.050, LUG_B + 0.003), (-0.054, LUG_B), (-0.214, LUG_B), (-0.227, LUG_B + 0.007),
    (-0.227, ZB - HH + 0.004)], -0.0118, 0.0118), "Handle_Frame", "Titane", biseau=0.0010)
couper(lug, lambda bm: (
    bm_boite(bm, (0.0106, -0.080, LUG_B + 0.0045), (0.03, -0.200, LUG_B + 0.0063)),     # rainures néon du sous-canon
    bm_boite(bm, (-0.03, -0.080, LUG_B + 0.0045), (-0.0106, -0.200, LUG_B + 0.0063)),
))
RAIL_B = LUG_B - 0.0055
rail = piece("Rail", lambda bm: bm_prisme(bm, [
    (-0.0098, LUG_B + 0.0005), (0.0098, LUG_B + 0.0005), (0.0098, RAIL_B + 0.0018), (0.0078, RAIL_B),
    (-0.0078, RAIL_B), (-0.0098, RAIL_B + 0.0018)], -0.070, -0.206, axe="Y"), "Handle_Frame", "Acier", biseau=0.0005, angle=40)
couper(rail, lambda bm: [bm_boite(bm, (-0.02, -0.078 - i * 0.0148, RAIL_B - 0.001), (0.02, -0.0835 - i * 0.0148, RAIL_B + 0.0032))
                         for i in range(9)])
# bague or près de la bouche
piece("BagueBouche", lambda bm: bm_prisme(bm, [(x * 1.07, z * 1.07 + ZB) for x, z in octo], -0.2165, -0.2225, axe="Y"),
      "Handle_Frame", "Or", biseau=0.0005)

# ------------------------------------------------------------------ 5) viseurs (fins, dégagés)
YH0, YH1 = 0.006, 0.0235
piece("BaseHausse", lambda bm: bm_prisme(bm, [(-0.0080, TOP - 0.0005), (0.0080, TOP - 0.0005), (0.0070, TOP + 0.0032),
      (-0.0070, TOP + 0.0032)], YH0, YH1, axe="Y"), "Handle_Frame", "Acier", biseau=0.0005)
for sx in (1, -1):
    piece("MontantHausse", lambda bm, sx=sx: bm_prisme(bm, [
        (sx * 0.0026, TOP + 0.003), (sx * 0.0068, TOP + 0.003), (sx * 0.0062, VISEE_Z), (sx * 0.0026, VISEE_Z)],
        YH0 + 0.003, YH1, axe="Y"), "Handle_Frame", "Acier", biseau=0.0004)
GY0, GY1 = -0.2125, -0.2235
piece("Guidon", lambda bm: bm_prisme(bm, [(GY1, ZB + HH + 0.005), (GY0 - 0.004, ZB + HH + 0.005), (GY0, VISEE_Z - 0.0035),
      (GY0, VISEE_Z), (GY1 + 0.0035, VISEE_Z)], -0.00125, 0.00125), "Handle_Frame", "Acier", biseau=0.0003, angle=40)

# ------------------------------------------------------------------ 6) détails or : loquet, vis, joint
piece("Loquet", lambda bm: bm_prisme(bm, [(0.006, 0.050), (0.019, 0.050), (0.021, 0.055), (0.019, 0.060), (0.006, 0.060)],
      DEMI - 0.001, DEMI + 0.0022), "Handle_Frame", "Or", biseau=0.0006)
for (y, z) in ((0.034, 0.030), (-0.020, 0.016), (-0.054, 0.020)):
    for sx in (1, -1):
        piece("Vis", lambda bm, y=y, z=z, sx=sx: bm_cyl(bm, 0.0022, sx * (DEMI - 0.0003), sx * (DEMI + 0.0006), (y, z), seg=12, axe="X"),
              "Handle_Frame", "Or", biseau=0.0003)

# ------------------------------------------------------------------ 7) néons (rainures + points des viseurs)
def neons(bm):
    for sx in (1, -1):
        bm_boite(bm, (sx * (DEMI - 0.0011), -0.051, 0.0742) if sx > 0 else (-DEMI + 0.0003, -0.051, 0.0742),
                 (DEMI - 0.0003, 0.011, 0.0758) if sx > 0 else (-DEMI + 0.0011, 0.011, 0.0758))
        bm_boite(bm, (HW - 0.0011, -0.063, ZB - 0.0007) if sx > 0 else (-HW + 0.0003, -0.063, ZB - 0.0007),
                 (HW - 0.0003, -0.207, ZB + 0.0007) if sx > 0 else (-HW + 0.0011, -0.207, ZB + 0.0007))
        bm_boite(bm, (0.0108, -0.081, LUG_B + 0.0049) if sx > 0 else (-0.0114, -0.081, LUG_B + 0.0049),
                 (0.0114, -0.199, LUG_B + 0.0059) if sx > 0 else (-0.0108, -0.199, LUG_B + 0.0059))
        bm_boite(bm, (sx * 0.0044 - 0.0008, YH1 - 0.0002, VISEE_Z - 0.0034), (sx * 0.0044 + 0.0008, YH1 + 0.0004, VISEE_Z - 0.0016))
    bm_boite(bm, (-0.0032, VENTS[0][0] + 0.002, ZB + HH - 0.0024), (0.0032, VENTS[-1][1] - 0.002, ZB + HH - 0.0014))   # fond des évents
    bm_boite(bm, (-0.0008, GY0 - 0.0004, VISEE_Z - 0.0030), (0.0008, GY0 + 0.0003, VISEE_Z - 0.0008))                  # point du guidon
piece("Neon_Lueurs", neons, "Neon_Lueurs", "Neon", biseau=0.0)

# ------------------------------------------------------------------ 8) barillet squelettique + noyau
def barillet(bm):
    bm_cyl(bm, R_CYL, CY0 + 0.003, CY1, (0, ZC), seg=30, rot=math.pi / 30)
barillet_o = piece("Barillet", barillet, "Barillet_Cylinder", "Acier", biseau=0.0009, angle=35)
def coupes_barillet(bm):
    bm_cyl(bm, 0.0088, CY0 - 0.01, CY1 + 0.01, (0, ZC), seg=18)                                  # centre évidé (montre le noyau)
    for i in range(6):
        a = math.radians(60 * i)                     # chambres (côté arrière et avant, peu profondes)
        cx, cz = math.sin(a) * OFF_CH, math.cos(a) * OFF_CH + ZC
        bm_cyl(bm, 0.0047, CY0 - 0.01, CY0 + 0.008, (cx, cz), seg=10)
        b = a + math.radians(30)                     # cannelures entre les chambres
        fx, fz = math.sin(b) * (R_CYL + 0.0008), math.cos(b) * (R_CYL + 0.0008) + ZC
        bm_cyl(bm, 0.0062, CY0 + 0.009, CY1 - 0.007, (fx, fz), seg=10)
        # fenêtres radiales au fond des cannelures -> on voit le noyau
        L = 0.0042
        M = Matrix.Translation((0, (CY0 + CY1) / 2 + 0.001, ZC)) @ Matrix.Rotation(-b, 4, "Y")
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co = M @ Vector((v.co.x * L, v.co.y * 0.020, 0.0135 + v.co.z * 0.012))
couper(barillet_o, coupes_barillet)
piece("BagueBarillet", lambda bm: bm_cyl(bm, R_CYL - 0.0004, CY0, CY0 + 0.003, (0, ZC), seg=30, rot=math.pi / 30),
      "Barillet_Cylinder", "Or", biseau=0.0004)
piece("Noyau", lambda bm: (bm_cyl(bm, 0.0080, CY0 + 0.002, CY1 - 0.002, (0, ZC), seg=16)),
      "Barillet_Neon_Core", "Neon", biseau=0.0)
piece("Axe", lambda bm: bm_cyl(bm, 0.0030, CY0 - 0.0005, CY1 - 0.001, (0, ZC), seg=12), "Barillet_Cylinder", "Or", biseau=0.0003)

# ------------------------------------------------------------------ 9) crane (support basculant)
def crane(bm):
    bm_cyl(bm, 0.0034, -0.0598, -0.0405, (0, AXE_CRANE.z), seg=12)
    bm_prisme(bm, [(-0.0040, AXE_CRANE.z - 0.003), (0.0040, AXE_CRANE.z - 0.003), (0.0046, ZC), (-0.0046, ZC)],
              -0.0445, -0.0400, axe="Y")
piece("Crane", crane, "Crane", "Acier", biseau=0.0004)

# ------------------------------------------------------------------ 10) chien + rainure lumineuse
piece("Chien", lambda bm: bm_prisme(bm, [
    (0.014, 0.034), (0.027, 0.032), (0.035, 0.052), (0.046, 0.070), (0.058, 0.077), (0.062, 0.082),
    (0.057, 0.0860), (0.045, 0.0850), (0.032, 0.080), (0.020, 0.071), (0.012, 0.056)], -0.0040, 0.0040),
    "Chien_Hammer", "Acier", biseau=0.0006, angle=35)
def ligne_chien(bm):
    for s in (1, -1):
        bm_prisme(bm, [(0.025, 0.047), (0.028, 0.046), (0.047, 0.0755), (0.044, 0.0770)],
                  s * 0.0034, s * 0.0041)
piece("Chien_Neon", ligne_chien, "Chien_Neon", "Neon", biseau=0.0)

# ------------------------------------------------------------------ 11) détente (or)
piece("Detente", lambda bm: bm_prisme(bm, [
    (-0.0110, 0.0120), (-0.0040, 0.0120), (-0.0040, 0.0010), (-0.0058, -0.0090), (-0.0102, -0.0148),
    (-0.0150, -0.0158), (-0.0124, -0.0098), (-0.0108, 0.0000)], -0.0032, 0.0032),
    "Trigger", "Or", biseau=0.0006, angle=35)

# =================================================================== FIGER (booléens, biseaux, normales pondérées)
deps = None
for o, g in PIECES:
    b, s, a = o["biseau"]
    if b > 0:
        m = o.modifiers.new("Biseau", "BEVEL")
        m.width = b
        m.segments = int(s)
        m.limit_method = "ANGLE"
        m.angle_limit = math.radians(a)
        m.use_clamp_overlap = True
        try:
            m.harden_normals = True
        except Exception:
            pass
        w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
        w.keep_sharp = True
        w.weight = 50
    t = o.modifiers.new("Tri", "TRIANGULATE")
    t.min_vertices = 5
    try:
        t.keep_custom_normals = True
    except Exception:
        pass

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

PIVOTS = {
    "Handle_Frame": PRISE, "Neon_Lueurs": PRISE,
    "Barillet_Cylinder": Vector((0, YC, ZC)), "Barillet_Neon_Core": Vector((0, YC, ZC)),
    "Chien_Hammer": AXE_CHIEN, "Chien_Neon": AXE_CHIEN,
    "Trigger": AXE_DETENTE, "Crane": AXE_CRANE,
}
FINAUX = {}
for g, objs in groupes.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active
    j.name = g
    j.data.name = g
    p = PIVOTS[g]
    j.data.transform(Matrix.Translation(-p))
    j.location = p
    FINAUX[g] = j
montrer()

# ------------------------------------------------------------------ marqueurs pour le jeu + MuzzlePoint
def marqueur(nom, pos):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.003)
    o = obj_bm("Marqueur_" + nom, bm)
    o.location = pos
    o.data.materials.append(MAT["Repere"])
    o.hide_render = True
    return o
MARQ = [
    marqueur("Bout", (0, Y_BOUCHE + 0.003, ZB)),
    marqueur("Prise", tuple(PRISE)),
    marqueur("Haut", (0, PRISE.y, PRISE.z + 0.12)),
    marqueur("Centre", (0, YC, ZC)),
    marqueur("Visee", (0, YH1, VISEE_Z)),
    marqueur("AxeChien", tuple(AXE_CHIEN)),
]
muzzle = bpy.data.objects.new("MuzzlePoint", None)
muzzle.empty_display_type = "SINGLE_ARROW"
muzzle.empty_display_size = 0.02
muzzle.location = (0, Y_BOUCHE, ZB)
muzzle.rotation_euler = (math.radians(90), 0, 0)      # flèche Z de l'empty -> -Y (sortie du canon)
lier(muzzle)

# ------------------------------------------------------------------ comptage des triangles
TRIS = 0
print("\n=== SIX SHOTS — Sheriff Neo-Cyber : triangles ===")
for g, o in FINAUX.items():
    t = sum(len(p.vertices) - 2 for p in o.data.polygons)
    TRIS += t
    print("  %-20s %6d tris   pivot %s" % (g, t, tuple(round(v, 4) for v in o.location)))
print("  %-20s %6d tris" % ("TOTAL", TRIS))
if TRIS > 8000:
    print("  !!! AU-DESSUS DU BUDGET (8000)")

TEX_OBJS = [FINAUX[g] for g in ("Handle_Frame", "Barillet_Cylinder", "Chien_Hammer", "Trigger", "Crane")]
NEON_OBJS = [FINAUX[g] for g in ("Neon_Lueurs", "Barillet_Neon_Core", "Chien_Neon")]

# =================================================================== UV (un atlas partagé, sans chevauchement)
def uv_atlas():
    bpy.ops.object.select_all(action="DESELECT")
    for o in TEX_OBJS:
        o.select_set(True)
    bpy.context.view_layer.objects.active = TEX_OBJS[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.002, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    try:
        bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=0.003)
    except TypeError:
        bpy.ops.uv.pack_islands(rotate=True, margin=0.003)
    bpy.ops.object.mode_set(mode="OBJECT")
uv_atlas()

# =================================================================== BAKE PBR (headless seulement)
TEX_MATS = [MAT[k] for k in ("Titane", "Acier", "Or", "Caoutchouc")]

def nouvelle_image(nom, non_color):
    img = bpy.data.images.get(nom)
    if img:
        bpy.data.images.remove(img)
    img = bpy.data.images.new(nom, TEX_RES, TEX_RES, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    return img

def baker(type_bake, img, canal=None):
    sauv = []
    for m in TEX_MATS:
        n, l = m.node_tree.nodes, m.node_tree.links
        tex = n.get("NC_Bake") or n.new("ShaderNodeTexImage")
        tex.name = "NC_Bake"
        tex.image = img
        n.active = tex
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
    bpy.ops.object.select_all(action="DESELECT")
    for o in TEX_OBJS:
        o.select_set(True)
    bpy.context.view_layer.objects.active = TEX_OBJS[0]
    kw = dict(type=type_bake, margin=8, use_clear=True)
    if type_bake == "NORMAL":
        kw.update(normal_space="TANGENT")
    bpy.ops.object.bake(**kw)
    for m, b, out, e in sauv:
        m.node_tree.links.new(b.outputs[0], out.inputs["Surface"])
        m.node_tree.nodes.remove(e)

def bake_tout():
    try:
        scene.render.engine = "CYCLES"
    except TypeError as e:
        print("Cycles indisponible :", e)
        return []
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    scene.render.bake.margin = 8
    fichiers = []
    for nom, canal, nc, typ in (("Sheriff_Color", "Base Color", False, "EMIT"),
                                ("Sheriff_Metalness", "Metallic", True, "EMIT"),
                                ("Sheriff_Roughness", "Roughness", True, "EMIT"),
                                ("Sheriff_Normal", None, True, "NORMAL")):
        t = time.time()
        img = nouvelle_image(nom, nc)
        baker(typ, img, canal)
        f = os.path.join(TEX_DIR, nom + ".png")
        img.filepath_raw = f
        img.file_format = "PNG"
        img.save()
        fichiers.append(f)
        print("  bake %-18s %.1f s" % (nom, time.time() - t))
    for m in TEX_MATS:                      # le nœud de bake ne doit pas rester actif
        x = m.node_tree.nodes.get("NC_Bake")
        if x:
            m.node_tree.nodes.remove(x)
    return fichiers

# =================================================================== RENDUS DE CONTRÔLE
def rendus():
    for moteur in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES"):
        try:
            scene.render.engine = moteur
            break
        except TypeError:
            continue
    try:
        scene.eevee.taa_render_samples = 48
    except Exception:
        pass
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = 64
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    w = bpy.data.worlds.new("Studio")
    scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.055, 0.062, 0.075, 1)
    bg.inputs[1].default_value = 1.0
    def lampe(pos, energie, taille, couleur=(1, 1, 1), cible=(0, -0.09, 0.03)):
        d = bpy.data.lights.new("L", "AREA")
        d.energy, d.size, d.color = energie, taille, couleur
        o = lier(bpy.data.objects.new("L", d))
        o.location = pos
        o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    lampe((0.45, -0.05, 0.40), 9, 0.35, (1.0, 0.96, 0.9))        # clé (côté gauche de l'arme, au-dessus)
    lampe((-0.35, -0.30, 0.25), 5, 0.5, (0.75, 0.85, 1.0))       # contre-jour froid
    lampe((0.20, 0.40, -0.10), 1.5, 0.4)                            # débouchage arrière bas
    lampe((0.0, -0.1, 0.55), 4, 1.2)                              # dessus (reflets du canon)
    # bloom via le compositeur (si disponible)
    try:
        tree = bpy.data.node_groups.new("Bloom", "CompositorNodeTree")
        scene.compositing_node_group = tree
        rl = tree.nodes.new("CompositorNodeRLayers")
        gl = tree.nodes.new("CompositorNodeGlare")
        for inp in gl.inputs:
            if inp.name == "Type":
                inp.default_value = "Bloom"
            elif inp.name in ("Strength", "Intensity"):
                inp.default_value = 0.6
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
        tree.links.new(gl.outputs["Image"], out.inputs[0])
    except Exception as e:
        print("  (pas de bloom :", e, ")")

    def cam(nom, mat, fov_v=None, lens=None):
        c = bpy.data.cameras.new(nom)
        c.clip_start = 0.002
        if fov_v:
            c.sensor_fit = "VERTICAL"
            c.angle_y = math.radians(fov_v)
        if lens:
            c.lens = lens
        o = lier(bpy.data.objects.new(nom, c))
        o.matrix_world = mat
        return o
    def regard(pos, cible, roll=0.0):
        q = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y")
        return Matrix.Translation(pos) @ q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, "Z")
    def rendre(c, f):
        scene.camera = c
        scene.render.filepath = os.path.join(REN_DIR, f)
        bpy.ops.render.render(write_still=True)

    # 1) 3/4 profil, côté gauche (loquet)
    rendre(cam("Cam34", regard((0.50, -0.40, 0.17), (0, -0.088, 0.010)), lens=58), "neo_34.png")
    # 2) viewmodel : arme en bas à droite, comme en jeu (FOV vertical 80)
    d = Vector((-0.22, 0.03, -1)).normalized()             # direction du canon en repère caméra
    u = Vector((0.06, 1, 0)); u = (u - d * u.dot(d)).normalized()
    r = d.cross(u)
    Mc = Matrix(((r.x, u.x, -d.x), (r.y, u.y, -d.y), (r.z, u.z, -d.z)))   # colonnes = axes de l'arme dans la caméra
    g_r, g_u, g_b = Vector((-1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))   # droite, haut, arrière de l'arme
    Mg = Matrix(((g_r.x, g_u.x, g_b.x), (g_r.y, g_u.y, g_b.y), (g_r.z, g_u.z, g_b.z)))
    R = (Mc @ Mg.transposed()).to_4x4()
    T = Matrix.Translation((0.080, -0.082, -0.160)) @ R @ Matrix.Translation(-PRISE)
    rendre(cam("CamFPS", T.inverted(), fov_v=80), "neo_viewmodel.png")
    # 3) visée (ADS) : œil dans l'alignement hausse / guidon
    rendre(cam("CamADS", regard((0, YH1 + 0.20, VISEE_Z + 0.0004), (0, Y_BOUCHE - 1.0, VISEE_Z + 0.0004)), fov_v=30), "neo_ads.png")

# =================================================================== EXPORT
def exporter():
    bpy.ops.object.select_all(action="DESELECT")
    for o in list(FINAUX.values()) + MARQ + [muzzle]:
        o.select_set(True)
    f = os.path.join(SORTIE, "Sheriff_NeoCyber.fbx")
    bpy.ops.export_scene.fbx(
        filepath=f, use_selection=True, object_types={"MESH", "EMPTY"}, use_mesh_modifiers=True,
        mesh_smooth_type="FACE", use_tspace=True, global_scale=1.0 / STUD, apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
        path_mode="STRIP", embed_textures=False, add_leaf_bones=False,
    )
    return f

if EN_DIRECT:
    bpy.ops.object.select_all(action="DESELECT")
    montrer()
    print("Sheriff Neo-Cyber (en direct) :", TRIS, "triangles")
else:
    tex = bake_tout()
    if os.environ.get("SANS_RENDU") != "1":
        rendus()
    fbx = exporter()
    blend = os.path.join(SORTIE, "Sheriff_NeoCyber.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("\n=== FICHIERS ===")
    for f in tex + [fbx, blend]:
        print("  ", f)
    print("TOTAL TRIANGLES :", TRIS)
