"""
SIX SHOTS — skin de base « Ironclad » du Sheriff (2026-12-10). Contrat : docs/skins_basiques/CONTRAT_MODELE.md

Le poids lourd du lot : revolver INOX satiné massif.
  - canon épais à flancs plats avec SOUS-GARDE PLEINE sur toute sa longueur (passage ouvert à gauche pour la tige),
  - BANDE VENTILÉE sur le dessus, guidon Patridge (insert rouge) et HAUSSE RÉGLABLE carrée noircie,
  - gros barillet cannelé (6 coups), grue, tige d'éjection coaxiale,
  - grosse crosse CAOUTCHOUC NOIR à empreintes de doigts (3 creux), chien et détente noircis.

Lancer :
  en direct (MCP Blender du user) : exec de ce fichier -> scène « Skin_Ironclad » (aperçu, mode Matériau)
  headless : "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P build_ironclad.py [-- apercu]
     sans argument : UV + bake 4 cartes + rendus de contrôle + vitrine + FBX + fiche.json + triangles.txt
     -- apercu      : construction + contrôles + rendus rapides (matériaux procéduraux) dans rendus/apercu/

Convention : mètres, X = flanc GAUCHE vu en jeu (le barillet sort de ce côté), -Y = avant (canon), Z = haut.
"""
import bpy
import bmesh
import io
import json
import math
import os
import sys
import contextlib
from mathutils import Vector, Matrix
from mathutils.geometry import convex_hull_2d

P = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)
ID = "Ironclad"
D = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\Ironclad"
EN_DIRECT = B["EN_DIRECT"]
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
APERCU = "apercu" in ARGS

COLL = B["preparer"](ID)
srgb = B["srgb"]

# ================================================================== COTES (mètres) — repères du contrat
ZB = 0.060                     # axe du canon (bouche)
ZC = 0.0465                    # axe du barillet (13,5 mm sous l'axe du canon)
YC = -0.0185
R_CYL = 0.0218                 # gros barillet (Ø 43,6 mm)
CY0, CY1 = -0.0423, 0.0053     # avant / arrière du barillet (47,6 mm)
OFF_CH, R_CH = 0.0135, 0.0046  # cercle des chambres, rayon d'une chambre
DEMI = 0.0145                  # demi-largeur de la carcasse (massive)
TOP = 0.0810                   # dessus du pont
Z_FEN_H, Z_FEN_B = 0.0700, 0.0210      # fenêtre du barillet (haut / bas)
Y_FEN_AV, Y_FEN_AR = -0.0433, 0.0068   # fenêtre du barillet (avant / arrière)
Y_AV = -0.0525                 # face avant de la carcasse (le canon commence ici)
Y_BOUCHE = -0.2350
HW_CANON = 0.0105              # demi-largeur du canon (flancs plats)
Z_CANON_H = 0.0705             # dessus du canon (pied de la bande ventilée)
Z_LUG_B = 0.0300               # dessous de la sous-garde pleine
Z_BANDE = 0.0805               # dessus de la bande ventilée
Z_BANDE_SOUS = 0.0778          # dessous de la plaque de la bande (haut des fenêtres)
VISEE_Z = 0.0942               # ligne de mire (Marqueur_Visee)
# vue ADS : un guidon pile à la hauteur de la caméra est vu par la tranche et disparaît -> fond du cran 1,7 mm
# plus bas, sommet du guidon 0,6 mm plus haut (la pointe du guidon se voit au centre, dans le cran)
Z_CRAN = 0.0925                # fond du cran de mire
Z_GUIDON = 0.0948              # sommet du guidon
Y_HAUSSE_AR = 0.0285           # face arrière de la hausse
AXE_CHIEN = (0.021, 0.041)     # (y, z)
AXE_DET = (-0.0075, 0.0115)    # (y, z)
AXE_GRUE = (0.007, ZC - 0.026)  # (x, z) : sous le barillet, côté flanc gauche
Y_GRUE = -0.050
PRISE = (0.0, 0.028, -0.014)
Y_TIGE_AV = -0.0905            # bout de la tête de la tige d'éjection
Y_CANAL_AV = -0.0935           # fond du canal de la tige dans la sous-garde

# ================================================================== MATÉRIAUX (un seul Principled par matériau)
def _sock(n, l, v):
    return v


def coords(n, l, echelle=(1.0, 1.0, 1.0)):
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = echelle
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def bruit(n, l, vec, echelle, detail=6.0, rugo=0.55):
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = echelle
    nz.inputs["Detail"].default_value = detail
    try:
        nz.inputs["Roughness"].default_value = rugo
    except Exception:
        pass
    l.new(vec, nz.inputs["Vector"])
    return nz.outputs["Fac"]


def plage(n, l, src, a, b, c, d):
    mr = n.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs["From Min"].default_value = a
    mr.inputs["From Max"].default_value = b
    mr.inputs["To Min"].default_value = c
    mr.inputs["To Max"].default_value = d
    l.new(src, mr.inputs["Value"])
    return mr.outputs["Result"]


def op(n, l, t, a, b=None):
    x = n.new("ShaderNodeMath")
    x.operation = t
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            x.inputs[i].default_value = float(v)
        else:
            l.new(v, x.inputs[i])
    return x.outputs[0]


def vmul(n, l, vec, s):
    """vecteur (tuple RGBA linéaire ou socket) x scalaire (float ou socket)."""
    x = n.new("ShaderNodeVectorMath")
    x.operation = "SCALE"
    if isinstance(vec, tuple):
        x.inputs[0].default_value = vec[:3]
    else:
        l.new(vec, x.inputs[0])
    if isinstance(s, (int, float)):
        x.inputs["Scale"].default_value = float(s)
    else:
        l.new(s, x.inputs["Scale"])
    return x.outputs["Vector"]


def vadd(n, l, a, b):
    x = n.new("ShaderNodeVectorMath")
    x.operation = "ADD"
    l.new(a, x.inputs[0])
    l.new(b, x.inputs[1])
    return x.outputs["Vector"]


def melange(n, l, c1, c2, fac):
    """c1 * (1 - fac) + c2 * fac (couleurs RGBA linéaires constantes)."""
    inv = op(n, l, "SUBTRACT", 1.0, fac)
    return vadd(n, l, vmul(n, l, c1, inv), vmul(n, l, c2, fac))


def aretes(n, l, rayon=0.0012):
    """Masque d'usure des arêtes vives : 1 - normale arrondie (nœud Bevel de Cycles) . normale -> 0 à plat, 1 sur l'arête."""
    bv = n.new("ShaderNodeBevel")
    bv.samples = 8
    bv.inputs["Radius"].default_value = rayon
    geo = n.new("ShaderNodeNewGeometry")
    dp = n.new("ShaderNodeVectorMath")
    dp.operation = "DOT_PRODUCT"
    l.new(bv.outputs["Normal"], dp.inputs[0])
    l.new(geo.outputs["Normal"], dp.inputs[1])
    return plage(n, l, dp.outputs["Value"], 0.995, 0.93, 0.0, 1.0)


