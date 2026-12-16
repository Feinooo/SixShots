"""
SIX SHOTS — Sheriff ÉPIQUE « Sovereign » (2026-12-14).
Contrat : docs/skins_basiques/CONTRAT_MODELE.md (axes, repères, noms, proportions, budget).

Direction artistique (catégorie ÉPIQUE — au-dessus de Tactical VERY RARE, sous Gaia LEGENDARY) :
  - Silhouette sculptée haute précision : manchon de canon à quille avant plongeante + frein de bouche couronné
    en or impérial + 3 évents compensateurs supérieurs fraisées + rainures latérales lumineuses améthyste.
  - Carcasse royale à étages biseautés en acier indigo-nuit satiné, filets et collier de culasse en or impérial
    brossé, pontet anguleux à éperon avant, hausse de combat ailée (points améthyste) et guidon fibre optique.
  - Barillet lourd à 6 cannelures anguleuses bordées d'or avec 6 barres lumineuses améthyste (« Barillet_Lueur »)
    qui indexent de 60° à chaque tir et basculent avec la grue, + 6 cartouches entières séparées.
  - Chien compétition ajouré en losange et détente match courbée en or impérial brossé.
  - Crosse ergonomique à dos/devant en or brossé, plaquettes prune-indigo à quadrillage losange 3D, écusson
    losange doré et pommeau octogonal serti d'une gemme améthyste lumineuse.

Lancer :
  - En direct (Blender du user via MCP) : construit l'aperçu dans « Skin_Sovereign » (rien d'autre touché).
  - Headless :
      "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P build_sovereign.py
    -> UV + bake 1024 + rendus (vue_jeu, vue_ads, vue_jeu_sombre, meca_*, vitrine_*) + FBX + fiche.json + triangles.txt
"""
import os
import json
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

P = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)

ID = "Sovereign"
D = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\Sovereign"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("SOV_ETAPES", "tout")


def etape(nom):
    return ETAPES == "tout" or nom in ETAPES.split(",")


COLL = B["preparer"](ID)
SCENE = B["SCENE"]
VL = SCENE.view_layers[0]
srgb = B["srgb"]


# =================================================================== COTES (mètres) — repères du contrat
ZB = 0.060                      # axe du canon (aligné sur chambre du haut)
ZC = 0.0465                     # axe du barillet
YC = -0.0185
R_CYL = 0.0215                  # rayon du barillet (Ø 43 mm)
R_FL = 0.0176                   # fond des cannelures anguleuses
CY0, CY1 = -0.0420, 0.0050      # avant / arrière du barillet (47 mm)
OFF_CH = 0.0135                 # cercle des chambres
R_CH = 0.0047                   # rayon des chambres
Y_BOUCHE = -0.2350

TOP = 0.0846                    # dessus du pont de carcasse
STRAP = 0.0695                  # dessous du pont (haut de la fenêtre)
FEN_BAS = 0.0235                # bas de la fenêtre du barillet
DEMI = 0.0132                   # demi-largeur carcasse (barillet déborde de 8,3 mm de chaque côté)
CHANF = 0.0034                  # chanfrein royal à 45° sur le haut de la carcasse

ZM_BAS = 0.0512                 # bas du manchon au-dessus de la tige d'éjection (dégagement 100 % libre à 80°)
ZM_HAUT = 0.0786                # haut du manchon principal
DEMI_M = 0.0088                 # demi-largeur du manchon
CT_M = 0.0030                   # pan coupé supérieur du manchon

PRISE = Vector((0.0, 0.028, -0.014))
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DET = Vector((0.0, -0.0075, 0.0155))
AXE_GRUE = Vector((0.0095, -0.0475, 0.0215))   # Centre + (0.0095, ., -0.0250) : dans tolérance contrat
AG = (AXE_GRUE.x, AXE_GRUE.z)
Y_GRUE0, Y_GRUE1 = -0.0535, -0.0430

VISEE_Z = 0.0942                # ligne de visée ADS
Y_VISEE = 0.0150                # face arrière de la hausse
Z_CRAN = 0.0924                 # fond du cran (1,8 mm sous VISEE_Z)
Z_GUIDON = 0.0949               # sommet du guidon (0,7 mm au-dessus)
Z_POINTS = 0.0936               # centre des points / fibre optique améthyste


# =================================================================== COULEURS (sRGB 0-255, calibrées Roblox)
# Métaux >= 85/255 et rugosité >= 0.32 pour éviter le noir pur ou le reflet ciel blanc dans Roblox.
INDIGO = (86, 98, 138)          # acier royal indigo-nuit satiné
INDIGO_CLAIR = (104, 118, 164)
INDIGO_ARETE = (158, 170, 214)
INDIGO_OMBRE = (54, 62, 92)

OR = (224, 178, 82)             # or impérial brossé
OR_CLAIR = (242, 202, 112)
OR_ARETE = (252, 232, 166)
OR_OMBRE = (138, 102, 44)

TITANE = (82, 86, 104)          # titane fumé (évents, fond de cannelures, gouttière)
TITANE_ARETE = (132, 138, 160)

PRUNE = (70, 40, 92)            # plaquettes de crosse prune-indigo profond (non métallique)
PRUNE_ARETE = (114, 76, 142)
PRUNE_OMBRE = (44, 24, 58)

LAITON = (214, 172, 86)
AMORCE = (188, 186, 182)
CUIVRE = (204, 124, 84)

AMETHYSTE = (168, 72, 255)      # lueur épique violet/améthyste saturée (Enum.Material.Neon dans Roblox)


# =================================================================== MATÉRIAUX (un Principled BSDF par matériau)
def _entree(links, sock, x):
    if isinstance(x, (int, float, tuple)):
        sock.default_value = x
    else:
        links.new(x, sock)


def op(n, l, operation, a, b=None, clamp=False):
    m = n.new("ShaderNodeMath")
    m.operation = operation
    m.use_clamp = clamp
    _entree(l, m.inputs[0], a)
    if b is not None:
        _entree(l, m.inputs[1], b)
    return m.outputs[0]


def plage(n, l, val, a0, a1, b0, b1):
    m = n.new("ShaderNodeMapRange")
    m.clamp = True
    m.inputs["From Min"].default_value = a0
    m.inputs["From Max"].default_value = a1
    m.inputs["To Min"].default_value = b0
    m.inputs["To Max"].default_value = b1
    l.new(val, m.inputs["Value"])
    return m.outputs["Result"]


def melange(n, l, fac, a, b, typ="RGBA", blend="MIX"):
    m = n.new("ShaderNodeMix")
    m.data_type = typ
    if typ == "RGBA":
        m.blend_type = blend
    t = "RGBA" if typ == "RGBA" else "VALUE"
    ia = next(s for s in m.inputs if s.name == "A" and s.type == t)
    ib = next(s for s in m.inputs if s.name == "B" and s.type == t)
    fs = next(s for s in m.inputs if s.name == "Factor" and s.type == "VALUE")
    _entree(l, fs, fac)
    _entree(l, ia, a)
    _entree(l, ib, b)
    return next(s for s in m.outputs if s.type == t)


def coords(n, l, scale=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0)):
    tc = n.new("ShaderNodeTexCoord")
    if scale == (1.0, 1.0, 1.0) and rot == (0.0, 0.0, 0.0):
        return tc.outputs["Object"]
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Rotation"].default_value = rot
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def bruit(n, l, vec, echelle, detail=4.0, rugo=0.55):
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = echelle
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Roughness"].default_value = rugo
    l.new(vec, nz.inputs["Vector"])
    return nz.outputs["Fac"]


