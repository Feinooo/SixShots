"""
SIX SHOTS — Sheriff « RGX HYPERCORE PRIME » (Tier Mythique / Grail — Architecture Cyber-Railgun Transparente).

Refonte radicale 100 % originale, totalement éloignée du revolver de base, pensée dès la conception
pour des animations rares haut de gamme (ailes vitrées gullwing articulées, carénage supérieur &
stabilisateur inférieur cinétiques, barillet turbine 6 cellules, chien split-blade, compteur HUD
verre flottant « 06 ») tout en restant calibrée AU MILLIMÈTRE sur le bras existant (Bras.fbx) et
le viewmodel du jeu (SHERIFF_HANCHE, LONGUEUR_SHERIFF = 2.3 studs, PRISE = (0, 0.028, -0.014)).

Architecture physique en 3 couches + pièces cinétiques séparées :
  - Couche 1 (Cœur Mécanique Interne) : canon accélérateur électromagnétique avec 7 bobines cuivre/carbone
    inclinées à 22°, anneaux plasma à la bouche, piston hydraulique cuivre apparent dans le vide d'air
    inférieur, barillet turbine 6 pales + 6 cartouches énergétiques cuivre/plasma, train de 3 micro-engrenages
    CNC cuivre/acier + volant d'inertie sur PCB sombre à pistes LED fines.
  - Couche 2 (Coque Translucide Fumée) : véritable verre trempé / polycarbonate fumé séparé :
    verrière dorsale (skylight) au-dessus du barillet visible en vue FPS, ailes latérales gullwing
    vitrées (Aile_Gauche_Verre / Aile_Droite_Verre), fenêtres d'engrenages biseautées, prisme HUD
    flottant « 06 », ailettes vitrées de stabilisateur et vitre dorsale de crosse.
  - Couche 3 (Exosquelette Facetté Furtif) : silhouette agressive en fourche avant (proue railgun
    biseautée), lame supérieure flottante ventilée (Shroud_Haut), stabilisateur inférieur relevé à 24°
    avec vide négatif traversant (Shroud_Bas), carcasse facettée 3D, chien split-blade en dérive de
    chasseur, crosse facettée à éperon/magwell cyber et détente plate match ajourée.

Système Chroma Trade/Rareté :
  CHROMA = VERT (#2BFF6E) | ROUGE (#FF2442) | BLEU (#1E90FF) | OR (#FFD026) | VIOLET (#B833FF)
  Toutes les pièces émissives contiennent « Neon » dans leur nom -> recoloration instantanée dans Roblox.

Lancer (headless) :
  blender --background --factory-startup --python build_sheriff_rgx.py -- <dossier_sortie>
  Env optionnelles : SANS_BAKE=1 | SANS_RENDU=1 | SANS_EXPORT=1 | CHROMA=VERT | SAMPLES=96
En direct (MCP) : collection dédiée « Sheriff_RGX » dans le Blender ouvert (ne touche pas aux autres collections).
"""

import bpy
import bmesh
import math
import os
import sys
import time
from mathutils import Vector, Matrix

# =================================================================== CONFIGURATION & CHROMAS
CHROMAS = {
    "VERT":   (0.008, 1.000, 0.135),   # #2BFF6E — Vert Cyber Électrique (signature RGX)
    "ROUGE":  (1.000, 0.012, 0.038),   # #FF2442 — Rouge Crimson
    "BLEU":   (0.012, 0.280, 1.000),   # #1E90FF — Bleu Cobalt
    "OR":     (1.000, 0.560, 0.010),   # #FFD026 — Or / Jaune
    "VIOLET": (0.480, 0.030, 1.000),   # #B833FF — Plasma Violet
}
CHROMA_NOM = os.environ.get("CHROMA", "VERT").upper()
LED_RGB = CHROMAS.get(CHROMA_NOM, CHROMAS["VERT"])

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RACINE = r"C:\Users\User\Documents\SixShots\blender"
SORTIE = args[0] if args else os.path.join(RACINE, "rgx")
TEX_DIR = os.path.join(SORTIE, "textures")
REN_DIR = os.path.join(SORTIE, "rendus")
BRAS_FBX = os.path.join(RACINE, "Bras.fbx")

TEX_RES = int(os.environ.get("TEX_RES", "2048"))
RENDER_SAMPLES = int(os.environ.get("SAMPLES", "96"))
STUD = 0.28  # 1 stud Roblox ~ 0.28 m

EN_DIRECT = not bpy.app.background
if not EN_DIRECT:
    bpy.ops.wm.read_factory_settings(use_empty=True)
for d in (SORTIE, TEX_DIR, REN_DIR):
    os.makedirs(d, exist_ok=True)

scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

if EN_DIRECT:
    COLL = bpy.data.collections.get("Sheriff_RGX") or bpy.data.collections.new("Sheriff_RGX")
    if COLL.name not in scene.collection.children:
        scene.collection.children.link(COLL)
    for o in list(COLL.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for lc in bpy.context.view_layer.layer_collection.children:
        if lc.collection == COLL:
            lc.exclude = False
            lc.hide_viewport = False
            bpy.context.view_layer.active_layer_collection = lc
        else:
            lc.hide_viewport = True
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
else:
    COLL = scene.collection


def montrer(pause=0.0):
    if EN_DIRECT and pause > 0:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
            time.sleep(pause)
        except Exception:
            pass


# =================================================================== MATÉRIAUX PBR + VERRE FUMÉ + NÉON
def _nodes(m):
    if not m.node_tree:
        try:
            m.use_nodes = True
        except Exception:
            pass
    return m.node_tree.nodes, m.node_tree.links


def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def _reset_mat(nom):
    m = bpy.data.materials.get(nom)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(nom)
    _nodes(m)
    return m


def mat_base(nom, rgb, metal, rough):
    m = _reset_mat(nom)
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    m.diffuse_color = (*rgb, 1.0)
    m.metallic, m.roughness = metal, rough
    return m


def coords_objet(nodes, links, echelle=(1.0, 1.0, 1.0)):
    tc = nodes.new("ShaderNodeTexCoord")
    mp = nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = echelle
    links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def bruit_vers(nodes, links, vec, echelle_bruit, a, b, socket, detail=6.0):
    nz = nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = echelle_bruit
    nz.inputs["Detail"].default_value = detail
    links.new(vec, nz.inputs["Vector"])
    mr = nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.28
    mr.inputs["From Max"].default_value = 0.72
    mr.inputs["To Min"].default_value = a
    mr.inputs["To Max"].default_value = b
    links.new(nz.outputs["Fac"], mr.inputs["Value"])
    links.new(mr.outputs["Result"], socket)
    return nz


def bosse(nodes, links, hauteur, force, distance):
    bp = nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = force
    bp.inputs["Distance"].default_value = distance
    links.new(hauteur, bp.inputs["Height"])
    return bp


def m_anthracite():
    """Armure stealth gunmetal noir mat anodisé (#161920-#242934), micro-sablage satiné."""
    m = mat_base("RGX_Anthracite", (0.022, 0.026, 0.035), 0.88, 0.35)
    n, l = _nodes(m)
    b = _bsdf(m)
    v = coords_objet(n, l, (1.0, 1.0, 1.0))
    bruit_vers(n, l, v, 950.0, 0.30, 0.42, b.inputs["Roughness"])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2600.0
    nz.inputs["Detail"].default_value = 5.0
    l.new(v, nz.inputs["Vector"])
    bp = bosse(n, l, nz.outputs["Fac"], 0.055, 0.00015)
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def m_carbone_mat():
    """Châssis interne / PCB noir carbone ultra-profond pour faire ressortir cuivre & néons."""
    m = mat_base("RGX_Carbone", (0.009, 0.011, 0.015), 0.65, 0.54)
    n, l = _nodes(m)
    b = _bsdf(m)
    v = coords_objet(n, l, (1.0, 1.0, 1.0))
    bruit_vers(n, l, v, 1300.0, 0.46, 0.60, b.inputs["Roughness"])
    return m


def m_titane():
    """Titane froid / aluminium aéro brossé (#626E82-#8E99AD), brossage longitudinal."""
    m = mat_base("RGX_Titane", (0.175, 0.205, 0.265), 0.96, 0.23)
    n, l = _nodes(m)
    b = _bsdf(m)
    v = coords_objet(n, l, (560.0, 8.0, 560.0))
    bruit_vers(n, l, v, 1.2, 0.18, 0.29, b.inputs["Roughness"])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.6
    l.new(v, nz.inputs["Vector"])
    bp = bosse(n, l, nz.outputs["Fac"], 0.04, 0.00013)
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def m_acier_clair():
    """Acier usiné clair (dissipateur interne, pignons secondaires, bagues)."""
    m = mat_base("RGX_AcierClair", (0.40, 0.44, 0.50), 1.0, 0.19)
    n, l = _nodes(m)
    b = _bsdf(m)
    v = coords_objet(n, l, (500.0, 10.0, 500.0))
    bruit_vers(n, l, v, 1.4, 0.15, 0.25, b.inputs["Roughness"])
    return m


def m_cuivre_or():
    """Cuivre / or aéro brossé (bobines accélérateur, pignons CNC, caloducs, culots, détente)."""
    m = mat_base("RGX_CuivreOr", (0.85, 0.48, 0.14), 1.0, 0.19)
    n, l = _nodes(m)
    b = _bsdf(m)
    v = coords_objet(n, l, (420.0, 12.0, 420.0))
    bruit_vers(n, l, v, 1.5, 0.15, 0.25, b.inputs["Roughness"])
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 3.0
    l.new(v, nz.inputs["Vector"])
    bp = bosse(n, l, nz.outputs["Fac"], 0.035, 0.00012)
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def m_grip():
    """Grip tactique carbone noir à micro-losanges géométriques profonds (pas 2.5 mm)."""
    m = mat_base("RGX_Grip", (0.011, 0.013, 0.016), 0.05, 0.85)
    n, l = _nodes(m)
    b = _bsdf(m)
    k = 1.0 / 0.0025
    tc = n.new("ShaderNodeTexCoord")
    sp = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sp.inputs["Vector"])

    def op(t, a, bb=None):
        x = n.new("ShaderNodeMath")
        x.operation = t
        if isinstance(a, float):
            x.inputs[0].default_value = a
        else:
            l.new(a, x.inputs[0])
        if bb is not None:
            if isinstance(bb, float):
                x.inputs[1].default_value = bb
            else:
                l.new(bb, x.inputs[1])
        return x.outputs[0]

    u = op("MULTIPLY", op("ADD", sp.outputs["Y"], sp.outputs["Z"]), k)
    v = op("MULTIPLY", op("SUBTRACT", sp.outputs["Y"], sp.outputs["Z"]), k)
    du = op("ABSOLUTE", op("SUBTRACT", op("FRACT", u), 0.5))
    dv = op("ABSOLUTE", op("SUBTRACT", op("FRACT", v), 0.5))
    h = op("SUBTRACT", 0.5, op("MAXIMUM", du, dv))
    bp = bosse(n, l, h, 1.0, 0.00075)
    l.new(bp.outputs["Normal"], b.inputs["Normal"])

    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 0.28
    mr.inputs["To Min"].default_value = 0.006
    mr.inputs["To Max"].default_value = 0.019
    l.new(h, mr.inputs["Value"])
    cc = n.new("ShaderNodeCombineColor")
    for i in range(3):
        l.new(mr.outputs["Result"], cc.inputs[i])
    l.new(cc.outputs[0], b.inputs["Base Color"])

    mr_r = n.new("ShaderNodeMapRange")
    mr_r.inputs["From Min"].default_value = 0.0
    mr_r.inputs["From Max"].default_value = 0.30
    mr_r.inputs["To Min"].default_value = 0.93
    mr_r.inputs["To Max"].default_value = 0.72
    l.new(h, mr_r.inputs["Value"])
    l.new(mr_r.outputs["Result"], b.inputs["Roughness"])
    return m


def m_verre_fume():
    """Couche 2 : Verre trempé / polycarbonate fumé cristallin avec tranches brillantes Fresnel."""
    m = _reset_mat("RGX_VerreFume")
    n, l = _nodes(m)
    for x in list(n):
        if x.type != "OUTPUT_MATERIAL":
            n.remove(x)
    out = next(x for x in n if x.type == "OUTPUT_MATERIAL")

    bsdf = n.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.032, 0.052, 0.068, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = 0.04
    bsdf.inputs["IOR"].default_value = 1.52
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.80
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 1.0
        bsdf.inputs["Coat Roughness"].default_value = 0.018
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.85

    trans = n.new("ShaderNodeBsdfTransparent")
    trans.inputs["Color"].default_value = (0.56, 0.64, 0.66, 1.0)

    lw = n.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.25

    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 1.0
    mr.inputs["To Min"].default_value = 0.16  # cœur ultra-lisible sur la mécanique
    mr.inputs["To Max"].default_value = 0.88  # arêtes / chanfreins : reflet verre trempé net !
    l.new(lw.outputs["Facing"], mr.inputs["Value"])

    mix = n.new("ShaderNodeMixShader")
    l.new(mr.outputs["Result"], mix.inputs["Fac"])
    l.new(trans.outputs["BSDF"], mix.inputs[1])
    l.new(bsdf.outputs["BSDF"], mix.inputs[2])
    l.new(mix.outputs["Shader"], out.inputs["Surface"])

    m.diffuse_color = (0.07, 0.13, 0.16, 0.34)
    m.roughness = 0.05
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


