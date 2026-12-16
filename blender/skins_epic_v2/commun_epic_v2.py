# -*- coding: utf-8 -*-
"""
SIX SHOTS — Outils communs v2 des 10 Sheriffs ÉPIQUES (refonte artistique complète).

Architecture propre et autonome (ne sous-classe PAS ForgeRare) :
  - Primitives sculpturales bmesh : prismes 2D extrudés, lofts multi-sections, tubes courbes,
    anneaux usinés, cylindres, gemmes facettées, vis 8 pans, chanfreins & lissage propre.
  - Barillet 6 coups réaliste (6 chambres percées + 6 cartouches individuelles Barillet_Cartouche_1..6
    + étoile d'éjection + tige coaxiale + grue), personnalisable par style artistique.
  - Matériaux PBR Cycles riches (métal brossé + usure d'arêtes Pointiness, pierre/basalte,
    porcelaine/céramique, cuir grainé, bois laqué, carbone tissé, bronze vert-de-gris, caoutchouc,
    lueur émissive fine, vitre teintée).
  - Atlas UV commun + bake 1024x1024 sans bavure (marge 0 + dilatation numpy propre) + rendus QA
    (vitrine_hero, vitrine_profil, vue_jeu FPS exact avec Bras.fbx, vue_ads exact) + export FBX.
"""
import os
import sys
import math
import time
import json
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

RACINE_BLENDER = r"C:\Users\User\Documents\SixShots\blender"
RACINE_V2 = os.path.join(RACINE_BLENDER, "skins_epic_v2")
STUDIO = r"C:\Users\User\.claude\skills\blender-armes\scripts\studio_rendu.py"
BRAS_FBX = os.path.join(RACINE_BLENDER, "Bras.fbx")
EN_DIRECT = not bpy.app.background

# ------------------------------------------------------------------ REPÈRES DE RÉFÉRENCE (mètres)
# Convention : +X = flanc GAUCHE vu en jeu (ouverture barillet), -Y = avant (canon), +Z = haut.
REF = {
    "Prise": Vector((0.0, 0.0280, -0.0140)),
    "Haut": Vector((0.0, 0.0280, 0.1060)),
    "Bout": Vector((0.0, -0.2350, 0.0600)),
    "Centre": Vector((0.0, -0.0185, 0.0465)),
    "Visee": Vector((0.0, 0.0285, 0.0942)),
    "AxeChien": Vector((0.0, 0.0210, 0.0410)),
    "AxeDetente": Vector((0.0, -0.0075, 0.0115)),
    "AxeGrue": Vector((0.0065, -0.0185, 0.0205)),
}

TOL = {
    "Prise": (0.0005, 0.0005, 0.0005),
    "Haut": (0.0005, 0.0005, 0.0300),
    "Bout": (0.0005, 0.0080, 0.0060),
    "Centre": (0.0005, 0.0040, 0.0030),
    "Visee": (0.0005, 0.0300, 0.0060),
    "AxeChien": (0.0005, 0.0060, 0.0060),
}

BUDGET = (5000, 14500)
MAX_PAR_PIECE = 9500

INTERDITS = (
    "Aile", "Shroud", "Wing", "Crystal", "Reservoir", "Eau_", "Neon", "Verre",
    "Teinte", "Reflet", "Eclat", "Poli", "Clair", "Compteur", "Bordure",
    "Bordeaux", "Rouge", "Noir", "Fonce", "Acier", "Crosse_", "Trigger",
    "Crane", "Handle", "Bras", "Interne", "Flux", "Piston", "Pompe",
)


def base_nom(nom):
    return nom.split(".")[0] if nom else nom


def srgb(c):
    """Couleur sRGB 0-255 (ou 0-1) -> RGBA linéaire pour Blender."""
    out = []
    mx = max(c[:3])
    for v in c[:3]:
        v = v / 255.0 if mx > 1.0 else float(v)
        v = max(0.0, min(1.0, v))
        out.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def obj_pos_monde(o):
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return sum(pts, Vector()) / 8.0


def compter_tris(o):
    if o.type != "MESH" or not o.data:
        return 0
    return sum(max(0, len(p.vertices) - 2) for p in o.data.polygons)


# ------------------------------------------------------------------ CYCLES GPU
def activer_cycles(echantillons=16):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = echantillons
    s.cycles.use_denoising = echantillons >= 16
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
                    s.cycles.device = "GPU"
                    return backend
            except Exception:
                continue
    except Exception:
        pass
    s.cycles.device = "CPU"
    return "CPU"


# ------------------------------------------------------------------ MATÉRIAUX PBR RICHES
def nouveau_mat(nom):
    m = bpy.data.materials.get(nom)
    if m is None:
        m = bpy.data.materials.new(nom)
    try:
        m.use_nodes = True
    except Exception:
        pass
    n, l = m.node_tree.nodes, m.node_tree.links
    for x in list(n):
        n.remove(x)
    out = n.new("ShaderNodeOutputMaterial")
    out.location = (500, 0)
    b = n.new("ShaderNodeBsdfPrincipled")
    b.location = (180, 0)
    l.new(b.outputs[0], out.inputs["Surface"])
    return m, n, l, b


def bsdf_de(m):
    return next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")


def _coords(n):
    tc = n.new("ShaderNodeTexCoord")
    tc.location = (-900, 0)
    return tc