def masque_aretes(n, l, rayon=0.0006, seuil=(0.985, 0.90)):
    bv = n.new("ShaderNodeBevel")
    bv.samples = 8
    bv.inputs["Radius"].default_value = rayon
    geo = n.new("ShaderNodeNewGeometry")
    dot = n.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    l.new(bv.outputs["Normal"], dot.inputs[0])
    l.new(geo.outputs["True Normal"], dot.inputs[1])
    return plage(n, l, dot.outputs["Value"], seuil[0], seuil[1], 0.0, 1.0)


def occlusion(n, l, distance=0.004, mini=0.55):
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.only_local = True
    ao.samples = 16
    ao.inputs["Distance"].default_value = distance
    return plage(n, l, ao.outputs["AO"], 0.0, 1.0, mini, 1.0)


def bosse(n, l, hauteur, force, distance):
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = force
    bp.inputs["Distance"].default_value = distance
    l.new(hauteur, bp.inputs["Height"])
    return bp.outputs["Normal"]


def lin(c):
    return tuple(srgb(c))


def mat_indigo():
    """Acier royal indigo-nuit satiné : brossage longitudinal + subtiles moirures forgées + arêtes claires."""
    m, n, l, b = B["nouveau_mat"]("SOV_Indigo")
    m.diffuse_color = lin(INDIGO)
    vb = coords(n, l, scale=(950.0, 14.0, 950.0))
    v = coords(n, l)
    brosse = bruit(n, l, vb, 1.3, 5.0, 0.58)
    forge = bruit(n, l, v, 58.0, 4.0, 0.62)
    ao = occlusion(n, l, 0.0045, 0.56)
    ar = op(n, l, "MULTIPLY", masque_aretes(n, l, 0.00065), 0.78, clamp=True)
    c = melange(n, l, plage(n, l, brosse, 0.30, 0.70, 0.0, 1.0), lin(INDIGO), lin(INDIGO_CLAIR))
    c = melange(n, l, plage(n, l, forge, 0.32, 0.68, 0.0, 0.38), c, lin(INDIGO_OMBRE))
    c = melange(n, l, 1.0, c, ao, blend="MULTIPLY")
    c = melange(n, l, ar, c, lin(INDIGO_ARETE))
    l.new(c, b.inputs["Base Color"])
    l.new(melange(n, l, ar, 0.74, 0.90, typ="FLOAT"), b.inputs["Metallic"])
    rug = plage(n, l, brosse, 0.28, 0.72, 0.35, 0.44)
    l.new(melange(n, l, ar, rug, 0.28, typ="FLOAT"), b.inputs["Roughness"])
    l.new(bosse(n, l, brosse, 0.045, 0.00010), b.inputs["Normal"])
    return m


def mat_or():
    """Or impérial brossé : champagne riche, micro-grain satiné, biseaux brillants, creux bronze chaud."""
    m, n, l, b = B["nouveau_mat"]("SOV_Or")
    m.diffuse_color = lin(OR)
    vb = coords(n, l, scale=(750.0, 22.0, 750.0))
    brosse = bruit(n, l, vb, 1.2, 4.0, 0.52)
    ao = occlusion(n, l, 0.0035, 0.55)
    ar = op(n, l, "MULTIPLY", masque_aretes(n, l, 0.00055), 0.80, clamp=True)
    c = melange(n, l, plage(n, l, brosse, 0.30, 0.70, 0.0, 1.0), lin(OR), lin(OR_CLAIR))
    c = melange(n, l, plage(n, l, ao, 0.55, 1.0, 0.65, 0.0), c, lin(OR_OMBRE))
    c = melange(n, l, ar, c, lin(OR_ARETE))
    l.new(c, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.94
    rug = plage(n, l, brosse, 0.30, 0.70, 0.32, 0.40)
    l.new(melange(n, l, ar, rug, 0.26, typ="FLOAT"), b.inputs["Roughness"])
    l.new(bosse(n, l, brosse, 0.035, 0.00008), b.inputs["Normal"])
    return m


def mat_titane():
    """Titane fumé sombre (évents compensateurs, fond de cannelures) : contraste net avec l'or et l'indigo."""
    m, n, l, b = B["nouveau_mat"]("SOV_Titane")
    m.diffuse_color = lin(TITANE)
    v = coords(n, l)
    nz = bruit(n, l, v, 520.0, 4.0)
    ao = occlusion(n, l, 0.003, 0.48)
    ar = op(n, l, "MULTIPLY", masque_aretes(n, l, 0.00045), 0.65, clamp=True)
    c = melange(n, l, 1.0, lin(TITANE), ao, blend="MULTIPLY")
    c = melange(n, l, ar, c, lin(TITANE_ARETE))
    l.new(c, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.66
    l.new(plage(n, l, nz, 0.30, 0.70, 0.44, 0.54), b.inputs["Roughness"])
    l.new(bosse(n, l, nz, 0.04, 0.00009), b.inputs["Normal"])
    return m


def mat_grip():
    """Plaquettes de crosse prune-indigo profond avec quadrillage losange 3D (ondes croisées à ±45°)."""
    m, n, l, b = B["nouveau_mat"]("SOV_Grip")
    m.diffuse_color = lin(PRUNE)
    v1 = coords(n, l, scale=(1.0, 1.0, 1.0), rot=(math.radians(38.0), 0.0, 0.0))
    v2 = coords(n, l, scale=(1.0, 1.0, 1.0), rot=(math.radians(-52.0), 0.0, 0.0))
    w1 = n.new("ShaderNodeTexWave")
    w1.wave_type = "BANDS"
    try:
        w1.bands_direction = "Y"
    except Exception:
        pass
    w1.wave_profile = "SAW"
    w1.inputs["Scale"].default_value = 185.0
    w1.inputs["Distortion"].default_value = 0.0
    l.new(v1, w1.inputs["Vector"])

    w2 = n.new("ShaderNodeTexWave")
    w2.wave_type = "BANDS"
    try:
        w2.bands_direction = "Y"
    except Exception:
        pass
    w2.wave_profile = "SAW"
    w2.inputs["Scale"].default_value = 185.0
    w2.inputs["Distortion"].default_value = 0.0
    l.new(v2, w2.inputs["Vector"])

    # pyramides losanges nettes : min(|2*w1-1|, |2*w2-1|)
    p1 = op(n, l, "PINGPONG", w1.outputs["Fac"], 0.5)
    p2 = op(n, l, "PINGPONG", w2.outputs["Fac"], 0.5)
    diam = op(n, l, "MINIMUM", p1, p2)
    h = plage(n, l, diam, 0.0, 0.5, 0.0, 1.0)

    v = coords(n, l)
    grain = bruit(n, l, v, 900.0, 3.0)
    ao = occlusion(n, l, 0.004, 0.58)
    ar = op(n, l, "MULTIPLY", masque_aretes(n, l, 0.0008), 0.72, clamp=True)
    c = melange(n, l, h, lin(PRUNE_OMBRE), lin(PRUNE))
    c = melange(n, l, 1.0, c, ao, blend="MULTIPLY")
    c = melange(n, l, ar, c, lin(PRUNE_ARETE))
    l.new(c, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    rug = melange(n, l, h, 0.74, 0.58, typ="FLOAT")
    rug = melange(n, l, plage(n, l, grain, 0.3, 0.7, 0.0, 0.25), rug, 0.68, typ="FLOAT")
    l.new(rug, b.inputs["Roughness"])
    l.new(bosse(n, l, h, 0.38, 0.00040), b.inputs["Normal"])
    return m


def mat_metal_simple(nom, couleur, rug):
    m, n, l, b = B["nouveau_mat"](nom)
    m.diffuse_color = lin(couleur)
    v = coords(n, l)
    ao = occlusion(n, l, 0.002, 0.68)
    l.new(melange(n, l, 1.0, lin(couleur), ao, blend="MULTIPLY"), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    l.new(plage(n, l, bruit(n, l, v, 650.0, 3.0), 0.3, 0.7, rug - 0.03, rug + 0.04), b.inputs["Roughness"])
    return m


def mat_lueur():
    """Énergie améthyste (Enum.Material.Neon dans Roblox) : non cuite dans l'atlas PBR."""
    m, n, l, b = B["nouveau_mat"]("SOV_Lueur")
    c = lin(AMETHYSTE)
    m.diffuse_color = c
    b.inputs["Base Color"].default_value = c
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Roughness"].default_value = 0.2
    b.inputs["Emission Color"].default_value = c
    b.inputs["Emission Strength"].default_value = 3.2
    return m


MAT = {
    "Indigo": mat_indigo(),
    "Or": mat_or(),
    "Titane": mat_titane(),
    "Grip": mat_grip(),
    "Laiton": mat_metal_simple("SOV_Laiton", LAITON, 0.35),
    "Amorce": mat_metal_simple("SOV_Amorce", AMORCE, 0.35),
    "Cuivre": mat_metal_simple("SOV_Cuivre", CUIVRE, 0.37),
    "Lueur": mat_lueur(),
}


# =================================================================== OUTILS GÉOMÉTRIE
PIECES = []
COUPEURS = []


def montrer():
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
        except Exception:
            pass


def obj_bm(nom, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    COLL.objects.link(o)
    return o


def bm_prisme(bm, pts, a0, a1, axe="X"):
    if a0 > a1:
        a0, a1 = a1, a0

    def P3(u, v, w):
        return Vector((w, u, v)) if axe == "X" else Vector((u, w, v)) if axe == "Y" else Vector((u, v, w))
    vs0 = [bm.verts.new(P3(u, v, a0)) for (u, v) in pts]
    vs1 = [bm.verts.new(P3(u, v, a1)) for (u, v) in pts]
    bm.faces.new(vs0)
    bm.faces.new(list(reversed(vs1)))
    k = len(pts)
    for i in range(k):
        j = (i + 1) % k
        bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))
    return vs0, vs1


def bm_loft(bm, sections):
    anneaux = [[bm.verts.new(Vector(p)) for p in s] for s in sections]
    k = len(anneaux[0])
    for r0, r1 in zip(anneaux, anneaux[1:]):
        for i in range(k):
            j = (i + 1) % k
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(anneaux[0])))
    bm.faces.new(anneaux[-1])
    return anneaux


def bm_boite(bm, mini, maxi, xform=None):
    c = [(mini[i] + maxi[i]) / 2.0 for i in range(3)]
    t = [abs(maxi[i] - mini[i]) for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))
        v.co = (xform @ co) if xform else co
    return r["verts"]