def m_neon(nom="RGX_Neon", force=5.6):
    """LEDs cyber-électriques saturées sous AgX (Chroma-ready & Roblox Neon)."""
    m = _reset_mat(nom)
    n, l = _nodes(m)
    for x in list(n):
        if x.type != "OUTPUT_MATERIAL":
            n.remove(x)
    out = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    e = n.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*LED_RGB, 1.0)
    e.inputs["Strength"].default_value = force
    l.new(e.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (*LED_RGB, 1.0)
    return m


MAT = {
    "Anthracite": m_anthracite(),
    "Carbone": m_carbone_mat(),
    "Titane": m_titane(),
    "Acier": m_acier_clair(),
    "Cuivre": m_cuivre_or(),
    "Grip": m_grip(),
    "Verre": m_verre_fume(),
    "Neon": m_neon("RGX_Neon", 5.8),
    "NeonDoux": m_neon("RGX_Neon_HUD", 4.2),
    "Repere": mat_base("RGX_Repere", (1.0, 0.0, 1.0), 0.0, 1.0),
}

# =================================================================== OUTILS GÉOMÉTRIE BMESH
PIECES = []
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


def bm_prisme(bm, pts, a0, a1, axe="X", xform=None):
    if a0 > a1:
        a0, a1 = a1, a0

    def P(u, v, w):
        if axe == "X":
            co = Vector((w, u, v))
        elif axe == "Y":
            co = Vector((u, w, v))
        else:
            co = Vector((u, v, w))
        return (xform @ co) if xform else co

    vs0 = [bm.verts.new(P(u, v, a0)) for (u, v) in pts]
    vs1 = [bm.verts.new(P(u, v, a1)) for (u, v) in pts]
    bm.faces.new(vs0)
    bm.faces.new(list(reversed(vs1)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))
    return vs0 + vs1


def bm_loft(bm, sections, xform=None):
    """Loft 3D fermé entre plusieurs profils à N sommets -> vraies facettes composées 3D !"""
    rings = [[bm.verts.new((xform @ Vector(p)) if xform else Vector(p)) for p in sec] for sec in sections]
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return [v for r in rings for v in r]


def bm_boite(bm, mini, maxi, mat_xform=None):
    c = [(mini[i] + maxi[i]) / 2.0 for i in range(3)]
    t = [abs(maxi[i] - mini[i]) for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))
        v.co = (mat_xform @ co) if mat_xform else co
    return r["verts"]


def bm_cyl(bm, r1, y0, y1, centre, seg=16, axe="Y", rot=0.0, r2=None, xform=None):
    if r2 is None:
        r2 = r1
    L = abs(y1 - y0)
    mid = (y0 + y1) / 2.0
    if y1 < y0:
        r1, r2 = r2, r1
    if axe == "Y":
        M = (Matrix.Translation((centre[0], mid, centre[1]))
             @ Matrix.Rotation(-math.pi / 2.0, 4, "X")
             @ Matrix.Rotation(rot, 4, "Z"))
    elif axe == "X":
        M = (Matrix.Translation((mid, centre[0], centre[1]))
             @ Matrix.Rotation(math.pi / 2.0, 4, "Y")
             @ Matrix.Rotation(rot, 4, "Z"))
    else:
        M = Matrix.Translation((centre[0], centre[1], mid)) @ Matrix.Rotation(rot, 4, "Z")
    if xform:
        M = xform @ M
    r = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                              radius1=r1, radius2=r2, depth=L, matrix=M)
    return r["verts"]


def bm_tube_anneau(bm, r_in, r_out, y0, y1, centre_xz, seg=24, axe="Y", xform=None):
    if y0 > y1:
        y0, y1 = y1, y0

    def cercle(r, w):
        pts = []
        for k in range(seg):
            a = 2.0 * math.pi * k / seg
            ca, sa = math.cos(a), math.sin(a)
            co = Vector((centre_xz[0] + r * sa, w, centre_xz[1] + r * ca)) if axe == "Y" else Vector((w, centre_xz[0] + r * ca, centre_xz[1] + r * sa))
            pts.append(bm.verts.new((xform @ co) if xform else co))
        return pts

    eo0, eo1 = cercle(r_out, y0), cercle(r_out, y1)
    ei0, ei1 = cercle(r_in, y0), cercle(r_in, y1)
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new((eo0[k], eo0[j], eo1[j], eo1[k]))
        bm.faces.new((ei0[j], ei0[k], ei1[k], ei1[j]))
        bm.faces.new((eo0[j], eo0[k], ei0[k], ei0[j]))
        bm.faces.new((eo1[k], eo1[j], ei1[j], ei1[k]))


def bm_engrenage(bm, centre_yz, x0, x1, dents, r_root, r_tip, r_trou=0.0, rot_deg=0.0):
    if x0 > x1:
        x0, x1 = x1, x0
    pts = []
    pas = 2.0 * math.pi / dents
    r0 = math.radians(rot_deg)
    for i in range(dents):
        a = r0 + i * pas
        for da, rr in ((0.00, r_root), (0.22, r_root), (0.32, r_tip), (0.58, r_tip), (0.68, r_root)):
            ang = a + da * pas
            pts.append((centre_yz[0] + rr * math.cos(ang), centre_yz[1] + rr * math.sin(ang)))
    if r_trou <= 0.0:
        bm_prisme(bm, pts, x0, x1, axe="X")
    else:
        n = len(pts)
        inner = []
        for (py, pz) in pts:
            ang = math.atan2(pz - centre_yz[1], py - centre_yz[0])
            inner.append((centre_yz[0] + r_trou * math.cos(ang), centre_yz[1] + r_trou * math.sin(ang)))
        vo0 = [bm.verts.new((x0, y, z)) for (y, z) in pts]
        vo1 = [bm.verts.new((x1, y, z)) for (y, z) in pts]
        vi0 = [bm.verts.new((x0, y, z)) for (y, z) in inner]
        vi1 = [bm.verts.new((x1, y, z)) for (y, z) in inner]
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((vo0[k], vo0[j], vo1[j], vo1[k]))
            bm.faces.new((vi0[j], vi0[k], vi1[k], vi1[j]))
            bm.faces.new((vo0[j], vo0[k], vi0[k], vi0[j]))
            bm.faces.new((vo1[k], vo1[j], vi1[j], vi1[k]))


def bm_vis_hex(bm, sx, x_surf, y, z, r_tete=0.0017, prof=0.00055):
    x_in = sx * (x_surf - 0.0003)
    x_out = sx * (x_surf + prof)
    bm_tube_anneau(bm, r_tete * 0.48, r_tete, x_in, x_out, (y, z), seg=6, axe="X")
    bm_cyl(bm, r_tete * 0.52, x_in, sx * (x_surf + prof * 0.35), (y, z), seg=6, axe="X")


def bm_chiffre_7seg(bm, chiffre, x0, x1, y_centre, z_centre, larg, haut, ep, xform=None):
    SEGS = {
        "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
        "5": "afgcd", "6": "afgcde", "7": "abc", "8": "abcdefg", "9": "abfgcd",
    }
    hw, hh = larg / 2.0, haut / 2.0
    g = ep * 0.42
    coords = {
        "a": (y_centre - hw + g, z_centre + hh - ep, y_centre + hw - g, z_centre + hh),
        "g": (y_centre - hw + g, z_centre - ep / 2,  y_centre + hw - g, z_centre + ep / 2),
        "d": (y_centre - hw + g, z_centre - hh,      y_centre + hw - g, z_centre - hh + ep),
        "f": (y_centre - hw,     z_centre + g / 2,   y_centre - hw + ep, z_centre + hh - g),
        "e": (y_centre - hw,     z_centre - hh + g,  y_centre - hw + ep, z_centre - g / 2),
        "b": (y_centre + hw - ep, z_centre + g / 2,  y_centre + hw,      z_centre + hh - g),
        "c": (y_centre + hw - ep, z_centre - hh + g, y_centre + hw,      z_centre - g / 2),
    }
    for s in SEGS[str(chiffre)]:
        ya, za, yb, zb = coords[s]
        bm_boite(bm, (min(x0, x1), min(ya, yb), min(za, zb)),
                 (max(x0, x1), max(ya, yb), max(za, zb)), mat_xform=xform)


def piece(nom, construire, groupe, mat, biseau=0.0006, segs=1, angle=34, lisse=True):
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


# =================================================================== COTES CALIBRÉES SUR BRAS.FBX & VIEWMODEL
ZB = 0.060                     # axe du canon (chambre haute alignée à 0.00 mm)
R_CYL = 0.0216                 # rayon du barillet turbine 6 cellules
OFF_CH = 0.0135                # rayon des 6 chambres
ZC = ZB - OFF_CH               # 0.0465 : axe du barillet
CY0, CY1 = -0.041, 0.004       # barillet avant -> arrière (45 mm)
YC = (CY0 + CY1) / 2.0         # -0.0185
Y_BOUCHE = -0.238              # sortie canon (proue en fourche jusqu'à -0.246)
TOP = 0.0835                   # crête du pont ouvert vitré
PRISE = Vector((0.0, 0.028, -0.014))            # ancrage exact main (Marqueur_Prise)
AXE_CHIEN = Vector((0.0, 0.021, 0.041))         # axe du chien (Marqueur_AxeChien)
AXE_DETENTE = Vector((0.0, -0.0075, 0.0115))    # axe détente
AXE_CRANE = Vector((0.0, -0.050, 0.018))        # axe grue
PIVOT_AILE_G = Vector((0.0178, YC, 0.0775))     # charnière aile gullwing gauche
PIVOT_AILE_D = Vector((-0.0178, YC, 0.0775))    # charnière aile gullwing droite
PIVOT_SHROUD_H = Vector((0.0, -0.065, 0.076))   # pivot de déploiement lame supérieure
PIVOT_SHROUD_B = Vector((0.0, -0.065, 0.032))   # pivot de déploiement stabilisateur inférieur
VISEE_Z = 0.0942                                # ligne de visée hausse / guidon


# =================================================================== 1) CARCASSE FACETTÉE 3D & PONT SKYLIGHT OUVERT
# Architecture furtive biseautée (enveloppe en diamant/prisme 3D, plus AUCUN bloc vertical plat !)
def _chassis_coeur(bm):
    # Châssis central massif sculpté en biseau vers l'avant et l'arrière
    bm_prisme(bm, [
        (0.026, TOP - 0.002), (-0.052, TOP - 0.002), (-0.064, 0.075), (-0.068, 0.052),
        (-0.060, 0.020), (-0.048, 0.010), (0.008, 0.010), (0.018, 0.006),
        (0.034, 0.018), (0.046, 0.038), (0.048, 0.058), (0.038, 0.078),
    ], -0.0145, 0.0145)

chassis = piece("Chassis_Principal", _chassis_coeur, "Handle_Frame", "Anthracite", biseau=0.0010, segs=1)
couper(chassis, lambda bm: (
    # grande chambre ouverte du barillet (traversante sur X ET ouverte sur le dessus -> skylight !)
    bm_boite(bm, (-0.035, -0.046, 0.021), (0.035, 0.0065, 0.074)),
    # ouverture zénithale « skylight » ÉLARGIE dans le pont au-dessus du barillet (vue FPS directe sur la turbine !)
    bm_boite(bm, (-0.0112, -0.044, 0.068), (0.0112, 0.004, 0.092)),
    # fente du chien split-blade à l'arrière
    bm_boite(bm, (-0.0062, 0.010, 0.044), (0.0062, 0.056, 0.098)),
    # grandes cavités mécaniques arrière gauche & droite (engrenages CNC + volant + PCB)
    bm_boite(bm, (0.0072, 0.009, 0.0165), (0.025, 0.040, 0.050)),
    bm_boite(bm, (-0.025, 0.009, 0.0165), (-0.0072, 0.040, 0.050)),
    # poches avant sous-barillet (pistons cuivre)
    bm_boite(bm, (0.0082, -0.060, 0.018), (0.025, -0.047, 0.036)),
    bm_boite(bm, (-0.025, -0.060, 0.018), (-0.0082, -0.047, 0.036)),
))