def occlusion(n, l, distance=0.005, mini=0.72):
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.samples = 8
    ao.inputs["Distance"].default_value = distance
    return plage(n, l, ao.outputs["AO"], 0.30, 1.0, mini, 1.0)


def relief(n, l, b, hauteur, force, distance):
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = force
    bp.inputs["Distance"].default_value = distance
    l.new(hauteur, bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return bp


def m_inox(nom="IRC_Inox", rgb=(172, 175, 180), rugo=(0.38, 0.46)):
    """Inox satiné brossé dans la longueur du canon (axe Y), arêtes un peu plus claires et plus lisses, creux assombris."""
    m, n, l, b = B["nouveau_mat"](nom)
    base = srgb(rgb)
    v = coords(n, l, (900.0, 12.0, 900.0))
    br = bruit(n, l, v, 1.4, 8.0, 0.6)
    e = aretes(n, l, 0.0012)
    ao = occlusion(n, l, 0.006, 0.70)
    f = op(n, l, "MULTIPLY", plage(n, l, br, 0.3, 0.7, 0.955, 1.045), ao)
    f = op(n, l, "ADD", f, op(n, l, "MULTIPLY", e, 0.10))
    l.new(vmul(n, l, base, f), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    r = op(n, l, "SUBTRACT", plage(n, l, br, 0.3, 0.7, rugo[0], rugo[1]), op(n, l, "MULTIPLY", e, 0.07))
    l.new(r, b.inputs["Roughness"])
    relief(n, l, b, br, 0.08, 0.0002)
    return m


def m_inox_strie(nom="IRC_InoxStrie"):
    """Dessus de la bande ventilée et canal de visée : inox mat strié en travers (anti-reflet)."""
    m, n, l, b = B["nouveau_mat"](nom)
    tc = n.new("ShaderNodeTexCoord")
    sp = n.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["Object"], sp.inputs["Vector"])
    s = op(n, l, "FRACT", op(n, l, "MULTIPLY", sp.outputs["Y"], 1.0 / 0.0011))
    t = op(n, l, "MULTIPLY", op(n, l, "ABSOLUTE", op(n, l, "SUBTRACT", s, 0.5)), 2.0)
    ao = occlusion(n, l, 0.004, 0.75)
    f = op(n, l, "MULTIPLY", plage(n, l, t, 0.0, 1.0, 0.80, 1.0), ao)
    l.new(vmul(n, l, srgb((150, 153, 158)), f), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.56
    relief(n, l, b, t, 0.45, 0.0003)
    return m


def m_noirci(nom="IRC_Noirci", quadrille=False):
    """Pièces noircies (chien, détente, hausse, vis) : noir NON métallique lisible (>= 56/255), rugueux,
    arêtes usées jusqu'à l'acier. quadrille=True : crête du chien quadrillée."""
    m, n, l, b = B["nouveau_mat"](nom)
    v = coords(n, l)
    nz = bruit(n, l, v, 3200.0, 3.0, 0.5)
    e = aretes(n, l, 0.0010)
    ew = op(n, l, "MULTIPLY", e, 0.55)
    ao = occlusion(n, l, 0.004, 0.78)
    noir = srgb((58, 60, 64))
    nu = srgb((132, 134, 138))
    c = melange(n, l, noir, nu, ew)
    l.new(vmul(n, l, c, ao), b.inputs["Base Color"])
    l.new(plage(n, l, ew, 0.0, 0.55, 0.12, 0.65), b.inputs["Metallic"])
    rg = op(n, l, "SUBTRACT", plage(n, l, nz, 0.3, 0.7, 0.52, 0.62), op(n, l, "MULTIPLY", ew, 0.25))
    l.new(rg, b.inputs["Roughness"])
    if quadrille:
        tc = n.new("ShaderNodeTexCoord")
        sp = n.new("ShaderNodeSeparateXYZ")
        l.new(tc.outputs["Object"], sp.inputs["Vector"])
        k = 1.0 / 0.0011
        u = op(n, l, "MULTIPLY", sp.outputs["X"], k)
        w = op(n, l, "MULTIPLY", op(n, l, "SUBTRACT", sp.outputs["Y"], op(n, l, "MULTIPLY", sp.outputs["Z"], 0.6)), k)
        du = op(n, l, "ABSOLUTE", op(n, l, "SUBTRACT", op(n, l, "FRACT", u), 0.5))
        dv = op(n, l, "ABSOLUTE", op(n, l, "SUBTRACT", op(n, l, "FRACT", w), 0.5))
        h = op(n, l, "SUBTRACT", 0.5, op(n, l, "MAXIMUM", du, dv))
        relief(n, l, b, h, 0.7, 0.0003)
    else:
        relief(n, l, b, nz, 0.05, 0.0001)
    return m


def m_caoutchouc(nom="IRC_Caoutchouc"):
    """Caoutchouc noir moulé, grain piqué fin (lisible : base 50/255, rugosité ~0,8)."""
    m, n, l, b = B["nouveau_mat"](nom)
    v = coords(n, l)
    grain = bruit(n, l, v, 2600.0, 2.0, 0.5)
    large = bruit(n, l, v, 140.0, 3.0, 0.5)
    e = aretes(n, l, 0.0015)
    ao = occlusion(n, l, 0.008, 0.70)
    f = op(n, l, "MULTIPLY", plage(n, l, large, 0.3, 0.7, 0.95, 1.05), ao)
    f = op(n, l, "ADD", f, op(n, l, "MULTIPLY", e, 0.12))
    l.new(vmul(n, l, srgb((50, 50, 53)), f), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.0
    r = op(n, l, "SUBTRACT", plage(n, l, grain, 0.3, 0.7, 0.74, 0.86), op(n, l, "MULTIPLY", e, 0.10))
    l.new(r, b.inputs["Roughness"])
    relief(n, l, b, grain, 0.40, 0.0004)
    return m


def m_metal_uni(nom, rgb, rugo, var=0.04, metal=1.0):
    m, n, l, b = B["nouveau_mat"](nom)
    v = coords(n, l)
    nz = bruit(n, l, v, 900.0, 4.0, 0.5)
    ao = occlusion(n, l, 0.004, 0.75)
    l.new(vmul(n, l, srgb(rgb), ao), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = metal
    l.new(plage(n, l, nz, 0.3, 0.7, rugo - var, rugo + var), b.inputs["Roughness"])
    return m


MAT = {
    "Inox": m_inox(),
    "InoxStrie": m_inox_strie(),
    "Noirci": m_noirci(),
    "Quadrille": m_noirci("IRC_Quadrille", quadrille=True),
    "Caoutchouc": m_caoutchouc(),
    "Laiton": m_metal_uni("IRC_Laiton", (200, 160, 84), 0.35),
    "Amorce": m_metal_uni("IRC_Amorce", (196, 192, 182), 0.33),
    "Balle": m_metal_uni("IRC_Balle", (186, 114, 72), 0.40),
    "Insert": m_metal_uni("IRC_Insert", (232, 66, 30), 0.42, 0.03, 0.0),
    "Ame": m_metal_uni("IRC_Ame", (48, 48, 50), 0.55, 0.03, 0.5),
}

# ================================================================== OUTILS GÉOMÉTRIE (bmesh)
PIECES = []      # (objet de construction, groupe final, réglages)
COUPEURS = []


def obj_bm(nom, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    COLL.objects.link(o)
    return o


def bm_prisme(bm, pts, a0, a1, axe="X"):
    """Profil 2D extrudé. axe X : pts = (y, z) ; axe Y : pts = (x, z) ; axe Z : pts = (x, y)."""
    if a0 > a1:
        a0, a1 = a1, a0

    def Pt(u, v, w):
        if axe == "X":
            return Vector((w, u, v))
        if axe == "Y":
            return Vector((u, w, v))
        return Vector((u, v, w))
    vs0 = [bm.verts.new(Pt(u, v, a0)) for (u, v) in pts]
    vs1 = [bm.verts.new(Pt(u, v, a1)) for (u, v) in pts]
    bm.faces.new(vs0)
    bm.faces.new(list(reversed(vs1)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))
    return vs0 + vs1


def bm_boite(bm, mini, maxi, xform=None):
    c = [(mini[i] + maxi[i]) / 2.0 for i in range(3)]
    t = [abs(maxi[i] - mini[i]) for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))
        v.co = (xform @ co) if xform else co
    return r["verts"]


def bm_cyl(bm, r, a0, a1, c2, seg=16, axe="Y", r2=None, rot=0.0):
    """Cylindre (ou tronc de cône) de a0 à a1 le long de l'axe ; c2 = centre dans le plan perpendiculaire
    (axe Y : (x, z) ; axe X : (y, z) ; axe Z : (x, y))."""
    if r2 is None:
        r2 = r
    if a1 < a0:
        a0, a1 = a1, a0
        r, r2 = r2, r
    L = a1 - a0
    mid = (a0 + a1) / 2.0
    if axe == "Y":
        M = Matrix.Translation((c2[0], mid, c2[1])) @ Matrix.Rotation(-math.pi / 2.0, 4, "X")
    elif axe == "X":
        M = Matrix.Translation((mid, c2[0], c2[1])) @ Matrix.Rotation(math.pi / 2.0, 4, "Y")
    else:
        M = Matrix.Translation((c2[0], c2[1], mid))
    M = M @ Matrix.Rotation(rot, 4, "Z")
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r2,
                                depth=L, matrix=M)
    return res["verts"]


def bm_tour(bm, profil, seg=24, centre=(0.0, ZC), dephase=0.0):
    """Pièce tournée autour d'un axe parallèle à Y : profil OUVERT [(y, r)] (r > 0 aux deux bouts), bouts bouchés."""
    cx, cz = centre
    anneaux = []
    for k in range(seg):
        t = 2.0 * math.pi * (k + dephase) / seg
        s, c = math.sin(t), math.cos(t)
        anneaux.append([bm.verts.new((cx + r * s, y, cz + r * c)) for (y, r) in profil])
    n = len(profil)
    for k in range(seg):
        A, Bk = anneaux[k], anneaux[(k + 1) % seg]
        for i in range(n - 1):
            bm.faces.new((A[i], A[i + 1], Bk[i + 1], Bk[i]))
    bm.faces.new([anneaux[k][0] for k in range(seg)])
    bm.faces.new([anneaux[k][n - 1] for k in reversed(range(seg))])


def bm_tube(bm, r_in, r_out, y0, y1, centre, seg=20):
    """Anneau épais (tube) le long de Y."""
    if y0 > y1:
        y0, y1 = y1, y0

    def cercle(r, y):
        return [bm.verts.new((centre[0] + r * math.sin(2 * math.pi * k / seg), y,
                              centre[1] + r * math.cos(2 * math.pi * k / seg))) for k in range(seg)]
    eo0, eo1, ei0, ei1 = cercle(r_out, y0), cercle(r_out, y1), cercle(r_in, y0), cercle(r_in, y1)
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new((eo0[k], eo0[j], eo1[j], eo1[k]))
        bm.faces.new((ei0[j], ei0[k], ei1[k], ei1[j]))
        bm.faces.new((eo0[j], eo0[k], ei0[k], ei0[j]))
        bm.faces.new((eo1[k], eo1[j], ei1[j], ei1[k]))


def bm_capsule(bm, r, y0, y1, centre_xz, seg=12, vseg=8):
    """Gélule le long de Y (cannelure du barillet) : demi-sphères aux deux bouts."""
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=seg, v_segments=vseg, radius=r)
    h = max(0.0, abs(y1 - y0) / 2.0 - r)
    ym = (y0 + y1) / 2.0
    for v in tmp.verts:
        x, y, z = v.co
        z += h if z > 0 else -h
        v.co = Vector((centre_xz[0] + x, ym + z, centre_xz[1] - y))
    me = bpy.data.meshes.new("tmp_capsule")
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def bm_loft(bm, anneaux, boucher=True):
    rings = [[bm.verts.new(Vector(p)) for p in a] for a in anneaux]
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if boucher:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])


