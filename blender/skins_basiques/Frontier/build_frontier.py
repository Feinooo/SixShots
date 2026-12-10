"""
SIX SHOTS — skin de base « Frontier » du Sheriff (2026-12-10). Esprit western.

Barillet et canon en acier patiné bleu-gris, carcasse jaspée (trempe en paquet, très discrète), carcasse de
poignée et pontet en LAITON, crosse « manche de charrue » en NOYER, canon rond avec logement d'éjecteur fermé,
dessus de carcasse rond avec cran de mire en fente, guidon lame fin (laiton), grand chien à large crête,
barillet lisse avec une gorge à l'arrière, vis apparentes. Design original (pas une réplique).
Contrat : docs/skins_basiques/CONTRAT_MODELE.md

Lancer :
  - en direct (MCP, Blender ouvert du user) : exec de ce fichier -> scène « Skin_Frontier », aperçu seulement ;
  - headless : "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
    -> UV, bake des 4 cartes, rendus de contrôle, export FBX, fiche.json, triangles.txt.
    Variable FRT_ETAPES=geo : géométrie + contrôles + rendus rapides sans bake (itérations), dans FRT_TEST.
"""
import os
import io
import json
import math
import time
import contextlib
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

P = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)

ID = "Frontier"
D = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\Frontier"
REN = os.path.join(D, "rendus")
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("FRT_ETAPES", "tout")
TEST = os.environ.get("FRT_TEST", REN)

COLL = B["preparer"](ID)
srgb = B["srgb"]


def frange(a, b, pas):
    out, x = [], a
    while x < b - 1e-9:
        out.append(x)
        x += pas
    out.append(b)
    return out


# ================================================================== MATÉRIAUX (un seul Principled BSDF chacun)
def coords(n, l, echelle=(1.0, 1.0, 1.0), rot=(0.0, 0.0, 0.0), loc=(0.0, 0.0, 0.0)):
    tc = n.new("ShaderNodeTexCoord")
    mp = n.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = echelle
    mp.inputs["Rotation"].default_value = rot
    mp.inputs["Location"].default_value = loc
    l.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def recadre(n, l, s, a, b, c, d):
    mr = n.new("ShaderNodeMapRange")
    mr.clamp = True
    mr.inputs[1].default_value = a
    mr.inputs[2].default_value = b
    mr.inputs[3].default_value = c
    mr.inputs[4].default_value = d
    l.new(s, mr.inputs[0])
    return mr.outputs[0]


def bruit(n, l, vec, echelle, detail=3.0, rugo=0.5, a=0.3, b=0.7):
    """bruit de Perlin recadré : a..b -> 0..1"""
    nz = n.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = echelle
    nz.inputs["Detail"].default_value = detail
    nz.inputs["Roughness"].default_value = rugo
    l.new(vec, nz.inputs["Vector"])
    return recadre(n, l, nz.outputs["Factor"], a, b, 0.0, 1.0)


def fois(n, l, s, k):
    m = n.new("ShaderNodeMath")
    m.operation = "MULTIPLY"
    m.use_clamp = True
    l.new(s, m.inputs[0])
    m.inputs[1].default_value = k
    return m.outputs[0]


def mix_c(n, l, fac, A, Bc):
    """mélange de deux couleurs (socket ou tuple sRGB 0-255) selon fac (socket ou nombre)"""
    m = n.new("ShaderNodeMix")
    m.data_type = "RGBA"
    if isinstance(fac, (int, float)):
        m.inputs[0].default_value = fac
    else:
        l.new(fac, m.inputs[0])
    for sock, v in ((m.inputs[6], A), (m.inputs[7], Bc)):
        if isinstance(v, tuple):
            sock.default_value = srgb(v)
        else:
            l.new(v, sock)
    return m.outputs[2]


def mix_f(n, l, fac, a, b):
    m = n.new("ShaderNodeMix")
    m.data_type = "FLOAT"
    if isinstance(fac, (int, float)):
        m.inputs[0].default_value = fac
    else:
        l.new(fac, m.inputs[0])
    for sock, v in ((m.inputs[2], a), (m.inputs[3], b)):
        if isinstance(v, (int, float)):
            sock.default_value = v
        else:
            l.new(v, sock)
    return m.outputs[0]


def usure(n, l, d_arete=0.0012, d_creux=0.0040):
    """masques d'usure calculés par Cycles (cuits dans les cartes) : arête vive (AO intérieur) et creux (AO)"""
    ai = n.new("ShaderNodeAmbientOcclusion")
    ai.inside = True
    ai.only_local = True
    ai.samples = 48
    ai.inputs["Distance"].default_value = d_arete
    arete = recadre(n, l, ai.outputs["AO"], 0.55, 0.93, 1.0, 0.0)
    ao = n.new("ShaderNodeAmbientOcclusion")
    ao.samples = 48
    ao.inputs["Distance"].default_value = d_creux
    creux = recadre(n, l, ao.outputs["AO"], 0.35, 0.95, 1.0, 0.0)
    return arete, creux


def m_acier_bleu():
    """Acier patiné bleu-gris (canon, barillet, détente) : base >= 85/255 pour ne pas sortir noir en jeu,
    brossage le long du canon, arêtes polies par l'usage, creux plus sombres."""
    m, n, l, b = B["nouveau_mat"]("FRT_AcierBleu")
    v = coords(n, l)
    taches = bruit(n, l, v, 38.0, 3.0, 0.55, 0.30, 0.70)
    c = mix_c(n, l, taches, (84, 93, 109), (104, 114, 131))
    arete, creux = usure(n, l)
    c = mix_c(n, l, fois(n, l, creux, 0.7), c, (60, 66, 78))
    c = mix_c(n, l, arete, c, (160, 168, 180))
    l.new(c, b.inputs["Base Color"])
    vb = coords(n, l, (700.0, 5.0, 700.0))
    r = recadre(n, l, bruit(n, l, vb, 1.0, 2.0, 0.5, 0.2, 0.8), 0.0, 1.0, 0.38, 0.47)
    r = mix_f(n, l, arete, r, 0.30)
    l.new(r, b.inputs["Roughness"])
    l.new(mix_f(n, l, arete, 0.84, 0.92), b.inputs["Metallic"])
    return m


def m_jaspe():
    """Carcasse, chien, grue : acier gris avec un jaspé de trempe TRÈS discret (taches bleues et paille)."""
    m, n, l, b = B["nouveau_mat"]("FRT_Jaspe")
    v = coords(n, l)
    f1 = bruit(n, l, v, 70.0, 2.0, 0.5, 0.40, 0.66)
    v2 = coords(n, l, loc=(0.37, 0.11, 0.53))
    f2 = bruit(n, l, v2, 90.0, 2.0, 0.5, 0.52, 0.70)
    c = mix_c(n, l, f1, (110, 113, 120), (92, 103, 128))
    c = mix_c(n, l, fois(n, l, f2, 0.35), c, (128, 118, 100))
    arete, creux = usure(n, l)
    c = mix_c(n, l, fois(n, l, creux, 0.7), c, (64, 66, 74))
    c = mix_c(n, l, arete, c, (168, 170, 176))
    l.new(c, b.inputs["Base Color"])
    vb = coords(n, l, (700.0, 5.0, 700.0))
    r = recadre(n, l, bruit(n, l, vb, 1.0, 2.0, 0.5, 0.2, 0.8), 0.0, 1.0, 0.36, 0.44)
    r = mix_f(n, l, arete, r, 0.30)
    l.new(r, b.inputs["Roughness"])
    l.new(mix_f(n, l, arete, 0.82, 0.9), b.inputs["Metallic"])
    return m