def bm_cyl(bm, r1, y0, y1, centre, seg=16, axe="Y", rot=0.0, r2=None):
    if r2 is None:
        r2 = r1
    L = abs(y1 - y0)
    mid = (y0 + y1) / 2.0
    if y1 < y0:
        r1, r2 = r2, r1
    if axe == "Y":
        M = Matrix.Translation((centre[0], mid, centre[1])) @ Matrix.Rotation(-math.pi / 2.0, 4, "X") @ Matrix.Rotation(rot, 4, "Z")
    elif axe == "X":
        M = Matrix.Translation((mid, centre[0], centre[1])) @ Matrix.Rotation(math.pi / 2.0, 4, "Y") @ Matrix.Rotation(rot, 4, "Z")
    else:
        M = Matrix.Translation((centre[0], centre[1], mid)) @ Matrix.Rotation(rot, 4, "Z")
    return bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2,
                                 depth=L, matrix=M)["verts"]


def bm_vis_hex(bm, sx, x_surf, y, z, r=0.0017, h=0.00055):
    """Vis hexagonale dorée affleurante (8 côtés, légère empreinte centrale)."""
    x0, x1 = sx * (x_surf - 0.0003), sx * (x_surf + h)
    bm_cyl(bm, r, x0, x1, (y, z), seg=6, axe="X")


def sans_doublons(pts, eps=1e-6):
    out = []
    for p in pts:
        if not out or (Vector(p) - Vector(out[-1])).length > eps:
            out.append(p)
    if len(out) > 2 and (Vector(out[0]) - Vector(out[-1])).length <= eps:
        out.pop()
    return out


def aire(pts):
    n = len(pts)
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))


def decaler(pts, d):
    n = len(pts)
    s = 1.0 if aire(pts) > 0 else -1.0
    out = []
    for i in range(n):
        t = (Vector(pts[(i + 1) % n]) - Vector(pts[i - 1])).normalized()
        nrm = Vector((-t.y, t.x)) * s
        out.append(tuple(Vector(pts[i]) + nrm * d))
    return out


def sec8(y, w, zb, zt, cb, ct):
    """Section octogonale chanfreinée (8 points) dans le plan XZ."""
    return [Vector(p) for p in (
        (w, y, zb + cb), (w, y, zt - ct), (w - ct, y, zt), (-(w - ct), y, zt),
        (-w, y, zt - ct), (-w, y, zb + cb), (-(w - cb), y, zb), (w - cb, y, zb)
    )]


def trig(a_deg, r, zc=ZC):
    t = math.radians(a_deg)
    return r * math.sin(t), zc + r * math.cos(t)


def piece(nom, construire, groupe, mats, biseau=0.0, segs=1, angle=32, lisse=True, angle_lisse=38):
    bm = bmesh.new()
    construire(bm)
    o = obj_bm(nom, bm)
    for m in mats:
        o.data.materials.append(MAT[m])
    me = o.data
    try:
        if lisse:
            me.shade_smooth()
            me.set_sharpness_by_angle(angle=math.radians(angle_lisse))
        else:
            me.shade_flat()
    except Exception:
        for p in me.polygons:
            p.use_smooth = lisse
    o["biseau"] = (biseau, segs, angle)
    PIECES.append((o, groupe))
    montrer()
    return o


def couper(o, construire, idx=0):
    bm = bmesh.new()
    construire(bm)
    for f in bm.faces:
        f.material_index = idx
    c = obj_bm(o.name + "_coupe", bm)
    for m in o.data.materials:
        c.data.materials.append(m)
    c.display_type = "WIRE"
    c.hide_render = True
    md = o.modifiers.new("Coupe", "BOOLEAN")
    md.operation = "DIFFERENCE"
    try:
        md.solver = "EXACT"
    except TypeError:
        pass
    try:
        md.use_self = True
    except Exception:
        pass
    try:
        md.material_mode = "INDEX"
    except Exception:
        pass
    md.object = c
    if EN_DIRECT:
        c.hide_set(True)
    COUPEURS.append(c)


# =================================================================== 1) CARCASSE ROYALE (Corps_Carcasse)
# Silhouette dynamique : pont chanfreiné, épaulement arrière plongeant, joues sculptées.
PROFIL_CARCASSE = [
    (-0.0540, TOP - 0.0012), (-0.0510, TOP), (0.0155, TOP),
    (0.0220, 0.0790), (0.0320, 0.0680), (0.0440, 0.0605), (0.0505, 0.0525),
    (0.0515, 0.0410), (0.0490, 0.0300), (0.0390, 0.0165), (0.0210, 0.0060),
    (0.0080, 0.0102), (-0.0485, 0.0102), (-0.0535, 0.0155), (-0.0540, 0.0400),
]