# Rails jumeaux de pont supérieur furtifs (anthracite structurel + arête externe titane -> skylight large en FPS !)
for sx in (1, -1):
    def sec_pont(y, w_in, w_out, z0, z1):
        return [
            (sx * w_in, y, z0), (sx * w_out, y, z0 + 0.0018),
            (sx * (w_out - 0.0020), y, z1), (sx * (w_in + 0.0010), y, z1),
        ]
    piece("Pont_Rail_Base", lambda bm, sx=sx: bm_loft(bm, [
        sec_pont(-0.056, 0.0112, 0.0172, 0.0745, TOP - 0.0005),
        sec_pont(-0.018, 0.0112, 0.0180, 0.0745, TOP + 0.0005),
        sec_pont(0.028,  0.0112, 0.0168, 0.0745, TOP),
    ]), "Handle_Frame", "Anthracite", biseau=0.00045, segs=1)
    # Fine crête supérieure brossée en titane soulignant le skylight
    xt0, xt1 = sorted((sx * 0.0124, sx * 0.0156))
    piece("Pont_Arete_Titane", lambda bm, a=xt0, b=xt1: bm_prisme(bm, [
        (-0.054, TOP - 0.0006), (0.026, TOP - 0.0006), (0.024, TOP + 0.0012), (-0.052, TOP + 0.0012),
    ], a, b), "Handle_Frame", "Titane", biseau=0.0003, segs=1)

    # Joues avant furtives en flèche (rejoignent la lame supérieure et le stabilisateur bas)
    xa, xb = sorted((sx * 0.0138, sx * 0.0188))
    piece("Carcasse_Epaule_Avant", lambda bm, sx=sx: bm_loft(bm, [
        [(sx * 0.0138, -0.046, 0.076), (sx * 0.0185, -0.046, 0.073),
         (sx * 0.0192, -0.046, 0.042), (sx * 0.0138, -0.046, 0.035)],
        [(sx * 0.0138, -0.066, 0.076), (sx * 0.0176, -0.066, 0.070),
         (sx * 0.0172, -0.066, 0.044), (sx * 0.0138, -0.066, 0.038)],
        [(sx * 0.0110, -0.080, 0.073), (sx * 0.0145, -0.080, 0.067),
         (sx * 0.0140, -0.080, 0.048), (sx * 0.0110, -0.080, 0.045)],
    ]), "Handle_Frame", "Anthracite", biseau=0.0008, segs=1)

    # Ailette diagonale titane découpée sur la joue avant (rythme 24° !)
    xa_t, xb_t = sorted((sx * 0.0174, sx * 0.0198))
    piece("Carcasse_Lame_Avant", lambda bm, a=xa_t, b=xb_t: bm_prisme(bm, [
        (-0.046, 0.074), (-0.056, 0.074), (-0.069, 0.042), (-0.058, 0.040),
    ], a, b), "Handle_Frame", "Titane", biseau=0.0004, segs=1)

    # Armure facettée arrière encadrant la grande baie vitrée hexagonale des engrenages
    xa_r, xb_r = sorted((sx * 0.0138, sx * 0.0176))
    arm_arr = piece("Armure_Arriere_Baie", lambda bm, a=xa_r, b=xb_r: bm_prisme(bm, [
        (0.0055, 0.055), (0.0465, 0.055), (0.0490, 0.039), (0.0355, 0.014),
        (0.0155, 0.0055), (0.0055, 0.010),
    ], a, b), "Handle_Frame", "Anthracite", biseau=0.0008, segs=1)
    # Baie en parallélogramme / hexagone incliné à 24° (pas un rectangle classique !)
    couper(arm_arr, lambda bm: bm_prisme(bm, [
        (0.0105, 0.0495), (0.0365, 0.0495), (0.0425, 0.0395),
        (0.0335, 0.0195), (0.0155, 0.0165), (0.0095, 0.0255),
    ], -0.028, 0.028))

    # Épaulement supérieur arrière usiné CNC à facettes planes franches (zéro pli d'ombrage !)
    xa_e, xb_e = sorted((sx * 0.0136, sx * 0.0178))
    piece("Carcasse_Epaule_Haute", lambda bm, a=xa_e, b=xb_e: bm_prisme(bm, [
        (0.006, 0.0755), (0.036, 0.0755), (0.048, 0.0625), (0.048, 0.0525), (0.006, 0.0525),
    ], a, b), "Handle_Frame", "Titane", biseau=0.0008, segs=1, angle=26)

# Détail hard-surface asymétrique côté DROIT (-X) sur l'épaule haute (grille d'extraction carbone/titane)
for i in range(4):
    yy = 0.014 + i * 0.0062
    piece("Epaule_D_Ouie", lambda bm, yy=yy: bm_prisme(bm, [
        (yy, 0.057), (yy + 0.0032, 0.057), (yy + 0.0070, 0.069), (yy + 0.0038, 0.069),
    ], -0.0190, -0.0165), "Handle_Frame", "Anthracite", biseau=0.0, lisse=False)

# Loquet tactique cuivre usiné (flanc gauche +X, sous le prisme HUD)
piece("Loquet_Tactique", lambda bm: bm_prisme(bm, [
    (0.0055, 0.0485), (0.0155, 0.0485), (0.0180, 0.0518), (0.0155, 0.0550), (0.0055, 0.0550),
], 0.0168, 0.0202), "Handle_Frame", "Cuivre", biseau=0.00035, segs=1)
for i in range(4):
    yy = 0.0075 + i * 0.0022
    piece("Loquet_Cran", lambda bm, yy=yy: bm_boite(
        bm, (0.0195, yy, 0.0493), (0.0206, yy + 0.0009, 0.0542)
    ), "Handle_Frame", "Anthracite", biseau=0.0, lisse=False)


# =================================================================== 2) AILE HUD VERRE FLOTTANTE « 06 » (SIGNATURE FPS MYTHIQUE !)
# Prisme en verre trempé fumé monté sur un bras squeletté en porte-à-faux, incliné à 14° face à l'œil FPS !
HX0, HX1 = 0.0182, 0.0228
HY_A, HY_B = 0.0115, 0.0385
HZ_A, HZ_B = 0.0565, 0.0745
HUD_C = Vector(((HX0 + HX1) / 2.0, (HY_A + HY_B) / 2.0, (HZ_A + HZ_B) / 2.0))
# Rotation vers la caméra FPS (-13° autour de Z -> la face gauche tourne légèrement vers l'arrière +Y !)
HUD_M = Matrix.Translation(HUD_C) @ Matrix.Rotation(math.radians(-13.0), 4, "Z") @ Matrix.Translation(-HUD_C)

# Support squeletté en L (titane/anthracite) : laisse le haut & l'avant du prisme verre OUVERTS (effet holographique !)
def _hud_support(bm):
    # Bras d'ancrage dans l'épaule gauche
    bm_boite(bm, (HX0 - 0.0040, HY_A + 0.003, HZ_A + 0.001), (HX0 + 0.0016, HY_B - 0.003, HZ_A + 0.005), mat_xform=HUD_M)
    # Rail inférieur fin du prisme
    bm_boite(bm, (HX0 + 0.0005, HY_A, HZ_A), (HX1 + 0.0004, HY_B, HZ_A + 0.0020), mat_xform=HUD_M)
    # Montant arrière chanfreiné
    bm_boite(bm, (HX0 + 0.0005, HY_B - 0.0024, HZ_A), (HX1 + 0.0004, HY_B, HZ_B), mat_xform=HUD_M)
    # Petit retour supérieur de verrouillage
    bm_boite(bm, (HX0 + 0.0005, HY_B - 0.0085, HZ_B - 0.0016), (HX1 + 0.0004, HY_B, HZ_B), mat_xform=HUD_M)

piece("HUD_Support_Bracket", _hud_support, "Handle_Frame", "Anthracite", biseau=0.0003, segs=1)

# Fond sombre semi-reculé + Prisme épais en verre fumé flottant (Couche 2)
piece("HUD_Fond_Noir", lambda bm: bm_boite(
    bm, (HX0 + 0.0006, HY_A + 0.0012, HZ_A + 0.0020),
    (HX0 + 0.0014, HY_B - 0.0024, HZ_B - 0.0016), mat_xform=HUD_M
), "Interne_Mecanique", "Carbone", biseau=0.0, lisse=False)

piece("HUD_Verre_Prisme", lambda bm: bm_prisme(bm, [
    (HY_A, HZ_A + 0.0020), (HY_B - 0.0024, HZ_A + 0.0020),
    (HY_B - 0.0024, HZ_B - 0.0012), (HY_A + 0.0038, HZ_B - 0.0012),
    (HY_A, HZ_B - 0.0050),  # coin avant biseauté dynamique !
], HX0 + 0.0020, HX1, axe="X", xform=HUD_M), "Verre_Coque", "Verre", biseau=0.00025, segs=1, lisse=False)

# Chiffres « 06 » + 6 pips + équerres HUD cyber-vertes à l'intérieur du prisme verre !
def _hud_neon(bm):
    xa, xb = HX0 + 0.0015, HX0 + 0.0021
    bm_chiffre_7seg(bm, "0", xa, xb, 0.0196, 0.0672, 0.0068, 0.0094, 0.0013, xform=HUD_M)
    bm_chiffre_7seg(bm, "6", xa, xb, 0.0288, 0.0672, 0.0068, 0.0094, 0.0013, xform=HUD_M)
    for i in range(6):
        yy = 0.0150 + i * 0.0036
        bm_boite(bm, (xa, yy, 0.0596), (xb, yy + 0.0022, 0.0608), mat_xform=HUD_M)
    # Fine ligne néon d'encadrement holographique en haut du prisme
    bm_boite(bm, (xa, HY_A + 0.0042, HZ_B - 0.0022), (xb, HY_B - 0.0085, HZ_B - 0.0015), mat_xform=HUD_M)

piece("Neon_HUD_Compteur", _hud_neon, "Neon_Lueurs", "NeonDoux", biseau=0.0, lisse=False)


# =================================================================== 3) CŒUR MÉCANIQUE INTERNE : ACCÉLÉRATEUR RAILGUN & ENGRENAGES CNC
# ---- A) Engrenages CNC cuivre/acier + volant d'inertie sur PCB sombre dans la carcasse
def _pcb_carcasse(bm):
    for sx in (1, -1):
        xa, xb = sorted((sx * 0.0074, sx * 0.0085))
        bm_boite(bm, (xa, 0.0098, 0.0172), (xb, 0.0395, 0.0492))
        xc, xd = sorted((sx * 0.0085, sx * 0.0095))
        bm_boite(bm, (xc, 0.0115, 0.0430), (xd, 0.0160, 0.0465))
        bm_boite(bm, (xc, 0.0325, 0.0215), (xd, 0.0365, 0.0250))

piece("Interne_PCB", _pcb_carcasse, "Interne_Mecanique", "Carbone", biseau=0.0, lisse=False)


def _engrenages_cuivre(bm):
    for sx in (1, -1):
        xa, xb = sorted((sx * 0.0102, sx * 0.0136))
        # Grand pignon principal 12 dents (cuivre-or brillant, facettes CNC ultra-nettes)
        bm_engrenage(bm, (0.0210, 0.0385), xa, xb, dents=12, r_root=0.0048, r_tip=0.0061, r_trou=0.0019, rot_deg=10)
        # Pignon bas 8 dents (cuivre-or)
        bm_engrenage(bm, (0.0195, 0.0272), xa, xb, dents=8, r_root=0.0033, r_tip=0.0044, r_trou=0.0014, rot_deg=20)
        # Conduit de puissance cuivre reliant crosse -> engrenages -> canon
        bm_cyl(bm, 0.0014, 0.006, 0.038, (sx * 0.0114, 0.0205), seg=10, axe="Y")
        # Axes / moyeux
        bm_cyl(bm, 0.0017, sx * 0.0084, sx * 0.0140, (0.0210, 0.0385), seg=10, axe="X")
        bm_cyl(bm, 0.0013, sx * 0.0084, sx * 0.0140, (0.0195, 0.0272), seg=10, axe="X")
        # Piston hydraulique cuivre dans la poche avant
        bm_cyl(bm, 0.0029, -0.0585, -0.0475, (sx * 0.0114, 0.0270), seg=12, axe="Y")

piece("Interne_Engrenages_Cuivre", _engrenages_cuivre, "Interne_Mecanique", "Cuivre", biseau=0.0, lisse=False)


def _engrenages_acier(bm):
    for sx in (1, -1):
        xa, xb = sorted((sx * 0.0098, sx * 0.0137))
        # Pignon secondaire 10 dents en acier clair usiné (contraste maximal avec le cuivre !)
        bm_engrenage(bm, (0.0315, 0.0338), xa, xb, dents=10, r_root=0.0041, r_tip=0.0053, r_trou=0.0016, rot_deg=14)
        bm_cyl(bm, 0.0016, sx * 0.0084, sx * 0.0141, (0.0315, 0.0338), seg=10, axe="X")
        # Biellette mécanique + bagues de refroidissement amortisseur
        bm_boite(bm, (min(sx * 0.0088, sx * 0.0101), 0.011, 0.0305),
                 (max(sx * 0.0088, sx * 0.0101), 0.038, 0.0330))
        for yy in (-0.0565, -0.0530, -0.0495):
            bm_cyl(bm, 0.0035, yy - 0.0006, yy + 0.0006, (sx * 0.0114, 0.0270), seg=12, axe="Y")

piece("Interne_Engrenages_Acier", _engrenages_acier, "Interne_Mecanique", "Acier", biseau=0.0, lisse=False)