def piece(nom, construire, groupe, mat, biseau=0.0, segs=1, angle=32, lisse=True, normales=True, apres=None,
          net=None):
    """Une sous-pièce : construite en bmesh, puis (au figeage) booléens -> biseau -> normales pondérées ->
    triangles, et fusionnée dans le groupe final (nom du contrat). net = angle (°) des arêtes vives d'une pièce
    lisse sans biseau (ombrage net sur les arêtes, lisse sur les cylindres)."""
    bm = bmesh.new()
    construire(bm)
    o = obj_bm(nom, bm)
    o.data.materials.append(MAT[mat])
    for p in o.data.polygons:
        p.use_smooth = lisse
    PIECES.append((o, groupe, dict(biseau=biseau, segs=segs, angle=angle, normales=normales, apres=apres, net=net)))
    if EN_DIRECT:
        B["montrer"]()
    return o


def couper(o, construire):
    """Booléen EXACT (différence) ; le coupeur reçoit le matériau de la cible (sinon slot vide au bake)."""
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
    COUPEURS.append(c)


def aretes_vives(me, angle_deg):
    """Marque « sharp » les arêtes dont l'angle dépasse angle_deg (pièce lisse sans normales personnalisées)."""
    try:
        me.set_sharp_from_angle(angle=math.radians(angle_deg))
        return
    except Exception:
        pass
    bm = bmesh.new()
    bm.from_mesh(me)
    for e in bm.edges:
        e.smooth = not (e.is_manifold and e.calc_face_angle(0.0) > math.radians(angle_deg))
    bm.to_mesh(me)
    bm.free()


def assigner(me, mat, cond):
    """Donne le matériau mat aux faces qui vérifient cond(centre, normale) (après figeage)."""
    me.materials.append(MAT[mat])
    idx = len(me.materials) - 1
    for p in me.polygons:
        if cond(p.center, p.normal):
            p.material_index = idx


def rot_y(angle_deg, autour):
    """Matrice de rotation autour d'un axe parallèle à Y passant par autour = (x, z)."""
    c = Vector((autour[0], 0.0, autour[1]))
    return Matrix.Translation(c) @ Matrix.Rotation(math.radians(angle_deg), 4, "Y") @ Matrix.Translation(-c)