def grue_poly():
    """Section (x, z) de la grue : arc centré sur AXE_GRUE, tube pivot en bas à gauche (zéro collision à 80°)."""
    ax, az = AG
    rt, rtube = 0.0300, 0.0042
    xr, xl = -DEMI, DEMI
    pts = []
    for i in range(11):
        x = xr + (xl - xr) * i / 10.0
        pts.append((x, az + math.sqrt(max(0.0, rt * rt - (x - ax) ** 2))))
    pts.append((xl, az + 0.0038))
    for k in range(5):
        a = math.radians(80.0 + 20.0 * k)
        pts.append((ax + rtube * math.cos(a), az + rtube * math.sin(a)))
    pts.append((xr, 0.0250))
    return sans_doublons(pts)


def grue_logement():
    return sans_doublons(decaler(grue_poly(), -0.00035))


carc = piece("Carcasse", lambda bm: bm_prisme(bm, PROFIL_CARCASSE, -DEMI, DEMI),
             "Corps_Carcasse", ["Indigo", "Titane"], biseau=0.0008, segs=1, angle=32)

couper(carc, lambda bm: (
    bm_boite(bm, (-0.030, -0.0428, FEN_BAS), (0.030, 0.0064, STRAP)),               # fenêtre barillet
    bm_prisme(bm, grue_logement(), -0.0555, -0.0422, axe="Y"),                      # logement grue
    bm_cyl(bm, 0.0046, -0.0555, -0.0422, AG, seg=14, axe="Y"),                      # tube pivot grue
    bm_boite(bm, (AG[0], -0.0555, AG[1]), (DEMI + 0.003, -0.0422, AG[1] + 0.0045)), # dégagement bascule
    bm_prisme(bm, [(-0.0042, 0.0420), (0.030, 0.0420), (0.030, 0.0545),
                   (0.0075, 0.0545), (0.0045, 0.0520), (-0.0042, 0.0520)],
              -0.0560, -0.0470, axe="Y"),                                           # passage tige d'éjection
    bm_boite(bm, (-0.0052, 0.0110, 0.0360), (0.0052, 0.0600, 0.1100)),              # fente chien
    bm_boite(bm, (-0.0036, -0.0155, -0.001), (0.0036, 0.0030, 0.0215)),             # fente détente
    bm_cyl(bm, 0.0012, 0.0052, 0.0095, (0.0, ZB), seg=8, axe="Y"),                  # trou percuteur
), idx=0)

# Gouttière centrale sombre sur le pont + dégagements latéraux sculptés
couper(carc, lambda bm: (
    bm_boite(bm, (-0.0036, -0.0550, TOP - 0.0012), (0.0036, 0.0030, TOP + 0.005)),
    [bm_prisme(bm, [(0.0090, 0.0205), (0.0290, 0.0235), (0.0405, 0.0385),
                    (0.0355, 0.0450), (0.0090, 0.0425)],
               *sorted((sx * (DEMI - 0.0009), sx * (DEMI + 0.008)))) for sx in (1, -1)],
), idx=1)


def _pans_carcasse(bm):
    e = 0.003
    for sx in (1, -1):
        def tri(zt):
            return [(sx * (DEMI - CHANF - e), zt + e), (sx * (DEMI + e), zt - CHANF - e), (sx * (DEMI + e), zt + e)]
        bm_prisme(bm, tri(TOP), -0.058, 0.0160, axe="Y")
        bm_loft(bm, [
            [(x, 0.0155, z) for x, z in tri(TOP)],
            [(x, 0.0320, z) for x, z in tri(0.0680)],
            [(x, 0.0440, z) for x, z in tri(0.0605)],
        ])


couper(carc, _pans_carcasse, idx=0)

# Filets d'OR IMPÉRIAL sur les épaules du pont (très lisibles en vue FPS !)
for sx in (1, -1):
    x_in, x_out = sorted((sx * 0.0044, sx * 0.0088))
    piece("Pont_Or", lambda bm, a=x_in, b=x_out: bm_prisme(
        bm, [(-0.0510, TOP - 0.0005), (-0.0510, TOP + 0.0012),
             (0.0020, TOP + 0.0012), (0.0045, TOP - 0.0005)], a, b),
          "Corps_Carcasse", ["Or"], biseau=0.0003, segs=1, angle=35)

# Plaques d'accent OR sur les flancs arrière (au-dessus du loquet, zéro chevauchement !)
for sx in (1, -1):
    a, b = sorted((sx * (DEMI - 0.0004), sx * (DEMI + 0.0009)))
    piece("Flanc_Or", lambda bm, a=a, b=b: bm_prisme(
        bm, [(0.0085, 0.0565), (0.0295, 0.0585), (0.0420, 0.0525),
             (0.0405, 0.0492), (0.0285, 0.0548), (0.0085, 0.0532)], a, b),
          "Corps_Carcasse", ["Or"], biseau=0.0002, segs=1, angle=35)
    # filet doré bas de carcasse
    piece("Bas_Or", lambda bm, a=a, b=b: bm_prisme(
        bm, [(-0.0480, 0.0110), (-0.0480, 0.0146), (0.0075, 0.0146), (0.0075, 0.0110)], a, b),
          "Corps_Carcasse", ["Or"], biseau=0.0002, segs=1, angle=35)

# Collier royal en OR IMPÉRIAL : transition sculptée entre carcasse et manchon de canon
piece("Collier_Or", lambda bm: bm_loft(bm, [
    sec8(-0.0525, DEMI + 0.0005, ZM_BAS - 0.0006, TOP - 0.0004, 0.0038, CHANF),
    sec8(-0.0620, DEMI_M + 0.0016, ZM_BAS - 0.0004, ZM_HAUT + 0.0016, 0.0034, CT_M + 0.0005),
    sec8(-0.0685, DEMI_M + 0.0004, ZM_BAS, ZM_HAUT + 0.0005, 0.0030, CT_M),
]), "Corps_Carcasse", ["Or"], biseau=0.0004, segs=1, angle=30)

# Pontet anguleux à éperon avant sculpté (unique : ni rond ni carré banal)
PONTET_EXT = [
    (-0.0475, 0.0120), (-0.0510, -0.0040), (-0.0465, -0.0225), (-0.0370, -0.0285),
    (-0.0060, -0.0285), (0.0085, -0.0245), (0.0165, -0.0155), (0.0195, -0.0035), (0.0195, 0.0120)
]
PONTET_INT = [
    (-0.0415, 0.0140), (-0.0435, -0.0035), (-0.0395, -0.0185), (-0.0330, -0.0228),
    (-0.0070, -0.0228), (0.0055, -0.0195), (0.0110, -0.0120), (0.0130, -0.0025), (0.0130, 0.0140)
]
pontet = piece("Pontet", lambda bm: bm_prisme(bm, PONTET_EXT, -0.0046, 0.0046),
               "Corps_Carcasse", ["Indigo"], biseau=0.0007, segs=1, angle=32)
couper(pontet, lambda bm: bm_prisme(bm, PONTET_INT, -0.012, 0.012))
# Liseré doré sous la base du pontet
piece("Pontet_Or", lambda bm: bm_prisme(
    bm, [(-0.0425, -0.0245), (-0.0365, -0.0294), (-0.0055, -0.0294), (0.0040, -0.0265),
         (0.0025, -0.0240), (-0.0065, -0.0260), (-0.0355, -0.0260), (-0.0405, -0.0225)], -0.0036, 0.0036),
      "Corps_Carcasse", ["Or"], biseau=0.00025, segs=1, angle=35)