# ---- B) CŒUR DE CANON ACCÉLÉRATEUR ÉLECTROMAGNÉTIQUE (EXPOSÉ EN PLEIN AIR + BOBINES INCLINÉES 22° !)
def _accelerateur_acier(bm):
    # Canon interne rayé en acier sombre (visible dans le canal ouvert et entre les bobines)
    bm_tube_anneau(bm, 0.0054, 0.0079, -0.233, -0.043, (0.0, ZB), seg=20, axe="Y")
    # Cône de forcement usiné
    bm_tube_anneau(bm, 0.0054, 0.0095, -0.0465, -0.042, (0.0, ZB), seg=18, axe="Y")
    # 7 blocs inducteurs sombres inclinés à 22° le long du canon accélérateur !
    for i in range(7):
        yy = -0.082 - i * 0.0175
        M = Matrix.Translation((0.0, yy, ZB)) @ Matrix.Rotation(math.radians(-22.0), 4, "X") @ Matrix.Translation((0.0, -yy, -ZB))
        w, hu, hd, ch = 0.0118, 0.0110, 0.0125, 0.0032
        pts = [
            (w - ch, ZB + hu), (-w + ch, ZB + hu), (-w, ZB + hu - ch),
            (-w, ZB - hd + ch), (-w + ch, ZB - hd), (w - ch, ZB - hd),
            (w, ZB - hd + ch), (w, ZB + hu - ch),
        ]
        bm_prisme(bm, pts, yy - 0.0024, yy + 0.0024, axe="Y", xform=M)
    # Tige de piston / vérin inférieur dans le vide d'air entre canon et stabilisateur !
    bm_cyl(bm, 0.0026, -0.205, -0.058, (0.0, 0.0440), seg=12, axe="Y")

piece("Interne_Accelerateur_Acier", _accelerateur_acier, "Interne_Mecanique", "Anthracite", biseau=0.0, lisse=False)


def _accelerateur_cuivre(bm):
    # 7 bobines de champ en cuivre-or inclinées à 22° intercalées avec les blocs inducteurs !
    for i in range(7):
        yy = -0.074 - i * 0.0175
        M = Matrix.Translation((0.0, yy, ZB)) @ Matrix.Rotation(math.radians(-22.0), 4, "X") @ Matrix.Translation((0.0, -yy, -ZB))
        bm_tube_anneau(bm, 0.0078, 0.0108, yy - 0.0020, yy + 0.0020, (0.0, ZB), seg=16, axe="Y", xform=M)
    # 2 gros caloducs / rails d'alimentation cuivre courant sur toute la longueur du noyau
    for sx in (1, -1):
        bm_cyl(bm, 0.0020, -0.212, -0.064, (sx * 0.0094, ZB - 0.0085), seg=12, axe="Y")
        bm_cyl(bm, 0.0018, -0.212, -0.064, (sx * 0.0096, ZB + 0.0078), seg=12, axe="Y")
    # Manchon accélérateur cuivre segmenté par 4 bagues usinées (encadre les 3 anneaux plasma encastrés !)
    bm_tube_anneau(bm, 0.0056, 0.0091, -0.233, -0.201, (0.0, ZB), seg=18, axe="Y")
    for yy in (-0.203, -0.2125, -0.2215, -0.2305):
        bm_tube_anneau(bm, 0.0088, 0.0102, yy - 0.0018, yy + 0.0018, (0.0, ZB), seg=18, axe="Y")
    # Cylindre hydraulique cuivre + 3 embases d'ancrage magnétique sous le canon
    bm_cyl(bm, 0.0040, -0.145, -0.072, (0.0, 0.0440), seg=14, axe="Y")
    for yy in (-0.082, -0.142, -0.202):
        bm_cyl(bm, 0.0046, yy - 0.0022, yy + 0.0022, (0.0, 0.0440), seg=12, axe="Y")

piece("Interne_Accelerateur_Cuivre", _accelerateur_cuivre, "Interne_Mecanique", "Cuivre", biseau=0.0, lisse=False)


# =================================================================== 4) LAME AÉRO SUPÉRIEURE FLOTTANTE (Shroud_Haut — ANIMABLE !)
# Profil radical plongeant vers une PROUE EN FOURCHE acérée (dépasse le canon jusqu'à Y = -0.246 !)
def _shroud_haut_anthracite(bm):
    # Loft 4 sections 3D : épais à l'arrière, effilé en lame aérodynamique plongeante vers l'avant !
    def sec_h(y, w_bot, w_top, z_bot, z_mid, z_top):
        return [
            (-w_top, y, z_top), (w_top, y, z_top),
            (w_bot, y, z_mid), (w_bot, y, z_bot),
            (w_bot - 0.0032, y, z_bot), (w_top - 0.0010, y, z_bot + 0.0038),
            (-(w_top - 0.0010), y, z_bot + 0.0038), (-(w_bot - 0.0032), y, z_bot),
            (-w_bot, y, z_bot), (-w_bot, y, z_mid),
        ]
    s0 = sec_h(-0.056, 0.0172, 0.0102, 0.0715, 0.0770, 0.0822)
    s1 = sec_h(-0.130, 0.0158, 0.0092, 0.0700, 0.0755, 0.0796)
    s2 = sec_h(-0.205, 0.0148, 0.0085, 0.0680, 0.0738, 0.0772)
    s3 = sec_h(-0.246, 0.0112, 0.0055, 0.0665, 0.0712, 0.0736)  # proue acérée en porte-à-faux !
    bm_loft(bm, [s0, s1, s2, s3])

shroud_h = piece("Shroud_Haut_Corps", _shroud_haut_anthracite, "Shroud_Haut", "Anthracite", biseau=0.0007, segs=1)
VENTS_H = [-0.086 - i * 0.022 for i in range(5)]
couper(shroud_h, lambda bm: (
    # 5 larges ouïes d'aération inclinées à 26° (révèlent les bobines cuivre + canal plasma vert dessous !)
    [bm_boite(bm, (-0.0072, yy - 0.0058, 0.068), (0.0072, yy + 0.0058, 0.088),
              mat_xform=Matrix.Translation((0, yy, 0.077)) @ Matrix.Rotation(math.radians(-26), 4, "X") @ Matrix.Translation((0, -yy, -0.077)))
     for yy in VENTS_H],
    # Évents latéraux agressifs dans les joues de la lame supérieure
    [bm_boite(bm, (-0.022, yy - 0.0045, 0.0705), (0.022, yy + 0.0045, 0.0762),
              mat_xform=Matrix.Translation((0, yy, 0.073)) @ Matrix.Rotation(math.radians(-26), 4, "X") @ Matrix.Translation((0, -yy, -0.073)))
     for yy in VENTS_H],
    # Fente frontale de la proue en fourche (ouvre le dessus devant le guidon)
    bm_boite(bm, (-0.0056, -0.252, 0.065), (0.0056, -0.233, 0.082)),
))

# Ailettes latérales flottantes en titane brossé sur la lame supérieure (signature aéro hypercar !)
for sx in (1, -1):
    piece("Shroud_Haut_LameTitane", lambda bm, sx=sx: bm_loft(bm, [
        [(sx * 0.0155, -0.068, 0.0772), (sx * 0.0185, -0.068, 0.0745),
         (sx * 0.0182, -0.068, 0.0675), (sx * 0.0155, -0.068, 0.0695)],
        [(sx * 0.0142, -0.185, 0.0748), (sx * 0.0170, -0.185, 0.0720),
         (sx * 0.0165, -0.185, 0.0655), (sx * 0.0142, -0.185, 0.0675)],
        [(sx * 0.0110, -0.244, 0.0715), (sx * 0.0138, -0.244, 0.0695),
         (sx * 0.0128, -0.244, 0.0655), (sx * 0.0102, -0.244, 0.0668)],
    ]), "Shroud_Haut", "Titane", biseau=0.00045, segs=1)

# Guidon aérodynamique en aileron de requin intégré sur la lame supérieure (VISEE_Z = 0.0942)
GY0, GY1 = -0.214, -0.234
piece("Guidon_SharkFin", lambda bm: bm_prisme(bm, [
    (GY1, 0.0735), (GY0 - 0.002, 0.0750), (GY0, VISEE_Z - 0.003),
    (GY0, VISEE_Z), (GY1 + 0.007, VISEE_Z),
], -0.0014, 0.0014), "Shroud_Haut", "Titane", biseau=0.00025, segs=1, angle=40)
for sx in (1, -1):
    x0, x1 = sorted((sx * 0.0038, sx * 0.0056))
    piece("Guidon_Ailette_Garde", lambda bm, a=x0, b=x1: bm_prisme(bm, [
        (GY1 + 0.002, 0.0735), (GY0, 0.0750), (GY0 + 0.002, VISEE_Z - 0.0028), (GY1 + 0.008, VISEE_Z - 0.0018),
    ], a, b), "Shroud_Haut", "Anthracite", biseau=0.0002, segs=1)

# Verre fumé + LED de la lame supérieure (bougent avec Shroud_Haut en animation !)
for sx in (1, -1):
    x0, x1 = sorted((sx * 0.0125, sx * 0.0146))
    piece("Shroud_Haut_Verre", lambda bm, a=x0, b=x1: bm_prisme(bm, [
        (-0.076, 0.0695), (-0.198, 0.0672), (-0.198, 0.0568), (-0.076, 0.0585),
    ], a, b), "Shroud_Haut_Verre", "Verre", biseau=0.00025, segs=1, lisse=True)

def _shroud_haut_neon(bm):
    # Fine ligne plasma sous les 5 ouïes supérieures + lame fibre optique du guidon
    bm_boite(bm, (-0.0036, -0.196, 0.0685), (0.0036, -0.076, 0.0702))
    bm_boite(bm, (-0.0009, GY0 - 0.0005, VISEE_Z - 0.0046), (0.0009, GY0 + 0.0005, VISEE_Z - 0.0006))

piece("Shroud_Haut_Neon", _shroud_haut_neon, "Shroud_Haut_Neon", "Neon", biseau=0.0, lisse=False)


# =================================================================== 5) STABILISATEUR INFÉRIEUR FLOTTANT EN FOURCHE (Shroud_Bas — ANIMABLE !)
# Casse TOTALEMENT le sous-canon rectangulaire : descend sous le pontet puis REMONTE à 24° en lame acérée !
def _shroud_bas_corps(bm):
    def sec_b(y, w_top, w_bot, z_bot, z_top):
        return [
            (-w_top, y, z_top), (w_top, y, z_top),
            (w_top + 0.0012, y, (z_top + z_bot) / 2.0),
            (w_bot, y, z_bot), (-w_bot, y, z_bot),
            (-(w_top + 0.0012), y, (z_top + z_bot) / 2.0),
        ]
    # Profil sculptural « menton de chasseur furtif » laissant un VRAI VIDE D'AIR sous le canon !
    s0 = sec_b(-0.052, 0.0138, 0.0092, 0.0175, 0.0325)
    s1 = sec_b(-0.120, 0.0136, 0.0086, 0.0220, 0.0338)
    s2 = sec_b(-0.192, 0.0132, 0.0078, 0.0320, 0.0435)
    s3 = sec_b(-0.242, 0.0102, 0.0046, 0.0450, 0.0525)  # mâchoire inférieure de la proue en fourche !
    bm_loft(bm, [s0, s1, s2, s3])

shroud_b = piece("Shroud_Bas_Corps", _shroud_bas_corps, "Shroud_Bas", "Anthracite", biseau=0.0007, segs=1)
couper(shroud_b, lambda bm: (
    # Fente frontale de la mâchoire inférieure (proue en double fourche railgun !)
    bm_boite(bm, (-0.0052, -0.248, 0.042), (0.0052, -0.226, 0.056)),
    # 3 encoches de refroidissement latérales sur la lame inférieure
    [bm_boite(bm, (-0.020, -0.088 - i * 0.030, 0.023 + i * 0.003), (0.020, -0.100 - i * 0.030, 0.029 + i * 0.003))
     for i in range(3)],
))

# 3 entretoises obliques en titane traversant le vide d'air entre le stabilisateur bas et le noyau accélérateur !
for sx in (1, -1):
    x_a, x_b = sorted((sx * 0.0112, sx * 0.0136))
    for i, (ya, zb, zt) in enumerate(((-0.072, 0.031, 0.051), (-0.132, 0.033, 0.051), (-0.192, 0.041, 0.053))):
        piece("Shroud_Bas_Entretoise", lambda bm, a=x_a, b=x_b, ya=ya, zb=zb, zt=zt: bm_prisme(bm, [
            (ya, zb), (ya - 0.009, zb + 0.001), (ya - 0.016, zt), (ya - 0.007, zt),
        ], a, b), "Shroud_Bas", "Titane", biseau=0.0003, segs=1)
    # Lame d'arête inférieure titane (souligne la courbe ascendante agressive !)
    piece("Shroud_Bas_QuilleTitane", lambda bm, sx=sx: bm_loft(bm, [
        [(sx * 0.0128, -0.115, 0.0285), (sx * 0.0156, -0.115, 0.0265),
         (sx * 0.0145, -0.115, 0.0230), (sx * 0.0115, -0.115, 0.0235)],
        [(sx * 0.0122, -0.190, 0.0385), (sx * 0.0152, -0.190, 0.0365),
         (sx * 0.0138, -0.190, 0.0330), (sx * 0.0110, -0.190, 0.0335)],
        [(sx * 0.0098, -0.240, 0.0500), (sx * 0.0122, -0.240, 0.0485),
         (sx * 0.0108, -0.240, 0.0455), (sx * 0.0085, -0.240, 0.0462)],
    ]), "Shroud_Bas", "Titane", biseau=0.00035, segs=1)