def interp(ctrl, t):
    """Catmull-Rom sur des points de contrôle 2D régulièrement espacés en t (0..1)."""
    n = len(ctrl) - 1
    x = min(max(t, 0.0), 1.0) * n
    i = min(int(x), n - 1)
    u = x - i
    p0 = Vector(ctrl[max(i - 1, 0)])
    p1 = Vector(ctrl[i])
    p2 = Vector(ctrl[i + 1])
    p3 = Vector(ctrl[min(i + 2, n)])
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)


# ================================================================== 1) CARCASSE INOX (Corps_Carcasse)
CARCASSE = [
    (-0.0525, 0.0792), (-0.0512, 0.0810),             # avant du pont
    (0.0262, 0.0810),                                  # pont jusque sous la lame de la hausse
    (0.0300, 0.0772), (0.0335, 0.0690), (0.0365, 0.0640),   # chute franche derrière la hausse (le chien se voit)
    (0.0420, 0.0600), (0.0462, 0.0545), (0.0488, 0.0470), (0.0497, 0.0390), (0.0492, 0.0330),   # dos du chien
    (0.0462, 0.0290), (0.0192, 0.0047),               # appui de la crosse (diagonale sous le caoutchouc)
    (0.0100, 0.0042), (-0.0200, 0.0056), (-0.0440, 0.0080),   # dessous (dans le pontet)
    (-0.0520, 0.0098), (-0.0572, 0.0128), (-0.0603, 0.0172), (-0.0612, 0.0225), (-0.0600, 0.0268),
    (-0.0568, 0.0296),                                 # nez arrondi sous la sous-garde (pivot de la grue)
    (-0.0525, 0.0300),                                 # bas de la face avant
]
carcasse = piece("Carcasse", lambda bm: bm_prisme(bm, CARCASSE, -DEMI, DEMI), "Corps_Carcasse", "Inox",
                 biseau=0.0011, segs=1, angle=30,
                 apres=lambda me: assigner(me, "InoxStrie", lambda c, nn: nn.z > 0.9 and abs(c.x) < 0.0036
                                           and 0.0795 < c.z < 0.0803 and c.y < 0.0030))


def _carcasse_coupes(bm):
    # fenêtre du barillet (traversante)
    bm_boite(bm, (-0.04, Y_FEN_AV, Z_FEN_B), (0.04, Y_FEN_AR, Z_FEN_H))
    # dégagement chanfreiné de l'arête basse gauche de la fenêtre (le barillet ouvert passe dessus)
    cote = 0.0050 * math.sqrt(2)
    vs = bm_boite(bm, (DEMI - cote / 2, Y_FEN_AV, Z_FEN_B - cote / 2), (DEMI + cote / 2, Y_FEN_AR, Z_FEN_B + cote / 2))
    bmesh.ops.transform(bm, matrix=rot_y(45, (DEMI, Z_FEN_B)), verts=vs)
    # logement de la grue (flanc gauche +X, devant le barillet)
    bm_boite(bm, (-0.0060, -0.0482, 0.0150), (0.04, Y_FEN_AV + 0.0005, 0.0535))
    # passage de la tige d'éjection à travers la face avant (ouvert à gauche)
    bm_boite(bm, (-0.0045, -0.0545, 0.0412), (0.04, -0.0470, 0.0524))
    # alésage du pivot de grue
    bm_cyl(bm, 0.0037, -0.0590, -0.0470, AXE_GRUE, seg=12, axe="Y")
    # fente du chien : intérieure (le dos de la carcasse reste fermé sous la crête), ouverte sur le dessus
    # derrière la hausse
    bm_boite(bm, (-0.0040, 0.0100, 0.0280), (0.0040, 0.0460, 0.0745))
    bm_boite(bm, (-0.0040, 0.0200, 0.0550), (0.0040, 0.0700, 0.1100))
    # chanfreins des arêtes du pont (2,5 mm, comme ceux du canon)
    cote = 0.0025 * math.sqrt(2)
    for sx in (1, -1):
        vs = bm_boite(bm, (sx * DEMI - cote / 2, -0.0600, TOP - cote / 2), (sx * DEMI + cote / 2, 0.0300, TOP + cote / 2))
        bmesh.ops.transform(bm, matrix=rot_y(45, (sx * DEMI, TOP)), verts=vs)
    # fente de la détente (dans le dessous de la carcasse)
    bm_boite(bm, (-0.0036, -0.0170, -0.0050), (0.0036, 0.0045, 0.0185))
    # canal de visée strié sur le pont
    bm_boite(bm, (-0.0035, -0.0560, 0.0800), (0.0035, 0.0025, 0.0900))


couper(carcasse, _carcasse_coupes)

# pontet rond massif (inox)
PONTET = [(-0.0442, 0.0085), (-0.0464, 0.0000), (-0.0460, -0.0095), (-0.0428, -0.0192), (-0.0366, -0.0264),
          (-0.0272, -0.0310), (-0.0150, -0.0322), (-0.0028, -0.0311), (0.0072, -0.0273), (0.0136, -0.0203),
          (0.0166, -0.0110), (0.0176, -0.0010), (0.0176, 0.0060),
          (0.0097, 0.0060), (0.0097, -0.0030), (0.0084, -0.0118), (0.0047, -0.0186), (-0.0030, -0.0228),
          (-0.0150, -0.0238), (-0.0255, -0.0228), (-0.0316, -0.0190), (-0.0356, -0.0120), (-0.0368, -0.0030),
          (-0.0362, 0.0060)]
piece("Pontet", lambda bm: bm_prisme(bm, PONTET, -0.0060, 0.0060), "Corps_Carcasse", "Inox",
      biseau=0.0020, segs=2, angle=30)


# vis et goupilles noircies (8 côtés, sans biseau) ; le flanc droit (-X, peu visible) n'a que les axes
def _vis(bm):
    for sx in (1, -1):
        liste = [(AXE_CHIEN[0], AXE_CHIEN[1], 0.0021), (AXE_DET[0], AXE_DET[1], 0.0017)]
        if sx > 0:
            liste += [(0.0285, 0.0220, 0.0019), (-0.0360, 0.0130, 0.0018), (0.0405, 0.0545, 0.0017)]
        for (y, z, r) in liste:
            a, b2 = sorted((sx * (DEMI - 0.0004), sx * (DEMI + 0.0006)))
            bm_cyl(bm, r, a, b2, (y, z), seg=8, axe="X")


piece("Vis", _vis, "Corps_Carcasse", "Noirci", lisse=False, normales=False)

# loquet du barillet (flanc gauche, derrière le barillet), noirci
piece("Loquet", lambda bm: bm_prisme(bm, [(0.0102, 0.0455), (0.0245, 0.0455), (0.0266, 0.0490), (0.0245, 0.0525),
                                          (0.0102, 0.0525), (0.0090, 0.0490)], DEMI - 0.0006, DEMI + 0.0022),
      "Corps_Carcasse", "Noirci", biseau=0.0007, segs=1, angle=30)