# Hausse de combat ailée (Indigo + liseré Or + 2 micro-points lumineux améthyste parfaitement calés ADS)
ZH = TOP - 0.0006
HAUSSE_AR = [
    (-0.0082, ZH), (0.0082, ZH), (0.0092, 0.0928), (0.0066, 0.0968), (0.0020, 0.0968),
    (0.0020, Z_CRAN), (-0.0020, Z_CRAN), (-0.0020, 0.0968), (-0.0066, 0.0968), (-0.0092, 0.0928)
]
HAUSSE_AV = [
    (-0.0074, ZH), (0.0074, ZH), (0.0078, 0.0888), (0.0058, 0.0906), (0.0020, 0.0906),
    (0.0020, 0.0870), (-0.0020, 0.0870), (-0.0020, 0.0906), (-0.0058, 0.0906), (-0.0078, 0.0888)
]
piece("Hausse", lambda bm: bm_loft(bm, [
    [(x, Y_VISEE, z) for x, z in HAUSSE_AR],
    [(x, 0.0025, z) for x, z in HAUSSE_AV],
]), "Corps_Carcasse", ["Indigo"], biseau=0.00035, segs=1, angle=32)
# 2 points lumineux améthyste sur la hausse
piece("Hausse_Lueur", lambda bm: [
    bm_boite(bm, (sx * 0.0044 - 0.00085, Y_VISEE - 0.0002, Z_POINTS - 0.00085),
                 (sx * 0.0044 + 0.00085, Y_VISEE + 0.00045, Z_POINTS + 0.00085))
    for sx in (1, -1)
], "Corps_Lueur", ["Lueur"], lisse=False)

# Loquet de barillet sculpté en OR IMPÉRIAL (flanc gauche +X) + visserie dorée
piece("Loquet", lambda bm: bm_prisme(
    bm, [(0.0085, 0.0445), (0.0235, 0.0440), (0.0265, 0.0480), (0.0235, 0.0520), (0.0085, 0.0515)],
    DEMI - 0.0006, DEMI + 0.0024), "Corps_Carcasse", ["Or"], biseau=0.00035, segs=1, angle=32)
piece("Loquet_Stries", lambda bm: [
    bm_boite(bm, (DEMI + 0.0022, y, 0.0456), (DEMI + 0.0030, y + 0.0010, 0.0504))
    for y in (0.0120, 0.0150, 0.0180, 0.0210)
], "Corps_Carcasse", ["Or"], lisse=False)
piece("Vis_Carcasse", lambda bm: [
    bm_vis_hex(bm, sx, DEMI, y, z)
    for sx in (1, -1) for (y, z) in ((0.0390, 0.0545), (-0.0345, 0.0170), (AXE_CHIEN.y, AXE_CHIEN.z))
], "Corps_Carcasse", ["Or"], lisse=False)


# =================================================================== 2) CANON SCULPTÉ + COMPENSATEUR (Corps_Canon)
# Manchon supérieur profilé + quille avant plongeante (dégagement total sous la tige d'éjection!)
# + frein de bouche couronné en Or Impérial + 3 évents compensateurs + canaux lumineux améthyste.
manchon = piece("Manchon", lambda bm: bm_loft(bm, [
    sec8(-0.0660, DEMI_M, ZM_BAS, ZM_HAUT, 0.0030, CT_M),
    sec8(-0.0950, DEMI_M, ZM_BAS, ZM_HAUT - 0.0006, 0.0030, CT_M),
    sec8(-0.1140, DEMI_M + 0.0004, 0.0425, ZM_HAUT - 0.0012, 0.0034, CT_M),  # quille compensatrice plongeante
    sec8(-0.1940, DEMI_M + 0.0004, 0.0435, ZM_HAUT - 0.0028, 0.0034, CT_M),
    sec8(-0.2060, DEMI_M - 0.0004, 0.0475, ZM_HAUT - 0.0034, 0.0030, CT_M),  # cou avant frein de bouche
]), "Corps_Canon", ["Indigo", "Titane"], biseau=0.0005, segs=1, angle=30)

# Dégagements latéraux fraisées (pour les canaux améthyste + nervures or) & 3 évents compensateurs supérieurs
couper(manchon, lambda bm: (
    [bm_prisme(bm, [(-0.0780, 0.0565), (-0.1900, 0.0565), (-0.1840, 0.0685), (-0.0840, 0.0685)],
               *sorted((sx * (DEMI_M - 0.0014), sx * 0.025))) for sx in (1, -1)],
    # 3 évents compensateurs supérieurs inclinés (cavité en Titane fumé)
    [bm_prisme(bm, [(y0, 0.0710), (y0 - 0.0110, 0.0710), (y0 - 0.0145, 0.0850), (y0 - 0.0035, 0.0850)],
               -0.0040, 0.0040) for y0 in (-0.118, -0.142, -0.166)],
), idx=1)

# Frein de bouche couronné en OR IMPÉRIAL (Y = -0.204 à Y_BOUCHE = -0.235) : silhouette de bouche iconique !
frein = piece("Frein_Bouche", lambda bm: bm_loft(bm, [
    sec8(-0.2045, DEMI_M + 0.0003, 0.0465, ZM_HAUT - 0.0028, 0.0032, CT_M),
    sec8(-0.2110, DEMI_M + 0.0014, 0.0458, ZM_HAUT - 0.0018, 0.0034, CT_M + 0.0004),
    sec8(-0.2285, DEMI_M + 0.0011, 0.0485, ZM_HAUT - 0.0026, 0.0034, CT_M + 0.0004),
    sec8(Y_BOUCHE, 0.0074, 0.0518, 0.0718, 0.0032, 0.0040),
]), "Corps_Canon", ["Or", "Titane"], biseau=0.00045, segs=1, angle=30)

couper(frein, lambda bm: (
    bm_cyl(bm, 0.0045, Y_BOUCHE - 0.004, Y_BOUCHE + 0.042, (0.0, ZB), seg=16, axe="Y"),              # âme du canon
    bm_cyl(bm, 0.0062, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0020, (0.0, ZB), seg=16, axe="Y", r2=0.0045),  # couronne
    # 2 évents latéraux traversants du frein de bouche
    bm_prisme(bm, [(-0.2140, 0.0560), (-0.2245, 0.0575), (-0.2225, 0.0650), (-0.2120, 0.0635)], -0.025, 0.025),
), idx=1)

# Nervures latérales & crête supérieure en OR IMPÉRIAL (cadrage luxueux autour des canaux améthyste + quille)
for sx in (1, -1):
    a_haut, b_haut = sorted((sx * (DEMI_M - 0.0003), sx * (DEMI_M + 0.0010)))
    piece("Nervure_Haut", lambda bm, a=a_haut, b=b_haut: bm_prisme(
        bm, [(-0.0720, 0.0686), (-0.1920, 0.0686), (-0.1960, 0.0714), (-0.0750, 0.0722)], a, b),
          "Corps_Canon", ["Or"], biseau=0.0002, segs=1, angle=35)
    piece("Nervure_Bas", lambda bm, a=a_haut, b=b_haut: bm_prisme(
        bm, [(-0.0955, 0.0528), (-0.1145, 0.0448), (-0.1930, 0.0454),
             (-0.1950, 0.0484), (-0.1155, 0.0478), (-0.0980, 0.0552)], a, b),
          "Corps_Canon", ["Or"], biseau=0.0002, segs=1, angle=35)