# Ailettes en verre fumé du stabilisateur (Couche 2, suivent Shroud_Bas !)
def _shroud_bas_verre(bm):
    for sx in (1, -1):
        x0, x1 = sorted((sx * 0.0124, sx * 0.0142))
        bm_prisme(bm, [
            (-0.082, 0.049), (-0.188, 0.050), (-0.184, 0.039), (-0.086, 0.032),
        ], x0, x1)

piece("Shroud_Bas_Verre", _shroud_bas_verre, "Shroud_Bas_Verre", "Verre", biseau=0.00025, segs=1, lisse=True)

# Ligne LED cinétique sous la lame du stabilisateur
def _shroud_bas_neon(bm):
    for sx in (1, -1):
        x0, x1 = sorted((sx * 0.0085, sx * 0.0105))
        for i in range(3):
            ya = -0.089 - i * 0.030
            zz = 0.0245 + i * 0.003
            bm_boite(bm, (x0, ya - 0.009, zz), (x1, ya, zz + 0.0026))

piece("Shroud_Bas_Neon", _shroud_bas_neon, "Shroud_Bas_Neon", "Neon", biseau=0.0, lisse=False)


# =================================================================== 6) AILES LATÉRALES GULLWING VITRÉES DU BARILLET (ANIMABLES !)
# Deux carénages « porte papillon » (Aile_Gauche & Aile_Droite) avec grande fenêtre en verre fumé
# et liseré LED qui enveloppent le barillet turbine et s'ouvrent de 38° au rechargement / inspection !
def _construire_aile(sx, prefixe):
    # Contour furtif hexagonal élancé (incliné vers l'avant dans le même rythme 24°)
    EXT = [
        (0.006, 0.0745), (-0.042, 0.0755), (-0.050, 0.0620),
        (-0.043, 0.0310), (-0.026, 0.0235), (0.001, 0.0255),
        (0.009, 0.0420), (0.009, 0.0650),
    ]
    FEN = [
        (0.001, 0.0675), (-0.037, 0.0685), (-0.043, 0.0580),
        (-0.037, 0.0355), (-0.024, 0.0300), (-0.002, 0.0315),
        (0.004, 0.0440), (0.004, 0.0610),
    ]
    # Positionnée proprement à X = ±22.4..25.4 mm -> jeu de 0.8 mm autour du barillet R=21.6 mm (zéro frottement !)
    xa, xb = sorted((sx * 0.0226, sx * 0.0256))
    cadre = piece(prefixe + "_Cadre", lambda bm, a=xa, b=xb: bm_prisme(bm, EXT, a, b),
                  prefixe, "Anthracite", biseau=0.0007, segs=1)
    couper(cadre, lambda bm: bm_prisme(bm, FEN, -0.035, 0.035))

    # Bras de charnière titane reliant l'aile au rail supérieur du pont (PIVOT_AILE_G / D)
    xc0, xc1 = sorted((sx * 0.0172, sx * 0.0248))
    for yy in (-0.039, 0.001):
        piece(prefixe + "_Charniere", lambda bm, a=xc0, b=xc1, yy=yy: bm_boite(
            bm, (a, yy - 0.0032, 0.0742), (b, yy + 0.0032, 0.0785)
        ), prefixe, "Titane", biseau=0.0003, segs=1)
        # Axe cuivre de la charnière gullwing (détail mécanique premium visible en FPS !)
        piece(prefixe + "_AxeCharniere", lambda bm, sx=sx, yy=yy: bm_cyl(
            bm, 0.0016, yy - 0.0042, yy + 0.0042, (sx * 0.0182, 0.0772), seg=10, axe="Y"
        ), prefixe, "Cuivre", biseau=0.0, lisse=False)

    # Ailette d'armure titane sur la crête haute de la porte gullwing
    xt0, xt1 = sorted((sx * 0.0248, sx * 0.0266))
    piece(prefixe + "_CrêteTitane", lambda bm, a=xt0, b=xt1: bm_prisme(bm, [
        (0.005, 0.0742), (-0.041, 0.0752), (-0.044, 0.0700), (0.006, 0.0695),
    ], a, b), prefixe, "Titane", biseau=0.00035, segs=1)

    # 4 micro-vis hexagonales cuivre aux coins du cadre gullwing (détail horloger macro !)
    piece(prefixe + "_VisCuivre", lambda bm, sx=sx: [
        bm_vis_hex(bm, sx, 0.0256, vy, vz, r_tete=0.00125, prof=0.00045)
        for (vy, vz) in ((0.004, 0.068), (-0.040, 0.069), (-0.039, 0.032), (0.003, 0.030))
    ], prefixe, "Cuivre", biseau=0.0, lisse=False)

    # Grande vitre en polycarbonate fumé encastrée flush dans la porte gullwing (Couche 2 !)
    xv0, xv1 = sorted((sx * 0.0232, sx * 0.0250))
    piece(prefixe + "_Verre", lambda bm, a=xv0, b=xv1: bm_prisme(bm, FEN, a, b),
          prefixe + "_Verre", "Verre", biseau=0.00025, segs=1, lisse=False)

    # Fine veine LED cyber-verte le long du bord avant-bas de l'aile gullwing
    xn0, xn1 = sorted((sx * 0.0252, sx * 0.0262))
    piece(prefixe + "_Neon", lambda bm, a=xn0, b=xn1: bm_prisme(bm, [
        (-0.044, 0.056), (-0.0465, 0.056), (-0.0405, 0.033), (-0.038, 0.033),
    ], a, b), prefixe + "_Neon", "Neon", biseau=0.0, lisse=False)

_construire_aile(1, "Aile_Gauche")
_construire_aile(-1, "Aile_Droite")


# =================================================================== 7) BARILLET TURBINE 6 PALES + 6 CARTOUCHES ÉNERGÉTIQUES (Barillet_*)
# 1) Rotor turbine CNC à 6 pales inclinées hélicoïdales (très loin du barillet classique cannelé !)
def _barillet_rotor_anthracite(bm):
    bm_tube_anneau(bm, 0.0164, R_CYL, -0.0028, CY1, (0.0, ZC), seg=30, axe="Y")
    bm_tube_anneau(bm, 0.0078, 0.0168, -0.0010, CY1 - 0.0005, (0.0, ZC), seg=20, axe="Y")
    bm_tube_anneau(bm, 0.0162, R_CYL, CY0 + 0.0028, CY0 + 0.0080, (0.0, ZC), seg=30, axe="Y")
    bm_tube_anneau(bm, 0.0078, 0.0166, CY0 + 0.0032, CY0 + 0.0060, (0.0, ZC), seg=20, axe="Y")
    # 6 pales de turbine inclinées (torsion 14° entre l'avant et l'arrière -> look réacteur cyber !)
    for i in range(6):
        a0 = math.radians(60 * i + 24)
        a1 = math.radians(60 * i + 36)
        def pale_sec(y, ang):
            M = Matrix.Translation((0.0, 0.0, ZC)) @ Matrix.Rotation(-ang, 4, "Y")
            return [M @ Vector((x, y, z)) for (x, z) in (
                (-0.0020, 0.0156), (0.0020, 0.0156), (0.0028, R_CYL), (-0.0028, R_CYL)
            )]
        bm_loft(bm, [pale_sec(CY0 + 0.0072, a0), pale_sec(-0.0022, a1)])
    # 5 anneaux sombres de refroidissement segmentant le réacteur central
    for yy in (-0.033, -0.0258, -0.0185, -0.0112, -0.004):
        bm_tube_anneau(bm, 0.0060, 0.0085, yy - 0.0011, yy + 0.0011, (0.0, ZC), seg=16, axe="Y")

piece("Barillet_Turbine", _barillet_rotor_anthracite, "Barillet_Cylinder", "Anthracite", biseau=0.0003, segs=1, angle=36)


def _barillet_titane(bm):
    # Bague avant biseautée + 6 crêtes titane sur les pales de turbine + étoile d'extraction arrière
    bm_tube_anneau(bm, 0.0174, R_CYL - 0.0004, CY0, CY0 + 0.0030, (0.0, ZC), seg=30, axe="Y")
    for i in range(6):
        a0 = math.radians(60 * i + 24)
        a1 = math.radians(60 * i + 36)
        def crete_sec(y, ang):
            M = Matrix.Translation((0.0, 0.0, ZC)) @ Matrix.Rotation(-ang, 4, "Y")
            return [M @ Vector((x, y, z)) for (x, z) in (
                (-0.0018, R_CYL - 0.0006), (0.0018, R_CYL - 0.0006),
                (0.0012, R_CYL + 0.0010), (-0.0012, R_CYL + 0.0010),
            )]
        bm_loft(bm, [crete_sec(CY0 + 0.0076, a0), crete_sec(-0.0026, a1)])
    bm_cyl(bm, 0.0058, CY1 - 0.0004, CY1 + 0.0016, (0.0, ZC), seg=12, axe="Y")
    for i in range(6):
        ang = math.radians(60 * i)
        M = Matrix.Translation((0.0, 0.0, ZC)) @ Matrix.Rotation(-ang, 4, "Y")
        vs = bm_boite(bm, (-0.0015, CY1 - 0.0003, 0.0040), (0.0015, CY1 + 0.0015, 0.0085))
        bmesh.ops.transform(bm, matrix=M, verts=vs)

piece("Barillet_Titane", _barillet_titane, "Barillet_Cylinder", "Titane", biseau=0.0002, segs=1, angle=36)


def _barillet_cuivre(bm):
    bm_tube_anneau(bm, 0.0170, R_CYL - 0.0002, CY0 + 0.0028, CY0 + 0.0046, (0.0, ZC), seg=30, axe="Y")
    bm_cyl(bm, 0.0032, CY0 - 0.0010, CY1 + 0.0020, (0.0, ZC), seg=12, axe="Y")

piece("Barillet_Cuivre", _barillet_cuivre, "Barillet_Cylinder", "Cuivre", biseau=0.0, lisse=False)


# 2) 6 CARTOUCHES ÉNERGÉTIQUES CUIVRE & CARBONE
def _cartouches_cuivre(bm):
    for i in range(6):
        a = math.radians(60 * i)
        cx, cz = math.sin(a) * OFF_CH, math.cos(a) * OFF_CH + ZC
        bm_cyl(bm, 0.0049, CY1 - 0.0018, CY1 + 0.0008, (cx, cz), seg=14, axe="Y")
        bm_cyl(bm, 0.0045, CY1 - 0.0125, CY1 - 0.0016, (cx, cz), seg=14, axe="Y")
        bm_tube_anneau(bm, 0.0033, 0.0047, -0.0200, -0.0174, (cx, cz), seg=14, axe="Y")
        bm_cyl(bm, 0.0030, CY0 + 0.0012, CY0 + 0.0088, (cx, cz), seg=12, axe="Y", r2=0.0044)

piece("Barillet_Cartouches_Cuivre", _cartouches_cuivre, "Barillet_Cartouches", "Cuivre", biseau=0.0, lisse=False)


def _cartouches_colliers(bm):
    for i in range(6):
        a = math.radians(60 * i)
        cx, cz = math.sin(a) * OFF_CH, math.cos(a) * OFF_CH + ZC
        bm_tube_anneau(bm, 0.0033, 0.0046, CY0 + 0.0086, CY0 + 0.0126, (cx, cz), seg=14, axe="Y")
        bm_tube_anneau(bm, 0.0033, 0.0046, CY1 - 0.0145, CY1 - 0.0115, (cx, cz), seg=14, axe="Y")
        for ang_bar in (a + math.radians(90), a - math.radians(90)):
            bx = cx + math.sin(ang_bar) * 0.0041
            bz = cz + math.cos(ang_bar) * 0.0041
            bm_cyl(bm, 0.00065, CY0 + 0.0122, CY1 - 0.0120, (bx, bz), seg=6, axe="Y")
        bm_cyl(bm, 0.0018, CY1 + 0.0003, CY1 + 0.0010, (cx, cz), seg=10, axe="Y")

piece("Barillet_Cartouches_Colliers", _cartouches_colliers, "Barillet_Cartouches", "Anthracite", biseau=0.0, lisse=False)


# 3) NOYAU RÉACTEUR & 6 CELLULES PLASMA VERTES (tournent avec le barillet, Chroma-ready !)
def _barillet_neon(bm):
    bm_cyl(bm, 0.0063, CY0 + 0.0042, CY1 - 0.0025, (0.0, ZC), seg=12, axe="Y")
    for i in range(6):
        a = math.radians(60 * i)
        cx, cz = math.sin(a) * OFF_CH, math.cos(a) * OFF_CH + ZC
        bm_cyl(bm, 0.0032, CY0 + 0.0115, CY1 - 0.0115, (cx, cz), seg=12, axe="Y")

piece("Barillet_Neon_Core", _barillet_neon, "Barillet_Neon_Core", "Neon", biseau=0.0, lisse=True)