for i in range(5):
    yy = 0.0128 + i * 0.0026
    piece("Loquet_Strie", lambda bm, yy=yy: bm_boite(bm, (DEMI + 0.0018, yy, 0.0462), (DEMI + 0.0027, yy + 0.0010, 0.0518)),
          "Corps_Carcasse", "Noirci", lisse=False, normales=False)

# hausse réglable carrée (noircie) : embase + lame à cran carré + vis d'élévation / de dérive
piece("Hausse_Embase", lambda bm: bm_prisme(bm, [(0.0020, 0.0800), (0.0072, 0.0868), (0.0240, 0.0868), (0.0240, 0.0800)],
                                            -0.0062, 0.0062), "Corps_Carcasse", "Noirci", biseau=0.0006, segs=1, angle=30)
hausse = piece("Hausse_Lame", lambda bm: bm_prisme(bm, [(0.0205, 0.0830), (0.0205, 0.0985), (Y_HAUSSE_AR, 0.0985),
                                                        (Y_HAUSSE_AR, 0.0830)], -0.0092, 0.0092),
               "Corps_Carcasse", "Noirci", biseau=0.0005, segs=1, angle=30)
couper(hausse, lambda bm: bm_boite(bm, (-0.0025, 0.0190, Z_CRAN), (0.0025, 0.0310, 0.1100)))
piece("Hausse_Vis", lambda bm: (bm_cyl(bm, 0.0018, 0.0862, 0.0880, (0.0, 0.0130), seg=8, axe="Z"),
                                bm_cyl(bm, 0.0015, 0.0090, 0.0107, (0.0245, 0.0905), seg=8, axe="X")),
      "Corps_Carcasse", "Noirci", lisse=False, normales=False)

# ================================================================== 2) CANON MASSIF + SOUS-GARDE PLEINE (Corps_Canon)
# section du canon (x, z) : dessus plat chanfreiné, FLANCS PLATS, sous-garde pleine chanfreinée dessous
SECTION_CANON = [(-0.0062, Z_CANON_H), (0.0062, Z_CANON_H), (HW_CANON, 0.0667), (HW_CANON, 0.0322),
                 (0.0083, Z_LUG_B), (-0.0083, Z_LUG_B), (-HW_CANON, 0.0322), (-HW_CANON, 0.0667)]
canon = piece("Canon", lambda bm: bm_prisme(bm, SECTION_CANON, Y_BOUCHE, Y_AV, axe="Y"), "Corps_Canon", "Inox",
              biseau=0.0008, segs=1, angle=30)


def _canon_coupes(bm):
    # avant de la sous-garde arrondi (quart d'ellipse vers la bouche)
    pts = [(-0.1960 - 0.0390 * math.sin(math.radians(a)), 0.0450 - 0.0160 * math.cos(math.radians(a)))
           for a in range(0, 91, 15)]
    pts += [(-0.2450, 0.0450), (-0.2450, 0.0200), (-0.1960, 0.0200)]
    bm_prisme(bm, pts, -0.02, 0.02)
    # âme et couronne de la bouche
    bm_cyl(bm, 0.0047, Y_BOUCHE - 0.002, Y_BOUCHE + 0.045, (0.0, ZB), seg=16)
    bm_cyl(bm, 0.0071, Y_BOUCHE - 0.002, Y_BOUCHE + 0.0008, (0.0, ZB), seg=24)
    # canal de la tige d'éjection dans la sous-garde, OUVERT sur le flanc gauche (+X) pour la recharge
    # (un seul profil en « D » : deux coupeurs qui se chevauchent laissaient une paroi fantôme dans le canal)
    d = [(0.03, ZC - 0.0050), (0.03, ZC + 0.0058)]
    d += [(0.0054 * math.cos(math.radians(a)), ZC + 0.0004 + 0.0054 * math.sin(math.radians(a))) for a in range(90, 271, 15)]
    bm_prisme(bm, d, Y_CANAL_AV, Y_AV + 0.002, axe="Y")
    # cannelure longue et peu profonde sur chaque flanc (casse la grande surface plate, souligne la ligne du canon)
    arc = [(-0.1000 - 0.0048 * math.sin(math.radians(a)), 0.0585 + 0.0048 * math.cos(math.radians(a))) for a in range(0, 181, 30)]
    arc += [(-0.1950 + 0.0048 * math.sin(math.radians(a)), 0.0585 - 0.0048 * math.cos(math.radians(a))) for a in range(0, 181, 30)]
    for sx in (1, -1):
        bm_prisme(bm, arc, sx * (HW_CANON - 0.0010), sx * (HW_CANON + 0.01))


couper(canon, _canon_coupes)
piece("Ame", lambda bm: bm_cyl(bm, 0.0048, Y_BOUCHE + 0.028, Y_BOUCHE + 0.030, (0.0, ZB), seg=16),
      "Corps_Canon", "Ame", lisse=False, normales=False)
# talon du canon visible dans la fenêtre (cône de forcement) + fond sombre
piece("Talon", lambda bm: bm_tube(bm, 0.0047, 0.0065, -0.0440, -0.0429, (0.0, ZB), seg=20),
      "Corps_Canon", "Inox", biseau=0.0002, segs=1, angle=40)
piece("Talon_Fond", lambda bm: bm_cyl(bm, 0.0048, -0.0441, -0.0437, (0.0, ZB), seg=16),
      "Corps_Canon", "Ame", lisse=False, normales=False)


# bande ventilée : profil en peigne (plaque + piliers), fenêtres fermées en bas par le dessus du canon
def _bande(bm):
    pts = [(Y_AV, 0.0700), (Y_AV, 0.0798), (Y_AV - 0.0008, Z_BANDE), (-0.2330, Z_BANDE), (Y_BOUCHE, 0.0795),
           (Y_BOUCHE, 0.0700)]
    y_av_sol, y_ar_sol = -0.2050, -0.0590
    n_fen, pilier = 6, 0.0055
    lf = (y_av_sol - y_ar_sol) * -1
    lf = (lf - (n_fen - 1) * pilier) / n_fen
    y = y_av_sol
    for i in range(n_fen):              # de l'avant vers l'arrière
        pts += [(y, 0.0700), (y, Z_BANDE_SOUS), (y + lf, Z_BANDE_SOUS), (y + lf, 0.0700)]
        y += lf + pilier
    # le profil revient vers l'arrière : ordre déjà correct (avant -> arrière sur le dessous)
    bm_prisme(bm, pts, -0.0042, 0.0042)


piece("Bande", _bande, "Corps_Canon", "Inox", biseau=0.0005, segs=1, angle=30,
      apres=lambda me: assigner(me, "InoxStrie", lambda c, nn: nn.z > 0.9 and c.z > Z_BANDE - 0.0004))
# guidon Patridge (face arrière verticale) sur embase, insert rouge face au tireur
piece("Guidon_Embase", lambda bm: bm_prisme(bm, [(-0.2120, 0.0800), (-0.2140, 0.0836), (-0.2335, 0.0836), (-0.2335, 0.0800)],
                                            -0.0034, 0.0034), "Corps_Canon", "Inox", biseau=0.0005, segs=1, angle=30)