# Bande supérieure dorée encadrant les 3 évents compensateurs (très visible en vue FPS)
for sx in (1, -1):
    a, b = sorted((sx * 0.0042, sx * 0.0064))
    piece("Bande_Or", lambda bm, a=a, b=b: bm_prisme(
        bm, [(-0.0680, ZM_HAUT - 0.0006), (-0.0680, ZM_HAUT + 0.0018),
             (-0.1940, ZM_HAUT - 0.0010), (-0.1940, ZM_HAUT - 0.0032)], a, b),
          "Corps_Canon", ["Or"], biseau=0.00025, segs=1, angle=35)

# Canaux lumineux améthyste encastrés dans les flancs du canon (signature ÉPIQUE en vue FPS !)
for sx in (1, -1):
    a_l, b_l = sorted((sx * (DEMI_M - 0.0016), sx * (DEMI_M - 0.0004)))
    piece("Canon_Lueur", lambda bm, a=a_l, b=b_l: bm_prisme(
        bm, [(-0.0840, 0.0605), (-0.1830, 0.0605), (-0.1780, 0.0645), (-0.0890, 0.0645)], a, b),
          "Corps_Lueur", ["Lueur"], lisse=False)

# Lame de guidon ailée (Indigo + embase Or) + tige fibre optique améthyste
Z_TOP_AV = ZM_HAUT - 0.0022
GUIDON_BASE = [(-0.0056, Z_TOP_AV - 0.0010), (0.0056, Z_TOP_AV - 0.0010), (0.0056, 0.0825),
               (0.0036, 0.0846), (-0.0036, 0.0846), (-0.0056, 0.0825)]
piece("Guidon_Base", lambda bm: bm_loft(bm, [
    [(x, -0.2040, z) for x, z in GUIDON_BASE],
    [(x, -0.2230, z) for x, z in GUIDON_BASE],
    [(x, -0.2285, z if z < Z_TOP_AV else Z_TOP_AV + (z - Z_TOP_AV) * 0.25) for x, z in GUIDON_BASE],
]), "Corps_Canon", ["Or"], biseau=0.0003, segs=1, angle=32)

piece("Guidon_Lame", lambda bm: bm_prisme(
    bm, [(-0.2070, 0.0840), (-0.2070, Z_GUIDON), (-0.2205, Z_GUIDON),
         (-0.2245, 0.0908), (-0.2245, 0.0840)], -0.0015, 0.0015),
      "Corps_Canon", ["Indigo"], biseau=0.00025, segs=1, angle=32)

piece("Guidon_Lueur", lambda bm: bm_boite(
    bm, (-0.0010, -0.2212, Z_POINTS - 0.0009), (0.0010, -0.2066, Z_POINTS + 0.0009)),
      "Corps_Lueur", ["Lueur"], lisse=False)

# Bouche arrière du canon (cône de forcement en Titane face au barillet)
canon_ar = piece("Canon_Arriere", lambda bm: bm_cyl(bm, 0.0062, -0.0530, -0.0424, (0.0, ZB), seg=16, axe="Y"),
                 "Corps_Canon", ["Titane"], biseau=0.00025, segs=1, angle=40)
couper(canon_ar, lambda bm: bm_cyl(bm, 0.0044, -0.0445, -0.0400, (0.0, ZB), seg=12, axe="Y"))


# =================================================================== 3) CROSSE ROYALE (Corps_Crosse + Pommeau)
# Épine ergonomique en OR IMPÉRIAL + plaquettes prune-indigo losangées + écusson doré + pommeau gemme améthyste
CROSSE = [
    (0.0100, 0.0102), (0.0155, -0.0085), (0.0215, -0.0215), (0.0205, -0.0320),
    (0.0265, -0.0465), (0.0285, -0.0545), (0.0275, -0.0655), (0.0325, -0.0790),
    (0.0345, -0.0915), (0.0340, -0.1045), (0.0395, -0.1145),
    (0.0705, -0.1145), (0.0825, -0.1055), (0.0795, -0.0900), (0.0705, -0.0460),
    (0.0600, -0.0040), (0.0525, 0.0220), (0.0465, 0.0365), (0.0395, 0.0375), (0.0295, 0.0195),
]
PANNEAU = [
    (0.0235, -0.0105), (0.0390, -0.0990), (0.0435, -0.1060), (0.0685, -0.1060),
    (0.0750, -0.0965), (0.0665, -0.0480), (0.0565, -0.0070), (0.0500, 0.0165),
    (0.0450, 0.0290), (0.0395, 0.0300), (0.0315, 0.0160), (0.0245, 0.0045),
]

piece("Crosse_Spine", lambda bm: bm_prisme(bm, CROSSE, -0.0145, 0.0145),
      "Corps_Crosse", ["Or"], biseau=0.0022, segs=1, angle=28)

for sx in (1, -1):
    a, b = sorted((sx * 0.0132, sx * 0.0180))
    piece("Plaquette", lambda bm, a=a, b=b: bm_prisme(bm, PANNEAU, a, b),
          "Corps_Crosse", ["Grip"], biseau=0.0014, segs=1, angle=30)
    # Écusson royal losange en OR IMPÉRIAL serti sur chaque plaquette
    am, bm_x = sorted((sx * 0.0174, sx * 0.0189))
    piece("Medaillon", lambda bm, a=am, b=bm_x: bm_prisme(
        bm, [(0.0495, -0.0450), (0.0560, -0.0555), (0.0510, -0.0665), (0.0445, -0.0560)], a, b),
          "Corps_Crosse", ["Or"], biseau=0.0003, segs=1, angle=35)
    # Vis de plaquette dorées
    piece("Vis_Crosse", lambda bm, sx=sx: [
        bm_vis_hex(bm, sx, 0.0180, y, z, r=0.0016, h=0.0005)
        for (y, z) in ((0.0415, 0.0135), (0.0575, -0.0910))
    ], "Corps_Crosse", ["Or"], lisse=False)

# Pommeau royal octogonal évasé en OR IMPÉRIAL + gemme améthyste lumineuse
piece("Pommeau_Or", lambda bm: bm_loft(bm, [
    [(0.0160, 0.0385, -0.1100), (0.0160, 0.0720, -0.1100), (0.0100, 0.0820, -0.1100),
     (-0.0100, 0.0820, -0.1100), (-0.0160, 0.0720, -0.1100), (-0.0160, 0.0385, -0.1100),
     (-0.0100, 0.0345, -0.1100), (0.0100, 0.0345, -0.1100)],
    [(0.0180, 0.0370, -0.1175), (0.0180, 0.0735, -0.1175), (0.0110, 0.0845, -0.1175),
     (-0.0110, 0.0845, -0.1175), (-0.0180, 0.0735, -0.1175), (-0.0180, 0.0370, -0.1175),
     (-0.0110, 0.0330, -0.1175), (0.0110, 0.0330, -0.1175)],
    [(0.0125, 0.0420, -0.1215), (0.0125, 0.0685, -0.1215), (0.0075, 0.0770, -0.1215),
     (-0.0075, 0.0770, -0.1215), (-0.0125, 0.0685, -0.1215), (-0.0125, 0.0420, -0.1215),
     (-0.0075, 0.0390, -0.1215), (0.0075, 0.0390, -0.1215)],
]), "Corps_Crosse", ["Or"], biseau=0.0005, segs=1, angle=32)