# =================================================================== 8) COQUE VERRE FUMÉ FIXE (SKYLIGHT FPS + BAIES ENGRENAGES + CROSSE)
def _verre_coque_fixe(bm):
    # 1) SKYLIGHT ZÉNITHAL LARGE EN VERRE FUMÉ AU-DESSUS DU BARILLET (HERO FPS : on voit tourner la turbine dessous !)
    bm_prisme(bm, [
        (-0.0114, 0.0778), (0.0114, 0.0778), (0.0106, 0.0812), (-0.0106, 0.0812),
    ], -0.0445, 0.0040, axe="Y")

    for sx in (1, -1):
        # 2) Grandes fenêtres fumées biseautées sur les flancs arrière (engrenages CNC cuivre/acier)
        x0, x1 = sorted((sx * 0.0144, sx * 0.0168))
        bm_prisme(bm, [
            (0.0108, 0.0492), (0.0362, 0.0492), (0.0420, 0.0394),
            (0.0332, 0.0198), (0.0158, 0.0168), (0.0098, 0.0256),
        ], x0, x1)

        # 3) Fenêtre fumée de la poche avant basse (piston cuivre)
        bm_prisme(bm, [
            (-0.0472, 0.0355), (-0.0595, 0.0355), (-0.0595, 0.0185), (-0.0472, 0.0185),
        ], x0, x1)

        # 4) Fenêtre fumée inclinée sur les flancs de la crosse cyber (cellule d'énergie de poignée)
        x0g, x1g = sorted((sx * 0.0168, sx * 0.0186))
        bm_prisme(bm, [
            (0.051, 0.012), (0.057, 0.012), (0.072, -0.078), (0.066, -0.078),
        ], x0g, x1g)

    # 5) Vitre fumée dorsale haute sur la crosse (au-dessus du poing en FPS -> 4 barreaux charge LED dedans !)
    bm_prisme(bm, [
        (0.0468, 0.040), (0.0492, 0.040), (0.0568, 0.019), (0.0544, 0.019),
    ], -0.0056, 0.0056)

piece("Verre_Coque", _verre_coque_fixe, "Verre_Coque", "Verre", biseau=0.00028, segs=1, angle=35, lisse=True)


# =================================================================== 9) HAUSSE HALO FLOTTANTE (ADS 100 % ESPORT CLEAN)
YH0, YH1 = 0.009, 0.0285
piece("Hausse_Base", lambda bm: bm_prisme(bm, [
    (-0.0096, TOP - 0.0010), (0.0096, TOP - 0.0010), (0.0080, TOP + 0.0034), (-0.0080, TOP + 0.0034),
], YH0, YH1, axe="Y"), "Handle_Frame", "Anthracite", biseau=0.00035, segs=1)
# Deux ailettes inclinées vers l'avant style viseur holo ouvert
for sx in (1, -1):
    x0, x1 = sorted((sx * 0.0032, sx * 0.0076))
    piece("Hausse_Ailette", lambda bm, a=x0, b=x1: bm_prisme(bm, [
        (YH0 + 0.001, TOP + 0.0028), (YH1, TOP + 0.0028),
        (YH1 - 0.0015, VISEE_Z), (YH0 + 0.006, VISEE_Z + 0.0008),
    ], a, b), "Handle_Frame", "Titane", biseau=0.0003, segs=1)


# =================================================================== 10) CHIEN SPLIT-BLADE EN DÉRIVE DE CHASSEUR (HERO FPS !)
# Double lame titane évasée autour d'un cœur plasma flottant (plus rien à voir avec un chien classique !)
def _chien_split_blade(bm):
    # Base mécanique sur l'axe du chien
    bm_prisme(bm, [
        (0.012, 0.036), (0.028, 0.034), (0.038, 0.056), (0.022, 0.068), (0.011, 0.054),
    ], -0.0046, 0.0046)
    # 2 dérives latérales titane en porte-à-faux (canal central 100 % ajouré !)
    for sx in (1, -1):
        xa, xb = sorted((sx * 0.0026, sx * 0.0054))
        bm_prisme(bm, [
            (0.022, 0.058), (0.034, 0.052), (0.052, 0.072), (0.072, 0.0835),
            (0.064, 0.0888), (0.044, 0.0858), (0.024, 0.074),
        ], xa, xb)
    # Pont supérieur cranté pour le pouce (laisse le milieu ouvert sur la lame plasma !)
    for i in range(4):
        yy = 0.048 + i * 0.0046
        zz = 0.0852 + i * 0.0007
        bm_boite(bm, (-0.0052, yy, zz - 0.0012), (0.0052, yy + 0.0020, zz + 0.0014))

piece("Chien_SplitBlade", _chien_split_blade, "Chien_Hammer", "Titane", biseau=0.0004, segs=1, angle=35)
piece("Chien_Pivot_Cuivre", lambda bm: bm_cyl(
    bm, 0.0036, -0.0054, 0.0054, (AXE_CHIEN.y, AXE_CHIEN.z), seg=12, axe="X"
), "Chien_Hammer", "Cuivre", biseau=0.0, lisse=False)

# Lame plasma cyber-verte flottant dans le canal central du chien (invisible en ADS, superbe en FPS/3/4 !)
piece("Chien_Neon", lambda bm: bm_prisme(bm, [
    (0.026, 0.060), (0.035, 0.057), (0.058, 0.079), (0.048, 0.081),
], -0.0016, 0.0016), "Chien_Neon", "Neon", biseau=0.0, lisse=False)


# =================================================================== 11) PONTET FUTURISTE EN FLÈCHE & DÉTENTE PLATE MATCH
pontet = piece("Pontet_Cyber", lambda bm: bm_prisme(bm, [
    (-0.048, 0.013), (-0.053, -0.004), (-0.039, -0.026), (-0.008, -0.0295),
    (0.011, -0.0205), (0.016, 0.003), (0.010, 0.011),
], -0.0058, 0.0058), "Handle_Frame", "Anthracite", biseau=0.0009, segs=1, angle=38)
couper(pontet, lambda bm: bm_prisme(bm, [
    (-0.041, 0.012), (-0.045, -0.003), (-0.034, -0.0195), (-0.009, -0.0225),
    (0.005, -0.0158), (0.0095, 0.002), (0.0045, 0.012),
], -0.012, 0.012))
# Lame basse titane + stries de combat inclinées à l'avant du pontet
piece("Pontet_Lame_Titane", lambda bm: bm_prisme(bm, [
    (-0.039, -0.0252), (-0.008, -0.0285), (-0.008, -0.0312), (-0.041, -0.0278),
], -0.0048, 0.0048), "Handle_Frame", "Titane", biseau=0.0003, segs=1)
for i in range(4):
    zz = -0.0025 - i * 0.0046
    piece("Pontet_Strie", lambda bm, zz=zz, i=i: bm_boite(
        bm, (-0.0054, -0.0535 + i * 0.0026, zz - 0.0008), (0.0054, -0.0505 + i * 0.0026, zz + 0.0008)
    ), "Handle_Frame", "Titane", biseau=0.0, lisse=False)

# Détente plate compétition ajourée en cuivre-or (pivot AXE_DETENTE)
detente = piece("Detente_FlatMatch", lambda bm: bm_prisme(bm, [
    (-0.0112, 0.0125), (-0.0038, 0.0125), (-0.0042, -0.0145),
    (-0.0125, -0.0172), (-0.0142, -0.0138), (-0.0108, -0.0110), (-0.0105, 0.002),
], -0.0033, 0.0033), "Trigger", "Cuivre", biseau=0.0004, segs=1, angle=35)
couper(detente, lambda bm: bm_boite(bm, (-0.006, -0.0092, -0.0100), (0.006, -0.0062, 0.0048)))


# =================================================================== 12) CROSSE FACETTÉE STEALTH + MAGWELL ÉPERON (CALIBRÉE BRAS.FBX)
# Même enveloppe interne exacte pour 0 clipping avec Bras.fbx (main en Y=44.5, Z=-28.1 mm),
# mais silhouette totalement cyber avec facettes, vitre dorsale LED et éperon/magwell bas !
def _crosse_structure(bm):
    bm_prisme(bm, [
        (0.010, 0.010), (0.016, -0.014), (0.023, -0.022), (0.021, -0.036),
        (0.028, -0.048), (0.028, -0.064), (0.035, -0.080), (0.036, -0.103),
        (0.046, -0.110), (0.066, -0.109), (0.076, -0.101), (0.076, -0.078),
        (0.067, -0.040), (0.058, -0.004), (0.050, 0.024), (0.044, 0.040), (0.030, 0.018),
    ], -0.0166, 0.0166)

piece("Crosse_Structure", _crosse_structure, "Handle_Frame", "Anthracite", biseau=0.0034, segs=1, angle=26)

# Plaquettes grip facettées carbone + nervures d'armure obliques
for sx in (1, -1):
    x0, x1 = sorted((sx * 0.0156, sx * 0.0182))
    piece("Crosse_Grip_Scale", lambda bm, a=x0, b=x1: bm_prisme(bm, [
        (0.023, -0.016), (0.047, 0.014), (0.053, -0.008), (0.062, -0.044),
        (0.068, -0.084), (0.062, -0.099), (0.042, -0.099), (0.039, -0.080),
        (0.032, -0.052), (0.026, -0.030),
    ], a, b), "Handle_Frame", "Grip", biseau=0.0009, segs=1, angle=32)
    # 2 renforts obliques titane sur la poignée (cassent la grande plaque uniforme)
    xr0, xr1 = sorted((sx * 0.0176, sx * 0.0190))
    piece("Crosse_Nervure_Titane", lambda bm, a=xr0, b=xr1: bm_prisme(bm, [
        (0.026, -0.024), (0.052, -0.006), (0.0535, -0.012), (0.0275, -0.030),
    ], a, b), "Handle_Frame", "Titane", biseau=0.00025, segs=1)
    # Busbar cuivre visible sous la vitre latérale de crosse
    xc0, xc1 = sorted((sx * 0.0156, sx * 0.0168))
    piece("Crosse_Busbar_Cuivre", lambda bm, a=xc0, b=xc1: bm_prisme(bm, [
        (0.0525, 0.010), (0.0555, 0.010), (0.0705, -0.076), (0.0675, -0.076),
    ], a, b), "Interne_Mecanique", "Cuivre", biseau=0.0, lisse=False)

# Armure dorsale biseautée en titane (encadre la vitre dorsale haute visible en vue FPS !)
for sx in (1, -1):
    x0, x1 = sorted((sx * 0.0056, sx * 0.0112))
    piece("Crosse_Dos_Titane", lambda bm, a=x0, b=x1: bm_prisme(bm, [
        (0.0425, 0.040), (0.0472, 0.040), (0.0550, 0.020), (0.0630, -0.006),
        (0.0715, -0.042), (0.0792, -0.082), (0.0778, -0.102), (0.0732, -0.102),
        (0.0746, -0.080), (0.0660, -0.040), (0.0570, -0.004), (0.0492, 0.020),
    ], a, b), "Handle_Frame", "Titane", biseau=0.0007, segs=1)

# MAGWELL / ÉPERON CYBER ÉVASÉ AU TALON DE CROSSE (transforme la silhouette basse !)
def _pommeau_cyber(bm):
    # Collerette magwell anguleuse + éperon arrière fuyant (extension +9 mm vers l'arrière-bas)
    bm_prisme(bm, [
        (0.032, -0.102), (0.044, -0.115), (0.068, -0.116), (0.088, -0.112),
        (0.084, -0.102), (0.076, -0.098), (0.064, -0.105), (0.046, -0.106), (0.034, -0.098),
    ], -0.0185, 0.0185)

piece("Crosse_Magwell_Titane", _pommeau_cyber, "Handle_Frame", "Titane", biseau=0.0008, segs=1)
piece("Crosse_Magwell_Cuivre", lambda bm: bm_prisme(bm, [
    (0.046, -0.115), (0.067, -0.116), (0.082, -0.113), (0.079, -0.1185), (0.048, -0.1185),
], -0.0142, 0.0142), "Handle_Frame", "Cuivre", biseau=0.0003, segs=1)


# =================================================================== 13) GRUE / YOKE ARTICULÉE
def _crane(bm):
    bm_cyl(bm, 0.0036, -0.061, -0.042, (0.0, AXE_CRANE.z), seg=12, axe="Y")
    bm_prisme(bm, [
        (-0.0044, AXE_CRANE.z - 0.003), (0.0044, AXE_CRANE.z - 0.003),
        (0.0052, ZC), (-0.0052, ZC),
    ], -0.0455, -0.0412, axe="Y")
    bm_cyl(bm, 0.0026, -0.096, -0.042, (0.0, 0.0440), seg=10, axe="Y")

piece("Crane", _crane, "Crane", "Titane", biseau=0.00035, segs=1)


# =================================================================== 14) VISSERIE HEXAGONALE CUIVRE-OR
def _visserie(bm):
    for sx in (1, -1):
        for (vy, vz) in ((-0.052, 0.070), (-0.062, 0.046), (0.036, 0.071),
                         (0.040, 0.055), (0.032, 0.016), (0.009, 0.013), (-0.052, 0.014)):
            bm_vis_hex(bm, sx, 0.0176, vy, vz, r_tete=0.0017, prof=0.00055)
        bm_vis_hex(bm, sx, 0.0182, 0.044, -0.046, r_tete=0.0023, prof=0.00065)
        bm_vis_hex(bm, sx, 0.0182, 0.054, -0.084, r_tete=0.0021, prof=0.00065)
    # 2 axes de fixation cuivre du bracket HUD flottant
    for (vy, vz) in ((HY_B - 0.0012, HZ_B - 0.0012), (HY_B - 0.0012, HZ_A + 0.0012)):
        vs = bm_cyl(bm, 0.00085, HX1 - 0.0002, HX1 + 0.0006, (vy, vz), seg=6, axe="X")
        bmesh.ops.transform(bm, matrix=HUD_M, verts=vs)