piece("Guidon", lambda bm: bm_prisme(bm, [(-0.2165, 0.0820), (-0.2165, Z_GUIDON), (-0.2238, Z_GUIDON), (-0.2330, 0.0858),
                                          (-0.2330, 0.0820)], -0.0016, 0.0016),
      "Corps_Canon", "Inox", biseau=0.0003, segs=1, angle=30)
piece("Guidon_Insert", lambda bm: bm_boite(bm, (-0.0011, -0.2168, 0.0884), (0.0011, -0.2162, 0.0930)),
      "Corps_Canon", "Insert", lisse=False, normales=False)

# ================================================================== 3) BARILLET CANNELÉ (Barillet) + CARTOUCHES
ANG_CH = [math.radians(60 * i) for i in range(6)]          # chambre du haut à 0° (alignée sur le canon)


def _pos_ch(a, r=OFF_CH):
    return (math.sin(a) * r, ZC + math.cos(a) * r)


barillet = piece("Barillet_Corps", lambda bm: bm_tour(bm, [
    (CY0, 0.0045), (CY0, R_CYL - 0.0018), (CY0 + 0.0018, R_CYL), (CY1 - 0.0012, R_CYL), (CY1, R_CYL - 0.0012),
    (CY1, 0.0045)], seg=36, dephase=0.5), "Barillet", "Inox", net=35)


def _barillet_coupes(bm):
    for a in ANG_CH:
        # chambres percées de part en part
        bm_cyl(bm, R_CH, CY0 - 0.003, CY1 + 0.003, _pos_ch(a), seg=12)
        # cannelures longues entre les chambres
        b = a + math.radians(30)
        bm_capsule(bm, 0.0050, -0.0372, -0.0036, _pos_ch(b, R_CYL + 0.0024), seg=10, vseg=6)
        # encoches d'arrêt au-dessus des chambres (ceinture arrière)
        vs = bm_boite(bm, (-0.0013, -0.0012, R_CYL - 0.0010), (0.0013, 0.0028, R_CYL + 0.0020))
        bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, ZC)) @ Matrix.Rotation(a, 4, "Y"), verts=vs)


couper(barillet, _barillet_coupes)


def _etoile(bm):
    pts = []
    for k in range(12):
        a = math.radians(30 * k)
        r = 0.0070 if k % 2 == 0 else 0.0108
        pts.append((math.sin(a) * r, ZC + math.cos(a) * r))
    bm_prisme(bm, pts, CY1 - 0.0003, CY1 + 0.0006, axe="Y")


piece("Barillet_Etoile", _etoile, "Barillet", "Inox", net=40)
# tige d'éjection coaxiale (dans l'axe du barillet) + tête
piece("Barillet_Tige", lambda bm: bm_tour(bm, [
    (CY0 + 0.0010, 0.0030), (-0.0868, 0.0030), (-0.0870, 0.0043), (Y_TIGE_AV + 0.0006, 0.0043),
    (Y_TIGE_AV, 0.0036)], seg=14), "Barillet", "Inox", net=40)


def _culots(bm):
    for a in ANG_CH:
        bm_cyl(bm, 0.0050, CY1 - 0.0003, CY1 + 0.0006, _pos_ch(a), seg=12)


def _amorces(bm):
    for a in ANG_CH:
        bm_cyl(bm, 0.0016, CY1 + 0.0005, CY1 + 0.0008, _pos_ch(a), seg=6)


def _balles(bm):
    for a in ANG_CH:
        bm_tour(bm, [(CY0 + 0.0080, 0.0042), (CY0 + 0.0036, 0.0036), (CY0 + 0.0026, 0.0012)],
                seg=8, centre=_pos_ch(a))


piece("Culots", _culots, "Barillet_Cartouches", "Laiton", net=40)
piece("Amorces", _amorces, "Barillet_Cartouches", "Amorce", lisse=False, normales=False)
piece("Balles", _balles, "Barillet_Cartouches", "Balle", net=50)


# ================================================================== 4) GRUE (Grue) : bras devant le barillet + pivot
def _grue(bm):
    pts = []
    for (cx, cz, r) in ((AXE_GRUE[0], AXE_GRUE[1], 0.0048), (0.0, ZC, 0.0050)):
        for k in range(14):
            a = 2 * math.pi * k / 14
            pts.append(Vector((cx + r * math.cos(a), cz + r * math.sin(a))))
    ordre = convex_hull_2d(pts)
    bm_prisme(bm, [tuple(pts[i]) for i in ordre], -0.0476, -0.0429, axe="Y")
    bm_cyl(bm, 0.0034, -0.0585, -0.0470, AXE_GRUE, seg=12)


piece("Grue", _grue, "Grue", "Inox", biseau=0.0005, segs=1, angle=35)

# ================================================================== 5) CHIEN NOIRCI (modelé ABATTU) + crête large quadrillée
CHIEN = [(0.0115, 0.0450), (0.0115, 0.0640), (0.0130, 0.0680), (0.0175, 0.0718), (0.0240, 0.0752), (0.0300, 0.0790),
         (0.0360, 0.0836), (0.0415, 0.0874), (0.0470, 0.0902), (0.0525, 0.0918), (0.0563, 0.0912), (0.0585, 0.0892),
         (0.0580, 0.0866), (0.0545, 0.0843), (0.0490, 0.0805), (0.0440, 0.0750), (0.0400, 0.0700), (0.0372, 0.0640),
         (0.0352, 0.0560), (0.0335, 0.0470), (0.0300, 0.0360), (0.0230, 0.0312), (0.0172, 0.0322), (0.0140, 0.0352),
         (0.0122, 0.0398)]
piece("Chien_Corps", lambda bm: bm_prisme(bm, CHIEN, -0.0036, 0.0036), "Chien", "Noirci",
      biseau=0.0008, segs=1, angle=30)
CRETE = [(0.0440, 0.0886), (0.0490, 0.0909), (0.0528, 0.0921), (0.0566, 0.0916), (0.0591, 0.0894), (0.0586, 0.0864),
         (0.0548, 0.0839), (0.0496, 0.0806), (0.0462, 0.0786)]
piece("Chien_Crete", lambda bm: bm_prisme(bm, CRETE, -0.0050, 0.0050), "Chien", "Noirci", biseau=0.0007, segs=1, angle=30,
      apres=lambda me: assigner(me, "Quadrille", lambda c, nn: nn.z > 0.35 and nn.y > -0.2))

# ================================================================== 6) DÉTENTE NOIRCIE (large, lisse)
DETENTE = [(-0.0112, 0.0165), (-0.0038, 0.0165), (-0.0036, 0.0080), (-0.0046, 0.0000), (-0.0062, -0.0080),
           (-0.0074, -0.0140), (-0.0082, -0.0163), (-0.0100, -0.0168), (-0.0120, -0.0140), (-0.0134, -0.0080),
           (-0.0140, -0.0010), (-0.0136, 0.0060), (-0.0124, 0.0120)]
piece("Detente", lambda bm: bm_prisme(bm, DETENTE, -0.0033, 0.0033), "Detente", "Noirci", biseau=0.0009, segs=2, angle=30)