def _bump(n, l, b, hauteur_sock, force=0.12, dist=0.002):
    bp = n.new("ShaderNodeBump")
    bp.location = (-40, -320)
    bp.inputs["Strength"].default_value = force
    bp.inputs["Distance"].default_value = dist
    l.new(hauteur_sock, bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return bp


def mat_metal_brosse(nom, col_base, col_arete=None, metal=0.88, rugo=0.36, echelle_grain=180.0, force_bump=0.06):
    """Métal satiné brossé avec micro-grain directionnel et subtile usure sur les arêtes (Pointiness)."""
    m, n, l, b = nouveau_mat(nom)
    c1 = srgb(col_base)
    c2 = srgb(col_arete) if col_arete else tuple(min(1.0, x * 1.28 + 0.04) for x in c1[:3]) + (1.0,)
    tc = _coords(n)
    mp = n.new("ShaderNodeMapping")
    mp.location = (-700, 120)
    mp.inputs["Scale"].default_value = (echelle_grain * 0.25, echelle_grain, echelle_grain * 0.25)
    l.new(tc.outputs["Object"], mp.inputs["Vector"])

    ns = n.new("ShaderNodeTexNoise")
    ns.location = (-480, 120)
    ns.inputs["Scale"].default_value = 2.0
    ns.inputs["Detail"].default_value = 6.0
    ns.inputs["Roughness"].default_value = 0.65
    l.new(mp.outputs["Vector"], ns.inputs["Vector"])

    geom = n.new("ShaderNodeNewGeometry")
    geom.location = (-480, 340)
    mr = n.new("ShaderNodeMapRange")
    mr.location = (-260, 340)
    mr.inputs["From Min"].default_value = 0.50
    mr.inputs["From Max"].default_value = 0.60
    mr.clamp = True
    l.new(geom.outputs["Pointiness"], mr.inputs["Value"])

    # Mélange couleur base -> arêtes éclaircies
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.location = (-40, 220)
    mix.inputs["A"].default_value = c1
    mix.inputs["B"].default_value = c2
    l.new(mr.outputs["Result"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Metallic"].default_value = metal

    # Variation de rugosité subtile (toujours >= 0.30 pour éviter ciel blanc Roblox)
    r_lo = max(0.30, rugo - 0.04)
    r_hi = min(0.85, rugo + 0.06)
    mr_r = n.new("ShaderNodeMapRange")
    mr_r.location = (-220, -40)
    mr_r.inputs["To Min"].default_value = r_lo
    mr_r.inputs["To Max"].default_value = r_hi
    mr_r.clamp = True
    l.new(ns.outputs["Fac"], mr_r.inputs["Value"])
    l.new(mr_r.outputs["Result"], b.inputs["Roughness"])

    if force_bump > 0:
        _bump(n, l, b, ns.outputs["Fac"], force=force_bump, dist=0.0012)
    return m


def mat_ceramique(nom, col_base, col_veine=None, rugo=0.34, echelle=38.0, force_bump=0.04):
    """Porcelaine, céramique ou émail satiné très propre, avec subtile texture minérale."""
    m, n, l, b = nouveau_mat(nom)
    c1 = srgb(col_base)
    c2 = srgb(col_veine) if col_veine else tuple(max(0.0, x * 0.90) for x in c1[:3]) + (1.0,)
    tc = _coords(n)
    ns = n.new("ShaderNodeTexNoise")
    ns.location = (-480, 120)
    ns.inputs["Scale"].default_value = echelle
    ns.inputs["Detail"].default_value = 5.0
    ns.inputs["Roughness"].default_value = 0.55
    l.new(tc.outputs["Object"], ns.inputs["Vector"])

    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.location = (-80, 180)
    mix.inputs["A"].default_value = c1
    mix.inputs["B"].default_value = c2
    mr = n.new("ShaderNodeMapRange")
    mr.location = (-280, 180)
    mr.inputs["From Min"].default_value = 0.35
    mr.inputs["From Max"].default_value = 0.72
    mr.inputs["To Max"].default_value = 0.35
    mr.clamp = True
    l.new(ns.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Metallic"].default_value = 0.04
    mr_r = n.new("ShaderNodeMapRange")
    mr_r.location = (-220, -40)
    mr_r.inputs["To Min"].default_value = max(0.24, rugo - 0.03)
    mr_r.inputs["To Max"].default_value = min(0.75, rugo + 0.05)
    l.new(ns.outputs["Fac"], mr_r.inputs["Value"])
    l.new(mr_r.outputs["Result"], b.inputs["Roughness"])

    if force_bump > 0:
        _bump(n, l, b, ns.outputs["Fac"], force=force_bump, dist=0.001)
    return m


def mat_pierre_basalte(nom, col_base, col_arete, metal=0.28, rugo=0.58, echelle=55.0, force_bump=0.22):
    """Basalte volcanique / pierre taillée avec micro-facettes Voronoi et arêtes métallisées."""
    m, n, l, b = nouveau_mat(nom)
    tc = _coords(n)
    vor = n.new("ShaderNodeTexVoronoi")
    vor.location = (-520, -140)
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = echelle
    l.new(tc.outputs["Object"], vor.inputs["Vector"])

    ns = n.new("ShaderNodeTexNoise")
    ns.location = (-520, 120)
    ns.inputs["Scale"].default_value = echelle * 1.4
    ns.inputs["Detail"].default_value = 8.0
    l.new(tc.outputs["Object"], ns.inputs["Vector"])

    geom = n.new("ShaderNodeNewGeometry")
    geom.location = (-520, 340)
    mr_p = n.new("ShaderNodeMapRange")
    mr_p.location = (-280, 340)
    mr_p.inputs["From Min"].default_value = 0.50
    mr_p.inputs["From Max"].default_value = 0.59
    mr_p.clamp = True
    l.new(geom.outputs["Pointiness"], mr_p.inputs["Value"])

    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.location = (-60, 220)
    mix.inputs["A"].default_value = srgb(col_base)
    mix.inputs["B"].default_value = srgb(col_arete)
    l.new(mr_p.outputs["Result"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Metallic"].default_value = metal
    mr_r = n.new("ShaderNodeMapRange")
    mr_r.location = (-220, -20)
    mr_r.inputs["To Min"].default_value = max(0.38, rugo - 0.08)
    mr_r.inputs["To Max"].default_value = min(0.88, rugo + 0.12)
    l.new(ns.outputs["Fac"], mr_r.inputs["Value"])
    l.new(mr_r.outputs["Result"], b.inputs["Roughness"])

    m_h = n.new("ShaderNodeMath")
    m_h.operation = "MULTIPLY_ADD"
    m_h.location = (-260, -240)
    m_h.inputs[1].default_value = 0.55
    l.new(ns.outputs["Fac"], m_h.inputs[0])
    l.new(vor.outputs["Distance"], m_h.inputs[2])
    _bump(n, l, b, m_h.outputs["Value"], force=force_bump, dist=0.0025)
    return m


def mat_grip(nom, col_base, col_creux=None, rugo=0.68, echelle=140.0, force_bump=0.18):
    """Grip texturé (cuir, caoutchouc, cordon tressé, polymère quadrillé) non métallique."""
    m, n, l, b = nouveau_mat(nom)
    c1 = srgb(col_base)
    c2 = srgb(col_creux) if col_creux else tuple(max(0.0, x * 0.68) for x in c1[:3]) + (1.0,)
    tc = _coords(n)
    vor = n.new("ShaderNodeTexVoronoi")
    vor.location = (-500, 40)
    vor.inputs["Scale"].default_value = echelle
    l.new(tc.outputs["Object"], vor.inputs["Vector"])

    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.location = (-80, 160)
    mix.inputs["A"].default_value = c1
    mix.inputs["B"].default_value = c2
    l.new(vor.outputs["Distance"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Roughness"].default_value = rugo
    _bump(n, l, b, vor.outputs["Distance"], force=force_bump, dist=0.0018)
    return m


def mat_bois_laque(nom, col_clair, col_sombre, rugo=0.42, echelle=32.0, force_bump=0.08):
    """Bois veiné / laque artisanale avec ondes organiques."""
    m, n, l, b = nouveau_mat(nom)
    tc = _coords(n)
    wv = n.new("ShaderNodeTexWave")
    wv.location = (-500, 100)
    wv.wave_type = "BANDS"
    wv.bands_direction = "Z"
    wv.inputs["Scale"].default_value = echelle
    wv.inputs["Distortion"].default_value = 6.0
    wv.inputs["Detail"].default_value = 4.0
    l.new(tc.outputs["Object"], wv.inputs["Vector"])

    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.location = (-80, 160)
    mix.inputs["A"].default_value = srgb(col_clair)
    mix.inputs["B"].default_value = srgb(col_sombre)
    l.new(wv.outputs["Fac"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])

    b.inputs["Metallic"].default_value = 0.02
    b.inputs["Roughness"].default_value = rugo
    _bump(n, l, b, wv.outputs["Fac"], force=force_bump, dist=0.0012)
    return m


def mat_carbone(nom, col_clair=(72, 78, 86), col_sombre=(46, 50, 56), rugo=0.46, echelle=180.0):
    """Fibre de carbone tissée (checker fin + micro-relief)."""
    m, n, l, b = nouveau_mat(nom)
    tc = _coords(n)
    chk = n.new("ShaderNodeTexChecker")
    chk.location = (-480, 120)
    chk.inputs["Scale"].default_value = echelle
    chk.inputs["Color1"].default_value = srgb(col_clair)
    chk.inputs["Color2"].default_value = srgb(col_sombre)
    l.new(tc.outputs["Object"], chk.inputs["Vector"])
    l.new(chk.outputs["Color"], b.inputs["Base Color"])

    b.inputs["Metallic"].default_value = 0.22
    mr = n.new("ShaderNodeMapRange")
    mr.location = (-220, -40)
    mr.inputs["To Min"].default_value = max(0.36, rugo - 0.06)
    mr.inputs["To Max"].default_value = min(0.75, rugo + 0.08)
    l.new(chk.outputs["Fac"], mr.inputs["Value"])
    l.new(mr.outputs["Result"], b.inputs["Roughness"])
    _bump(n, l, b, chk.outputs["Fac"], force=0.08, dist=0.0008)
    return m


def mat_verdigris(nom, col_metal=(72, 118, 124), col_patine=(104, 168, 152), rugo=0.44):
    """Acier/bronze marin patiné vert-de-gris dans les creux."""
    m, n, l, b = nouveau_mat(nom)
    tc = _coords(n)
    ns = n.new("ShaderNodeTexNoise")
    ns.location = (-500, 120)
    ns.inputs["Scale"].default_value = 42.0
    ns.inputs["Detail"].default_value = 7.0
    l.new(tc.outputs["Object"], ns.inputs["Vector"])

    mr = n.new("ShaderNodeMapRange")
    mr.location = (-260, 120)
    mr.inputs["From Min"].default_value = 0.48
    mr.inputs["From Max"].default_value = 0.68
    mr.clamp = True
    l.new(ns.outputs["Fac"], mr.inputs["Value"])

    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.location = (-40, 200)
    mix.inputs["A"].default_value = srgb(col_metal)
    mix.inputs["B"].default_value = srgb(col_patine)
    l.new(mr.outputs["Result"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], b.inputs["Base Color"])

    mr_m = n.new("ShaderNodeMapRange")
    mr_m.location = (-220, -40)
    mr_m.inputs["To Min"].default_value = 0.82
    mr_m.inputs["To Max"].default_value = 0.25
    l.new(mr.outputs["Result"], mr_m.inputs["Value"])
    l.new(mr_m.outputs["Result"], b.inputs["Metallic"])

    mr_r = n.new("ShaderNodeMapRange")
    mr_r.location = (-220, -220)
    mr_r.inputs["To Min"].default_value = max(0.34, rugo - 0.04)
    mr_r.inputs["To Max"].default_value = 0.72
    l.new(mr.outputs["Result"], mr_r.inputs["Value"])
    l.new(mr_r.outputs["Result"], b.inputs["Roughness"])

    _bump(n, l, b, ns.outputs["Fac"], force=0.14, dist=0.0018)
    return m


def mat_lueur(nom, couleur, force=3.6):
    """Matériau néon émissif (NON cuit dans l'atlas PBR, réglé Neon dans Roblox)."""
    m, n, l, b = nouveau_mat(nom)
    c = srgb(couleur)
    b.inputs["Base Color"].default_value = c
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = force
    b.inputs["Roughness"].default_value = 0.2
    return m


def mat_vitre(nom, couleur, transp=0.60):
    """Matériau vitre/lentille (NON cuit dans l'atlas PBR, réglé Glass dans Roblox)."""
    m, n, l, b = nouveau_mat(nom)
    b.inputs["Base Color"].default_value = srgb(couleur)
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["Alpha"].default_value = max(0.12, 1.0 - transp)
    b.inputs["Transmission Weight"].default_value = 0.65
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    return m


# ------------------------------------------------------------------ PRIMITIVES SCULPTURALES BMESH
def bm_boite(bm, p0, p1, xform=None):
    x0, y0, z0 = min(p0[0], p1[0]), min(p0[1], p1[1]), min(p0[2], p1[2])
    x1, y1, z1 = max(p0[0], p1[0]), max(p0[1], p1[1]), max(p0[2], p1[2])
    sx, sy, sz = x1 - x0, y1 - y0, z1 - z0
    if sx < 1e-6 or sy < 1e-6 or sz < 1e-6:
        return []
    cx, cy, cz = (x0 + x1) * 0.5, (y0 + y1) * 0.5, (z0 + z1) * 0.5
    M = Matrix.Translation((cx, cy, cz)) @ Matrix.Diagonal((sx, sy, sz, 1.0))
    if xform is not None:
        M = xform @ M
    res = bmesh.ops.create_cube(bm, size=1.0, matrix=M)
    return res["verts"]


def bm_prisme(bm, pts_yz, x0, x1):
    """Extrude un profil 2D (y, z) de x0 à x1 (triangulation concave sûre pour les faces latérales)."""
    if len(pts_yz) < 3 or abs(x1 - x0) < 1e-6:
        return []
    xa, xb = min(x0, x1), max(x0, x1)
    # Garantit orientation anti-horaire dans le plan (Y, Z)
    aire = 0.0
    n = len(pts_yz)
    for i in range(n):
        y1, z1 = pts_yz[i]
        y2, z2 = pts_yz[(i + 1) % n]
        aire += y1 * z2 - y2 * z1
    pts = list(pts_yz) if aire >= 0 else list(reversed(pts_yz))
    v_a = [bm.verts.new((xa, y, z)) for (y, z) in pts]
    v_b = [bm.verts.new((xb, y, z)) for (y, z) in pts]
    try:
        bm.faces.new(list(reversed(v_a)))
    except ValueError:
        pass
    try:
        bm.faces.new(v_b)
    except ValueError:
        pass
    for i in range(n):
        j = (i + 1) % n
        try:
            bm.faces.new((v_a[i], v_a[j], v_b[j], v_b[i]))
        except ValueError:
            pass
    return v_a + v_b


def bm_loft(bm, sections, fermer_debut=True, fermer_fin=True):
    """Relie une suite de boucles fermées de même nombre de sommets 3D."""
    if len(sections) < 2:
        return []
    n = len(sections[0])
    rings = [[bm.verts.new(Vector(p)) for p in sec] for sec in sections]
    for r in range(len(rings) - 1):
        a, b = rings[r], rings[r + 1]
        for i in range(n):
            j = (i + 1) % n
            try:
                bm.faces.new((a[i], a[j], b[j], b[i]))
            except ValueError:
                pass
    if fermer_debut:
        try:
            bm.faces.new(list(reversed(rings[0])))
        except ValueError:
            pass
    if fermer_fin:
        try:
            bm.faces.new(rings[-1])
        except ValueError:
            pass
    return [v for r in rings for v in r]


def bm_cyl(bm, r, a0, a1, centre=(0.0, 0.0), seg=20, axe="Y", rot=0.0, r2=None):
    """Cylindre ou cône tronqué aligné sur X, Y ou Z."""
    if r2 is None:
        r2 = r
    lo, hi = min(a0, a1), max(a0, a1)
    h = hi - lo
    if h < 1e-6:
        return []
    mid = (lo + hi) * 0.5
    c0, c1 = centre
    if axe == "Y":
        M = Matrix.Translation((c0, mid, c1)) @ Matrix.Rotation(-math.pi * 0.5, 4, "X") @ Matrix.Rotation(rot, 4, "Z")
    elif axe == "X":
        M = Matrix.Translation((mid, c0, c1)) @ Matrix.Rotation(math.pi * 0.5, 4, "Y") @ Matrix.Rotation(rot, 4, "Z")
    else:
        M = Matrix.Translation((c0, c1, mid)) @ Matrix.Rotation(rot, 4, "Z")
    res = bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=seg,
        radius1=r if a0 <= a1 else r2,
        radius2=r2 if a0 <= a1 else r,
        depth=h, matrix=M
    )
    return res["verts"]


def bm_anneau(bm, centre, r_ext, r_int, ep, axe="Y", seg=24, rot=0.0):
    """Anneau creux usiné (bague, astrolabe, collier de scaphandre, anneau orbital)."""
    c = Vector(centre)
    h = ep * 0.5
    if axe == "Y":
        u_vec, v_vec, w_vec = Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0))
    elif axe == "X":
        u_vec, v_vec, w_vec = Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))
    else:
        u_vec, v_vec, w_vec = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    out_a, out_b, in_a, in_b = [], [], [], []
    for k in range(seg):
        ang = rot + 2.0 * math.pi * k / seg
        d = u_vec * math.cos(ang) + v_vec * math.sin(ang)
        out_a.append(bm.verts.new(c + d * r_ext - w_vec * h))
        out_b.append(bm.verts.new(c + d * r_ext + w_vec * h))
        in_a.append(bm.verts.new(c + d * r_int - w_vec * h))
        in_b.append(bm.verts.new(c + d * r_int + w_vec * h))
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new((out_a[k], out_a[j], out_b[j], out_b[k]))
        bm.faces.new((in_b[k], in_b[j], in_a[j], in_a[k]))
        bm.faces.new((out_b[k], out_b[j], in_b[j], in_b[k]))
        bm.faces.new((in_a[k], in_a[j], out_a[j], out_a[k]))
    return out_a + out_b + in_a + in_b


def bm_tube_courbe(bm, points, rayons, seg=10, fermer=True):
    """Balaye un tube rond le long d'une polyligne 3D (pontet courbé, tuyau, tentacule, arceau)."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    if n < 2:
        return []
    if isinstance(rayons, (int, float)):
        rads = [float(rayons)] * n
    else:
        rads = list(rayons)
    sections = []
    up_ref = Vector((0, 0, 1))
    for i, p in enumerate(pts):
        if i == 0:
            tang = (pts[1] - pts[0]).normalized()
        elif i == n - 1:
            tang = (pts[-1] - pts[-2]).normalized()
        else:
            tang = (pts[i + 1] - pts[i - 1]).normalized()
        if abs(tang.dot(up_ref)) > 0.94:
            ref = Vector((1, 0, 0))
        else:
            ref = up_ref
        u = tang.cross(ref).normalized()
        v = tang.cross(u).normalized()
        r = rads[i]
        sec = [p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)]
        sections.append(sec)
    return bm_loft(bm, sections, fermer_debut=fermer, fermer_fin=fermer)


def bm_gemme(bm, centre, rx, ry, rz, seg=6):
    """Cristal / gemme bipyramidal facetté centré sur centre."""
    c = Vector(centre)
    v_av = bm.verts.new(c + Vector((0, -ry, 0)))
    v_ar = bm.verts.new(c + Vector((0, ry, 0)))
    ring = [
        bm.verts.new(c + Vector((rx * math.cos(2 * math.pi * k / seg), 0.0, rz * math.sin(2 * math.pi * k / seg))))
        for k in range(seg)
    ]
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new((v_av, ring[j], ring[k]))
        bm.faces.new((v_ar, ring[k], ring[j]))
    return [v_av, v_ar] + ring


def bm_vis(bm, pos, axe="X", rayon=0.0020, prof=0.0012, seg=8):
    """Petite vis / rivet 8 pans propre (zéro biseau coûteux)."""
    px, py, pz = pos
    if axe == "X":
        return bm_cyl(bm, rayon, px - prof * 0.5, px + prof * 0.5, (py, pz), seg=seg, axe="X")
    elif axe == "Y":
        return bm_cyl(bm, rayon, py - prof * 0.5, py + prof * 0.5, (px, pz), seg=seg, axe="Y")
    return bm_cyl(bm, rayon, pz - prof * 0.5, pz + prof * 0.5, (px, py), seg=seg, axe="Z")


def sec_octogone(y, cz, rx, rz, chanf=0.28):
    """Section octogonale chanfreinée dans le plan XZ à la coordonnée Y."""
    cx, cz_ = rx * (1.0 - chanf), rz * (1.0 - chanf)
    return [
        (cx, y, cz + rz), (rx, y, cz + cz_), (rx, y, cz - cz_), (cx, y, cz - rz),
        (-cx, y, cz - rz), (-rx, y, cz - cz_), (-rx, y, cz + cz_), (-cx, y, cz + rz),
    ]


def sec_ellipse(y, cz, rx, rz, seg=12, rot=0.0):
    return [
        (rx * math.cos(rot + 2 * math.pi * k / seg), y, cz + rz * math.sin(rot + 2 * math.pi * k / seg))
        for k in range(seg)
    ]


def sec_hex(y, cz, rx, rz, rot=0.0):
    return sec_ellipse(y, cz, rx, rz, seg=6, rot=rot)


# ------------------------------------------------------------------ CONSTRUCTEUR DE SKIN ÉPIQUE V2
class ConstructeurEpic:
    """Contexte de construction propre pour un skin Épique v2 entièrement sur mesure."""

    def __init__(self, id_skin, dossier=None):
        self.id = id_skin
        self.dossier = dossier or os.path.join(RACINE_V2, id_skin)
        os.makedirs(self.dossier, exist_ok=True)
        self.nom_coll = "EpicV2_" + id_skin
        self.scene = None
        self.coll = None
        self.mats = {}
        self.objs = {}
        self._groupes = {}   # nom_piece_finale -> list[(obj, lisse)]
        self._preparer_scene()

    def _preparer_scene(self):
        if EN_DIRECT:
            sc = bpy.data.scenes.get(self.nom_coll) or bpy.data.scenes.new(self.nom_coll)
            try:
                bpy.context.window.scene = sc
            except Exception:
                pass
            self.scene = sc
        else:
            self.scene = bpy.context.scene
            for o in list(self.scene.objects):
                bpy.data.objects.remove(o, do_unlink=True)
        coll = bpy.data.collections.get(self.nom_coll)
        if coll is None:
            coll = bpy.data.collections.new(self.nom_coll)
        if coll.name not in self.scene.collection.children:
            self.scene.collection.children.link(coll)
        for o in list(coll.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        self.coll = coll
        self.scene.unit_settings.scale_length = 1.0

    def mat(self, cle, materiau):
        self.mats[cle] = materiau
        return materiau

    def ajouter_partie(self, groupe, nom_sub, fn_bmesh, mat_cle, bevel=0.0007, bevel_seg=1,
                       bevel_angle=34.0, lisse=True, trianguler=True):
        """Crée un sous-mesh bmesh, applique biseau/normales/triangulation proprement et l'ajoute au groupe."""
        bm = bmesh.new()
        fn_bmesh(bm)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(f"{self.id}_{nom_sub}")
        bm.to_mesh(me)
        bm.free()

        o = bpy.data.objects.new(f"{self.id}_{nom_sub}", me)
        self.coll.objects.link(o)
        m = self.mats[mat_cle] if isinstance(mat_cle, str) else mat_cle
        o.data.materials.append(m)

        if lisse:
            o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
        else:
            o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))

        if bevel and bevel > 0.0:
            mod = o.modifiers.new("Bevel", "BEVEL")
            mod.width = bevel
            mod.segments = int(bevel_seg)
            mod.limit_method = "ANGLE"
            mod.angle_limit = math.radians(bevel_angle)
            mod.use_clamp_overlap = True
            mod.harden_normals = False
        if trianguler:
            mt = o.modifiers.new("Tri", "TRIANGULATE")
            mt.min_vertices = 5

        # Fige les modificateurs sans dépendre de bpy.ops (marche en direct ET headless)
        deps = bpy.context.evaluated_depsgraph_get()
        eval_o = o.evaluated_get(deps)
        me_eval = bpy.data.meshes.new_from_object(eval_o, preserve_all_data_layers=True, depsgraph=deps)
        o.modifiers.clear()
        old_me = o.data
        o.data = me_eval
        bpy.data.meshes.remove(old_me)

        self._groupes.setdefault(groupe, []).append(o)
        return o

    def joindre_groupes(self):
        """Joint tous les sous-objets de chaque groupe en un seul MeshPart propre nommé exactement `groupe`."""
        vl = bpy.context.view_layer
        vl.update()
        for nom_groupe, liste in list(self._groupes.items()):
            if not liste:
                continue
            for o in vl.objects:
                if o is not None:
                    o.select_set(False)
            for o in liste:
                o.select_set(True)
            vl.objects.active = liste[0]
            if len(liste) > 1:
                with bpy.context.temp_override(
                    active_object=liste[0], object=liste[0],
                    selected_objects=liste, selected_editable_objects=liste
                ):
                    bpy.ops.object.join()
            o_fin = liste[0]
            o_fin.name = nom_groupe
            o_fin.data.name = f"{self.id}_{nom_groupe}"
            # Applique toute transformation restante
            o_fin.data.transform(o_fin.matrix_world)
            o_fin.matrix_world = Matrix.Identity(4)
            self.objs[nom_groupe] = o_fin
        self._groupes.clear()

    def marqueur(self, nom, pos):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=0.003, matrix=Matrix.Translation(Vector(pos)))
        me = bpy.data.meshes.new("Marqueur_" + nom)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("Marqueur_" + nom, me)
        self.coll.objects.link(o)
        o.hide_render = True
        if EN_DIRECT:
            o.hide_set(True)
        self.objs["Marqueur_" + nom] = o
        return o

    def poser_marqueurs_base(self, bout=None, centre=None, visee=None, axe_chien=None, axe_det=None, axe_grue=None):
        """Pose les 8 marqueurs obligatoires du jeu (Prise & Haut toujours exacts)."""
        self.marqueur("Prise", REF["Prise"])
        self.marqueur("Haut", REF["Haut"])
        self.marqueur("Bout", bout if bout is not None else REF["Bout"])
        self.marqueur("Centre", centre if centre is not None else REF["Centre"])
        self.marqueur("Visee", visee if visee is not None else REF["Visee"])
        self.marqueur("AxeChien", axe_chien if axe_chien is not None else REF["AxeChien"])
        self.marqueur("AxeDetente", axe_det if axe_det is not None else REF["AxeDetente"])
        self.marqueur("AxeGrue", axe_grue if axe_grue is not None else REF["AxeGrue"])

    # -------------------------------------------------------------- BARILLET + 6 CARTOUCHES + GRUE
    def construire_barillet_complet(
        self,
        centre=(0.0, -0.0185, 0.0465),
        r_cyl=0.0215,
        longueur=0.0460,
        mat_corps="Corps",
        mat_detail="Detail",
        mat_douille="Laiton",
        mat_ogive="Detail",
        mat_lueur=None,
        style="fluted",
        segments_ext=24,
        y_tige_av=-0.125,
    ):
        """Construit un vrai barillet 6 coups percé + 6 cartouches séparées (Barillet_Cartouche_1..6) + Grue.
        style : 'fluted' | 'star' | 'hex' | 'arch' | 'stealth' | 'open_cells' | 'lantern' | 'porthole' | 'bolted' | 'orbital' | 'glacial'
        """
        cx, cy, cz = centre
        y0 = cy - longueur * 0.5
        y1 = cy + longueur * 0.5
        r_ch = 0.0135
        r_trou = 0.0044

        # 1) Corps du barillet avec 6 vrais logements / côtes selon le style
        def _barillet_corps(bm):
            if style == "hex":
                # Barillet hexagonal massif facetté avec 6 chanfreins d'arête
                bm_cyl(bm, r_cyl * 1.04, y0, y1, (cx, cz), seg=6, axe="Y", rot=math.radians(30))
                bm_cyl(bm, r_cyl * 0.94, y0 - 0.0012, y0, (cx, cz), seg=12, axe="Y")
                bm_cyl(bm, r_cyl * 0.94, y1, y1 + 0.0010, (cx, cz), seg=12, axe="Y")
            elif style == "open_cells":
                # Tambour ouvert (Plasma) : flasques avant/arrière + moyeu central + 6 piliers fins entre chambres
                bm_cyl(bm, r_cyl * 0.96, y0, y0 + 0.0065, (cx, cz), seg=18, axe="Y")
                bm_cyl(bm, r_cyl * 0.96, y1 - 0.0065, y1, (cx, cz), seg=18, axe="Y")
                bm_cyl(bm, 0.0072, y0, y1, (cx, cz), seg=12, axe="Y")
                for k in range(6):
                    ang = math.radians(90.0 - 60.0 * k + 30.0)
                    px = cx + (r_cyl - 0.0022) * math.cos(ang)
                    pz = cz + (r_cyl - 0.0022) * math.sin(ang)
                    M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
                    bm_boite(bm, (-0.0018, -longueur * 0.44, -0.0022), (0.0018, longueur * 0.44, 0.0022), xform=M)
            elif style == "star":
                # Barillet astrolabe squeletté (Astral) : 2 bagues gravées + 6 ponts en croix entre chambres
                bm_cyl(bm, r_cyl * 0.98, y0, y0 + 0.0070, (cx, cz), seg=24, axe="Y")
                bm_cyl(bm, r_cyl * 0.98, y1 - 0.0070, y1, (cx, cz), seg=24, axe="Y")
                bm_cyl(bm, r_cyl * 0.78, y0 + 0.006, y1 - 0.006, (cx, cz), seg=18, axe="Y")
                for k in range(6):
                    ang = math.radians(90.0 - 60.0 * k + 30.0)
                    px = cx + (r_cyl - 0.0016) * math.cos(ang)
                    pz = cz + (r_cyl - 0.0016) * math.sin(ang)
                    M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
                    bm_boite(bm, (-0.0022, -longueur * 0.40, -0.0015), (0.0022, longueur * 0.40, 0.0015), xform=M)
            elif style == "glacial":
                # Barillet 12 facettes cristallines + 6 crêtes de glace anguleuses
                bm_cyl(bm, r_cyl * 0.95, y0, y1, (cx, cz), seg=12, axe="Y", rot=math.radians(15))
                for k in range(6):
                    ang = math.radians(90.0 - 60.0 * k + 30.0)
                    px = cx + (r_cyl * 0.98) * math.cos(ang)
                    pz = cz + (r_cyl * 0.98) * math.sin(ang)
                    M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
                    bm_boite(bm, (-0.0020, -longueur * 0.36, -0.0016), (0.0026, longueur * 0.36, 0.0016), xform=M)
            elif style == "bolted":
                # Tambour industriel lourd (Titan) avec 6 bossages carrés + gorge avant/arrière
                bm_cyl(bm, r_cyl * 1.03, y0 + 0.002, y1 - 0.002, (cx, cz), seg=18, axe="Y")
                bm_cyl(bm, r_cyl * 0.94, y0, y0 + 0.003, (cx, cz), seg=18, axe="Y")
                bm_cyl(bm, r_cyl * 0.94, y1 - 0.003, y1, (cx, cz), seg=18, axe="Y")
                for k in range(6):
                    ang = math.radians(90.0 - 60.0 * k)
                    px = cx + (r_cyl * 1.01) * math.cos(ang)
                    pz = cz + (r_cyl * 1.01) * math.sin(ang)
                    M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
                    bm_boite(bm, (-0.0024, -longueur * 0.30, -0.0032), (0.0024, longueur * 0.30, 0.0032), xform=M)
            elif style == "stealth":
                # Barillet furtif lisse à double pan biseauté
                bm_cyl(bm, r_cyl * 0.97, y0 + 0.004, y1 - 0.004, (cx, cz), seg=24, axe="Y")
                bm_cyl(bm, r_cyl * 0.97, y0 + 0.004, y0, (cx, cz), seg=24, axe="Y", r2=r_cyl * 0.88)
                bm_cyl(bm, r_cyl * 0.97, y1 - 0.004, y1, (cx, cz), seg=24, axe="Y", r2=r_cyl * 0.88)
            else:
                # Barillet sculpté cannelé / arches / lanterne / hublots / orbital
                bm_cyl(bm, r_cyl, y0 + 0.0025, y1 - 0.0025, (cx, cz), seg=segments_ext, axe="Y")
                bm_cyl(bm, r_cyl, y0 + 0.0025, y0, (cx, cz), seg=segments_ext, axe="Y", r2=r_cyl * 0.92)
                bm_cyl(bm, r_cyl, y1 - 0.0025, y1, (cx, cz), seg=segments_ext, axe="Y", r2=r_cyl * 0.92)
                # 6 côtes / nervures en relief entre les chambres
                for k in range(6):
                    ang = math.radians(90.0 - 60.0 * k + 30.0)
                    px = cx + (r_cyl * 0.96) * math.cos(ang)
                    pz = cz + (r_cyl * 0.96) * math.sin(ang)
                    M = Matrix.Translation((px, cy, pz)) @ Matrix.Rotation(-ang, 4, "Y")
                    bm_boite(bm, (-0.0018, -longueur * 0.35, -0.0018), (0.0020, longueur * 0.35, 0.0018), xform=M)

        self.ajouter_partie("Barillet", "Barillet_Corps", _barillet_corps, mat_corps, bevel=0.0005, bevel_seg=1)

        # 2) Bagues / garnitures / tige d'éjection coaxiale + étoile
        def _barillet_meca(bm):
            # Bagues avant/arrière + tige d'éjection coaxiale + étoile arrière
            bm_anneau(bm, (cx, y0 + 0.0020, cz), r_cyl * 1.01, r_cyl * 0.82, 0.0032, axe="Y", seg=18)
            bm_anneau(bm, (cx, y1 - 0.0020, cz), r_cyl * 1.01, r_cyl * 0.82, 0.0032, axe="Y", seg=18)
            bm_cyl(bm, 0.0030, y_tige_av, y1 + 0.0025, (cx, cz), seg=10, axe="Y")
            bm_cyl(bm, 0.0045, y_tige_av - 0.005, y_tige_av + 0.002, (cx, cz), seg=10, axe="Y")
            # Étoile d'éjection arrière (6 bras)
            bm_cyl(bm, 0.0075, y1, y1 + 0.0022, (cx, cz), seg=12, axe="Y")
            # 6 collerettes de chambres à l'avant & à l'arrière (lisibilité en jeu)
            for k in range(6):
                ang = math.radians(90.0 - 60.0 * k)
                px = cx + r_ch * math.cos(ang)
                pz = cz + r_ch * math.sin(ang)
                bm_anneau(bm, (px, y0 + 0.0008, pz), r_trou + 0.0012, r_trou - 0.0002, 0.0016, axe="Y", seg=10)
                if style == "porthole":
                    # Petits hublots cerclés sur le flanc du barillet
                    hx = cx + (r_cyl + 0.0005) * math.cos(ang)
                    hz = cz + (r_cyl + 0.0005) * math.sin(ang)
                    M = Matrix.Translation((hx, cy, hz)) @ Matrix.Rotation(-ang, 4, "Y")
                    bm_boite(bm, (-0.0010, -0.0045, -0.0045), (0.0012, 0.0045, 0.0045), xform=M)
                elif style == "bolted":
                    hx = cx + (r_cyl + 0.0012) * math.cos(ang)
                    hz = cz + (r_cyl + 0.0012) * math.sin(ang)
                    M = Matrix.Translation((hx, cy, hz)) @ Matrix.Rotation(-ang, 4, "Y")
                    bm_boite(bm, (-0.0012, -0.0032, -0.0032), (0.0012, 0.0032, 0.0032), xform=M)

        self.ajouter_partie("Barillet", "Barillet_Meca", _barillet_meca, mat_detail, bevel=0.0003, bevel_seg=1)

        # 3) Optionnel : fins inserts lumineux sur le barillet (Barillet_Lueur)
        if mat_lueur:
            def _barillet_lueur(bm):
                for k in range(6):
                    ang = math.radians(90.0 - 60.0 * k)
                    if style == "open_cells":
                        px = cx + r_ch * math.cos(ang)
                        pz = cz + r_ch * math.sin(ang)
                        bm_cyl(bm, 0.0040, y0 + 0.008, y1 - 0.008, (px, pz), seg=8, axe="Y")
                    elif style == "porthole":
                        hx = cx + (r_cyl + 0.0010) * math.cos(ang)
                        hz = cz + (r_cyl + 0.0010) * math.sin(ang)
                        M = Matrix.Translation((hx, cy, hz)) @ Matrix.Rotation(-ang, 4, "Y")
                        bm_boite(bm, (-0.0006, -0.0024, -0.0024), (0.0008, 0.0024, 0.0024), xform=M)
                    else:
                        hx = cx + (r_cyl * 0.99) * math.cos(ang)
                        hz = cz + (r_cyl * 0.99) * math.sin(ang)
                        M = Matrix.Translation((hx, cy, hz)) @ Matrix.Rotation(-ang, 4, "Y")
                        bm_boite(bm, (-0.0008, -longueur * 0.24, -0.0010), (0.0010, longueur * 0.24, 0.0010), xform=M)

            self.ajouter_partie("Barillet_Lueur", "Barillet_Lueur", _barillet_lueur, mat_lueur, bevel=0.0, lisse=False)

        # 4) 6 Cartouches individuelles Barillet_Cartouche_1..6 (exactement aux angles 90° - 60°*k !)
        for k in range(6):
            ang = math.radians(90.0 - 60.0 * k)
            px = cx + r_ch * math.cos(ang)
            pz = cz + r_ch * math.sin(ang)
            nom_c = f"Barillet_Cartouche_{k + 1}"

            def _douille(bm, px=px, pz=pz):
                # Culot + gorge + corps de douille laiton
                bm_cyl(bm, 0.0047, y1 - 0.0010, y1 + 0.0016, (px, pz), seg=10, axe="Y")
                bm_cyl(bm, 0.0040, y0 + 0.0090, y1 - 0.0008, (px, pz), seg=10, axe="Y")

            def _ogive(bm, px=px, pz=pz):
                # Pointe de balle visible à l'avant de la chambre
                bm_cyl(bm, 0.0038, y0 + 0.0022, y0 + 0.0092, (px, pz), seg=10, axe="Y", r2=0.0014)

            self.ajouter_partie(nom_c, f"Douille_{k + 1}", _douille, mat_douille, bevel=0.0, lisse=True)
            self.ajouter_partie(nom_c, f"Ogive_{k + 1}", _ogive, mat_ogive, bevel=0.0, lisse=True)

        # 5) Grue (bras articulé qui bascule avec le barillet autour d'AxeGrue)
        def _grue(bm):
            gx, gz = REF["AxeGrue"].x, REF["AxeGrue"].z
            bm_cyl(bm, 0.0042, y0 - 0.0110, y0 + 0.0015, (gx, gz), seg=10, axe="Y")
            bm_tube_courbe(bm, [(gx, y0 - 0.0045, gz), (cx, y0 - 0.0045, cz)], 0.0040, seg=8)
            bm_cyl(bm, 0.0056, y0 - 0.0085, y0 + 0.0010, (cx, cz), seg=10, axe="Y")

        self.ajouter_partie("Grue", "Grue_Bras", _grue, mat_detail, bevel=0.0004, bevel_seg=1)

    # -------------------------------------------------------------- FINALISATION, UV, BAKE, RENDUS, EXPORT
    def pieces_pbr(self):
        return [
            o for nom, o in self.objs.items()
            if o.type == "MESH" and not nom.startswith("Marqueur")
            and not nom.endswith("_Lueur") and not nom.endswith("_Vitre")
        ]

    def verifier(self):
        err = []
        pieces = {n: o for n, o in self.objs.items() if o.type == "MESH" and not n.startswith("Marqueur")}
        for oblig in ("Corps_Carcasse", "Corps_Canon", "Corps_Crosse", "Barillet", "Grue", "Chien", "Detente"):
            if oblig not in pieces:
                err.append("pièce obligatoire absente : " + oblig)
        for k in range(1, 7):
            if f"Barillet_Cartouche_{k}" not in pieces:
                err.append(f"cartouche absente : Barillet_Cartouche_{k}")
        for nom, o in pieces.items():
            for mot in INTERDITS:
                if mot in nom:
                    err.append(f"sous-chaîne interdite '{mot}' dans {nom}")
            if "Chien" in nom and not nom.startswith("Chien"):
                err.append(f"'Chien' mal placé dans {nom}")
            if any(abs(s - 1.0) > 1e-4 for s in o.scale) or any(abs(r) > 1e-4 for r in o.rotation_euler) or o.location.length > 1e-4:
                err.append(f"transform non appliquée sur {nom}")
            if not o.data.materials or any(sl.material is None for sl in o.material_slots):
                err.append(f"matériau manquant sur {nom}")
        for nom, ref in REF.items():
            o = self.objs.get("Marqueur_" + nom)
            if not o:
                err.append("repère absent : Marqueur_" + nom)
                continue
            if nom in TOL:
                p = obj_pos_monde(o)
                for i, ax in enumerate("XYZ"):
                    if abs(p[i] - ref[i]) > TOL[nom][i] + 1e-6:
                        err.append(f"Marqueur_{nom}.{ax}={p[i]:.4f} hors tolérance {ref[i]:.4f}±{TOL[nom][i]:.4f}")
        tot = 0
        par_piece = {}
        for nom, o in pieces.items():
            nt = compter_tris(o)
            par_piece[nom] = nt
            tot += nt
            if nt > MAX_PAR_PIECE:
                err.append(f"{nom}: {nt} tris > {MAX_PAR_PIECE}")
        if not (BUDGET[0] <= tot <= BUDGET[1]):
            err.append(f"TOTAL tris={tot} hors budget {BUDGET[0]}-{BUDGET[1]}")
        print(f"[{self.id}] VERIF : {len(err)} erreur(s), {tot} tris ({len(pieces)} pièces)")
        for e in err:
            print("  ERREUR:", e)
        with open(os.path.join(self.dossier, "triangles.txt"), "w", encoding="utf-8") as f:
            for nom, nt in sorted(par_piece.items(), key=lambda kv: -kv[1]):
                f.write(f"{nom:28s} {nt:6d}\n")
            f.write(f"{'TOTAL':28s} {tot:6d}  (budget {BUDGET[0]}-{BUDGET[1]})\n")
            f.write(f"ERREURS: {len(err)}\n")
            for e in err:
                f.write(f"  - {e}\n")
        return err

    def uv_atlas(self, angle=52.0, marge=0.006):
        tex = self.pieces_pbr()
        vl = bpy.context.view_layer
        vl.update()
        for o in vl.objects:
            if o is not None:
                o.select_set(False)
        for o in tex:
            o.select_set(True)
        vl.objects.active = tex[0]
        with bpy.context.temp_override(active_object=tex[0], object=tex[0], selected_objects=tex, selected_editable_objects=tex):
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.smart_project(
                angle_limit=math.radians(angle), island_margin=0.004,
                area_weight=0.0, correct_aspect=True, scale_to_bounds=False
            )
            try:
                bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, margin=marge)
            except TypeError:
                bpy.ops.uv.pack_islands(rotate=True, margin=marge)
            bpy.ops.object.mode_set(mode="OBJECT")

    @staticmethod
    def _dilater_image(img, passes=6):
        """Dilatation numpy propre sur fond alpha=0 : zéro bavure entre îlots, zéro couture noire !"""
        w, h = img.size[0], img.size[1]
        arr = np.array(img.pixels[:], dtype=np.float32).reshape((h, w, 4))
        rgb = arr[:, :, :3].copy()
        mask = arr[:, :, 3] > 0.5
        for _ in range(passes):
            vide = ~mask
            if not np.any(vide):
                break
            acc = np.zeros_like(rgb)
            cnt = np.zeros((h, w), dtype=np.float32)
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
                shifted_m = np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
                if dy == 1:
                    shifted_m[0, :] = False
                elif dy == -1:
                    shifted_m[-1, :] = False
                if dx == 1:
                    shifted_m[:, 0] = False
                elif dx == -1:
                    shifted_m[:, -1] = False
                shifted_c = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1)
                p = 1.0 if (dx == 0 or dy == 0) else 0.7
                acc += shifted_c * (shifted_m[:, :, None] * p)
                cnt += shifted_m * p
            remplir = vide & (cnt > 0)
            if not np.any(remplir):
                break
            rgb[remplir] = acc[remplir] / cnt[remplir, None]
            mask[remplir] = True
        arr[:, :, :3] = rgb
        arr[:, :, 3] = 1.0
        img.pixels.foreach_set(arr.ravel())

    def cuire_atlas(self, res=1024):
        """Cuit Couleur / Metal / Rugosite / Normale en 1024x1024 avec marge 0 + dilatation propre."""
        backend = activer_cycles(8)
        print(f"[{self.id}] Bake PBR {res}px sur {backend}...")
        atlas = self.pieces_pbr()
        mats = []
        for o in atlas:
            for sl in o.material_slots:
                if sl.material and sl.material not in mats:
                    mats.append(sl.material)

        def _nouv_img(nom, nc):
            im = bpy.data.images.get(nom)
            if im:
                bpy.data.images.remove(im)
            im = bpy.data.images.new(nom, res, res, alpha=True, float_buffer=False)
            im.colorspace_settings.name = "Non-Color" if nc else "sRGB"
            # Fond transparent pour la dilatation sans bavure
            im.pixels.foreach_set(np.zeros(res * res * 4, dtype=np.float32))
            return im

        def _cuire_canal(typ, img, canal):
            sauv = []
            for m in mats:
                n, l = m.node_tree.nodes, m.node_tree.links
                t = n.get("EV2_Bake") or n.new("ShaderNodeTexImage")
                t.name = "EV2_Bake"
                t.image = img
                n.active = t
                if canal:
                    b = bsdf_de(m)
                    out = next(x for x in n if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
                    lien_av = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].is_linked else None
                    em = n.new("ShaderNodeEmission")
                    src = b.inputs[canal]
                    if src.is_linked:
                        l.new(src.links[0].from_socket, em.inputs["Color"])
                    else:
                        v = src.default_value
                        em.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1.0)
                    l.new(em.outputs[0], out.inputs["Surface"])
                    sauv.append((m, lien_av, out, em))
            bpy.ops.object.select_all(action="DESELECT")
            for o in atlas:
                o.select_set(True)
            bpy.context.view_layer.objects.active = atlas[0]
            kw = dict(type=typ, margin=0, use_clear=True)
            if typ == "NORMAL":
                kw.update(normal_space="TANGENT")
            bpy.ops.object.bake(**kw)
            for m, lien_av, out, em in sauv:
                if lien_av is not None:
                    m.node_tree.links.new(lien_av, out.inputs["Surface"])
                m.node_tree.nodes.remove(em)

        cartes = [
            ("Couleur", "Base Color", False, "EMIT"),
            ("Metal", "Metallic", True, "EMIT"),
            ("Rugosite", "Roughness", True, "EMIT"),
            ("Normale", None, True, "NORMAL"),
        ]
        fichiers = {}
        for nom, canal, nc, typ in cartes:
            t0 = time.time()
            img = _nouv_img(f"{self.id}_{nom}", nc)
            _cuire_canal(typ, img, canal)
            self._dilater_image(img, passes=8)
            f = os.path.join(self.dossier, f"{self.id}_{nom}.png")
            img.filepath_raw = f
            img.file_format = "PNG"
            img.save()
            fichiers[nom] = f
            print(f"  bake {nom:10s} {time.time() - t0:.1f}s -> {f}")
        for m in mats:
            x = m.node_tree.nodes.get("EV2_Bake")
            if x:
                m.node_tree.nodes.remove(x)
        return fichiers

    def appliquer_cuit(self):
        """Remplace les matériaux PBR par l'atlas cuit pour visualiser exactement le rendu Roblox."""
        m, n, l, b = nouveau_mat(f"EV2_Cuit_{self.id}")

        def _tex(suf, nc, y):
            f = os.path.join(self.dossier, f"{self.id}_{suf}.png")
            if not os.path.exists(f):
                return None
            t = n.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(f, check_existing=True)
            t.image.colorspace_settings.name = "Non-Color" if nc else "sRGB"
            t.location = (-500, y)
            return t

        c = _tex("Couleur", False, 300)
        if c:
            l.new(c.outputs[0], b.inputs["Base Color"])
        mt = _tex("Metal", True, 0)
        if mt:
            l.new(mt.outputs[0], b.inputs["Metallic"])
        rg = _tex("Rugosite", True, -300)
        if rg:
            l.new(rg.outputs[0], b.inputs["Roughness"])
        nm = _tex("Normale", True, -600)
        if nm:
            nn = n.new("ShaderNodeNormalMap")
            nn.location = (-200, -600)
            l.new(nm.outputs[0], nn.inputs["Color"])
            l.new(nn.outputs[0], b.inputs["Normal"])

        for o in self.pieces_pbr():
            o.data.materials.clear()
            o.data.materials.append(m)

    def _poser_chien(self, angle=0.42):
        chiens = [o for nom, o in self.objs.items() if nom.startswith("Chien") and o.type == "MESH"]
        sauv = {o.name: o.matrix_world.copy() for o in chiens}
        if chiens and "Marqueur_AxeChien" in self.objs:
            a = obj_pos_monde(self.objs["Marqueur_AxeChien"])
            M = Matrix.Translation(a) @ Matrix.Rotation(-angle, 4, "X") @ Matrix.Translation(-a)
            for o in chiens:
                o.matrix_world = M @ o.matrix_world

        def _remettre():
            for o in chiens:
                o.matrix_world = sauv[o.name]
        return _remettre

    def rendre_qa(self, echantillons_studio=48, echantillons_jeu=32):
        """Rend vitrine_hero, vitrine_profil, vue_jeu (FPS) et vue_ads dans <dossier>/rendus/."""
        rd = os.path.join(self.dossier, "rendus")
        os.makedirs(rd, exist_ok=True)
        remettre = self._poser_chien(0.42)
        try:
            # 1) Vitrine studio (hero 3/4 + profil)
            if os.path.exists(STUDIO):
                G = {"__name__": "studio"}
                exec(compile(open(STUDIO, encoding="utf-8").read(), STUDIO, "exec"), G)
                cibles = [o.name for n, o in self.objs.items() if o.type == "MESH" and not n.startswith("Marqueur")]
                G["studio"](cibles=cibles, ambiance="studio")
                G["rendre"](rd, plans=["hero", "profil"], echantillons=echantillons_studio,
                            prefixe="vitrine", resolution=(1280, 720))
                G["demonter"]()

            # 2) Caméras exactes du jeu (hanche FPS + ADS)
            self._rendre_vue_jeu(os.path.join(rd, "vue_jeu.png"), mode="hanche", echantillons=echantillons_jeu)
            self._rendre_vue_jeu(os.path.join(rd, "vue_ads.png"), mode="ads", echantillons=echantillons_jeu)
        finally:
            remettre()

    def _rendre_vue_jeu(self, fichier, mode="hanche", echantillons=32):
        s = self.scene
        activer_cycles(echantillons)
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, 100
        s.view_settings.view_transform = "Standard"
        prise = obj_pos_monde(self.objs["Marqueur_Prise"])
        bout = obj_pos_monde(self.objs["Marqueur_Bout"])
        haut = (obj_pos_monde(self.objs["Marqueur_Haut"]) - prise).normalized()
        av = bout - prise
        av = av - haut * av.dot(haut)
        k = 2.3 / av.length
        lv = (obj_pos_monde(self.objs["Marqueur_Visee"]) - prise).dot(haut) * k

        def _ang(rx, ry, rz):
            return Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rz, 4, "Z")

        if mode == "ads":
            hanche = Matrix.Translation((0.0, -lv, -2.7))
        else:
            hanche = Matrix.Translation((1.05, -1.25, -2.6)) @ _ang(0.12, 0.24, 0.16)
        rbx_vers_bl = Matrix((
            (-1.0 / k, 0.0, 0.0, prise.x),
            (0.0, 0.0, 1.0 / k, prise.y),
            (0.0, 1.0 / k, 0.0, prise.z),
            (0.0, 0.0, 0.0, 1.0),
        ))

        temp = []
        w = bpy.data.worlds.new("EV2_Monde_Jeu")
        w.use_nodes = True
        bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
        bg.inputs[0].default_value = (0.42, 0.55, 0.78, 1.0)
        bg.inputs[1].default_value = 0.95
        anc_w = s.world
        s.world = w

        sd = bpy.data.lights.new("EV2_Soleil", "SUN")
        sd.energy = 3.2
        so = bpy.data.objects.new("EV2_Soleil", sd)
        self.coll.objects.link(so)
        so.rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
        temp.append(so)

        # Bras du jeu
        if os.path.exists(BRAS_FBX):
            avant = set(bpy.data.objects)
            bpy.ops.import_scene.fbx(filepath=BRAS_FBX)
            nouv = [o for o in bpy.data.objects if o not in avant]
            for o in nouv:
                for c in list(o.users_collection):
                    c.objects.unlink(o)
                self.coll.objects.link(o)
            temp += nouv
            mm = {base_nom(o.name): o for o in nouv}
            peau = mm.get("Peau_Bras")
            if peau and "Marqueur_Main" in mm and "Marqueur_Coude" in mm:
                p_main = mm["Marqueur_Main"].matrix_world.translation.copy()
                p_coude = mm["Marqueur_Coude"].matrix_world.translation.copy()
                hm = next((o for b, o in mm.items() if b.startswith("Marqueur_Haut")), None)
                p_haut = hm.matrix_world.translation.copy() if hm else p_main + Vector((0, 0, 1))
                z = (p_coude - p_main).normalized()
                y = p_haut - p_main
                y = (y - z * y.dot(z)).normalized()
                x = y.cross(z).normalized()
                rep = Matrix(((x.x, y.x, z.x, p_main.x), (x.y, y.y, z.y, p_main.y), (x.z, y.z, z.z, p_main.z), (0, 0, 0, 1)))
                ech = 4.8 / max(0.01, (p_coude - p_main).length)
                peau.data.transform(rep.inverted() @ peau.matrix_world)
                peau.matrix_world = Matrix.Identity(4)
                peau.data.transform(Matrix.Diagonal((ech * 0.6, ech * 0.6, ech, 1.0)))
                peau.data.materials.clear()
                m_p, _, _, b_p = nouveau_mat("EV2_Peau")
                b_p.inputs["Base Color"].default_value = srgb((186, 132, 96))
                b_p.inputs["Roughness"].default_value = 0.8
                peau.data.materials.append(m_p)

                def _reg(p, c, up=Vector((0, 1, 0))):
                    lk = (c - p).normalized()
                    dr = lk.cross(up).normalized()
                    u = dr.cross(lk)
                    return Matrix(((dr.x, u.x, -lk.x, p.x), (dr.y, u.y, -lk.y, p.y), (dr.z, u.z, -lk.z, p.z), (0, 0, 0, 1)))

                h0 = Matrix.Translation((1.05, -1.25, -2.6)) @ _ang(0.12, 0.24, 0.16)
                grip = h0 @ Vector((0.0, -0.12, 0.14))
                coude = Vector((0.9, -1.05, 1.5)).normalized()
                peau.matrix_world = rbx_vers_bl @ (h0.inverted() @ _reg(grip, grip - coude))
                for o in nouv:
                    if o is not peau:
                        o.hide_render = True

        cam_raw = rbx_vers_bl @ hanche.inverted()
        loc, rot, _ = cam_raw.decompose()
        cd = bpy.data.cameras.new("EV2_Cam")
        cd.sensor_fit = "VERTICAL"
        cd.angle_y = math.radians(80.0)
        cd.clip_start = 0.001
        co = bpy.data.objects.new("EV2_Cam", cd)
        self.coll.objects.link(co)
        co.matrix_world = Matrix.Translation(loc) @ rot.to_matrix().to_4x4()
        temp.append(co)

        anc_cam = s.camera
        s.camera = co
        s.render.filepath = fichier
        bpy.ops.render.render(write_still=True)
        s.camera = anc_cam
        s.world = anc_w
        for o in temp:
            bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.worlds.remove(w)

    def exporter_fbx(self):
        fichier = os.path.join(self.dossier, f"Sheriff_{self.id}.fbx")
        vl = bpy.context.view_layer
        vl.update()
        for o in vl.objects:
            if o is not None:
                o.select_set(False)
        liste = [o for o in self.objs.values() if o.type == "MESH"]
        for o in liste:
            if EN_DIRECT:
                o.hide_set(False)
            o.select_set(True)
        vl.objects.active = liste[0]
        bpy.ops.export_scene.fbx(
            filepath=fichier, use_selection=True, object_types={"MESH"},
            use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=True,
            apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
            axis_forward="-Z", axis_up="Y", path_mode="STRIP"
        )
        print(f"[{self.id}] EXPORT FBX -> {fichier} ({os.path.getsize(fichier)} octets, {len(liste)} objets)")
        for nom, o in self.objs.items():
            if nom.startswith("Marqueur") and EN_DIRECT:
                o.hide_set(True)
        return fichier

    def ecrire_fiche(self, corps, mat_corps, crosse, mat_crosse, detail, accent, lueur_rgb=None, vitre_rgb=None, extra=None):
        data = {
            "id": self.id,
            "nom": self.id,
            "prix": 3000,
            "niveau": 1,
            "famille": self.id,
            "profil": "Epic",
            "finisher": "Epic_" + self.id,
            "couteauBase": True,
            "modele": "SheriffMesh_" + self.id,
            "corps": list(corps),
            "matCorps": mat_corps,
            "crosse": list(crosse),
            "matCrosse": mat_crosse,
            "detail": list(detail),
            "accent": list(accent),
            "lueur": list(lueur_rgb or accent),
            "vitre": list(vitre_rgb) if vitre_rgb else None,
            "textures": {
                "couleur": f"{self.id}_Couleur.png",
                "metal": f"{self.id}_Metal.png",
                "rugosite": f"{self.id}_Rugosite.png",
                "normale": f"{self.id}_Normale.png",
            },
        }
        if extra:
            data.update(extra)
        with open(os.path.join(self.dossier, "fiche.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return data

    def executer_pipeline(self, fiche_kwargs, res_bake=1024):
        """Finit, vérifie, UV, bake, applique, rend QA, exporte FBX et écrit fiche.json.
        Variable d'environnement EV2_MODE :
          - 'geo'  : géométrie + vérification + fiche.json seulement (rapide, CPU pur)
          - 'full' : complet (UV, bake PBR 1024, rendus QA, export FBX) [défaut]
        """
        mode = os.environ.get("EV2_MODE", "full").lower()
        self.joindre_groupes()
        err = self.verifier()
        if err:
            raise RuntimeError(f"[{self.id}] Contrat non respecté ({len(err)} erreurs): " + "; ".join(err))
        self.ecrire_fiche(**fiche_kwargs)
        if not EN_DIRECT and mode != "geo":
            self.uv_atlas()
            self.cuire_atlas(res=res_bake)
            self.appliquer_cuit()
            self.rendre_qa()
            self.exporter_fbx()
        return self.objs