piece("Details_Vis_Cuivre", _visserie, "Handle_Frame", "Cuivre", biseau=0.0, lisse=False)


# =================================================================== 15) SYSTÈME LED INTERNE CYBER-VERT (CHROMA-READY)
def _neons_internes(bm):
    # 1) Rails plasma longitudinaux de l'accélérateur de canon + 3 anneaux plasma dans la proue en fourche !
    for sx in (1, -1):
        x0, x1 = sorted((sx * 0.0086, sx * 0.0104))
        bm_boite(bm, (x0, -0.200, ZB - 0.0018), (x1, -0.072, ZB + 0.0018))
        # Pistes LED PCB fines autour des engrenages CNC dans la carcasse
        x0g, x1g = sorted((sx * 0.0085, sx * 0.0092))
        bm_boite(bm, (x0g, 0.0112, 0.0470), (x1g, 0.0355, 0.0484))
        bm_boite(bm, (x0g, 0.0155, 0.0178), (x1g, 0.0325, 0.0192))
        bm_boite(bm, (x0g, 0.0105, 0.0250), (x1g, 0.0119, 0.0472))
        bm_boite(bm, (x0g, 0.0385, 0.0320), (x1g, 0.0399, 0.0420))
        # Poche piston avant basse
        x0f, x1f = sorted((sx * 0.0085, sx * 0.0092))
        bm_boite(bm, (x0f, -0.0580, 0.0200), (x1f, -0.0485, 0.0214))
        bm_boite(bm, (x0f, -0.0580, 0.0325), (x1f, -0.0485, 0.0339))
        # Bandeau LED sous la fenêtre latérale de crosse
        x0c, x1c = sorted((sx * 0.0148, sx * 0.0156))
        bm_prisme(bm, [
            (0.0532, 0.009), (0.0550, 0.009), (0.0700, -0.074), (0.0682, -0.074),
        ], x0c, x1c)
        # Fine ligne LED bordant intérieurement les rails du skylight élargi (lueur sur le verre en vue FPS !)
        x0s, x1s = sorted((sx * 0.0106, sx * 0.0116))
        bm_boite(bm, (x0s, -0.0435, 0.0752), (x1s, 0.0030, 0.0769))

    # 3 anneaux accélérateurs plasma ENCASTRÉS entre les 4 bagues cuivre du museau !
    for yy in (-0.2078, -0.2170, -0.2260):
        bm_tube_anneau(bm, 0.0089, 0.0098, yy - 0.0014, yy + 0.0014, (0.0, ZB), seg=18, axe="Y")

    # 4 barreaux de charge LED sous la vitre dorsale de crosse (100 % au-dessus du poing en vue FPS !)
    for i in range(4):
        t = i / 3.0
        zz = 0.0372 - t * 0.0145
        yy = 0.0468 + (0.040 - zz) * (0.0544 - 0.0468) / (0.040 - 0.019) - 0.0005
        bm_boite(bm, (-0.0038, yy - 0.0008, zz - 0.0009), (0.0038, yy + 0.0005, zz + 0.0009))

    # Cellule LED discrète sous le magwell / éperon de crosse
    bm_boite(bm, (-0.0085, 0.052, -0.1190), (0.0085, 0.074, -0.1172))

    # Mires arrière lumineuses esport (2 barres verticales cyber-vertes ultra-nettes)
    for sx in (1, -1):
        bm_boite(bm, (sx * 0.0049 - 0.0008, YH1 - 0.0016, VISEE_Z - 0.0042),
                 (sx * 0.0049 + 0.0008, YH1 - 0.0002, VISEE_Z - 0.0008))

piece("Neon_Lueurs", _neons_internes, "Neon_Lueurs", "Neon", biseau=0.0, lisse=False)


# =================================================================== FIGER : BOOLÉENS, BISEAUX, NORMALES PONDÉRÉES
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
    bpy.data.objects.remove(o, do_unlink=True)
for c in CUTTERS:
    bpy.data.objects.remove(c, do_unlink=True)

PIVOTS = {
    "Handle_Frame": PRISE,
    "Interne_Mecanique": PRISE,
    "Verre_Coque": PRISE,
    "Neon_Lueurs": PRISE,
    "Shroud_Haut": PIVOT_SHROUD_H,
    "Shroud_Haut_Verre": PIVOT_SHROUD_H,
    "Shroud_Haut_Neon": PIVOT_SHROUD_H,
    "Shroud_Bas": PIVOT_SHROUD_B,
    "Shroud_Bas_Verre": PIVOT_SHROUD_B,
    "Shroud_Bas_Neon": PIVOT_SHROUD_B,
    "Aile_Gauche": PIVOT_AILE_G,
    "Aile_Gauche_Verre": PIVOT_AILE_G,
    "Aile_Gauche_Neon": PIVOT_AILE_G,
    "Aile_Droite": PIVOT_AILE_D,
    "Aile_Droite_Verre": PIVOT_AILE_D,
    "Aile_Droite_Neon": PIVOT_AILE_D,
    "Barillet_Cylinder": Vector((0.0, YC, ZC)),
    "Barillet_Cartouches": Vector((0.0, YC, ZC)),
    "Barillet_Neon_Core": Vector((0.0, YC, ZC)),
    "Chien_Hammer": AXE_CHIEN,
    "Chien_Neon": AXE_CHIEN,
    "Trigger": AXE_DETENTE,
    "Crane": AXE_CRANE,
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


# =================================================================== MARQUEURS ROBLOX + MUZZLEPOINT
def marqueur(nom, pos):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.003)
    o = obj_bm("Marqueur_" + nom, bm)
    o.location = pos
    o.data.materials.append(MAT["Repere"])
    o.hide_render = True
    if EN_DIRECT:
        o.hide_set(True)
    return o


MARQ = [
    marqueur("Bout", (0.0, Y_BOUCHE + 0.003, ZB)),
    marqueur("Prise", tuple(PRISE)),
    marqueur("Haut", (0.0, PRISE.y, PRISE.z + 0.12)),
    marqueur("Centre", (0.0, YC, ZC)),
    marqueur("Visee", (0.0, YH1, VISEE_Z)),
    marqueur("AxeChien", tuple(AXE_CHIEN)),
]

muzzle = bpy.data.objects.new("MuzzlePoint", None)
muzzle.empty_display_type = "SINGLE_ARROW"
muzzle.empty_display_size = 0.02
muzzle.location = (0.0, Y_BOUCHE, ZB)
muzzle.rotation_euler = (math.radians(90), 0.0, 0.0)
lier(muzzle)


# =================================================================== DIAGNOSTIC GÉOMÉTRIE & BUDGET POLYS
TRIS = 0
print(f"\n=== SIX SHOTS — Sheriff RGX HYPERCORE PRIME ({CHROMA_NOM}) : diagnostic géométrie ===")
for g, o in sorted(FINAUX.items()):
    me = o.data
    t = sum(len(p.vertices) - 2 for p in me.polygons)
    TRIS += t
    bm_chk = bmesh.new()
    bm_chk.from_mesh(me)
    non_manif = sum(1 for e in bm_chk.edges if not e.is_manifold)
    loose = sum(1 for v in bm_chk.verts if not v.link_edges)
    bm_chk.free()
    print("  %-22s %6d tris | non-manif:%4d | loose:%2d | pivot %s" % (
        g, t, non_manif, loose, tuple(round(v, 4) for v in o.location)
    ))
print("  %-22s %6d tris TOTAL" % ("TOTAL", TRIS))

bb_min = Vector((1e9, 1e9, 1e9))
bb_max = Vector((-1e9, -1e9, -1e9))
for o in FINAUX.values():
    for co in o.bound_box:
        w = o.matrix_world @ Vector(co)
        for i in range(3):
            bb_min[i] = min(bb_min[i], w[i])
            bb_max[i] = max(bb_max[i], w[i])
dims = bb_max - bb_min
print("  BBox globale : X=[%.1f, %.1f] (%.1f mm) | Y=[%.1f, %.1f] (%.1f mm) | Z=[%.1f, %.1f] (%.1f mm)" % (
    bb_min.x * 1000, bb_max.x * 1000, dims.x * 1000,
    bb_min.y * 1000, bb_max.y * 1000, dims.y * 1000,
    bb_min.z * 1000, bb_max.z * 1000, dims.z * 1000,
))

TEX_OBJS = [FINAUX[g] for g in (
    "Handle_Frame", "Interne_Mecanique", "Shroud_Haut", "Shroud_Bas",
    "Aile_Gauche", "Aile_Droite", "Barillet_Cylinder", "Barillet_Cartouches",
    "Chien_Hammer", "Trigger", "Crane"
) if g in FINAUX]


# =================================================================== UV ATLAS (PIÈCES OPAQUES PBR)
def uv_atlas():
    bpy.ops.object.select_all(action="DESELECT")
    for o in TEX_OBJS:
        o.select_set(True)
    bpy.context.view_layer.objects.active = TEX_OBJS[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.002,
                             area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    try:
        bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=0.003)
    except TypeError:
        bpy.ops.uv.pack_islands(rotate=True, margin=0.003)
    bpy.ops.object.mode_set(mode="OBJECT")


# =================================================================== CONFIGURATION CYCLES GPU OPTIX
def configurer_cycles(samples=64):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.glossy_bounces = 4
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        for backend in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                cp.compute_device_type = backend
                cp.get_devices()
                gpu_found = False
                for d in cp.devices:
                    d.use = (d.type != "CPU")
                    if d.use:
                        gpu_found = True
                if gpu_found:
                    scene.cycles.device = "GPU"
                    print("  Cycles GPU activé :", backend)
                    return
            except Exception:
                continue
    except Exception:
        pass
    scene.cycles.device = "CPU"
    print("  Cycles CPU (fallback)")


# =================================================================== BAKE PBR 2048px (PIÈCES OPAQUES UNIQUEMENT)
def bake_tout():
    TEX_MATS = [MAT[k] for k in ("Anthracite", "Carbone", "Titane", "Acier", "Cuivre", "Grip")]
    configurer_cycles(samples=8)
    scene.render.bake.margin = 8
    fichiers = []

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
            tex = n.get("RGX_Bake") or n.new("ShaderNodeTexImage")
            tex.name = "RGX_Bake"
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
                    e.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1.0)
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

    for nom, canal, nc, typ in (
        ("RGX_Color", "Base Color", False, "EMIT"),
        ("RGX_Metalness", "Metallic", True, "EMIT"),
        ("RGX_Roughness", "Roughness", True, "EMIT"),
        ("RGX_Normal", None, True, "NORMAL"),
    ):
        t0 = time.time()
        img = nouvelle_image(nom, nc)
        baker(typ, img, canal)
        f = os.path.join(TEX_DIR, nom + ".png")
        img.filepath_raw = f
        img.file_format = "PNG"
        img.save()
        fichiers.append(f)
        print("  bake %-18s %.1f s" % (nom, time.time() - t0))

    for m in TEX_MATS:
        x = m.node_tree.nodes.get("RGX_Bake")
        if x:
            m.node_tree.nodes.remove(x)
    return fichiers