# ================================================================== 7) CROSSE CAOUTCHOUC À EMPREINTES DE DOIGTS (Corps_Crosse)
# anneaux inclinés entre la face avant F(t) et le dos B(t), t = 0 (haut, sous la carcasse) -> 1 (talon)
F_CTRL = [(0.0175, 0.0040), (0.0230, -0.0270), (0.0298, -0.0580), (0.0368, -0.0890), (0.0428, -0.1160)]
B_CTRL = [(0.0488, 0.0318), (0.0580, -0.0040), (0.0700, -0.0430), (0.0805, -0.0830), (0.0872, -0.1160)]
CREUX = ((-0.0150, 0.0036), (-0.0500, 0.0047), (-0.0850, 0.0043))   # empreintes de doigts : (centre z, profondeur)
N_ANNEAUX, N_TOUR = 24, 18


def _crosse(bm):
    anneaux = []
    for i in range(N_ANNEAUX):
        t = i / (N_ANNEAUX - 1)
        F = interp(F_CTRL, t)
        Bk = interp(B_CTRL, t)
        u = (Bk - F).normalized()
        # empreintes de doigts : la face avant recule dans les creux, bourrelets entre deux doigts
        creux = sum(pr * math.exp(-((F.y - zc) / 0.0080) ** 2) for zc, pr in CREUX)
        if t < 0.04:
            creux = 0.0
        F = F + u * creux
        M = (F + Bk) / 2.0
        a = (Bk - F).length / 2.0
        W = 0.0170 + 0.0025 * math.sin(math.pi * min(1.0, t / 0.9)) ** 1.5
        nexp = 4.5 - 1.8 * min(1.0, t / 0.35)          # section carrée en haut (couvre la carcasse), ronde en bas
        ring = []
        for k in range(N_TOUR):
            phi = 2 * math.pi * k / N_TOUR
            s, w = math.cos(phi), math.sin(phi)
            ps = math.copysign(abs(s) ** (2.0 / nexp), s)
            pw = math.copysign(abs(w) ** (2.0 / nexp), w)
            effile = 0.84 + 0.16 * (ps + 1) / 2            # plus étroite devant (face des doigts)
            q = M + u * (a * ps)
            ring.append((W * pw * effile, q.x, q.y))
        anneaux.append(ring)
    bm_loft(bm, anneaux)


piece("Crosse", _crosse, "Corps_Crosse", "Caoutchouc", biseau=0.0016, segs=2, angle=40, normales=False)

# ================================================================== FIGER : booléens -> biseau -> normales pondérées -> triangles
for o, g, r in PIECES:
    if r["biseau"] > 0:
        m = o.modifiers.new("Biseau", "BEVEL")
        m.width = r["biseau"]
        m.segments = int(r["segs"])
        m.limit_method = "ANGLE"
        m.angle_limit = math.radians(r["angle"])
        m.use_clamp_overlap = True
        try:
            m.harden_normals = True
        except Exception:
            pass
    if r["normales"] and not r["net"] and (r["biseau"] > 0 or any(md.type == "BOOLEAN" for md in o.modifiers)):
        w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
        w.keep_sharp = True
        w.weight = 50
    t = o.modifiers.new("Tri", "TRIANGULATE")
    t.min_vertices = 5
    try:
        t.keep_custom_normals = True
    except Exception:
        pass

bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
groupes = {}
for o, g, r in PIECES:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
    if r["net"]:
        aretes_vives(me, r["net"])
    if r["apres"]:
        r["apres"](me)
    n = bpy.data.objects.new(g + "_tmp", me)
    COLL.objects.link(n)
    n.matrix_world = o.matrix_world.copy()
    groupes.setdefault(g, []).append(n)
for o, g, r in PIECES:
    me = o.data
    bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.meshes.remove(me)
for c in COUPEURS:
    me = c.data
    bpy.data.objects.remove(c, do_unlink=True)
    bpy.data.meshes.remove(me)

FINAUX = {}
for g, liste in groupes.items():
    if len(liste) > 1:
        with bpy.context.temp_override(active_object=liste[0], object=liste[0], selected_objects=liste,
                                       selected_editable_objects=liste):
            bpy.ops.object.join()
    j = liste[0]
    j.name = g
    j.data.name = g
    FINAUX[g] = j
B["appliquer_transformations"](list(FINAUX.values()))

# ================================================================== REPÈRES (Marqueur_*)
B["marqueur"]("Prise", PRISE)
B["marqueur"]("Haut", (0.0, PRISE[1], 0.106))
B["marqueur"]("Bout", (0.0, Y_BOUCHE, ZB))
B["marqueur"]("Centre", (0.0, YC, ZC))
B["marqueur"]("Visee", (0.0, Y_HAUSSE_AR, VISEE_Z))
B["marqueur"]("AxeChien", (0.0, AXE_CHIEN[0], AXE_CHIEN[1]))
B["marqueur"]("AxeDetente", (0.0, AXE_DET[0], AXE_DET[1]))
B["marqueur"]("AxeGrue", (AXE_GRUE[0], Y_GRUE, AXE_GRUE[1]))


# ================================================================== CONTRÔLES
def controle_collisions(objs):
    """Pièces animées contre pièces fixes, dans chaque pose du jeu (BVH, coordonnées monde)."""
    from mathutils.bvhtree import BVHTree

    def arbre(o):
        mw = o.matrix_world
        vs = [mw @ v.co for v in o.data.vertices]
        return BVHTree.FromPolygons(vs, [p.vertices[:] for p in o.data.polygons])
    fixes = {b: o for b, o in objs.items() if b.startswith("Corps_")}
    mobiles = {b: o for b, o in objs.items() if b in ("Barillet", "Barillet_Cartouches", "Grue", "Chien", "Detente")}
    poses = [("repos (chien armé)", dict(chien=0.42)), ("abattu", dict(chien=0.0)),
             ("tir (détente tirée)", dict(chien=0.0, detente=0.45)),
             ("barillet 30°", dict(chien=0.42, barillet=math.radians(30))),
             ("ouverture 20°", dict(chien=0.42, ouverture=math.radians(20))),
             ("ouverture 45°", dict(chien=0.42, ouverture=math.radians(45))),
             ("ouvert 80°", dict(chien=0.42, ouverture=math.radians(80)))]
    lignes = []
    af = {b: arbre(o) for b, o in fixes.items()}
    for nom, kw in poses:
        remettre = B["poser"](objs, **kw)
        bpy.context.view_layer.update()
        res = []
        for bm_, om in mobiles.items():
            am = arbre(om)
            for bf, t in af.items():
                paires = am.overlap(t)
                if paires:
                    mw = om.matrix_world
                    c = sum((mw @ om.data.polygons[i].center for i, _ in paires), Vector()) / len(paires)
                    res.append("%s x %s : %d (vers %.4f %.4f %.4f)" % (bm_, bf, len(paires), c.x, c.y, c.z))
                    if "controle" in ARGS:
                        for i, j in paires[:4]:
                            a_ = mw @ om.data.polygons[i].center
                            b_ = fixes[bf].data.polygons[j].center
                            res.append("      mobile (%.4f %.4f %.4f) / fixe (%.4f %.4f %.4f)" % (*a_, *b_))
        remettre()
        lignes.append("  %-22s %s" % (nom, "aucune collision" if not res else " ; ".join(res)))
    bpy.context.view_layer.update()
    return lignes