def m_laiton():
    """Laiton chaud et saturé (ni jaune citron ni orange), poli aux arêtes, patine dans les creux.
    Rugosité >= 0,33 sur les grandes surfaces (sinon le ciel ressort en blanc dans Roblox)."""
    m, n, l, b = B["nouveau_mat"]("FRT_Laiton")
    v = coords(n, l)
    f = bruit(n, l, v, 70.0, 3.0, 0.55, 0.32, 0.70)
    c = mix_c(n, l, f, (158, 124, 62), (180, 144, 78))
    arete, creux = usure(n, l)
    c = mix_c(n, l, fois(n, l, creux, 0.75), c, (100, 78, 44))
    c = mix_c(n, l, arete, c, (204, 176, 120))
    l.new(c, b.inputs["Base Color"])
    vb = coords(n, l, (500.0, 500.0, 6.0))
    r = recadre(n, l, bruit(n, l, vb, 1.0, 2.0, 0.5, 0.2, 0.8), 0.0, 1.0, 0.38, 0.46)
    r = mix_f(n, l, arete, r, 0.32)
    l.new(r, b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0.92
    return m


def m_bleui():
    """Acier bleui sombre et satiné (chien, haut du dos de poignée) : vu de derrière en visée, il ne doit pas
    renvoyer le ciel en gris clair. Base >= 90/255 pour ne pas sortir noir dans Roblox."""
    m, n, l, b = B["nouveau_mat"]("FRT_Bleui")
    v = coords(n, l)
    # les stries serrées de la crête seraient presque entièrement « arête polie » (donc claires et brillantes) :
    # usure d'arête très fine et faible ici
    taches = bruit(n, l, v, 50.0, 2.0, 0.5, 0.35, 0.65)
    c = mix_c(n, l, taches, (88, 96, 118), (98, 106, 128))
    arete, creux = usure(n, l, 0.0004, 0.0040)
    arete = fois(n, l, arete, 0.5)
    c = mix_c(n, l, fois(n, l, creux, 0.6), c, (64, 70, 86))
    c = mix_c(n, l, arete, c, (114, 122, 142))
    l.new(c, b.inputs["Base Color"])
    r = recadre(n, l, bruit(n, l, v, 300.0, 2.0, 0.5, 0.2, 0.8), 0.0, 1.0, 0.58, 0.64)
    r = mix_f(n, l, arete, r, 0.52)
    l.new(r, b.inputs["Roughness"])
    l.new(mix_f(n, l, arete, 0.45, 0.55), b.inputs["Metallic"])   # bleui = oxyde : moins de reflet du soleil
    return m


def m_noyer():
    """Noyer veiné et satiné : veine le long de la crosse (anneaux autour de l'axe de la poignée),
    saturation poussée (les maps claires pâlissent tout), bords un peu polis par la main."""
    m, n, l, b = B["nouveau_mat"]("FRT_Noyer")
    # veine DROITE le long de la crosse (bandes dans le plan du flanc, indépendantes de x : pas d'escaliers
    # sur les facettes du coussin), légèrement ondulée ; lignes sombres fines, fond chaud
    v = coords(n, l, rot=(math.radians(-14.0), 0.0, 0.0), loc=(0.0, 0.0, 0.0))
    w = n.new("ShaderNodeTexWave")
    w.wave_type = "BANDS"
    w.bands_direction = "Y"
    w.inputs["Scale"].default_value = 85.0
    w.inputs["Distortion"].default_value = 3.6
    w.inputs["Detail"].default_value = 2.5
    w.inputs["Detail Scale"].default_value = 0.45
    w.inputs["Detail Roughness"].default_value = 0.5
    l.new(v, w.inputs["Vector"])
    cr = n.new("ShaderNodeValToRGB")
    els = cr.color_ramp.elements
    els[0].position, els[0].color = 0.0, srgb((82, 42, 20))
    els[1].position, els[1].color = 1.0, srgb((170, 102, 50))
    e = els.new(0.22)
    e.color = srgb((122, 66, 30))
    e = els.new(0.78)
    e.color = srgb((152, 88, 40))
    l.new(w.outputs["Factor"], cr.inputs[0])
    c = cr.outputs[0]
    # figure du bois : longues traînées plus sombres dans le sens de la veine (bruit étiré le long de la crosse)
    vg = coords(n, l, (60.0, 60.0, 9.0), rot=(math.radians(-14.0), 0.0, 0.0))
    plaques = bruit(n, l, vg, 1.0, 3.0, 0.55, 0.32, 0.72)
    c = mix_c(n, l, fois(n, l, plaques, 0.42), c, (96, 50, 22))
    arete, creux = usure(n, l, 0.0016, 0.0035)
    c = mix_c(n, l, fois(n, l, creux, 0.8), c, (38, 20, 10))
    c = mix_c(n, l, fois(n, l, arete, 0.45), c, (178, 112, 58))
    l.new(c, b.inputs["Base Color"])
    pores = n.new("ShaderNodeTexNoise")
    pores.inputs["Scale"].default_value = 1500.0
    pores.inputs["Detail"].default_value = 1.0
    l.new(v, pores.inputs["Vector"])
    r = recadre(n, l, pores.outputs["Factor"], 0.3, 0.7, 0.44, 0.54)
    r = mix_f(n, l, arete, r, 0.40)
    l.new(r, b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0.0
    bp = n.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.10
    bp.inputs["Distance"].default_value = 0.00015
    hauteur = mix_f(n, l, 0.35, pores.outputs["Factor"], w.outputs["Factor"])
    l.new(hauteur, bp.inputs["Height"])
    l.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


MAT = {
    "Bleu": m_acier_bleu(),
    "Jaspe": m_jaspe(),
    "Laiton": m_laiton(),
    "Bleui": m_bleui(),
    "Pointe": B["mat_uni"]("FRT_Pointe", (240, 222, 170), 0.0, 0.42),   # pointe du guidon ivoire : ressort sur le bleu
    "Noyer": m_noyer(),
    "Vis": B["mat_uni"]("FRT_Vis", (152, 158, 168), 0.9, 0.32),
    "Ame": B["mat_uni"]("FRT_Ame", (36, 38, 42), 0.4, 0.65),
    "Douille": B["mat_uni"]("FRT_Douille", (194, 160, 92), 0.92, 0.34),
    "Amorce": B["mat_uni"]("FRT_Amorce", (182, 178, 170), 0.9, 0.36),
}


# ================================================================== OUTILS GÉOMÉTRIE (bmesh)
PIECES = []          # (objet, groupe)
COUPEURS = []


def redessiner():
    if EN_DIRECT:
        try:
            bpy.ops.wm.redraw_timer(type="DRAW_WIN_SWAP", iterations=1)
        except Exception:
            pass


def obj_bm(nom, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return B["obj_bm"](nom, bm)


def bm_prisme(bm, pts, a0, a1, axe="X"):
    """profil 2D extrudé : axe X -> pts = (y, z) ; axe Y -> pts = (x, z) ; axe Z -> pts = (x, y)"""
    if a0 > a1:
        a0, a1 = a1, a0

    def Pt(u, v, w):
        return (w, u, v) if axe == "X" else (u, w, v) if axe == "Y" else (u, v, w)
    vs0 = [bm.verts.new(Pt(u, v, a0)) for (u, v) in pts]
    vs1 = [bm.verts.new(Pt(u, v, a1)) for (u, v) in pts]
    bm.faces.new(vs0)
    bm.faces.new(list(reversed(vs1)))
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))
    return vs0 + vs1


def bm_loft(bm, sections):
    """sections = boucles fermées de points 3D (même nombre) -> volume bouché aux deux bouts"""
    rings = [[bm.verts.new(p) for p in sec] for sec in sections]
    n = len(rings[0])
    for A, Bv in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((A[k], A[(k + 1) % n], Bv[(k + 1) % n], Bv[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def bm_boite(bm, mini, maxi, M=None):
    c = [(mini[i] + maxi[i]) / 2.0 for i in range(3)]
    t = [abs(maxi[i] - mini[i]) for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))
        v.co = (M @ co) if M else co
    return r["verts"]


def bm_cyl(bm, r, a0, a1, c2, seg=16, axe="Y", rot=0.0):
    """cylindre : axe Y -> c2 = (x, z) ; axe X -> c2 = (y, z)"""
    L = abs(a1 - a0)
    mid = (a0 + a1) / 2.0
    if axe == "Y":
        M = Matrix.Translation((c2[0], mid, c2[1])) @ Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Rotation(rot, 4, "Z")
    else:
        M = Matrix.Translation((mid, c2[0], c2[1])) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(rot, 4, "Z")
    return bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r,
                                 depth=L, matrix=M)["verts"]


def bm_tour(bm, profil, centre, seg=24, mats=None, dephase=0.5):
    """pièce tournée autour d'un axe parallèle à Y passant par centre = (x, z).
    profil = [(y, r)] : ouvert (r = 0 au début et à la fin -> pointes sur l'axe) ou fermé (anneau).
    mats[i] = index de matériau du tronçon i -> i+1."""
    cx, cz = centre
    ferme = profil[0][1] > 1e-9 and profil[-1][1] > 1e-9
    anneaux = []
    for (y, r) in profil:
        if r <= 1e-9:
            anneaux.append([bm.verts.new((cx, y, cz))])
        else:
            anneaux.append([bm.verts.new((cx + r * math.sin(2 * math.pi * (k + dephase) / seg), y,
                                          cz + r * math.cos(2 * math.pi * (k + dephase) / seg)))
                            for k in range(seg)])
    n = len(profil)
    for i in (range(n) if ferme else range(n - 1)):
        A, Bv = anneaux[i], anneaux[(i + 1) % n]
        for k in range(seg):
            k1 = (k + 1) % seg
            if len(A) == 1 and len(Bv) == 1:
                continue
            if len(A) == 1:
                f = bm.faces.new((A[0], Bv[k1], Bv[k]))
            elif len(Bv) == 1:
                f = bm.faces.new((A[k], A[k1], Bv[0]))
            else:
                f = bm.faces.new((A[k], A[k1], Bv[k1], Bv[k]))
            if mats:
                f.material_index = mats[i]


def spline(pts, par_segment=3, ferme=False):
    """Catmull-Rom : courbe douce qui passe par les points"""
    Pv = [Vector(p) for p in pts]
    n = len(Pv)
    out = []
    nseg = n if ferme else n - 1
    for i in range(nseg):
        p0 = Pv[(i - 1) % n] if ferme else Pv[max(i - 1, 0)]
        p1, p2 = Pv[i], Pv[(i + 1) % n]
        p3 = Pv[(i + 2) % n] if ferme else Pv[min(i + 2, n - 1)]
        for k in range(par_segment):
            t = k / par_segment
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
    if not ferme:
        out.append(tuple(Pv[-1]))
    return out


def tangente(chemin, i):
    a = Vector(chemin[max(i - 1, 0)])
    b = Vector(chemin[min(i + 1, len(chemin) - 1)])
    return (b - a).normalized()


def decale(chemin, d):
    """décale une polyligne du plan YZ vers sa gauche (l'intérieur de la crosse pour nos chemins)"""
    out = []
    for i, p in enumerate(chemin):
        t = tangente(chemin, i)
        out.append(tuple(Vector(p) + Vector((-t.y, t.x)) * d))
    return out


def bm_bande(bm, chemin, hx, hw, n=8, p=0.7, x0=0.0, i0=0, i1=None):
    """bande arrondie (section super-ellipse) le long d'un chemin du plan YZ : hx = demi-largeur en X,
    hw = demi-largeur dans le plan (nombres ou fonctions de s dans [0, 1])"""
    N = len(chemin)
    i1 = N - 1 if i1 is None else i1
    rings = []
    for i, q in enumerate(chemin):
        if i < i0 or i > i1:
            continue
        s = i / (N - 1)
        t = tangente(chemin, i)
        nn = Vector((-t.y, t.x))
        HX = hx(s) if callable(hx) else hx
        HW = hw(s) if callable(hw) else hw
        ring = []
        for k in range(n):
            a = 2 * math.pi * (k + 0.5) / n
            c, sn = math.cos(a), math.sin(a)
            u = HW * math.copysign(abs(c) ** p, c)
            w = HX * math.copysign(abs(sn) ** p, sn)
            pt = Vector(q) + nn * u
            ring.append(bm.verts.new((x0 + w, pt.x, pt.y)))
        rings.append(ring)
    for A, Bv in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((A[k], A[(k + 1) % n], Bv[(k + 1) % n], Bv[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def aretes_vives(bm, angle=35.0):
    """marque « vives » les arêtes dont l'angle dépasse angle (ombrage lisse ailleurs)"""
    lim = math.radians(angle)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
            e.smooth = False


def piece(nom, construire, groupe, mats, biseau=0.0006, segs=1, angle=32, lisse=True, vif=35.0):
    bm = bmesh.new()
    construire(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if lisse:
        aretes_vives(bm, vif)
    o = B["obj_bm"](nom, bm)
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        o.data.materials.append(m)
    for pg in o.data.polygons:
        pg.use_smooth = lisse
    o["biseau"] = (biseau, segs, angle)
    o["lisse"] = lisse
    o["vif"] = vif
    PIECES.append((o, groupe))
    redessiner()
    return o


def couper(o, construire, operation="DIFFERENCE", mat=None):
    """booléen EXACT ; le coupeur prend le matériau de la cible (sinon slot vide au bake), sauf mat donné
    (mode TRANSFER : les faces creusées prennent mat, ex. l'intérieur sombre des chambres)"""
    bm = bmesh.new()
    construire(bm)
    c = obj_bm(o.name + "_coupe", bm)
    c.data.materials.append(mat or o.data.materials[0])
    c.display_type = "WIRE"
    c.hide_render = True
    if EN_DIRECT:
        c.hide_set(True)
    m = o.modifiers.new("Coupe", "BOOLEAN")
    m.operation = operation
    m.solver = "EXACT"
    m.use_self = True
    m.object = c
    if mat is not None:
        m.material_mode = "TRANSFER"
    COUPEURS.append(c)
    redessiner()
    return c


def joindre(liste, nom):
    if len(liste) > 1:
        vl = bpy.context.view_layer
        for x in vl.objects:
            if x is not None:
                x.select_set(False)
        for x in liste:
            x.select_set(True)
        vl.objects.active = liste[0]
        with bpy.context.temp_override(active_object=liste[0], object=liste[0], selected_objects=liste,
                                       selected_editable_objects=liste):
            bpy.ops.object.join()
    o = liste[0]
    o.name = nom
    o.data.name = nom
    return o


def figer():
    """booléens -> biseau (limite par angle) -> normales pondérées (keep sharp) -> triangulation ;
    puis on fige et on joint par pièce du jeu"""
    for o, g in PIECES:
        bz, s, a = o["biseau"]
        if bz > 0:
            m = o.modifiers.new("Biseau", "BEVEL")
            m.width = bz
            m.segments = int(s)
            m.limit_method = "ANGLE"
            m.angle_limit = math.radians(a)
            m.use_clamp_overlap = True
            m.harden_normals = True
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
    print("triangles par sous-pièce :")
    for o, g in PIECES:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        if o["biseau"][0] <= 0 and o.get("lisse", True):
            # pas de biseau : arêtes vives recalculées APRÈS les booléens (bords des trous, rainures)
            bm = bmesh.new()
            bm.from_mesh(me)
            aretes_vives(bm, o.get("vif", 35.0))
            bm.to_mesh(me)
            bm.free()
        print("   %-22s %-20s %5d" % (o.name, g, sum(len(p.vertices) - 2 for p in me.polygons)))
        nv = bpy.data.objects.new(g, me)
        B["lier"](nv)
        groupes.setdefault(g, []).append(nv)
    for o, g in PIECES:
        bpy.data.objects.remove(o, do_unlink=True)
    for c in COUPEURS:
        bpy.data.objects.remove(c, do_unlink=True)
    return {g: joindre(liste, g) for g, liste in groupes.items()}


# ================================================================== COTES (mètres ; X = flanc gauche, -Y = avant, Z = haut)
ZB = 0.0645                    # axe du canon (tolérance Marqueur_Bout +- 6 mm) : guidon moins haut
ZC = 0.0465                    # axe du barillet
YC = -0.0185
CY0, CY1 = -0.0420, 0.0050     # avant / arrière du barillet (47 mm)
R_CYL = 0.0213
OFF_CH = 0.0135                # rayon du cercle des chambres
R_CH = 0.0046                  # rayon des chambres
RB = 0.0096                    # rayon du canon
R_AME = 0.0040
Y_BOUCHE = -0.2350
Y_AV = -0.0575                 # face avant de la carcasse
DEMI = 0.0125                  # demi-largeur de la carcasse
Z_BAS = 0.0105                 # dessous de la carcasse
Z_VISEE = 0.0888               # ligne de mire = Marqueur_Visee (tolérance du contrat : 0,0942 +- 6 mm)
Z_CRAN = Z_VISEE - 0.0015      # fond du cran 1,5 mm plus bas...
Z_GUIDON = Z_VISEE + 0.0009    # ...et sommet du guidon 0,9 mm plus haut : en ADS la pointe se voit dans le cran
FEN_Y = (-0.0428, 0.0065)      # fenêtre du barillet
FEN_Z = (0.0245, 0.0702)
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DET = Vector((0.0, -0.0075, 0.0150))
PIV = (0.0110, 0.0165)         # axe de la grue (x, z), parallèle à Y
J0, J1 = (0.0105, 0.0105), (0.0455, 0.0385)   # jonction acier / laiton au dos de la carcasse
PENTE_J = (J1[1] - J0[1]) / (J1[0] - J0[0])

# ligne de crête de la carcasse (dessus rond) : monte doucement vers le cran de mire puis plonge derrière le chien
_CRETE = spline([(-0.0620, 0.0810), (-0.0575, 0.0812), (-0.0400, 0.0817), (-0.0200, 0.0832), (-0.0050, 0.0858),
                 (0.0040, 0.0886), (0.0100, 0.0910), (0.0150, 0.0918), (0.0200, 0.0905), (0.0260, 0.0860),
                 (0.0330, 0.0780), (0.0395, 0.0675), (0.0440, 0.0570), (0.0465, 0.0460), (0.0485, 0.0300),
                 (0.0500, 0.0200), (0.0530, 0.0080)], 8)


def crete(y):
    pts = _CRETE
    if y <= pts[0][0]:
        return pts[0][1]
    for (y0, z0), (y1, z1) in zip(pts, pts[1:]):
        if y0 <= y <= y1:
            return z0 + (z1 - z0) * (y - y0) / max(1e-9, y1 - y0)
    return pts[-1][1]


# ================================================================== 1) CARCASSE (acier jaspé, dessus rond)
def _loft_carcasse(bm):
    secs = []
    for y in [-0.0620, -0.0500, -0.0380, -0.0260, -0.0150, -0.0060] + frange(0.0000, 0.0530, 0.0035):
        zt = crete(y)
        h = 0.0085 if y < 0.016 else 0.0075
        zs = zt - h
        sec = [Vector((DEMI, y, -0.002))]
        for i in range(9):
            x = DEMI * math.cos(math.pi * i / 8)
            u = min(1.0, abs(x) / DEMI)
            sec.append(Vector((x, y, zs + h * max(0.0, 1 - u ** 2.4) ** (1 / 2.4))))
        sec.append(Vector((-DEMI, y, -0.002)))
        secs.append(sec)
    bm_loft(bm, secs)


PROFIL_CARC = [(-0.0575, 0.0260), (-0.0575, 0.0990), (0.0470, 0.0990), (0.0470, 0.0400), (J1[0], J1[1]),
               (J0[0], J0[1]), (-0.0470, Z_BAS), (-0.0530, 0.0130), (-0.0565, 0.0185)]


def section_grue(marge=0.0, large=False):
    """section (x, z) de la grue : bloc avant-bas de la carcasse, dont le dessus est un arc centré sur l'axe
    de la grue (elle tourne sans jamais toucher le canon ni la carcasse)"""
    rg = 0.0348 + marge
    xg, xd = (0.0240, -0.0220) if large else (0.0125, -0.0123)
    zb = -0.0020 if large else 0.0108
    pts = [(xg, zb)]
    N = 16 if large else 12
    for i in range(N + 1):
        x = xg + (xd - xg) * i / N
        dx = x - PIV[0]
        pts.append((x, PIV[1] + math.sqrt(max(0.0, rg * rg - dx * dx))))
    pts.append((xd, zb))
    return pts


def _canal_visee(bm):
    """canal de visée sur le dessus + cran en fente (fond à Z_CRAN)"""
    secs = []
    for y in frange(-0.0600, 0.0165, 0.0035):
        z0 = min(crete(y) - 0.0006, Z_CRAN)
        z1 = crete(y) + 0.004
        secs.append([Vector((0.0016, y, z0)), Vector((0.0016, y, z1)), Vector((-0.0016, y, z1)),
                     Vector((-0.0016, y, z0))])
    bm_loft(bm, secs)


# creux de la carcasse : UN booléen par découpe (des coupeurs qui se chevauchent dans un même booléen EXACT
# peuvent laisser une paroi fantôme au milieu du trou)
CREUX_CARCASSE = [
    lambda bm: bm_boite(bm, (-0.03, FEN_Y[0], FEN_Z[0]), (0.03, FEN_Y[1], FEN_Z[1])),            # fenêtre du barillet
    lambda bm: bm_prisme(bm, section_grue(0.0006, large=True), -0.0610, -0.0426, axe="Y"),      # logement de la grue
    lambda bm: bm_boite(bm, (-0.0043, 0.0140, 0.0280), (0.0043, 0.0640, 0.1200)),                # fente du chien
    lambda bm: bm_boite(bm, (-0.0025, -0.0140, 0.0060), (0.0025, -0.0035, 0.0225)),              # fente de la détente
    _canal_visee,
]

carcasse = piece("Carcasse", _loft_carcasse, "Corps_Carcasse", MAT["Jaspe"], biseau=0.0009, segs=1, angle=36)
couper(carcasse, lambda bm: bm_prisme(bm, PROFIL_CARC, -0.02, 0.02), operation="INTERSECT")
for _creux in CREUX_CARCASSE:
    couper(carcasse, _creux)

# ------------------------------------------------------------------ pontet en laiton (rond, bien dégagé)
PONTET = spline([(-0.0345, 0.0122), (-0.0390, 0.0000), (-0.0367, -0.0150), (-0.0268, -0.0243), (-0.0110, -0.0272),
                 (0.0040, -0.0238), (0.0128, -0.0130), (0.0150, -0.0010), (0.0130, 0.0136)], 2)
piece("Pontet", lambda bm: bm_bande(bm, PONTET, 0.0030, 0.0021, n=8, p=0.72), "Corps_Carcasse",
      MAT["Laiton"], biseau=0.0)

# ------------------------------------------------------------------ carcasse de poignée en laiton (devant, talon, dos, bosse)
POIGNEE = spline([
    (0.0125, 0.0128), (0.0164, -0.0060), (0.0196, -0.0250), (0.0230, -0.0460), (0.0270, -0.0680),
    (0.0325, -0.0880), (0.0398, -0.1040), (0.0485, -0.1148), (0.0600, -0.1192), (0.0718, -0.1178),
    (0.0805, -0.1112), (0.0836, -0.0985), (0.0790, -0.0760), (0.0712, -0.0500), (0.0625, -0.0240),
    (0.0552, 0.0010), (0.0497, 0.0210), (0.0468, 0.0360), (0.0458, 0.0480), (0.0463, 0.0548)], 2)
HW_POIG = 0.0024


def _hx_poignee(s):
    if s < 0.86:
        return 0.0085
    t = min(1.0, (s - 0.86) / 0.10)
    v = 0.0085 + (0.0130 - 0.0085) * (t * t * (3 - 2 * t))
    if s > 0.975:
        v *= 1.0 - 0.25 * (s - 0.975) / 0.025
    return v


def _hw_poignee(s):
    return HW_POIG * (1.0 - 0.35 * max(0.0, (s - 0.95) / 0.05))


K_DOS = 28                      # échantillon du chemin vers Z -0,024 : au-dessus, c'est ce qu'on voit en visée
piece("Poignee_Dos", lambda bm: bm_bande(bm, POIGNEE, _hx_poignee, _hw_poignee, n=8, p=0.7, i0=K_DOS),
      "Corps_Carcasse", MAT["Bleui"], biseau=0.0)
piece("Poignee", lambda bm: bm_bande(bm, POIGNEE, _hx_poignee, _hw_poignee, n=8, p=0.7, i1=K_DOS), "Corps_Carcasse",
      MAT["Laiton"], biseau=0.0)


# ------------------------------------------------------------------ vis apparentes (tête 8 pans, fente)
def vis_flanc(liste, x_surf, saillie=0.0007):
    """liste = [(y, z, r, angle_fente)] posées sur les deux flancs à |x| = x_surf"""
    def construire(bm):
        for (y, z, r, a) in liste:
            for sx in (1, -1):
                x0, x1 = sorted((sx * (x_surf - 0.0004), sx * (x_surf + saillie)))
                bm_cyl(bm, r, x0, x1, (y, z), seg=8, axe="X", rot=math.radians(22.5))

    def fentes(bm):
        for (y, z, r, a) in liste:
            for sx in (1, -1):
                M = (Matrix.Translation((sx * (x_surf + saillie), y, z)) @ Matrix.Rotation(math.radians(a), 4, "X"))
                bm_boite(bm, (-0.0004, -r * 1.3, -0.00028), (0.0004, r * 1.3, 0.00028), M)
    return construire, fentes


VIS_CARC = [(AXE_CHIEN.y, AXE_CHIEN.z, 0.0024, 35.0), (AXE_DET.y, AXE_DET.z, 0.0018, 110.0),
            (-0.0340, 0.0175, 0.0020, 70.0), (0.0330, 0.0360, 0.0019, 150.0)]
_c, _f = vis_flanc(VIS_CARC, DEMI)
vis_c = piece("Vis_Carcasse", _c, "Corps_Carcasse", MAT["Vis"], biseau=0.0, lisse=False)
couper(vis_c, _f)


# ================================================================== 2) CANON rond + logement d'éjecteur fermé + guidon lame
PROFIL_CANON = [(-0.0432, R_AME), (-0.0432, 0.0080), (-0.0436, 0.0088), (-0.0575, 0.0088), (-0.0575, 0.0106),
                (-0.0640, 0.0106), (-0.0647, 0.0096), (-0.2340, 0.0096), (-0.2350, 0.0087), (-0.2350, 0.0052),
                (-0.2343, R_AME)]
piece("Canon", lambda bm: bm_tour(bm, PROFIL_CANON, (0.0, ZB), seg=24,
                                  mats=[0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1]),
      "Corps_Canon", [MAT["Bleu"], MAT["Ame"]], biseau=0.0)

Z_LOG = 0.0470
PROFIL_LOGEMENT = [(-0.0866, 0.0), (-0.0866, 0.0024), (-0.0855, 0.0024), (-0.0855, 0.0043), (-0.0849, 0.0050),
                   (-0.1705, 0.0050), (-0.1745, 0.0042), (-0.1772, 0.0026), (-0.1783, 0.0)]
piece("Logement", lambda bm: bm_tour(bm, PROFIL_LOGEMENT, (0.0, Z_LOG), seg=16, mats=[1, 1, 0, 0, 0, 0, 0, 0]),
      "Corps_Canon", [MAT["Bleu"], MAT["Ame"]], biseau=0.0)
# nervure qui relie le logement (dans l'axe de la tige) au canon remonté ; s'arrête derrière la tête de tige
piece("Nervure", lambda bm: bm_prisme(bm, [(-0.0872, Z_LOG + 0.0030), (-0.1690, Z_LOG + 0.0030),
                                           (-0.1745, ZB - RB + 0.0012), (-0.0872, ZB - RB + 0.0012)], -0.0023, 0.0023),
      "Corps_Canon", MAT["Bleu"], biseau=0.0004, segs=1, angle=35)

# embase du guidon (acier) et lame fine (laiton, comme les vieux guidons de l'Ouest)
Z_DOS = ZB + RB                # dessus du canon
Z_RAMPE = Z_DOS + 0.0048       # dessus de la rampe acier
piece("Embase", lambda bm: bm_prisme(bm, [(-0.2338, Z_DOS - 0.0016), (-0.2040, Z_DOS - 0.0016), (-0.2040, Z_DOS + 0.0002),
                                          (-0.2150, Z_DOS + 0.0022), (-0.2240, Z_RAMPE), (-0.2330, Z_RAMPE),
                                          (-0.2338, Z_RAMPE - 0.0008)], -0.0026, 0.0026),
      "Corps_Canon", MAT["Bleu"], biseau=0.0005, segs=1, angle=30)
_zg = Z_RAMPE - 0.0008
# insert ivoire sur les 3 mm du haut : c'est toute la partie du guidon qu'on voit dans le cran en visée
_zp = Z_GUIDON - 0.0030
_yf = -0.2300 + 0.0024 * (_zp - _zg - 0.0040) / (Z_GUIDON - 0.0016 - _zg - 0.0040)   # avant de la lame à _zp
_yp = -0.2236 + 0.0010 * 0.0030 / (Z_GUIDON - _zg - 0.0030)                          # arrière de la lame à _zp
piece("Guidon", lambda bm: bm_prisme(bm, [(-0.2324, _zg), (-0.2300, _zg + 0.0040), (_yf, _zp), (_yp, _zp),
                                          (-0.2226, _zg + 0.0030), (-0.2222, _zg)], -0.0015, 0.0015),
      "Corps_Canon", MAT["Laiton"], biseau=0.0003, segs=1, angle=35)
piece("Guidon_Pointe", lambda bm: bm_prisme(bm, [(_yf, _zp), (-0.2276, Z_GUIDON - 0.0016), (-0.2264, Z_GUIDON),
                                                 (-0.2236, Z_GUIDON), (_yp, _zp)], -0.0015, 0.0015),
      "Corps_Canon", MAT["Pointe"], biseau=0.0002, segs=1, angle=35)
_c, _f = vis_flanc([(-0.1650, Z_LOG, 0.0013, 60.0)], 0.0050, 0.0006)
vis_l = piece("Vis_Logement", _c, "Corps_Canon", MAT["Vis"], biseau=0.0, lisse=False)
couper(vis_l, _f)


# ================================================================== 3) CROSSE en noyer « manche de charrue »
def dans_poly(Pn, poly):
    import numpy as np
    x, y = Pn[:, 0], Pn[:, 1]
    dedans = np.zeros(len(Pn), bool)
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        c = ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / ((y2 - y1) + 1e-12) + x1)
        dedans ^= c
    return dedans


def dist_seg(Pn, S0, S1):
    import numpy as np
    if len(S0) == 0:
        return np.full(len(Pn), 1.0)
    AB = S1 - S0
    AP = Pn[:, None, :] - S0[None]
    t = np.clip((AP * AB[None]).sum(2) / ((AB * AB).sum(1)[None] + 1e-12), 0, 1)
    pr = S0[None] + t[..., None] * AB[None]
    return np.sqrt(((Pn[:, None, :] - pr) ** 2).sum(2)).min(1)


def couper_demi_plan(poly, f):
    """Sutherland-Hodgman sur un demi-plan (f <= 0 gardé). Renvoie (points, contact) où contact[i] = l'arête
    i -> i+1 est sur la ligne de coupe."""
    out, contact = [], []
    n = len(poly)
    for i in range(n):
        Pp, Q = poly[i], poly[(i + 1) % n]
        fp, fq = f(Pp), f(Q)
        if fp <= 0:
            out.append(Pp)
            contact.append(False)
        if (fp <= 0) != (fq <= 0):
            t = fp / (fp - fq)
            out.append((Pp[0] + t * (Q[0] - Pp[0]), Pp[1] + t * (Q[1] - Pp[1])))
            contact.append(fp <= 0)
    return out, contact


E_NOYER, M_NOYER, R_NOYER = 0.0076, 0.0152, 0.0130
BOMBE = (0.0560, -0.0560)


def contour_noyer():
    interieur = decale(POIGNEE, HW_POIG - 0.0008)          # bord du bois caché sous la bande de laiton

    def f(p):                                             # sous la jonction avec la carcasse
        return (p[1] - J0[1]) - PENTE_J * (p[0] - J0[0]) + 0.0003
    return couper_demi_plan(interieur, f)


CONTOUR_NOYER, CONTACT_NOYER = contour_noyer()


def epaisseur_noyer(Pn):
    """demi-épaisseur du bois : bord fin caché sous le laiton, arrondi (rayon R_NOYER), léger galbe de paume,
    et en haut la largeur de la carcasse qui s'évase doucement"""
    import numpy as np
    A = np.array(CONTOUR_NOYER)
    Bn = np.roll(A, -1, 0)
    cont = np.array(CONTACT_NOYER)
    d = dist_seg(Pn, A[~cont], Bn[~cont])
    dc = dist_seg(Pn, A[cont], Bn[cont])
    t = np.clip(d / R_NOYER, 0, 1)
    bombe = M_NOYER + 0.0013 * np.exp(-((Pn - np.array(BOMBE)) ** 2).sum(1) / (2 * 0.018 ** 2))
    h = E_NOYER + (bombe - E_NOYER) * (1 - (1 - t) ** 2.4)
    return np.minimum(h, DEMI + 0.0004 + 0.5 * dc)


def _noyer(bm):
    import numpy as np
    bord, cont = [], []
    n = len(CONTOUR_NOYER)
    for i in range(n):
        a, b = Vector(CONTOUR_NOYER[i]), Vector(CONTOUR_NOYER[(i + 1) % n])
        k = max(1, int(round((b - a).length / 0.0036)))
        for j in range(k):
            bord.append(tuple(a.lerp(b, j / k)))
            cont.append(CONTACT_NOYER[i])
    nb = len(bord)
    A = np.array(bord)
    Bn = np.roll(A, -1, 0)
    pas = 0.0064
    gy, gz = np.meshgrid(np.arange(A[:, 0].min() + pas / 2, A[:, 0].max(), pas),
                         np.arange(A[:, 1].min() + pas / 2, A[:, 1].max(), pas))
    G = np.stack([gy.ravel(), gz.ravel()], 1)
    G = G[dans_poly(G, bord)]
    G = G[dist_seg(G, A, Bn) > 0.0024]
    sommets = [Vector(p) for p in bord] + [Vector(p) for p in G]
    res = delaunay_2d_cdt(sommets, [(i, (i + 1) % nb) for i in range(nb)], [list(range(nb))], 1, 1e-7)
    co, tris, orig = res[0], res[2], res[3]
    sortie = {}
    for oi, ins in enumerate(orig):
        for k in ins:
            if k < nb:
                sortie[k] = oi
    Pn = np.array([[v.x, v.y] for v in co])
    h = epaisseur_noyer(Pn)
    haut = [bm.verts.new((float(hh), float(y), float(z))) for (y, z), hh in zip(Pn, h)]
    bas = [bm.verts.new((-float(hh), float(y), float(z))) for (y, z), hh in zip(Pn, h)]
    for f in tris:
        try:
            bm.faces.new([haut[i] for i in f])
            bm.faces.new([bas[i] for i in reversed(f)])
        except ValueError:
            pass
    for i in range(nb):
        j = (i + 1) % nb
        if i in sortie and j in sortie and sortie[i] != sortie[j]:
            a, b = sortie[i], sortie[j]
            try:
                bm.faces.new((haut[a], haut[b], bas[b], bas[a]))
            except ValueError:
                pass


piece("Noyer", _noyer, "Corps_Crosse", MAT["Noyer"], biseau=0.0, vif=80.0)


def surface_noyer(y, z):
    import numpy as np
    return float(epaisseur_noyer(np.array([[y, z]]))[0])


# vis de crosse : rosace (12 pans) + tête 8 pans fendue, posées sur le bois bombé
VIS_CROSSE = (0.0470, -0.0540)
H_VC = surface_noyer(*VIS_CROSSE)


def _rosaces(bm):
    for sx in (1, -1):
        x0, x1 = sorted((sx * (H_VC - 0.0012), sx * (H_VC + 0.0006)))
        bm_cyl(bm, 0.0036, x0, x1, VIS_CROSSE, seg=12, axe="X")


piece("Rosace", _rosaces, "Corps_Crosse", MAT["Vis"], biseau=0.0003, segs=1, angle=40)
_c, _f = vis_flanc([(VIS_CROSSE[0], VIS_CROSSE[1], 0.0020, 80.0)], H_VC + 0.0006, 0.0006)
vis_k = piece("Vis_Crosse", _c, "Corps_Crosse", MAT["Vis"], biseau=0.0, lisse=False)
couper(vis_k, _f)


# ================================================================== 4) BARILLET lisse, gorge à l'arrière, tige d'éjection coaxiale
PROFIL_BARILLET = [(CY1, 0.0), (CY1, R_CYL - 0.0010), (CY1 - 0.0010, R_CYL), (CY1 - 0.0032, R_CYL),
                   (CY1 - 0.0032, R_CYL - 0.0010), (CY1 - 0.0050, R_CYL - 0.0010), (CY1 - 0.0050, R_CYL),
                   (CY0 + 0.0030, R_CYL), (CY0 + 0.0006, R_CYL - 0.0021), (CY0, R_CYL - 0.0030), (CY0, 0.0)]
barillet = piece("Barillet", lambda bm: bm_tour(bm, PROFIL_BARILLET, (0.0, ZC), seg=32, dephase=0.0),
                 "Barillet", MAT["Bleu"], biseau=0.0)


def _chambres(bm):
    for k in range(6):
        a = math.radians(60 * k)
        bm_cyl(bm, R_CH, CY0 - 0.003, CY1 + 0.003, (OFF_CH * math.sin(a), ZC + OFF_CH * math.cos(a)), seg=16, axe="Y")


def _encoches(bm):
    """encoches d'arrêt du barillet (entre les chambres), juste devant la gorge"""
    for k in range(6):
        a = math.radians(60 * k + 30)
        M = Matrix.Translation((0, 0, ZC)) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation((0, 0, -ZC))
        bm_boite(bm, (-0.0013, CY1 - 0.0098, ZC + R_CYL - 0.0010), (0.0013, CY1 - 0.0062, ZC + R_CYL + 0.002), M)


couper(barillet, _chambres, mat=MAT["Ame"])
couper(barillet, _encoches)


def _etoile(bm):
    pts = []
    for i in range(24):
        t = 2 * math.pi * i / 24
        r = 0.0074 - 0.0009 * math.cos(6 * t)
        pts.append((r * math.sin(t), ZC + r * math.cos(t)))
    bm_prisme(bm, pts, CY1 - 0.0003, CY1 + 0.0006, axe="Y")


piece("Barillet_Etoile", _etoile, "Barillet", MAT["Vis"], biseau=0.0002, segs=1, angle=40)
PROFIL_TIGE = [(CY0 + 0.0010, 0.0), (CY0 + 0.0010, 0.0021), (-0.0760, 0.0021), (-0.0760, 0.0030),
               (-0.0828, 0.0030), (-0.0835, 0.0024), (-0.0835, 0.0)]
piece("Barillet_Tige", lambda bm: bm_tour(bm, PROFIL_TIGE, (0.0, ZC), seg=10), "Barillet", MAT["Vis"],
      biseau=0.0002, segs=1, angle=40)

# 6 culots de cartouches (laiton clair, amorce au centre)
PROFIL_CULOT = [(CY1 + 0.0010, 0.0), (CY1 + 0.0010, 0.0016), (CY1 + 0.0012, 0.0050),
                (CY1 + 0.0008, 0.0053), (CY1 - 0.0002, 0.0053), (CY1 - 0.0002, 0.0)]


def _culots(bm):
    for k in range(6):
        a = math.radians(60 * k)
        bm_tour(bm, PROFIL_CULOT, (OFF_CH * math.sin(a), ZC + OFF_CH * math.cos(a)), seg=10, mats=[1, 0, 0, 0, 0])


piece("Barillet_Cartouches", _culots, "Barillet_Cartouches", [MAT["Douille"], MAT["Amorce"]], biseau=0.0)


# ================================================================== 5) GRUE (avant-bas de la carcasse, bascule à gauche)
def _grue(bm):
    bm_prisme(bm, section_grue(), -0.0572, -0.0428, axe="Y")
    bm_cyl(bm, 0.0030, -0.0572, -0.0428, PIV, seg=12, axe="Y")


piece("Grue", _grue, "Grue", MAT["Jaspe"], biseau=0.0007, segs=1, angle=35)


# ================================================================== 6) CHIEN (modelé ABATTU) : grand chien à large crête striée
# corps étroit (dans la fente) ; sous l'axe, le bas est un arc centré sur l'axe : armé, il ne rentre jamais
# dans le bouclier arrière de la carcasse
_ARC_CHIEN = [(AXE_CHIEN.y + 0.0062 * math.cos(math.radians(a)), AXE_CHIEN.z - 0.0062 * math.sin(math.radians(a)))
              for a in (0, 45, 90, 135)]
# Le chien est modelé ABATTU ; en jeu il est ARMÉ au repos (24° vers l'arrière). Sa crête monte vers l'arrière
# à 26° : une fois armé, le dessus strié est presque horizontal et la caméra de visée (juste au-dessus, derrière)
# ne le voit que par la tranche (avant, il faisait face au soleil et à la caméra : bloc clair dans la fente).
# Abattu, le sommet reste à 0,0850 (>= 2 mm sous le fond du cran) ; armé, il descend à ~0,069.
PENTE_CRETE = math.tan(math.radians(26.0))


def _zt_crete(y):
    return 0.0780 + (y - 0.0366) * PENTE_CRETE


SIL_CHIEN = [(0.0148, AXE_CHIEN.z), (0.0148, 0.0735), (0.0168, 0.0766), (0.0215, 0.0784), (0.0280, 0.0788),
             (0.0340, 0.0780), (0.0366, 0.0775), (0.0440, 0.0806), (0.0500, 0.0832), (0.0526, 0.0835),
             (0.0538, 0.0820), (0.0528, 0.0808), (0.0490, 0.0790), (0.0430, 0.0766), (0.0380, 0.0752),
             (0.0350, 0.0730), (0.0330, 0.0670), (0.0314, 0.0540), (0.0292, 0.0458)] + _ARC_CHIEN


def _crete_profil():
    """grande crête large : stries transversales taillées dans le profil (pas de booléen)"""
    pts = [(0.0366, _zt_crete(0.0366))]
    for i in range(5):
        y = 0.0398 + i * 0.0021
        a, b = y - 0.00045, y + 0.00045
        pts += [(a, _zt_crete(a)), (a, _zt_crete(a) - 0.0006), (b, _zt_crete(b) - 0.0006), (b, _zt_crete(b))]
    return pts + [(0.0500, _zt_crete(0.0500)), (0.0522, 0.0850), (0.0540, 0.0843), (0.0546, 0.0826),
                  (0.0530, 0.0805), (0.0490, 0.0782), (0.0430, 0.0758), (0.0390, 0.0744), (0.0366, 0.0740)]


piece("Chien", lambda bm: bm_prisme(bm, SIL_CHIEN, -0.0040, 0.0040), "Chien", MAT["Bleui"],
      biseau=0.0006, segs=1, angle=35)
piece("Chien_Crete", lambda bm: bm_prisme(bm, _crete_profil(), -0.0066, 0.0066), "Chien", MAT["Bleui"],
      biseau=0.0003, segs=1, angle=50)


# ================================================================== 7) DÉTENTE (acier), pivote autour de AXE_DET
SIL_DETENTE = [(-0.0112, 0.0190), (-0.0050, 0.0190), (-0.0062, 0.0110), (-0.0074, 0.0030), (-0.0078, -0.0050),
               (-0.0084, -0.0115), (-0.0096, -0.0165), (-0.0114, -0.0188), (-0.0126, -0.0182), (-0.0121, -0.0160),
               (-0.0110, -0.0115), (-0.0106, -0.0050), (-0.0112, 0.0030), (-0.0122, 0.0110)]
piece("Detente", lambda bm: bm_prisme(bm, SIL_DETENTE, -0.0021, 0.0021), "Detente", MAT["Bleu"],
      biseau=0.0007, segs=1, angle=35)


# ================================================================== FIGER + REPÈRES
FINAUX = figer()
B["marqueur"]("Bout", (0.0, Y_BOUCHE, ZB))
B["marqueur"]("Prise", (0.0, 0.028, -0.014))
B["marqueur"]("Haut", (0.0, 0.028, 0.106))
B["marqueur"]("Centre", (0.0, YC, ZC))
B["marqueur"]("Visee", (0.0, 0.0285, Z_VISEE))
B["marqueur"]("AxeChien", tuple(AXE_CHIEN))
B["marqueur"]("AxeDetente", tuple(AXE_DET))
B["marqueur"]("AxeGrue", (PIV[0], -0.0500, PIV[1]))
objs = B["objets"]()


# ================================================================== CONTRÔLES
def collisions(objs):
    """Outil en plus (pas dans commun_basique) : triangles qui se traversent entre pièces animées et pièces
    fixes, dans les 4 poses du jeu (BVH overlap)."""
    def arbre(liste):
        vs, ps, qui = [], [], []
        for o in liste:
            mw = o.matrix_world
            off = len(vs)
            vs += [mw @ v.co for v in o.data.vertices]
            ps += [[off + i for i in p.vertices] for p in o.data.polygons]
            qui += [B["base"](o.name)] * len(o.data.polygons)
        return BVHTree.FromPolygons(vs, ps, epsilon=0.0), vs, ps, qui

    def detail(af, am):
        tf, vs, ps, qf = af
        tm, _, _, qm = am
        paires = tf.overlap(tm)
        if paires and os.environ.get("FRT_DETAIL"):
            vus = {}
            for a, b in paires:
                c = sum((vs[i] for i in ps[a]), Vector()) / len(ps[a])
                cle = (qf[a], qm[b])
                vus.setdefault(cle, []).append(c)
            for (fa, mb), cs in vus.items():
                m = sum(cs, Vector()) / len(cs)
                print("      %s x %s : %d paires, vers (%.4f, %.4f, %.4f)" % (fa, mb, len(cs), m.x, m.y, m.z))
        return len(paires)
    fixes = [o for b, o in objs.items() if b.startswith("Corps_")]
    poses = [("repos (chien armé)", dict(chien=0.42)), ("tir (chien abattu, détente tirée)", dict(chien=0.0, detente=0.45)),
             ("barillet tourné de 30°", dict(chien=0.42, barillet=math.radians(30))),
             ("barillet ouvert 80°", dict(chien=0.42, ouverture=math.radians(80))),
             ("ouverture 20°", dict(chien=0.42, ouverture=math.radians(20))),
             ("ouverture 45°", dict(chien=0.42, ouverture=math.radians(45))),
             ("chien à mi-course", dict(chien=0.21))]
    lignes = []
    for nom, kw in poses:
        remettre = B["poser"](objs, **kw)
        bar, grue, chien, det = B["pieces_animees"](objs)
        tf = arbre(fixes)
        r = []
        for label, grp in (("chien", chien), ("détente", det), ("barillet+grue", bar + grue)):
            r.append("%s %d" % (label, detail(tf, arbre(grp))))
        remettre()
        lignes.append("  %-34s %s" % (nom, " | ".join(r)))
    txt = "COLLISIONS (paires de triangles qui se traversent, 0 = propre) :\n" + "\n".join(lignes)
    print(txt)
    return txt


def rapport(objs, uv=False):
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        print("SIX SHOTS — Sheriff Frontier : triangles par pièce (B[\"compter\"])")
        B["compter"](objs)
        print()
        print("B[\"verifier\"] :")
        err = B["verifier"](objs, uv=uv)
        print()
        collisions(objs)
    txt = f.getvalue()
    print(txt)
    return txt, err


def loupe(src, dst, k=4):
    """agrandit le centre de la vue ADS (cran + guidon) pour contrôler la visée"""
    import numpy as np
    im = bpy.data.images.load(src, check_existing=False)
    W, H = im.size
    px = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)
    w, h = 160, 200
    x0, y0 = W // 2 - w // 2, H // 2 - 40           # coin haut-gauche de la zone, origine en haut
    c = px[H - (y0 + h):H - y0, x0:x0 + w]
    c = np.repeat(np.repeat(c, k, axis=0), k, axis=1)
    o = bpy.data.images.new("Loupe_ADS", w * k, h * k, alpha=True)
    o.pixels.foreach_set(c.ravel())
    o.filepath_raw = dst
    o.file_format = "PNG"
    o.save()
    bpy.data.images.remove(im)
    bpy.data.images.remove(o)


def sommet_chien(objs):
    """hauteur max du chien, abattu et armé (contrôle : >= 2 mm sous le fond du cran)"""
    o = objs["Chien"]
    r = []
    for a in (0.0, 0.42):
        remettre = B["poser"](objs, chien=a)
        bpy.context.view_layer.update()
        r.append(max((o.matrix_world @ v.co).z for v in o.data.vertices))
        remettre()
    bpy.context.view_layer.update()
    print("CHIEN : sommet abattu %.4f, armé %.4f ; fond du cran %.4f (marge %.1f mm)"
          % (r[0], r[1], Z_CRAN, (Z_CRAN - max(r)) * 1000))
    return max(r)


txt, err = rapport(objs)
assert sommet_chien(objs) <= Z_CRAN - 0.0020, "la crête du chien monte dans le cran de mire"
if err and ETAPES != "geo":
    raise RuntimeError("le contrat n'est pas respecté : voir ci-dessus")

if EN_DIRECT:
    B["montrer"]()
elif ETAPES == "geo":
    os.makedirs(TEST, exist_ok=True)
    B["rendu_jeu"](objs, os.path.join(TEST, "vue_jeu.png"), echantillons=24)
    B["rendu_jeu"](objs, os.path.join(TEST, "vue_ads.png"), mode="ads", echantillons=24)
    loupe(os.path.join(TEST, "vue_ads.png"), os.path.join(TEST, "loupe_ads.png"))
    B["rendu_planche_mecanique"](objs, TEST, echantillons=16)
    B["rendu_vitrine"](objs, TEST, plans=("hero", "profil"), echantillons=24)
else:
    t0 = time.time()
    B["uv_atlas"](objs)
    B["cuire_atlas"](objs, D, ID)
    B["appliquer_cuit"](objs, D, ID)
    txt, err = rapport(objs, uv=True)
    assert not err
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as fh:
        fh.write(txt)
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu.png"))
    B["rendu_jeu"](objs, os.path.join(REN, "vue_ads.png"), mode="ads")
    loupe(os.path.join(REN, "vue_ads.png"), os.path.join(REN, "loupe_ads.png"))
    B["rendu_jeu"](objs, os.path.join(REN, "vue_jeu_sombre.png"), ciel=(0.16, 0.18, 0.24), soleil=1.6)
    B["rendu_planche_mecanique"](objs, REN)
    B["rendu_vitrine"](objs, REN)
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    fiche = {"id": ID, "nom": "Frontier", "prix": 250, "niveau": 2, "famille": "Frontier", "profil": "Basique",
             "finisher": "Ragdoll", "modele": "SheriffMesh_Frontier",
             "corps": [96, 106, 122], "matCorps": "Metal", "crosse": [112, 64, 32], "matCrosse": "Wood",
             "detail": [170, 135, 70], "accent": [170, 135, 70],
             "textures": {"couleur": ID + "_Couleur.png", "metal": ID + "_Metal.png",
                          "rugosite": ID + "_Rugosite.png", "normale": ID + "_Normale.png"}}
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as fh:
        json.dump(fiche, fh, ensure_ascii=False, indent=2)
    print("FRONTIER : tout est fait en %.0f s" % (time.time() - t0))