# =================================================================== RENDUS DE CONTRÔLE QUALITÉ + POSE OVERCLOCK DÉPLOYÉE
def importer_bras_existant():
    avant = set(bpy.data.objects)
    bras_objs = []
    if os.path.exists(BRAS_FBX):
        bpy.ops.import_scene.fbx(filepath=BRAS_FBX)
        nouv = [o for o in bpy.data.objects if o not in avant]
        m_main = next((o for o in nouv if "Marqueur_Main" in o.name), None)
        m_coude = next((o for o in nouv if "Marqueur_Coude" in o.name), None)
        m_haut = next((o for o in nouv if "Marqueur_Haut" in o.name), None)
        peau = next((o for o in nouv if o.type == "MESH" and "Marqueur" not in o.name), None)
        if peau and m_main and m_coude and m_haut:
            p_main = m_main.matrix_world.translation.copy()
            p_coude = m_coude.matrix_world.translation.copy()
            p_haut = m_haut.matrix_world.translation.copy()
            z_ax = (p_coude - p_main).normalized()
            y_ax = p_haut - p_main
            y_ax = (y_ax - z_ax * y_ax.dot(z_ax)).normalized()
            x_ax = y_ax.cross(z_ax).normalized()
            bras_rep = Matrix((
                (x_ax.x, y_ax.x, z_ax.x, p_main.x),
                (x_ax.y, y_ax.y, z_ax.y, p_main.y),
                (x_ax.z, y_ax.z, z_ax.z, p_main.z),
                (0, 0, 0, 1),
            ))
            bras_ech = 4.8 / max(0.01, (p_coude - p_main).length)
            peau.data.transform(bras_rep.inverted() @ peau.matrix_world)
            peau.matrix_world = Matrix.Identity(4)
            peau.data.transform(Matrix.Diagonal((bras_ech * 0.6, bras_ech * 0.6, bras_ech * 1.0, 1.0)))
            bras_objs = [peau]
        for o in nouv:
            if o not in bras_objs:
                bpy.data.objects.remove(o, do_unlink=True)

    if not bras_objs:
        bm = bmesh.new()
        bm_boite(bm, (-0.48 * 0.6, -0.465 * 0.6, -0.20), (0.48 * 0.6, 0.465 * 0.6, 4.80))
        peau = obj_bm("Peau_Bras", bm)
        bras_objs = [peau]

    mat_peau = mat_base("RGX_PeauBras", (0.56, 0.30, 0.17), 0.0, 0.78)
    for o in bras_objs:
        o.data.materials.clear()
        o.data.materials.append(mat_peau)

    def cfr_angles(rx, ry, rz):
        return Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rz, 4, "Z")

    def look_at(pos, target, up=Vector((0, 1, 0))):
        look = (target - pos).normalized()
        right = look.cross(up).normalized()
        u = right.cross(look)
        return Matrix((
            (right.x, u.x, -look.x, pos.x),
            (right.y, u.y, -look.y, pos.y),
            (right.z, u.z, -look.z, pos.z),
            (0, 0, 0, 1),
        ))

    SHERIFF_HANCHE = Matrix.Translation((1.05, -1.25, -2.6)) @ cfr_angles(0.12, 0.24, 0.16)
    GRIP_CAM = SHERIFF_HANCHE @ Vector((0.0, -0.12, 0.14))
    VERS_COUDE = Vector((0.9, -1.05, 1.5)).normalized()
    cadre_gun_rbx = SHERIFF_HANCHE.inverted() @ look_at(GRIP_CAM, GRIP_CAM - VERS_COUDE, Vector((0, 1, 0)))

    bout_pos = Vector((0.0, Y_BOUCHE + 0.003, ZB))
    k = 2.3 / (bout_pos - PRISE).length
    R_rbx_to_bl = Matrix((
        (-1.0 / k, 0.0, 0.0, PRISE.x),
        (0.0, 0.0, 1.0 / k, PRISE.y),
        (0.0, 1.0 / k, 0.0, PRISE.z),
        (0.0, 0.0, 0.0, 1.0),
    ))
    M_bras_bl = R_rbx_to_bl @ cadre_gun_rbx
    for o in bras_objs:
        o.matrix_world = M_bras_bl
    return bras_objs, SHERIFF_HANCHE, R_rbx_to_bl


def rendus_qc():
    configurer_cycles(samples=RENDER_SAMPLES)
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.render.resolution_percentage = 100
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass

    w = bpy.data.worlds.new("Studio_RGX")
    scene.world = w
    if not w.node_tree:
        try:
            w.use_nodes = True
        except Exception:
            pass
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (0.020, 0.024, 0.034, 1.0)
    bg.inputs[1].default_value = 0.80

    studio_objs = []
    lampes = {}

    def lampe(nom, pos, energie, taille, couleur=(1.0, 1.0, 1.0), cible=(0.0, -0.09, 0.03)):
        d = bpy.data.lights.new(nom, "AREA")
        d.energy, d.size, d.color = energie, taille, couleur
        o = lier(bpy.data.objects.new(nom, d))
        o.location = pos
        o.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        studio_objs.append(o)
        lampes[nom] = d
        return o

    lampe("Key_Gauche", (0.46, -0.08, 0.38), 15.5, 0.42, (0.98, 0.99, 1.00))
    lampe("Rim_Avant",  (-0.44, -0.38, 0.24), 14.0, 0.46, (0.74, 0.88, 1.00))
    lampe("Top_Strip",  (0.00, -0.10, 0.56), 11.0, 0.95, (0.95, 0.98, 1.00))
    lampe("Fill_Droit", (-0.50, 0.08, 0.16),  8.0, 0.55, (0.85, 0.92, 1.00))
    lampe("Bounce_Bas", (0.24, -0.08, -0.34), 2.8, 0.60, (0.72, 0.94, 0.84))

    try:
        tree = bpy.data.node_groups.new("RGX_Bloom", "CompositorNodeTree")
        scene.compositing_node_group = tree
        rl = tree.nodes.new("CompositorNodeRLayers")
        gl = tree.nodes.new("CompositorNodeGlare")
        for inp in gl.inputs:
            if inp.name == "Type":
                inp.default_value = "Bloom"
            elif inp.name in ("Strength", "Intensity"):
                inp.default_value = 0.36
            elif inp.name == "Threshold":
                inp.default_value = 1.8
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        tree.links.new(rl.outputs["Image"], gl.inputs["Image"])
        tree.links.new(gl.outputs["Image"], out.inputs[0])
    except Exception:
        pass

    def cam(nom, mat, fov_v=None, lens=None, ortho=None):
        c = bpy.data.cameras.new(nom)
        c.clip_start = 0.002
        if ortho:
            c.type = "ORTHO"
            c.ortho_scale = ortho
        elif fov_v:
            c.sensor_fit = "VERTICAL"
            c.angle_y = math.radians(fov_v)
        elif lens:
            c.lens = lens
        o = lier(bpy.data.objects.new(nom, c))
        o.matrix_world = mat
        studio_objs.append(o)
        return o

    def regard(pos, cible):
        q = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y")
        return Matrix.Translation(pos) @ q.to_matrix().to_4x4()

    def rendre(c, fichier):
        t0 = time.time()
        scene.camera = c
        scene.render.filepath = os.path.join(REN_DIR, fichier)
        bpy.ops.render.render(write_still=True)
        print("  rendu %-30s %.1f s" % (fichier, time.time() - t0))

    bras_objs, SHERIFF_HANCHE, R_rbx_to_bl = importer_bras_existant()
    for o in bras_objs:
        o.hide_render = True
        o.hide_viewport = True

    # ---- 1) Profil Gauche complet
    rendre(cam("Cam_ProfilG", regard((0.56, -0.078, -0.012), (0.0, -0.078, -0.012)), ortho=0.43), "rgx_profil_gauche.png")

    # ---- 2) Profil Droit complet
    rendre(cam("Cam_ProfilD", regard((-0.56, -0.078, -0.012), (0.0, -0.078, -0.012)), ortho=0.43), "rgx_profil_droit.png")

    # ---- 3) 3/4 Avant Hero (proue en fourche railgun, vide d'air stabilisateur, bobines cuivre, ailes vitrées)
    cam_34av = cam("Cam_34Avant", regard((0.29, -0.45, 0.145), (0.0, -0.095, 0.020)), lens=56)
    rendre(cam_34av, "rgx_34_avant.png")

    # ---- 4) Gros Plan Macro Barillet Turbine + Aile Gullwing Vitrée + Prisme HUD « 06 » + Engrenages CNC
    rendre(cam("Cam_CloseBarillet", regard((0.172, -0.020, 0.072), (0.0, -0.002, 0.046)), lens=64), "rgx_closeup_barillet.png")

    # ---- 5) 3/4 Arrière Hero (vue FPS rapprochée : skylight sur turbine, HUD flottant 06, chien split-blade)
    rendre(cam("Cam_34Arriere", regard((0.23, 0.195, 0.145), (0.0, -0.055, 0.048)), lens=50), "rgx_34_arriere.png")

    # ---- 6) Visée ADS exacte
    rendre(cam("Cam_ADS", regard((0.0, YH1 + 0.19, VISEE_Z + 0.0002), (0.0, Y_BOUCHE - 1.0, VISEE_Z + 0.0002)), fov_v=28), "rgx_ads.png")

    # ---- 7) BONUS ANIMATION : POSE « OVERCLOCK / INSPECT DÉPLOYÉ » (ailes gullwing 42°, lames ouvertes, chien armé !)
    sauv_pose = {g: (o.location.copy(), o.rotation_euler.copy()) for g, o in FINAUX.items()}
    for g in ("Aile_Gauche", "Aile_Gauche_Verre", "Aile_Gauche_Neon"):
        FINAUX[g].rotation_euler.y = math.radians(-42.0)  # s'ouvre vers le haut-gauche !
    for g in ("Aile_Droite", "Aile_Droite_Verre", "Aile_Droite_Neon"):
        FINAUX[g].rotation_euler.y = math.radians(42.0)   # s'ouvre symétriquement vers le haut-droite !
    for g in ("Shroud_Haut", "Shroud_Haut_Verre", "Shroud_Haut_Neon"):
        FINAUX[g].location.z += 0.0055
        FINAUX[g].rotation_euler.x = math.radians(-3.0)
    for g in ("Shroud_Bas", "Shroud_Bas_Verre", "Shroud_Bas_Neon"):
        FINAUX[g].location.z -= 0.0040
        FINAUX[g].rotation_euler.x = math.radians(2.5)
    for g in ("Barillet_Cylinder", "Barillet_Cartouches", "Barillet_Neon_Core"):
        FINAUX[g].rotation_euler.y = math.radians(30.0)
    for g in ("Chien_Hammer", "Chien_Neon"):
        FINAUX[g].rotation_euler.x = math.radians(-28.0)
    rendre(cam_34av, "rgx_overclock_deployed.png")
    # Remise à la pose de repos EXACTE avant la vue FPS et l'export !
    for g, (loc0, rot0) in sauv_pose.items():
        FINAUX[g].location = loc0
        FINAUX[g].rotation_euler = rot0

    # ---- 8) VUE FPS EXACTE AVEC TON BRAS EXISTANT (SHERIFF_HANCHE + Bras.fbx, FOV 80°)
    M_cam_raw = R_rbx_to_bl @ SHERIFF_HANCHE.inverted()
    loc_cam, rot_cam, _ = M_cam_raw.decompose()
    M_cam_fps = Matrix.Translation(loc_cam) @ rot_cam.to_matrix().to_4x4()

    bg.inputs[0].default_value = (0.09, 0.14, 0.21, 1.0)
    bg.inputs[1].default_value = 1.0
    lampes["Key_Gauche"].energy = 7.5
    lampes["Fill_Droit"].energy = 4.5
    lampes["Top_Strip"].energy = 6.5
    for o in bras_objs:
        o.hide_render = False
        o.hide_viewport = False

    rendre(cam("Cam_FPS_Bras", M_cam_fps, fov_v=80.0), "rgx_fps_bras.png")

    for o in studio_objs + bras_objs:
        bpy.data.objects.remove(o, do_unlink=True)


# =================================================================== EXPORT FBX ROBLOX-READY
def exporter_fbx():
    bpy.ops.object.select_all(action="DESELECT")
    for o in list(FINAUX.values()) + MARQ + [muzzle]:
        o.select_set(True)
    f = os.path.join(SORTIE, "Sheriff_RGX.fbx")
    bpy.ops.export_scene.fbx(
        filepath=f,
        use_selection=True,
        object_types={"MESH", "EMPTY"},
        use_mesh_modifiers=True,
        mesh_smooth_type="FACE",
        use_tspace=True,
        global_scale=1.0 / STUD,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_ALL",
        axis_forward="-Z",
        axis_up="Y",
        bake_space_transform=True,
        path_mode="STRIP",
        embed_textures=False,
        add_leaf_bones=False,
    )
    print("  FBX exporté :", f)
    return f


# =================================================================== EXÉCUTION PRINCIPALE
if EN_DIRECT:
    for nom, pos, e, t, c in (
        ("RGX_Key",  (0.46, -0.08, 0.38), 15.0, 0.42, (0.98, 0.99, 1.0)),
        ("RGX_Rim",  (-0.42, -0.36, 0.24), 13.0, 0.45, (0.74, 0.88, 1.0)),
        ("RGX_Top",  (0.0, -0.10, 0.56),  11.0, 0.95, (1.0, 1.0, 1.0)),
    ):
        d = bpy.data.lights.new(nom, "AREA")
        d.energy, d.size, d.color = e, t, c
        o = lier(bpy.data.objects.new(nom, d))
        o.location = pos
        o.rotation_euler = (Vector((0, -0.09, 0.04)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    for zone3d in bpy.context.screen.areas:
        if zone3d.type == "VIEW_3D":
            sp = zone3d.spaces.active
            sp.shading.type = "MATERIAL"
            sp.clip_start = 0.001
            r = sp.region_3d
            r.view_location = Vector((0.0, -0.09, 0.02))
            r.view_distance = 0.47
            r.view_rotation = Vector((0.46, -0.36, 0.16)).to_track_quat("Z", "Y")
    bpy.ops.object.select_all(action="DESELECT")
    montrer(0.05)
    print(f"Sheriff RGX HYPERCORE PRIME ({CHROMA_NOM}) chargé en direct : {TRIS} triangles")
else:
    uv_atlas()
    tex = []
    if os.environ.get("SANS_BAKE") != "1":
        tex = bake_tout()
    if os.environ.get("SANS_RENDU") != "1":
        rendus_qc()
    fbx = None
    if os.environ.get("SANS_EXPORT") != "1":
        fbx = exporter_fbx()
    blend = os.path.join(SORTIE, "Sheriff_RGX.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    print("\n=== FICHIERS PRODUITS ===")
    for f in tex + ([fbx] if fbx else []) + [blend]:
        print("  ", f)
    print("TOTAL TRIANGLES :", TRIS)
