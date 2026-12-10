"""
SIX SHOTS — skin de base « Tactical » du Sheriff (2026-12-10). Contrat : docs/skins_basiques/CONTRAT_MODELE.md

Intention : le moderne du lot. Anguleux, mat, fonctionnel, aucune courbe « western ».
  - manchon de canon CARRÉ à pans coupés (bouche chanfreinée), dégagement fraisé sur les flancs, court RAIL sur le
    dessus (sans optique, alu anodisé sable : en vue FPS le bras cache la crosse, c'est lui qui porte le 2e ton),
    guidon lame + hausse à cran carré (la ligne de visée reste guidon/hausse, points sable alignés) ;
  - carcasse cerakote GRIS GRAPHITE MAT (non métallique), arêtes légèrement éclaircies (usure discrète) ;
  - pontet à l'avant CARRÉ, barillet à CANNELURES ANGULEUSES ouvertes à l'avant (fonds en acier nu), chien AJOURÉ ;
  - crosse polymère grainée à PANNEAUX SABLE (FDE), petites vis six pans en acier nu sombre.

Lancer :
  en direct (Blender du user, via MCP) : exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
      -> construit l'aperçu dans la scène « Skin_Tactical » (rien d'autre n'est touché, rien n'est sauvegardé)
  headless : "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
      -> UV + bake 1024 + rendus de contrôle + FBX + fiche.json + triangles.txt
  Variable TAC_ETAPES (mise au point) : « tout » (défaut) ou une liste parmi apercu,bake,jeu,meca,vitrine,fbx
  (TAC_APERCU = dossier des aperçus Workbench).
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

ID = "Tactical"
D = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\Tactical"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("TAC_ETAPES", "tout")
APERCU = os.environ.get("TAC_APERCU", os.path.join(REN, "apercu"))


def etape(nom):
    return ETAPES == "tout" or nom in ETAPES.split(",")


COLL = B["preparer"](ID)
SCENE = B["SCENE"]

# =================================================================== COTES (mètres) — mêmes repères que le RGX
ZB = 0.060                     # axe du canon (chambre du haut alignée)
ZC = 0.0465                    # axe du barillet
YC = -0.0185
R_CYL = 0.0215                 # rayon du barillet (Ø 43 mm)
R_FL = 0.0175                  # fond des cannelures anguleuses
CY0, CY1 = -0.042, 0.005       # avant / arrière du barillet (47 mm)
OFF_CH = 0.0135                # cercle des chambres
R_CH = 0.0047                  # rayon des chambres
Y_BOUCHE = -0.235
TOP = 0.0850                   # dessus du pont (haut : la ligne de mire du jeu est à 0,0942)
STRAP = 0.0695                 # dessous du pont (haut de la fenêtre du barillet)
FEN_BAS = 0.0235               # bas de la fenêtre
DEMI = 0.0135                  # demi-largeur de la carcasse
CHANF = 0.0035                 # grands pans coupés sur les arêtes du dessus
ZM_BAS, ZM_HAUT, DEMI_M = 0.0520, 0.0775, 0.0085   # manchon carré : bas, haut, demi-largeur
CT_M = 0.0032                  # pan coupé du haut du manchon
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DET = Vector((0.0, -0.0075, 0.016))
AXE_GRUE = Vector((0.0115, -0.045, 0.026))   # flanc gauche, sous le barillet : il sort sans toucher la carcasse
VISEE_Z = 0.0942               # ligne de mire = hauteur de la caméra de visée du jeu
Y_VISEE = 0.0165               # face arrière de la hausse
# La caméra ADS est pile à VISEE_Z : si le sommet du guidon et le fond du cran y étaient tous les deux, le guidon
# serait entièrement caché derrière la hausse. Le cran descend donc un peu sous la ligne et la pointe du guidon
# la dépasse à peine : en visée, la pointe du guidon arrive au centre de l'écran, dégagée dans le cran.
Z_CRAN = 0.0925                # fond du cran de mire
Z_GUIDON = 0.0948              # sommet de la lame du guidon
Z_POINTS = 0.0936              # centre des points sable (alignés : hausse et guidon)
PRISE = Vector((0.0, 0.028, -0.014))

# =================================================================== COULEURS (sRGB 0-255)
GRAPHITE = (64, 66, 70)        # cerakote graphite mat (non métallique)
GRAPHITE_USE = (120, 122, 126)  # arêtes usées (léger éclaircissement)
ACIER = (104, 106, 112)        # acier nu sombre (>= 85 pour ne pas sortir noir dans Roblox)
ACIER_ARETE = (150, 152, 158)
POLYMERE = (54, 55, 58)        # polymère noir grainé (>= 45)
SABLE = (160, 128, 88)         # panneaux FDE (terre, pas jaune)
SABLE_ARETE = (186, 158, 118)
SABLE_RAIL = (150, 120, 84)    # rail en aluminium anodisé FDE (un ton sous les panneaux)
LAITON = (200, 158, 84)
AMORCE = (178, 174, 166)
CUIVRE = (188, 112, 70)


# =================================================================== NŒUDS (un seul Principled BSDF par matériau)
def _entree(links, sock, x):
    if isinstance(x, (int, float)):
        sock.default_value = x
    elif isinstance(x, tuple):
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
    """Mix (ShaderNodeMix) : typ RGBA ou FLOAT ; a, b = valeur ou socket."""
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


def coords(n, l):
    return n.new("ShaderNodeTexCoord").outputs["Object"]


def bruit(n, l, vec, echelle, detail=3.0):
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = echelle
    nz.inputs["Detail"].default_value = detail
    l.new(vec, nz.inputs["Vector"])
    return nz.outputs["Fac"]


def masque_aretes(n, l, rayon=0.0006, seuil=(0.985, 0.90)):
    """Arêtes vives : écart entre la normale « arrondie » (nœud Bevel de Cycles) et la vraie normale de la face.
    Cuit en Cycles (le bake lit l'entrée), invisible dans l'aperçu EEVEE."""
    bv = n.new("ShaderNodeBevel")
    bv.samples = 8
    bv.inputs["Radius"].default_value = rayon
    geo = n.new("ShaderNodeNewGeometry")
    dot = n.new("ShaderNodeVectorMath")
    dot.operation = "DOT_PRODUCT"
    l.new(bv.outputs["Normal"], dot.inputs[0])
    l.new(geo.outputs["True Normal"], dot.inputs[1])
    return plage(n, l, dot.outputs["Value"], seuil[0], seuil[1], 0.0, 1.0)


def occlusion(n, l, distance=0.004, mini=0.62):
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
    return tuple(B["srgb"](c))


def mat_cerakote():
    """Cerakote graphite mat : non métallique, rugosité 0,62-0,70, arêtes légèrement éclaircies et un peu
    métalliques (le métal apparaît sous le revêtement), creux assombris (AO)."""
    m, n, l, b = B["nouveau_mat"]("TAC_Graphite")
    m.diffuse_color = lin(GRAPHITE)
    v = coords(n, l)
    var = plage(n, l, bruit(n, l, v, 260.0), 0.3, 0.7, 0.95, 1.05)
    fonce = op(n, l, "MULTIPLY", var, occlusion(n, l, 0.005, 0.50))
    base = melange(n, l, 1.0, lin(GRAPHITE), fonce, blend="MULTIPLY")
    casse = plage(n, l, bruit(n, l, v, 150.0, 4.0), 0.36, 0.60, 0.35, 1.0)
    usure = op(n, l, "MULTIPLY", masque_aretes(n, l, 0.0007, (0.99, 0.90)), casse, clamp=True)
    l.new(melange(n, l, usure, base, lin(GRAPHITE_USE)), b.inputs["Base Color"])
    l.new(op(n, l, "MULTIPLY", usure, 0.45), b.inputs["Metallic"])
    rug = plage(n, l, bruit(n, l, v, 900.0), 0.3, 0.7, 0.62, 0.70)
    l.new(melange(n, l, usure, rug, 0.44, typ="FLOAT"), b.inputs["Roughness"])
    l.new(bosse(n, l, bruit(n, l, v, 2600.0, 4.0), 0.04, 0.00008), b.inputs["Normal"])
    return m


def mat_acier():
    """Acier nu sombre satiné (axe, vis, chien, détente, fonds des cannelures) : couleur >= 85, rugosité >= 0,36."""
    m, n, l, b = B["nouveau_mat"]("TAC_Acier")
    m.diffuse_color = lin(ACIER)
    v = coords(n, l)
    base = melange(n, l, 1.0, lin(ACIER), occlusion(n, l, 0.003, 0.55), blend="MULTIPLY")
    arete = op(n, l, "MULTIPLY", masque_aretes(n, l, 0.0004), 0.8, clamp=True)
    l.new(melange(n, l, arete, base, lin(ACIER_ARETE)), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.8
    vb = n.new("ShaderNodeMapping")
    vb.inputs["Scale"].default_value = (1.0, 30.0, 1.0)
    l.new(v, vb.inputs["Vector"])
    rug = plage(n, l, bruit(n, l, vb.outputs["Vector"], 300.0), 0.3, 0.7, 0.36, 0.46)
    l.new(melange(n, l, arete, rug, 0.32, typ="FLOAT"), b.inputs["Roughness"])
    return m


def mat_grain(nom, couleur, couleur_arete, rug0, rug1, force):
    """Polymère grainé (pointillé façon crosse moderne) : Voronoï en coordonnées Object -> relief + creux plus
    sombres ; arêtes un peu lissées et éclaircies par l'usure."""
    m, n, l, b = B["nouveau_mat"](nom)
    m.diffuse_color = lin(couleur)
    v = coords(n, l)
    vo = n.new("ShaderNodeTexVoronoi")
    vo.feature = "F1"
    vo.inputs["Scale"].default_value = 520.0          # grains de ~1,9 mm
    l.new(v, vo.inputs["Vector"])
    h = plage(n, l, vo.outputs["Distance"], 0.05, 0.55, 1.0, 0.0)   # 1 = sommet du grain
    var = plage(n, l, bruit(n, l, v, 180.0), 0.3, 0.7, 0.94, 1.04)
    fonce = op(n, l, "MULTIPLY", op(n, l, "MULTIPLY", plage(n, l, h, 0.0, 1.0, 0.74, 1.0), var),
               occlusion(n, l, 0.004, 0.62))
    base = melange(n, l, 1.0, lin(couleur), fonce, blend="MULTIPLY")
    arete = op(n, l, "MULTIPLY", masque_aretes(n, l, 0.0007), 0.7, clamp=True)
    l.new(melange(n, l, arete, base, lin(couleur_arete)), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    rug = plage(n, l, h, 0.0, 1.0, rug1, rug0)
    l.new(melange(n, l, arete, rug, rug0 - 0.12, typ="FLOAT"), b.inputs["Roughness"])
    l.new(bosse(n, l, h, force, 0.00035), b.inputs["Normal"])
    return m


def mat_anodise(nom, couleur, couleur_arete):
    """Aluminium anodisé teinté (rail FDE) : lisse et satiné, presque pas métallique à l'œil, arêtes plus claires."""
    m, n, l, b = B["nouveau_mat"](nom)
    m.diffuse_color = lin(couleur)
    v = coords(n, l)
    var = plage(n, l, bruit(n, l, v, 220.0), 0.3, 0.7, 0.95, 1.04)
    base = melange(n, l, 1.0, lin(couleur), op(n, l, "MULTIPLY", var, occlusion(n, l, 0.003, 0.55)), blend="MULTIPLY")
    arete = op(n, l, "MULTIPLY", masque_aretes(n, l, 0.0004), 0.9, clamp=True)
    l.new(melange(n, l, arete, base, lin(couleur_arete)), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.15
    l.new(plage(n, l, bruit(n, l, v, 900.0), 0.3, 0.7, 0.50, 0.58), b.inputs["Roughness"])
    return m


def mat_metal(nom, couleur, rug):
    m, n, l, b = B["nouveau_mat"](nom)
    m.diffuse_color = lin(couleur)
    v = coords(n, l)
    l.new(melange(n, l, 1.0, lin(couleur), occlusion(n, l, 0.002, 0.7), blend="MULTIPLY"), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    l.new(plage(n, l, bruit(n, l, v, 700.0), 0.3, 0.7, rug - 0.03, rug + 0.04), b.inputs["Roughness"])
    return m


MAT = {
    "Graphite": mat_cerakote(),
    "Acier": mat_acier(),
    "Polymere": mat_grain("TAC_Polymere", POLYMERE, (78, 79, 83), 0.80, 0.70, 0.40),
    "Sable": mat_grain("TAC_Sable", SABLE, SABLE_ARETE, 0.76, 0.66, 0.55),
    "SableRail": mat_anodise("TAC_SableRail", SABLE_RAIL, (196, 170, 132)),
    "Laiton": mat_metal("TAC_Laiton", LAITON, 0.36),
    "Amorce": mat_metal("TAC_Amorce", AMORCE, 0.36),
    "Cuivre": mat_metal("TAC_Cuivre", CUIVRE, 0.38),
}

# =================================================================== OUTILS GÉOMÉTRIE (repris de build_sheriff_rgx.py)
PIECES = []      # (objet, groupe final)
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
    """Profil 2D (u, v) extrudé entre a0 et a1. axe X : (u, v) = (y, z) ; axe Y : (u, v) = (x, z)."""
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
    return vs0 + vs1


def bm_loft(bm, sections):
    """Loft fermé entre des sections 3D de même nombre de points."""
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
    """Cylindre (ou cône r1 -> r2) de y0 à y1 ; centre = (x, z) pour l'axe Y, (y, z) pour l'axe X."""
    if r2 is None:
        r2 = r1
    L = abs(y1 - y0)
    mid = (y0 + y1) / 2.0
    if y1 < y0:
        r1, r2 = r2, r1
    if axe == "Y":
        M = Matrix.Translation((centre[0], mid, centre[1])) @ Matrix.Rotation(-math.pi / 2.0, 4, "X") @ Matrix.Rotation(rot, 4, "Z")
    else:
        M = Matrix.Translation((mid, centre[0], centre[1])) @ Matrix.Rotation(math.pi / 2.0, 4, "Y") @ Matrix.Rotation(rot, 4, "Z")
    return bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2,
                                 depth=L, matrix=M)["verts"]


def bm_vis(bm, sx, x_surf, y, z, r=0.0016, h=0.0006, prof=0.0005):
    """Petite vis six pans (axe X) : tête à 8 côtés sans biseau, empreinte hexagonale creusée.
    sx = +1 flanc gauche (+X), -1 flanc droit."""
    x0, x1, x2 = sx * (x_surf - 0.0004), sx * (x_surf + h), sx * (x_surf + h - prof)
    ext = [math.radians(22.5 + 45 * k) for k in range(8)]
    rh = 0.46 * r
    hexa = [Vector((rh * math.cos(math.radians(60 * k)), rh * math.sin(math.radians(60 * k)))) for k in range(6)]
    inter = [hexa[0], hexa[1], (hexa[1] + hexa[2]) / 2, hexa[2], hexa[3], hexa[4], (hexa[4] + hexa[5]) / 2, hexa[5]]

    def V(x, a, rr):
        return bm.verts.new((x, y + rr * math.cos(a), z + rr * math.sin(a)))
    o0 = [V(x0, a, r) for a in ext]
    o1 = [V(x1, a, r) for a in ext]
    i1 = [bm.verts.new((x1, y + p.x, z + p.y)) for p in inter]
    i2 = [bm.verts.new((x2, y + p.x, z + p.y)) for p in inter]
    for k in range(8):
        j = (k + 1) % 8
        bm.faces.new((o0[k], o0[j], o1[j], o1[k]))
        bm.faces.new((o1[k], o1[j], i1[j], i1[k]))
        bm.faces.new((i1[k], i1[j], i2[j], i2[k]))
    bm.faces.new(list(reversed(o0)))
    bm.faces.new(i2)


def enveloppe(pts):
    """Enveloppe convexe 2D (chaîne monotone)."""
    pts = sorted(set((round(p[0], 7), round(p[1], 7)) for p in pts))

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for p in pts:
        while len(bas) >= 2 and cr(bas[-2], bas[-1], p) <= 0:
            bas.pop()
        bas.append(p)
    for p in reversed(pts):
        while len(haut) >= 2 and cr(haut[-2], haut[-1], p) <= 0:
            haut.pop()
        haut.append(p)
    return bas[:-1] + haut[:-1]


def sec8(y, w, zb, zt, cb, ct):
    """Section carrée à pans coupés (8 points) dans le plan XZ, à l'ordonnée y."""
    return [Vector(p) for p in ((w, y, zb + cb), (w, y, zt - ct), (w - ct, y, zt), (-(w - ct), y, zt),
                                (-w, y, zt - ct), (-w, y, zb + cb), (-(w - cb), y, zb), (w - cb, y, zb))]


def piece(nom, construire, groupe, mats, biseau=0.0, segs=1, angle=30, lisse=True, angle_lisse=35):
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
    """Booléen EXACT (différence). Le coupeur reçoit les matériaux de la cible (sinon slot vide au bake) ;
    idx = slot de la cible donné aux faces creusées (ex. 1 = acier nu au fond d'une encoche)."""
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


def trig(a_deg, r, zc=ZC):
    t = math.radians(a_deg)
    return r * math.sin(t), zc + r * math.cos(t)


# =================================================================== 1) CARCASSE (Corps_Carcasse)
PROFIL_CARCASSE = [(-0.0520, TOP), (-0.0520, 0.0420), (-0.0505, 0.0105), (0.0100, 0.0105), (0.0220, 0.0040),
                   (0.0400, 0.0180), (0.0490, 0.0340), (0.0510, 0.0500), (0.0470, 0.0660), (0.0180, TOP)]
Y_PENTE, Z_PENTE = 0.0470, 0.0660     # bas de la pente arrière du pont
carc = piece("Carcasse", lambda bm: bm_prisme(bm, PROFIL_CARCASSE, -DEMI, DEMI), "Corps_Carcasse", ["Graphite"],
             biseau=0.0010, segs=1, angle=30)
couper(carc, lambda bm: (
    bm_boite(bm, (-0.03, -0.0425, FEN_BAS), (0.03, 0.0065, STRAP)),               # fenêtre du barillet (traversante)
    bm_boite(bm, (-0.0065, -0.0480, 0.0195), (0.03, -0.0420, 0.0515)),           # logement de la grue (ouvert à gauche)
    bm_prisme(bm, [(-0.0045, 0.0420), (0.030, 0.0420), (0.030, 0.0548), (0.0078, 0.0548), (0.0048, 0.0524),
                   (-0.0045, 0.0524)], -0.0485, -0.0535, axe="Y"),                 # passage de la tige d'éjection
    bm_boite(bm, (-0.0058, 0.0095, 0.042), (0.0058, 0.062, 0.11)),               # fente du chien
    bm_boite(bm, (-0.0036, -0.0165, 0.000), (0.0036, 0.0045, 0.0205)),           # fente de la détente
    bm_boite(bm, (-0.0030, -0.0530, TOP - 0.0008), (0.0030, 0.0003, TOP + 0.01)),  # gouttière de visée sur le pont
    bm_cyl(bm, 0.0011, 0.0055, 0.0090, (0.0, ZB), seg=8, axe="Y"),               # trou du percuteur
))
for sx in (1, -1):   # dégagement fraisé (plaque latérale) sous le loquet, des deux côtés
    a, b = sorted((sx * (DEMI - 0.0006), sx * (DEMI + 0.01)))
    couper(carc, lambda bm, a=a, b=b: bm_prisme(bm, [(0.0095, 0.0215), (0.0270, 0.0240), (0.0370, 0.0365),
                                                     (0.0335, 0.0415), (0.0095, 0.0415)], a, b))


def _pans_coupes(bm):
    """Grands pans coupés à 45° sur les arêtes du dessus : pont plat puis pente arrière (le coupeur suit l'arête)."""
    e = 0.003
    for sx in (1, -1):
        def tri(zt):
            return [(sx * (DEMI - CHANF - e), zt + e), (sx * (DEMI + e), zt - CHANF - e), (sx * (DEMI + e), zt + e)]
        bm_prisme(bm, tri(TOP), -0.060, 0.0185, axe="Y")
        bm_loft(bm, [[(x, 0.0180, z) for x, z in tri(TOP)], [(x, Y_PENTE, z) for x, z in tri(Z_PENTE)]])


couper(carc, _pans_coupes)

# collier anguleux : passe de la largeur de la carcasse à celle du manchon (pans coupés)
piece("Collier", lambda bm: bm_loft(bm, [sec8(-0.0515, DEMI, ZM_BAS, TOP, 0.0040, CHANF),
                                         sec8(-0.0640, DEMI_M + 0.0008, ZM_BAS, ZM_HAUT + 0.0008, 0.0036, CT_M)]),
      "Corps_Carcasse", ["Graphite"], biseau=0.0006, segs=1, angle=25)

# pontet à l'avant CARRÉ (face avant verticale, bas plat, retour chanfreiné)
PONTET_EXT = [(-0.0480, 0.0120), (-0.0480, -0.0190), (-0.0450, -0.0265), (-0.0100, -0.0285), (0.0060, -0.0262),
              (0.0155, -0.0185), (0.0195, -0.0060), (0.0195, 0.0120)]
PONTET_INT = [(-0.0420, 0.0140), (-0.0420, -0.0165), (-0.0395, -0.0215), (-0.0095, -0.0228), (0.0040, -0.0205),
              (0.0105, -0.0140), (0.0125, -0.0040), (0.0125, 0.0140)]
pontet = piece("Pontet", lambda bm: bm_prisme(bm, PONTET_EXT, -0.0046, 0.0046), "Corps_Carcasse", ["Graphite"],
               biseau=0.0009, segs=1, angle=30)
couper(pontet, lambda bm: bm_prisme(bm, PONTET_INT, -0.01, 0.01))

# hausse fixe à cran carré (face arrière = ligne de visée), en coin
ZH = TOP - 0.0005
HAUSSE_AR = [(-0.0072, ZH), (0.0072, ZH), (0.0072, 0.0952), (0.0060, 0.0972), (0.0019, 0.0972),
             (0.0019, Z_CRAN), (-0.0019, Z_CRAN), (-0.0019, 0.0972), (-0.0060, 0.0972), (-0.0072, 0.0952)]
HAUSSE_AV = [(-0.0072, ZH), (0.0072, ZH), (0.0072, 0.0890), (0.0060, 0.0902), (0.0019, 0.0902),
             (0.0019, 0.0872), (-0.0019, 0.0872), (-0.0019, 0.0902), (-0.0060, 0.0902), (-0.0072, 0.0890)]
piece("Hausse", lambda bm: bm_loft(bm, [[(x, Y_VISEE, z) for x, z in HAUSSE_AR], [(x, 0.0030, z) for x, z in HAUSSE_AV]]),
      "Corps_Carcasse", ["Graphite"], biseau=0.0004, segs=1, angle=30)
piece("Hausse_Points", lambda bm: [bm_boite(bm, (sx * 0.0041 - 0.0009, Y_VISEE - 0.0003, Z_POINTS - 0.0009),
                                            (sx * 0.0041 + 0.0009, Y_VISEE + 0.0003, Z_POINTS + 0.0009)) for sx in (1, -1)],
      "Corps_Carcasse", ["Sable"], lisse=False)

# loquet du barillet (flanc gauche, celui que voit la caméra) en acier nu, 4 stries
piece("Loquet", lambda bm: bm_prisme(bm, [(0.0085, 0.0445), (0.0230, 0.0445), (0.0252, 0.0480), (0.0230, 0.0515),
                                          (0.0085, 0.0515)], DEMI - 0.0008, DEMI + 0.0026),
      "Corps_Carcasse", ["Acier"], biseau=0.0004, segs=1, angle=30)
piece("Loquet_Stries", lambda bm: [bm_boite(bm, (DEMI + 0.0024, y, 0.0456), (DEMI + 0.0031, y + 0.0011, 0.0504))
                                   for y in (0.0118, 0.0146, 0.0174, 0.0202)],
      "Corps_Carcasse", ["Acier"], lisse=False)
piece("Vis_Carcasse", lambda bm: [bm_vis(bm, sx, DEMI, y, z) for sx in (1, -1) for (y, z) in ((0.0400, 0.0560), (-0.0350, 0.0160))],
      "Corps_Carcasse", ["Acier"], lisse=False)

# =================================================================== 2) CANON (Corps_Canon)
manchon = piece("Manchon", lambda bm: bm_loft(bm, [
    sec8(-0.0630, DEMI_M, ZM_BAS, ZM_HAUT, 0.0035, CT_M),
    sec8(-0.2255, DEMI_M, ZM_BAS, ZM_HAUT, 0.0035, CT_M),
    sec8(Y_BOUCHE, 0.0068, 0.0532, 0.0715, 0.0030, 0.0042)]),                 # bouche à pans coupés
    "Corps_Canon", ["Graphite"], biseau=0.0006, segs=1, angle=25)
couper(manchon, lambda bm: (
    bm_cyl(bm, 0.0043, Y_BOUCHE - 0.005, Y_BOUCHE + 0.040, (0.0, ZB), seg=16, axe="Y"),               # âme
    bm_cyl(bm, 0.0056, Y_BOUCHE - 0.001, Y_BOUCHE + 0.0012, (0.0, ZB), seg=16, axe="Y", r2=0.0043),     # couronne
    [bm_prisme(bm, [(-0.0720, 0.0578), (-0.1920, 0.0578), (-0.1855, 0.0718), (-0.0785, 0.0718)],
               *sorted((sx * (DEMI_M - 0.0008), sx * 0.02))) for sx in (1, -1)],                      # dégagements fraisés
))

RAIL_Y0, PAS_RAIL, N_DENTS = -0.0800, 0.0100, 7
Z_RAIL = 0.0810                # haut de la semelle du rail ; dents jusqu'à 0,0845 (bien sous la ligne de mire)
DENT = [(-0.0062, Z_RAIL), (0.0062, Z_RAIL), (0.0074, Z_RAIL + 0.0011), (0.0074, Z_RAIL + 0.0029),
        (0.0068, Z_RAIL + 0.0035), (-0.0068, Z_RAIL + 0.0035), (-0.0074, Z_RAIL + 0.0029), (-0.0074, Z_RAIL + 0.0011)]


def _rail(bm):
    y_fin = RAIL_Y0 - (N_DENTS - 1) * PAS_RAIL - 0.0052
    bm_prisme(bm, [(-0.0056, ZM_HAUT - 0.0005), (0.0056, ZM_HAUT - 0.0005), (0.0056, Z_RAIL + 0.0002),
                   (-0.0056, Z_RAIL + 0.0002)], y_fin - 0.0010, RAIL_Y0 + 0.0010, axe="Y")
    for i in range(N_DENTS):
        y0 = RAIL_Y0 - i * PAS_RAIL
        bm_prisme(bm, DENT, y0 - 0.0052, y0, axe="Y")


piece("Rail", _rail, "Corps_Canon", ["SableRail"], angle_lisse=30)   # rail FDE : le sable se lit aussi en vue FPS

GUIDON_S = [(-0.0055, ZM_HAUT - 0.0005), (0.0055, ZM_HAUT - 0.0005), (0.0055, 0.0828), (0.0036, 0.0846),
            (-0.0036, 0.0846), (-0.0055, 0.0828)]
piece("Guidon_Base", lambda bm: bm_loft(bm, [
    [(x, -0.2040, z) for x, z in GUIDON_S], [(x, -0.2200, z) for x, z in GUIDON_S],
    [(x, -0.2238, z if z < ZM_HAUT else ZM_HAUT + (z - ZM_HAUT) * 0.25) for x, z in GUIDON_S]]),
    "Corps_Canon", ["Graphite"], biseau=0.0004, segs=1, angle=30)
piece("Guidon_Lame", lambda bm: bm_prisme(bm, [(-0.2075, 0.0840), (-0.2075, Z_GUIDON), (-0.2190, Z_GUIDON),
                                               (-0.2212, 0.0915), (-0.2212, 0.0840)], -0.0015, 0.0015),
      "Corps_Canon", ["Graphite"], biseau=0.0003, segs=1, angle=30)
piece("Guidon_Point", lambda bm: bm_boite(bm, (-0.0011, -0.2075, Z_POINTS - 0.0009), (0.0011, -0.2071, Z_POINTS + 0.0009)),
      "Corps_Canon", ["Sable"], lisse=False)
canon_ar = piece("Canon_Arriere", lambda bm: bm_cyl(bm, 0.0060, -0.0505, -0.0423, (0.0, ZB), seg=16, axe="Y"),
                 "Corps_Canon", ["Acier"], biseau=0.0003, segs=1, angle=40)
couper(canon_ar, lambda bm: bm_cyl(bm, 0.0043, -0.0440, -0.0400, (0.0, ZB), seg=12, axe="Y"))

# =================================================================== 3) CROSSE (Corps_Crosse) : polymère + panneaux sable
CROSSE = [(0.0095, 0.0095), (0.0170, -0.0110), (0.0235, -0.0195), (0.0215, -0.0300), (0.0275, -0.0440),
          (0.0300, -0.0500), (0.0285, -0.0610), (0.0330, -0.0720), (0.0355, -0.0790), (0.0345, -0.0900),
          (0.0360, -0.1030), (0.0420, -0.1120), (0.0680, -0.1120), (0.0800, -0.1060), (0.0780, -0.0920),
          (0.0700, -0.0480), (0.0600, -0.0060), (0.0525, 0.0220), (0.0465, 0.0370), (0.0400, 0.0380),
          (0.0300, 0.0190)]
# le panneau monte jusqu'au haut de la crosse (seule partie visible au-dessus de la main en vue FPS)
PANNEAU = [(0.0270, -0.0120), (0.0420, -0.0970), (0.0450, -0.1040), (0.0680, -0.1040), (0.0740, -0.0960),
           (0.0660, -0.0500), (0.0565, -0.0090), (0.0500, 0.0150), (0.0455, 0.0285), (0.0405, 0.0300),
           (0.0330, 0.0160), (0.0250, 0.0050)]
piece("Crosse", lambda bm: bm_prisme(bm, CROSSE, -0.0160, 0.0160), "Corps_Crosse", ["Polymere"],
      biseau=0.0026, segs=1, angle=26)
for sx in (1, -1):
    a, b = sorted((sx * 0.0148, sx * 0.0182))
    piece("Panneau", lambda bm, a=a, b=b: bm_prisme(bm, PANNEAU, a, b), "Corps_Crosse", ["Sable"],
          biseau=0.0007, segs=1, angle=30)
piece("Vis_Crosse", lambda bm: [bm_vis(bm, sx, 0.0182, y, z) for sx in (1, -1) for (y, z) in ((0.0425, 0.0130), (0.0580, -0.0880))],
      "Corps_Crosse", ["Acier"], lisse=False)

# =================================================================== 4) BARILLET : cannelures anguleuses ouvertes à l'avant
def section_barillet(y, cannele):
    pts = []
    for k in range(6):
        f = 30 + 60 * k                       # cannelure entre deux chambres
        rf = R_FL if cannele else R_CYL
        for a, r in ((f - 13, R_CYL), (f - 6, rf), (f + 6, rf), (f + 13, R_CYL),
                     (f + 21.5, R_CYL), (f + 30, R_CYL), (f + 38.5, R_CYL)):
            x, z = trig(a, r)
            pts.append((x, y, z))
    return pts


def _barillet(bm):
    bm_loft(bm, [section_barillet(CY1, False), section_barillet(CY1 - 0.0115, False),
                 section_barillet(CY1 - 0.0140, True), section_barillet(CY0, True)])
    for f in bm.faces:   # flancs et fonds des cannelures : acier nu (usinés après le revêtement)
        if len(f.verts) == 4 and any(math.hypot(v.co.x, v.co.z - ZC) < R_CYL - 1e-5 for v in f.verts):
            f.material_index = 1


def _encoche(bm, a_deg):
    M = Matrix.Translation((0.0, 0.0, ZC)) @ Matrix.Rotation(math.radians(a_deg), 4, "Y")
    bm_boite(bm, (-0.0012, CY1 - 0.0078, R_CYL - 0.0011), (0.0012, CY1 - 0.0042, R_CYL + 0.003), xform=M)


bar = piece("Barillet", _barillet, "Barillet", ["Graphite", "Acier"], biseau=0.0005, segs=1, angle=30)
couper(bar, lambda bm: [bm_cyl(bm, R_CH, CY0 - 0.003, CY1 + 0.003, trig(60 * k, OFF_CH), seg=16, axe="Y")
                        for k in range(6)])
couper(bar, lambda bm: [_encoche(bm, 30 + 60 * k) for k in range(6)], idx=1)


def _tige(bm):   # tige d'éjection coaxiale + tête octogonale
    bm_cyl(bm, 0.0027, -0.0800, CY0 + 0.002, (0.0, ZC), seg=12, axe="Y")
    bm_cyl(bm, 0.0032, -0.0862, -0.0795, (0.0, ZC), seg=8, axe="Y", rot=math.radians(22.5))


def _etoile(bm):  # étoile d'éjection à l'arrière (creux face aux chambres)
    pts = [trig(30 * i, 0.0076 if i % 2 == 0 else 0.0112) for i in range(12)]
    bm_prisme(bm, pts, CY1 - 0.0003, CY1 + 0.0005, axe="Y")
    bm_cyl(bm, 0.0030, CY1 + 0.0004, CY1 + 0.0009, (0.0, ZC), seg=12, axe="Y")


piece("Barillet_Tige", _tige, "Barillet", ["Acier"], biseau=0.0003, segs=1, angle=30)
piece("Barillet_Etoile", _etoile, "Barillet", ["Acier"], biseau=0.0002, segs=1, angle=30)

piece("Culots", lambda bm: [bm_cyl(bm, 0.0050, CY1 - 0.0006, CY1 + 0.0007, trig(60 * k, OFF_CH), seg=12, axe="Y")
                            for k in range(6)], "Barillet_Cartouches", ["Laiton"], biseau=0.0002, segs=1, angle=40)
piece("Amorces", lambda bm: [bm_cyl(bm, 0.0017, CY1 + 0.0005, CY1 + 0.0010, trig(60 * k, OFF_CH), seg=8, axe="Y")
                             for k in range(6)], "Barillet_Cartouches", ["Amorce"], lisse=False)
piece("Balles", lambda bm: [bm_cyl(bm, 0.0016, CY0 + 0.0028, CY0 + 0.0080, trig(60 * k, OFF_CH), seg=10, axe="Y", r2=0.0042)
                            for k in range(6)], "Barillet_Cartouches", ["Cuivre"], angle_lisse=50)


# =================================================================== 5) GRUE (bras anguleux devant le barillet)
def _grue(bm):
    p, c = (AXE_GRUE.x, AXE_GRUE.z), (0.0, ZC)
    pts = [(p[0] + 0.0036 * math.cos(math.radians(22.5 + 45 * k)), p[1] + 0.0036 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    pts += [(c[0] + 0.0046 * math.cos(math.radians(22.5 + 45 * k)), c[1] + 0.0046 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    bm_prisme(bm, enveloppe(pts), -0.0472, -0.0428, axe="Y")
    bm_cyl(bm, 0.0028, -0.0515, -0.0470, (AXE_GRUE.x, AXE_GRUE.z), seg=10, axe="Y")


piece("Grue", _grue, "Grue", ["Graphite"], biseau=0.0004, segs=1, angle=30)

# =================================================================== 6) CHIEN AJOURÉ (modelé abattu) + DÉTENTE
CHIEN = [(0.0105, 0.0480), (0.0105, 0.0690), (0.0150, 0.0745), (0.0300, 0.0815), (0.0440, 0.0880), (0.0520, 0.0905),
         (0.0565, 0.0880), (0.0545, 0.0835), (0.0430, 0.0780), (0.0340, 0.0700), (0.0300, 0.0580), (0.0290, 0.0440),
         (0.0255, 0.0350), (0.0170, 0.0340), (0.0125, 0.0390)]
FENETRE_CHIEN = [(0.03662, 0.08194), (0.0388, 0.07722), (0.02338, 0.07006), (0.0212, 0.07478)]
chien = piece("Chien", lambda bm: bm_prisme(bm, CHIEN, -0.0045, 0.0045), "Chien", ["Acier"], biseau=0.0005, segs=1, angle=30)
couper(chien, lambda bm: bm_prisme(bm, FENETRE_CHIEN, -0.01, 0.01))


def _z_crete(y):
    pts = [(0.0300, 0.0815), (0.0440, 0.0880), (0.0520, 0.0905)]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if y0 <= y <= y1:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return pts[-1][1]


piece("Chien_Stries", lambda bm: [bm_prisme(bm, [(y - 0.0009, _z_crete(y - 0.0009) - 0.0004), (y + 0.0009, _z_crete(y + 0.0009) - 0.0004),
                                                 (y + 0.0002, _z_crete(y) + 0.0008)], -0.0041, 0.0041)
                                  for y in (0.0400, 0.0434, 0.0468, 0.0502)], "Chien", ["Acier"], lisse=False)

DETENTE = [(-0.0110, 0.0185), (-0.0118, 0.0040), (-0.0126, -0.0080), (-0.0130, -0.0165), (-0.0112, -0.0188),
           (-0.0088, -0.0180), (-0.0072, -0.0060), (-0.0052, 0.0060), (-0.0040, 0.0185)]
piece("Detente", lambda bm: bm_prisme(bm, DETENTE, -0.0031, 0.0031), "Detente", ["Acier"], biseau=0.0005, segs=1, angle=30)


# =================================================================== FIGER : booléens -> biseau -> normales -> triangles -> joindre
def ctx(**kw):
    base = dict(scene=SCENE, view_layer=SCENE.view_layers[0])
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
    bpy.context.view_layer.update()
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

# =================================================================== REPÈRES (lus par le serveur)
B["marqueur"]("Prise", tuple(PRISE))
B["marqueur"]("Haut", (0.0, PRISE.y, 0.106))
B["marqueur"]("Bout", (0.0, Y_BOUCHE, ZB))
B["marqueur"]("Centre", (0.0, YC, ZC))
B["marqueur"]("Visee", (0.0, Y_VISEE, VISEE_Z))
B["marqueur"]("AxeChien", tuple(AXE_CHIEN))
B["marqueur"]("AxeDetente", tuple(AXE_DET))
B["marqueur"]("AxeGrue", tuple(AXE_GRUE))


# =================================================================== CONTRÔLES
def texte_controle(objs, err):
    t = B["compter"](objs, afficher=False)
    lignes = ["Sheriff « %s » — triangles par pièce (B[\"compter\"])" % ID]
    for b, n in sorted(t.items(), key=lambda kv: -kv[1]):
        lignes.append("   %-24s %6d" % (b, n))
    lignes.append("   %-24s %6d  (budget %d-%d)" % ("TOTAL", sum(t.values()), B["BUDGET"][0], B["BUDGET"][1]))
    lignes.append("")
    lignes.append("B[\"verifier\"] : VERIFICATION : %d erreur(s), %d triangles" % (len(err), sum(t.values())))
    for e in err:
        lignes.append("  - " + e)
    return "\n".join(lignes) + "\n"


objs = B["objets"]()
ERR = B["verifier"](objs)
B["compter"](objs)


# =================================================================== APERÇU RAPIDE (Workbench, mise au point)
def apercu(dossier):
    os.makedirs(dossier, exist_ok=True)
    s = SCENE
    s.render.engine = "BLENDER_WORKBENCH"
    sh = s.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_object_outline = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1600, 900, 100
    w = bpy.data.worlds.new("TAC_Apercu")
    w.color = (0.30, 0.31, 0.33)
    ancien = s.world
    s.world = w
    cd = bpy.data.cameras.new("TAC_Cam_Apercu")
    cd.type = "ORTHO"
    cd.clip_start = 0.001
    co = bpy.data.objects.new("TAC_Cam_Apercu", cd)
    COLL.objects.link(co)
    s.camera = co
    centre = Vector((0.0, -0.075, -0.005))
    vues = [("profil_gauche", (1, 0, 0), 0.36, {}), ("profil_droit", (-1, 0, 0), 0.36, {}),
            ("dessus", (0, 0.0001, 1), 0.36, {}), ("avant", (0, -1, 0.0), 0.16, {}), ("arriere", (0, 1, 0.08), 0.16, {}),
            ("jeu34", (0.55, 0.9, 0.5), 0.32, {}), ("avant34", (1, -0.85, 0.35), 0.34, {}),
            ("ouvert_avant", (0.1, -1, 0.1), 0.18, dict(chien=0.42, ouverture=math.radians(80))),
            ("ouvert_dessus", (0.0, 0.0001, 1), 0.30, dict(chien=0.42, ouverture=math.radians(80))),
            ("tir_profil", (1, 0, 0), 0.20, dict(chien=0.0, detente=0.45)),
            ("arme_profil", (1, 0, 0), 0.20, dict(chien=0.42))]
    ob = B["objets"]()
    for nom, d, ech, pose in vues:
        remettre = B["poser"](ob, **pose) if pose else None
        dv = Vector(d).normalized()
        c = centre if ech > 0.3 else Vector((0.0, 0.0, 0.04))
        co.location = c + dv * 0.8
        co.rotation_euler = (-dv).to_track_quat("-Z", "Y").to_euler()
        cd.ortho_scale = ech
        s.render.filepath = os.path.join(dossier, "apercu_%s.png" % nom)
        bpy.ops.render.render(write_still=True)
        if remettre:
            remettre()
    s.world = ancien
    bpy.data.objects.remove(co, do_unlink=True)
    bpy.data.worlds.remove(w)
    print("APERCU ->", dossier)


if EN_DIRECT:
    B["montrer"]()
    print("Aperçu en direct construit dans la scène Skin_Tactical (%d erreur(s))." % len(ERR))
else:
    if etape("apercu") and ETAPES != "tout":
        apercu(APERCU)
    if ETAPES == "apercu":
        pass
    elif etape("bake"):
        B["uv_atlas"](objs)
        ERR = B["verifier"](objs, uv=True)
        with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
            f.write(texte_controle(objs, ERR))
        B["cuire_atlas"](objs, D, ID)
        B["appliquer_cuit"](objs, D, ID)
        if etape("jeu"):
            B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu.png"))
            B["rendu_jeu"](objs, os.path.join(REN, "vue_ads.png"), mode="ads")
            B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu_sombre.png"), ciel=(0.16, 0.18, 0.24), soleil=1.6)
        if etape("meca"):
            B["rendu_planche_mecanique"](objs, REN)
        if etape("vitrine"):
            B["rendu_vitrine"](objs, REN)
        if etape("fbx"):
            B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
            fiche = {
                "id": ID, "nom": "Tactical", "prix": 1000, "niveau": 5, "famille": "Tactical", "profil": "Basique",
                "finisher": "Ragdoll", "modele": "SheriffMesh_Tactical",
                "corps": list(GRAPHITE), "matCorps": "SmoothPlastic",
                "crosse": list(SABLE), "matCrosse": "SmoothPlastic",
                "detail": list(SABLE), "accent": list(SABLE),
                "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                             "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png"},
            }
            with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
                json.dump(fiche, f, ensure_ascii=False, indent=2)
    print("FIN build_tactical (%d erreur(s))" % len(ERR))