# Gemme améthyste facettée enchâssée sous le pommeau
piece("Pommeau_Lueur", lambda bm: bm_loft(bm, [
    [(0.0055, 0.0500, -0.1205), (0.0055, 0.0650, -0.1205), (0.0000, 0.0700, -0.1205),
     (-0.0055, 0.0650, -0.1205), (-0.0055, 0.0500, -0.1205), (0.0000, 0.0450, -0.1205)],
    [(0.0028, 0.0535, -0.1245), (0.0028, 0.0615, -0.1245), (0.0000, 0.0645, -0.1245),
     (-0.0028, 0.0615, -0.1245), (-0.0028, 0.0535, -0.1245), (0.0000, 0.0505, -0.1245)],
]), "Corps_Lueur", ["Lueur"], lisse=False)


# =================================================================== 4) BARILLET ROYAL (Barillet + Barillet_Lueur + 6 Cartouches)
def section_barillet(y, cannele, r_ext=R_CYL):
    pts = []
    for k in range(6):
        f = 30.0 + 60.0 * k
        rf = R_FL if cannele else r_ext
        for a, r in ((f - 13.0, r_ext), (f - 6.0, rf), (f + 6.0, rf), (f + 13.0, r_ext),
                     (f + 21.5, r_ext), (f + 30.0, r_ext), (f + 38.5, r_ext)):
            x, z = trig(a, r)
            pts.append((x, y, z))
    return pts


def _barillet(bm):
    bm_loft(bm, [
        section_barillet(CY1, False, R_CYL - 0.0006),
        section_barillet(CY1 - 0.0020, False, R_CYL),
        section_barillet(CY1 - 0.0095, False, R_CYL),
        section_barillet(CY1 - 0.0125, True, R_CYL),
        section_barillet(CY0 + 0.0065, True, R_CYL),
        section_barillet(CY0 + 0.0038, False, R_CYL),
        section_barillet(CY0, False, R_CYL - 0.0012),
    ])
    for f in bm.faces:
        if len(f.verts) == 4:
            rs = [math.hypot(v.co.x, v.co.z - ZC) for v in f.verts]
            ys = [v.co.y for v in f.verts]
            if min(rs) < R_CYL - 0.0008 and max(ys) < CY1 - 0.008 and min(ys) > CY0 + 0.003:
                f.material_index = 2        # fond des cannelures : Titane fumé
            elif max(ys) > CY1 - 0.0030 or min(ys) < CY0 + 0.0045:
                f.material_index = 1        # collerettes avant/arrière : Or Impérial


def _encoche(bm, a_deg):
    M = Matrix.Translation((0.0, 0.0, ZC)) @ Matrix.Rotation(math.radians(a_deg), 4, "Y")
    bm_boite(bm, (-0.0012, CY1 - 0.0075, R_CYL - 0.0010), (0.0012, CY1 - 0.0040, R_CYL + 0.003), xform=M)


bar = piece("Barillet", _barillet, "Barillet", ["Indigo", "Or", "Titane"], biseau=0.00045, segs=1, angle=32)
couper(bar, lambda bm: [bm_cyl(bm, R_CH, CY0 - 0.003, CY1 + 0.003, trig(60.0 * k, OFF_CH), seg=12, axe="Y")
                        for k in range(6)], idx=2)
couper(bar, lambda bm: [_encoche(bm, 30.0 + 60.0 * k) for k in range(6)], idx=1)

# 6 barres lumineuses améthyste serties dans les cannelures (Barillet_Lueur -> tourne de 60° avec le barillet!)
def _barillet_lueur(bm):
    for k in range(6):
        a = math.radians(30.0 + 60.0 * k)
        M = Matrix.Translation((0.0, 0.0, ZC)) @ Matrix.Rotation(a, 4, "Y")
        # petite barre facettée encastrée au fond de la cannelure (rayon R_FL + 0.0004 à R_FL + 0.0013)
        bm_boite(bm, (-0.0011, CY0 + 0.0095, R_FL - 0.0001), (0.0011, CY1 - 0.0155, R_FL + 0.0012), xform=M)


piece("Barillet_Lueur_Bars", _barillet_lueur, "Barillet_Lueur", ["Lueur"], lisse=False)

# Tige d'éjection coaxiale + tête facettée + étoile d'éjection en OR IMPÉRIAL
def _tige(bm):
    bm_cyl(bm, 0.0026, -0.0790, CY0 + 0.002, (0.0, ZC), seg=10, axe="Y")
    bm_cyl(bm, 0.0033, -0.0860, -0.0785, (0.0, ZC), seg=8, axe="Y", rot=math.radians(22.5))
    bm_cyl(bm, 0.0016, -0.0878, -0.0858, (0.0, ZC), seg=8, axe="Y", r2=0.0033, rot=math.radians(22.5))


def _etoile(bm):
    pts = [trig(30.0 * i, 0.0076 if i % 2 == 0 else 0.0112) for i in range(12)]
    bm_prisme(bm, pts, CY1 - 0.0003, CY1 + 0.0005, axe="Y")
    bm_cyl(bm, 0.0030, CY1 + 0.0004, CY1 + 0.0009, (0.0, ZC), seg=10, axe="Y")


piece("Barillet_Tige", _tige, "Barillet", ["Or"], biseau=0.00025, segs=1, angle=32)
piece("Barillet_Etoile", _etoile, "Barillet", ["Or"], biseau=0.0002, segs=1, angle=32)

# 6 cartouches (découpées automatiquement en Barillet_Cartouche_1..6 + corps de douille à l'export FBX)
piece("Culots", lambda bm: [bm_cyl(bm, 0.0050, CY1 - 0.0006, CY1 + 0.0007, trig(60.0 * k, OFF_CH), seg=10, axe="Y")
                            for k in range(6)], "Barillet_Cartouches", ["Laiton"], biseau=0.0002, segs=1, angle=40)
piece("Amorces", lambda bm: [bm_cyl(bm, 0.0017, CY1 + 0.0005, CY1 + 0.0010, trig(60.0 * k, OFF_CH), seg=8, axe="Y")
                             for k in range(6)], "Barillet_Cartouches", ["Amorce"], lisse=False)
piece("Balles", lambda bm: [bm_cyl(bm, 0.0015, CY0 + 0.0026, CY0 + 0.0080, trig(60.0 * k, OFF_CH), seg=8, axe="Y", r2=0.0042)
                            for k in range(6)], "Barillet_Cartouches", ["Cuivre"], angle_lisse=50)


# =================================================================== 5) GRUE (bascule à gauche avec le barillet)
def _grue(bm):
    bm_prisme(bm, grue_poly(), Y_GRUE0, Y_GRUE1, axe="Y")
    bm_cyl(bm, 0.0042, Y_GRUE0, Y_GRUE1, AG, seg=14, axe="Y")


piece("Grue_Bras", _grue, "Grue", ["Indigo"], biseau=0.00035, segs=1, angle=35)
piece("Grue_Axe", lambda bm: bm_cyl(bm, 0.0026, Y_GRUE0 - 0.0008, Y_GRUE0 + 0.0005, AG, seg=10, axe="Y"),
      "Grue", ["Or"], lisse=True)


# =================================================================== 6) CHIEN AJOURÉ EN LOSANGE + DÉTENTE MATCH (OR)
CHIEN = [
    (0.0115, 0.0440), (0.0115, 0.0705), (0.0160, 0.0755), (0.0295, 0.0820),
    (0.0445, 0.0885), (0.0525, 0.0902), (0.0560, 0.0872), (0.0535, 0.0830),
    (0.0425, 0.0778), (0.0340, 0.0700), (0.0300, 0.0580), (0.0290, 0.0430),
    (0.0255, 0.0345), (0.0170, 0.0340), (0.0125, 0.0385),
]
# Fenêtre ajourée losange dans le chien compétition
FENETRE_CHIEN = [(0.0295, 0.0785), (0.0375, 0.0790), (0.0305, 0.0715), (0.0225, 0.0710)]
chien = piece("Chien_Corps", lambda bm: bm_prisme(bm, CHIEN, -0.0040, 0.0040),
              "Chien", ["Or"], biseau=0.00045, segs=1, angle=32)