objs = B["objets"]()
tampon = io.StringIO()
with contextlib.redirect_stdout(tampon):
    print("TRIANGLES PAR PIÈCE (B['compter'])")
    B["compter"](objs)
    print()
    print("VÉRIFICATION DU CONTRAT (B['verifier'])")
    erreurs = B["verifier"](objs)
    print()
    print("COLLISIONS DANS LES POSES DU JEU (pièces animées x pièces fixes, BVH)")
    for ln in controle_collisions(objs):
        print(ln)
rapport = tampon.getvalue()
print(rapport)

def rendu_loupe(objs, fichier, fov=22.0, echantillons=48, ciel=(0.42, 0.55, 0.78), soleil=3.2, chien=0.42,
                mode="hanche"):
    """Contrôle seulement (pas un livrable) : la caméra FPS du jeu (même position que rendu_jeu), tournée vers
    l'arme avec un champ serré (mode hanche), ou la caméra de visée avec un champ serré (mode ads : guidon dans
    le cran), pour juger les détails que le joueur voit en petit."""
    s = B["SCENE"] or bpy.context.scene
    B["cycles"](echantillons)
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1280, 720, 100
    s.view_settings.view_transform = "Standard"
    pos = B["pos"]
    prise = pos(objs["Marqueur_Prise"])
    bout = pos(objs["Marqueur_Bout"])
    haut = (pos(objs["Marqueur_Haut"]) - prise).normalized()
    av = bout - prise
    av = av - haut * av.dot(haut)
    k = 2.3 / av.length
    hanche = Matrix.Translation((1.05, -1.25, -2.6)) @ B["_angles"](0.12, 0.24, 0.16)
    rbx_vers_bl = Matrix(((-1.0 / k, 0.0, 0.0, prise.x), (0.0, 0.0, 1.0 / k, prise.y),
                          (0.0, 1.0 / k, 0.0, prise.z), (0.0, 0.0, 0.0, 1.0)))
    if mode == "ads":
        lv = (pos(objs["Marqueur_Visee"]) - prise).dot(haut) * k
        hanche = Matrix.Translation((0.0, -lv, -2.7))
    cam_pos = (rbx_vers_bl @ hanche.inverted()).to_translation()
    cible = pos(objs["Marqueur_Centre"]) + Vector((0.0, -0.035, 0.0))
    if mode == "ads":
        cible = cam_pos + Vector((0.0, -1.0, 0.0))
    remettre = B["poser"](objs, chien=chien)
    w = bpy.data.worlds.new("IRC_Monde_Loupe")
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (ciel[0], ciel[1], ciel[2], 1.0)
    bg.inputs[1].default_value = 0.9
    ancien_monde, s.world = s.world, w
    sd = bpy.data.lights.new("IRC_Soleil", "SUN")
    sd.energy = soleil
    so = bpy.data.objects.new("IRC_Soleil", sd)
    COLL.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(-20), math.radians(35))
    cd = bpy.data.cameras.new("IRC_Cam_Loupe")
    cd.sensor_fit = "VERTICAL"
    cd.angle_y = math.radians(fov)
    cd.clip_start = 0.001
    co = bpy.data.objects.new("IRC_Cam_Loupe", cd)
    COLL.objects.link(co)
    haut_cam = (rbx_vers_bl.to_3x3() @ Vector((0, 1, 0))).normalized()
    co.matrix_world = Matrix.Translation(cam_pos) @ (cible - cam_pos).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    ancienne_cam, s.camera = s.camera, co
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    s.render.filepath = fichier
    bpy.ops.render.render(write_still=True)
    s.camera, s.world = ancienne_cam, ancien_monde
    for o in (so, co):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.worlds.remove(w)
    remettre()


def rendu_vitrine_inox(objs, dossier, exposition=-1.6, echantillons=96, chien=0.42):
    """= B["rendu_vitrine"], mais avec une exposition plus basse : le studio est réglé pour des armes sombres et
    brûlait l'inox clair en blanc (outil manquant dans commun_basique : exposition non transmise)."""
    G = {"__name__": "studio"}
    exec(compile(open(B["STUDIO"], encoding="utf-8").read(), B["STUDIO"], "exec"), G)
    remettre = B["poser"](objs, chien=chien)
    G["studio"](cibles=[o.name for o in B["textures"](objs)], ambiance="studio", exposition=exposition)
    G["rendre"](dossier, plans=["hero", "profil", "detail"], echantillons=echantillons, prefixe="vitrine",
                vise_detail=tuple(B["pos"](objs["Marqueur_Centre"])))
    G["demonter"]()
    remettre()


if EN_DIRECT:
    B["montrer"]()
elif "controle" in ARGS:
    pass
elif APERCU:
    R = os.path.join(D, "rendus", "apercu")
    B["rendu_jeu"](objs, os.path.join(R, "vue_jeu.png"), echantillons=24)
    rendu_loupe(objs, os.path.join(R, "loupe_jeu.png"))
    rendu_loupe(objs, os.path.join(R, "loupe_ads.png"), fov=7.0, mode="ads")
    B["rendu_jeu"](objs, os.path.join(R, "vue_ads.png"), mode="ads", echantillons=24)
    B["rendu_planche_mecanique"](objs, R, echantillons=16)
else:
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write(rapport)
    assert not erreurs, "le contrat n'est pas respecté (voir triangles.txt)"
    # le bake lit des nœuds AO / Bevel de Cycles : 8 échantillons (défaut de cuire) donneraient du grain
    _cycles_orig = B["CS"]["cycles"]
    B["CS"]["cycles"] = lambda echantillons=8: _cycles_orig(max(echantillons, 64))
    B["uv_atlas"](objs)
    B["cuire_atlas"](objs, D, ID)
    B["CS"]["cycles"] = _cycles_orig
    B["appliquer_cuit"](objs, D, ID)
    R = os.path.join(D, "rendus")
    B["rendu_jeu"](objs, os.path.join(R, "vue_jeu.png"))
    B["rendu_jeu"](objs, os.path.join(R, "vue_ads.png"), mode="ads")
    B["rendu_jeu"](objs, os.path.join(R, "vue_jeu_sombre.png"), ciel=(0.16, 0.18, 0.24), soleil=1.6)
    B["rendu_planche_mecanique"](objs, R)
    rendu_vitrine_inox(objs, R)
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    fiche = {"id": ID, "nom": "Ironclad", "prix": 700, "niveau": 4, "famille": "Ironclad", "profil": "Basique",
             "finisher": "Ragdoll", "modele": "SheriffMesh_Ironclad",
             "corps": [172, 175, 180], "matCorps": "Metal", "crosse": [50, 50, 53], "matCrosse": "SmoothPlastic",
             "detail": [58, 60, 64], "accent": [178, 181, 186],
             "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                          "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png"}}
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    print("IRONCLAD : livrables écrits dans", D)