couper(chien, lambda bm: bm_prisme(bm, FENETRE_CHIEN, -0.012, 0.012))


def _z_crete(y):
    pts = [(0.0295, 0.0820), (0.0445, 0.0885), (0.0525, 0.0902)]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if y0 <= y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return pts[-1][1]


piece("Chien_Stries", lambda bm: [
    bm_prisme(bm, [(y - 0.0008, _z_crete(y - 0.0008) - 0.0004), (y + 0.0008, _z_crete(y + 0.0008) - 0.0004),
                   (y + 0.0002, _z_crete(y) + 0.0007)], -0.0036, 0.0036)
    for y in (0.0395, 0.0430, 0.0465, 0.0500)
], "Chien", ["Or"], lisse=False)

DETENTE = [
    (-0.0108, 0.0185), (-0.0042, 0.0185), (-0.0042, 0.0070), (-0.0058, -0.0020),
    (-0.0076, -0.0095), (-0.0098, -0.0155), (-0.0122, -0.0172), (-0.0138, -0.0155),
    (-0.0122, -0.0110), (-0.0110, -0.0040), (-0.0112, 0.0060),
]
piece("Detente_Corps", lambda bm: bm_prisme(bm, DETENTE, -0.0029, 0.0029),
      "Detente", ["Or"], biseau=0.00045, segs=1, angle=32)


# =================================================================== FIGER
def ctx(**kw):
    base = dict(scene=SCENE, view_layer=VL)
    win = bpy.context.window
    if win is not None:
        base["window"] = win
        base["screen"] = win.screen
    base.update(kw)
    return bpy.context.temp_override(**base)


def figer():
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
        if b > 0 or any(md.type == "BOOLEAN" for md in o.modifiers):
            w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
            w.keep_sharp = True
            w.weight = 50
        t = o.modifiers.new("Tri", "TRIANGULATE")
        t.min_vertices = 4
        try:
            t.keep_custom_normals = True
        except Exception:
            pass
    VL.update()
    deps = bpy.context.evaluated_depsgraph_get()
    groupes = {}
    for o, g in PIECES:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        n = bpy.data.objects.new(g, me)
        COLL.objects.link(n)
        groupes.setdefault(g, []).append(n)
    for o, g in PIECES:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    for c in COUPEURS:
        me = c.data
        bpy.data.objects.remove(c, do_unlink=True)
        bpy.data.meshes.remove(me)
    for g, liste in groupes.items():
        if len(liste) > 1:
            with ctx(active_object=liste[0], object=liste[0], selected_objects=liste, selected_editable_objects=liste):
                bpy.ops.object.join()
        j = liste[0]
        j.name = g
        j.data.name = g
    montrer()


figer()

# =================================================================== REPÈRES (8 marqueurs obligatoires)
B["marqueur"]("Prise", tuple(PRISE))
B["marqueur"]("Haut", (0.0, PRISE.y, 0.106))
B["marqueur"]("Bout", (0.0, Y_BOUCHE, ZB))
B["marqueur"]("Centre", (0.0, YC, ZC))
B["marqueur"]("Visee", (0.0, Y_VISEE, VISEE_Z))
B["marqueur"]("AxeChien", tuple(AXE_CHIEN))
B["marqueur"]("AxeDetente", tuple(AXE_DET))
B["marqueur"]("AxeGrue", tuple(AXE_GRUE))


# =================================================================== CONTRÔLES & EXPORT
LUEURS = ("Corps_Lueur", "Barillet_Lueur")


def objets_pbr(objs):
    """Uniquement les pièces PBR (exclut les marqueurs et les pièces lumineuses Neon)."""
    return {k: o for k, o in objs.items() if o.type == "MESH" and not k.startswith("Marqueur") and k not in LUEURS}


def uv_et_bake(objs):
    """Atlas UV 1024 dédié 100 % aux pièces PBR + UV simple sur les pièces lumineuses."""
    pbr = objets_pbr(objs)
    B["uv_atlas"](pbr, angle=55, marge=0.004)
    # UV propre sur les pièces lumineuses (exigé par le vérificateur)
    lueurs = {k: objs[k] for k in LUEURS if k in objs}
    if lueurs:
        B["uv_atlas"](lueurs, angle=66, marge=0.01)
    B["CS"]["cuire"](objs, D, ID, res=1024, cibles=list(pbr.values()))


def appliquer_pbr_cuit(objs):
    m = B["CS"]["mat_cuit"]("SKB_Cuit_" + ID, D, ID)
    for o in objets_pbr(objs).values():
        o.data.materials.clear()
        o.data.materials.append(m)


def texte_controle(objs, err):
    t = B["compter"](objs, afficher=False)
    lignes = ["Sheriff « %s » — triangles par pièce (B[\"compter\"])" % ID]
    for b_nom, n in sorted(t.items(), key=lambda kv: -kv[1]):
        lignes.append("   %-24s %6d" % (b_nom, n))
    lignes.append("   %-24s %6d  (budget %d-%d)" % ("TOTAL", sum(t.values()), B["BUDGET"][0], B["BUDGET"][1]))
    lignes.append("")
    lignes.append("B[\"verifier\"] : VERIFICATION : %d erreur(s), %d triangles" % (len(err), sum(t.values())))
    for e in err:
        lignes.append("  - " + e)
    return "\n".join(lignes) + "\n"


objs = B["objets"]()
ERR = B["verifier"](objs)
B["compter"](objs)

if EN_DIRECT:
    B["montrer"]()
else:
    if ERR:
        raise RuntimeError("Vérification échouée : " + "; ".join(ERR))
    os.makedirs(REN, exist_ok=True)
    if etape("bake"):
        uv_et_bake(objs)
    appliquer_pbr_cuit(objs)
    ERR_UV = B["verifier"](objs, uv=True)
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write(texte_controle(objs, ERR_UV))
    if etape("jeu"):
        B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu.png"), mode="hanche", echantillons=64)
        B["rendu_jeu"](objs, os.path.join(REN, "vue_ads.png"), mode="ads", echantillons=64)
        B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu_sombre.png"), mode="hanche", echantillons=48,
                       ciel=(0.16, 0.18, 0.24), soleil=1.6)
    if etape("meca"):
        B["rendu_planche_mecanique"](objs, REN, echantillons=32)
    if etape("vitrine"):
        B["rendu_vitrine"](objs, REN, echantillons=96)
    if etape("fbx"):
        B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    fiche = {
        "id": ID, "nom": "Sovereign", "prix": 3000, "niveau": 1, "famille": ID,
        "profil": "Basique", "finisher": "Ragdoll", "couteauBase": True, "rarete": "EPIC",
        "modele": "SheriffMesh_" + ID,
        "corps": list(INDIGO), "matCorps": "Metal",
        "crosse": list(PRUNE), "matCrosse": "SmoothPlastic",
        "detail": list(OR), "accent": list(AMETHYSTE),
        "lueurs": list(LUEURS), "couleurLueur": list(AMETHYSTE),
        "textures": {
            "couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
            "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png",
        },
    }
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, indent=2, ensure_ascii=False)
    print("TERMINE :", ID)
